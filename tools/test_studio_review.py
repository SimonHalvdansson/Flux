"""Scene screening, comparison and queue events, without Blender or a real worker."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import Mock, patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent/'studio'))
import brief
import compare
from common import ROOT, LIGHTS, art
import record
import review_io
import screen


class ScreeningTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.site = 'krakow'
        self.base = self.root/'snapshot'
        self.findings = []

    def add(self, *finding):
        self.findings.append(finding)

    def delivery(self):
        compare.preserve([self.site], self.base)
        return art(self.site, self.base)

    def check_delivery(self):
        self.findings.clear()
        return screen.inspect_assets(screen.scenes()[self.site], self.base, ROOT, self.add)

    def test_saved_package_matches_original_and_cannot_be_overwritten(self):
        folder = self.delivery()
        data = self.check_delivery()
        self.assertFalse(self.findings)
        self.assertEqual(data['bytes'], data['previous'])
        self.assertTrue((folder/'wide/villa.mesh').is_file())
        with self.assertRaises(ValueError):
            compare.preserve([self.site], self.base)

    def test_missing_stage_camera_never_silently_uses_app(self):
        (self.delivery()/'wide/villa.mesh').unlink()
        self.check_delivery()
        self.assertIn(('fail', 'missing assets', 'wide/villa.mesh'), self.findings)

    def test_corrupt_geometry_and_swapped_camera(self):
        folder = self.delivery()
        (folder/'wide/villa.mesh').write_bytes((folder/'villa.mesh').read_bytes())
        (folder/'live/mesh.bin').write_bytes(b'FLM4short')
        self.check_delivery()
        self.assertEqual([f[0] for f in self.findings], ['fail', 'fail'])
        self.assertIn('orientation', self.findings[1][2])

    def test_framing_size_and_inconsistent_cameras(self):
        folder = self.delivery()
        file = folder/'wide/villa.mesh'
        data = file.read_bytes()
        values = list(screen.GRID.unpack_from(data))
        values[5] *= 1.3
        file.write_bytes(screen.GRID.pack(*values)+data[screen.GRID.size:])
        (folder/'unexpected.bin').write_bytes(bytes(800000))
        self.check_delivery()
        self.assertEqual({name for severity, name, _ in self.findings if severity == 'review'},
                         {'variant', 'size', 'framing'})

    def test_lighting_clipping_and_mismatched_wide_view(self):
        gradient = np.arange(64, dtype=np.int16).reshape(8, 8)
        samples = {v: {l: (gradient+n, gradient+n, 0, 10000) for l, n in zip(LIGHTS, (150, 80, 3, 70, 40))}
                   for v in screen.VIEWS}
        screen.lighting(samples, self.add)
        self.assertFalse(self.findings)
        samples['landscape']['night'] = samples['landscape']['day']
        samples['portrait']['evening'] = (np.zeros_like(gradient), gradient+80, 100, 10000)
        screen.lighting(samples, self.add)
        self.assertTrue(any(f[0] == 'fail' and 'identical' in f[2] for f in self.findings))
        self.assertTrue(any(f[0] == 'fail' and 'uniform' in f[2] for f in self.findings))
        self.assertIn('variant', [f[1] for f in self.findings])
        self.assertIn('clipping', [f[1] for f in self.findings])

    def test_preserves_findings_and_tilt_when_generating_crops(self):
        detail = '75 px bare, largest 51 (13x11) at wide 0.218,0.416, tab 3, tilt (-1, -1), in 2 of 16 views'
        screen.classify(['holesea  '+detail, 'holes    gaps 21 px, 21 at krakow:tall:0.484:0.468',
                         'water    ok', 'missing  FileNotFoundError: image', 'blackwhy ok'], self.add)
        self.assertEqual([f[0] for f in self.findings], ['review', 'note', 'fail'])
        record = dict(findings=[dict(check=f[1], detail=f[2]) for f in self.findings])
        self.assertEqual(list(compare.spots('krakow', record)), [
            ('holesea', True, .218, .416, 2, (-1, -1)), ('holes', False, .484, .468, 0, (0, 0))])

    def test_never_reuse_a_report_after_a_write(self):
        folder = self.delivery()
        with patch.object(review_io, 'STUDIO', self.root):
            stamp = review_io.stamps(self.site, self.base)
            report = dict(id=self.site, level='full', verdict='clear')
            screen.record(report, self.base, stamp)
            self.assertEqual(review_io.latest(self.site, self.base), report)
            (folder/'day.avif').unlink()
            self.assertIsNone(review_io.latest(self.site, self.base))
            with self.assertRaisesRegex(RuntimeError, 'changed'):
                screen.record(report, self.base, stamp)

    def test_app_stamps_track_both_pack_previews(self):
        import scene_paths
        with patch.object(review_io, 'ROOT', self.root), patch.object(scene_paths, 'ROOT', self.root):
            for night in (False, True):
                path = scene_paths.preview(self.site, night)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'preview')
            stamp = review_io.stamps(self.site, self.root)
            for night in (False, True):
                self.assertIn(scene_paths.preview(self.site, night).relative_to(self.root).as_posix(), stamp)
            path.unlink()
            self.assertNotEqual(stamp, review_io.stamps(self.site, self.root))


class BriefTests(unittest.TestCase):
    def test_quiet_watcher_reconciles_the_first_snapshot_once(self):
        # A worker finished just before the file watcher started receiving events.
        fake = Mock()
        fake.watch.return_value = [set(), set(), set()]
        with patch.dict(sys.modules, watchfiles=fake), patch.object(Path, 'is_dir', return_value=True), \
                patch.object(Path, 'stat', return_value=Mock(st_mtime_ns=17)), \
                patch.object(brief.time, 'monotonic', side_effect=[1., 2., 3.]):
            self.assertEqual(list(brief.changes(3.)), [None])

    def test_record_preserves_other_scenes_and_follows_the_studio_note(self):
        with TemporaryDirectory() as temp, patch.object(record, 'FILE', Path(temp)/'record.jsonl'), \
                patch.object(record, 'STUDIO', Path(temp)), patch.object(record, 'read_json',
                    return_value={'scenes':{'bonn':{'note':'New clock'}}}):
            record.update('bonn', {'intent':'Clock visible', 'next':'Check the tower'})
            record.update('lund', {'intent':'Old town'})
            record.update('bonn', {'next':'', 'weakness':'Sky\n gap'})
            self.assertEqual(record.get_many(['bonn'])['bonn'],
                             dict(intent='Clock visible', weakness='Sky gap', changes='New clock'))
            self.assertEqual(record.records()['lund']['intent'], 'Old town')

    def test_records_are_unique_and_use_known_ids(self):
        self.assertFalse(set(record.records())-set(record.scenes()))

    def test_active_files_include_geometry_and_all_encoders(self):
        self.assertEqual(review_io.writing(dict(running={'id':'a'}, pending=['b', 'c'], encoding=['x', 'y'],
                                               activity={'a':{'preparing':dict(id='b')}})),
                         {'a', 'b', 'x', 'y'})

    def test_no_repeat_after_archive_or_unrelated_event(self):
        row = dict(id='a', finished=100, ok=True)
        seen = set()
        self.assertEqual(list(brief.events([row], seen, ['a'])), [row])
        self.assertFalse(list(brief.events([dict(row, log='archive'), dict(row, id='b')], seen, ['a'])))
        retry = dict(row, finished=200, ok=False)
        self.assertEqual(list(brief.events([row, retry], seen, ['a'])), [retry])

    def test_fails_early_and_points_at_the_right_log(self):
        row = dict(id='bonn', ok=False, problem='a\n  Blender failure', finished=3, log='build/bonn.log')
        out = StringIO()
        with patch.object(brief, 'changes', return_value=[True]), \
                patch.object(brief, 'queue_view', return_value=({'done':[row]}, True, [])), redirect_stdout(out):
            self.assertEqual(brief.follow(set(), [], 4, 2), 1)
        self.assertIn('bonn FAILED', out.getvalue())
        self.assertIn('Blender failure  build/bonn.log', out.getvalue())

    def test_no_eta_when_paused_or_history_is_short(self):
        q = dict(pending=['x'], worker=True, average=280, throughput=None)
        items = dict(x={'starts':300})
        self.assertIsNone(brief.eta(q, items, 0))
        q.update(throughput=19)
        self.assertIsNotNone(brief.eta(q, items, 0))
        self.assertIsNone(brief.eta(dict(q, paused=True), items, 0))
        self.assertIsNone(brief.eta(dict(q, hold='memory'), items, 0))


class CityDetailsTests(unittest.TestCase):
    def test_infill_uses_local_coordinates_and_stays_below_the_grade(self):
        import city_details
        hillside = Mock()
        hillside.xyz.side_effect = lambda *args: args
        with patch.dict(sys.modules, hillside=hillside):
            city_details.ground_patch('Paving', (-1, 1), (0, 4), lambda u, v: 3+v,
                                      place=lambda u, v: (v, -u), cells=(2, 4), below=.1)
        vertex = hillside.grid_mesh.call_args.args[3]
        self.assertEqual(vertex(0, 0), (0, 1, 2.9))
        self.assertEqual(vertex(2, 4), (4, -1, 6.9))

    def test_festoon_anchors_follow_the_actual_cord(self):
        import city_details
        batch = Mock()
        positions = city_details.festoon(batch, (0,0,3), (1,2,5), 3, sag=.5, cord='wire', flags=('red','blue'))
        self.assertEqual(positions[1], (.5, 1., 3.5))
        self.assertEqual(batch.tube.call_args_list[-1].args[1], (1,2,5))
        self.assertEqual([c.args[1] for c in batch.face.call_args_list[::4]], ['red','blue','red'])
        with self.assertRaises(ValueError):
            city_details.festoon(batch, (0,0,1), (0,0,2), 1, sag=.1, cord='wire')


if __name__ == '__main__':
    unittest.main()
