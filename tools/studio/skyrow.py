"""Change the sun, the depth of the sky or the tree rows of a scene that is already in the app.

    python tools/studio/skyrow.py bonn --sun 8.2 12.1               sun_x and sun_z
    python tools/studio/skyrow.py bonn --depth 1.5
    python tools/studio/skyrow.py bonn --rows "(-1.2, 3.4, 8)"      as preview_scene.py bonn --rows prints them

Edits the row of the scene in tools/city_skies.py, and TREE_ROWS in tools/model_layers.py, and prints the old and the new
values. Each file is written in one go, so a bake that starts at the same moment reads the old or the new one. The values of
a draft stand in viewer/drafts/ID.json instead.
"""
import argparse
import ast
import os
import re

from common import ROOT


def write(path, text):
    compile(text, str(path), 'exec')
    new = path.with_name(path.name+'.new')
    new.write_text(text)
    os.replace(new, path)


def sky(site, sun, depth):
    path = ROOT/'tools/city_skies.py'
    text = path.read_text()
    row = re.search(rf"    '{re.escape(site)}': Sky\(.*?\),\n(?=    '|\}})", text, re.S)
    if not row:
        raise SystemExit(f'{site} has no row in {path.name}')
    new = row[0]
    if sun:
        old = re.search(r'(Sky\(\d+, )([\d.]+)(, )(-?[\d.]+)(,)', new)
        print(f'{site}: sun_x {old[4]} -> {sun[0]}, sun_z {old[2]} -> {sun[1]}')
        new = new[:old.start()]+f'{old[1]}{sun[1]}{old[3]}{sun[0]}{old[5]}'+new[old.end():]
    if depth:
        # The last value of the row, by position after the colours of the night or by name.
        old = re.search(r"(\('\w{6}', '\w{6}', '\w{6}'\))(?:, (?:depth=)?([\d.]+))?(\),\n)$", new)
        if not old:
            raise SystemExit(f'The row of {site} ends in a way this script does not know. Change it by hand')
        print(f'{site}: depth {old[2] or "(usual)"} -> {depth}')
        new = new[:old.start()]+f'{old[1]}, {depth}{old[3]}'
    write(path, text[:row.start()]+new+text[row.end():])


def trees(site, rows):
    path = ROOT/'tools/model_layers.py'
    text = path.read_text()
    at = text.index('TREE_ROWS')
    old = re.search(rf"^(    '{re.escape(site)}': )(\([-\d., \n]*\))(,)", text[at:], re.M)
    if not old:
        raise SystemExit(f'{site} has no row in TREE_ROWS in {path.name}')
    print(f'{site}: {len(ast.literal_eval(old[2]))} rows of trees -> {len(rows)}')
    write(path, text[:at+old.start()]+f'{old[1]}{rows}{old[3]}'+text[at+old.end():])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('site', metavar='ID')
    parser.add_argument('--sun', nargs=2, type=float, metavar=('X', 'Z'))
    parser.add_argument('--depth', type=float)
    parser.add_argument('--rows', type=lambda text: tuple(ast.literal_eval(text)))
    args = parser.parse_args()
    if args.sun or args.depth:
        sky(args.site, args.sun, args.depth)
    if args.rows:
        trees(args.site, args.rows)
