"""Free disk space, only with files that our own bakes can make again.

    python tools/studio/tidy.py                 until 13 GB are free
    python tools/studio/tidy.py 20              until 20 GB are free
    python tools/studio/tidy.py 20 --dry        only say what would go

Three things go, and only if this queue has written them:
    1  Always: folders that macOS leaves in Blender's cache, one for every shader it compiles, about 10 GB on a day of baking.
       They are never opened again. Those of the last hour stay.
    2  Until enough is free, oldest bake first: the passes of the model in build/models/ID, for scenes that are in the app as
       they were baked. packstage.sh needs them, so pack a scene again before it is published or bake its model again.
    3  If that is not enough: the saved scene in build/mobile/ID, about 55 MB. The queue builds it again from the script.
The lossless paintings hill_*.png always stay. Prints a line per scene and the free space at the end.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import sys
import time

from common import PASSES, RENDERS, ROOT, STAGE, art, began, busy, queue, same, snapshot
from scene_cache import viewer_model


class Tidy:
    def __init__(self, keep, dry):
        self.keep, self.dry, self.gained = keep*1e9, dry, 0

    def free(self):
        return shutil.disk_usage(ROOT).free

    def enough(self):
        return self.free()+(self.gained if self.dry else 0) >= self.keep

    def tell(self, what, size):
        self.gained += size
        print(what, f'{size/1e6:.0f} MB', '(dry run)' if self.dry else 'removed')

    def remove(self, site, what, files):
        if files:
            self.tell(f'{site}: {len(files)} {what},', sum(f.stat().st_size for f in files))
            for f in files if not self.dry else ():
                f.unlink()

    def shaders(self, since):
        if sys.platform != 'darwin':
            return
        cache = Path(os.confstr(65538))/'org.blenderfoundation.blender/com.apple.gpuarchiver'  # the user's own cache folder
        count = size = 0
        for folder in cache.glob('gpuarchiver-*') if cache.is_dir() else ():
            if not re.fullmatch('gpuarchiver-[0-9a-f]{6}', folder.name) or folder.is_symlink() or not folder.is_dir():
                continue
            parts = list(folder.rglob('*'))
            files = [f for f in parts if f.is_file()]
            if any(f.is_symlink() or f.suffix not in ('.metallib', '.airr', '.airp', '') or not f.suffix and not f.name.startswith('PersistentState')
                   for f in files):
                continue
            times = [f.stat().st_mtime for f in [folder, *parts]]
            if min(times) < since or time.time()-max(times) < 3600:
                continue
            count += 1
            size += sum(f.stat().st_blocks*512 for f in files)
            if not self.dry:
                shutil.rmtree(folder)
        if count:
            self.tell(f'{count} leftovers of shaders,', size)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('keep', nargs='?', type=float, default=13, metavar='GB')
    parser.add_argument('--dry', action='store_true')
    args = parser.parse_args()
    data, live = queue(), {scene['id'] for scene in snapshot()['scenes'] if scene['state'] == 'live'}
    baked = {}
    for row in data['done']:
        if row['ok']:
            baked[row['id']] = row
    rows = [row for row in sorted(baked.values(), key=lambda row: row['finished']) if row['id'] in live-busy(data)]
    tidy = Tidy(args.keep, args.dry)
    tidy.shaders(began(data))
    for row in rows:
        site, folder = row['id'], PASSES/row['id']
        if tidy.enough():
            break
        if folder.is_dir():
            if same(art(site, STAGE)/'live/mesh.bin', art(site)/'live/mesh.bin'):
                tidy.remove(site, 'passes', [f for f in folder.iterdir() if f.suffix in ('.png', '.npy') and f.stat().st_mtime >= row['started']-5])
            else:
                print(f'{site}: the app has another model than its last bake, kept')
    for row in rows:
        site = row['id']
        if tidy.enough():
            break
        # The studio's own copies are made from the saved scene.
        if all(model.is_file() and model.stat().st_mtime >= row['started'] for model in (viewer_model(site), viewer_model(site+'-wide'))):
            saved = [RENDERS/site/part/f'{site}.blend' for part in ('', 'wide')]
            tidy.remove(site, 'saved scenes', [f for f in saved if f.is_file() and f.stat().st_mtime >= row['started']-5])
    print(f'{tidy.free()/1e9:.1f} GB free')


if __name__ == '__main__':
    main()
