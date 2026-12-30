"""Store the studio's copies of the scenes as xz instead of gzip: half the size, the same bytes inside.

    python tools/studio/repack_models.py            every ID.glb.gz in the cache of the studio
    python tools/studio/repack_models.py bonn bonn-wide

New exports are xz already, so this is for caches from before December 2026. The old file goes only after the new one was unpacked
and compared. Only files that this queue has written are touched, and not the scene that is being baked. Prints
the sizes before and after.
"""
from concurrent.futures import ThreadPoolExecutor
import gzip
import lzma
import os
import sys
import time

from common import began, busy, explain, queue
from scene_cache import CACHE


def pack(old):
    """Sizes before and after, or nothing when the file stays."""
    before, name, data = old.stat(), old.name.removesuffix('.glb.gz'), queue()
    if before.st_mtime < began(data) or name.removesuffix('-wide') in busy(data):
        return 0, 0
    raw = gzip.decompress(old.read_bytes())
    small = lzma.compress(raw, preset=4)
    if lzma.decompress(small) != raw:
        raise SystemExit(f'{name} does not unpack to the same bytes')
    new = old.with_suffix('.packing')
    new.write_bytes(small)
    os.utime(new, ns=(before.st_atime_ns, before.st_mtime_ns))
    # The baker may have exported this scene again meanwhile.
    if old.stat().st_mtime_ns != before.st_mtime_ns:
        new.unlink()
        return 0, 0
    os.replace(new, old.with_suffix('.xz'))
    old.unlink()
    return before.st_size, len(small)


def main(names):
    files, begun = sorted(f for f in CACHE.glob('*.glb.gz') if not names or f.name.removesuffix('.glb.gz') in names), time.time()
    with ThreadPoolExecutor(3) as pool:
        sizes = [pair for pair in pool.map(pack, files) if pair[0]]
    print(f'{len(sizes)} of {len(files)} models packed, {sum(a for a, _ in sizes)/1e6:.0f} -> {sum(b for _, b in sizes)/1e6:.0f} MB in {time.time()-begun:.0f} s')


if __name__ == '__main__':
    explain(__doc__)
    main(set(sys.argv[1:]))
