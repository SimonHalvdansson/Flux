"""Run python viewer/serve.py. No web framework, package manager or Android SDK required."""
import argparse
import json
import mimetypes
import shutil
import struct
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import vendor

here = Path(__file__).resolve().parent
root = here.parent
location = here/'.cache-path'
cache = Path(location.read_text().strip()) if location.exists() else root/'build/review'
catalog = json.loads((here/'catalog.json').read_text(encoding='utf8'))

def blend(key, wide):
    folder = root/('build/hillside' if key=='alpine' else 'build/mobile/'+key)
    source=folder/('wide' if wide else '')/('Hillside.blend' if key=='alpine' else key+'.blend')
    # Prefer the latest camera saved by the Blender tools in this checkout.
    if source.is_file(): return source
    return cache/'sources'/(key+('-wide' if wide else '')+'.blend')

def export(args):
    exe = args.blender or shutil.which('blender')
    if not exe:
        exe = next(Path('C:/Program Files/Blender Foundation').glob('Blender */blender.exe'),None)
    if not exe:
        sys.exit('Blender is required for export. Specify the executable with --blender.')
    for scene in catalog:
        key=scene['id']
        if args.export not in ('all',key): continue
        for wide in (False,True):
            source=blend(key,wide)
            command=[exe,'-b','-t','5','--python-exit-code','1']
            if source.exists() and not args.from_scripts:
                command.extend([source,'-P',here/'export.py'])
            else:
                # Fresh checkouts already carry the light bakes, so rebuild only the geometry.
                generator = 'hillside.py' if key=='alpine' else 'landscapes.py'
                command.extend(['--factory-startup','-P',root/'tools'/generator,'-P',here/'export.py',
                                '--','1536' if wide else '2600','27',key,'review'])
                if wide: command.append('wide')
            subprocess.run(command,check=True)

def assets():
    paths={'/'+name:here/name for name in ['index.html','app.js','style.css','catalog.json']}
    paths['/']=here/'index.html'
    for path in vendor.files: paths['/three/'+path]=vendor.path/path
    base=root/'app/src/main/assets/hillside'
    for scene in catalog:
        key=scene['id']
        folder=base if key=='alpine' else base/key
        paths['/thumb/'+key]=here/'thumbnails'/(key+'.webp')
        for wide in (False,True):
            name=key+('-wide' if wide else '')
            paths['/model/'+name]=cache/(name+'.glb.gz')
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

    return paths

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        route=routes.get(path)
        file,mask=route if isinstance(route,tuple) else (route,None)
        if not file or not file.is_file() or (mask and not mask.is_file()):
            self.send_error(404)
            return
        model=path.startswith('/model/')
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
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--blender')
    parser.add_argument('--from-scripts',action='store_true',help='Regenerate geometry from the procedural sources even when a .blend exists')
    parser.add_argument('--export',choices=['all']+[s['id'] for s in catalog])
    args=parser.parse_args()
    if args.export:
        export(args)
    else:
        vendor.setup()
        routes=assets()
        if any(not file.exists() for url,file in routes.items() if url.startswith('/model/')):
            print('Missing models. Run python viewer/serve.py --export all to generate the full gallery.')
        server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
        print(f'Flux scenes at http://127.0.0.1:{args.port}/',flush=True)
        server.serve_forever()
