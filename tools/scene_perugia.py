"""Perugia. The medieval aqueduct leads from its quarter of houses and gardens up to the town walls, seen from the slope of
Borgo Sant'Angelo to the south-east (bearing 145 degrees).

North-east lies on the left and south-west on the right, where the evening sun stands. The viewpoint is 380 m from the middle
of the aqueduct. Behind it follow in their true order from left to right: Monte Subasio with Assisi at its foot (106 degrees), the
Etruscan Arch (128), the aqueduct (145), the cathedral of San Lorenzo (151) and the Palazzo dei Priori (159).

Drawn together to fit a narrow frame: in truth Monte Subasio lies 39 degrees to the left of the aqueduct and the Etruscan Arch 17,
the cathedral 6 and the palace 14 degrees to the right. The front of the arch looks north and is turned about 35 degrees towards us.
The curve of the walkway is stronger than the real one, so that its ten arches show their sides. Houses, gardens, terraces and the road
through the arch are types, not portraits.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

tilt = radians(17.)
aim_camera(xyz(0.,-focus*cos(tilt),4.6+focus*sin(tilt)),17.,480.)
sc['orbit_target'] = tuple(xyz(-.6,-2.,3.4))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, rings, saloon, tricolour

sorte, libero, lente = Random(1254), Plots(), bd.Lens()       # the year in which the aqueduct was begun
ORIZZONTE = .405                                              # where the valley meets the hills, from the top of the frame

# --- Materials -------------------------------------------------------------------------------------------------------


def fascia(g, valore, basso, alto, fino=1.):
    return g.node('MapRange',valore,basso,alto,0.,fino).outputs[0]


def pietra(name, chiaro, scuro, corso, macchie='a08468', colate=.35, muschio=None, misto=None):
    """Coursed stone with stains and dark streaks. misto lets patches of another tone, repairs in brick, show through."""
    g = bd._Graph(city_bond(surface(name,chiaro,.88,texture=(scuro,(2.2,2.2,2.6),.02)),True,course=corso))
    base = g.bs.inputs['Base Color']
    out = base.links[0].from_socket
    out = g.blend(fascia(g,g.noise(1.,4.,(.8,.8,1.1)),.48,.72,.5),out,color(macchie),'MIX')
    out = g.blend(fascia(g,g.noise(1.,3.,(2.6,2.6,.34)),.55,.76,colate),out,color('6d5d4c'))
    if misto:
        out = g.blend(fascia(g,g.noise(1.,3.,(.55,.55,.9)),.57,.61,.75),out,color(misto))
    if muschio:
        z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
        out = g.blend(g.math('MULTIPLY',g.node('MapRange',z,*muschio,.6,0.).outputs[0],fascia(g,g.noise(1.,4.,(1.5,1.5,1.5)),.36,.6)),out,color('77804f'))
    g.set(base,out)
    return name


def sassi(name, chiaro, scuro, giunto, size=.15, alto=1.6, verde='7a8052'):
    """Rubble: stones cut out of space by the shader, so that they run on round every corner."""
    g = bd._Graph(surface(name,chiaro,.9))
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1/size,1/size,alto/size),operation='MULTIPLY').outputs[0]
    sasso = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    bordo = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    tinta = g.blend(g.node('MapRange',bordo,.02,.12,.8,0.).outputs[0],g.blend(sasso.outputs[0],color(chiaro),color(scuro)),color(giunto))
    g.set(g.bs.inputs['Base Color'],g.blend(fascia(g,g.noise(1.,4.,(1.1,1.1,1.1)),.54,.7,.4),tinta,color(verde)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .025
    g.set(bump.inputs['Height'],fascia(g,bordo,.0,.14))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


def intonaco(name, chiaro, scuro, vecchio='b79c80'):
    """Limewash in warm tones, bleached and stained by the weather."""
    g = bd._Graph(surface(name,chiaro,.86,texture=(scuro,(1.7,1.7,2.1),.012)))
    base = g.bs.inputs['Base Color']
    out = g.blend(fascia(g,g.noise(1.,4.,(1.1,1.1,1.5)),.54,.74,.45),base.links[0].from_socket,color(vecchio))
    g.set(base,g.blend(fascia(g,g.noise(1.,3.,(3.4,3.4,.4)),.58,.78,.3),out,color('8b7460')))
    return name


def erba(name, scuro, chiaro):
    """Turf. Dry grass, stubble, trodden earth, gravel and dug beds show where the attributes of the mesh ask for them."""
    g = bd._Graph(surface(name,chiaro,.93,texture=(scuro,(1.3,1.3,2.2),.02)))
    grana = g.noise(5.2,4.)
    out = g.blend(fascia(g,g.math('MULTIPLY_ADD',g.noise(2.6,4.),.5,g.math('MULTIPLY',g.noise(.4,2.),.5)),.4,.6),color(scuro),color(chiaro))
    for campo,a,b in (('Secco','96884a','bfae6c'), ('Stoppie','c39f55','e6cb84'), ('Terra','83654a','b08d69'), ('Ghiaia','a3957f','cbbca2'), ('Orto','5f4632','7f6042')):
        quanto = g.math('MULTIPLY_ADD',g.math('SUBTRACT',grana,.5),.9,g.node('Attribute',attribute_name=campo).outputs['Fac'])
        out = g.blend(fascia(g,quanto,.36,.64),out,g.blend(fascia(g,g.noise(3.7,3.),.36,.64),color(a),color(b)))
    g.set(g.bs.inputs['Base Color'],out)


pietra('Pietra dell’acquedotto','dcc6a2','b2946e',.13,'c4a27a',.3,misto='c08a66')
pietra('Pietra scura','b39a78','8a7053',.13,'93785a',.3)
pietra('Cantonale','ead9bb','cbb28c',.19,'d6bf98',.15)
pietra('Travertino','dfd0b4','b8a27e',.22,'c8b08a',.4)
pietra('Travertino in ombra','a8967a','7f6d55',.22,'8f7b60',.4)
pietra('Mattoni','cf8f6b','ad6c4b',.075,'b87856',.2)
pietra('Mura','d2bd99','a78c67',.15,'b99a72',.35,(1.7,3.2))
pietra('Pietra rosa','e2c0a4','c09a7c',.14,'d3a486',.25)
pietra('Pietra di casa','d3bc98','a98d69',.12,'b99b76',.3)
sassi('Muro a secco','cbb893','97825f','6b5a45')
sassi('Selciato','cdbca0','a89377','7d6c58',.17,1.,'9a9470')
sassi('Lastre','dcc7a6','c4a483','a08a6d',.2,1.,'c9b48e')
erba('Prato','7a9441','b0c062')
erba('Uliveto','8a964c','bfb96a')
for name,tone,shade in (
        ('Sabbia','ecd3a4','d2b37d'), ('Crema','f1dfbd','d8c096'), ('Rosa antico','e3a88f','c78670'), ('Rosa chiaro','edc3aa','d4a184'), ('Terracotta','cf7c57','ad5d3e'),
        ('Ocra','e2ad63','c08a45'), ('Pesca','ecb68b','d1936a'), ('Mattone chiaro','d08a68','ac664a')):
    intonaco('Intonaco '+name.lower(),tone,shade)
for name,tone,shade in (
        ('Cantaria','d9c9ab','b7a27f'), ('Mattone','b96f4e','934f36'), ('Coccio','c67448','9c5230')):
    surface(name,tone,.86,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Coppi','c9764b','8f4c30'), ('Coppi chiari','d88f60','a5613c'), ('Coppi vecchi','ab6a4c','71442f'), ('Coppi rosati','c97f5d','955139')):
    city_pantiles(name,tone,shade,rib=.13)
surface('Colmo','dc9a6c',.8,texture=('b0683f',(3.,3.,3.),.01))
for name,tone,shade in (('Legno','8a5e3d','5d3c26'), ('Legno chiaro','b88d5c','8c6539'), ('Legno grigio','9a8871','73634f'), ('Tronco','7a6552','54432f'), ('Tronco scuro','5b4a3a','3c2f24')):
    surface(name,tone,.8,texture=(shade,(5.,5.,1.1),.012))
for name,tone in (('Persiana verde','4f6b4c'), ('Persiana scura','3d5646'), ('Persiana marrone','7a4d34'), ('Persiana grigia','8a9084'), ('Porta','6a4430'), ('Porta verde','43604c'), ('Porta rossa','8a3b2c')):
    surface(name,tone,.6)
surface('Ferro','2b3130',.45,.45)
surface('Ombra','3a2f27',.9)
surface('Ombra calda','5a3f2c',.9)
surface('Infisso','f3ead8',.5)
surface('Lanterna','ffd99c',.3,glow=3.2)
vetri = ('cool','smoke','cool','curtain','cool','smoke','curtain','honey')
accesi = ('honey','curtain','amber','honey')

# --- Geometry --------------------------------------------------------------------------------------------------------


class Assi(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punto(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punto(*p) if hasattr(self.into,'punto') else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Lungo(city_parts):
    """Axes that follow a line of points: u along it, v out to its left, w up."""
    def __init__(self, into, line):
        super().__init__()
        self.into, self.line, self.tratti = into, line, [0.]
        for p,q in zip(line,line[1:]):
            self.tratti.append(self.tratti[-1]+hypot(q[0]-p[0],q[1]-p[1]))
        self.l = self.tratti[-1]
        n = len(line)
        self.verso = [atan2(line[min(n-1,i+1)][1]-line[max(0,i-1)][1],line[min(n-1,i+1)][0]-line[max(0,i-1)][0]) for i in range(n)]

    def su(self, u, k=None):
        """The place on the line after u metres: x, d, heading, or its coordinate k."""
        i = min(len(self.line)-2,max(0,int(np.searchsorted(self.tratti,u))-1))
        t = (u-self.tratti[i])/(self.tratti[i+1]-self.tratti[i])
        p, q = self.line[i], self.line[i+1]
        if k is not None:
            return p[k]+t*(q[k]-p[k])
        return p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1]), self.verso[i]+min(1.,max(0.,t))*(self.verso[i+1]-self.verso[i])

    def punto(self, u, v, w=0.):
        x, d, a = self.su(u)
        return x-v*sin(a), d+v*cos(a), w

    def add(self, vs, fs, m):
        self.into.add([self.punto(*p) for p in vs],fs,m)


def lastra(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def lati(q, w, l, tutti=False):
    """The walls of a block of w x l that the camera sees: number, axes that look outwards, length and plane."""
    for k in range(4):
        f = Assi(q,0,0,0,k*pi/2)
        a, b = f.punto(0,0), f.punto(0,1)
        if tutti or b[1]-a[1] > -.12*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def dolce(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def rumore(x, y, seed, octaves=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,octaves)


def liscia(points, step):
    """Even samples of a smooth line through the points."""
    n, fine = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(p[0]))))
    fine.append(tuple(points[-1]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            out.append(tuple(a+walked/l*(b-a) for a,b in zip(p,q)))
            walked += step
        walked -= l
    return out+[fine[-1]]


def passi(line, step, start=None):
    """Points and headings at a regular distance along a line."""
    out, rest = [], step/2 if start is None else start
    for p,q in zip(line,line[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while rest < l:
            t = rest/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            rest += step
        rest -= l
    return out


def accanto(x, d, a, o):
    """o metres to the left of a line with heading a."""
    return x-o*sin(a), d+o*cos(a)


def curva(*points):
    """A smooth function through (x, y) points, for numbers and arrays."""
    fine = np.array(liscia(points,.25))
    return lambda x: np.interp(x,fine[:,0],fine[:,1])


# --- The lie of the land ---------------------------------------------------------------------------------------------
# The middle of the walkway: x, d and height of its floor. It enters below the picture and ends at the walls.
ASSE = liscia([(1.6,-69.,1.5),(-1.7,-56.,1.7),(-4.2,-44.5,1.85),(-6.3,-34.,2.05),(-8.0,-24.,2.35),(-8.3,-16.6,2.75),(-6.9,-10.2,3.2),(-4.,-6.1,3.7),(-.5,-2.7,4.2),(3.,.1,4.65),(6.6,3.,5.1)],.2)
PONTE, LARGO = Lungo(None,ASSE), .6                           # half its width
STRADA = liscia([(4.6,-74.),(3.8,-64.),(5.2,-55.6),(7.5,-48.6),(7.1,-42.),(3.9,-37.),(.8,-32.6),(.1,-27.6),(2.4,-23.4),(5.1,-19.4),(5.1,-15.2),(2.9,-11.2),(.2,-7.1),(-2.2,-4.5),(-4.3,-2.2),(-6.1,-.2),(-6.95,1.9),(-7.,4.3)],.3)
SENTIERO = liscia([(2.9,-11.2),(5.,-8.6),(7.2,-6.4),(8.3,-4.4),(8.4,-2.7)],.3)
MEZZACOSTA = liscia([(5.1,-19.4),(8.6,-19.3),(12.6,-19.9),(17.5,-21.3),(24.,-23.4),(33.,-26.)],.3)
BORGO = liscia([(-6.1,-.2),(-10.,-.9),(-14.6,-2.),(-20.,-2.6),(-27.,-2.8),(-35.,-2.6)],.3)
VICOLO = liscia([(-14.6,-2.),(-14.2,-8.),(-13.7,-16.),(-13.1,-25.),(-11.6,-34.5),(-9.2,-44.),(-6.8,-54.),(-4.6,-66.)],.3)
VIE = [(STRADA,.62), (SENTIERO,.4), (MEZZACOSTA,.38), (BORGO,.56), (VICOLO,.46)]

muro = curva((-36.,2.4),(-28.,2.7),(-21.,3.1),(-14.,3.6),(-10.4,3.9),(-5.4,4.4),(0.,5.),(3.8,4.7),(6.6,3.75),(10.,3.),(16.,2.4),(22.,2.5),(29.,3.3),(36.,4.4))        # the line of the town walls
cima = curva((-36.,2.),(-28.,2.2),(-21.,2.5),(-14.,3.05),(-10.4,3.8),(-5.4,4.6),(0.,4.95),(6.6,5.1),(12.,5.05),(18.,4.75),(24.,4.3),(36.,3.6))                          # the level of the street behind them
piede = curva((-36.,.6),(-20.,1.05),(-13.,1.6),(-10.,2.05),(-5.,2.1),(0.,2.1),(6.6,2.35),(12.,2.4),(20.,2.1),(36.,1.5))                                                       # and the ground in front
fondo = curva((-80.,-3.8),(-62.,-2.7),(-46.,-1.8),(-31.,-.95),(-19.,-.3),(-10.,-.05),(-5.,.25),(0.,1.2),(4.,2.2),(8.,2.6))


def ciglio(d0, giro, seed):
    """The line of a terrace wall, as d(x)."""
    return lambda x: d0+.42*np.sin(.17*np.asarray(x,float)+seed)+.16*np.sin(.47*np.asarray(x,float)+2.1*seed)-giro*(np.asarray(x,float)/10.)**2


# Terraces on both sides: line, height of the wall, where it begins on the right and where it ends on the left.
BALZE = [(ciglio(d0,giro,seed),h,destra,sinistra) for d0,giro,seed,h,destra,sinistra in (
    (-1.1,.12,1.,.66,10.4,-99.), (-5.4,.16,2.2,.7,9.7,-99.), (-10.2,.2,3.1,.7,7.4,-17.4), (-15.4,.2,.4,.68,7.6,-17.2), (-24.4,.1,1.7,.66,6.2,-16.8), (-30.6,.1,2.8,.62,5.4,-15.8), (-38.8,.1,.9,.6,10.2,-14.6))]


def salto(k, x):
    _, h, destra, sinistra = BALZE[k]
    x = np.asarray(x,float)
    return h*np.maximum(dolce((x-destra)/1.6),dolce((sinistra-x)/1.6))


def grezzo(x, d):
    """The hill below the walls, without terraces and paths."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    z = fondo(d)+(piede(x)-2.1)*dolce((d+9.)/12.)
    z = z+(1.2*dolce((x-8.)/14.)+1.*dolce((-x-11.)/13.))*dolce((d+66.)/30.)*(1.-.6*dolce((d+10.)/12.))
    return z


_p = [np.array([q[:2] for q in line[:-2:2]]+[line[-1][:2]]) for line,_ in VIE]
_a, _b = np.concatenate([p[:-1] for p in _p]), np.concatenate([p[1:]-p[:-1] for p in _p])
_w = np.concatenate([np.full(len(p)-1,w) for p,(_,w) in zip(_p,VIE)])
_za, _zb = grezzo(*_a.T), grezzo(*(_a+_b).T)


def presso(x, d):
    """Distance from the edge of the nearest path, negative on it, and the height of its middle there."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    out, high = np.empty(x.size), np.empty(x.size)
    for k in range(0,x.size,4000):
        a, b = x.ravel()[k:k+4000,None]-_a[:,0], d.ravel()[k:k+4000,None]-_a[:,1]
        t = np.clip((a*_b[:,0]+b*_b[:,1])/(_b*_b).sum(1),0.,1.)
        r = np.hypot(a-t*_b[:,0],b-t*_b[:,1])-_w
        i = r.argmin(1)
        n = np.arange(len(i))
        out[k:k+4000], high[k:k+4000] = r[n,i], _za[i]+t[n,i]*(_zb[i]-_za[i])
    return out.reshape(x.shape), high.reshape(x.shape)


def pendio(x, d):
    """The ground in front of the walls: slope, terraces, small unevenness, and paths that lie level across."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    r, mezzo = presso(x,d)
    z = grezzo(x,d)
    for k,(linea,*_) in enumerate(BALZE):
        s = d-linea(x)
        z = z+salto(k,x)*.5*np.where(s >= 0.,np.exp(-np.abs(s)/2.6),-np.exp(-np.abs(s)/2.6))
    z = z+dolce((r-.3)/1.5)*(.1*rumore(.17*x,.17*d,21)+.03*rumore(.62*x,.62*d,22))
    t = dolce((r+.05)/.7)
    return mezzo*(1.-t)+z*t


def colle(x, d):
    """The town on its hill, behind the walls. It falls away beyond the crest."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    s = np.maximum(0.,d-muro(x)-1.2)
    z = cima(x)+(.012+.1*np.exp(-((x-7.)/8.5)**2))*np.minimum(s,9.)
    return z-.05*np.maximum(0.,s-9.)**2


class Malla:
    """A function sampled on a grid once, read between its points ever after."""
    def __init__(self, a, b, step, fn):
        self.a, self.step = a, step
        self.rows = fn(*np.meshgrid(np.arange(a[0],b[0]+step,step),np.arange(a[1],b[1]+step,step),indexing='ij')).tolist()

    def __call__(self, x, d):
        u, v = [min(n-1.001,max(0.,(p-a)/self.step)) for p,a,n in zip((x,d),self.a,(len(self.rows),len(self.rows[0])))]
        i, j = int(u), int(v)
        u, v, p, q = u-i, v-j, self.rows[i], self.rows[i+1]
        return (1.-u)*((1.-v)*p[j]+v*p[j+1])+u*((1.-v)*q[j]+v*q[j+1])


_davanti, dalla_via = Malla((-36.,-76.),(36.,8.),.25,pendio), Malla((-36.,-76.),(36.,8.),.25,lambda x,d: presso(x,d)[0])


def suolo(x, d):
    return float(colle(x,d)) if d > muro(x) else _davanti(x,d)


def manto(name, X, D, Z, keep, m, **campi):
    """A height field over a grid, without the cells that keep leaves out. campi become attributes of the mesh."""
    n = X.shape[1]
    i, j = np.nonzero(keep)
    faces = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),m,True)
    for label,values in campi.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(np.broadcast_to(values,X.shape),0.,1.).astype(np.float32).ravel()[used])
    return ob


# Kitchen gardens: middle, size, turn and what grows in their rows, which run away from us.
ORTI = [(-1.9,-12.7,4.7,4.3,.5,('fagioli','insalata','cavoli','pomodori','zucchine','insalata','carciofi','fiori')), (3.5,-6.1,2.5,1.9,.74,('insalata','pomodori','cavoli','fiori')),
        (4.1,-30.2,2.5,2.9,.12,('insalata','cavoli','pomodori','zucchine')), (12.3,-12.9,2.5,3.,.0,('pomodori','insalata','cavoli','fagioli')),
        (-12.15,-14.1,1.5,3.6,.05,('pomodori','insalata','fiori')), (-11.85,-22.,1.5,3.4,.04,('cavoli','insalata','fagioli')), (-10.75,-30.6,1.5,3.2,.2,('insalata','pomodori','zucchine')),
        (15.6,-34.6,3.6,3.4,-.1,('fagioli','insalata','cavoli','pomodori','zucchine'))]
GIRASOLI, VIGNA, STOPPIE = (12.9,-27.4,5.,3.6,-.08), (7.6,-22.1,6.6,2.5,-.03), (11.9,-42.2,6.8,4.8,-.06)          # sunflowers, a vineyard and a field of stubble


def campo(x, d, plot):
    """1 on a turned rectangle, 0 around it."""
    a, b, w, l, t = plot[:5]
    u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
    return dolce((w/2-np.abs(u))/.3+.5)*dolce((l/2-np.abs(v))/.3+.5)


def zolle(x, d):
    """The dug beds."""
    return 1.1*np.maximum.reduce([campo(x,d,o) for o in ORTI+[GIRASOLI]])


_ax, _ad = np.array([p[0] for p in ASSE]), np.array([p[1] for p in ASSE])


def dal_ponte(x, d):
    """Distance from the middle of the walkway."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    out = np.full(x.shape,99.)
    for k in range(0,len(_ax),2):
        out = np.minimum(out,np.hypot(x-_ax[k],d-_ad[k]))
    return out


def terreno():
    x = np.linspace(-35.,35.,166)
    linee = [np.full(len(x),-75.)]+[np.asarray(b[0](x),float) for b in reversed(BALZE)]+[muro(x)]
    for k,(d0,d1) in enumerate(zip(linee,linee[1:])):
        n = max(3,round(float(np.max(d1-d0))/.42))
        t = np.linspace(0.,1.,n+1)[None,:]
        X = np.broadcast_to(x[:,None],(len(x),n+1))
        D = (d0+(1e-4 if k else 0.))[:,None]*(1.-t)+(d1-1e-4)[:,None]*t
        keep = np.abs(X) < np.vectorize(lente.reach)(D)+3.5
        keep = keep[1:,1:]|keep[:-1,1:]|keep[1:,:-1]|keep[:-1,:-1]
        r = presso(X,D)[0]
        manto('Castle hill',X,D,pendio(X,D),keep,'Uliveto' if k > 4 else 'Prato',
              Secco=.8*dolce((rumore(.24*X,.24*D,83)+.05)/.4),Stoppie=1.2*campo(X,D,STOPPIE),Terra=np.maximum(.8*np.exp(-np.maximum(0.,r)/.24),.75*np.exp(-np.maximum(0.,dal_ponte(X,D)-.7)/.8)),
              Ghiaia=np.maximum(.6*dolce((rumore(.34*X,.34*D,85,4)-.38)/.2),1.1*np.exp(-((X+7.)/2.7)**4-((D-2.3)/1.6)**4)),Orto=zolle(X,D))


def vie():
    """Cobbled lanes with a stone edge, a few millimetres apart in height where they meet."""
    for k,(line,w) in enumerate(VIE):
        vs, bordo = [], city_parts()
        for i,p in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            t = atan2(b[1]-a[1],b[0]-a[0])
            for o in (-w,0.,w):
                x, d = accanto(p[0],p[1],t,o)
                vs.append((x,d,_davanti(x,d)+.034-.006*k+.012*(o == 0.)))
        fs = [(3*i+j+1,3*i+j,3*i+3+j,3*i+4+j) for i in range(len(line)-1) for j in (0,1)]
        mesh('Road bed',[xyz(*p) for p in vs],fs,'Selciato',True)
        for s in (-1,1):
            for i,(x,d,t) in enumerate(passi(line,.44)):
                x, d = accanto(x,d,t,s*(w+.04))
                if any(hypot(x-a[0],d-a[1]) < v+.03 for j,(l,v) in enumerate(VIE) if j != k for a in l[::2]):
                    continue
                Assi(bordo,x,d,_davanti(x,d),t+sorte.uniform(-.05,.05)).block(0,0,.0,.41,.1,.12+.012*(i%3),'Cantaria')
        bordo.draw('Selciato • bordi',0,0,0)


group('08  •  Terra')
terreno()
vie()

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Acquedotto')


def arcate(q, v0, v1, u0, u1, archi, alto, basso, m, *, n=12, sotto=None, passo=.5):
    """A wall from v0 to v1 with arched openings through it: (middle, half width, springing) each. alto(u) and basso(u) bound it."""
    bordo = [(u0,basso(u0),0)]
    def dritto(b):
        a = bordo[-1][0]
        k = max(1,round((b-a)/passo))
        bordo.extend((a+(b-a)*i/k,basso(a+(b-a)*i/k),0) for i in range(1,k+1))
    for c,r,z in sorted(archi):
        dritto(c-r)
        bordo.extend((c-r*cos(pi*i/n),z+r*sin(pi*i/n),1) for i in range(n+1))
        bordo.append((c+r,basso(c+r),1))
    dritto(u1)
    for (a,p,_),(c,r,vuoto) in zip(bordo,bordo[1:]):
        if c-a > 1e-6:
            q.face([(a,v0,p),(c,v0,r),(c,v0,alto(c)),(a,v0,alto(a))],m)
            q.face([(c,v1,r),(a,v1,p),(a,v1,alto(a)),(c,v1,alto(c))],m)
        if vuoto:
            q.face([(a,v0,p),(a,v1,p),(c,v1,r),(c,v0,r)],sotto or m)


def cunei(q, c, y, z, r, *, largo=.2, m=('Cantonale','Cantonale','Pietra rosa'), fuori=.035, dentro=.05, passo=.24):
    """The ring of wedge-shaped stones round an arch, the keystone a little longer."""
    n = 2*round(pi*(r+.1)/passo/2)+1
    for i in range(n):
        a, b = pi*(i+.03)/n, pi*(i+.97)/n
        o = r+largo*(1.3 if i == n//2 else (1.,.84)[i%2])
        vs = [(c+p*cos(t),v,z+p*sin(t)) for v in (y-fuori,y+dentro) for p,t in ((r-.012,a),(o,a),(o,b),(r-.012,b))]
        q.add(vs,[(0,1,2,3),(1,5,6,2),(3,7,4,0),(0,4,5,1),(2,6,7,3)],sorte.choice(m))


def trave(q, u0, u1, v0, v1, basso, alto, m, sotto=False):
    """A bar that follows the slope: from basso(u) to alto(u), v0 to v1."""
    vs = [(u,v,f(u)) for u in (u0,u1) for f in (basso,alto) for v in (v0,v1)]
    q.add(vs,[(0,4,6,2),(5,1,3,7),(2,6,7,3),(1,0,2,3),(4,5,7,6)]+([(0,1,5,4)] if sotto else []),m)


FINE = PONTE.l
quota = lambda u: PONTE.su(u,2)                               # the floor of the walkway
_u = min((hypot(p[0]+2.2,p[1]+4.5),u) for p,u in zip(ASSE,PONTE.tratti))[1]
PASSO = 2.36
ARCHI = []                                                    # ten arches, the road passes under the fourth from the town
for j in range(-6,4):
    c, r = _u+PASSO*j, .99 if j == 0 else .9
    ARCHI.append((c,r,quota(c)-.44-r))
INIZIO = ARCHI[0][0]-1.3


def a_terra(u):
    return min(_davanti(*PONTE.punto(u,v)[:2]) for v in (-.7,0.,.7))


def acquedotto(b):
    """Ten round arches of pale stone. Beyond them the walkway runs on a solid wall between the houses."""
    q = Lungo(b,ASSE)
    base = lambda u: a_terra(u)-.5
    arcate(q,-LARGO,LARGO,INIZIO,FINE+.25,ARCHI,lambda u: quota(u)-.03,base,'Pietra dell’acquedotto',n=14,sotto='Pietra scura')
    arcate(q,-LARGO,LARGO,0.,INIZIO,[],lambda u: quota(u)-.03,base,'Pietra dell’acquedotto',passo=.8)
    for c,r,z in ARCHI:
        for y in (-LARGO,):
            cunei(q,c,y,z,r)
        for s in (-1,1):                                      # jambs in dressed stone, long and short
            u, low = c+s*r, a_terra(c+s*r)-.1
            k, i = round((z-low)/.21), 0
            for i in range(k):
                w = (.27,.16)[(i+(s > 0))%2]
                e = low+(z-low)*(i+.5)/k
                q.block(u+s*(w/2+.008),-LARGO-.004,e,w,.05,(z-low)/k-.014,'Cantonale')
            q.block(u+s*.13,-LARGO-.03,z,.34,.1,.075,'Cantonale')
    for s in (-1,1):
        for i in range(round(FINE/.8)):                       # a string course below the parapet
            u0, u1 = FINE*i/round(FINE/.8), FINE*(i+1)/round(FINE/.8)
            v = s*LARGO
            trave(q,u0,u1,*sorted((v,v+s*.06)),lambda u: quota(u)-.12,lambda u: quota(u)-.05,'Cantonale',True)


def parapetto(q, s, u0, u1, alto=.25):
    """A low wall along one side of the walkway, with a coping of single stones."""
    v0, v1 = sorted((s*LARGO,s*(LARGO-.13)))
    n = max(1,round((u1-u0)/.5))
    for i in range(n):
        trave(q,u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n,v0,v1,lambda u: quota(u)-.03,lambda u: quota(u)+alto-.01,'Pietra dell’acquedotto')
    n = max(1,round((u1-u0)/.43))
    for i in range(n):
        a, e = u0+(u1-u0)*(i+.02)/n, u0+(u1-u0)*(i+.98)/n
        o = sorte.uniform(.022,.034)
        trave(q,a,e,v0-o,v1+o,lambda u: quota(u)+alto-.012,lambda u: quota(u)+alto+.045+.3*o,'Cantonale' if i%4 else 'Pietra rosa',True)


def ponticello(b, u, o, stacco, casa_):
    """A slab from the walkway to a door on an upper floor. The house stands stacco away, its door o beside its middle."""
    q, (x,d,z,t,w,l,k) = Lungo(b,ASSE), casa_
    trave(q,u-.25,u+.25,LARGO-.05,LARGO+stacco+.03,lambda a: quota(u)-.1,lambda a: quota(u)+.004,'Cantaria',True)
    for s in (-1,1):
        q.tube((u+s*.225,LARGO,quota(u)+.24),(u+s*.225,LARGO+stacco+.01,quota(u)+.24),.012,'Ferro',n=4)
        for v in (.12,.3):
            q.tube((u+s*.225,LARGO+v,quota(u)),(u+s*.225,LARGO+v,quota(u)+.24),.009,'Ferro',n=3)
    f = Assi(b,x,d,z,t)
    f.block(o,-l/2-.03,quota(u)-z+.3,.47,.07,.64,'Cantaria')
    arco_cieco(f,o,-l/2-.066,quota(u)-z+.01,.3,.54,sorte.choice(('Porta','Porta verde','Porta rossa')),0)


def scaletta(q):
    """Steps from the walkway down to the gardens, along its right side."""
    u0, u1 = SCALETTA
    v0, v1, n = -LARGO-.72, -LARGO+.02, 24
    base = lambda u: _davanti(*PONTE.punto(u,v0)[:2])-.4
    z0, z1 = base(u0)+.42, quota(u1+.3)
    for i in range(n+1):
        a, e = (u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n) if i < n else (u1,u1+.74)
        z = z0+(z1-z0)*(i+1)/n if i < n else z1-.004
        trave(q,a,e,v0,v1,base,lambda u: z-.035,'Pietra dell’acquedotto')
        trave(q,a-.02,e,v0-.02,v1,lambda u: z-.04,lambda u: z,'Cantonale',True)
        if i%4 == 0 or i == n:
            q.tube((e-.04,v0+.03,z-.02),(e-.04,v0+.03,z+.3),.012,'Ferro',n=4)
    for p,e in (((u0+.13,z0+.42),(u1-.02,z1+.27)),((u1-.02,z1+.27),(u1+.72,z1+.29))):
        q.tube((p[0],v0+.03,p[1]),(e[0],v0+.03,e[1]),.016,'Ferro',n=4)


def pavimento():
    """The floor of the walkway: one ribbon of flags."""
    vs, us = [], [FINE*i/300 for i in range(301)]
    for u in us:
        vs += [xyz(*PONTE.punto(u,v,quota(u)+(.012 if v == 0 else 0.))) for v in (-LARGO+.02,0.,LARGO-.02)]
    mesh('Hand-laid limestone paving',vs,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(300) for j in (0,1)],'Lastre',True)


SCALETTA = 45.9, 50.1                                         # the steps from the walkway down to the gardens: metre of their foot and of their head
APERTURE, PONTICELLI = {1:[], -1:[(SCALETTA[1]+.03,SCALETTA[1]+.7)]}, []       # gaps in the parapets, and little bridges to the doors of houses

# ---------------------------------------------------------------------------------------------------------------------
# Houses: stone or warm plaster, small windows with shutters, low roofs of clay tiles.
MURI = ('Intonaco sabbia','Intonaco sabbia','Intonaco crema','Intonaco crema','Intonaco rosa antico','Intonaco rosa chiaro','Intonaco rosa chiaro','Intonaco terracotta','Intonaco ocra','Intonaco pesca',
        'Pietra di casa','Pietra di casa','Pietra rosa','Intonaco mattone chiaro')
TETTI = ('Coppi','Coppi','Coppi chiari','Coppi vecchi','Coppi rosati')
PERSIANE = ('Persiana verde','Persiana scura','Persiana marrone','Persiana marrone','Persiana grigia',None)
FIORI = ('d8433b','e8697c','f2ead9','e9a13b','c74a86')
gerani = Batch([foliage('Foglia di geranio '+h,h) for h in ('4f7a3c','6f9a4c')]+[foliage('Geranio '+h,h) for h in FIORI])


def cornice(f, u, y, z, w, h, k, out, m='Cantaria'):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def arco_cieco(f, u, y, z, w, h, m, bordo=.07, trim='Cantaria', n=8, out=.008):
    """A round-arched door or window that lies on a wall, with its surround."""
    for k,(a,b_,c) in enumerate(((w+2*bordo,h+bordo,trim),(w,h,m))):
        r = a/2
        if a > 0 and (k or bordo):
            f.face([(u-r,y-out*(1+k),z),(u+r,y-out*(1+k),z)]+[(u+r*cos(pi*i/n),y-out*(1+k),z+b_-r+r*sin(pi*i/n)) for i in range(n+1)],c)


def finestra(f, u, y, z, w, h, *, liv=2, vetro=None, persiane=None, bordo='Cantaria'):
    """A small window in the wall v = y. The bars keep clear of the quarter points of the glass."""
    vetro = vetro or sorte.choice(vetri)
    if liv == 0:
        lastra(f,u,y-.012,z,w,h,vetro)
    elif liv == 1:
        lastra(f,u,y-.012,z-.03,w+.07,h+.06,bordo)
        lastra(f,u,y-.02,z,w,h,vetro)
        lastra(f,u+.012,y-.026,z,.018,h,'Infisso')
    else:
        cornice(f,u,y,z,w,h,.042,.028,bordo)
        lastra(f,u,y-.008,z,w,h,vetro)
        for a in (-w/2+.012,.01,w/2-.012):
            lastra(f,u+a,y-.016,z,.019,h,'Infisso')
        for a in (.01,.62*h,h-.01):
            lastra(f,u,y-.018,z+a-.008,w,.016,'Infisso')
        f.block(u,y-.04,z-.065,w+.15,.08,.034,bordo)
    if persiane and liv:
        for s in (-1,1):
            e = u+s*(.75*w+.05)
            f.block(e,y-.02,z+h/2,.47*w,.026,h+.02,persiane)
            if liv > 1:
                for t in (.36,.7):
                    lastra(f,e,y-.036,z+t*h,.36*w,.016,'Ombra')


def geranio(f, u, y, z, w, n=9):
    """A box of geraniums below a window."""
    f.block(u,y-.075,z-.01,w,.085,.07,'Coccio')
    for i in range(n):
        p = f.punto(u+(i/(n-1)-.5)*w*.95,y-.075-sorte.uniform(-.02,.045),z+sorte.uniform(.03,.085))
        c, r = xyz(*p), sorte.uniform(.034,.052)
        for k,t in ((0,sorte.choice((0,1))),(1,2+(i*7+round(10*u))%2)):
            o = c+up*(.028*k)+xyz(0,-.012*k,0)
            gerani.face([o-xyz(r,0,.3*r),o-up*r*.8,o+xyz(r,0,.3*r),o+up*r],t)


def due_falde(q, w, l, z, alto, m='Coppi', o=.13, muro=None, colmo='Colmo', bordo=.07):
    """A gabled roof. The ridge runs along u, muro closes the gables."""
    a, b = w/2+bordo, l/2+o
    for s in (-1,1):
        sopra, sotto = [(-a,s*b,z),(a,s*b,z),(a,0,z+alto),(-a,0,z+alto)], [(-a,s*b,z-.055),(a,s*b,z-.055),(a,s*b,z),(-a,s*b,z)]
        for k in (sopra,sotto):
            q.face(k if s < 0 else k[::-1],m)
        if muro:
            k = [(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,0,z+alto*(1-o/b)-.03)]
            q.face(k if s > 0 else k[::-1],muro)
        for t in (-1,1):
            k = [(s*a,t*b,z-.055),(s*a,t*b,z),(s*a,0,z+alto),(s*a,0,z+alto-.06)]
            q.face(k if s*t < 0 else k[::-1],colmo or m)
    if colmo:
        q.tube((-a,0,z+alto+.004),(a,0,z+alto+.004),.034,colmo,n=5)


def quattro_falde(q, w, l, z, alto, m='Coppi', o=.13, colmo='Colmo'):
    """A hipped roof over a plan of w x l, with ridge tiles."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-b),.01) if w >= l else (.01,max(.03,b-a))
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in ((a-.06,b-.06,z-.08),(a,b,z-.05),(a,b,z),(e,g,z+alto))],m)
    if colmo:
        for s in (-1,1):
            for t in (-1,1):
                q.tube((s*a,t*b,z+.008),(s*e,t*g,z+alto+.008),.03,colmo,n=4)
        q.tube((-e,-g,z+alto+.01),(e,g,z+alto+.01),.034,colmo,n=5)


def una_falda(q, w, l, z0, z1, m='Coppi', o=.12, muro=None):
    """A lean-to roof that climbs from the front to the back."""
    a, k = w/2+.06, (z1-z0)/l
    q.face([(-a,-l/2-o,z0-o*k),(a,-l/2-o,z0-o*k),(a,l/2,z1),(-a,l/2,z1)],m)
    q.face([(-a,-l/2-o,z0-o*k-.05),(a,-l/2-o,z0-o*k-.05),(a,-l/2-o,z0-o*k),(-a,-l/2-o,z0-o*k)],m)
    for s in (-1,1):
        p = [(s*a,-l/2-o,z0-o*k-.05),(s*a,l/2,z1-.05),(s*a,l/2,z1),(s*a,-l/2-o,z0-o*k)]
        q.face(p if s > 0 else p[::-1],'Colmo')
        if muro:
            p = [(s*w/2,-l/2,z0-.2),(s*w/2,l/2,z0-.2),(s*w/2,l/2,z1-.02),(s*w/2,-l/2,z0-.02)]
            q.face(p if s > 0 else p[::-1],muro)


def camino(q, u, v, z0, z1, m='Intonaco crema', tetto='Coppi'):
    """A chimney with a little tiled hood on four feet."""
    q.block(u,v,(z0+z1)/2,.24,.2,z1-z0,m)
    q.block(u,v,z1+.012,.3,.26,.035,'Cantaria')
    q.block(u,v,z1+.065,.18,.14,.08,'Ombra')
    due_falde(Assi(q,u,v),.26,.2,z1+.11,.07,tetto,.05,tetto,None,.03)


def bucato(q, a, b, colori=('f6f2ea','c9544a','f3ead8','6f93b0','f6f2ea','e2b04f','f6f2ea'), alto=.34, n=None):
    """Washing on a sagging line from a to b."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    x, y = (b[0]-a[0])/l, (b[1]-a[1])/l
    def su(t):
        return a[0]+x*l*t, a[1]+y*l*t, a[2]+(b[2]-a[2])*t-.09*l/2.4*sin(pi*t)
    for i in range(6):
        q.tube(su(i/6),su((i+1)/6),.007,'Infisso',n=3)
    t, i = .07, sorte.randrange(5)
    while t < .9:
        w, h = sorte.uniform(.13,.3)/l, alto*sorte.uniform(.55,1.25)
        if t+w > .95:
            break
        p, e, tone = su(t), su(t+w), colori[i%len(colori)]
        for s in (.006,-.006):
            k = [(p[0]-y*s,p[1]+x*s,p[2]-h),(e[0]-y*s,e[1]+x*s,e[2]-h*.96),(e[0]-y*s,e[1]+x*s,e[2]),(p[0]-y*s,p[1]+x*s,p[2])]
            q.face(k if s < 0 else k[::-1],tone)
        t, i = t+w+.04/l*sorte.uniform(.6,2.2), i+1


def casa(q, w, l, n, *, h=.64, muro=None, tegole=None, liv=2, tetto='due', gira=False, fondo=1.3, persiane=0, luce=.3, loggia=False, balcone=False, fiori=.35, porta=True, comignolo=True, altana=False):
    """A house with n storeys on a plan of w x l, its front at v = -l/2. gira turns the gable to the front."""
    muro, tegole = muro or sorte.choice(MURI), tegole or sorte.choice(TETTI)
    persiane = sorte.choice(PERSIANE) if persiane == 0 else persiane
    di_pietra = muro.startswith('Pietra')
    H = n*h+.1
    q.block(0,0,(H-fondo)/2,w,l,H+fondo,muro)
    passo = .66 if liv else .74
    for k,f,span,y in lati(q,w,l):
        if liv and not di_pietra:
            f.block(0,y-.006,(.2-fondo)/2,span+.016,.03,.2+fondo,'Pietra di casa')
        if liv > 1:
            f.block(0,y-.02,H-.045,span+.05,.06,.06,'Cantaria')
            for i in range(round(span/.23)):                  # rafters under the eaves
                f.block((i+.5)/round(span/.23)*span-span/2,y-.055,H-.0,.045,.13,.05,'Legno')
        m = max(1,int((span-.14)/passo))
        entra = sorte.randrange(m) if k == 0 and porta else -1
        for i in range(n):
            if loggia and i == n-1 and k == 0:                # an open gallery of small arches under the roof
                c = max(2,round((span-.2)/.46))
                for j in range(c):
                    u = ((j+.5)/c-.5)*(span-.2)
                    arco_cieco(f,u,y,i*h+.2,.31,.43,'Ombra calda',.045,'Cantaria',6)
                f.block(0,y-.035,i*h+.2,span-.12,.07,.05,'Cantaria')
                continue
            manca = False
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(span-.16), i*h
                vetro = sorte.choice(accesi) if sorte.random() < luce else sorte.choice(vetri)
                if i == 0:
                    if j == entra:
                        arco_cieco(f,u,y,-.02,.32,.56,sorte.choice(('Porta','Porta verde','Porta','Porta rossa')),.06,out=.024)
                        if liv > 1:
                            f.block(u,y-.1,-.03,.5,.22,.08,'Cantaria')
                    elif sorte.random() < .6:
                        finestra(f,u,y,z+.24,.18,.24,liv=min(1,liv),vetro=vetro)
                    continue
                manca = sorte.random() < (.1 if k == 0 else .3) and not manca     # never two blind bays side by side
                if manca:
                    continue
                if balcone and k == 0 and i == 1 and j == m//2:
                    finestra(f,u,y,z+.05,.25,.47,liv=min(1,liv),vetro=vetro,persiane=persiane)
                    f.block(u,y-.14,z+.03,.62,.28,.045,'Cantaria')
                    ringhiera(f,u,y-.27,z+.05,.6)
                    if liv > 1:
                        geranio(f,u,y-.24,z+.1,.5,10)
                    continue
                alto = .3 if i == n-1 else .36
                finestra(f,u,y,z+.2,.21,alto,liv=liv,vetro=vetro,persiane=persiane)
                if liv > 1 and sorte.random() < fiori:
                    geranio(f,u,y-.01,z+.16,.24)
                elif liv > 1 and k == 0 and i > 1 and sorte.random() < .16:
                    bucato(f,(u-.32,y-.2,z+.12),(u+.32,y-.2,z+.12),alto=.22)
    alto = .19*(w if gira else l)
    g, a, b = (Assi(q,0,0,0,pi/2),l,w) if gira else (q,w,l)
    if tetto == 'due':
        due_falde(g,a,b,H+.03,alto,tegole,muro=muro,colmo='Colmo' if liv else None)
    else:
        quattro_falde(q,w,l,H+.03,.19*min(w,l)+.02,tegole,colmo='Colmo' if liv else None)
    if comignolo:
        u, v = sorte.choice((-1,1))*.27*w, sorte.uniform(-.05,.2)*l
        camino(q,u,v,H+.05,H+alto+.2,muro if not di_pietra else 'Mattone',tegole)
        CAMINI.append(q.punto(u,v,H+alto+.34))
    if altana:                                                # a covered roof terrace
        g = Assi(q,-.16*w,.05*l,H+.5*alto)
        g.block(0,0,.02,.95,.9,.2,muro)
        for s in (-1,1):
            for t in (-1,1):
                g.block(s*.42,t*.39,.36,.075,.075,.56,'Legno chiaro')
        due_falde(g,.95,.9,.66,.15,tegole,.09,None)
        ringhiera(g,0,-.4,.12,.8)
    return H+alto


def ringhiera(f, u, y, z, w, h=.25, gap=.085, m='Ferro'):
    """An iron railing in the plane v = y."""
    for t,r in ((h,.022),(.03,.015)):
        f.block(u,y,z+t,w,.02,r,m)
    n = max(3,round(w/gap))
    for i in range(n+1):
        lastra(f,u+(i/n-.5)*(w-.02),y-.002,z,.012,h,m)


rioni, CASE = {}, []
CAMINI = []                                                   # the mouths of the chimneys


def appoggio(x, d, w, l, turn, k=1.):
    """The highest and the lowest ground under a house."""
    c, s = cos(turn), sin(turn)
    z = [suolo(x+k*(c*u-s*v),d+k*(s*u+c*v)) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2)]
    return .7*max(z)+.3*sum(z)/len(z), min(z)


def costruisci(x, d, turn, w=2.2, l=2., n=3, *, k=1., gioco=.08, rione='Borgo', forza=False, piano=None, **stile):
    """Build a house if its plot is free. k is its scale."""
    if not forza and not libero.fits(x,d,k*w+gioco,k*l+gioco,turn):
        return False
    libero.reserve(x,d,k*w+gioco,k*l+gioco,turn,fixed=True)
    z, basso = appoggio(x,d,w,l,turn,k)
    z = z if piano is None else piano
    q = Assi(rioni.setdefault((rione,round(d/11.)),city_parts()),x,d,z,turn,k)
    casa(q,w,l,n,fondo=max(.5,(z-basso)/k+.4),**stile)
    CASE.append((x,d,z,turn,w*k,l*k,k))
    return True


for i in range(0,len(ASSE),3):                                # nobody builds on the walkway or in a lane
    x, d = ASSE[i][:2]
    libero.reserve(x,d,.7,1.2,PONTE.verso[i],fixed=True)
for line,w in VIE:
    for x,d,a in passi(line,.5):
        libero.reserve(x,d,.56,2*w+.1,a,fixed=True)


def al_ponte(u, lato, w, l, turn=0., stacco=0.):
    """Middle of a house of w x l whose side touches the walkway at u. lato is -1 for the right, 1 for the left."""
    x, d, a = PONTE.su(u)
    t = turn-a
    mezzo = .5*(w*abs(sin(t))+l*abs(cos(t)))                  # half its extent across the walkway
    return accanto(x,d,a,lato*(LARGO+mezzo+.02+stacco))


def al_punto(d, su=0.):
    """The metre of the walkway that lies at the depth d."""
    return min((abs(p[1]-d),u) for p,u in zip(ASSE,PONTE.tratti))[1]+su


# x, d, height and heading of the houses that lean on the walkway: metre, side, width, depth, storeys, turn (None: along it), gap, style.
u_ = al_punto
SUL_PONTE = [
    (u_(-58.),-1,2.6,2.3,2,.08,0.,{}), (u_(-50.),-1,2.5,2.2,3,.05,0.,dict(balcone=True)), (u_(-42.),-1,2.3,2.2,3,.12,0.,{}), (u_(-33.6),-1,2.6,2.2,3,.1,0.,dict(altana=True)), (u_(-26.2),-1,2.2,2.,3,.1,0.,dict(gira=True)),
    (u_(-60.),1,2.4,2.2,2,-.05,0.,{}), (u_(-53.),1,2.4,2.2,3,-.03,0.,{}), (u_(-46.4),1,2.2,2.2,2,.06,0.,{}), (u_(-39.8),1,2.5,2.2,3,.0,0.,dict(loggia=True,muro='Intonaco crema')), (u_(-33.),1,2.3,2.1,3,.08,0.,dict(gira=True,muro='Intonaco rosa chiaro')),
    (u_(-26.4),1,2.4,2.2,4,.0,0.,dict(muro='Intonaco sabbia')), (u_(-20.),1,2.2,2.1,4,.05,0.,dict(muro='Intonaco pesca')), (u_(-14.2),1,2.4,2.,4,-.1,0.,dict(muro='Intonaco crema')),
    (FINE-6.1,-1,2.,1.5,2,None,0.,dict(tetto='due')), (FINE-15.6,-1,2.1,1.6,2,None,0.,{}),
    (FINE-3.2,1,2.1,1.9,5,None,.42,dict(loggia=True)), (FINE-7.9,1,2.3,2.,6,None,.42,{}), (FINE-15.8,1,2.2,2.,6,None,.42,{}), (FINE-19.,1,2.3,2.,5,None,.42,dict(gira=True))]
for u,lato,w,l,n,turn,stacco,stile in SUL_PONTE:
    x, d, a = PONTE.su(u)
    t = a if turn is None else turn
    x, d = al_ponte(u,lato,w,l,t,stacco)
    costruisci(x,d,t,w,l,n,forza=True,rione='Acquedotto',liv=2 if d < 0 else 1,**stile)
    if stacco:
        k = max(1,int((w-.14)/.66))                           # the door stands between two windows
        o = 0. if k%2 == 0 else .5*(w-.16)/k
        APERTURE[1].append((u+o-.24,u+o+.24))
        PONTICELLI.append((u+o,o,stacco,CASE[-1]))

for d0,da,a_ in ((-6.6,-15.6,-30.), (-11.8,-15.4,-30.), (-17.6,-14.9,-30.), (-23.6,-14.4,-28.), (-29.8,-13.9,-28.), (-36.4,-12.9,-26.), (-43.4,-11.,-25.), (-50.6,-9.6,-24.), (-58.,-8.,-22.)):
    x = da
    while x > a_:                                             # rows of houses and gardens on the left
        w = sorte.uniform(1.9,2.7)
        if sorte.random() < .72:
            costruisci(x-w/2,d0+sorte.uniform(-.5,.5),sorte.uniform(-.12,.16),w,sorte.uniform(1.9,2.2),sorte.choice((2,2,3,3,4)),gira=sorte.random() < .3,loggia=sorte.random() < .12,liv=2 if abs(x) < 20. else 1)
            x -= w+sorte.choice((.02,.02,.3,1.4))
        else:
            x -= sorte.uniform(1.8,3.)
GALLENGA = -12.55,1.15,-.1                                    # the brick palace beside the Etruscan Arch
libero.reserve(*GALLENGA[:2],4.3,3.1,GALLENGA[2],fixed=True)
for x in np.arange(-16.4,-34.,-2.35).tolist():               # houses along the street to the Etruscan Arch
    w = sorte.uniform(1.9,2.3)
    y = float(np.interp(-x,[-p[0] for p in BORGO],[p[1] for p in BORGO]))
    costruisci(x,y+1.75,sorte.uniform(-.05,.05)-.05,w,1.9,sorte.choice((2,3,3)),k=.94,liv=1)


def profferlo(f, u0, u1, y, z, m, largo=.52):
    """An outside stair along the front y, from the ground at u0 up to a door at z above u1, with an arch below its landing."""
    n, s = max(4,round(z/.13)), 1 if u1 > u0 else -1
    for i in range(n):
        u, h = u0+(u1-u0)*(i+.5)/n, z*(i+1)/n
        f.block(u,y-largo/2,h/2-.35,abs(u1-u0)/n,largo,h+.66,m)
        f.block(u-s*.01,y-largo/2-.01,h,abs(u1-u0)/n+.02,largo+.03,.04,'Cantonale')
    f.block(u1+s*.36,y-largo/2,z/2-.35,.72,largo,z+.66,m)
    f.block(u1+s*.36,y-largo/2-.01,z,.76,largo+.03,.045,'Cantonale')
    arco_cieco(f,u1+s*.36,y-largo-.004,-.02,.4,.62*z,'Ombra',.05)
    arco_cieco(f,u1+s*.36,y-.008,z+.02,.32,.56,'Porta',.06)
    for i in range(6):                                        # an iron rail
        t = min(1.,i/4)
        u, h = (u0+(u1-u0)*t,z*t) if i < 5 else (u1+s*.7,z)
        f.tube((u,y-largo+.03,h),(u,y-largo+.03,h+.3),.012,'Ferro',n=4)
        if i:
            f.tube((v,y-largo+.03,g+.3),(u,y-largo+.03,h+.3),.015,'Ferro',n=4)
        v, g = u, h


def casale(x, d, turn, muro, tegole='Coppi vecchi', *, specchio=1, torre=True, k=1.):
    """A farmhouse: a stone block with an outside stair, a low wing and a tower for doves."""
    libero.reserve(x,d-.3*k,4.8*k,3.2*k,turn,fixed=True)
    z, basso = appoggio(x,d,4.2,2.2,turn,k)
    q = Assi(rioni.setdefault(('Casali',round(d/11.)),city_parts()),x,d,z,turn,k)
    fondo, e = (z-basso)/k+.4, specchio
    casa(Assi(q,-.35*e,.0),2.7,2.1,2,h=.68,muro=muro,tegole=tegole,fondo=fondo,porta=False,persiane='Persiana marrone',fiori=.5)
    profferlo(Assi(q,-.35*e,0.),-1.25*e,-.05*e,-1.05,.72,muro)
    casa(Assi(q,1.62*e,.22),1.45,1.6,1,h=.74,muro=muro,tegole='Coppi',fondo=fondo,persiane=None,comignolo=False)
    if torre:
        f = Assi(q,-1.95*e,.42)
        h = casa(f,1.12,1.12,4,h=.6,muro=muro,tegole=tegole,tetto='quattro',fondo=fondo,persiane=None,comignolo=False,porta=False,fiori=0.)
        for i in range(5):                                    # holes for the doves
            for j in range(2):
                lastra(f,(i-2)*.15,-.56-.012,2.02+.14*j,.06,.075,'Ombra')
        f.block(0,-.6,1.98,.86,.09,.035,'Cantaria')
    CASE.append((x,d,z,turn,4.4*k,2.2*k,k))
    return q


casale(7.5,-28.3,.1,'Pietra di casa')
casale(8.9,-12.9,-.06,'Intonaco rosa chiaro','Coppi',specchio=-1,torre=False)
casale(17.4,-10.6,-.16,'Pietra di casa',specchio=-1)
casale(19.6,-32.6,-.2,'Pietra rosa','Coppi')
for x,d,t,w,l,n,k in ((7.35,-8.45,.74,2.3,1.9,3,dict(muro='Intonaco terracotta',balcone=True)), (10.6,-3.5,-.12,2.4,2.,3,dict(muro='Intonaco crema',loggia=True)), (1.5,-18.7,.3,2.4,2.,2,dict(muro='Intonaco pesca',altana=True)),
                      (12.9,-5.2,-.1,2.1,1.9,2,dict(muro='Pietra di casa')), (15.3,-3.1,-.14,2.4,1.9,2,dict(muro='Intonaco ocra',gira=True)), (19.6,-3.4,-.16,2.6,2.,3,dict(muro='Intonaco rosa antico')),
                      (22.6,-4.6,-.2,2.2,2.,2,dict(muro='Pietra di casa')), (14.6,-17.6,-.1,2.3,1.9,2,dict(muro='Intonaco crema',gira=True)), (20.8,-18.7,-.2,2.6,2.,2,dict(muro='Intonaco terracotta'))):
    if not costruisci(x,d,t,w,l,n,liv=2 if x < 16. else 1,**k):
        print('NIENTE POSTO',x,d,flush=True)

def gonfaloni(b):
    """Five districts of Perugia. Hang the standards over alternate spandrels, clear of the steps."""
    surface('Filato d’oro','ffcf69',.48,.23,glow=.45)
    surface('Avorio','fff4d9',.6,glow=.27)
    for i,(nome,tinta) in enumerate((('Eburnea','107457'),('San Pietro','ffbd23'),
                                    ('Sant’Angelo','b51b31'),('Santa Susanna','1b559d'),('Sole','fffaeb'))):
        c = ARCHI[2*i+1][0]-PASSO/2
        x,d,t = PONTE.su(c)
        q = Assi(b,x,d,quota(c)+.12,t)
        surface(nome,tinta,.85,glow=.16)
        v, oro, avorio = -LARGO-.14, 'Filato d’oro', 'Avorio'
        q.tube((-.52,v,0),(.52,v,0),.026,oro)
        for s in (-1,1):
            q.tube((s*.38,v,0),(s*.38,-LARGO+.03,0),.019,'Ferro',n=6)
        for cloth,w,h,y in ((oro,.431,1.32,v),(nome,.396,1.265,v-.009)):
            q.face([(-w,y,0),(-w,y,-h+.29),(0,y,-h),(w,y,-h+.29),(w,y,0)],cloth)
        # Small, high-contrast emblems for the phone crop. The two ends of the causeway
        # turn away from the camera, so keep the charges clear of the side borders.
        def emblem(points,thread=avorio):
            q.face([(u,v-.019,z-.56) for u,z in points],thread)
        if i == 0:                                            # the elephant and ivory tower
            emblem([(-.29,.05),(-.24,-.21),(-.14,-.21),(-.13,-.1),(.05,-.1),(.09,-.21),
                    (.17,-.21),(.15,-.045),(.2,0),(.23,-.15),(.31,-.1),(.26,.115),(.14,.16),
                    (.06,.085),(-.185,.085)])
            emblem([(-.15,.11),(.036,.11),(.046,.285),(-.16,.285)],oro)
        elif i == 1:                                          # crossed keys
            for s in (-1,1):
                y = v-.022-.017*s
                q.tube((-.245*s,y,-.79),(.165*s,y,-.4),.037,'Ombra',n=6)
                q.tube((-.19*s,y,-.75),(-.26*s,y,-.66),.04,'Ombra',n=6)
                q.tube((.17*s,y+.025,-.4),(.17*s,y-.025,-.4),.1,'Ombra',n=8)
        elif i == 2:                                          # a winged sword
            for s in (-1,1):
                emblem([(s*.048,-.085),(s*.224,.014),(s*.323,.198),(s*.054,.095)],oro)
            emblem([(-.04,-.24),(.04,-.24),(.035,.214),(0,.324),(-.035,.214)])
            q.block(0,v-.046,-.71,.29,.021,.048,oro)
        elif i == 3:                                          # the chain above the lake
            for z in (-.16,-.025):
                emblem([(u*.072,z+.048*cos(u*pi*.5)+w) for w,s in ((0,1),(.058,-1))
                        for u in range(-4*s,5*s,s)])
            for j in range(-2,3):
                q.block(.111*j,v-.025-.005*(j%2),-.41,.114,.032,.104-.051*(j%2),oro)
        else:                                                 # radiant sun
            emblem([(r*cos(j*pi/10),r*sin(j*pi/10)) for j in range(20)
                    for r in [(.35,.161)[j%2]]],'San Pietro')
            q.tube((0,v-.023,-.56),(0,v-.041,-.56),.12,'Sant’Angelo',n=12)


acq = city_parts()
acquedotto(acq)
for s in (-1,1):
    a = 0.
    for e,f in sorted(APERTURE[s])+[(FINE-.1,0.)]:
        parapetto(Lungo(acq,ASSE),s,a,e)
        a = f
for p in PONTICELLI:
    ponticello(acq,*p)
scaletta(Lungo(acq,ASSE))
gonfaloni(acq)
acq.draw('Acquedotto medievale',0,0,0)
pavimento()

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Mura e Arco Etrusco')
ARCO = -7.0,4.1,-.06                                          # the gate: place and turn
SCALE = 8.4                                                   # x of the stairs of Via Appia
LINEA = [(x,float(muro(x))) for x in np.arange(-37.,37.1,.5).tolist()]
_mu = Lungo(None,LINEA).tratti


def mura():
    b = city_parts()
    q = Lungo(b,LINEA)
    a_u = lambda x: float(np.interp(x,[p[0] for p in LINEA],_mu))
    a_x = lambda u: float(np.interp(u,_mu,[p[0] for p in LINEA]))
    strada = lambda u: float(cima(a_x(u)))
    def piedi(u):
        x, d, a = q.su(u)
        return _davanti(*accanto(x,d,a,-.3))-.4
    def liscio(x0, x1):
        n = max(1,round((x1-x0)/.6))
        for i in range(n):
            u0, u1 = a_u(x0+(x1-x0)*i/n), a_u(x0+(x1-x0)*(i+1)/n)
            q.face([(u0,-.34,piedi(u0)),(u1,-.34,piedi(u1)),(u1,-.1,strada(u1)),(u0,-.1,strada(u0))],'Mura')
    liscio(-37.,ARCO[0]-2.)
    liscio(5.6,37.)
    x0, passo, r = ARCO[0]+2.55, 1.86, .7
    archi = [(a_u(x0+.95+passo*i),r,strada(a_u(x0+.95+passo*i))-.42-r) for i in range(int((5.6-x0-.3)/passo))]
    arcate(q,-.12,.3,a_u(ARCO[0]+1.7),a_u(5.6),archi,strada,piedi,'Mura',n=9,sotto='Pietra scura')
    for c,e,z in archi:                                       # the arches that carry the street between the gate and the aqueduct
        cunei(q,c,-.12,z,e,largo=.13,passo=.2)
        q.face([(c-e,.3,piedi(c-e)),(c+e,.3,piedi(c+e)),(c+e,.3,z+e),(c-e,.3,z+e)],'Pietra scura')
    for x in np.arange(11.2,34.,3.4).tolist():                # buttresses
        u = a_u(x)
        rings(q,[[(u-e,-.3-o,z),(u+e,-.3-o,z),(u+e,.0,z),(u-e,.0,z)] for z,e,o in ((piedi(u),.42,.42),(strada(u)-.55,.3,.05),(strada(u)-.4,.28,-.18))],'Mura')
    for x0,x1 in ((-37.,ARCO[0]-1.9),(ARCO[0]+1.95,6.08),(7.14,SCALE-.7),(SCALE+.7,37.)):          # parapet and coping
        n = max(1,round((x1-x0)/.6))
        for i in range(n):
            trave(q,a_u(x0+(x1-x0)*i/n),a_u(x0+(x1-x0)*(i+1)/n),-.1,.03,lambda u: strada(u)-.02,lambda u: strada(u)+.24,'Mura')
            trave(q,a_u(x0+(x1-x0)*(i+.02)/n),a_u(x0+(x1-x0)*(i+.98)/n),-.135,.065,lambda u: strada(u)+.235,lambda u: strada(u)+.29,'Cantonale',True)
    b.draw('Mura urbiche',0,0,0)


def arcata(q, w0, z0, z1, w, h, spesso, m, n=10, base=None):
    """A wall w0 wide with one round-arched passage through it, down to base."""
    a, base = w/2, z0-1. if base is None else base
    arco = [(-a*cos(pi*i/n),z0+h-a+a*sin(pi*i/n)) for i in range(n+1)]
    for y,flip in ((0.,False),(spesso,True)):
        faces = [[(-w0/2,y,base),(-a,y,base),(-a,y,arco[0][1]),(-w0/2,y,arco[0][1])],[(a,y,base),(w0/2,y,base),(w0/2,y,arco[-1][1]),(a,y,arco[-1][1])],
                 [(-w0/2,y,arco[0][1]),(-a,y,arco[0][1]),(-a,y,z1),(-w0/2,y,z1)],[(a,y,arco[-1][1]),(w0/2,y,arco[-1][1]),(w0/2,y,z1),(a,y,z1)]]
        faces += [[(p[0],y,p[1]),(e[0],y,e[1]),(e[0],y,z1),(p[0],y,z1)] for p,e in zip(arco,arco[1:])]
        for k in faces:
            q.face(k[::-1] if flip else k,m)
    volta = [(-a,base)]+arco+[(a,base)]
    for p,e in zip(volta,volta[1:]):
        q.face([(p[0],0,p[1]),(p[0],spesso,p[1]),(e[0],spesso,e[1]),(e[0],0,e[1])],m)


def arco_etrusco(q):
    """The gate of the Etruscan walls: two tapering towers of large blocks, and between them two round arches one above the other."""
    T = 'Travertino'
    for s,w0,w1,h in ((-1,1.66,1.3,3.95),(1,1.7,1.36,3.6)):
        g = Assi(q,s*1.42,.15)
        frieze(g,0,0,[(-1.4,w0+.16,1.96),(.22,w0+.1,1.9),(.24,w0,1.8),(h,w1,1.42)],T)
        frieze(g,0,0,[(h,w1+.12,1.54),(h+.1,w1+.12,1.54)],'Cantonale')
        if s < 0:                                             # the loggia of the Renaissance on the left tower
            for u in (-.56,-.19,.19,.56):
                for v in (-.6,.6):
                    lathe(g,u,v,[(h+.1,.06),(h+.16,.05),(h+.62,.042),(h+.66,.07)],'Cantonale',7)
            g.block(0,.1,h+.4,1.1,.9,.62,'Intonaco crema')
            g.block(0,0,h+.75,w1+.06,1.46,.16,'Cantonale')
            due_falde(g,w1+.06,1.4,h+.85,.28,'Coppi vecchi',.12,'Cantonale')
        else:                                                 # rubble and grass on the other
            g.block(0,.0,h+.16,w1-.1,1.2,.14,'Pietra scura')
    g = Assi(q,0,-.12)
    arcata(g,1.5,0.,2.02,.86,1.72,1.1,T,12,-1.4)
    cunei(g,0,0.,1.29,.43,largo=.24,m=('Cantonale','Travertino'),passo=.19,fuori=.03)
    archivolt(g,0,-.07,1.29,.67,.67,.06,.08,'Cantonale',14)
    g.block(0,.5,2.06,1.5,1.12,.09,'Cantonale')
    g.block(0,.52,2.28,1.46,1.06,.36,T)
    for i in range(6):                                        # pilasters and round shields
        g.block((i/5-.5)*1.3,-.035,2.28,.1,.06,.36,'Cantonale')
        if i < 5:
            c = ((i+.5)/5-.5)*1.3
            g.add([(c+.075*cos(tau*j/10),-.045,2.28+.075*sin(tau*j/10)) for j in range(10)],[tuple(range(10))],'Cantonale')
    g.block(0,.5,2.5,1.5,1.14,.08,'Cantonale')
    arcata(g,1.5,2.54,3.72,.8,.98,.42,T,12,2.54)
    lastra(g,0,.4,2.54,.86,1.,'Travertino in ombra')
    finestra(g,0,.4,2.72,.2,.34,liv=1,vetro='honey')
    cunei(g,0,0.,3.12,.4,largo=.2,m=('Cantonale','Travertino'),passo=.18,fuori=.03)
    g.block(0,.72,3.1,1.5,.6,1.24,T)
    g.block(0,.46,3.76,1.6,1.2,.09,'Cantonale')


def arrivo(q):
    """The street that climbs through the gate, between its house walls."""
    n = 10
    for i in range(n):
        z0, z1 = -.17+.149*i, -.17+.149*(i+1)
        q.face([(-.6,-1.1+.55*i,z0),(.6,-1.1+.55*i,z0),(.6,-1.1+.55*(i+1),z1),(-.6,-1.1+.55*(i+1),z1)],'Selciato')
    for s in (-1,1):
        k = [(s*.6,.9,-.5),(s*.6,4.6,-.5),(s*.6,4.6,2.2),(s*.6,.9,2.2)]
        q.face(k if s < 0 else k[::-1],'Pietra di casa')
    lastra(q,0,4.55,.6,1.3,2.4,'Intonaco sabbia')
    arco_cieco(q,-.1,4.54,1.2,.36,.6,'Porta')


mura()
b = city_parts()
PORTA = Assi(b,ARCO[0],ARCO[1],_davanti(ARCO[0],ARCO[1]-.6),ARCO[2])
arco_etrusco(PORTA)
arrivo(PORTA)
b.draw('Arco Etrusco',0,0,0)
libero.reserve(ARCO[0],ARCO[1]+1.,5.4,4.4,fixed=True)

def palazzo_gallenga(q):
    """A large palace of brick, its windows framed in pale stone."""
    w, l, n, h = 3.8, 2.6, 4, .66
    H = n*h+.1
    q.block(0,0,H/2-.6,w,l,H+1.2,'Mattoni')
    quattro_falde(q,w,l,H+.12,.5,'Coppi vecchi',.17)
    q.block(0,0,H+.0,w+.16,l+.16,.09,'Cantonale')
    q.block(0,0,H+.07,w+.28,l+.28,.06,'Cantonale')
    for k,f,span,y in lati(q,w,l):
        f.block(0,y-.018,-.36,span+.036,.05,1.,'Cantaria')
        for i in (1,3):
            f.block(0,y-.02,i*h+.05,span+.03,.05,.045,'Cantonale')
        m = round(span/.52)
        for s in (-1,1):
            f.block(s*(span/2-.07),y-.016,H/2+.05,.16,.05,H-.14,'Cantonale')
        for i in range(n):
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(span-.36), i*h
                if k == 0 and i == 0 and j == m//2:           # the portal
                    f.block(u,y-.03,.33,.6,.07,.92,'Cantonale')
                    arco_cieco(f,u,y-.066,-.1,.36,.74,'Porta',0,n=9)
                    continue
                finestra(f,u,y,z+(.2 if i else .26),.2,(.24,.38,.36,.24)[i],liv=2,vetro=sorte.choice(accesi) if sorte.random() < .3 else None,bordo='Cantonale')
                if i in (1,2):
                    f.block(u,y-.04,z+(.2 if i else .26)+.38+.09,.36,.09,.04,'Cantonale')
    camino(q,-1.1,.3,H+.2,H+.72,'Mattoni','Coppi vecchi')
    camino(q,1.2,.3,H+.2,H+.7,'Mattoni','Coppi vecchi')


b = city_parts()
palazzo_gallenga(Assi(b,*GALLENGA[:2],appoggio(*GALLENGA[:2],3.8,2.6,GALLENGA[2])[0],GALLENGA[2]))
b.draw('Palazzo Gallenga',0,0,0)

X, D = np.meshgrid(np.linspace(-35.,35.,141),np.linspace(0.,1.,32),indexing='ij')
D = muro(X)*(1.-D)+20.*D
taglio = ~((np.abs(X-ARCO[0]) < .5)&(D < 8.6))
taglio = taglio[1:,1:]&taglio[:-1,1:]&taglio[1:,:-1]&taglio[:-1,:-1]
_s = D-muro(X)
citta = (_s < np.interp(X,(-10.,-9.7,11.,18.,25.,26.),(3.2,12.,12.,7.6,5.6,3.2)))[:-1,:-1]                # paved lanes in the town, olives and grass on the slopes beside it
manto('Open forum',X,D-.02*(D < muro(X)+.01),colle(X,D),taglio&citta,'Selciato')
manto('Castle hill',X,D,colle(X,D),taglio&~citta,'Uliveto',Secco=.8*dolce((rumore(.24*X,.24*D,83)+.1)/.4),Terra=.6*dolce((3.9-_s)/.7))

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Centro storico')


def bifora(f, u, y, z, w, h, luci=2, m='Cantaria', vetro='smoke'):
    """A pointed window of two or three lights."""
    a, n = w/2, 5
    def ogiva(p, q_, k):
        return [(u-p,y-k,z)]+[(u+p,y-k,z)]+[(u+p*cos(pi*i/n),y-k,z+h-.75*p+q_*sin(pi*i/n)) for i in range(n+1)]
    f.face(ogiva(a+.035,.75*a+.06,.006),m)
    f.face(ogiva(a,.75*a,.012),vetro)
    for i in range(1,luci):
        lastra(f,u+w*(i/luci-.5)+.006,y-.018,z,.022,h-.4*a,m)


def san_lorenzo(q):
    """The cathedral: a tall plain hall with narrow windows, its choir to the west, and the bell tower beside it."""
    w, l, H, m = 3.3, 1.9, 1.72, 'Pietra rosa'
    q.block(0,0,H/2-.5,w,l,H+1.,m)
    due_falde(q,w,l,H+.03,.5,'Coppi vecchi',.1,m)
    q.block(0,-l/2-.03,H-.05,w+.06,.08,.07,'Cantaria')
    for i in range(5):                                        # buttresses, and windows between them
        u = (i/4-.5)*(w-.2)
        q.block(u,-l/2-.08,.5*H-.4,.15,.2,H+.55,m)
        if i < 4:
            bifora(q,u+(w-.2)/8,-l/2,.72,.24,.8,2)
    g = Assi(q,0,-l/2-.3)
    g.block(0,.0,.1,w-.1,.5,1.,m)
    una_falda(g,w-.1,.5,.6,.72,'Coppi vecchi',.05,m)
    raggio = [(.78*cos(a),.78*sin(a)) for a in (-pi/2,-pi/4-.12,-.0,pi/4+.12,pi/2)]          # the choir
    for h0,h1,r0,r1,mat in ((-.5,1.36,1.,1.,m),(1.33,1.42,1.07,1.07,'Cantaria'),(1.42,1.8,1.1,.05,'Coppi vecchi')):
        for (a,b_),(c,e) in zip(raggio,raggio[1:]):
            q.face([(w/2-.05+a*r0,b_*r0,h0),(w/2-.05+c*r0,e*r0,h0),(w/2-.05+c*r1,e*r1,h1),(w/2-.05+a*r1,b_*r1,h1)],mat)
    for (a,b_),(c,e) in zip(raggio,raggio[1:]):
        t = atan2(e-b_,c-a)
        bifora(Assi(q,w/2-.05+(a+c)/2,(b_+e)/2,0,t),0,0,.5,.17,.66,2)
    g = Assi(q,w/2+.42,l/2+.12)                               # the bell tower
    frieze(g,0,0,[(-.6,.74,.74),(1.4,.7,.7),(1.43,.78,.78),(1.48,.78,.78),(1.48,.68,.68),(2.16,.66,.66),(2.19,.75,.75),(2.25,.75,.75),(2.25,.64,.64),(2.88,.62,.62),(2.91,.76,.76),(2.98,.76,.76)],m)
    frieze(g,0,0,[(2.98,.7,.7),(3.4,.02,.02)],'Coppi vecchi')
    for k,f,span,y in lati(g,.64,.64):
        for u in (-.13,.13):
            arco_cieco(f,u,y-.01,2.33,.15,.44,'Ombra calda',.03)
        arco_cieco(f,0,y-.03,1.7,.14,.32,'Ombra',.03)
    q.tube((w/2+.42,l/2+.12,3.4),(w/2+.42,l/2+.12,3.6),.014,'Ferro',n=4)
    q.tube((w/2+.36,l/2+.12,3.52),(w/2+.48,l/2+.12,3.52),.012,'Ferro',n=4)


def merlatura(q, w, l, z, m, passo=.19, largo=.115, alto=.15, t=.07):
    """Square merlons round a platform."""
    for span,out,turn in ((w,l,0.),(l,w,pi/2)):
        f, n = Assi(q,0,0,0,turn), max(2,round(span/passo))
        for s in (-1,1):
            for i in range(n):
                f.block((i+.5)/n*(span-largo*.1)-span/2,s*(out/2-t/2),z+alto/2,largo,t,alto,m)


def palazzo_dei_priori(q):
    """The town hall: a long Gothic block of pale stone with rows of three-light windows under square battlements."""
    w, l, H, m = 1.95, 3.1, 1.92, 'Travertino'
    q.block(0,0,H/2-.5,w,l,H+1.,m)
    q.block(0,0,H-.02,w+.12,l+.12,.16,m)
    merlatura(q,w+.12,l+.12,H+.06,m)
    for k,f,span,y in lati(q,w,l):
        n = round(span/.115)
        for i in range(n):                                    # small arches under the battlements
            arco_cieco(f,((i+.5)/n-.5)*(span-.02),y,H-.2,.07,.1,'Ombra calda',0,n=5)
        for z in (.72,1.24):
            f.block(0,y-.012,z,span+.03,.04,.04,'Cantonale')
        n = max(3,round(span/.42))
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.12)
            bifora(f,u,y,1.32,.22,.34,3,'Cantonale','honey' if (i+k)%3 == 0 else 'smoke')
            bifora(f,u,y,.8,.22,.34,3,'Cantonale','honey' if (i+k)%4 == 1 else 'cool')
            finestra(f,u,y,.3,.12,.2,liv=1,vetro='smoke')
        if k == 0:                                            # the door of the hall of the notaries above its steps
            arco_cieco(f,-.3,y-.02,.06,.36,.56,'Porta',.09,'Cantonale')
            for i in range(4):
                lathe(f,-.3,y-.02,[(-.3,.62-.1*i),(-.12+.05*i,.62-.1*i)],'Cantonale',14)
    g = Assi(q,.42,.55)
    frieze(g,0,0,[(1.5,.66,.66),(2.78,.62,.62),(2.81,.72,.72),(2.9,.74,.74),(3.0,.74,.74)],m)
    merlatura(g,.74,.74,3.0,m,.185,.11,.14,.07)
    for k,f,span,y in lati(g,.62,.62):
        for u in (-.13,.13):
            arco_cieco(f,u,y-.012,2.28,.15,.38,'Ombra calda',.03)


def casatorre(q, w, h, m='Pietra di casa', tetto=False):
    """A medieval house tower."""
    frieze(q,0,0,[(-.8,w+.06,w+.06),(h,w,w),(h,w-.12,w-.12),(h-.1,w-.12,w-.12)],m)
    for k,f,span,y in lati(q,w,w):
        for z in (.35,.55,.76):
            lastra(f,.06*(-1)**round(10*z),y-.02,z*h,.07,.17,'Ombra')
    if tetto:
        quattro_falde(q,w,w,h+.02,.14,'Coppi vecchi',.07,None)


def campanile(q, h, w=.52, guglia=.8, m='Mattone'):
    """A slim bell tower with a pointed roof."""
    frieze(q,0,0,[(-.8,w,w),(.62*h,w,w),(.62*h+.02,w+.08,w+.08),(.62*h+.07,w+.08,w+.08),(.62*h+.07,w-.02,w-.02),(h,w-.02,w-.02),(h+.02,w+.1,w+.1),(h+.08,w+.1,w+.1)],m)
    rings(q,[[(.5*k*(w+.04)*cos(tau*i/8),.5*k*(w+.04)*sin(tau*i/8),z) for i in range(8)] for z,k in ((h+.08,1.),(h+.08+guglia,.03))],'Coppi vecchi')
    for k,f,span,y in lati(q,w-.02,w-.02):
        for u in (-.1,.1):
            arco_cieco(f,u,y-.004,.68*h+.05,.12,.24*h,'Ombra calda',.025,'Cantaria',6)


def in_citta(parti, name, x, d, turn, k=1., velo=.04, luce=.0, largo=1., lungo=1., affonda=.1):
    """Stand a monument in the town and keep its plot free."""
    libero.reserve(x,d,k*largo,k*lungo,turn,fixed=True)
    bd.put(parti,name,x,d,suolo(x,d)-affonda,turn,haze=velo,flood=luce,sky=.05,scale=k)


def monumento(fn, *a, **b):
    parti = city_parts()
    fn(Assi(parti),*a,**b)
    return parti


DUOMO, PRIORI = (3.2,12.4,-.6), (7.7,12.3,-.56)
libero.reserve(-2.75,6.5,2.5,1.9,fixed=True)                  # a square with a café
in_citta(monumento(san_lorenzo),'San Lorenzo',*DUOMO,1.,.06,.45,4.9,2.9,.26)
in_citta(monumento(palazzo_dei_priori),'Palazzo dei Priori',*PRIORI,1.,.06,.45,2.3,3.5,.3)
for x,d,w,h,t,velo,tetto in ((-2.6,9.,.5,2.6,-.1,.05,False), (-.4,11.,.46,2.7,.15,.09,True), (11.6,10.8,.5,2.6,-.2,.08,False), (14.6,9.4,.52,3.7,.1,.06,False), (19.4,7.6,.5,2.3,.1,.05,True)):
    in_citta(monumento(casatorre,w,h,'Pietra di casa' if x < 14. else 'Travertino',tetto),'Casatorre',x,d,t,1.,velo,.2,w+.1,w+.1)
in_citta(monumento(campanile,2.1,.46,.8),'Campanile',-13.4,8.4,.2,1.,.08,.4,.7,.7)
in_citta(monumento(campanile,1.7,.4,.55,'Pietra di casa'),'Campanile',10.6,8.2,-.2,1.,.05,.3,.6,.6)
in_citta(monumento(campanile,1.6,.38,.5,'Pietra rosa'),'Santa Maria Nuova',-5.4,8.4,.2,1.,.05,.3,.6,.6)

for r,(o,k,x0,x1,velo) in enumerate(((2.2,.78,-34.,34.,0.), (3.95,.68,-26.,30.,.04), (5.45,.6,-14.,25.,.08), (6.8,.54,-5.2,21.,.12), (8.,.49,-2.6,18.,.16), (9.1,.45,-.6,15.6,.2))):
    rioni[('Centro',r)] = b = city_parts()
    x = x0+sorte.uniform(0.,.6)
    while x < x1:                                             # rows of houses, smaller and paler as the hill climbs
        w, l, n = sorte.uniform(1.6,2.7), sorte.uniform(1.8,2.2), sorte.choice((2,2,2,3) if x < -9. else (2,3,3,3,4) if r < 4 else (2,3,3))
        d = float(muro(x+k*w/2))+o+sorte.uniform(-.14,.14)
        t = atan2(float(muro(x+k*w))-float(muro(x)),k*w)+sorte.uniform(-.1,.1)
        y = x+k*w/2
        if libero.fits(y,d,k*w-.1,k*l-.2,t) and abs(y) < lente.reach(d)+2.:
            libero.reserve(y,d,k*w-.12,k*l-.2,t,fixed=True)
            z, basso = appoggio(y,d,w,l,t,k)
            casa(Assi(b,y,d,z,t,k),w,l,n,h=.62,fondo=(z-basso)/k+.5,liv=1 if r < 3 else 0,tetto=sorte.choice(('due','due','quattro')),gira=sorte.random() < .35,loggia=sorte.random() < .1,
                 comignolo=sorte.random() < .75,luce=.34)
        x += k*w+(sorte.choice((0.,0.,.0,.05,.3)) if sorte.random() < .93 else .8)
for (rione,r),b in rioni.items():
    if rione == 'Centro':
        velo = (0.,.04,.08,.12,.16,.2)[r]
        if velo:
            bd.veil(b,velo,0.,.05)
    b.draw({'Centro':'Centro storico','Acquedotto':'Case dell’acquedotto'}.get(rione,'Case del borgo'),0,0,0)
ob = gerani.flush('Scarlet geraniums')
print('CASE',len(CASE),flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Valle umbra')
campagna = Random(1290)


def paese(n, largo, alto=1.5, tone=('efe0c6','e8cfa8','dcb08e','e9dcc8','d9c0a0')):
    """A village on the plain: small houses round a square bell tower."""
    b, orme = city_parts(), Plots()
    frieze(b,.15,0,[(-.3,.24,.24),(alto,.22,.22),(alto+.01,.29,.29),(alto+.05,.29,.29),(alto+.05,.25,.25),(alto+.24,.02,.02)],'dcc2a0')
    b.block(-.32,.1,.24,.72,.42,.9,'e2caa8')
    due_falde(Assi(b,-.32,.1),.72,.42,.69,.16,'a9614a',.05,'e2caa8',None,.03)
    orme.reserve(-.2,.05,1.1,.6,fixed=True)
    for _ in range(9*n):
        if n <= 0:
            break
        x, d, w, l, t = campagna.gauss(0.,.4)*largo, campagna.gauss(0.,.62), campagna.uniform(.42,.72), campagna.uniform(.36,.46), campagna.uniform(-.35,.35)
        if orme.reserve(x,d,w,l,t):
            h, q, muro_ = campagna.uniform(.24,.46), Assi(b,x,d,0.,t), campagna.choice(tone)
            q.block(0,0,h/2-.15,w,l,h+.3,muro_)
            due_falde(q,w,l,h+.01,.11,campagna.choice(('b06a4d','a55c43','bd7a58')),.04,muro_,None,.03)
            n -= 1
    return b


piana = bd.plain('Valle umbra',1290,near=34.,far=150.,level=lente.at(0.,.515,34.)[1],top=ORIZZONTE,turn=.42,cell=(10.,6.4),haze=(.14,.46),villages=0.,woods=.1,fill=False)
for u,top,n,largo in ((-20.5,.446,12,1.7), (-16.6,.436,9,1.4), (-13.2,.45,13,1.8), (-9.9,.437,12,1.6), (-10.8,.4215,14,2.2), (-6.6,.4285,13,1.9), (-3.6,.4205,12,2.), (-17.9,.4195,13,2.2), (-14.2,.4135,14,2.4), (-3.,.4115,13,2.6), (14.6,.4215,13,1.9), (18.6,.4275,12,1.8), (21.6,.4145,13,2.4), (12.6,.4125,13,2.5)):
    x, d = piana.spot(u,top)
    piana.put(paese(n,largo),x,d,campagna.uniform(-.3,.3),name='Paese',flood=.35,scale=.95*piana.size(d))
b, (x,d) = city_parts(), piana.spot(-6.9,.4155)                # the great dome in the plain below Assisi
b.block(0,0,.3,1.5,.62,.9,'ead9bd')
due_falde(b,1.5,.62,.76,.18,'b87a5c',.05,'ead9bd',None,.03)
lathe(b,.38,0,[(.6,.3),(1.12,.3),(1.13,.34),(1.18,.34)],'e6d2b2',12)
lathe(b,.38,0,[(1.18,.31),(1.36,.28),(1.52,.2),(1.62,.09),(1.64,.06),(1.78,.055),(1.86,.005)],'a9b0b0',12)
piana.put(b,x,d,-.35,name='Santa Maria degli Angeli',flood=.5,scale=1.35*piana.size(d))
piana.fill(kinds=lambda x,d: campagna.choices(('field','copse'),(.89,.11))[0],paving='93905a',lamps=0,glow=.12,leafy=.8,cypress=.34,rise=.16,
           crops=('8a9a54','d2b75c','a9a85a','6f8a4c','dcc684','b0895c','98a75e'))
bd.mountains('Appennino',[(-32,.9),(-20,1.),(-10,1.1),(-4,1.),(-1.5,1.25),(.6,1.45),(2.6,1.2),(5,1.),(8,1.2),(11,1.05),(15,.9),(20,1.1),(32,.8)],d=222.,foot=ORIZZONTE-.004,haze=.64,sky=.2,rugged=.45,seed=6,detail=.6)
bd.hills('Monti Martani',[(-32,.2),(0,.2),(4,.35),(8,.6),(12,.85),(15.5,1.05),(19,.95),(23,.7),(32,.6)],d=186.,foot=ORIZZONTE-.002,haze=.46,sky=.14,seed=9,detail=.6)
subasio = bd.mountains('Monte Subasio',[(-32,.35),(-26,.45),(-20,.75),(-16,1.2),(-13,1.62),(-10.4,1.9),(-8.2,2.),(-6.2,1.9),(-4.4,1.62),(-2.6,1.26),(-.8,.94),(1.4,.68),(3.8,.5),(7,.36),(32,.2)],
                       d=164.,foot=ORIZZONTE,haze=.3,sky=.1,rugged=.22,rock=('8f8d84','726f68'),cover=('4a6549','8a9560'),treeline=.62,mist=.14,seed=21,detail=.9,lights=(20,-20.,-10.))


def assisi():
    """The pale town at the foot of Monte Subasio: the basilica on its arches, steps of houses, the castle above."""
    b = city_parts()
    def posto(u, t, turn=0.):
        x, d, z = subasio.slope(u,t)
        return Assi(b,x,d,z,turn,1./lente.scale(d,z))
    for i in range(74):                                       # sizes are in metres of the frame
        r = campagna.randrange(5)
        u = -6.35+campagna.uniform(-.75,2.35)*(1.-.13*r)+.1*r
        q, w, h = posto(u,.9-.075*r-.035*(u+6.35)+campagna.uniform(-.012,.012),campagna.uniform(-.25,.25)), campagna.uniform(.11,.2), campagna.uniform(.1,.18)
        tone = campagna.choice(('f1dfc6','ead0b2','eed6c0','f4e8d6'))
        q.block(0,0,h/2-.06,w,.1,h+.12,tone)
        due_falde(q,w,.1,h,.028,campagna.choice(('c08a6e','cc9c80')),.01,tone,None,.008)
    q = posto(-7.55,.86,.12)                                  # San Francesco
    q.block(0,0,-.02,.95,.2,.32,'f0dfc8')
    for i in range(9):
        arco_cieco(q,(i-4)*.103,-.1,-.12,.066,.19,'b59b86',0,n=5,out=.004)
    q.block(.12,.02,.24,.56,.16,.24,'f6e9d6')
    due_falde(Assi(q,.12,.02),.56,.16,.36,.075,'b98468',.015,'f6e9d6',None,.01)
    q.block(.33,.1,.36,.11,.11,.62,'f0dfc8')
    for u,t,w,h in ((-5.8,.76,.055,.33), (-5.05,.72,.06,.37), (-4.5,.79,.05,.28)):
        posto(u,t).block(0,0,h/2,w,w,h,'efdcc4')
    q = posto(-5.55,.47)                                      # the castle on its knoll
    q.block(0,0,.03,.46,.12,.17,'e3cfb8')
    q.block(.05,0,.13,.13,.11,.32,'e8d6c0')
    q.block(-.21,0,.08,.075,.09,.24,'e3cfb8')
    bd.put(b,'Assisi',0,0,0,0.,haze=.24,flood=.4,paint=True,sky=.08)


assisi()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Terrazze e scale')


def muretti():
    """Dry-stone walls that carry the terraces, with a cap of rough slabs and some stones that stick out as steps."""
    b, xs = city_parts(), np.arange(-34.,34.01,.34)
    for k,(linea,*_) in enumerate(BALZE):
        ds = np.asarray(linea(xs),float)
        su, giu = pendio(xs,ds+1e-3).tolist(), pendio(xs,ds-1e-3).tolist()
        for i,((x,d),(e,f)) in enumerate(zip(zip(xs.tolist(),ds.tolist()),zip(xs[1:].tolist(),ds[1:].tolist()))):
            if max(su[i]-giu[i],su[i+1]-giu[i+1]) < .07 or abs(x) > lente.reach(d)+2.:
                continue
            b.face([(x,d-.1,giu[i]-.15),(e,f-.1,giu[i+1]-.15),(e,f-.05,su[i+1]+.03),(x,d-.05,su[i]+.03)],'Muro a secco')
            Assi(b,(x+e)/2,(d+f)/2,(su[i]+su[i+1])/2,atan2(f-d,e-x)).block(0,.02,.05,.335,.27+.04*(i%2),.09+.025*(i*7%3),'Cantonale' if i*5%7 == 0 else 'Muro a secco')
    for k,x in ((1,11.9),(2,12.6),(4,11.2),(3,14.9),(0,17.2),(5,13.4),(2,18.8)):
        linea = BALZE[k][0]
        d = float(linea(x))
        z0, z1 = (float(pendio(x+.6,d+s)) for s in (-.05,.05))
        for i in range(6):
            Assi(b,x+.22*i,float(linea(x+.22*i))-.17,z0+(z1-z0)*(i+.6)/6).block(0,0,0,.24,.26,.06,'Cantonale')
    b.draw('Muretti a secco',0,0,0)


def staccionata(b, punti, alto=.4, m='Legno grigio', passo=.62):
    """A paddock fence of split wood."""
    prima = None
    for x,d,_ in passi(punti,passo,.01):
        z = suolo(x,d)
        b.tube((x,d,z-.1),(x+sorte.uniform(-.015,.015),d,z+alto*sorte.uniform(1.,1.14)),.024,m,.02,n=5)
        if prima:
            for h in (.42,.86):
                b.tube((*prima[:2],prima[2]+h*alto),(x,d,z+h*alto),.016,m,n=4)
        prima = x,d,z


def lampada(b, x, d, z, h=1.3):
    """An iron post with a lantern on four sides."""
    lathe(b,x,d,[(z-.1,.05*h),(z+.07*h,.045*h),(z+.1*h,.026*h),(z+.2*h,.017*h),(z+.74*h,.012*h),(z+.77*h,.04*h)],'Ferro',7)
    lathe(b,x,d,[(z+.77*h,.045*h),(z+.92*h,.08*h)],'Lanterna',4,pi/4)
    lathe(b,x,d,[(z+.92*h,.095*h),(z+.98*h,.033*h),(z+1.03*h,.008*h)],'Ferro',4,pi/4)


luci = []                                                     # places of real lamps: x, d, z and power


def via_appia():
    """The broad stairs from the street behind the walls down to the quarter, in three flights between stone parapets."""
    b, w, d0 = city_parts(), .62, -2.7
    q = Assi(b,SCALE,d0)
    z, fine, lungo = _davanti(SCALE,d0-.1)+.03, float(cima(SCALE))+.004, float(muro(SCALE))-d0-.12
    rampe, n, piano = 3, 9, .56
    corsa, alzata, v = (lungo-2*piano)/(rampe*n), (fine-z)/(rampe*n), 0.
    filo = [(0.,z)]
    for r in range(rampe):
        for i in range(n):
            # The last flag continues into the street behind the city wall.
            landing = piano if r < rampe-1 else .2
            a = v+corsa+(landing if i == n-1 else 0.)
            q.face([(-w,v,z),(w,v,z),(w,v,z+alzata),(-w,v,z+alzata)],'Cantaria')
            q.face([(-w,v-.012,z+alzata),(w,v-.012,z+alzata),(w,a,z+alzata),(-w,a,z+alzata)],'Cantonale')
            v, z = a, z+alzata
        filo += [(v-landing,z),(v,z)]
    for s in (-1,1):
        u0, u1 = sorted((s*w,s*(w+.2)))
        for (a,h),(e,k) in zip(filo,filo[1:]):
            if e-a < .05:
                continue
            f, g = (min(_davanti(SCALE+s*.7,d0+t),_davanti(SCALE,d0+t))-.4 for t in (a,min(e,lungo-.4)))
            q.add([(u,p,m) for u in (u0,u1) for p,m in ((a,f),(e,g),(e,k+.3),(a,h+.3))],[(0,3,2,1),(4,5,6,7),(0,4,7,3)],'Mura')
            q.add([(u,p,m) for u in (u0-.03,u1+.03) for p,m in ((a,h+.29),(e,k+.29),(e,k+.35),(a,h+.35))],[(0,3,2,1),(4,5,6,7),(3,7,6,2),(0,4,7,3)],'Cantonale')
        for i,t in enumerate((0,2,4)):                        # pillars with lanterns at the landings
            a, h = filo[t]
            u, f = s*(w+.1), _davanti(SCALE+s*.7,d0+a)-.4
            q.block(u,a+(.0 if t else -.14),(h+.52+f)/2,.29,.29,h+.52-f,'Mura')
            q.block(u,a+(.0 if t else -.14),h+.55,.36,.36,.07,'Cantonale')
            if (i+(s > 0))%2 == 0:
                x, d, _ = q.punto(u,a+(.0 if t else -.14))
                lampada(b,x,d,h+.58,.8)
                luci.append((x,d-.14,h+1.24,22.))
    b.draw('Scalinata di Via Appia',0,0,0)
    return filo


muretti()
GRADONI = via_appia()                                         # height of the stairs after so many metres

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Orti, pergole e bucato')
vento = Random(77)
ORTAGGI = ('3d6a2e','5c8f39','84b04a','b3cd68', '6b8d80','9cb8a0', '86394f', '8b9d7e','b7c4a4', 'd8402f','f2b429','e9792e','f7f1e2','cf5590','6b4a2c')
verdura = Batch([foliage('Orto '+h,h) for h in ORTAGGI])     # 0-3 leaves, 4-5 cabbage, 6 red lettuce, 7-8 artichoke, 9-13 fruit and flowers, 14 the eye of a sunflower


def foglie(p, r, n, toni, alza, largo=.36, giro=0.):
    """A rosette of leaves round p."""
    for k in range(n):
        g = tau*k/n+giro+vento.uniform(-.2,.2)
        o, s = xyz(cos(g),sin(g),0), xyz(-sin(g),cos(g),0)*r*largo
        m, e = p+o*r*.55+up*r*alza, p+o*r*vento.uniform(.88,1.1)+up*r*alza*vento.uniform(.5,1.25)
        verdura.face([p,m-s,e,m+s],toni[k%len(toni)])


def bacca(p, r, t):
    """Something round: a fruit, a head of cabbage, a flower."""
    a, c = xyz(r,0,0), xyz(0,r,0)
    for f in ((p-a,p-c,p+up*r),(p-c,p+a,p+up*r),(p-a,p-up*r,p-c),(p-c,p-up*r,p+a)):
        verdura.face(list(f),t)


PASSI = dict(insalata=.29,cavoli=.4,pomodori=.42,fagioli=.38,zucchine=.56,carciofi=.56,fiori=.24)
canne = city_parts()


def ortaggio(kind, x, d, z, i):
    p, span = xyz(x,d,z+.02), TreeSpan(x,d,z,verdura)
    if kind == 'insalata':
        foglie(p,.15,7,(6,6,1) if i%7 in (2,3,4) else (2,3,2,1),.55,.5,.4*i)
        foglie(p+up*.03,.09,5,(6,13) if i%7 in (2,3,4) else (3,3,2),1.,.5,i)
    elif kind == 'cavoli':
        foglie(p,.21,8,(4,5,4),.5,.5,.4*i)
        bacca(p+up*.1,.1,5)
    elif kind == 'carciofi':
        foglie(p,.33,9,(7,8,7,8),.95,.17,.7*i)
        if i%2:
            verdura.face([p,p+up*.4+xyz(.012,0,0),p+up*.4-xyz(.012,0,0)],7)
            bacca(p+up*.43,.055,6)
    elif kind == 'zucchine':
        foglie(p+up*.1,.3,7,(0,1,2,1),.5,.55,.9*i)
        for k in range(2):
            g = 2.4*i+2.1*k
            foglie(p+xyz(.14*cos(g),.14*sin(g)-.05,.2),.075,5,(10,10,11),1.1,.5,g)
    elif kind == 'fiori':
        foglie(p,.13,6,(1,2,0),1.,.3,i)
        for k in range(3):
            g = 2.1*k+i
            bacca(p+xyz(.07*cos(g),.07*sin(g),.17+.03*k),.052,(10,11,13,12,9)[(i+k)%5])
    else:
        alto = .68 if kind == 'pomodori' else .86
        canne.tube((x,d,z-.05),(x+(.0 if kind == 'pomodori' else .1*(-1)**i),d,z+alto),.013,'Legno chiaro',n=4)
        for k in range(6 if kind == 'pomodori' else 8):
            g, h = 2.4*k+i, alto*(.16+.8*k/(6 if kind == 'pomodori' else 8))
            foglie(p+xyz(.07*cos(g),.07*sin(g),h),.15,4,(0,1,1,2) if kind == 'pomodori' else (1,2,2,3),.1,.42,g)
            if kind == 'pomodori' and k < 5 and (i+k)%4:
                bacca(p+xyz(.11*cos(g+1.),-.1,h),.043,9 if k < 4 else 11)
    span.finish()


def orto(x0, d0, w, l, turn, colture):
    """Rows that run away from the viewer, one crop to a row."""
    c, s = cos(turn), sin(turn)
    for j,kind in enumerate(colture):
        u, n = ((j+.5)/len(colture)-.5)*(w-.1), int((l-.1)/PASSI[kind])
        for i in range(n):
            v = ((i+.5)/n-.5)*(l-.1)
            a, b = u+vento.uniform(-.03,.03), v+vento.uniform(-.04,.04)
            x, d = x0+c*a-s*b, d0+s*a+c*b
            ortaggio(kind,x,d,suolo(x,d),i)
            if kind == 'fagioli' and i:
                canne.tube((x0+c*u-s*(v-l/n),d0+s*u+c*(v-l/n),suolo(x0+c*u-s*(v-l/n),d0+s*u+c*(v-l/n))+.8),(x0+c*u-s*v,d0+s*u+c*v,suolo(x,d)+.8),.012,'Legno chiaro',n=3)
    libero.reserve(x0,d0,w,l,turn,fixed=True)


def girasole(x, d, i):
    """Sunflowers turn their heads to us and to the evening sun."""
    z, h = suolo(x,d), vento.uniform(.62,.82)
    span, p = TreeSpan(x,d,z,verdura), xyz(x,d,z)
    verdura.face([p-xyz(.014,0,.03),p+xyz(.014,0,-.03),p+up*h],0)
    foglie(p+up*.3*h,.2,4,(0,1),.3,.4,i)
    foglie(p+up*.6*h,.17,4,(1,2),.35,.4,i+.8)
    a, r = -pi/2+vento.uniform(-.25,.75), vento.uniform(.1,.13)
    o, s, v = xyz(cos(a),sin(a),-.25), xyz(-sin(a),cos(a),0), xyz(.25*cos(a),.25*sin(a),1.)
    c = p+up*h+o*.05
    for k,t in ((1.,10),(.45,14)):
        verdura.face([c+(s*cos(tau*j/9)+v*sin(tau*j/9))*r*k*(1.12 if j%2 and k == 1. else .95)+o*(.02 if k < 1. else 0.) for j in range(9)],t)
    span.finish()


VIDEIRA = ('4f7a30','6f9a3a','94b84c','bccb62','a8653a')
tralci, pali = Batch([foliage('Vite '+h,h) for h in VIDEIRA]), city_parts()
surface('Uva','4b2f55',.45)
surface('Uva bianca','a9b75a',.45)
surface('Tovaglia','f4efe4',.8)
surface('Tovaglia rossa','c9493c',.8)


def pampino(p, r, t=None, giù=0.):
    """One vine leaf."""
    a, g = vento.uniform(0,tau), vento.uniform(-.45,.45)
    o, s = xyz(cos(a),sin(a),g-giù)*r, xyz(-sin(a),cos(a),vento.uniform(-.4,.4))*r*.66
    tralci.face([p-o,p-o*.1+s,p+o,p-o*.1-s],vento.choice((0,1,1,1,2,2,2,3,3,4)) if t is None else t)


def pergola(x0, d0, w, l, turn, alto=1.04, tavola=True, fitto=70):
    """Vines on a frame over a table, with grapes and a string of bulbs."""
    b, n, m, c, s = pali, max(2,round(w/1.3)), max(1,round(l/1.5)), cos(turn), sin(turn)
    def at(u, v):
        return x0+c*u-s*v, d0+s*u+c*v
    z0 = sum(suolo(*at(u,v)) for u in (-w/2,w/2) for v in (-l/2,l/2))/4
    span = TreeSpan(x0,d0,z0,tralci)
    for i in range(n+1):
        for j in range(m+1):
            u, v = (i/n-.5)*w, (j/m-.5)*l
            x, d = at(u,v)
            Assi(b,x,d,suolo(x,d),turn).block(0,0,(z0+alto-suolo(x,d))/2-.06,.12,.12,z0+alto-suolo(x,d)+.12,'Pietra di casa' if j == 0 else 'Legno chiaro')
            if i < n:
                b.tube((*at(u,v),z0+alto+.03),(*at(u+w/n,v),z0+alto+.03),.026,'Legno chiaro',n=4)
            if j < m:
                b.tube((*at(u,v),z0+alto+.07),(*at(u,v+l/m),z0+alto+.07),.022,'Legno chiaro',n=4)
    for i in range(int(w*l*fitto)):
        u, v = vento.uniform(-.54,.54)*w, vento.uniform(-.54,.54)*l
        if rumore(1.1*u+x0,1.1*v,41) > .24:
            continue
        pampino(xyz(*at(u,v),z0+alto+.1+vento.uniform(-.07,.16)),vento.uniform(.1,.18))
    for k in range(int(9*(w+l))):                             # shoots that hang over the edges
        t = vento.uniform(-.5,.5)
        u, v = ((t*w,-.52*l),(-.52*w,t*l),(.52*w,t*l),(t*w,-.52*l))[k%4]
        for j in range(vento.randint(1,4)):
            pampino(xyz(*at(u,v),z0+alto+.08-.12*j),vento.uniform(.08,.12),vento.choice((0,1,1,2)),.9)
    span.finish()
    for _ in range(int(3.*w*l)):
        x, d = at(vento.uniform(-.47,.47)*w,vento.uniform(-.5,.1)*l)
        z = z0+alto
        lathe(b,x,d,[(z-.19,.008),(z-.14,.034),(z-.07,.052),(z,.03)],'Uva' if vento.random() < .6 else 'Uva bianca',6)
    for i in range(7):
        x, d = at((i/6-.5)*w,-.5*l-.03)
        z = z0+alto-.1-.09*sin(pi*(i%3)/2)
        lathe(b,x,d,[(z-.04,.006),(z-.015,.028),(z+.02,.02)],'Lanterna',6)
    if tavola:
        q = Assi(b,x0,d0,z0,turn)
        q.block(0,0,.3,.56*w,.46,.035,'Tovaglia')
        q.block(0,-.235,.245,.56*w,.012,.1,'Tovaglia')
        q.block(0,0,.321,.56*w,.16,.008,'Tovaglia rossa')
        for t in (-1,1):
            q.block(t*.2*w,0,.14,.06,.3,.3,'Legno')
            q.block(0,t*.42,.17,.54*w,.13,.035,'Legno chiaro')
            for e in (-1,1):
                q.block(e*.22*w,t*.42,.075,.05,.11,.17,'Legno')
        for i in range(5):                                    # dishes, a jug and a melon
            lathe(q,(i-2)*.11*w,.05*(-1)**i,[(.325,.03),(.335,.05)] if i%2 else [(.325,.03),(.38,.038),(.43,.018),(.45,.024)],('Coccio','Infisso')[i%2],8)
    luci.append((x0,d0-.1*l,z0+alto-.2,7.))
    libero.reserve(x0,d0,w+.3,l+.3,turn,fixed=True)


def filari(x0, d0, w, l, turn, n):
    """Rows of vines on posts and wires."""
    c, s = cos(turn), sin(turn)
    def at(u, v):
        return x0+c*u-s*v, d0+s*u+c*v
    for j in range(n):
        v, m = ((j+.5)/n-.5)*l, round(w/.42)
        for i in range(m+1):
            u = (i/m-.5)*w
            x, d = at(u,v)
            z = suolo(x,d)
            if i%3 == 0:
                pali.tube((x,d,z-.1),(x,d,z+.62),.022,'Legno grigio',.018,n=5)
            if i == m:
                break
            span = TreeSpan(x,d,z,tralci)
            pali.tube((x+.1,d,z-.05),(x+.12,d,z+.3),.02,'Tronco',.013,n=4)
            for k in range(23):
                a, g = vento.uniform(-.24,.24), vento.gauss(0.,.06)
                pampino(xyz(*at(u+.2+a,v+g),z+vento.uniform(.2,.66)),vento.uniform(.07,.115))
            if i%2:
                for a in (.1,.3):
                    e = at(u+a,v-.09)
                    lathe(pali,*e,[(z+.18,.006),(z+.23,.03),(z+.3,.042),(z+.35,.02)],'Uva',5)
            span.finish()
    libero.reserve(x0,d0,w+.3,l+.3,turn,fixed=True)


def stendino(b, a, e, alto=.86, **su):
    """A clothes line between two posts."""
    p, q = ((*k,suolo(*k)+alto) for k in (a,e))
    for x,d,z in (p,q):
        b.tube((x,d,z-alto-.1),(x,d,z+.05),.024,'Legno grigio',.019,n=5)
        b.tube((x-.1,d,z-.05),(x+.1,d,z-.05),.014,'Legno grigio',n=4)
    bucato(b,p,q,alto=.42,**su)


def spaventapasseri(b, x, d):
    """A scarecrow in a straw hat."""
    z = suolo(x,d)
    b.tube((x,d,z-.05),(x,d,z+.86),.02,'Legno grigio',n=5)
    b.tube((x-.27,d,z+.6),(x+.27,d,z+.62),.016,'Legno grigio',n=4)
    b.vertical(x,d,z+.3,z+.64,.14,'5f7fa0',.1,n=7)
    for s in (-1,1):
        b.tube((x+s*.06,d,z+.6),(x+s*.25,d,z+.6),.045,'5f7fa0',.05,n=6)
    b.vertical(x,d,z+.66,z+.8,.06,'e3c88f',.07,n=8)
    b.vertical(x,d,z+.78,z+.8,.17,'d3a950',.16,n=10)
    b.vertical(x,d,z+.8,z+.91,.08,'d3a950',.055,n=8)


for o in ORTI:
    orto(*o)
x0, d0, w, l, t = GIRASOLI
for j in range(8):
    for i in range(12):
        u, v = ((i+.5+.3*(j%2))/12-.52)*(w-.3), ((j+.5)/8-.5)*(l-.3)
        girasole(x0+cos(t)*u-sin(t)*v+vento.uniform(-.05,.05),d0+sin(t)*u+cos(t)*v+vento.uniform(-.05,.05),i+j)
libero.reserve(x0,d0,w,l,t,fixed=True)
filari(*VIGNA,3)
for p in ((5.3,-4.1,2.5,1.5,.7), (-3.2,-27.5,2.4,1.9,.1), (11.35,-10.6,1.9,1.6,-.05), (4.35,-26.9,2.,1.7,.15), (-11.55,-26.2,1.3,1.8,.04), (18.6,-14.3,2.4,1.8,-.15), (3.9,-17.6,1.5,1.3,.3)):
    pergola(*p)
corte = city_parts()
for a,e in (((-5.3,-18.4),(-2.4,-17.7)), ((-5.2,-19.8),(-2.2,-19.2)), ((-12.9,-17.9),(-11.,-17.5)), ((-10.3,-36.5),(-8.2,-36.2)), ((2.,-34.2),(4.3,-33.6)), ((9.9,-31.4),(12.3,-31.)), ((-2.9,-31.6),(-.9,-31.2)), ((13.1,-9.6),(15.,-9.9)), ((8.9,-6.6),(10.6,-6.3))):
    stendino(corte,a,e)
for line in ([(-4.4,-9.9),(-.7,-7.9)], [(1.6,-9.6),(3.1,-12.1),(4.2,-14.6)], [(5.8,-26.),(9.9,-25.7)], [(10.3,-25.5),(15.4,-25.9)], [(2.1,-29.4),(2.3,-31.8),(3.,-33.4)], [(10.6,-14.9),(10.7,-11.6)], [(13.8,-14.7),(13.9,-11.3)], [(-8.9,-31.),(-8.2,-34.5)]):
    staccionata(corte,line)
spaventapasseri(corte,-2.3,-13.5)
spaventapasseri(corte,12.7,-13.7)
surface('Fieno','d9b765',.92,texture=('b08c45',(5.,5.,5.),.03))
surface('Fieno in ombra','a98648',.92,texture=('8a6b38',(6.,6.,6.),.03))


def pagliaio(b, x, d, h=1.5):
    """A haystack round a pole, as farmers in Umbria built them."""
    z = suolo(x,d)
    lathe(b,x,d,[(z-.05,.4*h),(z+.12*h,.43*h),(z+.45*h,.37*h),(z+.72*h,.22*h),(z+.93*h,.05*h)],'Fieno',14)
    b.tube((x,d,z+.8*h),(x,d,z+1.13*h),.018,'Legno',n=5)
    lathe(b,x,d,[(z+.93*h,.045),(z+.98*h,.05),(z+1.02*h,.015)],'Coccio',8)


def balla(b, x, d, turn, r=.36):
    """A round bale on its side."""
    q = Assi(b,x,d,suolo(x,d)+r-.03,turn)
    q.tube((0.,-.3,0.),(0.,.3,0.),r,'Fieno',n=14)
    for s in (-1,1):
        q.face([(.8*r*cos(tau*i/12),s*.304,.8*r*sin(tau*i/12)) for i in range(12)][::s],'Fieno in ombra')


def gallina(b, x, d, turn, m):
    q = Assi(b,x,d,suolo(x,d),turn,.95)
    q.tube((-.09,0,.13),(.07,0,.12),.05,m,.06,n=7)
    q.tube((-.08,0,.14),(-.16,0,.23),.035,m,.015,n=5)
    q.tube((.07,0,.14),(.11,0,.24),.035,m,.026,n=6)
    q.block(.115,0,.265,.045,.012,.035,'c9302c')
    q.block(.145,0,.225,.03,.014,.014,'e0a030')
    for v in (-.025,.025):
        q.tube((0.,v,.08),(0.,v,.0),.007,'e0a030',n=3)


def edicola(b, x, d, turn):
    """A wayside shrine: a niche in a small plastered pillar below a tiled roof."""
    q = Assi(b,x,d,suolo(x,d),turn)
    q.block(0,0,.12,.72,.58,.36,'Pietra di casa')
    q.block(0,0,.74,.6,.46,.96,'Intonaco crema')
    due_falde(Assi(q,0,0,0,pi/2),.46,.6,1.23,.18,'Coppi',.08,'Intonaco crema','Colmo',.09)
    arco_cieco(q,0,-.23,.52,.34,.58,'3f6fa0',.05,'Cantaria',10)
    q.vertical(0,-.25,.56,.8,.07,'f0e4d2',.04,n=8)
    q.vertical(0,-.25,.8,.9,.04,'d9a27c',.035,n=8)
    for u in (-.12,.12):
        q.vertical(u,-.27,.54,.62,.03,('d8402f','f2b429')[u > 0],.045,n=6)


for x,d,h in ((9.6,-30.6,1.5), (12.1,-37.4,1.6), (16.9,-13.6,1.4), (-15.2,-21.2,1.4)):
    pagliaio(corte,x,d,h)
for x,d,t in ((9.9,-41.1,.3), (12.1,-40.6,1.2), (10.9,-43.2,-.4), (13.9,-41.6,.6), (12.6,-43.9,.9), (14.6,-43.7,-.2), (9.6,-44.2,.1)):
    balla(corte,x,d,t)
for i in range(13):
    gallina(corte,3.1+vento.uniform(-1.3,1.3),-32.3+vento.uniform(-.6,.6),vento.uniform(0,tau),('f3ede0','9a4f2c','f3ede0','3f332d')[i%4])
for i in range(7):
    gallina(corte,-.9+vento.uniform(-1.,1.),-35.4+vento.uniform(-.5,.5),vento.uniform(0,tau),('9a4f2c','f3ede0')[i%2])
for i in range(4):                                            # beehives
    q = Assi(corte,-3.9+.52*i,-40.9+.1*i,suolo(-3.9+.52*i,-40.9),.1)
    q.block(0,0,.2,.34,.3,.3,('f1c24b','a9c7d6','f3ebdc','8fb07a')[i])
    q.block(0,0,.37,.39,.35,.04,'Legno grigio')
    lastra(q,0,-.152,.08,.2,.03,'Ombra')
edicola(corte,5.95,-18.45,-.25)
edicola(corte,-15.4,-3.3,.1)
corte.draw('Orti • stendini e steccati',0,0,0)
canne.draw('Orti • canne',0,0,0)
pali.draw('Pergole',0,0,0)
for lotto,name in ((verdura,'Crown clusters • orto'),(tralci,'Crown clusters • vite')):
    ob = lotto.flush(name)
    ob['breeze'] = .16

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Olivi e cipressi')
TONI = ('3f5f2c','5a7d37','7b9c48','9db95a','bccd74',         # 0-4 oaks, limes and figs
        '687a52','87996c','a6b587','c9d1ad',                  # 5-8 olives
        '1f3a2a','2c5035','3f6840','5d824a',                  # 9-12 cypresses
        '8d9a3e','b3ab4c',                                    # 13-14 oaks in the dry season
        'e8762c','f2b23c','c9453a')                           # 15-17 fruit
foglia = Batch([foliage('Foglia '+h,h) for h in TONI]+[foliage('Chioma '+h,h,(k,(8.,8.,8.),.05)) for h,k in (('43602f','2b4422'),('73846a','55644a'),('1f3828','122318'),('64703a','46502a'))])
SPECIE = dict(leccio=((0,1,2,2,3),18), tiglio=((1,2,3,3,4),18), roverella=((1,13,2,14,3),21), olivo=((5,6,7,6,8),19), albicocco=((1,2,3,3,4),18))
rami, alberi = city_parts(), []


def ciuffo(p, w, h, toni, n, k=1.):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vento.uniform(-.4,.4), vento.uniform(-.8,1.)
        out, lato = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-k)
        mid, t = base.lerp(tip,.52)+up*.1*h*k, lato*w*k*vento.uniform(.2,.32)
        foglia.face([base,mid-t,tip,mid+t],vento.choice(toni[1:] if u > .1 else toni[:2]))
        for _ in range(2):
            q = p.lerp(tip,vento.uniform(.35,1.05))
            e = q+(out*.3+lato*vento.choice((-.42,.42))+up*vento.uniform(-.3,.24))*w*k
            s = (e-q).cross(up).normalized()*w*k*vento.uniform(.14,.21)
            m = q.lerp(e,.3)
            foglia.face([m-s,e,m+s],vento.choice(toni[1:] if u > -.1 else toni[:2]))


def nucleo(x, d, z, righe, tono, n=7):
    """The dark inside of a crown: rings of (height, radius)."""
    rows, giro = [], vento.uniform(0.,1.)
    for h,r in righe:
        rows.append([xyz(x+r*vento.uniform(.82,1.16)*cos(tau*(j+giro)/n),d+r*vento.uniform(.82,1.16)*sin(tau*(j+giro)/n),z+h) for j in range(n)])
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            foglia.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tono)
    foglia.face(rows[-1],tono)


def palla(w, h):
    return [(h*t,w*sqrt(1-t*t)) for t in (-.95,-.4,.3,.93)]


def cipresso(x, d, h, n):
    """A slender cypress. Its leaves lie close and point up."""
    z, r, giro, b = suolo(x,d), h*vento.uniform(.082,.102), vento.uniform(0,tau), vento.uniform(-.02,.02)*h
    span = TreeSpan(x,d,z,foglia,rami)
    rami.tube((x,d,z-.15),(x,d,z+.14*h),.02*h,'Tronco scuro',.016*h,5)
    profilo = lambda t: r*min(1.,(t+.05)/.2)**.6*(1.-max(0.,(t-.28)/.74)**1.7)+.006*h
    nucleo(x,d,z,[(h*(.07+.9*t),.84*profilo(t)) for t in (0.,.1,.3,.55,.78,.95)],20,7)
    N = (80,150,260,340)[n]
    for j in range(N):
        t = ((j+.5)/N)**.86
        a, q = 2.39996*j+giro, profilo(t)*vento.uniform(.9,1.08)
        p = xyz(x+q*cos(a)+b*t*t,d+q*sin(a),z+h*(.05+.88*t))
        l, s = h*(.15,.12,.1,.09)[n]*vento.uniform(.75,1.2)*(1.-.35*t), xyz(-sin(a),cos(a),0)*h*(.032,.025,.02,.017)[n]
        e = p+up*l+xyz(cos(a),sin(a),0)*l*vento.uniform(.02,.2)
        m = p.lerp(e,.4)
        foglia.face([p,m-s,e,m+s],vento.choice((9,10,10,11) if cos(a-.4) < .2 else (10,11,11,12)))
    span.finish()


def albero(x, d, h, kind, n):
    """One tree. Its kind decides about trunk, outline and colour, n about its detail."""
    if kind == 'cipresso':
        return cipresso(x,d,h,n)
    z = suolo(x,d)
    toni, dentro = SPECIE[kind]
    span = TreeSpan(x,d,z,foglia,rami)
    if kind == 'olivo':                                       # a short, thick, divided trunk and separate silvery tufts
        g = vento.uniform(0.,2.)
        rami.tube((x,d,z-.15),(x+.03*h,d,z+.22*h),.078*h,'Tronco',.055*h,7)
        for i in range(3):
            a = tau*i/3+g+vento.uniform(-.3,.3)
            e = x+.27*h*cos(a), d+.21*h*sin(a), z+h*vento.uniform(.5,.6)
            rami.tube((x+.03*h,d,z+.17*h),e,.044*h,'Tronco',.018*h,5)
            nucleo(e[0],e[1],e[2]+.13*h,palla(.125*h,.12*h),dentro,5)
            for j in range((6,9,13,17)[n]):
                t = (j+.5)/(6,9,13,17)[n]
                w = .235*h*sin(pi*(.22+.7*t))
                p = xyz(e[0]+w*cos(2.4*j),e[1]+w*sin(2.4*j),e[2]-.08*h+.42*h*t)
                ciuffo(p,(.16,.16,.15,.135)[n]*h,(.14,.14,.13,.12)[n]*h,toni,(5,7,9,11)[n],.8)
    else:
        basso = .24 if kind == 'albicocco' else .3
        m, folte = ((12,7),(24,9),(32,11),(44,12))[n]
        rami.tube((x,d,z-.2),(x,d,z+(basso+.2)*h),.034*h,'Tronco scuro',.016*h,6)
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+vento.uniform(-.2,.2)
            w = h*.35*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
            c = xyz(x+w*cos(a),d+w*sin(a),z+h*(basso+.04+(.86-basso)*t))
            k = h*vento.uniform(.16,.21)*(15/m)**(.34 if m > 15 else .42)
            if n > 1 and j%6 == 0:
                rami.tube((x,d,z+(basso+.02+.1*t)*h),(x+.8*w*cos(a),d+.8*w*sin(a),z+h*(basso+.02+(.84-basso)*t)),.014*h,'Tronco scuro',.005*h,4)
            ciuffo(c,k,k,toni,folte,(.8,.74,.74,.72)[n])
            if kind == 'albicocco' and j%2:
                e = c+xyz(cos(a),sin(a),.2)*k*.85
                foglia.face([e-up*.042,e+xyz(.042,-.02,0),e+up*.042,e-xyz(.042,-.02,0)],15+(j%4 == 3))
        nucleo(x,d,z+h*(.5*basso+.46),palla(.2*h,(.4-.5*basso)*h),dentro)
    span.finish()


def pianta(x, d, h, kind='leccio', folga=None, n=None, via=.12):
    """Note a tree. It is dropped where something stands already."""
    r = (.075 if kind == 'cipresso' else .19)*h if folga is None else folga
    if d < muro(x) and dalla_via(x,d) < via or r and not libero.fits(x,d,2*r,2*r):
        return False
    alberi.append((d,x,h,kind,n if n is not None else 2 if abs(x) < 13. and d < 3. else 1))
    libero.reserve(x,d,1.4*r,1.4*r,fixed=True)
    return True


for x,d,h,kind in (
        (6.75,-1.9,2.5,'cipresso'), (5.75,-1.35,3.,'cipresso'), (9.75,.9,3.2,'cipresso'), (10.7,1.5,2.7,'cipresso'), (11.5,.7,3.5,'cipresso'), (13.2,.5,2.9,'cipresso'), (-4.15,1.5,2.4,'cipresso'), (-3.45,2.1,2.9,'cipresso'), (-9.7,1.9,3.1,'cipresso'),
        (-15.4,1.6,2.9,'cipresso'), (-16.1,1.,2.5,'cipresso'), (4.55,-20.9,2.9,'cipresso'), (5.1,-24.9,3.2,'cipresso'), (10.5,-26.4,3.5,'cipresso'), (10.4,-30.1,3.,'cipresso'), (6.35,-14.3,3.3,'cipresso'), (6.05,-13.3,2.7,'cipresso'),
        (.3,1.8,2.5,'leccio'), (-1.7,1.1,2.2,'tiglio'), (-9.9,-3.9,2.6,'leccio'), (-12.5,-4.6,2.7,'tiglio'), (1.5,-3.9,1.9,'albicocco'), (-5.7,-12.3,1.9,'albicocco'), (-5.6,-15.6,2.1,'albicocco'), (-3.6,-16.6,1.8,'albicocco'),
        (-.2,-17.2,2.,'olivo'), (-.7,-21.2,2.2,'olivo'), (-3.3,-22.2,2.3,'olivo'), (-1.4,-24.2,2.1,'olivo'), (-3.,-24.9,2.2,'olivo'), (-4.1,-30.4,2.3,'albicocco'), (.3,-14.9,1.8,'olivo'), (4.95,-10.9,1.7,'olivo'),
        (9.3,-7.9,2.1,'olivo'), (10.9,-7.4,2.2,'olivo'), (8.8,-6.,1.6,'albicocco'), (6.6,-17.3,2.1,'olivo'), (8.7,-17.4,2.2,'olivo'), (10.9,-16.9,2.1,'olivo'), (12.4,-17.4,2.2,'olivo'), (7.,-10.9,1.7,'albicocco'),
        (5.2,-34.1,2.2,'albicocco'), (6.9,-32.8,2.1,'olivo'), (8.9,-33.3,2.2,'olivo'), (2.6,-26.2,1.8,'olivo'), (12.6,-32.6,2.3,'olivo'), (13.4,1.7,2.4,'leccio'), (15.3,1.1,2.6,'roverella'), (17.6,.4,2.9,'roverella'), (20.1,.6,2.7,'leccio'), (22.6,.9,2.9,'roverella'),
        (-9.9,-9.2,2.,'albicocco'), (-11.2,-8.6,2.3,'leccio'), (-12.3,-11.,2.,'albicocco'), (-12.4,-19.6,2.1,'albicocco'), (-10.6,-17.1,1.9,'olivo'), (-11.3,-28.6,2.2,'tiglio'), (-10.,-34.4,2.2,'olivo'), (-9.6,-38.2,2.3,'leccio'), (-8.4,-43.4,2.4,'tiglio')):
    if not pianta(x,d,h,kind,None if kind == 'cipresso' else .13*h):
        print('SENZA POSTO',x,d,kind,flush=True)
for j in range(3):                                            # an orchard beside the walkway
    for i in range(3):
        pianta(-2.75+1.75*i+.35*j,-37.+(-2.15)*j,vento.uniform(1.6,1.95),'albicocco',.35)
for i,(x,d,a) in enumerate(passi(MEZZACOSTA,1.7,3.4)):           # an avenue of cypresses along the lane to the farms
    pianta(*accanto(x,d,a,.72),vento.uniform(2.3,3.1),'cipresso',.12,via=.05)
for k,(linea,*_) in enumerate(BALZE):                            # olives in rows on the terraces
    for x in np.arange(10.4,26.5,2.35).tolist():
        for s in (1.7,3.8):
            e = x+vento.uniform(-.3,.3)+1.1*(s > 2.)
            d = float(linea(e))+s+vento.uniform(-.25,.25)
            if abs(e) < lente.reach(d)+.6 and d < float(muro(e))-1.4 and (k == 6 or d < float(BALZE[k-1][0](e))-.9 or k == 0):
                pianta(e,d,vento.uniform(1.8,2.25),'olivo',.45,2 if e < 17. and d > -34. else 1)
for j in range(4):                                            # a grove below them
    for i in range(6):
        pianta(13.6+2.2*i+.5*j,-37.6-2.5*j,vento.uniform(1.9,2.3),'olivo',.4,1)
for _ in range(260):                                          # trees between the houses on the left and along the right edge
    d = vento.uniform(-47.,1.2)
    x = vento.choice((-1.,-1.,-1.,1.))*vento.uniform(14.4,lente.reach(d)+1.)
    if d < muro(x)-.7 and (x < 0. or x > 21.):
        kind = vento.choice(('leccio','tiglio','roverella','olivo','olivo','cipresso','albicocco'))
        pianta(x,d,vento.uniform(1.7,2.4) if kind != 'cipresso' else vento.uniform(2.2,3.),kind,None if kind == 'cipresso' else .36,1)
for i in range(13):                                           # olives on the slope behind the houses on the left
    x = -11.2-1.9*(i//2)-.9*(i%2)
    pianta(x,float(muro(x))+(5.2 if i%2 else 7.8)+vento.uniform(-.3,.3),vento.uniform(1.4,1.8),'olivo',.35,1)
for x,d,h,kind in ((-3.9,8.,1.9,'cipresso'), (-3.35,8.4,1.6,'cipresso'), (-.95,8.2,1.7,'cipresso'), (6.1,8.6,1.8,'cipresso'), (9.9,10.4,2.1,'cipresso'), (10.6,10.,1.8,'cipresso'), (12.9,8.2,1.9,'cipresso'), (13.4,8.7,1.6,'cipresso'), (17.,8.,2.,'cipresso'), (21.4,7.,1.9,'cipresso'), (-10.8,8.2,1.7,'cipresso'), (-16.2,7.6,1.7,'cipresso')):
    pianta(x,d,h,kind,.1,1)
for _ in range(170):                                          # and in the courtyards of the old town
    x = vento.uniform(-22.,24.)
    d = float(muro(x))+vento.uniform(1.2,8.)
    if vento.random() < .5:
        pianta(x,d,vento.uniform(1.2,1.8),'cipresso',.12,1)
    else:
        pianta(x,d,vento.uniform(1.,1.35),vento.choice(('leccio','tiglio')),.24,1)
for d,x,h,kind,n in sorted(alberi,reverse=True):
    albero(x,d,h,kind,n)
rami.draw('Crown clusters • rami',0,0,0)
ob = foglia.flush('Crown clusters')
ob['breeze'] = .3
print('ALBERI',len(alberi),{k:sum(a[3] == k for a in alberi) for k in ('cipresso','olivo','leccio','tiglio','roverella','albicocco')},[sum(a[4] == n for a in alberi) for n in range(4)],flush=True)

# Ivy and capers on the old masonry, tufts of grass, poppies and broom on the turf.
edera = Batch([foliage('Edera '+h,h) for h in ('2f4f2c','44693a','5d8547','7d9c55','d986a0')])


def rampica(punto, u0, u1, alto, n, seed, base=0., giù=False):
    """Leaves close to a wall. punto(u, out, z) gives their place, alto(u) the height they reach from base (downwards with giù)."""
    span = TreeSpan(*punto((u0+u1)/2,0.,base),edera)
    for _ in range(n):
        u, t = vento.uniform(u0,u1), vento.random()**.8
        z = base+(-1 if giù else 1)*alto(u)*t
        if rumore(1.7*u+seed,1.7*z,seed) < -.05 and t > .2:
            continue
        r, a = vento.uniform(.055,.105), vento.uniform(-.9,.9)-pi/2
        o, s = (cos(a)*r,vento.uniform(.1,.6)*r,sin(a)*r), (-.66*sin(a)*r,vento.uniform(-.2,.2)*r,.66*cos(a)*r)
        f = vento.uniform(.02,.09)
        edera.face([xyz(*punto(u+p,f+q,z+w)) for p,q,w in ((-o[0],-o[1],-o[2]),(-s[0],-s[1],-s[2]),o,s)],4 if giù and vento.random() < .1 else vento.choice((0,0,1,1,1,2,2,3)))
    span.finish()


def sul_ponte(u, fuori, z):
    return PONTE.punto(u,-LARGO-fuori,z)


for u0,u1,alto,n in ((FINE-3.9,FINE-1.5,1.9,420), (FINE-1.7,FINE-.3,1.1,200), (ARCHI[1][0]-1.35,ARCHI[1][0]-1.,1.6,70), (ARCHI[4][0]+1.,ARCHI[4][0]+1.36,2.1,90), (ARCHI[7][0]+1.,ARCHI[7][0]+1.36,1.5,70), (38.4,41.6,1.5,320), (28.6,31.,1.7,260)):
    rampica(sul_ponte,u0,u1,lambda u: alto*(.55+.45*sin(pi*(u-u0)/(u1-u0)))*(1.+.2*sin(9.*u)),n,int(7*u0)%31,min(a_terra(u0),a_terra(u1)))
for u,n in ((ARCHI[2][0]+1.2,60), (ARCHI[5][0]+1.15,70), (ARCHI[8][0]+1.2,60), (FINE-3.2,80), (40.2,80), (25.,70)):
    rampica(sul_ponte,u-.4,u+.4,lambda a: .9*(1.-abs(a-u)/.45)+.15,n,int(5*u)%29,quota(u)-.08,True)
for x,alto,n in ((12.2,1.7,200), (16.3,1.3,180), (20.6,1.9,220), (-12.6,1.2,160), (-16.4,1.5,160)):
    rampica(lambda u,f,z: (u,float(muro(u))-.34-f,z),x-.8,x+.8,lambda u: alto*(.5+.5*cos(pi*(u-x)/1.7)),n,int(3*x)%23,_davanti(x,float(muro(x))-.4)-.05)
for x in (-3.9,9.9,14.6,18.4,24.):
    rampica(lambda u,f,z: (u,float(muro(u))-(.13 if -5. < u < 5.6 else .16)-f,z),x-.5,x+.5,lambda u: .8*(1.-abs(u-x)/.55)+.1,80,int(3*x)%19,float(cima(x))-.05,True)
ob = edera.flush('Crown clusters • edera')
ob['breeze'] = .08

erbe = Batch([foliage('Filo '+h,h) for h in ('64853a','86a548','a9b85c','c9bd6e','d9402f','f0c53c','f6f2e4','9a78bd')])


def cespo(x, d, r, fiore=None):
    z = suolo(x,d)
    for j in range(5):
        a = vento.uniform(0,tau)
        o = xyz(cos(a),sin(a),0)
        p, e = xyz(x+.3*r*cos(a),d+.3*r*sin(a),z-.02), xyz(x,d,z)+o*r*vento.uniform(.5,1.)+up*r*vento.uniform(.8,1.6)
        s = xyz(-sin(a),cos(a),0)*.14*r
        erbe.face([p-s,p+s,e],vento.choice((0,1,1,2,3)))
        if fiore is not None and j < 3:
            s = r*.26
            erbe.face([e-up*s,e+xyz(s,-s*.4,0),e+up*s,e-xyz(s,-s*.4,0)],fiore)


for _ in range(12500):
    d = vento.uniform(-44.,3.)
    x = vento.uniform(-1.,1.)*(lente.reach(d)+1.)
    if d > muro(x)-.5 or dalla_via(x,d) < .1 or not libero.fits(x,d,.1,.1) or float(zolle(x,d)) > .1:
        continue
    if rumore(.5*x,.5*d,51) > -.12:
        q = float(rumore(.21*x,.21*d,52))
        cespo(x,d,vento.uniform(.09,.17),(4 if q > .05 else 5 if q > -.12 else 6 if q > -.25 else 7) if vento.random() < .42 else None)
ob = erbe.flush('Crown clusters • erba')
ob['breeze'] = .3

# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Gente')
STOFFE = ('d1493c','f1c24b','3f72a8','f3ebdc','5d8f66','e48b4e','2f4157','a9c7d6','c98aa0','f6f3ec','8f5a3c','e8d8b8')
gente = city_parts()


def persona(f, h=.54, cor=None, cappello=None, gonna=None, passo=None, borsa=False, seduta=False):
    """A person who walks along +u, stands, or sits on a bench."""
    cor, gamba, pelle = cor or sorte.choice(STOFFE), sorte.choice(('2d3a4e','4a4038','6b6a5c','b9a98a','39465a')), sorte.choice(('d9a27c','c98f68','e6b794','a9714f'))
    p = 0. if seduta else (sorte.uniform(.07,.17) if passo is None else passo)*h
    z = -.2*h if seduta else 0.
    for s in (-1,1):
        if seduta:
            f.tube((0.,s*.06*h,.27*h),(.24*h,s*.06*h,.27*h),.055*h,gonna or gamba,.05*h,n=5)
            f.tube((.24*h,s*.06*h,.29*h),(.26*h,s*.06*h,.0),.045*h,gamba,.035*h,n=5)
        else:
            f.tube((s*p,s*.055*h,0.),(0.,s*.045*h,.47*h),.042*h,pelle if gonna else gamba,.056*h,n=5)
        f.tube((0.,s*.125*h,z+.79*h),(-s*p*.9+(.12*h if seduta else 0.),s*.16*h,z+.48*h),.036*h,cor,.03*h,n=4)
    if gonna:
        lathe(f,0.,0.,[(z+(.3 if seduta else .16)*h,.17*h),(z+.5*h,.095*h)],gonna,8)
    f.vertical(0.,0.,z+.42*h,z+.81*h,.1*h,cor,.13*h,n=7)
    f.vertical(0.,0.,z+.8*h,z+.965*h,.055*h,pelle,.08*h,n=7)
    if cappello:
        f.vertical(0.,0.,z+.92*h,z+.945*h,.19*h,cappello,.18*h,n=9)
        f.vertical(0.,0.,z+.94*h,z+1.04*h,.1*h,cappello,.075*h,n=7)
    else:
        f.vertical(-.012*h,0.,z+.91*h,z+1.01*h,.092*h,sorte.choice(('3f2d22','2c2420','6b4a31','b08d5a','a09a92')),.058*h,n=7)
    if borsa:
        f.block(-.02*h,.2*h,.42*h,.17*h,.07*h,.17*h,sorte.choice(('8a4b2f','c9a262','43566b')))


def cane(f, m='7a5233', k=1.):
    f = Assi(f,0,0,0,0,k)
    f.tube((-.1,0,.13),(.09,0,.14),.043,m,.048,n=6)
    f.tube((.1,0,.17),(.18,0,.2),.036,m,.018,n=5)
    f.tube((-.1,0,.15),(-.17,0,.23),.012,m,n=3)
    for u in (-.08,.07):
        for v in (-.025,.025):
            f.tube((u,v,.12),(u+.01,v,0.),.014,m,n=3)


# Strollers on the walkway: metre, distance from its middle, and which way they go.
for u,v,verso,mais in (
        (FINE-1.,.18,1,{}), (FINE-1.7,-.2,-1,dict(gonna='c9493c')), (FINE-2.9,-.12,1,dict(cor='f3ebdc')), (FINE-3.1,.16,1,dict(cor='3f72a8')), (FINE-4.6,-.25,-1,dict(cor='f1c24b',cappello='e8d9b4')), (FINE-5.4,.2,-1,dict(gonna='2f4157',borsa=True)),
        (FINE-5.7,-.05,-1,dict(cor='d1493c')), (FINE-7.2,-.24,1,dict(cor='f6f3ec')), (FINE-8.5,.12,1,dict(cor='5d8f66')), (FINE-8.8,-.16,1,dict(gonna='e48b4e',cor='f3ebdc')), (FINE-10.3,-.26,-1,dict(cor='d1493c')), (FINE-11.6,.1,-1,dict(cor='2f4157',borsa=True)),
        (FINE-11.9,-.18,-1,dict(cor='f1c24b')), (FINE-13.6,-.22,1,dict(cor='a9c7d6',gonna='c98aa0')), (FINE-14.9,.2,1,{}), (FINE-15.3,-.1,1,dict(cor='f6f3ec',cappello='d3a950')), (FINE-17.4,-.2,-1,dict(cor='c98aa0')), (FINE-18.9,.05,1,dict(cor='d1493c',borsa=True)),
        (FINE-19.2,-.24,1,dict(cor='f3ebdc')), (FINE-21.6,.18,-1,dict(cor='3f72a8')), (FINE-21.9,-.14,-1,dict(cor='f1c24b')), (FINE-24.4,-.2,1,{}), (FINE-26.1,.1,-1,dict(gonna='8f5a3c')), (FINE-28.,.15,1,dict(cor='d1493c')),
        (FINE-28.3,-.2,1,dict(cor='f6f3ec')), (40.3,-.15,-1,dict(cor='5d8f66')), (38.6,.15,1,dict(gonna='c9493c')), (36.2,.1,-1,dict(cor='f1c24b')), (35.9,-.22,-1,dict(cor='3f72a8',cappello='e8d9b4')), (32.8,-.1,1,dict(cor='f3ebdc')), (30.2,.2,1,{}), (29.9,-.15,1,dict(cor='e48b4e')), (26.4,0.,-1,dict(cor='c98aa0'))):
    x, d, a = PONTE.su(u)
    x, d = accanto(x,d,a,v)
    persona(Assi(gente,x,d,quota(u)+.012,a+(0. if verso > 0 else pi)+sorte.uniform(-.25,.25)),sorte.uniform(.52,.6),**mais)
for u,v,h,mais in ((FINE-2.5,.05,.36,dict(cor='f1c24b')), (FINE-13.2,.12,.35,dict(cor='d1493c')), (FINE-24.,.05,.36,dict(cor='a9c7d6'))):          # children
    x, d, a = PONTE.su(u)
    persona(Assi(gente,*accanto(x,d,a,v),quota(u)+.012,a),h,**mais)
for u,v,m in ((FINE-6.2,-.2,'e9dcc2'), (FINE-18.2,-.22,'7a5233')):
    x, d, a = PONTE.su(u)
    cane(Assi(gente,*accanto(x,d,a,v),quota(u)+.012,a+pi),m,1.1)


def alguno(x, d, turn=None, h=.54, su=None, **mais):
    r = dalla_via(x,d) if d < muro(x) else 0.
    persona(Assi(gente,x,d,(suolo(x,d)+(.036 if r < 0. else 0.)) if su is None else su,sorte.uniform(0,tau) if turn is None else turn),h*sorte.uniform(.94,1.06),**mais)


for line,o,s,verso in ((STRADA,.2,26.6,1),(STRADA,-.15,27.,1),(STRADA,.25,33.4,-1),(STRADA,-.2,40.1,1),(STRADA,.05,40.5,1),(STRADA,.2,45.8,-1),(STRADA,-.25,50.6,1),(STRADA,.15,54.4,1),(STRADA,-.1,54.8,1),(STRADA,.25,59.6,-1),(STRADA,-.2,63.2,1),(STRADA,.2,66.9,1),
                       (STRADA,-.2,69.8,1),(STRADA,.15,72.4,-1),(STRADA,-.25,74.6,1),(STRADA,.25,75.3,1),(SENTIERO,.1,3.2,1),(SENTIERO,-.1,6.4,-1),(SENTIERO,.12,6.8,-1),(MEZZACOSTA,.1,5.4,1),(MEZZACOSTA,-.1,10.8,-1),
                       (VICOLO,.15,10.,1),(VICOLO,-.2,10.5,1),(VICOLO,.2,16.8,-1),(VICOLO,0.,23.6,1),(VICOLO,-.2,24.,1),(VICOLO,.1,30.4,-1),(VICOLO,.2,37.,1),(BORGO,.2,2.8,1),(BORGO,-.2,3.3,1),(BORGO,.1,7.6,-1),(BORGO,-.1,12.4,1),(BORGO,.2,12.9,1)):
    p = passi(line,1e3,s)
    if p:
        alguno(*accanto(*p[0],o),p[0][2]+(0. if verso > 0 else pi),borsa=sorte.random() < .3,gonna=sorte.choice((None,None,None,'c9493c','3b5673','e2b04f')))
for x,d,mais in ((-5.8,2.,{}), (-5.45,1.6,dict(gonna='3b5673')), (-8.4,1.4,{}), (-8.7,1.75,dict(cor='f1c24b')), (-7.8,2.6,dict(cor='d1493c')), (-6.5,.6,dict(borsa=True)), (-9.4,.2,{}),
                 (-1.1,-13.9,dict(cappello='d3a950',cor='6b7f94')), (-3.6,-11.7,dict(cappello='e3c88f',gonna='3b3f55')), (3.1,-7.6,dict(cappello='d3a950')), (2.9,-29.9,dict(cappello='e3c88f',cor='c9493c')), (13.9,-12.4,dict(cappello='d3a950')), (-3.7,-18.9,dict(gonna='e2b04f')),
                 (-3.1,-20.1,dict(cor='f3ebdc')), (9.1,-15.3,{}), (8.7,-15.6,dict(gonna='c9493c')), (6.2,-29.6,dict(cor='f1c24b')), (5.7,-30.,dict(cor='3f72a8')), (10.2,-23.9,dict(cappello='d3a950',cor='5d8f66')), (3.4,-34.8,dict(gonna='3b5673')), (-1.7,-32.2,{})):
    alguno(x,d,**mais)
for x,d,z,a,t in ((5.3,-4.1,.7,-1,0.), (5.3,-4.1,.7,1,.2), (5.3,-4.1,.7,1,-.35), (-3.2,-27.5,.1,1,.1), (-3.2,-27.5,.1,-1,-.3), (-3.2,-27.5,.1,1,-.4), (11.35,-10.6,-.05,1,.0), (4.35,-26.9,.15,1,.2), (4.35,-26.9,.15,-1,-.2)):       # at the tables below the vines
    u, v = t, a*.42
    e, f = x+cos(z)*u-sin(z)*v, d+sin(z)*u+cos(z)*v
    persona(Assi(gente,e,f,suolo(x,d)+.04,z-a*pi/2),.52,seduta=True,gonna=sorte.choice((None,'c9493c')))
for v,o,verso in ((.7,-.2,1), (1.1,.15,1), (2.7,-.1,-1), (4.3,.2,1), (4.9,-.2,-1)):                                           # on the stairs of Via Appia
    a = next(((h0+(h1-h0)*(v-p)/(q-p)) for (p,h0),(q,h1) in zip(GRADONI,GRADONI[1:]) if p <= v <= q),5.)
    alguno(SCALE+o,-2.7+v,pi/2 if verso > 0 else -pi/2,su=a+.03)
for i,k in ((5,-1),(6,-1),(15,1)):                            # and on the steps to the gardens
    u = SCALETTA[0]+(SCALETTA[1]-SCALETTA[0])*(i+.5)/24
    x, d, a = PONTE.punto(u,-LARGO-.38)[0], PONTE.punto(u,-LARGO-.38)[1], PONTE.su(u)[2]
    z0 = _davanti(*PONTE.punto(SCALETTA[0],-LARGO-.72)[:2])+.02
    alguno(x,d,a if k > 0 else a+pi,su=z0+(quota(SCALETTA[1]+.3)-z0)*(i+1)/24)
for x,o,h in ((-14.6,.7,.46),(-14.3,.9,.46),(-10.9,.8,.46),(-4.1,.8,.48),(-3.8,1.1,.48),(-1.6,1.1,.48),(-1.3,.7,.47),(-.4,.8,.47),(-.1,.6,.47),(1.9,.75,.47),(3.6,.9,.47),(3.9,.7,.47),(5.6,.8,.47),(7.4,1.,.48),(8.1,.9,.48),(9.4,.7,.47),(10.9,.8,.47),(11.2,1.,.47),(13.4,.8,.46),(16.1,.7,.46),(16.4,.9,.46),(19.8,.8,.46)):
    d = float(muro(x))+o                                      # along the street above the walls
    alguno(x,d,sorte.choice((0.,pi))+sorte.uniform(-.4,.4),h,su=float(colle(x,d))+.01,gonna=sorte.choice((None,None,'c9493c','e2b04f')))
gente.draw('Gente',0,0,0)


def apetta(x, d, turn, tone='7f9f92'):
    """A small three-wheeled van with crates of vegetables."""
    b = city_parts()
    q = Assi(b,x,d,suolo(x,d)+.04,turn)
    rings(q,[[(u+a*r,v*r,z) for a,v in ((0.,-.2),(.26,-.2),(.36,-.12),(.36,.12),(.26,.2),(0.,.2))] for u,z,r in ((.12,.1,1.),(.12,.3,1.),(.13,.46,.93),(.14,.5,.86))],tone)
    q.add([(.12+.366,-.115,.3),(.12+.366,.115,.3),(.12+.34,.105,.45),(.12+.34,-.105,.45)],[(0,1,2,3)],'cool')
    for s in (-1,1):
        q.face([(.16,s*.203,.3),(.34,s*.203,.3),(.33,s*.19,.44),(.17,s*.19,.44)][::1 if s < 0 else -1],'cool')
        q.block(-.2,s*.2,.24,.56,.025,.13,tone)
        q.tube((-.26,s*.13,.08),(-.26,s*.2,.08),.08,'Ferro',n=10)
    q.tube((.33,-.03,.07),(.33,.03,.07),.07,'Ferro',n=10)
    q.block(-.2,0,.17,.56,.4,.03,tone)
    q.block(-.47,0,.24,.025,.4,.13,tone)
    for i in range(3):
        for j in (-1,1):
            q.block(-.36+.16*i,j*.09,.25,.14,.15,.11,'Legno chiaro')
            for k in range(4):
                lathe(q,-.4+.16*i+.05*(k%2)+.015,j*.09-.03+.06*(k//2),[(.3,.02),(.33,.034),(.355,.01)],('d8402f','84b04a','f2b429','e9792e')[(i+j+k)%4],6)
    b.draw('Apetta',0,0,0)


apetta(*accanto(*passi(STRADA,1e3,47.6)[0],-.28),passi(STRADA,1e3,47.6)[0][2])
for line,s,o,verso,tone,l in ((STRADA,30.2,.28,0,'b8443a',.98), (STRADA,72.,-.26,0,'e6dcc6',.95), (BORGO,9.6,-.26,0,'6f93a8',.95), (MEZZACOSTA,8.4,.0,1,'e6dcc6',.95), (VICOLO,20.4,.22,0,'c9a34e',.95)):
    x, d, a = passi(line,1e3,s)[0]
    x, d = accanto(x,d,a,o)
    saloon('Automobili',x,d,suolo(x,d)+.045,l,a+pi*verso,tone)
for x,o,tone in ((-12.6,.62,'b8443a'), (.9,.6,'e6dcc6'), (12.2,.62,'6f93a8'), (14.9,.62,'d9d2c0'), (18.,.6,'8f9f7c')):                 # parked above the walls
    d = float(muro(x))+o
    saloon('Automobili',x,d,float(colle(x,d))+.012,.86,atan2(float(muro(x+.3))-float(muro(x-.3)),.6),tone)

b = city_parts()
for x,d in ((-3.4,6.5), (-2.5,6.8), (-2.95,5.95), (-2.,6.2)):                                                                    # a café on the square behind the gate
    z = float(colle(x,d))+.01
    lathe(b,x,d,[(z,.012),(z+.78,.012)],'Legno chiaro',5)
    lathe(b,x,d,[(z+.66,.42),(z+.84,.03)],'Tovaglia',8,.2)
    lathe(b,x,d,[(z,.02),(z+.25,.02),(z+.25,.15),(z+.275,.15)],'Infisso',9)
    for k in range(3):
        g = 2.1*k+x
        Assi(b,x+.27*cos(g),d+.27*sin(g),z,g).block(0,0,.08,.12,.12,.16,'Legno')
for x,d in ((-4.2,5.9), (-1.35,5.95), (6.0,5.7), (7.9,5.5), (1.2,6.0), (3.4,5.7)):                                                    # oleanders in pots
    if suolo(x,d):
        lathe(b,x,d,[(suolo(x,d),.08),(suolo(x,d)+.17,.12),(suolo(x,d)+.2,.13)],'Coccio',9)
b.draw('Caffè',0,0,0)
vasi = Batch([foliage('Oleandro '+h,h) for h in ('4d7038','6f9148','e58aa6','f4d9df')])
for x,d in ((-4.2,5.9), (-1.35,5.95), (6.0,5.7), (7.9,5.5), (1.2,6.0), (3.4,5.7)):
    z = suolo(x,d)+.2
    for j in range(46):
        a, t = 2.39996*j, (j+.5)/46
        p = xyz(x+.2*sin(pi*(.15+.7*t))*cos(a),d+.2*sin(pi*(.15+.7*t))*sin(a),z+.5*t)
        o, s = xyz(cos(a),sin(a),.7)*.085, xyz(-sin(a),cos(a),0)*(.03 if j%4 else .05)
        vasi.face([p-o*.4,p-s,p+o*(1. if j%4 else .5),p+s],(0,1,1)[j%3] if j%4 else 2+(j%16 == 0))
ob = vasi.flush('Crown clusters • oleandri')
ob['breeze'] = .12

palo = Assi(None,*PRIORI[:2],suolo(*PRIORI[:2])-.3,PRIORI[2])
b = city_parts()
for u,v,z,l in ((.42,.55,2.9,1.05),):
    p, q = palo.punto(u,v,z-.2), palo.punto(u,v,z+l)
    b.tube(p,q,.016,'Ferro',n=5)
    tricolour('Bandiera',q[0],q[1],q[2]-.02,.58,('3f8f57','f3efe6','c8443c'),.12,vertical=True)
b.draw('Pennoni',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Luci')
fasi, b = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01), city_parts()


def faro(name, p, q, watts, size, tint='ffca8c'):
    """A floodlight from p towards q. It is off by day."""
    ob = lamp(name,xyz(*p),watts,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watts*fasi[phase],frame)


for i,u in enumerate((FINE-2.1,FINE-9.7,FINE-14.1,FINE-20.2,FINE-25.2,FINE-31.4,FINE-37.4,FINE-43.6)):          # lanterns on the parapets
    x, d, a = PONTE.su(u)
    x, d = accanto(x,d,a,(LARGO-.065)*(1 if i%2 else -1))
    lampada(b,x,d,quota(u)+.31,.66)
    e, f = accanto(x,d,a,.2*(-1 if i%2 else 1))
    luci.append((e,f,quota(u)+.84,15.))
for line,w,passo,inizio,watts in ((STRADA,.62,7.4,29.,34.),(SENTIERO,.4,9.,5.2,24.),(BORGO,.56,6.4,4.6,32.),(VICOLO,.46,7.2,9.,30.),(MEZZACOSTA,.38,9.,7.2,24.)):
    for i,(x,d,a) in enumerate(passi(line,passo,inizio)):
        x, d = accanto(x,d,a,(w+.24)*(1 if i%2 else -1))
        if abs(x) < lente.reach(d)-1. and d > -46. and float(dal_ponte(x,d)) > 1.:
            lampada(b,x,d,suolo(x,d)-.02,1.3)
            luci.append((x,d-.16,suolo(x,d)+.98,watts))
for x in (-19.6,-13.2,-9.9,-3.9,-.2,4.6,9.9,13.9,18.6):         # along the street above the walls
    d = float(muro(x))+.42
    lampada(b,x,d,float(cima(x)),1.05)
    luci.append((x,d+.2,float(cima(x))+.84,26.))
porte = [c for c in CASE if -31. < c[1] < 1.5 and abs(c[0]) < 13.5]
for x,d,z,t,w,l,k in porte[::max(1,len(porte)//13)]:          # beside the doors of the houses
    p = Assi(None,x,d,z,t).punto(.42*w-.12,-l/2-.12,.62)
    lathe(b,*p[:2],[(p[2]-.04,.01),(p[2]-.025,.024),(p[2]+.035,.032)],'Lanterna',5)
    lathe(b,*p[:2],[(p[2]+.035,.042),(p[2]+.075,.008)],'Ferro',5)
    b.tube((p[0],p[1],p[2]+.07),Assi(None,x,d,z,t).punto(.42*w-.12,-l/2+.02,.69),.009,'Ferro',n=4)
    luci.append((*Assi(None,x,d,z,t).punto(.36*w-.12,-l/2-.34,.6),7.))
b.draw('Lampioni',0,0,0)
for x,d,z,watts in luci:
    lamp('Lampione',xyz(x,d,z),watts,.13,'ffc27c')
for i in (1,3,5,7,9):                                         # the arches from outside and from within
    c, r, z = ARCHI[i]
    x, d, _ = PONTE.punto(c,-LARGO-2.3)
    faro('Acquedotto • Luce',(x,d,suolo(x,d)+.3),PONTE.punto(c,-LARGO,z+.6),46.,.5)
for i in (2,4,6,8):
    c, r, z = ARCHI[i]
    faro('Acquedotto • Luce',PONTE.punto(c,0.,a_terra(c)+.35),PONTE.punto(c,0.,z+r),11.,.3)
for p,q,watts in (((-1.7,-3.,.35),(-1.4,-.7,2.4),40.), ((1.8,-3.,.35),(1.4,-.7,2.4),40.), ((.0,-1.2,.3),(0.,.4,1.9),12.), ((0.,.1,2.7),(0.,.6,3.5),5.)):
    faro('Arco Etrusco • Luce',PORTA.punto(*p),PORTA.punto(*q),watts,.4)
for x in (-11.6,-15.4,-19.4,12.3,16.8,21.):
    d = float(muro(x))
    faro('Mura • Luce',(x,d-1.15,suolo(x,d-1.15)+.22),(x,d-.2,float(cima(x))+.1),15.,.5)
faro('Palazzo Gallenga • Luce',(GALLENGA[0]+.2,GALLENGA[1]-3.,suolo(GALLENGA[0],GALLENGA[1]-3.)+.3),(GALLENGA[0],GALLENGA[1]-1.3,suolo(GALLENGA[0],0.)+1.7),20.,.5)
for x,d,z,watts in ((17.2,-12.9,1.5,16.), (19.2,-34.4,1.2,16.), (14.4,-19.2,1.1,10.), (15.2,-4.6,1.2,10.)):          # in the yards of the farms
    lamp('Lampione',xyz(x,d,suolo(x,d)+z),watts,.13,'ffc27c')

# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Fumo')
for name,place in (('Casale',(7.,-28.2)), ('Casa del borgo',(-15.6,-23.4))):
    x, d, z = min(CAMINI,key=lambda c: hypot(c[0]-place[0],c[1]-place[1]))
    ob = bd.plume(name,x,d,z,1.5,mouth=.05,lean=.42,wide=.13,haze=.04,paint=False)
    luce = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == 'EMISSION' and n.inputs[0].is_linked)
    for frame,phase in moments:                               # wood smoke, not lit from below like the steam of a power station
        key(luce.inputs[1],'default_value',dict(night=.5,dusk=.75,dawn=.95).get(phase,.95),frame)
