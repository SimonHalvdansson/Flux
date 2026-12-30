"""The previews of a scene side by side.

    python tools/studio/look.py bonn                        whole frame and phone in the evening, phone at night, frame by day
    python tools/studio/look.py bonn full-dawn far-evening  other pictures from build/previews

A picture is named by what stands between "ID-" and ".jpg" in build/previews. preview_scene.py makes them. Writes
sheets/look-ID.jpg.
"""
import sys

from PIL import Image

from common import PREVIEWS, explain, label, save

USUAL = 'full-evening', 'phone-evening', 'phone-night', 'full-day'
HEIGHT = 720


def draw(site, kinds=USUAL):
    strip = []
    for kind in kinds:
        path = PREVIEWS/f'{site}-{kind}.jpg'
        if not path.is_file():
            print('missing', path.name)
            continue
        image = Image.open(path).convert('RGB')
        strip.append(label(image.resize((round(image.width*HEIGHT/image.height), HEIGHT), Image.Resampling.LANCZOS), f'{site} {kind}'))
    if not strip:
        raise FileNotFoundError(f'No previews of {site}. Make them with preview_scene.py {site} --phases evening day night')
    sheet = Image.new('RGB', (sum(image.width+4 for image in strip)-4, HEIGHT), '#111')
    x = 0
    for image in strip:
        sheet.paste(image, (x, 0))
        x += image.width+4
    return save(sheet, 'sheets', f'look-{site}.jpg')


if __name__ == '__main__':
    explain(__doc__, 1)
    print(draw(sys.argv[1], sys.argv[2:] or USUAL))
