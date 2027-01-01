"""Matched before/after views from the Android assets, with links to full resolution.

    python tools/studio/compare.py bonn ghent
    python tools/studio/compare.py --save bridges bonn ghent
    python tools/studio/compare.py --app --before bridges --name final bonn ghent
    python tools/studio/compare.py --zoom bonn:wide:0.71:0.48 --name detail bonn

By default the published version is on the left and the stage on the right.
--save keeps one copy of the published assets under build/studio/before.
A sheet never triggers Blender or submits work to the queue.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from common import HERE, LIGHTS, ROOT, STAGE, STUDIO, art, cut, files, scenes, shown, versions, weight
from phone import painting, read_mesh, view
from review_io import latest, location, queue_view, replace_text, stamps, writing
from screen import short

# Four comparisons fit across a single landscape page. Keep one last-tab
# inspection so the sheet also tests what lies beyond the reference camera.
SHOTS = [('Day', False, 'day', 0, (0, 0)), ('Evening', True, 'evening', 0, (0, 0)),
         ('Night', False, 'night', 0, (0, 0)), ('Far tab', True, 'day', 2, (1, -1))]
PAPER, INK, DIM = '#f7f6f2', '#1b2929', '#435959'
DEFAULT_HEIGHT = 252


def batch_name(word):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', word):
        raise argparse.ArgumentTypeError('use a short name with letters, numbers, hyphens or underscores')
    return word


def preserve(sites, destination, source=ROOT):
    """A copy survives publication. Alpine shares a directory with other scenes."""
    if destination.exists():
        raise ValueError(f'{shown(destination)} already exists, choose another name')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as name:
        scratch = Path(name)/'before'
        for site in sites:
            folder, target = art(site, source), art(site, scratch)
            before = stamps(site, source)
            if not (folder/'live/mesh.bin').is_file():
                raise ValueError(f'{site} has no published model to save')
            for path in files(folder):
                (target/path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(folder/path, target/path)
            thumb = Path('viewer/thumbnails')/(site+'.webp')
            (scratch/thumb).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source/thumb, scratch/thumb)
            if stamps(site, source) != before:
                raise RuntimeError(f'{site} changed while saving the reference')
        (scratch/'scenes.json').write_text(json.dumps(sites, indent=1)+'\n', encoding='utf8')
        scratch.rename(destination)


def camera_spot(word):
    try:
        site, axis, x, y = word.split(':')
        x, y = float(x), float(y)
        if axis in ('tall', 'wide') and 0 <= x <= 1 and 0 <= y <= 1:
            return site, axis == 'wide', x, y
    except ValueError:
        pass
    raise argparse.ArgumentTypeError('use ID:tall:x:y or ID:wide:x:y with x and y between 0 and 1')


def spots(site, result):
    """Keep the tab and tilt on which the probe saw a gap."""
    for f in result.get('findings', ()):
        line = f['detail']
        hit = re.search(r'(wide|tall) ([\d.]+),([\d.]+), tab ([123]), tilt \((-?\d), (-?\d)\)', line)
        if hit:
            axis, x, y, tab, a, b = hit.groups()
            yield f['check'], axis == 'wide', float(x), float(y), int(tab)-1, (int(a), int(b))
        for hit in re.finditer(rf'{re.escape(site)}:(wide|tall):([01]\.\d+):([01]\.\d+)', line):
            axis, x, y = hit.groups()
            yield f['check'], axis == 'wide', float(x), float(y), 0, (0, 0)


def font(size, bold=False):
    for path in (('segoeuib.ttf' if bold else 'segoeui.ttf'),
                 '/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',
                 'DejaVuSans'+('-Bold' if bold else '')+'.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def join(images):
    a, b = images
    if a.size != b.size:
        raise ValueError(f'camera dimensions differ, {a.size} and {b.size}')
    result = Image.new('RGB', (a.width*2+4, a.height), PAPER)
    result.paste(a)
    result.paste(b, (a.width+4, 0))
    return result


def card(scene, sources, dest, pixels, shots, zoom, use_painting=False):
    """Write just one full-size pair at a time and keep small frames for the contact sheet."""
    site = scene['id']
    evidence = latest(site, sources[1]) or {}
    picture_dir = dest/site
    picture_dir.mkdir(exist_ok=True)
    meshes = {}
    initial = [stamps(site, path) for path in sources]
    if not all((art(site, path)/'live/mesh.bin').is_file() for path in sources):
        raise ValueError(f'{site} needs both versions, use --save before publishing')
    change = weight(art(site, sources[1]))-weight(art(site, sources[0]))
    verdict = short(evidence) if evidence else 'Unscreened'
    meta = dict(id=site, name=scene['name'], delta=change, verdict=verdict,
                flags=evidence.get('findings', []), views=[])
    cells = []

    def draw(path, wide, light, tab, tilt, size):
        if use_painting:
            image = painting(scene, wide, light, path)
            image.thumbnail((size, size), Image.Resampling.LANCZOS)
            return image
        key = (path, wide)
        if key not in meshes:
            folder = art(site, path)
            if not (folder/('wide' if wide else '')/'villa.mesh').is_file():
                raise ValueError(f'{site} missing camera in {shown(path)}')
            meshes[key] = read_mesh(site, wide, path)
        return view(meshes[key], light, size, tab, tilt)

    def store(title, image, slug, extra=False):
        file = picture_dir/(slug+'.jpg')
        image.save(file, quality=94, subsampling=0)
        preview = image.resize((round(image.width*DEFAULT_HEIGHT/image.height), DEFAULT_HEIGHT),
                               Image.Resampling.LANCZOS)
        thumb = file.with_name(slug+'-small.jpg')
        preview.save(thumb, quality=90)
        meta['views'].append(dict(title=title, full=file.relative_to(dest).as_posix(),
                                  small=thumb.relative_to(dest).as_posix(), detail=extra,
                                  ratio=round(image.width/image.height, 4)))
        if not extra:
            cells.append(preview)

    for number, (title, wide, light, tab, tilt) in enumerate(shots):
        images = [draw(path, wide, light, tab, tilt, pixels) for path in sources]
        store(title, join(images), f'{number+1}-{light}')
    if not use_painting:
        details = [('Detail', wide, x, y, 0, (0, 0)) for name, wide, x, y in zoom if name == site]
        if not details:
            details = list(spots(site, evidence))[:2]
        for i, (label, wide, x, y, tab, tilt) in enumerate(details):
            part = []
            for path in sources:
                picture = draw(path, wide, 'day', tab, tilt, max(2400, pixels))
                part.append(cut(picture, picture.width*x, picture.height*y, 182))
            axis = 'wide' if wide else 'tall'
            store(f'{label} · {axis} · tab {tab+1} · {x:.3f}, {y:.3f}', join(part), f'detail-{i+1}', True)
    if initial != [stamps(site, path) for path in sources]:
        raise RuntimeError(f'{site} changed while the sheet was being drawn')
    return meta, cells


def sheet(rows, page, dest):
    widths = [max(im.width for im in group) for group in zip(*(cells for _, cells in rows))]
    gap, margin, head = 16, 28, 48
    row_height = DEFAULT_HEIGHT+68
    image = Image.new('RGB', (sum(widths)+gap*(len(widths)-1)+2*margin, head+row_height*len(rows)+24), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((margin, 10), 'Flux    /    Scene review', font=font(21, True), fill=INK)
    draw.text((image.width-margin, 13), f'Before    /    After          {page:02}', font=font(19), fill=DIM, anchor='ra')
    for row, (info, cells) in enumerate(rows):
        x, y = margin, head+row*row_height
        draw.line((x, y, image.width-margin, y), fill='#c7d2cf', width=1)
        draw.text((margin, y+10), info['name'], font=font(22, True), fill=INK)
        status = f"{info['delta']/1000:+,.0f} kB     {info['verdict']}"
        draw.text((image.width-margin, y+12), status, font=font(18), fill=DIM, anchor='ra')
        for cell, block, item in zip(cells, widths, info['views']):
            left = x+(block-cell.width)//2
            image.paste(cell, (left, y+43))
            draw.text((left, y+44+DEFAULT_HEIGHT), item['title'], font=font(14), fill=DIM)
            x += block+gap
    path = dest/f'contact-{page:02}.jpg'
    image.save(path, quality=92, subsampling=0)
    return path


def render(sites, sources, dest, pixels=1920, zoom=(), use_painting=False, lights=None):
    shots = SHOTS
    if use_painting:
        shots = [*SHOTS[:3], ('Dawn', True, 'dawn', 0, (0, 0))]
    if lights:
        shots = [(light.title()+(' landscape' if wide else ' portrait'), wide, light, 0, (0, 0))
                 for light in lights for wide in (False, True)]
    catalog = scenes()
    dest.mkdir(parents=True, exist_ok=True)
    cards, pages = [], []
    for index in range(0, len(sites), 4):
        rows = []
        for site in sites[index:index+4]:
            if STAGE in sources and site in writing(queue_view()[0]):
                raise RuntimeError(f'{site} is still being written')
            row = card(catalog[site], sources, dest, pixels, shots, zoom, use_painting)
            rows.append(row)
            cards.append(row[0])
        contact = sheet(rows, len(pages)+1, dest)
        pages.append(contact.name)
        print(shown(contact), flush=True)
    data = dict(before=location(sources[0]), after=location(sources[1]),
                kind='Paintings' if use_painting else '3D models', pages=pages, scenes=cards)
    replace_text(dest/'index.json', json.dumps(data, ensure_ascii=False, indent=1)+'\n')
    template = (HERE/'compare.html').read_text(encoding='utf8')
    embedded = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    replace_text(dest/'index.html', template.replace('/*RESULTS*/', embedded))
    return dest/'index.html'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    versions(parser)
    parser.add_argument('--name', type=batch_name, default='current')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--save', type=batch_name, metavar='NAME')
    mode.add_argument('--before', type=batch_name, metavar='NAME')
    mode.add_argument('--against', type=Path, metavar='PATH')
    parser.add_argument('--pixels', type=int, default=1920)
    parser.add_argument('--zoom', type=camera_spot, action='append', default=[], metavar='ID:tall:x:y')
    parser.add_argument('--paintings', action='store_true')
    parser.add_argument('--lights', type=lambda s: s.split(','), help='comma-separated lights, both views per light')
    args = parser.parse_args()
    known = scenes()
    sites = list(dict.fromkeys(args.sites))
    if any(key not in known for key in sites) or any(spot[0] not in sites for spot in args.zoom):
        parser.error('use catalog IDs and include each zoomed scene')
    if args.lights and (len(args.lights) > 5 or any(k not in LIGHTS for k in args.lights)):
        parser.error('choose up to five lights from '+', '.join(LIGHTS))
    if not 960 <= args.pixels <= 4096:
        parser.error('use 960 to 4096 pixels')
    if args.paintings and args.zoom:
        parser.error('zoom uses a model camera')
    try:
        if args.save:
            if args.base and args.base.resolve() != ROOT:
                parser.error('--save takes the current published copy')
            path = STUDIO/'before'/args.save
            preserve(sites, path)
            print(shown(path))
            return
        before = STUDIO/'before'/args.before if args.before else (args.against or ROOT).resolve()
        after = (args.base or STAGE).resolve()
        if before == after:
            parser.error('choose a saved --before or --against reference to compare with the app')
        print(shown(render(sites, (before, after), STUDIO/'compare'/args.name, args.pixels,
                           args.zoom, args.paintings, args.lights)))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, str(error)+'\n')


if __name__ == '__main__':
    main()
