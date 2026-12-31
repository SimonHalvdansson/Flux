"""Where a scene's pictures and models live.

Houses, energy scenes and a few cities are part of the app. Every other city sits in a pack that Google Play delivers on
request, a folder under scenes/. app/src/main/assets/scene_packs.txt says which. A stage (the place where a new bake waits for
its check) has no packs and keeps every scene where the app keeps its own.

    python tools/scene_paths.py                     every pack with its scenes and size
    python tools/scene_paths.py aarhus              the folder of one scene
    python tools/scene_paths.py --move oslo no_bergen   put a scene into a pack
    python tools/scene_paths.py --move lund app         ship a scene with the app
    python tools/scene_paths.py --sync [PACK ...]       after an edit of the table: move folders to where it says
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = Path('app/src/main/assets/hillside')
TABLE = ROOT/'app/src/main/assets/scene_packs.txt'
# Limits of Google Play for one app bundle, and the size at which a download stops feeling quick.
MOST_PACKS = 100
LARGE = 60e6


def packs():
    """Every pack with the scenes in it, in the order of the table."""
    rows = [line.split() for line in TABLE.read_text().splitlines() if line.strip() and not line.startswith('#')]
    return {name: scenes for name, *scenes in rows}


def pack_of(site):
    return next((name for name, scenes in packs().items() if site in scenes), None)


def pack_folder(name, site):
    return Path('scenes')/name/'src/main/assets/hillside'/site


def art(site, root=ROOT):
    """The folder with a scene's pictures, masks and meshes."""
    root = Path(root)
    inside = root/APP/('' if site == 'alpine' else site)
    if root.resolve() != ROOT:
        return inside
    name = pack_of(site)
    folder = ROOT/pack_folder(name, site) if name else inside
    # A line can be in the table before its folder has moved.
    return folder if folder.exists() or not inside.exists() else inside


def preview(site, night=False):
    """The small picture the app shows of a city that is not on the phone."""
    return ROOT/'app/src/main/assets/previews'/(site+('-night' if night else '')+'.avif')


def move(site, target):
    """Put a scene into a pack, or into the app with target 'app'. The table and the folder change together."""
    known = {s['id'] for s in json.loads((ROOT/'viewer/catalog.json').read_text())}
    if site not in known or site == 'alpine':
        raise SystemExit(f'{site} is not a scene that can move')
    if target != 'app' and not re.fullmatch('[a-z][a-z0-9_]*', target):
        raise SystemExit('A pack name starts with a letter and has only small letters, digits and underscores')
    old = art(site)
    lines = TABLE.read_text().splitlines()
    for i, line in enumerate(lines):
        if not line.startswith('#') and site in line.split()[1:]:
            words = [w for w in line.split() if w != site]
            lines[i] = ' '.join(words) if len(words) > 1 else None
    lines = [line for line in lines if line is not None]
    if target != 'app':
        at = next((i for i, line in enumerate(lines) if line.split()[:1] == [target]), None)
        if at is None:
            lines.append(f'{target} {site}')
        else:
            lines[at] += ' '+site
    new = ROOT/(APP/site if target == 'app' else pack_folder(target, site))
    if new.exists():
        raise SystemExit(f'{new.relative_to(ROOT)} already exists')
    new.parent.mkdir(parents=True, exist_ok=True)
    if old.exists():
        old.rename(new)
    TABLE.write_text('\n'.join(lines)+'\n')
    tidy(old)
    print(f'{site}: {new.relative_to(ROOT)}')
    if target != 'app' and not preview(site).is_file():
        print(f'Make its preview: python tools/pack_previews.py {site}')


def tidy(folder):
    """Leave no empty module behind after a scene has moved."""
    for parent in list(folder.parents)[:6]:
        if parent == ROOT or ROOT not in parent.parents or parent == ROOT/'scenes' or any(parent.iterdir()):
            break
        parent.rmdir()


def sync(names=()):
    """Move every folder to where the table says, or only those that belong into these packs. A scene without a line belongs to the app."""
    home = {site: ROOT/pack_folder(name, site) for name, scenes in packs().items() if not names or name in names for site in scenes}
    for old in [*(ROOT/APP).glob('*'), *(ROOT/'scenes').glob('*/src/main/assets/hillside/*')]:
        new = home.get(old.name, old if names else ROOT/APP/old.name)
        if old.is_dir() and old != new and not new.exists():
            new.parent.mkdir(parents=True, exist_ok=True)
            old.rename(new)
            tidy(old)
            print(f'{old.name}: {new.relative_to(ROOT)}')


def size(folder):
    return sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('site', nargs='?')
    parser.add_argument('--move', nargs=2, metavar=('SCENE', 'PACK'))
    parser.add_argument('--sync', nargs='*', metavar='PACK')
    args = parser.parse_args()
    if args.sync is not None:
        return sync(args.sync)
    if args.move:
        return move(*args.move)
    if args.site:
        return print(art(args.site).relative_to(ROOT))
    table = packs()
    total = 0
    for name, scenes in table.items():
        weight = sum(size(art(s)) for s in scenes)
        total += weight
        print(f'{name:18}{weight/1e6:6.1f} MB  {" ".join(scenes)}{"  LARGE" if weight > LARGE else ""}')
    print(f'{len(table)} packs of at most {MOST_PACKS}, {sum(map(len, table.values()))} scenes, {total/1e6:.0f} MB. '
          f'In the app: {size(ROOT/APP)/1e6:.0f} MB of scenes')


if __name__ == '__main__':
    main()
