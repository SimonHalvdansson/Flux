"""Pamplona • The cathedral behind the old walls, seen from above the Arga.

The view looks south-south-west (203 degrees): west is on the right, east on the left. The cathedral shows its choir and
its north side, so the two towers of the front stand at the far end and the cloister lies on the left. In front of it
the bastion of El Redín juts out with the inn of the Caballo Blanco. The wall runs on along the Ronda Barbazán on the
left, to the Portal de Francia and the royal palace on the right. Pilgrims come over the Magdalena bridge. Landmarks
further off stand closer together than they are. On the horizon the Perdón with its wind turbines and, on the left,
the cone of the Higa de Monreal.
"""
from functools import lru_cache
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13., 190., 2.5
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage

AGUA, VEGA, NEAR = -5.4, -4.5, 12.             # the river, the gardens beside it, and where the city starts to recede
K = 1/6.8                                      # the cathedral is drawn in metres
CATEDRAL, EJE = (.6,1.2), radians(48.)         # its crossing, and the bearing of the nave towards the front
lens, plots, azar = bd.Lens(), Plots(), Random(1423)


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


# The outer edge of the ramparts from left to right: the Ronda Barbazán, El Redín, the curtain with the Portal de
# Francia, and the bastion below the palace of the kings of Navarre.
MURO = [(-38.,11.4),(-26.,4.4),(-17.6,-.9),(-12.,-4.7),(-7.7,-7.7),(-7.3,-10.),(.8,-15.2),(8.2,-10.7),(8.6,-8.4),(14.6,-6.9),
        (15.,-8.7),(22.4,-7.1),(22.8,-5.1),(38.,-2.2)]
muro = Linea(MURO,0)
ARGA = Linea([(-60.,5.),(-44.,-2.5),(-34.,-7.),(-26.,-10.8),(-18.6,-14.6),(-12.,-17.8),(-7.2,-21.2),(-4.,-25.2),(-1.9,-30.6),(-.4,-37.),(.6,-45.),
              (1.,-56.),(1.,-96.)])
PUENTE, CRUCE = (-4.3,-24.6), radians(31.)     # the middle of the Magdalena bridge, and its bearing towards the city
puente = ejes(PUENTE,CRUCE)
S0 = float(ARGA.cerca(*PUENTE)[0])
PUERTA = (12.,-7.55), atan2(1.5,6.)            # the Portal de Francia in the curtain wall
CAMINO = Linea([(9.,-20.8),(11.4,-19.9),(14.6,-18.1),(16.4,-15.2),(15.4,-12.),(12.9,-9.9),(12.2,-7.4)])        # the way up from the road
CUESTA = (0.,2.,6.,10.,15.), (-4.25,-4.2,-3.6,-2.8,-1.75)                    # and its height
RONDA = Linea([puente(4.9),puente(6.2),(4.2,-21.),(9.,-21.),(16.,-21.6),(24.,-20.8),(40.,-17.)])                # the road below the walls
VERGEL = Linea([(3.9,-21.6),(4.2,-25.),(4.6,-30.),(5.7,-37.),(6.7,-45.),(7.2,-56.),(7.4,-90.)])                # the lane through the gardens
FLUVIAL = Linea([(1.6,-20.9),(-.6,-19.4),(-4.4,-16.6),(-8.6,-13.7),(-13.,-10.6),(-17.,-7.4),(-21.4,-4.6),(-28.,-.6),(-40.,6.)])   # the walk along the river
ALDEA = Linea([(-11.6,-28.6),(-12.4,-33.4),(-13.4,-37.),(-13.6,-43.),(-13.2,-50.),(-12.6,-60.),(-12.6,-80.)])     # through the Magdalena quarter
MAGDALENA = Linea([puente(-5.),puente(-7.2,.3),(-14.4,-28.6),(-20.,-28.),(-30.,-25.4),(-46.,-20.)])                # the pilgrims come in from here


def frente(x):
    """The wall as a function of x."""
    return np.interp(x,[p[0] for p in MURO],[p[1] for p in MURO])


def medio(s):
    """Half the width of the river."""
    return np.interp(s-S0,(-60.,-22.,-9.,0.,9.,20.,60.),(3.2,3.1,2.9,2.8,3.1,3.6,4.))


def orilla(m, t, lado=-1):
    """A point t metres inland from the bank, m metres below the bridge. The city's side is -1."""
    return ARGA.at(S0+m,lado*(float(medio(S0+m))+t))


town = bd.City('Iruña',1423,near=NEAR,far=96.,top=.424,level=0.,turn=.26,shrink=.42,cell=(9.,7.6),storey=.5,pitch=.42,haze=(.03,.46),paint=60.)
LEJOS = np.arange(NEAR,30.,.5), np.array([town.base(q)-town.base(NEAR) for q in np.arange(NEAR,30.,.5)])


def boden(x, d):
    """Height of the ground outside the walls, for numbers or arrays. Under them it stays at the foot of the wall."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s, o = ARGA.cerca(x,d)
    t = np.abs(o)-medio(s)
    w = np.where(d > frente(x),0.,np.abs(muro.cerca(x,d)[1]))
    foot = np.interp(x,(-26.,-8.,2.,9.,12.,15.,24.),(-2.7,-2.8,-2.8,-2.,-1.75,-2.1,-2.4))
    u = w/np.minimum(8.6,w+np.maximum(t-.4,0.)+.01)
    ladera = lerp(foot,VEGA,.35*u+.65*suave(u))+.12*np.sin(.9*x+.5*d)*np.sin(.7*d-.3*x)*suave(w/2.)*suave((8.-w)/3.)
    huerta = VEGA+.07*np.sin(.31*x+.17*d)*np.sin(.23*d)+.5*suave((t-9.)/16.)
    z = np.where(o < 0,lerp(ladera,huerta,suave((w-7.5)/3.)),huerta)
    s, o = CAMINO.cerca(x,d)
    z = lerp(z,np.interp(s,*CUESTA)-.03,suave((1.05-np.abs(o))/.6)*(t > .1))
    for line in (RONDA,MAGDALENA):                              # level across the road, and up to the bridge at its end
        s, o = line.cerca(x,d)
        z = lerp(z,np.interp(s,(0.,1.6),(-4.26,VEGA+.12)),suave((1.2-np.abs(o))/.6))
    return -6.4+(z+6.4)*suave((t+.8)/1.3)


@lru_cache(None)
def suelo(x, d):
    """What a tree, a wall or a person stands on."""
    return town.ground(x,d) if d > frente(x) else float(boden(x,d))


# --- Materials ----------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Revoco crema','f0ddb6','d3b98c'), ('Revoco blanco','f4eddf','d9cebb'), ('Revoco amarillo','ecc983','cc9f58'), ('Revoco naranja','dd955c','b87142'),
        ('Revoco rojo','bf6148','98452f'), ('Revoco salmón','e0a588','c07f63'), ('Revoco ocre','d9ad68','b5884a'), ('Revoco siena','cf8a62','aa6845'),
        ('Revoco verde','bdc7a8','98a583'), ('Revoco gris','d2ccc1','ada596'), ('Medianera','dcc9a8','b8a482'), ('Recercado','f1e9d9','d6cab5'),
        ('Cal','f6f1e6','ddd3c2'), ('Granito gris','aaa39a','847d75')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Muralla','b9ac97','7f7362'), ('Muralla clara','cfc3ad','a49780'), ('Sillería','d9caa9','a99876'), ('Sillería clara','e9ddc2','c6b592'),
                        ('Sillería gris','bfb6a5','908674'), ('Mampostería','c3b394','917f62'), ('Ladrillo','b4694c','87452f')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.9,2.1,2.6),.018)),True)


def sillares(name, width=.42, height=.19):
    """Smaller blocks than the kit's, set out along each wall by its normal, whatever its bearing."""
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


for name in ('Muralla','Muralla clara','Sillería','Sillería clara','Sillería gris','Mampostería'):
    sillares(name)
TEJAS = [city_pantiles(name,tone,shade,rib=.13,course=.06) for name,tone,shade in
         (('Teja','bd6844','87452f'), ('Teja vieja','a45a40','713928'), ('Teja clara','cb7d53','98573a'), ('Teja parda','91553f','643629'))]
for name,tone,shade in (('Pizarra','69737d','444d57'), ('Losas','a49c8e','7a7265')):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
city_paving(surface('Losa','c3b7a3',.8,texture=('9f9380',(1.6,1.8,2.),.01)),.62,.4,.5)
city_paving(surface('Adoquín','a59a8b',.84,texture=('80766a',(2.,2.2,2.4),.01)),.34,.24,.3)
surface('Grava','d2bf9b',.92,texture=('b09c76',(2.6,2.6,2.6),.012))
surface('Asfalto','726f6f',.9,texture=('5c5a5c',(2.2,2.2,2.2),.006))
surface('Tierra','8a6547',.95,texture=('634630',(3.,3.,3.),.03))
surface('Tierra clara','a98459',.95,texture=('84633f',(3.,3.,3.),.03))
surface('Hierro','2f3336',.45,.35)
surface('Bronce','5d6f5c',.42,.5,('38493c',(3.,3.,2.),.012))
surface('Dorado','edbd5a',.3,.65)
surface('Madera','83593a',.65,texture=('573823',(4.,4.,.6),.012))
surface('Madera blanca','fbf8f1',.5,texture=('e6e0d4',(3.,3.,3.),.006))
surface('Verja','3e5b4a',.6)
surface('Lona','fbf3e2',.7)
surface('Lona roja','b03a35',.7)
surface('Plástico','dfe9e4',.35,texture=('bccfc8',(1.5,1.5,1.5),.004))


def hierba(name, tone, shade, dark, light, von, bis, strand=None, bump=.08, scale=(1.7,1.7,3.4)):
    """Turf wherever it can root, stone or earth on steep faces, and a strand above the water."""
    g = bd._Graph(surface(name,tone,.9,texture=(shade,scale,bump)))
    out = g.bs.inputs['Base Color'].links[0].from_socket
    noise, geo = g.noise(1.9,4.), g.node('NewGeometry').outputs
    steep = g.node('SeparateXYZ',geo['Normal']).outputs[2]
    share = g.node('MapRange',g.math('MULTIPLY_ADD',noise,.5,steep),von,bis,0.,1.).outputs[0]
    turf = g.blend(g.node('MapRange',g.noise(.5,3.),.38,.62,0.,1.).outputs[0],color(dark),color(light))
    out = g.blend(share,out,turf)
    if strand:
        z = g.math('MULTIPLY_ADD',noise,.4,g.node('SeparateXYZ',geo['Position']).outputs[2])
        out = g.blend(g.node('MapRange',z,AGUA+.32,AGUA+.6,1.,0.).outputs[0],out,color(strand))
    g.set(g.bs.inputs['Base Color'],out)


hierba('Ladera','94815f','655639','4c6a2e','7e9b49',.98,1.14,'a08c64')
hierba('Césped','8c9a5c','6a7a40','557534','86a24d',.2,.6,None,.02,(1.1,1.1,1.1))


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.pos, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.pos
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.pos
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def manto(name, X, D, Z, keep, m, **fields):
    """A height field over a grid, without the cells that keep leaves out. fields become vertex attributes."""
    n = X.shape[1]
    idx = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i,j in zip(*np.nonzero(keep))]
    used = np.unique(idx)
    new = dict(zip(used.tolist(),range(len(used))))
    x, d, z = (q.ravel()[used].tolist() for q in (X,D,Z))
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],[tuple(new[k] for k in q) for q in idx],m,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set(
            'value',np.broadcast_to(values,X.shape).astype(np.float32).ravel()[used])
    return ob


def esquinas(q, how=np.maximum):
    """The highest (or lowest) corner of every cell of a grid."""
    return how(how(q[:-1,:-1],q[1:,:-1]),how(q[1:,1:],q[:-1,1:]))


def banda(name, line, s0, s1, across, m, step=.8):
    """A strip along a line. across lists (offset, height), either of them a number or a function."""
    ss, vs = pasos(s0,s1,step), []
    for s in ss:
        for o,z in across:
            x, d, _ = line.at(s,o(s) if callable(o) else o)
            vs.append(xyz(x,d,z(x,d) if callable(z) else z))
    n = len(across)
    return mesh(name,vs,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(ss)-1) for j in range(n-1)],m,True)


def sobre(h):
    return lambda x, d: suelo(x,d)+h


# --- The ground, the river and the paths ----------------------------------------------------------------------------

group('10  •  Terreno y Arga')
X, D = np.meshgrid(np.arange(-38.,38.01,.5),np.concatenate((np.arange(-84.,-60.,1.),np.arange(-60.,12.1,.5))),indexing='ij')
Z = boden(X,D)
ancho = np.vectorize(lens.reach)(D)+5.
visto = esquinas(np.abs(X)-ancho,np.minimum) < 0.
s, o = ARGA.cerca(X,D)
manto('Continuous park',X,D,Z,(esquinas(np.abs(o)-medio(s)) > 1.5)&visto&(esquinas(D-frente(X),np.minimum) < .7),'Ladera')
for lado in (-1,1):                                            # the banks follow the river in finer strips
    vs, cols = [], (-1.2,-.7,-.4,-.15,.1,.35,.65,1.,1.5,2.4)
    ss = [s for s in pasos(10.,ARGA.length-6.,.42) if abs(ARGA.at(s)[0]) < lens.reach(ARGA.at(s)[1])+7.]
    for s in ss:
        for t in cols:
            x, d, _ = ARGA.at(s,lado*(float(medio(s))+t))
            vs.append(xyz(x,d,float(boden(x,d))-(.05 if t > 2. else .015 if t > 1.2 else 0.)))
    n = len(cols)
    mesh('Bank',vs,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j)[::-lado] for i in range(len(ss)-1) for j in range(n-1)],'Ladera',True)
p = city_parts()                                               # the plateau, level with the wall walk
xs = sorted({x for x,_ in MURO}|set(np.arange(-38.,38.1,2.).tolist()))
for a,b in zip(xs,xs[1:]):
    filas = [[lerp(float(frente(x)),NEAR,j/4) for j in range(5)]+pasos(NEAR+2.,60.,3.) for x in (a,b)]
    for c,e,f,g in zip(filas[0],filas[1],filas[0][1:],filas[1][1:]):
        p.face([(x,d,(suelo(x,d+.001) if d > NEAR else 0.)-.03) for x,d in ((a,c),(b,e),(b,g),(a,f))],'Adoquín')
p.draw('Road bed',0,0,0)
PIRAGUAS = [(*ARGA.at(S0+m,o)[:2],ARGA.at(S0+m)[2]+t,c,n) for m,o,t,c,n in          # canoes: x, d, heading, colour and crew
            ((4.6,.5,.1,'c9503f',2),(12.4,-.7,-.05,'e2ad55',1),(19.,.9,pi+.1,'3f6a8f',2))]
PRESA = S0-13.6                                                # the weir of the Caparroso mill


def arga():
    """The river: slow swells, and foam below the weir and at the piers of the bridge."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .1
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('24504a'),color('5f8f7c')
    out = g.nt.nodes['Material Output'].inputs['Surface']
    white = g.node('BsdfDiffuse',color('eef5f2')).outputs[0]
    grain = g.node('MapRange',g.noise(1.,2.6,(5.2,5.2,1.)),.2,.6,0.,1.).outputs[0]
    g.set(out,g.node('MixShader',g.math('MULTIPLY',g.node('Attribute',attribute_name='Espuma').outputs['Fac'],grain),
                     out.links[0].from_socket,white).outputs[0])
    X, D = np.meshgrid(np.arange(-36.,12.,.32),np.concatenate((np.arange(-84.,-56.,.8),np.arange(-56.,6.,.32))),indexing='ij')
    s, o = ARGA.cerca(X,D)
    wake = np.zeros(X.shape)
    fall = s-PRESA+.5*o                                       # the weir crosses the river at a slant
    for a,c,w,l in ((x,d,h,1.3+.35*n) for x,d,h,_,n in PIRAGUAS):   # the wake of the canoes
        u, v = (X-a)*cos(w)+(D-c)*sin(w), np.abs((D-c)*cos(w)-(X-a)*sin(w))
        k = np.maximum(0.,-u-.4*l)
        wake = np.maximum(wake,.75*np.exp(-((v-.1-.22*k)/(.07+.04*k))**2)*(u < .2*l)*np.exp(-k/1.6))
    foam = np.clip(1.25*np.exp(-(np.maximum(0.,fall)/1.1)**1.2)*(fall > -.25),0.,1.)
    for u in (-2.55,0.,2.55):
        x, d = puente(u,-1.)
        foam = np.maximum(foam,.55*np.exp(-((X-x)**2+(D-d)**2)/.16))
    foam = np.maximum(foam,wake)
    Z = AGUA+.3*suave((.3-fall)/.6)+.011*np.sin(1.7*X-2.3*D+np.sin(.8*X))+.005*np.sin(3.9*X+3.1*D)
    manto('Arga',X,D,Z,(esquinas(np.abs(o)-medio(s),np.minimum) < .5)&(esquinas(np.abs(X)-np.vectorize(lens.reach)(D),np.minimum) < 4.),'Fjord',Espuma=foam)


arga()
for line,a,b,w,m in ((CAMINO,.75,CAMINO.length-1.2,.4,'Grava'),(VERGEL,.35,VERGEL.length,.4,'Grava'),(RONDA,.72,RONDA.length,.58,'Losa'),(MAGDALENA,.75,MAGDALENA.length,.5,'Losa'),
                     (FLUVIAL,.45,FLUVIAL.length,.36,'Grava'),(ALDEA,.7,ALDEA.length,.4,'Grava')):
    banda('Towpath',line,a,b,[(-w-.07,sobre(-.06)),(-w,sobre(.05)),(0.,sobre(.06)),(w,sobre(.05)),(w+.07,sobre(-.06))],m,.5)

# --- The ramparts ---------------------------------------------------------------------------------------------------

group('11  •  Murallas')


def paralela(ps, k):
    """A line moved k metres to its right, with mitred corners."""
    out = []
    for i,(x,d) in enumerate(ps):
        ns = []
        for (a,b),(u,v) in ((ps[max(i-1,0)],ps[max(i,1)]),(ps[min(i,len(ps)-2)],ps[min(i+1,len(ps)-1)])):
            n = hypot(u-a,v-b)
            ns.append(((v-b)/n,(a-u)/n))
        (p,q),(r,s) = ns
        m = k/(1+p*r+q*s)
        out.append((x+m*(p+r),d+m*(q+s)))
    return out


def muralla(b, ps, alto, pie, m='Muralla', *, talud=.1, pretil=.42, grueso=.42, troneras=(), sillares=()):
    """A rampart along ps, its outer face to the right of the way. alto is the level of the walk, pie(x, d) the ground.
    troneras lists the stretches with embrasures, sillares the corners with quoins."""
    fondo = min(float(pie(*p)) for p in ps)-.5
    base, dentro = paralela(ps,talud*(alto-fondo)), paralela(ps,-grueso)
    for i,((x,d),(u,v)) in enumerate(zip(ps,ps[1:])):
        L, turn = hypot(u-x,v-d), atan2(v-d,u-x)
        (a,c),(e,g) = base[i:i+2]
        b.face([(a,c,fondo),(e,g,fondo),(u,v,alto),(x,d,alto)],m)
        q = Plot(b,x,d,alto,turn)
        for k,r in ((-.03,.07),(-1.15,.0)):
            if r:
                q.tube((-.02,-.02,k),(L+.02,-.02,k),r,'Muralla clara',n=6)
        i0, i1 = ((p-x)*cos(turn)+(s-d)*sin(turn) for p,s in dentro[i:i+2])
        cuts = [0.,L]
        if i in troneras:
            n = max(1,round((L-1.2)/1.45))
            cuts = [0.]+[c for j in range(n) for m0 in (.6+(j+.5)*(L-1.2)/n,) for c in (m0-.2,m0+.2)]+[L]
        def prisma(a, e, a1, e1, z0, z1):
            q.face([(a,0,z0),(e,0,z0),(e,0,z1-.07),(a,0,z1-.07)],m)
            q.face([(a,0,z1-.07),(e,0,z1-.07),(e1,grueso,z1),(a1,grueso,z1)],'Muralla clara')
            q.face([(e1,grueso,z0),(a1,grueso,z0),(a1,grueso,z1),(e1,grueso,z1)],m)
            q.face([(a1,grueso,z0),(a,0,z0),(a,0,z1-.07),(a1,grueso,z1)],m)
            q.face([(e,0,z0),(e1,grueso,z0),(e1,grueso,z1),(e,0,z1-.07)],m)
        if i in troneras:
            prisma(0.,L,i0,i1,0.,.16)
        for a,e in zip(cuts[::2],cuts[1::2]):
            prisma(a,e,i0 if a == 0. else a-.1,i1 if e == L else e+.1,.1 if i in troneras else 0.,pretil)
    for i in sillares:
        (x,d), (a,c) = ps[i], base[i]
        for side in (-1,1):
            u, v = ps[i+side]
            n = hypot(u-x,v-d)
            t = (u-x)/n, (v-d)/n
            o = (t[1]*side,-t[0]*side)                       # outwards
            for j in range(int((alto-fondo)/.27)):
                z, w = alto-.12-.27*j, (.4,.26)[(j+(side > 0))%2]
                def pt(l, h):
                    f = (alto-h)/(alto-fondo)
                    return x+(a-x)*f+l*t[0]+.02*o[0], d+(c-d)*f+l*t[1]+.02*o[1], h
                k = [pt(-.01,z-.24),pt(w,z-.24),pt(w,z),pt(-.01,z)]
                b.face(k if side > 0 else k[::-1],'Muralla clara')


def garita(b, x, d, z, r=.3):
    """A stone sentry box on a corbel."""
    lathe(b,x,d,[(z-.62,.05),(z-.3,.17),(z-.08,r+.06),(z,r+.06),(z+.01,r),(z+.86,r),(z+.88,r+.09),(z+.95,r+.09)],'Muralla clara',8,pi/8)
    lathe(b,x,d,[(z+.95,r+.02),(z+1.08,.88*r),(z+1.2,.55*r),(z+1.27,.12*r)],'Losas',8,pi/8)
    lathe(b,x,d,[(z+1.25,.03),(z+1.3,.06),(z+1.36,.06),(z+1.41,.02)],'Muralla clara',6)
    for i in range(8):
        f = Plot(b,x,d,z,i*pi/4)
        if f.faces():
            quad(f,0,-r*cos(pi/8)-.012,.36,.06,.3,'reveal')


BAJO = [(2.4,-13.9),(4.4,-16.9),(10.6,-15.4),(11.3,-12.2),(8.6,-9.8)]             # the lower bastion of Guadalupe
TERRAZA = -1.95
b = city_parts()
muralla(b,MURO,0.,boden,troneras=(5,6,10),sillares=(5,6,7,10,11))
muralla(b,BAJO,TERRAZA,boden,pretil=.34,grueso=.36,sillares=(1,2,3))
b.draw('Murallas',0,0,0)


def jardin(points, z=.015, curb=True):
    """A lawn with a low stone edge."""
    mesh('Castle slopes and paving',[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],'Césped')
    b = city_parts()
    for (x,d),(u,v) in zip(points,points[1:]+points[:1]):
        Plot(b,(x+u)/2,(d+v)/2,z,atan2(v-d,u-x)).block(0,0,.005,hypot(u-x,v-d)-.05,.08,.09,'Muralla clara')
    if curb:
        b.draw('Bordillos',0,0,0)


jardin(BAJO[:-1]+[(8.1,-10.8)],TERRAZA,False)
JARDINES = [[(-5.9,-7.2),(-5.8,-9.1),(-4.5,-10.),(-3.7,-8.7),(-3.9,-7.3)],[(1.7,-10.7),(2.1,-12.5),(4.1,-11.5),(6.5,-9.9),(6.2,-8.7),(3.5,-9.)],
            [(-1.7,-6.3),(-1.5,-7.6),(1.8,-7.6),(2.7,-6.3),(.6,-5.5)],[(-13.6,-1.),(-11.,-2.8),(-8.7,-4.),(-6.9,-3.5),(-6.6,-2.2),(-8.8,-1.5),(-10.3,.1),(-12.1,.6)],
            [(5.9,-4.7),(8.3,-5.2),(8.4,-3.4),(6.7,-2.7),(5.4,-3.5)]]
for ps in JARDINES:
    jardin(ps)
b = city_parts()
garita(b,.8,-15.3,.42)
garita(b,15.05,-8.75,.42)
b.draw('Garitas',0,0,0)

# --- The Magdalena bridge --------------------------------------------------------------------------------------------

group('12  •  Puente de la Magdalena')
LUZ, MEDIA = 2.55, .42                         # from pier to pier, and half the width


def rasante(u):
    """The road rises towards the middle of the bridge."""
    return -3.78-.42*(abs(u)/5.1)**1.6


def puente_magdalena(b):
    """Four slightly pointed arches with cutwaters. u runs towards the city, the front looks downstream."""
    q = Plot(b,*PUENTE,0.,CRUCE)
    claros = [(-1.5*LUZ,.98),(-.5*LUZ,1.08),(.5*LUZ,1.08),(1.5*LUZ,.98)]
    us = pasos(-5.6,5.6,.14)
    def intrados(u):
        for c,r in claros:
            t = abs(u-c)/r
            if t < 1.:
                return AGUA+.12+(sqrt((1.12*r)**2-(r*(t+.12))**2))*1.02
        return None
    for u,w in zip(us,us[1:]):
        m = (u+w)/2
        hueco = intrados(m)
        lo = [(intrados(k) or AGUA-.1) if hueco else -6.6 for k in (u,w)]
        for s in (-1,1):
            k = [(u,s*MEDIA,lo[0]),(w,s*MEDIA,lo[1]),(w,s*MEDIA,rasante(w)),(u,s*MEDIA,rasante(u))]
            q.face(k if s < 0 else k[::-1],'Sillería gris')
        if hueco:
            q.face([(u,-MEDIA,lo[0]),(u,MEDIA,lo[0]),(w,MEDIA,lo[1]),(w,-MEDIA,lo[1])],'Sillería gris')
            for s in (-1,1):                    # the ring of voussoirs
                y = s*(MEDIA+.03)
                k = [(u,y,lo[0]),(w,y,lo[1]),(w,y,lo[1]+.17),(u,y,lo[0]+.17)]
                q.face(k if s < 0 else k[::-1],'Sillería clara')
                k = [(u,y,lo[0]+.17),(w,y,lo[1]+.17),(w,s*MEDIA,lo[1]+.17),(u,s*MEDIA,lo[0]+.17)]
                q.face(k if s < 0 else k[::-1],'Sillería clara')
        q.face([(u,-MEDIA,rasante(u)),(w,-MEDIA,rasante(w)),(w,MEDIA,rasante(w)),(u,MEDIA,rasante(u))],'Losa')
        for s in (-1,1):                        # the parapets with their coping
            for z0,z1,o,m_ in ((-.05,0.,.05,'Sillería clara'),(0.,.24,.0,'Sillería gris'),(.24,.29,.03,'Sillería clara')):
                y0, y1 = s*(MEDIA+o), s*(MEDIA-.12-(o if z0 > .1 else 0.))
                for y,g in ((y0,s),(y1,-s)):
                    k = [(u,y,rasante(u)+z0),(w,y,rasante(w)+z0),(w,y,rasante(w)+z1),(u,y,rasante(u)+z1)]
                    q.face(k if g < 0 else k[::-1],m_)
                k = [(u,y0,rasante(u)+z1),(w,y0,rasante(w)+z1),(w,y1,rasante(w)+z1),(u,y1,rasante(u)+z1)]
                q.face(k if s < 0 else k[::-1],m_)
    for u in (-LUZ,0.,LUZ):
        for s,out in ((-1,.42),(1,.62)):         # blunt towards the garden side, pointed against the stream
            plan = [(u-.24,s*(MEDIA-.02)),(u+.24,s*(MEDIA-.02)),(u+.24,s*(MEDIA+.12)),(u,s*(MEDIA+out)),(u-.24,s*(MEDIA+.12))]
            plan = plan if s > 0 else plan[::-1]
            alto = rasante(u)-.42
            rings(q,[[(u+(a-u)*k,c,z) for a,c in plan] for z,k in ((-6.6,1.25),(AGUA+.1,1.1),(AGUA+.12,1.),(alto,1.))],'Sillería gris')
            punta = [(u-.24,s*(MEDIA-.02),alto),(u+.24,s*(MEDIA-.02),alto),(u+.24,s*(MEDIA+.12),alto),(u,s*(MEDIA+out),alto),(u-.24,s*(MEDIA+.12),alto)]
            tip = (u,s*(MEDIA-.01),alto+.34)
            for a,c in zip(punta[1:],punta[2:]+punta[:1]):
                q.face([a,c,tip] if s > 0 else [c,a,tip],'Sillería clara')


b = city_parts()
puente_magdalena(b)
b.draw('Puente de la Magdalena',0,0,0)

# --- The cathedral ----------------------------------------------------------------------------------------------------

group('13  •  Catedral de Santa María')
PIEDRA, CLARA, CUBIERTA = 'Sillería','Sillería clara','Pizarra'
catedral = ejes(CATEDRAL,EJE,K)                # metres: u towards the front, v towards the cloister


def ojival(w, h, n=5):
    """Outline of a pointed opening from the left foot anticlockwise."""
    s = h-.866*w
    bow = [(-w/2+w*cos(a),s+w*sin(a)) for a in (pi/3*i/n for i in range(n+1))]
    return [(-w/2,0.),(w/2,0.)]+bow+[(-a,c) for a,c in bow[-2::-1]]


def redondo(w, h, n=8):
    """Outline of a round-headed opening."""
    return [(-w/2,0.),(w/2,0.)]+[(w/2*cos(pi*i/n),h-w/2+w/2*sin(pi*i/n)) for i in range(n+1)]


def hueco(f, u, y, z, w, h, glass, *, forma=ojival, marco=.35, stone=CLARA, luces=2, rosa=True):
    """An opening in the wall v = y with its frame, mullions and a ring of tracery. In metres."""
    f.face([(u+a,y-.09,z-marco+c) for a,c in forma(w+2*marco,h+2*marco)],stone)
    f.face([(u+a,y-.17,z+c) for a,c in forma(w,h)],glass)
    alto = h-(.8*w if forma is ojival else .5*w)
    for i in range(1,luces):
        f.block(u+w*(i/luces-.5),y-.2,z+alto/2,.2,.14,alto,stone)
    if rosa and luces > 1:
        archivolt(f,u,y-.28,z+h-.55*w,.17*w,.17*w,.17,.14,stone,10,0,tau)
        for s in (-1,1):
            archivolt(f,u+s*w/4,y-.27,z+alto-.1,w/4-.12,.34*w,.14,.12,stone,6)


def estribo(f, u, y, w, out, h, pinaculo=5., m=PIEDRA):
    """A buttress in front of the wall v = y, with set-offs and a pinnacle."""
    f.block(u,y-out/2,h/2-1.5,w,out,h+3.,m)
    frieze(f,u,y-out/2-.2,[(-3.,w+.5,out+.5),(1.2,w+.5,out+.5),(1.7,w,out)],m)
    frieze(f,u,y-out/2,[(h,w+.4,out+.4),(h+.4,w+.4,out+.4),(h+.7,.8*w,.8*out)],CLARA)
    if pinaculo:
        a = min(w,out)*.8
        f.block(u,y-out/2,h+.6+.2*pinaculo,a,a,.4*pinaculo,m)
        frieze(f,u,y-out/2,[(h+.6+.4*pinaculo,a+.4,a+.4),(h+.8+.4*pinaculo,a+.4,a+.4),(h+.6+pinaculo,.12,.12)],CLARA)


def arbotante(f, u, y0, z0, y1, z1, w=.9, canto=1.1, n=6):
    """A flying buttress from (y0, z0) on the pier up to (y1, z1) on the wall."""
    ps = [(lerp(y0,y1,i/n),lerp(z0,z1,i/n)) for i in range(n+1)]
    lo = [(y,z-canto-1.9*(1-sqrt(1-(1-i/n)**2))) for i,(y,z) in enumerate(ps)]
    for (a,c),(e,g),(p,r),(s,t) in zip(ps,ps[1:],lo,lo[1:]):
        f.face([(u-w/2,a,c),(u+w/2,a,c),(u+w/2,e,g),(u-w/2,e,g)],CLARA)
        f.face([(u+w/2,p,r),(u-w/2,p,r),(u-w/2,s,t),(u+w/2,s,t)],PIEDRA)
        f.face([(u-w/2,p,r),(u-w/2,a,c),(u-w/2,e,g),(u-w/2,s,t)],PIEDRA)
        f.face([(u+w/2,a,c),(u+w/2,p,r),(u+w/2,s,t),(u+w/2,e,g)],PIEDRA)


def dosaguas(q, u0, u1, l, h, rise, m, wall, *, vuelo=.7, verga=.25, canto=.45, trim=CLARA, ends=(True,True)):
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
            tri = [(u,s*l/2*-1,h),(u,s*l/2,h),(u,0,top)]
            q.face(tri,wall)
            for t in (-1,1):
                v = [(U,t*B,e-canto),(U,0,top-canto),(U,0,top),(U,t*B,e)]
                q.face(v if t*s < 0 else v[::-1],trim)
    q.tube((A[0],0,top),(A[1],0,top),.3*canto,trim,n=5)


NAVE, ALA, CENTRO = 6.9, 19., -21.             # half widths of nave and aisles, and the middle of the ambulatory


def cuerpo(C):
    """Nave, transept, choir and ambulatory."""
    C.block(16.,0,13.,64.,2*NAVE,30.,PIEDRA)                                            # nave and choir
    C.block(-.5,-1.5,13.,13.,47.,30.,PIEDRA)                                             # transept, v from -25 to 22
    C.block(22.,0,5.5,32.,2*ALA,15.,PIEDRA)                                              # aisles with their chapels
    C.block(-14.,0,6.,14.,2*ALA,16.,PIEDRA)
    dosaguas(C,CENTRO,47.,2*NAVE,28.,7.2,CUBIERTA,PIEDRA,ends=(False,True))
    T = Plot(C,-.5,0,0,pi/2)                                                              # u of T runs towards the cloister
    dosaguas(T,-25.,22.,13.,28.,7.,CUBIERTA,PIEDRA)
    for s in (1,-1):
        f = Plot(C,0,0,0,0. if s > 0 else pi)
        for u0,u1 in ((6.,38.),(-21.,-7.)):
            a, c = (u0,u1) if s > 0 else (-u1,-u0)
            f.face([(a,-ALA-.5,12.9),(c,-ALA-.5,12.9),(c,-NAVE,19.4),(a,-NAVE,19.4)],CUBIERTA)
            f.block((a+c)/2,-ALA-.2,12.7,c-a,.7,.7,CLARA)
            f.block((a+c)/2,-NAVE-.15,27.5,c-a,.5,.8,CLARA)
        for i in range(5):                                                                # bays of the nave
            u = s*(9.2+6.4*i)
            if s > 0:
                hueco(f,u,-ALA,4.2,2.6,6.6,azar.choice(('smoke','curtain','smoke')))
                hueco(f,u,-NAVE,20.6,3.1,6.2,azar.choice(('smoke','honey','curtain')))
            if i < 4 and s > 0:
                estribo(f,u+3.2,-ALA+.1,1.7,2.4,15.5,5.4)
                arbotante(f,u+3.2,-ALA+1.4,18.4,-NAVE,25.4)
        for i in range(2):                                                                # the straight part of the choir
            u = s*(-10.4-6.6*i)
            if s > 0:
                hueco(f,u,-ALA,4.2,2.8,6.8,'smoke')
                hueco(f,u,-NAVE,20.4,3.,6.4,('honey','smoke')[i])
                estribo(f,u-3.3,-ALA+.1,1.7,2.4,15.5,5.4)
                arbotante(f,u-3.3,-ALA+1.4,18.4,-NAVE,25.4)
    # The north transept with the door of San José.
    f = Plot(C,-.5,-25.,0)
    for u in (-6.4,6.4):
        estribo(f,u,.1,2.2,2.6,26.,7.)
    for k,m in ((1.5,CLARA),(1.05,PIEDRA),(.6,CLARA)):
        f.face([(a,-.12-.14*(1.5-k)/.45,c) for a,c in ojival(3.4+2*k,7.6+1.4*k)],m)
    f.face([(a,-.58,c) for a,c in ojival(3.4,7.6)],CLARA)
    f.face([(a,-.64,c) for a,c in ((-1.5,0.),(1.5,0.),(1.5,4.2),(-1.5,4.2))],'Madera')
    f.block(0,-.7,2.1,.3,.2,4.2,CLARA)
    f.block(0,-.7,4.4,3.6,.3,.4,CLARA)
    hueco(f,0,0,13.,5.2,11.4,'honey',luces=3)
    archivolt(f,0,-.4,31.,1.1,1.1,.45,.4,CLARA,14,0,tau)
    f.face([(1.1*cos(tau*i/14),-.2,31.+1.1*sin(tau*i/14)) for i in range(14)],'smoke')
    f.block(0,-.3,11.8,10.6,.5,.5,CLARA)
    f.block(0,-.2,27.8,10.6,.5,.6,CLARA)
    lathe(f,0,.2,[(35.,.5),(36.,.5),(36.2,.9),(36.8,.9),(39.,.05)],CLARA,6)
    lathe(C,7.6,-21.4,[(-2.,2.1),(30.,2.1),(30.2,2.5),(31.,2.5),(37.,.05)],PIEDRA,8,pi/8)       # the stair turret
    # Ambulatory and apse: five sides each, with radiating chapels below and tall lancets above.
    def corona(r, z):
        return [(CENTRO+r*cos(pi/2+pi*i/5),r*sin(pi/2+pi*i/5),z) for i in range(6)]
    rings(C,[corona(ALA+1.,z) for z in (-3.,13.)],PIEDRA)
    rings(C,[corona(ALA+1.5,z) for z in (12.5,13.2)],CLARA)
    rings(C,[corona(NAVE+.6,z) for z in (10.,28.)],PIEDRA)
    rings(C,[corona(NAVE+1.1,z) for z in (27.4,28.2)],CLARA)
    for (a,c),(e,g) in zip(zip(corona(ALA+1.5,13.2),corona(ALA+1.5,13.2)[1:]),zip(corona(NAVE+.6,19.6),corona(NAVE+.6,19.6)[1:])):
        C.face([a,c,g,e],CUBIERTA)
        C.tube(c,g,.28,CLARA,n=4)
    borde = corona(NAVE+1.2,28.2)
    for a,c in zip(borde,borde[1:]):
        C.face([a,c,(CENTRO+.4,0,35.2)],CUBIERTA)
        C.tube(c,(CENTRO+.4,0,35.2),.22,CLARA,n=4)
    for i in range(5):
        a = pi/2+pi*(i+.5)/5
        for r,z,w,h in ((ALA+1.,3.6,3.2,7.8),(NAVE+.6,19.8,2.5,7.2)):
            f = Plot(C,CENTRO+r*cos(pi/10)*cos(a),r*cos(pi/10)*sin(a),0.,a+pi/2)
            if f.faces():
                hueco(f,0,0,z,w,h,azar.choice(('honey','smoke','amber') if r < 10 else ('smoke','curtain','honey')))
    for i in range(6):
        a = pi/2+pi*i/5
        f = Plot(C,CENTRO+(ALA+.8)*cos(a),(ALA+.8)*sin(a),0.,a+pi/2)
        estribo(f,0,0,1.8,2.6,16.,6.)
        arbotante(f,0,1.,19.,ALA-NAVE+.4,26.)
    lathe(C,CENTRO+.4,0,[(35.,.5),(36.4,.4),(36.7,.8),(37.3,.8),(37.6,.2),(40.,.08)],'Dorado',6)


def torre(t):
    """One of the two towers of Ventura Rodríguez's front, 50 metres high."""
    A = 11.
    t.block(0,0,13.4,A,A,32.8,PIEDRA)
    frieze(t,0,0,[(-3.,A+1.,A+1.),(2.,A+1.,A+1.),(2.6,A+.2,A+.2)],PIEDRA)
    for z,o in ((11.5,.5),(21.,.5)):
        frieze(t,0,0,[(z-.4,A,A),(z,A+2*o,A+2*o),(z+.5,A+2*o,A+2*o),(z+.8,A,A)],CLARA)
    frieze(t,0,0,[(28.6,A,A),(29.,A+.6,A+.6),(29.5,A+1.7,A+1.7),(30.1,A+1.7,A+1.7),(30.4,A-.2,A-.2)],CLARA)
    B = 9.8                                                                                # the belfry
    t.block(0,0,35.4,.62*B,.62*B,10.4,'reveal')
    for s in (-1,1):
        for r in (-1,1):
            t.block(s*(B/2-1.45),r*(B/2-1.45),35.4,2.9,2.9,10.4,PIEDRA)
    frieze(t,0,0,[(40.4,B-.1,B-.1),(40.8,B+.5,B+.5),(41.3,B+.5,B+.5),(41.5,B+1.7,B+1.7),(42.1,B+1.7,B+1.7),(42.3,B,B)],CLARA)
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        if not f.faces():
            continue
        for s in (-1,1):
            f.block(s*(A/2-.86),-A/2-.1,14.,1.8,.4,29.,CLARA)
        f.face([(1.15*cos(tau*j/14),-A/2-.1,25.4+1.15*sin(tau*j/14)) for j in range(14)],'smoke')
        archivolt(f,0,-A/2-.3,25.4,1.15,1.15,.5,.35,CLARA,14,0,tau)
        hueco(f,0,-A/2,14.6,1.7,3.8,'smoke',forma=redondo,luces=1,stone=CLARA)
        # The round arch of the belfry between its columns, with a bell.
        way = [(1.85*cos(pi*j/10),36.4+1.85*sin(pi*j/10)) for j in range(11)]
        for (a,c),(e,g) in zip(way,way[1:]):
            f.face([(e,-B/2+.2,g),(a,-B/2+.2,c),(a,-B/2+.2,40.5),(e,-B/2+.2,40.5)],PIEDRA)
            f.face([(e,-B/2+1.8,g),(a,-B/2+1.8,c),(a,-B/2+.2,c),(e,-B/2+.2,g)],PIEDRA)
        archivolt(f,0,-B/2-.05,36.4,1.85,1.85,.5,.3,CLARA,10)
        f.block(0,-B/2+.7,31.1,3.8,.5,1.6,CLARA)
        lathe(f,0,-B/2+1.4,[(33.6,1.25),(34.3,1.),(36.,.72),(36.6,.3)],'Bronce',10)
        for s in (-1,1):
            for u in (2.55,4.):
                f.vertical(s*u,-B/2-.32,31.4,39.4,.42,CLARA,.36,7)
                f.block(s*u,-B/2-.32,30.9,1.1,1.,1.1,CLARA)
                frieze(f,s*u,-B/2-.32,[(39.3,.7,.7),(40.3,1.2,1.1),(40.5,1.2,1.1)],CLARA)
        for j in range(13):                                                                  # the balustrade with its urns
            f.vertical(-4.8+.8*j,-B/2-.45,42.2,43.4,.16,CLARA,n=5)
        f.block(0,-B/2-.45,43.5,B+1.2,.45,.3,CLARA)
        for u in (-1,1):
            lathe(f,u*(B/2+.3),-B/2-.45,[(42.1,.55),(43.7,.55),(43.9,.35),(44.4,.62),(44.9,.6),(45.2,.2),(45.9,.05)],CLARA,8)
    lathe(t,0,0,[(42.2,4.35),(47.,4.35),(47.2,4.9),(47.8,4.9)],PIEDRA,8,pi/8)                    # the octagon
    for i in range(8):
        f = Plot(t,0,0,0,i*pi/4)
        if f.faces():
            hueco(f,0,-4.02,43.6,1.3,2.6,'smoke' if i%2 else 'honey',forma=redondo,luces=1,marco=.3)
    campana = [(47.8,4.55),(48.6,4.45),(49.5,4.),(50.4,3.2),(51.2,2.3),(51.9,1.65),(52.5,1.4)]
    lathe(t,0,0,campana,'Losas',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        for (z,r),(y,s) in zip(campana,campana[1:]):
            t.tube((r*cos(a),r*sin(a),z),(s*cos(a),s*sin(a),y),.2,CLARA,n=4)
    lathe(t,0,0,[(52.4,1.8),(52.9,1.8),(53.,1.),(53.5,1.),(54.2,.4)],CLARA,8)
    lathe(t,0,0,[(54.,.2),(54.4,.62),(54.9,.62),(55.2,.2)],'Dorado',8)
    t.block(0,0,56.4,.22,.22,2.6,'Hierro')
    t.block(0,0,56.7,1.4,.22,.22,'Hierro')


b = city_parts()
C = Plot(b,*CATEDRAL,0.,EJE,K)
cuerpo(C)
C.block(43.,0,14.,10.,20.,34.,PIEDRA)                          # the front between the towers, seen from behind
for v in (14.8,-14.8):
    torre(Plot(C,42.5,v))
b.draw('Catedral',0,0,0)

# --- The cloister and the canons' quarters -------------------------------------------------------------------------------

group('14  •  Claustro')
CLAUSTRO = (-9.,44.)                            # its middle in the cathedral's metres
PANES = ('cool','smoke','cool','curtain','smoke','cool','honey','curtain','amber','cool')


def anillo(q, u, v, rows, m):
    """Loft squares around (u, v) through (half side, height) without closing them."""
    rings(q,[[(u+a*r,v+c*r,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for r,z in rows],m,False)


def claustro(C):
    """Two storeys of galleries around a garden: Gothic tracery below, a low arcade above."""
    u, v = CLAUSTRO
    A, B, H = 21.,13.6,11.                      # half the outer and the inner side, and the eaves
    anillo(C,u,v,[(A,-3.),(A,H)],PIEDRA)
    anillo(C,u,v,[(A,H-.5),(A+.6,H-.4),(A+.6,H)],CLARA)
    anillo(C,u,v,[(A+.6,H),(17.3,H+2.6)],TEJA_CLAUSTRO)
    anillo(C,u,v,[(17.3,H+2.6),(B-.5,H-.2)],TEJA_CLAUSTRO)
    anillo(C,u,v,[(B-.5,H-.2),(B,H-.5),(B,0.)],PIEDRA)
    for a in (pi/2,pi):                          # the two galleries that face the camera across the garden
        f = Plot(C,u,v,0.,a+pi/2)
        f = Plot(C,u,v,0.,0. if a > 3. else -pi/2)
        for i in range(6):
            k = (i-2.5)*4.4
            f.face([(k+c,B-.1,e) for c,e in ojival(3.5,6.4)],'reveal')
            for s in (-1,0,1):
                f.block(k+s*.85,B-.2,1.9,.18,.2,3.8,CLARA)
            archivolt(f,k,B-.25,4.9,.7,.7,.16,.14,CLARA,10,0,tau)
            f.block(k-2.2,B-.6,4.2,.8,1.2,8.4,CLARA)
            for s in (-1,1):
                f.face([(k+s*1.+c,B-.1,7.7+e) for c,e in redondo(1.6,2.3)],'smoke')
        f.block(0,B-.3,7.2,2*B,.6,.35,CLARA)
    quad_ = [(u+a*(B-.05),v+c*(B-.05),.12) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
    C.face(quad_,'Césped')
    for a,l,w in ((0.,2*B,2.2),(0.,2.2,2*B)):
        C.block(u,v,.12,l-.2,w,.16,'Grava')
    lathe(C,u,v,[(0.,2.2),(.9,2.2),(1.,2.5),(1.3,2.5),(1.3,2.),(1.,2.)],CLARA,8,pi/8)


TEJA_CLAUSTRO = 'Teja vieja'


def cuerpo_menor(C, u, v, w, l, h, rise, *, turn=0., wall=PIEDRA, roof='Teja', plan=(3.6,(3.,)), ends=True):
    """A plain wing with small windows. plan is the spacing of the bays and the sills of the rows."""
    q = Plot(C,u,v,0.,turn)
    q.block(0,0,h/2-2.,w,l,h+4.,wall)
    dosaguas(q,-w/2,w/2,l,h,rise,roof,wall)
    q.block(0,0,h-.25,w+.4,l+.6,.5,CLARA)
    for side in range(4):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        span, out = (l,w/2) if side%2 else (w,l/2)
        n = max(1,round(span/plan[0]))
        for i in range(n):
            for z in plan[1]:
                k = (i+.5)*span/n-span/2
                f.face([(k+a,-out-.09,z-.3+c) for a,c in ((-.95,0),(.95,0),(.95,2.9),(-.95,2.9))],CLARA)
                f.face([(k+a,-out-.17,z+c) for a,c in ((-.65,0),(.65,0),(.65,2.3),(-.65,2.3))],azar.choice(PANES))
    return q


b = city_parts()
C = Plot(b,*CATEDRAL,0.,EJE,K)
claustro(C)
# The Barbazana chapel with its buttresses and stone roof.
q = Plot(C,-37.5,38.,0.)
q.block(0,0,6.5,14.,14.,19.,PIEDRA)
frieze(q,0,0,[(15.5,14.,14.),(15.9,15.2,15.2),(16.5,15.2,15.2),(16.6,14.4,14.4)],CLARA)
frieze(q,0,0,[(16.5,14.8,14.8),(23.,.3,.3)],'Losas')
lathe(q,0,0,[(22.4,.5),(23.4,.8),(24.,.3),(25.2,.05)],CLARA,6)
for i in range(4):
    f = Plot(q,0,0,0,i*pi/2)
    if f.faces():
        hueco(f,0,-7.,5.4,2.6,7.2,'honey')
        for s in (-1,1):
            estribo(f,s*6.4,-6.9,1.5,1.5,14.6,4.)
cuerpo_menor(C,-27.,25.8,20.,9.6,10.,2.8,roof='Teja vieja',plan=(4.6,(5.4,)))                        # the sacristies
cuerpo_menor(C,-36.,55.,12.,18.,11.5,3.,turn=pi/2,roof='Teja',plan=(3.8,(3.,7.4)))                     # the canons' wing
cuerpo_menor(C,-9.,71.,46.,11.,13.,3.4,roof='Teja parda',plan=(4.2,(4.,9.)))                           # the old dormitory
cuerpo_menor(C,18.,46.,40.,10.,14.,3.4,turn=pi/2,roof='Teja vieja',plan=(5.,(9.,)))                    # the refectory
q = Plot(C,16.,72.)                              # the kitchen and its chimney of 24 metres, with four small ones
q.block(0,0,5.,12.,12.,16.,PIEDRA)
frieze(q,0,0,[(12.6,12.8,12.8),(13.2,12.8,12.8),(13.2,8.4,8.4),(21.4,3.2,3.2),(21.6,3.8,3.8),(22.2,3.8,3.8)],'Sillería gris')
q.block(0,0,23.2,2.2,2.2,2.2,'reveal')
for s in (-1,1):
    for r in (-1,1):
        q.block(s*1.1,r*1.1,23.2,.6,.6,2.2,CLARA)
        frieze(q,s*5.,r*5.,[(13.,2.4,2.4),(16.8,1.1,1.1),(17.8,1.1,1.1),(18.6,.1,.1)],'Sillería gris')
frieze(q,0,0,[(24.2,3.6,3.6),(24.6,3.6,3.6),(27.2,.1,.1)],'Sillería gris')
b.draw('Claustro y Barbazana',0,0,0)

# --- Houses of the old town -----------------------------------------------------------------------------------------------

group('15  •  Casas')
REVOCOS = ('Revoco crema','Revoco naranja','Revoco blanco','Revoco rojo','Revoco amarillo','Revoco salmón','Revoco ocre','Revoco siena','Revoco crema','Revoco gris','Revoco naranja','Revoco verde')
r = Random(717)


def vano(f, u, y, z, w, h, trim='Recercado', fine=1, glass=None):
    """A window in the wall v = y."""
    quad(f,u,y-.012,z-.03,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass or r.choice(PANES))
    if fine > 1:
        f.block(u,y-.035,z+h+.05,w+.12,.07,.04,trim)
        f.block(u,y-.028,z+h/2,.02,.014,h,'Madera blanca')


def balcon(f, u, y, z, w, h=.2, out=.15):
    """A slab with an iron railing, now and then with flowers."""
    f.block(u,y-out/2,z-.018,w,out,.036,'Recercado')
    f.block(u,y-out+.01,z+h,w,.02,.02,'Hierro')
    n = max(4,round(w/.085))
    for i in range(n+1):
        quad(f,u+w*(i/n-.5),y-out+.01,z,.012,h,'Hierro')
    for s in (-1,1):
        f.block(u+s*w/2,y-out/2,z+h,.018,out,.02,'Hierro')


def mirador(f, u, y, z, w, s, levels, out=.18, m='Madera blanca'):
    """A stack of glazed balconies in front of the wall v = y, one per floor of height s."""
    n = max(2,round(w/.17))
    f.block(u,y-out/2,z+levels*s/2,w,out,levels*s,m)
    for j in range(levels):
        low, glass = z+j*s, r.choice(('cool','smoke','cool','curtain','honey','cool'))
        for i in range(n):
            a = u+((i+.5)/n-.5)*(w-.03)
            quad(f,a,y-out-.008,low+.27*s,(w-.03)/n-.03,.6*s,glass)
        for k in (-1,1):
            a = u+k*(w/2+.008)
            f.face([(a,y-out/2-k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.87*s),(a,y-out/2-k*.33*out,low+.87*s)],glass)
        f.block(u,y-out/2-.01,low,w+.05,out+.03,.035,'Recercado')
    f.block(u,y-out/2-.02,z+levels*s+.015,w+.09,out+.07,.05,'Recercado')


def tejado(q, w, l, h, rise, m, wall, over=.17, verge=.02):
    """A gabled roof with its ridge along u and the deep timber eaves of Navarre."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-.05),(s*A,-s*B,e-.05),(s*A,-s*B,e),(-s*A,-s*B,e)],'Madera')
        q.face([(s*A,-s*B,e-.05),(-s*A,-s*B,e-.05),(-s*A,-s*b,h-.05),(s*A,-s*b,h-.05)],'Madera')
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.05),(s*A,0,top-.05),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)


def copete(q, w, l, h, rise, m, over=.17, u=0., v=0.):
    """A hipped roof."""
    W, L = w+2*over, l+2*over
    e = max(.06,W-L) if W > L else max(.06,L-W)
    frieze(q,u,v,[(h-.05,W,L),(h,W,L)],'Madera')
    frieze(q,u,v,[(h,W,L),(h+rise,*((e,.06) if W > L else (.06,e)))],m)


def chimenea(q, u, v, z0, z1, w=.16):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,r.choice(('Cal','Ladrillo','Revoco crema')))
    q.block(u,v,z1,w*1.3,w*1.55,.04,'Granito gris')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.05,.06,.06,.08,'Ladrillo')


PLANES = {1:('b','m'), 2:('bb','mb','bb','bm','vb'), 3:('bbb','bmb','bbb','mbm','vbv'), 4:('bbbb','mbbm','bmmb','vbbv'), 5:('bbbbb','mbbbm','bmbmb'), 6:('mbbbbm','bbmmbb')}


def fachada(f, w, y, floors, s, plan, trim='Recercado', fine=2, shop=True):
    """One letter per bay: m glazed stack, b balcony, v window. An arcade of shops and doors below."""
    n = len(plan)
    t = w/n
    tone, iron = r.choice(('Lona','Lona roja','Verja')), r.random() < .8
    quad(f,0,y-.006,-.2,w,s+.2,'Sillería' if shop else 'Mampostería')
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
            mirador(f,u,y,1.06*s,min(.8*t,.6),s*(floors-1.14)/(floors-1),floors-1,m='Madera blanca' if iron else 'Madera')
            continue
        for j in range(1,floors):
            vano(f,u,y,(j+.13)*s,min(.42*t,.25),(.64 if j < floors-1 else .5)*s,trim,fine)
            if plan[i] == 'b' and fine > 1 and (j < floors-1 or floors < 4):
                balcon(f,u,y,(j+.11)*s,.7*t)


def casa(p, x, d, z, w, l, turn, floors, wall, roof, plan, *, s=.5, rear=None, flank=(), hip=False, stacks=1, fine=2, shop=True, rise=None):
    """A house, w x l around (x, d), whose front looks towards -v. flank lists side walls on a street, -1 left and 1 right."""
    q, h = Plot(p,x,d,z,turn), floors*s
    trim = 'Recercado' if wall not in ('Revoco blanco','Cal') else 'Revoco crema'
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    if q.faces():
        fachada(q,w,-l/2,floors,s,plan,trim,fine,shop)
    f = Plot(q,0,0,0,pi)
    if f.faces():
        fachada(f,w,-l/2,floors,s,rear or r.choice(PLANES[len(plan)]),trim,1,False)
    for side in (1,-1):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        if side in flank:
            k = max(1,min(6,round(l/.68)))
            fachada(f,l,-w/2,floors,s,r.choice(PLANES[k]),trim,fine,shop)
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


def hilera(p, seed, a, b, widths=(1.15,2.), *, l=2.3, floors=(4,5,5), s=.5, flank=(0,0), tones=REVOCOS, plans=None, fine=2, hips=.06, gap=0., shop=True):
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
        deep, o = l*r.uniform(.93,1.06), r.uniform(0.,.07)
        x, d = a[0]+m*cos(t)-(deep/2+o)*sin(t), a[1]+m*sin(t)+(deep/2+o)*cos(t)
        if r.random() < gap or not plots.fits(x,d,.86*w,.86*deep,t):
            continue
        plots.reserve(x,d,w,deep,t,fixed=True)
        town.reserve(x,d,w+.5,deep+.5,t)
        ends = tuple(k for k,on in ((-1,flank[0] and i == 0),(1,flank[1] and i == len(cuts)-2)) if on)
        n = max(1,min(6,round(w/.58)))
        casa(p,x,d,suelo(x+deep/2*sin(t),d-deep/2*cos(t)),w-.02,deep,t,r.choice(floors),tone,roof,r.choice((plans or PLANES)[n]),s=s,flank=ends,
             fine=fine,hip=bool(ends) or r.random() < hips,stacks=r.choice((1,1,2)),shop=shop)


for u,v,w,l in ((4.,0.,92.,42.),(-.5,0.,16.,54.),(-9.,46.,62.,60.)):          # the cathedral and its cloister
    x, d = catedral(u,v)
    plots.reserve(x,d,w*K+.3,l*K+.3,EJE,fixed=True)
    town.reserve(x,d,w*K+.5,l*K+.5,EJE)
b = city_parts()
# Along the Ronda Barbazán, then the rows behind it.
hilera(b,31,(-25.4,8.9),(-12.7,.6),(1.2,2.),floors=(4,5,5,4),flank=(0,1))
hilera(b,32,(-22.4,12.9),(-10.9,5.4),(1.2,2.),floors=(4,5,5),fine=1)
b.draw('Casas de la Ronda',0,0,0)
b = city_parts()
# Behind the Portal de Francia, on Calle del Carmen and up to the Navarrería.
hilera(b,41,(9.4,-4.7),(15.2,-3.2),(1.15,1.8),floors=(4,5,4),flank=(1,1))
hilera(b,42,(9.,-.8),(18.4,1.5),(1.15,1.9),floors=(5,5,4),flank=(1,1))
hilera(b,43,(21.4,2.2),(31.,4.6),(1.2,2.),floors=(3,4),flank=(1,0))
hilera(b,44,(9.6,3.4),(14.6,4.6),(1.15,1.9),floors=(5,5,4),flank=(1,0))
hilera(b,47,(14.7,4.62),(22.4,6.6),(1.15,1.9),floors=(4,4,3),flank=(0,1))
hilera(b,45,(8.8,7.4),(14.4,8.8),(1.2,2.),floors=(5,4,5),flank=(1,1),fine=1)
hilera(b,46,(5.3,-7.9),(8.1,-6.5),(1.1,1.5),floors=(2,3,2),s=.46,l=1.7,flank=(1,1),shop=False)
b.draw('Casas del Carmen',0,0,0)

# --- The gate, the inn and the palace -------------------------------------------------------------------------------------

group('16  •  Portal de Francia')


def portal(b):
    """The gate of 1553 with the arms of Charles V. The deck of the drawbridge is down."""
    q, z = Plot(b,*PUERTA[0],0.,PUERTA[1]), -1.72
    q.block(0,.12,-.6,2.3,.8,3.,'Sillería')
    q.block(0,.12,-1.95,2.46,.96,.7,'Muralla clara')
    q.block(0,.12,.9,2.46,.96,.09,CLARA)
    polygon(q,[(-1.1,.94),(1.1,.94),(0.,1.42)],-.24,.5,CLARA)
    lathe(q,0,.0,[(1.38,.05),(1.46,.1),(1.56,.1),(1.62,.02)],CLARA,8)
    for s in (-1,1):
        q.block(s*.98,-.33,-.4,.26,.12,2.5,CLARA)
        lathe(q,s*.98,-.1,[(.94,.1),(1.1,.1),(1.14,.05),(1.24,.11),(1.34,.1),(1.42,.02)],CLARA,8)
    arch(q,0,-.29,z,.86,1.3,.43,'reveal',12)
    archivolt(q,0,-.37,z+.87,.43,.43,.17,.1,CLARA,12)
    for s in (-1,1):
        q.block(s*.515,-.32,z+.43,.17,.1,.87,CLARA)
    q.block(0,-.31,.18,.74,.06,.92,CLARA)                         # the arms
    polygon(q,[(-.2,.02),(-.14,-.12),(0.,-.2),(.14,-.12),(.2,.02),(.2,.36),(-.2,.36)],-.39,.06,'Muralla')
    polygon(q,[(-.3,.3),(-.12,.14),(.12,.14),(.3,.3),(.17,.46),(0.,.38),(-.17,.46)],-.42,.05,'Sillería gris')
    q.block(0,-.95,z+.02,.92,1.3,.08,'Madera')
    for i in range(6):
        q.block(0,-.42-.2*i,z+.065,.9,.03,.012,'573823')
    for s in (-1,1):
        q.tube((s*.4,-1.5,z+.06),(s*.4,-.3,-.18),.016,'Hierro',n=4)
        q.block(s*.4,-.29,-.18,.1,.06,.12,'Hierro')
        q.block(s*.56,-1.,z+.2,.09,1.2,.34,'Muralla clara')


b = city_parts()
portal(b)
b.draw('Portal de Francia',0,0,0)
plots.reserve(*PUERTA[0],2.6,3.4,PUERTA[1],fixed=True)

group('17  •  Caballo Blanco')
MESON = (-1.5,-9.7),-.42


def crucero(b, x, d, z, h=1.1):
    """A wayside cross on steps."""
    for i in range(3):
        lathe(b,x,d,[(z+.07*i,.34-.08*i),(z+.07*i+.07,.34-.08*i)],'Muralla clara',8,pi/8)
    b.vertical(x,d,z+.2,z+.72*h,.035,CLARA,.03,8)
    lathe(b,x,d,[(z+.7*h,.03),(z+.73*h,.075),(z+.77*h,.075)],CLARA,8)
    b.block(x,d,z+.89*h,.05,.045,.26*h,CLARA)
    b.block(x,d,z+.9*h,.24*h,.045,.05,CLARA)


def meson(b):
    """The inn: stones of an old palace with pointed windows, a timber gallery and a porch."""
    q = Plot(b,*MESON[0],0.,MESON[1])
    w, l, h = 2.7,1.7,1.22
    q.block(0,0,h/2-.1,w,l,h+.2,'Mampostería')
    tejado(q,w,l,h,.46,TEJAS[1],'Mampostería',.2,.08)
    for s in (-1,1):
        q.block(s*w/2,-l/2,h/2,.16,.12,h,CLARA)
    def ojo(f, u, y, z, w, h, glass):
        f.face([(u+a,y-.016,z-.035+c) for a,c in ojival(w+.09,h+.09)],CLARA)
        f.face([(u+a,y-.028,z+c) for a,c in ojival(w,h)],glass)
    for u,g in ((-.95,'honey'),(-.35,'amber')):
        for t in (-.12,.12):
            ojo(q,u+t,-l/2,.68,.15,.36,g)
    ojo(q,-.62,-l/2,-.02,.3,.52,'Madera')
    quad(q,-1.08,-l/2-.02,.18,.22,.24,'honey')
    quad(q,-.16,-l/2-.02,.18,.22,.24,'honey')
    q.block(.72,-l/2-.15,.6,1.1,.3,.05,'Madera')                          # the gallery on its posts
    q.block(.72,-l/2-.28,.84,1.1,.025,.03,'Madera')
    for i in range(12):
        q.block(.72+1.08*(i/11-.5),-l/2-.28,.73,.018,.018,.22,'Madera')
    for u in (.2,.72,1.24):
        q.block(u,-l/2-.27,.56,.05,.05,1.1,'Madera')
    for u in (.45,.98):
        quad(q,u,-l/2-.012,.68,.3,.38,'honey')
        quad(q,u,-l/2-.012,.05,.34,.44,'Madera')
    for side in (-1,1):
        f = Plot(q,0,0,0,side*pi/2)
        if f.faces():
            ojo(f,0,-w/2,.68,.17,.38,'honey')
            quad(f,0,-w/2-.012,.12,.3,.3,'cool')
    chimenea(q,-.8,.2,h+.1,h+.72,.2)
    q.block(1.95,.15,.42,1.2,1.2,.9,'Mampostería')                          # the porch
    copete(q,1.2,1.2,.88,.26,TEJAS[0],.14,1.95,.15)
    for u in (1.65,2.2):
        ojo(q,u,-.45,.1,.26,.5,'honey')


b = city_parts()
meson(b)
crucero(b,3.2,-11.1,0.,1.35)
b.draw('Mesón del Caballo Blanco',0,0,0)
plots.reserve(-1.2,-9.6,4.2,2.6,MESON[1],fixed=True)

group('18  •  Palacio de los Reyes')
PALACIO = (18.7,-4.2),.2
b = city_parts()
q = Plot(b,*PALACIO[0],0.,PALACIO[1])
q.block(-.6,0,1.05,4.4,2.5,2.4,'Sillería')
copete(q,4.4,2.5,2.25,.5,TEJAS[0],.16,-.6,0)
q.block(2.3,.35,1.5,1.7,2.5,3.3,'Sillería clara')                          # the square tower of the archive
q.block(2.3,.35,3.17,1.8,2.6,.08,'Granito gris')
for side in range(4):
    f = Plot(q,-.6,0,0,side*pi/2)
    if f.faces():
        span, out = (2.5,2.2) if side%2 else (4.4,1.25)
        n = 3 if side%2 else 6
        for i in range(n):
            u = (i+.5)*span/n-span/2
            for z,k in ((.35,.3),(1.15,.52),(1.86,.2)):
                quad(f,u,-out-.012,z-.04,.3,k+.08,CLARA)
                quad(f,u,-out-.022,z,.22,k,r.choice(PANES))
        for i in range(4 if side%2 == 0 else 0):                              # Gothic buttresses towards the river
            f.block(-1.76+1.17*i,-out-.1,.8,.2,.24,2.2,'Sillería')
for side in range(4):
    f = Plot(q,2.3,.35,0,side*pi/2)
    if f.faces():
        for i in range(3):
            quad(f,(i-1)*.42,-(.85 if side%2 else 1.25)-.012,.5+.72*i,.1,.6,'smoke')
b.draw('Palacio de los Reyes de Navarra',0,0,0)
plots.reserve(*q.point(.2,0)[:2],6.4,3.,PALACIO[1],fixed=True)

# --- The Magdalena quarter, the mill and the kitchen gardens -------------------------------------------------------------

group('20  •  Magdalena y huertas')
LIBRE = ((CAMINO,.75),(VERGEL,.65),(RONDA,.95),(MAGDALENA,.75),(FLUVIAL,.65),(ALDEA,.65))


# The floodlights at the foot of the ramparts, kept clear of shrubs.
FOCOS = [(x,float(frente(x))-(1.4 if 2. < x < 9. else 2.1)) for x in (-21.,-15.2,-9.6,-5.4,-1.2,3.2,6.6,17.,21.)]
for x,d in FOCOS:
    plots.reserve(x,d,1.3,1.,0.,fixed=True)


def ribera(x, d):
    """Metres from the water."""
    s, o = ARGA.cerca(x,d)
    return float(abs(o)-medio(s))


def bajo(x, d, w, l, turn):
    """The lowest ground under a house."""
    p = ejes((x,d),turn)
    return min(suelo(*p(a*w/2,c*l/2)) for a in (-1,1) for c in (-1,1))


def alto(x, d, w, l, turn):
    """The highest ground under a bed."""
    p = ejes((x,d),turn)
    return max(suelo(*p(a*w/4,c*l/4)) for a in range(-2,3) for c in range(-2,3))


def hastial(q, w, l, h, rise, roof, wall, over=.2, verge=.14):
    """A roof whose ridge runs from front to back, so that the gable looks at the viewer."""
    t = Plot(q,0,0,0,pi/2)
    tejado(t,l,w,h,rise,roof,wall,over,verge)


def caserio(p, x, d, turn, w=2.5, l=2., n=2, *, wall='Cal', roof=None, gable=False, s=.5, porche=0, stone=True, puerta='Verja'):
    """A country house of Navarre: white walls, stone corners, small windows and a low tile roof."""
    z, roof = bajo(x,d,w,l,turn), roof or r.choice(TEJAS)
    q, h = Plot(p,x,d,z,turn), .1+n*s
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    q.block(0,0,-.2,w+.05,l+.05,.6,'Mampostería')
    for side in range(4):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        span, y = (l,-w/2) if side%2 else (w,-l/2)
        if stone:
            for t in (-1,1):
                for i in range(int(h/.2)):
                    k = (.2,.12)[(i+(t > 0))%2]
                    quad(f,t*(span/2-k/2),y-.012,.02+.2*i,k,.17,'Sillería')
        k = max(2,round(span/.72))
        door = r.randrange(k) if side == 0 else -1
        for i in range(k):
            u = (i+.5)*span/k-span/2
            for j in range(n):
                if j == 0 and i == door:
                    f.face([(u+a,y-.032,c) for a,c in redondo(.4,.5)],'Sillería')
                    f.face([(u+a,y-.04,c) for a,c in redondo(.28,.43)],puerta)
                    continue
                vano(f,u,y,.17+j*s,.19,.26,'Sillería',1,r.choice(('cool','smoke','honey','curtain','amber')))
                if r.random() < .8:
                    for t in (-1,1):
                        f.block(u+t*.155,y-.024,.3+j*s,.09,.025,.28,puerta)
    if gable:
        hastial(q,w,l,h,.2*w,roof,wall)
        vano(q,0,-l/2,h+.03,.15,.17,'Sillería',1,'honey')
    else:
        tejado(q,w,l,h,.21*l,roof,wall,.2,.12)
    if porche:
        t = Plot(q,porche*(w/2+.42),.1,0.)
        for a in (-.32,.32):
            t.block(a*porche,-l/2+.3,.32,.07,.07,.7,'Madera')
            t.block(a*porche,l/2-.5,.32,.07,.07,.7,'Madera')
        t.face([(-.46,-l/2+.1,.62),(.46,-l/2+.1,.62),(.46,l/2-.2,.82),(-.46,l/2-.2,.82)],roof)
        t.block(0,-l/2+.1,.6,.92,.03,.05,'Madera')
    chimenea(q,.28*w,.1*l,h,h+(.2*w if gable else .21*l)+.22)
    plots.reserve(x,d,w+.5,l+.7,turn,fixed=True)
    return q


def tapia(b, pts, h=.3, m='Mampostería', w=.13):
    """A garden wall with a coping."""
    for (x,d),(u,v) in zip(pts,pts[1:]):
        n = max(1,round(hypot(u-x,v-d)/.9))
        for i in range(n):
            (a,c),(e,g) = ((lerp(x,u,k/n),lerp(d,v,k/n)) for k in (i,i+1))
            z, t = min(suelo(a,c),suelo(e,g)), atan2(g-c,e-a)
            q = Plot(b,(a+e)/2,(c+g)/2,z,t)
            L = hypot(e-a,g-c)
            q.block(0,0,h/2-.15,L-.004,w,h+.3,m)
            q.block(0,0,h+.02,L-.004,w+.06,.05,'Muralla clara')


b = city_parts()
# The mill of Caparroso above its weir, on the city's bank.
x, d, t = orilla(-15.4,1.35)
MOLINO = (x,d), t
q = Plot(b,x,d,VEGA-.2,t)
q.block(0,0,.6,3.3,1.7,2.9,'Mampostería')
q.block(0,-.75,-.4,3.5,.5,1.4,'Muralla')
tejado(q,3.3,1.7,2.05,.36,TEJAS[1],'Mampostería',.2,.1)
for side in range(4):
    f = Plot(q,0,0,0,side*pi/2)
    if f.faces():
        span, y = (1.7,-1.65) if side%2 else (3.3,-.85)
        for i in range(2 if side%2 else 4):
            u = (i+.5)*span/(2 if side%2 else 4)-span/2
            for z in (.62,1.22,1.74):
                vano(f,u,y,z,.2,.26 if z < 1.7 else .16,CLARA,1)
for u in (-.9,.1):
    arch(q,u,-1.01,-.85,.5,.62,.25,'reveal',8)
    archivolt(q,u,-1.05,-.48,.25,.25,.08,.05,CLARA,8)
q.block(2.3,.1,.5,1.3,1.3,1.8,'Cal')
copete(q,1.3,1.3,1.42,.3,TEJAS[0],.16,2.3,.1)
for z in (.35,.95):
    vano(q,2.3,-.55,z,.2,.26,CLARA,1,'honey')
chimenea(q,-1.,.2,2.2,2.75)
plots.reserve(x,d,5.6,2.6,t,fixed=True)
b.draw('Molino de Caparroso',0,0,0)

b = city_parts()
r = Random(88)
crucero(b,*puente(-6.5,-1.25),suelo(*puente(-6.5,-1.25)),1.2)
caserio(b,-12.6,-31.6,.12,2.9,2.1,2,gable=True,puerta='Lona roja')
caserio(b,-16.9,-31.,.05,2.6,2.,2,wall='Revoco ocre',porche=1)
caserio(b,-21.4,-31.4,-.1,3.,2.2,2,gable=True)
caserio(b,-10.1,-37.4,.5,2.7,2.,2,wall='Cal',porche=-1,puerta='Lona roja')
caserio(b,-15.2,-37.9,.2,3.,2.2,2,wall='Revoco crema')
caserio(b,-19.9,-38.4,.1,2.6,2.1,2,wall='Cal',gable=True)
caserio(b,-11.4,-44.6,.6,2.6,2.1,2,wall='Revoco siena',gable=True)
caserio(b,-17.,-45.6,.3,2.9,2.1,2,porche=1)
caserio(b,-9.6,-51.4,.4,2.7,2.1,2,wall='Cal')
caserio(b,-15.9,-53.2,.3,2.8,2.2,2,wall='Revoco ocre',gable=True)
b.draw('Casas de la Magdalena',0,0,0)

ERA = (5.6,-23.9),.12                                   # the gardens of Aranzadi: u to the right, v towards the city
era = ejes(*ERA)
b = city_parts()
caserio(b,*era(2.7,-8.6),ERA[1]+.2,2.9,2.1,2,wall='Cal',gable=True,porche=1,puerta='Lona roja')
caserio(b,*era(14.5,-5.),ERA[1]-.1,2.7,2.,2,wall='Revoco crema',porche=-1)
caserio(b,*era(8.6,-19.4),ERA[1]+.1,2.8,2.1,2,wall='Cal',puerta='Verja')
caserio(b,*era(20.8,-16.8),ERA[1]-.2,2.6,2.,2,wall='Revoco ocre',gable=True)
b.draw('Casas de Aranzadi',0,0,0)
# Parcels: middle, size and what grows there. H stands for a greenhouse, T for bean poles, F for fruit trees.
PARCELAS = [(2.6,-2.6,4.4,3.8,'LCB'),(8.4,-2.4,5.4,3.6,'TLB'),(8.4,-7.4,5.4,4.6,'HHC'),(14.5,-11.8,4.9,4.,'CLT'),(21.,-3.2,6.2,4.6,'BCL'),(20.9,-10.2,6.,4.8,'HLC'),
            (8.4,-13.4,5.4,4.,'BTC'),(2.6,-14.9,4.4,4.2,'CLB'),(2.6,-20.4,4.4,4.6,'TCL'),(2.6,-26.3,4.4,4.6,'HBL'),(8.4,-25.4,5.4,4.6,'CTB'),
            (14.5,-24.,4.9,3.2,'LC'),(21.2,-22.6,6.,4.6,'BLT'),(14.5,-29.4,4.9,4.6,'CLB'),(8.4,-31.6,5.4,4.4,'BCL'),(2.6,-32.6,4.4,4.6,'LTC')]
SURCOS = []                                             # rows of vegetables: x, d, bearing, length and kind


def invernadero(p, u, v, w, l):
    """A tunnel of white plastic."""
    q, n = Plot(p,u,v,0.), 9
    arco = [(w/2*cos(pi*i/n),.62*sin(pi*i/n)**.8) for i in range(n+1)]
    for (a,c),(e,g) in zip(arco,arco[1:]):
        q.face([(a,-l/2,c),(a,l/2,c),(e,l/2,g),(e,-l/2,g)],'Plástico')
    for s in (-1,1):
        k = [(a,s*l/2,c) for a,c in arco]
        q.face(k if s < 0 else k[::-1],'Plástico')
        quad(Plot(q,0,0,0,0 if s < 0 else pi),0,-l/2-.012,0.,.34,.46,'smoke')
    for i in range(5):
        y = l*(i/4-.5)
        for (a,c),(e,g) in zip(arco[::3],arco[3::3]):
            q.tube((a*1.01,y,c*1.01),(e*1.01,y,g*1.01),.014,'zinc',n=4)


def sendero(a, c, w=.24):
    """A trodden path between the parcels."""
    way = Linea([era(*a),era(*c)],0)
    banda('Service lane',way,0.,way.length,[(-w-.05,sobre(-.05)),(-w,sobre(.03)),(w,sobre(.03)),(w+.05,sobre(-.05))],'Grava',.7)


for a,c in (((5.25,-.5),(5.25,-34.)),((11.6,-1.),(11.6,-34.)),((17.4,-1.),(17.4,-34.)),((.2,-5.3),(5.,-5.3)),((5.5,-10.4),(11.3,-10.4)),((5.5,-16.4),(17.1,-16.6)),((.2,-11.9),(5.,-11.9)),((11.9,-7.6),(17.1,-7.6)),
            ((17.7,-6.4),(26.,-6.4)),((5.5,-22.4),(17.1,-22.)),((.2,-23.4),(5.,-23.4)),((17.7,-14.),(26.,-14.)),((.2,-29.3),(11.3,-28.6)),((11.9,-26.2),(26.,-26.))):
    sendero(a,c)
b = city_parts()
tierra = city_parts()
for i,(u,v,w,l,crops) in enumerate(PARCELAS):
    x, d = era(u,v)
    z = alto(x,d,w,l,ERA[1])-.07
    q = Plot(tierra,x,d,z,ERA[1])
    q.block(0,0,-.1,w,l,.36,'Tierra' if i%3 else 'Tierra clara')
    plots.reserve(x,d,w+.2,l+.2,ERA[1],fixed=True)
    band_ = l/len(crops)
    for j,c in enumerate(crops):
        y = -l/2+(j+.5)*band_
        if c == 'H':
            invernadero(Plot(b,*Plot(b,x,d,0.,ERA[1]).point(0,y)[:2],z+.08,ERA[1]+pi/2),0,0,1.05,w-.5)
            continue
        n = 3 if c != 'T' else 2
        for k in range(n):
            a = ejes((x,d),ERA[1])(0,y+(k+.5)*band_/n-band_/2)
            SURCOS.append((*a,ERA[1],w-.4,c,z+.08))
            if c != 'T':
                q.block(0,y+(k+.5)*band_/n-band_/2,.09,w-.24,.55*band_/n,.05,'Tierra clara' if i%3 else 'Tierra')
for x,d,w,l,t,crops in ((-9.,-33.2,2.6,2.,.5,'LC'),(-16.4,-34.6,3.4,1.9,.1,'BL'),(-20.6,-34.8,3.,2.,-.05,'CL'),(-10.3,-41.,2.8,2.,.5,'TC'),(-17.4,-41.6,3.4,2.2,.2,'LB'),(-9.6,-47.8,2.6,2.2,.45,'CB')):
    z = alto(x,d,w,l,t)-.07
    q = Plot(tierra,x,d,z,t)
    q.block(0,0,-.1,w,l,.36,'Tierra')
    plots.reserve(x,d,w+.2,l+.2,t,fixed=True)
    for j,c in enumerate(crops):
        for k in range(2):
            y = l*((j+(k+.5)/2)/len(crops)-.5)
            SURCOS.append((*ejes((x,d),t)(0,y),t,w-.3,c,z+.08))
tierra.draw('Farm parcels',0,0,0)
for u,v,w,l,m in ((.9,-6.1,.9,.7,'Madera'),(12.8,-2.1,1.,.8,'Cal'),(6.7,-17.6,.9,.7,'Madera'),(12.8,-18.,1.,.8,'Madera'),(12.8,-20.9,1.1,.8,'Cal'),(18.8,-19.4,1.,.8,'Madera')):
    x, d = era(u,v)                                    # tool sheds and water tanks
    q = Plot(b,x,d,bajo(x,d,w,l,ERA[1]),ERA[1])
    q.block(0,0,.28,w,l,.7,m)
    tejado(q,w,l,.62,.14,TEJAS[1],m,.08,.05)
    quad(q,-.2*w,-l/2-.012,.02,.26,.46,'Verja')
    quad(q,.24*w,-l/2-.012,.3,.18,.16,'cool')
    q.block(w/2+.42,.05,.12,.6,.6,.34,'Granito gris')
    q.block(w/2+.42,.05,.28,.48,.48,.03,'cool')
    plots.reserve(x,d,w+1.4,l+.5,ERA[1],fixed=True)
tapia(b,[era(-.2,-4.8),era(-.2,-.1),era(4.6,-.1)],.3)
tapia(b,[era(5.9,-.1),era(10.9,.1),era(11.2,.1)],.3)
tapia(b,[era(12.1,0.),era(16.8,-.1)],.3)
tapia(b,[era(18.,-.1),era(26.,-.3)],.3)
tapia(b,[era(-.2,-6.),era(-.2,-11.4)],.28)
tapia(b,[era(-.2,-12.5),era(-.2,-22.8)],.28)
tapia(b,[(-8.6,-30.2),(-22.,-29.6),(-31.,-27.4)],.3)
b.draw('Huertas de Aranzadi',0,0,0)

# --- Trees and crops ----------------------------------------------------------------------------------------------------------

group('21  •  Árboles')
hojas = Batch([foliage('Hoja '+h,h) for h in
               ('32552b','487230','628b3b','81a045','9db556','587f3a','8dac50','b4c668','72883f','99ad6c',
                '2c4a33','3b5c3d','557a4a','c7b24a','f3eedf','efc552','d2543f','c98fb0','4f7d63','7ea67d')])
ramas, vivo = city_parts(), Random(1926)
TILO, ARCE, SAUCE, CASTAÑO, ENCINA, CHOPO = (0,1,2,3,4), (5,2,6,7), (5,8,9,7), (0,1,1,2), (10,11,12,8), (1,2,6,4)
BLANCO, AMARILLO, ROJO, ROSA = range(14,18)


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
    """A broad-leaved tree: a short stem and a full, domed crown."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(limbs):
        t, a = (j+.5)/limbs, 2.4*j+vivo.uniform(-.2,.2)
        w = wide*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            ramas.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*vivo.uniform(.17,.21)*(18/limbs)**.36
        ramo(xyz(*c),k*wide,k,tone,n,leaf)
    span.finish()


def sauce(x, d, h):
    """An old willow by the water, with hanging twigs."""
    z = suelo(x,d)
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x+.03*h,d,z+.4*h),.04*h,'Bark',.026*h,7)
    for j in range(22):
        t, a = (j+.5)/22, 2.4*j+vivo.uniform(-.2,.2)
        w = h*(.1+.27*sin(pi*(.2+.6*t)))
        c = x+w*cos(a), d+w*sin(a), z+h*(.5+.38*t)
        if j%2 == 0:
            ramas.tube((x+.03*h,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        ramo(xyz(*c),.15*h,.12*h,SAUCE,6)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for i in range(3):
            q = xyz(*c)+out*.05*h*(i+1)+side*vivo.uniform(-.07,.07)*h
            for k in range(4):
                e = q-up*.075*h+out*.006*h
                hojas.face([q,q.lerp(e,.5)-side*.017*h,e,q.lerp(e,.5)+side*.017*h],vivo.choice(SAUCE))
                q = e+up*.012*h
    span.finish()


def chopo(x, d, h, z=None):
    """A Lombardy poplar."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+.8*h),.018*h,'Bark',.005*h,6)
    for j in range(30):
        t, a = (j+.5)/30, 2.4*j
        w = h*.075*sin(pi*(.16+.8*t))**.7
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.1+.84*t)),.095*h,.075*h,CHOPO,12,.74)
    span.finish()


def ciprés(x, d, h, z):
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+.3*h),.02*h,'Bark',.01*h,5)
    for j in range(18):
        t, a = (j+.5)/18, 2.4*j
        w = h*.05*sin(pi*(.2+.75*t))
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.08+.86*t)),.075*h,.09*h,(10,10,11,12),9,.8)
    span.finish()


def mata(x, d, h, z=None, tone=TILO, dense=8, wide=1.):
    """A shrub."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,hojas)
    for j in range(6):
        a, w = 2.4*j, .32*h*wide*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58)),.34*h*wide,.3*h,tone,dense)
    span.finish()


def libre(x, d, r_=.7, agua=.1):
    """Whether a tree of this breadth finds room: no house, no way and no water."""
    return (plots.fits(x,d,r_,r_) and abs(x) < lens.reach(d)+1.4 and (d > frente(x)+.5 or (ribera(x,d) > .4*r_+agua and d < frente(x)-.6*r_))
            and all(abs(float(w.cerca(x,d)[1])) > b_+.35*r_-.2 for w,b_ in LIBRE))


def seto(points, h=.36, tone=TILO, step=.2):
    """A clipped hedge along points."""
    for (a,b_),(u,v) in zip(points,points[1:]):
        for t in pasos(0.,1.,step/max(.1,hypot(u-a,v-b_)))[:-1]:
            x, d = lerp(a,u,t), lerp(b_,v,t)
            if all(abs(float(w.cerca(x,d)[1])) > k-.1 for w,k in LIBRE):
                span = TreeSpan(x,d,suelo(x,d),hojas)
                ramo(xyz(x,d,suelo(x,d)+.5*h),.21,.55*h,tone,8,.8)
                span.finish()


def flores(x, d, l, w, turn, n, tone, z=.05, high=.1, wild=True):
    """Flowers: a drift in the meadow, denser in the middle, or a planted bed."""
    span, at = TreeSpan(x,d,suelo(x,d),hojas), ejes((x,d),turn)
    for _ in range(n):
        u, v = (vivo.gauss(0,.42)*l/2,vivo.gauss(0,.42)*w/2) if wild else (vivo.uniform(-.5,.5)*l,vivo.uniform(-.5,.5)*w)
        X, D = at(u,v)
        if wild and not libre(X,D,.05):
            continue
        a, k = vivo.uniform(0,6.), vivo.uniform(.03,.055)
        p, e, f = xyz(X,D,suelo(X,D)+z+vivo.uniform(.02,high)), xyz(k*cos(a),k*sin(a),.3*k), xyz(-k*sin(a),k*cos(a),0)
        hojas.face([p-e,p-f,p+e,p+f],vivo.choice(tone))
    span.finish()


def plantar():
    """Hand the finished trees over to Blender."""
    global ramas
    ramas.draw('Crown clusters • branches',0,0,0)
    ramas = city_parts()
    if hojas.vs:
        hojas.flush('Crown clusters')['breeze'] = .34


plantados = []


def grupo(places, high, kinds=(TILO,TILO,ARCE,ENCINA), wide=1.05, limbs=18, n=10, gap=1.1, agua=.1):
    """Trees at every place in the list that is still free."""
    for x,d in places:
        if libre(x,d,.8,agua) and all(hypot(x-a,d-c) > gap for a,c in plantados):
            arbol(x,d,vivo.uniform(*high),vivo.choice(kinds),wide,limbs,n)
            plantados.append((x,d))


def lluvia(x0, x1, d0, d1, step, where=lambda x, d: True):
    """Jittered places over a rectangle."""
    return [(x,d) for a in np.arange(x0,x1,step) for c in np.arange(d0,d1,step)
            for x,d in ((float(a)+vivo.uniform(-.42,.42)*step,float(c)+vivo.uniform(-.42,.42)*step),) if where(x,d)]


# On the plateau: two rows along the Ronda, the terrace of the Redín and the squares by the cathedral.
dentro = paralela(MURO[:5],-1.25)
paseo = Linea(dentro,0)
for i,s in enumerate(pasos(1.,paseo.length-1.2,2.)):
    for o in (0.,-1.7) if i%2 == 0 else (0.,):
        x, d, _ = paseo.at(s,o)
        if abs(x) < lens.reach(d)+1. and plots.fits(x,d,.7,.7):
            arbol(x,d,vivo.uniform(1.35,1.6),CASTAÑO,1.,16,10,z=0.)
            plantados.append((x,d))
plantar()
for x,d,h in ((-5.3,-8.8,1.75),(-4.3,-9.4,1.8),(-4.4,-7.8,1.5),(2.3,-11.6,1.5),(5.,-10.4,1.55),(6.,-9.4,1.5),(-.9,-6.8,1.4),(1.6,-6.6,1.5),(6.2,-3.9,1.5),(7.6,-4.6,1.5),(7.4,-3.3,1.4),(-7.6,-2.9,1.4),(-9.4,-2.5,1.5),(-11.2,-1.4,1.5),(-12.6,-.4,1.4),(6.2,-13.4,1.2),(9.6,-13.2,1.25)):
    arbol(x,d,h,vivo.choice((TILO,CASTAÑO,ARCE)),1.05,19,11,z=0. if d > frente(x) and not (5. < x < 10. and d < -13.) else TERRAZA)
    plantados.append((x,d))
for ps,tone in zip(JARDINES,(ENCINA,TILO,TILO,ENCINA,TILO)):      # low hedges and flowers around the lawns
    n = len(ps)
    mx, md = sum(x for x,_ in ps)/n, sum(d for _,d in ps)/n
    for i in range(n):
        if i%2 == 0:
            seto([(lerp(x,mx,.1),lerp(d,md,.1)) for x,d in (ps[i],ps[(i+1)%n])],.26,tone,.17)
    flores(mx,md,1.5,.7,vivo.uniform(-.4,.4),70,vivo.choice(((ROJO,BLANCO),(AMARILLO,ROJO),(ROSA,BLANCO))),.05,.1,False)
for i,s in enumerate(pasos(.8,5.6,1.6)):                 # behind the parapet by the palace
    arbol(23.6+1.9*i,-3.6+.36*i,1.5,TILO,1.,15,9,z=0.)
C = Plot(None,*CATEDRAL,0.,EJE,K)
for u,v in ((-16.,38.),(-2.,51.),(-2.,38.),(-16.,51.)):
    x, d, _ = C.point(u,v)
    ciprés(x,d,vivo.uniform(1.5,1.8),0.)
plantar()
# The slope below the walls stays open enough to show them.
grupo(lluvia(-24.,-9.,-13.,3.,2.3,lambda x, d: d < frente(x)-2. and ribera(x,d) > .6 and ARGA.cerca(x,d)[1] < 0),(1.1,1.7),(TILO,ENCINA,ARCE),1.15,16,10,1.6)
for x,d in lluvia(-26.,26.,-20.6,4.,1.9,lambda x, d: d < frente(x)-.7 and ARGA.cerca(x,d)[1] < 0):
    for _ in range(vivo.choice((0,0,1,2,3,3))):          # thickets
        u, v = x+vivo.uniform(-.6,.6), d+vivo.uniform(-.5,.5)
        if libre(u,v,.5) and not (1.8 < u < 11.8 and -17.6 < v < -9.) and all(hypot(u-a,v-c) > .8 for a,c in plantados):
            mata(u,v,vivo.uniform(.4,.85),None,vivo.choice((TILO,ARCE,TILO,ENCINA,SAUCE)),8,1.15)
for x,d,l,w,t,n,tone in ((-3.4,-14.8,4.6,1.,-.6,190,(BLANCO,AMARILLO)),(-11.4,-8.2,5.,1.2,-.6,190,(BLANCO,ROSA)),(-17.,-4.4,4.6,1.2,-.6,150,(AMARILLO,BLANCO)),(3.2,-18.9,4.,1.,.1,170,(ROJO,BLANCO)),
                         (14.2,-15.2,2.6,1.6,.6,130,(AMARILLO,BLANCO)),(19.4,-18.8,5.,1.2,.05,170,(ROJO,AMARILLO)),(20.6,-9.8,4.,1.,.2,120,(BLANCO,ROSA)),(8.4,-18.6,3.,.8,.15,110,(BLANCO,AMARILLO)),
                         (-5.6,-34.,3.4,.9,1.8,120,(BLANCO,AMARILLO)),(2.9,-28.,3.,.6,1.7,90,(BLANCO,ROJO)),(3.9,-36.,3.4,.6,1.7,90,(AMARILLO,BLANCO))):
    flores(x,d,l,w,t,n,tone)
grupo([(17.4,-13.6),(19.6,-12.),(22.4,-13.4),(20.6,-16.2),(24.,-10.4),(18.2,-17.4),(23.2,-17.6)],(1.3,1.9),(TILO,ARCE,ENCINA),1.1,18,11,1.2)
plantar()
# Poplars, willows and shrubs along the Arga.
for m,t,h in ((3.4,1.,2.6),(5.,1.1,2.9),(6.6,1.,2.7),(13.2,.9,2.9),(14.8,1.,3.1),(16.4,.9,2.8),(18.,1.,3.),(27.,1.,3.)):
    chopo(*orilla(m,t)[:2],h)
for m,t,h in ((-5.6,1.4,2.5),(-7.2,1.5,2.8),(-8.8,1.4,2.6),(-16.4,1.3,2.8),(-18.2,1.4,3.),(-20.,1.3,2.7),(17.,1.2,2.8),(18.6,1.3,3.),(20.2,1.2,2.7),(28.,1.2,3.1),(29.8,1.1,2.9)):
    chopo(*orilla(m,t,1)[:2],h)
plantar()
for m,t,l_ in ((9.4,.5,-1),(22.6,.6,-1),(11.4,.5,1),(14.2,.5,1),(24.4,.5,1)):
    sauce(*orilla(m,t,l_)[:2],vivo.uniform(1.7,2.1))
for l_ in (-1,1):                                        # reeds and shrubs on the banks
    for m in pasos(-24.,40.,.62):
        if abs(m) > 1.6 and vivo.random() < .8:
            x, d, _ = orilla(m+vivo.uniform(-.2,.2),vivo.uniform(-.12,.3),l_)
            if abs(x) < lens.reach(d)+1.:
                mata(x,d,vivo.uniform(.2,.42),max(AGUA+.04,suelo(x,d)),vivo.choice((SAUCE,ARCE,CHOPO,ENCINA)),6,1.25)
plantar()
# Orchards and hedges of the Magdalena.
grupo(lluvia(-25.,-7.,-56.,-27.,1.9,lambda x, d: ribera(x,d) > 2.4 and ARGA.cerca(x,d)[1] > 0),(1.1,1.75),(TILO,ARCE,ENCINA,TILO),1.12,16,10,1.5)
plantar()
grupo(lluvia(-30.,-8.,-26.,-12.,2.2,lambda x, d: ribera(x,d) > 1. and ARGA.cerca(x,d)[1] > 0),(1.2,1.9),(TILO,ARCE,ENCINA),1.1,17,10,1.6)
plantar()
# The gardens of Aranzadi: vegetables in rows, bean poles, hedges and fruit trees.
LECHUGA, COL, BERZA = (6,7,4), (18,19,9), (0,1,2)
palos = city_parts()
for x,d,turn,l,c,z in SURCOS:
    at, step = ejes((x,d),turn), .3 if c == 'T' else .25
    for u in pasos(-l/2,l/2,step):
        X, D = at(u+vivo.uniform(-.03,.03),vivo.uniform(-.03,.03))
        span = TreeSpan(X,D,z,hojas)
        if c == 'T':
            palos.vertical(X,D,z,z+.62,.012,'Madera',.008,4)
            ramo(xyz(X,D,z+.32),.16,.32,BERZA,8,.95)
        else:
            k = vivo.uniform(.14,.19)*(1.12 if c == 'B' else 1.)
            ramo(xyz(X,D,z+.07),k,.12,{'L':LECHUGA,'C':COL,'B':BERZA}[c],5,.98)
        span.finish()
palos.draw('Tutores',0,0,0)
plantar()
for u in (-.5,5.75,11.1,17.85,24.4):
    for v in pasos(-1.,-33.,.8):
        x, d = era(u+vivo.uniform(-.08,.08),v)
        if libre(x,d,.24) and vivo.random() < .45:
            mata(x,d,vivo.uniform(.3,.5),None,vivo.choice((TILO,ARCE,ENCINA)),7,1.2)
grupo([era(u,v) for u,v in ((.7,-7.9),(4.6,-7.),(4.4,-10.6),(.8,-10.8),(12.8,-4.),(16.6,-3.),(16.4,-6.6),(12.7,-8.6),(10.6,-18.),(10.8,-20.8),(6.4,-20.8),(13.,-15.),(15.4,-17.8),(16.4,-20.4),(15.,-19.),(18.7,-15.2),(23.4,-15.4),(23.6,-18.),(18.6,-17.6),
                                 (25.4,-3.),(25.2,-10.),(25.6,-21.),(19.4,-28.4),(22.6,-28.),(-1.3,-14.),(-1.3,-3.),(-1.4,-19.))],
      (1.2,1.65),(TILO,ARCE,ENCINA,TILO),1.1,17,10,1.)
plantar()

# --- People, boats and lamps ---------------------------------------------------------------------------------------------------

group('22  •  Gente')
r = Random(1631)
ROPA = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','f4f0e6','b5252b']


def peregrino(p, x, d, z, turn, m, h=.38):
    """A pilgrim with hat, pack and staff, walking along turn."""
    q = Plot(p,x,d,z,turn)
    k = r.uniform(.04,.08)
    for s in (-1,1):
        q.tube((s*k,s*.02,0.),(0.,s*.02,.46*h),.016,'594236',n=4)
    q.vertical(0,0,.4*h,.8*h,.045,m,.052,6)
    q.vertical(.005,0,.8*h,.94*h,.024,'ebad87',.03,6)
    lathe(q,.005,0,[(.93*h,.058),(.95*h,.06),(.96*h,.032),(1.02*h,.026)],'8a6a48',8)
    q.block(-.065,0,.62*h,.055,.085,.26*h,r.choice(('b5252b','39506a','5e7f63','d98a2f')))
    q.tube((.1,-.05,0.),(.085,-.045,.86*h),.007,'6b4a30',n=4)
    q.tube((0,-.045,.72*h),(.085,-.045,.55*h),.013,m,n=4)


b = city_parts()
for u,v in ((-4.4,.12),(-3.3,-.1),(-3.05,.14),(-1.4,.02),(.5,-.12),(.8,.13),(2.3,.05),(3.9,-.08)):
    x, d = puente(u,v)
    peregrino(b,x,d,rasante(u),CRUCE,r.choice(ROPA))
for line,ss in ((CAMINO,(1.2,2.2,4.4,6.6,6.95,8.8,10.6)),(RONDA,(1.4,3.4,3.8,6.2))):
    for s in ss:
        x, d, h = line.at(s,r.uniform(-.2,.2))
        peregrino(b,x,d,suelo(x,d)+.06,h,r.choice(ROPA))
for s in (.8,1.9,2.2,4.6):
    x, d, h = MAGDALENA.at(s,r.uniform(-.2,.2))
    peregrino(b,x,d,suelo(x,d)+.06,h+pi,r.choice(ROPA))
b.draw('Peregrinos',0,0,0)

grupos = []
for s in pasos(1.2,paseo.length-1.,1.5):                       # on the Ronda, the terrace and the squares
    if r.random() < .8:
        x, d, _ = paseo.at(s+r.uniform(-.4,.4),r.uniform(-1.4,.3))
        grupos.append((x,d,0.,r.choice((1,2,2,3))))
for x,d,n in ((-5.2,-9.9,2),(-3.4,-11.4,3),(-.2,-12.9,2),(.9,-13.4,3),(2.4,-12.6,2),(4.1,-11.6,2),(5.9,-10.7,3),(7.4,-9.6,2),(2.3,-10.2,2),(4.2,-8.9,3),(2.4,-7.2,2),(-.4,-7.6,3),(-3.,-6.4,2),(1.6,-5.4,3),
              (3.6,-3.6,2),(4.4,-2.6,3),(5.8,-2.4,2),(6.2,-5.,2),(7.8,-2.6,3),(8.2,-4.8,2),(8.4,1.6,2),(8.1,3.4,3),(7.9,5.6,2),(10.8,-5.9,2),(12.,-5.4,3),(13.6,-5.6,2),(15.6,-6.7,2),(17.4,-6.4,3),(20.4,-5.8,2),(-6.4,-3.8,2),(-9.6,-2.,3),(-10.6,-1.2,2)):
    grupos.append((x,d,0.,n))
for x,d,n in ((5.4,-14.6,2),(8.4,-13.6,3),(7.,-12.6,2)):          # on the lower bastion
    grupos.append((x,d,TERRAZA+.02,n))
for s in pasos(1.5,34.,2.3):
    if r.random() < .75:
        x, d, _ = VERGEL.at(s,r.uniform(-.2,.2))
        grupos.append((x,d,suelo(x,d)+.06,r.choice((1,2,2))))
for line,a,e,step in ((FLUVIAL,1.4,28.,1.9),(ALDEA,1.6,28.,2.6)):
    for s in pasos(a,e,step):
        if r.random() < .75:
            x, d, _ = line.at(s,r.uniform(-.2,.2))
            grupos.append((x,d,suelo(x,d)+.06,r.choice((1,2,2,3))))
for i,(x,d,turn,l,c,z) in enumerate(SURCOS):                     # gardeners between the rows
    if i%7 == 3:
        grupos.append((*ejes((x,d),turn)(r.uniform(-.4,.4)*l,.0),z,1))
for x,d,n in ((-13.6,-29.9,2),(-9.4,-29.6,3),(-18.8,-29.,2),(-11.6,-35.4,2),(-7.6,-33.4,2),(-13.4,-40.6,2)):
    grupos.append((x,d,suelo(x,d)+.03,n))
strollers('Pamploneses',11,grupos,ROPA,.36)


def sombrilla(p, x, d, z, m, k=.34, h=.6):
    """A parasol over a table with its chairs."""
    p.vertical(x,d,z,z+h,.013,'Madera blanca',n=5)
    lathe(p,x,d,[(z+h-.1,k),(z+h-.085,k),(z+h+.05,.03)],m,8,r.uniform(0,1))
    lathe(p,x,d,[(z+.19,.13),(z+.21,.13)],'Madera',8)
    a0 = r.uniform(0,3)
    for i in range(4):
        a = a0+i*pi/2
        p.block(x+.24*cos(a),d+.24*sin(a),z+.07,.1,.1,.14,'Madera')


def banco(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.11,.46,.14,.025,'Madera')
    q.block(0,.07,.2,.46,.02,.1,'Madera')
    for u in (-.17,.17):
        q.block(u,0,.05,.03,.13,.1,'Hierro')


b = city_parts()
q = Plot(b,*MESON[0],0.,MESON[1])
for u,v,m in ((-1.2,-1.45,'Lona'),(-.3,-1.6,'Lona'),(.6,-1.75,'Lona'),(-.8,-2.2,'Lona roja'),(.2,-2.4,'Lona'),(1.9,-1.3,'Lona roja'),(2.6,-1.9,'Lona')):
    x, d, _ = q.point(u,v)
    if d > frente(x)+.75:
        sombrilla(b,x,d,.02,m)
for i,s in enumerate(pasos(2.2,paseo.length-2.2,4.)):
    x, d, h = paseo.at(s,-.35)
    banco(b,x,d,.02,h)
for x,d,h in ((3.4,-12.,.58),(5.2,-10.9,.58),(-4.9,-11.3,-.6),(1.9,-6.6,.2),(4.4,-5.,.3)):
    banco(b,x,d,.02,h)
b.draw('Terraza y bancos',0,0,0)
for x,d,h,m in ((-14.6,.4,2.55,'3f5f7f'),(-16.4,1.2,2.55,'b8483a'),(-19.6,3.3,2.55,'8f9aa0'),(9.,-5.9,.25,'e8e2d4'),(14.6,-4.7,.25,'7d9a86'),(8.6,-2.5,1.4,'b8483a')):
    saloon('Coche',x,d,.0,.8,h,m)
for line,s,o,m in ((RONDA,9.,.28,'e8e2d4'),(RONDA,13.4,-.28,'b8483a'),(RONDA,21.6,.28,'3f5f7f'),(MAGDALENA,7.6,.2,'8f9aa0'),(MAGDALENA,14.,-.2,'c9a24a')):
    x, d, h = line.at(s,o)
    saloon('Coche',x,d,suelo(x,d)+.06,.82,h+(0. if o > 0 else pi),m)


def piragua(p, x, d, turn, m, n=1, l=1.5):
    """A canoe with its paddlers."""
    q = Plot(p,x,d,AGUA,turn)
    rings(q,[[(-l/2,0,.1),(-.3*l,-.11*w_,z),(.3*l,-.11*w_,z),(l/2,0,.1),(.3*l,.11*w_,z),(-.3*l,.11*w_,z)] for z,w_ in ((-.03,.5),(.05,1.),(.1,1.))],m)
    for i in range(n):
        u = (i-(n-1)/2)*.5
        q.vertical(u,0,.06,.27,.055,('f1e6d2','b5252b','39506a')[i%3],.045,6)
        q.vertical(u,0,.27,.38,.036,'ebad87',.032,6)
        q.tube((u+.12,-.32,.1),(u+.12,.32,.3),.009,'Madera',n=4)
        for s in (-1,1):
            q.block(u+.12,s*.32,.2+s*.1,.02,.12,.05,'f4ecd8')


def cisne(p, x, d, turn, k=1.):
    q = Plot(p,x,d,AGUA,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),c*sin(j*pi/4),z) for j in range(8)] for u,a,c,z in
             ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],'Madera blanca')
    for a,c in (((.14,.08),(.2,.2)),((.2,.2),(.17,.31)),((.17,.31),(.2,.37)),((.2,.37),(.28,.35))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.026,'Madera blanca',.024,n=6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'d9762e',.006,n=5)


b = city_parts()
for x,d,h,m,n in PIRAGUAS:
    piragua(b,x,d,h,m,n,1.3+.35*n)
for m,o,h in ((6.6,1.4,2.),(7.4,1.9,2.6),(24.,-1.6,1.2),(24.9,-1.1,2.4)):
    x, d, _ = ARGA.at(S0+m,o)
    cisne(b,x,d,h,r.uniform(1.,1.2))
b.draw('Piraguas y cisnes',0,0,0)
tricolour('Bandera de Navarra',*Plot(None,*PALACIO[0],0.,PALACIO[1]).point(2.3,.35)[:2],4.25,.95,('b5252b','d9a63a','b5252b'),.12)
b = city_parts()
b.vertical(*Plot(None,*PALACIO[0],0.,PALACIO[1]).point(2.28,.35)[:2],3.15,4.4,.02,'Madera blanca',.012,6)
b.draw('Mástil',0,0,0)

group('23  •  Farolas')
luces = []


def farola(p, x, d, z, h=1.15, watt=0., k=.07):
    """A street lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.09*h,.04,'Hierro',.026,8)
    p.vertical(x,d,z+.09*h,z+.88*h,.018,'Hierro',.012,6)
    lathe(p,x,d,[(z+.86*h,.35*k),(z+.89*h,.85*k),(z+.89*h+1.15*k,k),(z+.89*h+1.9*k,.75*k)],'opal',8)
    lathe(p,x,d,[(z+.89*h+1.9*k,1.1*k),(z+.89*h+2.5*k,.3*k)],'Hierro',8)
    if watt:
        luces.append(((x,d-.02,z+.84*h),watt))


b = city_parts()
for i,s in enumerate(pasos(1.6,paseo.length-.8,2.55)):
    x, d, _ = paseo.at(s,-.85)
    farola(b,x,d,.0,1.2,26. if i%2 else 0.)
for x,d,w in ((-5.4,-10.7,24.),(-3.6,-12.,0.),(-.9,-13.2,24.),(2.3,-13.4,24.),(4.9,-11.7,0.),(7.2,-9.9,24.),(-1.2,-6.8,24.),(2.,-4.6,26.),(5.6,-3.4,24.),(8.2,-1.6,24.),(8.1,2.6,26.),(7.6,6.6,24.),
              (10.4,-5.8,24.),(14.4,-5.,0.),(16.,-2.2,26.),(18.6,-6.3,0.),(21.8,-3.4,24.),(-7.4,-4.6,24.),(-10.2,.2,24.),(-16.2,3.4,24.),(-21.4,6.6,0.)):
    farola(b,x,d,.0,1.15,w)
for u in (-4.6,-1.3,1.3,4.6):
    for s in (-1,1):
        x, d = puente(u,s*(MEDIA-.06))
        farola(b,x,d,rasante(u)+.26,.72,18. if s > 0 and abs(u) < 2. else 0.,.06)
for line,ss,o in ((CAMINO,pasos(1.4,CAMINO.length-1.6,3.),.56),(RONDA,pasos(2.6,22.,3.8),.8),(VERGEL,pasos(2.,30.,4.6),.55),(MAGDALENA,pasos(1.6,18.,4.),.62),(FLUVIAL,pasos(3.,24.,4.2),.5),(ALDEA,pasos(3.,27.,4.8),.55)):
    for i,s in enumerate(ss):
        x, d, _ = line.at(s,o*(-1)**i)
        farola(b,x,d,suelo(x,d)+.02,1.1,24. if line is CAMINO or i%2 == 0 else 0.)
for x,d in ((-17.8,-33.2),(-16.4,-49.),era(5.7,-9.9),era(11.1,-22.),era(17.9,-15.8),era(17.,-7.2)):
    farola(b,x,d,suelo(x,d)+.02,1.1,24.)
b.draw('Farolas',0,0,0)
for p_,watt in luces:
    lamp('Ronda • Farola',xyz(*p_),watt,.1,'ffc47c')


def foco(name, von, to, watt, size=.3, tint='ffcf9c'):
    lamp(name,xyz(*von),watt,size,tint,xyz(*to))


C = Plot(None,*CATEDRAL,0.,EJE,K)
for (u,v,z),(e,f_,g),watt in (((8.,-34.,1.),(-4.,-20.,16.),60.),((26.,-34.,1.),(24.,-8.,18.),60.),((-40.,-24.,1.),(-26.,-8.,14.),58.),((-52.,2.,1.),(-26.,2.,14.),52.),((50.,-30.,1.),(43.,-16.,28.),110.),
                               ((30.,-6.,30.),(42.,-14.8,46.),46.),((28.,8.,34.),(42.,14.8,46.),46.),((-54.,42.,2.),(-34.,40.,12.),22.),((-9.,44.,1.),(6.,50.,8.),20.)):
    foco('Catedral • Foco',C.point(u,v,z),C.point(e,f_,g),watt)
for x,d in FOCOS:                                                # the ramparts from their foot
    foco('Muralla • Foco',(x,d,(TERRAZA if 2. < x < 9. else suelo(x,d))+.3),(x+.2,float(frente(x)),-.3),28.,.25)
foco('Portal • Foco',(12.9,-10.4,-1.7),(12.,-7.8,-.3),34.)
foco('Palacio • Foco',(17.2,-6.9,.1),(18.4,-5.4,1.6),30.)

# --- Landmarks of the town ------------------------------------------------------------------------------------------------------

group('30  •  Torres y plazas')
SOL, SOMBRA, LADRILLO, TEJADO = 'd8c6a2','bfae8d','b37a5a','ab5a3c'


def hito(parts, name, u, top, turn, plot, haze, flood=0., gain=1.):
    """A monument drawn in metres, standing where (u, top) lies in the frame. plot is its footprint and the middle of it."""
    x, d = town.spot(u,top)
    k = gain*K*town.size(d)
    w, l, a, o = (k*q for q in plot)
    c, s = cos(turn), sin(turn)
    town.reserve(x+c*a-s*o,d+s*a+c*o,w+.5,l+.5,turn)
    bd.put(parts,name,x,d,town.ground(x,d)-.05,turn,haze=haze,sky=.1,flood=flood,scale=k)
    return x, d, k


def almenas(b, u, v, z, w, m, n=5, h=1.7):
    """Battlements around a square tower."""
    for s in range(4):
        f = Plot(b,u,v,z,s*pi/2)
        for i in range(n):
            f.block(((i+.5)/n-.5)*w*1.02,-w/2,h/2,.56*w/n,.7,h,m)


def san_cernin():
    """San Saturnino: a fortress of a nave between two slender towers of 55 metres."""
    b = city_parts()
    b.block(2.,0,8.,48.,18.,18.,SOMBRA)
    frieze(b,2.,0,[(17.,50.,20.),(17.8,50.,20.),(23.,36.,.4)],TEJADO)
    for i in range(6):
        b.block(-18.+8.*i,-10.,7.5,1.8,3.,16.,SOL)
        b.face([(-14.+8.*i+a,-9.1,5.+c) for a,c in ojival(2.6,9.)],'smoke')
    for v,top in ((-11.,55.),(11.,51.)):
        q = Plot(b,-12.,v)
        q.block(0,0,18.,8.6,8.6,38.,SOL)
        for z in (12.,24.,35.4):
            q.block(0,0,z,9.2,9.2,.9,'e3d5b6')
        almenas(q,0,0,36.,9.2,'e3d5b6')
        lathe(q,0,0,[(35.,3.9),(44.6,3.9)],LADRILLO,8,pi/8)
        lathe(q,0,0,[(44.2,4.7),(45.2,4.7)],'e3d5b6',8,pi/8)
        for s in range(8):
            f = Plot(q,0,0,0,s*pi/4)
            f.face([(a,-3.68,38.4+c) for a,c in redondo(1.7,4.6,6)],'honey' if s%2 else 'smoke')
        for s in range(4):
            f = Plot(q,0,0,0,s*pi/2)
            for z in (15.,27.):
                f.face([(a,-4.42,z+c) for a,c in ojival(1.7,5.)],'smoke')
        lathe(q,0,0,[(45.2,4.4),(46.4,3.4),(top-1.,.2)],'6d7780',8,pi/8)
        lathe(q,0,0,[(top-1.4,.3),(top-.7,.8),(top,.3)],'Dorado',6)
        q.block(0,0,top+1.2,.24,.24,2.8,'3c4147')
        if top > 54.:                                            # the clock and the weathercock, the gallico
            q.block(.5,0,top+2.4,2.4,.24,1.1,'Dorado')
            for s in (0,3):
                f = Plot(q,0,0,0,s*pi/2)
                f.face([(1.9*cos(tau*i/14),-4.5,31.6+1.9*sin(tau*i/14)) for i in range(14)],'f4ecd8')
    return b


def san_nicolas():
    """A fortified parish church with a square watch-tower and a gallery around its foot."""
    b = city_parts()
    b.block(4.,0,8.5,46.,24.,19.,SOMBRA)
    frieze(b,4.,0,[(18.,48.,26.),(18.8,48.,26.),(25.,30.,.4)],TEJADO)
    b.block(4.,-14.,2.5,46.,5.,7.,SOL)
    b.face([(-20.,-17.,6.),(28.,-17.,6.),(28.,-11.8,8.6),(-20.,-11.8,8.6)],TEJADO)
    for i in range(5):
        b.block(-13.+8.*i,-12.4,9.,1.8,1.4,18.,SOL)
        b.face([(-9.+8.*i+a,-12.1,9.6+c) for a,c in ojival(2.6,6.4)],'honey' if i%2 else 'smoke')
    q = Plot(b,-17.,-5.)
    q.block(0,0,17.,12.,12.,36.,SOL)
    for z in (13.,25.,34.):
        q.block(0,0,z,12.7,12.7,.9,'e3d5b6')
    almenas(q,0,0,35.,12.8,'e3d5b6',5,2.)
    q.block(0,0,37.6,8.,8.,5.,LADRILLO)
    frieze(q,0,0,[(40.,9.4,9.4),(40.5,9.4,9.4),(44.6,.4,.4)],TEJADO)
    lathe(q,0,0,[(44.2,.3),(45.,.8),(45.8,.3),(48.,.1)],'Dorado',6)
    for s in range(4):
        f = Plot(q,0,0,0,s*pi/2)
        for u in (-2.,2.):
            f.face([(u+a,-4.1,36.6+c) for a,c in redondo(1.7,2.8,6)],'smoke')
            f.face([(u+a,-6.1,27.+c) for a,c in ojival(1.8,5.4)],'smoke')
        f.face([(1.8*cos(tau*i/14),-6.2,20.+1.8*sin(tau*i/14)) for i in range(14)],'f4ecd8')
    return b


def plaza_de_toros():
    """The bullring of 1922: arcades outside, the steps and the sand within."""
    b, R, n = city_parts(), 50., 36
    lathe(b,0,0,[(-3.,R),(13.,R),(13.,R+1.1),(14.,R+1.1)],'ecdcbd',n,caps=False)
    lathe(b,0,0,[(14.,R+1.6),(17.6,R-8.)],'b9623f',n,caps=False)
    lathe(b,0,0,[(17.6,R-8.),(16.8,R-8.6),(12.6,R-8.6),(12.6,R-9.)],'dccbaa',n,caps=False)
    for i in range(6):                                           # the tiers
        r0 = R-9.-2.8*i
        lathe(b,0,0,[(12.6-1.6*i,r0),(12.6-1.6*i,r0-1.5),(11.-1.6*i,r0-2.8)],('d9c9a8','c7a27f')[i%2],n,caps=False)
    lathe(b,0,0,[(3.,24.2),(3.,24.),(1.,24.)],'a8382f',n,caps=False)
    lathe(b,0,0,[(.8,24.6),(1.,24.6)],'dcb67c',n)
    for i in range(n):
        f = Plot(b,0,0,0,tau*(i+.5)/n)
        for z,h in ((.6,5.4),(7.6,4.)):
            f.face([(a,-R*cos(pi/n)-.12,z+c) for a,c in redondo(3.6,h,6)],'honey' if (i+int(z))%5 == 0 else 'smoke')
        f.block(-R*sin(pi/n),-R*cos(pi/n)-.5,6.5,1.1,1.4,15.,'f6ead0')
    q = Plot(b,0,0,0,.5)                                         # the main gate
    q.block(0,-R-.5,8.,16.,5.,21.,'ecdcbd')
    q.block(0,-R-.5,18.8,17.,6.,.9,'f6ead0')
    q.face([(a,-R-3.12,c) for a,c in redondo(5.4,8.6)],'smoke')
    for u in (-5.6,5.6):
        q.face([(u+a,-R-3.12,1.+c) for a,c in redondo(2.6,5.)],'honey')
    return b


def ciudadela():
    """The pentagon of Philip II with its five arrow-headed bastions, lawns and stores."""
    b, pts = city_parts(), []
    for k in range(5):
        a = tau*k/5+.32
        for r_,o in ((104.,-.29),(128.,-.23),(172.,0.),(128.,.23),(104.,.29)):
            pts.append((r_*cos(a+o),r_*sin(a+o)))
    grande = [(1.3*u,1.3*v) for u,v in pts]
    b.face([(250.*cos(tau*i/24),250.*sin(tau*i/24),0.) for i in range(24)],'8d9f58')
    b.face([(1.12*u,1.12*v,.4) for u,v in pts],'7f9450')                # the ditch
    rings(b,[[(u,v,z) for u,v in pts] for z in (-6.,11.)],'c9b897',False)
    rings(b,[[(u*q_,v*q_,z) for u,v in pts] for z,q_ in ((11.,1.),(13.,1.),(13.,.96),(11.2,.96))],'e6d9ba',False)
    b.face([(u*.961,v*.961,11.2) for u,v in pts],'93a75c')
    p = Random(1571)
    for i in range(74):                                           # the trees of the Vuelta del Castillo
        a, r_ = tau*i/74*2.+p.uniform(-.05,.05), (196. if i%2 else 226.)+p.uniform(-9.,9.)
        h = p.uniform(11.,17.)
        lathe(b,r_*cos(a),r_*sin(a),[(1.,.15*h),(.3*h,.46*h),(.62*h,.44*h),(.88*h,.24*h),(h,.05*h)],('6f8a45','5f7a3f','7f9a4e','56703c')[i%4],7,i)
    for u,v,w,l,h,t in ((-34.,20.,46.,13.,9.,.3),(30.,-34.,40.,12.,8.,.3),(24.,36.,30.,14.,10.,1.87),(-46.,-34.,24.,12.,8.,1.87),(0.,0.,16.,16.,7.,.3)):
        q = Plot(b,u,v,11.,t)
        q.block(0,0,h/2,w,l,h,'e2cfa8')
        frieze(q,0,0,[(h,w+2.,l+2.),(h+.6,w+2.,l+2.),(h+4.6,max(.4,w-l),.4)],TEJADO)
        for side in range(4):
            f, span, y = Plot(q,0,0,0,side*pi/2), l if side%2 else w, -(w if side%2 else l)/2-.1
            for i in range(round(span/6.)):
                quad(f,(i+.5)*span/round(span/6.)-span/2,y,2.6,2.2,3.6,'honey' if i%3 == 0 else 'smoke')
    b.vs = [(u,v,z+.11*v) for u,v,z in b.vs]                       # tilted towards the viewer, or it would be a line
    return b


# The Plaza del Castillo, on ground raised a little so that its floor shows over the roofs in front.
town.hill(-4.2,25.,7.2,1.5,5.4)
town.hill(21.,50.,13.,1.9,12.)
PLAZA = town.spot(-3.6,.459)


def plaza_del_castillo():
    """Arcades and balconies on three sides, clipped trees and the bandstand in the middle."""
    x, d = PLAZA
    s_, p = town.size(d), Random(203)
    b = city_parts()
    q = Plot(b,x,d,0.,-.06,s_)
    A, B = 4.6,2.9
    n, m = 12, 6
    for i in range(n):                                           # its floor, laid over the rise
        for j in range(m):
            k = [q.point(lerp(-A,A,(i+e)/n),lerp(-B,B,(j+g)/m))[:2] for e,g in ((0,0),(1,0),(1,1),(0,1))]
            b.face([(X,Y,town.ground(X,Y)+.05) for X,Y in k],'d9c8a6' if 0 < j < m-1 and 1 < i < n-2 else 'c9b793')
    tones = ('f0dcb4','efe6d4','eccb96','f3ead8','e7c58a','dba77a','efe2c8')
    def lado(u0, v0, turn, L):
        u, last = 0., None
        while u < L-.3:
            w = min(p.uniform(.85,1.35),L-u)
            w = L-u if L-u-w < .5 else w
            X, Y, _ = q.point(u0+(u+w/2)*cos(turn),v0+(u+w/2)*sin(turn))
            fl = p.choice((4,5,5))
            h = .42*fl+.08
            last = p.choice([t for t in tones if t != last])
            t = Plot(b,X,Y,town.ground(X,Y)-.05,turn-.06,s_)
            t.block(0,.75,h/2-.3,w-.015,1.5,h+.6,last)
            tejado(Plot(t,0,.75),w-.03,1.5,h,.3,p.choice(('b9623f','a45338','c97a50')),last,.1,.006)
            quad(t,0,-.006,0.,w,.46,'dccdac')
            bays = max(2,round(w/.34))
            for i in range(bays):
                c = (i+.5)*w/bays-w/2
                t.face([(c+a,-.012,e) for a,e in redondo(.24,.4,5)],'reveal' if i%3 else 'honey')
                for f_ in range(1,fl):
                    quad(t,c,-.012,.42*f_+.1,.14,.25,p.choice(('smoke','cool','smoke','honey')))
                    t.block(c,-.05,.42*f_+.09,.24,.1,.05,'4a4a4a')
            u += w
    lado(-A,B,0.,2*A)
    lado(A,B,-pi/2,2*B)
    lado(-A,-B,pi/2,2*B)
    z = town.ground(x,d)+.05
    t = Plot(b,x,d,z,0.,s_*1.15)
    lathe(t,0,0,[(0.,.62),(.2,.62),(.2,.5)],'e6d9bd',8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        t.vertical(.44*cos(a),.44*sin(a),.2,.78,.035,'efe4cb',n=5)
    lathe(t,0,0,[(.78,.54),(.86,.54),(.95,.4),(1.1,.16),(1.16,.05),(1.3,.02)],'7b8790',8,pi/8)
    for i in range(9):                                            # planes around the garden
        for v in (-1,1):
            X, Y, _ = q.point(lerp(-3.6,3.6,i/8),1.75*v)
            if abs(lerp(-3.6,3.6,i/8)) > .5 or v > 0:
                g = town.ground(X,Y)
                b.vertical(X,Y,g,g+.5*s_,.035*s_,'6d5a48',n=4)
                lathe(b,X,Y,[(g+.36*s_,.1*s_),(g+.5*s_,.3*s_),(g+.74*s_,.33*s_),(g+.92*s_,.2*s_),(g+.98*s_,.05*s_)],('6f8a45','5f7a3f','7f9a4e')[i%3],7,i)
    town.reserve(x,d,2*(A+1.3)*s_,2*(B+1.2)*s_,-.06)
    bd.put(b,'Plaza del Castillo',0.,0.,0.,haze=.05,sky=.08)


plaza_del_castillo()
hito(plaza_de_toros(),'Plaza de toros',-9.7,.4595,-.1,(104.,104.,0.,0.),.06,.22,.62)
hito(san_nicolas(),'San Nicolás',.2,.4555,.35,(50.,34.,3.,-2.),.07,.3,.86)
hito(san_cernin(),'San Cernin',11.9,.4615,.75,(54.,34.,2.,0.),.06,.34,.92)
hito(ciudadela(),'Ciudadela',15.4,.4455,.1,(470.,430.,0.,0.),.08,.12,.29)
hito(bd.stadium(150.,120.,20.,tone='b3423a',roof='c9524a'),'El Sadar',-15.6,.437,.3,(160.,130.,0.,0.),.3,.2,.5)

group('31  •  Ciudad')


def barrio(x, d):
    u = x*lens.scale(d)
    if d < 34.:
        return 'old'
    if d < 66.:
        return 'park' if hypot(u+13.,(d-44.)/6.) < 1. else 'quarter'
    return ('estate','quarter','estate','park')[(round(x*.11)+2*round(d*.13))%4]


town.fill(kinds=barrio,walls=('f0dcb4','d98f62','c8694a','efe6d4','e7b878','b9574a','f3ead8'),roofs=('b9623f','a45338','c97a50','94503a'),
          roof=('hip','gable','flat'),old=('gable','gable','hip'),rise=.24,leafy=1.1,lit=.3,lamps=5,where=lambda x, d: d > max(3.,frente(x)+7.),apron=.12,fit=True)
town.stats()

group('32  •  Horizonte')
bd.plain('Cuenca de Pamplona',941,near=92.,far=150.,level=town.base(92.)-.05,top=.4075,haze=(.16,.4),paint=60.,cell=(15.,9.),woods=.12,villages=.08,leafy=.7,
         crops=('cdb271','b9a05f','8f9a58','a9a465','d8c485','7d8a4c'))
bd.mountains('Higa de Monreal',[(-34,.6),(-26,.95),(-19,.8),(-13.4,.8),(-10.2,1.35),(-7.9,2.45),(-7.3,2.55),(-5.4,1.5),(-3.2,.9),(0.,.4),(6.,.2)],d=176.,foot=.405,haze=.4,rugged=.5,snow=None,seed=7)
perdon = bd.hills('Sierra del Perdón',[(-6.5,.1),(-4.2,.5),(-2.4,1.),(0.,1.45),(4.,1.6),(9.,1.7),(14.,1.8),(19.,1.6),(24.,1.2),(34.,1.)],d=150.,foot=.4065,haze=.26,seed=5)


def aerogenerador(h, a):
    """Sturdier than the real thing, or the ridge loses them."""
    b = city_parts()
    b.vertical(0,0,0,.64*h,.024*h,'a3a9b3',.016*h,n=6)
    b.block(0,0,.65*h,.05*h,.09*h,.05*h,'a3a9b3')
    for k in range(3):
        c, s = cos(a+k*tau/3), sin(a+k*tau/3)
        b.face([(h*(r_*c-w*s),-.05*h,h*(.65+r_*s+w*c)) for r_,w in ((.0,-.018),(.1,-.032),(.35,-.007),(.35,.007),(.1,.018),(.0,.018))],'b0b6bf')
    return b


for i,u in enumerate(pasos(-2.,20.2,1.17)):
    bd.put(aerogenerador(1.5,.4+1.3*i),f'Perdón • Aerogenerador {i+1}',*perdon.crest(u),haze=.04,paint=True)
