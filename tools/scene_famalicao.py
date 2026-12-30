"""Vila Nova de Famalicão. The medieval bridge of Lagoncinha over the Ave at harvest time, with the town and the hills of the Minho behind it.

The camera looks north along a bearing of 5 degrees from the south bank: x points to 95 degrees, d to 5. From left to right stand the engine shed of
the railway museum in Lousado (345 degrees), the town with its tiled tower (5), the sanctuary above Braga (28) with the Gerês behind it (36) and the
monastery of Landim (50). The shed, the sanctuary, the mountains and the monastery have been moved in to show. The Ave flows west to the sea, here
from the right behind the bridge to the left in front of us, so we see the side of the bridge that looks downstream. The road over it really runs
more to the north. It has been turned across the picture to show the arches. The evening sun belongs in the west, on the left.

Drawn from memory, without photographs, a map or research notes. Everything counts as unchecked, above all the widths of the six arches, the shape of the
cutwaters, the shed with its doors and its turntable, the pattern on the tiled tower, the front of the monastery and the outline of the hills. The
water mill and its weir, the washing place, the jetty, the farms and vineyards, the chapel, the cross, the textile mills and the churches of the town are
invented after the manner of the country.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

DESCE, ALVO = 15.,3.2
_a = radians(DESCE)
aim_camera(xyz(0.,-focus*cos(_a),ALVO+focus*sin(_a)),DESCE,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ALVO))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import lathe, rings
from hillside import Batch, TreeSpan, color, foliage, key, moments

sorte, vento_, lente = Random(1062), Random(77), bd.Lens()
HORIZONTE = .424

# --- Materials --------------------------------------------------------------------------------------------------------


def nuvens(g, escala, de, ate, forca=1.):
    """Clouds of noise between nothing and forca."""
    return g.node('MapRange',g.noise(1.,4.,escala),de,ate,0.,forca).outputs[0]


def cal(nome, tom, sombra, velho='bfae92'):
    """Limewash: clouded, with a few streaks of rain."""
    g = bd._Graph(surface(nome,tom,.88,texture=(sombra,(1.5,1.5,2.1),.01)))
    base = g.bs.inputs['Base Color']
    cor = g.blend(nuvens(g,(1.1,1.1,1.4),.56,.8,.32),base.links[0].from_socket,color(velho))
    g.set(base,g.blend(nuvens(g,(3.4,3.4,.4),.61,.82,.22),cor,color('93836f')))


def granito(nome, claro, escuro, fiada, liquen=.4, escorre=.36, limo=None, cima=0.):
    """Granite ashlar with lichen and dark streaks. limo gives the heights between which moss fades out at the foot, cima the moss on ledges."""
    g = bd._Graph(city_bond(surface(nome,claro,.88,texture=(escuro,(2.1,2.1,2.5),.02)),True,course=fiada))
    base = g.bs.inputs['Base Color']
    cor = g.blend(nuvens(g,(.8,.8,1.1),.5,.72,liquen),base.links[0].from_socket,color('77736a'))
    cor = g.blend(nuvens(g,(2.6,2.6,.34),.54,.76,escorre),cor,color('5f5b52'))
    cor = g.blend(nuvens(g,(1.9,1.9,1.9),.6,.74,.45),cor,color('cdbb8c'))
    if limo:
        z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
        cor = g.blend(g.math('MULTIPLY',g.node('MapRange',z,*limo,.85,0.).outputs[0],nuvens(g,(1.4,1.4,1.4),.28,.54)),cor,color('66743f'))
    if cima:
        plano = g.node('MapRange',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2],.45,.9).outputs[0]
        cor = g.blend(g.math('MULTIPLY',plano,nuvens(g,(1.7,1.7,1.7),.4,.6,cima)),cor,color('75834a'))
    g.set(base,cor)
    return nome


def pedra_solta(nome, claro, escuro, junta, tamanho=.15, alto=1.6):
    """Stones without mortar, cut out of space by the shader, so that they run on round every corner."""
    g = bd._Graph(surface(nome,claro,.9))
    at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(1/tamanho,1/tamanho,alto/tamanho),operation='MULTIPLY').outputs[0]
    pedra = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    borda = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    cor = g.blend(g.node('MapRange',borda,.02,.12,.8,0.).outputs[0],g.blend(pedra.outputs[0],color(claro),color(escuro)),color(junta))
    g.set(g.bs.inputs['Base Color'],g.blend(nuvens(g,(1.1,1.1,1.1),.54,.7,.5),cor,color('727a50')))
    relevo = g.node('Bump')
    relevo.inputs['Strength'].default_value, relevo.inputs['Distance'].default_value = .5,.025
    g.set(relevo.inputs['Height'],g.node('MapRange',borda,.0,.14).outputs[0])
    g.set(g.bs.inputs['Normal'],relevo.outputs[0])
    return nome


granito('Granito da ponte','d3cabb','aca292',.2,.36,.46,(-1.,.85),.95)
granito('Granito da abóbada','a79f92','857d71',.19,.4,.4,(-1.05,.3))
granito('Granito do parapeito','cdc5b7','a69d8e',.4,.4,.2,None,.7)
granito('Granito lavrado','c6bdad','9d9485',.15,.25,.22)
granito('Granito molhado','857f73','635d52',.17,.5,.5,(-1.6,-.5))
for n,a,b in (('Aduela','dcd4c5','bbb1a1'), ('Aduela escura','c0b7a8','9c9384'), ('Cantaria','c9c0b0','a1978a'), ('Cantaria clara','dbd3c4','b7ad9d'), ('Laje','bdb5a7','958c7e'), ('Laje clara','cfc7b8','aaa192'), ('Madeira','8d6845','634630'), ('Madeira clara','b9905f','936d43'), ('Tábuas','a48c6e','7b644b'), ('Tronco','6f5b49','4a3b2e'), ('Palha','dcc07a','b6964c'), ('Verga','c2935a','936a37'), ('Brita','a59d90','7d766b'),
              ('Tijolo','b9775a','8f5540')):
    surface(n,a,.86,texture=(b,(2.4,2.6,2.9),.014))
pedra_solta('Muro','b7ad9d','887f70','5d554a')
pedra_solta('Rochedo','a9a193','7b7468','5a544a',.34,1.5)
for n,a,b in (('branca','f8f3e8','dfd7c7'), ('creme','f1e3c6','d6c39d')):
    cal('Cal '+n,a,b)
for n,a,b in (('Telha','c46f48','8c492f'), ('Telha nova','d08153','9d5938'), ('Telha velha','a8654a','734331')):
    city_pantiles(n,a,b,rib=.125,course=.075)
surface('Cumeeira','d7966b',.8,texture=('aa663e',(3.,3.,3.),.01))
for n,a in (('Porta verde','37614c'), ('Porta grená','7f382d'), ('Porta azul','40668a'), ('Caixilho','f8f4e9'), ('Sombra','3a332c'), ('Escuro','262320'), ('Pele clara','e0b08c'), ('Pele morena','b98260'), ('Pano branco','fbf6ea'),
            ('Pano vermelho','cf4436'), ('Pano azul','3f79ad'), ('Pano verde','4f8f62'), ('Pano amarelo','efbd48'), ('Pano laranja','e58a3f'), ('Barro','b96a43'), ('Uva','4d2a5c'), ('Uva escura','33203f'), ('Uva branca','b3bd58'), ('Pelo','8a5938'), ('Pelo escuro','5b3a28'),
            ('Chifre','efe6cf'), ('Focinho','4a3d35'), ('Pena branca','f7f4ec'), ('Pena cinzenta','98a5b0'), ('Milho maduro','eab63a')):
    surface(n,a,.74)
for n,a,r,m in (('Ferro','2c3133',.45,.45), ('Ferro verde','2f5a4a',.45,.3), ('Carril','8d8f90',.32,.7), ('Zinco','9aa6aa',.4,.5), ('Latão','dcae4e',.28,.7), ('Preto','23272a',.34,.35), ('Verde da carruagem','2f6a4a',.36,.1), ('Tejadilho','dcd8cc',.6,.0),
                ('Vermelho','bb3527',.42,.1)):
    surface(n,a,r,m)
azul, amarelo, branco_, anil = 'Azulejo azul','Azulejo amarelo','Azulejo branco','Azulejo claro'
for n,a in ((azul,'2f63ae'), (amarelo,'f0bb2f'), (branco_,'f5f3ea'), (anil,'73a3d3')):
    surface(n,a,.32)


def brilho(nome, tom, luz, horas, rough=.3, metal=0.):
    """A surface with a light of its own that follows the hours."""
    bs = surface(nome,tom,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(luz)
    for frame,fase in moments:
        key(bs.inputs['Emission Strength'],'default_value',horas.get(fase,0.),frame)
    return nome


SERAO = dict(dawn=.28,day=.012,evening=.3,dusk=.85,night=1.05)
VIDROS = [brilho('Vidro %d'%i,a,b,{f: k*v for f,v in SERAO.items()},.24,.2) for i,(a,b,k) in enumerate(
    (('4b6a80','9c6749',.02), ('59686f','c88848',.05), ('445a6d','ffc065',.6), ('484a50','ffbe73',1.6), ('554940','f09038',1.2), ('5b5751','ffd291',2.1)))]
brilho('Candeia','f6efdc','ffd796',dict(dawn=.6,day=0.,evening=.7,dusk=2.4,night=3.4))


def vidro(quente=False):
    return VIDROS[sorte.choice((2,3,3,4,4,5) if quente else (0,0,1,1,2,2,3,3,4,5))]


def iluminar(nome, baixo, alto, forca, tom_='ffd6a0'):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(nome))
    tom = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    plano = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    luz = g.math('MULTIPLY',g.node('MapRange',z,baixo,alto,1.3,.45).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',plano,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,tom,color(tom_),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',luz,g.daily(dict(day=0.,evening=.015,dusk=.2*forca,night=.27*forca,dawn=.03))))


# --- Geometry ---------------------------------------------------------------------------------------------------------
def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Peca(city_parts):
    """Local axes in a shared batch: u along the front, v away from it, w up."""
    def __init__(self, lote, x=0., d=0., z=0., volta=0., k=1.):
        super().__init__()
        self.lote, self.sitio, self.k = lote, (x,d,z), k
        self.c, self.s = cos(volta)*k, sin(volta)*k
        self.volta = volta+(lote.volta if isinstance(lote,Peca) else 0.)

    def ponto(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.sitio
        q = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.lote.ponto(*q) if isinstance(self.lote,Peca) else q

    def add(self, vs, fs, m):
        x, d, z = self.sitio
        self.lote.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Linha:
    """A smooth line through points (x, d). Offsets count to its left."""
    def __init__(self, pontos, passo=.25):
        p = np.array(pontos,float)
        p = np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]])
        t = np.linspace(0.,1.,40,endpoint=False)[:,None]
        q = np.concatenate([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p,p[1:],p[2:],p[3:])]+[p[-2:-1]])
        s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(q,axis=0).T))])
        self.longo = float(s[-1])
        self.s = np.linspace(0.,self.longo,max(3,round(self.longo/passo)+1))
        self.p = np.stack([np.interp(self.s,s,c) for c in q.T],1)
        g = np.gradient(self.p,self.s,axis=0)
        self.t = g/np.hypot(*g.T)[:,None]

    def campo(self, s, o):
        """Many points at once, o metres to the left after s metres."""
        x, d, u, v = (np.interp(s,self.s,c) for c in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o

    def em(self, s, o=0.):
        """One point and the course there."""
        x, d = self.campo(s,o)
        return float(x), float(d), atan2(*(float(np.interp(s,self.s,c)) for c in self.t.T[::-1]))

    def perto(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        q = np.stack((x.ravel(),d.ravel()),1)
        o, s = np.empty(len(q)), np.empty(len(q))
        for k in range(0,len(q),4000):
            r = q[k:k+4000,None]-self.p[None]
            i = (r**2).sum(-1).argmin(1)
            v, t = r[np.arange(len(i)),i], self.t[i]
            o[k:k+4000], s[k:k+4000] = t[:,0]*v[:,1]-t[:,1]*v[:,0], self.s[i]+(v*t).sum(1)
        return o.reshape(x.shape), s.reshape(x.shape)

    def passos(self, s0=0., s1=None, passo=.5):
        s1 = self.longo if s1 is None else s1
        return [float(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/passo)+1))]


def risco(x, d, pontos):
    """The distance from an open line of points."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    perto = np.full(np.broadcast(x,d).shape,1e9)
    for (a,b),(e,f) in zip(pontos,pontos[1:]):
        t = np.clip(((x-a)*(e-a)+(d-b)*(f-b))/((e-a)**2+(f-b)**2),0,1)
        perto = np.minimum(perto,np.hypot(x-a-t*(e-a),d-b-t*(f-b)))
    return perto


def talhao(x, d, lotes):
    """How far inside the nearest of some rectangles (middle, width, length, turn) a point lies."""
    dentro = np.full(np.broadcast(x,d).shape,-9.)
    for a,b,w,l,t in lotes:
        u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
        dentro = np.maximum(dentro,np.minimum(w/2-np.abs(u),l/2-np.abs(v)))
    return dentro


def manto(nome, xs, ds, alto, m, dentro=None, borda=(), **campos):
    """A height field over a grid. borda lists edges (line, offset, side) that it follows, campos become attributes of the mesh."""
    X, D = (a.copy() for a in np.meshgrid(xs,ds,indexing='ij'))
    fora = np.zeros(X.shape,bool)
    for linha,o,lado in borda:
        q, s = linha.perto(X,D)
        e = lado*(q-o) < 0.
        X[e], D[e] = linha.campo(s[e],o)
        fora |= e
    meio = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    fica = meio(fora.astype(float)) < 1.
    if dentro:
        fica &= dentro(meio(X),meio(D))
    n = X.shape[1]
    i, j = np.nonzero(fica)
    usados, volta = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[usados], D.ravel()[usados]
    ob = mesh(nome,[xyz(*p) for p in np.stack((x,d,alto(x,d)),1).tolist()],volta.reshape(-1,4).tolist(),m,True)
    for campo,f in campos.items():
        ob.data.attributes.new(name=campo,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(f(x,d),np.float32))
    return ob


def painel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def lados(q, w, l):
    """The four walls of a body of w x l: axes with the wall in the plane v = 0, its length and its number, the front first."""
    for k,(u,v,a) in enumerate(((0.,-l/2,w),(w/2,0.,l),(0.,l/2,w),(-w/2,0.,l))):
        yield Peca(q,u,v,0.,k*pi/2), a, k


def a_vista(f, folga=.02):
    """Whether a wall turns towards us."""
    x, d, _ = f.ponto(0.,0.)
    return -cos(f.volta)*(lente.d-d)+sin(f.volta)*(lente.x-x) > folga*hypot(lente.d-d,lente.x-x)


def redondo(u, z, r, nasce, n=5):
    """The outline of a round-topped opening, counterclockwise from the lower left. r is half its width."""
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/(2*n)),nasce+r*sin(pi*i/(2*n))) for i in range(2*n+1)]


ret = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def telhado(q, w, l, z, alto, m, beira=.09, cume=True, u=0., v=0.):
    """A hipped roof over a plan of w x l, with ridge tiles."""
    a, b = w/2+beira, l/2+beira
    e, g = (max(.03,a-.8*b),.012) if w >= l else (.012,max(.03,b-.8*a))
    rings(q,[ret(a-.07,b-.07,z-.06,u,v),ret(a,b,z-.035,u,v),ret(a,b,z,u,v),ret(e,g,z+alto,u,v)],m)
    if cume:
        for s in (-1,1):
            for t in (-1,1):
                q.tube((u+s*a,v+t*b,z+.006),(u+s*e,v+t*g,z+alto+.006),.024,'Cumeeira',n=4)
        q.tube((u-e,v-g,z+alto+.008),(u+e,v+g,z+alto+.008),.028,'Cumeeira',n=5)


def duas_aguas(q, w, l, z, alto, m, muro=None, beira=.08, cume=True):
    """A saddle roof. The ridge runs along u, muro closes the gables."""
    a, b = w/2+.03, l/2+beira
    for s in (-1,1):
        q.face([(-s*a,-s*b,z),(s*a,-s*b,z),(s*a,0.,z+alto),(-s*a,0.,z+alto)],m)
        q.face([(-s*a,-s*b,z-.045),(s*a,-s*b,z-.045),(s*a,-s*b,z),(-s*a,-s*b,z)],m)
        if muro:
            k = [(s*w/2,-l/2,z-.01),(s*w/2,l/2,z-.01),(s*w/2,0.,z+alto*(1.-beira/b)-.02)]
            q.face(k if s > 0 else k[::-1],muro)
        for t in (-1,1):
            k = [(s*a,t*b,z-.045),(s*a,t*b,z),(s*a,0.,z+alto),(s*a,0.,z+alto-.05)]
            q.face(k if s*t > 0 else k[::-1],'Cumeeira')
    if cume:
        q.tube((-a,0.,z+alto+.004),(a,0.,z+alto+.004),.028,'Cumeeira',n=5)


def janela(f, u, z, w, h, m, bordo='Cantaria', liv=1, portada=None):
    """A window in the wall v = 0. (u, z) is the middle of its sill. The bars keep clear of the quarter points of the glass."""
    if liv:
        painel(f,u-w/2-.04,u+w/2+.04,z-.04,z+h+.04,-.012,bordo)
    painel(f,u-w/2,u+w/2,z,z+h,-.02,m)
    if liv:
        painel(f,u-.003,u+.017,z,z+h,-.026,'Caixilho')
        painel(f,u-w/2,u+w/2,z+.62*h,z+.62*h+.018,-.029,'Caixilho')
    if liv > 1:
        f.block(u,-.035,z-.05,w+.13,.07,.03,bordo)
        if portada:
            for s in (-1,1):
                f.block(u+s*(.77*w+.03),-.021,z+h/2,.5*w,.024,h+.02,portada)


def porta(f, u, w, h, m, bordo='Cantaria', arco=False):
    """A door from the ground up."""
    for k,o,c in ((.06,.014,bordo),(0.,.024,m)):
        if arco:
            f.face([(a,-o,b) for a,b in redondo(u,-.03,w/2+k,h-w/2,4)],c)
        else:
            painel(f,u-w/2-k,u+w/2+k,-.03,h+k,-o,c)


def chamine(q, u, v, z0, z1, m='Cal branca'):
    """A white chimney with a slotted cap."""
    q.block(u,v,(z0+z1)/2,.2,.18,z1-z0,m)
    q.block(u,v,z1+.012,.26,.24,.026,'Cumeeira')
    q.block(u,v,z1+.05,.14,.12,.05,'Sombra')
    q.block(u,v,z1+.088,.26,.24,.026,'Cumeeira')


def bola(q, u, v, z, r, m, n=6, alto=1.):
    """A small ball, for grapes, heads of cabbage and fruit."""
    lathe(q,u,v,[(z-.86*r*alto,.5*r),(z-.3*r*alto,.96*r),(z+.34*r*alto,.94*r),(z+.86*r*alto,.48*r)],m,n)


# --- The lie of the land -----------------------------------------------------------------------------------------------
group('01  •  Terreno')
RUMO = radians(-16.)                                # the bridge: its left end stands farther away
RIO = Linha([(52,25.),(40,24.2),(30,22.2),(21.,18.6),(12.6,13.6),(4.8,8.2),(0.,0.),(-2.4,-9.),(-7.,-16.4),(-14.6,-20.8),(-25,-22.4),(-38,-22.8),(-52,-22.9)])      # down the river
_s = float(RIO.perto(0.,0.)[1])
_passos = [0.,_s-26,_s-14,_s-5,_s,_s+6,_s+10,_s+16,_s+26,RIO.longo]
SUL = lambda s: np.interp(s,_passos,[6.2,6.,6.6,8.8,9.6,9.8,9.9,9.4,8.6,8.4])        # from the middle to the shore on our side
_pontal = [0.,_s-26,_s-14,_s-5,_s,_s+4.,_s+7.6,_s+9.4,_s+12.,_s+14.4,_s+17.6,_s+26,RIO.longo]
NORTE = lambda s: np.interp(s,_pontal,[6.2,6.,6.4,8.4,9.5,9.3,7.9,6.7,6.5,7.6,8.8,8.2,8.2])                # with a headland for the mill
_t = np.arange(0.,RIO.longo+.1,.5)
COSTA_S, COSTA_N = (Linha(np.stack(RIO.campo(_t,o),1)[::3]) for o in (SUL(_t),-NORTE(_t)))
ACUDE = np.array([(-16.,-7.6),(-12.6,-8.8),(-11.2,-10.3),(-9.4,-10.9),(-5.4,-11.6),(-1.4,-13.),(2.4,-15.4),(7.4,-20.2)])      # the weir, slanting from the mill to our bank
CHEIA, BAIXA = -1.,-1.46                            # the water above and below it
VILA = bd.City('Famalicão',1201,near=15.,far=100.,top=HORIZONTE,level=-.03,turn=.34,shrink=.4,storey=.56,pitch=.4,cell=(9.,7.4),haze=(.02,.34),start=37.)
VILA.hill(13.5,31.5,6.8,1.05,5.4)                   # the slope with the monastery
_ds = np.linspace(-80.,130.,700)
_zs = np.array([VILA.base(float(d)) for d in _ds])+.03
base = lambda d: np.interp(d,_ds,_zs)               # the ground sinks away towards the horizon
mini = lambda d: float(np.interp(d,[2.,12.,25.,37.],[1.,.84,.68,.58]))                # and things shrink with it
livre = Plots()


def acima(x, d):
    """Whether a place lies above the weir."""
    return np.asarray(d,float) > np.interp(x,*ACUDE.T)


def nivel(x, d):
    return base(d)+np.where(acima(x,d),CHEIA,BAIXA)


def ruido(x, d, k=1.):
    return np.sin(1.7*k*x+.6*np.sin(1.1*k*d))*np.sin(1.3*k*d+.8*np.sin(.9*k*x+2.))


LAGO = (6.6,29.4,2.5,1.2)                           # the pond in the park: middle and half its length and width
ZLAGO = float(base(LAGO[1]))+.12


def norte(x, d):
    """The far bank: water meadows, fields and the slope with the monastery."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    q = -COSTA_N.perto(x,d)[0]
    z = base(d)+1.05*np.exp(-((x-13.5)/6.8)**2-((d-31.5)/5.4)**2)+.16*suave((q-1.5)/6.)+.02*ruido(x,d,.8)
    e = suave((((x-LAGO[0])/LAGO[2])**2+((d-LAGO[1])/LAGO[3])**2-.8)/1.2)
    z = z*e+(ZLAGO-.3)*(1.-e)
    t = suave((q+.55)/1.9)
    return z*t+(nivel(x,d)-.6)*(1.-t)


def sul(x, d):
    """The bank by the viewer, falling a little towards us."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    q = COSTA_S.perto(x,d)[0]
    z = base(d)+.24*suave((q-2.)/9.)+.025*ruido(x,d,.7)-1.3*suave((-47.-d)/17.)
    t = suave((q+.55)/2.)
    return z*t+(nivel(x,d)-.6)*(1.-t)


def solo(x, d):
    """The ground under a point, on either bank."""
    return float(sul(x,d) if RIO.perto(x,d)[0] > 0 else norte(x,d))


ESTRADA_N = Linha([(-15.2,4.35),(-17.6,6.),(-18.2,10.6),(-16.,16.),(-12.8,21.4),(-9.4,27.4),(-5.4,33.6),(-2.,38.6)])
ESTRADA_S = Linha([(16.2,-4.65),(18.6,-6.2),(18.9,-10.4),(16.2,-15.8),(11.8,-20.8),(7.4,-26.),(4.1,-31.6),(2.6,-38.),(1.9,-46.),(1.9,-56.),(2.3,-68.)])
VEREDAS = [Linha(p) for p in ([(4.1,-31.6),(1.2,-29.),(-1.6,-26.9)],[(7.4,-26.),(5.4,-23.6),(3.6,-23.2)],[(-17.6,6.),(-16.,.6),(-13.4,-4.),(-10.6,-6.9)],[(2.6,-38.),(-2.,-38.7),(-9.,-39.2),(-16.,-38.),(-24,-37.4)],[(-9.4,27.4),(-4.,25.6),(2.,24.8),(8.,26.6),(12.2,28.6)])]
CAIS_FERROVIA = (-13.6,9.6,25.,1.5,-.05)            # the gravel under the rails
PATIO = (-7.4,11.4,9.4,3.2,-.1)
# Fields as (middle, width, length, turn).
RESTOLHO = [(-1.6,20.6,4.4,3.2,.24),(4.4,26.6,4.4,2.2,.16),(-13.6,27.4,4.8,4.4,.4),(20.4,29.,4.6,2.8,.3),(12.6,-12.2,4.4,5.6,-.5)]
LAVRADO = [(2.2,22.4,4.2,2.2,.24),(-4.6,24.,4.2,2.7,.3),(24.6,31.,4.,3.,.2),(-20.6,20.2,4.6,4.6,.3),(7.9,-44.4,6.9,8.7,-.04),(14.6,-45.,4.7,8.3,-.04)]
HORTAS = [(12.8,-36.2,5.4,3.,.05),(-12.2,-31.6,3.8,2.6,.05)]
TERREIROS = [(13.8,-27.2,5.6,1.7,-.36),(17.2,-23.4,2.6,1.8,-.36),(-15.6,-36.9,5.4,1.5,.1),(9.2,-8.6,1.3,4.6,-.22)]      # trodden earth in front of the doors


def caminhos(x, d, linhas, meia):
    return np.max([meia-risco(x,d,l.p[::3]) for l in linhas],axis=0)


def terra(nome, claro, escuro):
    """Turf, lanes, stubble, ploughland and gravel on one sheet, told apart by the attributes of the mesh."""
    g = bd._Graph(surface(nome,claro,.93,texture=(escuro,(1.3,1.3,2.),.02)))
    base_ = g.bs.inputs['Base Color']
    marca = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    corte = lambda k, e=.015: g.node('MapRange',marca(k),-e,e).outputs[0]
    grao, fino = g.noise(1.,4.,(1.4,1.4,1.4)), g.noise(1.,3.,(6.5,6.5,6.5))
    larga = g.noise(1.,3.,(.24,.24,.24))
    at = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ao_longo = g.math('ADD',g.math('MULTIPLY',at[0],xyz(cos(.24),sin(.24),0.).x),g.math('MULTIPLY',at[1],xyz(cos(.24),sin(.24),0.).y))
    rego = g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',ao_longo,tau/.34)),.5,.5)
    cor = g.blend(g.node('MapRange',grao,.36,.64).outputs[0],color(escuro),color(claro))
    cor = g.blend(g.node('MapRange',larga,.45,.7,0.,.5).outputs[0],cor,color('acb35d'))
    cor = g.blend(corte('Restolho'),cor,g.blend(rego,color('c39f55'),color('e4c883')))
    cor = g.blend(corte('Lavra'),cor,g.blend(rego,color('6f5238'),color('a07d58')))
    cor = g.blend(corte('Brita'),cor,g.blend(fino,color('8f877b'),color('c0b8aa')))
    cor = g.blend(corte('Caminho',.05),cor,g.blend(g.node('MapRange',grao,.3,.7).outputs[0],color('c3a97f'),color('dfcba4')))
    cor = g.blend(marca('Lodo'),cor,g.blend(fino,color('6d5f43'),color('8d7d5c')))
    g.set(base_,cor)
    return nome


terra('Margem','90ae4d','608237')
terra('Várzea','8aaa4d','5c8038')
bd._fade(material('Várzea'),(15.,.0,100.,.34),.1)
visto = lambda x, d, mais=3.4: np.abs(x) < np.vectorize(lente.reach)(d)+mais
corta = lambda a: np.clip(a,-.5,.5)
manto('Castle hill',np.arange(-34.,36.1,.36),np.arange(-16.,40.,.36),norte,'Várzea',visto,borda=[(COSTA_N,.7,-1)],
      Restolho=lambda x,d: corta(talhao(x,d,RESTOLHO[:4])),Lavra=lambda x,d: corta(talhao(x,d,LAVRADO[:4])),Brita=lambda x,d: corta(np.maximum(talhao(x,d,[CAIS_FERROVIA,PATIO]),0.*x-.5)),
      Caminho=lambda x,d: corta(np.maximum(caminhos(x,d,[ESTRADA_N],.62),caminhos(x,d,[VEREDAS[2],VEREDAS[4]],.36))+.06*ruido(x,d,2.)),Lodo=lambda x,d: 1.-suave((-COSTA_N.perto(x,d)[0]-.35)/.6))
manto('Contour field',np.arange(-31.2,37.,.4),np.arange(-68.,17.,.4),sul,'Margem',visto,borda=[(COSTA_S,-.7,1)],
      Restolho=lambda x,d: corta(talhao(x,d,RESTOLHO[4:])),Lavra=lambda x,d: corta(talhao(x,d,LAVRADO[4:]+HORTAS)),Brita=lambda x,d: 0.*x-.5,
      Caminho=lambda x,d: corta(np.maximum(caminhos(x,d,[ESTRADA_S],.72),np.maximum(caminhos(x,d,[VEREDAS[0],VEREDAS[1],VEREDAS[3]],.4),talhao(x,d,TERREIROS)))+.07*ruido(x,d,1.8)),Lodo=lambda x,d: 1.-suave((COSTA_S.perto(x,d)[0]-.35)/.6))

# --- The bridge -------------------------------------------------------------------------------------------------------
group('02  •  Ponte da Lagoncinha')
RAIOS, PILARES = (.72,1.25,1.95,1.6,1.3,1.), (.85,1.,1.1,1.,.85)                       # six arches, no two alike, and the piers between them
LARGA, CUME = .74,-1.9                              # half the width, and where the hump lies
ARCOS, PEGOES = [], []
_u = -(2*sum(RAIOS)+sum(PILARES))/2
for i,r in enumerate(RAIOS):
    ARCOS.append((_u+r,r,(-.5,-.52,-.55,-.52,-.5,-.48)[i]))
    _u += 2*r
    if i < 5:
        PEGOES.append((_u+PILARES[i]/2,PILARES[i]))
        _u += PILARES[i]
U0, U1 = -15.9,17.                                  # the ends of the ramps


def tabuleiro(u):
    """The height of the roadway, rising from both ends to a hump over the widest arch."""
    return 1.82-(.155 if u < CUME else .074)*(sqrt((u-CUME)**2+.7)-sqrt(.7))


class NaPonte(Peca):
    """Axes on the roadway. Everything follows its slope."""
    def add(self, vs, fs, m):
        x, d, z = self.sitio
        fora = []
        for u,v,w in vs:
            U, V = x+self.c*u-self.s*v, d+self.s*u+self.c*v
            fora.append((U,V,tabuleiro(U)+z+self.k*w))
        self.lote.add(fora,fs,m)


def viga(q, u0, u1, v, b, z0, z1, m, n=1):
    """A bar along the roadway, z0 to z1 above it."""
    us = np.linspace(u0,u1,n+1)
    for a,e in zip(us,us[1:]):
        (A,B_) = (tabuleiro(float(t)) for t in (a,e))
        q.add([(u,y,h+z) for h,u in ((A,a),(B_,e)) for y,z in ((v-b/2,z0),(v+b/2,z0),(v+b/2,z1),(v-b/2,z1))],
              [(0,4,7,3),(5,1,2,6),(3,7,6,2)]+([(0,3,2,1)] if a == us[0] else [])+([(4,5,6,7)] if e == us[-1] else []),m)


def ponte(q):
    """Granite on six round arches, with pointed cutwaters stepped back at the top."""
    n = 16
    for s in (-1,1):                                # the two faces, seen from outside
        def cara(pts, m='Granito da ponte', o=0.):
            q.face([(u,s*(LARGA+o),z) for u,z in (pts if s < 0 else pts[::-1])],m)

        def pano(a, b, za, zb):
            for t0,t1 in zip(np.linspace(0,1,max(2,round((b-a)/.8)+1)),np.linspace(0,1,max(2,round((b-a)/.8)+1))[1:]):
                a_, b_ = a+(b-a)*t0, a+(b-a)*t1
                cara([(a_,za+(zb-za)*t0),(b_,za+(zb-za)*t1),(b_,tabuleiro(b_)-.02),(a_,tabuleiro(a_)-.02)])
        u = U0
        for c,r,nasce in ARCOS:
            pano(u,c-r,-1.9 if u > -12. else -.7,-1.9)
            curva = [(c-r*cos(pi*i/n),nasce+r*sin(pi*i/n)) for i in range(n+1)]
            for (a,za),(b,zb) in zip(curva,curva[1:]):
                cara([(a,za),(b,zb),(b,tabuleiro(b)-.02),(a,tabuleiro(a)-.02)])
            k = max(9,round(pi*r/.27))|1            # voussoirs
            e = .2+.05*r
            for i in range(k):
                t0, t1 = pi*i/k, pi*(i+1)/k
                anel = [(c-R*cos(t),nasce+R*sin(t)) for R,t in ((r,t0),(r,(t0+t1)/2),(r,t1),(r+e,t1),(r+e,(t0+t1)/2),(r+e,t0))]
                cara(anel,'Aduela' if i%2 else 'Aduela escura',.018)
            u = c+r
        pano(u,U1,-1.9,-.7)
    for c,r,nasce in ARCOS:                         # the vaults
        pts = [(c-r,-1.9)]+[(c-r*cos(pi*i/n),nasce+r*sin(pi*i/n)) for i in range(n+1)]+[(c+r,-1.9)]
        for (a,za),(b,zb) in zip(pts,pts[1:]):
            q.face([(a,LARGA,za),(b,LARGA,zb),(b,-LARGA,zb),(a,-LARGA,za)],'Granito da abóbada')
    for c,w in PEGOES:                              # the cutwaters
        topo, fora = tabuleiro(c)-.66-.12*w, .42+.62*w
        for s in (-1,1):
            def bico(k, z, mais=0.):
                a, p = (w/2+.05+mais)*k, (fora+mais)*k
                r_ = [(c-a,s*(LARGA-.03-.2*mais),z),(c,s*(LARGA+p),z),(c+a,s*(LARGA-.03-.2*mais),z)]
                return r_ if s < 0 else r_[::-1]
            rings(q,[bico(1.,-2.),bico(1.,topo)],'Granito da ponte')
            rings(q,[bico(1.,-2.1,.16),bico(1.,-.86,.16),bico(1.,-.78,.03)],'Granito da ponte')
            for i in range(4):
                rings(q,[bico(1.-.22*i-(.0 if i else -.05),topo+.13*i),bico(1.-.22*i-(.02 if i else -.03),topo+.13*(i+1)-.012)],'Granito do parapeito')
    us = np.linspace(U0,U1,44)
    for a,b in zip(us,us[1:]):
        q.face([(a,-LARGA,tabuleiro(a)),(b,-LARGA,tabuleiro(b)),(b,LARGA,tabuleiro(b)),(a,LARGA,tabuleiro(a))],'Lajeado da ponte')
    for s in (-1,1):                                # string course and parapet of long slabs
        viga(q,U0,U1,s*(LARGA+.012),.14,-.13,-.045,'Aduela',40)
        u, i = U0+.05, 0
        while u < U1-.3:
            a = min(U1-.05,u+.62+.4*((i*.618)%1.))
            viga(q,u,a-.014,s*(LARGA-.085),.15,-.02,.15+.02*((i*.377)%1.),'Granito do parapeito')
            viga(q,u,a-.014,s*(LARGA-.085),.2,.15+.02*((i*.377)%1.),.2+.02*((i*.377)%1.),'Aduela' if i%3 else 'Cantaria')
            u, i = a, i+1


surface('Lajeado da ponte','c6baa6',.9,texture=('9c917e',(1.8,1.8,1.8),.012))
city_paving(material('Lajeado da ponte'),.62,.36,-yaw+RUMO)
p = city_parts()
PONTE = Peca(p,0.,0.,0.,RUMO)
ponte(PONTE)
p.draw('Ponte da Lagoncinha',0,0,0)
for u in np.arange(U0,U1,1.):
    x, d, _ = PONTE.ponto(float(u),0.)
    livre.reserve(x,d,1.1,2.4,RUMO,fixed=True)
LUZES = []

# --- The river --------------------------------------------------------------------------------------------------------
group('03  •  Rio Ave')
ESPUMA, ROTAS = [], []                              # splashes (x, d, radius, strength) and boats under way (x, d, heading, length, width, strength)


def soleira(o):
    """How far down the river the crest of the weir lies, o metres to the left of the middle."""
    o = np.asarray(o,float)
    achado = []
    for e in o.ravel():
        x, d = RIO.campo(RIO.s,e)
        f = d-np.interp(x,*ACUDE.T)
        i = int(np.argmax((f < 0.)&(RIO.s > _s)))
        achado.append(RIO.s[i-1]+(RIO.s[i]-RIO.s[i-1])*f[i-1]/(f[i-1]-f[i]))
    return np.array(achado).reshape(o.shape)


def espuma(x, d, q):
    """Where the water is white: below the weir, at the mill wheel, round the piers and behind the boats. q counts down from the crest."""
    f = 1.05*np.exp(-np.maximum(q-.8,0.)/.75)*(q > .4)
    for a,b,r,k in ESPUMA:
        f = np.maximum(f,k*np.exp(-((x-a)**2+(d-b)**2)/r**2))
    for a,b,t,l,w,k in ROTAS:
        e, v = -(x-a)*cos(t)-(d-b)*sin(t), np.abs((d-b)*cos(t)-(x-a)*sin(t))
        atras = np.maximum(e-l,0.)
        proa = np.exp(-((v-w-.17*np.maximum(e,0.))/(.08+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.+.4*l))*(e > 0.)
        f = np.maximum(f,k*np.maximum(proa,.8*np.exp(-(v/(.7*w+.05*atras))**2)*np.exp(-atras/(1.2+.4*l))*(e > .95*l)))
    return f


def rio():
    """Two sheets of water, above and below the weir."""
    m = 40
    T_ = np.linspace(0.,1.,m)
    for i in (0,1):
        crista = np.full(m,_s+12.)
        for _ in range(6):                          # the shores widen and narrow along the weir
            crista = soleira(-NORTE(crista)-.75+(SUL(crista)+NORTE(crista)+1.5)*T_)
        n = 190 if i == 0 else 170
        t = np.linspace(0.,1.,n+1)[:,None]
        S_ = t*(crista-.1)[None] if i == 0 else (crista+.62)[None]+t*(RIO.longo-crista-.62)[None]
        P = -NORTE(S_)-.75+(SUL(S_)+NORTE(S_)+1.5)*T_[None]
        X, D = RIO.campo(S_,P)
        beira = np.minimum(P+NORTE(S_)+.6,SUL(S_)+.6-P)
        Z = base(D)+(CHEIA,BAIXA)[i]+suave(beira/.9)*(.006*np.sin(2.6*S_+1.2*P+.8*np.sin(.7*S_))+.004*np.cos(4.1*S_-2.3*P))
        vs = [xyz(*p) for p in np.stack((X,D,Z),-1).reshape(-1,3).tolist()]
        ob = mesh('Rio Ave',vs,[(a*m+b,(a+1)*m+b,(a+1)*m+b+1,a*m+b+1) for a in range(n) for b in range(m-1)],'Fjord',True)
        q = S_-crista[None] if i else S_*0.-9.
        for campo,v in (('Espuma',espuma(X,D,q)),('Baixio',np.exp(-np.maximum(beira-.35,0.)/.45)),('Fundo',suave(beira/2.4))):
            ob.data.attributes.new(name=campo,type='FLOAT',domain='POINT').data.foreach_set('value',np.ascontiguousarray(np.clip(v,0.,1.),np.float32).ravel())


g = bd._Graph(surface('Água branca','f3f8f5',.5))   # streaks run down the weir
fio = g.node('TexNoise',g.node('VectorMath',g.node('TexCoord').outputs['Object'],(4.,4.,.8),operation='MULTIPLY').outputs[0],None,1.,3.,.6).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',fio,.36,.6,0.,1.).outputs[0],color('8fb4a6'),color('f9fcfa')))


def penedo(b, x, d, z, w, l, h, volta=0., m='Rochedo', n=9):
    """A boulder, flattened and uneven."""
    q, f = Peca(b,x,d,z,volta), [sorte.uniform(.82,1.14) for _ in range(n)]
    aneis = [[(w*r*f[i]*cos(tau*i/n),l*r*f[(i+k)%n]*sin(tau*i/n),h*e*(1.+.08*sin(2.*i+k))) for i in range(n)] for k,(e,r) in enumerate(((-.5,.9),(.12,1.04),(.55,.93),(.86,.62),(1.,.2)))]
    rings(q,aneis,m)


p = city_parts()
_os = np.linspace(-9.,10.2,44)
_cr = soleira(_os)
for (a,sa),(b,sb) in zip(zip(_os,_cr),zip(_os[1:],_cr[1:])):
    perfil = ((-.42,CHEIA-.06),(-.16,CHEIA+.012),(.0,CHEIA+.035),(.14,CHEIA-.02),(.34,CHEIA-.2),(.6,BAIXA+.06),(.84,BAIXA+.014),(1.1,BAIXA-.05))
    for (e,z),(f,y) in zip(perfil,perfil[1:]):
        k = [(*map(float,RIO.campo(s+h,o)),w) for h,o,s,w in ((e,a,sa,z),(f,a,sa,y),(f,b,sb,y),(e,b,sb,z))]
        p.face([(x,d,z_+float(base(d))) for x,d,z_ in k],'Água branca')
for o in np.arange(-3.4,9.8,.36):                    # the crest: rough blocks, some of them dry
    s_ = float(soleira(o))
    x, d, t = RIO.em(s_-.1,float(o))
    if sorte.random() < .62:
        penedo(p,x,d,CHEIA-.08+float(base(d)),sorte.uniform(.18,.3),sorte.uniform(.2,.34),sorte.uniform(.12,.24),sorte.uniform(0,3.),'Granito molhado',7)
    if sorte.random() < .4:
        x, d, t = RIO.em(s_+sorte.uniform(.6,1.4),float(o)+sorte.uniform(-.2,.2))
        penedo(p,x,d,BAIXA-.06+float(base(d)),sorte.uniform(.14,.3),sorte.uniform(.14,.3),sorte.uniform(.12,.22),sorte.uniform(0,3.),'Granito molhado',7)
for i in range(64):                                 # boulders along the shores
    linha, lado = (COSTA_N,-1) if i%3 else (COSTA_S,1)
    s = sorte.uniform(30.,112.)
    x, d, t = linha.em(s,lado*sorte.uniform(-.25,.35))
    if lado > 0 and -6. < x < 9.4 and d < -5.:
        continue
    w = sorte.uniform(.16,.42)
    penedo(p,x,d,float(nivel(x,d))-.06,w,w*sorte.uniform(.7,1.),w*sorte.uniform(.5,.9),t)
p.draw('Açude',0,0,0)

# --- The water mill ---------------------------------------------------------------------------------------------------
group('04  •  Azenha')


def azenha(q):
    """A granite mill on a stone footing at the end of the weir. Its undershot wheel stands in front of the wall."""
    W, L, H = 3.3,2.2,1.3
    q.block(0.,.1,-1.,W+.5,L+.5,1.96,'Granito molhado')
    q.block(0.,.1,-.03,W+.56,L+.56,.08,'Laje')
    q.block(0.,.1,H/2,W,L,H,'Granito lavrado')
    c = Peca(q,0.,.1)
    for f,a,k in lados(c,W,L):
        if not a_vista(f):
            continue
        f.block(0.,-.02,H-.03,a+.05,.06,.07,'Cantaria clara')
        for s in (-1,1):
            for i in range(6):
                e = .2 if i%2 else .13
                painel(f,s*(a/2-e/2)-e/2,s*(a/2-e/2)+e/2,.21*i+.03,.21*i+.215,-.01,'Cantaria clara')
        if k == 0:
            porta(f,-1.08,.42,.8,'Porta grená','Cantaria clara')
            janela(f,-.42,.5,.24,.32,vidro(True),'Cantaria clara',2)
            janela(f,1.22,.62,.2,.26,vidro(True),'Cantaria clara',2)
        else:
            janela(f,0.,.55,.26,.34,vidro(True),'Cantaria clara',2)
    duas_aguas(c,W,L,H+.02,.62,'Telha velha','Granito lavrado',.13)
    chamine(c,-.9,.35,H+.1,H+.95)
    r, y, z, a = .86,-1.32,-.52,.17                 # two rims, spokes and paddles
    for v in (y-a,y+a):
        n = 20
        for i in range(n):
            t, e = tau*i/n, tau*(i+1)/n
            k = [(.48+R*cos(b),v,z+R*sin(b)) for R,b in ((r-.1,t),(r,t),(r,e),(r-.1,e))]
            for o in (-.018,.018):
                q.face([(g_,h_+o,j_) for g_,h_,j_ in (k if o < 0 else k[::-1])],'Madeira')
            q.face([(k[1][0],v-.018,k[1][2]),(k[1][0],v+.018,k[1][2]),(k[2][0],v+.018,k[2][2]),(k[2][0],v-.018,k[2][2])],'Madeira')
        for i in range(4):
            t = pi*i/4+.2
            q.tube((.48-(r-.05)*cos(t),v,z-(r-.05)*sin(t)),(.48+(r-.05)*cos(t),v,z+(r-.05)*sin(t)),.028,'Madeira',n=4)
    for i in range(16):
        t = tau*i/16+.1
        u, w = cos(t), sin(t)
        q.add([(.48+r*k*u-s*.012*w,v,z+r*k*w+s*.012*u) for k in (.8,1.07) for v in (y-a,y+a) for s in (1,-1)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Madeira clara')
    q.tube((.48,y-a-.12,z),(.48,-.9,z),.07,'Ferro',n=8)
    q.block(.48,y-a-.14,z-.12,2*r+.46,.12,.1,'Madeira')
    for s in (-1,1):
        q.block(.48+s*(r+.18),y-a-.14,-1.2,.14,.14,1.7,'Madeira')
    q.tube((-1.52,-1.24,.0),(-1.5,-1.12,.34),.26,'Cantaria clara',n=14)               # a worn millstone leans at the door
    for u,v,h in ((-.72,-1.16,.24),(-.5,-1.2,.2),(-.62,-1.32,.17)):
        lathe(q,u,v,[(.0,.09),(.1,.13),(h-.04,.1),(h,.04)],'Pano branco',8)
    x, d, _ = q.ponto(.55,y-.1)
    ESPUMA.append((x,d,1.,1.))
    x, d, _ = q.ponto(-.3,y-.1)
    ESPUMA.append((x,d,.7,.7))


AZENHA = (-7.3,-11.2,-.12)
p = city_parts()
azenha(Peca(p,AZENHA[0],AZENHA[1],.02,AZENHA[2]))
q = Peca(p,-10.2,-8.5,-.02,-.98)                     # planks from the headland to the mill
q.block(.9,0.,-.02,2.1,.5,.06,'Madeira clara')
for s in (-1,1):
    for u in (.0,.9,1.8):
        q.block(u,s*.23,.0 if u else .1,.06,.06,.9,'Madeira')
    q.block(.9,s*.23,.43,1.9,.05,.05,'Madeira')
p.draw('Azenha',0,0,0)
livre.reserve(AZENHA[0],AZENHA[1],4.2,3.6,AZENHA[2],fixed=True)
LUZES.append(((-8.3,-12.9,.8),16.))

# --- Plants -----------------------------------------------------------------------------------------------------------
group('05  •  Árvores e vinhas')
vento, alem = Random(1254), xyz(0,0,1)-xyz(0,0,0)
FOLHAS = ('26402c','3b5a34','567a42','7a9a55',  '2c4a2b','4a6b35','6c8f45','93ab5a',  '5d8236','86a748','aec566','cddc8c',  '2f5136','4b7446','6f9654','98b56b',  '3f5f55','5f8172','86a28b','b0c0a0',
          '4d7a30','7ba23d','a0bf50','c9cf62',  'a8743a','c98f46','7f8f3c','b9a24a',  '2f5a30','4a7f3a','6fa04c','a3c46a',  '5d8a35','86a743','a9bf57','d8c777')
folhas = Batch([foliage('Folha '+h,h) for h in FOLHAS])
PINHO, CARVALHO, SALGUEIRO, AMIEIRO, EUCALIPTO, VIDEIRA, OUTONO, LARANJEIRA, MILHO = (tuple(range(4*i,4*i+4)) for i in range(9))
FLORES = ('4c7a3d','d8392f','fbf3e4','f5c842','a98fd0','f0874e','f2a9c0','c2306a','9ab0e6')
flores = Batch([foliage('Flor '+h,h) for h in FLORES])
lenha = city_parts()


def ramo(p, w, h, tons, n, folha=.8, extra=2, larga=(.21,.34)):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vento.uniform(-.4,.4), vento.uniform(-.85,1.)
        longe, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        ponta = p+longe*w*sqrt(1-.8*u*u)+alem*h*u
        base_ = p.lerp(ponta,1.08-folha)
        meio, t = base_.lerp(ponta,.52)+alem*.1*h*folha, lado*w*folha*vento.uniform(*larga)
        folhas.face([base_,meio-t,ponta,meio+t],vento.choice(tons[1:] if u > .15 else tons[:2]))
        for _ in range(extra):
            q = p.lerp(ponta,vento.uniform(.35,1.05))
            e = q+(longe*.3+lado*vento.choice((-.42,.42))+alem*vento.uniform(-.3,.24))*w*folha
            s = (e-q).cross(alem).normalized()*w*folha*vento.uniform(.11,.18)
            m = q.lerp(e,.55)+alem*.05*w*folha
            folhas.face([q,m-s,e,m+s],vento.choice(tons[1:] if u > -.1 else tons[:2]))


def miolo(x, d, z, linhas, tom, n=7):
    """The shaded inside of a crown: rings of (height, radius)."""
    aneis = [[xyz(x+r*vento.uniform(.85,1.13)*cos(tau*j/n),d+r*vento.uniform(.85,1.13)*sin(tau*j/n),z+h) for j in range(n)] for h,r in linhas]
    for a,b in zip(aneis,aneis[1:]):
        for j in range(n):
            folhas.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tom)
    folhas.face(aneis[-1],tom)


def arvore(x, d, z, h, tons=CARVALHO, largo=1., ramos=18, n=8, tronco=.32, folha=.8, extra=2):
    """A broad-leaved tree with a domed crown."""
    span = TreeSpan(x,d,z,folhas,lenha)
    lenha.tube((x,d,z-.12),(x,d,z+.46*h),.028*h,'Bark',.015*h,6)
    k = .5*(1.-tronco)
    miolo(x,d,z+(tronco+k)*h,[(.7*a*k*h,largo*.13*h*sqrt(1.-a*a)) for a in (-.93,-.4,.35,.9)],tons[1])
    for j in range(ramos):
        t, a = (j+.5)/ramos, 2.4*j+vento.uniform(-.2,.2)
        w = largo*h*.3*sin(pi*(.22+.72*t))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(tronco+(.87-tronco)*t)
        if j%4 == 0:
            lenha.tube((x,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        k = h*vento.uniform(.165,.205)*(17/ramos)**.4
        ramo(xyz(*c),k*largo,k,tons,n,folha,extra)
    span.finish()


def pinheiro(x, d, z, h, largo=1.):
    """A maritime pine with a ragged crown in tiers."""
    span = TreeSpan(x,d,z,folhas,lenha)
    torto = vento.uniform(-.05,.05)*h
    lenha.tube((x,d,z-.12),(x+torto,d,z+.76*h),.022*h,'Bark',.012*h,5)
    miolo(x+torto*.8,d,z+.66*h,[(-.2*h,.05*h),(-.05*h,.085*h*largo),(.14*h,.05*h),(.24*h,.015*h)],PINHO[1],6)
    for j in range(24):
        t, a = (j+.5)/24, 2.4*j+vento.uniform(-.3,.3)
        r = h*largo*(.21*(1.-t)**.7+.035)*(1. if j%3 else .5)
        ramo(xyz(x+torto*(.5+.5*t)+r*cos(a),d+r*sin(a),z+h*(.38+.57*t)),h*largo*(.135-.06*t),h*.08,PINHO,7,.95,2,(.26,.38))
    span.finish()


def eucalipto(x, d, z, h):
    """A eucalyptus: a pale, bare stem under drooping blue-green tufts."""
    span = TreeSpan(x,d,z,folhas,lenha)
    a0, torto = vento.uniform(0,tau), vento.uniform(-.04,.04)*h
    lenha.tube((x,d,z-.1),(x+torto,d,z+.86*h),.02*h,'Casca clara',.007*h,5)
    miolo(x+torto*.7,d,z+.66*h,[(-.2*h,.02*h),(-.02*h,.05*h),(.16*h,.035*h),(.26*h,.01*h)],EUCALIPTO[1],6)
    for j in range(26):
        t = (j+.5)/26
        a, r = a0+2.4*j, h*(.035+.115*sin(pi*(.1+.8*t)))*(1. if j%3 else .45)
        c = x+torto*t+r*cos(a), d+r*sin(a), z+h*(.36+.6*t)
        if j%5 == 1:
            lenha.tube((x+torto*(.4+.5*t),d,c[2]-.09*h),c,.007*h,'Casca clara',.003*h,3)
        ramo(xyz(*c),.095*h,.08*h,EUCALIPTO,8,.9,2,(.19,.3))
    span.finish()


surface('Buxo','40663c',.9,texture=('2d4d2f',(5.,5.,5.),.02))
surface('Casca clara','c9bfae',.8,texture=('9d9280',(3.,3.,1.),.01))


def salgueiro(x, d, z, h, lean=0., cortina=260):
    """A weeping willow: a few boughs, each with a curtain of strands."""
    span = TreeSpan(x,d,z,folhas,lenha)
    X, D, a0 = x+lean*h*.5, d+.03*h, vento.uniform(0,6.)
    lenha.tube((x,d,z-.2),(X,D,z+.46*h),.038*h,'Bark',.026*h,7)
    galhos = [(0.,0.,.96,.19)]+[(vento.uniform(.2,.29)*cos(a0+tau*j/7),vento.uniform(.2,.29)*sin(a0+tau*j/7),vento.uniform(.72,.92),vento.uniform(.12,.17)) for j in range(7)]
    for u,v,alto,r in galhos:
        c = X+u*h, D+v*h, z+(alto-.07)*h
        lenha.tube((X,D,z+.44*h),c,.014*h,'Bark',.005*h,4)
        for j in range(4):
            a = 2.4*j+a0
            ramo(xyz(c[0]+.45*r*h*cos(a)*(j > 0),c[1]+.45*r*h*sin(a)*(j > 0),c[2]+(0. if j else .03)*h),.8*r*h,.07*h,SALGUEIRO,8,.5)
    for j in range(cortina):
        u, v, alto, r = galhos[j%8]
        a, w = 2.4*j+vento.uniform(-.3,.3), r*(.35+.65*sqrt(vento.random()))
        q = xyz(X+(u+w*cos(a))*h,D+(v+w*sin(a))*h,z+(alto-.05-.66*w*w/r)*h)
        baixo = (vento.uniform(.04,.2) if hypot(u+w*cos(a),v+w*sin(a)) > .22 else vento.uniform(.25,.5))+.1*sin(3.*a0+5.*atan2(v+w*sin(a),u+w*cos(a)))
        longe, lado, tom = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), vento.choice(SALGUEIRO)
        for i in range(max(3,round((alto-.06-baixo)/.09))):
            e = q-alem*.09*h+longe*(.008 if i < 3 else -.002)*h+lado*vento.uniform(-.01,.01)*h
            s = 1 if (i+j)%2 else -1
            m = q.lerp(e,.5)+lado*s*.016*h
            folhas.face([q,m-lado*.01*h,e+lado*s*.012*h,m+lado*.01*h],tom if i%3 else vento.choice(SALGUEIRO))
            q = e
    span.finish()


def moita(x, d, z, h, tons=CARVALHO, n=6, largo=1.):
    """A shrub."""
    span = TreeSpan(x,d,z,folhas)
    miolo(x,d,z,[(-.04*h,.1*h*largo),(.26*h,.16*h*largo),(.5*h,.09*h*largo)],tons[1],6)
    for j in range(7):
        a, w = 2.4*j, .27*h*largo*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.06*(j%3) if j else .58)),.34*h*largo,.34*h,tons,n,.86,2,(.26,.4))
    span.finish()


def juncos(x, d, z, h, n=16, r=.3):
    """A tuft of reeds, some with a brown head."""
    span = TreeSpan(x,d,z,folhas)
    for j in range(n):
        a, q = vento.uniform(0,tau), r*sqrt(vento.random())
        p = xyz(x+q*cos(a),d+q*sin(a),z)
        e = p+alem*h*vento.uniform(.7,1.1)+xyz(cos(a),sin(a),0)*h*vento.uniform(.08,.3)
        s = xyz(-sin(a+.8),cos(a+.8),0)*.022
        m = p.lerp(e,.55)+alem*.06*h
        folhas.face([p-s,p+s,m+s*.9,m-s*.9],vento.choice((SALGUEIRO[0],SALGUEIRO[1],AMIEIRO[2])))
        folhas.face([m-s*.9,m+s*.9,e],vento.choice((SALGUEIRO[1],SALGUEIRO[2],MILHO[3])))
    span.finish()


def flor(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = vento.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(flores.fs)//2%7))
    flores.face([q-s*1.1-alem*.014,q-t*.8,q+s*1.1+alem*.014,q+t*.8],0)          # tilted, so that neighbours never share a plane
    q = q+alem*vento.uniform(.03,.06)
    flores.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+alem*.02,q-s*.5+t*.62+alem*.02],m)


def couve(x, d, h=.46):
    """The tall cabbage of the Minho: a bare stalk below a crown of blue-green leaves."""
    z, a0 = solo(x,d), vento.uniform(0,6.)
    span = TreeSpan(x,d,z,folhas)
    s = xyz(cos(a0),sin(a0),0)*.022
    folhas.face([xyz(x,d,z-.03)-s,xyz(x,d,z-.03)+s,xyz(x,d,z+h*.7)+s,xyz(x,d,z+h*.7)-s],AMIEIRO[2])
    for j in range(9):
        a, r = a0+2.4*j, .24-.013*j
        longe, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)*(.085-.004*j)
        q = xyz(x,d,z+h*(.5+.055*j))
        m = q+longe*.55*r+alem*.09
        folhas.face([q,m-lado,q+longe*r+alem*(.03+.014*j),m+lado],EUCALIPTO[1+(j%3)])
    span.finish()


def hortensia(x, d, h=.62, tons=(8,6,8,4)):
    """A hydrangea with its round heads."""
    z = solo(x,d)
    moita(x,d,z,h,AMIEIRO,6,1.25)
    for j in range(17):
        a, t = 2.4*j+vento.uniform(-.2,.2), (j+.5)/17
        r, c = h*.46*sqrt(t), h*(.86-.5*t)
        m = tons[(j//3)%len(tons)]
        q, k = xyz(x+r*cos(a),d+r*sin(a),z+c), .056*vento.uniform(.8,1.2)
        for i in range(3):
            b = a+1.05*i
            s, u = xyz(cos(b),sin(b),.35)*k, xyz(-sin(b),cos(b),.5)*k
            flores.face([q-s-u,q+s-u,q+s+u,q-s+u],m)


def macieira(b, x, d, h=1.5):
    """An apple tree in fruit."""
    z = solo(x,d)
    arvore(x,d,z,h,AMIEIRO,1.3,22,9,.26,.66,2)
    for j in range(20):
        a, t = 2.4*j, (j+.5)/20
        r = h*.33*sin(pi*(.2+.7*t))
        bola(b,x+r*cos(a),d+r*sin(a),z+h*(.36+.5*t),.05,'Pano vermelho' if j%4 else 'Pano amarelo',6)


def cacho(b, x, d, z, r=.06, m='Uva'):
    """A bunch of grapes that hangs from z."""
    lathe(b,x,d,[(z-3.4*r,.16*r),(z-2.5*r,.66*r),(z-1.2*r,1.04*r),(z-.3*r,.8*r),(z,.2*r)],m,6,vento.uniform(0,1.))


def ramada(b, x0, d0, w, l, volta, alto=1.14, k=1., densa=58, cachos=True, tons=VIDEIRA):
    """Vines on a pergola: granite posts, chestnut poles, a roof of leaves with grapes below its edge."""
    n, m, c, s = max(2,round(w/(1.5*k))), max(1,round(l/(1.65*k))), cos(volta), sin(volta)
    em = lambda u, v: (x0+c*u-s*v,d0+s*u+c*v)
    cota = lambda u, v: solo(*em(u,v))+alto*k
    zs = [[cota((i/n-.5)*w,(j/m-.5)*l) for j in range(m+1)] for i in range(n+1)]

    def topo(u, v):
        a, b_ = min(n-1e-6,max(0.,(u/w+.5)*n)), min(m-1e-6,max(0.,(v/l+.5)*m))
        i, j = int(a), int(b_)
        a, b_ = a-i, b_-j
        return (zs[i][j]*(1-a)+zs[i+1][j]*a)*(1-b_)+(zs[i][j+1]*(1-a)+zs[i+1][j+1]*a)*b_
    for i in range(n+1):
        for j in range(m+1):
            u, v = (i/n-.5)*w, (j/m-.5)*l
            x, d = em(u,v)
            Peca(b,x,d,zs[i][j]-alto*k,volta+sorte.uniform(-.06,.06),k).block(0.,0.,alto/2-.14,.15,.14,alto+.3,'Cantaria')
            if i < n:
                b.tube((x,d,zs[i][j]+.03),(*em(u+w/n,v),zs[i+1][j]+.03),.03*k,'Madeira',n=4)
            if j < m:
                b.tube((x,d,zs[i][j]+.08),(*em(u,v+l/m),zs[i][j+1]+.08),.026*k,'Madeira',n=4)
            if (i+j)%2 == 0:
                e = em(u+.17*k,v+.1*k)
                b.tube((*e,solo(*e)-.1),(*em(u+.1*k,v+.04),zs[i][j]+.05),.036*k,'Tronco',.022*k,n=5)
    for i in range(n):
        for j in range(m):
            a_, b_ = ((i+.5)/n-.5)*w, ((j+.5)/m-.5)*l
            span = TreeSpan(*em(a_,b_),solo(*em(a_,b_)),folhas)
            for _ in range(int(w*l/(n*m)*densa/k**2)):
                u, v = a_+vento.uniform(-.56,.56)*w/n, b_+vento.uniform(-.56,.56)*l/m
                if ruido(1.5*u+x0,1.5*v+d0) > .62:
                    continue
                a, g_, r = vento.uniform(0,tau), vento.uniform(-.45,.45), k*vento.uniform(.11,.2)
                p = xyz(*em(u,v),topo(u,v)+k*(.1+vento.uniform(-.08,.17)))
                longe, lado = xyz(cos(a),sin(a),g_)*r, xyz(-sin(a),cos(a),vento.uniform(-.4,.4))*r*.62
                q = vento.random()
                folhas.face([p-longe,p-longe*.1+lado,p+longe,p-longe*.1-lado],tons[0] if q < .16 else tons[1] if q < .5 else tons[2] if q < .8 else tons[3] if q < .93 else vento.choice(OUTONO))
            if j == 0 or i in (0,n-1):              # shoots over the edge
                for h in range(int((18 if j == 0 else 8)/k)):
                    t = vento.uniform(-.5,.5)
                    u, v = (a_+t*w/n,-.52*l) if j == 0 and (h%3 or 0 < i < n-1) else ((-.52 if i == 0 else .52)*w,b_+t*l/m)
                    for y in range(vento.randint(1,3)):
                        p, a, r = xyz(*em(u,v),topo(u,v)+k*(.08-.13*y)), vento.uniform(0,tau), k*vento.uniform(.08,.14)
                        longe, lado = xyz(.5*cos(a),.5*sin(a),-.8)*r, xyz(-sin(a),cos(a),0)*r*.6
                        folhas.face([p-longe,p+lado,p+longe,p-lado],vento.choice(tons[:3]))
            span.finish()
    if cachos:
        for h in range(int(w/.2)):
            u, v = ((h+vento.uniform(.2,.8))/int(w/.2)-.5)*w, (-.5+vento.choice((.0,.0,.12,.24)))*l
            cacho(b,*em(u,v-.03),topo(u,v)+.0,.072*vento.uniform(.85,1.15),vento.choice(('Uva','Uva','Uva escura','Uva branca')))
    livre.reserve(x0,d0,w+.4,l+.4,volta,fixed=True)


def milharal(lotes, passo=(.27,.42), alto=(.8,1.04), k=1.):
    """Tall maize in rows, with tassels and yellow cobs."""
    for a,b,w,l,t in lotes:
        for i in range(int(l/(passo[1]*k))):
            for j in range(int(w/(passo[0]*k))):
                u, v = (j+.5+vento.uniform(-.2,.2))*passo[0]*k-w/2, (i+.5)*passo[1]*k-l/2+vento.uniform(-.04,.04)
                x, d = a+cos(t)*u-sin(t)*v, b+sin(t)*u+cos(t)*v
                h, z, g_ = k*vento.uniform(*alto), solo(x,d), vento.uniform(0,pi)
                span = TreeSpan(x,d,z,folhas)
                s = xyz(-sin(g_),cos(g_),0)*.016*k
                folhas.face([xyz(x,d,z-.03)-s,xyz(x,d,z-.03)+s,xyz(x,d,z+h)],MILHO[1])
                for f in range(6):
                    o = xyz(cos(g_+pi*f+.3*f),sin(g_+pi*f+.3*f),0)*k
                    p, s = xyz(x,d,z+h*(.14+.12*f)), xyz(-sin(g_+.3*f),cos(g_+.3*f),0)*.034*k
                    m = p+o*.14+alem*.12*k
                    folhas.face([p,m-s,p+o*.3+alem*(.02-.03*(f%2))*k,m+s],MILHO[(0,1,1,2)[(f+j)%4]])
                for f in (-1,1):
                    folhas.face([xyz(x,d,z+h-.05*k),xyz(x+.07*f*k,d,z+h+.12*k),xyz(x+.02*f*k,d,z+h+.05*k)],MILHO[3])
                span.finish()
        livre.reserve(a,b,w+.2,l+.2,t,fixed=True)


p = city_parts()
RAMADAS = ((-4.7,-34.9,9.4,3.2,.03),(-5.4,-44.6,10.6,3.6,-.03),(-5.6,-55.2,11.4,4.4,.0),(-18.4,-41.6,8.6,3.6,.08),(8.8,-55.4,8.4,4.2,.05))
for r in RAMADAS:
    ramada(p,*r)
for x,d,w,l,t in ((6.2,21.3,5.6,1.8,.32),(-1.9,16.6,4.6,1.7,.2),(24.4,28.6,4.6,1.8,.2),(-21.,14.6,5.,2.,.3)):       # smaller ones between the fields beyond the river
    ramada(p,x,d,w,l,t,1.,mini(d),46,False)
p.draw('Ramadas',0,0,0)
milharal(((7.9,-44.4,6.6,8.4,-.04),(14.6,-45.,4.4,8.,-.04)))
milharal(((1.6,18.1,5.,2.8,.2),(10.2,23.6,4.6,2.2,.4),(-16.4,22.8,4.6,3.2,.4),(14.6,25.6,4.2,1.8,.42),(-7.6,20.6,4.2,2.4,.26)),k=.78)

# --- People and beasts ------------------------------------------------------------------------------------------------
ROUPA = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','e7c04c','6fa3b8')
CALCAS = ('2d3a4e','4a4038','6b6a5c','b9a98a','39465a','8a8f96')
CABELO = ('49342a','322a23','6b4a33','2b2523','c9a279')
GENTE = .6                                          # how tall people are


def pessoa(q, h=GENTE, cor=None, saia=None, chapeu=None, sentada=False, parada=False, bracos=0., cabelo=None, cesto=None):
    """Somebody who walks along +u, stands, or sits. bracos lifts the arms, from 0 to 1. cesto fills a basket on the head."""
    cor, perna, pele = cor or sorte.choice(ROUPA), sorte.choice(CALCAS), sorte.choice(('Pele clara','Pele clara','Pele morena'))
    a, b = (0. if sentada or parada else sorte.uniform(.07,.17))*h, -.2*h if sentada else 0.
    for s in (-1,1):
        if sentada:
            q.tube((0.,.06*s*h,.27*h),(.24*h,.06*s*h,.27*h),.055*h,saia or perna,.05*h,n=4)
            q.tube((.24*h,.06*s*h,.29*h),(.26*h,.06*s*h,.02*h),.045*h,perna,.035*h,n=4)
        else:
            q.tube((s*a,.055*s*h,0.),(0.,.045*s*h,.48*h),.042*h,pele if saia else perna,.056*h,n=4)
        mao = (.1*h if sentada else -.9*s*a)*(1.-bracos)+.24*h*bracos, .16*s*h, b+(.48+.42*bracos)*h
        q.tube((0.,.125*s*h,b+.79*h),mao,.036*h,cor,.028*h,n=4)
    if saia:
        lathe(q,0.,0.,[(b+(.3 if sentada else .2)*h,.16*h),(b+.52*h,.09*h)],saia,7)
    q.vertical(0.,0.,b+.43*h,b+.81*h,.1*h,cor,.128*h,n=6)
    q.vertical(0.,0.,b+.8*h,b+.965*h,.055*h,pele,.08*h,n=6)
    tom = cabelo or sorte.choice(CABELO)
    q.vertical(-.012*h,0.,b+.935*h,b+1.015*h,.088*h,chapeu or tom,.055*h,n=6)
    q.vertical(-.035*h,0.,b+.86*h,b+.95*h,.06*h,tom,.07*h,n=5)
    if chapeu:
        q.vertical(0.,0.,b+.92*h,b+.945*h,.18*h,chapeu,.17*h,n=8)
    if cesto:
        lathe(q,0.,0.,[(b+1.02*h,.17*h),(b+1.2*h,.27*h),(b+1.22*h,.24*h),(b+1.14*h,.2*h)],'Verga',9,caps=False)
        lathe(q,0.,0.,[(b+1.16*h,.235*h),(b+1.28*h,.16*h),(b+1.34*h,.04*h)],cesto,8)


def posto(p, x, d, volta=0., k=1., dz=0.):
    """Axes on the ground."""
    return Peca(p,x,d,solo(x,d)+dz,volta,k)


def gente(p, x, d, volta=None, h=GENTE, **mais):
    volta = sorte.uniform(0.,tau) if volta is None else volta
    saia = sorte.choice(ROUPA) if sorte.random() < .28 else None
    pessoa(posto(p,x,d,volta),h*sorte.uniform(.94,1.06),saia=mais.pop('saia',saia),**mais)


def cesto(q, u, v, r=.17, m='Uva', cheio=True):
    """A wicker basket heaped with grapes."""
    lathe(q,u,v,[(0.,.74*r),(1.1*r,r),(1.16*r,.92*r),(.8*r,.86*r)],'Verga',10,caps=False)
    if cheio:
        lathe(q,u,v,[(.8*r,.88*r),(1.3*r,.6*r),(1.5*r,.1*r)],m,8)
        for i in range(9):
            a, t = 2.4*i, r*.72*sqrt((i+.5)/9)
            bola(q,u+t*cos(a),v+t*sin(a),1.5*r-.6*t,.2*r,'Uva escura' if i%3 == 0 else m,5)


def boi(q, m='Pelo', passo=0.):
    """An ox of the old northern breeds: a deep red-brown body and long horns like a lyre."""
    for u,r,z in ((0.,.3,0.),(-.3,.26,.015),(.29,.27,.03)):
        lathe(q,u,0.,[(.36+z,.3*r),(.4+z,.74*r),(.52+z,r),(.66+z,r),(.78+z,.76*r),(.83+z,.24*r)],m,10,.3*u,stretch=.74)
    q.tube((-.3,0.,.62),(.3,0.,.64),.215,m,n=9)
    n, c = (.62,0.,.86),(.88,0.,.7)
    q.tube((.36,0.,.7),n,.17,m,.12,n=7)
    q.tube(n,c,.115,m,.065,n=7)
    q.tube(c,(c[0]+.05,0.,c[2]-.04),.066,'Pele clara',.05,n=6)
    for s in (-1,1):
        p_ = [(n[0]+.02,s*.05,n[2]+.07),(n[0]+.05,s*.24,n[2]+.09),(n[0]+.15,s*.37,n[2]+.15),(n[0]+.2,s*.41,n[2]+.27),(n[0]+.13,s*.47,n[2]+.38)]
        for a,e,r in zip(p_,p_[1:],(.042,.036,.028,.018)):
            q.tube(a,e,r,'Chifre',r*.76,n=5)
        q.tube((n[0]-.02,s*.08,n[2]+.04),(n[0]-.07,s*.21,n[2]-.01),.035,m,.015,n=4)
        for i,u in enumerate((-.34,.31)):
            f = passo*s*(1 if i else -1)
            q.tube((u,s*.13,.52),(u+.5*f,s*.13,.27),.062,m,.04,n=6)
            q.tube((u+.5*f,s*.13,.28),(u+f,s*.13,-.0),.04,m,.034,n=6)
    q.tube((-.44,0.,.74),(-.52,0.,.28),.022,m,.034,n=4)


def uvas(q, a, b, z0, z1, alto, n):
    """A heap of grapes on a load floor of 2a x 2b that rises alto above its boards."""
    rings(q,[ret(.97*a,.94*b,z0),ret(1.01*a,1.03*b,z1-.02),ret(.8*a,.74*b,z1+.62*alto),ret(.4*a,.3*b,z1+.95*alto)],'Uva escura')
    for _ in range(n):
        u, v = sorte.uniform(-.95,.95), sorte.uniform(-.94,.94)
        bola(q,u*a,v*b,z1+.02+.85*alto*(1.-abs(u)**2.4)*(1.-abs(v)**2.2),sorte.uniform(.045,.065),sorte.choice(('Uva','Uva','Uva escura','Uva branca')),5)


def carro_de_bois(q):
    """The ox-cart: two solid wheels, stakes along the sides and a load of grapes."""
    q.block(0.,0.,.43,1.62,.74,.07,'Madeira clara')
    q.tube((-.7,0.,.4),(-2.35,0.,.72),.045,'Madeira',.035,n=5)
    for s in (-1,1):
        for r,m,o in ((.38,'Madeira',.06),(.1,'Ferro',.085)):
            n = 16
            g = [[(.12+r*cos(tau*i/n),s*v,.38+r*sin(tau*i/n)) for i in range(n)] for v in (.4,.4+o)]
            for i in range(n):
                k = [g[0][i],g[0][(i+1)%n],g[1][(i+1)%n],g[1][i]]
                q.face(k[::-1] if s < 0 else k,m)
            q.face(g[1] if s < 0 else g[1][::-1],m)
        for i in range(8):
            q.tube((-.74+.21*i,s*.35,.44),(-.74+.21*i,s*.4,.92),.019,'Madeira',n=4)
        q.tube((-.78,s*.37,.62),(.77,s*.37,.62),.016,'Verga',n=4)
        q.tube((-.78,s*.385,.8),(.77,s*.385,.8),.016,'Verga',n=4)
    uvas(q,.78,.35,.47,.88,.2,120)
    for i,(u,v) in enumerate(((-.5,.1),(.1,-.2),(.5,.16),(-.15,.2))):
        for a in (0.,2.1,4.2):
            q.face([(u,v,1.1),(u+.13*cos(a)-.05*sin(a),v+.13*sin(a)+.05*cos(a),1.12),(u+.2*cos(a),v+.2*sin(a),1.09),(u+.13*cos(a)+.05*sin(a),v+.13*sin(a)-.05*cos(a),1.12)],'Pano verde')


def tractor(q):
    """A small vineyard tractor with a trailer of grapes, on its way along +u."""
    def pneu(u, v, r, w, m='Vermelho'):
        n = 16
        g = [[(u+r*e*cos(tau*i/n),v+o,r+r*e*sin(tau*i/n)) for i in range(n)] for o,e in ((-w/2,.93),(-.3*w,1.),(.3*w,1.),(w/2,.93))]
        for a,b in zip(g,g[1:]):
            for i in range(n):
                q.face([a[i],b[i],b[(i+1)%n],a[(i+1)%n]],'Escuro')
        q.face(g[0],'Escuro')
        q.face(g[-1][::-1],'Escuro')
        for s in (-1,1):
            k = [(u+.55*r*cos(tau*i/12),v+s*(w/2+.008),r+.55*r*sin(tau*i/12)) for i in range(12)]
            q.face(k if s < 0 else k[::-1],m)
    for s in (-1,1):
        pneu(-.32,s*.4,.31,.17)
        pneu(.56,s*.32,.19,.12)
        q.block(-.32,s*.36,.7,.62,.24,.05,'Vermelho')
        q.block(-.02,s*.36,.58,.05,.24,.24,'Vermelho')
        q.block(-.62,s*.36,.58,.05,.24,.24,'Vermelho')
        for u in (-1.75,-1.3):
            pneu(u-.0,s*.42,.17,.12,'Zinco')
    q.block(-.1,0.,.36,.9,.34,.24,'Preto')
    q.block(.42,0.,.54,.76,.32,.3,'Vermelho')
    q.block(.815,0.,.5,.03,.28,.32,'Preto')
    for s in (-1,1):
        q.block(.836,s*.1,.58,.02,.07,.07,'Candeia')
    q.tube((.5,.0,.68),(.5,.0,1.02),.025,'Preto',n=6)
    q.block(-.42,0.,.56,.26,.32,.07,'Preto')
    q.block(-.56,0.,.7,.05,.32,.28,'Preto')
    q.tube((.02,0.,.66),(-.08,0.,.8),.016,'Ferro',n=4)
    lathe(q,-.09,0.,[(.79,.1),(.81,.1)],'Escuro',10)
    pessoa(Peca(q,-.42,0.,.44,0.),.62,cor='3f6a8f',sentada=True,bracos=.45,chapeu='Palha')
    for s in (-1,1):                                # a bar behind the seat
        q.tube((-.66,s*.2,.5),(-.66,s*.2,1.12),.02,'Vermelho',n=5)
    q.tube((-.66,-.21,1.12),(-.66,.21,1.12),.02,'Vermelho',n=5)
    q.tube((-.6,0.,.3),(-1.,0.,.34),.028,'Ferro',n=5)
    c = Peca(q,-1.62,0.)
    c.block(0.,0.,.42,1.36,.8,.07,'Ferro verde')
    for s in (-1,1):
        c.block(0.,s*.41,.62,1.4,.04,.34,'Madeira clara')
        c.block(s*.68,0.,.62,.04,.78,.34,'Madeira clara')
        for u in (-.45,0.,.45):
            c.block(u,s*.436,.62,.05,.02,.36,'Ferro verde')
    uvas(c,.64,.37,.46,.76,.17,90)


def bicicleta(q, cor, camisola):
    """A cyclist on the way over the bridge."""
    for u in (-.27,.27):
        n = 12
        for i in range(n):
            a, b = tau*i/n, tau*(i+1)/n
            q.tube((u+.17*cos(a),0.,.18+.17*sin(a)),(u+.17*cos(b),0.,.18+.17*sin(b)),.014,'Escuro',n=4)
    for a,b in (((-.27,0.,.18),(-.02,0.,.18)),((-.02,0.,.18),(-.1,0.,.43)),((-.1,0.,.43),(-.27,0.,.18)),((-.1,0.,.41),(.2,0.,.42)),((-.02,0.,.18),(.2,0.,.4)),((.2,0.,.5),(.27,0.,.18))):
        q.tube(a,b,.017,cor,n=5)
    q.tube((.2,-.1,.52),(.2,.1,.52),.013,'Ferro',n=4)
    for s in (-1,1):
        q.tube((-.1,.045*s,.47),(.05,.05*s,.33+.05*s),.036,'2d3a4e',n=5)
        q.tube((.05,.05*s,.33+.05*s),(-.02,.05*s,.13+.07*s),.026,'Pele clara',n=5)
        q.tube((.04,.09*s,.74),(.2,.08*s,.54),.024,camisola,n=4)
    q.tube((-.1,0.,.47),(.05,0.,.76),.062,camisola,.075,n=6)
    q.tube((.06,0.,.77),(.1,0.,.87),.045,'Pele clara',.045,n=6)
    lathe(q,.1,0.,[(.86,.06),(.9,.062),(.945,.02)],cor,7)


def barca(q, l=2.1, tom='Madeira', remador=True, passageiros=1, uvas=True):
    """A flat river boat with square ends, its bow towards +u. The boatman pushes it with a pole."""
    w = .17*l
    forma = lambda k, z, e: [(-.5*l*e,-.62*w*k,z+.06*l*(e > .9)),(-.3*l,-w*k,z),(.3*l,-w*k,z),(.5*l*e,-.5*w*k,z+.09*l*(e > .9)),(.5*l*e,.5*w*k,z+.09*l*(e > .9)),(.3*l,w*k,z),(-.3*l,w*k,z),(-.5*l*e,.62*w*k,z+.06*l*(e > .9))]
    rings(q,[forma(.8,-.07,.8),forma(1.,.17,1.)],tom,False)
    rings(q,[forma(1.05,.17,1.02),forma(1.05,.2,1.02),forma(.86,.2,.93),forma(.76,.045,.82)],'Madeira clara',False)
    q.face([(u,v,.047) for u,v,_ in forma(.78,.0,.8)],'Tábuas')
    for u in (-.28*l,.06*l):
        q.block(u,0.,.15,.1*l,1.7*w,.024,'Madeira clara')
    if remador:
        pessoa(Peca(q,-.36*l,0.,.06,0.),GENTE,cor='f1e6d2',parada=True,bracos=.8,chapeu='Palha')
        q.tube((-.3*l,.12,1.05),(-.52*l,.34,-.3),.015,'Madeira clara',n=4)
    for i in range(passageiros):
        pessoa(Peca(q,(.04-.32*i)*l+.0,0.,.1,pi),.5,sentada=True,saia=('c9503f','3f6a8f')[i%2],chapeu=(None,'Palha')[i%2])
    if uvas:
        for u,v in ((.24,.35),(.26,-.35),(.36,0.)):
            cesto(Peca(q,0.,0.,.05),u*l,v*w,.15)


def garca(q, tom='Pena cinzenta', k=1.):
    """A heron in the shallows."""
    q = Peca(q,0.,0.,0.,0.,k)
    for s in (-1,1):
        q.tube((.0,.03*s,-.1),(.0,.025*s,.26),.01,'Focinho',n=4)
    lathe(q,0.,0.,[(.22,.03),(.29,.085),(.37,.08),(.42,.03)],tom,7,stretch=.62)
    q.tube((-.05,0.,.34),(-.21,0.,.24),.055,tom,.012,n=5)
    q.tube((.05,0.,.36),(.09,0.,.5),.032,'Pena branca',.024,n=5)
    q.tube((.09,0.,.5),(.05,0.,.63),.024,'Pena branca',.024,n=5)
    q.tube((.04,0.,.64),(.11,0.,.66),.032,'Pena branca',.022,n=5)
    q.tube((.11,0.,.66),(.25,0.,.635),.013,'Pano amarelo',.003,n=4)
    q.tube((.06,0.,.675),(-.06,0.,.66),.01,'Escuro',.003,n=3)


# On the bridge: the oxen with the first grapes of the day, walkers and cyclists.
group('06  •  Vida na ponte')
p = city_parts()
Q = Peca(p,0.,0.,0.,RUMO)
k = 1.04
carro = NaPonte(Q,3.1,.02,0.,0.,k)
carro_de_bois(carro)
for s,m in ((-1,'Pelo'),(1,'Pelo escuro')):
    boi(NaPonte(Q,3.1-2.02*k,.02+.3*s*k,0.,pi,k*.94),m,.1*s)
NaPonte(Q,3.1-2.42*k,.02,0.,0.,k).block(0.,0.,.96,.12,1.1,.12,'Madeira')                # the yoke
pessoa(NaPonte(Q,-.72,-.28,0.,pi-.1),.58,cor='f1e6d2',chapeu='Palha',bracos=.35)          # the drover walks in front with his goad
NaPonte(Q,-.72,-.28,0.,pi).tube((.1,-.1,.1),(-.5,-.06,1.02),.013,'Madeira clara',n=4)
pessoa(NaPonte(Q,4.65,.2,0.,pi+.1),.55,cor='c9503f',saia='39506a',cesto='Uva')
pessoa(NaPonte(Q,5.2,-.24,0.,pi),.54,cor='e2ad55',saia='5e7f63',cesto='Uva branca')
for u,cor,camisola,volta in ((-4.9,'Vermelho','Pano amarelo',0.),(-6.1,'Pano azul','Pano vermelho',0.),(9.6,'Pano verde','Pano branco',pi)):
    bicicleta(NaPonte(Q,u,.24 if volta else -.24,0.,volta,1.06),cor,camisola)
for u,v,volta in ((-2.9,.3,0.),(-3.15,.0,0.),(-7.7,.28,pi),(-8.1,.05,pi),(-10.6,-.2,0.),(-11.9,.2,pi),(6.7,.3,0.),(7.6,-.28,pi),(8.,-.05,pi),(11.4,.1,0.),(11.8,-.2,0.),(13.6,.2,pi)):
    pessoa(NaPonte(Q,u,v,0.,volta),GENTE*sorte.uniform(.94,1.06),saia=sorte.choice(ROUPA) if sorte.random() < .3 else None)
p.draw('Vindima na ponte',0,0,0)

# --- The railway museum -----------------------------------------------------------------------------------------------
group('07  •  Museu ferroviário')
COCHEIRA = (-8.5,14.6,-.1,.88)                      # the engine shed: middle, turn and scale


def cocheira(q):
    """The engine shed: a row of round-topped doors under a long roof with a louvred lantern."""
    W, L, H, n = 9.8,4.1,1.8,5
    q.block(0.,0.,H/2-.3,W,L,H+.6,'Cal branca')
    for f,a,k in lados(q,W,L):
        if not a_vista(f):
            continue
        painel(f,-a/2,a/2,-.6,.24,-.01,'Granito lavrado')
        f.block(0.,-.03,H-.04,a+.06,.08,.1,'Cantaria')
        for s in (-1,1):
            f.block(s*(a/2-.08),-.012,H/2,.2,.04,H-.1,'Cantaria')
        if k == 0:
            for i in range(n):
                u = (i-(n-1)/2)*1.86
                f.face([(b,-.02,c) for b,c in redondo(u,-.04,.66,.86,6)],'Cantaria clara')
                if i == 1:                          # one door stands open and shows the nose of an engine
                    f.face([(b,-.035,c) for b,c in redondo(u,-.04,.55,.86,6)],'Escuro')
                    f.tube((u,-.2,.62),(u,-.04,.62),.24,'Preto',n=12)
                    f.tube((u,-.215,.62),(u,-.19,.62),.2,'Ferro',n=12)
                    f.block(u,-.2,.26,.7,.1,.13,'Vermelho')
                    f.tube((u,-.16,.8),(u,-.16,1.18),.07,'Preto',n=8)
                    for s in (-1,1):
                        f.block(u+s*.42,-.24,.44,.06,.44,.98,'Verde da carruagem')
                else:
                    f.face([(b,-.035,c) for b,c in redondo(u,-.04,.55,.86,6)],'Verde da carruagem')
                    f.face([(b,-.045,c) for b,c in redondo(u,.94,.42,.96,5)],vidro(True))
                    for s in (-1,1):
                        for e,z in ((.27,.18),(.27,.55)):
                            painel(f,u+s*e-.17,u+s*e+.17,z,z+.3,-.046,'Porta verde')
                    painel(f,u-.012,u+.012,-.04,.94,-.05,'Escuro')
            for i in range(n+1):
                f.block((i-n/2)*1.86,-.05,.8,.16,.1,1.6,'Cantaria')
        else:
            for u in (-1.1,0.,1.1):
                f.face([(b,-.02,c) for b,c in redondo(u,.5,.25,.96,4)],'Cantaria clara')
                f.face([(b,-.03,c) for b,c in redondo(u,.54,.2,.96,4)],vidro(True))
    duas_aguas(q,W,L,H+.02,1.02,'Telha','Cal branca',.16)
    t = Peca(q,0.,0.,H+.86)
    t.block(0.,0.,.16,W-1.6,.72,.42,'Tábuas')
    for i in range(26):
        t.block((i-12.5)*(W-1.8)/26,-.37,.2,.07,.02,.24,'Sombra')
    duas_aguas(t,W-1.5,.76,.38,.2,'Telha','Tábuas',.08)


def roda(q, u, v, z, r, m='Vermelho'):
    """A spoked wheel in a plane along u, seen from -v."""
    q.tube((u,v+.03,z),(u,v-.012,z),r,'Preto',n=14)
    q.tube((u,v-.012,z),(u,v-.018,z),.8*r,m,n=14)
    q.tube((u,v-.018,z),(u,v-.03,z),.3*r,'Preto',n=8)


def locomotiva(q):
    """A black narrow-gauge tank engine, its chimney towards -u."""
    q.block(.05,0.,.36,2.3,.5,.1,'Preto')
    q.block(.05,-.262,.36,2.3,.02,.05,'Vermelho')
    q.tube((-.98,0.,.72),(.5,0.,.72),.235,'Preto',n=16)
    for u in (-.62,-.2,.2):
        q.tube((u-.012,0.,.72),(u+.012,0.,.72),.242,'Latão',n=16)
    q.tube((-1.12,0.,.72),(-.94,0.,.72),.25,'Preto',n=16)
    q.tube((-1.13,0.,.72),(-1.11,0.,.72),.2,'Ferro',n=14)
    q.block(.02,-.27,.62,.86,.17,.4,'Preto')
    q.block(.02,-.358,.62,.76,.008,.3,'Verde da carruagem')
    q.block(.02,.27,.62,.86,.17,.4,'Preto')
    lathe(q,-.86,0.,[(.9,.085),(.96,.066),(1.24,.07),(1.27,.105),(1.33,.1)],'Preto',10)
    lathe(q,-.3,0.,[(.92,.12),(1.02,.115),(1.1,.075),(1.14,.02)],'Latão',10)
    lathe(q,.12,0.,[(.93,.07),(1.08,.05),(1.12,.075),(1.14,.02)],'Latão',8)
    q.block(.78,0.,.52,.56,.62,.3,'Preto')
    for s in (-1,1):
        q.block(.78,s*.3,.78,.56,.03,.24,'Preto')
        q.block(.78,s*.312,.76,.48,.012,.16,'Verde da carruagem')
        for u in (.53,1.03):
            q.block(u,s*.3,1.02,.05,.03,.28,'Preto')
    q.block(.53,0.,.95,.03,.6,.4,'Preto')
    rings(q,[[(u,v,z) for u,v in ((.42,-.36),(1.14,-.36),(1.14,.36),(.42,.36))] for z in (1.16,1.2)],'Preto')
    q.block(1.16,0.,.6,.2,.56,.4,'Preto')
    for u in (-.62,-.16,.3):
        roda(q,u,-.24,.2,.2)
        q.block(u,.22,.2,.36,.04,.36,'Preto')
    roda(q,.86,-.24,.14,.14)
    q.tube((-.62,-.29,.17),(.3,-.29,.17),.02,'Zinco',n=5)
    q.tube((-.98,-.29,.24),(-.16,-.3,.18),.016,'Zinco',n=5)
    q.block(-.98,-.3,.25,.26,.1,.14,'Preto')
    for u in (-1.17,1.27):
        q.block(u,0.,.36,.05,.66,.13,'Vermelho')
        for s in (-1,1):
            q.tube((u,s*.22,.37),(u+(.09 if u > 0 else -.09),s*.22,.37),.05,'Ferro',n=8)
    lathe(q,-1.1,0.,[(1.0,.03),(1.05,.05),(1.13,.05),(1.15,.02)],'Latão',8)
    pessoa(Peca(q,.8,-.02,.3,pi),.5,cor='3f6a8f',chapeu='2d3a4e',parada=True)


def carruagem(q, janelas=6):
    """A green carriage with open platforms at both ends."""
    W = 2.6
    q.block(0.,0.,.32,W,.52,.1,'Preto')
    q.block(0.,0.,.68,W-.56,.62,.62,'Verde da carruagem')
    for s in (-1,1):
        f = Peca(q,0.,s*.31,0.,0. if s < 0 else pi)
        for i in range(janelas):
            u = ((i+.5)/janelas-.5)*(W-.7)
            painel(f,u-.115,u+.115,.7,.93,-.008,'Latão')
            painel(f,u-.095,u+.095,.72,.91,-.014,vidro(True))
        painel(f,-W/2+.3,W/2-.3,.61,.635,-.009,'Latão')
        painel(f,-W/2+.3,W/2-.3,.42,.435,-.009,'Latão')
        for e in (-1,1):
            f.block(e*(W/2-.03),-.0,.66,.03,.03,.66,'Ferro')
            f.block(e*(W/2-.14),-.0,.66,.26,.02,.02,'Ferro')
            for t in (.08,.15,.22):
                f.block(e*(W/2-t),-.0,.51,.012,.012,.3,'Ferro')
    rings(q,[ret(W/2+.04,.35,1.),ret(W/2+.04,.35,1.03),ret(W/2,.2,1.1),ret(W/2-.06,.03,1.13)],'Tejadilho')
    for u in (-.86,-.6,.6,.86):
        roda(q,u,-.22,.14,.14,'Ferro')
    for e in (-1,1):
        q.block(e*(W/2+.02),0.,.34,.05,.6,.12,'Vermelho')


def carris(p, x0, d0, x1, d1, z, bitola=.46, travessas=True):
    """Narrow-gauge rails on wooden sleepers."""
    l, t = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
    q = Peca(p,x0,d0,z,t)
    for s in (-1,1):
        q.block(l/2,s*bitola/2,.075,l,.035,.05,'Carril')
    for i in range(int(l/.34)) if travessas else ():
        q.block(.17+.34*i,0.,.03,.13,bitola+.3,.05,'Madeira')


p = city_parts()
ZC = float(base(9.6))+.17                           # the yard is level
q = Peca(p,COCHEIRA[0],COCHEIRA[1],solo(-8.5,12.4)+.02,COCHEIRA[2],COCHEIRA[3])
cocheira(q)
FUMO = []
LINHA = lambda x: 9.75-.05*(x+13.6)                 # the line in front of the shed
carris(p,-34.,LINHA(-34.),-6.95,LINHA(-6.95),ZC)
carris(p,-3.4,LINHA(-3.4),-1.6,LINHA(-1.6),ZC)
GIRA = (-5.2,LINHA(-5.2))
q = Peca(p,GIRA[0],GIRA[1],ZC,-.05)                 # the turntable
lathe(q,0.,0.,[(-.2,1.72),(.118,1.72),(.118,1.56),(.06,1.56)],'Cantaria clara',36,caps=False)
q.face([(1.6*cos(tau*i/36),1.6*sin(tau*i/36),.02) for i in range(36)],'Brita')
q.block(0.,0.,.1,3.1,.74,.1,'Tábuas')
for s in (-1,1):
    q.block(0.,.23*s,.175,3.1,.035,.05,'Carril')
    q.block(0.,.4*s,.13,3.14,.05,.16,'Ferro')
    q.tube((1.5*s,.4*s,.2),(2.1*s,.56*s,.5),.03,'Madeira clara',n=5)
locomotiva(Peca(q,.05,0.,.2,0.,.98))
FUMO.append(q.ponto(-.8,0.,1.52))
for x in (-9.4,-12.25,-15.1):
    carruagem(Peca(p,x,LINHA(x),ZC+.1,-.05,1.02),6)
for i,x in enumerate((-10.3,-8.5,-6.7,-12.1)):      # tracks out of the doors
    a, d = x-.12,COCHEIRA[1]-1.9+(x+8.5)*-.1
    carris(p,x,LINHA(x)+.55,a,d,ZC)
q = Peca(p,-17.6,12.6,ZC,-.05)                      # water crane and a small tank on legs
lathe(q,0.,0.,[(0.,.13),(.1,.08),(1.3,.06),(1.36,.1),(1.42,.02)],'Ferro verde',9)
q.tube((0.,0.,1.3),(.0,-.8,1.3),.045,'Ferro verde',n=6)
for u in (-.4,.4):
    for v in (-.4,.4):
        q.block(1.6+u,1.2+v,.7,.09,.09,1.4,'Ferro verde')
lathe(q,1.6,1.2,[(1.4,.7),(2.2,.7),(2.24,.74),(2.42,.03)],'Zinco',16)
for x,d,h in ((-3.6,8.4,.44),(-3.2,8.7,.33),(-6.6,7.9,.45),(-7.,7.75,.43),(-9.2,8.4,.45),(-10.9,8.3,.44),(-11.2,8.35,.32),(-13.8,8.6,.45)):
    gente(p,x,d,h=h,parada=True)
p.draw('Museu ferroviário',0,0,0)
livre.reserve(COCHEIRA[0],COCHEIRA[1],9.4,4.4,COCHEIRA[2],fixed=True)
livre.reserve(-13.,LINHA(-13.),26.,2.2,-.05,fixed=True)
livre.reserve(*GIRA,4.,4.,fixed=True)
for x in (-11.8,-8.6,-5.4):
    LUZES.append(((x,12.,ZC+1.25),15.))

# --- Farms ------------------------------------------------------------------------------------------------------------
group('08  •  Quintas')


def casal(q, w, l, n, *, h=.86, muro='Granito lavrado', telha='Telha velha', varanda=False, liv=1, sob=.8, caixa='Porta grená'):
    """A farmhouse: granite, small windows with white frames, stores below, an outside stair and a wooden veranda."""
    H = n*h
    q.block(0.,0.,(H-sob)/2,w,l,H+sob,muro)
    for f,a,k in lados(q,w,l):
        if not a_vista(f):
            continue
        f.block(0.,-.02,H-.04,a+.05,.07,.09,'Cantaria clara')
        m = max(1,int(a/.95))
        for i in range(n):
            for j in range(m):
                u = ((j+.5)/m-.5)*(a-.16)
                if i == 0 and k == 0:
                    if j%2 == 0:
                        porta(f,u,.44,.7,caixa,'Cantaria clara')
                    else:
                        janela(f,u,.3,.22,.2,vidro(),'Cantaria clara',min(liv,1))
                elif i or sorte.random() < .5:
                    if varanda and k == 0 and j >= m//2:
                        porta(Peca(f,0.,0.,i*h+.03),u,.36,.64,caixa,'Cantaria clara')
                    else:
                        janela(f,u,i*h+.24,.28,.4,vidro(sorte.random() < .5),'Cantaria clara',liv)
    telhado(q,w,l,H+.02,.24*min(w,l)+.12,telha,.15)
    if varanda:
        f = Peca(q,.24*w,-l/2)
        e = .5*w
        f.block(0.,-.36,h-.02,e,.72,.07,'Madeira')
        for u in np.linspace(-e/2+.06,e/2-.06,3):
            f.block(u,-.645,h/2-.21,.12,.11,h+.38,'Cantaria')
            f.block(u,-.68,h*1.5,.06,.06,h,'Madeira')
        for i in range(round(e/.1)):
            f.block((i+.5)*.1-e/2,-.68,h+.22,.03,.03,.36,'Madeira')
        f.block(0.,-.68,h+.41,e-.02,.045,.05,'Madeira')
        f.face([(-e/2-.1,-.86,2*h-.08),(e/2+.1,-.86,2*h-.08),(e/2+.1,.02,2*h+.18),(-e/2-.1,.02,2*h+.18)],telha)
        f.face([(-e/2-.1,-.86,2*h-.12),(e/2+.1,-.86,2*h-.12),(e/2+.1,-.86,2*h-.08),(-e/2-.1,-.86,2*h-.08)],'Cumeeira')
        for i in range(5):
            f.block(-e/2-.12-.2*i,-.36,h*(1-(i+1)/6.)/2-.3,.2,.6,h*(1-(i+1)/6.)+.6,'Cantaria')
    chamine(q,-.22*w,.12*l,H+.06,H+.24*min(w,l)+.55)
    return H


def espigueiro(q, l=3.):
    """A granary for maize on granite legs. Round stones keep the mice out, slats let the wind in."""
    for u in (-.42*l,0.,.42*l):
        for v in (-.27,.27):
            lathe(q,u,v,[(-.5,.13),(.6,.09)],'Cantaria',6,.3)
            lathe(q,u,v,[(.58,.13),(.64,.23),(.7,.23),(.74,.1)],'Cantaria clara',10)
    for v in (-.28,.28):
        q.block(0.,v,.81,l+.1,.17,.14,'Cantaria')
    q.block(0.,0.,.92,l+.06,.84,.08,'Cantaria clara')
    q.block(0.,0.,1.36,l-.2,.5,.8,'Milho maduro')
    n = 5
    for i in range(n):
        for v in (-.32,.32):
            q.block((i/(n-1)-.5)*(l-.12),v,1.36,.12,.11,.8,'Cantaria')
    for f,a,k in lados(q,l-.02,.64):
        if k%2:
            f.block(0.,.03,1.36,.58,.07,.8,'Cantaria clara')
            painel(f,-.15,.15,1.02,1.62,-.012,'Porta grená')
            continue
        m = round(a/.105)
        for i in range(m):
            f.block((i+.5)*a/m-a/2,.035,1.36,.06,.03,.78,'Madeira')
    q.block(0.,0.,1.79,l+.12,.82,.08,'Cantaria clara')
    duas_aguas(q,l+.06,.76,1.84,.4,'Telha velha','Cantaria clara',.14)
    for s in (-1,1):
        q.block(s*(l/2+.03),0.,2.42,.06,.06,.34,'Cantaria clara')
        q.block(s*(l/2+.03),0.,2.48,.046,.2,.06,'Cantaria clara')


def meda(q, h=1.2):
    """A haystack round its pole."""
    lathe(q,0.,0.,[(-.3,.4),(0.,.46),(.2*h,.52),(.4*h,.51),(.58*h,.43),(.74*h,.31),(.88*h,.16),(.97*h,.06),(h,.02)],'Palha',18)
    q.vertical(0.,0.,h-.1,h+.22,.025,'Madeira',n=5)


def muro_seco(p, pontos, h=.42, esp=.2):
    """A wall of loose granite along a line."""
    linha = Linha(pontos,.2)
    ss = linha.passos(0.,None,.8)
    for a,b in zip(ss,ss[1:]):
        (x,d,_),(X,D,_) = linha.em(a),linha.em(b)
        t, l = atan2(D-d,X-x), hypot(X-x,D-d)
        k = Peca(p,x,d,0.,t)
        za, zb = solo(x,d), solo(X,D)
        q = [(u,v,z) for u,z0 in ((0.,za),(l+.02,zb)) for v,z in ((-esp/2,z0-.3),(-esp/2,z0+h),(esp/2,z0+h),(esp/2,z0-.3))]
        k.add(q,[(0,4,5,1),(1,5,6,2),(2,6,7,3)]+([(0,1,2,3)] if a == ss[0] else [])+([(7,6,5,4)] if b == ss[-1] else []),'Muro')


p = city_parts()
espigueiro(posto(p,6.7,-33.2,-.28,.98,.02),3.)
q = posto(p,6.1,-30.6,.1)
lathe(q,0.,0.,[(-.2,1.55),(.05,1.5)],'Laje',20)     # the threshing floor with cobs spread out to dry
for i in range(150):
    a, r = 2.399963*i, 1.3*sqrt((i+.5)/150)
    q.tube((r*cos(a),r*sin(a),.075),(r*cos(a)+.09*cos(3.*a),r*sin(a)+.09*sin(3.*a),.08),.026,'Milho maduro',.014,n=5)
livre.reserve(6.7,-33.2,3.6,1.4,-.28,fixed=True)
livre.reserve(6.1,-30.6,3.2,3.2,fixed=True)
casal(posto(p,14.8,-24.4,-.36,1.,.05),4.6,3.1,2,varanda=True,liv=2,telha='Telha')
casal(posto(p,18.2,-20.,-.36,.9,.05),3.,2.6,1,muro='Cal branca',telha='Telha velha',liv=2)
casal(posto(p,-16.4,-34.6,.1,1.,.05),4.6,3.,2,varanda=True,liv=2,telha='Telha velha',caixa='Porta verde')
casal(posto(p,-21.6,-33.6,.16,.95,.05),3.2,2.6,1,muro='Cal branca',telha='Telha nova',liv=2)
for r in ((14.8,-24.4,5.,4.4,-.36),(18.2,-20.,3.2,2.8,-.36),(-16.4,-34.6,5.,4.4,.1),(-21.6,-33.6,3.4,2.8,.16)):
    livre.reserve(*r,fixed=True)
for x,d,h in ((17.9,-26.4,1.25),(12.3,-29.4,1.15),(-12.2,-34.8,1.2),(-20.,-37.8,1.2)):
    meda(posto(p,x,d),h)
    livre.reserve(x,d,1.2,1.2,fixed=True)
muro_seco(p,[(12.,-17.2),(15.4,-12.),(15.6,-8.6)],.36)
p.draw('Quinta',0,0,0)
for x,d in ((13.9,-26.8),(-15.2,-37.),(6.2,-31.6)):
    LUZES.append(((x,d,solo(x,d)+1.35),15.))


def ermida(q):
    """A white wayside chapel, its bell in an arch on the gable."""
    W, L, H, t = 1.9,3.,1.45,'Cantaria clara'
    q.block(0.,0.,H/2-.3,W,L,H+.6,'Cal branca')
    q.block(0.,0.,.06,W+.08,L+.08,.3,'Cantaria')
    duas_aguas(Peca(q,0.,0.,0.,pi/2),L,W,H,.66,'Telha nova','Cal branca',.1)
    f = Peca(q,0.,-L/2)
    f.face([(-W/2-.02,-.046,H-.06),(W/2+.02,-.046,H-.06),(0.,-.046,H+.76)],'Cal branca')
    for s in (-1,1):
        f.block(s*(W/2-.04),-.02,H/2-.05,.18,.08,H+.3,t)
        f.tube((s*(W/2+.1),-.03,H-.03),(0.,-.03,H+.74),.065,t,n=4)
        lathe(f,s*(W/2-.02),-.02,[(H+.05,.1),(H+.2,.07),(H+.46,.015)],t,8)
        janela(f,s*.56,.44,.2,.26,vidro(True),t,1)
    porta(f,0.,.5,1.02,'Porta azul',t,True)
    f.face([(a,-.062,c) for a,c in redondo(0.,H-.1,.13,H+.03,4)],t)
    f.face([(a,-.074,c) for a,c in redondo(0.,H-.07,.09,H+.03,4)],vidro(True))
    f.block(0.,.02,H+.78,.62,.22,.12,t)
    for s in (-1,1):
        f.block(s*.21,.02,H+1.04,.13,.18,.44,t)
    f.block(0.,.02,H+1.3,.6,.22,.1,t)
    rings(f,[ret(.26,.1,H+1.35,0.,.02),ret(.03,.03,H+1.56,0.,.02)],t)
    lathe(f,0.,.02,[(H+.92,.1),(H+1.02,.075),(H+1.14,.05),(H+1.2,.02)],'Latão',8)
    f.block(0.,.02,H+1.72,.045,.045,.34,'Ferro')
    f.block(0.,.02,H+1.76,.2,.045,.045,'Ferro')
    f.block(0.,-.42,-.02,1.5,.7,.16,'Laje')


def cruzeiro(q):
    """A wayside cross of granite on three steps."""
    for i in range(3):
        q.block(0.,0.,.02+.16*i,1.5-.42*i,1.5-.42*i,.2,('Laje','Cantaria','Laje clara')[i])
    lathe(q,0.,0.,[(.42,.15),(.56,.17),(.64,.1),(1.72,.075),(1.78,.13),(1.9,.15),(1.96,.06)],'Cantaria clara',10)
    q.block(0.,0.,2.24,.1,.09,.62,'Cantaria clara')
    q.block(0.,0.,2.32,.4,.076,.1,'Cantaria clara')


def poco(q):
    """A well with its winch and a bucket."""
    lathe(q,0.,0.,[(-.2,.5),(.4,.48),(.44,.52),(.5,.52),(.5,.38),(.2,.38)],'Muro',14,caps=False)
    q.face([(.38*cos(tau*i/14),.38*sin(tau*i/14),.22) for i in range(14)],'Escuro')
    for s in (-1,1):
        q.block(s*.46,0.,.85,.09,.1,1.1,'Madeira')
    q.tube((-.56,0.,1.3),(.56,0.,1.3),.05,'Madeira',n=7)
    q.tube((0.,0.,1.28),(0.,0.,.86),.008,'Palha',n=3)
    lathe(q,0.,0.,[(.66,.09),(.86,.115),(.86,.1),(.7,.08)],'Zinco',9,caps=False)


def pipa(q, r=.27, deitada=True):
    """A wine cask, on its side or upright."""
    n, perfil = 12, ((-.38,.8),(-.2,.97),(0.,1.),(.2,.97),(.38,.8))
    aneis = [[((k*1.1,r*e*cos(tau*i/n),r+r*e*sin(tau*i/n)) if deitada else (r*e*cos(tau*i/n),r*e*sin(tau*i/n),.42+k*1.1)) for i in range(n)] for k,e in perfil]
    rings(q,aneis,'Madeira clara')
    for k,e in ((-.3,.92),(-.12,1.005),(.12,1.005),(.3,.92)):
        rings(q,[[((k*1.1+o,(r*e+.012)*cos(tau*i/n),r+(r*e+.012)*sin(tau*i/n)) if deitada else ((r*e+.012)*cos(tau*i/n),(r*e+.012)*sin(tau*i/n),.42+k*1.1+o)) for i in range(n)] for o in (-.02,.02)],'Ferro')


def galinha(q, m='Pano branco'):
    q = Peca(q,0.,0.,0.,0.,1.25)
    lathe(q,0.,0.,[(.05,.03),(.09,.075),(.15,.08),(.2,.03)],m,7,stretch=.66)
    q.tube((-.05,0.,.16),(-.12,0.,.23),.035,m,.012,n=5)
    q.tube((.05,0.,.16),(.075,0.,.25),.028,m,.026,n=5)
    q.tube((.08,0.,.25),(.125,0.,.245),.012,'Pano amarelo',.003,n=4)
    q.block(.075,0.,.285,.045,.012,.03,'Vermelho')
    for s in (-1,1):
        q.tube((0.,.02*s,.06),(0.,.02*s,0.),.007,'Pano amarelo',n=3)


def molho(x, d, h=.8):
    """A stook of maize straw, tied below its tassels."""
    z = solo(x,d)
    lathe(p,x,d,[(z-.05,.25*h),(z,.27*h),(z+.4*h,.17*h),(z+.66*h,.07*h),(z+.7*h,.03*h)],'Palha',9,sorte.uniform(0,1.))
    span = TreeSpan(x,d,z,folhas)
    for j in range(16):
        a, r = 2.4*j+vento_.uniform(-.2,.2), h*vento_.uniform(.1,.2)
        q, lado = xyz(x+.05*h*cos(a),d+.05*h*sin(a),z+.62*h), xyz(-sin(a),cos(a),0)*.03*h
        e = q+xyz(cos(a),sin(a),0)*r+alem*h*vento_.uniform(.2,.42)
        folhas.face([q-lado,q+lado,e],MILHO[3] if j%3 else MILHO[2])
        if j%2:
            q = xyz(x+.17*h*cos(a),d+.17*h*sin(a),z+.42*h)
            folhas.face([q-lado*1.3,q+xyz(cos(a),sin(a),0)*.12*h-alem*.42*h,q+lado*1.3],MILHO[3])
    span.finish()


def ovelha(q, m='Pano branco'):
    lathe(q,0.,0.,[(.17,.1),(.24,.2),(.36,.235),(.47,.18),(.52,.06)],m,9,stretch=.66)
    q.tube((.17,0.,.42),(.3,0.,.47),.075,m,.06,n=6)
    q.tube((.28,0.,.47),(.4,0.,.4),.052,'Focinho',.03,n=6)
    for u in (-.11,.12):
        for s in (-1,1):
            q.tube((u,.07*s,.22),(u,.07*s,0.),.022,'Focinho',n=4)


def cao(q, m='Pano branco'):
    """A farm dog that sits."""
    q.tube((-.1,0.,.1),(.06,0.,.3),.09,m,.07,n=7)
    q.tube((.06,0.,.3),(.1,0.,.4),.05,m,.05,n=6)
    q.tube((.08,0.,.42),(.2,0.,.39),.052,m,.028,n=6)
    for s in (-1,1):
        q.tube((.07,.045*s,.28),(.09,.045*s,0.),.024,m,n=4)
        q.tube((.07,.04*s,.46),(.04,.075*s,.4),.024,'Pelo escuro',.012,n=4)
    q.tube((-.14,0.,.06),(-.28,.05,.1),.022,m,.01,n=4)


p = city_parts()
ermida(posto(p,17.7,1.2,.1,1.,.06))
livre.reserve(17.7,1.2,2.6,4.,.1,fixed=True)
cruzeiro(posto(p,3.5,-28.2,.12,1.,.02))
livre.reserve(3.5,-28.2,1.8,1.8,.12,fixed=True)
poco(posto(p,11.5,-26.9,-.3))
livre.reserve(11.5,-26.9,1.2,1.2,fixed=True)
for x,d,t,deitada in ((16.6,-27.,-.36,False),(17.3,-26.7,-.36,False),(-18.2,-36.5,.1,True),(-14.1,-36.6,.1,False)):
    pipa(posto(p,x,d,t),.27,deitada)
for i in range(13):
    x, d = (12.2+vento_.uniform(-1.6,2.6),-27.2+vento_.uniform(-.9,.7)) if i < 8 else (-15.+vento_.uniform(-2.,1.6),-37.2+vento_.uniform(-.5,.5))
    galinha(posto(p,x,d,vento_.uniform(0,tau)),('Pano branco','Pelo','Pano branco','Pelo escuro','Laje clara')[i%5])
cao(posto(p,13.1,-27.9,2.6))
for i in range(12):                                 # stooks on the stubble by the bridge
    u, v = (i%3-1)*1.4+vento_.uniform(-.15,.15)+.3*(i//3%2), (i//3-1.5)*1.35+vento_.uniform(-.15,.15)
    molho(12.6+cos(-.5)*u-sin(-.5)*v,-12.2+sin(-.5)*u+cos(-.5)*v,vento_.uniform(.8,.96))
livre.reserve(12.6,-12.2,4.4,5.6,-.5,fixed=True)
for i,(x,d) in enumerate(((-14.6,-49.),(-15.8,-50.1),(-13.6,-50.6),(-16.9,-48.6),(-15.2,-51.8),(-17.6,-51.),(-13.9,-47.6),(-18.6,-49.6))):
    ovelha(posto(p,x,d,vento_.uniform(0,tau),1.06),'Pano branco' if i != 3 else 'Pelo escuro')
gente(p,-12.6,-49.,2.8,parada=True,chapeu='Palha')
for x,d in ((11.4,-35.4),(12.2,-37.3),(14.9,-35.3),(13.6,-36.2),(-12.9,-31.4)):          # pumpkins
    bola(posto(p,x,d),0.,0.,.1,.17,'Pano laranja',10,.72)
q = posto(p,10.6,-36.9,.3)                          # the scarecrow
q.vertical(0.,0.,-.1,.8,.02,'Madeira',n=4)
q.tube((-.34,0.,.62),(.34,0.,.62),.05,'Pano azul',n=5)
q.vertical(0.,0.,.4,.7,.1,'Pano azul',.09,n=6)
q.vertical(0.,0.,.72,.86,.06,'Palha',.06,n=6)
q.vertical(0.,0.,.84,.87,.17,'Palha',.16,n=8)
muro_seco(p,[(3.5,-39.4),(3.3,-46.),(3.4,-53.),(3.9,-61.)],.34)
muro_seco(p,[(-11.9,-40.6),(-11.7,-46.4),(-12.2,-53.),(-12.4,-59.)],.36)
muro_seco(p,[(14.,-3.),(12.2,-5.4),(10.9,-8.2)],.3)
POMAR = [(x,d) for x in (15.8,18.1,20.4) for d in (-30.4,-32.9,-35.4)]
for x,d in POMAR:
    macieira(p,x,d,sorte.uniform(1.4,1.65))
    livre.reserve(x,d,1.2,1.2,fixed=True)
p.draw('Quintal',0,0,0)


def ao_longe(parts, nome, x, d, volta=0., k=1., flood=0., sink=.12, haze=None):
    """Stand something in the fields beyond the river, with the haze and the size of its place."""
    livre.reserve(x,d,2.4*k,2.*k,volta,fixed=True)
    zs = [solo(x+a*k,d+b*k) for a in (-1.,1.) for b in (-1.,1.)]
    return bd.put(parts,nome,x,d,min(zs)-sink*k,volta,haze=VILA.air(d) if haze is None else haze,flood=flood,scale=k,sky=.1)


def lote_de(f, *a, **k):
    b = city_parts()
    f(Peca(b),*a,**k)
    return b


for x,d,t,k,a,m,telha,var in ((-1.6,23.6,.24,.92,(3.2,2.4,2),'Granito lavrado','Telha velha',True),(.9,22.8,.24,.86,(2.2,2.,1),'Cal branca','Telha',False),(20.,26.6,.4,.9,(2.8,2.2,2),'Cal branca','Telha',False),(-6.4,27.2,.3,.9,(2.8,2.2,2),'Granito lavrado','Telha velha',False),
                          (-19.4,24.8,.3,1.,(3.2,2.4,2),'Cal branca','Telha',True),(-22.6,21.4,.3,1.,(2.8,2.4,2),'Cal creme','Telha nova',False),(-15.2,32.,.34,1.,(3.,2.4,2),'Cal branca','Telha velha',False),(-11.2,33.6,.3,1.,(2.8,2.4,2),'Cal branca','Telha',False),
                          (20.8,30.8,.2,1.,(3.2,2.4,2),'Granito lavrado','Telha',True),(27.4,30.6,.2,1.,(3.,2.4,2),'Cal branca','Telha velha',False)):
    ao_longe(lote_de(casal,*a,muro=m,telha=telha,varanda=var,liv=1),'Casal',x,d,t,k*mini(d))
for x,d in ((.1,20.9),(-3.4,22.2),(8.4,21.4),(4.6,26.8),(-14.2,25.6),(19.2,28.4)):
    ao_longe(lote_de(meda),'Meda',x,d,0.,1.05*mini(d))
ao_longe(lote_de(espigueiro),'Espigueiro',2.7,22.2,.2,.8*mini(22.),sink=0.)

surface('Lago','4f8a8c',.1,.2)
b = city_parts()
b.face([(LAGO[0]+1.32*LAGO[2]*cos(a),LAGO[1]+1.32*LAGO[3]*sin(a),ZLAGO) for a in np.linspace(0,tau,40,endpoint=False)],'Lago')
b.draw('Parque da Devesa • lago',0,0,0)
livre.reserve(LAGO[0],LAGO[1],2.7*LAGO[2],2.7*LAGO[3],fixed=True)

# --- Spinning mills and the monastery ---------------------------------------------------------------------------------
group('09  •  Fiações e mosteiro')


def fabrica(w, l, n, andares=3, muro='f2ead9', lado=-1):
    """A textile mill: weaving sheds with a saw-tooth roof, and a taller spinning mill beside them."""
    b = city_parts()
    passo = w/n
    b.block(0.,0.,.36,w,l,.72,muro)
    for i in range(n):
        a = -w/2+i*passo
        b.face([(a,-l/2,.72),(a+passo,-l/2,.72),(a+passo*.16,-l/2,1.2)],muro)
        b.face([(a,l/2,.72),(a+passo*.16,l/2,1.2),(a+passo*.16,-l/2,1.2),(a,-l/2,.72)],'cool')
        b.face([(a+passo*.16,-l/2,1.2),(a+passo,-l/2,.72),(a+passo,l/2,.72),(a+passo*.16,l/2,1.2)],'Telha')
        painel(b,a+.28*passo,a+.72*passo,.2,.56,-l/2-.012,'honey' if i%3 else 'smoke')
        b.block(a,-l/2-.015,.4,.07,.05,.8,'Cantaria')
    if andares:
        c, h, u0 = 2.5,.56*andares, lado*(w/2+1.35)
        b.block(u0,0.,h/2,c,.8*l,h,'Tijolo')
        q = Peca(b,u0,0.)
        telhado(q,c,.8*l,h+.02,.5,'Telha',.1,False)
        for f,a,k in lados(q,c,.8*l):
            r = max(3,round(a/.42))
            for i in range(r):
                for j in range(andares):
                    painel(f,((i+.5)/r-.5)*a-.3*a/r,((i+.5)/r-.5)*a+.3*a/r,.14+.56*j,.46+.56*j,-.012,sorte.choice(('honey','cool','smoke','cool')))
            for j in range(1,andares):
                f.block(0.,-.01,.56*j,a,.04,.05,'Cantaria')
    return b


def mosteiro():
    """The monastery of Landim: the church with its porch and belfry on the left, the long white convent to the right of it."""
    b = city_parts()
    q = Peca(b)
    t, m = 'Cantaria clara','Cal branca'
    W, L, H = 1.9,4.2,2.
    q.block(0.,L/2,H/2-.5,W,L,H+1.,m)               # the nave, its front at v = 0
    duas_aguas(Peca(q,0.,L/2,0.,pi/2),L,W,H,.62,'Telha',m,.1)
    f = Peca(q,0.,0.)
    f.block(0.,-.06,1.32,W+.12,.16,2.68,t)
    painel(f,-W/2+.14,W/2-.14,1.,H-.06,-.15,m)
    f.face([(-W/2-.14,-.15,H),(W/2+.14,-.15,H),(0.,-.15,H+.86)],m)
    for s in (-1,1):
        f.tube((s*(W/2+.16),-.12,H),(0.,-.12,H+.9),.06,t,n=4)
        lathe(f,s*(W/2+.02),-.06,[(H,.1),(H+.12,.07),(H+.4,.015)],t,6)
    f.block(0.,-.1,H+1.1,.05,.05,.36,t)
    f.block(0.,-.1,H+1.16,.2,.05,.05,t)
    for u in (-.5,.5):
        painel(f,u-.17,u+.17,1.18,1.72,-.16,'smoke')
    f.face([(a,-.16,c) for a,c in redondo(0.,H+.12,.13,H+.26,4)],'smoke')
    g = Peca(q,0.,-.86)                             # the porch on three round arches
    g.block(0.,.36,.98,W+.3,.86,.12,t)
    for i in range(3):
        u = (i-1)*.68
        g.face([(a,-.08,c) for a,c in redondo(u,-.5,.24,.5,4)],'Sombra')
    painel(g,-W/2-.12,W/2+.12,-.5,.918,-.07,t)
    g.block(0.,.36,.2,W+.24,.84,1.46,t)
    s = Peca(q,-W/2-.46,.42)                        # the belfry
    s.block(0.,0.,1.2,.86,.86,3.4,m)
    for f,a,k in lados(s,.86,.86):
        for e in (-1,1):
            f.block(e*.4,-.01,1.2,.1,.04,3.4,t)
        f.block(0.,-.02,2.14,.94,.06,.07,t)
        f.face([(c,-.02,e) for c,e in redondo(0.,2.28,.18,2.58,4)],'Sombra')
        painel(f,-.08,.08,1.2,1.5,-.012,'smoke')
    rings(s,[ret(.5,.5,2.9),ret(.5,.5,3.),ret(.36,.36,3.06),ret(.33,.33,3.2),ret(.03,.03,3.9)],t)
    c = Peca(q,W/2+4.6,.95)                         # the convent, two storeys of windows
    c.block(0.,0.,.7,9.1,1.9,2.6,m)
    for f,a,k in lados(c,9.1,1.9):
        n = 13 if k%2 == 0 else 3
        f.block(0.,-.02,1.97,a+.04,.07,.07,t)
        f.block(0.,-.01,1.04,a,.04,.05,t)
        for i in range(n):
            u = ((i+.5)/n-.5)*(a-.2)
            painel(f,u-.15,u+.15,1.24,1.8,-.012,t)
            painel(f,u-.1,u+.1,1.29,1.75,-.02,sorte.choice(('smoke','cool','honey','cool')))
            if i == n//2 and k == 0:
                f.face([(e,-.012,z) for e,z in redondo(u,-.3,.24,.56,4)],t)
                f.face([(e,-.02,z) for e,z in redondo(u,-.3,.18,.56,4)],'Porta verde')
            else:
                painel(f,u-.11,u+.11,.28,.74,-.012,t)
                painel(f,u-.07,u+.07,.32,.7,-.02,'smoke')
    telhado(c,9.1,1.9,2.02,.52,'Telha',.12)
    for u in (-2.6,.8,3.4):
        chamine(c,u,.2,2.1,2.86)
    e = Peca(q,W/2+8.2,3.4,0.,pi/2)                 # a wing behind it
    e.block(0.,0.,.6,4.4,1.6,2.2,m)
    telhado(e,4.4,1.6,1.72,.46,'Telha',.1)
    return b


LANDIM = (10.7,31.4,-.2,.5)
x, d, t, k = LANDIM
bd.put(mosteiro(),'Mosteiro de Landim',x,d,solo(x+1.4,d-.6)-.02,t,haze=.05,flood=.5,scale=k,sky=.1)
livre.reserve(x+2.6,d+.6,9.,4.2,t,fixed=True)
VILA.reserve(x+2.6,d+.6,9.,4.6,t)
b = city_parts()
for u in (2.2,4.5,6.8,9.1):                         # box hedges round the beds
    for v in (-2.,-3.9):
        for a,c,w,l in ((0.,-.72,1.9,.14),(0.,.72,1.9,.14),(-.88,0.,.14,1.3),(.88,0.,.14,1.3)):
            X, D = x+k*((u+a)*cos(t)-(v+c)*sin(t)), d+k*((u+a)*sin(t)+(v+c)*cos(t))
            Peca(b,X,D,solo(X,D),t,k).block(0.,0.,.06,w,l,.34,'Buxo')
b.draw('Jardim das camélias',0,0,0)
CAMELIAS = [(x+k*(u*cos(t)-v*sin(t)),d+k*(u*sin(t)+v*cos(t))) for u in (1.8,2.6,4.1,4.9,6.4,7.2,8.7,9.5) for v in (-2.,-3.9)]
for x,d,t,a,altos in ((-5.8,31.4,.3,(4.4,2.7,6,3,'f2ead9',-1),((2.75,.5,4.4),)),(4.4,34.2,-.12,(4.8,2.8,6,3,'e9d3b2',1),((-2.9,.4,4.7),(-3.5,-.5,3.6))),(-20.4,33.4,.3,(4.4,2.6,6,2,'f2ead9',1),((-2.7,.3,3.9),))):
    k = 1.1*mini(d)
    z = min(solo(x-1.6,d),solo(x+1.6,d))-.06
    bd.put(fabrica(*a),'Fiação',x,d,z,t,haze=VILA.air(d),scale=k,sky=.1)
    livre.reserve(x,d,8.*k,3.6*k,t,fixed=True)
    VILA.reserve(x,d,8.*k,3.6*k,t)
    for u,v,h in altos:
        X, D = x+k*(u*cos(t)-v*sin(t)), d+k*(u*sin(t)+v*cos(t))
        bd.put(bd.chimney(h,r=.2,tone='b5674a',bands=None,lights=False),'Fiação • chaminé',X,D,z,haze=VILA.air(D),scale=k,sky=.1)
        if h > 4.:
            bd.plume('Fiação',X,D,z+k*(h-.12),1.9*k,mouth=.12*k,lean=.8,wide=.13,haze=.12,paint=False)

# --- The distance -----------------------------------------------------------------------------------------------------
group('10  •  Horizonte')


def torre_de_azulejos(h):
    """The tower of the cultural foundation: ten storeys of windows between broad fields of blue, yellow and white tiles."""
    b = city_parts()
    w = .3*h
    b.block(0.,0.,.5*h,w,w,h,branco_)
    b.block(.1*h,-.02*h,.06*h,.95*h,.62*h,.12*h,'e9e3d6')                              # the low building at its foot
    b.block(.1*h,-.02*h,.125*h,.98*h,.65*h,.014*h,'Cantaria clara')
    b.block(0.,0.,1.015*h,.9*w,.9*w,.05*h,'e9e3d6')
    for f,a,k in lados(b,w,w):
        n, m = 4,10
        for j in range(m):
            for i in range(n):
                u0, z0, c, e = -a/2+i*a/n, .15*h+j*.083*h, a/n, .083*h
                q = (i+j) if k == 0 else (i-j)
                tom = (azul,anil,amarelo,branco_,azul,amarelo)[(q+(j//4)*2)%6]
                painel(f,u0+.03*c,u0+c-.03*c,z0+.02*e,z0+.98*e,-.006*h,tom)
                outro = (branco_,azul,azul,azul,amarelo,branco_)[(q+(j//4)*2)%6]
                if (i+2*j)%3 == 0:                  # quarter circles and triangles
                    s = 1 if (i+j)%2 else -1
                    x0 = u0+(.03*c if s > 0 else .97*c)
                    f.face([(x0,-.0085*h,z0+.02*e)]+[(x0+s*.9*c*cos(t),-.0085*h,z0+.02*e+.92*e*sin(t)) for t in ([0.,.52,1.05,pi/2] if s > 0 else [pi/2,1.05,.52,0.])][::1],outro)
                elif (i+2*j)%3 == 1:
                    f.face([(u0+.03*c,-.0085*h,z0+.02*e),(u0+.97*c,-.0085*h,z0+.02*e),(u0+.97*c,-.0085*h,z0+.98*e)],outro)
        for i in (0,1):                             # the narrow strip of windows at the edges
            painel(f,(-a/2 if i == 0 else a/2-.02*h),(-a/2+.02*h if i == 0 else a/2),.15*h,.98*h,-.01*h,'smoke')
    return b


def capela(k=1.):
    """A white chapel with a small belfry, for the hills."""
    b = city_parts()
    q = Peca(b,0.,0.,0.,0.,k)
    q.block(0.,.5,.2,.6,1.1,.8,'f7f2e8')
    duas_aguas(Peca(q,0.,.5,0.,pi/2),1.1,.6,.6,.26,'b0694a','f7f2e8',.05,False)
    q.block(.4,.08,.5,.26,.26,1.4,'f7f2e8')
    rings(q,[ret(.17,.17,1.2,.4,.08),ret(.01,.01,1.6,.4,.08)],'b0694a')
    return b


def bom_jesus(serra, u):
    """The sanctuary above Braga: a white church with two towers at the head of its long stair."""
    x, d, z = serra.crest(u)
    k = 1/lente.scale(d,z)                          # metres out there that measure one metre in the frame
    v0, b = lente.see(x,d,z)[1], city_parts()
    n, passo, sobe = 9,.135,lente.rise
    D = d
    for i in range(60):                             # a plane just in front of the slope
        q = serra.slope(u,i/60)
        if lente.see(*q)[1] > v0+(n+4)*passo/sobe:
            break
        D = min(D,q[1]-.8)

    def plano(s, h, y=0.):
        """The point s metres beside the axis and h metres below the crest, both measured in the frame."""
        x_, z_ = lente.at(u+s,v0+h/sobe,D-y)
        return x_, D-y, z_

    def pinta(pts, m, y=0.):
        b.face([plano(s,h,y) for s,h in pts],m)
    for i in range(n):                              # white terraces that widen downhill, each with its two flights of steps
        w, h = .12+.026*i, .08+passo*i
        pinta([(-w-.045,h+passo),(w+.045,h+passo),(w,h),(-w,h)],'8f9c78')
        pinta([(-w-.02,h+.062),(w+.02,h+.062),(w,h),(-w,h)],'ece5d6',.04)
        for s in (-1,1):
            q = [(s*.03,h+.062),(s*w*.94,h+passo-.01),(s*w*.94,h+passo-.042),(s*.03,h+.032)]
            pinta(q if s > 0 else q[::-1],'d3cab8',.08)
            pinta([(s*w-.022,h+.075),(s*w+.022,h+.075),(s*w+.022,h-.04),(s*w-.022,h-.04)],'e6decd',.12)
        pinta([(-.03,h+passo-.02),(.03,h+passo-.02),(.03,h+.03),(-.03,h+.03)],'8f8a78',.1)
    h = .08+passo*n
    pinta([(-.09,h+.5),(.09,h+.5),(.055,h),(-.055,h)],'dcd2c0')
    for s in (-1,1):                                # the straight lower part between its chapels
        for j in range(3):
            a, e = s*(.2+.04*j), h+.16+.15*j
            pinta([(a-.055,e),(a+.055,e),(a+.055,e-.09),(a-.055,e-.09)],'f4eee2',.1)
            pinta([(a-.07,e-.08),(a+.07,e-.08),(a,e-.15)],'b06a4d',.12)
    bd.put(b,'Escadório',0.,0.,0.,haze=.27,flood=.5,paint=True,sky=.07)
    b, acaso = city_parts(), Random(8)
    for i in range(54):                             # the wood closes in on both sides
        h, s = 1.75*(i+.5)/54+.06, 1 if i%2 else -1
        a, r = s*(.17+.19*min(h,1.3)+acaso.uniform(.0,.15)), acaso.uniform(.05,.095)
        pinta([(a+r*cos(tau*j/9),h-.8*r*sin(tau*j/9)) for j in range(9)],('44694d','55805a','3a5d47')[i%3],.14+.002*i)
    bd.put(b,'Bosque do santuário',0.,0.,0.,haze=.24,paint=True,sky=.06)
    bd.put(bd.church(.88*k,2,wall='Cal branca',trim='Cantaria clara',roof='redtile',head='onion',cap='stone',slim=1.25,nave=.6,clock=False),'Santuário',x,d-.2,z-.08*k,-.12,haze=.16,flood=.6,paint=True)


def horizonte():
    """From the back: the granite Gerês, the hills of Braga with the sanctuary, a ridge with wind turbines, and one wooded hill after the other."""
    h = HORIZONTE
    bd.mountains('Gerês',[(-34,1.84),(-27,2.27),(-22,1.94),(-16,2.54),(-12,2.16),(-8,1.84),(-4,1.67),(-1,1.57),(1.5,1.73),(4,2.16),(6,2.75),(7.8,3.29),(9,3.02),(10.6,3.78),(12,3.46),(13.6,4.05),(15.4,3.46),(17.6,3.78),(20,3.13),(24,2.81),(34,2.16)],d=205.,foot=h+.002,haze=.5,sky=.16,rugged=.86,rock=('a39ea8','7c7884'),cover=('7c8a84','8f9a88'),treeline=.24,seed=61,detail=.7)
    serra = bd.hills('Serra das eólicas',[(-34,2.69),(-27,3.14),(-21,2.56),(-16,2.88),(-12,2.62),(-9.2,2.69),(-6.8,2.18),(-4.2,1.92),(-1.8,2.11),(0.6,1.54),(3,1.15),(6,1.28),(10,1.66),(16,2.3),(24,2.82),(34,2.43)],d=172.,foot=h+.004,haze=.41,sky=.12,seed=33,woods=('56786c','8fa285'),detail=.6)
    braga = bd.hills('Monte de Braga',[(-34,0.24),(-5,0.36),(-1,0.6),(1.6,1.02),(3.6,1.74),(5.4,2.7),(7,3.26),(8.8,3.14),(10.8,2.58),(13.4,3),(16.4,2.4),(20,2.16),(26,2.52),(34,1.92)],d=150.,foot=h+.006,haze=.29,sky=.08,seed=17,woods=('2b5747','6a8c62'),canopy=.08,detail=.7,lights=(20,3,20))
    bd.hills('Monte do meio',[(-34,2.56),(-28,2.91),(-23,2.27),(-18,2.41),(-13.4,2.84),(-9.8,1.92),(-6.4,1.63),(-3.4,1.7),(-0.8,1.14),(2.2,0.88),(5.2,1.14),(8.6,1.56),(11.6,2.13),(15,2.7),(19,3.12),(25,2.41),(34,2.56)],d=130.,foot=h+.0075,haze=.2,sky=.05,seed=48,woods=('2a5a45','779559'),canopy=.09,lights=(34,-24,24),detail=.7)
    perto = bd.hills('Monte de São Miguel',[(-34,1.7),(-28,2.13),(-23,1.63),(-18.5,1.28),(-14,1.7),(-10.6,2.2),(-7.8,1.56),(-4.8,0.94),(-1.5,0.57),(1.5,0.48),(4.6,0.6),(8.4,0.94),(12.4,1.49),(16.6,1.99),(21,1.49),(27,1.85),(34,1.56)],d=112.,foot=h+.009,haze=.12,sky=.03,seed=27,woods=('215238','6b9146'),canopy=.13,lights=(26,-24,24),detail=.8)
    for i,(u,t) in enumerate(((-9.4,1.2),(-8.2,1.1),(-7.1,1.2),(-1.9,1.2),(-.8,1.1),(-14.4,1.2),(-16.,1.15),(-19.6,1.2),(-21.4,1.2),(18.4,1.2),(20.,1.1),(22.,1.2))):
        x, d, z = serra.crest(u)
        bd.put(bd.turbine(t/lente.scale(d,z),angle=.3+.7*i),'Aerogerador',x,d,z-.12,.12,haze=.3,paint=True)
    bom_jesus(braga,7.)
    for morro,u,t,k in ((perto,-10.6,.05,1.1),(perto,13.4,.12,1.1),(perto,-15.4,.3,1.),(perto,17.4,.2,1.)):
        x, d, z = morro.slope(u,t)
        bd.put(capela(k*.46/lente.scale(d,z)),'Capela',x,d-.5,z-.1,.25 if u < 0 else -.25,haze=.17,flood=.4,paint=True)


horizonte()


def dentro(x, d):
    """Where the kit's town may stand: beyond the fields."""
    return d > 38.2


def bairros(x, d):
    """The town in the middle, hamlets, woods and fields round it."""
    u, s = x*lente.scale(d), VILA.rng.random()
    if abs(u-.4) < 7.4 and d < 78.:
        return 'old' if s < .4 else 'quarter' if s < .72 else 'villas' if s < .86 else 'park' if s < .95 else 'square'
    if abs(u-.4) < 11. and d < 84.:
        return 'villas' if s < .56 else 'quarter' if s < .66 else 'copse' if s < .84 else 'field'
    return 'villas' if s < .3 else 'field' if s < .58 else 'copse' if s < .88 else 'village'


def na_vila(parts, u, topo, volta, nome, k=1., flood=0., haze=None, clear=.3, sink=.05):
    """Stand something in the town where its foot shows at (u, topo) in the frame."""
    x, d = VILA.spot(u,topo)
    VILA.put(parts,x,d,volta,name=nome,scale=k*VILA.size(d),haze=haze,flood=flood,sink=sink,clear=clear)
    return x, d


na_vila(torre_de_azulejos(5.6),.9,.4385,.42,'Torre de azulejos',1.24,flood=.2,haze=.05)
na_vila(bd.church(4.6,1,wall='cream',trim='stone',roof='redtile',head='dome',cap='stone',slim=1.2),-3.7,.4395,.5,'Igreja matriz',1.1,flood=.35)
na_vila(bd.church(3.8,2,wall='white',trim='stone',roof='redtile',head='pyramid',cap='redtile'),4.7,.4365,-.4,'Igreja',1.1,flood=.3)
na_vila(bd.church(3.8,1,wall='white',trim='stone',roof='redtile',head='pyramid',cap='redtile'),-12.6,.436,.4,'Igreja paroquial',1.1,flood=.3)
na_vila(bd.church(3.8,1,wall='white',trim='stone',roof='redtile',head='needle',cap='stone'),18.4,.438,-.4,'Igreja paroquial',1.1,flood=.3)
VILA.fill(bairros,where=dentro,walls=('f7f2e8','f4ede0','efe3cd','e9dcc6','d9cfbf','ecd2b8'),roofs=('c4714b','b5674a','cb8057','a85e42'),rise=.2,roof=('hip','hip','flat'),old=('gable','hip','hip'),cypress=.08,pines=.34,lit=.34,lamps=0,leafy=.6,slabs=(4,5,6),apron=.5)
VILA.stats()

# --- Trees ------------------------------------------------------------------------------------------------------------
group('05  •  Árvores e vinhas')
for x,d,h,lean in ((-12.6,-7.4,2.7,.25),(-17.4,-9.6,3.,.3),(12.4,-2.6,2.6,-.2),(-24.4,-11.2,3.,.2)):
    salgueiro(x,d,solo(x,d),h,lean)
for x,d,h,t in ((-13.9,.4,2.5,CARVALHO),(-20.6,1.2,2.9,CARVALHO),(-22.6,-4.4,2.7,AMIEIRO),(-14.6,-5.,2.2,AMIEIRO),(10.4,-13.4,2.,AMIEIRO),(20.8,-3.2,2.8,CARVALHO),(22.4,-12.8,3.,CARVALHO),(21.4,2.6,2.7,CARVALHO),(13.6,-31.4,2.4,CARVALHO),(20.,-27.4,2.8,CARVALHO),
                (-10.9,-31.2,2.1,AMIEIRO),(-24.4,-34.8,2.7,CARVALHO),(18.6,-39.4,2.6,CARVALHO),(18.4,-52.6,2.7,CARVALHO),(-20.6,-55.4,2.7,AMIEIRO)):
    arvore(x,d,solo(x,d),h,t,1.22,42,11,.27,.6,3)
for x,d,h in ((11.2,-22.4,1.7),(12.6,-20.,1.6),(17.,-27.8,1.7),(9.6,-37.2,1.6),(-13.4,-37.,1.6),(-19.4,-30.9,1.6)):         # orange trees in the yards
    arvore(x,d,solo(x,d),h,LARANJEIRA,1.3,30,10,.24,.62,3)
for x,d,h,t in ((-2.6,12.6,1.9,AMIEIRO),(1.4,14.2,1.7,SALGUEIRO),(4.6,16.6,1.8,AMIEIRO),(8.2,19.4,1.7,AMIEIRO),(12.4,22.2,1.8,SALGUEIRO),(16.8,24.6,1.8,AMIEIRO),(22.6,27.2,1.9,AMIEIRO),(-14.6,13.8,2.2,CARVALHO),(-19.6,17.6,2.2,CARVALHO),(-24.,10.8,2.4,CARVALHO),(-3.2,15.2,1.7,CARVALHO),
                (13.6,8.8,1.9,AMIEIRO),(18.4,12.2,1.9,SALGUEIRO),(23.6,13.8,2.,AMIEIRO)):
    arvore(x,d,solo(x,d),h*.95,t,1.25,22,9,.24,.7,2)
for x,d,h in ((-3.7,18.9,2.9),(-4.4,19.4,2.5),(14.2,34.6,2.7),(15.2,34.2,3.),(16.4,34.8,2.8),(17.4,34.,2.6),(9.6,34.4,2.5),(8.8,34.,2.7),(-13.4,17.9,2.9),(-12.7,18.4,2.5)):
    eucalipto(x,d,solo(x,d),h)
for x,d,h in ((-1.9,28.4,1.9),(-.9,29.2,1.7),(1.2,27.6,1.8),(2.1,28.2,1.6),(-9.6,24.2,2.1),(-10.4,24.9,1.8),(20.6,33.4,2.1),(21.8,32.6,2.2),(23.,33.6,2.)):
    pinheiro(x,d,solo(x,d),h,1.1)
for _ in range(210):                                # hedges and bushes along the lanes and the river
    linha, afasta = vento.choice(((ESTRADA_N,.95),(ESTRADA_S,1.05),(COSTA_N,-1.4),(COSTA_S,1.5),(COSTA_N,-1.),(COSTA_S,1.1)))
    s = vento.uniform(1.,linha.longo-1.)
    lado = vento.choice((-1,1)) if linha in (ESTRADA_N,ESTRADA_S) else 1
    x, d, _ = linha.em(s,lado*afasta*vento.uniform(.9,1.3))
    if abs(x) > lente.reach(d)+1. or d > 34. or not livre.fits(x,d,.6,.6) or linha is COSTA_S and -8. < x < 9. and d < -8. or linha is COSTA_N and x > -10. and d < 6.:
        continue
    moita(x,d,solo(x,d),vento.uniform(.35,.75)*mini(d),vento.choice((CARVALHO,AMIEIRO,SALGUEIRO)),6,1.2)
for i in range(230):                                # reeds
    linha = COSTA_S if i%2 else COSTA_N
    s = vento.uniform(8.,linha.longo-4.)
    x, d, _ = linha.em(s,vento.uniform(-.15,.35)*(1 if linha is COSTA_S else -1))
    if abs(x) > lente.reach(d) or not livre.fits(x,d,.4,.4) or -6. < x < 5.5 and d < -16. or 6.4 < x < 9. and -12. < d < -6.:
        continue
    juncos(x,d,float(nivel(x,d))-.05,vento.uniform(.45,.8)*mini(d))
for c,w in PEGOES:                                  # ferns and grass on the steps of the cutwaters
    for i in range(12):
        x, d, z = PONTE.ponto(c+vento.uniform(-.34,.34)*w,-LARGA-vento.uniform(.05,.4),tabuleiro(c)-.66-.12*w+.14*vento.randint(0,3)+.03)
        ramo(xyz(x,d,z),.13,.1,AMIEIRO,5,.95,1)
for _ in range(120):
    c, r, nasce = vento.choice(ARCOS)
    u = c+vento.uniform(-1.3,1.3)*r
    if abs(u-c) < r and tabuleiro(u)-.2 < nasce+sqrt(max(0.,r*r-(u-c)**2))+.24:
        continue
    x, d, z = PONTE.ponto(u,-LARGA-.03,vento.uniform(max(-.7,nasce+sqrt(max(0.,r*r-(u-c)**2))+.24 if abs(u-c) < r else -.7),tabuleiro(u)-.18))
    ramo(xyz(x,d,z),vento.uniform(.07,.13),vento.uniform(.08,.14),vento.choice((AMIEIRO,VIDEIRA)),4,.95,1)
for a,b,w,l,t in HORTAS:                            # cabbages in rows, beans on poles
    for i in range(int(l/.5)):
        for j in range(int(w/.4)):
            u, v = (j+.5)*.4-w/2, (i+.5)*.5-l/2
            x, d = a+cos(t)*u-sin(t)*v, b+sin(t)*u+cos(t)*v
            if (i+3*j)%11:
                couve(x+vento.uniform(-.05,.05),d+vento.uniform(-.05,.05),vento.uniform(.36,.56) if i%2 else vento.uniform(.2,.3))
for x,d,h in ((12.1,-26.9,.6),(12.9,-27.,.66),(16.1,-27.9,.62),(-18.7,-36.7,.62),(-19.3,-36.9,.6),(-10.2,-7.6,.6),(-10.9,-8.,.56),(5.,-35.6,.62),(4.7,-36.6,.66),(4.6,-37.7,.6),(8.6,-29.4,.58),(9.3,-29.1,.62),(1.2,-33.,.62),(1.1,-32.,.56),
              (.6,-43.2,.7),(.5,-44.3,.66),(.7,-49.,.7),(.6,-50.1,.72),(4.3,-49.6,.62),(4.5,-51.,.66),(16.9,-.9,.56),(18.9,-1.,.56)):
    hortensia(x,d,h)
for x,d in CAMELIAS:
    z = solo(x,d)
    moita(x,d,z,.5,CARVALHO,6,1.)
    for j in range(9):
        a, r = 2.4*j, .19*sqrt((j+.5)/9)
        q, s, u = xyz(x+r*cos(a),d-.05+r*sin(a),z+.42-.5*r), xyz(.032,0,.01), xyz(0,.015,.032)
        flores.face([q-s-u,q+s-u,q+s+u,q-s+u],(6,7,6,2)[(j+int(9*x))%4])
for x,d,h in ((3.,30.3,1.7),(8.9,30.7,1.5)):
    salgueiro(x,d,solo(x,d),h,0.,150)
folhas.flush('Crown clusters • margens')['breeze'] = .24
lenha.draw('Troncos',0,0,0)

# --- The near bank ----------------------------------------------------------------------------------------------------
group('11  •  Vindima')


def lanterna(q):
    """An iron lantern on a granite post."""
    q.block(0.,0.,.4,.15,.15,1.,'Cantaria')
    q.block(0.,0.,.93,.2,.2,.06,'Cantaria clara')
    q.vertical(0.,0.,.95,1.2,.022,'Ferro',n=5)
    lathe(q,0.,0.,[(1.18,.05),(1.21,.085),(1.38,.105),(1.4,.05)],'Candeia',6)
    lathe(q,0.,0.,[(1.385,.13),(1.41,.13),(1.5,.03),(1.56,.012)],'Ferro',6)


def escada(q, l=1.35):
    """A ladder against the edge of a pergola."""
    for s in (-1,1):
        q.tube((.12*s,-.52,0.),(.085*s,-.02,l),.02,'Madeira clara',n=4)
    for i in range(7):
        t = (i+.6)/7
        q.tube((-.11,-.52+.5*t,l*t),(.11,-.52+.5*t,l*t),.014,'Madeira clara',n=4)


p = city_parts()
for (x0,d0,w,l,t),lugares in ((RAMADAS[0],((-3.6,1),(-1.9,0),(-.6,2),(1.1,0),(2.4,1),(4.,0))),(RAMADAS[1],((-4.4,0),(-2.9,1),(-1.2,2),(.6,0),(2.2,1),(3.9,2))),(RAMADAS[3],((-2.8,1),(-.6,0),(1.8,2))),(RAMADAS[4],((-2.6,1),(0.,0),(2.4,1)))):
    for u,modo in lugares:
        x, d = x0+cos(t)*u+sin(t)*(l/2+.3), d0+sin(t)*u-cos(t)*(l/2+.3)
        q = posto(p,x,d,t)
        if modo == 1:                               # on a ladder
            escada(Peca(q,0.,.22),1.28)
            pessoa(Peca(q,0.,-.12,.4,pi/2),.66,cor=sorte.choice(('c9503f','f1e6d2','3f6a8f','e2ad55')),bracos=1.,parada=True,chapeu='Palha')
        elif modo == 2:                             # reaching up from the ground
            pessoa(Peca(q,0.,-.05,0.,pi/2+.3),.66,saia=sorte.choice(('5e7f63','39506a','c9503f')),bracos=1.,parada=True,chapeu='Palha')
        else:
            pessoa(Peca(q,.1,-.5,0.,sorte.choice((0.,pi))),.64,saia=sorte.choice(('8d5f86','3f6a8f')),cesto=sorte.choice(('Uva','Uva branca')))
        for e,v in ((.42,-.25),(.78,-.5))[:1+(modo > 0)]:
            cesto(q,e,v,.21,sorte.choice(('Uva','Uva','Uva branca')))
q = posto(p,.9,-36.5,.12)                           # the wooden tubs for the grapes, by the path
for u,v,r in ((-1.3,.0,.36),(-.5,.16,.36),(.3,-.02,.36)):
    lathe(q,u,v,[(0.,r),(.62,.84*r),(.62,.74*r),(.5,.76*r)],'Madeira clara',14,caps=False)
    for z in (.12,.46):
        lathe(q,u,v,[(z,(1.012-.26*z)*r+.004),(z+.05,(1.0-.26*z)*r+.004)],'Ferro',14,caps=False)
    lathe(q,u,v,[(.5,.77*r),(.66,.55*r),(.74,.1*r)],'Uva escura',10)
    for i in range(18):
        a, e = 2.4*i, .68*r*sqrt((i+.5)/18)
        bola(q,u+e*cos(a),v+e*sin(a),.74-.6*e,.055,('Uva','Uva escura','Uva','Uva branca')[i%4],5)
pessoa(Peca(q,.9,-.1,0.,pi),.66,cor='f1e6d2',bracos=.6,parada=True)
for x0,d0,w,l,t in RAMADAS:
    for u in (-.3,.0,.3):
        x, d = x0+cos(t)*u*w+sin(t)*.2*l, d0+sin(t)*u*w-cos(t)*.2*l
        z = solo(x,d)
        lathe(p,x,d,[(z+.74,.03),(z+.77,.07),(z+.88,.07),(z+.93,.02)],'Candeia',8)
        p.tube((x,d,z+.92),(x,d,z+1.1),.008,'Ferro',n=3)
        LUZES.append(((x,d,z+.66),24.))
for s,o in ((4.,-1.05),(12.6,1.05),(20.6,-1.05),(28.6,1.05),(37.4,-1.),(45.6,1.),(53.,-1.),(60.6,1.)):
    x, d, t = ESTRADA_S.em(s,o)
    lanterna(posto(p,x,d,t))
    LUZES.append(((x-.12,d-.2,solo(x,d)+1.5),46.))
for s,o in ((5.6,.95),(13.6,-.95),(21.6,.95)):
    x, d, t = ESTRADA_N.em(s,o)
    lanterna(posto(p,x,d,t,mini(d)))
    LUZES.append(((x-.12,d-.2,solo(x,d)+1.5*mini(d)),32.))
p.draw('Vindimadores',0,0,0)

p = city_parts()                                    # the washing place: a row of sloping slabs at the water
S_LAVA = float(COSTA_S.perto(7.8,-9.2)[1])
for i in range(6):
    x, d, t = COSTA_S.em(S_LAVA-2.2+.86*i,.12)
    q = Peca(p,x,d,CHEIA+.0,t)
    q.add([(u,v,z) for u in (-.36,.36) for v,z in ((-.42,.02),(-.42,-.5),(.34,-.5),(.34,.34))],((0,3,2,1),(4,5,6,7),(0,4,7,3),(0,1,5,4),(3,7,6,2)),'Laje clara')
    if i in (0,2,3,5):
        k = Peca(q,0.,.52,.32,-pi/2)
        pessoa(k,.54,saia=('c9503f','39506a','5e7f63','8d5f86')[i%4],cor=('f1e6d2','e2ad55','f1e6d2','6fa3b8')[i%4],sentada=True,bracos=.3)
        q.block(.02,-.1,.23,.3,.2,.05,'Pano branco')
    if i%2:
        lathe(q,.4,.8,[(.3,.12),(.46,.17),(.47,.14)],'Verga',9)
        bola(q,.4,.8,.5,.13,'Pano branco',7,.6)
for i in range(6):                                  # linen bleaching on the grass
    x, d = 8.6+1.25*(i%3)-.16*(i//3), -15.1-1.5*(i//3)+.5*(i%3)
    k, n = [], 4
    c_, s_ = cos(.35),sin(.35)
    em_ = lambda u, v: (x+c_*u-s_*v,d+s_*u+c_*v)
    for a in range(n):
        for b_ in range(n):
            q = [em_(-.48+.96*(a+e)/n,-.6+1.2*(b_+f)/n) for e,f in ((0,0),(1,0),(1,1),(0,1))]
            p.face([(X,D,solo(X,D)+.045) for X,D in q],'Pano branco')
for x,d,t,w in ((6.6,-23.8,.5,2.2),(7.4,-22.4,.5,1.9)):          # sheets on the line
    q = posto(p,x,d,t)
    for s in (-1,1):
        q.vertical(s*w/2,0.,-.1,.92,.022,'Madeira',n=5)
    q.tube((-w/2,0.,.88),(w/2,0.,.88),.007,'Caixilho',n=3)
    n = 5
    for i in range(n):
        a, b_ = -w/2+.1+(i+.5)*(w-.2)/n, sorte.uniform(.36,.56)
        m, e = ('Pano branco','Pano branco','Pano azul','Pano branco','Pano vermelho')[(i+int(3*x))%5], .4*(w-.2)/n
        q.face([(a-e,-.02,.88-b_),(a+e,.02,.88-b_),(a+e,0.,.88),(a-e,0.,.88)],m)
        q.face([(a-e,.004,.88),(a+e,.004,.88),(a+e,.024,.88-b_),(a-e,-.016,.88-b_)],m)
p.draw('Lavadouro',0,0,0)

p = city_parts()                                    # the jetty with a table laid for the pickers
S_CAIS = float(COSTA_S.perto(-.6,-23.2)[1])
x, d, t = COSTA_S.em(S_CAIS,0.)
q = Peca(p,x,d,-.42,t)
for i in range(20):
    q.block(0.,1.3-.3*i,.0,1.9,.27,.06,'Madeira clara' if i%3 else 'Tábuas')
for u in (-.84,.84):
    for v in (-4.3,-3.2,-2.1,-1.,0.,1.):
        q.vertical(u,v,-1.7,.14 if v > -4.2 else .55,.06,'Madeira',n=7)
    q.block(u,-1.5,-.06,.1,5.7,.08,'Madeira')
m = Peca(q,0.,-2.5,.03,pi/2)
m.block(0.,0.,.32,1.5,.52,.04,'Pano branco')
for s in (-1,1):
    m.block(0.,s*.24,.24,1.52,.02,.16,'Pano vermelho')
    m.block(0.,s*.52,.18,1.5,.2,.04,'Madeira')
    for u in (-.6,.6):
        m.block(u,s*.16,.15,.05,.05,.3,'Madeira')
        m.block(u,s*.52,.08,.05,.16,.16,'Madeira')
    for u in (-.5,.0,.48):
        pessoa(Peca(m,u,s*.5,.06,-s*pi/2),.56,sentada=True,bracos=sorte.choice((.2,.6)),chapeu=sorte.choice((None,'Palha',None)))
for u,v,r,tom in ((-.4,.02,.08,'Pano amarelo'),(.1,-.04,.07,'Uva'),(.46,.05,.08,'Barro')):
    bola(m,u,v,.38,r,tom,7,.7)
for u in (-.12,.28):
    m.vertical(u,.1,.34,.52,.03,'Porta verde',.012,n=6)
for u,v,volta,l,tom in ((.1,-5.1,.08,2.3,'Pano azul'),(-1.75,-3.3,pi/2-.12,2.1,'Madeira')):
    a, b_, _ = q.ponto(u,v)
    barca(Peca(p,a,b_,float(nivel(a,b_))+.02,q.volta+volta),l,tom,remador=False,passageiros=0,uvas=tom != 'Madeira')
x, d, z = q.ponto(-.1,-2.6,1.3)
LUZES.append(((x,d,z),14.))
p.draw('Cais',0,0,0)

p = city_parts()                                    # boats under way, with their wakes
for x,d,t,l,tom,n,k in ((1.9,-6.6,pi+.35,2.4,'Madeira',2,.6),(-9.4,-19.,.25,2.3,'Porta verde',1,.7),(12.6,14.,.55,2.,'Pano vermelho',1,.6)):
    k_ = mini(d)
    barca(Peca(p,x,d,float(nivel(x,d))+.02,t,k_),l,tom,passageiros=n)
    ROTAS.append((x,d,t,.5*l*k_,.17*l*k_,k))
p.draw('Barcas',0,0,0)
p = city_parts()
for x,d,t,m,k,z in ((-1.6,-13.,2.6,'Pena cinzenta',1.1,.12),(2.9,-16.,.4,'Pena branca',1.,.1),(8.2,-4.4,2.9,'Pena cinzenta',1.05,.04),(-11.2,-13.6,.5,'Pena cinzenta',1.1,.04),(-14.6,-13.4,.3,'Pena branca',1.,.04),(6.4,3.8,2.6,'Pena branca',.9,.04)):
    garca(Peca(p,x,d,float(nivel(x,d))+z,t,k),m)
p.draw('Garças',0,0,0)

p = city_parts()                                    # cattle on the water meadow, people on the lanes
for x,d,t,m in ((-19.4,-5.2,.3,'Pelo'),(-17.,-3.2,2.7,'Pelo escuro'),(-21.6,-1.4,.6,'Pelo'),(-15.8,-1.6,-.4,'Pelo'),(20.6,-16.2,2.6,'Pelo'),(21.8,-18.6,.4,'Pelo escuro')):
    boi(posto(p,x,d,t,.82),m,.04)
for s,o in ((2.,.2),(5.6,-.2),(9.4,.1),(14.,.2),(14.5,-.2),(20.,.1),(25.6,-.2),(26.2,.2)):
    x, d, t = ESTRADA_N.em(s,o)
    gente(p,x,d,t+sorte.choice((0.,pi)),GENTE*mini(d))
for s,o in ((3.,.2),(8.4,-.2),(8.9,.2),(16.,.1),(21.4,-.25),(27.6,.2),(28.2,-.1),(33.4,.2),(33.9,-.2),(38.4,-.5),(52.6,.3),(53.,-.1),(59.,.1)):
    x, d, t = ESTRADA_S.em(s,o)
    gente(p,x,d,t+sorte.choice((0.,pi)),.56)
for x,d in ((2.4,-26.6),(1.7,-27.4),(-.2,-28.2),(5.6,-28.6),(7.9,-30.2),(8.6,-35.),(5.,-25.2)):
    gente(p,x,d,None,.56)
x, d, t = ESTRADA_S.em(float(ESTRADA_S.perto(1.95,-45.4)[1]),-.02)
tractor(posto(p,x,d,t+pi,1.06,.03))
p.draw('Gente dos caminhos',0,0,0)
for _ in range(1500):                               # daisies and poppies in the grass
    x, d = vento.uniform(-20.,20.), vento.uniform(-60.,-20.)
    if COSTA_S.perto(x,d)[0] > .9 and livre.fits(x,d,.1,.1) and ESTRADA_S.perto(x,d)[0] and risco(x,d,ESTRADA_S.p[::4]) > .9:
        flor(x,d,solo(x,d),vento.choice((2,2,3,1,4)),vento.uniform(.05,.085))
flores.flush('Terrace flowers • prado')

# --- Light and water --------------------------------------------------------------------------------------------------
group('12  •  Luz')
for i,(x,d,z) in enumerate(FUMO):
    bd.plume('Locomotiva',x,d,z,1.5,mouth=.07,lean=.55,wide=.16,haze=.02,seed=4,paint=False)
for nome,baixo,alto,forca in (('Granito da ponte',-1.1,2.2,1.15),('Granito da abóbada',-1.1,1.6,1.5),('Aduela',-1.,2.,1.05),('Aduela escura',-1.,2.,1.05),('Granito lavrado',-.6,2.6,.24)):
    iluminar(nome,baixo,alto,forca)
w = bd._Graph(material('Fjord'))
for soquete,v in (('Roughness',.075),('Metallic',.2),('Specular IOR Level',.5)):
    w.bs.inputs[soquete].default_value = v
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp.elements
rampa[0].color, rampa[1].color = color('2a5a4c'),color('54896b')
marca = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
cor = w.blend(w.math('MULTIPLY',marca('Fundo'),.45),w.bs.inputs['Base Color'].links[0].from_socket,color('1d4a40'))
cor = w.blend(w.math('MULTIPLY',marca('Baixio'),.6),cor,color('9aa06f'))
branco = w.math('MULTIPLY',marca('Espuma'),w.node('MapRange',w.noise(1.,3.,(6.,6.,1.)),.3,.56,.25,1.).outputs[0],clamp=True)
w.set(w.bs.inputs['Base Color'],w.blend(branco,cor,color('eef6f1')))
rio()
for c,r,_ in ARCOS[1:5]:                            # lamps below the arches
    LUZES.append((PONTE.ponto(c,0.,-.35),20.))
for (x,d,z),watts in LUZES:
    lamp('Candeeiro',xyz(x,d,z),watts,.06,'ffc27a').visible_glossy = False
