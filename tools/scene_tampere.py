"""Tampere • up the Tammerkoski from Hämeensilta to Lake Näsijärvi, on a long summer evening.

The view follows the rapids north-north-west (340 degrees). They come down from the lake in three
steps, between Finlayson and Tampella under the Palatsinraitti dam, below the six stone arches of
Satakunnansilta and over the middle dam beside Frenckell and Koskipuisto.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 15., 215., 4.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

KATU = -.26                      # Satakunnankatu and Hämeenkatu, their west end farther away
YLA, KESKI, ALA = -.16, -2.15, -3.35    # the three levels of the water
lens = bd.Lens()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


# --- Lines on the map --------------------------------------------------------------------

class Uoma:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points):
        for _ in range(3):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = lerp(heading(i),heading(i+1),t)
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, copysign(r,(x-a)*q-(d-b)*p), self.s[i]+t
        return best[1:]

    def station(self, d):
        """Arc length where the line reaches a depth."""
        for i,((_,b),(_,c)) in enumerate(zip(self.p,self.p[1:])):
            if c >= d:
                return self.s[i]+(d-b)/(c-b)*(self.s[i+1]-self.s[i])


KOSKI = Uoma([(1.5,-104.),(1.4,-70.),(1.3,-50.),(1.2,-36.),(1.2,-24.),(1.3,-14.),(1.2,-7.),(.8,0.),
              (-.3,6.),(-1.9,12.),(-3.4,18.),(-4.5,26.),(-5.,38.),(-4.8,52.),(-4.2,70.)])


def table(rows):
    def f(d):
        if d <= rows[0][0]:
            return rows[0][1]
        for (a,p),(b,q) in zip(rows,rows[1:]):
            if d <= b:
                return lerp(p,q,smooth((d-a)/(b-a)))
        return rows[-1][1]
    return f


leveys = table([(-50.,4.9),(-34.,5.),(-24.,5.3),(-17.,5.6),(-9.,6.1),(-4.,5.2),(3.,3.9),(7.,3.7),(14.,4.),(26.,4.7),(40.,5.6)])


def steps(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def ranta(side, o=0., d0=-96., d1=46., step=1.):
    """The bank of the river as (x, d) points, o metres out from the wall."""
    return [KOSKI.at(s,side*(leveys(KOSKI.at(s)[1])+o))[:2] for s in steps(KOSKI.station(d0),KOSKI.station(d1),step)]


banks = {s: ranta(s) for s in (-1,1)}


def edge(side, d):
    """Where the bank crosses the depth d."""
    line = banks[side]
    for (a,b),(u,v) in zip(line,line[1:]):
        if v >= d:
            return a+(u-a)*(d-b)/(v-b)
    return line[-1][0]


NEAR = 18.
town = bd.City('Tampere',1779,near=NEAR,far=175.,top=.3925,level=0.,turn=KATU,shrink=.21,cell=(9.4,8.),
               storey=.56,pitch=.42,haze=(.04,.62))


def maa(x, d):
    """Street level. The town steps down towards Hämeenkatu with the rapids."""
    return -1.5*smooth((-11-d)/25) if d < NEAR else town.ground(x,d)


# --- Materials ---------------------------------------------------------------------------

for name,tone,shade in (
        ('Rappaus kerma','f3e6cb','d9c5a0'), ('Rappaus valkoinen','f5f0e4','dad2c2'), ('Rappaus okra','e9c27c','cda05a'),
        ('Rappaus roosa','e3b49c','c6917a'), ('Rappaus harmaa','d3cfc6','b0aba2'), ('Rappaus vihreä','c5cfb2','a0ad8c'),
        ('Rappaus keltainen','f0d79c','d4b26c'), ('Lista','f7efdf','ddd0b8')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Tiili','a55645','7c4034'), ('Tiili tumma','8c493c','69342c'), ('Tiili vaalea','bb7159','955243')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.7,1.9,2.3),.012)))
for name,tone,shade in (('Punagraniitti','b18e80','8a6a5e'), ('Graniitti','a9a29b','7d7772'), ('Graniitti vaalea','c9c1b6','a0988d'), ('Graniitti tumma','8b8580','625d5a')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.02)),True)
for name,tone,shade in (('Pelti punainen','a8483a','7e3029'), ('Pelti musta','4a4c52','33353b'), ('Pelti harmaa','8b9198','666c74'),
                        ('Pelti vihreä','6f9a86','4f7765')):
    surface(name,tone,.46,.25,(shade,(1.1,1.1,1.6),.006))
surface('Kallio','a3988e',.86,texture=('6c645f',(2.1,2.3,2.9),.05))
surface('Asfaltti','6d6b6d',.9,texture=('5a585c',(2.2,2.2,2.2),.006))
surface('Nurmi','8aa552',.92,texture=('5f7e3a',(1.6,1.6,1.6),.02))
city_paving(surface('Kiveys','c3b6a4',.86,texture=('a39684',(2.4,2.4,2.4),.008)),.46,.32,KATU)
surface('Teräs','4b545b',.42,.55)


def virta():
    """Brown lake water that breaks into foam where the mesh says so. Streaks follow the stream."""
    mat = surface('Whitewater','274248',.1)
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']

    def node(kind, *values, out=0, **options):
        n = new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for i,v in enumerate(values):
            if v is not None:
                link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[out]
    way = node('Attribute',attribute_name='Virta',out='Vector')
    share = node('Attribute',attribute_name='Vaahto',out='Fac')

    def noise(scale, detail):
        n = new('ShaderNodeTexNoise')
        link(node('VectorMath',way,scale,operation='MULTIPLY'),n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 1., detail, .62
        return n.outputs[0]
    def math(op, a, b):
        return node('Math',a,b,operation=op)
    field = math('ADD',math('MULTIPLY',noise((1.9,.5,1.),4.),.6),math('MULTIPLY',noise((7.,3.2,1.),5.),.4))
    foam = node('MapRange',field,math('SUBTRACT',.74,math('MULTIPLY',share,.5)),
                math('SUBTRACT',.84,math('MULTIPLY',share,.42)),interpolation_type='SMOOTHSTEP')
    fleck = math('ADD',math('MULTIPLY',node('MapRange',noise((4.3,1.5,1.),4.),.38,.62),.55),
                 math('MULTIPLY',node('MapRange',noise((9.,.8,1.),3.),.36,.62),.45))

    def blend(t, a, b):
        n = new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for i,v in ((0,t),(6,a),(7,b)):
            link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[2]
    link(blend(foam,color('29474a'),blend(fleck,color('8fb0b8'),color('eaf0ee'))),bs.inputs['Base Color'])
    link(math('ADD',.09,math('MULTIPLY',foam,.5)),bs.inputs['Roughness'])
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .7,.1
    link(field,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])


virta()
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f4350'),color('54808a')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


def sweep(p, rows, m):
    """Faces between rows of points of equal length."""
    for a,b in zip(rows,rows[1:]):
        for i in range(len(a)-1):
            p.face([a[i],a[i+1],b[i+1],b[i]],m)


# --- The rapids ----------------------------------------------------------------------------

S_YLA, S_KESKI, S_SILTA = KOSKI.station(6.6), KOSKI.station(-24.5), KOSKI.station(-9.8)
LEVEYS_YLA, LEVEYS_KESKI = leveys(6.6), leveys(-24.5)
kivet = Random(1466)
# Boulders of the bed: metres below the dam, across, and size.
lohkareet = [(3.9+.25*sin(9.1*k),(k/6-.5)*6.4,.34+.12*sin(5.3*k)) for k in range(7)]
lohkareet += [(kivet.uniform(5.,14.6),kivet.choice((-1,1))*(kivet.random()**.6)*4.3,kivet.uniform(.16,.4)) for _ in range(34)]


def aalto(x, d):
    """Broken standing waves, about -1 to 1."""
    a = sin(2.3*x+1.1*sin(1.7*d+.6*x))*sin(2.9*d+1.3*sin(1.1*x))
    b = sin(5.7*x-2.1*d+1.7*sin(2.2*d))*sin(6.1*d+1.9*sin(3.1*x))
    return .62*a+.38*b


def yla_taso(r):
    """The stream r metres below the upper dam: a basin, two ledges and a long slide."""
    if r < 3.6:
        return lerp(-1.6,-1.68,(r-1.2)/2.4)
    return max(KESKI,-1.68-.24*smooth((r-3.6)/.7)-.1*smooth((r-7.4)/.6)-.13*smooth((r-4.3)/10.))


def keski_taso(r):
    if r < 2.6:
        return lerp(-2.86,-2.9,(r-1.2)/1.4)
    return max(ALA,-2.9-.38*smooth((r-2.6)/.5)-.07*smooth((r-3.1)/3.))


def vana(r, u):
    """Foam in the lee of the boulders, and the smooth tongues beside them."""
    f = 0.
    for a,b,k in lohkareet:
        t = r-a
        if -.5*k < t < 7.*k:
            w = .75*k+.1*max(0.,t)
            f = max(f,exp(-((u-b)/w)**2)*(1.-max(0.,t)/(7.*k)))
    return f


def yla_vaahto(r, u):
    f = lerp(1.,.5,smooth((r-1.6)/2.)) if r < 3.6 else lerp(.86,.44,smooth((r-4.2)/6.))
    f = lerp(f,.26,smooth((r-11.)/6.))
    f = lerp(f,.1,smooth((r-18.)/9.))
    if r < 17.:
        f = max(f,.95*vana(r,u))
        f = max(f,.8*exp(-((abs(u)-leveys(7.-r)+.5)/.6)**2)*smooth((r-2.2)/.8)*smooth((8.-r)/3.))     # the tailraces
    return f


def keski_vaahto(r, u):
    f = lerp(1.,.8,smooth((r-1.8)/1.4)) if r < 3.4 else lerp(.86,.36,smooth((r-3.6)/2.6))
    return lerp(f,.08,smooth((r-5.5)/8.))


def vesi(name, s0, s1, s, taso, vaahto, korkeus, ds=.15, nu=64):
    """The stream from station s0 up to s1. Level, foam and wave height follow r, the distance below the dam at s."""
    n, m = round((s1-s0)/ds), nu+1
    vs, way, share, along, last = [], [], [], 0., None
    for i in range(n+1):
        q = lerp(s0,s1,i/n)
        r, w = s-q, leveys(KOSKI.at(q)[1])+.2
        z = taso(r)
        along += 0. if last is None else hypot(ds,z-last)
        last = z
        for j in range(m):
            u = (2*j/nu-1)*w
            x, d, _ = KOSKI.at(q,u)
            vs.append(xyz(x,d,z+korkeus(r)*aalto(1.6*x,1.3*d)))
            way.append((u,along,0.))
            share.append(vaahto(r,u))
    fs = [(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(nu)]
    kuohu(mesh(name,vs,fs,'Whitewater',True),way,share)


def kuohu(ob, way, share):
    ob.data.attributes.new('Virta','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in way for v in p])
    ob.data.attributes.new('Vaahto','FLOAT','POINT').data.foreach_set('value',share)


def putous(name, q, aukot, z0, z1, ulos, vaahto=(.3,1.), porras=0.):
    """Water that shoots over a sill and falls from z0 to z1. aukot are the (middle, width) of the openings."""
    vs, fs, way, share = [], [], [], []
    for k,(c,w) in enumerate(aukot):
        first, n, m = len(vs), 12, 20
        for i in range(m+1):
            t = i/m
            s = min(1.,max(0.,(t-.14)/.8))
            fall = s**1.8 if not porras else .5*smooth(s/.42)+.5*smooth((s-.5)/.42)
            for j in range(n+1):
                a = 2*j/n-1
                swell = .05*sin(5.*a+k)*sin(9.*t+1.7*k)*s+.03*sin(13.*a+3.*k)*s
                u, v = c+a*w/2*(1.+.05*s), -ulos*t-swell
                x, d, _ = q.point(u,v)
                vs.append(xyz(x,d,lerp(z0,z1,fall)+.05*(1-a*a)*(1-s)+.6*swell))
                way.append((u*1.3+7.*k,1.6*t*(ulos+z0-z1),0.))
                share.append(lerp(vaahto[0],vaahto[1],smooth(s*2.2)))
        # Downstream is towards the camera here. The face normal must point
        # up at the sill and out of the falling sheet in front of the dam.
        for i in range(m):
            for j in range(n):
                a = first+i*(n+1)+j
                fs.append((a,a+n+1,a+n+2,a+1))
    kuohu(mesh(name,vs,fs,'Whitewater',True),way,share)


def kivi(p, x, d, z, a, b, c, rng):
    """A boulder of a x b metres that rises c above z."""
    n, turn, rows = 9, rng.uniform(0,3), []
    for h,k in ((-.9,.95),(-.1,1.08),(.45,.86),(.82,.52),(1.,.16)):
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            j = k*(1+rng.uniform(-.14,.14))
            u, v = a*j*cos(t), b*j*sin(t)
            ring.append((x+u*cos(turn)-v*sin(turn),d+u*sin(turn)+v*cos(turn),z+c*(h+rng.uniform(-.06,.06))))
        rows.append(ring)
    rings(p,rows,'Kallio')


group('09  •  Tammerkoski')
vesi('Yläkoski',S_KESKI-.3,S_YLA-1.25,S_YLA,yla_taso,yla_vaahto,
     lambda r: .15 if r < 3. else lerp(.12,.012,smooth((r-3.)/13.)))
vesi('Keskikoski',KOSKI.station(-64.),S_KESKI-1.25,S_KESKI,keski_taso,keski_vaahto,
     lambda r: .1 if r < 3.6 else lerp(.09,.01,smooth((r-3.6)/9.)),ds=.2,nu=60)


def allas(i, j):
    """The pond above the dam, on its way from the lake."""
    s = S_YLA-.1+i*.28
    d = KOSKI.at(s)[1]
    x, d, _ = KOSKI.at(s,(leveys(d)+.3)*(j/12-1))
    h = .008*sin(1.9*x-2.7*d+sin(.9*x))+.005*sin(4.1*x+3.3*d)
    return xyz(x,d,town.base(d)+(YLA+h)*town.size(d))


grid_mesh('Yläallas',64,24,allas,'Fjord')
b = city_parts()
for r,u,k in lohkareet:
    q = S_YLA-r
    w = leveys(KOSKI.at(q)[1])-.3*k
    x, d, _ = KOSKI.at(q,max(-w,min(w,u)))
    kivi(b,x,d,yla_taso(r),k*kivet.uniform(.9,1.3),k*kivet.uniform(.7,1.),k*kivet.uniform(.55,.85),kivet)
for side in (-1,1):
    for s in steps(S_KESKI+3.,S_YLA-2.,.8):
        k, d = kivet.uniform(.16,.34), KOSKI.at(s)[1]
        if abs(s-S_SILTA) > 1.7 and kivet.random() < .75:
            x, d, _ = KOSKI.at(s,side*(leveys(d)-.4*k))
            kivi(b,x,d,yla_taso(S_YLA-s),k*1.2,k,k*.8,kivet)
b.draw('Kosken kivet',0,0,0)

# --- Banks -----------------------------------------------------------------------------------

b = city_parts()
for side in (-1,1):
    line, out = ranta(side,d0=-66.,d1=NEAR+1.5), ranta(side,.34,d0=-66.,d1=NEAR+1.5)
    wall = [[(x,d,-4.6),(x,d,maa(x,d)+.02),(x,d,maa(x,d)+.12),(u,v,maa(x,d)+.12),(u,v,maa(x,d)-.2)]
            for (x,d),(u,v) in zip(line,out)]
    sweep(b,wall if side < 0 else [row[::-1] for row in wall],'Graniitti')
b.draw('Rantamuuri',0,0,0)
for side in (-1,1):
    rows = []
    for d in steps(-66.,NEAR+2.5,.9):
        a, z = edge(side,d)+side*.3, lens.reach(min(d,NEAR))+7.
        rows.append([(lerp(a,side*z,(j/22)**1.7),d) for j in range(23)])
    n = 23
    vs = [xyz(x,d,maa(x,d)) for row in rows for x,d in row]
    fs = [(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j)[::side] for i in range(len(rows)-1) for j in range(n-1)]
    mesh('Road bed',vs,fs,'Kiveys',True)


# --- Parts of the houses ---------------------------------------------------------------------

paint = Random(1820)
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')
kodit = ('cool','smoke','cool','curtain','cool','honey','curtain','cool','amber')
glows = []                       # ((x, d, z), watts, radius) of the lamps that light the ground


def harja(q, w, l, h, rise, m, wall, over=.12, verge=.1, saumat=0.):
    """A gabled roof whose ridge runs along u."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.09),(s*A,s*-B,e-.09),(s*A,s*-B,e),(-s*A,s*-B,e)],m)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.09),(s*A,0,top-.09),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)
        if saumat:
            for i in range(1,round(2*A/saumat)):
                u, o = -A+i*saumat, .028
                q.face([(u-s*.012,s*-B,e+o),(u+s*.012,s*-B,e+o),(u+s*.012,0,top+o),(u-s*.012,0,top+o)],m)
                for t in (-1,1):
                    v = [(u+t*.012,s*-B,e),(u+t*.012,s*-B,e+o),(u+t*.012,0,top+o),(u+t*.012,0,top)]
                    q.face(v if t*s < 0 else v[::-1],m)


def aumattu(q, w, l, h, rise, m, over=.14, ridge=None):
    """A hipped roof with its eaves."""
    a, b = w/2+over, l/2+over
    r = (max(.02,(w-l)/2) if ridge is None else ridge) if w >= l else .02
    t = .02 if w >= l else (l-w)/2
    q.block(0,0,h-.05,2*a,2*b,.1,'Lista')
    rings(q,[[(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)] for u,v,z in ((a,b,h),(a,b,h+.03),(r,t,h+rise))],m)


def ikkuna(f, u, y, z, w, h, lasi, kehys='Lista', kaari=.13, detail=2, reuna='Tiili vaalea', jako=(.34,.67)):
    """A window, flat or under a segmental arch, with its bars and a stone sill."""
    def outline(s, lo, hi):
        if not kaari:
            return [(-s,lo),(s,lo),(s,hi),(-s,hi)]
        k = kaari*h
        return [(-s,lo),(s,lo),(s,hi-k),(.55*s,hi-.26*k),(0,hi),(-.55*s,hi-.26*k),(-s,hi-k)]
    if detail > 1:
        f.block(u,y-.035,z-.03,w+.1,.09,.06,'Graniitti vaalea')
        if reuna:
            f.face([(u+a,y-.012,b) for a,b in outline(w/2+.04,z-.02,z+h+.045)],reuna)
    f.face([(u+a,y-.022,b) for a,b in outline(w/2,z,z+h)],kehys)
    e = .024 if detail else .02
    f.face([(u+a,y-.03,b) for a,b in outline(w/2-e,z+e,z+h-e)],lasi)
    if detail:
        g = .009
        f.face([(u-g,y-.036,z+e),(u+g,y-.036,z+e),(u+g,y-.036,z+h-e),(u-g,y-.036,z+h-e)],kehys)
        for t in jako if detail > 1 else (.62,):
            f.face([(u-w/2+e,y-.039,z+t*h-g),(u+w/2-e,y-.039,z+t*h-g),(u+w/2-e,y-.039,z+t*h+g),(u-w/2+e,y-.039,z+t*h+g)],kehys)


def tehdas(p, x, d, z, turn, w, l, floors, *, storey=.8, wall='Tiili', roof='Pelti musta', trim='Tiili vaalea', bay=.66,
           rise=.85, along=True, pilarit=2, detail=2, share=.52, kaari=.13, kehys='Lista', plinth=.24, saumat=.42):
    """A mill: tall arched windows between pilasters, a toothed cornice and a tin roof. Returns its plot and eaves."""
    q = Plot(p,x,d,z,turn)
    h = plinth+floors*storey+.16
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    q.block(0,0,plinth/2-.3,w+.1,l+.1,plinth+.6,'Graniitti')
    for side in range(4):
        a = side*pi/2
        if not q.faces(a):
            continue
        span, out = (l,w/2) if side%2 else (w,l/2)
        f = Plot(q,0,0,0,a)
        n = max(2,round(span/bay))
        t = span/n
        for j in range(floors):
            for i in range(n):
                ikkuna(f,(i+.5)*t-span/2,-out,plinth+(j+.2)*storey,share*t,.64*storey,paint.choice(panes),kehys,kaari,detail,
                       'Tiili vaalea' if wall.startswith('Tiili') else None)
        if pilarit:
            for i in range(0,n+1,pilarit):
                u = min(span/2-.09,max(-span/2+.09,i*t-span/2))
                f.block(u,-out-.03,(plinth+h)/2-.03,.15,.08,h-plinth-.06,wall)
        f.block(0,-out-.035,h-.035,span+.12,.13,.1,trim)
        f.block(0,-out-.025,h-.2,span+.06,.08,.07,trim)
        if detail > 1:
            m = round(span/.22)
            for i in range(m):
                f.block((i+.5)*span/m-span/2,-out-.02,h-.135,.09,.08,.08,trim)
    if rise:
        r = q if along else Plot(q,0,0,0,pi/2)
        a, b = (w,l) if along else (l,w)
        # Clear the stone cornice at the gable. Its outer face sits .1 beyond
        # the brick, the old metal verge was exactly in that plane.
        harja(r,a,b,h,rise,roof,wall,verge=.129,saumat=saumat if detail > 1 else 0.)
    else:
        q.block(0,0,h+.03,w+.14,l+.14,.08,trim)
        q.block(0,0,h+.09,w-.1,l-.1,.06,roof)
    return q, h


def piippu(p, x, d, z, h, r=.42, jalka=1.1, m='Tiili'):
    """A round brick stack on an octagonal foot, with a corbelled head and iron hoops."""
    t = .64*r
    lathe(p,x,d,[(z-.3,1.5*r),(z+jalka-.14,1.42*r)],m,8,pi/8)
    lathe(p,x,d,[(z+jalka-.14,1.62*r),(z+jalka,1.62*r),(z+jalka+.1,1.1*r)],'Tiili vaalea',8,pi/8)
    lathe(p,x,d,[(z+jalka+(h-jalka-.75)*k/6,lerp(r,t,k/6)) for k in range(7)],m,22)
    a = z+h-.75
    lathe(p,x,d,[(a,t),(a+.1,1.14*t),(a+.2,1.14*t),(a+.3,1.34*t),(a+.52,1.34*t),(a+.6,1.2*t),(a+.75,1.12*t)],'Tiili tumma',22)
    lathe(p,x,d,[(a+.751,.86*t),(a+.752,.86*t)],'reveal',14)
    n = round((h-jalka)/1.1)
    for k in range(1,n):
        c, s = z+lerp(jalka,h-.75,k/n), lerp(r,t,k/n)
        lathe(p,x,d,[(c-.025,1.03*s),(c+.025,1.03*s)],'Teräs',22,caps=False)
    for k in range(round((h-jalka-.6)/.3)):            # ladder on the side towards the viewer
        c = z+jalka+.2+.3*k
        s = lerp(r,t,(c-z-jalka)/(h-jalka-.75))
        p.block(x+.1,d-s-.03,c,.14,.02,.02,'Teräs')


def kaide(q, a, b, h=.36, step=.2, m='Teräs', post=1.2):
    """An iron railing between two points."""
    (x,y,z),(X,Y,_) = a,b
    n = hypot(X-x,Y-y)
    r = Plot(q,x,y,z,atan2(Y-y,X-x))
    r.block(n/2,0,h,n,.045,.04,m)
    r.block(n/2,0,.07,n,.025,.025,m)
    for i in range(round(n/step)+1):
        r.block(i*n/round(n/step),0,h/2,.016,.016,h,m)
    for i in range(round(n/post)+1):
        r.block(i*n/round(n/post),0,h/2+.01,.05,.05,h+.03,m)


def talo(p, x, d, z, turn, w, l, floors, *, wall='Rappaus kerma', roof='aumattu', katto='Pelti punainen', storey=.62,
         bay=.66, rise=.9, shops=False, detail=2, share=.42, tall=.6, trim='Lista', lasit=kodit, parvekkeet=(), piiput=2,
         kivijalka='Graniitti', base=.3, kehys='Lista', markiisi=None):
    """A town house. Returns its plot and the height of the eaves."""
    q = Plot(p,x,d,z,turn)
    g = .88 if shops else base
    h = g+floors*storey+.14
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    q.block(0,0,g/2-.3,w+.07,l+.07,g+.6,kivijalka)
    for side in range(4):
        a = side*pi/2
        if not q.faces(a):
            continue
        span, out = (l,w/2) if side%2 else (w,l/2)
        f = Plot(q,0,0,0,a)
        n = max(2,round(span/bay))
        t = span/n
        for i in range(n):
            u = (i+.5)*t-span/2
            if shops:
                f.block(u,-out-.045,.42,.76*t,.04,.62,'Teräs')
                f.face([(u+c,-out-.07,e) for c,e in ((-.33*t,.14),(.33*t,.14),(.33*t,.7),(-.33*t,.7))],
                       paint.choice(('honey','honey','amber','cool','smoke')))
                if markiisi and paint.random() < .5:
                    m = paint.choice(markiisi)
                    f.face([(u-.4*t,-out-.05,.84),(u-.4*t,-out-.34,.66),(u+.4*t,-out-.34,.66),(u+.4*t,-out-.05,.84)],m)
                    f.face([(u-.4*t,-out-.34,.6),(u+.4*t,-out-.34,.6),(u+.4*t,-out-.34,.66),(u-.4*t,-out-.34,.66)],m)
            for j in range(floors):
                c = g+(j+.2)*storey
                if i in parvekkeet and j and side == 0:
                    f.block(u,-out-.17,c-.09,.86*t,.34,.05,'Rappaus valkoinen')
                    f.block(u,-out-.33,c+.08,.86*t,.02,.24,'Lista' if detail > 1 else 'Rappaus valkoinen')
                    ikkuna(f,u,-out,c-.06,1.25*share*t,(tall+.1)*storey,paint.choice(lasit),kehys,0.,min(1,detail),None)
                else:
                    ikkuna(f,u,-out,c,share*t,tall*storey,paint.choice(lasit),kehys,0.,detail,None,(.62,))
        f.block(0,-out-.03,g+.03,span+.08,.1,.06,trim)
        f.block(0,-out-.05,h-.035,span+.16,.14,.1,trim)
        if roof == 'mansardi':
            for i in range(0,n,2):
                u = (i+1.)*t-span/2 if i+1 < n else (i+.5)*t-span/2
                if abs(u) < span/2-.4:
                    f.block(u,-out+.16,h+.3,.4,.5,.42,trim)
                    f.face([(u+c,-out-.095,h+e) for c,e in ((-.14,.16),(.14,.16),(.14,.45),(-.14,.45))],paint.choice(lasit))
                    harja(Plot(f,u,-out+.16,0.,pi/2),.5,.42,h+.51,.16,katto,trim,.04,.03)
    if roof == 'aumattu':
        aumattu(q,w,l,h,rise,katto)
        top = h+.55*rise
        for side in range(4):
            if q.faces(side*pi/2):
                span, out = (l,w/2) if side%2 else (w,l/2)
                f, k = Plot(q,0,0,0,side*pi/2), .2*min(w,l)/2
                f.block(0,-out+k-.14,h+.2*rise+.09,span-2*k,.02,.03,'Teräs')
                for i in range(round(span/.8)):
                    f.block(-span/2+k+(i+.5)*(span-2*k)/round(span/.8),-out+k-.14,h+.2*rise+.03,.02,.02,.12,'Teräs')
        f = Plot(q,-.16*w,-.26*l,h+.62*rise)
        f.block(0,0,.02,.26,.3,.16,'Teräs')
    elif roof == 'harja':
        harja(q,w,l,h,rise,katto,wall,saumat=.45 if detail > 1 else 0.)
        top = h+.7*rise
    elif roof == 'mansardi':
        rings(q,[[(-u,-v,c),(u,-v,c),(u,v,c),(-u,v,c)] for u,v,c in
                 ((w/2+.13,l/2+.13,h),(w/2+.13,l/2+.13,h+.04),(w/2-.14,l/2-.14,h+.62),(w/2-.9,l/2-.9,h+rise+.1))],katto)
        top = h+.62
    else:
        q.block(0,0,h+.05,w+.06,l+.06,.14,trim)
        q.block(0,0,h+.1,w-.12,l-.12,.06,katto)
        q.block(-.18*w,.1*l,h+.36,.3*w,.36*l,.5,wall)
        q.block(-.18*w,.1*l,h+.63,.3*w+.1,.36*l+.1,.05,trim)
        q.block(.24*w,.12*l,h+.24,.5,.6,.24,'Pelti harmaa')
        top = h+.1
    for i in range(piiput):
        u, v = ((i+.5)/piiput-.5)*.7*w, (.12,-.1,.06)[i%3]*l
        q.block(u,v,top+.24,.24,.34,.62,'Tiili')
        q.block(u,v,top+.56,.3,.4,.05,'Graniitti vaalea')
    return q, h


def torni(q, u, v, r, z0, z1, wall, katto, floors, storey=.62, n=10, kartio=1.5):
    """A round corner turret with windows and a pointed roof."""
    lathe(q,u,v,[(z0,r),(z1,r)],wall,n,pi/n)
    lathe(q,u,v,[(z1-.1,1.12*r),(z1,1.14*r),(z1+.02,1.2*r),(z1+.3*kartio,.82*r),(z1+.6*kartio,.36*r),(z1+kartio,.02)],katto,n,pi/n)
    for j in range(floors):
        for i in range(n):
            f = Plot(q,u,v,0.,2*pi*i/n+pi/2)
            if f.faces(0.):
                ikkuna(f,0.,-r*cos(pi/n),z1-(j+.86)*storey,.3*r,.56*storey,paint.choice(kodit),'Lista',0.,1,None)


def sahakatto(p, x, d, z, turn, w, l, n, h, wall='Tiili', katto='Pelti harmaa'):
    """A weaving shed under a saw-tooth roof with north lights."""
    q = Plot(p,x,d,z,turn)
    t = w/n
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    q.block(0,0,.02,w+.08,l+.08,.4,'Graniitti')
    for i in range(n):
        a, b = -w/2+i*t, -w/2+(i+1)*t
        for s in (-1,1):
            v = [(a,s*l/2,h),(b,s*l/2,h),(b,s*l/2,h+.62)]
            q.face(v if s < 0 else v[::-1],wall)
        q.face([(a,-l/2-.05,h+.03),(b,-l/2-.05,h+.68),(b,l/2+.05,h+.68),(a,l/2+.05,h+.03)],katto)
        q.face([(b,-l/2,h),(b,l/2,h),(b,l/2,h+.62),(b,-l/2,h+.62)],'smoke')
        for k in range(round(l/.7)):
            v = -l/2+(k+.5)*l/round(l/.7)
            q.block(b+.01,v,h+.31,.03,.04,.6,'Lista')
    for side in range(4):
        a = side*pi/2
        if q.faces(a):
            span, out = (l,w/2) if side%2 else (w,l/2)
            f, m = Plot(q,0,0,0,a), max(2,round(span/.8))
            for i in range(m):
                ikkuna(f,(i+.5)*span/m-span/2,-out,.42,.42*span/m,.6*h,paint.choice(panes),'Lista',.16,2)
            f.block(0,-out-.03,h-.025,span+.08,.1,.08,'Tiili vaalea')
    return q


def lyhty(p, x, d, z, h=1.3, heads=1, m='iron', watts=0., r=.078):
    """A street lamp. watts adds a real light."""
    p.vertical(x,d,z,z+.09*h,.045,m,.03,8)
    p.vertical(x,d,z+.09*h,z+.86*h,.02,m,.014,6)
    for a in ((0.,),(-.15,.15))[heads-1]:
        if a:
            p.tube((x,d,z+.8*h),(x+a,d,z+.86*h),.011,m,n=4)
        lathe(p,x+a,d,[(z+.86*h,.35*r),(z+.89*h,.85*r),(z+.89*h+1.15*r,r),(z+.89*h+1.9*r,.75*r)],'opal',8)
        lathe(p,x+a,d,[(z+.89*h+1.9*r,1.1*r),(z+.89*h+2.5*r,.3*r)],m,8)
    if watts:
        glows.append(((x,d-.02,z+.84*h),watts,.1))


# --- The two dams and the bridges -------------------------------------------------------------

group('10  •  Padot ja sillat')
b = city_parts()
x, d, t = KOSKI.at(S_YLA)
pato = Plot(b,x,d,0.,t-pi/2)
W, n = 2*LEVEYS_YLA, 5
bay = W/n
aukot = [(-W/2+(k+.5)*bay,bay-.28) for k in range(n)]
poikki = Plot(pato,0.,0.,0.,pi/2)       # looks along the dam: polygons in (v, w)
polygon(poikki,[(-1.1,-2.4),(1.1,-2.4),(1.1,-.5),(-.05,-.5),(-.4,-.7),(-.75,-1.02),(-1.,-1.45)],-W/2-.2,W+.4,'Graniitti tumma')
for k in range(n+1):
    u, e = -W/2+k*bay, .28 if 0 < k < n else .5
    pato.block(u,.5,-1.078,e,1.8,2.324,'Graniitti vaalea')
    rings(pato,[[(u-e/2,-.4,h),(u,-.4-.24*g,h),(u+e/2,-.4,h)] for h,g in ((-2.2,1.),(0.,1.),(.14,.2))],'Graniitti vaalea')
    if 0 < k < n:
        polygon(Plot(pato,u,0.,0.,pi/2),[(-1.5,-2.3),(-.5,-2.3),(-.5,-.36),(-.72,-.4),(-1.5,-1.44)],-.08,.16,'Graniitti')
for k,(c,w) in enumerate(aukot):        # the gates, each lifted a little differently
    up_ = (.06,.16,.02,.12,.08)[k]
    pato.block(c,.95,up_+.06,w+.06,.07,.52,'Pelti vihreä')
    for s in (-1,0,1):
        pato.block(c+s*w*.36,.9,up_+.06,.05,.05,.54,'Teräs')
    pato.block(c,.9,up_+.26,w+.02,.06,.05,'Teräs')
    # The steel lintel under the bridge separates the bright crest of
    # each fall from the road. Keep its shadow when the whitewater moves.
    pato.block(c,-.29,-.018,w+.05,.28,.249,'Teräs')
pato.block(0,.2,.15,W+1.4,1.2,.1,'Teräs')
pato.block(0,.2,.22,W+1.4,1.1,.05,'Kiveys')
for v in (-.33,.73):
    kaide(pato,(-W/2-.6,v,.24),(W/2+.6,v,.24),.34)
for u in (-W/2-.25,-.5*bay,.5*bay,W/2+.25):
    lyhty(pato,u,.73,.2,1.35)
for u in (-.9*bay,.9*bay):
    glows.append((pato.point(u,-1.3,1.),26.,.16))
b.draw('Palatsinraitin silta',0,0,0,edge=.008)
putous('Yläputous',pato,aukot,-.2,-1.63,1.3,(.76,1.))
for u,w in aukot:
    lamp('Yläkoski • kuohu',xyz(*pato.point(u,-2.61,-.18)),11.,.48,'83d4ff',xyz(*pato.point(u,-.71,-.8)))


def holvisilta(p, x, d, z, turn, L, w, n, *, vesi=-2.4, nousu=.98, paksu=.34, pilari=.3, kivi='Graniitti', reuna='Graniitti vaalea'):
    """A granite bridge on n arches, cutwaters on the piers."""
    q = Plot(p,x,d,z,turn)
    bay, base = L/n, vesi-z

    def alus(u):
        t = (u+L/2)%bay-bay/2
        half = (bay-pilari)/2
        if abs(t) >= half-1e-6 or abs(u) > L/2:
            return base
        return -paksu-nousu+nousu*sqrt(1-(t/half)**2)
    us, half = [], (bay-pilari)/2
    for k in range(n):
        mid = -L/2+(k+.5)*bay
        us += [mid-half-1e-4]+[mid+half*sin(-pi/2+pi*i/16) for i in range(17)]+[mid+half+1e-4]
    us = [-L/2-2.2]+us+[L/2+2.2]
    for a,c in zip(us,us[1:]):
        lo, hi = alus(a), alus(c)
        q.face([(a,-w/2,lo),(c,-w/2,hi),(c,-w/2,0),(a,-w/2,0)],kivi)
        q.face([(c,w/2,hi),(a,w/2,lo),(a,w/2,0),(c,w/2,0)],kivi)
        q.face([(a,w/2,lo),(c,w/2,hi),(c,-w/2,hi),(a,-w/2,lo)],'Graniitti tumma')
    q.block(0,0,-.03,L+4.4,w,.06,'Asfaltti')
    for s in (-1,1):
        q.block(0,s*(w/2+.02),-.02,L+4.4,.2,.16,reuna)
        q.block(0,s*(w/2-.37),.03,L+4.4,.58,.06,'Kiveys')
    for k in range(n):
        archivolt(q,-L/2+(k+.5)*bay,-w/2-.06,-paksu-nousu,half,nousu,.17,.1,reuna,16)
        polygon(q,[(u-L/2+(k+.5)*bay,h-paksu) for u,h in ((-.08,0.),(.08,0.),(.12,.24),(-.12,.24))],-w/2-.1,.12,reuna)
    for k in range(1,n):
        u = -L/2+k*bay
        rings(q,[[(u-.24,-w/2+.02,h),(u,-w/2-.5*g,h),(u+.24,-w/2+.02,h)]
                 for h,g in ((base,1.),(-paksu-nousu*.55,1.),(-paksu-nousu*.32,.06))],reuna)
        q.block(u,-w/2+.02,-.1-paksu/2-nousu*.12,.24,.1,paksu+nousu*.3,reuna)
    return q


b = city_parts()
x, d, _ = KOSKI.at(S_SILTA)
L, w = 2*leveys(-9.8)/cos(KATU)+.1, 2.5
silta = holvisilta(b,x,d,.12,KATU,L,w,6)
for s in (-1,1):
    v = s*(w/2-.02)
    kaide(silta,(-L/2-1.9,v,.06),(L/2+1.9,v,.06),.34,.17)
    for k in range(7):
        u = -L/2+k*L/6
        silta.block(u,v,.26,.2,.18,.42,'Graniitti vaalea')
        silta.block(u,v,.49,.26,.24,.06,'Graniitti vaalea')
        if k%2 == (s < 0):
            lyhty(silta,u,v,.5,1.25,2,watts=20. if s < 0 else 0.)
for k in range(6):
    u=-L/2+(k+.5)*L/6
    lamp('Satakunnansilta • holvi',xyz(*silta.point(u,-w/2-.32,-1.53)),13.,.28,
         'ffac68',xyz(*silta.point(u,-w/2+.34,-.43)))
b.draw('Satakunnansilta',0,0,0,edge=.008)

b = city_parts()
x, d, t = KOSKI.at(S_KESKI)
keski = Plot(b,x,d,0.,t-pi/2)
W, n = 2*LEVEYS_KESKI, 7
bay = W/n
aukot = [(-W/2+(k+.5)*bay,bay-.26) for k in range(n)]
poikki = Plot(keski,0.,0.,0.,pi/2)
polygon(poikki,[(-1.2,-3.8),(1.,-3.8),(1.,-2.4),(-.05,-2.4),(-.35,-2.6),(-.5,-2.78),(-.8,-2.82),(-1.1,-3.1)],-W/2-.2,W+.4,'Graniitti tumma')
for k in range(n+1):
    u = -W/2+k*bay
    keski.block(u,.1,-2.36,.26,1.3,3.,'Graniitti vaalea')
    rings(keski,[[(u-.13,-.55,h),(u,-.55-.24*g,h),(u+.13,-.55,h)] for h,g in ((-3.8,1.),(-1.05,1.),(-.88,.2))],'Graniitti vaalea')
keski.block(0,.1,-.8,W+1.4,1.1,.12,'Teräs')
keski.block(0,.1,-.72,W+1.4,1.,.05,'Kiveys')
for v in (-.38,.58):
    kaide(keski,(-W/2-.6,v,-.7),(W/2+.6,v,-.7),.34)
for i in range(4):
    lyhty(keski,(i-1.5)*W/3.4,.58,-.74,1.25,watts=(0.,16.,16.,0.)[i])
b.draw('Patosilta',0,0,0,edge=.008)
putous('Keskiputous',keski,aukot,-2.17,-2.87,1.3,(.69,1.),porras=1.)
for u,w in aukot:
    lamp('Keskikoski • kuohu',xyz(*keski.point(u,-2.57,-1.56)),7.,.46,'76dcff',xyz(*keski.point(u,-.65,-2.51)))

# --- The mills ---------------------------------------------------------------------------------

group('11  •  Finlayson')
b = city_parts()
q, h = tehdas(b,-7.4,-2.6,0.,KATU*.5,5.,6.2,5,storey=.78,along=False,rise=1.1)
f = Plot(q,0,-3.1,0.)                   # the gable: a round window and the name band
for k,(r,m,o) in enumerate(((.27,'Tiili vaalea',.012),(.22,'Lista',.02),(.19,'honey',.028))):
    f.face([(r*cos(a),-o,h+.42+r*sin(a)) for a in (2*pi*i/16 for i in range(16))],m)
for s in (-1,1):
    f.face([(s*1.15+u,-.014,h+.12+v) for u,v in ((-.2,0),(.2,0),(.2,.34),(-.2,.34))],'smoke')
for v in (-1.7,0.,1.7):                 # ventilators on the ridge
    lathe(q,0.,v,[(h+1.02,.13),(h+1.4,.13),(h+1.42,.22),(h+1.56,.05)],'Pelti harmaa',10)
q, h = tehdas(b,-14.2,7.6,0.,KATU,10.2,3.8,6,storey=.76,wall='Rappaus kerma',trim='Lista',roof='Pelti punainen',
              kaari=0.,pilarit=0,rise=1.,bay=.72)
for u in (-3.6,-1.2,1.2):
    q.block(u,-.3,h+1.02,.34,.42,.6,'Tiili')
    q.block(u,-.3,h+1.34,.42,.5,.07,'Graniitti vaalea')
v = tehdas(b,*q.point(4.,-2.3)[:2],0.,KATU,1.9,1.9,8,storey=.76,wall='Rappaus kerma',
           trim='Lista',roof='Pelti punainen',kaari=0.,pilarit=0,rise=0.,bay=.9)
aumattu(v[0],1.9,1.9,v[1]+.06,.75,'Pelti punainen')
q, h = tehdas(b,-15.4,-1.2,0.,KATU,7.4,4.8,4,storey=.8,wall='Tiili tumma',rise=.8)
for u in (-2.,2.):
    q.block(u,.3,h+.7,.3,.4,.6,'Tiili')
piippu(b,-5.7,6.1,0.,10.1)
b.draw('Finlayson',0,0,0,edge=.008)

group('12  •  Tampella')
b = city_parts()
x, d, t = KOSKI.at(KOSKI.station(-2.6),leveys(-2.6)+.7+1.9)
q, h = tehdas(b,x,d,0.,t-pi,11.6,3.8,5,storey=.78,rise=1.15)
f = Plot(q,5.8,0.,0.,pi/2)              # the gable towards the bridge
for r,m,o in ((.27,'Tiili vaalea',.012),(.22,'Lista',.02),(.19,'honey',.028)):
    f.face([(r*cos(a),-o,h+.44+r*sin(a)) for a in (2*pi*i/16 for i in range(16))],m)
for u in (-3.4,-.6,2.2):
    lathe(q,u,0.,[(h+1.07,.13),(h+1.44,.13),(h+1.46,.22),(h+1.6,.05)],'Pelti harmaa',10)
v = tehdas(b,*q.point(1.3,-2.15)[:2],0.,t-pi,1.7,1.1,6,storey=.78,rise=0.,pilarit=0,bay=.8)
aumattu(v[0],1.7,1.1,v[1]+.06,.5,'Pelti musta')
piippu(b,4.95,8.9,0.,10.4,r=.44)
b.draw('Tampella',0,0,0,edge=.008)

group('13  •  Vasen ranta')
b = city_parts()


def rannalla(d, o, side):
    """A plot beside the river: its front faces the water."""
    x, y, t = KOSKI.at(KOSKI.station(d),side*(leveys(d)+o))
    return x, y, t-pi if side > 0 else t


# Finlayson's power station of 1926, its tailrace below the arched windows.
x, d, t = rannalla(3.1,1.35,-1)
q, h = tehdas(b,x,d,0.,t-pi/2,2.1,4.3,1,storey=1.75,wall='Rappaus okra',trim='Lista',roof='Pelti musta',bay=.72,share=.56,
              kaari=.24,pilarit=1,along=False,rise=.62)
# The palace of the Nottbecks in its park.
q, h = talo(b,-8.7,14.4,0.,KATU*.6,2.9,2.2,2,wall='Rappaus valkoinen',katto='Pelti harmaa',storey=.68,rise=.55,bay=.56)
q.block(0,-1.2,h/2,1.1,.3,h,'Rappaus valkoinen')
polygon(q,[(-.62,h),(.62,h),(0,h+.42)],-1.4,.5,'Lista')
for u in (-.36,0.,.36):
    ikkuna(Plot(q,0,0,0),u,-1.35,1.1,.2,.42,'honey','Lista',.3,1,None)
q.block(0,0,h+.6,.9,.7,.5,'Rappaus valkoinen')
aumattu(q,.9,.7,h+.86,.3,'Pelti harmaa',.06)
# Plevna, the weaving shed of the first electric light, and the brick church of the mill.
sahakatto(b,-22.6,3.2,0.,KATU,5.6,5.4,5,1.5)
q, h = tehdas(b,-20.7,13.6,0.,KATU+pi/2,4.6,2.3,1,storey=1.7,bay=.8,share=.4,kaari=.4,rise=1.1,roof='Pelti musta',pilarit=1)
q.block(-2.4,0,1.7,1.,1.,4.4,'Tiili')
rings(q,[[(-2.4+a*s,c*s,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,s in ((3.9,.56),(4.1,.5),(5.6,.02))],'Pelti musta')
b.draw('Finlaysonin alue',0,0,0,edge=.008)

b = city_parts()
# Frenckell's paper mill south of the street, today theatres and offices.
z = maa(-8.,-19.)
q, h = tehdas(b,-8.6,-18.6,z,KATU,4.9,3.3,3,storey=.78,rise=1.)
piippu(b,-10.3,-14.6,maa(-10.,-15.),6.4,r=.33)
# The office block of 1936 and its neighbours along the west bank.
talo(b,-17.2,-12.6,maa(-17.,-12.),KATU,5.4,4.2,5,wall='Rappaus keltainen',katto='Pelti vihreä',shops=True,roof='mansardi',
     markiisi=('c9503f','f1e6d2'))
q, h = talo(b,-12.2,-26.6,maa(-12.,-26.),KATU,5.2,4.4,5,wall='Rappaus valkoinen',roof='tasa',katto='Asfaltti',piiput=0,shops=True,share=.66,bay=.86)
q, h = talo(b,-19.6,-23.4,maa(-19.,-23.),KATU,5.6,5.,4,wall='Rappaus roosa',katto='Pelti punainen',shops=True,
            markiisi=('4f7765','f1e6d2'))
torni(q,2.8,-2.5,.72,.88,h+.5,'Rappaus roosa','Pelti punainen',4)
# The theatre of 1912 on the square.
q, h = talo(b,-7.8,-31.6,maa(-8.,-31.),KATU,4.4,4.2,3,wall='Rappaus okra',roof='mansardi',katto='Pelti vihreä',storey=.74,bay=.76,
            shops=True,rise=1.2)
for s in (-1,1):
    q.block(s*1.75,-2.3,h/2+.2,.9,.34,h+.4,'Rappaus okra')
    aumattu(Plot(q,s*1.75,-2.2),.95,.6,h+.44,.4,'Pelti vihreä',.06)
talo(b,-14.4,-35.4,-1.5,KATU,6.,4.2,4,wall='Rappaus vihreä',katto='Pelti musta',shops=True)
b.draw('Länsiranta',0,0,0,edge=.008)

group('14  •  Oikea ranta')
b = city_parts()
# Tampella's power station of 1916 and the three gables of Vapriikki.
x, d, t = rannalla(5.6,1.3,1)
tehdas(b,x,d,0.,t+pi/2,2.1,3.,1,storey=1.8,wall='Rappaus kerma',trim='Lista',roof='Pelti punainen',bay=.72,share=.56,kaari=.24,
       pilarit=1,along=False,rise=.62)
for k in range(3):
    q, h = tehdas(b,3.95+2.05*k,12.6-.53*k,0.,KATU,2.,4.6,1,storey=1.55,bay=.62,share=.5,kaari=.22,along=False,rise=.95,
                  roof='Pelti harmaa',pilarit=0,saumat=.34)
    f = Plot(q,0,-2.3)
    arch(f,0,-.02,h+.14,.62,.52,.3,'Tiili vaalea',8)
    arch(f,0,-.03,h+.17,.52,.45,.26,'honey',8)
    q.block(0,.3,h+.86,.5,2.6,.4,'Teräs')
    q.block(0,.3,h+1.08,.6,2.7,.06,'Pelti harmaa')
q, h = tehdas(b,13.9,-5.6,0.,KATU,5.6,3.4,3,storey=.8,rise=.95,roof='Pelti punainen')
sahakatto(b,13.4,1.2,0.,KATU,5.8,4.8,5,1.5,katto='Pelti musta')
talo(b,19.7,.4,0.,KATU,4.8,3.8,5,wall='Rappaus okra',katto='Pelti punainen')
talo(b,12.2,8.6,0.,KATU,4.8,3.2,5,wall='Rappaus valkoinen',roof='tasa',katto='Asfaltti',piiput=0,parvekkeet=(1,3,5),share=.5)
talo(b,18.4,8.,0.,KATU,4.6,3.2,7,wall='Rappaus harmaa',roof='tasa',katto='Asfaltti',piiput=0,parvekkeet=(0,2,4,6),share=.5)
talo(b,12.8,14.6,0.,KATU,4.8,3.2,5,wall='Tiili vaalea',roof='tasa',katto='Asfaltti',piiput=0,parvekkeet=(1,4),share=.5)
talo(b,18.8,14.2,0.,KATU,4.4,3.2,6,wall='Rappaus kerma',roof='tasa',katto='Asfaltti',piiput=0,parvekkeet=(1,3,5),share=.5)
# The fire station of 1908 with its hose tower.
q, h = talo(b,20.4,-9.4,0.,KATU,4.6,3.4,3,wall='Rappaus keltainen',katto='Pelti punainen',shops=True)
q.block(-2.,.2,2.9,1.1,1.1,5.8,'Rappaus keltainen')
for a in (0.,pi/2):
    f = Plot(q,-2.,.2,0.,a)
    for c in (-.24,.24):
        ikkuna(f,c,-.55,4.7,.24,.6,'honey','Lista',.3,1,None)
    f.block(0,-.56,4.4,1.2,.06,.08,'Lista')
rings(q,[[(-2.+s*a,.2+s*c,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,s in ((5.8,.72),(5.86,.7),(6.2,.42),(6.9,.3),(7.6,.02))],'Pelti vihreä')
b.draw('Tampellan alue',0,0,0,edge=.008)

b = city_parts()
# The middle power station of 1932 beside Koskipuisto.
x, d, t = rannalla(-26.6,1.7,1)
q, h = tehdas(b,x,d,maa(x,d),t+pi/2,2.6,4.2,1,storey=1.7,wall='Rappaus valkoinen',trim='Lista',roof='Pelti harmaa',bay=.66,share=.6,
              kaari=0.,pilarit=1,rise=0.)
q, h = talo(b,14.8,-18.4,maa(14.,-18.),KATU,5.2,4.4,6,wall='Rappaus kerma',katto='Pelti vihreä',shops=True,storey=.6)
q.block(0,-2.3,1.02,2.2,.6,.07,'Teräs')
talo(b,20.8,-20.6,maa(20.,-20.),KATU,5.4,4.4,5,wall='Rappaus roosa',katto='Pelti punainen',shops=True,roof='mansardi')
q, h = talo(b,18.6,-29.4,maa(18.,-29.),KATU,5.6,4.6,5,wall='Rappaus valkoinen',katto='Pelti musta',shops=True,
            markiisi=('3f6a8f','f1e6d2'))
torni(q,-2.8,-2.3,.72,.88,h+.5,'Rappaus valkoinen','Pelti vihreä',5)
talo(b,18.8,-38.8,-1.5,KATU,6.,4.6,4,wall='Rappaus keltainen',katto='Pelti punainen',shops=True)
b.draw('Itäranta',0,0,0,edge=.008)

group('15  •  Kadut ja Koskipuisto')
surface('Sora','d9c6a4',.92,texture=('bda782',(2.6,2.6,2.6),.008))
surface('Nurmikko','7f9c4a',.93,texture=('5d7a37',(1.5,1.5,1.5),.03))
surface('Puu','a9825c',.7,texture=('7f5c3d',(.7,3.2,2.),.01))
suunta = cos(KATU),sin(KATU)


def nauha(p, points, lo, hi, m, nosto=.02, askel=1.):
    """A strip between two offsets from a line on the map, laid on the ground."""
    way = []
    for (a,b),(c,d) in zip(points,points[1:]):
        n = max(1,round(hypot(c-a,d-b)/askel))
        way += [(lerp(a,c,i/n),lerp(b,d,i/n)) for i in range(n)]
    way.append(points[-1])
    rows = []
    for i,(x,d) in enumerate(way):
        (a,b),(c,e) = way[max(0,i-1)],way[min(len(way)-1,i+1)]
        l = hypot(c-a,e-b)
        nx, nd = (e-b)/l, -(c-a)/l          # to the right of the way
        rows.append([(x+o*nx,d+o*nd,maa(x+o*nx,d+o*nd)+nosto) for o in (lo,hi)])
    for (a,b),(c,d) in zip(rows,rows[1:]):
        p.face([a,b,d,c],m)


def laatta(p, points, m, nosto=.03, askel=1.2, reuna=None):
    """A convex, counterclockwise patch that follows the slope of the ground."""
    lo, hi = min(d for _,d in points), max(d for _,d in points)

    def cut(poly, level, keep):
        out = []
        for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
            if keep*(b-level) >= 0:
                out.append((a,b))
            if (b-level)*(d-level) < 0:
                out.append((a+(c-a)*(level-b)/(d-b),level))
        return out
    k = lo
    while k < hi-1e-6:
        slab = cut(cut(points,k,1),min(hi,k+askel),-1)
        if len(slab) > 2:
            p.face([(x,d,maa(x,d)+nosto) for x,d in slab],m)
        k += askel
    if reuna:
        for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
            n = max(1,round(hypot(c-a,d-b)/askel))
            for i in range(n):
                (x,y),(u,v) = ((lerp(a,c,j/n),lerp(b,d,j/n)) for j in (i,i+1))
                p.tube((x,y,maa(x,y)+nosto),(u,v,maa(u,v)+nosto),.035,reuna,n=4)


def kadulla(s, v=0.):
    """A point on Satakunnankatu, s metres along it from the middle of the bridge."""
    x, d = KOSKI.at(S_SILTA)[:2]
    return x+s*suunta[0]-v*suunta[1], d+s*suunta[1]+v*suunta[0]


b = city_parts()
L = leveys(-9.8)/cos(KATU)+2.3
hameen = KOSKI.at(KOSKI.station(-39.3))[:2]
aleksis = [(-11.6+.266*(d+10.),d) for d in (-40.,-34.,-28.,-22.,-16.,-9.)]
for a,c in ((-38.,-L),(L,38.)):
    nauha(b,[kadulla(a),kadulla(c)],-.68,.68,'Asfaltti',.02)
    for s in (-1,1):
        nauha(b,[kadulla(a),kadulla(c)],*sorted((s*.68,s*.76)),'Graniitti vaalea',.05)
    for i in range(int((c-a)/1.1)):
        s = a+.4+1.1*i
        nauha(b,[kadulla(s),kadulla(s+.5)],-.02,.02,'Lista',.034)
nauha(b,aleksis,-.6,.6,'Asfaltti',.025)
for s in (-1,1):
    nauha(b,aleksis[:-1]+[(aleksis[-1][0]-.02,-10.2)],*sorted((s*.6,s*.67)),'Graniitti vaalea',.05)
for s in (-9.6,9.4):                        # crossings at both ends of the bridge
    for i in range(6):
        v = -.55+.22*i
        nauha(b,[kadulla(s-.3,v),kadulla(s+.3,v)],-.05,.05,'Lista',.036)

# Koskipuisto between the river and the hotel: gravel walks around the lawns.
puisto = [(7.45,-37.),(14.6,-37.6),(14.6,-24.4),(11.7,-21.6),(11.3,-14.2),(8.1,-13.5)]
laatta(b,puisto,'Sora',.03,1.2,'Graniitti vaalea')
b.draw('Kadut',0,0,0)
b = city_parts()
for lawn in ([(8.5,-14.4),(8.3,-18.),(10.4,-18.6),(10.8,-15.2)],
             [(8.3,-19.),(8.2,-23.2),(9.4,-23.6),(11.,-22.4),(10.8,-19.8)],
             [(10.4,-24.2),(10.6,-28.),(13.9,-28.4),(13.9,-25.),(11.7,-23.2)],
             [(8.2,-30.),(8.2,-35.8),(10.2,-36.),(10.4,-32.6),(9.6,-30.2)],
             [(12.4,-29.4),(12.9,-32.6),(11.4,-36.2),(13.9,-36.4),(13.9,-29.4)]):
    area = sum(a*e-c*d for (a,d),(c,e) in zip(lawn,lawn[1:]+lawn[:1]))
    laatta(b,lawn if area > 0 else lawn[::-1],'Nurmikko',.06,1.2)
b.draw('Koskipuiston nurmet',0,0,0)

group('16  •  Hämeensilta ja ranta')


def patsas(p, x, d, z, h, asento):
    """One of the four bronze figures of Hämeensilta on its granite pedestal."""
    p.block(x,d,z+.3,.46,.46,.6,'Punagraniitti')
    p.block(x,d,z+.62,.54,.54,.07,'Punagraniitti')
    z += .65
    m = 'bronze'
    for s in (-1,1):
        p.tube((x+s*.09*h,d-.02*h*s,z),(x+s*.05*h,d,z+.47*h),.045*h,m,.07*h,6)
    lathe(p,x,d,[(z+.44*h,.09*h),(z+.52*h,.105*h),(z+.62*h,.085*h),(z+.76*h,.125*h),(z+.83*h,.07*h),(z+.87*h,.035*h)],m,8)
    lathe(p,x,d,[(z+.86*h,.035*h),(z+.9*h,.062*h),(z+.96*h,.062*h),(z+1.*h,.03*h)],m,8)
    kadet = {'neito': ((.2,.55),(-.2,.55)), 'veronkantaja': ((.24,.6),(-.16,.78)),
             'eränkävijä': ((.17,.98),(-.2,.52)), 'kauppias': ((.22,.7),(-.22,.7))}[asento]
    for s,(o,k) in zip((1,-1),kadet):
        p.tube((x+s*.12*h,d,z+.79*h),(x+.6*(o+s*.14)*h,d-.05*h,z+.5*(k+.72)*h),.035*h,m,.03*h,5)
        p.tube((x+.6*(o+s*.14)*h,d-.05*h,z+.5*(k+.72)*h),(x+o*h,d-.09*h,z+k*h),.03*h,m,.024*h,5)
    if asento == 'kauppias':
        lathe(p,x,d-.1*h,[(z+.62*h,.07*h),(z+.72*h,.1*h),(z+.79*h,.04*h)],m,7)
    if asento == 'eränkävijä':
        p.tube((x+.17*h,d-.09*h,z+.2*h),(x+.17*h,d-.09*h,z+1.2*h),.014*h,m,n=4)
    if asento == 'neito':
        p.tube((x-.2*h,d,z),(x-.2*h,d-.05*h,z+.56*h),.05*h,m,.03*h,6)


def ratikka(p, s0, v, paikka, z, l=1.34, n=5, w=.5):
    """The red tram, n modules long. paikka(s, v) is a point on its track."""
    for i in range(n):
        s = s0+i*l
        (x,d),(X,D) = paikka(s+.02,v),paikka(s+l-.02,v)
        q = Plot(p,(x+X)/2,(d+D)/2,z,atan2(D-d,X-x))
        a, e = l/2-.03, w/2
        ends = [(-a,-e),(a,-e),(a,e),(-a,e)]
        if i == 0:
            ends = [(-a,-.3*e),(-a+.16,-.86*e),(-a+.4,-e),(a,-e),(a,e),(-a+.4,e),(-a+.16,.86*e),(-a,.3*e)]
        if i == n-1:
            ends = [(-a,-e),(a-.4,-e),(a-.16,-.86*e),(a,-.3*e),(a,.3*e),(a-.16,.86*e),(a-.4,e),(-a,e)]
        def taso(k, c):
            return [(k*u,k*y,c) for u,y in ends]
        rings(q,[taso(.97,.07),taso(1.,.1),taso(1.,.3)],'b3262c')
        rings(q,[taso(.985,.3),taso(.985,.55)],'smoke')
        rings(q,[taso(1.,.55),taso(1.,.62),taso(.93,.67)],'b3262c')
        q.block(0,0,.72,.7*l,.62*w,.1,'d8d5cf')
        for k in range(4):
            u = (k-1.5)*.27*l/1.34
            for t in (-1,1):
                q.block(u,t*(e+.001),.425,.19,.012,.2,'honey' if (k+i)%3 else 'amber')
        if i%2 == 0:
            q.block(0,-e-.006,.33,.26,.012,.46,'cool')
        if i < n-1:
            q.block(l/2,0,.36,.09,.86*w,.5,'iron')
    x, d = paikka(s0+.5*n*l,v)
    p.tube((x-.2,d,z+.77),(x,d,z+1.02),.012,'iron',n=4)
    p.tube((x+.2,d,z+.77),(x,d,z+1.02),.012,'iron',n=4)


def bussi(p, x, d, z, turn, l=2.5, w=.52, m='2f63a6'):
    q = Plot(p,x,d,z,turn)
    a, e = l/2, w/2
    def taso(k, c):
        return [(k*u,k*y,c) for u,y in ((-a,-.9*e),(-a+.06,-e),(a-.12,-e),(a,-.8*e),(a,.8*e),(a-.12,e),(-a+.06,e),(-a,.9*e))]
    rings(q,[taso(.98,.09),taso(1.,.14),taso(1.,.3)],m)
    rings(q,[taso(.985,.3),taso(.98,.54)],'smoke')
    rings(q,[taso(1.,.54),taso(.99,.62),taso(.94,.66)],'f1efe8')
    for s in (-1,1):
        for k in range(8):
            q.block(-a+.24+.28*k,s*(e-.003),.42,.22,.012,.19,'honey' if k%3 else 'amber')
        for u in (-.6*a,.62*a):
            q.tube((u,s*(e-.04),.1),(u,s*(e+.012),.1),.1,'iron',n=10)


valo = surface('Valoviikot','bda987',.4,.19).node_tree.nodes['Principled BSDF']
valo.inputs['Emission Color'].default_value = color('ffde8e')
for frame,phase in moments:
    key(valo.inputs['Emission Strength'],'default_value',dict(day=0.,evening=.36,dusk=3.1,night=5.2,dawn=.73)[phase],frame)


def hevonen(q,x,y,k,step):
    """A galloping horse in bent wire for the Festival of Light on Hämeensilta."""
    f = Plot(q,x,y,.542,0,k)
    # The back and forelegs trade places in successive strides.
    lines = [
        [(-.85,.49),(-.65,.78),(-.43,.84),(-.23,.79),(.08,.79),(.39,1.08),
         (.54,1.12),(.63,1.26),(.65,1.09),(.94,.91),(.88,.798),(.609,.846),
         (.524,.535),(.343,.463),(.059,.454),(-.231,.511),(-.412,.364)],
        [(-.44,.82),(-.57,.69),(-.56,.536),(-.729,.365),(-1.055,.193),(-1.131,.218)],
        [(-.53,.808),(-.88,.866),(-1.121,.72),(-.87,.755),(-.66,.671)],
        [(.127,.836),(.21,1.016),(.384,1.118),(.513,1.111)],
        [(-.413,.367),(-.68+.26*step,.173),(-.87+.41*step,.03)],
        [(.452,.491),(.76,.491+.11*step),(1.062,.364+.22*step)],
        [(.266,.447),(.572,.344),(.542+.2*step,.124),(.64+.2*step,.079)]]
    for line in lines:
        for (a,b),(c,d) in zip(line,line[1:]):
            f.tube((a,0,b),(c,0,d),.023,'Valoviikot',n=5)
    for s in (-1,1):
        f.vertical(s*.389,.014,-.08,.51,.011,'Teräs',n=4)


punainen = dict(kivi='Punagraniitti',reuna='Punagraniitti')
b = city_parts()
x, d = hameen
L = 2*leveys(d)/cos(KATU)+.1
HAME = -1.42
hame = holvisilta(b,x,d,HAME,KATU,L,3.8,1,vesi=-3.6,nousu=1.36,paksu=.36,pilari=.7,**punainen)


def hameella(s, v=0.):
    return hame.point(s,v)[:2]


for s in (-1,1):
    v = s*(3.8/2-.03)
    hame.block(0,v,.24,L+3.8,.14,.36,'Punagraniitti')
    hame.block(0,v,.44,L+3.9,.22,.07,'Graniitti vaalea')
    for u,k in zip((-.31*L,.31*L),(('neito','veronkantaja'),('eränkävijä','kauppias'))[s > 0]):
        patsas(hame,u,v,.0,.95,k)
    for u in (-L/2-.4,0.,L/2+.4):
        lyhty(hame,u,v,.46,1.5,2,watts=18. if u and s > 0 else 0.)
for i,fraction in enumerate((-.424,-.159,.159,.424)):
    hevonen(hame,fraction*L,-1.88,.949 if abs(fraction)<.2 else .813,i%2)
    lamp('Hämeensilta • valo',xyz(*hame.point(fraction*L,-2.17,1.025)),5.,.18,'ffd084')
for v in (-.44,.44):                        # the track of the tram
    for o in (-.14,.14):
        hame.block(0,v+o,.006,L+4.2,.03,.02,'Pelti harmaa')
nauha(b,[hameella(-34.),hameella(-L/2-2.1)],-1.35,1.35,'Asfaltti',.03)
nauha(b,[hameella(L/2+2.1),hameella(34.)],-1.35,1.35,'Asfaltti',.03)
b.draw('Hämeensilta',0,0,0,edge=.008)
b = city_parts()
ratikka(b,-5.2,.44,hameella,HAME+.02)
bussi(b,*kadulla(3.2,-.33),.13,KATU+pi)
bussi(b,*kadulla(-15.4,.34),.03,KATU)
b.draw('Ratikka ja bussit',0,0,0)
autot = Random(33)
varit = ('e9e6df','8f959b','34506b','a63a32','2d3136','c9b48a','55705c')
for s,v in ((-3.8,-.33),(.2,.34),(-22.,-.33),(-19.4,-.33),(10.8,.34),(14.6,-.33),(17.4,.34),(-11.6,-.33)):
    pinta = .14 if abs(s) < leveys(-9.8)+2. else .03+maa(*kadulla(s,v))
    saloon('Auto',*kadulla(s,v),pinta,.92,KATU+(0. if v > 0 else pi),autot.choice(varit))
for i in (0,1,3,4):
    x, d = aleksis[1][0]+.266*(i*4.4+1.)+(.3 if i%2 else -.3), -33.+4.4*i
    saloon('Auto',x,d,maa(x,d)+.035,.92,atan2(.966,.257)+(0. if i%2 else pi),autot.choice(varit))

# The terraces on the west bank, wooden steps down to the pool.
b = city_parts()
askelmat, alku, loppu = 5, -34.4, -27.6
rows = []
for s in steps(KOSKI.station(alku),KOSKI.station(loppu),.6):
    d = KOSKI.at(s)[1]
    row = []
    for k in range(askelmat+1):
        z = lerp(maa(0,d)+.02,-3.18,k/askelmat)
        for o in (k*.42,(k+1)*.42):
            x, y, _ = KOSKI.at(s,-(leveys(d)-o+.3))
            row.append((x,y,z))
    x, y, _ = KOSKI.at(s,-(leveys(d)-(askelmat+1)*.42+.3))
    row.append((x,y,-3.7))
    rows.append(row)
for i,m in ((j,'Puu' if j%2 == 0 else 'Graniitti vaalea') for j in range(2*askelmat+2)):
    for a,c in zip(rows,rows[1:]):
        b.face([a[i],a[i+1],c[i+1],c[i]],m)
for row,s in ((rows[0],1),(rows[-1],-1)):
    x, y, _ = row[0]
    b.face(([(x,y,-3.7)]+row[::-1] if s > 0 else row+[(x,y,-3.7)]),'Graniitti')
b.draw('Rantaportaat',0,0,0)

# Parasols on the terrace of the theatre, and in the park.
b = city_parts()
for i,(x,d) in enumerate([(-6.3+.9*(i%2),-28.6-1.02*i) for i in range(6)]+[(8.9,-22.),(9.9,-20.6),(12.6,-22.6),(13.6,-23.4)]):
    z = maa(x,d)+.02
    b.vertical(x,d,z,z+.72,.014,'Teräs',n=5)
    lathe(b,x,d,[(z+.56,.44),(z+.585,.44),(z+.74,.03)],('f3ead6','c9503f','f3ead6','4f7765')[i%4],8,pi/8)
    lathe(b,x,d,[(z,.05),(z+.26,.04),(z+.27,.17),(z+.29,.17)],'Puu',8)
    for a in (.4,2.5,4.6):
        b.block(x+.29*cos(a),d+.29*sin(a),z+.11,.12,.12,.22,'Puu')
# Fountain and benches of Koskipuisto.
z = maa(11.4,-30.8)
lathe(b,11.4,-30.8,[(z,1.05),(z+.2,1.05),(z+.24,1.12),(z+.28,1.05),(z+.28,.94),(z+.14,.94)],'Graniitti vaalea',24,caps=False)
lathe(b,11.4,-30.8,[(z+.18,.95),(z+.181,.95)],'cool',24)
lathe(b,11.4,-30.8,[(z,.16),(z+.4,.12),(z+.46,.42),(z+.54,.44),(z+.56,.4),(z+.54,.1),(z+.78,.05)],'Graniitti vaalea',14)
for k in range(9):
    a = 2*pi*k/9
    c = [(11.4+r*cos(a),-30.8+r*sin(a),z+h) for r,h in ((.03,.78),(.16,1.06),(.32,.98),(.5,.55),(.58,.2))]
    for u,v in zip(c,c[1:]):
        b.tube(u,v,.016,'f4f7f6',n=4)
for x,d,a in ((7.8,-16.6,pi/2),(7.7,-19.8,pi/2),(7.8,-31.4,pi/2),(7.9,-33.8,pi/2),(11.2,-23.,.4),(10.6,-24.4,-.2),(12.6,-29.,0.)):
    q = Plot(b,x,d,maa(x,d)+.03,a)
    q.block(0,0,.17,.62,.18,.03,'Puu')
    q.block(0,.1,.3,.62,.03,.14,'Puu')
    for u in (-.24,.24):
        q.block(u,0,.08,.04,.18,.17,'Teräs')
# Kayaks on the pond above the dam and an angler on a stone below the middle dam.
for x,d,a,m in ((-1.2,14.6,1.2,'d9a53a'),(-2.6,16.2,1.6,'c9503f')):
    q = Plot(b,x,d,YLA+.02,a)
    rings(q,[[(1.*u*k,.13*v*k,c) for u,v in ((-1,0),(-.45,-.8),(.45,-.8),(1,0),(.45,.8),(-.45,.8))] for c,k in ((-.05,.8),(.04,1.),(.09,.9))],m)
    q.vertical(0,0,.06,.36,.07,'f1e6d2',.09,7)
    q.vertical(0,0,.36,.47,.05,'ebad87',.05,7)
    q.tube((-.12,-.5,.16),(.12,.5,.34),.011,'Puu',n=4)
for x,d,k in ((-2.7,-28.2,1.),(5.1,-28.,-1.)):
    kivi(b,x,d,-3.4,.42,.34,.42,kivet)
    b.tube((x,d,-2.98),(x,d,-2.74),.05,'4a595f',.06,6)
    b.tube((x,d,-2.74),(x,d,-2.56),.065,'5e7f63',.05,6)
    b.tube((x,d,-2.55),(x,d,-2.46),.04,'ebad87',.04,6)
    b.tube((x+.05*k,d-.05,-2.66),(x+.72*k,d-.5,-2.2),.009,'iron',.004,4)
b.draw('Puiston kalusteet',0,0,0)

# Railings on the river walls, and the line of floats that keeps boats from the dam.
b = city_parts()
for side in (-1,1):
    for a,c in ((-36.2,-25.8),(-23.2,-11.4),(-8.1,5.6)):
        if side < 0 and a < -30.:
            a = -27.
        line = [q for q in ranta(side,.17,a,c,1.2)]
        for (x,d),(u,v) in zip(line,line[1:]):
            kaide(b,(x,d,maa(x,d)+.12),(u,v,maa(u,v)+.12),.3,.2,post=1.2)
for i in range(23):
    t = i/22
    x, d = lerp(edge(-1,11.6)+.2,edge(1,9.6)-.2,t), lerp(11.6,9.6,t)+1.1*sin(pi*t)
    lathe(b,x,d,[(YLA-.05,.05),(YLA+.02,.085),(YLA+.08,.04)],'e08a2c',7)
b.draw('Rantakaiteet',0,0,0)


def siniristi(x, d, z, h, w=.9):
    """The Finnish flag on a white pole."""
    p = city_parts()
    p.vertical(0,0,0,h,.022,'f3efe6',.014,6)
    lathe(p,0,0,[(h,.03),(h+.05,.03),(h+.07,.005)],'bronze',6)
    p.draw('Lipputanko',x,d,z)
    p, cols, rows, k = city_parts(), 18, 11, .61
    def at(i, j):
        u = i/cols
        return .02+w*u, .05*w*sin(7.*u+.5*j/rows)*u**.6, h-.04-k*w*j/rows-.06*w*u*u
    for i in range(cols):
        for j in range(rows):
            m = '1f3f86' if 5 <= i < 8 or 4 <= j < 7 else 'f7f7f4'
            p.face([at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)],m)
    ob = p.draw('Suomen lippu',x,d,z)
    ob['breeze'] = 1


siniristi(11.3,-13.4,maa(11.,-13.),4.2)
siniristi(-6.9,-36.6,-1.5,4.4)

# South of the bridge: the old library on the west bank, brick blocks and a red timber house on the east one.
surface('Punamulta','a5432f',.86,texture=('81321f',(.9,3.4,2.2),.01))
b = city_parts()
talo(b,-14.8,-49.6,-1.5,KATU,6.6,4.8,3,wall='Rappaus keltainen',katto='Pelti vihreä',storey=.74,rise=1.1)
talo(b,-13.6,-58.4,-1.5,KATU,6.8,4.6,3,wall='Rappaus kerma',katto='Pelti punainen',shops=True,rise=1.)
talo(b,15.2,-51.4,-1.5,KATU,6.4,4.6,4,wall='Tiili',katto='Pelti musta',shops=True,trim='Tiili vaalea')
talo(b,13.6,-60.6,-1.5,KATU,6.6,4.6,3,wall='Rappaus okra',katto='Pelti harmaa',shops=True)
talo(b,8.7,-57.,-1.5,KATU+pi/2,3.2,2.1,1,wall='Punamulta',roof='harja',katto='Pelti musta',storey=.6,rise=.86,piiput=1)
b.draw('Eteläranta • talot',0,0,0)
b = city_parts()
etela = ([(-10.6,-55.6),(-6.6,-55.6),(-6.6,-48.6),(-10.8,-48.6)], [(-9.6,-64.),(-6.6,-64.),(-6.6,-57.4),(-9.6,-57.4)],
         [(6.4,-54.2),(11.,-54.8),(11.2,-51.8),(6.4,-51.2)], [(6.2,-64.),(9.2,-64.),(9.2,-59.4),(6.2,-59.4)])
for lawn in etela:
    laatta(b,lawn,'Nurmikko',.05,1.2,'Graniitti vaalea')
b.draw('Etelärannan nurmet',0,0,0)
for lawn in etela:                          # beds along the promenade
    x = max(x for x,_ in lawn)-.5 if lawn[0][0] < 0 else min(x for x,_ in lawn)+.5
    lo, hi = min(d for _,d in lawn), max(d for _,d in lawn)
    for k in range(max(1,int((hi-lo)/1.7))):
        city_planter(x,lo+.95+1.7*k,-1.44,1.2,.42,.2,rot=pi/2)
b = city_parts()
kojut = Random(1929)
for i in range(7):                          # market stalls under striped awnings
    x, d = 7.1+1.75*(i%4)+.3*(i//4), -47.5-.27*1.75*(i%4)-2.1*(i//4)
    q, m = Plot(b,x,d,-1.47,KATU), ('c9503f','4f7765','34506b','d9a53a')[i%4]
    q.block(0,0,.2,1.02,.5,.36,'Puu')
    for k in range(9):
        q.block(-.42+.105*k,-.06,.42,.09,.3,.09,kojut.choice(('c9503f','e2ad55','7f9c4a','f1e6d2','8d5f86','d98a70')))
    for u in (-.54,.54):
        for v in (-.3,.3):
            q.vertical(u,v,0,.86,.016,'Teräs',n=4)
    for k in range(6):
        u = -.6+.2*k
        q.face([(u,-.46,.8),(u+.2,-.46,.8),(u+.2,.08,.98),(u,.08,.98)],m if k%2 else 'f3ead6')
        q.face([(u,.08,.98),(u+.2,.08,.98),(u+.2,.44,.84),(u,.44,.84)],m if k%2 else 'f3ead6')
for x,d,a in ((-6.1,-49.6,-pi/2),(-6.1,-52.8,-pi/2),(-6.1,-58.6,-pi/2),(-6.1,-61.4,-pi/2),(5.9,-52.6,pi/2),(5.8,-60.4,pi/2),(-9.,-46.6,KATU),(-11.6,-54.6,KATU)):
    q = Plot(b,x,d,-1.47,a)
    q.block(0,0,.17,.62,.18,.03,'Puu')
    q.block(0,.1,.3,.62,.03,.14,'Puu')
    for u in (-.24,.24):
        q.block(u,0,.08,.04,.18,.17,'Teräs')
for x,d,a,l,m in ((-2.95,-45.4,1.6,2.1,'f1e6d2'),(-2.9,-48.2,1.55,1.8,'34506b'),(5.5,-46.6,1.54,2.,'c9503f'),(1.4,-49.2,1.15,1.5,'d9a53a')):
    q = Plot(b,x,d,ALA+.02,a)
    rings(q,[[(.5*l*u*k,.17*l*v*k,c) for u,v in ((-1,-.62),(-.3,-1),(.5,-.8),(1,0),(.5,.8),(-.3,1),(-1,.62))] for c,k in ((-.08,.8),(.1,.96),(.24,1.),(.24,.9),(.12,.86))],m)
    for u in (-.22*l,.1*l):
        q.block(u,0,.17,.12*l,.27*l,.03,'Puu')
    if l > 1.9:
        q.block(.16*l,0,.3,.26*l,.22*l,.2,'Lista')
        q.block(.16*l,0,.33,.27*l,.225*l,.09,'cool')
b.draw('Eteläranta • tori ja veneet',0,0,0)


group('17  •  Koivut ja lehmukset')
surface('Tuohi','e9e5da',.7,texture=('6f6a63',(3.,3.,9.),.01))
surface('Männyn runko','b0704a',.85,texture=('7a4c35',(3.,3.,3.),.02))
crowns = Batch([foliage('Lehti '+h,h) for h in
                ('35542f','48702f','5f8a38','7ea046','9db758','56803a','86ab4c','b0c665','2f5138','416b45','27452f','3d6340')])
twigs, wood = city_parts(), Random(1923)
koivunlehti, lehmuksenlehti, vaahteranlehti, havu = (5,6,3,7), (0,1,2,3), (8,9,2,6), (10,8,11,9)


def tupsu(p, r, h, savy, n, leaf=1.):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(savy[1:] if u > .15 else savy[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(savy[1:] if u > -.1 else savy[:2]))


def koivu(x, d, h, z=None):
    """A silver birch: a white stem and fine, hanging twigs."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    a, k = wood.uniform(0,6.3), wood.uniform(.01,.04)*h
    def runko(t):
        return x+k*sin(3.*t)*cos(a), d+k*sin(3.*t)*sin(a), z+h*t
    for i in range(5):
        twigs.tube(runko(.19*i-.01),runko(.19*(i+1)),.021*h*(1-.17*i),'Tuohi',.021*h*(.83-.17*i),6)
    for j in range(24):
        t = (j+.5)/24
        a = 2.4*j+wood.uniform(-.2,.2)
        w = h*.2*sin(pi*(.16+.76*t))**.8*(1.12-.4*t)*wood.uniform(.8,1.1)
        X, D, _ = runko(.3+.6*t)
        c = X+w*cos(a), D+w*sin(a), z+h*(.36+.58*t)
        if j%2 == 0:
            twigs.tube(runko(.22+.62*t),c,.007*h,'Tuohi',.003*h,3)
        tupsu(xyz(*c),h*.092,h*.07,koivunlehti,6)
        for i in range(3):
            b = a+wood.uniform(-1.1,1.1)
            q = xyz(c[0]+.06*h*cos(b),c[1]+.06*h*sin(b),c[2]-.01*h)
            out, side = xyz(cos(b),sin(b),0), xyz(-sin(b),cos(b),0)
            for _ in range(wood.randint(3,6)):
                e = q-up*.034*h+out*wood.uniform(-.004,.01)*h
                for s in (-1,1):
                    tip = e+side*s*.02*h-up*.016*h+out*wood.uniform(-.008,.012)*h
                    mid = q.lerp(tip,.55)
                    crowns.face([q,mid-out*.007*h,tip,mid+out*.007*h],wood.choice(koivunlehti))
                q = e
    span.finish()


def lehtipuu(x, d, h, savy=lehmuksenlehti, spread=1., sprigs=26, n=13, z=None, leaf=.8):
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        tupsu(xyz(*c),k*spread,k,savy,n,leaf)
    span.finish()


def manty(x, d, h, z=None):
    """A lakeside pine: a bare red stem under flat clouds of needles."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x+.03*h,d,z+.6*h),.024*h,'Bark',.017*h,6)
    twigs.tube((x+.03*h,d,z+.6*h),(x+.02*h,d,z+.94*h),.017*h,'Männyn runko',.006*h,6)
    for j in range(13):
        t, a = (j+.5)/13, 2.4*j
        w = h*.23*(1.05-.75*t)*wood.uniform(.75,1.1)
        c = x+w*cos(a), d+w*sin(a), z+h*(.52+.45*t)
        twigs.tube((x+.03*h,d,z+h*(.46+.42*t)),c,.009*h,'Männyn runko',.004*h,4)
        tupsu(xyz(*c),h*.125,h*.045,havu,13,.8)
    span.finish()


def lehto(nimi='Crown clusters'):
    """Hand the finished trees over to Blender."""
    global twigs
    twigs.draw(nimi+' • branches',0,0,0)
    twigs = city_parts()
    crowns.flush(nimi)['breeze'] = .34


# The park of the palace and the slope of Näsinpuisto.
for x,d,h in ((-6.3,9.6,2.7),(-7.,12.,3.),(-7.6,16.4,2.8),(-9.9,10.9,2.9)):
    koivu(x,d,h)
for x,d,h in ((-8.4,10.4,2.5),(-10.9,13.2,3.),(-10.4,17.,3.1),(-8.6,17.4,2.8),(-12.4,15.6,3.2),(-11.9,11.2,2.7)):
    lehtipuu(x,d,h,wood.choice((lehmuksenlehti,vaahteranlehti)),1.05)
for x,d,h in ((-6.9,14.2,2.6),(-9.4,18.6,3.)):
    manty(x,d,h)
lehto()
# The west bank from the bridge to the terraces.
for d,h in ((-14.2,2.),(-18.,2.2),(-21.9,2.1)):
    lehtipuu(edge(-1,d)-.95,d,h,lehmuksenlehti,.92)
for x,d,h in ((-5.7,-35.9,2.4),(-6.6,-26.1,2.5),(-9.7,-23.2,2.6)):
    koivu(x,d,h)
for x,d in ((-5.8,-46.4),(-8.,-47.2),(8.2,-47.4),(10.4,-48.2),(-6.4,-43.2),(-8.6,-42.6),(-11.4,-41.8),(9.2,-44.4),(11.6,-45.2),
            (14.4,-45.8),(-21.4,-17.4),(-22.4,-29.),(-20.6,-30.6),(-21.6,-34.),(-14.6,-16.4),(-15.5,-19.8),(-10.4,-10.6),
            (-13.9,-9.2),(-17.6,-8.3),(-20.8,-7.4),(-16.9,-29.6),(-17.7,-32.6),(-10.6,-33.2)):
    lehtipuu(x,d,wood.uniform(1.6,2.),lehmuksenlehti,.95,18,11)
# Limes and birches south of the bridge.
for x,d,h in ((-7.4,-49.8,2.4),(-9.6,-51.4,2.6),(-7.6,-53.6,2.7),(-8.4,-59.,2.6),(-7.4,-62.2,2.8),(6.9,-52.4,2.2),(9.9,-53.2,2.5),(7.8,-61.8,2.7),(6.8,-64.6,2.8)):
    (koivu if h > 2.45 else lehtipuu)(x,d,h)
for x,d in ((-10.4,-45.4),(-17.8,-44.6),(-16.,-54.4),(-11.6,-54.),(12.,-47.6),(17.,-47.),(11.2,-56.),(16.6,-55.8),(11.6,-63.6)):
    lehtipuu(x,d,wood.uniform(1.7,2.2),wood.choice((lehmuksenlehti,vaahteranlehti)),.98,18,11)
lehto()
# Koskipuisto.
for x,d,h in ((9.4,-15.7,2.8),(10.,-17.3,3.1),(9.3,-20.4,2.9),(10.4,-21.6,2.6),(12.2,-25.2,3.),(13.2,-26.8,3.2),(11.4,-27.2,2.7),
              (9.,-32.2,2.9),(9.4,-34.8,3.1),(13.2,-31.4,3.),(13.,-34.8,2.9)):
    koivu(x,d,h)
for x,d,h in ((11.7,-15.4,2.4),(11.9,-19.6,2.5),(15.,-26.,2.5),(15.1,-29.4,2.6),(15.1,-33.,2.6),(9.2,-36.9,2.1),(11.6,-37.1,2.2),(14.,-37.4,2.1)):
    lehtipuu(x,d,h,wood.choice((lehmuksenlehti,vaahteranlehti)),1.)
lehto()
for x,d,h in ((-22.4,17.4,2.5),(-24.2,15.4,2.6),(-20.4,18.3,2.4),(-25.4,17.8,2.5),(-14.6,17.6,2.4),(-16.6,16.8,2.5),
              (20.4,17.8,2.3),(22.8,16.6,2.5),(24.4,18.2,2.4),(16.,17.6,2.3),(24.2,12.4,2.6)):
    lehtipuu(x,d,h,wood.choice((lehmuksenlehti,vaahteranlehti)),1.05,16,10,None,.9)
# Around the mills of Tampella.
for x,d,h in ((9.5,9.,2.5),(10.1,6.6,2.7),(2.9,16.2,2.6),(10.9,-2.6,2.5),(16.2,4.6,2.7),(22.,5.4,2.8),(16.,11.4,2.6),(10.2,12.,2.7),(21.6,11.,2.7)):
    koivu(x,d,h)
for x,d,h in ((11.1,-9.3,1.9),(13.,-9.8,1.9),(14.9,-10.3,1.9),(16.8,-10.8,1.9),(10.8,.6,2.2),(17.2,-3.2,2.3),(16.6,-.6,2.4),(9.8,3.8,2.2),
              (15.6,8.,2.3),(22.,-3.4,2.4)):
    lehtipuu(x,d,h,wood.choice((lehmuksenlehti,vaahteranlehti)),.95)
lehto()

group('18  •  Ihmiset ja valot')
r = Random(1779)
kesa = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
kulku = []
for d in steps(-37.,-12.,1.3):
    if r.random() < .8:
        x = edge(-1,d)-r.uniform(.45,1.6)
        kulku.append((x,d,maa(x,d)+.01,r.choice((1,2,2,3))))
    if r.random() < .75 and abs(d+26.6) > 3.:
        x = edge(1,d)+r.uniform(.4,.9)
        kulku.append((x,d,maa(x,d)+.02,r.choice((1,2,2))))
for s in steps(-15.,15.,1.1):
    for v in (-.95,.95):
        if r.random() < .55:
            x, d = kadulla(s+r.uniform(-.4,.4),v)
            kulku.append((x,d,.19 if abs(s) < leveys(-9.8)+2. else maa(x,d)+.02,r.choice((1,1,2,2))))
for _ in range(9):
    x, d, z = pato.point(r.uniform(-3.4,3.4),r.uniform(-.1,.5),.25)
    kulku.append((x,d,z,r.choice((1,2))))
for _ in range(9):
    x, d, z = keski.point(r.uniform(-5.,5.),r.uniform(-.2,.4),-.69)
    kulku.append((x,d,z,r.choice((1,2,2))))
for _ in range(18):
    v = r.choice((-1.35,1.35))
    x, d, z = hame.point(r.uniform(-6.,6.),v,.07)
    kulku.append((x,d,z,r.choice((1,2,2))))
for x,d,n in ((-7.6,-5.8,2),(-6.2,-6.4,2),(-9.6,-5.4,1),(8.,-9.2,2),(9.6,-9.,3),(12.,-8.4,2),(-12.2,1.6,2),(-10.8,3.4,2),(-11.4,.2,1),(5.8,10.2,2),
              (3.4,8.,1),(10.6,3.,1),(10.9,-23.2,2),(9.9,-24.6,2),(12.4,-29.1,2),(10.2,-30.2,3),(12.6,-31.6,2),(9.9,-31.8,2),(11.9,-22.6,2),
              (-6.6,-44.8,2),(-7.7,-43.8,3),(-5.6,-43.6,1),(-9.2,-45.4,2),(8.4,-45.6,2),(9.6,-46.6,2),(10.6,-44.2,1),(-8.4,-41.2,2),(-6.2,-41.4,2),
              (-6.1,-24.6,3),(-7.,-29.,2),(-5.9,-30.4,2),(-6.8,-32.4,1),(8.6,-28.9,2),(14.4,-23.4,2),(-7.9,12.7,2),(-6.6,17.8,1),(17.6,-7.,2),
              (-5.9,-47.8,2),(-6.,-51.2,1),(-5.8,-54.6,3),(-6.1,-57.,2),(-11.4,-46.2,2),(-12.8,-54.2,2),(7.6,-48.6,2),(9.3,-48.9,3),(10.9,-49.6,2),
              (8.4,-50.6,2),(6.2,-49.4,1),(5.8,-54.8,2),(6.,-57.6,1),(10.6,-57.4,2),(12.4,-46.,2)):
    kulku.append((x,d,maa(x,d)+.03,n))
# Friends on the wooden steps.
for _ in range(11):
    s, k = r.uniform(KOSKI.station(-34.),KOSKI.station(-28.)), r.choice((0,1,2,3))
    d = KOSKI.at(s)[1]
    x, y, _ = KOSKI.at(s,-(leveys(d)-(k+.5)*.42+.3))
    kulku.append((x,y,lerp(maa(0,d)+.02,-3.18,k/askelmat),r.choice((1,2))))
strollers('Tamperelaiset',11,kulku,kesa,.36)

p = city_parts()
for d in (-13.,-17.6,-22.8,-29.6,-35.):
    x = edge(-1,d)-.42
    lyhty(p,x,d,maa(x,d),1.35,watts=42.)
for d in (-14.6,-18.8,-22.9,-31.4,-35.4):
    x = edge(1,d)+.42
    lyhty(p,x,d,maa(x,d),1.35,watts=40.)
for x,d,w in ((10.1,-24.,46.),(12.6,-28.9,46.),(10.4,-29.4,0.),(12.2,-22.2,0.)):
    lyhty(p,x,d,maa(x,d),1.35,watts=w)
for s,v,w in ((-9.4,.98,40.),(-13.6,-.98,40.),(-18.,.98,40.),(-22.4,-.98,40.),(9.6,-.98,40.),(13.6,.98,40.),(17.8,-.98,40.),(21.8,.98,0.)):
    x, d = kadulla(s,v)
    lyhty(p,x,d,maa(x,d)+.02,1.7,watts=w)
for x,d,w in ((-10.6,3.6,46.),(-11.2,-1.4,40.),(-7.,8.6,40.),(-9.6,12.4,40.),(4.2,6.9,0.),(3.2,10.6,42.),(10.4,-5.6,42.),
              (10.5,2.4,40.),(16.4,-7.6,42.),
              (15.4,6.2,42.),(-13.4,-21.,44.),(-14.4,-28.,44.),(-8.,-24.4,40.)):
    lyhty(p,x,d,maa(x,d),1.5,watts=w)
for x,d,w in ((-5.6,-45.4,40.),(-5.6,-55.8,40.),(5.6,-46.6,40.),(5.7,-58.4,40.),(-11.2,-52.4,40.)):
    lyhty(p,x,d,maa(x,d),1.35,watts=w)
p.draw('Lyhdyt',0,0,0)
for (x,d,z),watts,koko in glows:
    lamp('Tammerkoski • lyhty',xyz(x,d,z),watts,koko,'ffc47c')
for x,d,z,X,D,Z,watts in ((-6.9,3.2,.4,-5.7,6.1,6.6,520.),(-4.6,8.4,.4,-5.7,6.1,8.6,520.),(4.1,7.1,3.1,4.95,8.9,9.4,120.),
                          (7.4,7.6,.5,4.95,8.9,8.6,620.)):
    lamp('Piippu • valonheitin',xyz(x,d,z),watts,.3,'ffcf9a',xyz(X,D,Z))

# --- The lake ------------------------------------------------------------------------------------

group('30  •  Näsijärvi')
bd.air(day='9fc2e2',evening='a59cc0')
jarvi = bd.water('Näsijärvi',near=NEAR,far=175.,level=-.36,top=.3925,deep='2b5f78',haze=(.0,.26),sky=.34,glitter=3.)


def saari(name, outline, top, haze, seed, **look):
    """An island or headland standing where the water reaches the frame height `top`."""
    d = jarvi.spot(0.,top)[1]
    return bd.hills(name,outline,d,top,haze=haze,seed=seed,**dict(dict(spread=1.3,canopy=.1,mist=.08),**look))


bd.hills('Teiskon rannat',[(-40,.7),(-26,.95),(-19,.74),(-14,1.1),(-9,.8),(-6,.62),(-3.4,.4),(-1.2,.56),(1.4,.48),(4,.74),
                           (8,1.),(12,.84),(17,1.16),(22,.96),(40,.8)],d=174.,foot=.3927,haze=.52,seed=3)
saari('Pimeesalo',[(-40,-.3),(-3.3,-.3),(-2.6,.32),(-1.5,.66),(-.2,.5),(1.,.78),(2.4,.52),(3.3,-.3),(40,-.3)],.3968,.36,5)
saari('Lintusaaret',[(-40,-.3),(2.7,-.3),(3.1,.3),(3.8,.62),(4.6,.46),(5.4,.6),(6.,-.3),(40,-.3)],.4008,.25,6)
saari('Selkäsaari',[(-40,-.3),(-6.2,-.3),(-5.7,.26),(-5.,.54),(-4.3,.36),(-3.6,-.3),(40,-.3)],.4025,.23,8)
saari('Kortesaari',[(-40,-.3),(.35,-.3),(.7,.2),(1.15,.36),(1.6,.18),(1.95,-.3),(40,-.3)],.4045,.17,10)
saari('Reuharinniemi',[(-40,1.3),(-24,1.2),(-19,1.02),(-15,.9),(-11,.96),(-8.4,.8),(-7.2,.5),(-6.6,.22),(-6.2,-.3),(40,-.3)],.405,.2,7)
saari('Kaupin ranta',[(-40,-.3),(5.4,-.3),(6.1,.3),(7.4,.76),(10,1.),(13,1.16),(17,1.3),(22,1.4),(40,1.4)],.407,.18,9)
saari('Siilinkari',[(-40,-.3),(-.55,-.3),(-.3,.06),(.1,.1),(.5,-.3),(40,-.3)],.4165,.1,11,canopy=0.)

# --- The city towards the lake ----------------------------------------------------------------------


def nasinneula(h):
    b = city_parts()
    k = h/168
    lathe(b,0,0,[(0,8*k),(6*k,6.4*k),(24*k,5.2*k),(110*k,4.6*k)],'d9d5cd',14)
    lathe(b,0,0,[(110*k,4.8*k),(116*k,9.6*k),(117*k,11.6*k),(119*k,11.8*k)],'e6e2da',22)
    lathe(b,0,0,[(119*k,11.2*k),(122*k,11.2*k)],'smoke',22)
    lathe(b,0,0,[(122*k,12.4*k),(123.4*k,13.8*k),(124.4*k,13.9*k)],'e6e2da',22)
    lathe(b,0,0,[(124.4*k,13.3*k),(127.6*k,13.3*k)],'honey',22)
    lathe(b,0,0,[(127.6*k,14.*k),(129.*k,13.8*k),(130.*k,11.*k),(131.*k,8.*k),(138.*k,7.4*k),(139.*k,6.6*k)],'e6e2da',22)
    for i in range(6):
        b.vertical(0,0,(139+4.8*i)*k,(139+4.8*(i+1))*k,(2.1-.22*i)*k,('c8452f','efe9e0')[i%2],n=8)
    return b


surface('Katto','b9553c',.7,texture=('8f3d2c',(2.,2.,2.6),.01))


def tuomiokirkko(h):
    """Tampere Cathedral, u from the west front to the chancel. The south flank faces the viewer."""
    b = city_parts()
    k, seina, tiili = h/64, 'Graniitti', 'Katto'

    def runko(u, v, w, l, e, r, along=True):
        b.block(u*k,v*k,e*k/2,w*k,l*k,e*k,seina)
        q = Plot(b,u*k,v*k,0.,0. if along else pi/2)
        harja(q,*((w*k,l*k) if along else (l*k,w*k)),e*k,(r-e)*k,tiili,seina,over=.6*k,verge=.4*k)

    def torni(u, v, w, e, top):
        b.block(u*k,v*k,e*k/2,w*k,w*k,e*k,seina)
        rings(b,[[((u+a*s)*k,(v+c*s)*k,z*k) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for z,s in ((e,.56*w),(e+.08*(top-e),.45*w),(e+.5*(top-e),.21*w),(top,.01*w))],tiili)
        for a in (-1,1):
            for c in (-1,1):
                b.block((u+a*.42*w)*k,(v+c*.42*w)*k,(e+.07*w)*k,.18*w*k,.18*w*k,.34*w*k,seina)
        for a in (0.,-pi/2,pi/2):
            f = Plot(b,u*k,v*k,0.,a)
            for s in (-1,1):
                arch(f,s*.17*w*k,-.5*w*k-.01,(e-.62*w)*k,.17*w*k,.46*w*k,.08*w*k,'reveal',5)
    runko(3,0,46,24,15,29)
    runko(9,0,17,34,16,28,False)
    runko(27,0,8,15,11,19)
    torni(-22,8.5,12,35,64)
    torni(-22,-8.5,10.5,29,53)
    torni(26,-10,6.5,19,34)
    f = Plot(b,9*k,-17*k)
    arch(f,0,-.012,5*k,8.5*k,14*k,4.2*k,'honey',10)
    archivolt(f,0,-.03,14.8*k,4.2*k,4.2*k,1.1*k,.05,'Graniitti vaalea',10)
    for u in (-13,-7,-1,19):
        arch(Plot(b,u*k,-12*k),0,-.012,4*k,2.6*k,8*k,1.3*k,'cool',6)
    return b


def vuoristorata(l, h):
    """A roller coaster on white trestles: a lift hill, a loop and two humps."""
    b = city_parts()

    def rata(t):
        x = -l/2+l*t
        z = h*(.12+.88*exp(-((t-.2)/.1)**2)+.5*exp(-((t-.52)/.075)**2)+.62*exp(-((t-.83)/.08)**2))
        return x, .16*l*sin(2*pi*t), z
    way = [rata(i/70) for i in range(71)]
    for a,c in zip(way,way[1:]):
        for o in (-.05,.05):
            b.tube((a[0],a[1]+o*h,a[2]),(c[0],c[1]+o*h,c[2]),.018*h,'d9483a',n=4)
    for i in range(3,70,4):
        x, y, z = way[i]
        for s in (-1,1):
            b.tube((x,y+.14*h*s*(z/h+.2),0),(x,y+.05*h*s,z),.011*h,'f3efe6',n=3)
    return b


def huvilaite(h):
    """The tall swinging arm of the amusement park."""
    b = city_parts()
    for s in (-1,1):
        b.tube((s*.13*h,0,0),(0,0,.55*h),.022*h,'f3efe6',.016*h,6)
    b.tube((-.13*h,.02*h,.14*h),(.13*h,-.02*h,.95*h),.02*h,'3f86b5',.014*h,6)
    for x,z in ((-.13,.14),(.13,.95)):
        b.block(x*h,0,z*h,.13*h,.07*h,.045*h,'e8b23a')
    return b


town.put(nasinneula(6.6),-9.5,48.4,0.,name='Näsinneula',haze=.07,flood=.35)
planetaario = city_parts()
lathe(planetaario,0,0,[(0,1.),(.34,1.)],'efe9e0',20)
lathe(planetaario,0,0,[(.34,.72),(.62,.62),(.84,.4),(.95,.02)],'dfe3e4',18)
town.put(planetaario,-10.6,44.6,0.,name='Planetaario',haze=.07)
town.put(vuoristorata(3.4,2.3),-8.3,45.2,-.1,name='Vuoristorata',haze=.05)
town.put(huvilaite(3.4),-11.3,48.6,.3,name='Boom',haze=.07)
town.put(bd.ferris_wheel(2.5),-13.3,47.,.35,name='Maailmanpyörä',haze=.07)
town.put(tuomiokirkko(6.8),*town.spot(8.35,.4665),KATU,name='Tuomiokirkko',haze=.05,flood=.4)

# The white villa of the Nottbecks on the hill of Näsinpuisto.
milavida = city_parts()
q, h = talo(milavida,0,0,0,KATU*.6,2.6,1.7,2,wall='Rappaus valkoinen',katto='Pelti harmaa',storey=.66,rise=.5,bay=.5,detail=1)
for s,k in ((-1,1.),(1,1.35)):
    q.block(s*1.1,-.5,h*.5*k,.7,.9,h*k,'Rappaus valkoinen')
    aumattu(Plot(q,s*1.1,-.5),.7,.9,h*k,.55,'Pelti harmaa',.07)
town.hill(-11.6,32.,4.,.9,5.)
town.put(milavida,-10.7,31.4,0.,name='Milavida',haze=.05,flood=.3)

# The bridge of the railway to Pori where the lake runs out, with a train.
kisko = Plot(None,*town.spot(0.,.4775),0.,-.04)
b = city_parts()
z0 = .62
xa, xb = -15.5, 8.4
for v in (-.5,.5):
    b.block((xa+xb)/2,v,z0-.14,xb-xa,.07,.3,'Pelti vihreä')
b.block((xa+xb)/2,0,z0+.02,xb-xa,1.1,.06,'Graniitti tumma')
for v in (-.3,-.12,.12,.3):
    b.block((xa+xb)/2,v,z0+.07,xb-xa,.025,.03,'Pelti harmaa')
for u in (-9.4,-7.4,-5.4,-3.4,-1.4,.6,2.6):
    b.block(u,0,z0/2-.6,.42,1.2,z0+.9,'Graniitti vaalea')
for u,w in ((-13.,6.),(5.8,5.4)):          # embankments beyond the abutments
    frieze(b,u,0,[(-.8,w+.6,3.),(z0-.05,w,1.3)],'Nurmi')
for i in range(8):
    u = xa+1.4+i*3.
    b.vertical(u,.62,z0,z0+1.25,.022,'Teräs',n=4)
    b.block(u,.32,z0+1.2,.02,.62,.02,'Teräs')
b.block((xa+xb)/2,.02,z0+1.12,xb-xa,.008,.008,'Teräs')
for i in range(4):                         # VR's green and white double deckers behind an engine
    u = -6.3+2.36*i
    if i < 3:
        b.block(u,-.2,z0+.45,2.28,.4,.66,'f2f0ea')
        b.block(u,-.2,z0+.2,2.29,.41,.18,'3f8a55')
        for e in (.36,.6):
            for k in range(9):
                b.block(u-1.+.25*k,-.405,z0+e,.18,.012,.12,('honey','cool','honey','amber')[(3*k+i)%4])
    else:
        rings(b,[[(u+x*s,-.2+y,z) for x,y in ((-1.,-.2),(.86,-.2),(1.,0),(.86,.2),(-1.,.2))] for z,s in ((z0+.12,1.),(z0+.45,1.),(z0+.68,.88))],'3f8a55')
        b.block(u,-.405,z0+.52,1.5,.012,.12,'cool')
        b.block(u,-.41,z0+.28,1.7,.012,.09,'f2f0ea')
bd.put(b,'Rautatiesilta',kisko.at[0],kisko.at[1],0.,-.04,haze=.02)
town.reserve(kisko.at[0]-3.5,kisko.at[1],26.,3.4,-.04)

ranta_vasen = table([(18,-7.7),(22,-8.4),(28,-9.2),(34,-9.2),(38,-8.2),(43,-7.1),(48,-6.9),(50.5,-7.6),(52.5,-9.8),(54,-13.),
                     (57,-17.),(62,-22.),(68,-29.),(75,-42.),(90,-70.)])
ranta_oikea = table([(18,1.),(22,.6),(26,.8),(30,1.6),(34,2.9),(38,4.6),(42,6.6),(46,8.9),(51,11.6),(57,14.6),(64,17.8),(72,21.5),
                     (82,26.),(95,34.),(110,60.)])
# Boats and the lighthouse of Siilinkari on the lake.
tarjanne = city_parts()
rings(tarjanne,[[(x*1.5*s,y*.3*s,z) for x,y in ((-1,-.5),(-.7,-.95),(.5,-1),(.86,-.6),(1.04,0),(.86,.6),(.5,1),(-.7,.95),(-1,.5))]
                for z,s in ((-.1,.9),(.06,.95),(.3,1.))],'2d3136')
tarjanne.block(-.1,0,.42,2.3,.5,.26,'f3efe6')
tarjanne.block(-.05,0,.57,2.5,.56,.04,'c9b48a')
tarjanne.block(.12,0,.7,1.5,.4,.22,'f3efe6')
tarjanne.block(.75,0,.88,.3,.34,.2,'f3efe6')
tarjanne.vertical(-.1,0,.8,1.4,.1,'2d3136',n=10)
tarjanne.vertical(1.1,0,.3,1.5,.02,'c9b48a',n=5)
for i in range(11):
    tarjanne.block(-1.05+.2*i,-.256,.43,.12,.012,.1,'honey')
x, d = jarvi.spot(1.9,.4325)
jarvi.put(tarjanne,x,d,.24,name='Tarjanne',scale=.62)
for u,top,l,a in ((-3.1,.436,.95,2.7),(-1.6,.4245,.8,.3),(3.6,.4235,.85,2.9),(.3,.4155,.62,.2),(7.6,.4265,.8,3.),(12.4,.418,.7,.3)):
    x, d = jarvi.spot(u,top)
    jarvi.put(bd.ship(l,'sail'),x,d,a)
x, d = jarvi.spot(-.12,.4145)
bd.put(bd.lighthouse(.95),'Siilinkarin majakka',x,d,jarvi.ground(x,d)+.05,haze=.1,paint=True)

# Pispala: wooden houses all over the ridge, and the red shot tower.
harju = Random(1908)
town.hill(-26.,60.,10.,1.9,5.)
talot = city_parts()
paikat = []
for _ in range(900):
    x, d = harju.uniform(-36.,-15.5), harju.uniform(53.5,63.)
    if x > ranta_vasen(d)-.9 or any(hypot(x-a,1.7*(d-c)) < 1.02 for a,c in paikat):
        continue
    paikat.append((x,d))
    k, z = town.size(d), town.ground(x,d)
    w, l, h = harju.uniform(.85,1.3)*k, harju.uniform(.75,1.)*k, harju.uniform(.7,1.15)*k
    q = Plot(talot,x,d,z,harju.choice((KATU,KATU+pi/2,.2,.2+pi/2)))
    m = harju.choice(('e8c987','d9e0d2','c9856c','f0ead9','8fb0b8','b5543f','e3b49c','a9bd8e'))
    q.block(0,0,h/2-.3,w,l,h+.6,m)
    harja(q,w,l,h,.42*k,harju.choice(('8c4236','5a5c62','76493f','6b7078')),m,.05,.05)
    q.block(.2*w,0,h+.42*k,.1*k,.12*k,.24*k,'b4654a')
    for side in range(4):
        if q.faces(side*pi/2):
            span, out = (l,w/2) if side%2 else (w,l/2)
            f = Plot(q,0,0,0,side*pi/2)
            for j in range(2 if h > .95*k else 1):
                for i in (-1,0,1):
                    f.face([(u+i*.29*span,-out-.01,c) for u,c in ((-.07*k,(.24+.44*j)*k),(.07*k,(.24+.44*j)*k),(.07*k,(.46+.44*j)*k),(-.07*k,(.46+.44*j)*k))],
                           harju.choice(('honey','cool','amber','smoke','cool')))
bd.put(talot,'Pispala',0.,0.,0.,haze=.16)
town.reserve(-26.,58.5,21.,10.)
for _ in range(230):
    x, d = harju.uniform(-37.,-15.), harju.uniform(53.,64.)
    if x < ranta_vasen(d)-.4:
        town.tree(x,d,harju.uniform(.26,.46)*town.size(d))
haulitorni = city_parts()
lathe(haulitorni,0,0,[(0,.26),(2.6,.17),(2.62,.3),(3.,.3),(3.02,.36),(3.3,.03)],'b5402f',10)
for i in range(5):
    lathe(haulitorni,0,0,[(.4+.46*i,.262-.015*i),(.46+.46*i,.262-.015*i)],'f0ead9',10,caps=False)
town.put(haulitorni,-24.6,60.2,0.,name='Haulitorni',haze=.14,flood=.2)

# Naistenlahti power station and the brick mill of Lapinniemi by the water on the right.
voimala = city_parts()
voimala.block(0,0,1.,2.6,1.7,2.,'c9c4ba')
voimala.block(-1.7,.1,.6,1.2,1.5,1.2,'b4654a')
voimala.block(.5,0,2.15,1.3,1.2,.4,'8f959b')
for i in range(6):
    voimala.block(-1.05+.42*i,-.86,1.1,.2,.03,1.3,'smoke' if i%2 else 'honey')
town.put(voimala,17.2,52.4,KATU,name='Naistenlahti',haze=.1)
town.put(bd.chimney(4.8,steam=3.6),18.6,53.6,0.,name='Naistenlahden piippu',haze=.1)
lapinniemi = city_parts()
tehdas(lapinniemi,0,0,0,0.,5.2,2.2,4,storey=.6,bay=.6,detail=0,pilarit=0,rise=.6)
town.put(lapinniemi,21.4,57.4,KATU,name='Lapinniemi',haze=.12,scale=.8)
for _ in range(420):
    x, d = harju.uniform(17.,44.), harju.uniform(59.,83.)
    if x > ranta_oikea(d)+.5:
        town.tree(x,d,harju.uniform(.4,.62)*town.size(d))
town.reserve(31.,72.,26.,25.)

nurmi = bd._matter('7f8f56',town.haze,town.sky,shade=.72,grain=1.1)
kivikko = bd._matter('a89c8c',town.haze,town.sky,shade=.7,grain=2.2)
for side,rantaviiva in ((-1,ranta_vasen),(1,ranta_oikea)):
    ds, n = [d for d in steps(17.6,88.,1.1) if lens.reach(d)+2. > side*rantaviiva(d)], 16
    vs, fs = [], []
    for d in ds:
        a, z = rantaviiva(d), side*(lens.reach(d)+2.5)
        vs.append(xyz(a-side*.12,d-.1,town.ground(a,d)-.5*town.size(d)))
        vs += [xyz(x,d,town.ground(x,d)-.02) for x in (lerp(a,z,(j/n)**1.5) for j in range(n+1))]
    m = n+2
    fs = [(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)[::side] for i in range(len(ds)-1) for j in range(m-1)]
    mesh('Plain • ranta',vs,fs,[nurmi,kivikko],True,[1 if j == 0 else 0 for i in range(len(ds)-1) for j in range(m-1)])


def maalla(x, d):
    k = 3.7*town.size(d)
    return d < 84. and (x < ranta_vasen(d)-k or x > ranta_oikea(d)+k)


town.reserve(-8.7,20.,4.,12.)
town.reserve(8.4,19.5,12.,12.,KATU)      # keeps the cathedral in sight
rannat = Random(77)
for side,rantaviiva in ((-1,ranta_vasen),(1,ranta_oikea)):
    for d in steps(19.,80.,.8):
        for _ in range(3):
            o = rannat.uniform(.4,3.6)*town.size(d)
            if rannat.random() < .8:
                town.tree(rantaviiva(d)+side*o,d+rannat.uniform(-.4,.4),rannat.uniform(.3,.55)*town.size(d))
town.fill(lambda x,d: 'quarter' if d < 30 else town.rng.choice(('quarter','estate','park')),where=maalla,
          walls=('f0dfc0','e6d3b4','d9c7ac','efe6d6','c98a6a','b4654a','d6d8cf'),
          roofs=('8c4236','5a5c62','76493f','8a8f94'),roof=('gable','flat','hip'),lamps=4,lit=.34,glow=1.)
town.stats()
