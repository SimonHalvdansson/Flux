"""Ruse, the Bulgarian 'little Vienna' on the Danube, on a warm evening in May. The scene looks north-west, 320 degrees.

True order from left to right: the museum in the former palace (296 degrees), the Profit-Yielding Building (307), the river station
(318), the Monument of Liberty (320), Giurgiu on the far bank (9) and the Danube Bridge (41). Giurgiu and the bridge lie far outside
a view of 64 degrees, so both were moved in and keep their order. The station would hide behind the column and shows just left of it.

Five layers: Freedom Square as a rose garden, the monument between the theatre and the houses, the old town down to the quay, the
Danube (some 1.2 km wide) with ships, islands and the bridge, and the Romanian bank with the plain of Wallachia up to a flat horizon.
From the quay on everything is placed in real metres through real(), as seen by an eye 44 m above the river. The town in front is
smaller than in reality and the monument (17.8 m, from memory) about twice as large.

Drawn from memory, without references. Invented: the plan of the garden with its basins, beds, bandstand and cafés, the wedding, the
sellers, the houses between the landmarks, all ships, and the skyline of Giurgiu. Not checked: bays and statues of the theatre, the
reliefs and the turn of the monument, the shapes of the museum, the law court, both churches and the station, and the towers and the
lift span of the bridge."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, lighting, mats, moments, palettes

AIM, TILT = 5.1, radians(18.)
aim_camera(xyz(0.,-focus*cos(TILT),AIM+focus*sin(TILT)),18.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,AIM))

import backdrop as bd  # reads the camera above
import hillside
from city_plots import Plots
from civic import frieze, lathe, polygon, rings, tricolour

dice, taken, lens = Random(1909), Plots(), bd.Lens()            # the monument was unveiled in 1909
MX = .6                                                         # it stands a little right of the middle


def size(d):
    """Metres of the model for one real metre at depth d, as seen from a roof above the square."""
    return .31-.0095*d if d < 0. else max(.14,.31-.0125*d)


# --- From the square down to the river and on to the horizon ----------------------------------------------------------

HORIZON, SHORE, QUAY, ROMANIA = .405, .4265, 46., 86.           # the horizon and the far shore in the frame, depths of both shores
town = bd.City('Стария град',1864,near=8.2,far=QUAY,top=.506,level=-.05,turn=.19,shrink=.5,cell=(6.8,5.4),storey=.44,pitch=.31,haze=(.03,.2),start=6.6)
_river = lens.recede(QUAY,town.base(QUAY)-.45,ROMANIA,SHORE)
_plain = lens.recede(ROMANIA,_river(ROMANIA)+.1,156.,HORIZON)
FAR = np.concatenate((np.arange(QUAY-4.,ROMANIA,.1),np.arange(ROMANIA,156.,.3)))
LEVEL = np.array([_river(d) if d < ROMANIA else _plain(d) for d in FAR])
SHOWN = np.array([lens.see(0.,d,z)[1] for d,z in zip(FAR,LEVEL)])
EYE, FOCAL = 44., 36.6                                         # the eye above the river in real metres, metres of the frame at one metre


def level(d):
    """Height of the river, and beyond it of the plain."""
    return float(np.interp(d,FAR,LEVEL))


def real(X, Y, h=0.):
    """A place beyond the quay in real metres: X right of the line of sight, Y along it, h above the river."""
    d = float(np.interp(-(HORIZON+FOCAL*EYE/Y/lens.rise),-SHOWN,FAR))
    x, z = lens.at(FOCAL*X/Y,HORIZON+FOCAL*(EYE-h)/Y/lens.rise,d)
    return x, d, z


def ahead(top):
    """How many real metres away the water, or the plain, appears at this height in the frame."""
    return FOCAL*EYE/(top-HORIZON)/lens.rise


class Real(city_parts):
    """A mesh in real metres beyond the quay: u along its course, v to the left of it, w above the river."""
    def __init__(self, X, Y, turn=0., k=1.):
        super().__init__()
        self.at, self.c, self.s, self.k = (X,Y), cos(turn)*k, sin(turn)*k, k

    def spot(self, u, v, w=0.):
        return real(self.at[0]+self.c*u-self.s*v,self.at[1]+self.s*u+self.c*v,self.k*w)

    def add(self, vs, fs, m):
        super().add([self.spot(*p) for p in vs],fs,m)


# --- Materials --------------------------------------------------------------------------------------------------------


def part(g, value, low, high, most=1.):
    return g.node('MapRange',value,low,high,0.,most).outputs[0]


def over(g, make):
    """Change the colour of a surface. make turns the old colour into the new one."""
    s = g.bs.inputs['Base Color']
    g.set(s,make(s.links[0].from_socket if s.is_linked else tuple(s.default_value)))


def plaster(name, tone, shade):
    """Painted plaster with faint clouds and streaks of rain."""
    g = bd._Graph(surface(name,tone,.88,texture=(shade,(1.8,1.8,2.4),.007)))
    over(g,lambda c: g.blend(part(g,g.noise(1.,4.,(3.2,3.2,.5)),.56,.82,.26),c,color('9b8874')))


def shining(name, tone, cold=None, **power):
    """A surface that shines by itself, with a strength for each time of day. cold is its colour without the light."""
    bs = surface(name,tone,.6 if cold is None else .26,0,None,1.).node_tree.nodes['Principled BSDF']
    if cold:
        bs.inputs['Base Color'].default_value = color(cold)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power[m],f)


def cloth(name, tone, shade, glow=0.):
    """Cloth. After dark the parasols let the lamplight below them through."""
    g = bd._Graph(surface(name,tone,.9,texture=(shade,(1.8,1.8,.9),.01)))
    if glow:
        g.set(g.bs.inputs['Emission Color'],g.blend(.55,g.bs.inputs['Base Color'].links[0].from_socket,color('ffa552'),'MULTIPLY'))
        g.set(g.bs.inputs['Emission Strength'],g.daily(dict(day=0.,evening=.08*glow,dawn=.25*glow,dusk=.8*glow,night=glow)))


for name,tone,shade in (('розова','ecb3a8','cf8c80'), ('шамфъстък','c3d6a6','9bb380'), ('охра','e3ab63','bd8644'), ('бяла','f8f2e5','dfd3c0'), ('крем','f5d88c','d8b25c'), ('жълта','f1d083','d2a653'),
                        ('синя','b7cdd8','8facbb'), ('праскова','f2c59c','d49b6c'), ('сива','dcd5c8','b6ac9c')):
    plaster('Мазилка '+name,tone,shade)
for name,tone,shade in (('Керемиди','c25d3e','8c3b27'), ('Керемиди стари','a2523a','6e3425'), ('Керемиди светли','d0714e','9a4730')):
    city_pantiles(name,tone,shade,rib=.12,course=.055)
for name,tone,shade in (('Камък','cfc4ae','a79a83'), ('Камък светъл','e8dfcb','c8bba2'), ('Гранит','a59c8e','7a7266'), ('Статуя','f3ecdc','d3c8b3'), ('Гипс','f8edd6','decfb0'), ('Цокъл','b3a68f','8b7f6b')):
    surface(name,tone,.86,texture=(shade,(2.4,2.6,3.),.012))
city_bond(surface('Паметник','ddd3bd',.84,texture=('b9ac93',(1.5,1.5,2.),.012)),True,course=.19)
city_bond(surface('Рустика','f0d79c',.88,texture=('d2bf97',(1.6,1.6,2.),.01)),True,course=.115)
for name,tone,shade in (('Дърво','96683f','664428'), ('Дърво тъмно','65462f','44301f'), ('Дърво светло','c59b66','98703f'), ('Кора','6b5745','463729'), ('Пръст','6b4f38','4a3526')):
    surface(name,tone,.84,texture=(shade,(4.,4.,1.4),.012))
surface('Бронз','5d5c48',.38,.55,('35392f',(3.4,3.4,2.6),.012))
surface('Бронз светъл','8a7a4e',.36,.6,('55513a',(3.4,3.4,2.6),.01))
surface('Месинг','edbd4c',.2,.8)
surface('Злато','efbd4a',.28,.7)
surface('Цинк','98a1a6',.45,.25,('737e85',(2.2,2.2,.9),.006))
surface('Цинк тъмен','6f787f',.55,.12,('535d65',(2.2,2.2,.9),.006))
surface('Мед','6fae98',.46,.3,('4c8875',(2.2,2.2,.9),.006))
surface('Желязо','34373b',.45,.4)
surface('Сянка','2f2b29',.9)
surface('Дограма','f6f1e6',.55)
surface('Дограма кафява','7a5236',.6)
surface('Лице','dda47e',.6)
surface('Лице мургаво','c28a63',.6)
for name,tone,shade in (('червен','cc3a30','9e2a22'), ('бордо','8c2d3a','681f2a'), ('жълт','f0bd3e','cf952c'), ('зелен','4f8c4c','3a6b38'), ('бял','fbf7ec','e6dcc8'), ('син','365990','25406a'), ('небе','82b3d2','5f91b4'),
                        ('розов','e497a2','c4737f'), ('лилав','8a63a8','684984'), ('кафяв','7f583a','5d3f29'), ('черен','2b2a30','1b1a1f'), ('сив','918f8c','706e6b'), ('праскова','f3b48c','d48f66'), ('мента','9fd0b4','78ad90')):
    cloth('Плат '+name,tone,shade)
cloth('Платно бяло','fbf6ea','e8decb',.42)
cloth('Платно червено','cf4638','a4322a',.35)
cloth('Платно зелено','4d8a5a','376943',.35)
shining('Прозорец','ffbd6c','56646f',day=0.,evening=.12,dusk=1.,night=1.35,dawn=.3)
shining('Стъкло','ffc680','62727e',day=0.,evening=.03,dusk=.26,night=.34,dawn=.08)
shining('Витрина','ffc476','6a7276',day=0.,evening=.3,dusk=1.5,night=1.9,dawn=.5)
shining('Глобус','ffd08a','fff1d0',day=.3,evening=1.4,dusk=6.5,night=8.,dawn=2.)
shining('Часовник','fff0c8','f8f1de',day=0.,evening=.15,dusk=1.1,night=1.5,dawn=.4)
lights = []                                                     # (name, place, power, radius, colour, target) of the lamps


# --- Geometry ---------------------------------------------------------------------------------------------------------


class Frame(city_parts):
    """Axes of its own inside another batch: u to the right or forward, v away or to the left, w up, in units of k metres."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def spot(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.spot(*p) if hasattr(self.into,'spot') else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def root(q):
    while isinstance(q,Frame):
        q = q.into
    return q


def soft(q, first, count):
    """Note that these faces of a batch belong to a round form."""
    root(q).__dict__.setdefault('round',[]).append((first,first+count))


def finish(b, name):
    """Hand a batch to Blender. Only the forms noted as round get round shading."""
    ob = b.draw(name,0,0,0)
    if ob and getattr(b,'round',None):
        flags = np.zeros(len(ob.data.polygons),bool)
        for p,q in b.round:
            flags[p:q] = True
        ob.data.polygons.foreach_set('use_smooth',flags.tolist())
    return ob


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def limb(q, path, radii, m, n=6, caps=True):
    """A limb or a body along a path. radii holds its half width across, or a pair of half width and half height."""
    P = np.array(path,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in radii],float)
    T = unit(np.gradient(P,axis=0))
    side = np.array((0.,1.,0.)) if abs(unit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = unit(side-(T@side)[:,None]*T)
    B, a, rows = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(rows-1) for j in range(n)]
    if caps:
        fs += [tuple(reversed(range(n))),tuple(range(rows*n-n,rows*n))]
    first = len(root(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    soft(q,first,(rows-1)*n)


def turned(q, u, v, profile, m, n=8, rot=0., **more):
    """A turned form with round shading. profile lists (height, radius) from below."""
    first = len(root(q).fs)
    lathe(q,u,v,profile,m,n,rot,**more)
    soft(q,first,(len(profile)-1)*n)


def orb(q, c, r, m, n=8, h=None):
    """A ball round c, or an egg that is h high above and below it."""
    h = h or r
    turned(q,c[0],c[1],[(c[2]-h,.12*r),(c[2]-.72*h,.7*r),(c[2]-.1*h,r),(c[2]+.5*h,.84*r),(c[2]+.86*h,.5*r),(c[2]+h,.1*r)],m,n)


def beam(q, a, b, w, h, m):
    """A straight bar from a to b, w wide and h high."""
    a, b = np.array(a,float), np.array(b,float)
    t = unit(b-a)
    side = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = unit(side-(t@side)*t)
    B = np.cross(t,A)
    q.add([tuple((p+A*i*w/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))],
          [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def pane(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def sheet(f, line, y, m):
    f.face([(a,y,b) for a,b in line],m)


def sides(q, w, l):
    """The front, the right side, the back and the left side of a house w wide and l deep, each with axes of its own and its length."""
    return [(Frame(q,*p,0.,a),b) for p,a,b in (((0.,-l/2),0.,w), ((w/2,0.),pi/2,l), ((0.,l/2),pi,w), ((-w/2,0.),-pi/2,l))]


def bow(u, z, w, h, n=8, rise=1.):
    """Outline of an opening with a round head, counterclockwise from its lower left. rise below 1 flattens the head."""
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r*rise+r*rise*sin(pi*i/n)) for i in range(n+1)]


def slot(u, z, w, h):
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]


def moulding(f, line, t, out, m, open_=True, back=0.):
    """A frame t wide round an outline, out in front of the wall. open_ leaves out the sill."""
    line = [p for i,p in enumerate(line) if i == 0 or hypot(p[0]-line[i-1][0],p[1]-line[i-1][1]) > 1e-6]
    if hypot(line[0][0]-line[-1][0],line[0][1]-line[-1][1]) < 1e-6:
        line = line[:-1]
    n, outer = len(line), []
    for i,(a,b) in enumerate(line):
        (p,q), (r,s) = line[i-1], line[(i+1)%n]
        e, g = hypot(a-p,b-q), hypot(r-a,s-b)
        nx, nz = (b-q)/e+(s-b)/g, -(a-p)/e-(r-a)/g
        k = 2*t/max(nx*nx+nz*nz,.9)
        outer.append((a+k*nx,b+k*nz))
    if open_:
        outer[0], outer[1] = (outer[0][0],line[0][1]), (outer[1][0],line[1][1])
    for i in range(1 if open_ else 0,n):
        j = (i+1)%n
        quad = line[i], line[j], outer[j], outer[i]
        f.add([(a,y,b) for y in (-out,back) for a,b in quad],[(3,2,1,0),(0,1,5,4),(2,3,7,6)],m)


def gabled(q, w, l, z, h, m, over_=.1, thick=.05, gable=None, end=None):
    """A saddle roof with its ridge along u, on a house w wide and l deep. gable is the wall of its two ends."""
    s, e = h/(l/2), over_ if end is None else end
    for b in (-1,1):
        f = [(-w/2-e,b*(l/2+over_),z-over_*s),(w/2+e,b*(l/2+over_),z-over_*s),(w/2+e,0,z+h),(-w/2-e,0,z+h)]
        q.add(f+[(a,y,c+thick) for a,y,c in f],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)] if b < 0 else [(7,6,5,4),(4,5,1,0),(5,6,2,1),(7,4,0,3)],m)
    if gable:
        for a in (-1,1):
            f = [(a*w/2,-l/2,z),(a*w/2,l/2,z),(a*w/2,0,z+h)]
            q.face(f if a > 0 else f[::-1],gable)


def hipped(q, w, l, z, h, m, over_=.1, u=0., v=0., cut=1.):
    """A hipped roof with its ridge along the longer side. cut below 1 leaves a flat top."""
    a, b = w/2+over_, l/2+over_
    r, s = (max(.03,a-.8*b),.0) if w >= l else (.0,max(.03,b-.8*a))
    low = [(-a,-b),(a,-b),(a,b),(-a,b)]
    top = [(p*(1-cut)+cut*e,g*(1-cut)+cut*o) for (p,g),(e,o) in zip(low,((-r,-s),(r,-s),(r,s),(-r,s)))]
    q.add([(u+x,v+y,z) for x,y in low]+[(u+x,v+y,z+h*cut) for x,y in top],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+([(4,5,6,7)] if cut < 1. else []),m)


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)



# --- Leaves -----------------------------------------------------------------------------------------------------------

GREENS = ('4e7a30','6a9a3b','83ab49','9dbe5f', '34592a','47752f','5d8f3a','76a345', 'fbf1da','f1bfae', '7f9c62','98b27a','b0c490', '3c6530','4d7c38','639345')
LIME, CHESTNUT, CANDLE, WILLOW, BOX = (0,1,2,3), (4,5,6,7), (8,8,9), (10,11,12,12), (13,14,15,15)
grain = np.random.default_rng(1864)
LEAVES, WOOD = Batch([foliage('Листа '+h,h) for h in GREENS]), city_parts()


def quads(batch, corners, tones):
    """Add quads given as an array (n, 4, 3) in the metres of the camera."""
    p, first = np.asarray(corners,float).reshape(-1,3), len(batch.vs)
    batch.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    batch.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+len(p),4))
    batch.ids.extend(np.asarray(tones).astype(int).ravel().tolist())


def tufts(c, r, h, n, tones, hang=0., wide=.3, inner=.3, batch=None):
    """Tufts of n pointed leaves round the centres c (m, 3), each r wide and h high. hang lets the leaves droop."""
    c, tones = np.asarray(c,float), np.asarray(tones)
    m, k = len(c), np.arange(n)
    r, h = (np.broadcast_to(np.asarray(q,float),(m,))[:,None] for q in (r,h))
    up = 1.-2.*(k+.5)/n+grain.uniform(-.14,.14,(m,n))
    a = 2.39996*k+grain.uniform(0,tau,(m,1))
    flat, reach = np.sqrt(np.clip(1.-up*up,.08,1.)), grain.uniform(.8,1.15,(m,n))
    out = np.stack((np.cos(a)*flat*r*reach,np.sin(a)*flat*r*reach,(up-hang)*h*reach),-1)
    side = np.stack((-np.sin(a),np.cos(a),grain.uniform(-.5,.5,(m,n))),-1)*(r*wide*grain.uniform(.7,1.2,(m,n)))[...,None]
    p = c[:,None]
    mid = p+out*(inner+.5*(1.-inner))
    mid[...,2] += .07*h
    half = len(tones)//2
    tone = np.where(up > grain.uniform(-.2,.5,(m,n)),grain.choice(tones[half:],(m,n)),grain.choice(tones[:half+1],(m,n)))
    quads(LEAVES if batch is None else batch,np.stack((p+out*inner,mid-side,p+out,mid+side),-2).reshape(-1,4,3),tone)


def heart(x, d, z0, z1, r, tone):
    """The dark inside of a crown, so that the light does not shine straight through it."""
    ring = [[xyz(x+r*q*cos(tau*j/6),d+r*q*sin(tau*j/6),z0+(z1-z0)*t) for j in range(6)] for t,q in ((.06,.3),(.4,.68),(.82,.36))]
    for a,b in zip(ring,ring[1:]):
        for j in range(6):
            LEAVES.face([a[j],a[(j+1)%6],b[(j+1)%6],b[j]],tone)
    LEAVES.face(ring[2],tone)


TREES = [0]


def tree(x, d, h, kind='lime', z=0.):
    """A lime with an egg-shaped crown, or a broad chestnut with white candles. h is its height in metres of the model."""
    tones, low, wide, k = (LIME,.2,.27,34) if kind == 'lime' else (CHESTNUT,.19,.33,38)
    k = round(k*max(1.,h/2.5)**1.5)                             # large crowns get more tufts, not larger leaves
    span = TreeSpan(x,d,z,LEAVES,WOOD)
    WOOD.tube((x,d,z-.06),(x+.012*h,d,z+.38*h),.028*h,'Кора',.02*h,7)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+grain.uniform(0,tau)
    shape = np.sin(pi*(.14+.8*t))**.8 if kind == 'lime' else np.sin(pi*(.2+.72*t))**.62
    w = wide*h*shape*np.where(j%4,1.,.45)*grain.uniform(.82,1.12,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(low+.12+(.84-low)*t)),1)
    for i in range(1,k,7):
        g = c[i]
        WOOD.tube((x+.01*h,d,z+.3*h),(x+(g[0]-x)*.8,d+(g[1]-d)*.8,float(g[2])),.012*h,'Кора',.004*h,4)
    heart(x,d,z+low*h,z+.95*h,wide*h*.92,tones[0])
    r = h*grain.uniform(.088,.122,k)*(36./k)**.45*(1.12 if kind == 'chestnut' else 1.)
    tufts(c,r*1.15,r,11,tones)
    tufts(c+grain.uniform(-.05,.05,(k,3))*h,r*.8,r*.9,8,tones,wide=.34,inner=.45)
    if kind == 'chestnut':                                      # the white candles stand upright on the outside of the crown
        top = c[(t > .3)&(j%4 > 0)]
        p = top+np.stack((grain.uniform(-.3,.3,len(top)),grain.uniform(-.3,.3,len(top)),np.full(len(top),.55)),1)*h*.1
        q = np.concatenate((p,p+np.stack((grain.uniform(-.7,.7,len(p)),grain.uniform(-.9,-.1,len(p)),grain.uniform(-.7,-.1,len(p))),1)*h*.1))
        for e in ((.017*h,0.,0.),(0.,.017*h,0.)):
            e, up = np.array(e), np.array((0.,0.,.058*h))
            quads(LEAVES,np.stack((q-e,q+e,q+e*.4+up,q-e*.4+up),1),grain.choice(CANDLE,len(q)))
    span.finish()
    TREES[0] += 1


def ball(x, d, r, z=0., tones=BOX, n=60, squash=1.):
    """A clipped ball of box."""
    k = np.arange(n)
    up = 1.-1.86*(k+.5)/n
    a = 2.39996*k+grain.uniform(0,tau)
    out = np.stack((np.cos(a)*np.sqrt(1-up*up),np.sin(a)*np.sqrt(1-up*up),up*squash),1)
    side = np.stack((-np.sin(a),np.cos(a),0*a),1)*r*.24
    lift = np.cross(out,side)
    p = np.array((x,d,z+r*squash))+out*r
    quads(LEAVES,np.stack((p-side,p-lift,p+side*1.05+out*r*.07,p+lift+out*r*.05),1),grain.choice(tones,n))
    ring = [[xyz(x+.93*r*sqrt(max(0.,1-t*t))*cos(tau*j/9),d+.93*r*sqrt(max(0.,1-t*t))*sin(tau*j/9),z+r*squash*(1+.93*t)) for j in range(9)] for t in (-.95,-.55,0.,.55,.9)]
    for a,b in zip(ring,ring[1:]):
        for j in range(9):
            LEAVES.face([a[j],a[(j+1)%9],b[(j+1)%9],b[j]],tones[0])
    LEAVES.face(ring[-1],tones[1])

# ----------------------------------------------------------------------------------------------------------------------
group('09  •  Площад Свобода')
RAYS = (-.98,-.47,0.,.47,.98)                                   # bearings of the walks from the monument, 0 leads towards the viewer
WIDE = (4.2,3.7,5.8,3.7,4.2)                                    # their widths in real metres
BASIN, STAND = (-5.35,-24.4), (6.75,-24.2)                      # the big basin and the bandstand
CAFE = (-8.4,-42.4)                                             # a café terrace among the roses
CROSSING = (MX,-35.2)
ROUND = ((*BASIN,3.15),(*STAND,3.7),(*CAFE,4.5),(*CROSSING,3.7),(-15.6,-19.6,2.5),(16.8,-19.4,2.4))
RINGS = ((14.9,1.25),(24.6,.55),(35.6,1.6))                     # radius and half width of the ring walks
SMALL = tuple((MX+9.7*sin(t),-9.7*cos(t)) for t in (-.725,-.235,.235,.725))


def grown(d):
    """size() for whole arrays."""
    d = np.asarray(d,float)
    return np.maximum(.14,.31-np.where(d < 0.,.0095,.0125)*d)


def ray(k, x, d):
    """How far along walk k a point lies, and how far to the right of its middle line and outside its edge."""
    s, c = sin(RAYS[k]), cos(RAYS[k])
    a, off = (x-MX)*s-d*c, (x-MX)*c+d*s
    return a, off, np.abs(off)-.5*WIDE[k]*grown(np.minimum(-a*c,0.))


def border(d):
    """Half the width of the garden, up to the pavements on both sides."""
    return 41.*grown(d)


def paved(x, d):
    """Distance from the edge of the walks in metres of the model, positive on the stone."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    r = np.hypot(x-MX,d)
    out = np.maximum(5.8-r,d+1.5)
    for c,w in RINGS:
        out = np.maximum(out,np.where((c != 24.6)|(np.abs(np.arctan2(x-MX,-d)) < 1.02),w-np.abs(r-c),-9.))
    for k in range(5):
        a, _, e = ray(k,x,d)
        out = np.maximum(out,np.minimum(a,-e))
    for a,b,c in ROUND:
        out = np.maximum(out,c-np.hypot(x-a,d-b))
    for a,b in SMALL:
        out = np.maximum(out,1.12-np.hypot(x-a,d-b))
    out = np.maximum(out,np.minimum(.95-np.abs(d-CAFE[1]),np.minimum(x-CAFE[0],MX-x)))       # the way to the café
    return np.maximum(out,np.abs(x-MX)-border(d))


def arc(r0, r1, k, tone, gap=.62):
    """A bed between two walks, from one radius to another. Its ends run along the walks."""
    def inside(x, d):
        r = np.hypot(x-MX,d)
        _, left, a = ray(k,x,d)
        _, right, b = ray(k+1,x,d)
        out = np.minimum(np.minimum(r1-r,r-r0),np.minimum(np.where(left > 0.,a,-9.),np.where(right < 0.,b,-9.))-gap)
        for p,q,c in ROUND:
            out = np.minimum(out,np.hypot(x-p,d-q)-c-gap)
        return np.minimum(np.minimum(out,border(d)-np.abs(x-MX)-gap),np.abs(d-CAFE[1])+np.maximum(x-MX,0.)-1.5)
    return inside, tone, (MX-r1-1. if k < 2 else MX-1.,MX+1. if k < 2 else MX+r1+1.,-r1-.1,-r0*.5), (MX,0.,r0,r1)


def wreath(x0, d0, r0, r1, tone, gates=()):
    """A round bed about a basin or the bandstand, with gates at the given bearings (0 to the right, a quarter turn is away)."""
    def inside(x, d):
        r, t = np.hypot(x-x0,d-d0), np.arctan2(d-d0,x-x0)
        out = np.minimum(r1-r,r-r0)
        for g,w in gates:
            out = np.minimum(out,np.abs((t-g+pi)%tau-pi)*r-w)
        return np.minimum(out,-paved(x,d)-.12)
    return inside, tone, (x0-r1,x0+r1,d0-r1,d0+r1), (x0,d0,r0,r1)


def oval(x0, d0, a, b, turn, tone):
    """A small oval bed on an open lawn."""
    c, s = cos(turn), sin(turn)
    def inside(x, d):
        u, v = (x-x0)*c+(d-d0)*s, (d-d0)*c-(x-x0)*s
        return (1.-np.sqrt((u/a)**2+(v/b)**2))*b
    return inside, tone, (x0-a,x0+a,d0-a,d0+a), (x0,d0,0.,a)


# Red and yellow roses in rings round the monument. The colours alternate from the inside to the outside.
BEDS = [arc(6.5,7.5,k,'red',.34) for k in range(4)]+[arc(12.05,13.2,k,'yellow',.4) for k in range(4)]
BEDS += [arc(16.75,18.0,k,'red') for k in range(4)]+[arc(18.6,19.9,k,'yellow') for k in range(4)]
BEDS += [wreath(*BASIN,3.6,4.6,'yellow'), wreath(*STAND,4.1,4.9,'red')]
BEDS += [arc(29.6,31.1,k,'yellow') for k in (1,2)]+[arc(31.75,33.45,k,'red') for k in (1,2)]
BEDS += [oval(-8.7,-4.35,1.75,.62,.2,'pink'), oval(10.5,-4.35,1.75,.62,-.2,'pink'), oval(-14.3,-13.2,1.3,.75,-.4,'violet'), oval(15.6,-13.4,1.3,.75,.4,'violet')]
BEDS += [arc(37.9,39.5,k,'red') for k in (1,2)]+[arc(40.2,41.9,k,'yellow') for k in (1,2)]+[arc(42.6,44.6,k,'red') for k in (1,2)]


def ground_material():
    """Lawn, pale slabs, kerbs and soil in one material. The shader reads the distances from their edges, so that every edge stays crisp."""
    g = bd._Graph(surface('Градина и алеи','ddd2bd',.86))
    X, Y, W, B = (g.node('Attribute',attribute_name=n).outputs['Fac'] for n in ('X','Y','Walk','Bed'))
    row = g.math('FLOOR',g.math('DIVIDE',Y,.95))
    column = g.math('ADD',g.math('DIVIDE',X,1.5),g.node('TexWhiteNoise',row,noise_dimensions='1D').outputs['Value'])
    tone = g.node('TexWhiteNoise',g.node('CombineXYZ',g.math('FLOOR',column),row,0.).outputs[0],noise_dimensions='2D').outputs['Value']
    rim = lambda q,w: g.math('GREATER_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',q),.5)),.5-w)
    slabs = g.node('ValToRGB',tone)
    e = slabs.color_ramp.elements
    e[0].color, e[1].color = color('c4b69c'), color('e0d5bf')
    e.new(.5).color = color('d4c7ae')
    joint = g.math('MAXIMUM',rim(column,.018),rim(g.math('DIVIDE',Y,.95),.028))
    stone = g.blend(g.math('MULTIPLY',joint,.42),slabs.outputs[0],color('8f816d'))
    stone = g.blend(part(g,g.noise(.4,4.),.36,.68,.3),stone,g.blend(1.,stone,color('dccfba'),'MULTIPLY'))
    lawn = g.blend(part(g,g.noise(1.1,4.),.34,.68),color('5f8f38'),color('86b04c'))
    lawn = g.blend(part(g,g.noise(8.,3.),.46,.74,.36),lawn,color('4a7530'))
    ground = g.blend(g.math('GREATER_THAN',B,0.),lawn,g.blend(part(g,g.noise(6.,3.),.35,.65),color('5d4330'),color('7a5a40')))
    kerb = g.math('LESS_THAN',g.math('ABSOLUTE',W),.05)
    c = g.blend(g.math('GREATER_THAN',W,0.),ground,stone)
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',kerb,.8),c,color('b3a58d')))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(9.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def plan(x, d):
    """A point of the square on its real plan: metres to the right of the monument and metres away from it."""
    s = grown(d)
    return (x-MX)/s, np.where(d < 0.,-np.log(s/.31)/.0095,-np.log(s/.31)/.0125)


BACK = lambda x: np.interp(x,(-40.,-19.,-18.,-12.,-11.,-2.,-1.2,4.2,5.,12.,13.,40.),(6.9,7.2,8.7,8.7,8.3,8.3,8.3,8.3,7.8,7.8,8.,8.))      # here the streets of the old town begin


def square():
    """One sheet for lawns, walks and pavements. It slips under the streets of the old town."""
    xs = np.concatenate((np.arange(-34.,-13.,.62),np.arange(-13.,13.,.4),np.arange(13.,34.,.62)))
    ds = np.concatenate((np.arange(-62.,-47.,1.),np.arange(-47.,0.,.4),np.arange(0.,11.2,.8)))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    near = np.vectorize(lens.reach)(D)+3.2
    keep = (np.abs(X) < near)&(D < BACK(X)+1.5)
    keep = keep[1:,1:]|keep[:-1,1:]|keep[1:,:-1]|keep[:-1,:-1]
    n = X.shape[1]
    i, j = np.nonzero(keep)
    used, back = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    z = -.16*smooth((d-BACK(x)-.2)/.9)
    ob = mesh('Open forum',[xyz(*p) for p in zip(x.tolist(),d.tolist(),z.tolist())],back.reshape(-1,4).tolist(),'Градина и алеи',True)
    beds = np.full(len(x),-9.)
    for inside,_,(a,b,p,q),_ in BEDS:
        here = (x > a-1.)&(x < b+1.)&(d > p-1.)&(d < q+1.)
        beds[here] = np.maximum(beds[here],inside(x[here],d[here]))
    for name,v in zip(('X','Y','Walk','Bed'),(*plan(x,d),paved(x,d),beds)):
        ob.data.attributes.new(name=name,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(v,np.float32))


ground_material()
square()

# ----------------------------------------------------------------------------------------------------------------------
group('10  •  Паметник на свободата')
TURN, TALL = -.29, 11.62/17.8                                   # it looks a little to the left; metres of the model for one of its real metres


def fluted(z, w, cut):
    """A square of side w with its corners cut off."""
    a, c = w/2, w*cut
    return [(x,y,z) for x,y in ((-a+c,-a),(a-c,-a),(a,-a+c),(a,a-c),(a-c,a),(-a+c,a),(-a,a-c),(-a,-a+c))]


def soldier(f, u, h, lean, m, flag=None, gun=False):
    """A small figure in relief, h high."""
    k = h/1.72
    limb(f,((u-.1*k,-.04,0),(u-.02*k,-.06,.45*k),(u,-.07,.85*k),(u+.05*lean,-.07,1.32*k)),((.07*k,.05),(.08*k,.05),(.12*k,.07),(.13*k,.07)),m,6)
    limb(f,((u+.2*k,-.04,0),(u+.08*k,-.06,.45*k),(u,-.07,.85*k)),((.06*k,.05),(.08*k,.05),(.1*k,.06)),m,5)
    orb(f,(u+.09*lean,-.1,1.5*k),.11*k,m,6)
    limb(f,((u+.05*lean,-.09,1.26*k),(u+.32*lean*k,-.1,1.12*k),(u+.5*lean*k,-.11,1.34*k)),(.05*k,.045*k,.035*k),m,5)
    if gun:
        beam(f,(u+.1*lean*k,-.13,.8*k),(u+.85*lean*k,-.13,1.62*k),.035,.035,m)
    if flag:
        beam(f,(u+.46*k,-.12,.5*k),(u+.62*k,-.12,2.3*k),.035,.035,m)
        f.add([(u+.6*k,-.1,2.25*k),(u-.3*k,-.14,2.1*k),(u-.26*k,-.12,1.62*k),(u+.55*k,-.1,1.74*k)],[(3,2,1,0)],m)


def relief(f, w, h, seed):
    """A bronze panel with a group from the rising of 1876."""
    r = Random(seed)
    f.block(0,-.03,h/2,w,.06,h,'Бронз')
    moulding(f,slot(0,0,w,h),.1,.12,'Камък светъл',False)
    for i in range(7):
        u = (i-3)*w*.125+r.uniform(-.05,.05)
        soldier(Frame(f,0,-.06,.06),u,h*r.uniform(.62,.74),1 if i < 4 else -1,'Бронз светъл',i == 3,i%2 == 0)
    for i in range(5):
        orb(f,((i-2)*w*.2,-.08,.08),.16,'Бронз',6,.1)


def lion(q, side):
    """A bronze lion that lies on its plinth and looks towards -v. One bites through a chain, the other guards a shield and a sword."""
    m = 'Бронз'
    limb(q,((0,1.42,.42),(0,1.05,.62),(0,.35,.62),(0,-.35,.74),(0,-.72,.9)),((.2,.26),(.42,.46),(.38,.42),(.46,.5),(.36,.42)),m,12)
    for s in (-1,1):
        orb(q,(.36*s,.98,.44),.4,m,9,.42)                       # haunches and hind feet
        limb(q,((.44*s,.9,.2),(.5*s,.5,.1),(.5*s,.22,.1)),(.16,.13,.12),m,7)
        limb(q,((.3*s,-.45,.6),(.36*s,-.75,.24),(.36*s,-1.42,.12)),(.22,.15,.13),m,7)
        orb(q,(.36*s,-1.5,.12),.17,m,7,.12)
    turn = .24*side
    h = Frame(q,.04*side,-.86,1.16,turn)
    orb(h,(0,.12,-.06),.56,m,12,.62)                            # the mane in three wreaths of locks
    for r,y,z,n in ((.52,.0,-.02,11),(.42,-.2,.06,10),(.6,.22,-.16,12)):
        for i in range(n):
            a = tau*i/n
            c, s = cos(a), sin(a)
            limb(h,((r*.72*c,y-.04,z+r*.72*s),(r*c,y,z+r*s),(r*1.16*c,y+.2,z+r*1.1*s-.08)),(.12,.13,.03),m,5,False)
    limb(h,((0,-.1,.08),(0,-.42,.1),(0,-.66,0.),(0,-.78,-.04)),((.3,.32),(.27,.27),(.17,.17),(.11,.1)),m,9)
    limb(h,((0,-.34,-.16),(0,-.62,-.2)),((.16,.08),(.1,.05)),m,7)
    for s in (-1,1):
        orb(h,(.28*s,-.08,.4),.1,m,6)
        orb(h,(.13*s,-.52,.16),.035,'Сянка',5)
    limb(q,((0,1.5,.5),(.3*side,1.72,.32),(.62*side,1.5,.16),(.74*side,1.05,.12),(.72*side,.8,.16)),(.08,.07,.06,.06,.12),m,6)
    if side < 0:
        for i in range(9):                                      # the broken chain between its teeth and its paws
            a, z = -1.62+.02*i,(1.,.84,.68,.52,.38,.28,.22,.18,.16)[i]
            u = (.0,-.03,.02,.05,.12,.24,.4,.56,.7)[i]
            turned(Frame(q,u,a,z,1.6*(i%2)),0,0,[(-.05,.04),(-.05,.09),(.05,.09),(.05,.04)],'Желязо',7)
    else:
        f = Frame(q,.05,-1.5,.12,0.)
        limb(f,((0,-.1,.02),(0,-.17,.42),(0,-.12,.84)),((.05,.1),(.36,.05),(.3,.05)),'Бронз светъл',10)
        beam(f,(-.7,-.2,.12),(.75,-.24,.34),.05,.08,'Бронз светъл')


def liberty(q):
    """The woman on the column: a gown in long folds, the right arm stretched out, a sword in the left hand."""
    m, n = 'Бронз', 22
    def gown(rows, fold, m, first=0., deep=1.):
        out = []
        for z,a,b,y in rows:
            f = fold*max(0.,min(1.,(2.05-z)/1.4))
            out.append([((a*(1+f*cos(7*tau*i/n+.6*z)))*cos(tau*i/n),y+(b*(1+f*cos(7*tau*i/n+.6*z)))*sin(tau*i/n),z) for i in range(n)])
        start = len(root(q).fs)
        rings(q,out,m)
        soft(q,start,(len(rows)-1)*n)
    gown(((.12,.52,.46,.02),(.3,.5,.44,.02),(.8,.43,.38,.0),(1.3,.38,.34,-.02),(1.62,.36,.32,0.),(1.92,.27,.23,.0),(2.08,.27,.24,-.02),(2.32,.32,.27,-.04),(2.54,.31,.21,0.),(2.66,.2,.14,.01),(2.74,.1,.1,.01)),.16,m)
    gown(((1.3,.47,.4,.03),(1.5,.45,.38,.03),(1.78,.37,.32,.01),(1.96,.31,.27,0.)),.2,m)           # the tunic over it
    limb(q,((-.2,.2,2.6),(.0,.34,2.3),(.1,.46,1.6),(.12,.56,.7),(.1,.6,.2)),((.2,.07),(.34,.09),(.42,.1),(.44,.1),(.4,.07)),m,8)      # the cloak
    limb(q,((.28,-.12,2.6),(.02,-.3,2.32),(-.24,-.26,1.98)),(.07,.08,.06),m,6)                       # a sash
    turned(q,0,.0,[(2.68,.1),(2.86,.085)],m,8)
    orb(q,(0,-.03,3.02),.165,m,10,.2)
    orb(q,(0,.1,3.08),.17,m,9,.17)
    orb(q,(0,.25,3.04),.09,m,7)
    limb(q,((-.17,-.06,3.12),(0.,-.17,3.18),(.17,-.06,3.12)),(.02,.035,.02),'Бронз светъл',5)
    limb(q,((-.27,0.,2.52),(-.56,-.12,2.5),(-.7,-.18,2.52)),(.12,.13,.1),m,8)                        # the right arm points the way
    limb(q,((-.66,-.16,2.52),(-1.02,-.32,2.66),(-1.14,-.37,2.7)),(.085,.065,.05),m,7)
    limb(q,((-1.14,-.37,2.7),(-1.28,-.43,2.74),(-1.42,-.48,2.77)),(.05,.045,.02),m,6)
    limb(q,((.28,0.,2.52),(.46,-.04,2.2),(.54,-.08,2.02)),(.12,.12,.09),m,8)                         # the left one holds the sword
    limb(q,((.54,-.08,2.04),(.62,-.22,1.82),(.66,-.3,1.72)),(.085,.065,.055),m,7)
    orb(q,(.67,-.32,1.68),.075,m,6)
    beam(q,(.62,-.27,1.86),(.74,-.41,1.4),.05,.05,'Бронз светъл')
    beam(q,(.52,-.34,1.6),(.86,-.34,1.6),.06,.06,'Бронз светъл')
    beam(q,(.68,-.34,1.6),(1.0,-.62,.2),.035,.11,'Бронз светъл')


def monument():
    """Three steps, a pedestal with bronze reliefs between two lions, and a slender tapering column under the figure."""
    b = city_parts()
    q = Frame(b,MX,0.,0.,TURN,TALL)
    for i,w in enumerate((9.2,8.4,7.6)):
        q.block(0,0,.15+.3*i-(.1 if i == 0 else 0.),w,w,.3+(.2 if i == 0 else 0.),'Гранит')
    m, light = 'Паметник', 'Камък светъл'
    frieze(q,0,0,[(.88,5.,5.),(1.3,5.,5.),(1.42,4.7,4.7),(1.6,4.36,4.36)],light)
    q.block(0,0,2.75,4.1,4.1,2.4,m)
    frieze(q,0,0,[(3.9,4.2,4.2),(4.,4.46,4.46),(4.16,4.76,4.76),(4.3,4.76,4.76),(4.42,4.4,4.4)],light)
    for f,s in sides(q,4.1,4.1)[:2]:
        relief(Frame(f,0,0,1.78),2.9,1.82,s*7)
        for a in (-1,1):
            f.block(1.86*a,-.04,2.74,.3,.12,2.3,light)
    frieze(q,0,0,[(4.42,3.5,3.5),(4.62,3.5,3.5),(4.78,3.12,3.12)],light)
    q.block(0,0,5.5,3.,3.,1.5,m)
    for f,s in sides(q,3.,3.)[:2]:                              # laurel wreaths with ribbons
        for i in range(16):
            a = tau*i/16
            limb(f,((.44*cos(a),-.05,5.5+.44*sin(a)),(.5*cos(a+.2),-.1,5.5+.5*sin(a+.2)),(.46*cos(a+.44),-.05,5.5+.46*sin(a+.44))),(.05,.1,.03),'Бронз светъл',5,False)
        for a in (-1,1):
            limb(f,((.1*a,-.06,5.1),(.3*a,-.08,4.98),(.5*a,-.05,5.04)),(.03,.05,.02),'Бронз светъл',4)
    frieze(q,0,0,[(6.2,3.06,3.06),(6.3,3.4,3.4),(6.46,3.4,3.4),(6.56,2.9,2.9),(6.74,2.5,2.5)],light)
    rings(q,[fluted(6.7,2.16,.1),fluted(6.98,2.16,.1),fluted(7.1,1.9,.1)],light)
    rings(q,[fluted(7.08,1.74,.1),fluted(13.1,1.12,.1)],m)
    for z,w in ((7.9,1.76),(12.5,1.27)):
        rings(q,[fluted(z,w-.02,.1),fluted(z+.06,w+.04,.1),fluted(z+.16,w+.04,.1),fluted(z+.22,w-.02,.1)],light)
    rings(q,[fluted(13.05,1.16,.1),fluted(13.2,1.32,.1),fluted(13.3,1.26,.1),fluted(13.55,1.52,.08),fluted(13.7,1.8,.06),fluted(13.86,1.8,.06)],light)
    turned(q,0,0,[(13.86,.8),(14.06,.8),(14.1,.7),(14.36,.68)],light,16)
    liberty(Frame(q,0,0,14.26,.12,1.06))
    for s in (-1,1):                                            # the lions on their blocks, in front of the pedestal
        p = Frame(q,3.02*s,-1.35)
        frieze(p,0,0,[(.88,1.72,3.7),(1.2,1.72,3.7),(1.3,1.5,3.46),(1.95,1.5,3.46),(2.02,1.66,3.62),(2.14,1.66,3.62)],light)
        lion(Frame(p,0,.05,2.13),s)
    finish(b,'Паметник на свободата')


monument()
taken.reserve(MX,0.,6.6,6.6,TURN,fixed=True)

# ----------------------------------------------------------------------------------------------------------------------
group('11  •  Доходно здание')
THEATRE = (-5.95,4.35,-.07,.92)                                 # the middle of its front, its turn and its scale


def window(f, u, z, w, h, frame='Дограма', glass=None, head='flat', sill=True, bars=True, deep=.05):
    """A window: the pane, its mullion, a moulded frame, and a round head, a gable or a flat hood over it."""
    glass = glass or ('Прозорец' if dice.random() < .5 else 'Стъкло')
    line = bow(u,z,w,h,6) if head == 'round' else slot(u,z,w,h)
    sheet(f,line,-.012,glass)
    moulding(f,line,.028,deep,frame)
    if bars:
        f.block(u,-.02,z+h*.5-(.0 if head != 'round' else w*.12),.018,.02,h-(.0 if head != 'round' else w*.24),frame)
        f.block(u,-.023,z+h*(.68 if head != 'round' else .6),w,.018,.018,frame)
    if sill:
        f.block(u,-.035,z-.02,w+.09,.08,.035,frame)
    if head == 'gable':
        polygon(f,[(u-w/2-.06,z+h+.05),(u+w/2+.06,z+h+.05),(u,z+h+.05+.32*w+.04)],-.075,.07,frame)
        f.block(u,-.045,z+h+.04,w+.15,.095,.03,frame)
    elif head == 'bow':
        polygon(f,[(u-w/2-.06,z+h+.05),(u+w/2+.06,z+h+.05)]+[(u+(w/2+.05)*cos(pi*i/6),z+h+.05+(.3*w+.03)*sin(pi*i/6)) for i in range(1,6)],-.075,.07,frame)
        f.block(u,-.045,z+h+.04,w+.15,.095,.03,frame)
    elif head == 'hood':
        f.block(u,-.045,z+h+.055,w+.13,.095,.035,frame)


def garland(f, u, z, w, m='Гипс', drop=.35):
    """A festoon of leaves between two knots."""
    n = 6
    limb(f,[(u+w*(i/n-.5),-.03-.02*sin(pi*i/n),z-w*drop*sin(pi*i/n)) for i in range(n+1)],[.016+.02*sin(pi*i/n) for i in range(n+1)],m,5,False)
    for s in (-1,1):
        orb(f,(u+s*w/2,-.03,z+.01),.028,m,5)


def mask(f, u, z, r, m='Гипс'):
    """A carved head with a wreath."""
    orb(f,(u,-.03,z),r,m,7,1.25*r)
    for i in range(7):
        a = pi*(i/6)
        orb(f,(u+1.15*r*cos(a),-.03,z+.25*r+1.15*r*sin(a)),.42*r,m,5)


def pillar(f, u, z0, z1, r, m='Гипс', out=.0):
    """A half column with a base and a capital."""
    h = z1-z0
    turned(f,u,-out,[(z0,1.5*r),(z0+.05,1.5*r),(z0+.08,1.12*r),(z0+.1*h,r),(z1-.15,.86*r),(z1-.14,1.02*r),(z1-.11,.95*r),(z1-.04,1.5*r)],m,9)
    f.block(u,-out,z1-.02,3.1*r,3.1*r,.04,m)
    for s in (-1,1):
        orb(f,(u+1.15*s*r,-out-r,z1-.06),.45*r,m,5)


def balustrade(f, u0, u1, z, h, m='Гипс', step=.105):
    """Turned balusters under a rail, between two pedestals."""
    n = max(1,round((u1-u0)/step))
    f.block((u0+u1)/2,0,z+.02,u1-u0,.09,.04,m)
    f.block((u0+u1)/2,0,z+h-.022,u1-u0,.1,.044,m)
    for i in range(n):
        turned(f,u0+(u1-u0)*(i+.5)/n,0,[(z+.04,.016),(z+.32*h,.036),(z+.62*h,.014),(z+h-.044,.024)],m,5,caps=False)


def figure(q, h, kind, m='Статуя'):
    """One of the seven figures on the roof, h high. kind chooses what it holds."""
    k = h/1.8
    f = Frame(q,0,0,0,(0.,.35,-.35,.2,-.2,.5)[kind%6],k)
    turned(f,0,0,[(0,.34),(.08,.34),(.1,.3),(.6,.24),(.95,.23),(1.08,.18),(1.32,.23),(1.44,.18),(1.5,.07),(1.56,.06)],m,9,stretch=.82)
    for i in range(6):
        a = tau*i/6+.3
        limb(f,((.27*cos(a),.22*sin(a),.08),(.23*cos(a+.1),.19*sin(a+.1),.6),(.17*cos(a+.2),.14*sin(a+.2),1.06)),(.06,.05,.02),m,4,False)
    orb(f,(0,-.01,1.68),.115,m,7,.14)
    left = ((-.52,-.12,1.62),(-.36,-.3,1.1),(-.5,-.1,1.9),(-.34,-.24,.96),(-.6,-.1,1.3),(-.3,-.32,1.24))[kind%6]
    right = ((.3,-.26,.98),(.56,-.1,1.72),(.34,-.3,1.16),(.52,-.16,1.55),(.32,-.24,.94),(.5,-.1,1.86))[kind%6]
    for s,p in ((-1,left),(1,right)):
        limb(f,((.2*s,0,1.38),((p[0]+.3*s)/2,(p[1])/2,(p[2]+1.24)/2),p),(.075,.062,.045),m,5)
    if kind == 0:
        limb(f,((-.52,-.12,1.62),(-.52,-.12,2.05)),(.05,.02),m,5)
    elif kind == 1:
        turned(Frame(f,.36,-.3,.0),0,0,[(0,.05),(1.7,.05)],m,5)
    elif kind == 2:
        orb(f,(.34,-.34,1.24),.16,m,7)
    elif kind == 3:
        f.block(.52,-.18,1.66,.3,.05,.24,m)
    elif kind == 4:
        limb(f,((-.6,-.1,.02),(-.6,-.1,1.7),(-.6,-.1,1.95)),(.035,.035,.1),m,5)
    else:
        limb(f,((.5,-.1,1.8),(.5,-.1,2.06),(.4,-.1,2.2)),(.06,.09,.02),m,5)


def mercury(q, h, m='Статуя'):
    """Winged Mercury, who runs on one foot over a globe with his staff held high."""
    f = Frame(q,0,0,0,.0,h/2.3)
    orb(f,(0,0,.2),.24,m,10)
    limb(f,((0.,0,.4),(.02,.03,.8),(-.02,0,1.18)),(.05,.075,.12),m,7)
    limb(f,((-.02,0,1.18),(.3,-.12,1.02),(.42,.22,.74),(.5,.36,.7)),(.12,.09,.06,.04),m,7)
    limb(f,((-.02,0,1.14),(-.05,-.02,1.42),(-.1,-.03,1.68),(-.1,-.03,1.78)),((.13,.1),(.12,.09),(.17,.1),(.07,.07)),m,8)
    orb(f,(-.13,-.04,1.93),.1,m,8,.125)
    lathe(f,-.13,-.04,[(1.96,.15),(1.98,.155),(2.0,.1),(2.06,.05)],m,9)
    limb(f,((-.26,-.02,1.68),(-.42,-.04,1.86),(-.5,-.05,2.14)),(.06,.05,.035),m,6)
    limb(f,((.06,-.02,1.68),(.3,-.1,1.56),(.46,-.2,1.66)),(.06,.05,.035),m,6)
    limb(f,((-.52,-.05,1.96),(-.5,-.05,2.52)),(.018,.018),'Злато',4)
    for s in (-1,1):
        limb(f,((-.5,-.05,2.12),(-.5+.08*s,-.05,2.26),(-.5,-.05,2.36),(-.5+.06*s,-.05,2.46)),(.014,.016,.016,.018),'Злато',4)
        f.add([(-.5,-.05,2.5),(-.5+.2*s,-.05,2.62),(-.5+.16*s,-.05,2.5),(-.5,-.05,2.44)],[(0,1,2,3),(3,2,1,0)],'Злато')
        f.add([(-.13+.1*s,-.02,1.98),(-.13+.34*s,.04,2.18),(-.13+.28*s,.03,2.02)],[(0,1,2),(2,1,0)],m)           # wings on his hat
    for a,b,z in ((.0,.03,.46),(.44,.24,.74)):                                                                     # and on his feet
        f.add([(a,b,z),(a+.24,b+.02,z+.2),(a+.2,b+.02,z+.02)],[(0,1,2),(2,1,0)],m)
    limb(f,((.1,.08,1.56),(.3,.24,1.4),(.52,.3,1.5),(.66,.34,1.36)),((.05,.1),(.05,.14),(.04,.12),(.02,.05)),m,6)   # a veil in the wind


def theatre():
    """The Profit-Yielding Building: arcades below, a tall first floor with columns, a low second floor, and seven figures over the cornice."""
    b = city_parts()
    q = Frame(b,THEATRE[0],THEATRE[1],0.,*THEATRE[2:])
    wall, trim, rust = 'Мазилка крем', 'Гипс', 'Рустика'
    L, D, CENTRE, WING, H1, H2, H3 = 8.7,3.5,1.34,3.3,1.08,2.2,2.84
    parts = ((-CENTRE,CENTRE,.2),(-L/2,-WING,.14),(WING,L/2,.14),(-WING,-CENTRE,0.),(CENTRE,WING,0.))
    for a,c,out in parts:
        for z0,z1,m in ((-.1,H1,rust),(H1,H3,wall)):
            q.block((a+c)/2,(D-out)/2,(z0+z1)/2,c-a,D+out,z1-z0,m)
        w = c-a+(.06 if out else 0.)
        for z,h,o in ((.1,.2,.042),(H1+.03,.09,.07),(H1+.11,.05,.04),(H2+.06,.045,.035),(H3+.03,.06,.05),(H3+.13,.12,.11),(H3+.2,.05,.17)):
            q.block((a+c)/2,(D-out-o)/2,z+(.004 if out else 0.),w,D+out+o+(.006 if out else 0.),h,trim if z > .2 else 'Цокъл')
        n = round((c-a)/.085)
        for i in range(n):                                      # dentils below the cornice
            q.block(a+(c-a)*(i+.5)/n,-out-.08,H3+.07,.04,.06,.05,trim)
    top = H3+.225
    # ground floor: arcades, wider in the middle where the doors are
    f = Frame(q,0,-.2)
    for i in (-1,0,1):
        line = bow(.86*i,.02,.6,.96,8)
        sheet(f,line,-.012,'Витрина')
        moulding(f,line,.07,.05,trim)
        f.block(.86*i,-.05,1.0,.09,.08,.13,trim)
        for s in (-1,0,1):
            f.block(.86*i+.15*s,-.025,.36,.026,.03,.68,'Дограма кафява')
        f.block(.86*i,-.028,.7,.6,.03,.03,'Дограма кафява')
    for i in range(3):
        f.block(0,-.16-.1*(2-i),-.02+.035*i,2.75-.1*i,.3+.2*(2-i),.05,'Гранит')
    for s in (-1,1):
        g, p = Frame(q,0,0.), Frame(q,0,-.14)
        for i in range(4):
            u = s*(CENTRE+(WING-CENTRE)*(i+.5)/4)
            line = bow(u,.06,.35,.84,8)
            sheet(g,line,-.012,'Витрина')
            moulding(g,line,.05,.05,trim)
            g.block(u,-.04,.93,.06,.07,.1,trim)
            g.block(u,-.025,.38,.024,.03,.64,'Дограма кафява')
            g.block(u,-.028,.62,.35,.03,.026,'Дограма кафява')
            g.block(u,-.13,.05,.5,.22,.0999,'Гранит')
        for i in range(2):
            u = s*(WING+(L/2-WING)*(i+.5)/2)
            line = bow(u,.06,.36,.86,8)
            sheet(p,line,-.012,'Витрина')
            moulding(p,line,.05,.05,trim)
            p.block(u,-.04,.95,.06,.07,.1,trim)
            p.block(u,-.025,.38,.024,.03,.64,'Дограма кафява')
            p.block(u,-.028,.62,.36,.03,.026,'Дограма кафява')
    # the middle: three great windows between pairs of columns
    for i in (-1,0,1):
        window(f,.86*i,H1+.24,.44,.84,trim,'Прозорец','round',deep=.07)
        mask(f,.86*i,H1+1.13,.045)
        window(f,.86*i,H2+.16,.3,.34,trim,head='flat')
        balustrade(Frame(f,0,-.13),.86*i-.27,.86*i+.27,H1+.15,.17,trim,.075)
        f.block(.86*i,-.08,H1+.125,.62,.2,.05,trim)
    for u in (-1.27,-.43,.43,1.27):
        for s in ((-.075,.075) if abs(u) < 1. else (-.0,)):
            pillar(f,u+s,H1+.15,H3-.02,.045,trim,.06)
    for s in (-1,1):
        g, p = Frame(q,0,0.), Frame(q,0,-.14)
        for i in range(4):
            u = s*(CENTRE+(WING-CENTRE)*(i+.5)/4)
            window(g,u,H1+.24,.23,.68,trim,head=('gable','bow')[i%2])
            window(g,u,H2+.17,.21,.3,trim)
            garland(g,u,H2+.05,.25,trim,.3)
            g.block(u,-.02,H1+.17,.3,.05,.07,trim)
        for i in range(5):
            u = s*(CENTRE+(WING-CENTRE)*i/4)
            g.block(u,-.025,(H1+.14+H3)/2,.085,.05,H3-H1-.16,trim)
            g.block(u,-.035,H3-.07,.13,.07,.08,trim)
        for i in range(2):
            u = s*(WING+(L/2-WING)*(i+.5)/2)
            window(p,u,H1+.24,.26,.76,trim,'Прозорец' if i else None,'round')
            window(p,u,H2+.17,.23,.3,trim)
            garland(p,u,H2+.05,.3,trim,.3)
        for i in range(3):
            pillar(p,s*(WING+.04+(L/2-WING-.08)*i/2),H1+.15,H3-.02,.04,trim,.045)
    # the ends of the house: plain windows in three rows
    for a,g in ((pi/2,Frame(q,L/2,D/2-.07,0.,pi/2)),(-pi/2,Frame(q,-L/2,D/2-.07,0.,-pi/2))):
        for i in range(6):
            u = ((i+.5)/6-.5)*(D-.1)
            line = bow(u,.06,.32,.8,6)
            sheet(g,line,-.012,'Стъкло')
            moulding(g,line,.04,.04,trim)
            window(g,u,H1+.24,.22,.66,trim,head='hood')
            window(g,u,H2+.17,.2,.3,trim)
    # the attic with its balustrade, the roof and the figures
    for s in (-1,1):
        balustrade(Frame(q,0,.06),s*2.32-.93,s*2.32+.93,top,.24,trim)
        for u,v in ((s*3.4,-.06),(s*4.24,-.06),(s*1.3,-.08)):
            q.block(u,v+.08,top+.19,.2,.2,.38,trim)
            q.block(u,v+.08,top+.39,.25,.25,.045,trim)
        q.block(s*3.82,.05,top+.14,.68,.14,.28,trim)
        q.block(s*3.82,.05,top+.3,.74,.19,.04,trim)
        garland(Frame(q,0,-.02),s*3.82,top+.23,.5,trim,.28)
        balustrade(Frame(q,s*(L/2-.06),1.8,0.,pi/2),-1.6,1.6,top,.24,trim)
    q.block(0,.04,top+.2,2.3,.26,.4,trim)
    polygon(Frame(q,0,-.09),[(-1.12,top+.4),(1.12,top+.4)]+[(1.0*cos(pi*i/12),top+.4+.36*sin(pi*i/12)) for i in range(1,12)],0.,.24,trim)
    f = Frame(q,0,-.1)
    oval = [(.17*cos(tau*i/14),top+.42+.13*sin(tau*i/14)) for i in range(14)]
    sheet(f,oval,-.012,'Часовник')
    moulding(f,oval,.045,.05,trim,False)
    for s in (-1,1):
        garland(f,s*.6,top+.36,.5,trim,.24)
        limb(f,((s*.24,-.03,top+.6),(s*.5,-.05,top+.56),(s*.78,-.03,top+.45),(s*.9,-.05,top+.5)),(.03,.05,.04,.025),trim,5)
    q.block(0,.06,top+.84,.42,.36,.2,trim)
    q.block(0,.06,top+.955,.5,.44,.05,trim)
    mercury(Frame(q,0,.06,top+.97),1.12)
    for k,u in enumerate((-4.24,-3.4,-1.3,1.3,3.4,4.24)):
        figure(Frame(q,u,.02,top+.41),.62,k)
    frieze(q,0,1.86,[(top-.03,L-.35,2.95),(top+.16,L-.7,2.6),(top+.3,L-1.6,1.7)],'Цинк тъмен')
    for u in (-3.1,-1.9,1.9,3.1):
        q.block(u,2.5,top+.3,.2,.26,.5,'Мазилка охра')
        q.block(u,2.5,top+.57,.26,.32,.05,trim)
    for u in (-2.5,2.5):
        frieze(q,u,1.7,[(top+.2,.9,.62),(top+.42,.9,.62),(top+.52,.5,.24)],'Стъкло')
    finish(b,'Доходно здание')


theatre()
taken.reserve(THEATRE[0],THEATRE[1]+1.6,8.7,3.8,THEATRE[2],fixed=True)
town.reserve(THEATRE[0],THEATRE[1]+1.6,8.9,4.1,THEATRE[2])

# ----------------------------------------------------------------------------------------------------------------------
group('12  •  Къщи около площада')


def awning(f, u, z, w, tone, out=.24):
    """A sloping cloth over a shop window, with a scalloped edge."""
    a, b = u-w/2, u+w/2
    f.add([(a,-.03,z),(b,-.03,z),(b,-out,z-.1),(a,-out,z-.1),(a,-out,z-.15),(b,-out,z-.15)],[(3,2,1,0),(4,5,2,3),(0,1,2,3),(3,2,5,4)],tone)
    for s,e in ((a,1),(b,-1)):
        f.add([(s,-.03,z),(s,-out,z-.1),(s,-.03,z-.1)],[(0,1,2),(2,1,0)],tone)


def balcony(f, u, z, w, iron='Желязо', out=.2):
    """A stone slab on two consoles with a wrought railing."""
    f.block(u,-out/2,z,w,out,.05,'Гипс')
    for s in (-1,1):
        polygon(f,[(u+s*(w/2-.08)-.025,z-.03),(u+s*(w/2-.08)-.025,z-.16),(u+s*(w/2-.08)+.025,z-.16),(u+s*(w/2-.08)+.025,z-.03)],-.12,.12,'Гипс')
    n = max(4,round(w/.075))
    for i in range(n+1):
        f.block(u-w/2+.02+(w-.04)*i/n,-out+.02,z+.13,.012,.012,.2,iron)
    f.block(u,-out+.02,z+.235,w,.026,.02,iron)
    for s in (-1,1):
        f.block(u+s*(w/2-.02),-out/2,z+.235,.022,out,.02,iron)
        f.block(u+s*(w/2-.02),-out/2,z+.13,.012,.012,.2,iron)


def shopfront(f, s, h, r, awn):
    """A ground floor with shop windows and a door between flat piers."""
    n = max(1,round(s/.82))
    door = r.randrange(n)
    for i in range(n):
        u = (i+.5)*s/n-s/2
        w = s/n-.2
        if i == door:
            line = bow(u,.05,.34,h-.2,7)
            sheet(f,line,-.012,'Витрина')
            moulding(f,line,.045,.05,'Гипс')
            f.block(u,-.026,.05+.27,.3,.028,.54,'Дограма кафява')
            f.block(u,-.045,.3,.02,.02,.46,'Дърво тъмно')
            for e in (-1,1):
                pane(f,u+e*.075,-.042,.2,.09,.3,'Витрина')
        else:
            sheet(f,slot(u,.16,w,h-.34),-.012,'Витрина')
            moulding(f,slot(u,.16,w,h-.34),.035,.045,'Дограма кафява',False)
            f.block(u-w*.17,-.024,.16+(h-.34)/2,.02,.02,h-.34,'Дограма кафява')
            f.block(u+w*.17,-.024,.16+(h-.34)/2,.02,.02,h-.34,'Дограма кафява')
            f.block(u,-.026,.16+(h-.34)*.76,w,.022,.02,'Дограма кафява')
            if awn:
                awning(f,u,h-.1,w+.08,awn)
    for i in range(n+1):
        u = min(s/2-.05,max(-s/2+.05,i*s/n-s/2))
        f.block(u,-.025,h/2,.1,.05,h,'Гипс')


def facade(f, s, floors, heights, style, r, shops=True, awn=None, balconies=1, middle=None):
    """One street front of length s with everything a house of 1900 wears."""
    trim = 'Гипс'
    n = max(2,round(s/style.get('bay',.5)))
    z = heights[0]
    if shops:
        shopfront(f,s,z,r,awn)
    else:
        for i in range(n):
            window(f,(i+.5)*s/n-s/2,.26,.24,.46,trim,head='flat')
    f.block(0,-.03,z+.02,s+.05,.075,.06,trim)
    for k in range(1,floors):
        h = heights[k]
        for i in range(n):
            u = (i+.5)*s/n-s/2
            tall = k == 1
            head = style['heads'][min(k-1,len(style['heads'])-1)]
            window(f,u,z+.2,.235,h*(.62 if tall else .54),trim,head=head)
            if tall and style.get('mask') and i%2 == (n//2)%2:
                mask(f,u,z+.2+h*.62+(.21 if head in ('gable','bow') else .12),.032)
            elif not tall and style.get('garland'):
                garland(f,u,z+.13,.25,trim,.24)
        if k == 1:
            for i in range(balconies):
                balcony(f,((i+.5)/balconies-.5)*s*.98 if balconies > 1 else (s/n*.5 if n%2 == 0 else 0.),z+.17,s/n*(1.7 if n%2 == 0 else .9))
        z += h
        if k < floors-1:
            f.block(0,-.018,z+.02,s+.03,.045,.04,trim)
    if style.get('pilasters'):
        for i in range(n+1):
            u = min(s/2-.04,max(-s/2+.04,i*s/n-s/2))
            f.block(u,-.02,(heights[0]+z)/2+.03,.07,.045,z-heights[0]-.1,trim)
            f.block(u,-.03,z-.07,.11,.065,.07,trim)
    m = round(s/.17)
    for i in range(m):                                          # brackets below the cornice
        f.block((i+.5)*s/m-s/2,-.05,z-.03,.04,.09,.07,trim)
    return z


def curved_gable(f, u, z, w, h, wall, seed=0):
    """An Art Nouveau gable with a round window and a mask."""
    line = [(-.5,0.),(.5,0.),(.5,.22),(.42,.3),(.36,.52),(.26,.6),(.2,.84),(.1,.97),(0.,1.),(-.1,.97),(-.2,.84),(-.26,.6),(-.36,.52),(-.42,.3),(-.5,.22)]
    line = [(u+a*w,z+b*h) for a,b in line]
    polygon(f,line,-.05,.16,wall)
    moulding(f,line,.04,.09,'Гипс',True,-.05)
    c = [(u+.13*cos(tau*i/12),z+.45*h+.13*sin(tau*i/12)) for i in range(12)]
    sheet(f,c,-.062,'Стъкло')
    moulding(f,c,.035,.1,'Гипс',False,-.05)
    for s in (-1,1):                                            # stems of leaves climb up on both sides of the window
        limb(Frame(f,0,-.05),((u+s*.1,-.02,z+.1*h),(u+s*.27,-.03,z+.24*h),(u+s*.24,-.03,z+.5*h),(u+s*.1,-.02,z+.74*h)),(.012,.03,.026,.012),'Гипс',5,False)
        orb(Frame(f,0,-.05),(u+s*.29,-.03,z+.32*h),.03,'Гипс',5)
    polygon(Frame(f,0,-.05),[(u-.05,z+.7*h),(u+.05,z+.7*h),(u+.07,z+.86*h),(u,z+.92*h),(u-.07,z+.86*h)],-.035,.04,'Гипс')
    for s in (-1,1):
        turned(f,u+s*w*.46,.02,[(z+.22*h,.05),(z+.22*h+.05,.05),(z+.22*h+.1,.035),(z+.22*h+.16,.055),(z+.22*h+.26,.01)],'Гипс',7)


def mansard(q, w, l, z, h, m, low='Цинк', dormers=()):
    """A steep lower roof with dormers and a flat upper one. dormers lists the sides that get them."""
    e = .1
    a, b = w/2+e, l/2+e
    i = .28*h+e
    ring = lambda p,o,t: [(-p,-o,t),(p,-o,t),(p,o,t),(-p,o,t)]
    # Lap the zinc over the cornice so the eave remains closed at full tilt.
    q.block(0,0,z+.008,2*a+.06,2*b+.06,.078,'Гипс')
    rings(q,[ring(a,b,z+.011),ring(a-i,b-i,z+.72*h)],m)
    rings(q,[ring(a-i+.04,b-i+.04,z+.7*h),ring(a-i+.04,b-i+.04,z+.76*h),ring(max(.05,a-i-.7*b),max(.04,.22*(b-i)),z+h)],low)
    for k,(f,s) in enumerate(sides(q,w,l)):
        if k in dormers:
            n = max(1,round(s/.95))
            for j in range(n):
                u = (j+.5)*s/n-s/2
                g = Frame(f,u,.02)
                g.block(0,.16,z+.3*h,.32,.3,.42*h,'Гипс')
                pane(g,0,-.002,z+.17*h,.2,.27*h,'Прозорец' if j%2 else 'Стъкло')
                g.block(0,-.006,z+.3*h,.018,.02,.27*h,'Гипс')
                polygon(g,[(-.2,z+.5*h),(.2,z+.5*h)]+[(.2*cos(pi*t/6),z+.5*h+.14*sin(pi*t/6)) for t in range(1,6)],-.05,.38,low)


def turret(q, u, v, z0, z1, r, wall, cap='Цинк', n=10):
    """A round bay on a corner with windows on two floors, a zinc dome, a lantern and a spike."""
    turned(q,u,v,[(z0-.34,.02),(z0-.2,.5*r),(z0-.06,1.02*r),(z0,1.08*r)],'Гипс',n)
    lathe(q,u,v,[(z0,r),(z1,r)],wall,n,.0)
    for z in (z0+.02,(z0+z1)/2,z1-.02):
        lathe(q,u,v,[(z-.03,1.02*r),(z-.02,1.12*r),(z+.03,1.12*r),(z+.04,1.02*r)],'Гипс',n)
    side = 2*r*sin(pi/n)
    for i in range(n):
        a = tau*(i+.5)/n
        if sin(a) > .5:
            continue
        f = Frame(q,u+r*cos(pi/n)*cos(a),v+r*cos(pi/n)*sin(a),0.,a+pi/2)
        for z in (z0+.14,(z0+z1)/2+.12):
            h = (z1-z0)/2-.32
            line = bow(0,z,side*.66,h,5)
            sheet(f,line,-.01,'Прозорец' if i%3 else 'Стъкло')
            moulding(f,line,.024,.03,'Гипс')
            f.block(0,-.018,z+h*.42,.014,.016,h*.84,'Гипс')
    turned(q,u,v,[(z1,1.24*r),(z1+.06,1.26*r),(z1+.1,1.05*r),(z1+.3,1.12*r),(z1+.55,1.*r),(z1+.8,.68*r),(z1+.96,.34*r),(z1+1.04,.24*r)],cap,n+2)
    turned(q,u,v,[(z1+1.03,.24*r),(z1+1.05,.28*r),(z1+1.26,.26*r),(z1+1.28,.36*r),(z1+1.36,.26*r),(z1+1.5,.08*r),(z1+1.9,.02)],cap,8)
    orb(q,(u,v,z1+1.72),.055,'Злато',7)


def house(b, x, d, turn, w, l, floors, wall, look, *, k=None, side=None, roof='tile', shops=True, awn=None, corner=None, gable=False, seed=0, balconies=1, tone='Керемиди', high=None):
    """A town house of about 1900. side is -1 or 1 for the flank that is seen; corner sets a turret there."""
    r = Random(seed+31)
    k = k or size(d)/size(7.)
    q = Frame(b,x,d,0.,turn,k)
    heights = [(.98,.92,.8,.74)[i]*(high or 1.) for i in range(floors)]
    top = sum(heights)
    q.block(0,0,top/2-.1,w,l,top+.2,wall)
    q.block(0,0,.06,w+.06,l+.06,.14,'Цокъл')
    faces = sides(q,w,l)
    facade(*faces[0],floors,heights,look,r,shops,awn,balconies)
    if side:
        facade(*faces[1 if side > 0 else 3],floors,heights,look,r,shops and l > 2.,awn,0)
    for i,s in ((0,1.),(1,1.)):
        q.block(0,0,top+.02+.05*i,w+.16+.14*i,l+.16+.14*i,.06,'Гипс')
    z = top+.09
    if roof == 'mansard':
        mansard(q,w,l,z,.86,'Цинк тъмен' if tone == 'zinc' else tone,'Цинк',(0,) if not side else (0,1 if side > 0 else 3))
        peak = z+.86
    elif roof == 'gabled':
        gabled(q,w,l,z,.34*l,tone,.09,.05,wall,.02)
        peak = z+.34*l
    else:
        hipped(q,w+.2,l+.2,z,.3*min(w,l),tone,.04)
        peak = z+.3*min(w,l)
    if gable:
        curved_gable(Frame(q,0,-l/2+.0),0.,top+.06,min(1.25,w*.46),.95,wall,seed)
    for i in range(1+(w > 2.4)):
        u = (-.3,.27)[i]*w
        q.block(u,.16*l,peak-.12,.24,.2,.62,'Мазилка сива')
        q.block(u,.16*l,peak+.21,.3,.26,.05,'Гипс')
        for s in (-1,1):
            turned(q,u+s*.06,.16*l,[(peak+.23,.035),(peak+.34,.03)],'Керемиди стари',6)
    if corner:
        turret(q,corner*(w/2-.02),-l/2+.02,heights[0]+.02,top+.12,.36,wall)
    taken.reserve(x,d,(w+.5)*k,(l+.5)*k,turn,fixed=True)
    town.reserve(x,d,(w+.5)*k,(l+.7)*k,turn)
    return q, top


VIENNA = dict(bay=.52,heads=('gable','hood'),mask=True,garland=True,pilasters=True)
SECESSION = dict(bay=.56,heads=('round','round'),mask=True,garland=True)
PLAIN = dict(bay=.5,heads=('hood','flat'),garland=True)
BAROQUE = dict(bay=.54,heads=('bow','hood'),mask=True,garland=True,pilasters=True)

b = city_parts()
house(b,6.5,5.75,-.05,3.3,2.7,3,'Мазилка розова',VIENNA,side=-1,corner=-1,roof='mansard',tone='zinc',awn='Платно бяло',seed=1)
house(b,9.25,5.95,-.04,2.05,2.6,2,'Мазилка шамфъстък',SECESSION,gable=True,awn='Платно зелено',seed=2)
house(b,11.75,5.7,-.1,2.7,2.7,3,'Мазилка охра',BAROQUE,roof='tile',gable=True,awn='Платно бяло',seed=3,balconies=1)
finish(b,'Къщи • север')

# On the left a low pistachio house and a white one stand beside the museum. They are seen against the sun, so their right flanks matter less.
b = city_parts()
house(b,-21.1,5.9,.3,3.4,2.7,2,'Мазилка шамфъстък',PLAIN,side=1,roof='tile',seed=4,awn='Платно червено')
house(b,-24.5,3.4,.42,3.,2.7,2,'Мазилка бяла',PLAIN,side=1,roof='tile',tone='Керемиди стари',seed=5)
finish(b,'Къщи • запад')


def palace():
    """The museum in the former palace: two tall floors in warm white, a columned middle with a balcony and a pediment, a low roof of zinc."""
    b = city_parts()
    x, d, turn = -15.3,6.95,.13
    q = Frame(b,x,d,0.,turn,.98)
    wall, trim = 'Мазилка бяла', 'Гипс'
    W, D, H1, H2 = 5.8,3.,1.02,2.18
    q.block(0,0,H2/2-.1,W,D,H2+.2,wall)
    q.block(0,-D/2+.02,H2/2-.1,2.1,.4,H2+.2,wall)
    q.block(0,0,.07,W+.08,D+.08,.16,'Цокъл')
    f = Frame(q,0,-D/2)
    g = Frame(q,0,-D/2-.18)
    for s in (-1,1):
        for i in range(4):
            u = s*(1.05+(W/2-1.05)*(i+.5)/4)
            window(f,u,.24,.24,.5,trim,head='round')
            window(f,u,H1+.22,.25,.62,trim,head='gable' if i%2 else 'bow')
            garland(f,u,H1+.13,.26)
        for i in range(5):
            u = s*(1.05+(W/2-1.05)*i/4)
            f.block(min(W/2-.04,max(-W/2+.04,u)),-.02,(H1+H2)/2+.05,.08,.045,H2-H1-.08,trim)
    line = bow(0,.06,.42,.76,8)
    for u in (-.66,0.,.66):
        line = bow(u,.06,.4,.78,8)
        sheet(g,line,-.012,'Витрина')
        moulding(g,line,.05,.05,trim)
        g.block(u,-.026,.34,.03,.03,.56,'Дограма кафява')
        window(g,u,H1+.2,.34,.72,trim,'Прозорец','round')
    for u in (-1.,-.33,.33,1.):
        pillar(g,u,H1+.1,H2-.02,.05,trim,.05)
    g.block(0,-.17,H1+.06,2.2,.4,.07,trim)
    balustrade(Frame(g,0,-.34),-1.08,1.08,H1+.09,.19,trim,.09)
    for u in (-1.04,-.35,.35,1.04):
        pillar(g,u,0.,H1+.03,.055,trim,.3)
    for z,o,h in ((H1+.03,.05,.07),(H2+.03,.06,.06),(H2+.1,.14,.07)):
        q.block(0,0,z,W+2*o,D+2*o,h,trim)
        q.block(0,-D/2-.05,z,2.1+2*o,.3+2*o,h+.004,trim)
    n = round(W/.16)
    for i in range(n):
        f.block((i+.5)*W/n-W/2,-.08,H2-.03,.045,.12,.06,trim)
    polygon(Frame(g,0,.0),[(-1.2,H2+.14),(1.2,H2+.14),(0.,H2+.62)],-.06,.5,trim)
    polygon(Frame(g,0,-.07),[(-.98,H2+.18),(.98,H2+.18),(0.,H2+.56)],-.01,.02,wall)
    turned(Frame(g,0,-.1,H2+.3,0.),0,0,[(-.0,.0),(.0,.1)],trim,10)
    mask(Frame(g,0,-.1),0,H2+.31,.06)
    for u in (-.42,.42):
        garland(Frame(g,0,-.1),u,H2+.27,.42)
    hipped(q,W+.2,D+.2,H2+.13,.62,'Цинк тъмен',.0)
    for u in (-1.9,1.9):
        q.block(u,.3,H2+.6,.22,.24,.6,wall)
        q.block(u,.3,H2+.92,.28,.3,.05,trim)
    side = Frame(q,W/2,0.,0.,pi/2)
    for i in range(4):
        u = ((i+.5)/4-.5)*D
        window(side,u,.24,.24,.5,trim,head='round')
        window(side,u,H1+.22,.25,.62,trim,head='gable')
    limb(q,((0,-.9,H2+.4),(0,-.9,H2+1.5)),(.022,.014),'Желязо',5)
    finish(b,'Музей в двореца')
    tricolour('Знаме • музей',*[a+c for a,c in zip((x,d),(sin(turn)*.9,-cos(turn)*.9))],3.46,.5,('fbf8f0','3f8f5a','c8362e'),turn)
    taken.reserve(x,d,6.4,3.8,turn,fixed=True)
    town.reserve(x,d,6.4,4.,turn)


def court():
    """The law court: a broad front of pale stone with a row of tall columns over a flight of steps. It faces the monument and the evening sun."""
    b = city_parts()
    x, d, turn, k = 17.3,2.6,-.82,1.18
    q = Frame(b,x,d,0.,turn,k)
    stone, trim = 'Камък светъл', 'Гипс'
    W, D, H1, H2 = 6.6,3.,.72,2.5
    q.block(0,0,H2/2-.1,W,D,H2+.2,stone)
    q.block(0,0,.32,W+.1,D+.1,.66,'Рустика')
    f = Frame(q,0,-D/2)
    for s in (-1,1):
        for i in range(3):
            u = s*(1.75+(W/2-1.75)*(i+.5)/3)
            window(Frame(f,0,-.05),u,.2,.26,.36,trim,head='flat')
            window(f,u,H1+.2,.28,.62,trim,head='gable')
            window(f,u,H1+1.08,.26,.42,trim,head='flat')
    for i in range(6):
        f.block(0,-.12-.1*(5-i),.06+.12*i,3.5+.2*(5-i)*.5,.24+.2*(5-i),.12,'Гранит')
    q.block(0,-D/2,H1+.88,3.42,.024,1.72,'Мазилка сива')
    for i in range(5):
        u = (i-2)*.64
        line = bow(u,H1+.02,.36,.86,8)
        sheet(Frame(f,0,-.02),line,-.012,'Витрина')
        moulding(Frame(f,0,-.02),line,.04,.04,trim)
        f.block(u,-.045,H1+.34,.026,.03,.62,'Дограма кафява')
        window(Frame(f,0,-.02),u,H1+1.1,.3,.42,trim)
    for i in range(6):
        pillar(f,(i-2.5)*.64,H1,H2-.02,.085,trim,.42)
    f.block(0,-.24,H2+.09,3.62,.72,.2,trim)
    f.block(0,-.24,H2+.23,3.8,.9,.08,trim)
    polygon(Frame(f,0,-.6),[(-1.86,H2+.27),(1.86,H2+.27),(0.,H2+.9)],0.,.9,trim)
    polygon(Frame(f,0,-.6),[(-1.5,H2+.32),(1.5,H2+.32),(0.,H2+.8)],-.01,.02,stone)
    # scales of justice in the pediment, without any lettering
    p = Frame(f,0,-.62)
    beam(p,(0,-.02,H2+.34),(0,-.02,H2+.7),.03,.03,'Бронз светъл')
    beam(p,(-.36,-.02,H2+.62),(.36,-.02,H2+.62),.025,.025,'Бронз светъл')
    for s in (-1,1):
        limb(p,((s*.34,-.03,H2+.61),(s*.34,-.03,H2+.46)),(.008,.008),'Бронз светъл',4)
        turned(p,s*.34,-.03,[(H2+.4,.03),(H2+.42,.08),(H2+.46,.1)],'Бронз светъл',9)
    for z,o,h in ((H2+.05,.05,.08),(H2+.13,.13,.07)):
        q.block(0,0,z,W+2*o,D+2*o,h,trim)
    n = round(W/.2)
    for i in range(n):
        u = (i+.5)*W/n-W/2
        if abs(u) > 1.95:
            f.block(u,-.08,H2-.02,.06,.12,.07,trim)
    hipped(q,W+.2,D+.2,H2+.165,.66,'Керемиди',.0)
    side = Frame(q,-W/2,0.,0.,-pi/2)
    for i in range(4):
        u = ((i+.5)/4-.5)*D
        window(Frame(side,0,-.05),u,.2,.26,.36,trim,head='flat')
        window(side,u,H1+.2,.28,.62,trim,head='gable')
        window(side,u,H1+1.08,.26,.42,trim,head='flat')
    for u in (-2.2,2.2):
        q.block(u,.5,H2+.66,.24,.26,.6,'Мазилка сива')
        q.block(u,.5,H2+.98,.3,.32,.05,trim)
    finish(b,'Съдебна палата')
    taken.reserve(x,d,W*k+.6,D*k+1.6,turn,fixed=True)
    town.reserve(x,d,W*k+.6,D*k+1.2,turn)


palace()
court()

# The right edge of the square: sunlit houses that come towards the viewer.
b = city_parts()
house(b,21.6,-6.6,-1.13,3.1,2.5,2,'Мазилка праскова',VIENNA,side=None,roof='mansard',tone='zinc',awn='Платно бяло',seed=7)
house(b,23.9,-12.4,-1.2,3.2,2.5,2,'Мазилка синя',BAROQUE,side=None,roof='tile',gable=True,awn='Платно червено',seed=8)
finish(b,'Къщи • изток')

# ----------------------------------------------------------------------------------------------------------------------
group('13  •  Стария град')
TOWN_END = 41.4                                                 # here the promenade along the river begins
station_u = lambda x, d: x*lens.scale(d,town.base(d))


def catholic():
    """The Catholic church: one pointed tower in front of a steep nave, pale stone."""
    town.put(bd.church(6.4,1,wall='sandstone',trim='stone',roof='Керемиди стари',cap='zinc',head='needle',slim=.95,clock=False),-12.2,13.6,.3,name='Католическа църква',flood=.5,sink=.05)


def orthodox():
    """The Orthodox church. Its nave lies below the street behind a parapet, so that hardly more than the roof and the green domes show."""
    x, d = 14.35,10.9
    z = town.base(d)
    b = city_parts()
    q = Frame(b,x,d,z,.42,1.3)
    wall, trim, green, tile = 'Мазилка бяла', 'Гипс', 'Мед', 'Керемиди стари'
    q.block(0,0,.2,4.,1.9,1.1,wall)
    gabled(q,4.,1.9,.75,.5,tile,.1,.05,wall)
    for f,s in (sides(q,4.,1.9)[0],sides(q,4.,1.9)[3]):
        n = round(s/.62)
        for i in range(n):
            line = bow((i+.5)*s/n-s/2,.18,.2,.42,6)
            sheet(f,line,-.012,'Стъкло')
            moulding(f,line,.04,.035,trim)
        f.block(0,-.02,.72,s+.04,.06,.07,trim)
    for u,v,r,h in ((.2,0.,.5,.62),(-1.25,0.,.27,.5),(1.5,0.,.27,.5)):
        lathe(q,u,v,[(.95,r),(1.2+h,r)],wall,12)
        lathe(q,u,v,[(1.18+h,r*1.1),(1.25+h,r*1.14)],trim,12)
        for i in range(12):
            a = tau*(i+.5)/12
            if sin(a) < .5:
                f = Frame(q,u+r*.968*cos(a),v+r*.968*sin(a),0.,a+pi/2)
                line = bow(0,1.32,r*.26,h*.62,4)
                sheet(f,line,-.008,'Прозорец')
        turned(q,u,v,[(1.25+h,r*1.02),(1.32+h,r*1.1),(1.25+h+.75*r,r*1.06),(1.25+h+1.25*r,r*.66),(1.25+h+1.6*r,r*.28),(1.25+h+2.*r,r*.08)],green,14)
        top = 1.25+h+2.*r
        orb(q,(u,v,top+.02),.07*r+.03,'Злато',6)
        q.block(u,v,top+.26,.025,.025,.4,'Злато')
        q.block(u,v,top+.32,.17,.025,.025,'Злато')
    # The bell tower beside the steps.
    p = Frame(q,-2.75,-.35)
    for z0,z1,w in ((-.4,1.35,.86),(1.35,2.3,.74)):
        p.block(0,0,(z0+z1)/2,w,w,z1-z0,wall)
        p.block(0,0,z1,w+.14,w+.14,.08,trim)
    for f,s in sides(Frame(p,0,0,0.),.74,.74):
        line = bow(0,1.52,.34,.62,6)
        sheet(f,line,-.01,'Сянка')
        moulding(f,line,.05,.04,trim)
        polygon(Frame(f,0,0),[(-.36,2.34),(.36,2.34),(0,2.66)],-.03,.05,trim)
    turned(p,0,0,[(2.34,.38),(2.5,.36),(2.8,.24),(3.05,.12),(3.1,.15),(3.24,.17),(3.38,.1),(3.62,.02)],green,10)
    p.block(0,0,3.78,.026,.026,.36,'Злато')
    p.block(0,0,3.84,.17,.026,.026,'Злато')
    # The parapet round the sunken yard, with a gap where the steps go down.
    for a,c in (((-3.6,-1.75),(-.6,-1.75)),((.6,-1.75),(2.7,-1.75)),((-3.6,-1.75),(-3.6,1.3)),((2.7,-1.75),(2.7,1.3))):
        L = hypot(c[0]-a[0],c[1]-a[1])
        f = Frame(q,(a[0]+c[0])/2,(a[1]+c[1])/2,0.,atan2(c[1]-a[1],c[0]-a[0]))
        f.block(0,0,.1,L,.12,.5,'Камък')
        f.block(0,0,.37,L+.1,.18,.05,'Камък светъл')
    for s in (-1,1):
        q.block(.6*s,-1.75,.18,.18,.2,.7,'Камък светъл')
        orb(q,(.6*s,-1.75,.62),.09,'Камък светъл',8)
    finish(b,'Църква Света Троица')
    town.reserve(x-.4,d,8.6,4.6,.42)
    taken.reserve(x-.4,d,8.6,4.6,.42,fixed=True)


def station():
    """The river station on the quay: two white floors with bands of glass, a roof terrace and a slim tower with a clock."""
    d = 43.2
    x = -.98/lens.scale(d,town.base(d))
    b = city_parts()
    q = Frame(b,x,d,town.base(d),.05,1.)
    white = 'Мазилка бяла'
    q.block(0,0,.14,2.3,.8,.36,white)
    q.block(.16,.05,.44,1.7,.66,.28,white)
    for z,w,l,o in ((.33,2.5,1.,0.),(.6,1.9,.86,.16)):
        q.block(o,.02,z,w,l,.045,'Гипс')
    q.face([(-1.08,-.402,.1),(1.08,-.402,.1),(1.08,-.402,.27),(-1.08,-.402,.27)],'Витрина')
    q.face([(-.62,-.285,.38),(.94,-.285,.38),(.94,-.285,.54),(-.62,-.285,.54)],'Прозорец')
    for i in range(10):
        q.block(-1.05+.233*i,-.415,.19,.022,.03,.2,'Гипс')
    q.block(-.86,.05,.72,.22,.22,1.1,white)
    q.block(-.86,.05,1.29,.28,.28,.05,'Гипс')
    c = [(-.86+.075*cos(tau*i/12),1.1+.075*sin(tau*i/12)) for i in range(12)]
    sheet(Frame(q,0,.05-.11),c,-.012,'Часовник')
    bd.veil(b,.12,0.,.1)
    finish(b,'Речна гара')
    town.reserve(x,d,3.,1.6,.05)


def promenade():
    """The quay: pale paving, a kerb of white stone at the water's edge, trees and lamps."""
    xs = np.linspace(-46.,46.,24)
    b = city_parts()
    pave, kerb = bd._matter('d8ccb6',town.haze,town.sky,grain=.8), bd._matter('f2ead9',town.haze,town.sky)
    ds = (TOWN_END-1.4,42.4,44.2,QUAY)
    for d0,d1 in zip(ds,ds[1:]):
        for x0,x1 in zip(xs,xs[1:]):
            b.face([(x0,d0,town.base(d0)-.03),(x1,d0,town.base(d0)-.03),(x1,d1,town.base(d1)-.03),(x0,d1,town.base(d1)-.03)],pave)
    z = town.base(QUAY)
    b.block(0,QUAY+.08,z-.3,92.,.24,.62,kerb)
    b.draw('Крайбрежна алея',0,0,0)
    for i in range(70):
        x = -38.+1.1*i+dice.uniform(-.2,.2)
        if not -2.6 < station_u(x,42.) < .6:
            town.tree(x,42.+dice.uniform(-.3,.5),dice.uniform(.22,.34))
        if i%2:
            town.spark(x+.5,45.4,1.4)


catholic()
orthodox()
station()
promenade()
# Two streets run down from the square: one to the river station, one with trees to the quay.
town.avenue([(-1.02,8.95),(-1.08,20.),(-1.16,31.),(-1.24,TOWN_END+1.)],1.15,trees=False,lamps=False)
town.avenue([(3.45,8.95),(3.95,20.),(4.5,31.),(5.1,TOWN_END+1.)],1.7,lamps=False)
for x,d,h,w,wall,turn in ((-8.9,12.4,3.1,.8,'cream',.2),(8.4,12.6,3.,.8,'rose',-.1),(20.,12.6,2.9,.85,'cream',.1),(-19.4,11.8,2.8,.8,'ochre',.2),(6.6,18.6,2.9,.75,'cream',.1),(-4.4,17.4,2.8,.75,'sage',.2),(22.5,16.,2.7,.8,'ochre',.0)):
    town.put(bd.tower(h,w,wall=wall,trim='stone',head='dome',cap='zinc',share=.66,storeys=3,clock=False),x,d,turn,name='Куполи',clear=.1)      # corner turrets of the houses behind
for i in range(12):                                             # no loose lights over the roadways, the lanterns stand beside them
    d = 9.6+2.6*i
    for xs,w in (((-1.02,-1.08,-1.16),1.),((3.45,3.95,4.5),.9)):
        town.reserve(float(np.interp(d,(8.2,20.,31.),xs)),d,w*town.size(d),2.7,.0)
mix = Random(1868)
town.fill(lambda x,d: mix.choices(('old','quarter','park'),(.62,.33,.05) if d < 30. else (.8,.16,.04))[0],where=lambda x,d: BACK(x) < d < TOWN_END,lamps=0,rise=.42,floors=(2,2,3,3),
          walls=('f3dcc0','ecb3a6','cbd9b0','e7b878','f7f0e2','f1d58e','dfe3e0'),roofs=('b95a3e','a64d38','c56b4a','8f4a39','7d8a93'),roof=('gable','gable','mansard'),paving='cdbfa8',lit=.3)
town.stats()

# ----------------------------------------------------------------------------------------------------------------------
group('14  •  Дунав')
AIR = (QUAY,.05,ROMANIA,.3)                                     # share of haze at the near and at the far shore
hue = lambda tone, **more: bd._matter(tone,AIR,.1,**more)
gleam = lambda tone, glow: bd._spark(tone,glow,AIR,.1)
HULL, WHITE, DARK, STONE, STEEL, LIT = hue('2f3a44'), hue('faf6ec'), hue('39404a'), hue('d6c8ac'), hue('7c8b94'), gleam('ffc77a',1.7)

# Ships in real metres: place, course, length, width, scale and share of foam. Upstream is on the left.
SHIPS = {'cruise':(76.,470.,pi+.12,112.,12.,.66,1.), 'convoy':(-133.,800.,.07,188.,23.,.76,.8), 'tug':(-22.,1040.,pi-.2,28.,8.,1.5,.9), 'launch':(-196.,560.,.3,22.,6.,1.2,.9)}


def wake(x, d):
    """Foam behind the ships: a boiling trail and the two arms of the bow wave, on arrays of points."""
    top = np.interp(d,FAR,SHOWN)
    Y = np.array([ahead(t) if t > HORIZON+.004 else 9e3 for t in top.ravel()]).reshape(top.shape)
    X = x*np.vectorize(lens.scale)(d,np.interp(d,FAR,LEVEL))*Y/FOCAL
    out = np.zeros(np.shape(x))
    for a,b,turn,L,B,k,share in SHIPS.values():
        p, q = ((X-a)*cos(turn)+(Y-b)*sin(turn))/k, np.abs((Y-b)*cos(turn)-(X-a)*sin(turn))/k
        r, t = np.maximum(-(p+L/2-3.),0.), np.maximum(L/2+3.-p,0.)
        trail = np.exp(-(q/(.5*B+.06*r))**2)*np.exp(-r/(30.+9.*B))*(p < -L/2+5.)
        arm = .7*np.exp(-((q-.5*B-.24*t)/(3.6+.03*t))**2)*np.exp(-t/(14.+7.*B))*(p < L/2+5.)
        out = np.maximum(out,share*np.maximum(trail,arm))
    return out


def danube():
    """The river as one sheet. The shader knows its foam, its shallows and the two paths of light below the sun."""
    us = np.concatenate((np.arange(-35.,-12.,.8),np.arange(-12.,12.,.3),np.arange(12.,35.1,.8)))
    ds = np.concatenate((np.arange(QUAY-1.5,62.,.32),np.linspace(62.,ROMANIA+.5,42)))
    U, D = np.meshgrid(us,ds,indexing='ij')
    Z = np.interp(D,FAR,LEVEL)
    X = U/np.vectorize(lens.scale)(D,Z)
    n = len(ds)
    i, j = np.meshgrid(np.arange(len(us)-1),np.arange(n-1),indexing='ij')
    fs = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),-1).reshape(-1,4)
    x, d, z, u = X.ravel(), D.ravel(), Z.ravel(), U.ravel()
    ob = mesh('Дунав',[xyz(*p) for p in zip(x.tolist(),d.tolist(),z.tolist())],fs.tolist(),'Fjord',True)
    t = (np.interp(d,FAR,SHOWN)-SHORE)/(.525-SHORE)             # 0 at the far shore, 1 at the quay
    path = lambda at: np.exp(-((u-at)/(.62+1.5*np.clip(t,0.,1.)))**2)
    for name,v in (('Foam',wake(x,d)),('Far',np.clip(1.-t,0.,1.)),('Sunset',path(hillside.sunset)),('Sunrise',path(hillside.sunrise))):
        ob.data.attributes.new(name=name,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(v,np.float32))
    g = bd._Graph(material('Fjord'))
    mark = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    g.bs.inputs['Roughness'].default_value = .1
    tone = g.node('RGB')
    for f,m in moments:
        key(tone.outputs[0],'default_value',bd._low_sky(m),f)
    glint = part(g,g.noise(1.,3.,(.5,3.4,.6)),.44,.66)
    calm = g.math('MULTIPLY',g.math('MULTIPLY_ADD',mark('Far'),.75,.25),part(g,g.noise(1.,2.,(.12,.8,.2)),.3,.7))
    path = g.math('ADD',g.math('MULTIPLY',mark('Sunset'),g.daily(dict(day=0.,evening=1.5,dusk=.32,night=0.,dawn=0.))),
                  g.math('MULTIPLY',mark('Sunrise'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=1.1))))
    g.set(g.bs.inputs['Emission Color'],g.blend(g.math('MULTIPLY',path,.8,clamp=True),tone.outputs[0],color('ffd08c')))
    g.set(g.bs.inputs['Emission Strength'],g.math('ADD',g.math('MULTIPLY',path,glint),g.math('MULTIPLY',calm,g.daily(dict(day=.2,evening=.42,dusk=.3,night=.16,dawn=.4)))))
    foam = g.node('BsdfDiffuse',color('f1f6f4'))
    share = g.math('MULTIPLY',mark('Foam'),part(g,g.noise(3.2,3.,(1.,1.6,1.)),.3,.62))
    g.nt.links.new(g.node('MixShader',share,g.bs.outputs[0],foam.outputs[0]).outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])
    bd._fade(material('Fjord'),(QUAY,.02,ROMANIA,.3),.12)


danube()


def ship_hull(q, L, B, high, m, sheer=.0, bow_=.16, stern=.05):
    """A hull with a pointed bow towards +u and a rounded stern. Its deck lies at the height given."""
    us = [(-.5,.72),(-.5+stern,1.),(.5-bow_,1.),(.5-.45*bow_,.72),(.5-.12*bow_,.3),(.5,.02)]
    def ring(z, s):
        side = [(L*u*s,B/2*w,z+(sheer*max(0.,u*2.)**2 if z > 0. else 0.)) for u,w in us]
        return [(u,-v,h) for u,v,h in side]+side[::-1]
    rings(q,[ring(-.6,.97),ring(high,1.)],m)


def cruise():
    """A long white river cruise ship with three decks of windows and a sun deck."""
    a, b, turn, L, B, k, _ = SHIPS['cruise']
    q = Real(a,b,turn,k)
    ship_hull(q,L,B,3.,WHITE,.7,.1)
    ship_hull(q,L*1.001,B*1.02,.7,hue('27538a'),.0,.1)
    for z,x0,x1 in ((3.,-54.,44.),(6.,-53.,42.),(9.,-52.,38.)):
        q.block((x0+x1)/2,0,z+1.4,x1-x0,B-1.4,2.8,WHITE)
        q.block((x0+x1)/2-1.,0,z+2.86,x1-x0+4.,B+.2,.3,hue('e9e2d2'))
        n = round((x1-x0-4.)/3.6)
        for i in range(n):                                      # both long sides, so that it stays right from any angle
            for s in (-1,1):
                q.block(x0+2.+(x1-x0-4.)*(i+.5)/n,s*(B/2-.68),z+1.5,2.6,.16,1.7,LIT if (i*7+int(z))%5 < 3 else hue('5b7183'))
    for i in range(24):
        q.block(-51.+92.*i/23,-B/2+.1,12.8,.2,.2,1.3,WHITE)
        q.block(-51.+92.*i/23,B/2-.1,12.8,.2,.2,1.3,WHITE)
    for s in (-1,1):
        q.block(-5.,s*(B/2-.1),13.4,92.,.22,.2,WHITE)
    q.block(-24.,0,15.,34.,B-1.6,.35,hue('efe7d6'))             # the awning over the sun deck
    for i in range(6):
        for s in (-1,1):
            q.block(-39.+6.*i,s*4.6,13.6,.3,.3,2.6,WHITE)
    q.block(31.,0,13.6,7.,7.4,2.8,WHITE)
    q.block(31.4,0,13.9,7.2,7.6,1.1,hue('45596a'))
    q.block(31.,0,15.2,8.4,8.6,.4,WHITE)
    beam(q,(28.,0,15.),(28.,0,21.),.4,.4,WHITE)
    beam(q,(54.,0,3.5),(54.,0,10.),.3,.3,WHITE)
    for i in range(12):
        q.block(4.+1.9*(i%6),(-3.,3.)[i//6],12.5,1.2,2.,.6,(hue('cf4638'),hue('3f73a8'),hue('f0bd3e'))[i%3])
    finish(q,'Речен кораб')


def convoy():
    """A pusher with four barges full of gravel, coal and grain."""
    a, b, turn, L, B, k, _ = SHIPS['convoy']
    q = Real(a,b,turn,k)
    for i,(u,v,load) in enumerate(((56.,-5.8,'a9713f'),(56.,5.8,'8c6a4a'),(-20.,-5.8,'3a3a3c'),(-20.,5.8,'c9a45c'))):
        p = Frame(q,u,v)
        ship_hull(p,74.,11.2,3.4,hue(('7a3b30','35506a','35506a','7a3b30')[i]),.6,.08,.03)
        for s in (-1,1):
            p.block(-2.,s*4.7,4.,62.,.6,1.4,hue('c9c2b4'))
        for s in (-32.5,28.5):
            p.block(s,0,4.,.8,10.,1.4,hue('c9c2b4'))
        for j in range(5):
            c = -26.+12.*j
            rings(p,[[(c+w*x*6.,w*y*4.4,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((3.6,1.),(5.4+.6*(j%2),.45),(5.7+.6*(j%2),.1))],hue(load))
    p = Frame(q,-76.,0)
    ship_hull(p,32.,12.,3.,hue('a23a2c'),.3,.05,.1)
    p.block(-2.,0,4.6,22.,9.,3.2,WHITE)
    p.block(1.,0,7.6,14.,7.6,2.8,WHITE)
    p.block(3.,0,10.6,7.6,6.8,2.8,WHITE)
    p.block(3.1,0,10.9,7.8,7.,1.2,LIT)
    p.block(3.,0,12.2,9.,8.,.5,hue('d8d0c0'))
    for i in range(5):
        for s in (-1,1):
            p.block(-9.+3.6*i,s*4.55,4.9,1.8,.2,1.2,LIT)
    for s in (-1,1):
        p.block(-8.,s*2.6,9.,2.,2.,4.6,hue('2f3a44'))
        p.block(-8.,s*2.6,10.4,2.1,2.1,1.,hue('e0a93a'))
    beam(p,(3.,0,12.),(3.,0,19.),.5,.5,WHITE)
    finish(q,'Тласкач с баржи')


def tug(name):
    a, b, turn, L, B, k, _ = SHIPS[name]
    q = Real(a,b,turn,k)
    ship_hull(q,L,B,2.2,hue('b0402f' if name == 'tug' else '3d6a8c'),1.1,.3,.1)
    q.block(-1.,0,3.6,L*.42,B*.66,2.8,WHITE)
    q.block(1.4,0,6.,L*.22,B*.56,2.2,WHITE)
    q.block(1.5,0,6.2,L*.225,B*.58,1.,LIT)
    q.block(1.4,0,7.2,L*.26,B*.64,.3,hue('d8d0c0'))
    q.block(-5.,0,6.,1.8,1.8,4.,hue('2f3a44'))
    beam(q,(-1.6,0,7.),(-1.6,0,12.6),.35,.35,WHITE)
    finish(q,'Влекач • '+name)


cruise()
convoy()
tug('tug')
tug('launch')


# --- The bridge -----------------------------------------------------------------------------------------------------------

group('15  •  Дунав мост')
SPAN, PANELS = 17, 6


def bridge():
    """A steel truss with the road on top and the railway inside it, on many piers, with a lift span in the middle and pairs of stone towers at both ends."""
    (x0,y0), (x1,y1) = (150.,300.), (229.,1590.)
    turn, L, high = atan2(y1-y0,x1-x0), hypot(x1-x0,y1-y0), .92
    low, top, wide = 22.*high, 32.*high, 11.                    # height of the rails, of the road, and the width
    step = L/SPAN
    batches = [Real(x0,y0,turn) for _ in range(5)]
    steel, pale, stone, road = hue('74868f'), hue('9aa8ae'), hue('d9cbae'), hue('5d5c60')
    for i in range(SPAN):
        q = batches[min(4,5*i//SPAN)]
        a, b = i*step, (i+1)*step
        lift = i == SPAN//2
        z0, z1 = low, top
        thick = .9+.8*i/SPAN
        for s in (-1,1):
            v = s*wide/2
            q.block((a+b)/2,v,z0-.6,step,thick,1.9,steel)
            q.block((a+b)/2,v,z1-.9,step,thick,1.9,steel)
            for j in range(PANELS):
                p, r = a+step*j/PANELS, a+step*(j+1)/PANELS
                q.block(p+.3,v,(z0+z1)/2,thick,thick*.8,z1-z0,steel)
                m = (p+r)/2
                beam(q,(p,v,z0 if j%2 else z1-.8),(r,v,z1-.8 if j%2 else z0),thick*.72,thick*.72,pale)
            q.block((a+b)/2,s*(wide/2+1.3),z1+1.7,step,.35,.35,pale)
        q.block((a+b)/2,0,z0-.5,step,wide-1.4,.8,hue('6b5b4c'))
        q.block((a+b)/2,0,z1+.35,step,wide+3.,.7,road)
        for k in (.25,.75):
            for s in (-1,1):
                q.block(a+step*k,s*(wide/2+1.1),z1+4.2,.4,.4,8.,pale)
                q.block(a+step*k,s*(wide/2+.4),z1+8.2,1.6,1.4,.7,gleam('ffd28c',4.))
        if i:                                                   # a pier of two columns on a footing with pointed ends
            q.block(a,0,1.6,9.,wide+8.,4.2,stone)
            for s in (-1,1):
                q.vertical(a,s*(wide/2-.4),3.,z0-3.6,3.1,stone,2.6,n=8)
            q.block(a,0,z0-2.8,6.4,wide+5.,2.4,stone)
        if lift:                                                # four pylons carry the middle span up for tall ships
            for u in (a,b):
                for s in (-1,1):
                    q.block(u,s*(wide/2+2.2),(z0+z1+24.)/2-2.,3.6,2.8,z1-z0+26.,steel)
                q.block(u,0,z1+22.,3.6,wide+7.4,2.6,steel)
                q.block(u,0,z1+24.4,5.,9.,2.6,pale)
            for s in (-1,1):
                q.block((a+b)/2,s*(wide/2+2.2),z1+22.6,step,.8,.9,pale)
    for u,k in ((-2.,0),(L+2.,4)):                              # the stone towers at both ends
        q = batches[k]
        for e in (-7.,7.):
            for s in (-1,1):
                v, light, dark = s*(wide/2+4.6), hue('efe6d0'), hue('70706f')
                q.block(u+e,v,(top+2.)/2-6.,6.,6.,top+14.,stone)
                for z in (low+1.,top+2.6):
                    q.block(u+e,v,z,7.2,7.2,1.2,light)
                for a in (-1,1):                                # an open belfry of four pillars
                    for c in (-1,1):
                        q.block(u+e+a*2.1,v+c*2.1,top+7.2,1.3,1.3,8.,light)
                q.block(u+e,v,top+7.,2.6,2.6,7.6,dark)
                q.block(u+e,v,top+11.7,6.4,6.4,1.3,light)
                q.block(u+e,v,top+13.4,4.,4.,2.2,stone)
                turned(q,u+e,v,[(top+14.5,1.5),(top+16.,1.),(top+19.,.2)],hue('b9975a'),6)
        q.block(u,0,low-1.4,18.4,wide+14.,1.8,stone)
    # The train on the lower deck, thirteen coaches behind an engine, and the lorries above it.
    for i in range(14):
        u = 158.+26.4*i
        q = Frame(batches[min(4,int(5*u/L))],u,0,low+.2)
        body = hue('d8402f') if i == 0 else hue('f6ecd4')
        q.block(0,0,2.5,25.,3.4,4.,body)
        q.block(0,0,4.7,24.4,2.8,.5,hue('8d949a'))
        for s in (-1,1):
            q.block(0,s*1.72,3.1,21.,.16,1.2,LIT)
            q.block(0,s*1.73,1.5,25.02,.14,1.1,hue('c8402f'))
    for i,(u,s,tone) in enumerate(((.06,-1,'c8453a'),(.14,1,'f2ede0'),(.23,-1,'3f73a8'),(.31,-1,'f0bd3e'),(.37,1,'5b8f5b'),(.46,-1,'f2ede0'),(.58,1,'c8453a'),(.66,-1,'e9e0cc'),(.8,1,'3f73a8'))):
        q = Frame(batches[min(4,int(5*u))],u*L,s*2.6,top+.7)
        q.block(0,0,2.1,11.,2.6,3.,hue(tone))
        q.block(7.*-s,0,1.5,2.4,2.4,2.6,hue('e4e0d6'))
    for i,q in enumerate(batches):
        finish(q,f'Дунав мост • {i+1}')


bridge()


# --- Willow islands -------------------------------------------------------------------------------------------------------

willows = []                                                    # (x, d, z, radius) of the crowns


def island(X, Y, L, B, turn, count, seed):
    """A low sandy island with willows and poplars."""
    r = Random(seed)
    q = Real(X,Y,turn)
    shape = [(cos(t)*(1.+.12*sin(3*t+seed)),sin(t)*(1.+.2*cos(2*t+seed))) for t in (tau*i/28 for i in range(28))]
    rings(q,[[(L/2*k*a,B/2*l*b,z) for a,b in shape] for k,l,z in ((1.,1.,-.6),(.97,.93,.5),(.88,.8,1.7))],hue('dbc792'))
    q.face([(L/2*a*.885,B/2*b*.81,1.72) for a,b in shape],hue('7f9a4e'))
    for _ in range(count):
        t, s = r.uniform(0,tau), sqrt(r.random())*.86
        u, v = L/2*s*cos(t), B/2*s*sin(t)
        h = r.uniform(7.,13.)
        willows.append((*q.spot(u,v,1.2),h*FOCAL/hypot(X,Y)))
    finish(q,f'Остров {seed}')


island(-395.,820.,330.,74.,.1,130,1)
island(-560.,1230.,300.,70.,.05,90,2)
island(500.,1120.,260.,70.,-.1,80,3)

# ----------------------------------------------------------------------------------------------------------------------
group('16  •  Гюргево и Влашката низина')
AWAY = .3                                                       # share of haze on the far bank
pale = lambda tone, more=0., **k: bd._matter(tone,round(AWAY+more,2),.12,**k)


def paint(q, name):
    """Hand something on the far bank to the painted sky."""
    ob = finish(q,'Valley • '+name)
    if ob:
        ob.visible_shadow = False


def giurgiu():
    """The Romanian town across the river: a grain silo, a white clock tower, the cranes of a shipyard, a church and rows of houses."""
    r = Random(1659)
    q = Real(0.,1602.,0.)
    wall = [pale(t) for t in ('efe4cf','e8c9a4','dcd6c6','e3b59a','f3ecdc')]
    roof = [pale(t) for t in ('b9654a','a4573f','c67d5c')]
    X = lambda u, Y=1602.: u*Y/FOCAL
    # houses in three rows behind the embankment
    for Y,n,h in ((60.,64,9.),(150.,60,10.),(270.,56,12.)):
        for i in range(n):
            u = X(1.6+13.4*(i+r.uniform(.1,.9))/n,1602.+Y)
            w, l, t = r.uniform(11.,20.), 13., h*r.uniform(.8,1.35)
            p = Frame(q,u,Y,0.,r.uniform(-.2,.2))
            m = r.choice(wall)
            p.block(0,0,t/2,w,l,t,m)
            if r.random() < .8:
                hipped(p,w+2.,l+2.,t,6.,r.choice(roof),.0)
    for u,Y,w,h in ((3.2,330.,60.,27.),(4.5,380.,46.,33.),(6.1,340.,70.,24.),(8.6,360.,58.,30.),(10.9,330.,64.,24.),(12.8,370.,40.,34.)):      # blocks of flats
        p = Frame(q,X(u,1602.+Y),Y,0.,-.08)
        p.block(0,0,h/2,w,14.,h,pale('e2dccf'))
        n = round(h/3.4)
        for i in range(1,n):
            p.block(0,-7.2,i*h/n,w-4.,.6,1.3,pale('9fa9ad'))
    # the silo: two rows of tubes under a gallery, with a tall lift house
    p = Frame(q,X(2.5),34.,0.,.0,1.12)
    for i in range(6):
        for v in (0.,11.):
            lathe(p,(i-2.5)*10.4,v,[(0,5.4),(40.,5.4)],pale('ece4d4'),10)
    p.block(0,5.,43.,64.,12.,6.,pale('d9d0be'))
    p.block(36.,5.,30.,14.,15.,60.,pale('e4dccb'))
    for i in range(6):
        p.block(36.,-2.7,8.+8.*i,3.,.6,4.,pale('7f8c94'))
    # the clock tower, white and round, with a balcony and a cap
    p = Frame(q,X(4.05),52.,0.,.0,1.45)
    lathe(p,0,0,[(0,5.),(7.,5.),(7.4,3.7),(21.,3.1),(21.6,4.3),(22.8,4.3),(23.,2.9),(27.,2.8),(27.4,3.6),(31.,.5),(36.,.15)],pale('f8f2e4'),12)
    lathe(p,0,0,[(27.3,3.7),(31.,.6)],pale('8f5a4a'),12)
    p.face([(-1.4,-3.4,16.),(1.4,-3.4,16.),(1.4,-3.3,18.8),(-1.4,-3.3,18.8)],pale('4c5560'))
    # a church with two domes
    p = Frame(q,X(7.),90.,0.,.4,1.3)
    p.block(0,0,6.,13.,24.,12.,pale('f3ead8'))
    gabled(p,13.,24.,12.,5.,pale('8c99a0'),.6,.6,pale('f3ead8'))
    for v in (-9.,5.):
        lathe(p,0,v,[(12.,3.4),(22.,3.4),(22.3,3.9),(25.,3.6),(28.,1.8),(29.4,.6),(33.,.15)],pale('9fb4ac'),10)
    # the shipyard: portal cranes, a hall and a hull on the slip
    for u,h,t in ((5.2,46.,.5),(5.75,52.,2.5),(9.4,44.,.9),(10.3,50.,2.2)):
        p = Frame(q,X(u),26.,0.,0.,1.1)
        tone = pale('d99a3e' if h > 48. else '4f86a5')
        for a in (-5.,5.):
            for v in (-5.,5.):
                beam(p,(a,v,0.),(.5*a,.5*v,20.),1.5,1.5,tone)
        p.block(0,0,20.4,8.,8.,2.,tone)
        g = Frame(p,0,0,0.,t)
        g.block(-3.,0,24.5,13.,6.,6.,tone)
        beam(g,(2.,0,24.),(26.,0,h),1.8,1.8,tone)
        beam(g,(-3.,0,27.),(1.,0,40.),1.2,1.2,tone)
        beam(g,(1.,0,40.),(26.,0,h),.7,.7,tone)
        beam(g,(1.,0,40.),(-9.,0,27.),.7,.7,tone)
        beam(g,(26.,0,h),(26.,0,h-22.),.5,.5,pale('555c62'))
    p = Frame(q,X(11.2),40.,0.)
    p.block(0,0,9.,90.,30.,18.,pale('b9c3c4'))
    gabled(p,90.,30.,18.,7.,pale('8e9ca3'),.6,.6,pale('b9c3c4'))
    ship_hull(Frame(q,X(8.35),16.,1.,.0,1.),86.,14.,11.,pale('b4503c'),3.,.14)
    Frame(q,X(8.35)-26.,16.,1.).block(0,0,16.,16.,11.,10.,pale('f1ece0'))
    for i in range(30):                                         # lights along the embankment
        q.block(X(1.7+13.*i/29),4.,7.,2.2,.4,2.2,bd._spark('ffc47c',4.,AWAY,.1))
    paint(q,'Гюргево')


giurgiu()

land = bd.plain('Влашка низина',7,near=ROMANIA,far=156.,level=_plain(ROMANIA),top=HORIZON,turn=.1,cell=(4.6,5.6),shrink=.3,haze=(.34,.72),fill=False)
land.storey, land.pitch = .115,.12
for u,d in ((2.6,88.),(4.6,89.),(6.6,89.),(9.,89.),(11.4,89.),(13.6,89.)):                     # the town keeps its ground free of farms
    land.reserve(u/lens.scale(d,_plain(d)),d,3.6,6.4)
land.fill(kinds=land.farmland,leafy=.62,paving='93905a',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),cypress=.3,crops=('8fa556','d8bd68','b9b25c','6f9150','e0cf8c','a8854f','7fa05a'))
land.stats()

# Leaves of the willows on the islands and along the far shore, in the haze of the river.
FAR_LEAVES = Batch([bd._fade(foliage('Върби '+h,h),AIR,.1) for h in ('5d7f45','779a55','93b06a','a9c07e')])
for x,d,z,r in willows:
    tufts([(x,d,z+.45*r),(x+.3*r,d+.2*r,z+.95*r)],[.62*r,.5*r],[.55*r,.62*r],9,(0,1,2,3),hang=.12,wide=.42,inner=.1,batch=FAR_LEAVES)
shore = Random(41)
for _ in range(330):
    u = shore.uniform(-34.,34.)
    if 1.4 < u < 15.2 and shore.random() < .72:
        continue
    Y = shore.uniform(1562.,1600.)
    x, d, z = real(u*Y/FOCAL,Y,2.)
    r = shore.uniform(5.,11.)*FOCAL/Y
    tufts([(x,d,z+.5*r)],[.8*r],[.85*r],8,(0,1,2,3),wide=.45,inner=.05,batch=FAR_LEAVES)
if FAR_LEAVES.fs:
    FAR_LEAVES.flush('Crown clusters • Върби')['breeze'] = .24

# ----------------------------------------------------------------------------------------------------------------------
group('17  •  Рози и живи плетове')
PETALS = ('c4202c','a3142a','dd3a36','ea6157', 'f6cb3c','efaf28','fae285','f4a53a', '3c672e','54823a','6c9a48', 'ef92a4','f7c1c4', 'fcf5e8','f3e6d2', '8d76c4','ab97da')
RED, YELLOW, LEAF, PINK, BRIDE, VIOLET = (0,0,1,2,2,3), (4,4,5,6,7), (8,9,10), (11,11,12), (13,13,14), (15,15,16)
FLOWERS = Batch([foliage('Цвят '+h,h) for h in PETALS])
hedge_leaf = foliage('Чемшир','4a7530',('6b9a43',(10.,10.,10.),.02))


def roses(c, r, h, tones, n):
    """Bushes with their feet at c (m, 3), each r wide and h high: leaves below, n open blossoms on top."""
    c, m = np.asarray(c,float), len(c)
    if not m:
        return
    r, h = (np.broadcast_to(np.asarray(q,float),(m,))[:,None] for q in (r,h))
    k = np.arange(5)
    a = tau*k/5+grain.uniform(0,tau,(m,1))
    out, side = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
    p, R, H = c[:,None], r[...,None], h[...,None]
    up = np.array((0.,0.,1.))
    quads(FLOWERS,np.stack((p+out*.12*R,p+out*.75*R-side*.42*R+up*.5*H,p+out*1.12*R+up*.42*H,p+out*.75*R+side*.42*R+up*.56*H),-2).reshape(-1,4,3),grain.choice(LEAF,(m,5)))
    t = (np.arange(n)+.5)/n
    a = 2.39996*np.arange(n)+grain.uniform(0,tau,(m,1))
    out = np.stack((np.cos(a)*np.sqrt(t),np.sin(a)*np.sqrt(t),0*a),-1)
    q = p+out*.98*R+up*(H*(1.02-.42*t[None,:,None]+grain.uniform(-.09,.09,(m,n,1))))
    normal = unit(out*.8+up+grain.uniform(-.25,.25,(m,n,3)))
    e = unit(np.cross(normal,(0.,1.,.02)))
    f, g = np.cross(normal,e), R*grain.uniform(.21,.31,(m,n,1))
    tone = grain.choice(tones,(m,n))
    quads(FLOWERS,np.stack((q-e*g,q-f*g,q+e*g,q+f*g),-2).reshape(-1,4,3),tone)
    e, f, q, g = (e+f)*.71, (f-e)*.71, q+normal*g*.24, g*.62                 # the inner petals, turned by an eighth
    quads(FLOWERS,np.stack((q-e*g,q-f*g,q+e*g,q+f*g),-2).reshape(-1,4,3),np.where(grain.random((m,n)) < .6,tone,grain.choice(tones,(m,n))))


def plant(bed):
    """Fill a bed with bushes in rows that follow its curve."""
    inside, tone, _, (a, b, r0, r1) = bed
    r, spots = r1-.12, []
    while r > max(r0,.1):
        step = .6*float(size(max(-46.,b-r))) if a == MX else .6*size(b)
        n = max(4,int(tau*r/step))
        t = tau*(np.arange(n)+.5*(len(spots)%2))/n+grain.uniform(-.12,.12,n)*step/r
        s = r+grain.uniform(-.07,.07,n)
        x, d = a+s*np.sin(t), b-s*np.cos(t)
        k = grown(d)
        ok = (inside(x,d) > .3*k)&(d > -52.)&(np.abs(x) < 24.)
        spots.append(np.stack((x[ok],d[ok],k[ok]),1))
        r -= step*.86
    p = np.concatenate(spots)
    tones = {'red':RED,'yellow':YELLOW,'pink':PINK,'violet':VIOLET}[tone]
    for low,high,n in ((-60.,-29.,11),(-29.,-14.,8),(-14.,9.,6)):
        q = p[(p[:,1] >= low)&(p[:,1] < high)]
        roses(np.column_stack((q[:,0],q[:,1],np.full(len(q),.02))),.4*q[:,2]*grain.uniform(.85,1.12,len(q)),.66*q[:,2]*grain.uniform(.85,1.15,len(q)),tones,n)


for bed in BEDS:
    plant(bed)


# --- Clipped hedges along the lawns -----------------------------------------------------------------------------------


def contours(field, xs, ds):
    """Lines along which a field crosses zero, with the positive side on their right."""
    F = field(*np.meshgrid(xs,ds,indexing='ij'))
    F = np.where(F == 0.,1e-9,F)
    links, spot = {}, {}
    def cross(i, j, k, l):
        a = (i,j,k,l) if (i,j) < (k,l) else (k,l,i,j)
        if a not in spot:
            t = F[a[0],a[1]]/(F[a[0],a[1]]-F[a[2],a[3]])
            spot[a] = xs[a[0]]+t*(xs[a[2]]-xs[a[0]]), ds[a[1]]+t*(ds[a[3]]-ds[a[1]])
        return a
    S = F > 0.
    mixed = np.argwhere((S[:-1,:-1] != S[1:,:-1])|(S[1:,:-1] != S[1:,1:])|(S[1:,1:] != S[:-1,1:]))
    for i,j in mixed.tolist():
        ring = ((i,j),(i+1,j),(i+1,j+1),(i,j+1))
        into, out = [], []
        for p,q in zip(ring,ring[1:]+ring[:1]):
            if S[p] != S[q]:
                (into if S[q] else out).append(cross(*p,*q))
        for a,b in zip(into,out):
            links[a] = b
    lines = []
    while links:
        a = first = next(iter(set(links)-set(links.values())),None) or next(iter(links))
        line = [spot[a]]
        while a in links:
            a = links.pop(a)
            line.append(spot[a])
            if a == first:
                break
        lines.append(np.array(line))
    return lines


def resample(line, step):
    """Points at even distances along a line whose spacing follows size()."""
    s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(line,axis=0).T))))
    if s[-1] < 1.2:
        return None
    n = max(4,int(s[-1]/step))
    t = np.linspace(0.,s[-1],n+1)
    return np.stack((np.interp(t,s,line[:,0]),np.interp(t,s,line[:,1])),1)


def hedges():
    """Low box hedges, one round every lawn, with clipped balls at some of the corners."""
    vs, fs, tips = [], [], []
    off = lambda x, d: paved(x,d)+.82*grown(d)
    for line in contours(off,np.arange(-25.,25.1,.25),np.arange(-50.,0.1,.25)):
        p = resample(line,.34)
        if p is None:
            continue
        closed = hypot(*(p[0]-p[-1])) < .4
        if closed:
            p = p[:-1]
        for _ in range(2):
            q = (np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
            p = q if closed else np.concatenate((p[:1],q[1:-1],p[-1:]))
        t = unit((np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0))
        side = np.stack((-t[:,1],t[:,0]),1)
        k = grown(p[:,1])
        n, first = len(p), len(vs)
        profile = ((-.27,-.05),(-.27,.38),(-.2,.5),(.2,.5),(.27,.38),(.27,-.05))
        for a,b in profile:
            vs += [tuple(v) for v in np.column_stack((p+side*(a*k)[:,None],b*k)).tolist()]
        for j in range(5):
            for i in range(n if closed else n-1):
                i1 = (i+1)%n
                fs.append((first+j*n+i,first+j*n+n+i,first+j*n+n+i1,first+j*n+i1))
        if not closed:
            fs += [tuple(first+j*n for j in range(6)),tuple(first+j*n+n-1 for j in reversed(range(6)))]
        near = p[:,1] < -12.                                    # loose leaves break the straight edges
        for _ in range(9):
            a, u = grain.uniform(-.27,.27,n), grain.uniform(-.5,.5,n)
            z = np.where(np.abs(a) > .2,grain.uniform(.12,.44,n),.5)
            c = np.column_stack((p+t*(u*.34)[:,None]+side*(np.sign(a)*np.where(np.abs(a) > .2,.275,np.abs(a))*k)[:,None],z*k))[near]
            g = (.062*k*grain.uniform(.7,1.3,n))[near][:,None]
            e = unit(grain.normal(size=c.shape)+(0.,0.,.2))*g
            f = unit(np.cross(e,grain.normal(size=c.shape)))*g*.7
            quads(LEAVES,np.stack((c-e,c-f,c+e,c+f),1),grain.choice(BOX,len(c)))
        turn = np.abs(np.cross(t,np.roll(t,-2,0))) if closed else np.zeros(n)
        tips += [(*p[i],float(k[i])) for i in range(n) if turn[i] > .32]
    mesh('Clipped hedges',[xyz(*v) for v in vs],fs,'Чемшир',True)['breeze'] = .04
    kept = []
    for x,d,k in tips:                                          # a ball where a hedge turns sharply
        if all(hypot(x-a,d-b) > 2.6*k for a,b,_ in kept) and abs(x) < 22.:
            kept.append((x,d,k))
            ball(x,d,.52*k,.1*k,n=70 if d < -20. else 40)


hedges()


def standard(x, d, tones, h=1.75):
    """A rose tree: a ball of blossoms on a thin stem."""
    k = size(d)
    WOOD.vertical(x,d,-.03,h*k,.03*k,'Кора',.022*k,5)
    p = np.array([(x,d,(h-.1)*k)])
    tufts(p,[.44*k],[.42*k],26,BOX,wide=.36,inner=.2)
    a = 2.39996*np.arange(20)
    up = 1.-1.7*(np.arange(20)+.5)/20
    out = np.stack((np.cos(a)*np.sqrt(1-up*up),np.sin(a)*np.sqrt(1-up*up),up),1)
    e = unit(np.cross(out,(0.,1.,.02)))
    f, q, g = np.cross(out,e), p+out*.43*k, .12*k
    quads(FLOWERS,np.stack((q-e*g,q-f*g,q+e*g,q+f*g),1),grain.choice(tones,20))
    q = q+out*.03*k
    quads(FLOWERS,np.stack((q-(e+f)*g*.45,q-(f-e)*g*.45,q+(e+f)*g*.45,q+(f-e)*g*.45),1),grain.choice(tones,20))


for i,d in enumerate((-9.,-12.2,-17.6,-20.6,-27.8,-31.4,-39.4,-43.)):     # rose trees on both sides of the middle walk
    for s in (-1,1):
        standard(MX+s*(.5*WIDE[2]+.9)*size(d)*1.02,d,(RED,YELLOW)[i%2])

# ----------------------------------------------------------------------------------------------------------------------
group('18  •  Басейни')
for name,tone in (('червен','d8342f'), ('жълт','f7c632'), ('син','3b7fc4'), ('розов','ee86ad'), ('зелен','4fae63'), ('оранжев','f08a34'), ('лилав','9a6cc0')):
    surface('Балон '+name,tone,.28)
BALLOONS = ('червен','жълт','син','розов','зелен','оранжев','лилав')
foliage('Струя','eef8fa')


def still_water():
    """Water in the basins. It lies almost still and glows a little when the lamps in it burn."""
    g = bd._Graph(surface('Вода','4d8f98',.07))
    tone = g.node('RGB')
    for f,m in moments:
        key(tone.outputs[0],'default_value',mix_tone(bd._low_sky(m),color('8fe0dc'),.55 if m in ('night','dusk') else .2),f)
    g.set(g.bs.inputs['Emission Color'],tone.outputs[0])
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',part(g,g.noise(2.4,3.),.3,.7),g.daily(dict(day=.2,evening=.3,dusk=.42,night=.5,dawn=.3))))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .35,.03
    g.nt.links.new(g.noise(5.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def mix_tone(a, b, t):
    return tuple(p+(q-p)*t for p,q in zip(a,b))


def jet(q, a, b, h, r=.03):
    """Water that rises from a, bends over and falls to b."""
    n = 7
    limb(q,[tuple(a[j]+(b[j]-a[j])*i/n for j in (0,1))+(a[2]+(b[2]-a[2])*i/n+4*h*(i/n)*(1-i/n),) for i in range(n+1)],[r*(.55+.7*i/n) for i in range(n+1)],'Струя',4,False)


def disc(q, z, r, m, n=36):
    q.face([(r*cos(tau*i/n),r*sin(tau*i/n),z) for i in range(n)],m)


def basins():
    b = city_parts()
    q = Frame(b,*BASIN)
    light = 'Камък светъл'
    lathe(q,0,0,[(-.06,2.42),(.06,2.42),(.08,2.24),(.3,2.2),(.32,2.32),(.4,2.32),(.41,2.02),(.1,1.98)],light,40)
    disc(q,.28,2.0,'Вода',40)
    turned(q,0,0,[(.1,.5),(.42,.4),(.5,.26),(.86,.17),(.96,.24),(1.04,.72),(1.12,.86),(1.17,.86),(1.17,.78)],light,20,caps=False)
    disc(q,1.13,.79,'Вода',20)
    turned(q,0,0,[(1.1,.16),(1.3,.1),(1.44,.2),(1.5,.34),(1.55,.34)],light,14)
    for i in range(14):
        a = tau*i/14
        c, s = cos(a), sin(a)
        jet(q,(1.72*c,1.72*s,.28),(.98*c,.98*s,.3),.62)
        turned(q,1.72*c,1.72*s,[(.26,.05),(.34,.03)],'Бронз',6)
        jet(q,(.8*c,.8*s,1.13),(1.12*c,1.12*s,.3),.1,.022)
    for i in range(6):
        a = tau*i/6+.3
        jet(q,(0,0,1.55),(.42*cos(a),.42*sin(a),1.16),.5,.026)
    turned(q,0,0,[(1.5,.05),(2.0,.05),(2.2,.08),(2.3,.03)],'Струя',6)
    taken.reserve(*BASIN,4.7,4.7,fixed=True)
    lights.append(('Басейн',(BASIN[0]-1.3,BASIN[1]-1.2,.62),22.,.12,'bdeee6',(*BASIN,1.3)))
    for i,(x,d) in enumerate(SMALL):
        q = Frame(b,x,d)
        lathe(q,0,0,[(-.06,.84),(.03,.84),(.05,.76),(.2,.74),(.21,.8),(.26,.8),(.27,.66),(.06,.64)],light,24)
        disc(q,.18,.655,'Вода',24)
        turned(q,0,0,[(.06,.12),(.24,.07),(.27,.1)],light,8)
        for j in range(6):
            a = tau*j/6+i
            jet(q,(0,0,.27),(.42*cos(a),.42*sin(a),.18),.44,.017)
        turned(q,0,0,[(.27,.02),(.7,.03),(.84,.01)],'Струя',5)
        taken.reserve(x,d,1.8,1.8,fixed=True)
    finish(b,'Басейни')


still_water()
basins()


# ----------------------------------------------------------------------------------------------------------------------
group('19  •  Хора')
LIFE = [city_parts() for _ in range(3)]                         # people and what they need: in front, in the middle, at the back
crowd = [0]
CLOTHES = ('червен','бордо','жълт','зелен','бял','син','небе','розов','лилав','праскова','мента','бял')
HAIR = ('Дърво тъмно','Сянка','Кора','Дърво светло','Плат сив')


def on(x, d, turn=0., k=1., z=0.):
    """Axes in real metres for something on the square. turn is where it looks: 0 to the right, a quarter turn is away from the viewer."""
    return Frame(LIFE[0 if d < -30. else 1 if d < -12. else 2],x,d,z,turn,k*size(d))


def person(q, top='Плат син', legs='Плат кафяв', skirt=None, hem=.5, wide=.3, hands=None, hair='Дърво тъмно', skin='Лице', hat=None, sit=False, step=.14, sleeve=None, long_=False, brim=.2):
    """Somebody 1.72 m tall who looks along u. hands are the places of the right and of the left hand."""
    hip = .46 if sit else .88
    if sit:
        for s in (-1,1):
            limb(q,((-.04,.1*s,hip+.05),(.42,.11*s,hip+.05),(.47,.11*s,.05),(.6,.11*s,.035)),(.105,.09,.055,.04),skirt or legs,5)
    elif skirt:
        turned(q,0,0,[(hem,wide),(hem+.55*(hip-hem),.62*wide+.05),(hip,.17),(hip+.12,.12)],skirt,9,caps=False)
        if hem > .15:
            for s in (-1,1):
                limb(q,((0,.08*s,hem+.12),(.4*step*s,.08*s,.05),(.4*step*s+.12,.08*s,.035)),(.055,.042,.038),skin,4)
    else:
        for s in (-1,1):
            limb(q,((0,.09*s,hip+.03),(.55*step*s,.1*s,.47),(step*s,.1*s,.06),(step*s+.14,.1*s,.035)),(.105,.078,.056,.045),legs,5)
    turned(q,0,0,[(hip-.08,.14),(hip+.1,.125),(hip+.34,.14),(hip+.5,.125),(hip+.58,.05)],top,8,.3,stretch=1.4,caps=False)
    for s,p in zip((-1,1),hands or ((.2,-.27,hip+.06),(-.12,.28,hip+.04))):
        a = (0.,.19*s,hip+.49)
        limb(q,(a,((a[0]+p[0])/2-.03,(a[1]+p[1])/2+.08*s,(a[2]+p[2])/2-.05),p),(.062,.054,.042),sleeve or top,5)
        q.block(p[0]+.02,p[1],p[2],.085,.07,.085,skin)
    turned(q,.01,0,[(hip+.55,.05),(hip+.64,.075),(hip+.73,.105),(hip+.82,.107),(hip+.89,.07),(hip+.92,.02)],skin,7)
    turned(q,-.03,0,[(hip+(.46 if long_ else .67),.09),(hip+.8,.12),(hip+.89,.094),(hip+.935,.03)],hair,7)
    if hat:
        turned(q,-.01,0,[(hip+.85,brim),(hip+.868,brim),(hip+.88,.125),(hip+.98,.108),(hip+1.,.03)],hat,9)


def somebody(x, d, turn=0., k=1., r=dice, **look):
    """A stroller in clothes of their own. Returns the axes, so that something can be put in the hands."""
    woman = look.pop('woman',r.random() < .54)
    look.setdefault('top','Плат '+r.choice(CLOTHES))
    if woman:
        look.setdefault('long_',r.random() < .6)
        if r.random() < .78:
            look.setdefault('skirt','Плат '+r.choice(CLOTHES) if r.random() < .5 else look['top'])
            look.setdefault('hem',r.choice((.24,.42,.5)))
            look.setdefault('wide',r.uniform(.24,.33))
    look.setdefault('legs','Плат '+r.choice(('син','кафяв','сив','черен','син')))
    look.setdefault('hair',r.choice(HAIR))
    look.setdefault('skin',r.choice(('Лице','Лице','Лице мургаво')))
    if not look.get('hat') and r.random() < .16:
        look['hat'] = r.choice(('Дърво светло','Плат бял','Плат кафяв'))
    crowd[0] += 1
    q = on(x,d,turn,k*r.uniform(1.,1.1))
    person(q,**look)
    return q


def ice(q, p, r=dice):
    """An ice cream in a hand at p."""
    turned(q,p[0]+.03,p[1],[(p[2]+.02,.012),(p[2]+.17,.05)],'Дърво светло',6)
    orb(q,(p[0]+.03,p[1],p[2]+.22),.066,'Плат '+r.choice(('бял','розов','мента','кафяв','праскова')),6)


def balloon(q, p, h=1.5, r=dice, tone=None, lean=(-.12,.05)):
    """A balloon on a string from the hand at p."""
    top = p[0]+lean[0], p[1]+lean[1], p[2]+h
    limb(q,(p,(p[0]+.3*lean[0],p[1]+.3*lean[1],p[2]+.5*h),top),(.011,.011,.011),'Плат бял',4,False)
    orb(q,(top[0],top[1],top[2]+.2),.2,'Балон '+(tone or r.choice(BALLOONS)),9,.24)


def child(x, d, turn, treat='balloon', k=.66, **look):
    hands = ((.22,-.2,1.32),(-.05,.27,.92)) if treat == 'balloon' else ((.3,-.12,1.3),(.1,.26,.92))
    q = somebody(x,d,turn,k,hands=hands,**look)
    if treat == 'balloon':
        balloon(q,hands[0],1.9)
    elif treat == 'ice':
        ice(q,hands[0])


def parasol(q, u=0., v=0., r=1.5, h=2.55, m='Платно бяло', n=10, rim=None):
    q.vertical(u,v,0.,h+.1,.032,'Дърво светло',n=5)
    P = [(u+r*cos(tau*i/n+.2),v+r*sin(tau*i/n+.2),h-.44) for i in range(n)]
    for i in range(n):
        a, c = P[i], P[(i+1)%n]
        q.face([a,c,(u,v,h)],m)
        q.face([c,a,(u,v,h-.03)],m)
        e, o = (a[0],a[1],a[2]-.17), (c[0],c[1],c[2]-.17)
        q.add([e,o,c,a],[(0,1,2,3),(3,2,1,0)],rim or m)
    orb(q,(u,v,h+.13),.05,'Злато',6)


def table(x, d, guests=3, shade=True, r=dice, k=1.1, rim=None, turn=None):
    """A café table with a white cloth, wicker chairs, cups and guests."""
    q = on(x,d,r.uniform(0.,tau) if turn is None else turn,k)
    turned(q,0,0,[(.56,.52),(.73,.5),(.75,.5)],'Плат бял',12)
    q.vertical(0,0,0.,.7,.045,'Желязо',n=5)
    lathe(q,0,0,[(-.02,.28),(.04,.24)],'Желязо',8)
    for i in range(3):
        a = 2.1*i+.6
        turned(q,.28*cos(a),.28*sin(a),[(.75,.05),(.84,.055)],('Плат бял','Плат червен','Плат праскова')[i],6)
    turned(q,.0,.05,[(.75,.05),(.9,.06),(.92,.03),(1.02,.035)],'Плат мента',6)
    for i in range(max(guests,2)):
        a = tau*i/max(guests,2)+r.uniform(-.2,.2)
        g = Frame(q,.95*cos(a),.95*sin(a),0.,a+pi)
        g.block(-.02,0,.43,.44,.44,.05,'Дърво светло')
        g.block(-.23,0,.7,.045,.42,.46,'Дърво светло')
        for u in (-.18,.16):
            for v in (-.18,.18):
                g.block(u,v,.2,.035,.035,.42,'Дърво светло')
        if i < guests:
            woman = r.random() < .5
            person(g,'Плат '+r.choice(CLOTHES),'Плат '+r.choice(('син','кафяв','сив','черен')),'Плат '+r.choice(CLOTHES) if woman else None,hair=r.choice(HAIR),sit=True,hands=((.42,-.17,.86),(.4,.17,.84)),long_=woman,skin=r.choice(('Лице','Лице мургаво','Лице')))
            crowd[0] += 1
    if shade:
        parasol(q,.0,.0,rim=rim)
    taken.reserve(x,d,2.6*q.k,2.6*q.k,fixed=True)


def bench(x, d, turn, sitters=0, r=dice):
    """A park bench of wooden slats on iron legs. turn is where one looks when sitting."""
    q = on(x,d,turn,1.08)
    for i in range(4):
        q.block(-.02+.115*i-.17,0,.45,.095,1.9,.045,'Дърво')
    for i in range(3):
        q.block(-.27-.03*i,0,.62+.15*i,.04,1.9,.11,'Дърво')
    for v in (-.78,0.,.78):
        q.block(-.02,v,.21,.4,.05,.42,'Желязо')
        beam(q,(-.22,v,.42),(-.36,v,1.02),.05,.05,'Желязо')
    for i in range(sitters):
        v = (-.55,.5,.0)[i]
        woman = r.random() < .5
        g = Frame(q,-.06,v,.03)
        p = ((.3,-.14,1.02),(.36,.2,.62)) if r.random() < .45 else ((.4,-.17,.62),(.36,.2,.62))
        person(g,'Плат '+r.choice(CLOTHES),'Плат '+r.choice(('син','кафяв','сив')),'Плат '+r.choice(CLOTHES) if woman else None,hair=r.choice(HAIR),sit=True,long_=woman,hands=p)
        if p[0][2] > .9:
            ice(g,p[0],r)
        crowd[0] += 1
    taken.reserve(x,d,1.3*q.k,2.1*q.k,turn,fixed=True)


def lantern(x, d, power=0., k=1.12, arms=4, z=0.):
    """A cast-iron candelabrum with white globes."""
    q = on(x,d,.5,k,z)
    turned(q,0,0,[(-.03,.24),(.1,.24),(.16,.17),(.5,.12),(.6,.15),(.66,.075),(2.5,.05),(2.6,.09),(2.68,.045),(3.35,.035)],'Желязо',8)
    for i in range(arms):
        a = tau*i/arms
        c, s = cos(a), sin(a)
        limb(q,((0,0,2.62),(.3*c,.3*s,2.5),(.5*c,.5*s,2.66),(.52*c,.52*s,2.84)),(.03,.026,.024,.04),'Желязо',5)
        orb(q,(.52*c,.52*s,2.99),.155,'Глобус',8)
    orb(q,(0,0,3.52),.19,'Глобус',9)
    if power:
        lights.append(('Фенер',q.spot(0.,-.1,3.05),power*q.k**2*190.,.3*q.k,'ffc27a'))
    taken.reserve(x,d,.9*q.k,.9*q.k,fixed=True)


# --- The bandstand ----------------------------------------------------------------------------------------------------


def horn_bell(q, a, b, r, m='Месинг'):
    """A cone that opens from a to b, the bell of a brass instrument."""
    a, b = np.array(a,float), np.array(b,float)
    limb(q,[tuple(a),tuple(a+(b-a)*.6),tuple(a+(b-a)*.88),tuple(b)],(.03,.05,.55*r,r),m,8)


def player(q, tool, turn=0.):
    """A musician in navy with a white cap."""
    hands = {'trumpet':((.42,-.05,1.4),(.36,.08,1.38)), 'trombone':((.62,-.04,1.32),(.24,.1,1.4)), 'tuba':((.3,-.2,1.1),(.28,.22,1.25)), 'horn':((.3,-.2,1.1),(.28,.1,1.3)),
             'clarinet':((.3,-.03,1.15),(.24,.03,1.3)), 'drum':((.3,-.3,1.12),(.3,.3,1.12)), 'baton':((.42,-.3,1.66),(.36,.3,1.42))}[tool]
    f = Frame(q,0,0,0.,turn)
    person(f,'Плат син','Плат бял',hands=hands,hat='Плат бял',step=.05,hair='Дърво тъмно',brim=.15)
    for s in (-1,1):
        f.block(.0,.17*s,1.4,.14,.1,.035,'Злато')
    if tool == 'trumpet':
        limb(f,((.13,0,1.5),(.5,0,1.46)),(.016,.022),'Месинг',5)
        horn_bell(f,(.42,0,1.47),(.78,0,1.43),.115)
        limb(f,((.28,0,1.5),(.3,0,1.38),(.5,0,1.36),(.54,0,1.46)),(.018,.018,.018,.018),'Месинг',4)
    elif tool == 'trombone':
        limb(f,((.13,0,1.5),(.95,.02,1.3)),(.016,.016),'Месинг',4)
        limb(f,((.95,.02,1.3),(.9,.09,1.22),(.2,.1,1.42)),(.016,.016,.016),'Месинг',4)
        horn_bell(f,(.2,.1,1.42),(.72,.1,1.46),.135)
    elif tool == 'tuba':
        limb(f,((.13,0,1.5),(.26,.1,1.3),(.34,.02,.95),(.34,-.2,1.),(.3,-.22,1.35)),(.02,.05,.1,.11,.12),'Месинг',7)
        horn_bell(f,(.3,-.2,1.2),(.42,-.24,1.95),.3)
    elif tool == 'horn':
        for i in range(8):
            a, c = tau*i/8, tau*(i+1)/8
            beam(f,(.3,-.1+.17*cos(a),1.22+.17*sin(a)),(.3,-.1+.17*cos(c),1.22+.17*sin(c)),.045,.045,'Месинг')
        horn_bell(f,(.26,-.16,1.12),(.1,-.4,1.02),.17)
    elif tool == 'clarinet':
        limb(f,((.12,0,1.48),(.4,0,1.02),(.44,0,.95)),(.014,.022,.045),'Сянка',5)
    elif tool == 'drum':
        p = [(.46,.36*cos(tau*i/12),1.05+.36*sin(tau*i/12)) for i in range(12)]
        f.add([(.34,b,c) for _,b,c in p]+[(.62,b,c) for _,b,c in p],[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)],'Плат червен')
        f.add([(.34,b,c) for _,b,c in p]+[(.62,b,c) for _,b,c in p],[tuple(range(12))[::-1],tuple(range(12,24))],'Плат бял')
    else:
        limb(f,((.44,-.32,1.7),(.72,-.42,1.86)),(.012,.008),'Дограма',4)
    crowd[0] += 1


def bandstand():
    """A round stage with eight white columns under a copper roof, nine musicians, a conductor and listeners on chairs."""
    b = city_parts()
    face_ = -2.2                                                # towards the middle walk and the viewer
    q = Frame(b,*STAND,0.,face_,size(STAND[1]))
    white, light = 'Дограма', 'Камък светъл'
    lathe(q,0,0,[(-.08,3.42),(.12,3.42),(.14,3.24),(.78,3.24),(.8,3.36),(.92,3.36)],light,32)
    for i in range(16):                                         # panels round the stage, without the one behind the steps
        a = tau*(i+.5)/16
        if abs((a+pi)%tau-pi) > .3:
            f = Frame(q,3.24*cos(a),3.24*sin(a),0.,a+pi/2)
            moulding(f,slot(0,.24,.86,.44),.05,.03,white,False)
    disc(q,.925,3.3,'Дърво светло',32)
    for i in range(4):
        q.block(3.54+.15*(3-i),0,.06+.2*i,.3*(4-i)+.2,1.7,.2,'Гранит')
    n = 8
    P = [(3.05*cos(tau*(i+.5)/n),3.05*sin(tau*(i+.5)/n)) for i in range(n)]
    for i,(u,v) in enumerate(P):
        turned(q,u,v,[(.92,.15),(1.1,.15),(1.16,.085),(3.95,.07),(4.0,.12),(4.12,.17),(4.2,.17)],white,9)
        a = tau*(i+.5)/n
        for s in (-1,1):                                        # curved brackets under the eaves
            t = a+s*.02
            e = u-s*.55*sin(a), v+s*.55*cos(a)
            limb(q,((u,v,3.6),((u*2+e[0])/3,(v*2+e[1])/3,4.0),(*e,4.16)),(.035,.03,.03),white,4,False)
        w = P[(i+1)%n]
        if i != n-1:                                            # railing with flower boxes
            f = Frame(q,(u+w[0])/2,(v+w[1])/2,.92,atan2(w[1]-v,w[0]-u))
            L = hypot(w[0]-u,w[1]-v)
            f.block(0,0,.86,L,.07,.05,white)
            f.block(0,0,.14,L,.05,.04,white)
            for j in range(11):
                f.block(((j+.5)/11-.5)*L,0,.5,.03,.03,.7,white)
            f.block(0,-.12,.72,L*.78,.2,.18,'Дърво')
            g = np.array([f.spot(((j+.5)/9-.5)*L*.76,-.12,.8) for j in range(9)])
            roses(g,.13,.17,(RED,PINK)[i%2],7)
    ring = lambda z,r: [(r*cos(tau*i/n+pi/n),r*sin(tau*i/n+pi/n),z) for i in range(n)]
    rings(q,[ring(4.18,3.2),ring(4.42,3.2)],white)
    for i in range(n):                                          # scalloped trim of the eaves
        (u,v,_), (e,o,_) = ring(4.4,3.74)[i], ring(4.4,3.74)[(i+1)%n]
        m = 8
        for j in range(m):
            p, r, c = [(u+(e-u)*t,v+(o-v)*t) for t in (j/m,(j+1)/m,(j+.5)/m)]
            q.add([(*p,4.42),(*r,4.42),(*r,4.27),(*c,4.16),(*p,4.27)],[(0,1,2,3,4),(4,3,2,1,0)],white)
    rings(q,[ring(4.4,3.78),ring(4.5,3.8),ring(4.78,3.0),ring(5.2,2.05),ring(5.7,1.12),ring(5.92,.82)],'Мед')
    q.face(ring(4.4,3.76)[::-1],'Дърво светло')
    for i in range(n):
        a = tau*i/n+pi/n
        limb(q,[(r*cos(a),r*sin(a),z+.03) for z,r in ((4.5,3.8),(4.78,3.),(5.2,2.05),(5.7,1.12),(5.92,.82))],(.05,.045,.04,.04,.04),'Цинк',5,False)
    rings(q,[ring(5.9,.7),ring(6.4,.7)],white)
    for i in range(n):
        a = tau*(i+1)/n
        pane(Frame(q,.655*cos(a),.655*sin(a),0.,a+pi/2),0,0,5.98,.34,.34,'Прозорец')
    rings(q,[ring(6.38,.98),ring(6.46,1.0),ring(6.7,.74),ring(6.95,.4),ring(7.2,.1)],'Мед')
    orb(q,(0,0,7.3),.12,'Злато',8)
    limb(q,((-.02,0,7.4),(-.2,0,7.62),(-.1,0,7.9)),(.025,.025,.02),'Злато',5)          # a lyre on top
    limb(q,((.02,0,7.4),(.2,0,7.62),(.1,0,7.9)),(.025,.025,.02),'Злато',5)
    stage = Frame(q,0,0,.93)
    for r,a,tool in ((1.5,-.95,'trumpet'),(1.62,-.3,'clarinet'),(1.62,.35,'horn'),(1.5,1.,'trombone'),(.55,-1.4,'trumpet'),(.5,1.4,'clarinet'),(1.3,2.2,'tuba'),(1.5,-2.2,'drum'),(1.7,pi,'trombone')):
        player(Frame(stage,r*cos(a)-.2,r*sin(a)),tool,-.55*a if abs(a) < 1.2 else 0.)
    player(Frame(stage,2.45,0.),'baton',pi)
    finish(b,'Музикален павилион')
    taken.reserve(*STAND,4.2,4.2,fixed=True)
    lights.append(('Павилион',(STAND[0]-.2,STAND[1]-.3,2.05),46.,.4,'ffcf94'))
    k = size(STAND[1])
    for r,m in ((5.15,7),(6.2,8)):                              # listeners in two rows
        for i in range(m):
            a = face_+(i-(m-1)/2)*.98/r*1.18
            if abs(a-face_) < .1:
                continue
            x, d = STAND[0]+r*k*cos(a), STAND[1]+r*k*sin(a)
            if x > 2.1 or d < -26.:
                g = on(x,d,a+pi)
                g.block(0,0,.43,.44,.44,.045,'Дограма')
                g.block(-.22,0,.7,.04,.42,.44,'Дограма')
                for u in (-.18,.18):
                    for v in (-.18,.18):
                        g.block(u,v,.2,.035,.035,.42,'Желязо')
                if dice.random() < .88:
                    woman = dice.random() < .5
                    person(g,'Плат '+dice.choice(CLOTHES),'Плат сив','Плат '+dice.choice(CLOTHES) if woman else None,hair=dice.choice(HAIR),sit=True,long_=woman,hands=((.32,-.08,.7),(.32,.08,.7)),hat=dice.choice((None,None,'Дърво светло','Плат бял')))
                    crowd[0] += 1
                taken.reserve(x,d,.5,.5,fixed=True)


bandstand()


# --- The wedding ------------------------------------------------------------------------------------------------------


def wedding(x, d):
    """Bride and groom under an arch of roses, their guests and a photographer."""
    k = size(d)
    q = on(x,d,-pi/2)                                           # everybody looks towards us; u is towards the viewer
    pts = [(0.,-1.25,z) for z in (.0,.6,1.2,1.75)]+[(0.,-1.25*cos(a),1.75+1.15*sin(a)) for a in (.4,.8,1.2,pi/2,pi-1.2,pi-.8,pi-.4)]+[(0.,1.25,z) for z in (1.75,1.2,.6,.0)]
    limb(q,pts,[.045]*len(pts),'Дограма',6,False)
    fine = resample3(np.array(pts),.17)
    c = np.array([q.spot(*p) for p in fine])
    tufts(c,.2*k,.2*k,9,BOX,wide=.36)
    for tones,shift in ((BRIDE,.0),(PINK,.5),(RED,.25)):
        e = c+grain.uniform(-.13,.13,c.shape)*k
        for axis in ((1.,0.,0.),(0.,.0,1.)):
            a = np.array(axis)*.075*k
            f = np.array((0.,-.4,.9))*.075*k if axis[0] else np.array((.9,-.4,0.))*.075*k
            quads(FLOWERS,np.stack((e-a,e-f,e+a,e+f),1)+(0.,-.16*k,0.),grain.choice(tones,len(e)))
    bride = Frame(q,.35,-.27,0.,.12,1.04)                       # she stands on the left as we see it
    turned(bride,-.04,0,[(.02,.66),(.12,.64),(.4,.46),(.75,.25),(.92,.15),(1.02,.115)],'Плат бял',14,caps=False)
    person(bride,'Плат бял',skirt='Плат бял',hem=.3,wide=.3,hands=((.3,-.05,1.08),(.28,.08,1.08)),hair='Дърво тъмно',long_=True)
    limb(bride,((-.1,0,1.76),(-.2,0,1.5),(-.36,0,.9),(-.72,0,.1)),((.14,.03),(.2,.03),(.3,.03),(.42,.03)),'Плат бял',7)
    groom = Frame(q,.3,.36,0.,-.1,1.12)
    person(groom,'Плат черен','Плат черен',hands=((.16,-.26,1.02),(.05,.28,.95)),hair='Сянка',step=.05)
    groom.block(.135,0,1.22,.03,.13,.3,'Плат бял')
    groom.block(.155,0,1.33,.03,.05,.05,'Плат червен')
    p = np.array([bride.spot(.36,.02,1.12)])
    tufts(p,[.13*k],[.12*k],9,BOX)
    roses(p-(0.,0.,.06*k),[.13*k],[.2*k],(0,2,11,13),14)
    for i,(u,v,t,look) in enumerate(((.1,-1.9,.5,dict(woman=True,top='Плат лилав',skirt='Плат лилав',hem=.2)), (.2,1.95,-.5,dict(woman=False,top='Плат сив',legs='Плат сив')), (.9,-2.3,.8,dict(woman=True,top='Плат розов',skirt='Плат розов',hem=.24)),
                                     (.95,2.35,-.8,dict(woman=True,top='Плат мента',skirt='Плат мента',hem=.24,hat='Дърво светло')), (1.7,-2.55,1.1,dict(woman=False,top='Плат син',legs='Плат син')), (1.75,2.6,-1.1,dict(woman=False,top='Плат бял',legs='Плат черен')))):
        a, c, _ = q.spot(u,v)
        somebody(a,c,-pi/2+t,hands=((.32,-.1,1.24),(.32,.1,1.24)),**look)
    a, c, _ = q.spot(1.15,-1.15)
    child(a,c,pi/2+.6,'none',.62,woman=True,top='Плат бял',skirt='Плат розов',hem=.4)
    a, c, _ = q.spot(1.15,1.2)
    child(a,c,pi/2-.6,'balloon',.62,woman=False,top='Плат бял')
    a, c, _ = q.spot(3.3,.25)                                   # the photographer with her camera on a tripod
    somebody(a,c,pi/2,woman=True,top='Плат червен',skirt=None,legs='Плат черен',hands=((.3,-.09,1.42),(.3,.09,1.42)))
    g = on(a,c,pi/2)
    g.block(.42,0,1.5,.16,.2,.15,'Сянка')
    turned(Frame(g,.5,0,1.5),0,0,[(-.05,.05),(.05,.05)],'Желязо',7)
    for s in range(3):
        beam(g,(.42,0,1.42),(.42+.42*cos(tau*s/3),.42*sin(tau*s/3),.0),.03,.03,'Желязо')
    taken.reserve(x,d-1.1*k,5.6*k,5.6*k,fixed=True)
    lights.append(('Сватба',(x-.2,d-1.7,1.5),12.,.2,'ffd29a'))


def resample3(p, step):
    s = np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))))
    t = np.linspace(0.,s[-1],max(3,int(s[-1]/step)))
    return np.stack([np.interp(t,s,p[:,i]) for i in range(3)],1)


wedding(MX,-32.6)


# --- Cafés, sellers, strollers ----------------------------------------------------------------------------------------

for i,(a,r) in enumerate(((.3,.0),(.2,2.55),(1.5,2.6),(2.75,2.6),(4.0,2.55),(5.25,2.6))):       # the café among the roses
    table(CAFE[0]+r*cos(a),CAFE[1]+r*sin(a),(3,3,2,3,3,2)[i],True,rim='Платно червено' if i%3 == 2 else None)
for x,g in ((-10.05,2),(-9.1,3),(-8.15,2),(-4.05,3),(-3.1,2),(-2.25,3)):                          # in front of the theatre
    table(x,2.75-.07*(x+6.1)+.1*(g%2),g)
for x,g in ((5.35,2),(6.4,3),(7.45,2),(8.75,3),(9.85,2),(11.0,3),(12.1,2)):                      # and of the houses
    table(x,3.3-.06*(x-6.5)-.3*(g%2),g,rim='Платно зелено' if 8. < x < 10. else None)
for x,d,g in ((-17.6,3.6,2),(-16.5,3.7,3),(-13.4,4.1,2),(-12.4,4.2,3)):
    table(x,d,g)
for x,d,g in ((19.6,-9.6,3),(18.9,-7.7,2),(20.9,-12.6,3),(21.9,-15.2,2)):
    table(x,d,g,rim='Платно червено')


def ice_cart(x, d, turn):
    """The cart of the ice-cream seller under a striped parasol."""
    q = on(x,d,turn,1.12)
    q.block(0,0,.72,.85,1.45,.62,'Плат бял')
    q.block(0,0,1.05,.95,1.55,.06,'Дърво светло')
    for v in (-.44,0.,.44):
        q.block(.432,v,.72,.02,.34,.44,'Плат '+('розов','мента','праскова')[round(v/.44)+1])
        orb(q,(.1,v,1.12),.15,'Плат '+('розов','бял','мента')[round(v/.44)+1],8)
    for v in (-.6,.6):
        for u in (-.28,.28):
            turned(Frame(q,u,v),0,0,[(.0,.05),(.42,.05)],'Желязо',6)
    parasol(q,-.1,0.,1.35,2.75,'Платно бяло',12,'Платно червено')
    person(Frame(q,-.75,.1),'Плат бял','Плат бял',hands=((.45,-.2,1.2),(.45,.2,1.2)),hat='Плат бял')
    crowd[0] += 1
    a, c, _ = q.spot(1.15,-.2)
    child(a,c,turn+pi,'ice',.68)
    a, c, _ = q.spot(1.35,.45)
    somebody(a,c,turn+pi+.3,hands=((.35,-.15,1.2),(.1,.27,.95)))
    a, c, _ = q.spot(1.9,-.75)
    child(a,c,turn+pi-.3,'none',.6)
    taken.reserve(x,d,2.4*q.k,2.4*q.k,fixed=True)


def balloon_seller(x, d, turn):
    """A man with a great bunch of balloons and children round him."""
    q = somebody(x,d,turn,1.05,woman=False,top='Плат жълт',legs='Плат син',hat='Плат червен',hands=((.25,-.2,1.42),(.2,.25,1.1)))
    for i in range(17):
        a, t = 2.39996*i, (i+.5)/17
        r = .62*sqrt(sin(pi*min(1.,t*1.05)))
        c = (.25+r*cos(a),-.2+r*sin(a),2.25+1.15*t)
        limb(q,((.25,-.2,1.42),(c[0]*.6+.1,c[1]*.6-.08,2.),(c[0],c[1],c[2]-.18)),(.009,.009,.009),'Плат бял',3,False)
        orb(q,c,.2,'Балон '+BALLOONS[i%7],8,.24)
    for a,t in ((.5,'balloon'),(-.4,'balloon'),(1.4,'none')):
        u, v, _ = q.spot(1.15*cos(a),1.15*sin(a))
        child(u,v,turn+a+pi,t,.64)
    taken.reserve(x,d,1.6*q.k,1.6*q.k,fixed=True)





def flower_stall(x, d, turn):
    """Steps full of buckets with cut flowers under a parasol, and the woman who sells them."""
    q = on(x,d,turn,1.15)
    for j,(u,h) in enumerate(((.75,.22),(.35,.5),(-.05,.8))):
        q.block(u,0,h/2,.4,2.5,h,'Дърво')
        for i in range(6):
            v = (i-2.5)*.42
            turned(q,u,v,[(h,.11),(h+.26,.16)],'Цинк',8)
            roses(np.array([q.spot(u,v,h+.2)]),.21*q.k,.36*q.k,(RED,YELLOW,PINK,BRIDE,VIOLET)[(i+2*j)%5],12)
    parasol(q,-.2,0.,1.7,2.85,'Платно бяло',12,'Платно зелено')
    person(Frame(q,-.75,.3,0.,-.2),'Плат зелен',skirt='Плат кафяв',hands=((.3,-.2,1.05),(.3,.2,1.05)),long_=True)
    crowd[0] += 1
    a, c, _ = q.spot(1.65,-.5)
    somebody(a,c,turn+pi-.2,woman=True,hands=((.36,-.1,1.2),(.1,.27,.95)))
    a, c, _ = q.spot(1.75,.6)
    somebody(a,c,turn+pi+.3,woman=False)
    taken.reserve(x,d,3.*q.k,3.*q.k,fixed=True)


def kiosk(x, d, turn):
    """An eight-sided newspaper kiosk of green wood with a zinc dome."""
    q = on(x,d,turn,1.05)
    n = 8
    ring = lambda z, r: [(r*cos(tau*(i+.5)/n),r*sin(tau*(i+.5)/n),z) for i in range(n)]
    rings(q,[ring(-.05,1.36),ring(.16,1.36)],'Гранит')
    rings(q,[ring(.14,1.2),ring(2.5,1.2)],'Плат зелен')
    for i in range(n):
        a = tau*(i+1)/n
        f = Frame(q,1.2*cos(pi/n)*cos(a),1.2*cos(pi/n)*sin(a),0.,a+pi/2)
        sheet(f,slot(0,1.,.68,1.05),-.012,'Витрина')
        moulding(f,slot(0,1.,.68,1.05),.05,.04,'Дърво светло',False)
        moulding(f,slot(0,.3,.62,.5),.04,.03,'Дърво светло',False)
        for j in range(4):
            f.block((j-1.5)*.16,-.03,1.2+.2*(j%2),.12,.02,.17,'Плат '+('червен','бял','жълт','небе')[j])
    rings(q,[ring(2.48,1.62),ring(2.58,1.62),ring(2.86,1.24),ring(3.3,1.02),ring(3.66,.62),ring(3.86,.2)],'Цинк')
    turned(q,0,0,[(3.84,.2),(4.,.12),(4.4,.02)],'Цинк',8)
    orb(q,(0,0,4.12),.12,'Злато',7)
    lights.append(('Киоск',q.spot(1.7,0.,2.1),5.,.1,'ffc27a'))
    taken.reserve(x,d,3.4*q.k,3.4*q.k,fixed=True)


ice_cart(6.5,-35.1,2.9)
balloon_seller(-.3,-20.5,-1.)
ice_cart(-12.1,-7.7,-.9)
balloon_seller(9.4,-17.4,-2.2)
flower_stall(-15.9,-1.7,-1.)
flower_stall(-18.6,-4.6,-.9)
kiosk(-19.4,.4,-.9)

# ----------------------------------------------------------------------------------------------------------------------
group('20  •  Дървета, пейки и фенери')
bare = lambda x, d: float(paved(x,d))
planted = lambda x, d: max(float(inside(np.array(x),np.array(d))) for inside,*_ in BEDS)

# Lanterns first: at the crossings of the walks, along the pavements and in front of the houses.
LAMPS = []
for r in (15.9,24.6,37.6):
    for k in range(5):
        for s in (-1,1):
            if (r == 24.6 and s*(k-2) < 0) or (r > 30. and k in (0,4)):
                continue
            a = RAYS[k]
            along = r*cos(a)
            d = -along
            e = (.5*WIDE[k]+.42)*size(d)
            x, d = MX+r*sin(a)+s*e*cos(a), -r*cos(a)+s*e*sin(a)
            LAMPS.append((x,d,1.))
for x,d in ((-11.2,2.6),(4.3,3.3),(13.2,2.6),(-14.9,3.4),(-19.2,1.6),(15.4,-6.4),(18.6,-13.6)):
    LAMPS.append((x,d,1.))
for x,d,p in LAMPS:
    if abs(x) < lens.reach(d)+.5 and d > -47.:
        lantern(x,d,p)

for d in (9.6,12.4,16.,20.5,26.):                                # and down the two streets to the river
    for x in (float(np.interp(d,(8.2,20.,31.),(-1.02,-1.08,-1.16)))-.62*town.size(d),float(np.interp(d,(8.2,20.,31.),(3.45,3.95,4.5)))-.5*town.size(d)):
        lantern(x,d,0.,1.1,2,town.base(d))

# Benches beside the walks.
for r,k,s,g in ((12.,0,1,1),(12.,4,-1,2),(20.6,0,1,2),(20.6,4,-1,1),(20.4,1,-1,2),(20.4,3,1,1),(27.6,1,1,2),(28.4,3,-1,2),(31.4,0,1,1),(31.4,4,-1,2),(18.4,2,-1,1),(21.6,2,1,2),(27.4,2,-1,2),(29.4,2,1,1),(39.8,2,1,2),(41.6,2,-1,2),(45.,2,1,1),(33.,1,-1,1),(33.,3,1,2)):
    a = RAYS[k]
    d0 = -r*cos(a)
    e = (.5*WIDE[k]-.42)*size(d0)
    x, d = MX+r*sin(a)+s*e*cos(a), d0+s*e*sin(a)
    if taken.fits(x,d,.8,.8) and abs(x) < lens.reach(d)+.6:
        bench(x,d,atan2(-s*sin(a),-s*cos(a)),g)
for c,r,gate in ((ROUND[4],2.05,.4),(ROUND[5],1.95,2.7)):
    for a in (gate+1.5,gate+2.4,gate+3.3,gate+4.2,gate+5.0):
        bench(c[0]+r*cos(a),c[1]+r*sin(a),a+pi,dice.choice((0,1,2,2)))

# A vase with flowers in the middle of the two outer squares.
b = city_parts()
for x,d,_ in ROUND[4:]:
    k = size(d)
    q = Frame(b,x,d,0.,0.,k)
    q.block(0,0,.1,1.7,1.7,.36,'Камък')
    turned(q,0,0,[(.28,.6),(.4,.6),(.46,.46),(1.1,.4),(1.16,.52),(1.24,.52),(1.34,.22),(1.5,.2),(1.62,.5),(1.9,.78),(2.05,.86),(2.12,.92),(2.16,.86)],'Камък светъл',18)
    p = np.array([(x+.55*k*cos(tau*i/7),d+.55*k*sin(tau*i/7),2.1*k) for i in range(7)]+[(x,d,2.2*k)])
    roses(p,.42*k,.62*k,(0,2,11,13,16),14)
finish(b,'Каменни вази')

# Trees: limes along both pavements, old chestnuts and limes on the outer lawns.
spots = []


def stand(x, d, h, kind, near=1.):
    """Plant a tree unless it would stand on a walk, in a bed or in another crown."""
    k = size(d)
    if not taken.fits(x,d,.5,.5) or any(hypot(x-a,d-b) < near*(r+.27*h*k) for a,b,r in spots):
        return False
    tree(x,d,h*k,kind)
    spots.append((x,d,.27*h*k))
    taken.reserve(x,d,.5,.5,fixed=True)
    return True


for s in (-1,1):
    d = -34.
    while d < 1.:
        k = size(d)
        x = MX+s*43.6*k
        if abs(x) < lens.reach(d)+1.4 and not (s > 0 and d > -2.):
            stand(x,d,(5.6 if s < 0 else 7.)*dice.uniform(.94,1.08),'lime',.9)
        d += 6.1*k
for x,d,h,kind in ((-11.2,-3.3,5.6,'lime'),(-6.5,-3.0,5.2,'lime'),(8.2,-3.0,6.2,'chestnut'),(13.,-3.2,6.4,'lime'),(-13.9,-11.4,6.2,'chestnut'),(-11.6,-15.7,5.,'lime'),(14.2,-11.2,8.4,'chestnut'),(12.4,-14.9,6.4,'lime'),
                   (-18.8,-16.,7.,'chestnut'),(-19.6,-23.6,5.6,'lime'),(-14.6,-24.9,6.2,'chestnut'),(19.8,-15.6,8.8,'chestnut'),(20.6,-23.2,8.8,'chestnut'),(15.2,-24.8,6.8,'lime'),(17.6,-27.6,8.2,'chestnut'),(-17.9,-28.2,6.6,'chestnut'),
                   (18.6,-33.6,8.2,'chestnut'),(20.4,-38.6,6.8,'lime'),(-19.6,-37.4,5.6,'lime'),(-17.3,-43.2,6.2,'chestnut'),(17.2,-46.4,6.,'lime')):
    if bare(x,d) < -.7 and planted(x,d) < -.35:
        stand(x,d,h,kind,.8)

def oldtimer(q, paint, roof):
    """A ribbon of chrome, whitewalls and a folding top or a two-tone roof."""
    def body(rows, colour):
        # Octagonal plan with separate shoulders on the bonnet and the cabin.
        rings(q,[[(x,y,h) for x,y in ((a+.2,-w),(b-.24,-w),(b,-.71*w),(b,.71*w),
                  (b-.24,w),(a+.2,w),(a,.71*w),(a,-.71*w))] for a,b,h,w in rows],colour)
    tyre,white,chrome = '232631','f7ecd6','Хром'
    body([(-2.27,2.16,.27,.75),(-2.38,2.29,.65,.91),(-2.32,2.19,.873,.83)],paint)
    body([(-2.09,2.02,.85,.81),(-1.86,1.86,.98,.77)],paint)
    q.block(0.,0.,.21,3.92,1.32,.17,tyre)
    if roof:
        body([(-1.54,.94,.969,.747),(-1.08,.48,1.49,.66)],'2d4758')
        body([(-1.16,.56,1.465,.69),(-1.08,.49,1.572,.66)],roof)
    else:
        q.block(-.45,0,.989,1.88,1.31,.057,'Сянка')
        for s in (-1,1):
            q.block(-.5,s*.32,1.099,.22,.56,.27,'ad7048')
        q.block(-1.42,0.,1.02,.32,1.39,.12,'483736')
        q.face([(.859,-.706,.95),(.859,.706,.95),(.54,.636,1.381),(.54,-.636,1.381)],'4e6874')
        q.tube((.54,-.646,1.38),(.54,.646,1.38),.032,chrome,n=4)
    for s in (-1,1):
        q.tube((.87,.697*s,.94),(.51,.65*s,1.475 if roof else 1.37),.04,chrome,n=5)
        if roof:
            q.tube((-.31,.75*s,.971),(-.32,.658*s,1.474),.039,roof,n=4)
        q.tube((-2.13,s*.897,.708),(1.98,s*.897,.708),.028,chrome,n=4)
        for x in (-1.54,1.464):
            for v,w,r,m in ((.77,.95,.342,tyre),(.94,.957,.245,white),(.952,.99,.181,chrome)):
                q.tube((x,s*v,.344),(x,s*w,.344),r,m,n=12)
            # Front wing, wheel arch, and the lip on its outer edge.
            for j in range(7):
                arc = [(x+.391*cos(a),s*.946,.352+.393*sin(a)) for a in (pi*j/7,pi*(j+1)/7)]
                q.tube(*arc,.058,paint,n=5)
        q.tube((2.06,s*.66,.724),(2.287,s*.66,.724),.137,chrome,n=9)
        q.tube((2.282,s*.66,.724),(2.317,s*.66,.724),.104,'Часовник',n=9)
        q.block(-2.35,s*.635,.695,.077,.189,.106,'c93936')
    q.block(2.29,0,.304,.131,1.83,.137,chrome)
    q.block(-2.38,0,.323,.13,1.78,.12,chrome)
    q.block(2.31,0,.603,.103,.997,.375,'Сянка')
    for j in range(5):
        q.block(2.373,0,.461+.073*j,.023,.935,.026,chrome)


# A small selection from the city's vintage parade, on display for the wedding.
surface('Хром','d6d9d4',.24,.67)
parade=city_parts()
guests=Random(312)
for x,d,a,paint,roof in ((-9.79,-.28,-.66,'316779','fae3bc'),(-7.76,-.05,-.55,'bb2932',None),
                          (-5.4,-.42,-.4,'e2a441','4b2924'),(5.56,-.39,pi+.51,'338477','e4d8c0'),
                          (7.46,.12,pi+.63,'e4d7ac',None),(10.34,-.04,pi+.72,'883043','212a3a')):
    q=Frame(parade,x,d,.007,a,.357)
    oldtimer(q,paint,roof)
    taken.reserve(x,d,1.82,1.12,a,fixed=True)
    for side in (-1,1):
        u,v,_=q.spot(side*.51,-1.62 if x<0 else 1.68)
        somebody(u,v,a+(.5*pi if x<0 else -.5*pi),r=guests)
        taken.reserve(u,v,.35,.35,fixed=True)
    lights.append(('Ретро парад',(x+.19,d-.75,1.31),7.,.49,'ffdfab',(x,d,.32)))
finish(parade,'Ретро парад • автомобили')
# Leave the floodlights at the foot of the monument clear of visitors.
for x,d in ((MX-4.4,-4.2),(MX+3.4,-5.2)):
    taken.reserve(x,d,1.62,1.8,fixed=True)

# Strollers on the walks, alone, in pairs and with children.
walk = Random(1876)
for n in range(1500):
    if crowd[0] > 224:
        break
    d = walk.uniform(-46.,3.6)
    x = MX+walk.gauss(0.,.42)*lens.reach(d)
    if n%3 == 0:                                                # the pavements on both sides want people as well
        d = walk.uniform(-14.,3.4)
        x = MX+walk.choice((-1,1))*walk.uniform(38.,62.)*size(d)
    if abs(x) > lens.reach(d) or bare(x,d) < .45*size(d) or not taken.fits(x,d,1.1*size(d),1.1*size(d)) or hypot(x-MX,d) < 4.6:
        continue
    if x < -9.5 and d < -36. and hypot(x-CAFE[0],d-CAFE[1]) < 4.6:
        continue
    k = size(d)
    turn = walk.choice((pi/2,-pi/2,0.,pi))+walk.uniform(-.5,.5) if d < -2. else walk.choice((0.,pi))+walk.uniform(-.3,.3)
    kind = walk.random()
    if kind < .34:
        hands = ((.3,-.12,1.3),(-.1,.28,.95))
        ice(somebody(x,d,turn,r=walk,hands=hands),hands[0],walk) if walk.random() < .6 else somebody(x,d,turn,r=walk)
    elif kind < .72:
        for s in (-1,1):
            e = .27*k
            hands = ((.3,-.12,1.3),(-.02,.3,.95)) if walk.random() < .45 else None
            q = somebody(x-s*e*sin(turn),d+s*e*cos(turn),turn+walk.uniform(-.1,.1),r=walk,hands=hands,woman=s > 0)
            if hands:
                ice(q,hands[0],walk)
    else:
        somebody(x-.3*k*sin(turn),d+.3*k*cos(turn),turn,r=walk)
        child(x+.3*k*sin(turn),d-.3*k*cos(turn),turn,walk.choice(('balloon','balloon','ice')),walk.uniform(.55,.7))
    taken.reserve(x,d,1.1*k,1.1*k,fixed=True)
print('PEOPLE',crowd[0],'TREES',TREES[0],'LAMP POSTS',len(LAMPS),flush=True)

# ----------------------------------------------------------------------------------------------------------------------
# Floodlights: the monument from below and from its pedestal, the theatre, the houses, the museum and the law court.
for place,target,power,tone in (((MX-4.4,-4.2,.4),(MX-.2,-.6,3.2),46.,'ffd9a4'), ((MX+3.4,-5.2,.4),(MX+.2,-.6,3.2),46.,'ffd9a4'), ((MX-2.5,-2.7,3.4),(MX,0.,8.),58.,'ffe0b4'), ((MX+2.1,-3.1,3.4),(MX,0.,8.),46.,'ffe0b4'),
                                ((MX-2.7,-3.2,8.2),(MX,0.,10.5),40.,'ffe6c4'), ((MX+2.3,-3.3,8.4),(MX,0.,10.5),26.,'ffe6c4')):
    lights.append(('Паметник',place,power,.12,tone,target))
for x in (-9.2,-7.2,-4.7,-2.7):
    lights.append(('Театър',(x,2.2-.07*(x+6.),.35),17.,.16,'ffd096',(x,4.5,2.3)))
lights.append(('Театър',(-5.95,1.6,2.9),14.,.16,'ffdcae',(-5.95,4.6,4.)))
for place,target,power in (((6.3,2.6,.35),(6.4,4.6,2.),14.), ((10.4,2.5,.35),(10.4,4.6,2.),14.), ((-16.6,3.2,.35),(-16.2,5.6,1.6),13.), ((-13.9,3.5,.35),(-14.3,5.7,1.6),13.), ((13.6,-1.6,.4),(15.4,1.6,2.2),24.), ((16.6,-2.6,.4),(17.,.6,2.2),20.),
                           ((13.2,8.,2.6),(14.6,10.6,3.),14.)):
    lights.append(('Фасади',place,power,.16,'ffd29c',target))

# ----------------------------------------------------------------------------------------------------------------------
if WOOD.vs:
    finish(WOOD,'Bark • Стъбла')
LEAVES.flush('Crown clusters • Липи и кестени')['breeze'] = .26
FLOWERS.flush('Terrace flowers • Рози')['breeze'] = .1
for name,b in zip(('отпред','в средата','отзад'),LIFE):
    finish(b,'Хора • '+name)
for name,place,power,radius,tone,*target in lights:
    lamp(name,xyz(*place),power,radius,tone,xyz(*target[0]) if target else None)
print('LIGHTS',len(lights),flush=True)
