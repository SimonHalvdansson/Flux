"""Guimarães. The castle on its granite boulders, seen across the slope to the north-north-west of it (bearing 155 degrees).

North-east lies on the left and south-west on the right, where the evening sun stands. The viewpoint is 280 m from the
keep. Behind it follow in their true order from left to right: Penha with its sanctuary (138 degrees), the castle (155),
the chapel of São Miguel (167), the Palace of the Dukes (172), the tower of Nossa Senhora da Oliveira (184) and Toural (198).
The north-west wall between the near corner tower and the gate keeps windows and flues of the old palace of the counts.

Moved to fit the frame: measured on the scale of the castle, São Miguel stands some 6 degrees nearer to it than in truth, Penha
11, the palace 12 and the old town 20 to 27. The gate is thought to look due west and is turned some 25 degrees towards us.
The farm, the terraces and the vines in front are inventions in the manner of the Minho.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

tilt = radians(16.)
aim_camera(xyz(0.,-focus*cos(tilt),3.5+focus*sin(tilt)),16.,480.)
sc['orbit_target'] = tuple(xyz(-.6,0.,3.2))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings

sorte, livre = Random(1128), Plots()

# --- Materials -------------------------------------------------------------------------------------------------------


def banda(g, valor, baixo, alto, ate=1.):
    return g.node('MapRange',valor,baixo,alto,0.,ate).outputs[0]


def granito(name, claro, escuro, fiada, liquen=.45, escorre=.4, limo=None):
    """Granite ashlar with lichen and dark streaks. limo gives the heights between which moss fades out at the foot."""
    g = bd._Graph(city_bond(surface(name,claro,.86,texture=(escuro,(2.1,2.1,2.5),.02)),True,course=fiada))
    base = g.bs.inputs['Base Color']
    out = base.links[0].from_socket
    out = g.blend(banda(g,g.noise(1.,4.,(.8,.8,1.1)),.5,.7,liquen),out,color('716c60'))
    out = g.blend(banda(g,g.noise(1.,3.,(2.6,2.6,.34)),.54,.74,escorre),out,color('5a554a'))
    out = g.blend(banda(g,g.noise(1.,4.,(1.9,1.9,1.9)),.6,.72,.5),out,color('c4af7c'))
    if limo:
        z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
        verde = g.math('MULTIPLY',g.node('MapRange',z,*limo,.75,0.).outputs[0],banda(g,g.noise(1.,4.,(1.5,1.5,1.5)),.34,.6))
        out = g.blend(verde,out,color('6c7548'))
    g.set(base,out)
    return name


def rochedo(name, claro, escuro):
    """Weathered granite: pale and dark lichen, moss on top and a few wandering cracks."""
    g = bd._Graph(surface(name,claro,.92,texture=(escuro,(1.5,1.5,1.9),.05)))
    base = g.bs.inputs['Base Color']
    out = base.links[0].from_socket
    out = g.blend(banda(g,g.noise(1.,4.,(.9,.9,1.2)),.5,.68,.6),out,color('6a665d'))
    out = g.blend(banda(g,g.noise(1.,3.,(2.4,2.4,.6)),.55,.74,.5),out,color('504c45'))
    out = g.blend(banda(g,g.noise(1.,4.,(3.4,3.4,3.4)),.58,.68,.6),out,color('cfcbbd'))
    cima = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    out = g.blend(g.math('MULTIPLY',banda(g,cima,.62,.95),banda(g,g.noise(1.,4.,(1.3,1.3,1.3)),.5,.62,.8)),out,color('76804a'))
    at = g.node('NewGeometry').outputs['Position']
    bent = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,1.3,2.,.5).outputs['Color'],(.9,.9,.9),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    fenda = g.node('TexVoronoi',bent,None,.62,feature='DISTANCE_TO_EDGE').outputs['Distance']
    out = g.blend(g.math('MULTIPLY',g.node('MapRange',fenda,.0,.022,.75,0.).outputs[0],banda(g,g.noise(1.,2.,(.7,.7,.7)),.46,.56)),out,color('3f3a33'))
    g.set(base,out)
    return name


def pedra_solta(name, claro, escuro, junta, size=.15, alto=1.6):
    """Stones without mortar, cut out of space by the shader, so that they run on round every corner."""
    g = bd._Graph(surface(name,claro,.9))
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1/size,1/size,alto/size),operation='MULTIPLY').outputs[0]
    pedra = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    borda = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    cor = g.blend(g.node('MapRange',borda,.02,.12,.8,0.).outputs[0],g.blend(pedra.outputs[0],color(claro),color(escuro)),color(junta))
    g.set(g.bs.inputs['Base Color'],g.blend(banda(g,g.noise(1.,4.,(1.1,1.1,1.1)),.54,.7,.45),cor,color('727a50')))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .025
    g.set(bump.inputs['Height'],banda(g,borda,.0,.14))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


def relva(name, escuro, claro):
    """Turf. Dry grass, bare earth, gravel and dug beds show where the attributes of the mesh ask for them."""
    g = bd._Graph(surface(name,claro,.93,texture=(escuro,(1.3,1.3,2.2),.02)))
    grao = g.noise(5.2,4.)
    out = g.blend(banda(g,g.math('MULTIPLY_ADD',g.noise(2.6,4.),.5,g.math('MULTIPLY',g.noise(.4,2.),.5)),.4,.6),color(escuro),color(claro))
    for campo,a,b in (('Seco','8f8547','b7a965'), ('Terra','7c6140','a88a61'), ('Pedra','8b867a','bab4a6'), ('Horta','584430','76593c')):
        quanto = g.math('MULTIPLY_ADD',g.math('SUBTRACT',grao,.5),.9,g.node('Attribute',attribute_name=campo).outputs['Fac'])
        out = g.blend(banda(g,quanto,.36,.64),out,g.blend(banda(g,g.noise(3.7,3.),.36,.64),color(a),color(b)))
    g.set(g.bs.inputs['Base Color'],out)


granito('Granito do castelo','c9bda6','978b77',.17,limo=(.75,2.3))
granito('Granito da torre','d0c3ab','9d917d',.19,.36,.5)
granito('Granito do paço','c9beaa','9c917f',.13,.3,.3)
granito('Granito lavrado','c3b9a7','988e7e',.15,.25,.2)
rochedo('Penedo','aca699','7d776c')
pedra_solta('Muro','b1a797','82796a','5a5247')
pedra_solta('Calçada','c4b9a6','9c917f','6f675a',.19,1.)
relva('Relva','5f7d35','8aa84a')
relva('Prado','6b8a38','9bb552')
for name,tone,shade in (
        ('Cal','f8f2e6','dfd5c4'), ('Reboco creme','eee0c4','d2bd96'), ('Reboco rosa','e2b8a0','c2927a'), ('Reboco amarelo','ead092','caa863'), ('Reboco azul','b9c9d1','90a6b2'),
        ('Cantaria','c0b7a7','978d7d'), ('Cantaria clara','d0c7b7','aca290'), ('Saibro','cfba93','ad966e'), ('Terra','87694a','644b32'), ('Tijolo','b9775a','8f5540'), ('Tijolo claro','d3a583','a87a5c'),
        ('Tijolo escuro','96523d','6d382a'), ('Betão','bdb7ab','9a9387')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Telha','bd6a42','87482e'), ('Telha nova','ca7c4c','985636'), ('Telha velha','a2624a','6f4030'), ('Telha clara','c58f60','926341'), ('Telha do paço','9c674c','714936')):
    city_pantiles(name,tone,shade)
for name,tone,shade in (('Madeira','8a5e3d','5d3c26'), ('Madeira clara','b88d5c','8c6539'), ('Tábuas','a08568','786049'), ('Tronco','6f5b49','4a3b2e'), ('Casca clara','9a8d78','6f6351')):
    surface(name,tone,.78,texture=(shade,(5.,5.,1.1),.012))
surface('Palha','dcc07a',.95,texture=('b6964c',(5.,5.,1.4),.02))
surface('Ferro','2b3130',.45,.45)
surface('Sombra','2f2a26',.9)
surface('Sombra quente','4a3526',.9)
surface('Caixilho','f6f2e7',.5)
surface('Porta verde','355b48',.55)
surface('Porta','6a4430',.6)
surface('Porta grená','7a332b',.6)
surface('Lã','f1e9d8',.95,texture=('d5c9b2',(9.,9.,9.),.03))
surface('Lã escura','6b5a4b',.95,texture=('4b3e34',(9.,9.,9.),.03))
surface('Focinho','4a3d35',.8)
surface('Bronze','5f6b58',.5,.5,('434c40',(3.,3.,2.),.012))
surface('Lanterna','ffd99c',.3,glow=3.2)
vidros = ('cool','smoke','cool','curtain','cool','honey','smoke','curtain','amber','cool')

# --- Geometry --------------------------------------------------------------------------------------------------------


class Eixo(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.turn, self.k = into, (x,d,z), turn+getattr(into,'turn',0.), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def ponto(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.ponto(*p) if isinstance(self.into,Eixo) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def lados(q, w, l, todos=False):
    """The walls of a block of w x l that the camera sees: number, axes that look outwards, length and plane."""
    for k in range(4):
        f = Eixo(q,0,0,0,k*pi/2)
        a, b = f.ponto(0,0), f.ponto(0,1)
        if todos or b[1]-a[1] > -.12*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def ruido(x, y, seed, octaves=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,octaves)


def liso(points, step):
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


def passos(line, step, start=None):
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


def ao_lado(x, d, a, o):
    """o metres to the left of a line with heading a."""
    return x-o*sin(a), d+o*cos(a)


# --- The lie of the land ---------------------------------------------------------------------------------------------
CEU = .43                                       # where the last roofs meet the hills, from the top of the frame
CASTELO, PATIO = (-.9,.8), .92                  # middle of the castle and the level of its court
vila = bd.City('Guimarães',1853,near=24.,far=104.,top=CEU,level=-2.3,turn=.27,shrink=.42,cell=(8.2,6.6),storey=.52,pitch=.4,
               haze=(.03,.34),paint=62.,start=8.6)
vila.hill(-1.,-2.,34.,2.55,13.5)                # the ridge that carries the castle
vila.hill(*CASTELO,8.,.75,7.)
lens = vila.lens
_vila = np.vectorize(vila.ground)

CAMINHO = liso([(2.6,-64.),(2.7,-52.),(2.2,-44.),(1.1,-38.),(.5,-33.),(1.3,-28.5),(3.4,-24.6),(5.2,-21.),(5.7,-17.4),(4.7,-14.),(3.3,-11.4),(4.2,-9.),(4.9,-6.8),(4.15,-4.95),(2.2,-2.6)],.3)
RAMAL = liso([(4.9,-6.8),(7.2,-5.),(9.3,-1.4),(9.9,3.2),(9.7,7.),(9.9,11.5),(9.05,16.2),(7.5,20.8)],.3)
VOLTA = liso([(3.3,-11.4),(-1.8,-11.5),(-6.4,-9.6),(-10.,-5.6),(-11.4,.4),(-11.,6.),(-12.4,10.)],.3)
LESTE = liso([(9.9,3.2),(14.,3.6),(19.,2.4),(26.,2.8),(33.,2.)],.3)
CAMINHOS = [(CAMINHO,.58), (RAMAL,.48), (VOLTA,.42), (LESTE,.46)]


def muro_alto(x):
    """The wall between the castle's slope and the meadow, as d(x)."""
    x = np.asarray(x,float)
    return -19.2+.6*np.sin(.16*x+.5)+.22*np.sin(.43*x+1.2)-.004*(x-1.)**2


def muro_baixo(x):
    """The wall between the meadow and the farm."""
    x = np.asarray(x,float)
    return -31.2+.5*np.sin(.19*x+2.)+.2*np.sin(.5*x+.4)+.006*(x-1.)**2


def bruto(x, d):
    """The hill without terraces and paths."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    s = np.maximum(0.,-2.-d)
    frente = -2.3+2.55*np.exp(-((x+1.)/34.)**2)-.122*s*(1.-np.exp(-s/4.))+.75*np.exp(-((x-CASTELO[0])/8.)**2-((d-CASTELO[1])/7.)**2)
    z = np.where(d < -2.,frente,_vila(x,d))
    r = np.hypot((x-CASTELO[0])/5.9,(d-CASTELO[1])/5.6)
    t = suave((1.14-r)/.26)
    return z*(1.-t)+PATIO*t


_p = [np.array([q[:2] for q in line[:-2:2]]+[line[-1][:2]]) for line,_ in CAMINHOS]
_a, _b = np.concatenate([p[:-1] for p in _p]), np.concatenate([p[1:]-p[:-1] for p in _p])
_w = np.concatenate([np.full(len(p)-1,w) for p,(_,w) in zip(_p,CAMINHOS)])
_za, _zb = bruto(*_a.T), bruto(*(_a+_b).T)


def perto(x, d):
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


def altura(x, d):
    """The ground: hill, terraces, small unevenness, and paths that lie level across."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    r, meio = perto(x,d)
    t = suave((r-.35)/1.5)
    z = bruto(x,d)
    for muro,h in ((muro_alto,.62),(muro_baixo,.56)):
        s = d-muro(x)
        z = z+t*h*.5*np.where(s >= 0.,np.exp(-np.abs(s)/2.8),-np.exp(-np.abs(s)/2.8))
    fora = suave((np.hypot((x-CASTELO[0])/5.9,(d-CASTELO[1])/5.6)-1.05)/.4)
    z = z+t*fora*(.16*ruido(.17*x,.17*d,21)+.05*ruido(.62*x,.62*d,22))*suave((14.-d)/6.)
    t = suave((r+.05)/.8)
    return meio*(1.-t)+z*t


class Malha:
    """A function sampled on a grid once, read between its points ever after."""
    def __init__(self, a, b, step, fn):
        self.a, self.step = a, step
        self.rows = fn(*np.meshgrid(np.arange(a[0],b[0]+step,step),np.arange(a[1],b[1]+step,step),indexing='ij')).tolist()

    def __call__(self, x, d):
        u, v = [min(n-1.001,max(0.,(p-a)/self.step)) for p,a,n in zip((x,d),self.a,(len(self.rows),len(self.rows[0])))]
        i, j = int(u), int(v)
        u, v, p, q = u-i, v-j, self.rows[i], self.rows[i+1]
        return (1.-u)*((1.-v)*p[j]+v*p[j+1])+u*((1.-v)*q[j]+v*q[j+1])


chao = Malha((-34.,-66.),(34.,36.),.25,altura)
da_via = Malha((-34.,-66.),(34.,36.),.25,lambda x,d: perto(x,d)[0])


def fim_do_parque(x):
    """How far back the park of the castle hill reaches. The town begins there."""
    return np.interp(x,(-40.,-14.,-9.,-7.4,2.6,3.6,10.6,11.8,14.,17.,40.),(19.,19.,17.4,16.4,16.6,31.,31.,24.,19.6,18.,18.))


def manto(name, X, D, Z, keep, m, **campos):
    """A height field over a grid, without the cells that keep leaves out. campos become attributes of the mesh."""
    n = X.shape[1]
    i, j = np.nonzero(keep)
    faces = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),m,True)
    for label,values in campos.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(np.broadcast_to(values,X.shape),0.,1.).astype(np.float32).ravel()[used])
    return ob


def campos(x, d):
    """What covers the ground: dry grass on the crest and between the rocks, trodden earth beside the paths."""
    r = perto(x,d)[0]
    rocha = np.exp(-((np.hypot((x-CASTELO[0])/6.6,(d-CASTELO[1])/6.2)-1.)/.2)**2)
    return dict(Seco=.75*suave((ruido(.24*x,.24*d,83)+.05)/.4)+.4*rocha,Terra=.7*np.exp(-np.maximum(0.,r)/.22)+.55*rocha*suave((ruido(.5*x,.5*d,84)+.1)/.3),
                Pedra=.8*suave((ruido(.34*x,.34*d,85,4)-.36)/.2)*suave((d-muro_alto(x)-.6)/1.2))


def terreno():
    x = np.linspace(-33.,33.,166)
    def faixa(name, d0, d1, n, m, **mais):
        """Ground between two lines d(x). It reaches a little under the walls at its edges."""
        t = np.linspace(0.,1.,n+1)[None,:]
        X = np.broadcast_to(x[:,None],(len(x),n+1))
        D = d0[:,None]*(1.-t)+d1[:,None]*t
        largo = np.vectorize(lens.reach)(D)+4.
        keep = (np.abs(X) < largo)
        keep = keep[1:,1:]|keep[:-1,1:]|keep[1:,:-1]|keep[:-1,:-1]
        c = campos(X,D)
        for k,f in mais.items():
            c[k] = np.maximum(c.get(k,0.),f(X,D))
        return manto(name,X,D,altura(X,D),keep,m,**c)
    e = 1e-4
    faixa('Castle hill',muro_alto(x)+e,np.full(len(x),-2.),46,'Relva')
    faixa('Field',muro_baixo(x)+e,muro_alto(x)-e,30,'Prado')
    faixa('Field',np.full(len(x),-64.),muro_baixo(x)-e,58,'Prado',Terra=quintal,Horta=horta)
    d = np.arange(-2.,36.1,.38)
    X, D = np.meshgrid(x,d,indexing='ij')
    keep = D < fim_do_parque(X)+.8
    keep = keep[1:,1:]&keep[:-1,1:]&keep[1:,:-1]&keep[:-1,:-1]
    manto('Castle hill',X,D,altura(X,D),keep,'Relva',**campos(X,D))


CASA, ESPIGUEIRO = (-5.15,-35.1,.2), (-1.2,-34.25,-.3)
HORTA, MILHO = (-7.4,-44.2,6.4,4.2,.1), (15.8,-38.6,9.6,8.4,-.05)   # kitchen garden and maize: middle, size and turn


def quintal(x, d):
    """The trodden yard round the farmhouse."""
    r = np.minimum(np.hypot((x-CASA[0])/3.7,(d-CASA[1]+1.2)/2.7),np.hypot((x-ESPIGUEIRO[0])/2.6,(d-ESPIGUEIRO[1]+.4)/2.))
    return 1.1*suave((1.25-r)/.5)


def horta(x, d):
    """The dug beds."""
    def leira(a, b, w, l, t):
        u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
        return 1.1*suave((w/2-np.abs(u))/.3+.5)*suave((l/2-np.abs(v))/.3+.5)
    return np.maximum(leira(*HORTA),leira(*MILHO))


def vias():
    """Cobbled paths with an edge of granite, a few millimetres apart in height where they meet."""
    for k,(line,w) in enumerate(CAMINHOS):
        vs, fs, borda = [], [], city_parts()
        for i,p in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            t = atan2(b[1]-a[1],b[0]-a[0])
            for o in (-w,0.,w):
                x, d = ao_lado(p[0],p[1],t,o)
                vs.append((x,d,chao(x,d)+.032-.006*k+.012*(o == 0.)))
        n = len(line)
        fs = [(3*i+j+1,3*i+j,3*i+3+j,3*i+4+j) for i in range(n-1) for j in (0,1)]
        mesh('Road bed',[xyz(*p) for p in vs],fs,'Calçada',True)
        for s in (-1,1):
            for i,(x,d,t) in enumerate(passos(line,.42)):
                x, d = ao_lado(x,d,t,s*(w+.04))
                if any(hypot(x-a[0],d-a[1]) < v+.03 for j,(l,v) in enumerate(CAMINHOS) if j != k for a in l[::2]) or hypot((x-CASTELO[0])/5.,(d-CASTELO[1])/4.6) < 1.:
                    continue
                Eixo(borda,x,d,chao(x,d),t+sorte.uniform(-.05,.05)).block(0,0,.0,.39,.1,.13+.012*(i%3),'Cantaria')
        borda.draw('Caminho • bordadura',0,0,0)


group('08  •  Terra')
terreno()
vias()

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Castelo')


def ameia(q, u, v, z, w, h, t, m, turn=0.):
    """A merlon: an upright slab that ends in a point, like the gable of a small house."""
    a = w/2
    polygon(Eixo(q,u,v,z,turn),[(-a,-.03),(a,-.03),(a,.56*h),(0,h),(-a,.56*h)],.005-t/2,t-.01,m)


def remate(q, u, v, z, w, h, m):
    """The merlon on a corner, pointed towards both sides."""
    a = w/2-.005
    rings(q,[[(u-r,v-r,y),(u+r,v-r,y),(u+r,v+r,y),(u-r,v+r,y)] for r,y in ((a,z-.03),(a,z+.56*h),(.012,z+h))],m)


def coroa(q, w, l, z, n, k, *, largura=.24, alto=.44, t=.17, m='Granito do castelo'):
    """Battlements round a platform of w x l: a merlon on every corner and n or k of them between."""
    for i in (-1,1):
        for j in (-1,1):
            remate(q,i*(w/2-largura/2),j*(l/2-largura/2),z,largura,alto,m)
    for span,out,turn,c in ((w,l,0.,n),(l,w,pi/2,k)):
        for s in (-1,1):
            f = Eixo(q,0,0,0,turn)
            for i in range(c):
                ameia(f,((i+1)/(c+1)-.5)*(span-largura),s*(out/2-t/2),z,largura*.94,alto,t,m)


def seteira(f, u, y, z, h=.44, w=.075, m='Granito do castelo'):
    """A loophole with splayed sides."""
    quad(f,u,y-.006,z-.03,w+.09,h+.06,'Cantaria')
    quad(f,u,y-.012,z,w,h,'Sombra')


def torre(q, w, h, z0=-1.5, m='Granito do castelo', entre=2, frestas=((0.,1.7),(0.,3.1))):
    """A square tower with a battered foot, a sunken platform and its battlements. h is the height of the sill."""
    t = .17
    frieze(q,0,0,[(z0,w+.2,w+.2),(.3,w+.13,w+.13),(.42,w,w),(h,w,w),(h,w-2*t,w-2*t),(h-.3,w-2*t,w-2*t)],m)
    coroa(q,w,w,h,entre,entre,m=m)
    for k,f,span,y in lados(q,w,w):
        for u,z in frestas:
            seteira(f,u,y,z)


def parede(q, u0, u1, z0, z1, vaos, m, y=0., fundo=.16, vidro='Sombra'):
    """A wall face in the plane v = y with real recesses. vaos lists (u, z, w, h) or (u, z, w, h, pane)."""
    us = sorted({u0,u1}|{v[0]+s*v[2]/2 for v in vaos for s in (-1,1)})
    zs = sorted({z0,z1}|{v[1]+s*v[3] for v in vaos for s in (0,1)})
    for a,b in zip(us,us[1:]):
        for e,f in zip(zs,zs[1:]):
            if not any(abs((a+b)/2-v[0]) < v[2]/2 and v[1] < (e+f)/2 < v[1]+v[3] for v in vaos):
                q.face([(a,y,e),(b,y,e),(b,y,f),(a,y,f)],m)
    for v in vaos:
        a, b, e, f, g = v[0]-v[2]/2, v[0]+v[2]/2, v[1], v[1]+v[3], y+fundo
        q.face([(a,y,e),(a,g,e),(a,g,f),(a,y,f)][::-1],m)
        q.face([(b,y,e),(b,g,e),(b,g,f),(b,y,f)],m)
        q.face([(a,y,e),(b,y,e),(b,g,e),(a,g,e)],m)
        q.face([(a,y,f),(b,y,f),(b,g,f),(a,g,f)][::-1],m)
        q.face([(a,g,e),(b,g,e),(b,g,f),(a,g,f)],v[4] if len(v) > 4 else vidro)


def arcada(q, w0, z0, z1, w, h, fundo, m, bico=.0, n=9, base=None):
    """A wall w0 wide with one arched passage through it, down to base. bico points the arch."""
    a, r, base = w/2, w/2, z0-1.4 if base is None else base
    alto = r*(1.+bico)
    arco = [(-a*cos(pi*i/n),z0+h-alto+alto*sin(pi*i/n)**(1.-.35*(bico > 0))) for i in range(n+1)]
    for y,flip in ((0.,False),(fundo,True)):
        faces = [[(-w0/2,y,base),(-a,y,base),(-a,y,arco[0][1]),(-w0/2,y,arco[0][1])],[(a,y,base),(w0/2,y,base),(w0/2,y,arco[-1][1]),(a,y,arco[-1][1])],
                 [(-w0/2,y,arco[0][1]),(-a,y,arco[0][1]),(-a,y,z1),(-w0/2,y,z1)],[(a,y,arco[-1][1]),(w0/2,y,arco[-1][1]),(w0/2,y,z1),(a,y,z1)]]
        faces += [[(p[0],y,p[1]),(e[0],y,e[1]),(e[0],y,z1),(p[0],y,z1)] for p,e in zip(arco,arco[1:])]
        for k in faces:
            q.face(k[::-1] if flip else k,m)
    volta = [(-a,base)]+arco+[(a,base)]
    for p,e in zip(volta,volta[1:]):
        q.face([(p[0],0,p[1]),(p[0],fundo,p[1]),(e[0],fundo,e[1]),(e[0],0,e[1])],m)
    return arco


# Eight towers, counterclockwise from the near corner: the gate pair, the far corners and the pair of the postern.
TORRES = [(-4.2,-3.6,-.113,1.5,4.7), (2.35,-4.4,.695,1.38,4.55), (4.2,-2.86,.695,1.38,4.55), (5.05,2.6,-.13,1.4,4.6), (1.7,5.5,.108,1.36,4.7), (-3.,5.,.3,1.4,4.6),
          (-5.35,2.4,-.13,1.34,4.5), (-5.66,.1,-.13,1.34,4.5)]
b = city_parts()
Q = Eixo(b,*CASTELO,PATIO)
for i,(u,v,t,w,h) in enumerate(TORRES):
    torre(Eixo(Q,u,v,0,t),w,h,frestas=((0.,3.1),) if i in (1,2) else ((0.,1.7),(.1,3.2)))


def lanco(i, h=2.75, t=.62, ate=None):
    """The curtain wall from tower i to the next one, with a walk behind its battlements. Returns its axes and length."""
    (u0,v0,*_), (u1,v1,*_) = TORRES[i], TORRES[(i+1)%8]
    l, a = hypot(u1-u0,v1-v0), atan2(v1-v0,u1-u0)
    f = Eixo(Q,u0,v0,0,a)
    y = -t/2
    if i == 0:
        parede(f,0,l,-1.5,h,VAOS,'Granito do castelo',y)
    elif i != 1:
        quad(f,l/2,y,-1.5,l,h+1.5,'Granito do castelo')
    if i != 1:
        for (p,e),(r,g) in zip(((y,h),(y+.17,h),(y+.17,h-.36),(y+t,h-.36)),((y+.17,h),(y+.17,h-.36),(y+t,h-.36),(y+t,-1.5))):
            f.face([(0,p,e),(l,p,e),(l,r,g),(0,r,g)],'Granito do castelo')
    a0, a1 = TORRES[i][3]/2, l-TORRES[(i+1)%8][3]/2
    n = max(2,round((a1-a0)/.46))
    for k in range(n):
        ameia(f,a0+(k+.5)*(a1-a0)/n,y+.085,h,.24,.4,.17,'Granito do castelo')
    return f, l


# The old palace stood behind the wall between the corner tower and the gate: windows of two floors, two flues.
JANELAS = ((1.45,.36,.6),(2.32,.36,.6),(4.02,.36,.6),(4.86,.36,.6))
VAOS = [(u,1.6,w,h) for u,w,h in JANELAS]+[(1.72,.62,.22,.4),(4.44,.62,.22,.4),(2.62,.42,.34,.66),(5.36,.72,.2,.36)]
f, l = lanco(0,2.85)
for u,w,h in JANELAS:
    quad(f,u+.02,-.336,1.6,.045,h,'Cantaria')                    # a mullion, a transom and the sill
    quad(f,u,-.339,1.6+.6*h,w,.045,'Cantaria')
    f.block(u,-.35,1.57,w+.16,.12,.06,'Cantaria')
    f.block(u,-.33,1.6+h+.03,w+.14,.07,.075,'Cantaria')
for i in range(15):
    if abs(i*.31+1.02-3.16) > .2:
        f.block(i*.31+1.02,-.36,1.36,.09,.14,.11,'Cantaria')      # corbels of the vanished floor
for u,alto in ((3.16,3.86),(5.62,3.55)):
    frieze(f,u,-.38,[(.98,.3,.14),(1.3,.44,.2),(1.46,.44,.2),(2.5,.36,.2),(alto,.34,.2),(alto,.22,.1),(alto-.2,.22,.1)],'Granito do castelo')
    f.block(u,-.38,alto-.12,.42,.27,.07,'Cantaria')
for i in range(2,8):
    lanco(i,2.75)
f, l = lanco(1,3.0)                                               # the gate: a recessed arch between its two towers
P = Eixo(f,l/2,-.31)
arcada(P,l,0.,3.,.74,1.36,.62,'Granito do castelo')
P.face([(-l/2,0,3.),(l/2,0,3.),(l/2,.62,3.),(-l/2,.62,3.)],'Granito do castelo')
archivolt(P,0,-.05,.99,.37,.37,.13,.06,'Cantaria',12)
for s in (-1,1):
    P.block(s*.439,-.02,.46,.13,.06,1.06,'Cantaria')
    g = Eixo(P,s*.36,.6,0,s*1.25+(pi if s < 0 else 0.))
    g.block(.17,.0,.5,.34,.05,1.06,'Madeira')
P.block(0,.31,.0,.76,.7,.07,'Cantaria')

# The keep, with a wooden bridge from the wall walk to its door on the first floor.
MENAGEM = .5,.7,2.5,7.72
K = Eixo(Q,MENAGEM[0],MENAGEM[1],0,-.06)
w, h = MENAGEM[2:]
frieze(K,0,0,[(-.6,w+.3,w+.3),(.5,w+.22,w+.22),(.62,w,w),(h,w,w),(h,w-.4,w-.4),(h-.34,w-.4,w-.4)],'Granito da torre')
coroa(K,w,w,h,4,4,largura=.25,alto=.52,t=.2,m='Granito da torre')
for k,f,span,y in lados(K,w,w):
    for u,z in ((-.62,5.9),(.62,5.9),(0.,4.6),(.55,1.6)) if k else ((-.66,6.1),(.66,6.1),(-.68,3.85),(.68,3.85)):
        seteira(f,u,y,z,.5,.085)
    if k == 0:
        for u in (-.36,.36):
            quad(f,u,y-.008,4.95,.3,.62,'Cantaria')
            quad(f,u,y-.016,5.,.2,.5,'Sombra')
        arcada(Eixo(f,0,y-.07),.86,2.45,3.55,.42,.86,.069,'Cantaria',n=8,base=2.45)
        quad(f,0,y-.01,2.45,.42,.86,'Porta')
        f.block(0,y-.35,2.4,.9,.7,.07,'Madeira clara')
g = Eixo(K,0,-w/2-.68)
for i in range(13):
    g.block(0,-.12-.22*i,2.405+.004*(i%2),.74,.2,.05,'Madeira clara')
for s in (-1,1):
    g.block(s*.3,-1.4,2.33,.09,3.,.1,'Madeira')
    g.tube((s*.36,.5,2.86),(s*.36,-2.9,2.86),.022,'Madeira',n=5)
    for i in range(6):
        g.tube((s*.36,.4-.62*i,2.4),(s*.36,.4-.62*i,2.88),.022,'Madeira',n=5)
for i in range(2):
    for s in (-1,1):
        g.tube((s*.3,-1.-1.1*i,-.4),(s*.3,-1.-1.1*i,2.3),.05,'Madeira',n=6)
b.draw('Castelo de Guimarães',0,0,0)


def no_castelo(u, v, z=0.):
    """Metres of the castle to the scene."""
    return Q.ponto(u,v,z)


# Boulders carry the walls and lie scattered over the slope.
class Penedos:
    """Rounded granite. A few planes flatten each stone, the edges between them stay soft."""
    def __init__(self, seed):
        self.vs, self.fs, self.rng = [], [], Random(seed)

    def pedra(self, x, d, z, r, alto=.8, largo=1.2, turn=None, n=None, afunda=.28):
        rng = self.rng
        n = n or (18 if r > .7 else 13 if r > .32 else 9)
        m = 8 if r > .7 else 6 if r > .32 else 4
        turn = rng.uniform(0,pi) if turn is None else turn
        cortes = []
        for _ in range(8):
            a, s = rng.uniform(0,tau), rng.uniform(-.25,.95)
            c = sqrt(1-s*s)
            cortes.append((c*cos(a)/(h := rng.uniform(.76,1.02)),c*sin(a)/h,s/h))
        base, first = z-afunda*r*alto, len(self.vs)
        c, s = cos(turn), sin(turn)
        def ponto(a, e):
            p = cos(a)*cos(e), sin(a)*cos(e), sin(e)
            q = (.94**9+sum(max(0.,sum(i*j for i,j in zip(p,k)))**9 for k in cortes))**(-1/9)
            u, v = largo*r*q*p[0], r*q*p[1]
            return x+c*u-s*v, d+s*u+c*v, base+r*alto*q*p[2]
        for j in range(m):
            e = -.62+(pi/2-.12+.62)*j/(m-1)
            self.vs += [ponto(tau*(i+.5*(j%2))/n,e) for i in range(n)]
        topo = len(self.vs)
        self.vs.append(ponto(0.,pi/2))
        for j in range(m-1):
            for i in range(n):
                a, g = first+j*n, first+(j+1)*n
                k = (i+1)%n
                if j%2 == 0:
                    self.fs += [(a+i,a+k,g+i),(a+k,g+k,g+i)]
                else:
                    self.fs += [(a+i,a+k,g+k),(a+i,g+k,g+i)]
        a = first+(m-1)*n
        self.fs += [(a+i,a+(i+1)%n,topo) for i in range(n)]

    def draw(self, name):
        mesh(name,[xyz(*p) for p in self.vs],self.fs,'Penedo',True)


def fraga(x, d, r, alto=.8, largo=1.2, turn=None, solo=None):
    """A large boulder on the ground, kept free of trees."""
    rochas.pedra(x,d,chao(x,d) if solo is None else solo,r,alto,largo,turn)
    livre.reserve(x,d,1.8*r,1.6*r,fixed=True)
    grandes.append((x,d,r))


rochas, grandes = Penedos(7), []
for x,d,r,alto,largo,t in (
        (-6.35,-3.75,1.05,.9,1.25,.3), (-5.1,-4.55,1.25,.72,1.3,-.2), (-3.35,-4.25,.95,.62,1.4,.1), (-1.9,-4.75,1.05,.6,1.35,-.15), (-.55,-4.6,.8,.56,1.3,.25), (.55,-5.2,.92,.62,1.25,-.3),
        (1.75,-5.3,.62,.7,1.2,.5), (-6.95,-1.9,.9,.8,1.2,1.2), (-7.5,-.2,.8,.7,1.2,1.4), (-7.1,1.5,.75,.7,1.2,1.5), (-6.4,-5.4,.7,.7,1.3,.4), (-4.1,-5.75,.66,.72,1.3,0.), (-2.6,-5.9,.5,.7,1.2,.4),
        (-.9,-5.95,.56,.7,1.3,-.2), (4.55,-1.35,.72,.8,1.2,.9), (5.15,.2,.66,.7,1.2,1.4), (5.3,2.6,.7,.6,1.2,1.5), (5.35,-2.6,.5,.7,1.2,.8),
        # Outcrops further down the slope.
        (-5.,-8.35,1.2,.78,1.25,.2), (-3.6,-8.9,.72,.8,1.2,.8), (-6.4,-8.0,.6,.8,1.2,-.4), (.5,-8.6,.8,.7,1.3,.1), (1.5,-8.1,.45,.8,1.2,.6), (7.6,-8.9,1.15,.8,1.25,-.3), (8.9,-8.5,.75,.8,1.2,.5), (6.7,-9.6,.5,.8,1.2,.2),
        (-8.6,-13.4,1.25,.82,1.2,.4), (-7.3,-14.1,.7,.8,1.3,-.2), (-9.7,-14.,.6,.8,1.2,.9), (1.,-15.1,1.05,.8,1.25,-.1), (2.2,-15.6,.6,.8,1.2,.7), (.0,-14.7,.5,.8,1.2,.3), (8.9,-14.9,1.2,.85,1.2,.3),
        (10.1,-14.3,.7,.8,1.2,-.5), (-13.6,-9.4,1.3,.85,1.2,.1), (-15.1,-10.2,.8,.8,1.2,.6), (14.6,-10.8,1.3,.8,1.2,.2), (13.2,-10.2,.65,.8,1.2,.9), (-17.4,-4.6,1.1,.8,1.2,.5), (17.8,-4.4,1.,.8,1.2,.2),
        (-4.2,-15.9,.55,.8,1.2,.2), (-14.8,-16.,.9,.8,1.2,.3), (16.6,-15.6,.95,.8,1.2,.7), (-19.6,-12.6,.9,.8,1.2,1.), (20.4,-11.4,.85,.8,1.2,.4)):
    fraga(x,d,r,alto,largo,t)
for x,d,r in list(grandes):                                       # smaller stones that broke off
    for _ in range(4 if r > .6 else 2):
        a, q = sorte.uniform(0,tau), r*sorte.uniform(1.15,1.9)
        e = sorte.uniform(.08,.3)
        X, D = x+1.2*q*cos(a), d+q*sin(a)
        if da_via(X,D) > .12+e and hypot((X-CASTELO[0])/5.4,(D-CASTELO[1])/5.) > 1.:
            rochas.pedra(X,D,chao(X,D),e,.75)
rochas.draw('Penedos do castelo')

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Paço dos Duques e São Miguel')


def quatro_aguas(q, w, l, z, rise, m='Telha', o=.14, cume='Telha clara', passo=1.):
    """A hipped roof over a plan of w x l, with ridge tiles."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-passo*b),.01) if w >= l else (.01,max(.03,b-passo*a))
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in ((a-.07,b-.07,z-.09),(a,b,z-.04),(a,b,z),(e,g,z+rise))],m)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*a,t*b,z+.01),(s*e,t*g,z+rise+.01),.036,cume,n=5)
    q.tube((-e,-g,z+rise+.01),(e,g,z+rise+.01),.042,cume,n=5)


def duas_aguas(q, w, l, z, rise, m='Telha', o=.12, muro=None, cume='Telha clara', beira=.08):
    """A gabled roof. The ridge runs along u, muro closes the gables."""
    a, b = w/2+beira, l/2+o
    for s in (-1,1):
        cima, baixo = [(-a,s*b,z),(a,s*b,z),(a,0,z+rise),(-a,0,z+rise)], [(-a,s*b,z-.06),(a,s*b,z-.06),(a,s*b,z),(-a,s*b,z)]
        for k in (cima,baixo):
            q.face(k if s < 0 else k[::-1],m)
        if muro:
            k = [(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,0,z+rise*(1-o/b)-.03)]
            q.face(k if s > 0 else k[::-1],muro)
        for t in (-1,1):
            k = [(s*a,t*b,z-.06),(s*a,t*b,z),(s*a,0,z+rise),(s*a,0,z+rise-.07)]
            q.face(k if s*t < 0 else k[::-1],cume)
    q.tube((-a,0,z+rise+.005),(a,0,z+rise+.005),.036,cume,n=5)


def cruz(q, u, v, z, h=.4, m='Cantaria clara'):
    q.block(u,v,z+h/2,.13*h,.13*h,h,m)
    q.block(u,v,z+.66*h,.62*h,.12*h,.13*h,m)


def chamine_do_paco(q, u, v, z0, z1, r=.125):
    """A tall round chimney of brick with a collar and a pointed cap."""
    lathe(q,u,v,[(z0,r),(z1-.42,r*.94),(z1-.42,r*1.22),(z1-.34,r*1.22),(z1-.34,r*.92),(z1-.16,r*.88),(z1-.16,r*1.16),(z1-.1,r*1.16),(z1,r*.3)],'Tijolo claro',9)
    lathe(q,u,v,[(z1-.44,r*1.28),(z1-.35,r*1.28)],'Cantaria clara',9)


def janela_de_cruzeta(f, u, y, z, w, h, vidro):
    """A window with a stone cross."""
    quad(f,u,y-.008,z-.05,w+.13,h+.1,'Cantaria clara')
    quad(f,u,y-.016,z,w,h,vidro)
    quad(f,u+.06*w,y-.024,z,.035,h,'Cantaria clara')
    quad(f,u,y-.026,z+.56*h,w,.035,'Cantaria clara')
    f.block(u,y-.03,z-.06,w+.18,.08,.05,'Cantaria clara')


def paco(q):
    """The Palace of the Dukes: four wings round a court, a taller pavilion on each corner, 39 chimneys."""
    W, L, P, A = 8.4, 7.4, 2.4, 2.05                              # size over all, of a pavilion, depth of a wing
    H, T, m = 2.4, 2.95, 'Granito do paço'
    chamines = []

    def gira(k, u, v):
        return [(u,v),(-v,u),(-u,-v),(v,-u)][k]

    q.block(0,0,-.35,W+.4,L+.4,.74,'Cantaria')
    q.block(0,0,.04,W-2*A,L-2*A,.1,'Calçada')
    visto = {k for k,*_ in lados(q,W,L)}
    for k in range(4):                                            # the wings, front first
        w, l = (L,W) if k%2 else (W,L)
        c, y, meio = w-2*P, -A/2, -l/2+.28+A/2
        g = Eixo(Eixo(q,0,0,0,k*pi/2),0,meio)
        if k == 0:                                                # the main entrance, a deep arch in the middle
            for s in (-1,1):
                a, e = sorted((s*.62,s*(c/2+.05)))
                parede(g,a,e,0.,H,[(s*(1.06+.56*i),.5,.2,.26) for i in (0,1)],m,y)
                for i in (0,1):
                    janela_de_cruzeta(g,s*(1.06+.56*i),y,1.3,.3,.62,sorte.choice(vidros))
            e = Eixo(g,0,y)
            arcada(e,1.24,1.4,H,.86,.72,.5,m,.35)
            quad(e,0,.49,0.,.9,2.1,'Porta')
            quad(e,0,.48,1.36,.8,.7,'smoke')
            for u in (-.21,.03,.23):
                quad(e,u,.47,1.36,.03,.7,'Cantaria clara')
            archivolt(e,0,-.05,2.12-.43*1.35,.43,.43*1.35,.13,.06,'Cantaria clara',12)
            for s in (-1,1):
                e.block(s*.495,-.02,.78,.13,.06,1.56,'Cantaria clara')
            for i in range(3):
                e.block(0,-.22-.16*i,.18-.06*i,1.7+.24*i,.46,.09,'Cantaria')
        elif k in visto:
            parede(g,-c/2-.05,c/2+.05,0.,H,[((i-1.5)*.62,.5,.2,.28) for i in range(4)],m,y)
            for i in range(4):
                janela_de_cruzeta(g,(i-1.5)*.62,y,1.3,.3,.62,sorte.choice(vidros))
        else:
            quad(g,0,y,0.,c+.1,H,m)
        if k:
            g.block(0,y-.02,1.12,c,.08,.07,'Cantaria clara')
        g.block(0,y-.03,H-.07,c,.12,.12,'Cantaria clara')
        g.block(0,A/2-.03,H/2,c+.1,.06,H,m)
        duas_aguas(g,c+2.3,A,H,1.62,'Telha do paço',.14,None,'Telha')
        for i,u in enumerate((-1.5,-.98,.98,1.5) if k == 0 else (-1.02,-.34,.34,1.02)):
            chamines.append((*gira(k,u,meio+y+.13),4.6+.06*(i%2)))
        for u in ((-1.2,1.2) if k%2 else (-1.4,1.4) if k else (0.,)):
            chamines.append((*gira(k,u,meio+.5),4.75))
    for i in (-1,1):
        for j in (-1,1):
            x, y0 = i*(W-P)/2, j*(L-P)/2
            g = Eixo(q,x,y0)
            g.block(0,0,T/2,P,P,T,m)
            for k,f,span,y in lados(g,P,P):
                if (k == 1 and i < 0) or (k == 3 and i > 0) or (k == 2 and j < 0) or (k == 0 and j > 0):
                    continue
                f.block(0,y-.02,.14,span+.08,.08,.28,'Cantaria')
                f.block(0,y-.02,1.14,span+.04,.08,.07,'Cantaria clara')
                f.block(0,y-.03,T-.07,span+.06,.12,.12,'Cantaria clara')
                for s in (-1,1):
                    f.block(s*(span/2-.06),y-.01,T/2,.16,.05,T-.2,'Cantaria')
                    janela_de_cruzeta(f,s*.52,y,1.46,.36,.78,sorte.choice(vidros))
                    quad(f,s*.52,y-.008,.56,.2,.28,'Sombra')
            quatro_aguas(g,P,P,T,2.15,'Telha do paço',.15,'Telha')
            for e in (-.5,.5):
                chamines += [(x+i*(P/2-.12),y0+e,5.4),(x+e,y0+j*(P/2-.12),5.45)]
    for u,v,z in chamines:
        chamine_do_paco(q,u,v,2.,z)
    return len(chamines)


def assenta(x, d, w, l, turn=0.):
    """The highest ground under a building of w x l."""
    c, s = cos(turn), sin(turn)
    return max(chao(x+c*u-s*v,d+s*u+c*v) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2))


PACO = 6.5,24.4,.31,.65                                           # place, turn and scale
b = city_parts()
print('CHAMINES',paco(Eixo(b,PACO[0],PACO[1],assenta(*PACO[:2],8.6*PACO[3],7.6*PACO[3],PACO[2])+.06,PACO[2],PACO[3])),flush=True)
b.draw('Paço dos Duques de Bragança',0,0,0)
livre.reserve(*PACO[:2],9.2*PACO[3],8.4*PACO[3],PACO[2],fixed=True)

# The chapel lies with its choir to the east, so we see its north side and, foreshortened, the west front.
MIGUEL = 6.95,9.7,-.434
b = city_parts()
q = Eixo(b,MIGUEL[0],MIGUEL[1],assenta(*MIGUEL[:2],3.4,2.,MIGUEL[2])+.03,MIGUEL[2])


def arco_cego(f, u, y, z, w, h, m, folga=.09, trim='Cantaria clara', n=8):
    """A round-arched door or window that lies on a wall, with its surround."""
    for k,(a,b_,c) in enumerate(((w+2*folga,h+folga,trim),(w,h,m))):
        r = a/2
        f.face([(u-r,y-.008-.008*k,z),(u+r,y-.008-.008*k,z)]+[(u+r*cos(pi*i/n),y-.008-.008*k,z+b_-r+r*sin(pi*i/n)) for i in range(n+1)],c)


def sao_miguel(q):
    """A plain Romanesque nave with a lower choir."""
    m = 'Granito lavrado'
    for x,w,l,h,r in ((0.,3.4,2.05,1.5,.66),(-2.4,1.5,1.5,1.16,.5)):
        g = Eixo(q,x,0)
        g.block(0,0,h/2-.4,w,l,h+.8,m)
        g.block(0,0,-.3,w+.14,l+.14,.8,'Cantaria')
        duas_aguas(g,w,l,h,r,'Telha velha',.13,m)
        for i in range(round(w/.34)):                             # corbels under the eaves
            g.block((i+.5)*w/round(w/.34)-w/2,-l/2-.04,h-.13,.08,.1,.1,'Cantaria')
        cruz(g,-w/2 if x else w/2,0,h+r,.42)
    norte, oeste = Eixo(q), Eixo(q,0,0,0,pi/2)
    arco_cego(norte,.55,-1.025,.02,.4,.86,'Porta')
    for u in (-1.05,-.3,1.25):
        quad(norte,u,-1.031,.72,.17,.5,'Cantaria clara')
        quad(norte,u,-1.037,.76,.07,.4,'Sombra')
    quad(norte,-2.4,-.756,.52,.16,.42,'Cantaria clara')
    quad(norte,-2.4,-.762,.55,.07,.34,'Sombra')
    arco_cego(oeste,0.,-1.7,.02,.5,1.02,'Porta',.12)
    quad(oeste,0.,-1.706,1.24,.18,.46,'Cantaria clara')
    quad(oeste,0.,-1.712,1.28,.08,.38,'honey')
    oeste.block(0,-1.85,.0,.9,.3,.08,'Cantaria')


sao_miguel(q)
b.draw('São Miguel do Castelo',0,0,0)
livre.reserve(*MIGUEL[:2],3.8,2.6,MIGUEL[2],fixed=True)
livre.reserve(MIGUEL[0]-2.3,MIGUEL[1]+1.05,1.9,2.,MIGUEL[2],fixed=True)


def dom_afonso(q):
    """The first king in bronze, with sword and shield, on a block of granite."""
    frieze(q,0,0,[(-.3,1.05,1.05),(.1,1.05,1.05),(.12,.74,.74),(.92,.66,.66),(.94,.78,.78),(1.02,.78,.78)],'Cantaria clara')
    for s in (-1,1):
        q.tube((s*.09,0,1.),(s*.07,0,1.42),.055,'Bronze',.07,n=6)
    lathe(q,0,0,[(1.3,.16),(1.42,.13),(1.68,.17),(1.76,.1),(1.78,.055),(1.82,.075),(1.92,.08),(1.99,.05),(2.05,.012)],'Bronze',8)
    q.tube((.15,0,1.7),(.25,-.13,1.5),.045,'Bronze',.035,n=5)
    q.tube((.25,-.14,1.62),(.25,-.14,1.02),.022,'Bronze',.012,n=4)
    q.block(.25,-.14,1.52,.15,.03,.03,'Bronze')
    polygon(Eixo(q,-.2,-.1,0,.35),[(-.13,1.36),(0.,1.14),(.13,1.36),(.13,1.6),(-.13,1.6)],-.05,.04,'Bronze')


REI = 9.35,18.7
b = city_parts()
dom_afonso(Eixo(b,*REI,chao(*REI),.35,.95))
b.draw('Dom Afonso Henriques',0,0,0)
livre.reserve(*REI,1.6,1.6,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Serras')
bd.mountains('Montemuro',[(-31,1.1),(-24,1.2),(-18,1.5),(-12,1.3),(-6,1.5),(-1,1.9),(1.6,1.78),(4.2,1.95),(7,1.8),(11,2.05),(15,2.3),(20,1.7),(31,1.2)],d=216.,foot=CEU-.004,
             haze=.66,sky=.22,rugged=.4,seed=4,detail=.6)
bd.mountains('Aboboreira',[(-31,1.5),(-22,1.3),(-14,1.),(-7,1.),(-2,1.15),(1.4,1.),(4.6,1.3),(8,1.55),(11,1.3),(14.5,1.),(18.6,1.4),(23,1.6),(31,1.3)],d=186.,foot=CEU-.003,
             haze=.47,sky=.14,rugged=.45,seed=11,cover=('4c6856','6f8560'),treeline=.9,detail=.66)
bd.hills('Vizela',[(-31,.8),(-20,.7),(-8,.55),(0,.5),(3,.72),(6,.62),(9.5,.85),(13,.6),(17,.8),(21,.95),(31,.8)],d=158.,foot=CEU-.0015,haze=.33,seed=5,detail=.66,lights=(26,2.,23.))
penha = bd.hills('Penha',[(-31,1.5),(-25,1.95),(-20,1.8),(-15.6,2.2),(-12,2.5),(-9.2,2.8),(-7.4,2.92),(-6.,2.66),(-4.4,2.1),(-2.8,1.45),(-1.,.95),(1.,.55),(3.2,.2),(5.4,-.1),(9.,-.4),(31,-.5)],
                 d=132.,foot=CEU,haze=.17,woods=('2f4a35','5b7547'),canopy=.075,seed=8,detail=.86,spread=8.,lights=(14,-22.,-3.))
KP = 1/lens.scale(128.)                                            # metres out there that measure one metre in the frame


def na_penha(u, topo):
    """The point on the front of Penha that shows at (u, topo)."""
    t = min((abs(lens.see(*penha.slope(u,i/90))[1]-topo),i/90) for i in range(86))[1]
    return penha.slope(u,t)


def pinta(parts, name, haze, flood=0., sky=.05):
    """Hand something with absolute coordinates over to the painted sky."""
    bd.veil(parts,haze,flood,sky)
    ob = parts.draw('Valley • '+name,0,0,0)
    if ob:
        ob.visible_shadow = False


p = city_parts()                                                   # the round boulders of the mountain
for i in range(34):
    U = -7.4+sorte.gauss(0.,4.6) if i%4 else sorte.uniform(-21.,-1.)
    T = min(.9,abs(sorte.gauss(.1,.3)))
    for j in range(sorte.choice((1,3,4,6))):
        r = KP*sorte.choice((.05,.07,.09,.12,.15 if j else .2))*sorte.uniform(.8,1.2)
        x, d, z = penha.slope(U+sorte.gauss(0.,.3)*(j > 0),min(.95,max(0.,T+sorte.gauss(0.,.05)*(j > 0))))
        lathe(p,x,d-.4*r,[(z-.5*r,.8*r),(z-.05*r,1.02*r),(z+.42*r,.9*r),(z+.72*r,.5*r),(z+.78*r,.1*r)],('7f7a6d','706b5f','8b8577')[(i+j)%3],8,sorte.uniform(0,1),stretch=.8)
pinta(p,'Penha • penedos',.12)


def santuario(b, k):
    """The granite sanctuary on the summit: a square clock tower beside a plain nave."""
    q = Eixo(b,0,0,0,.4,k)
    m = 'd9d0bf'
    q.block(.34,.06,.12,.62,.26,.4,m)
    duas_aguas(Eixo(q,.34,.06),.62,.26,.32,.12,'9a6a52',.03,m,'9a6a52',.03)
    frieze(q,-.1,0,[(-.1,.2,.2),(.62,.18,.18),(.63,.21,.21),(.66,.21,.21),(.67,.14,.14),(.78,.13,.13),(.79,.15,.15),(.9,.01,.01)],m)
    for k_,f,span,y in lados(Eixo(q,-.1,0),.18,.18):
        quad(f,0,y-.012,.4,.07,.16,'Sombra')
        quad(f,0,y-.012,.1,.05,.1,'honey')
        quad(f,0,y+.02,.69,.05,.07,'Sombra')
    cruz(q,-.1,0,.9,.09,m)


x, d, z = penha.crest(-7.35)
b = city_parts()
santuario(b,KP*1.05)
bd.put(b,'Santuário da Penha',x,d-.5,z-.12*KP,haze=.14,flood=.6,sky=.05,paint=True)

# The cable car climbs from the town on the right to the summit on the left.
estacoes = [na_penha(u,v) for u,v in ((-2.55,CEU-.004),(-3.7,CEU-.019),(-4.9,CEU-.034),(-6.35,CEU-.0535))]
p, topos = city_parts(), []
for i,(x,d,z) in enumerate(estacoes):
    h = KP*(.3 if i in (0,3) else .46)
    p.tube((x,d-1.,z-.2),(x,d-1.,z+h),.028*KP,'e9e6de',.02*KP,n=5)
    p.block(x,d-1.,z+h,.2*KP,.04*KP,.03*KP,'e9e6de')
    topos.append((x,d-1.,z+h))
for i in (0,3):
    x, d, z = estacoes[i]
    p.block(x+(.1 if i == 0 else -.1)*KP,d-.7,z+.06*KP,.3*KP,.2*KP,.18*KP,'efe9dc')
    p.block(x+(.1 if i == 0 else -.1)*KP,d-.7,z+.165*KP,.34*KP,.24*KP,.03*KP,'a65f45')
for a,e in zip(topos,topos[1:]):
    for s in (-1,1):
        p.tube((a[0]+s*.08*KP,a[1],a[2]),(e[0]+s*.08*KP,e[1],e[2]),.011*KP,'3b4245',n=3)
    for t,s in ((.3,-1),(.75,1)):
        x, d, z = (g+t*(h-g) for g,h in zip(a,e))
        p.block(x+s*.08*KP,d,z-.13*KP,.17*KP,.12*KP,.17*KP,'d9503c' if s > 0 else 'f0ece2')
        p.block(x+s*.08*KP,d-.065*KP,z-.115*KP,.13*KP,.01*KP,.075*KP,'2f3a42')
pinta(p,'Teleférico da Penha',.1)

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Cidade')


def dentro(x, d):
    """Where the town may stand: behind the park of the castle hill."""
    return d > fim_do_parque(x)+.6


def bairro(x, d):
    """Old streets on the right, younger quarters behind the castle, farms and woods at the far edge."""
    u, r = x*lens.scale(d), vila.rng.random()
    if d > 90.:
        return 'field' if r < .36 else 'copse' if r < .66 else 'villas'
    if d > 74.:
        return 'field' if r < .14 else 'copse' if r < .3 else 'villas'
    if u > 8.6 and d < 66.:
        return 'square' if r < .05 else 'old'
    if u < -13. or u > 21.:
        return 'villas' if r < .5 else 'copse' if r < .68 else 'field' if r < .8 else 'quarter'
    return 'quarter' if r < .4 else 'villas' if r < .72 else 'park' if r < .8 else 'old'


def oliveira():
    """The collegiate church of the old town: a broad granite tower with a low pyramid beside a gabled front."""
    b = city_parts()
    m, t = 'Granito lavrado','Cantaria clara'
    q = Eixo(b,0,0,0)
    q.block(.0,2.1,.7,1.7,3.4,2.4,m)
    duas_aguas(Eixo(q,0,2.1,0,pi/2),3.4,1.7,1.9,.62,'Telha',.1,m)
    arcada(Eixo(q,0,.36),1.7,0.,2.05,.5,.86,.04,m,.35)
    arco_cego(q,0,.36,0.,.5,.92,'Porta',.1)
    arco_cego(q,0,.36,1.12,.66,.78,'cool',.1)
    q.block(0,.34,2.06,1.8,.14,.09,t)
    g = Eixo(q,-1.42,1.)
    frieze(g,0,0,[(-.6,1.24,1.24),(.2,1.24,1.24),(.24,1.14,1.14),(3.3,1.1,1.1),(3.32,1.26,1.26),(3.42,1.26,1.26),(3.42,1.12,1.12),(4.2,.05,.05)],m)
    for k,f,span,y in lados(g,1.14,1.14):
        for z in (1.15,2.2):
            f.block(0,y-.01,z,1.18,.05,.06,t)
        for u in (-.24,.24):
            arco_cego(f,u,y,2.42,.28,.62,'Sombra',.06)
        arco_cego(f,.02,y,1.4,.24,.46,'smoke',.05)
        quad(f,0,y-.01,.5,.12,.4,'Sombra')
        for u in (-.5,.5):
            lathe(f,u,y+.07,[(3.42,.07),(3.62,.05),(3.8,.01)],t,6)
    cruz(g,0,0,4.18,.34)
    cruz(q,0,.45,2.48,.3)
    p = Eixo(q,1.75,-.7)                                          # the small Gothic canopy on the square
    for i in (-1,1):
        for j in (-1,1):
            p.block(i*.32,j*.32,.42,.1,.1,.9,t)
    frieze(p,0,0,[(.86,.8,.8),(.98,.8,.8),(.98,.7,.7),(1.3,.05,.05)],t)
    return b


def consolacao():
    """The later church outside the old walls, with two tall, thin spires."""
    b = bd.church(3.9,2,wall='cream',trim='Cantaria clara',roof='redtile',cap='b9ae9d',head='needle',slim=1.,nave=.62,pointed=False,clock=False)
    return b


def fabrica(w, l, n, andares=0):
    """A textile mill: weaving sheds with a saw-tooth roof, and a taller spinning mill beside them."""
    b = city_parts()
    m, passo = 'Tijolo', w/n
    b.block(0,0,.36,w,l,.72,m)
    for i in range(n):
        a = -w/2+i*passo
        b.face([(a,-l/2,.72),(a+passo,-l/2,.72),(a+passo*.16,-l/2,1.16)],m)
        b.face([(a,-l/2,.72),(a+passo*.16,-l/2,1.16),(a+passo*.16,l/2,1.16),(a,l/2,.72)][::-1],'cool')
        b.face([(a+passo*.16,-l/2,1.16),(a+passo,-l/2,.72),(a+passo,l/2,.72),(a+passo*.16,l/2,1.16)],'Telha')
        quad(b,a+passo/2,-l/2-.012,.22,.42*passo,.32,'honey' if i%3 else 'smoke')
        b.block(a,-l/2-.015,.4,.07,.05,.8,'Cantaria')
    b.block(0,-l/2-.02,.7,w,.06,.06,'Cantaria')
    if andares:
        c, h = 2.6, .56*andares
        q = Eixo(b,-w/2-c/2-.1,0)
        q.block(0,0,h/2,c,l*.8,h,m)
        frieze(q,0,0,[(h,c+.2,l*.8+.2),(h+.06,c+.2,l*.8+.2),(h+.5,c-l*.62,.03)] if c > l*.8 else [(h,c+.2,l*.8+.2),(h+.06,c+.2,l*.8+.2),(h+.5,.03,max(.03,l*.8-c))],'Telha')
        for k,f,span,y in lados(q,c,l*.8,True):
            r = max(3,round(span/.4))
            for i in range(r):
                for j in range(andares):
                    quad(f,((i+.5)/r-.5)*span,y-.012,.14+.56*j,.62*span/r,.32,sorte.choice(('honey','cool','smoke','cool')))
            for j in range(1,andares):
                f.block(0,y-.01,.56*j,span,.04,.05,'Cantaria')
    return b


def na_cidade(parts, u, topo, turn, name, k=1., haze=None, flood=0., sink=.1, clear=.3):
    """Stand something in the town where its foot shows at (u, topo) in the frame."""
    x, d = vila.spot(u,topo)
    vila.put(parts,x,d,turn,name=name,scale=k*vila.size(d),haze=haze,flood=flood,sink=sink,clear=clear)
    return x, d


OLIVEIRA = na_cidade(oliveira(),11.4,.4615,-.42,'Nossa Senhora da Oliveira',1.2,flood=.35)
CONSOLACAO = na_cidade(consolacao(),14.3,.451,-.3,'Santos Passos',1.7,flood=.35)
def capela_branca(k):
    """A white parish church with granite corners and a small bell tower."""
    b = city_parts()
    q = Eixo(b,0,0,0)
    q.block(0,.9,.5,1.1,2.,1.4,'f3ede0')
    duas_aguas(Eixo(q,0,.9,0,pi/2),2.,1.1,1.2,.42,'b0694a',.08,'f3ede0','b0694a')
    g = Eixo(q,k*.78,.1)
    frieze(g,0,0,[(-.2,.52,.52),(1.75,.5,.5),(1.77,.6,.6),(1.84,.6,.6),(1.84,.46,.46),(2.35,.03,.03)],'e6ddcb')
    for _,f,span,y in lados(g,.5,.5):
        arco_cego(f,0,y,1.25,.2,.36,'Sombra',.03)
    arco_cego(q,0,-.1,0.,.26,.5,'Porta',.05)
    quad(q,0,-.12,.8,.2,.24,'cool')
    return b


for u,topo,turn,k in ((-7.6,.443,.3,1), (5.6,.4385,-.2,1), (-17.5,.4425,.35,-1), (10.6,.4385,-.35,-1), (20.6,.44,-.3,1)):
    na_cidade(capela_branca(k),u,topo,turn,'Igreja paroquial',1.2,flood=.3)
for u,topo,w,l,n,andares,turn,altos in ((-3.3,.4455,3.6,2.6,5,3,.3,((-4.5,.9,3.7),)), (2.6,.4445,4.2,2.8,6,3,-.2,((2.7,.4,3.9),(-4.6,.9,3.3))), (18.6,.4465,4.,2.6,6,2,-.3,((2.6,.5,3.8),(-3.6,.6,3.2))),
                                        (-14.2,.447,3.8,2.6,5,3,.3,((2.5,.4,3.7),)), (7.4,.4395,3.4,2.4,5,0,-.1,((2.2,.3,3.5),))):
    x, d = na_cidade(fabrica(w,l,n,andares),u,topo,turn,'Fábrica de fiação',1.1)
    k = 1.1*vila.size(d)
    for a,e,h in altos:
        X, D = x+k*(a*cos(turn)-e*sin(turn)), d+k*(a*sin(turn)+e*cos(turn))
        vila.put(bd.chimney(h,r=.17,tone='a8604a',bands=None,lights=False),X,D,name='Fábrica de fiação • chaminé',scale=k,sink=.15,clear=.1)
        if h > 3.6:
            bd.plume('Fábrica de fiação',X,D,vila.ground(X,D)+k*(h-.1),1.5*k,mouth=.1*k,lean=.7,wide=.14,haze=vila.air(D)+.05,paint=D > vila.paint)
vila.fill(bairro,walls=('f5efe2','efe0c3','e7d3b0','ece7dc','dcc3a6','c9c1b2','e9cbb4'),roofs=('b8764f','a56642','c48c5e','976343','ae6d47'),
          old=('hip','gable','hip'),roof=('hip','gable','hip'),rise=.28,where=dentro,fit=True,drape=True,apron=.4,lamps=4,lit=.32,glow=1.4,slabs=(4,5,6),leafy=1.2)
vila.stats()

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Casas')
rebocos = ('Cal','Cal','Cal','Reboco creme','Reboco creme','Reboco amarelo','Reboco rosa','Reboco azul')
telhas = ('Telha','Telha','Telha nova','Telha velha','Telha velha')
for name,tone in (('Madeira grená','8a3b30'), ('Madeira verde','3f6a52'), ('Madeira branca','f1ece0'), ('Madeira azul','4c6f86')):
    surface(name,tone,.6)


def moldura(f, u, y, z, w, h, k, out, m='Cantaria clara'):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def guilhotina(f, u, y, z, w, h, *, trim='Cantaria clara', nivel=2, vidro=None):
    """A sash window in the wall v = y. The bars keep clear of the quarter points of the glass."""
    vidro = vidro or sorte.choice(vidros)
    if nivel < 2:
        quad(f,u,y-.012,z-.04,w+.1,h+.09,trim)
        quad(f,u,y-.02,z,w,h,vidro)
        if nivel:
            quad(f,u+.012,y-.026,z,.02,h,'Caixilho')
            quad(f,u,y-.027,z+.54*h,w,.022,'Caixilho')
        return
    moldura(f,u,y,z,w,h,.06,.04,trim)
    quad(f,u,y-.008,z,w,h,vidro)
    for a in (-w/2+.014,.012,w/2-.014):
        quad(f,u+a,y-.016,z,.022,h,'Caixilho')
    for a in (.012,.35*h,.54*h,.7*h,h-.012):
        quad(f,u,y-.018,z+a-.01,w,.024 if a == .54*h else .016,'Caixilho')
    f.block(u,y-.05,z-.08,w+.18,.1,.045,trim)


def grade(f, u, y, z, w, h=.32, gap=.11, m='Madeira grená'):
    """A wooden railing in the plane v = y."""
    f.block(u,y,z+h,w,.05,.035,m)
    f.block(u,y,z+.03,w,.035,.03,m)
    n = max(3,round(w/gap))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.03),y-.003,z,.032,h,m)


def casa_minhota(q, w, l, n, *, h=.78, reboco=None, telha=None, varanda=None, loja=None, nivel=2, fundo=1.1, pinta=None, luz=.3):
    """A house of the old streets: granite below, limewash above, a wooden balcony under deep eaves."""
    reboco, telha = reboco or sorte.choice(rebocos), telha or sorte.choice(telhas)
    pinta = pinta or sorte.choice(('Madeira grená','Madeira grená','Madeira verde','Madeira branca','Madeira azul'))
    varanda = sorte.random() < .72 if varanda is None else varanda
    loja = sorte.random() < .4 if loja is None else loja
    H = n*h+.1
    q.block(0,0,(h-fundo)/2,w,l,h+fundo,'Granito lavrado')
    q.block(0,0,(h+H)/2-.03,w-.03,l-.03,H-h+.06,reboco)
    for k,f,span,y in lados(q,w,l):
        f.block(0,y+.0,h+.01,span+.05,.07,.08,'Cantaria clara')
        for e in (-1,1):
            f.block(e*(span/2-.055),y+.012,(h+H)/2,.12,.05,H-h-.03,'Cantaria clara')
        f.block(0,y-.01,H-.05,span+.08,.1,.1,'Cantaria clara' if k else pinta)
        m = max(1,int((span-.24)/.74))
        porta = sorte.randrange(m) if k == 0 else -1
        for i in range(n):
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(span-.24), i*h
                glas = sorte.choice(('honey','curtain','amber','honey')) if sorte.random() < luz else sorte.choice(('cool','smoke','cool','smoke','curtain'))
                if i == 0:
                    if k and j%2:
                        continue
                    if j == porta or (loja and k == 0):
                        if loja and j != porta:
                            moldura(f,u,y,.03,.48,.56,.05,.03)
                            quad(f,u,y-.008,.03,.48,.56,'honey')
                            quad(f,u,y-.014,.5,.48,.09,pinta)
                        else:
                            moldura(f,u,y,-.02,.36,.66,.055,.035)
                            quad(f,u,y-.008,-.02,.36,.66,sorte.choice(('Porta','Porta verde','Porta grená')))
                    else:
                        guilhotina(f,u,y,.2,.28,.36,nivel=min(nivel,1),vidro=glas)
                elif varanda and k == 0 and i == n-1:
                    moldura(f,u,y+.015,z+.05,.36,.58,.045,.03,pinta)
                    quad(f,u,y+.007,z+.05,.36,.58,glas)
                    quad(f,u,y+.001,z+.05,.36,.16,pinta)
                    quad(f,u+.012,y-.001,z+.05,.03,.58,pinta)
                else:
                    guilhotina(f,u,y+.015,z+.2,.3,.42,nivel=nivel,vidro=glas)
        if varanda and k == 0:
            z = (n-1)*h+.03
            f.block(0,y-.19,z,span+.04,.4,.05,pinta)
            for i in range(max(2,round(span/.5))+1):
                f.block((i/max(2,round(span/.5))-.5)*(span-.12),y-.13,z-.06,.06,.26,.07,'Madeira')
            grade(f,0,y-.36,z+.02,span,.3,.1 if nivel > 1 else .16,pinta)
            for s in (-1,1):
                f.block(s*(span/2-.01),y-.36,z+.36,.05,.05,.72,pinta)
                grade(Eixo(f,s*(span/2-.01),y-.18,0,pi/2),0,0,z+.02,.32,.3,.1,pinta)
    a, b_ = w+2*.05, l+(.3 if varanda else 0.)
    g = Eixo(q,0,-.15 if varanda else 0.)
    alto = .3*min(a,b_)
    quatro_aguas(g,a,b_,H+.02,alto,telha,.2,passo=.8)
    if sorte.random() < .7:
        u, v = sorte.uniform(-.24,.24)*w, .12*l
        q.block(u,v,H+.55*alto+.2,.26,.22,.9*alto+.3,'Cal')
        q.block(u,v,H+alto+.32,.32,.28,.05,telha)
    return H


def ergue(x, d, turn, w=2.3, l=2.2, n=3, k=1., **estilo):
    """Stand a house on the hill, if its plot is free."""
    if not livre.fits(x,d,k*w+.3,k*l+.3,turn):
        return False
    livre.reserve(x,d,k*w+.12,k*l+.12,turn,fixed=True)
    b = city_parts()
    c, s = cos(turn), sin(turn)
    casa_minhota(Eixo(b,x,d,chao(x+k*l/2*s,d-k*l/2*c)+.03,turn,k),w,l,n,**estilo)
    b.draw('Casario',0,0,0)
    return True


CASAS = []
for x0,d0,turn,seq in (
        (14.2,7.3,-.12,((2.2,3),(2.6,2),(2.1,3),(2.4,3),(2.,2),(2.6,3))),                 # along the lane on the right
        (12.7,12.6,.2,((2.2,2),(2.4,3),(2.,3),(2.5,2),(2.3,3),(2.2,3),(2.4,2))),
        (14.4,17.2,.1,((2.4,3),(2.,3),(2.4,2),(2.2,3),(2.3,3),(2.4,3))),
        (-14.6,11.4,-.16,((2.4,2),(2.2,2),(2.5,3),(2.1,2),(2.3,3))),                       # and beyond the wood on the left
        (-13.2,16.2,-.1,((2.3,3),(2.4,2),(2.2,3),(2.3,2),(2.5,3),(2.1,3)))):
    lado, u = (1 if x0 > 0 else -1), 0.
    for w,n in seq:
        t = turn+sorte.uniform(-.05,.05)
        u += w/2
        x, d = x0+lado*u*cos(turn), d0+lado*u*sin(turn)
        u += w/2+sorte.choice((.0,.05,.5))
        if abs(x) < lens.reach(d)+3.:
            CASAS.append(ergue(x,d,t,w,sorte.uniform(2.,2.4),n,nivel=2 if d < 13. else 1))
print('CASAS',sum(CASAS),'of',len(CASAS),flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Quinta')


def muro_de_socalco(name, fn, fora=.14, t=.17):
    """A dry-stone wall that holds the upper ground of a terrace. It stands open where a path passes."""
    b, runs, run = city_parts(), [], []
    for x in np.arange(-33.,33.01,.25).tolist():
        d = float(fn(x))
        if da_via(x,d) < .2 or abs(x) > lens.reach(d)+2.5:
            if len(run) > 2:
                runs.append(run)
            run = []
        else:
            run.append((x,d))
    if len(run) > 2:
        runs.append(run)
    for run in runs:
        rows = []
        for i,(x,d) in enumerate(run):
            a, e = run[max(0,i-1)], run[min(len(run)-1,i+1)]
            h = atan2(e[1]-a[1],e[0]-a[0])
            cima = chao(*ao_lado(x,d,h,.45))+fora+.03*sin(2.3*x)+.02*sin(5.1*x)
            baixo = min(chao(*ao_lado(x,d,h,-.45)),chao(x,d))-.3
            rows.append([(*ao_lado(x,d,h,o),z) for o,z in ((-t-.03,baixo),(-t,cima),(t,cima),(t,cima-.5))])
        for p,q in zip(rows,rows[1:]):
            for i in range(3):
                b.face([p[i],q[i],q[i+1],p[i+1]],'Muro')
        for i,(x,d,h) in enumerate(passos(run,.37)):
            z = chao(*ao_lado(x,d,h,.45))+fora+.03*sin(2.3*x)+.02*sin(5.1*x)
            Eixo(b,x,d,z,h+sorte.uniform(-.12,.12)).block(0,0,sorte.uniform(.0,.03),sorte.uniform(.28,.4),sorte.uniform(.34,.42),sorte.uniform(.09,.15),'Cantaria' if i%3 else 'Granito lavrado')
        for i,(x,d) in ((0,run[0]),(1,run[-1])):
            if abs(x) < 20.:                                      # a post on both sides of the opening
                z = chao(x,d)
                Eixo(b,x,d,z,.1).block(0,0,.36,.4,.44,1.4,'Granito lavrado')
                Eixo(b,x,d,z,.1).block(0,0,1.09,.48,.52,.09,'Cantaria')
    b.draw(name,0,0,0)


muro_de_socalco('Socalcos',muro_alto)
muro_de_socalco('Socalcos',muro_baixo)
fumo = []


def quinta(q):
    """The farmhouse: granite, an outside stair to a wooden veranda, stores and stable below."""
    W, L, H, m = 4.3, 2.9, 2.2, 'Granito lavrado'
    for k,f,span,y in lados(q,W,L):
        if k == 0:
            vaos = [(-1.62,-.02,.56,.8,'Porta grená'),(-.62,-.02,.56,.8,'Porta grená'),(1.5,.3,.34,.3,'Sombra'),
                    (-1.6,1.28,.38,.52,'cool'),(-.62,1.28,.38,.52,'honey'),(.62,1.06,.42,.82,'Porta verde'),(1.56,1.3,.36,.5,'honey')]
        else:
            vaos = [(-.7,1.3,.36,.5,'cool'),(.6,1.3,.36,.5,'curtain'),(0.,.3,.34,.3,'Sombra')]
        parede(f,-span/2,span/2,-1.2,H,vaos,m,y,.1)
        for u,z,w,h,v in vaos:
            f.block(u,y-.02,z+h+.04,w+.22,.08,.1,'Cantaria')
            if z > .2:
                f.block(u,y-.03,z-.03,w+.16,.1,.06,'Cantaria')
            if v in ('cool','honey','curtain'):
                quad(f,u+.012,y+.09,z,.024,h,'Caixilho')
                for t in (.35,.68):
                    quad(f,u,y+.088,z+t*h,w,.02,'Caixilho')
                if k == 0:
                    for s in (-1,1):
                        f.block(u+s*(w/2+.1),y-.02,z+h/2,.17,.03,h,'Madeira verde')
            elif v == 'Porta grená':
                quad(f,u+.02,y+.09,z,.02,h,'Sombra')
        for e in (-1,1):
            for i in range(9):
                f.block(e*(span/2-(.14 if i%2 else .1)),y-.006,.24*i+.12-.02,.28 if i%2 else .2,.05,.2,'Cantaria')
        f.block(0,y-.02,H-.05,span+.06,.1,.1,'Cantaria')
    quatro_aguas(q,W,L,H,.98,'Telha velha',.2,passo=.8)
    f = Eixo(q,1.1,-L/2)                                          # the veranda
    f.block(0,-.42,.98,2.3,.86,.08,'Cantaria')
    for u in (-1.04,0.,1.04):
        f.block(u,-.74,.1,.16,.16,1.72,'Cantaria')
        f.block(u,-.78,1.62,.08,.08,1.2,'Madeira')
    grade(f,0,-.8,1.02,2.2,.42,.12,'Madeira')
    grade(Eixo(f,1.12,-.42,0,pi/2),0,0,1.02,.74,.42,.12,'Madeira')
    f.block(0,-.78,2.2,2.36,.1,.1,'Madeira')
    f.face([(-1.3,-1.02,2.12),(1.3,-1.02,2.12),(1.3,.0,2.44),(-1.3,.0,2.44)],'Telha velha')
    f.face([(-1.3,-1.02,2.06),(-1.3,0.,2.38),(1.3,0.,2.38),(1.3,-1.02,2.06)],'Madeira')
    f.face([(-1.3,-1.02,2.06),(1.3,-1.02,2.06),(1.3,-1.02,2.12),(-1.3,-1.02,2.12)],'Telha clara')
    for i in range(6):
        f.block(-1.26-.21*i,-.44,.92-.165*i-.7,.21,.72,1.4,'Cantaria')
    q.block(-.9,.35,2.95,.52,.44,.95,'Cal')
    q.block(-.9,.35,3.46,.62,.54,.07,'Telha velha')
    for s in (-1,1):
        q.block(-.9+s*.2,.35,3.56,.09,.4,.16,'Cal')
    q.block(-.9,.35,3.67,.6,.52,.06,'Telha velha')
    fumo.append(q.ponto(-.9,.35,3.6))
    for u,v,k in ((-2.05,-1.75,1.),(-1.7,-1.95,.8),(2.35,-2.2,.9)):   # pots with flowers beside the doors
        lathe(q,u,v,[(-.1,.1*k),(.16*k,.15*k),(.2*k,.13*k)],'Tijolo',8)


def espigueiro(q, l=3.):
    """A granary for maize. Round stones on the legs keep the mice out."""
    for u in (-.44*l,-.02,.44*l):
        for v in (-.24,.24):
            lathe(q,u,v,[(-.5,.12),(.62,.085)],'Cantaria',6,.3)
            lathe(q,u,v,[(.6,.13),(.66,.22),(.7,.22),(.74,.1)],'Cantaria',10)
    for v in (-.26,.26):
        q.block(0,v,.8,l+.1,.16,.13,'Cantaria')
    q.block(0,0,.9,l+.06,.8,.07,'Cantaria')
    q.block(0,0,1.3,l-.16,.5,.74,'Sombra quente')
    for u in (-.5,-.17,.17,.5):
        for v in (-.3,.3):
            q.block(u*(l-.1),v,1.3,.1,.09,.76,'Cantaria')
    for k,f,span,y in lados(q,l-.1,.6):
        if k%2:
            f.block(0,y+.02,1.3,.56,.07,.76,'Cantaria clara')
            quad(f,0,y-.02,.98,.26,.58,'Porta grená')
            continue
        n = round(span/.085)
        for i in range(n):
            f.block((i+.5)*span/n-span/2,y+.02,1.3,.05,.03,.74,'Madeira clara')
        for z in (1.12,1.48):
            f.block(0,y+.045,z,span,.02,.04,'Madeira')
    q.block(0,0,1.7,l+.08,.76,.07,'Cantaria')
    duas_aguas(q,l+.02,.72,1.76,.36,'Telha velha',.13,'Cantaria clara')
    for s in (-1,1):
        cruz(q,s*(l/2+.02),0,2.1,.34)


def palheiro(q, h=1.3):
    """A haystack round its pole."""
    lathe(q,0,0,[(-.3,.4),(0.,.46),(.35*h,.52),(.62*h,.4),(.9*h,.13),(h,.03)],'Palha',12)
    q.vertical(0,0,h-.1,h+.24,.025,'Madeira',n=5)


def carro_de_bois(q):
    """The ox-cart with its two solid wheels."""
    q.block(0,0,.42,1.5,.66,.06,'Madeira clara')
    q.tube((-.7,0,.4),(-2.1,0,.3),.04,'Madeira',.03,n=5)
    q.block(-2.05,0,.36,.08,.9,.08,'Madeira')
    for s in (-1,1):
        for r,m,o in ((.36,'Madeira',.05),(.1,'Madeira clara',.075)):
            n, g = 14, []
            for v in (.4,.4+o):
                g.append([(.1+r*cos(tau*i/n),s*v,.34+r*sin(tau*i/n)) for i in range(n)])
            for i in range(n):
                k = [g[0][i],g[0][(i+1)%n],g[1][(i+1)%n],g[1][i]]
                q.face(k if s < 0 else k[::-1],m)
            q.face(g[1] if s < 0 else g[1][::-1],m)
        for i in range(6):
            q.tube((-.66+.26*i,s*.31,.44),(-.66+.26*i,s*.35,.86),.018,'Madeira',n=4)
    for u,v,z,r in ((-.35,0,.5,.3),(.15,.05,.52,.34),(.55,-.03,.48,.27)):
        lathe(q,u,v,[(z-.06,r),(z+.16,r*.95),(z+.3,r*.55),(z+.36,.04)],'Palha',9)


def estendal(q, w=1.9):
    """Washing on a line between two posts."""
    for s in (-1,1):
        q.tube((s*w/2,0,-.2),(s*w/2,0,1.05),.025,'Madeira',n=5)
    q.tube((-w/2,0,1.),(w/2,0,1.),.008,'Ferro',n=3)
    u = -w/2+.1
    for tone,a,h in (('f6f2ea',.34,.46),('c9544a',.2,.3),('f3ead8',.38,.42),('6f93b0',.24,.34),('f6f2ea',.22,.5)):
        for y,flip in ((-.006,False),(.006,True)):
            k = [(u,y,1.-h),(u+a,y+.03,1.-h),(u+a,y,1.),(u,y,1.)]
            q.face(k[::-1] if flip else k,tone)
        u += a+.05


b = city_parts()
quinta(Eixo(b,*CASA[:2],chao(CASA[0],CASA[1]-1.6)+.02,CASA[2]))
b.draw('Casa da quinta',0,0,0)
livre.reserve(*CASA[:2],4.9,3.3,CASA[2],fixed=True)
livre.reserve(CASA[0]+.6,CASA[1]-2.3,4.6,1.6,CASA[2],fixed=True)
b = city_parts()
espigueiro(Eixo(b,*ESPIGUEIRO[:2],chao(*ESPIGUEIRO[:2])+.02,ESPIGUEIRO[2]))
b.draw('Espigueiro',0,0,0)
livre.reserve(*ESPIGUEIRO[:2],3.5,1.2,ESPIGUEIRO[2],fixed=True)
b = city_parts()
for x,d,h in ((-8.75,-32.9,1.45),(-7.75,-32.45,1.2)):
    palheiro(Eixo(b,x,d,chao(x,d)),h)
    livre.reserve(x,d,1.2,1.2,fixed=True)
for x,d,t,fn in ((-2.5,-37.2,.5,carro_de_bois), (-9.1,-36.4,-.3,estendal)):
    fn(Eixo(b,x,d,chao(x,d),t))
    livre.reserve(x,d,2.6,1.2,t,fixed=True)
b.draw('Eira',0,0,0)
for x,d,z in fumo:
    bd.plume('Casa da quinta',x,d,z,1.9,mouth=.09,lean=.5,wide=.15,haze=.03,paint=False)

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Arvoredo')
TONS = ('46632f','5f8238','7c9f48','9aba5c','b9cc72',      # 0-4 oaks and limes
        '6e8358','8fa474','aebd92','cbd3b0',                # 5-8 olives
        '2c4a31','3f6a3a','5a8646',                         # 9-11 oranges, laurels, cypresses
        '8a9a3c','a9a94a','c7b85a',                         # 12-14 oaks that turn
        'e9782f','f4b53f')                                  # 15-16 fruit
folha = Batch([foliage('Folha '+h,h) for h in TONS]
              +[foliage('Copa '+h,h,(k,(8.,8.,8.),.05)) for h,k in (('486a34','2f4a24'),('667a50','46583a'),('2f5232','1f3a24'),('6c7c34','4a5826'))])
GEMA = {'carvalho':((0,1,2,2,3),17), 'castanheiro':((1,2,3,3,4),17), 'oliveira':((5,6,7,6,8),18), 'laranjeira':((9,10,11,11,11),19), 'roble':((1,12,13,2,14),20)}
ramos, vento, plantadas = city_parts(), Random(77), []


def tufo(p, w, h, tones, n, leaf=1.):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vento.uniform(-.4,.4), vento.uniform(-.8,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*vento.uniform(.2,.32)
        folha.face([base,mid-t,tip,mid+t],vento.choice(tones[1:] if u > .1 else tones[:2]))
        for _ in range(2):
            q = p.lerp(tip,vento.uniform(.35,1.05))
            e = q+(out*.3+side*vento.choice((-.42,.42))+up*vento.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*vento.uniform(.14,.21)
            m = q.lerp(e,.3)
            folha.face([m-s,e,m+s],vento.choice(tones[1:] if u > -.1 else tones[:2]))


def miolo(x, d, z, w, h, tone, n=7):
    """The dark inside of a crown."""
    rows, turn = [], vento.uniform(0.,1.)
    for t in (-.95,-.4,.3,.93):
        row = []
        for j in range(n):
            q, a = vento.uniform(.8,1.16)*w*sqrt(1-t*t), 2*pi*(j+turn)/n
            row.append(xyz(x+q*cos(a),d+q*sin(a),z+h*t*vento.uniform(.9,1.1)))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            folha.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tone)
    folha.face(rows[-1],tone)


def arvore(x, d, h, kind, n):
    """One tree. Its kind decides about trunk, outline and colour, n about its detail."""
    z = chao(x,d)
    tones, core = GEMA[kind]
    span = TreeSpan(x,d,z,folha,ramos)
    if kind == 'oliveira':
        # Old olives: a short, thick, divided trunk and several separate tufts of grey-green leaves.
        k = 3 if n > 1 else 2
        ramos.tube((x,d,z-.15),(x+.02*h,d,z+.2*h),.075*h,'Tronco',.055*h,7)
        for i in range(k):
            a = tau*i/k+vento.uniform(-.4,.4)
            e = x+.26*h*cos(a), d+.2*h*sin(a), z+h*vento.uniform(.5,.6)
            ramos.tube((x+.02*h,d,z+.16*h),e,.045*h,'Tronco',.018*h,5)
            miolo(*e[:2],e[2]+.12*h,.17*h,.15*h,core,6)
            for j in range((5,8,13,17)[n]):
                t = (j+.5)/(5,8,13,17)[n]
                w = .25*h*sin(pi*(.22+.7*t))
                p = xyz(e[0]+w*cos(2.4*j),e[1]+w*sin(2.4*j),e[2]-.08*h+.42*h*t)
                tufo(p,(.15,.15,.15,.135)[n]*h,(.13,.13,.13,.12)[n]*h,tones,(6,8,9,11)[n],.8)
    else:
        low = {'laranjeira':.28}.get(kind,.27)
        m, folhas = ((8,7),(15,9),(25,11),(44,12))[n]
        ramos.tube((x,d,z-.2),(x,d,z+(low+.2)*h),.034*h,'Tronco',.016*h,6)
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+vento.uniform(-.2,.2)
            w = h*.34*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
            c = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.86-low)*t))
            k = h*vento.uniform(.16,.21)*(15/m)**(.34 if m > 15 else .42)
            if n > 1 and j%6 == 0:
                ramos.tube((x,d,z+(low+.02+.1*t)*h),(x+.8*w*cos(a),d+.8*w*sin(a),z+h*(low+.02+(.84-low)*t)),.014*h,'Tronco',.005*h,4)
            tufo(c,k,k,tones,folhas,(.86,.84,.78,.72)[n])
            if kind == 'laranjeira' and j%2:
                e = c+xyz(cos(a),sin(a),.2)*k*.8
                folha.face([e-up*.035,e+xyz(.035,-.02,0),e+up*.035,e-xyz(.035,-.02,0)],15+j%4//3)
        miolo(x,d,z+h*(.5*low+.46),.2*h,(.4-.5*low)*h,core)
    span.finish()


def planta(x, d, h, kind='carvalho', folga=None, n=None):
    """Note a tree. It is dropped where something stands already."""
    r = .2*h if folga is None else folga
    if r and (not livre.fits(x,d,2*r,2*r) or da_via(x,d) < .12):
        return False
    plantadas.append((d,x,h,kind,n if n is not None else 3 if d < 1. and abs(x) < 11. else 2 if d < 2. else 1))
    livre.reserve(x,d,1.4*r,1.4*r,fixed=True)
    return True


for x,d,h,kind in (
        (-9.6,-3.6,3.6,'carvalho'), (-9.7,1.6,3.3,'carvalho'), (-12.9,-5.4,3.4,'castanheiro'), (-13.6,1.4,3.8,'carvalho'), (-15.4,-2.2,3.6,'roble'),
        (7.6,-2.6,2.5,'roble'), (11.9,-3.4,3.4,'carvalho'), (13.4,.2,3.3,'castanheiro'), (15.2,-5.2,3.5,'carvalho'), (11.7,6.,2.7,'carvalho'), (4.6,12.9,2.3,'carvalho'),
        (-6.9,-12.6,2.3,'oliveira'), (-4.4,-14.4,2.1,'oliveira'), (-10.9,-11.2,2.4,'oliveira'), (1.,-13.1,1.9,'oliveira'), (7.7,-12.6,2.2,'oliveira'), (10.1,-17.4,2.3,'oliveira'), (-1.7,-17.4,2.2,'oliveira'),
        (12.2,-14.4,2.4,'oliveira'), (-12.8,-16.6,2.4,'oliveira'), (7.4,-17.8,2.,'oliveira'),
        (-17.2,-21.9,3.5,'carvalho'), (12.6,-26.6,2.4,'oliveira'), (11.4,-22.2,2.2,'oliveira'), (-10.9,-29.6,2.,'laranjeira'),
        (-10.6,-34.6,2.,'laranjeira'), (-8.4,-38.6,1.9,'laranjeira'), (-13.3,-34.2,2.1,'laranjeira'), (-16.1,-34.7,2.2,'castanheiro'), (-19.,-34.1,2.1,'laranjeira'),
        (-11.9,-37.7,2.,'laranjeira'), (-14.8,-37.9,2.1,'laranjeira'), (-17.7,-37.5,2.,'laranjeira'), (-12.6,-41.3,2.,'laranjeira'), (-15.7,-41.5,2.1,'laranjeira'), (-18.6,-41.,2.,'laranjeira'), (9.9,-41.6,1.9,'laranjeira'), (2.55,-33.6,1.7,'laranjeira'), (-2.85,-32.6,1.5,'laranjeira'), (-7.9,-7.1,3.1,'carvalho'),
        (3.2,14.6,2.4,'roble'), (-8.5,14.6,2.5,'castanheiro'), (-10.7,15.2,2.7,'carvalho'), (-7.4,12.2,2.2,'roble'), (-12.6,14.4,2.6,'castanheiro'), (11.9,10.4,2.6,'castanheiro'), (10.9,20.4,2.5,'carvalho'), (3.4,20.4,2.3,'carvalho')):
    if not planta(x,d,h,kind,.16*h):
        print('SEM LUGAR',x,d,kind,flush=True)
for _ in range(900):                                              # woods on both sides of the hill
    x, d = sorte.uniform(-30.,30.), sorte.uniform(-18.6,18.)
    if abs(x) > lens.reach(d)+2. or d > fim_do_parque(x)-1.2:
        continue
    esquerda = -29. < x < -11.5-.12*max(0.,-d) and d < 9.6
    direita = 13.4+.16*max(0.,-d) < x and d < 1.6
    if (esquerda or direita) and ruido(.16*x,.16*d,31)+.16 > sorte.random()*.7:
        planta(x,d,sorte.uniform(2.9,4.),sorte.choice(('carvalho','carvalho','roble','castanheiro')),n=2 if d < -1. else 1)
for _ in range(260):                                              # olive groves and scattered trees on the meadow at the edges
    x, d = sorte.uniform(-27.,27.), sorte.uniform(-30.,-20.6)
    if (x > 11.5 or x < -16.4) and abs(x) < lens.reach(d)+2. and ruido(.2*x,.2*d,33) > -.02:
        planta(x,d,sorte.uniform(1.9,2.5),'oliveira' if x > 0 else sorte.choice(('oliveira','laranjeira')),n=1)
for d,x,h,kind,n in sorted(plantadas,reverse=True):
    arvore(x,d,h,kind,n)
ramos.draw('Crown clusters • branches',0,0,0)
ob = folha.flush('Crown clusters')
ob['breeze'] = .3
print('ARVORES',len(plantadas),flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Vinha, rebanho e gente')
VIDEIRA = ('5f8a36','7ea33f','9dbd52','c3cc66','b8803f')
vinha = Batch([foliage('Vinha '+h,h) for h in VIDEIRA])


def ramada(b, x0, d0, w, l, turn, alto=1.22):
    """Vines on a pergola: granite posts, chestnut poles, a roof of leaves with grapes below it."""
    n, m, c, s = round(w/1.45), round(l/1.6), cos(turn), sin(turn)
    def at(u, v):
        return x0+c*u-s*v, d0+s*u+c*v
    def topo(u, v):
        return chao(*at(u,v))+alto
    for i in range(n+1):
        for j in range(m+1):
            u, v = (i/n-.5)*w, (j/m-.5)*l
            x, d = at(u,v)
            Eixo(b,x,d,chao(x,d),turn+sorte.uniform(-.06,.06)).block(0,0,alto/2-.15,.14,.13,alto+.3,'Cantaria')
            if i < n:
                b.tube((*at(u,v),topo(u,v)+.03),(*at(u+w/n,v),topo(u+w/n,v)+.03),.028,'Madeira',n=4)
            if j < m:
                b.tube((*at(u,v),topo(u,v)+.075),(*at(u,v+l/m),topo(u,v+l/m)+.075),.024,'Madeira',n=4)
            if (i+j)%2 == 0:
                e = at(u+.16,v+.1)
                b.tube((*e,chao(*e)-.1),(*at(u+.1,v+.04),topo(u,v)+.05),.035,'Tronco',.022,n=5)
    for _ in range(int(w*l*62)):
        u, v = vento.uniform(-.53,.53)*w, vento.uniform(-.53,.53)*l
        if ruido(1.1*u+x0,1.1*v,41) > .2:
            continue
        a, g = vento.uniform(0,tau), vento.uniform(-.45,.45)
        r = vento.uniform(.1,.19)
        p = xyz(*at(u,v),topo(u,v)+.1+vento.uniform(-.08,.17))
        out, side = xyz(cos(a),sin(a),g)*r, xyz(-sin(a),cos(a),vento.uniform(-.4,.4))*r*.62
        vinha.face([p-out,p-out*.1+side,p+out,p-out*.1-side],vento.choice((0,0,1,1,1,2,2,2,3,4 if g > .3 else 2)))
    for k in range(int(9*(w+l))):                                # shoots and grapes that hang over the edges
        t = vento.uniform(-.5,.5)
        u, v = ((t*w,-.52*l),(-.52*w,t*l),(.52*w,t*l),(t*w,-.52*l))[k%4]
        for j in range(vento.randint(1,4)):
            p, a, r = xyz(*at(u,v),topo(u,v)+.08-.13*j), vento.uniform(0,tau), vento.uniform(.08,.13)
            out, side = xyz(.5*cos(a),.5*sin(a),-.8)*r, xyz(-sin(a),cos(a),0)*r*.6
            vinha.face([p-out,p+side,p+out,p-side],vento.choice((0,1,1,2)))
    for _ in range(int(3.2*w*l)):
        u, v = vento.uniform(-.49,.49)*w, vento.uniform(-.5,.1)*l
        x, d = at(u,v)
        z = topo(u,v)
        lathe(b,x,d,[(z-.2,.008),(z-.15,.035),(z-.07,.055),(z,.03)],'Uva' if vento.random() < .7 else 'Uva branca',6)
    livre.reserve(x0,d0,w+.4,l+.4,turn,fixed=True)


surface('Uva','4b2f55',.45)
surface('Uva branca','a9b75a',.45)
RAMADAS = (6.4,-34.9,5.8,4.5,.04), (7.4,-26.2,4.6,4.9,.3)
b = city_parts()
for r in RAMADAS:
    ramada(b,*r)
b.draw('Ramadas',0,0,0)
ob = vinha.flush('Crown clusters • vinha')
ob['breeze'] = .2


def ovelha(q, negra=False, pasta=True):
    """A sheep, white or brown, that grazes or looks up."""
    la = 'Lã escura' if negra else 'Lã'
    for u,r,z in ((0.,.2,0.),(-.12,.15,.012),(.1,.14,.016)):
        lathe(q,u,0,[(.13+z,.2*r),(.16+z,.7*r),(.23+z,r),(.31+z,.97*r),(.38+z,.68*r),(.41+z,.15*r)],la,10,.3*u,stretch=.68 if u == 0 else .84)
    e = (.3,.0,.17) if pasta else (.27,.02,.46)
    q.tube((.13,0,.33),e,.075,la,.05,n=7)
    f = (.38,.0,.05) if pasta else (.38,.03,.41)
    q.tube(e,f,.052,'Focinho',.03,n=6)
    for s in (-1,1):
        q.tube((e[0],e[1]+s*.03,e[2]+.02),(e[0]-.02,e[1]+s*.1,e[2]+.01),.02,'Focinho',.008,n=4)
        for u in (-.13,.12):
            q.tube((u,s*.07,.2),(u,s*.07,-.02),.02,'Focinho',.016,n=5)
    q.tube((-.2,0,.31),(-.24,0,.2),.025,la,.015,n=5)


REBANHO = ((-6.9,-22.6,.3,0,1), (-5.7,-23.5,2.7,0,1), (-4.6,-22.4,.1,0,0), (-7.6,-24.4,-.4,0,1), (-3.3,-23.9,.6,1,1), (-5.1,-25.1,3.3,0,1), (-2.4,-25.2,-.2,0,1), (-6.4,-26.2,.9,0,1), (-3.9,-26.7,2.3,0,0),
           (-1.7,-22.8,3.,0,1), (-8.6,-26.6,.2,0,1), (-1.2,-26.9,.5,0,1))
b = city_parts()
for x,d,t,negra,pasta in REBANHO:
    ovelha(Eixo(b,x,d,chao(x,d),t,1.16),negra,pasta)
    livre.reserve(x,d,.6,.6,fixed=True)
for x,d,t in ((-8.9,-22.9,-.5),):                                 # the shepherd's dog
    q = Eixo(b,x,d,chao(x,d),t)
    q.tube((-.13,0,.17),(.12,0,.19),.055,'Lã escura',.06,n=6)
    q.tube((.12,0,.2),(.2,0,.29),.045,'Lã',.045,n=6)
    q.tube((.18,0,.29),(.29,0,.27),.045,'Lã escura',.022,n=6)
    q.tube((-.13,0,.19),(-.25,0,.28),.018,'Lã escura',.01,n=4)
    for u in (-.1,.1):
        for s in (-1,1):
            q.tube((u,s*.035,.16),(u,s*.035,-.01),.016,'Lã',n=4)
b.draw('Rebanho',0,0,0)


def barrosa(q, pasta=True):
    """Red-brown cattle of the north with long, curved horns."""
    m = 'Pelo'
    for u,r,z in ((0.,.44,0.),(-.27,.27,.015),(.26,.27,.03)):
        lathe(q,u,0,[(.36+z,.25*r),(.4+z,.72*r),(.52+z,r),(.66+z,r),(.78+z,.74*r),(.82+z,.2*r)],m,10,.3*u,stretch=.52 if u == 0 else .8)
    n, c = ((.66,0.,.5),(.86,0.,.2)) if pasta else ((.66,0.,.86),(.92,0.,.76))
    q.tube((.38,0,.7),n,.15,m,.11,n=7)
    q.tube(n,c,.105,m,.06,n=7)
    q.tube(c,(c[0]+.05,0,c[2]-.05),.062,'Lã',.05,n=6)
    for s in (-1,1):
        p = [(n[0]+.02,s*.05,n[2]+.08),(n[0]+.08,s*.24,n[2]+.1),(n[0]+.16,s*.36,n[2]+.24),(n[0]+.14,s*.4,n[2]+.42)]
        for a,e,r in zip(p,p[1:],(.032,.026,.017)):
            q.tube(a,e,r,'Chifre',r*.72,n=5)
        q.tube((n[0]-.02,s*.08,n[2]+.04),(n[0]-.06,s*.2,n[2]),.035,m,.015,n=4)
        for u in (-.32,.3):
            q.tube((u,s*.13,.5),(u,s*.13,-.02),.05,m,.032,n=6)
    q.tube((-.42,0,.72),(-.48,0,.3),.02,m,.03,n=4)


surface('Pelo','8f6040',.85,texture=('6b4229',(6.,6.,6.),.012))
surface('Chifre','e6dcc2',.5)
b = city_parts()
for x,d,t,pasta in ((-12.4,-22.3,.3,1), (-14.5,-23.8,2.8,1), (-11.9,-25.5,.1,0), (-15.2,-26.9,.5,1), (-12.9,-28.2,3.3,1)):
    if livre.fits(x,d,1.,.7):
        barrosa(Eixo(b,x,d,chao(x,d),t,.92),pasta)
        livre.reserve(x,d,1.4,.9,fixed=True)
    else:
        print('SEM LUGAR',x,d,'gado',flush=True)
b.draw('Gado barrosão',0,0,0)

trapos = ('c94f3d','f0c04a','3f6fa8','efe6d6','5f8f5a','8a4f7d','2f3f55','e08a4a','d9d2c4','4f8f98')
cabelo = ('49342a','322a23','c9a279','8a8178','2a2422')
rostos = ('c98f68','e0ad86','a8714e')


def gente(q, u, v, z, h=.5, cor=None, chapeu=None, saia=None):
    """One person, standing or walking."""
    cor, calca = cor or sorte.choice(trapos), sorte.choice(('293445','443b3a','4a595f','594236','c9bda6'))
    if saia:
        lathe(q,u,v,[(z+.12*h,.17*h),(z+.5*h,.1*h)],saia,8)
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.04*h,z+.46*h),.05*h,calca if not saia else 'c98f68',n=5)
        q.tube((u,v+s*.13*h,z+.78*h),(u+.04*h,v+s*.18*h,z+.47*h),.034*h,cor,n=4)
    q.vertical(u,v,z+.42*h,z+.81*h,.1*h,cor,.135*h,n=7)
    q.vertical(u,v,z+.8*h,z+.96*h,.06*h,sorte.choice(rostos),.082*h,n=7)
    if chapeu:
        q.vertical(u,v,z+.92*h,z+.95*h,.2*h,chapeu,.19*h,n=9)
        q.vertical(u,v,z+.95*h,z+1.05*h,.1*h,chapeu,.08*h,n=7)
    else:
        q.vertical(u,v,z+.91*h,z+1.01*h,.095*h,sorte.choice(cabelo),.06*h,n=7)


b = city_parts()


def alguem(x, d, h=.62, **traje):
    r = da_via(x,d)
    gente(b,x,d,chao(x,d)+(.035 if r < 0. else 0.),h*sorte.uniform(.93,1.06),**traje)


for line,o,s in ((CAMINHO,.2,2.),(CAMINHO,-.22,2.5),(CAMINHO,.05,8.4),(CAMINHO,-.3,15.2),(CAMINHO,.25,15.7),(CAMINHO,-.05,22.4),(CAMINHO,.3,26.2),(CAMINHO,.0,26.7),(CAMINHO,-.3,31.4),(CAMINHO,.2,34.8),(CAMINHO,-.1,35.3),
                 (CAMINHO,.1,39.2),(CAMINHO,-.3,42.4),(CAMINHO,.3,44.8),(CAMINHO,-.1,47.4),(CAMINHO,.2,47.9),(CAMINHO,-.25,51.2),(CAMINHO,.1,54.),(CAMINHO,-.2,55.8),(CAMINHO,.25,57.2),
                 (RAMAL,.1,3.6),(RAMAL,-.2,4.1),(RAMAL,.2,8.4),(RAMAL,-.1,12.6),(RAMAL,.2,13.1),(RAMAL,.0,17.8),(RAMAL,-.2,21.4),(RAMAL,.2,24.6),(RAMAL,-.05,25.),(RAMAL,.1,28.2),
                 (VOLTA,.1,4.2),(VOLTA,-.15,9.4),(VOLTA,.15,9.8),(VOLTA,.0,16.6),(VOLTA,.1,23.),(LESTE,.1,4.4),(LESTE,-.2,4.9),(LESTE,.0,9.6),(LESTE,.15,13.8)):
    p = passos(line,1000.,s)
    if p:
        alguem(*ao_lado(*p[0],o),saia=sorte.choice((None,None,None,'8f3f4a','3b5673')))
for x,d,mais in ((2.35,-3.4,{}), (2.9,-3.9,{}), (7.2,20.4,{}), (8.2,19.9,{}), (7.5,14.3,{}), (7.9,14.1,{}), (9.1,8.3,{}), (8.8,8.7,{}),
                 (-9.4,-23.6,dict(chapeu='c9a65c',cor='6b5a4b')), (-5.9,-37.6,dict(chapeu='d9bd74',saia='3b3f55')), (-3.5,-36.8,dict(chapeu='3a342e')), (3.05,-36.4,dict(chapeu='d9bd74')), (4.4,-37.5,dict(cor='c94f3d',chapeu='d9bd74'))):
    alguem(x,d,**mais)
b.tube((-9.6,-23.5,chao(-9.6,-23.5)),(-9.56,-23.55,chao(-9.6,-23.5)+.66),.012,'Madeira clara',n=4)
b.draw('Visitantes',0,0,0)

# Lamps and benches.
rua_, luzes = city_parts(), []


def candeeiro(x, d, h=1.42, watts=0.):
    """A cast-iron lamp with a square lantern."""
    z = chao(x,d)-.02
    lathe(rua_,x,d,[(z-.1,.06*h),(z+.08*h,.055*h),(z+.12*h,.03*h),(z+.2*h,.02*h),(z+.74*h,.014*h),(z+.77*h,.045*h)],'Ferro',7)
    lathe(rua_,x,d,[(z+.77*h,.05*h),(z+.92*h,.085*h)],'Lanterna',4,pi/4)
    lathe(rua_,x,d,[(z+.92*h,.1*h),(z+.98*h,.035*h),(z+1.03*h,.008*h)],'Ferro',4,pi/4)
    if watts:
        luzes.append((x,d,z+.84*h,watts))
    livre.reserve(x,d,.3,.3,fixed=True)


def banco(x, d, turn):
    f = Eixo(rua_,x,d,chao(x,d),turn)
    for u in (-.34,.34):
        f.block(u,0,.07,.1,.26,.3,'Cantaria')
    f.block(0,0,.25,.96,.3,.07,'Cantaria clara')


for line,w,passo,start,watts in ((CAMINHO,.58,4.6,19.6,46.),(RAMAL,.48,4.9,3.2,34.),(VOLTA,.42,5.2,3.6,30.),(LESTE,.46,5.4,4.,34.)):
    for i,(x,d,a) in enumerate(passos(line,passo,start)):
        if min(abs(d-muro_alto(x)),abs(d-muro_baixo(x))) < .9:   # clear of the gate posts
            x, d, a = passos(line,1000.,start+i*passo+1.4)[0]
        x, d = ao_lado(x,d,a,(w+.24)*(1 if i%2 else -1))
        if da_via(x,d) > .1 and abs(x) < lens.reach(d) and hypot((x-CASTELO[0])/5.2,(d-CASTELO[1])/4.8) > 1.:
            candeeiro(x,d,watts=watts)
for x,d in ((-14.9,9.2), (-18.6,9.9), (-22.6,10.6), (13.2,10.6), (17.4,11.3), (12.1,16.4), (-10.6,12.6)):   # in the lanes between the houses
    if livre.fits(x,d,.3,.3):
        candeeiro(x,d,watts=40.)
for x,d,t in ((6.5,-12.4,1.9), (-3.4,-10.3,.05), (10.7,1.4,1.45), (-9.2,-7.6,.9)):
    banco(x,d,t)
rua_.draw('Candeeiros e bancos',0,0,0)
print('CANDEEIROS',len(luzes),flush=True)

# Ivy on the near corner tower and on the foot of the old palace wall.
hera = Batch([foliage('Hera '+h,h) for h in ('2f4f2c','44693a','5d8547','7d9c55')])


def cobre(f, y, u0, u1, alto, n, seed):
    """Leaves close to the wall v = y between u0 and u1. alto(u) is the height they reach."""
    for _ in range(n):
        u = vento.uniform(u0,u1)
        z = -.5+(alto(u)+.5)*vento.random()**.8
        if ruido(1.7*u+seed,1.7*z,seed) < -.05 and z > .4:
            continue
        r, a = vento.uniform(.06,.115), vento.uniform(-.9,.9)-pi/2
        p = Vector((u,y-vento.uniform(.015,.09),z))
        o, s = Vector((cos(a),-vento.uniform(.1,.6),sin(a)))*r, Vector((-sin(a),-vento.uniform(-.3,.3),cos(a)))*r*.66
        hera.face([xyz(*f.ponto(*k)) for k in (p-o,p-s,p+o,p+s)],vento.choice((0,0,1,1,1,2,2,3)))


t = Eixo(Q,TORRES[0][0],TORRES[0][1],0,TORRES[0][2])
cobre(t,-.79,-.78,.3,lambda u: 2.9-1.7*(u+.78)+.3*sin(7.*u),620,3)
cobre(Eixo(t,0,0,0,3*pi/2),-.79,-.78,.78,lambda u: 3.5+.5*sin(5.*u),620,5)
f = Eixo(Q,TORRES[0][0],TORRES[0][1],0,atan2(TORRES[1][1]-TORRES[0][1],TORRES[1][0]-TORRES[0][0]))
cobre(f,-.32,3.1,5.,lambda u: .55+.3*sin(3.1*u)+.18*sin(9.*u),240,8)
t = Eixo(Q,TORRES[7][0],TORRES[7][1],0,TORRES[7][2])
cobre(t,-.71,-.7,.7,lambda u: 2.2+.6*sin(4.*u),420,9)
ob = hera.flush('Crown clusters • hera')
ob['breeze'] = .08

# Tufts of grass and flowers on the turf, cabbages in the garden.
erva = Batch([foliage('Erva '+h,h) for h in ('6f8f3c','8fae4c','b0bf62','c9b969','f6f2e4','f2c94a','c7568f','8f6fb5')])


def moita(x, d, r, flor=None):
    z = chao(x,d)
    for j in range(5):
        a = vento.uniform(0,tau)
        o = xyz(cos(a),sin(a),0)
        p, e = xyz(x+.3*r*cos(a),d+.3*r*sin(a),z-.02), xyz(x,d,z)+o*r*vento.uniform(.5,1.)+up*r*vento.uniform(.8,1.5)
        s = xyz(-sin(a),cos(a),0)*.13*r
        erva.face([p-s,p+s,e],vento.choice((0,1,1,2,3)))
        if flor is not None and j < 2:
            s = r*.2
            erva.face([e-up*s,e+xyz(s,-s*.4,0),e+up*s,e-xyz(s,-s*.4,0)],flor)


for _ in range(11000):
    d = vento.uniform(-40.,-2.)
    x = vento.uniform(-1.,1.)*(lens.reach(d)+1. if d > -31. else 10.)
    if da_via(x,d) < .1 or hypot((x-CASTELO[0])/6.,(d-CASTELO[1])/5.6) < 1. or not livre.fits(x,d,.1,.1):
        continue
    if ruido(.5*x,.5*d,51) > .08*(d < -19.)-.06:
        moita(x,d,vento.uniform(.09,.17),(4,5,6,7)[int(4*(ruido(.21*x,.21*d,52)*.8+.5))%4] if vento.random() < .4 else None)
a, b_, w, l, t = HORTA
for i in range(5):
    for j in range(13):
        u, v = (j-6)*.46, (i-2)*.72
        x, d = a+cos(t)*u-sin(t)*v, b_+sin(t)*u+cos(t)*v
        for k in range(6):
            g = tau*k/6+.3*j
            o, z = xyz(cos(g),sin(g),0), chao(x,d)
            p, s = xyz(x,d,z+.02), xyz(-sin(g),cos(g),0)*.075
            m = p+o*.1+up*.12
            erva.face([p,m-s,p+o*.2+up*.16,m+s],(0,1,1,2)[(k+i)%4])
ob = erva.flush('Crown clusters • erva')
ob['breeze'] = .3

# Maize in rows, with tassels and yellow cobs.
milho = Batch([foliage('Milho '+h,h) for h in ('5d8a35','7fa543','a3bb54','d8c070','e9b63c')])
a, b_, w, l, t = MILHO
for i in range(int(l/.5)):
    for j in range(int(w/.27)):
        u, v = (j+.5+vento.uniform(-.2,.2))*.27-w/2, (i+.5)*.5-l/2+vento.uniform(-.04,.04)
        x, d = a+cos(t)*u-sin(t)*v, b_+sin(t)*u+cos(t)*v
        h, z, g = vento.uniform(.78,1.02), chao(x,d), vento.uniform(0,pi)
        s = xyz(-sin(g),cos(g),0)*.014
        milho.face([xyz(x,d,z-.03)-s,xyz(x,d,z-.03)+s,xyz(x,d,z+h)],1)
        for k in range(6):
            o = xyz(cos(g+pi*k+.3*k),sin(g+pi*k+.3*k),0)
            p, s = xyz(x,d,z+h*(.14+.12*k)), xyz(-sin(g+.3*k),cos(g+.3*k),0)*.03
            m = p+o*.14+up*.12
            milho.face([p,m-s,p+o*.3+up*(.02-.03*(k%2)),m+s],(0,1,1,2)[(k+j)%4])
        for k in (-1,1):
            milho.face([xyz(x,d,z+h-.05),xyz(x+.07*k,d,z+h+.12),xyz(x+.02*k,d,z+h+.05)],3)
        if j%2:
            milho.face([xyz(x-.02,d-.05,z+.42*h),xyz(x+.03,d-.05,z+.42*h),xyz(x+.045,d-.06,z+.6*h),xyz(x+.0,d-.06,z+.6*h)],4)
ob = milho.flush('Crown clusters • milho')
ob['breeze'] = .3

# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Luzes')
fases = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)


def holofote(nome, p, q, watts, size, tint='ffca8c'):
    """A floodlight from p towards q. It is off by day."""
    ob = lamp(nome,xyz(*p),watts,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watts*fases[phase],frame)


for x,d,z,watts in luzes:
    lamp('Candeeiro',xyz(x,d,z),watts,.14,'ffc27c')
for p,q,watts in (((-3.6,-7.4,.6),(-3.6,-3.4,2.6),60.), ((-.9,-7.3,.6),(-1.,-3.6,1.9),52.), ((1.5,-7.,.6),(1.6,-4.4,2.4),48.), ((4.2,-7.2,.5),(3.4,-3.6,2.6),56.), ((-7.6,-2.8,.7),(-5.,-1.,2.6),44.), ((7.,.4,.6),(4.6,1.2,2.8),36.),
                  ((-1.4,-1.9,3.4),(.2,-.5,5.8),34.), ((2.4,-1.6,3.4),(.9,-.5,6.),34.), ((-2.4,2.2,1.2),(-.7,.8,4.6),22.)):
    holofote('Castelo • Luz',no_castelo(*p[:2],p[2]),no_castelo(*q[:2],q[2]),watts,.6)
q = Eixo(city_parts(),PACO[0],PACO[1],assenta(*PACO[:2],8.6*PACO[3],7.6*PACO[3],PACO[2]),PACO[2],PACO[3])
for p,e,watts in (((-2.9,-6.4,.6),(-2.6,-3.6,2.2),22.), ((0.,-6.6,.6),(0.,-3.2,2.4),20.), ((2.9,-6.4,.6),(2.6,-3.6,2.2),22.), ((-7.,.0,.8),(-4.2,.2,2.4),18.)):
    holofote('Paço • Luz',q.ponto(*p),q.ponto(*e),watts,.5)
q = Eixo(city_parts(),MIGUEL[0],MIGUEL[1],chao(*MIGUEL[:2]),MIGUEL[2])
holofote('São Miguel • Luz',q.ponto(-.4,-2.6,.3),q.ponto(-.2,-1.,1.),11.,.4)
holofote('São Miguel • Luz',q.ponto(3.1,-.4,.3),q.ponto(1.7,0.,1.2),9.,.4)
q = Eixo(city_parts(),*CASA[:2],chao(CASA[0],CASA[1]-1.6),CASA[2])
lamp('Quinta • Luz',xyz(*q.ponto(1.1,-1.95,1.95)),7.,.12,'ffb96e')
lamp('Quinta • Luz',xyz(*q.ponto(-1.1,-2.1,1.1)),7.,.12,'ffb96e')
x, d = OLIVEIRA
holofote('Oliveira • Luz',(x-1.1,d-3.4,vila.ground(x,d)+.4),(x-1.2,d,vila.ground(x,d)+2.4),14.,.4)
