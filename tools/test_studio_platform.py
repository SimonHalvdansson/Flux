"""Check workstation selection with no Gradle launch, scene edits or process creation."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent/'studio'))
import release
from pack_landscapes import bake_command


class PlatformTests(unittest.TestCase):
    def test_windows_java_and_sdk_unless_already_set(self):
        with TemporaryDirectory() as temp, patch.object(sys, 'platform', 'win32'):
            studio = Path(temp)/'Android/Android Studio'
            java = studio/'jre'
            sdk = Path(temp)/'Android/Sdk'
            java.mkdir(parents=True)
            sdk.mkdir()
            with patch.dict(os.environ, {'ProgramFiles': temp, 'LOCALAPPDATA': temp}):
                os.environ.pop('JAVA_HOME', None)
                os.environ.pop('ANDROID_HOME', None)
                self.assertEqual(release.environment()['JAVA_HOME'], str(java))
                self.assertEqual(release.environment()['ANDROID_HOME'], str(sdk))
                os.environ['JAVA_HOME'] = 'existing'
                self.assertEqual(release.environment()['JAVA_HOME'], 'existing')

    def test_repack_and_studio_build_on_each_host(self):
        with patch.object(subprocess, 'Popen') as start, patch.object(subprocess, 'CREATE_NO_WINDOW', 8, create=True), \
                patch.object(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 16, create=True):
            with patch.object(sys, 'platform', 'win32'):
                window = release.test_command()
                self.assertTrue(window[0].endswith('gradlew.bat'))
                release.repack(['lund'], None)
                self.assertEqual(start.call_args.kwargs['creationflags'], 24)
                self.assertEqual(start.call_args.args[0][0], sys.executable)
                self.assertNotIn('metal', bake_command('lund', False))
            with patch.object(sys, 'platform', 'darwin'):
                mac = release.test_command()
                self.assertEqual(mac[:2], ['/bin/sh', './gradlew'])
                self.assertEqual(mac[2:], window[1:])
                release.repack(['lund'], None)
                self.assertTrue(start.call_args.kwargs['start_new_session'])
                self.assertEqual(start.call_args.args[0][:3], ['nice', '-n', '19'])
                self.assertIn('metal', bake_command('lund', False))
                self.assertIn('metal', bake_command('lund', True))


if __name__ == '__main__':
    unittest.main()
