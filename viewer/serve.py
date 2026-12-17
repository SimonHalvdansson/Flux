"""Run python viewer/serve.py. No web framework, package manager or Android SDK required."""
import argparse
import json
import mimetypes
import shutil
import socket
import struct
import subprocess
import sys
import threading
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import vendor

here = Path(__file__).resolve().parent
root = here.parent
location = here/'.cache-path'
cache = Path(location.read_text().strip()) if location.exists() else root/'build/review'
catalog_file = here/'catalog.json'

def read_catalog():
    return json.loads(catalog_file.read_text(encoding='utf8'))

def blend(key, wide):
    folder = root/('build/hillside' if key=='alpine' else 'build/mobile/'+key)
    source=folder/('wide' if wide else '')/('Hillside.blend' if key=='alpine' else key+'.blend')
    # Prefer the latest camera saved by the Blender tools in this checkout.
    if source.is_file(): return source
    return cache/'sources'/(key+('-wide' if wide else '')+'.blend')

export_lock = threading.Lock()

def find_blender(args):
    exe = args.blender or shutil.which('blender')
    if not exe:
        exe = next(Path('C:/Program Files/Blender Foundation').glob('Blender */blender.exe'),None)
    return exe

def export_camera(exe, key, wide, from_scripts):
    source=blend(key,wide)
    command=[exe,'-b','-t','5','--python-exit-code','1']
    if source.exists() and not from_scripts:
        command.extend([source,'-P',here/'export.py'])
    else:
        # Fresh checkouts already carry the light bakes, so rebuild only the geometry.
        generator = 'hillside.py' if key=='alpine' else 'landscapes.py'
        command.extend(['--factory-startup','-P',root/'tools'/generator,'-P',here/'export.py',
                        '--','1536' if wide else '2600','27',key,'review'])
        if wide: command.append('wide')
    subprocess.run(command,check=True)

# Refresh the allowlist when a running studio picks up a changed catalog.
@lru_cache(maxsize=1)
def assets(catalog_mtime):
    models={}
    paths={'/'+name:here/name for name in ['index.html','app.js','style.css','catalog.json','dashboard.js','dashboard.css']}
    paths['/']=here/'index.html'
    font = 'font/google_sans_flex_rounded_variable.ttf'
    paths['/'+font]=root/'app/src/main/res'/font
    for path in vendor.files: paths['/three/'+path]=vendor.path/path
    base=root/'app/src/main/assets/hillside'
    for scene in read_catalog():
        key=scene['id']
        folder=base if key=='alpine' else base/key
        paths['/thumb/'+key]=here/'thumbnails'/(key+'.webp')
        for wide in (False,True):
            name=key+('-wide' if wide else '')
            paths['/model/'+name]=cache/(name+'.glb.gz')
            models['/model/'+name]=(key,wide)
            city = scene.get('collection') == 'Cities'
            lights = folder/'wide' if wide and not city else folder
            if city or key=='hydro':
                motion = 'motion.mask' if city else 'water.mask'
                paths[f'/map/{name}/motion'] = folder/('wide' if wide else '')/motion
            for phase in ('night','dawn','day','evening','dusk'):
                url = f'/map/{name}/{phase}'
                paths[url] = lights/(phase+'.avif')
                if not city and key != 'offshore':
                    paths[url+'-plants'] = lights/('wind_'+phase+'.webp'), lights/'canopy.alpha'

    return paths,models

class StudioServer(ThreadingHTTPServer):
    # Windows otherwise lets a second server bind to the same port.
    if sys.platform == 'win32':
        allow_reuse_address = False

        def server_bind(self):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        routes,models=assets(catalog_file.stat().st_mtime_ns)
        route=routes.get(path)
        file,mask=route if isinstance(route,tuple) else (route,None)
        model=path in models
        if model and not file.is_file() and self.server.blender:
            # Only the local studio may trigger Blender, never third-party embeds.
            if self.headers.get('Sec-Fetch-Site') != 'same-origin':
                self.send_error(403)
                return
            # Blender uses substantial memory and publishes each file atomically.
            with export_lock:
                if not file.is_file():
                    self.log_message('Generating %s', path)
                    try:
                        export_camera(self.server.blender, *models[path], self.server.from_scripts)
                    except (OSError, subprocess.CalledProcessError) as error:
                        self.log_error('Export failed: %s', error)
                        self.send_error(500, 'Model export failed')
                        return
        if not file or not file.is_file() or (mask and not mask.is_file()):
            self.send_error(404)
            return
        tag=f'"{file.stat().st_mtime_ns}-{mask.stat().st_mtime_ns if mask else 0}"'
        length=file.stat().st_size+(mask.stat().st_size if mask else 0)
        if self.headers.get('If-None-Match')==tag:
            self.send_response(304)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header('Content-Type','model/gltf-binary' if model else
            'image/avif' if file.suffix=='.avif' else
            'text/javascript' if file.suffix=='.js' else mimetypes.guess_type(file)[0] or 'application/octet-stream')
        if model: self.send_header('Content-Encoding','gzip')
        if file.suffix=='.mask': self.send_header('Content-Encoding','deflate')
        self.send_header('Content-Length',str(length))
        self.send_header('Cache-Control','no-cache')
        self.send_header('ETag',tag)
        self.end_headers()
        try:
            with file.open('rb') as src:
                if mask:
                    # Restore the two shared foreground chunks exactly as on
                    # Android, without decoding images or needing Pillow here.
                    self.wfile.write(b'RIFF'+struct.pack('<I',length-8)+b'WEBP')
                    with mask.open('rb') as coverage:
                        shutil.copyfileobj(coverage,self.wfile,262144)
                    src.seek(12)
                shutil.copyfileobj(src,self.wfile,262144)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError): pass

if __name__=='__main__':
    catalog=read_catalog()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--blender')
    parser.add_argument('--from-scripts',action='store_true',help='Regenerate geometry from the procedural sources even when a .blend exists')
    parser.add_argument('--export',choices=['all']+[s['id'] for s in catalog])
    args=parser.parse_args()
    if args.export:
        exe=find_blender(args)
        if not exe:
            sys.exit('Blender is required for export. Specify the executable with --blender.')
        for scene in catalog:
            key=scene['id']
            if args.export in ('all',key):
                for wide in (False,True):
                    export_camera(exe,key,wide,args.from_scripts)
    else:
        vendor.setup()
        routes,models=assets(catalog_file.stat().st_mtime_ns)
        server=StudioServer(('127.0.0.1',args.port),Handler)
        server.blender=find_blender(args)
        server.from_scripts=args.from_scripts
        if not server.blender and any(not routes[url].is_file() for url in models):
            print('Missing models. Start with --blender PATH to generate them on demand.')
        print(f'Flux scenes at http://127.0.0.1:{args.port}/',flush=True)
        server.serve_forever()
