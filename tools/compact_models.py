"""Optional lossless final pass for the shipping meshes. No Blender bake needed.

    python -m pip install zopfli
    python tools/compact_models.py solar city
    python tools/compact_models.py --narrow solar city
    python tools/compact_models.py --destination build/iteration/stage nuclear

Use after the last sample repair. This takes longer than the ordinary zlib
encoder. --narrow tries the FLM4 byte layout. Both produce identical GPU data.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial

from scene_cache import catalog
from scene_paths import ROOT, art
from model_layers import TWO_SETS
from model_streams import HEADER, decoded, encode


def compact(data, compress, *, narrow=False):
    header = data[:HEADER.size]
    raw = decoded(data)
    result = encode(header, raw, partial(compress, numiterations=5), compact=narrow or data[:4] == b'FLM4')
    if decoded(result) != raw:
        raise ValueError('The decoded model changed')
    return result if len(result) < len(data) else data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sites', nargs='+', choices=[s['id'] for s in catalog(unfinished=False)])
    parser.add_argument('--destination', type=Path, default=ROOT)
    parser.add_argument('--narrow', action='store_true', help='Try FLM4 signed byte deltas')
    args = parser.parse_args()
    try:
        from zopfli.zlib import compress
    except ImportError:
        parser.error('Install the optional encoder with python -m pip install zopfli')
    for site in args.sites:
        base = art(site, args.destination)
        for folder in (base, base/'wide') if site in TWO_SETS else (base,):
            path = folder/'live/mesh.bin'
            original = path.read_bytes()
            smaller = compact(original, compress, narrow=args.narrow)
            if len(smaller) < len(original):
                with TemporaryDirectory(dir=folder) as temp:
                    file = Path(temp)/'mesh.bin'
                    file.write_bytes(smaller)
                    file.replace(path)
            print(path, len(original), '->', len(smaller), flush=True)


if __name__ == '__main__':
    main()
