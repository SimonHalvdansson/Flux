"""The last tab of several finished scenes on one sheet, by night and by day.

    python tools/studio/tabs.py bonn ghent delft

Takes sheets/lasttab-ID.jpg, which accept.py and lasttab.py write, and puts two strips of each on sheets/tabs.jpg: by night
with the phone tilted left, by day with the phone tilted right.
"""
import sys

from PIL import Image

from common import STUDIO, explain, grid, label, save


def draw(sites):
    rows = []
    for site in sites:
        image = Image.open(STUDIO/f'sheets/lasttab-{site}.jpg')
        step = (image.height+4)//4
        rows += [label(image.crop((0, i*step, image.width, (i+1)*step-4)), site) for i in (0, 3)]
    return save(grid(rows, 1, back='black'), 'sheets', 'tabs.jpg')


if __name__ == '__main__':
    explain(__doc__, 1)
    print(draw(sys.argv[1:]))
