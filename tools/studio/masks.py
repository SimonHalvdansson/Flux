"""Export the motion masks of a finished bake again after "water" was changed in the catalog entry of a scene.

    python tools/studio/masks.py bonn

Reads the saved scenes of the last bake in build/mobile/ID and renders nothing. The relief of the picture has to come out as it
was, and the mask must agree with the catalog, otherwise nothing is copied. Prints how much of each picture is water and the
files it wrote: on the stage, and in the app if the scene is published there.
"""
import subprocess
import sys
import zlib

from common import RENDERS, ROOT, STAGE, art, explain, scenes, shown


def export(site, wet):
    jobs, folders = [], [(part, RENDERS/site/part) for part in ('', 'wide')]
    if not all((folder/name).is_file() for _, folder in folders for name in (f'{site}.blend', 'villa.mesh')):
        sys.exit(f'{site}: the saved scenes of a bake are not in {shown(RENDERS/site)}. Bake it again: python tools/scene_queue.py add {site}')
    for part, folder in folders:
        jobs.append((part, folder, (folder/'villa.mesh').read_bytes(), subprocess.Popen(
            ['blender', '-b', str(folder/f'{site}.blend'), '--python-exit-code', '1', '-P', 'tools/export_hillside.py', '--', 'mesh-only'],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    masks = {}
    for part, folder, relief, job in jobs:
        text = job.communicate()[0]
        if job.returncode:
            sys.exit(text[-2500:])
        mask = (folder/'motion.mask').read_bytes()
        water, same = mask[::2].count(255), (folder/'villa.mesh').read_bytes() == relief
        print(f'{site} {part or "tall"}: water covers {water/(480*1024):.1%}, the relief is {"unchanged" if same else "ANOTHER ONE"}')
        if not same or bool(water) != wet:
            sys.exit('Nothing was copied.')
        masks[part] = zlib.compress(mask, level=9)
    for base in (STAGE, ROOT):
        for part, mask in masks.items():
            target = art(site, base)/part/'motion.mask'
            if target.is_file():
                target.write_bytes(mask)
                print('  wrote', shown(target))


if __name__ == '__main__':
    explain(__doc__, 1)
    known = scenes()
    for site in sys.argv[1:]:
        export(site, bool(known[site].get('water')))
