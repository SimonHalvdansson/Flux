"""The point of the scene that lies under a place of the 3D view, on any tab and with the phone tilted.

    python tools/studio/groundat.py bonn:wide:.15:.95
    python tools/studio/groundat.py bonn:wide:.15:.95:3 0 -.6 --tilt -1 1

A place as the checks print it (ID, tall or wide, fractions from the left and from the top), and if wanted the tab, 1 to 3.
Then the heights of the ground in metres, usually 0. Prints where the eye stands and for each height the point x,d where the
line of sight meets it. Tells how far a quay wall, a bank or a field has to reach. pick.py lists what stands there instead.
"""
import argparse

import numpy as np

from common import version, versions
from phone import ground, pose, read_mesh


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('spot', metavar='ID:tall|wide:x:y[:tab]')
    parser.add_argument('heights', nargs='*', type=float, default=[0.], metavar='Z')
    parser.add_argument('--tilt', nargs=2, type=float, default=(0., 0.), metavar=('SIDE', 'UP'), help='-1 to 1 each')
    versions(parser)
    args = parser.parse_args()
    site, frame, x, y, *tab = args.spot.split(':')
    tab = float(tab[0])-1 if tab else 0
    mesh = read_mesh(site, frame == 'wide', version(site, args.base))
    print('eye {:.2f},{:.2f},{:.2f}'.format(*np.add(mesh.camera[3:6], pose(mesh, tab, args.tilt).move)))
    for height in args.heights:
        print('z {:g}: {:.2f},{:.2f}'.format(height, *ground(mesh, float(x), float(y), height, tab, args.tilt)))


if __name__ == '__main__':
    main()
