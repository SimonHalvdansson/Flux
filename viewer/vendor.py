"""Cache only the Three.js modules used by the viewer, locally in build/."""
import base64
import hashlib
import io
import json
import tarfile
import urllib.request
from pathlib import Path

VERSION = '0.180.0'
path = Path(__file__).resolve().parents[1] / 'build' / 'three' / VERSION
files = ['build/three.module.js', 'build/three.core.js', 'examples/jsm/controls/OrbitControls.js',
         'examples/jsm/loaders/GLTFLoader.js', 'examples/jsm/utils/BufferGeometryUtils.js', 'LICENSE']

def setup():
    if all((path / name).is_file() for name in files): return
    meta = json.load(urllib.request.urlopen('https://registry.npmjs.org/three/' + VERSION,timeout=30))
    blob = urllib.request.urlopen('https://registry.npmjs.org/three/-/three-'+VERSION+'.tgz',timeout=90).read()
    digest = 'sha512-' + base64.b64encode(hashlib.sha512(blob).digest()).decode()
    if digest != meta['dist']['integrity']: raise ValueError('Three.js integrity mismatch')
    with tarfile.open(fileobj=io.BytesIO(blob)) as archive:
        for name in files:
            dest = path / name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(archive.extractfile('package/'+name).read())
if __name__ == '__main__': setup()
