"""Publish bakes that have been looked at: from the stage into the app, then tidy up, test and log.

    python tools/studio/release.py bonn ghent --say "bonn: new bridge"
    python tools/studio/release.py mechelen --pack be_ghent         a new city, see register_scene.py
    python tools/studio/release.py bonn mechelen --pack mechelen=be_ghent
    python tools/studio/release.py bonn --no-tests

Each scene needs a report of accept.py or round.py that is newer than its bake. All of them are checked before the first file is
written. Then for each one
    its files go from build/iteration/stage into the folder of the scene, and its thumbnail into viewer/thumbnails,
    a new city is registered in the catalog, the app, its tests and its pack,
    points of the framing test that wait in build/studio/points.json move into SceneAssetsTest.kt,
    the small previews of a city in a pack are made again,
    viewer/progress.json says that it is live, and what is new.
Afterwards tidy.py keeps 14 GB free, clones.py saves the space of the stage, the scene tests of the app run (a minute or two),
and repack.py goes on in the background. build/studio/log.md gets one line. Nothing is committed.

Prints a line per scene with its minutes of baking, its size and how far the model is from the painting, and ends with the
verdict of the tests. If the camera of a published scene moved, write the points of its test into points.json until it is
released: {"bonn": [["1f, 2f, 3f", "1.2f, 2f, 3.1f"]]}, old and new as they stand in SceneAssetsTest.kt.
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from common import HERE, ROOT, STAGE, STUDIO, art, busy, files, out, pack_of, published, queue, results, run, same, scenes, weight
from review_io import latest, queue_view, writing
import scene_queue

MODEL = 'Sharper 3D model: roofs, window frames and trees closer to the picture'
TESTS = 'SceneAssetsTest', 'ModelRendererTest', 'ScenePacksTest'
TEST = ROOT/'app/src/test/java/io/github/simonhalvdansson/flux/SceneAssetsTest.kt'
POINTS = STUDIO/'points.json'


def problems(site, live, data, pack):
    """What stands against publishing a scene."""
    staged, report = art(site, STAGE), STUDIO/f'reports/{site}.txt'
    if site not in scenes():
        return 'is not in the catalog and has no draft'
    if not (staged/'live/mesh.bin').is_file():
        return 'is not on the stage'
    if site in busy(data) or site in writing(queue_view()[0]):
        return 'is being baked at this moment'
    screen = latest(site, STAGE)
    if screen and screen.get('verdict') == 'fail':
        return f"failed screening ({screen['findings'][0]['check']}). Check tools/studio/brief.py {site}"
    if not report.is_file() or report.stat().st_mtime < max((staged/name).stat().st_mtime for name in files(staged)):
        return f'has no report about this bake. Run tools/studio/accept.py {site} and look at the board'
    if not (STAGE/f'viewer/thumbnails/{site}.webp').is_file():
        return 'has no thumbnail on the stage'
    if site in live:
        odd = files(staged) ^ files(art(site))
        return f'has other files than the published version: {", ".join(map(str, sorted(odd)))}' if odd else None
    # It names the packs of the same country if there is none.
    trial = run('tools/register_scene.py', site, '--stage', STAGE, *(['--pack', pack] if pack else []), '--dry-run')
    return 'cannot be registered:\n'+trial.stdout+trial.stderr[-1500:] if trial.returncode else None


def put(source, target):
    """Replace a file in one go, so that nobody ever reads half of it."""
    if not same(source, target):
        new = out(f'moving-{os.getpid()}')
        new.write_bytes(source.read_bytes())
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(new, target)


def move_points(site):
    waiting = json.loads(POINTS.read_text()) if POINTS.is_file() else {}
    if site not in waiting:
        return
    text = TEST.read_text()
    for old, new in waiting.pop(site):
        old, new = (f'landmark(Scene.{site.upper()}, {point})' for point in (old, new))
        if text.count(old) != 1:
            sys.exit(f'{site} is published, but {old} was not found once in {TEST.name}')
        text = text.replace(old, new)
    TEST.write_text(text)
    POINTS.write_text(json.dumps(waiting, indent=1)+'\n')
    print(f'{site}: points moved in {TEST.name}')


def publish(site, live, pack, remark, row):
    """Move one scene and return its line for the log."""
    staged, target = art(site, STAGE), art(site)
    noted = json.loads(scene_queue.PROGRESS.read_text())['scenes'] if scene_queue.PROGRESS.is_file() else {}
    note = noted.get(site, {}).get('note') or ''
    kind = 'new city' if site not in live else 'model only' if same(staged/'day.avif', target/'day.avif') else 'redrawn'
    if kind == 'model only':
        note = MODEL
    elif not note or re.search(r'being drawn|wait|[Bb]aking again', note):
        # A note about drawing or waiting is out of date now.
        note = remark or {'new city': 'New city', 'redrawn': 'Redrawn, with a new 3D model'}[kind]
        note = note[0].upper()+note[1:]
    if site in live:
        for name in files(staged):
            put(staged/name, target/name)
        put(STAGE/f'viewer/thumbnails/{site}.webp', ROOT/f'viewer/thumbnails/{site}.webp')
        move_points(site)
    else:
        done = run('tools/register_scene.py', site, '--stage', STAGE, '--pack', pack)
        if done.returncode:
            sys.exit(f'{site} was not registered:\n'+done.stdout+done.stderr[-1500:])
    if pack_of(site):
        done = run('tools/pack_previews.py', site)
        if done.returncode:
            print(f'{site}: no new previews, {done.stderr[-300:]}')
    scene_queue.note('live', [site], note)
    apart = [float(v) for v in re.findall(r'(?:portrait|landscape) ([\d.]+)/', (STUDIO/f'reports/{site}.txt').read_text())]
    return (f'{site} live ({kind}'+(f"; {row['minutes']} min of baking" if row else '')+f', {weight(art(site))/1e6:.2f} MB'
            + (f', model against painting {min(apart):.1f} to {max(apart):.1f}' if apart else '')+')'+(f': {remark}' if remark else ''))


def environment():
    """Where Android Studio keeps Java and the SDK, unless the environment says so already."""
    found = dict(os.environ)
    if sys.platform == 'win32':
        studio = Path(os.environ.get('ProgramFiles', 'C:/Program Files'))/'Android/Android Studio'
        defaults = [('JAVA_HOME', studio/'jre'), ('JAVA_HOME', studio/'jbr'),
                    ('ANDROID_HOME', Path(found.get('LOCALAPPDATA', Path.home()/'AppData/Local'))/'Android/Sdk')]
    else:
        defaults = [('JAVA_HOME', Path('/Applications/Android Studio.app/Contents/jbr/Contents/Home')),
                    ('ANDROID_HOME', Path.home()/'Library/Android/sdk')]
    for name, usual in defaults:
        if name not in found and usual.is_dir():
            found[name] = str(usual)
    return found


def test_command():
    wrapper = [str(ROOT/'gradlew.bat')] if sys.platform == 'win32' else ['/bin/sh', './gradlew']
    return [*wrapper, ':app:testDebugUnitTest', '--rerun', *(word for name in TESTS for word in ('--tests', '*'+name))]


def repack(sites, log):
    """Lower the priority of optional recompression on both workstations."""
    command = [sys.executable, HERE/'repack.py', '--jobs', '2', *sites]
    if sys.platform == 'win32':
        options = dict(creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
    else:
        command = ['nice', '-n', '19', *command]
        options = dict(start_new_session=True)
    return subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                            stdout=log, stderr=subprocess.STDOUT, **options)


def last(done, name):
    lines = (done.stdout.strip() or done.stderr.strip()).splitlines()
    return f'{name}: {lines[-1] if lines else "said nothing"}'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--say', action='append', default=[], metavar='"ID: REMARK"', help='for the log, and for the status page if its note is out of date')
    parser.add_argument('--pack', action='append', default=[], metavar='[ID=]NAME', help='the pack of new cities')
    parser.add_argument('--no-tests', action='store_true')
    args = parser.parse_args()
    remarks = dict(text.split(': ', 1) for text in args.say)
    packs = {name.rpartition('=')[0]: name.rpartition('=')[2] for name in args.pack}
    if odd := {*remarks, *packs}-{*args.sites, ''}:
        parser.error(f'not among the scenes: {" ".join(sorted(odd))}')
    live, data = published(), queue()
    pack = {site: packs.get(site, packs.get('')) for site in args.sites}
    against = [f'{site} {problem}' for site in args.sites if (problem := problems(site, live, data, pack[site]))]
    if against:
        sys.exit('Nothing was published.\n'+'\n'.join(against))
    lines = []
    for site in args.sites:
        lines.append(publish(site, live, pack[site], remarks.get(site), results(data).get(site)))
        print(lines[-1], flush=True)
    # The tests read the files of the app and the tidying only our own build folders, so both run at the same time.
    tests = None if args.no_tests else subprocess.Popen(
        test_command(),
        cwd=ROOT, env=environment(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(last(run(HERE/'tidy.py', '14'), 'tidy'))
    print(last(run(HERE/'clones.py'), 'clones'))
    with out('repack.log').open('a') as log:
        repack(args.sites, log)
    verdict = 'not run'
    if tests:
        said = [line for line in tests.communicate()[0].splitlines()
                if re.search('BUILD|FAILED|tests completed|went wrong', line) and 'UP-TO-DATE' not in line]
        verdict = next((line.split(' in ')[0] for line in said if line.startswith('BUILD')), 'no verdict')
        print('Android tests:', *said, sep='\n  ')
    with out('log.md').open('a') as log:
        log.write(f"- {datetime.now():%-d %b %H:%M}: {'. '.join(lines)}. Android tests: {verdict}.\n")
    print(len(published()), 'scenes in the app')
    sys.exit(tests.returncode if tests else 0)


if __name__ == '__main__':
    main()
