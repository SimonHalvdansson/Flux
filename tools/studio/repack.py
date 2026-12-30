"""Store the lossless renders of published scenes tighter, with the same pixels.

    python tools/studio/repack.py bonn ghent
    python tools/studio/repack.py --jobs 2          every published scene

Blender writes PNG files at the lowest compression. This packs the pixels of build/mobile/ID/hill_*.png again at the highest one and
build/models/ID/charts.npz likewise, which saves about a third. The new file takes the place of the old one only after it was
read back from the disk and compared: same pixels, same other contents. Name and date stay. Only files that this queue has
written are touched, and none of a scene that is being baked. Done files are skipped. Prints what was saved and any trouble.
"""
import argparse
import io
import os
import shutil
import struct
import time
import zipfile

import numpy as np
from PIL import Image

from common import PASSES, RENDERS, ROOT, began, busy, each, published, queue, snapshot


def chunks(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG file')
    at, found = 8, []
    while at < len(data):
        size = struct.unpack_from('>I', data, at)[0]
        found.append((data[at+4:at+8], data[at:at+12+size]))
        at += 12+size
    if at != len(data) or found[-1][0] != b'IEND':
        raise ValueError('cut off')
    return found


def replace(path, new, check):
    """Write beside the file, read back, compare, then swap. Returns the bytes saved."""
    old, part = path.stat(), path.with_name(path.name+'.repack')
    try:
        with part.open('wb') as file:
            file.write(new)
            file.flush()
            os.fsync(file.fileno())
        if not check(part.read_bytes()):
            raise ValueError('did not come back the same')
        os.chmod(part, old.st_mode & 0o777)
        os.utime(part, ns=(old.st_atime_ns, old.st_mtime_ns))
        now = path.stat()
        if (now.st_mtime_ns, now.st_size, now.st_ino) != (old.st_mtime_ns, old.st_size, old.st_ino):
            raise ValueError('changed meanwhile')
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)
    return old.st_size-len(new)


def png(path):
    data = path.read_bytes()
    parts = chunks(data)
    if next(raw for kind, raw in parts if kind == b'IDAT')[8:10] == b'\x78\xda':
        return 0  # packed at the highest level already
    with Image.open(io.BytesIO(data)) as image:
        image.load()
        shape, pixels = (image.mode, image.size), np.asarray(image)
        packed = io.BytesIO()
        image.save(packed, 'PNG', compress_level=9)
    fresh = chunks(packed.getvalue())
    if fresh[0] != parts[0]:
        raise ValueError('another header')
    # Everything but the pixels stays as it was.
    body = b''.join(raw for kind, raw in fresh if kind == b'IDAT')
    first = next(i for i, (kind, _) in enumerate(parts) if kind == b'IDAT')
    rest = [(kind, raw) for kind, raw in parts if kind != b'IDAT']
    new = b''.join([data[:8], *(raw for _, raw in rest[:first]), body, *(raw for _, raw in rest[first:])])

    def check(back):
        with Image.open(io.BytesIO(back)) as image:
            image.load()
            return ((image.mode, image.size) == shape and np.array_equal(np.asarray(image), pixels)
                    and [part for part in chunks(back) if part[0] != b'IDAT'] == rest)
    return replace(path, new, check) if len(new) < len(data) else 0


def npz(path):
    data = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if any(info.compress_type != zipfile.ZIP_STORED for info in archive.infolist()):
            return 0
        contents = {name: archive.read(name) for name in archive.namelist()}
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in contents.items():
            archive.writestr(name, content)
    new = packed.getvalue()

    def check(back):
        with zipfile.ZipFile(io.BytesIO(back)) as archive:
            return archive.testzip() is None and {name: archive.read(name) for name in archive.namelist()} == contents
    return replace(path, new, check) if len(new) < len(data) else 0


def scene(job):
    site, since = job
    saved, notes = 0, []
    for path in [*sorted((RENDERS/site).glob('hill_*.png')), *sorted((RENDERS/site/'wide').glob('hill_*.png')), PASSES/site/'charts.npz']:
        if not path.is_file() or path.is_symlink() or path.stat().st_mtime < since:
            continue
        if site in busy(queue()):
            notes.append('is being baked')
            break
        if shutil.disk_usage(ROOT).free < 2e9:
            notes.append('the disk is full')
            break
        try:
            saved += (png if path.suffix == '.png' else npz)(path)
        except Exception as error:
            # The old file is still there.
            notes.append(f'{path.name}: {type(error).__name__} {error}')
    return site, saved, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='*', metavar='ID')
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    sites = args.sites or [scene['id'] for scene in snapshot()['scenes'] if scene['live'] and scene['state'] in ('live', 'waiting')]
    live, since, begun, total, trouble = set(published()), began(queue()), time.time(), 0, 0
    jobs = [(site, since) for site in sites if site in live]
    for i, (site, saved, notes) in enumerate(each(scene, jobs, args.jobs), 1):
        total += saved
        trouble += bool(notes)
        if notes or saved and i % 10 == 0:
            print(time.strftime('%H:%M'), i, 'of', len(jobs), site, f'{total/1e9:.2f} GB saved', *notes, flush=True)
    print(f'{len(jobs)} scenes, {total/1e9:.2f} GB saved, {trouble} with trouble, {(time.time()-begun)/60:.0f} min')


if __name__ == '__main__':
    main()
