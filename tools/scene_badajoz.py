"""Badajoz. The Puente de Palmas leads over the Guadiana to the town gate with its two round towers.

The camera looks along a bearing of 140 degrees, south-east: x points to 230, d to 140. From left to right, as on the map, stand the Alcazaba on
its hill (104 degrees, moved in from beyond the edge), the watchtower of Espantaperros (113), the cathedral (131), the bridge (140) and, at its far
end, the Puerta de Palmas (142). The river runs from left to right, so the arches show their downstream side. The evening sun belongs in the west,
on the right, and lights that side.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

caida, MIRA = radians(10.), 3.6
aim_camera(xyz(0.,-focus*cos(caida),MIRA+focus*sin(caida)),10.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,MIRA))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

lente = bd.Lens()
AGUA, HORIZONTE = -1.75, .443                       # the level of the river, and the row of the frame where the town ends

# --- Materials --------------------------------------------------------------------------------------------------------


def mancha(g, escala, de, hasta, fuerza=1.):
    """Clouds of noise between nothing and fuerza."""
    return g.node('MapRange',g.noise(1.,4.,escala),de,hasta,0.,fuerza).outputs[0]


def revoco(nombre, tono, sombra, viejo='b59a78'):
    """Limewash: clouded, with streaks of rain."""
    g = bd._Graph(surface(nombre,tono,.88,texture=(sombra,(1.7,1.7,2.3),.01)))
    base = g.bs.inputs['Base Color']
    ton = g.blend(mancha(g,(1.3,1.3,1.6),.55,.8,.26),base.links[0].from_socket,color(viejo))
    g.set(base,g.blend(mancha(g,(3.8,3.8,.45),.6,.8,.18),ton,color('8f7c68')))


def sillares(nombre, tono, sombra, claro, oscuro, b=.3, h=.13, junta='d9c7a4', escorre=.26, giro=0.):
    """Ashlar in many shades of one stone, darker where the rain runs down. giro turns the courses to a wall at that bearing."""
    g = bd._Graph(surface(nombre,tono,.88,texture=(sombra,(1.4,1.6,.9),.018)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    lugar = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    piedra = g.node('TexBrick',lugar,color(claro),color(oscuro),color('fff6e6'),1.,.008,.5,-.05,b,h)
    base = g.bs.inputs['Base Color']
    ton = g.blend(.55,base.links[0].from_socket,piedra.outputs[0],'MULTIPLY')
    ton = g.blend(g.math('MULTIPLY',piedra.outputs[1],.2),ton,color(junta))
    g.set(base,g.blend(mancha(g,(3.4,3.4,.4),.57,.8,escorre),ton,color('6d5f50')))


def tapial(nombre, tono, sombra, claro, oscuro, alto=.24):
    """Rammed earth: broad lifts one above the other, worn into each other, with the rows of holes left by the shuttering."""
    g = bd._Graph(surface(nombre,tono,.95,texture=(sombra,(1.9,1.9,2.6),.04)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    onda = g.math('ADD',q[2],g.math('MULTIPLY',g.noise(.9,2.),.12))
    lugar = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),onda).outputs[0]
    capa = g.node('TexBrick',lugar,color(claro),color(oscuro),color('8d6b48'),1.,.02,1.,-.1,1.5,alto)
    base = g.bs.inputs['Base Color']
    ton = g.blend(.6,base.links[0].from_socket,capa.outputs[0],'MULTIPLY')
    ton = g.blend(mancha(g,(.8,.8,1.1),.5,.78,.5),ton,color('e3c08e'))
    g.set(base,g.blend(mancha(g,(3.,3.,.5),.56,.8,.4),ton,color('7c5b3e')))


for n,a,b in (('blanco','f8f2e4','e2d8c6'), ('cal','fbf7ee','e8dfd0'), ('ocre','e6b870','c79450'), ('albero','eccb8b','d1a866'), ('crema','f1e0bf','d9c196'), ('rosa','e8bfa2','cc9a7c'), ('gris','dcd4c6','beb3a2')):
    revoco('Revoco '+n,a,b)
sillares('Granito','dccfb6','b0a086','fffaf0','d6c8ae',.34,.13,'c9bba0',.3)
sillares('Sillar claro','e8d7b5','c4ad84','fffaf0','dccaa6',.38,.15,'d2bf99',.24)
sillares('Mampuesto','cdbd9f','9d8b6d','fff4e0','c4b190',.24,.11,'b3a283',.34)
sillares('Piedra catedral','dcc59c','b29a70','fff6e4','d4bd92',.26,.11)
tapial('Tapial','c9a677','9c7a53','fff5e4','dcc4a0')
tapial('Tapial claro','d8b98b','ae8d62','fff5e4','e0c8a4')
for n,a,b in (('Moldura','f4e9d0','d8c5a0'), ('Dovela','e9dcc0','c8b592'), ('Dovela oscura','bda984','9a8661'), ('Recercado','f3e8d2','d8c8aa'), ('Zócalo','c4b496','9b8a6b'), ('Asfalto','8f8b86','75716c'), ('Albero','e2bd80','c39a5c'),
              ('Madera','a5764a','7a5230'), ('Madera vieja','8d7355','69533c'), ('Arena','dcc79d','b79f75'), ('Ladrillo','c07c58','99583c')):
    surface(n,a,.86,texture=(b,(2.2,2.4,2.8),.012))
for n,a,b in (('Prado','a0ad56','7c8e3f'), ('Ladera','a2a75a','7b8a45')):
    g = bd._Graph(surface(n,a,.94,texture=(b,(1.5,1.5,1.5),.05)))
    ton = g.blend(mancha(g,(.42,.42,.42),.5,.74,.55),g.bs.inputs['Base Color'].links[0].from_socket,color('d0bd74'))      # patches the sun has bleached
    g.set(g.bs.inputs['Base Color'],g.blend(mancha(g,(.27,.27,.27),.52,.72,.5),ton,color('748c42')))
city_paving(surface('Losas','d8c8ab',.84,texture=('b7a587',(1.9,1.9,2.3),.01)),.46,.3,.35)
city_paving(surface('Adoquín','c7b697',.86,texture=('9f8d70',(3.,3.,3.),.012)),.17,.13,.18)
surface('Baldosa','cf9a78',.84,texture=('ab7757',(2.4,2.4,2.4),.01))
for n,a,b in (('Corteza','85745e','574a3a'), ('Corteza pino','9d7050','6b4a35'), ('Corteza palma','957b58','65513a')):
    surface(n,a,.95,texture=(b,(4.,4.,1.2),.012))
TEJAS = ('Teja','Teja clara','Teja vieja','Teja tostada')
for n,a,b in zip(TEJAS,('c07a55','d09a6c','a87c60','b56c49'),('8d4c33','9d6a42','7c5540','83472f')):
    city_pantiles(n,a,b,rib=.12,course=.08)
for n,a,rudo,metal in (('Hierro','343a3d',.45,.35), ('Sombra','2f2a28',.95,0.), ('Lacado blanco','faf6ec',.4,.02), ('Puerta','6e4a30',.6,0.), ('Lona roja','c94b3a',.7,0.), ('Lona blanca','fbf5e8',.7,0.),
                       ('Lona verde','5a8c69',.7,0.), ('Lona azul','4c7ba4',.7,0.), ('Lona amarilla','eec155',.7,0.), ('Piel','d6a07b',.7,0.), ('Goma','26282b',.8,0.), ('Pluma','fbfaf5',.6,0.), ('Garza','a9b3bd',.6,0.),
                       ('Paja','e2c98f',.8,0.), ('Casco verde','4f8a6b',.5,.02), ('Casco azul','3f76a6',.5,.02), ('Casco rojo','c4503d',.5,.02), ('Casco blanco','f3eee0',.5,.02)):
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


for n,a,b,k in (('Granito',-1.7,.4,1.), ('Sillar claro',0.,7.,1.25), ('Moldura',0.,7.,1.05), ('Piedra catedral',0.,5.,1.2), ('Tapial',1.,5.,1.25), ('Tapial claro',1.,5.,1.25)):
    iluminar(n,a,b,k)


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
CRISTALES = ('cool','smoke','Ventana','cool','smoke','Ventana','smoke','cool','smoke','Ventana')
ROPA = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
PELO = ('49342a','322a23','c9a279','dcc08a')
luces, focos = [], []                              # lamps (place, watts, tone) and floodlights (place, target, watts)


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


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linea:
    """A smooth line through (x, d) points, or a broken one without paso. Offsets count to its left."""
    def __init__(self, puntos, paso=.4):
        if paso:
            via = np.array(bd._walk(puntos,paso))
        else:
            q = np.array(puntos,float)
            t = np.diff(q,axis=0)
            via = np.hstack([q,np.vstack([t,t[-1:]])/np.hypot(*np.vstack([t,t[-1:]]).T)[:,None]])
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


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Guadiana')
# The shores, the town's down the river and ours up the river. The land lies on the left of both.
SUR = Linea([(-62.,24.),(-46.,24.6),(-34.,23.6),(-26.,22.),(-19.,20.6),(-12.,20.8),(-6.,20.7),(-1.,20.1),(3.,19.5),(8.,18.9),(13.,18.6),(18.,19.6),(24.,20.6),(31.,20.),(42.,18.),(62.,16.)])
NORTE = Linea([(62.,-55.),(44.,-52.6),(31.,-50.6),(22.,-49.8),(14.,-49.6),(7.,-50.),(1.,-49.4),(-4.,-48.2),(-9.,-46.8),(-13.6,-44.6),(-18.,-41.2),(-24.,-37.8),(-34.,-34.6),(-62.,-30.)])
CERCA, LEJOS = (-10.6,-52.), (2.1,19.)              # the two ends of the bridge
LARGO, RUMBO = hypot(LEJOS[0]-CERCA[0],LEJOS[1]-CERCA[1]), atan2(LEJOS[1]-CERCA[1],LEJOS[0]-CERCA[0])
D0, D1, DP = (SUR.cerca(x,19.4)[1] for x in (-5.4,11.6,2.2))      # the quay wall begins and ends here, and the bridge meets it
FRENTE = Linea([(-10.4,28.2),(-6.4,27.2),(-2.6,28.6),(2.4,30.),(7.,28.6),(10.6,26.6),(16.,25.9),(23.,27.2),(30.,27.4),(46.,25.8)])     # the first houses
ciudad = bd.City('Badajoz',1003,near=26.,start=22.,far=92.,top=HORIZONTE,level=0.,turn=-.2,shrink=.42,cell=(8.4,7.),storey=.5,pitch=.38,street=.5,haze=(.04,.42),paint=70.)
_d = np.linspace(-120.,130.,800)
_r, _c = np.array([lente.reach(float(d)) for d in _d]), np.array([ciudad.base(float(d)) for d in _d])
base = lambda d: np.interp(d,_d,_c)                 # the town's ground sinks away towards the horizon
vista = lambda x, d, mas=3.: np.abs(x) < np.interp(d,_d,_r)+mas
ruido = lambda x, d, f, semilla: bd._fractal(np.asarray(x,float)*f,np.asarray(d,float)*f,semilla)


def cerro(x, d):
    """The hill of the Alcazaba, a plateau with a steep brow over the river."""
    r = (np.abs((x+25.)/16.6)**2.6+np.abs((d-39.)/11.)**2.6)**(1/2.6)
    return 2.7*suave((1.24-r)/.62)+.16*ruido(x,d,.3,4)*suave((1.2-r)/.3)


def suelo(x, d):
    """The ground on the side of the town, level behind the quay wall and a green slope elsewhere."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s, c = SUR.cerca(x,d)
    ancho = np.where((c > D0)&(c < D1),.3,2.7)
    z = base(d)+cerro(x,d)+(AGUA+.02)*(1-suave(s/ancho))-.5*suave(-s/1.4)
    return float(z) if z.ndim == 0 else z


local = lambda u, v: (CERCA[0]+u*cos(RUMBO)-v*sin(RUMBO),CERCA[1]+u*sin(RUMBO)+v*cos(RUMBO))      # along the bridge and to its left
FUERTE = [(2.4,-8.9),(-7.4,-4.9),(-5.5,-2.7),(-4.2,-2.4),(-4.2,-.95)]      # the hornwork: branch, salient, flank and half of the curtain
CERCO = Linea([local(u,v) for u,v in (*FUERTE,*((u,-v) for u,v in FUERTE[::-1]))],None)


def dentro(x, d):
    """1 inside the old bridgehead and on the ramp that leads up to its gate, 0 outside."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    a, b = CERCO.p, np.roll(CERCO.p,-1,axis=0)
    cruza = sum(((f > d) != (h > d))&(x < (g-e)*(d-f)/(h-f+1e-9)+e) for (e,f),(g,h) in zip(a,b))%2 == 1
    lejos = np.abs(CERCO.cerca(x,d)[0])
    u, v = (x-CERCA[0])*cos(RUMBO)+(d-CERCA[1])*sin(RUMBO), (d-CERCA[1])*cos(RUMBO)-(x-CERCA[0])*sin(RUMBO)
    fuerte = suave((.2+np.where(cruza,lejos,-lejos))/.6)*suave((1.8-u)/1.6)*(u < 1.8)
    return np.maximum(fuerte,suave((u+9.)/5.)*suave((2.1-np.abs(v))/1.1)*(u < -3.7))


def ribera(x, d):
    """The ground on this bank: a low meadow that rises towards us, and the bridgehead as high as the roadway."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = NORTE.cerca(x,d)[0]
    z = AGUA+.02+.3*suave(s/1.5)+.62*suave((s-.8)/9.)+.3*suave((s-9.)/12.)-.5*suave(-s/1.4)+.07*ruido(x,d,.3,3)*suave((s-1.)/3.)
    k = dentro(x,d)
    z = z*(1-k)-.02*k
    return float(z) if z.ndim == 0 else z


XS = np.arange(-54.,54.1,.72)
tras = lambda x, d: SUR.cerca(x,d)
verde = lambda x, d: vista(x,d,4.)&((x < -8.6)|(cerro(x,d) > .015)|(FRENTE.cerca(x,d)[0] < .7))
dique = lambda x, d: (tras(x,d)[1] > D0)&(tras(x,d)[1] < D1)
malla('Castle hill',XS,np.arange(17.,52.,.72),lambda x,d: suelo(x,d)-.03,lambda x,d: (tras(x,d)[0] > -1.)&verde(x,d)&~dique(x,d),'Ladera')
malla('Castle hill',XS,np.arange(17.,33.,.72),lambda x,d: suelo(x,d)-.03,lambda x,d: (tras(x,d)[0] > .6)&verde(x,d)&dique(x,d),'Ladera',orla=[(SUR,.62,1)])
malla('Road bed',np.arange(-8.,14.,.5),np.arange(18.,28.,.5),lambda x,d: 0.*x-.006,lambda x,d: (tras(x,d)[0] > .6)&(tras(x,d)[0] < 4.6)&(tras(x,d)[1] > D0+1.4)&(tras(x,d)[1] < D1-2.4),'Losas',orla=[(SUR,.62,1)])
malla('Bank',np.r_[-54.:-21.:.72,-21.:4.:.32,4.:54.:.72],np.r_[-86.:-63.:.6,-63.:-46.:.32,-46.:-26.:.6],ribera,lambda x,d: (NORTE.cerca(x,d)[0] > -1.)&vista(x,d,6.),'Prado')

# --- The bridge -------------------------------------------------------------------------------------------------------
group('10  •  Puente de Palmas')
OJOS, MEDIO = 32, .74                               # thirty-two arches, and half the width
S0, S1 = 1.5, LARGO-1.3                             # the outer springings
modulo = (S1-S0)/OJOS
VANO, ARRANQUE, RASANTE = .77*modulo, .46, -AGUA    # clear span, springing and roadway above the water
CENTRO = S0+OJOS/2*modulo                           # the pier with the two turrets
pilar = lambda i: S0+i*modulo


def farola(p, x, d, z, h=.9, watt=0., k=1.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.05,z+.12,.042*k,'Hierro',.026*k,n=6)
    p.vertical(x,d,z+.12,z+h,.018*k,'Hierro',n=5)
    lathe(p,x,d,[(z+h,.036*k),(z+h+.13*k,.068*k)],'Farol',6,pi/6)
    lathe(p,x,d,[(z+h+.13*k,.085*k),(z+h+.2*k,.012*k)],'Hierro',6,pi/6)
    if watt:
        luces.append(((x,d,z+h-.08),watt))


def puente_de_palmas(p):
    q = Marco(p,*CERCA,AGUA,RUMBO)                  # u leads to the town, -v is the side towards the sun
    n, techo, r, fin = 12, RASANTE-.1, VANO/2, LARGO+1.35
    ojos = [pilar(i+.5) for i in range(OJOS)]
    curva = lambda c, k=0.: [(c-(r+k)*cos(pi*i/n),ARRANQUE+(r+k)*sin(pi*i/n)) for i in range(n+1)]
    for s in (-1,1):                                # the two faces, seen from outside
        def cara(pts, m='Granito', y=s*MEDIO):
            q.face([(u,y,z) for u,z in (pts if s < 0 else pts[::-1])],m)
        borde = -1.
        for c in ojos+[None]:
            hasta = fin if c is None else c-r
            cara([(borde,-.8),(hasta,-.8),(hasta,techo),(borde,techo)])
            if c is None:
                break
            for (a,z),(b,x) in zip(curva(c),curva(c)[1:]):
                cara([(a,z),(b,x),(b,techo),(a,techo)])
            den, fue = curva(c), curva(c,.13)
            for i in range(n) if s < 0 else ():     # voussoirs
                cara([den[i],den[i+1],fue[i+1],fue[i]],'Dovela' if i%2 else 'Dovela oscura',s*(MEDIO+.014))
            borde = c+r
    for c in ojos:                                  # the vaults
        pts = [(c-r,-.8)]+curva(c)+[(c+r,-.8)]
        for (a,z),(b,x) in zip(pts,pts[1:]):
            q.face([(a,MEDIO,z),(b,MEDIO,x),(b,-MEDIO,x),(a,-MEDIO,z)],'Granito')
    for i in range(1,OJOS):                         # cutwaters, pointed up the river and round down the river
        u = pilar(i)
        if i == OJOS//2:
            continue
        lathe(q,u,-MEDIO+.02,[(-.8,.2),(.56,.2),(.6,.23),(.66,.23),(.92,.03)],'Granito',10)
        rings(q,[[(u-e,MEDIO-.02,z),(u+e,MEDIO-.02,z),(u,MEDIO+1.5*e,z)][::-1] for z,e in ((-.8,.22),(.62,.22),(.95,.04))],'Granito')
    for a,b,m in ((-MEDIO,-.4,'Losas'),(-.4,.4,'Adoquín'),(.4,MEDIO,'Losas')):
        q.face([(-1.,a,RASANTE),(fin,a,RASANTE),(fin,b,RASANTE),(-1.,b,RASANTE)],m)
    for s in (-1,1):                                # string course, parapet and coping, open at the turrets
        for u0,u1 in ((-1.,CENTRO-.5),(CENTRO+.5,fin)):
            for o,z,b,h,m in ((MEDIO+.02,RASANTE-.1,.14,.1,'Moldura'),(MEDIO-.03,RASANTE,.1,.2,'Granito'),(MEDIO-.03,RASANTE+.2,.15,.05,'Moldura')):
                viga(q,[(u0,s*o,z),(u1,s*o,z)],b,h,m)
        for i in range(0,OJOS+1,2):
            if i == OJOS//2:
                continue
            u = pilar(i)
            q.block(u,s*(MEDIO-.03),RASANTE+.15,.24,.19,.3,'Moldura')
            x, d, z = q.punto(u,s*(MEDIO-.03),RASANTE+.3)
            farola(p,x,d,z,.62,(17. if i%4 == 0 else 0.) if s < 0 else (17. if i%4 == 2 else 0.),1.25)
        q.block(CENTRO,s*(MEDIO+.16),(RASANTE-.81)/2,.96,.5,RASANTE+.79,'Granito')      # the pier in the middle with its two small turrets
        lathe(q,CENTRO,s*(MEDIO+.41),[(-.8,.48),(RASANTE-.12,.48),(RASANTE-.1,.54),(RASANTE,.54)],'Granito',14)
        lathe(q,CENTRO,s*(MEDIO+.3),[(RASANTE,.4),(RASANTE+.12,.4),(RASANTE+.14,.34),(RASANTE+1.02,.32),(RASANTE+1.05,.4),(RASANTE+1.14,.4)],'Sillar claro',14)
        lathe(q,CENTRO,s*(MEDIO+.3),[(RASANTE+1.14,.35),(RASANTE+1.3,.29),(RASANTE+1.46,.15),(RASANTE+1.52,.05)],'Moldura',14)
        lathe(q,CENTRO,s*(MEDIO+.3),[(RASANTE+1.5,.05),(RASANTE+1.56,.075),(RASANTE+1.64,.05),(RASANTE+1.68,.01)],'Moldura',8)
        f = Marco(q,CENTRO,s*(MEDIO+.3),RASANTE,0. if s > 0 else pi)
        arch(f,0.,-.35,.14,.26,.6,.13,'Sombra',8)
    for i in range(-9,10):                          # the posts that part walkers from the old tramway
        for v in (-.4,.4):
            if i:
                q.block(CENTRO+.43*i*(1.1 if abs(i) < 3 else 1.),v,RASANTE+.085,.055,.055,.17,'Moldura')
    return q


p = city_parts()
puente = puente_de_palmas(p)
p.draw('Puente de Palmas',0,0,0)
for i in range(1,OJOS,3):                           # floodlights at the piers
    luces.append((puente.punto(pilar(i),-1.7,.1),8.,'ffcf92'))

# --- The gate ---------------------------------------------------------------------------------------------------------
group('11  •  Puerta de Palmas')


def almenas(q, u, v, r, z, n, m, w=.36, g=.2, h=.42, fase=0.):
    """Merlons with sloping caps round a drum."""
    for i in range(n):
        t = Marco(q,u,v,z,tau*(i+fase)/n)
        t.block(0.,-r+g/2,h/2,w,g,h,m)
        rings(t,[recta(w/2+.025,g/2+.025,h,0.,-r+g/2),recta(w/2+.025,g/2+.025,h+.045,0.,-r+g/2),recta(.05,.02,h+.16,0.,-r+g/2)],'Moldura')


def disco(f, u, y, z, r, saca, m, n=18):
    """A round relief that stands out from the wall v = y."""
    f.tube((u,y+.02,z),(u,y-saca,z),r,m,n=n)


AGUILA = [(0.,.6),(.05,.66),(.035,.8),(.09,.88),(.18,.85),(.245,.77),(.15,.765),(.125,.7),(.14,.62),(.22,.66),(.33,.8),(.47,.88),(.52,.72),(.5,.5),(.45,.3),(.4,.18),(.375,.32),(.33,.15),(.295,.3),(.245,.17),(.21,.31),(.155,.27),(.13,.17),(.22,.07),(.13,.03),(.08,.11),(.12,-.06),(0.,-.14)]
AGUILA = AGUILA+[(-u,z) for u,z in AGUILA[-2:0:-1]]
ESCUDO = [(-.5,1.),(-.5,.45),(-.4,.2),(-.2,.06),(0.,0.),(.2,.06),(.4,.2),(.5,.45),(.5,1.)]


def armas(f, y, z, k):
    """The arms of Charles V: a two-headed eagle under a crown, between the Pillars of Hercules."""
    polygon(f,[(k*.74*cos(tau*i/28),z+k*(.36+.74*sin(tau*i/28))) for i in range(28)],y-.03,.05,'Dovela oscura')
    polygon(f,[(k*u,z+k*w) for u,w in AGUILA][::-1],y-.085,.07,'Moldura')
    polygon(f,[(k*.3*u,z+k*(.24+.34*w)) for u,w in ESCUDO],y-.115,.05,'Sillar claro')
    for u in (-.05,.05):
        panel(f,k*u-.012,k*u+.012,z+k*.3,z+k*.54,y-.121,'Dovela oscura')
    f.block(0.,y-.08,z+k*.98,k*.36,.09,k*.09,'Moldura')            # the crown
    for u in (-.15,-.05,.05,.15):
        f.block(k*u,y-.08,z+k*1.08,k*.06,.08,k*.12,'Moldura')
    for s in (-1,1):
        lathe(f,s*k*.92,y-.07,[(z-.2*k,.11*k),(z-.1*k,.11*k),(z-.08*k,.07*k),(z+.78*k,.06*k),(z+.8*k,.1*k),(z+.9*k,.1*k)],'Moldura',10)
        polygon(f,[(s*k*.92+s*k*u,z+k*w) for u,w in ((-.13,.3),(.13,.42),(.13,.52),(-.13,.4))][::s],y-.15,.03,'Sillar claro')


def puerta_de_palmas(p):
    x, d, _ = puente.punto(LARGO+2.3,0.)
    q = Marco(p,x,d,0.,RUMBO-pi/2)                  # u to the right, v away from the bridge
    CT, VT, R = 2.62, .95, 1.27
    for s in (-1,1):                                # the towers, with a moulded band near the foot and one near the top
        lathe(q,s*CT,VT,[(-.7,1.5),(.34,1.5),(.44,1.44),(.52,1.36),(.56,R+.02),(1.5,R),(1.54,R+.09),(1.62,R+.13),(1.7,R+.09),(1.74,R),(4.74,R-.03),(4.78,R+.06),(4.86,R+.1),(4.94,R+.06),(4.98,R-.03),(5.46,R-.03)],'Sillar claro',36,caps=False)
        lathe(q,s*CT,VT,[(5.46,R-.02),(5.58,R+.12),(5.72,R+.16),(5.76,R+.1),(6.18,R+.1),(6.18,R-.1),(5.88,R-.1)],'Sillar claro',36,caps=False)
        lathe(q,s*CT,VT,[(5.84,R-.08),(5.89,R-.08)],'Losas',36)
        for z in (1.56,4.8,5.6):                  # the bands themselves in paler stone
            lathe(q,s*CT,VT,[(z,R+(.17 if z > 5. else .125)),(z+.05,R+(.2 if z > 5. else .155)),(z+.11,R+(.17 if z > 5. else .125))],'Moldura',36,caps=False)
        almenas(q,s*CT,VT,R+.1,6.18,12,'Sillar claro',.36,.2,.36,.5)
        for a,z in ((-.42*s,2.65),(-.42*s,3.86),(.62*s,3.22)):       # slits
            t = Marco(q,s*CT,VT,0.,a)
            t.block(0.,-R+.03,z+.17,.21,.1,.5,'Moldura')
            panel(t,-.045,.045,z,z+.34,-R-.026,'Sombra')
    B, H, L, n = 1.72, 4.48, 2.2, 16                # the body between them: half width, height, depth
    ARCOS = ((0.,.88,1.5),(.34,.66,1.5))            # the double round arch: depth, radius, springing
    curva = lambda r, z: [(-r*cos(pi*i/n),z+r*sin(pi*i/n)) for i in range(n+1)]

    def hueco(y, r, z, R0, Z0, m, dorso=False):
        """A wall at v = y with an arched opening. Its outline is a rectangle, or the arch of the wall in front."""
        cara = lambda pts: q.face([(u,y,w) for u,w in (pts[::-1] if dorso else pts)],m)
        den = curva(r,z)
        if R0 is None:
            for s in (-1,1):
                a, b = sorted((s*r,s*B))
                cara([(a,0.),(b,0.),(b,H),(a,H)])
            for (a,x),(b,w) in zip(den,den[1:]):
                cara([(a,x),(b,w),(b,H),(a,H)])
        else:
            fue = curva(R0,Z0)
            for s in (-1,1):
                a, b = sorted((s*r,s*R0))
                cara([(a,0.),(b,0.),(b,Z0),(a,Z0)])
            for i in range(n):
                cara([den[i],den[i+1],fue[i+1],fue[i]])
    hueco(0.,ARCOS[0][1],ARCOS[0][2],None,None,'Sillar claro')
    hueco(ARCOS[1][0],ARCOS[1][1],ARCOS[1][2],ARCOS[0][1],ARCOS[0][2],'Dovela')
    hueco(L,ARCOS[1][1],ARCOS[1][2],None,None,'Sillar claro',True)
    for (v0,r,z),v1 in zip(ARCOS,(ARCOS[1][0],L)):  # the soffits
        pts = [(-r,0.)]+curva(r,z)+[(r,0.)]
        for (a,x),(b,w) in zip(pts,pts[1:]):
            q.face([(a,v1,x),(b,v1,w),(b,v0,w),(a,v0,x)],'Dovela' if v0 == 0. else 'Granito')
    for v0,r,z,k in ((0.,ARCOS[0][1],ARCOS[0][2],.2),(ARCOS[1][0],ARCOS[1][1],ARCOS[1][2],.13)):
        den, fue = curva(r,z), curva(r+k,z)
        for i in range(n):                          # voussoirs
            m = 'Dovela oscura' if i%2 else 'Moldura'
            q.face([(a,v0-.03,w) for a,w in (den[i],den[i+1],fue[i+1],fue[i])],m)
            q.face([(fue[i][0],v0-.03,fue[i][1]),(fue[i+1][0],v0-.03,fue[i+1][1]),(fue[i+1][0],v0,fue[i+1][1]),(fue[i][0],v0,fue[i][1])],m)
        for s in (-1,1):                            # jambs with a base and an impost
            q.block(s*(r+k/2),v0-.012,z/2,k-.01,.05,z,'Moldura')
            q.block(s*(r+k/2-.01),v0-.03,z-.03,k+.08,.1,.1,'Moldura')
            q.block(s*(r+k/2-.01),v0-.03,.1,k+.06,.1,.2,'Moldura')
    for s in (-1,1):                                # medallions with their heads
        disco(q,s*1.06,0.,2.62,.235,.07,'Moldura')
        disco(q,s*1.06,-.07,2.62,.18,.012,'Dovela oscura')
        lathe(q,s*1.06,-.1,[(2.47,.1),(2.55,.11),(2.57,.045),(2.61,.05),(2.67,.068),(2.73,.05),(2.76,.01)],'Moldura',9)
    for z,h,saca in ((2.94,.07,.07),(3.01,.16,.03),(3.17,.09,.12),(4.26,.08,.06),(4.34,.14,.14)):      # entablature and cornice
        q.block(0.,-saca/2+.05,z+h/2,2*B,saca+.1,h,'Moldura')
    for i in range(13):
        q.block(-1.32+.22*i,-.065,3.125,.09,.09,.08,'Moldura')
    armas(q,0.,3.5,.68)
    q.face([(-B,0.,H),(B,0.,H),(B,L,H),(-B,L,H)],'Losas')
    for v in (.1,L-.1):
        q.block(0.,v,H+.16,2*B,.2,.34,'Sillar claro')
        for i in range(5):
            u = -1.12+.56*i
            q.block(u,v,H+.5,.32,.2,.36,'Sillar claro')
            rings(q,[recta(.185,.125,H+.68,u,v),recta(.185,.125,H+.72,u,v),recta(.05,.02,H+.84,u,v)],'Moldura')
    for u,v,a in ((-5.,-5.6,(-2.6,.5,3.2)),(5.,-5.6,(2.6,.5,3.2)),(-1.5,-5.2,(0.,0.,2.6)),(1.7,-5.2,(0.,0.,3.8))):
        focos.append((q.punto(u,v,.7),q.punto(*a),95.))
    return q


p = city_parts()
puerta = puerta_de_palmas(p)
p.draw('Puerta de Palmas',0,0,0)
GX, GD, _ = puerta.punto(0.,1.)

# --- The quay below the gate ------------------------------------------------------------------------------------------
group('12  •  Orilla de la ciudad')


def perfilado(p, puntos, perfil, cabos=True):
    """Sweep a cross-section of (offset to the left, height, finish) along (x, d, z) points, mitred at the corners. It runs from the left foot over the top."""
    filas = []
    for i,(x,d,z) in enumerate(puntos):
        a, b, c = puntos[max(0,i-1)], puntos[i], puntos[min(len(puntos)-1,i+1)]
        dirs = [(q[0]-r[0],q[1]-r[1]) for r,q in ((a,b),(b,c)) if hypot(q[0]-r[0],q[1]-r[1]) > 1e-6]
        ns = [(-v/hypot(u,v),u/hypot(u,v)) for u,v in dirs]
        (e,f), (g,h) = ns[0], ns[-1]
        t = max(.35,1+e*g+f*h)
        filas.append([(x+(e+g)/t*o,d+(f+h)/t*o,z+w) for o,w,_ in perfil])
    for r,s in zip(filas,filas[1:]):
        for j in range(len(perfil)-1):
            p.face([r[j],r[j+1],s[j+1],s[j]],perfil[j][2])
    if cabos:
        p.face(filas[0][::-1],perfil[0][2])
        p.face(filas[-1],perfil[0][2])


p = city_parts()
MUELLE = [(.36,AGUA-.6,'Mampuesto'),(.2,-.16,'Moldura'),(.27,-.12,'Moldura'),(.27,-.03,'Moldura'),(.12,-.0,'Mampuesto'),(.12,.2,'Moldura'),(.17,.2,'Moldura'),(.17,.26,'Moldura'),(-.1,.26,'Moldura'),(-.1,-.3,'Mampuesto')]
for a,b in ((D1,DP+.62),(DP-.78,D0)):               # the wall, with the bridge between its two parts
    puntos = [SUR.en(float(s),.5) for s in np.linspace(a,b,max(2,round(abs(a-b)/1.1)))]
    vuelta = SUR.en(a if a == D1 else b,3.2)
    puntos = [(x,d,0.) for x,d,_ in puntos]
    perfilado(p,([(*vuelta[:2],0.)] if a == D1 else [])+puntos+([(*vuelta[:2],0.)] if b == D0 else []),MUELLE)
x, d, a = SUR.en(D1-3.1,0.)                         # steps down to a landing for the boats
q = Marco(p,x,d,AGUA,a)
q.block(0.,-.36,.02,2.5,1.1,.32,'Mampuesto')
q.block(0.,-.36,.2,2.56,1.16,.05,'Moldura')
for i in range(8):
    q.block(1.12-.2*i,.0,.22+(i+.5)*.19/2,.2,.44,.19*(i+1)+.06,'Mampuesto')
for u in (-1.05,1.05):
    q.vertical(u,-.82,.2,.46,.035,'Hierro',.045,n=8)
p.draw('Muelle',0,0,0)

p = city_parts()
sobre = lambda alza: (lambda x,d: suelo(x,d)+alza)
PASEO = (1.15,2.0)
cinta(p,SUR.via(D1-1.9,SUR.largo-8.,.5),2.9,3.9,'Albero',sobre(.03),.16)      # the river walk on either side of the quay
cinta(p,SUR.via(8.,D0+1.2,.5),2.9,3.9,'Albero',sobre(.03),.16)
for o0,o1,m,z in ((-2.1,-.86,'Asfalto',.015),(-.86,-.02,'Losas',.06),(-2.6,-2.1,'Losas',.06)):
    cinta(p,FRENTE.via(1.,FRENTE.largo-1.,.7),o0,o1,m,sobre(z),.09 if m == 'Losas' else 0.)
for s in np.arange(2.,FRENTE.largo-2.,.9):          # the line in the middle of the avenue
    a, b = FRENTE.via(float(s),float(s)+.4,.4)
    cinta(p,[a,b],-1.5,-1.46,'Lona blanca',sobre(.022))
p.draw('Paseo Fluvial',0,0,0)
solares = Plots()                                   # what stands on the town's side, for the trees
solares.reserve(GX,GD,8.6,4.2,RUMBO-pi/2,fixed=True)

# --- The Alcazaba -----------------------------------------------------------------------------------------------------
group('13  •  Alcazaba')
MURO = [(-10.4,38.2),(-10.9,35.4),(-12.2,32.6),(-15.,30.9),(-19.2,30.1),(-24.,29.8),(-29.,30.),(-34.6,30.5),(-41.,31.6),(-52.,34.)]


def muralla(p, puntos, alto, grueso=.34, m='Tapial', paso=.44):
    """A curtain of rammed earth with pointed merlons. The enemy stands on the left."""
    via = []
    for (a,b),(e,f) in zip(puntos,puntos[1:]):
        n = max(1,round(hypot(e-a,f-b)/1.3))
        via.extend((a+(e-a)*i/n,b+(f-b)*i/n) for i in range(n))
    via.append(puntos[-1])
    zs = [suelo(*q) for q in via]
    zs = [min(zs[max(0,i-1):i+2]) for i in range(len(zs))]
    g = grueso/2
    perfilado(p,[(x,d,z) for (x,d),z in zip(via,zs)],[(g+.05,-.5,m),(g,alto,m),(g-.09,alto,m),(g-.09,alto-.12,'Losas'),(-g,alto-.12,m),(-g,-.5,m)])
    for ((a,b),z),((e,f),y) in zip(zip(via,zs),zip(via[1:],zs[1:])):
        l = hypot(e-a,f-b)
        n = max(1,round(l/paso))
        for i in range(n):
            t = (i+.5)/n
            q = Marco(p,a+(e-a)*t,b+(f-b)*t,z+(y-z)*t+alto-.02,atan2(f-b,e-a))
            q.block(0.,g-.075,.13,.25,.15,.28,m)
            rings(q,[recta(.125,.075,.27,0.,g-.075),recta(.03,.03,.38,0.,g-.075)],m)


def torre(p, x, d, giro, w, alto, m='Tapial claro', hundir=.6, l=None):
    """A square tower with merlons and a band of brick."""
    l = l or w
    q = Marco(p,x,d,min(suelo(x+a,d+b) for a in (-w/2,w/2) for b in (-l/2,l/2))-hundir,giro)
    h = alto+hundir
    rings(q,[recta(w/2+.05,l/2+.05,0.),recta(w/2,l/2,h)],m)
    rings(q,[recta(w/2+.03,l/2+.03,h-.42),recta(w/2+.03,l/2+.03,h-.34)],'Ladrillo')
    rings(q,[recta(w/2+.02,l/2+.02,h),recta(w/2+.02,l/2+.02,h+.1),recta(w/2-.12,l/2-.12,h+.1),recta(w/2-.12,l/2-.12,h+.004)],m,caps=False)
    for _,(f,ancho,y,k) in enumerate(lados(q,w+.04,l+.04)):
        n = max(3,round(ancho/.4))
        for i in range(n):
            u = (i/(n-1)-.5)*(ancho-.22)
            if i == n-1:
                continue
            f.block(u,-y+.07,h+.21,.21,.14,.24,m)
            rings(f,[recta(.105,.07,h+.33,u,-y+.07),recta(.03,.025,h+.43,u,-y+.07)],m)
        if k in (0,1,3):
            panel(f,-.045,.045,h-.86,h-.56,-y-.012,'Sombra')
    return q


p = city_parts()
muralla(p,MURO,1.05)
for x,d,g,w,h in ((-10.75,36.,1.4,1.05,1.65),(-13.3,31.7,.55,1.2,1.75),(-17.4,30.35,.14,1.1,1.6),(-21.8,29.85,.05,1.3,1.95),(-26.6,29.8,-.02,1.1,1.6),(-31.6,30.1,-.06,1.2,1.8),(-37.6,31.,-.14,1.15,1.65)):
    torre(p,x,d,g,w,h)
muralla(p,[(-9.4,33.9),(-10.,34.6),(-10.9,35.6)],.95,.26)      # the wall that ties the watchtower to the castle
muralla(p,[(-13.4,28.4),(-17.,26.9),(-22.,26.1),(-28.,26.),(-36.,27.)],.5,.26,'Mampuesto',.6)      # an outer wall half-way down the slope
p.draw('Alcazaba',0,0,0)
for x,d in ((-14.6,28.6),(-19.4,27.4),(-24.6,27.)):
    focos.append(((x,d,suelo(x,d)+1.1),(x-.2,30.6,suelo(x,30.6)+.8),50.))


def espantaperros(p, x, d):
    """The eight-sided Almohad watchtower with its square Mudéjar belvedere on top."""
    q = Marco(p,x,d,suelo(x,d)-.5,.12)
    k, H, r = 1/cos(pi/8), 4.1, .62
    lathe(q,0.,0.,[(0.,(r+.05)*k),(H,r*k)],'Tapial claro',8,pi/8)
    for z,m in ((1.5,'Ladrillo'),(2.72,'Ladrillo'),(H-.34,'Ladrillo'),(H-.18,'Ladrillo')):
        lathe(q,0.,0.,[(z,(r+.05)*k),(z+.07,(r+.05)*k)],m,8,pi/8,caps=False)
    lathe(q,0.,0.,[(H,(r+.06)*k),(H+.16,(r+.06)*k),(H+.16,(r-.08)*k),(H+.02,(r-.08)*k)],'Tapial claro',8,pi/8,caps=False)
    for i in range(8):                              # slits and merlons
        f = Marco(q,0.,0.,0.,pi/4*i)
        if i in (0,1,7):
            panel(f,-.04,.04,2.05,2.4,-r-.025,'Sombra')
        for u in (-.15,.15):
            f.block(u,-r+.01,H+.27,.17,.13,.24,'Tapial claro')
            rings(f,[recta(.085,.065,H+.39,u,-r+.01),recta(.02,.02,H+.49,u,-r+.01)],'Tapial claro')
    rings(q,[recta(.35,.35,H),recta(.35,.35,H+.98)],'Ladrillo')
    rings(q,[recta(.4,.4,H+.98),recta(.4,.4,H+1.05),recta(.35,.35,H+1.08),recta(.05,.05,H+1.24)],'Teja vieja')
    for f,_,y,k_ in lados(q,.7,.7):                 # twin openings on every side
        if k_ != 2:
            for u in (-.14,.14):
                arch(f,u,-y-.012,H+.4,.17,.42,.085,'Sombra',8)
            f.block(0.,-y-.02,H+.58,.05,.05,.4,'Moldura')
    return q


p = city_parts()
ESP = (-9.35,33.4)
espantaperros(p,*ESP)
p.draw('Espantaperros',0,0,0)
focos.append(((ESP[0]+.9,ESP[1]-2.2,suelo(ESP[0]+.9,ESP[1]-2.2)+1.),(*ESP,suelo(*ESP)+2.6),55.))

# --- The cathedral ----------------------------------------------------------------------------------------------------
group('14  •  Catedral')


def catedral():
    """San Juan Bautista: a nave with battlements like a fortress behind one massive square tower."""
    q = city_parts()
    m, w = 'Piedra catedral', 1.7
    for a,b,e in ((-.6,1.75,.06),(1.75,2.75,.03),(2.75,4.1,0.)):
        rings(q,[recta(w/2+e,w/2+e,a),recta(w/2+e,w/2+e,b)],m)
        rings(q,[recta(w/2+e+.05,w/2+e+.05,b-.06),recta(w/2+e+.09,w/2+e+.09,b),recta(w/2+e+.09,w/2+e+.09,b+.05)],'Moldura')
    for f,_,y,k in lados(q,w,w):
        if k == 2:
            continue
        for u in (-.33,.33):                        # the belfry
            f.block(u,-y-.02,3.38,.46,.06,.98,'Moldura')
            arch(f,u,-y-.055,2.98,.3,.78,.15,'Sombra',10)
        f.block(0.,-y-.05,2.25,.42,.08,.66,'Moldura')      # one ornate window below it
        arch(f,0.,-y-.095,1.98,.26,.5,.13,'Sombra',10)
        panel(f,-.05,.05,.75,1.2,-y-.075,'Sombra')
        for i in range(5):                          # battlements, with a pinnacle on every corner
            u = (i-2)*.38
            if abs(i-2) < 2:
                f.block(u,-y+.06,4.32,.22,.16,.36,m)
                rings(f,[recta(.12,.09,4.5,u,-y+.06),recta(.03,.03,4.6,u,-y+.06)],'Moldura')
    for a in (-1,1):
        for b in (-1,1):
            lathe(q,a*w/2,b*w/2,[(4.1,.13),(4.55,.13),(4.58,.17),(4.63,.17),(5.05,.02)],'Moldura',8)
    q.block(0.,0.,4.32,.8,.8,.5,m)
    rings(q,[recta(.46,.46,4.57),recta(.46,.46,4.63),recta(.04,.04,4.92)],'Teja vieja')
    b, l, h = 2.7, 4.6, 1.9                         # the nave, to the right of the tower and behind it
    n = Marco(q,w/2+b/2-.1,l/2-.55,0.)
    rings(n,[recta(b/2,l/2,-.6),recta(b/2,l/2,h)],m)
    for f,ancho,y,k in lados(n,b,l):
        if k == 2:
            continue
        f.block(0.,-y-.02,h-.06,ancho+.08,.08,.08,'Moldura')
        c = round(ancho/.4)
        for i in range(c):
            f.block((i+.5)/c*ancho-ancho/2,-y+.06,h+.15,.23,.13,.3,m)
        for i in range(max(2,round(ancho/1.1))+1):
            u = i/max(2,round(ancho/1.1))*ancho-ancho/2
            f.block(u,-y-.08,h/2-.2,.2,.2,h-.2,m)
    f = Marco(n,0.,-l/2,0.)                         # the portal
    f.block(0.,-.06,.62,1.,.14,1.24,'Moldura')
    arch(f,0.,-.14,0.,.5,.95,.25,'Puerta',10)
    f.block(0.,-.09,1.36,.62,.12,.34,'Moldura')
    rings(n,[recta(b/2-.3,l/2-.3,h-.02,0,.1),recta(.05,l/2-1.,h+.42,0,.1)],'Teja clara')
    lathe(n,0.,.7,[(h+.1,.6),(h+.72,.6),(h+.76,.68),(h+.82,.68)],m,8,pi/8)
    lathe(n,0.,.7,[(h+.82,.62),(h+1.02,.55),(h+1.2,.38),(h+1.32,.12),(h+1.34,.1),(h+1.5,.09),(h+1.62,.01)],'Teja clara',16)
    return q


CX, CD = -6.2, 45.4
bd.put(catedral(),'Catedral de San Juan',CX,CD,ciudad.ground(CX,CD)+.1,-.16,haze=.1,flood=.3,sky=.1)
ciudad.reserve(CX+1.1,CD+1.4,4.8,6.,-.16)

# --- The houses along the avenue --------------------------------------------------------------------------------------
group('15  •  Casas del paseo')
PLANTA, casas = .53, Random(1228)
MUROS = ('Revoco blanco','Revoco cal','Revoco ocre','Revoco blanco','Revoco albero','Revoco cal','Revoco crema','Revoco rosa','Revoco blanco','Revoco gris')


def ventana(f, u, y, z, w, h, marco='Recercado', cristal=None, fino=True):
    """A window in the wall v = y with its surround, a sill and a sash bar."""
    panel(f,u-w/2-.03,u+w/2+.03,z-.03,z+h+.035,y-.012,marco)
    panel(f,u-w/2,u+w/2,z,z+h,y-.021,cristal or casas.choice(CRISTALES))
    if fino:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,marco)
        panel(f,u+.03*w-.01,u+.03*w+.01,z,z+h,y-.029,'Lacado blanco')


def balcon(f, u, y, z, w, h=.2, vuelo=.15):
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
    """A stack of white glazed balconies, one for every floor."""
    n = max(2,round(w/.16))
    f.block(u,y-vuelo/2,z+pisos*PLANTA/2,w,vuelo,pisos*PLANTA,'Lacado blanco')
    for j in range(pisos):
        bajo, cristal = z+j*PLANTA, casas.choice(('cool','smoke','cool','Ventana','smoke'))
        for i in range(n):
            a, m = u+((i+.5)/n-.5)*(w-.03), (w-.03)/n-.035
            panel(f,a-m/2,a+m/2,bajo+.26*PLANTA,bajo+.86*PLANTA,y-vuelo-.008,cristal)
        for k in (-1,1):
            a = u+k*(w/2+.008)
            e = [(a,y-vuelo*.86,bajo+.26*PLANTA),(a,y-vuelo*.14,bajo+.26*PLANTA),(a,y-vuelo*.14,bajo+.86*PLANTA),(a,y-vuelo*.86,bajo+.86*PLANTA)]
            f.face(e if k > 0 else e[::-1],cristal)
        f.block(u,y-vuelo/2-.012,bajo,w+.05,vuelo+.03,.035,'Recercado')
    f.block(u,y-vuelo/2-.02,z+pisos*PLANTA+.012,w+.09,vuelo+.07,.05,'Recercado')


def cuatro_aguas(q, w, l, h, alto, teja, vuelo=.09, u=0., v=0.):
    """A hipped roof over a body of w x l."""
    a, b = w/2, l/2
    e, f = (max(.03,a-.85*b),.03) if w > l else (.03,max(.03,b-.85*a))
    rings(q,[recta(a+vuelo,b+vuelo,h-.05,u,v),recta(a+vuelo,b+vuelo,h,u,v),recta(e,f,h+alto,u,v)],teja)


def casa(p, x, d, z, giro, w, l, n, muro, forma, desde=0, tienda=True):
    """A town house of w x l whose front looks towards -v, under a tiled hip or a flat roof with a parapet. desde is the first floor in sight."""
    q, h = Marco(p,x,d,z,giro), n*PLANTA
    rings(q,[recta(w/2,l/2,-.6),recta(w/2,l/2,h)],muro,caps=forma == 'azotea')
    f, y, m = Marco(q), -l/2, max(1,min(6,round(w/.46)))
    marco = 'Recercado' if muro != 'Revoco cal' else casas.choice(('Recercado','Revoco ocre','Revoco albero'))
    alzado = casas.choice(('v','b','bv','vb','m','b'))
    t = w/m
    for i in range(m):
        u, que = (i+.5)*t-w/2, alzado[i%len(alzado)] if m > 1 else 'b'
        if que == 'm' and (n < 3 or i not in (0,m-1) or m < 3):
            que = 'b'
        if que == 'm':
            mirador(f,u,y,1.05*PLANTA,min(.8*t,.56),n-1)
        for j in range(max(1,desde),n) if que != 'm' else ():
            zz, hh = (j+.14)*PLANTA, (.64 if j < n-1 or n < 3 else .48)*PLANTA
            ventana(f,u,y,zz,min(.42*t,.2),hh,marco)
            if que == 'b' and j < n-(n > 3):
                balcon(f,u,y,zz-.01,.74*t)
        if desde == 0:
            if tienda:
                arch(f,u,y-.014,0.,.68*t,.8*PLANTA,.04,'Escaparate' if i != m//2 else 'Puerta',2)
            else:
                arch(f,u,y-.014,0.,.4*t,.74*PLANTA,.15*t,'Puerta',6) if i == m//2 else ventana(f,u,y,.26*PLANTA,min(.4*t,.18),.5*PLANTA,marco,fino=False)
    if desde == 0:
        rings(q,[recta(w/2+.008,l/2+.008,-.6),recta(w/2+.008,l/2+.008,.1)],'Zócalo' if muro != 'Revoco cal' else 'Revoco ocre',caps=False)
        f.block(0.,y-.015,PLANTA,w,.04,.045,marco)
        if tienda and casas.random() < .7:           # an awning
            c, a, b = casas.choice(('Lona roja','Lona verde','Lona amarilla','Lona azul')), -w/2+.06, w/2-.06
            f.face([(a,y-.34,.7*PLANTA),(b,y-.34,.7*PLANTA),(b,y-.02,.93*PLANTA),(a,y-.02,.93*PLANTA)],c)
            f.face([(a,y-.34,.62*PLANTA),(b,y-.34,.62*PLANTA),(b,y-.34,.7*PLANTA),(a,y-.34,.7*PLANTA)],'Lona blanca')
    for s in (-1,1):                                # the sides
        g = Marco(q,0,0,0,s*pi/2)
        for j in range(max(1,desde),n):
            for u in (-.25*l,.25*l):
                if casas.random() < .55:
                    ventana(g,u,-w/2,(j+.2)*PLANTA,.15,.5*PLANTA,marco,fino=False)
    if forma == 'teja':
        cuatro_aguas(q,w,l,h+.02,.17*min(w,l)*1.7,casas.choice(TEJAS))
        q.block(casas.choice((-.3,.3))*w,.1*l,h+.3,.15,.2,.52,'Revoco crema')
    else:
        a, b, k = w/2, l/2, casas.uniform(.14,.2)
        rings(q,[recta(a+.03,b+.03,h-.03),recta(a+.03,b+.03,h+.03),recta(a,b,h+.03),recta(a,b,h+k),recta(a-.07,b-.07,h+k),recta(a-.07,b-.07,h+.006)],muro,caps=False)
        q.face([(u,v,h+.008) for u,v in ((-a+.06,-b+.06),(a-.06,-b+.06),(a-.06,b-.06),(-a+.06,b-.06))],'Baldosa')
        if casas.random() < .75 and w > .9:          # the hut over the stairs, a water tank, washing
            u, v = casas.choice((-1,1))*.24*w, .16*l
            q.block(u,v,h+.22,.42,.42,.44,muro)
            q.block(u,v,h+.45,.5,.5,.04,'Baldosa')
            q.vertical(-u,v,h,h+.26,.11,casas.choice(('Lona blanca','Lona azul')),n=10)
    return q


def hilera(via, s0, s1, o, pisos, desde=0, ancho=(1.05,2.1), fondo=1.9, tienda=True):
    """Houses side by side along a line, their fronts on its right."""
    s = s0
    while s < s1-.6:
        w = min(casas.uniform(*ancho),s1-s)
        l, n = fondo*casas.uniform(.9,1.12), casas.choice(pisos)
        x, d, a = via.en(s+w/2,o+l/2)
        X, D, _ = via.en(s+w/2,o)
        z = min(suelo(x,d),suelo(X,D))
        casa(p,x,d,z,a,w-.015,l,n,casas.choice(MUROS),casas.choice(('azotea','teja','azotea')),desde,tienda and casas.random() < .7)
        solares.reserve(x,d,w,l,a,fixed=True)
        ciudad.reserve(x,d,w+.2,l+.2,a)
        s += w+(casas.choice((0.,0.,0.,.5)) if desde == 0 else 0.)


p = city_parts()
hilera(FRENTE,1.,FRENTE.largo-2.,.05,(3,3,4,4,5))
p.draw('Casas del paseo',0,0,0)
p = city_parts()
hilera(FRENTE,2.,FRENTE.largo-3.,3.,(3,4,4,5),1,(1.1,2.4),2.1)
p.draw('Casas de atrás',0,0,0)
p = city_parts()                                    # and up the flank of the hill towards the Plaza Alta
for via,pisos in ((Linea([(-9.6,31.),(-7.4,31.6),(-4.4,32.6)]),(2,2,3)),(Linea([(-8.2,34.),(-6.4,34.6),(-3.4,35.6)]),(2,3,3)),(Linea([(-8.6,36.9),(-6.8,37.4),(-3.,38.4)]),(2,3))):
    hilera(via,.1,via.largo-.1,0.,pisos,0,(.95,1.5),1.7,False)
p.draw('Casas de la ladera',0,0,0)

# --- Town, plain and hills --------------------------------------------------------------------------------------------
group('30  •  Ciudad y dehesa')
PIE = .4
bd.hills('Sierra de Hornachos',[(-40,.75),(-26,.85),(-21,1.15),(-17,.9),(-13.6,1.05),(-10.6,1.45),(-8.2,1.2),(-5.,.8),(-1.,.95),(2.6,.75),(6.,.9),(9.4,1.3),(12.,1.05),(15.,.85),(19.,1.1),(23.,.9),(40,.75)],
         d=214.,foot=PIE-.001,haze=.6,sky=.3,seed=4,detail=.6,woods=('5a6f94','7086aa'),canopy=.02)
bd.hills('Tierra de Barros',[(-40,.4),(-26,.45),(-21,.62),(-16,.35),(-12,.55),(-8.,.3),(-3.,.5),(1.,.66),(4.5,.42),(8.,.3),(12.,.55),(16.5,.72),(21.,.4),(40,.4)],
         d=186.,foot=PIE,haze=.36,sky=.14,seed=8,detail=.7,woods=('465f74','647e70'),canopy=.03)
campo = bd.plain('Dehesa',618,near=80.,far=150.,level=ciudad.ground(0.,80.)-.15,top=PIE,haze=(.14,.36),cell=(15.,8.5),fill=False)
olivos = Random(1812)
for u,fila,filas,largo,a in ((-7.4,.4275,5,11,1.3),(12.6,.427,6,12,1.85),(-17.4,.4265,6,12,1.2),(1.2,.4185,6,12,1.62),(-13.,.417,6,12,1.4),(20.4,.4185,6,12,1.9)):
    x, d = campo.spot(u,fila)                       # olive groves, their rows running away from us
    for i in range(filas):
        for j in range(largo):
            e, f = (j-largo/2)*1.3, (i-filas/2)*2.7
            campo.tree(x+e*cos(a)-f*sin(a),d+e*sin(a)+f*cos(a),.25)
for _ in range(120):                                # holm oaks and cork oaks, scattered over the pasture
    x, d = campo.spot(olivos.uniform(-23.,23.),olivos.uniform(.404,.436))
    campo.tree(x,d,olivos.uniform(.28,.46))
pueblos = []
for u,fila,k in ((9.4,.4105,1.),(-9.6,.4095,.9),(17.2,.4075,1.),(3.,.4065,.9),(-19.,.4085,1.)):      # white villages round their churches
    x, d = campo.spot(u,fila)
    campo.put(bd.church(3.4,1,wall='white',roof='redtile',head='pyramid',cap='redtile',storeys=2),x,d,.7,name=f'Dehesa • iglesia {len(pueblos)+1}',flood=.2,scale=campo.size(d)*k)
    pueblos.append((x,d))
labranza = lambda x, d: 'villas' if min(hypot((x-e)/9.,(d-f)/5.) for e,f in pueblos) < 1. else 'field'
campo.fill(kinds=labranza,paving='cdb473',lamps=0,glow=.1,leafy=.12,crops=('ecca72','e4c05e','d8b45c','c0b264','f0d88e','c79a62','a3a656','e8c86c'),trees=('6f7f57','8a9569','5b6f45','7f8a5c'),
           walls=('f6f0e2','efe6d6'),roofs=('b87355','a65a41'))

for nombre,parte,u,top,giro,k in (('Santo Domingo',bd.church(3.,1,wall='white',trim='stone',roof='redtile',head='pyramid',cap='redtile'),10.6,.4655,-.3,1.1), ('La Concepción',bd.church(2.4,1,wall='cream',roof='redtile',head='dome',cap='redtile'),-2.6,.4555,.3,1.05),
                                  ('San Andrés',bd.church(2.6,2,wall='white',roof='redtile',head='pyramid',cap='redtile'),6.9,.4535,-.2,1.05), ('Convento',bd.domed(2.3,1.8,wall='white',cap='redtile'),15.8,.46,.2,1.1),
                                  ('San Fernando',bd.church(2.4,1,wall='brick',roof='redtile',head='helm',cap='redtile'),18.8,.452,.2,1.)):
    x, d = ciudad.spot(u,top)
    ciudad.put(parte,x,d,giro,name='Badajoz • '+nombre,flood=.16,scale=ciudad.size(d)*k)


def barrio(x, d):
    """Which part of the town stands where."""
    r = ciudad.rng.random()
    if d < 46.:
        return 'old'
    if d < 64.:
        return 'old' if r < .5 else 'quarter' if r < .92 else 'park'
    return 'quarter' if r < .62 else 'estate' if r < .7 else 'field' if r < .86 else 'park'


ciudad.fill(kinds=barrio,where=lambda x,d: FRENTE.cerca(x,d)[0] > 5.2 and float(cerro(x,d)) < .35 and x > -9.,fit=True,walls=('f7f1e4','f4e9d2','eccf97','faf6ec','e6bd80','f2e6cc','f7f1e4','eec9a4'),roofs=('c08058','c98f66','b06d4b','d0a27a'),
            roof=('flat','hip','flat','hip'),old=('flat','hip','hip','gable'),rise=.17,lamps=5,lit=.3,cypress=.1,pines=.14,leafy=.9)
ciudad.stats()

# --- The near bank ----------------------------------------------------------------------------------------------------
group('16  •  Cabeza del puente')
en_puente = lambda pts, z=0.: [(*local(u,v),z) for u,v in pts]
ESCARPA = [(.44,-1.5,'Mampuesto'),(.16,.08,'Recercado'),(.24,.12,'Recercado'),(.24,.19,'Recercado'),(.14,.22,'Mampuesto'),(.09,.5,'Recercado'),(.15,.52,'Recercado'),(.15,.6,'Recercado'),(-.32,.6,'Recercado'),(-.32,-1.5,'Mampuesto')]
p = city_parts()
perfilado(p,en_puente(FUERTE),ESCARPA)
perfilado(p,en_puente([(u,-v) for u,v in FUERTE][::-1]),ESCARPA)
for s in (-1,1):                                    # the way in
    x, d, _ = puente.punto(-4.2,s*1.02)
    q = Marco(p,x,d,0.,RUMBO)
    q.block(0.,0.,.1,.52,.44,1.9,'Granito')
    q.block(0.,0.,1.1,.64,.56,.1,'Recercado')
    rings(q,[recta(.26,.22,1.15),recta(.03,.03,1.42)],'Recercado')
    lathe(q,0.,0.,[(1.4,.05),(1.48,.1),(1.56,.1),(1.64,.03)],'Recercado',10)
p.draw('Hornabeque',0,0,0)
CAMINO = Linea([puente.punto(-.9,0.)[:2],puente.punto(-4.2,0.)[:2],(-12.,-59.4),(-10.6,-62.4),(-6.4,-64.),(-2.2,-61.8),(1.4,-58.2),(5.6,-56.6),(11.,-56.),(18.,-56.6),(28.,-58.4),(50.,-62.)])
VEREDA = Linea([(-11.7,-61.2),(-15.4,-61.2),(-19.2,-58.),(-21.8,-52.),(-24.4,-46.4),(-30.,-42.),(-48.,-37.)])
SENDA = Linea([(2.1,-57.7),(2.2,-54.6),(1.2,-51.9),(1.,-50.2)])      # to the jetty
SALIDA = Linea([(-10.8,-62.2),(-11.8,-66.),(-12.6,-72.),(-13.,-90.)])
p = city_parts()
for linea,b,alza,desde in ((CAMINO,.72,.035,0.),(VEREDA,.42,.05,.1),(SALIDA,.6,.05,.3),(SENDA,.36,.05,.5)):
    cinta(p,linea.via(desde,None,.45),-b,b,'Albero',lambda x,d,a=alza: ribera(x,d)+a,.1)
p.draw('Gravel',0,0,0)


def banco(p, x, d, z, giro):
    """A park bench that looks along +v."""
    q = Marco(p,x,d,z,giro)
    for u in (-.27,.27):
        q.block(u,0.,.08,.05,.26,.17,'Hierro')
        q.block(u,-.12,.27,.04,.04,.24,'Hierro')
    for v in (-.09,0.,.09):
        q.block(0.,v,.175,.74,.075,.022,'Madera')
    for z_ in (.27,.36):
        q.block(0.,-.14,z_,.74,.022,.07,'Madera')


def sombrilla(p, x, d, z, tela, h=.98, r=.55):
    """A round table under a parasol, with chairs."""
    p.vertical(x,d,z,z+h,.016,'Lacado blanco',n=5)
    for i in range(8):
        a, b = tau*i/8, tau*(i+1)/8
        q = [(x+r*cos(t),d+r*sin(t),z+h-.16) for t in (a,b)]
        p.face([*q,(x,d,z+h+.06)],tela)
        p.face([(q[0][0],q[0][1],z+h-.22),(q[1][0],q[1][1],z+h-.22),q[1],q[0]],'Lona blanca')
    lathe(p,x,d,[(z+.3,.24),(z+.325,.24)],'Lacado blanco',12)
    for i in range(3):
        t = Marco(p,x,d,z,2.1*i+.5)
        t.block(0.,-.4,.17,.17,.17,.025,'Madera')
        t.block(0.,-.485,.29,.17,.022,.22,'Madera')
        for u in (-.07,.07):
            for v in (-.47,-.33):
                t.block(u,v,.08,.018,.018,.17,'Hierro')


def quiosco(p, x, d, giro):
    """The refreshment kiosk: eight sides with hatches and awnings under a tiled roof."""
    q = Marco(p,x,d,ribera(x,d),giro,1.12)
    aro = lambda pts, m, n=8: lathe(q,0.,0.,[(z,r/cos(pi/8)) for z,r in pts],m,n,pi/8)
    aro([(-.3,.92),(.07,.92)],'Losas')
    aro([(.07,.6),(.5,.6)],'Revoco cal')
    aro([(.5,.68),(.55,.68)],'Madera')
    aro([(.55,.44),(1.14,.44)],'Escaparate')
    aro([(1.14,.66),(1.3,.66)],'Revoco cal')
    for i in range(8):
        t = Marco(q,0.,0.,0.,pi/4*i)
        panel(t,-.17,.17,.15,.42,-.612,'Revoco ocre')
        t.block(.2485,-.575,.84,.06,.06,.62,'Lacado blanco')
        for j in range(5):
            u0, u1 = -.25+.1*j, -.15+.1*j
            k, m = 1.72, 'Lona blanca' if (i+j)%2 else 'Lona verde'
            t.face([(u0*k,-1.04,.9),(u1*k,-1.04,.9),(u1,-.63,1.1),(u0,-.63,1.1)],m)
            t.face([(u0*k,-1.04,.83),(u1*k,-1.04,.83),(u1*k,-1.04,.9),(u0*k,-1.04,.9)],m)
    aro([(1.27,.8),(1.32,.84),(1.52,.42)],'Teja clara')
    aro([(1.48,.3),(1.68,.3)],'Lacado blanco')
    aro([(1.67,.38),(1.7,.4),(1.92,.04)],'Teja clara')
    lathe(q,0.,0.,[(1.9,.03),(1.97,.05),(2.04,.012),(2.2,.004)],'Hierro',8)
    luces.append((q.punto(0.,-.62,.98),24.))
    for x_,d_,m in ((-1.75,.45,'Lona verde'),(-1.5,-1.,'Lona amarilla'),(1.8,.1,'Lona amarilla'),(-2.95,-.3,'Lona roja'),(1.45,-1.4,'Lona verde')):
        a, b, _ = q.punto(x_,d_)
        sombrilla(p,a,b,ribera(a,b)+.01,m)


p = city_parts()
QUIOSCO = (5.1,-53.8)
quiosco(p,*QUIOSCO,.1)
for s,o in ((23.5,1.15),(30.2,1.15),(36.,1.15)):
    x, d, a = CAMINO.en(s,o)
    banco(p,x,d,ribera(x,d),a)
for s,o,w in ((6.4,.95,22.),(14.2,-.95,22.),(20.2,1.,22.),(26.6,1.,22.),(33.2,1.,22.),(40.,1.,22.)):
    x, d, _ = CAMINO.en(s,o)
    farola(p,x,d,ribera(x,d),1.25,w,1.35)
for s,o,w in ((6.,-.7,22.),(12.4,.7,0.),(18.6,-.7,16.)):
    x, d, _ = VEREDA.en(s,o)
    farola(p,x,d,ribera(x,d),1.25,w,1.35)
for u,v in ((-1.4,-2.2),(-1.4,2.2)):
    x, d, _ = puente.punto(u,v)
    farola(p,x,d,0.,1.05,15.,1.3)
for c in (*np.arange(DP+2.2,D1-.6,2.),*np.arange(DP-2.2,D0+.6,-2.)):      # lamps on the quay
    x, d, _ = SUR.en(float(c),1.05)
    farola(p,x,d,0.,.92,13.,1.15)
for c in (*np.arange(D0-3.,12.,-3.4),*np.arange(D1+3.,SUR.largo-10.,3.4)):
    x, d, _ = SUR.en(float(c),2.6)
    if vista(x,d,.5):
        farola(p,x,d,suelo(x,d),.92,11. if abs(x) < 22. else 0.,1.15)
for s in np.arange(2.5,FRENTE.largo-3.,3.1):
    x, d, _ = FRENTE.en(float(s),-.2)
    farola(p,x,d,suelo(x,d)+.05,1.,12. if abs(x) < 20. and int(s/3.1)%2 else 0.,1.1)
p.draw('Quiosco y farolas',0,0,0)

# --- Plants -----------------------------------------------------------------------------------------------------------
group('17  •  Arboleda')
vivo = Random(1533)
hojas = Batch([foliage('Hoja '+h,h) for h in
               ('38563a','4f7040','6b8a4e','87a35e','a7bb74', '52773e','719a48','93b45a','b8cc78', '2f5638','487645','6b9352','8fae64', '24402d','355539','4a6a44',
                '7d8f6a','97a884','b3bf9e', '6f8a54','8fa56c','b5bd86','dba6b4','eac6cb', '5f7d3c','86993f','adb35a','cdbb70','e0cf94', '4f8a3f','76ae52','a2cc6d', '4d7a3c','6b9448','93ad5c')])
flor = Batch([foliage('Flor '+h,h) for h in ('47743c','f6efe0','d8402f','f4c653','a98fdc','c9b4f0','7f60c0','e58fb0')])
ramas = city_parts()
ENCINA, ALAMO, PINO, CIPRES, OLIVO, TARAY, JUNCO, CAMALOTE, PALMA = (0,1,2,3,4), (5,6,7,8), (9,10,11,12), (13,14,15), (16,17,18), (19,20,21), (24,25,26,27), (29,30,31), (32,33,34)
FRESNO = (1,5,6,7,3)


def ramo(p, r, h, tono, n, hoja=.78, extra=3):
    """Leaves round the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+vivo.uniform(-.4,.4), vivo.uniform(-.85,1.)
        fuera, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        punta = p+fuera*r*sqrt(1-.8*u*u)+up*h*u
        pie = p.lerp(punta,1.08-hoja)
        medio, t = pie.lerp(punta,.52)+up*.1*h*hoja, lado*r*hoja*vivo.uniform(.2,.33)
        hojas.face([pie,medio-t,punta,medio+t],vivo.choice(tono[1:] if u > .15 else tono[:2]))
        for _ in range(extra):
            q = p.lerp(punta,vivo.uniform(.35,1.05))
            e = q+(fuera*.3+lado*vivo.choice((-.42,.42))+up*vivo.uniform(-.3,.24))*r*hoja
            w = (e-q).cross(up).normalized()*r*hoja*vivo.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*hoja
            hojas.face([q,m-w,e,m+w],vivo.choice(tono[1:] if u > -.1 else tono[:2]))


def nucleo(x, d, z, aros, tono, n=7):
    """The dark inside of a crown, rings of (height, radius)."""
    filas = [[xyz(x+r*vivo.uniform(.85,1.15)*cos(tau*j/n),d+r*vivo.uniform(.85,1.15)*sin(tau*j/n),z+h) for j in range(n)] for h,r in aros]
    for a,b in zip(filas,filas[1:]):
        for j in range(n):
            hojas.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tono)
    hojas.face(filas[-1],tono)


def arbol(x, d, z, h, tono=FRESNO, ancho=1., brazos=20, n=10, tronco=.32, hoja=.76):
    """A broad-leaved tree with a domed crown. tronco is the share of its height below the leaves."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.1),(x,d,z+(tronco+.14)*h),.026*h,'Corteza',.016*h,6)
    k = h*(1-tronco)*.33
    nucleo(x,d,z+(tronco+.36)*h,[(1.05*a*k,ancho*h*.17*sqrt(1-a*a)) for a in (-.9,-.45,.1,.6,.93)],tono[0],9)
    for j in range(brazos):
        t, a = (j+.5)/brazos, 2.4*j+vivo.uniform(-.2,.2)
        w = ancho*h*.31*sin(pi*(.24+.7*t))*(1. if j%3 else .74)
        c = x+w*cos(a), d+w*sin(a), z+h*(tronco+(.86-tronco)*t)
        if j%4 == 0:
            ramas.tube((x,d,z+(tronco+.08)*h),c,.011*h,'Corteza',.004*h,4)
        k = h*vivo.uniform(.17,.21)*(18/brazos)**.4
        ramo(xyz(*c),k*min(1.25,ancho),k,tono,n,hoja)
    span.finish()


encina = lambda x, d, z, h, brazos=52: arbol(x,d,z,h,ENCINA,1.4,brazos,11,.22,.7)
olivo = lambda x, d, z, h, brazos=12: arbol(x,d,z,h,OLIVO,1.25,brazos,8,.3,.7)


def alamo(x, d, z, h, pisos=100, ancho=1.):
    """A poplar, a spindle of leaves that point upwards."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.1),(x,d,z+.8*h),.018*h,'Corteza',.004*h,5)
    perfil = lambda t: h*.098*ancho*min(1.,2.6*(t+.14))*(1.07-t)**.62
    nucleo(x,d,z,[(h*(.12+.83*t),.66*perfil(t)) for t in (0.,.12,.35,.6,.84,.99)],ALAMO[0],7)
    k = (60/pisos)**.4
    for j in range(pisos):
        t, a = ((j+.5)/pisos)**.94, 2.4*j
        w = perfil(t)*vivo.uniform(.72,1.02)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.11+.85*t)),h*.078*k*(1.1-.5*t)*ancho**.5,h*.1*k,ALAMO,8,.72)
    span.finish()


def pino(x, d, z, h, brazos=17):
    """A stone pine: a bare stem and a broad, flat umbrella."""
    span = TreeSpan(x,d,z,hojas,ramas)
    a0, sesgo = vivo.uniform(0.,tau), vivo.uniform(-.07,.07)*h
    X, Z = x+sesgo, z+.66*h
    ramas.tube((x,d,z-.1),(X,d,Z),.024*h,'Corteza pino',.016*h,6)
    nucleo(X,d,z+.8*h,[(-.09*h,.2*h),(-.01*h,.33*h),(.08*h,.24*h),(.13*h,.08*h)],PINO[0],8)
    for j in range(brazos):
        t = sqrt((j+.5)/brazos)
        a, w = a0+2.4*j, .35*h*t
        c = X+w*cos(a), d+w*sin(a), z+h*(.87-.1*t*t)
        if j%3 == 1:
            ramas.tube((X,d,Z-.02*h),(c[0],c[1],c[2]-.04*h),.01*h,'Corteza pino',.004*h,4)
        ramo(xyz(*c),.14*h,.075*h,PINO,9,.8)
    span.finish()


def cipres(x, d, z, h, n=90):
    """A slender cypress. Its leaves lie close and point up."""
    r, giro = h*vivo.uniform(.085,.11), vivo.uniform(0.,tau)
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.1),(x,d,z+.12*h),.022*h,'Corteza',.018*h,5)
    perfil = lambda t: r*min(1.,(t+.05)/.2)**.6*(1.-max(0.,(t-.28)/.74)**1.7)+.006*h
    nucleo(x,d,z,[(h*(.06+.9*t),.84*perfil(t)) for t in (0.,.12,.35,.62,.95)],13,6)
    for j in range(n):
        t = ((j+.5)/n)**.86
        a, q = 2.39996*j+giro, perfil(t)*vivo.uniform(.9,1.08)
        p = xyz(x+q*cos(a),d+q*sin(a),z+h*(.05+.88*t))
        l, s = h*.13*vivo.uniform(.75,1.2)*(1.-.35*t), xyz(-sin(a),cos(a),0)*h*.028
        e = p+up*l+xyz(cos(a),sin(a),0)*l*vivo.uniform(.02,.2)
        m = p.lerp(e,.4)
        hojas.face([p,m-s,e,m+s],vivo.choice(CIPRES))
    span.finish()


def palmera(x, d, z, h, n=24):
    """A date palm: a scarred trunk and a round head of drooping fronds."""
    span = TreeSpan(x,d,z,hojas,ramas)
    ramas.tube((x,d,z-.05),(x,d,z+h),.05*h/1.6,'Corteza palma',.045*h/1.6,7)
    raiz, r = xyz(x,d,z+h), .42*max(h,1.5)
    for j in range(n):
        a, sube = 2.4*j, 1.15-1.8*(j+.5)/n
        fuera, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        eje_ = lambda t: raiz+fuera*r*t*(1.-.12*t)+up*r*(sube*t-.95*t*t)
        for i in range(7):                          # leaflets in pairs along the rib
            t = .12+.13*i
            p, q, l = eje_(t), eje_(t+.13), r*(.12,.2,.25,.26,.23,.18,.1)[i]
            for s in (-1,1):
                punta = eje_(min(1.04,t+.24))+lado*s*l-up*.4*l
                hojas.face([p,q,punta][::s],PALMA[(j+i+(s > 0))%3])
    span.finish()


def taray(x, d, z, h, rosa=.5, varas=13):
    """A tamarisk: many thin stems from one foot and a haze of fine leaves, pink where it flowers."""
    span = TreeSpan(x,d,z,hojas,ramas)
    for j in range(varas):
        a, w = 2.4*j+vivo.uniform(-.3,.3), h*(.12+.4*sqrt((j+.5)/varas))
        alto = h*(1.-.42*(w/(.52*h))**2)*vivo.uniform(.88,1.06)
        punta = xyz(x+w*cos(a),d+w*sin(a),z+alto)
        medio = xyz(x+.4*w*cos(a),d+.4*w*sin(a),z+.55*alto)
        if j%2 == 0:
            ramas.tube((x+.04*cos(a),d+.04*sin(a),z-.05),(x+.4*w*cos(a),d+.4*w*sin(a),z+.55*alto),.013*h,'Corteza',.007*h,4)
        for t,k in ((.25,.8),(.62,1.),(1.,.8)):
            tono = (20,21,22,23) if t > .5 and vivo.random() < rosa else TARAY
            ramo(medio.lerp(punta,t),.155*h*k,.15*h*k,tono,8,.7,4)
    span.finish()


def mata(x, d, z, h, tono=FRESNO, n=8, ancho=1.):
    """A shrub."""
    span = TreeSpan(x,d,z,hojas)
    for j in range(5):
        a, w = 2.4*j, .32*h*ancho*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .56)),.35*h*ancho,.32*h,tono,n,extra=2)
    span.finish()


def junco(x, d, z, h, n=11, tonos=JUNCO, b=.018, r=.17):
    """Sedge or tall grass."""
    span = TreeSpan(x,d,z,hojas)
    for _ in range(n):
        a, c, k = x+vivo.uniform(-r,r), d+vivo.uniform(-r,r)*.8, h*vivo.uniform(.55,1.15)
        pie, w = xyz(a,c,z-.05), xyz(1,vivo.uniform(-.6,.6),0)*b
        hojas.face([pie-w,pie+w,pie+up*k+xyz(vivo.uniform(-.1,.2)*k,vivo.uniform(-.1,.1)*k,0)],vivo.choice(tonos))
    span.finish()


def carrizo(x, d, z, h, n=9):
    """A stand of reeds: broad blades that bend, and feathery heads."""
    span = TreeSpan(x,d,z,hojas)
    for i in range(n):
        a, c, k, g = x+vivo.uniform(-.19,.19), d+vivo.uniform(-.15,.15), h*vivo.uniform(.7,1.1), vivo.uniform(0.,tau)
        pie, w, cae = xyz(a,c,z-.05), xyz(cos(g),sin(g),0)*.022, xyz(vivo.uniform(-.1,.34)*k,vivo.uniform(-.2,.14)*k,0)
        medio, tono = pie+up*.62*k+cae*.3, vivo.choice(JUNCO[:3])
        hojas.face([pie-w,pie+w,medio+w*.8,medio-w*.8],tono)
        hojas.face([medio-w*.8,medio+w*.8,pie+up*.95*k+cae],tono)
        if i%3 == 0:
            q = pie+up*vivo.uniform(1.08,1.3)*k+cae*.4
            hojas.face([medio-w*.3,medio+w*.3,q],27)
            l = xyz(cos(g),sin(g),0)*.034
            hojas.face([q-up*.05*k,q+up*.08*k-l,q+up*.27*k+cae*.12,q+up*.08*k+l],28)
    span.finish()


def florecilla(x, d, z, m, k=.05):
    """A flower head over two leaves."""
    a = vivo.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.05+.006*(len(flor.fs)%7))
    flor.face([q-s*1.1-up*.02,q-t*.8,q+s*1.1+up*.014,q+t*.8],0)
    q = q+up*vivo.uniform(.03,.06)
    flor.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+up*.02,q-s*.5+t*.62+up*.02],m)


def camalote(x, d, l, b, giro, n):
    """A drifting mat of water hyacinth: glossy round leaves and spikes of lilac flowers."""
    for i in range(n):
        a, r = 2.39996*i, sqrt((i+.5)/n)
        r *= 1.+.16*sin(3.*a*.41+giro*7.)+.1*vivo.uniform(-1.,1.)
        u, v = l*r*cos(a), b*r*sin(a)
        X, D = x+u*cos(giro)-v*sin(giro), d+u*sin(giro)+v*cos(giro)
        c, k = xyz(X,D,AGUA+.03), vivo.uniform(.12,.17)
        for j in range(4):
            g = 1.57*j+vivo.uniform(-.3,.3)
            f, e = xyz(cos(g),sin(g),0)*k, xyz(-sin(g),cos(g),0)*k*.62
            hojas.face([c,c+f*.62-e+up*.055,c+f*1.2+up*.085,c+f*.62+e+up*.055],vivo.choice(CAMALOTE))
        if i%5 < 3:
            alto, g = vivo.uniform(.17,.27), vivo.uniform(0.,pi)
            for t in (g,g+pi/2):
                w = xyz(cos(t),sin(t),0)*.052
                flor.face([c+up*.07,c+up*(.1+.45*alto)-w,c+up*(.1+alto),c+up*(.1+.45*alto)+w],vivo.choice((4,4,5,5,6)))


def plantado(que):
    """Hand over what has been planted so far."""
    if hojas.fs:
        hojas.flush('Crown clusters • '+que)['breeze'] = .32
    if flor.fs:
        flor.flush('Terrace flowers • '+que)['breeze'] = .2
    if ramas.vs:
        ramas.draw('Bark • '+que,0,0,0)
        ramas.__init__()


# The islands in the river: centre, half length and half width, bearing, tamarisks
ISLAS = [(-1.4,-11.8,5.4,1.35,-.16,3),(12.4,3.6,4.1,1.1,-.08,4),(17.2,-12.6,4.6,1.6,-.2,6),(6.6,-25.6,5.3,1.75,-.1,7),(17.4,-31.6,3.4,1.3,-.05,3),(-14.6,6.4,4.1,1.,-.06,3),(-17.6,-9.6,4.6,1.5,-.2,5),(-4.7,9.6,2.3,.62,-.12,1),
         (-18.8,-26.,3.4,1.3,-.3,4),(11.6,-39.6,2.3,.75,.12,1),(6.9,12.2,2.,.52,-.1,0),(21.6,9.4,3.6,.9,-.02,2)]


def lejos_isla(x, d, solo=None):
    """1 on the edge of the nearest island, 0 in its middle."""
    r = np.full(np.shape(x),9.)
    for k,(a,b,l,h,g,_) in enumerate(ISLAS):
        if solo is None or solo == k:
            u, v = (x-a)*cos(g)+(d-b)*sin(g), (d-b)*cos(g)-(x-a)*sin(g)
            r = np.minimum(r,np.hypot(u/l,(v-.25*h*np.sin(1.1*u+k))/(h*(1.+.2*np.sin(1.4*u+2.*k)))))
    return r


arena = lambda x, d: AGUA-.24+.44*suave((1.22-lejos_isla(x,d))/.9)
malla('Fine shingle',np.arange(-26.,26.,.2),np.arange(-43.,15.,.2),lambda x,d: arena(x,d)+.025*ruido(x,d,1.3,8),lambda x,d: lejos_isla(x,d) < 1.3,'Arena')


def bajo_puente(x, d, mas=.25):
    """Is this under the bridge, or within mas of it?"""
    e, f = x-CERCA[0], d-CERCA[1]
    return abs(f*cos(RUMBO)-e*sin(RUMBO)) < MEDIO+mas and -1. < e*cos(RUMBO)+f*sin(RUMBO) < LARGO+1.5


for k,(a,b,l,h,g,tarayes) in enumerate(ISLAS):
    lugar = lambda u,v: (a+u*cos(g)-v*sin(g),b+u*sin(g)+v*cos(g))
    puestos = []
    for i in range(tarayes*3):
        u, v = l*vivo.uniform(-.62,.62), h*vivo.uniform(-.1,.42)
        x, d = lugar(u,v)
        if len(puestos) < tarayes and not bajo_puente(x,d,1.) and all(hypot(x-e,d-f) > 1.5 for e,f in puestos):
            puestos.append((x,d))
            taray(x,d,float(arena(x,d)),vivo.uniform(1.15,1.75),vivo.choice((.8,.65,.3)))
    for i in range(round(26*l*h)):                  # reeds on the side of the current, sedge and bare sand on the other
        e, r = 2.39996*i, sqrt((i+.5)/(26*l*h))
        u, v = l*.96*r*cos(e), h*.96*r*sin(e)
        x, d = lugar(u,v)
        q = float(lejos_isla(x,d,k))
        if q > 1.02 or bajo_puente(x,d) or (v < -.3*h and vivo.random() < .72):
            continue
        z = float(arena(x,d))
        if v > -.1*h and vivo.random() < .62 or q > .82 and vivo.random() < .4:
            carrizo(x,d,z,vivo.uniform(.5,.86))
        else:
            junco(x,d,z,vivo.uniform(.18,.4),10,(3,4,24,25,26,21))
plantado('islas')
for x,d,l,b,g,n in ((8.8,7.6,2.2,.6,-.12,140),(6.2,5.9,.7,.3,.2,22),(-7.6,3.2,1.8,.55,.1,105),(-5.6,2.2,.6,.28,.3,18),(4.4,-15.8,1.7,.6,-.25,110),(6.9,-14.4,.8,.34,.1,28),(11.6,-18.8,2.6,.75,.1,180),(8.7,-20.,.6,.3,0.,16),(-12.6,-18.,2.4,.8,-.2,170),(-9.9,-19.6,.8,.34,.2,28),
                    (.4,-36.2,2.9,.95,.14,215),(3.9,-37.4,1.,.45,-.2,42),(-2.7,-34.6,.7,.34,.1,22),(14.6,-37.2,2.1,.7,-.1,140),(-13.6,13.4,2.,.5,0.,90),(16.4,14.,2.2,.55,0.,100),(18.9,13.4,.7,.3,0.,16),(-20.,-19.,2.4,.8,.1,150)):
    camalote(x,d,l,b,g,n)
plantado('camalote')

# Trees and reeds of the far bank
def libre(x, d, r):
    return solares.fits(x,d,2*r,2*r,0.) and not bajo_puente(x,d,r)


for x,d,h in ((-3.9,21.6,2.3),(-2.6,23.4,2.),(-4.4,24.6,2.2),(6.9,21.4,2.4),(8.5,22.7,2.1),(9.9,20.9,2.3),(7.5,24.6,2.),(-1.,25.6,1.9),(5.8,25.4,1.9)):
    if libre(x,d,.3):
        palmera(x,d,suelo(x,d),h)
s = 4.
while s < SUR.largo-6.:                             # the green slopes on either side of the quay, planted in groups
    if D0-1. < s < D1+1.:
        s = D1+1.
    que = vivo.choice(('alamos','fresnos','fresnos','matas','claro','claro'))
    largo = vivo.uniform(1.6,2.8) if que == 'alamos' else vivo.uniform(1.8,4.2)
    e = s
    while e < s+largo and que != 'claro' and not D0-1. < e < D1+1.:
        x, d, _ = SUR.en(e,vivo.uniform(1.1,2.6))
        if vista(x,d,1.5):
            z = suelo(x,d)-.04
            if que == 'alamos':
                alamo(x,d,z,vivo.uniform(2.3,3.3),34,1.45)
            elif que == 'fresnos':
                arbol(x,d,z,vivo.uniform(1.1,2.),FRESNO,1.2,16,9)
            else:
                mata(x,d,z,vivo.uniform(.4,.85),vivo.choice((FRESNO,TARAY,ENCINA)),9,1.25)
        e += vivo.uniform(.55,.8) if que == 'alamos' else vivo.uniform(.9,1.6) if que == 'fresnos' else vivo.uniform(.5,1.)
    s += largo+vivo.uniform(.2,1.)
for s in np.arange(4.,SUR.largo-6.,.24):            # and reeds along the water, thick here and thin there
    x, d, _ = SUR.en(float(s),vivo.uniform(-.25,.5))
    if vista(x,d,1.) and not D0+.1 < s < D1-.1 and vivo.random() < .62+1.1*float(ruido(x,d,.35,21)):
        carrizo(x,d,AGUA+.05,vivo.uniform(.4,.85),6)
for _ in range(700):                                # tufts and flowers in the grass
    s, o = vivo.uniform(4.,SUR.largo-6.), vivo.uniform(.7,2.8)
    x, d, _ = SUR.en(s,o)
    if vista(x,d,1.) and not D0-.2 < s < D1+.2:
        junco(x,d,suelo(x,d)-.03,vivo.uniform(.12,.3),7,(1,2,3,26,27),.018,.2)
        if vivo.random() < .3:
            florecilla(x,d,suelo(x,d)-.02,vivo.choice((1,3,2)),vivo.uniform(.045,.07))
for s,h in ((D0-.5,1.5),(D0-1.4,1.2),(D1+.6,1.5),(D1+1.6,1.1)):      # tamarisks where the quay wall ends
    x, d, _ = SUR.en(s,.9)
    taray(x,d,suelo(x,d)-.05,h,.6,12)
for _ in range(900):                                # the gardens on the slopes of the Alcazaba
    x, d = vivo.uniform(-31.,-7.6), vivo.uniform(22.6,40.)
    k, r = float(cerro(x,d)), vivo.random()
    muro = min(bd._apart(MURO,x,d)[0],bd._apart([(-13.4,28.4),(-17.,26.9),(-22.,26.1),(-28.,26.),(-36.,27.)],x,d)[0])
    if k < .12 or muro < .85 or not libre(x,d,.5) or hypot(x-ESP[0],d-ESP[1]) < 1.7 or any(hypot(x-a[0],d-a[1]) < 1.7 for a,*_ in focos) or (d < 30. and vivo.random() < .35):
        continue
    z, arriba = suelo(x,d), k > 2.45
    h = vivo.uniform(1.5,2.3) if r < .3 else vivo.uniform(1.3,2.) if r < .45 else vivo.uniform(.8,1.15)
    if arriba and d > 34. and r > .45:
        continue
    solares.reserve(x,d,.55*h if r < .3 else .34*h if r < .45 else .8*h,.55*h if r < .3 else .34*h if r < .45 else .8*h,fixed=True)
    pino(x,d,z,h,13) if r < .3 else cipres(x,d,z,h,70) if r < .45 else olivo(x,d,z,h,10) if r < .8 else arbol(x,d,z,h*1.3,vivo.choice((FRESNO,ENCINA)),1.15,13,9)
for s in np.arange(1.,FRENTE.largo-1.,1.5):         # and street trees along the avenue
    x, d, _ = FRENTE.en(float(s),-2.35)
    if libre(x,d,.35) and vista(x,d,1.) and vivo.random() < .8:
        arbol(x,d,suelo(x,d),vivo.uniform(1.05,1.4),(1,2,3,3),1.,11,9,.4)
plantado('ciudad')

# The near bank: poplars on the left, holm oaks on the right, tamarisks and reeds at the water
for x,d,h in ((-13.9,-46.2,5.6),(-15.2,-45.,6.5),(-16.5,-43.9,5.8),(-17.9,-42.5,6.4),(-19.6,-41.4,5.9),(15.,-52.2,5.6),(16.3,-51.9,6.4),(17.7,-52.,5.7)):
    alamo(x,d,ribera(x,d),h)
for x,d,h in ((9.4,-60.4,2.8),(13.2,-58.8,2.5),(16.6,-55.2,2.9),(19.8,-58.,3.),(15.6,-63.2,2.9),(-14.9,-64.4,2.9),(-20.4,-49.,2.8),(2.6,-67.8,2.9),(-4.4,-65.8,2.9),(8.4,-70.,3.)):
    encina(x,d,ribera(x,d),h)
for u,v,h in ((-2.4,-4.4,1.6),(-.6,-6.2,1.7),(-2.,4.6,1.7),(-4.4,3.9,1.5),(.2,-3.4,1.3)):
    x, d, _ = puente.punto(u,v)
    olivo(x,d,ribera(x,d),h,14)
s = 10.
while s < NORTE.largo-6.:
    x, d, _ = NORTE.en(s,vivo.uniform(-.25,.3))
    if vista(x,d,1.) and not bajo_puente(x,d,.3) and not -2.4 < x < 4.2:
        r = vivo.random()
        if r < .6:
            for _ in range(vivo.randint(2,4)):
                e, f = x+vivo.uniform(-.4,.4), d+vivo.uniform(-.25,.3)
                carrizo(e,f,AGUA+.05,vivo.uniform(.5,.85))
        elif r < .72 and abs(x-3.) > 4.:
            X, D, _ = NORTE.en(s,1.1)
            taray(X,D,ribera(X,D),vivo.uniform(.9,1.4),.7,11)
    s += vivo.uniform(.5,1.3)
prado = lambda x, d: vista(x,d,.5) and NORTE.cerca(x,d)[0] > .8 and min(abs(CAMINO.cerca(x,d)[0]),abs(VEREDA.cerca(x,d)[0])+.25,abs(SALIDA.cerca(x,d)[0]),abs(SENDA.cerca(x,d)[0])+.3) > .8 and hypot(x-QUIOSCO[0],d-QUIOSCO[1]) > 3.4 and not .02 < float(dentro(x,d)) < .5
for _ in range(2700):                               # the meadow: tufts, daisies, poppies
    x, d = vivo.uniform(-23.,23.), vivo.uniform(-67.,-38.)
    if prado(x,d):
        z = ribera(x,d)
        junco(x,d,z,vivo.uniform(.09,.2),8,(1,2,3,4,26,27),.015,.14)
        if vivo.random() < .25:
            florecilla(x,d,z,vivo.choice((1,1,3,2)),vivo.uniform(.035,.05))
for x,d,l,b,m in ((-1.4,-57.2,1.5,.6,2),(9.4,-58.,1.4,.6,1),(1.2,-60.6,1.7,.6,3),(-15.2,-55.,1.2,.9,2),(12.4,-53.6,1.5,.4,2),(-18.,-47.2,1.2,.6,1),(18.4,-55.6,1.5,.5,3),(-9.4,-64.6,1.6,.7,2),(6.6,-61.6,1.4,.5,2),(-21.6,-53.,1.,1.,3)):
    for _ in range(round(130*l*b+30)):              # drifts of flowers
        X, D = x+vivo.gauss(0.,.5)*l, d+vivo.gauss(0.,.5)*b
        if prado(X,D):
            florecilla(X,D,ribera(X,D),m if vivo.random() < .85 else 1,vivo.uniform(.045,.07))
plantado('ribera')

# --- Life on the river ------------------------------------------------------------------------------------------------
group('18  •  En el río')
cosas = Random(1910)
ESTELAS = []                                        # boats under way, for their wakes


def ciguena(q, u, v, z, k=1., giro=0., posada=True):
    """A white stork on its long red legs, or one that sits on the nest."""
    b = Marco(q,u,v,z-(0. if posada else .14*k),giro,k)
    if posada:
        b.tube((.01,.014,0.),(.01,.0,.2),.008,'c8553a',n=4)
        b.tube((-.015,-.014,0.),(-.005,.0,.2),.008,'c8553a',n=4)
    b.tube((-.09,0.,.19),(.07,0.,.25),.038,'Pluma',.047,7)
    b.tube((-.18,0.,.165),(-.04,0.,.21),.014,'Sombra',.038,5)
    b.tube((.06,0.,.25),(.095,0.,.37),.017,'Pluma',.013,5)
    b.vertical(.1,0.,.355,.4,.021,'Pluma',.018,n=6)
    b.tube((.105,0.,.378),(.215,0.,.35),.011,'c8553a',.003,4)


def garza(q, u, v, z, k=1., giro=0., m='Pluma'):
    """An egret, or a heron in grey, with its neck drawn into an S."""
    b = Marco(q,u,v,z,giro,k)
    for s in (-1,1):
        b.tube((s*.012,s*.012,0.),(0.,0.,.17),.006,'Sombra',n=4)
    b.tube((-.13,0.,.15),(.05,0.,.21),.02,m,.04,6)
    b.tube((.04,0.,.21),(.085,0.,.27),.017,m,.012,5)
    b.tube((.085,0.,.27),(.055,0.,.33),.012,m,.01,5)
    b.tube((.055,0.,.33),(.1,0.,.375),.01,m,.015,5)
    b.tube((.1,0.,.372),(.18,0.,.355),.007,'Lona amarilla',.002,4)


def nido(q, u, v, z, k=1., n=2):
    """A stork's nest of sticks."""
    lathe(q,u,v,[(z,.16*k),(z+.1*k,.25*k),(z+.16*k,.24*k),(z+.12*k,.12*k)],'Madera vieja',11)
    for i in range(12):
        a = 2.4*i
        q.tube((u+.2*k*cos(a),v+.2*k*sin(a),z+.07*k),(u+.27*k*cos(a+.7),v+.27*k*sin(a+.7),z+.14*k),.012*k,'Madera',n=3)
    for i in range(n):
        ciguena(q,u+(.05-.12*i)*k,v,z+.12*k,1.15*k,(.4,2.9)[i],i == 0)


p = city_parts()
for i,u,v,que in ((0,-.52,-.62,'c'),(0,.34,-.7,'g'),(0,.86,-.2,'z'),(1,-.5,-.66,'c'),(1,.12,-.72,'g'),(1,.66,-.5,'c'),(2,-.9,-.1,'c'),(2,-.2,-.72,'z'),(2,.36,-.66,'g'),(3,-.46,-.68,'c'),(3,-.06,-.8,'g'),(3,.24,-.62,'c'),(3,.7,-.44,'z'),
                  (4,-.4,-.7,'c'),(4,.3,-.62,'g'),(5,-.44,-.66,'g'),(5,.2,-.74,'c'),(5,.72,-.36,'g'),(6,-.5,-.6,'c'),(6,.4,-.66,'z'),(7,-.5,-.6,'c'),(7,.42,-.7,'g'),(8,-.3,-.7,'z'),(8,.4,-.6,'g'),(9,-.4,-.6,'c'),(9,.5,-.6,'g'),(10,-.4,-.66,'c'),(10,.4,-.7,'g'),(11,-.5,-.6,'g')):
    a, b, l, h, g, _ = ISLAS[i]                     # storks, egrets and grey herons on the sandy side of every island
    x, d = a+u*l*cos(g)-v*h*sin(g), b+u*l*sin(g)+v*h*cos(g)
    z, k, giro = max(float(arena(x,d)),AGUA-.04), .9*1.3-.004*b, cosas.choice((.3,2.7,.1,2.9))+cosas.uniform(-.2,.2)
    if que == 'c':
        ciguena(p,x,d,z,k*.96,giro)
    else:
        garza(p,x,d,z,k,giro,'Pluma' if que == 'g' else 'Garza')
nido(p,CX,CD,ciudad.ground(CX,CD)+4.93,.95)          # a nest on the roof of the cathedral tower
p.draw('Cigüeñas y garzas',0,0,0)


def persona(p, x, d, z, giro, h=.42, ropa=None, paso=.09, gorro=None, lleva=None, falda=None):
    """Someone on foot who looks along +v of their own axes."""
    q, ropa = Marco(p,x,d,z,giro,h), ropa or cosas.choice(ROPA)
    calzon = cosas.choice(('39424f','5c4a3a','4a595f','6d5a41','2f3a4c'))
    for s in (-1,1):
        q.tube((s*.055,s*paso,.03),(s*.045,0.,.48),.042,'Piel' if falda else calzon,.058,5)
        q.block(s*.055,s*paso+.03,.02,.07,.15,.04,'Madera vieja')
        mano = (s*.13,.16,.62) if lleva else (s*.165,-s*paso*1.1+.05,.47)
        q.tube((s*.12,0.,.78),(s*.165,.03,.62),.032,ropa,.028,4)
        q.tube((s*.165,.03,.62),mano,.026,'Piel',.022,4)
    if falda:
        q.vertical(0.,0.,.24,.56,.17,falda,.095,n=8)
    q.vertical(0.,0.,.44,.82,.1,ropa,.132,n=8)
    q.vertical(0.,0.,.81,.86,.045,'Piel',n=6)
    q.vertical(0.,.012,.85,.985,.058,'Piel',.066,n=7)
    if gorro:
        q.vertical(0.,0.,.945,.965,.14,gorro,.135,n=10)
        q.vertical(0.,0.,.965,1.05,.075,gorro,.06,n=8)
    else:
        q.vertical(0.,-.012,.9,1.02,.076,cosas.choice(PELO),.05,n=7)
    if lleva:
        lleva(q)
    return q


def sentado(p, x, d, z, giro, h=.42, ropa=None, gorro=None, suelo_=False):
    """Someone who sits at height z and looks along +v. suelo_ stretches the legs on the grass."""
    q, ropa = Marco(p,x,d,z,giro,h), ropa or cosas.choice(ROPA)
    calzon = cosas.choice(('39424f','5c4a3a','4a595f','6d5a41'))
    for s in (-1,1):
        q.tube((s*.055,0.,.05),(s*.06,.25,.13 if suelo_ else .06),.056,calzon,.048,5)
        q.tube((s*.06,.25,.13 if suelo_ else .06),(s*.06,.46 if suelo_ else .24,.03 if suelo_ else -.24),.042,calzon,.034,5)
        q.tube((s*.12,0.,.4),(s*.1,.24,.26),.03,ropa,.024,4)
    q.vertical(0.,0.,.0,.43,.105,ropa,.13,n=8)
    q.vertical(0.,.01,.43,.6,.05,'Piel',.066,n=7)
    if gorro:
        q.vertical(0.,0.,.56,.58,.14,gorro,.135,n=10)
        q.vertical(0.,0.,.58,.66,.075,gorro,.06,n=8)
    else:
        q.vertical(0.,-.012,.5,.63,.076,cosas.choice(PELO),.05,n=7)


def ciclista(p, x, d, z, curso, k=.46, ropa=None):
    """Someone on a bicycle. curso is the way ahead."""
    q, ropa = Marco(p,x,d,z,curso,k), ropa or cosas.choice(('d2402f','f1b92f','2f73b5','4a9a55','eff0ea','e2703a'))
    r, cuadro = .2, cosas.choice(('c9503f','3f6a8f','eff0ea','2b2d36','4a9a55'))
    for u in (-.33,.33):
        for i in range(10):
            a, b = tau*i/10, tau*(i+1)/10
            q.tube((u+r*cos(a),0.,r+r*sin(a)),(u+r*cos(b),0.,r+r*sin(b)),.02,'Goma',n=4)
        for i in range(3):
            q.tube((u+r*cos(pi*i/3),0.,r+r*sin(pi*i/3)),(u-r*cos(pi*i/3),0.,r-r*sin(pi*i/3)),.005,'Lacado blanco',n=3)
    for a,b in (((-.33,0.,.2),(-.12,0.,.5)),((-.12,0.,.5),(0.,0.,.2)),((-.33,0.,.2),(0.,0.,.2)),((0.,0.,.2),(.24,0.,.5)),((-.12,0.,.5),(.24,0.,.5)),((.33,0.,.2),(.23,0.,.62))):
        q.tube(a,b,.016,cuadro,n=4)
    q.tube((.24,-.14,.64),(.24,.14,.64),.013,'Hierro',n=4)
    for s in (-1,1):
        q.tube((-.12,s*.045,.56),(.05+s*.04,s*.06,.36+s*.05),.05,'39424f',.04,5)
        q.tube((.05+s*.04,s*.06,.36+s*.05),(s*.08,s*.06,.12+s*.07),.036,'39424f' if s > 0 else 'Piel',.028,5)
        q.tube((.03,s*.11,.94),(.23,s*.13,.67),.03,ropa,.022,4)
    q.tube((-.12,0.,.56),(.04,0.,.96),.09,ropa,.12,7)
    q.tube((.05,0.,.97),(.09,0.,1.16),.055,'Piel',.06,7)
    lathe(q,.085,0.,[(1.09,.075),(1.16,.075),(1.21,.03)],cosas.choice(('Lona blanca','Lona roja','Lona amarilla')),8,stretch=.85)


def casco(q, l, b, alto, costado, dentro_='Madera', borde='Madera vieja', n=12, popa=.55):
    """An open wooden hull along u with its bow at +u, sheer line, floor and gunwale."""
    est = []
    for i in range(n+1):
        t = i/n
        w = b/2*min(1.,(popa+(1-popa)*min(1.,t/.32)))*(1.-max(0.,(t-.5)/.5)**2.3)
        est.append(((t-.5)*l,max(.012,w),alto*(1.+.5*max(0.,(t-.55)/.45)**2+.16*max(0.,(.3-t)/.3)**2)))
    for (u,w,h),(U,W,H) in zip(est,est[1:]):
        for s in (-1,1):
            f = lambda pts: q.face(pts if s < 0 else pts[::-1],costado)
            f([(u,s*.62*w,-.07),(U,s*.62*W,-.07),(U,s*W,H),(u,s*w,h)])
            g = [(u,s*(w-.02),h-.004),(U,s*max(.004,W-.02),H-.004),(U,s*.55*W,.05),(u,s*.55*w,.05)]
            q.face(g if s < 0 else g[::-1],dentro_)
            c = [(u,s*(w+.014),h),(U,s*(W+.014),H),(U,s*max(.002,W-.024),H+.004),(u,s*max(.002,w-.024),h+.004)]
            q.face(c if s < 0 else c[::-1],borde)
            e = [(u,s*(w+.014),h-.03),(U,s*(W+.014),H-.03),(U,s*(W+.014),H),(u,s*(w+.014),h)]
            q.face(e if s < 0 else e[::-1],borde)
        q.face([(u,-.55*w,.05),(U,-.55*W,.05),(U,.55*W,.05),(u,.55*w,.05)],dentro_)
    u, w, h = est[0]
    q.face([(u,w,h),(u,-w,h),(u,-.62*w,-.07),(u,.62*w,-.07)],costado)
    q.face([(u+.012,-w+.02,h),(u+.012,w-.02,h),(u+.012,.55*w,.05),(u+.012,-.55*w,.05)],dentro_)


def barca(p, x, d, giro, k=1.5, m='Casco verde', gente_=2, estela=1.):
    """A rowing boat, its oars dipped, with someone rowing and company in the stern."""
    q = Marco(p,x,d,AGUA,giro,k)
    casco(q,1.55,.52,.17,m)
    for u in (-.42,-.02,.36):
        q.block(u,0.,.12,.1,.42 if u < .2 else .34,.02,'Madera')
    for s in (-1,1):
        if gente_:
            q.tube((-.14,s*.1,.29),(.1,s*.74,.015),.011,'Madera',n=5)
            q.face([(.07,s*.66,.05),(.12,s*.64,.05),(.17,s*.88,-.02),(.1,s*.9,-.02)][::s],'Lona blanca')
            q.block(.0,s*.27,.19,.03,.03,.05,'Hierro')
        else:
            q.tube((-.5,s*.1,.15),(.5,s*.07,.16),.011,'Madera',n=5)
    if gente_:
        f = Marco(q,0.,0.,.13,0.,1.)
        sentado(f,-.0,0.,0.,pi/2,.42,'eff0ea','Paja')
        if gente_ > 1:
            sentado(f,-.44,0.,0.,-pi/2,.42,cosas.choice(('c9503f','e2ad55')),'Paja')
        if gente_ > 2:
            sentado(f,.37,0.,0.,pi/2,.36,'3f6a8f')
    if estela:
        ESTELAS.append((x+.6*k*cos(giro),d+.6*k*sin(giro),giro,1.4*k,.22*k,.8*estela))


def piragua(p, x, d, giro, m, k=1.35):
    """A racing canoe with someone at the paddle."""
    q = Marco(p,x,d,AGUA,giro,k)
    est = [(-.72,.012,.1),(-.45,.06,.075),(-.13,.095,.066),(.13,.095,.066),(.45,.06,.078),(.73,.012,.11)]
    for (a,b,h),(A,B,H) in zip(est,est[1:]):
        q.face([(a,-b,h),(a,-.5*b,-.03),(A,-.5*B,-.03),(A,-B,H)],m)
        q.face([(a,b,h),(A,B,H),(A,.5*B,-.03),(a,.5*b,-.03)],m)
        q.face([(a,-b,h),(A,-B,H),(A,0.,H+.028),(a,0.,h+.028)],m)
        q.face([(a,0.,h+.028),(A,0.,H+.028),(A,B,H),(a,b,h)],m)
    lathe(q,-.03,0.,[(.09,.07),(.112,.066)],'Sombra',10,stretch=.8)
    ropa = cosas.choice(('f1b92f','eff0ea','d2402f','4a9a55'))
    q.vertical(-.05,0.,.09,.265,.05,ropa,.062,n=8)
    q.vertical(-.045,0.,.26,.345,.028,'Piel',.032,n=7)
    q.vertical(-.045,0.,.315,.365,.038,cosas.choice(PELO),.024,n=7)
    s = cosas.choice((-1,1))
    a, b = (.1,-.29,.225-.09*s), (.1,.29,.225+.09*s)
    q.tube(a,b,.008,'Hierro',n=4)
    for e,t in ((a,-1),(b,1)):
        q.block(e[0],e[1]+t*.05,e[2]+t*s*.016,.045,.12,.014,'Lona blanca')
    for t in (-1,1):
        q.tube((-.045,t*.06,.24),(.09,t*.13,.225+.04*s*t),.018,ropa,.014,4)
    ESTELAS.append((x+.6*k*cos(giro),d+.6*k*sin(giro),giro,1.3*k,.1*k,1.))


p = city_parts()
barca(p,4.7,2.9,2.75,1.6,'Casco verde',3)
barca(p,-9.4,-25.4,.5,1.65,'Casco azul',2)
for x,d,g,m in ((9.6,-7.4,2.9,'Lona roja'),(11.4,-6.1,2.86,'Lona amarilla'),(14.8,-23.4,.35,'Lona amarilla'),(-14.2,-1.6,.3,'Lona roja'),(-6.6,-41.6,.2,'Lona amarilla')):
    piragua(p,x,d,g,m)
x, d, a = SUR.en(D1-3.1,-1.35)                      # two at the landing of the town
barca(p,x-.4,d+.1,a+.04,1.25,'Casco azul',0,0.)
barca(p,x+2.,d-.3,a-.1,1.25,'Casco rojo',0,0.)
q = Marco(p,1.,-50.,AGUA+.2,0.)                     # and a jetty on our side, shaped like a T
for i in range(13):
    q.block(0.,.2*i,.05*max(0.,2.-i),.74,.185,.04,'Madera')
for i in range(20):
    q.block(-2.+.205*(i+.5),2.85,0.,.19,.7,.04,'Madera')
for u in (-1.9,.1,2.):
    for v in (2.55,3.15):
        q.vertical(u,v,-.8,.3,.04,'Madera vieja',n=6)
        q.vertical(u,v,.3,.34,.05,'Lona blanca',n=6)
for u,v,a,m in ((-1.5,4.2,.62,'Casco rojo'),(.6,4.35,.95,'Casco blanco'),(2.5,4.1,.5,'Casco verde'),(-1.9,1.5,.2,'Casco blanco'),(2.45,1.6,-.24,'Casco azul')):
    x, d, _ = q.punto(u,v)
    barca(p,x,d,a,1.35,m,0,0.)


def cana(f):
    """A fishing rod held out over the water."""
    f.tube((.12,.16,.6),(.1,1.9,1.55),.014,'Madera',.005,4)
    f.tube((.1,1.9,1.55),(.1,2.15,-.35),.003,'Lona blanca',n=3)


x, d, z = q.punto(-.62,-.35)
farola(p,x,d,ribera(x,d),1.2,20.,1.3)
X, D, Z = q.punto(.35,2.95,.02)
persona(p,X,D,Z,-.3,.44,'e2ad55',.03,'Paja',cana)
p.draw('Barcas y piraguas',0,0,0)

# --- People -----------------------------------------------------------------------------------------------------------
group('19  •  Gente')
p = city_parts()
for i in range(46):                                 # on the bridge, on both walks and in the middle
    u = 1.4+(LARGO-2.4)*(i+cosas.uniform(.1,.9))/46
    if abs(u-CENTRO) < .7:
        continue
    v, ida = cosas.choice((-.57,-.55,.56,.2,-.15)), cosas.random() < .5
    for k in range(cosas.choice((1,1,2,2))):
        x, d, z = puente.punto(u+.05*k,v+(.21*k if v < 0 else -.21*k),RASANTE)
        persona(p,x,d,z,RUMBO+(-pi/2 if ida else pi/2)+cosas.uniform(-.12,.12),cosas.uniform(.37,.43),None,cosas.uniform(.06,.12),cosas.choice((None,None,None,'Paja')),None,cosas.choice((None,None,None,'c9503f','f1e6d2','3f6a8f')))
for u,v,k in ((7.6,-.2,1),(9.1,-.05,1),(24.,.18,-1),(31.6,-.18,1),(46.5,.16,-1),(48.,.05,-1),(60.2,-.2,1)):
    x, d, z = puente.punto(u,v,RASANTE)
    ciclista(p,x,d,z,RUMBO+(0. if k > 0 else pi))
for s,o,k in ((8.6,-.2,1),(17.4,.2,1),(18.3,-.25,1),(22.4,.3,-1),(25.2,-.3,1),(29.,.2,-1),(29.7,-.12,-1),(35.,.1,1)):      # along the river path
    x, d, a = CAMINO.en(s,o)
    persona(p,x,d,ribera(x,d)+.05,a+(-pi/2 if k > 0 else pi/2),cosas.uniform(.42,.47),None,.1,cosas.choice((None,None,'Paja')),None,cosas.choice((None,None,'c9503f','e2ad55')))
for s,o,k in ((13.4,.1,-1),(27.4,.05,1),(33.4,-.2,1)):
    x, d, a = CAMINO.en(s,o)
    ciclista(p,x,d,ribera(x,d)+.05,a+(0. if k > 0 else pi),.52)
for s,o,k in ((3.,.1,1),(8.4,-.1,-1),(9.,.18,-1),(16.4,.05,1)):
    x, d, a = VEREDA.en(s,o)
    persona(p,x,d,ribera(x,d)+.06,a+(-pi/2 if k > 0 else pi/2),cosas.uniform(.42,.47))
for x,d,g,m,n in ((10.2,-53.2,.4,'Lona roja',3),(13.6,-54.2,-.3,'Lona amarilla',2),(-.4,-55.6,.2,'Lona azul',3),(-19.,-47.4,.7,'Lona roja',3),(.2,-60.8,-.2,'Lona roja',3),(-8.2,-66.6,.3,'Lona amarilla',2)):      # picnics on the grass
    q = Marco(p,x,d,ribera(x,d)+.035,g)
    q.block(0.,0.,.0,1.15,.9,.02,m)
    q.block(.12,.1,.06,.2,.15,.11,'Madera')
    for i in range(n):
        a = tau*i/n+.6
        X, D, _ = q.punto(.45*cos(a),.36*sin(a))
        sentado(p,X,D,ribera(X,D)+.05,g+a+pi/2,.45,suelo_=True)
f = Marco(p,*QUIOSCO,ribera(*QUIOSCO),.1,1.12)
for u,v,g in ((-.3,-1.12,0.),(.12,-1.2,.2),(-1.1,.6,-1.2)):
    x, d, _ = f.punto(u,v)
    persona(p,x,d,ribera(x,d)+.02,.1+g,.44)
for u,v in ((-1.75,.45),(-1.5,-1.),(1.8,.1),(-2.95,-.3),(1.45,-1.4)):
    x, d, _ = f.punto(u,v)
    for i in (0,1,2)[:cosas.choice((2,3))]:
        g = 2.1*i+.5
        sentado(p,x+.4*sin(g),d-.4*cos(g),ribera(x,d)+.2,g,.43)
for x,d,k in ((.2,21.,2),(4.4,20.8,3),(-2.,21.8,2),(5.9,22.6,2),(7.4,20.2,2),(-3.4,22.6,3),(1.4,20.6,1),(3.,20.4,2),(9.6,22.,2),(-4.2,20.9,1)):      # on the quay
    for i in range(k):
        persona(p,x+.22*i,d+.05*i,suelo(x,d)+.01,cosas.uniform(0.,tau),cosas.uniform(.36,.42),None,cosas.uniform(.03,.1),None,None,cosas.choice((None,None,'c9503f','3f6a8f')))
p.draw('Paseantes',0,0,0)
lejanos = []
for i in range(34):
    linea, o, s = (FRENTE,-.35,cosas.uniform(3.,FRENTE.largo-4.)) if i%3 else (SUR,3.4,cosas.choice((cosas.uniform(12.,D0-2.),cosas.uniform(D1+3.,SUR.largo-12.))))
    x, d, _ = linea.en(s,o)
    if vista(x,d,0.):
        lejanos.append((x,d,suelo(x,d)+(.06 if i%3 else .02),cosas.choice((1,2,2,3))))
strollers('Vecinos',18,lejanos,ROPA,.36)
for i,s in enumerate(np.arange(3.4,FRENTE.largo-3.,4.1)):
    x, d, a = FRENTE.en(float(s),-1.2 if i%2 else -1.76)
    if vista(x,d,1.):
        saloon('Coche',x,d,suelo(x,d)+.02-tyre_offset(.62),.62,a+(0. if i%2 else pi),('Lona blanca','3c5f86','b5452f','9aa3a6','e2ad55','39424f','Lona blanca','6d8f74','8e2f2a')[i%9])

# --- The water --------------------------------------------------------------------------------------------------------
group('09  •  Guadiana')


def espuma(x, d):
    """Where the water is white: behind the boats and round the piers."""
    f = np.zeros_like(x)
    for X,D,a,l,b,fuerza in ESTELAS:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        tras_ = np.maximum(e-l,0.)
        proa = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1+.4*l))*(e > 0)
        popa = .9*np.exp(-(t/(.7*b+.05*tras_))**2)*np.exp(-tras_/(1.2+.4*l))*(e > .97*l)
        f = np.maximum(f,.6*fuerza*np.maximum(proa,popa))
    for i in range(1,OJOS):
        X, D, _ = puente.punto(pilar(i),-MEDIO+.02,0.)
        f = np.maximum(f,.32*np.exp(-((np.hypot(x-X,d-D)-.28)/.09)**2))
    return f


w = bd._Graph(material('Fjord'))
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampa.elements[0].color, rampa.elements[1].color = color('4a6c74'),color('8fa9a6')
w.bs.inputs['Roughness'].default_value = .1
w.nt.nodes['Bump'].inputs['Distance'].default_value = .026
dato = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
tono = w.blend(w.math('MULTIPLY',dato('Remanso'),.42),w.bs.inputs['Base Color'].links[0].from_socket,color('b9cbc9'))
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',dato('Orilla'),.62),tono,color('b7a67c')))
blanco = w.math('MULTIPLY_ADD',dato('Espuma'),1.35,w.math('SUBTRACT',w.node('MapRange',w.noise(3.2,2.6),.3,.62).outputs[0],.95))
blanco = w.math('MINIMUM',w.math('DIVIDE',blanco,.36,clamp=True),w.math('MULTIPLY',dato('Espuma'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',blanco,w.bs.outputs[0],w.node('BsdfDiffuse',color('e9f0e8')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
rio = malla('Guadiana',np.arange(-54.,54.,.4),np.arange(-60.,26.,.4),lambda x,d: AGUA+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d),
            lambda x,d: (SUR.cerca(x,d)[0] < .7)&(NORTE.cerca(x,d)[0] < .7)&vista(x,d,4.),'Fjord')
co = np.empty(3*len(rio.data.vertices),np.float32)
rio.data.vertices.foreach_get('co',co)
co, ex, ey = co.reshape(-1,3), xyz(1.,0.,0.)-xyz(0.,0.,0.), xyz(0.,1.,0.)-xyz(0.,0.,0.)
x, d = (co[:,0]*e.x+co[:,1]*e.y for e in (ex,ey))
orilla = np.exp(-np.minimum(np.maximum(0.,-SUR.cerca(x,d)[0]),np.maximum(0.,-NORTE.cerca(x,d)[0]))/.9)
orilla = np.maximum(orilla,np.exp(-np.maximum(0.,lejos_isla(x,d)-1.06)/.34))
remanso = suave(np.sin(.32*d+1.1*np.sin(.11*x+.6)+.06*x)*1.3-.25+.5*ruido(x,d,.16,12))
for nombre,valor in (('Espuma',espuma(x,d)),('Orilla',orilla),('Remanso',remanso)):
    rio.data.attributes.new(nombre,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(valor,np.float32))

# --- Lights -----------------------------------------------------------------------------------------------------------
group('20  •  Luces')
for (x,d,z),watt,*tono in luces:
    foco = lamp('Farola',xyz(x,d,z),watt,.12,*(tono or ('ffbe78',)))
    foco.visible_glossy = not tono                  # the river shows the lanterns, not the floodlights
for a,b,watt in focos:
    lamp('Foco',xyz(*a),watt,.35,'ffcf92',target=xyz(*b)).visible_glossy = False

