"""Let the stage share the space of the published files that are the same byte for byte.

    python tools/studio/clones.py
    python tools/studio/clones.py --dry     only count

Replaces each such file on the stage by a clone (macOS, APFS), which takes no space until one of the two changes. Nothing is
lost. Scenes that are being baked and files of the last half hour are left alone. Prints how many files are clones now, how
many differ from the app and how many exist on the stage only.
"""
import os
import subprocess
import sys
import time

from common import STAGE, art, busy, explain, files, queue, same, scenes, shown


def main(dry):
    if sys.platform != 'darwin':
        sys.exit('Only macOS can clone files.')
    working = busy(queue())
    done = size = other = missing = 0
    for site in scenes():
        staged, app = art(site, STAGE), art(site)
        for name in files(staged) if site not in working else ():
            path, twin = staged/name, app/name
            if time.time()-path.stat().st_mtime < 1800:
                continue
            if not twin.is_file():
                missing += 1
            elif not same(path, twin):
                other += 1
            else:
                done += 1
                size += path.stat().st_size
                if dry:
                    continue
                new = path.with_name(path.name+'.clone')
                subprocess.run(['cp', '-c', '-p', twin, new], check=True)
                if not same(new, twin):
                    new.unlink()
                    sys.exit(f'The clone of {shown(twin)} differs')
                os.replace(new, path)
    print(f'{done} files with {size/1e6:.0f} MB {"could be" if dry else "are"} clones, {other} differ, {missing} are only on the stage')


if __name__ == '__main__':
    explain(__doc__)
    main('--dry' in sys.argv)
