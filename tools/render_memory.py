"""Keep renders within the memory of one GPU.

A Cycles process on Metal reserves about 7 GB for any image size, so a 32 GB machine
has room for the production bake and one preview. Previews take turns there and on the
processor, which is about as fast at that size. A render that still runs out of memory
is repeated once others have finished.
"""
from contextlib import contextmanager
import time

SHORTAGE = 'Insufficient Memory'
PAUSES = 15, 30, 60, 120


@contextmanager
def turn(*paths):
    """Wait for any of these lock files and yield the one that was free.

    The system releases it if the process dies.
    """
    import fcntl
    while True:
        for path in paths:
            with open(path, 'w') as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield path
                return
        time.sleep(.3)


def patiently(action, **options):
    """Run a Blender render or bake operator, again if the GPU was full."""
    import bpy
    settings = bpy.context.scene.render
    for pause in (*PAUSES, None):
        try:
            return action(**options)
        except RuntimeError as error:
            if pause is None or SHORTAGE not in str(error):
                raise
        print(f'GPU memory full, trying again in {pause} s', flush=True)
        # Switching this off also drops the failed session.
        kept, settings.use_persistent_data = settings.use_persistent_data, False
        time.sleep(pause)
        settings.use_persistent_data = kept
