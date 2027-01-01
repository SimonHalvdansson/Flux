"""Optional overlap for city models on a Windows workstation.

One Blender session captures the environment. Another reads the same
.blend and unwraps buildings on the CPU. Keep the GPU sessions separate
unless a staggered run is requested and the device has ample free memory.
With no switches (including on Metal) the two processes run in order.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from scene_cache import ROOT, catalog
from scene_paths import art


def headroom(required_mib=8192):
    """Check physical and commit headroom separately. Unknown means serial."""
    if sys.platform != 'win32':
        return False
    import ctypes
    # MEMORYSTATUSEX has two DWORDs followed by seven DWORDLONGs.
    status = (ctypes.c_uint64*8)(64)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return False
    return min(status[2], status[4]) >= required_mib*1024**2


def gpu_headroom():
    """Only the explicit staggered experiment can run two GPU passes."""
    if not headroom():
        return False
    try:
        device = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'],
                                capture_output=True, check=True, timeout=3)
        # Multi-device selection and unified memory need a different budget.
        return int(device.stdout.strip()) >= 7168
    except (OSError, subprocess.SubprocessError, ValueError):
        return False


def wide_signature(site):
    """A warm camera is usable only during the same batch and design."""
    digest = hashlib.sha256()
    # Include shared scripts. A change in the city kit, camera or materials
    # must invalidate a camera even when the scene file itself did not move.
    for path in [*sorted((ROOT/'tools').glob('*.py')), ROOT/'viewer/catalog.json',
                 ROOT/'viewer/drafts'/(site+'.json')]:
        if path.name.startswith('test_') or (path.name.startswith('scene_') and path.stem != 'scene_'+site):
            continue
        if path.is_file():
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()


def wide_files(site, destination):
    folder = ROOT/'build/mobile'/site/'wide'
    packed = art(site, destination)/'wide'
    return [folder/(site+'.blend'), folder/'villa.mesh', folder/'motion.mask',
            packed/'villa.mesh', packed/'motion.mask']


def wide_ready(site, destination, receipt):
    """Existing .blend files alone never count as prepared for this run."""
    if not receipt or receipt.get('id') != site or receipt.get('design') != wide_signature(site):
        return False
    try:
        return receipt['writes'] == [p.stat().st_mtime_ns for p in wide_files(site, destination)]
    except (OSError, KeyError):
        return False


def prepare_wide(site, destination, log, *, portrait=False, progress=None):
    """Warm a queued city's wide geometry. Its lighting comes from portrait.

    Never do this with an energy scene or a house. Both their views would
    need the GPU. This is an optional stage, so a failed preparation simply
    falls back to the regular job when the city reaches the front.
    """
    if not headroom() or not any(s['id'] == site and s.get('collection') == 'Cities' for s in catalog()):
        return None
    if progress:
        progress('wide')
    design = wide_signature(site)
    command = [sys.executable, '-u', 'tools/pack_landscapes.py', '--bake', site, '--camera', 'wide',
               '--destination', str(destination)]
    env = dict(os.environ, PYTHONUTF8='1')
    env.pop('FLUX_DONE', None)
    started = time.time()
    with log.open('wb') as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, env=env)
    files = wide_files(site, destination)
    if result.returncode or any(not p.is_file() or p.stat().st_mtime < started-1 for p in files):
        return None
    receipt = dict(id=site, design=design, started=started, complete=True,
                   writes=[p.stat().st_mtime_ns for p in files])
    if portrait and headroom(9216):
        # This is a second CPU-only job in the same lane. Do not build
        # both cameras at once or keep a third Blender session idle.
        try:
            if progress:
                progress('portrait')
            prepare_portrait(site, receipt, log, env)
        except (OSError, subprocess.SubprocessError) as error:
            print(f'{site}: deferring portrait geometry ({error})', flush=True)
    return receipt


def stamp(path):
    if path.is_file():
        info = path.stat()
        return [info.st_size, info.st_mtime_ns]


def prepare_portrait(site, receipt, log, env):
    from pack_landscapes import bake_command
    directory = ROOT/'build/mobile'/site
    working = directory/(site+'.preparing.blend')
    previous = stamp(directory/(site+'.blend'))
    started = time.time()
    with log.open('ab') as stream:
        subprocess.run([*bake_command(site, False), 'prepare-portrait'], cwd=ROOT, check=True,
                       stdout=stream, stderr=subprocess.STDOUT, env=env)
    if working.stat().st_mtime >= started-1 and working.stat().st_size:
        receipt.update(portrait=stamp(working), previous=previous)


def take_portrait(site, receipt, blender):
    """Consume this job's saved geometry exactly once. Never reuse a stray .blend."""
    if (sys.platform != 'win32' or not isinstance(receipt, dict) or receipt.get('id') != site
            or not receipt.get('portrait') or 'previous' not in receipt
            or receipt.get('design') != wide_signature(site)):
        return None
    directory = ROOT/'build/mobile'/site
    working, target = directory/(site+'.preparing.blend'), directory/(site+'.blend')
    try:
        if stamp(working) != receipt['portrait'] or stamp(target) != receipt['previous']:
            return None
        working.replace(target)
    except OSError:
        return None
    print('Portrait geometry verified', site, flush=True)
    return [blender, '-b', '--factory-startup', '--python-exit-code', '1', str(target),
            '-P', 'tools/export_hillside.py']


def wait_for_gpu(folder):
    """Called from the surfaces Blender after CPU layout, before Cycles."""
    if folder is None:
        return
    (folder/'mapped').touch()
    start = time.monotonic()
    while not (folder/'go').is_file():
        if (folder/'failed').exists() or not folder.is_dir():
            raise RuntimeError('Environment pass did not finish')
        if time.monotonic()-start > 1800:
            raise TimeoutError('Waiting for the environment pass')
        time.sleep(.2)


def light_city(command, cwd, *, stagger=False):
    """Run the two passes once each, sharing only the completed terrain data."""
    with TemporaryDirectory(prefix='flux-model-') as folder:
        gate = Path(folder)
        env = [*command, '--only', 'environment', '--sync', folder]
        surfaces = [*command, '--only', 'surfaces']
        worker = None
        with subprocess.Popen(env, cwd=cwd) as capture:
            try:
                # never_seen() needs this run's land.npy. An old file in the
                # cache is not evidence of a complete write, hence this gate.
                while capture.poll() is None and not (gate/'ground').is_file():
                    time.sleep(.2)
                if capture.poll() is None and headroom(6144):
                    print('Mapping surfaces alongside the environment', flush=True)
                    worker = subprocess.Popen([*surfaces, '--sync', folder], cwd=cwd)
                    if stagger:
                        while capture.poll() is None and worker.poll() is None and not (gate/'mapped').is_file():
                            time.sleep(.2)
                        if (gate/'mapped').is_file() and capture.poll() is None and gpu_headroom():
                            print('Staggered GPU passes', flush=True)
                            (gate/'go').touch()
                if capture.wait():
                    raise subprocess.CalledProcessError(capture.returncode, env)
                print('Environment complete', flush=True)
                (gate/'go').touch()
            finally:
                if worker is not None:
                    if not (gate/'go').is_file():
                        (gate/'failed').touch()
                    worker.wait()
        if worker is None:
            subprocess.run(surfaces, cwd=cwd, check=True)
        elif worker.returncode:
            raise subprocess.CalledProcessError(worker.returncode, surfaces)
        else:
            print('Baked cover', flush=True)
