"""All scenes of the app on a few sheets, to compare them with each other.

    python tools/studio/overview.py                 in the evening
    python tools/studio/overview.py night           in another light
    python tools/studio/overview.py day bonn ghent  only these

Writes sheets/overview-1.jpg and so on, 45 scenes on each in the order of the catalog. Every cell holds what a phone shows and as
much again beside it.
"""
from functools import partial
import sys

from PIL import Image

from common import LIGHTS, art, each, explain, grid, label, published, save


def cell(light, site):
    with Image.open(art(site)/f'{light}.avif') as image:
        k = image.height/2438
        return label(image.convert('RGB').crop([round(v*k) for v in (352, 560, 1952, 2000)]).resize((300, 270), Image.Resampling.LANCZOS), site)


def main(light, sites, on_a_sheet=45):
    cells = list(each(partial(cell, light), sites, 6))
    for i in range(0, len(cells), on_a_sheet):
        print(save(grid(cells[i:i+on_a_sheet], 5, 0), 'sheets', f'overview-{i//on_a_sheet+1}.jpg'), *sites[i:i+on_a_sheet])


if __name__ == '__main__':
    explain(__doc__)
    light = sys.argv.pop(1) if sys.argv[1:2] and sys.argv[1] in LIGHTS else 'evening'
    main(light, sys.argv[1:] or published())
