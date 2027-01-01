"""Exercise status using an isolated build folder and no renderer, NVIDIA driver or device."""
from contextlib import ExitStack
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from render_progress import describe
import scene_queue

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'viewer'))
import status


class ProgressTests(unittest.TestCase):
    def test_complete_city_batch_uses_actual_milestones(self):
        text = ''
        for line, step, processor in [
                ('Cycles GPU', 'Geometry', 'CPU'),
                ('Info: Saved as "lund.blend"', 'Geometry', 'CPU'),
                ('motion.mask pixels 1234', 'Portrait', 'GPU'),
                ('Saved: C:\\work\\hill_evening.png', 'Portrait', 'GPU'),
                ('Blender quit', 'Portrait', 'CPU'),
                ('Packed lund portrait', 'Wide', 'CPU'),
                ('tools/pack_models.py --bake lund', '3D model', 'CPU'),
                ('Saved: /tmp/sky_day.png', '3D model', 'GPU'),
                ('Blender quit', '3D model', 'CPU'),
                ('In frustum 10 candidates 9', '3D model', 'CPU'),
                ('Small faces seen past their centre 100', '3D model', 'GPU'),
                ('Baked dusk', '3D model', 'GPU'),
                ('Baked cover', 'Packing', 'CPU'),
                ('Matching 300 texels to the painting', 'Packing', 'CPU'),
                ('evening.avif 3000 bytes', 'Packing', 'CPU'),
                ('tools/studio/accept.py lund', 'Checks', 'CPU'),
                ('DONE lund 352.1s', 'Compress', 'CPU')]:
            text += line+'\n'
            work = describe(text, started=12)
            self.assertEqual((work['steps'][work['index']], work['processor']), (step, processor), line)

    def test_foreground_is_still_rendering_after_five_still_images(self):
        lights = ('evening', 'day', 'night', 'dawn', 'dusk')
        portrait = ''.join(f'Saved: /work/hill_{phase}.png\n' for phase in lights)
        wide = 'Packed alpine portrait\n'+portrait
        for body, view in ((portrait, 'portrait'), (wide, 'wide')):
            with self.subTest(view=view):
                body += 'Saved: /work/wind_evening.png\nSaved: /work/wind_evening.png\n'
                info = describe(body, started=0, city=False)
                self.assertEqual(info['processor'], 'GPU')
                self.assertIn(view+' foreground · 1/5', info['label'])
                self.assertEqual(describe(body+'Blender quit', started=0, city=False)['processor'], 'CPU')

    def test_encoding_counts_are_local_to_each_camera(self):
        body = 'Blender quit\nEncoded painting evening\nEncoded painting day\n'
        self.assertIn('2/5', describe(body, started=0, city=False)['label'])
        body += 'Packed alpine portrait\nBlender quit\nEncoded painting dawn\n'
        self.assertIn('landscape · 1/5', describe(body, started=0, city=False)['label'])

    def test_two_models_and_light_only(self):
        first = 'pack_models.py\nRead blend: oil.blend\nBaked cover\n'
        second = first+'Read blend: wide/oil.blend\nIn frustum\n'
        for text, index in [(first, 3), (second, 3), (second+'Baked cover', 4)]:
            self.assertEqual(describe(text, started=12, separate=True)['index'], index)
        self.assertEqual(describe('Baked cover', started=1, stage='models both', light=True,
                                  checks=False)['steps'], ['3D model', 'Packing'])

    def test_overlapping_cpu_and_gpu_then_handoff(self):
        text = 'pack_models.py\nMapping surfaces alongside the environment\nIn frustum 242'
        self.assertEqual(describe(text, started=0)['processor'], 'CPU + GPU')
        self.assertEqual(describe(text+'\nEnvironment complete', started=0)['processor'], 'CPU')
        self.assertEqual(describe(text+'\nStaggered GPU passes', started=0)['processor'], 'GPU')

    def test_early_wide_and_simultaneous_portrait_encoder(self):
        body = 'Wide geometry verified lund\nPortrait geometry verified lund\n'
        work = describe(body, started=0)
        self.assertEqual(work['index'], 0)
        self.assertIn('prepared geometry', work['label'])
        self.assertTrue(work['wideReady'])
        body += 'motion.mask pixels 2100\nPortrait GPU released\ntools/pack_models.py --bake lund\n'
        body += 'Saved: /work/sky_day.png\n'
        work = describe(body, started=0)
        self.assertEqual(work['processor'], 'CPU + GPU')
        self.assertIn('encoding portrait', work['label'])
        work = describe(body+'Packed lund portrait\n', started=0)
        self.assertEqual(work['processor'], 'GPU')
        self.assertNotIn('encoding portrait', work['label'])
        self.assertEqual(work['index'], 3)

    def test_worker_log_with_metal_or_cpu_and_no_host_statistics(self):
        for device in ['CPU', 'GPU']:
            work = describe('Cycles '+device+'\nwater.mask pixels 42', started=1,
                            stage='landscapes wide', city=False, checks=False)
            self.assertEqual(work['processor'], device)
            self.assertEqual(work['index'], 2)
            self.assertNotIn('Compress', work['steps'])

    def test_throughput_excludes_sleep_and_too_few_samples(self):
        rows = [{'started': t-150, 'finished': t, 'ok': True}
                for t in (1000, 1100, 1200, 12500, 12800, 13100)]
        self.assertEqual(status.throughput(rows), 12)
        self.assertIsNone(status.throughput(rows[:-1]))


class StudioTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = root = Path(stack.enter_context(TemporaryDirectory()))
        folder = root/'build/queue'
        stack.enter_context(patch.multiple(scene_queue, FOLDER=folder, STATE=folder/'state.json'))
        published = [{'id': key, 'collection': 'Cities'} for key in ('lund', 'gdansk', 'graz', 'bergen')]
        stack.enter_context(patch.multiple(status, ROOT=root, catalog=lambda **kw: published,
                                           drafts=lambda: {}, complete={}, failing={}))
        self.now = time.time()
        self.batch = folder/'render-status.json'
        self.done = dict(id='bergen', ok=True, started=self.now-450, finished=self.now-10)

    def report(self, **options):
        job = dict(id='lund', stage='models', started=self.now-30)
        scene_queue.report_batch(pending=['graz'], running=job, encoding=['gdansk'], done=[self.done],
            activity={'lund': describe('pack_models.py\nIn frustum', started=job['started']),
                      'gdansk': describe('DONE gdansk 300s', started=self.now-300)}, **options)

    def test_reads_batch_without_touching_normal_queue_or_using_outdated_geometry(self):
        (self.root/'tools').mkdir()
        (self.root/'tools/scene_graz.py').touch()
        folder = self.root/'build/mobile/graz'
        folder.mkdir(parents=True)
        (folder/'graz.blend').touch()
        self.report()
        d = status.snapshot()
        q = d['queue']
        self.assertTrue(q['worker'])
        self.assertEqual(q['running']['id'], 'lund')
        self.assertEqual(q['activity']['gdansk']['index'], 6)
        self.assertEqual(q['encoding'], ['gdansk'])
        self.assertEqual(q['scripts'], ['graz'])
        self.assertEqual(q['prepared'], [])
        self.assertEqual(q['pending'], ['graz'])
        self.assertIsNone(q['machine'])
        self.assertEqual({s['id']:s['state'] for s in d['scenes']},
                         dict(lund='rendering', graz='waiting', gdansk='encoding', bergen='review'))
        self.assertFalse(scene_queue.STATE.exists())
        self.assertEqual(list(self.batch.parent.iterdir()), [self.batch])
        self.report(prepared=['graz'], machine={'time': self.now-30, 'gpu': 99})
        q = status.snapshot()['queue']
        self.assertEqual(q['prepared'], ['graz'])
        self.assertIsNone(q['machine'])

    def test_stale_external_jobs_expire_and_keep_completions(self):
        self.report()
        with patch.object(status.time, 'time', return_value=self.now+120):
            result = status.snapshot()
        self.assertFalse(result['queue']['worker'])
        self.assertFalse(result['queue']['pending'])
        self.assertFalse(result['queue']['activity'])
        self.assertTrue(next(s for s in result['scenes'] if s['id']=='bergen')['result']['ok'])

    def test_normal_worker_priority_and_atomic_failure(self):
        with scene_queue.state() as state:
            state.update(pending=['lund'], paused=True)
        saved = scene_queue.STATE.read_bytes()
        self.report()
        good = self.batch.read_bytes()
        with self.assertRaises(ValueError):
            self.report(machine={'gpu': float('nan')})
        self.assertEqual(self.batch.read_bytes(), good)
        q = status.snapshot()['queue']
        self.assertTrue(q['paused'])
        self.assertEqual(q['pending'], ['lund'])
        self.assertEqual(q['encoding'], [])
        self.assertEqual(scene_queue.STATE.read_bytes(), saved)

    def test_partial_write_keeps_last_snapshot_and_finished_queue_goes_idle(self):
        self.report()
        work = status.snapshot()['queue']
        self.batch.write_text('{', encoding='utf8')
        self.assertEqual(status.snapshot()['queue']['running'], work['running'])
        scene_queue.report_batch(pending=[], done=[self.done])
        q = status.snapshot()['queue']
        self.assertFalse(q['running'] or q['worker'] or q['pending'])


if __name__ == '__main__':
    unittest.main()
