"""Bake scenes one after another and record progress for the studio's status page.

    python tools/scene_queue.py add genoa rotterdam     append to the queue (--first to jump it)
    python tools/scene_queue.py add lisbon --surfaces   only light the live model's architecture again,
                                                        keep the published paintings and the saved scene
    python tools/scene_queue.py remove genoa            take a waiting scene out again
    python tools/scene_queue.py run                     work through the queue, then wait for more
    python tools/scene_queue.py pause                   stop after the scene being rendered
    python tools/scene_queue.py resume
    python tools/scene_queue.py list
    python tools/scene_queue.py wait genoa              block until a scene is finished or has failed
    python tools/scene_queue.py note review genoa rotterdam --text "Check the bridge"

Finished sets land in a staging folder that mirrors the repository. Nothing
reaches the app until it has been looked at. Files are encoded while the next
scene is already on the GPU, so the two overlap.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from render_memory import SHORTAGE
from scene_paths import art

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/'build/queue'
STATE = FOLDER/'state.json'
STAGE = ROOT/'build/iteration/stage'
LOGS = FOLDER/'logs'
PROGRESS = ROOT/'viewer/progress.json'
STATES = ('planned', 'drawing', 'ready', 'review', 'live', 'revising', 'held')
EMPTY = {'paused': False, 'pending': [], 'surfaces': [], 'running': None, 'encoding': [], 'done': [], 'partial': {}, 'worker': None}
# Blender's PNG passes and the review models need headroom on the disk.
MINIMUM_FREE = 5*1024**3


@contextmanager
def state(write=True):
    """Read the shared state under a lock and save any changes atomically."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    with open(FOLDER/'.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = {**EMPTY, **(json.loads(STATE.read_text()) if STATE.is_file() else {})}
        yield data
        if write:
            temporary = STATE.with_suffix('.tmp')
            temporary.write_text(json.dumps(data, indent=1))
            temporary.replace(STATE)


def announce(*words):
    print(time.strftime('%H:%M:%S'), *words, flush=True)


def wrapper():
    """Stand in for Blender and leave a marker once the last GPU pass is over."""
    path = FOLDER/'blender'
    path.write_text(f'''#!{sys.executable}
import os, subprocess, sys
args = sys.argv[1:]
result = subprocess.run(['blender', *args])
if not result.returncode and ('--only' not in args or args[args.index('--only')+1] == 'surfaces'):
    open(os.environ['FLUX_DONE'], 'w').close()
sys.exit(result.returncode)
''')
    path.chmod(0o755)
    return path


def stages(site):
    sys.path.insert(0, str(ROOT/'tools'))
    import model_layers
    yield 'landscapes', 'portrait'
    yield 'landscapes', 'wide'
    if site in model_layers.TWO_SETS:
        yield 'models', 'portrait'
        yield 'models', 'wide'
    else:
        yield 'models', 'both'


def restore(site, source):
    """Build the saved scene of a city from its script again, without rendering, in a few seconds.

    Keep it only if the relief of the picture is the one in the app. Otherwise the script or the kit
    has changed since, and only a full bake keeps the paintings and the model together.
    """
    import numpy as np
    from pack_landscapes import CATALOG, bake_command
    if CATALOG.get(site, {}).get('collection') != 'Cities' or not (source/'villa.mesh').is_file():
        return False
    folder = ROOT/'build/mobile'/site
    names = 'villa.mesh', 'motion.mask'
    kept = {name: (folder/name).read_bytes() for name in names if (folder/name).is_file()}
    with (LOGS/f'{site}-restore.log').open('w') as stream:
        failed = subprocess.run(bake_command(site, False)+['mesh-only'], cwd=ROOT, stdout=stream,
                                stderr=subprocess.STDOUT).returncode
    built = folder/'villa.mesh'
    if not failed and built.is_file():
        before, after = (np.frombuffer(f.read_bytes()[40:], '<u2').astype(int) for f in (source/'villa.mesh', built))
        # One step is a fiftieth of a metre. A few rays graze an edge either way.
        if before.size == after.size and (np.abs(before-after) > 3).mean() < .0005:
            return True
    for name, data in kept.items():
        (folder/name).write_bytes(data)
    (folder/(site+'.blend')).unlink(missing_ok=True)
    return False


def published(site):
    """Start a new bake of the model from the set in the app, with the saved scene of its paintings.

    A set on the stage that is newer than the app's waits to be published and stays: the saved
    scene belongs to its paintings.
    """
    blend = ROOT/'build/mobile'/site/(site+'.blend')
    source, target = art(site), art(site, STAGE)
    # Without the lossless paintings the model could not take over their colours.
    if not blend.with_name('hill_day.png').is_file():
        return False
    # Alpine lies in the folder that holds all the others, so it cannot be copied like them.
    if site == 'alpine' or not blend.is_file() and not restore(site, source):
        return False
    sets = [f/'day.avif' for f in (source, target) if (f/'day.avif').is_file() and (f/'villa.mesh').is_file()]
    if not sets:
        return False
    if max(sets, key=lambda f: f.stat().st_mtime).parent == target and (
            len(sets) == 1 or sets[0].read_bytes() != sets[1].read_bytes()):
        return True
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)
    return True


def render(site, part, camera, blender, markers, options=()):
    """Start a packer and return as soon as it no longer needs the GPU."""
    name = f'{site}-{part}-{camera}'
    marker = markers/name
    log = LOGS/(name+'.log')
    command = [sys.executable, '-u', f'tools/pack_{part}.py', '--bake', site, '--camera', camera,
               '--destination', str(STAGE), '--blender', str(blender), *options]
    with log.open('w') as stream:
        process = subprocess.Popen(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                   env={**os.environ, 'FLUX_DONE': str(marker)})
    while process.poll() is None and not marker.exists():
        time.sleep(.5)
    return name, process, marker, log


def design(site):
    """Identify what a scene is drawn from, so stages are only reused for the same design."""
    digest = hashlib.sha1()
    for file in (f'tools/scene_{site}.py', f'viewer/drafts/{site}.json'):
        if (ROOT/file).is_file():
            digest.update((ROOT/file).read_bytes())
    return digest.hexdigest()


def finish(site, tasks, begun, drawn, kept, light=False):
    """Wait for the encoders, then update the studio's copy of the model."""
    problem = None
    good = list(kept)
    for name, process, marker, log in tasks:
        if process.wait() or not marker.exists():
            tail = log.read_text(errors='replace').strip().splitlines()[-6:]
            problem = problem or f'{name}: ' + ' / '.join(tail)[-600:]
        else:
            good.append(name)
    if not problem and not light:
        log = LOGS/f'{site}-export.log'
        with log.open('w') as stream:
            if subprocess.run([sys.executable, 'viewer/serve.py', '--export', site], cwd=ROOT,
                              stdout=stream, stderr=subprocess.STDOUT).returncode:
                problem = f'{site}-export: ' + ' / '.join(log.read_text(errors='replace').splitlines()[-4:])[-600:]
    minutes = round((time.time()-begun)/60, 1)
    with state() as data:
        data['encoding'] = [s for s in data['encoding'] if s != site]
        data['partial'].pop(site, None)
        if problem:
            # Adding the scene again picks up from the stage that failed.
            data['partial'][site] = {'design': drawn, 'stages': good}
        data['done'].append({'id': site, 'ok': not problem, 'started': begun, 'finished': time.time(),
                             'minutes': minutes, 'problem': problem, 'light': light})
    announce(site, 'FAILED '+problem if problem else 'finished', minutes, 'min')


def unattended():
    """Say so if nobody works through the queue. A worker holds this lock for as long as it lives."""
    with open(FOLDER/'.worker', 'a') as single:
        try:
            fcntl.flock(single, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
    print('No worker is running. Start one in a terminal of its own: python tools/scene_queue.py run')


def take():
    """Claim the next scene, or None while paused, empty or short of space."""
    with state() as data:
        if data['paused'] or not data['pending'] or shutil.disk_usage(ROOT).free < MINIMUM_FREE:
            return None
        site = data['pending'].pop(0)
        light = site in data['surfaces']
        data['surfaces'] = [s for s in data['surfaces'] if s != site]
        data['running'] = {'id': site, 'stage': 'starting', 'started': time.time(), 'light': light}
        return site, light


def run():
    LOGS.mkdir(parents=True, exist_ok=True)
    single = open(FOLDER/'.worker', 'w')
    try:
        fcntl.flock(single, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit('The queue is already running.')
    blender = wrapper()
    with state() as data:
        # An interrupted scene starts again from the beginning.
        if data['running']:
            data['pending'].insert(0, data['running']['id'])
            if data['running'].get('light'):
                data['surfaces'].append(data['running']['id'])
        data.update(running=None, encoding=[], worker=os.getpid())
    with tempfile.TemporaryDirectory(dir=FOLDER) as scratch, ThreadPoolExecutor(max_workers=1) as encoders:
        turn = 0
        while True:
            taken = take()
            if taken is None:
                time.sleep(3)
                continue
            site, light = taken
            turn += 1
            markers = Path(scratch)/str(turn)
            markers.mkdir()
            begun = time.time()
            drawn = design(site)
            with state(write=False) as data:
                earlier = data['partial'].get(site, {})
            kept = earlier['stages'] if earlier.get('design') == drawn else []
            tasks = []
            parts = list(stages(site))
            if light and published(site):
                kept, parts = [], [p for p in parts if p[0] == 'models']
            elif light:
                announce(site, 'was drawn differently since, baking all of it')
                light = False
            for part, camera in parts:
                if f'{site}-{part}-{camera}' in kept:
                    announce(site, part, camera, 'kept from the last attempt')
                    continue
                with state() as data:
                    data['running'].update(stage=f'{part} {camera}', since=time.time())
                announce(site, part, camera)
                for _ in range(3):
                    task = render(site, part, camera, blender, markers, ['--surfaces'] if light else [])
                    if task[2].exists() or SHORTAGE not in task[3].read_text(errors='replace'):
                        break
                    announce(site, 'needs more GPU memory, starting this stage again')
                    time.sleep(60)
                tasks.append(task)
                if not task[2].exists():
                    break
            with state() as data:
                data['running'] = None
                data['encoding'].append(site)
            encoders.submit(finish, site, tasks, begun, drawn, kept, light)


def note(status, sites, text):
    """Set the working status that the studio shows for a scene."""
    with state(write=False):
        data = json.loads(PROGRESS.read_text(encoding='utf8')) if PROGRESS.is_file() else {'scenes': {}}
        for site in sites:
            row = data['scenes'].setdefault(site, {})
            row.update(state=status, updated=round(time.time()))
            if text is not None:
                row['note'] = text
        temporary = PROGRESS.with_suffix('.tmp')
        temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)+'\n', encoding='utf8')
        temporary.replace(PROGRESS)


def wait(sites):
    begun = time.time()
    missing = set(sites)
    failed = 0
    while missing:
        with state(write=False) as data:
            for row in data['done']:
                if row['id'] in missing and row['finished'] > begun-1:
                    missing.discard(row['id'])
                    failed += not row['ok']
                    print(row['id'], 'finished' if row['ok'] else 'FAILED '+row['problem'], row['minutes'], 'min')
        time.sleep(2)
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=['add', 'remove', 'run', 'pause', 'resume', 'list', 'wait', 'note'])
    parser.add_argument('sites', nargs='*')
    parser.add_argument('--first', action='store_true')
    parser.add_argument('--surfaces', action='store_true')
    parser.add_argument('--text')
    args = parser.parse_args()
    if args.command == 'run':
        run()
    if args.command == 'wait':
        sys.exit(1 if wait(args.sites) else 0)
    if args.command == 'note':
        status, *sites = args.sites
        if status not in STATES or not sites:
            parser.error('note takes a status ('+', '.join(STATES)+') and scene ids')
        return note(status, sites, args.text)
    if args.command == 'add':
        sys.path.insert(0, str(ROOT/'tools'))
        from scene_cache import catalog
        unknown = set(args.sites)-{scene['id'] for scene in catalog()}
        if unknown:
            sys.exit('Unknown scenes: '+', '.join(sorted(unknown)))
    with state(write=args.command != 'list') as data:
        if args.command == 'add':
            others = [s for s in data['pending'] if s not in args.sites]
            data['pending'] = args.sites+others if args.first else others+args.sites
            data['surfaces'] = [s for s in data['surfaces'] if s not in args.sites]+(args.sites if args.surfaces else [])
        elif args.command == 'remove':
            data['pending'] = [s for s in data['pending'] if s not in args.sites]
        elif args.command in ('pause', 'resume'):
            data['paused'] = args.command == 'pause'
        running = data['running']
        print('running ', f"{running['id']} ({running['stage']})" if running else '-', '| paused' if data['paused'] else '')
        print('encoding', ' '.join(data['encoding']) or '-')
        print('pending ', ' '.join(s+('(model)' if s in data['surfaces'] else '') for s in data['pending']) or '-')
        print('done    ', ' '.join(r['id']+('' if r['ok'] else '!') for r in data['done']) or '-')
        if data['pending']:
            unattended()


if __name__ == '__main__':
    main()
