"""Single places of a finished model, enlarged further than blackcrop.py does and on any tab.

    python tools/studio/zoomin.py bonn:wide:.15:.95 bonn:wide:.2:.4:3

Places as the checks print them (ID, tall or wide, fractions from the left and from the top), and if wanted the tab, 1 to 3.
Shows the bake on the stage, else the published version (--app). Writes sheets/zoomin.jpg, three places to a row.
"""
import argparse

from PIL import Image

from common import LIGHTS, cut, grid, label, save, version, versions
from phone import read_mesh, view


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('spots', nargs='+', metavar='ID:tall|wide:x:y[:tab]')
    parser.add_argument('--light', choices=LIGHTS, default='day')
    versions(parser)
    args = parser.parse_args()
    views, cells = {}, []
    for spot in args.spots:
        site, frame, x, y, *tab = spot.split(':')
        key = site, frame, float(tab[0]) if tab else 1
        if key not in views:
            wide = frame == 'wide'
            views[key] = view(read_mesh(site, wide, version(site, args.base)), args.light, 5200 if wide else 2600, key[2]-1)
        image = views[key]
        near = cut(image, float(x)*image.width, float(y)*image.height, 150)
        cells.append(label(near.resize((600, 600), Image.Resampling.NEAREST), spot))
    print(save(grid(cells, 3, 6), 'sheets', 'zoomin.jpg'))


if __name__ == '__main__':
    main()
