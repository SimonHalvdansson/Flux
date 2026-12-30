"""Vila Franca de Xira. The five curved steel spans of the Marechal Carmona Bridge over the Tagus, seen from the pastures of the Lezíria.

The camera stands above the meadows of the left bank and looks north-west, at 315 degrees. The bridge, the boats and both shores are
set out in real metres (class Real): five spans of 104 m with a straight lower and a parabolic upper chord, four piers in the stream.
Seen from here the bridge runs away to the left, towards the town. It lies 22 degrees off the line of sight instead of 17, which opens
the far spans, and it is drawn a third higher than it is long. True order from left to right: bullring 274 degrees, station 297, town
310, bridge 315, the valley upstream 357. The bullring and the valley have moved in to the edges of the frame. West and the evening
sun are on the left. The herds, the farm, the rice fields and the ditch are typical of the Lezíria but invented. Drawn without
photographs: the colour of the steel, the shape of the piers, the houses and the outline of the hills are assumptions.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 12.5, 190., 1.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts
from civic import lathe, rings
from hillside import TreeSpan, color, foliage, key, moments, sunset

lens, sorte = bd.Lens(), Random(1951)

# --- The lie of the land --------------------------------------------------------------------------------------------------

HORIZONTE, OLHO, FOCO = 2.9, 42., 50.       # horizon above the middle of the frame, height of the eye over the river, focal length
FUNDO = .4405                               # where the plain ends in the frame
DS = np.arange(-108.,150.,.25)
_c = lens.recede(-26.,0.,118.,FUNDO)
CHAO = np.array([_c(float(d)) for d in DS])
RIO = CHAO-np.interp(DS,(-30.,0.,40.,118.),(.5,.34,.14,.05))
VC, VR = (np.array([(.5-lens.see(0.,float(d),float(w))[1])*lens.rise for d,w in zip(DS,row)]) for row in (CHAO,RIO))
ESCALA = np.array([lens.scale(float(d),float(w)) for d,w in zip(DS,CHAO)])


def chao(d):
    """Height of the meadows. They are level in front and then sink away along the line of sight."""
    return np.interp(d,DS,CHAO)


def rio(d):
    return np.interp(d,DS,RIO)


def escala(d):
    """Metres of the frame for one metre of the model."""
    return np.interp(d,DS,ESCALA)


def quadro(u, v, linha=VC):
    """The point (x, d) of the plain that appears at u and v, in metres of the frame from its middle."""
    d = np.interp(v,linha,DS)
    return lens.x+u/escala(d), d


def porte(d):
    """Metres of the model for one real metre of an animal, a person or a farmhouse on the near meadow. They are larger than life."""
    return np.interp(np.interp(d,DS,VC),(-30.,-24.,-14.,-8.,-4.),(1.62,1.5,1.2,1.02,.88))/escala(d)


def real(e, y, h=0.):
    """Real metres to the model: e to the right of the line of sight, y along it and h above the river."""
    d = float(np.interp(HORIZONTE-OLHO*FOCO/y,VR,DS))
    x, z = lens.at(FOCO*e/y,.5-(HORIZONTE-(OLHO-h)*FOCO/y)/lens.rise,d)
    return x, d, z


class Real(city_parts):
    """A mesh in real metres: u along its course, v to the left of it, w above the river."""
    def __init__(self, e, y, turn=0., k=1.):
        super().__init__()
        self.at, self.c, self.s, self.k = (e,y), cos(turn)*k, sin(turn)*k, k

    def ponto(self, u, v, w=0.):
        return real(self.at[0]+self.c*u-self.s*v,self.at[1]+self.s*u+self.c*v,self.k*w)

    def add(self, vs, fs, m):
        super().add([self.ponto(*v) for v in vs],fs,m)


class Peca(city_parts):
    """Local axes inside another mesh: u forward, v to the left, w up. k is its scale."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.lugar, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def ponto(self, u, v, w=0.):
        x, d, z = self.lugar
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.ponto(*p) if hasattr(self.into,'ponto') else p

    def add(self, vs, fs, m):
        x, d, z = self.lugar
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def aneis(caminho, raios, n):
    """Rings of n points along a path. raios holds the half width across the body and the half height of each ring."""
    P = np.array(caminho,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in raios],float)
    T = unit(np.gradient(P,axis=0))
    lado = np.array((0.,1.,0.)) if abs(unit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = unit(lado-(T@lado)[:,None]*T)
    B, a = np.cross(T,A), tau*np.arange(n)/n
    return P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]


def membro(q, caminho, raios, m, n=8, pontas=True):
    """A limb or a body around a path."""
    k = len(caminho)
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if pontas:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    q.add([tuple(p) for p in aneis(caminho,raios,n).reshape(-1,3).tolist()],fs,m)


def barra(q, a, b, l, h, m, pontas=False):
    """A straight bar with a rectangular section, l wide across and h high."""
    a, b = np.array(a,float), np.array(b,float)
    t = unit(b-a)
    lado = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = unit(lado-(t@lado)*t)
    B = np.cross(t,A)
    vs = [tuple((p+A*i*l/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))]
    q.add(vs,[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+([(3,2,1,0),(4,5,6,7)] if pontas else []),m)


def loft(q, rows, m, pontas=True, fechado=True):
    """Join outlines of equal size. Seen from the end they run counterclockwise. fechado=False leaves the outline open."""
    n = len(rows[0])
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n if fechado else n-1)]
    if pontas and fechado:
        fs += [tuple(reversed(range(n))),tuple(range(len(rows)*n-n,len(rows)*n))]
    q.add([p for row in rows for p in row],fs,m)


def pronto(q, name, liso=False):
    """Hand a finished batch to Blender. liso rounds its shading."""
    ob = q.draw(name,0,0,0)
    if ob and liso:
        ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return ob


# --- Materials ------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Betão','d2cabb','a79f90'), ('Pedra','cfc3ab','9d917b'), ('Pedra húmida','857d6d','5f594d'), ('Asfalto','66666a','505054'), ('Balastro','a2968a','7b7168'),
        ('Cal','f4efe4','ddd3c0'), ('Azul da casa','3f73b8','315c97'), ('Madeira','9a7450','694c32'), ('Madeira velha','8c8070','62584b'), ('Breu','2d2826','1a1716'),
        ('Terra','c7a877','a2845a'), ('Vela','efe4cb','cfc0a0'), ('Palha','d8b863','a88941'), ('Areia clara','e0c998','c4a970')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,3.),.012))
for name,tone,rough,metal in (('Aço','ccd6cf',.5,.12), ('Aço escuro','8fa099',.55,.12), ('Ferro','3b4043',.5,.3), ('Branco','f4f1e8',.5,0.), ('Vermelho','bf3328',.55,0.), ('Verde','2f7350',.6,0.),
                              ('Azul','2f5f94',.55,0.), ('Amarelo','e2b23c',.55,0.), ('Preto','24262a',.5,.05), ('Pneu','26282b',.85,0.), ('Toiro preto','1d1a1b',.62,0.), ('Toiro castanho','553422',.62,0.),
                              ('Pele','c98f68',.6,0.), ('Corno','e6dcc3',.4,0.), ('Couro','6d4326',.5,0.)):
    surface(name,tone,rough,metal)
city_pantiles('Telha','c4633c','8d4128',rib=.17,course=.12)


def luzente(name, tone, apagado=None, **forca):
    """A surface that shines by itself, with a strength for each time of day. apagado is its colour without the light."""
    mat = surface(name,tone,.6 if apagado is None else .3,0,None,1.)
    if apagado:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(apagado)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',forca[m],f)


luzente('Janela','ffbc6c','56616a',day=.02,evening=.4,dusk=1.1,night=1.25,dawn=.5)
luzente('Candeeiro','ffe0ae','e9e6da',day=0.,evening=1.,dusk=4.,night=5.5,dawn=1.)
luzente('Farol','fff0cf','f4efe2',day=.1,evening=1.4,dusk=3.,night=3.6,dawn=1.)
luzente('Farolim','ff4a30','a83a30',day=.05,evening=.8,dusk=2.,night=2.6,dawn=.8)


def agua_parada(name, tone, brilho):
    """Still water in a ditch or a rice field: dark, with a share of the low sky on it."""
    g = bd._Graph(surface(name,tone,.12))
    ceu, tons = g.node('RGB'), dict(day='8fbbe0',evening='7f9cc9',dusk='5a6da6',night='2c3d6e',dawn='8f9cc4')
    for f,m in moments:
        key(ceu.outputs[0],'default_value',color(tons[m]),f)
    g.set(g.bs.inputs['Emission Color'],ceu.outputs[0])
    g.bs.inputs['Specular IOR Level'].default_value = .12
    parte = g.node('MapRange',g.noise(1.,3.,(.5,.9,.1)),.38,.68,.25,1.).outputs[0]
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',parte,g.daily({m: brilho*w for m,w in zip(('day','evening','dawn','dusk','night'),(1.,1.,.9,.8,.62))})))
    return name


agua_parada('Água do arrozal','3a6455',.36)
agua_parada('Água da vala','21454f',.3)
luzes = []                                  # (name, place, power, radius, colour, target) of the lamps, switched on at the end


# --- River and meadow -----------------------------------------------------------------------------------------------------

class Linha:
    """A smooth line through (x, d) points."""
    def __init__(self, pontos, passo=.45):
        way = np.array(bd._walk([tuple(map(float,p)) for p in pontos],passo))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lung = float(self.s[-1])

    def at(self, s, o=0.):
        """The point at s along the line and o to the left of it, and the direction there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def onde(self, u):
        """How far along the line it stands at u in the frame."""
        k = self.p[:,0]*escala(self.p[:,1])
        i = np.argsort(k)
        return float(np.interp(u,k[i],self.s[i]))

    def perto(self, x, d):
        """Distance to the line, positive on its left."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            way = r-t[:,:,None]*b
            far = np.hypot(way[:,:,0],way[:,:,1])
            k, i = far.argmin(1), np.arange(len(part))
            out.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


MAPAS = np.random.default_rng(1951).uniform(-1.,1.,(3,128,128))


def ruido(x, d, tamanho, k):
    """Smooth noise between -1 and 1 with waves of about this size."""
    a, b = np.asarray(x,float)/tamanho+400., np.asarray(d,float)/tamanho+400.
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    s, t = suave(a-i), suave(b-j)
    g = lambda m, n: MAPAS[k][m%128,n%128]
    return (1-s)*((1-t)*g(i,j)+t*g(i,j+1))+s*((1-t)*g(i+1,j)+t*g(i+1,j+1))


group('09  •  Tejo e lezíria')
MARGEM = Linha([quadro(u,v,VR) for u,v in ((40.,-1.6),(31.,-1.85),(24.,-2.1),(18.,-2.3),(13.8,-2.5),(10.8,-2.52),(8.6,-2.8),(5.,-3.1),(1.,-3.38),(-3.,-3.62),(-7.,-3.95),(-11.,-4.1),(-16.,-4.45),(-22.,-4.6),(-30.,-4.9),(-40.,-5.2))])
LONGE = Linha([quadro(u,v,VR) for u,v in ((-40.,0.),(-22.5,.2),(-14.,.3),(-7.,.43),(0.,.56),(10.6,.72),(22.,.9),(40.,1.08))])
DIQUE = Linha([quadro(u,v) for u,v in ((-40.,-6.7),(-30.,-6.35),(-22.,-6.),(-14.,-5.75),(-8.,-5.5),(-3.,-5.2),(2.,-4.95),(7.,-4.6),(12.,-4.2),(18.,-3.75),(26.,-3.4),(40.,-2.9))])
VALA = Linha([quadro(u,v) for u,v in ((-16.4,-38.),(-12.6,-28.),(-7.3,-16.4),(-2.35,-7.2))])
CAMINHO = Linha([quadro(u,v) for u,v in ((17.8,-38.),(15.6,-28.),(13.2,-20.),(11.,-14.),(9.2,-10.4),(8.4,-8.9))])
ARROZAL = [quadro(u,v) for u,v in ((-9.9,-17.6),(-4.35,-7.7),(-25.,-7.35),(-30.,-16.8))]      # corners of the rice fields


def largura(d):
    """Half the width of the ditch."""
    return np.interp(d,(-70.,-24.),(1.02,.62))


def no_arrozal(x, d):
    """Distance from the edge of the rice fields, positive inside."""
    out = np.full(np.shape(x),1e9)
    for (a,b),(p,q) in zip(ARROZAL,ARROZAL[1:]+ARROZAL[:1]):
        n = hypot(p-a,q-b)
        out = np.minimum(out,((p-a)*(np.asarray(d)-b)-(q-b)*(np.asarray(x)-a))/n)
    return out


def altura(x, d):
    """Height of the near bank: meadow, dike, ditch and the bed of the rice fields."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    m = MARGEM.perto(x,d)+.35*ruido(x,d,2.6,0)+.2*ruido(x,d,.9,1)
    r, z0 = rio(d), chao(d)
    z = r+(z0-r)*np.interp(m,(-2.4,-.6,0.,.4,1.2,2.4),(-2.8,-1.,0.,.45,.85,1.))
    calmo = suave((no_arrozal(x,d)+1.2)/1.2)
    z = z+(1-calmo)*np.clip(m/3,0.,1.)*(.05*np.sin(.5*x+.3*d)+.04*np.sin(1.2*x-.7*d)+.05*ruido(x,d,3.4,2))
    z = z+.82*suave(1-(np.abs(DIQUE.perto(x,d))-.95)/1.65)
    v = np.abs(VALA.perto(x,d))-largura(d)
    z = z-.95*suave((.72-v)/1.05)*suave((-20.6-d)/1.4)
    z = z-.34*suave((no_arrozal(x,d)-.05)/.3)
    return float(z) if z.ndim == 0 else z


def malha(name, X, D, Z, ok, m):
    """A height field without the cells that lie outside. Returns the object and its points."""
    cel = ok[:-1,:-1]|ok[1:,:-1]|ok[1:,1:]|ok[:-1,1:]
    i, j = np.nonzero(cel)
    n = X.shape[1]
    cantos = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    usados, volta = np.unique(cantos,return_inverse=True)
    x, d, z = X.ravel()[usados], D.ravel()[usados], Z.ravel()[usados]
    ob = mesh(name,np.stack((C*x+S*d,-S*x+C*d,z),1).tolist(),volta.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def marcas(ob, **valores):
    for label,w in valores.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(w,np.float32))


def rede(d0, d1, passo):
    """A grid that follows the frame: columns stay at the same place in the picture. It is coarse outside the frame."""
    us = np.concatenate((np.arange(-39.,-25.,1.),np.arange(-25.,25.,passo),np.arange(25.,40.1,1.)))
    U, D = np.meshgrid(us,np.arange(d0,d1+passo/2,1.08*passo),indexing='ij')
    return lens.x+U/escala(D), D


def pasto(name, haze=None):
    """Meadow, bare earth and mud in one material. The attributes say how bare, wet, dry and trodden a point is."""
    g = bd._Graph(surface(name,'8a9c52',.9))
    terra, lama, seco, pista = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Terra','Lama','Seco','Pista'))
    parte = lambda grao, low, high, a=0., b=1.: g.node('MapRange',grao,low,high,a,b).outputs[0]
    verde = g.blend(parte(g.noise(.8,4.),.34,.68),color('55803a'),color('86a94a'))
    verde = g.blend(g.math('MULTIPLY',parte(g.noise(.36,3.),.42,.68),seco),verde,color('cdb868'))
    verde = g.blend(parte(g.noise(7.,3.),.5,.75,0.,.36),verde,color('466a30'))
    nua = g.blend(parte(g.noise(2.6,4.),.35,.68),color('c3a271'),color('dfc593'))
    nua = g.blend(lama,nua,color('7d6a4b'))
    borda = parte(g.math('MULTIPLY_ADD',g.noise(2.8,5.),.7,g.math('SUBTRACT',terra,.35)),.42,.58)
    tom = g.blend(borda,verde,nua)
    g.set(g.bs.inputs['Base Color'],g.blend(parte(g.math('MULTIPLY_ADD',g.noise(5.,4.),.5,g.math('SUBTRACT',pista,.25)),.35,.6),tom,g.blend(parte(g.noise(3.,4.),.35,.65),color('c0a173'),color('dcc393'))))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .25,.03
    g.nt.links.new(g.noise(9.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)
    return name


def lugar(u, v):
    """The point (x, d) on the near bank that appears at u and v in the frame."""
    a, b = -104., 14.
    for _ in range(26):
        d = (a+b)/2
        x = lens.x+u/float(escala(d))
        if (.5-lens.see(x,d,altura(x,d))[1])*lens.rise < v:
            a = d
        else:
            b = d
    z = altura(x,d)
    return lens.x+u/lens.scale(d,z), d


pasto('Lezíria',(-20.,0.,34.,.1))
X, D = rede(-95.,15.,.34)
M = MARGEM.perto(X,D)
ob, x, d, z = malha('Bank',X,D,altura(X,D),M > -2.6,'Lezíria')
m, dq, va = MARGEM.perto(x,d), np.abs(DIQUE.perto(x,d)), np.abs(VALA.perto(x,d))-largura(d)
pisado = sum(np.exp(-(((x-a)/r)**2+((d-b)/r)**2)) for (a,b),r in ((lugar(7.6,-8.9),2.6),(lugar(3.2,-14.9),2.),(lugar(-1.4,-8.),1.4),(lugar(15.4,-9.4),2.6)))
marcas(ob,Terra=np.clip(np.maximum(1-suave((m-.35-.5*ruido(x,d,1.8,1))/.6),np.maximum(.85*pisado,(1-suave((va-.2)/.45))*(d < -19.5))),0.,1.),Lama=np.maximum(1-suave((m-.1)/.5),(1-suave((va+.1)/.3))*(d < -19.5)),
       Seco=.55+.4*ruido(x,d,9.,0)+.5*suave(1-dq/3.),Pista=1-suave((dq-.62)/.4))


def rodado(name, linha, s0=0., s1=None, meio=1.):
    """Two ruts with grass between them."""
    oo = np.array((-1.7,-1.25,-.95,-.65,-.35,0.,.35,.65,.95,1.25,1.7))
    ss = np.arange(s0,s1 or linha.lung,.3)
    way = np.array([linha.at(s) for s in ss])
    k = porte(way[:,1])*meio
    X = way[:,:1]-np.sin(way[:,2:])*oo*k[:,None]
    D = way[:,1:2]+np.cos(way[:,2:])*oo*k[:,None]
    ob, x, d, z = malha(name,X,D,altura(X,D)+np.where(np.abs(oo) > 1.5,-.03,.022),np.ones(X.shape,bool),'Lezíria')   # its edges dip into the meadow
    O = np.tile(oo,(len(ss),1)).ravel()
    marcas(ob,Terra=np.zeros(len(x)),Lama=np.zeros(len(x)),Seco=np.full(len(x),.8),Pista=np.interp(np.abs(O),(0.,.35,.65,.95,1.25,1.7),(.12,.34,1.,1.,.6,0.)))


rodado('Wheel tracks',CAMINHO,meio=.84)

BARCOS = {                                  # place in real metres, course, length and width, share of foam
    'varino':(1.4,392.,2.75,24.,5.6,.8), 'bateira':(-99.,412.,.4,8.,2.4,.35), 'lancha':(74.,640.,2.9,14.,4.,1.)}


def espuma(x, d):
    """Foam behind the boats and round the piers."""
    v = np.interp(d,DS,VR)
    y = OLHO*FOCO/(HORIZONTE-np.minimum(v,1.6))
    e = x*escala(d)*y/FOCO
    out = np.zeros(np.shape(x))
    for a,b,curso,L,B,parte in BARCOS.values():
        p, q = (e-a)*cos(curso)+(y-b)*sin(curso), np.abs((y-b)*cos(curso)-(e-a)*sin(curso))
        r, t = np.maximum(-(p+L/2-2.),0.), np.maximum(L/2+2.-p,0.)
        rasto = np.exp(-(q/(.42*B+.05*r))**2)*np.exp(-r/(14.+8.*B))*(p < -L/2+4.)
        braco = .62*np.exp(-((q-.5*B-.3*t)/(2.4+.03*t))**2)*np.exp(-t/(8.+7.*B))*(p < L/2+4.)
        out = np.maximum(out,parte*np.maximum(.9*rasto,braco))
    return out


def onda(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .012*np.cos(1.3*x-1.1*d+h)+.007*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


X, D = rede(-18.,60.,.32)
a, b = MARGEM.perto(X,D), LONGE.perto(X,D)
ob, x, d, z = malha('Tejo',X,D,rio(D)+onda(X,D)*np.interp(D,(-20.,40.),(1.,.35)),np.maximum(a,b) < .9,'Fjord')
u, raso = x*escala(d), np.maximum(MARGEM.perto(x,d),1.6*LONGE.perto(x,d))
luz = lambda loc: np.exp(-((u-loc)/(.85+.05*np.maximum(0.,20.-d)))**2)
marcas(ob,Raso=np.clip(.75*np.exp(raso/.8),0.,.8),Espuma=espuma(x,d),Poente=luz(sunset),Nascente=luz(-sunset))
g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .024
g.bs.inputs['Roughness'].default_value = .09
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('355a63'), color('7fa3a4')
marca = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
grao = lambda size, low, high: g.node('MapRange',g.noise(1.,2.6,size),low,high).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(marca('Raso'),g.bs.inputs['Base Color'].links[0].from_socket,color('a99b6c')))
brilho = g.math('ADD',g.math('MULTIPLY',marca('Poente'),g.daily(dict(day=0.,evening=.95,dusk=.08,night=0.,dawn=0.))),
                g.math('MULTIPLY',marca('Nascente'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.6))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',brilho,grao((1.4,4.,1.),.52,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
branca = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',marca('Espuma'),grao((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],branca.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(0.,0.,48.,.2),.15)


# --- The bridge -----------------------------------------------------------------------------------------------------------

group('10  •  Ponte Marechal Carmona')
E1, Y1, CURSO = 63., 367.9, radians(112.)                     # the pier on the left bank in real metres, and the course to the town
VAO, VAOS, TRAVE = 104., 5, 7.                                  # length and number of the steel spans, half the distance of the trusses
RIBA, VILA = -168., 700.                                        # ends of the approaches
PILAR = [i*VAO for i in range(VAOS+1)]


def cota(s):
    """Height of the road."""
    return 25.+1.6*(1-((s-260.)/260.)**2) if 0. < s < 520. else 25.+.015*s if s <= 0. else 25.-.05*(s-520.)-.00012*(s-520.)**2


def passos(a, b, passo):
    n = max(1,round((b-a)/passo))
    return [a+(b-a)*i/n for i in range(n+1)]


def tramo(q, i):
    """One span: two trusses with a parabolic upper chord, wind bracing and the cross beams of the deck."""
    s0, n = i*VAO+1.2, 12
    p, k = (VAO-2.4)/n, 1.+.11*i                                # the farther the span, the stouter its bars, or they vanish
    alto = lambda j: 21.*4*(j/n)*(1-j/n)*.62+21.*.38 if 0 < j < n else 0.
    base = [s0+p*j for j in range(n+1)]
    for v in (-TRAVE,TRAVE):
        pe, cume = ([(s,v,cota(s)+h) for s,h in zip(base,hs)] for hs in ([0.]*(n+1),[alto(j) for j in range(n+1)]))
        for j in range(0,n,2):
            barra(q,pe[j],pe[j+2],1.2*k,1.5*k,'Aço')
        for j in range(n):
            barra(q,cume[j],cume[j+1],1.24*k,1.24*k,'Aço')
        for j in range(1,n):
            barra(q,pe[j],cume[j],.66*k,.62*k,'Aço')
        for j in range(1,n-1):
            a, b = (cume[j],pe[j+1]) if j < n/2 else (pe[j],cume[j+1])
            barra(q,a,b,.46*k,.62*k,'Aço')
        for s in (base[0],base[-1]):
            q.block(s,v,cota(s)-1.6,2.2,2.,1.8,'Aço escuro')
    for j in range(1,n):
        z = cota(base[j])+alto(j)
        barra(q,(base[j],-TRAVE,z),(base[j],TRAVE,z),.7*k,.8*k,'Aço')
        if j < n-1:
            y = cota(base[j+1])+alto(j+1)
            barra(q,(base[j],-TRAVE,z),(base[j+1],TRAVE,y),.4*k,.3*k,'Aço')
            barra(q,(base[j],TRAVE,z-.36),(base[j+1],-TRAVE,y-.36),.4*k,.3*k,'Aço')
    for j in range(n+1):
        barra(q,(base[j],-TRAVE,cota(base[j])-1.),(base[j],TRAVE,cota(base[j])-1.),.6,1.5,'Aço escuro')
    # The portal at each end is braced under the first strut.
    for j in (1,n-1):
        z = cota(base[j])+alto(j)
        for e in (-1,1):
            barra(q,(base[j],e*TRAVE,z-3.2),(base[j],e*(TRAVE-3.),z-.4),.5*k,.5*k,'Aço')


def pilar(q, s, agua=True):
    """A stout pier with rounded ends, on a wider foot where it stands in the stream."""
    volta = [(cos(tau*(j+.5)/20),sin(tau*(j+.5)/20)) for j in range(20)]
    corpo = lambda a, b, w: [(s+a*x,(b-a)*(1 if y > 0 else -1)+a*y,w) for x,y in volta]
    topo = cota(s)-2.6
    if agua:
        rings(q,[corpo(4.6,12.2,-7.),corpo(4.6,12.2,2.4),corpo(4.,11.4,3.2)],'Pedra húmida')
    rings(q,[corpo(3.4,10.4,2.4 if agua else -3.),corpo(2.6,9.,topo-2.6)],'Pedra',False)
    rings(q,[corpo(2.7,9.1,topo-2.6),corpo(3.3,9.9,topo-1.8),corpo(3.3,9.9,topo-.2),corpo(3.,9.5,topo)],'Betão')


def ponte():
    q = Real(E1,Y1,CURSO)
    for i in range(VAOS):
        tramo(q,i)
    for i,s in enumerate(PILAR):
        pilar(q,s,0 < i < VAOS)
    # Roadway, kerbs and railings from one end to the other.
    ss = passos(RIBA,0.,14.)+passos(0.,520.,13.)[1:]+passos(520.,VILA,15.)[1:]
    perfil = lambda s, pts: [(s,v,cota(s)+w) for v,w in pts]
    loft(q,[perfil(s,((-6.2,-.6),(6.2,-.6),(6.2,.35),(-6.2,.35))) for s in ss],'Betão')
    for a,b in zip(ss,ss[1:]):
        q.face([(a,-4.9,cota(a)+.42),(b,-4.9,cota(b)+.42),(b,4.9,cota(b)+.42),(a,4.9,cota(a)+.42)],'Asfalto')
    for s in passos(RIBA,VILA,15.)[:-1]:
        q.face([(s,-.2,cota(s)+.55),(s+7.,-.2,cota(s+7.)+.55),(s+7.,.2,cota(s+7.)+.55),(s,.2,cota(s)+.55)],'Branco')
    for v in (-5.75,5.75):
        loft(q,[perfil(s,((v-.25,.35),(v+.25,.35),(v+.25,1.7),(v-.25,1.7))) for s in ss],'Aço')
    # The concrete approaches: two girders on pairs of columns.
    for a,b in ((RIBA,-1.2),(521.2,VILA)):
        way = passos(a,b,14.)
        for v in (-4.4,4.4):
            loft(q,[perfil(s,((v-.9,-3.2),(v+.9,-3.2),(v+.9,-.6),(v-.9,-.6))) for s in way],'Betão')
        for s in passos(a,b,24.)[(1 if a > 0 else 0):(None if a > 0 else -1)]:
            for v in (-4.4,4.4):
                q.block(s,v,(cota(s)-3.2)/2-2.,1.9,2.2,cota(s)+.8,'Betão')
            q.block(s,0,cota(s)-4.1,2.3,12.4,1.9,'Betão')
            q.block(s,0,(cota(s)-3.2)*.45,1.3,7.,1.5,'Betão')
    pronto(q,'Ponte Marechal Carmona')


def carro(q, s, v, z, sens, tom, tipo='carro'):
    """A car, a van, a bus or a lorry, a third larger than life."""
    L, B, H = dict(carro=(5.8,2.5,1.2),furgao=(7.,2.8,2.9),autocarro=(14.,3.3,3.7),camiao=(15.,3.4,4.2))[tipo]
    q.block(s,v,z+.5,.9*L,.92*B,.7,'Pneu')
    if tipo == 'carro':
        q.block(s,v,z+1.1,L,B,.95,tom)
        rings(q,[[(s-.3*sens+a*k,v+b*k,z+w) for a,b in ((-1.8,-1.1),(1.8,-1.1),(1.8,1.1),(-1.8,1.1))] for k,w in ((1.,1.55),(.78,2.25))],'smoke')
        q.block(s-.3*sens,v,z+2.32,2.8,1.74,.12,tom)
    elif tipo == 'camiao':
        q.block(s-1.8*sens,v,z+3.,11.,B,H,tom)
        q.block(s+5.6*sens,v,z+2.2,3.3,B-.1,3.2,'Branco')
        q.block(s+7.3*sens,v,z+2.8,.16,B-.5,1.2,'smoke')
    else:
        q.block(s,v,z+.7+H/2,L,B,H,tom)
        q.block(s,v,z+.7+.66*H,L+.14 if tipo == 'autocarro' else .9*L,B+.12,.32*H,'smoke')
    for w in (-.34*B,.34*B):
        q.block(s+(L/2+.05)*sens,v+w,z+1.05,.2,.56,.45,'Farol')
        q.block(s-(L/2+.05)*sens,v+w,z+1.05,.2,.56,.45,'Farolim')


def transito():
    """They keep to the right."""
    q, r = Real(E1,Y1,CURSO), Random(1230)
    tons = 'f4f1ea','bf3328','2f5f94','24262a','b9bec2','e2b23c','5f8a6a','f4f1ea','8a2f2b'
    for sens in (1,-1):
        s = RIBA+r.uniform(4.,20.)
        while s < VILA-10.:
            tipo = r.choices(('carro','furgao','camiao','autocarro'),(.7,.14,.1,.06))[0]
            carro(q,s,-2.5*sens,cota(s)+.45,sens,r.choice(tons),tipo)
            s += r.choice((15.,21.,30.,44.,60.))
    pronto(q,'Trânsito na ponte')
    # Lamps on the railing, leaning over the road.
    q = Real(E1,Y1,CURSO)
    for i,s in enumerate(passos(RIBA+12.,VILA-12.,30.)):
        v, z = (-6.,6.)[i%2], cota(s)
        q.tube((s,v,z),(s,v,z+8.6),.22,'Ferro',.16,4)
        q.tube((s,v,z+8.6),(s,.66*v,z+9.4),.15,'Ferro',n=3)
        q.block(s,.64*v,z+9.3,2.,1.5,.46,'Candeeiro')
    pronto(q,'Candeeiros da ponte')
    q = Real(E1,Y1,CURSO)
    for s in (-120.,-45.,52.,156.,260.,364.,468.,600.):
        luzes.append(('Ponte',q.ponto(s,3.,cota(s)+9.),30.,.08,'ffd9a0',None))


ponte()
transito()


# --- The town and the far bank ---------------------------------------------------------------------------------------------

group('11  •  Vila Franca')
PINTADO = 74.                               # what lies farther away belongs to the painted sky
AR = (34.,.05,118.,.44)
vila = bd.City('Vila Franca',1874,near=34.,far=118.,top=FUNDO,level=0.,turn=.32,shrink=.42,cell=(6.2,4.7),storey=.36,pitch=.28,street=.34,warp=.2,haze=AR[1::2],paint=PINTADO)
vila.base = lambda d: float(chao(d))
for u,d,r,h,q in ((-17.5,90.,17.,4.6,24.),(-30.,92.,17.,5.4,24.),(-7.5,98.,13.,2.6,20.),(-22.,64.,11.,1.2,12.)):
    vila.hill(lens.x+u/float(escala(d)),d,r,h,q)


def na_vila(u, v):
    """The point (x, d) of the town's ground, without its hills, at u and v in the frame."""
    x, d = quadro(u,v)
    return float(x), float(d)


def cais():
    """Quay, promenade and railway along the town, a grassy shore farther up the river."""
    ss = np.arange(0.,LONGE.lung+.3,.5)
    way = np.array([LONGE.at(s) for s in ss])
    oo = np.array((-1.2,-.4,-.05,.15,.45,.9,1.6,2.6,4.2,7.,11.))
    X, D = way[:,:1]-np.sin(way[:,2:])*oo, way[:,1:2]+np.cos(way[:,2:])*oo
    a, b = rio(D), chao(D)-.03
    ob, x, d, z = malha('Northern shore',X,D,np.where(oo < 0.,a+.3*oo,a+(b-a)*np.interp(oo,(0.,.45,1.6),(0.,.6,1.))),np.ones(X.shape,bool),'Lezíria')
    o = np.tile(oo,(len(ss),1)).ravel()+.4*ruido(x,d,2.2,1)
    marcas(ob,Terra=1-suave((o-.4)/.6),Lama=1-suave((o+.1)/.5),Seco=np.full(len(x),.6),Pista=np.zeros(len(x)))
    s0, s1 = LONGE.onde(-38.), LONGE.onde(-5.2)
    q = city_parts()

    def faixa(o0, o1, h0, h1, m, a=s0, b=s1, passo=.8):
        """A strip along the shore between the offsets o0 and o1, at the heights h0 and h1."""
        borda = lambda s, o, h: (*LONGE.at(s,o)[:2],float(chao(LONGE.at(s,o)[1]))+h)
        w = passos(a,b,passo)
        for s,t in zip(w,w[1:]):
            q.face([borda(s,o0,h0),borda(t,o0,h0),borda(t,o1,h1),borda(s,o1,h1)],m)

    faixa(-.02,.0,-.55,.17,'Pedra')
    faixa(.0,.26,.17,.17,'Pedra')
    faixa(.26,1.7,.12,.12,bd._matter('cdbfa6',.06))
    faixa(1.7,3.1,.1,.1,'Balastro',s0,LONGE.onde(38.),1.2)
    for o in (2.02,2.22,2.58,2.78):
        faixa(o,o+.05,.14,.14,'Aço escuro',s0,LONGE.onde(38.),1.2)
    pronto(q,'Cais e linha do Norte')


def comboio():
    """A suburban train between the station and the bridge."""
    q, s = city_parts(), LONGE.onde(-9.2)
    for i in range(4):
        x, d, a = LONGE.at(s-2.16*i,2.68)
        p = Peca(q,x,d,float(chao(d))+.14,a)
        p.block(0,0,.27,2.08,.3,.4,'Branco')
        p.block(0,0,.15,2.1,.312,.12,'Vermelho')
        p.block(0,0,.34,1.9,.316,.13,'smoke')
        p.block(0,0,.5,1.9,.22,.06,'b9bec2')
        for e in (-.7,.7):
            p.block(e,0,.03,.4,.24,.08,'Pneu')
    pronto(q,'Comboio')


def estacao():
    """The station: a white house of two floors with a blue tiled base, and long platform roofs."""
    q = city_parts()
    x, d, a = LONGE.at(LONGE.onde(-14.3),3.7)
    p, telha = Peca(q,x,d,float(chao(d)),a,.84), bd._matter('a8573c',.06)
    p.block(0,0,.7,4.2,1.1,1.4,'Cal')
    p.block(0,0,.2,4.23,1.13,.4,'Azul da casa')
    for e in (-2.9,2.9):
        p.block(e,0,.45,1.7,1.,.9,'Cal')
        p.block(e,0,.14,1.73,1.03,.28,'Azul da casa')
        rings(p,[[(e+s_*(.95-r),t*(.62-r),w) for s_,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for r,w in ((0.,.9),(.56,1.3))],telha)
    rings(p,[[(s_*(2.25-r),t*(.68-r),w) for s_,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for r,w in ((0.,1.4),(.6,1.9))],telha)
    for j in range(7):
        p.block(-1.8+.6*j,-.56,1.02,.24,.04,.42,'Janela' if j%3 else 'smoke')
        p.block(-1.8+.6*j,-.56,.4,.28,.04,.6,'smoke')
    p.block(0,-1.24,.72,7.6,.7,.07,'b8b2a6')
    for j in range(9):
        p.block(-3.6+.9*j,-1.1,.36,.06,.06,.7,'Ferro')
    pronto(q,'Estação')


def praca():
    """The bullring: a round, brick red house with two rows of white arches and a sanded ring."""
    q = city_parts()
    x, d = na_vila(-19.3,1.02)
    z, n, R = vila.ground(x,d), 32, 3.1
    p = Peca(q,x,d,z-.1,.12)
    volta = lambda r, w: [(r*cos(tau*i/n),r*sin(tau*i/n),w) for i in range(n)]
    rings(p,[volta(R,0.),volta(R,1.75)],'b5492f',False)
    rings(p,[volta(R+.06,1.75),volta(R+.09,1.86),volta(R-.05,1.96)],'Cal',False)
    rings(p,[volta(R+.04,.86),volta(R+.04,.94)],'Cal',False)
    rings(p,[volta(R+.05,0.),volta(R+.05,.16)],'Cal',False)
    rings(p,[volta(R-.02,1.92),volta(R-1.05,1.72)],bd._matter('a8573c',.06),False)
    rings(p,[volta(R-1.05,1.72),volta(R-1.05,1.05),volta(1.35,.3),volta(1.35,.12)],'d9cbb2',False)
    p.face(volta(1.38,.16),'Areia clara')
    rings(p,[volta(1.5,.42),volta(1.36,.42)][::-1],'Vermelho',False)
    for i in range(n):
        a = tau*(i+.5)/n
        if sin(a) < .35:
            for w,h,m in ((.2,.5,'smoke'),(1.06,.5,'Janela' if i%3 else 'smoke')):
                e = .115 if w < 1. else .1
                k = Peca(p,(R+.03)*cos(a),(R+.03)*sin(a),w,a+pi/2)
                k.block(0,0,h/2,2.7*e,.05,h+.1,'Cal')
                k.block(0,-.02,h/2-.01,2*e,.06,h-.04,m)
    k = Peca(p,R*cos(-1.3),R*sin(-1.3),0.,-1.3+pi/2)
    k.block(0,-.1,1.1,1.1,.4,2.2,'Cal')
    k.block(0,-.32,.45,.46,.04,.9,'Vermelho')
    k.block(0,-.32,1.5,.5,.04,.42,'smoke')
    k.face([(-.62,-.32,2.2),(.62,-.32,2.2),(0.,-.32,2.62)],'Cal')
    pronto(q,'Praça de toiros')
    vila.reserve(x,d,2*R+.8,2*R+.8)


def biblioteca():
    """The white library on the quay with its scattered windows."""
    q = city_parts()
    x, d, a = LONGE.at(LONGE.onde(-10.4),4.3)
    p = Peca(q,x,d,float(chao(d)),a)
    rings(p,[[(-1.1,-.62,0.),(1.1,-.62,0.),(1.1,.62,0.),(-1.1,.62,0.)],[(-1.2,-.7,2.5),(1.02,-.6,2.1),(1.02,.6,2.1),(-1.2,.7,2.5)]],'Branco')
    r = Random(4)
    for j in range(5):
        for i in range(5):
            if r.random() < .62:
                e, w = -.86+.43*i+r.uniform(-.06,.06), .3+.42*j
                if w < 2.1-.1*i:
                    p.block(e,-.655-.018*j,w,.2,.05,.16,'Janela' if r.random() < .6 else 'smoke')
    pronto(q,'Biblioteca')
    vila.reserve(x,d,2.8,1.9,a)


cais()
comboio()
estacao()
praca()
biblioteca()
x, d = na_vila(-13.,1.32)
vila.put(bd.church(4.1,1,wall='white',trim='stone',head='pyramid',cap='redtile',roof='redtile',storeys=3),x,d,.5,name='Igreja matriz',flood=.3)
x, d = na_vila(-7.9,1.62)
vila.put(bd.church(2.5,1,wall='white',trim='stone',head='dome',cap='white',roof='redtile',storeys=2,clock=False),x,d,-.4,name='Capela',flood=.25)


def bairro(x, d):
    """Old town at the quay, flats behind it, houses in gardens up the slope and farmland above and upstream."""
    u, v = float(x*escala(d)), float(np.interp(d,DS,VC))
    t = sorte.random()
    if u < -4.6:
        if v < 1.35:
            return 'old' if t < .62 else 'quarter'
        if v < 1.9:
            return 'quarter' if t < .4 else 'villas' if t < .82 else 'estate' if t < .92 else 'park'
        if v < 2.32:
            return 'villas' if t < .5 else 'copse' if t < .7 else 'field'
        return 'field' if t < .6 else 'copse' if t < .82 else 'villas'
    if 11. < u < 16. and v < 1.7:
        return 'industry' if t < .5 else 'villas' if t < .75 else 'copse'
    if u < 3. and v < 1.5:
        return 'villas' if t < .3 else 'copse' if t < .5 else 'field'
    return 'field' if t < .64 else 'copse' if t < .84 else 'villas'


def arvores():
    """Trees of the promenade, and willows and poplars on the shore upstream."""
    r = Random(8)
    for u in np.arange(-24.,-5.4,.62):
        x, d, _ = LONGE.at(LONGE.onde(u+r.uniform(-.1,.1)),1.15)
        vila.tree(x,d,r.uniform(.26,.36))
    for u in np.arange(-4.6,24.,.34):
        if ruido(u*2.,0.,2.4,0) > -.3:
            for o in (r.uniform(.5,1.2),r.uniform(3.5,5.)):
                if r.random() < .8:
                    x, d, _ = LONGE.at(LONGE.onde(u),o)
                    vila.tree(x,d,r.uniform(.3,.56))


arvores()
vila.fill(kinds=bairro,where=lambda x,d: LONGE.perto(x,d) > 3.4,fit=True,drape=True,paving='a69a8a',lawn='7d9152',lamps=5,glow=.4,roofs=('b5573a','a34a33','c06a48','9a5540'),
          walls=('f6f1e6','f3e9d6','f0dcc0','f1e2b8','e6d8d2','dfe6e6'),trees=('5b7444','7b9454','466238','93a563'),crops=('8fa355','c9b862','a9ad5b','7a9a4e','b8a55c','9aa863'),leafy=.58,rise=.2,roof=('hip','gable','flat'),
          floors=(2,3,3,4),old=('gable','gable','gabled'),slabs=(5,6,7),pines=.2,cypress=.06)
vila.stats()

group('12  •  Colinas')
perto = bd.hills('Monte Gordo',[(-34,1.9),(-27,2.4),(-21,2.75),(-16.5,2.9),(-12.6,2.35),(-9,1.5),(-5.6,.95),(-2,.75),(2,1.05),(5.4,1.3),(9,.95),(13,.5),(19,.35),(34,.3)],d=126.,foot=FUNDO-.001,haze=.2,woods=('4b6a3c','8a9c55'),lights=60)
meio = bd.hills('Serra de Arruda',[(-34,2.4),(-20,2.5),(-11,2.),(-7,1.9),(-3,2.15),(1,2.4),(5,2.2),(9.5,1.9),(14,1.35),(19,1.),(34,.8)],d=158.,foot=FUNDO-.002,haze=.4,woods=('56705a','7f8f62'),seed=4)
bd.mountains('Montejunto',[(-34,1.6),(-12,1.7),(0,2.),(7,2.15),(10.,2.6),(12.4,3.05),(15.,3.15),(18.,2.85),(20.4,2.1),(24,1.5),(34,1.2)],d=194.,foot=FUNDO-.003,haze=.58,rugged=.45,soft=True,treeline=.8,seed=6)


def no_alto():
    """Wind turbines on the middle ridge, two old windmills and a chapel on the near hills."""
    for i,u in enumerate((-13.8,-11.9,-1.2,.8,2.7,8.9,10.8,12.7)):
        x, d, z = meio.crest(u)
        bd.put(bd.turbine(2.3,angle=.3+.7*i),'Aerogerador',x,d,z-.08,0.,haze=.16,paint=True,scale=1/lens.scale(d))
    for u,k in ((-17.6,.62),(-16.5,.62)):
        x, d, z = perto.crest(u)
        q = city_parts()
        lathe(q,0,0,[(-.2,.3),(.62,.25)],'Cal',12)
        lathe(q,0,0,[(.62,.29),(.92,.03)],'8c4c3a',12)
        for j in range(4):
            a = .5+j*pi/2
            q.tube((0,-.3,.6),(.62*cos(a),-.34,.6+.62*sin(a)),.018,'Madeira',n=3)
            q.face([(.2*cos(a),-.35,.6+.2*sin(a)),(.6*cos(a),-.35,.6+.6*sin(a)),(.56*cos(a+.42),-.35,.6+.56*sin(a+.42))],'Vela')
        bd.put(q,'Moinho',x,d,z,.3,haze=.12,paint=True,scale=1.25*k/lens.scale(d)/.62)
    x, d, z = perto.crest(5.2)
    bd.put(bd.church(.86,1,wall='white',head='pyramid',cap='white',roof='redtile',storeys=1,clock=False),'Ermida',x,d,z-.05,.6,haze=.26,flood=.3,paint=True,scale=1/lens.scale(d))


no_alto()

# --- On the river ---------------------------------------------------------------------------------------------------------

group('13  •  Barcos')


def gente(q, camisa, calca='3d4450', chapeu=None, maos=None, sentado=False, z=0.):
    """A person of 1.75 m who looks along u. maos are the places of both hands."""
    j = z+(.42 if sentado else .84)
    for v in (-.11,.11):
        if sentado:
            membro(q,((0,v,j+.06),(.42,v,j+.08),(.5,v,j-.38)),(.1,.09,.06),calca,5)
        else:
            membro(q,((0,v,j+.06),(.03,1.2*v,j-.4),(0,1.3*v,z)),(.1,.075,.06),calca,5)
    membro(q,((0,0,j),(0,0,j+.3),(0,0,j+.54),(0,0,j+.62)),((.15,.11),(.17,.12),(.21,.12),(.08,.07)),camisa,8)
    for i,v in enumerate((-1,1)):
        m = (maos or ((.3,-.28,j+.08),(.2,.3,j+.02)))[i]
        membro(q,((0,.22*v,j+.52),tuple((a+b)/2+c for a,b,c in zip((0,.22*v,j+.52),m,(0,.07*v,-.05))),m),(.065,.055,.045),camisa,5)
    membro(q,((0,0,j+.6),(.01,0,j+.72),(.02,0,j+.84),(.01,0,j+.93)),(.06,.1,.105,.05),'Pele',7)
    if chapeu:
        lathe(q,0,0,[(j+.85,.25),(j+.87,.25),(j+.88,.14),(j+1.,.1)],chapeu,9)


def casco(q, perfis, faixas):
    """A hull from sections (u, half beam, height of the rail, depth). faixas are bands (from, to, material) between keel and rail."""
    for a,b,m in faixas:
        for s in (-1,1):
            rows = []
            for u,l,h,f in perfis:
                ponto = lambda t: (u,s*l*(1-(1-t)**2.6*.62),-f+(h+f)*t)
                rows.append([ponto(a),ponto(b)])
            fs = [(2*i,2*i+1,2*i+3,2*i+2)[::s] for i in range(len(rows)-1)]
            q.add([p for r in rows for p in r],fs,m)


def vela(q, cantos, barriga, m='Vela', n=9):
    """A sail between four corners that swells sideways, with both of its sides."""
    P = [np.array(p,float) for p in cantos]
    pts = []
    for i in range(n+1):
        for j in range(n+1):
            s, t = i/n, j/n
            p = P[0]*(1-s)*(1-t)+P[1]*s*(1-t)+P[2]*s*t+P[3]*(1-s)*t
            pts.append(p+np.array((0.,barriga*4*s*(1-s)*sqrt(max(0.,t*(1-t))*4)*.7+barriga*sin(pi*s)*.3,0.)))
    fs = [(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]
    q.add([tuple(p.tolist()) for p in pts],fs,m)
    q.add([tuple((p+np.array((0.,-.05,0.))).tolist()) for p in pts],[f[::-1] for f in fs],m)


def varino():
    """A flat-bottomed Tagus barge under a gaff sail, with flowers painted on its high bow."""
    e, y, curso = BARCOS['varino'][:3]
    q = Real(e,y,curso,1.52)
    perfis = [(-9.6,1.1,2.9,.1),(-8.8,2.,2.5,.5),(-6.5,2.7,2.,.6),(-2.,3.,1.65,.6),(3.,2.9,1.7,.6),(6.6,2.3,2.2,.6),(8.8,1.3,3.1,.3),(10.2,.36,4.3,-.8),(10.9,.06,5.2,-2.2)]
    casco(q,perfis,((0.,.5,'Breu'),(.5,.64,'Vermelho'),(.64,.84,'Verde'),(.84,.93,'Amarelo'),(.93,1.,'Branco')))
    q.face([(u,-l*.95,h-.35) for u,l,h,f in perfis[:-1]]+[(u,l*.95,h-.35) for u,l,h,f in perfis[:-1]][::-1],'Madeira')
    r = Random(3)
    for u,w in ((6.9,1.55),(7.7,1.9),(8.5,2.35),(9.3,2.95)):
        for s in (-1,1):
            l = float(np.interp(u,[p[0] for p in perfis],[p[1] for p in perfis]))
            for j in range(6):
                a = tau*j/6
                q.block(u+.2*cos(a),s*(l*.99+.02),w+.2*sin(a),.17,.1,.17,('Vermelho','Amarelo','Branco')[int(u*3)%3])
            q.block(u,s*(l*.99+.04),w,.15,.12,.15,'Amarelo')
    q.block(-6.2,0,2.35,3.,3.2,1.,'Madeira')
    q.block(-6.2,0,2.93,3.3,3.5,.16,'Verde')
    for u in (-2.6,-1.2,.2,1.6):
        for v in (-1.2,0.,1.2):
            q.tube((u-.55,v,1.95),(u+.55,v,1.95),.5,'Madeira velha' if u < 0 else 'Couro',n=9)
    q.tube((3.4,0,1.2),(2.5,0,18.),.26,'Madeira',.13,8)
    q.tube((2.95,0,9.6),(-6.6,0,17.6),.14,'Madeira',.09,6)
    q.tube((3.2,0,3.6),(-8.6,0,3.5),.15,'Madeira',.1,6)
    vela(q,((3.05,0,3.9),(-8.4,0,3.8),(-6.4,0,17.3),(2.8,0,9.8)),1.5)
    vela(q,((10.4,0,4.9),(3.6,0,3.6),(2.75,0,14.6),(2.85,0,14.8)),.9)
    for a,b in (((10.8,0,5.1),(2.6,0,16.2)),((-9.2,1.2,2.8),(2.55,0,17.4)),((-9.2,-1.2,2.8),(2.55,0,17.4)),((3.,2.8,1.8),(2.6,0,15.4)),((3.,-2.8,1.8),(2.6,0,15.4))):
        q.tube(a,b,.045,'Breu',n=3)
    for a,b,m in ((-.6,1.5,'Breu'),(1.5,2.5,'Verde'),(2.5,3.,'Vermelho')):
        for s in (-1,1):
            q.face([(-9.66,.08*s,a),(-10.9+.1*a,.08*s,a),(-10.9+.1*b,.08*s,b),(-9.66,.08*s,b)][::s*-1],m)
    q.tube((-10.3,0,3.),(-7.4,.3,3.5),.09,'Madeira',n=5)
    q.face([(2.52,0,17.9),(2.52,0,16.7),(.6,.25,16.9),(.6,.25,17.8)],'Verde')
    q.face([(2.52,-.03,17.9),(.6,.22,17.8),(.6,.22,16.9),(2.52,-.03,16.7)],'Verde')
    gente(Peca(q,-7.5,.7,1.9,.2,1.35),'f0e9da','2f4f86','Vermelho',maos=((.5,-.3,1.1),(.5,.25,1.1)))
    gente(Peca(q,5.4,-1.,1.6,2.6,1.35),'3f6d9a','4a4038','Verde')
    gente(Peca(q,-3.9,-1.6,1.4,.8,1.35),'Vermelho','e8e0d0','Madeira')
    pronto(q,'Varino')
    luzes.append(('Varino',q.ponto(-6.8,3.2,4.),15.,.08,'ffcf90',None))


def bateira(name, e, y, curso, tom, faixa, k=1.9, rede=True):
    """The slender boat of the Avieiros, both ends turned up. One rows, the other pays out the net."""
    q = Real(e,y,curso,k)
    perfis = [(-3.9,.05,1.5,-.9),(-3.3,.42,1.08,-.2),(-2.,.78,.74,.2),(0.,.92,.62,.25),(2.,.78,.76,.2),(3.4,.4,1.16,-.2),(4.1,.05,1.75,-1.1)]
    casco(q,perfis,((0.,.55,tom),(.55,.8,faixa),(.8,1.,'Branco')))
    q.face([(u,-l*.9,max(.22,h-.5)) for u,l,h,f in perfis[1:-1]]+[(u,l*.9,max(.22,h-.5)) for u,l,h,f in perfis[1:-1]][::-1],'Madeira')
    gente(Peca(q,1.1,0,.32,pi,1.25),'f0e9da','4a4038','Palha',maos=((.55,-.5,.75),(.55,.5,.75)),sentado=True)
    for s in (-1,1):
        q.tube((.45,.62*s,1.12),(-.9,3.1*s,.02),.05,'Madeira',.05,4)
        q.block(-.98,3.24*s,0.,.3,.5,.05,'Madeira')
    if rede:
        gente(Peca(q,-1.9,0,.3,pi-.25,1.25),'Azul','6d5a44','Vermelho',maos=((.42,-.24,.86),(.46,.2,.8)))
        lathe(q,-2.75,0,[(.3,.42),(.62,.34),(.74,.1)],'5d8a7c',9)
    pronto(q,name)


def lancha():
    e, y, curso = BARCOS['lancha'][:3]
    q = Real(e,y,curso,1.5)
    casco(q,[(-4.6,1.5,1.3,.3),(-1.,1.7,1.3,.3),(2.6,1.2,1.5,.2),(4.8,.06,1.9,-.5)],((0.,.55,'Azul'),(.55,1.,'Branco')))
    q.face([(-4.6,-1.4,1.),(-1.,-1.6,1.),(2.6,-1.1,1.2),(4.6,0,1.6),(2.6,1.1,1.2),(-1.,1.6,1.),(-4.6,1.4,1.)],'Branco')
    q.block(-.4,0,1.8,2.6,2.2,1.3,'Branco')
    q.block(-.3,0,2.05,2.7,2.3,.5,'smoke')
    pronto(q,'Lancha')
    # Two buoys that mark the fairway.
    for e,y,m in ((-98.,512.,'Verde'),(34.,520.,'Vermelho')):
        q = Real(e,y,0.,1.7)
        lathe(q,0,0,[(-.4,1.1),(.7,1.1),(.9,.5),(3.2,.28),(3.3,.02)],m,10)
        lathe(q,0,0,[(3.3,.3),(3.8,.3)],'Farolim' if m == 'Vermelho' else 'Candeeiro',6)
        pronto(q,'Boia')


def gaivota(q, asa=.3, tom='f7f4ec', ponta='6d7276'):
    membro(q,((-.62,0,0),(-.3,0,0),(.12,0,.02),(.42,0,.05)),((.02,.02),(.12,.1),(.13,.12),(.04,.05)),tom,6)
    for s in (-1,1):
        a, b, c, e = (.24,s*.08,.05), (-.22,s*.08,.05), (.2,s*.72,.05+asa), (-.14,s*.72,.05+asa)
        f, g = (-.02,s*1.42,.05+.7*asa), (-.16,s*1.36,.05+.72*asa)
        for t in (1,-1):
            q.face([a,c,e,b][::t],tom)
            q.face([c,f,g,e][::t],ponta)


varino()
bateira('Bateira avieira',*BARCOS['bateira'][:3],'Azul','Amarelo')
lancha()
q = city_parts()
for i,(u,v,d) in enumerate(((-9.4,-1.2,4.),(-8.3,-.6,8.),(4.9,-1.4,6.),(6.4,-.7,10.),(-2.9,-2.4,-2.),(13.9,-1.,8.))):
    x, z = lens.at(u,.5-v/lens.rise,d)
    gaivota(Peca(q,x,d,z,(.4,2.6,.1,3.,.8,2.4)[i],.2),(.3,.1,-.12,.36,.24,.05)[i])
pronto(q,'Gaivotas')


# --- The rice fields and the ditch ----------------------------------------------------------------------------------------

group('14  •  Arrozal e vala')
OCUPADO = []                                # circles (x, d, r) without grass
CX, CD = 5, 4                               # fields across and in depth


def talhao(s, t):
    """A place in the rice fields: s from the ditch to the left, t from the front to the dike."""
    (a,b,c,e) = (np.array(p,float) for p in ARROZAL)
    return (a*(1-t)+b*t)*(1-s)+(e*(1-t)+c*t)*s


def arrozal():
    q, lama = city_parts(), city_parts()
    for i in range(CX):
        for j in range(CD):
            n = 5
            g = [[talhao((i+a/n)/CX,(j+b/n)/CD) for b in range(n+1)] for a in range(n+1)]
            for a in range(n):
                for b in range(n):
                    q.face([(float(p[0]),float(p[1]),float(chao(p[1]))-.13) for p in (g[a][b],g[a][b+1],g[a+1][b+1],g[a+1][b])],'Água do arrozal')
    pronto(q,'Arrozal • água')
    # Low banks between the fields, wide enough to walk on.
    def talude(p0, p1, l, baixo=0.):
        pts = [p0+(p1-p0)*k/16 for k in range(17)]
        t = unit(p1-p0)
        n = np.array((-t[1],t[0]))
        rows = []
        for k,p in enumerate(pts):
            z, o = float(chao(p[1]))-baixo, .05*sin(2.1*k+p[0])
            rows.append([(float(p[0]+n[0]*(w+o)),float(p[1]+n[1]*(w+o)),z+h) for w,h in ((-l-.2,-.3),(-l,.04),(-.4*l,.1),(.4*l,.1),(l,.04),(l+.2,-.3))])
        return rows
    for i in range(CX+1):
        loft(lama,talude(talhao(i/CX,-.01),talhao(i/CX,1.01),.34 if i in (0,CX) else .24),'Lezíria',fechado=False)
    for j in range(CD+1):
        loft(lama,talude(talhao(0.,j/CD),talhao(1.,j/CD),.34 if j in (0,CD) else .24,.025),'Lezíria',fechado=False)
    ob = pronto(lama,'Farm parcels',True)
    marcas(ob,Terra=np.zeros(len(ob.data.vertices)),Lama=np.zeros(len(ob.data.vertices)),Seco=np.full(len(ob.data.vertices),.3),Pista=np.zeros(len(ob.data.vertices)))


def agua_da_vala():
    q, ss = city_parts(), np.arange(0.,VALA.lung+.2,.7)
    for a,b in zip(ss,ss[1:]):
        f = []
        for s,o in ((a,-1),(a,1),(b,1),(b,-1)):
            x, d, _ = VALA.at(s,o*(float(largura(VALA.at(s)[1]))+.5))
            f.append((x,d,float(chao(d))-.42))
        q.face(f[::-1],'Água da vala')
    pronto(q,'Vala • água')


def comporta():
    """The sluice at the foot of the dike: a wooden gate between two posts, with its spindle and a footbridge."""
    x, d, a = VALA.at(VALA.lung-1.1)
    q = city_parts()
    p = Peca(q,x,d,float(chao(d)),a-pi/2,.66)
    for s in (-1,1):
        p.block(1.5*s,.1,.25,.5,2.2,2.2,'Betão')
        p.block(1.2*s,-.75,1.35,.24,.24,3.,'Madeira')
    p.block(0,-.75,2.9,3.1,.3,.28,'Madeira')
    p.block(0,-.75,2.3,2.7,.16,.16,'Madeira velha')
    for j in range(5):
        p.block(-.88+.44*j,-.75,.55,.4,.14,1.9,('Madeira velha','Madeira')[j%2])
    p.block(0,-.86,1.1,2.2,.1,.18,'Ferro')
    p.tube((0,-.75,1.4),(0,-.75,3.6),.06,'Ferro',n=6)
    for j in range(8):
        b = tau*j/8
        p.tube((0,-.75,3.5),(.42*cos(b),-.75+.42*sin(b),3.5),.03,'Vermelho',n=3)
        p.tube((.42*cos(b),-.75+.42*sin(b),3.5),(.42*cos(b+tau/8),-.75+.42*sin(b+tau/8),3.5),.05,'Vermelho',n=4)
    p.block(0,.1,1.44,3.9,.95,.12,'Madeira')
    for s in (-1.8,0.,1.8):
        p.block(s,.52,1.95,.1,.1,1.,'Madeira')
    p.block(0,.52,2.42,3.9,.08,.1,'Madeira')
    pronto(q,'Comporta')
    OCUPADO.append((x,d,1.6))


arrozal()
agua_da_vala()
comporta()


# --- The farm -------------------------------------------------------------------------------------------------------------

group('15  •  Casal da lezíria')


def duas_aguas(q, a, b, w0, w1, m, beira=.35):
    """A gabled roof with its ridge along u, as a slab with thickness."""
    s = (w1-w0)/b
    A, B, y0 = a+beira, b+beira, w0-beira*s
    for z,vira in ((0.,1),(-.16,-1)):
        q.face([(-A,-B,y0+z),(A,-B,y0+z),(A,0,w1+z),(-A,0,w1+z)][::vira],m if vira > 0 else 'Madeira')
        q.face([(A,B,y0+z),(-A,B,y0+z),(-A,0,w1+z),(A,0,w1+z)][::vira],m if vira > 0 else 'Madeira')
    for s_ in (-1,1):
        q.face([(-A,s_*B,y0-.16),(A,s_*B,y0-.16),(A,s_*B,y0),(-A,s_*B,y0)][::-s_],'Cal')
        for t in (-1,1):
            q.face([(t*A,s_*B,y0-.16),(t*A,0,w1-.16),(t*A,0,w1),(t*A,s_*B,y0)][::-s_*t],'Cal')
    q.tube((-A,0,w1+.05),(A,0,w1+.05),.13,'Telha',n=6)


def vao(q, u, w, l, h, v, porta=False, tom='Azul da casa'):
    """A window or a door in the wall at v that faces -v, with the painted frame of the region."""
    q.block(u,v-.03,w+h/2,l+.34,.1,h+.34,tom)
    if porta:
        q.block(u,v-.07,w+h/2-.08,l,.08,h,'Verde')
        q.block(u,v-.12,w+.78*h,.5*l,.04,.26*h,'Janela')
    else:
        q.block(u,v-.07,w+h/2,l,.08,h,'Janela')
        q.block(u+.05*l,v-.11,w+h/2,.07,.06,h,'Branco')
        q.block(u,v-.1,w+.57*h,l,.05,.07,'Branco')
        for s in (-1,1):
            q.block(u+s*(.75*l+.12),v-.1,w+h/2,.5*l,.08,h+.06,'Verde')


def casa():
    """The white farmhouse with its blue foot, a tall chimney and a stork's nest."""
    x, d = lugar(7.1,-7.3)
    q = city_parts()
    p = Peca(q,x,d,altura(x,d)-.02,.2,.6)
    a, b, h, c = 4.6, 2.7, 2.75, 4.3
    p.block(0,0,h/2,2*a,2*b,h,'Cal')
    p.block(0,0,.31,2*a+.08,2*b+.08,.62,'Azul da casa')
    for s in (-1,1):
        p.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,c-.12)],'Cal')
    duas_aguas(p,a,b,h,c,'Telha')
    vao(p,-3.1,1.05,.8,1.,-b)
    vao(p,-.9,.05,.95,2.05,-b,True)
    vao(p,1.3,1.05,.8,1.,-b)
    vao(p,3.3,1.05,.8,1.,-b)
    k = Peca(p,0,0,0,-pi/2)
    vao(k,0,1.1,.8,.95,-a)
    p.block(-3.1,.7,4.3,1.1,.8,2.,'Cal')
    p.block(-3.1,.7,5.32,1.3,1.,.14,'Azul da casa')
    p.block(-3.1,.7,5.56,.8,.6,.34,'Cal')
    ninho(Peca(p,-3.1,.7,5.73),.72)
    # A lower kitchen with its oven at the back, a bench and flower pots at the front.
    p.block(5.9,.6,.95,2.8,3.4,1.9,'Cal')
    p.block(5.9,.6,.31,2.88,3.48,.62,'Azul da casa')
    p.add([(4.55,-1.4,2.),(7.6,-1.4,2.),(7.6,2.6,2.),(4.55,2.6,2.),(4.55,.6,2.9),(7.6,.6,2.9)],[(0,1,5,4),(2,3,4,5)],'Telha')
    for s,f in ((4.6,1),(7.3,-1)):
        p.face([(s,-1.1,1.9),(s,2.3,1.9),(s,.6,2.76)][::-f],'Cal')
    vao(p,5.9,.95,.7,.7,-1.1)
    p.block(-2.,-3.1,.42,1.7,.5,.12,'Cal')
    for s in (-.7,.7):
        p.block(-2.+s,-3.1,.18,.24,.46,.36,'Cal')
    for i,u in enumerate((-4.2,-.1,.35,2.3,4.3)):
        lathe(p,u,-3.05,[(0.,.16),(.36,.22)],'Telha',8)
        lathe(p,u,-3.05,[(.34,.2),(.56,.34),(.78,.24),(.86,.04)],('4d7a3c','5b8a42')[i%2],8)
        for j in range(7):
            t = 2.4*j
            p.block(u+.24*cos(t),-3.05+.24*sin(t),.62+.05*(j%3),.12,.12,.12,'Vermelho' if i%2 else 'e58aa0')
    pronto(q,'Casal • casa')
    luzes.append(('Casal',p.ponto(-.9,-3.4,2.5),7.,.07,'ffc070',None))
    luzes.append(('Casal',p.ponto(-3.4,-3.6,2.3),4.,.07,'ffc070',None))
    for u in (-3.,0.,3.,6.):
        OCUPADO.append((*p.ponto(u,0)[:2],2.1))


def ninho(q, r):
    """A stork's nest with its owners."""
    lathe(q,0,0,[(0.,.6*r),(.3,1.1*r),(.42,1.*r),(.36,.5*r)],'8a7350',11)
    for i in range(16):
        a = 2.4*i
        q.tube((r*cos(a),r*sin(a),.1+.02*(i%5)),(1.35*r*cos(a+.7),1.35*r*sin(a+.7),.24+.03*(i%4)),.03,'6f5a3e',n=3)
    cegonha(Peca(q,-.12,0,.32,2.7,1.05))
    cegonha(Peca(q,.3,.2,.32,.3,.92),deitada=True)


def cegonha(q, deitada=False, andar=0.):
    """A white stork, a metre high."""
    j = .1 if deitada else .52
    if not deitada:
        for s,e in ((-.05,andar),(.05,-andar)):
            membro(q,((-.02,s,j+.1),(.0+e,s,j-.2),(e*1.6,s,0)),(.03,.018,.016),'Vermelho',4)
    membro(q,((-.42,0,j+.08),(-.3,0,j+.14),(-.05,0,j+.2),(.16,0,j+.28),(.26,0,j+.36)),((.03,.03),(.1,.08),(.14,.13),(.11,.11),(.05,.06)),'f7f4ec',8)
    membro(q,((-.56,0,j+.05),(-.34,0,j+.13),(-.12,0,j+.21)),((.03,.02),(.105,.075),(.142,.08)),'Preto',7)
    membro(q,((.2,0,j+.32),(.3,0,j+.5),(.29,0,j+.68),(.34,0,j+.78)),(.06,.042,.038,.03),'f7f4ec',6)
    membro(q,((.28,0,j+.77),(.34,0,j+.8),(.42,0,j+.78)),(.03,.05,.03),'f7f4ec',6)
    q.tube((.38,0,j+.78),(.68,0,j+.7),.024,'Vermelho',.006,4)


def garca(q, curva=False):
    """A little egret on its dark legs."""
    for s in (-.04,.04):
        q.tube((0,s,.5),(.02*s,s,0),.015,'Preto',n=3)
    membro(q,((-.34,0,.46),(-.16,0,.53),(.04,0,.6),(.18,0,.68)),((.02,.02),(.08,.07),(.09,.1),(.035,.045)),'fbf9f2',7)
    linha = [(.14,0,.65),(.27,0,.79),(.18,0,.93),(.27,0,1.02)] if not curva else [(.14,0,.65),(.34,0,.72),(.44,0,.56),(.52,0,.4)]
    membro(q,linha,(.04,.032,.028,.034),'fbf9f2',5)
    a = linha[-1]
    q.tube(a,(a[0]+(.26 if not curva else .1),0,a[2]-(.03 if not curva else .22)),.02,'Preto',.005,3)


def cerca(q, linha, s0, s1, o=0., passo=1.9, k=1., tom='Madeira velha', varas=2):
    """Posts with rails along a line."""
    antes = None
    for s in passos(s0,s1,passo):
        x, d, _ = linha.at(s,o)
        z, h = altura(x,d), 1.25*k*float(porte(d))
        q.vertical(x,d,z-.1,z+h,.055*h,tom,.045*h,5)
        if antes:
            for j in range(varas):
                t = .45+.42*j
                q.tube((*antes[:2],antes[2]+t*antes[3]),(x,d,z+t*h),.035*h,tom,n=4)
        antes = x, d, z, h


def celeiro():
    """The barn with its arched gates, a haystack, a cart and a paddock."""
    x, d = lugar(16.2,-6.7)
    q = city_parts()
    p = Peca(q,x,d,altura(x,d)-.02,-.16,.6)
    a, b, h, c = 5.6, 2.9, 3., 4.7
    p.block(0,0,h/2,2*a,2*b,h,'Cal')
    p.block(0,0,.31,2*a+.08,2*b+.08,.62,'Azul da casa')
    for s in (-1,1):
        p.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,c-.12)],'Cal')
    duas_aguas(p,a,b,h,c,'Telha')
    for i,u in enumerate((-3.7,-1.2,1.3,3.8)):
        arco = [(u-.85,0.),(u+.85,0.)]+[(u+.85*cos(pi*j/8),1.45+.75*sin(pi*j/8)) for j in range(9)]
        fora = [(u-1.02,0.),(u+1.02,0.)]+[(u+1.02*cos(pi*j/8),1.45+.94*sin(pi*j/8)) for j in range(9)]
        p.face([(e,-b-.05,w) for e,w in fora],'Azul da casa')
        p.face([(e,-b-.08,w) for e,w in arco],'Verde' if i in (0,3) else '3a302a')
    pronto(q,'Casal • celeiro')
    for u in (-4.,-1.,2.,5.):
        OCUPADO.append((*p.ponto(u,0)[:2],2.2))
    q = city_parts()
    for i,(u,v) in enumerate(((13.1,-9.6),(14.3,-9.9),(13.6,-10.3))):
        x, d = lugar(u,v)
        k = Peca(q,x,d,altura(x,d),.4*i,.62)
        k.tube((-.7,0,.72),(.7,0,.72),.74,'Palha',n=14)
        OCUPADO.append((x,d,.6))
    pronto(q,'Casal • fardos')


casa()
celeiro()


# --- Horses, bulls and herdsmen -------------------------------------------------------------------------------------------

group('16  •  Manada')


def cavalo(q, tom='7c4a2a', crina='2b211c', pasto=False, passo=0., meias=False, alto=0.):
    """A Lusitano that looks along u, 1.6 m at the withers. pasto lowers its head to the grass, passo is the length of a step."""
    n = 11
    membro(q,((-.85,0,1.22),(-.8,0,1.21),(-.66,0,1.2),(-.42,0,1.2),(-.14,0,1.15),(.16,0,1.12),(.42,0,1.15),(.6,0,1.18),(.74,0,1.17),(.83,0,1.16),(.86,0,1.15)),
           ((.04,.08),(.16,.21),(.25,.3),(.285,.32),(.285,.325),(.29,.335),(.27,.35),(.235,.34),(.18,.28),(.1,.17),(.04,.07)),tom,n)
    if pasto:
        pescoco = ((.5,0,1.24),(.82,0,1.12),(1.08,0,.88),(1.24,0,.64)), ((.17,.3),(.125,.2),(.09,.145),(.07,.115))
        cabeca = ((1.19,0,.72),(1.28,0,.58),(1.36,0,.36),(1.43,0,.16),(1.45,0,.08)), ((.07,.09),(.1,.13),(.076,.1),(.06,.07),(.045,.05))
        nuca, topo = (1.2,.76), ((.62,0,1.47),(.92,0,1.28),(1.14,0,1.02),(1.24,0,.78))
    else:
        g = alto
        pescoco = ((.48,0,1.28),(.72,0,1.5+.3*g),(.93-.1*g,0,1.76+.6*g),(1.03-.16*g,0,1.95+g)), ((.17,.31),(.125,.225),(.092,.165),(.075,.13))
        cabeca = tuple((u-.16*g,0,w+g) for u,w in ((.97,1.99),(1.1,1.9),(1.28,1.7),(1.42,1.53),(1.46,1.48))), ((.07,.09),(.1,.14),(.076,.105),(.06,.07),(.045,.05))
        nuca, topo = (1.-.16*g,2.05+g), ((.5,0,1.57),(.68,0,1.74+.3*g),(.82-.1*g,0,1.95+.6*g),(.93-.16*g,0,2.08+g))
    membro(q,*pescoco,tom,n)
    membro(q,*cabeca,tom,9)
    membro(q,topo,((.035,.07),(.045,.1),(.045,.1),(.04,.07)),crina,6)
    for s in (-1,1):
        u, w = nuca
        q.tube((u,.06*s,w-.02),(u+.01,.085*s,w+.17),.04,tom,.008,4)
        for u0,w0,frente,fase in ((.5,1.02,True,s),(-.56,1.06,False,-s)):
            e = passo*fase
            v = .165*s if frente else .175*s
            if frente:
                perna, r = ((u0,v,w0),(u0+.02+.2*e,v,.8),(u0+.03+.62*e,v,.5),(u0+.01+.8*e,v,.26),(u0+.02+.95*e,v,.12)), ((.1,.15),(.08,.095),.058,.04,.048)
                casco_ = (u0+.03+.96*e,v,.12), (u0+.07+e,v,0.)
            else:
                perna, r = ((u0,v,w0),(u0+.05+.2*e,v,.8),(u0-.13+.6*e,v,.52),(u0-.1+.82*e,v,.27),(u0-.08+.95*e,v,.12)), ((.13,.22),(.1,.13),.064,.042,.048)
                casco_ = (u0-.07+.96*e,v,.12), (u0-.03+e,v,0.)
            membro(q,perna,r,tom,7)
            if meias:
                membro(q,(perna[-2],perna[-1],casco_[0]),(.047,.056,.056),'f1ece0',7)
            q.tube(*casco_,.055,'4a4038',.075,7)
    membro(q,((-.82,0,1.4),(-.95,0,1.3),(-1.02,0,1.),(-1.,0,.66),(-.97,0,.46)),(.045,.075,.095,.07,.015),crina,7)


def poldro(q, tom, crina, pasto=False):
    """A foal: a short body on long legs."""
    membro(q,((-.62,0,1.2),(-.56,0,1.2),(-.3,0,1.2),(.1,0,1.17),(.4,0,1.2),(.56,0,1.2),(.62,0,1.19)),((.05,.08),(.17,.21),(.2,.24),(.2,.24),(.19,.25),(.12,.18),(.04,.06)),tom,9)
    membro(q,((.36,0,1.3),(.56,0,1.55),(.72,0,1.82)),((.12,.2),(.09,.14),(.07,.1)),tom,8)
    membro(q,((.67,0,1.88),(.78,0,1.82),(.98,0,1.62),(1.06,0,1.54)),((.06,.08),(.09,.12),(.065,.08),(.04,.05)),tom,8)
    membro(q,((.34,0,1.5),(.5,0,1.73),(.64,0,1.94)),((.03,.05),(.035,.06),(.03,.05)),crina,5)
    for s in (-1,1):
        q.tube((.68,.05*s,1.92),(.7,.08*s,2.1),.04,tom,.008,4)
        for u0,t in ((.38,.06*s),(-.42,-.07*s)):
            membro(q,((u0,.12*s,1.1),(u0+.02,.12*s,.86),(u0+(-.08 if u0 < 0 else .02)+t,.12*s,.55),(u0+t,.12*s,.12)),((.09,.13),.07,.05,.038),tom,6)
            q.tube((u0+t,.12*s,.12),(u0+.03+t,.12*s,0.),.045,'4a4038',.06,6)
    membro(q,((-.6,0,1.34),(-.72,0,1.2),(-.72,0,.86)),(.04,.06,.02),crina,6)


TOIRO = ((-1.08,.04,1.06,1.2),(-1.03,.17,.93,1.34),(-.9,.26,.82,1.42),(-.68,.29,.76,1.43),(-.42,.285,.72,1.4),(-.12,.315,.64,1.39),(.18,.34,.58,1.41),(.44,.35,.55,1.47),(.66,.33,.56,1.54),(.86,.29,.62,1.56),(1.04,.22,.74,1.5),
         (1.16,.12,.9,1.36))                # sections of its body: place, half width, belly and back


def toiro(q, tom='Toiro preto', pose='', passo=.04, olhar=0., malhas=None):
    """A fighting bull: deep chest, a hump of muscle on the neck, light quarters and forward horns. pose is 'pasta' when it grazes and
    'deitado' when it lies in the grass. olhar turns its head. malhas gives the patches of a lead ox."""
    baixa = .52 if pose == 'deitado' else 0.
    p = Peca(q,0,0,-baixa)
    for i,(a,b) in enumerate(((0,4),(3,8),(7,12)) if malhas else ((0,12),)):
        parte = TOIRO[a:b]
        membro(p,[(u,0,(w0+w1)/2) for u,l,w0,w1 in parte],[(l,(w1-w0)/2) for u,l,w0,w1 in parte],malhas if i == 1 else tom,12,i != 1)
    f = Peca(p,.66,0,0,olhar)
    if pose == 'pasta':
        pescoco, cabeca = ((0,0,1.18),(.28,0,1.06),(.5,0,.84),(.64,0,.64)), ((.58,0,.75),(.7,0,.6),(.8,0,.4),(.85,0,.27),(.85,0,.19))
        a, b, frente, alto = .68, .76, .52, .12
    else:
        pescoco, cabeca = ((0,0,1.14),(.32,0,1.25),(.54,0,1.27),(.68,0,1.23)), ((.58,0,1.29),(.71,0,1.2),(.88,0,1.02),(.98,0,.89),(1.,0,.82))
        a, b, frente, alto = .64, 1.38, .34, .42
    membro(f,pescoco,((.25,.34),(.23,.29),(.18,.22),(.14,.17)),tom,11)
    membro(f,cabeca,((.13,.13),(.185,.18),(.145,.145),(.125,.11),(.08,.07)),malhas or tom,10)
    for s in (-1,1):
        membro(f,((a,.09*s,b),(a+.04*frente,.29*s,b+.03),(a+.35*frente,.43*s,b+.26*alto),(a+.82*frente,.41*s,b+.7*alto),(a+frente,.33*s,b+alto)),(.056,.052,.042,.026,.006),'Corno',6)
        membro(f,((a-.06,.14*s,b-.08),(a-.1,.29*s,b-.12),(a-.1,.41*s,b-.17)),((.03,.05),(.04,.08),(.01,.02)),tom,5)
    for s in (-1,1):
        if pose == 'deitado':
            membro(q,((.6,.2*s,.46),(.86,.27*s,.2),(.98,.29*s,.1),(.72,.3*s,.06),(.5,.3*s,.05)),((.12,.16),.1,.07,.055,.05),tom,7)
            membro(q,((-.76,.18*s,.5),(-.5,.34*s,.32),(-.22,.42*s,.13),(-.56,.45*s,.06),(-.8,.45*s,.05)),((.16,.22),(.13,.17),.075,.055,.05),tom,7)
            continue
        for u0,frente,fase in ((.66,True,s),(-.72,False,-s)):
            e, v = passo*fase, .2*s
            if frente:
                perna, r = ((u0,v,.95),(u0+.01+.2*e,v,.64),(u0+.01+.6*e,v,.4),(u0+.8*e,v,.2),(u0+.01+.95*e,v,.1)), ((.12,.2),(.095,.12),.07,.054,.06)
            else:
                perna, r = ((u0,v,1.),(u0+.05+.2*e,v,.7),(u0-.1+.6*e,v,.44),(u0-.07+.82*e,v,.22),(u0-.06+.95*e,v,.1)), ((.15,.27),(.115,.17),.072,.052,.058)
            membro(q,perna,r,tom,7)
            q.tube((perna[-1][0],v,.1),(perna[-1][0]+.04,v,0.),.064,'3a322c',.077,7)
    if pose == 'deitado':
        membro(p,((-1.02,0,1.36),(-1.14,.04,1.2),(-1.2,.18,.86),(-1.1,.36,.64),(-.92,.44,.58)),(.045,.04,.026,.05,.015),tom,6)
    else:
        membro(q,((-1.,0,1.38),(-1.11,0,1.28),(-1.13,.02,.8),(-1.12,.03,.5),(-1.1,.03,.32)),(.045,.04,.026,.06,.015),tom,6)
    if malhas:
        # The bell of a lead ox on its collar.
        membro(f,((.4,0,1.55),(.4,.24,1.26),(.42,0,.97),(.4,-.24,1.26),(.4,0,1.55)),(.035,)*5,'Couro',5)
        lathe(f,.43,0,[(.72,.1),(.95,.06)],'Amarelo',8)


def campino(q, tom, crina, passo=.16, vara=0., braco=None, meias=False, olhar=0.):
    """A herdsman in the saddle: red waistcoat, white sleeves, blue breeches, white stockings, green cap with a red edge and a long pole."""
    cavalo(q,tom,crina,False,passo,meias,.04)
    # Saddle with its fleece, girth, bridle and reins.
    loft(q,[[(u,v,w) for v,w in ((-.34,1.02),(-.31,1.34),(-.17,1.52+l),(.17,1.52+l),(.31,1.34),(.34,1.02),(.3,1.02),(.26,1.3),(.12,1.44+l),(-.12,1.44+l),(-.26,1.3),(-.3,1.02))] for u,l in ((-.42,.05),(-.2,0.),(.12,0.),(.26,.04))],'efe6d3')
    membro(q,((-.3,0,1.6),(-.1,0,1.55),(.1,0,1.56),(.22,0,1.66)),((.15,.05),(.17,.05),(.15,.05),(.1,.05)),'Couro',8)
    for s in (-1,1):
        q.tube((1.3,.07*s,1.72),(.4,.12*s,1.84),.014,'Couro',n=3)
        q.tube((1.02,.1*s,2.),(1.3,.085*s,1.64),.018,'Couro',n=3)
        # Leg: breeches, stocking, shoe and stirrup.
        membro(q,((-.04,.1*s,1.64),(.16,.27*s,1.56),(.31,.35*s,1.34),(.3,.36*s,1.24)),(.115,.115,.09,.08),'Azul',8)
        membro(q,((.31,.355*s,1.27),(.25,.37*s,1.08),(.18,.37*s,.88)),(.072,.074,.045),'fbf8f0',7)
        membro(q,((.12,.37*s,.84),(.24,.37*s,.84),(.37,.37*s,.81)),((.05,.05),(.055,.05),(.035,.03)),'Preto',6)
        q.tube((.2,.37*s,.78),(.1,.33*s,1.42),.018,'Couro',n=3)
    membro(q,((-.05,0,1.58),(-.05,0,1.7),(-.04,0,1.78)),((.18,.15),(.17,.14),(.165,.13)),'Vermelho',9)
    membro(q,((-.04,0,1.78),(-.02,0,1.92),(0,0,2.08),(.01,0,2.16)),((.165,.13),(.19,.135),(.2,.125),(.09,.08)),'b3262b',9)
    membro(q,((.1,0,1.8),(.125,0,1.98),(.09,0,2.13)),((.05,.03),(.06,.03),(.04,.03)),'fbf8f0',6)
    f = Peca(q,0,0,0,olhar)
    membro(f,((.01,0,2.12),(.02,0,2.2),(.03,0,2.31),(.02,0,2.42)),(.06,.085,.1,.07),'Pele',8)
    lathe(f,.02,0,[(2.355,.112),(2.4,.113)],'Vermelho',10)
    membro(f,((.02,0,2.39),(.0,0,2.48),(-.07,.02,2.54),(-.17,.06,2.48),(-.21,.08,2.36)),(.108,.1,.075,.05,.03),'Verde',8)
    lathe(f,-.215,.085,[(2.25,.02),(2.31,.045),(2.36,.02)],'Vermelho',6)
    mao = braco or (.34,-.4,1.86)
    for s,m in ((-1,mao),(1,(.4,.12,1.84))):
        meio = tuple((a+b)/2+c for a,b,c in zip((0,.2*s,2.07),m,(-.06,.09*s,-.08)))
        membro(q,((0,.17*s,2.08),(0,.22*s,2.04),meio,m),(.06,.075,.062,.045),'fbf8f0',7)
        membro(q,(m,(m[0]+.09,m[1],m[2]+.01)),(.045,.035),'Pele',6)
    # The pole points forward and up, or down to the herd.
    a, b = cos(vara), sin(vara)
    q.tube((mao[0]+.03-1.25*a,mao[1],mao[2]-1.25*b),(mao[0]+.03+2.35*a,mao[1],mao[2]+2.35*b),.03,'Madeira',.022,6)
    q.tube((mao[0]+.03+2.33*a,mao[1],mao[2]+2.33*b),(mao[0]+.03+2.5*a,mao[1],mao[2]+2.5*b),.02,'Ferro',.004,5)


def pousa(q, u, v, turn, k=1., livre=.9):
    """Axes for something that stands on the meadow at u and v in the frame, or on the dike when v is None. turn 0 looks to the right,
    a quarter turn away from the viewer."""
    x, d = lugar(u,v) if v is not None else DIQUE.at(DIQUE.onde(u),-.12)[:2]
    e = k*float(porte(d))
    OCUPADO.append((x,d,livre*.5*e))
    return Peca(q,x,d,altura(x,d)-.015,turn,e)


def rebanho():
    q = city_parts()
    # Two herdsmen on the dike before the shining river, one beside the herd, one in front and one with the mares on the left.
    campino(pousa(q,-7.2,None,.1,1.3),'d9d3c8','8f8a84',.12,1.22,(.3,-.36,1.9),olhar=-.5)
    campino(pousa(q,-3.75,None,.14,1.3),'6b3d24','231b18',.13,1.05,(.34,-.38,1.86),True)
    campino(pousa(q,7.,-13.9,2.8,1.1),'e4dfd4','a39d94',.1,.8,(.36,-.4,1.86),olhar=.4)
    campino(pousa(q,3.3,-20.9,2.86,1.04),'8a4f2b','2b1d17',.12,.95,(.34,-.4,1.88),True,olhar=.3)
    campino(pousa(q,-16.8,-21.8,.2,1.1),'3a2a22','1d1716',.1,1.1,(.32,-.38,1.88))
    pronto(q,'Campinos',True)
    q = city_parts()
    for u,v,t,pose,olhar,tom in ((-2.2,-12.2,2.75,'',.5,0),(1.3,-11.7,-2.6,'',0.,0),(4.6,-12.1,.35,'pasta',.2,0),(2.8,-14.2,3.4,'',.45,0),(-.6,-14.7,-.55,'deitado',.3,0),(5.9,-16.1,2.7,'pasta',0.,1),
                                 (2.1,-16.7,-2.5,'',.25,0),(-3.1,-17.1,.25,'',-.6,0),(8.,-17.9,3.35,'deitado',.55,0),(.2,-18.6,2.95,'pasta',.2,1),
                                 (-5.2,-20.6,.3,'',-.55,0),(-1.1,-20.9,2.65,'pasta',0.,0),(-3.6,-23.6,.4,'',.3,0),(8.4,-23.2,-2.75,'',-.2,0)):
        toiro(pousa(q,u,v,t),('Toiro preto','Toiro castanho')[tom],pose,.03+.02*(u > 3.),olhar)
    pronto(q,'Toiros',True)
    q = city_parts()
    for u,v,t,olhar in ((-3.2,-14.4,3.,.4),(7.4,-20.3,2.75,.3)):
        toiro(pousa(q,u,v,t,1.06),'9a4f2a','',.05,olhar,malhas='efe6d6')
    pronto(q,'Cabrestos',True)
    q = city_parts()
    for u,v,t,tom,crina,pasto,passo in ((1.2,-8.1,.2,'d6d0c5','8d8882',True,.04),(3.1,-8.8,3.,'6b3d24','201916',False,.05),(-.6,-9.4,2.8,'8a5230','2b1d17',True,.05),(2.6,-10.1,.5,'b9b3aa','6d6964',False,.06),(4.8,-9.9,2.7,'3c2a22','1b1615',True,.05),
                                        (17.4,-10.6,.4,'7c4a2a','2b211c',True,.05),(19.4,-11.7,2.9,'d9d3c8','8f8a84',False,.07),(-13.4,-19.6,2.8,'6b3d24','201916',True,.05),(-19.6,-23.2,.3,'c9c3b8','7d7872',True,.05),(18.2,-21.2,2.9,'5a3422','201916',True,.06),(21.4,-18.6,.3,'cfc9be','85807a',True,.05)):
        cavalo(pousa(q,u,v,t),tom,crina,pasto,passo,u > 3.)
    for u,v,t,tom in ((.2,-8.7,.1,'5a3a28'),(5.9,-10.4,2.9,'7a4a30'),(3.7,-10.7,.6,'4a3026'),(18.4,-10.2,.3,'5a3a28'),(-11.7,-20.4,.2,'6a4230'),(19.8,-20.9,2.8,'7a4a30')):
        poldro(pousa(q,u,v,t,.8),tom,'2b211c')
    pronto(q,'Éguas e poldros',True)


def aves():
    """Egrets in the rice and among the bulls, storks on the meadow."""
    q = city_parts()
    for u,v,t,c in ((-8.3,-9.4,.4,True),(-9.6,-11.3,2.8,False),(-7.6,-13.1,.2,True),(-10.6,-14.6,.6,False),(-12.6,-10.4,2.7,True),(-14.8,-13.6,.3,False),(-17.4,-9.3,3.,True),(-19.6,-12.4,.2,False),(-21.8,-14.8,.5,True),(-13.4,-15.6,2.9,False)):
        x, d = lugar(u,v)
        garca(Peca(q,x,d,float(chao(d))-.14,t,1.05*float(porte(d))),c)
    for u,v,t,c in ((3.4,-12.8,2.9,False),(-1.4,-16.4,.3,True),(4.4,-15.2,2.7,False),(-6.6,-18.9,.4,False),(-5.5,-15.9,.3,True),(.9,-21.4,.3,False),(-6.6,-22.9,.2,True)):
        garca(pousa(q,u,v,t,.95,.3),c)
    pronto(q,'Garças',True)
    q = city_parts()
    for u,v,t,a in ((-13.6,-24.2,.35,.09),(-12.,-23.6,.1,.05),(12.4,-12.6,2.8,.08),(10.6,-18.6,3.,.07)):
        cegonha(pousa(q,u,v,t,.98,.3),andar=a)
    pronto(q,'Cegonhas',True)


def lanternas():
    """Lanterns on wooden posts at the track, the sluice and the barn, so the herd can be seen at night."""
    q = city_parts()
    for x,d,forca in ((*CAMINHO.at(CAMINHO.onde(9.7),2.1)[:2],110.),(*CAMINHO.at(CAMINHO.onde(11.9),2.1)[:2],170.),(*lugar(-4.2,-8.2),60.),(*lugar(13.9,-8.7),80.)):
        p = Peca(q,x,d,altura(x,d)-.02,0.,float(porte(d)))
        p.vertical(0,0,-.1,2.9,.07,'Madeira velha',.055,6)
        p.tube((0,0,2.72),(-.5,0,2.86),.035,'Madeira velha',n=4)
        p.block(-.5,0,2.62,.2,.2,.28,'Candeeiro')
        lathe(p,-.5,0,[(2.76,.17),(2.9,.02)],'Ferro',6)
        luzes.append(('Lanterna',p.ponto(-.62,-.34,2.36),forca,.1,'ffc37c',None))
        OCUPADO.append((x,d,.25))
    pronto(q,'Lanternas')


rebanho()
aves()
lanternas()
q = city_parts()
cerca(q,CAMINHO,4.,CAMINHO.lung-4.,-2.1)
cerca(q,CAMINHO,4.,CAMINHO.lung-12.,2.1)
pronto(q,'Cercas')


# --- Planting -------------------------------------------------------------------------------------------------------------

group('17  •  Eucaliptos, pinheiros e caniços')
TONS = ('2f4a2b','456330','5d7f3a','7a9a49','9ab25a','b9c46c',           # 0-5 broad leaves and grass from dark to light
        '46604f','65826a','8ba488','aebf9f',                              # 6-9 eucalyptus
        '2c4a2c','42662f','5f8439','7fa04a',                              # 10-13 umbrella pine
        '6d8a44','93a653','c2b56f','8f6f52','c4a988',                     # 14-16 reeds, 17-18 their plumes
        '5c9438','83b34a')                                                # 19-20 young rice
folhas = Batch([foliage('Folha '+t,t) for t in TONS])
flores = Batch([foliage('Flor '+t,t) for t in ('f2c832','d8432e','fbf6ea','8a6cc0','e8a0b8')])
ramos, arte = city_parts(), np.random.default_rng(1932)
surface('Casca','6b594a',.9,texture=('45382c',(5.,5.,3.),.02))
surface('Casca clara','c3b49c',.85,texture=('8f7f6b',(3.,3.,9.),.012))
surface('Casca de pinheiro','8a5f45',.9,texture=('5b3b2a',(4.,4.,5.),.02))
CIMA = np.array((0.,0.,1.))


def junta(cantos, tons, lote=None):
    """Add leaves given as an array (n, 4, 3) in camera-local metres."""
    b = lote or folhas
    first, n = len(b.vs), len(cantos)
    p = cantos.reshape(-1,3)
    b.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    b.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+4*n,4))
    b.ids.extend(np.asarray(tons).tolist())


def roda(a):
    """Outward and sideways unit vectors for an array of angles."""
    return np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)


def ramagem(c, r, h, n, tons, fios=2, miolo=.3, queda=0.):
    """Sprigs of pointed leaves that spread from their centres c (m, 3), each r wide and h high. queda lets them hang."""
    m, tons = len(c), np.array(tons)
    a = arte.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1-2*(np.arange(n)+.5)/n)[None,:]+arte.uniform(-.1,.1,(m,n))
    out, side = roda(a)
    p, R, H, U = np.asarray(c)[:,None,:], np.asarray(r)[:,None,None], np.asarray(h)[:,None,None], u[...,None]
    ponta = p+out*R*np.sqrt(np.clip(1-.8*U*U,0,1))+CIMA*H*(U-queda)
    base = p+(ponta-p)*miolo
    meio, t = base+(ponta-base)*.52+CIMA*.1*H*(1-miolo), side*R*(1-.8*miolo)*arte.uniform(.2,.33,(m,n,1))
    junta(np.stack((base,meio-t,ponta,meio+t),-2).reshape(-1,4,3),np.where(u > .12,arte.choice(tons[1:],(m,n)),arte.choice(tons[:2],(m,n))).ravel())
    for _ in range(fios):
        q = p+(ponta-p)*arte.uniform(.35,1.05,(m,n,1))
        e = q+(out*.3+side*arte.choice((-.42,.42),(m,n,1))+CIMA*(arte.uniform(-.3,.24,(m,n,1))-.7*queda))*R
        w, k = unit(np.cross(e-q,CIMA))*R*arte.uniform(.1,.17,(m,n,1)), q+(e-q)*.6+CIMA*.05*R
        junta(np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,arte.choice(tons[1:],(m,n)),arte.choice(tons[:2],(m,n))).ravel())


def miolo_(x, d, z, h, r, jos, tom):
    """The dark heart of a crown. It keeps the light from shining straight through."""
    core = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            folhas.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],tom)
    folhas.face(core[2],tom)


EUCALIPTO, PINHEIRO, FREIXO = (6,7,7,8,9), (10,11,12,13), (0,1,2,3)


def eucalipto(x, d, h, inclina=0.):
    """A eucalyptus: a pale, slender stem that forks high up, with hanging leaves in loose tufts."""
    z = altura(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    X = lambda t: x+inclina*h*t*t+.012*h*sin(5.*t+x)
    for a,b in ((0.,.2),(.2,.4),(.4,.6),(.6,.8)):
        ramos.tube((X(a),d,z+a*h-.1*(a == 0)),(X(b),d,z+b*h),.021*h*(1-a),'Casca clara',.021*h*(1-b),7)
    k = int(np.clip(15+4.2*h,24,46))
    j = np.arange(k)
    t, a = .3+.68*(j+.5)/k, 2.39996*j+arte.uniform(0,tau)
    w = h*.17*np.sin(pi*np.clip((t-.2)/.86,0,1))**.7*arte.uniform(.55,1.2,k)
    c = np.stack(([X(q) for q in t]+w*np.cos(a),d+w*np.sin(a),z+h*t+.04*h*arte.uniform(-1,1,k)),1)
    for i in range(0,k,2):
        ramos.tube((X(max(.2,t[i]-.14)),d,z+h*max(.2,t[i]-.14)),tuple(c[i]),.007*h,'Casca clara',.003*h,4)
    ramagem(c,h*arte.uniform(.06,.092,k),h*arte.uniform(.055,.08,k),11,EUCALIPTO,2,.2,.55)
    span.finish()


def pinheiro(x, d, h, larg=1.):
    """An umbrella pine: a bare reddish stem and a flat dome of needles."""
    z = altura(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    lean = .05*h*sin(3*x)
    ramos.tube((x,d,z-.1),(x+.5*lean,d,z+.34*h),.036*h,'Casca de pinheiro',.03*h,8)
    ramos.tube((x+.5*lean,d,z+.34*h),(x+lean,d,z+.6*h),.03*h,'Casca de pinheiro',.022*h,8)
    k = 34
    j = np.arange(k)
    w, a = .4*h*larg*np.sqrt((j+.4)/k), 2.39996*j
    c = np.stack((x+lean+w*np.cos(a),d+w*np.sin(a),z+h*(.92-.17*(w/(.4*h*larg))**2.2)),1)
    for i in range(3,k,3):
        ramos.tube((x+lean*(.8+.1*(i%3)),d,z+(.46+.05*(i%3))*h),tuple(c[i]-CIMA*.05*h),.012*h,'Casca de pinheiro',.005*h,4)
    miolo_(x+lean,d,z+.66*h,.24*h,.36*h*larg,0.,10)
    ramagem(c,h*arte.uniform(.085,.115,k)*larg,h*arte.uniform(.05,.068,k),13,PINHEIRO,2,.3)
    baixo = c[k//3:]-CIMA*.055*h
    ramagem(baixo,h*.09*larg*np.ones(len(baixo)),.03*h*np.ones(len(baixo)),8,(10,10,11),1,.3)
    span.finish()


def freixo(x, d, h, tons=FREIXO, larg=1.):
    """An ash or a willow on the ditch: a broad crown on a forked stem."""
    z = altura(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    ramos.tube((x,d,z-.1),(x,d,z+.36*h),.03*h,'Casca',.016*h,6)
    k = 26
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+arte.uniform(0,tau)
    w = larg*h*.3*np.sin(pi*(.2+.74*t))*np.where(j%4,1.,.5)*arte.uniform(.84,1.18,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.22+.68*t)),1)
    for i in range(0,k,4):
        ramos.tube((x,d,z+.28*h),tuple(c[i]),.011*h,'Casca',.004*h,4)
    miolo_(x,d,z,h,.25*h*larg,.22,tons[0])
    e = h*arte.uniform(.13,.18,k)
    ramagem(c,e*larg,e,9,tons,2,.34)
    span.finish()


def moita(x, d, r, tons=FREIXO):
    z = altura(x,d)
    span = TreeSpan(x,d,z,folhas,ramos)
    j = np.arange(8)
    w = .66*r*np.sqrt((j+.3)/8)
    c = np.stack((x+w*np.cos(2.4*j),d+w*np.sin(2.4*j),z+r*(.96-.08*j)),1)
    ramagem(c,.5*r*np.ones(8),.42*r*np.ones(8),8,tuple(tons)+(tons[-1],),1)
    miolo_(x,d,z-.1*r,1.15*r,.6*r,0.,tons[0])
    span.finish()


def feito(name):
    global ramos
    ramos.draw('Crown clusters • '+name+' • ramos',0,0,0)
    ramos = city_parts()
    if (ob := folhas.flush('Crown clusters • '+name)):
        ob['breeze'] = .3


def livre(x, d, folga=.3):
    """Points of the meadow that are free of water, tracks, rice, yards and animals."""
    ok = (MARGEM.perto(x,d) > 1.+folga) & (np.abs(DIQUE.perto(x,d)) > .75) & (np.abs(CAMINHO.perto(x,d)) > 1.7*porte(d))
    ok &= (np.abs(VALA.perto(x,d)) > largura(d)+.5) | (d > -20.) & (np.abs(DIQUE.perto(x,d)) > 2.)
    ok &= no_arrozal(x,d) < -.45
    for a,b,r in OCUPADO:
        ok &= np.hypot(x-a,d-b) > r
    return ok


def planta(*lista):
    """Trees as (u, v, height, kind): e eucalyptus, p umbrella pine, f ash, s willow."""
    for u,v,h,tipo in lista:
        x, d = lugar(u,v)
        OCUPADO.append((x,d,.1*h))
        if tipo == 'e':
            eucalipto(x,d,h,.05*sin(7*u))
        elif tipo == 'p':
            pinheiro(x,d,h,1.+.08*sin(5*u))
        else:
            freixo(x,d,h,FREIXO if tipo == 'f' else (6,7,8,9),1.12)


def canicos():
    """Reeds along the ditch, on the river shore and in the corners of the rice fields."""
    n = 90000
    v = -30.+27.5*arte.random(n)**1.1
    u = arte.uniform(-25.,25.,n)
    x, d = quadro(u,v)
    vala, rio_ = np.abs(VALA.perto(x,d))-largura(d), MARGEM.perto(x,d)
    tufo = ruido(x,d,2.4,2)+.5*ruido(x,d,1.,0)
    na_vala = (vala > -.42) & (vala < .3+.35*(tufo > .2)) & (d < -21.4) & (tufo > -.42)
    na_margem = (rio_ > -.7) & (rio_ < .75+.6*(tufo > .3)) & (tufo > -.1) & (arte.random(n) < .75)
    ok = na_vala | na_margem
    for a,b,r in OCUPADO[:1]:
        ok &= np.hypot(x-a,d-b) > r
    x, d, tufo, perto_ = x[ok], d[ok], tufo[ok], na_vala[ok]
    n, z, k = len(x), np.maximum(altura(x,d),rio(d))-.03, porte(d)
    h = k*np.where(perto_,1.55,1.7)*arte.uniform(.6,1.15,n)*np.clip(.86+.3*tufo,.7,1.2)
    a, l = arte.uniform(0,tau,n), k*.045*arte.uniform(.75,1.3,n)
    p, h = np.stack((x,d,z),1), h[:,None]
    w = np.stack((np.cos(.45*np.sin(a)),np.sin(.45*np.sin(a)),0*a),1)*l[:,None]
    curva = np.stack((arte.uniform(-.06,.24,n),arte.uniform(-.1,.1,n),0*a),1)*h
    junta(np.stack((p-w*.7,p+w*.7,p+curva*.45+CIMA*h*.62+w,p+curva+CIMA*h),1),arte.choice((14,14,15,15,3,16),n))
    q = p+CIMA*h*.42+curva*.2
    e = q+np.stack((np.cos(a),.5*np.sin(a),0*a),1)*h*.3+CIMA*h*.2
    junta(np.stack((q,(q+e)/2+CIMA*l[:,None]*1.1,e,(q+e)/2-CIMA*l[:,None]*.7),1),arte.choice((14,15,15,4),n))
    f = arte.random(n) < .15
    p, h, w, curva = p[f], h[f], w[f], curva[f]
    s = p+curva+CIMA*h*.96
    g, m = w*1.15, np.stack((0*h[:,0]+.07,0*h[:,0],0*h[:,0]),1)*h
    junta(np.stack((s,s+CIMA*h*.1+g+m*.5,s+CIMA*h*.26+m,s+CIMA*h*.12-g*.6+m*.4),1),arte.choice((17,18,18),len(p)))


def arroz():
    """Young rice in rows, thinner in one field than in the next."""
    for i in range(CX):
        for j in range(CD):
            falta = ((3*i+5*j)%7)/7
            if (i,j) in ((1,2),(3,1),(0,0)):
                continue                    # freshly flooded, not yet sown
            linhas, por = 11, 40
            s, t = np.meshgrid((np.arange(linhas)+.5)/linhas,(np.arange(por)+.5)/por,indexing='ij')
            s, t = s.ravel()+arte.uniform(-.008,.008,s.size), t.ravel()+arte.uniform(-.008,.008,t.size)
            ok = (arte.random(s.size) > .55*falta) & (s > .08) & (s < .92) & (t > .05) & (t < .95)
            P = np.array([talhao((i+a)/CX,(j+b)/CD) for a,b in zip(s[ok],t[ok])])
            x, d = P[:,0], P[:,1]
            n, k = len(x), porte(d)*(1.1-.3*falta)
            p = np.stack((x,d,chao(d)-.14),1)
            for _ in range(3):
                a = arte.uniform(0,tau,n)
                w = np.stack((k*.045,0*k,0*k),1)
                ponta = p+np.stack((k*.2*np.cos(a),k*.2*np.sin(a),k*arte.uniform(.32,.5,n)),1)
                junta(np.stack((p-w,p+w,p+(ponta-p)*.6+w*.8,ponta),1),arte.choice((19,19,20,3),n))


def erva():
    """Tufts of grass on the meadow, dense in front and thin towards the river."""
    n = 30000
    u, v = arte.uniform(-25.5,27.,n), -27.5+23.5*arte.random(n)**1.6
    x, d = quadro(u,v)
    ok = livre(x,d,.1)
    ok &= ruido(x,d,3.1,1)+.7*ruido(x,d,.9,2) > arte.uniform(-1.05,.5,n)
    x, d = x[ok], d[ok]
    n, z, k = len(x), altura(x,d)-.02, porte(d)
    for i in range(3):
        a = arte.uniform(0,tau,n)
        r, h = k*arte.uniform(0.,.42,n), k*arte.uniform(.26,.72,n)
        p = np.stack((x+r*np.cos(a),d+r*np.sin(a),z),1)
        w = np.stack((k*.06*arte.uniform(.7,1.3,n),k*.03*np.sin(a),0*a),1)
        ponta = p+np.stack((h*arte.uniform(-.3,.45,n),h*arte.uniform(-.2,.2,n),h),1)
        junta(np.stack((p-w,p+w,p+(ponta-p)*.6+w*.55,ponta),1),arte.choice((2,3,3,4,4,5,15,16),n))


def flores_do_campo():
    """Drifts of corn marigolds, poppies, camomile and viper's bugloss."""
    for u,v,a,b,n,tom in ((-2.9,-22.2,3.,.9,620,0),(5.4,-21.7,2.2,.7,380,1),(10.6,-24.6,3.,1.4,480,0),(-12.4,-22.6,3.2,1.3,520,2),(-17.6,-18.6,3.4,.9,460,0),(-21.2,-22.4,3.,1.6,460,3),(15.8,-16.2,3.6,1.1,520,0),(20.4,-15.4,3.,1.2,420,1),(20.8,-22.6,3.4,1.4,480,3),
                          (8.6,-11.6,1.7,.5,220,2),(.2,-10.6,2.2,.5,260,0),(6.4,-9.2,1.4,.35,160,3),(-3.4,-10.2,1.3,.5,160,1),(12.4,-9.2,1.6,.4,180,0),(-14.6,-5.1,5.,.22,420,0),(-2.,-5.5,4.,.2,320,2),(19.8,-8.6,3.,.6,300,0),(1.4,-19.6,1.9,.5,260,3),(4.4,-24.4,2.2,1.,300,3),(-7.4,-24.8,2.6,1.,380,1),(-5.4,-18.6,1.5,.5,200,2)):
        t, g = arte.uniform(0,tau,n), 1.35*arte.random(n)**.8
        x, d = quadro(u+a*g*np.cos(t),v+b*g*np.sin(t))
        ok = livre(x,d,.1) & (ruido(x,d,1.7,0)+.6*ruido(x,d,.6,1) > .75*g-.55+arte.uniform(-.25,.25,n))
        x, d = x[ok], d[ok]
        n, k = len(x), porte(d)
        c = np.stack((x,d,altura(x,d)+k*arte.uniform(.3,.72,n)),1)
        o, e = roda(arte.uniform(0,tau,n))
        r = (k*arte.uniform(.075,.125,n))[:,None]
        s = CIMA*r*.5
        outra = np.where(arte.random(n) < .86,tom,arte.integers(0,5,n))
        junta(np.stack((c-o*r,c-e*r+s,c+o*r+s*1.6,c+e*r+s),1),outra,flores)
        w = np.array((.012,0.,0.))*(k/.6)[:,None]
        j = c.copy()
        j[:,2] = altura(x,d)-.01
        junta(np.stack((j-w,j+w,c+w*.8,c-w*.8),1),arte.choice((2,3,15),n))


planta(*((-23.6+1.12*i+.2*sin(4*i),-6.55-.02*i+.16*sin(3*i),4.5+.7*sin(2.3*i),'e') for i in range(9)))
planta((12.6,-6.7,3.7,'p'),(13.9,-7.1,3.1,'p'),(20.6,-6.6,3.9,'p'),(21.9,-7.2,4.3,'p'),(23.4,-6.5,3.6,'p'),(11.6,-6.2,2.7,'p'))
planta((-1.1,-6.35,1.9,'s'),(-3.4,-6.7,1.5,'s'),(4.4,-5.8,1.6,'f'))
feito('casal e dique')
planta((-21.6,-24.6,7.4,'p'),(-26.4,-21.2,6.8,'p'),(22.9,-24.8,6.6,'p'),(27.4,-20.4,6.4,'p'))
for u,v,r in ((-12.9,-25.4,.5),(-8.4,-18.6,.4),(16.9,-25.6,.55),(17.8,-13.6,.45),(16.4,-18.4,.4),(20.9,-13.1,.4),(-15.9,-18.4,.42),(11.8,-10.6,.3)):
    x, d = lugar(u,v)
    moita(x,d,r,(FREIXO,(6,7,8,9))[int(97*r)%2])
feito('prado')
canicos()
folhas.flush('Crown clusters • Caniços')['breeze'] = .3
arroz()
folhas.flush('Crown clusters • Arroz')['breeze'] = .15
erva()
flores_do_campo()
folhas.flush('Crown clusters • Erva')['breeze'] = .2
flores.flush('Quayside planting • Flores')['breeze'] = .2


# --- Lights ---------------------------------------------------------------------------------------------------------------

group('18  •  Luzes')


def acende(name, at, forca, raio, tom='ffc684', para=None):
    lamp(name,xyz(*at),forca,raio,tom,None if para is None else xyz(*para)).visible_glossy = False


for name,at,forca,raio,tom,para in luzes:
    acende(name,at,forca,raio,tom,para)
q = Real(E1,Y1,CURSO)
for s in PILAR[:-1]:
    acende('Pilar',q.ponto(s-14.,20.,5.),60.*(1.+s/300.),.3,'ffe3b8',q.ponto(s,4.,18.))
for u in (-21.,-17.6,-14.6,-11.6,-8.6,-6.2):
    x, d, _ = LONGE.at(LONGE.onde(u),1.3)
    acende('Cais',(x,d,float(chao(d))+1.),9.,.08,'ffcf90')
