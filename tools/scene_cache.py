"""Locate the artist's source blends and scene studio cache.

Large working files may live on a separate disk. Prefer a local rebuild
over a matching archived source, and never write caches into the APK.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT/'viewer/catalog.json'
DRAFTS = ROOT/'viewer/drafts'
location = ROOT/'viewer/.cache-path'
CACHE = Path(location.read_text(encoding='utf-8-sig').strip()) if location.exists() else ROOT/'build/review'


def source_blend(site, wide):
    folder = ROOT/('build/hillside' if site == 'alpine' else 'build/mobile/'+site)
    local = folder/('wide' if wide else '')/('Hillside.blend' if site == 'alpine' else site+'.blend')
    if local.is_file():
        return local
    return CACHE/'sources'/(site+('-wide' if wide else '')+'.blend')


def viewer_model(name):
    """The studio's packed copy of a scene: xz, or gzip from an older export."""
    model = CACHE/(name+'.glb.xz')
    older = CACHE/(name+'.glb.gz')
    if older.is_file() and not (model.is_file() and model.stat().st_mtime_ns >= older.stat().st_mtime_ns):
        return older
    return model


def drafts():
    """Scenes in progress, one JSON file each so several can be drawn at once.

    'catalog' becomes the entry in viewer/catalog.json and 'sky' the preset in
    city_skies.py when the scene ships. Delete the draft at that point.
    """
    found = {}
    for path in sorted(DRAFTS.glob('*.json')):
        draft = json.loads(path.read_text(encoding='utf8'))
        found[draft['catalog']['id']] = draft
    return found


def catalog(unfinished=True):
    """Every published scene in app order, followed by the drafts."""
    entries = json.loads(CATALOG.read_text(encoding='utf8'))
    if unfinished:
        known = {entry['id'] for entry in entries}
        entries.extend(draft['catalog'] for key,draft in drafts().items() if key not in known)
    return entries
