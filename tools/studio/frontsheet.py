"""A redrawn foreground beside the old one.

    python tools/preview_scene.py bonn --tag=-before            before the first change
    python tools/preview_scene.py bonn --phases evening day night   when it is drawn
    python tools/studio/frontsheet.py bonn

Writes sheets/front-ID.jpg: the phone in the evening, at night and by day, the whole frame by day, and the whole frame in the
evening as it was before. Below them the lower half of the new evening picture, large. A second word after the ID takes
new pictures with a tag of their own, such as -b.
"""
import sys

from PIL import Image

from common import PREVIEWS, explain, label, save

WIDTH, HEIGHT = 1500, 560


def draw(site, tag=''):
    row = []
    for kind in (f'phone-evening{tag}', f'phone-night{tag}', f'phone-day{tag}', f'full-day{tag}', 'full-evening-before'):
        path = PREVIEWS/f'{site}-{kind}.jpg'
        if not path.is_file():
            print('missing', path.name)
            continue
        image = Image.open(path).convert('RGB')
        row.append(label(image.resize((round(image.width*HEIGHT/image.height), HEIGHT), Image.Resampling.LANCZOS), kind))
    front = Image.open(PREVIEWS/f'{site}-full-evening{tag}.jpg').convert('RGB')
    front = front.crop((0, int(front.height*.42), front.width, int(front.height*.99)))
    front = front.resize((WIDTH, round(WIDTH*front.height/front.width)), Image.Resampling.LANCZOS)
    sheet = Image.new('RGB', (max(WIDTH, sum(image.width+4 for image in row)), HEIGHT+4+front.height), '#111')
    x = 0
    for image in row:
        sheet.paste(image, (x, 0))
        x += image.width+4
    sheet.paste(front, (0, HEIGHT+4))
    return save(sheet, 'sheets', f'front-{site}.jpg')


if __name__ == '__main__':
    explain(__doc__, 1)
    print(draw(*sys.argv[1:3]))
