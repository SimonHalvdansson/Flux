"""Make the small pictures the app shows of a city that is not on the phone, one by evening light and one at night.

    python tools/pack_previews.py              every city of scene_packs.txt whose preview is missing or older than its pictures
    python tools/pack_previews.py aarhus oslo  these, whatever their age
    python tools/pack_previews.py --prune      delete previews of scenes that are part of the app, make none

Both keep the whole width and height of the painting, so the app can crop them for a phone and for a wide window. The lossless
render is used where it exists, otherwise the published picture.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

from PIL import Image

from pack_landscapes import read_render, simplify_city_corners
from scene_paths import ROOT, art, packs, preview

# Width, height and quality. By night there is less to see.
SIZES = {'evening': (864, 914, 44), 'night': (768, 813, 44)}


def make(site):
    total = 0
    for light, (width, height, quality) in SIZES.items():
        render = ROOT/'build/mobile'/site/f'hill_{light}.png'
        if render.is_file():
            frame = read_render(render, (2304, 2438))
            simplify_city_corners(frame)
        else:
            frame = Image.open(art(site)/f'{light}.avif').convert('RGB')
        small = frame.resize((width, height), Image.LANCZOS)
        encoded = BytesIO()
        small.save(encoded, 'AVIF', quality=quality, speed=5, max_threads=2, subsampling='4:2:0')
        target = preview(site, light == 'night')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encoded.getbuffer())
        total += encoded.getbuffer().nbytes
    return site, total


def stale(site):
    pictures = [art(site)/f'{light}.avif' for light in SIZES]
    previews = [preview(site), preview(site, True)]
    return any(not p.is_file() or p.stat().st_mtime < s.stat().st_mtime for p, s in zip(previews, pictures))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='*')
    parser.add_argument('--prune', action='store_true')
    parser.add_argument('--jobs', type=int, default=3)
    args = parser.parse_args()
    optional = [site for scenes in packs().values() for site in scenes]
    sites = args.sites or ([] if args.prune else [site for site in optional if stale(site)])
    with ThreadPoolExecutor(args.jobs) as pool:
        for site, size in pool.map(make, sites):
            print(f'{site}: {size/1000:.0f} kB', flush=True)
    folder = preview('x').parent
    names = {f'{site}{end}.avif' for site in optional for end in ('', '-night')}
    extra = [f for f in folder.glob('*.avif') if f.name not in names]
    if args.prune:
        for file in extra:
            file.unlink()
    files = [f for f in folder.glob('*.avif') if f.name in names]
    print(f'{len(files)} of {len(names)} previews, {sum(f.stat().st_size for f in files)/1e6:.1f} MB'
          + (f', {len(extra)} no longer needed' if extra and not args.prune else ''))


if __name__ == '__main__':
    main()
