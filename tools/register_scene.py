"""Move a finished draft city into the app, the studio catalog and the asset tests.

    python tools/register_scene.py bonn --stage build/iteration/stage --pack de_cologne
    python tools/register_scene.py bonn --stage build/iteration/stage --pack de_cologne --dry-run

Copies the staged art and thumbnail, then adds the entry to viewer/catalog.json,
city_skies.py, model_layers.TREE_ROWS, AppearancePreferences.Scene, the strings,
SceneAssetsTest and scene_packs.txt. Every text edit is worked out before the first
file is written.

The art goes straight into the folder of its pack, see scene_paths.py. Without --pack
the script names the packs of the same country and stops. A new name starts a new pack,
and "app" ships the city with the app.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from scene_cache import DRAFTS, catalog, drafts
from scene_paths import APP, MOST_PACKS, TABLE, art, pack_folder, packs, preview, size

KOTLIN = 'app/src/{}/java/io/github/simonhalvdansson/flux/{}.kt'
LIGHTS = ('dawn', 'day', 'dusk', 'evening', 'night')
FILES = {*(f'{folder}{light}.avif' for light in LIGHTS for folder in ('', 'live/')),
         'live/mesh.bin', 'villa.mesh', 'motion.mask', 'wide/villa.mesh', 'wide/motion.mask'}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one match for {old!r}, found {text.count(old)}')
    return text.replace(old, new)


def choose(site, name):
    """Stop unless the new city has a pack that can take it, and name the packs of its country."""
    table = packs()
    if name == 'app' or name in table:
        return
    if name and re.fullmatch('[a-z][a-z0-9_]*', name) and len(table) < MOST_PACKS:
        return print(f'{name} is a new pack')
    towns = json.loads((ROOT/'viewer/roadmap.json').read_text(encoding='utf8'))['cities']
    country = {town.get('scene'): town['country'] for town in towns}
    near = [pack for pack, scenes in table.items() if site in country and country[site] in map(country.get, scenes)]
    print(f'Choose a pack for {site} with --pack.', f'These have cities in {country[site]}:' if near else 'All packs:')
    for pack in near or table:
        print(f'  {pack:18}{sum(size(art(s)) for s in table[pack])/1e6:5.0f} MB  {" ".join(table[pack])}')
    sys.exit(f'Another name (small letters, digits, underscores) starts a new pack, of {MOST_PACKS} at most. '
             '"app" ships the city with the app.')


def edits(site, draft, water, pack):
    entry, sky = dict(draft['catalog']), draft['sky']
    name, key = entry['name'], site.upper()
    # New cities follow the last one in every list.
    previous = catalog(unfinished=False)[-1]['id']

    def read(path):
        return (ROOT/path).read_text(encoding='utf8')

    path = 'viewer/catalog.json'
    if water:
        # The studio animates the surface when this is set.
        framing = {k: entry.pop(k) for k in list(entry) if k not in ('id','name','description','collection')}
        entry.update({'water': True, **framing})
    row = json.dumps(entry, ensure_ascii=False, separators=(',', ':'))
    yield path, re.sub(r'\}\s*\]\s*$', lambda _: '},\n  '+row+'\n]\n', read(path))

    path = 'tools/city_skies.py'
    text = read(path)
    values = (f"    '{site}': Sky({sky['seed']}, {sky['sun_z']}, {sky['sun_x']}, '{sky['tint']}', {tuple(sky['evening'])},\n"
              f"        {tuple(sky['night'])}, {sky['depth']}" + (f", {sky['width']}" if 'width' in sky else '') + '),\n')
    end = text.index('\n}\n', text.index('SKIES = {'))+1
    yield path, text[:end]+values+text[end:]

    if draft.get('rows'):
        path = 'tools/model_layers.py'
        text = read(path)
        end = text.index('\n}\n', text.index('TREE_ROWS = {'))+1
        yield path, text[:end]+f"    '{site}': {tuple(draft['rows'])},\n"+text[end:]

    path = KOTLIN.format('main', 'AppearancePreferences')
    scene = (f'        {key}(\n            "{site}", R.string.scene_{site}, {"hasWater = true, " if water else ""}isCity = true,\n'
             f'            landscapeBias = {entry.get("landscapeBias", 0)}f, portraitBias = {entry.get("portraitBias", 0)}f, '
             f'landscapeShift = {entry.get("landscapeShift", 0)}f,\n        )')
    yield path, replace_once(read(path), '        );\n\n        val hasTurbines', f'        ),\n{scene};\n\n        val hasTurbines')

    path = 'app/src/main/res/values/settings_strings.xml'
    text = read(path)
    last = re.search(rf'^.*<string name="scene_{previous}">.*\n', text, re.M).end()
    safe = name.replace('&', '&amp;').replace("'", "\\'")
    yield path, text[:last]+f'    <string name="scene_{site}">{safe}</string>\n'+text[last:]

    path = KOTLIN.format('test', 'SceneAssetsTest')
    text = read(path)
    last = list(re.finditer(rf'^        landmark\(Scene\.{previous.upper()}, .*\n', text, re.M))[-1].end()
    lines = [f'        // {name} • {entry["description"]}\n']
    lines += [f'        landmark(Scene.{key}, {x}f, {d}f, {z}f)\n' for x,d,z in draft['landmarks']]
    yield path, text[:last]+''.join(lines)+text[last:]

    if pack != 'app':
        path = TABLE.relative_to(ROOT)
        lines = read(path).splitlines()
        at = next((i for i, line in enumerate(lines) if line.split()[:1] == [pack]), None)
        if at is None:
            lines.append(f'{pack} {site}')
        else:
            lines[at] += ' '+site
        yield path, '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('site')
    parser.add_argument('--stage', type=Path, required=True)
    parser.add_argument('--pack', help='the Google Play pack that gets the city, or "app"')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    site = args.site
    draft = drafts().get(site)
    if not draft:
        sys.exit(f'No draft at viewer/drafts/{site}.json')
    if len(draft.get('landmarks', ())) < 3:
        sys.exit('Add at least three "landmarks" to the draft for the framing test')
    choose(site, args.pack)
    staged = art(site, args.stage)
    found = {f.relative_to(staged).as_posix() for f in staged.rglob('*') if f.is_file()}
    if found != FILES:
        sys.exit(f'Unexpected staged files: missing {sorted(FILES-found)}, extra {sorted(found-FILES)}')
    thumbnail = args.stage/f'viewer/thumbnails/{site}.webp'
    mask = zlib.decompress((staged/'motion.mask').read_bytes())
    water = 255 in mask[::2]
    if water != bool(draft['catalog'].get('water')):
        sys.exit(f'The baked mask has {"" if water else "no "}water but "water" in the draft says otherwise. '
                 'Run preview_scene.py --check, correct the draft and export the masks again')
    changes = list(edits(site, draft, water, args.pack))
    target = ROOT/(APP/site if args.pack == 'app' else pack_folder(args.pack, site))
    print(site, 'water' if water else 'dry', f'{size(staged)/1e6:.2f} MB', len(changes), 'source files, art in', target.relative_to(ROOT))
    if args.dry_run:
        return
    for file in FILES:
        (target/file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(staged/file, target/file)
    shutil.copyfile(thumbnail, ROOT/f'viewer/thumbnails/{site}.webp')
    for path, text in changes:
        (ROOT/path).write_text(text, encoding='utf8')
    # The catalog and the tables hold everything now. Keep a copy with the build files.
    done = ROOT/'build/studio/drafts'
    done.mkdir(parents=True, exist_ok=True)
    (DRAFTS/f'{site}.json').replace(done/f'{site}.json')
    if args.pack != 'app' and not preview(site).is_file():
        print(f'Make its preview: python tools/pack_previews.py {site}')


if __name__ == '__main__':
    main()
