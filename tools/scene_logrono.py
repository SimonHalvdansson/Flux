"""Logroño. The Stone Bridge over the Ebro and the towers of the old town, seen from the vineyards on the left bank.

The camera looks along a bearing of 195 degrees, south-south-west: x points to 285, d to 195. From left to right as on the map stand the
railway station (174 degrees), the needle spire of Santa María de Palacio (195), the twin towers of La Redonda (198), Santiago (217) and the
iron bridge (225). The evening sun belongs in the west, on the right.

Moved for the picture: the Stone Bridge really leads almost straight away from the viewer (15 to 195 degrees). It is turned across the river, which
comes round a bend from the right, so that its seven arches show. La Redonda is turned by a right angle, its choir to the river, so that both
towers stand side by side; its front faces away from us. The directions between the towers are spread by a few degrees.
Taken from the research notes: the seven arches and round piers, the eight sides of the spire, the eleven spans of the iron bridge, the bearings.
Drawn from memory and not checked: the churches in detail, the brick tower of San Bartolomé, the storks, the parapet and the number of its lamps, the
lattice and colour of the iron bridge, the grass dome of the station, the outlines of the ranges.
Invented: the weir, the gravel island, the jetty, the picnic place, the vineyard with its hut and winery, and everybody in it.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

caida, MIRA = radians(11.), 3.6
aim_camera(xyz(0.,-focus*cos(caida),MIRA+focus*sin(caida)),11.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,MIRA))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, color, foliage, key, moments

azar, lente = Random(1884), bd.Lens()               # the year in which the bridge was finished
AGUA, HORIZONTE = -1., .43                         # the level of the river, and the row of the frame where the town ends

# --- Materials --------------------------------------------------------------------------------------------------------


def mancha(g, escala, de, hasta, fuerza=1.):
    """Clouds of noise between nothing and fuerza."""
    return g.node('MapRange',g.noise(1.,4.,escala),de,hasta,0.,fuerza).outputs[0]


def revoco(nombre, tono, sombra, viejo='b08f6a'):
    """Plaster: clouded, with streaks of rain."""
    g = bd._Graph(surface(nombre,tono,.88,texture=(sombra,(1.7,1.7,2.3),.01)))
    base = g.bs.inputs['Base Color']
    ton = g.blend(mancha(g,(1.3,1.3,1.6),.55,.8,.34),base.links[0].from_socket,color(viejo))
    g.set(base,g.blend(mancha(g,(3.8,3.8,.45),.6,.8,.22),ton,color('8a7563')))


def sillares(nombre, tono, sombra, claro, oscuro, b=.3, h=.13, junta='d9c7a4', escorre=.26):
    """Ashlar in many shades of one sandstone, darker where the rain runs down."""
    g = bd._Graph(surface(nombre,tono,.88,texture=(sombra,(1.4,1.6,.9),.018)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    lugar = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    piedra = g.node('TexBrick',lugar,color(claro),color(oscuro),color('fff6e6'),1.,.008,.5,-.05,b,h)
    base = g.bs.inputs['Base Color']
    ton = g.blend(.55,base.links[0].from_socket,piedra.outputs[0],'MULTIPLY')
    ton = g.blend(g.math('MULTIPLY',piedra.outputs[1],.2),ton,color(junta))
    g.set(base,g.blend(mancha(g,(3.4,3.4,.4),.57,.8,escorre),ton,color('6d5b47')))


for n,a,b in (('crema','f2dfba','d9bf92'), ('ocre','e4b36c','c18d4b'), ('albero','edca8e','cfa562'), ('blanco','f6eedf','dccfb8'), ('rosa','e9c0a2','cc9a79'), ('teja','d59369','b3704a'), ('gris','dcd3c4','bcb09d'), ('salmón','e2a683','c28260')):
    revoco('Revoco '+n,a,b)
sillares('Piedra del puente','e3cca4','bb9d72','fff8ea','d2bd9b',.36,.15)
sillares('Arenisca','e8d2aa','c3a679','fff7e6','d8c29c',.24,.1)
sillares('Arenisca dorada','dfbf8c','b7935f','fff4de','d3b689',.24,.1)
sillares('Mampuesto','cdb38b','9c8260','fff2dc','bfa582',.2,.09,'b9a27d')
city_bond(surface('Ladrillo','c07650',.84,texture=('9a5638',(2.,2.2,2.6),.012)))
city_bond(surface('Ladrillo claro','cf9468',.84,texture=('ad7148',(2.,2.2,2.6),.012)))
for n,a,b in (('Moldura','f0dfbd','d3bd93'), ('Dovela','ecd8b1','cbb287'), ('Dovela oscura','dfc79b','bda275'), ('Recercado','f3e8d2','d8c8aa'), ('Zócalo','bfae93','99876c'), ('Acera','d6c8b0','b7a78c'), ('Asfalto','8d8a88','75716f'), ('Tierra','b98960','946643'), ('Tierra roja','b47c55','926141'),
              ('Camino','d8b684','b5905c'), ('Arcilla','c9774e','9d5535'), ('Madera','a5764a','7a5230'), ('Madera vieja','8d7355','69533c'), ('Roble','b98046','8a5a2f'), ('Cumbrera','cf8a62','a5633f'), ('Barro','8c7a5c','6d5d45')):
    surface(n,a,.86,texture=(b,(2.2,2.4,2.8),.012))
for n,a,b in (('Hierba','8fa654','6b8240'), ('Prado','a3ad5c','7f8b43'), ('Hierba seca','c2b36c','9c9150')):
    surface(n,a,.94,texture=(b,(1.5,1.5,1.5),.05))
city_paving(surface('Losas','cdbca0',.84,texture=('ab9a7f',(1.9,1.9,2.3),.01)),.46,.3,.35)
surface('Guijarros','cfc2a8',.9,texture=('93866f',(5.,5.,5.),.05))
surface('Roca','b9ab93',.9,texture=('80735f',(3.,3.,3.6),.05))
surface('Mimbre','c79a5c',.8,texture=('8a6234',(9.,9.,14.),.03))
TEJAS = ('Teja','Teja clara','Teja vieja','Teja tostada','Teja rosada')
for n,a,b in zip(TEJAS,('b87352','cb9768','a0745a','b0664a','c18f70'),('85492f','98683f','76503c','7f4530','916048')):
    city_pantiles(n,a,b,rib=.12,course=.08)
for n,a,rudo,metal in (
        ('Hierro','343a3d',.45,.35), ('Celosía','7f8d8a',.42,.4), ('Acero','a9b1b4',.4,.35), ('Oro','efc05c',.3,.7), ('Sombra','2f2a28',.95,0.), ('Hueco','5b4a3c',.95,0.), ('Lacado blanco','faf6ec',.4,.02), ('Persiana','5f7f63',.6,0.), ('Persiana marrón','85583c',.6,0.),
        ('Puerta','6e4a30',.6,0.), ('Lona roja','c94b3a',.7,0.), ('Lona blanca','fbf5e8',.7,0.), ('Lona verde','5a8c69',.7,0.), ('Lona azul','4c7ba4',.7,0.), ('Lona amarilla','eec155',.7,0.), ('Piel','d6a07b',.7,0.), ('Goma','26282b',.8,0.), ('Pluma','fbfaf5',.6,0.),
        ('Uva','4b2a52',.35,.02), ('Uva clara','6d3a66',.35,.02), ('Kayak rojo','d2402f',.35,.03), ('Kayak amarillo','f1b92f',.35,.03), ('Kayak azul','2f73b5',.35,.03), ('Kayak verde','4a9a55',.35,.03), ('Barniz','9b6a3c',.4,.03)):
    surface(n,a,rudo,metal)


def iluminar(nombre, abajo, arriba, fuerza, tono='ffd7a6'):
    """Floodlight at night, brightest at the foot of a wall. Whatever lies flat stays dark."""
    g = bd._Graph(material(nombre))
    ton = g.bs.inputs['Base Color']
    ton = ton.links[0].from_socket if ton.links else tuple(ton.default_value)
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    llano = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    luz_ = g.math('MULTIPLY',g.node('MapRange',z,abajo,arriba,1.25,.45).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',llano,1.5),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color(tono),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',luz_,g.daily(dict(day=0.,evening=.012,dusk=.2*fuerza,night=.27*fuerza,dawn=.03))))


for n,a,b,k in (('Piedra del puente',-1.,1.2,1.), ('Dovela',-1.,1.2,1.1), ('Dovela oscura',-1.,1.2,1.), ('Arenisca',1.5,8.,1.35), ('Arenisca dorada',1.,7.,1.3), ('Moldura',0.,8.,1.05)):
    iluminar(n,a,b,k)
iluminar('Celosía',-1.,1.6,2.6,'d9ecff')


def luz(nombre, tono, cristal=None, **horas):
    """A surface that shines by itself, with a strength for each time of day. cristal is its colour without the light."""
    m = surface(nombre,tono,.6 if cristal is None else .22,0,None,1.)
    if cristal:
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(cristal)
    for f,fase in moments:
        key(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',horas[fase],f)


luz('Ventana','ffb562','5d6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
luz('Escaparate','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
luz('Farol','ffdc9c','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
luz('Bombilla','ffd48a','f4e6c8',day=.05,evening=.9,dusk=2.2,night=3.,dawn=.5)
CRISTALES = ('cool','smoke','Ventana','cool','smoke','Ventana','smoke','cool','smoke','Ventana')
ROPA = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
PELO = ('49342a','322a23','c9a279','dcc08a')
luces, gente = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Marco(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, en, x=0., d=0., z=0., giro=0., k=1.):
        super().__init__()
        self.en, self.sitio, self.k = en, (x,d,z), k
        self.giro = giro+(en.giro if isinstance(en,Marco) else 0.)
        self.c, self.s = cos(giro)*k, sin(giro)*k

    def punto(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.sitio
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.en.punto(*p) if isinstance(self.en,Marco) else p

    def add(self, vs, fs, m):
        x, d, z = self.sitio
        self.en.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Molde(city_parts):
    """Pieces drawn upright and handed on through a function of their coordinates."""
    def __init__(self, en, f):
        super().__init__()
        self.en, self.f = en, f

    def add(self, vs, fs, m):
        self.en.add([self.f(*v) for v in vs],fs,m)


tumbado = lambda q: Molde(q,lambda u,v,w: (u,w,-v))      # what stood upright now lies along +v


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linea:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, puntos, paso=.4):
        via = np.array(bd._walk(puntos,paso))
        self.p, self.t = via[:,:2], via[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.largo = float(self.s[-1])

    def en(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def cerca(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, lejos, curso = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            resto = r-t[:,:,None]*b
            f = np.hypot(resto[:,:,0],resto[:,:,1])
            k, i = f.argmin(1), np.arange(len(r))
            lejos.append(f[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            curso.append(self.s[k]+t[i,k]*l[k])
        lejos, curso = np.concatenate(lejos), np.concatenate(curso)
        return (float(lejos[0]),float(curso[0])) if np.ndim(x) == 0 else (lejos.reshape(np.shape(x)),curso.reshape(np.shape(x)))

    def via(self, s0=0., s1=None, paso=.6):
        s1 = self.largo if s1 is None else s1
        return [self.en(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/paso)))]


def cinta(p, via, o0, o1, m, z, canto=0.):
    """A strip between two offsets to the left of a way, at height z or z(x, d). canto is the depth of its edges."""
    alto = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,D,A) in zip(via,via[1:]):
        den, fue = ([(q,r,float(alto(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,D+cos(A)*o))] for o in (o0,o1))
        p.face([den[0],den[1],fue[1],fue[0]],m)
        for (e,f),k in (((den[0],den[1]),1),((fue[0],fue[1]),-1)) if canto else ():
            p.face([(*e[:2],e[2]-canto),(*f[:2],f[2]-canto),f,e][::k],m)


def malla(nombre, xs, ds, alto, vale, m, liso=True, orla=()):
    """A height field over a grid, only the cells that vale allows. Corners beyond a line of orla, (line, offset, side), move onto it."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    centro = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(vale(centro(X),centro(D)))
    n = X.shape[1]
    celdas = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    X, D = X.ravel().copy(), D.ravel().copy()
    for linea,o,k in orla:
        nr = np.unique(celdas)
        s, curso = linea.cerca(X[nr],D[nr])
        fuera = k*(s-o) < 1e-6
        for e,l in zip(nr[fuera],curso[fuera]):
            X[e], D[e], _ = linea.en(float(l),o)
        lejos = np.zeros(len(X),bool)
        lejos[nr[fuera]] = True
        celdas = celdas[~lejos[celdas].all(1)]
    usados, vuelta = np.unique(celdas,return_inverse=True)
    x, d = X[usados], D[usados]
    z = np.broadcast_to(alto(x,d),x.shape)
    return mesh(nombre,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],vuelta.reshape(-1,4).tolist(),m,liso)


def viga(p, puntos, b, h, m, cabos=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, fila = len(puntos), []
    for i,(x,d,z) in enumerate(puntos):
        (a,c,_), (e,f,_) = puntos[max(0,i-1)], puntos[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        fila.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(fila,fila[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if cabos:
        p.face([fila[0][j] for j in (0,3,2,1)],m)
        p.face(fila[-1],m)


def panel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def lados(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Marco(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


recta = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def cuatro_aguas(q, w, l, h, alto, teja, vuelo=.09, u=0., v=0.):
    """A hipped roof over a body of w x l."""
    a, b = w/2, l/2
    e, f = (max(.03,a-.85*b),.03) if w > l else (.03,max(.03,b-.85*a))
    rings(q,[recta(a+vuelo,b+vuelo,h-.05,u,v),recta(a+vuelo,b+vuelo,h,u,v),recta(e,f,h+alto,u,v)],teja)


def dos_aguas(q, w, l, h, alto, teja, hastial=None, vuelo=.09, giro=0., u=0., v=0., canto='Madera vieja'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Marco(q,u,v,h,giro)
    a, b, k = w/2, l/2, 2*alto/w
    for t in (-1,1):
        r.face([(t*(a+vuelo),-t*(b+.03),-k*vuelo),(t*(a+vuelo),t*(b+.03),-k*vuelo),(0,t*(b+.03),alto),(0,-t*(b+.03),alto)],teja)
        r.face([(t*(a+vuelo),-t*(b+.03),-k*vuelo-.05),(0,-t*(b+.03),alto-.05),(0,t*(b+.03),alto-.05),(t*(a+vuelo),t*(b+.03),-k*vuelo-.05)],canto)
        r.face([(t*(a+vuelo),-t*(b+.03),-k*vuelo-.05),(t*(a+vuelo),t*(b+.03),-k*vuelo-.05),(t*(a+vuelo),t*(b+.03),-k*vuelo),(t*(a+vuelo),-t*(b+.03),-k*vuelo)],canto)
        if hastial:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,alto)],hastial)
        for e in (-1,1):
            y = e*(b+.03)
            f = [(t*(a+vuelo),y,-k*vuelo-.05),(0,y,alto-.05),(0,y,alto),(t*(a+vuelo),y,-k*vuelo)]
            r.face(f[::-1] if t*e < 0 else f,canto)


def tubos(q, puntos, r, m, n=6):
    for a,b in zip(puntos,puntos[1:]):
        q.tube(a,b,r,m,n=n)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Ebro')
# The shores, the town's up the river and ours down the river. The land lies on the left of both.
SUR = Linea([(-52.,-36.),(-41.,-31.5),(-31.,-26.),(-23.5,-19.5),(-17.,-12.5),(-12.6,-6.5),(-10.2,-1.5),(-8.9,2.4),(-6.4,5.3),(-2.2,7.6),(2.6,9.4),(6.4,12.2),(9.,16.8),(10.7,23.),(13.4,30.3),(18.6,37.8),(27.,45.),(40.,52.),(56.,58.)])
NORTE = Linea([(60.,47.),(48.,40.),(38.,33.),(31.,26.),(25.,18.5),(19.5,12.5),(14.5,8.2),(11.2,4.6),(9.6,.5),(8.7,-4.),(7.6,-11.),(5.6,-18.5),(2.,-25.5),(-3.,-31.5),(-9.,-36.5),(-16.,-41.),(-24.,-45.),(-36.,-50.),(-54.,-56.)])
CABEZA, HIERRO_S = SUR.cerca(-10.2,-1.02)[1], SUR.cerca(10.4,21.6)[1]     # where the two bridges meet the shore of the town
CAMINO = Linea([(15.5,-1.1),(15.4,-3.4)]+[NORTE.en(float(s),6.2)[:2] for s in np.linspace(NORTE.cerca(8.4,-6.)[1],NORTE.largo-14.,24)])
SENDERO = Linea([(-2.8,-92.),(-2.,-71.),(-.7,-60.),(1.4,-50.5),(4.1,-41.5),(6.4,-34.5),(8.4,-27.4)])
CARRETERA = Linea([(10.2,.7),(12.4,.72),(15.2,-.4),(20.,-3.),(27.,-6.5),(40.,-13.)])
PISTA = Linea([(11.6,-20.6),(12.9,-27.),(13.5,-32.),(13.7,-35.6)])     # the drive of the winery
AZUD = Linea([(-19.,-11.2),(-12.5,-16.6),(-5.5,-20.6),(.5,-22.2),(5.4,-22.4)])
ciudad = bd.City('Logroño',1092,near=9.,start=-14.,far=88.,top=HORIZONTE,level=.35,turn=.36,shrink=.42,cell=(8.6,7.2),storey=.46,pitch=.36,street=.46,haze=(.05,.44),paint=62.)
ciudad.hill(-1.,24.,15.,.6,12.)                      # the old town lies a little higher than the river
ciudad.hill(-13.,-.6,4.2,.4,3.6)                      # and the square at the bridge as high as its roadway
ciudad.hill(8.2,21.8,3.6,.5,3.4)
_d = np.linspace(-120.,120.,700)
_valle = lente.recede(9.,0.,88.,HORIZONTE)
_r, _g = np.array([lente.reach(float(d)) for d in _d]), np.array([_valle(float(d)) for d in _d])
_c = np.array([ciudad.base(float(d)) for d in _d])
valle = lambda d: np.interp(d,_d,_g)                # the valley floor sinks away towards the horizon
vista = lambda x, d, mas=3.: np.abs(x) < np.interp(d,_d,_r)+mas


def calle(x, d):
    """Street level on the side of the town."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = np.interp(d,_d,_c)+sum(h*np.exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in ciudad.bumps)
    return float(z) if z.ndim == 0 else z


def ribera(x, d):
    """The ground on this bank."""
    s = NORTE.cerca(x,d)[0]
    z = .05+.32*suave((s-2.)/8.)+.06*bd._fractal(np.asarray(x)*.3,np.asarray(d)*.3,3)*suave((s-2.)/5.)+valle(d)
    return float(z) if np.ndim(z) == 0 else z


nivel = lambda x, d: AGUA-.2*(1-suave((AZUD.cerca(x,d)[0]+.6)/.65))+valle(d)     # the river, which drops at the weir


def labrado(x, d, mas=0.):
    """Where the vineyard lies: between the river path, the road and the lower edge of the picture."""
    return (NORTE.cerca(x,d)[0] > 8.1+mas)&(CARRETERA.cerca(x,d)[0] < -2.-mas)


def banda(nombre, linea, s0, s1, perfil, m, paso=.5, onda=0.):
    """A smooth sheet with a cross-section of (offset, height, material index) swept along a line. It follows the valley floor."""
    n, ss = len(perfil), np.linspace(s0,s1,round((s1-s0)/paso))
    vs = []
    for s in ss:
        for j,(o,z,_) in enumerate(perfil):
            x, d, _ = linea.en(float(s),o+(onda*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z+float(valle(d))))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(nombre,vs,fs,m,True,[perfil[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


hondo = lambda s, a, b: -.12*(1-suave((s-a)/(b-a)))      # the ground dips under the grass of the bank, which overlaps it
banda('Bank',NORTE,1.,NORTE.largo-1.,[(-2.6,-2.,0),(-.6,-1.45,0),(0.,-1.05,0),(.4,-.8,0),(.8,-.45,1),(1.2,-.12,1),(1.6,.03,1),(2.05,.055,1),(2.6,-.05,1)],['Guijarros','Prado'],.5,.09)
banda('Bank',SUR,1.,SUR.largo-1.,[(-2.4,-2.,0),(-.5,-1.45,0),(0.,-1.04,0),(.35,-.7,0),(.75,-.25,1),(1.2,.18,1),(1.6,.33,1),(2.1,.35,1)],['Guijarros','Hierba'],.5,.07)
XS, DS = np.arange(-50.,50.1,.8), np.arange(-104.,64.,.8)
CASCO = lambda x, d: (d < 31.)&(x > -19.)            # the old town, drawn house by house
malla('Road bed',XS,DS,calle,lambda x,d: (SUR.cerca(x,d)[0] > 2.7)&CASCO(x,d)&vista(x,d,5.),'Losas',orla=[(SUR,3.03,1)])
malla('Road bed',XS,DS,lambda x,d: calle(x,d)-.07,lambda x,d: (SUR.cerca(x,d)[0] > 3.5)&~CASCO(x,d)&(d < 38.)&(x > -34.)&vista(x,d,5.),'Losas')   # under the seam to the newer quarters
malla('Castle slopes and paving',XS,DS,lambda x,d: calle(x,d)-.03+hondo(SUR.cerca(x,d)[0],1.7,2.1),lambda x,d: (SUR.cerca(x,d)[0] > 1.2)&(SUR.cerca(x,d)[0] < 6.5)&~CASCO(x,d)&vista(x,d,5.),'Hierba',orla=[(SUR,1.6,1)])
malla('Field',np.arange(-50.,50.1,.6),np.arange(-88.,48.,.6),lambda x,d: ribera(x,d)-.025*(1-suave((NORTE.cerca(x,d)[0]-2.05)/.25)),lambda x,d: (NORTE.cerca(x,d)[0] > 1.6)&vista(x,d,6.)&~(labrado(x,d,.9)&(np.abs(SENDERO.cerca(x,d)[0]) > 1.8)),'Prado',orla=[(NORTE,2.05,1)])
for k in (1,-1):                                    # the red earth on either side of the pilgrims' way
    malla('Worked earth',np.arange(-50.,50.1,.5),np.arange(-88.,6.,.5),lambda x,d: ribera(x,d)+.03,lambda x,d: labrado(x,d,-.4)&(k*SENDERO.cerca(x,d)[0] > .5)&vista(x,d,6.),'Tierra roja',orla=[(NORTE,8.1,1),(CARRETERA,-2.,-1),(SENDERO,.92*k,k)])


# --- The Stone Bridge -------------------------------------------------------------------------------------------------
group('10  •  Puente de Piedra')
OESTE, ESTE = (-8.95,-.9), (8.95,.6)                # the outer springings: the end in the town and the one on our bank
LARGO, RUMBO = hypot(ESTE[0]-OESTE[0],ESTE[1]-OESTE[1]), atan2(ESTE[1]-OESTE[1],ESTE[0]-OESTE[0])
OJOS, VANO, MEDIO = 7, 2.14, .74                    # seven arches, their clear span, and half the width
ARRANQUE, FLECHA, RASANTE = .52,1.03,1.88             # springing, rise and roadway above the water
modulo = LARGO/OJOS


def farola(p, x, d, z, h=.9, watt=0., k=1.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.05,z+.12,.042*k,'Hierro',.026*k,n=6)
    p.vertical(x,d,z+.12,z+h,.018*k,'Hierro',n=5)
    lathe(p,x,d,[(z+h,.036*k),(z+h+.13*k,.068*k)],'Farol',6,pi/6)
    lathe(p,x,d,[(z+h+.13*k,.085*k),(z+h+.2*k,.012*k)],'Hierro',6,pi/6)
    if watt:
        luces.append(((x,d,z+h-.08),watt))


def puente_de_piedra(p):
    q = Marco(p,(OESTE[0]+ESTE[0])/2,(OESTE[1]+ESTE[1])/2,AGUA,RUMBO)
    n, fin, techo = 15, LARGO/2+1.25, RASANTE-.1
    ojos = [(i-(OJOS-1)/2)*modulo for i in range(OJOS)]
    curva = lambda c, k=0.: [(c-(VANO/2+k)*cos(pi*i/n),ARRANQUE+(FLECHA+k)*sin(pi*i/n)) for i in range(n+1)]
    for s in (-1,1):                                # the two faces, seen from outside
        y = s*MEDIO
        def cara(pts, m='Piedra del puente', y=y):
            q.face([(u,y,z) for u,z in (pts if s < 0 else pts[::-1])],m)
        borde = -fin
        for c in ojos+[None]:
            hasta = fin if c is None else c-VANO/2
            cara([(borde,-.8),(hasta,-.8),(hasta,techo),(borde,techo)])
            if c is None:
                break
            for (a,z),(b,x) in zip(curva(c),curva(c)[1:]):
                cara([(a,z),(b,x),(b,techo),(a,techo)])
            den, fue = curva(c), curva(c,.15)
            for i in range(n):                      # voussoirs
                cara([den[i],den[i+1],fue[i+1],fue[i]],'Dovela' if i%2 else 'Dovela oscura',y+s*.014)
            borde = c+VANO/2
    for c in ojos:                                  # the vaults
        pts = [(c-VANO/2,-.8)]+curva(c)+[(c+VANO/2,-.8)]
        for (a,z),(b,x) in zip(pts,pts[1:]):
            q.face([(a,MEDIO,z),(b,MEDIO,x),(b,-MEDIO,x),(a,-MEDIO,z)],'Piedra del puente')
    for i in range(OJOS+1):                         # round piers with their caps, and a flat pilaster up to the cornice
        u = (i-OJOS/2)*modulo
        for s in (-1,1):
            y = s*(MEDIO-.03)
            if 0 < i < OJOS:
                lathe(q,u,y,[(-.8,.32),(.06,.32),(.12,.27),(1.02,.27),(1.04,.32),(1.11,.32)],'Piedra del puente',18)
                lathe(q,u,y,[(1.11,.3),(1.24,.24),(1.36,.14),(1.44,.03)],'Moldura',18)
            q.block(u,s*(MEDIO+.025),(1.2+techo)/2,.3,.09,techo-1.2,'Piedra del puente')
    for a,b,m in ((-MEDIO,-.42,'Acera'),(-.42,.42,'Asfalto'),(.42,MEDIO,'Acera')):
        z = RASANTE-(.035 if m == 'Asfalto' else 0.)
        q.face([(-fin,a,z),(fin,a,z),(fin,b,z),(-fin,b,z)],m)
    for s in (-1,1):
        for o,z,b,h,m in ((MEDIO+.05,RASANTE-.13,.17,.07,'Moldura'),(MEDIO+.07,RASANTE-.06,.21,.06,'Moldura'),(MEDIO+.01,RASANTE,.1,.21,'Piedra del puente'),(MEDIO+.01,RASANTE+.21,.15,.055,'Moldura')):
            viga(q,[(-fin,s*o,z),(fin,s*o,z)],b,h,m)
        for i in range(round(2*fin/.21) if s < 0 else 0):         # dentils under the cornice
            q.block(-fin+.1+.21*i,s*(MEDIO+.05),RASANTE-.165,.08,.13,.07,'Moldura')
        for i in range(OJOS+1):
            u = (i-OJOS/2)*modulo
            q.block(u,s*(MEDIO+.02),RASANTE+.12,.27,.19,.36,'Moldura')
            q.block(u,s*(MEDIO+.02),RASANTE+.32,.32,.24,.05,'Moldura')
            x, d, z = q.punto(u,s*(MEDIO+.02),RASANTE+.345)
            farola(p,x,d,z,.6,(20. if i%2 else 0.) if s < 0 else (20. if i%2 == 0 else 0.),1.15)
    return q


p = city_parts()
puente = puente_de_piedra(p)
p.draw('Puente de Piedra',0,0,0)
for i in range(8):                                  # floodlights at the piers
    luces.append((puente.punto((i-3.5)*modulo,-1.5,.12),9.,'ffcf92'))
luces.append(((-8.9,12.6,3.2),26.,'ffc98a'))         # and one at the brick tower of San Bartolomé

# --- Santa María de Palacio -------------------------------------------------------------------------------------------
group('11  •  Santa María de Palacio')
solares = Plots()


def ventana_ojival(f, u, y, z, w, h, m='Moldura', hondo_='Sombra'):
    """A pointed window: a frame of stone round a dark pane."""
    def arco(k, b):
        n, r = 5, (w+2*b)/2
        alto = z+h-.62*w
        pts = [(u-r,z-b),(u+r,z-b)]
        pts += [(u+r*(1-i/n)**.8,alto+(.62*w+1.7*b)*sin(pi/2*i/n)) for i in range(n+1)]
        pts += [(u-r*(i/n)**.8,alto+(.62*w+1.7*b)*sin(pi/2*(1-i/n))) for i in range(1,n+1)]
        return [(a,k,c) for a,c in pts]
    f.face(arco(y-.012,.05),m)
    f.face(arco(y-.022,0.),hondo_)


def pinaculo(q, u, v, z, w, h, m='Moldura'):
    rings(q,[recta(w/2,w/2,z,u,v),recta(w/2,w/2,z+.35*h,u,v)],m)
    rings(q,[recta(w*.68,w*.68,z+.35*h,u,v),recta(w*.68,w*.68,z+.4*h,u,v),recta(w*.36,w*.36,z+.44*h,u,v),recta(.008,.008,z+h,u,v)],m)


def palacio(q):
    """The church runs from the choir on the left to the west end. Over its crossing rises the spire on an octagonal plan."""
    A = 'Arenisca'
    rings(q,[recta(2.3,.72,-.2,.2),recta(2.3,.72,1.95,.2)],A,caps=False)
    dos_aguas(q,1.44,4.6,1.95,.42,'Teja vieja',A,.1,pi/2,.2)
    for s in (-1,1):                                # aisles under lean-to roofs, with their buttresses
        rings(q,[recta(1.9,.34,-.2,.6,s*1.05),recta(1.9,.34,1.2,.6,s*1.05)],A,caps=False)
        e = [(-1.36,s*1.5,1.16),(2.56,s*1.5,1.16),(2.56,s*.72,1.6),(-1.36,s*.72,1.6)]
        q.face(e if s < 0 else e[::-1],'Teja tostada')
        for i in range(5):
            u = -1.05+.84*i
            q.block(u,s*1.46,.55,.13,.2,1.5,A)
            if i < 4:
                ventana_ojival(Marco(q,0,0,0,0. if s < 0 else pi),(u+.42)*(1 if s < 0 else -1),-1.39,.5,.17,.5)
    rings(q,[recta(.72,1.62,-.2,-.75),recta(.72,1.62,1.95,-.75)],A,caps=False)
    dos_aguas(q,1.44,3.24,1.95,.42,'Teja vieja',A,.1,0.,-.75)
    ventana_ojival(q,-.75,-1.62,.75,.34,.95)
    lathe(q,-2.1,0.,[(-.2,.76),(1.8,.76),(1.8,.8),(1.86,.8)],A,8,pi/8)
    lathe(q,-2.1,0.,[(1.86,.86),(2.3,.1)],'Teja vieja',8,pi/8)
    c = Marco(q,-.75,0.,0.)                         # the lantern
    B = .9
    rings(c,[recta(B,B,1.7),recta(B,B,3.2)],A,caps=False)
    for z,b,h in ((2.45,.05,.06),(3.14,.08,.1)):
        rings(c,[recta(B+b,B+b,z),recta(B+b,B+b,z+h)],'Moldura')
    for f,w,y,k in lados(c,2*B,2*B):
        for u in (-.4,.4):
            ventana_ojival(f,u,-y,2.58,.22,.46)
        for i in range(9):                          # a parapet of stone
            f.block((i-4)*.21,-y,3.31,.07,.07,.16,'Moldura')
        f.block(0.,-y,3.4,2*B,.09,.04,'Moldura')
        for t in (-1,1):
            f.block(t*(B-.02),-y-.06,1.9,.2,.16,2.5,A)
    for s in (-1,1):
        for t in (-1,1):
            pinaculo(c,s*(B+.02),t*(B+.02),3.15,.24,1.3)
    R, base, cima = .84, 3.24, 7.5                 # the needle
    lathe(c,0,0,[(base,R),(3.95,R),(3.95,R+.05),(4.02,R+.05),(4.02,R-.02)],A,8,pi/8,caps=False)
    radio = lambda z: max(.016,(R-.02)*(cima-z)/(cima-4.02))
    lathe(c,0,0,[(z,radio(z)) for z in (4.02,5.,5.9,6.8,cima)],A,8,pi/8)
    for z in (5.3,6.25):
        lathe(c,0,0,[(z,radio(z)),(z,radio(z)+.03),(z+.05,radio(z)+.03),(z+.05,radio(z+.05))],'Moldura',8,pi/8,caps=False)
    ap = cos(pi/8)
    for i in range(8):
        f = Marco(c,0,0,0,i*pi/4)
        ventana_ojival(f,0.,-R*ap,3.34,.27,.54)
        # a gable over every window, standing free in front of the spire
        y = -R*ap-.03
        m = 'Moldura'
        if True:
            polygon(f,[(-.31,3.9),(.31,3.9),(.22,3.98),(0.,4.46),(-.22,3.98)],y+.012,.05,A)
            for s in (-1,1):
                viga(f,[(s*.33,y,3.88),(0.,y,4.58)],.07,.07,m)
        f.vertical(0.,y,4.58,4.74,.03,'Moldura',.006,n=5)
        if i%2 == 0:                                # small dormers higher up
            z = 5.0
            r = radio(z)*ap
            polygon(f,[(-.1,z-.12),(.1,z-.12),(.1,z+.12),(0.,z+.34),(-.1,z+.12)],-r-.05,.16,'Moldura')
            panel(f,-.045,.045,z-.06,z+.14,-r-.058,'Sombra')
        e = Marco(c,0,0,0,i*pi/4+pi/8)              # crockets up every edge
        for j in range(13):
            z = 4.35+.22*j
            e.tube((0.,-radio(z)+.01,z),(0.,-radio(z)-.055,z+.05),.026,'Moldura',.012,4)
    c.vertical(0,0,cima-.05,cima+.06,.05,'Moldura',.05,n=8)
    c.vertical(0,0,cima+.06,cima+.42,.012,'Hierro',.008,n=5)
    c.block(0,0,cima+.29,.16,.02,.02,'Hierro')


def plantar_iglesia(nombre, hacer, x, d, giro, plano, k=1., hunde=0.):
    """Stand a church in the town and keep its plot free. plano lists (u, v, w, l) in its own axes."""
    p = city_parts()
    z = min(calle(*Marco(None,x,d,0.,giro,k).punto(u,v)[:2]) for u,v,w,l in plano)-hunde
    q = Marco(p,x,d,z,giro,k)
    hacer(q)
    p.draw(nombre,0,0,0)
    for u,v,w,l in plano:
        a, b, _ = q.punto(u,v)
        solares.reserve(a,b,w*k+.3,l*k+.3,giro,fixed=True)
        ciudad.reserve(a,b,w*k+.5,l*k+.5,giro)
    return q


aguja = plantar_iglesia('Santa María de Palacio',palacio,-2.7,14.1,.26,[(-.2,0.,5.6,3.2)])

# --- La Redonda -------------------------------------------------------------------------------------------------------
group('12  •  La Redonda')


def torre_gemela(q, u, v):
    """One of the twins: a plain shaft, a bell stage with pilasters, an octagon, a small dome and its lantern."""
    t, A, M = Marco(q,u,v), 'Arenisca dorada', 'Moldura'
    B = .64
    rings(t,[recta(B,B,-.4),recta(B,B,3.35)],A,caps=False)
    for z,b,h in ((1.5,.03,.06),(2.45,.04,.06),(3.3,.09,.07),(3.37,.13,.05)):
        rings(t,[recta(B+b,B+b,z),recta(B+b,B+b,z+h)],M)
    for f,w,y,k in lados(t,2*B,2*B):
        for s in (-1,1):
            f.block(s*(B-.08),-y-.012,1.6,.15,.04,3.4,M)
        arch(f,0.,-y-.012,2.7,.34,.46,.17,M)
        arch(f,0.,-y-.02,2.73,.23,.4,.115,'Sombra')
    C = .57                                         # the bell stage
    rings(t,[recta(C,C,3.42),recta(C,C,4.32)],A,caps=False)
    for z,b,h in ((3.42,.05,.08),(4.22,.05,.05),(4.27,.12,.06),(4.33,.16,.05)):
        rings(t,[recta(C+b,C+b,z),recta(C+b,C+b,z+h)],M)
    for f,w,y,k in lados(t,2*C,2*C):
        arch(f,0.,-y-.012,3.56,.48,.62,.24,M)
        arch(f,0.,-y-.022,3.58,.35,.55,.175,'Sombra')
        f.block(0.,-y-.03,3.9,.02,.02,.5,M)
        for s in (-1,1):
            for o in (.34,.49):
                f.block(s*o,-y-.02,3.86,.085,.07,.72,M)
        polygon(f,[(-.26,4.36),(.26,4.36),(.12,4.42),(0.,4.55),(-.12,4.42)],-y-.13,.1,M)
    for s in (-1,1):                                # flaming urns on the corners
        for r in (-1,1):
            x, y = s*(C+.02), r*(C+.02)
            t.block(x,y,4.45,.17,.17,.16,M)
            lathe(t,x,y,[(4.53,.04),(4.6,.085),(4.7,.09),(4.76,.045),(4.8,.06),(4.98,.012)],M,8)
    lathe(t,0,0,[(4.38,.52),(4.5,.52),(4.5,.47),(5.2,.47)],A,8,pi/8,caps=False)
    for z,b,h in ((5.12,.05,.05),(5.17,.1,.06)):
        lathe(t,0,0,[(z,.47+b),(z+h,.47+b)],M,8,pi/8)
    for i in range(8):
        f = Marco(t,0,0,0,i*pi/4)
        arch(f,0.,-.47*cos(pi/8)-.01,4.6,.23,.46,.115,M,6)
        arch(f,0.,-.47*cos(pi/8)-.018,4.62,.15,.41,.075,'Sombra',6)
        e = Marco(t,0,0,0,i*pi/4+pi/8)
        e.block(0.,-.48,4.84,.08,.09,.62,M)
        if i%2 == 0:
            lathe(e,0.,-.53,[(5.22,.045),(5.3,.05),(5.36,.02),(5.5,.004)],M,6)
    lathe(t,0,0,[(5.23,.48),(5.28,.49),(5.42,.46),(5.56,.35),(5.66,.2),(5.7,.17)],A,16)      # dome and lantern
    lathe(t,0,0,[(5.68,.19),(5.72,.19),(5.72,.135),(6.02,.135)],A,8,pi/8,caps=False)
    for i in range(8):
        f = Marco(t,0,0,0,i*pi/4)
        panel(f,-.032,.032,5.77,5.97,-.135*cos(pi/8)-.008,'Sombra')
    lathe(t,0,0,[(6.,.15),(6.03,.19),(6.07,.19),(6.1,.15),(6.2,.1),(6.28,.035),(6.5,.014)],M,8,pi/8)
    t.vertical(0,0,6.48,6.57,.035,'Oro',.035,n=7)
    t.vertical(0,0,6.56,6.84,.009,'Hierro',n=4)
    t.block(0,0,6.74,.12,.016,.016,'Hierro')


def redonda(q):
    """Turned by a right angle, or one tower would hide the other: the nave runs towards the viewer, the towers rise behind it."""
    A = 'Arenisca dorada'
    for s in (-1,1):
        torre_gemela(q,s*1.42,0.)
    rings(q,[recta(.85,.4,-.2,0.,.05),recta(.85,.4,2.95,0.,.05)],A,caps=False)
    polygon(q,[(-.85,2.95),(.85,2.95),(.62,3.1),(.42,3.18),(.3,3.42),(0.,3.56),(-.3,3.42),(-.42,3.18),(-.62,3.1)],-.3,.24,'Moldura')
    rings(q,[recta(1.2,1.5,-.4,0.,-1.8),recta(1.2,1.5,2.3,0.,-1.8)],A,caps=False)
    dos_aguas(q,2.4,3.,2.3,.6,'Teja',A,.1,0.,0.,-1.8)
    lathe(q,0.,-3.25,[(-.4,1.2),(2.16,1.2),(2.16,1.27),(2.24,1.27)],A,8,pi/8,caps=False)
    lathe(q,0.,-3.25,[(2.24,1.34),(2.84,.08)],'Teja',8,pi/8)
    for i in range(-2,3):                           # tall windows and buttresses round the choir
        f = Marco(q,0.,-3.25,0.,i*pi/4)
        ventana_ojival(f,0.,-1.2*cos(pi/8),.8,.26,1.1)
        e = Marco(q,0.,-3.25,0.,i*pi/4+pi/8)
        e.block(0.,-1.24,.9,.16,.26,2.3,A)
    for s in (-1,1):                                # chapels along the nave
        rings(q,[recta(.36,1.3,-.4,s*1.55,-1.95),recta(.36,1.3,1.5,s*1.55,-1.95)],A,caps=False)
        e = [(s*2.,-3.32,1.46),(s*2.,-.58,1.46),(s*1.2,-.58,1.9),(s*1.2,-3.32,1.9)]
        q.face(e if s > 0 else e[::-1],'Teja tostada')
        for i in range(3):
            v = -3.05+1.1*i
            q.block(s*1.62,v,1.1,.86,.14,1.9,A)
            pinaculo(q,s*1.98,v,2.05,.13,.5)


plantar_iglesia('La Redonda',redonda,2.5,19.9,.2,[(0.,-1.9,4.3,5.2)])

# --- Santiago and San Bartolomé ---------------------------------------------------------------------------------------
group('13  •  Santiago y San Bartolomé')


def nido(q, u, v, z, k=1.):
    """A stork's nest with its owner."""
    lathe(q,u,v,[(z,.1*k),(z+.05*k,.17*k),(z+.1*k,.18*k),(z+.09*k,.1*k)],'Madera vieja',9)
    q.tube((u+.02*k,v,z+.08*k),(u+.03*k,v,z+.24*k),.008*k,'c8553a',n=4)
    q.tube((u-.05*k,v,z+.23*k),(u+.09*k,v,z+.29*k),.035*k,'Pluma',.045*k,6)
    q.tube((u-.12*k,v,z+.21*k),(u-.04*k,v,z+.25*k),.012*k,'Sombra',.03*k,5)
    q.tube((u+.08*k,v,z+.29*k),(u+.11*k,v,z+.4*k),.016*k,'Pluma',.013*k,5)
    q.tube((u+.11*k,v,z+.4*k),(u+.2*k,v,z+.37*k),.012*k,'c8553a',.003*k,4)


def santiago(q):
    A = 'Arenisca'
    rings(q,[recta(1.75,.88,-.3),recta(1.75,.88,2.35)],A,caps=False)
    rings(q,[recta(1.82,.95,2.3),recta(1.82,.95,2.38)],'Moldura')
    cuatro_aguas(q,3.5,1.76,2.4,.5,'Teja vieja',.12)
    for f,w,y,k in lados(q,3.5,1.76):
        for i in range(5 if w > 3 else 2):
            u = (i-2)*.82 if w > 3 else (i-.5)*1.4
            f.block(u,-y-.07,.95,.17,.18,2.5,A)
        for i in range(4 if w > 3 else 1):
            u = (i-1.5)*.82 if w > 3 else 0.
            arch(f,u,-y-.012,1.45,.26,.56,.13,'Moldura',8)
            arch(f,u,-y-.022,1.49,.17,.48,.085,'Sombra',8)
    t = Marco(q,1.95,-.35)                          # the tower
    B = .5
    rings(t,[recta(B,B,-.3),recta(B,B,4.)],A,caps=False)
    for z,b,h in ((1.7,.03,.05),(2.9,.04,.06),(3.94,.08,.08)):
        rings(t,[recta(B+b,B+b,z),recta(B+b,B+b,z+h)],'Moldura')
    for f,w,y,k in lados(t,2*B,2*B):
        for u in (-.2,.2):
            arch(f,u,-y-.012,3.12,.27,.62,.13,'Moldura',8)
            arch(f,u,-y-.022,3.14,.19,.55,.095,'Sombra',8)
        panel(f,-.05,.05,2.1,2.4,-y-.012,'Sombra')
    cuatro_aguas(t,2*B,2*B,4.02,.44,'Teja vieja',.1)
    nido(t,.0,.0,4.42,1.2)


def san_bartolome(q):
    """The oldest parish church: a low nave and a square tower, its upper half of brick with blind arches."""
    A = 'Arenisca dorada'
    rings(q,[recta(1.3,.75,-.3,.9),recta(1.3,.75,1.5,.9)],A,caps=False)
    dos_aguas(q,1.5,2.6,1.5,.4,'Teja tostada',A,.1,pi/2,.9)
    t = Marco(q,-.8,-.1)
    B = .5
    rings(t,[recta(B,B,-.3),recta(B,B,1.95)],A,caps=False)
    rings(t,[recta(B,B,1.95),recta(B,B,3.15)],'Ladrillo',caps=False)
    for z,b,h in ((1.9,.05,.07),(3.08,.07,.09)):
        rings(t,[recta(B+b,B+b,z),recta(B+b,B+b,z+h)],'Moldura' if z < 2 else 'Ladrillo claro')
    for f,w,y,k in lados(t,2*B,2*B):
        for i in range(5):
            arch(f,(i-2)*.19,-y-.012,2.05,.14,.36,.07,'Ladrillo claro',6)
        for u in (-.2,.2):
            arch(f,u,-y-.012,2.5,.27,.5,.13,'Ladrillo claro',8)
            arch(f,u,-y-.022,2.52,.18,.43,.09,'Sombra',8)
    cuatro_aguas(t,2*B,2*B,3.17,.38,'Teja vieja',.1)
    nido(t,-.36,-.36,3.2,1.1)


plantar_iglesia('Santiago el Real',santiago,6.,25.4,.3,[(.25,0.,4.6,2.1)],.94)
plantar_iglesia('San Bartolomé',san_bartolome,-7.7,14.4,.26,[(.4,0.,3.6,1.7)],1.12)


# --- The houses of the old town ---------------------------------------------------------------------------------------
group('14  •  Casco antiguo')
PLANTA = .43
casas = Random(1095)
REVOCOS = ('Revoco crema','Revoco ocre','Revoco albero','Revoco blanco','Revoco rosa','Revoco teja','Revoco gris','Revoco salmón','Ladrillo','Revoco crema','Revoco blanco','Ladrillo claro')


def ventana(f, u, y, z, w, h, marco='Recercado', fino=1, cristal=None):
    """A window in the wall v = y. fino = 2 adds a sill and a sash bar."""
    panel(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.03,y-.012,marco)
    panel(f,u-w/2,u+w/2,z,z+h,y-.021,cristal or casas.choice(CRISTALES))
    if fino > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,marco)
        panel(f,u+.03*w-.01,u+.03*w+.01,z,z+h,y-.029,'Lacado blanco')


def balcon(f, u, y, z, w, h=.19, vuelo=.14):
    """A slab with an iron railing."""
    f.block(u,y-vuelo/2,z-.018,w,vuelo,.036,'Recercado')
    f.block(u,y-vuelo+.01,z+h,w,.018,.018,'Hierro')
    n = max(4,round(w/.095))
    for i in range(n+1):
        a = u+w*(i/n-.5)
        panel(f,a-.006,a+.006,z,z+h,y-vuelo+.008,'Hierro')
    for s in (-1,1):
        f.block(u+s*w/2,y-vuelo/2,z+h,.016,vuelo,.018,'Hierro')


def mirador(f, u, y, z, w, pisos, vuelo=.18):
    """A stack of white glazed balconies in front of the wall, one for every floor."""
    n = max(2,round(w/.15))
    f.block(u,y-vuelo/2,z+pisos*PLANTA/2,w,vuelo,pisos*PLANTA,'Lacado blanco')
    for j in range(pisos):
        bajo, cristal = z+j*PLANTA, casas.choice(('cool','smoke','cool','Ventana','smoke'))
        for i in range(n):
            a = u+((i+.5)/n-.5)*(w-.03)
            m = (w-.03)/n-.03
            panel(f,a-m/2,a+m/2,bajo+.26*PLANTA,bajo+.86*PLANTA,y-vuelo-.008,cristal)
        for k in (-1,1):
            a = u+k*(w/2+.008)
            e = [(a,y-vuelo*.86,bajo+.26*PLANTA),(a,y-vuelo*.14,bajo+.26*PLANTA),(a,y-vuelo*.14,bajo+.86*PLANTA),(a,y-vuelo*.86,bajo+.86*PLANTA)]
            f.face(e if k > 0 else e[::-1],cristal)
        f.block(u,y-vuelo/2-.012,bajo,w+.05,vuelo+.03,.035,'Recercado')
    f.block(u,y-vuelo/2-.02,z+pisos*PLANTA+.012,w+.09,vuelo+.07,.05,'Recercado')


def fachada(f, w, y, n, plan, desde=0, fino=2, tienda=True, persiana=None):
    """One letter per bay: m glazed stack, b balcony, v window. desde is the first floor that can be seen."""
    t = w/len(plan)
    for i,que in enumerate(plan):
        u = (i+.5)*t-w/2
        if que == 'm' and n > 2:
            mirador(f,u,y,1.05*PLANTA,min(.78*t,.56),n-1)
            continue
        for j in range(max(1,desde),n):
            z, h = (j+.14)*PLANTA, (.64 if j < n-1 else .5)*PLANTA
            b = min(.42*t,.2)
            ventana(f,u,y,z,b,h,'Recercado',fino)
            if persiana and que == 'v':
                for s in (-1,1):
                    a = u+s*(b/2+.055)
                    panel(f,a-.036,a+.036,z-.01,z+h+.01,y-.019,persiana)
            if que == 'b' and fino > 1:
                balcon(f,u,y,z-.01,.72*t)
    if desde > 0:
        return
    f.block(0.,y-.015,PLANTA,w,.04,.045,'Recercado')
    puerta = casas.randrange(len(plan))
    for i in range(len(plan)):
        u = (i+.5)*t-w/2
        if tienda:
            arch(f,u,y-.012,0.,.68*t,.82*PLANTA,min(.3*t,.3*PLANTA),'Puerta' if i == puerta else 'Escaparate',6)
        elif i == puerta:
            arch(f,u,y-.012,0.,.44*t,.74*PLANTA,.2*t,'Puerta',6)
        else:
            ventana(f,u,y,.26*PLANTA,min(.4*t,.18),.5*PLANTA,'Recercado',1)


PLANES = {1:('b','m','v'), 2:('bb','mb','vv','bm','vb','vv'), 3:('bmb','vbv','mbm','bbb','vvv','vmv'), 4:('mbbm','bmmb','vbbv','vvvv'), 5:('mbvbm','vbmbv','vvbvv')}


def chimenea(q, u, v, z0, z1, b=.15):
    q.block(u,v,(z0+z1)/2,b,b*1.35,z1-z0,casas.choice(('Revoco crema','Ladrillo','Revoco teja')))
    q.block(u,v,z1,b*1.3,b*1.6,.035,'Zócalo')
    q.vertical(u,v,z1+.01,z1+.09,.03,'Arcilla',.026,n=6)


def casa(p, x, d, z, giro, w, l, n, muro, teja, forma='alero', desde=0, fino=2, tienda=True, costado=True):
    """A town house of w x l whose front looks towards -v. forma: alero (eaves to the street), hastial, cuatro or azotea."""
    q, h = Marco(p,x,d,z,giro), n*PLANTA
    rings(q,[recta(w/2,l/2,-.5),recta(w/2,l/2,h)],muro,caps=forma == 'azotea')
    plan = casas.choice(PLANES[max(1,min(5,round(w/.42)))])
    persiana = casas.choice((None,'Persiana','Persiana marrón','Persiana'))
    if fino > 1 and desde == 0:
        rings(q,[recta(w/2+.006,l/2+.006,-.5),recta(w/2+.006,l/2+.006,.12)],'Zócalo')
    fachada(q,w,-l/2,n,plan,desde,fino,tienda,persiana)
    if costado:
        for s in (-1,1):
            f = Marco(q,0,0,0,s*pi/2)
            for j in range(max(1,desde),n):
                for u in (-.24*l,.24*l):
                    if casas.random() < .6:
                        ventana(f,u,-w/2,(j+.2)*PLANTA,.14,.5*PLANTA,'Recercado',1)
    alto = .34*l/2+.03
    if forma == 'cuatro':
        cuatro_aguas(q,w,l,h+.02,alto,teja)
    elif forma == 'hastial':
        dos_aguas(q,w,l,h,.34*w/2+.05,teja,muro)
    elif forma == 'alero':
        dos_aguas(q,l,w,h,alto,teja,muro,.1,pi/2)
    else:
        rings(q,[recta(w/2+.02,l/2+.02,h),recta(w/2+.02,l/2+.02,h+.14),recta(w/2-.06,l/2-.06,h+.14),recta(w/2-.06,l/2-.06,h+.02)],muro,caps=False)
        q.face(recta(w/2-.06,l/2-.06,h+.02),'Arcilla')
        q.block(-.15*w,.12*l,h+.2,.4*w,.4*l,.4,muro)
        q.block(-.15*w,.12*l,h+.42,.46*w,.46*l,.05,teja)
    if forma != 'azotea':
        chimenea(q,casas.uniform(-.3,.3)*w,casas.uniform(.08,.26)*l,h,h+alto+casas.uniform(.12,.3))


def hilera(p, via, s0, s1, o, pisos=(3,4,4,5), ancho=(.9,1.5), l=1.55, desde=0, fino=2, tienda=True, hueco=0.):
    """Terraced houses along a way, their fronts o metres to its left."""
    s, antes, teja = s0, None, None
    while s < s1:
        w = casas.uniform(*ancho)
        x, d, a = via.en(s+w/2,o+l/2)
        s += w+.01
        if casas.random() < hueco or not bool(vista(x,d,2.)) or not solares.fits(x,d,.9*w,.86*l,a) or SUR.cerca(x,d)[0] < 3.02+l/2:
            continue
        solares.reserve(x,d,w,l,a,fixed=True)
        ciudad.reserve(x,d,w+.3,l+.3,a)
        muro = casas.choice([m for m in REVOCOS if m != antes])
        teja = casas.choice([t for t in TEJAS if t != teja])
        casa(p,x,d,min(calle(x,d),calle(*via.en(s-w/2,o)[:2])),a,w-.015,l*casas.uniform(.94,1.05),casas.choice(pisos),muro,teja,casas.choice(('alero','alero','alero','cuatro','hastial','azotea' if desde else 'alero')),desde,fino,tienda,True)
        antes = muro


PLAZA = -13.7, 1.5                                   # the square at the end of the bridge
solares.reserve(*PLAZA,4.4,4.6,.3,fixed=True)
ciudad.reserve(*PLAZA,4.4,4.6,.3)
p = city_parts()
hilera(p,SUR,12.,CABEZA-1.6,3.12,(4,5,5,6),(1.1,1.7),1.7)
hilera(p,SUR,CABEZA+3.4,SUR.cerca(9.6,18.6)[1],3.12,(3,3,4,4),(.95,1.5),1.45)
p.draw('Casas de la ribera',0,0,0)
p = city_parts()
hilera(p,SUR,12.,CABEZA-1.2,5.6,(3,4,4,5),(1.,1.6),1.6,1,1,False)
hilera(p,SUR,CABEZA+3.6,SUR.cerca(9.,17.)[1],5.2,(3,3,4),(.9,1.45),1.5,1,1,False)
for i in range(10):                                 # Ruavieja, Marqués de San Nicolás and Portales run along the river
    fila = Linea([(-28.+.9*i,-3.+2.2*i),(-12.+.5*i,4.4+2.2*i),(0.,9.6+2.2*i),(13.,14.6+2.2*i)])
    s0 = next((s for s in np.arange(0.,fila.largo,.4) if SUR.cerca(*fila.en(s)[:2])[0] > 7.),0.)
    hilera(p,fila,float(s0),fila.largo,0.,(2,3,3,3,4) if i < 7 else (3,4,4),(.9,1.5),1.5,1 if i < 3 else 2,1,False,.03)
p.draw('Casas del casco',0,0,0)

# --- The iron bridge --------------------------------------------------------------------------------------------------
group('15  •  Puente de Hierro')
p = city_parts()
HIERRO = Marco(p,*SUR.en(HIERRO_S,.8)[:2],0.,atan2(-8.6,18.4))
TRAMOS, TRAMO = 11, 1.85                            # eleven spans on slim piers
L_, bajo, sube = TRAMOS*TRAMO, .12, .7              # its length, the foot of the girders and their height
fondo = float(valle(20.))+AGUA-.6
for i in range(TRAMOS+1):
    for v in (-.3,.3):
        lathe(HIERRO,i*TRAMO,v,[(fondo,.13),(fondo+.72,.13),(fondo+.74,.09),(bajo-.1,.09),(bajo-.08,.13),(bajo,.13)],'Piedra del puente' if i in (0,TRAMOS) else 'Celosía',10)
    HIERRO.tube((i*TRAMO,-.3,bajo-.3),(i*TRAMO,.3,bajo-.75),.02,'Celosía',n=4)
    HIERRO.tube((i*TRAMO,.3,bajo-.32),(i*TRAMO,-.3,bajo-.77),.02,'Celosía',n=4)
for v in (-.46,.46):
    for z,h in ((bajo,.075),(bajo+sube,.075)):
        viga(HIERRO,[(-.5,v,z),(L_+.5,v,z)],.09,h,'Celosía')
    n = TRAMOS*4
    for i in range(n):
        a, b = L_*i/n, L_*(i+1)/n
        HIERRO.tube((a,v-.012,bajo+.05),(b,v-.012,bajo+sube+.02),.022,'Celosía',n=4)
        HIERRO.tube((b,v+.034,bajo+.05),(a,v+.034,bajo+sube+.02),.022,'Celosía',n=4)
        if i%4 == 0:
            HIERRO.block(a,v,bajo+sube/2+.03,.06,.075,sube-.04,'Celosía')
    viga(HIERRO,[(-.5,v*1.12,bajo+sube+.29),(L_+.5,v*1.12,bajo+sube+.29)],.03,.03,'Celosía')
    for i in range(round(L_/.3)):
        HIERRO.tube((.15+.3*i,v*1.12,bajo+sube+.05),(.15+.3*i,v*1.12,bajo+sube+.3),.01,'Celosía',n=3)
HIERRO.block(L_/2,0.,bajo+sube+.095,L_+1.,1.1,.05,'Asfalto')
p.draw('Puente de Hierro',0,0,0)

# --- Ways -------------------------------------------------------------------------------------------------------------
group('16  •  Caminos y paseo')
tierra = lambda x, d: float(ribera(x,d))
TABLERO = AGUA+RASANTE                              # the pavements on the bridge


def calzada(piso, muro, via, alto, media=.4, acera=.3, canto=(1.9,.5)):
    """A road with two pavements on a bank of masonry. alto gives its height from x, d and the share of its length."""
    fila = []
    for i,(x,d,a) in enumerate(via):
        z, c = alto(x,d,i/(len(via)-1)), canto[i > 3]
        fila.append([(x-sin(a)*o,d+cos(a)*o,z+k) for o,k in ((-media-acera,-c),(-media-acera,.03),(-media,.03),(-media,0.),(media,0.),(media,.03),(media+acera,.03),(media+acera,-c))])
    for A,B in zip(fila,fila[1:]):
        for j,m in enumerate(('Mampuesto','Acera','Recercado','Asfalto','Recercado','Acera','Mampuesto')):
            (muro if j in (0,6) else piso).face([A[j],B[j],B[j+1],A[j+1]],m)
    return fila


piso, muro = city_parts(), city_parts()
baja = CARRETERA.via(0.,CARRETERA.largo,.6)
fila = calzada(piso,muro,baja,lambda x,d,t: (TABLERO-.03)*(1-suave(t*CARRETERA.largo/8.))+(tierra(x,d)+.07)*suave(t*CARRETERA.largo/8.),MEDIO-.32,.32)
for j,s in ((1,1),(6,-1)):                          # the parapets run on for a few metres
    borde = [(x,d,z) for x,d,z in (r[j] for r in fila[:8])]
    viga(muro,borde,.1,.21,'Piedra del puente')
    viga(muro,[(x,d,z+.21) for x,d,z in borde],.15,.055,'Moldura')
    x, d, z = borde[-1]
    muro.block(x,d,z+.15,.26,.26,.42,'Moldura')
    muro.block(x,d,z+.385,.31,.31,.05,'Moldura')
RAMPA = Linea([(-10.2,-1.02),(-11.2,-1.1),(-12.45,-1.12)])
calzada(piso,muro,RAMPA.via(0.,RAMPA.largo,.3),lambda x,d,t: (TABLERO-.03)*(1-suave(t))+(calle(x,d)+.03)*suave(t),MEDIO-.32,.32)
x, d, _ = HIERRO.punto(0.,0.)
SUBIDA = Linea([(x,d),SUR.en(HIERRO_S,2.3)[:2]],.2)
calzada(piso,muro,SUBIDA.via(0.,SUBIDA.largo,.3),lambda x,d,t: (bajo+sube+.09)*(1-suave(t))+(calle(x,d)+.03)*suave(t),.36,.19)
S0, S1 = 10., SUR.cerca(13.4,30.3)[1]-.4
alto_ = lambda x, d: calle(x,d)+.012
paseo = SUR.via(S0,S1,.5)
for o0,o1,m in ((1.52,2.15,'Losas'),(2.15,2.8,'Asfalto'),(2.8,3.09,'Losas')):
    cinta(piso,paseo,o0,o1,m,alto_)
piso.draw('Road bed',0,0,0)
for a,b in ((S0,CABEZA-.8),(CABEZA+.8,HIERRO_S-.75),(HIERRO_S+.75,S1)):    # the wall of the quay
    via = [(x,d,calle(x,d)) for x,d,_ in (SUR.en(float(s),1.5) for s in np.linspace(a,b,max(2,round((b-a)/.5))))]
    viga(muro,[(x,d,z-.8) for x,d,z in via],.1,.92,'Mampuesto')
    viga(muro,[(x,d,z+.12) for x,d,z in via],.15,.04,'Moldura')
muro.draw('Muros y pretiles',0,0,0)

p = city_parts()                                    # the river path, the pilgrims' way and the drive of the winery
cinta(p,CAMINO.via(0.,CAMINO.largo-.5,.5),-.55,.55,'Camino',lambda x,d: tierra(x,d)+.056)
corta = next(s for s in np.arange(SENDERO.largo,0.,-.1) if abs(CAMINO.cerca(*SENDERO.en(float(s))[:2])[0]) > .5)
cinta(p,SENDERO.via(0.,float(corta),.5),-.5,.5,'Camino',lambda x,d: tierra(x,d)+.048)
cinta(p,PISTA.via(.5,PISTA.largo,.5),-.42,.42,'Camino',lambda x,d: tierra(x,d)+.075)
p.draw('Gravel',0,0,0)
for s in np.arange(2.5,CAMINO.largo-22.,5.2):       # lamps along the river path
    x, d, _ = CAMINO.en(float(s),.72)
    p = city_parts()
    farola(p,x,d,tierra(x,d),1.02,22.,1.25)
    p.draw('Farolas del parque',0,0,0)
p = city_parts()
for s,k in ((18.2,1),(23.4,-1),(28.8,1),(34.4,-1),(40.6,1),(47.,-1)):      # low lanterns along the pilgrims' way
    x, d, _ = SENDERO.en(s,.74*k)
    p.vertical(x,d,tierra(x,d)-.05,tierra(x,d)+.4,.035,'Madera vieja',n=6)
    lathe(p,x,d,[(tierra(x,d)+.4,.05),(tierra(x,d)+.5,.06)],'Farol',8)
    lathe(p,x,d,[(tierra(x,d)+.5,.085),(tierra(x,d)+.55,.02)],'Hierro',8)
    luces.append(((x,d,tierra(x,d)+.66),18.))
for u in range(1,11,2):                             # lamps on the iron bridge
    x, d, z = HIERRO.punto(u*TRAMO,-.44,bajo+sube+.1)
    farola(p,x,d,z,.62,15.,1.)
for s in np.arange(S0+2.,S1-3.,3.4):                # and along the quay
    if min(abs(s-CABEZA),abs(s-HIERRO_S)) > 1.1:
        x, d, _ = SUR.en(float(s),2.08)
        farola(p,x,d,calle(x,d),.78,15.,1.)
p.draw('Farolas del paseo',0,0,0)

# --- Plants -----------------------------------------------------------------------------------------------------------
group('17  •  Viñas y arboleda')
vivo = Random(1733)
hojas = Batch([foliage('Hoja '+h,h) for h in ('2f4e2a','487234','668a3c','89ae4b','a8c55b','3f5a2c','6f8f35','9aae43','c3c257','5a5a26','a59a34','d0b03f','e8c95a','5a2a22','9c3b2a','c7522f','dd7a3a','2c4a35','3e6444','567d52','5d7446','86995b','a9b673','8d8a4a','b5a660','d8c58a')])
flor = Batch([foliage('Flor '+h,h) for h in ('47743c','f4ecdf','c92f35','f6c55a','35203f','4c2b57','6d4478','8f6a8f','ec8ea6')])
ramas = city_parts()
FRESNO, ALAMO, ALAMO_ORO, ROBLE, SAUCE, PLATANO, SIEMPRE = (0,1,2,3,4), (5,6,7,8), (9,10,11,12), (0,1,10,3), (20,21,22,4), (1,2,3,7), (17,18,19,18)
VID_VERDE, VID_ORO, VID_ROJA = (1,2,3,3,4), (9,3,10,11,12), (13,14,15,16,11)


def ramo(p, r, h, tono, n, hoja=.78):
    """Leaves round the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+vivo.uniform(-.4,.4), vivo.uniform(-.85,1.)
        fuera, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        punta = p+fuera*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(punta,1.08-hoja)
        medio, t = base.lerp(punta,.52)+up*.1*h*hoja, lado*r*hoja*vivo.uniform(.2,.33)
        hojas.face([base,medio-t,punta,medio+t],vivo.choice(tono[1:] if u > .15 else tono[:2]))
        for _ in range(3):
            q = p.lerp(punta,vivo.uniform(.35,1.05))
            e = q+(fuera*.3+lado*vivo.choice((-.42,.42))+up*vivo.uniform(-.3,.24))*r*hoja
            w = (e-q).cross(up).normalized()*r*hoja*vivo.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*hoja
            hojas.face([q,m-w,e,m+w],vivo.choice(tono[1:] if u > -.1 else tono[:2]))


def arbol(x, d, z, h, tono=FRESNO, ancho=1., brazos=22, n=11, hoja=.76, tronco=.32):
    """A broad-leaved tree with a full, domed crown."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.08),(x,d,z+.44*h),.024*h,'Bark',.014*h,6)
    for j in range(brazos):
        t, a = (j+.5)/brazos, 2.4*j+vivo.uniform(-.2,.2)
        w = ancho*h*.31*sin(pi*(.24+.7*t))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(tronco+(.86-tronco)*t)
        if j%3 == 0:
            ramas.tube((x,d,z+.36*h),c,.01*h,'Bark',.004*h,4)
        k = h*vivo.uniform(.17,.21)*(18/brazos)**.4
        ramo(xyz(*c),k*ancho,k,tono,n,hoja)
    span.finish()


def alamo(x, d, z, h, tono=ALAMO, pisos=56):
    """A Lombardy poplar."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.08),(x,d,z+.8*h),.018*h,'Bark',.004*h,5)
    for j in range(pisos):
        t, a = (j+.5)/pisos, 2.4*j
        w = h*.09*min(1.,3.4*(t+.08))*(1.08-t)**.55
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.088*(1.15-.6*t),h*.095,tono,8,.84)
    span.finish()


def mata(x, d, z, h, tono=FRESNO, n=8, ancho=1.):
    """A shrub."""
    span = TreeSpan(x,d,z,hojas)
    for j in range(6):
        a, w = 2.4*j, .32*h*ancho*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58)),.34*h*ancho,.3*h,tono,n)
    span.finish()


def copa_redonda(x, d, z, h, tono=PLATANO):
    """A small street tree with a round crown."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.04),(x,d,z+.56*h),.026*h,'Bark',.02*h,6)
    for j in range(9):
        t, a = (j+.5)/9, 2.4*j
        w = .2*h*sin(pi*(.2+.68*t))
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.47+.4*t)),.21*h,.16*h,tono,9,.8)
    span.finish()


def junco(x, d, z, h, n=11, tonos=(20,21,22,23,24), b=.017, r=.17):
    """Reeds, sedge or tall grass."""
    span = TreeSpan(x,d,z,hojas)
    for _ in range(n):
        a, c, k = x+vivo.uniform(-r,r), d+vivo.uniform(-r,r)*.8, h*vivo.uniform(.55,1.15)
        pie, w = xyz(a,c,z-.05), xyz(1,vivo.uniform(-.6,.6),0)*b
        hojas.face([pie-w,pie+w,pie+up*k+xyz(vivo.uniform(-.1,.2)*k,vivo.uniform(-.1,.1)*k,0)],vivo.choice(tonos))
    span.finish()


def carrizo(x, d, z, h, n=9):
    """A stand of reeds with feathery heads."""
    junco(x,d,z,h,n+4)
    span = TreeSpan(x,d,z,hojas)
    for _ in range(n//2):
        a, c, k = x+vivo.uniform(-.15,.15), d+vivo.uniform(-.12,.12), h*vivo.uniform(1.,1.3)
        pie, punta = xyz(a,c,z), xyz(a+vivo.uniform(.02,.16)*k,c,z+k)
        w = xyz(.006,0,0)
        hojas.face([pie-w,pie+w,punta],24)
        q, l = pie.lerp(punta,.8), xyz(.028,.012,0)
        hojas.face([q,q.lerp(punta,.5)-l,punta+up*.03,q.lerp(punta,.5)+l],25)
    span.finish()


def florecilla(x, d, z, m, k=.05):
    """A flower head over two leaves."""
    a = vivo.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.05+.006*(len(flor.fs)%7))
    flor.face([q-s*1.1-up*.02,q-t*.8,q+s*1.1+up*.014,q+t*.8],0)
    q = q+up*vivo.uniform(.03,.06)
    flor.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+up*.02,q-s*.5+t*.62+up*.02],m)


def racimo(c, k, lados=5):
    """A bunch of dark grapes that hangs from c."""
    n, giro = lados, vivo.uniform(0.,tau)
    aros = [[c+xyz(k*r*g*cos(giro+tau*i/n+.5*j),k*r*g*sin(giro+tau*i/n+.5*j),-k*z) for i in range(n) for g in (vivo.uniform(.86,1.16),)] for j,(z,r) in enumerate(((-.1,.22),(.35,.62),(1.05,.56),(1.75,.2)))]
    for a,b in zip(aros,aros[1:]):
        for i in range(n):
            flor.face([a[i],b[i],b[(i+1)%n],a[(i+1)%n]],vivo.choice((4,4,5,5,6,6,7) if a is aros[1] else (4,5,5,6)))
    flor.face(aros[0],5)


def cepa(via, o, s, l, mezcla, cerca, estacas):
    """A stretch of vines o metres to the left of a way: old stems, ripe bunches, a wall of leaves and a stake.

    mezcla(t) is the share of the second of two palettes, (first, second, share at the start, share at the end)."""
    (x0,d0,_), (x1,d1,_), (xm,dm,a) = via.en(s,o), via.en(s+l,o), via.en(s+l/2,o)
    z0, z1 = tierra(x0,d0), tierra(x1,d1)
    span = TreeSpan(xm,dm,(z0+z1)/2,hojas,flor,ramas)
    largo, fuera = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
    en = lambda t, u, z: xyz(x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t+z)+fuera*u
    uno, otro, g0, g1 = mezcla
    g, corte = (g0+g1)/2, []
    for t in (0.,.5,1.):
        b, h = .042+.012*sin(5.*(s+t*l)), .52+.035*sin(3.1*(s+t*l)+o)
        corte.append([en(t,u*b,z) for u,z in ((1.,.31),(1.3,.45),(0.,h),(-1.3,.45),(-1.,.31))])
    for A,B in zip(corte,corte[1:]):
        for j in range(4):
            hojas.face([A[j],A[j+1],B[j+1],B[j]],(uno if g < .5 else otro)[0])
    for i in range(round(l*(92 if cerca else 44))):
        t, w, s_ = vivo.random(), vivo.random()**.75, vivo.choice((1,1,1,-1))
        tono = otro if vivo.random() < g0+(g1-g0)*t else uno
        q = en(t,s_*(.155-.1*w)*vivo.uniform(.8,1.1),.28+.42*w)
        k, e = vivo.uniform(.056,.086)*(1. if cerca else 1.36), vivo.uniform(-.8,.8)
        alto = (up*(1.-.55*w)+fuera*s_*(.35+.8*w)).normalized()
        lado = largo*-s_
        e, f = (lado*cos(e)+alto*sin(e))*k, (alto*cos(e)-lado*sin(e))*k
        hojas.face([q-e*.95-f*.3,q-f*.85,q+e*.95-f*.25,q+f],tono[1 if w < .22 else vivo.choice((1,2,2,3)) if w < .7 else vivo.choice((2,3,3,4))])
    n = round(l*(5.6 if cerca else 2.6))
    for i in range(n):
        t = (i+vivo.uniform(.2,.8))/n
        racimo(en(t,vivo.uniform(.095,.14),vivo.uniform(.27,.36)),vivo.uniform(.07,.09) if cerca else .084,5 if cerca else 4)
    for i in range(2 if cerca else 1):
        t = (i+.5)/(2 if cerca else 1)
        ramas.tube((x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t-.04),(x0+(x1-x0)*(t+.04),d0+(d1-d0)*(t+.04),z0+(z1-z0)*t+.32),.022,'Bark',.015,5)
    estacas.vertical(x0,d0,z0-.05,z0+.73,.018,'Madera vieja',n=4)
    span.finish()


def plantado(que):
    """Hand over what has been planted so far."""
    if hojas.fs:
        hojas.flush('Crown clusters • '+que)['breeze'] = .32
    if flor.fs:
        flor.flush('Terrace flowers • '+que)['breeze'] = .2
    if ramas.vs:
        ramas.draw('Bark • '+que,0,0,0)
        ramas.__init__()


def maduras(x, d):
    """How far the vines have turned red and gold: some plots are ahead of the others."""
    mancha_ = lambda *q: max(k*exp(-((x-a)/r)**2-((d-b)/t)**2) for a,b,r,t,k in q)
    e = .3*float(bd._fractal(np.float64(.13*x+3.),np.float64(.1*d),5,2))
    return mancha_((14.,-55.,6.,8.,1.),(-15.,-50.,5.5,8.,1.),(19.,-19.,3.5,8.,.9))+e, mancha_((-4.,-63.,7.,6.5,1.),(8.,-43.,6.,5.,.9),(1.5,-41.,4.,4.,.8),(3.5,-66.,5.,5.,.8),(14.,-24.,3.,9.,.7))-e


COSECHA, CHOZO, BODEGA = (4.5,-54.4), (-4.6,-54.2), (14.9,-38.2)
CLAROS = [(*COSECHA,2.3,2.),(*CHOZO,1.35,1.5),(*BODEGA,3.3,2.9),(9.6,-45.,1.7,1.3)]
estacas = city_parts()
ss = np.arange(1.,NORTE.largo-1.,.1)
for i,o in enumerate(np.arange(8.95,47.,1.62)):     # rows along the river, in stretches between the ways and the clearings
    o = float(o)
    x, d, u, v = (np.interp(ss,NORTE.s,q) for q in (*NORTE.p.T,*NORTE.t.T))
    x, d = x-v*o, d+u*o
    apto = (d > -79.)&vista(x,d,3.6)&labrado(x,d,.35)&(np.abs(NORTE.cerca(x,d)[0]-o) < .15)&(np.abs(SENDERO.cerca(x,d)[0]) > 1.25)&(np.abs(PISTA.cerca(x,d)[0]) > 1.)
    for a,b,r,q in CLAROS:
        apto &= np.hypot((x-a)/r,(d-b)/q) > 1.
    cortes = np.flatnonzero(np.diff(np.concatenate([[0],apto.astype(int),[0]])))
    for a,b in zip(cortes[::2],cortes[1::2]):
        s0, s1 = float(ss[a]), float(ss[b-1])
        n = max(1,round((s1-s0)/1.45))
        if s1-s0 < .8:
            continue
        for k in range(n):
            l = (s1-s0)/n
            s_ = s0+k*l
            x, d, _ = NORTE.en(s_+l/2,o)
            (e,f), (g,h) = (maduras(*NORTE.en(q,o)[:2]) for q in (s_,s_+l))
            otro, a_, b_ = (VID_ROJA,e,g) if e+g > f+h else (VID_ORO,f,h)
            cepa(NORTE,o,s_,l,(VID_VERDE,otro,float(suave((a_-.2)/.5)),float(suave((b_-.2)/.5))),d < -40. and abs(x) < 11.,estacas)
        for s_,k in ((s0,-.2),(s1,.2)):             # a stake and a rose bush at the head of the row
            x, d, _ = NORTE.en(s_,o)
            z = tierra(x,d)
            estacas.vertical(x,d,z-.05,z+.75,.022,'Madera vieja',n=5)
            if abs(SENDERO.cerca(x,d)[0]) < 1.5 and d > -73.:
                x, d, _ = NORTE.en(s_+k,o)
                mata(x,d,tierra(x,d),vivo.uniform(.4,.52),(1,2,2,3),5,1.)
                m = vivo.choice((1,2,2,8))
                for _ in range(11):
                    florecilla(x+vivo.uniform(-.17,.17),d+vivo.uniform(-.22,.03),z+vivo.uniform(.14,.42),m,.062)
estacas.draw('Estacas',0,0,0)
plantado('viña')

# Trees of the park, the quay and the shores
for i,s in enumerate(np.arange(4.,NORTE.largo,2.35)):      # poplars between the path and the vines
    x, d, _ = NORTE.en(float(s),7.4)
    if -33. < d < -4.5 and abs(PISTA.cerca(x,d)[0]) > .9 and abs(SENDERO.cerca(x,d)[0]) > 1.1:
        alamo(x+vivo.uniform(-.15,.15),d,tierra(x,d),vivo.uniform(3.3,3.9)-.05*max(0.,d+16.),ALAMO_ORO if i%4 == 1 else ALAMO)
for x,d,h,t in ((13.6,3.6,1.9,FRESNO),(15.9,4.9,2.1,ROBLE),(18.4,7.,2.,FRESNO),(20.9,8.4,2.2,PLATANO),(17.6,1.6,1.8,PLATANO),(20.6,3.6,2.1,FRESNO),(23.4,6.6,2.3,ROBLE),(23.6,.2,2.2,FRESNO),(26.4,3.4,2.4,PLATANO),(12.4,-6.4,2.3,PLATANO),(12.,-11.2,2.5,FRESNO),(9.2,-17.8,2.4,ROBLE),(8.4,-22.6,2.2,FRESNO),(-5.9,-37.7,1.8,FRESNO),(-10.4,-40.6,1.9,PLATANO),(-14.2,-42.6,2.1,FRESNO),(-19.6,-45.6,2.2,ROBLE)):
    arbol(x,d,tierra(x,d),h,t,1.05,24,12)
alineado = lambda s: min(abs(s-CABEZA),abs(s-HIERRO_S)) > 1.15
for i,s in enumerate(np.arange(S0+.8,S1-.6,1.36)):         # planes along the quay
    if alineado(s):
        x, d, _ = SUR.en(float(s),1.8)
        copa_redonda(x,d,calle(x,d),vivo.uniform(.95,1.2),PLATANO if i%5 else (2,3,7,10))
for s in np.arange(9.,SUR.largo-14.,.85):                  # and the grass below them
    x, d, _ = SUR.en(float(s),vivo.uniform(.85,1.3))
    if vista(x,d,.5) and alineado(s) and vivo.random() < .62:
        z = AGUA+1.12+float(valle(d))
        if vivo.random() < .22:
            copa_redonda(x,d,z,vivo.uniform(.9,1.25),vivo.choice((FRESNO,PLATANO,ROBLE)))
        else:
            mata(x,d,z,vivo.uniform(.3,.6),vivo.choice((FRESNO,PLATANO,SAUCE,ROBLE)),6,1.25)
for x,d,h,t in ((-14.9,2.2,1.5,PLATANO),(-13.2,3.,1.35,FRESNO),(-15.6,.4,1.4,FRESNO),(-.2,24.,1.3,SIEMPRE)):
    if solares.fits(x,d,.8,.8,0.):
        arbol(x,d,calle(x,d),h,t,1.,16,10)
for s in np.arange(HIERRO_S+1.6,SUR.largo-5.,1.15):        # the far bank up the river
    x, d, _ = SUR.en(float(s),vivo.uniform(1.7,2.6))
    if vista(x,d,1.):
        z, r = calle(x,d)-.04, vivo.random()
        if r < .3:
            alamo(x,d,z,vivo.uniform(1.6,2.4),vivo.choice((ALAMO,ALAMO,ALAMO_ORO)),30)
        elif r < .55:
            arbol(x,d,z,vivo.uniform(1.2,1.8),vivo.choice((FRESNO,PLATANO)),1.1,15,9)
        else:
            mata(x,d,z,vivo.uniform(.5,.9),vivo.choice((FRESNO,SAUCE)))
for linea,k,s0,s1 in ((SUR,1.,6.,SUR.largo-6.),(NORTE,1.,10.,NORTE.largo-8.)):
    s = s0
    while s < s1:                                   # reeds and willow scrub at the water
        o = vivo.uniform(-.15,.35)
        x, d, _ = linea.en(s,o)
        libre = hypot(x+9.6,d+.9) > 1.7 and hypot(x-9.6,d-.6) > 1.8 and abs(AZUD.cerca(x,d)[0]) > .9
        if vista(x,d,1.) and libre:
            z = AGUA+.12+float(valle(d))
            r = vivo.random()
            if r < .62:
                for _ in range(vivo.randint(2,4)):
                    carrizo(x+vivo.uniform(-.35,.35),d+vivo.uniform(-.3,.3),z,vivo.uniform(.38,.62))
            elif r < .8:
                X, D, _ = linea.en(s,vivo.uniform(.7,1.15))
                mata(X,D,AGUA+.62+float(valle(D)),vivo.uniform(.4,.75),SAUCE,8,1.2)
        s += vivo.uniform(.55,1.5)
ORIGEN = NORTE.cerca(9.6,.5)[1]                     # the bridge on our shore
for _ in range(1500):                               # the lawn: tufts, daisies and dry stalks
    s, o = vivo.uniform(ORIGEN-24.,NORTE.largo-10.), vivo.choice((vivo.uniform(1.3,5.4),vivo.uniform(6.85,8.)))
    x, d, _ = NORTE.en(s,o)
    if vista(x,d,.5) and abs(SENDERO.cerca(x,d)[0]) > .6 and abs(PISTA.cerca(x,d)[0]) > .5 and abs(CARRETERA.cerca(x,d)[0]) > .8:
        z = tierra(x,d)
        junco(x,d,z,vivo.uniform(.08,.17),7,(1,2,3,3,4,8),.013,.12)
        if vivo.random() < .22:
            florecilla(x,d,z,vivo.choice((1,1,3,2)),vivo.uniform(.03,.045))
for s,o,l,b,m in ((3.,3.4,1.2,.5,1),(9.,5.3,1.7,.3,2),(14.,2.7,1.5,.4,3),(20.5,5.25,2.2,.3,1),(25.5,2.7,1.8,.4,8),(30.5,5.3,2.,.3,2),(37.,2.7,1.6,.4,3),(41.5,5.25,2.4,.3,8),(47.,2.8,2.,.4,1),(53.,5.25,2.4,.3,2)):
    for _ in range(round(95*l*b+30)):               # drifts of flowers
        x, d, _ = NORTE.en(ORIGEN+s+vivo.gauss(0.,.5)*l,o+vivo.gauss(0.,.5)*b)
        florecilla(x,d,tierra(x,d),m if vivo.random() < .8 else 1,vivo.uniform(.045,.065))
for _ in range(900):                                # weeds between the vines
    s, o = vivo.uniform(1.,NORTE.largo-1.), 8.95+1.62*(vivo.randint(0,22)+vivo.choice((.36,.5,.62)))
    x, d, _ = NORTE.en(s,o)
    if d > -72. and vista(x,d,.5) and labrado(x,d,.4) and abs(SENDERO.cerca(x,d)[0]) > 1. and not any(hypot((x-a)/r,(d-b)/q) < .8 for a,b,r,q in CLAROS):
        junco(x,d,tierra(x,d)+.03,vivo.uniform(.07,.16),6,(1,2,3,24,10),.015,.14)
for s in np.arange(1.,SENDERO.largo,.16):           # grass along the pilgrims' way
    for k in (-1,1):
        x, d, _ = SENDERO.en(float(s),k*vivo.uniform(.58,.98))
        if vista(x,d,.5):
            junco(x,d,tierra(x,d),vivo.uniform(.08,.2),8,(1,2,3,4,8,24),.014,.11)
            if vivo.random() < .2:
                florecilla(x,d,tierra(x,d),vivo.choice((1,3,2,1)),vivo.uniform(.035,.05))
plantado('ribera')

# --- People and things ------------------------------------------------------------------------------------------------
group('18  •  Gente')
cosas = Random(1987)
ESTELAS = []                                        # boats under way, for their wakes


def ciguena(q, u, v, z, k=1., giro=0.):
    """A white stork on its long red legs."""
    b = Marco(q,u,v,z,giro,k)
    b.tube((.01,.012,0.),(.01,.0,.2),.007,'c8553a',n=4)
    b.tube((-.015,-.012,0.),(-.005,.0,.2),.007,'c8553a',n=4)
    b.tube((-.09,0.,.19),(.07,0.,.25),.036,'Pluma',.045,7)
    b.tube((-.17,0.,.165),(-.05,0.,.205),.012,'Sombra',.034,5)
    b.tube((.06,0.,.25),(.095,0.,.37),.016,'Pluma',.012,5)
    b.vertical(.1,0.,.355,.4,.02,'Pluma',.017,n=6)
    b.tube((.105,0.,.378),(.215,0.,.35),.01,'c8553a',.003,4)


def persona(p, x, d, z, giro, h=.42, ropa=None, paso=.09, mochila=None, gorro=None, palo=False, lleva=None, k=1.):
    """Someone on foot who looks along +v of their own axes."""
    q, ropa = Marco(p,x,d,z,giro,h), ropa or cosas.choice(ROPA)
    calzon = cosas.choice(('39424f','5c4a3a','4a595f','6d5a41','2f3a4c'))
    for s in (-1,1):
        q.tube((s*.055,s*paso,.03),(s*.045,0.,.48),.042,calzon,.058,5)
        q.block(s*.055,s*paso+.03,.02,.07,.15,.04,'Madera vieja')
        mano = (s*.13,.16,.62) if lleva else (s*.165,-s*paso*1.1+.05,.47)
        if palo and s > 0:
            mano = (.2,.13,.6)
        q.tube((s*.12,0.,.78),(s*.165,.03,.62),.032,ropa,.028,4)
        q.tube((s*.165,.03,.62),mano,.026,'Piel',.022,4)
    q.vertical(0.,0.,.44,.82,.1,ropa,.132,n=8)
    q.vertical(0.,0.,.81,.86,.045,'Piel',n=6)
    q.vertical(0.,.012,.85,.985,.058,'Piel',.066,n=7)
    if gorro:
        q.vertical(0.,0.,.945,.965,.14,gorro,.135,n=10)
        q.vertical(0.,0.,.965,1.05,.075,gorro,.06,n=8)
    else:
        q.vertical(0.,-.012,.9,1.02,.076,cosas.choice(PELO),.05,n=7)
    if mochila:
        q.block(0.,-.15,.66,.2,.15,.29,mochila)
        q.block(0.,-.15,.83,.17,.13,.07,mochila)
        q.tube((-.13,-.16,.5),(.13,-.16,.5),.04,cosas.choice(('3f6a8f','c94b3a','8a8f5a','e2ad55')),n=6)
        q.block(0.,-.23,.68,.07,.012,.075,'Lona blanca')      # the shell
    if palo:
        q.tube((.215,.2,0.),(.19,.1,.98),.013,'Madera',.011,4)
    if lleva:
        lleva(q)
    return q


def sentado(p, x, d, z, giro, h=.42, ropa=None, gorro=None):
    """Someone who sits at height z and looks along +v."""
    q, ropa = Marco(p,x,d,z,giro,h), ropa or cosas.choice(ROPA)
    calzon = cosas.choice(('39424f','5c4a3a','4a595f','6d5a41'))
    for s in (-1,1):
        q.tube((s*.055,0.,.05),(s*.06,.25,.06),.056,calzon,.048,5)
        q.tube((s*.06,.25,.06),(s*.06,.24,-.24),.042,calzon,.034,5)
        q.tube((s*.12,0.,.4),(s*.1,.24,.26),.03,ropa,.024,4)
    q.vertical(0.,0.,.0,.43,.105,ropa,.13,n=8)
    q.vertical(0.,.01,.43,.6,.05,'Piel',.066,n=7)
    if gorro:
        q.vertical(0.,0.,.56,.58,.14,gorro,.135,n=10)
        q.vertical(0.,0.,.58,.66,.075,gorro,.06,n=8)
    else:
        q.vertical(0.,-.012,.5,.63,.076,cosas.choice(PELO),.05,n=7)


MOCHILAS = ('c94b3a','3f6a8f','5e7f63','e2ad55','6d4478','d9782f')


def peregrino(p, x, d, z, giro, h=.42):
    persona(p,x,d,z,giro,h,cosas.choice(ROPA),cosas.uniform(.08,.13),cosas.choice(MOCHILAS),cosas.choice(('d8b878','e6d3a2','b98f58',None)),True)


def uvas(q, u, v, z, r):
    """A heap of dark grapes."""
    lathe(q,u,v,[(z,r),(z+.32*r,.86*r),(z+.55*r,.5*r),(z+.62*r,.1*r)],'Uva',10,cosas.uniform(0.,1.))
    for i in range(11):
        a, t = 2.4*i, sqrt((i+.5)/11)*.84
        e = r*.17
        c = z+r*(.62-.5*t*t)
        lathe(q,u+r*t*cos(a),v+r*t*sin(a),[(c-.6*e,.8*e),(c+.2*e,e),(c+.9*e,.3*e)],cosas.choice(('Uva','Uva clara','Uva')),6)


def cesta(q, u, v, r=.13, z=0., llena=True):
    """A round basket of chestnut splints."""
    lathe(q,u,v,[(z,.74*r),(z+.5*r,.9*r),(z+1.05*r,r)],'Mimbre',12)
    lathe(q,u,v,[(z+1.02*r,1.07*r),(z+1.16*r,1.07*r)],'Madera',12)
    if llena:
        uvas(q,u,v,z+1.12*r,.93*r)
    for s in (-1,1):
        tubos(q,[(u+s*1.02*r,v-.28*r,z+1.1*r),(u+s*1.12*r,v-.16*r,z+1.42*r),(u+s*1.12*r,v+.16*r,z+1.42*r),(u+s*1.02*r,v+.28*r,z+1.1*r)],.1*r,'Madera',4)


def barrica(q, r=.15, h=.42):
    """An oak cask that stands on its head."""
    perfil = [(t*h,r*(.8+.2*sin(pi*t)**.8)) for t in (0.,.12,.27,.5,.73,.88,1.)]
    lathe(q,0.,0.,perfil[:-1]+[(h,.8*r)],'Roble',16,caps=False)
    for z,e in ((.015,1.),(.2*h,1.),(.68*h,1.),(.93*h,1.)):
        t = (z+.012)/h
        g = r*(.8+.2*sin(pi*min(1.,t))**.8)+.006
        lathe(q,0.,0.,[(z,g),(z+.03,g)],'Hierro',16,caps=False)
    for z in (.012,h-.012):
        lathe(q,0.,0.,[(z-.004,.76*r),(z+.004,.76*r)],'Madera',16)


def botella(q, u, v, z, h=.13):
    lathe(q,u,v,[(z,.17*h),(z+.58*h,.17*h),(z+.72*h,.07*h),(z+h,.065*h)],'26402c',7)
    lathe(q,u,v,[(z+.16*h,.178*h),(z+.46*h,.178*h)],'Lona blanca',7)


def copa(q, u, v, z, h=.075):
    q.vertical(u,v,z,z+.45*h,.05*h,'opal',n=4)
    lathe(q,u,v,[(z+.45*h,.12*h),(z+.7*h,.3*h),(z+h,.26*h)],'8e1f3a',7)


def merendero(p, x, d, giro, comen, mantel):
    """A picnic table with its two benches and those who sit there."""
    q = Marco(p,x,d,tierra(x,d),giro,1.12)
    for i in range(4):
        q.block(0.,-.135+.09*i,.235,.84,.082,.026,'Madera')
    for s in (-1,1):
        q.block(0.,s*.34,.13,.84,.12,.026,'Madera')
        for e in (-1,1):
            q.tube((e*.3,s*.3,0.),(e*.3,s*.06,.225),.018,'Madera vieja',n=4)
    for e in (-1,1):
        q.block(e*.3,0.,.105,.032,.72,.03,'Madera vieja')
    if mantel:
        q.block(-.08,0.,.253,.46,.38,.012,mantel)
    botella(q,.05,.03,.258)
    for u,v in ((-.2,-.1),(-.18,.1),(.17,-.1),(.2,.09)):
        lathe(q,u,v,[(.256,.045),(.266,.055)],'Lona blanca',9)
        copa(q,u+.07,v+.02*(1 if v < 0 else -1),.256)
    q.block(-.02,-.06,.275,.14,.05,.035,'c98f4e')
    for i in range(comen):
        s, u = (-1,1)[i%2], (-.21,.21,.0)[i//2]+cosas.uniform(-.03,.03)
        a, b, c = q.punto(u,s*.36,.143)
        sentado(p,a,b,c,giro+(0. if s < 0 else pi),.44)


def banco(p, x, d, z, giro, gente_=0):
    """A park bench that looks along +v."""
    q = Marco(p,x,d,z,giro)
    for u in (-.27,.27):
        q.block(u,0.,.075,.035,.17,.15,'Hierro')
        q.block(u,-.1,.23,.03,.03,.26,'Hierro')
    for i in range(3):
        q.block(0.,-.06+.065*i,.163,.72,.052,.022,'Madera')
    for i in range(2):
        q.block(0.,-.115,.26+.075*i,.72,.02,.052,'Madera')
    for i in range(gente_):
        a, b, c = q.punto((i-(gente_-1)/2)*.27,.0,.175)
        sentado(p,a,b,c,giro,.42)


def kayak(p, x, d, giro, m, k=1.3, rema=True, z=None, estela=1.):
    """A kayak along u with someone at the paddle. giro is the course over the water."""
    z = float(nivel(x,d)) if z is None else z
    q = Marco(p,x,d,z,giro,k)
    est = [(-.56,.012,.1),(-.38,.07,.075),(-.13,.1,.066),(.13,.1,.066),(.38,.07,.078),(.57,.012,.11)]
    for (a,b,h),(A,B,H) in zip(est,est[1:]):
        q.face([(a,-b,h),(a,-.5*b,-.03),(A,-.5*B,-.03),(A,-B,H)],m)
        q.face([(a,b,h),(A,B,H),(A,.5*B,-.03),(a,.5*b,-.03)],m)
        q.face([(a,-b,h),(A,-B,H),(A,0.,H+.028),(a,0.,h+.028)],m)
        q.face([(a,0.,h+.028),(A,0.,H+.028),(A,B,H),(a,b,h)],m)
    lathe(q,-.03,0.,[(.09,.07),(.112,.066)],'Sombra',10,stretch=.8)
    if not rema:
        return
    ropa = cosas.choice(('f1b92f','eff0ea','d2402f','4a9a55','e2703a'))
    q.vertical(-.05,0.,.09,.265,.05,ropa,.062,n=8)
    q.vertical(-.045,0.,.26,.345,.028,'Piel',.032,n=7)
    q.vertical(-.045,0.,.315,.365,.038,cosas.choice(('Lona blanca','Kayak rojo','Kayak azul')),.024,n=7)
    s = cosas.choice((-1,1))
    a, b = (.1,-.29,.225-.09*s), (.1,.29,.225+.09*s)
    q.tube(a,b,.008,'Hierro',n=4)
    for e,t in ((a,-1),(b,1)):
        q.block(e[0],e[1]+t*.05,e[2]+t*s*.016,.045,.12,.014,'Lona blanca')
    for t in (-1,1):
        q.tube((-.045,t*.06,.24),(.09,t*.13,.225+.04*s*t),.018,ropa,.014,4)
    if estela:
        ESTELAS.append((x+.5*k*cos(giro),d+.5*k*sin(giro),giro,1.05*k,.1*k,estela))


def piedra(p, x, d, z, r, m='Roca', n=7):
    """A worn boulder."""
    g, aros = cosas.uniform(0.,tau), []
    for h,w in ((-.5,.8),(.05,1.),(.42,.72),(.62,.28)):
        aros.append([(x+r*w*e*cos(g+tau*i/n),d+r*w*e*sin(g+tau*i/n),z+r*h*.8) for i in range(n) for e in (cosas.uniform(.8,1.15),)])
    rings(p,aros,m)



# Pilgrims and the traffic of the bridge
p = city_parts()
for u,v,k,quien in ((-7.6,.6,1,1),(-7.15,.52,1,1),(-4.7,.62,1,1),(-3.1,.56,-1,0),(-1.7,.6,1,1),(-1.25,.5,1,1),(.6,.62,1,1),(2.6,.55,-1,0),(3.,.62,-1,0),(4.6,.58,1,1),(5.05,.62,1,1),(5.5,.52,1,1),(7.7,.58,1,1),(-5.9,-.58,1,1),(-.3,-.6,-1,0),(6.6,-.58,1,1)):
    x, d, z = puente.punto(u,v,RASANTE)
    giro = RUMBO+(pi/2 if k > 0 else -pi/2)         # to the town, or back
    peregrino(p,x,d,z,giro,cosas.uniform(.36,.42)) if quien else persona(p,x,d,z,giro,cosas.uniform(.34,.4))
for s,o in ((1.6,.55),(4.2,-.58)):
    x, d, a = CARRETERA.en(s,o)
    peregrino(p,x,d,(TABLERO)*(1-float(suave(s/8.)))+(tierra(x,d)+.1)*float(suave(s/8.)),a+pi/2,.4)
for s,o,h in ((3.4,.1,.45),(6.8,-.2,.46),(7.3,.22,.44),(15.2,.05,.46),(26.5,-.2,.45),(27.1,.18,.47)):
    x, d, a = CAMINO.en(s,o)
    peregrino(p,x,d,tierra(x,d)+.06,a+pi/2,h) if s < 7. or s > 20. else persona(p,x,d,tierra(x,d)+.06,a-pi/2,h)
for s,o,h in ((9.2,.05,.6),(12.1,-.19,.6),(12.8,.2,.56),(16.6,.08,.6),(20.,.2,.56),(20.6,-.18,.6),(25.8,.0,.56),(29.4,.1,.55)):
    s = SENDERO.cerca(0.,-68.)[1]-6.+s
    x, d, a = SENDERO.en(s,o)
    peregrino(p,x,d,tierra(x,d)+.05,a-pi/2,h)
p.draw('Peregrinos',0,0,0)
for u,v,m in ((-5.7,-.2,'Lona blanca'),(1.7,.21,'Kayak rojo'),(5.9,-.2,'4a6f8f')):
    x, d, z = puente.punto(u,v,RASANTE-.035)
    saloon('Coche',x,d,z-tyre_offset(.56),.56,RUMBO+(0. if v < 0 else pi),m)
for s,o,m in ((14.,-.2,'e9e4d8'),(19.5,.2,'b5452f')):
    x, d, a = CARRETERA.en(s,o)
    saloon('Coche',x,d,tierra(x,d)+.07-tyre_offset(.58),.58,a+(0. if o < 0 else pi),m)
for i,s in enumerate((CABEZA-17.,CABEZA-11.5,CABEZA-5.6,CABEZA+3.1,CABEZA+6.,CABEZA+7.6,CABEZA+11.4,CABEZA+15.2,HIERRO_S-1.6)):
    x, d, a = SUR.en(float(s),2.32 if i%2 else 2.64)
    saloon('Coche',x,d,alto_(x,d)-tyre_offset(.52),.52,a+(0. if i%2 else pi),('Lona blanca','3c5f86','b5452f','9aa3a6','e2ad55','39424f','Lona blanca','6d8f74','8e2f2a')[i])
x, d, z = HIERRO.punto(7.2,-.2,bajo+sube+.12)
for u,v,m in ((3.4,-.2,'b5452f'),(9.6,.2,'Lona blanca'),(14.9,-.2,'3c5f86')):
    x, d, z = HIERRO.punto(u,v,bajo+sube+.12)
    saloon('Coche',x,d,z-tyre_offset(.5),.5,HIERRO.giro+(0. if v < 0 else pi),m)
paseantes = []
for i in range(30):
    s = cosas.uniform(S0+2.,S1-3.)
    x, d, _ = SUR.en(s,cosas.uniform(1.72,2.02) if i%3 else 2.95)
    paseantes.append((x,d,alto_(x,d),cosas.choice((1,2,2,3))))
for x,d in ((-14.2,.6),(-13.4,1.6),(-15.3,1.7),(-12.9,2.9),(-14.6,3.4),(3.9,13.6),(5.2,15.5),(6.6,18.6)):
    paseantes.append((x,d,calle(x,d),2))
strollers('Paseantes',18,paseantes,ROPA,.3)
strollers('Paseantes',20,[(x,d,tierra(x,d)+(.056 if abs(o-6.2) < .5 else 0.),n) for s,o,n in ((6.,6.1,2),(12.6,3.2,3),(17.5,6.3,2),(22.5,4.4,2),(33.5,6.1,3),(38.4,3.,2),(45.,6.2,2)) for x,d,_ in (NORTE.en(ORIGEN+s,o),)],ROPA,.44)
strollers('Paseantes',19,[(*HIERRO.punto(u,v,bajo+sube+.12),2) for u,v in ((1.7,.4),(5.4,-.4),(12.2,.4))],ROPA,.28)

# The picnic place, benches and a jetty for the canoes
p = city_parts()
for s,o,giro,comen,m in ((NORTE.cerca(8.6,-5.)[1],4.1,.5,4,'Lona roja'),(NORTE.cerca(7.4,-12.)[1],4.3,-.25,3,None),(NORTE.cerca(6.,-17.4)[1],3.6,.7,5,'Lona blanca'),(NORTE.cerca(3.6,-23.)[1],3.9,.2,4,'Lona azul'),(NORTE.cerca(-1.4,-30.)[1],3.7,-.4,4,'Lona roja'),(NORTE.cerca(-7.6,-35.4)[1],3.6,.35,3,None)):
    x, d, _ = NORTE.en(s,o)
    merendero(p,x,d,giro,comen,m)
for s,n in ((9.6,2),(19.4,1),(24.6,0),(33.,2)):
    x, d, a = CAMINO.en(s,-.86)
    banco(p,x,d,tierra(x,d),a-pi,n)                 # the benches look over the river
x, d, a = NORTE.en(NORTE.cerca(6.9,-14.4)[1],.55)
muelle = Marco(p,x,d,AGUA+.17,a-pi)                 # +v leads out over the water
for i in range(6):
    muelle.block(0.,-.08-.2*i,.02+.155*i,.6,.2,.05,'Madera vieja')
for i in range(15):
    muelle.block(0.,.1+.17*i,.0,.62,.155,.035,'Madera')
for v in (.5,1.5,2.5):
    for u in (-.33,.33):
        muelle.vertical(u,v,-.7,.24,.035,'Madera vieja',n=6)
a_, b_, c_ = muelle.punto(.05,1.1,.02)
persona(p,a_,b_,c_,a-pi+.4,.42,'e2ad55')
for u,v,m in ((-.62,1.7,'Kayak azul'),(.66,2.,'Kayak amarillo')):
    x, d, _ = muelle.punto(u,v)
    kayak(p,x,d,a-pi/2+.08*u,m,1.25,False,None,0.)
for i,m in enumerate(('Kayak rojo','Kayak verde','Kayak amarillo')):   # and three more on the grass
    x, d, _ = muelle.punto(-1.2-.42*i,-2.1)
    kayak(p,x,d,a-pi/2+.1*i,m,1.25,False,tierra(x,d)+.05,0.)
for x,d,g,m in ((4.7,-7.6,2.5,'Kayak rojo'),(1.4,-6.2,2.75,'Kayak amarillo'),(-6.9,-7.4,-2.2,'Kayak azul'),(5.3,-11.4,1.9,'Kayak verde'),(-13.2,-24.6,-2.5,'Kayak rojo'),(-8.6,-27.4,-2.6,'Kayak amarillo'),(14.8,15.2,.7,'Kayak azul')):
    kayak(p,x,d,g,m,1.3)
p.draw('Merenderos y canoas',0,0,0)

# --- The vintage ------------------------------------------------------------------------------------------------------
group('19  •  Vendimia')


def guardavinas(p, x, d, giro):
    """A vine keeper's hut, a dome of dry stone."""
    q = Marco(p,x,d,tierra(x,d),giro)
    lathe(q,0.,0.,[(-.2,.86),(.46,.8),(.47,.86),(.54,.86),(.55,.78),(.74,.7),(.93,.55),(1.09,.36),(1.18,.17)],'Mampuesto',24)
    lathe(q,0.,0.,[(1.17,.2),(1.23,.2),(1.3,.07)],'Moldura',10)
    q.block(0.,-.74,.24,.62,.34,.78,'Mampuesto')
    q.block(0.,-.75,.655,.72,.42,.07,'Moldura')
    arch(q,0.,-.918,-.02,.32,.52,.04,'Sombra',4)
    q.block(-.09,-.95,.24,.15,.03,.46,'Puerta')
    q.block(0.,-.945,.53,.44,.05,.07,'Madera vieja')
    farola_ = q.punto(.42,-1.02,.42)
    q.block(.42,-.96,.5,.02,.1,.02,'Hierro')
    lathe(q,.42,-1.,[(.38,.03),(.47,.045)],'Farol',6)
    luces.append((farola_,16.))


def pila(p, x, d, giro, filas=(3,2,1)):
    """A pyramid of oak casks, their heads to the front."""
    q = Marco(p,x,d,tierra(x,d)+.03,giro)
    r, l = .165, .46
    for s in (.1,l-.1):
        q.block(0.,s,.02,filas[0]*2*r+.1,.05,.04,'Madera vieja')
    for j,n in enumerate(filas):
        for i in range(n):
            u, z = (i-(n-1)/2)*2.02*r, .04+r+j*1.76*r
            barrica(Molde(q,lambda a,b,c,u=u,z=z: (u+a,c,z-b)),r,l)


def prensa(p, x, d, giro):
    """A small wooden press with its screw."""
    q = Marco(p,x,d,tierra(x,d)+.03,giro)
    lathe(q,0.,0.,[(0.,.27),(.07,.27),(.075,.24)],'Madera vieja',12)
    lathe(q,0.,0.,[(.07,.165),(.4,.165)],'Uva',14)
    for i in range(16):
        a = tau*i/16
        Marco(q,.185*cos(a),.185*sin(a),0.,a).block(0.,0.,.25,.022,.05,.37,'Madera')
    for z in (.13,.35):
        lathe(q,0.,0.,[(z,.205),(z+.03,.205)],'Hierro',16)
    for s in (-1,1):
        q.block(s*.25,0.,.36,.06,.07,.7,'Madera vieja')
    q.block(0.,0.,.7,.62,.1,.1,'Madera vieja')
    q.vertical(0.,0.,.4,.86,.024,'Hierro',n=8)
    q.tube((-.22,.06,.84),(.22,-.06,.84),.018,'Madera',n=5)
    lathe(q,0.,0.,[(.4,.15),(.45,.15)],'Madera',12)


def carga(q):
    """A basket carried in front of the chest."""
    cesta(Marco(q,0.,.24,.46),0.,0.,.2)


p = city_parts()
X, D = COSECHA
pila(p,X+.95,D+.75,.1)
prensa(p,X-.75,D+1.25,.25)
for dx,dd in ((-.85,-.75),(-1.42,-.2),(1.75,-.95)):           # casks that serve as tables
    q = Marco(p,X+dx,D+dd,tierra(X+dx,D+dd)+.03,0.,1.12)
    barrica(q)
    if dx > 1. or dx < -1.:
        cesta(q,0.,0.,.14,.42)
        continue
    q.block(0.,0.,.435,.5,.34,.022,'Madera')
    botella(q,-.1,.03,.446,.16)
    for u,v in ((.04,-.08),(.14,.05),(-.17,-.09)):
        copa(q,u,v,.446,.09)
    q.block(.0,.1,.462,.13,.07,.03,'eecb6f')
for u,v,r in ((.05,-1.15,.17),(.5,-.98,.19),(.95,-1.25,.17),(-.25,-.35,.16),(1.3,-.45,.18),(.2,.35,.17),(-1.9,-1.05,.17),(2.05,-.1,.15)):
    x, d = X+u, D+v
    cesta(Marco(p,x,d,tierra(x,d)+.03,cosas.uniform(0.,3.)),0.,0.,r)
for dx,dd,g,ropa,sombra_,trae in ((-1.3,-1.1,-1.1,'c94b3a','d8b878',None),(-.4,-1.15,.5,'f1e6d2',None,None),(-.45,-.35,2.6,'3f6a8f','e6d3a2',None),(.45,-.35,-2.8,'e2ad55','d8b878',carga),(1.75,.35,2.2,'5e7f63','d8b878',carga)):
    x, d = X+dx, D+dd
    persona(p,x,d,tierra(x,d)+.03,g,.58,ropa,.06,None,sombra_,False,trae)
guardavinas(p,*CHOZO,.12)
for dx,dd,g in ((.95,-1.25,2.5),(-1.2,-.85,-.6)):
    x, d = CHOZO[0]+dx, CHOZO[1]+dd
    cesta(Marco(p,x,d,tierra(x,d)+.03),0.,0.,.17)
    persona(p,x+.32,d+.1,tierra(x+.32,d+.1)+.03,g,.58,cosas.choice(ROPA),.05,None,'d8b878',False,None)
for s,o in ((26.,9.8),(33.5,11.55),(29.,13.3),(36.,15.),(41.,11.55),(43.,16.7),(39.5,20.2),(47.,18.5),(50.,13.3),(34.5,21.9)):    # pickers between the rows
    x, d, a = NORTE.en(NORTE.largo-88.+s,o)
    if abs(SENDERO.cerca(x,d)[0]) > 1.5 and vista(x,d,-1.) and labrado(x,d,.4) and not any(hypot((x-a_)/r,(d-b_)/q) < 1.1 for a_,b_,r,q in CLAROS):
        z = tierra(x,d)+.03
        persona(p,x,d,z,a+cosas.uniform(-.5,.5),.57,cosas.choice(ROPA),.05,None,cosas.choice(('d8b878','e6d3a2','c94b3a')))
        cesta(Marco(p,x+.36,d-.1,z),0.,0.,.16)
q = Marco(p,-.95,-56.6,tierra(-.95,-56.6),-.2)      # a waymark with an arrow and the shell
rings(q,[recta(.13,.09,-.1),recta(.12,.085,.5),recta(.1,.07,.56)],'Moldura')
panel(q,-.075,.075,.31,.46,-.092,'2f5f9f')
q.face([(-.05,-.097,.385),(.0,-.097,.345),(.05,-.097,.385),(.03,-.097,.42),(0.,-.097,.435),(-.03,-.097,.42)],'f6c945')
q.face([(-.06,-.095,.17),(.02,-.095,.17),(.02,-.095,.14),(.07,-.095,.19),(.02,-.095,.24),(.02,-.095,.21),(-.06,-.095,.21)],'f6c945')
p.draw('Vendimia',0,0,0)
X, D = COSECHA
luces.append(((X-.6,D-.95,tierra(X,D)+1.1),20.))
luces.append(((X+1.2,D-.5,tierra(X,D)+1.3),18.))


def tractor(p, x, d, giro, k=1.):
    """A small red tractor with a trailer full of grapes. It drives along +u."""
    z = tierra(x,d)+.035
    q = Marco(p,x,d,z,giro,k)
    q.block(.29,0.,.29,.44,.2,.18,'Kayak rojo')
    q.block(.515,0.,.28,.02,.17,.13,'Hierro')
    q.block(0.,0.,.2,.62,.16,.1,'Hierro')
    q.tube((.36,.05,.37),(.36,.05,.58),.014,'Hierro',n=6)
    q.block(-.2,0.,.35,.17,.18,.04,'Goma')
    q.block(-.29,0.,.43,.03,.18,.15,'Goma')
    q.tube((.06,0.,.36),(.0,0.,.46),.01,'Hierro',n=4)
    lathe(q,-.005,0.,[(.455,.07),(.47,.07)],'Goma',10)
    ruedas = [(-.14,.21,.12),(.4,.125,.09)]
    for u,r,b in ruedas+[(-1.15,.13,.07)]:
        for s in (-1,1):
            o = .3 if u < -1. else .13
            q.tube((u,s*o,r),(u,s*(o+b),r),r,'Goma',n=16)
            q.tube((u,s*(o+.01),r),(u,s*(o+b+.008),r),.55*r,'Lona amarilla' if u > -1. else 'Lona blanca',n=12)
    for s in (-1,1):
        q.block(-.14,s*.2,.44,.36,.13,.025,'Kayak rojo')
        q.block(.03,s*.2,.36,.03,.13,.17,'Kayak rojo')
    a, b, c = q.punto(-.19,0.,.375)
    sentado(p,a,b,c,giro-pi/2,.44*k,'3f6a8f','d8b878')
    q.tube((-.3,0.,.2),(-.68,0.,.22),.02,'Hierro',n=5)
    q.block(-1.12,0.,.27,.92,.56,.04,'Madera vieja')
    for s in (-1,1):
        q.block(-1.12,s*.27,.39,.92,.03,.22,'Lona verde')
        q.block(-1.12+s*.45,0.,.39,.03,.5,.22,'Lona verde')
    n, m = 8, 5
    alto = [[.46+.09*sin(pi*(i+.3)/n)*sin(pi*(j+.3)/m)+cosas.uniform(-.015,.02) for j in range(m+1)] for i in range(n+1)]
    pt = lambda i, j: (-1.555+.87*i/n,-.255+.51*j/m,alto[i][j])
    for i in range(n):
        for j in range(m):
            q.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],cosas.choice(('Uva','Uva','Uva clara')))


p = city_parts()
x, d = 9.9, -44.9
tractor(p,x,d,NORTE.en(NORTE.cerca(x,d)[1])[2]+pi,1.12)
p.draw('Tractor',0,0,0)

# --- The winery on the edge of the vineyard ---------------------------------------------------------------------------
group('20  •  Bodega')


def bodega(p, x, d, giro):
    """A low house of rubble with a tiled roof, a porch under a vine and casks beside the gate."""
    q = Marco(p,x,d,tierra(x,d)+.04,giro)
    rings(q,[recta(1.75,1.1,-.4),recta(1.75,1.1,1.25)],'Mampuesto',caps=False)
    dos_aguas(q,2.2,3.5,1.25,.52,'Teja vieja','Mampuesto',.16,pi/2)
    rings(q,[recta(.75,.7,-.4,-2.45,.2),recta(.75,.7,.95,-2.45,.2)],'Revoco blanco',caps=False)
    dos_aguas(q,1.4,1.5,.95,.34,'Teja tostada','Revoco blanco',.12,pi/2,-2.45,.2)
    for s in (-1,1):                                # quoins
        for i in range(6):
            q.block(s*1.7,-1.1,.12+.2*i,.2 if i%2 else .13,.05,.13,'Moldura')
    f = Marco(q)
    arch(f,-.55,-1.112,-.03,.86,.98,.4,'Moldura',10)
    arch(f,-.55,-1.12,-.03,.7,.88,.33,'Puerta',10)
    panel(f,-.56,-.54,0.,.85,-1.127,'Hierro')
    for u in (.55,1.2):
        ventana(f,u,-1.1,.45,.3,.34,'Moldura',2,'Ventana')
        balcon(f,u,-1.1,.44,.42,.12,.08)
    ventana(f,-2.7,-.5,.3,.24,.3,'Recercado',2,'Ventana')
    arch(f,-2.2,-.512,-.03,.3,.56,.1,'Puerta',5)
    chimenea(q,1.1,.3,1.35,1.98,.2)
    for u in (.15,.95,1.75):                        # the porch
        q.vertical(u,-1.95,-.05,.92,.03,'Madera vieja',n=6)
    viga(q,[(.05,-1.95,.92),(1.85,-1.95,.92)],.06,.06,'Madera vieja')
    for i in range(7):
        viga(q,[(.12+.28*i,-2.12,.97),(.12+.28*i,-1.1,1.04)],.04,.04,'Madera')
    for i,(u,v) in enumerate(((-1.25,-1.42),(-1.6,-1.5))):
        barrica(Marco(q,u,v,0.),.16,.44)
    for u,v,g in ((.62,-1.62,.1),(1.42,-1.6,-.15)):
        a, b, c = q.punto(u,v)
        t = Marco(q,u,v,0.,g)
        t.vertical(0.,0.,0.,.25,.02,'Hierro',n=6)
        lathe(t,0.,0.,[(.25,.2),(.272,.2)],'Lona blanca',14)
        botella(t,.05,.02,.272)
        copa(t,-.07,.05,.272)
        copa(t,.0,-.09,.272)
        for e in (0.,2.2,4.1):
            t.block(.33*cos(e),.33*sin(e),.08,.13,.13,.16,'Madera')
            a, b, c = t.punto(.33*cos(e),.33*sin(e),.165)
            sentado(p,a,b,c,t.giro+e+pi/2,.42)
    for i in range(11):                             # a string of bulbs
        t = i/10
        lathe(q,.15+1.6*t,-2.03,[(.8-.1*sin(pi*t),.012),(.82-.1*sin(pi*t),.022),(.845-.1*sin(pi*t),.01)],'Bombilla',6)
    luces.append((q.punto(.95,-1.75,.8),24.))
    luces.append((q.punto(-.55,-1.5,1.),14.))
    return q


p = city_parts()
casona = bodega(p,*BODEGA,.32)
p.draw('Bodega',0,0,0)
for i in range(26):                                 # vine leaves over the porch
    x, d, z = casona.punto(vivo.uniform(.05,1.9),vivo.uniform(-2.15,-1.2),1.07)
    ramo(xyz(x,d,z),.2,.1,(0,2,3,10,15) if i%3 else VID_ROJA,7,.9)
for u,v,h in ((-3.7,.6,1.9),(2.5,1.5,2.4),(-1.6,1.9,2.1),(.6,2.,1.7)):
    x, d, _ = casona.punto(u,v)
    arbol(x,d,tierra(x,d),h,SIEMPRE if u < -3. else FRESNO if u > 1. else ROBLE,1.,22,11)
for u,v in ((2.15,-.9),(2.3,-.2),(-3.4,-.6),(-1.,-1.5)):
    x, d, _ = casona.punto(u,v)
    mata(x,d,tierra(x,d),.5,PLATANO,8)
    for _ in range(9):
        florecilla(x+vivo.uniform(-.25,.25),d+vivo.uniform(-.3,.05),tierra(x,d)+vivo.uniform(.2,.38),vivo.choice((1,2,2)),.05)
plantado('bodega')

# --- The gravel island, the weir and the birds ------------------------------------------------------------------------
group('09  •  Ebro')
ISLA, EJE, IA, IB = (-1.7,-14.2), radians(60.), 4.3, 1.5


def lejos_isla(x, d):
    """1 on the edge of the gravel island, 0 in its middle."""
    u, v = (x-ISLA[0])*cos(EJE)+(d-ISLA[1])*sin(EJE), (d-ISLA[1])*cos(EJE)-(x-ISLA[0])*sin(EJE)
    return np.hypot(u/IA,(v-.35*np.sin(.7*u))/(IB*(1.+.18*np.sin(1.3*u+1.))))


malla('Fine shingle',np.arange(-9.,6.,.24),np.arange(-21.,-7.,.24),lambda x,d: AGUA-.24+.44*suave((1.22-lejos_isla(x,d))/.9)+.03*bd._fractal(np.asarray(x)*1.3,np.asarray(d)*1.3,8),lambda x,d: lejos_isla(x,d) < 1.3,'Guijarros')
isla = lambda x, d: float(AGUA-.24+.44*suave((1.22-lejos_isla(x,d))/.9))
for i in range(64):
    a, r = 2.4*i, sqrt((i+.5)/64)*.82
    u, v = IA*r*cos(a), IB*r*sin(a)
    x, d = ISLA[0]+u*cos(EJE)-v*sin(EJE), ISLA[1]+u*sin(EJE)+v*cos(EJE)
    z = isla(x,d)
    if i%16 == 3:
        mata(x,d,z,vivo.uniform(.7,1.),SAUCE,10,1.15)
    elif i%3 == 0:
        carrizo(x,d,z,vivo.uniform(.4,.62))
    else:
        junco(x,d,z,vivo.uniform(.16,.34),13,(2,3,4,21,22,24))
p = city_parts()
for u,v,g in ((2.7,-1.05,2.6),(-3.1,-.75,-.4),(-3.6,.35,.7)):
    x, d = ISLA[0]+u*cos(EJE)-v*sin(EJE), ISLA[1]+u*sin(EJE)+v*cos(EJE)
    ciguena(p,x,d,max(isla(x,d),AGUA-.03),1.05,g)
ciguena(p,*NORTE.en(NORTE.cerca(1.2,-26.4)[1],2.7)[:2],tierra(*NORTE.en(NORTE.cerca(1.2,-26.4)[1],2.7)[:2]),1.,2.4)
for i in range(108):                                # the weir: worn stones along its crest and foot
    s = AZUD.largo*(i+.5)/108
    o = cosas.choice((.06,-.1,-.62,-.75))+cosas.uniform(-.08,.08)
    x, d, _ = AZUD.en(s,o)
    if SUR.cerca(x,d)[0] < .4 and NORTE.cerca(x,d)[0] < .4:
        piedra(p,x,d,float(nivel(x,d))-(.05 if o > -.3 else .02),cosas.uniform(.09,.19))
for _ in range(70):                                 # the revetment of the town
    x, d, _ = SUR.en(cosas.uniform(8.,SUR.largo-10.),cosas.uniform(-.1,.72))
    if vista(x,d,1.):
        o = SUR.cerca(x,d)[0]
        piedra(p,x,d,float(np.interp(o,(-.5,0.,.35,.75),(-1.45,-1.04,-.7,-.25)))+float(valle(d)),cosas.uniform(.07,.15))
for i in range(46):                                 # and boulders along our shore and round the island
    if i%2:
        x, d, _ = NORTE.en(cosas.uniform(12.,NORTE.largo-14.),cosas.uniform(-.25,.45))
        z = float(nivel(x,d))+.02
    else:
        a = cosas.uniform(0.,tau)
        u, v = 1.02*IA*cos(a), 1.02*IB*sin(a)
        x, d = ISLA[0]+u*cos(EJE)-v*sin(EJE), ISLA[1]+u*sin(EJE)+v*cos(EJE)
        z = AGUA-.02
    if vista(x,d,1.):
        piedra(p,x,d,z,cosas.uniform(.07,.16))
p.draw('Piedras del río',0,0,0)
plantado('isla')

# --- The country behind -----------------------------------------------------------------------------------------------
group('30  •  Rioja y sierras')
PIE = HORIZONTE-.022
bd.mountains('Cebollera',[(-40,1.8),(-26,2.2),(-20,2.8),(-16,2.3),(-12.5,2.95),(-9.6,2.6),(-7.6,1.75),(-6.2,1.05),(-5.3,.9),(-4.3,1.05),(-3.2,1.5),(-2.2,1.45),(-.5,2.),(1.2,1.55),(3.2,1.35),(5.3,1.),(7.,1.45),(9.,2.2),(11.,2.65),(14.,3.2),(18.,3.5),(22.,2.9),(28.,2.4),(40.,1.8)],
             d=214.,foot=PIE-.001,haze=.66,sky=.36,rugged=.5,seed=4,detail=.6,rock=('7f8db0','5a6a92'),cover=('52688a','6a7ea0'))
bd.mountains('Cameros',[(-40,1.1),(-26,1.4),(-22,1.95),(-18,1.4),(-14.4,2.),(-11.4,1.25),(-9.,1.5),(-7.2,.95),(-5.3,.6),(-3.6,.9),(-1.6,1.2),(.4,.8),(2.4,.95),(5.3,.55),(7.6,1.),(10.,1.55),(12.6,2.1),(16.,2.45),(19.5,2.),(24.,1.5),(40.,1.1)],
             d=190.,foot=PIE,haze=.44,sky=.2,rugged=.55,seed=7,detail=.7,rock=('70799a','4a567a'),cover=('3f5675','546c8c'))
bd.mountains('Moncalvillo',[(-40,.6),(-26,.85),(-22,1.),(-18.5,1.3),(-16,.75),(-12.5,1.15),(-9.4,.7),(-7.,.8),(-4.6,.4),(-2.4,.65),(-.6,.35),(1.8,.55),(4.,.35),(6.4,.4),(9.,.8),(12.,1.2),(15.5,1.5),(18.5,1.2),(23.,.8),(40.,.6)],
             d=166.,foot=PIE+.001,haze=.22,sky=.1,rugged=.6,seed=9,detail=.75,rock=('6f6f80','4b4d60'),cover=('43565f','5d7069'))
iglesia = bd.church                                 # the villages of the plain get square towers under tiled caps
bd.church = lambda h, **_: iglesia(h,wall='cream',roof='redtile',cap='redtile',head='pyramid',storeys=3)
campo = bd.plain('Viñedos',618,near=74.,far=142.,level=ciudad.ground(0.,74.)-.15,top=PIE,haze=(.24,.4),villages=.05,paint=1.,crops=('8f8a4f','b5764a','a3904f','c4845a','7d8348','b9a062'))
bd.church = iglesia


def barrio(x, d):
    """Which part of the town stands where."""
    r = ciudad.rng.random()
    if d < 34.:
        return 'old' if x > -20. or r < .4 else 'quarter'
    if d < 52.:
        return 'quarter' if r < .82 else 'park' if r < .9 else 'estate'
    if d < 68.:
        return 'estate' if r < .3 else 'quarter' if r < .82 else 'park'
    return 'estate' if r < .1 else 'quarter' if r < .4 else 'industry' if r < .5 else 'field' if r < .88 else 'park'


x, d = -16.6, 47.                                    # the railway station, inland on the left, under a dome of grass
ciudad.reserve(x,d,9.6,8.4,-.12)
p = city_parts()
p.block(0.,0.,-.35,9.2,8.,.8,'Hierba')
p.block(0.,-2.55,.056,9.2,.7,.012,'Camino')
p.block(0.,-3.3,.056,.8,1.4,.012,'Camino')
lathe(p,0.,.7,[(0.,3.75),(.42,3.7),(.9,3.25),(1.35,2.45),(1.66,1.45),(1.78,.5)],'Prado',36,stretch=.62)
for i in range(11):                                 # skylights in three arcs
    a, r = pi*(1.08+.084*i), (2.9,2.1)[i%2]
    lathe(p,r*cos(a),.7+.62*r*sin(a),[((1.02,1.44)[i%2],.2),((1.16,1.58)[i%2],.17),((1.21,1.63)[i%2],.05)],'opal',9)
p.block(0.,-1.75,.36,3.4,.5,.62,'smoke')
for i in range(12):
    p.block(-1.6+3.2*i/11,-2.01,.36,.05,.03,.62,'Lacado blanco')
p.block(0.,-1.95,.72,4.2,1.3,.09,'Lacado blanco')
for u in (-1.8,-.6,.6,1.8):
    p.vertical(u,-2.5,.05,.68,.04,'Lacado blanco',n=6)
for u,v,h in ((-4.,-3.1,1.2),(-3.1,-1.7,1.),(3.9,-3.,1.3),(3.2,-1.6,1.),(-4.1,2.6,1.2),(4.,2.7,1.3),(1.9,-3.3,.9),(-1.9,-3.4,.9)):
    p.vertical(u,v,0.,.5*h,.05,'Bark',n=5)
    lathe(p,u,v,[(.32*h,.14*h),(.5*h,.34*h),(.75*h,.36*h),(.95*h,.22*h),(1.02*h,.05*h)],'Hoja 487234',9,vivo.random())
bd.put(p,'Estación',x,d,calle(x,d),-.12,haze=.15)
ciudad.fill(kinds=barrio,where=lambda x,d: SUR.cerca(x,d)[0] > 3. and not bool(CASCO(np.float64(x),np.float64(d))),fit=True,walls=('d9a273','c98660','e6cca0','efe0c4','d2ab7c','bd7452','e2b98a'),roofs=('b5694a','c07a55','a65d41','c58a66','9f5a42'),
            roof=('hip','flat','hip','flat'),rise=.17,leafy=1.1,lamps=5,lit=.3,cypress=.05,pines=.06)
ciudad.stats()

# --- The river --------------------------------------------------------------------------------------------------------
group('09  •  Ebro')


def espuma(x, d):
    """Where the water is white: behind the boats, at the weir and round the piers."""
    f = np.zeros_like(x)
    for X,D,a,l,b,fuerza in ESTELAS:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        tras = np.maximum(e-l,0.)
        proa = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1+.4*l))*(e > 0)
        popa = .9*np.exp(-(t/(.7*b+.05*tras))**2)*np.exp(-tras/(1.2+.4*l))*(e > .97*l)
        f = np.maximum(f,.75*fuerza*np.maximum(proa,popa))
    o, _ = AZUD.cerca(x,d)
    f = np.maximum(f,np.where(o > -.05,np.exp(-((o+.05)/.1)**2),.93*np.exp(np.minimum(o+.62,0.)/.62)))
    for i in range(1,OJOS):
        X, D, _ = puente.punto((i-OJOS/2)*modulo,-MEDIO,0.)
        f = np.maximum(f,.5*np.exp(-((np.hypot(x-X,d-D)-.34)/.12)**2))
    return f


w = bd._Graph(material('Fjord'))
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampa.elements[0].color, rampa.elements[1].color = color('28583f'),color('76a777')
w.bs.inputs['Roughness'].default_value = .1
dato = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',dato('Orilla'),.5),w.bs.inputs['Base Color'].links[0].from_socket,color('9da06e')))
blanco = w.math('MULTIPLY_ADD',dato('Espuma'),1.35,w.math('SUBTRACT',w.node('MapRange',w.noise(3.2,2.6),.3,.62).outputs[0],.95))
blanco = w.math('MINIMUM',w.math('DIVIDE',blanco,.36,clamp=True),w.math('MULTIPLY',dato('Espuma'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',blanco,w.bs.outputs[0],w.node('BsdfDiffuse',color('e9f0e8')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
rio = malla('Ebro',np.arange(-50.,50.,.42),np.arange(-70.,64.,.42),lambda x,d: nivel(x,d)+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d),
            lambda x,d: (SUR.cerca(x,d)[0] < .6)&(NORTE.cerca(x,d)[0] < .6)&vista(x,d,4.),'Fjord')
co = np.empty(3*len(rio.data.vertices),np.float32)
rio.data.vertices.foreach_get('co',co)
co, ex, ey = co.reshape(-1,3), xyz(1.,0.,0.)-xyz(0.,0.,0.), xyz(0.,1.,0.)-xyz(0.,0.,0.)
x, d = (co[:,0]*e.x+co[:,1]*e.y for e in (ex,ey))
orilla = np.exp(-np.minimum(np.maximum(0.,-SUR.cerca(x,d)[0]),np.maximum(0.,-NORTE.cerca(x,d)[0]))/.7)
orilla = np.maximum(orilla,np.exp(-IB*np.maximum(0.,lejos_isla(x,d)-1.)/.45))
for nombre,valor in (('Espuma',espuma(x,d)),('Orilla',orilla)):
    rio.data.attributes.new(nombre,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(valor,np.float32))
for (x,d,z),watt,*tono in luces:
    foco = lamp('Farola',xyz(x,d,z),watt,.12,*(tono or ('ffbe78',)))
    foco.visible_glossy = not tono                  # the river shows the lanterns, not the floodlights
