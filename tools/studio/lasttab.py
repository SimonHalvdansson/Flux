"""The worst case of the last tab from a finished bake: the landscape view with the phone tilted, cut to the horizon.

    python tools/studio/lasttab.py bonn             the bake on the stage, else the published version (--app)
    python tools/studio/lasttab.py bonn --part -9 4     only from 9 m left to 4 m right of the middle, as CARD in --check says

Writes sheets/lasttab-ID.jpg: by night with the phone tilted left and right, then the same by day. The painted distance
must run on behind the houses, without bare sky or an edge below it.
"""
import argparse
from functools import partial

from PIL import Image

from common import each, grid, save, version, versions
from phone import read_mesh, skin, view


def draw(job, part=(-22.8, 22.8)):
    site, base = job
    mesh = read_mesh(site, True, base)
    left, right = (max(0, min(1, .5+x/45.6)) for x in (part[0]-2, part[1]+2))
    rows = []
    for light in ('night', 'day'):
        texture = skin(mesh, light)
        for tilt in ((-1, -1), (1, -1)):
            image = view(mesh, light, 2400, 2, tilt, texture)
            image = image.crop((int(left*image.width), int(.22*image.height), int(right*image.width), int(.52*image.height)))
            rows.append(image.resize((1100, round(1100*image.height/image.width)), Image.Resampling.LANCZOS))
    return save(grid(rows, 1, back='black'), 'sheets', f'lasttab-{site}.jpg')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--part', nargs=2, type=float, default=(-22.8, 22.8), metavar=('LEFT', 'RIGHT'))
    versions(parser)
    args = parser.parse_args()
    for path in each(partial(draw, part=args.part), [(site, version(site, args.base)) for site in args.sites], 3):
        print(path, flush=True)
