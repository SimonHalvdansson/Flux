"""Boards of several finished scenes, three to a sheet: models beside paintings.

    python tools/studio/boards.py bonn ghent delft

Takes the boards that accept.py has written to build/studio/reports and writes sheets/boards-1.jpg and so on. Top row of a
scene: the model in all five lights on the phone, then the painting in the evening and by day. Middle: the model in
landscape by day, in the evening, at night and at dawn. Below: the same on the last tab with the phone tilted.
"""
import sys

from PIL import Image

from common import STUDIO, explain, grid, out, save

WIDTH = 1180


def draw(sites, at_once=3):
    for old in out('sheets', 'boards').parent.glob('boards-*.jpg'):
        old.unlink()
    for i in range(0, len(sites), at_once):
        rows = []
        for site in sites[i:i+at_once]:
            board = Image.open(STUDIO/f'reports/{site}.jpg').convert('RGB')
            rows.append(board.resize((WIDTH, round(board.height*WIDTH/board.width)), Image.Resampling.LANCZOS))
        yield save(grid(rows, 1, 6, '#c33'), 'sheets', f'boards-{i//at_once+1}.jpg'), sites[i:i+at_once]


if __name__ == '__main__':
    explain(__doc__, 1)
    for path, sites in draw(sys.argv[1:]):
        print(path, *sites)
