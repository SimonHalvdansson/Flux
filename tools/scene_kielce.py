"""Kielce. The Kadzielnia quarry from the Scouts' Hill on its southern rim, looking north-north-east (bearing about 28 degrees).

The Geologists' Rock stands in the pit with the pool at its foot, the open-air theatre to its right: the audience sits with its back to
the viewer, as on the southern slope of the real quarry. The rock is protected: nobody stands on it or climbs it. Behind the far rim the town park, the bishops' palace and the cathedral on the
castle hill, the bus station on the left, then slab blocks, fields and the forested ridges up to the mast on Łysa Góra on the right.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments

pitch, target = 14., 4.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
dno = -4.4              # floor of the quarry, its rim lies at 0

# The town lies lower than the rim, with the castle hill in the middle and Karczówka on the left. It is filled at the end.
skyline = .4135
town = bd.City('Kielce',28,near=33.,far=106.,top=skyline+.0045,level=-1.7,turn=.31,shrink=.4,cell=(4.9,4.1),storey=.3,pitch=.235,street=.42,haze=(.03,.34),start=30.6)
for hill in ((4.2,37.6,6.2,.5), (-19.5,64.,6.4,2.1), (15.5,72.,9.,1.3), (-3.,82.,8.,1.), (27.,58.,8.,1.4)):
    town.hill(*hill)
palace_at, katedra_at, dzwonnica_at, dworzec_at, plac_at = (1.05,36.4), (7.5,37.4), (5.05,41.2), (-9.05,44.4), (9.3,34.9)
_town = np.vectorize(town.ground)


def in_park(x, d):
    """Staszic Park and the green slope of the castle hill, where no blocks stand."""
    return -8.9 < x < -2. and d < (47.6 if x > -5.6 else 45.3) or -13. < x < -8. and d < 41. or -3.6 < x < 11.9 and d < 35.8


# --- Materials -------------------------------------------------------------------------------

def wapien(name, light, dark, rust=.3, grime=.4):
    """Limestone: thin beds, iron stains in broad patches, dark streaks where water runs down, and fine cracks."""
    tree = surface(name,light,.9,texture=(dark,(1.3,1.3,2.1),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    at = add('ShaderNodeNewGeometry').outputs['Position']
    out = bs.inputs['Base Color'].links[0].from_socket
    def scaled(size):
        node = add('ShaderNodeVectorMath')
        node.operation = 'MULTIPLY'
        node.inputs[1].default_value = size
        link(at,node.inputs[0])
        return node.outputs[0]
    def band(value, low, high, most):
        node = add('ShaderNodeMapRange')
        for socket,v in zip(node.inputs[1:5],(low,high,0.,most)):
            socket.default_value = v
        link(value,node.inputs[0])
        return node.outputs[0]
    def over(out, share, tone, kind='MIX'):
        node = add('ShaderNodeMixRGB')
        node.blend_type = kind
        link(share,node.inputs[0])
        link(out,node.inputs[1])
        node.inputs[2].default_value = color(tone)
        return node.outputs[0]
    for size,low,high,most,tone in (((.42,.42,.6),.52,.68,rust,'c98d4e'), ((.9,.9,9.),.52,.7,.34,dark), ((2.9,2.9,.4),.54,.72,grime,'6f6b66')):
        noise = add('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 3.
        link(scaled(size),noise.inputs[0])
        out = over(out,band(noise.outputs['Fac'],low,high,most),tone)
    # Cracks wander, and open only here and there.
    warp, bent, crack, gate, share = add('ShaderNodeTexNoise'), add('ShaderNodeMixRGB'), add('ShaderNodeTexVoronoi'), add('ShaderNodeTexNoise'), add('ShaderNodeMath')
    warp.inputs['Scale'].default_value, warp.inputs['Detail'].default_value = 1., 2.
    link(scaled((2.4,2.4,2.4)),warp.inputs[0])
    bent.blend_type = 'ADD'
    bent.inputs[0].default_value = .8
    link(scaled((1.5,1.5,2.3)),bent.inputs[1])
    link(warp.outputs['Color'],bent.inputs[2])
    crack.feature = 'DISTANCE_TO_EDGE'
    crack.inputs['Scale'].default_value = 1.
    link(bent.outputs[0],crack.inputs[0])
    gate.inputs['Scale'].default_value, gate.inputs['Detail'].default_value = 1., 1.
    link(scaled((1.1,1.1,1.6)),gate.inputs[0])
    share.operation = 'MULTIPLY'
    link(band(crack.outputs['Distance'],.026,.0,.62),share.inputs[0])
    link(band(gate.outputs['Fac'],.42,.6,1.),share.inputs[1])
    out = over(out,share.outputs[0],'5f5348')
    link(out,bs.inputs['Base Color'])


wapien('Wapień biały','dfd8c8','b9af9b',.22,.3)
wapien('Wapień kremowy','d8c9a8','b19b74',.34)
wapien('Wapień szary','b9b3a6','8d8679',.2,.5)
wapien('Wapień ochra','cca569','a07843',.5)
wapien('Wapień rdzawy','b98a56','875d37',.5)
wapien('Wapień ciemny','958e81','6b645a',.2,.5)
wapien('Kruszywo','ddd3bd','b3a588',.25,.1)
for name,tone,shade in (
        ('Gleba','7d5236','55351f'), ('Szczelina','3b322b','2a2420'), ('Ścieżka','cbb990','a8946c'), ('Bruk','bdb3a0','988d7a'), ('Beton','b9b5aa','938e83'),
        ('Beton jasny','dedad0','bdb7aa'), ('Asfalt','6b6a70','504f56'), ('Deska','c79a64','9a7142'), ('Deska szara','a99c88','7e725f'), ('Drewno','8a6240','5f4229'),
        ('Kora','6f5a49','4a3b30'), ('Scena','3a3436','28242a'), ('Tynk pałacu','f3e4c0','e2cfa4'), ('Tynk katedry','f1e3b9','ddc896'), ('Kamień','e6dcc4','cbbd9f'),
        ('Kamień muru','d8cdb4','b3a588'), ('Loggia','c9a878','a5825a'), ('Miedź','9db4a0','7f9a88'), ('Dachówka','b45c3c','8f4630'), ('Blacha','8d8f90','6d7174'), ('Cegła','a8573e','86422f'),
        ('Żywopłot','4d6f38','36522a'),  ('Kora sosny','b9744a','8a5030'), ('Kora brzozy','e9e4d8','8f8a80'), ('Murawa','738a41','51692f'), ('Trawnik','6c8c3a','4d6b2b')):
    surface(name,tone,.85,texture=(shade,(2.6,2.6,2.9),.012))
for name,tone in (
        ('Biel','fbf8f0'), ('Czerwień','c8352b'), ('Błękit','62a3cb'), ('Niebieski','2a66a3'), ('Zieleń','3a8a59'), ('Żółty','f2bf3c'), ('Pomarańcz','e9762d'), ('Granat','26354f'),
        ('Róż','dc6d8c'), ('Fiolet','8f7dbd'), ('Turkus','3db0ab'), ('Skóra','dba078'), ('Skóra jasna','edbb98'), ('Skóra ciemna','ad7450'), ('Włosy','3a2a22'), ('Włosy jasne','a8804e'),
        ('Czerń','26262b'), ('Guma','2a2a2e')):
    surface(name,tone,.6)
for i,tone in enumerate(('f0bc42','e79488','f5e8cc','dd8274','f3cb62','e0b878','e89a90','f7efdf','e6ab35','c3d6b8','ecaca0','f1c453')):
    surface('Front %d'%i,tone,.8)
city_pantiles('Dach pałacu','99523d','6f3a2c',rib=.1,course=.075)
surface('Złoto','e0ae48',.3,.7)
surface('Stal','aeb6ba',.34,.6)
surface('Stal ciemna','43494e',.45,.4)
surface('Szyba','36495a',.2,.3)
surface('Latarnia','ffd693',.32,glow=6.)
surface('Światło białe','fff0cf',.32,glow=7.)
surface('Światło czerwone','ff3a2c',.32,glow=6.)

for family,tones in (
        ('Sosna',('1c3529','284634','37593d','4a6e47','618450','7b9a5a','97b06a')),
        ('Brzoza',('3a5729','527437','6c9042','89aa4d','a5bf5b','bfcf6b','d6da82')),
        ('Krzew',('2f4b2a','43652f','597e39','739645','8fac51','a9be5f','c3ce75')),
        ('Łąka',('5f7239','7a8c43','95a24f','b0b55d','c6c26d','d8ce83','e6de9d')),
        ('Kwiat żółty',('6f8a42','8aa04a','e2b93a','f0c93f','f4d65c','f7de77','c99f2f')),
        ('Kwiat różowy',('6b8446','86984d','b0609a','c777ae','d58fc0','a45490','e2a6cd')),
        ('Kwiat biały',('74904c','90a656','eeeadc','f6f3e8','fbf9f0','e4e0cf','f3efdf'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def glow(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


# --- Plan geometry ---------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def noise(x, y, seed, octaves=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,octaves)


class Field:
    """A function sampled on a grid once, read between its points ever after."""
    def __init__(self, a, b, step, fn):
        self.a, self.step = a, step
        u, v = [np.arange(p,q+2*s,s) for p,q,s in zip(a,b,step)]
        self.rows = fn(*np.meshgrid(u,v,indexing='ij')).tolist()

    def __call__(self, x, y):
        u, v = [min(n-1.001,max(0.,(p-a)/s)) for p,a,s,n in zip((x,y),self.a,self.step,(len(self.rows),len(self.rows[0])))]
        i, j = int(u), int(v)
        u, v = u-i, v-j
        p, q = self.rows[i], self.rows[i+1]
        return (1.-u)*((1.-v)*p[j]+v*p[j+1])+u*((1.-v)*q[j]+v*q[j+1])


# --- The quarry ------------------------------------------------------------------------------

# The rim, from the Scouts' Hill along the left side to the far wall and back on the right. The pit lies on its right-hand side.
korona = [(-6.2,-31.),(-8.2,-25.),(-9.,-18.5),(-8.4,-12.),(-7.4,-6.5),(-9.2,-1.5),(-12.2,3.5),(-14.2,9.5),(-13.6,15.5),(-10.4,19.8),(-6.2,21.2),(-2.2,22.4),(1.8,21.6),(5.6,22.6),
          (9.8,21.4),(13.6,18.4),(15.4,13.),(14.8,7.5),(12.2,2.8),(9.2,-1.6),(9.2,-8.),(10.4,-15.),(10.2,-22.),(8.2,-28.),(4.8,-32.),(0.,-33.4),(-4.,-32.6),(-6.2,-31.)]
STEP = .1
rim = curve(korona,STEP)
reach = STEP*(len(rim)-1)
_edge = np.array([p[:2] for p in rim[::3]])


def inside(X, D):
    """How far points lie inside the rim, negative on the plateau, and how far along it."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd = _edge.T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    off, along = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        near = np.full(len(x),1e9)
        for j in (i-1,i):
            u, v = qx[j]-px[j], qd[j]-pd[j]
            t = np.clip(((x[:,0]-px[j])*u+(d[:,0]-pd[j])*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
            near = np.minimum(near,np.hypot(x[:,0]-px[j]-t*u,d[:,0]-pd[j]-t*v))
        within = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        off[k:k+5000] = np.where(within,near,-near)
        along[k:k+5000] = 3*STEP*i
    return off.reshape(X.shape), along.reshape(X.shape)


def at_rim(s):
    return rim[min(len(rim)-1,max(0,round(s/STEP)))]


def s_at(x, d):
    """Where along the rim a point lies nearest."""
    return min(range(len(rim)),key=lambda i: (rim[i][0]-x)**2+(rim[i][1]-d)**2)*STEP


stawek_at, stawek_r, lustro = (-6.,8.6), (3.,2.3), dno-.1
teatr_at = 5.6, 12.9
teatr = Frame('Amfiteatr',*teatr_at,dno,-20.)


def pool(X, D):
    """1 on the shore of the pool, less on the water."""
    a = np.arctan2(D-stawek_at[1],X-stawek_at[0])
    return np.hypot((X-stawek_at[0])/stawek_r[0],(D-stawek_at[1])/stawek_r[1])/(1.+.12*np.sin(2*a+.6)+.07*np.sin(3*a+2.)+.03*np.sin(7*a))


# Benches left by the quarrymen: place along the rim, height of the step and its width.
tarasy = np.array(sorted((s_at(x,d),z,w) for x,d,z,w in (
    (-9.,-18.5,-1.9,.9), (-7.4,-6.5,-1.7,1.2), (-12.2,3.5,-2.6,.9), (-14.2,9.5,-1.5,.8), (-10.4,19.8,-1.5,.7), (-6.2,21.2,-2.9,.9), (-1.,22.2,-2.2,.45), (3.5,22.,-1.4,.6),
    (9.8,21.4,-2.4,.9), (13.6,18.4,-1.5,.8), (14.8,7.5,-2.6,1.), (9.2,-1.6,-1.6,1.1), (10.4,-15.,-2.3,1.)))).T
_draw = Random(77)
_joints = [0.]
while _joints[-1] < reach:
    _joints.append(_joints[-1]+_draw.uniform(1.3,4.2))
_jump = np.array([_draw.gauss(0.,.2) for _ in _joints])


def face(S, Z):
    """How far the rock stands out from the rim at a height below it: batter, benches, buttresses and the big joints."""
    step, wide = [np.interp(S,tarasy[0],row) for row in tarasy[1:]]
    out = .05-.13*Z+wide*ease((step+.12*np.sin(.9*S)-Z)/.12)
    out = out+.75*noise(.17*S,.1*Z,3)+.3*noise(.6*S,.4*Z,5)
    return out+_jump[np.clip(np.searchsorted(_joints,S)-1,0,len(_jump)-1)]


lico = Field((0.,-5.2),(reach,.8),(.1,.1),face)
_ss = np.arange(0.,reach,.3)
_foot = face(_ss,np.full(len(_ss),dno))


def relief(X, D):
    """Height of the plateau round the pit. The rim itself is worn down in places."""
    z = .2*noise(.14*X,.14*D,21)+.05*noise(.6*X,.6*D,22)
    z = z+1.5*ease((X-17.)/3.)*ease((24.-D)/8.)+.7*ease((-15.5-X)/6.)*ease((20.-D)/12.)
    off = np.abs(inside(X,D)[0])
    z = z-(.12+.5*np.clip(noise(.31*X,.31*D,23,2)+.1,0.,1.))*np.exp(-(off/1.1)**2)
    # Behind the far rim the hill falls away to the valley of the Silnica.
    return z*ease((29.-D)/6.)+ease((D-24.8)/5.6)*(_town(X,D)-.05*ease((D-30.)/.6))


def floor_height(X, D, off=None, s=None):
    """The bottom of the pit with scree at the foot of its walls and the hollow of the pool."""
    if off is None:
        off, s = inside(X,D)
    foot = np.interp(s,_ss,_foot)
    heap = np.clip(.3+.9*noise(.16*s,0.*s,31,2),0.,1.)
    z = .07*noise(.5*X,.5*D,33)+1.45*heap*np.clip(1.-(off-foot+.1)/(.5+2.1*heap),0.,1.)**1.5
    q = pool(X,D)
    z = z*ease((np.hypot(X-teatr_at[0],D-teatr_at[1])-6.6)/1.5)*ease((q-1.02)/.35)
    return dno+z-.75*(1.-ease((q-.35)/.75))


ziemia = Field((-34.,-60.),(34.,48.),(.3,.3),relief)
spag = Field((-16.,-36.),(17.,24.),(.2,.2),floor_height)
glab = Field((-34.,-60.),(34.,48.),(.3,.3),lambda x,d: inside(x,d)[0])


def ground(x, d):
    return spag(x,d) if glab(x,d) > .5 else ziemia(x,d)


stones = ('Wapień biały','Wapień kremowy','Wapień szary','Wapień ochra','Wapień rdzawy','Wapień ciemny')
_tint = [Field((0.,-6.),(260.,4.),(.4,.25),lambda s,z,k=k: noise(.2*s,.42*z,40+k)) for k in (0,1)]


def barwa(s, z, rng):
    """White rock with fields of ochre and grey that run across the joints."""
    a, b = _tint[0](s,z)+rng.gauss(0.,.05), _tint[1](s,z)+rng.gauss(0.,.05)
    if a > .3:
        return stones[3] if a < .56 or rng.random() < .5 else stones[4]
    if b > .3:
        return stones[5] if b > .55 else stones[2]
    return stones[1] if a > .02 else stones[0]


def cut(loop, p, way):
    """Split a convex outline along a line. The first part lies to the left of it."""
    side = [(q[0]-p[0])*-way[1]+(q[1]-p[1])*way[0] for q in loop]
    parts = [], []
    for i,q in enumerate(loop):
        r, a, b = loop[(i+1)%len(loop)], side[i], side[(i+1)%len(loop)]
        parts[a < 0].append(q)
        if (a < 0) != (b < 0):
            t = a/(a-b)
            m = q[0]+t*(r[0]-q[0]), q[1]+t*(r[1]-q[1])
            parts[0].append(m)
            parts[1].append(m)
    return parts


class Rock:
    """Limestone that broke along its beds and joints, large faces first and then smaller ones within them.

    s runs along the wall, place(s, e) is the point e metres in front of its line, front(s, z) the mean face and size(s, z) metres per unit of s.
    ledges collects the shelves that are wide enough for a plant.
    """
    def __init__(self, f, place, front, rng, *, size=None, fine=1., ledges=None, shift=0., rough=1., caves=(), least=-3.):
        self.f, self.place, self.front, self.rng = f, place, front, rng
        self.size = size or (lambda s,z: 1.)
        self.fine, self.ledges, self.shift, self.rough, self.caves, self.least = fine, ledges, shift, rough, caves, least
        self.shelf = .82 if least > 0. else 1.05
        self.marks = []             # middle of each face as (s, z, e)
        self.crest = lambda s: 99.

    def hollow(self, s, z):
        return any(((s-a)/w)**2+((z-b)/h)**2 < 1. for a,b,w,h in self.caves)

    def shatter(self, loop, lift=0., turn=0., lean=-.05, depth=0):
        rng = self.rng
        s, z = [sum(q[k] for q in loop)/len(loop) for k in (0,1)]
        m = self.size(s,z)
        area = .5*m*abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1])))
        w, h = [max(q[k] for q in loop)-min(q[k] for q in loop) for k in (0,1)]
        w *= m
        if area < self.fine*(.05+1.1*rng.random()**3.2) or depth > 11:
            return self.piece(loop,s,z,m,area,lift,turn,lean)
        bed = rng.random() < h**1.5/(h**1.5+(.62*w)**1.5)
        a = rng.gauss(.05,.09) if bed else pi/2+rng.gauss(0.,.3)
        p = s+rng.uniform(-.2,.2)*w/m, z+rng.uniform(-.2,.2)*h
        up, down = cut(loop,p,(cos(a)/m,sin(a)))
        step = self.rough*min(.3,.115*area**.4)*rng.gauss(0.,1.)
        for part,sign in ((up,-1),(down,1)):
            if len(part) > 2:
                self.shatter(part,max(-.34,min(.4,lift+sign*(abs(step) if bed else step))),turn+rng.gauss(0.,.1)*self.rough,lean+rng.gauss(0.,.06)*self.rough,depth+1)

    def piece(self, loop, s, z, m, area, lift, turn, lean):
        """One face with its returns into the wall."""
        if area < .006 or self.hollow(s,z):
            return
        rng = self.rng
        e = self.front(s,z)+lift
        shrink = 1.-min(.2,rng.choice((.012,.016,.024,.04))/sqrt(area))
        top = max(q[1] for q in loop)
        inner = max(self.least,min(e-.25,self.front(s,top+.18)-.72))
        self.marks.append((s,z,e))
        loop = [(s+(q[0]-s)*shrink,z+(q[1]-z)*shrink) for q in loop]
        outer = [max(self.least+.02,e+max(-.3,min(.3,turn*(q[0]-s)*m+lean*(q[1]-z)))) for q in loop]
        n = len(loop)
        points = [(*self.place(q[0],o),q[1]) for q,o in zip(loop,outer)]+[(*self.place(q[0],inner),q[1]) for q in loop]
        # Nobody sees the undersides.
        sides = [i for i in range(n) if (loop[i][0]-loop[(i+1)%n][0])*m > -.75*hypot((loop[i][0]-loop[(i+1)%n][0])*m,loop[i][1]-loop[(i+1)%n][1])]
        back = [tuple(range(2*n-1,n-1,-1))] if top > self.crest(s)-.9 else []
        self.f.shape(points,[tuple(range(n))]+[((i+1)%n,i,n+i,n+(i+1)%n) for i in (range(n) if back else sides)]+back,barwa(s*(1. if m == 1. else 2.2)+self.shift,z,rng))
        if self.ledges is not None and e-inner > self.shelf:
            self.ledges.append((*self.place(s,e-.3),top,e-inner-.7))

    def wall(self, span, low, high, pillars=(1.6,4.2), band=2.6):
        """Pillars between the big joints, each cut into a few storeys, then shattered."""
        rng, s = self.rng, span[0]
        self.crest = high
        self.caverns()
        while s < span[1]:
            m = self.size(s,low(s))
            end = min(span[1],s+rng.uniform(*pillars)/m)
            if span[1]-end < .6/m:
                end = span[1]
            self.shatter([(s,low(s)),(end,low(end)),(end,high(end)),(s,high(s))],rng.gauss(0.,.1)*self.rough,rng.gauss(0.,.07),-.05)
            s = end

    def caverns(self):
        n = 12
        for a,b,w,h in self.caves:
            rows = []
            for share,e in ((1.7,-.5),(1.3,-1.),(.8,-1.7)):
                rows.append([(a+share*w*cos(2*pi*i/n),max(b-1.2*h,b+share*h*sin(2*pi*i/n)),e) for i in range(n)])
            rows = [[(*self.place(s,max(self.least+.005,self.front(s,z)+e)),z) for s,z,e in row] for row in rows]
            for lo,hi in zip(rows,rows[1:]):
                for i in range(n):
                    j = (i+1)%n
                    self.f.face([lo[i],lo[j],hi[j],hi[i]],'Szczelina')
            self.f.face(rows[-1],'Szczelina')

    def core(self, span, low, high, step, back=.55, storey=.5):
        """Dark rock behind the joints."""
        n = max(2,round((span[1]-span[0])/step))
        for i in range(n):
            a, b = [span[0]+(span[1]-span[0])*(i+k)/n for k in (0,1)]
            lo, hi = min(low(a),low(b)), min(high(a),high(b))-.12
            k = max(1,round((hi-lo)/storey))
            for j in range(k):
                z0, z1 = [lo+(hi-lo)*(j+t)/k for t in (0,1)]
                e = max(self.least+.01,min(self.front(s,z) for s in (a,b) for z in (z0,.5*(z0+z1),z1))-back-(.9 if self.hollow(.5*(a+b),.5*(z0+z1)) else 0.))
                p, q = self.place(a,e), self.place(b,e)
                self.f.face([(*p,z0-.12),(*q,z0-.12),(*q,z1+.02),(*p,z1+.02)],'Szczelina')


polki = []              # ledges for grass and bushes, as (x, d, z, depth)


groty = ((-3.9,21.9,dno+.55,.55,.85), (12.4,19.4,dno+.5,.6,.8), (-12.6,4.4,dno+.6,.6,.9), (9.6,-9.6,dno+.7,.7,1.))     # caves: x, d, height, half width and half height


def walls():
    """The walls of the pit from one end of the near rim round to the other."""
    def place(s, e):
        return beside(at_rim(s),e)
    def crest(s):
        return ziemia(*place(s,lico(s,0.)-.2))-.1
    def low(s):
        return spag(*place(s,lico(s,dno)+.2))-.15
    span = .3, reach-.3
    rock = Rock(Frame('Kadzielnia • ściany'),place,lico,Random(4),ledges=polki,rough=.85,caves=[(s_at(x,d),z,w,h) for x,d,z,w,h in groty])
    rock.wall(span,low,crest)
    rock.core(span,low,crest,.3)


# The Geologists' Rock is a cluster of towers: place, height of the top, radius at the foot and at the top, and how its sides steepen.
baszty = ((-3.1,14.2,2.95,2.9,1.35,1.15), (-5.2,13.7,1.75,2.1,.95,1.), (-1.,14.7,1.35,2.15,1.,1.), (-3.9,12.3,-.7,1.85,.7,.9), (-1.8,12.8,-1.9,1.5,.65,.85), (-6.7,13.4,-1.5,1.35,.6,.85))
skaly = []              # the faces of each tower, as (x, d, [(angle, z, radius)])


szczyty = []            # tops of the towers, as (x, d, z, radius)


def lid(f, x, d, front, high, rng):
    """The worn top of a tower: broken rock round a patch of grass."""
    n = 24
    turn = [2*pi*i/n for i in range(n)]
    level = [min(high((a+k*.2)%(2*pi)) for k in (-1,0,1))-.08 for a in turn]
    peak = sum(level)/n+.12
    out = [front(a,high(a))-.28 for a in turn]
    rows = []
    for share,rise in ((1.,0.),(.74,.45),(.48,.8),(.24,1.)):
        rows.append([(x+share*r*cos(a),d-share*r*sin(a),z+(peak-z)*rise+rng.uniform(-.05,.05)*(share < 1.)) for a,r,z in zip(turn,out,level)])
    for k,(lo,hi) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            j = (i+1)%n
            bare = k == 0 or k == 1 and i//3%3 == 0
            for tri in ((lo[i],hi[j],lo[j]),(lo[i],hi[i],hi[j])):
                f.face(tri,('Wapień szary','Wapień kremowy')[(i//4+k)%2] if bare else 'Murawa')
    f.face(rows[-1][::-1],'Murawa')
    szczyty.append((x,d,peak,min(out)))


def crag():
    f = Frame('Skałka Geologów')
    rng = Random(11)
    for i,(x,d,top,foot,tip,power) in enumerate(baszty):
        cuts = np.cumsum([rng.uniform(.3,.9) for _ in range(30)])
        jump = np.array([rng.gauss(0.,.13) for _ in range(31)])
        def radius(a, z, i=i, top=top, foot=foot, tip=tip, power=power, jump=jump, cuts=cuts):
            t = np.clip((z-dno)/(top-dno),0.,1.)
            r = foot+(tip-foot)*t**power
            u, v = np.cos(a), np.sin(a)
            r = r*(1.+.3*noise(1.1*u+3.*i,1.1*v+.3*z,51+i)+.16*noise(2.6*u,2.6*v+.8*z,61+i))
            return np.maximum(.12,r+jump[np.searchsorted(cuts,a)]*np.minimum(1.,1.6-t))
        front = Field((0.,dno-1.),(2*pi,4.6),(.06,.12),radius)
        def place(a, r, x=x, d=d):
            return x+r*cos(a), d-r*sin(a)
        rise = [rng.uniform(-.105,.02)*(top-dno) for _ in range(9)]
        def high(a, top=top, rise=rise):
            return top+rise[int(a/(2*pi)*9)%9]
        rock = Rock(f,place,front,rng,size=lambda a,z,g=front: max(.3,g(a,z)),fine=.8,ledges=polki,shift=17.*i,rough=.72,caves=[(1.95,dno+.45,.24,.75)] if i == 5 else (),least=.02)
        skaly.append((x,d,rock.marks))
        rock.wall((0.,2*pi),lambda a: dno-.2,high,(1.1,2.6))
        rock.core((0.,2*pi),lambda a: dno-.2,high,.35,.42)
        lid(f,x,d,front,high,rng)


# --- Ground ----------------------------------------------------------------------------------

def shaded(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, grain, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],grain.inputs[0])
    grain.inputs['Scale'].default_value, grain.inputs['Detail'].default_value = 1., detail
    for e,(at,mark) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(mark)
    link(grain.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def turf():
    """Dry grass, pale rubble, bare white limestone, needles below the pines and wet earth."""
    tree = surface('Kadzielnia','738a41',.92,texture=('51692f',(1.2,1.2,1.2),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Sucha',(2.2,2.2,2.2),'827d44','a89a5c'), ('Igliwie',(2.6,2.6,2.6),'5c4f2f','7a6a3d'), ('Rumosz',(2.4,2.4,2.4),'9c9076','cfc4ab',(.3,.62),6.), ('Mokro',(4.,4.,4.),'4d4a35','6f6a4c')):
        out = shaded(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def sheet(name, X, D, Z, keep, fields, mat='Kadzielnia'):
    """A piece of ground, with what covers it painted on. keep says which cells to draw."""
    n = X.shape[1]
    i, j = np.nonzero(keep)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


def corners(F, best):
    return best(best(F[1:,1:],F[:-1,1:]),best(F[1:,:-1],F[:-1,:-1]))


def needles_at(X, D):
    """Where the pine wood stands: on both sides of the pit, thinner towards the town and on the Scouts' Hill."""
    side = np.maximum(ease((-12.-X)/2.),ease((X-13.)/2.))
    return np.clip(side*(.75+.6*noise(.2*X,.2*D,71)),0.,1.)


def lands():
    turf()
    # The bottom of the pit.
    X, D = np.meshgrid(np.arange(-15.,16.4,.3),np.arange(-33.6,23.4,.3),indexing='ij')
    off, s = inside(X,D)
    Z = floor_height(X,D,off,s)
    wild = noise(.45*X,.45*D,81,4)
    foot = np.interp(s,_ss,_foot)
    q = pool(X,D)
    rubble = np.maximum(ease((Z-dno-.1)/.25),ease((wild-.3)/.2)*.6)
    rubble = np.maximum(rubble,ease((1.5-(off-foot))/1.2)*.8)
    sheet('Gorge',X,D,Z,corners(off,np.minimum) > .45,dict(Sucha=ease((noise(.3*X,.3*D,82)+.1)/.3)*.8,Rumosz=rubble*ease((q-1.02)/.2),Mokro=ease((1.16-q)/.14),Igliwie=0.*X))
    # The plateau.
    X, D = np.meshgrid(spaced((-32.,-16.,.8),(-16.,17.,.48),(17.,32.,.8)),spaced((-60.,-36.,.64),(-36.,31.,.48),(31.,48.,.8)),indexing='ij')
    off = inside(X,D)[0]
    Z = relief(X,D)
    keep = corners(off,np.maximum) < -.75
    dry = ease((noise(.26*X,.26*D,83)+.12)/.35)*.75
    bare = ease((noise(.33*X,.33*D,84,4)-.4)/.2)
    sheet('Bank',X,D,Z,keep,dict(Sucha=dry,Rumosz=bare*.6,Mokro=0.*X,Igliwie=needles_at(X,D)*.85))
    # A strip of turf that follows the broken edge, with the brown soil below it.
    ss = np.arange(0.,reach,.14).tolist()
    edge = [lico(v,0.) for v in ss]
    offs = (.07,.05,-.3,-.8,-1.4,-2.2)
    X, D, Z = [np.empty((len(ss),len(offs))) for _ in range(3)]
    for i,(v,e) in enumerate(zip(ss,edge)):
        for j,o in enumerate(offs):
            X[i,j], D[i,j] = beside(at_rim(v),e+o)
            Z[i,j] = ziemia(X[i,j],D[i,j])+(-.07,.012,.035,.035,.02,-.05)[j]
    dry = ease((noise(.26*X,.26*D,83)+.12)/.35)*.75
    bare = np.maximum(ease((noise(.33*X,.33*D,84,4)-.3)/.14),np.array((.7,.55,.25,0.,0.,0.))[None,:]*ease((noise(.8*X,.8*D,85)+.1)/.2))
    sheet('Castle hill',X,D,Z,np.full((len(ss)-1,len(offs)-1),True),dict(Sucha=dry,Rumosz=bare*.8,Mokro=0.*X,Igliwie=needles_at(X,D)*.85))
    f = Frame('Kadzielnia • gleba')
    for (v,e),(w,g) in zip(zip(ss,edge),zip(ss[1:],edge[1:])):
        p, q = beside(at_rim(v),e+.03), beside(at_rim(w),g+.03)
        a, b = ziemia(*p), ziemia(*q)
        f.face([(*p,a-.2),(*q,b-.2),(*q,b-.01),(*p,a-.01)],'Gleba')


# --- Tools -----------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def on_ground(name, x, d, turn=0., lift=0.):
    return Frame(name,x,d,ground(x,d)+lift,turn)


def in_view(x, d, z=0., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 21.1+margin and top < 1.05


trails, plots = [], []          # paths as (line, half width), and round plots as (x, d, radius)


def free(x, d, gap=.2):
    """Whether a spot is clear of paths and things that stand there."""
    return all(hypot(x-a,d-b) > r+gap for a,b,r in plots) and all(min((x-p[0])**2+(d-p[1])**2 for p in line) > (w+gap)**2 for line,w in trails)


def ribbon(f, line, r0, r1, lift, mat, over=None):
    """A strip between two offsets to the right of a line, laid over the ground."""
    over = over or ground
    for p,q in zip(line,line[1:]):
        f.face([(x,d,over(x,d)+lift) for x,d in (beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0))],mat)


def trail(name, points, w, mat='Ścieżka', lift=.024, step=.26):
    """A path over the open ground."""
    line = curve(points,step)
    lift += .004*(len(trails)%6)
    trails.append((line,w*.5))
    f = Frame(name)
    for i,(p,q) in enumerate(zip(line,line[1:])):
        a, b = [w*.5*(1.+.1*sin(1.7*j)+.07*sin(4.1*j)) for j in (i,i+1)]
        for r0,r1,s0,s1 in ((-a,0.,-b,0.),(0.,a,0.,b)):
            f.face([(x,d,ground(x,d)+lift) for x,d in (beside(p,r0),beside(p,r1),beside(q,s1),beside(q,s0))],mat)
    return line


def railing(f, points, h=.21, mat='Stal ciemna', r=.013):
    """Posts and three rails through (x, d, z) points."""
    for p in points:
        f.tube(p,(p[0],p[1],p[2]+h),r,mat,n=4)
    for a,b in zip(points,points[1:]):
        for k,q in ((1.,r),(.66,.6*r),(.34,.6*r)):
            f.tube((a[0],a[1],a[2]+k*h),(b[0],b[1],b[2]+k*h),q,mat,n=4)


def beads(a, b, step):
    """Even points between two ends."""
    n = max(1,round(sqrt(sum((q-p)**2 for p,q in zip(a,b)))/step))
    return [tuple(p+(q-p)*i/n for p,q in zip(a,b)) for i in range(n+1)]


szyby = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    szyby.append('Okno %d'%i)
    bs = surface(szyby[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
for name,tone,tint,hours in (
        ('Membrana','f7f4ec','c9b6ff',dict(dawn=.03,day=0.,evening=.04,dusk=.22,night=.34)),
        ('Pas świetlny','dff3ff','8fd0ff',dict(dawn=1.4,day=.1,evening=1.6,dusk=4.,night=4.6)),
        ('Okna spodka','9fc3d4','bfe6ff',dict(dawn=.7,day=.05,evening=1.,dusk=1.8,night=2.2)), *(('Ekran %d'%i,t,t,dict(dawn=.4,day=.3,evening=.62,dusk=1.2,night=1.35)) for i,t in enumerate(('ffb066','ff8f63','f06f77','b95f95','7a57a8','4a4aa0','5a3f7c','33285a','fff0c8'))),
        ('Lampa różowa','e8468c','ff4f9a',dict(dawn=.5,day=.1,evening=1.,dusk=3.,night=3.6)), ('Lampa błękitna','4a6ee0','5b8cff',dict(dawn=.5,day=.1,evening=1.,dusk=3.,night=3.6)),
        ('Reflektor','fff2d8','ffe6b8',dict(dawn=1.5,day=.2,evening=2.6,dusk=6.,night=7.))):
    bs = surface(name,tone,.5).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)


def pane(rng, warm=False):
    return szyby[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


cloths = ('Biel','Błękit','Czerwień','Żółty','Niebieski','Zieleń','Róż','Fiolet','Granat','Pomarańcz','Turkus')


def person(f, rng, h=.27, helmet=False):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Biel',)+cloths)
    legs, skin = rng.choice(('Granat','Granat','Czerń','Niebieski','Skóra')), rng.choice(('Skóra','Skóra','Skóra jasna','Skóra ciemna'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    if helmet:
        f.tube((0.,0.,.91*h),(0.,0.,1.02*h),.09*h,rng.choice(('Czerwień','Żółty','Biel','Pomarańcz')),.05*h,n=6)
    else:
        f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Włosy','Włosy','Włosy jasne','Czerń')),.045*h,n=6)


def seated(f, rng, h=.2, legs=False):
    """Somebody on a bench, seen from behind. The bench reaches up to the origin."""
    cloth, skin = rng.choice(('Biel',)+cloths), rng.choice(('Skóra','Skóra jasna'))
    f.tube((0.,.01,-.01),(0.,0.,.52*h),.17*h,cloth,.2*h,n=5)
    f.lump(0.,.01,.72*h,.12*h,.12*h,.15*h,skin,n=5,bands=2)
    f.tube((0.,-.012,.74*h),(0.,-.012,.92*h),.13*h,rng.choice(('Włosy','Włosy','Włosy jasne','Czerń')),.075*h,n=5)
    if legs:
        for s in (-1,1):
            f.tube((s*.08*h,.04,.02),(s*.09*h,.09,-.09),.05*h,'Granat',n=4)


paints = ('Biel','Biel','Stal','Stal','Czerwień','Niebieski','Granat','Czerń','Błękit','Pomarańcz')


def car(f, l, paint, van=False):
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Szyba')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Guma',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Światło białe')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Światło czerwone')


def coach(f, l, paint):
    f.box(0.,0.,.18*l,l,.24*l,.24*l,paint)
    f.box(0.,0.,.225*l,l*.985,.246*l,.09*l,szyby[2])
    f.box(0.,0.,.31*l,.97*l,.22*l,.016*l,'Biel')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.125*l,.05*l),.05*l,'Guma',n=8)


def lantern(x, d, h=.62, watts=0., name='Latarnie'):
    f = on_ground(name,x,d)
    f.tube((0.,0.,-.05),(0.,0.,h),.016,'Stal ciemna',.011,n=5)
    f.box(0.,0.,h+.035,.05,.05,.07,'Latarnia')
    f.box(0.,0.,h+.08,.075,.075,.02,'Stal ciemna')
    if watts:
        f.light('Latarnia',(0.,-.03,h+.01),watts,.1,'ffc887')


def bench(x, d, turn=0., name='Ławki'):
    f = on_ground(name,x,d,turn)
    for s in (-1,1):
        f.box(.17*s,0.,.035,.03,.1,.09,'Stal ciemna')
    f.box(0.,0.,.09,.46,.12,.02,'Deska')
    f.box(0.,.065,.165,.46,.018,.09,'Deska')
    return f


# --- Trees -----------------------------------------------------------------------------------

def pine(f, h, rng, name, close=False, bare=.5):
    """A Scots pine: a leaning rust-red trunk and flat clouds of needles near the top."""
    a = rng.uniform(0.,2*pi)
    lean = rng.uniform(.01,.075)*h
    x, d = lean*cos(a), lean*sin(a)
    f.tube((0.,0.,-.12),(.35*x,.35*d,.48*h),.02*h+.012,'Kora',.015*h+.008,n=6)
    f.tube((.35*x,.35*d,.48*h),(x,d,.95*h),.015*h+.008,'Kora sosny',.004*h+.004,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    n = 8 if close else 5
    for i in range(n):
        t = (i+.5)/n
        z = h*(bare+(.97-bare)*t)
        b = a+2.4*i+rng.uniform(-.4,.4)
        r = h*(.2*(1.-t)+.03)*rng.uniform(.7,1.15)
        k = min(1.,z/(.95*h))
        u, v = x*k+r*cos(b), d*k+r*sin(b)
        size = h*rng.uniform(.145,.205)*(1.16-.5*t)
        if close or i%2:
            f.tube((x*k*.96,d*k*.96,z-.09*h),(u,v,z-.01),.007*h+.003,'Kora sosny',.003*h,n=4)
        crown.spray(u,v,z,size*1.2,size*1.1,size*.56,'Sosna %d'%rng.choice((2,2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def birch(f, h, rng, name, close=False):
    """A white-stemmed birch with a slender, hanging crown."""
    a = rng.uniform(0.,2*pi)
    for k in range(rng.choice((1,1,2)) if not close else 2):
        b, tilt = a+2.7*k, rng.uniform(.02,.06)*h*(1+k)
        f.tube((.03*k*cos(b),.03*k*sin(b),-.1),(tilt*cos(b),tilt*sin(b),h*(.86-.1*k)),.013*h+.008,'Kora brzozy',.004*h+.002,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    n = 8 if close else 5
    for i in range(n):
        t = (i+.4)/n
        z = h*(.36+.58*t)
        r = h*.13*(1.-.75*t)
        b = a+2.4*i+rng.uniform(-.5,.5)
        size = h*rng.uniform(.115,.15)*(1.1-.5*t)
        crown.spray(r*cos(b),r*sin(b),z,size,size,size*1.2,'Brzoza %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def broadleaf(f, h, rng, name, count=4, family='Krzew'):
    f.tube((0.,0.,-.05),(.02*h,0.,.55*h),.035*h,'Kora',.02*h,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.4*i+rng.random(), h*.2*sqrt((i+.2)/count)
        size = h*rng.uniform(.2,.26)
        crown.spray(q*cos(a),q*sin(a),h*(.66+.09*i/count)+rng.uniform(-.05,.05)*h,size,size,size*.86,'%s %d'%(family,rng.choice((1,2,2,3))),rng,n=6)
    crown.finish_crown(first)


def bush(f, size, rng, name, family='Krzew'):
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(rng.choice((1,1,2))):
        k = size*(1.-.35*i)
        crown.spray(.7*size*i,.25*size*i,.5*k,k,k*.9,k*.72,'%s %d'%(family,rng.choice((1,2,3,3,4))),rng,n=6)
    crown.finish_crown(first)


def tuft(crown, x, d, z, size, family, rng, n=5):
    """A tuft of dry grass or flowers: blades that lean outwards."""
    for i in range(n):
        a, k = 2*pi*(i+rng.random())/n, size*rng.uniform(.7,1.2)
        u, v = .42*k*cos(a), .42*k*sin(a)
        w = .11*size
        crown.face([(x-w*sin(a),d+w*cos(a),z-.01),(x+w*sin(a),d-w*cos(a),z-.01),(x+u,d+v,z+k)],'%s %d'%(family,rng.randint(1,6)))


# --- The pool --------------------------------------------------------------------------------

def emerald():
    """Clear green water over pale limestone."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .012
    for slot,value in (('Roughness',.1),('Metallic',.12),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f6b56')
    ramp.color_ramp.elements[1].color = color('2aa37f')
    shallow, mix = add('ShaderNodeAttribute'), add('ShaderNodeMixRGB')
    shallow.attribute_name = 'Płycizna'
    link(shallow.outputs['Fac'],mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('8fd8b4')
    link(mix.outputs[0],bs.inputs['Base Color'])


def lake(rng):
    """Szmaragdowe Jezioro, the emerald pool at the foot of the rock."""
    emerald()
    n, m = 56, 12
    points, light = [], []
    for j in range(m+1):
        for i in range(n):
            a, q = 2*pi*i/n, .02+1.*j/m
            r = q*(1.+.12*sin(2*a+.6)+.07*sin(3*a+2.)+.03*sin(7*a))
            x, d = stawek_at[0]+stawek_r[0]*r*cos(a), stawek_at[1]+stawek_r[1]*r*sin(a)
            points.append(xyz(x,d,lustro+.006*sin(3.1*x+4.7*d)+.004*sin(7.*d-2.*x)))
            light.append(float(ease((q-.5)/.45))*.8)
    faces = [(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m) for i in range(n)]+[tuple(range(n))]
    ob = mesh('Szmaragdowe Jezioro',points,faces,'Fjord',True)
    ob.data.attributes.new(name='Płycizna',type='FLOAT',domain='POINT').data.foreach_set('value',light)
    plots.append((stawek_at[0]-.9,stawek_at[1],2.5))
    plots.append((stawek_at[0]+.9,stawek_at[1],2.5))
    f = Frame('Kadzielnia • głazy nad wodą')
    reeds = Frame('Crown clusters • trzciny')
    first = len(reeds.parts.faces)
    for _ in range(64):
        a, q = rng.uniform(0.,2*pi), rng.uniform(.93,1.16)
        r = q*(1.+.12*sin(2*a+.6)+.07*sin(3*a+2.)+.03*sin(7*a))
        x, d = stawek_at[0]+stawek_r[0]*r*cos(a), stawek_at[1]+stawek_r[1]*r*sin(a)
        if rng.random() < .6:
            boulder(f,x,d,rng.uniform(.06,.22),rng)
        else:
            tuft(reeds,x,d,max(lustro,ground(x,d)),rng.uniform(.16,.34),'Krzew',rng,7)
    reeds.finish_crown(first)


def boulder(f, x, d, s, rng, z=None, flat=.75):
    """A fallen block with flat faces."""
    z = ground(x,d) if z is None else z
    f.child(x,d,z+.25*s,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.6,.95),s*rng.uniform(.6,1.)*flat,barwa(3.*x,z,rng),rng,n=rng.choice((5,6,7)))


# --- The theatre -----------------------------------------------------------------------------

rows, first_row, deep, rake = 10, 2., .38, .06
left_end, right_end = radians(-62.), radians(76.)
aisles = radians(-44.), radians(-14.), radians(16.), radians(46.)


def seat_at(r, a):
    """A point of the round auditorium, seen from the middle of the stage front. The angle grows to the right."""
    return r*sin(a), -r*cos(a)


def sail():
    """The membrane as a cable net in balance between its masts, anchors and three peaks."""
    nu, nv = 45, 27
    n, m = nu-1, nv-1
    fixed = {}
    for i,j,p in ((0,0,(-5.2,-.7,1.75)), (n,0,(5.2,-.7,1.75)), (round(.34*n),0,(-1.5,-1.9,2.75)), (round(.66*n),0,(1.5,-1.9,2.75)),
                  (0,m,(-4.6,4.4,1.25)), (n,m,(4.6,4.4,1.25)), (round(.34*n),m,(-1.5,4.9,1.6)), (round(.66*n),m,(1.5,4.9,1.6))):
        fixed[i*nv+j] = p
    for i,j,(x,y,z) in ((round(.24*n),round(.42*m),peaks[0]), (n//2,round(.45*m),peaks[1]), (n-round(.24*n),round(.42*m),peaks[2])):
        fixed[i*nv+j] = x, y, z
        for a in (-1,0,1):
            for b in (-1,0,1):
                if a or b:
                    t = atan2(b,a)
                    fixed[(i+a)*nv+j+b] = x+.18*cos(t), y+.18*sin(t), z-.17
    A = np.zeros((nu*nv,nu*nv))
    for i in range(nu):
        for j in range(nv):
            k = i*nv+j
            for q,ok,edge in ((k+nv,i < n,j in (0,m)),(k+1,j < m,i in (0,n))):
                if ok:
                    w = 13. if edge else 1.
                    A[k,k] += w
                    A[q,q] += w
                    A[k,q] -= w
                    A[q,k] -= w
    held = np.array(sorted(fixed))
    loose = np.setdiff1d(np.arange(nu*nv),held)
    P = np.zeros((nu*nv,3))
    P[held] = [fixed[k] for k in held.tolist()]
    P[loose] = np.linalg.solve(A[np.ix_(loose,loose)],-A[np.ix_(loose,held)]@P[held])
    top = P.tolist()
    quads = [(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(n) for j in range(m)]
    k = nu*nv
    edge = [i*nv for i in range(nu)]+[n*nv+j for j in range(1,nv)]+[i*nv+m for i in range(n-1,-1,-1)]+[j for j in range(m-1,0,-1)]
    mesh('Amfiteatr • membrana',[teatr.p(*p) for p in top]+[teatr.p(x,y,z-.03) for x,y,z in top],
         quads+[tuple(k+i for i in reversed(q)) for q in quads]+[(a,k+a,k+b,b) for a,b in zip(edge,edge[1:]+edge[:1])],'Membrana',True)


peaks = (-2.7,1.2,3.5), (0.,1.35,3.95), (2.7,1.2,3.5)


def roof():
    """Slender masts, cables and anchors that carry the membrane."""
    sail()
    f = teatr.child(name='Amfiteatr • maszty')
    masts = (((-5.4,.9),(-5.75,.7,5.1)), ((5.4,.9),(5.75,.7,5.1)), ((-1.6,3.95),(-1.75,4.2,5.3)), ((1.6,3.95),(1.75,4.2,5.3)))
    for foot,top in masts:
        f.tube((*foot,-.1),top,.05,'Biel',.03,n=8)
        f.lump(*top,.045,.045,.045,'Biel',n=6,bands=2)
        f.box(*foot,.02,.3,.3,.14,'Beton')
    def cable(a, b, r=.011):
        f.tube(a,b,r,'Stal',n=4)
    for x,y,z in peaks:
        f.tube((x,y,z-.2),(x,y,z+.07),.19,'Stal',.05,n=8)
    tops = [t for _,t in masts]
    for t,k in ((0,0),(2,0),(2,1),(3,1),(3,2),(1,2)):
        x, y, z = peaks[k]
        cable((x,y,z+.06),tops[t])
    for s,t in ((-1,0),(1,1)):
        cable((1.5*s,-1.9,2.75),tops[t])
        cable((5.2*s,-.7,1.75),tops[t])
        cable(tops[t],(6.9*s,2.4,.05))
        cable((5.2*s,-.7,1.75),(5.75*s,-1.05,.02),.016)
        f.tube((4.95*s,-.35,0.),(5.2*s,-.7,1.75),.026,'Biel',.02,n=6)
        cable((4.6*s,4.4,1.25),(5.3*s,5.1,.02),.016)
        f.tube((4.4*s,4.1,0.),(4.6*s,4.4,1.25),.026,'Biel',.02,n=6)
        cable((1.5*s,4.9,1.6),tops[2+(s > 0)])
        cable(tops[2+(s > 0)],(2.4*s,6.6,.02))


def stage(rng):
    f = teatr.child(name='Amfiteatr • scena')
    prism(f,[(-3.,1.),(-1.7,.62),(0.,.48),(1.7,.62),(3.,1.),(3.,3.6),(-3.,3.6)],-.05,.3,'Czerń','Scena')
    for a,b in zip([(-3.,.985),(-1.7,.605),(0.,.465),(1.7,.605)],[(-1.7,.605),(0.,.465),(1.7,.605),(3.,.985)]):
        f.face([(*a,.235),(*b,.235),(*b,.265),(*a,.265)],'Pas świetlny')
    for s in (-1,1):
        for i in range(3):
            f.box(s*(3.12+.14*i),1.6,.125-.05*i,.14,.6,.25-.1*i,'Beton')
    # The screen: the sun going down behind the ridges.
    f.box(0.,3.02,1.06,3.3,.1,1.42,'Czerń')
    y, x0, z0, wide, high = 2.965, -1.58, .42, 3.16, 1.28
    for i in range(6):
        panel(f,0.,y,z0+high*(i+.5)/6,wide,high/6,'Ekran %d'%i)
    for k,(depth,mat,crest_) in enumerate(((.004,'Ekran 6',(.46,.52,.6,.55,.62,.72,.66,.6,.52,.5,.44)),(.008,'Ekran 7',(.3,.34,.3,.24,.28,.36,.42,.4,.32,.26,.3)))):
        for i in range(10):
            p, q = [(x0+wide*(i+t)/10,z0+high*crest_[i+t]) for t in (0,1)]
            f.face([(p[0],y-depth,z0),(q[0],y-depth,z0),(q[0],y-depth,q[1]),(p[0],y-depth,p[1])],mat)
    f.shape([(-.42+.13*cos(2*pi*i/14),y-.002,z0+.61*high+.13*sin(2*pi*i/14)) for i in range(14)],[tuple(range(14))],'Ekran 8')
    # Truss with lamps.
    def truss(a, b, r=.055, turns=9):
        for u,v in ((-r,-r),(r,-r),(0.,r)):
            f.tube((a[0],a[1]+u,a[2]+v),(b[0],b[1]+u,b[2]+v),.009,'Stal',n=4)
        for i in range(turns):
            p, q = [tuple(m+(n-m)*(i+t)/turns for m,n in zip(a,b)) for t in (0.,1.)]
            f.tube((p[0],p[1]-r,p[2]-r),(q[0],q[1],q[2]+r),.006,'Stal',n=3)
    for y,z in ((.95,2.36),(2.7,2.2)):
        truss((-2.7,y,z),(2.7,y,z),turns=16)
        for i in range(11):
            x = -2.4+.48*i
            f.tube((x,y-.02,z-.08),(x,y-.09,z-.2),.034,'Czerń',.05,n=6)
            f.lump(x,y-.095,z-.21,.036,.036,.02,('Lampa różowa','Lampa błękitna','Reflektor')[i%3],n=6,bands=2)
    for s in (-1,1):
        for y in (.95,2.7):
            for u in (-.05,.05):
                f.tube((s*2.72+u,y,.28),(s*2.72+u,y,2.34 if y < 1. else 2.2),.013,'Stal',n=4)
        for i in range(6):
            f.box(s*2.3,.78-.012*i*i*.3,2.12-.135*i,.24,.17,.125,'Czerń')
        f.box(s*2.35,.86,.42,.36,.26,.24,'Czerń')
        f.box(s*.75,.8,.335,.2,.12,.07,'Czerń')
    # Dressing rooms and stores left and right of the stage.
    for s,l in ((-1,1.15),(1,1.35)):
        x = s*(3.75+.5*l)
        f.box(x,2.75,.48,l,1.7,1.02,'Deska szara')
        f.box(x,2.75,1.02,l+.14,1.84,.07,'Stal ciemna')
        f.box(x-s*.22*l,1.89,.32,.22,.03,.6,'Stal ciemna')
        for i in (0,1):
            panel(f,x+s*(.08+.22*i)*l,1.893,.62,.16,.26,szyby[3+i])
    band(rng)


def band(rng):
    """A singer, two guitars, a bass, keys and drums."""
    f = teatr.child(0.,0.,.302,name='Amfiteatr • zespół')
    for x,y,turn,kind in ((0.,.95,8.,0), (-1.05,1.15,24.,1), (1.05,1.2,-20.,1), (-1.75,1.75,40.,2), (.72,2.,-10.,3), (1.8,1.7,-30.,3)):
        g = f.child(x,y,0.,turn)
        person(g,rng,.31)
        if kind == 0:
            g.tube((.02,-.09,0.),(.02,-.075,.25),.006,'Stal',n=4)
            g.lump(.02,-.075,.26,.013,.013,.016,'Czerń',n=5,bands=2)
        elif kind == 1:
            g.box(-.02,-.05,.165,.13,.025,.07,rng.choice(('Czerwień','Pomarańcz')))
            g.tube((.03,-.055,.17),(.17,-.06,.23),.008,'Drewno',n=4)
        elif kind == 2:
            g.box(0.,-.1,.16,.34,.09,.025,'Czerń')
            g.tube((-.13,-.1,0.),(.13,-.1,.15),.007,'Stal',n=4)
            g.tube((.13,-.1,0.),(-.13,-.1,.15),.007,'Stal',n=4)
    g = f.child(-.35,2.2,0.)
    g.box(0.,0.,.03,1.,.8,.07,'Stal ciemna')
    g.tube((0.,-.16,.2),(0.,.02,.2),.12,'Granat',n=10)
    g.lump(0.,-.165,.2,.1,.006,.1,'Biel',n=8,bands=2)
    for x,y,z,r in ((-.2,-.03,.26,.06),(.2,-.02,.24,.065),(-.08,-.02,.35,.05),(.09,-.02,.35,.05)):
        g.tube((x,y,z-.05),(x,y,z+.04),r,'Granat',n=8)
        g.lump(x,y,z+.042,.95*r,.95*r,.005,'Biel',n=8,bands=2)
    for x,y,z in ((-.33,-.05,.45),(.32,-.05,.47),(.22,.12,.52)):
        g.tube((x,y,.06),(x,y,z),.006,'Stal',n=4)
        g.lump(x,y,z,.1,.1,.007,'Żółty',n=9,bands=2)
    person(g.child(0.,.16,.08),rng,.29)


def theatre(rng):
    """Round rows of timber seats that rise towards the viewer, a flat floor before the stage and the paths round it."""
    f = teatr
    last = first_row+rows*deep
    # Paving below everything, with a kerb.
    loop = [seat_at(last+.72,left_end-.02+(right_end-left_end+.06)*i/22) for i in range(23)]
    prism(f,loop+[(6.2,.9),(6.2,4.9),(-5.9,4.9),(-5.9,.9)],-.3,.022,'Beton','Bruk')
    plots.append((*teatr_at,last+.9))
    steps = 34
    for i in range(rows):
        r0, r1, z = first_row+deep*i, first_row+deep*(i+1), .07+rake*i
        for j in range(steps):
            a, b = [left_end+(right_end-left_end)*(j+k)/steps for k in (0,1)]
            f.face([(*seat_at(r0,a),z),(*seat_at(r1,a),z),(*seat_at(r1,b),z),(*seat_at(r0,b),z)],'Beton jasny')
            f.face([(*seat_at(r0,b),z-rake-.05),(*seat_at(r0,a),z-rake-.05),(*seat_at(r0,a),z),(*seat_at(r0,b),z)],'Beton')
            m, r = .5*(a+b), r0+.27
            if any(abs(m-c)*r < .2 for c in aisles):
                continue
            f.face([(*seat_at(r-.07,a),z+.1),(*seat_at(r+.07,a),z+.1),(*seat_at(r+.07,b),z+.1),(*seat_at(r-.07,b),z+.1)],'Deska')
            f.face([(*seat_at(r+.07,a),z+.03),(*seat_at(r+.07,b),z+.03),(*seat_at(r+.07,b),z+.1),(*seat_at(r+.07,a),z+.1)],'Deska')
        for c in aisles:
            g = f.child(*seat_at(r0+.5*deep,c),z,degrees(c))
            g.box(0.,-.04,.015,.3,deep-.08,.03,'Bruk')
        for a,way in ((left_end,1),(right_end,-1)):
            quad = [(*seat_at(r0,a),0.),(*seat_at(r1,a),0.),(*seat_at(r1,a),z),(*seat_at(r0,a),z)]
            f.face(quad[::-way],'Beton')
        crowd = f.child(name='Amfiteatr • widownia')
        a = left_end+.12/r0
        while a < right_end-.1/r0:
            r = r0+.27
            if rng.random() < (.8 if abs(a-.1) < .6 else .52) and all(abs(a-c)*r > .24 for c in aisles):
                seated(crowd.child(*seat_at(r,a),z+.1,degrees(a)),rng,.215)
            a += rng.choice((.17,.18,.19,.25))/r
    # The back of the last row, a planted wall with a railing.
    top = .07+rake*(rows-1)
    for j in range(steps):
        a, b = [left_end+(right_end-left_end)*(j+k)/steps for k in (0,1)]
        f.face([(*seat_at(last,a),0.),(*seat_at(last,b),0.),(*seat_at(last,b),top),(*seat_at(last,a),top)],'Beton')
    rail = [(*seat_at(last-.03,left_end+(right_end-left_end)*j/18),top) for j in range(19)]
    railing(f.child(name='Amfiteatr • balustrada'),rail,.17,'Stal ciemna',.011)
    # People before the stage and on the way in.
    g = f.child(0.,0.,.022,name='Amfiteatr • widownia')
    for _ in range(34):
        a, r = rng.uniform(-1.2,1.2), 1.75*sqrt(rng.random())
        person(g.child(*seat_at(r,a),0.,degrees(a)*.6+180.+rng.uniform(-25.,25.)),rng,.27)
    for _ in range(12):
        a, r = rng.uniform(left_end,right_end), last+rng.uniform(.2,.6)
        person(g.child(*seat_at(r,a),0.,rng.uniform(0.,360.)),rng,.27)
    # Two light masts behind the audience.
    for a in (left_end+.1,-.1,right_end-.1):
        u, v = seat_at(last+.42,a)
        g = f.child(u,v,0.,degrees(a),name='Amfiteatr • maszty')
        g.tube((0.,0.,0.),(0.,0.,2.7),.032,'Stal',.02,n=6)
        g.box(0.,.03,2.72,.5,.03,.03,'Stal')
        for k in (-1,0,1):
            g.box(.18*k,.07,2.76,.11,.06,.09,'Stal ciemna')
            f.child(u,v,0.,degrees(a)).box(.18*k,.103,2.76,.085,.006,.065,'Reflektor')
    stage(rng)
    roof()


# --- Paths and what lies along them ----------------------------------------------------------

def walks():
    """The path round the rim, the paths on the floor and those on the Scouts' Hill."""
    n = 'Ground cover • ścieżki'
    trail(n,[(-17.,5.),(-16.9,11.),(-15.6,17.4),(-11.8,21.9),(-7.2,23.2),(-2.6,24.2),(2.,23.5),(6.,24.4),(10.9,23.2),(15.4,20.2),(17.5,14.),(17.,7.3),(14.6,1.6),
                        (11.7,-2.4),(11.5,-8.),(12.6,-15.),(12.4,-22.5),(10.4,-29.2),(6.6,-34.4),(1.,-36.),(-4.4,-35.4),(-8.7,-32.4),(-10.7,-25.6),(-11.4,-18.5),(-10.9,-12.),
                        (-10.,-7.),(-11.7,-2.6),(-14.8,1.2),(-17.,5.)],.6)
    trail(n,[(-9.4,18.7),(-10.7,15.5),(-10.9,12.),(-10.4,8.),(-8.6,5.2),(-5.2,4.7),(-2.4,5.6),(.2,7.2),(1.9,6.6)],.42)
    trail(n,[(3.3,5.8),(2.9,3.2),(1.4,.2),(-.4,-4.),(-1.2,-9.),(.2,-14.5),(2.2,-19.),(1.6,-24.)],.5)
    trail(n,[(-5.2,4.7),(-4.6,1.6),(-2.4,-1.6),(-.4,-4.)],.36)
    trail(n,[(1.4,.2),(4.4,-1.),(6.2,-4.6),(6.7,-8.6)],.36)
    trail(n,[(1.,-36.),(2.8,-39.6),(1.6,-43.4),(-2.2,-46.2),(-5.4,-50.),(-7.6,-56.5)],.62)
    trail(n,[(2.8,-39.6),(7.6,-42.4),(13.4,-44.),(20.,-45.6),(27.,-46.)],.5)
    trail(n,[(-8.7,-32.4),(-13.6,-34.8),(-18.4,-34.6),(-21.4,-33.)],.46)
    trail(n,[(-15.6,17.4),(-17.6,20.8),(-18.6,25.)],.46)
    trail(n,[(6.,24.4),(6.6,27.4),(5.9,30.6)],.44)
    # Staszic Park.
    trail(n,[(-7.2,23.2),(-6.8,28.),(-5.4,33.4),(-5.9,39.),(-4.8,43.),(-4.4,47.)],.42)
    trail(n,[(-5.4,33.4),(-3.6,31.8),(-.6,30.4),(2.8,30.)],.36)
    trail(n,[(-5.9,39.),(-3.8,40.2),(-2.6,42.6)],.34)
    trail(n,[(-5.9,39.),(-7.2,38.),(-8.8,38.4)],.34)


def guard(a, b, off, name='Kadzielnia • barierki'):
    """A railing along the rim between two places, off metres behind the edge."""
    n = max(1,round((b-a)/.62))
    points = []
    for i in range(n+1):
        s = a+(b-a)*i/n
        x, d = beside(at_rim(s),lico(s,0.)-off)
        points.append((x,d,ground(x,d)))
    railing(Frame(name),points)


def deck(x, d, w, l, turn, out=.9, people=4, rng=None):
    """A viewing platform of grating on steel brackets, l metres long, its front towards the pit."""
    z = ziemia(x,d)+.1
    f = Frame('Kadzielnia • platformy',x,d,z,turn)
    f.box(0.,0.,0.,w,l,.05,'Deska szara')
    for u in (-.5,.5):
        f.box(u*(w-.09),0.,-.055,.06,l-.03,.06,'Stal ciemna')
        f.tube((u*(w-.1),-l*.5+.05,-.05),(u*(w-.1),-l*.5+out+.5,-1.1),.026,'Stal ciemna',n=5)
        f.tube((u*(w-.1),l*.5-.1,-.05),(u*(w-.1),l*.5-.1,-.5),.026,'Stal ciemna',n=5)
    a, b = w*.5-.03, l*.5-.03
    side = beads((-a,b*.5,.025),(-a,-b,.025),.5)+beads((-a,-b,.025),(a,-b,.025),.5)[1:]+beads((a,-b,.025),(a,b*.5,.025),.5)[1:]
    railing(f.child(name='Kadzielnia • barierki'),side)
    for _ in range(people):
        person(f.child(rng.uniform(-.4,.4)*w,rng.uniform(-.4,.2)*l,.025,rng.uniform(-40.,40.)+180.*(rng.random() < .8),name='Zwiedzający'),rng)
    plots.append((x,d,.5*max(w,l)))


def staircase():
    """Steel stairs that climb the far wall in four flights."""
    s = s_at(-8.6,20.4)
    p = at_rim(s)
    turn = degrees(p[2])
    top = ziemia(*beside(p,-.6))
    off = max(lico(s+.2*i,dno+.4*j) for i in range(-8,9) for j in range(11))+.72
    x, d = beside(p,off)
    f = Frame('Kadzielnia • schody',x,d,0.,turn)
    flights, w, run = 4, .36, 2.
    rise = (top-dno)/flights
    for k in range(flights):
        z0, way = dno+rise*k, 1 if k%2 else -1
        y = -.2 if k%2 else .2
        a, b = -way*run*.5, way*run*.5
        n = 9
        for i in range(n):
            t = (i+.5)/n
            f.box(a+(b-a)*t,y,z0+rise*(i+1)/n-.012,run/n+.02,w,.024,'Stal')
        for v in (-w*.5,w*.5):
            f.beam((a,y+v,z0+.03),(b,y+v,z0+rise-.03),.07,.02,'Stal ciemna')
            railing(f.child(name='Kadzielnia • barierki'),[(a+(b-a)*t,y+v,z0+rise*t) for t in (0.,.25,.5,.75,1.)],.2)
        f.box(b+way*.24,0.,z0+rise-.02,.48,.84,.03,'Stal')
        railing(f.child(name='Kadzielnia • barierki'),[(b,-.41,z0+rise),(b+way*.46,-.41,z0+rise),(b+way*.46,.41,z0+rise)],.2)
        for v in (-.38,.38):
            if k > 1:
                f.tube((b+way*.44,v,dno-.1),(b+way*.44,v,z0+rise),.022,'Stal ciemna',n=5)
    # The bridge from the last landing to the rim.
    l = off-lico(s,0.)+.5
    f.box(way*run*.5+way*.24,.43+.5*l,top-.02,.44,l,.03,'Stal')
    for v in (.02,.46):
        railing(f.child(name='Kadzielnia • barierki'),[(way*(run*.5+v),.43+l*i/4,top) for i in range(5)],.2)


def rope_course(rng):
    """The zip line from the left rim to the right one, and the rope bridge from the near right wall to a pillar of rock."""
    f = Frame('Park linowy',-8.1,-6.8,ziemia(-8.1,-6.8),24.)
    h = 1.15
    for u in (-.45,.45):
        for v in (-.4,.4):
            f.tube((u,v,-.5),(.9*u,.9*v,2.05),.04,'Drewno',.032,n=6)
    f.box(0.,0.,h,1.1,1.,.06,'Deska')
    f.box(0.,0.,2.08,1.2,1.1,.05,'Stal ciemna')
    for a,b in (((-.45,-.4),(.45,-.4)),((-.45,.4),(-.45,-.4))):
        f.beam((*a,.1),(*b,h-.05),.04,.03,'Drewno')
    railing(f.child(name='Kadzielnia • barierki'),beads((-.5,.45,h+.03),(-.5,-.45,h+.03),.45)+[(-.1,-.45,h+.03)])
    for i in range(6):
        f.box(-.2,.62+.13*(5-i),h*(i+.5)/6-.02,.42,.15,.035,'Deska')
    for i,(u,v) in enumerate(((.16,-.2),(-.2,.1),(.2,.22))):
        person(f.child(u,v,h+.03,150.+60.*i,name='Zwiedzający'),rng,.27,True)
    plots.append((-8.1,-6.8,.9))
    end = Frame('Park linowy',16.2,8.4,ziemia(16.2,8.4),-60.)
    for u in (-.4,.4):
        end.tube((u,0.,-.4),(.7*u,0.,1.5),.045,'Drewno',.036,n=6)
    end.box(0.,0.,1.44,.8,.1,.1,'Drewno')
    end.box(0.,.5,.16,1.4,1.3,.06,'Deska')
    plots.append((16.2,8.4,1.))
    p, q = (-7.7,-6.95,ziemia(-8.1,-6.8)+1.95), (16.2,8.4,ziemia(16.2,8.4)+1.4)
    cable = [tuple(a+(b-a)*i/18 for a,b in zip(p,q)) for i in range(19)]
    for lift,r in ((0.,.012),(.12,.008)):
        f = Frame('Park linowy • liny')
        f.line([(x,d,z+lift-1.1*4*(i/18)*(1-i/18)) for i,(x,d,z) in enumerate(cable)],r,'Stal ciemna',n=4)
    # The rope bridge.
    a, b = (8.75,-13.2,ziemia(9.8,-13.4)+.02), (4.9,-15.,.02)
    f = Frame('Park linowy')
    n = 26
    way = atan2(b[1]-a[1],b[0]-a[0])
    side = -sin(way)*.17, cos(way)*.17
    line = [tuple(p+(q-p)*i/n for p,q in zip(a,b)) for i in range(n+1)]
    line = [(x,d,z-.34*4*(i/n)*(1-i/n)) for i,(x,d,z) in enumerate(line)]
    for i,(x,d,z) in enumerate(line):
        f.child(x,d,z,degrees(way)).box(0.,0.,0.,.1,.34,.022,'Deska')
    for s in (-1,1):
        rope = [(x+s*side[0],d+s*side[1],z+.24+.1*(2*i/n-1)**2) for i,(x,d,z) in enumerate(line)]
        f.line(rope[::2],.011,'Drewno',n=4)
        for (x,d,z),(u,v,w) in zip(line[::2],rope[::2]):
            f.tube((x+s*side[0],d+s*side[1],z),(u,v,w),.006,'Drewno',n=3)
    for t in (5,11,18):
        x, d, z = line[t]
        person(f.child(x,d,z+.012,degrees(way)+90.,name='Zwiedzający'),rng,.27,True)
    return b


def pillar(rng, at):
    """The pillar of rock at the end of the rope bridge."""
    x, d = at[0]-.35, at[1]-.15
    cuts = np.cumsum([rng.uniform(.4,1.) for _ in range(24)])
    jump = np.array([rng.gauss(0.,.09) for _ in range(25)])
    def radius(a, z):
        t = np.clip((z-dno)/-dno,0.,1.)
        u, v = np.cos(a), np.sin(a)
        return (1.55-.72*t**.8)*(1.+.22*noise(1.2*u,1.2*v+.4*z,91)+.12*noise(3.*u,3.*v+z,92))+jump[np.searchsorted(cuts,a)]
    front = Field((0.,dno-1.),(2*pi,.8),(.06,.12),radius)
    rock = Rock(Frame('Skałka • filar'),lambda a,r: (x+r*cos(a),d-r*sin(a)),front,Random(23),size=lambda a,z: max(.3,front(a,z)),fine=.6,ledges=polki,shift=130.,rough=.75,least=.02)
    rock.wall((0.,2*pi),lambda a: dno-.25,lambda a: -.06,(.9,2.))
    rock.core((0.,2*pi),lambda a: dno-.25,lambda a: -.06,.4,.35)
    f = Frame('Park linowy',x,d,0.)
    f.box(0.,0.,0.,1.3,1.2,.06,'Deska')
    railing(f.child(name='Kadzielnia • barierki'),beads((.6,-.55,.03),(-.6,-.55,.03),.4)+beads((-.6,-.55,.03),(-.6,.55,.03),.5)[1:]+beads((-.6,.55,.03),(.6,.55,.03),.4)[1:])
    for u,v in ((-.3,.1),(.05,-.25)):
        person(f.child(u,v,.03,rng.uniform(0.,360.),name='Zwiedzający'),rng,.27,True)
    plots.append((x,d,1.9))


def onlookers(rng):
    """Visitors at the foot of the rock. It is protected, so nobody climbs it."""
    f = Frame('Zwiedzający')
    for k,a,z in ((3,1.8,-2.5), (0,1.2,1.1), (0,1.95,1.7), (1,1.6,.2), (2,1.35,-.4), (4,1.3,-3.), (1,2.1,-1.4)):
        x, d, marks = skaly[k]
        a, z, r = min(marks,key=lambda m: (1.6*(m[0]-a))**2+(m[1]-z)**2-.5*m[2])
        rng.choice(range(3)), rng.choice(cloths)           # two draws, so that the rest of the picture stays as it was
        r0 = r+.1+rng.uniform(.9,1.3)
        u, v = x+r0*cos(a), d-r0*sin(a)
        if z < -1. and pool(np.array(u),np.array(v)) > 1.05 and hypot(u-teatr_at[0],v-teatr_at[1]) > 6.7:
            person(f.child(u,v,ground(u,v),degrees(pi/2-a)+180.,name='Zwiedzający'),rng,.28)


# --- The Scouts' Hill and the plateau --------------------------------------------------------

def outcrop(rng, x, d, l, w, turn, beds=2):
    """Beds of limestone that crop out in the grass: weathered slabs with open joints, tilted and partly gone."""
    f = Frame('Kadzielnia • ławice',x,d,ground(x,d),turn)
    def level(u, v):
        p = f.p(u,v,0.)
        return ground(p.x*C-p.y*S,p.x*S+p.y*C)-ground(x,d)
    for k in range(beds):
        a, b = l*(.5-.1*k), w*(.5-.09*k)
        loop = []
        for i in range(12):
            t = 2*pi*(i+rng.uniform(-.3,.3))/12
            q = rng.uniform(.72,1.12)
            loop.append((a*q*cos(t),.2*w*k+b*q*sin(t)))
        parts = [loop]
        for _ in range(8 if l > 2. else 5):
            big = max(parts,key=lambda p: abs(sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(p,p[1:]+p[:1]))))
            parts.remove(big)
            mid = [sum(u[i] for u in big)/len(big)+rng.uniform(-.1,.1) for i in (0,1)]
            t = rng.choice((0.,.5*pi))+rng.gauss(.3,.35)
            parts += [q for q in cut(big,mid,(cos(t),sin(t))) if len(q) > 2]
        for part in parts:
            m = [sum(u[i] for u in part)/len(part) for i in (0,1)]
            size = sqrt(abs(.5*sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(part,part[1:]+part[:1]))))
            if size < .09 or rng.random() < .16:
                continue
            s = 1.-min(.3,rng.choice((.02,.035,.06))/size)
            low = [(m[0]+s*(u[0]-m[0]),m[1]+s*(u[1]-m[1])) for u in part]
            base = level(*m)+.1*k
            top = base+rng.uniform(.03,.15)*min(1.,2.2*size)
            tx, ty = rng.gauss(0.,.07), rng.gauss(-.05,.07)
            c = min(.4,.045/size)
            points = [(*u,base-.12) for u in low]+[(*u,top-.03+tx*(u[0]-m[0])+ty*(u[1]-m[1])) for u in low]+[(m[0]+(1.-c)*(u[0]-m[0]),m[1]+(1.-c)*(u[1]-m[1]),top+tx*(u[0]-m[0])+ty*(u[1]-m[1])) for u in low]
            j = len(low)
            f.shape(points,[(i+j*q,(i+1)%j+j*q,(i+1)%j+j*(q+1),i+j*(q+1)) for q in (0,1) for i in range(j)]+[tuple(range(2*j,3*j))],
                    rng.choice(('Wapień szary','Wapień szary','Wapień ciemny','Wapień kremowy')))
    plots.append((x,d,.36*max(l,w)))
    # Grass and low shrubs in the joints and along the edge.
    grass = Frame('Crown clusters • trawy')
    first = len(grass.parts.faces)
    for _ in range(round(9*l)):
        t, q = rng.uniform(0.,2*pi), rng.choice((rng.uniform(.2,.8),rng.uniform(.9,1.15)))
        p = f.p(.5*l*q*cos(t),.1*w+.5*w*q*sin(t),0.)
        u, v = p.x*C-p.y*S, p.x*S+p.y*C
        tuft(grass,u,v,ground(u,v)+.02,rng.uniform(.13,.26),'Łąka',rng,6)
    grass.finish_crown(first)
    for _ in range(2):
        t = rng.uniform(.1*pi,.9*pi)
        p = f.p(.52*l*cos(t),.6*w*sin(t),0.)
        u, v = p.x*C-p.y*S, p.x*S+p.y*C
        bush(Frame('Las • pnie',u,v,ground(u,v)),rng.uniform(.14,.28),rng,'Crown clusters • na wzgórzu')


def lookout(rng):
    """The viewpoint on the Scouts' Hill: natural stone, railing, telescope, benches and boards."""
    f = Frame('Ground cover • punkt widokowy')
    way = curve([(-5.6,-35.2),(-3.,-35.7),(0.,-35.9),(3.,-35.7),(5.8,-34.7)],.3)
    ribbon(f,way,-.85,.6,.05,'Bruk')
    trails.append((way,.9))
    guard(s_at(6.8,-30.),reach-.4,.55)
    guard(.2,s_at(-7.4,-27.6),.55)
    for x,d,turn in ((-3.6,-36.75,172.),(-.9,-36.95,180.),(2.1,-36.9,184.),(5.2,-36.2,200.)):
        g = bench(x,d,turn)
        for u in (-.12,.1)[:rng.choice((1,2,2))]:
            seated(g.child(u,-.01,.1),rng,.25,True)
        plots.append((x,d,.4))
    for x,d in ((-1.7,-34.75),(3.7,-34.55)):
        g = on_ground('Tablice',x,d,rng.uniform(-8.,8.),.04)
        for s in (-1,1):
            g.tube((.17*s,0.,0.),(.17*s,0.,.2),.014,'Stal ciemna',n=4)
        g.shape([(-.24,-.05,.18),(.24,-.05,.18),(.24,.07,.27),(-.24,.07,.27),(-.24,-.05,.155),(.24,-.05,.155),(.24,.07,.245),(-.24,.07,.245)],
                [(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],'Biel')
        g.shape([(-.2,-.034,.196),(-.02,-.034,.196),(-.02,.054,.262),(-.2,.054,.262)],[(0,1,2,3)],'Zieleń')
        g.shape([(.02,-.034,.196),(.2,-.034,.196),(.2,.054,.262),(.02,.054,.262)],[(0,1,2,3)],'Błękit')
    g = on_ground('Tablice',1.1,-34.7,0.,.04)
    g.tube((0.,0.,0.),(0.,0.,.27),.03,'Stal ciemna',.022,n=6)
    g.tube((0.,-.09,.3),(0.,.1,.32),.034,'Stal',.045,n=8)
    for x,d,turn in ((-2.6,-34.9,0.),(-2.35,-34.85,20.),(-.4,-34.8,-10.),(.7,-34.95,5.),(2.5,-34.8,0.),(2.75,-34.75,-25.),(4.6,-34.5,10.),(-4.4,-34.9,-15.),(-1.2,-35.6,120.),(3.3,-35.4,240.)):
        person(on_ground('Zwiedzający',x,d,turn+180.*0.,.05),rng,.3)


def strollers(rng):
    """Walkers on every path, some with a dog."""
    f = Frame('Zwiedzający')
    for line,w in trails:
        k = rng.randint(3,12)
        while k < len(line)-1:
            a = rng.uniform(-.6,.6)*w
            for i in range(rng.choice((1,1,2,2,3))):
                x, d = beside(line[k],a)
                x, d = x+.15*i, d+rng.uniform(-.1,.1)
                z = ground(x,d)
                if in_view(x,d,z,0.):
                    person(f.child(x,d,z+.045,degrees(line[k][2])+rng.choice((90.,-90.))+rng.uniform(-20.,20.)),rng,.3 if d < -20. else .27 if d < 25. else .2)
            if rng.random() < .16:
                x, d = beside(line[k],a-.22)
                g = on_ground('Psy',x,d,degrees(line[k][2]),.045)
                mat = rng.choice(('Włosy jasne','Czerń','Biel','Włosy'))
                g.tube((-.07,0.,.09),(.07,0.,.1),.034,mat,.038,n=6)
                g.lump(.11,0.,.14,.035,.026,.03,mat,n=6,bands=2)
                for u in (-.055,.055):
                    for v in (-.022,.022):
                        g.tube((u,v,0.),(u,v,.08),.01,mat,n=3)
            k += rng.randint(14,30)


def street(rng):
    """Ulica Krakowska along the left-hand side, and the car park on the right."""
    f = Frame('Ground cover • Krakowska')
    line = curve([(-25.4,-60.),(-23.8,-44.),(-22.2,-26.),(-21.4,-8.),(-21.,8.),(-20.4,20.),(-19.4,31.5)],.5)
    trails.append((line,1.7))
    ribbon(f,line,-.95,.95,.05,'Asfalt')
    ribbon(f,line,.95,1.5,.075,'Bruk')
    ribbon(f,line,-1.5,-.95,.075,'Bruk')
    for i in range(0,len(line)-2,3):
        ribbon(f,line[i:i+2],-.02,.02,.06,'Biel')
    i = 3
    while i < len(line)-2:
        p, up = line[i], rng.random() < .5
        x, d = beside(p,.48 if up else -.48)
        if in_view(x,d,0.):
            g = Frame('Samochody',x,d,ground(x,d)+.052,degrees(p[2])+(0. if up else 180.))
            coach(g,1.7,'Czerwień') if rng.random() < .12 else car(g,rng.uniform(.8,.92),rng.choice(paints),rng.random() < .16)
        i += rng.randint(3,8)
    for i in range(5,len(line)-3,13):
        x, d = beside(line[i],1.22)
        lantern(x,d,1.15,0.,'Latarnie • Krakowska')
    # The car park on the right-hand rise.
    f = Frame('Ground cover • parking')
    line = curve([(22.6,-26.),(22.2,-18.),(21.8,-10.),(21.6,-4.)],.5)
    trails.append((line,1.7))
    ribbon(f,line,-1.6,1.6,.05,'Asfalt')
    for i,p in enumerate(line[1:-1]):
        for s in (-1,1):
            if i%2 == 0:
                q = curve([beside(p,s*.62),beside(p,s*1.5)],.3)
                ribbon(f,q,-.015,.015,.06,'Biel')
            elif rng.random() < .74:
                x, d = beside(line[i+2] if i+2 < len(line) else p,s*1.08)
                car(Frame('Samochody',x,d,ground(x,d)+.052,degrees(p[2])+90.*s+90.),rng.uniform(.76,.86),rng.choice(paints),rng.random() < .12)


def lamps_and_benches(rng):
    """Lamps and benches along the paths. Few of the lamps are real lights."""
    lit = 0
    for k,(line,w) in enumerate(trails[:10]):
        for i in range(8,len(line)-4,17 if k else 21):
            x, d = beside(line[i],w+.14)
            z = ground(x,d)
            if not in_view(x,d,z,0.) or pool(np.array(x),np.array(d)) < 1.1:
                continue
            seen = abs(lens.see(x,d,z)[0]) < 12.
            lantern(x,d,.7,(15. if d < -20. else 9.) if seen and lit < 24 and i%2 == 0 else 0.)
            lit += seen and i%2 == 0
            if rng.random() < .5:
                x, d = beside(line[i+4],w+.22)
                if free(x,d,.0):
                    g = bench(x,d,degrees(line[i][2])+90.)
                    if rng.random() < .6:
                        seated(g.child(.05,-.01,.1),rng,.23,True)
                    plots.append((x,d,.3))


def low_there(x, d):
    """Trees on the far rim stay low in front of the palace, the cathedral and the main street."""
    return 19. < d < 33. and -9.2 < x < 11.4


def planting(rng):
    """Pines and birches on the rim and in the woods beside it, birches in the pit, bushes on every ledge."""
    woods = 'Crown clusters • las'
    bark = Frame('Las • pnie')
    # Pines that frame the picture in the lower corners.
    for x,d,h in ((-8.1,-41.,3.9),(-6.7,-44.6,3.4),(-10.4,-38.4,3.6),(-9.,-47.6,3.9),(-12.8,-41.6,3.7),(7.9,-39.4,3.7),(9.6,-41.,4.1),(6.9,-46.6,3.5),(9.4,-48.6,3.8),(12.2,-39.6,3.6),
                  (-9.9,-14.6,2.9),(-9.6,-21.,3.2),(-10.2,-28.8,3.1),(11.,-19.4,3.),(11.4,-26.,3.2),(10.4,-5.4,2.6)):
        if free(x,d,-.05):
            pine(on_ground('Las • pnie',x,d),h,rng,woods+' na przedzie',True)
            plots.append((x,d,.45))
    for x,d,h in ((-5.2,-40.6,2.7),(-6.,-38.6,2.4),(5.4,-41.4,2.6),(4.6,-48.2,2.7),(-9.5,-9.4,2.3),(-9.7,-24.4,2.6),(10.9,-11.6,2.5),(9.9,-32.8,2.6),(-7.6,-34.,2.2)):
        if free(x,d,-.05):
            birch(on_ground('Las • pnie',x,d),h,rng,woods+' na przedzie',True)
            plots.append((x,d,.4))
    # The woods, with gaps and thickets.
    stand = []
    def fits(x, d, gap):
        return all((x-a)**2+(d-b)**2 > (.5*(gap+g))**2 for a,b,g in stand)
    tries = 0
    while tries < 12000 and len(stand) < 330:
        tries += 1
        x, d = rng.uniform(-29.,29.), rng.uniform(-56.,31.)
        z = ground(x,d)
        if glab(x,d) > -.9 or not in_view(x,d,z,.6) or not free(x,d,.1):
            continue
        low = low_there(x,d)
        dense = float(needles_at(np.array(x),np.array(d)))
        thick = float(noise(np.array(.21*x),np.array(.21*d),73,2))
        if low and rng.random() > (.45 if d < 25. else .3) or d < -33. and abs(x) < 9.5 or thick < -.22 and rng.random() < .8:
            continue
        gap = 1.3 if low else (1.02 if thick > .1 else 1.45) if dense > .35 else 2.1
        if not fits(x,d,gap):
            continue
        stand.append((x,d,gap))
        f = bark.child(x,d,z)
        if low:
            h = rng.uniform(.7,1.05)
            if rng.random() < .35:
                birch(f,1.15*h,rng,woods+' za krawędzią')
            else:
                broadleaf(f,h,rng,woods+' za krawędzią',3,rng.choice(('Krzew','Brzoza','Krzew')))
        elif rng.random() < .2+.5*(dense < .3):
            birch(f,rng.uniform(1.7,2.8),rng,woods+' • brzozy')
        else:
            pine(f,rng.uniform(1.9,3.5),rng,woods+' • sosny',bare=rng.uniform(.4,.56))
    for _ in range(1500):
        d = rng.uniform(-56.,30.6)
        x = rng.uniform(19.,28.) if rng.random() < .62 else -rng.uniform(21.8,28.5)
        u = abs(lens.see(x,d,0.)[0])
        if not 21.6 < u < (25.6 if x > 0. else 24.8) or not free(x,d,.2) or not fits(x,d,2.1):
            continue
        stand.append((x,d,2.1))
        f = bark.child(x,d,ground(x,d))
        if rng.random() < .55:
            broadleaf(f,rng.uniform(1.5,2.3),rng,woods+' • skraj',3,rng.choice(('Krzew','Krzew','Brzoza')))
        else:
            pine(f,rng.uniform(2.,3.1),rng,woods+' • skraj',bare=.42)
    for _ in range(46):
        x, d = rng.uniform(16.,26.5), rng.uniform(-57.,-26.)
        if in_view(x,d,ground(x,d),4.6) and free(x,d,.12):
            bush(bark.child(x,d,ground(x,d)),rng.uniform(.24,.55),rng,woods+' • podszyt',rng.choice(('Krzew','Krzew','Sosna')))
    for _ in range(300):
        x, d = rng.uniform(-27.,27.), rng.uniform(-54.,30.)
        z = ground(x,d)
        if glab(x,d) < -1.2 and in_view(x,d,z,4.) and free(x,d,.12) and float(needles_at(np.array(x),np.array(d))) > .2:
            bush(bark.child(x,d,z),rng.uniform(.16,.4),rng,woods+' • podszyt',rng.choice(('Krzew','Krzew','Sosna')))
    # Staszic Park and the slope of the castle hill.
    count = 0
    for _ in range(900):
        x, d = rng.uniform(-12.8,11.6), rng.uniform(30.6,45.)
        if count > 64 or not in_park(x,d) or not free(x,d,.18) or not town.plots.fits(x,d,.8,.8,0.) or not fits(x,d,1.05) or x > -2.4 and d < 33.6 and x < 5. and rng.random() < .8:
            continue
        stand.append((x,d,1.05))
        broadleaf(bark.child(x,d,ground(x,d)),rng.uniform(.68,1.) if x < -1. else rng.uniform(.5,.72),rng,'Crown clusters • park',3,rng.choice(('Krzew','Krzew','Brzoza')))
        count += 1
    # Birches and bushes on the floor of the pit, clear of the pool and the theatre.
    for x,d,h in ((-1.6,1.6,1.7),(-.6,2.6,1.5),(6.8,1.8,1.6),(8.6,3.4,1.8),(-6.4,1.4,1.6),(-8.1,-.8,1.8),(3.6,-6.6,1.9),(4.6,-3.8,1.6),(-3.4,-6.4,1.8),(-5.,-10.6,2.),(1.8,-10.8,1.9),(-3.2,-15.8,2.1),(-11.2,17.2,1.5),(11.6,6.4,1.7),(12.4,8.2,1.6)):
        if free(x,d,.1) and glab(x,d) > 1.3:
            birch(on_ground('Las • pnie',x,d),h,rng,'Crown clusters • dno')
            plots.append((x,d,.3))
    for _ in range(230):
        x, d = rng.uniform(-12.,13.), rng.uniform(-20.,20.)
        if glab(x,d) > 1.1 and free(x,d,.12) and pool(np.array(x),np.array(d)) > 1.12 and all(hypot(x-a,d-b) > q+.4 for a,b,_,q,_,_ in baszty):
            bush(on_ground('Las • pnie',x,d),rng.uniform(.14,.3),rng,'Crown clusters • dno')
    # The rim: bushes and small trees that lean over the edge.
    f = Frame('Las • pnie')
    s = 1.
    while s < reach:
        o = rng.uniform(.35,1.05)
        x, d = beside(at_rim(s),lico(s,0.)-o)
        if free(x,d,.02) and in_view(x,d,0.):
            low = low_there(x,d)
            k = rng.random()
            g = f.child(x,d,ground(x,d))
            if k < .3 and not low:
                (pine if k < .17 else birch)(g,rng.uniform(1.5,2.3),rng,'Crown clusters • krawędź')
            elif k < .36 and low:
                birch(g,rng.uniform(.7,1.05),rng,'Crown clusters • krawędź')
            else:
                bush(g,rng.uniform(.16,.34)*(.8 if low else 1.),rng,'Crown clusters • krawędź')
        s += rng.uniform(.55,1.5)
    # Ledges. The deepest ones are taken first.
    picked = []
    def on_crag(p):
        return hypot(p[0]+3.3,p[1]-13.6) < 5.
    for group_,most in (([p for p in polki if on_crag(p)],190),([p for p in polki if not on_crag(p)],330)):
        some = []
        for x,d,z,w in sorted(group_,key=lambda p: -p[3]):
            if len(some) < most and z > dno+.3 and in_view(x,d,z,0.) and all((x-a)**2+(d-b)**2+(z-c)**2 > .16 for a,b,c in some):
                some.append((x,d,z))
        picked += some
    grass = Frame('Crown clusters • półki')
    for i,(x,d,z) in enumerate(picked):
        k = rng.random()
        if k < .34:
            bush(Frame('Las • pnie',x,d,z-.03),rng.uniform(.11,.24),rng,'Crown clusters • półki')
        else:
            first = len(grass.parts.faces)
            for _ in range(4):
                tuft(grass,x+rng.uniform(-.17,.17),d+rng.uniform(-.1,.1),z-.02,rng.uniform(.13,.27),rng.choice(('Łąka','Krzew')),rng)
            grass.finish_crown(first)
    # A crooked pine on top of the rock, two smaller ones on its shoulders, and grass on every tower.
    for (x,d,z,r),h,dx in zip(szczyty,(1.05,.85,.78),(.25,-.3,.35)):
        pine(Frame('Las • pnie',x+dx,d+.1,z-.05),h,rng,'Crown clusters • skała',True,.42)
    for x,d,z,r in szczyty:
        first = len(grass.parts.faces)
        for _ in range(26):
            a, q = rng.uniform(0.,2*pi), r*rng.uniform(.1,1.)
            tuft(grass,x+q*cos(a),d+q*sin(a),z-.1,rng.uniform(.14,.3),rng.choice(('Łąka','Łąka','Krzew')),rng)
        grass.finish_crown(first)
        for _ in range(3):
            a, q = rng.uniform(pi,2*pi), r*rng.uniform(.5,.95)
            bush(Frame('Las • pnie',x+q*cos(a),d+q*sin(a),z-.12),rng.uniform(.13,.26),rng,'Crown clusters • skała')


def meadow(rng):
    """Tufts of dry grass, thyme and flowers, thickest near the viewer, and loose stones."""
    f = Frame('Kadzielnia • głazy')
    grass, bloom = Frame('Crown clusters • trawy'), Frame('Crown clusters • kwiaty')
    def clear(x, d, gap):
        z = ground(x,d)
        return abs(glab(x,d)) > .7 and in_view(x,d,z,0.) and free(x,d,gap) and pool(np.array(x),np.array(d)) > 1.1
    for _ in range(1500):
        d = rng.uniform(-54.,-33.) if rng.random() < .74 else rng.uniform(-33.,24.)
        x = rng.uniform(-24.,24.) if rng.random() < .3 else rng.uniform(-11.,11.)
        if not clear(x,d,.03):
            continue
        patch = float(noise(np.array(.5*x),np.array(.5*d),97,2))
        k = bloom if patch > .24 else grass
        family = rng.choice(('Kwiat żółty','Kwiat różowy','Kwiat różowy','Kwiat biały') if patch < .4 else ('Kwiat różowy','Kwiat różowy','Kwiat biały')) if k is bloom else 'Łąka'
        first = len(k.parts.faces)
        for _ in range(rng.choice((2,3,4))):
            u, v = x+rng.gauss(0.,.17), d+rng.gauss(0.,.17)
            tuft(k,u,v,ground(u,v),rng.uniform(.11,.24) if k is grass else rng.uniform(.07,.13),family,rng,5)
        k.finish_crown(first)
    # Hawthorn, juniper and young pines on the hill.
    for _ in range(300):
        x, d = rng.uniform(-13.,13.), rng.uniform(-55.,-37.)
        if clear(x,d,.25) and float(noise(np.array(.33*x),np.array(.33*d),99,2)) > .02:
            g = on_ground('Las • pnie',x,d)
            if rng.random() < .22:
                crown = g.child(name='Crown clusters • jałowce')
                first, h = len(crown.parts.faces), rng.uniform(.5,.95)
                for k in (0,1):
                    crown.spray(0.,0.,h*(.32+.36*k),h*(.2-.05*k),h*(.2-.05*k),h*.32,'Sosna %d'%rng.choice((2,3)),rng,n=6)
                crown.finish_crown(first)
            else:
                bush(g,rng.uniform(.14,.42),rng,'Crown clusters • na wzgórzu')
            plots.append((x,d,.25))
    for _ in range(330):
        near = rng.random() < .45
        x, d = (rng.uniform(-12.,12.),rng.uniform(-54.,-34.)) if near else (rng.uniform(-13.,14.),rng.uniform(-18.,20.))
        z = ground(x,d)
        if abs(glab(x,d)) < .6 or not in_view(x,d,z,0.) or not free(x,d,.02) or pool(np.array(x),np.array(d)) < 1.05:
            continue
        boulder(f,x,d,rng.uniform(.05,.2)*(1.6 if rng.random() < .08 else 1.),rng)
    # Scree at the foot of the walls and of the rock.
    s = s_at(-8.2,-25.)
    while s < s_at(9.,-26.):
        for _ in range(2):
            x, d = beside(at_rim(s),lico(s,dno)+rng.uniform(.05,1.1))
            if free(x,d,0.) and pool(np.array(x),np.array(d)) > 1.05:
                boulder(f,x,d,rng.uniform(.07,.26),rng)
        s += rng.uniform(.25,.7)
    for a,b,_,r,_,_ in baszty:
        for _ in range(18):
            t, q = rng.uniform(0.,2*pi), r+rng.uniform(-.1,.7)
            x, d = a+q*cos(t), b-q*sin(t)
            if pool(np.array(x),np.array(d)) > 1.02 and free(x,d,0.):
                boulder(f,x,d,rng.uniform(.07,.26),rng)


def night_lights():
    """Floodlights on the rock, the walls and the caves, and the colours of the stage."""
    f = Frame('Światła')
    for at,to,watts,r,tone_ in (
            ((-5.4,7.2,dno+.3),(-3.8,13.4,1.6),190.,.5,'ffd9a0'), ((-1.4,8.6,dno+.3),(-2.6,13.6,2.6),170.,.5,'ffe2b4'), ((.4,11.,dno+.5),(-1.2,14.4,2.6),46.,.4,'ffcf94'),
            ((-9.6,16.2,dno+.3),(-8.6,21.4,-.6),85.,.5,'9fc4ff'), ((-.6,18.4,dno+.3),(-.4,22.4,-.4),75.,.5,'ffc98c'), ((3.6,19.2,dno+.3),(3.8,22.6,-.2),75.,.5,'a9c8ff'),
            ((9.2,18.4,dno+.3),(9.8,21.8,-.2),75.,.5,'ffc98c'), ((-10.4,8.6,dno+.3),(-14.4,10.4,-.4),75.,.5,'ffc98c'), ((11.8,12.6,dno+.3),(15.6,13.,-.2),75.,.5,'a9c8ff'),
            ((-5.6,-12.8,dno+.4),(-9.2,-15.4,.6),44.,.5,'ffd9a0'), ((6.4,-3.2,dno+.4),(9.4,-3.6,.6),50.,.5,'ffd9a0'), ((3.6,-18.4,dno+.4),(4.6,-15.2,.4),40.,.4,'ffcf94')):
        glow(f,'Skały',at,watts,r,tone_,to,dawn=.22,evening=.1,dusk=.7)
    for x,d,z,w,h in groty:
        p = beside(at_rim(s_at(x,d)),lico(s_at(x,d),z)-.35)
        glow(f,'Jaskinia',(*p,z+.1),7.,.15,'ff9d4a',None,dawn=.5,evening=.5,dusk=.9)
    for at,to,watts,tone_ in (((-1.9,32.2,-.9),(-.4,35.4,.2),46.,'ffd08a'), ((1.6,32.,-.9),(1.6,35.2,.3),46.,'ffd08a'), ((4.6,33.6,-.8),(3.4,36.,.2),34.,'ffd08a'),
                              ((3.9,35.,-.8),(5.7,36.4,.5),30.,'ffe0a8'), ((8.4,34.2,-.8),(8.,37.,.3),36.,'ffd08a'), ((4.4,38.8,1.),(5.,41.,2.2),24.,'ffe0a8')):
        glow(f,'Wzgórze Zamkowe',at,watts,.4,tone_,to,dawn=.3,evening=.12,dusk=.75)
    g = teatr.child()
    for x,y,tone_ in ((-1.6,1.2,'ff4f9a'),(0.,1.1,'ffe0b0'),(1.6,1.2,'5b8cff')):
        glow(g,'Scena',(x,y,2.25),26.,.3,tone_,(.4*x,1.9,.3),dawn=.3,evening=.35,dusk=.9)
    for x,y,tone_ in ((-2.6,2.2,'8a6bff'),(2.6,2.2,'ff6fb0'),(0.,3.,'6fb4ff')):
        glow(g,'Membrana od spodu',(x,y,1.5),22.,.4,tone_,(x*.8,.6,3.4),dawn=.25,evening=.2,dusk=.8)
    glow(g,'Widownia',(0.,-3.9,2.7),30.,.5,'ffd7a4',(0.,-3.2,.2),dawn=.3,evening=.2,dusk=.8)
    glow(f,'Szmaragdowe Jezioro',(-6.2,7.8,dno+.9),16.,.4,'7dffd0',(-6.,9.,dno-.1),dawn=.2,evening=.1,dusk=.7)


# --- The castle hill -------------------------------------------------------------------------

def okno(f, u, z, w, h, glass, trim='Kamień', hood=0.):
    """A window on a wall. The origin of f lies on the wall and -d points out of it. (u, z) is the middle of the sill."""
    b = .16*w
    f.box(u,-.004,z+.5*h,w+2*b,.03,h+2*b,trim)
    panel(f,u,-.023,z+.5*h,w,h,glass)
    panel(f,u+.03*w,-.027,z+.5*h,.08*w,h,'Biel')
    panel(f,u,-.031,z+.62*h,w,.05*h,'Biel')
    if hood:
        f.prism([(u-.5*w-1.6*b,z+h+b),(u+.5*w+1.6*b,z+h+b),(u,z+h+b+hood)],-.035,.04,trim)


def on_side(f, x, d, way):
    """The frame of a wall whose outward normal points way radians from the local right."""
    return f.child(x,d,0.,degrees(way)+90.)


def hip(f, a, b, z, h, mat, y=0.):
    """A hipped roof over half sizes a and b, with ridge tiles."""
    r = max(.03,a-.8*b)
    f.shape([(-a,y-b,z),(a,y-b,z),(a,y+b,z),(-a,y+b,z),(-r,y,z+h),(r,y,z+h)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)
    f.tube((-r,y,z+h),(r,y,z+h),.022,'Kamień',n=5)
    for u,v,k in ((-a,y-b,-r),(a,y-b,r)):
        f.tube((u,v,z+.012),(k,y,z+h+.006),.017,'Kamień',n=4)


def palace(f, rng):
    """The bishops' palace of 1637-44: two storeys under a steep hipped roof, a loggia of three arches and four hexagonal towers."""
    W, L, z1, z2, a = 2.05, 1.72, .7, 1.34, .84
    wall, trim, tiles = 'Tynk pałacu', 'Kamień', 'Dach pałacu'
    f.box(0.,0.,-.18,2*W+.1,2*L+.1,.44,trim)
    for x0,x1,low in ((-W,-a,0.),(a,W,0.),(-a,a,z1)):
        f.face([(x0,-L,low),(x1,-L,low),(x1,-L,z2),(x0,-L,z2)],wall)
    f.face([(W,-L,0.),(W,L,0.),(W,L,z2),(W,-L,z2)],wall)
    f.face([(-W,L,0.),(-W,-L,0.),(-W,-L,z2),(-W,L,z2)],wall)
    f.face([(W,L,0.),(-W,L,0.),(-W,L,z2),(W,L,z2)],wall)
    # The loggia.
    pier, n = .11, 8
    w = (2*a-4*pier)/3
    spring = .4
    f.face([(-a,-L+.5,.05),(a,-L+.5,.05),(a,-L+.5,z1),(-a,-L+.5,z1)],'Loggia')
    f.face([(-a,-L-.02,.05),(a,-L-.02,.05),(a,-L+.5,.05),(-a,-L+.5,.05)],trim)
    for i in range(4):
        x = -a+i*(w+pier)
        f.face([(x,-L,0.),(x+pier,-L,0.),(x+pier,-L,z1),(x,-L,z1)],trim)
        f.box(x+.5*pier,-L-.012,spring,pier+.03,.04,.03,trim)
        if i:
            f.face([(x,-L,.05),(x,-L+.14,.05),(x,-L+.14,spring),(x,-L,spring)][::-1],trim)
            c = x-.5*w
            arc = [(c+.5*w*cos(pi*k/n),spring+.5*w*sin(pi*k/n)) for k in range(n+1)]
            for (u,v),(p,q) in zip(arc,arc[1:]):
                f.face([(p,-L,q),(u,-L,v),(u,-L,z1),(p,-L,z1)],wall)
                f.face([(u,-L,v),(p,-L,q),(p,-L+.14,q),(u,-L+.14,v)],trim)
    for c in (-.02,):
        panel(f,c,-L+.494,.27,.24,.42,'Deska')
    for c in (-.5,.5):
        panel(f,c,-L+.494,.34,.2,.3,szyby[5])
    for z,o,h in ((z1+.015,.05,.05),(z2+.01,.09,.07),(z2+.065,.15,.04)):
        f.box(0.,0.,z,2*W+o,2*L+o,h,trim)
    # Windows.
    g = f.child(0.,-L,0.)
    for i,u in enumerate((-1.72,-1.4,-1.08,1.08,1.4,1.72)):
        okno(g,u,.2,.15,.29,pane(rng),trim,.06)
        okno(g,u,z1+.16,.16,.33,pane(rng),trim,.07)
    for u in (-.53,0.,.53):
        okno(g,u,z1+.13,.21,.38,pane(rng,True),trim,.09)
    for u,tone_ in ((-.27,'Czerwień'),(.27,'Błękit')):
        g.box(u,-.012,z1+.36,.1,.03,.14,trim)
        panel(g,u,-.031,z1+.37,.065,.085,tone_)
    for way,x,count in ((0.,W,7),(pi,-W,7)):
        g = on_side(f,x,0.,way)
        for i in range(count):
            u = (i-.5*(count-1))*.43
            okno(g,u,.2,.15,.29,pane(rng),trim,.06)
            okno(g,u,z1+.16,.16,.33,pane(rng),trim,.07)
    # The tall roof with dormers and chimneys.
    A, B, z, h = W+.17, L+.17, z2+.085, 1.36
    hip(f,A,B,z,h,tiles)
    for u,v,k in ((-.75,-1.,.24),(0.,-1.,.24),(.75,-1.,.24)):
        y = -B+B*k
        g = f.child(u,y-.14,z+h*k-.05)
        g.box(0.,.12,.08,.2,.26,.2,wall)
        panel(g,0.,-.014,.09,.1,.12,szyby[3])
        g.prism([(-.14,.17),(.14,.17),(0.,.31)],-.05,.44,tiles)
    for v in (-.62,.1,.72):
        k = .24
        g = on_side(f,A-A*0.-(A-max(.03,A-.8*B))*k+.14,v,0.)
        g.box(0.,.12,z+h*k+.03,.2,.26,.2,wall)
        panel(g,0.,-.014,z+h*k+.04,.1,.12,szyby[1])
        g.prism([(-.14,z+h*k+.12),(.14,z+h*k+.12),(0.,z+h*k+.26)],-.05,.44,tiles)
    for u,v in ((-.62,-.42),(.62,-.42),(-.62,.46),(.62,.46)):
        f.box(u,v,z+h*.86,.17,.24,.62,wall)
        f.box(u,v,z+h*.86+.33,.22,.29,.05,trim)
    # The four towers. Those on the side of the courtyard stand free behind low screen walls.
    for sx in (-1,1):
        for x,y in ((sx*(W+.2),-L-.1),(sx*(W+.62),L+.3)):
            g = f.child(x,y,0.)
            r = .42
            rows_ = [(-.4,.46),(.06,.46),(.06,r),(.68,r),(.68,.455),(.74,.455),(.74,r),(1.34,r),(1.34,.455),(1.4,.455),(1.4,r),(1.94,r),(1.94,.47),(2.03,.5),(2.06,.5)]
            lathe(g,rows_,wall,6)
            for z0 in (.71,1.37,1.99):
                lathe(g,[(z0-.035,.462),(z0+.035,.462)],trim,6)
            lathe(g,[(2.06,.53),(2.14,.4),(2.42,.27),(3.,.028),(3.04,.012)],tiles,6)
            g.lump(0.,0.,3.07,.04,.04,.045,'Złoto',n=6,bands=2)
            g.tube((0.,0.,3.05),(0.,0.,3.36),.009,'Stal ciemna',.004,n=4)
            for k in range(6):
                side = on_side(g,r*cos(pi/6)*cos(k*pi/3),r*cos(pi/6)*sin(k*pi/3),k*pi/3)
                for z0,h0 in ((.22,.27),(.88,.31),(1.5,.28)):
                    okno(side,0.,z0,.13,h0,pane(rng),trim)
        f.box(sx*(W+.18),L+.16,.4,.5,.1,1.,wall)
        f.box(sx*(W+.18),L+.16,.92,.56,.15,.05,tiles)


def garden(f, rng):
    """The Italian garden on its terrace, with clipped hedges, a fountain, a wall and the little round tower."""
    f.box(0.,-3.6,-.34,5.2,3.4,.6,'Kamień muru')
    f.box(0.,-3.6,-.028,5.06,3.26,.04,'Bruk')
    for sx in (-1,1):
        for y in (-2.82,-4.38):
            x = 1.27*sx
            f.box(x,y,.01,2.1,1.22,.05,'Trawnik')
            for u,v,w,l in ((0.,-.56,2.06,.08),(0.,.56,2.06,.08),(-.99,0.,.08,1.04),(.99,0.,.08,1.04)):
                f.box(x+u,y+v,.09,w,l,.13,'Żywopłot')
            for k in range(4):
                f.box(x+(-.6+.4*k),y,.055,.22,.62,.05,('Czerwień','Żółty','Róż','Biel')[(k+(sx > 0)) % 4])
            for u in (-.86,.86):
                lathe(f.child(x+u,y-.4*sx,.03),[(0.,.09),(.12,.1),(.4,.012)],'Żywopłot',6)
    lathe(f.child(0.,-3.6,0.),[(-.01,.34),(.1,.34),(.1,.29),(.075,.29)],'Kamień',12)
    lathe(f.child(0.,-3.6,0.),[(.08,.05),(.24,.03),(.26,.14),(.28,.14)],'Kamień',8)
    for k,(a,b) in enumerate((((-2.55,-5.25),(2.55,-5.25)),((2.55,-5.2),(2.55,-2.)),((-2.55,-5.2),(-2.55,-2.)))):
        m = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        w = .006*(k > 0)
        f.box(*m,.1-w,abs(a[0]-b[0])+.1-2*w,abs(a[1]-b[1])+.1,.24,'Kamień muru')
        f.box(*m,.235-w,abs(a[0]-b[0])+.16-2*w,abs(a[1]-b[1])+.13,.035,'Dach pałacu')
    g = f.child(2.6,-5.3,0.)
    lathe(g,[(-.7,.36),(.82,.33)],'Kamień muru',10)
    lathe(g,[(.8,.4),(1.3,.015)],'Dach pałacu',10)
    for _ in range(9):
        person(f.child(rng.uniform(-2.3,2.3),rng.choice((-3.6,-2.05))+rng.uniform(-.08,.08),-.006,rng.uniform(0.,360.),name='Zwiedzający w ogrodzie'),rng,.2)


def helm(g, z, r, h, mat, cap='Złoto', n=8):
    """A baroque helmet with its lantern."""
    lathe(g,[(z,1.12*r),(z+.03*h,1.12*r),(z+.1*h,.98*r),(z+.2*h,.94*r),(z+.32*h,.72*r),(z+.4*h,.42*r),(z+.44*h,.34*r)],mat,n)
    lathe(g,[(z+.44*h,.3*r),(z+.62*h,.3*r)],'Tynk katedry',n)
    for k in range(n):
        a = 2*pi*(k+1)/n
        side = on_side(g,.3*r*cos(pi/n)*cos(a),.3*r*cos(pi/n)*sin(a),a)
        panel(side,0.,-.004,z+.53*h,.12*r,.13*h,szyby[3])
    lathe(g,[(z+.61*h,.42*r),(z+.64*h,.42*r),(z+.7*h,.36*r),(z+.77*h,.14*r),(z+.85*h,.05*r),(z+h,.012)],mat,n)
    g.lump(0.,0.,z+h,.035,.035,.04,cap,n=6,bands=2)
    g.box(0.,0.,z+h+.13,.018,.018,.2,cap)
    g.box(0.,0.,z+h+.16,.1,.018,.018,cap)


def cathedral(f, rng):
    """The cathedral of the Assumption: a neo-baroque front of three axes, a high nave between lower aisles and a slender ridge turret."""
    wall, trim, copper = 'Tynk katedry', 'Kamień', 'Miedź'
    n, w, W, y0, y1 = .62, 1.12, 1.22, -2.1, 1.75       # nave, half width with aisles
    e, r, low = 1.36, 2.18, .78
    f.box(0.,.5*(y0+y1),-.2,2*W+.12,y1-y0+.1,.5,trim)
    # Aisles with lean-to roofs, the nave above them.
    for s in (-1,1):
        x = s*W
        f.face([(x,y0,0.),(x,y1,0.),(x,y1,low),(x,y0,low)][::s],wall)
        f.face([(s*(W+.07),y0+.02,low-.03),(s*(W+.07),y1+.05,low-.03),(s*n,y1+.05,low+.27),(s*n,y0+.02,low+.27)][::s],copper)
        f.face([(s*n,y0,low+.2),(s*n,y1,low+.2),(s*n,y1,e),(s*n,y0,e)][::s],wall)
        f.box(s*(W+.02),.5*(y0+y1),low-.05,.08,y1-y0,.05,trim)
        f.box(s*(n+.03),.5*(y0+y1),e-.03,.09,y1-y0,.06,trim)
        g = on_side(f,x,.5*(y0+y1),0. if s > 0 else pi)
        h = on_side(f,s*n,.5*(y0+y1),0. if s > 0 else pi)
        for i in range(6):
            u = (i-2.5)*.6
            okno(g,u,.2,.2,.38,pane(rng,True),trim)
            okno(h,u,low+.36,.17,.2,pane(rng),trim)
            g.box(u+.3,-.03,.36,.1,.1,.72,trim)
        # A chapel with a small cupola.
        c = f.child(s*(W+.3),.55,0.)
        c.box(0.,0.,.34,.66,.86,.86,wall)
        c.box(0.,0.,.79,.74,.94,.05,trim)
        lathe(c,[(.8,.3),(.92,.3),(1.02,.26),(1.12,.15),(1.17,.05),(1.3,.012)],copper,8)
        okno(on_side(c,s*.33,0.,0. if s > 0 else pi),0.,.2,.2,.36,szyby[5],trim)
    a, b = n+.1, .06
    f.shape([(-a,y0+b,e),(a,y0+b,e),(0.,y0+b,r),(-a,y1,e),(a,y1,e),(0.,y1,r)],[(0,2,5,3),(1,4,5,2)],copper)
    f.face([(a,y1,e-.02),(-a,y1,e-.02),(0.,y1,r-.02)],wall)
    f.tube((0.,y0,r),(0.,y1,r),.024,copper,n=5)
    # The choir.
    c = f.child(0.,y1-.02,0.)
    lathe(c,[(-.4,.62),(1.12,.62)],wall,10)
    lathe(c,[(1.1,.7),(1.62,.1),(1.66,.02)],copper,10)
    for k in (-1,0,1,2):
        q = pi*(.1+.2*k)
        okno(on_side(c,.62*cos(pi/10)*cos(q),.62*cos(pi/10)*sin(q),q),0.,.36,.15,.46,szyby[5],trim)
    # Ridge turret.
    c = f.child(0.,.35,0.)
    lathe(c,[(r-.18,.15),(r+.2,.13)],wall,8)
    lathe(c,[(r+.2,.18),(r+.3,.15),(r+.42,.06),(r+.5,.06),(r+.56,.075),(r+.8,.008)],copper,8)
    c.box(0.,0.,r+.88,.014,.014,.16,'Złoto')
    # The west front.
    g = f.child(0.,y0,0.)
    g.box(0.,-.05,.4,2*W+.1,.12,1.2,wall)
    g.box(0.,-.043,1.19,2*n+.34,.12,.5,wall)
    for z,k in ((1.,2*W+.2),(1.45,2*n+.46)):
        g.box(0.,-.07,z,k,.2,.05,trim)
    g.prism([(-n-.19,1.475),(n+.19,1.475),(0.,2.3)],-.1,.13,wall)
    for s in (-1,1):
        g.beam((s*(n+.24),-.05,1.475),(0.,-.05,2.36),.05,.2,trim)
        # Scrolls link the two storeys.
        g.prism([(s*(n+.17),1.03),(s*(W+.02),1.03),(s*(W-.16),1.14),(s*(n+.26),1.24),(s*(n+.17),1.42)][::s],-.09,.09,trim)
        for x in (.36,.74,W-.02):
            g.box(s*x,-.125,.5,.09,.05,.98,trim)
        g.box(s*.36,-.125,1.23,.08,.05,.42,trim)
        g.box(s*(n+.1),-.125,1.23,.08,.05,.42,trim)
        okno(g.child(0.,-.11,0.),s*.55,.34,.16,.36,szyby[4],trim)
        g.lump(s*(W-.02),-.06,1.09,.05,.05,.07,trim,n=6,bands=2)
    q = g.child(0.,-.11,0.)
    q.box(0.,-.01,.27,.36,.06,.56,trim)
    panel(q,0.,-.044,.24,.23,.46,'Drewno')
    q.prism([(-.24,.55),(.24,.55),(0.,.7)],-.06,.08,trim)
    okno(q,0.,1.13,.24,.26,szyby[5],trim)
    q.lump(0.,-.01,1.72,.13,.03,.13,'Złoto',n=10,bands=2)
    for i in range(3):
        g.box(0.,-.2-.07*i,.03-.035*i,.8+.14*i,.14,.05,'Bruk')
    g.box(0.,-.05,2.52,.022,.022,.3,'Złoto')
    g.box(0.,-.05,2.57,.13,.022,.022,'Złoto')


def bell_tower(f, rng):
    """The free-standing bell tower: three storeys, a clock and a baroque helmet."""
    w = .9
    f.box(0.,0.,-.15,w+.16,w+.16,.6,'Kamień')
    z = .1
    for k,h in enumerate((.74,.72,.78)):
        u = w-.05*k
        f.box(0.,0.,z+.5*h,u,u,h,'Tynk katedry')
        f.box(0.,0.,z+h,u+.12,u+.12,.06,'Kamień')
        for sx in (-1,1):
            for sy in (-1,1):
                f.box(sx*(.5*u-.06),sy*(.5*u-.06),z+.5*h,.15,.15,h-.02,'Kamień')
        for s in range(4):
            a = s*pi/2
            g = on_side(f,.5*u*cos(a),.5*u*sin(a),a)
            okno(g,0.,z+.17,.2 if k < 2 else .26,.36 if k < 2 else .42,szyby[1] if k < 2 else 'Czerń','Kamień',.08)
        z += h
    for s in range(4):
        a = s*pi/2
        g = on_side(f,.5*(w-.1)*cos(a),.5*(w-.1)*sin(a),a)
        g.lump(0.,-.02,z+.12,.13,.03,.13,'Biel',n=12,bands=2)
        g.box(0.,-.052,z+.155,.014,.008,.08,'Czerń')
        g.box(.024,-.052,z+.118,.06,.008,.014,'Czerń')
    f.box(0.,0.,z+.13,w-.12,w-.12,.24,'Tynk katedry')
    g = f.child(0.,0.,0.)
    lathe(g,[(z+.24,.62),(z+.29,.62)],'Kamień',8)
    helm(g,z+.29,.52,1.25,'Miedź')


# --- The town --------------------------------------------------------------------------------

def cathedral_square(rng):
    """The paved square along the southern flank, with lime trees, a statue on a column and people."""
    f = Frame('Plac Najświętszej Maryi Panny',*plac_at,town.ground(*plac_at)+.02,-53.)
    f.box(0.,0.,-.17,2.5,4.7,.4,'Kamień muru')
    f.box(0.,0.,.035,2.4,4.6,.03,'Bruk')
    lathe(f.child(.1,-.2,.05),[(0.,.24),(.06,.24),(.06,.17),(.2,.17),(.2,.075),(.86,.06),(.86,.1),(.9,.1)],'Kamień',8)
    f.tube((.1,-.2,.95),(.1,-.2,1.14),.05,'Złoto',.034,n=6)
    f.lump(.1,-.2,1.17,.03,.03,.035,'Złoto',n=6,bands=2)
    for i,(u,v) in enumerate(((-.9,-1.9),(-.9,-.9),(.95,-1.5),(-.9,1.2),(.95,1.),(-.9,2.),(.95,1.9))):
        broadleaf(f.child(u,v,.05,name='Las • pnie'),rng.uniform(.62,.78),rng,'Crown clusters • miasto',3,'Krzew')
    for _ in range(16):
        person(f.child(rng.uniform(-.6,1.),rng.uniform(-2.1,2.1),.05,rng.uniform(0.,360.),name='Zwiedzający'),rng,.19)
    town.reserve(*plac_at,2.9,5.2,radians(-53.))


def saucer(f, rng):
    """The bus station of 1984: a white saucer with a ring of windows over a round hall, and canopies for the coaches round it."""
    lathe(f,[(-.5,2.45),(.02,2.45)],'Beton jasny',36)
    lathe(f,[(.02,1.12),(.62,1.12)],szyby[4],24)
    for i in range(24):
        a = 2*pi*i/24
        f.box(1.13*cos(a),1.13*sin(a),.32,.04,.04,.6,'Biel')
    # The ring canopy on its columns.
    n = 36
    ring_ = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rows_ = ((1.5,.5),(2.2,.56),(2.26,.6),(2.2,.64),(1.5,.6))
    f.shape([(r*u,r*v,z) for r,z in rows_ for u,v in ring_],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(4) for i in range(n)],'Biel')
    for i in range(18):
        a = 2*pi*(i+.5)/18
        f.tube((1.95*cos(a),1.95*sin(a),0.),(1.95*cos(a),1.95*sin(a),.54),.028,'Biel',n=5)
    # The saucer itself.
    lathe(f,[(.6,1.16),(.72,1.2),(.98,1.62),(1.06,1.7),(1.1,1.7)],'Biel',n,lid=False)
    lathe(f,[(1.1,1.63),(1.42,1.63)],'Okna spodka',n,lid=False)
    for i in range(n):
        a = 2*pi*(i+.5)/n
        f.box(1.64*cos(a),1.64*sin(a),1.26,.035,.035,.32,'Biel')
    lathe(f,[(1.42,1.7),(1.45,1.74),(1.5,1.74),(1.58,1.58),(1.74,1.08),(1.82,.56),(1.84,.5)],'Biel',n)
    lathe(f,[(1.84,.44),(2.,.44)],szyby[3],16)
    lathe(f,[(2.,.52),(2.05,.52),(2.14,.3),(2.18,.05)],'Biel',16)
    for i in range(18):
        a = 2*pi*i/18
        u, v = cos(a), sin(a)
        f.line([(1.58*u,1.58*v,1.595),(1.08*u,1.08*v,1.755),(.56*u,.56*v,1.835)],.016,'Stal',n=4)
    f.tube((0.,0.,2.18),(0.,0.,2.83),.014,'Stal',.006,n=5)
    for a,paint in ((-.5,'Czerwień'),(-1.05,'Błękit'),(-1.6,'Biel'),(-2.2,'Żółty'),(-2.8,'Zieleń')):
        coach(f.child(2.95*cos(a),2.95*sin(a),.02,degrees(a)+100.,name='Autobusy'),1.05,paint)


def main_street():
    """The yellow and pink fronts of ulica Sienkiewicza, seen over the trees of the town park."""
    f = Frame('Sienkiewicza')
    rng = Random(9)
    x, d = -8.3, 48.7
    for i in range(24):
        w = rng.choice((.8,.95,1.,1.15))
        if x > 11.:
            break
        xm = x+.5*w
        dd = d+.09*(xm+1.)*.35
        z = town.ground(xm,dd)
        g = f.child(xm,dd,z,3.)
        floors = rng.choice((3,3,3,4,2))
        h = .14+.36*floors
        tone_ = 'Front %d'%((i*5+rng.randint(0,2))%12)
        g.box(0.,.5,.5*h-.1,w,1.,h+.2,tone_)
        g.box(0.,-.012,.17,w-.01,.03,.3,('Kamień','Beton jasny')[i%2])
        bays = max(3,round(w/.24))
        for j in range(floors):
            for k in range(bays):
                u = (k-.5*(bays-1))*w/bays
                if j == 0:
                    panel(g,u,-.031,.18,.72*w/bays,.25,szyby[rng.choice((3,4,5,5))])
                else:
                    b = g.child(u,-.004,.14+.36*j)
                    panel(b,0.,-.004,.16,.14,.25,'Biel')
                    panel(b,.004,-.008,.16,.1,.21,pane(rng))
        for k in range(1,floors):
            g.box(0.,-.012,.115+.36*k,w-.02,.035,.022,'Biel')
        g.box(0.,-.03,h+.012,w+.02,.1,.05,'Biel')
        roof_ = ('Dachówka','Blacha','Dachówka','Blacha')[i%4]
        r = .34+.05*(i%3)
        g.shape([(-.5*w-.01,-.07,h+.035),(.5*w+.01,-.07,h+.035),(.5*w+.01,.5,h+r),(-.5*w-.01,.5,h+r),(.5*w+.01,1.05,h+.035),(-.5*w-.01,1.05,h+.035)],[(0,1,2,3),(3,2,4,5)],roof_)
        for s in (-1,1):
            g.face([(s*.5*w,0.,h),(s*.5*w,1.,h),(s*.5*w,.5,h+r-.02)][::s],tone_)
        if i%3 == 1:
            # A shaped gable in the middle of the front.
            g.prism([(-.3*w,h+.03),(.3*w,h+.03),(.3*w,h+.16),(.17*w,h+.2),(0.,h+.4),(-.17*w,h+.2),(-.3*w,h+.16)],-.045,.09,tone_)
            panel(g,0.,-.05,h+.17,.09,.12,szyby[3])
        if i%2 == 0:
            g.box(.28*w,.62,h+r+.02,.09,.14,.26,'Cegła')
        x += w+(.02 if i%5 else .32)
    town.reserve(1.6,49.3,20.,2.2,radians(1.8))


def city(rng):
    g = town.ground
    f = Frame('Pałac Biskupów Krakowskich',*palace_at,g(*palace_at)+.14,-35.)
    palace(f,rng)
    garden(f.child(name='Ogród włoski'),rng)
    town.reserve(palace_at[0]-.7,palace_at[1]-1.1,7.4,8.2,radians(-35.))
    f = Frame('Katedra',*katedra_at,g(*katedra_at)+.14,-53.)
    cathedral(f,rng)
    town.reserve(*katedra_at,3.8,5.2,radians(-53.))
    cathedral_square(rng)
    f = Frame('Dzwonnica',*dzwonnica_at,g(*dzwonnica_at)+.06,-35.)
    bell_tower(f,rng)
    town.reserve(*dzwonnica_at,1.4,1.4,radians(-35.))
    f = Frame('Dworzec autobusowy',*dworzec_at,g(*dworzec_at)+.05,0.)
    saucer(f,rng)
    town.reserve(*dworzec_at,7.2,7.2)
    main_street()
    town.put(bd.church(2.5,0,wall='cream',trim='stone',roof='redtile',cap='copper',head='onion',crossing='turret'),11.9,40.2,-.85,name='Kościół Świętej Trójcy',flood=.3)
    town.put(bd.church(4.1,2,wall='cream',trim='stone',roof='redtile',cap='copper',head='needle'),-15.6,50.5,-.5,name='Kościół Świętego Krzyża',flood=.3)
    town.put(bd.church(3.,1,wall='cream',trim='stone',roof='redtile',cap='copper',head='helm'),18.4,49.,-.7,name='Kościół Świętego Wojciecha',flood=.3)
    town.put(bd.tower(3.1,.62,wall='redbrick',trim='stone',head='tent',cap='slate',share=.74,storeys=4,clock=False,top=1.5,sides=16),12.6,57.5,name='Wieża ciśnień',flood=.2)
    # The Bernardine monastery on Karczówka.
    k = -19.5, 64.
    town.put(bd.church(3.1,1,wall='cream',trim='stone',roof='redtile',cap='copper',head='helm',nave=1.05,slim=1.1),*k,-.95,name='Karczówka',flood=.4)
    f = Frame('Karczówka • klasztor',k[0]+1.9,k[1]+.9,g(k[0]+1.9,k[1]+.9)-.1,-40.)
    for x,y,w,l in ((0.,0.,2.6,.8),(1.,1.2,.8,1.8)):
        f.box(x,y,.35,w,l,.9,'Tynk katedry')
        a, b = .5*w+.06, .5*l+.06
        q = max(.03,a-.8*b) if a > b else 0.
        if a > b:
            f.shape([(x-a,y-b,.8),(x+a,y-b,.8),(x+a,y+b,.8),(x-a,y+b,.8),(x-q,y,1.2),(x+q,y,1.2)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Dachówka')
        else:
            q = max(.03,b-.8*a)
            f.shape([(x-a,y-b,.8),(x+a,y-b,.8),(x+a,y+b,.8),(x-a,y+b,.8),(x,y-q,1.2),(x,y+q,1.2)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],'Dachówka')
        for i in range(max(2,round(w/.26))):
            panel(f,x-.5*w+.16+.26*i,y-.5*l-.004,.52,.1,.2,szyby[i%4])
    town.reserve(k[0]+.8,k[1]+.6,7.4,5.4,radians(-40.))
    def where(x, d):
        return d > 30.8 and not in_park(x,d)
    def kinds(x, d):
        wild = float(bd._noise(np.array([.13*x]),np.array([.16*d]),61)[0])
        if hypot((x+19.5)/7.4,(d-64.)/7.) < 1.:
            return 'copse'
        if d > 84.:
            return 'field' if wild < .62 else 'copse' if wild < .7 else 'village'
        if d > 53. and (wild > .56 or 13. < x < 22. and d > 64.):
            return 'estate'
        if d > 62.:
            return 'villas' if wild > .3 or d < 74. else 'field'
        return 'old' if 5. < x < 16. and d < 45. else 'quarter'
    town.fill(kinds,walls=('f4e8cf','f1d79a','ecc3ae','f6f0e2','dfc9a4','e8dcc4','d9d6cb','efcfa0'),roofs=('b0563a','9a4f33','a2624a','8c7f78','77706e'),
              roof=('gable','gable','hip','flat'),floors=(3,3,4,4,5),where=where,lamps=5,lit=.34,leafy=.52,parks=.03,slabs=(5,5,8,11),trees=('44623f','547347','6b8650','3a5540'),pines=.12)
    town.stats()


def ridges():
    """The Holy Cross Mountains: wooded ridges one behind the other, Łysica and Łysa Góra on the right."""
    far = bd.hills('Łysogóry',[(-31.,.5),(-20.,.7),(-12.,.82),(-7.,.86),(-4.,1.02),(-1.6,1.16),(.8,1.44),(2.6,1.74),(4.2,1.94),(5.2,1.74),(6.2,1.12),(6.9,.98),(7.6,1.3),(8.4,1.72),(9.6,1.6),(12.,1.3),(16.,1.05),(22.,.7),(31.,.5)],
                   178.,skyline,haze=.64,woods=('48665a','66806a'),detail=.5,seed=3)
    mid = bd.hills('Pasmo Masłowskie',[(-31.,1.05),(-25.,1.3),(-20.,.95),(-15.,1.25),(-11.,.95),(-8.,.7),(-5.4,.62),(-3.,.82),(-.6,1.06),(1.8,1.),(4.,.82),(6.5,1.02),(9.,1.24),(13.,1.4),(18.,1.15),(24.,1.5),(31.,1.1)],
                   156.,skyline,haze=.42,woods=('3d5d49','5f7b50'),detail=.5,seed=8,lights=(20,-22.,22.))
    bd.hills('Wiśniówka',[(-31.,.8),(-25.,.62),(-19.,.8),(-13.,.55),(-9.,.46),(-5.,.44),(-1.,.62),(3.,.8),(7.,.6),(11.,.78),(16.,.95),(22.,.7),(31.,.95)],
             134.,skyline,haze=.24,woods=('34523c','55703f'),detail=.54,seed=14,lights=(26,-22.,22.))
    # The mast and the abbey on Łysa Góra.
    k = lens.scale(178.)
    x, d, z = far.crest(8.45)
    bd.put(bd.tv_tower(1.45/k,tone='e6e2da',pods=2,pod=.55,wide=.8),'Święty Krzyż • maszt',x,d,z-.1,haze=.46,paint=True)
    x, d, z = far.crest(7.95)
    bd.put(bd.church(.62/k,1,wall='cream',roof='redtile',cap='copper',head='helm',nave=1.),'Święty Krzyż • klasztor',x,d,z-.12,1.,haze=.5,paint=True)
    for i,(u,h) in enumerate(((-4.7,.98),(-3.6,.86),(-2.6,.94),(1.5,.9),(2.5,.8),(13.4,1.),(14.8,.9),(-13.,1.),(-14.4,.92))):
        bd.put(bd.turbine(h/lens.scale(156.),angle=.4+.7*i),f'Wiatraki {i}',*mid.crest(u),.15*i-.3,haze=.26,paint=True)


# ---------------------------------------------------------------------------------------------

rng = Random(1637)
group('09  •  Horyzont')
ridges()
group('10  •  Kadzielnia')
lands()
walls()
crag()
lake(rng)
theatre(rng)
walks()
lookout(rng)
street(rng)
deck(-13.4,8.4,1.5,1.2,60.,rng=rng)
deck(8.2,23.4,1.7,1.2,6.,rng=rng)
deck(-3.4,23.9,1.3,1.,-4.,people=3,rng=rng)
deck(10.3,-1.4,1.7,1.2,-70.,rng=rng)
staircase()
pillar(rng,rope_course(rng))
onlookers(rng)
guard(s_at(-13.8,14.),s_at(-9.4,20.3),.5)
guard(s_at(-7.6,20.7),s_at(13.6,18.4),.5)
guard(s_at(15.4,12.),s_at(9.4,-9.),.55)
guard(s_at(-8.6,-20.),s_at(-8.8,-2.4),.55)
for a in ((-3.3,-41.2,2.6,1.3,-12.),(4.6,-45.4,2.2,1.2,22.),(-.2,-50.4,2.8,1.4,8.),(10.4,-36.8,2.2,1.1,30.),(-12.8,-31.,2.,1.2,-30.),(17.4,-3.4,2.6,1.2,70.),(18.6,10.,2.8,1.3,80.),
          (-6.6,-48.4,1.8,1.,-25.),(7.4,-50.6,2.,1.1,30.),(-14.4,-46.,2.4,1.2,10.),(14.6,-49.,2.4,1.2,-14.),(-2.6,-9.6,1.8,1.1,20.),(3.2,-15.6,1.6,1.,-30.),(5.4,3.4,1.5,.9,14.),(-7.2,-3.,1.6,.9,-20.)):
    outcrop(rng,*a)
lamps_and_benches(rng)
strollers(rng)
group('11  •  Kielce')
city(rng)
planting(rng)
meadow(rng)
night_lights()
haze(['Tynk pałacu','Tynk katedry','Kamień','Kamień muru','Loggia','Dach pałacu','Miedź','Dachówka','Blacha','Cegła','Żywopłot','Złoto','Okna spodka',*('Front %d'%i for i in range(12)),
      *szyby,'Biel','Beton jasny','Bruk','Trawnik','Stal'],27.,112.,.34)
finish()
