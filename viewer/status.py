"""Merge what the scene tools write into one snapshot for the status page.

The catalog, drafts, roadmap, progress notes and render queue all change while
the studio runs. Any of them may be missing or half-written at a given moment.
"""
from datetime import datetime
import json
import os
import shutil
import subprocess
import time

from scene_cache import DRAFTS, ROOT, catalog, drafts
from render_progress import describe

PROGRESS = 'viewer/progress.json'
ROADMAP = 'viewer/roadmap.json'
QUEUE = 'build/queue/state.json'
# Independent batches can report their progress without feeding work to
# scene_queue.py. Ignore an abandoned report after its heartbeat expires.
BATCH = 'build/queue/render-status.json'
BATCH_TIMEOUT = 60
# Below this the queue holds back, see MINIMUM_FREE in tools/scene_queue.py.
MINIMUM_FREE = 5*1024**3
ASLEEP = 90*60                                     # no bake takes this long: the computer slept in between
STATES = {'planned', 'drawing', 'ready', 'review', 'live', 'revising', 'held'}
IMAGES = {
    'thumb': ('viewer/thumbnails', '.webp'),
    # Finished sets stay in this folder until somebody has checked them.
    'render': ('build/iteration/stage/viewer/thumbnails', '.webp'),
    'preview': ('build/previews', '-full-evening.jpg'),
}
# What reading a missing, half-written or unexpected file can raise.
UNREADABLE = OSError, ValueError, KeyError, TypeError
complete = {}
failing = {}


def image_path(kind, key):
    folder, ending = IMAGES[kind]
    return ROOT/folder/(key+ending)


def modified(path):
    try:
        return path.stat().st_mtime
    except OSError:
        return None


def load(name):
    path = ROOT/name
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else {}


def read(name, source, empty, problems):
    """Return an input, or its last complete version while it cannot be read."""
    try:
        data = source()
        if not isinstance(data, type(empty)):
            raise TypeError(name)
        complete[name] = data
        failing.pop(name, None)
    except UNREADABLE:
        # A file caught in the middle of a write is fine again a moment later.
        if time.time()-failing.setdefault(name, time.time()) > 10:
            problems.append({'name': name, 'older': name in complete})
    return complete.get(name, empty)


def part(data, name, empty):
    value = data.get(name)
    return value if isinstance(value, type(empty)) else empty


def number(value):
    return value if isinstance(value, (int, float)) else 0


def whole(row, *names):
    return isinstance(row, dict) and all(row.get(name) is not None for name in names)


def working(pid):
    """Is the queue still running? Its process ID may belong to something else by now."""
    if not pid:
        return False
    if os.name == 'nt':
        # Windows has no ps. Never probe the worker's exclusive lock from
        # a dashboard request, even briefly. An unknown PID is inconclusive.
        try:
            import psutil
        except ImportError:
            return None
        try:
            return any('scene_queue' in word for word in psutil.Process(pid).cmdline())
        except psutil.NoSuchProcess:
            return False
        except (psutil.Error, OSError, ValueError, TypeError):
            return None
    try:
        found = subprocess.run(['ps', '-o', 'command=', '-p', str(pid)], capture_output=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return b'scene_queue' in found.stdout


def durations(done, running):
    """Average seconds from start to finish, and from one start to the next.

    Files are encoded while the next scene renders, so the queue moves faster
    than the time each scene takes.
    """
    recent = [row for row in done if row['ok'] and row['finished']-row['started'] < ASLEEP][-6:]
    if not recent:
        return None, None
    starts = [row['started'] for row in done]+([running['started']] if running else [])
    total = pace = 0
    for row in recent:
        seconds = row['finished']-row['started']
        total += seconds
        pace += min([seconds]+[start-row['started'] for start in starts if start > row['started']])
    return total/len(recent), pace/len(recent)


def images(key, live):
    """Pictures of a scene. The time of writing doubles as the cache key."""
    found = {}
    for kind in IMAGES:
        updated = modified(image_path(kind, key))
        if updated and (live or kind != 'thumb'):
            found[kind] = {'kind': kind, 'src': f'/{kind}/{key}?v={updated*1000:.0f}', 'updated': updated}
    return found


def render_queue(now, problems):
    queue = read(QUEUE, lambda: load(QUEUE), {}, problems)
    batch = read(BATCH, lambda: load(BATCH), {}, problems)
    worker = working(queue.get('worker'))
    # A report never changes, pauses or restarts the normal worker. Prefer
    # that worker if it has jobs of its own, and keep both sets of results.
    if not batch:
        return queue, worker
    done = part(queue, 'done', []) + part(batch, 'done', [])
    if (any(queue.get(k) for k in ('running', 'encoding', 'pending')) or
            abs(now - number(batch.get('updated'))) > BATCH_TIMEOUT):
        return {**queue, 'done': done}, worker
    return {**batch, 'done': done}, bool(batch.get('running') or batch.get('encoding') or batch.get('pending'))


def current_log(site, stage, since):
    """Read only this attempt. Ignore an old log between claim and launch."""
    path = ROOT/'build/queue/logs'/f'{site}-{stage.replace(" ", "-")}.log'
    try:
        if path.stat().st_mtime >= since:
            with path.open('rb') as stream:
                return stream.read(512*1024).decode('utf8', errors='replace')
    except OSError:
        pass
    return ''


def activity(queue, running, encoding, entries):
    result = {}
    for site in ([running['id']] if running else []) + encoding:
        supplied = part(queue, 'activity', {}).get(site)
        if isinstance(supplied, dict) and isinstance(supplied.get('steps'), list):
            result[site] = supplied
            continue
        city = entries[site].get('collection') == 'Cities'
        if site in encoding:
            started = number(part(queue, 'encoding_started', {}).get(site))
            stage = 'export' if started and current_log(site, 'export', started) else 'encoding'
            result[site] = describe('', started=started, stage=stage, city=city, checks=False)
        elif running['stage'] in ('starting', 'landscapes portrait', 'landscapes wide',
                                   'models both', 'models portrait', 'models wide'):
            started = running['started']
            text = current_log(site, running['stage'], number(running.get('since')) or started)
            result[site] = describe(text, started=started, stage=running['stage'], city=city,
                                    light=running.get('light', False), checks=False)
            if running.get('wideReady'):
                result[site]['wideReady'] = True
    return result


def throughput(done):
    """Completions per hour from the latest uninterrupted run, including overlap."""
    times = [r['finished'] for r in done if r['ok'] and 0 < r['finished']-r['started'] < ASLEEP][-7:]
    while len(times) >= 3:
        if all(0 < b-a < ASLEEP for a, b in zip(times, times[1:])):
            return (len(times)-1)*3600/(times[-1]-times[0])
        times.pop(0)


def snapshot():
    now = time.time()
    problems = []
    published = read('viewer/catalog.json', lambda: catalog(unfinished=False), [], problems)
    unfinished = read('viewer/drafts', drafts, {}, problems)
    progress = part(read(PROGRESS, lambda: load(PROGRESS), {}, problems), 'scenes', {})
    roadmap = read(ROADMAP, lambda: load(ROADMAP), {}, problems)
    queue, worker = render_queue(now, problems)
    entries = {scene['id']: scene for scene in published}
    live = set(entries)
    for key, draft in unfinished.items():
        # A draft on its own is only the sky and the framing of a city still to be started.
        if key in progress or (ROOT/f'tools/scene_{key}.py').is_file():
            entries.setdefault(key, draft['catalog'])

    paused = bool(queue.get('paused'))
    running = part(queue, 'running', {})
    if not whole(running, 'id', 'stage', 'started') or running['id'] not in entries:
        running = None
    encoding = [key for key in part(queue, 'encoding', []) if key in entries]
    pending = [key for key in part(queue, 'pending', []) if key in entries]
    dropped = []
    if worker is False:
        # When it starts again, the queue repeats the scene it was rendering
        # but no longer knows about the ones it was encoding.
        if running:
            pending.insert(0, running['id'])
        dropped, running, encoding = encoding, None, []
    done = [row for row in part(queue, 'done', []) if whole(row, 'id', 'ok', 'started', 'finished') and row['id'] in entries]
    done.sort(key=lambda row: row['finished'])
    latest = {row['id']: row for row in done}
    # A new bake of the model alone takes about half as long as a whole scene.
    lit = {key for key in part(queue, 'surfaces', []) if key in pending}
    full, quick = ([row for row in done if bool(row.get('light')) == light] for light in (False, True))
    average, pace = durations(full, None if running and running.get('light') else running)
    brief = durations(quick, None)[1] or (pace and .55*pace)
    starts = {}
    if pace and worker is not False and not paused:
        clock = max(now, running['started']+(brief if running.get('light') else pace)) if running else now
        for key in pending:
            starts[key] = clock
            clock += brief if key in lit else pace

    cities = [city for city in part(roadmap, 'cities', []) if isinstance(city, dict) and city.get('city')]
    cities.sort(key=lambda city: -number(city.get('population')))
    cities = [{**city, 'rank': rank} for rank, city in enumerate(cities, 1)]
    places = {city['scene']: city for city in reversed(cities) if city.get('scene')}

    scenes = []
    for key, scene in entries.items():
        entry = part(progress, key, {})
        noted = number(entry.get('updated'))
        result = latest.get(key)
        pictures = images(key, key in live)
        newest = max(pictures.values(), key=lambda image: image['updated'], default=None)
        in_app = pictures.get('thumb')
        state = entry.get('state')
        if state not in STATES:
            state = 'live' if key in live else 'drawing'
        # Only the catalog decides whether a scene is live.
        if key in live:
            state = {'drawing': 'revising'}.get(state, state)
        else:
            state = {'revising': 'drawing', 'live': 'review'}.get(state, state)
        # Nobody has written a note since the queue finished the scene.
        if result and result['finished'] > noted:
            state = 'review' if result['ok'] else 'failed'
        if state == 'review' and in_app and in_app['updated'] > max(noted, result['finished'] if result else 0):
            state = 'live'
        if running and key == running['id']:
            state = 'rendering'
        elif key in encoding:
            state = 'encoding'
        elif key in pending:
            state = 'waiting'
        elif key in dropped:
            state = 'failed'
            result = {'ok': False, 'problem': 'The queue stopped while the files were being encoded.'}
        # A checkout rewrites hundreds of thumbnails within seconds. release.py
        # records the publication in progress.json, which travels with the art.
        # Retain the actual mtime for cache keys and newer local queue work.
        publication = in_app and in_app['updated']
        if in_app and state == entry.get('state') == 'live' and noted:
            publication = noted
        times = [noted, publication if newest is in_app else newest and newest['updated'],
                 result and result.get('finished')]
        if key not in live and not noted:
            times.append(modified(DRAFTS/(key+'.json')))
        note = entry.get('note') or ''
        if key in lit or running and key == running['id'] and running.get('light'):
            note = 'The same picture, with a sharper 3D model'
        place = places.get(key, {})
        scenes.append({
            'id': key,
            'name': scene.get('name', key),
            'description': scene.get('description', ''),
            'collection': scene.get('collection', 'Energy'),
            'live': key in live,
            'state': state,
            'note': note,
            'updated': max(filter(None, times), default=None),
            # The picture in the app, then whichever picture is the most recent.
            'image': in_app or newest,
            'latest': newest,
            'published': publication,
            'starts': starts.get(key),
            'result': result and {name: result.get(name) for name in ('ok', 'finished', 'minutes', 'problem')
                                  if name != 'minutes' or result['finished']-result['started'] < ASLEEP},
            **{name: place.get(name) for name in ('country', 'area', 'population', 'rank')},
        })

    states = {scene['id']: scene['state'] for scene in scenes}
    coming = [{**city, 'planned': city.get('scene') in entries} for city in cities
              if city.get('scene') not in live and states.get(city.get('scene'), 'planned') == 'planned']
    coming += [{'city': scene['name'], 'subject': scene['description'], 'scene': scene['id'], 'planned': True}
               for scene in scenes if scene['state'] == 'planned' and not scene['live'] and scene['id'] not in places]
    midnight = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    free = shutil.disk_usage(ROOT).free
    minimum = number(queue.get('minimumFree')) or MINIMUM_FREE
    machine = part(queue, 'machine', {})
    if abs(now-number(machine.get('time'))) > 15:
        machine = None
    jobs = activity(queue, running, encoding, entries)
    prepared = [k for k in part(queue, 'prepared', []) if k in pending]
    return {
        'now': now,
        'counts': {
            'live': len(live),
            'drawing': sum(state in ('drawing', 'revising') for state in states.values()),
            'waiting': sum(state in ('waiting', 'ready') for state in states.values()),
            'rendered_today': len({row['id'] for row in done if row['ok'] and row['finished'] >= midnight}),
            'failed': sum(state == 'failed' for state in states.values()),
            # A suburb only counts once it has a scene of its own.
            'covered': sum(city.get('scene') in live for city in cities),
            'cities': sum(city.get('scene') in live or not city.get('suburb_of') for city in cities),
        },
        'queue': {
            'worker': worker, 'paused': paused, 'running': running, 'encoding': encoding, 'pending': pending,
            'average': average, 'pace': pace, 'free': free, 'full': free < minimum, 'minimumFree': minimum,
            'activity': jobs, 'machine': machine, 'throughput': throughput(done),
            'prepared': prepared, 'hold': queue.get('hold'),
            'preparing': queue.get('preparing'), 'portraitReady': bool(prepared and queue.get('portrait_ready')),
            'scripts': [k for k in pending if (ROOT/f'tools/scene_{k}.py').is_file() or k == 'alpine'],
        },
        'scenes': scenes,
        'coming': coming,
        'roadmap': {name: roadmap.get(name) for name in ('updated', 'method', 'sources', 'paused')} if cities else None,
        'problems': problems,
    }
