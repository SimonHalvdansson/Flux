"""Everything behind the landmark: a far city, its skyline, plains, water and mountains.

Import it after aim_camera. All positions are camera-local metres like the rest of
the kit: x right, d away from the camera, z up, angles in radians. Heights in the frame
use two more measures. `u` is metres right of the centre on the reference plane (the phone
shows about ±10.5, the full frame ±21). `top` is the fraction from the top of the full
frame, the same scale as the red ticks in the previews.

    import backdrop as bd

    # A city that fills the frame from 18 m to 105 m behind the origin. Its streets climb
    # the frame until they end at 42 % from the top. Houses shrink to 40 % on the way.
    town = bd.City('Stare Miasto', 268, near=18., far=105., top=.42, level=-.1, turn=.3)
    town.hill(-22., 80., 14., 3.)                               # before anything stands on it
    town.reserve(3., 30., 9., 7.)                               # keep a plot free
    town.avenue([(-30., 40.), (4., 46.), (40., 60.)], 1.4)      # lamps and rows of trees
    town.river([(-45., 60.), (5., 66.), (50., 58.)], 5.)        # quays and dark, glossy water
    town.put(bd.church(7.5, spires=2, wall='brick'), *town.spot(6.2, .46), .4, flood=.3)
    town.put(bd.skyscraper(9., 2., 2., style='glass'), *town.spot(-7., .44))
    town.put(bd.cooling_tower(3., steam=4.), *town.spot(14., .43))
    town.fill(kinds=('old', 'quarter', 'villas'))               # houses, yards, trees, lamps

    # Mountains from a real silhouette: (u, height) in frame metres above the foot line.
    bd.mountains('Sudetes', [(-22,.6), (-9,1.9), (-6,1.1), (4,.7), (12,1.4), (23,.5)],
                 d=150., foot=.415, haze=.5, snow=1.5)
    near = bd.hills('Ślęża', [(-23,.3), (3,.5), (9,1.6), (15,.4), (23,.5)], d=125., foot=.42, haze=.3)
    bd.put(bd.tv_tower(2.2), 'Raszów', *near.crest(9.), haze=.3, paint=True)

    # Farmland or open water instead of a city.
    fields = bd.plain('Pola', 7, near=40., far=120., level=-.3, top=.43)
    bd.water('Zatoka', near=30., far=140., level=-1.2, top=.40)

Layers: ranges, plains and the far part of a city (`paint=`) carry `Valley • ` names and
belong to the painted sky. Anything nearer is ordinary architecture made of few, large faces.
Windows of the far houses live in the wall material, so a house costs about 14 triangles.
"""
from math import atan2, ceil, cos, exp, floor, hypot, log, pi, sin, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

from city_kit import city_material, city_parts
from city_plots import Plots
from civic import frieze, lathe, polygon, rings
from hillside import (C, S, camera, color, coverage, focus, key, lamp, lighting,
                      mesh, moments, palettes, sunrise, sunset, surface, xyz)

# Scattered light along the line of sight. Cool against a warm sky, so that every
# plane keeps its own outline. Change single tones with air(evening='b9a9c0').
AIR = dict(dawn='b9a6c6', day='a9c4e4', evening='aba3c0', dusk='6f6795', night='22315c')


def air(**tones):
    """Set the colour of the haze for this scene. Call before drawing anything distant."""
    AIR.update(tones)


def mix(a, b, t):
    return tuple(p+(q-p)*t for p,q in zip(a,b))


def _air(phase, sky=0.):
    """Haze as linear light, drifting towards the low sky with distance."""
    # The violet band of the night sky would tint water and snow far too much.
    return mix(color(AIR[phase]), color(palettes[phase][3], .82), sky*(.25 if phase=='night' else 1))


class Lens:
    """The scene camera. Converts between the frame and camera-local metres."""
    def __init__(self):
        e = camera.location
        look = camera.rotation_euler.to_matrix() @ Vector((0,0,-1))
        self.x, self.d, self.z = C*e.x-S*e.y, S*e.x+C*e.y, e.z
        self.c, self.s = S*look.x+C*look.y, -look.z
        # Always the portrait frame. The landscape bake must find the same ground.
        self.rise = coverage*44.7
        self.pivot = -self.d*self.c+(self.z-3.76)*self.s

    def see(self, x, d, z):
        """Position in the frame as (u, top)."""
        a, b = d-self.d, z-self.z
        k = focus/(a*self.c-b*self.s)
        return (x-self.x)*k, .5-(a*self.s+b*self.c)*k/self.rise

    def at(self, u, top, d):
        """The point (x, z) at depth d that appears at u and top."""
        v, a = (.5-top)*self.rise, d-self.d
        b = a*(v*self.c-focus*self.s)/(focus*self.c+v*self.s)
        return self.x+u*(a*self.c-b*self.s)/focus, self.z+b

    def scale(self, d, z=0.):
        """Size in the frame of one metre at depth d."""
        return focus/((d-self.d)*self.c-(z-self.z)*self.s)

    def reach(self, d):
        """Half the width to fill at depth d, with room for the tabs and the tilt."""
        k = self.scale(d)
        return (24.6+.093*focus*max(0.,1-self.pivot*k/focus))/k

    def recede(self, near, level, far, top):
        """Ground z(d) that is flat at `near` and meets `top` in the frame at depth `far`.

        Beyond that it follows the line of sight, so nothing past the skyline shows.
        """
        def height(d):
            return (.5-self.see(0.,d,level)[1])*self.rise
        v0, v1, span = height(near), (.5-top)*self.rise, far-near
        mean = (v1-v0)/span
        m0 = (height(near+.1)-height(near-.1))/.2
        m1 = max(.22*mean, min(.8*mean, 2*mean-m0))
        m0 = min(m0, 2.9*mean) if mean > 0 else mean

        def ground(d):
            if d <= near:
                return level
            t = min(1.,(d-near)/span)
            v = ((1+2*t)*(1-t)**2*v0+t*(1-t)**2*span*m0+t*t*(3-2*t)*v1+t*t*(t-1)*span*m1)
            return self.at(0.,.5-v/self.rise,d)[1]
        return ground


# --- Mountains ---------------------------------------------------------------------------

def _hash(i, j, seed):
    h = np.sin(i*127.1+j*311.7+seed*74.7)*43758.5453
    k = np.sin(i*269.5+j*183.3+seed*41.3)*21753.1337
    return h-np.floor(h), k-np.floor(k)


def _noise(x, y, seed):
    """Smooth gradient noise, about -1 to 1."""
    i, j = np.floor(x), np.floor(y)
    f, g = x-i, y-j
    u, v = f*f*f*(f*(f*6-15)+10), g*g*g*(g*(g*6-15)+10)
    def corner(a, b):
        p, q = _hash(i+a, j+b, seed)
        return (2*p-1)*(f-a)+(2*q-1)*(g-b)
    low = corner(0,0)+u*(corner(1,0)-corner(0,0))
    high = corner(0,1)+u*(corner(1,1)-corner(0,1))
    return 1.5*(low+v*(high-low))


def _fractal(x, y, seed, octaves=4, gain=.5):
    return sum(gain**k*_noise(x*2.03**k, y*2.03**k, seed+k) for k in range(octaves))


def _gullies(x, y, gx, gy, seed):
    """Stripes that run down the slope (gx, gy), blended from neighbouring cells.

    Repeating this at finer scales on its own result makes the branches of a watershed.
    """
    i, j = np.floor(x), np.floor(y)
    f, g = x-i, y-j
    px, py = gy, -gx
    total = height = dx = dy = 0.
    for a in range(-2,2):
        for b in range(-2,2):
            p, q = _hash(i-a, j-b, seed)
            u, v = f+a-.5*p, g+b-.5*q
            w = np.exp(-2*(u*u+v*v))
            t = 2*pi*(u*px+v*py)
            total = total+w
            height = height+np.cos(t)*w
            s = -np.sin(t)*w
            dx, dy = dx+s*px, dy+s*py
    return height/total, dx/total, dy/total


class Range:
    """A finished range. crest(u) and slope(u, t) give (x, d, z) for something on top."""
    def __init__(self, lens, us, crest, rows, points):
        self.lens, self.us, self.heights, self.rows, self.points = lens, us, crest, rows, points

    def slope(self, u, t):
        """A point on the front, t from 0 at the crest to 1 at the foot."""
        i = int(np.argmin(np.abs(self.us-u)))
        return tuple(float(v) for v in self.points[i,min(self.rows,max(0,round(t*self.rows)))])

    def crest(self, u):
        i = int(np.argmin(np.abs(self.us-u)))
        j = int(np.argmin([self.lens.see(*p)[1] for p in self.points[i]]))
        return tuple(float(v) for v in self.points[i,j])


def _suns():
    """Directions towards the sun in (x, towards the viewer, z) for the painted light."""
    found = {}
    for phase, (v,*_) in lighting.items():
        turned = sunset < 0 if phase in ('evening','dusk') else phase == 'dawn' and sunrise > 0
        x = -v[0] if turned else v[0]
        n = sqrt(x*x+v[1]**2+v[2]**2)
        found[phase] = (x/n, -v[1]/n, v[2]/n)
    return found


def _painted(name, haze, sky, grain, tone):
    """Light, colour and haze from vertex attributes, through the scene's daily sun."""
    mat = surface('Range • '+name, tone, .9)
    mat.cycles.emission_sampling = 'NONE'
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    def attribute(label, out='Color'):
        a = new('ShaderNodeAttribute')
        a.attribute_name = label
        return a.outputs[out]
    def vector(op, a, b):
        n = new('ShaderNodeVectorMath')
        n.operation = op
        for s,v in zip(n.inputs,(a,b)):
            if isinstance(v,tuple):
                s.default_value = v
            elif v is not None:
                link(v,s)
        return n
    weights = vector('DOT_PRODUCT', attribute('Sunlight'), (0,0,0))
    beam = vector('SCALE', None, None)
    link(weights.outputs['Value'], beam.inputs['Scale'])
    lit = vector('ADD', beam.outputs[0], (0,0,0))
    skylight = vector('SCALE', None, None)
    link(attribute('Openness','Fac'), skylight.inputs['Scale'])
    link(skylight.outputs[0], lit.inputs[1])
    noise = new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = grain[0]
    noise.inputs['Detail'].default_value = 4.
    noise.inputs['Roughness'].default_value = .62
    link(new('ShaderNodeNewGeometry').outputs['Position'], noise.inputs['Vector'])
    fine = new('ShaderNodeMapRange')
    fine.inputs['From Min'].default_value, fine.inputs['From Max'].default_value = .3, .7
    fine.inputs['To Min'].default_value, fine.inputs['To Max'].default_value = 1-grain[1], 1+grain[1]
    link(noise.outputs['Fac'], fine.inputs['Value'])
    rock = vector('SCALE', attribute('Tint'), None)
    link(fine.outputs[0], rock.inputs['Scale'])
    body = vector('MULTIPLY', rock.outputs[0], lit.outputs[0])
    emission, mist, blend = (new('ShaderNode'+k) for k in ('Emission','Emission','MixShader'))
    link(body.outputs[0], emission.inputs[0])
    for frame, phase in moments:
        _, tint, power, dome, fill, _ = lighting[phase]
        use = dict(evening=(1.,0.,0.), dusk=(1.,0.,0.), dawn=(0.,1.,0.), night=(0.,1.,0.),
                   day=(0.,0.,1.))[phase]
        key(weights.inputs[1], 'default_value', use, frame)
        key(beam.inputs[0], 'default_value', color(tint,power/pi)[:3], frame)
        key(skylight.inputs[0], 'default_value', color(dome,fill)[:3], frame)
        key(mist.inputs[0], 'default_value', _air(phase,sky), frame)
    blend.inputs[0].default_value = haze
    link(attribute('Mist','Fac'), blend.inputs[0])
    link(emission.outputs[0], blend.inputs[1])
    link(mist.outputs[0], blend.inputs[2])
    link(blend.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return mat


def _shadow(height, step_u, step_w, sun, count=26):
    """How far each point clears its neighbours towards the sun, 0 to 1."""
    nu, nw = height.shape
    x, w, z = sun
    flat = max(.05,hypot(x,w))
    stride = max(step_u,step_w)*1.6
    i, j = np.meshgrid(np.arange(nu),np.arange(nw),indexing='ij')
    clear = np.ones_like(height)
    for k in range(1,count):
        run = stride*k**1.35
        a = np.clip(np.rint(i+x/flat*run/step_u).astype(int),0,nu-1)
        b = np.clip(np.rint(j+w/flat*run/step_w).astype(int),0,nw-1)
        rise = height[a,b]-height-run*z/flat
        clear = np.minimum(clear, 1-np.clip(rise/(.05+.12*run),0,1))
    return clear


def _blur(a, radius):
    for axis in (0,1):
        n = min(radius,a.shape[axis]//2-1)
        if n < 1:
            continue
        pad = np.pad(a,[(n+1,n) if k==axis else (0,0) for k in (0,1)],mode='edge')
        total = np.cumsum(pad,axis=axis)
        a = (np.take(total,range(2*n+1,total.shape[axis]),axis=axis)
             -np.take(total,range(0,total.shape[axis]-2*n-1),axis=axis))/(2*n+1)
    return a


SKIRT = 2.6     # frame metres that a hill continues below its foot


def mountains(name, profile, d, foot, *, haze=.6, sky=.12, rugged=1., spread=None, snow=None,
              rock=('8f8a94','6d6a7a'), cover=('56685a','6d7a5b'), treeline=.45, canopy=0.,
              mist=.18, soft=False, seed=1, detail=1., lights=0, extent=31., skirt=SKIRT):
    """A mountain range in the painted sky layer. Returns a Range for things on top.

    profile   (u, h) points of the real silhouette. h is in frame metres above the foot.
              The landmark is some 8-14 m tall on that scale, so 1-4 m is a large mountain.
    d, foot   depth of the crest behind the origin, and the foot line in the frame (top).
    haze      0 clear to 1 invisible. .45 near, .6 middle, .75 the farthest plane.
    sky       share of the low sky in the haze colour. Raise it a little per plane.
    rugged    1 alpine, .6 uplands, .25 rounded hills. Controls spurs, gullies and edges.
    snow      height of the snow line in the same metres as h, or None.
    treeline  share of the tallest summit that is covered by woods and meadows.
    mist      extra haze at the foot, which lifts one plane off the next.
    canopy    height of the tree tops along the crest, for near wooded hills.
    lights    windows and lamps scattered on the lower slopes at night. A number, or (number, left, right)
              to keep the villages between two u values, for a range that partly stands in water or mist.
    skirt     frame metres that the range goes on below its foot, for the last tab. Something must stand in front.
              0 for a range that rises from open water, or a function of u where only a part of it does.
    """
    lens, rng = Lens(), Random(seed)
    pts = sorted(profile)
    tall = max(h for _,h in pts)
    spread = spread or max(2.2,2.3*tall)
    nu, nw = round(2*extent/(.084/detail)), max(18,round(40*detail*min(1.6,max(.5,spread/6))))
    us = np.linspace(-extent,extent,nu+1)
    ws = spread*np.linspace(0,1,nw+1)**1.12
    px, ph = np.array([p[0] for p in pts],float), np.array([p[1] for p in pts],float)

    def crest(x):
        h = np.interp(x,px,ph)
        if soft:
            # Rounded summits: average the polyline over the width of a shoulder.
            h = sum(np.interp(x+o,px,ph) for o in np.linspace(-1.1,1.1,9))/9
        return h
    line = crest(us)
    line = line+rugged*tall*(.05*_fractal(us*.9,us*0+3.1,seed,4)+.03*_fractal(us*4.1,us*0+9.4,seed+5,4,.6))
    U, W = np.meshgrid(us,ws,indexing='ij')
    drift = .16*spread*_noise(U*.21,W*.3+4.,seed+2)*np.minimum(1.,W/spread*3)
    base = np.interp(U+drift,us,line)
    fall = W/spread
    shape = base*(1-fall)**(1.15 if rugged>.5 else .8)
    if rugged > .3:
        # A spur leads down from every summit. The gorge follows where two of them meet.
        for (a,b,c) in zip([pts[0]]+pts,pts,pts[1:]+[pts[-1]]):
            if b[1] < a[1] or b[1] < c[1]:
                continue
            lean = rng.uniform(-.55,.55)
            reach = rng.uniform(.8,1.12)
            across = np.abs(U-b[0]-lean*W-.12*spread*_noise(W*.5,W*0+b[0],seed+7)*fall)
            spur = b[1]*(1-fall/reach*.97)-(.9+.5*rugged)*tall/spread*1.5*across
            shape = np.maximum(shape,np.minimum(spur,base+.02*tall))
    shape = shape+rugged*.1*tall*_fractal(U*.7,W*.7,seed+11,4)*np.sin(pi*np.minimum(1.,fall*1.15))**.7
    step_u, step_w = us[1]-us[0], spread/nw
    carve, carve_u, carve_w = (np.zeros_like(shape) for _ in range(3))
    depth = .24*rugged+.06
    gu, gw = np.gradient(shape,us,ws)
    for k, tile in enumerate((.62,1.27,2.6,5.3)):
        if tile*step_u > .45:
            break
        h, a, b = _gullies(U*tile+3.7*k,W*tile,-1.35*gu-carve_u,-1.35*gw-carve_w,seed+17*k)
        carve = carve+depth*(h-.55)/tile*.6
        carve_u, carve_w = carve_u+a*depth*1.2, carve_w+b*depth*1.2
        depth *= .72
    ease = np.clip(fall*7,.12,1)*np.clip((1-fall)*3.2,0,1)
    relief = shape+carve*ease
    woods = _fractal(U*1.1,W*1.6,seed+23,4)
    share = np.clip((treeline*tall-relief)/(.16*tall)+.9*woods,0,1)
    if canopy:
        relief = relief+canopy*share*(.55+.75*_noise(U*7.3,W*8.1,seed+31)+.5*_noise(U*15.1,W*17.,seed+33))
    # Shade by hand. The scene's lamps and its long shadows stay out of the mountains.
    gu, gw = np.gradient(relief,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    sun = []
    suns = _suns()
    for phase in ('evening','dawn','day'):
        x, w, z = suns[phase]
        face = (-gu*x-gw*w+z)/norm
        sun.append(np.clip(face,0,1)*_shadow(relief,step_u,step_w,suns[phase]))
    hollow = _blur(relief,max(2,round(.32/step_u)))-relief
    openness = np.clip(1-hollow/(.05*tall+.05)*.55,.45,1.35)*(.72+.28/norm)
    rocky = np.clip(.5+.8*_fractal(U*1.7+.6*relief,W*1.3+2.6*relief,seed+41,4),0,1)[...,None]
    stone = np.array(color(rock[0])[:3])*rocky+np.array(color(rock[1])[:3])*(1-rocky)
    mix_green = np.clip(.5+1.3*_noise(U*.55,W*.9,seed+43),0,1)[...,None]
    green = np.array(color(cover[0])[:3])*(1-mix_green)+np.array(color(cover[1])[:3])*mix_green
    tint = stone*(1-share[...,None])+green*share[...,None]
    if snow is not None:
        lie = relief-snow+.22*tall*_fractal(U*1.3,W*1.3,seed+47,4)-.32*np.maximum(0,norm-1.25)*tall/3
        white = np.clip(lie/(.05*tall),0,1)[...,None]
        tint = tint*(1-white)+np.array(color('f4f3f6')[:3])*white
    climb = min(.5,.1*tall)
    points = np.empty((nu+1,nw+1,3))
    base_v = (.5-foot)*lens.rise
    for j in range(nw+1):
        depth_j = d-ws[j]/lens.scale(d)*.9
        v = base_v+climb*(1-ws[j]/spread)+relief[:,j]*(1-climb/tall if tall>climb else 1)
        v[...] = v-(.35+.25*tall)*np.maximum(0,ws[j]/spread-.93)/.07
        a = depth_j-lens.d
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j,0] = lens.x+us*(a*lens.c-b*lens.s)/focus
        points[:,j,1] = depth_j
        points[:,j,2] = lens.z+b
    air_share = np.clip(haze+mist*(1-np.clip(relief/(.55*tall),0,1))**1.5*(1-haze)*1.6,0,.97)
    # The last tab lifts the camera and looks a little behind the nearest things, onto a part of the
    # painted sky that they hide in the picture. Carry the foot on down there, out of sight.
    apron = points[:,-1:].copy()
    apron[:,0,2] -= (np.array([skirt(u) for u in us]) if callable(skirt) else skirt)/lens.scale(d)
    points = np.concatenate((points,apron),1)
    found = Range(lens,us,line,nw,points)
    tint, openness, air_share = (np.concatenate((v,v[:,-1:]),1) for v in (tint,openness,air_share))
    sun = [np.concatenate((v,v[:,-1:]),1) for v in sun]
    world = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    faces = np.stack((k,k+1,k+n+1,k+n),1)
    tone = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in tint.reshape(-1,3).mean(0))
    ob = mesh('Valley • '+name,world.reshape(-1,3).tolist(),faces.tolist(),
              _painted(name,haze,sky,(9.,.17),tone),True)
    def attribute(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    rgba = np.ones((nu+1,n,4))
    rgba[...,:3] = np.stack(sun,-1)
    attribute('Sunlight','FLOAT_COLOR','color',rgba)
    rgba = rgba.copy()
    rgba[...,:3] = tint
    attribute('Tint','FLOAT_COLOR','color',rgba)
    attribute('Openness','FLOAT','value',openness)
    attribute('Mist','FLOAT','value',air_share)
    ob.visible_shadow = ob.visible_diffuse = False
    if lights:
        _hamlets(name,found,rng,haze,*(lights if isinstance(lights,tuple) else (lights,)))
    return found


def hills(name, profile, d, foot, *, haze=.45, woods=('3f5a48','6f8052'), canopy=.07, **options):
    """Rounded, wooded hills. Takes the options of mountains(), which it calls."""
    options = dict(dict(rugged=.24, treeline=1.6, soft=True, mist=.14, sky=.05), **options)
    return mountains(name,profile,d,foot,haze=haze,cover=woods,canopy=canopy,**options)


def _hamlets(name, found, rng, haze, count, left=-30., right=30.):
    """Pale walls and evening windows in small groups along the lower slopes."""
    b = city_parts()
    wall, roof, light = _pale('b9a996'), _pale('8c6253'), _lantern()
    k = found.lens.scale(found.points[0,0,1])
    groups = [(rng.uniform(left,right),rng.uniform(.45,.93)) for _ in range(max(1,count//9))]
    for _ in range(count):
        u, t = rng.choice(groups)
        x, d, z = found.slope(u+rng.gauss(0,.8),min(.96,t+rng.gauss(0,.05)))
        w, h = rng.uniform(.09,.17)/k, rng.uniform(.07,.12)/k
        b.block(x,d-.02,z+.2*h,w,w*.7,h*1.6,wall)
        b.block(x,d-.02,z+1.05*h,w*1.1,w*.8,h*.32,roof)
        if rng.random() < .55:
            b.add([(x+a*w,d-w*.36-.03,z+e*h) for a,e in ((-.2,.35),(.2,.35),(.2,.75),(-.2,.75))],
                  [(0,1,2,3)],light)
    veil(b,haze*.86)
    ob = b.draw('Valley • '+name+' • villages',0,0,0)
    ob.visible_shadow = False


def plume(name, x, d, z, h, *, mouth=None, lean=.6, wide=.17, haze=.2, seed=1, paint=True):
    """Steam from a cooling tower or a stack: a soft cloud.

    (x, d, z) is the mouth and `mouth` its radius. The steam climbs h metres, drifts to the right
    by lean x h (negative: left) and opens to about 2 x wide x h. chimney() and cooling_tower()
    take steam=h instead. paint=True joins it to the painted sky, for a stack that was put there with
    paint=True. Otherwise the model keeps it at the distance of its stack.
    """
    mouth = mouth or .04*h
    T, W = np.meshgrid(np.linspace(0,1,121),np.linspace(-1,1,37),indexing='ij')
    sway = .07*h*_noise(T*2.2,T*0+seed*.7,seed)*T
    middle, half = lean*h*T**1.5+sway, mouth*(1-.4*T)+wide*h*T**.8
    run, climb = np.gradient(middle[:,0]), h/120
    size = np.hypot(run,climb)
    across, up = (climb/size)[:,None], (-run/size)[:,None]
    X, Z = middle+W*half*across, h*T+W*half*up
    def billow(a, b):
        return _fractal((a+.3*X)/half.max()*1.9,b/half.max()*1.9-seed,seed,5,.56)
    puffs, step = billow(X,Z), .06*half.max()
    a, c = (billow(X+step,Z)-puffs)*2.2, (billow(X,Z+step)-puffs)*2.2
    out = np.sqrt(np.maximum(0,1-W*W))+.25
    normal = np.stack((W*across-a,out,W*up-c),-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    body = (1-np.abs(W)**1.7)*(1.5-1.1*T)+(.25+.55*T)*puffs-.28
    share = np.clip(body/.55,0,1)
    # Steam only shows a little way above the mouth.
    share = share*share*(3-2*share)*np.clip(T/.09,0,1)*(1-T**3)*.93
    suns = _suns()
    # Steam lets a good part of the light through from behind.
    sun = [np.clip(.5+.62*(normal@np.array(suns[p])),.08,1)**1.4 for p in ('evening','dawn','day')]
    mat = _painted(name+' • steam',haze,.3,(4.,.04),'f0eef0')
    nt = mat.node_tree
    # The lights of the city below keep it from turning into a dark scratch on the evening sky.
    glow = next(n for n in nt.nodes if n.type=='EMISSION' and n.inputs[0].is_linked)
    for frame, phase in moments:
        key(glow.inputs[1],'default_value',dict(night=2.6,dusk=1.5,dawn=1.25).get(phase,1.),frame)
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, cover = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    cover.attribute_name = 'Cover'
    nt.links.new(cover.outputs['Fac'],shown.inputs[0])
    nt.links.new(clear.outputs[0],shown.inputs[1])
    nt.links.new(end.links[0].from_socket,shown.inputs[2])
    nt.links.new(shown.outputs[0],end)
    X, D, Z = X+x, np.full_like(X,d), Z+z
    world = np.stack((C*X+S*D,-S*X+C*D,Z),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(120),np.arange(36),indexing='ij')
    k = (i*37+j).ravel()
    ob = mesh(('Valley • ' if paint else '')+name+' • steam',world.tolist(),np.stack((k,k+1,k+38,k+37),1).tolist(),mat,True)
    ones = np.ones(X.shape)
    for label,kind,slot,data in (
            ('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)),
            ('Tint','FLOAT_COLOR','color',np.stack((.86*ones,.86*ones,.88*ones,ones),-1)),
            ('Openness','FLOAT','value',.8+.35*normal[...,2]),
            ('Mist','FLOAT','value',haze*ones),('Cover','FLOAT','value',share)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


def northern_lights(curtains=((-29.,29.,.322,.215,1.), (-31.,13.,.268,.17,.5)), *, seed=1, d=262., glow=1.15,
                    green='46f59a', crown='8f74ff', hours=None):
    """Green curtains across the whole sky that shine at night and faintly at dusk. Call it once.

    A curtain is (u0, u1, foot, height, share): it runs from u0 to u1 in the frame (the phone shows ±10.5), its lower edge
    hangs at `foot` from the top of the full frame, its rays reach `height` of the frame further up. The time card
    ends at .305 and the hills begin at about .33, so a foot between .31 and .33 shows its bright edge on the phone.
    Everything painted nearer than d stands before it. It belongs to the painted sky and lights nothing: give the snow and the
    water their green shimmer with a faint lamp of your own if the picture needs it.
    """
    lens, rng = Lens(), Random(seed)
    s = np.linspace(0,1,431)

    def wave(count):
        """Smooth random numbers between 0 and 1 with `count` turning points along the curtain."""
        knots = np.array([rng.random() for _ in range(count+2)])
        i = np.floor(s*count).astype(int)
        f = s*count-i
        return knots[i]+(knots[i+1]-knots[i])*f*f*(3-2*f)
    # Share of the full light from the foot to the top of the rays.
    rows = ((-.05,0.),(-.022,.2),(0.,.62),(.045,1.),(.11,.84),(.21,.55),(.36,.29),(.56,.12),(.78,.035),(1.,0.))
    low, high = (np.array(color(tone)[:3]) for tone in (green,crown))
    points, shades, faces = [], [], []
    for n, (u0, u1, foot, height, share) in enumerate(curtains):
        far = d+4*n      # two curtains in one plane would hide each other at random
        a = [rng.uniform(0,2*pi) for _ in range(5)]
        # Folds shine brightest where one looks along them. None runs back: the packer keeps the sky at 17 px/m,
        # and a hard edge in it would cost the hills below their sharpness.
        k = (u1-u0)/58
        u = u0+(u1-u0)*s+k*(1.4*np.sin(2*pi*2.3*s+a[0])+.48*np.sin(2*pi*5.1*s+a[1])+.12*np.sin(2*pi*9.7*s+a[2]))
        dense = np.minimum(2.1,(u1-u0)*.78/(np.gradient(u,s)+(u1-u0)*.16))
        dense = np.convolve(np.pad(dense,5,mode='edge'),np.ones(11)/11,'valid')
        edge = foot-.017*np.sin(2*pi*.8*s+a[3])-.007*np.sin(2*pi*2.6*s+a[4])
        tall = height*(.62+.6*wave(9))
        rays = (.4+.95*wave(int(60*k)+4))*(.55+.7*wave(7))*dense*share
        rays *= np.minimum(1,np.minimum(s,1-s)/.16)**1.5
        first = len(points)
        for t, light in rows:
            tone = low+(high-low)*min(1.,max(0.,(t-.2)/.5))
            for i in range(len(s)):
                x, z = lens.at(float(u[i]),float(edge[i]-tall[i]*t),far)
                points.append(xyz(x,far,z))
                shades.append((*(tone*light*rays[i]),1.))
        wide = len(s)
        faces += [(first+r*wide+i,first+r*wide+i+1,first+(r+1)*wide+i+1,first+(r+1)*wide+i)
                  for r in range(len(rows)-1) for i in range(wide-1)]
    mat = surface('Northern lights',green,1.)
    g = _Graph(mat)
    tint = g.node('Attribute')
    tint.attribute_name = 'Glow'
    hours = hours or dict(night=1.,dusk=.3)
    shine = g.node('Emission',tint.outputs['Color'],g.daily({p: glow*hours.get(p,0.) for p in lighting}))
    g.set(g.nt.nodes['Material Output'].inputs['Surface'],
          g.node('AddShader',g.node('BsdfTransparent').outputs[0],shine.outputs[0]).outputs[0])
    ob = mesh('Sky • northern lights',points,faces,mat,True)
    ob.data.attributes.new('Glow','FLOAT_COLOR','POINT').data.foreach_set('color',np.array(shades,np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


_misc = {}


def _pale(tone='e6ddd0'):
    if tone not in _misc:
        _misc[tone] = surface('Distance • '+tone,tone,.8)
    return _misc[tone]


def _lantern(tone='ffbe6a', glow=3.4):
    if (tone,glow) not in _misc:
        _misc[tone,glow] = surface('Distance • lamp '+tone,tone,.5,glow=glow)
    return _misc[tone,glow]


# --- Materials seen through the air ------------------------------------------------------

_kept = {}
_night = dict(night=1., dusk=.78, evening=.09, dawn=.3, day=0.)


class _Graph:
    """Terse wiring for shader nodes. Sockets link, anything else becomes a default."""
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.bs = self.nt.nodes['Principled BSDF']

    def set(self, socket, value):
        if isinstance(value,bpy.types.NodeSocket):
            self.nt.links.new(value,socket)
        elif value is not None:
            socket.default_value = value

    def node(self, kind, *values, **options):
        n = self.nt.nodes.new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for socket,v in zip(n.inputs,values):
            self.set(socket,v)
        return n

    def math(self, op, *values, clamp=False):
        return self.node('Math',*values,operation=op,use_clamp=clamp).outputs[0]

    def blend(self, t, a, b, kind='MIX'):
        return self.node('MixRGB',t,a,b,blend_type=kind).outputs[0]

    def noise(self, scale, detail=3., stretch=(1,1,1)):
        at = self.node('NewGeometry').outputs['Position']
        at = self.node('VectorMath',at,stretch,operation='MULTIPLY').outputs[0]
        return self.node('TexNoise',at,None,scale,detail,.58).outputs[0]

    def daily(self, values):
        """A number that follows the time of day. values maps each phase."""
        n = self.node('Value')
        for frame, phase in moments:
            key(n.outputs[0],'default_value',values[phase],frame)
        return n.outputs[0]


def _fade(mat, haze, sky=0., share=1.):
    """Mix air into a finished material. haze is a share or (d0, share, d1, share)."""
    g = _Graph(mat)
    out = g.nt.nodes['Material Output'].inputs['Surface']
    scatter = g.node('Emission')
    for frame, phase in moments:
        key(scatter.inputs[0],'default_value',_air(phase,sky),frame)
    if isinstance(haze,tuple):
        a, p, b, q = haze
        d = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(S,C,0.),
                   operation='DOT_PRODUCT').outputs['Value']
        t = g.math('POWER',g.node('MapRange',d,a,b,0.,1.).outputs[0],.75)
        haze = g.math('MULTIPLY_ADD',t,(q-p)*share,p*share)
    else:
        haze *= share
    blend = g.node('MixShader',haze)
    g.nt.links.new(out.links[0].from_socket,blend.inputs[1])
    g.nt.links.new(scatter.outputs[0],blend.inputs[2])
    g.nt.links.new(blend.outputs[0],out)
    mat.cycles.emission_sampling = 'NONE'
    return mat


def _low_sky(phase):
    """What a sheet of water mirrors at a shallow angle."""
    if phase == 'night':
        return color('3d5490',.34)
    return mix(color(palettes[phase][3]),color(palettes[phase][1]),.45)


def _shade(tone, k):
    return ''.join('%02x'%min(255,round(int(tone[i:i+2],16)*k)) for i in (0,2,4))


def _matter(tone, haze=None, sky=.1, *, shade=.72, grain=1.7, bump=.02, rough=.86, pools=0.):
    """Roofs, lawns, paving and leaves. pools adds the warm light of street lamps at night."""
    label = tone,haze,sky,shade,grain,bump,pools
    if label not in _kept:
        mat = _kept[label] = surface(f'Distance • {tone} {len(_kept)}',tone,rough,0,
                                     (_shade(tone,shade),(grain,)*3,bump))
        if pools:
            g = _Graph(mat)
            at = g.node('NewGeometry').outputs['Position']
            spot = g.node('TexVoronoi',at,None,.34).outputs['Distance']
            glow = g.math('POWER',g.math('SUBTRACT',1.,g.math('MULTIPLY',spot,1.35),clamp=True),2.2)
            g.bs.inputs['Emission Color'].default_value = color('ff9d4a')
            power = g.daily({p: pools*lighting[p][-1]*(p!='day') for p in lighting})
            g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',glow,power))
        if haze is not None:
            _fade(mat,haze,sky)
    return _kept[label]


def facade(tone, pitch, storey, *, pane=(.5,.6), frame='f3ebdd', glass=('26323e','8fa4b4'),
           lit=.28, glow=1.25, haze=None, sky=.1):
    """Wall with windows drawn by the shader, for a building made of plain boxes.

    The windows sit on a lattice of pitch x storey metres measured from the world origin.
    House, tower and slab snap to it. pane is the share of a cell that is glass: (.5,.6) for
    punched windows, (1.,.5) for ribbons, (.9,.84) for a curtain wall.
    """
    label = 'f',tone,round(pitch,4),round(storey,4),pane,frame,glass,lit,glow,haze,sky
    if label in _kept:
        return _kept[label]
    mat = _kept[label] = surface(f'Distance • windows {len(_kept)}',tone,.82)
    mat['windows'] = 1
    g = _Graph(mat)
    geo = g.node('NewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    across = g.node('SeparateXYZ',g.node('VectorMath',N,P,operation='CROSS_PRODUCT').outputs[0])
    along = g.math('DIVIDE',across.outputs[2],pitch)
    up = g.math('DIVIDE',g.node('SeparateXYZ',P).outputs[2],storey)
    plane = g.node('VectorMath',N,P,operation='DOT_PRODUCT').outputs['Value']
    cell = g.node('CombineXYZ',g.math('FLOOR',along),g.math('FLOOR',up),
                  g.math('ROUND',g.math('DIVIDE',plane,pitch))).outputs[0]
    u, v = (g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',a),.5)) for a in (along,up))
    def inside(grow):
        return g.math('MULTIPLY',*(g.math('MULTIPLY',g.math('SUBTRACT',size/2+grow,a),soft,clamp=True)
                                   for a,size,soft in ((u,pane[0],22.),(v,pane[1],28.))))
    chance = g.node('TexWhiteNoise',cell,noise_dimensions='3D')
    r = g.node('SeparateColor',chance.outputs['Color'])
    pane_mask = inside(0.)
    wear = g.node('MapRange',g.noise(.9),.3,.7,.86,1.07).outputs[0]
    wall = g.node('VectorMath',color(tone)[:3],None,operation='SCALE')
    g.set(wall.inputs['Scale'],wear)
    wall = g.blend(g.math('MULTIPLY',inside(.075),.7),wall.outputs[0],color(frame))
    panes = g.blend(g.math('POWER',r.outputs[0],1.7),color(glass[0]),color(glass[1]))
    g.bs.inputs['Base Color'].default_value = mix(color(tone),color(glass[0]),.6*pane[0]*pane[1])
    g.set(g.bs.inputs['Base Color'],g.blend(pane_mask,wall,panes))
    g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',pane_mask,-.6,.82))
    g.set(g.bs.inputs['Emission Color'],g.blend(r.outputs[2],color('ff7f2a'),color('ffc774')))
    lamps = g.math('MULTIPLY',g.math('LESS_THAN',chance.outputs['Value'],lit),
                   g.daily({p: glow*lighting[p][-1] for p in lighting}))
    lamps = g.math('MULTIPLY',lamps,g.node('MapRange',r.outputs[1],0.,1.,.45,1.25).outputs[0])
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',pane_mask,lamps))
    if haze is not None:
        _fade(mat,haze,sky)
    return mat


def _spark(tone='ffb765', glow=5., haze=None, sky=.1):
    """Lamp heads and beacons. Dark metal by day, a point of light at night."""
    label = 's',tone,glow,haze,sky
    if label not in _kept:
        mat = _kept[label] = surface(f'Distance • lamps {len(_kept)}','4c4d52',.6)
        g = _Graph(mat)
        g.bs.inputs['Emission Color'].default_value = color(tone)
        use = dict(night=1.12,dusk=1.05,evening=.3,dawn=.5,day=0.)
        for frame, phase in moments:
            key(g.bs.inputs['Emission Strength'],'default_value',glow*use[phase],frame)
        if haze is not None:
            _fade(mat,haze,sky,.5)
    return _kept[label]


def _veiled(mat, haze, flood=0., sky=0., height=6.):
    """A copy of a material seen through this much air. flood lights masonry at night."""
    haze = round(haze*25)/25
    height = round(height) or 1
    source = city_material(mat)
    where = source.name, haze, flood, sky, height if flood else 0
    if where in _kept:
        return _kept[where]
    copy = source.copy()
    copy.name = 'Distance • '+source.name.removeprefix('Town • ').removeprefix('Distance • ')
    nt = copy.node_tree
    bs = nt.nodes['Principled BSDF']
    windows = 'windows' in source
    glowing = not windows and (bs.inputs['Emission Strength'].default_value > 0 or
                               bs.inputs['Emission Color'].is_linked or 'lamps' in source.name)
    if flood and not (glowing or windows) and bs.inputs['Metallic'].default_value < .5:
        # Lamps stand at the foot of the walls: brightest low down, and roofs stay dark.
        g = _Graph(copy)
        base = bs.inputs['Base Color']
        base = base.links[0].from_socket if base.is_linked else tuple(base.default_value)
        warm = g.blend(1.,g.blend(.4,base,color('b9a58c')),color('ffb469'),'MULTIPLY')
        nt.links.new(warm,bs.inputs['Emission Color'])
        up = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
        reach = g.node('MapRange',up,0.,.95*height,1.35,.3).outputs[0]
        level = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
        face = g.math('SUBTRACT',1.,g.math('MULTIPLY',level,1.6),clamp=True)
        power = g.daily({p: flood*v*1.5 for p,v in _night.items()})
        g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',g.math('MULTIPLY',reach,face),power))
    # Lamps and lit windows carry farther through the haze than walls do.
    _kept[where] = _fade(copy,haze,sky,.5 if glowing else 1.)
    return copy


def veil(parts, haze, flood=0., sky=0.):
    """Fade every material of a city_parts batch. Returns the batch."""
    slots, move = {}, {}
    height = max((v[2] for v in parts.vs),default=1.) if flood else 1.
    for m,i in parts.slots.items():
        move[i] = slots.setdefault(_veiled(m,haze,flood,sky,height),len(slots))
    parts.slots, parts.ids = slots, [move[i] for i in parts.ids]
    return parts


def put(parts, name, x, d, z, turn=0., *, haze=0., flood=0., paint=False, sky=0., scale=1.):
    """Stand a monument from this module (or any city_parts batch) at a point.

    The base is at z. haze fades it, flood adds warm floodlights at night. Use paint=True for
    anything on a mountain or a far shore, it then joins the painted sky.
    """
    plumes = [tuple(scale*q for q in v) for v in getattr(parts,'plumes',())]
    if scale != 1:
        parts.vs = [tuple(scale*q for q in v) for v in parts.vs]
    if (grid := getattr(parts,'lattice',None)):
        # Slide a tower by less than a window so that its bays are complete.
        pitch, storey, nx, ny = grid
        c, s = cos(turn), sin(turn)
        u, v = ((round(p/pitch-n/2)+n/2)*pitch-p for p,n in ((x*c+d*s,nx),(d*c-x*s,ny)))
        x, d, z = x+u*c-v*s, d+u*s+v*c, floor(z/storey)*storey
    ob = veil(parts,haze,flood,sky).draw(('Valley • ' if paint else '')+name,x,d,z,turn)
    if paint:
        ob.visible_shadow = False
    for top, r, h in plumes:
        plume(name,x,d,z+top,h,mouth=r,haze=min(.5,.7*haze+.08),paint=paint)
    return ob


# --- Ground and the far city -------------------------------------------------------------

WALLS = ('f0dcb8','e2b98a','d9a07c','efe6d6','c98a6c','cdb79a','b7b3a4')
ROOFS = ('a65a41','8c4c3a','b87355','74504a','8f6a58')
TREES = ('4d6638','6b8245','3c5736','7f8f4d')
CROPS = ('8a9a54','c9b46a','a9a85a','6f8a4c','d6c48a','9a7f5c')


def _apart(points, x, d):
    """Distance from a polyline, and the nearest point on it."""
    best = (1e9,x,d)
    for (a,b),(p,q) in zip(points,points[1:]):
        u, v = p-a, q-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        best = min(best,(hypot(x-a-t*u,d-b-t*v),a+t*u,b+t*v))
    return best


def _walk(points, step):
    """Points at a regular step along a polyline that is first rounded at its corners."""
    for _ in range(2):
        cut = [points[0]]
        for (a,b),(p,q) in zip(points,points[1:]):
            cut.extend([(a+.25*(p-a),b+.25*(q-b)),(a+.75*(p-a),b+.75*(q-b))])
        points = cut+[points[-1]]
    out = []
    for (a,b),(p,q) in zip(points,points[1:]):
        n = max(1,round(hypot(p-a,q-b)/step))
        out.extend((a+(p-a)*i/n,b+(q-b)*i/n) for i in range(n))
    out.append(points[-1])
    way = []
    for i,(x,d) in enumerate(out):
        (a,b),(p,q) = out[max(0,i-1)], out[min(len(out)-1,i+1)]
        n = hypot(p-a,q-b) or 1.
        way.append((x,d,(p-a)/n,(q-b)/n))
    return way


class Site:
    """Ground that recedes into the frame. City, plain() and water() build on it."""
    def __init__(self, name, seed, near, far, level, top, *, shrink=1., haze=(.04,.46), sky=.1,
                 paint=None):
        self.name, self.near, self.far, self.level, self.top = name, near, far, level, top
        self.lens, self.rng, self.plots = Lens(), Random(seed), Plots()
        self.base = self.lens.recede(near,level,far,top)
        self.rate, self.length = max(1e-6,-log(shrink)), far-near
        self.haze, self.sky = (near,haze[0],far,haze[1]), sky
        self.paint = far+1. if paint is None else paint
        self.bumps, self.roads, self.rivers, self.isles, self.count = [], [], [], [], 0

    def hill(self, x, d, radius, height, depth=None):
        """Raise the ground in a round shape. Call it before anything stands there."""
        self.bumps.append((x,d,radius,depth or radius,height))
        return self

    def ground(self, x, d):
        return self.base(d)+sum(h*exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in self.bumps)

    def size(self, d):
        """How much smaller things are drawn at this depth than at `near`."""
        return exp(-self.rate*min(1.,max(0.,(d-self.near)/self.length)))

    def air(self, d):
        a, p, b, q = self.haze
        return p+(q-p)*min(1.,max(0.,(d-a)/(b-a)))**.75

    def spot(self, u, top):
        """The nearest ground (x, d) that appears at u and top in the frame."""
        d = self.near
        while d < self.far:
            x = self.lens.x+u/self.lens.scale(d,self.base(d))
            if self.lens.see(x,d,self.ground(x,d))[1] <= top:
                break
            d += .2
        return x, d

    def reserve(self, x, d, w, l, turn=0.):
        """Keep a plot of w x l metres free of houses."""
        self.plots.reserve(x,d,w,l,turn,fixed=True)
        return self

    def put(self, parts, x, d, turn=0., *, name=None, haze=None, flood=0., sink=0., clear=.35,
            scale=1.):
        """Stand a monument on the ground and keep its footprint free. sink buries its base."""
        parts.vs = [tuple(scale*q for q in v) for v in parts.vs]
        parts.plumes = [tuple(scale*q for q in v) for v in getattr(parts,'plumes',())]
        a, b, p, q = (f(v[i] for v in parts.vs) for f,i in ((min,0),(min,1),(max,0),(max,1)))
        c, s = cos(turn), sin(turn)
        def at(u, v):
            return x+u*c-v*s, d+u*s+v*c
        self.reserve(*at((a+p)/2,(b+q)/2),p-a+2*clear,q-b+2*clear,turn)
        z = min(self.ground(*at(u,v)) for u in (a,p) for v in (b,q))-sink
        self.count += 1
        return put(parts,name or f'{self.name} • {self.count:02d}',x,d,z,turn,
                   haze=self.air(d) if haze is None else haze,flood=flood,
                   paint=d>self.paint,sky=self.sky)


class _Class:
    """The materials for one step of the forced perspective."""
    def __init__(self, city, look, k):
        f = .8**k
        self.k, self.pitch, self.storey = k, city.pitch*f, city.storey*f
        self.walls = [facade(t,self.pitch,self.storey,pane=look['pane'],frame=look['frame'],
                             lit=look['lit'],haze=city.haze,sky=city.sky) for t in look['walls']]
        self.plain = [_matter(t,city.haze,city.sky,shade=.86,grain=1.1) for t in look['walls']]
        self.roofs = [_matter(t,city.haze,city.sky) for t in look['roofs']]


class City(Site):
    """Blocks, streets, yards and trees that fill the frame and shrink with distance.

    near, far  the ground is level up to `near`, then recedes until it meets `top` in the frame
               at `far`. The first row stands at `near`, or nearer if you give a start.
    level      height of the ground at `near`. It should meet the ground of the scene.
    turn       bearing of the streets. Avoid 0, or every street points at the viewer.
    shrink     size of a house at `far` compared with one at `near`.
    cell       a block at `near`, including half of the streets around it.
    storey     height of a floor at `near`, pitch the width of a window bay.
    haze       share of air at `near` and at `far`.
    paint      depth from which the city moves into the painted sky. Default: nothing does.
    """
    over_water = False   # set while the lamps of a bridge are placed

    def __init__(self, name, seed, *, near, far, top, level=0., turn=.3, shrink=.4,
                 cell=(10.5,8.6), storey=.6, pitch=.44, street=.62, warp=.15,
                 haze=(.04,.46), sky=.1, paint=None, start=None):
        super().__init__(name,seed,near,far,level,top,shrink=shrink,haze=haze,sky=sky,paint=paint)
        self.turn, self.cell, self.storey, self.pitch = turn, cell, storey, pitch
        self.street, self.warp = street, warp
        self.start, self.where = near if start is None else start, None
        self.trees, self.sparks, self.batches, self.roofs, self.leaves = [], [], {}, [], 0

    def plan(self, x, d):
        """Real position to the even plan on which the streets are laid out."""
        if d < self.near:
            return x-self.lens.x, d-self.near
        k = exp(self.rate*(d-self.near)/self.length)
        return (x-self.lens.x)*k, self.length*(k-1)/self.rate

    def place(self, u, v):
        if v < 0:
            return self.lens.x+u, self.near+v
        k = 1+self.rate*v/self.length
        return self.lens.x+u/k, self.near+self.length*log(k)/self.rate

    def avenue(self, points, width, *, trees=True, lamps=True):
        """A wide street through (x, d) points. It crosses rivers on a bridge."""
        self.roads.append((points,width,trees,lamps))
        return self

    def river(self, points, width, *, drop=.45, trees=True):
        """Open water between quays. Give points outside the frame at both ends."""
        self.rivers.append((points,width,drop,trees))
        return self

    def island(self, x, d, w, l, turn=0., *, trees=10):
        """An oval island in a river, w x l metres, with quays, trees and room for houses."""
        self.isles.append((x,d,w/2,l/2,turn,trees))
        return self

    def _ashore(self, x, d, margin=0.):
        for a,b,w,l,turn,_ in self.isles:
            u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
            if (u/max(.1,w-margin))**2+(v/max(.1,l-margin))**2 < 1:
                return True
        return False

    def batch(self, d, what='blocks'):
        """The city_parts batch that collects geometry at this depth."""
        place = d > self.paint, what, max(0,int(4*(d-self.near)/self.length)) if d <= self.paint else 0
        return self.batches.setdefault(place,city_parts())

    def free(self, x, d, w, l, turn=0.):
        if not self.plots.fits(x,d,w,l,turn):
            return False
        c, s = cos(turn)*w/2, sin(turn)*w/2
        for a,b in ((x,d),(x-c,d-s),(x+c,d+s)):
            if not self.start < b < self.far or (self.where and not self.where(a,b)):
                return False
            for points,width,*_ in self.roads:
                if _apart(points,a,b)[0] < width/2+.5*l+.12:
                    return False
            for points,width,*_ in self.rivers:
                if _apart(points,a,b)[0] < width/2+.5*l+1.3*self.size(b) and not self._ashore(a,b,.5*l):
                    return False
        return True

    def tree(self, x, d, r, z=None):
        """A round crown of radius r on the ground."""
        for points,width,*_ in self.rivers:
            if _apart(points,x,d)[0] < width/2+.3*r and not self._ashore(x,d,r):
                return
        self.trees.append((x,d,self.ground(x,d) if z is None else z,r))

    def spark(self, x, d, height=1.):
        """A small lamp. Those that would stand in a river are left out, except on a bridge."""
        if not self.over_water and any(_apart(p,x,d)[0] < w/2 for p,w,*_ in self.rivers) and not self._ashore(x,d):
            return
        self.sparks.append((x,d,self.ground(x,d)+height*self.storey*self.size(d)))

    # The kinds of block. Each takes the four corners, counterclockwise.
    def _row(self, a, b, deep, floors, m, style, skip=0., gap=0.):
        """Terraced houses along the line a-b, with the yard on the left-hand side."""
        rng, p, h = self.rng, m.pitch, m.storey
        length = hypot(b[0]-a[0],b[1]-a[1])
        if length < 2*p:
            return
        e = (b[0]-a[0])/length, (b[1]-a[1])/length
        n = -e[1], e[0]
        first = ceil((a[0]*e[0]+a[1]*e[1])/p+skip*deep)
        last = floor((b[0]*e[0]+b[1]*e[1])/p-skip*deep)
        line = ceil((a[0]*n[0]+a[1]*n[1])/p)*p
        while last-first >= 2:
            bays = rng.choice(style['bays'])
            if last-first-bays < 2:
                bays = last-first
            if rng.random() >= gap:
                self._house(e,n,first*p,line,min(bays,style['bays'][-1]+2),deep,
                            rng.choice(floors),m,style)
            first += bays+(1 if gap else 0)

    def _house(self, e, n, u, c, bays, deep, floors, m, style):
        rng, p, h = self.rng, m.pitch, m.storey
        w, q = bays*p, deep*p
        def at(s, t, z=0.):
            return e[0]*(u+s)+n[0]*(c+t), e[1]*(u+s)+n[1]*(c+t), z
        x, d, _ = at(w/2,q/2)
        if not self.free(x,d,w,q,atan2(e[1],e[0])):
            return
        corners = (0,0),(w,0),(w,q),(0,q)
        lift = min(self.ground(*at(*v)[:2]) for v in corners)
        z = floor(lift/h)*h
        eave = z+h*(floors+rng.uniform(.08,.3))
        b, i = self.batch(d), rng.randrange(len(m.walls))
        roof = rng.choice(m.roofs)
        seen = [self.lens.see(*at(*v,eave)) for v in corners]
        self.roofs.append((d,min(u for u,_ in seen),max(u for u,_ in seen),max(t for _,t in seen)))
        for (s,t),(k,o) in zip(corners,corners[1:]+corners[:1]):
            b.add([at(s,t,z-1.4*h),at(k,o,z-1.4*h),at(k,o,eave),at(s,t,eave)],[(0,1,2,3)],m.walls[i])
        kind = style['roof'] if isinstance(style['roof'],str) else rng.choice(style['roof'])
        if kind == 'flat':
            b.face([at(*v,eave) for v in corners],m.plain[i])
            b.block(*at(w*.4,q*.5,eave+.3*h)[:3],.8*p,.8*p,.6*h,m.plain[i])
            return
        top, over = eave+style['rise']*(min(w,q) if kind=='gabled' else q), .14*h
        slope = (top-eave)/(q/2 if kind!='gabled' else w/2)
        if kind == 'mansard':
            knee, r = eave+.95*h, .34*h
            ring = [(-over,-over),(w+over,-over),(w+over,q+over),(-over,q+over)]
            inner = [(r,r),(w-r,r),(w-r,q-r),(r,q-r)]
            for (s,t),(k,o) in zip(zip(ring,inner),zip(ring[1:]+ring[:1],inner[1:]+inner[:1])):
                b.face([at(*s,eave),at(*k,eave),at(*o,knee),at(*t,knee)],roof)
            b.face([at(r,r,knee),at(w-r,r,knee),at(w-r,q/2,knee+.3*h),at(r,q/2,knee+.3*h)],roof)
            b.face([at(w-r,q-r,knee),at(r,q-r,knee),at(r,q/2,knee+.3*h),at(w-r,q/2,knee+.3*h)],roof)
            top = knee+.3*h
            if m.k < 3:
                for j in range(bays):
                    for t,s in ((.02*h,1),(q-.02*h,-1)):
                        a = (j+.5)*p
                        k = .21*p*s
                        b.face([at(a-k,t,eave+.2*h),at(a+k,t,eave+.2*h),at(a+k,t,eave+.8*h),
                                at(a-k,t,eave+.8*h)],m.walls[i])
        elif kind == 'gabled':
            b.face([at(0,0,eave),at(w,0,eave),at(w/2,0,top)],m.plain[i])
            b.face([at(w,q,eave),at(0,q,eave),at(w/2,q,top)],m.plain[i])
            b.face([at(-over,q,eave-over*slope),at(-over,0,eave-over*slope),at(w/2,0,top),at(w/2,q,top)],roof)
            b.face([at(w+over,0,eave-over*slope),at(w+over,q,eave-over*slope),at(w/2,q,top),at(w/2,0,top)],roof)
        else:
            r = min(q*.42,w*.48) if kind == 'hip' else 0.  # the ridge of a narrow house must not fold over
            side = over if r else 0.
            low = eave-over*slope
            end = roof if r else m.plain[i]
            foot = low if r else eave
            b.face([at(-side,-over,low),at(w+side,-over,low),at(w-r,q/2,top),at(r,q/2,top)],roof)
            b.face([at(w+side,q+over,low),at(-side,q+over,low),at(r,q/2,top),at(w-r,q/2,top)],roof)
            o = over if r else 0.
            b.face([at(w+side,-o,foot),at(w+side,q+o,foot),at(w-r,q/2,top)],end)
            b.face([at(-side,q+o,foot),at(-side,-o,foot),at(r,q/2,top)],end)
            if m.k < 2 and rng.random() < .5:
                # A dormer with its own small gable.
                s, t = (rng.randrange(bays)+.5)*p, q*.14
                v = eave+t*slope
                k, y = .3*p, .56*h
                b.face([at(s-k,t,v-.1*h),at(s+k,t,v-.1*h),at(s+k,t,v+y),at(s-k,t,v+y)],m.plain[i])
                b.face([at(s-.6*k,t-.01,v+.1*h),at(s+.6*k,t-.01,v+.1*h),at(s+.6*k,t-.01,v+.8*y),
                        at(s-.6*k,t-.01,v+.8*y)],'cool')
                back = t+(y+.2*h)/slope
                b.face([at(s+k,t,v-.1*h),at(s+k,back,v+y),at(s+k,t,v+y)],m.plain[i])
                b.face([at(s-k,t,v+y),at(s-k,back,v+y),at(s-k,t,v-.1*h)],m.plain[i])
                b.face([at(s-1.2*k,t-.04,v+y),at(s,t-.04,v+y+.3*h),at(s,back,v+y+.3*h),at(s-1.2*k,back,v+y)][::-1],roof)
                b.face([at(s+1.2*k,t-.04,v+y),at(s,t-.04,v+y+.3*h),at(s,back,v+y+.3*h),at(s+1.2*k,back,v+y)],roof)
                b.face([at(s-k,t,v+y),at(s+k,t,v+y),at(s,t,v+y+.27*h)],m.plain[i])
        if m.k < 3 and rng.random() < .75:
            s = rng.choice((.3*p,w-.3*p))
            b.block(*at(s,q*rng.choice((.36,.64)),top-.05*h),.3*p,.3*p,.75*h,rng.choice(self.stacks))

    def _quarter(self, quad, m, look):
        """A perimeter block with a green yard, as in most European inner cities."""
        rng = self.rng
        floors = look['floors'] or (4,4,5,5,5)
        style = dict(bays=(4,5,6),roof=look['roof'],rise=look['rise'] or .36)
        for k in range(4):
            self._row(quad[k],quad[(k+1)%4],4,floors,m,style,skip=0. if k%2==0 else 1.05)
        self._planting(quad,m,.45,rng.randint(2,5),.55)

    def _old(self, quad, m, look):
        """Narrow houses with steep roofs, cut through by a lane."""
        rng = self.rng
        floors = look['floors'] or (2,3,3,4)
        style = dict(bays=(2,3,3,4),roof=look['old'],rise=look['rise'] or .55)
        a, b, c, d = quad
        cut = rng.uniform(.42,.58)
        lane = .5*m.pitch
        def between(p, q, t):
            return p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
        mid = between(a,d,cut), between(b,c,cut)
        dx, dy = d[0]-a[0], d[1]-a[1]
        n = hypot(dx,dy)
        o = lane*dx/n, lane*dy/n
        south = a,b,(mid[1][0]-o[0],mid[1][1]-o[1]),(mid[0][0]-o[0],mid[0][1]-o[1])
        north = (mid[0][0]+o[0],mid[0][1]+o[1]),(mid[1][0]+o[0],mid[1][1]+o[1]),c,d
        for part in (south,north):
            self._row(part[0],part[1],3,floors,m,style)
            self._row(part[2],part[3],3,floors,m,style)
            if rng.random() < .5:
                self._planting(part,m,.3,2,.5)

    def _villas(self, quad, m, look):
        """Detached houses in gardens."""
        rng = self.rng
        style = dict(bays=(3,4),roof=('hip','gable','hip'),rise=look['rise'] or .42)
        for k in range(0,4,2):
            self._row(quad[k],quad[k+1],3,(2,2,3),m,style,gap=.22)
        self._planting(quad,m,.86,rng.randint(8,13),.72)

    def _estate(self, quad, m, look):
        """Long slabs or point blocks on open lawns."""
        rng = self.rng
        floors = rng.choice(look['slabs']),
        style = dict(bays=(9,12,14),roof='flat',rise=0.)
        a, b, c, d = quad
        for t in ((.06,.55) if rng.random() < .7 else (.3,)):
            p = a[0]+(d[0]-a[0])*t, a[1]+(d[1]-a[1])*t
            q = b[0]+(c[0]-b[0])*t, b[1]+(c[1]-b[1])*t
            self._row(p,q,3,floors,m,style,skip=.4)
        self._planting(quad,m,.95,rng.randint(7,12),.7)

    def _industry(self, quad, m, look):
        """Halls with shed roofs, and an occasional chimney."""
        rng = self.rng
        style = dict(bays=(6,8,10),roof=('gable','flat','gable'),rise=.16)
        self._row(quad[0],quad[1],rng.choice((6,8)),(2,2,3),m,style)
        if rng.random() < .6:
            self._row(quad[2],quad[3],5,(1,2),m,style)
        if rng.random() < .3:
            x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
            r = .3*m.storey
            if self.free(x,d,2*r,2*r):
                z = self.ground(x,d)
                self.batch(d).vertical(x,d,z-r,z+rng.uniform(5,8)*m.storey,r,rng.choice(m.plain),.6*r,n=8)
        self._planting(quad,m,.5,rng.randint(1,4),.6)

    def _park(self, quad, m, look):
        self._planting(quad,m,1.,self.rng.randint(18,30),.95)

    def _square(self, quad, m, look):
        for k in range(4):
            a, b = quad[k], quad[(k+1)%4]
            for t in (.1,.3,.5,.7,.9):
                x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
                if d > self.start:
                    self.tree(x,d,.62*m.storey)
                self.spark(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*(t+.05))

    def _field(self, quad, m, look):
        pass

    def _copse(self, quad, m, look):
        self._planting(quad,m,.8,self.rng.randint(26,40),1.15)

    def _village(self, quad, m, look):
        """A church, a street of farmhouses and their orchards."""
        x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
        k = m.storey/.6
        if self.free(x,d,2*k,3*k):
            self.put(church(5.4*k,wall='white',head=self.rng.choice(('needle','helm','onion')),storeys=2),
                     x,d,self.rng.uniform(.5,1.1),flood=.2)
        self._villas(quad,m,look)

    def _planting(self, quad, m, reach, count, r):
        """Scatter trees over the middle part of a block."""
        rng = self.rng
        x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
        for _ in range(round(count*self.leafy)):
            a, b = rng.random(), rng.random()
            u, v = (quad[0][i]*(1-a)*(1-b)+quad[1][i]*a*(1-b)+quad[2][i]*a*b+quad[3][i]*(1-a)*b
                    for i in (0,1))
            u, v = x+(u-x)*reach, d+(v-d)*reach
            size = m.storey*r*rng.uniform(1.05,1.75)
            if v > self.start and self.plots.fits(u,v,size,size) and all(
                    _apart(q,u,v)[0] > w/2+.3*size for q,w,*_ in self.roads):
                self.tree(u,v,size)

    def fill(self, kinds=('old','quarter','villas'), *, walls=WALLS, roofs=ROOFS, trees=TREES,
             floors=None, roof='gable', old=('gable','gable','gabled'), parks=.06, squares=.03,
             leafy=1., lit=.28, lamps=6, pane=(.5,.6), frame='f3ebdd', paving='a59a90',
             lawn='7b8c55', glow=.5, crops=CROPS, where=None, rise=None, cypress=0., pines=0.,
             slabs=(5,6,8,11), apron=0., fit=False, drape=False):
        """Build everything that is not reserved. Call it last.

        kinds   from near to far, or a function of (x, d). Known: old, quarter, villas, estate,
                industry, park, square, field, copse, village, and None for an empty block.
        floors  storeys to draw from, e.g. (3,4,4). Default by kind.
        roof    gable, hip, mansard, flat or a tuple of them for quarters. old is for old towns.
        parks   share of blocks that turn into a park. squares likewise.
        leafy   number of trees. lit is the share of windows with light, lamps the real lights.
        where   function of (x, d) that is true where the city may stand. It decides for the middle of a block,
                so blocks reach over the edge. fit pulls their corners back inside, along a shore for instance.
        rise    pitch of the roofs as height / depth of the house, .36 in the north, .16 in the south.
        cypress, pines   share of the trees that are cypresses and umbrella pines.
        slabs   heights in storeys to draw from in an estate.
        apron   continue the ground this many blocks past the outer streets, sinking below the
                ground of the scene. .5 closes the gaps along a jagged edge.
        drape   lay the floor of every block over the hill in small pieces. Without it a floor is flat between
                its corners and cuts through a steep or rounded slope.
        """
        rng, haze, sky = self.rng, self.haze, self.sky
        look = dict(walls=walls,roofs=roofs,floors=floors,roof=roof,old=old,lit=lit,pane=pane,
                    frame=frame,rise=rise,slabs=slabs)
        self.species = cypress, pines
        self.leafy, self.where, self.draped = leafy, where, drape
        self.stacks = [_matter(t,haze,sky) for t in ('b77f63','cbb9a2')]
        levels = [_Class(self,look,k) for k in range(max(1,round(self.rate/-log(.8))+1))]
        street = _matter(paving,haze,sky,shade=.82,grain=.8,pools=glow)
        grass = _matter(lawn,haze,sky,shade=.7,grain=.9)
        crops = [_matter(t,haze,sky,shade=.84,grain=1.4) for t in crops]
        a, b = self.cell
        c, s = cos(self.turn), sin(self.turn)
        deep = self.plan(0.,self.far)[1]
        wide = self.lens.reach(self.far)/self.size(self.far)
        nodes = {}
        def node(i, j):
            if (i,j) not in nodes:
                u, v = (i+rng.uniform(-1,1)*self.warp)*a, (j+rng.uniform(-1,1)*self.warp)*b
                nodes[i,j] = u*c-v*s, u*s+v*c
            return nodes[i,j]
        n = ceil(hypot(max(deep,self.near-self.start),wide)/min(a,b))+1
        streets, filled = [], {}
        for i in range(-n,n):
            for j in range(-n,n):
                u, v = (i+.5)*a*c-(j+.5)*b*s, (i+.5)*a*s+(j+.5)*b*c
                if not self.start-self.near-b < v < deep+b:
                    continue
                x, d = self.place(u,v)
                if where and not where(x,d):
                    continue
                if abs(x-self.lens.x) > self.lens.reach(d)+.6*a*self.size(d):
                    continue
                quad = [self.place(*node(*q)) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                t = min(1.,max(0.,(d-self.near)/self.length))
                m = levels[min(len(levels)-1,round(self.rate*t/-log(.8)))]
                kind = (kinds(x,d) if callable(kinds) else
                        kinds[min(len(kinds)-1,max(0,int((t+rng.gauss(0,.05))*len(kinds))))])
                chance = rng.random()
                if not callable(kinds) and kind != 'industry':
                    kind = 'park' if chance < parks else 'square' if chance < parks+squares else kind
                w = self.street*self.size(d)*(.62 if kind=='old' else 1.)
                if fit and where:
                    quad = [self._within(q,(x,d)) for q in quad]
                inner = _inset(quad,w)
                if fit and _area(inner) < .3*_area(quad):
                    # Too narrow for houses. It stays as a paved corner of the quay.
                    inner, kind = [(x+.8*(p-x),d+.8*(q-d)) for p,q in quad], None
                yard = grass if kind in ('quarter','villas','estate','park') else street
                if kind == 'field':
                    yard = rng.choice(crops)
                elif kind == 'copse':
                    yard = crops[0]
                self._floor(quad,inner,street,yard)
                if kind:
                    getattr(self,'_'+kind)(inner,m,look)
                streets.append((quad,m))
                filled[i,j] = quad
                for k in range(4):
                    (p,q),(e,f) = inner[k], inner[(k+1)%4]
                    if kind in ('field','copse'):
                        if rng.random() < .3*leafy:
                            # A hedgerow with a few taller trees in it.
                            for t in range(9):
                                r = rng.choice((.3,.36,.42,.8))*m.storey
                                self.tree(p+(e-p)*(t+rng.random())/9,q+(f-q)*(t+rng.random())/9,r)
                        continue
                    if kind != 'old' and leafy and rng.random() < .3*leafy:
                        for t in (.2,.5,.8):
                            self._street_tree(p+(e-p)*t,q+(f-q)*t,m)
                    for t in ((.25,.75) if d < self.near+.6*self.length else (.5,)):
                        self.spark(p+(e-p)*t,q+(f-q)*t)
        for (i,j),quad in filled.items() if apron else ():
            for k,step in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if (i+step[0],j+step[1]) not in filled:
                    (p,q), (e,f) = quad[k], quad[(k+1)%4]
                    size = self.size(q)
                    out = apron*(f-q), apron*(p-e)
                    long = hypot(*out)/apron/(.5*(a+b)*size)
                    out = out[0]/long, out[1]/long
                    edge = [(p,q,.03),(e,f,.03),(e+out[0]+.4*(e-p),f+out[1]+.4*(f-q),.3),
                            (p+out[0]-.4*(e-p),q+out[1]-.4*(f-q),.3)]
                    self.batch(q,'streets').face([(x,d,self.ground(x,d)-low*size) for x,d,low in edge[::-1]],street)
        for road in self.roads:
            self._avenue(*road,street,levels)
        for river in self.rivers:
            self._river(*river,street,levels)
        for isle in self.isles:
            self._isle(*isle,grass)
        self._crowns([_matter(t,haze,sky,shade=.55,grain=4.2,bump=.09,rough=.95) for t in trees])
        self._lights()
        for (painted,what,k),b in self.batches.items():
            ob = b.draw(('Valley • ' if painted else '')+f'{self.name} • {what} {k+1}',0,0,0)
            if ob:
                ob.rotation_euler.z = 0
                ob.data.transform(_to_world)
        for k in range(lamps):
            quad, m = rng.choice(streets)
            x, d = quad[0]
            wet = any(_apart(p,x,d)[0] < w/2+.2 for p,w,*_ in self.rivers) and not self._ashore(x,d)
            outside = self.where and not self.where(x,d)
            if self.start < d < min(self.far,self.paint) and not wet and not outside and self.plots.fits(x,d,.3,.3):
                lamp(f'{self.name} • lamp {k}',xyz(x,d,self.ground(x,d)+5*m.storey),
                     70*(m.storey/.6)**2,.8,'ffb469')
        return self

    def _within(self, p, middle):
        """p, or the last point on the way there from the middle of the block that where= allows."""
        if self.where(*p):
            return p
        low, high = 0., 1.
        for _ in range(12):
            t = (low+high)/2
            low, high = (t,high) if self.where(*(m+(q-m)*t for m,q in zip(middle,p))) else (low,t)
        return tuple(m+(q-m)*low for m,q in zip(middle,p))

    def stats(self):
        """Print what fill() has built, to keep an eye on the budget."""
        size = {}
        for (painted,what,_),b in self.batches.items():
            size[what+' painted'*painted] = size.get(what+' painted'*painted,0)+sum(len(f)-2 for f in b.fs)
        print('CITY',self.name,', '.join(f'{k} {v}' for k,v in size.items()),f'triangles, trees {self.leaves}',flush=True)

    def _street_tree(self, x, d, m):
        if self.start < d < self.far and self.plots.fits(x,d,.2,.2) and all(
                _apart(p,x,d)[0] > w/2 for p,w,*_ in self.roads):
            self.tree(x,d,m.storey*self.rng.uniform(.62,.85))

    def _floor(self, quad, inner, street, yard):
        """The ground of one block. Next to a river it is cut along the quay, and drape= lays it over a slope."""
        def clamp(p):
            d = min(self.far,max(self.start,p[1]))
            return p[0], d, self.ground(p[0],d)
        b = self.batch(sum(q[1] for q in quad)/4,'streets')
        reach = .75*max(self.cell)*self.size(quad[0][1])
        near = [r for r in self.rivers if any(_apart(r[0],*q)[0] < r[1]/2+reach for q in quad)]
        if not near and not self.draped:
            o, i = [clamp(p) for p in quad], [clamp(p) for p in inner]
            for k in range(4):
                l = (k+1)%4
                b.face([o[k],o[l],i[l],i[k]],street)
            b.face(i,yard)
            return
        cuts = [i/8 for i in range(9)]
        if not near:
            rim = min(.3,.5-.5*max(0.,_area(inner)/_area(quad))**.5)
            cuts = [0.,rim,(1+rim)/3,(2-rim)/3,1-rim,1.]
        n = len(cuts)-1
        def at(i, j):
            u, v = cuts[i], cuts[j]
            p = [quad[0][k]*(1-u)*(1-v)+quad[1][k]*u*(1-v)+quad[2][k]*u*v+quad[3][k]*(1-u)*v for k in (0,1)]
            for points,width,*_ in near:
                dist, x, d = _apart(points,*p)
                edge = dist-width/2
                if abs(edge) < .07*self.cell[0]*self.size(p[1]) and dist:
                    p = [x+(p[0]-x)*width/2/dist, d+(p[1]-d)*width/2/dist]
                elif edge < 0:
                    return None
            return clamp(p)
        grid = [[at(i,j) for j in range(n+1)] for i in range(n+1)]
        for i in range(n):
            for j in range(n):
                face = grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]
                if None not in face:
                    b.face(face,street if min(i,j,n-1-i,n-1-j) < 1 else yard)

    def _strip(self, way, low, high, rise, mat, what='streets'):
        """A ribbon between two offsets from the middle of a road."""
        def at(p, o):
            x, d = p[0]-p[3]*o*self.size(p[1]), p[1]+p[2]*o*self.size(p[1])
            return x, d, self.ground(x,min(self.far,max(self.near,d)))+rise*self.size(d)
        for p,q in zip(way,way[1:]):
            if self.near <= p[1] <= self.far and self.near <= q[1] <= self.far:
                self.batch(p[1],what).face([at(p,low),at(q,low),at(q,high),at(p,high)],mat)

    def _avenue(self, points, width, trees, lamps, street, levels):
        rng, haze, sky = self.rng, self.haze, self.sky
        way = _walk(points,1.2)
        dark = _matter('6f6a6c',haze,sky,shade=.85,grain=.8,pools=.35)
        self._strip(way,-width/2,width/2,.05,street)
        self._strip(way,-.3*width,.3*width,.08,dark)
        for i,(x,d,u,v) in enumerate(way):
            if not self.near < d < self.far:
                continue
            k = self.size(d)
            wet = any(_apart(p,x,d)[0] < w/2 for p,w,*_ in self.rivers)
            for s in (-1,1):
                a, b = x-v*s*.43*width*k, d+u*s*.43*width*k
                if trees and not wet and self.plots.fits(a,b,.2,.2):
                    self.tree(a,b,self.storey*k*rng.uniform(.75,1.))
                if lamps and i%2 == 0:
                    self.over_water = wet
                    self.spark(a+.3*u*k,b+.3*v*k,1.25)
                    self.over_water = False
            if wet:
                # The deck of the bridge. Its piers stand every fifth step.
                b, z = self.batch(d,'bridges'), self.ground(x,d)
                stone = _matter('b8aa98',haze,sky)
                for s in (-1,1):
                    e = [(x-v*s*.5*width*k+t*u*.62,d+u*s*.5*width*k+t*v*.62) for t in (-1,1)]
                    if s > 0:
                        e.reverse()
                    b.face([(*e[0],z-.3*k),(*e[1],z-.3*k),(*e[1],z+.16*k),(*e[0],z+.16*k)],stone)
                if i%3 == 0:
                    b.vertical(x,d,z-1.2*k,z-.1*k,.34*width*k,stone,n=8)

    def _river(self, points, width, drop, trees, street, levels):
        way = _walk(points,1.)
        haze, sky = self.haze, self.sky
        half = width/2
        self._water(way,half+.3,drop)
        stone = _matter('9f9282',haze,sky)
        for i,(p,q) in enumerate(zip(way,way[1:])):
            if not (self.near <= p[1] <= self.far and self.near <= q[1] <= self.far):
                continue
            b = self.batch(p[1],'quays')
            for s in (-1,1):
                e = []
                for x,d,u,v in ((p,q) if s < 0 else (q,p)):
                    k = self.size(d)
                    a = x-v*s*half, d+u*s*half
                    f = x-v*s*(half+1.1*k), d+u*s*(half+1.1*k)
                    e.append((a,f,self.ground(a[0],min(self.far,max(self.near,a[1]))),
                              self.ground(f[0],min(self.far,max(self.near,f[1]))),k))
                (a,f,z,y,k),(c,g,w,t,_) = e
                b.face([(*c,w-(drop+.2)*k),(*a,z-(drop+.2)*k),(*a,z+.05*k),(*c,w+.05*k)],stone)
                b.face([(*c,w+.05*k),(*a,z+.05*k),(*f,y+.03*k),(*g,t+.03*k)],street)
                if trees and i%2 == 0 and self.leafy:
                    x, d = (a[0]+f[0])/2, (a[1]+f[1])/2
                    if self.near < d < self.far and all(_apart(r[0],x,d)[0] > r[1]/2+.2 for r in self.roads):
                        self.trees.append((x,d,min(z,y),self.storey*k*self.rng.uniform(.7,.95)))
                if i%2:
                    self.spark(a[0],a[1],.9)

    def _isle(self, x, d, w, l, turn, trees, grass):
        stone = _matter('9f9282',self.haze,self.sky)
        b, n, k = self.batch(d,'islands'), 18, self.size(d)
        def at(a, r, z):
            u, v = r*w*cos(a), r*l*sin(a)
            p, q = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
            return p, q, self.base(min(self.far,q))+z*k
        for i in range(n):
            a, c = i*2*pi/n, (i+1)*2*pi/n
            b.face([at(a,1,-.8),at(c,1,-.8),at(c,1,.05),at(a,1,.05)],stone)
        b.face([at(i*2*pi/n,1,.05) for i in range(n)],grass)
        for i in range(trees):
            a, r = self.rng.uniform(0,2*pi), self.rng.uniform(.35,.88)
            p, q, z = at(a,r,.04)
            if self.plots.fits(p,q,.3*k,.3*k):
                self.trees.append((p,q,z,self.storey*k*self.rng.uniform(.7,1.05)))

    def _water(self, way, half, drop):
        mat = _wet(self.haze,self.sky)
        def at(p, o):
            x, d = p[0]-p[3]*o, p[1]+p[2]*o
            return x, d, self.base(min(self.far,max(self.near,d)))-drop*self.size(d)
        for p,q in zip(way,way[1:]):
            if self.near <= p[1] <= self.far and self.near <= q[1] <= self.far:
                self.batch(p[1],'river').face([at(p,-half),at(q,-half),at(q,half),at(p,half)],mat)

    def _crowns(self, mats):
        """Smooth, lopsided crowns: 72 triangles close by, 24 further back, 10 for the farthest."""
        rng = np.random.default_rng(self.rng.randrange(1<<30))
        def ring(n, r, z, turn=0.):
            return [(r*cos((k+turn)*2*pi/n),r*sin((k+turn)*2*pi/n),z) for k in range(n)]
        round_ = (np.array([(0,0,.14)]+ring(6,.86,.72)+ring(6,.8,1.42,.5)+[(0,0,2.02)]),
                  np.array([(0,1+(k+1)%6,1+k) for k in range(6)]
                           +[(1+k,1+(k+1)%6,7+k) for k in range(6)]
                           +[(1+(k+1)%6,7+(k+1)%6,7+k) for k in range(6)]
                           +[(7+k,7+(k+1)%6,13) for k in range(6)]))
        small = (np.array([(0,0,.1)]+ring(5,.9,1.)+[(0,0,1.9)]),
                 np.array([(0,1+(k+1)%5,1+k) for k in range(5)]+[(1+k,1+(k+1)%5,6) for k in range(5)]))
        slim = (np.array([(0,0,.05)]+ring(5,.3,.5)+ring(5,.27,1.7,.5)+[(0,0,3.3)]),
                np.array([(0,1+(k+1)%5,1+k) for k in range(5)]
                         +[(1+k,1+(k+1)%5,6+k) for k in range(5)]
                         +[(1+(k+1)%5,6+(k+1)%5,6+k) for k in range(5)]
                         +[(6+k,6+(k+1)%5,11) for k in range(5)]))
        flat = (np.array([(0,0,1.25)]+ring(7,1.12,1.5)+ring(7,.72,1.86,.5)+[(0,0,2.02)]
                         +ring(3,.09,0.)+ring(3,.07,1.4)),
                np.array([(0,1+(k+1)%7,1+k) for k in range(7)]
                         +[(1+k,1+(k+1)%7,8+k) for k in range(7)]
                         +[(1+(k+1)%7,8+(k+1)%7,8+k) for k in range(7)]
                         +[(8+k,8+(k+1)%7,15) for k in range(7)]
                         +[(16+k,16+(k+1)%3,19+k) for k in range(3)]
                         +[(16+(k+1)%3,19+(k+1)%3,19+k) for k in range(3)]))
        cypress, pines = self.species
        piles = {}
        for x,d,z,r in self._visible(self.trees):
            seen, painted, kind = r*self.lens.scale(d), d > self.paint, rng.random()
            if kind < cypress+pines:
                piles.setdefault((painted,2 if kind < cypress else 3),[]).append((x,d,z,r))
            elif seen > .34 and not painted:
                a = rng.uniform(0,6.28)
                for k,(o,h,q) in enumerate(((.42,.0,.78),(.46,.3,.7),(.2,.75,.72))):
                    t = a+k*2.3
                    piles.setdefault((painted,0),[]).append((x+o*r*cos(t),d+o*r*sin(t),z+h*r,q*r))
            else:
                piles.setdefault((painted,0 if seen > .13 else 1),[]).append((x,d,z,r))
        for (painted,k),trees in piles.items():
            shape, faces = (round_,small,slim,flat)[k]
            t = np.array(trees)
            vs = shape[None]*rng.uniform(.8,1.2,(len(t),len(shape),1))
            vs = vs*np.stack([t[:,3],t[:,3],t[:,3]*rng.uniform(.85,1.2,len(t))],1)[:,None]
            vs = vs+t[:,None,:3]
            world = np.stack((C*vs[...,0]+S*vs[...,1],-S*vs[...,0]+C*vs[...,1],vs[...,2]),-1)
            fs = (faces[None]+len(shape)*np.arange(len(t))[:,None,None]).reshape(-1,3)
            ids = np.repeat(rng.integers(0,len(mats),len(t)),len(faces))
            mesh(('Valley • ' if painted else '')+self.name+' • trees',world.reshape(-1,3).tolist(),
                 fs.tolist(),mats,True,ids.tolist())
            self.leaves += len(fs)

    def _visible(self, things):
        """Leave out trees and lamps (x, d, z, ...) that houses in front of them hide."""
        low = np.ones(260)
        def bins(a, b):
            return slice(max(0,int((a+32.5)*4)),max(0,int((b+32.5)*4))+1)
        order = sorted([(r[0],0,r) for r in self.roofs]+[(t[1],1,t) for t in things],key=lambda e: e[:2])
        for d,kind,e in order:
            if kind == 0:
                low[bins(e[1]+.1,e[2]-.1)] = np.minimum(low[bins(e[1]+.1,e[2]-.1)],e[3])
            else:
                r = e[3] if len(e) > 3 else .1
                u, top = self.lens.see(e[0],d,e[2]+2*r)
                if top < low[bins(u,u)].max(initial=0)+.004:
                    yield e

    lamp_radius = .062

    def _lights(self):
        """Street lamps as small squares that face the camera."""
        warm = _spark('ffb765',4.2,self.haze,self.sky)
        for x,d,z in self._visible(self.sparks):
            if self.start < d < self.far and self.plots.fits(x,d,.1,.1):
                r = self.lamp_radius*self.size(d)**.6
                b = self.batch(d,'lamps')
                b.face([(x-r,d,z-r),(x+r,d,z-r),(x+r,d,z+r),(x-r,d,z+r)],warm)


_to_world = Matrix(((C,S,0,0),(-S,C,0,0),(0,0,1,0),(0,0,0,1)))


def plain(name, seed, *, near, far, level=0., top=.43, turn=.35, shrink=.35, cell=(12.,7.5),
          haze=(.12,.56), sky=.1, paint=None, fill=True, woods=.14, villages=.05, **look):
    """Farmland: a patchwork of fields with hedgerows, copses and villages. Returns a City.

    It is painted sky unless paint= says otherwise. With fill=False you can reserve plots, add
    an avenue or a river, and then call fill(kinds=land.farmland) yourself.
    """
    land = City(name,seed,near=near,far=far,level=level,top=top,turn=turn,shrink=shrink,cell=cell,
                storey=.4,pitch=.32,street=.1,warp=.24,haze=haze,sky=sky,
                paint=near if paint is None else paint)
    draw = Random(seed+1)
    land.farmland = lambda x,d: draw.choices(('field','copse','village'),
                                             (1-woods-villages,woods,villages))[0]
    if fill:
        land.fill(**dict(dict(kinds=land.farmland,paving='93905a',lamps=0,glow=.12,
                              roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e')),**look))
    return land


def panorama(peaks, centre, *, wide=60., tall=3.):
    """Turn real summits into a profile for mountains().

    peaks are (compass bearing in degrees, height above the city in m, distance in km). centre is
    the bearing the camera looks along. The full frame only sees about 15 degrees, so `wide`
    degrees are squeezed into it. The most imposing summit becomes `tall` frame metres.
    """
    seen = sorted((((b-centre+180)%360-180)/wide*44,h/km) for b,h,km in peaks)
    most = max(h for _,h in seen)
    points = [(u,h/most*tall) for u,h in seen]
    for (a,h),(b,g) in zip(points[:-1],points[1:]):
        # The saddle between two summits drops further the wider they stand apart.
        if b-a > 1.2:
            points.append(((a+b)/2+.12*(b-a)*(1 if h > g else -1),min(h,g)*max(.5,.92-.045*(b-a))))
    return sorted(points)


def _open_sea(near, far, haze, sky, deep, glitter, lens, level):
    """Emission that follows the sky, with wind streaks and a path of light under the sun."""
    mat = surface(f'Distance • sea {len(_kept)}',deep,.3)
    _kept['sea',len(_kept)] = mat
    g = _Graph(mat)
    P = g.node('NewGeometry').outputs['Position']
    d = g.node('VectorMath',P,(S,C,0.),operation='DOT_PRODUCT').outputs['Value']
    x = g.node('VectorMath',P,(C,-S,0.),operation='DOT_PRODUCT').outputs['Value']
    turned = g.node('CombineXYZ',g.math('MULTIPLY',x,.17),g.math('MULTIPLY',d,.62)).outputs[0]
    wind = g.node('TexNoise',turned,None,1.,5.,.62).outputs[0]
    far_off = g.node('MapRange',d,near,far,0.,1.).outputs[0]
    shine = g.math('ADD',g.math('MULTIPLY',far_off,.34),g.node('MapRange',wind,.32,.68,.12,.5).outputs[0])
    tones = []
    for k in (0,1):
        n = g.node('RGB')
        for frame, phase in moments:
            dark = tuple(v*w for v,w in zip(color(deep),color(lighting[phase][3],dict(night=.16,dusk=.4,dawn=.75).get(phase,1.1))))
            key(n.outputs[0],'default_value',tuple(_low_sky(phase)) if k else (*dark[:3],1.),frame)
        tones.append(n.outputs[0])
    tone = g.blend(shine,*tones)
    if glitter:
        ray = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),focus/lens.c),g.math('SUBTRACT',d,lens.d))
        spread = g.math('DIVIDE',g.math('SUBTRACT',ray,g.daily({p: sunrise if p=='dawn' else sunset for p in lighting})),2.6)
        band = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',spread,spread),-1.))
        fine = g.node('CombineXYZ',g.math('MULTIPLY',x,1.5),g.math('MULTIPLY',d,4.2)).outputs[0]
        chop = g.node('MapRange',g.node('TexNoise',fine,None,1.,2.,.5).outputs[0],.5,.66,0.,1.).outputs[0]
        power = g.daily(dict(evening=1.5*glitter,dusk=.12*glitter,dawn=.9*glitter,day=.1*glitter,night=.03*glitter))
        gold = g.node('Emission',color('ffcf96'))
        g.set(gold.inputs[1],g.math('MULTIPLY',g.math('MULTIPLY',band,chop),power))
    body = g.node('Emission',tone,1.)
    out = body.outputs[0]
    if glitter:
        out = g.node('AddShader',out,gold.outputs[0]).outputs[0]
    g.nt.links.new(out,g.nt.nodes['Material Output'].inputs['Surface'])
    return _fade(mat,(near,haze[0],far,haze[1]),sky)


def water(name, *, near, far, level, top, deep='2f6076', haze=(.02,.42), sky=.4, paint=True,
          glitter=1., left=None, right=None):
    """A sea or a lake up to a crisp horizon at `top`. Returns a Site for ships and buoys.

    Put islands and far shores behind it with hills(), whose foot is then the same `top`.
    left and right limit the sheet, in frame metres. glitter is the path of light under the sun.
    """
    sea = Site(name,1,near,far,level,top,haze=haze,sky=sky,paint=near if paint else None)
    lens = sea.lens
    rows = [near+(far-near)*(j/40)**1.25 for j in range(41)]
    def at(i, j):
        d = rows[j]
        k = lens.reach(d)
        a = -k if left is None else left/lens.scale(d)
        b = k if right is None else right/lens.scale(d)
        return xyz(lens.x+a+(b-a)*i/24,d,sea.base(d))
    mat = _open_sea(near,far,haze,sky,deep,glitter,lens,level)
    n = 25
    vs = [at(i,j) for j in range(41) for i in range(n)]
    fs = [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(40) for i in range(n-1)]
    ob = mesh(('Valley • ' if paint else '')+name,vs,fs,mat,True)
    ob.visible_shadow = False
    return sea


def _area(quad):
    """Signed area, positive for a counterclockwise outline."""
    return sum(a*q-p*b for (a,b),(p,q) in zip(quad,quad[1:]+quad[:1]))/2


def _inset(quad, w):
    """Move all sides of a counterclockwise quadrilateral inwards by w."""
    lines = []
    for (a,b),(p,q) in zip(quad,quad[1:]+quad[:1]):
        n = hypot(p-a,q-b)
        u, v = (p-a)/n, (q-b)/n
        lines.append((a-v*w,b+u*w,u,v))
    out = []
    for k in range(4):
        (a,b,u,v),(p,q,s,t) = lines[k-1], lines[k]
        det = u*t-v*s
        if abs(det) < 1e-4:
            out.append((p,q))
            continue
        r = ((p-a)*t-(q-b)*s)/det
        out.append((a+u*r,b+v*r))
    return out


def _wet(haze=None, sky=.1, deep='2a4b58'):
    """River water at a distance: dark, with the low sky on its surface."""
    label = 'w',haze,sky,deep
    if label not in _kept:
        mat = _kept[label] = surface(f'Distance • river {len(_kept)}',deep,.16)
        g = _Graph(mat)
        shine = g.node('MapRange',g.noise(1.,3.,(.55,.55,.1)),.36,.66,.3,.72).outputs[0]
        tone = g.node('RGB')
        for frame, phase in moments:
            key(tone.outputs[0],'default_value',_low_sky(phase),frame)
        g.set(g.bs.inputs['Emission Color'],tone.outputs[0])
        g.set(g.bs.inputs['Emission Strength'],
              g.math('MULTIPLY',shine,g.daily(dict(day=.62,evening=.62,dawn=.6,dusk=.5,night=.5))))
        if haze is not None:
            _fade(mat,haze,sky)
    return _kept[label]


# --- Distant landmarks -------------------------------------------------------------------
# Each returns a city_parts batch with its base at z=0 and its front towards -y. h is the
# height to the tip in metres. Stand them with City.put or put. One metre is about
# lens.scale(d) frame metres: .7 at d=20, .6 at 60, .5 at 110.

def _turned(x, y, a, u, v):
    """A point u along and v out from one side of a tower. Side a=0 looks towards -y."""
    return x+u*cos(a)+v*sin(a), y+u*sin(a)-v*cos(a)


def _pane(b, x, y, a, out, u, z, w, h, mat, pointed=False, steps=4):
    """An arched opening on a wall that stands `out` from the axis (x, y)."""
    r = min(w/2,h*.4)
    if pointed:
        top = [(w/2,h-1.5*r),(w*.3,h-.55*r),(0,h),(-w*.3,h-.55*r),(-w/2,h-1.5*r)]
    else:
        top = [(w/2*cos(i*pi/steps),h-r+r*sin(i*pi/steps)) for i in range(steps+1)]
    b.face([(*_turned(x,y,a,u+p,out),z+q) for p,q in [(-w/2,0),(w/2,0)]+top],mat)


def _square(b, x, y, rows, mat, turn=0.):
    """Loft a square tower. rows are (z, width)."""
    lathe(b,x,y,[(z,w*.7071) for z,w in rows],mat,4,turn+pi/4)


def _head(b, x, y, z, w, h, head, cap, wall='cream', gold='bronze'):
    """The top of a tower of width w: spire, needle, onion, helm, dome, pyramid, crown, tiers, tent."""
    r = w/2
    def knob(top, size):
        b.tube((x,y,top-.2*size),(x,y,top+1.6*size),.12*size,gold,n=4)
        lathe(b,x,y,[(top-.1*size,.08*size),(top+.18*size,.34*size),(top+.46*size,.08*size)],gold,6)
    if head in ('spire','needle'):
        slim = .93 if head == 'spire' else .8
        lathe(b,x,y,[(z,r*1.36*slim),(z+.1*h,r*.96*slim),(z+.93*h,.05*r)],cap,8,pi/8)
        if head == 'needle':
            for i in (-1,1):
                for j in (-1,1):
                    lathe(b,x+i*r*.82,y+j*r*.82,[(z,.2*w),(z+.24*h,.01*w)],cap,4,pi/4)
        knob(z+.93*h,.05*h)
    elif head == 'onion':
        lathe(b,x,y,[(z,r*1.02),(z+.08*h,r*1.06),(z+.14*h,r*.86),(z+.24*h,r*1.1),(z+.33*h,r*1.12),
                     (z+.44*h,r*.74),(z+.52*h,r*.36),(z+.62*h,r*.22),(z+.92*h,.03*r)],cap,10)
        knob(z+.92*h,.07*h)
    elif head == 'helm':
        lathe(b,x,y,[(z,r*1.3),(z+.05*h,r*1.24),(z+.13*h,r*.95),(z+.24*h,r*.62),(z+.31*h,r*.5)],cap,8,pi/8)
        lathe(b,x,y,[(z+.31*h,r*.42),(z+.47*h,r*.42)],wall,8,pi/8)
        for k in range(8):
            _pane(b,x,y,k*pi/4,r*.4,0,z+.33*h,r*.2,.11*h,'cool',steps=2)
        lathe(b,x,y,[(z+.47*h,r*.58),(z+.53*h,r*.52),(z+.6*h,r*.3),(z+.67*h,r*.16),(z+.93*h,.03*r)],cap,8,pi/8)
        knob(z+.93*h,.06*h)
    elif head == 'dome':
        lathe(b,x,y,[(z,r)]+[(z+.62*h*sin(a),r*cos(a)) for a in (.3,.62,.95,1.22)],cap,12)
        lathe(b,x,y,[(z+.57*h,.2*r),(z+.78*h,.2*r)],wall,8)
        lathe(b,x,y,[(z+.78*h,.26*r),(z+.86*h,.17*r),(z+.94*h,.02*r)],cap,8)
        knob(z+.92*h,.06*h)
    elif head == 'tiers':
        base = z
        for k,(s,t) in enumerate(((1.,.3),(.72,.26),(.46,.2))):
            lathe(b,x,y,[(base,r*1.32*s),(base+.3*t*h,r*1.06*s),(base+.45*t*h,r*.78*s)],cap,8,pi/8)
            lathe(b,x,y,[(base+.45*t*h,r*.7*s),(base+t*h,r*.7*s)],wall,8,pi/8)
            for j in range(8):
                _pane(b,x,y,j*pi/4,r*.66*s,0,base+.5*t*h,r*.3*s,.42*t*h,'cool',steps=2)
            base += t*h
        lathe(b,x,y,[(base,r*.5),(z+.96*h,.02*r)],cap,8,pi/8)
        knob(z+.94*h,.05*h)
    elif head == 'crown':
        for k in range(4):
            for u in (-.36,-.12,.12,.36):
                b.block(*_turned(x,y,k*pi/2,u*w,r*.94),z+.3*h,.12*w,.12*w,.6*h,wall)
            for u in (-.5,):
                q = _turned(x,y,k*pi/2,u*w,r)
                lathe(b,*q,[(z-.6*h,.1*w),(z+.8*h,.09*w),(z+1.4*h,.01*w)],wall,4,pi/4)
    elif head == 'tent':
        _square(b,x,y,[(z-.02*h,w*1.12),(z+.8*h,w*.3),(z+.8*h,w*.22),(z+.9*h,w*.22),(z+h,.02*w)],cap)
    else:
        _square(b,x,y,[(z-.01*h,w*1.1),(z+h,.03*w)],cap)


def _shaft(b, x, y, z0, z1, w, wall, trim, storeys=3, openings='cool', clock=False, pointed=False):
    """A square masonry tower with string courses, belfry openings and clock faces."""
    _square(b,x,y,[(z0,w),(z1,w)],wall)
    h = (z1-z0)/storeys
    for k in range(1,storeys+1):
        b.block(x,y,z0+k*h,w*1.1,w*1.1,.07*w,trim)
    for k in range(4):
        a = k*pi/2
        for u in (-.2,.2):
            _pane(b,x,y,a,w/2+.01*w,u*w,z1-.78*h,.22*w,.58*h,openings,pointed)
        for j in range(storeys-1):
            _pane(b,x,y,a,w/2+.01*w,0,z0+(j+.3)*h,.16*w,.42*h,openings,pointed)
        if clock:
            c = [_turned(x,y,a,.25*w*cos(i*pi/5),w/2+.03*w) for i in range(10)]
            b.face([(*p,z1-1.24*h+.25*w*sin(i*pi/5)) for i,p in enumerate(c)],'f4ecd8')


def church(h, spires=1, *, wall='cream', trim='stone', roof='redtile', cap='copper', head='spire',
           slim=1., nave=.72, crossing=None, pointed=None, clock=True, storeys=3):
    """A church with its towers in front and the nave behind them.

    spires    0, 1 or 2 towers. crossing adds a head of the same family over the transept:
              'turret', 'dome' or 'tower'.
    head      spire, needle, onion, helm, dome, pyramid, crown, tiers or tent.
    nave      its length as a share of h. Turn the church by about a radian to show it.
    slim      width of the towers, 1 is about h/7.
    """
    b = city_parts()
    pointed = wall in ('brick','redbrick','stone','sandstone') if pointed is None else pointed
    share = dict(spire=.55,needle=.5,onion=.66,helm=.62,dome=.76,pyramid=.8,crown=.94,tiers=.5,tent=.7)[head]
    w = h*(.15 if spires < 2 else .12)*slim
    length, width = nave*h, .3*h if spires < 2 else .33*h
    eave, ridge = .24*h, .4*h
    front = -length/2
    b.block(0,0,eave/2,width,length,eave,wall)
    b.add([(-.53*width,front,eave),(.53*width,front,eave),(0,front,ridge),
           (-.53*width,-front,eave),(.53*width,-front,eave),(0,-front,ridge)],
          [(0,3,5,2),(4,1,2,5)],roof)
    b.face([(-.5*width,front,eave),(.5*width,front,eave),(0,front,ridge-.01*h)],wall)
    b.face([(.5*width,-front,eave),(-.5*width,-front,eave),(0,-front,ridge-.01*h)],wall)
    bays = max(3,round(length/(.13*h)))
    for s,a in ((1,pi/2),(-1,-pi/2)):
        for i in range(bays):
            u = s*((i+.5)/bays-.5)*length
            _pane(b,0,0,a,width/2+.003*h,u,.05*h,.045*h,.15*h,'smoke',pointed)
            b.block(s*(width/2+.012*h),((i+1)/bays-.5)*length*.98,.1*h,.03*h,.022*h,.2*h,trim)
    # The choir is a half round with its own roof.
    lathe(b,0,-front,[(0,.4*width),(.21*h,.4*width)],wall,10)
    lathe(b,0,-front,[(.21*h,.43*width),(.33*h,.02*width)],roof,10)
    if crossing:
        y = .16*length
        b.block(0,y,eave/2,width*1.5,.24*h,eave,wall)
        frieze(b,0,y,[(eave,width*1.54,.26*h),(ridge*.98,width*1.3,.004*h)],roof)
        if crossing == 'dome':
            lathe(b,0,y,[(.3*h,.13*h),(.5*h,.13*h)],wall,12)
            for k in range(8):
                _pane(b,0,y,k*pi/4+pi/8,.126*h,0,.38*h,.035*h,.09*h,'cool')
            _head(b,0,y,.5*h,.27*h,.3*h,'dome',cap,wall)
        elif crossing == 'tower':
            _shaft(b,0,y,.3*h,.6*h,.16*h,wall,trim,2,pointed=pointed)
            _head(b,0,y,.6*h,.16*h,.3*h,head,cap,wall)
        else:
            lathe(b,0,y,[(ridge-.02*h,.028*h),(ridge+.06*h,.028*h),(ridge+.2*h,.002*h)],cap,6)
    top = share*h
    for x in {0:(),1:(0,),2:(-.5*width-.1*w,.5*width+.1*w)}[spires]:
        y = front-.2*w if spires == 2 else front-.35*w
        _shaft(b,x,y,0,top,w,wall,trim,storeys,clock=clock and spires == 1,pointed=pointed)
        _head(b,x,y,top,w,h-top,head,cap,wall)
    _pane(b,0,front-(.85*w if spires == 1 else 0),0,.004*h,0,0,.05*h,.09*h,'smoke',pointed)
    if spires != 1:
        _pane(b,0,front,0,.005*h,0,.13*h,.12*h,.12*h,'smoke',pointed)
    return b


def tower(h, w, *, wall='brick', trim='stone', head='tent', cap='copper', share=.72, storeys=4,
          clock=True, top=1., sides=4):
    """A single tower: town hall, campanile, gate, water tower (top=1.4 widens its head).

    sides=8 makes it octagonal, 16 round. head='merlons' ends it in battlements, for a keep.
    """
    b = city_parts()
    z, turn, k = share*h, pi/sides, 1/cos(pi/sides)
    def drum(rows, mat):
        lathe(b,0,0,[(q,.5*v*k) for q,v in rows],mat,sides,turn)
    if sides == 4:
        _shaft(b,0,0,0,z,w,wall,trim,storeys,clock=clock)
    else:
        drum([(0,w),(z,w)],wall)
        step, n = z/storeys, min(8,sides)
        for j in range(storeys):
            drum([((j+1)*step-.035*w,1.08*w),((j+1)*step+.035*w,1.08*w)],trim)
            for i in range(n):
                if j == storeys-1 or (i+j)%2 == 0:
                    _pane(b,0,0,i*2*pi/n,.507*w,0,(j+.3)*step,.17*w,.42*step,'cool')
    if top > 1:
        drum([(z-.02*h,w),(z+.02*h,w*top),(z+.12*h,w*top)],wall)
        z += .12*h
    w *= top
    if head == 'merlons':
        drum([(z,1.1*w),(z+.3*(h-z),1.1*w)],wall)
        n = 20 if sides == 4 else 14
        for i in range(n):
            q = _turned(0,0,i//5*pi/2,(i%5-2)*.235*w,.51*w) if sides == 4 else _turned(0,0,i*2*pi/n,0,.51*w)
            b.block(*q,z+.65*(h-z),.13*w,.13*w,.7*(h-z),wall)
    elif sides > 4 and head in ('pyramid','tent'):
        drum([(z-.01*h,1.12*w),(h,.02*w)],cap)
    else:
        _head(b,0,0,z,w,h-z,head,cap,wall)
    return b


def column(h, kind='column', *, tone='stone', figure='e0ad45'):
    """A victory column with its figure, or kind='obelisk'. Both stand on a stepped plinth."""
    b = city_parts()
    for k in range(3):
        b.block(0,0,(.012+.024*k)*h,(.34-.05*k)*h,(.34-.05*k)*h,.024*h,tone)
    b.block(0,0,.14*h,.15*h,.15*h,.14*h,tone)
    if kind == 'obelisk':
        _square(b,0,0,[(.21*h,.11*h),(.93*h,.066*h),(h,.002*h)],tone)
        return b
    lathe(b,0,0,[(.21*h,.06*h),(.24*h,.043*h),(.77*h,.035*h),(.8*h,.055*h),(.83*h,.055*h)],tone,12)
    lathe(b,0,0,[(.83*h,.016*h),(.86*h,.024*h),(.92*h,.02*h),(.95*h,.024*h),(.97*h,.01*h),(h,.016*h)],figure,8)
    for s in (-1,1):
        b.face([(0,.006*h,.93*h),(s*.055*h,.014*h,.99*h),(s*.05*h,.014*h,.93*h),(s*.012*h,.008*h,.885*h)][::s],figure)
        b.face([(0,.007*h,.93*h),(s*.055*h,.015*h,.99*h),(s*.05*h,.015*h,.93*h),(s*.012*h,.009*h,.885*h)][::-s],figure)
    return b


def hall(w, l, h, *, naves=1, wall='stone', roof='8f9ba1', trim='ece4d4', glass='honey'):
    """Arched sheds side by side: a railway station, market halls, hangars, a greenhouse.

    w across all naves, l long, h to the crown. The big fan windows face the viewer.
    """
    b = city_parts()
    s, eave = w/naves, .36*h
    arc = [(.5*s*cos(k*pi/10),(h-eave)*sin(k*pi/10)) for k in range(11)]
    for i in range(naves):
        x = (i+.5)*s-w/2
        for y,f in ((-l/2,1),(l/2,-1)):
            b.face([(x+u,y,z) for u,z in [(-.5*s,0),(.5*s,0)]+[(u,eave+z) for u,z in arc]][::f],wall)
            b.face([(x+.8*u,y-.012*h*f,.75*eave+.92*z) for u,z in arc][::f],glass)
            for k in (-2,-1,0,1,2):
                top = .75*eave+.92*(h-eave)*sqrt(1-(k*.33/.82)**2)
                b.block(x+k*.132*s,y-.018*h*f,(.75*eave+top)/2,.016*s,.012*h,top-.75*eave,trim)
            b.block(x,y-.02*h*f,.7*eave,.9*s,.03*h,.07*eave,trim)
        for (a,c,m,o) in [(-.51*l,.51*l,roof,1.015)]+[(q*l-.012*l,q*l+.012*l,trim,1.04) for q in (-.5,-.25,0,.25,.5)]:
            vs = [(x+o*u,y,eave+o*z) for u,z in arc for y in (a,c)]
            b.add(vs,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(10)],m)
    for a in (pi/2,-pi/2):
        q = [_turned(0,0,a,v,w/2) for v in (-l/2,l/2)]
        b.face([(*q[0],0),(*q[1],0),(*q[1],eave),(*q[0],eave)],wall)
        n = max(4,round(l/(.8*h)))
        for j in range(n):
            _pane(b,0,0,a,w/2+.008*h,((j+.5)/n-.5)*l,.08*h,.4*l/n,.22*h,'smoke')
    return b


def domed(h, w=None, *, wall='stone', cap='copper', turrets=0, wings=1.4, portico=True, ribs=False,
          drum=.2, gold='bronze'):
    """A domed church, parliament or museum. h to the lantern, w is the width of its body.

    turrets  0, 2 or 4 small domes on the corners. wings stretch the body sideways.
    """
    b = city_parts()
    w = w or .62*h
    body = .34*h
    b.block(0,0,body/2,w*wings,w*.8,body,wall)
    b.block(0,0,body*1.02,w*wings*1.03,w*.83,.03*h,wall)
    frieze(b,0,0,[(body*1.05,w*wings,w*.8),(body*1.24,w*wings*.7,w*.34)],cap if cap!='gold' else 'zinc')
    n = max(5,2*round(w*wings/(.14*h)/2)+1)
    for k,(span,out) in enumerate(((w*wings,w*.4),(w*.8,w*wings/2),(w*wings,w*.4),(w*.8,w*wings/2))):
        for i in range(n if k%2 == 0 else max(3,n//2)):
            m = n if k%2 == 0 else max(3,n//2)
            u = ((i+.5)/m-.5)*span
            for z,q in ((.03*h,.12*h),(.2*h,.1*h)):
                _pane(b,0,0,k*pi/2,out+.004*h,u,z,.42*span/m,q,'cool')
    if portico:
        y = -.4*w-.06*h
        for i in range(6):
            b.vertical((i-2.5)*.075*h,y-.05*h,0,.3*h,.014*h,wall,n=6)
        b.block(0,y-.01*h,.315*h,.46*h,.15*h,.03*h,wall)
        polygon(b,[(-.24*h,.33*h),(.24*h,.33*h),(0,.42*h)],y-.085*h,.15*h,wall)
    r, z = .32*w, body*1.1
    top = z+drum*h
    lathe(b,0,0,[(z-.06*h,r*1.12),(z+.02*h,r*1.12),(z+.02*h,r),(top,r),(top,r*1.08),(top+.02*h,r*1.08)],wall,16)
    for k in range(12):
        a = k*pi/6
        _pane(b,0,0,a,r*1.002,0,z+.04*h,.2*r,.7*drum*h,'cool')
        b.vertical(*_turned(0,0,a+pi/12,0,r*1.05),z+.02*h,top,.05*r,wall,n=4)
    rise = h-top
    curve = [(top+.02*h+.66*rise*sin(a),r*cos(a)) for a in (0,.25,.5,.75,1.,1.25)]
    lathe(b,0,0,curve,cap,20)
    if ribs:
        for k in range(8):
            a = k*pi/4+pi/8
            for (p,s),(q,t) in zip(curve,curve[1:]):
                b.tube((*_turned(0,0,a,0,s*1.01),p),(*_turned(0,0,a,0,t*1.01),q),.035*r,wall,n=4)
    s = top+.62*rise
    lathe(b,0,0,[(s,.24*r),(s+.17*rise,.22*r)],wall,8)
    lathe(b,0,0,[(s+.17*rise,.28*r),(s+.24*rise,.16*r),(s+.33*rise,.01*r)],cap,8)
    b.tube((0,0,s+.3*rise),(0,0,h),.03*r,gold,n=4)
    for i,j in {0:(),2:((-1,-1),(1,-1)),4:((-1,-1),(1,-1),(1,1),(-1,1))}[turrets]:
        x, y = i*w*wings*.4, j*w*.3
        lathe(b,x,y,[(body,.13*w),(body+.16*h,.13*w)],wall,10)
        for k in range(8):
            _pane(b,x,y,k*pi/4,.126*w,0,body+.03*h,.05*w,.1*h,'cool',steps=2)
        _head(b,x,y,body+.16*h,.27*w,.2*h,'dome',cap,wall,gold)
    return b


def castle(h, w, *, wall='stone', roof='slate', towers=4, keep=True, rock=0., style='towers'):
    """A castle of width w. rock is the height of a cliff under it, inside h.

    style  'towers' with round corner towers and cones, 'fort' with bare battlements,
           'palace' for long wings with a tiled roof.
    """
    b = city_parts()
    rng = Random(round(h*100))
    d = .62*w
    if rock:
        rows = [[(x*(1+s),y*(1+s),z) for x,y in
                 [(u*w*.62*cos(a)*rng.uniform(.93,1.1),w*.46*sin(a)*rng.uniform(.93,1.1))
                  for u,a in ((1,k*pi/7) for k in range(14))]]
                for z,s in ((-.1*rock,.5),(.35*rock,.3),(.7*rock,.1),(rock,.02))]
        rings(b,rows,'8b7f70')
    z, t = rock, h-rock
    if style == 'palace':
        for x,y,a,q in ((0,-.42*d,w,.2*d),(0,.42*d,w,.2*d),(-.42*w,0,.16*w,d),(.42*w,0,.16*w,d)):
            b.block(x,y,z+.24*t,a,q,.5*t,wall)
            frieze(b,x,y,[(z+.49*t,a*1.03,q*1.03),(z+.68*t,max(a-q,.02*w),max(q-a,.02*w))],roof)
        n = max(6,round(w/(.14*t)))
        for i in range(n):
            for v in (.08,.28):
                _pane(b,0,0,0,.52*d+.004*t,((i+.5)/n-.5)*w*.96,z+v*t,.06*t,.12*t,'cool',steps=2)
    else:
        for k in range(4):
            a = k*pi/2
            span, out = (w,d/2) if k%2 == 0 else (d,w/2)
            x, y = _turned(0,0,a,0,out)
            b.block(x,y,z+.2*t,*((span,.06*w) if k%2 == 0 else (.06*w,span)),.4*t,wall)
            n = max(4,round(span/(.07*w)))
            for i in range(n):
                b.block(*_turned(0,0,a,((i+.5)/n-.5)*span,out+.012*w),z+.43*t,*([.03*w]*2),.07*t,wall)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))[:towers]:
        x, y, r = i*.48*w, j*.48*d, .075*w
        lathe(b,x,y,[(z,r*1.06),(z+.52*t,r),(z+.52*t,r*1.18),(z+.6*t,r*1.18)],wall,10)
        if style != 'fort':
            lathe(b,x,y,[(z+.6*t,r*1.3),(z+.9*t,.01*w)],roof,10)
    if keep:
        q = .17*w
        _square(b,.1*w,.05*d,[(z,q),(z+.72*t,q),(z+.72*t,q*1.14),(z+.8*t,q*1.14)],wall)
        for k in range(4):
            for u in (-.25,.25):
                _pane(b,.1*w,.05*d,k*pi/2,q/2+.003*w,u*q,z+.5*t,.12*q,.12*t,'cool',steps=2)
        if style == 'fort':
            for k in range(4):
                for u in (-.4,0,.4):
                    b.block(*_turned(.1*w,.05*d,k*pi/2,u*q,.53*q),z+.83*t,.12*q,.12*q,.07*t,wall)
        else:
            _square(b,.1*w,.05*d,[(z+.8*t,q*1.2),(z+t,.02*w)],roof)
    return b


def tv_tower(h, *, tone='d9d4cc', pods=1, pod=.62, wide=1., mast='c8503c', lattice=False, ball=False,
             legs=0):
    """A television tower. pods sit at the share `pod` of h, ball makes the pod a sphere.

    legs=3 carries the shaft on raking legs as in Riga. lattice is an open steel mast.
    """
    b = city_parts()
    r = .02*h*wide
    if lattice:
        for k in range(4):
            a = k*pi/2+pi/4
            legs = [(z*h,s*h) for z,s in ((0,.095),(.2,.05),(.45,.026),(.8,.01),(.98,.003))]
            for (p,s),(q,t) in zip(legs,legs[1:]):
                b.tube((s*cos(a),s*sin(a),p),(t*cos(a),t*sin(a),q),.007*h,mast,.005*h,n=4)
                e = a+pi/2
                b.tube((s*cos(a),s*sin(a),p),(t*cos(e),t*sin(e),q),.004*h,mast,n=3)
                b.tube((s*cos(e),s*sin(e),p),(t*cos(a),t*sin(a),q),.004*h,mast,n=3)
        b.block(0,0,.2*h,.12*h,.12*h,.012*h,mast)
        b.block(0,0,.45*h,.07*h,.07*h,.012*h,mast)
    else:
        if legs:
            for k in range(legs):
                p, q, e = _turned(0,0,k*2*pi/legs+.5,0,.15*h), _turned(0,0,k*2*pi/legs+.5,0,.6*r), .38*h
                b.tube((*p,0),(*q,e),1.1*r,tone,.55*r,n=6)
            lathe(b,0,0,[(.24*h,.8*r),(pod*h,.72*r)],tone,14)
        else:
            lathe(b,0,0,[(0,2.1*r),(.08*h,1.35*r),(.3*h,r),(pod*h,.72*r)],tone,14)
        lathe(b,0,0,[((pod-.02)*h,.72*r),((pod+.12)*h,.5*r)],tone,10)
        for k in range(pods):
            z = (pod-.13*k)*h
            if ball:
                lathe(b,0,0,[(z+.048*h*sin(i*pi/8),max(.001,.048*h*cos(i*pi/8))) for i in range(-4,5)],'zinc',16)
                lathe(b,0,0,[(z-.004*h,.0492*h),(z+.004*h,.0492*h)],'amber',16)
            else:
                lathe(b,0,0,[(z-.022*h,1.1*r),(z-.008*h,2.6*r),(z+.004*h,2.8*r)],tone,18)
                lathe(b,0,0,[(z+.004*h,2.7*r),(z+.018*h,2.7*r)],'amber',18)
                lathe(b,0,0,[(z+.018*h,2.9*r),(z+.026*h,2.8*r),(z+.036*h,1.3*r),(z+.036*h,.6*r)],tone,18)
        top = (pod+.12)*h
        n = 6
        for i in range(n):
            a, c = top+(h-top)*i/n, top+(h-top)*(i+1)/n
            b.vertical(0,0,a,c,.42*r*(1-i/n)+.1*r,(mast,'eee9e0')[i%2],.42*r*(1-(i+1)/n)+.1*r,n=6)
    for z in (h,.99*pod*h):
        b.block(0,-.5*r if z < h else 0,z,.012*h,.012*h,.012*h,_spark('ff4a30',9.))
    return b


def skyscraper(h, w, l=None, *, style='glass', crown='flat', tone=None, pitch=.24, storey=.3, lit=.34,
               podium=True):
    """An office or apartment tower with lit windows, w x l metres on plan.

    style   glass (curtain wall), stone (punched windows), ribbon, fins, slab (housing), round.
    crown   flat, mast, twin (two masts), pyramid, slope, steps, sail, ring (lit crown), notch.
    """
    b = city_parts()
    l = l or w
    look = dict(glass=dict(pane=(.9,.8),frame='6f8394',glass=('46647c','86a9c0')),
                stone=dict(pane=(.52,.62),frame='e9dfcd',glass=('26323e','8fa4b4')),
                ribbon=dict(pane=(1.1,.52),frame='d9d6cf',glass=('2c3e4e','8fa9ba')),
                fins=dict(pane=(.56,1.1),frame='d8d2c6',glass=('2b3b4a','87a2b5')),
                slab=dict(pane=(.6,.5),frame='f0ebe1',glass=('2a3743','8ea3b2')),
                round=dict(pane=(.88,.76),frame='8d9aa5',glass=('4a677e','90b0c4')))[style]
    base = dict(glass='74879a',stone='d8c6a8',ribbon='cfcac0',fins='cbc3b4',slab='dcd5c8',round='8b9aa8')[style]
    tone = tone or base
    wall = facade(tone,pitch,storey,lit=lit,**look)
    roof = _shade(tone,.7) if len(tone) == 6 else 'zinc'
    nx, ny = max(2,round(w/pitch)), max(2,round(l/pitch))
    w, l = nx*pitch, ny*pitch
    floors = max(4,round(h*{'mast':.82,'twin':.86,'pyramid':.82,'slope':.88,'sail':.9,'steps':.9,'ring':.94}
                         .get(crown,1.)/storey))
    top = floors*storey
    def prism(z0, z1, a, c, x=0., y=0.):
        for k,(p,q) in enumerate(((a,c),(c,a),(a,c),(c,a))):
            e = [_turned(x,y,k*pi/2,s*p/2,q/2) for s in (-1,1)]
            b.face([(*e[0],z0),(*e[1],z0),(*e[1],z1),(*e[0],z1)],wall)
        b.face([(x-a/2,y-c/2,z1),(x+a/2,y-c/2,z1),(x+a/2,y+c/2,z1),(x-a/2,y+c/2,z1)],roof)
    if style == 'round':
        n = 20
        circle = [(w/2*cos(k*2*pi/n),l/2*sin(k*2*pi/n)) for k in range(n)]
        for p,q in zip(circle,circle[1:]+circle[:1]):
            b.face([(*p,0),(*q,0),(*q,top),(*p,top)],wall)
        b.face([(*p,top) for p in circle],roof)
        lathe(b,0,0,[(top,.4*w),(top+.8*storey,.4*w)],roof,16)
    elif crown in ('slope','sail'):
        # One edge rises above the rest of the roof.
        z = [top,top,h,h] if crown == 'slope' else [top*.86,h,h,top*.86]
        corner = [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]
        for k in range(4):
            p, q, i = corner[k], corner[(k+1)%4], (k+1)%4
            b.face([(*p,0),(*q,0),(*q,z[i]),(*p,z[k])],wall)
        b.face([(*p,v) for p,v in zip(corner,z)],wall if crown == 'sail' else roof)
    elif crown == 'steps':
        prism(0,top*.72,w,l)
        prism(top*.72,top*.88,w-2*pitch,l-2*pitch)
        prism(top*.88,top,w-4*pitch if nx > 5 else w*.5,l-4*pitch if ny > 5 else l*.5)
    elif crown == 'notch':
        prism(0,top*.9,w,l)
        prism(top*.9,top,w/2,l,-w/4)
    else:
        prism(0,top,w,l)
        b.block(0,0,top+.35*storey,.55*w,.55*l,.7*storey,roof)
    if crown == 'pyramid':
        frieze(b,0,0,[(top,w*1.02,l*1.02),(h,.03*w,.03*l)],'zinc')
    elif crown == 'ring':
        lathe(b,0,0,[(top,.62*w),(h,.62*w)],'zinc',12)
        lathe(b,0,0,[(top+.3*(h-top),.63*w),(top+.7*(h-top),.63*w)],'honey',12)
    elif crown in ('mast','twin'):
        for x in ((0,) if crown == 'mast' else (-.25*w,.25*w)):
            b.vertical(x,0,top,h,.035*w,'e4e0d8',.012*w,n=5)
            b.block(x,0,h,.06*w,.06*w,.06*w,_spark('ff4a30',9.))
    if podium and style != 'slab':
        b.block(0,0,.6*storey,w*1.5,l*1.4,1.2*storey,'cbc2b4')
    b.lattice = pitch,storey,nx,ny
    return b


def chimney(h, *, r=None, tone='c9bdb0', bands='c2503a', lights=True, steam=0.):
    """A tall stack with red warning bands. bands=None leaves it plain. steam is the height of a plume."""
    b = city_parts()
    r = r or .035*h
    n = 10
    for i in range(n):
        s = [1-.42*(j/n)**.8 for j in (i,i+1)]
        paint = bands if bands and i >= n-4 and i%2 else tone if not bands or i < n-4 else 'f0ece4'
        lathe(b,0,0,[(h*i/n,r*s[0]),(h*(i+1)/n,r*s[1])],paint,10,caps=i==n-1)
    if lights:
        for z in (.985*h,.6*h):
            for a in (0,2.1,4.2):
                b.block(*_turned(0,0,a,0,r*.72 if z > .9*h else .86*r),z,.016*h,.016*h,.016*h,_spark('ff4a30',9.))
    b.plumes = [(.98*h,.6*r,steam)] if steam else []
    return b


def cooling_tower(h, *, tone='cfc9c1', steam=0.):
    """The waisted concrete shell of a power station, about .8 h wide. steam is the height of its plume."""
    b = city_parts()
    lathe(b,0,0,[(z*h,r*h) for z,r in ((.05,.4),(.2,.345),(.4,.285),(.6,.25),(.75,.243),(.9,.257),(1.,.275))],
          tone,24,caps=False)
    lathe(b,0,0,[(1.*h,.262*h),(.9*h,.245*h),(.8*h,.235*h)],'8b8782',24,caps=False)
    for k in range(18):
        a = k*pi/9
        b.tube((*_turned(0,0,a,0,.43*h),0),(*_turned(0,0,a+.1,0,.4*h),.055*h),.008*h,tone,n=4)
    b.plumes = [(.94*h,.25*h,steam)] if steam else []
    return b


def gasometer(h, *, tone='7d6a5f'):
    """A drum with ribs and galleries, about .6 h wide."""
    b = city_parts()
    r = .3*h
    lathe(b,0,0,[(0,r),(.9*h,r),(.95*h,.75*r),(.98*h,.1*r)],tone,24)
    for z in (.02,.22,.44,.66,.88):
        lathe(b,0,0,[(z*h,r*1.03),((z+.02)*h,r*1.03)],'a39687',24)
    for k in range(24):
        b.vertical(*_turned(0,0,k*pi/12,0,r),0,.9*h,.012*h,'a39687',n=4)
    return b


def headframe(h, *, tone='8f3b2c'):
    """The winding tower of a coal mine: two raking legs, an upright and its sheaves."""
    b = city_parts()
    for s in (-1,1):
        for x in (-.09,.09):
            b.tube((x*h,s*.05*h,0),(x*.8*h,s*.045*h,.9*h),.018*h,tone,n=4)
        b.tube((.62*h,s*.11*h,0),(.06*h,s*.05*h,.88*h),.024*h,tone,n=4)
        for z in (.72,.9):
            ring = [(.05*h+.1*h*cos(k*pi/7),s*.03*h,z*h+.1*h*sin(k*pi/7)) for k in range(14)]
            for p,q in zip(ring,ring[1:]+ring[:1]):
                b.tube(p,q,.009*h,'iron',n=3)
            for k in range(0,14,2):
                b.tube((.05*h,s*.03*h,z*h),ring[k],.004*h,'iron',n=3)
    for z in (.2,.42,.62,.82):
        b.block(0,0,z*h,.2*h,.12*h,.016*h,tone)
    b.block(-.05*h,0,.12*h,.34*h,.3*h,.24*h,'brick')
    return b


def gantry(h, w=None, *, tone='3f7d5c', trolley='c9402f'):
    """A shipyard portal crane that spans w metres. Gdańsk green, or yellow for Kiel."""
    b = city_parts()
    w = w or 1.25*h
    for s in (-1,1):
        for y in (-1,1):
            b.tube((s*w/2,y*.13*h,0),(s*w*.47,y*.03*h,.86*h),.026*h,tone,n=4)
        b.block(s*w/2,0,.03*h,.07*h,.34*h,.05*h,tone)
    b.block(0,0,.92*h,w*1.24,.09*h,.12*h,tone)
    b.block(.2*w,0,.84*h,.12*h,.14*h,.06*h,trolley)
    b.block(-.3*w,0,1.*h,.14*h,.1*h,.08*h,trolley)
    for u in (-.15,.2):
        b.tube((u*w,0,.86*h),(u*w,0,.45*h),.004*h,'iron',n=3)
    for u in (-.62,.62):
        b.block(u*w,0,h,*([.03*h]*3),_spark('ff4a30',9.))
    return b


def crane(h, kind='harbour', *, tone='3c6e8f', raised=False):
    """kind: harbour (container bridge over the quay), slewing (old level-luffing), tower (building site)."""
    b = city_parts()
    if kind == 'harbour':
        for x in (-.16,.16):
            for y in (-.13,.13):
                b.vertical(x*h,y*h,0,.62*h,.02*h,tone,n=4)
            b.block(x*h,0,.3*h,.03*h,.3*h,.03*h,tone)
        for y in (-.13,.13):
            b.block(0,y*h,.6*h,.36*h,.03*h,.04*h,tone)
        end = (.34*h,1.0*h) if raised else (.95*h,.62*h)
        b.tube((-.62*h,0,.62*h),(.18*h,0,.62*h),.026*h,tone,n=4)
        b.tube((.18*h,0,.62*h),(end[0],0,end[1]),.022*h,tone,n=4)
        b.tube((.16*h,0,.62*h),(.06*h,0,h),.018*h,tone,n=4)
        b.tube((-.16*h,0,.62*h),(.06*h,0,h),.014*h,tone,n=4)
        for p in ((end[0]*.95,end[1]),(.5*h,.8*h) if raised else (.55*h,.62*h),(-.6*h,.62*h)):
            b.tube((.06*h,0,h),(p[0],0,p[1]),.005*h,tone,n=3)
        b.block(-.34*h,0,.67*h,.2*h,.1*h,.08*h,'e9e4da')
        tip = .06*h,0,h
    elif kind == 'slewing':
        for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
            b.tube((x*.12*h,y*.12*h,0),(x*.07*h,y*.07*h,.34*h),.018*h,tone,n=4)
        b.block(0,0,.36*h,.18*h,.18*h,.04*h,tone)
        b.block(-.03*h,0,.47*h,.2*h,.13*h,.18*h,tone)
        b.block(.06*h,-.05*h,.46*h,.05*h,.05*h,.08*h,'cool')
        for y in (-.04,.04):
            b.tube((.05*h,y*h,.52*h),(.52*h,0,.97*h),.012*h,tone,n=4)
            b.tube((-.05*h,y*h,.56*h),(-.02*h,0,.8*h),.012*h,tone,n=4)
        b.tube((-.02*h,0,.8*h),(.5*h,0,.95*h),.007*h,tone,n=3)
        b.tube((.52*h,0,.97*h),(.52*h,0,.4*h),.003*h,'iron',n=3)
        tip = .52*h,0,h
    else:
        b.vertical(0,0,0,.95*h,.018*h,tone,n=4)
        b.tube((-.28*h,0,.88*h),(.72*h,0,.88*h),.014*h,tone,n=4)
        b.block(-.25*h,0,.85*h,.08*h,.05*h,.08*h,'8d8a86')
        for x in (-.26,.4,.66):
            b.tube((0,0,h),(x*h,0,.89*h),.004*h,tone,n=3)
        b.tube((0,0,.86*h),(0,0,h),.012*h,tone,n=4)
        b.tube((.5*h,0,.88*h),(.5*h,0,.5*h),.003*h,'iron',n=3)
        tip = 0,0,h
    b.block(*tip,*([.017*h]*3),_spark('ff4a30',9.))
    return b


def turbine(h, *, angle=.4, tone='eceae4'):
    """A wind turbine, h to the upper tip. The rotor stands still and faces -y."""
    b = city_parts()
    hub, r = .66*h, .34*h
    b.vertical(0,0,0,hub,.017*h,tone,.01*h,n=8)
    b.block(0,.01*h,hub,.026*h,.075*h,.028*h,tone)
    y = -.035*h
    lathe(b,0,0,[(hub-.012*h,.004*h),(hub,.014*h),(hub+.012*h,.004*h)],tone,6)
    for k in range(3):
        a = angle+k*2*pi/3
        c, s = cos(a), sin(a)
        def at(t, u):
            return r*t*c-u*s, y, hub+r*t*s+u*c
        ring = [at(.03,-.007*h),at(.2,-.013*h),at(1.,-.002*h),at(1.,.002*h),at(.2,.009*h),at(.03,.007*h)]
        b.face(ring,tone)
        b.face([(x,.004*h+v,z) for x,v,z in reversed(ring)],tone)
    b.block(0,.04*h,hub+.022*h,*([.014*h]*3),_spark('ff4a30',9.))
    return b


def windmill(h, *, wall='6f4a35', cap='3f5a4c'):
    """A Dutch smock mill with sails, on a brick base."""
    b = city_parts()
    lathe(b,0,0,[(0,.2*h),(.2*h,.185*h)],'brick',8,pi/8)
    lathe(b,0,0,[(.2*h,.26*h),(.215*h,.26*h)],'joinery',12)
    lathe(b,0,0,[(.215*h,.175*h),(.62*h,.1*h)],wall,8,pi/8)
    lathe(b,0,0,[(.62*h,.115*h),(.68*h,.11*h),(.74*h,.05*h),(.76*h,.01*h)],cap,10)
    y, z = -.15*h, .67*h
    b.tube((0,0,z),(0,y,z),.014*h,'iron',n=5)
    for k in range(4):
        a = .5+k*pi/2
        c, s = cos(a), sin(a)
        def at(t, u):
            return t*c-u*s, y, z+t*s+u*c
        b.tube(at(0,0),at(.4*h,0),.006*h,'joinery',n=4)
        b.face([at(.07*h,.004*h),at(.4*h,.004*h),at(.4*h,.06*h),at(.07*h,.06*h)],'linen')
        b.face([at(.07*h,.06*h),at(.4*h,.06*h),at(.4*h,.004*h),at(.07*h,.004*h)],'linen')
    return b


def lighthouse(h, *, wall='f1ece2', bands='c2412f', lamp_tone='ffdf9a'):
    b = city_parts()
    n = 6
    for i in range(n):
        s = [.1*h*(1-.42*j/n) for j in (i,i+1)]
        lathe(b,0,0,[(.8*h*i/n,s[0]),(.8*h*(i+1)/n,s[1])],bands if bands and i%2 else wall,12,caps=False)
    lathe(b,0,0,[(.8*h,.085*h),(.82*h,.085*h)],'iron',12)
    lathe(b,0,0,[(.82*h,.045*h),(.92*h,.045*h)],_spark(lamp_tone,14.),10)
    lathe(b,0,0,[(.92*h,.06*h),(.97*h,.03*h),(h,.004*h)],bands or 'copper',10)
    return b


def ferris_wheel(h, *, tone='f0ece6', cabins='d9573f', spokes=16):
    """An observation wheel that faces -y."""
    b = city_parts()
    r, z = .45*h, .53*h
    for y in (-.04*h,.04*h):
        ring = [(r*cos(k*pi/spokes),y,z+r*sin(k*pi/spokes)) for k in range(2*spokes)]
        for p,q in zip(ring,ring[1:]+ring[:1]):
            b.tube(p,q,.007*h,tone,n=4)
        for k in range(0,2*spokes,2):
            b.tube((0,y,z),ring[k],.0025*h,tone,n=3)
        for s in (-1,1):
            b.tube((s*.22*h,1.7*y,0),(0,y,z),.013*h,tone,n=5)
    for k in range(spokes):
        a = (k+.5)*2*pi/spokes
        x, v = (r+.012*h)*cos(a), z+(r+.012*h)*sin(a)
        b.block(x,0,v-.012*h,.034*h,.05*h,.034*h,cabins)
        b.block(x*.985,-.045*h,z+(v-z)*.985,*([.014*h]*3),_spark('ffd08a',7.))
    b.tube((0,-.07*h,z),(0,.07*h,z),.022*h,tone,n=8)
    return b


def stadium(w, l=None, h=None, *, tone='e4e0d8', roof='f1eee8', masts=4, glow='honey'):
    """An oval arena, w x l metres. masts adds floodlight poles or roof pylons."""
    b = city_parts()
    l, h = l or .8*w, h or .2*w
    n = 28
    def oval(s, z):
        return [(s*w/2*cos(k*2*pi/n),s*l/2*sin(k*2*pi/n),z) for k in range(n)]
    rings(b,[oval(.9,0),oval(1.,.62*h)],tone,False)
    rings(b,[oval(1.002,.62*h),oval(1.01,.78*h)],glow,False)
    rings(b,[oval(1.05,.78*h),oval(1.06,.84*h),oval(.9,h),oval(.56,.88*h)],roof,False)
    rings(b,[oval(.56,.86*h),oval(.9,.7*h),oval(.6,.2*h)],'8a8f96',False)
    b.face([(x,y,.2*h) for x,y,_ in oval(.6,0)],'5f7f45')
    for k in range(masts):
        a = pi/4+k*2*pi/masts
        x, y = .53*w*cos(a), .53*l*sin(a)
        b.vertical(x,y,0,1.9*h,.02*h,'d8d4cc',n=5)
        b.block(x*.98,y*.98,1.9*h,.26*h,.1*h,.16*h,_spark('fff0d0',7.))
    return b


def bridge(length, h, kind='arch', *, width=None, tone='8f9aa2', stone='b3a38d', deck=.35, spans=None,
           pylon=None, lights=True):
    """A bridge along the x axis with its water line at z=0 and its highest point at h.

    kind   arch (steel bow over the deck), stone (row of masonry arches), suspension,
           stayed (one pylon per span in fan form), truss, beam.
    deck   height of the roadway as a share of h. spans is the number of main openings.
    pylon  colour of the towers of a hanging bridge, when they are of stone.
    """
    b = city_parts()
    w = width or .05*length
    road = deck*h
    t = .035*h
    n = max(8,round(length/(.4*h)))
    def lane(finish='6b6a6c'):
        b.block(0,0,road-t,length,w,2*t,tone if kind != 'stone' else stone)
        b.block(0,0,road+.02*h,length,.8*w,.04*h,finish)
    def cable(points, r):
        for p,q in zip(points,points[1:]):
            b.tube(p,q,r,tone,n=4)
    if kind == 'arch':
        lane()
        spans = spans or 1
        for i in range(spans):
            span = .8*length/spans
            c = (i-(spans-1)/2)*span*1.03
            for y in (-w/2,w/2):
                bow = [(c+span*(u/12-.5),y,road+(h-road)*(1-(2*u/12-1)**2)) for u in range(13)]
                cable(bow,.03*h)
                for p in bow[1:-1]:
                    b.tube((p[0],y,road),p,.006*h,tone,n=3)
            for u in (4,6,8):
                b.tube(*[(c+span*(u/12-.5),y,road+(h-road)*(1-(2*u/12-1)**2)) for y in (-w/2,w/2)],.012*h,tone,n=4)
        for x in [(i-spans/2)*.8*length/spans*1.03 for i in range(spans+1)]:
            b.block(x,0,(road-2*t)/2,.05*length/spans,1.1*w,road-2*t,stone)
    elif kind == 'stone':
        spans = spans or max(3,round(length/(1.8*h)))
        road = h*.92
        pitch = length/spans
        pier, rise = .16*pitch, .78*road
        for y,flip in ((-w/2,False),(w/2,True)):
            for i in range(spans):
                x = (i-(spans-1)/2)*pitch
                r = pitch/2-pier/2
                curve = [(x+r*cos(pi-k*pi/8),max(0,rise-r*1.0 if r < rise else 0)+min(r,rise)*sin(k*pi/8)) for k in range(9)]
                wall = [(x-pitch/2,0),(x-r,0)]
                for face in ([(x-pitch/2,0),(x-r,0),curve[0],*curve[1:5],(x,road),(x-pitch/2,road)],
                             [(x+r,0),(x+pitch/2,0),(x+pitch/2,road),(x,road),*curve[4:]]):
                    ring = [(u,y,z) for u,z in face]
                    b.face(ring[::-1] if flip else ring,stone)
        for i in range(spans+1):
            x = (i-spans/2)*pitch
            lathe(b,x,-w/2,[(0,.62*pier),(.55*road,.5*pier),(.7*road,.05*pier)],stone,6)
        for i in range(spans):
            x, r = (i-(spans-1)/2)*pitch, pitch/2-pier/2
            pts = [(x+r*cos(k*pi/8),max(0,rise-r if r < rise else 0)+min(r,rise)*sin(k*pi/8)) for k in range(9)]
            for (p,q),(s,v) in zip(pts,pts[1:]):
                b.face([(p,-w/2,q),(p,w/2,q),(s,w/2,v),(s,-w/2,v)],stone)
        b.face([(-length/2,-w/2,road),(length/2,-w/2,road),(length/2,w/2,road),(-length/2,w/2,road)],'8d8781')
        for y in (-w/2,w/2):
            b.block(0,y,h*.96,length,.05*w,.08*h,stone)
    elif kind == 'suspension':
        lane()
        spans = 2
        a = .31*length
        for x in (-a,a):
            for y in (-w/2,w/2):
                if pylon:
                    b.block(x,y,h/2,.13*h,.1*h,h,pylon)
                else:
                    b.tube((x,y,0),(x,y,h),.03*h,tone,n=6)
            for z in (.55*h,.78*h,.97*h):
                b.block(x,0,z,*((.1*h,w,.09*h,pylon) if pylon else (.03*h,w,.04*h,tone)))
        for y in (-w/2,w/2):
            main = [(a*(u/8-1),y,road+.06*h+(h-road-.06*h)*(u/8-1)**2) for u in range(17)]
            cable(main,.012*h)
            for s in (-1,1):
                b.tube((s*a,y,h),(s*length/2,y,road),.012*h,tone,n=4)
            for p in main[1:-1]:
                b.tube((p[0],y,road),p,.004*h,tone,n=3)
    elif kind == 'stayed':
        lane()
        spans = spans or 1
        for x in [(i-(spans-1)/2)*length/spans for i in range(spans)]:
            for y in (-w/2,w/2):
                b.tube((x,y*1.1,0),(x,.12*y,h),.03*h,tone,.02*h,n=5)
            reach = .46*length/spans
            for k in range(1,8):
                for s in (-1,1):
                    for y in (-w/2,w/2):
                        b.tube((x,.2*y,h*(.62+.05*k)),(x+s*reach*k/7,y,road),.0045*h,'e8e4dc',n=3)
    elif kind == 'truss':
        lane()
        spans = spans or 3
        span = length/spans
        for i in range(spans):
            c = (i-(spans-1)/2)*span
            m = 8
            for y in (-w/2,w/2):
                low = [(c+span*(k/m-.5),y,road) for k in range(m+1)]
                high = [(c+span*(k/m-.5),y,h if 0 < k < m else road) for k in range(m+1)]
                cable(low,.018*h)
                cable(high,.022*h)
                for k in range(1,m):
                    b.tube(low[k],high[k],.01*h,tone,n=3)
                    b.tube(low[k],high[k+1] if k < m/2 else high[k-1],.01*h,tone,n=3)
        for i in range(spans+1):
            b.block((i-spans/2)*span*.99,0,(road-2*t)/2,.03*length,1.1*w,road-2*t,stone)
    else:
        lane()
        spans = spans or 4
        for i in range(1,spans):
            b.block((i-spans/2)*length/spans,0,(road-2*t)/2,.02*length,.8*w,road-2*t,stone)
    if lights:
        z = (road if kind != 'stone' else h)+.1*h
        for i in range(n+1):
            for y in (-w/2,w/2):
                x = (i/n-.5)*length*.98
                b.block(x,y,z,*([.012*h+.004*length/n]*3),_spark('ffc27a',7.))
                b.face([(x-.004*h,y,z-.1*h),(x+.004*h,y,z-.1*h),(x+.004*h,y,z),(x-.004*h,y,z)],'iron')
    return b


def ship(length, kind='cargo', *, hull='7a2f2a', tone='f0ece4'):
    """A ship along the x axis, its bow towards +x and the water line at z=0.

    kind  cargo, container, ferry, cruise, tug, or sail for a small yacht.
    """
    b = city_parts()
    l = length
    w, h = l*dict(cargo=.15,container=.15,ferry=.2,cruise=.14,tug=.34,sail=.26)[kind], l*dict(
        cargo=.07,container=.07,ferry=.09,cruise=.07,tug=.12,sail=.08)[kind]
    plan = ((-.5,-.42),(.28,-.5),(.44,-.24),(.5,0),(.44,.24),(.28,.5),(-.5,.42))
    rings(b,[[(x*l*s,y*w*s,z) for x,y in plan] for z,s in ((-.3*h,.9),(.15*h,.94),(h,1.))],hull if kind != 'sail' else tone)
    def deck(x, z, a, q, t, mat=tone):
        b.block(x*l,0,z+t*l/2,a*l,q*w,t*l,mat)
        return z+t*l
    def windows(x, z, a, q):
        for s in (-1,1):
            b.block(x*l,s*q*w/2,z,a*l*.94,.012*w,.013*l,'honey')
    if kind == 'sail':
        m = 1.25*l
        b.vertical(.06*l,0,h,m,.008*l,'e9e4da',n=4)
        for s in (0,1):
            sheet = [(.05*l,0,h+.1*l),(.05*l,0,.97*m),(-.44*l,.05*l,h+.12*l)] if not s else [
                (.09*l,0,.86*m),(.47*l,0,h+.02*l),(.1*l,-.05*l,h+.08*l)]
            b.face(sheet,'f7f3ea')
            b.face([(x,y+.002*l,z) for x,y,z in reversed(sheet)],'f7f3ea')
    elif kind == 'container':
        rng = Random(round(l*50))
        for i in range(8):
            x = -.24+i*.078
            for j in range(rng.randint(2,4)):
                deck(x,h+j*.026*l,.072,.9,.026,rng.choice(('b5502f','3f6d8a','c9a23c','5f7f57','8d8a86','a23a35')))
        z = deck(-.36,h,.07,.86,.15)
        windows(-.36,z-.02*l,.07,.86)
        deck(-.43,h,.04,.3,.17,'3a5b78')
    elif kind == 'cargo':
        deck(.02,h,.6,.72,.02,'6e4a3e')
        for x in (-.15,.1,.33):
            b.tube((x*l,0,h),(x*l,0,h+.14*l),.008*l,'c9a23c',n=4)
            b.tube((x*l,0,h+.04*l),((x+.1)*l,0,h+.12*l),.006*l,'c9a23c',n=4)
        z = deck(-.38,h,.12,.84,.1)
        windows(-.38,z-.02*l,.12,.84)
        deck(-.41,z,.04,.3,.06,'c2503a')
    elif kind == 'tug':
        z = deck(.05,h,.42,.62,.12)
        windows(.05,z-.03*l,.42,.62)
        z = deck(.1,z,.22,.5,.12)
        windows(.1,z-.04*l,.22,.5)
        b.vertical(-.12*l,0,h,h+.4*l,.045*l,'c2503a',n=6)
    else:
        n = 4 if kind == 'cruise' else 3
        z = h
        for k in range(n):
            a = .84-.09*k
            z = deck(-.05-.01*k,z,a,.9-.06*k,.032)
            windows(-.05-.01*k,z-.016*l,a,.9-.06*k)
        b.vertical(-.24*l,0,z,z+.09*l,.034*l,'c2503a' if kind == 'ferry' else '3a5b78',.028*l,n=8)
        b.vertical(.22*l,0,z,z+.08*l,.006*l,tone,n=4)
    b.block(.49*l,0,h+.02*l,*([.012*l]*3),_spark('ffe2b0',6.))
    return b
