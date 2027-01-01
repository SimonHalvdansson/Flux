"""Linköping. The Berg locks on the Göta Canal from above the upper basin, looking down the flight to Lake Roxen and the city.

The camera looks along a bearing of about 112 degrees, the flight of seven locks runs along 124: x points south-south-west, d down to
the lake. A building that points east is turned 22 degrees to the left of the view, so churches show their west front. The evening sun
belongs on the right.

Drawn from memory, without photographs or a map. The city really lies ten kilometres away on a bearing of about 149 degrees, just
outside the picture, and is pulled in. Vreta Abbey stands some 700 metres behind the viewer (225 degrees) and is
left out. The café, the boathouses, the bridge, the farms, the headland on the left and the shape of the shore are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 16.5, 1.6
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_details import festoon
from civic import lathe, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

dice, lens = Random(1832), bd.Lens()
EAST = radians(22.)                                 # the turn of a church, its choir points east
TURN, STEP, FALL = radians(12.), 7., .58            # the flight: its turn to the right, the length of a lock and its drop
GATE, WIDE, EDGE = (-6.89,-35.93), 1.35, 2.9                  # the top gate, half the clear width of a chamber, and where its terrace ends
ROXEN = -2.2                                        # the lake
KANAL = ROXEN+7*FALL                                # the upper reach
RIM = [ROXEN+(7-k)*FALL+.2 for k in range(7)]       # the coping of each chamber
POOL = [KANAL]+[ROXEN+(7-k)*FALL-.1 for k in range(1,6)]+[ROXEN]     # the water in it. The gates at both ends stand open

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Falu','a23c2a','7c2b1f'), ('Falu ljus','b54a32','8b3324'), ('Vit','f7f4ea','dfd9ca'), ('Puts vit','f1ecdf','d6cdba'), ('Puts gul','ecd08f','cdaa68'),
        ('Ockra','d9a24e','b57f36'), ('Grus','dccaa4','c0aa82'), ('Plank','b39a74','8a7252'), ('Trä','94714c','694c33'),
        ('Asfalt','8b8984','74726e'), ('Sten','bdb6a7','958d7e')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Slussmur','bcb4a3','8f8778'), ('Stödmur','c9bfaa','a0967f'), ('Domkyrka','cfc6b4','a79d89')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.4,2.6,3.),.014)),course=.145)
city_paving(surface('Krönsten','dcd6c8',.72,texture=('bfb7a6',(2.2,2.4,2.8),.01)),.9,.62,-TURN)
for name,tone,shade in (('Tegel','b4553a','843d29'), ('Tegel mörk','8d4a39','653328')):
    city_pantiles(name,tone,shade,rib=.12,course=.09)
for name,tone,rough,metal in (
        ('Port','2a2f33',.5,.2), ('Järn','2f3639',.45,.35), ('Plåt','4a4d52',.45,.3), ('Stål','a3adb1',.4,.35), ('Koppar','6fae9b',.5,.2), ('Koppartak','7fa595',.6,.1), ('Kopparfals','a3c4b4',.6,.1), ('Guld','f0bd55',.3,.7),
        ('Alger','5d5f45',.7,0.), ('Lack vit','fbfaf5',.35,.03), ('Lack blå','2c5a90',.4,.05), ('Lack röd','b23a2e',.4,.05), ('Lack grön','2f6f5a',.4,.05),
        ('Lack gul','e8b83e',.4,.05), ('Mahogny','8b4b2b',.35,.05), ('Gummi','26282b',.8,0.), ('Segel','fbf8f0',.7,0.), ('Duk vit','fbf6ea',.7,0.),
        ('Duk röd','cc4a3c',.7,0.), ('Duk blå','4f82b4',.7,0.), ('Duk gul','efc04c',.7,0.), ('Duk rosa','ec9fae',.7,0.), ('Flagg blå','1f63a8',.7,0.),
        ('Flagg gul','fecb1f',.7,0.), ('Mörk','2c2a2b',.9,0.), ('Näver','ece7dc',.7,0.)):
    surface(name,tone,rough,metal)


def glow(name, tone, glass=None, **power):
    """A surface that shines by itself, with a strength for each time of day. glass is its colour without the light."""
    mat = surface(name,tone,.6 if glass is None else .3,0,None,1.)
    if glass:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glass)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',power[m],f)


glow('Fönster','ffb765','5b6a70',day=.03,evening=.34,dusk=.75,night=.8,dawn=.3)
glow('Lykta','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
glow('Ljus röd','ff5a45','c0392b',day=.3,evening=1.2,dusk=2.4,night=3.,dawn=1.2)
glow('Ljus grön','52e08a','2f9e62',day=.3,evening=1.2,dusk=2.4,night=3.,dawn=1.2)
PANES = ('cool','smoke','Fönster','cool','smoke','cool','Fönster','smoke','cool','Fönster')
CLOTHES = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HAIR = ('49342a','322a23','c9a279','dcc08a')
flags, lights = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Part(city_parts):
    """Local axes inside a shared mesh: u to the right along the front, v away from it, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.turn = turn+(into.turn if isinstance(into,Part) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def spot(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.spot(*p) if isinstance(self.into,Part) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Line:
    """A smooth line through (x, d) points. Shores and quays have the land on its left."""
    def __init__(self, points, step=.5):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.long = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def near(self, x, d):
        """How far along the line it passes closest to a point."""
        return float(self.s[np.hypot(self.p[:,0]-x,self.p[:,1]-d).argmin()])

    def way(self, s0=0., s1=None, step=.6):
        """Points for ribbon()."""
        s1 = self.long if s1 is None else s1
        return [self.at(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/step)))]

    def ab(self, x, d):
        """The distance from the line, positive on its left."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            far = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = far.argmin(1), np.arange(len(part))
            out.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


def ribbon(p, way, o0, o1, m, level, z=.02, n=1, rock=0., line=None):
    """A strip between two offsets to the left of a line, laid over level(x, d). rock is the depth of its edges.

    With line, the strip narrows on the inside of a bend that is too tight for it.
    """
    def out(x, d, a, o):
        while line and o > .1 and line.ab(x-sin(a)*o,d+cos(a)*o) < o-.02:
            o -= .04
        return x-sin(a)*o, d+cos(a)*o
    os_ = [o0+(o1-o0)*i/n for i in range(n+1)]
    for (x,d,a),(X,D,A) in zip(way,way[1:]):
        rows = [[(q,r,float(level(q,r))+z) for q,r in (out(x,d,a,o),out(X,D,A,o))] for o in os_]
        for (e,f),(g,h) in zip(rows,rows[1:]):
            p.face([e,f,h,g],m)
        for (e,f),k in ((rows[0],1),(rows[-1],-1)) if rock else ():
            p.face([(*e[:2],e[2]-rock),(*f[:2],f[2]-rock),f,e][::k],m)


def panel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def sides(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Part(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def window(f, u, y, z, w, h, frame='Vit', fine=1, glass=None):
    """A window in the wall v = y. fine = 2 adds a sill and sash bars."""
    panel(f,u-w/2-.03,u+w/2+.03,z-.03,z+h+.03,y-.012,frame)
    panel(f,u-w/2,u+w/2,z,z+h,y-.021,glass or dice.choice(PANES))
    if fine > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,frame)
        panel(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.028,frame)
        panel(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.027,frame)


def gable(q, w, l, h, rise, roof, wall=None, over=.07, turn=0., u=0., v=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Part(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*(b+over),-k*over),(t*(a+over),t*(b+over),-k*over),(0,t*(b+over),rise),(0,-t*(b+over),rise)],roof)
        r.face([(t*(a+over),-t*(b+over),-k*over-.05),(0,-t*(b+over),rise-.05),(0,t*(b+over),rise-.05),(t*(a+over),t*(b+over),-k*over-.05)],'Vit')
        if wall:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,rise)],wall)
        for e in (-1,1):                            # white barge boards
            y = e*(b+over)
            f = [(t*(a+over),y,-k*over-.07),(0,y,rise-.07),(0,y,rise+.012),(t*(a+over),y,-k*over+.012)]
            r.face(f[::-1] if t*e < 0 else f,'Vit')


def rail(p, points, h=.3, m='Vit', every=1, r=.013, bars=(.5,1.)):
    """A railing along points (x, d, z)."""
    for a,b in zip(points,points[1:]):
        for t in bars:
            p.tube((*a[:2],a[2]+t*h),(*b[:2],b[2]+t*h),r,m,n=4)
    for a in points[::every]:
        p.vertical(*a[:2],a[2]-.02,a[2]+h+.01,r*1.3,m,n=4)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Roxen')


def flight(o, v):
    """The point o metres right of the axis of the flight and v metres down from its top gate."""
    return GATE[0]+o*cos(TURN)+v*sin(TURN), GATE[1]-o*sin(TURN)+v*cos(TURN)


def aside(x, d):
    a, b = x-GATE[0], d-GATE[1]
    return a*cos(TURN)-b*sin(TURN), a*sin(TURN)+b*cos(TURN)


STRAND = Line([(6.6,92.),(5.6,72.),(4.9,56.),(4.9,45.),(5.4,37.),(6.5,30.5),(8.6,25.4),(11.4,22.4),(13.2,19.8),(12.9,17.2),(11.,15.2),(7.8,13.9),(4.7,12.7),(1.5,13.2),(-1.4,12.4),
               (-4.4,10.4),(-7.6,8.4),(-11.4,7.),(-15.4,6.6),(-20.,5.4),(-27.,3.),(-36.,-1.),(-50.,-8.)])
QUAY = Line([flight(WIDE,-.9),flight(WIDE,-1.9),(-4.5,-39.4),(-2.2,-40.6),(.8,-41.8),(3.2,-43.8),(4.5,-46.4),(5.75,-48.65),(8.2,-51.9),(11.2,-56.4),(14.6,-62.),(19.4,-71.),(26.,-84.)])
NEAR = Line([(23.,-86.),(16.4,-73.),(11.4,-63.8),(8.2,-58.4),(5.4,-53.6),(3.45,-50.2),(1.6,-49.),(-1.6,-50.2),(-5.4,-50.6),(-8.8,-48.8),(-10.6,-45.4),(-10.6,-41.8),(-9.4,-39.2),
             flight(-WIDE,-1.9),flight(-WIDE,-.9)])

stad = bd.City('Linköping',1287,near=14.,far=88.,top=.4165,level=ROXEN+.25,turn=.38,shrink=.36,cell=(6.4,5.2),storey=.36,pitch=.28,street=.4,haze=(.03,.4),paint=70.,start=50.)
_d = np.linspace(-120.,130.,2501)
_z = np.array([stad.base(float(d)) for d in _d])
_k = np.array([stad.size(float(d)) for d in _d])
_r = np.array([lens.reach(float(d)) for d in _d])
_s = np.array([lens.scale(float(d),float(z)) for d,z in zip(_d,_z)])


def size(d):
    """How much smaller things are drawn at this depth."""
    return np.interp(d,_d,_k)


def lake(d):
    """The level of the water. The far lake falls away with the ground of the kit."""
    return np.interp(d,_d,_z)-.25*size(d)


def seen(x, d, more=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+more


def canal(x, d):
    """Metres into the basin or the canal above the locks, negative on land."""
    return np.where(aside(x,d)[1] > -.5,-9.,np.minimum(-QUAY.ab(x,d),-NEAR.ab(x,d)))


def ground(x, d):
    """The plateau with the upper basin, the slope beside the locks, the shore and the plain."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    o, v = aside(x,d)
    s, k = STRAND.ab(x,d), size(d)
    rise = np.interp(s,(-3.,-.7,0.,.4,1.3,52.),(-1.6,-.4,0.,.17,.3,4.2))
    far = 1-smooth((d-12.)/30.)                     # the plain behind the harbour is flat
    z = lake(d)+k*(np.minimum(rise,.25)+np.maximum(rise-.25,0.)*far)+(.05*np.sin(.45*x+.3*d)+.03*np.sin(1.1*x-.7*d))*smooth((s-2.)/4.)*far
    slope = np.interp(v,(-3.,0.,2.5,7.,14.,21.,28.,35.,42.,47.,52.),(2.,1.95,1.55,1.15,.58,0.,-.56,-1.1,-1.6,-1.82,-1.95))
    z = z+(slope-z)*(1-smooth((np.abs(o)-5.)/6.))*smooth((v+3.)/3.)*(1-smooth((v-47.)/4.))
    b = canal(x,d)
    z = z+(2.-z)*(1-smooth((-b-1.8)/3.5))*(1-smooth((v+.8)/2.2))
    z = np.where(b > -.3,np.minimum(z,KANAL-.7),z)
    quay = (x > 4.2)&(x < 13.)&(d < 19.)&(v > 46.)  # the harbour has a wall instead of a beach
    z = np.where(quay,np.where(s > .25,np.maximum(z,ROXEN+.3),np.minimum(z,ROXEN-.6)),z)
    return float(z) if z.ndim == 0 else z


# Level plots for the houses: across and down the flight, radius.
PLOTS = dict(café=(9.6,3.4,3.7), övre=(11.2,17.,1.9), nedre=(8.8,37.8,1.9), kiosk=(6.7,28.4,1.1), vänster=(-7.8,9.,2.), strand=(-7.4,24.5,1.9), magasin=(-3.9,-16.9,2.4))
_pads = [(*flight(o,v),r,2. if v < 5. else ground(*flight(o,v))) for o,v,r in PLOTS.values()]


def land(x, d):
    """The ground with a level plot under every house."""
    z = np.asarray(ground(x,d),float)
    for a,b,r,h in _pads:
        z = z+(h-z)*(1-smooth((np.hypot(np.asarray(x)-a,np.asarray(d)-b)-r)/1.4))*(canal(x,d) < -.4)
    return float(z) if z.ndim == 0 else z


def field(name, us, vs, spot, height, keep, m):
    """A height field over a grid in its own axes, only the cells that keep allows. Returns the object and its points."""
    U, V = np.meshgrid(us,vs,indexing='ij')
    X, D = spot(U,V)
    mid = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(keep(mid(X),mid(D),mid(U),mid(V)))
    n = X.shape[1]
    used, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    z = height(x,d)
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def note(ob, **values):
    for label,w in values.items():
        w = np.ascontiguousarray(np.broadcast_to(np.asarray(w,np.float32),len(ob.data.vertices)))
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',w)


def turf(name, haze=None):
    """Grass, bare earth and wet shore in one material. The attributes say what lies where."""
    g = bd._Graph(surface(name,'86a24e',.88))
    bare, wet, mown = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Bar','Våt','Klippt'))
    ramp = lambda noise, low, high, a=0., b=1.: g.node('MapRange',noise,low,high,a,b).outputs[0]
    grass = g.blend(ramp(g.noise(.7,4.),.34,.68),color('6c9440'),color('97b653'))
    grass = g.blend(g.math('MULTIPLY',ramp(g.noise(.4,3.),.46,.68,0.,.6),g.math('SUBTRACT',1.,mown)),grass,color('bcbf62'))
    grass = g.blend(ramp(g.noise(7.5,3.),.5,.75,0.,.3),grass,color('4e6d35'))
    earth = g.blend(ramp(g.noise(2.6,4.),.35,.68),color('b09b74'),color('d3c08f'))
    earth = g.blend(wet,earth,color('6b6048'))
    edge = ramp(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',bare,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(edge,grass,earth))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)


turf('Sluttning')
turf('Slätt',stad.haze)
HOLM = ((-23.6,31.,21.6,4.8,1.2),(.2,40.,2.,.8,.26),(-3.,54.,3.6,1.1,.3),(-15.,60.,5.,1.5,.4))   # the headland and the islands


def island(i, x, d):
    """The ground of an island, by the same shore as the rest."""
    a, b, w, l, h = HOLM[i]
    bend = np.arctan2((d-b)/l,(x-a)/w)
    r = np.hypot((x-a)/w,(d-b)/l)/(1+.09*np.sin(3*bend+i)+.05*np.sin(5*bend+2*i))
    return lake(d)+size(d)*np.interp(r,(0.,.35,.8,.93,1.,1.3),(h,.92*h,.3*h+.12,.12,0.,-.8))


near = lambda x,d,u,v: (~((np.abs(u) < EDGE)&(v > -.9)&(v < 49.95)))&(canal(x,d) < .5)&(STRAND.ab(x,d) > -1.2)&seen(x,d,4.5)&(d > -78.)&(d < 14.)&((STRAND.ab(x,d) > .3)|(x < 4.2))
across = np.concatenate((-EDGE-.45*np.arange(72,0,-1),np.linspace(-EDGE,EDGE,13),EDGE+.45*np.arange(1,96)))
for name,us,vs,spot,height,keep,m in (
        ('Canal bank',across,.45*np.arange(-94,125),flight,land,near,'Sluttning'),
        ('Field',np.arange(3.,46.,.6),np.arange(13.4,79.,.6),lambda u,v: (u,v),lambda x,d: land(x,d)-.03,
         lambda x,d,u,v: ((STRAND.ab(x,d) > .3)|((STRAND.ab(x,d) > -1.)&(d > 19.)))&((d < 56.5)|(x < 9.))&seen(x,d),'Slätt'),
        *[('Shore',np.linspace(a-1.25*w,a+1.25*w,round(5*w)+4),np.linspace(b-1.25*l,b+1.25*l,round(9*l)+4),lambda u,v: (u,v),lambda x,d,i=i: island(i,x,d),
           lambda x,d,u,v,i=i: island(i,x,d) > lake(d)-.7,'Slätt') for i,(a,b,w,l,h) in enumerate(HOLM)]):
    ob, x, d, z = field(name,us,vs,spot,height,keep,m)
    above = (z-lake(d))/size(d)
    sand = (1-smooth((np.abs(x+7.6)-2.6)/1.))*(1-smooth((STRAND.ab(x,d)-1.25)/.5)) if name == 'Canal bank' else 0.
    note(ob,Bar=np.maximum(1-smooth((above-.06)/.16),sand),Våt=1-smooth(above/.08),Klippt=.9 if name == 'Canal bank' else .4)


# --- Water ------------------------------------------------------------------------------------------------------------
WAKES = []                                # moving boats: bow, course, length, half width and strength of the wake


def foam(x, d):
    f = np.zeros(x.shape)
    for X,D,a,L,b,power in WAKES:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        after = np.maximum(e-L,0.)
        bow = np.exp(-((t-b-.19*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.6+.5*L))*(e > 0)
        stern = .9*np.exp(-(t/(.7*b+.05*after))**2)*np.exp(-after/(1.6+.5*L))*(e > .97*L)
        f = np.maximum(f,power*np.maximum(bow,stern))
    return f


def ripple(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .009*np.cos(1.3*x-1.1*d+h)+.005*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


def channel(x, d):
    """The way out of the last lock, between the moles."""
    o, v = aside(x,d)
    return (np.abs(o) < WIDE+.5)&(v > 46.)


def draw_water():
    """The lake to its far shore, the basin with the canal, and a flat sheet in every chamber."""
    dry = lambda x,d: np.minimum(np.where(channel(x,d),1.,-STRAND.ab(x,d)),9.)
    rows = np.concatenate((np.arange(-8.,30.,.36),np.arange(30.,88.,.75),[88.]))
    # Where two sheets meet, the one nearer to the viewer lies on top. The other way round it would mirror the underside of its neighbour.
    under = lambda x,d: .036*channel(x,d)*(1-smooth((aside(x,d)[1]-50.6)/1.8))
    ob, x, d, z = field('Roxen',np.arange(-48.,15.,.42),rows,lambda u,v: (u,v),lambda x,d: lake(d)+ripple(x,d)*size(d)-under(x,d),
                        lambda x,d,u,v: (dry(x,d) > -.7)&~(channel(x,d)&(aside(x,d)[1] < 49.6))&seen(x,d,3.),'Fjord')
    u, deep = x*np.interp(d,_d,_s), np.maximum(dry(x,d),0.)
    path = lambda at: np.exp(-((u-at)/(.75+.012*np.maximum(0.,88.-d)))**2)
    note(ob,Grunt=np.clip(.75*np.exp(-deep/.8),0.,.75),Skum=foam(x,d),Kväll=path(sunset),Morgon=path(sunrise))
    ob, x, d, z = field('Bergs hamn',np.arange(-13.,24.,.36),np.arange(-84.,-34.,.36),lambda u,v: (u,v),lambda x,d: KANAL+.5*ripple(x,d),
                        lambda x,d,u,v: (canal(x,d) > -.42)&(aside(x,d)[1] < -.6)&seen(x,d,5.),'Fjord')
    note(ob,Grunt=.3,Skum=foam(x,d))
    for k in range(7):
        a, b = STEP*k-(1.9 if k == 0 else 0.), STEP*(k+1)+(1.4 if k == 6 else 0.)
        vs, fs = [], []
        for i in range(13):                         # the gates point upstream, so both ends of a sheet do as well
            t = i/12
            for o in (-1.,-.5,0.,.5,1.):
                x, d = flight(o*WIDE*1.02,a+(b-a)*t-.46*(1-abs(o)))
                vs.append(xyz(x,d,POOL[k]-(.02 if k == 0 else 0.)))
            if i:
                fs += [(5*i-5+j,5*i-4+j,5*i+1+j,5*i+j) for j in range(4)]
        ob = mesh(f'Slussvatten {k+1}',vs,fs,'Fjord',True)
        note(ob,Grunt=.32)


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
g.bs.inputs['Roughness'].default_value = .09
g.bs.inputs['Specular IOR Level'].default_value = .36
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1c4c69'), color('4b8fb0')
attr = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
grain = lambda size, low, high: g.node('MapRange',g.noise(1.,2.6,size),low,high).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(attr('Grunt'),g.bs.inputs['Base Color'].links[0].from_socket,color('6f9a86')))
path = g.math('ADD',g.math('MULTIPLY',attr('Kväll'),g.daily(dict(day=0.,evening=.8,dusk=.08,night=0.,dawn=0.))),
              g.math('MULTIPLY',attr('Morgon'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.55))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',path,grain((1.4,4.,1.),.5,.68)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
spray = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',attr('Skum'),grain((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],spray.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(12.,0.,88.,.3),.2)


# --- The flight -------------------------------------------------------------------------------------------------------
group('10  •  Slusstrappan')
walls, crown, gravel, lawn, iron = (city_parts() for _ in range(5))
on_flight = lambda p: Part(p,*GATE,0.,-TURN)        # u across the flight, v down it
w_, c_, g_, l_, i_ = map(on_flight,(walls,crown,gravel,lawn,iron))
for k,z in enumerate(RIM):
    a, b = STEP*k+.25 if k else -.9, STEP*k+7.25
    m, l = (a+b)/2, b-a
    for s in (-1,1):
        w_.block(s*(WIDE+.225),m,z-1.04,.45,l,1.92,'Slussmur')
        c_.block(s*(WIDE+.2),m,z-.04,.54,l,.08,'Krönsten')
        w_.block(s*(EDGE-.08),m-.08,z-.79,.16,l-.16,1.62,'Stödmur')       # the terrace beside it ends at a wall
        w_.block(s*(EDGE+WIDE+.45)/2,b-.08,z-.79,EDGE-WIDE-.45,.16,1.62,'Stödmur')
        e = [(s*(WIDE+.45),a),(s*(EDGE-.16),a),(s*(EDGE-.16),b-.16),(s*(WIDE+.45),b-.16)]
        (g_ if s > 0 else l_).face([(u,v,z-.045) for u,v in e][::s],'Grus' if s > 0 else 'Sluttning')
        u = s*(WIDE-.006)                           # a green rim shows where the water stands
        f = [(u,a,POOL[k]-.05),(u,b-.3,POOL[k]-.05),(u,b-.3,POOL[k]+.09),(u,a,POOL[k]+.09)]
        w_.face(f if s < 0 else f[::-1],'Alger')
    for v in (2.4,5.2):                             # ladders and bollards
        for t in (-.09,.09):
            i_.tube((-WIDE+.03,STEP*k+v+t,z-.02),(-WIDE+.03,STEP*k+v+t,POOL[k]-.1),.012,'Järn',n=4)
        for s in (-1,1):
            lathe(i_,s*(WIDE+.27),STEP*k+v+.7,[(z,.045),(z+.1,.04),(z+.11,.062),(z+.15,.05)],'Järn',8)


def lock_gate(k, away=False):
    """A pair of mitre gates that point upstream, with a white-railed walkway on black leaves. away = swung open."""
    v, top = STEP*k, RIM[max(k-1,0)]
    low = (POOL[k] if k < 7 else ROXEN)-.45
    for s in (-1,1):
        hinge, tip = (s*WIDE,v), ((s*(WIDE-.09),v-1.24) if away else (s*.03,v-.45))
        a, b = (tip,hinge) if away or s > 0 else (hinge,tip)
        l = hypot(b[0]-a[0],b[1]-a[1])
        f = Part(i_,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
        f.block(0,0,(top-.14+low)/2,l,.11,top-.14-low,'Port')
        f.block(0,0,top-.08,l,.14,.12,'Vit')
        for t in np.linspace(-.42,.42,5):
            f.block(t*l,-.062,(top-.14+low)/2,.045,.03,top-.14-low,'Vit')
        lift = .004*(s > 0)
        f.block(0,0,top+.005+lift,l+.03,.36,.05,'Plank')
        for y in (-.16,.16):
            e = [(-l/2+l*j/4,y,top+.03) for j in range(5)]
            rail(f,e if not away else e[1:4],.32,'Vit',r=.016)
        i_.vertical(hinge[0]+s*.05,v+.04,top-.6,top+.12,.075,'Port',n=8)
        # The winch for the paddles, a stand with a wheel.
        x = s*(WIDE+.8)
        i_.block(x,v-.5,top+.15,.09,.14,.38,'Port')
        i_.tube((x-s*.1,v-.5,top+.27),(x-s*.13,v-.5,top+.27),.13,'Lack röd',n=12)
    if not away:
        i_.vertical(0.,v-.47,low,top+.02,.07,'Port',n=8)


for k in range(8):
    lock_gate(k,k in (0,7))
for s in (-1,1):                                    # the moles that lead out into the lake
    w_.block(s*(WIDE+.47),51.95,ROXEN-.35,.9,5.4,1.2,'Slussmur')
    c_.block(s*(WIDE+.47),51.95,ROXEN+.29,.98,5.46,.08,'Krönsten')
    i_.vertical(s*(WIDE+.47),54.3,ROXEN+.33,ROXEN+1.25,.05,'Vit',.035,n=8)
    i_.vertical(s*(WIDE+.47),54.3,ROXEN+1.25,ROXEN+1.42,.075,'Ljus röd' if s > 0 else 'Ljus grön',n=8)
walls.draw('Slussmur',0,0,0)
crown.draw('Quay coping',0,0,0)
gravel.draw('Gravel',0,0,0)
lawn.draw('Bank',0,0,0)
iron.draw('Slussportar',0,0,0)

quays, path = city_parts(), city_parts()
flat = lambda x, d: 2.
for line_,s0,s1 in ((QUAY,0.,QUAY.long),(NEAR,0.,NEAR.long)):
    ribbon(quays,line_.way(s0,s1,.45),-.07,.42,'Krönsten',flat,.06,1,.75)
    ribbon(path,line_.way(s0,s1,.45),.42,1.5,'Grus',flat,.03,1,.1,line_)
s0, s1 = STRAND.near(12.9,16.8), STRAND.near(5.3,12.9)
ribbon(quays,STRAND.way(s0,s1,.45),-.05,.4,'Krönsten',lambda x,d: ROXEN,.34,1,.8)
ribbon(path,STRAND.way(s0,s1,.45),.4,1.7,'Grus',lambda x,d: ROXEN,.32,1,.1)
quays.draw('Quay coping',0,0,0)
path.draw('Gravel',0,0,0)


# --- Houses -----------------------------------------------------------------------------------------------------------
group('11  •  Röda stugor')


def plot(name, turn=0.):
    """Where a house stands: x, d, the level of its plot and its bearing."""
    x, d = flight(*PLOTS[name][:2])
    return x, d, land(x,d), turn-TURN


def cottage(p, x, d, z, turn, w=2.7, l=1.9, h=1.05, rise=.8, wall='Falu', roof='Tegel', floors=1, bays=3, porch=True, k=1., fine=2, chimney=True):
    """A timber house with white corners. The ridge runs along the front."""
    q = Part(p,x,d,z,turn,k)
    q.block(0,0,-.05,w+.1,l+.1,.42,'Sten')
    q.block(0,0,.14+h/2,w,l,h,wall)
    for a in (-1,1):
        for b in (-1,1):
            q.block(a*(w/2-.03),b*(l/2-.03),.14+h/2,.11,.11,h,'Vit')
    q.block(0,0,.14+h-.05,w+.04,l+.04,.08,'Vit')
    tall = h/floors
    for f,span,out,side in sides(q,w,l):
        n = bays if side%2 == 0 else max(1,round(bays*l/w))
        for i in range(n):
            for j in range(floors):
                u = ((i+.5)/n-.5)*(span-.2)
                if porch and side == 0 and j == 0 and i == n//2:
                    continue
                window(f,u,-out,.14+(j+.3)*tall,.27,.42*tall if floors > 1 else .44,'Vit',fine)
        if side%2:
            window(f,0.,-out,.14+h+.16*rise,.24,.3*rise,'Vit',1)
    gable(q,l,w,.14+h,rise,roof,wall,.1,pi/2)
    if chimney:
        q.block(.18*w,.0,.14+h+rise+.05,.24,.2,.5,'Tegel mörk')
        q.block(.18*w,.0,.14+h+rise+.31,.3,.26,.05,'Krönsten')
    if porch:
        f = Part(q,0.,-l/2,0.)
        f.block(0,-.3,.06,.95,.6,.16,'Trä')
        panel(f,-.16,.16,.14,.14+.72,-.02,'Vit')
        panel(f,-.1,.1,.44,.8,-.03,'cool')
        for a in (-.42,.42):
            f.block(a,-.54,.5,.06,.06,.72,'Vit')
        gable(f,.98,.62,.86,.26,roof,'Vit',.05,0.,0.,-.3)
        f.block(0,-.3,.84,.94,.6,.05,'Vit')
        for a in (-1,1):
            rail(f,[(a*.42,-.54,.14),(a*.2,-.54,.14)],.24,'Vit',r=.012)
    return q


def barn(p, x, d, z, turn, w=4.6, l=2., h=1.05, rise=.95, k=1., roof='Tegel mörk'):
    """A red barn with white corners and doors."""
    q = Part(p,x,d,z,turn,k)
    q.block(0,0,-.05,w+.06,l+.06,.3,'Sten')
    q.block(0,0,.1+h/2,w,l,h,'Falu')
    for a in (-1,1):
        for b in (-1,1):
            q.block(a*(w/2-.03),b*(l/2-.03),.1+h/2,.12,.12,h,'Vit')
    for f,span,out,side in sides(q,w,l):
        if side%2 == 0:
            panel(f,-.42,.42,.1,.1+.86*h,-out-.02,'Vit')
            for a in (-.2,.2):
                panel(f,a-.17,a+.17,.13,.1+.8*h,-out-.03,'Falu ljus')
            for u in (-.36,-.24,.24,.36):
                window(f,u*span,-out,.1+.42*h,.22,.26,'Vit',1,'smoke')
        else:
            window(f,0.,-out,.1+h+.25*rise,.24,.26,'Vit',1,'smoke')
    gable(q,l,w,.1+h,rise,roof,'Falu',.1,pi/2)


def parasol(p, x, d, z, m, r=.46, h=.72):
    p.tube((x,d,z),(x,d,z+h),.014,'Vit',n=4)
    rim = [(x+r*cos(tau*i/8),d+r*sin(tau*i/8),z+h-.12) for i in range(8)]
    for i in range(8):
        t = m if i%2 else 'Duk vit'
        p.face([rim[i],rim[(i+1)%8],(x,d,z+h+.05)],t)
        p.face([rim[(i+1)%8],rim[i],(x,d,z+h+.035)],t)


def sitting(q, u, v, z, m, h=.4):
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'d9a27c',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,dice.choice(HAIR),.06*h,n=6)


def table(p, x, d, z, turn, guests=2):
    q = Part(p,x,d,z,turn)
    q.vertical(0,0,0.,.18,.016,'Järn',n=5)
    q.vertical(0,0,.18,.2,.15,'Vit',n=9)
    for i in range(guests):
        a = tau*i/max(guests,2)
        q.block(.25*cos(a),.25*sin(a),.07,.1,.1,.14,'Trä')
        sitting(q,.24*cos(a),.24*sin(a),.14,dice.choice(CLOTHES))


def bench(p, x, d, z, turn):
    q = Part(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Järn')
    q.block(0,0,.15,.6,.18,.03,'Trä')
    q.block(0,.1,.26,.6,.03,.13,'Trä')


def lamp_post(p, x, d, z, h=1.15, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Järn',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Järn',n=5)
    lathe(p,x,d,[(z+h,.04),(z+h+.14,.07)],'Lykta',6,pi/6)
    lathe(p,x,d,[(z+h+.14,.09),(z+h+.21,.012)],'Järn',6,pi/6)
    if watt:
        lights.append(((x,d,z+h-.08),watt))


p = city_parts()
x, d, z, turn = plot('café')                        # the café looks over the basin
q = cottage(p,x,d,z,turn,5.4,2.5,1.75,.95,floors=2,bays=6,porch=False)
f = Part(q,0.,-1.25,0.)                             # a glazed veranda in front of it
f.block(0,-.55,.02,4.2,1.1,.26,'Sten')
f.block(0,-.55,.34,4.1,1.06,.4,'Vit')
f.block(0,-.55,.72,4.02,1.,.42,'Fönster')
for i in range(12):
    f.block((i-5.5)*.366,-1.07,.7,.05,.05,.5,'Vit')
for u in (-2.03,2.03):
    for v in (-.06,-.55,-1.05):
        f.block(u,v,.7,.05,.05,.5,'Vit')
f.block(0,-.55,.96,4.2,1.14,.06,'Vit')
f.face([(-2.16,-1.18,.99),(2.16,-1.18,.99),(2.16,-.01,1.26),(-2.16,-.01,1.26)],'Tegel')
for i,u in enumerate((-3.4,-2.2,-1.1,.1,1.3,2.5,3.6)):
    for v in ((-3.05,-2.3) if i%2 else (-2.65,)):
        a, b, _ = q.spot(u,v)
        if canal(a,b) < -1.7:
            table(p,a,b,land(a,b)+.02,dice.uniform(0,pi),dice.choice((2,3,4)))
            if (i+round(v))%3:
                parasol(p,a+.02,b+.02,land(a,b)+.02,('Duk röd','Duk gul','Duk blå')[i%3],.55,.86)
lights.append((q.spot(-1.6,-2.6,1.2),26.))
lights.append((q.spot(1.8,-2.6,1.2),26.))
cottage(p,*plot('övre',radians(8.)),3.,1.9,1.1,.85,bays=4)
cottage(p,*plot('nedre',radians(-14.)),2.8,1.9,1.05,.85,bays=3)
cottage(p,*plot('vänster',radians(40.)),2.9,1.9,1.05,.85,bays=3)
cottage(p,*plot('strand',radians(30.)),2.6,1.8,1.05,.8,bays=3)
barn(p,*plot('magasin',radians(24.)),4.4,2.1,1.35,1.)
for u,v,t,m in ((8.4,9.6,.5,'Falu'),(10.6,10.9,.42,'Ockra'),(12.9,13.,.62,'Falu'),(15.6,15.,.55,'Falu')):      # boathouses behind the harbour
    cottage(p,u,v,land(u,v),t+pi/2,1.9,1.35,.85,.6,m,'Tegel' if m == 'Falu' else 'Tegel mörk',bays=2,porch=False,chimney=False)
for name,t,w,l,deep in (('övre',8.,3.,1.9,1.35),('nedre',-14.,2.8,1.9,1.35),('vänster',40.,2.9,1.9,1.1),('strand',30.,2.2,1.8,.95)):      # front gardens behind a picket fence
    x, d, z, turn = plot(name,radians(t))
    q = Part(p,x,d,0.,turn)
    a, b, c = w/2+.45, -l/2-deep, -l/2+.1
    for e in ([(-a,c),(-a,b),(-.3,b)],[(.3,b),(a,b),(a,c)]):
        for (u,v),(U,V) in zip(e,e[1:]):
            n = round(hypot(U-u,V-v)/.115)
            way = [(u+(U-u)*i/n,v+(V-v)*i/n) for i in range(n+1)]
            high = [land(*q.spot(*o)[:2]) for o in way]
            for o,h in zip(way,high):
                q.block(*o,h+.12,*((.05,.022) if v == V else (.022,.05)),.3,'Vit')
            for t_ in (.07,.19):
                for i in range(0,n,4):
                    j = min(i+4,n)
                    q.tube((*way[i],high[i]+t_),(*way[j],high[j]+t_),.013,'Vit',n=4)
p.draw('Röda stugor',0,0,0)


def kiosk(p, x, d, z, turn):
    """The ice-cream kiosk: a white octagon under a striped roof, with a cone on top."""
    q = Part(p,x,d,z,turn)
    lathe(q,0,0,[(-.2,.62),(.1,.62)],'Sten',8,pi/8)
    lathe(q,0,0,[(.1,.56),(.95,.56)],'Vit',8,pi/8)
    for k in range(8):
        f = Part(q,0.,0.,0.,k*pi/4)
        panel(f,-.19,.19,.18,.44,-.525,'Duk rosa')
        panel(f,-.18,.18,.5,.86,-.527,'honey' if k in (0,1,7) else 'cool')
        f.block(0,-.6,.47,.46,.16,.03,'Plank')
    rim = lambda r, h: [(r*cos(tau*i/16+pi/16),r*sin(tau*i/16+pi/16),h) for i in range(16)]
    a, b, c = rim(.86,.88), rim(.86,.98), rim(.1,1.36)
    for i in range(16):
        j, t = (i+1)%16, 'Duk rosa' if i%2 else 'Duk vit'
        q.face([a[i],a[j],b[j],b[i]],t)
        q.face([b[i],b[j],c[j],c[i]],t)
    lathe(q,0,0,[(1.34,.03),(1.78,.17)],'Ockra',10)
    for h,r,m in ((1.84,.19,'Duk rosa'),(2.05,.155,'Duk vit')):
        lathe(q,0,0,[(h+r*sin(t),max(.01,r*cos(t))) for t in np.linspace(-1.35,1.5,7)],m,12)


p = city_parts()
x, d, z, turn = plot('kiosk')
kiosk(p,x,d,z,turn)
for u,v,m in ((-1.25,-.9,'Duk gul'),(1.15,-1.15,'Duk röd')):
    a, b, _ = Part(None,x,d,0.,turn).spot(u,v)
    table(p,a,b,land(a,b)+.01,.4,3)
    parasol(p,a+.02,b+.02,land(a,b),m,.5,.8)
p.draw('Glasskiosk',0,0,0)
lights.append(((x-.5,d-.8,z+.8),16.))

# --- Bridge -----------------------------------------------------------------------------------------------------------
BRO = 4.6,-49.42, atan2(.55,.83)                    # over the canal where it leaves the basin
p = city_parts()
q = Part(p,BRO[0],BRO[1],0.,BRO[2])
q.block(0,0,2.27,3.7,1.35,.1,'Plank')
for v in (-.7,.7):
    q.block(0,v,2.27,3.9,.1,.24,'Vit')
    rail(q,[(-1.85+3.7*i/8,v,2.38) for i in range(9)],.34,'Vit',r=.016)
for s in (-1,1):
    q.block(s*1.72,0,1.6,.5,1.7,1.2,'Slussmur')
    f = Part(q,s*2.6,0.,0.)                         # ramps, barriers and their lamps
    f.face([(-.72,-.66,2.33 if s > 0 else 2.05),(.72,-.66,2.05 if s > 0 else 2.33),(.72,.66,2.05 if s > 0 else 2.33),(-.72,.66,2.33 if s > 0 else 2.05)],'Asfalt')
    for v in (-.66,.66):
        e = [(-.72,v,1.7),(.72,v,1.7),(.72,v,2.05 if s > 0 else 2.33),(-.72,v,2.33 if s > 0 else 2.05)]
        f.face(e if v < 0 else e[::-1],'Slussmur')
    v = -s*.86
    q.block(s*3.1,v,2.3,.13,.13,.62,'Lack röd')
    for i in range(6):                              # the raised boom
        a, b = i*.28, (i+1)*.28
        q.tube((s*3.1,v+s*.1*a,2.55+a),(s*3.1,v+s*.1*b,2.55+b),.032,'Duk röd' if i%2 else 'Vit',n=6)
    q.vertical(s*3.1,v+s*.02,2.6,2.7,.05,'Ljus röd',n=8)
cottage(p,8.6,-46.9,2.,BRO[2]+pi/2,1.2,1.1,.85,.5,bays=1,porch=False,chimney=False,fine=1)
p.draw('Bro',0,0,0)

# --- Roads and paths --------------------------------------------------------------------------------------------------
ROAD = Line([(7.35,-47.6),(8.6,-46.2),(11.2,-43.6),(13.8,-38.),(15.6,-29.),(16.8,-19.),(17.6,-8.),(18.,3.),(17.8,13.),(16.8,22.),(15.2,30.),(13.2,38.),(11.4,46.),(10.,54.)])
LANE = Line([(1.9,-51.2),(.4,-52.6),(-2.6,-54.8),(-7.6,-56.2),(-14.,-55.6),(-20.,-53.),(-30.,-47.)])
TOW = Line([flight(5.2,-2.2),flight(4.3,1.),flight(4.2,8.),flight(4.2,20.),flight(4.2,34.),flight(4.2,45.),flight(4.6,48.6)])
BATH = Line([(-10.2,-39.9),(-11.2,-38.4),flight(-4.6,-.4),flight(-4.3,3.),flight(-4.5,12.),flight(-5.2,20.),flight(-6.6,29.),flight(-8.6,36.),flight(-9.4,41.)])
DRIVE = Line([(15.4,-30.),(12.,-28.4),(8.,-28.),(3.6,-29.4),(1.2,-31.2)])
p = city_parts()
for line_,o,m,z,step in ((ROAD,.5,'Grus',.05,.7),(LANE,.7,'Grus',.05,.6),(TOW,.62,'Grus',.045,.5),(BATH,.42,'Grus',.045,.5),(DRIVE,.5,'Grus',.04,.5)):
    way = line_.way(step=step)
    for (x,d,a),(X,D,A) in zip(way,way[1:]):
        k, K = float(size(d)), float(size(D))
        e = [(x+sin(a)*o*k*t,d-cos(a)*o*k*t) for t in (1,0,-1)]
        f = [(X+sin(A)*o*K*t,D-cos(A)*o*K*t) for t in (1,0,-1)]
        for i in (0,1):
            p.face([(*w,land(*w)+z) for w in (e[i],f[i],f[i+1],e[i+1])],m)
        for g,h in ((e[0],f[0]),(f[2],e[2])):
            p.face([(*g,land(*g)-.08),(*h,land(*h)-.08),(*h,land(*h)+z),(*g,land(*g)+z)],m)
p.draw('Road bed',0,0,0)
p = city_parts()                                    # gravel under the tables, and the car park beside the road
x, d, z, turn = plot('café')
q = Part(None,x,d,0.,turn)
us, vs = np.linspace(-4.3,4.3,25), np.linspace(-3.7,-1.7,9)
for u,U in zip(us,us[1:]):
    for v,V in zip(vs,vs[1:]):
        e = [q.spot(*o)[:2] for o in ((u,v),(U,v),(U,V),(u,V))]
        if all(canal(*o) < -1.42 and TOW.ab(*o) < -.5 for o in e):
            p.face([(*o,land(*o)+.018) for o in e],'Grus')
s0, s1 = ROAD.near(11.6,-43.), ROAD.near(14.6,-35.2)
ribbon(p,ROAD.way(s0,s1,.5),-2.6,-.4,'Grus',land,.03,3)
p.draw('Gravel',0,0,0)
for i,s in enumerate(np.linspace(s0+.6,s1-.6,10)):
    if i not in (3,7):
        x, d, a = ROAD.at(s,-1.75)
        saloon('Bilar',x,d,land(x,d)+.035,1.,a+pi/2+(pi if i%3 else 0.),('Lack vit','Lack röd','Stål','Lack blå','Plåt','Lack grön')[i%6])


# --- Fields and farms -------------------------------------------------------------------------------------------------
group('12  •  Slätten')
for name,tone,shade in (('Raps','f4da00','dfc200'), ('Vete','8fae4c','6f9038'), ('Korn','c9c574','aaa853'), ('Träda','a98a63','8b6e4c'), ('Vall','7fa348','5f8436'), ('Körspår','7d8a3c','64722e')):
    surface(name,tone,.88,texture=(shade,(.8,.8,2.),.03))
    bd._fade(material(name),stad.haze,.1)


g = bd._Graph(material('Raps'))                     # rape loses its yellow after sunset
g.set(g.bs.inputs['Base Color'],g.blend(g.daily(dict(day=0.,evening=0.,dusk=.45,night=.7,dawn=0.)),g.bs.inputs['Base Color'].links[0].from_socket,color('6d7f34')))


def parcel(corners, m, high=.11):
    """A crop that stands a little above the ground, with tractor tracks. Corners run counterclockwise from the near left."""
    (a,b),(c,d),(e,f),(g,h) = corners
    wide, k = hypot(c-a,d-b), float(size((b+f)/2))
    n, l = max(2,round(wide/(1.7*k))), max(3,round(hypot(g-a,h-b)/.7))
    cuts = [0.]
    for i in range(n):                              # two tracks in every width of the sprayer
        mid = (i+.5)*wide/n
        cuts += [mid+q*k for q in (-.17,-.1,.1,.17)]
    cuts = [q/wide for q in cuts]+[1.]
    def at(i, t, drop=0.):
        s = cuts[i]
        x, y = (a*(1-s)+c*s)*(1-t)+(g*(1-s)+e*s)*t, (b*(1-s)+d*s)*(1-t)+(h*(1-s)+f*s)*t
        x, y = x+.16*k*sin(.42*y+a), y+.14*k*sin(.5*x+b)      # nobody ploughs along a ruler
        return xyz(x,y,land(x,y)+high*float(size(y))-drop)
    n = len(cuts)-1
    crop, track = [], []
    for i in range(n):
        for j in range(l):
            (track if i%4 in (1,3) else crop).append((i*(l+1)+j,(i+1)*(l+1)+j,(i+1)*(l+1)+j+1,i*(l+1)+j+1))
    vs = [at(i,j/l) for i in range(n+1) for j in range(l+1)]
    rim = [(i,0) for i in range(n)]+[(n,j) for j in range(l)]+[(i,l) for i in range(n,0,-1)]+[(0,j) for j in range(l,0,-1)]
    k0, r = len(vs), len(rim)
    vs += [at(i,j/l,.2) for i,j in rim]
    crop += [(k0+i,k0+(i+1)%r,rim[(i+1)%r][0]*(l+1)+rim[(i+1)%r][1],rim[i][0]*(l+1)+rim[i][1]) for i in range(r)]
    ob = mesh('Crop rotation',vs,crop+track,m)
    ob.data.materials.append(material('Körspår'))
    ob.data.polygons.foreach_set('material_index',[0]*len(crop)+[1]*len(track))


for corners,m in (
        ([(11.8,-14.),(15.9,-15.),(16.8,-2.),(13.,-1.)],'Raps'), ([(13.3,.2),(16.9,-.8),(16.9,10.5),(15.,11.)],'Vete'), ([(18.,-27.),(30.,-29.),(30.,-15.),(18.6,-13.5)],'Vete'),
        ([(18.8,-12.),(30.,-13.5),(31.,1.),(19.3,2.)],'Korn'), ([(19.4,3.4),(32.,2.6),(33.,14.),(19.,13.6)],'Raps'),
        ([(8.6,26.6),(14.,24.6),(14.,31.),(7.3,32.2)],'Raps'), ([(7.2,33.),(10.6,32.4),(9.8,39.),(6.2,39.6)],'Vete'), ([(5.9,40.4),(11.,39.8),(9.8,45.2),(5.7,45.6)],'Raps'),
        ([(18.6,15.),(33.,15.4),(34.,22.6),(17.8,22.)],'Vall'), ([(17.4,23.),(27.,23.6),(26.4,31.),(16.2,30.)],'Vete'), ([(27.8,23.7),(36.,24.),(36.,31.6),(27.2,31.)],'Raps'),
        ([(15.9,31.),(24.,31.8),(23.,38.4),(14.4,37.6)],'Raps'), ([(24.8,32.),(37.,32.6),(37.,39.4),(24.,38.6)],'Korn'), ([(14.,38.6),(21.,39.2),(20.,45.6),(12.4,45.)],'Vete'),
        ([(21.8,39.4),(37.,40.),(37.,46.4),(20.8,45.8)],'Träda')):
    parcel(corners,m)
p = city_parts()
barn(p,21.2,17.6,land(21.2,17.6),.3,4.2,1.9,k=.68)
cottage(p,24.2,18.6,land(24.2,18.6),-.2,2.8,1.7,1.3,.8,'Puts gul',floors=2,bays=4,porch=False,k=.68)
cottage(p,23.2,21.,land(23.2,21.),1.3,2.4,1.6,1.,.75,bays=3,porch=False,k=.66)
p.draw('Gårdar',0,0,0)
p = city_parts()
for x,d,t,kind in ((12.3,34.6,.5,'l'),(13.7,36.,-.4,'h'),(15.,34.2,1.3,'l'),(8.6,46.8,.3,'l'),(10.,48.,-.5,'h'),(24.6,33.,.4,'l'),(26.,34.,-.3,'h'),(19.,47.,.2,'l')):
    k = .62*float(size(d))
    if kind == 'l':
        barn(p,x,d,land(x,d),t,4.,1.9,k=k)
    else:
        cottage(p,x,d,land(x,d),t,2.6,1.7,1.2,.8,'Puts vit',floors=2,bays=3,porch=False,fine=1,k=k)
bd.veil(p,.12,0.,.1).draw('Gårdar på slätten',0,0,0)


# --- The farm on the headland -----------------------------------------------------------------------------------------
group('13  •  Gården på udden')
surface('Spån','4d4844',.75,texture=('38332f',(3.,3.,6.),.01))


def pointed(f, u, y, z, w, h, glass='smoke', frame='Krönsten', n=4):
    """A Gothic window."""
    def cut(w, h, y, m):
        z1 = h-.87*w
        pts = [(u-w/2,z),(u+w/2,z)]
        pts += [(u-w/2+w*cos(a*pi/3/n),z+z1+w*sin(a*pi/3/n)) for a in range(n+1)]
        pts += [(u+w/2-w*cos(a*pi/3/n),z+z1+w*sin(a*pi/3/n)) for a in range(n-1,-1,-1)]
        f.face([(a,y,b) for a,b in pts],m)
    cut(w+.08,h+.07,y-.012,frame)
    cut(w,h,y-.021,glass)


p = city_parts()
for x,d,t,kind in ((-10.4,31.3,1.05,'l'),(-8.1,31.8,.1,'h'),(-5.5,31.6,-.3,'l')):
    z = float(island(0,x,d))
    if kind == 'l':
        barn(p,x,d,z,t,4.2,2.,k=.62)
    else:
        cottage(p,x,d,z,t,2.8,1.8,1.45,.8,'Puts gul',floors=2,bays=4,porch=False,fine=1,k=.68)
bd.veil(p,.08,0.,.1).draw('Gården på udden',0,0,0)


# --- The city ---------------------------------------------------------------------------------------------------------
group('16  •  Staden och slätten')
def cathedral(h=3.7):
    """Grey stone, a steep copper roof and the needle of the west tower, 107 m tall."""
    p = city_parts()
    w, nave, long = .115*h, .27*h, .74*h
    eaves, rise = .19*h, .13*h
    p.block(0,.5*long,.5*eaves-.04*h,nave,long,eaves+.08*h,'Domkyrka')
    gable(p,nave,long,eaves,rise,'Koppartak','Domkyrka',.02,0.,0.,.5*long)
    for i in range(17):                             # standing seams, and a small turret on the ridge
        y = long*(i+.5)/17
        for t in (-1,1):
            p.tube((t*(nave/2+.02),y,eaves+.004*h),(0,y,eaves+rise+.004*h),.0035*h,'Kopparfals',n=3)
    p.tube((0,-.02,eaves+rise),(0,long+.02,eaves+rise),.005*h,'Kopparfals',n=4)
    lathe(p,0,.62*long,[(eaves+.8*rise,.02*h),(eaves+1.35*rise,.02*h)],'Koppar',6)
    lathe(p,0,.62*long,[(eaves+1.35*rise,.028*h),(eaves+2.5*rise,.002*h)],'Koppar',6)
    lathe(p,0,long,[(0,.13*h),(.15*h,.13*h)],'Domkyrka',10)
    lathe(p,0,long,[(.15*h,.14*h),(.25*h,.02*h)],'Koppartak',10)
    for s in (-1,1):
        f = Part(p,s*nave/2,.5*long,0.,s*pi/2)
        for i in range(6):
            u = ((i+.5)/6-.5)*long*.94
            pointed(f,u,0.,.06*h,.035*h,.12*h,'smoke')
            f.block(u+.075*long,-.012*h,.1*h,.018*h,.03*h,.2*h,'Krönsten')
    q = Part(p,0.,-.4*w,0.)
    q.block(0,0,.24*h,w,w,.52*h,'Domkyrka')
    for f,_,out,_ in sides(q,w,w):
        f.block(-.46*w,-out,.25*h,.14*w,.1*w,.5*h,'Krönsten')
        f.block(.46*w,-out,.25*h,.14*w,.1*w,.5*h,'Krönsten')
        for z in (.15,.36):
            pointed(f,0.,-out,z*h,.026*h,.11*h,'smoke')
        f.face([(-.5*w,-out,.5*h),(.5*w,-out,.5*h),(0.,-out,.61*h)],'Domkyrka')
        f.face([(.0,-out-.01,.625*h),(-.56*w,-out-.01,.5*h),(0.,0.,.625*h)],'Koppar')
        f.face([(.56*w,-out-.01,.5*h),(0.,-out-.01,.625*h),(0.,0.,.625*h)],'Koppar')
        lathe(f,-.46*w,-.46*w,[(.5*h,.1*w),(.54*h,.1*w),(.62*h,.004)],'Koppar',6)
    lathe(q,0,0,[(.5*h,.5*w),(.6*h,.36*w),(.7*h,.24*w),(h,.008)],'Koppar',8,pi/8)
    return p


def castle(w=2.3):
    """The castle: three white wings under dark hipped roofs."""
    p = city_parts()
    for x,d,a,b,h in ((0.,0.,w,.7,1.2),(-.39*w,.8,.7,1.4,1.12),(.39*w,.8,.7,1.4,1.12)):
        p.block(x,d,h/2-.6,a,b,h+1.2,'Puts vit')
        e, f = max(.03,a/2-.75*b/2), max(.03,b/2-.75*a/2)
        rings(p,[[(x+s*(a/2+.05),d+t*(b/2+.05),h) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 [(x+s*e,d+t*f,h+.42) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Spån')
    f = Part(p,0.,-.35,0.)
    for i in range(11):
        for z in (.14,.52,.88):
            panel(f,((i+.5)/11-.5)*w-.055,((i+.5)/11-.5)*w+.055,z,z+.2,-.012,'cool' if (i+round(z*9))%3 else 'Fönster')
    return p


def across_(u, d):
    return u/float(np.interp(d,_d,_s))


for name,b,u,d,turn,kw in (
        ('Domkyrkan',cathedral(5.5),7.2,60.,EAST,dict(haze=.12,flood=.5)), ('Slottet',castle(3.),9.5,57.,.2,dict(haze=.1,flood=.35,sink=-.62)),
        ('Höghus',bd.skyscraper(1.9,.62,.42,style='slab',tone='e6e0d4',podium=False,pitch=.13,storey=.15),12.2,66.,.3,{}),
        ('Höghus',bd.skyscraper(2.2,.62,.42,style='slab',tone='d8cbb8',podium=False,pitch=.13,storey=.15),13.6,68.,.3,{}),
        ('Höghus',bd.skyscraper(1.7,.62,.42,style='ribbon',podium=False,pitch=.13,storey=.15),15.4,64.,.3,{}),
        ('Sankt Lars',bd.church(2.1,wall='white',roof='slate',cap='copper',head='onion'),10.7,62.,EAST,dict(flood=.3)),
        ('Landskyrka',bd.church(1.9,wall='white',roof='slate',cap='slate',head='helm'),18.6,54.,EAST,dict(flood=.3))):
    stad.put(b,across_(u,d),d,turn,name=name,**kw)
gamla = city_parts()                                # the timber houses of Old Linköping at the near edge of the city
yard = Random(12)
for i in range(26):
    d = yard.uniform(48.6,53.5)
    x = across_(6.2+.42*i+yard.uniform(-.1,.1),d)
    if STRAND.ab(x,d) > 1.:
        k = .5*float(size(d))
        cottage(gamla,x,d,land(x,d),yard.uniform(-.5,.6),yard.uniform(2.2,3.2),1.7,yard.choice((1.,1.7,1.7)),.8,yard.choice(('Falu','Falu','Ockra','Puts gul','Falu ljus')),
                yard.choice(('Tegel','Tegel mörk')),floors=1 if i%3 else 2,bays=3,porch=False,fine=1,k=k)
bd.veil(gamla,.14,0.,.1).draw('Gamla Linköping',0,0,0)
stad.reserve(across_(11.4,51.),51.,across_(11.6,51.),6.4).reserve(across_(9.4,55.3),55.3,across_(4.6,55.),2.2)    # Old Linköping and the castle park
stad.fill(('villas','quarter','quarter','villas'),where=lambda x,d: STRAND.ab(x,d) > 1.4*size(d),fit=True,walls=('f1ebde','e6cf9f','c9785a','b04a35','e2ddd0'),
          roofs=('9c5038','5a5f68','7d4437','4d5563'),trees=('3f5f33','557a3c','6d8c48','4a6b45'),floors=(2,3,3),roof=('gable','hip','gable'),lit=.32,lamps=0,rise=.5)
stad.stats()
bd.hills('Norra stranden',[(-40,1.55),(-27,1.45),(-21,1.2),(-16,1.3),(-12,.95),(-8.5,.8),(-5.5,.55),(-3.6,.3),(-2.6,.02),(40,.0)],d=94.,foot=.418,haze=.14,detail=.7,seed=31,canopy=.06,skirt=0,woods=('35503c','5d7549'))
bd.hills('Skogsbrynet',[(-40,1.),(-10,.8),(-4,.66),(0,.56),(5,.85),(10,1.),(16,1.1),(24,1.),(40,1.1)],d=120.,foot=.418,haze=.27,detail=.6,seed=9,canopy=.06,skirt=lambda u: 0. if u < 5. else 2.6)
bd.hills('Söderskogarna',[(-40,1.25),(-14,1.2),(-6,1.),(0,.95),(6,1.3),(12,1.5),(22,1.6),(40,1.5)],d=150.,foot=.418,haze=.44,detail=.5,seed=5,canopy=.03,skirt=lambda u: 0. if u < 5. else 2.6)


# --- Boats ------------------------------------------------------------------------------------------------------------
group('17  •  Båtar')
RIBS = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)


def under_way(x, d, a, L, B, power=.7):
    """Give a moving boat its wake. Returns the place and the course again."""
    WAKES.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,power))
    return x, d, a


def hull(q, L, B, tone, board, bow=.34, stern=.1, transom=.8, band=None, deck='Plank', below='Lack röd'):
    """A hull with its bow towards +u. board is the height of the rail at the stern, amidships and at the bow."""
    def broad(t):
        if t > .5-bow:
            return max(.05,(1-((t-.5+bow)/bow)**2.3)**.6)
        return 1-(1-transom)*max(0.,(-.5+stern-t)/stern)**1.8

    def high(t):
        return board[1]+(board[2]-board[1])*max(0.,(t-.05)/.45)**2+(board[0]-board[1])*max(0.,(-.1-t)/.4)**2

    def ring(k, z, g=1.):
        side = [(t*L*g,.5*B*broad(t)*k,z(t)) for t in RIBS]
        return [(u,-v,h) for u,v,h in side]+[(u,v,h) for u,v,h in side[::-1]]
    rings(q,[ring(.8,lambda t: -.14,.95),ring(.93,lambda t: .03,.975)],below,False)
    rings(q,[ring(.93,lambda t: .03,.975),ring(1.,lambda t: high(t)-.05)],tone,False)
    rings(q,[ring(1.,lambda t: high(t)-.05),ring(1.02,lambda t: high(t)-.03,1.003),ring(1.02,high,1.003),ring(.92,high,.985)],band or tone,False)
    for a,b in zip(RIBS,RIBS[1:]):
        q.face([(t*L*.985,s*.465*B*broad(t),high(t)-.03) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],deck)
    return high


def house(q, u0, u1, b, z, h, bays, tone='Lack vit', glass=('Fönster','cool','Fönster','honey','cool')):
    """A deck house with windows all round."""
    q.block((u0+u1)/2,0,z+h/2,u1-u0,b,h,tone)
    for s in (-1,1):
        f = Part(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(bays):
            u = ((i+.5)/bays-.5)*(u1-u0-.08)
            panel(f,u-.36*(u1-u0)/bays,u+.36*(u1-u0)/bays,.32*h,.8*h,-b/2-.012,dice.choice(glass))
    for s,u in ((1,u1),(-1,u0)):
        f = Part(q,u,0,z,s*pi/2)
        for i in range(3):
            panel(f,(i-1.5)*.3*b+.02,(i-.5)*.3*b-.02,.32*h,.8*h,-.012,'cool')


def person(q, u, v, z, m, h=.36):
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,dice.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,dice.choice(HAIR),.06*h,n=6)


def steamer(q, L=5.9, B=2.3):
    """An old canal steamer: three white decks, a buff funnel and two masts."""
    high = hull(q,L,B,'Lack vit',(.5,.44,.62),.2,.18,.5,'Guld','Plank','Lack grön')
    house(q,-.39*L,.29*L,B-.3,.4,.42,13)
    q.block(-.045*L,0,.845,.8*L,B-.04,.05,'Lack vit')
    house(q,-.31*L,.23*L,.6*B,.87,.4,9)
    for s in (-1,1):                                # posts and rails round the promenade deck
        for i in range(9):
            q.block((-.43+.0875*i)*L,s*(B/2-.09),1.08,.028,.028,.42,'Lack vit')
        for t in (.12,.24):
            q.tube((-.44*L,s*(B/2-.08),.87+t),(.35*L,s*(B/2-.08),.87+t),.011,'Lack vit',n=4)
    for t in (.12,.24):
        for u in (-.44*L,.35*L):
            q.tube((u,-B/2+.08,.87+t),(u,B/2-.08,.87+t),.011,'Lack vit',n=4)
    q.block(-.05*L,0,1.31,.74*L,B-.1,.05,'Lack vit')
    house(q,.12*L,.24*L,.52*B,1.335,.4,2,'Mahogny')
    q.block(.18*L,0,1.755,.17*L,.62*B,.04,'Lack vit')
    house(q,-.22*L,-.02*L,.42*B,1.335,.3,3)
    q.block(-.12*L,0,1.65,.22*L,.5*B,.035,'Lack vit')
    lathe(q,.05*L,0,[(1.33,.17),(2.05,.155)],'Ockra',14)
    lathe(q,.05*L,0,[(1.92,.166),(2.12,.162)],'Mörk',14)
    for s in (-1,1):                                # lifeboats
        b = Part(q,-.3*L,s*.3*B,1.42)
        rings(b,[[(u*.5,v*.03,-.02) for u,v in ((-.9,-1),(.9,-1),(.9,1),(-.9,1))],[(u*.5,v*.13,.12) for u,v in ((-1,-.7),(1,-.7),(1,.7),(-1,.7))]],'Lack vit')
        b.block(0,0,.13,.9,.2,.03,'Duk vit')
        for i in range(8):
            q.block((-.4+.09*i)*L,s*(B/2-.12),1.46,.02,.02,.26,'Lack vit')
        q.tube((-.41*L,s*(B/2-.12),1.59),(.24*L,s*(B/2-.12),1.59),.011,'Lack vit',n=4)
    for u,h in ((.37,2.5),(-.385,2.3)):
        q.vertical(u*L,0,.6 if u > 0 else 1.33,h,.03,'Ockra',.014,n=6)
    q.tube((.37*L,0,2.4),(.49*L,0,.66),.006,'Järn',n=3)
    for u,v,z in ((.41,.25,0),(.4,-.3,0),(.44,0.,0),(-.4,.6,.87),(-.4,-.5,.87),(-.41,.05,.87),(.3,-.7,.87),(.31,.5,.87),(-.1,-.9,.87),(-.25,.92,.87),(-.33,-.15,1.335),(-.36,.4,1.335),
                  (.0,-.6,1.335),(.08,.55,1.335)):
        person(q,u*L,v,z or high(u)-.03,dice.choice(CLOTHES),.33)
    q.tube((-.49*L,0,.5),(-.53*L,0,1.66),.014,'Ockra',n=5)
    flags.append((*q.spot(-.53*L,0.,1.62),.62))
    lights.append((q.spot(-.2*L,-.75*B,1.2),12.))


def yacht(q, L=2.1, tone='Lack vit', trim='Lack blå', sails=False, crew=1):
    """A sailing yacht. Without sails set, the main lies on its boom under a cover."""
    B = .32*L
    high = hull(q,L,B,tone,(.2,.18,.27),.5,.1,.74,trim,'Plank','Lack röd')
    rings(q,[[(u*L,v*B,h) for u,v in ((-.12,-.26),(.2,-.18),(.2,.18),(-.12,.26))] for h in (.15,.27)],'Lack vit')
    for s in (-1,1):
        a, b = (-.1*L,s*.27*B,.2), (.17*L,s*.205*B,.2)
        e = [a,b,(b[0],b[1]-s*.003,.25),(a[0],a[1]-s*.003,.25)]
        q.face(e if s < 0 else e[::-1],'cool')
    q.block(-.28*L,0,.17,.26*L,.44*B,.03,'Trä')
    h = 1.22*L
    q.vertical(.1*L,0,.2,h,.017,'Stål',.01,n=5)
    q.tube((.1*L,0,.42),(-.3*L,0,.44),.013,'Stål',n=4)
    for a in ((.49*L,0,.27),(-.48*L,0,.2),(.08*L,.46*B,.2),(.08*L,-.46*B,.2)):
        q.tube((.1*L,0,h-.03),a,.0045,'Stål',n=3)
    if sails:
        sheets(q,L,h)
    else:
        q.tube((.09*L,0,.47),(-.28*L,0,.48),.035,trim if trim != 'Lack vit' else 'Duk blå',.025,n=6)
    for i in range(crew):
        sitting(q,(-.24-.12*i)*L,(-1)**i*.2*B,.18,dice.choice(CLOTHES),.36)


def sheets(q, L, h):
    """Mainsail and jib, seen from both sides, with a little belly."""
    for a,b,c,out in (((.085*L,.5),(-.3*L,.5),(.085*L,.96*h),.1*L),((.47*L,.3),(.1*L,.42),(.12*L,.84*h),.07*L)):
        n, rows = 5, []
        for i in range(n+1):
            t = i/n
            e, f = (a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t), (b[0]+(c[0]-b[0])*t,b[1]+(c[1]-b[1])*t)
            rows.append([(e[0]+(f[0]-e[0])*w,out*sin(pi*w)*(1-.6*t),e[1]+(f[1]-e[1])*w) for w in (0.,.35,.7,1.)])
        for r,o in zip(rows,rows[1:]):
            for j in range(3):
                e = [r[j],r[j+1],o[j+1],o[j]]
                q.face(e,'Segel')
                q.face(e[::-1],'Segel')


def cruiser(q, L=1.9, trim='Lack blå', crew=1):
    """A motor boat with a cabin and a windscreen."""
    B = .36*L
    hull(q,L,B,'Lack vit',(.24,.24,.34),.44,.1,.86,trim,'Plank',trim)
    rings(q,[[(u*L,v*B,h) for u,v in ((-.16,-.32),(.26,-.18),(.26,.18),(-.16,.32))] for h in (.2,.38)],'Lack vit')
    rings(q,[[(u*L,v*B,h) for u,v in ((-.1,-.3),(.12-.06*k,-.24),(.12-.06*k,.24),(-.1,.3))] for k,h in ((0,.38),(1,.56))],'cool')
    q.block(-.04*L,0,.575,.2*L,.62*B,.03,'Lack vit')
    q.block(-.3*L,0,.26,.24*L,.6*B,.05,'Trä')
    for i in range(crew):
        sitting(q,(-.26-.1*i)*L,(-1)**i*.17*B,.27,dice.choice(CLOTHES),.36)


p = city_parts()
q = on_flight(p)
steamer(Part(q,0.,STEP*4+3.3,POOL[4],pi/2))
yacht(Part(q,-.66,STEP+3.1,POOL[1],pi/2),2.1,'Lack vit','Lack blå')
yacht(Part(q,.62,STEP+4.5,POOL[1],pi/2+.03),2.0,'Lack blå','Lack vit')
cruiser(Part(q,.62,STEP+1.9,POOL[1],pi/2),1.6,'Lack röd')
cruiser(Part(q,-.6,STEP*2+4.7,POOL[2],pi/2),1.9,'Lack blå',2)
yacht(Part(q,.64,STEP*2+3.6,POOL[2],pi/2-.02),2.2,'Lack vit','Lack röd',crew=2)
yacht(Part(q,-.3,STEP*5+4.4,POOL[5],pi/2),2.2,'Lack vit','Lack grön',crew=2)
yacht(Part(q,.2,STEP*6+5.,POOL[6],pi/2),2.1,'Lack vit','Lack blå',crew=2)
cruiser(Part(q,.1,2.2,POOL[0],pi/2),1.9,'Lack grön',2)
for line_,s,o,kind,L,tone,trim in (
        (QUAY,5.2,-.55,'y',2.1,'Lack vit','Lack blå'), (QUAY,7.7,-.6,'c',2.,'','Lack röd'), (QUAY,10.1,-.55,'y',2.3,'Lack vit','Lack grön'), (QUAY,12.4,-.6,'c',1.7,'','Lack blå'),
        (QUAY,18.2,-.55,'y',2.1,'Lack blå','Lack vit'), (QUAY,21.,-.6,'c',1.9,'','Lack blå'), (QUAY,24.2,-.55,'y',2.2,'Lack vit','Lack röd'),
        (NEAR,NEAR.near(-1.2,-50.1),-.6,'c',2.2,'','Lack blå'), (NEAR,NEAR.near(-3.5,-50.5),-.58,'y',1.88,'Lack vit','Lack röd'), (NEAR,NEAR.near(-7.04,-50.),-.6,'y',1.81,'Mahogny','Lack vit'),
        (NEAR,NEAR.near(-9.2,-48.4),-.6,'c',1.8,'','Lack röd'), (NEAR,NEAR.near(-10.6,-44.),-.6,'y',2.1,'Lack vit','Lack blå'), (NEAR,NEAR.near(8.,-58.),-.6,'c',2.,'','Lack grön')):
    x, d, a = line_.at(s,o)
    q = Part(p,x,d,KANAL,a)
    (yacht(q,L,tone,trim,crew=0) if kind == 'y' else cruiser(q,L,trim,crew=0))
x, d, a = under_way(-4.6,-43.6,.86,2.2,.7,.4)
yacht(Part(p,x,d,KANAL,a),2.2,'Lack vit','Lack blå',crew=2)
p.draw('Båtar i kanalen',0,0,0)

p, w_ = city_parts(), city_parts()                  # the guest harbour at the foot of the locks
for x,d,a,l,n in ((-1.9,12.2,1.72,4.6,3),(7.,13.4,1.78,4.6,3),(10.9,15.,1.8,4.,3)):
    q = Part(w_,x,d,ROXEN,a)
    q.block(l/2,0,.16,l,.42,.12,'Plank')
    for i in range(4):
        for s in (-1,1):
            q.vertical((i+.5)*l/4,s*.24,-.5,.42,.035,'Trä',n=6)
    for i in range(n):
        for s in (-1,1):
            f = Part(p,*q.spot((i+.75)*l/(n+.25),s*1.15)[:2],ROXEN,a+s*pi/2+(pi if (i+s)%3 == 0 else 0.))
            k = dice.choice(('Lack vit','Lack vit','Lack blå','Mahogny'))
            if (i+s)%4:
                yacht(f,1.7,k,dice.choice(('Lack blå','Lack röd','Lack grön')) if k == 'Lack vit' else 'Lack vit',crew=0)
            else:
                cruiser(f,1.55,dice.choice(('Lack blå','Lack röd')),crew=0)
q = Part(w_,-7.,7.6,ROXEN,1.62)                     # the bathing jetty
q.block(2.7,0,.2,5.6,.46,.1,'Plank')
q.block(5.4,0,.204,.5,3.4,.1,'Plank')
for u,v in ((1.4,.2),(1.4,-.2),(3.2,.2),(3.2,-.2),(5.2,1.6),(5.6,1.6),(5.2,-1.6),(5.6,-1.6),(5.6,.5),(5.6,-.5)):
    q.vertical(u,v,-.6,.42,.035,'Trä',n=6)
rail(q,[(1.2+.5*i,.2,.25) for i in range(8)],.3,'Vit')
w_.draw('Bryggor',0,0,0)
for x,d,a,h,m in ((-.6,20.4,2.6,1.75,'Lack vit'),(-5.6,19.6,.5,1.6,'Lack blå'),(3.4,24.,2.2,1.5,'Lack vit'),(-11.6,17.2,.7,1.9,'Lack vit'),(-17.4,14.6,.2,2.,'Lack röd'),(-3.4,27.4,.9,1.35,'Lack vit'),
                  (1.6,32.6,2.8,1.2,'Lack vit'),(4.,41.,1.8,.95,'Lack vit'),(-1.6,46.4,.4,.9,'Lack blå'),(2.4,55.,2.3,.8,'Lack vit'),(-8.4,45.4,.8,.95,'Lack vit'),(-14.6,50.,2.4,.9,'Lack vit'),
                  (-22.,17.6,.4,1.9,'Lack vit'),(-6.2,64.,.6,.7,'Lack vit')):
    k = h/2.1
    under_way(x,d,a,2.1*k,.6*k,.5)
    yacht(Part(p,x,d,float(lake(d)),a,k),2.1,m,'Lack vit' if m != 'Lack vit' else 'Lack blå',True,2 if d < 30. else 0)
p.draw('Segel på Roxen',0,0,0)


# --- Trees, reeds and flowers -----------------------------------------------------------------------------------------
group('18  •  Björkar och vass')
leaf = Batch([foliage('Löv '+h,h) for h in
              ('2f4a2a','40642f','587f38','759842','9db253','86a95c','a5c169','bcd07f','cbb06a','37603a','6a8b3f','a99a4e','6f8f4e')])
twigs, green = city_parts(), Random(1300)
lime, ash, birch_, oak_, alder, shrub, sedge = (0,1,2,3), (1,2,3,10), (12,5,6,7), (0,9,1,10), (0,9,1,2), (2,3,4,12), (12,5,10,3,8,11)


def bunch(p, r, h, tint, n, blade=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+green.uniform(-.4,.4), green.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-blade)
        mid, t = base.lerp(end,.52)+up*.1*h*blade, side*r*blade*green.uniform(.2,.33)
        leaf.face([base,mid-t,end,mid+t],green.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(end,green.uniform(.35,1.05))
            e = q+(out*.3+side*green.choice((-.42,.42))+up*green.uniform(-.3,.24))*r*blade
            w = (e-q).cross(up).normalized()*r*blade*green.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blade
            leaf.face([q,m-w,e,m+w],green.choice(tint[1:] if u > -.1 else tint[:2]))


def core(x, d, z, r, h, tone):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    rows = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (green.uniform(.82,1.12),)]
            for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(rows,rows[1:]):
        for i in range(9):
            leaf.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],tone)
    leaf.face(rows[-1],tone)
    leaf.face(rows[0][::-1],tone)


def tree(x, d, h, wide=1., tint=lime, boughs=30, n=10, blade=.68, z=None, stem=.34):
    z = land(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaf,twigs)
    twigs.tube((x,d,z-.12),(x,d,z+.44*h),.027*h,'Bark',.015*h,6)
    core(x,d,z+h*(stem+.95)/2,.17*h*wide,.225*h*(1.2-stem)/.86,tint[0])
    for j in range(boughs):
        t, a = (j+.5)/boughs, 2.4*j+green.uniform(-.2,.2)
        w = wide*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stem+(.86-stem)*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*green.uniform(.16,.2)*(18/boughs)**.36
        bunch(xyz(*c),k*wide,k,tint,n,blade)
    span.finish()


def birch_tree(x, d, h, z=None, wide=1., stems=1, boughs=24):
    """A birch: a white stem with dark scars and light, hanging shoots. Close to the viewer its leaves are smaller."""
    close = d < -37.
    boughs = 46 if close else boughs
    z = land(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaf,twigs)
    for s in range(stems):
        a0 = tau*s/stems+green.uniform(-.4,.4)
        off = .09*h*(stems > 1)
        X, D = x+off*cos(a0), d+off*sin(a0)
        tall = h*(1. if s == 0 else green.uniform(.8,.94))
        twigs.tube((x+.12*off*cos(a0),d+.12*off*sin(a0),z-.1),(X,D,z+.55*tall),.021*h,'Näver',.013*h,7)
        twigs.tube((X,D,z+.55*tall),(X,D,z+.92*tall),.013*h,'Näver',.004*h,5)
        for i in range(5):                          # scars in the bark
            t = .06+.09*i+green.uniform(-.02,.02)
            u, v = x+(X-x)*(.12+.88*t/.55), d+(D-d)*(.12+.88*t/.55)
            twigs.tube((u,v,z+t*tall),(u,v,z+(t+.018)*tall),(.0222-.0146*t)*h,'Mörk',n=7)
        m = max(8,round(boughs/stems))
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+a0+green.uniform(-.3,.3)
            w = wide*h*.2*sin(pi*(.2+.76*t))**.8*(1. if j%3 else .4)
            c = X+w*cos(a), D+w*sin(a), z+tall*(.4+.58*t)
            if j%2 == 0:
                twigs.tube((X,D,z+tall*(.3+.52*t)),c,.008*h,'Näver',.003*h,4)
            k = h*green.uniform(.085,.115)*(24/m)**.3
            bunch(xyz(*c),k,1.05*k,birch_,10 if close else 7,.62 if close else .9)
            side = xyz(-sin(a),cos(a),0)
            for o in (-.05*h,.0,.05*h):             # hanging shoots, chains of small leaves
                q = xyz(*c)+side*o+xyz(cos(a),sin(a),0)*.03*h
                for i in range(green.choice((2,3))):
                    e = q-up*h*.062+side*green.uniform(-.012,.012)*h
                    b = side*h*green.uniform(.012,.02)
                    v = q.lerp(e,.45)
                    leaf.face([q,v-b,e,v+b],green.choice(birch_ if i else birch_[1:]))
                    q = q-up*h*.052
    span.finish()


def bush(x, d, r, tint=None, z=None):
    z = land(x,d)-.02 if z is None else z
    span = TreeSpan(x,d,z,leaf,twigs)
    tint = tint or green.choice((lime,alder,shrub))
    for j in range(11):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/11)
        bunch(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*green.uniform(.7,1.)),.44*r,.38*r,tint,9,.86)
    span.finish()


def reeds(x, d, h=.6, n=12, water=None):
    z = (max(float(lake(d)),land(x,d)) if water is None else water)-.05
    for _ in range(n):
        a, b, k = x+green.uniform(-.3,.3), d+green.uniform(-.24,.24), h*green.uniform(.6,1.15)
        root = xyz(a,b,z)
        bend, w = xyz(green.uniform(-.06,.2)*k,green.uniform(-.1,.1)*k,0), xyz(1,green.uniform(-.6,.6),0)*.02
        leaf.face([root-w,root+w,root+up*k+bend],green.choice(sedge[:4]))
        if green.random() < .22:
            top = root+up*(k+.04)+bend
            leaf.face([top-w*.7,top+w*.7,top+up*.17*k+w*.3,top+up*.17*k-w*.3],green.choice((8,11)))


def tufts(x, d, h, n=6):
    z = land(x,d)
    for _ in range(n):
        a, b, k = x+green.uniform(-.16,.16), d+green.uniform(-.12,.12), h*green.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,green.uniform(-.7,.7),0)*.018
        leaf.face([root-w,root+w,root+up*k+xyz(green.uniform(-.1,.12),0,0)],green.choice((2,3,4,7,10,12)))


def planted(name='Crown clusters'):
    """Hand over what has been planted so far."""
    global twigs
    twigs.draw(name+' • Grenar',0,0,0)
    twigs = city_parts()
    leaf.flush(name)['breeze'] = .34


taken = [(*flight(o,v),r+.3) for o,v,r in PLOTS.values()]+[(8.4,9.6,1.6),(10.6,10.9,1.5),(12.9,13.,1.5),(15.6,15.,1.5),(8.6,-46.9,1.2)]
taken += [(*ROAD.at(s,-1.5)[:2],1.7) for s in np.arange(ROAD.near(11.6,-43.),ROAD.near(14.6,-35.2)+.1,1.4)]     # the car park


def clear(x, d, r):
    """Room for a tree: off the water, the paths and the fields, away from houses and other trees."""
    o, v = aside(x,d)
    if (abs(o) < EDGE+.7+.5*r and -1.5 < v < 51.) or canal(x,d) > -1.8-.4*r or STRAND.ab(x,d) < .8+.3*r:
        return False
    u, v = x-flight(*PLOTS['café'][:2])[0], d-flight(*PLOTS['café'][:2])[1]
    u, v = u*cos(TURN)-v*sin(TURN), u*sin(TURN)+v*cos(TURN)
    if r < 0 and abs(u) < 4.5 and -3.9 < v < -1.5:  # the gravel of the café
        return False
    return (all(abs(line_.ab(x,d)) > w+.4*r for line_,w in ((ROAD,.75),(LANE,.95),(TOW,.85),(BATH,.6),(DRIVE,.7)))
            and all(hypot(x-a,d-b) > c+r for a,b,c in taken))


def plant(kind, x, d, r, *what, **more):
    if clear(x,d,r):
        taken.append((x,d,r))
        kind(x,d,*what,**more)
        return True


# Birches down both sides of the flight, round the café and the houses.
for o,v,h,n in ((6.2,9.,2.7,1),(6.,13.4,2.5,1),(6.3,23.4,2.6,2),(6.1,33.6,2.3,1),(6.4,44.4,2.1,1),(5.8,.4,2.9,1),(13.2,.6,3.,2),(14.4,4.,2.7,1),(8.4,8.2,2.8,1),(11.6,8.6,2.6,1),
                (-6.6,3.6,2.8,2),(-9.6,6.2,2.7,1),(-10.6,11.4,2.9,1),(-6.,13.,2.4,1),(-10.4,21.6,2.6,2),(-9.8,26.8,2.4,1),(-12.4,17.4,2.8,1),(-13.6,24.6,2.5,1),
                (13.8,19.8,2.6,1),(13.9,15.2,2.5,1),(11.6,39.2,2.2,1),(11.3,35.4,2.3,2)):
    plant(birch_tree,*flight(o,v),.4,h,stems=n)
for x,d,h,n in ((-13.6,-62.,3.9,2),(-9.8,-60.4,3.7,1),(-6.2,-61.8,3.5,1),(-2.8,-59.4,3.3,1),(.8,-60.6,3.5,2),(4.2,-61.4,3.3,1),(-17.,-59.4,3.6,1),(-20.4,-61.4,3.8,2),(3.4,-65.8,3.6,1),
                (12.4,-46.6,3.1,1),(15.2,-49.4,3.2,2),(18.4,-52.6,3.3,1),(17.,-44.6,3.,1),(20.6,-47.8,3.1,1),(9.4,-39.6,2.8,1)):
    plant(birch_tree,x,d,.5,h,stems=n)
planted()
for x,d,h,art in ((-16.4,-47.6,3.4,'o'),(-19.4,-43.4,3.2,'l'),(-15.6,-40.2,3.,'l'),(-21.6,-37.4,3.3,'o'),(-17.6,-34.,3.,'l'),(-22.4,-30.4,3.,'l'),(-18.8,-26.6,2.9,'o'),(-22.6,-22.,2.9,'l'),
                  (-17.4,-20.2,2.7,'l'),(-20.8,-15.4,2.7,'o'),(-24.,-11.6,2.7,'l'),(-16.,-9.6,2.3,'l'),(-19.4,-5.4,2.4,'o'),(-13.6,-14.6,2.4,'l'),
                  (19.4,-41.,3.1,'l'),(21.6,-36.,3.,'o'),(18.,-34.6,2.9,'l'),(11.6,-33.4,2.6,'l'),(9.8,-24.6,2.4,'o'),(12.4,-22.6,2.5,'l'),(14.6,-24.8,2.6,'l'),(10.9,2.2,1.9,'l'),(13.4,4.4,2.,'o'),(15.6,6.4,1.9,'l')):
    plant(tree,x,d,.32*h,h*green.uniform(.9,1.1),1.1,oak_ if art == 'o' else lime)
planted()
for s in np.arange(17.,ROAD.long-34.,3.7):          # the avenue of ash trees along the road
    for o in (-1.25,1.25):
        x, d, _ = ROAD.at(s+green.uniform(-.2,.2),o)
        if seen(x,d,.5):
            plant(tree,x,d,.35,2.3*float(size(d))*green.uniform(.88,1.1),.86,ash,24,10,.7,stem=.42)
for _ in range(500):                                # an orchard behind the café
    if sum(1 for t in taken if t[2] == .551) > 15:
        break
    x, d = green.uniform(9.6,14.6), green.uniform(-20.4,-15.)
    plant(tree,round(x/1.7)*1.7,round(d/1.7)*1.7,.551,1.35,1.15,shrub,16,8,.8,stem=.42)
planted()
for x,d,r_ in [(*flight(o,v),r_) for o,v,r_ in ((-7.2,6.4,.4),(-9.4,7.4,.36),(-6.2,10.6,.34),(-8.8,22.4,.38),(-5.9,26.4,.32),(7.2,39.6,.34),(10.4,40.2,.4),(7.,36.,.3),(9.4,15.6,.36),(12.6,18.8,.4),(13.,15.,.34),
                                                 (6.4,5.6,.4),(12.8,5.8,.44),(7.2,6.4,.36))]+[(-5.8,-56.,.4),(-3.6,-58.,.5),(-11.4,-57.8,.5),(5.6,-58.8,.44),(7.4,-62.6,.5),(1.4,-57.2,.42),(-16.,-57.6,.5),(10.4,-46.8,.4),(13.2,-43.6,.44)]:
    plant(bush,x,d,.3*r_,r_)
for s in np.arange(STRAND.near(1.,13.2),STRAND.near(-31.,2.),1.15):      # alders and willow scrub along the shore
    x, d, _ = STRAND.at(s+green.uniform(-.3,.3),green.uniform(.9,1.5))
    if not (-9.6 < x < -4.4 or -3.2 < x < 2.) and green.random() < .8:
        if green.random() < .42:
            plant(tree,x,d,.3,green.uniform(1.3,2.),1.15,alder,20,9,.76,stem=.2)
        else:
            plant(bush,x,d,.2,green.uniform(.3,.5),alder)
planted()
for s in np.arange(0.,STRAND.long,.36):             # reeds
    x, d, _ = STRAND.at(s)
    if seen(x,d,.5) and d < 48. and not (-9. < x < -4.6 and d < 10.) and not (d < 19.4 and x > -3.4) and sin(.55*s)+.5*sin(1.4*s) > -.35:
        for _ in range(2):
            a, b, _ = STRAND.at(s+green.uniform(-.2,.2),green.uniform(-.7,.15))
            k = float(size(b))
            reeds(a,b,green.uniform(.42,.7)*k*(1. if b < 16. else .62),round(9*k))
for i,(a,b,w,l,h) in enumerate(HOLM):
    for t in np.arange(0.,tau,.4/w**.7*.55):
        x, d = a+1.0*w*cos(t)*(1+.09*sin(3*t+i)+.05*sin(5*t+2*i)), b+1.0*l*sin(t)*(1+.09*sin(3*t+i)+.05*sin(5*t+2*i))
        if seen(x,d,.3) and sin(t) < .5 and sin(7*t+i) > -.5:
            reeds(x,d,.34*float(size(d)),7,float(lake(d)))
n = 0
for _ in range(9000):                               # longer grass on the slopes
    x, d = green.uniform(-22.,19.), green.uniform(-66.,10.)
    if clear(x,d,-.6) and seen(x,d,.3) and (d < -53. or sin(.55*x-.3*d)+sin(.8*d+.3*x) > .45) and n < 1500:
        n += 1
        tufts(x,d,.3 if n%5 == 0 else .19,5)
leaf.flush('Crown clusters • Vass och gräs')['breeze'] = .3
bloom = Batch([foliage('Äng '+h,h) for h in ('8a63b8','e88fb0','f8f1e2','f3c936','5d86c4','d9452f')])
def petals(x, d, z, r, tint):
    for k in range(2):
        a = .4+pi*k/2
        bloom.face([xyz(x,d,z)+xyz(cos(a)*u*r,sin(a)*u*r,v*r) for u,v in ((-1,0),(0,-.7),(1,0),(0,.7))],tint)
for _ in range(1700):                               # meadow flowers in patches
    x, d = green.uniform(-22.,18.), green.uniform(-66.,8.)
    if clear(x,d,-.6) and seen(x,d,.2) and sin(.42*x+.2*d+1.)+sin(.5*d-.35*x) > .5:
        tint = green.choice((2,2,3,3,3,1,4))
        for _ in range(6):
            a, b = x+green.uniform(-.34,.34), d+green.uniform(-.24,.24)
            petals(a,b,land(a,b)+green.uniform(.08,.18),green.uniform(.028,.044),tint)
for k in range(7):                                  # lupins at the foot of the terraces
    for _ in range(34):
        a, b = flight(EDGE+green.uniform(.14,.5),STEP*k+green.uniform(.6,6.9))
        z, h = land(a,b), green.uniform(.2,.34)
        leaf.face([xyz(a-.05,b,z-.02),xyz(a+.05,b,z-.02),xyz(a,b,z+.7*h)],2)
        tint = green.choice((0,0,0,1,4,2))
        for i in range(4):
            petals(a,b,z+h*(.55+.16*i),.05-.008*i,tint)
leaf.flush('Quayside planting • Blad')['breeze'] = .2
bloom.flush('Quayside planting • Blommor')['breeze'] = .2


far_leaf = Batch([foliage('Löv i fjärran '+h,h) for h in ('46664a','557750','6b8b58','82a067','5f7f56')])


def crowns(name, spots, air, tones=('4c6d3c','5f8443','75934d','557549')):
    """Round far trees (x, d, z, r), as simple as those of the kit."""
    p = city_parts()
    for x,d,z,r in spots:
        tone = green.choice(tones)
        for o,h,q in ((.45,.5,.74),(.5,.75,.68),(.15,1.15,.7)):
            a = green.uniform(0,tau)
            u, v = x+o*r*cos(a), d+o*r*sin(a)
            rings(p,[[(u+w*q*r*k*cos(tau*i/9+t),v+w*q*r*k*sin(tau*i/9+t),z+r*(h+q*t)) for i in range(9) for k in (green.uniform(.9,1.08),)] for t,w in ((-.95,.36),(-.55,.82),(0.,1.),(.5,.86),(.88,.45))],tone)
    bd.veil(p,air,0.,.1).draw('Crown clusters • '+name,0,0,0)


spots = []
for s in np.arange(ROAD.long-34.,ROAD.long-2.,1.9):
    for o in (-1.,1.):
        k = float(size(ROAD.at(s)[1]))
        x, d, _ = ROAD.at(s,1.15*o*k)
        spots.append((x,d,land(x,d)-.05,.62*k*green.uniform(.85,1.15)))
rows_ = spots
spots = []
for a,b,w,l,n in ((13.6,38.,1.6,.8,9),(11.4,36.4,.6,.6,4),(8.8,49.,1.6,.6,7),(25.6,35.6,2.,.8,8),(19.,48.6,1.8,.7,7),(14.4,24.,.6,.5,3),(22.4,22.2,2.6,.6,8),(17.4,40.4,.5,.5,3),(7.,40.,.5,.3,2),(30.,31.4,5.,.4,10),(28.,22.9,4.,.3,8)):
    for _ in range(n):
        x, d = a+w*green.uniform(-1.,1.), b+l*green.uniform(-1.,1.)
        if STRAND.ab(x,d) > .5:
            spots.append((x,d,land(x,d)-.05,float(size(d))*green.uniform(.5,.85)))
leaf, near_leaf = far_leaf, leaf
far_ = (0,1,2,3), (1,2,3,4), (0,1,4,2)
for x,d,z,r in spots+rows_:
    tree(x,d,2.65*r,1.22,green.choice(far_),16 if d < 37. else 13,7 if d < 37. else 6,.95,z,.2)
for x,d,h in ((-12.6,32.4,1.7),(-11.9,30.6,1.3),(-10.9,34.4,1.6),(-3.5,31.6,1.2),(-5.2,34.,1.5),(-13.8,31.2,1.5)):       # round the farm
    tree(x,d,h,1.15,green.choice(far_),18,8,.85,float(island(0,x,d)),.24)
planted('Crown clusters • Gårdar')
leaf = near_leaf
for i,(a,b,w,l,h) in enumerate(HOLM):               # the headland and the islands
    spots = []
    for _ in range(4000):
        t, r = green.uniform(0,tau), sqrt(green.random())
        x, d = a+.88*w*r*cos(t), b+.8*l*r*sin(t)
        if len(spots) < (70,14,26,34)[i] and seen(x,d,0.) and (i or not (-14. < x < -3.2 and d < 34.6)) and (i or d > 31.5 or x < -18.5):
            spots.append((x,d,float(island(i,x,d))-.05,float(size(d))*green.uniform(.42,.78)))
    crowns('Holmar '+str(i),spots,(.08,.1,.16,.2)[i],('3f5f3a','4c6d3c','5a7c46','35543a'))

# --- People -----------------------------------------------------------------------------------------------------------
group('19  •  Människor')
def cyclist(p, x, d, z, turn, shirt, k=1.1, rider=True):
    q = Part(p,x,d,z,turn,k)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'Gummi',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    if rider:
        q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
        q.tube((.01,0,.39),(.1,0,.3),.02,shirt,n=4)
        q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
        lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],dice.choice(('c1845a','49342a','c9a279')),7)


on = lambda x, d, z=0.: land(x,d)+.05
gates = [(*flight(u,STEP*k-.24),RIM[k-1]+.03,n) for k,u,n in ((1,-.7,2),(1,.7,1),(2,.5,2),(3,-.6,2),(3,.8,2),(4,.6,1),(5,-.7,3),(5,.7,2),(6,.0,2))]
strollers('På slussportarna',14,gates,CLOTHES,.38)
strollers('På slussplanen',17,[(*flight(s*(EDGE-.65),STEP*k+v),RIM[k]-.04,n) for k,s,v,n in ((0,1,1.6,3),(0,1,4.6,2),(0,-1,3.2,2),(1,1,2.6,2),(1,-1,5.,2),(2,1,1.2,2),(2,1,5.3,3),(3,-1,2.2,2),(3,1,4.,2),(4,1,1.,2),(4,1,2.4,3),(4,1,4.8,2),
                                                                                 (4,-1,3.6,3),(5,1,3.2,2),(5,-1,1.4,2),(6,1,2.,2),(6,1,5.4,3),(6,-1,4.,2))],CLOTHES,.38)
walk = lambda line_, s, o, n: (*line_.at(s*line_.long,o)[:2],0.,n)
strollers('På dragvägen',21,[walk(TOW,s,o,n) for s,o,n in ((.05,.2,2),(.13,-.2,3),(.24,.1,2),(.36,-.2,2),(.47,.2,3),(.6,0.,2),(.71,-.2,2),(.83,.2,3),(.95,0.,2))]
          +[walk(BATH,s,o,n) for s,o,n in ((.08,0.,2),(.27,.1,2),(.45,-.1,3),(.66,0.,2),(.86,.1,2))]+[walk(LANE,s,o,n) for s,o,n in ((.12,.1,2),(.3,-.1,2),(.52,.1,3))]
          +[walk(QUAY,s,1.,n) for s,n in ((.05,2),(.12,3),(.19,2),(.27,2),(.4,2))]+[walk(NEAR,s,1.,n) for s,n in ((.38,2),(.5,2),(.58,3),(.68,2),(.78,2),(.9,3))]
          +[(*STRAND.at(s,1.05)[:2],0.,n) for s,n in ((STRAND.near(6.,13.2),3),(STRAND.near(8.6,14.2),2),(STRAND.near(10.4,14.9),3),(STRAND.near(12.4,16.4),2))]
          +[(-8.6,6.8,0.,3),(-6.,7.6,0.,2),(-9.6,6.2,0.,2)],CLOTHES,.38,ground=lambda x,d,z: 2.03 if canal(x,d) > -1.6 else on(x,d) if d < 11. or x < 4. else ROXEN+.33)
strollers('På bron och bryggorna',9,[(4.2,-49.7,2.33,2),(5.3,-48.9,2.33,1),(*Part(None,-7.,7.6,0.,1.62).spot(2.1,0.)[:2],ROXEN+.26,1),(*Part(None,-7.,7.6,0.,1.62).spot(5.4,.8)[:2],ROXEN+.26,2),
                                 (*Part(None,-7.,7.6,0.,1.62).spot(5.4,-1.1)[:2],ROXEN+.26,2),(*Part(None,-1.9,12.2,0.,1.72).spot(1.1,0.)[:2],ROXEN+.23,2),
                                 (*Part(None,7.,13.4,0.,1.78).spot(1.,0.)[:2],ROXEN+.23,2)],CLOTHES,.38)
p = city_parts()
for o,v,a,m,n in ((-6.4,16.6,.3,'Duk röd',3),(-8.6,19.,1.1,'Duk blå',2),(-5.9,29.4,.2,'Duk gul',3),(-10.4,31.4,.7,'Duk röd',4),(-11.8,28.,.4,'Duk vit',2),(-7.6,33.8,1.2,'Duk blå',3),(-12.6,35.6,.6,'Duk gul',2),
                  (6.6,11.2,.4,'Duk blå',3),(8.6,24.6,.9,'Duk röd',4),(6.4,31.2,.3,'Duk gul',2),(9.8,30.6,.6,'Duk blå',3),(9.2,34.,.2,'Duk röd',2),(-6.9,38.4,.5,'Duk röd',3)):
    x, d = flight(o,v)                              # picnic rugs on the slopes
    q = Part(None,x,d,0.,a)
    for i in range(4):
        e = [q.spot((i-2+t)*.24,w) for t,w in ((0,-.36),(1,-.36),(1,.36),(0,.36))]
        p.face([(a_,b_,land(a_,b_)+.03) for a_,b_,_ in e],m if i%2 else 'Duk vit')
    for i in range(n):
        a_, b_, _ = q.spot((-.32,.3,-.05,.34)[i],(-.16,.14,.24,-.24)[i])
        sitting(p,a_,b_,land(a_,b_)+.03,dice.choice(CLOTHES),.42)
    a_, b_, _ = q.spot(.02,-.08)
    p.block(a_,b_,land(a_,b_)+.09,.16,.12,.12,'Trä')
for s,o,k,m in ((.09,-.24,1,'e2ad55'),(.19,.2,0,'c9503f'),(.215,.24,0,'3f6a8f'),(.42,-.22,1,'eff0ea'),(.55,.22,0,'5e7f63'),(.66,-.2,1,'c9503f'),(.78,.2,0,'e2ad55'),(.8,.24,0,'3f6a8f')):
    x, d, a = TOW.at(s*TOW.long,o)
    cyclist(p,x,d,on(x,d),a+(pi if k else 0.),m)
for s,k,m in ((.16,0,'3f6a8f'),(.33,1,'c9503f'),(.52,0,'eff0ea')):
    x, d, a = ROAD.at(s*ROAD.long,.2-.4*k)
    cyclist(p,x,d,on(x,d),a+(pi if k else 0.),m)
for i in range(5):                                  # bicycles parked beside the kiosk
    x, d = flight(5.45,29.4+.26*i)
    cyclist(p,x,d,on(x,d)-.03,-TURN+.1,('Lack röd','Lack blå','Lack gul','Lack grön','Järn')[i],1.,False)
for o,v,a in ((3.55,4.2,pi/2),(3.55,17.4,pi/2),(3.55,25.,pi/2),(3.55,38.6,pi/2),(-3.6,7.,-pi/2),(-3.6,21.,-pi/2)):
    x, d = flight(o,v)
    bench(p,x,d,land(x,d),a-TURN)
for x,d in ((-6.2,12.3),(-8.6,11.6),(-5.2,11.),(-9.2,9.9),(-7.8,14.4),(-4.6,13.6)):
    lathe(p,x,d,[(ROXEN-.03,.05),(ROXEN+.05,.06),(ROXEN+.12,.02)],dice.choice(('c1845a','d9a27c','49342a')),7)
p.draw('Picknick och cyklar',0,0,0)


def midsommar():
    """An imagined midsummer dance on the grass between the lane and the canal."""
    p = city_parts()
    x, d = -5.12, -53.35
    z = land(x,d)
    q = Part(p,x,d,z+.31,.075)
    wreath = ('487242','597b36','72943e','456443')
    cornflowers = ('Lykta','Flagg gul','Duk rosa','Duk vit','Flagg blå')
    q.vertical(0.,0.,-.41,2.62,.052,'Näver',.026,n=7)
    q.tube((-.88,0,2.15),(.88,0,2.15),.046,'Trä',n=6)
    for side in (-1,1):
        # Two woven wreaths, with alternating bright and dark tufts around a hoop.
        u = side*.57
        for i in range(22):
            a, b = tau*i/22, tau*(i+1)/22
            start = (u+.3*cos(a),0,1.75+.32*sin(a))
            end = (u+.3*cos(b),0,1.75+.32*sin(b))
            q.tube(start,end,.055+.012*cos(5*a),wreath[i%4],n=5)
            q.tube(start,(u+.39*cos(a),-.024,1.75+.41*sin(a)),.04,wreath[(i+1)%4],.006,n=4)
            if i%2 == 0:
                q.tube(start,(start[0],-.087,start[2]),.031,cornflowers[i%5],.045,n=5)
        anchors = festoon(q,(0.,0.,2.53),(side*.89,0.,2.15),5,
                          sag=.125,cord='487242',radius=.043)
        for i,(a,b,h) in enumerate(anchors):
            q.vertical(a,b,h-.055,h+.073,.053,cornflowers[(i+side)%5],.041,n=5)
        def hem(j,w):
            return side*(.85+.034*j+.045*sin(.9*j)+w),.03*j,2.14-.117*j-.058*i
        for i,m in enumerate(('Flagg blå','Flagg gul')):
            # Silk streamers dip out from the end of each arm.
            for k in range(7):
                q.face([hem(k,0.),hem(k,.052),hem(k+1,.052),hem(k+1,0.)],m)
    for i in range(24):
        a = .8*i
        q.tube((0,0,.38+.091*i),(.109*cos(a),.109*sin(a),.47+.091*i),
               .067,wreath[i%4],.026,n=4)
    lathe(q,0.,0.,[(2.55,.05),(2.62,.088),(2.71,.047),(2.74,.004)],'Guld',7)

    # Join adjacent hands as the ring steps to the left. Children reach up.
    n = 19
    def step(i):
        a = tau*i/n
        r = 1.36+.07*sin(4*a)
        e, f = x+r*cos(a), d+r*sin(a)
        return e,f,land(e,f)+.022, .35 if i in (2,7,13) else .51+.028*cos(7*a)
    for i in range(n):
        a = tau*i/n
        u,v,g,h = step(i)
        w = Part(p,u,v,g,a+pi,h)
        cloth = ('Flagg blå','Duk röd','Duk gul','Näver','457771','f8eae1')[i%6]
        for side in (-1,1):
            w.tube((side*.055,side*.152,0.),(0,side*.057,.46),.047,'303e53',n=4)
            U,V,G,H = step((i-side)%n)
            hand = ((U+u)/2,(V+v)/2,(G+g+.67*(h+H))/2+.047*sin(3*(a-side*pi/n)))
            p.tube(w.spot(0.,side*.104,.725),hand,.017,cloth,.012,n=4)
        if i%3 != 1:
            w.vertical(0,0,.23,.5,.197,('af3742','264876','eeb444','ede5ce')[i%4],.107,n=7)
        w.vertical(0,0,.43,.794,.115,cloth,.156,n=6)
        w.vertical(0,0,.78,.963,.069,('b87e5d','e4b797','8a5941','d6a17f')[i%4],.1,n=6)
        w.vertical(0,0,.913,1.018,.106,HAIR[i%4],.066,n=6)
        if i%2:
            w.vertical(0,0,.947,.998,.133,cornflowers[1+i%4],.12,n=7)
    for side in (-1,1):
        lights.append((q.spot(side*.58,-.26,1.91),13.))
    p.draw('Midsommar • ringdans',0,0,0)

    # Light pennants on the white veranda, below the little red roof.
    p = city_parts()
    q = Part(p,*plot('café'))
    for start in (-2.,0.):
        festoon(q,(start,-2.37,.955),(start+2.,-2.37,.955),9,sag=.11,
                cord='Trä',flags=('Flagg blå','Flagg gul','Duk vit'),drop=.19,breeze=-.08)
    p.draw('Sommarkafé',0,0,0)


midsommar()


def banner(x, d, z, w, turn=.12):
    """The Swedish flag in a light wind. It moves in the app."""
    us, vs = (0.,.104,.208,.3125,.4375,.55,.66,.775,.89,1.), (0.,.133,.267,.4,.6,.733,.867,1.)
    b = city_parts()
    points = [(w*u,.1*w*u*sin(6.4*u+.5*v),-.625*w*v-.1*w*u*u) for u in us for v in vs]
    for tone in ('Flagg blå','Flagg gul'):
        faces = [(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7) if (i == 3 or j == 3) == (tone == 'Flagg gul')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    b.draw('Svenska flaggan',x,d,z,turn)['breeze'] = 1.


p = city_parts()
for x,d,z,h,w in [(*flight(EDGE+1.,-2.9),2.,3.,.95),(*flight(-EDGE-1.1,-3.1),2.,3.,.95),(*flight(5.7,43.6),None,2.5,.8),(*flight(11.6,37.2),None,2.3,.74),(-9.9,5.4,None,2.3,.74),
                  (-9.4,-54.2,None,3.1,1.),(6.4,12.3,ROXEN+.33,2.3,.72),(9.6,13.6,ROXEN+.33,2.3,.72),(*flight(-5.6,23.),None,2.3,.74)]:
    z = land(x,d) if z is None else z
    p.vertical(x,d,z-.1,z+h,.03,'Vit',.016,n=7)
    lathe(p,x,d,[(z+h-.01,.01),(z+h+.03,.035),(z+h+.06,.01)],'Guld',7)
    flags.append((x+.02,d,z+h-.05,w))
p.draw('Flaggstänger',0,0,0)
for x,d,z,w in flags:
    banner(x,d,z,w)

# --- Light ------------------------------------------------------------------------------------------------------------
group('20  •  Ljus')
p = city_parts()
for k in range(7):
    for s,v in ((1,1.9),(1,5.6),(-1,3.7)):
        x, d = flight(s*(EDGE-.4),STEP*k+v)
        lamp_post(p,x,d,RIM[k]-.045,1.2,26.)
for line_,ss in ((QUAY,(.045,.12,.195,.27,.37,.48)),(NEAR,(.36,.47,.565,.645,.725,.805,.885,.96))):
    for t in ss:
        x, d, _ = line_.at(t*line_.long,1.28)
        lamp_post(p,x,d,2.03,1.25,30.)
for x_,d_ in ((5.6,13.1),(8.2,14.),(10.6,15.),(12.7,16.9)):
    x, d, _ = STRAND.at(STRAND.near(x_,d_),1.5)
    lamp_post(p,x,d,ROXEN+.32,1.15,24.)
for line_,ss,o in ((BATH,(.2,.42,.62,.82,.97),.62),(ROAD,(.06,.16,.27,.39),-.8),(LANE,(.16,.42,.66),.95)):
    for t in ss:
        x, d, _ = line_.at(t*line_.long,o)
        lamp_post(p,x,d,land(x,d),1.15,24.)
p.draw('Lyktor',0,0,0)
for (x,d,z),watt in lights:
    lamp('Lykta',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False


draw_water()
