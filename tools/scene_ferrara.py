"""Ferrara. The moated castle of the Este on a hazy evening in May, while the quarters of the town rehearse their Palio.

The camera looks south-south-east (150 degrees), so the evening sun stands on the right. The street grid is turned by 30 degrees against
the picture: the western sides of all buildings face us in the sun, the northern ones on the left lie in shade. One unit is about six metres
for the castle and the cathedral, and less than two for the square with its people in front. From left to right: the leaning tower of San
Giorgio outside the walls, the castle with its bridge, the Via Coperta that leads to the old ducal palace, the cathedral of San Giorgio with
its marble campanile, the clock tower. Behind the roofs follow the green ramparts, the Po di Volano, orchards and farms, and the lagoons.
Moved: the Palazzo dei Diamanti on the right edge really stands behind us and is turned to show its corner, the water tower between the
cathedral and the clock tower stands further west, and the lagoons of Comacchio lie more to the left. The moat is wider than the real one.
Invented: the arcaded brick palace with the café, the row of houses on the eastern bank, all farms and village towers of the plain.
Drawn from memory: the plan and the heights of the castle, the place of the hanging garden, the fronts of the town hall and the cathedral,
and the colours of the flags, which belong to no particular quarter.
"""
from math import cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import Batch, TreeSpan, aim_camera, color, focus, foliage, key, moments

discesa, MIRA = radians(13.5), 4.2
aim_camera(xyz(0.,-focus*cos(discesa),MIRA+focus*sin(discesa)),13.5,480.)
sc['orbit_target'] = tuple(xyz(0.,4.,3.4))

import backdrop as bd                                        # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, rings

lens = bd.Lens()
C0, TH = (-.75,5.9), radians(30.)                              # the middle of the castle and the bearing of the street grid
ACQUA = -.8                                                  # the moat. All streets and squares lie at nought
FOSSATO = -18.6,14.6,-25.6,13.5                              # its banks on the grid: north, south, west, east


def griglia(s, t):
    """From the grid (s to the south, t to the east) to the picture."""
    return C0[0]+s*cos(TH)-t*sin(TH), C0[1]+s*sin(TH)+t*cos(TH)


def alla_griglia(x, d):
    x, d = x-C0[0], d-C0[1]
    return x*cos(TH)+d*sin(TH), d*cos(TH)-x*sin(TH)


# --- Geometry ------------------------------------------------------------------------------

class Assi(city_parts):
    """Local axes inside a shared batch: u across, v away from the front, w up, k the scale."""
    def __init__(self, into, x=0., y=0., z=0., a=0., k=1.):
        super().__init__()
        self.into, self.o, self.a, self.k = into, (x,y,z), a, k
        self.c, self.s = cos(a)*k, sin(a)*k

    def punto(self, u, v, w=0.):
        x, y, z = self.o
        p = x+self.c*u-self.s*v, y+self.s*u+self.c*v, z+self.k*w
        return self.into.punto(*p) if isinstance(self.into,Assi) else p

    def add(self, vs, fs, m):
        x, y, z = self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Muro:
    """A wall seen from outside: u along it, z up, and a distance out from its face."""
    def __init__(self, b, x=0., y=0., a=0., out=0.):
        self.b, self.c, self.s = b, cos(a), sin(a)
        self.x, self.y = x+out*self.s, y-out*self.c

    def at(self, u, z, out=0.):
        return self.x+u*self.c+out*self.s, self.y+u*self.s-out*self.c, z

    def piano(self, contorno, out, m):
        self.b.add([self.at(u,z,out) for u,z in contorno],[tuple(range(len(contorno)))],m)

    def rilievo(self, contorno, out, m, back=0.):
        n = len(contorno)
        self.b.add([self.at(u,z,o) for o in (back,out) for u,z in contorno],
                   [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

    def barra(self, u, z, w, h, out, m, back=0.):
        self.rilievo(rett(u,z,w,h),out,m,back)

    def ghiera(self, u, z, r, spessore, out, m, n=8, back=0., da=0., a=pi):
        """A round arch of masonry with its springing at z."""
        t = [da+(a-da)*i/n for i in range(n+1)]
        for p,q in zip(t,t[1:]):
            e = [(u+k*cos(w),z+k*sin(w)) for k,w in ((r,p),(r+spessore,p),(r+spessore,q),(r,q))]
            self.b.face([self.at(*v,out) for v in e],m)
            self.b.face([self.at(*e[3],out),self.at(*e[3],back),self.at(*e[0],back),self.at(*e[0],out)][::-1],m)
            self.b.face([self.at(*e[1],out),self.at(*e[1],back),self.at(*e[2],back),self.at(*e[2],out)][::-1],m)

    def profilo(self, u0, u1, punti, m, capi=True):
        """Drag an outline of (out, z), listed from below upwards, along the wall."""
        n = len(punti)
        vs = [self.at(u,z,o) for u in (u0,u1) for o,z in punti]
        fs = [(i,i+n,i+n+1,i+1) for i in range(n-1)]
        self.b.add(vs,fs+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]*capi,m)


def rett(u, z, w, h):
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]


def arco(u, z, w, h, n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def tondo(u, z, r, n=12):
    return [(u+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]


def quadro(b, u, v, righe, m, sotto=False, sopra=False):
    """A square shaft from rows of (z, width)."""
    vs = [(u+i*w/2,v+j*w/2,z) for z,w in righe for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    n = len(vs)
    b.add(vs,[(k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4) for k in range(0,n-4,4) for i in range(4)]+[(3,2,1,0)]*sotto+[tuple(range(n-4,n))]*sopra,m)


# --- Materials -----------------------------------------------------------------------------

for nome,toni in {'Intonaco ocra': 'e6b566 c8944a', 'Intonaco giallo': 'efcf8c d3ab66', 'Intonaco rosa': 'dfa184 bf7f66', 'Intonaco crema': 'f3e2bf d8c199',
                  'Intonaco rosso': 'bf6248 9a4836', 'Intonaco salvia': 'b9c09a 959d78', 'Marmo': 'f3ede2 d6cbbb', 'Marmo rosa': 'e6bfb0 c99c8d', 'Marmo grigio': 'cfc8bd a9a094',
                  'Pietra': 'd8ccb6 b5a68d', 'Cotto': 'bd6b4b 984e37', 'Legno': '8a6141 5c3f2a', 'Legno chiaro': 'bf935c 926a3e', 'Legno scuro': '50382a 33241b',
                  'Vaso': 'c4704a 9a4f33', 'Terra': '6b513b 493728'}.items():
    tono,ombra = toni.split()
    surface(nome,tono,.78,texture=(ombra,(3.1,3.3,3.9),.01))
for nome,tono,ombra,corso in (('Mattone estense','94563f','6d3a2a',.06),('Mattone scuro','7a4432','552d20',.06),('Mattone','ad6549','884a36',.05),
                              ('Mattone chiaro','c47a58','9f5a40',.05),('Mattone vecchio','a4573e','7a3c2a',.05)):
    city_bond(surface(nome,tono,.82,texture=(ombra,(1.7,1.9,2.6),.012)),course=corso)


def patina(nome):
    """Old brickwork: patches of repair, and a green, damp line above the water."""
    g = bd._Graph(material(nome))
    qui = g.node('NewGeometry').outputs['Position']
    base = g.bs.inputs['Base Color'].links[0].from_socket
    macchie = g.node('MapRange',g.node('TexNoise',qui,None,.62,4.,.6).outputs[0],.32,.68,.78,1.2).outputs[0]
    base = g.blend(1.,base,macchie,'MULTIPLY')
    alto = g.math('ADD',g.node('SeparateXYZ',qui).outputs[2],g.math('MULTIPLY',g.node('TexNoise',qui,None,1.9,3.,.5).outputs[0],-.5))
    umido = g.node('MapRange',alto,ACQUA-.25,ACQUA+.24,.78,0.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(umido,base,color('4b4a2a')))


for nome in ('Mattone estense','Mattone scuro','Mattone vecchio'):
    patina(nome)
TEGOLE = [city_pantiles(f'Tegole {i}',tono,ombra,rib=.085,course=.07) for i,(tono,ombra) in enumerate(
    (('b9654a','8c4531'),('a5553c','783829'),('c47855','97543a'),('96492f','6b3021'),('b7705a','8a4d3b')))]
for nome,tono,ruvido in (('Apertura','2c2622',.9),('Cornice','f2eadc',.6),('Bianco','f7f4ea',.5),('Nero','232326',.5),('Rosso','c62f28',.5),('Verde','2f8a4c',.5),('Giallo','f2c22e',.5),
                         ('Viola','71409b',.5),('Azzurro','4a93cf',.5),('Blu','27549b',.5),('Paglia','dcb75f',.85),('Bruno','6b4630',.6)):
    surface(nome,tono,ruvido)
surface('Ferro','32343a',.45,.5)
surface('Oro','dca43e',.35,.8)
surface('Ottone','e8b64a',.3,.75)
surface('Corteccia','6f5b4b',.85,texture=('493a2f',(5.,5.,2.),.01))
vetri = 'cool','cool','smoke','honey','cool','curtain','cool','amber'
notte = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)     # lanterns and floodlights


def acceso(nome, tono, vetro, ruvido=.4, **forza):
    """Glass, a flame or a lit room, with a strength of its own for each time of day."""
    bs = surface(nome,vetro,ruvido).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tono)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',forza[phase],frame)


acceso('Loggia','ffab58','30251f',.9,night=.8,dusk=.5,dawn=.1,day=.01,evening=.05)
acceso('Vetrata','ffb566','474b5c',.3,night=.9,dusk=.6,dawn=.15,day=.01,evening=.06)
acceso('Lanterna','ffdc9c','ffe9bd',night=5.6,dusk=5.4,dawn=3.,day=.35,evening=3.)


# --- Lie of the land -----------------------------------------------------------------------

group('09  •  Piazza e fossato')
NORD,SUD,OVEST,EST = FOSSATO
VIA = -.8                                                     # the bridge crosses the western arm here, on the grid


def in_vista(x, d, oltre=9.):
    return (np.abs(x)*lens.scale(d) < 24.+oltre)&(d > -76.)


def tappeto(name, ss, ts, dove, m, z=0.):
    """A floor on the grid. dove(s, t, x, d) says which cells belong to it."""
    S_,T_ = np.meshgrid(ss,ts,indexing='ij')
    X,D = C0[0]+S_*cos(TH)-T_*sin(TH),C0[1]+S_*sin(TH)+T_*cos(TH)
    mezzo = lambda A:(A[:-1,:-1]+A[1:,:-1]+A[:-1,1:]+A[1:,1:])/4
    i,j = np.nonzero(dove(mezzo(S_),mezzo(T_),mezzo(X),mezzo(D)))
    n = len(ts)
    usati,quadri = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    X,D = X.ravel()[usati],D.ravel()[usati]
    Z = z(X,D) if callable(z) else np.full(len(X),z)
    return mesh(name,[xyz(x,d,h) for x,d,h in zip(X.tolist(),D.tolist(),Z.tolist())],quadri.reshape(-1,4).tolist(),m,callable(z)),X,D


def tratti(*punti, passo=1.6):
    """Even steps between the given points, which stay in the list."""
    out = [punti[0]]
    for a,b in zip(punti,punti[1:]):
        n = max(1,round((b-a)/passo))
        out += [a+(b-a)*i/n for i in range(1,n+1)]
    return np.array(out)


def acciottolato():
    """River pebbles, worn in places, with pairs of smooth stone tracks for the carriages."""
    g = bd._Graph(surface('Acciottolato','b9a48c',.86,texture=('917d69',(2.1,2.1,2.1),.012)))
    qui = g.node('NewGeometry').outputs['Position']
    s,t = (g.node('VectorMath',qui,tuple(xyz(*v,0.)),operation='DOT_PRODUCT').outputs['Value'] for v in ((cos(TH),sin(TH)),(-sin(TH),cos(TH))))
    s,t = g.math('SUBTRACT',s,C0[0]*cos(TH)+C0[1]*sin(TH)),g.math('SUBTRACT',t,C0[1]*cos(TH)-C0[0]*sin(TH))
    ciottoli = g.node('MapRange',g.node('TexVoronoi',qui,None,6.4).outputs['Distance'],.12,.62,1.08,.64).outputs[0]
    base = g.blend(1.,g.bs.inputs['Base Color'].links[0].from_socket,ciottoli,'MULTIPLY')
    usura = g.node('MapRange',g.node('TexNoise',qui,None,.16,4.,.6).outputs[0],.36,.66,.8,1.16).outputs[0]
    base = g.blend(1.,base,usura,'MULTIPLY')
    def rotaie(v, centro, passo=.52, larga=.3):
        return g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('ABSOLUTE',g.math('SUBTRACT',v,centro)),passo)),larga/2)
    lastre = 0.
    for v,centro in ((t,OVEST-3.3),(s,NORD-2.7),(s,SUD+2.6),(t,EST+2.),(s,VIA),(t,-52.5)):
        lastre = g.math('MAXIMUM',lastre,rotaie(v,centro))
    giunti = g.node('MapRange',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('MULTIPLY',g.math('ADD',s,t),.9)),.5)),0.,.03,.72,1.).outputs[0]
    pietra = g.blend(g.node('TexNoise',qui,None,1.7,3.,.5).outputs[0],color('cabba4'),color('ab9a84'))
    g.set(g.bs.inputs['Base Color'],g.blend(lastre,base,g.blend(1.,pietra,giunti,'MULTIPLY')))


acciottolato()
ORIZZONTE = .403
bd.air(evening='c0a8ab')
citta = bd.City('Ferrara',1135,near=22.,far=55.,top=.449,level=-.03,turn=TH+.02,shrink=.5,cell=(5.5,4.5),storey=.36,pitch=.28,street=.42,haze=(.03,.24),start=16.)
piazza = lambda s,t:(s > 6.)&(s < 25.)&(t > 5.)&(t < 24.)   # in front of the cathedral. Elsewhere the town brings its own streets
terra = lambda s,t,x,d:~((s > NORD)&(s < SUD)&(t > OVEST)&(t < EST))&in_vista(x,d)&((d < 22.5)|piazza(s,t))
piani = np.vectorize(lambda x,d:0. if d < 22. else citta.base(d)+.03)
tappeto('Hand-laid limestone paving',tratti(-60.,-40.,NORD,0.,SUD,60.),tratti(-90.,-50.,OVEST,0.,EST,50.),terra,'Acciottolato',piani)


def fossato():
    """Still, olive-green water with a slow breath of wind."""
    g = bd._Graph(material('Fjord'))
    g.bs.inputs['Metallic'].default_value,g.bs.inputs['Roughness'].default_value = 0.,.07
    g.bs.inputs['Specular IOR Level'].default_value = .3
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .004
    for nodo in g.nt.nodes:
        if nodo.type == 'VECT_MATH':
            nodo.inputs[1].default_value = .5,.8,1.
    qui = g.node('NewGeometry').outputs['Position']
    chiazze = g.node('MapRange',g.node('TexNoise',qui,None,.21,3.,.55).outputs[0],.34,.68,0.,1.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(chiazze,color('46522b'),color('71793a')))
    onda = lambda x,d:ACQUA+.004*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.003*np.sin(2.9*x+2.3*d)
    muro = 4.6
    tappeto('Fossato',tratti(NORD-.1,-muro,muro,SUD+.1,passo=.5),tratti(OVEST-.1,-muro,muro,EST+.1,passo=.5),
            lambda s,t,x,d:~((abs(s) < muro)&(abs(t) < muro))&in_vista(x,d),'Fjord',onda)


fossato()


def parapetto(b, f, u0, u1, h=.36, k=0.):
    """The low brick wall round the moat with its stone coping. f looks at the street, the water lies behind it."""
    f.profilo(u0,u1,[(0.,-.05),(0.,h)],'Mattone vecchio',False)
    f.profilo(u0,u1,[(.035,h),(.035,h+.075+k),(-.255,h+.075+k),(-.255,h)],'Pietra')
    f.b.face([f.at(u1,ACQUA-.4,-.22),f.at(u0,ACQUA-.4,-.22),f.at(u0,h,-.22),f.at(u1,h,-.22)],'Mattone vecchio')


def sponde():
    b = city_parts()
    q = Assi(b)
    ponte = 1.05                                              # half the width of the bridge between its parapets
    f = Muro(q,0.,0.,0.,-OVEST)                               # the western bank, towards the square
    parapetto(b,f,NORD-.22,VIA-ponte)
    parapetto(b,f,VIA+ponte,SUD+.22)
    parapetto(b,Muro(q,0.,0.,3*pi/2,-NORD),-EST-.2,-OVEST,k=.004)   # the northern bank, seen from the street
    # The far banks: the wall down to the water faces us, the parapet stands above it.
    for f,u0,u1 in ((Muro(q,0.,EST,0.),NORD,SUD),(Muro(q,SUD,0.,3*pi/2),-EST,-OVEST)):
        f.profilo(u0,u1,[(0.,ACQUA-.4),(0.,.36)],'Mattone vecchio',False)
        f.profilo(u0,u1,[(.035,.36),(.035,.435),(-.255,.435),(-.255,.36)],'Pietra')
        f.b.face([f.at(u1,0.,-.22),f.at(u0,0.,-.22),f.at(u0,.36,-.22),f.at(u1,.36,-.22)],'Mattone vecchio')
    b.draw('Sponde',*C0,0.,TH)


sponde()


# --- The castle ----------------------------------------------------------------------------
# Everything here lies on the grid. Muro(.., 0) looks west, towards the sun and us, Muro(.., 3*pi/2) north, to our left.

group('10  •  Castello Estense')
LATO,TORRE = 7.5,2.25                                         # from tower to tower, and the width of one
CORTINA = LATO/2+.85                                          # outer face of the wings from the middle of the court
# Santa Caterina is next to us, then San Paolo on the right, the Lions on the left, Marchesana behind.
TORRI = {(-1,-1): 8.2,(1,-1): 7.9,(-1,1): 7.6,(1,1): 7.4}


def lati(b, x, y, w):
    """The two sides of a square building that we can see."""
    return Muro(b,x,y,0.,w/2),Muro(b,x,y,3*pi/2,w/2)


def balaustra(f, u0, u1, z, h, passo=.115, m='Marmo'):
    """A white balustrade: plinth, balusters, rail and posts."""
    def pezzo(a, b, z0, z1, out, back):
        f.b.add([f.at(u,w,o) for o in (back,out) for u,w in ((a,z0),(b,z0),(b,z1),(a,z1))],
                [(4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    pezzo(u0,u1,z,z+.13*h,0.,-.12)
    pezzo(u0,u1,z+.84*h,z+h,.015,-.135)
    campi = max(1,round((u1-u0)/.95))
    for i in range(campi+1):
        u = u0+(u1-u0)*i/campi
        pezzo(u-.05,u+.05,z,z+1.07*h,.022,-.142)
    n = max(2,round((u1-u0)/passo))
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n
        pezzo(u-.024,u+.024,z+.12*h,z+.86*h,-.036,-.084)


def beccatelli(f, u0, u1, z, h, sporto, n, m='Mattone estense'):
    """Corbels with little round arches between them, below a wall that stands out from the face."""
    p,imposta = (u1-u0)/n,z+.6*h
    for i in range(n+1):
        u = u0+i*p
        f.profilo(u-.15*p,u+.15*p,[(0.,z),(.55*sporto,z+.16*h),(sporto,z+.42*h),(sporto,imposta),(0.,imposta)],m)
        f.piano(rett(u,imposta,.3*p,z+h-imposta),sporto,m)
        if i < n:
            r,c = .35*p,u+.5*p
            t = [pi*(1-j/4) for j in range(5)]
            for a,e in zip(t,t[1:]):
                f.piano([(c+r*cos(a),imposta+r*sin(a)),(c+r*cos(e),imposta+r*sin(e)),(c+r*cos(e),z+h),(c+r*cos(a),z+h)],sporto,m)


def finestra(f, u, z, w, h, r, m='Marmo', timpano=0, vetro=None, k=1.):
    """A window in a marble frame. timpano 1 has a gable above it, 2 a segment."""
    e = .055*k
    f.rilievo(rett(u,z-e,w+2*e,h+2*e),.03*k,m)
    f.piano(rett(u,z,w,h),.036*k,vetro or r.choice(vetri))
    f.piano(rett(u,z,.026*k,h),.042*k,'Cornice')
    f.piano(rett(u,z+.58*h,w,.026*k),.046*k,'Cornice')
    f.barra(u,z-e-.05*k,w+3.4*e,.05*k,.085*k,m)
    if timpano:
        f.barra(u,z+h+e,w+3.6*e,.05*k,.09*k,m)
        l,y = w/2+1.8*e,z+h+e+.05*k
        f.rilievo([(u-l,y),(u+l,y),(u,y+.42*l)] if timpano == 1 else [(u+l*cos(pi*i/6),y+.4*l*sin(pi*i/6)) for i in range(7)],.07*k,m)


def comignolo(b, x, y, z, h, k=1.):
    """A tall chimney with a belled head, as they build them here."""
    quadro(b,x,y,[(z,.2*k),(z+.62*h,.2*k),(z+.68*h,.3*k),(z+.86*h,.33*k),(z+.9*h,.24*k),(z+h,.24*k)],'Mattone',sopra=True)


def tetto(b, x, y, w, l, z, alto, m, sporto=.12, a=0., falda=True):
    """A hipped roof of clay tiles over w x l, with a ridge along the longer side."""
    q = Assi(b,x,y,0.,a)
    if l > w:
        q,w,l = Assi(q,0.,0.,0.,pi/2),l,w
    u,v = w/2+sporto,l/2+sporto
    r = max(.03,u-v*(1. if falda else .82))
    vs = [(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z),(-r,0.,z+alto),(r,0.,z+alto)]
    q.add(vs,[(0,1,5,4),(2,3,4,5)],m)
    q.add(vs,[(1,2,5),(3,0,4)],m)
    q.add([(i*u,j*v,h) for h in (z-.05,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],'Cotto')
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        q.tube((i*u,j*v,z+.01),(i*r,0.,z+alto+.01),.034,m,n=5)
    q.tube((-r,0.,z+alto+.01),(r,0.,z+alto+.01),.038,m,n=5)


def torre(b, i, j, cima):
    r,x,y = Random(10*i+j),i*LATO/2,j*LATO/2
    w,z = TORRE,cima-4.05                                     # z is where the corbels begin
    quadro(b,x,y,[(ACQUA-.5,w+.62),(ACQUA+.12,w+.52)],'Mattone scuro')
    quadro(b,x,y,[(ACQUA+.12,w+.52),(-.06,w+.1)],'Mattone estense')
    quadro(b,x,y,[(-.06,w+.18),(.03,w+.18),(.05,w)],'Pietra')
    quadro(b,x,y,[(.05,w),(z+.6,w)],'Mattone estense')
    for f in lati(b,x,y,w):
        for u in (-.58,.58):
            finestra(f,u,.72,.3,.42,r)
            finestra(f,u,.72+.36*(z-.72),.36,.62,r)
            finestra(f,u,.72+.72*(z-.72),.36,.56,r)
        beccatelli(f,-w/2-.2,w/2+.2,z,.52,.21,7)
        k = .72+.56*(z-.72)
        f.rilievo([(-.15,k+.12),(0.,k),(.15,k+.12),(.17,k+.46),(-.17,k+.46)],.04,'Marmo')
        f.piano([(-.1,k+.14),(0.,k+.06),(.1,k+.14),(.12,k+.4),(-.12,k+.4)],.047,'Azzurro')
        f.piano([(-.045,k+.17),(.045,k+.17),(.06,k+.34),(-.06,k+.34)],.052,'Bianco')
        for u in (-.9,.9):                                    # slits for the crossbows
            f.piano(rett(u,1.34,.05,.3),.008,'Apertura')
            f.piano(rett(u,z-.42,.05,.26),.008,'Apertura')
    g = w+.42
    quadro(b,x,y,[(z+.52,g),(z+.98,g)],'Mattone estense')
    quadro(b,x,y,[(z+.98,g+.12),(z+1.05,g+.12)],'Marmo',True,True)
    for f in lati(b,x,y,g):
        for u in (-.9,-.3,.3,.9):
            f.piano(rett(u,z+.62,.17,.22),.012,'Apertura')
        balaustra(f,-g/2,g/2,z+1.05,.42)
    for a,o in ((0.,(x,y+g/2-.13)),(3*pi/2,(x+g/2-.13,y))):   # the far sides, from within
        balaustra(Muro(b,*o,a),-g/2+.14,g/2-.14,z+1.05,.42)
    # The airy storey in ochre that Girolamo da Carpi put on top, and its roof.
    a,h0,h1 = 1.78,z+1.05,z+2.86
    quadro(b,x,y,[(h0,a),(h1,a)],'Intonaco ocra')
    for f in lati(b,x,y,a):
        for u in (-.42,.42):
            f.piano(arco(u,h0+.34,.5,1.12,8),.012,'Loggia')
            f.ghiera(u,h0+1.21,.25,.07,.04,'Marmo')
            for s in (-1,1):
                f.barra(u+s*.285,h0+.3,.07,.91,.04,'Marmo')
            f.barra(u,h0+.24,.66,.07,.07,'Marmo')
            f.barra(u,h0+.6,.5,.045,.03,'Marmo',.012)
            for k in range(5):
                f.barra(u+(k-2)*.095,h0+.34,.034,.27,.024,'Marmo',.012)
            f.barra(u,h0+1.2,.5,.035,.022,'Legno scuro',.012)
        for s in (-1,1):
            f.barra(s*(a/2-.055),h0,.13,h1-h0,.03,'Marmo')
        f.barra(0.,h0,.09,h1-h0,.028,'Marmo')
    quadro(b,x,y,[(h1,a+.1),(h1+.08,a+.26),(h1+.13,a+.26)],'Marmo',True,True)
    tetto(b,x,y,a,a,h1+.14,.96,TEGOLE[(i+3*j)%3],.24)
    b.tube((x,y,h1+1.06),(x,y,h1+1.5),.022,'Ferro',.01,5)
    lathe(b,x,y,[(h1+1.1,.02),(h1+1.16,.07),(h1+1.23,.02)],'Oro',8)


def ala(b, k):
    """One wing between two towers. 0 lies to the west, then they follow against the clock: south, east, north."""
    a,r = k*pi/2,Random(40+k)
    f = Muro(b,0.,0.,a,CORTINA)
    u0,u1 = -LATO/2+.9,LATO/2-.9
    f.profilo(u0,u1,[(.34,ACQUA-.5),(.27,ACQUA+.12)],'Mattone scuro',False)
    f.profilo(u0,u1,[(.27,ACQUA+.12),(.04,-.06),(.08,-.06),(.08,.03),(0.,.05)],'Mattone estense',False)
    f.profilo(u0,u1,[(0.,.05),(0.,2.33)],'Mattone estense',False)
    v1 = LATO/2-1.                                            # the inner face, towards the court
    if k in (0,3):
        for i in range(5):
            u = (i-2)*1.04
            finestra(f,u,.26,.3,.28,r)
            finestra(f,u,.92,.4,.7,r,timpano=1+i%2)
        beccatelli(f,u0,u1,1.98,.42,.2,16)
        f.profilo(u0,u1,[(.2,2.4),(.2,2.65),(.26,2.65),(.26,2.72),(-.3,2.72)],'Mattone estense',False)
        f.profilo(u0,u1,[(.27,2.63),(.27,2.725),(-.02,2.725)],'Marmo',False)
        balaustra(f,u0,u1,2.725,.38)
    else:
        g = Muro(b,0.,0.,a+pi,-v1)                            # the wall of the court, which faces us
        g.profilo(-u1,-u0,[(0.,0.),(0.,2.71)],'Intonaco rosa' if k == 1 else 'Mattone chiaro',False)
        for i in range(5):
            finestra(g,(i-2)*1.04,1.7,.4,.6,r)
        f.profilo(u0,u1,[(.2,2.33),(.2,2.72),(-.3,2.72)],'Mattone estense',False)
        balaustra(Muro(b,0.,0.,a+pi,-CORTINA-.2),-u1,-u0,2.725,.38)
    mezzo,largo = (CORTINA-.36+v1)/2,CORTINA-.36-v1
    q = Assi(b,0.,0.,0.,a)
    z,alto,l = 2.75,.62,u1
    for s in (-1,1):
        m = Muro(q,0.,-mezzo,0. if s < 0 else pi)
        q.add([m.at(-l,z,largo/2+.1),m.at(l,z,largo/2+.1),m.at(l,z+alto,0.),m.at(-l,z+alto,0.)],[(0,1,2,3)],TEGOLE[k%3+1])
        q.add([m.at(-l,z-.06,largo/2+.1),m.at(l,z-.06,largo/2+.1),m.at(l,z,largo/2+.1),m.at(-l,z,largo/2+.1)],[(0,1,2,3)],'Cotto')
    q.tube((-l,-mezzo,z+alto+.01),(l,-mezzo,z+alto+.01),.04,TEGOLE[k%3+1],n=5)
    for u in (-1.9,.5,2.1):
        comignolo(q,u+r.uniform(-.3,.3),-mezzo+r.choice((-.3,.3)),z+.3,r.uniform(.8,1.05))


def castello():
    b = city_parts()
    for (i,j),cima in TORRI.items():
        torre(b,i,j,cima)
    for k in range(4):
        ala(b,k)
    b.face([(i*3.2,j*3.2,.02) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'Acciottolato')
    b.draw('Castello Estense',*C0,0.,TH)


def rivellino(b, u, v, w, l, a, cima):
    """A gatehouse in the water, drawn on its own axes with the gate towards the viewer."""
    q,r = Assi(b,u,v,0.,a),Random(9)
    vs = lambda z,o:[(i*(w/2+o),j*(l/2+o),z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    fascia = lambda righe,m:rings(q,[vs(z,o) for z,o in righe],m,False)
    fascia([(ACQUA-.5,.26),(ACQUA+.12,.22)],'Mattone scuro')
    fascia([(ACQUA+.12,.22),(-.06,.04)],'Mattone estense')
    fascia([(-.06,.08),(.02,.08),(.04,0.)],'Pietra')
    fascia([(.04,0.),(cima,0.)],'Mattone estense')
    return q


PORTA = -CORTINA-2.72                                         # the middle of the western gatehouse


def porta():
    """The western gatehouse with its drawbridge, and the passage behind it to the castle."""
    b = city_parts()
    q = rivellino(b,VIA,PORTA,2.3,1.9,0.,2.5)
    r = Random(21)
    f,g = Muro(q,0.,0.,0.,.95),Muro(q,0.,0.,3*pi/2,1.15)
    f.rilievo(arco(0.,0.,1.24,1.62,10),.05,'Marmo')
    f.piano(arco(0.,.01,.94,1.46,10),.062,'Loggia')
    for i in (-1,1):                                          # the slots for the arms that lift the bridge
        f.rilievo(rett(i*.42,1.72,.2,.76),.03,'Marmo')
        f.piano(rett(i*.42,1.76,.1,.68),.036,'Apertura')
        q.tube((i*.42,-.7,1.95),(i*.42,-2.72,1.98),.05,'Legno scuro',.04,5)
        q.tube((i*.42,-2.68,1.97),(i*.56,-2.86,.02),.013,'Ferro',n=4)
        finestra(f,i*.88,.7,.2,.36,r)
    f.rilievo(rett(0.,1.8,.44,.56),.04,'Marmo')
    f.rilievo(tondo(0.,2.08,.15,12),.07,'Marmo rosa')
    for u in (-.45,.45):
        finestra(g,u,1.1,.3,.5,r)
        finestra(g,u,.24,.24,.3,r)
    beccatelli(f,-1.29,1.29,2.2,.4,.16,8)
    beccatelli(g,-1.09,1.09,2.2,.4,.16,7)
    alto = [(i*(1.15+o),j*(.95+o),z) for z,o in ((2.6,.16),(2.9,.16)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    q.add(alto,[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],'Mattone estense')
    tetto(q,0.,0.,2.62,2.22,2.92,.8,TEGOLE[1],.12)
    comignolo(q,.62,.35,3.1,.8)
    # The passage to the wing, over an arch, and the deck of the drawbridge.
    c = Assi(q,0.,1.72,0.)
    c.block(0.,0.,.72,1.3,1.7,1.62,'Mattone chiaro')
    h = Muro(c,0.,0.,3*pi/2,.65)
    h.piano(arco(0.,ACQUA-.1,1.1,.72,8),.012,'Apertura')
    for u in (-.4,.4):
        finestra(h,u,.55,.3,.5,r)
    tetto(c,0.,0.,1.3,1.76,1.54,.42,TEGOLE[2],.1)
    q.block(0.,-1.97,-.05,1.5,2.,.1,'Legno')
    for i in range(12):
        q.block(0.,-1.04-.165*i,.012,1.44,.13,.024,'Legno chiaro')
    for i in (-1,1):
        q.block(i*.72,-1.97,.05,.07,2.,.1,'Legno scuro')
    b.draw('Rivellino',*C0,0.,TH)


TESTA = PORTA-3.01                                               # where the brick bridge ends and the wooden one begins


def gobba(t):
    """Height of the bridge over the moat, a low hump."""
    return .34*max(0.,sin(pi*(t-OVEST)/(TESTA-OVEST)))**1.4 if OVEST < t < TESTA else 0.


def ponte():
    """Five brick arches from the square to the drawbridge."""
    b = city_parts()
    q = Assi(b,VIA,0.)
    largo,campate = .84,5
    passi = [OVEST+(TESTA-OVEST)*i/40 for i in range(41)]
    for t,e in zip(passi,passi[1:]):
        q.face([(-largo,t,gobba(t)),(largo,t,gobba(t)),(largo,e,gobba(e)),(-largo,e,gobba(e))],'Acciottolato')
    for s,a in ((-1,3*pi/2),(1,pi/2)):
        f = Muro(q,0.,0.,a,largo+.2)                          # outer face, u runs along the bridge
        verso = 1 if s < 0 else -1
        for t,e in zip(passi,passi[1:]):
            t,e = (-e,-t) if s < 0 else (t,e)
            ht,he = gobba(verso*-t if s < 0 else t),gobba(verso*-e if s < 0 else e)
            f.piano([(t,ht-.16),(e,he-.16),(e,he+.36),(t,ht+.36)],0.,'Mattone vecchio')
            f.b.face([f.at(t,ht+.36,.03),f.at(e,he+.36,.03),f.at(e,he+.36,-.23),f.at(t,ht+.36,-.23)],'Pietra')
            f.b.face([f.at(t,ht+.3,.03),f.at(e,he+.3,.03),f.at(e,he+.36,.03),f.at(t,ht+.36,.03)],'Pietra')
            f.b.face([f.at(e,he-.05,-.2),f.at(t,ht-.05,-.2),f.at(t,ht+.36,-.2),f.at(e,he+.36,-.2)],'Mattone vecchio')
        l = (TESTA-OVEST)/campate
        for i in range(campate):
            c = OVEST+l*(i+.5)
            cima = gobba(c)-.3
            pil,raggio = .24,l/2-.24                          # half a pier, half an opening
            def curva(j, n=12):
                w = pi*(1-j/n)
                return raggio*cos(w),ACQUA+.02+(cima-ACQUA-.02)*sin(w)**.8 if 0 < j < n else ACQUA+.02
            ring = [curva(j) for j in range(13)]
            segno = -1 if s < 0 else 1
            for (u,z),(w,y) in zip(ring,ring[1:]):
                p,e = segno*c+u,segno*c+w
                hp,he = gobba(segno*p)-.16,gobba(segno*e)-.16
                f.piano([(p,z),(e,y),(e,he),(p,hp)],0.,'Mattone vecchio')
                f.piano([(p,z),(e,y),(segno*c+w*1.07,y+.075*max(.2,1-abs(w)/raggio)),(segno*c+u*1.07,z+.075*max(.2,1-abs(u)/raggio))][::1],.02,'Cotto')
                if s < 0:                                     # the vault, seen under the near side
                    f.b.face([f.at(p,z,0.),f.at(p,z,-2*(largo+.2)),f.at(e,y,-2*(largo+.2)),f.at(e,y,0.)],'Mattone scuro')
            t = segno*(c-l/2)
            f.piano([(t-pil,ACQUA-.4),(t+pil,ACQUA-.4),(t+pil,gobba(segno*t)-.16),(t-pil,gobba(segno*t)-.16)],.004,'Mattone vecchio')
        for i in range(1,campate):                            # cutwaters
            t = segno*(OVEST+l*i)
            f.b.add([f.at(t-.2,ACQUA-.4,.0),f.at(t,ACQUA-.4,.3),f.at(t+.2,ACQUA-.4,0.),f.at(t-.2,ACQUA+.4,0.),f.at(t,ACQUA+.4,.3),f.at(t+.2,ACQUA+.4,0.),f.at(t,ACQUA+.62,0.)],
                    [(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],'Pietra')
    b.draw('Ponte',*C0,0.,TH)


def giardino():
    """The hanging garden with its orange trees, on a bastion below the Lions' Tower."""
    b = city_parts()
    u,v,w,l = -CORTINA-1.15,1.9,2.3,2.5                              # out of the northern wing, between two towers
    q = Assi(b,u,v)
    vs = lambda z,o:[(i*(w/2+o),j*(l/2+o),z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for righe,m in (([(ACQUA-.5,.24),(ACQUA+.12,.2)],'Mattone scuro'),([(ACQUA+.12,.2),(-.06,.04),(-.05,0.),(1.5,0.)],'Mattone estense')):
        rings(q,[vs(z,o) for z,o in righe],m,False)
    f,g = Muro(q,0.,0.,0.,l/2),Muro(q,0.,0.,3*pi/2,w/2)
    r = Random(77)
    for h,largo in ((f,w),(g,l)):
        beccatelli(h,-largo/2-.14,largo/2+.14,1.12,.38,.15,7)
        h.piano(arco(0.,ACQUA-.1,.8,.9,8),.05,'Apertura')
        for s in (-1,1):
            finestra(h,s*.62,.34,.26,.4,r)
    rings(q,[vs(1.5,.15),vs(1.62,.15)],'Marmo',False)
    q.add(vs(1.6,0.),[(0,1,2,3)],'Pietra')
    balaustra(Muro(q,0.,0.,0.,l/2+.15),-w/2-.15,w/2+.1,1.62,.36)
    balaustra(Muro(q,0.,0.,3*pi/2,w/2+.15),-l/2-.1,l/2+.15,1.62,.36)
    b.draw('Giardino degli Aranci',*C0,0.,TH)


def via_coperta():
    """The covered way on arches from the southern gatehouse to the old palace of the dukes."""
    b = city_parts()
    r = Random(3)
    q = rivellino(b,CORTINA+1.35,-.3,2.2,2.4,0.,2.45)
    f = Muro(q,0.,0.,0.,1.2)
    beccatelli(f,-1.24,1.24,2.05,.4,.14,8)
    rings(q,[[(i*(1.1+.14),j*(1.2+.14),z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (2.45,2.68)],'Mattone estense',False)
    tetto(q,0.,0.,2.48,2.68,2.69,.7,TEGOLE[2],.12)
    for u in (-.45,.45):
        finestra(f,u,1.15,.34,.5,r,timpano=1)
        finestra(f,u,.4,.26,.32,r)
    da,a,n = CORTINA+2.45,22.5,6
    f = Muro(b,0.,-.3,0.,.8)
    l = (a-da)/n
    for i in range(n):
        c = da+l*(i+.5)
        raggio,cima = l/2-.28,.42
        ring = [(raggio*cos(pi*(1-j/10)),ACQUA+(cima-ACQUA)*sin(pi*j/10)**.75) for j in range(11)]
        for (u,z),(w,y) in zip(ring,ring[1:]):
            f.piano([(c+u,z),(c+w,y),(c+w,.72),(c+u,.72)],0.,'Mattone')
            f.b.face([f.at(c+u,z,0.),f.at(c+u,z,-1.6),f.at(c+w,y,-1.6),f.at(c+w,y,0.)],'Mattone scuro')
        f.piano(rett(c-l/2+(.14 if i == 0 else 0.),ACQUA-.4,.28 if i == 0 else .56,1.12-ACQUA),.004,'Mattone')
        for u in (-.62,0.,.62):
            finestra(f,c+u,1.02,.3,.58,r,timpano=2)
    f.piano([(da,.72),(a,.72),(a,1.98),(da,1.98)],0.,'Intonaco ocra')
    f.profilo(da,a,[(0.,.72),(.05,.72),(.05,.81),(0.,.81)],'Marmo',False)
    f.profilo(da,a,[(0.,1.9),(.07,1.98),(.07,2.04),(0.,2.04)],'Marmo',False)
    z,h = 2.04,.42
    for s,o in ((0.,.96),(pi,.96)):
        m = Muro(b,(da+a)/2,-.3,s)
        m.b.face([m.at(-(a-da)/2,z,o),m.at((a-da)/2,z,o),m.at((a-da)/2,z+h,0.),m.at(-(a-da)/2,z+h,0.)],TEGOLE[0])
    for u in (9.4,12.6,15.4,19.6):
        comignolo(b,u,-.1,z+.3,.8)
    b.draw('Via Coperta',*C0,0.,TH)


castello()
porta()
ponte()
giardino()
via_coperta()


# --- Houses round the moat -----------------------------------------------------------------

def capanna(b, x, y, w, l, z, alto, m, muro, sporto=.12):
    """A pitched roof with its ridge along the street."""
    v,u = l/2+sporto,w/2+.03
    b.add([(x-u,y-v,z),(x+u,y-v,z),(x+u,y,z+alto),(x-u,y,z+alto),(x-u,y+v,z),(x+u,y+v,z)],[(0,1,2,3),(3,2,5,4)],m)
    b.add([(x-u,y-v,z-.05),(x+u,y-v,z-.05),(x+u,y-v,z),(x-u,y-v,z)],[(0,1,2,3)],'Cotto')
    k = alto/v*l/2
    for s in (-1,1):
        b.add([(x+s*w/2,y-l/2,z-.02),(x+s*w/2,y+l/2,z-.02),(x+s*w/2,y,z+k)],[(0,1,2) if s > 0 else (2,1,0)],muro)
    b.tube((x-u,y,z+alto+.01),(x+u,y,z+alto+.01),.036,m,n=5)


def casa(b, s, t, w, l, h, m, tegola, r, piani=2, terra=.9, botteghe=True, imposte='Persiana verde', timpani=0, camini=2, passo=.95, tetto_=.3, padiglione=False, k=1.):
    """A town house on the grid. Its front looks west from t, its left flank north."""
    x,y = s+w/2,t+l/2
    b.block(x,y,h/2-.05,w,l,h+.1,m)
    for lato,(f,largo) in enumerate(((Muro(b,x,y,0.,l/2),w),(Muro(b,x,y,3*pi/2,w/2),l))):
        n = max(1,round(largo/passo))
        dz = (h-terra-.12)/piani
        f.profilo(-largo/2,largo/2,[(0.,-.05),(.035,-.05),(.035,.14),(0.,.17)],'Pietra',lato == 0)
        f.profilo(-largo/2,largo/2,[(0.,terra-.06),(.03,terra-.06),(.03,terra),(0.,terra)],'Pietra',lato == 0)
        for i in range(n):
            u = (i+.5-n/2)*largo/n
            if botteghe and lato == 0:
                f.piano(arco(u,0.,.56*largo/n,terra-.2,8),.012,'Vetrata' if r.random() < .6 else 'Loggia')
                f.ghiera(u,terra-.2-.28*largo/n,.28*largo/n,.06,.035,'Pietra')
                if r.random() < .45:
                    c = r.choice(('Rosso','Verde','Paglia','Blu'))
                    z,q = terra-.24,.36*largo/n
                    f.b.face([f.at(u-q,z,.03),f.at(u+q,z,.03),f.at(u+q,z-.16,.42),f.at(u-q,z-.16,.42)][::-1],c)
                    f.b.face([f.at(u-q,z-.16,.42),f.at(u+q,z-.16,.42),f.at(u+q,z-.23,.43),f.at(u-q,z-.23,.43)][::-1],'Bianco')
            elif r.random() < .85:
                finestra(f,u,.3,.26*k,.36*k,r,'Pietra')
            for j in range(piani):
                z,a = terra+dz*(j+.2),dz*(.62 if j < piani-1 or piani == 1 else .52)
                e = min(.36*largo/n,.36*k)
                finestra(f,u,z,e,a,r,'Pietra',timpano=(1+i%2 if timpani and j == 0 else 0),k=k)
                if imposte and r.random() < .88:
                    for q in (-1,1):
                        f.barra(u+q*(e/2+.055*k+.09*k),z-.01,.15*k,a+.02,.022,imposte)
        f.profilo(-largo/2-.05*lato,largo/2+.05,[(0.,h-.15),(.04,h-.12),(.05,h-.06),(.1,h-.04),(.1,h),(0.,h)],'Pietra')
    alto = tetto_*l
    if padiglione:
        tetto(b,x,y,w,l,h+.004,tetto_*min(w,l),tegola,.16)
    else:
        capanna(b,x,y,w,l,h+.004,alto,tegola,m)
    for i in range(camini):
        comignolo(b,x+(i+.5-camini/2)*w/camini*.8+r.uniform(-.2,.2),y+r.choice((-.18,.14))*l,h+.45*alto,r.uniform(.62,.85),.85)


surface('Persiana verde','4c6b4b',.6)
surface('Persiana bruna','6f4a33',.6)
surface('Persiana grigia','8c9691',.6)


def riva_est():
    """The sunlit row behind the moat, with the front of the theatre in it."""
    b,r = city_parts(),Random(1798)
    t = 17.2
    casa(b,-22.4,t,4.4,3.,1.95,'Intonaco giallo',TEGOLE[0],r,piani=1,terra=.82,imposte='Persiana verde',tetto_=.24)
    casa(b,-18.,t,3.2,3.2,2.2,'Intonaco rosa',TEGOLE[1],r,terra=.7,imposte='Persiana bruna',tetto_=.24,passo=.8)
    casa(b,-14.8,t,6.4,3.8,2.05,'Intonaco ocra',TEGOLE[2],r,piani=1,terra=.95,imposte=None,timpani=1,passo=1.05,padiglione=True,camini=1,tetto_=.17)
    f = Muro(b,-14.8+3.2,t,0.)
    f.rilievo([(-1.05,2.05),(1.05,2.05),(0.,2.5)],.13,'Intonaco ocra',-.3)
    f.profilo(-1.1,1.1,[(.13,2.05),(.17,2.05),(.17,2.11),(.13,2.11)],'Pietra')
    f.piano(tondo(0.,2.24,.09),.136,'Marmo')
    casa(b,-8.4,t,2.6,2.6,1.4,'Mattone chiaro',TEGOLE[3],r,piani=1,terra=.62,imposte='Persiana verde',tetto_=.18,passo=.8)
    casa(b,-5.8,t,3.1,2.4,1.18,'Intonaco crema',TEGOLE[0],r,piani=1,terra=.55,imposte='Persiana grigia',tetto_=.16,passo=.75,camini=1)
    casa(b,-2.7,t,2.5,2.4,1.28,'Intonaco rosso',TEGOLE[2],r,piani=1,terra=.58,imposte='Persiana verde',tetto_=.16,passo=.75,camini=1)
    casa(b,-.2,t,3.3,2.4,1.16,'Intonaco giallo',TEGOLE[1],r,piani=1,terra=.55,imposte='Persiana bruna',tetto_=.16,passo=.75,camini=1)
    casa(b,3.1,t,3.4,2.4,1.26,'Intonaco salvia',TEGOLE[4],r,piani=1,terra=.58,imposte='Persiana grigia',tetto_=.16,passo=.75,camini=1)
    b.draw('Corso della Giovecca',*C0,0.,TH)


riva_est()


def merli(f, u0, u1, z, h, m, passo=.42, out=0., spesso=.14):
    """Swallow-tail battlements."""
    n = max(1,round((u1-u0)/passo))
    p = (u1-u0)/n
    for i in range(n):
        u,q = u0+(i+.5)*p,.31*p
        f.rilievo([(u-q,z),(u+q,z),(u+q,z+h),(u,z+.62*h),(u-q,z+h)],out,m,out-spesso)


def palazzo_ducale():
    """The old palace of the dukes, now the town hall: brick, battlements and a watchtower."""
    b,r = city_parts(),Random(1245)
    s0,s1,t0,t1,h = 22.4,32.,-4.2,5.6,2.3
    x,y,w,l = (s0+s1)/2,(t0+t1)/2,s1-s0,t1-t0
    b.block(x,y,h/2-.05,w,l,h+.1,'Mattone')
    for f,largo in ((Muro(b,x,y,0.,l/2),w),(Muro(b,x,y,3*pi/2,w/2),l)):
        f.profilo(-largo/2,largo/2,[(0.,-.05),(.05,-.05),(.05,.2),(0.,.24)],'Pietra')
        f.profilo(-largo/2,largo/2,[(0.,1.12),(.04,1.12),(.04,1.18),(0.,1.18)],'Marmo')
        n = round(largo/1.12)
        for i in range(n):
            u = (i+.5-n/2)*largo/n
            f.rilievo(arco(u,0.,.72,.98,10),.03,'Marmo')
            f.piano(arco(u,.0,.56,.9,10),.036,'Loggia' if i%3 else 'Vetrata')
            bifora(f,u,1.34,.5,.6,r)
        beccatelli(f,-largo/2-.12,largo/2+.12,h-.28,.28,.13,round(largo/.4),'Mattone')
        f.profilo(-largo/2-.13,largo/2+.13,[(.13,h),(.13,h+.2),(.16,h+.2),(.16,h+.25),(-.14,h+.25)],'Mattone')
        merli(f,-largo/2-.13,largo/2+.13,h+.25,.32,'Mattone',.44,.13)
    tetto(b,x,y,w-.5,l-.5,h+.1,.5,TEGOLE[1],0.)
    for i in range(5):
        comignolo(b,x-3.+1.5*i,y-1.4+2.8*(i%2),h+.25,.72)
    # The tower by the cathedral square.
    x,y,w,z = s0+.95,t1-.9,1.5,3.7
    b.block(x,y,z/2,w,w,z,'Mattone estense')
    for f in lati(b,x,y,w):
        bifora(f,0.,2.65,.52,.6,r)
        beccatelli(f,-w/2-.12,w/2+.12,z-.32,.34,.14,5,'Mattone estense')
        f.profilo(-w/2-.14,w/2+.14,[(.14,z),(.14,z+.2),(.17,z+.2),(.17,z+.25),(-.14,z+.25)],'Mattone estense')
        merli(f,-w/2-.14,w/2+.14,z+.25,.34,'Mattone estense',.4,.14)
    b.draw('Palazzo Municipale',*C0,0.,TH)


def bifora(f, u, z, w, h, r, m='Marmo'):
    """Two pointed lights and a small column under one arch."""
    f.rilievo(arco(u,z-.04,w+.12,h+.12,10),.03,m)
    f.b.face([f.at(*p,.034) for p in arco(u,z+.3*h,w,.7*h,10)],'Mattone chiaro')
    for s in (-1,1):
        f.piano(arco(u+s*.25*w,z,.38*w,.8*h,6),.04,r.choice(vetri))
    f.rilievo(rett(u,z,.05,.62*h),.055,m)
    f.piano(tondo(u,z+.86*h,.07*w,8),.041,'Apertura')
    f.barra(u,z-.09,w+.22,.05,.07,m)


palazzo_ducale()


# --- The cathedral -------------------------------------------------------------------------

def cattedrale():
    """Saint George's: three marble gables towards the evening, brick flanks with dwarf galleries.

    Local axes: the middle of the front is the origin, the front looks to -y, the choir stands behind.
    """
    b,r = city_parts(),Random(1135)
    W,L,cima = 4.8,9.,3.62
    f = Muro(b,0.,0.,0.)
    corsi = 'Marmo','Marmo rosa'
    for k in (-1,0,1):
        u,p = k*W/3,W/3
        f.piano([(u-p/2,-.3),(u+p/2,-.3),(u+p/2,2.86),(u,cima),(u-p/2,2.86)],0.,'Marmo')
        for z in (.32,.62,1.02,1.94,2.62):
            f.barra(u,z,p,.05,.012,'Marmo rosa')
        # Gable with its raking cornice and a round window.
        for s in (-1,1):
            f.b.face([f.at(u+s*(p/2+.02),2.83,.07),f.at(u,cima-.03,.07),f.at(u,cima+.06,.07),f.at(u+s*(p/2+.02),2.92,.07)][::-s],'Marmo grigio')
            f.b.face([f.at(u+s*(p/2+.02),2.92,.07),f.at(u,cima+.06,.07),f.at(u,cima+.06,-.12),f.at(u+s*(p/2+.02),2.92,-.12)][::-s],'Marmo grigio')
        f.rilievo(tondo(u,2.96,.21,16),.03,'Marmo rosa')
        f.piano(tondo(u,2.96,.155,16),.036,'smoke')
        n = 6                                                 # two galleries of little arches
        for z,h in ((1.1,.7),(2.02,.52)):
            f.piano(rett(u,z,p-.26,h),.004,'Loggia')
            for i in range(n+1):
                f.barra(u+(i-n/2)*(p-.26)/n,z,.035,h-.08,.045,'Marmo')
            for i in range(n):
                q = u+(i+.5-n/2)*(p-.26)/n
                f.ghiera(q,z+h-.13,.07,.035,.04,'Marmo',6)
            f.barra(u,z-.05,p-.2,.05,.08,'Marmo grigio')
            f.barra(u,z+h,p-.2,.05,.08,'Marmo grigio')
        if k:
            f.rilievo(arco(u,-.05,.52,.86,10),.03,'Marmo rosa')
            f.piano(arco(u,-.05,.36,.76,10),.036,'Legno scuro')
    for i in range(4):                                        # the four buttresses with their pinnacles
        u = (i-1.5)*W/3
        f.rilievo(rett(u,-.3,.2,3.3),.12,'Marmo')
        x,y,_ = f.at(u,0.,.02)
        quadro(b,x,y,[(2.96,.24),(3.04,.24),(3.06,.17),(3.36,.17),(3.84,.01)],'Marmo grigio')
    # The porch on columns, above it the loggia with the Last Judgement.
    for s in (-1,1):
        x,y,_ = f.at(s*.34,0.,.33)
        b.vertical(x,y,-.1,.12,.09,'Marmo rosa',.09,8)
        b.vertical(x,y,.12,.62,.045,'Marmo rosa',.045,8)
        b.block(x,y,.65,.13,.13,.07,'Marmo')
    f.rilievo([(-.42,.68),(-.27,.68)]+[(.27*cos(pi-pi*i/8),.68+.27*sin(pi*i/8)) for i in range(1,8)]+[(.27,.68),(.42,.68),(.42,1.08),(-.42,1.08)],.4,'Marmo',.3)
    f.piano(arco(0.,-.05,.5,.95,10),.02,'Legno scuro')
    f.b.block(*f.at(0.,0.,.2)[:2],1.04,.84,.42,.08,'Marmo')
    for u in (-.36,-.12,.12,.36):
        x,y,_ = f.at(u,0.,.34)
        b.vertical(x,y,1.08,1.6,.026,'Marmo rosa',.026,6)
    f.piano(rett(0.,1.08,.8,.6),.09,'Loggia')
    for u in (-.24,0.,.24):
        f.ghiera(u,1.6,.1,.03,.38,'Marmo',6)
    f.rilievo([(-.42,1.72),(.42,1.72),(0.,2.24)],.38,'Marmo',.13)
    for s in (-1,1):
        f.b.face([f.at(s*.46,1.7,.41),f.at(0.,2.29,.41),f.at(0.,2.29,.1),f.at(s*.46,1.7,.1)][::-s],'Marmo grigio')
    # Nave and aisles in brick.
    nave,eave,colmo = 2.3,2.35,3.05
    b.block(0.,L/2+.03,.62,W-.1,L-.06,1.9,'Mattone')
    b.block(0.,L/2+.04,(eave-.25)/2,nave,L-.08,eave+.25,'Mattone')
    for s in (-1,1):
        b.face([(s*(W/2+.08),.06,1.56),(s*(W/2+.08),L,1.56),(s*nave/2,L,1.92),(s*nave/2,.06,1.92)][::s],TEGOLE[2])
        b.face([(s*(nave/2+.1),.06,eave+.0),(s*(nave/2+.1),L,eave+.0),(0.,L,colmo),(0.,.06,colmo)][::s],TEGOLE[0])
    b.face([(-nave/2,L,1.5),(-nave/2,L,eave),(0.,L,colmo),(nave/2,L,eave),(nave/2,L,1.5)],'Mattone')
    g = Muro(b,0.,0.,3*pi/2,W/2-.05)                          # the northern flank, u runs towards the front
    n = 26
    for i in range(n):
        u = -.35-(i+.5)*(L-.5)/n
        f.b.face([g.at(u-.12,1.2,.004),g.at(u+.12,1.2,.004),g.at(u+.12,1.44,.004),g.at(u-.12,1.44,.004)],'Loggia')
        g.barra(u-.5*(L-.5)/n,1.17,.045,.24,.05,'Marmo')
        g.ghiera(u,1.36,.11,.035,.04,'Marmo',4)
    g.profilo(-L,-.3,[(0.,1.12),(.07,1.12),(.07,1.17),(0.,1.17)],'Marmo')
    g.profilo(-L,-.3,[(0.,1.48),(.07,1.5),(.07,1.56),(0.,1.56)],'Marmo')
    for i in range(7):
        u = -.9-i*1.18
        g.barra(u+.59,-.3,.16,1.42,.08,'Mattone chiaro')
        g.rilievo(arco(u,.32,.4,.7,8),.025,'Marmo')
        g.piano(arco(u,.36,.28,.6,8),.03,r.choice(vetri))
    g = Muro(b,0.,0.,3*pi/2,nave/2)
    for i in range(6):
        g.piano(arco(-1.2-1.3*i,1.93,.2,.15,6),.01,'smoke')
    lathe(b,0.,L,[(-.3,1.5),(1.6,1.5)],'Mattone',14)          # the choir
    lathe(b,0.,L,[(1.6,1.6),(2.3,.05)],TEGOLE[2],14)
    # The bell tower that never got its spire.
    x,y,w = 2.95,7.5,1.42
    quadro(b,x,y,[(-.6,w+.16),(.34,w+.16),(.4,w)],'Marmo grigio')
    piano_,z = 1.17,.4
    for k in range(4):
        z0,z1 = z+k*piano_,z+(k+1)*piano_
        quadro(b,x,y,[(z0,w-.06),(z1,w-.06)],'Marmo rosa')
        for a in (0.,pi/2,pi,3*pi/2):
            q = Muro(b,x,y,a,w/2-.03)
            for s in (-1,1):
                q.barra(s*(w/2-.13),z0,.2,piano_,.05,'Marmo')
                q.piano(arco(s*.265,z0+.2,.4,.74,10),.012,'Loggia')
                q.ghiera(s*.265,z0+.74,.2,.07,.045,'Marmo',8)
                for e in (-1,1):
                    q.barra(s*.265+e*.225,z0+.14,.06,.6,.044,'Marmo')
            q.barra(0.,z0,.13,piano_,.06,'Marmo')
            q.barra(0.,z0+.1,w-.3,.06,.055,'Marmo grigio')
        quadro(b,x,y,[(z1-.12,w-.02),(z1-.06,w+.1),(z1,w+.14),(z1+.01,w-.05)],'Marmo')
    z = z+4*piano_
    quadro(b,x,y,[(z,w-.04),(z+.16,w-.04),(z+.17,w+.06),(z+.24,w+.06),(z+.36,.04)],'Marmo grigio')
    return b


DUOMO = 10.3,26.                                             # the middle of its front


def torre_orologio():
    b = city_parts()
    w,z = .62,3.3
    b.block(0.,0.,z/2-.3,w,w,z+.6,'Mattone')
    for f in lati(b,0.,0.,w):
        f.rilievo(tondo(0.,2.72,.24,20),.03,'Marmo')
        f.piano(tondo(0.,2.72,.2,20),.036,'opal')
        f.piano([(-.012,2.72),(.012,2.72),(.012,2.88),(-.012,2.88)],.042,'Nero')
        f.piano([(0.,2.708),(.12,2.76),(.115,2.782),(0.,2.732)],.042,'Nero')
        for q in (.9,1.7):
            f.piano(arco(0.,q,.16,.34,6),.01,'smoke')
        f.profilo(-w/2-.06,w/2+.06,[(0.,z-.14),(.08,z-.05),(.08,z),(0.,z)],'Marmo')
    quadro(b,0.,0.,[(z,.5),(z+.6,.5)],'Intonaco ocra')
    for f in lati(b,0.,0.,.5):
        f.piano(arco(0.,z+.1,.24,.4,8),.01,'Loggia')
    quadro(b,0.,0.,[(z+.6,.62),(z+.66,.62)],'Marmo',True,True)
    quadro(b,0.,0.,[(z+.66,.6),(z+1.05,.02)],TEGOLE[1])
    return b


# --- The town up to its walls --------------------------------------------------------------

group('18  •  Ferrara')
cinta = lambda x: 56.6-.0045*x*x                              # the ring of brick walls, a green rampart from within


def libero(x, d):
    s,t = alla_griglia(x,d)
    return d > 17. and d < cinta(x)-1.5 and (t > EST+3. or s > SUD+3.) and not (4.5 < s < 20. and t < 21.5)


citta.reserve(*griglia(-8.,18.9),29.,5.,TH)                 # the houses that stand there already
citta.reserve(*griglia(27.2,.7),11.,11.,TH)
citta.reserve(*griglia(12.,16.),13.,8.,TH)                   # the squares before the castle and the cathedral
citta.reserve(*griglia(17.5,12.),14.,12.,TH)
citta.put(cattedrale(),*DUOMO,TH,name='Cattedrale di San Giorgio',haze=.05,flood=.25)
citta.put(torre_orologio(),15.1,28.6,TH,name="Torre dell'Orologio",haze=.07,flood=.2)


def torre_acqua():
    """The water tower, a white little temple of the thirties."""
    b,n = city_parts(),12
    lathe(b,0.,0.,[(-.2,.92),(.12,.92),(.14,.84),(.26,.84)],'Marmo grigio',n)
    lathe(b,0.,0.,[(.26,.4),(1.5,.4)],'Marmo grigio',n)
    for i in range(n):
        a = tau*(i+.5)/n
        b.vertical(.7*cos(a),.7*sin(a),.26,1.46,.075,'Bianco',.065,6)
    lathe(b,0.,0.,[(1.44,.86),(1.6,.86),(1.62,.8),(2.3,.8),(2.34,.9),(2.44,.9)],'Bianco',n)
    lathe(b,0.,0.,[(2.44,.7),(2.62,.62),(2.8,.36),(2.86,.0)],'Marmo grigio',n)
    for i in range(n):
        a = tau*i/n
        b.block(.8*cos(a),.8*sin(a),1.96,.09,.09,.5,'Marmo grigio')
    return b


citta.put(torre_acqua(),*citta.spot(11.75,.4525),.2,name='Acquedotto',scale=.92,flood=.4)
for u,top,h,w,testa,muro in ((-20.6,.4645,3.2,.52,'pyramid','redbrick'),(-14.1,.4617,2.8,.46,'needle','brick'),(-6.3,.4571,2.6,.42,'pyramid','redbrick'),(19.4,.4525,2.3,.4,'needle','brick'),(16.9,.4565,2.6,.44,'pyramid','redbrick'),
                             (21.2,.4599,3.,.5,'pyramid','brick')):
    citta.put(bd.tower(h,w,wall=muro,head=testa,cap='redtile',clock=False,storeys=5,share=.84),*citta.spot(u,top),TH,flood=.15)
for u,top,h in ((-17.4,.4686,2.7),(-11.4,.4536,2.2),(19.3,.4674,2.5)):
    citta.put(bd.church(h,spires=0,wall='brick',roof='redtile',nave=1.),*citta.spot(u,top),TH+.4,flood=.15)


def bastioni():
    """The rampart as you see it from the town: grass, a gravel walk, rows of limes and poplars."""
    prato,ghiaia,campo = (bd._matter(c,citta.haze,citta.sky) for c in ('6f8f46','cdb994','86a052'))
    b = city_parts()
    xs = [i*1.5 for i in range(-26,27)]
    terra = lambda x,d:citta.base(d)-.02
    righe = (-1.5,0.),(-.2,.34),(.12,.36),(.62,.36),(1.1,.33),(1.7,-.25),(3.4,-.05)
    for x,y in zip(xs,xs[1:]):
        for k,((o,h),(p,q)) in enumerate(zip(righe,righe[1:])):
            b.face([(x,cinta(x)+o,terra(x,cinta(x)+o)+h),(y,cinta(y)+o,terra(y,cinta(y)+o)+h),(y,cinta(y)+p,terra(y,cinta(y)+p)+q),(x,cinta(x)+p,terra(x,cinta(x)+p)+q)],
                   ghiaia if k == 2 else campo if k == 5 else prato)
    b.draw('Mura degli Angeli',0,0,0)
    r = Random(1493)
    for i in range(170):
        x = -36.+72.*i/170+r.uniform(-.1,.1)
        o = (.05,.85)[i%2]
        citta.tree(x,cinta(x)+o,r.uniform(.24,.33),terra(x,cinta(x)+o)+.36)


bastioni()


def quartieri(x, d):
    r = citta.rng.random()
    if d < 42.:
        return 'old' if r < .72 else 'quarter' if r < .93 else 'park'
    return 'old' if r < .5 else 'quarter' if r < .66 else 'villas' if r < .86 else 'park'


citta.fill(quartieri,where=libero,apron=.5,rise=.26,lamps=0,leafy=.7,cypress=.06,pines=.04,floors=(2,2,3,3),
           walls=('c4674a','b9573f','e2a65e','d98a62','edc88c','cf7c58','e8d2ab'),roofs=('b0604a','984e39','bd735a','87442f','a96650'),lit=.6,glow=1.1,
           trees=('48683a','65813f','3a5a34','7f9049'),parks=.05)
citta.stats()


# --- The plain down to the sea -------------------------------------------------------------

group('19  •  Pianura padana')
PIANA = 57.
pianura = bd.plain('Campagna',1471,near=PIANA,far=190.,level=citta.base(PIANA)-.04,top=.414,haze=(.17,.52),fill=False,shrink=.34,cell=(11.,5.))
piede = lambda u, top: pianura.spot(u,top)


def nastro(b, us, sotto, sopra, m, dz=0.):
    """A strip of land given by its lower and upper edge in the frame."""
    p = [[pianura.spot(u,f(u)) for u in us] for f in (sotto,sopra)]
    for i in range(len(us)-1):
        b.face([(x,d,pianura.ground(x,d)+dz) for x,d in (p[0][i],p[0][i+1],p[1][i+1],p[1][i])],m)


def terreno(tono):
    return bd._matter(tono,pianura.haze,pianura.sky)


FIUME = (lambda u:.4376+.0012*sin(.21*u+1.)),(lambda u:.4334+.0010*sin(.21*u+1.3))
def oltre_il_fiume(x, d):
    return lens.see(x,d,pianura.ground(x,d))[1] < FIUME[1](lens.see(x,d,pianura.ground(x,d))[0])-.0008


def po_di_volano():
    b = city_parts()
    us = [i*1.25 for i in range(-26,27)]
    nastro(b,us,lambda u:.4491,lambda u:FIUME[0](u)-.0008,terreno('8aa452'))
    nastro(b,us,FIUME[0],FIUME[1],bd._wet(pianura.haze,.15),.01)
    nastro(b,us,lambda u:FIUME[1](u)+.0008,lambda u:FIUME[1](u)-.0032,terreno('7f9a4a'),-.03)
    b.draw('Valley • Po di Volano',0,0,0)
    x,d = piede(-9.6,.4354)
    bd.put(bd.ship(2.2,'cargo',hull='6b3a2e'),'Chiatta',x,d,pianura.ground(x,d)+.03,.1,haze=.2,paint=True)


po_di_volano()


def san_giorgio():
    """The basilica outside the walls and its leaning tower."""
    b = city_parts()
    w,h = .4,2.35
    b.block(0.,0.,h/2,w,w,h,'redbrick')
    for f in lati(b,0.,0.,w):
        for k,z in enumerate((.55,1.05,1.5)):
            f.barra(0.,z,w+.04,.05,.03,'stone')
        f.piano(arco(0.,1.62,.2,.36,6),.02,'smoke')
        f.barra(0.,2.1,w+.06,.06,.05,'stone')
    quadro(b,0.,0.,[(h,w+.1),(h+.3,.02)],'redtile')
    b.vs = [(u+.055*z,v,z) for u,v,z in b.vs]                 # it leans
    b.block(.95,.7,.5,1.,2.2,1.,'cream')
    b.add([(.4,-.42,1.),(1.5,-.42,1.),(.95,-.42,1.4),(.4,1.8,1.),(1.5,1.8,1.),(.95,1.8,1.4)],[(0,1,2),(0,2,5,3),(1,4,5,2)],'redtile')
    b.face([(.42,-.415,0.),(1.48,-.415,0.),(1.48,-.415,1.02),(.95,-.415,1.42),(.42,-.415,1.02)],'cream')
    b.block(2.3,.9,.3,1.7,1.4,.6,'honey')
    b.add([(1.4,.15,.6),(3.2,.15,.6),(3.2,1.65,.6),(1.4,1.65,.6),(1.4,.9,.86),(3.2,.9,.86)],[(0,1,5,4),(4,5,2,3)],'redtile')
    return b


x,d = piede(-4.2,.4304)
bd.put(san_giorgio(),'San Giorgio fuori le Mura',x,d,pianura.ground(x,d)-.03,.35,haze=.24,flood=.25,paint=True)
pianura.reserve(x+.6,d+.4,3.6,2.6,.35)
def coltivi(x, d):
    r = pianura.rng.random()
    return 'copse' if d < 100. and r < .035 else 'village' if d < 92. and r < .07 else 'field'


def podere(b, x, d, r, h=1., a=.4):
    """A farm of the plain: the brick house, the barn with its arches, and a row of Lombardy poplars."""
    z = pianura.ground(x,d)-.03
    q = Assi(b,x,d,z,a,h)
    for u,w,l,alto,m in ((0.,1.05,.62,.62,'d08a63'),(1.45,1.3,.72,.5,'c07452')):
        q.block(u,0.,alto/2,w,l,alto,terreno(m))
        q.add([(u-w/2-.05,-l/2-.05,alto),(u+w/2+.05,-l/2-.05,alto),(u+w/2+.05,l/2+.05,alto),(u-w/2-.05,l/2+.05,alto),(u-.26*w,0.,alto+.27),(u+.26*w,0.,alto+.27)],
              [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],terreno('a65a41'))
        for i in range(3):
            e = u+(i-1)*.3*w
            q.face([(e-.09,-l/2-.01,.05),(e+.09,-l/2-.01,.05),(e+.09,-l/2-.01,.3),(e-.09,-l/2-.01,.3)],terreno('4a3a34'))


def pioppo(b, x, d, h, m):
    z = pianura.ground(x,d)
    lathe(b,x,d,[(z,.02*h),(z+.12*h,.1*h),(z+.45*h,.125*h),(z+.8*h,.07*h),(z+h,.004)],m,6,x)


def campagna():
    """Orchards in rows, wheat, canals, farms with poplars and one brick bell tower behind the other."""
    b,r = city_parts(),Random(1598)
    grano,mais,prato,terra_ = terreno('e0c05c'),terreno('9fb84c'),terreno('7fae4e'),terreno('b98f66')
    for u0,u1,t0,t1,m in ((-23.,-17.6,.4293,.4259,grano),(-16.4,-12.6,.4277,.4244,mais),(-11.6,-7.2,.4304,.4273,grano),(-14.6,-9.2,.4230,.4208,grano),(-22.,-15.2,.4219,.4201,prato),(-5.4,-1.6,.4282,.4248,mais),
                          (-1.4,3.4,.4304,.4268,grano),(4.2,7.4,.4286,.4253,prato),(6.,9.4,.4237,.4212,grano),(9.8,13.2,.4304,.4273,grano),(13.8,18.6,.4282,.4248,mais),(12.,17.,.4228,.4208,grano),(19.2,24.,.4302,.4264,grano),
                          (18.,23.4,.4233,.4210,terra_),(-7.,-3.,.4224,.4204,terra_)):
        us = [u0+(u1-u0)*i/4 for i in range(5)]
        nastro(b,us,lambda u:t0+.0002*(u-u0),lambda u:t1+.0003*(u-u0),m,.035)
    acqua = bd._wet(pianura.haze,.15)                         # canals
    for t0,p,q in ((.4248,-25.,26.),(.4204,-25.,-2.),(.4195,3.,26.)):
        us = [p+(q-p)*i/16 for i in range(17)]
        nastro(b,us,lambda u:t0+.00006*u,lambda u:t0-.00055+.00006*u,acqua,.05)
    for u,t,n,m in ((-20.6,.4322,10,'557a3c'),(-14.6,.4320,12,'4d7038'),(-8.4,.4317,9,'638845'),(-3.4,.4317,9,'557a3c'),(7.6,.4320,10,'557a3c'),(12.4,.4322,11,'4d7038'),(18.2,.4320,12,'638845'),(23.4,.4322,8,'557a3c')):
        m = terreno(m)                                        # apples and pears, row beside row
        x,d = piede(u,t)
        for i in range(n):
            for (y,e),(w,g) in [((x+(i-n/2)*.5+.1*k,d+1.5*k),(x+(i-n/2)*.5+.1*k+.1,d+1.5*k+1.44)) for k in range(4)]:
                z,v = pianura.ground(y,e),pianura.ground(w,g)
                b.add([(y-.1,e,z),(y+.1,e,z),(y,e,z+.34),(w-.1,g,v),(w+.1,g,v),(w,g,v+.34)],[(0,1,2),(1,4,5,2),(3,0,2,5)],m)
    verdi = [terreno(c) for c in ('5f8a40','6f9a48','4f7836')]
    for u,t,h,n,passo in ((-21.4,.4299,1.2,7,.55),(-12.2,.4286,1.25,8,.5),(-7.9,.4277,1.1,5,.5),(1.2,.4279,1.2,6,.5),(8.9,.4293,1.25,7,.5),(15.6,.4286,1.2,8,.5),(21.8,.4279,1.1,6,.5),(-17.4,.4239,1.05,7,.5),(-9.9,.4230,1.,6,.5),(5.2,.43,1.,6,.5),
                          (12.6,.43,1.05,7,.5),(19.4,.4226,1.,7,.5)):
        x,d = piede(u,t)
        podere(b,x,d,r,h*r.uniform(.5,.66),r.uniform(-.5,.6))
        for i in range(n):
            pioppo(b,x-1.+i*passo*(1 if i%2 else -1)*.6-.6,d+.9+.35*i,h*r.uniform(.95,1.25),r.choice(verdi))
    b.draw('Valley • Coltivi',0,0,0)
    for i,(u,t,h) in enumerate(((-22.6,.4275,2.1),(-15.9,.4248,1.8),(-11.,.4215,1.5),(-6.6,.4259,1.9),(.6,.4230,1.7),(7.4,.4255,1.9),(11.4,.4206,1.4),(14.6,.4239,1.8),(17.2,.4217,1.5),(22.8,.4248,1.9),(-19.,.4192,1.3),(-3.,.4192,1.3),(20.6,.4188,1.2))):
        x,d = piede(u,t)
        bd.put(bd.tower(h,.17*h,wall='redbrick' if i%3 else 'brick',head='needle' if i%2 else 'pyramid',cap='redtile',clock=False,storeys=4,share=.8),f'Campanile {i+1:02d}',x,d,pianura.ground(x,d)-.03,.3,haze=pianura.air(d),paint=True)


pianura.fill(coltivi,where=oltre_il_fiume,parks=0.,squares=0.,paving='a39a62',lamps=0,glow=.1,crops=('8fae4a','c9b75a','79a048','b3b850','b8936a','8aa84e','d8c26a'),
             leafy=.6,roofs=('a65a41','8c4c3a','b0674b'),walls=('e6c79a','d9946c','efe0c0'),trees=('4d6a3c','6b8245','3f5f38'))
campagna()


def valli():
    """Reed beds of the lagoon as flat dark strips in the silver water."""
    b,r = city_parts(),Random(5)
    for u,t,w in ((-20.,.4124,5.),(-12.,.4115,6.),(-5.,.4127,4.),(2.,.42,5.),(8.,.4127,4.4),(13.5,.4114,5.),(20.5,.4125,5.),(-16.,.4095,6.),(-1.5,.4090,5.),(10.,.4089,6.),(23.,.4093,5.),(-23.,.4083,4.),(4.4,.4077,4.),(16.4,.4080,5.)):
        d = 200.
        for q in (-1.,-.35,.4):
            a,e = u+.5*w*q,.5*w*r.uniform(.4,.7)
            (x,z),(y,g) = lens.at(a-e,t,d),lens.at(a+e,t,d)
            h = r.uniform(.05,.11)
            b.face([(x,d,z-.05),(y,d,g-.05),(y,d,g+.7*h),((x+y)/2,d,g+h),(x,d,z+.6*h)],terreno(r.choice(('a59a5e','8f9a5a','b3a468'))))
    b.draw('Valley • Canneti',0,0,0)


bd.water('Valli di Comacchio',near=172.,far=290.,level=pianura.base(172.)-.05,top=ORIZZONTE,haze=(.3,.42),deep='f2e6da',glitter=1.8)
valli()


# --- Palaces round the square --------------------------------------------------------------

group('11  •  Palazzi')


def diamanti():
    """The Renaissance palace with its thousands of pointed marble blocks."""
    b,r = city_parts(),Random(1493)
    s0,t0,w,l,h = -14.2,-47.,10.4,8.,3.95
    x,y = s0+w/2,t0+l/2
    b.block(x,y,h/2-.05,w,l,h+.1,'Marmo grigio')
    for lato,(f,largo) in enumerate(((Muro(b,x,y,0.,l/2),w),(Muro(b,x,y,3*pi/2,w/2),l))):
        n,vuoti = round(largo/1.7),[]
        f.profilo(-largo/2-.1*lato,largo/2+.1,[(.0,-.1),(.13,-.1),(.13,.16),(.08,.22),(0.,.22)],'Marmo grigio')
        for i in range(n):
            u = (i+.5-n/2)*largo/n
            if lato == 0 and i == n//2:
                f.rilievo(arco(u,0.,1.12,1.78,14),.12,'Marmo')
                f.piano(arco(u,.05,.82,1.55,14),.137,'Legno')
                for q in (-1,1):
                    f.barra(u+q*.21,.16,.34,.42,.15,'Legno scuro')
                    f.barra(u+q*.21,.7,.34,.36,.15,'Legno scuro')
                    f.barra(u+q*.66,.0,.16,1.72,.17,'Marmo')
                f.barra(u,1.72,1.66,.16,.22,'Marmo')
                vuoti.append((u,.8,0.,1.92))
            else:
                finestra(f,u,.72,.56,.78,r,k=1.5)
                f.barra(u,1.62,.86,.07,.17,'Marmo')
                vuoti.append((u,.44,.5,1.72))
            finestra(f,u,2.36,.56,.86,r,timpano=1,k=1.5)
            vuoti.append((u,.46,2.16,3.42))
        for z,o in ((1.92,.12),(3.5,.09)):
            f.profilo(-largo/2-.1*lato,largo/2+.1,[(0.,z),(.6*o,z),(o,z+.07),(o,z+.13),(0.,z+.13)],'Marmo')
        p,q = .37,.205
        for j in range(16):
            z = .335+q*j
            if 1.82 < z < 2.12 or z > 3.45:
                continue
            i0 = -largo/2+(.5 if j%2 else 0.)*p
            for i in range(-1,round(largo/p)+1):
                a,e = max(-largo/2,i0+i*p),min(largo/2,i0+i*p+p)
                for u,m,z0,z1 in vuoti:
                    if z0 < z < z1 and a < u+m and e > u-m:
                        a,e = (a,min(e,u-m)) if a < u-m else (max(a,u+m),e)
                if e-a < .1:
                    continue
                f.b.add([f.at(a+.012,z-q/2+.01,.006),f.at(e-.012,z-q/2+.01,.006),f.at(e-.012,z+q/2-.01,.006),f.at(a+.012,z+q/2-.01,.006),f.at((a+e)/2,z,.006+.27*min(e-a,p))],
                        [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(('Marmo','Marmo','Marmo rosa','Marmo','Marmo grigio')))
        for i in range(n):                                    # little windows under the eaves
            u = (i+.5-n/2)*largo/n
            f.rilievo(rett(u,3.68,.36,.15),.02,'Marmo')
            f.piano(rett(u,3.7,.26,.11),.026,'smoke')
        f.profilo(-largo/2-.3*lato,largo/2+.3,[(0.,h-.1),(.1,h-.08),(.16,h),(.3,h+.03),(.3,h+.1),(0.,h+.1)],'Marmo')
        k = -1 if lato == 0 else 1                            # candelabra on the corner and the balcony round it
        for z,a in ((.22,1.7),(2.08,1.42)):
            f.barra(k*(largo/2-.13),z,.26,a,.1,'Marmo')
            f.barra(k*(largo/2-.13),z+.12,.12,a-.24,.125,'Marmo rosa')
    for i in range(2):
        f = Muro(b,s0-.02,t0-.02,(0.,3*pi/2)[i],.36)
        u0,u1 = (-.36,1.1) if i == 0 else (-1.1,.36)
        f.profilo(u0,u1,[(-.4,1.98),(0.,2.02),(.03,2.1),(-.4,2.1)],'Marmo')
        balaustra(f,u0,u1,2.1,.4)
    tetto(b,x,y,w,l,h+.1,.9,TEGOLE[0],.34)
    for i in range(4):
        comignolo(b,x-3.3+2.2*i,y+(.9 if i%2 else -.8),h+.5,.85)
    b.draw('Palazzo dei Diamanti',*C0,0.,TH)


def portico():
    """A red-brick palace of merchants on an arcade of marble columns."""
    b,r = city_parts(),Random(1472)
    s0,t0,w,l,z0,h = -38.,-24.,11.6,6.4,1.62,3.25
    x,y,n,sotto = s0+w/2,t0+l/2,8,1.35
    b.block(x,t0+sotto+(l-sotto)/2,z0/2,w,l-sotto,z0,'Intonaco crema')
    b.block(x,y,(z0+h)/2,w,l,h-z0,'Mattone')
    b.block(x,t0+sotto/2+.1,.035,w,sotto+.5,.07,'Pietra')
    f,g = Muro(b,x,y,0.,l/2),Muro(b,x,t0+sotto,0.)
    passo = w/n
    for i in range(n):
        c,raggio,imposta = -w/2+(i+.5)*passo,passo/2-.12,.98
        t = [pi*(1-j/10) for j in range(11)]
        for a,e in zip(t,t[1:]):
            P,Q = (c+raggio*cos(a),imposta+raggio*sin(a)),(c+raggio*cos(e),imposta+raggio*sin(e))
            f.piano([P,Q,(Q[0],z0+.002),(P[0],z0+.002)],0.,'Mattone')
            f.b.face([f.at(*P,0.),f.at(*P,-.34),f.at(*Q,-.34),f.at(*Q,0.)],'Cotto')
        f.ghiera(c,imposta,raggio,.09,.03,'Cotto',10)
        k = r.random()
        g.piano(arco(c,.07,.86,1.2,10),.01,'Vetrata' if k < .75 else 'Legno scuro')
        g.ghiera(c,.84,.43,.07,.04,'Pietra',10)
        for u in (-.14,.14):
            g.piano(rett(c+u,.07,.03,1.1),.016,'Legno scuro')
        bifora(f,c,2.02,.62,.86,r)
    for i in range(n+1):
        u = -w/2+i*passo
        u = max(-w/2+.12,min(w/2-.12,u))
        f.piano(rett(u,.98,.26,z0-.978),.004,'Mattone')
        X,Y,_ = f.at(u,0.,-.17)
        b.block(X,Y,.12,.3,.3,.1,'Pietra')
        lathe(b,X,Y,[(.17,.13),(.22,.1),(.84,.085),(.86,.1),(.93,.16),(.98,.17)],'Marmo',10)
        if i%2 == 0:
            f.rilievo(tondo(u,1.36,.1,14),.03,'Marmo')
            f.piano(tondo(u,1.36,.065,14),.036,'Azzurro')
    f.profilo(-w/2,w/2,[(0.,z0),(.05,z0),(.05,z0+.1),(0.,z0+.1)],'Cotto')
    beccatelli(f,-w/2,w/2,h-.3,.28,.12,round(w/.34),'Cotto')
    f.profilo(-w/2-.1,w/2+.1,[(0.,h-.02),(.16,h-.02),(.16,h+.08),(0.,h+.08)],'Cotto')
    tetto(b,x,y,w,l,h+.08,.95,TEGOLE[3],.2)
    for i in range(5):
        comignolo(b,x-4.4+2.2*i,y+(.8 if i%2 else -.7),h+.5,.85)
    b.draw('Palazzo dei Mercanti',*C0,0.,TH)


diamanti()
portico()


def gonfaloni():
    """Long banners of the districts on the fronts for the days of the feast."""
    b = city_parts()
    colori = ('Giallo','Viola'),('Verde','Rosso'),('Azzurro','Bianco')
    def telo(f, u, z, w, h, c):
        a,e = colori[c%3]
        n = 6
        for i in range(n):                                    # panels, one colour in the other
            z0,z1 = z-h*i/n,z-h*(i+1)/n
            f.b.face([f.at(u-w/2,z1,.09),f.at(u,z1,.12),f.at(u,z0,.12),f.at(u-w/2,z0,.09)],a if i%2 else e)
            f.b.face([f.at(u,z1,.12),f.at(u+w/2,z1,.09),f.at(u+w/2,z0,.09),f.at(u,z0,.12)],e if i%2 else a)
        for s,m in ((-1,a),(1,e)):
            f.b.face([f.at(u+s*w/2,z-h,.09),f.at(u,z-h,.12),f.at(u+s*w/2,z-h-.22,.09)][::-s],m)
        f.b.tube(f.at(u-w/2-.06,z+.015,.1),f.at(u+w/2+.06,z+.015,.1),.022,'Oro',n=6)
    f = Muro(b,-38.+5.8,-24.,0.)
    for i in range(7):
        telo(f,-5.8+11.6/8*(i+1),2.86,.36,.92,i)
    f = Muro(b,27.2,-4.2,0.)
    for i in range(4):
        telo(f,-3.9+1.8*i,1.96,.34,.62,i)
    b.draw('Gonfaloni delle contrade',*C0,0.,TH)


gonfaloni()


# --- Trees and pots ------------------------------------------------------------------------

group('12  •  Alberi')
FOGLIE = '2f4a24','44682d','5f8438','7fa047','9db75a','c0ca74','355a34','4f7a48','ef7f1f','e05c86','f3a6bd','f7ecee','f7f3e4','e9c64a'
fronde,rami,linfa = Batch([foliage(f'Fronda {h}',h) for h in FOGLIE]),city_parts(),Random(1598)


def ciuffo(p, r, h, toni, n, foglia=1.):
    """Leaves round the end of a twig, the young ones on top."""
    for j in range(n):
        a,q = 2.4*j+linfa.uniform(-.4,.4),linfa.uniform(-.85,1.)
        fuori,lato = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        punta = p+fuori*r*sqrt(1-.8*q*q)+up*h*q
        base = p.lerp(punta,1.08-foglia)
        mezzo,t = base.lerp(punta,.52)+up*.1*h*foglia,lato*r*foglia*linfa.uniform(.2,.33)
        fronde.face([base,mezzo-t,punta,mezzo+t],linfa.choice(toni[1:] if q > .15 else toni[:2]))
        for _ in range(3):
            c = p.lerp(punta,linfa.uniform(.35,1.05))
            k = c+(fuori*.3+lato*linfa.choice((-.42,.42))+up*linfa.uniform(-.3,.24))*r*foglia
            w,m = (k-c).cross(up).normalized()*r*foglia*linfa.uniform(.1,.17),c.lerp(k,.6)+up*.05*r*foglia
            fronde.face([c,m-w,k,m+w],linfa.choice(toni[1:] if q > -.1 else toni[:2]))


def tiglio(x, d, h, z=0., largo=1., toni=(1,2,3,4), ciuffi=60, n=12):
    span = TreeSpan(x,d,z,fronde,rami)
    rami.tube((x,d,z-.05),(x,d,z+.45*h),.026*h,'Corteccia',.015*h,6)
    for j in range(ciuffi):
        t,a = (j+.5)/ciuffi,2.4*j+linfa.uniform(-.2,.2)
        w = largo*h*.29*sin(pi*(.22+.72*t))*(1. if j%3 else .45)
        c = x+w*cos(a),d+w*sin(a),z+h*(.32+.56*t)
        if j%2 == 0:
            rami.tube((x,d,z+.36*h),c,.01*h,'Corteccia',.004*h,4)
        k = h*linfa.uniform(.15,.19)*(20/ciuffi)**.36
        ciuffo(xyz(*c),k*largo,k,toni,n)
    span.finish()


def vaso(b, x, d, r=.2, h=.3, z=0., m='Vaso'):
    lathe(b,x,d,[(z,.68*r),(z+.06*h,.74*r),(z+.72*h,.96*r),(z+.74*h,1.12*r),(z+.98*h,1.14*r),(z+h,1.02*r),(z+.9*h,.9*r)],m,12)
    lathe(b,x,d,[(z+.86*h,.93*r),(z+.9*h,.5*r),(z+.91*h,.01)],'Terra',12)


def arancio(b, x, d, z=0., h=1.05, r=.2):
    """An orange tree in a terracotta pot."""
    vaso(b,x,d,r,1.45*r,z)
    span,z = TreeSpan(x,d,z,fronde,rami),z+1.2*r
    rami.tube((x,d,z),(x,d,z+.45*h),.024,'Corteccia',.017,5)
    for j in range(8):
        a,q = 2.4*j,(j+.5)/8*1.7-.8
        w = .19*h*sqrt(1-min(.96,q*q))
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.66+.2*q)),.15*h,.13*h,(6,1,2,7),6)
    for j in range(9):
        a,q = 2.4*j+.5,linfa.uniform(-.8,.7)
        w = .31*h*sqrt(1-q*q)
        c,e = xyz(x+w*cos(a),d+w*sin(a),z+h*(.66+.3*q)),xyz(.034,0,0)
        fronde.face([c-e,c-up*.034,c+e,c+up*.034],8)
    span.finish()


def oleandro(b, x, d, z=0., h=.95, r=.2, fiore=9):
    vaso(b,x,d,r,1.45*r,z)
    span,z = TreeSpan(x,d,z,fronde,rami),z+1.15*r
    for j in range(11):
        a,t = 2.4*j,sqrt((j+.5)/11)
        c = x+.32*h*t*cos(a),d+.32*h*t*sin(a),z+h*(.86-.34*t*t)
        rami.tube((x,d,z),c,.013,'Corteccia',.007,3)
        ciuffo(xyz(*c),.14*h,.16*h,(6,7,1,7),5)
        for k in range(4):
            p = xyz(*c)+xyz(linfa.uniform(-.08,.08),linfa.uniform(-.09,.03),0)*h+up*linfa.uniform(.03,.17)*h
            e,q = xyz(.036,0,0),up*.036
            fronde.face([p-e,p-q,p+e,p+q],fiore if k else 10)
    span.finish()


# --- People --------------------------------------------------------------------------------

group('13  •  Palio')
pelli = 'e2b08c','c98f6a','d8a07c','b97f5c','ecc3a2'
chiome = '2e211b','5a3a26','8a623c','3b2a20','b98d52','d8d4cc','241d1b'
gente = Random(1259)
FARSETTO = (.72,.235),(.93,.155),(1.08,.165),(1.28,.2),(1.43,.15),(1.5,.065)
CAMICIA = (.84,.17),(1.04,.17),(1.3,.195),(1.44,.14),(1.5,.065)
VESTE = (.02,.4),(.3,.34),(.7,.23),(.97,.135),(1.24,.175),(1.42,.135),(1.5,.06)
ROBA = (.34,.3),(.7,.25),(.96,.19),(1.28,.215),(1.44,.16),(1.51,.07)


def persona(p, x, d, a=0., h=1., z=0., busto='Rosso', sagoma=CAMICIA, gambe=('Blu','Blu'), mani=((-.27,-.05,.86),(.27,-.05,.86)), maniche=None, sbuffo=None,
            testa=None, capo='Rosso', seduto=0., passo=0., sella=False, n=7):
    """Somebody 1.75 m tall before scaling, who looks to -v. mani are the places of the hands, seduto the height of the seat."""
    q = Assi(p,x,d,z,a,h/1.75)
    giu = seduto-.88 if seduto else 0.
    if sella:                                                 # astride
        for s,m in zip((-1,1),gambe):
            q.tube((s*.08,.0,seduto+.04),(s*.33,-.24,seduto-.3),.095,m,.07,5)
            q.tube((s*.33,-.24,seduto-.3),(s*.32,-.1,seduto-.72),.068,m,.055,5)
            q.block(s*.32,-.16,seduto-.75,.1,.25,.07,'Bruno')
    elif seduto:
        for s,m in zip((-1,1),gambe):
            q.tube((s*.09,.02,seduto+.02),(s*.12,-.42,seduto+.03),.085,m,.075,5)
            q.tube((s*.12,-.42,seduto+.03),(s*.12,-.4,max(.05,seduto-.44)),.07,m,.055,5)
            q.block(s*.12,-.45,max(.05,seduto-.44),.1,.24,.08,'Bruno')
    elif sagoma[0][0] > .1:
        for s,m in zip((-1,1),gambe):
            q.tube((s*.11,-s*passo,.05),(s*.085,0.,.9),.062,m,.09,5)
            q.block(s*.11,-s*passo-.05,.035,.1,.25,.07,'Bruno')
    vs = [[(1.12*r*cos(tau*i/n),.78*r*sin(tau*i/n),w+giu) for i in range(n)] for w,r in sagoma]
    rings(q,vs,busto)
    maniche = maniche or busto
    for s,(u,v,w) in zip((-1,1),mani):
        spalla,gomito = (s*.195,0.,1.38+giu),(.5*(s*.2+u)+s*.08,.5*v+.03,.5*(1.38+giu+w)-.05)
        q.tube(spalla,gomito,.058,maniche,.05,5)
        q.tube(gomito,(u,v,w),.048,maniche,.034,4)
        q.block(u,v,w,.065,.065,.075,'Pelle')
        if sbuffo:
            lathe(q,s*.21,0.,[(1.22+giu,.05),(1.29+giu,.1),(1.38+giu,.1),(1.45+giu,.04)],sbuffo,6)
    w = giu
    pelle,chioma = gente.choice(pelli),gente.choice(chiome)
    lathe(q,0.,0.,[(w+1.48,.05),(w+1.55,.085),(w+1.64,.1),(w+1.72,.088),(w+1.77,.04)],pelle,7)
    if testa != 'velo':
        lathe(q,0.,.025,[(w+1.58,.095),(w+1.66,.112),(w+1.74,.1),(w+1.8,.045)],chioma,7)
    if testa == 'tocco':                                      # a beret with a feather
        lathe(q,.02,.02,[(w+1.7,.115),(w+1.73,.175),(w+1.79,.165),(w+1.82,.03)],capo,8)
        q.tube((.1,.02,w+1.78),(.2,.16,w+1.98),.012,'Bianco',.03,3)
    elif testa == 'cappello':
        lathe(q,0.,0.,[(w+1.7,.21),(w+1.715,.21),(w+1.72,.115),(w+1.83,.1),(w+1.84,.02)],capo,8)
    elif testa == 'elmo':
        lathe(q,0.,0.,[(w+1.64,.13),(w+1.68,.135),(w+1.76,.115),(w+1.83,.03)],'Ottone',8)
    elif testa == 'velo':
        lathe(q,0.,.035,[(w+1.3,.17),(w+1.5,.13),(w+1.64,.115),(w+1.74,.105),(w+1.81,.04)],capo,7)
    elif testa == 'crocchia':
        lathe(q,0.,.1,[(w+1.66,.02),(w+1.7,.06),(w+1.76,.055),(w+1.79,.02)],chioma,6)
    return q


surface('Pelle','d9a37e',.6)
for nome,tono in {'Viola chiaro': '9a6cc0', 'Bordeaux': '7d2338', 'Verde scuro': '26593a', 'Rosa': 'd98a9c', 'Grigio': '8b8f96', 'Celeste': '9cc4e4', 'Arancio': 'e07f2c', 'Crema': 'eee0c4', 'Turchese': '3c9c9a', 'Senape': 'c99a35'}.items():
    surface(nome,tono,.6)
CONTRADE = dict(gialla=('Giallo','Viola'),verde=('Verde','Rosso'),blu=('Azzurro','Bianco'))
svolazzo = [0]


def bandiera(x, d, z, alta, lunga, colori, disegno, verso=1., fase=0., giro=0., n=8):
    """A large flag as an object of its own. It sways away from its first corner, which sits on the pole."""
    vs,fs,ids = [],[],[]
    for j in range(n+1):
        for i in range(n+1):
            u,v = i/n,j/n
            onda = .11*u*sin(tau*(1.05*u+.22*v+fase))
            w = lunga*(u-.13*u*u)
            X,D = verso*w*cos(giro)-onda*sin(giro),verso*w*sin(giro)+onda*cos(giro)
            vs.append(xyz(x+X,d+D,z-alta*v-.3*lunga*u**1.7+.05*u*sin(tau*(1.3*u+fase))))
    def tinta(u, v):
        a,e = abs(u-.5),abs(v-.5)
        return {'quarti': (u < .5) != (v < .5),'scacchi': (int(4*u)+int(4*v))%2,'bande': int(4*(u+v))%2,'losanga': a+e < .375,'bordo': max(a,e) > .375,
                'croce': min(a,e) < .125,'fasce': int(4*v)%2,'raggi': (int(4*u)+int(4*v))%2 if a+e > .375 else a+e < .25}[disegno]
    for j in range(n):
        for i in range(n):
            k,m = j*(n+1)+i,n+1
            u,v = (i+.5)/n,(j+.5)/n
            if (u < .5) == (v < .5) or disegno == 'bande':
                due = (k,k+m,k+1),(k+1,k+m,k+m+1)
                centri = (u-.17/n,v-.17/n),(u+.17/n,v+.17/n)
            else:
                due = (k,k+m,k+m+1),(k,k+m+1,k+1)
                centri = (u-.17/n,v+.17/n),(u+.17/n,v-.17/n)
            for f,c in zip(due,centri):
                fs.append(f)
                ids.append(int(tinta(*c)))
    svolazzo[0] += 1
    ob = mesh(f'Bandiera {svolazzo[0]:02d}',vs,fs,list(colori),True,ids)
    ob['breeze'] = 1.
    return ob


def alfiere(p, x, d, a, colori, disegno, verso=1., h=1.12):
    """A flag-bearer in the colours of his district."""
    c,e = colori
    q = persona(p,x,d,a,h,busto=c,sagoma=FARSETTO,gambe=(c,e),maniche=e,sbuffo=c,testa='tocco',capo=e,mani=((-.1,-.3,1.02),(.1,-.28,1.36)),passo=gente.uniform(-.06,.06))
    piede_,cima = q.punto(-.03,-.31,.42),q.punto(.03,-.29,4.12)
    p.tube(piede_,cima,.017,'Bianco',.013,5)
    lathe(p,cima[0],cima[1],[(cima[2]-.01,.02),(cima[2]+.04,.034),(cima[2]+.1,.004)],'Oro',6)
    bandiera(cima[0],cima[1],cima[2]-.03,1.42,1.5,colori,disegno,verso,gente.random(),gente.uniform(-.25,.25))


def tamburino(p, x, d, a, colori, h=1.1):
    c,e = colori
    q = persona(p,x,d,a,h,busto=c,sagoma=FARSETTO,gambe=(e,c),maniche=e,sbuffo=c,testa='tocco',capo=c,mani=((-.2,-.42,1.02),(.2,-.42,1.06)),passo=.08)
    f = Assi(q,.02,-.44,.56,0.)
    lathe(f,0.,0.,[(0.,.19),(.03,.2),(.06,.2),(.07,.185),(.29,.185),(.3,.2),(.33,.2),(.36,.19)],e,12)
    lathe(f,0.,0.,[(.355,.186),(.365,.0)],'Crema',12)
    for i in range(6):
        t = tau*i/6
        f.tube((.188*cos(t),.188*sin(t),.05),(.188*cos(t+.5),.188*sin(t+.5),.31),.008,c,n=3)
    for s in (-1,1):
        q.tube((s*.2,-.42,1.05),(s*.05,-.56,.96),.011,'Legno chiaro',n=4)


def trombettiere(p, x, d, a, colori, h=1.12):
    c,e = colori
    q = persona(p,x,d,a,h,busto=e,sagoma=FARSETTO,gambe=(c,e),maniche=c,sbuffo=e,testa='tocco',capo=c,mani=((-.06,-.36,1.56),(.08,-.2,1.5)),passo=.05)
    q.tube((0.,-.12,1.58),(0.,-1.12,1.78),.016,'Ottone',.022,6)
    q.tube((0.,-1.12,1.78),(0.,-1.3,1.815),.024,'Ottone',.085,8)
    for i in range(4):                                        # the banner under the tube
        for j in range(4):
            u0,u1,z0,z1 = -.3-.18*i,-.48-.18*i,-.17*j,-.17*(j+1)
            w = lambda u,z:(.03*sin(9*u+4*z),u,1.6+.2*(-u-.12)+z)
            q.face([w(u0,z0),w(u1,z0),w(u1,z1),w(u0,z1)],c if (i+j)%2 else e)


def bicicletta(p, x, d, a, tono, z=0., k=.56, lato=.1, cesto=None, chi=None):
    """A town bicycle that rolls towards +u. lato leans it, chi is who rides it."""
    q = Assi(p,x,d,z,a,k)
    P = lambda u,v,w:(u,v+lato*w,w)
    for c in (-.54,.54):
        t = [(c+.33*cos(tau*i/14),.34+.33*sin(tau*i/14)) for i in range(15)]
        for (u,w),(e,g) in zip(t,t[1:]):
            q.tube(P(u,0.,w),P(e,0.,g),.03,'Nero',n=4)
        for i in range(5):
            q.tube(P(c+.32*cos(pi*i/5),0.,.34+.32*sin(pi*i/5)),P(c-.32*cos(pi*i/5),0.,.34-.32*sin(pi*i/5)),.006,'Grigio',n=3)
        m = [(c+.375*cos(w),.34+.375*sin(w)) for w in ((.5,1.1,1.7,2.3,2.9) if c < 0 else (.5,1.1,1.7,2.3))]
        for (u,w),(e,g) in zip(m,m[1:]):
            q.face([P(u,-.04,w),P(u,.04,w),P(e,.04,g),P(e,-.04,g)],tono)
    for (u,w),(e,g),r in (((.54,.34),(.4,.95),.02),((.42,.84),(-.06,.3),.024),((.43,.72),(-.1,.24),.02),((-.06,.3),(-.22,.92),.022),((-.54,.34),(-.06,.3),.016),((-.54,.34),(-.18,.74),.014),((.4,.95),(.37,1.08),.018)):
        q.tube(P(u,0.,w),P(e,0.,g),r,tono,n=4)
    q.tube(P(.36,-.27,1.09),P(.36,.27,1.09),.018,'Ferro',n=4)
    q.block(-.24,lato*.96,.96,.25,.14,.06,'Bruno')
    q.block(-.56,lato*.73,.73,.34,.12,.02,'Ferro')
    if cesto:
        q.block(.58,lato*.92,.92,.3,.34,.22,'Paglia')
        q.block(.58,lato*1.04,1.045,.26,.3,.07,cesto)
    if chi:
        busto,gambe,testa,capo = chi
        g = persona(q,-.2,0.,pi/2,1.75,.16,busto=busto,gambe=(gambe,gambe),mani=((-.24,-.5,1.0),(.24,-.5,1.0)),testa=testa,capo=capo,seduto=.88)
        if testa in ('crocchia','velo'):                      # a skirt over the knees
            rings(g,[[(r*1.1*cos(tau*i/8),-.16+r*1.5*sin(tau*i/8),w) for i in range(8)] for w,r in ((.52,.24),(.72,.23),(.98,.16))],gambe)


def cavallo(p, x, d, a, k=.6, z=0., manto='Bianco', drappo=('Rosso','Oro'), cavaliere=None):
    """A horse at a walk towards -v, in a long cloth with scalloped edges."""
    q = Assi(p,x,d,z,a,k)
    rings(q,[[(rx*cos(tau*i/10),v,c+rz*sin(tau*i/10)) for i in range(10)] for v,c,rx,rz in
             ((.88,1.24,.03,.05),(.8,1.21,.18,.21),(.58,1.2,.27,.3),(.25,1.14,.27,.31),(-.15,1.1,.26,.31),(-.5,1.14,.25,.32),(-.72,1.2,.17,.25),(-.82,1.24,.04,.08))],manto)
    q.tube((0.,-.52,1.27),(0.,-.98,1.93),.2,manto,.115,8)
    q.tube((0.,-.92,1.98),(0.,-1.44,1.6),.125,manto,.068,7)
    for s in (-1,1):
        q.tube((s*.06,-.93,2.05),(s*.075,-.93,2.2),.035,manto,.006,4)
    q.tube((0.,-.4,1.52),(0.,-.88,2.1),.055,'Crema',.035,5)
    for s,(v,w,o,g) in ((-1,(-.58,-.66,-.58,0.)),(1,(-.6,-1.,-.86,.3)),(-1,(.62,.46,.6,0.)),(1,(.62,.6,.86,.04))):
        q.tube((s*.15,v,1.02),(s*.15,w,.56+.5*g),.095,manto,.055,6)
        q.tube((s*.15,w,.56+.5*g),(s*.15,o,.08+g),.05,manto,.04,6)
        q.tube((s*.15,o,.08+g),(s*.15,o-.03,g),.055,'Bruno',.065,6)
    q.tube((0.,.84,1.32),(0.,1.03,.55),.05,'Crema',.1,6)
    c,e = drappo
    n = 8
    for i in range(n):
        u,w = .8-1.42*i/n,.8-1.42*(i+1)/n
        for s in (-1,1):
            q.add([(0.,u,1.5),(0.,w,1.5),(s*.3,w,1.24),(s*.3,u,1.24),(s*.36,w,.74),(s*.36,u,.74),(s*.36,(u+w)/2,.6)],
                  [(0,1,2,3)[::s],(3,2,4,5)[::s],(5,4,6)[::s]],c if i%2 else e)
    q.block(0.,-.02,1.53,.34,.5,.07,'Bruno')
    if cavaliere:
        cavaliere(q)
    return q


# --- Boats and the life on the moat --------------------------------------------------------

def scafo(q, L, b, h, fuori, dentro, banchi=(), punta=1., n=12):
    """An open wooden hull along u with its bow at +u. The water line lies at w = 0."""
    def bordo(t):
        w = b/2*max(.0,1-abs(2*t-.86)**2.6/(1.14 if t > .43 else .86)**2.6*(1. if t > .43 else .5))**.62
        return L*(t-.5),max(.012,w),h*(1+.55*(2*t-.9)**2)
    righe = [bordo(i/n) for i in range(n+1)]
    for (u,w,z),(e,g,y) in zip(righe,righe[1:]):
        for s in (-1,1):
            q.face([(u,s*.72*w,-.08),(e,s*.72*g,-.08),(e,s*.93*g,.45*y),(u,s*.93*w,.45*z)][::-s],'Verde scuro')
            q.face([(u,s*.93*w,.45*z),(e,s*.93*g,.45*y),(e,s*g,y),(u,s*w,z)][::-s],fuori)
            q.face([(u,s*.9*w,z-.01),(e,s*.9*g,y-.01),(e,s*.66*g,.03),(u,s*.66*w,.03)][::-s],dentro)
            q.face([(u,s*w,z),(e,s*g,y),(e,s*.88*g,y),(u,s*.88*w,z)][::-s],'Legno chiaro')
        q.face([(u,-.66*w,.03),(e,-.66*g,.03),(e,.66*g,.03),(u,.66*w,.03)],dentro)
    u,w,z = righe[0]
    q.face([(u,-.72*w,-.08),(u,.72*w,-.08),(u,w,z),(u,-w,z)][::-1],fuori)
    q.face([(u+.01,-.66*w,.03),(u+.01,.66*w,.03),(u+.01,.9*w,z),(u+.01,-.9*w,z)],dentro)
    for t in banchi:
        u,w,z = bordo(t)
        q.block(u,0.,.62*z,.16,1.72*w,.03,'Legno chiaro')


def barca(p, x, d, a, k=1.):
    """A rowing boat with somebody at the oars and a lady in the stern."""
    q = Assi(p,x,d,ACQUA,a,k)
    scafo(q,2.7,.82,.27,'Legno','Legno chiaro',(.2,.47,.76))
    persona(q,-.12,0.,pi/2*3,.8,.0,busto='Bianco',gambe=('Bruno','Bruno'),mani=((-.24,-.52,1.08),(.24,-.52,1.08)),testa='cappello',capo='Paglia',seduto=.42)
    persona(q,-.86,0.,pi/2,.76,.0,busto='Rosa',gambe=('Crema','Crema'),mani=((-.1,-.4,.8),(.2,-.3,1.2)),testa='cappello',capo='Paglia',seduto=.42)
    for s in (-1,1):                                          # the oars rest in the water
        q.tube((-.36,s*.1,.5),(.12,s*1.32,-.06),.016,'Legno chiaro',n=5)
        q.face([(.02,s*1.1,.05),(.12,s*1.04,.05),(.25,s*1.42,-.05),(.15,s*1.48,-.05)],'Legno chiaro')


def barca_piatta(p, x, d, a, k=1.):
    """The gardener of the moat in a flat boat, with the weeds that he has raked out."""
    q = Assi(p,x,d,ACQUA,a,k)
    L,w = 1.25,.36
    fondo,alto = [(-L+.25,-w),(L-.25,-w),(L-.25,w),(-L+.25,w)],[(-L,-w),(L,-w),(L,w),(-L,w)]
    rings(q,[[(u,v,-.08) for u,v in fondo],[(u,v,.2) for u,v in alto]],'Legno scuro',False)
    rings(q,[[(.97*u,.9*v,.2) for u,v in alto],[(.97*u,.88*v,.04) for u,v in fondo]],'Legno',False)
    q.face([(.97*u,.88*v,.04) for u,v in fondo],'Legno')
    for (u,v),(e,g) in zip(alto,alto[1:]+alto[:1]):
        q.face([(u,v,.2),(e,g,.2),(.97*e,.9*g,.2),(.97*u,.9*v,.2)],'Legno chiaro')
    r = Random(4)
    for i in range(26):
        u,v = -.5+r.uniform(-.42,.42),r.uniform(-.24,.24)
        lathe(q,u,v,[(.04,.12),(.2+r.uniform(0,.12),.09),(.32+r.uniform(0,.1),.02)],r.choice(('4f7a38','6f9a44','3d6430','8aa64c')),5,r.random())
    persona(q,.42,.02,pi/2+2.6,.86,.04,busto='Verde scuro',gambe=('Paglia','Paglia'),mani=((-.22,-.42,1.2),(.16,-.36,.98)),testa='cappello',capo='Paglia')
    q.tube((.12,-.02,1.),(1.42,-1.1,-.05),.014,'Legno chiaro',n=5)
    q.tube((1.34,-1.2,-.03),(1.5,-1.,-.03),.014,'Ferro',n=4)


def anatra(p, x, d, a, k=.2, maschio=True):
    q = Assi(p,x,d,ACQUA,a,k)
    m,capo = ('Grigio','Verde scuro') if maschio else ('Senape','Bruno')
    rings(q,[[(rx*cos(tau*i/7),v,c+rz*sin(tau*i/7)) for i in range(7)] for v,c,rx,rz in ((.62,.3,.03,.04),(.4,.18,.19,.15),(0.,.16,.27,.2),(-.34,.17,.19,.17),(-.48,.2,.04,.06))],m)
    q.tube((0.,-.34,.2),(0.,-.42,.52),.09,'Bianco' if maschio else capo,.075,6)
    lathe(q,0.,-.45,[(.44,.05),(.52,.115),(.62,.1),(.68,.03)],capo,6)
    q.tube((0.,-.53,.55),(0.,-.74,.52),.05,'Arancio',.03,4)


ninfea = Random(77)


def ninfee(p, x, d, r, n, fiori=3):
    """Leaves of water lilies in a loose patch, each a little apart from the next."""
    posti = []
    for i in range(40*n):
        a,q = ninfea.uniform(0,tau),r*sqrt(ninfea.random())
        u,v,g = x+1.25*q*cos(a),d+q*sin(a),ninfea.uniform(.09,.17)
        if all(hypot(u-e,v-w) > .9*(g+o) for e,w,o in posti):
            posti.append((u,v,g))
        if len(posti) == n:
            break
    for i,(u,v,g) in enumerate(posti):
        a = ninfea.uniform(0,tau)
        p.face([(u+.25*g*cos(a),v+.25*g*sin(a),ACQUA+.018)]+[(u+g*cos(a+.3+5.7*j/8),v+g*sin(a+.3+5.7*j/8),ACQUA+.016+.012*(j%2)) for j in range(9)],ninfea.choice(('5f8a3e','74a04a','4c7434','8bb056')))
        if i < fiori:
            tono = ninfea.choice(('Bianco','Rosa','Bianco'))
            for t,h in ((.0,.05),(.5,.075)):
                p.add([(u+(.075-.03*t)*cos(tau*(j+t)/6),v+(.075-.03*t)*sin(tau*(j+t)/6),ACQUA+h) for j in range(6)]+[(u,v,ACQUA+.02)],[(j,(j+1)%6,6) for j in range(6)],tono)
            lathe(p,u,v,[(ACQUA+.03,.02),(ACQUA+.075,.018)],'Giallo',5)


# --- The terrace, the stall and the lanterns -------------------------------------------------

def ombrellone(p, x, d, m, z=0., h=1.42, r=.98):
    p.vertical(x,d,z,z+h+.06,.02,'Legno chiaro',.016,6)
    p.vertical(x,d,z,z+.06,.2,'Ferro',.18,8)
    n = 8
    giro = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n)) for i in range(n)]
    for i in range(n):
        (a,b),(c,e) = giro[i],giro[(i+1)%n]
        p.face([(a,b,z+h-.3),(c,e,z+h-.3),(x,d,z+h)],m)
        p.face([(a,b,z+h-.42),(c,e,z+h-.42),(c,e,z+h-.3),(a,b,z+h-.3)],'Bianco' if m != 'Bianco' else 'Crema')


def seggiola(p, x, d, a, z=0., m='Paglia'):
    q = Assi(p,x,d,z,a)
    q.block(0.,0.,.27,.27,.26,.025,m)
    for s in (-1,1):
        q.tube((s*.115,.11,0.),(s*.115,.13,.56),.013,'Legno',n=4)
        q.tube((s*.115,-.11,0.),(s*.115,-.11,.27),.013,'Legno',n=4)
    for w in (.4,.5):
        q.block(0.,.125,w,.24,.02,.06,m)


def tavolino(p, x, d, a=0., posti=3, ospiti=2, z=0.):
    p.vertical(x,d,z,z+.42,.018,'Ferro',.018,5)
    lathe(p,x,d,[(z,.13),(z+.025,.12)],'Ferro',8)
    lathe(p,x,d,[(z+.42,.27),(z+.445,.27)],'Bianco',12)
    for i in range(posti):
        t = a+tau*i/posti
        u,v = x+.46*cos(t),d+.46*sin(t)
        giro = t-pi/2
        seggiola(p,u,v,giro+0.,z)
        if i < ospiti:
            donna = gente.random() < .5
            persona(p,u,v,giro,.93,z,busto=gente.choice(TINTE),gambe=(gente.choice(('Blu','Bruno','Grigio','Crema')),)*2,mani=((-.14,-.42,1.02),(.16,-.36,.95)),testa='cappello' if gente.random() < .3 else None,capo='Paglia',seduto=.52)
        e = x+.13*cos(t+.4),d+.13*sin(t+.4)
        p.vertical(*e,z+.445,z+.52,.018,gente.choice(('amber','Rosso','Arancio','cool')),.024,6)


TINTE = 'Rosso','Bianco','Celeste','Senape','Verde scuro','Rosa','Turchese','Crema','Arancio','Azzurro','Bordeaux','Grigio'


def passante(p, x, d, a=None, h=.96, z=0., **altro):
    """Somebody of today."""
    a = gente.uniform(0,tau) if a is None else a
    if gente.random() < .42 and 'gambe' not in altro:
        g = gente.choice(('Bordeaux','Blu','Rosa','Senape','Turchese','Crema','Celeste'))
        q = persona(p,x,d,a,h*.95,z,busto=gente.choice(TINTE),testa=gente.choice((None,'crocchia','cappello',None)),capo='Paglia',passo=.08,**altro)
        rings(q,[[(1.1*r*cos(tau*i/8),.85*r*sin(tau*i/8),w) for i in range(8)] for w,r in ((.44,.26),(.7,.22),(.98,.165))],g)
        return q
    g = gente.choice(('Blu','Bruno','Grigio','Crema','Nero'))
    return persona(p,x,d,a,h*gente.uniform(.96,1.05),z,**dict(dict(busto=gente.choice(TINTE),gambe=(g,g),testa=gente.choice((None,None,'cappello')),capo=gente.choice(('Paglia','Bianco','Blu')),passo=gente.uniform(.05,.16)),**altro))


def zucca(p, x, d, z, r, m='Arancio', lunga=1.):
    n = 14
    righe = [(z,.35),(z+.25*r*lunga,.86),(z+.65*r*lunga,1.),(z+1.1*r*lunga,.84),(z+1.3*r*lunga,.3)]
    rings(p,[[(x+r*k*(1. if i%2 else .87)*cos(tau*i/n),d+r*k*(1. if i%2 else .87)*sin(tau*i/n),w) for i in range(n)] for w,k in righe],m)
    p.tube((x,d,z+1.28*r*lunga),(x+.2*r,d,z+1.7*r*lunga),.1*r,'Verde scuro',.06*r,5)


def banco(p, x, d, a):
    """A stall with pumpkins and the crossed loaves of the town."""
    q,r = Assi(p,x,d,0.,a),Random(12)
    q.block(0.,0.,.46,2.3,.8,.05,'Legno chiaro')
    q.face([(-1.15,-.406,.05),(1.15,-.406,.05),(1.15,-.406,.44),(-1.15,-.406,.44)],'Verde scuro')
    q.face([(-1.15,.4,.05),(-1.15,-.4,.05),(-1.15,-.4,.44),(-1.15,.4,.44)],'Verde scuro')
    for i in (-1,1):
        for v,h in ((-.52,1.28),(.5,1.55)):
            q.tube((i*1.17,v,0.),(i*1.17,v,h),.022,'Legno',n=5)
    n = 12
    for i in range(n):
        u,e = -1.25+2.5*i/n,-1.25+2.5*(i+1)/n
        m = ('Rosso','Crema')[i%2]
        q.face([(u,-.72,1.25),(e,-.72,1.25),(e,.58,1.58),(u,.58,1.58)],m)
        q.face([(u,-.725,1.1),(e,-.725,1.1),(e,-.72,1.25),(u,-.72,1.25)],m)
    for i in range(4):                                        # bread in flat baskets
        u,v = .12+.36*(i%3),-.18+.34*(i//3)
        q.block(u+.12,v,.52,.31,.28,.07,'Paglia')
        for j in range(3):
            for s in (-1,1):
                c = u+.03+.09*j
                q.tube((c-.045,v-.08*s,.565),(c+.045,v+.08*s,.585),.02,'Senape',.012,5)
    for u,v,k,m,l in ((-.95,-.2,.17,'Arancio',.9),(-.6,-.22,.15,'Verde scuro',.8),(-.28,-.2,.13,'Arancio',1.),(-.8,.14,.16,'Senape',.8),(-.42,.14,.15,'Arancio',.9)):
        zucca(q,u,v,.485,k,m,l)
    for u,v,k,m,l in ((-1.5,-.5,.25,'Arancio',.85),(-1.78,-.12,.21,'Senape',.8),(-1.42,-.02,.2,'Verde scuro',.8),(1.5,-.62,.22,'Arancio',.85),(-1.6,-.95,.17,'Arancio',.9)):
        zucca(q,u,v,.0,k,m,l)
    persona(q,-.3,.72,0.,1.,busto='Bianco',gambe=('Blu','Blu'),mani=((-.3,-.42,1.),(.28,-.4,1.)),testa='tocco',capo='Rosso')
    persona(q,.7,.74,0.,.96,busto='Celeste',gambe=('Crema','Crema'),mani=((-.3,-.42,1.),(.28,-.4,1.12)),testa='velo',capo='Bianco')


def luce(nome, x, d, z, watt, raggio=.1, tono='ffc27c', verso=None):
    """A lamp from dusk till dawn, or a floodlight if it looks at something. The water shows no white blot of it."""
    ob = lamp(nome,xyz(x,d,z),watt,raggio,tono,verso and xyz(*verso))
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',watt*notte[phase],frame)


def lampione(b, x, d, h=2.25, z=0., watt=0., bracci=1):
    lathe(b,x,d,[(z,.12),(z+.1,.11),(z+.16,.06),(z+.4,.045),(z+.44,.06),(z+.48,.035),(z+h-.3,.026),(z+h-.27,.05)],'Ferro',8)
    lathe(b,x,d,[(z+h-.27,.055),(z+h-.05,.095)],'Lanterna',6)
    lathe(b,x,d,[(z+h-.05,.115),(z+h+.03,.05),(z+h+.09,.008)],'Ferro',6)
    if watt:
        luce('Lampione',x,d-.02,z+h-.4*min(1.,h),watt,.1)


# --- The feast on the square ---------------------------------------------------------------

LUNGO,FUORI = (cos(TH),sin(TH)),(sin(TH),-cos(TH))            # along the western bank, and from it into the square


def corteo():
    p = city_parts()
    for nome,x,d,disegni,giro in (('gialla',-5.1,-34.4,('quarti','losanga','bande','scacchi'),.15),('verde',-.2,-41.2,('croce','quarti','raggi','bande'),.05),('blu',3.9,-31.7,('bande','bordo','quarti','losanga'),-.1)):
        colori = CONTRADE[nome]
        for j in range(2):
            for i in range(4):
                u = (i-1.5)*1.9+.95*j-.5
                alfiere(p,x+u*LUNGO[0]+2.*j*FUORI[0],d+u*LUNGO[1]+2.*j*FUORI[1],giro+gente.uniform(-.2,.2),colori if (i+j)%2 == 0 else colori[::-1],disegni[(i+2*j)%4],h=gente.uniform(1.08,1.16))
    for i in range(6):                                        # the drums, two for each district
        c = list(CONTRADE.values())[i//2]
        tamburino(p,-6.2+1.15*i,-47.8+.42*i,.12+gente.uniform(-.06,.06),c if i%2 else c[::-1])
    for i in range(5):
        trombettiere(p,2.9+1.06*i,-47.4+.5*i,.18+gente.uniform(-.05,.05),list(CONTRADE.values())[i%3])
    # The duke's court on its way from the bridge, and the white horse.
    drappo = gente.choice
    def signore(x, d, a, h, z=0.):
        persona(p,x,d,a,h,z,busto=drappo(('Bordeaux','Blu','Verde scuro','Viola','Senape')),sagoma=ROBA,gambe=(drappo(('Nero','Rosso','Bianco')),)*2,maniche=drappo(('Oro','Crema','Rosso')),sbuffo=drappo(('Oro','Bordeaux','Crema')),
                testa='tocco',capo=drappo(('Nero','Rosso','Bordeaux')),mani=((-.2,-.22,1.08),(.3,-.1,1.0)),passo=.08)
    def dama(x, d, a, h, z=0.):
        c = drappo(('Bordeaux','Verde scuro','Senape','Celeste','Rosa','Viola','Turchese'))
        q = persona(p,x,d,a,h,z,busto=c,sagoma=VESTE,maniche=drappo(('Oro','Crema','Bianco')),sbuffo=c,testa='velo',capo=drappo(('Bianco','Crema','Oro')),mani=((-.12,-.24,1.02),(.14,-.24,1.02)))
        rings(q,[[(1.13*r*cos(tau*i/7),.79*r*sin(tau*i/7),w) for i in range(7)] for w,r in ((.03,.405),(.12,.388))],'Oro',False)
        q.face([(-.09,-.29,.1),(.09,-.29,.1),(.05,-.135,.95),(-.05,-.135,.95)],'Oro')
    for x,d,a in ((-9.9,-45.2,.5),(-10.6,-42.2,.6),(8.4,-44.6,-.5),(9.6,-46.3,-.35)):
        signore(x,d,a,1.05)
        dama(x+.72*cos(a),d+.72*sin(a),a+.15,1.0)
    def nobile(q):
        persona(q,0.,-.02,0.,1.75,0.,busto='Bordeaux',sagoma=FARSETTO,gambe=('Oro','Bordeaux'),maniche='Oro',sbuffo='Bordeaux',testa='tocco',capo='Bordeaux',mani=((-.08,-.42,1.86),(.12,-.4,1.88)),seduto=1.55,sella=True)
    cavallo(p,-7.7,-41.3,.95,.62,drappo=('Bordeaux','Oro'),cavaliere=nobile)
    persona(p,-6.4,-41.7,.8,1.02,busto='Oro',sagoma=FARSETTO,gambe=('Bordeaux','Oro'),testa='tocco',capo='Bordeaux',mani=((-.3,.05,1.35),(.28,-.1,.9)),passo=.1)
    for i,t in enumerate((-13.6,-15.3,-17.4,-19.1,-21.,-22.9)):
        x,d = griglia(VIA+(-.3 if i%2 else .3),t)
        (dama if i%2 else signore)(x,d,TH+gente.uniform(-.2,.2),.74+.02*i,gobba(t))
    for s in (-.72,.72):                                      # two guards at the gate
        x,d = griglia(VIA+s,PORTA-1.4)
        q = persona(p,x,d,TH,.7,.01,busto='Rosso',sagoma=FARSETTO,gambe=('Rosso','Bianco'),maniche='Bianco',sbuffo='Rosso',testa='elmo',mani=((-.34,-.16,1.12),(.2,-.1,.95)))
        q.tube((-.36,-.18,0.),(-.36,-.18,2.5),.02,'Legno',n=4)
        q.face([(-.36,-.18,2.75),(-.24,-.18,2.45),(-.36,-.18,2.2),(-.42,-.18,2.45)],'Grigio')
    p.draw('Corteo del Palio',0,0,0)


corteo()


def spettatori():
    p = city_parts()
    # In front of us, with their backs to the viewer, in families and small groups.
    x = -15.6
    while x < 15.4:
        n,a = gente.choice((1,2,2,3,3,4)),pi+gente.uniform(-.35,.35)
        d = gente.choice((-51.6,-52.3,-56.2,-57.4))+gente.uniform(-.7,.7)
        for i in range(n):
            passante(p,x+.5*i,d+gente.uniform(-.28,.28),a+gente.uniform(-.3,.3),1.02 if i < 2 else gente.choice((.6,.72,1.)))
        x += .5*n+gente.uniform(.1,.9)-(1.1 if gente.random() < .3 else 0.)
    for x,d,a,n in ((-11.6,-49.6,2.6,3),(-7.6,-50.4,3.,2),(9.6,-50.6,3.5,3),(7.,-51.2,3.3,2),(-13.8,-43.4,1.8,2),(-8.9,-36.6,1.6,4),(-8.,-32.7,1.2,3),(-9.4,-29.6,1.,2),(-3.2,-29.4,.2,4),(.6,-28.,.3,3),(7.7,-37.6,-1.6,4),(8.9,-39.6,-1.3,3),(7.8,-34.6,-1.9,2),
                    (2.,-34.9,-.3,2),(-1.6,-35.6,.4,2),(-10.9,-38.4,1.5,2),(3.8,-27.2,.2,3),(-9.9,-34.2,1.4,3),(-6.6,-28.3,.6,3),(-.9,-26.9,.1,2),(8.4,-41.8,-1.5,3),(-4.4,-51.,3.1,3),(1.6,-50.8,3.2,4),(4.4,-51.6,3.,2),
                    (-10.2,-47.6,2.,2),(10.6,-48.6,-2.,2),(-1.4,-52.4,3.2,2),(12.,-52.4,3.4,3),(-15.6,-52.2,2.8,3)):
        for i in range(n):                                    # they stand round the ring and look at the flags
            e = i-(n-1)/2
            passante(p,x+.52*e*cos(a)+gente.uniform(-.1,.1),d+.52*e*sin(a)+gente.uniform(-.1,.1),a+gente.uniform(-.25,.25),.98 if i < 2 else gente.choice((.62,.74,.96)))
    # Along the parapet. Some watch the feast, some the castle.
    for s in (-17.6,-10.1,-9.6,-8.3,-3.5,-2.5,1.,2.,7.3,8.,8.7,10.6,11.4,12.6):
        x,d = griglia(s,-26.5-gente.uniform(0.,.7))
        passante(p,x,d,TH+gente.choice((0.,pi,.4,-.4))+gente.uniform(-.3,.3),.92)
    for s,t in ((-15.4,-29.),(-14.7,-29.3),(-18.2,-30.6),(-6.6,-30.1),(-5.9,-29.8),(-3.4,-32.6),(-1.6,-29.9),(2.4,-31.4),(3.1,-31.7),(5.9,-30.),(-4.9,-35.4),(-21.8,-27.4),(-22.6,-27.),(-24.6,-28.8),(-1.2,-28.4),(-.3,-28.1),(8.6,-29.4),(-8.6,-37.2),(-17.6,-42.),(-18.3,-41.7)):
        passante(p,*griglia(s,t),None,.95)
    # Round the moat.
    for s,t in ((-20.3,-20.6),(-21.,-20.2),(-20.6,-13.2),(-22.4,-11.),(-20.,-7.6),(-22.8,-4.),(-22.2,-3.6),(-20.2,1.6),(-21.,6.4),(-21.4,-16.8),(-24.3,-15.2)):
        passante(p,*griglia(s,t),None,.86)
    for i in range(17):
        passante(p,*griglia(-17.+1.35*i+gente.uniform(-.4,.4),gente.uniform(14.1,16.5)),None,.56)
    for s,t in ((15.9,-4.),(16.4,-3.6),(18.4,-6.6),(17.,-9.6),(19.6,-8.),(16.2,1.),(18.2,3.4),(16.4,5.6),(18.8,7.6),(16.8,9.4),(20.,-6.),(16.,-13.)):
        passante(p,*griglia(s,t),None,.62)
    p.draw('Spettatori',0,0,0)


def biciclette():
    p,r = city_parts(),Random(1908)
    toni = 'Verde scuro','Nero','Rosso','Celeste','Crema','Blu','Senape','Grigio','Bordeaux','Turchese'
    lungo_ovest = [-16.7+.78*i for i in range(7)]+[-7.6+.8*i for i in range(4)]+[3.1+.8*i for i in range(5)]+[13.2,14.]
    for s in lungo_ovest:                                     # against the parapet of the square
        x,d = griglia(s,OVEST-.42)
        bicicletta(p,x,d,TH+(pi if r.random() < .3 else 0.),r.choice(toni),lato=.0,cesto=r.choice((None,None,'Rosa','Verde')),k=.62)
    for t in [-23.9+.8*i for i in range(8)]+[-12.6+.8*i for i in range(5)]+[-1.4+.8*i for i in range(4)]:
        x,d = griglia(NORD-.42,t)
        bicicletta(p,x,d,TH+pi/2,r.choice(toni),lato=-.17,cesto=r.choice((None,'Rosa',None)),k=.6)
    for t in [-22.4+.74*i for i in range(6)]+[-13.6+.74*i for i in range(7)]+[-3.2+.7*i for i in range(4)]:
        x,d = griglia(SUD+.62,t)
        bicicletta(p,x,d,TH+pi/2,r.choice(toni),lato=.1,k=.46)
    for s in [-16.+.6*i for i in range(5)]+[-8.6+.6*i for i in range(6)]:
        x,d = griglia(s,EST+.55)
        bicicletta(p,x,d,TH,r.choice(toni),lato=-.1,k=.36)
    for i in range(9):                                        # in the shade of the palace
        x,d = griglia(-15.1,-41.4+.66*i)
        bicicletta(p,x,d,TH+.1,r.choice(toni),lato=.04,cesto=r.choice((None,'Verde',None)),k=.58)
    for i in range(7):                                        # by the arcade
        x,d = griglia(-37.2+.62*i,-25.5)
        bicicletta(p,x,d,TH+pi/2+.12,r.choice(toni),lato=.05,k=.56)
    for x,d,a,busto,gambe,testa,capo,cesto in ((-11.4,-24.6,-.35,'Rosa','Bordeaux','crocchia','Bianco','Verde'),(-14.9,-17.2,2.3,'Celeste','Blu','velo','Bianco','Rosa'),(3.4,-28.4,.5,'Bianco','Blu',None,None,None),
                                               (12.4,-26.8,3.5,'Senape','Verde scuro','crocchia','Bianco','Verde'),(-12.6,-47.6,.2,'Turchese','Bordeaux','velo','Crema','Rosa'),(16.9,8.4,2.7,'Rosso','Blu',None,None,None),
                                               (-17.6,-9.,-.9,'Bianco','Blu','cappello','Paglia','Verde')):
        bicicletta(p,x,d,a,r.choice(toni),lato=0.,cesto=cesto,chi=(busto,gambe,testa,capo),k=.57 if d < 0 else .4)
    p.draw('Biciclette',0,0,0)


def caffe():
    p = city_parts()
    for i,(x,d,m) in enumerate(((-12.1,-33.4,'Crema'),(-14.8,-34.8,'Rosso'),(-17.6,-36.4,'Crema'),(-13.5,-37.2,'Rosso'),(-16.5,-39.,'Crema'),(-19.4,-40.4,'Rosso'))):
        ombrellone(p,x,d,m)
        tavolino(p,x+.55,d-.18,.4+i,3,2 if i%3 else 3)
        tavolino(p,x-.6,d+.22,1.6+i,3,1+i%2)
    q = persona(p,-15.4,-37.2,.5,1.,busto='Bianco',gambe=('Nero','Nero'),mani=((-.3,-.3,1.22),(.25,-.05,.9)))
    lathe(q,-.3,-.32,[(1.26,.17),(1.28,.17)],'Ottone',10)
    banco(p,13.4,-47.6,-.12)
    passante(p,12.6,-48.9,pi-.2,.98)
    passante(p,14.6,-49.1,pi+.4,1.)
    p.draw('Caffè e mercato',0,0,0)


spettatori()
biciclette()
caffe()


def verde():
    """Trees, pots along the parapet and the hanging garden."""
    b = city_parts()
    for t,h in ((-8.,2.3),(-3.6,2.5),(.9,2.4),(5.4,2.3),(9.9,2.2)):
        tiglio(*griglia(-21.9,t),h,largo=1.1)
    for s,t,h in ((-25.4,-13.6,2.7),(-26.6,-9.4,2.9),(-25.2,-5.4,2.6),(-28.2,-5.6,3.),(-25.,-1.2,2.5),(-27.4,-1.6,2.8),(-24.8,3.2,2.4)):
        tiglio(*griglia(s,t),h,largo=1.1,toni=(1,2,3,5) if s < -26. else (0,1,2,3))
    for s,t,h in ((-30.6,-12.4,3.1),(-29.8,-1.4,2.8),(-28.6,3.4,2.6),(-31.8,-8.,3.),(-23.6,8.2,2.3),(-27.6,8.,2.5)):
        tiglio(*griglia(s,t),h,largo=1.1,toni=(1,2,3,5) if t > 0. else (0,1,2,3))
    for s,t,h in ((17.6,-6.8,1.9),(17.6,-11.4,2.),(17.8,-16.,2.1),(21.,-8.6,2.1),(21.2,-13.2,2.2)):
        tiglio(*griglia(s,t),h,ciuffi=50)
    for s in (-16.4,-12.9,-9.3,-5.8,-2.4,1.):
        tiglio(*griglia(s,15.2),1.12,ciuffi=26,n=8)
    tiglio(-16.4,-48.6,4.,ciuffi=84,n=13,largo=1.12)
    tiglio(17.2,-51.6,3.9,ciuffi=84,n=13,largo=1.12)
    tiglio(-20.8,-44.4,3.8,ciuffi=76,largo=1.1,toni=(0,1,2,3))
    for lato,posti in ((0,(-17.2,-13.4,-11.8,-7.4,-4.9,.8,4.6,9.4)),(1,(-15.8,-12.2,-6.6,-3.2,3.4,6.2))):
        for c in posti:                                       # capers and ivy on the old walls of the moat
            punti = [(c+linfa.uniform(-1.,1.)*linfa.uniform(.3,1.),linfa.uniform(-.5,.36)) for _ in range(linfa.randint(9,17))]
            x,d = griglia(c,EST) if lato == 0 else griglia(SUD,c)
            span = TreeSpan(x,d,0.,fronde)
            for u,z in punti:
                p,q = griglia(u,EST-.05) if lato == 0 else griglia(SUD-.05,u)
                ciuffo(xyz(p,q,z-.25*abs(u-c)),linfa.uniform(.13,.22),linfa.uniform(.12,.2),(6,0,1,2) if lato else (0,1,2,3),7)
            span.finish()
    for i,s in enumerate((-18.1,-10.9,-4.2,-2.6,1.1,7.5,9.9,12.2)):
        (arancio if i%2 else oleandro)(b,*griglia(s,OVEST-.62),h=1.12 if i%2 else 1.02,r=.23)
    for i,t in enumerate((-25.,-16.9,-14.1,-8.2,-3.)):
        (oleandro if i%2 else arancio)(b,*griglia(NORD-.6,t),h=1.06,r=.22,**(dict(fiore=11) if i%4 == 1 else {}))
    for i in range(5):                                        # the oranges of Eleonora of Aragon
        arancio(b,*griglia(-CORTINA-1.95,1.05+.44*i),1.6,.66,.13)
    for i in range(3):
        arancio(b,*griglia(-CORTINA-1.3+.5*i,1.),1.6,.66,.13)
    for x,d in ((-10.9,-34.6),(-20.6,-38.6),(-12.2,-39.4),(11.9,-45.6)):
        oleandro(b,x,d,h=1.05,r=.22,fiore=9)
    b.draw('Vasi di cotto',0,0,0)
    fronde.flush('Courtyard trees')['breeze'] = .34
    rami.draw('Courtyard trees • rami',0,0,0)


verde()


def fossato_vivo():
    p = city_parts()
    barca(p,-6.9,-3.1,.28,.95)
    barca_piatta(p,-9.4,3.4,-.2,.86)
    for i,(s,t) in enumerate(((VIA-1.75,-16.6),(VIA-1.8,-19.5),(VIA+1.75,-13.6),(VIA+1.8,-16.4))):
        x,d = griglia(s,t)                                    # for hire, moored along the bridge
        q = Assi(p,x,d,ACQUA,TH+pi/2+(-.04,.05,.03,-.06)[i],.86)
        scafo(q,2.5,.78,.25,('Legno','Legno chiaro','Rosso','Legno')[i],'Legno chiaro',(.2,.47,.76))
        for e in (-1,1):
            q.tube((-.7,e*.16,.17),(.8,e*.12,.2),.016,'Legno chiaro',n=5)
    for x,d,a in ((-3.9,-7.2,.6),(-3.2,-7.7,.7),(-4.6,-8.,.5),(-3.6,-8.5,.8),(9.6,-.4,-1.),(10.3,.2,-1.1),(9.1,.6,-.8),(-12.9,1.,2.2),(17.6,2.6,1.2),(18.3,2.2,1.),(-15.6,6.6,.4)):
        anatra(p,x,d,a,.21,(round(10*x)%3) > 0)
    for x,d,r,n in ((-11.6,-3.6,1.1,16),(-9.4,-6.6,.8,10),(-13.9,-.9,.9,12),(-1.6,-17.2,1.4,24),(1.9,-15.4,1.,14),(-3.9,-14.4,.9,12),(9.9,-4.4,1.1,15),(12.6,-5.6,1.2,18),(10.9,3.2,.8,10),(16.6,-1.6,1.2,16),(19.4,-6.,1.2,16),(-17.4,3.4,1.1,12),
                    (-8.3,7.6,.8,9),(-20.4,8.4,1.1,10)):
        ninfee(p,x,d,r,n,2+n//6)
    p.draw('Vita del fossato',0,0,0)


fossato_vivo()


# --- Lights --------------------------------------------------------------------------------

def luci():
    b = city_parts()
    for s in (-18.3,-9.1,.6,9.2):
        lampione(b,*griglia(s,OVEST-1.25),2.3,watt=130.)
    for t in (-19.4,-10.4,-.4,8.4):
        lampione(b,*griglia(NORD-1.3,t),2.2,watt=110.)
    for x,d in ((-10.4,-40.4),(1.3,-49.8),(6.9,-39.4),(-11.6,-51.4),(-5.,-55.4),(8.6,-49.4),(-7.4,-31.2)):
        lampione(b,x,d,2.6,watt=230.)
    for s,t in ((15.9,-8.6),(15.9,-.4)):
        lampione(b,*griglia(s,t),1.7,watt=70.)
    for s in (-15.,-8.,-1.2):
        lampione(b,*griglia(s,14.35),1.15,watt=30.)
    for s,t in ((-1.94,-24.6),(.34,-24.6),(-1.94,-18.),(.34,-18.),(-1.94,-11.7),(.34,-11.7)):
        x,d = griglia(s,t)
        lampione(b,x,d,.72,gobba(t)+.4,watt=7. if s < 0 else 0.)
    b.draw('Lampioni',0,0,0)
    # The castle, from the lamp posts on the northern bank and from the parapet of the bridge.
    q = lambda s,t,z:(*griglia(s,t),z)
    for (s,t,z),(e,f,h),w in (((-18.6,-5.2,3.2),(-5.3,-4.,3.6),560.),((-18.6,5.4,3.2),(-5.3,4.2,3.8),620.),((VIA-1.2,-13.4,1.),(-4.,-5.3,3.6),420.),((VIA+1.2,-13.4,1.),(4.2,-5.3,3.8),460.),((VIA-1.2,-14.6,1.),(-1.6,-8.4,1.8),110.),
                              ((-7.1,-3.9,-.5),(-5.4,-4.,5.),70.),((-7.,4.1,-.5),(-5.4,4.1,5.),70.),((-4.1,-7.1,-.5),(-4.,-5.4,5.),60.),((4.2,-7.1,-.5),(4.1,-5.4,5.),60.),((-6.5,.1,-.5),(-5.,0.,2.6),24.)):
        luce('Castello • faro',*griglia(s,t),z,w,.5 if w > 100. else .2,'ffdab0',q(e,f,h))
    for i,j in TORRI:
        x,d = griglia(i*LATO/2,j*LATO/2)
        luce('Altana',x+.0,d-2.1,TORRI[i,j]-3.3,9.,.2,'ffbe78',(x,d,TORRI[i,j]-1.9))
    luce('Portone',*griglia(VIA,PORTA-2.1),1.9,9.,.15)
    for u in (9.4,14.,18.4):
        luce('Via Coperta • faro',*griglia(u,-2.6),ACQUA+.3,13.,.4,'ffcf98',q(u+.4,-1.,1.2))
    # The arcade, the café and the palace opposite.
    for s in (-36.,-32.2,-28.4):
        luce('Portico',*griglia(s,-23.3),1.36,34.,.15)
    for x,d in ((-12.1,-33.4),(-14.8,-34.8),(-17.6,-36.4),(-16.5,-39.)):
        luce('Caffè',x,d,1.12,26.,.12,'ffc98a')
    luce('Mercato',13.4,-47.6,1.2,30.,.12,'ffc98a')
    for s in (-12.6,-8.6,-4.8):
        luce('Diamanti • faro',*griglia(s,-49.4),.2,30.,.5,'ffd3a0',q(s+.2,-47.,2.6))
    luce('Diamanti • faro',*griglia(-16.6,-43.),.2,30.,.5,'ffd3a0',q(-14.2,-43.,2.6))
    luce('Municipio • faro',*griglia(24.,-6.8),.2,24.,.5,'ffcf98',q(24.4,-4.2,1.8))
    luce('Municipio • faro',*griglia(18.6,.6),.2,24.,.5,'ffcf98',q(21.2,.8,1.8))


luci()
