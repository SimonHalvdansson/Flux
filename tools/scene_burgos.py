"""Burgos • The cathedral and the Arch of St Mary, seen from the south bank of the Arlanzón.

The view looks a little west of north (352 degrees): east is on the right, west on the left. The cathedral lies about
west-south-west to east-north-east (67 degrees), so its south side faces the viewer and runs away to the right: the two
openwork spires of the west front on the left, the lantern over the crossing in the middle, the transept with the
Sarmental portal in front of it, the Constable's Chapel at the east end on the right. St Mary's bridge leads to the
gate. St Nicholas's, St Stephen's and the castle hill lie behind the west front, on the left.

Not to scale: the river really runs on to the left. Here it bends towards the viewer below the bridge. The town hall,
the theatre, El Cid and the San Pablo bridge stand closer than they are, and the gate stands to the right of its place,
which is left of the cathedral's middle, so that it leaves the Sarmental portal free. The skyline is the bare tableland
of the páramo: the Sierra de la Demanda lies behind the viewer's right shoulder (106 degrees) and is not in sight. The
castle hill is lower and nearer, and the spires reach 81 m instead of about 84, so that they clear the time card. The
weir, the stepping stones and the kiosk are invented. The arches of Castilfalé are drawn from memory.
"""
from functools import lru_cache
from math import acos, atan2, cos, hypot, pi, radians, sin, sqrt, tan, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 11., 190., 3.76
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

K, EJE = .11, radians(15.)                    # the cathedral is drawn in metres, u from the west front to the east
CATEDRAL = (-6.75,4.7,.4)                        # the middle of the west front
ARCO, GIRO = (2.55,-4.7), radians(8.)           # the middle of the front of the Arch of St Mary
ALTO, BAJO = -.7, -1.02                        # the river above and below the weir
CERCA = 10.                                    # where the city starts to recede
lens, plots, azar = bd.Lens(), Plots(), Random(1221)


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


def pasos(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def ejes(um, turn, k=1.):
    """A function from local (u, v) to the ground, u along the bearing and v away from the front."""
    c, s = k*cos(turn), k*sin(turn)
    return lambda u, v=0.: (um[0]+u*c-v*s,um[1]+u*s+v*c)


# --- Lines on the map ---------------------------------------------------------------------------------------------


class Linea:
    """A polyline by arc length, rounded by default. Offsets are metres to the right of it."""
    def __init__(self, points, rondas=3):
        for _ in range(rondas):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p = np.array(points,float)
        self.e = np.diff(self.p,axis=0)
        self.n = np.hypot(*self.e.T)
        self.s = np.concatenate(([0.],np.cumsum(self.n)))
        self.w = np.unwrap(np.arctan2(self.e[:,1],self.e[:,0]))
        self.length = float(self.s[-1])

    def at(self, s, o=0.):
        """The point (x, d) and the bearing at station s."""
        i = int(min(max(np.searchsorted(self.s,s)-1,0),len(self.n)-1))
        h = float(np.interp(s,.5*(self.s[1:]+self.s[:-1]),self.w))
        x, d = self.p[i]+self.e[i]*(s-self.s[i])/self.n[i]
        return float(x)+o*sin(h), float(d)-o*cos(h), h

    def cerca(self, x, d):
        """Station and signed offset of the nearest point, for numbers or arrays."""
        a, b = np.asarray(x,float)[...,None]-self.p[:-1,0], np.asarray(d,float)[...,None]-self.p[:-1,1]
        t = np.clip((a*self.e[:,0]+b*self.e[:,1])/self.n**2,0.,1.)
        r = np.hypot(a-t*self.e[:,0],b-t*self.e[:,1])
        i = np.argmin(r,-1)[...,None]
        def pick(q):
            return np.take_along_axis(np.broadcast_to(q,r.shape),i,-1)[...,0]
        return pick(self.s[:-1]+t*self.n), np.where(pick(a*self.e[:,1]-b*self.e[:,0]) > 0,1.,-1.)*pick(r)


# The Arlanzón comes from the right, passes under the bridge and turns towards the viewer. The city is on its right (+1).
ARLANZON = Linea([(58.,.8),(46.,-1.2),(34.,-3.2),(24.,-4.9),(16.,-6.2),(9.,-7.5),(4.2,-8.9),(1.2,-10.4),(-1.2,-13.2),(-2.6,-17.2),
                  (-3.,-22.),(-2.6,-28.),(-1.6,-34.),(-.6,-41.),(0.,-49.),(.2,-58.),(.2,-72.),(.2,-100.)])
S0 = float(ARLANZON.cerca(4.3,-8.9)[0])       # the station of the bridge
PUENTE = ARLANZON.at(S0)[:2]
CRUCE = ARLANZON.at(S0)[2]-pi/2                # its bearing towards the city
puente = ejes(PUENTE,CRUCE)
PRESA = float(ARLANZON.cerca(-2.7,-26.6)[0])   # the weir
VADO = float(ARLANZON.cerca(-.3,-45.)[0])      # the stepping stones
FIN = S0+3.1                                   # the quay wall ends just below the bridge
SENDA = Linea([(5.35,-11.6),(5.2,-13.4),(3.5,-16.4),(2.1,-20.4),(1.9,-26.),(3.1,-32.),(4.5,-38.),(5.2,-46.),(5.9,-53.),(5.9,-72.),(5.9,-96.)])     # the walk on the south bank
SUR = Linea([(5.4,-12.),(8.4,-12.4),(14.,-12.1),(22.,-10.8),(34.,-8.6),(50.,-5.8)])                                                       # and upstream
ISLA = Linea([(-2.05,-7.9),(-2.15,-8.4),(-3.1,-9.4),(-5.,-11.),(-6.9,-14.2),(-7.7,-20.),(-7.9,-28.),(-7.3,-34.),(-6.1,-42.),(-5.1,-50.),(-5.,-60.),(-5.,-96.)])     # the Paseo de la Isla
RAMALES = [Linea(q) for q in (                                  # side paths through the lawns
    [(3.3,-17.5),(4.6,-18.),(6.4,-19.4),(9.4,-22.4),(13.4,-22.4),(19.,-20.),(27.,-20.6),(40.,-17.)], [(5.3,-42.4),(6.6,-42.3),(8.8,-42.8),(12.,-39.4),(16.6,-39.6),(22.,-36.4),(40.,-37.)],
    [(-8.15,-25.),(-9.3,-25.1),(-11.,-26.4),(-15.4,-25.4),(-20.,-27.4),(-40.,-25.)], [(-5.8,-46.6),(-7.,-46.9),(-9.,-48.2),(-13.6,-46.4),(-19.,-49.4),(-40.,-45.)])]
BORDE = Linea([(1.,-7.9),(-2.,-7.8),(-6.,-8.2),(-12.,-9.2),(-24.,-11.6),(-50.,-17.)])                                                     # where its park begins


def medio(s):
    """Half the width of the river."""
    return np.interp(s-S0,(-60.,-12.,0.,5.,14.,24.,36.,70.),(2.1,2.05,2.1,2.25,2.65,3.,3.1,3.2))


def nivel(s, o=0.):
    """The surface of the water: it drops at the weir, which crosses the river at a slant."""
    return ALTO+(BAJO-ALTO)*suave((s-PRESA+.3*np.asarray(o,float)+.12)/.5)


def malecon(s, k=0.):
    """A point k metres inland from the quay wall."""
    return ARLANZON.at(s,float(medio(s))+k)


def ribera(s, t, lado):
    """A point t metres inland from the water, 1 on the side of the city."""
    return ARLANZON.at(s,lado*(float(medio(s))+t))


def estacion(x):
    """The station of the river where its middle has this x, upstream of the bend."""
    i = np.argmax(ARLANZON.p[:,0] < x)
    (a,b), (p,q) = ARLANZON.p[i-1], ARLANZON.p[i]
    return float(ARLANZON.s[i-1]+(a-x)/(a-p)*ARLANZON.n[i-1])


# Gravel banks: middle station, half length, width, side.
GRAVAS = [(S0+7.6,3.6,1.5,-1), (S0+13.6,2.4,.9,1), (PRESA+5.2,3.2,1.5,1), (PRESA+10.6,2.8,1.,-1), (VADO+6.4,3.2,1.3,-1), (VADO+1.6,2.8,1.1,1), (S0-9.5,3.6,.9,-1)]


def grava(s, lado):
    """How far the gravel reaches from the water."""
    b = .16+.1*np.sin(1.7*s+lado)
    for m,l,w,e in GRAVAS:
        b = b+np.where(lado*e > 0,w*suave(1.15-np.abs(s-m)/l),0.)
    return b


def terreno(x, d):
    """Height of the banks, for numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s, o = ARLANZON.cerca(x,d)
    t, w = np.abs(o)-medio(s), nivel(s,o)
    b = grava(s,np.sign(o))
    prado = -.06+.035*np.sin(.9*x+.5*d)*np.sin(.6*d-.3*x)*suave((t-2.)/2.)+.55*suave((t-13.)/14.)
    talud = w+.1*np.clip(t/b,0.,1.)
    z = lerp(talud,prado,suave((t-b)/1.5))
    for line in (SENDA,SUR,ISLA):                              # level across the walks
        z = lerp(z,-.06,suave((.95-np.abs(line.cerca(x,d)[1]))/.4)*(t > .3))
    return np.where(t < 0,w-.42*suave(-t/.9),z)


def acera(x, d):
    """The paved city: level up to the squares, then up to the church."""
    return CATEDRAL[2]*suave((np.asarray(d,float)-.2)/2.6)


town = bd.City('Burgos',884,near=CERCA,far=98.,top=.4655,level=CATEDRAL[2]-.03,turn=.24,shrink=.4,cell=(7.6,6.4),storey=.36,pitch=.3,street=.46,
               haze=(.09,.5),paint=62.,start=1.)


@lru_cache(None)
def suelo(x, d):
    """What a tree, a wall or a person stands on."""
    s, o = (float(q) for q in ARLANZON.cerca(x,d))
    if o < 0 or (s > FIN and float(BORDE.cerca(x,d)[1]) < 0):
        return float(terreno(x,d))
    return town.ground(x,d) if d > CERCA else float(acera(x,d))


# --- Materials ----------------------------------------------------------------------------------------------------

for name,tone,shade,bump in (
        ('Hontoria','ddd1b9','c0b294',.016), ('Hontoria clara','ebe1cc','d2c4a8',.012), ('Hontoria gris','c6baa2','a1937a',.018), ('Tracería','eee4d0','d6c9af',.008),
        ('Sillar','d6c9af','ab9c80',.018), ('Sillar oscuro','b3a68e','85785f',.022), ('Sillar claro','eae1cd','cbbd9f',.014)):
    city_bond(surface(name,tone,.8,texture=(shade,(1.9,2.1,2.6),bump)),True)


def sillares(name, width=.42, height=.19):
    """Blocks set out along each wall by its normal, whatever its bearing."""
    nt = material(name).node_tree
    add, link, brick = nt.nodes.new, nt.links.new, nt.nodes['Brick Texture']
    brick.inputs['Brick Width'].default_value, brick.inputs['Row Height'].default_value = width,height
    place, split, side, unit, dot, up_, uv = (add('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','CombineXYZ','VectorMath','VectorMath','SeparateXYZ','CombineXYZ'))
    link(place.outputs['True Normal'],split.inputs[0])
    turn = add('ShaderNodeMath')
    turn.operation, turn.inputs[1].default_value = 'MULTIPLY',-1.
    link(split.outputs[1],turn.inputs[0])
    link(turn.outputs[0],side.inputs[0])
    link(split.outputs[0],side.inputs[1])
    unit.operation, dot.operation = 'NORMALIZE','DOT_PRODUCT'
    link(side.outputs[0],unit.inputs[0])
    link(place.outputs['Position'],dot.inputs[0])
    link(unit.outputs[0],dot.inputs[1])
    link(place.outputs['Position'],up_.inputs[0])
    link(dot.outputs['Value'],uv.inputs[0])
    link(up_.outputs[2],uv.inputs[1])
    link(uv.outputs[0],brick.inputs['Vector'])


for name in ('Hontoria','Hontoria clara','Hontoria gris','Tracería'):
    sillares(name,.21,.088)
for name in ('Sillar','Sillar oscuro','Sillar claro'):
    sillares(name,.3,.13)
for name,tone,shade in (
        ('Revoco blanco','f6f1e6','ddd3c2'), ('Revoco crema','f0e2c4','d6c29c'), ('Revoco hueso','ece6d8','cfc6b4'), ('Revoco rosa','e7c6b2','cba38d'),
        ('Revoco amarillo','ecd09a','cda970'), ('Revoco gris','d9d6cc','b7b2a6'), ('Revoco verde','cdd5bf','a9b299'), ('Revoco teja','d29a78','b0765a'),
        ('Medianera','dccdb2','b9a789'), ('Recercado','f3ecdd','d9cebb'), ('Cal','f7f2e8','ddd3c2'), ('Granito gris','aaa39a','847d75')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
TEJAS = [city_pantiles(name,tone,shade,rib=.1,course=.05) for name,tone,shade in
         (('Teja','bf6c47','88472f'), ('Teja vieja','a85e43','74402c'), ('Teja clara','cc8055','9a5a3c'), ('Teja parda','955841','66382b'))]
city_pantiles('Teja catedral','b8714f','84503a',rib=.075,course=.045)
city_bond(surface('Pizarra','5f6b78',.62,texture=('434d59',(1.2,1.4,2.1),.02)),course=.075)
city_paving(surface('Losa','cbbfa9',.8,texture=('a4977f',(1.6,1.8,2.),.01)),.42,.3,.18)
city_paving(surface('Losa clara','ddd3bf',.8,texture=('bdb198',(1.6,1.8,2.),.008)),.3,.3,.18)
surface('Arena','d9c39a',.92,texture=('b79d72',(2.6,2.6,2.6),.01))
surface('Senda','cdb98f',.92,texture=('ab946c',(2.6,2.6,2.6),.01))
surface('Carril','b2604a',.9,texture=('954c3a',(2.2,2.2,2.2),.005))
surface('Asfalto','74716f',.9,texture=('5e5b5b',(2.2,2.2,2.2),.006))
surface('Hierro','2c3134',.45,.35)
surface('Bronce','566b5a',.4,.55,('33453a',(3.,3.,2.),.012))
surface('Dorado','edbd5a',.3,.65)
surface('Madera','7c5638',.65,texture=('553922',(4.,4.,.6),.012))
surface('Madera blanca','fbf9f3',.5,texture=('e6e0d4',(3.,3.,3.),.005))
surface('Lona','fbf3e2',.7)
surface('Lona roja','a8332f',.7)
surface('Lona verde','3f6b52',.7)
surface('Canto','b9ad97',.85,texture=('8b8069',(1.6,1.6,1.6),.03))
surface('Musgo','8f9468',.9,texture=('6a7048',(2.4,2.4,2.4),.03))


def hierba(name, dark, light, stone, wet):
    """Turf, and gravel where the attribute Grava says so."""
    g = bd._Graph(surface(name,light,.92,texture=(dark,(1.3,1.3,2.2),.02)))
    turf = g.blend(g.node('MapRange',g.math('MULTIPLY_ADD',g.noise(3.4,4.),.55,g.math('MULTIPLY',g.noise(.36,2.),.45)),.36,.64,0.,1.).outputs[0],color(dark),color(light))
    pebbles = g.blend(g.node('MapRange',g.noise(6.5,2.),.4,.6,0.,1.).outputs[0],color(stone),color('8a7c62'))
    share = g.math('MULTIPLY_ADD',g.noise(1.9,4.),.7,g.math('SUBTRACT',g.node('Attribute',attribute_name='Grava').outputs['Fac'],.35))
    out = g.blend(g.node('MapRange',share,.42,.62,0.,1.).outputs[0],turf,pebbles)
    out = g.blend(g.node('Attribute',attribute_name='Mojado').outputs['Fac'],out,color(wet))
    g.set(g.bs.inputs['Base Color'],out)


hierba('Césped','5c7a37','809a48','d0c19d','7d7154')


# --- Local frames and grids -----------------------------------------------------------------------------------------


class Marco(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.pos, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.pos
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Marco) else p

    def add(self, vs, fs, m):
        x, d, z = self.pos
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def visto(self, a=0., margen=-12.):
        """Whether a wall whose outward normal is the front turned by a can be seen, also from the last tab."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > margen


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def manto(name, X, D, Z, keep, m, falda=None, **fields):
    """A height field over a grid, without the cells that keep leaves out. fields become vertex attributes.
    Where falda is true, a skirt closes the outer edge."""
    n = X.shape[1]
    idx = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i,j in zip(*np.nonzero(keep))]
    used = np.unique(idx)
    new = dict(zip(used.tolist(),range(len(used))))
    x, d, z = (q.ravel()[used].tolist() for q in (X,D,Z))
    if falda is not None:
        lados = {(a,b) for q in idx for a,b in zip(q,q[1:]+q[:1])}
        borde, p = falda.ravel(), city_parts()
        for a,b in lados:
            if (b,a) not in lados and borde[a] and borde[b]:
                (a,b), h = (new[a],new[b]), .12
                p.face([(x[a],d[a],z[a]),(x[a],d[a],z[a]-h),(x[b],d[b],z[b]-h),(x[b],d[b],z[b])],m)
        p.draw('Bank',0,0,0)
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],[tuple(new[k] for k in q) for q in idx],m,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set(
            'value',np.broadcast_to(values,X.shape).astype(np.float32).ravel()[used])
    return ob


def esquinas(q, how=np.maximum):
    """The highest (or lowest) corner of every cell of a grid."""
    return how(how(q[:-1,:-1],q[1:,:-1]),how(q[1:,1:],q[:-1,1:]))


def banda(name, line, s0, s1, across, m, step=.6):
    """A strip along a line. across lists (offset, height), either of them a number or a function."""
    ss, vs = pasos(s0,s1,step), []
    for s in ss:
        for o,z in across:
            x, d, _ = line.at(s,o(s) if callable(o) else o)
            vs.append(xyz(x,d,z(x,d) if callable(z) else z))
    n = len(across)
    return mesh(name,vs,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(ss)-1) for j in range(n-1)],m,True)


def cinta(p, line, s0, s1, across, ms, step=.5):
    """The same strip as a part of a batch. ms gives a material per face across, or one for all."""
    ss, n = pasos(s0,s1,step), len(across)
    rows = [[(*line.at(s,o(s) if callable(o) else o)[:2],z) for o,z in across] for s in ss]
    for a,b in zip(rows,rows[1:]):
        for j in range(n-1):
            p.face([a[j],a[j+1],b[j+1],b[j]],ms[j] if isinstance(ms,(list,tuple)) else ms)


def sobre(h):
    return lambda x, d: suelo(x,d)+h


# --- Ground and river -----------------------------------------------------------------------------------------------

group('10  •  Terreno y Arlanzón')


def tierra():
    X, D = np.meshgrid(np.arange(-40.,40.01,.5),np.concatenate((np.arange(-88.,-62.,1.),np.arange(-62.,-3.4,.5))),indexing='ij')
    s, o = ARLANZON.cerca(X,D)
    t, borde = np.abs(o)-medio(s), BORDE.cerca(X,D)[1]
    ancho = np.vectorize(lens.reach)(D)+5.
    prado = np.where(o < 0,1.,np.where(s > FIN+.3,-borde,-1.))
    keep = (esquinas(t,np.minimum) > 2.)&(esquinas(np.abs(X)-ancho,np.minimum) < 0.)&(esquinas(prado,np.minimum) > -.8)
    manto('Continuous park',X,D,terreno(X,D),keep,'Césped',(o > 0)&(t < 4.),Grava=0.,Mojado=0.)
    for lado in (-1,1):                                        # finer strips along the water
        cols = np.array([-1.3,-.7,-.35,-.12,.06,.22,.45,.8,1.2,1.7,2.3,3.])
        ss = np.array([q for q in pasos(6. if lado < 0 else FIN,ARLANZON.length-10.,.4) if abs(ARLANZON.at(q)[0]) < lens.reach(ARLANZON.at(q)[1])+7.])
        P = np.array([[ribera(float(q),float(c),lado)[:2] for c in cols] for q in ss])
        X, D = P[...,0], P[...,1]
        T, S = np.broadcast_to(cols,X.shape), np.broadcast_to(ss[:,None],X.shape)
        b = grava(S,float(lado))
        Z = terreno(X,D)-np.where(T > 2.8,.05,np.where(T > 2.,.015,0.))
        ob = manto('Bank',X,D,Z,np.ones((len(ss)-1,len(cols)-1),bool),'Césped',Grava=np.clip(1.5-T/np.maximum(b,.05),0.,1.),Mojado=suave((.16-T)/.2)*.8)
        if lado > 0:
            ob.data.flip_normals()


tierra()


def orla(k, s0=2., s1=FIN):
    """A line k metres inland from the quay wall, as d(x)."""
    q = sorted(malecon(float(s),k)[:2] for s in pasos(s0,s1,.25))
    return lambda x: float(np.interp(x,[a for a,_ in q],[b_ for _,b_ in q]))


def urbe(x, d):
    """Where the kit's city may stand."""
    return d > 9.3 or (x > 5.7 and d > 1.3+.1*(x-6.)) or (x < -8. and d > .4+.35*max(0.,x+11.))


PASO = S0-1.05                                                 # upstream of here the lower walk runs along the water
X_FIN, X_PASO = malecon(FIN)[0], malecon(PASO)[0]
alto, bajo = orla(.84), orla(.05)
p = city_parts()                                               # the paved city, from the quay or the park up to the first streets
xs = sorted(set(pasos(-42.,42.,1.))|{X_FIN,X_PASO}|set(pasos(-1.,5.,.25)))
for a,b in zip(xs,xs[1:]):
    m = (a+b)/2
    lim = alto if m > X_PASO else bajo if m > X_FIN else (lambda x: float(np.interp(-x,-BORDE.p[:,0],BORDE.p[:,1])))
    filas = [[lim(x)+(-.4-lim(x))*j/5 for j in range(6)]+[.3,1.1,1.9,2.8,6.,9.9] for x in (a,b)]
    for c,e,f,g in zip(filas[0],filas[1],filas[0][1:],filas[1][1:]):
        p.face([(x,d,float(acera(x,d))-(.045 if urbe(x,d) else .004)) for x,d in ((a,c),(b,e),(b,g),(a,f))],'Losa')
p.draw('Road bed',0,0,0)
p = city_parts()                                               # a kerb between the pavement and the park
cruce = float(BORDE.cerca(*ISLA.at(0.)[:2])[0])
for a,b,h in ((0.,cruce-.45,.03),(cruce-.45,cruce+.45,.004),(cruce+.45,46.,.03)):       # flush where the walk leaves
    cinta(p,BORDE,a,b,[(-.1,-.9),(-.1,h),(.03,h),(.03,-.02)],'Sillar claro')
p.draw('Bordillo del parque',0,0,0)


def arlanzon():
    """Shallow, clear water: pebbles show near the banks, foam below the weir and around the piers."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .11
    g.bs.inputs['Metallic'].default_value = .12
    tiefe = g.bs.inputs['Base Color'].links[0].from_socket
    ramp = tiefe.node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('2c5d50'),color('6b9a82')
    stones = g.blend(g.node('MapRange',g.noise(5.4,3.,(1.,1.6,1.)),.36,.64,0.,1.).outputs[0],color('6f7a4c'),color('b9ad78'))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('Attribute',attribute_name='Fondo').outputs['Fac'],tiefe,stones))
    out = g.nt.nodes['Material Output'].inputs['Surface']
    white = g.node('BsdfDiffuse',color('eff5f1')).outputs[0]
    grain = g.node('MapRange',g.noise(1.,2.8,(6.4,4.2,1.)),.26,.56,0.,1.).outputs[0]
    g.set(out,g.node('MixShader',g.math('MULTIPLY',g.node('Attribute',attribute_name='Espuma').outputs['Fac'],grain),
                     out.links[0].from_socket,white).outputs[0])
    ss = np.array(pasos(3.,S0-12.,.7)[:-1]+pasos(S0-12.,PRESA-1.6,.3)[:-1]+pasos(PRESA-1.6,PRESA+2.6,.1)[:-1]+pasos(PRESA+2.6,ARLANZON.length-14.,.32))
    k = np.linspace(-1.,1.,31)
    S = np.broadcast_to(ss[:,None],(len(ss),len(k)))
    O = k[None,:]*(medio(ss)+.34)[:,None]
    P = np.array([[ARLANZON.at(float(s),float(o))[:2] for o in row] for s,row in zip(ss,O)])
    X, D = P[...,0], P[...,1]
    inside = medio(S)-np.abs(O)
    fall = S-PRESA+.3*O
    b = grava(S,np.sign(O))
    fondo = (.9*suave(1.-inside/(.55+.75*b)))*np.where((S < FIN)&(O > 0),.25,1.)
    foam = np.clip(2.1*np.exp(-(np.maximum(0.,fall)/1.25)**1.1)*suave((fall+.26)/.2),0.,1.)
    lanes = .5+.5*np.sin(5.3*O+1.4*np.sin(1.1*fall))
    foam = np.maximum(foam,.85*lanes*np.exp(-(np.maximum(0.,fall-.8)/3.)**2)*(fall > .5))
    foam = np.maximum(foam,.5*np.exp(-((fall+.28)/.1)**2))
    for i in range(CANTOS):                                  # around the stepping stones
        x, d, _ = vado(i)
        foam = np.maximum(foam,.55*np.exp(-((X-x)**2+(D-d+.12)**2)/.045))
    for u in (-.72,.72):                                       # and the piers of the bridge
        for v in (-.75,.8):
            x, d = puente(u,v)
            foam = np.maximum(foam,.5*np.exp(-((X-x)**2+(D-d)**2)/.06))
    foam = np.maximum(foam,.3*np.exp(-(inside/.07)**2)*(.5+.5*np.sin(3.1*S+2.*np.sign(O))))
    Z = nivel(S,O)+.009*np.sin(1.9*X-2.6*D+np.sin(.8*X))+.005*np.sin(4.1*X+3.3*D)+.03*foam*np.sin(9.*O+3.*S)*(fall > 0)*(fall < 2.4)
    n = len(k)
    ob = mesh('Arlanzón',[xyz(*q) for q in zip(X.ravel().tolist(),D.ravel().tolist(),Z.ravel().tolist())],
              [(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(ss)-1) for j in range(n-1)],'Fjord',True)
    for label,values in (('Espuma',foam),('Fondo',fondo)):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.astype(np.float32).ravel())


CANTOS = 12


def vado(i):
    """The stepping stones, from the south bank to the park."""
    o = lerp(-1.,1.,i/(CANTOS-1))*(float(medio(VADO))+.12)
    return ARLANZON.at(VADO+.22*sin(1.1*i),o)


arlanzon()
for line,a,b,w,m in ((ISLA,0.,ISLA.length-6.,.38,'Senda'),(SUR,.2,SUR.length-2.,.46,'Senda')):
    banda('Towpath',line,a,b,[(-w-.07,sobre(-.06)),(-w,sobre(.03)),(0.,sobre(.04)),(w,sobre(.03)),(w+.07,sobre(-.06))],m,.5)
def ramal(h):
    """The surface of a side path: it dives under the walk that it leaves."""
    return lambda x, d: suelo(x,d)+h-(.07 if abs(SENDA.cerca(x,d)[1]) < .65 or abs(ISLA.cerca(x,d)[1]) < .42 else 0.)


for line in RAMALES:
    for a,b,k in ((0.,1.,.1),(1.,line.length-3.,.5)):
        banda('Towpath',line,a,b,[(-.37,sobre(-.06)),(-.3,ramal(.025)),(0.,ramal(.035)),(.3,ramal(.025)),(.37,sobre(-.06))],'Senda',k)
for a,b,m in ((-.42,.2,'Senda'),(.24,.62,'Carril')):           # walkers beside the river, bicycles on the red lane
    banda('Towpath',SENDA,.1,SENDA.length-6.,[(-b-.05,sobre(-.06)),(-b,sobre(.03)),(-(a+b)/2,sobre(.04)),(-a,sobre(.03)),(-a+.05,sobre(-.06))],m,.5)
b = city_parts()
for t_ in (-.44,.64):
    cinta(b,SENDA,.1,SENDA.length-8.,[(-t_-.022,.0),(-t_+.022,.0)],'Sillar claro')
b.vs = [(x,d,suelo(x,d)+.052) for x,d,_ in b.vs]
b.draw('Bordillos',0,0,0)

group('11  •  Muelle, puente y presa')


def baranda(p, line, s0, s1, k, z, h=.13, step=.13, m='Sillar claro'):
    """A stone balustrade k metres inland, on ground z."""
    ss = pasos(s0,s1,step)
    for i,s in enumerate(ss):
        x, d, a = line(s,k)
        q = Marco(p,x,d,z,a+pi)
        if i%9 == 0:
            q.block(0,0,.52*h,.075,.085,1.04*h,m)
            q.block(0,0,1.1*h,.095,.105,.14*h,m)
        else:
            q.vertical(0,0,.1*h,.86*h,.2*h,m,.12*h,5)
    for t0,t1,w in ((0.,.1*h,.034),(.86*h,h,.04)):
        rows = [[line(s,k+o)[:2]+(z+t,) for o,t in ((-w,t0),(-w,t1),(w,t1),(w,t0))] for s in ss[::4]+[ss[-1]]]
        for a,b in zip(rows,rows[1:]):
            for j in range(3):
                p.face([a[j],a[j+1],b[j+1],b[j]],m)


def fila(k):
    """An offset function for cinta, k metres inland from the wall."""
    return lambda s: float(medio(s))+k


p = city_parts()
E = -.27                                                       # the lower walk
cinta(p,ARLANZON,3.,PASO,[(fila(-.05),ALTO-.5),(fila(0.),E-.05)],'Sillar')
cinta(p,ARLANZON,3.,PASO,[(fila(0.),E-.05),(fila(-.05),E-.05),(fila(-.05),E+.02),(fila(.1),E+.02),(fila(.1),E),(fila(.76),E)],
      ['Sillar claro','Sillar claro','Sillar claro','Sillar claro','Losa clara'])
cinta(p,ARLANZON,3.,PASO,[(fila(.76),E),(fila(.76),.0),(fila(.73),.0),(fila(.73),.03),(fila(.9),.03),(fila(.9),-.02)],
      ['Sillar','Sillar claro','Sillar claro','Sillar claro','Sillar claro'])
cinta(p,ARLANZON,PASO,FIN,[(fila(-.05),ALTO-.5),(fila(0.),-.03),(fila(-.05),-.03),(fila(-.05),.03),(fila(.12),.03),(fila(.12),-.02)],
      ['Sillar','Sillar claro','Sillar claro','Sillar claro','Sillar claro'])
for s,a in ((PASO,1),(FIN,-1)):                               # the ends of the two walls
    q = [malecon(s,k)[:2]+(z,) for k,z in (((0.,E),(.76,E),(.76,.03),(0.,.03)) if a > 0 else ((-.05,ALTO-.5),(1.2,ALTO-.5),(1.2,.0),(0.,.03)))]
    p.face(q if a > 0 else q[::-1],'Sillar')
baranda(p,malecon,8.,PASO,.8,.03)
baranda(p,malecon,PASO+.1,S0-.62,.04,.03)
baranda(p,malecon,S0+.62,FIN-.05,.04,.03)
p.draw('Malecón',0,0,0)

LUZ, MEDIA = 1.44, .56                                         # from pier to pier, and half the width of the bridge


def rasante(u):
    """The road rises a little towards the middle of the bridge."""
    return .2-.17*(abs(u)/3.1)**2


def puente_de_piedra(b, um, cruce):
    """Three flat arches with rounded cutwaters. u runs towards the city, v downstream."""
    q = Marco(b,*um,0.,cruce)
    r, spring, rise = .61,-.58,.5
    rad = (r*r+rise*rise)/(2*rise)
    def intrados(u):
        for c in (-LUZ,0.,LUZ):
            if abs(u-c) < r:
                return spring+sqrt(rad*rad-(u-c)**2)-rad+rise
        return None
    cortes = sorted({-3.1,3.1}|{c+r*k/7 for c in (-LUZ,0.,LUZ) for k in range(-7,8)}|{-2.6,2.6})
    for u,w in zip(cortes,cortes[1:]):
        if w-u < 1e-6:
            continue
        hueco = intrados((u+w)/2)
        def z(k):
            return -1.3 if hueco is None else (intrados(k) or spring)
        for s in (-1,1):
            def cara(o, y0, y1, m, z0=None, z1=None):
                k = [(u,s*(MEDIA+o),y0(u)),(w,s*(MEDIA+o),y0(w)),(w,s*(MEDIA+(z1 or o)),y1(w)),(u,s*(MEDIA+(z1 or o)),y1(u))]
                q.face(k if s < 0 else k[::-1],m)
            cara(0.,z,lambda k: rasante(k)-.1,'Sillar')
            cara(.035,lambda k: rasante(k)-.1,lambda k: rasante(k)-.03,'Sillar claro')      # a string course
            cara(.035,lambda k: rasante(k)-.03,lambda k: rasante(k)-.02,'Sillar claro',z1=.001)
            cara(0.,lambda k: rasante(k)-.02,lambda k: rasante(k)+.135,'Sillar')
            k = [(u,s*(MEDIA-.09),rasante(u)+.135),(w,s*(MEDIA-.09),rasante(w)+.135),(w,s*(MEDIA-.09),rasante(w)),(u,s*(MEDIA-.09),rasante(u))]
            q.face(k if s < 0 else k[::-1],'Sillar')
            for y0,y1,a,c in ((.025,.025,.135,.17),(-.115,.025,.17,.17),(-.115,-.115,.17,.135)):       # the coping
                k = [(u,s*(MEDIA+y1),rasante(u)+a),(w,s*(MEDIA+y1),rasante(w)+a),(w,s*(MEDIA+y0),rasante(w)+c),(u,s*(MEDIA+y0),rasante(u)+c)]
                if y0 < 0 and y1 < 0:
                    k = [(u,s*(MEDIA+y0),rasante(u)+a),(w,s*(MEDIA+y0),rasante(w)+a),(w,s*(MEDIA+y0),rasante(w)+c),(u,s*(MEDIA+y0),rasante(u)+c)]
                q.face(k if s < 0 else k[::-1],'Sillar claro')
            if hueco is not None:                              # the ring of voussoirs
                for a,c,o0,o1 in ((0.,.085,.03,.03),(.085,.085,.03,0.)):
                    k = [(u,s*(MEDIA+o0),z(u)+a),(w,s*(MEDIA+o0),z(w)+a),(w,s*(MEDIA+o1),z(w)+c),(u,s*(MEDIA+o1),z(u)+c)]
                    q.face(k if s < 0 else k[::-1],'Sillar claro')
        if hueco is not None:
            q.face([(u,-MEDIA-.03,z(u)),(u,MEDIA+.03,z(u)),(w,MEDIA+.03,z(w)),(w,-MEDIA-.03,z(w))],'Sillar oscuro')
        for v0,v1,h,m in ((-MEDIA+.09,-.29,.02,'Losa clara'),(-.29,.29,0.,'Asfalto'),(.29,MEDIA-.09,.02,'Losa clara')):
            q.face([(u,v0,rasante(u)+h),(w,v0,rasante(w)+h),(w,v1,rasante(w)+h),(u,v1,rasante(u)+h)],m)
        for y,s in ((-.29,-1),(.29,1)):
            k = [(u,y,rasante(u)),(w,y,rasante(w)),(w,y,rasante(w)+.02),(u,y,rasante(u)+.02)]
            q.face(k[::-1] if s < 0 else k,'Sillar claro')
    q.face([(-3.1,v,w) for v,w in ((MEDIA,-.3),(-MEDIA,-.3),(-MEDIA,rasante(3.1)+.02),(MEDIA,rasante(3.1)+.02))],'Sillar claro')
    for u in (-LUZ/2,LUZ/2):                                   # piers with rounded cutwaters under a cap
        for c in (-r-.001,r+.001):
            y = u+(LUZ/2-r)*(1 if c > 0 else -1)
            k = [(y,-MEDIA,-1.4),(y,MEDIA,-1.4),(y,MEDIA,spring),(y,-MEDIA,spring)]
            q.face(k if c > 0 else k[::-1],'Sillar oscuro')
        for s in (-1,1):                                       # and the abutments below
            k = [(s*(LUZ+r),-MEDIA,-1.4),(s*(LUZ+r),MEDIA,-1.4),(s*(LUZ+r),MEDIA,spring),(s*(LUZ+r),-MEDIA,spring)]
            if u > 0:
                q.face(k if s < 0 else k[::-1],'Sillar oscuro')
            nariz = [(u+.125*cos(a),s*(MEDIA-.01+.25*sin(a))) for a in (pi*i/8 for i in range(9))]
            nariz = nariz if s > 0 else nariz[::-1]
            for (a,c),(e,f_) in zip(nariz,nariz[1:]):
                q.face([(a,c,-1.4),(e,f_,-1.4),(e,f_,-.36),(a,c,-.36)],'Sillar claro')
                q.face([(a,c,-.36),(e,f_,-.36),(u,s*(MEDIA-.01),-.12)],'Sillar claro')
    for u in (-2.05,-2.6,2.05,2.6):                            # blocks at both ends of the parapet
        for s in (-1,1):
            if abs(u) > 2.5:
                q.block(u*1.17,s*(MEDIA-.045),rasante(3.05)+.1,.16,.16,.32,'Sillar claro')
                lathe(q,u*1.17,s*(MEDIA-.045),[(rasante(3.05)+.26,.1),(rasante(3.05)+.29,.1),(rasante(3.05)+.38,.02)],'Sillar claro',4,pi/4)
    return q


b = city_parts()
puente_de_piedra(b,PUENTE,CRUCE)
lathe(b,*puente(-3.6,0.),[(-.5,1.),(.012,1.)],'Losa clara',28)      # a round place where the walks meet
b.draw('Puente de Santa María',0,0,0)


def presa(b):
    """A low weir of cut stones with gaps for the water, and boulders at its foot."""
    r = Random(77)
    w = float(medio(PRESA))
    n = 15
    for i in range(n):
        o = lerp(-w-.1,w+.1,(i+.5)/n)
        x, d, a = ARLANZON.at(PRESA-.3*o-.34,o)
        low = i%3 == 1
        q = Marco(b,x,d,ALTO,a+pi/2)
        q.block(0,0,-.2+(-.03 if low else .035),2*w/n+.02,.34,.4,'Musgo' if low else 'Sillar')
    for i in range(34):
        o = r.uniform(-w,w)
        f = r.uniform(.35,2.2)
        x, d, a = ARLANZON.at(PRESA-.3*o+f,o)
        k = r.uniform(.07,.17)*(1.2 if f < 1. else .9)
        lathe(b,x,d,[(BAJO-.2,1.1*k),(BAJO+.35*k,k),(BAJO+.8*k,.62*k),(BAJO+k,.15*k)],r.choice(('Canto','Sillar oscuro','Musgo')),7,r.uniform(0,3),stretch=r.uniform(.6,.95))
    for lado in (-1,1):                                        # and along the banks
        for s in pasos(S0-20.,ARLANZON.length-34.,.5):
            if lado > 0 and s < FIN+.4 or r.random() < .35:
                continue
            x, d, _ = ribera(s+r.uniform(-.2,.2),r.uniform(-.22,.16),lado)
            k, z = r.uniform(.05,.13), float(nivel(s))
            lathe(b,x,d,[(z-.15,1.1*k),(z+.3*k,k),(z+.75*k,.6*k),(z+.95*k,.12*k)],r.choice(('Canto','Canto','Sillar oscuro','Musgo')),6,r.uniform(0,3),stretch=r.uniform(.6,1.))
    for i in range(CANTOS):
        x, d, a = vado(i)
        z = BAJO+.1
        frieze(Marco(b,x,d,z,a+r.uniform(-.2,.2)),0,0,[(-.4,.36,.3),(.0,.36,.3),(.03,.32,.26)],'Sillar claro')


b = city_parts()
presa(b)
b.draw('Presa y pasaderas',0,0,0)

# --- The cathedral ----------------------------------------------------------------------------------------------------

group('12  •  Catedral de Santa María')
PIEDRA, CLARA, SOMBRA, CALADO, TEJADO = 'Hontoria','Hontoria clara','Hontoria gris','Tracería','Teja catedral'
C8, T8 = cos(pi/8), tan(pi/8)
VIDRIOS = ('smoke','cool','smoke','honey','smoke','curtain')


def catedral(u, v, z=0.):
    """A point of the cathedral, in its own metres, on the map of the scene."""
    x, d = ejes(CATEDRAL[:2],EJE,K)(u,v)
    return x, d, CATEDRAL[2]+K*z


def ojiva(u, z, w, h, n=5, k=1.):
    """Outline of a pointed opening with its sill at z. k is the radius of the arcs in widths."""
    r = k*w
    a = acos((r-w/2)/r)
    s = z+h-r*sin(a)
    right = [(u+w/2-r+r*cos(a*i/n),s+r*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def hoja(f, u, y, z, w, h, m, n=5, k=1.):
    f.face([(a,y,b) for a,b in ojiva(u,z,w,h,n,k)],m)


def jamba(f, u, y, z, w, h, b, e, m=CLARA, n=5, k=1.):
    """A moulding of width b around a pointed opening, standing e out of the wall."""
    lines = [o[1:]+o[:1] for o in (ojiva(u,z,w,h,n,k),ojiva(u,z,w+2*b,h+1.5*b,n,k))]
    n = len(lines[0])
    f.add([(a,y-s,c) for line,s in ((0,0.),(0,e),(1,e),(1,0.)) for a,c in lines[line]],
          [(q*n+j,(q+1)*n+j,(q+1)*n+j+1,q*n+j+1) for q in range(3) for j in range(n-1)],m)


def roseta(f, u, y, z, r, b, m=CALADO, steps=12, e=.3):
    archivolt(f,u,y,z,r-b,r-b,b,e,m,steps,0,tau)


def ventanal(f, u, y, z, w, h, luces=2, glass=None, k=1.):
    """A traceried window: glass, mullions, circles in the head, a moulding and a sill."""
    hoja(f,u,y-.1,z,w,h,glass or azar.choice(VIDRIOS),5,k)
    jamba(f,u,y,z,w,h,.42,.55,CLARA,5,k)
    f.block(u,y-.3,z-.25,w+1.4,.9,.45,CLARA)
    foot = h-.8*w*sqrt(k)
    for i in range(1,luces):
        f.block(u+(i/luces-.5)*w,y-.26,z+foot/2,.24,.28,foot,CALADO)
    roseta(f,u,y-.42,z+foot+.2*w,.23*w,.22,CALADO,10)
    if luces > 2:
        for s in (-1,1):
            roseta(f,u+s*.26*w,y-.42,z+foot-.06*w,.13*w,.18,CALADO,8)


def santo(q, x, y, z, h, m=CLARA):
    """A statue."""
    lathe(q,x,y,[(z,.15*h),(z+.45*h,.115*h),(z+.7*h,.17*h),(z+.82*h,.07*h),(z+.86*h,.09*h),(z+.95*h,.08*h),(z+h,.02*h)],m,6)


def pinaculo(t, x, y, z, w, h, m=CLARA, turn=0., garfios=3):
    """A pinnacle with small gables, crockets and a finial."""
    q = Marco(t,x,y,z,turn)
    q.block(0,0,.2*h,w,w,.4*h,m)
    frieze(q,0,0,[(.38*h,1.35*w,1.35*w),(.42*h,1.35*w,1.35*w),(.46*h,.8*w,.8*w),(.93*h,.16*w,.16*w)],m)
    for i in range(garfios):
        k = .54+.36*i/max(1,garfios)
        r = .4*w*(1.-(k-.46)/.5)+.1*w
        q.block(0,0,k*h,2.7*r,.36*r,.26*w,m)
        q.block(0,0,k*h,.36*r,2.7*r,.26*w,m)
    lathe(q,0,0,[(.92*h,.1*w),(.955*h,.32*w),(h,.06*w)],m,5)


def torrecilla(t, x, y, z, r, h, m=CLARA, turn=pi/8, luz=True):
    """An octagonal turret with slits, a crown of gables and a crocketed spire."""
    q = Marco(t,x,y,z,0.)
    lathe(q,0,0,[(0.,1.12*r),(.03*h,1.12*r),(.05*h,r),(.42*h,r),(.44*h,1.32*r),(.475*h,1.32*r),(.5*h,.84*r),(.93*h,.12*r),(.95*h,.36*r),(.975*h,.3*r),(h,.04*r)],m,8,turn)
    for k in range(8):
        g = Marco(q,0,0,0,k*pi/4+turn-pi/8)
        if luz and k%2 == 0 and g.visto():
            hoja(g,0,-r*C8-.05,.09*h,.42*r,.28*h,'reveal',3)
        g = Marco(q,0,0,0,k*pi/4+turn)
        if k%2:
            for i in range(4):
                a = .55+.09*i
                e = lerp(.84,.12,(a-.5)/.43)*r
                g.block(0,-e-.1*r,a*h,.2*r,.46*r,.2*r,m)
        g.block(0,-1.2*r,.5*h,.26*r,.26*r,.1*h,m)


def pretil(f, u0, u1, y, z, h, m=CALADO, step=1.3):
    """A pierced parapet along v = y."""
    n = max(1,round(abs(u1-u0)/step))
    u, L = (u0+u1)/2, abs(u1-u0)
    f.block(u,y,z+.1*h,L,.34,.2*h,m)
    f.block(u,y,z+.92*h,L,.42,.16*h,m)
    for i in range(n+1):
        f.block(u0+(u1-u0)*i/n,y,z+.53*h,.26,.24,.66*h,m)


def estribo(f, u, y, w, tramos, m=PIEDRA, slope=1.2):
    """A buttress on the wall v = y. tramos lists (height, projection) from the ground up."""
    o = [(y,-4.),(y-tramos[0][1],-4.)]
    for (h,e),(_,g) in zip(tramos,[*tramos[1:],(0.,0.)]):
        o += [(y-e,h),(y-g,h+slope*(e-g))]
    n = len(o)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in o],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def arbotante(f, u, y0, z0, y1, z1, w=.85, canto=1., n=6):
    """A flying buttress from (y0, z0) on the pier up to (y1, z1) on the wall."""
    ps = [(lerp(y0,y1,i/n),lerp(z0,z1,i/n)) for i in range(n+1)]
    lo = [(y,z-canto-2.*(1-sqrt(1-(1-i/n)**2))) for i,(y,z) in enumerate(ps)]
    for (a,c),(e,g),(p,r),(s,t) in zip(ps,ps[1:],lo,lo[1:]):
        f.face([(u-w/2,a,c),(u+w/2,a,c),(u+w/2,e,g),(u-w/2,e,g)],CLARA)
        f.face([(u+w/2,p,r),(u-w/2,p,r),(u-w/2,s,t),(u+w/2,s,t)],PIEDRA)
        f.face([(u-w/2,p,r),(u-w/2,a,c),(u-w/2,e,g),(u-w/2,s,t)],PIEDRA)
        f.face([(u+w/2,a,c),(u+w/2,p,r),(u+w/2,s,t),(u+w/2,e,g)],PIEDRA)


def dosaguas(q, u0, u1, l, h, rise, m, wall, *, vuelo=.6, verga=.2, canto=.4, trim=CLARA, ends=(True,True)):
    """A gabled roof with its ridge along u, from u0 to u1 over a body l deep."""
    k, B = 2*rise/l, l/2+vuelo
    A = [u0-(verga if ends[0] else 0.),u1+(verga if ends[1] else 0.)]
    e, top = h-k*vuelo, h+rise
    for s in (-1,1):
        a, c = A[::1 if s < 0 else -1]
        q.face([(a,s*B,e),(c,s*B,e),(c,0,top),(a,0,top)],m)
        q.face([(a,s*B,e-canto),(c,s*B,e-canto),(c,s*B,e),(a,s*B,e)],trim)
    for s,on,u,U in ((-1,ends[0],u0,A[0]),(1,ends[1],u1,A[1])):
        if on:
            tri = [(u,-s*l/2,h),(u,s*l/2,h),(u,0,top)]
            q.face(tri,wall)
            for t in (-1,1):
                v = [(U,t*B,e-canto),(U,0,top-canto),(U,0,top),(U,t*B,e)]
                q.face(v if t*s < 0 else v[::-1],trim)
    q.tube((A[0],0,top),(A[1],0,top),.3*canto,trim,n=5)


def cornisa(t, z, w, l, e=.55, m=CLARA):
    """A moulding around a rectangular body."""
    frieze(t,0,0,[(z-.35,w,l),(z,w+2*e,l+2*e),(z+.35,w+2*e,l+2*e),(z+.6,w,l)],m)


def aguja(t, z0, z1, R):
    """An openwork spire: eight ribs with crockets, cross pieces and tracery. The sky shows through."""
    def lado(z):
        k = (z1-z)/(z1-z0)
        return .26+(R-.26)*(.93*k+.07*k*k)
    def punto(u, z):
        return u, -lado(z)+.04, z
    def aro(f, z, s, g=.2, n=8):
        pts = [punto(s*cos(tau*j/n+.39),z+s*sin(tau*j/n+.39)) for j in range(n)]
        for a,c in zip(pts,pts[1:]+pts[:1]):
            f.tube(a,c,g,CALADO,n=4)
    zs = [lerp(z0,z1,q) for q in (0.,.175,.33,.47,.595,.705,.8,.88,.945)]
    for k in range(8):
        f, g = Marco(t,0,0,0,k*pi/4), Marco(t,0,0,0,k*pi/4+pi/8)
        for a,c in zip((0.,.3,.6),(.3,.6,1.)):
            a, c = lerp(z0,z1,a), lerp(z0,z1,c)
            g.tube((0,-lado(a)/C8,a),(0,-lado(c)/C8,c),.4-.0065*(a-z0),CLARA,.4-.0065*(c-z0),n=5)
        for i in range(17):
            z = lerp(z0,z1,.03+.92*i/17)
            w = .5-.016*i
            g.block(0,-lado(z)/C8-.36,z,.5*w,.95*w,.8*w,CLARA)
        for i,(a,c) in enumerate(zip(zs,zs[1:])):
            r, q = lado(a), lado(c)
            f.tube((-r*T8,-r,a),(r*T8,-r,a),.27-.014*i,CALADO,n=4)
            w, h, m = (r+q)*T8, c-a, (a+c)/2
            if i == 0:                                         # two lights under a circle
                f.tube(punto(0.,a),punto(0.,a+.46*h),.17,CALADO,n=4)
                for s in (-1,1):
                    f.tube(punto(s*.9*r*T8,a+.3*h),punto(s*.45*r*T8,a+.52*h),.16,CALADO,n=4)
                    f.tube(punto(s*.45*r*T8,a+.52*h),punto(0.,a+.3*h),.16,CALADO,n=4)
                aro(f,a+.74*h,.2*h,.17)
            elif i%2 or i > 5:
                aro(f,m,.4*min(w,h),.19-.01*i)
            else:
                for s in (-1,1):
                    f.tube(punto(s*.96*r*T8,a),punto(-s*.96*q*T8,c),.17-.008*i,CALADO,n=4)
    zg = lerp(z0,z1,.8)                                        # the little gallery near the top
    r = lado(zg)/C8
    lathe(t,0,0,[(zg-.5,r),(zg,r+.75),(zg+.3,r+.75),(zg+.3,r)],CLARA,8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        t.block((r+.6)*cos(a),(r+.6)*sin(a),zg+.8,.24,.24,1.,CALADO)
    lathe(t,0,0,[(zg+1.2,r+.66),(zg+1.45,r+.66),(zg+1.45,r+.42),(zg+1.2,r+.42)],CALADO,8,pi/8,caps=False)
    lathe(t,0,0,[(z1-1.6,.34),(z1-.4,.3),(z1,.85),(z1+.5,.85),(z1+.8,.3),(z1+1.3,.62),(z1+1.7,.5),(z1+2.6,.06)],CLARA,8,pi/8)


def torre(t):
    """One of the two west towers: three storeys, a gallery with pinnacles and the spire of Juan de Colonia."""
    A = 9.8
    t.block(0,0,22.,A,A,52.,PIEDRA)
    for z,e in ((8.6,.5),(20.4,.6),(32.6,.6),(47.2,.9)):
        cornisa(t,z,A,A,e)
    for k in range(4):
        f = Marco(t,0,0,0,k*pi/2)
        if not f.visto():
            continue
        y = -A/2
        ventanal(f,0,y,10.,2.4,8.6,2,'smoke')
        ventanal(f,0,y,22.4,4.4,8.4,3,'smoke')
        for u in (-1.75,1.75):                                 # the tall belfry lights
            hoja(f,u,y-.08,34.4,2.3,10.6,'reveal',5)
            jamba(f,u,y,34.4,2.3,10.6,.38,.6)
            f.block(u,y-.3,38.2,.24,.3,7.6,CALADO)
            roseta(f,u,y-.4,43.,.62,.2,CALADO,8)
        for s in (-1,1):                                       # a steep gable over them
            q = [(s*3.6,44.),(s*3.1,44.),(0.,49.4),(0.,50.4)]
            polygon(f,q if s < 0 else q[::-1],y-.75,.5,CLARA)
        for u in (-3.55,0.,3.55):
            santo(f,u,y-.7,35.6 if u else 37.4,3.,CLARA)
        pretil(f,-A/2-.6,A/2+.6,y-.6,48.,2.2)
    for u in (-1,1):
        for v in (-1,1):
            for z0,z1,w in ((-4.,20.4,3.2),(20.4,34.,2.8),(34.,48.,2.4)):
                t.block(u*A/2,v*A/2,(z0+z1)/2,w,w,z1-z0+.02*w,PIEDRA)
                frieze(t,u*A/2,v*A/2,[(z1-.5,w,w),(z1-.2,w+.7,w+.7),(z1+.2,w+.7,w+.7),(z1+.7,w-.5,w-.5)],CLARA)
            pinaculo(t,u*A/2,v*A/2,48.4,1.9,12.6)
            for a,c in ((1.7,0.),(0.,1.7)):
                pinaculo(t,u*(A/2-a*1.),v*(A/2-c*1.),48.4,.8,7.4,garfios=2)
    lathe(t,0,0,[(47.6,4.9/C8),(50.6,4.6/C8),(51.,4.9/C8),(51.5,4.9/C8),(51.6,4.2/C8)],CLARA,8,pi/8)
    aguja(t,51.4,78.4,4.15)                                   # 81 m to the finial, so that it clears the time card


def poniente(M):
    """The middle of the west front: portal, rose, the gallery of the kings and the Virgin on the balustrade."""
    M.block(4.6,0,14.,9.2,18.,36.,PIEDRA)
    f = Marco(M,0.,0.,0.,-pi/2)
    for w,h,e in ((8.6,13.6,1.4),(7.2,12.4,.9),(5.8,11.2,.5)):
        jamba(f,0,0,.4,w,h,.7,e)
    hoja(f,0,-.08,.4,5.8,11.2,CLARA)
    quad(f,0,-.2,.4,4.4,5.6,'Madera')
    f.block(0,-.4,15.8,17.4,1.1,.7,CLARA)
    jamba(f,0,0,16.6,10.2,13.,.6,.8,CLARA,6,.8)
    f.face([(4.1*cos(tau*i/20),-.1,23.4+4.1*sin(tau*i/20)) for i in range(20)],'honey')
    roseta(f,0,-.3,23.4,4.6,.6,CLARA,20,.5)
    for s in (0.,pi/3):                                        # a star of two triangles
        for i in range(3):
            a, c = s+pi/2+tau*i/3, s+pi/2+tau*(i+1)/3
            f.tube((4.*cos(a),-.35,23.4+4.*sin(a)),(4.*cos(c),-.35,23.4+4.*sin(c)),.17,CALADO,n=4)
    f.block(0,-.5,31.,17.4,1.3,.8,CLARA)
    for u in (-3.9,3.9):                                       # two great lights with four kings each
        hoja(f,u,-.1,32.2,6.2,9.2,'reveal',6)
        f.block(u,.4,36.6,7.8,.9,10.6,PIEDRA)
        jamba(f,u,0,32.2,6.2,9.2,.5,.8,CLARA,6)
        for i in range(4):
            santo(f,u+(i-1.5)*1.5,-.6,32.3,3.4)
        for i in (-1,0,1):
            f.block(u+i*1.56,-.3,35.6,.26,.3,6.6,CALADO)
        roseta(f,u,-.45,38.9,1.2,.26,CALADO,10)
    f.block(0,-.4,42.,17.4,1.4,.7,CLARA)
    pretil(f,-8.4,8.4,-.5,42.3,2.1,step=.9)
    santo(f,0,-.6,43.,4.6)
    for u in (-1.8,1.8):
        santo(f,u,-.6,43.,2.8)
    for u in (-8.2,8.2):
        pinaculo(f,u,-.4,42.,1.2,8.6)


def naves(M):
    """Nave, choir, aisles and transept with their flying buttresses."""
    M.block(47.,0,12.,78.,13.6,32.,PIEDRA)
    M.block(55.2,0,12.05,12.6,59.6,32.1,PIEDRA)
    M.block(30.,0,5.,38.,30.,18.,PIEDRA)
    M.block(74.,0,5.,24.8,30.,18.,PIEDRA)
    dosaguas(M,9.,86.,13.6,28.,4.4,TEJADO,PIEDRA,ends=(False,False))
    T = Marco(M,55.2,0,0,pi/2)
    dosaguas(T,-28.8,28.8,12.6,28.1,4.2,TEJADO,PIEDRA,ends=(False,True))
    for u0,u1,n in ((11.,48.9,6),(61.5,86.,4)):
        M.face([(u0,-15.5,14.),(u1,-15.5,14.),(u1,-6.8,18.4),(u0,-6.8,18.4)],TEJADO)
        M.block((u0+u1)/2,-15.2,13.9,u1-u0,1.,.7,CLARA)
        pretil(M,u0,u1,-15.4,14.2,1.4)
        M.block((u0+u1)/2,-7.1,27.6,u1-u0,.9,.7,CLARA)
        pretil(M,u0,u1,-7.2,28.,1.6)
        w = (u1-u0)/n
        for i in range(n):
            ventanal(M,u0+(i+.5)*w,-6.8,19.4,3.6,7.6,2 if i%2 else 3)
            if i:
                u = u0+i*w
                estribo(M,u,-15.,1.7,((20.6,2.6),))
                pinaculo(M,u,-16.4,20.2,1.35,9.6)
                arbotante(M,u,-15.,20.4,-6.8,26.4)
                M.block(u,-7.3,24.,1.2,1.1,9.,PIEDRA)
                pinaculo(M,u,-7.3,28.4,.9,6.6)


def cabecera(M):
    """The apse with its ambulatory, five sides each."""
    def corona(r, z):
        return [(86.+r*sin(pi*i/5),-r*cos(pi*i/5),z) for i in range(6)]
    rings(M,[corona(15.,-4.),corona(15.,13.6)],PIEDRA)
    rings(M,[corona(15.,13.4),corona(15.6,13.7),corona(15.6,14.2)],CLARA)
    rings(M,[corona(6.8,12.),corona(6.8,28.)],PIEDRA)
    rings(M,[corona(6.8,27.4),corona(7.4,27.7),corona(7.4,28.2)],CLARA)
    for a,c,e,g in zip(corona(15.4,14.2),corona(15.4,14.2)[1:],corona(6.8,18.4)[1:],corona(6.8,18.4)):
        M.face([a,c,e,g],TEJADO)
    borde = corona(7.4,28.2)
    for a,c in zip(borde,borde[1:]):
        M.face([a,c,(86.2,0,32.4)],TEJADO)
    for i in range(5):
        a = pi*(i+.5)/5
        f = Marco(M,86.+6.8*cos(pi/10)*sin(a),-6.8*cos(pi/10)*cos(a),0.,a)
        if f.visto():
            ventanal(f,0,0,19.4,2.6,7.4,2,'smoke')
            pretil(f,-2.1,2.1,-.3,28.2,1.5)
    for i in range(1,4):
        a = pi*i/5
        g = Marco(M,86.+15.*sin(a),-15.*cos(a),0.,a)
        if g.visto():
            estribo(g,0,.3,1.7,((20.4,2.6),))
            pinaculo(g,0,-1.2,20.,1.35,9.4)
            arbotante(g,0,0.,20.2,8.2,26.4)


def sarmental(M):
    """The front of the south transept: a stair, the portal of the Sarmental, the rose and an open gallery with angels."""
    f = Marco(M,55.2,-29.8)
    n, w, D, z0, z1 = 13, 15.6, 8.6, -3.8, 1.6
    for i in range(n):
        a, c = lerp(z0,z1,i/n), lerp(z0,z1,(i+1)/n)
        y, e = -1.1-D*(1-i/n), -1.1-D*(1-(i+1)/n)
        f.face([(-w/2,y,a),(w/2,y,a),(w/2,y,c),(-w/2,y,c)],SOMBRA)
        f.face([(-w/2,y,c),(w/2,y,c),(w/2,e if i < n-1 else 0.,c),(-w/2,e if i < n-1 else 0.,c)],CLARA)
    for s in (-1,1):
        q = [(0.,-6.),(0.,z1+1.1),(-1.,z1+1.1),(-1.1-D,z0+1.4),(-2.2-D,z0+1.4),(-2.2-D,-6.)]
        a, c = sorted((s*w/2,s*(w/2+1.1)))
        k = len(q)
        f.add([(u,v,z) for u in (a,c) for v,z in q],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],PIEDRA)
        lathe(f,(a+c)/2,-1.7-D,[(z0+1.4,.5),(z0+2.2,.75),(z0+3.,.5),(z0+3.4,.1)],CLARA,8)
    for w,h,e,m in ((9.8,13.4,1.7,CLARA),(8.6,12.3,1.25,PIEDRA),(7.4,11.2,.8,CLARA),(6.2,10.1,.4,PIEDRA)):
        jamba(f,0,0,1.6,w,h,.62,e,m,6)
    hoja(f,0,-.08,1.6,6.2,10.1,CLARA,6)
    for s in (-1,1):
        quad(f,s*1.35,-.2,1.6,2.1,4.4,'Madera')
        for i in range(3):                                     # apostles in the jambs
            santo(f,s*(3.55+.62*i),-.75-.45*i,4.4,2.3)
        for i,u in enumerate((1.05,2.05)):                     # the evangelists at their desks
            santo(f,s*u,-.5,7.6 if i else 7.7,1.5)
        santo(f,s*.85,-.5,9.6,1.1)
    f.block(0,-.5,4.,.5,.8,4.8,CLARA)
    santo(f,0,-.95,3.6,2.6)                                    # a bishop between the doors
    f.block(0,-.4,6.6,5.8,.7,.35,CLARA)
    for i in range(12):
        santo(f,(i-5.5)*.46,-.62,6.7,.95)
    santo(f,0,-.65,7.7,2.4)                                    # Christ in his glory
    roseta(f,0,-.4,9.,1.15,.18,CLARA,12)
    f.block(0,-.5,16.2,13.,1.3,.8,CLARA)
    pretil(f,-6.2,6.2,-1.,16.6,1.2,step=.9)
    # The rose under its arch.
    jamba(f,0,0,17.,10.2,12.2,.6,.9,CLARA,7,.72)
    f.face([(4.3*cos(tau*i/24),-.1,23.2+4.3*sin(tau*i/24)) for i in range(24)],'honey')
    roseta(f,0,-.35,23.2,4.85,.6,CLARA,24,.6)
    roseta(f,0,-.45,23.2,1.25,.24,CALADO,12)
    roseta(f,0,-.42,23.2,3.15,.18,CALADO,20)
    for i in range(16):
        a = tau*i/16+.1
        f.tube((1.1*cos(a),-.35,23.2+1.1*sin(a)),(3.1*cos(a),-.35,23.2+3.1*sin(a)),.11,CALADO,n=4)
        if i%2:
            roseta(f,3.7*cos(a),-.42,23.2+3.7*sin(a),.55,.14,CALADO,8)
    f.block(0,-.5,30.,13.,1.4,.8,CLARA)
    f.block(0,.54,31.4,12.6,1.2,10.,PIEDRA)
    for i in range(4):                                         # the gallery above the roof
        u = (i-1.5)*3.05
        hoja(f,u,-.08,30.6,2.5,5.2,'reveal',5)
        jamba(f,u,0,30.6,2.5,5.2,.26,.6)
        f.block(u,-.25,32.2,.2,.26,3.2,CALADO)
        roseta(f,u,-.4,34.4,.55,.16,CALADO,8)
        for s in (-1,1):
            santo(f,u+s*.62,-.5,30.7,2.4)
    f.block(0,-.2,36.6,13.4,1.5,.6,CLARA)
    pretil(f,-6.2,6.2,-.4,36.9,1.9,step=1.)
    for i in range(5):
        pinaculo(f,(i-2)*3.05,-.4,36.9,.72,5.6 if i%4 else 4.8)
    for s in (-1,1):                                           # the turrets on both sides
        lathe(f,s*7.7,.9,[(-4.,2.7),(1.,2.7),(1.5,2.2),(37.,2.05)],PIEDRA,8,pi/8)
        for z in (9.,16.2,23.,30.):
            lathe(f,s*7.7,.9,[(z-.4,2.15),(z,2.65),(z+.4,2.65),(z+.7,2.15)],CLARA,8,pi/8)
        torrecilla(f,s*7.7,.9,36.6,2.1,12.4)
        for z in (10.,24.):
            santo(f,s*7.7,-1.7,z,3.)


def cimborrio(M):
    """The lantern of Juan de Vallejo: two octagonal storeys full of statues, turrets at the corners, a crown of pinnacles."""
    t = Marco(M,55.2,0.)
    t.block(0,0,31.2,14.6,14.6,11.,PIEDRA)
    cornisa(t,36.2,14.6,14.6,.5)
    for i,(z0,z1,R) in enumerate(((36.4,43.8,6.9),(43.8,51.,6.4))):
        lathe(t,0,0,[(z0,R/C8),(z1,R/C8)],PIEDRA,8,pi/8)
        lathe(t,0,0,[(z1-.6,R/C8),(z1-.2,R/C8+.75),(z1+.25,R/C8+.75),(z1+.3,R/C8)],CLARA,8,pi/8)
        half = R*T8
        for k in range(8):
            f = Marco(t,0,0,0,k*pi/4)
            if f.visto():
                for u in (-1.2,1.2):
                    hoja(f,u,-R-.08,z0+1.3,1.55,4.9,'honey' if (k+i)%3 == 0 else 'smoke',5)
                    jamba(f,u,-R,z0+1.3,1.55,4.9,.26,.5)
                    f.block(u,-R-.25,z0+2.8,.18,.24,3.,CALADO)
                    roseta(f,u,-R-.35,z0+4.7,.42,.14,CALADO,8)
                    for s in (-1,1):                           # little gables
                        q = [(u+s*1.12,z0+5.5),(u+s*.86,z0+5.5),(u,z0+6.9),(u,z0+7.5)]
                        polygon(f,q if s < 0 else q[::-1],-R-.62,.32,CLARA)
                for u in (-2.35,0.,2.35):
                    santo(f,u,-R-.5,z0+1.6,2.5)
                f.block(0,-R-.3,z0+.8,2*half-.6,.8,.5,CLARA)
                pretil(f,-half,half,-R-.4,z1+.3,1.5,step=.9)
            g = Marco(t,0,0,0,k*pi/4+pi/8)
            if g.visto(margen=-90.):
                g.block(0,-R/C8-.15,(z0+z1)/2+.3,1.25,1.3,z1-z0+.6,PIEDRA)
                pinaculo(g,0,-R/C8-.2,z1+.5,1.05,9. if i else 5.2,garfios=4 if i else 2)
    lathe(t,0,0,[(51.2,6.),(52.6,4.6),(54.,2.2),(54.6,.9),(56.6,.6),(57.,1.),(57.4,.9),(59.4,.08)],CLARA,8,pi/8)
    for u in (-1,1):
        for v in (-1,1):
            q = Marco(t,u*7.6,v*7.6)
            lathe(q,0,0,[(20.,1.2),(25.,2.2),(43.8,2.05)],PIEDRA,8,pi/8)
            for z in (30.,36.4):
                lathe(q,0,0,[(z-.4,2.1),(z,2.6),(z+.4,2.6),(z+.7,2.1)],CLARA,8,pi/8)
            for k in range(8):
                g = Marco(q,0,0,0,k*pi/4)
                if g.visto() and k%2 == 0:
                    hoja(g,0,-2.1,37.6,.95,4.6,'reveal',4)
                    santo(g,0,-2.4,31.4,2.8)
            torrecilla(q,0,0,43.6,2.05,13.8)


def condestable(M):
    """The chapel of the Constables of Castile: an octagon with two rows of windows and eight tall pinnacles."""
    t, R = Marco(M,97.5,0.), 8.7
    lathe(t,0,0,[(-4.,R/C8+.7),(1.2,R/C8+.7),(1.7,R/C8),(30.4,R/C8)],PIEDRA,8,pi/8)
    for z,e in ((13.6,.5),(17.2,.5),(30.2,.8)):
        lathe(t,0,0,[(z-.4,R/C8),(z,R/C8+e),(z+.4,R/C8+e),(z+.7,R/C8)],CLARA,8,pi/8)
    for k in range(8):
        f, g = Marco(t,0,0,0,k*pi/4), Marco(t,0,0,0,k*pi/4+pi/8)
        if f.visto():
            ventanal(f,0,-R,5.,2.5,7.4,2,'smoke')
            ventanal(f,0,-R,18.6,3.6,9.6,2,'honey')
            for s in (-1,1):                                   # a gable with crockets over the upper window
                q = [(s*2.5,26.2),(s*2.05,26.2),(0.,31.),(0.,32.)]
                polygon(f,q if s < 0 else q[::-1],-R-.8,.4,CLARA)
                santo(f,s*2.75,-R-.5,18.8,2.6)
            f.face([(a,-R-.12,c) for a,c in ((-.9,16.6),(-.9,14.8),(0.,14.),(.9,14.8),(.9,16.6))],CLARA)
            pretil(f,-R*T8,R*T8,-R-.4,30.8,1.8,step=1.)
        if g.visto(margen=-90.):
            g.block(0,-R/C8-.4,14.6,2.,1.9,37.2,PIEDRA)
            for z in (13.6,24.,33.):
                frieze(g,0,-R/C8-.4,[(z-.4,2.,1.9),(z,2.6,2.5),(z+.35,2.6,2.5),(z+.8,1.7,1.6)],CLARA)
            santo(g,0,-R/C8-1.6,25.2,3.)
            torrecilla(g,0,-R/C8-.4,33.2,1.35,14.4)
    lathe(t,0,0,[(30.8,R/C8-.8),(34.6,.9),(35.4,.9),(37.6,.08)],SOMBRA,8,pi/8)


def capillas(M):
    """The chapels between the west front and the transept."""
    q = Marco(M,16.2,-24.4)                                    # the Holy Christ
    q.block(0,0,4.,9.2,18.4,16.,PIEDRA)
    dosaguas(Marco(q,0,0,0,pi/2),-9.2,9.2,9.2,12.,2.5,TEJADO,PIEDRA)
    f = Marco(q,0,-9.2)
    ventanal(f,0,0,2.4,3.,7.4,2,'smoke')
    for s in (-1,1):
        estribo(f,s*4.2,.2,1.4,((9.6,1.6),))
        pinaculo(f,s*4.2,-.4,9.6,1.1,6.4)
    f = Marco(q,-4.6,0,0,-pi/2)
    for u in (-5.6,0.,5.6):
        ventanal(f,u,0,4.,2.,5.8,2)
    q = Marco(M,28.6,-22.3)                                    # the Presentation, with a tall octagon
    q.block(0,0,6.5,13.,13.,21.,PIEDRA)
    cornisa(q,16.6,13.,13.)
    for k in range(4):
        f = Marco(q,0,0,0,k*pi/2)
        if f.visto():
            ventanal(f,0,-6.5,3.4,3.6,10.4,3,'smoke')
            pretil(f,-6.4,6.4,-6.6,17.2,1.4)
            for s in (-1,1):
                estribo(f,s*5.9,-6.4,1.4,((13.,1.5),))
    for u in (-1,1):
        for v in (-1,1):
            pinaculo(q,u*6.3,v*6.3,16.8,1.3,8.6)
    lathe(q,0,0,[(16.,5.4/C8),(24.2,5.4/C8)],PIEDRA,8,pi/8)
    lathe(q,0,0,[(23.8,5.4/C8),(24.2,5.9/C8),(24.6,5.9/C8)],CLARA,8,pi/8)
    lathe(q,0,0,[(24.6,5.8/C8),(27.6,.8),(28.,.8),(30.4,.06)],TEJADO,8,pi/8)
    for k in range(8):
        f, g = Marco(q,0,0,0,k*pi/4), Marco(q,0,0,0,k*pi/4+pi/8)
        if f.visto():
            ventanal(f,0,-5.4,18.2,1.9,4.8,2,'honey' if k%2 else 'smoke')
            pretil(f,-2.2,2.2,-5.6,24.6,1.1)
        pinaculo(g,0,-5.9,20.,.8,8.6,garfios=2)
    q = Marco(M,41.6,-21.6)                                    # St Henry, with two small lanterns
    q.block(0,0,4.4,11.8,12.6,16.8,PIEDRA)
    cornisa(q,12.6,11.8,12.6)
    f = Marco(q,0,-6.3)
    pretil(f,-5.8,5.8,-.3,13.1,1.4)
    for s in (-1,1):
        ventanal(f,s*2.9,0,2.6,2.6,7.6,2,'smoke')
        lathe(q,s*2.9,0,[(12.,2.3/C8),(17.4,2.3/C8),(17.5,2.7/C8),(17.9,2.7/C8),(18.6,2.3),(19.6,1.5),(20.2,.6),(21.4,.5),(21.8,.8),(23.,.06)],CLARA,8,pi/8)
        for k in (0,-1,1,-2):
            g = Marco(q,s*2.9,0,0,k*pi/4)
            hoja(g,0,-2.36,13.8,1.,2.8,'honey' if s > 0 else 'smoke',4)
        for v in (-6.2,6.2):
            pinaculo(q,s*5.8,v,12.8,1.,6.)
    estribo(f,0,.2,1.3,((11.,1.4),))
    pinaculo(f,0,-.5,11.,1.,6.2)


def claustro(M):
    """The cloister in the south-east: great traceried windows between buttresses, turrets at the corners."""
    u, v, A, B, H = 81.6,-36.6,18.4,11.4,14.6
    def anillo(rows, m):
        rings(M,[[(u+a*r,v+c*r,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for r,z in rows],m,False)
    anillo([(A,-4.),(A,H)],PIEDRA)
    anillo([(A,H-.5),(A+.6,H-.1),(A+.6,H+.3),(A,H+.3)],CLARA)
    anillo([(A-.4,H+.3),(B+3.4,H+2.4),(B,H)],TEJADO)
    anillo([(B,H),(B,-1.)],PIEDRA)
    M.face([(u+a*B,v+c*B,-1.) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))],'Césped')
    for k in (0,-1):
        f = Marco(M,u,v,0.,k*pi/2)
        for i in range(5):
            w = (i-2)*2*A/5.4
            ventanal(f,w,-A,5.,4.8,8.6,3,'smoke' if i%2 else 'cool')
            hoja(f,w,-A-.1,-3.4,3.6,6.4,'reveal',5)
            jamba(f,w,-A,-3.4,3.6,6.4,.35,.5)
            if i:
                e = w-A/5.4
                estribo(f,e,-A+.2,1.4,((4.,2.2),(12.4,1.6)))
                pinaculo(f,e,-A-.7,12.6,1.1,7.6)
        f.block(0,-A-.3,4.,2*A,.8,.5,CLARA)
        pretil(f,-A,A,-A-.3,H+.3,1.4)
    for a in (-1,1):
        for c in (-1,1):
            lathe(M,u+a*A,v+c*A,[(-4.,2.1),(14.4,1.9)],PIEDRA,8,pi/8)
            torrecilla(M,u+a*A,v+c*A,14.4,1.7,12.4)


for name,parts in (('Naves y crucero',(naves,cabecera,capillas)),('Torres',(poniente,)),('Cimborrio',(cimborrio,sarmental)),('Condestable y claustro',(condestable,claustro))):
    b = city_parts()
    M = Marco(b,*CATEDRAL,EJE,K)
    for part in parts:
        part(M)
    if name == 'Torres':
        for v in (-13.8,13.8):
            torre(Marco(M,5.6,v))
    b.draw('Catedral • '+name,0,0,0)

# --- The Arch of St Mary ------------------------------------------------------------------------------------------------

group('13  •  Arco de Santa María')


def almenas(q, u, v, z, r, n, m='Hontoria clara', h=.13, a0=0., a1=tau):
    """Battlements around a round tower."""
    for i in range(n):
        a = a0+(a1-a0)*(i+.5)/n
        g = Marco(q,u,v,z,a)
        g.block(0,-r+.03,h/2,.62*tau*r/n*(a1-a0)/tau,.07,h,m)
        g.block(0,-r+.03,h+.012,.7*tau*r/n*(a1-a0)/tau,.09,.024,m)


def cubo(q, u, v, r, z0, z1, zc, m='Hontoria'):
    """A round tower: a battered foot, string courses and a corbelled parapet."""
    lathe(q,u,v,[(z0,1.1*r),(z0+.14,1.1*r),(z0+.2,r),(zc,.97*r)],m,20)
    for z in (.36,.68):
        z = lerp(z0,zc,z)
        lathe(q,u,v,[(z-.025,.98*r),(z,r+.035),(z+.03,r+.035),(z+.06,.98*r)],'Hontoria clara',20)
    lathe(q,u,v,[(zc-.09,.97*r),(zc,r+.075),(z1,r+.075),(z1+.001,r-.02),(zc+.02,r-.03)],'Hontoria clara',20)
    n = max(7,round(26*r))
    for i in range(n):
        g = Marco(q,u,v,0,tau*i/n)
        g.block(0,-r-.045,zc-.085,.045,.07,.09,'Hontoria clara')
    almenas(q,u,v,z1,r+.075,max(6,round(17*r)))


def nicho(q, u, z, w, h, figura, grande=False):
    """A shell niche with a statue between little columns."""
    s = h-w/2
    out = [(u-w/2,z),(u+w/2,z)]+[(u+w/2*cos(pi*i/8),z+s+w/2*sin(pi*i/8)) for i in range(9)]
    q.face([(a,-.034,b) for a,b in out],'Hontoria gris')
    archivolt(q,u,-.075,z+s,w/2,w/2,.028,.05,'Hontoria clara',8)
    for k in range(5):                                         # the ribs of the shell
        a = pi*(k+1)/6
        q.tube((u,-.045,z+s),(u+.44*w*cos(a),-.045,z+s+.44*w*sin(a)),.007,'Hontoria clara',n=3)
    q.block(u,-.085,z-.022,w+.05,.13,.045,'Hontoria clara')
    k = figura
    lathe(q,u,-.1,[(z,.17*k),(z+.4*k,.125*k),(z+.66*k,.19*k),(z+.79*k,.075*k),(z+.83*k,.095*k),(z+.93*k,.085*k),(z+k,.02*k)],'Tracería',8)
    if grande:                                                 # a crown and a sceptre
        lathe(q,u,-.1,[(z+.95*k,.09*k),(z+1.04*k,.11*k)],'Dorado',7)
    q.tube((u+.2*k,-.14,z+.02),(u+.17*k,-.14,z+.72*k),.008,'Hontoria clara',n=4)


def arco_de_santa_maria(b):
    """The gate of 1536-1553: a small white castle with an altarpiece of six heroes over the archway."""
    q = Marco(b,*ARCO,0.,GIRO,1.02)
    W, L, H = .88,1.05,2.36                                    # half the middle part, its depth and height
    r, s = .37,.6                                              # the archway
    way = [(r*cos(pi*i/12),s+r*sin(pi*i/12)) for i in range(13)]
    for y,flip in ((0.,False),(L,True)):                       # front and back around the opening
        def cara(k, m='Hontoria'):
            q.face([(u,y,z) for u,z in (k[::-1] if flip else k)],m)
        cara([(-W,-.1),(-r,-.1),(-r,s),(-W,s)])
        cara([(r,-.1),(W,-.1),(W,s),(r,s)])
        for (u,z),(a,c) in zip(way,way[1:]):
            cara([(a,c),(u,z),(u,1.06),(a,1.06)])
        for e in (-1,1):
            k = [(e*r,s),(e*W,s),(e*W,1.06),(e*r,1.06)]
            cara(k if e > 0 else k[::-1])
        cara([(-W,1.06),(W,1.06),(W,H),(-W,H)])
    for (u,z),(a,c) in zip(way,way[1:]):                       # the vault and the walls of the passage
        q.face([(u,0.,z),(u,L,z),(a,L,c),(a,0.,c)][::-1],'Hontoria gris')
    for e in (-1,1):
        k = [(e*r,0.,-.1),(e*r,L,-.1),(e*r,L,s),(e*r,0.,s)]
        q.face(k if e < 0 else k[::-1],'Hontoria gris')
        k = [(e*W,0.,-.1),(e*W,L,-.1),(e*W,L,H),(e*W,0.,H)]
        q.face(k if e > 0 else k[::-1],'Hontoria')
    q.face([(-W,0,H),(W,0,H),(W,L,H),(-W,L,H)],'Hontoria gris')
    for k,o,e in ((0,.0,.1),(1,.07,.07),(2,.14,.045)):         # three rings of voussoirs
        archivolt(q,0,-e,s,r+o,r+o,.068,e,'Hontoria clara' if k != 1 else 'Hontoria',14)
        for i in (-1,1):
            q.block(i*(r+o+.034),-e/2,s/2-.05,.066,e,s+.1,'Hontoria clara' if k != 1 else 'Hontoria')
    q.block(0,-.09,s+r+.1,.13,.1,.2,'Hontoria clara')          # the keystone
    for e in (-1,1):                                           # mace-bearers with the arms of the city
        u = e*.71
        polygon(q,[(u-.09,.66),(u-.08,.55),(u,.49),(u+.08,.55),(u+.09,.66),(u+.09,.8),(u-.09,.8)],-.04,.035,'Hontoria clara')
        lathe(q,u,-.045,[(.8,.03),(.84,.05),(.88,.05),(.9,.02)],'Hontoria clara',7)
        lathe(q,u,-.05,[(.92,.03),(.98,.028),(1.02,.036),(1.045,.014),(1.06,.02),(1.08,.004)],'Tracería',6)
    # The altarpiece: two rows of three niches between columns, cornices above and below.
    for z,e,h in ((1.08,.13,.05),(1.56,.12,.045),(2.04,.15,.06)):
        q.block(0,-e/2,z,1.5,e,h,'Hontoria clara')
        q.block(0,-e/2-.02,z+h/2+.012,1.56,e+.04,.024,'Tracería')
    for z,h in ((1.13,.4),(1.61,.4)):
        for u in (-.7,-.245,.245,.7):
            lathe(q,u,-.075,[(z,.042),(z+.04,.042),(z+.055,.028),(z+.16,.036),(z+h-.06,.025),(z+h-.045,.04),(z+h,.045)],'Tracería',8)
        for i,u in enumerate((-.472,0.,.472)):
            nicho(q,u,z+.02,.3 if u else .34,.37,.3 if u else .33,not u and z > 1.5)
    # A great arch with the Guardian Angel, holding a model of the city, under the battlements.
    archivolt(q,0,-.11,2.1,.2,.2,.045,.1,'Tracería',12)
    q.face([(.2*cos(pi*i/12),-.03,2.1+.2*sin(pi*i/12)) for i in range(13)],'Hontoria gris')
    lathe(q,0,-.09,[(2.09,.04),(2.17,.034),(2.21,.045),(2.235,.018),(2.245,.024),(2.27,.004)],'Tracería',7)
    for e in (-1,1):
        q.face([(e*.02,-.08,2.2),(e*.12,-.07,2.26),(e*.1,-.07,2.13)][::e],'Tracería')
    q.block(0,-.045,H-.03,2*W+.1,.13,.05,'Hontoria clara')
    for i in range(9):                                         # battlements between the turrets
        u = (i-4)*.165
        if abs(u) > .2:
            q.block(u,-.03,H+.075,.1,.09,.15,'Hontoria clara')
            q.block(u,-.03,H+.16,.12,.11,.025,'Tracería')
    # The little temple with the Virgin and Child.
    q.block(0,.02,H+.06,.38,.24,.12,'Hontoria clara')
    for u in (-.14,.14):
        q.vertical(u,-.06,H+.12,H+.4,.026,'Tracería',.021,8)
        q.block(u,.08,H+.26,.05,.06,.28,'Hontoria clara')
    q.block(0,.1,H+.26,.26,.03,.28,'Hontoria gris')
    lathe(q,0,-.03,[(H+.12,.055),(H+.24,.042),(H+.3,.055),(H+.33,.024),(H+.345,.03),(H+.38,.006)],'Tracería',8)
    q.block(0,0,H+.42,.42,.26,.04,'Hontoria clara')
    polygon(q,[(-.21,H+.44),(.21,H+.44),(0,H+.56)],-.13,.24,'Hontoria clara')
    lathe(q,0,0,[(H+.55,.02),(H+.58,.035),(H+.62,.012),(H+.72,.004)],'Dorado',6)
    # The two great towers, and the four small turrets that grow out of the corners.
    for e in (-1,1):
        cubo(q,e*1.2,.16,.43,-.1,1.94,1.8)
        for z in (.52,1.24):
            g = Marco(q,e*1.2,.16,0,e*.25)
            quad(g,0,-.436,z,.075,.2,'reveal')
            for a in (-1,1):
                g.block(a*.055,-.43,z+.1,.025,.05,.24,'Hontoria clara')
            g.block(0,-.43,z+.225,.15,.055,.03,'Hontoria clara')
        for y,top in ((-.02,2.62),(L-.05,2.74)):
            lathe(q,e*.86,y,[(1.62,.02),(1.72,.09),(1.86,.165),(top-.12,.16)],'Hontoria',14)
            lathe(q,e*.86,y,[(top-.17,.16),(top-.1,.2),(top,.2),(top+.001,.13)],'Hontoria clara',14)
            lathe(q,e*.86,y,[(1.99,.165),(2.02,.185),(2.05,.165)],'Hontoria clara',14)
            almenas(q,e*.86,y,top,.2,7,h=.1)
            quad(Marco(q,e*.86,y,0,0),0,-.168,2.2,.05,.17,'reveal')
        # The lower wings behind the towers.
        q.block(e*1.36,.72,.72,.62,.66,1.64,'Hontoria')
        q.block(e*1.36,.72,1.56,.68,.72,.05,'Hontoria clara')
        for i in range(3):
            q.block(e*(1.14+.22*i),.4,1.64,.11,.08,.12,'Hontoria clara')


b = city_parts()
arco_de_santa_maria(b)
b.draw('Arco de Santa María',0,0,0)
plots.reserve(*ejes(ARCO,GIRO)(0.,.5),3.5,1.5,GIRO,fixed=True)

# --- Houses -------------------------------------------------------------------------------------------------------------

group('14  •  Casas y paseo')
CLAROS = ('Revoco blanco','Revoco crema','Revoco blanco','Revoco hueso','Revoco amarillo','Revoco gris','Revoco blanco','Revoco rosa','Cal','Revoco verde')
VIEJOS = ('Revoco crema','Revoco teja','Revoco blanco','Revoco amarillo','Revoco rosa','Revoco gris','Revoco hueso','Revoco verde')
PANES = ('cool','smoke','cool','curtain','smoke','cool','honey','curtain','amber','cool')
r = Random(1931)


def vano(f, u, y, z, w, h, trim='Recercado', fine=1, glass=None):
    """A window in the wall v = y."""
    quad(f,u,y-.012,z-.03,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass or r.choice(PANES))
    if fine > 1:
        f.block(u,y-.035,z+h+.05,w+.12,.07,.04,trim)
        f.block(u,y-.028,z+h/2,.022,.014,h,'Madera blanca')


def balcon(f, u, y, z, w, h=.2, out=.15):
    """A slab with an iron railing."""
    f.block(u,y-out/2,z-.018,w,out,.036,'Recercado')
    f.block(u,y-out+.01,z+h,w,.02,.02,'Hierro')
    n = max(4,round(w/.1))
    for i in range(n+1):
        quad(f,u+w*(i/n-.5),y-out+.01,z,.014,h,'Hierro')
    for s in (-1,1):
        f.block(u+s*w/2,y-out/2,z+h,.018,out,.02,'Hierro')


def mirador(f, u, y, z, w, s, levels, out=.19, m='Madera blanca'):
    """A stack of white glazed bays in front of the wall v = y, one per floor of height s."""
    n = max(2,round(w/.17))
    f.block(u,y-out/2,z+levels*s/2,w,out,levels*s,m)
    for j in range(levels):
        low, glass = z+j*s, r.choice(('cool','smoke','cool','curtain','honey','cool'))
        for i in range(n):
            a = u+((i+.5)/n-.5)*(w-.03)
            quad(f,a,y-out-.008,low+.27*s,(w-.03)/n-.034,.6*s,glass)
        for k in (-1,1):
            a = u+k*(w/2+.008)
            f.face([(a,y-out/2-k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.87*s),(a,y-out/2-k*.33*out,low+.87*s)],glass)
        f.block(u,y-out/2-.01,low,w+.05,out+.03,.035,'Recercado')
    f.block(u,y-out/2-.02,z+levels*s+.015,w+.09,out+.07,.05,'Recercado')


def tejado(q, w, l, h, rise, m, wall, over=.13, verge=.02):
    """A gabled roof with its ridge along u."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-.05),(s*A,-s*B,e-.05),(s*A,-s*B,e),(-s*A,-s*B,e)],'Recercado')
        q.face([(s*A,-s*B,e-.05),(-s*A,-s*B,e-.05),(-s*A,-s*b,h-.05),(s*A,-s*b,h-.05)],'Recercado')
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.05),(s*A,0,top-.05),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)


def copete(q, w, l, h, rise, m, over=.13, u=0., v=0.):
    """A hipped roof."""
    W, L = w+2*over, l+2*over
    e = max(.06,W-L) if W > L else max(.06,L-W)
    frieze(q,u,v,[(h-.05,W,L),(h,W,L)],'Recercado')
    frieze(q,u,v,[(h,W,L),(h+rise,*((e,.06) if W > L else (.06,e)))],m)


def chimenea(q, u, v, z0, z1, w=.16):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,r.choice(('Cal','Revoco teja','Revoco crema')))
    q.block(u,v,z1,w*1.3,w*1.55,.04,'Granito gris')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.05,.06,.06,.08,'Teja vieja')


PLANES = {1:('b','m'), 2:('bb','mb','mm','bm','vb'), 3:('bmb','mbm','mbm','bbb','mmm'), 4:('mbbm','bmmb','mmmm','vbbv'), 5:('mbbbm','bmbmb','mbmbm'), 6:('mbbbbm','bmbbmb')}


def fachada(f, w, y, floors, s, plan, trim='Recercado', fine=2, shop=True):
    """One letter per bay: m glazed stack, b balcony, v window. An arcade of shops and doors below."""
    n = len(plan)
    t = w/n
    tone = r.choice(('Lona','Lona roja','Lona verde'))
    quad(f,0,y-.006,-.2,w,s+.2,'Sillar claro' if shop else 'Revoco hueso')
    for i in range(n):
        u = (i+.5)*t-w/2
        if shop:
            quad(f,u,y-.014,.03,.78*t,.78*s,r.choice(('Hierro','Madera','Madera')))
            quad(f,u,y-.022,.07*s,.66*t,.62*s,r.choice(('honey','cool','smoke','cool','amber')))
            if r.random() < .3:
                f.face([(u-.4*t,y-.01,.95*s),(u-.4*t,y-.28,.77*s),(u+.4*t,y-.28,.77*s),(u+.4*t,y-.01,.95*s)],tone)
        else:
            vano(f,u,y,.25*s,.3*t,.5*s,trim)
    f.block(0,y-.02,s,w,.05,.045,trim)
    for i in range(n):
        u = (i+.5)*t-w/2
        if plan[i] == 'm':
            mirador(f,u,y,1.06*s,min(.8*t,.62),s*(floors-1.14)/(floors-1),floors-1)
            continue
        for j in range(1,floors):
            vano(f,u,y,(j+.13)*s,min(.42*t,.25),(.64 if j < floors-1 else .5)*s,trim,fine)
            if plan[i] == 'b' and fine > 1 and (j < floors-1 or floors < 4):
                balcon(f,u,y,(j+.11)*s,.7*t)


def casa(p, x, d, z, w, l, turn, floors, wall, roof, plan, *, k=.72, s=.5, rear=None, flank=(), hip=False, stacks=1, fine=2, shop=True, rise=None):
    """A house, w x l in its own scale around (x, d), whose front looks towards -v. flank lists side walls on a street, -1 left and 1 right."""
    q, h = Marco(p,x,d,z,turn,k), floors*s
    trim = 'Recercado' if wall not in ('Revoco blanco','Cal') else 'Revoco crema'
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    if q.visto():
        fachada(q,w,-l/2,floors,s,plan,trim,fine,shop)
    for side in (1,-1):
        f = Marco(q,0,0,0,side*pi/2)
        if not f.visto():
            continue
        if side in flank:
            n = max(1,min(6,round(l/.68)))
            fachada(f,l,-w/2,floors,s,r.choice(PLANES[n]),trim,fine,shop)
        elif fine:
            quad(f,0,-w/2-.006,0,l,h,'Medianera')
            for j in range(1,floors):
                if r.random() < .5:
                    vano(f,r.choice((-.25,.25))*l,-w/2-.004,(j+.25)*s,.16,.25)
    rise = rise or .19*l
    if hip:
        copete(q,w,l,h,rise,roof)
    else:
        tejado(q,w,l,h,rise,roof,wall)
        if fine > 1 and r.random() < .35:
            b = h+.4*rise
            q.block(0,-.2*l,b+.1,.4,.5,.34,wall)
            quad(q,0,-.2*l-.262,b+.04,.24,.17,r.choice(('cool','smoke','honey')))
            q.face([(-.27,-.2*l-.36,b+.25),(.27,-.2*l-.36,b+.25),(.27,-.2*l+.5,b+.42),(-.27,-.2*l+.5,b+.42)],roof)
    for i in range(stacks):
        chimenea(q,(.3 if i else -.33)*w*r.uniform(.75,1.05),r.uniform(.1,.24)*l,h+.1,h+rise+r.uniform(.12,.3))
    return q


def hilera(p, seed, a, b, widths=(1.,1.7), *, l=2.3, k=.72, floors=(4,5,5), flank=(0,0), tones=CLAROS, plans=None, fine=2, hips=.06, gap=0., shop=True):
    """Terraced houses from a to b with their fronts to the right of the way."""
    global r
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    cuts = [0.]
    while cuts[-1] < L-.75*widths[1]:
        cuts.append(cuts[-1]+r.uniform(*widths))
    cuts = [c*L/cuts[-1] for c in cuts]
    tone, roof = None, None
    for i,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        m, w = (lo+hi)/2, hi-lo
        tone, roof = r.choice([v for v in tones if v != tone]), r.choice([v for v in TEJAS if v != roof])
        deep, o = l*k*r.uniform(.93,1.06), r.uniform(0.,.05)
        x, d = a[0]+m*cos(t)-(deep/2+o)*sin(t), a[1]+m*sin(t)+(deep/2+o)*cos(t)
        if r.random() < gap or not plots.fits(x,d,.86*w,.86*deep,t):
            continue
        plots.reserve(x,d,w,deep,t,fixed=True)
        town.reserve(x,d,w+.4,deep+.4,t)
        ends = tuple(e for e,on in ((-1,flank[0] and i == 0),(1,flank[1] and i == len(cuts)-2)) if on)
        n = max(1,min(6,round(w/k/.58)))
        casa(p,x,d,suelo(x+deep/2*sin(t),d-deep/2*cos(t)),(w-.015)/k,deep/k,t,r.choice(floors),tone,roof,r.choice((plans or PLANES)[n]),k=k,flank=ends,
             fine=fine,hip=bool(ends) or r.random() < hips,stacks=r.choice((1,1,2)),shop=shop)


for u,v,w,l in ((52.,0.,112.,42.),(55.,0.,18.,66.),(82.,-37.,42.,42.),(28.,-24.,38.,22.)):      # the cathedral and its cloister
    x, d, _ = catedral(u,v)
    plots.reserve(x,d,w*K+.2,l*K+.2,EJE,fixed=True)
    town.reserve(x,d,w*K+.5,l*K+.5,EJE)


def paseo(s, k):
    """A point of the Espolón: s metres to the right of the bridge, k inland from the quay wall."""
    x, d, a = malecon(S0-s,k)
    return x, d, a+pi


def palacio_de_justicia(p):
    """Three storeys of white stone with corner pavilions, left of the gate."""
    q = Marco(p,-4.9,-4.05,0.,radians(8.5),1.)
    W, L, H = 6.3,1.9,1.5
    q.block(0,0,H/2-.1,W,L,H+.2,'Sillar claro')
    frieze(q,0,0,[(H-.03,W+.02,L+.02),(H+.03,W+.18,L+.18),(H+.08,W+.18,L+.18),(H+.09,W,L)],'Hontoria clara')
    frieze(q,0,0,[(H+.09,W-.1,L-.1),(H+.4,W-1.5,.1)],'Teja')
    for u,w in ((-W/2+.5,1.06),(W/2-.5,1.06),(0.,1.5)):
        q.block(u,-.05,H/2-.05,w,L+.02,H+.28,'Hontoria clara')
        frieze(q,u,-.05,[(H+.09,w,L+.02),(H+.13,w+.12,L+.14),(H+.17,w+.12,L+.14)],'Tracería')
        frieze(q,u,-.05,[(H+.17,w+.02,L+.04),(H+.42,.3 if w < 1.2 else .7,.12)],'Teja')
    f = Marco(q,0,-L/2)
    f.block(0,-.02,.52,W,.06,.03,'Tracería')
    f.block(0,-.02,1.02,W,.05,.025,'Tracería')
    n = 19
    for i in range(n):
        u = (i-(n-1)/2)*W/n
        y = -.062 if abs(abs(u)-W/2+.5) < .53 or abs(u) < .75 else 0.
        for z,h,w in ((.1,.3,.15),(.6,.32,.13),(1.1,.26,.12)):
            out = [(u-w/2,z),(u+w/2,z)]+([(u+w/2*cos(pi*k/6),z+h-w/2+w/2*sin(pi*k/6)) for k in range(7)] if z < .5 else [(u+w/2,z+h),(u-w/2,z+h)])
            f.face([(u+(a-u)*1.32,y-.012,z+(c-z)*1.1-.012) for a,c in out],'Tracería')
            f.face([(a,y-.022,c) for a,c in out],r.choice(PANES))
        f.block(u,y-.03,.565,.2,.06,.03,'Tracería')
    polygon(f,[(-.6,H+.17),(.6,H+.17),(0.,H+.42)],-.13,.12,'Hontoria clara')
    lathe(f,0,-.15,[(H+.19,.02),(H+.2,.075),(H+.33,.075),(H+.35,.02)],'Tracería',8)
    for s in (-1,1):                                           # columns at the door
        for u in (.2,.42):
            f.vertical(s*u,-.16,0.,.5,.03,'Tracería',.026,8)
    f.block(0,-.12,.525,1.06,.24,.05,'Tracería')
    f.block(0,-.2,.02,1.2,.36,.05,'Hontoria clara')


b = city_parts()
palacio_de_justicia(b)
plots.reserve(-4.9,-4.05,6.5,2.1,radians(8.5),fixed=True)
b.draw('Palacio de Justicia',0,0,0)
b = city_parts()
# Left of the gate as far as the street to the square, and behind the palace.
hilera(b,11,(-1.02,-3.72),(.5,-3.48),(.7,.95),floors=(4,),l=1.7,flank=(1,0))
hilera(b,15,(1.42,-2.3),(4.42,-1.72),(.85,1.15),floors=(6,6,5),l=1.7,tones=('Revoco teja','Revoco amarillo','Revoco rosa','Revoco crema'),flank=(1,1))
hilera(b,12,(-9.6,-2.1),(-6.9,-1.6),(1.,1.5),floors=(3,3,2),l=1.9,tones=VIEJOS,fine=1,flank=(0,1))
hilera(b,13,(-16.4,-6.1),(-8.9,-4.95),(1.1,1.8),floors=(4,4,3),flank=(1,1))
hilera(b,14,(-26.,-8.2),(-17.4,-6.4),(1.2,1.9),floors=(4,3,4),flank=(1,1),fine=1)
# The Espolón: white houses with glazed bays.
hilera(b,21,paseo(1.7,3.75)[:2],paseo(3.72,3.75)[:2],(.8,1.05),floors=(5,4,5),flank=(1,1))
hilera(b,22,paseo(6.15,3.75)[:2],paseo(13.2,3.75)[:2],(1.,1.6),floors=(4,5,5,4),flank=(1,1))
hilera(b,23,paseo(16.9,4.7)[:2],paseo(26.,4.7)[:2],(1.,1.6),floors=(4,5,4),flank=(1,0),fine=1)
b.draw('Casas del Espolón',0,0,0)


def ayuntamiento(p, x, d, turn):
    """The town hall between the Espolón and the main square: an arcade and two turrets with slate spires."""
    q = Marco(p,x,d,0.,turn,1.06)
    W, L, H = 2.06,1.5,1.42
    q.block(0,0,H/2-.1,W,L,H+.2,'Sillar claro')
    f = Marco(q,0,-L/2)
    for z,e in ((.5,.05),(.97,.04),(H,.09)):
        frieze(q,0,0,[(z-.03,W+.02,L+.02),(z,W+2*e,L+2*e),(z+.03,W+2*e,L+2*e),(z+.045,W+.02,L+.02)],'Tracería')
    for i in range(5):
        u = (i-2)*.4
        f.face([(a,-.012,b) for a,b in [(u-.13,0.),(u+.13,0.)]+[(u+.13*cos(pi*k/8),.29+.13*sin(pi*k/8)) for k in range(9)]],'reveal')
        archivolt(f,u,-.045,.29,.13,.13,.035,.04,'Tracería',10)
        for z,h in ((.6,.27),(1.06,.24)):
            quad(f,u,-.014,z-.02,.2,h+.05,'Tracería')
            quad(f,u,-.024,z,.13,h,r.choice(('smoke','cool','honey')))
            f.block(u,-.07,z-.03,.24,.12,.022,'Tracería')
            for k in range(7):
                quad(f,u+(k-3)*.036,-.125,z-.02,.01,.09,'Hierro')
            f.block(u,-.125,z+.075,.24,.012,.012,'Hierro')
        if i < 4:
            f.block(u+.2,-.03,.74,.05,.05,1.42,'Tracería')
    n = 14
    for i in range(n+1):
        q.vertical(lerp(-W/2,W/2,i/n),-L/2-.02,H+.05,H+.15,.018,'Tracería',n=5)
    f.block(0,-.02,H+.165,W+.06,.06,.03,'Tracería')
    q.block(0,-L/2+.12,H+.2,.6,.24,.36,'Sillar claro')          # the clock and the arms
    polygon(q,[(-.36,H+.38),(.36,H+.38),(0.,H+.55)],-L/2-.02,.26,'Tracería')
    q.face([(.1*cos(tau*k/14),-L/2-.006,H+.22+.1*sin(tau*k/14)) for k in range(14)],'opal')
    archivolt(q,0,-L/2-.02,H+.22,.1,.1,.022,.02,'Hierro',14,0,tau)
    frieze(q,0,.1,[(H+.04,W-.5,L-.3),(H+.3,W-1.4,.1)],'Pizarra')
    for s in (-1,1):                                           # the turrets
        t = Marco(q,s*(W/2-.2),-L/2+.24)
        t.block(0,0,H+.28,.42,.42,.56,'Sillar claro')
        for k in range(4):
            g = Marco(t,0,0,0,k*pi/2)
            if g.visto():
                g.face([(a,-.216,b) for a,b in [(-.075,H+.16),(.075,H+.16)]+[(.075*cos(pi*i/6),H+.36+.075*sin(pi*i/6)) for i in range(7)]],'reveal')
        frieze(t,0,0,[(H+.52,.44,.44),(H+.55,.54,.54),(H+.59,.54,.54),(H+.6,.4,.4)],'Tracería')
        z = H+.59
        lathe(t,0,0,[(z,.31),(z+.1,.27),(z+.2,.19),(z+.28,.13),(z+.42,.1),(z+.46,.125),(z+.5,.1),(z+1.06,.016)],'Pizarra',8,pi/8)
        lathe(t,0,0,[(z+1.04,.02),(z+1.07,.045),(z+1.12,.045),(z+1.15,.01),(z+1.3,.006)],'Dorado',7)


def teatro(p, x, d, turn):
    """The Teatro Principal of 1858: arches below, pilasters above, a balustrade."""
    q = Marco(p,x,d,0.,turn,1.)
    W, L, H = 2.3,2.5,1.36
    q.block(0,0,H/2-.1,W,L,H+.2,'Revoco crema')
    for z,e in ((.48,.045),(.92,.03),(H,.1)):
        frieze(q,0,0,[(z-.03,W+.02,L+.02),(z,W+2*e,L+2*e),(z+.03,W+2*e,L+2*e),(z+.045,W+.02,L+.02)],'Tracería')
    frieze(q,0,0,[(H+.04,W-.2,L-.2),(H+.36,W-1.6,.4)],'Teja')
    for k,(span,out,n) in enumerate(((W,L/2,7),(L,W/2,7),(0,0,0),(L,W/2,7))):
        f = Marco(q,0,0,0,k*pi/2)
        if not n or not f.visto():
            continue
        for i in range(n):
            u = ((i+.5)/n-.5)*span
            w = .17
            f.face([(a,-out-.014,b) for a,b in [(u-w/2,.02),(u+w/2,.02)]+[(u+w/2*cos(pi*j/7),.3+w/2*sin(pi*j/7)) for j in range(8)]],r.choice(('Madera','honey','honey')))
            archivolt(f,u,-out-.04,.3,w/2,w/2,.03,.035,'Tracería',8)
            for z,h in ((.56,.27),(1.,.22)):
                quad(f,u,-out-.012,z-.02,.17,h+.05,'Tracería')
                quad(f,u,-out-.022,z,.115,h,r.choice(PANES))
            f.block(u-span/n/2,-out-.025,.92,.05,.05,.84,'Tracería')
    f = Marco(q,0,-L/2)
    polygon(f,[(-.52,H+.03),(.52,H+.03),(.4,H+.26),(0.,H+.36),(-.4,H+.26)],-.06,.16,'Tracería')
    lathe(f,0,-.09,[(H+.05,.02),(H+.07,.08),(H+.2,.08),(H+.23,.02)],'Dorado',8)


def templete(p, x, d, z=0.):
    """The bandstand of the Espolón."""
    lathe(p,x,d,[(z,.5),(z+.13,.5),(z+.14,.54),(z+.17,.54)],'Sillar claro',8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        X, D = x+.44*cos(a), d+.44*sin(a)
        p.vertical(X,D,z+.17,z+.72,.018,'Madera blanca',.014,6)
        A, B = x+.44*cos(a+pi/4), d+.44*sin(a+pi/4)
        for h in (.24,.33):
            p.tube((X,D,z+h),(A,B,z+h),.008,'Hierro',n=4)
        p.tube((X,D,z+.68),(A,B,z+.68),.016,'Madera blanca',n=4)
    lathe(p,x,d,[(z+.71,.52),(z+.75,.56),(z+.79,.56),(z+.8,.5),(z+.94,.36),(z+1.02,.17),(z+1.06,.12),(z+1.14,.12),(z+1.24,.02)],'Pizarra',8,pi/8)
    lathe(p,x,d,[(z+1.22,.02),(z+1.26,.035),(z+1.31,.004)],'Dorado',6)


def rey(p, x, d, z, turn, h=.42, m='Hontoria clara'):
    """One of the stone kings on his pedestal."""
    q = Marco(p,x,d,z,turn)
    frieze(q,0,0,[(-.05,.23,.23),(.04,.23,.23),(.05,.17,.17),(.24,.17,.17),(.25,.21,.21),(.29,.21,.21)],'Sillar claro')
    lathe(q,0,0,[(.29,.085),(.29+.45*h,.06),(.29+.68*h,.085),(.29+.8*h,.03),(.29+.84*h,.042),(.29+.93*h,.038),(.29+.95*h,.05),(.29+h,.04)],m,8)
    q.tube((.08,-.03,.31),(.075,-.05,.29+.85*h),.009,m,n=4)
    q.tube((-.05,0.,.29+.64*h),(-.09,-.05,.29+.42*h),.022,m,n=5)


def el_cid(p, x, d, turn, k=1.):
    """Rodrigo Díaz de Vivar on Babieca, the cloak spread and the sword stretched out. In metres x k."""
    q = Marco(p,x,d,0.,turn,k)
    frieze(q,0,0,[(-.4,3.8,2.6),(.5,3.8,2.6),(.6,3.2,2.),(4.6,2.9,1.7),(4.7,3.3,2.1),(5.1,3.3,2.1)],'Sillar claro')
    m, z = 'Bronce',5.1
    q.block(0,0,z+.1,2.9,1.5,.2,m)
    q.tube((-1.,0,z+1.9),(1.,0,z+2.15),.55,m,.5,9)
    q.tube((.85,0,z+2.3),(1.75,0,z+3.35),.42,m,.25,8)
    q.tube((1.65,0,z+3.4),(2.35,0,z+2.95),.25,m,.13,7)
    for u,v,a,b in ((-.95,.3,-1.5,.35),(-.85,-.3,-.7,.2),(.85,.3,1.6,.9),(.95,-.3,1.25,.2)):      # at a gallop
        q.tube((u,v,z+1.75),((u+a)/2,v,z+1.05),.2,m,.13,6)
        q.tube(((u+a)/2,v,z+1.05),(a,v,z+b),.13,m,.09,6)
    q.tube((-1.1,0,z+2.1),(-1.9,0,z+1.7),.16,m,.1,6)
    q.tube((-1.9,0,z+1.7),(-2.3,0,z+.9),.12,m,.03,6)
    q.tube((.1,0,z+2.5),(.25,0,z+3.9),.34,m,.42,8)                # the rider
    lathe(q,.35,0,[(z+3.9,.14),(z+4.1,.25),(z+4.45,.24),(z+4.75,.04)],m,8)
    q.tube((.45,-.15,z+4.),(.65,-.18,z+3.35),.2,m,.08,6)          # his beard
    for s in (-1,1):
        q.tube((.15,s*.42,z+2.6),(.55,s*.55,z+1.6),.17,m,.12,6)
    q.tube((.25,-.35,z+3.7),(1.35,-.55,z+3.85),.15,m,.1,6)
    q.tube((1.3,-.55,z+3.85),(3.5,-.7,z+4.25),.06,m,.03,5)        # Tizona
    q.tube((.25,.35,z+3.6),(.9,.4,z+3.),.14,m,.1,6)
    capa = [[(-.1-2.5*t,(s-.5)*(1.+1.9*t),z+3.95-.2*t+.28*sin(5.*t+3.4*s)*t-.7*t*t) for s in (0.,.25,.5,.75,1.)] for t in (0.,.25,.5,.75,1.)]
    for a,c in zip(capa,capa[1:]):
        for i in range(4):
            q.face([a[i],a[i+1],c[i+1],c[i]],m)
            q.face([(u,v,w-.05) for u,v,w in (c[i],c[i+1],a[i+1],a[i])],m)


b = city_parts()
x, d, a = paseo(4.93,3.75+.8)
ayuntamiento(b,x,d,a)
plots.reserve(x,d,2.4,1.8,a,fixed=True)
town.reserve(x,d,2.6,2.,a)
b.draw('Casa Consistorial',0,0,0)
b = city_parts()
x, d, a = paseo(14.75,3.75+1.25)
teatro(b,x,d,a)
plots.reserve(x,d,2.5,2.8,a,fixed=True)
town.reserve(x,d,2.8,3.,a)
b.draw('Teatro Principal',0,0,0)
b = city_parts()
templete(b,*paseo(3.05,2.15)[:2])
for s in (1.35,2.35,3.75,4.5):
    x, d, a = paseo(s,1.12)
    rey(b,x,d,0.,a)
x, d, a = paseo(16.4,1.75)
el_cid(b,x,d,a+pi+.5,.165)
SP = estacion(20.9)                                            # the San Pablo bridge with its eight statues
q = puente_de_piedra(b,ARLANZON.at(SP)[:2],ARLANZON.at(SP)[2]-pi/2)
for u in (-2.3,-.8,.8,2.3):
    for s in (-1,1):
        q.block(u,s*(MEDIA-.045),rasante(u)+.24,.17,.17,.2,'Sillar claro')
        lathe(q,u,s*(MEDIA-.045),[(rasante(u)+.34,.07),(rasante(u)+.5,.05),(rasante(u)+.58,.07),(rasante(u)+.63,.025),(rasante(u)+.65,.035),(rasante(u)+.71,.01)],'Hontoria gris',7)
b.draw('Templete, reyes y El Cid',0,0,0)



def arcos(p, x, d, turn):
    """The arches of Castilfalé on the lawn of the Isla, all that is left of a palace courtyard."""
    q, n, w, h, e = Marco(p,x,d,suelo(x,d)-.02,turn), 5, .46, .46, .09
    for i in range(n):
        u = (i-(n-1)/2)*w
        way = [(u+.17*cos(pi*k/10),h+.17*sin(pi*k/10)) for k in range(11)]
        for y,flip in ((-e,False),(e,True)):
            for (a,c),(f_,g) in zip(way,way[1:]):
                k = [(f_,y,g),(a,y,c),(a,y,h+.3),(f_,y,h+.3)]
                q.face(k[::-1] if flip else k,'Sillar claro')
            for s in (-1,1):
                k = [(u+s*.17,y,h),(u+s*w/2,y,h),(u+s*w/2,y,h+.3),(u+s*.17,y,h+.3)]
                q.face(k if (s > 0) != flip else k[::-1],'Sillar claro')
        for (a,c),(f_,g) in zip(way,way[1:]):
            q.face([(a,-e,c),(f_,-e,g),(f_,e,g),(a,e,c)],'Sillar')
        archivolt(q,u,-e-.02,h,.17,.17,.035,.02,'Hontoria clara',10)
    for i in range(n+1):
        u = (i-n/2)*w
        lathe(q,u,0,[(-.05,.085),(.05,.085),(.06,.05),(h-.08,.045),(h-.03,.085),(h+.001,.09)],'Hontoria clara',10)
    q.block(0,0,h+.33,n*w+.1,.24,.06,'Hontoria clara')
    for s in (-1,1):
        q.block(s*(n*w/2+.09),0,.38,.18,.22,.82,'Sillar')


def quiosco(p, x, d, turn):
    """A kiosk with a terrace under parasols."""
    z = suelo(x,d)
    q = Marco(p,x,d,z,turn)
    lathe(q,0,0,[(-.05,1.7),(.03,1.7)],'Losa clara',16)
    lathe(q,0,.5,[(.03,.42),(.42,.42)],'Madera',8,pi/8)
    for k in range(8):
        g = Marco(q,0,.5,0,k*pi/4)
        quad(g,0,-.42*C8-.01,.16,.24,.2,('honey','cool')[k%2])
    lathe(q,0,.5,[(.42,.6),(.45,.62),(.6,.3),(.66,.12),(.72,.1),(.8,.02)],'Pizarra',8,pi/8)
    for i,(u,v) in enumerate(((-.95,-.1),(.95,-.1),(-.5,-.85),(.45,-.9),(-1.15,.75),(1.15,.75))):
        q.vertical(u,v,.03,.44,.01,'Madera blanca',n=5)
        lathe(q,u,v,[(.37,.27),(.385,.27),(.46,.02)],('Lona','Lona roja','Lona')[i%3],8,.3*i)
        lathe(q,u,v,[(.17,.09),(.185,.09)],'Madera',8)
        for k in range(4):
            a = .4+.7*i+k*pi/2
            q.block(u+.17*cos(a),v+.17*sin(a),.08,.07,.07,.1,'Madera')


b = city_parts()
arcos(b,-11.4,-21.6,.12)
quiosco(b,10.7,-27.6,.2)
b.draw('Arcos de Castilfalé y quiosco',0,0,0)
plots.reserve(-11.4,-22.6,3.4,3.,.12,fixed=True)
plots.reserve(10.7,-28.4,3.8,5.,.2,fixed=True)

# --- Trees, shrubs and flowers ------------------------------------------------------------------------------------------------

group('20  •  Árboles')
hojas = Batch([foliage('Hoja '+h,h) for h in
               ('34552d','49732f','648d3c','82a147','9eb657','5a803c','8eac52','b3c56a','74893f','9aad6d',
                '2c4a33','3b5c3d','557a4a','c4b04c','f3eedf','efc552','d2543f','c98fb0','4f7d63','7ea67d')])
ramas, vivo = city_parts(), Random(1926)
TILO, ARCE, SAUCE, CASTANO, PINO, CHOPO, PLATANO = (0,1,2,3,4), (5,2,6,7), (5,8,9,7), (0,1,1,2), (10,11,12,8), (1,2,6,4), (1,2,3,6)
BLANCO, AMARILLO, ROJO, ROSA = range(14,18)
LIBRE = [(SENDA,.8),(SUR,.6),(ISLA,.55)]+[(q,.45) for q in RAMALES]


def ramo(p, r_, h, tone, n, leaf=.78):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+vivo.uniform(-.4,.4), vivo.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r_*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r_*leaf*vivo.uniform(.2,.33)
        hojas.face([base,mid-t,tip,mid+t],vivo.choice(tone[1:] if u > .15 else tone[:2]))
        for _ in range(3):
            q = p.lerp(tip,vivo.uniform(.35,1.05))
            e = q+(out*.3+side*vivo.choice((-.42,.42))+up*vivo.uniform(-.3,.24))*r_*leaf
            w = (e-q).cross(up).normalized()*r_*leaf*vivo.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r_*leaf
            hojas.face([q,m-w,e,m+w],vivo.choice(tone[1:] if u > -.1 else tone[:2]))


def arbol(x, d, h, tone=TILO, wide=1., limbs=19, n=11, z=None, leaf=.78):
    """A broad-leaved tree: a short stem and a full, domed crown. Tall trees take more limbs and a smaller leaf."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+.42*h),.024*h,'Bark',.014*h,6)
    for j in range(limbs):
        t, a = (j+.5)/limbs, 2.4*j+vivo.uniform(-.2,.2)
        w = wide*h*.31*sin(pi*(.24+.7*t))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%max(2,limbs//9) == 0:
            ramas.tube((x,d,z+.36*h),c,.01*h,'Bark',.004*h,4)
        k = h*vivo.uniform(.17,.21)*(18/limbs)**.4
        ramo(xyz(*c),k*wide,k,tone,n,leaf)
    span.finish()


def sauce(x, d, h, lean=0., cortina=230, z=None):
    """A weeping willow: a few great boughs, each with a curtain of strands of uneven length."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas,ramas)
    X, D, a0 = x+lean*h*.5, d+.03*h, vivo.uniform(0,6.)
    ramas.tube((x,d,z-.1),(X,D,z+.46*h),.036*h,'Bark',.024*h,7)
    boughs = [(0.,0.,.96,.19)]+[(vivo.uniform(.2,.29)*cos(a0+tau*j/7),vivo.uniform(.2,.29)*sin(a0+tau*j/7),vivo.uniform(.72,.92),vivo.uniform(.12,.17)) for j in range(7)]
    for u,v,top,r_ in boughs:
        c = X+u*h, D+v*h, z+(top-.07)*h
        ramas.tube((X,D,z+.44*h),c,.014*h,'Bark',.005*h,4)
        for j in range(4):
            a = 2.4*j+a0
            ramo(xyz(c[0]+.45*r_*h*cos(a)*(j > 0),c[1]+.45*r_*h*sin(a)*(j > 0),c[2]+(.0 if j else .03)*h),.8*r_*h,.07*h,SAUCE,8,.5)
    for j in range(cortina):
        u, v, top, r_ = boughs[j%8]
        a, w = 2.4*j+vivo.uniform(-.3,.3), r_*(.35+.65*sqrt(vivo.random()))
        q = xyz(X+(u+w*cos(a))*h,D+(v+w*sin(a))*h,z+(top-.05-1.9*w*w/r_*.35)*h)
        far = hypot(u+w*cos(a),v+w*sin(a))
        low = vivo.uniform(.05,.2) if far > .22 else vivo.uniform(.25,.5)
        low += .1*sin(3.*a0+5.*atan2(v+w*sin(a),u+w*cos(a)))   # gaps between the curtains
        out, side, tone = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), vivo.choice(SAUCE)
        for i in range(max(3,round((top-.06-low)/.08))):
            e = q-up*.08*h+out*(.008 if i < 3 else -.002)*h+side*vivo.uniform(-.01,.01)*h
            s = 1 if (i+j)%2 else -1
            m = q.lerp(e,.5)+side*s*.016*h
            hojas.face([q,m-side*.01*h,e+side*s*.012*h,m+side*.01*h],tone if i%3 else vivo.choice(SAUCE))
            q = e
    span.finish()


def chopo(x, d, h, z=None, ramos=40):
    """A Lombardy poplar."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+.8*h),.018*h,'Bark',.004*h,5)
    for j in range(ramos):
        t, a = (j+.5)/ramos, 2.4*j
        w = h*.1*min(1.,3.4*(t+.08))*(1.08-t)**.55
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.082*(1.15-.6*t),h*.09,CHOPO,7)
    span.finish()


def platano(x, d, h=.78, w=.5, z=0.):
    """A pollarded plane: knotty arms and a flat, clipped roof of leaves that touches its neighbours."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.03),(x,d,z+.5*h),.038*h,'Bark',.032*h,6)
    for j in range(5):
        a = tau*j/5+vivo.uniform(-.3,.3)
        c = x+.62*w*cos(a), d+.62*w*sin(a)
        ramas.tube((x,d,z+.48*h),(*c,z+.7*h),.022*h,'Bark',.017*h,5)
    for i in range(3):
        for j in range(3):
            ramo(xyz(x+(i-1)*.62*w,d+(j-1)*.62*w,z+.8*h),.42*w,.17*h,PLATANO,8,.86)
    span.finish()


def mata(x, d, h, z=None, tone=TILO, dense=8, wide=1.):
    """A shrub."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas)
    for j in range(6):
        a, w = 2.4*j, .32*h*wide*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58)),.34*h*wide,.3*h,tone,dense)
    span.finish()


def junco(x, d, z, h, n=9):
    """Sedge and tall grass at the water."""
    for _ in range(n):
        a, c, k = x+vivo.uniform(-.16,.16), d+vivo.uniform(-.13,.13), h*vivo.uniform(.6,1.15)
        root, w = xyz(a,c,z-.05), xyz(1,vivo.uniform(-.6,.6),0)*.015
        hojas.face([root-w,root+w,root+up*k+xyz(vivo.uniform(-.08,.16)*k,vivo.uniform(-.1,.1)*k,0)],vivo.choice((1,2,3,6,7,9)))


def flores(x, d, l, w, turn, n, tone, z=.04, high=.09, wild=True, base=None):
    """Flowers: a drift in the meadow, denser in the middle, or a planted bed."""
    span, at = TreeSpan(x,d,suelo(x,d) if base is None else base,hojas), ejes((x,d),turn)
    for _ in range(round(2.3*n) if wild else n):
        u, v = (vivo.gauss(0,.42)*l/2,vivo.gauss(0,.42)*w/2) if wild else (vivo.uniform(-.5,.5)*l,vivo.uniform(-.5,.5)*w)
        X, D = at(u,v)
        if wild and not libre(X,D,.05):
            continue
        g = suelo(X,D) if base is None else base
        a, k = vivo.uniform(0,6.), vivo.uniform(.028,.048)
        p, e, f = xyz(X,D,g+z+vivo.uniform(.02,high)), xyz(k*cos(a),k*sin(a),.3*k), xyz(-k*sin(a),k*cos(a),0)
        hojas.face([p-e,p-f,p+e,p+f],vivo.choice(tone))
        if not wild and vivo.random() < .35:
            ramo(xyz(X,D,g+.03),.06,.05,TILO,1,.9)
    span.finish()


def orilla(x, d):
    """Metres from the water, negative in the river."""
    s, o = ARLANZON.cerca(x,d)
    return float(abs(o)-medio(s))


def libre(x, d, r_=.7):
    """Whether a plant of this breadth finds room: no house, no way and no water."""
    return (plots.fits(x,d,r_,r_) and abs(x) < lens.reach(d)+1.4 and orilla(x,d) > .3*r_+.15
            and all(abs(float(w.cerca(x,d)[1])) > b_+.35*r_-.2 for w,b_ in LIBRE))


def techo(d):
    """The height that a tree may have at this depth without standing in front of the gate and the houses."""
    return lens.at(0.,.6,d)[1]


def plantar(name='Crown clusters', viento=.34):
    """Hand the finished plants over to Blender."""
    global ramas
    if ramas.vs:
        ramas.draw(name+' • branches',0,0,0)
        ramas = city_parts()
    if hojas.vs:
        hojas.flush(name)['breeze'] = viento


plantados = []


def grupo(places, high, kinds=(TILO,TILO,ARCE,CASTANO), wide=1.05, limbs=17, n=9, gap=1.1, leaf=.78):
    """Trees at every place in the list that is still free."""
    for x,d in places:
        h = vivo.uniform(*high)
        if abs(x) < lens.reach(d)*.45:
            h = min(h,techo(d)-suelo(x,d))
        if h > .8 and libre(x,d,.8) and all(hypot(x-a,d-c) > gap for a,c in plantados):
            arbol(x,d,h,vivo.choice(kinds),wide,limbs,n,None,leaf)
            plantados.append((x,d))


def lluvia(x0, x1, d0, d1, step, where=lambda x, d: True):
    """Jittered places over a rectangle."""
    return [(x,d) for a in np.arange(x0,x1,step) for c in np.arange(d0,d1,step)
            for x,d in ((float(a)+vivo.uniform(-.42,.42)*step,float(c)+vivo.uniform(-.42,.42)*step),) if where(x,d)]


# The Espolón: four rows of clipped planes with a clearing for the bandstand, smaller ones on the lower walk.
for k in (1.3,1.92,2.54,3.16):
    for s in pasos(1.05,13.2,.74):
        if not 2.45 < s < 3.65 and abs(s-4.93) > .3:
            x, d, _ = paseo(s,k)
            platano(x,d,vivo.uniform(.76,.82),.46)
for s in pasos(17.8,24.,.9):
    for k in (1.5,2.6):
        x, d, _ = paseo(s,k)
        if abs(x) < lens.reach(d) and abs(s-(S0-SP)) > 1.2:
            platano(x,d,.82,.52)
plantar('Plane trees',.2)
for s in pasos(.75,13.,1.05):                                  # flower beds along the balustrade
    if all(abs(s-q) > .3 for q in (1.35,2.35,3.75,4.5)):
        x, d, a = paseo(s,1.0)
        flores(x,d,.62,.13,a,46,vivo.choice(((ROJO,BLANCO),(AMARILLO,ROJO),(ROSA,BLANCO))),.03,.06,False,base=0.)
x, d, _ = paseo(3.05,2.15)
for k in range(10):
    a = tau*k/10
    mata(x+.72*cos(a),d+.72*sin(a),.15,0.,TILO,5,1.2)
    flores(x+.72*cos(a),d+.72*sin(a),.3,.16,a+pi/2,16,((ROJO,AMARILLO),(BLANCO,ROSA))[k%2],.12,.05,False,base=0.)
# In front of the Palace of Justice, by the gate and on the squares.
for i in range(8):
    x = -8.7+1.13*i
    if i != 3:
        arbol(x,-6.55+.16*(x+4.9),vivo.uniform(.98,1.14),vivo.choice((TILO,CASTANO)),1.,14,9,z=0.)
for x,d,h in ((-.75,-5.35,.95),(.35,-5.75,.9),(4.75,-4.75,.78),(-9.9,-5.7,1.2),(-1.9,-2.1,1.),(-.3,-1.5,.95),(-5.6,1.1,1.1),(-8.4,.6,1.3),(-9.6,1.9,1.4),(5.9,.6,1.2),(6.4,2.2,1.2),(5.6,4.6,1.2),(6.2,6.,1.3)):
    arbol(x,d,h,vivo.choice((TILO,CASTANO,ARCE)),1.05,14,9)
plantar()
# Willows by the water.
for m,lado,t,h,lean in ((S0+11.6,1,.75,2.7,.05),(PRESA+8.6,1,.7,3.5,.07),(VADO+8.,1,.8,4.1,.08),(PRESA+4.4,-1,.55,2.9,-.06),(VADO+4.6,-1,.75,3.7,-.06),(S0-6.4,-1,.7,1.6,0.),(S0-12.6,-1,.8,1.9,0.)):
    x, d, _ = ribera(m,t,lado)
    sauce(x,d,h,lean,290 if h > 2.5 else 170)
    plantados.append((x,d))
plantar()
# Tall poplars on both sides, outside the view of the cathedral.
for x,d in [(8.3+.12*i*(-1)**i,-28.-2.3*i) for i in range(12)]+[(-9.2+.1*i,-24.-2.4*i) for i in range(13)]:
    h = min(vivo.uniform(4.3,5.2),techo(d)-suelo(x,d))
    if libre(x,d,.6):
        chopo(x,d,h)
        plantados.append((x,d))
plantar()
for x,d in [(13.6+3.4*i,-15.4+1.1*i) for i in range(4)]+[(-13.8-3.4*i,-14.4-1.2*i) for i in range(4)]+[(13.6+.3*i,-28.-9.*i) for i in range(4)]+[(-14.2-.3*i,-28.-9.*i) for i in range(4)]:
    if libre(x,d,.6) and abs(x) < lens.reach(d)+.8:
        chopo(x,d,vivo.uniform(3.4,4.6),ramos=48)
        plantados.append((x,d))
plantar()
# Limes, maples and chestnuts in the parks.
grupo([(-6.4,-10.6),(-8.6,-11.4),(-9.4,-14.2),(-9.,-17.4),(-9.8,-20.6),(-9.4,-10.),(-10.8,-12.2),(6.9,-14.6),(8.3,-16.4),(6.3,-18.8),(8.8,-19.6),(7.,-22.8),(9.4,-23.6),(5.4,-26.4),(7.2,-33.6),(6.9,-39.8),(8.6,-44.),(8.2,-50.),
       (-9.6,-31.),(-8.9,-37.4),(-8.1,-44.6),(-7.6,-51.8),(-8.8,-56.5),(8.4,-56.8)],(1.8,3.2),wide=1.14,limbs=34,n=9,leaf=.62)
plantar()
grupo(lluvia(9.6,29.,-66.,-13.4,3.45),(2.1,3.4),(TILO,ARCE,CASTANO,TILO),1.18,21,8,1.8,.7)
plantar()
grupo(lluvia(-29.,-10.2,-66.,-10.8,3.45,lambda x, d: float(BORDE.cerca(x,d)[1]) < -.8),(2.1,3.4),(TILO,ARCE,CASTANO,TILO),1.18,21,8,1.8,.7)
plantar()
for lado in (-1,1):                                            # reeds and shrubs on the banks
    for m in pasos(S0-24.,ARLANZON.length-34.,.62):
        if (lado > 0 and m < FIN+.6) or abs(m-VADO) < .7 or abs(m-S0) < 1.5:
            continue
        x, d, _ = ribera(m+vivo.uniform(-.2,.2),vivo.uniform(-.1,.22),lado)
        z = float(nivel(m))
        if vivo.random() < .75:
            junco(x,d,z,vivo.uniform(.22,.42))
        if vivo.random() < .4 and float(grava(m,lado)) < .6:
            x, d, _ = ribera(m,vivo.uniform(.5,1.1),lado)
            mata(x,d,vivo.uniform(.2,.42),None,vivo.choice((SAUCE,ARCE,TILO)),6,1.25)
plantar('Crown clusters • juncos')
for x,d,l,w,t,n,tone in ((1.2,-19.6,2.2,1.2,1.4,150,(BLANCO,AMARILLO)),(.9,-25.,2.4,.9,1.5,130,(ROJO,BLANCO)),(-6.4,-17.,3.,1.,1.5,150,(AMARILLO,BLANCO)),(-6.4,-26.,3.6,.9,1.5,150,(BLANCO,ROSA)),(6.2,-30.,3.6,1.3,1.4,170,(BLANCO,AMARILLO)),
                         (6.8,-36.6,3.,1.,1.5,130,(ROJO,AMARILLO)),(-7.8,-41.,3.,.9,1.7,130,(ROJO,BLANCO)),(-7.,-48.4,3.4,1.,1.7,150,(AMARILLO,BLANCO)),(7.6,-46.8,3.2,1.,1.5,150,(BLANCO,ROSA)),(5.6,-21.,2.2,1.,1.3,110,(BLANCO,ROSA)),
                         (12.4,-20.,4.,1.6,.2,150,(BLANCO,AMARILLO)),(-12.6,-20.,4.,1.6,.2,150,(BLANCO,AMARILLO)),(16.,-34.,5.,2.,.4,170,(ROJO,BLANCO)),(-17.,-34.,5.,2.,-.4,170,(AMARILLO,BLANCO))):
    flores(x,d,l,w,t,n,tone)
for i,(x,d) in enumerate(((3.2,-13.2),(6.9,-12.7),(-3.6,-9.35),(-5.7,-9.7))):         # round beds
    for k in range(9):
        a = tau*k/9
        mata(x+.36*cos(a),d+.36*sin(a),.12,None,TILO,4,1.3)
    flores(x,d,.62,.62,0.,60,((ROJO,AMARILLO),(BLANCO,ROSA),(ROJO,BLANCO),(AMARILLO,ROSA))[i],.05,.07,False)
plantar('Quayside planting')

# --- People, birds and small things -----------------------------------------------------------------------------------------------

group('21  •  Gente')
ROPA = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','f4f0e6','b5252b']
r = Random(1099)
grupos = []
for u,v,n in ((-2.5,.42,2),(-1.7,-.4,1),(-1.1,.4,3),(-.2,-.41,2),(.7,.42,1),(1.4,-.4,2),(2.3,.41,3),(2.8,-.38,1)):
    grupos.append((*puente(u,v),rasante(u)+.02,n))
for s in pasos(.4,13.,.55):                                    # under the planes and on the lower walk
    if r.random() < .8:
        grupos.append((*paseo(s+r.uniform(-.2,.2),r.choice((1.02,1.6,2.2,3.45)))[:2],0.,r.choice((1,2,2,3))))
    if s > 1.4 and r.random() < .6:
        grupos.append((*paseo(s+r.uniform(-.2,.2),r.uniform(.25,.6))[:2],E+.02,r.choice((1,2,2))))
for x,d,n in ((2.1,-5.7,2),(3.1,-5.5,3),(1.6,-6.3,2),(3.9,-5.6,2),(2.7,-4.2,2),(1.1,-5.6,3),(4.7,-5.6,2),(.6,-7.,2),(-.4,-6.9,3),(-1.7,-6.6,2),(-3.1,-6.9,2),(-4.5,-7.,3),(-6.1,-7.2,2),(-7.6,-7.4,2),(-4.9,-5.7,2),(-.4,-3.,2),(.2,-1.8,3),(-.6,-.6,2),
              (.8,.2,3),(-1.4,.9,2),(-2.6,1.6,3),(-3.9,1.1,2),(-8.3,3.4,3),(-8.8,5.2,2),(-8.1,6.8,2),(16.6,-3.,3),(17.7,-2.7,2),(18.6,-2.,2),(19.,-3.1,3)):
    grupos.append((x,d,float(acera(x,d))+.005,n))
for i in range(9):                                             # on the stair of the Sarmental
    x, d, z = catedral(55.2+r.uniform(-6.,6.),-31.6-.66*i,1.3-.42*i)
    grupos.append((x,d,z,r.choice((1,2))))
for line,a,e,step,o in ((SENDA,.8,46.,2.1,-.12),(ISLA,.8,44.,2.3,.0),(SUR,1.,22.,2.4,0.)):
    for s in pasos(a,e,step):
        if r.random() < .78:
            x, d, _ = line.at(s+r.uniform(-.4,.4),o+r.uniform(-.16,.1))
            grupos.append((x,d,suelo(x,d)+.05,r.choice((1,2,2,3))))
for line in RAMALES:
    for s in pasos(1.2,17.,2.1):
        if r.random() < .7:
            x, d, _ = line.at(s,r.uniform(-.14,.14))
            grupos.append((x,d,suelo(x,d)+.04,r.choice((1,2,2,3))))
for u,v,n in ((-.5,-.5,2),(.6,-.45,2),(-1.3,.4,2),(1.35,.35,3),(0.,-1.35,2)):
    x, d = ejes((10.7,-27.6),.2)(u,v)
    grupos.append((x,d,suelo(10.7,-27.6)+.03,n))
for x,d,n in ((1.3,-21.8,2),(.7,-23.6,3),(6.4,-25.2,2),(7.2,-31.,3),(-6.7,-22.6,2),(-6.9,-39.,2),(7.4,-42.,2)):
    grupos.append((x,d,suelo(x,d)+.01,n))
for i in (3,7):
    x, d, _ = vado(i)
    grupos.append((x,d,BAJO+.13,1))
strollers('Burgaleses',11,grupos,ROPA,.27)


def ciclista(p, x, d, z, turn, shirt, k=.86):
    """Somebody on a bicycle."""
    q = Marco(p,x,d,z,turn,k)
    for u in (-.15,.15):
        for i in range(12):
            a, c = tau*i/12, tau*(i+1)/12
            q.tube((u+.1*cos(a),0,.105+.1*sin(a)),(u+.1*cos(c),0,.105+.1*sin(c)),.01,'Hierro',n=3)
    for a,c in (((-.15,.105),(-.05,.26)),((-.05,.26),(.12,.27)),((-.02,.1),(.12,.27)),((-.15,.105),(-.02,.1)),((-.02,.1),(-.05,.27)),((.15,.105),(.11,.32))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.012,shirt,n=4)
    q.tube((.11,-.05,.33),(.11,.05,.33),.009,'Hierro',n=4)
    q.tube((-.05,0,.29),(.02,0,.47),.056,shirt,.068,n=7)
    for s in (-1,1):
        q.tube((.01,s*.05,.44),(.11,s*.045,.34),.018,shirt,.014,n=4)
        q.tube((-.05,s*.03,.29),(.045,s*.035,.2+.03*s),.032,'39465a',.024,n=5)
        q.tube((.045,s*.035,.2+.03*s),(-.01,s*.035,.08+.04*s),.022,'39465a',.016,n=5)
    lathe(q,.035,0,[(.47,.02),(.51,.046),(.56,.045),(.6,.012)],'c1845a',8)
    lathe(q,.03,0,[(.55,.052),(.585,.045),(.612,.01)],shirt,8)


def pato(p, x, d, turn, k=1., macho=True):
    """A mallard."""
    s, o = ARLANZON.cerca(x,d)
    q = Marco(p,x,d,float(nivel(s,o))-.01,turn,k)
    body, back = ('b9b3a8','5e5347') if macho else ('8f7352','6f583e')
    rings(q,[[(u+a*cos(j*pi/4),b_*sin(j*pi/4),h) for j in range(8)] for u,a,b_,h in ((0.,.1,.05,-.02),(0.,.135,.068,.03),(-.012,.12,.058,.07),(-.02,.06,.03,.088))],body)
    q.tube((-.09,0,.05),(-.17,0,.085),.03,back,.008,n=5)
    q.tube((.08,0,.05),(.1,0,.115),.026,'eceae2' if macho else body,.022,n=6)
    lathe(q,.105,0,[(.1,.018),(.125,.034),(.155,.032),(.175,.008)],'2f6b4a' if macho else '7d6446',7)
    q.tube((.13,0,.135),(.175,0,.128),.014,'e0a93c',.008,n=4)


def banco(p, x, d, z, turn, k=.8):
    q = Marco(p,x,d,z,turn,k)
    q.block(0,0,.11,.46,.14,.025,'Madera')
    q.block(0,.07,.2,.46,.02,.1,'Madera')
    for u in (-.17,.17):
        q.block(u,0,.05,.03,.13,.1,'Hierro')


b = city_parts()
for s,o,way,shirt in ((3.6,-.44,0.,'e2ad55'),(9.4,-.36,pi,'3f6a8f'),(15.2,-.46,0.,'d9482f'),(20.4,-.36,pi,'eff0ea'),(26.8,-.45,0.,'5e7f63'),(33.4,-.38,pi,'8d5f86'),(39.6,-.44,0.,'d9835a'),(45.6,-.4,pi,'3f6a8f')):
    x, d, a = SENDA.at(s,o)
    ciclista(b,x,d,suelo(x,d)+.045,a+way,shirt)
for x,d,h,n in ((-2.4,-19.4,1.4,4),(-3.6,-23.,1.9,3),(-1.4,-33.6,1.2,5),(1.,-37.8,1.7,3),(-1.9,-41.2,.9,4),(.8,-50.2,1.4,5),(-1.,-54.6,1.8,4),(8.4,-8.,.2,4),(13.4,-7.,3.3,3),(-.2,-13.6,2.2,3)):
    for i in range(n):
        pato(b,x-.3*i*cos(h)+r.uniform(-.13,.13),d-.3*i*sin(h)+r.uniform(-.18,.18),h+r.uniform(-.3,.3),r.uniform(.72,.98),i%2 == 0)
for line,o,ss in ((SENDA,.88,(4.6,12.,19.,27.,35.,43.)),(ISLA,-.62,(4.,11.,18.,26.,34.,42.)),(SUR,.62,(3.,9.,15.))):
    for s in ss:
        x, d, a = line.at(s,-o if line is SENDA else o)
        banco(b,x,d,suelo(x,d),a+(0. if o > 0 else pi))
for s in (2.7,3.4,6.4,8.2,10.,11.8):
    x, d, a = paseo(s,1.55)
    banco(b,x,d,0.,a)
b.draw('Ciclistas, patos y bancos',0,0,0)
for x,d,h,m in ((-9.4,-6.6,.12,'3f5f7f'),(-11.2,-7.1,.13,'e8e2d4'),(-14.4,-7.9,pi+.15,'b8483a'),(17.6,-3.2,.16,'8f9aa0')):
    saloon('Coche',x,d,.0,.52,h,m)

group('22  •  Farolas')
luces = []


def farola(p, x, d, z, h=.62, watt=0., k=.045):
    """A cast-iron lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.1*h,.028,'Hierro',.018,8)
    p.vertical(x,d,z+.1*h,z+.86*h,.012,'Hierro',.009,6)
    lathe(p,x,d,[(z+.85*h,.4*k),(z+.88*h,.9*k),(z+.88*h+1.6*k,1.25*k),(z+.88*h+1.7*k,1.1*k)],'opal',6)
    lathe(p,x,d,[(z+.88*h+1.7*k,1.4*k),(z+.88*h+2.6*k,.4*k),(z+.88*h+3.1*k,.08*k)],'Hierro',6)
    if watt:
        luces.append(((x,d-.02,z+.84*h),watt))


b = city_parts()
for u in (-2.02,-.72,.72,2.02):                                # on the bridge
    for s in (-1,1):
        farola(b,*puente(u,s*(MEDIA-.045)),rasante(u)+.17,.5,11. if s < 0 and abs(u) < 1. else 0.)
for i,s in enumerate(pasos(.7,13.4,1.27)):                     # along the balustrade of the Espolón
    farola(b,*paseo(s,1.1)[:2],0.,.7,14. if i%2 == 0 else 0.)
for x,d,w in ((1.1,-6.9,14.),(-1.5,-7.3,0.),(-4.,-7.4,14.),(-6.6,-7.7,14.),(-9.2,-8.,0.),(4.9,-5.3,14.),(-.4,-2.2,12.),(-3.6,1.7,0.),(-8.7,4.4,13.),(1.4,.4,0.)):
    farola(b,x,d,float(acera(x,d)),.7,w)
for line,ss,o in ((SENDA,pasos(2.6,57.7,3.9),.82),(ISLA,pasos(2.2,58.,4.3),-.55),(SUR,pasos(2.6,24.,4.4),-.62)):
    for i,s in enumerate(ss):
        x, d, _ = line.at(s,o if line is not SENDA else .56)
        farola(b,x,d,suelo(x,d),.86,24. if line is not SUR or i%2 == 0 else 0.,.055)
for line in RAMALES:
    for s in pasos(3.,18.,5.):
        x, d, _ = line.at(s,-.42)
        farola(b,x,d,suelo(x,d),.86,26.,.055)
b.draw('Farolas',0,0,0)
for p_,watt in luces:
    lamp('Farola',xyz(*p_),watt,.08,'ffc47c').visible_glossy = False      # or the river mirrors a white blot


NOCHE = dict(night=1.,dusk=.8,evening=.05,dawn=.3,day=0.)       # floodlights come on after sunset


def foco(name, von, to, watt, size=.22, tint='ffd3a0'):
    ob = lamp(name,xyz(*von),watt,size,tint,xyz(*to))
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',watt*NOCHE[phase],frame)


for von,to,watt in (((-14.,-34.,1.),(4.,-13.,30.),60.),((-22.,-6.,1.),(2.,-4.,30.),60.),((22.,-52.,2.),(30.,-8.,20.),60.),((55.,-62.,2.),(55.,-30.,18.),46.),((44.,-30.,30.),(55.,-6.,42.),40.),((72.,-24.,25.),(58.,-4.,46.),40.), ((40.,-15.,33.),(54.,-4.,50.),40.),
                    ((84.,-26.,22.),(94.,-6.,32.),40.),((118.,-24.,2.),(100.,-6.,26.),44.),((2.,-29.,44.),(6.,-14.,66.),62.),((-6.,0.,44.),(5.,13.,66.),62.)):
    foco('Catedral • Foco',catedral(*von),catedral(*to),watt)
G = Marco(None,*ARCO,0.,GIRO,1.02)
for von,to,watt in (((-1.5,-2.1,.1),(-.5,0.,1.4),42.),((1.5,-2.1,.1),(.5,0.,1.4),42.),((0.,.52,.3),(0.,.5,.9),5.)):
    foco('Arco • Foco',G.point(*von),G.point(*to),watt,.1)
foco('Puente • Foco',(*puente(-3.3,3.1),.02),(*puente(.2,.4),-.1),40.,.14)
foco('Palacio • Foco',(-4.9,-6.9,.1),(-4.9,-5.,1.),16.,.2)
foco('Casa Consistorial • Foco',(*paseo(4.93,1.9)[:2],1.2),(*paseo(4.93,3.8)[:2],1.6),14.,.2)

# --- The upper town, the castle hill and the horizon --------------------------------------------------------------------------------------

group('30  •  Iglesias y castillo')
CX, CD = -13.2,46.                                             # the castle hill, nearer to the church than it is
ALTURA = lens.at(-10.5,.4255,CD)[1]-town.base(CD)
town.hill(CX,CD,5.8,ALTURA,8.)
town.hill(-22.5,CD+2.,7.6,.74*ALTURA,8.)
town.hill(-13.,24.,8.,.8,9.)


def san_nicolas():
    """St Nicholas's, up the steps behind the west front: a plain hall with a stepped gable and a low tower. In metres."""
    b = city_parts()
    b.block(2.,0,6.,30.,17.,14.,'e6dbc4')
    frieze(b,2.,0,[(12.8,31.,18.),(13.4,31.,18.),(18.,22.,.4)],'b0613f')
    b.block(-10.,-3.1,9.,9.,11.2,20.,'efe6d2')
    frieze(b,-10.,-3.,[(18.6,9.,11.),(19.2,10.4,12.4),(19.8,10.4,12.4),(23.,.4,.4)],'b0613f')
    for u in (-3.,4.,11.):
        b.block(u+3.5,-9.,5.5,1.4,1.6,13.,'f0e8d6')
        b.face([(u+a,-8.6,3.5+c) for a,c in ojiva(0.,0.,2.4,6.4)],'smoke')
    for u in (-11.6,-8.4):
        b.face([(u+a,-8.8,12.4+c) for a,c in ojiva(0.,0.,1.7,4.6)],'reveal')
    b.face([(-10.+a,-8.8,1.+c) for a,c in ojiva(0.,0.,3.6,7.4)],'honey')
    return b


def san_esteban():
    """St Stephen's below the castle: a Gothic front with a rose and a square tower."""
    b = city_parts()
    b.block(0,8.,7.,20.,34.,18.,'e2d6bd')
    frieze(b,0,8.,[(15.6,21.,35.),(16.2,21.,35.),(21.4,.4,24.)],'a95b3c')
    b.block(0,-10.,9.,21.,4.,22.,'eee4cf')
    polygon(b,[(-10.5,20.),(10.5,20.),(0.,26.)],-12.,4.,'eee4cf')
    b.face([(2.8*cos(tau*i/16),-12.1,14.+2.8*sin(tau*i/16)) for i in range(16)],'honey')
    archivolt(b,0,-12.4,14.,2.8,2.8,.7,.4,'f6efdf',16,0,tau)
    b.face([(a,-12.1,1.+c) for a,c in ojiva(0.,0.,4.4,8.6)],'reveal')
    b.block(-6.6,-6.,16.,8.6,8.6,36.,'eadfc8')
    for z in (12.,22.,33.4):
        b.block(-6.6,-6.,z,9.4,9.4,.9,'f6efdf')
    for u in (-8.6,-4.6):
        b.face([(u+a,-10.4,24.+c) for a,c in ojiva(0.,0.,1.9,6.6)],'reveal')
    frieze(b,-6.6,-6.,[(34.,9.6,9.6),(34.6,9.6,9.6),(39.,.5,.5)],'a95b3c')
    return b


def san_gil():
    """St Giles's in the north-east corner of the old town."""
    b = city_parts()
    b.block(4.,4.,7.,38.,16.,18.,'e2d6bd')
    frieze(b,4.,4.,[(15.6,39.,17.),(16.2,39.,17.),(20.6,28.,.4)],'a95b3c')
    b.block(4.,4.,9.,11.,28.,22.,'e6dbc4')
    b.block(-12.,-2.,15.,9.,9.,34.,'eadfc8')
    for z in (11.,21.,31.4):
        b.block(-12.,-2.,z,9.8,9.8,.9,'f6efdf')
    for u in (-14.,-10.):
        b.face([(u+a,-6.6,22.4+c) for a,c in ojiva(0.,0.,1.9,6.4)],'reveal')
    for u in (-1.,16.):
        b.face([(u+a,-4.1,4.+c) for a,c in ojiva(0.,0.,2.8,8.)],'honey')
    frieze(b,-12.,-2.,[(32.,10.,10.),(32.6,10.,10.),(36.,.5,.5)],'a95b3c')
    return b


def ruinas():
    """What is left of the castle: broken curtain walls, stumps of round towers, a restored corner and the terrace with its railing."""
    b, p = city_parts(), Random(1813)
    pts = [(-30.,4.),(-22.,-7.),(-6.,-10.),(10.,-9.),(24.,-4.),(31.,5.)]
    for (a,c),(e,g) in zip(pts,pts[1:]):
        L, t = hypot(e-a,g-c), atan2(g-c,e-a)
        q, n = Marco(b,a,c,0.,t), max(3,round(L/2.6))
        for i in range(n):
            h = p.choice((7.,8.4,8.4,5.,6.4,8.4,3.6))
            q.block((i+.5)*L/n,.8,h/2-3.,L/n+.02*i%.05+.02,1.6,h+6.,('cbbb9b','bfae8c')[i%2])
    for (u,v),h,w in zip(pts,(9.,12.5,7.5,13.,10.,8.),(3.,3.6,3.,3.8,3.2,3.)):
        lathe(b,u,v,[(-6.,1.1*w),(1.,w),(h,.96*w),(h+.01,.7*w),(h-1.4,.68*w)],('d3c4a4','c5b594')[int(h)%2],10,p.uniform(0,1))
        if h > 12.:
            for i in range(7):
                a = tau*i/7
                b.block(u+.86*w*cos(a),v+.86*w*sin(a),h+.7,1.3,1.3,1.5,'d8caab')
    b.block(4.,10.,6.,13.,10.,20.,'cdbd9c')
    b.block(-12.,9.,3.4,16.,8.,13.,'c2b190')
    for i in range(12):                                        # the viewing terrace below the walls
        b.block(-16.+3.2*i,-17.,-.4,.5,.5,2.6,'e6dcc6')
    b.block(1.6,-17.,.9,36.,.6,.5,'e6dcc6')
    b.block(1.6,-14.,-3.4,37.,6.,5.,'c7b795')
    return b


def hito(parts, name, u, top, turn, plot, haze, flood=0., gain=1.):
    """A monument drawn in metres, standing where (u, top) lies in the frame. plot is its footprint and the middle of it."""
    x, d = town.spot(u,top)
    k = gain*K*town.size(d)
    w, l, a, o = (k*q for q in plot)
    c, s = cos(turn), sin(turn)
    town.reserve(x+c*a-s*o,d+s*a+c*o,w+.4,l+.4,turn)
    bd.put(parts,name,x,d,town.ground(x,d)-.05,turn,haze=haze,sky=.1,flood=flood,scale=k)
    return x, d, k


hito(san_nicolas(),'San Nicolás',-8.9,.5305,.2,(32.,20.,1.,0.),.03,.3,1.05)
hito(san_esteban(),'San Esteban',-12.1,.4985,.35,(24.,40.,0.,6.),.09,.36,1.1)
hito(san_gil(),'San Gil',9.2,.4855,-.25,(42.,32.,2.,3.),.12,.34,1.1)
hito(bd.church(3.2/K/1.,1,wall='e6dbc4',roof='a95b3c',cap='a95b3c',head='pyramid'),'San Lesmes',15.4,.5,.3,(16.,30.,0.,8.),.1,.3,.8)
x, d = CX+1.3,CD-1.
bd.put(ruinas(),'Castillo',x,d,town.ground(x,d)-.12,-.08,haze=.17,sky=.1,flood=.3,scale=.074)
town.reserve(x,d,6.,3.,-.08)

group('31  •  Ciudad')


def ladera(x, d):
    """1 on the wooded hill of the castle."""
    return float(max(np.exp(-((x-CX)/6.)**2-((d-CD)/8.4)**2),np.exp(-((x+22.5)/7.6)**2-((d-CD-2.)/8.4)**2)))


TRIGO = ('dcbf78','cfae64','e6d19a','c4a25c','a9a465','d6b76c')


def barrio(x, d):
    if ladera(x,d) > .32:
        return 'park'
    if d < 38.:
        return 'old'
    n = round(x*.21)+2*round(d*.17)
    if d < 64.:
        return 'park' if n%7 == 0 else 'quarter'
    if d < 84. or x*lens.scale(d) > 11.:
        return ('estate','quarter','park')[n%3] if x > 6. else ('quarter','park','quarter','villas')[n%4]
    return ('field','villas','field','copse')[n%4]


bosque = Random(963)
for _ in range(560):                                           # pines and oaks on the castle hill
    x, d = bosque.choice((CX,CX,-22.5))+bosque.gauss(0,4.6), CD+bosque.gauss(-3.,4.6)
    if ladera(x,d) > .2 and not (abs(x-CX-1.3) < 2.9 and abs(d-CD+1.) < 1.5) and d > 14.:
        town.tree(x,d,bosque.uniform(.26,.46))
town.fill(kinds=barrio,walls=('f3ead8','efe0c2','e4cba0','dfbd9b','f6f0e4','e9d9bd','d9c3a0'),roofs=('a46a4a','935a40','b17c57','85513a'),
          roof=('hip','gable','flat'),old=('gable','gable','hip'),rise=.2,leafy=1.05,lit=.3,lamps=5,crops=TRIGO,where=urbe,apron=.12,fit=True,drape=True)
town.stats()

group('32  •  Horizonte')
torres = bd.church
bd.church = lambda h, *a, **k: torres(h,*a,**dict(k,head='pyramid',cap='a8643f',wall='efe2c8',roof='a8643f'))       # square belfries, as in Castile
bd.plain('Páramo',941,near=93.,far=150.,level=town.base(93.)-.05,top=.4455,haze=(.14,.34),paint=62.,cell=(16.,9.),woods=.08,villages=.08,leafy=.5,crops=TRIGO)
bd.church = torres
mesa = bd.hills('Páramos',[(-34,1.),(-27,1.25),(-21,1.2),(-16,.75),(-11,.9),(-6,.8),(-3,.55),(1.,.6),(4.,.7),(9.,.66),(13.,.5),(20.,.6),(34.,.8)],d=158.,foot=.4445,haze=.27,rugged=.2,seed=12,
                woods=('a89a5e','d3b977'),canopy=.01,detail=.62)
bd.hills('Páramos lejanos',[(3.4,.0),(5.6,.5),(7.2,.92),(9.,1.02),(13.,1.06),(15.,1.24),(20.,1.28),(24.,1.12),(34.,1.2)],d=196.,foot=.444,haze=.46,rugged=.16,seed=21,
         woods=('a89a5e','d3b977'),canopy=.01,detail=.6)       # the tableland goes on to the north-east


def aerogenerador(h, a):
    """Sturdier than the real thing, or the ridge loses them."""
    b = city_parts()
    b.vertical(0,0,0,.64*h,.022*h,'b3b6bd',.015*h,n=6)
    b.block(0,0,.65*h,.05*h,.09*h,.05*h,'b3b6bd')
    for k in range(3):
        c, s = cos(a+k*tau/3), sin(a+k*tau/3)
        b.face([(h*(r_*c-w*s),-.05*h,h*(.65+r_*s+w*c)) for r_,w in ((.0,-.018),(.1,-.032),(.35,-.007),(.35,.007),(.1,.018),(.0,.018))],'c2c5cb')
    return b


def casuca(h, r):
    """A farmhouse under a tiled roof."""
    b, w, l = city_parts(), 1.9*h, 1.3*h
    b.block(0,0,.4*h,w,l,1.2*h,r.choice(('efe2c8','f4ecdc','dfc7a0')))
    b.add([(-.54*w,-.57*l,h),(.54*w,-.57*l,h),(.54*w,.57*l,h),(-.54*w,.57*l,h),(-.5*w,0,1.5*h),(.5*w,0,1.5*h)],
          [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],r.choice(('a8643f','b57650','955238')))
    for u in (-.3,0.,.3):
        quad(b,u*w,-l/2-.03*h,.34*h,.16*w,.36*h,r.choice(('honey','smoke','smoke')))
    return b


r = Random(58)
for i,(u,n) in enumerate(((2.62,9),(-12.6,7))):                # villages with their churches
    x, d, z = mesa.slope(u,.5)
    bd.put(bd.church(.62,1,wall='efe2c8',roof='a8643f',cap='a8643f',head='pyramid',clock=False),f'Páramo • Iglesia {i+1}',x,d,z,.4,haze=.2,paint=True)
    for j in range(n):
        x, d, z = mesa.slope(u+(-1)**j*(.24+.13*j)+r.uniform(-.06,.06),r.uniform(.3,.62))
        bd.put(casuca(r.uniform(.17,.23),r),f'Páramo • Aldea {i+1}.{j+1}',x,d,z,r.uniform(-.6,.6),haze=.2,paint=True)
for i,u in enumerate((-3.9,-3.1,-2.35,5.5,6.5,7.4,8.3,9.3,-13.4,-14.6,-15.8,-17.1,-18.3)):
    bd.put(aerogenerador(1.3,.4+1.3*i),f'Páramo • Aerogenerador {i+1}',*mesa.crest(u),haze=.05,paint=True)
