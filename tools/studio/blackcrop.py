"""Close-ups of single places, the model on the left and its painting on the right.

    python tools/studio/blackcrop.py bonn:tall:.369:.612 bonn:wide:.15:.95
    python tools/studio/blackcrop.py --light night --app bonn:tall:.5:.7

Takes places as the checks print them: ID, then the phone's frame (tall) or the landscape view (wide), then the fractions
from the left and from the top. Shows the bake on the stage, else the published version. Writes sheets/blackcrop.jpg, three
places to a row.
"""
import argparse

from common import LIGHTS, cut, grid, label, save, scenes, version, versions
from phone import pair


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('spots', nargs='+', metavar='ID:tall|wide:x:y')
    parser.add_argument('--light', choices=LIGHTS, default='day')
    versions(parser)
    args = parser.parse_args()
    known, pairs, cells = scenes(), {}, []
    for spot in args.spots:
        site, frame, x, y = spot.split(':')[:4]
        if (site, frame) not in pairs:
            pairs[site, frame] = pair(site, known[site], frame == 'wide', args.light, 2200, version(site, args.base))
        both = grid([cut(image, float(x)*image.width, float(y)*image.height, 130) for image in pairs[site, frame]], 2)
        cells.append(label(both, spot))
    print(save(grid(cells, 3, 8), 'sheets', 'blackcrop.jpg'))


if __name__ == '__main__':
    main()
