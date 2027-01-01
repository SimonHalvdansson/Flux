"""Exercise the Blender handoff with tiny isolated processes and no GPU."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import render_pipeline as pipeline


STAND_IN = """
from pathlib import Path
import sys, time
sys.path.insert(0, sys.argv[1])
from render_pipeline import wait_for_gpu

part = sys.argv[sys.argv.index('--only')+1]
gate = Path(sys.argv[sys.argv.index('--sync')+1]) if '--sync' in sys.argv else None
if part == 'environment':
    if '--no-terrain' not in sys.argv:
        Path('new-terrain').touch()
        (gate/'ground').touch()
    if '--expect-mapping' in sys.argv:
        for _ in range(150):
            if (gate/'mapped').exists(): break
            time.sleep(.02)
        else: raise RuntimeError('No mapping worker')
    if '--error' in sys.argv: sys.exit(3)
    if '--test-stagger' in sys.argv:
        for _ in range(150):
            if Path('surface-pass').exists(): break
            time.sleep(.02)
        else: raise RuntimeError('No concurrent session')
    Path('capture-done').touch()
else:
    if gate:
        assert Path('new-terrain').is_file()
        Path('early').touch()
        try: wait_for_gpu(gate)
        except RuntimeError: sys.exit(4)
    assert '--test-stagger' in sys.argv or Path('capture-done').is_file()
    Path('surface-pass').touch()
"""


class OverlapTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        fixture = self.root/'simulate.py'
        fixture.write_text(STAND_IN, encoding='utf8')
        self.cmd = [sys.executable, str(fixture), str(Path(__file__).resolve().parent)]

    def test_mapping_early_device_serial(self):
        with patch.object(pipeline, 'headroom', return_value=True):
            pipeline.light_city(self.cmd+['--expect-mapping'], self.root)
        self.assertTrue((self.root/'early').exists())
        self.assertTrue((self.root/'surface-pass').exists())

    def test_falls_back_without_a_ground_marker(self):
        pipeline.light_city(self.cmd+['--no-terrain'], self.root)
        self.assertFalse((self.root/'early').exists())
        self.assertTrue((self.root/'surface-pass').exists())

    def test_failure_releases_waiter_without_rendering(self):
        with patch.object(pipeline, 'headroom', return_value=True), self.assertRaises(subprocess.CalledProcessError):
            pipeline.light_city(self.cmd+['--expect-mapping', '--error'], self.root)
        self.assertTrue((self.root/'early').exists())
        self.assertFalse((self.root/'surface-pass').exists())

    def test_optional_stagger_only_with_enough_device_memory(self):
        with patch.object(pipeline, 'headroom', return_value=True):
            for safe in (False, True):
                (self.root/'surface-pass').unlink(missing_ok=True)
                (self.root/'capture-done').unlink(missing_ok=True)
                with patch.object(pipeline, 'gpu_headroom', return_value=safe):
                    extra = ['--test-stagger'] if safe else []
                    pipeline.light_city(self.cmd+['--expect-mapping', *extra], self.root, stagger=True)
                self.assertTrue((self.root/'surface-pass').exists())

    def test_low_memory_leaves_no_second_session(self):
        with patch.object(pipeline, 'headroom', return_value=False):
            pipeline.light_city(self.cmd, self.root)
        self.assertFalse((self.root/'early').exists())
        self.assertTrue((self.root/'surface-pass').exists())

    def test_metal_stays_on_the_regular_path(self):
        with patch.object(sys, 'platform', 'darwin'), patch.object(subprocess, 'run') as run:
            self.assertFalse(pipeline.headroom())
            self.assertFalse(pipeline.gpu_headroom())
            self.assertIsNone(pipeline.take_portrait('lund', {}, 'blender'))
            run.assert_not_called()

    def test_city_portrait_is_consumed_once_and_only_for_the_same_revision(self):
        directory = self.root/'build/mobile/lund'
        directory.mkdir(parents=True)
        prepared = directory/'lund.preparing.blend'
        original = directory/'lund.blend'
        original.write_bytes(b'previous')
        receipt = dict(id='lund', design='new')
        def save(command, **kwargs):
            self.assertEqual(command[-1], 'prepare-portrait')
            self.assertNotIn('wide', command)
            prepared.write_bytes(b'next')
        with patch.object(pipeline, 'ROOT', self.root), patch.object(subprocess, 'run', side_effect=save):
            pipeline.prepare_portrait('lund', receipt, self.root/'log', {})
        self.assertEqual(original.read_bytes(), b'previous')
        with patch.object(pipeline, 'ROOT', self.root), patch.object(sys, 'platform', 'win32'), \
             patch.object(pipeline, 'wide_signature', return_value='new'):
            for stale in (dict(id='other'), dict(design='edited'), dict(portrait=[]), dict(previous=None)):
                self.assertIsNone(pipeline.take_portrait('lund', {**receipt, **stale}, 'blender'))
                self.assertEqual(original.read_bytes(), b'previous')
            command = pipeline.take_portrait('lund', receipt, 'blender')
            self.assertEqual(command[-3:], [str(original), '-P', 'tools/export_hillside.py'])
            self.assertNotIn('tools/landscapes.py', command)
            self.assertEqual(original.read_bytes(), b'next')
            self.assertIsNone(pipeline.take_portrait('lund', receipt, 'blender'))

    def test_optional_gpu_probe_requires_one_device_and_enough_vram(self):
        with patch.object(pipeline, 'headroom', return_value=True):
            for response, expected in [(b'8192\n', True), (b'7000', False), (b'9400\n12000', False),
                                       (b'N/A', False), (b'', False)]:
                with patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, stdout=response)):
                    self.assertEqual(pipeline.gpu_headroom(), expected)
            with patch.object(subprocess, 'run', side_effect=FileNotFoundError):
                self.assertFalse(pipeline.gpu_headroom())

    def test_warm_camera_needs_same_design_and_all_its_files(self):
        outputs = [self.root/f'file-{i}' for i in range(5)]
        def capture(*args, **kwargs):
            self.assertNotIn('FLUX_DONE', kwargs['env'])
            self.assertEqual(args[0][-4:-2], ['--camera', 'wide'])
            for path in outputs:
                path.touch()
            return subprocess.CompletedProcess(args[0], 0)
        with patch.object(pipeline, 'headroom', return_value=True), \
             patch.object(pipeline, 'catalog', return_value=[dict(id='lund', collection='Cities')]), \
             patch.object(pipeline, 'wide_files', return_value=outputs), \
             patch.object(pipeline, 'wide_signature', return_value='first') as design, \
             patch.object(subprocess, 'run', side_effect=capture) as run:
            self.assertIsNone(pipeline.prepare_wide('offshore', self.root, self.root/'log'))
            receipt = pipeline.prepare_wide('lund', self.root, self.root/'log')
            run.assert_called_once()
            self.assertTrue(pipeline.wide_ready('lund', self.root, receipt))
            self.assertFalse(pipeline.wide_ready('other', self.root, receipt))
            design.return_value = 'second'
            self.assertFalse(pipeline.wide_ready('lund', self.root, receipt))
            design.return_value = 'first'
            outputs[2].unlink()
            self.assertFalse(pipeline.wide_ready('lund', self.root, receipt))


if __name__ == '__main__':
    unittest.main()
