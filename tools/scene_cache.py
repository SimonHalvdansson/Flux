"""Locate the artist's source blends and scene studio cache.

Large working files may live on a separate disk. Prefer a local rebuild
over a matching archived source, and never write caches into the APK.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
location = ROOT/'viewer/.cache-path'
CACHE = Path(location.read_text(encoding='utf-8-sig').strip()) if location.exists() else ROOT/'build/review'


def source_blend(site, wide):
    folder = ROOT/('build/hillside' if site == 'alpine' else 'build/mobile/'+site)
    local = folder/('wide' if wide else '')/('Hillside.blend' if site == 'alpine' else site+'.blend')
    if local.is_file():
        return local
    return CACHE/'sources'/(site+('-wide' if wide else '')+'.blend')
