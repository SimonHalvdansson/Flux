"""Exercise the Windows and POSIX queue without a Blender installation or live jobs."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from render_memory import render_finished, try_lock, turn
import scene_queue as queue


class QueueTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.folder = folder = Path(stack.enter_context(TemporaryDirectory()))
        stack.enter_context(patch.multiple(queue, FOLDER=folder, STATE=folder/'state.json',
                                           PROGRESS=folder/'progress.json', LOGS=folder))

    def test_only_one_worker_can_claim_the_queue_until_close(self):
        worker = self.folder/'.worker'
        with worker.open('a+b') as first:
            try_lock(first)
            with worker.open('a+b') as second, self.assertRaises((BlockingIOError, PermissionError)):
                try_lock(second)
            fallback = self.folder/'.other'
            with turn(worker, fallback) as path:
                self.assertEqual(path, fallback)
        with worker.open('a+b') as second:
            try_lock(second)

    def test_note_updates_only_progress_and_preserves_other_text(self):
        queue.note('revising', ['miskolc'], 'Evezősök a Hámori-tavon')
        queue.note('review', ['nantes'], 'Pont et allée')
        queue.note('live', ['miskolc'], None)
        self.assertFalse(queue.STATE.exists())
        self.assertNotIn(b'\r', queue.PROGRESS.read_bytes())
        rows = json.loads(queue.PROGRESS.read_text(encoding='utf8'))['scenes']
        self.assertEqual(rows['miskolc']['note'], 'Evezősök a Hámori-tavon')
        self.assertEqual(rows['miskolc']['state'], 'live')
        self.assertEqual(rows['nantes']['note'], 'Pont et allée')

    def test_failed_edit_leaves_no_in_memory_job(self):
        with self.assertRaises(RuntimeError), queue.state() as data:
            data['pending'].append('nantes')
            raise RuntimeError('cancel')
        with queue.state() as data:
            self.assertEqual(data['pending'], [])
            data['pending'].append('wind')
        with queue.state(write=False) as data:
            self.assertEqual(data['pending'], ['wind'])

    def test_render_marker_is_written_only_for_a_queued_bake(self):
        marker = self.folder/'bake'
        with patch.dict(os.environ, FLUX_DONE=''):
            render_finished()
            self.assertFalse(marker.exists())
            os.environ['FLUX_DONE'] = str(marker)
            render_finished()
            self.assertTrue(marker.is_file())

    def test_camera_prep_skips_a_paused_or_partial_job(self):
        with patch('render_pipeline.prepare_wide', return_value={'id': 'lund'}) as warm:
            with queue.state() as data:
                data.update(pending=['lund'], paused=True)
            self.assertIsNone(queue.prepare_next('bonn'))
            with queue.state() as data:
                data.update(paused=False, partial={'lund': {'stages': []}})
            self.assertIsNone(queue.prepare_next('bonn'))
            with queue.state() as data:
                data.update(partial={}, surfaces=['lund'])
            self.assertIsNone(queue.prepare_next('bonn'))
            warm.assert_not_called()
            with queue.state() as data:
                data.update(surfaces=[])
            with patch.object(queue, 'MINIMUM_FREE', 0):
                self.assertEqual(queue.prepare_next('bonn'), {'id': 'lund'})
            with queue.state(write=False) as data:
                self.assertEqual(data['prepared'], ['lund'])
                self.assertEqual(data['pending'], ['lund'])

    def test_failed_packer_cannot_mark_a_stage_complete(self):
        with patch.object(queue.subprocess, 'Popen') as launch:
            process = launch.return_value
            process.poll.return_value = process.wait.return_value = 1
            task = queue.render('loch', 'models', 'both', self.folder)
            self.assertEqual(launch.call_args.kwargs['env']['FLUX_DONE'], str(task[2]))
            self.assertFalse(task[2].exists())
            with patch.object(queue, 'announce'):
                queue.finish('loch', [task], queue.time.time(), 'current', ['loch-landscapes-portrait'])
        with queue.state(write=False) as data:
            self.assertFalse(data['done'][-1]['ok'])
            self.assertEqual(data['partial']['loch']['stages'], ['loch-landscapes-portrait'])

    def test_redrawing_a_city_waits_for_its_previous_encoder(self):
        with queue.state() as data:
            data.update(pending=['lund', 'bonn'], encoding=['lund'])
        with patch.object(queue, 'MINIMUM_FREE', 0):
            self.assertIsNone(queue.take())
            with queue.state() as data:
                self.assertEqual(data['pending'], ['lund', 'bonn'])
                self.assertIsNone(data['running'])
                data['encoding'].clear()
            self.assertEqual(queue.take(), ('lund', False))

    def test_claims_prebuilt_views_only_on_windows_and_only_once(self):
        class Exhausted(Exception):
            pass
        take = queue.take

        def take_two(overlap):
            choice = take(overlap)
            if not choice:
                raise Exhausted
            return choice

        def render(site, part, camera, folder, options):
            name = f'{site}-{part}-{camera}'
            marker = folder/name
            with queue.state(write=False) as state:
                self.assertFalse(state['running']['light'])
            calls[name] = options
            marker.touch()
            return name, Mock(**{'wait.return_value': 0}), marker, self.folder/'unused'

        def prepare(site, destination, log, *, portrait, progress):
            self.assertEqual(site, 'lund')
            self.assertTrue(portrait)
            progress('portrait')
            return dict(id=site, portrait=[100, 2])

        for platform, option, active in [('darwin', '--stagger', False), ('win32', '', False),
                                          ('win32', '--overlap', True), ('win32', '--stagger', True)]:
            calls = {}
            with queue.state() as state:
                state.update(pending=['bonn', 'lund'], surfaces=['bonn'], done=[])
            with patch('sys.platform', platform), patch.object(queue, 'take', take_two), \
                    patch.object(queue, 'MINIMUM_FREE', 0), patch.object(queue, 'announce'), \
                    patch.object(queue, 'published', return_value=False), \
                    patch.object(queue, 'render', side_effect=render), \
                    patch('render_pipeline.prepare_wide', side_effect=prepare) as prepare_job, \
                    patch('render_pipeline.wide_ready', return_value=True), patch('render_pipeline.headroom', return_value=True), \
                    patch.object(queue.subprocess, 'run', return_value=Mock(returncode=0)), \
                    patch('sys.argv', ['scene_queue.py', 'run']+([option] if option else [])):
                with self.assertRaises(Exhausted):
                    queue.main()
            self.assertEqual(prepare_job.call_count, int(active))
            self.assertEqual('lund-landscapes-wide' in calls, not active)
            self.assertEqual('--prepared-portrait' in calls['lund-landscapes-portrait'], active)
            self.assertEqual(calls['lund-models-both'], [option] if active else [])
            with queue.state(write=False) as state:
                self.assertEqual([r['id'] for r in state['done'] if r['ok']], ['bonn', 'lund'])
                self.assertEqual(state['prepared'], [])
                self.assertEqual(state['encoding'], [])

    def test_overlap_waits_on_encoder_memory_pressure_then_resumes(self):
        with queue.state() as state:
            state.update(pending=['lund'], encoding=['bonn'])
        with patch.object(queue, 'MINIMUM_FREE', 0), patch('render_pipeline.headroom', return_value=False):
            self.assertIsNone(queue.take(overlap=True))
            with queue.state() as state:
                self.assertIn('RAM', state['hold'])
                self.assertEqual(state['pending'], ['lund'])
                state['encoding'].clear()
            self.assertEqual(queue.take(overlap=True), ('lund', False))
        with queue.state(write=False) as state:
            self.assertNotIn('hold', state)

    def test_temporary_windows_sharing_violation_is_retried(self):
        temporary = Mock()
        temporary.replace.side_effect = [PermissionError(), None]
        with patch.object(os, 'name', 'nt'), patch.object(queue.time, 'sleep'):
            queue.replace_snapshot(temporary, 'status')
        self.assertEqual(temporary.replace.call_count, 2)

    def test_add_remove_do_not_leave_duplicate_work_or_stale_preparation(self):
        with queue.state() as data:
            data.update(pending=['lund'], prepared=['lund'])
        with patch.object(queue, 'unattended'), patch('builtins.print'):
            with patch('sys.argv', ['scene_queue.py', 'add', 'lund', 'lund', '--surfaces']):
                queue.main()
            with queue.state() as data:
                self.assertEqual(data['pending'], ['lund'])
                self.assertEqual(data['surfaces'], ['lund'])
                self.assertEqual(data['prepared'], [])
            with patch('sys.argv', ['scene_queue.py', 'remove', 'lund']):
                queue.main()
        with queue.state(write=False) as data:
            self.assertEqual(data['surfaces'], [])
            self.assertEqual(data['pending'], [])


if __name__ == '__main__':
    unittest.main()
