"""Santa Maria da Feira. The castle on its wooded hill above the medieval festival, seen from the meadow north-east of it (bearing 228 degrees).

South-east lies on the left and north-west on the right, where the evening sun stands. From left to right follow in their true order the lagoon of Aveiro
(215 degrees, far behind), the castle (221), the Atlantic behind its dunes (230 to 260) and the parish church with the wide stair (246).
Moved to fit the frame: the castle stands in the middle, and the church some 14 degrees nearer to it than in truth.
The fair in front is drawn larger than the castle, as if the viewer stood on a scaffold at the edge of the crowd: porte(d) gives the height of a person.
All proportions come from memory. The side on which the chapel stands, the bearing of the gate and the front of the church are assumptions.
"""
from math import atan2, cos, hypot, pi, radians, sin, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

MIRA, tilt = 8.3, radians(15.)
aim_camera(xyz(0.,-focus*cos(tilt),MIRA+focus*sin(tilt)),15.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,MIRA))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon

sorte, livre, lens = Random(1117), Plots(), bd.Lens()
HORIZONTE = .409                                # the Atlantic, from the top of the frame


def porte(d):
    """Height of a grown person at depth d."""
    return .6-.0225*(d+8.) if d < -8. else max(.46,.6-.0095*(d+8.))


def escala(d):
    """Metres of the scene for one real metre at the fair and in the streets."""
    return porte(d)/1.72


# --- Materials -------------------------------------------------------------------------------------------------------


def banda(g, valor, baixo, alto, ate=1.):
    return g.node('MapRange',valor,baixo,alto,0.,ate).outputs[0]


def granito(name, claro, escuro, fiada, liquen=.45, escorre=.4, limo=None):
    """Granite ashlar with lichen and dark streaks. limo gives the heights between which moss fades out at the foot."""
    g = bd._Graph(city_bond(surface(name,claro,.86,texture=(escuro,(2.1,2.1,2.5),.02)),True,course=fiada))
    base = g.bs.inputs['Base Color']
    out = base.links[0].from_socket
    out = g.blend(banda(g,g.noise(1.,4.,(.8,.8,1.1)),.52,.72,liquen),out,color('857a62'))
    out = g.blend(banda(g,g.noise(1.,3.,(2.6,2.6,.34)),.55,.76,escorre),out,color('6d6350'))
    out = g.blend(banda(g,g.noise(1.,4.,(1.9,1.9,1.9)),.58,.72,.6),out,color('dcb872'))
    if limo:
        z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
        verde = g.math('MULTIPLY',g.node('MapRange',z,*limo,.75,0.).outputs[0],banda(g,g.noise(1.,4.,(1.5,1.5,1.5)),.34,.6))
        out = g.blend(verde,out,color('6c7548'))
    g.set(base,out)
    return name


def solo(name, escuro, claro):
    """Turf in August. Dry grass, trodden earth, sand, fallen leaves and cobbles show where the attributes of the mesh ask for them."""
    g = bd._Graph(surface(name,claro,.93,texture=(escuro,(1.3,1.3,2.2),.02)))
    grao = g.noise(4.6,4.)
    out = g.blend(banda(g,g.math('MULTIPLY_ADD',g.noise(2.6,4.),.5,g.math('MULTIPLY',g.noise(.4,2.),.5)),.4,.6),color(escuro),color(claro))
    for campo,a,b,forte in (('Seco','a3924c','c4b264',.9), ('Terra','a98459','c5a374',.8), ('Folhas','4d4a2b','6e6338',.8), ('Areia','d9b981','eed6a4',.42), ('Lajes','a59a86','c6bba6',.3)):
        quanto = g.math('MULTIPLY_ADD',g.math('SUBTRACT',grao,.5),forte,g.node('Attribute',attribute_name=campo).outputs['Fac'])
        out = g.blend(banda(g,quanto,.4,.6),out,g.blend(banda(g,g.noise(3.7,3.),.36,.64),color(a),color(b)))
    g.set(g.bs.inputs['Base Color'],out)


def luzente(name, tone, apagado=None, **forca):
    """A surface that shines by itself, with a strength for each time of day. apagado is its colour without the light."""
    mat = surface(name,tone,.6 if apagado is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if apagado:
        bs.inputs['Base Color'].default_value = color(apagado)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',forca[m],f)


def pano(name, claro, escuro, brilho=.34):
    """Cloth. After dark it lets the lamplight inside a tent through."""
    g = bd._Graph(surface(name,claro,.9,texture=(escuro,(1.7,1.7,.7),.012)))
    g.set(g.bs.inputs['Emission Color'],g.blend(.62,g.bs.inputs['Base Color'].links[0].from_socket,color('ff9f4c'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.daily({m: brilho*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.12,.3,.8,1.))}))


def agua_parada(name, tone, brilho):
    """Still water: dark, with a share of the low sky on it."""
    g = bd._Graph(surface(name,tone,.12))
    ceu, tons = g.node('RGB'), dict(day='8fbbe0',evening='a9a6c4',dusk='5a6da6',night='2c3d6e',dawn='9f9cc0')
    for f,m in moments:
        key(ceu.outputs[0],'default_value',color(tons[m]),f)
    g.set(g.bs.inputs['Emission Color'],ceu.outputs[0])
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',g.node('MapRange',g.noise(1.,3.,(.5,.9,.1)),.38,.68,.25,1.).outputs[0],
                                                 g.daily({m: brilho*w for m,w in zip(('day','evening','dawn','dusk','night'),(1.,1.,.9,.8,.62))})))


granito('Granito do castelo','d1c09b','98886a',.17,limo=(2.6,4.2))
granito('Granito da torre','dccaa0','a59272',.19,.36,.5)
granito('Coruchéu','bfa981','927c5a',.15,.3,.55)
granito('Rocha','b9ab92','8a7c64',.9,.6,.4)
solo('Relva','6c8437','94a94b')
solo('Encosta','4c6630','6f8a3e')
for name,tone,shade in (
        ('Cal','f8f2e6','e2d8c7'), ('Reboco creme','eee0c4','d5c19c'), ('Reboco rosa','e6bfa6','c99a80'), ('Reboco amarelo','ecd598','cfac68'),
        ('Cantaria','c8bca5','a09480'), ('Cantaria clara','dccfb4','b8aa8e'), ('Lajedo','c9bda6','a5987f'), ('Barro','c98a5e','a0653f'), ('Saibro','d8c398','b9a274'),
        ('Tijolo','b9775a','8f5540'), ('Terra escura','6e5238','523c29')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Telha','c2643c','8a4228'), ('Telha nova','cf7746','9c5434'), ('Telha velha','a95c42','713c2a')):
    city_pantiles(name,tone,shade)
for name,tone,shade in (('Madeira','94683f','654428'), ('Madeira clara','c09a63','946f42'), ('Madeira velha','7b6349','574431'), ('Tronco','6f5b49','4a3b2e'), ('Casca clara','c0b098','8d7d68'), ('Couro','7c4f30','573520')):
    surface(name,tone,.8,texture=(shade,(5.,5.,1.1),.012))
surface('Palha','e0c47c',.95,texture=('b99a50',(5.,5.,1.4),.02))
surface('Pão','d08a3e',.75,texture=('a5622a',(4.,4.,4.),.014))
surface('Ferro','2f3231',.45,.4)
surface('Aço','c7ccd0',.3,.72)
surface('Sombra','2f2a26',.9)
surface('Interior','4c3526',.9)
surface('Caixilho','f6f2e7',.5)
surface('Pele','cf9a72',.6)
for name,claro,escuro in (('rubro','c5392b','a02c23'), ('azul','2f63a8','244d86'), ('ouro','e6ac3c','c78d2c'), ('verde','4f824d','3d683d'), ('creme','f6ecd6','e3d6ba'), ('cru','dfcba2','c4ae84'), ('vinho','84303a','66252e')):
    pano('Pano '+name,claro,escuro)
    pano('Veste '+name,claro,escuro,0.)                         # the same colours for clothes, banners and flags
luzente('Janela','ffb865','4e5964',day=.0,evening=.13,dusk=1.05,night=1.45,dawn=.3)
luzente('Vidraça','ffc27a','55646f',day=.0,evening=.03,dusk=.3,night=.38,dawn=.08)
luzente('Lume','ff8a2c',day=1.2,evening=2.4,dusk=5.,night=6.,dawn=2.2)
luzente('Chama','ffc261','ffd08a',day=.7,evening=2.,dusk=5.,night=6.5,dawn=1.8)
luzente('Tocha','ffb04e','8c6b48',day=.0,evening=.9,dusk=5.,night=6.5,dawn=1.)
agua_parada('Água parada','35555c',.4)
luzes = []                                      # (name, place, power, radius, colour) of the lamps

# --- Geometry --------------------------------------------------------------------------------------------------------


class Peca(city_parts):
    """Local axes inside another mesh: u across or forward, v away or to the left, w up. k is its scale."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.turn, self.fator = turn+getattr(into,'turn',0.), k*getattr(into,'fator',1.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def ponto(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.ponto(*p) if isinstance(self.into,Peca) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def perfil(q, u0, u1, pts, m):
    """Run an outline along u. Its points (v, w) go counterclockwise with v to the right and w up."""
    n = len(pts)
    q.add([(u,v,w) for u in (u0,u1) for v,w in pts],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def membro(q, caminho, raios, m, n=8, pontas=True):
    """A limb or a body around a path. raios holds the half width across it and its half height."""
    P = np.array(caminho,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in raios],float)
    T = unit(np.gradient(P,axis=0))
    lado = np.array((0.,1.,0.)) if abs(unit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = unit(lado-(T@lado)[:,None]*T)
    B, a, k = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if pontas:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    a = len(raiz(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    macio(q,a,(k-1)*n)


def barra(q, a, b, l, h, m):
    """A straight beam from a to b, l wide and h high, with closed ends."""
    a, b = np.array(a,float), np.array(b,float)
    t = unit(b-a)
    lado = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = unit(lado-(t@lado)*t)
    B = np.cross(t,A)
    q.add([tuple((p+A*i*l/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))],
          [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def macio(q, start, count):
    """Note that these faces of a batch are parts of a round form."""
    r = raiz(q)
    r.__dict__.setdefault('macias',[]).append((start,start+count))


def raiz(q):
    while isinstance(q,Peca):
        q = q.into
    return q


def redondo(q, u, v, perfil_, m, n=8, rot=0., **how):
    """A turned form with round shading."""
    a = len(raiz(q).fs)
    lathe(q,u,v,perfil_,m,n,rot,**how)
    macio(q,a,(len(perfil_)-1)*n)


def pronto(q, name):
    """Hand a finished batch to Blender. Only the forms that were noted as round get round shading."""
    ob = q.draw(name,0,0,0)
    if ob and getattr(q,'macias',None):
        liso = np.zeros(len(ob.data.polygons),bool)
        for a,e in q.macias:
            liso[a:e] = True
        ob.data.polygons.foreach_set('use_smooth',liso.tolist())
    return ob


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def ruido(x, y, seed, octaves=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,octaves)


# --- The lie of the land ---------------------------------------------------------------------------------------------
CASTELO, PATIO = (-.9,6.2), 4.4                 # middle of the castle and the level of its court
LICA = (-1.7,-22.3,12.6,5.9,-.055)              # the lists: middle, length, width and turn
ADRO = (8.0,1.0)                                # the square at the foot of the church stair
IGREJA = (7.3,8.6,1.55,.06)                     # the church: place, level and turn
LARGO = (7.4,7.6,4.8,9.,.06)                     # its terrace: middle, width, length and turn


def norma(x, d, esquerda, direita, frente, tras, p=2.5):
    """1 on an oval round the castle with four different half axes."""
    u, v = x-CASTELO[0], d-CASTELO[1]
    return (np.abs(u/np.where(u < 0,esquerda,direita))**p+np.abs(v/np.where(v < 0,frente,tras))**p)**(1/p)


def monte(x, d):
    """The castle hill: level at the foot of the walls, steep on the side of the town, where the terrace of the church cuts into it."""
    dentro, fora = norma(x,d,8.9,6.,7.4,7.), norma(x,d,15.5,7.9,14.6,11.4)
    s = np.clip(np.where(dentro <= 1.,0.,(dentro-1.)/np.maximum(dentro/np.maximum(fora,1e-6)-1.,1e-3)),0.,1.)
    a, b, w, l, t = LARGO
    u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
    corte = suave(np.hypot(np.maximum(np.abs(u)-w/2,0.),np.maximum(np.abs(v)-l/2,0.))/1.1)
    return 3.2*(1.-.5*s-.5*suave(s))*corte


class Via:
    """A path: a smooth line and its half width in real metres."""
    def __init__(self, largo, *pontos):
        way = np.array(bd._walk([tuple(map(float,p)) for p in pontos],.4))
        self.largo, self.p, self.t = largo, way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lung = float(self.s[-1])

    def at(self, s, o=0.):
        """The point at s along the line and o to the left of it, and the direction there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def em(self, d):
        """Where along the line the path to the castle reaches the depth d."""
        return float(np.interp(d,self.p[:,1],self.s))

    def fora(self, x, d):
        """Distance from the edge of the path, negative on it."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        a, b, out = self.p[:-1], np.diff(self.p,axis=0), []
        for q in np.array_split(np.stack([x.ravel(),d.ravel()],1),max(1,x.size//3000)):
            r = q[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            out.append(np.hypot(*np.moveaxis(r-t[:,:,None]*b,2,0)).min(1))
        return np.concatenate(out).reshape(x.shape)-self.largo*np.vectorize(escala)(d)


CAMINHO = Via(1.75,(-6.,-72.),(-4.4,-58.),(-2.7,-47.),(-.6,-39.),(2.1,-33.6),(4.5,-29.),(5.45,-24.6),(5.5,-20.),(5.,-15.6),(4.1,-11.6),(3.2,-8.))
MERCADO = Via(1.9,(4.8,-14.6),(8.,-14.4),(12.,-12.4),(16.,-10.2),(22.,-8.8),(36.,-7.6))
ACAMPAMENTO = Via(1.3,(3.6,-10.4),(-1.,-11.),(-6.,-12.2),(-11.,-14.4),(-18.,-16.4),(-36.,-17.))
FRENTE = Via(1.4,(-34.,-29.5),(-17.,-29.4),(-9.,-32.),(-4.,-34.4),(.2,-37.2))
DIREITA = Via(1.4,(3.9,-30.),(8.6,-32.),(13.,-34.),(22.,-33.4),(36.,-34.))
LADEIRA = Via(1.7,(8.4,-14.),(8.7,-9.),(8.4,-4.),(8.1,.5))
RUA = Via(1.9,(8.7,-9.6),(11.4,-8.5),(14.6,-7.75),(19.,-6.7),(26.,-5.6),(38.,-5.))
VIAS = (CAMINHO,MERCADO,ACAMPAMENTO,FRENTE,DIREITA,LADEIRA,RUA)


def na_lica(x, d):
    """Distance from the edge of the sand of the lists, negative on it."""
    a, b, l, w, t = LICA
    u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
    return np.hypot(np.maximum(np.abs(u)-l/2+1.4,0.),np.maximum(np.abs(v)-w/2+1.4,0.))-1.4


def no_adro(x, d):
    """Distance from the edge of the paved square, negative on it."""
    return np.hypot(np.maximum(np.abs(x-ADRO[0]-2.6)-3.9,0.),np.maximum(np.abs(d-ADRO[1])-1.6,0.))-.7


def fim(x):
    """How far back our own ground reaches. The country of the kit begins there."""
    return np.interp(x,(-40.,-15.,-12.,6.4,7.4,12.,40.),(13.,14.,17.8,17.8,15.,13.,13.))


def altura(x, d):
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    solto = suave(na_lica(x,d)/2.)*suave((fim(x)-d)/4.)*suave((no_adro(x,d)+.4)/2.)
    return .3*suave((d+18.)/9.)+solto*(.13*ruido(.13*x,.13*d,5)+.03*ruido(.6*x,.6*d,6))+monte(x,d)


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


chao = Malha((-36.,-70.),(36.,24.),.25,altura)
da_via = Malha((-36.,-70.),(36.,24.),.25,lambda x,d: np.min([v.fora(x,d) for v in VIAS],0))


def terreno():
    """Two sheets that share the row d = -8. Every column of the second one ends at fim(x)."""
    xs = np.concatenate([np.arange(-35.,-13.,.8),np.arange(-13.,13.,.36),np.arange(13.,35.1,.8)])
    largo = np.vectorize(lens.reach)
    for name,ds,m in (('Open forum',np.concatenate([np.arange(-68.,-38.,.8),np.linspace(-38.,-8.,84)]),'Relva'), ('Castle hill',np.linspace(0.,1.,72),'Encosta')):
        X, D = np.meshgrid(xs,ds,indexing='ij')
        if m == 'Encosta':
            D = -8.+D*(fim(X)+8.3)
        keep = np.abs(X) < largo(D)+3.5
        keep = keep[1:,1:]&keep[:-1,1:]&keep[1:,:-1]&keep[:-1,:-1]
        n = X.shape[1]
        i, j = np.nonzero(keep)
        used, back = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
        Z = altura(X,D)
        ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),m,True)
        r, arena, praca, alto = np.min([v.fora(X,D) for v in VIAS],0), na_lica(X,D), no_adro(X,D), monte(X,D)
        gasto = .62*suave((ruido(.2*X,.2*D,83)+.16)/.5)*suave((-7.-D)/4.)*suave((13.-np.abs(X+1.))/6.+.3)
        for label,values in dict(
                Seco=.8*suave((ruido(.24*X,.24*D,31)+.12)/.45)*(1.-suave(alto/.8)),
                Terra=np.maximum(gasto,1.15*suave((.3-r)/.5)),
                Folhas=1.05*suave((alto-.25)/.6),
                Areia=1.2*suave((.1-arena)/.3),
                Lajes=1.2*np.maximum(suave((.1-praca)/.3),suave((.25-np.minimum(LADEIRA.fora(X,D),RUA.fora(X,D)))/.3)*suave((D+13.)/2.))).items():
            ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.2).astype(np.float32).ravel()[used])


def cantos():
    """A meadow just below the first fields of the kit, where the tilted phone looks past their outer corner."""
    v, f = [], []
    for xs in (np.linspace(-37.,-12.,17),np.linspace(20.,37.,12)):
        k = len(v)
        v += [xyz(x,fim(x)+o,z) for x in xs.tolist() for o,z in ((-.4,.27),(.5,.17),(4.,.16),(10.,.16))]
        f += [(k+4*i+j,k+4*i+4+j,k+4*i+5+j,k+4*i+1+j) for i in range(len(xs)-1) for j in range(3)]
    mesh('Road bed',v,f,'Relva',True)


group('08  •  Terra')
terreno()
cantos()

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Castelo')


def ameias(q, u0, u1, v, w, m, passo=.5, larg=.28, alto=.27, esp=.15):
    """Merlons with a small pitched cap between u0 and u1."""
    n = max(1,round((u1-u0)/passo))
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        q.block(u,v,w+alto/2-.02,larg,esp,alto+.04,m)
        frieze(q,u,v,[(w+alto-.01,larg+.03,esp+.03),(w+alto+.12,.05,.02)],m)


def seteira(f, u, y, z, h=.44, w=.08):
    """A loophole."""
    quad(f,u,y-.006,z-.03,w+.1,h+.07,'Cantaria clara')
    quad(f,u,y-.012,z,w,h,'Sombra')


def lados(q, w, l):
    """The four walls of a block of w x l: number, axes that look outwards, length and plane."""
    for k in range(4):
        yield k, Peca(q,0,0,0,k*pi/2), (l if k%2 else w), -(w if k%2 else l)/2


def torre(q, w, h, z0, m='Granito do castelo'):
    """A square tower with a battered foot, a projecting parapet and battlements. h is the level of its platform."""
    t, W = .17, w+.1
    frieze(q,0,0,[(z0,w+.3,w+.3),(z0+1.2,w,w),(h-.1,w,w),(h,W,W),(h+.24,W,W),(h+.24,W-2*t,W-2*t),(h-.04,W-2*t,W-2*t)],m)
    for k,f,span,y in lados(q,W,W):
        n = max(2,round(W/.52))
        for i in range(n):
            u = -W/2+.15+i*(W-.3)/n
            f.block(u,y+t/2+.002,h+.35,.27,t-.02,.26,m)
            frieze(f,u,y+t/2+.002,[(h+.47,.3,t+.01),(h+.6,.05,.02)],m)
        seteira(f,0,y+.05,h-1.)


def ogiva(u, z, w, h, n=6):
    """The outline of a pointed opening, counterclockwise from the lower left corner."""
    r, base = w, z+h-.866*w
    arco = [(u-w/2+r*cos(a),base+r*sin(a)) for a in np.linspace(0.,pi/3,n)]
    return [(u-w/2,z),(u+w/2,z)]+arco+[(2*u-p,q) for p,q in arco[-2::-1]]


def janela_gotica(f, u, y, z, w, h, vidro='Janela', dupla=True):
    """A pointed window: a moulded frame that stands out from the wall, the pane deep inside it and a slender shaft."""
    fora, dentro = ogiva(u,z-.07,w+.2,h+.16), ogiva(u,z,w,h)
    n = len(fora)
    f.add([(p,y,q) for p,q in fora]+[(p,y-.07,q) for p,q in fora]+[(p,y-.07,q) for p,q in dentro]+[(p,y-.008,q) for p,q in dentro],
          [(a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i) for a in (0,n,2*n) for i in range(n)],'Cantaria clara')
    f.face([(p,y-.01,q) for p,q in dentro],vidro)
    if dupla:
        f.block(u,y-.035,z+.31*h,.05,.045,.62*h,'Cantaria clara')
        for s in (-1,1):
            f.tube((u,y-.035,z+.6*h),(u+s*.25*w,y-.035,z+.76*h),.022,'Cantaria clara',n=5)
            f.tube((u+s*.25*w,y-.035,z+.76*h),(u+s*.48*w,y-.035,z+.62*h),.022,'Cantaria clara',n=5)


# The ring wall, counterclockwise from the left corner: place, size and level of the platform above the court.
RONDA = [(-6.15,3.7,1.75,2.6), (-2.75,.75,1.6,2.3), (.0,-.25,1.3,2.75), (2.65,.1,1.3,2.75), (4.35,3.7,1.7,2.6), (4.1,9.4,1.6,2.4), (-.4,12.6,1.6,2.4), (-5.9,10.2,1.6,2.4)]
b = city_parts()
R = Peca(b,0,0,PATIO)
rumo = [atan2(RONDA[(i+1)%8][1]-RONDA[i-1][1],RONDA[(i+1)%8][0]-RONDA[i-1][0]) for i in range(8)]
rumo[2] = rumo[3] = atan2(RONDA[3][1]-RONDA[2][1],RONDA[3][0]-RONDA[2][0])
for (x,d,w,h),t in zip(RONDA,rumo):
    torre(Peca(R,x,d,0,t),w,h,-2.6)


def lanco(i, h=1.35, t=.56):
    """The curtain wall from tower i to the next one, with a walk behind its battlements. Returns its axes and length."""
    (x0,d0,a,_), (x1,d1,b_,_) = RONDA[i], RONDA[(i+1)%8]
    l = hypot(x1-x0,d1-d0)
    f = Peca(R,x0,d0,0,atan2(d1-d0,x1-x0))
    perfil(f,.1,l-.1,[(-t/2-.12,-2.6),(t/2,-2.6),(t/2,h),(-t/2+.17,h),(-t/2+.17,h+.24),(-t/2,h+.24),(-t/2,-1.5)],'Granito do castelo')
    ameias(f,a/2+.04,l-b_/2-.04,-t/2+.085,h+.24,'Granito do castelo')
    return f, l


for i in range(8):
    if i != 2:
        f, l = lanco(i)
        if i in (0,1,3):
            for u in (.36*l,.66*l):
                seteira(f,u,-.28,-.1,.5)
f = Peca(R,RONDA[2][0],RONDA[2][1],0,rumo[2])                     # the gate between its two towers, with a balcony of stone above it
l = hypot(RONDA[3][0]-RONDA[2][0],RONDA[3][1]-RONDA[2][1])
PORTA = Peca(f,l/2,-.2)
m, vao = 'Granito do castelo', ogiva(0.,-1.35,.92,1.75,8)
for s in (-1,1):
    PORTA.block(s*(l/4+.24),.3,-.4,l/2-.48,.6,4.4,m)
polygon(PORTA,[(-.47,1.8),(-.47,.26)]+vao[2:][::-1]+[(.47,.26),(.47,1.8)],.003,.594,m)
quad(PORTA,0,.5,-1.35,.92,1.8,'Interior')
for a,e in zip(vao[2:],vao[3:]):                                  # voussoirs
    p, q = [(1.18*u,-.397+1.2*(w+.397)) for u,w in (a,e)]
    PORTA.face([(a[0],-.03,a[1]),(p[0],-.03,p[1]),(q[0],-.03,q[1]),(e[0],-.03,e[1])],'Cantaria clara')
for s in (-1,1):
    PORTA.block(s*.53,-.0,-.6,.14,.07,1.5,'Cantaria clara')
    h = Peca(PORTA,s*.45,.42,0,s*1.2+(pi if s > 0 else 0.))
    h.block(.21,.0,-.7,.42,.05,1.3,'Madeira velha')
for i in range(5):                                                # the points of the portcullis
    PORTA.tube((-.3+.15*i,.24,.42),(-.3+.15*i,.24,-.08+.05*abs(i-2)),.022,'Ferro',.008,4)
PORTA.block(0,-.17,1.36,1.2,.36,.5,m)
for s in (-1,0,1):
    frieze(PORTA,.46*s,-.14,[(.86,.16,.1),(1.12,.18,.3)],'Cantaria')
ameias(PORTA,-.62,.62,-.27,1.6,m,.42,.24,.22,.14)
polygon(PORTA,[(-.15,.98),(-.13,.8),(0,.67),(.13,.8),(.15,.98)],-.06,.055,'Cantaria clara')   # a plain shield


def pendao(q, x, cor):
    """A festival hanging over the gate tower, with gold selvedges and a pair of chevrons."""
    q.tube((x-.5,-.64,2.8),(x+.5,-.64,2.8),.029,'Madeira velha',n=7)
    for s in (-1,1):
        q.tube((x+s*.47,-.64,2.8),(x+s*.47,-.4,2.8),.027,'Ferro',n=6)
        q.tube((x+s*.5,-.64,2.8),(x+s*.54,-.64,2.8),.053,'Pano ouro',n=8)
    for a,b,m in ((0.,.28,cor),(.28,.36,'ouro'),(.36,.49,cor),(.49,.57,'ouro'),(.57,1.,cor)):
        for u,v in zip((-.4,-.34,-.16,0.,.16,.34),(-.34,-.16,0.,.16,.34,.4)):
            pts = []
            for r,t in ((u,b),(v,b),(v,a),(u,a)):
                point = 1.-abs(r)/.4
                drop = t*1.86+min(t/.28,1.)*.25*point
                pts.append((x+r,-.64-(.056+.035*cos(17*r))*sin(t*pi)-.07*t*t,2.8-drop))
            q.face(pts,'Veste '+('ouro' if abs(u+v) > .7 else m))


for s,cor in ((-1,'rubro'),(1,'azul')):
    pendao(PORTA,s*l/2,cor)
R.face([(x,d,.0) for x,d in ((-5.9,4.),(-2.7,1.),(0.,.1),(2.6,.4),(4.1,3.9),(3.9,9.2),(-.4,12.3),(-5.7,10.))],'Saibro')

# The keep: an almost square block, four corner turrets under steep stone cones.
TORRE = -1.,6.4,.5
W, L, H = 6.3,5.5,5.45
K = Peca(R,TORRE[0],TORRE[1],0,TORRE[2])
m = 'Granito da torre'
frieze(K,0,0,[(-1.,W+.34,L+.34),(.4,W+.34,L+.34),(.56,W,L),(H-.02,W,L),(H+.06,W+.24,L+.24),(H+.4,W+.24,L+.24),(H+.4,W-.12,L-.12),(H-.2,W-.12,L-.12)],m)
for k,f,span,y in lados(K,W,L):
    n = round((span-2.5)/.3)
    for i in range(n):                                            # corbels under the parapet
        f.block((i+.5-n/2)*.3,y-.05,H-.07,.13,.16,.2,'Cantaria')
    ameias(f,-span/2+1.32,span/2-1.32,y-.03,H+.4,m,.56,.33,.32,.17)
    us = (-1.3,0.,1.3) if k%2 == 0 else (-.92,.92)
    for u in us:
        janela_gotica(f,u,y,2.35,.56,1.36)
    for u in us:
        f.block(u,y-.03,4.22,.5,.1,.07,'Cantaria clara')
        quad(f,u,y-.006,4.26,.44,.64,'Cantaria clara')
        quad(f,u,y-.012,4.31,.32,.54,'Janela' if u else 'Vidraça')
        f.block(u+.01,y-.02,4.58,.035,.03,.54,'Cantaria clara')
    for u in us[:-1]:
        seteira(f,u+(us[1]-us[0])/2,y,1.1,.5)
PONTAS = []
for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
    g = Peca(K,i*(W/2-.62),j*(L/2-.62))
    frieze(g,0,0,[(-1.,1.78,1.78),(.42,1.78,1.78),(.58,1.5,1.5),(H+.52,1.5,1.5),(H+.7,1.76,1.76),(H+1.06,1.76,1.76),(H+1.06,1.46,1.46),(H+.8,1.46,1.46)],m)
    for k,f,span,y in lados(g,1.76,1.76):
        for a in range(3):
            u = -.76+.5*a
            f.block(u,y+.075,H+1.15,.26,.142,.2,m)
        for z in (1.2,3.05):
            seteira(f,0,y+.13,z,.52)
        quad(f,0,y+.13-.006,4.42,.34,.62,'Cantaria clara')
        quad(f,0,y+.13-.012,4.48,.2,.5,'Janela')
        for a in (-.5,0.,.5):
            f.block(a,y+.07,H+.5,.14,.16,.2,'Cantaria')
    lathe(g,0,0,[(H+.78,.68),(H+1.1,.68),(H+1.14,.75),(H+1.22,.75),(H+1.26,.67),(H+2.3,.35),(H+3.38,.045)],'Coruchéu',16,pi/16)
    lathe(g,0,0,[(H+3.34,.05),(H+3.4,.1),(H+3.48,.11),(H+3.56,.08),(H+3.62,.015)],'Cantaria clara',8)
    PONTAS.append(g.ponto(0,0,H+3.6))
K.face([(-W/2+.03,-L/2+.03,H-.19),(W/2-.03,-L/2+.03,H-.19),(W/2-.03,L/2-.03,H-.19),(-W/2+.03,L/2-.03,H-.19)],'Lajedo')
MASTRO = K.ponto(-.1,.2,H-.2)
K.tube((-.1,.2,H-.3),(-.1,.2,H+3.7),.035,'Madeira clara',.024,8)
lathe(K,-.1,.2,[(H+3.68,.02),(H+3.73,.06),(H+3.8,.05),(H+3.84,.01)],'Pano ouro',7)

# The forecourt before the gate, held by a low battlemented wall.
TERREIRO = 3.2
A = Peca(b,1.45,-1.55,TERREIRO,.13)
perfil(A,-1.9,2.1,[(-1.05,-1.5),(1.4,-1.5),(1.4,.03),(-1.05,.03)],'Lajedo')
for i,(u0,v0,u1,v1) in enumerate(((-2.,1.2,-2.,-1.15), (-2.,-1.15,.15,-1.15), (1.75,-1.15,2.2,-1.15), (2.2,-1.15,2.2,1.2))):
    f = Peca(A,u0,v0,.005*(i%2),atan2(v1-v0,u1-u0))
    l = hypot(u1-u0,v1-v0)
    perfil(f,-.1,l+.1,[(-.16,-1.7),(.11,-1.7),(.11,.42),(-.11,.42),(-.11,-.9)],m := 'Granito do castelo')
    ameias(f,-.02,l+.02,0.,.42,m,.46,.26,.2,.14)
pronto(b,'Castelo da Feira')


def bandeira(x, d, z, w, cor, h=None, bico=0., name='Arraial • flâmula', n=9):
    """Cloth on a pole at (x, d) with its upper corner at z. The wind blows from the sea on the right. bico cuts a tail into it, 1 for a pennant."""
    b, h = city_parts(), h or .62*w
    vs = []
    for i in range(n+1):
        u = i/n
        for j in range(3):
            fecho = (1.-.96*u) if bico >= 1. else 1.
            curl = sin(7.6*u+.5*j+3.*x)+.3*sin(15.*u-j)
            vs.append((-w*(.95+.02*curl)*u-(bico*.0 if j != 1 else -.24*w*bico*(u > .99)*(bico < 1.)),.11*w*u*curl,-h/2+(h/2-h*j/2)*fecho-w*u*(.07+.05*curl)))
    b.add(vs,[(3*i+j,3*i+j+3,3*i+j+4,3*i+j+1) for i in range(n) for j in (0,1)],cor)
    ob = b.draw(name,x,d,z)
    ob['breeze'] = 1.


bandeira(MASTRO[0],MASTRO[1],MASTRO[2]+3.72,1.55,'Veste rubro',1.,name='Castelo • bandeira',n=16)


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Escadaria e capela')


def fatia(q, pts, v0, v1, m):
    """Extrude an outline sideways. Its points (u, w) go counterclockwise with u to the right and w up."""
    n = len(pts)
    q.add([(u,v,w) for v in (v0,v1) for u,w in pts],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],m)


def degraus(q, u0, w0, n, r, h, largo, v=0., piso='Lajedo', espelho='Cantaria'):
    """A flight of n steps that climbs along u. Returns its upper end."""
    for i in range(n):
        a, b, lo, hi, e, f = u0+i*r, u0+(i+1)*r, w0+i*h, w0+(i+1)*h, v-largo/2, v+largo/2
        q.face([(a,f,lo),(a,e,lo),(a,e,hi),(a,f,hi)],espelho)
        q.face([(a,e,hi),(b,e,hi),(b,f,hi),(a,f,hi)],piso)
    return u0+n*r, w0+n*h


def janela(f, u, y, z, w, h, vidro='Janela', moldura='Cantaria clara', larg=.07, sai=.035, barras=2):
    """A sash window in the wall v = y: stone frame, white sashes and the pane between them."""
    for s in (-1,1):
        f.block(u+s*(w+larg)/2,y-sai/2,z+h/2,larg,sai,h+2*larg,moldura)
    for t in (z-larg/2,z+h+larg/2):
        f.block(u,y-sai/2,t,w,sai,larg,moldura)
    quad(f,u,y-.006,z,w,h,vidro)
    f.block(u+.012*w,y-.01,z+h/2,.045*w+.006,.012,h,'Caixilho')
    for i in range(1,barras+1):
        f.block(u,y-.009,z+h*(i/(barras+1)+.012),w,.01,.03*h+.004,'Caixilho')


def telhado(q, w, l, z, h, m, t=.07, m2=None):
    """A gabled roof with its ridge along v. w and l include the overhang, z is the level of the eaves."""
    a = w/2
    polygon(q,[(-a,z),(0,z+h),(a,z),(a,z+t),(0,z+h+t),(-a,z+t)],-l/2,l,m)
    q.tube((0,-l/2-.01,z+h+t),(0,l/2+.01,z+h+t),.05,m2 or m,n=6)


def cruz(q, u, v, w, h, m='Cantaria clara'):
    q.block(u,v,w+h/2,.13*h,.13*h,h,m)
    q.block(u,v,w+.66*h,.6*h,.12*h,.13*h,m)


def bola(q, u, v, w, r, m='Cantaria clara', n=9):
    lathe(q,u,v,[(w-.1*r,.55*r)]+[(w+r-r*cos(a),r*sin(a)) for a in (.75,1.3,1.85,2.45)]+[(w+2*r,.05*r)],m,n)


def tocheiro(q, u, v, w, k=1.):
    """An iron basket with burning pitch."""
    q.vertical(u,v,w,w+.2*k,.02*k,'Ferro',n=5)
    lathe(q,u,v,[(w+.18*k,.035*k),(w+.3*k,.085*k),(w+.32*k,.085*k)],'Ferro',7)
    lathe(q,u,v,[(w+.3*k,.07*k),(w+.4*k,.075*k),(w+.52*k,.04*k),(w+.64*k,.005*k)],'Tocha',6,.4)


(x0,d0), (x1,d1) = (3.15,-8.25), (2.55,-2.63)
b = city_parts()
ESCADA = Peca(b,x0,d0,0.,atan2(d1-d0,x1-x0))
l, z0, meio, vao = hypot(x1-x0,d1-d0), .3, 1.3, 1.24
l_escada, meio_escada = l, meio
degraus(ESCADA,-.02,z0,10,.257,(meio-z0)/10,vao)
ESCADA.face([(2.55,-vao/2,meio),(3.12,-vao/2,meio),(3.12,vao/2,meio),(2.55,vao/2,meio)],'Lajedo')
degraus(ESCADA,3.12,meio,19,(l-3.12)/19,(TERREIRO+.03-meio)/19,vao)
for s in (-1,1):
    v = s*(vao/2+.09)
    fatia(ESCADA,[(-.05,-.3),(l+.02,1.4),(l+.02,TERREIRO+.42),(3.12,meio+.42),(2.55,meio+.42),(-.05,z0+.4)],v-.09,v+.09,'Granito do castelo')
    for a,e in zip(*[iter(((0.,z0+.42),(2.55,meio+.44),(2.55,meio+.44),(3.12,meio+.44),(3.12,meio+.44),(l-.1,TERREIRO+.42)))]*2):
        barra(ESCADA,(a[0],v,a[1]+.02),(e[0],v,e[1]+.02),.24,.07,'Cantaria clara')
    for u,w in ((-.12,z0),(2.83,meio)):
        ESCADA.block(u,v,w+.05,.26,.26,1.1,'Cantaria')
        ESCADA.block(u,v,w+.63,.32,.32,.07,'Cantaria clara')
        if u < 0:
            bola(ESCADA,u,v,w+.66,.11)
        else:
            tocheiro(ESCADA,u,v,w+.66,.9)
            luzes.append(('Escadaria',ESCADA.ponto(u,v*1.25,w+1.25),24.,.12,'ffb060'))
pronto(b,'Escadaria do castelo')

# The six-sided chapel stands on the level ground beside the castle.
CAPELA = -8.35,2.7,chao(-8.35,2.7)+.02,.1
b = city_parts()
q = Peca(b,*CAPELA)
lathe(q,0,0,[(-1.3,1.95),(.06,1.95)],'Lajedo',6)
lathe(q,0,0,[(.05,1.38),(.2,1.38),(.24,1.3),(1.74,1.3)],'Cal',6)
lathe(q,0,0,[(.052,1.4),(.17,1.4),(.2,1.32)],'Cantaria',6,caps=False)
lathe(q,0,0,[(1.72,1.33),(1.8,1.45),(1.87,1.47),(1.9,1.38)],'Cantaria clara',6)
lathe(q,0,0,[(1.885,1.47),(1.95,1.47),(2.7,.5),(2.74,.4)],'Telha',6)
for i in range(6):                                                # granite at the corners, small obelisks and roof ridges
    a = pi/3*i
    f = Peca(q,1.29*cos(a),1.29*sin(a),0,a)
    f.block(-.02,0,.97,.13,.24,1.54,'Cantaria clara')
    lathe(q,1.4*cos(a),1.4*sin(a),[(1.88,.1),(2.,.1),(2.02,.065),(2.34,.012)],'Cantaria clara',4,a+pi/4)
    q.tube((1.42*cos(a),1.42*sin(a),1.97),(.46*cos(a),.46*sin(a),2.72),.04,'Telha velha',n=5)
lathe(q,0,0,[(2.7,.42),(2.78,.42),(2.8,.34),(3.2,.34),(3.22,.42),(3.29,.42),(3.31,.36),(3.62,.1),(3.68,.03)],'Cantaria clara',6)
cruz(q,0,0,3.64,.42,'Ferro')
for i in range(6):
    f, y = Peca(q,0,0,0,pi/3*i), -1.3*cos(pi/6)
    quad(f,0,-.34*cos(pi/6)-.006,2.86,.16,.27,'Janela')
    if i == 0:                                                    # the door under a curved pediment, an oval window above it
        polygon(f,[(-.3,.05),(.3,.05),(.3,1.06),(-.3,1.06)],y-.06,.06,'Cantaria clara')
        quad(f,0,y-.066,.05,.4,.9,'Madeira')
        f.block(0,y-.07,.5,.02,.02,.88,'Madeira velha')
        polygon(f,[(-.38,1.06),(.38,1.06),(.36,1.12),(.2,1.2),(.08,1.31),(0,1.34),(-.08,1.31),(-.2,1.2),(-.36,1.12)],y-.09,.09,'Cantaria clara')
        polygon(f,[(.17*cos(a),1.5+.11*sin(a)) for a in np.linspace(0,tau,13)[:-1]],y-.03,.03,'Cantaria clara')
        polygon(f,[(.11*cos(a),1.5+.065*sin(a)) for a in np.linspace(0,tau,13)[:-1]],y-.036,.03,'Janela')
        f.block(0,y-.15,.085,.72,.3,.07,'Cantaria')
    elif i in (1,5):
        janela(f,0,y,.66,.34,.62)
q = Peca(q,1.25,1.35,0,.0)                                        # the sacristy behind it
q.block(.2,.3,.45,1.5,1.3,1.1,'Cal')
frieze(q,.2,.3,[(1.,1.7,1.5),(1.05,1.7,1.5),(1.5,.4,.05)],'Telha')
janela(q,.35,-.35,.35,.24,.36)
pronto(b,'Capela do castelo')

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Igreja')
b = city_parts()
I = Peca(b,*IGREJA,.95)
FRENTE_I = -2.6                                                   # plane of the front between the towers
for s in (-1,1):                                                  # two low towers
    t = Peca(I,s*1.4,-2.2)
    frieze(t,0,0,[(-2.,1.02,1.02),(.16,1.02,1.02),(.2,.92,.92),(2.6,.92,.92)],'Cal')
    frieze(t,0,0,[(-2.,1.03,1.03),(.15,1.03,1.03),(.19,.93,.93)],'Cantaria')
    frieze(t,0,0,[(2.55,.94,.94),(2.6,1.04,1.04),(2.69,1.08,1.08),(2.72,.98,.98)],'Cantaria clara')
    frieze(t,0,0,[(2.7,.82,.82),(3.46,.82,.82)],'Cal')
    frieze(t,0,0,[(3.42,.86,.86),(3.48,.98,.98),(3.56,1.02,1.02),(3.59,.86,.86)],'Cantaria clara')
    lathe(t,0,0,[(3.57,.5),(3.66,.5),(3.76,.45),(3.88,.33),(4.,.19),(4.12,.12),(4.17,.13),(4.21,.05),(4.3,.02)],'Cantaria clara',8,pi/8)
    cruz(t,0,0,4.26,.3,'Ferro')
    for i in (-1,1):
        for j in (-1,1):
            t.block(i*.415,j*.415,1.39,.12,.12,2.36,'Cantaria clara')
            t.block(i*.365,j*.365,3.07,.11,.11,.76,'Cantaria clara')
            lathe(t,i*.42,j*.42,[(3.57,.065),(3.66,.065),(3.68,.045),(3.86,.008)],'Cantaria clara',5)
    for k,f,span,y in lados(t,.82,.82):
        polygon(f,[(-.19,2.76),(.19,2.76)]+[(.19*cos(a),3.12+.19*sin(a)) for a in np.linspace(0,pi,8)],y-.025,.025,'Cantaria clara')
        polygon(f,[(-.13,2.76),(.13,2.76)]+[(.13*cos(a),3.12+.13*sin(a)) for a in np.linspace(0,pi,8)],y-.031,.03,'Sombra')
        lathe(f,0,y-.04,[(2.93,.085),(2.96,.075),(3.06,.055),(3.12,.03),(3.13,.005)],'Pano ouro',8)
        if k in (0,3):
            janela(f,0,y-.05,1.72,.24,.4,barras=1)
            janela(f,0,y-.05,.8,.22,.34,barras=1)
            f.block(0,y-.06,2.3,.7,.02,.05,'Cantaria clara')
I.block(0,-1.9,.4,1.9,1.2,4.8,'Cal')                              # front of the nave with a curved gable
y = -2.5
I.block(0,y-.03,-.4,1.88,.08,1.12,'Cantaria')
I.block(0,y-.045,2.66,1.88,.13,.12,'Cantaria clara')
empena = [(-.94,2.72),(.94,2.72),(.92,2.86),(.74,2.9),(.6,3.),(.54,3.2),(.4,3.3),(.24,3.33),(.17,3.46),(0,3.52),(-.17,3.46),(-.24,3.33),(-.4,3.3),(-.54,3.2),(-.6,3.),(-.74,2.9),(-.92,2.86)]
polygon(I,empena,y-.02,.34,'Cantaria clara')
polygon(I,[(.86*u,2.72+(w-2.72)*.86) for u,w in empena],y-.026,.03,'Cal')
polygon(I,[(.17*cos(a),3.0+.17*sin(a)) for a in np.linspace(0,tau,15)[:-1]],y-.05,.03,'Cantaria clara')
polygon(I,[(.11*cos(a),3.0+.11*sin(a)) for a in np.linspace(0,tau,15)[:-1]],y-.056,.03,'Janela')
cruz(I,0,y+.1,3.5,.42)
for s in (-1,1):
    lathe(I,s*.84,y+.1,[(2.84,.07),(2.95,.07),(2.97,.05),(3.2,.01)],'Cantaria clara',5)
    I.block(s*.66,y-.035,1.67,.1,.07,1.84,'Cantaria clara')
    janela(I,s*.4,y,1.62,.2,.52,barras=2)
janela(I,0,y,1.55,.3,.66,barras=2)
polygon(I,[(-.36,.0),(.36,.0),(.36,1.12),(-.36,1.12)],y-.05,.05,'Cantaria clara')
polygon(I,[(-.21,.0),(.21,.0),(.21,.72)]+[(.21*cos(a),.72+.18*sin(a)) for a in np.linspace(.3,pi-.3,6)]+[(-.21,.72)],y-.056,.04,'Madeira')
I.block(.004,y-.06,.45,.02,.02,.86,'Madeira velha')
for s in (-1,1):
    I.vertical(s*.31,y-.09,.0,1.06,.04,'Cantaria clara',n=7)
I.block(0,y-.08,1.12,.86,.14,.07,'Cantaria clara')
polygon(I,[(-.44,1.155),(.44,1.155),(.22,1.27),(0,1.42),(-.22,1.27)],y-.13,.12,'Cantaria clara')
I.block(0,.75,.1,2.6,4.4,4.6,'Cal')                               # nave and choir behind the front
telhado(Peca(I,0,.75),2.96,4.5,2.4,.72,'Telha',m2='Telha velha')
I.block(0,3.4,-.2,1.9,1.4,3.6,'Cal')
telhado(Peca(I,0,3.4),2.2,1.5,1.62,.6,'Telha',m2='Telha velha')
for s,t in ((-1,-pi/2),(1,pi/2)):
    f = Peca(I,s*1.3,.75,0,t)
    f.block(0,-.04,2.36,4.4,.08,.1,'Cantaria clara')
    f.block(0,-.03,-.3,4.4,.06,.9,'Cantaria')
    for u in (-2.12,-.72,.72,2.12):
        f.block(u,-.03,1.23,.14,.06,2.16,'Cantaria clara')
    for u in (-1.42,0.,1.42):
        janela(f,u,0,1.2,.34,.66)

# The square before it: a terrace, two flights that part in front of the wall, a broad flight below them and the fountain.
PISO = (.3-IGREJA[2])/.95                                               # the level of the square seen from the floor of the church
I.block(0,-1.,-1.03,5.,5.4,2.,'Granito do castelo')
I.face([(-2.5,-3.7,.0),(2.5,-3.7,.0),(2.5,1.7,.0),(-2.5,1.7,.0)],'Lajedo')
I.block(0,-3.72,-.04,5.06,.1,.09,'Cantaria clara')
meio, r, h = PISO+.4, .15, (0.-PISO-.4)/9
meio_igreja = meio
I.block(0,-4.04,meio-.4+(0-meio+.4)/2-.02,1.5,.7,-meio+.4-.04,'Cal')
I.face([(-.75,-4.39,.0),(.75,-4.39,.0),(.75,-3.69,.0),(-.75,-3.69,.0)],'Lajedo')
I.block(0,-4.4,-.045,1.56,.06,.09,'Cantaria clara')
polygon(I,[(-.36,meio),(.36,meio),(.36,meio+.42)]+[(.36*cos(a),meio+.42+.26*sin(a)) for a in np.linspace(.2,pi-.2,8)]+[(-.36,meio+.42)],-4.45,.06,'Cantaria clara')
polygon(I,[(-.26,meio),(.26,meio),(.26,meio+.4)]+[(.26*cos(a),meio+.4+.2*sin(a)) for a in np.linspace(.2,pi-.2,8)]+[(-.26,meio+.4)],-4.456,.05,'Sombra')
for s in (-1,1):
    f = Peca(I,s*(.75+9*r),-4.04,0,0. if s < 0 else pi)
    degraus(f,0,meio,9,r,h,.58)
    y = -.34 if s < 0 else .34
    fatia(f,[(-.02,meio-.45),(9*r,meio-.45),(9*r,.3),(-.02,meio+.3)],min(y,y*1.24),max(y,y*1.24),'Cal')
    barra(f,(-.05,y*1.12,meio+.32),(9*r+.02,y*1.12,.32),.13,.055,'Cantaria clara')
    f.block(-.08,y*1.12,meio+.14,.17,.17,.62,'Cantaria clara')
    bola(f,-.08,y*1.12,meio+.44,.08)
    f.block(9*r+.05,y*1.12,.17,.15,.15,.5,'Cantaria clara')
    bola(f,9*r+.05,y*1.12,.41,.07)
    for i in range(5):                                            # the balustrade of the terrace
        I.block(s*(1.02+.35*i),-3.62,.16,.07,.07,.32,'Cantaria clara')
    I.block(s*1.65,-3.62,.34,1.72,.12,.05,'Cantaria clara')
I.block(0,-4.36,.33,1.5,.09,.05,'Cantaria clara')
for i in range(5):
    I.block(-.6+.3*i,-4.36,.16,.06,.06,.32,'Cantaria clara')
I.block(0,-4.44,meio-.3,5.,1.52,.6-.004,'Lajedo')
for i in range(1,4):
    I.block(0,-5.2-.17*i+.085-.6,meio-.1*i-.3,4.7,1.2,.6,'Lajedo' if i%2 else 'Cantaria')
g = Peca(I,-.15,-7.35,PISO,0.,1.)                                 # the fountain at the foot of the stair
lathe(g,0,0,[(-.2,.86),(.1,.86),(.12,.78),(.3,.8),(.34,.88),(.4,.88),(.4,.76),(.2,.74)],'Cantaria clara',12,caps=False)
lathe(g,0,0,[(.1,.75),(.31,.75)],'Água parada',12)
lathe(g,0,0,[(.25,.16),(.46,.13),(.5,.09),(.72,.08),(.76,.14),(.82,.36),(.87,.38),(.87,.32),(.83,.3)],'Cantaria clara',10)
lathe(g,0,0,[(.8,.31),(.845,.31)],'Água parada',10)
lathe(g,0,0,[(.8,.07),(1.02,.05),(1.05,.1),(1.12,.1),(1.2,.05),(1.32,.012)],'Cantaria clara',8)
FONTE = g.ponto(0,0,0)
for s in (-1,1):
    luzes.append(('Igreja',I.ponto(s*2.3,-4.9,meio+1.1),22.,.14,'ffc27c'))
# The long house of the former convent beside the church.
q = Peca(I,4.55,1.1)
w0 = PISO-.02
q.block(0,0,w0/2+1.1,3.9,4.,2.2-w0+.0,'Cal')
frieze(q,0,0,[(2.14,4.02,4.12),(2.18,4.14,4.24),(2.24,4.2,4.3)],'Cantaria clara')
frieze(q,0,0,[(2.22,4.3,4.4),(2.29,4.3,4.4),(3.2,.05,.6)],'Telha')
for k,f,span,y in lados(q,3.9,4.):
    for s in (-1,1):
        f.block(s*(span/2-.08),y-.02,(w0+2.16)/2,.18,.06,2.16-w0,'Cantaria clara')
    f.block(0,y-.02,w0+.08,span-.34,.05,.2,'Cantaria')
    f.block(0,y-.02,.02,span-.34,.05,.09,'Cantaria clara')
    f.block(0,y-.015,1.1,span-.34,.04,.06,'Cantaria clara')
    if k in (0,3):
        for i in range(6):
            u = (i-2.5)*.6
            janela(f,u,y,1.34,.26,.5)
            janela(f,u,y,.34,.26,.5)
        for i in range(4):                                        # the arcade of the ground floor
            u = (i-1.5)*.88
            polygon(f,[(u-.34,w0),(u+.34,w0),(u+.34,-.56)]+[(u+.34*cos(a),-.56+.34*sin(a)) for a in np.linspace(.25,pi-.25,8)]+[(u-.34,-.56)],y-.06,.052,'Cantaria clara')
            polygon(f,[(u-.26,w0),(u+.26,w0),(u+.26,-.58)]+[(u+.26*cos(a),-.58+.27*sin(a)) for a in np.linspace(.25,pi-.25,8)]+[(u-.26,-.58)],y-.075,.04,'Interior')
pronto(b,'Igreja matriz')
livre.reserve(IGREJA[0]+.9,IGREJA[1],9.,11.,0.,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Mar e ria')


def horizonte():
    """From the back: the Atlantic, the dunes and pines of the coast, the lagoon on the left, wooded hills before it."""
    h, fina = HORIZONTE, dict(detail=.7,skirt=0.)
    mar = bd.water('Atlântico',near=162.,far=244.,level=lens.at(0.,h+.0185,162.)[1],top=h,haze=(.12,.4),sky=.42,glitter=3.,deep='3b7c9b')
    x, d = mar.spot(5.9,h+.0075)
    bd.put(bd.ship(1.15/lens.scale(d),'cargo',hull='4a3b3c'),'Navio',x,d,mar.ground(x,d),.12,haze=.34,paint=True)
    x, d = mar.spot(-10.4,h+.0062)
    bd.put(bd.ship(.8/lens.scale(d),'cargo',hull='6b3a34'),'Navio',x,d,mar.ground(x,d),3.,haze=.36,paint=True)
    bd.hills('Dunas',[(-34,.16),(-27,.2),(-20,.15),(-14,.19),(-9,.14),(-4,.18),(0,.16),(5,.2),(9,.15),(14,.2),(21,.16),(28,.21),(34,.17)],d=156.,foot=h+.0195,haze=.27,sky=.2,seed=9,woods=('ecd59d','f7e9c5'),canopy=0.,**fina)
    bd.hills('Pinhal do litoral',[(-34,.24),(-27,.17),(-22,.28),(-16,.12),(-11,.25),(-7,.15),(-2,.26),(4,.2),(9,.3),(14,.22),(21,.31),(34,.27)],d=151.,foot=h+.0235,haze=.32,sky=.16,seed=17,woods=('2b5a4a','4a7655'),canopy=.05,**fina)
    ria = bd.water('Ria de Aveiro',near=118.,far=149.,level=lens.at(0.,h+.0545,118.)[1],top=h+.0225,left=-40.,right=-2.6,haze=(.1,.3),sky=.5,glitter=.8,deep='4b8ba3')
    bd.hills('Ilhotas da ria',[(-34,.0),(-26,.0),(-24.6,.07),(-21,.09),(-19.8,.0),(-15.2,.0),(-14,.06),(-11.6,.08),(-10.6,.0),(-7.2,.0),(-6.4,.06),(-3.,.07),(-2,.0),(34,.0)],d=134.,foot=h+.0355,haze=.25,sky=.12,seed=5,woods=('6f8a52','a5ad6b'),canopy=.015,**fina)
    for u,topo,w,giro,cor in ((-8.7,.0425,.72,.25,'d6a23a'), (-7.4,.0295,.44,2.8,'c4573f'), (-5.9,.0385,.6,.1,'4b7fa8'), (-12.3,.0435,.72,3.,'c4573f'), (-15.9,.0325,.5,.2,'d6a23a'), (-18.6,.0425,.7,2.9,'4b7fa8'), (-21.9,.0285,.42,.3,'5c8a5a')):
        x, d = ria.spot(u,h+topo)
        bd.put(moliceiro(w/lens.scale(d),cor),'Moliceiro',x,d,ria.ground(x,d),giro,haze=.2,paint=True)
    bd.hills('Campos do litoral',[(-34,.0),(-5.6,.0),(-4.4,.6),(-3.,1.08),(6,1.1),(12,1.05),(19,1.12),(26,1.06),(34,1.1)],d=147.,foot=h+.0465,haze=.3,sky=.14,seed=21,woods=('93a266','c6bd7e'),canopy=0.,**fina)
    bd.hills('Pinhais',[(-34,.05),(-12,.0),(0,.0),(3.4,.22),(6.4,.4),(9.6,.62),(13,.5),(17,.76),(22,.6),(27,.84),(34,.7)],d=132.,foot=h+.0455,haze=.27,sky=.1,seed=33,woods=('32604a','6d8d5c'),canopy=.09,detail=.7,mist=.16)
    bd.hills('Eucaliptais',[(-34,.42),(-28,.3),(-23,.36),(-18,.12),(-14,.2),(-10.4,.06),(-7.,.05),(-4,.1),(1,.26),(5,.36),(8.4,.2),(12,.5),(17,.4),(23,.58),(34,.5)],d=113.,foot=h+.0595,haze=.21,sky=.06,seed=48,woods=('3b6a4c','8a9f63'),canopy=.12,detail=.7,mist=.12,lights=(24,-30,30))


def moliceiro(w, cor):
    """A seaweed boat of the lagoon: a flat black hull with a painted, curved bow and one square sail."""
    b = city_parts()
    for s in (-1,1):
        cima, baixo = [(-.5,.16),(-.42,.09),(0.,.06),(.34,.09),(.46,.2),(.5,.3)], [(-.44,.0),(-.36,-.02),(0.,-.02),(.32,-.02),(.42,.02),(.46,.12)]
        for (a,p),(e,q),(c,r),(g,t) in zip(cima,cima[1:],baixo,baixo[1:]):
            f = [(c*w,s*.05*w,r*w),(g*w,s*.05*w,t*w),(e*w,s*.07*w,q*w),(a*w,s*.07*w,p*w)]
            b.face(f if s < 0 else f[::-1],'2f3231' if a < .3 else cor)
    b.block(0,0,.045*w,.7*w,.12*w,.02*w,cor)
    b.vertical(.02*w,0,.05*w,.8*w,.012*w,'8a6a48',n=4)
    pano_ = [(-.24*w,-.02*w,.2*w),(.24*w,-.03*w,.22*w),(.18*w,.0,.76*w),(-.19*w,.0,.8*w)]
    b.face(pano_,'f4ecd8')
    b.face([(x,y+.004*w,z) for x,y,z in pano_][::-1],'f4ecd8')
    return b


horizonte()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Terras de Santa Maria')
terra = bd.City('Terras de Santa Maria',1117,near=15.,far=104.,top=HORIZONTE+.0565,level=.27,turn=.34,shrink=.42,cell=(8.6,7.),storey=.66,pitch=.46,haze=(.02,.3),paint=66.,start=11.)


def na_terra(parts, u, topo, turn, name, k=1., haze=None, flood=0., sink=.1, clear=.3):
    """Stand something in the country where its foot shows at (u, topo) in the frame."""
    x, d = terra.spot(u,topo)
    terra.put(parts,x,d,turn,name=name,scale=k*terra.size(d),haze=haze,flood=flood,sink=sink,clear=clear)
    return x, d


def corticeira():
    """A cork yard: stacks of bark in the sun, a long shed with a brick stack."""
    b = city_parts()
    r = Random(4)
    b.block(0,0,.0,6.4,4.2,.06,'d8c398')
    b.block(-.6,1.3,.5,4.6,1.3,1.1,'f3ede0')
    telhado(Peca(b,-.6,1.3,0,pi/2),1.5,4.8,1.02,.42,'b0694a')
    for i in range(6):
        quad(b,-2.4+.72*i,.64,.36,.34,.34,'honey' if i%2 else 'cool')
    b.vertical(2.3,1.5,0,2.9,.17,'a8604a',.11,8)
    for i in range(3):
        for j in range(4):
            x, y, w, l, h = -2.3+1.5*j+r.uniform(-.1,.1), -.1-.72*i, 1.2, .46, r.uniform(.42,.66)
            for k in range(4):
                b.block(x+r.uniform(-.04,.04),y,h*(k+.5)/4+.02,w*(1-.05*k),l*(1-.06*k),h/4-.012,('a87a50','8f6240','b98a5c','9b6d47')[(i+j+k)%4])
    return b


def aldeia(torre_=1):
    """A white parish church."""
    return bd.church(3.5,torre_,wall='f4eee2',trim='c8bca5',roof='b0694a',cap='a89b88',head='dome',slim=1.15,nave=.66,clock=False,pointed=False,storeys=2)


ABERTO = [na_terra(corticeira(),-13.6,.5085,.16,'Corticeira',1.25), na_terra(corticeira(),-21.4,.4975,-.1,'Corticeira',1.2)]
for u,topo,turn,t in ((-6.4,.4745,.4,1), (8.9,.4705,-.4,1), (-11.4,.468,.35,2), (13.8,.476,-.4,2), (-18.6,.4735,.4,1), (19.6,.4685,-.3,1), (-23.4,.466,.4,1)):
    na_terra(aldeia(t),u,topo,turn,'Igreja de aldeia',1.5,flood=.3)
x, d = terra.spot(7.6,.4745)
ABERTO.append((x,d))
terra.put(bd.bridge(9.5,1.5,'stone',tone='d9cfbb',stone='c9bda6',width=.42,spans=8),x,d,-.09,name='Viaduto',scale=terra.size(d)*2.2,sink=.12,clear=.2)


def bairro(x, d):
    """The town on the right, farms, fields and woods everywhere else."""
    u, r = x*lens.scale(d), terra.rng.random()
    if any(abs(x-a*(d+190.)/(e+190.)) < 6. and e-30. < d < e+3. for a,e in ABERTO):
        return 'field'
    if u > 4.6 and d < 42.:
        return 'square' if r < .05 else 'old' if r < .74 else 'villas' if r < .92 else 'park'
    if u > 6. and d < 60.:
        return 'villas' if r < .5 else 'copse' if r < .76 else 'field'
    if d > 80.:
        return 'copse' if r < .22 else 'field' if r < .84 else 'villas'
    return 'copse' if r < .27 else 'field' if r < .72 else 'villas'


terra.fill(bairro,walls=('f7f1e4','f3ead8','efe0c3','ece7dc','e9cbb4','f7f1e4'),roofs=('b8643f','a8583a','c4754a','9a5038','b36a45'),
           old=('hip','gable','hip'),roof=('hip','gable','hip'),rise=.3,where=lambda x,d: d > fim(x)+.6,fit=True,drape=True,apron=.4,lamps=4,lit=.32,glow=.6,leafy=.7,pines=.35,paving='bba98c',lawn='8b9a55',crops=('d9c077','8ea651','c9b465','76964a','b5b55f'))
terra.stats()

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Festa medieval')
CORES = ('rubro','azul','ouro','verde','creme','vinho')


def real(b, x, d, turn=0., k=1., z=None):
    """Axes in real metres for something that stands on the meadow at (x, d)."""
    return Peca(b,x,d,chao(x,d) if z is None else z,turn,k*escala(d))


def figura(q, veste, baixo='Veste cru', cabelo='Madeira velha', maos=None, saia=False, sentado=False, manto=None, chapeu=None, passo=.12, w=0.):
    """A person of 1.72 m who looks along u. maos are the places of the right and the left hand, saia is a long dress."""
    j = w+(.45 if sentado else .88)
    if sentado:
        for v in (-.11,.11):
            membro(q,((0,v,j+.05),(.44,1.1*v,j+.07),(.5,1.1*v,j-.4)),(.1,.085,.06),baixo,4)
    elif saia:
        redondo(q,.0,0,[(w+.01,.27),(w+.3,.235),(w+.72,.16),(j+.12,.115)],veste,7,.3,stretch=1.12)
    else:
        for v,s in ((-.1,1),(.1,-1)):
            membro(q,((0,v,j+.05),(s*passo*.6,1.1*v,j-.4),(s*passo,1.2*v,w)),(.095,.07,.055),baixo,4)
        redondo(q,0,0,[(j-.3,.19),(j-.05,.165),(j+.12,.12)],veste,7,.3,stretch=1.2)
    redondo(q,0,0,[(j+.08,.115),(j+.3,.125),(j+.5,.125),(j+.6,.05)],veste,7,.3,stretch=1.45)
    for i,v in enumerate((-1,1)):
        m = (maos or ((.2,-.27,j+.06),(.12,.28,j+.03)))[i]
        o = (0,.2*v,j+.52)
        membro(q,(o,((o[0]+m[0])/2-.02,(o[1]+m[1])/2+.09*v,(o[2]+m[2])/2-.04),m),(.058,.05,.042),veste,4)
        q.block(m[0],m[1],m[2],.075,.07,.08,'Pele')
    redondo(q,.01,0,[(j+.56,.05),(j+.64,.07),(j+.72,.1),(j+.8,.105),(j+.85,.08)],'Pele',7)
    if manto:                                                     # a hood or a veil down to the shoulders
        redondo(q,-.035,0,[(j+.46,.17),(j+.6,.115),(j+.76,.118),(j+.88,.09),(j+.94,.03)],manto,7,stretch=1.08)
    else:
        redondo(q,-.025,0,[(j+.7,.1),(j+.8,.115),(j+.88,.09),(j+.92,.03)],cabelo,7)
    if chapeu:
        redondo(q,-.01,0,[(j+.84,.2),(j+.86,.21),(j+.88,.12),(j+.99,.08),(j+1.,.02)],chapeu,8)


GENTE = [city_parts() for _ in range(3)]                          # people in front, in the middle and behind
quantos = [0]


def alguem(x, d, olha=0., z=None, k=1., r=sorte, **how):
    """Somebody in clothes of their own at (x, d). olha is the direction of the eyes, 0 to the right and pi/2 away from us."""
    mulher = how.pop('mulher',r.random() < .5)
    how.setdefault('saia',mulher)
    how.setdefault('veste','Veste '+r.choice(CORES+('cru','cru')))
    how.setdefault('baixo',r.choice(('Madeira velha','Veste cru','Couro','Veste vinho')))
    if mulher and r.random() < .5:
        how.setdefault('manto',r.choice(('Veste creme','Veste creme','Veste cru')))
    elif r.random() < .4:
        how.setdefault('chapeu','Veste '+r.choice(('rubro','verde','azul','vinho')) if r.random() < .5 else 'Palha')
    how.setdefault('cabelo',r.choice(('Madeira velha','Terra escura','Couro','Madeira clara')))
    quantos[0] += 1
    figura(real(GENTE[0 if d < -27. else 1 if d < -12. else 2],x,d,olha,k*r.uniform(.95,1.05),z),**how)


def pavilhao(b, x, d, R, h, H, a, e, n=14, turn=0., cor='ouro', porta=0., k=1., cordas=True):
    """A round tent. R is its radius, h the height of the wall and H of the top, a and e are its two colours."""
    q = real(b,x,d,turn,k,min(chao(x+i*R*.4,d+j*R*.4) for i in (-1,0,1) for j in (-1,0,1)))
    giro = -pi/2-pi/n+porta
    P = lambda r,i,w: (r*cos(giro+tau*i/n),r*sin(giro+tau*i/n),w)
    perto = [(h,1.12),(h+.3*(H-h),.74),(h+.62*(H-h),.4),(h+.86*(H-h),.17),(H,.035)]
    for i in range(n):
        m, o = ('Pano '+a,'Pano '+e) if i%2 else ('Pano '+e,'Pano '+a)
        if i == 0:                                                # the entrance with its curtains drawn aside
            q.face([P(.93*R,i,-.05),P(.93*R,i+1,-.05),P(.93*R,i+1,h),P(.93*R,i,h)],'Interior')
            for c,g in ((i,i+.3),(i+1,i+.7)):
                lado = [P(1.1*R,c,-.1),P(1.08*R,(c+g)/2,-.1),P(1.02*R,g,h),P(1.02*R,c,h)]
                q.face(lado if g > c else [lado[1],lado[0],lado[3],lado[2]],m)
        else:
            q.face([P(1.1*R,i,-.1),P(1.1*R,i+1,-.1),P(1.02*R,i+1,h),P(1.02*R,i,h)],m)
        for (w,r),(t,s) in zip(perto,perto[1:]):
            q.face([P(r*R,i,w),P(r*R,i+1,w),P(s*R,i+1,t),P(s*R,i,t)],m)
        g = 1.135*R
        q.face([P(g,i,h-.2),P(g,i+.5,h-.44),P(g,i+1,h-.2),P(g,i+1,h+.03),P(g,i,h+.03)],o)
    for r,w in ((1.13,h+.0),(1.02,.14)):
        lathe(q,0,0,[(w,r*R),(w+.07,r*R+.02),(w+.13,r*R-.03),(w+.1,r*R-.12)],'Pano '+cor,n,giro,caps=False)
    if cordas:
        for i in range(0,n,2):
            q.tube(P(1.13*R,i,h+.03),P(1.13*R+.95*h,i,-.05),.022,'Palha',n=3)
            q.tube(P(1.13*R+.95*h,i,-.1),P(1.13*R+1.*h,i,.22),.035,'Madeira',n=4)
    q.tube((0,0,H-.15),(0,0,H+1.35),.04,'Madeira clara',.03,6)
    lathe(q,0,0,[(H+1.3,.03),(H+1.36,.085),(H+1.44,.085),(H+1.5,.02)],'Pano ouro',7)
    x, d, z = q.ponto(0,0,H+1.28)
    bandeira(x,d,z,1.15*q.fator,'Veste '+cor,.42*q.fator,1.)
    livre.reserve(x,d,2.5*R*q.fator,2.5*R*q.fator,fixed=True)
    return q


def lona(q, w, l, z, h, a, e, n=6, m='Madeira', franja=.26):
    """A striped awning over four posts: z is its lower front edge, h how much it climbs to the back."""
    for i in (-1,1):
        q.tube((i*(w/2-.08),-l/2+.08,-.1),(i*(w/2-.08),-l/2+.08,z),.055,m,n=6)
        q.tube((i*(w/2-.08),l/2-.08,-.1),(i*(w/2-.08),l/2-.08,z+h),.055,m,n=6)
    for i in range(n):
        u, r = -w/2+i*w/n, w/n
        c, o = ('Pano '+a,'Pano '+e) if i%2 else ('Pano '+e,'Pano '+a)
        q.face([(u,-l/2-.1,z),(u+r,-l/2-.1,z),(u+r,0,z+.62*h),(u,0,z+.62*h)],c)
        q.face([(u,0,z+.62*h),(u+r,0,z+.62*h),(u+r,l/2,z+h),(u,l/2,z+h)],c)
        q.face([(u,-l/2-.11,z-.7*franja),(u+r/2,-l/2-.11,z-franja*1.25),(u+r,-l/2-.11,z-.7*franja),(u+r,-l/2-.11,z+.02),(u,-l/2-.11,z+.02)],c)
    for s,u in ((-1,-w/2-.012),(1,w/2+.012)):
        f = [(u,-l/2-.1,z-.7*franja),(u,l/2,z+h-.7*franja),(u,l/2,z+h),(u,-l/2-.1,z)]
        q.face(f if s > 0 else f[::-1],'Pano '+a)


def barril(q, u, v, w=0., r=.27, h=.8, m='Madeira'):
    lathe(q,u,v,[(w,.82*r),(w+.25*h,.97*r),(w+.5*h,r),(w+.75*h,.97*r),(w+h,.82*r),(w+h-.03,.7*r)],m,9)
    for t in (.17,.8):
        lathe(q,u,v,[(w+t*h,.955*r),(w+(t+.055)*h,.965*r+.01)],'Ferro',9,caps=False)


def bens(q, w, tipo, r):
    """What a stall sells, on a counter from -w/2 to w/2 at a height of .9 m."""
    n = int(w/.3)
    for i in range(n):
        for v in (-.62,-.34):
            u = -w/2+.2+(i+.5*(v > -.5))*(w-.4)/n+r.uniform(-.03,.03)
            if tipo == 'pão':
                lathe(q,u,v,[(.93,.1),(.98,.13),(1.05,.09),(1.07,.02)],'Pão',7)
            elif tipo == 'barro':
                h = r.uniform(.16,.34)
                lathe(q,u,v,[(.93,.05),(.93+.35*h,.1),(.93+.75*h,.055),(.93+h,.075)],r.choice(('Barro','Barro','Tijolo')),7)
            elif tipo == 'fruta':
                q.block(u,v,.98,.25,.24,.1,'Madeira clara')
                lathe(q,u,v,[(1.02,.12),(1.09,.09),(1.13,.03)],'Pano '+r.choice(('rubro','ouro','verde')),6)
            else:
                q.block(u,v,.98,.26,.22,r.uniform(.08,.2),'Pano '+r.choice(CORES))


def banca(b, x, d, turn, a, e, tipo, w=3., l=2.2, k=1.):
    """A market stall with a striped awning, a counter and somebody behind it."""
    q = real(b,x,d,turn,k)
    lona(q,w,l,2.15,.55,a,e)
    q.block(0,-.5,.88,w-.3,.75,.08,'Madeira clara')
    q.face([(-w/2+.16,-.86,.06),(w/2-.16,-.86,.06),(w/2-.16,-.86,.85),(-w/2+.16,-.86,.85)],'Pano '+e)
    for s in (-1,1):
        q.block(s*(w/2-.2),-.5,.42,.08,.68,.86,'Madeira')
    bens(q,w-.3,tipo,sorte)
    x, d, _ = q.ponto(sorte.uniform(-.7,.7),.35)
    alguem(x,d,turn-pi/2+sorte.uniform(-.4,.4),maos=((.42,-.2,1.05),(.42,.2,1.05)))
    livre.reserve(*q.ponto(0,0)[:2],w*q.fator+.2,l*q.fator+.2,turn,fixed=True)
    return q


def fogo(q, u, v, r=.3, w=0., lenha=True):
    """Burning logs."""
    for i in range(5 if lenha else 0):
        a = tau*i/5+.3
        q.tube((u+1.3*r*cos(a),v+1.3*r*sin(a),w+.03),(u-.1*r*cos(a),v-.1*r*sin(a),w+.55*r),.16*r+.02,'Terra escura',n=5)
    for i in range(4):
        a, h = 1.57*i+.5, (1.75,1.2,1.5,1.1)[i]*r
        lathe(q,u+.3*r*cos(a),v+.3*r*sin(a),[(w+.05,.3*r),(w+.3*h,.4*r),(w+.65*h,.2*r),(w+h,.01)],'Chama' if i%2 else 'Lume',6,a)


# --- The joust ---
def cavalo(q, pelo, crina, patas, rabo=(-1.95,0.,1.05)):
    """A horse 1.6 m high at the withers that looks along u. patas are four paths from the hip or the shoulder to the hoof."""
    membro(q,((-1.14,0,1.34),(-.98,0,1.31),(-.58,0,1.25),(0.,0,1.21),(.5,0,1.25),(.84,0,1.36),(1.02,0,1.43)),((.1,.14),(.27,.33),(.31,.36),(.32,.37),(.29,.37),(.23,.31),(.14,.2)),pelo,10)
    membro(q,((.7,0,1.42),(1.,0,1.8),(1.3,0,2.1)),((.17,.32),(.13,.23),(.1,.16)),pelo,8)
    membro(q,((1.2,0,2.17),(1.4,0,2.06),(1.7,0,1.82),(1.84,0,1.7)),((.08,.11),(.11,.165),(.075,.1),(.062,.075)),pelo,8)
    for v in (-.07,.07):
        q.tube((1.25,v,2.2),(1.22,1.3*v,2.4),.045,pelo,.008,4)
    cristas = [(.72,1.72),(1.,2.06),(1.24,2.3),(1.32,2.27),(1.1,1.95),(.86,1.64)]
    fatia(q,cristas[::-1],-.035,.035,crina)
    membro(q,((-1.1,0,1.44),(-1.42,.0,1.46),(-1.72,.02,1.3),rabo),(.05,.1,.11,.02),crina,6)
    for i,p in enumerate(patas):
        g = .165 if i < 2 else .125
        membro(q,p,(g,.085,.055,.05),pelo,6)
        a, o = np.array(p[-1]), unit(np.array(p[-1])-np.array(p[-2]))
        q.tube(tuple((a-.02*o).tolist()),tuple((a+.1*o).tolist()),.055,'Sombra',.075,6)


GALOPE = (((-.85,-.17,1.22),(-.92,-.2,.8),(-1.3,-.2,.5),(-1.42,-.2,.1)), ((-.85,.17,1.22),(-.5,.2,.84),(-.76,.2,.48),(-.44,.2,.1)),
          ((.72,-.16,1.14),(1.14,-.18,.92),(1.52,-.18,.7),(1.74,-.18,.5)), ((.72,.16,1.14),(1.1,.18,.86),(.98,.18,.5),(.72,.18,.42)))
PARADO = (((-.85,-.17,1.22),(-.82,-.19,.78),(-.98,-.19,.44),(-.94,-.19,.1)), ((-.85,.17,1.22),(-.78,.19,.78),(-.92,.19,.44),(-.86,.19,.1)),
          ((.72,-.16,1.14),(.74,-.17,.7),(.72,-.17,.4),(.74,-.17,.1)), ((.72,.16,1.14),(.8,.17,.72),(.76,.17,.4),(.8,.17,.1)))


def manta(q, u0, u1, cor, borda, n=8, onda=0., flare=.12):
    """The cloth that covers a horse from its back to below the knee, between u0 and u1, and its lining."""
    for m,pts in ((cor,((.47+flare,.62),(.42,1.0),(.36,1.4),(.2,1.62),(-.2,1.62),(-.36,1.4),(-.42,1.0),(-.47-flare,.62))), (borda,((.487+flare,.5),(.47+flare,.62)))):
        for lado,dentro in ((l,o) for l in ((1,) if m == cor else (1,-1)) for o in (0.,.025)):
            vs = []
            for i in range(n+1):
                t = i/n
                u, curl = u0+(u1-u0)*t, sin(9.*t+onda)
                for v,w in (pts if lado > 0 else [(-v,w) for v,w in pts[::-1]]):
                    baixo = max(0.,1.-(w-.5)/.7)
                    vs.append((u-.16*baixo,(v-(dentro if v > 0 else -dentro))*(1.+.07*curl*baixo),w-dentro*.6+.035*curl*baixo))
            c = len(pts)
            q.add(vs,[(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j)[::-1 if dentro else 1] for i in range(n) for j in range(c-1)],m)


def justador(b, x, d, turn, cor, borda, pelo, k):
    """A knight at full gallop with his lance across the neck of the horse, under cloth in his colour."""
    q = real(b,x,d,turn,k)
    v, o = 'Veste '+cor, 'Veste '+borda
    cavalo(q,pelo,'Madeira velha' if pelo != 'Madeira velha' else 'Sombra',GALOPE,(-2.1,0.,1.12))
    manta(q,-1.24,-.06,v,o,9,.4)
    manta(q,.2,1.02,v,o,7,2.)
    for s in (0,1):                                               # the cloth closes behind the tail and before the chest
        u, t = ((-1.25,-.1),(1.03,.06))[s]
        f = [(u+t*1.5,-.56,.56),(u+t*1.5,.56,.56),(u,.4,1.2),(u-.4*t,.18,1.62),(u-.4*t,-.18,1.62),(u,-.4,1.2)]
        q.face(f[::-1] if s == 0 else f,v)
        q.face([(a+.01*(1 if s else -1),b_,c) for a,b_,c in ([(u+t*1.6,-.57,.46),(u+t*1.6,.57,.46),(u+t*1.5,.55,.6),(u+t*1.5,-.55,.6)][::1 if s else -1])],o)
    membro(q,((.74,0,1.44),(1.01,0,1.82),(1.28,0,2.12)),((.2,.35),(.155,.26),(.125,.185)),v,8)     # hood and head plate of the horse
    membro(q,((1.2,0,2.18),(1.4,0,2.08),(1.62,0,1.9)),((.1,.13),(.125,.18),(.095,.125)),v,8)
    q.face([(1.3,-.07,2.27),(1.72,-.05,1.93),(1.72,.05,1.93),(1.3,.07,2.27)],'Aço')
    for s in (-1,1):
        q.block(1.46,s*.115,2.1,.07,.03,.06,'Sombra')
        q.tube((1.7,s*.09,1.8),(.5,s*.3,1.86),.018,'Couro',n=3)
    q.block(-.08,0,1.66,.62,.5,.14,'Couro')                       # high saddle
    q.block(-.42,0,1.86,.09,.46,.4,o)
    q.block(.24,0,1.8,.08,.36,.3,o)
    j = 1.72
    membro(q,((-.12,0,j),(-.06,0,j+.32),(.03,0,j+.6),(.06,0,j+.7)),((.2,.16),(.2,.16),(.27,.165),(.1,.09)),v,9)
    for s in (-1,1):
        membro(q,((-.08,.16*s,j+.02),(.32,.42*s,j-.3),(.28,.46*s,j-.82)),(.12,.095,.07),'Aço',6)
        q.block(.36,.46*s,j-.9,.34,.12,.1,'Aço')
    lathe(q,.1,0,[(j+.62,.14),(j+.72,.155),(j+.98,.15),(j+1.03,.11),(j+1.05,.03)],'Aço',10)
    q.block(.245,0,j+.86,.03,.21,.035,'Sombra')
    q.block(.1,0,j+.98,.33,.045,.1,o)
    membro(q,((.08,0,j+1.02),(-.02,0,j+1.26),(-.24,0,j+1.32),(-.5,0,j+1.16)),(.04,.08,.075,.02),o,6)     # plume
    membro(q,((.02,-.27,j+.52),(-.2,-.46,j+.24),(.16,-.42,j+.12)),(.085,.075,.065),'Aço',6)
    membro(q,((.02,.27,j+.52),(.05,.46,j+.24),(.32,.4,j+.22)),(.085,.075,.065),'Aço',6)
    ponta = np.array((3.5,.5,j+.3))
    punho = np.array((.16,-.42,j+.13))
    eixo = unit(ponta-punho)
    for i in range(9):                                            # striped lance
        a, e = punho+eixo*(-.9+.5*i), punho+eixo*(-.4+.5*i)
        q.tube(tuple(a.tolist()),tuple(e.tolist()),.058-.0035*i,v if i%2 else 'Veste creme',.055-.0035*i,6)
    a, e = punho+eixo*.08, punho+eixo*.34
    q.tube(tuple(a.tolist()),tuple(e.tolist()),.19,'Aço',.055,9)
    f = Peca(q,.36,.5,j+.24,.42)                                  # the shield on his left arm, tilted forward
    escudo = [(0,-.42),(.2,-.2),(.27,.08),(.27,.36),(-.27,.36),(-.27,.08),(-.2,-.2)]
    f.add([(u*.9,.03,w) for u,w in escudo]+[(u*.9,-.03,w) for u,w in escudo],[tuple(range(7))[::-1],tuple(range(7,14))]+[(i,(i+1)%7,7+(i+1)%7,7+i) for i in range(7)],o)
    f.add([(u*.68,.036,w*.8+.01) for u,w in escudo],[tuple(range(7))[::-1]],v)
    vs = []                                                       # a cloak behind his back
    for i in range(7):
        t = i/6
        for w in (-1,0,1):
            vs.append((-.16-.95*t+.05*sin(6*t+w),w*(.22+.12*t),j+.6-.5*t-.13*t*sin(5*t)))
    q.add(vs,[(3*i+j_,3*i+j_+1,3*i+j_+4,3*i+j_+3) for i in range(6) for j_ in (0,1)],o)
    q.add([(a,b_,c-.02) for a,b_,c in vs],[(3*i+j_,3*i+j_+1,3*i+j_+4,3*i+j_+3)[::-1] for i in range(6) for j_ in (0,1)],v)


arraial, a = city_parts(), city_parts()                           # everything of wood and cloth, and the horses
LX, LD, LL, LW, LT = LICA
lista = Peca(arraial,LX,LD,chao(LX,LD),LT)
kl = escala(LD)
n = 14
for i in range(n+1):                                              # the barrier between the riders, with cloth over its boards
    u = -5.3+10.6*i/n
    lista.block(u,0,.42,.09,.12,.98,'Madeira')
    lista.block(u,0,.94,.13,.16,.05,'Pano ouro')
for i in range(n):
    u, r = -5.3+10.6*(i+.5)/n, 10.6/n-.1
    m = 'Veste '+('rubro','creme','azul','creme')[i%4]
    lista.block(u,0,.52,r,.05,.6,m)
    lista.block(u,-.03,.79,r,.04,.05,'Pano ouro')
    lista.block(u,-.03,.23,r,.04,.04,'Pano ouro')
justador(a,-4.35,-23.75,LT,'rubro','ouro','Couro',1.36)
justador(a,1.35,-21.0,LT+pi,'azul','creme','Casca clara',1.36)
pronto(a,'Justa • cavaleiros')

cerca = real(arraial,LX,LD,LT)
y = -LW/kl/2-.15                                                  # a low fence in front of the lists, with plain shields
for i in range(13):
    u = (i-6)*1.92
    cerca.block(u,y,.4,.1,.1,.95,'Madeira')
    if i%6 == 0:
        x, d, z = cerca.ponto(u,y,3.1)
        cerca.tube((u,y,.8),(u,y,3.15),.035,'Madeira clara',.025,5)
        bandeira(x,d,z,.62,'Veste '+('rubro','ouro','azul')[i//6],.26,1.)
    if i < 12:
        for w in (.42,.76):
            cerca.block(u+.96,y+.004,w,1.92,.05,.07,'Madeira clara')
        if i%2:
            e = Peca(cerca,u+.96,y-.06,.02)
            polygon(e,[(0,.2),(.17,.38),(.22,.6),(.22,.82),(-.22,.82),(-.22,.6),(-.17,.38)],0,.04,'Veste '+CORES[i%5])
            polygon(e,[(0,.31),(.045,.36),(.045,.81),(-.045,.81),(-.045,.36)],-.006,.03,'Veste creme' if i%4 == 1 else 'Veste ouro')
for s in (-1,1):                                                  # the squires wait at both ends with fresh lances
    for i in range(5):
        a_ = s*(LL/kl/2+.25+.12*i)
        cerca.tube((a_,-1.9+.1*i,.02),(a_+.1*s,-1.6+.1*i,3.1),.035,'Veste '+('rubro' if s < 0 else 'azul') if i%2 else 'Veste creme',.02,5)
livre.reserve(LX,LD,LL+.8,LW+1.,LT,fixed=True)
for s in (-1,1):                                                  # tall torches light the lists
    for u in (-.5,-.17,.17,.5) if s > 0 else (-.5,.04,.5):
        a_, e = u*(LL/kl+.9), s*(LW/kl/2+.12)
        cerca.tube((a_,e,-.1),(a_,e,2.7),.055,'Madeira velha',n=6)
        tocheiro(cerca,a_,e,2.66,1.7)
        luzes.append(('Liça',cerca.ponto(a_,e-s*.3,4.1),95. if s > 0 else 110.,.2,'ffab5c'))

# The stand of the guests, with three rows of seats under a striped roof.
palanque = real(arraial,-3.1,-16.55,-.04,1.13)
w = 12.2
for i in range(3):
    palanque.block(0,-.95+.95*i,.5+.24*i,w,.95-.004*i,1.+.48*i,'Madeira')
    palanque.block(0,-1.38+.95*i,1.+.48*i+.02,w+.06,.1,.045,'Madeira clara')
for i in range(12):
    m = 'Veste '+('rubro','creme')[i%2]
    u = (i-5.5)*w/12
    f = palanque
    f.face([(u-w/24,-1.47,.1),(u+w/24,-1.47,.1),(u+w/24,-1.47,1.2),(u-w/24,-1.47,1.2)],m)
    if i%2:
        polygon(f,[(u,.34),(u+.18,.54),(u+.22,.78),(u+.22,1.02),(u-.22,1.02),(u-.22,.78),(u-.18,.54)],-1.52,.04,'Veste '+('azul','ouro','verde')[i//2%3])
palanque.block(0,-1.5,1.24,w+.1,.1,.07,'Madeira clara')
lona(Peca(palanque,0,.1),w+.5,4.1,3.75,.62,'rubro','creme',14,'Madeira clara',.36)
for i in range(1,4):
    for v,h in ((-1.87,3.75),(2.07,4.36)):
        palanque.tube((-w/2-.17+i*(w+.34)/4,v,0),(-w/2-.17+i*(w+.34)/4,v,h),.055,'Madeira clara',n=6)
q = Peca(palanque,0,-.55)                                         # the seat of the count under a roof of its own
frieze(q,0,0,[(4.16,3.3,3.1),(4.42,3.2,3.),(5.05,1.2,1.1),(5.6,.08,.08)],'Pano azul')
frieze(q,0,0,[(4.13,3.36,3.16),(4.2,3.36,3.16)],'Pano ouro')
for i in range(7):
    u = (i-3)*.47
    q.face([(u-.235,-1.59,3.92),(u,-1.59,3.72),(u+.235,-1.59,3.92),(u+.235,-1.59,4.15),(u-.235,-1.59,4.15)],'Pano ouro' if i%2 else 'Pano azul')
q.tube((0,0,5.5),(0,0,6.9),.035,'Madeira clara',.025,5)
bandeira(*q.ponto(0,0,6.85),.95,'Veste azul',.5,.4)
for i in range(5):
    if i != 2:
        u = (i-2)*(w+.3)/4
        palanque.tube((u,2.07,4.3),(u,2.07,5.7),.03,'Madeira clara',.02,5)
        bandeira(*palanque.ponto(u,2.07,5.66),.62,'Veste '+('ouro','rubro','','verde','ouro')[i],.27,1.)
for i in range(3):
    for j in range(13):
        u = (j-6)*.9+sorte.uniform(-.12,.12)
        if sorte.random() < .9 and not (i == 0 and abs(u) < 1.2):
            x, d, z = palanque.ponto(u,-.88+.95*i,.58+.48*i)
            alguem(x,d,palanque.turn-pi/2+sorte.uniform(-.35,.35),z,1.12,sentado=True,saia=False)
for u,v,m in ((-.42,'Veste ouro','Veste vinho'),(.42,'Veste creme','Veste azul')):
    x, d, z = palanque.ponto(u,-.9,.62)
    alguem(x,d,palanque.turn-pi/2,z,1.16,sentado=True,saia=False,veste=v,baixo=m,chapeu='Pano ouro',manto=None,mulher=False)
livre.reserve(-3.1,-16.5,6.9,2.7,-.04,fixed=True)

# --- Crafts ---
FUMO = []                                                         # mouths of smoke: name, place, height and width
q = real(arraial,2.45,-14.1,.12,1.12)                              # the forge
for u in (-1.75,1.75):
    for v,h in ((-1.2,2.35),(1.25,3.)):
        q.tube((u,v,-.1),(u,v,h),.08,'Madeira velha',n=6)
    q.tube((u,-1.2,2.3),(u,1.25,2.95),.06,'Madeira velha',n=5)
for i in range(7):
    v0, v1 = -1.5+.43*i, -1.5+.43*i+.5
    fatia(Peca(q,0,0,0,pi/2),[(v0,2.24+.265*(v0+1.5)),(v1,2.24+.265*(v1+1.5)),(v1,2.31+.265*(v1+1.5)),(v0,2.31+.265*(v0+1.5)+.04)],-2.05-.008*i,2.05+.008*i,'Madeira velha' if i%2 else 'Madeira')
q.block(-.75,.62,.42,1.5,1.,.86,'Rocha')
q.block(-.75,.62,.9,1.3,.8,.1,'Terra escura')
fogo(q,-.75,.5,.3,.92,False)
frieze(q,-.75,.75,[(1.75,1.5,.95),(1.86,1.5,.95),(2.6,.55,.5),(3.75,.5,.46)],'Tijolo')
frieze(q,-.75,.75,[(3.72,.62,.58),(3.84,.62,.58)],'Rocha')
FUMO.append(('Forja',q.ponto(-.75,.75,3.84),3.4,.12))
luzes.append(('Forja',q.ponto(-.6,-.5,1.5),34.,.2,'ff8a3c'))
barra(q,(-1.95,.7,1.05),(-1.5,.7,1.02),.5,.34,'Couro')
q.vertical(.62,-.55,0,.55,.24,'Tronco',n=9)
q.block(.62,-.55,.62,.3,.2,.16,'Ferro')
q.block(.66,-.55,.76,.62,.2,.13,'Ferro')
q.tube((.95,-.55,.77),(1.2,-.55,.79),.07,'Ferro',.01,6)
q.block(.5,-.55,.84,.36,.05,.03,'Lume')
barril(q,1.35,.75,0,.32,.75)
for i in range(4):
    e = Peca(q,1.95,-.75+.42*i,.0,pi/2)
    polygon(e,[(0,.95),(.15,1.12),(.19,1.4),(-.19,1.4),(-.15,1.12)],0,.04,('Aço','Veste rubro','Aço','Veste azul')[i])
x, d, _ = q.ponto(.62,.12)
alguem(x,d,q.turn-pi/2,None,1.15,mulher=False,veste='Couro',baixo='Madeira velha',chapeu=None,maos=((.2,-.34,1.92),(.42,.1,1.0)))
q.tube((.98,-.2,1.94),(.72,-.5,2.16),.028,'Madeira',n=5)
q.block(.72,-.52,2.17,.13,.26,.13,'Ferro')
x, d, _ = q.ponto(-1.6,-.35)
alguem(x,d,q.turn+.9,None,1.1,mulher=False,veste='Veste cru',maos=((.42,-.1,1.05),(.42,.15,1.05)))
livre.reserve(2.45,-14.1,2.3,1.7,fixed=True)

q = real(arraial,-2.5,-30.1,-.08,1.12)                             # the bread oven, with loaves like small castles beside it
q.block(-.6,.35,.42,2.1,1.9,.9,'Rocha')
redondo(q,-.6,.42,[(.84,.98),(1.05,.96),(1.3,.82),(1.52,.56),(1.64,.25),(1.67,.03)],'Barro',14)
polygon(Peca(q,-.6,0),[(-.42,.86),(.42,.86),(.42,1.3)]+[(.42*cos(a),1.3+.2*sin(a)) for a in np.linspace(.3,pi-.3,6)]+[(-.42,1.3)],-.66,.5,'Tijolo')
polygon(Peca(q,-.6,0),[(-.27,.9),(.27,.9),(.27,1.18)]+[(.27*cos(a),1.18+.16*sin(a)) for a in np.linspace(.3,pi-.3,6)]+[(-.27,1.18)],-.666,.4,'Interior')
quad(q,-.6,-.672,.9,.4,.16,'Lume')
q.vertical(-.6,.75,1.4,2.15,.15,'Tijolo',.13,8)
FUMO.append(('Forno',q.ponto(-.6,.75,2.15),1.7,.12))
luzes.append(('Forno',q.ponto(-.5,-1.5,1.3),30.,.2,'ff9444'))


def fogaca(q, u, v, w, k=1.):
    """The sweet bread of the feast: a round loaf with the four turrets of the castle on it."""
    f = Peca(q,u,v,w,.4,k)
    redondo(f,0,0,[(0.,.15),(.05,.19),(.13,.185),(.17,.14)],'Pão',9)
    f.block(0,0,.24,.2,.2,.18,'Pão')
    for i in (-1,1):
        for j in (-1,1):
            lathe(f,i*.095,j*.095,[(.14,.05),(.36,.048),(.38,.06),(.52,.006)],'Pão',6)
    lathe(f,0,0,[(.3,.07),(.42,.06),(.44,.075),(.62,.006)],'Pão',6)


t = Peca(q,1.35,-.25,0,.06)
t.block(0,0,.84,1.5,.75,.07,'Madeira clara')
for i in (-1,1):
    for j in (-1,1):
        t.block(i*.66,j*.3,.4,.07,.07,.82,'Madeira')
for i in range(4):
    fogaca(t,-.54+.36*i,.12*(-1)**i,.875,.88)
for i in range(4):
    for j in range(3-(i > 1)):
        q.tube((-2.15+.05*j,-.2+.24*i-.12*(j%2),.1+.19*j),(-1.75+.05*j,-.24+.24*i-.12*(j%2),.1+.19*j),.095,'Tronco',n=6)
x, d, _ = q.ponto(-.2,-1.55)
alguem(x,d,q.turn+pi/2+.2,None,1.15,mulher=False,veste='Veste creme',chapeu='Veste creme',maos=((.35,-.12,1.08),(.75,.02,1.06)))
q.tube((-.12,-1.9,1.0),(-.55,-.72,1.02),.025,'Madeira clara',n=5)
q.block(-.6,-.62,1.02,.28,.34,.03,'Madeira clara')
x, d, _ = q.ponto(1.4,.6)
alguem(x,d,q.turn-pi/2,None,1.1,mulher=True,veste='Veste vinho',manto='Veste creme',maos=((.4,-.2,1.),(.4,.2,1.)))
livre.reserve(-2.5,-30.1,3.2,2.2,fixed=True)

q = real(arraial,1.05,-29.5,.1,1.12)                               # the spit over the fire
for s in (-1,1):
    for t in (-1,1):
        q.tube((s*1.05,t*.38,0),(s*1.05,-t*.09,1.24),.04,'Madeira velha',n=5)
q.tube((-1.3,0,1.08),(1.5,0,1.08),.03,'Ferro',n=6)
q.tube((1.5,0,1.08),(1.5,.0,.84),.025,'Ferro',n=5)
membro(q,((-.72,0,1.08),(-.5,0,1.07),(-.1,0,1.05),(.32,0,1.08),(.52,0,1.1),(.76,0,1.08)),((.09,.1),(.2,.21),(.24,.25),(.2,.21),(.14,.15),(.06,.07)),'Pão',9)
for u in (-.42,.24):
    for v in (-.12,.12):
        q.tube((u,v,.92),(u+.2,v,.74),.045,'Pão',.03,5)
for i in range(7):
    q.tube((-.8+.27*i,-.3,.05),(-.7+.27*i,.3,.09),.055,'Terra escura',n=5)
q.block(0,0,.06,1.7,.42,.07,'Lume')
fogo(q,-.35,0,.24,.06,False)
fogo(q,.4,.02,.2,.06,False)
FUMO.append(('Assador',q.ponto(0,0,1.45),1.5,.13))
luzes.append(('Assador',q.ponto(0,-.7,.9),34.,.2,'ff8f40'))
x, d, _ = q.ponto(1.72,-.42)
alguem(x,d,q.turn+pi/2+.3,None,1.12,mulher=False,veste='Veste rubro',maos=((.38,-.06,.88),(.3,.26,1.06)))
barril(q,-1.75,.6,0,.33,.95)
barril(q,-1.15,.85,0,.33,.95)
q.block(-1.45,.72,.99,1.35,.5,.05,'Madeira clara')
for i in range(4):
    lathe(q,-1.95+.3*i,.72,[(1.015,.05),(1.15,.055)],'Barro',6)
x, d, _ = q.ponto(-1.4,1.35)
alguem(x,d,q.turn-pi/2,None,1.1,mulher=True,veste='Veste verde',maos=((.35,-.2,1.05),(.35,.22,1.12)))
livre.reserve(1.05,-29.5,3.2,2.,fixed=True)


def trabuco(x, d, turn, k=1.):
    """A trebuchet just after its shot: the arm stands up, the box with the stones hangs low."""
    q = real(arraial,x,d,turn,k)
    m, c = 'Madeira','Madeira clara'
    for v in (-1.05,1.05):
        q.block(0,v,.42,5.4,.26,.28,m)
        for u in (-2.3,2.3):
            barra(q,(u,v,.5),(.12*(1 if u > 0 else -1),.92*v,3.75),.2,.2,m)
        barra(q,(-1.25,.97*v,2.0),(1.25,.97*v,2.0),.14,.18,c)
        barra(q,(0,v,.5),(0,.93*v,3.7),.18,.18,m)
        q.block(0,.93*v,3.82,.5,.3,.3,m)
        for u in (-2.35,2.35):
            q.tube((u,v*1.17-.09,.42),(u,v*1.17+.09,.42),.42,c,n=12)
            q.tube((u,v*1.17-.13,.42),(u,v*1.17+.13,.42),.1,'Ferro',n=7)
    for u in (-2.35,-.8,.9,2.35):
        q.block(u,0,.4,.22,2.3,.2,m)
    q.tube((0,-1.25,3.85),(0,1.25,3.85),.09,'Ferro',n=8)
    eixo, alto_ = np.array((0,0,3.85)), np.array((-.66,0,.751))
    a, e = eixo-alto_*1.35, eixo+alto_*4.6
    for i in range(4):
        p, t = a+(e-a)*i/4, a+(e-a)*(i+1)/4
        g = .34-.05*i
        barra(q,tuple(p.tolist()),tuple(t.tolist()),g,g,c)
        q.tube(tuple((t-alto_*.1).tolist()),tuple((t+alto_*.06).tolist()),.2-.022*i,'Palha',n=7)
    caixa = a+np.array((0,0,-.95))
    q.block(caixa[0],0,caixa[2],1.35,1.35,1.15,m)
    for w in (-.4,.0,.4):
        q.block(caixa[0],0,caixa[2]+w,1.41,1.41,.09,'Ferro')
    for v in (-.5,.5):
        q.tube((a[0],v*.4,a[2]),(caixa[0],v,caixa[2]+.55),.05,'Ferro',n=5)
    funda = e+np.array((-1.05,0,-2.3))
    for v in (-.05,.05):
        q.tube(tuple(e.tolist()),(funda[0],v*3,funda[2]),.025,'Palha',n=4)
    q.block(funda[0],0,funda[2]-.05,.4,.34,.08,'Couro')
    q.tube((1.7,-.9,.9),(1.7,.9,.9),.16,c,n=8)
    for i in range(3):
        q.tube((1.7+.5*cos(i*2.09),-.94,.9+.5*sin(i*2.09)),(1.7,-.94,.9),.04,m,n=4)
    for u,v,r in ((3.3,-.9,.24),(3.75,-.6,.22),(3.5,-.2,.25),(3.52,-.62,.2)):
        lathe(q,u,v,[(0,.6*r),(.5*r,r),(1.1*r,1.02*r),(1.7*r,.6*r),(1.95*r,.1*r)],'Rocha',8)
    for u,v,o in ((3.9,.9,2.8),(-3.4,-1.2,.3),(1.9,-1.9,1.5)):
        X, D, _ = q.ponto(u,v)
        alguem(X,D,q.turn+o,None,1.1*k,mulher=False)
    livre.reserve(x,d,5.6*q.fator,3.*q.fator,turn,fixed=True)


def torre_de_assalto(x, d, turn, k=1.):
    """A siege tower of timber on four wheels, clad with planks and hides, its bridge half lowered."""
    q = real(arraial,x,d,turn,k)
    m, c, H = 'Madeira','Madeira clara',6.4
    larg = lambda w: 3.1-.13*w
    for u in (-1.35,1.35):
        for v in (-1.,1.):
            q.tube((u,v*1.62-.1,.55),(u,v*1.62+.1,.55),.55,c,n=14)
            q.tube((u,v*1.62-.15,.55),(u,v*1.62+.15,.55),.12,'Ferro',n=7)
    frieze(q,0,0,[(.6,3.3,3.1),(.86,3.3,3.1)],m)
    for f_k,f,span,y in lados(q,3.1,2.9):
        def P(s, w, o=0.):                                        # a point of the sloping wall, s from -1 to 1
            g = .5*larg(w)
            return s*g, -(g-(.1 if f_k%2 == 0 else 0.))-o, w
        for s in (-1,1):
            barra(f,P(s*.97,.8),P(s*.97,H+.75),.2,.2,m)
        for w in (.86,2.6,4.35,6.1):
            barra(f,P(-1,w,.03),P(1,w,.03),.16,.2,m)
        if f_k%2 == 0 or f_k == 3:
            for i in range(9):                                    # planks, with loopholes on the middle floor
                s, r = -1+2*(i+.5)/9, .105
                for a_,e_ in ((.95,2.52),(2.7,4.27)):
                    if e_ > 4. and i in (2,6):
                        q_ = ((a_,a_+.5),(a_+1.05,e_))
                    else:
                        q_ = ((a_,e_),)
                    for lo,hi in q_:
                        f.face([P(s-r,lo,-.03),P(s+r,lo,-.03),P(s+r,hi,-.03),P(s-r,hi,-.03)],('Madeira velha','Madeira','Madeira velha','Couro')[(i*7+int(a_))%4])
            f.face([P(-.97,1.,-.1),P(.97,1.,-.1),P(.97,4.3,-.1),P(-.97,4.3,-.1)],'Sombra')
            f.face([P(-.97,4.3,-.12),P(.97,4.3,-.12),P(.97,1.,-.12),P(-.97,1.,-.12)],'Sombra')
        for s in (-1,1):
            barra(f,P(-.9*s,4.42),P(.9*s,6.05),.1,.12,c)
        for i in range(5):
            s = -.8+.4*i
            f.block(*P(s,H+.42,.06),.36,.09,.72 if i%2 else 1.05,'Madeira velha')
    g = larg(6.1)
    q.block(0,0,6.12,g-.1,g-.2,.1,c)
    barra(q,(-1.05,.95,6.1),(-2.5,.95,7.2),.1,.1,c)
    barra(q,(-1.05,-.6,6.1),(-2.5,-.6,7.2),.1,.1,c)
    barra(q,(-1.15,.17,6.2),(-2.6,.17,7.32),1.75,.07,m)
    for s in (.5,-.6):
        q.tube((-2.5,s,7.2),(-1.05,s,7.6),.025,'Palha',n=4)
    q.tube((.7,.6,6.1),(.7,.6,9.2),.045,c,.03,6)
    bandeira(*q.ponto(.7,.6,9.15),1.5*q.fator,'Veste verde',.8*q.fator,.5,n=11)
    for u,v,o in ((-.3,-.5,-1.9),(.45,-.2,-1.2)):
        X, D, z = q.ponto(u,v,6.17)
        alguem(X,D,q.turn+o,z,1.05*k,mulher=False,chapeu='Aço',manto=None)
    livre.reserve(x,d,3.6*q.fator,3.6*q.fator,turn,fixed=True)


trabuco(-6.8,-28.9,.2,1.)
torre_de_assalto(7.75,-25.6,-.2,.95)

# --- The procession of the bread bearers ---
def fogaceira(s, o, faixa):
    """A girl in white with a coloured sash who carries the bread on her head, on the path to the castle."""
    x, d, t = CAMINHO.at(s,o)
    q = real(GENTE[0 if d < -27. else 1],x,d,t,1.12)
    quantos[0] += 1
    figura(q,'Veste creme','Veste creme',sorte.choice(('Madeira velha','Terra escura','Couro')),maos=((.06,-.24,1.86),(.02,.36,.92)),saia=True)
    redondo(q,0,0,[(.92,.155),(1.,.142),(1.08,.15)],faixa,7,.3,stretch=1.2,caps=False)
    redondo(q,0,0,[(.0,.285),(.05,.285),(.09,.27)],faixa,7,.3,stretch=1.12,caps=False)
    q.block(-.17,.05,.82,.03,.16,.4,faixa)
    redondo(q,-.01,0,[(1.78,.12),(1.82,.15),(1.85,.12)],'Veste creme',8)
    fogaca(q,-.01,0,1.85,1.12)


par = .3
for i in range(9):
    for o in (-par,par):
        fogaceira(CAMINHO.em(-35.4)+1.86*i+.25*(o > 0),o*1.3,'Veste '+('rubro','azul','ouro')[i%3])
for i,(x,d,cor) in enumerate(((2.95,-16.7,'rubro'), (3.5,-17.05,'azul'), (4.05,-16.8,'ouro'), (3.3,-15.95,'verde'), (3.9,-15.95,'vinho'))):       # drummers beside the lists
    t = -pi/2-.12-.05*i
    alguem(x,d,t,None,1.16,mulher=False,veste='Veste '+cor,baixo='Veste creme',chapeu='Veste '+cor,manto=None,maos=((.4,-.24,1.28),(.46,.2,1.14)))
    q = real(GENTE[1],x,d,t,1.16)
    redondo(q,.42,0,[(.52,.27),(.98,.27)],'Veste '+('ouro','creme','azul','rubro','creme')[i],12)
    lathe(q,.42,0,[(.975,.255),(.99,.25)],'Veste creme',12)
    for w in (.5,.95):
        lathe(q,.42,0,[(w,.285),(w+.055,.285)],'Madeira clara',12)
    for j in range(8):                                            # the cords of the drum
        c = tau*j/8
        q.tube((.42+.278*cos(c),.278*sin(c),.55),(.42+.278*cos(c+pi/8),.278*sin(c+pi/8),.95),.012,'Veste cru',n=3)
    for v,m in ((-.24,(.4,1.28)),(.2,(.46,1.14))):
        q.tube((m[0],v,m[1]),(m[0]+.1,.35*v,1.02),.016,'Madeira',n=4)
for o,cor in ((-.4,'azul'),(.4,'rubro')):                         # and two men with standards at their head
    x, d, t = CAMINHO.at(CAMINHO.em(-15.9),o)
    alguem(x,d,t,None,1.12,mulher=False,veste='Veste '+cor,maos=((.3,-.06,1.2),(.3,.06,.95)))
    q = real(arraial,x,d,t,1.12)
    q.tube((.31,0,.5),(.31,0,3.5),.03,'Madeira clara',n=5)
    lathe(q,.31,0,[(3.48,.02),(3.54,.06),(3.62,.05),(3.68,.01)],'Pano ouro',6)
    x, d, z = q.ponto(.31,0,3.42)
    bandeira(x,d,z,.62,'Veste '+cor,.5,.6)

# --- Tents and stalls ---
for x,d,R,h,H,a_,e,cor,p,k in (
        # The two large ones in the foreground.
        (-6.4,-42.4,2.5,2.2,4.7,'azul','creme','ouro',.35,1.), (8.1,-41.6,2.5,2.2,4.8,'rubro','creme','ouro',-.45,1.), (-12.4,-39.6,2.2,2.1,4.3,'verde','creme','rubro',.5,1.),
        (14.2,-38.4,2.3,2.1,4.4,'ouro','creme','azul',-.4,1.), (-18.2,-37.,2.2,2.1,4.3,'rubro','ouro','creme',.4,1.), (19.6,-36.2,2.2,2.1,4.2,'azul','creme','rubro',-.4,1.),
        # The camp on the left, at the foot of the hill.
        (-8.6,-13.7,1.9,2.,4.1,'ouro','creme','rubro',.4,1.), (-11.6,-17.9,2.2,2.1,4.5,'rubro','creme','ouro',.4,1.05), (-14.9,-19.8,2.3,2.1,4.4,'azul','creme','ouro',.5,1.), (-18.6,-18.6,2.,2.,4.1,'verde','creme','ouro',.4,1.),
        (-12.2,-23.4,2.1,2.1,4.3,'creme','ouro','azul',.6,1.), (-16.3,-25.,2.3,2.1,4.5,'rubro','creme','azul',.4,1.), (-20.4,-23.2,2.,2.,4.1,'ouro','creme','verde',.4,1.), (-14.6,-14.2,1.9,2.,4.,'creme','azul','rubro',.4,1.),
        (-19.4,-13.2,1.9,2.,4.,'rubro','creme','ouro',.5,1.),
        # Between the stand and the hill, and on the right beyond the path.
        (5.95,-9.5,1.8,2.,4.1,'azul','creme','rubro',-.1,1.05), (12.6,-23.8,2.2,2.1,4.4,'azul','ouro','rubro',-.5,1.), (16.6,-21.6,2.1,2.1,4.3,'rubro','creme','azul',-.5,1.), (20.6,-24.2,2.1,2.1,4.2,'verde','creme','ouro',-.4,1.),
        (12.,-30.6,2.1,2.1,4.3,'creme','rubro','ouro',-.5,1.), (17.4,-29.8,2.2,2.1,4.3,'ouro','creme','azul',-.5,1.), (-11.2,-31.8,2.1,2.1,4.2,'creme','rubro','azul',.6,1.), (-17.6,-31.4,2.1,2.1,4.3,'azul','creme','ouro',.4,1.)):
    pavilhao(arraial,x,d,R,h,H,a_,e,12 if abs(x) > 15. else 14,sorte.uniform(-.2,.2),cor,p,k)
for s,o,a_,e,tipo in ((2.2,2.7,'rubro','creme','pão'), (5.4,2.7,'azul','creme','barro'), (8.5,2.7,'ouro','creme','fruta'), (11.4,2.6,'verde','creme','panos'), (14.2,2.5,'rubro','ouro','barro'), (17.,2.5,'azul','creme','fruta')):
    x, d, t = MERCADO.at(s,o*escala(-12.))
    banca(arraial,x,d,t,a_,e,tipo)
for s,o,a_,e,tipo in ((5.2,2.6,'verde','creme','fruta'), (12.6,2.6,'ouro','creme','barro'), (16.2,2.6,'rubro','creme','panos')):
    x, d, t = ACAMPAMENTO.at(s,-o*escala(-12.))
    banca(arraial,x,d,t+pi,a_,e,tipo)


def fardo(q, u, v, w=0., t=0.):
    """A bale of straw."""
    f = Peca(q,u,v,w,t)
    f.block(0,0,.24,1.05,.52,.48,'Palha')
    for a in (-.27,.27):
        f.block(a,0,.243,.045,.535,.492,'Couro')


def carroca(x, d, t, carga='Palha'):
    """A two-wheeled cart, its shafts on the ground."""
    q = real(arraial,x,d,t)
    for v in (-.72,.72):
        q.tube((0,v-.05,.62),(0,v+.05,.62),.62,'Madeira',n=14)
        q.tube((0,v-.052-.02,.62),(0,v+.072,.62),.5,'Madeira clara',n=14)
        q.tube((0,v-.12,.62),(0,v+.12,.62),.11,'Ferro',n=7)
        barra(q,(-1.2,v*.7,.82),(2.7,v*.55,.1),.09,.1,'Madeira')
        barra(q,(-1.25,v*.8,1.2),(1.25,v*.8,1.1),.05,.42,'Madeira clara')
    q.block(0,0,.88,2.5,1.12,.08,'Madeira')
    if carga == 'Palha':
        redondo(q,0,0,[(.9,.95),(1.3,1.02),(1.65,.75),(1.86,.3),(1.9,.05)],'Palha',9,stretch=.62)
    else:
        for u in (-.75,0.,.75):
            barril(q,u,0,.92,.32,.8)
    livre.reserve(x,d,2.6*q.fator,1.4*q.fator,t,fixed=True)


def cavalo_parado(x, d, t, pelo, crina, cor=None, k=1.05):
    q = real(arraial,x,d,t,k)
    cavalo(q,pelo,crina,PARADO,(-1.42,.02,.62))
    if cor:
        manta(q,-1.1,.2,'Veste '+cor,'Veste creme',6)
    livre.reserve(x,d,1.7*q.fator,1.*q.fator,t,fixed=True)


carroca(-9.3,-34.8,.5)
carroca(10.2,-34.3,2.8,'barris')
carroca(11.4,-17.6,.4)
carroca(-22.6,-28.,.3,'barris')
cavalo_parado(-8.9,-24.6,.9,'Madeira','Sombra','azul')
cavalo_parado(-9.7,-22.3,-.5,'Casca clara','Couro','rubro')
cavalo_parado(-17.4,-21.6,2.7,'Couro','Sombra')
cavalo_parado(-13.8,-28.2,.2,'Terra escura','Sombra','verde')
cavalo_parado(14.6,-26.4,2.5,'Madeira','Sombra','ouro')
cavalo_parado(12.9,-18.7,-.2,'Couro','Madeira velha')
cavalo_parado(22.6,-19.4,.4,'Casca clara','Couro')
for x,d,t,n in ((-3.6,-36.6,.2,3), (5.6,-38.2,-.4,3), (-9.9,-27.4,.6,2), (10.6,-28.,-.3,3), (-4.2,-41.6,.3,4), (2.6,-42.4,-.2,2), (-15.6,-29.,.4,3), (15.6,-33.8,.1,3), (-4.9,-31.9,.1,2), (-22.,-33.,.5,3)):
    q = real(arraial,x,d,t)
    for i in range(n):
        fardo(q,(-.56,.56,0.,1.7)[i],(0,.03,.02,.3)[i],.485 if i == 2 else 0.,(.05,-.08,.12,1.2)[i])
    livre.reserve(x,d,1.9*q.fator,1.*q.fator,t,fixed=True)
for x,d in ((-.6,-27.5),(-4.6,-27.4),(3.3,-27.6),(6.9,-35.6),(-7.4,-33.6),(9.7,-20.9),(-10.4,-20.3),(13.6,-34.6),(-13.4,-34.),(4.9,-36.9)):
    q = real(arraial,x,d)
    for u,v in ((0,0),(.68,.12),(.3,.62))[:sorte.choice((1,2,3))]:
        barril(q,u,v)
    livre.reserve(x,d,1.,.8,fixed=True)
for x,d,k in ((-15.6,-22.5,1.),(17.8,-26.,1.)):                   # camp fires with a kettle
    q = real(arraial,x,d,.3)
    fogo(q,0,0,.36)
    for i in range(3):
        q.tube((.75*cos(2.1*i),.75*sin(2.1*i),0),(0,0,1.6),.035,'Madeira velha',n=5)
    q.tube((0,0,1.5),(0,0,.98),.012,'Ferro',n=4)
    lathe(q,0,0,[(.62,.12),(.7,.23),(.86,.25),(.98,.2)],'Ferro',9)
    if x < 0.:
        FUMO.append(('Acampamento',q.ponto(0,0,1.7),2.4,.12))
    luzes.append(('Fogueira',q.ponto(0,0,1.2),60.,.2,'ff9a48'))
    for i in range(5):
        X, D, _ = q.ponto(1.75*cos(1.25*i+.4),1.75*sin(1.25*i+.4))
        alguem(X,D,.3+1.25*i+.4+pi,sentado=i%2 == 0,saia=False,mulher=False)

# --- Torches and banners along the path ---
for i in range(10):
    for lado in (-1,1):
        x, d, t = CAMINHO.at(CAMINHO.em(-33.6)+2.85*i+.5*(lado > 0),lado*1.02)
        q = real(arraial,x,d,t)
        q.tube((0,0,-.1),(0,0,2.),.045,'Madeira velha',n=6)
        tocheiro(q,0,0,1.96,1.5)
        if (i+(lado > 0))%2:
            luzes.append(('Archote',q.ponto(0,0,3.4),62.,.16,'ffa552'))
for x,d,h,cor in ((2.15,-8.1,1.55,'azul'), (4.35,-8.,1.55,'rubro'), (1.75,-5.4,1.45,'ouro'), (3.95,-5.2,1.45,'azul'), (.55,-3.5,1.2,'rubro'), (4.2,-3.1,1.2,'ouro'), (.35,-10.2,1.6,'verde')):
    z = chao(x,d)
    arraial.tube((x,d,z-.1),(x,d,z+h+.72),.026,'Madeira clara',n=6)
    lathe(arraial,x,d,[(z+h+.7,.014),(z+h+.74,.04),(z+h+.79,.035),(z+h+.83,.006)],'Pano ouro',6)
    bandeira(x,d,z+h+.66,.46,'Veste '+cor,h*.86,.55,n=6)
pronto(arraial,'Festa medieval')

# --- The crowd ---
def grupo(x, d, n, r=.6, foco=None, k=1.):
    """People who stand together. They look at one another or at foco."""
    for i in range(n):
        a = tau*i/n+sorte.uniform(-.4,.4)
        X, D = x+r*cos(a)*sorte.uniform(.7,1.1), d+r*sin(a)*sorte.uniform(.7,1.1)
        alguem(X,D,(atan2(foco[1]-D,foco[0]-X) if foco else a+pi)+sorte.uniform(-.3,.3),None,k)


for u in (-7.4,-6.9,-6.5,-5.9,-5.5,-1.9,-1.4,-1.05,-.5,-.1,.35,2.5,2.95,3.5,3.9,4.4,4.8):       # along the fence of the lists
    x = LX+u+1.7
    alguem(x,LD-LW/2-.62+LT*(u+1.7)+sorte.uniform(-.14,.1),pi/2+sorte.uniform(-.5,.5),None,1.02)
for x,d,n,r,foco in ((3.3,-15.7,3,.45,(2.4,-14.)), (.4,-12.9,3,.45,(2.4,-14.)), (2.6,-31.4,2,.45,(1.,-29.6)), (-.6,-32.,3,.45,(.6,-30.)), (-4.3,-32.2,3,.45,(-2.6,-30.2)), (-1.6,-33.9,3,.55,None), (-7.9,-36.6,4,.55,None),
                     (3.4,-37.4,4,.55,None), (6.7,-29.4,4,.55,(4.4,-29.)), (7.1,-20.9,3,.45,(5.5,-21.)), (7.6,-18.2,4,.5,(5.4,-19.)), (4.5,-35.2,3,.5,(2.4,-33.6)), (9.9,-31.4,3,.5,None), (8.6,-16.3,4,.5,None),
                     (10.6,-15.,3,.45,None), (13.6,-13.6,4,.5,None), (16.9,-12.5,3,.5,None), (6.3,-14.9,3,.45,None), (-6.6,-10.9,3,.4,None), (-9.8,-15.6,3,.45,None), (-12.9,-15.6,4,.5,None), (-17.1,-15.2,3,.45,None), (-13.8,-20.9,3,.45,None),
                     (-18.2,-20.6,3,.5,None), (-10.,-29.6,3,.5,None), (-14.4,-31.6,4,.5,None), (14.4,-28.4,4,.5,None), (15.2,-24.,3,.5,None), (19.2,-32.,4,.5,None), (-19.6,-28.2,3,.5,None), (18.6,-18.4,3,.5,None), (9.6,2.2,3,.36,None), (10.6,.2,4,.4,None), (12.6,1.4,3,.36,None), (6.6,-.6,2,.3,None)):
    grupo(x,d,n,r,foco)
for via,n,a_,e in ((CAMINHO,9,CAMINHO.em(-46.),CAMINHO.em(-37.4)), (CAMINHO,6,CAMINHO.em(-14.6),CAMINHO.em(-8.6)), (MERCADO,12,1.,22.), (ACAMPAMENTO,12,1.,24.), (FRENTE,9,3.,30.), (DIREITA,8,3.,30.), (LADEIRA,8,1.,14.)):
    for i in range(n):
        x, d, t = via.at(a_+(e-a_)*(i+sorte.uniform(.2,.8))/n,sorte.choice((-1,1))*sorte.uniform(.1,.55)*via.largo*.5)
        if abs(x) < lens.reach(d)+1.:
            alguem(x,d,t+(0. if sorte.random() < .6 else pi),passo=.22)
for u,v,o in ((.7,.1,-1.2),(1.1,-.2,1.9),(-1.2,-.5,-1.6),(-.9,.3,-.2),(1.75,.7,-2.)):       # on the forecourt of the castle, on the stair and on the walls
    x, d, z = A.ponto(u,v,.03)
    alguem(x,d,o,z)
for u,v,o in ((.9,-.25,1.7),(1.9,.2,1.7),(2.85,-.1,-1.5),(3.9,.22,1.7),(4.7,-.2,-1.5)):
    w = z0+.1*int(u/.257+1.) if u < 2.55 else meio_escada if u < 3.12 else meio_escada+(TERREIRO+.03-meio_escada)/19*int((u-3.12)/((l_escada-3.12)/19)+1.)
    x, d, z = ESCADA.ponto(u,v,w)
    alguem(x,d,o,z)
for i,t in ((0,.3),(1,.5),(4,.4),(3,.55)):
    (x0,d0,*_), (x1,d1,*_) = RONDA[i], RONDA[(i+1)%8]
    alguem(x0+(x1-x0)*t,d0+(d1-d0)*t+.1,-pi/2+sorte.uniform(-.6,.6),PATIO+1.36,1.,mulher=False,chapeu='Aço',veste='Veste rubro',manto=None)
for u,v,w in ((-1.5,-3.2,.0),(1.6,-3.25,.0),(.3,-3.4,.0),(-.5,-4.9,meio_igreja),(1.4,-5.,meio_igreja),(.2,-2.85,.0)):
    x, d, z = I.ponto(u,v,w)
    alguem(x,d,sorte.uniform(0,tau),z)
# Two heralds on the gate towers. The long bells flare just over the parapet.
for s,cor in ((-1,'rubro'),(1,'azul')):
    x,d,z = PORTA.ponto(s*1.325,-.075,2.75)
    q = Peca(GENTE[1],x,d,z,-1.44+.55*s,.39)
    figura(q,'Veste '+cor,'Veste creme',maos=((.31,-.02,1.62),(.55,.02,1.7)),chapeu='Veste ouro',passo=.17)
    q.tube((.08,0,1.59),(1.27,0,1.89),.031,'Pano ouro',.064,n=6)
    q.tube((1.24,0,1.88),(1.54,0,1.96),.062,'Pano ouro',.19,n=9)
    q.tube((1.53,0,1.96),(1.55,0,1.968),.128,'Interior',n=9)
    q.face([(.72,-.014,1.74),(.72,-.014,1.21),(.92,-.014,1.08),(1.12,-.014,1.31),(1.12,-.014,1.84)],'Veste '+cor)
    brazier = Peca(GENTE[1],*PORTA.ponto(s*1.84,-.323,2.75))
    tocheiro(brazier,0,0,0,1.37)
    luzes.append(('Arauto',brazier.ponto(-.13*s,-.18,.7),4.8,.087,'ffc170'))
    g = Peca(GENTE[1],*PORTA.ponto(s*.582,-.14,.05))
    g.tube((0,.144,0),(0,0,.12),.031,'Ferro',n=5)
    tocheiro(g,0,0,0,.77)
    luzes.append(('Porta • Facho',g.ponto(0,-.13,.33),6.,.086,'ffab56'))
for i,q in enumerate(GENTE):
    pronto(q,'Festa • gente '+str(i))
print('GENTE',quantos[0],flush=True)

for i,(nome,(x,d,z),h,boca) in enumerate(FUMO):
    ob = bd.plume(nome,x,d,z,h*escala(d),mouth=.7*boca*escala(d),lean=-.6,wide=.12,haze=.04,seed=i+3,paint=False)
    fino = ob.data.attributes['Cover'].data                       # thin smoke of wood
    valores = np.empty(len(fino),np.float32)
    fino.foreach_get('value',valores)
    fino.foreach_set('value',.5*valores)

# ---------------------------------------------------------------------------------------------------------------------
group('30  •  Casas da vila')


def casa(b, x, d, turn, w, l, n, parede, telha, porta='Madeira', balcao=True, loja=False, k=1.):
    """A town house in real metres: rendered walls with granite corners and frames, sash windows, a hipped roof of tiles."""
    q = real(b,x,d,turn,k,min(chao(x+i,d+j) for i in (-1.2,0,1.2) for j in (-1.,0,1.))+.01)
    H = 3.1*n+.35
    q.block(0,0,H/2-.4,w,l,H+.8,parede)
    for f_k,f,span,y in lados(q,w,l):
        f.block(0,y-.03,.1,span-.5,.06,1.,'Cantaria')
        f.block(0,y-.04,3.25,span-.5,.08,.16,'Cantaria clara')
        f.block(0,y-.07,H-.14,span+.1,.14,.2,'Cantaria clara')
        for s in (-1,1):
            if f_k in (0,1,3):
                for i in range(int((H-.3)/.46)):                  # the corners, long and short stones by turns
                    c = .52 if (i+(f_k == 0)) % 2 else .34
                    f.block(s*(span/2-c/2+.02),y-.025,-.2+.46*i+.23,c,.05,.42,'Cantaria clara')
        if f_k == 2:
            continue
        m = max(2,round((span-.9)/2.15))
        for i in range(m):
            u = (i-(m-1)/2)*(span-.9)/m
            for j in range(1,n):
                central = balcao and f_k == 0 and j == 1 and abs(i-(m-1)/2) < .6
                janela(f,u,y,3.1*j+(.42 if central else .95),1.05,2.1 if central else 1.55,sorte.choice(('Janela','Janela','Vidraça')),larg=.17,sai=.1,barras=3 if central else 2)
                if central:                                       # a balcony of stone with an iron rail
                    f.block(u,y-.36,3.1*j+.3,1.9,.72,.16,'Cantaria clara')
                    for t in (-1,1):
                        f.block(u+t*.6,y-.22,3.1*j+.1,.16,.36,.26,'Cantaria')
                        f.tube((u+t*.9,y-.02,3.1*j+1.26),(u+t*.9,y-.68,3.1*j+1.26),.025,'Ferro',n=4)
                    f.tube((u-.92,y-.68,3.1*j+1.26),(u+.92,y-.68,3.1*j+1.26),.03,'Ferro',n=4)
                    for t in range(9):
                        f.tube((u-.9+.225*t,y-.68,3.1*j+.38),(u-.9+.225*t,y-.68,3.1*j+1.26),.018,'Ferro',n=3)
                elif f_k == 0 and i%2:                            # flowers on the sill
                    f.block(u,y-.24,3.1*j+.78,1.1,.24,.2,'Barro')
                    for t in range(5):
                        f.block(u-.4+.2*t,y-.25,3.1*j+.94+.04*(t%2),.17,.2,.17,('Veste rubro','Relva','Veste creme')[(t+i)%3])
            if f_k == 0 and (i == (m-1)//2 or loja and i != m-1):
                larg = 1.7 if loja and i != (m-1)//2 else 1.15
                polygon(f,[(u-larg/2-.2,-.1),(u+larg/2+.2,-.1),(u+larg/2+.2,2.62),(u-larg/2-.2,2.62)],y-.1,.1,'Cantaria clara')
                quad(f,u,y-.106,-.1,larg,2.5,porta if larg < 1.5 else 'Vidraça')
                if larg < 1.5:
                    f.block(u,y-.11,1.05,.05,.03,2.1,'Cantaria')
                    quad(f,u,y-.112,2.12,larg,.3,'Janela')
                else:
                    for t in (-.52,.55):
                        f.block(u+t*larg/2,y-.112,1.15,.07,.03,2.4,'Madeira')
                    f.block(u,y-.11,.35,larg,.04,.8,'Madeira')
                    a, e = sorte.choice((('rubro','creme'),('verde','creme'),('azul','creme')))
                    for t in range(5):
                        g = -larg/2-.1+t*(larg+.2)/5
                        f.face([(u+g,y-.95,2.15),(u+g+(larg+.2)/5,y-.95,2.15),(u+g+(larg+.2)/5,y-.1,2.75),(u+g,y-.1,2.75)],'Pano '+(a if t%2 else e))
            else:
                janela(f,u,y,.95,1.05,1.45,sorte.choice(('Janela','Vidraça')),larg=.17,sai=.1)
    a, e, h = w/2+.45, l/2+.45, .3*min(w,l)+.25
    frieze(q,0,0,[(H-.05,2*a-.3,2*e-.3),(H+.06,2*a,2*e),(H+.14,2*a,2*e)]+[(H+.14+h,2*max(.05,a-.8*e),2*max(.05,e-.8*a))],telha)
    r, s_ = max(.05,a-.8*e), max(.05,e-.8*a)
    for i in (-1,1):
        for j in (-1,1):
            q.tube((i*a,j*e,H+.16),(i*r,j*s_,H+.16+h),.09,'Telha velha',n=5)
    q.tube((-r,-s_,H+.16+h),(r,s_,H+.16+h),.1,'Telha velha',n=6)
    u, v = sorte.choice((-1,1))*.28*w, .16*l
    q.block(u,v,H+.62*h+.7,.62,.5,1.7,parede)
    q.block(u,v,H+.62*h+1.6,.78,.66,.14,'Cantaria')
    q.block(u,v,H+.62*h+1.78,.5,.38,.24,'Telha velha')
    livre.reserve(x,d,(w+1.)*q.fator,(l+1.)*q.fator,turn,fixed=True)
    return q


b = city_parts()
for x,d,t,w,l,n,m,telha,porta,balcao,loja in (
        # The street of the market.
        (13.9,-5.6,.2,8.6,8.,2,'Cal','Telha','Veste verde',True,True), (17.2,-4.6,.16,7.4,8.,3,'Reboco creme','Telha nova','Veste vinho',True,False), (20.5,-3.9,.12,8.8,8.4,2,'Cal','Telha velha','Veste azul',True,True),
        (24.2,-3.2,.08,8.,8.,2,'Reboco rosa','Telha','Madeira',True,False), (28.2,-2.8,.08,9.4,8.,2,'Cal','Telha nova','Veste verde',True,False),
        # The square of the church and the lanes behind it.
        (16.1,1.7,-.12,8.,7.6,2,'Cal','Telha nova','Veste vinho',True,False), (19.4,2.9,.08,8.6,8.,3,'Cal','Telha','Madeira',True,False), (23.1,3.4,.1,8.4,8.,2,'Reboco amarelo','Telha velha','Veste verde',True,False), (27.,3.8,.12,9.,8.,2,'Cal','Telha','Veste azul',True,False),
        (15.3,8.6,-.1,8.4,7.6,2,'Reboco creme','Telha','Veste verde',True,False), (18.6,9.3,.06,8.6,8.,2,'Cal','Telha velha','Veste azul',True,False), (22.2,9.6,.1,9.,8.,3,'Cal','Telha nova','Veste vinho',True,False), (26.2,9.8,.05,8.6,8.,2,'Reboco rosa','Telha','Madeira',True,False),
        # Farms on the left, behind the camp.
        (-19.4,-5.2,-.3,11.5,7.4,2,'Cal','Telha','Veste verde',True,False), (-15.9,2.4,-.2,9.4,7.2,2,'Cal','Telha velha','Veste vinho',False,False), (-22.6,3.6,-.25,10.4,7.6,2,'Reboco amarelo','Telha nova','Madeira',True,False)):
    casa(b,x,d,t,w,l,n,m,telha,porta,balcao,loja)
    if x > 0. and d < 5. or x < -19. and d < 0.:
        luzes.append(('Rua',(x-.8*sin(-t)-.4,d-1.95,chao(x,d-1.9)+1.2),20.,.14,'ffc27c'))
pronto(b,'Casas da vila')

# ---------------------------------------------------------------------------------------------------------------------
group('31  •  Arvoredo')
TONS = ('3e5c2c','567a35','749945','93b157','b0c46a',             # 0-4 oaks
        '274a30','376340','4f7d4a','6f9a58',                      # 5-8 camellias and other evergreens
        '54735a','6f8f6c','8fab80','aec292',                      # 9-12 eucalyptus
        '2f5232','44703c','638d47',                               # 13-15 pines
        '7d9a45','a3b356','c3bd6a','d9c987',                      # 16-19 grass
        '5a7fc4','86a2da','c48bb8','f3ead6','e6b23c','cf4a3c')    # 20-25 hydrangeas and flowers of the meadow
arte = np.random.default_rng(1117)
CIMA = np.array((0.,0.,1.))
MATERIAIS = [foliage('Folha '+h,h) for h in TONS]
folhas, ramos, plantadas = Batch(MATERIAIS), city_parts(), []
CARVALHO, CAMELIA, EUCALIPTO, PINHEIRO = (0,1,2,2,3), (5,6,6,7), (9,10,10,11,12), (13,14,14,15)


def junta(cantos, tons, lote=None):
    """Add leaves given as an array (n, 4, 3) in camera-local metres."""
    b = lote or folhas
    first, n = len(b.vs), len(cantos)
    p = cantos.reshape(-1,3)
    b.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    b.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+4*n,4))
    b.ids.extend(np.asarray(tons).tolist())


def ramagem(c, r, h, n, tons, fios=2, miolo_=.3, queda=0., lote=None):
    """Sprigs of pointed leaves that spread from their centres c (m, 3), each r wide and h high. queda lets them hang."""
    m, tons = len(c), np.array(tons)
    a = arte.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1-2*(np.arange(n)+.5)/n)[None,:]+arte.uniform(-.1,.1,(m,n))
    out, side = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
    p, R, H, U = np.asarray(c)[:,None,:], np.asarray(r)[:,None,None], np.asarray(h)[:,None,None], u[...,None]
    ponta = p+out*R*np.sqrt(np.clip(1-.8*U*U,0,1))+CIMA*H*(U-queda)
    base = p+(ponta-p)*miolo_
    meio, t = base+(ponta-base)*.52+CIMA*.1*H*(1-miolo_), side*R*(1-.8*miolo_)*arte.uniform(.2,.33,(m,n,1))
    junta(np.stack((base,meio-t,ponta,meio+t),-2).reshape(-1,4,3),np.where(u > .12,arte.choice(tons[1:],(m,n)),arte.choice(tons[:2],(m,n))).ravel(),lote)
    for _ in range(fios):
        q = p+(ponta-p)*arte.uniform(.35,1.05,(m,n,1))
        e = q+(out*.3+side*arte.choice((-.42,.42),(m,n,1))+CIMA*(arte.uniform(-.3,.24,(m,n,1))-.7*queda))*R
        w, k = unit(np.cross(e-q,CIMA))*R*arte.uniform(.1,.17,(m,n,1)), q+(e-q)*.6+CIMA*.05*R
        junta(np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,arte.choice(tons[1:],(m,n)),arte.choice(tons[:2],(m,n))).ravel(),lote)


def miolo(x, d, z, h, r, jos, tom):
    """The dark heart of a crown. It keeps the light from shining straight through."""
    core = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            folhas.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],tom)
    folhas.face(core[2],tom)


def carvalho(x, d, h, tons=CARVALHO, larg=1., k=30):
    """An oak: a broad, uneven crown on a short stem that forks low."""
    z = chao(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    ramos.tube((x,d,z-.15),(x+.02*h,d,z+.3*h),.04*h,'Tronco',.026*h,7)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+arte.uniform(0,tau)
    w = larg*h*.4*np.sin(pi*(.2+.72*t))*np.where(j%4,1.,.5)*arte.uniform(.8,1.16,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.27+.6*t)),1)
    for i in range(0,k,4):
        ramos.tube((x+.02*h,d,z+.24*h),tuple(c[i].tolist()),.017*h,'Tronco',.006*h,4)
    miolo(x,d,z,h,.32*h*larg,.24,tons[0])
    e = h*arte.uniform(.125,.175,k)
    ramagem(c,e*larg*1.1,e,9,tons,2,.34)
    span.finish()


def arbusto(x, d, r, tons=CAMELIA, alto=1.2, flor=None):
    """A clipped evergreen shrub, or a hydrangea with its round heads of flowers."""
    z = chao(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    k = 9 if r < .42 else 14
    j = np.arange(k)
    t = (j+.5)/k
    w, a = r*.74*np.sin(pi*(.24+.7*t)), 2.39996*j+arte.uniform(0,tau)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+r*alto*(.24+1.1*t)),1)
    miolo(x,d,z-.12*r,1.35*r*alto,.66*r,0.,tons[0])
    ramagem(c,.48*r*np.ones(k),.42*r*np.ones(k),8,tons,1,.3)
    if flor:
        v = unit(np.stack((np.cos(a),np.sin(a),.45+.8*t),1))
        for o,g in ((0.,.2),(1.3,.17)):
            q = c+v*r*.42+np.stack((np.cos(a+o),np.sin(a+o),0*a),1)*r*.2*o
            ramagem(q,g*r*np.ones(k),g*r*np.ones(k),6,flor,0,0.)
    span.finish()


def eucalipto(x, d, h, inclina=0.):
    """A eucalyptus: a pale, slender stem that forks high up, with hanging leaves in loose tufts."""
    z = chao(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    X = lambda t: x+inclina*h*t*t+.012*h*sin(5.*t+x)
    for a,b_ in ((0.,.2),(.2,.4),(.4,.6),(.6,.8)):
        ramos.tube((X(a),d,z+a*h-.1*(a == 0)),(X(b_),d,z+b_*h),.02*h*(1-a),'Casca clara',.02*h*(1-b_),7)
    k = int(np.clip(12+4.2*h,20,34))
    j = np.arange(k)
    t, a = .3+.68*(j+.5)/k, 2.39996*j+arte.uniform(0,tau)
    w = h*.17*np.sin(pi*np.clip((t-.2)/.86,0,1))**.7*arte.uniform(.55,1.2,k)
    c = np.stack(([X(q) for q in t]+w*np.cos(a),d+w*np.sin(a),z+h*t+.04*h*arte.uniform(-1,1,k)),1)
    for i in range(0,k,3):
        ramos.tube((X(max(.2,t[i]-.14)),d,z+h*max(.2,t[i]-.14)),tuple(c[i].tolist()),.007*h,'Casca clara',.003*h,4)
    ramagem(c,h*arte.uniform(.06,.092,k),h*arte.uniform(.055,.08,k),10,EUCALIPTO,2,.2,.55)
    span.finish()


def pinheiro(x, d, h, larg=1.):
    """An umbrella pine: a bare reddish stem and a flat dome of needles."""
    z = chao(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    lean = .05*h*sin(3*x)
    ramos.tube((x,d,z-.1),(x+.5*lean,d,z+.34*h),.032*h,'Couro',.027*h,8)
    ramos.tube((x+.5*lean,d,z+.34*h),(x+lean,d,z+.6*h),.027*h,'Couro',.02*h,8)
    k = 28
    j = np.arange(k)
    w, a = .36*h*larg*np.sqrt((j+.4)/k), 2.39996*j
    c = np.stack((x+lean+w*np.cos(a),d+w*np.sin(a),z+h*(.92-.17*(w/(.36*h*larg))**2.2)),1)
    for i in range(3,k,4):
        ramos.tube((x+lean*(.8+.1*(i%3)),d,z+(.46+.05*(i%3))*h),tuple((c[i]-CIMA*.05*h).tolist()),.011*h,'Couro',.005*h,4)
    miolo(x+lean,d,z+.66*h,.24*h,.32*h*larg,0.,13)
    ramagem(c,h*arte.uniform(.085,.115,k)*larg,h*arte.uniform(.05,.068,k),12,PINHEIRO,2,.3)
    baixo = c[k//3:]-CIMA*.055*h
    ramagem(baixo,h*.09*larg*np.ones(len(baixo)),.03*h*np.ones(len(baixo)),7,(13,13,14),1,.3)
    span.finish()


# What must stay free: the stair, the forecourt, the chapel and the castle itself.
livre.reserve(2.85,-5.4,2.1,6.4,0.,fixed=True)
livre.reserve(1.5,-1.7,4.9,2.9,.13,fixed=True)
livre.reserve(-8.35,2.4,4.,3.8,0.,fixed=True)


def planta(kind, x, d, h, folga=None, forcar=False, **how):
    """Note a tree. It is dropped where something stands already."""
    r = {'arbusto':1.6*h,'flor':1.4*h}.get(kind,.42*h) if folga is None else folga
    if not forcar and (not livre.fits(x,d,r,r) or da_via(x,d) < .12 or no_adro(x,d) < .2):
        return False
    livre.reserve(x,d,.8*r,.8*r,fixed=True)
    plantadas.append((d,x,kind,h,how))
    return True


for x,d,h in (                                                    # oaks on the slope below the walls. They leave the front, the stair and the chapel free
        (-1.0,-5.2,2.1), (-3.1,-5.9,2.3), (-5.4,-5.3,2.4), (-7.4,-4.4,2.3), (-9.6,-3.6,2.5), (-4.3,-4.0,1.9), (-11.7,-2.2,2.7), (-12.9,.8,2.8), (-11.3,1.6,2.6), (-12.2,4.2,2.9), (-10.6,5.9,2.9), (-11.9,7.9,3.), (-9.4,8.6,3.),
        (-8.,10.9,3.1), (-10.6,11.3,3.), (-13.4,10.6,3.), (-6.,13.6,3.), (-8.8,14.6,3.1), (5.2,-3.7,2.1), (6.,-1.7,2.2), (5.7,.9,1.9), (6.2,13.6,2.6), (3.7,14.,2.7), (.9,15.4,2.6), (-2.6,15.2,2.7), (5.2,16.4,2.7), (4.6,-6.3,1.8)):
    if not planta('carvalho',x,d,h,.3*h):
        print('SEM LUGAR',x,d,flush=True)
for x,d,r in ((.9,-4.,.42), (.2,-3.2,.4), (-1.7,-3.6,.46), (-2.8,-2.5,.42), (-4.9,-1.9,.46), (-6.2,-1.7,.42), (-7.2,-.4,.44), (-10.1,.5,.46), (4.6,-1.8,.4), (4.5,-4.6,.42), (-10.4,3.3,.44), (-2.1,-7.2,.44), (-4.4,-7.5,.42), (-6.7,-6.7,.46), (.1,-6.8,.42), (5.7,-5.2,.44), (-9.,-5.7,.46)):
    planta('arbusto',x,d,r,.5*r)
for x,d,r,f in ((1.75,-6.9,.34,(20,20,21,21)), (4.1,-6.9,.34,(20,21,21,23)), (1.55,-6.1,.32,(22,22,23)), (4.,-5.7,.32,(20,20,21,21)), (1.4,-4.6,.32,(20,21,21,23)), (3.85,-4.3,.32,(22,22,23)), (1.75,-7.7,.32,(20,20,21,21)), (4.3,-7.7,.34,(22,22,23)),
                (-6.6,.4,.34,(20,20,21,21)), (-10.2,1.9,.34,(20,21,21,23)), (-6.3,1.2,.3,(22,22,23)), (5.9,5.2,.3,(20,20,21,21)), (13.6,3.6,.4,(20,20,21,21)), (14.4,2.6,.4,(22,22,23)), (12.4,4.4,.4,(20,21,21,23)), (11.4,4.6,.4,(20,20,21,21))):
    planta('flor',x,d,r,.1,flor=f)
for x,d,h,kind in (                                               # single trees round the fair and along the streets
        (-24.6,-14.6,3.4,'carvalho'), (-22.6,-16.9,3.,'carvalho'), (-26.,-19.6,3.3,'carvalho'), (24.6,-13.4,3.,'carvalho'), (26.6,-17.6,3.3,'carvalho'), (24.4,-21.2,3.1,'carvalho'), (11.2,-8.2,2.3,'carvalho'), (11.,-3.4,2.1,'carvalho'),
        (13.1,-1.9,2.1,'carvalho'), (22.3,-1.,2.4,'carvalho'), (-24.4,-33.6,3.4,'carvalho'), (24.2,-34.4,3.4,'carvalho'), (-22.4,-41.,3.4,'carvalho'), (22.6,-41.6,3.4,'carvalho')):
    planta(kind,x,d,h,.3*h)
for _ in range(1500):                                             # the woods on the left of the hill and behind the houses
    x, d = sorte.uniform(-32.,32.), sorte.uniform(-13.,17.4)
    if abs(x) > lens.reach(d)+2. or d > fim(x)-.9:
        continue
    if x < -12.6 and d > -11. and ruido(.17*x,.17*d,31)+.2 > sorte.random()*.7:
        kind = 'eucalipto' if ruido(.11*x,.11*d,8) > .1 else 'pinheiro' if sorte.random() < .3 else 'carvalho'
        planta(kind,x,d,{'eucalipto':sorte.uniform(3.4,4.6),'pinheiro':sorte.uniform(2.6,3.2),'carvalho':sorte.uniform(2.4,3.2)}[kind],1.)
    elif x > 11.6 and d > 5. and sorte.random() < .5:
        planta('carvalho',x,d,sorte.uniform(1.9,2.5),.8)
for _ in range(500):                                              # bushes under them
    x, d = sorte.uniform(-32.,-10.5), sorte.uniform(-9.,16.)
    if abs(x) < lens.reach(d)+2. and d < fim(x)-.5:
        planta('arbusto',x,d,sorte.uniform(.3,.5),.5)
for d,x,kind,h,how in sorted(plantadas,key=lambda p: -p[0]):
    if kind == 'carvalho':
        carvalho(x,d,h,larg=sorte.uniform(.95,1.15),k=28 if d < 2. and abs(x) < 14. else 18)
    elif kind == 'eucalipto':
        eucalipto(x,d,h,sorte.uniform(-.05,.05))
    elif kind == 'pinheiro':
        pinheiro(x,d,h)
    elif kind == 'flor':
        arbusto(x,d,h,(6,6,7,8),1.1,how['flor'])
    else:
        arbusto(x,d,h)
ramos.draw('Crown clusters • ramos',0,0,0)
print('ARVORES',len(plantadas),'folhas',2*len(folhas.fs),flush=True)
folhas.flush('Crown clusters')['breeze'] = .3

# Grass and flowers of the meadow.
erva, pontos = Batch(MATERIAIS), []
for _ in range(11000):
    d = sorte.uniform(-50.,3.)
    x = sorte.uniform(-1.,1.)*(lens.reach(d)+1.)
    if da_via(x,d) < .06 or no_adro(x,d) < .1 or norma(x,d,8.9,6.,7.4,7.) < 1. or not livre.fits(x,d,.06,.06):
        continue
    if ruido(.5*x,.5*d,51) > -.02:
        pontos.append((x,d,chao(x,d)))
P = np.array(pontos)
n, k = len(P), 4
a = arte.uniform(0,tau,(n,k))
out, side = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
alto_ = arte.uniform(.09,.19,(n,1,1))*np.clip(1.25-.012*(P[:,1]+20.),.8,1.7)[:,None,None]
base = P[:,None,:]+out*.35*alto_-CIMA*.02
ponta = P[:,None,:]+out*alto_*arte.uniform(.6,1.1,(n,k,1))+CIMA*alto_*arte.uniform(.9,1.6,(n,k,1))
meio = (base+ponta)/2+CIMA*.12*alto_
junta(np.stack((base-side*.12*alto_,base+side*.12*alto_,meio+side*.13*alto_,ponta),-2).reshape(-1,4,3),arte.choice((16,16,17,17,18,19),(n,k)).ravel(),erva)
flores = P[np.array([ruido(.23*x,.23*d,52)+.12 > arte.random()*.6 for x,d,_ in pontos])]
if len(flores):
    m = len(flores)
    z = arte.uniform(.12,.24,(m,1))
    c = flores+CIMA*z
    s = arte.uniform(.035,.055,(m,1))
    q = np.stack((c-CIMA*s,c+np.array((1.,-.4,0.))*s,c+CIMA*s,c-np.array((1.,-.4,0.))*s),1)
    junta(q,arte.choice((23,23,24,24,25,22),m),erva)
print('ERVA',2*len(erva.fs),flush=True)
erva.flush('Crown clusters • erva')['breeze'] = .3

# Ivy on the ring wall.
hera = Batch(MATERIAIS)
for i,u0,u1,topo_,n in ((0,.4,2.4,1.3,520),(1,.3,1.3,.8,240),(3,.3,2.6,1.5,520)):
    (x0,d0,*_), (x1,d1,*_) = RONDA[i], RONDA[(i+1)%8]
    f = Peca(R,x0,d0,0,atan2(d1-d0,x1-x0))
    p = []
    for _ in range(n):
        t = sorte.random()
        u, w = u0+(u1-u0)*t, -1.15+(topo_+1.15)*sorte.random()**1.2*(.55+.45*sin(pi*min(1.,max(0.,t+.2*ruido(3.*t,i,7)))))
        p.append(f.ponto(u,-.32-.05*sorte.random(),w))
    ramagem(np.array(p),.1*np.ones(n),.09*np.ones(n),4,(5,6,1,2),0,.1,.3,hera)
hera.flush('Crown clusters • hera')['breeze'] = .2

# ---------------------------------------------------------------------------------------------------------------------
group('40  •  Luzes')
fases = dict(night=1.,dusk=.85,evening=.12,dawn=.4,day=.01)


def holofote(nome, p, q, watts, size, tint='ffca8c'):
    """A floodlight from p towards q. It is off by day."""
    ob = lamp(nome,xyz(*p),watts,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watts*fases[phase],frame)


for nome,p,watts,size,tint in luzes:
    lamp(nome+' • Luz',xyz(*p),watts,size,tint)
r = Peca(city_parts(),0,0,PATIO)
for p,q,watts,size in (((-7.4,-2.6,-.3),(-4.6,2.4,.8),84.,.7), ((-3.5,-3.4,.0),(-2.6,.8,.7),64.,.7), ((-.6,-4.6,-.2),(.1,-.4,1.1),56.,.6), ((4.3,-3.6,-.4),(2.7,.0,1.1),60.,.6), ((7.,.6,-.6),(4.6,3.4,.9),56.,.6),
                       ((-3.8,2.4,1.),(-3.1,5.,4.4),66.,.5), ((-1.4,1.5,1.),(-1.3,4.2,5.),66.,.5), ((1.7,2.,1.),(.8,4.2,4.8),62.,.5), ((3.3,4.4,1.),(1.6,5.6,4.6),44.,.5), ((-5.1,5.2,1.),(-4.1,6.4,4.6),40.,.5)):
    holofote('Castelo • Luz',r.ponto(*p),r.ponto(*q),watts,size)
for x,d,z in PONTAS:                                              # every cone gets a light of its own
    holofote('Coruchéu • Luz',(x+1.5,d-3.,z-3.2),(x,d,z-1.7),30.,.3)
q = Peca(city_parts(),*CAPELA)
holofote('Capela • Luz',q.ponto(-1.2,-2.7,.3),q.ponto(-.3,-1.1,1.2),18.,.4)
holofote('Capela • Luz',q.ponto(1.5,-2.5,.3),q.ponto(.4,-1.1,1.2),16.,.4)
for p,q,watts in (((-1.5,-3.4,.2),(-1.4,-2.6,2.2),16.), ((1.5,-3.4,.2),(1.4,-2.6,2.2),16.), ((0,-3.5,.2),(0,-2.5,2.),14.)):
    holofote('Igreja • Luz',I.ponto(*p),I.ponto(*q),watts,.3)
lamp('Porta do castelo • Luz',xyz(*PORTA.ponto(0,-.6,.6)),16.,.12,'ffb060')
for (x,d,z),watts in ((palanque.ponto(-3.,-.6,3.4),30.),(palanque.ponto(3.,-.6,3.4),30.)):
    lamp('Palanque • Luz',xyz(x,d,z),watts,.2,'ffb86c')
print('LUZES',len(sc.objects) and sum(o.type == 'LIGHT' for o in sc.objects),flush=True)
