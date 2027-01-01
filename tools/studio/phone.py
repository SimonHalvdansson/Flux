"""Shows a packed model on the computer the way the phone draws it. The other scripts import this one.

    mesh = read_mesh('bonn', wide, base)                   the triangles, base as version() in common.py returns it
    image = view(mesh, 'night', 1500, tab=2, tilt=(1, -1))  the picture, 1500 pixels along the longer side
    painting(scenes()['bonn'], wide, 'night', base)        the painting in the same frame

The tabs are 0 to 2, a tilt of -1 to 1 leans the phone sideways and up or down. The camera follows SceneCamera.kt.
phone.cpp does the drawing. It is compiled when it changed, which needs a C++ compiler (on a Mac: xcode-select --install).
"""
import ctypes
from functools import lru_cache
import hashlib
import io
import math
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import NamedTuple

import numpy as np
from PIL import Image

from common import HERE, ROOT, art, out
import model_layers as layers
from model_streams import HEADER, decoded

# Surfaces that carry the light of the painting along with the lens and not with the wall.
PROJECTED = [layers.GLASS, layers.WATER, layers.FALL, layers.FOAM, layers.GRASS, layers.FOLIAGE, layers.PAVING, layers.TERRAIN]


class Mesh(NamedTuple):
    site: str
    wide: bool
    live: object            # the folder with the textures
    width: int              # of the texture, whose rows from top on have a mask of leaves and steam
    height: int
    top: int
    pivot: float            # how far away the point is that the camera turns around
    solid: int              # corners before the transparent ones, and before what only the landscape view shows
    portrait: int
    points: np.ndarray
    uv: np.ndarray
    kind: np.ndarray
    index: np.ndarray
    alpha: np.ndarray
    camera: tuple           # span, rise, focal length, eye x, d, z, cosine and sine


class Pose(NamedTuple):
    turn: tuple             # cosine and sine of the turn to the side, then of the look down
    move: tuple             # of the eye, in metres x, d, z


def read_mesh(site, wide=False, base=ROOT):
    folder = art(site, base)
    live = folder/('wide' if wide and site in layers.TWO_SETS else '')/'live'
    data = (live/'mesh.bin').read_bytes()
    _, solid, total, count, w, h, top, *rest = HEADER.unpack_from(data)
    data = decoded(data)
    corners = np.frombuffer(data, '<u2', count*6).reshape(6, count).cumsum(axis=1, dtype='<u2').T
    index = np.frombuffer(data, '<u4', total, 12*count).cumsum(dtype='<u4')
    # Do not pass an incomplete or corrupt delivery to the native rasteriser.
    if (not (0 < rest[-1] <= solid <= total and count and 0 < w <= 2048 and 0 < h <= 3584)
            or total % 3 or solid % 3 or rest[-1] % 3 or index.max() >= count
            or not np.isfinite(rest).all()):
        raise ValueError(f'{site}: invalid model dimensions or triangle indices')
    view = folder/('wide' if wide else '')/'villa.mesh'
    if not view.is_file():
        view = art(site)/('wide' if wide else '')/'villa.mesh'
    magic, _, _, *camera = struct.unpack_from('<4sHH8f', view.read_bytes())
    if (magic != b'FLX4' or not np.isfinite(camera).all() or min(camera[:3]) <= 0 or
            not .1 < camera[0]/camera[1] < 10):
        raise ValueError(f'{site}: invalid camera')
    return Mesh(site, wide, live, w, h, top, rest[6], solid, rest[-1],
                corners[:,:3].astype(float)*(np.array(rest[3:6])/65535.)+rest[:3], corners[:,3:5]*np.array([w, h])/65535.,
                corners[:,5], index, np.frombuffer(data, np.uint8, -1, 12*count+4*total).reshape(h-top, w),
                tuple(camera))


def skin(mesh, light):
    """The texture of a model in one light."""
    return np.array(Image.open(mesh.live/f'{light}.avif').convert('RGB'))


def pose(mesh, tab, tilt):
    _, _, focal, _, _, _, c, s = mesh.camera
    yaw = min(.033, 4.25/focal)*tab-min(.019, 2.55/focal)*tilt[0]
    down = math.atan2(s, c)+min(.013, 1.8/focal)*tab-.0135*tilt[1]
    far = mesh.pivot*(1+.009*tab)
    a, b, g, j = math.cos(yaw), math.sin(yaw), math.cos(down), math.sin(down)
    return Pose((a, b, g, j), (far*b*g, mesh.pivot*c-far*a*g, far*j-mesh.pivot*s))


def ground(mesh, x, y, height=0., tab=0, tilt=(0, 0)):
    """The point x, d of the scene at this height that is seen at a place of the view, given in fractions."""
    span, rise, focal, *eye, _, _ = mesh.camera
    (a, b, g, j), move = pose(mesh, tab, tilt)
    eye = np.add(eye, move)
    ray = np.array([-b*g, a*g, -j])+(x-.5)*span/focal*np.array([a, b, 0.])+(.5-y)*rise/focal*np.array([-b*j, a*j, g])
    return (eye+(height-eye[2])/ray[2]*ray)[:2]


@lru_cache(None)
def rasteriser():
    source = HERE/'phone.cpp'
    windows = sys.platform == 'win32'
    extension = 'dll' if windows else 'so'
    library = out(f'phone-{hashlib.sha1(source.read_bytes()).hexdigest()[:10]}.{extension}')
    if not library.is_file():
        # Several checks can start at once. Keep compiler outputs separate
        # and leave a loaded Windows DLL alone if another check finished first.
        with TemporaryDirectory(dir=library.parent) as folder:
            new = Path(folder)/library.name
            try:
                if windows:
                    subprocess.run(['cl', '/nologo', '/O2', '/std:c++17', '/EHsc', '/LD', source,
                                    '/link', '/EXPORT:draw', f'/OUT:{new}'], cwd=folder, check=True)
                else:
                    subprocess.run(['c++', '-O3', '-std=c++17', '-shared', '-fPIC', '-o', new, source], check=True)
            except FileNotFoundError:
                if windows:
                    raise SystemExit('Run this once in the x64 Visual Studio Developer shell to compile phone.cpp') from None
                raise SystemExit('phone.cpp needs a C++ compiler. On a Mac: xcode-select --install') from None
            try:
                new.rename(library)
            except FileExistsError:
                pass
    draw = ctypes.CDLL(str(library)).draw
    draw.restype = None
    draw.argtypes = [ctypes.c_int]*5+[ctypes.c_void_p]*4+[ctypes.c_int]*2+[ctypes.c_void_p]*6+[ctypes.c_int]
    return draw


def view(mesh, light, pixels, tab=0, tilt=(0, 0), texture=None, layers_too=False):
    """The picture, or with layers_too: colours, depth, kind of surface (999 is empty) and number of the triangle."""
    texture = skin(mesh, light) if texture is None else texture
    if texture.shape != (mesh.height, mesh.width, 3):
        raise ValueError(f'{mesh.site}: the texture is {texture.shape[1]}x{texture.shape[0]}, the model expects {mesh.width}x{mesh.height}')
    span, rise, focal, *eye, c, s = mesh.camera
    w, h = (pixels, round(pixels*rise/span)) if mesh.wide else (round(pixels*span/rise), pixels)
    (a, b, g, j), move = pose(mesh, tab, tilt)
    ray = mesh.points-eye
    q = np.where(np.isin(mesh.kind, PROJECTED) | (mesh.kind >= 512), ray[:,1]*c-ray[:,2]*s, 1.)
    x, y, z = (ray-move).T
    # Kinds from 512 on are water. The number says how far its reflections move along with the eye.
    x += move[0]*np.maximum(0., mesh.kind.astype(float)-512.)/255.
    forward = y*a-x*b
    near = 1/np.maximum(.05, forward*g-z*j)
    u = w*(.5+(x*a+y*b)*focal*near/span)
    v = h*(.5-(forward*j+z*g)*focal*near/rise)
    corners = np.ascontiguousarray(np.column_stack((u, v, near, q*near, mesh.uv*(q*near)[:,None], mesh.kind)), np.float32)
    index, solid = mesh.index, mesh.solid
    if not mesh.wide:
        index, solid = np.concatenate([index[:mesh.portrait], index[solid:]]), mesh.portrait
    colours, depth = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), np.float32)
    kinds, faces = np.full((h, w), 999, np.uint16), np.full((h, w), -1, np.int32)
    heights = np.ascontiguousarray(mesh.points[:,2], np.float32) if mesh.site == 'oslo' else None
    # In open water the sun path has its own projection, separate from
    # the tower reflections. Without it the review flags a missing strip
    # at every sunrise and sunset. Same varyings as MODEL_VERTEX, at rest.
    sunlight = None
    if mesh.width >= 605 and mesh.height >= 749 and (
            (mesh.site == 'offshore' and light != 'night') or
            (mesh.site == 'oil' and light not in ('night','day'))):
        horizon = (4.9 if mesh.site == 'offshore' else 1.195)*mesh.pivot
        dx, dy, dz = np.array(move)/horizon
        along = y*c-z*s
        across = x*(1-dy*c+dz*s)+dx*along
        height = ray[:,1]*s+ray[:,2]*c
        sunlight = np.ascontiguousarray(np.column_stack(
            (across*focal*near, height*focal*near, along*near)), np.float32)
    texture = np.ascontiguousarray(texture)
    rasteriser()(w, h, mesh.width, mesh.height, mesh.top,
                 *(array.ctypes.data for array in (texture, mesh.alpha, corners, index)), len(index), solid,
                 *(array.ctypes.data for array in (colours, depth, kinds, faces)),
                 None if heights is None else heights.ctypes.data, None if sunlight is None else sunlight.ctypes.data,
                 ('night', 'dusk', 'dawn', 'evening', 'day').index(light))
    return (colours, depth, kinds, faces) if layers_too else Image.fromarray(colours)


def painting(scene, wide, light, base=ROOT):
    """The picture that the app shows without a model, cut to the frame of the phone or of the landscape view."""
    city = scene.get('collection') == 'Cities'
    folder = art(scene['id'], base)/('wide' if wide and not city else '')
    frame = Image.open(folder/f'{light}.avif').convert('RGB')
    if city:
        return frame.crop((0, 381, 2304, 2057) if wide else (579, 0, 1725, 2438))
    if (folder/'canopy.alpha').is_file():
        # The leaves that move in the wind lie in a layer of their own.
        alpha, colour = (folder/'canopy.alpha').read_bytes(), (folder/f'wind_{light}.webp').read_bytes()[12:]
        leaves = Image.open(io.BytesIO(b'RIFF'+struct.pack('<I', 4+len(alpha)+len(colour))+b'WEBP'+alpha+colour))
        frame.paste(leaves, (0, frame.height-leaves.height), leaves)
    return frame


def pair(site, scene, wide, light, pixels, base):
    """Model and painting of a scene in the same size, both seen from the first tab."""
    live = view(read_mesh(site, wide, base), light, pixels)
    return live, painting(scene, wide, light, base).resize(live.size, Image.Resampling.LANCZOS)
