"""Watch the free disk space during a long queue.

    python tools/studio/disk_guard.py               lets tidy.py free 22 GB whenever less than 12 GB are left
    python tools/studio/disk_guard.py 12 20 5.4     the same with other limits: LOW TARGET ALARM

Prints a line whenever it tidies. If less than ALARM (9 GB) is left after that, it says so and ends with an error: nothing of our
own is left to remove, and the queue pauses below 5 GB. Ends by itself after ten hours.
"""
import shutil
import sys
import time

from common import HERE, ROOT, explain, run


def free():
    return shutil.disk_usage(ROOT).free/1e9


def main(low=12., target=22., alarm=9.):
    begun, last = time.time(), 0
    print(f'{time.strftime("%H:%M")} {free():.1f} GB free', flush=True)
    while time.time()-begun < 36_000:
        # If nothing was left to remove, look again only every ten minutes.
        if free() < low and time.time()-last > (0 if free() < alarm else 600):
            last, before = time.time(), free()
            done = run(HERE/'tidy.py', target)
            print(f'{time.strftime("%H:%M")} {before:.1f} -> {free():.1f} GB', *(done.stderr.splitlines()[-1:] if done.returncode else ()), flush=True)
            if free() < alarm:
                time.sleep(120)  # memory on the disk and builds come and go
                if free() < alarm:
                    sys.exit(f'ALARM: only {free():.1f} GB free, and nothing of ours is left to remove')
            time.sleep(60)
        time.sleep(20)
    print(f'ten hours are over, {free():.1f} GB free')


if __name__ == '__main__':
    explain(__doc__)
    main(*map(float, sys.argv[1:4]))
