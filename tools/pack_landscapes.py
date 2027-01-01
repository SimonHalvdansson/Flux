"""Pack Cycles renders for Android and the scene studio. Requires Pillow with AVIF and WebP."""
import argparse
import json
from io import BytesIO
import re
from pathlib import Path
from shutil import copyfile
import struct
import subprocess
import sys
import zlib

from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
PHASES = ('evening', 'day', 'night', 'dawn', 'dusk')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_cache import catalog
from scene_paths import art
from render_memory import render_finished
CATALOG = {scene['id']:scene for scene in catalog()}


def bake_command(site, wide, blender='blender'):
    """Supersample both energy views or the single shared city image in Cycles."""
    cmd = [blender, '-b', '--factory-startup', '--python-exit-code', '1']
    if site == 'alpine':
        cmd.extend(['-P', 'tools/hillside.py', '-P', 'tools/export_hillside.py'])
    else:
        cmd.extend(['-P', 'tools/landscapes.py'])
    if CATALOG[site].get('collection') == 'Cities':
        # The wide city job writes the .blend, occlusion mask and depth mesh only.
        resolution = (1536, 43) if wide else (3657, 50)
    else:
        resolution = (2304, 48) if wide else (3900, 56)
    cmd.extend(['--', *map(str, resolution)])
    cmd.extend(['save'] if site == 'alpine' else [site, 'export'])
    if sys.platform == 'darwin':
        cmd.append('metal')
    if wide:
        cmd.append('wide')
    return cmd


def canopy_matte(alpha):
    """Bound the error to four levels and preserve the footprint of every stem.

    Transparent and opaque pixels stay exact. Keep a sliver of coverage at
    either end, so rounding never erases a fine branch or closes a gap.
    """
    return alpha.point([0] + [max(1, min(254, round(round(i*31/255)*255/31)))
                              for i in range(1, 255)] + [255])


def canopy_quality(wide, phase):
    # These colours are filtered and blended over the full-resolution still.
    # The two brightest exposures carry the most leaf detail.
    return (78 if wide else 80) if phase in ('day', 'evening') else 76


def split_canopy(frame, quality):
    """Keep libwebp's alpha-aware colour encoding, store the shared matte once.

    The encodings here have no ICC or EXIF chunks. VP8X describes the dimensions
    and ALPH carries the coverage. Each VP8 picture is still a valid opaque WebP
    on its own. The decoder inserts the two common chunks after the RIFF header.
    """
    stream = BytesIO()
    frame.save(stream, 'WEBP', quality=quality, method=6)
    data = stream.getvalue()
    if data[12:16] != b'VP8X' or data[30:34] != b'ALPH':
        raise ValueError('Expected a transparent WebP with a single ALPH chunk')
    size = struct.unpack_from('<I', data, 34)[0]
    end = 38 + size + size % 2
    if data[end:end+4] != b'VP8 ':
        raise ValueError('Missing WebP colour chunk')
    color = b'RIFF' + struct.pack('<I', len(data)-end+4) + b'WEBP' + data[end:]
    return data[12:end], color


def read_render(source, size, foreground=False):
    with Image.open(source) as image:
        if image.width < size[0] or image.height < size[1]:
            raise ValueError(f'{source} is too small for {size}')
        # Pillow resamples RGBA in premultiplied space. Bicubic avoids bright
        # halos against the sky around thin branches and the turbine railings.
        mode = 'RGBA' if foreground else 'RGB'
        frame = image.convert(mode).resize(size, Image.Resampling.BICUBIC)
    frame.info.clear()
    if foreground and size[1] > size[0]:
        top = round(size[1] * .22)
        if frame.getchannel('A').crop((0, 0, size[0], top)).getextrema()[1] > 5:
            raise ValueError(f'{source} has visible motion above the 22% crop')
        return frame.crop((0, top, size[0], size[1]))
    return frame


def encode_still(frame, quality):
    """Baseline, 8-bit 4:2:0 AVIF. Other profiles are not decoded on every phone."""
    # A city's painting is only seen before the 3D model has loaded and in the lighter renderer.
    # At twice the phone's size quality 60 can't be told from 70, and it saves a fifth.
    encoded = BytesIO()
    frame.save(encoded, 'AVIF', quality=quality, speed=4, max_threads=2, subsampling='4:2:0')
    return encoded.getvalue()


def simplify_city_corners(frame):
    """Reserve the encoder's detail for the union of the two camera crops."""
    # In the 2304 × 2438 master the portrait strip starts at x=579 and the
    # landscape strip at y=381. Stay on 64 px block boundaries, leaving at
    # least 55 px of full resolution past both crops for filtering and motion.
    assert frame.size == (2304, 2438)
    for x in (0, 1792):
        for top, bottom in ((0, 320), (2112, 2438)):
            box = (x, top, x+512, bottom)
            corner = frame.crop(box)
            colours = corner.resize((8, 5), Image.Resampling.BOX)
            frame.paste(colours.resize(corner.size, Image.Resampling.BILINEAR), box)


def trim_canopy(source, target, matte, height, steam):
    """Skip fully transparent tiles in the mobile draw, using a reserved depth.

    The depth grid covers the full camera, including sky cropped from the WebP.
    Shrink binary coverage with a box filter so even one-pixel stems are kept.
    Leave room for bilinear sampling, two-cell strides and drifting vapour.
    """
    grid = bytearray((source / 'canopy.mesh').read_bytes())
    nx, ny = struct.unpack_from('<HH', grid)
    if len(grid) != 4+2*(nx+1)*(ny+1):
        raise ValueError(f'Bad canopy depth grid in {source}')
    full = Image.new('L', (matte.width, height))
    full.paste(matte.point([0]+[255]*255), (0, height-matte.height))
    cells = full.resize((nx, ny), Image.Resampling.BOX)
    cells = cells.filter(ImageFilter.MaxFilter(13 if steam else 5))
    for i, coverage in enumerate(cells.tobytes()):
        if not coverage:
            # Zero is outside the camera's near plane.
            struct.pack_into('<H',grid,4+2*(i+i//nx),0)
    (target / 'canopy.mesh').write_bytes(grid)


def gallery_thumbnail(site, source, destination):
    # Rotating blades are present only in the full beauty render.
    if site in ('alpine', 'wind', 'offshore'):
        with Image.open(source / 'thumbnail.png') as beauty:
            frame = beauty.convert('RGB')
    else:
        with Image.open(source / 'hill_evening.png') as still:
            frame = still.convert('RGB')
        if CATALOG[site].get('collection') == 'Cities':
            # Crop the union of the two cameras to the portrait framing.
            width = round(frame.height * .47)
            left = (frame.width - width) // 2
            crop = (left, 0, left+width, frame.height)
            frame = frame.crop(crop)
            if CATALOG[site].get('vehicle'):
                # Blue is bridge masonry and railings in front of the vehicle.
                cover = Image.frombytes('RGB', (480,1024), (source/'motion.mask').read_bytes())
                visible = ImageOps.invert(cover.getchannel('B')).resize(frame.size, Image.Resampling.BILINEAR)
                with Image.open(source / 'actor_evening.png') as actor:
                    vehicle = actor.crop(crop)
                    frame.paste(vehicle, mask=ImageChops.multiply(vehicle.getchannel('A'), visible))
        else:
            with Image.open(source / 'wind_evening.png') as foliage:
                frame.paste(foliage, mask=foliage.getchannel('A'))
    gallery = destination / 'viewer' / 'thumbnails'
    gallery.mkdir(parents=True, exist_ok=True)
    thumb = ImageOps.fit(frame, (500, 686), method=Image.Resampling.LANCZOS)
    thumb.save(gallery / f'{site}.webp', quality=76, method=6)


def guard_bridge_towers(mask):
    """Keep the wide bus loop hidden in the masonry during linear filtering."""
    # One mask texel can span multiple pixels on a wide display. Extend
    # broad piers by a single tap horizontally, leaving thin suspension
    # cables and the height of the deck railing unchanged.
    padded = bytearray(mask)
    stride = 480*3
    for row in range(0,len(mask),stride):
        blue = mask[row+2:row+stride:3]
        for pier in re.finditer(b'\xff{12,}',blue):
            if pier.start():
                padded[row+3*(pier.start()-1)+2] = 255
            if pier.end() < 480:
                padded[row+3*pier.end()+2] = 255
    return padded


def pack_actor(source, target):
    """Crop the moving vehicle to a single shared rectangle in all five lights."""
    *path, width, height, focal = struct.unpack('<13f', (source/'actor.path').read_bytes())
    with Image.open(source/'actor_evening.png') as frame:
        left, top, right, bottom = frame.getchannel('A').getbbox()
        if min(left, top, frame.width-right, frame.height-bottom) < 3:
            raise ValueError(f'Clipped moving object in {source}')
        box = (left-3, top-3, right+3, bottom+3)
        # Offset from the resting contact point in the reference camera plane.
        x, y, z = path[3:6]
        bounds = ((box[0]/frame.width-.5)*width-x*focal/z,
                  (.5-box[1]/frame.height)*height-y*focal/z,
                  (box[2]-box[0])*width/frame.width, (box[3]-box[1])*height/frame.height)
    (target/'actor.path').write_bytes(struct.pack('<4s14f', b'FLXA', *path, *bounds))
    for phase in PHASES:
        with Image.open(source/f'actor_{phase}.png') as image:
            sprite = image.crop(box)
            sprite.save(target/f'actor_{phase}.webp', quality=92, method=6)


def pack(site, wide, destination, only=False):
    folder = Path('' if site == 'alpine' else site) / ('wide' if wide else '')
    source = ROOT / 'build' / 'mobile' / folder
    target = art(site, destination) / ('wide' if wide else '')
    if only:
        gallery_thumbnail(site, source, destination)
        return
    city = CATALOG[site].get('collection') == 'Cities'
    target.mkdir(parents=True, exist_ok=True)
    size = (1728, 1536) if wide else (1222, 2600)
    if city:
        size = (2304, 2438)
    if (source / 'villa.mesh').read_bytes()[:4] != b'FLX4':
        raise ValueError(f'Rebuild {site} geometry with export_hillside.py')
    copyfile(source / 'villa.mesh', target / 'villa.mesh')
    foreground = not city and site != 'offshore'
    water = CATALOG[site].get('water')
    if water or city:
        name = 'motion.mask' if city else 'water.mask'
        mask = (source / name).read_bytes()
        channels = 3 if city and (CATALOG[site].get('vehicle') or site == 'paris') else 2 if city or site == 'hydro' else 1
        if len(mask) != 480*1024*channels or (water and 255 not in mask[::channels]):
            raise ValueError(f'Invalid {name} for {site}')
        if site == 'paris' and not any(mask[2::3]):
            raise ValueError(f'No visible Eiffel Tower lights in {source}')
        if city and not any(mask[1::channels]) and not water:
            raise ValueError(f'No visible motion for {site}')
        if site == 'london' and wide:
            mask = guard_bridge_towers(mask)
        (target / name).write_bytes(zlib.compress(mask, level=9))
    # Cities have distinct depth and shoreline data but share the five bakes.
    if city and wide:
        return
    if CATALOG[site].get('vehicle'):
        pack_actor(source, target)
    matte = None
    for phase in PHASES:
        frame = read_render(source / f'hill_{phase}.png', size)
        if city:
            simplify_city_corners(frame)
        # Keep the old image readable in the studio during a long AVIF encode.
        quality = (64 if wide else 66) if phase in ('day','evening') else 62
        encoded = encode_still(frame, 60 if city else quality)
        (target / f'{phase}.avif').write_bytes(encoded)
        if not foreground:
            print(f'Encoded painting {phase}', flush=True)
            continue
        front = read_render(source / f'wind_{phase}.png', size, foreground=True)
        if matte is None:
            # Test registration at the full precision of the render.
            matte = front.getchannel('A')
            packed_matte = canopy_matte(matte)
            trim_canopy(source, target, matte, size[1], site in ('geothermal', 'coal', 'nuclear'))
        else:
            # A moving canopy between exposures would introduce fringes when
            # blending. Subpixel differences from path sampling are harmless.
            delta = ImageChops.difference(matte, front.getchannel('A'))
            if ImageStat.Stat(delta).mean[0] > .25:
                raise ValueError(f'Check {site} canopy registration for {phase}')
        front.putalpha(packed_matte)
        check, color = split_canopy(front, canopy_quality(wide, phase))
        if phase == PHASES[0]:
            header = check
            (target / 'canopy.alpha').write_bytes(header)
        elif check != header:
            raise ValueError('WebP coverage changed with the lighting')
        (target / f'wind_{phase}.webp').write_bytes(color)
        print(f'Encoded painting {phase}', flush=True)
    if not wide:
        gallery_thumbnail(site, source, destination)
    print(f'Packed {site} {"wide" if wide else "portrait"}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sites', nargs='+', choices=list(CATALOG))
    parser.add_argument('--camera', choices=('both', 'wide', 'portrait'), default='both')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--thumbnails-only', action='store_true')
    mode.add_argument('--bake', action='store_true', help='Run Blender before packing the selected cameras')
    parser.add_argument('--blender', default='blender', help='Blender executable for --bake')
    parser.add_argument('--prepared-portrait', type=json.loads, help=argparse.SUPPRESS)
    parser.add_argument('--destination', type=Path, default=ROOT, help='Stage a build in a separate directory')
    args = parser.parse_args()
    # Catch an incomplete Pillow build before starting a long Cycles bake.
    Image.init()
    required = {'WEBP'} if args.thumbnails_only else {'AVIF', 'WEBP'}
    if missing := required.difference(Image.SAVE):
        parser.error('Install Pillow 11.3 or later with ' + ' and '.join(sorted(missing)) + ' encoding support')
    for name in args.sites:
        for wide in (False, True):
            if args.thumbnails_only and wide:
                continue
            if not args.thumbnails_only and args.camera == ('portrait' if wide else 'wide'):
                continue
            if args.bake:
                command = None
                if args.prepared_portrait and not wide and CATALOG[name].get('collection') == 'Cities':
                    from render_pipeline import take_portrait
                    command = take_portrait(name, args.prepared_portrait, args.blender)
                subprocess.run(command or bake_command(name, wide, args.blender), cwd=ROOT, check=True)
                render_finished()
            pack(name, wide, args.destination, args.thumbnails_only)
