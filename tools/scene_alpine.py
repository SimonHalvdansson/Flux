"""The alpine meadow and, behind the solar terrace, the Bernese Oberland drawn from memory.

hillside.py builds the house, the wood and the ridge with its two turbines and runs this script at its
end. The camera looks south (bearing about 170 degrees) across a lake at the foot of the Eiger, the Mönch
and the Jungfrau, so the evening sun goes down on the right. Lake, village, viaduct and mountains are all
painted on the sky: their names begin with "Valley • " and they cost nothing in the app.

Places are given as they appear in the picture: u and v are frame metres to the right of its middle and
above it. Both layouts share the camera, so they see the same picture through different windows.
"""
from random import Random

import numpy as np
import backdrop as bd
from city_kit import city_parts
from civic import rings


def roe_deer(x,d,turn,scale,young=False):
    """A doe watching the path, or her spotted fawn. Each leg meets the sloping ground."""
    parts = city_parts()
    angle = radians(turn)
    c,s = cos(angle),sin(angle)
    z = soil(x,d)+.027
    fur = 'Reh • cinnamon' if young else 'Reh • chestnut'
    cream,hoof,dark = 'Reh • cream','Reh • hoof','Reh • umber'

    def loins(rows,m,n=10):
        rings(parts,[[(u,v+w*cos(j*2*pi/n),h+b*sin(j*2*pi/n)) for j in range(n)]
                     for u,v,h,w,b in rows],m)

    def oval(u,v,h,a,b,e,m,n=8):
        loins([(u+a*sin(t),v,h,b*cos(t),e*cos(t)) for t in (-1.36,-.713,0.,.713,1.36)],m,n)

    # High round haunches, tucked belly, a deeper chest.
    loins([(-.535,0,.746,.055,.072),(-.452,0,.739,.148,.154),
           (-.317,0,.741,.171,.18),(-.102,0,.703,.145,.152),
           (.069,0,.691,.157,.177),(.241,0,.691,.16,.196),
           (.354,0,.698,.124,.164),(.43,0,.718,.061,.095)],fur,12)
    oval(-.498,0,.721,.063,.109,.118,cream)
    for side in (-1,1):
        for hind in (True,False):
            u = -.34 if hind else .274
            toe = u+(-.025+.079*side if hind else .029+.066*side)
            v = .104*side
            h = (soil(x+scale*(toe*c-v*s),d+scale*(toe*s+v*c))-z-.021)/scale
            if hind:
                oval(u,.081*side,.646,.139,.093,.186,fur)
                knee = (-.225,v,.505)
                hock = (toe-.055,v,.288+.33*h)
            else:
                knee = (.217,v,.471)
                hock = (toe+.012,v,.301+.39*h)
            heel = (toe-.031,v,h+.086)
            parts.tube((u,.078*side,.743),knee,.095 if hind else .074,fur,.057,7)
            parts.tube(knee,hock,.058,fur,.031,6)
            parts.tube(hock,heel,.029,dark,.019,6)
            parts.tube(heel,(toe,v,h+.04),.022,fur,.03,5)
            parts.tube((toe,v,h+.062),(toe+.024,v,h),.026,hoof,.046,6)
        if young:
            for j in range(7):
                u = -.37+j*.105
                a = .811+.023*cos(7*u)-.047*(u+.41)
                oval(u,side*.119,a,.032,.022,.024,cream,5)
                if j<6:
                    oval(u+.053,side*.149,a-.083,.028,.019,.021,cream,5)

    # The fawn stretches forward. Its mother's head turns independently of the shoulders.
    neck = (.55,0,.944) if young else (.479,0,1.14)
    parts.tube((.245,0,.71),neck,.158,fur,.074,10)
    parts.tube((.376,0,.733),(neck[0]+.057,0,neck[2]-.043),.072,cream,.037,8)
    twist = radians(29 if young else -34)
    def head(u,v,h):
        return neck[0]+u*cos(twist)-v*sin(twist),u*sin(twist)+v*cos(twist),neck[2]+h
    rows = [(-.092,.034,.045,.049),(-.029,.039,.101,.112),(.047,.036,.099,.108),
            (.127,.011,.069,.076),(.206,-.017,.051,.05),(.237,-.034,.044,.036)]
    rings(parts,[[head(u,w*cos(j*pi/5),h+b*sin(j*pi/5)) for j in range(10)]
                 for u,h,w,b in rows],fur)
    parts.tube(head(.108,0,-.036),head(.231,0,-.066),.041,cream,.026,8)
    oval(*head(.236,0,-.018),.033,.046,.031,hoof)
    for side in (-1,1):
        oval(*head(.085,.087*side,.065),.021,.019,.023,hoof)
        oval(*head(.092,.099*side,.071),.007,.007,.007,cream,n=4)
        ear = [head(u,side*v,h) for u,v,h in
               [(-.014,.049,.116),(-.027,.044,.217),(-.09,.149,.335),
                (-.091,.188,.233),(-.044,.11,.103),(.011,.118,.216),(-.086,.106,.21)]]
        faces = []
        for j in range(5):
            a,b = (j,(j+1)%5) if side==-1 else ((j+1)%5,j)
            faces.extend(((a,b,5),(b,a,6)))
        parts.add(ear,faces,fur)
        parts.tube(head(.003,.067*side,.141),head(-.06,.153*side,.287),.031,cream,.013,6)
    animal = parts.draw('Rehkitz' if young else 'Reh',x,d,z,angle)
    animal.scale = (scale,)*3
    for face in animal.data.polygons:
        if len(face.vertices)==4:
            face.use_smooth = True


group('06  •  Am Waldrand')
surface('Reh • chestnut','c6672d',.77,texture=('8e4724',(7.,7.,8.),.018))
surface('Reh • cinnamon','db8845',.79)
surface('Reh • umber','6b3924',.82)
surface('Reh • cream','ffe4b3',.76)
surface('Reh • hoof','261819',.58)
roe_deer(-3.577,-15.586,3,1.42)
roe_deer(-1.427,-16.44,182,.964,young=True)
# Low brass cowls along the meadow side. Keep their pools off the stone treads.
for i,d in enumerate((-11.71,-19.37,-23.41)):
    x = walk(d)-1.81
    p = ground(x,d)
    rod(p-up*.12,p+up*.684,.036,'Warm oak',.031,8)
    rod(p+up*.659,p+up*.718,.128,'Brass',.102,10)
    rod(p+up*.71,p+up*.938,.093,'Strip',.124,10)
    rod(p+up*.931,p+up*1.041,.182,'Brass',.049,10)
    lamp('Meadow • pool',p+xyz(-.191,-.14,.82),6.3,.21,'ffca81')
    if i==1:
        lamp('Meadow • path spill',p+xyz(-.04,.46,1.19),17,.51,'ffcd93',ground(-3.37,-15.54,1.11))
lamp('Meadow • from the terrace',ground(-4.61,-14.4,2.01),13,.74,'ffd6a2',ground(-3.57,-15.54,1.12))

# The ridges cut from paper make room for the real thing.
for k in range(5):
    bpy.data.objects.remove(sc.objects[f'Valley {k}'])

group('13  •  Hochalpen')
bd.air(dawn='c3a3b4', day='a5c1e0', evening='b79fb6', dusk='75648c', night='22335f')
lens = bd.Lens()
draw = Random(3970)

# By day the low sky is almost white. Blue air behind the peaks lets the snow stand out.
heaven = next(n for n in material('Sky gradient').node_tree.nodes if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 4)
for stop, blue, power in ((0, 'b4d6f4', 1.25), (1, 'aed2f5', 1.25), (2, '82b4f5', 1.36)):
    key(heaven.color_ramp.elements[stop], 'color', color(blue, power), frames['day'])


def at(u, v, d):
    """The point at depth d that appears at u and v."""
    x, z = lens.at(u, .5-v/lens.rise, d)
    return x, d, z


def height_in_picture(point):
    return (.5-lens.see(*point)[1])*lens.rise


def tone(h):
    return np.array(color(h)[:3])


def blend(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a*(1-t)+b*t


def follow(points, soft=0.):
    """A line through the points, with its corners rounded by `soft`."""
    p, q = zip(*points)
    return lambda u: (np.interp(u-soft, p, q)+np.interp(u, p, q)+np.interp(u+soft, p, q))/3


def bump(U, W, u, w, wide, deep):
    return np.exp(-((U-u)/wide)**2-((W-w)/deep)**2)


# --- Painted slopes ---------------------------------------------------------------------------------------

# Beam and skylight on the snow. Orange light and blue shade let it glow.
GLOW = dict(evening=(('ff8a42', 2.6), ('97a5ea', .46)), dawn=(('ffab8c', 1.5), ('a9b1e4', .56)),
            day=(('fff0d6', 2.05), ('9dc2fb', .62)))


class Relief:
    """A finished slope. w runs from its back edge towards the viewer."""
    def __init__(self, us, ws, V, D):
        self.us, self.ws, self.V, self.D = us, ws, V, D

    def value(self, a, u, w):
        i = min(len(self.us)-1.001, max(0., float(np.interp(u, self.us, np.arange(len(self.us))))))
        j = min(len(self.ws)-1.001, max(0., float(np.interp(w, self.ws, np.arange(len(self.ws))))))
        k, m = int(i), int(j)
        i, j = i-k, j-m
        return float((1-i)*((1-j)*a[k, m]+j*a[k, m+1])+i*((1-j)*a[k+1, m]+j*a[k+1, m+1]))

    def seen(self, u, w):
        """Height in the picture, and the depth."""
        return self.value(self.V, u, w), self.value(self.D, u, w)

    def on(self, u, w):
        v, d = self.seen(u, w)
        return at(u, v, d)

    def spot(self, u, v):
        """The nearest point of the slope that appears at u and v."""
        i = int(np.clip(round(float(np.interp(u, self.us, np.arange(len(self.us))))), 0, len(self.us)-1))
        row = self.V[i, ::-1]
        k = int(np.argmax(row >= v)) if row.max() >= v else int(row.argmax())
        return self.on(u, float(self.ws[::-1][k]))

    def skyline(self, u):
        return np.interp(u, self.us, self.V.max(axis=1))


def grid(width, wide_, deep, tall):
    us, ws = np.linspace(-width, width, wide_+1), np.linspace(0., deep, tall+1)
    return (us, ws, *np.meshgrid(us, ws, indexing='ij'))


def arete(H, U, W, line, steep, *, run=.45, ease=1.1, near=None):
    """Raise a ridge along points (u, w, height). Its flanks are steep at the top and run out below."""
    for (a, p, h), (b, q, g) in zip(line, line[1:]):
        t = np.clip(((U-a)*(b-a)+(W-p)*(q-p))/max(1e-9, (b-a)**2+(q-p)**2), 0, 1)
        off = np.hypot(U-a-t*(b-a), W-p-t*(q-p))
        np.maximum(H, h+(g-h)*t-run*off-(steep-run)*ease*(1-np.exp(-off/ease)), out=H)
        if near is not None:
            np.minimum(near, off, out=near)


def furrow(H, U, W, us, ws, seed, depth, tiles=(.6, 1.3, 2.7), pull=1.3):
    """Gullies that follow the fall of the slope, finer ones on the flanks of the coarse ones."""
    gu, gw = np.gradient(H, us, ws)
    cut, cu, cw = 0*H, 0*H, 0*H
    for k, tile in enumerate(tiles):
        h, a, b = bd._gullies(U*tile+3.7*k, W*tile, -pull*gu-cu, -pull*gw-cw, seed+17*k)
        cut = cut+depth*(h-.5)/tile
        cu, cw, depth = cu+a*depth*1.2, cw+b*depth*1.2, depth*.74
    return cut


def lit(mat, share):
    """Give the kit's painted material this share of GLOW. Its two unlinked scales are beam and skylight."""
    beam, fill = [n for n in mat.node_tree.nodes if n.type == 'VECT_MATH' and n.operation == 'SCALE' and not n.inputs[0].is_linked]
    for frame, phase in moments:
        _, tint, power, dome, sky, _ = lighting[phase]
        usual = color(tint, power/pi), color(dome, sky)
        for scale, a, b in zip((beam, fill), usual, GLOW.get(phase, ())):
            key(scale.inputs[0], 'default_value', bd.mix(a, color(*b), share)[:3], frame)
    return mat


def paint(name, us, ws, R, tint, *, foot, tilt, d, deep, haze, sky=.1, mist=0., grain=(9., .14), down=3., behind=(), warm=1.):
    """A slope in the painted sky, lit by hand like the ranges of the kit.

    R holds heights in frame metres over a floor that climbs from foot(u) in front by `tilt` per metre.
    Faces behind its own crest or the slopes in `behind` are left out, apart from a strip for the last tab.
    """
    U, W = np.meshgrid(us, ws, indexing='ij')
    gu, gw = np.gradient(R, us, ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    du, dw = us[1]-us[0], ws[1]-ws[0]
    suns = bd._suns()
    suns['day'] = tuple(Vector((.78, .42, .62)).normalized())   # lower than over the house, for the relief
    light = [np.clip((-gu*suns[p][0]-gw*suns[p][1]+suns[p][2])/norm, 0, 1)*bd._shadow(R, du, dw, suns[p])
             for p in ('evening', 'dawn', 'day')]
    tall = R.max()
    hollow = bd._blur(R, max(2, round(.3/du)))-R
    open_ = np.clip(1-hollow/(.05*tall+.05)*.55, .45, 1.35)*(.72+.28/norm)
    V = foot(U)+tilt*(ws[-1]-W)+R
    D = d-deep*W/ws[-1]
    relief = Relief(us, ws, V, D)
    veil_ = np.clip(haze+mist*np.clip(1-R/(.55*tall), 0, 1)**1.5*(1-haze), 0, .97)
    # Carry the front edge on downwards, for the tabs that look behind the nearer things.
    V, D, open_, veil_ = (np.concatenate((a, a[:, -1:]-k), 1) for a, k in ((V, down), (D, .4), (open_, 0), (veil_, 0)))
    tint = np.concatenate((tint, tint[:, -1:]), 1)
    light = [np.concatenate((a, a[:, -1:]), 1) for a in light]
    c, s = lens.c, lens.s
    a = D-lens.d
    b = a*(V*c-focus*s)/(focus*c+V*s)
    X = lens.x+np.concatenate((U, U[:, -1:]), 1)*(a*c-b*s)/focus
    world = np.stack((C*X+S*D, -S*X+C*D, lens.z+b), -1)
    n, m = V.shape[1], V.shape[0]-1
    i, j = np.meshgrid(np.arange(m), np.arange(n-1), indexing='ij')
    k = (i*n+j).ravel()
    faces = np.stack((k, k+1, k+n+1, k+n), 1)
    hidden = np.maximum.accumulate(V[:, ::-1], 1)[:, ::-1]-.2
    if behind:
        nearer = np.max([q.skyline(us) for q in behind], axis=0)
        # From there this slope appears up to .6 m farther right and .3 m higher against them.
        nearer = np.min([np.interp(us+s, us, nearer) for s in np.linspace(0, .66, 12)], axis=0)
        hidden = np.maximum(hidden, nearer[:, None]-.34)
    faces = faces[(V > hidden).ravel()[faces].any(1)]
    used, faces = np.unique(faces, return_inverse=True)
    ob = mesh('Valley • '+name, world.reshape(-1, 3)[used].tolist(), faces.reshape(-1, 4).tolist(),
              lit(bd._painted(name, 0., sky, grain, '8f8a94'), warm), True)
    ones = np.ones(V.shape)
    for label, kind, slot, data in (('Sunlight', 'FLOAT_COLOR', 'color', np.stack((*light, ones), -1)),
                                    ('Tint', 'FLOAT_COLOR', 'color', np.concatenate((tint, ones[..., None]), -1)),
                                    ('Openness', 'FLOAT', 'value', open_), ('Mist', 'FLOAT', 'value', veil_)):
        data = data.reshape(V.size, -1)[used]
        ob.data.attributes.new(label, kind, 'POINT').data.foreach_set(slot, data.astype(np.float32).ravel())
    return relief


def high_alps(*nearer):
    """Eiger, Mönch and Jungfrau, with the Wetterhorn on the left and the Blüemlisalp on the right."""
    us, ws, U, W = grid(27., 1500, 6.4, 160)
    # Bend the axes a little, so that no ridge runs straight.
    A = U+.13*bd._fractal(U*.8, W*.8, 5, 3)
    B = W+.13*bd._fractal(U*.8+7, W*.8, 6, 3)
    H, near = np.full(U.shape, -2.), np.full(U.shape, 9.)
    crest = [(-27, 1.3, 2.6), (-24.5, 1.2, 3.1), (-22.5, 1.3, 2.5), (-20, 1.2, 2.9), (-17.6, 1.4, 3.45), (-15.6, 1.2, 2.7), (-13.6, 1.3, 2.8),
             (-11.7, 1.5, 3.3), (-10.2, 1.4, 2.5), (-8.6, 1.6, 1.6), (-7.4, 1.7, 1.12), (-6.5, 1.7, 1.05), (-5.8, 1.7, 1.35), (-5.1, 1.65, 1.85),
             (-4.4, 1.6, 2.4), (-3.85, 1.6, 2.9), (-3.35, 1.6, 3.5), (-3., 1.5, 3.1), (-2.6, 1.35, 2.85), (-2.1, 1.25, 2.72),
             (-1.6, 1.3, 3.25), (-1.2, 1.4, 3.68), (-.75, 1.4, 3.76), (-.35, 1.35, 3.42), (.05, 1.25, 2.95), (.55, 1.2, 2.72),
             (1.05, 1.25, 2.95), (1.5, 1.35, 3.45), (1.85, 1.5, 3.82), (2.25, 1.5, 3.98), (2.7, 1.45, 3.62), (3.2, 1.35, 3.42), (3.7, 1.3, 3.),
             (4.4, 1.2, 2.62), (5.1, 1.25, 2.85), (5.8, 1.3, 3.12), (6.4, 1.3, 3.22), (7., 1.3, 3.18), (7.6, 1.3, 2.92), (8.4, 1.2, 2.72),
             (9.2, 1.3, 3.05), (10., 1.4, 3.45), (10.8, 1.3, 3.1), (11.6, 1.4, 3.3), (12.6, 1.5, 3.8), (13.5, 1.4, 3.4), (14.6, 1.2, 2.9),
             (16., 1.3, 3.1), (18.4, 1.5, 3.6), (20.4, 1.2, 2.8), (22.6, 1.3, 3.2), (25., 1.2, 2.7), (27, 1.2, 2.9)]
    ribs = [[(-4.4, 1.6, 2.4), (-4.75, 2.6, 1.45), (-5., 3.8, .55)], [(-3., 1.5, 3.1), (-2.65, 2.5, 2.15), (-2.45, 3.6, 1.3), (-2.3, 4.8, .55)],
            [(-1.2, 1.4, 3.68), (-1.3, 2.5, 2.7), (-1.35, 3.7, 1.7), (-1.3, 5., .8)], [(-.35, 1.35, 3.42), (.1, 2.4, 2.3), (.35, 3.4, 1.4)],
            [(1.85, 1.5, 3.82), (1.45, 2.5, 2.85), (1.15, 3.6, 1.9), (1., 4.9, .9)], [(3.2, 1.35, 3.42), (3.35, 2.3, 2.7), (3.6, 3.3, 1.8), (3.75, 4.6, .9)],
            [(5.8, 1.3, 3.12), (5.5, 2.6, 2.), (5.2, 4., 1.)], [(7., 1.3, 3.18), (7.3, 2.6, 2.05), (7.3, 4., 1.)], [(10., 1.4, 3.45), (9.5, 2.7, 2.2), (9.5, 4.2, 1.1)],
            [(12.6, 1.5, 3.8), (12., 2.7, 2.6), (11.6, 4.2, 1.2)], [(12.6, 1.5, 3.8), (13.5, 2.7, 2.4), (13.9, 4.2, 1.1)],
            [(-11.7, 1.5, 3.3), (-11.1, 2.7, 2.2), (-10.6, 4., 1.)], [(-11.7, 1.5, 3.3), (-12.4, 2.6, 2.1), (-12.7, 4., 1.)],
            [(-17.6, 1.4, 3.45), (-17., 2.7, 2.3), (-16.8, 4.2, 1.1)], [(18.4, 1.5, 3.6), (18., 2.8, 2.3), (17.8, 4.2, 1.1)]]
    arete(H, A, B, crest, 1.9, near=near)
    for rib in ribs:
        arete(H, A, B, rib, 1.6, near=near)
    free = np.clip(near/.4, 0, 1)
    H += .06*bd._fractal(U*1.3, W*1.3, 11, 4)*(.4+.6*free)+furrow(H, U, W, us, ws, 31, .16, (.6, 1.3, 2.7, 5.1))*(.12+.88*free)
    gu, gw = np.gradient(H, us, ws)
    steep = np.sqrt(gu*gu+gw*gw)
    # The north face of the Eiger is too steep for snow, the Jungfrau is white all over.
    face, white = bump(U, W, -3.6, 2.3, .8, .75), np.exp(-((U-2.1)/1.3)**2)
    strata = np.clip(.5+.9*bd._fractal(U*.8, 5.2*H+.9*U, 41, 4), 0, 1)
    tint = blend(tone('8d8890'), tone('55536a'), strata+.5*np.exp(-((U+3.6)/.9)**2))
    tint = blend(tint, tone('4c5e4d'), (.85-H)/.35+.7*bd._fractal(U*1.4, W*1.4, 43, 4))
    lie = .5+(H-1.5)/.9+.7*bd._fractal(U*1.1, W*1.1, 47, 6, .58)-1.3*np.maximum(0, steep-1.2)-2.2*face+.45*white
    tint = blend(tint, tone('cdd0dc'), lie/.25)
    return paint('Hochalpen', us, ws, H, tint, foot=lambda u: 5.3+0*u, tilt=.07, d=372., deep=30., haze=.24, sky=.2, mist=.3, behind=nearer)


FALL = -1.5     # where a waterfall comes over the edge of the valley


def pre_alps(*nearer):
    """Green mountains on both sides of a deep valley with upright walls."""
    us, ws, U, W = grid(27., 1200, 5., 110)
    A = U+.1*bd._fractal(U*.9, W*.9, 15, 3)
    B = W+.1*bd._fractal(U*.9+7, W*.9, 16, 3)
    H, near = np.full(U.shape, -2.), np.full(U.shape, 9.)
    left = [(-27, 1., 2.2), (-25, 1., 2.7), (-22.5, 1.2, 1.7), (-20.4, 1.1, 2.1), (-18.6, 1., 2.85), (-16.9, 1.1, 1.95), (-15.3, 1.3, 1.35),
            (-13.7, 1.1, 1.85), (-12.2, 1., 2.45), (-10.8, 1.1, 1.75), (-9.6, 1.2, 1.45), (-8.6, 1.1, 1.7), (-7.2, 1.2, 1.4), (-6.4, 1.2, 1.3),
            (-5.4, 1.2, 1.5), (-4.4, 1.3, 1.85), (-3.7, 1.4, 1.7), (-2.9, 1.5, 1.78), (-2.3, 1.7, 1.55)]
    right = [(1.75, 1.8, 1.5), (2.3, 1.6, 1.75), (3.1, 1.6, 2.1), (3.85, 1.6, 2.68), (4.6, 1.5, 2.15), (5.5, 1.4, 1.75), (6.5, 1.3, 1.62),
             (7.5, 1.3, 1.85), (8.6, 1.3, 2.15), (9.8, 1.2, 2.45), (11.2, 1.3, 1.75), (12.5, 1.4, 1.35), (13.8, 1.2, 1.9), (15.4, 1.1, 2.75),
             (16.8, 1.2, 2.1), (18.2, 1.3, 1.45), (19.8, 1.1, 2.15), (21.5, 1., 2.7), (24., 1.2, 1.7), (27, 1.1, 2.4)]
    walls = [[(-2.3, 1.7, 1.55), (-1.6, 1.9, 1.47), (-1.27, 2.5, 1.4), (-1.42, 3.3, 1.12), (-1.8, 4.2, .7)],
             [(1.75, 1.8, 1.5), (1.35, 2., 1.3), (1.3, 2.7, 1.15), (1.5, 3.5, .85), (1.7, 4.3, .5)]]
    ribs = [[(3.85, 1.6, 2.68), (3.2, 2.5, 1.7), (2.8, 3.6, .8)], [(3.85, 1.6, 2.68), (4.3, 2.6, 1.6), (4.5, 3.8, .7)],
            [(-4.4, 1.3, 1.85), (-4.2, 2.5, 1.2), (-4.2, 3.8, .5)], [(7.5, 1.3, 1.85), (7.2, 2.6, 1.2), (7., 3.8, .5)],
            [(-7.2, 1.2, 1.4), (-7., 2.6, .9), (-6.8, 3.8, .4)]]
    for u, w, h in (left[1], left[4], left[8], left[11], right[9], right[13], right[17]):
        ribs += [[(u, w, h), (u-.7*s, 2.4, .62*h), (u-1.05*s, 3.8, .26*h)] for s in (-1, 1)]
    for line in (left, right):
        arete(H, A, B, line, 1.5, run=.4, near=near)
    for line in walls:
        arete(H, A, B, line, 3.6, run=.5, ease=.42, near=near)
    for line in ribs:
        arete(H, A, B, line, 1.3, run=.4, near=near)
    H = np.maximum(H, 0)
    free = np.clip(near/.4, 0, 1)
    H += .06*bd._fractal(U*1.5, W*1.5, 13, 4)+furrow(H, U, W, us, ws, 37, .1)*(.1+.9*free)*np.clip(H, 0, 1)
    gu, gw = np.gradient(H, us, ws)
    steep = np.sqrt(gu*gu+gw*gw)
    rock = blend(tone('8f8a8a'), tone('5d5a66'), np.clip(.5+.9*bd._fractal(U*.8, 6.*H+.9*U, 41, 4), 0, 1))
    grass = blend(tone('667a3c'), tone('86884c'), .5+bd._fractal(U*.9, W*.9, 45, 3))
    wood = blend(tone('1f3a2c'), tone('2d4a33'), .5+bd._fractal(U*2.9, W*2.9, 46, 3))
    trees = (1.32-H+.55*bd._fractal(U*1.1, W*1.1, 44, 4))/.16
    tint = blend(grass, rock, (steep-1.25)/.5+(H-1.9)/.6+.4*bd._fractal(U*2., W*2., 49, 3))
    tint = blend(tint, wood, trees-3.*np.maximum(0, steep-2.2))
    tint = blend(tint, tone('cdd0dc'), (H-2.4+.5*bd._fractal(U*2.2, W*2.2, 47, 4)-.5*np.maximum(0, steep-1.2))/.2)
    # Dark, wet rock behind the waterfall
    tint = blend(tint, tone('3f424c'), .8*np.exp(-((U-FALL)/.14)**2)*(steep-1)/.5)
    ground = paint('Voralpen', us, ws, H, tint, foot=lambda u: 5.32+0*u, tilt=.05, d=334., deep=24., haze=.17, sky=.12, mist=.3, behind=nearer, warm=.6)
    ground.wood = trees
    return ground


# --- The lake and its far shore ---------------------------------------------------------------------------

shoreline = follow([(-27, 5.1), (-19, 5.2), (-14, 5.05), (-10, 5.1), (-7.4, 5.2), (-6.2, 5.12), (-5.2, 5.), (-4.4, 4.88), (-3.3, 4.84), (-2.3, 4.88),
                    (-1.5, 5.), (-.6, 5.1), (.6, 5.12), (1.8, 5.06), (3., 5.12), (4.4, 5.2), (6., 5.16), (7.4, 5.06), (8.6, 5.08), (10, 5.2), (14, 5.1),
                    (18, 5.2), (27, 5.1)])


def lakeside():
    us, ws, U, W = grid(27., 1200, 3., 72)
    crest = follow([(-27, 1.3), (-24.5, 1.65), (-22, 1.35), (-19.5, 1.), (-17, 1.45), (-14.8, 1.05), (-12.8, 1.35), (-10.6, 1.), (-8, 1.3), (-6.4, 1.25),
                    (-5.2, 1.12), (-4., 1.02), (-3., 1.02), (-2.3, 1.), (-1.95, .86), (-1.6, .42), (-1.25, .14), (-.9, .06), (-.4, .04), (.9, .04), (1.5, .1),
                    (1.8, .4), (2.15, .84), (2.6, .98), (3.2, 1.), (4., 1.06), (5.4, 1.2), (6.8, 1.05), (8.2, 1.15), (10, 1.45), (11.8, 1.05), (13.4, 1.3),
                    (15.2, .95), (17, 1.45), (19, 1.1), (22, 1.6), (27, 1.3)], .15)
    fall = W/3.
    H = crest(U+.3*bd._noise(U*.5, W*.7, 3))*np.clip(1-fall, 0, 1)**.85
    H += np.clip(crest(U), 0, 1)*(.12*bd._fractal(U*.9, W*1.2, 21, 4))*np.sin(pi*np.clip(fall*1.1, 0, 1))
    # Two knolls take the ends of the viaduct.
    knolls = bump(U, W, -2.3, .8, .4, .5)+bump(U, W, 2.55, .8, .4, .5)
    H += .28*knolls+.02*(1-np.exp(-(3-W)/.08))
    grass = blend(tone('5f7d38'), tone('869a49'), .5+1.2*bd._fractal(U*1.7, W*2.6, 45, 3))
    wood = blend(tone('1d3626'), tone('2c4a2c'), .5+bd._fractal(U*2.9, W*2.9, 46, 3))
    trees = (1.4*bd._fractal(U*.62+4, W*1.1, 61, 4)+.9*(H-.62)+.4*knolls)/.12
    tint = blend(blend(grass, wood, trees), tone('a59a80'), (W-2.94)/.03)
    ground = paint('Seeufer', us, ws, H, tint, foot=shoreline, tilt=.07, d=284., deep=16., haze=.05, sky=.06, mist=.12, down=0., warm=.4)
    ground.wood = trees
    return ground


def afloat(u, v, lift=0.):
    """A point on the painted water."""
    return at(u, v, 256.+30.*max(v-.6, 0)/4.66-lift)


def lake():
    us = np.linspace(-27, 27, 541)
    # Close rows by the shore. The last one is for the tabs that look past the pasture.
    rows = np.array((0, .12, .15, .17, .2, .25, .32, .42, .6, .9, 1.5, 2.6, 4.7, 13.))
    U, off = np.meshgrid(us, rows, indexing='ij')
    V = shoreline(U)+.15-off
    n = len(rows)
    i, j = np.meshgrid(np.arange(len(us)-1), np.arange(n-1), indexing='ij')
    k = (i*n+j).ravel()
    ob = mesh('Valley • Thunersee', [xyz(*afloat(u, v)) for u, v in zip(U.ravel(), V.ravel())],
              np.stack((k, k+1, k+n+1, k+n), 1).tolist(), surface('See', '2c7c92', .3), True)
    for label, data in (('U', U), ('V', V), ('Shore', np.exp(-np.maximum(0, off-.15)/.2))):
        ob.data.attributes.new(label, 'FLOAT', 'POINT').data.foreach_set('value', data.astype(np.float32).ravel())
    g = bd._Graph(material('See'))
    U, V, near = (g.node('Attribute', attribute_name=k).outputs['Fac'] for k in ('U', 'V', 'Shore'))
    # Long bands of wind, short ripples on them.
    wind, fine = (g.node('TexNoise', g.node('CombineXYZ', g.math('MULTIPLY', U, a), g.math('MULTIPLY', V, b)).outputs[0], None, 1., detail, rough).outputs[0]
                  for a, b, detail, rough in ((.55, 6., 4., .6), (3.2, 34., 2., .5)))
    sheen = g.math('ADD', g.node('MapRange', wind, .37, .65, .08, .78).outputs[0], g.math('MULTIPLY', g.math('SUBTRACT', fine, .5), .5), clamp=True)
    deep, air, dark = (daily_tone(g, **tones) for tones in (
        dict(day=('1f7d92', 1.), evening=('3560a2', .86), dawn=('4a6f98', .8), dusk=('33456f', .7), night=('14264e', .55)),
        dict(day=('9fd3e2', 1.), evening=('f8b8ae', 1.02), dawn=('f6c4ae', .95), dusk=('ab7a90', .56), night=('3f5590', .6)),
        dict(day=('1d4a4a', 1.), evening=('4a4a55', .8), dawn=('3f4660', .7), dusk=('232a44', .6), night=('0a1430', .5))))
    # Below the far shore the water mirrors the woods.
    body = g.blend(g.math('MULTIPLY', near, g.math('SUBTRACT', 1.15, sheen), clamp=True), g.blend(sheen, deep, air), dark)
    # The path of light under the sun is narrow at the far shore and breaks up towards the viewer.
    path = 0.
    for phase, x in (('evening', 6.5), ('dawn', -6.45)):
        q = g.math('DIVIDE', g.math('SUBTRACT', U, x), g.math('MULTIPLY_ADD', V, -.45, 3.05))
        beam = g.math('EXPONENT', g.math('MULTIPLY', g.math('MULTIPLY', q, q), -1.))
        path = g.math('ADD', path, g.math('MULTIPLY', beam, g.daily({p: float(p == phase) for p in lighting})))
    glint = g.math('MULTIPLY', g.math('MULTIPLY', path, g.node('MapRange', fine, .42, .62, .15, 1.).outputs[0]), 1.8)
    both = g.node('AddShader', g.node('Emission', body).outputs[0], g.node('Emission', color('ffc588'), glint).outputs[0])
    g.nt.links.new(both.outputs[0], g.nt.nodes['Material Output'].inputs['Surface'])
    bd._fade(material('See'), .04, .1)


def daily_tone(g, **tones):
    """A colour that follows the time of day."""
    n = g.node('RGB')
    for frame, phase in moments:
        key(n.outputs[0], 'default_value', color(*tones[phase]), frame)
    return n.outputs[0]


# --- Tools for the small things. p(a, q, h) turns frame metres right, away and up into a point ------------

def stand(place, turn=0., size=1.):
    x, d, z = place
    k, c, s = size/lens.scale(d, z), cos(turn), sin(turn)
    return lambda a, q, h: (x+k*(a*c-q*s), d+k*(a*s+q*c), z+k*h)


def hue(t, haze=.07, sky=.06):
    return bd._matter(t, haze, sky)


def glow(t='ffa552', power=2.6, haze=.05):
    """Dark glass by day, lit from the evening on."""
    return bd._spark(t, power, haze, .06)


def loft(b, p, rows, mat, a=0., q=0.):
    """Rectangles (height, width, length) one above the other."""
    rings(b, [[p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, w, l in rows], mat)


def pane(b, p, a, q, h, w, t, mat):
    b.face([p(a-w/2, q, h-t/2), p(a+w/2, q, h-t/2), p(a+w/2, q, h+t/2), p(a-w/2, q, h+t/2)], mat)


def curve(points, steps=8):
    """A smooth line through the points."""
    out = []
    for k in range(len(points)-1):
        p = [points[min(len(points)-1, max(0, k+j))] for j in (-1, 0, 1, 2)]
        for i in range(steps):
            t = i/steps
            out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(*p)))
    return out+[points[-1]]


def ribbon(b, points, wide, mat, lift=.004):
    """A strip through points of the scene that turns its face to the viewer."""
    edges = [], []
    for k, (x, d, z) in enumerate(points):
        (x0, d0, z0), (x1, d1, z1) = points[max(0, k-1)], points[min(len(points)-1, k+1)]
        m = 1/lens.scale(d, z)
        run, rise = x1-x0, (z1-z0)*lens.c+(d1-d0)*lens.s
        half = m*wide/2/max(1e-6, sqrt(run*run+rise*rise))
        for edge, s in zip(edges, (1, -1)):
            edge.append((x-s*rise*half, d-4*lift*m, z+s*run*half+lift*m))
    n = len(points)
    b.add(edges[0]+edges[1], [(i, i+1, n+i+1, n+i) for i in range(n-1)], mat)


def faded(name, quads, tones, share):
    """Light or water drawn as strips with a strength at each corner."""
    vs, fs, fade = [], [], []
    for corners, values in quads:
        fs.append(tuple(range(len(vs), len(vs)+4)))
        vs += [xyz(*c) for c in corners]
        fade += values
    surface(name, 'f2f6fa', .5)
    g = bd._Graph(material(name))
    amount = g.math('MULTIPLY', g.node('Attribute', attribute_name='Fade').outputs['Fac'], share if isinstance(share, float) else g.daily(share))
    out = g.node('MixShader', amount, g.node('BsdfTransparent').outputs[0], g.node('Emission', daily_tone(g, **tones)).outputs[0])
    g.nt.links.new(out.outputs[0], g.nt.nodes['Material Output'].inputs['Surface'])
    material(name).cycles.emission_sampling = 'NONE'
    ob = mesh('Valley • '+name, vs, fs, name)
    ob.data.attributes.new('Fade', 'FLOAT', 'POINT').data.foreach_set('value', np.array(fade, np.float32))


# --- Trees ------------------------------------------------------------------------------------------------

def forest(name, ground, places, tones, haze, sky, slim=.2):
    """Spruces with four faces each. places lists (u, w, height)."""
    points, faces, ids = [], [], []
    for u, w, h in places:
        v, d = ground.seen(u, w)
        x, _, z = at(u, v-.12*h, d)
        k = 1/lens.scale(d, z)
        r, spin, n = slim*h*k*draw.uniform(.85, 1.2), draw.uniform(0, 1.5), len(points)
        points += [xyz(x+r*cos(spin+j*pi/2), d+r*sin(spin+j*pi/2), z) for j in range(4)]+[xyz(x, d, z+1.12*h*k)]
        faces += [(n+j, n+(j+1) % 4, n+4) for j in range(4)]
        ids += [draw.randrange(len(tones))]*4
    mesh('Valley • '+name, points, faces, [bd._matter(t, haze, sky, shade=.8, bump=0.) for t in tones], indices=ids)


def scatter(ground, count, share, size, low=0.):
    """Random places where share(u, w) allows them."""
    found = []
    for _ in range(count):
        u, w = draw.uniform(-27, 27), draw.uniform(low, ground.ws[-1]*.985)
        if draw.random() < share(u, w):
            found.append((u, w, draw.uniform(*size)*(1.25 if draw.random() < .15 else 1)))
    return found


def orchard(b, place, r, mat):
    """A round tree."""
    p, spin = stand(place, draw.uniform(0, 6)), draw.uniform(.85, 1.2)
    rings(b, [[p(g*r*cos(k*2*pi/6), g*r*sin(k*2*pi/6), h*r*spin) for k in range(6)] for h, g in ((-.2, .5), (.7, 1.), (1.5, .8), (2., .2))], mat)


# --- Village ----------------------------------------------------------------------------------------------

HOUSES = [(-5.75, 5.36, .24), (-5.4, 5.26, .27), (-5.1, 5.16, .28), (-3.86, 5.02, .28), (-2.78, 4.99, .3), (-2.42, 5.03, .28), (-2.08, 5.1, .25),
          (-5.5, 5.5, .22), (-5.08, 5.44, .25), (-4.68, 5.36, .26), (-4.28, 5.31, .27), (-3.92, 5.26, .26), (-2.86, 5.24, .25), (-2.48, 5.26, .24),
          (-2.12, 5.33, .22), (-4.86, 5.62, .21), (-4.42, 5.56, .22), (-4., 5.5, .22), (-3.62, 5.46, .22), (-3.02, 5.52, .21), (-2.64, 5.56, .2),
          (-4.1, 5.74, .18), (-3.3, 5.7, .18), (5.7, 5.36, .25), (6.12, 5.3, .27), (6.52, 5.34, .25), (6.3, 5.5, .22), (7.35, 5.3, .27),
          (7.75, 5.26, .26), (8.12, 5.32, .27), (7.5, 5.5, .22), (7.95, 5.52, .22), (8.4, 5.5, .22), (4.15, 5.66, .17), (3.7, 5.86, .15),
          (-2.9, 5.86, .15), (-12.2, 5.3, .27), (-11.8, 5.26, .28), (-13.9, 5.24, .28), (-14.4, 5.28, .27), (-14.9, 5.22, .28), (-14.2, 5.46, .23),
          (-14.7, 5.5, .22), (-17.2, 5.36, .26), (-17.7, 5.4, .25), (12.6, 5.28, .27), (13.1, 5.32, .26), (15.6, 5.36, .28), (16.1, 5.3, .28),
          (16.6, 5.34, .27), (16., 5.52, .22), (16.5, 5.56, .22), (17.2, 5.38, .27)]
BARNS = [(-6.05, 5.86, .13), (-5.45, 5.98, .13), (-4.6, 5.86, .12), (-5.9, 6.16, .11), (-3.75, 5.96, .12), (3.4, 5.5, .14), (3.35, 6.02, .11),
         (4.65, 5.5, .13), (5.2, 5.75, .13), (5.95, 5.92, .12), (6.75, 5.8, .13), (7.7, 5.85, .12), (8.3, 6., .11), (-14.1, 5.9, .13),
         (-15., 5.8, .13), (15.8, 5.9, .13), (16.6, 5.8, .13)]
CHURCH, HOTEL = (-3.33, 5.26), (-4.42, 5.01)


def chalet(b, p, w, *, wood='6b4630', roof='5b4a48', base='efe7d8', on=.75):
    """Bernese: a white base, dark timber and a broad gable towards the lake."""
    l, sill, eave, ridge = 1.15*w, .2*w, .44*w, .71*w
    loft(b, p, ((-.25*w, w, l), (sill, w, l)), hue(base))
    loft(b, p, ((sill, w, l), (eave, w, l)), hue(wood))
    b.face([p(-w/2, -l/2, eave), p(w/2, -l/2, eave), p(0, -l/2, ridge)], hue(wood))
    r, f = .62*w, -l/2-.12*w
    edge = ridge-(ridge-eave)/(w/2)*r
    for s in (-1, 1):
        b.face([p(0, f, ridge+.05*w), p(s*r, f, edge+.05*w), p(s*r, l/2, edge+.05*w), p(0, l/2, ridge+.05*w)], hue(roof))
        b.face([p(0, f, ridge+.05*w), p(s*r, f, edge+.05*w), p(s*r, f, edge), p(0, f, ridge)], hue('8d6a4c'))
    pane(b, p, 0, -l/2-.05*w, sill+.03*w, .96*w, .035*w, hue('a27a52'))
    for h, places in ((.1*w, (-.3, 0., .3)), (.34*w, (-.33, -.11, .11, .33)), (.54*w, (-.09, .09))) if on else ():
        for a in places:
            pane(b, p, a*w, -l/2-.012*w, h, .12*w, .115*w, glow() if draw.random() < on else hue('3a3f47'))


def grand_hotel(b, p):
    w, l, h = 1.02, .2, .27
    loft(b, p, ((-.06, w, l), (h, w, l)), hue('f3e9d6'))
    loft(b, p, ((h, w+.03, l+.03), (h+.09, w-.08, l-.08)), hue('6a5054'))
    for a, tall in ((-.44*w, .1), (0, .16), (.44*w, .1)):
        loft(b, p, ((-.06, .16, l+.02), (h+tall, .16, l+.02)), hue('f7efdf'), a, -.03)
        loft(b, p, ((h+tall-.1, .19, .26), (h+tall, .1, .14), (h+tall+.07, .01, .01)), hue('6a5054'), a, -.03)
    for j in range(4):
        for i in range(15):
            pane(b, p, (i-7)*.064, -l/2-(.052 if i in (0, 1, 7, 13, 14) else .004), .03+.066*j, .03, .042, glow() if draw.random() < .72 else hue('46505c'))


def village():
    b = city_parts()
    for u, v, w in sorted(HOUSES, key=lambda t: -t[1]):
        place = near.spot(u+draw.uniform(-.04, .04), v+draw.uniform(-.02, .02))
        wood, roof = draw.choice(('6b4630', '7c5236', '5a3c2c', '8a6140')), draw.choice(('5b4a48', '6d4c40', '4c4649', '7a5444'))
        chalet(b, stand(place, draw.uniform(-.35, .35)), w, wood=wood, roof=roof)
    for u, v, w in BARNS:
        chalet(b, stand(near.spot(u, v), draw.uniform(-.6, .6)), w, wood='5a4636', roof='66564f', base='5a4636', on=0)
    grand_hotel(b, stand(near.spot(*HOTEL), .06, .85))
    # Gardens and the trees along the shore
    leaves = [hue(t) for t in ('3f5f30', '557338', '6b8541')]
    for u, v, w in HOUSES:
        for _ in range(2):
            orchard(b, near.spot(u+draw.choice((-1, 1))*draw.uniform(.55, .9)*w, v+draw.uniform(-.03, .05)), draw.uniform(.03, .05), draw.choice(leaves))
    for _ in range(150):
        u = draw.uniform(-18.5, 18.5)
        if all(abs(u-a) > .3 for a, h, w in HOUSES+[(*HOTEL, 0), (-4.2, 5, 0), (-4.8, 5, 0)] if h < 5.2):
            orchard(b, near.spot(u, float(shoreline(u))+draw.uniform(.05, .13)), draw.uniform(.025, .045), draw.choice(leaves))
    b.draw('Valley • Dorf', 0, 0, 0)
    place = near.spot(*CHURCH)
    bd.put(bd.church(1.22/lens.scale(place[1], place[2]), 1, wall='f6efe2', trim='e3d8c6', roof='6a4a42', cap='93402f', head='needle', slim=.95, nave=.42, storeys=2),
           'Kirche', *place, -.75, haze=.05, flood=.5, sky=.06, paint=True)


# --- Rail, road and rope ----------------------------------------------------------------------------------

PASS = curve([(-5.15, 5.3), (-5.7, 5.47), (-6.35, 5.6), (-6.62, 5.67), (-6.35, 5.74), (-5.5, 5.8), (-5., 5.86), (-4.82, 5.93), (-5.05, 6.),
              (-5.8, 6.06), (-6.3, 6.13), (-6.46, 6.2), (-6.25, 6.27), (-5.7, 6.32)])
ROPE = [(2.78, 5.62), (3.02, 6.36), (3.29, 6.92), (3.56, 7.46), (3.8, 7.98)]


def ways():
    """The pass road in hairpins and the road along the shore."""
    b = city_parts()
    ribbon(b, [near.spot(*q) for q in PASS], .042, hue('b0a48e'))
    ribbon(b, [near.spot(u, float(shoreline(u))+.05) for u in np.arange(-1.9, 8.9, .15)], .028, hue('a99d88'))
    b.draw('Valley • Strassen', 0, 0, 0)


def viaduct():
    """The line crosses the mouth of the valley on nine arches and bends towards the lake."""
    n, thick, left, wide = 9, .11, -1.85, 4.
    def path(t):
        return left+wide*t, 281.-4.6*sin(pi*min(1, max(0, t)))
    level = at(0, 5.86, 277.)[2]
    k = 1/lens.scale(278., level)
    def place(t, h, q=0.):
        """The point at t along the line, h below the rails and q behind the front."""
        u, d = path(t)
        return at(u, 5.86, d)[0], d+q*k, level-h*k
    def wall(b, a, e, low, high, mat, q=0.):
        b.face([place(a, low, q), place(e, low, q), place(e, high, q), place(a, high, q)], mat)
    b = city_parts()
    stone, dark, pale = hue('b9a88f'), hue('6f665f'), hue('d3c5ac')
    half, r = .5/n, .37/n       # shares of the length
    for i in range(n):
        c = (i+.5)/n
        arch = [(c+r*cos(pi*(1-j/10)), .055+r*wide*(1-sin(pi*j/10))) for j in range(11)]
        for (a, f), (e, g) in zip(arch, arch[1:]):
            b.face([place(a, f), place(e, g), place(e, .02), place(a, .02)], stone)
            b.face([place(a, f), place(a, f, thick), place(e, g, thick), place(e, g)], dark)
        for a, e in ((c-half, c-r), (c+r, c+half)):
            feet = [(level-near.on(u, (284.-d)*3/16)[2])/k+.05 for u, d in (path(a), path(e))]
            b.face([place(a, feet[0]), place(e, feet[1]), place(e, .02), place(a, .02)], stone)
            inner = e if e < c else a
            b.face([place(inner, max(feet)), place(inner, max(feet), thick), place(inner, .055+r*wide, thick), place(inner, .055+r*wide)], dark)
    for i in range(40):
        a, e = -.09+1.18*i/40, -.09+1.18*(i+1)/40
        wall(b, a, e, .03, -.018, pale, -.012)
        b.face([place(a, -.018, -.012), place(e, -.018, -.012), place(e, -.018, thick), place(a, -.018, thick)], hue('8f867c'))
    # The red train: an engine and three coaches
    red, grey, cream, a = hue('c5281f'), hue('70757e'), hue('f1e6d2'), .235
    for long, windows in ((.056, 3), (.08, 6), (.08, 6), (.08, 6)):
        e = a+long
        wall(b, a, e, -.006, -.118, red, .012)
        wall(b, a, e, -.03, -.04, cream, .01)
        for t in (a, e):
            b.face([place(t, -.006, .012), place(t, -.006, .085), place(t, -.118, .085), place(t, -.118, .012)], red)
        for q0, q1 in ((.006, .048), (.048, .09)):
            h0, h1 = (-.134 if q == .048 else -.118 for q in (q0, q1))
            b.face([place(a, h0, q0), place(e, h0, q0), place(e, h1, q1), place(a, h1, q1)], grey)
        for j in range(windows):
            m = a+(j+.5)*long/windows
            wall(b, m-.005, m+.005, -.056, -.094, glow('ffc27a', 3.), .008)
        a = e+.006
    b.draw('Valley • Viadukt', 0, 0, 0)


def cableway():
    """From the shore over three pylons to the top of the pyramid."""
    b = city_parts()
    steel, red, light = hue('b4b9c0', .1), hue('cf2f24', .1), glow('ffae5c', 2.8, .1)
    base, top = near.spot(2.78, 5.42), middle.spot(3.86, 7.93)
    p = stand(base, -.25)
    loft(b, p, ((-.1, .3, .22), (.18, .3, .22)), hue('e9e0cf'))
    loft(b, p, ((.18, .38, .3), (.25, .3, .04)), hue('6d4c40'))
    for a in (-.07, .07):
        pane(b, p, a, -.115, .08, .1, .09, light)
    # The mountain station has a glass front and a terrace.
    p = stand(top, .12)
    loft(b, p, ((-.2, .36, .22), (.11, .36, .22)), hue('6a4a36', .12))
    loft(b, p, ((.11, .44, .3), (.185, .34, .05)), hue('545660', .12))
    loft(b, p, ((-.22, .4, .2), (-.12, .54, .26), (-.03, .56, .26)), hue('a99b89', .12), -.02, -.03)
    for i in range(4):
        pane(b, p, (i-1.5)*.083, -.115, .04, .064, .08, light)
    depth = [base[1]-.5]
    for i, (u, v) in enumerate(ROPE[1:-1]):
        x, d, z = (middle if i else near).spot(u, v-.3)
        q = stand((x, d-.4, z))
        tall = v-height_in_picture((x, d-.4, z))
        b.face([q(-.024, 0, -.05), q(.024, 0, -.05), q(.01, 0, tall), q(-.01, 0, tall)], steel)
        pane(b, q, 0, -.02, tall, .1, .02, steel)
        depth.append(d-.4)
    depth.append(top[1]-1.5)
    ends = [(u, v, d) for (u, v), d in zip(ROPE, depth)]
    rope = [(u+(e-u)*t/8, v+(g-v)*t/8-.16*(t/8)*(1-t/8), d+(f-d)*t/8) for (u, v, d), (e, g, f) in zip(ends, ends[1:]) for t in range(8)]
    ribbon(b, [at(*q) for q in rope+ends[-1:]], .017, steel, 0.)
    for u, v, d in (rope[15], rope[26]):
        p = stand(at(u, v, d-1.))
        pane(b, p, 0, 0, -.04, .014, .08, steel)
        loft(b, p, ((-.2, .16, .1), (-.075, .16, .1)), red)
        loft(b, p, ((-.075, .17, .11), (-.06, .17, .11)), hue('e9e4da', .1))
        pane(b, p, 0, -.055, -.125, .13, .05, glow('ffcf90', 2.6, .1))
    b.draw('Valley • Seilbahn', 0, 0, 0)
    # The highest railway station of Europe is a single light on the saddle.
    b = city_parts()
    pane(b, stand(far.spot(.5, 8.33)), 0, -.05, .03, .05, .04, glow('ffd9a0', 6., .2))
    b.draw('Valley • Jungfraujoch', 0, 0, 0)


# --- On and over the water --------------------------------------------------------------------------------

FOAM = dict(day=('f3f8ff', 1.25), evening=('ffe6da', 1.05), dawn=('ecd8dc', .85), dusk=('9a93b8', .5), night=('6f86c4', .42))


def waterfall(u=FALL, low=5.8):
    """A thread of water falls free from the edge of the wall and blows away at its foot."""
    high = float(middle.skyline(u))-.03
    d = min(middle.spot(u+.1*k, low)[1] for k in (-1, 0, 1))-1.
    quads, last, n = [], None, 18
    for i in range(n+1):
        t = i/n
        w, m = .012+.036*t, u+.03*sqrt(t)+.012*sin(7*t)*t
        row = [at(m+s*w, high+(low-high)*t, d) for s in (-1.9, -.4, .4, 1.9)]
        core = min(1., .4+4*t)*(1-.7*t*t)
        f = (0., core, .85*core, 0.)
        for a in range(3) if last else ():
            quads.append(((last[0][a], last[0][a+1], row[a+1], row[a]), [last[1][a], last[1][a+1], f[a+1], f[a]]))
        last = row, f
    for j in range(14):
        rim = [at(u+.3*cos(q), low+.15+.2*sin(q), d-.3) for q in (j*pi/7, (j+1)*pi/7)]
        c = at(u, low+.15, d-.3)
        quads.append(((c, rim[0], rim[1], c), [.55, 0., 0., .55]))
    faded('Staubbach', quads, FOAM, .9)


def steamer(u, v):
    """A white paddle steamer with its wake."""
    b = city_parts()
    p, m = stand(afloat(u, v, .6), .1), 1/lens.scale(272., 0)
    white, wood, gold = hue('f7f3ea', .04), hue('8a5a3a', .04), hue('dfaa44', .04)
    plan = ((-.5, -.3), (-.3, -.5), (.25, -.5), (.42, -.22), (.5, 0), (.42, .22), (.25, .5), (-.3, .5), (-.5, .3))
    for low, high, a, q, mat in ((-.03, .012, .96, .12, hue('7c2a26', .04)), (.012, .06, 1., .13, white)):
        rings(b, [[p(x*a, y*q, h) for x, y in plan] for h in (low, high)], mat)
    for a, low, high, w, l, mat in ((-.03, .06, .115, .68, .11, white), (-.03, .115, .125, .74, .13, wood), (-.06, .125, .17, .4, .09, white),
                                    (-.06, .17, .179, .5, .12, hue('efe3c8', .04))):
        loft(b, p, ((low, w, l), (high, w, l)), mat, a)
    for i in range(13):
        pane(b, p, -.33+.05*i, -.058, .09, .03, .026, glow('ffc680', 4.2, .04))
    for i in range(7):
        pane(b, p, -.21+.05*i, -.048, .149, .032, .022, glow('ffc680', 4.2, .04))
    for r, q, mat in ((1., -.075, white), (.65, -.078, gold)):
        b.face([p(-.02+.095*r*cos(pi*j/8), q, .02+.105*r*sin(pi*j/8)) for j in range(9)], mat)
    for low, high, mat in ((.17, .275, gold), (.275, .31, hue('33343a', .04))):
        b.tube(p(.03-.12*(low-.17), 0, low), p(.03-.12*(high-.17), 0, high), .024*m, mat, n=8)
    b.tube(p(.36, 0, .05), p(.35, 0, .27), .005*m, wood, n=4)
    b.face([p(-.5, 0, .12), p(-.6, 0, .1), p(-.6, 0, .17), p(-.5, 0, .19)], hue('cf2a22', .04))
    b.draw('Valley • Raddampfer', 0, 0, 0)
    quads = [((afloat(u-.5, v-.055, .6), afloat(u+.52, v-.055, .6), afloat(u+.5, v-.01, .6), afloat(u-.5, v-.01, .6)), [0., 0., .75, .75])]
    for long, drop in ((1.9, .03), (1.5, -.1)):
        for i in range(8):
            row = [afloat(u-.45-long*q, v-.005+drop*q+.008*(1+2*q)*e, .6) for q in (i/8, (i+1)/8) for e in (-1, 1)]
            quads.append(((row[0], row[2], row[3], row[1]), [.8*(1-i/8), .8*(1-(i+1)/8), .5*(1-(i+1)/8), .5*(1-i/8)]))
    faded('Kielwasser', quads, FOAM, .8)


def sails():
    b = city_parts()
    for u, v, h, s in ((-.95, 4.8, .32, 1), (3.45, 4.66, .36, 1), (2.75, 4.88, .27, -1), (-6., 4.86, .28, -1), (-14.2, 4.62, .36, 1), (15.7, 4.5, .4, -1)):
        p = stand(afloat(u, v, .6), 0., h)
        rings(b, [[p(x*w*s, y*.12, z) for x, y in ((-.28, -.5), (.2, -.5), (.34, 0), (.2, .5), (-.28, .5))] for z, w in ((-.03, .9), (.07, 1.))], hue('e8e2d8', .05))
        b.face([p(0, 0, .1), p(0, 0, 1.), p(-.3*s, .02, .13)], hue('fbf8f0', .05))
        b.face([p(.03*s, 0, .86), p(.3*s, 0, .09), p(.04*s, -.02, .13)], hue('f3ede0', .05))
    b.draw('Valley • Segel', 0, 0, 0)


def street_lamps():
    """Lamps along the shore, on the hairpins, and their long reflections in the lake."""
    b, quads = city_parts(), []
    for start, end, step in ((-5.9, -1.9, .27), (5.5, 8.7, .3), (-17.8, -11.5, .55), (12.3, 18., .6)):
        for u in np.arange(start, end, step):
            u += draw.uniform(-.04, .04)
            v, w, long = float(shoreline(u)), .035, draw.uniform(.16, .4)
            x, d, z = near.spot(u, v+.03)
            pane(b, stand((x, d-.3, z)), 0, 0, .07, .034, .034, bd._spark('ffb45e', 9., .04, .06))
            for e in (-1, 1):
                corners = [afloat(u+a, v-.015-y, .6) for a, y in ((0, long), (e*w, long), (e*w, 0), (0, 0))]
                quads.append((corners, [0., 0., .15, 1.]))
    for u, v in PASS[12::14]:
        x, d, z = near.spot(u, v)
        pane(b, stand((x, d-.3, z)), 0, 0, .05, .03, .03, bd._spark('ffb45e', 7., .04, .06))
    b.draw('Valley • Laternen', 0, 0, 0)
    faded('Lichtbahnen', quads, dict.fromkeys(lighting, ('ffae5a', 1.7)), dict(night=.6, dusk=.45, evening=.06, dawn=.12, day=0.))


# --- From the shore to the peaks --------------------------------------------------------------------------

near = lakeside()
middle = pre_alps(near)
far = high_alps(near, middle)
lake()

# Places without spruces: u, v and radius
kept = np.array([(u, v, .07) for u, v in PASS]+[(u, v+.05, .75*w) for u, v, w in HOUSES+BARNS]
                +[(CHURCH[0]+a, CHURCH[1]+.05, .2) for a in (0., .25)]+[(HOTEL[0]+a, 5., .2) for a in (-.3, 0., .3)]
                +[(ROPE[0][0]+(ROPE[1][0]-ROPE[0][0])*t, 5.35+t*.9, .11) for t in np.linspace(0, 1, 8)])


def wooded(u, w):
    if near.value(near.wood, u, w) < draw.random():
        return 0
    v = near.seen(u, w)[0]
    return v > shoreline(u)+.06 and np.all(np.hypot(kept[:, 0]-u, 1.4*(kept[:, 1]-v)) > kept[:, 2])


forest('Bergwald', middle, scatter(middle, 26000, lambda u, w: middle.value(middle.wood, u, w), (.06, .095), 1.),
       ('0b1a16', '10231c', '162c22'), .17, .12)
forest('Fichten', near, scatter(near, 15000, wooded, (.12, .19)), ('1b3425', '26452d', '335536', '3d5f38'), .08, .06, .19)
village()
ways()
viaduct()
cableway()
waterfall()
steamer(1.05, 4.6)
sails()
street_lamps()
# Nothing of this may show in the panels or the windows of the house, and only houses and trees throw shade.
for ob in sc.objects:
    if ob.name.startswith('Valley • '):
        ob.visible_glossy = False
        if {'Openness', 'Shore', 'Fade'}.intersection(ob.data.attributes.keys()):
            ob.visible_shadow = ob.visible_diffuse = False
