"""Small, read-only queries shared by the scene checks, the contact sheets and brief."""
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
import time

from common import ROOT, STAGE, STUDIO, art, files, shown

if str(ROOT/'viewer') not in sys.path:
    sys.path.insert(1, str(ROOT/'viewer'))
import status


def queue_view():
    """Same inputs as /status, without querying the browser or taking a worker lock."""
    problems = []
    data, working = status.render_queue(time.time(), problems)
    return data, working, problems


def writing(data):
    """Also protect the second camera while it is being prepared ahead of a bake."""
    current = data.get('running') or {}
    ahead = data.get('preparing') or {}
    return {key for key in [current.get('id'), ahead.get('id'), *data.get('encoding', ()),
                            *data.get('prepared', ()), *[(item.get('preparing') or {}).get('id')
                            for item in data.get('activity', {}).values()]] if key}


def location(base):
    return {ROOT: 'app', STAGE: 'stage'}.get(base, str(shown(base)))


def report_path(site, base):
    # A check of the app or a saved copy must never replace the staging verdict.
    if base in (ROOT, STAGE):
        folder = location(base)
    else:
        import hashlib
        folder = hashlib.sha256(str(base.resolve()).encode()).hexdigest()[:12]
    return STUDIO/'screen'/folder/(site+'.json')


def read_json(path, default=None):
    try:
        return json.loads(path.read_text(encoding='utf8'))
    except (OSError, ValueError):
        return default


def replace_text(path, text):
    """Always expose either the old complete report or the new one."""
    from scene_queue import replace_snapshot
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False, newline='\n')
    tmp = Path(stream.name)
    try:
        with stream:
            stream.write(text)
        replace_snapshot(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def stamps(site, base):
    """File names, lengths and write times suffice to invalidate a report on a new bake."""
    directory = art(site, base)
    paths = [directory/name for name in sorted(files(directory))]
    paths.append(base/'viewer/thumbnails'/(site+'.webp'))
    if base == ROOT:
        from scene_paths import pack_of, preview
        if pack_of(site):
            paths.extend(preview(site, night) for night in (False, True))
    result = {}
    for path in paths:
        try:
            st = path.stat()
        except FileNotFoundError:
            continue
        result[path.relative_to(base).as_posix()] = [st.st_size, st.st_mtime_ns]
    return result


def latest(site, base, full=False):
    value = read_json(report_path(site, base))
    if (isinstance(value, dict) and value.get('id') == site and
            (not full or value.get('level') == 'full') and value.get('files') == stamps(site, base)):
        return value
