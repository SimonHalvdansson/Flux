"""Leiria. The castle with the arcaded royal palace on its wooded rock, above the old town and the small river Lis.

The camera looks north-west along a bearing of 318 degrees from the east bank: x points to 48 degrees, d to 318. From left to right as on
the map stand the square Rodrigues Lobo (309 degrees), the stadium (315), the castle (320) and the cathedral (328). The Lis runs from the
left (south) to the right (north) and away from us. The cathedral has its choir in the east, so we see its south side and turn its front away.
The bell tower stands apart from it, on the way up to the castle. The evening sun belongs in the west, on the left.

The stadium lies almost exactly behind the castle and has been moved to the left to show. The square is really closed on all sides and opens
to the park here. The windmills, and the hills with wind turbines on the right, stand elsewhere in the country around Leiria and have been moved in.

Drawn from memory, without photographs, a map or research notes. Everything counts as unchecked, above all the places of the keep and of the
chapel beside the palace, the course of the walls, the storeys and roofs of the palace, the details of the bell tower and of the cathedral, the
place of the water mill, the market, the bandstand, the round flower bed and the footbridge. The fronts of the houses, the small parish
churches between them, the kiosks, the playground, the jetty and the kitchen garden are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import bmesh
import numpy as np

from hillside import aim_camera

DESCE, ALVO = 15.,5.5
_a = radians(DESCE)
aim_camera(xyz(0.,-focus*cos(_a),ALVO+focus*sin(_a)),DESCE,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ALVO))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import lathe, polygon, rings, saloon, tricolour, tyre_offset
from hillside import Batch, TreeSpan, color, foliage, key, moments, sunrise, sunset

sorte, lente = Random(1318), bd.Lens()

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


def pedra(nome, tom, sombra, fiada=.15, velho='ab9a7c', escorre=.28):
    """Limestone in courses, darker where the rain runs down."""
    g = bd._Graph(city_bond(surface(nome,tom,.87,texture=(sombra,(2.2,2.2,2.6),.016)),True,course=fiada))
    base = g.bs.inputs['Base Color']
    cor = g.blend(nuvens(g,(.8,.8,1.1),.52,.76,.38),base.links[0].from_socket,color(velho))
    g.set(base,g.blend(nuvens(g,(2.9,2.9,.34),.57,.79,escorre),cor,color('73664f')))


for n,a,b in (('branca','f7f2e6','ddd5c3'), ('fresca','fbf7ee','e4ddce'), ('da torre','faf5ea','e2dac8'), ('antiga','ede3cf','cdbfa2'), ('creme','f2e4c6','d8c49c'), ('rosada','ecd0bd','cfa78f'), ('ocre','e6bd76','c39852')):
    cal('Cal '+n,a,b)
for n,a,b,f,e in (('Calcário do paço','f3e8cd','d8c8a5',.13,.2), ('Calcário da muralha','dfd2b5','b9a886',.12,.36), ('Calcário da Sé','eee2c9','cfbf9f',.16,.28), ('Pedra do cais','cdc3ae','9d937d',.19,.4),
                  ('Pedra molhada','7f7864','575240',.19,.3)):
    pedra(n,a,b,f,escorre=e)
for n,a,b in (('Cantaria','f5ecd7','d9ccb0'), ('Lajeado','d9cfba','b8ad95'), ('Tijoleira','c98f69','a56f4e'), ('Reboco','d8d1c2','b7ae9c'), ('Terra','9b7a56','775a3d'), ('Rocha','ddd3bc','a1967e'),
              ('Rocha escura','b3a98f','7c735e'), ('Madeira','95704f','6b4c33'), ('Madeira clara','c49d6a','a17a4a'), ('Verga','c79a5c','97703a'), ('Palha','dcc07c','b99a57')):
    surface(n,a,.88,texture=(b,(2.4,2.6,2.9),.014))
for n,a,b in (('azul','44719f','345a83'), ('anil','6d9cc4','527fa8'), ('amarela','edb947','d09a31'), ('gema','e3a53a','c08527'), ('cinzenta','bdb6a7','a0998a')):
    surface('Barra '+n,a,.82,texture=(b,(2.,2.,2.6),.006))
TELHAS = [city_pantiles(n,a,b,rib=.125,course=.075) for n,a,b in (('Telha','c9734a','8f4b30'), ('Telha nova','d8895a','a55f3b'), ('Telha velha','b0694a','764532'), ('Telha clara','d0906a','9b6146'))]
surface('Cumeeira','dd9b71',.8,texture=('b16a41',(3.,3.,3.),.01))
for n,a in (('Porta verde','37614c'), ('Porta vermelha','93402f'), ('Porta castanha','73503a'), ('Porta azul','40668a'), ('Caixilho','f8f4e9'), ('Sombra','3f372f'), ('Escuro','2b2724'), ('Pele clara','e0b08c'), ('Pele morena','b98260'),
            ('Pano branco','fbf6ea'), ('Pano vermelho','cf4436'), ('Pano azul','3f79ad'), ('Pano verde','4f8f62'), ('Pano amarelo','efbd48'), ('Pano laranja','e58a3f'), ('Barro','b96a43'), ('Limão','f4d63e')):
    surface(n,a,.72)
for n,a,r,m in (('Ferro','2c3133',.45,.45), ('Ferro verde','2f5a4a',.45,.3), ('Zinco','9aa6aa',.4,.5), ('Bronze','5f6b52',.5,.45), ('Latão','d8a94c',.3,.7)):
    surface(n,a,r,m)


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
brilho('Lume','ffb765','ffb258',dict(dawn=.35,day=.02,evening=.42,dusk=1.1,night=1.45))


def vidro(quente=False):
    return VIDROS[sorte.choice((2,3,3,4,4,5) if quente else (0,0,1,1,2,2,3,3,4,5))]


def iluminar(nome, baixo, alto, forca):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(nome))
    tom = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    plano = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    luz = g.math('MULTIPLY',g.node('MapRange',z,baixo,alto,1.3,.45).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',plano,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,tom,color('ffd6a0'),'MULTIPLY'))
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

    def cruza(self, x):
        """How far along the line it first reaches x."""
        return float(self.s[np.argmax(self.p[:,0] >= x)])

    def passos(self, s0=0., s1=None, passo=.5):
        s1 = self.longo if s1 is None else s1
        return [float(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/passo)+1))]


def fora(x, d, P):
    """The distance from the closed outline P, negative inside."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    perto, dentro = np.full(x.shape,1e9), np.zeros(x.shape,bool)
    for (a,b),(e,f) in zip(P,[*P[1:],P[0]]):
        t = np.clip(((x-a)*(e-a)+(d-b)*(f-b))/((e-a)**2+(f-b)**2),0,1)
        perto = np.minimum(perto,np.hypot(x-a-t*(e-a),d-b-t*(f-b)))
        if b != f:
            dentro ^= ((b > d) != (f > d))&(x < (e-a)*(d-b)/(f-b)+a)
    return np.where(dentro,-perto,perto)


def risco(x, d, pontos):
    """The distance from an open line of points."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    perto = np.full(np.broadcast(x,d).shape,1e9)
    for (a,b),(e,f) in zip(pontos,pontos[1:]):
        t = np.clip(((x-a)*(e-a)+(d-b)*(f-b))/((e-a)**2+(f-b)**2),0,1)
        perto = np.minimum(perto,np.hypot(x-a-t*(e-a),d-b-t*(f-b)))
    return perto


def manto(nome, xs, ds, alto, m, dentro=None, borda=(), **campos):
    """A height field over a grid. borda lists edges (line, offset, side) that it follows, campos become attributes of the mesh."""
    X, D = (a.copy() for a in np.meshgrid(xs,ds,indexing='ij'))
    lado_de_fora = np.zeros(X.shape,bool)
    for linha,o,lado in borda:
        q, s = linha.perto(X,D)
        e = lado*(q-o) < 0.
        X[e], D[e] = linha.campo(s[e],o)
        lado_de_fora |= e
    meio = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    fica = meio(lado_de_fora.astype(float)) < 1.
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


def ogiva(u, z, r, nasce, ponta=True, n=5):
    """The outline of an opening, counterclockwise from the lower left. r is half its width."""
    if ponta:
        meio = [(u+r-2*r*cos(radians(60*i/n)),nasce+2*r*sin(radians(60*i/n))) for i in range(n+1)]
        arco = meio+[(2*u-a,b) for a,b in reversed(meio[:-1])]
    else:
        arco = [(u-r*cos(pi*i/(2*n)),nasce+r*sin(pi*i/(2*n))) for i in range(2*n+1)]
    return [(u-r,z),(u+r,z)]+arco[::-1]


def vazada(q, u0, u1, z0, topo, vaos, m, *, esp=.14, dentro=None, ponta=True, n=5, verso=True, moldura=None):
    """A wall in the plane v = 0 with open arches (middle, half width, sill, springing)."""
    dentro, u = dentro or m, u0

    def campo(a, b, za, zb, ya, yb):
        if b-a > 1e-5:
            q.face([(a,0.,za),(b,0.,zb),(b,0.,yb),(a,0.,ya)],m)
            if verso:
                q.face([(b,esp,zb),(a,esp,za),(a,esp,ya),(b,esp,yb)],dentro)
    for c,r,pe,nasce in vaos:
        campo(u,c-r,z0,z0,topo,topo)
        campo(c-r,c+r,z0,z0,pe,pe)
        q.face([(c-r,0.,pe),(c+r,0.,pe),(c+r,esp,pe),(c-r,esp,pe)],dentro)
        arco = ogiva(c,pe,r,nasce,ponta,n)[2:][::-1]
        for (a,za),(b,zb) in zip(arco,arco[1:]):
            campo(a,b,za,zb,topo,topo)
            q.face([(a,esp,za),(b,esp,zb),(b,0.,zb),(a,0.,za)],dentro)
        for s in (-1,1):
            k = [(c+s*r,0.,pe),(c+s*r,esp,pe),(c+s*r,esp,nasce),(c+s*r,0.,nasce)]
            q.face(k if s < 0 else k[::-1],dentro)
        if moldura:
            b, tom = moldura
            fora_ = ogiva(c,pe,r+b,nasce,ponta,n)[2:][::-1]
            for i in range(len(arco)-1):
                q.face([(arco[i][0],-.02,arco[i][1]),(arco[i+1][0],-.02,arco[i+1][1]),(fora_[i+1][0],-.02,fora_[i+1][1]),(fora_[i][0],-.02,fora_[i][1])],tom)
        u = c+r
    campo(u,u1,z0,z0,topo,topo)
    q.face([(u0,0.,topo),(u1,0.,topo),(u1,esp,topo),(u0,esp,topo)],m)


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


def duas_aguas(q, w, l, z, alto, m, muro=None, beira=.08, cume=True, pe=None):
    """A saddle roof. The ridge runs along u, muro closes the gables from the height pe up."""
    a, b, pe = w/2+.03, l/2+beira, z-.01 if pe is None else pe
    for s in (-1,1):
        k = [(-s*a,-s*b,z),(s*a,-s*b,z),(s*a,0.,z+alto),(-s*a,0.,z+alto)]
        q.face(k,m)
        q.face([(-s*a,-s*b,z-.045),(s*a,-s*b,z-.045),(s*a,-s*b,z),(-s*a,-s*b,z)],m)
        if muro:
            k = [(s*w/2,-l/2,pe),(s*w/2,l/2,pe),(s*w/2,0.,z+alto*(1.-beira/b)-.02)]
            q.face(k if s > 0 else k[::-1],muro)
        for t in (-1,1):
            k = [(s*a,t*b,z-.045),(s*a,t*b,z),(s*a,0.,z+alto),(s*a,0.,z+alto-.05)]
            q.face(k if s*t > 0 else k[::-1],'Cumeeira')
    if cume:
        q.tube((-a,0.,z+alto+.004),(a,0.,z+alto+.004),.028,'Cumeeira',n=5)


def janela(f, u, z, w, h, m, bordo='Cantaria', liv=1, portada=None):
    """A window in the wall v = 0. (u, z) is the middle of its sill. The bars keep clear of the quarter points of the glass."""
    if liv:
        painel(f,u-w/2-.036,u+w/2+.036,z-.036,z+h+.036,-.012,bordo)
    painel(f,u-w/2,u+w/2,z,z+h,-.02,m)
    if liv:
        painel(f,u-.003,u+.017,z,z+h,-.026,'Caixilho')
        painel(f,u-w/2,u+w/2,z+.62*h,z+.62*h+.018,-.029,'Caixilho')
    if liv > 1:
        f.block(u,-.035,z-.045,w+.12,.07,.028,bordo)
        if portada:
            for s in (-1,1):
                f.block(u+s*(.77*w+.03),-.021,z+h/2,.5*w,.024,h+.02,portada)


def porta(f, u, w, h, m, bordo='Cantaria', arco=False):
    """A door from the pavement up."""
    for k,o,c in ((.05,.014,bordo),(0.,.024,m)):
        if arco:
            f.face([(a,-o,b) for a,b in ogiva(u,-.03,w/2+k,h-w/2,False,4)],c)
        else:
            painel(f,u-w/2-k,u+w/2+k,-.03,h+k,-o,c)


def varanda(f, u, z, w, fundo=.17):
    """A narrow balcony with an iron railing."""
    f.block(u,-fundo/2,z-.02,w,fundo,.035,'Cantaria')
    f.block(u,-fundo,z+.2,w,.016,.018,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.01),-fundo/2,z+.2,.016,fundo,.016,'Ferro')
    n = max(3,round(w/.075))
    for i in range(n+1):
        painel(f,u+(i/n-.5)*(w-.02)-.005,u+(i/n-.5)*(w-.02)+.005,z,z+.2,-fundo-.002,'Ferro')


# --- The lie of the land -----------------------------------------------------------------------------------------------
group('01  •  Terreno')
HORIZONTE = .437
ALTO = 6.9                                          # the castle's plateau
MEIO_DO_MONTE = .9,2.4
PLANALTO = [(-5.75,1.9),(-5.3,-.4),(-4.2,-1.8),(-1.,-2.2),(3.2,-2.2),(5.5,-1.7),(7.2,-.9),(8.,.9),(8.,3.4),(6.8,5.8),(3.8,7.2),(-1.,7.6),(-4.4,6.6),(-5.7,4.8)]
RIO = Linha([(-36,-34.4),(-27,-35.2),(-18,-35.6),(-11,-35.3),(-5.6,-34.2),(-1.,-31.4),(2.6,-27.4),(6.,-23.9),(10.4,-21.2),(15.4,-19.1),(20.6,-16.4),(26,-12.4),(31,-6.6),(35.5,1.)])
MEIO, PASSEIO = 2.1,1.55                            # half the width of the river, and the width of the promenade
ACUDES = [(RIO.cruza(-6.3),.42), (RIO.cruza(8.6),-.3)]                       # the weirs: where they cross the middle of the river, and their slant
NIVEIS = (-.42,-.82,-1.12)
CANTEIRO, CORETO = (-1.9,-22.7),(-8.1,-23.4)


def chao(x, d):
    """The ground on the far bank: the park, the town rising from it, and the rock."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    o = fora(x,d,PLANALTO)
    o = o+.35*np.sin(.9*x+.5)*np.sin(.7*d+1.)*suave(o/1.5)
    monte = ALTO-np.interp(o,[0.,.5,1.5,3.,4.5,6.,8.,11.,15.,20.,40.],[0.,.95,2.05,3.05,3.85,4.5,5.1,5.9,7.2,9.,14.])
    base = .5*suave((RIO.perto(x,d)[0]-MEIO-3.)/10.)
    return np.where(o < 0.,ALTO,base+.3*np.logaddexp(0.,(monte-base)/.3))


def margem(x, d):
    """The near bank: a path along the water, falling a little towards us."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    o = -RIO.perto(x,d)[0]
    plano = -.75*suave((-40.5-d)/6.)+.02*np.sin(.8*x)*np.sin(.6*d)
    return plano*suave((o-3.6)/1.)-1.5*(1.-suave((o-MEIO+.35)/1.7))


alto_em = lambda x, d: float(chao(x,d))
baixo_em = lambda x, d: float(margem(x,d))
livre = Plots()

SUBIDA = [(3.4,-8.6),(1.2,-7.3),(-1.,-5.5),(-3.2,-5.),(-5.,-4.6),(-5.75,-3.7)]       # the lane up to the castle gate
PASSEIOS = [[(-24,-29.4),(-17,-27.8),(-12.4,-25.2),(-8.1,-23.4),(-4.6,-22.7)],[(.8,-22.7),(4.6,-20.6),(8.6,-17.4)],[(-1.9,-25.2),(-1.6,-28.4)],[(-1.9,-20.2),(-1.4,-17.6)],[(-8.1,-21.),(-7.8,-17.6)],[(-8.3,-25.6),(-8.6,-31.)],[(-16.8,-27.6),(-15.4,-17.4)]]
PRACA = -7.6,-14.1,5.,5.2,.2                        # the square Rodrigues Lobo: middle, width, depth, turn
FRENTE = Linha([(-27,-16.2),(-18,-16.4),(-10,-16.7),(-3,-16.6),(3.4,-15.6),(9.4,-13.6),(14.6,-11.2),(19.6,-7.8),(24.5,-3.),(28,2.)])       # the first row of houses


def na_praca(x, d):
    """How far inside the square a point lies."""
    a, b, w, l, t = PRACA
    u, v = (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)
    return np.minimum(w/2-np.abs(u),l/2-np.abs(v))


def relvado(x, d):
    """How far inside a lawn a point lies."""
    o = RIO.perto(x,d)[0]
    r = np.hypot(x-CANTEIRO[0],d-CANTEIRO[1])
    c = np.hypot(x-CORETO[0],d-CORETO[1])
    e = np.minimum(np.minimum(o-MEIO-PASSEIO,-FRENTE.perto(x,d)[0]-2.1),np.minimum(np.maximum(r-3.05,1.9-r),np.maximum(c-2.1,-1.)))
    for p in PASSEIOS:
        e = np.minimum(e,risco(x,d,p)-.42)
    return np.clip(e,-.5,.5)


def ruido(x, d, k=1.):
    return np.sin(1.7*k*x+.6*np.sin(1.1*k*d))*np.sin(1.3*k*d+.8*np.sin(.9*k*x+2.))


def solo():
    """Setts, lawns, scrub and limestone on one sheet, told apart by the attributes of the mesh."""
    g = bd._Graph(surface('Chão','cbbfa6',.9,texture=('aa9d84',(1.9,1.9,1.9),.012)))
    base = g.bs.inputs['Base Color']
    marca = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    corte = lambda k, e=.012: g.node('MapRange',marca(k),-e,e).outputs[0]
    at = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    a, b = (g.math('ADD',g.math('MULTIPLY',at[0],v.x),g.math('MULTIPLY',at[1],v.y)) for v in (xyz(cos(PRACA[4]+pi/4),sin(PRACA[4]+pi/4),0.),xyz(-sin(PRACA[4]+pi/4),cos(PRACA[4]+pi/4),0.)))
    traco = [g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',q,.62)),.5)),.1) for q in (a,b)]
    grao = g.noise(1.,4.,(1.5,1.5,1.5))
    fino = g.noise(1.,3.,(7.,7.,7.))
    cor = g.blend(corte('Claro'),base.links[0].from_socket,g.blend(fino,color('cfc4ac'),color('e6dcc7')))
    ao_longo, atraves = marca('Percurso'), g.math('SUBTRACT',marca('Beira'),.88)
    losango = g.math('LESS_THAN',g.math('ADD',g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',ao_longo,.84)),.5)),2.4),g.math('DIVIDE',g.math('ABSOLUTE',atraves),.27)),1.)
    faixa = g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('ABSOLUTE',atraves),.45)),.045)
    cor = g.blend(g.math('MULTIPLY',g.math('MAXIMUM',losango,faixa),g.math('LESS_THAN',marca('Beira'),PASSEIO)),cor,color('8f8a84'))
    cor = g.blend(corte('Praça'),cor,g.blend(g.math('MAXIMUM',*traco),color('f2ebdc'),color('6e6a66')))
    erva = g.blend(g.node('MapRange',grao,.35,.65).outputs[0],color('6f9040'),color('9ab558'))
    cor = g.blend(corte('Relva'),cor,g.blend(g.math('MULTIPLY',fino,.5),erva,color('557636')))
    mato = g.blend(g.node('MapRange',grao,.36,.66).outputs[0],color('6d7442'),color('a79a60'))
    cor = g.blend(marca('Mato'),cor,g.blend(g.math('MULTIPLY',fino,.6),mato,color('5a5c36')))
    g.set(base,g.blend(g.math('MULTIPLY',marca('Rocha'),g.node('MapRange',fino,.3,.56).outputs[0]),cor,g.blend(grao,color('b5aa90'),color('e2d8c1'))))


solo()
_ladeira = lambda x, d: suave((fora(x,d,PLANALTO)*-1.+5.2+.7*ruido(x,d,.8))/1.1)
visto = lambda x, d, mais=1.6: np.abs(x) < np.vectorize(lente.reach)(d)+mais
manto('Castle hill',np.arange(-29.,30.1,.32),np.arange(-34.6,15.,.32),chao,'Chão',lambda x,d: visto(x,d)&~((np.abs(x) < 5.)&(d > 9.)),borda=[(RIO,MEIO+.24,1)],
      Relva=relvado,Beira=lambda x,d: RIO.perto(x,d)[0]-MEIO,Percurso=lambda x,d: RIO.perto(x,d)[1],Praça=lambda x,d: np.clip(na_praca(x,d),-.5,.5),Mato=_ladeira,
      Claro=lambda x,d: np.clip(np.maximum(PASSEIO+MEIO-RIO.perto(x,d)[0],np.maximum(.3-risco(x,d,SUBIDA),np.where(d < -18.,.5-suave((d+20.)/2.),-.5))),-.5,.5),
      Rocha=lambda x,d: suave((3.3-np.abs(fora(x,d,PLANALTO)-.9)*1.9+.9*ruido(x,d,1.6))/2.)*_ladeira(x,d))

_g = bd._Graph(surface('Margem','8fa552',.93,texture=('6a8440',(1.5,1.5,1.5),.04)))
_m = lambda k: _g.node('Attribute',attribute_name=k).outputs['Fac']
_b = _g.bs.inputs['Base Color']
_c = _g.blend(_g.node('MapRange',_m('Vereda'),-.012,.012).outputs[0],_b.links[0].from_socket,_g.blend(_g.noise(1.,4.,(4.,4.,4.)),color('c9b48c'),color('e6d6b2')))
_g.set(_b,_g.blend(_m('Lodo'),_c,color('7d6f50')))
VEREDA = [(-27,-39.6),(-17,-40.1),(-10,-39.7),(-4.6,-38.4),(-.6,-36.2),(3.,-32.6)]
FEIRA = [(1.6,-37.4),(3.6,-33.2),(8.8,-29.4),(16.5,-26.6),(17.5,-30.4),(12.,-35.4),(7.,-39.2),(2.8,-40.6)]                      # the open ground of the craft market
manto('Contour field',np.arange(-29.,30.1,.4),np.arange(-58.,-4.,.4),margem,'Margem',visto,borda=[(RIO,-MEIO+.5,-1)],
      Vereda=lambda x,d: np.clip(np.maximum(np.maximum(.55-risco(x,d,VEREDA),-fora(x,d,FEIRA)+.15*ruido(x,d,1.4)),.55-risco(x,d,[(16,-28.4),(22,-25.4),(29,-20.)])),-.5,.5),
      Lodo=lambda x,d: suave((-RIO.perto(x,d)[0]-MEIO < .5)*(.5+RIO.perto(x,d)[0]+MEIO)/.5))

p = city_parts()                                    # the quay on the far bank
cais = RIO.passos(0.,None,.5)
for s,t in zip(cais,cais[1:]):
    k = [[(*map(float,RIO.campo(r,o)),z) for o,z in ((MEIO,-1.7),(MEIO,-.52),(MEIO,-.04),(MEIO-.06,-.04),(MEIO-.06,.07),(MEIO+.27,.07),(MEIO+.27,-.1))] for r in (s,t)]
    for j in range(6):
        p.face([k[0][j],k[1][j],k[1][j+1],k[0][j+1]],('Pedra molhada','Pedra do cais','Lajeado','Lajeado','Lajeado','Lajeado')[j])
p.draw('Cais',0,0,0)

# --- The castle -------------------------------------------------------------------------------------------------------
group('02  •  Castelo')
PACO, MURALHA = 'Calcário do paço','Calcário da muralha'
LUZES = []                                          # lanterns: place and watts


def ameias(q, u0, u1, z, esp=.14, m=MURALHA, passo=.36):
    """Battlements along a straight wall, each with a sloping cap."""
    n = max(1,round((u1-u0)/passo))
    b = .3*(u1-u0)/n
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        rings(q,[ret(b,esp/2,h,u,esp/2) for h in (z,z+.17)]+[ret(b,.012,z+.235,u,esp/2)],m)


def torre(q, w, z0, z1, m=MURALHA, abre=.05, ressalto=.06, frestas=()):
    """A square tower: a splayed foot, slits, a course of corbels and battlements."""
    rings(q,[ret(w/2+abre+.06,w/2+abre+.06,z0),ret(w/2+abre,w/2+abre,z0+.35*(z1-z0)),ret(w/2,w/2,z1-.24),ret(w/2+ressalto,w/2+ressalto,z1-.12),ret(w/2+ressalto,w/2+ressalto,z1)],m)
    for f,a,k in lados(q,w,w):
        if a_vista(f):
            ameias(Peca(f,0.,-ressalto),-a/2-ressalto,a/2+ressalto,z1,.13,m)
            for u,z in frestas:
                painel(f,u-.035,u+.035,z,z+.36,-abre*.8-.012,'Escuro')
        else:
            ameias(Peca(f,0.,-ressalto),-a/2-ressalto,a/2+ressalto,z1,.13,m)


def geminada(f, u, z, w, h, m, bordo='Cantaria', y=0.):
    """A pair of small pointed windows with a slender column between them."""
    f.face([(a,y-.012,b) for a,b in ogiva(u,z-.05,.5*w+.05,z+h-.62*w,True,4)],bordo)
    for s in (-1,1):
        r = .25*w-.018
        f.face([(a,y-.022,b) for a,b in ogiva(u+s*.25*w,z,r,z+h-.5*w-1.7*r,True,3)],m)


def paco(q):
    """The royal palace: two square turrets, and between them a gallery of eight pointed arches on slender columns."""
    L, T, FUNDO, BASE, PISO, BEIRAL = 2.56,1.5,3.1,4.9,8.4,10.52
    rings(q,[ret(L+.05,FUNDO/2+.3,BASE,0.,FUNDO/2+.1),ret(L+.05,FUNDO/2+.06,6.5,0.,FUNDO/2)],PACO)
    painel(q,-L,L,6.4,PISO,0.,PACO)
    # The gallery.
    n = 8
    b = (2*L-.1)/n
    vaos = [(-L+.05+(i+.5)*b,.5*b-.042,PISO+.24,9.46) for i in range(n)]
    vazada(q,-L,L,PISO,BEIRAL,vaos,PACO,esp=.17,n=5,verso=False,moldura=(.034,'Cantaria'))
    for i in range(n+1):
        u = -L+.05+i*b
        for v in (-.012,.15):
            q.vertical(u,v,PISO+.3,9.37,.03,'Cantaria',n=6)
            rings(q,[ret(.042,.042,PISO+.24,u,v),ret(.034,.034,PISO+.31,u,v)],'Cantaria')
            rings(q,[ret(.03,.03,9.35,u,v),ret(.055,.055,9.44,u,v),ret(.055,.055,9.475,u,v)],'Cantaria')
    q.block(0.,-.04,PISO+.215,2*L,.08,.05,'Cantaria')
    q.block(0.,-.03,PISO-.05,2*L,.09,.06,'Cantaria')
    q.face([(-L,.17,PISO+.02),(L,.17,PISO+.02),(L,1.2,PISO+.02),(-L,1.2,PISO+.02)],'Tijoleira')
    q.face([(-L,1.2,BEIRAL-.05),(L,1.2,BEIRAL-.05),(L,.17,BEIRAL-.05),(-L,.17,BEIRAL-.05)],'Madeira')
    painel(q,-L,L,PISO,BEIRAL,1.2,'Parede da galeria')
    fundo_ = Peca(q,0.,1.2)
    for i in range(n):
        u = -L+.05+(i+.5)*b
        if i in (1,4,6):
            fundo_.face([(a,-.012,z) for a,z in ogiva(u,PISO+.02,.17,PISO+.72,True,4)],'Lume')
        elif i in (0,3,7):
            fundo_.face([(a,-.012,z) for a,z in ogiva(u,PISO+.3,.12,PISO+.8,True,4)],'Vidro 5')
    # Two rows of small windows below it.
    for i in range(6):
        u = (i-2.5)*.82
        if i in (1,4):
            geminada(q,u,7.62,.3,.56,vidro(True))
        else:
            q.face([(a,-.02,z) for a,z in ogiva(u,7.66,.085,7.98,True,3)],vidro(True))
        painel(q,u-.075,u+.075,6.86,7.16,-.012,'Cantaria')
        painel(q,u-.045,u+.045,6.89,7.13,-.02,'Escuro')
    # The turrets.
    for s in (-1,1):
        t = Peca(q,s*(L+T/2),FUNDO/2-.2)
        rings(t,[ret(T/2+.14,FUNDO/2+.34,BASE),ret(T/2+.02,FUNDO/2+.22,6.5),ret(T/2,FUNDO/2+.2,6.62),ret(T/2,FUNDO/2+.2,10.88)],PACO)
        for f,a,k in lados(t,T,FUNDO+.4):
            if not a_vista(f):
                continue
            c = 0. if k == 0 else -.8
            geminada(f,c,8.86,.62,1.12,vidro(True))
            f.block(c,-.05,8.77,.86,.1,.05,'Cantaria')
            geminada(f,c,7.62,.3,.5,vidro(True))
            painel(f,c-.05,c+.05,6.9,7.2,-.014,'Escuro')
            painel(f,c-.07,c+.07,10.26,10.44,-.014,'Escuro')
            f.block(0.,-.02,PISO-.05,a+.04,.06,.06,'Cantaria')
            m = round(a/.17)
            for i in range(m):
                f.block((i+.5-m/2)*a/m,-.045,10.86,.07,.09,.09,'Cantaria')
        t.block(0.,0.,10.93,T+.2,FUNDO+.6,.05,'Cantaria')
        telhado(t,T+.06,FUNDO+.46,10.965,.52,'Telha velha',.09)
    m = round(2*L/.17)
    for i in range(m):
        q.block((i+.5-m/2)*2*L/m,-.045,BEIRAL-.02,.07,.09,.09,'Cantaria')
    q.block(0.,FUNDO/2,BEIRAL+.05,2*L,FUNDO+.2,.05,'Cantaria')
    telhado(q,2*L-.1,FUNDO+.1,BEIRAL+.09,.6,'Telha velha',.08,v=FUNDO/2)
    for s in (-1,1):
        q.block(s*1.3,1.9,11.18,.2,.24,.5,'Cal antiga')
        q.block(s*1.3,1.9,11.45,.26,.3,.04,'Cumeeira')


def capela(q):
    """The roofless chapel. Its choir looks east, towards the right front."""
    W, BASE, TOPO, M = .86,5.6,9.3,PACO
    u0 = -2.3
    for s in (-1,1):                                # the nave: the south wall towards us, the north wall behind it
        f = Peca(q,0.,s*W,0.,0. if s < 0 else pi)
        a, b = (u0,.1) if s < 0 else (-.1,-u0)
        vazada(f,a,b,BASE,TOPO-.25,[((a+b)/2+k*.72,.13,7.5,8.35) for k in (-1,0,1)],M,esp=.16,n=4,moldura=(.03,'Cantaria'))
        for k in (-1.5,-.5,.5,1.5):
            rings(f,[ret(.07,.1,BASE,(a+b)/2+k*.72,-.08),ret(.07,.1,8.3,(a+b)/2+k*.72,-.08),ret(.07,.012,8.62,(a+b)/2+k*.72,.0)],M)
    c, k = .1,5                                     # five sides of a decagon round the end
    canto = [(c+1.08*W*sin(pi*j/k),-W*cos(pi*j/k)) for j in range(k+1)]
    for (a,b),(x,y) in zip(canto,canto[1:]):
        l = hypot(x-a,y-b)
        f = Peca(q,a,b,0.,atan2(y-b,x-a))
        vazada(f,0.,l,BASE,TOPO,[(l/2,.125,7.15,8.55)],M,esp=.16,n=4,moldura=(.03,'Cantaria'))
        f.block(l/2,-.02,6.95,l,.05,.05,'Cantaria')
    for a,b in canto:
        t = atan2(b,a-c)
        f = Peca(q,a,b,0.,t+pi/2)
        rings(f,[ret(.075,.17,BASE,0.,-.1),ret(.075,.17,7.3,0.,-.1),ret(.075,.1,7.45,0.,-.05),ret(.075,.1,8.7,0.,-.05),ret(.06,.012,9.0,0.,.02)],M)
    # The west gable with its empty bell arch.
    f = Peca(q,u0,0.,0.,-pi/2)
    vazada(f,-W,W,BASE,TOPO-.1,[(0.,.24,6.9,7.8)],M,esp=.16,verso=True)
    f.face([(-W,0.,TOPO-.1),(W,0.,TOPO-.1),(0.,0.,TOPO+.75)],M)
    f.face([(W,.16,TOPO-.1),(-W,.16,TOPO-.1),(0.,.16,TOPO+.75)],M)


def muralha(b, pontos, alto=.95, esp=.26, m=MURALHA, passo=.95, topo=None):
    """A battlemented wall that climbs in steps over the ground."""
    for (x,d),(X,D) in zip(pontos,pontos[1:]):
        l = hypot(X-x,D-d)
        a, n = atan2(D-d,X-x), max(1,round(l/passo))
        for i in range(n):
            u, v = x+(X-x)*(i+.5)/n, d+(D-d)*(i+.5)/n
            z = alto_em(u,v)
            t = (z+alto) if topo is None else topo
            q = Peca(b,u,v,0.,a if cos(a) >= 0 else a+pi)
            q.block(0.,0.,(t+z-.9)/2,l/n,esp,t-z+.9,m)
            ameias(Peca(q,0.,-esp/2),-l/n/2,l/n/2,t,.12,m,.34)


def raios(graus):
    """For each angle round the plateau: a function from the distance off its edge to the point (x, d)."""
    r = np.linspace(.5,34.,900)
    for g in graus:
        x, d = MEIO_DO_MONTE[0]+r*cos(radians(g)), MEIO_DO_MONTE[1]+r*sin(radians(g))
        o = np.maximum.accumulate(fora(x,d,PLANALTO))
        yield lambda f, x=x, d=d, o=o: (float(np.interp(f,o,x)),float(np.interp(f,o,d)))


def escarpa():
    """The limestone face of the rock: ledges and upright faces, flat shaded."""
    degraus = [(-.2,6.93),(.0,6.9),(.16,6.5),(.24,6.24),(.52,6.12),(.62,5.62),(.86,5.5),(.98,5.04),(1.3,4.86),(1.42,4.4),(1.8,4.2),(1.95,3.8),(2.4,3.66),(2.55,3.25),(3.1,3.06),(3.3,2.7),(3.7,2.6)]
    graus = np.arange(150.,392.,1.15)
    linhas = []
    passo_ = [sorte.uniform(-1.,1.) for _ in graus]
    for i,ponto in enumerate(raios(graus)):
        a = .5*passo_[i]+.3*sin(.55*i)+.35*sin(.23*i+1.)
        fila_ = []
        for j,(o,z) in enumerate(degraus):
            e = 0. if j < 2 else .15*a+.1*sin(1.7*j+.37*i)+sorte.uniform(-.05,.05)
            if j > 10 and 206. < graus[i] < 332.:           # in front, the ledges end above the lane and the wood
                fila_.append((*fila_[10][:2],fila_[10][2]-.06*(j-10)))
                continue
            x, d = ponto(max(-.2,o+e))
            fila_.append((x,d,z+(0. if j < 2 else .1*sin(.31*i+j)+sorte.uniform(-.05,.05))))
        linhas.append(fila_)
    n = len(degraus)
    fs = []
    for i in range(len(graus)-1):
        for j in range(n-1):
            a, b, c, e = i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1
            fs += [(a,e,c),(a,c,b)] if (i+j)%2 else [(a,e,b),(e,c,b)]
    return mesh('Fragas',[xyz(*p) for fila_ in linhas for p in fila_],fs,'Rocha')


def penedo(b, x, d, z, w, l, h, volta=0., m='Rocha'):
    """A weathered boulder with a flat, split top."""
    n = sorte.choice((5,6,7))
    raio, corte = [sorte.uniform(.72,1.15) for _ in range(n)], sorte.uniform(0.,tau)
    linhas = [[(.5*w*k*r*cos(tau*i/n),.5*l*k*r*sin(tau*i/n),h*t*(1.+(.22*cos(tau*i/n+corte) if t > .5 else 0.))) for i,r in enumerate(raio)] for t,k in ((-.5,1.1),(.1,1.04),(.7,.92),(.92,.68))]
    rings(Peca(b,x,d,z,volta),linhas,m)


p = city_parts()
surface('Parede da galeria','e9d3a8',.88,texture=('cfb585',(2.,2.,2.4),.01))
PX, PD = .4,-1.75
paco(Peca(p,PX,PD))
p.draw('Paço real',0,0,0)
for u in (-1.5,0.,1.5):                             # lanterns in the gallery
    LUZES.append(((PX+u,PD+.62,10.1),7.))
p = city_parts()
capela(Peca(p,6.5,.3,0.,radians(-42.)))
p.draw('Igreja do castelo',0,0,0)
p = city_parts()
torre(Peca(p,-4.75,3.9,0.,.1),1.75,6.3,11.72,frestas=((0.,9.9),(0.,8.4)))
painel(Peca(p,-4.75,3.9,0.,.1),-.12,.12,7.5,7.95,-.93,'Escuro')
p.vertical(-4.75,3.9,11.6,13.05,.024,'Ferro',.014,n=6)
p.draw('Torre de menagem',0,0,0)
tricolour('Bandeira',-4.73,3.88,13.,.82,('2f7a47','d03a30','d03a30'),-.25,vertical=True)
# The inner wall round the plateau, and the outer wall with its towers and the gate below it.
p = city_parts()
muralha(p,[(-3.75,-.35),(-4.6,.5),(-5.35,1.6)],1.05,topo=7.75)
muralha(p,[(4.5,-1.6),(5.3,-1.55)],1.,topo=7.7)
muralha(p,[(7.9,1.4),(8.,3.4),(6.8,5.6)],1.,topo=7.7)
BAIXO = [(9.9,1.6),(9.2,-1.3),(7.,-3.1),(3.7,-4.15),(.2,-4.05),(-2.8,-3.75),(-4.7,-3.1)]
muralha(p,BAIXO,.86)
for (x,d),w,h in zip([BAIXO[1],BAIXO[2],BAIXO[4]],(.86,.8,.84),(1.55,1.5,1.45)):
    z = alto_em(x,d)
    torre(Peca(p,x,d,0.,sorte.uniform(-.25,.25)),w,z-.9,z+h,frestas=((0.,z+.55),))
GATE = -5.45,-3.35                                  # the gate: a tower with a pointed passage
z = alto_em(*GATE)
q = Peca(p,*GATE,0.,.3)
vazada(q,-.72,.72,z-.7,z+1.5,[(0.,.27,z-.2,z+.42)],MURALHA,esp=1.1,ponta=True,moldura=(.06,'Cantaria'))
for s in (-1,1):
    painel(Peca(q,s*.72,.55,0.,s*pi/2),-.55,.55,z-.7,z+1.5,0.,MURALHA)
for f,a,k in lados(Peca(q,0.,.55),1.44,1.1):
    ameias(Peca(f,0.,-.03),-a/2-.03,a/2+.03,z+1.5,.12)
p.draw('Muralhas',0,0,0)

escarpa()
p = city_parts()                                    # fallen blocks at its foot
for ponto in raios([sorte.uniform(175.,365.) for _ in range(70)]):
    x, d = ponto(sorte.uniform(1.7,4.6))
    if risco(x,d,SUBIDA) > .5 and risco(x,d,BAIXO) > .35:
        w = sorte.uniform(.25,.62)
        penedo(p,x,d,alto_em(x,d)-.03,w,w*sorte.uniform(.7,1.1),w*sorte.uniform(.4,.7),sorte.uniform(0.,3.),'Rocha' if sorte.random() < .7 else 'Rocha escura')
p.draw('Penedos',0,0,0)

# --- The cathedral and its bell tower ---------------------------------------------------------------------------------
group('03  •  Sé e torre sineira')
SE = 'Calcário da Sé'
SE_ONDE = 6.7,-8.9,radians(-42.)
TORRE_ONDE = -1.35,-6.5,-.22


def janelao(f, u, z, w, h, m, bordo='Cantaria'):
    """A tall church window with a round head."""
    f.face([(a,-.014,b) for a,b in ogiva(u,z-.05,w/2+.05,z+h-w/2,False,4)],bordo)
    f.face([(a,-.024,b) for a,b in ogiva(u,z,w/2,z+h-w/2,False,4)],m)
    painel(f,u-.012,u+.012,z,z+h-.03,-.03,'Cantaria')


def se(q):
    """The cathedral: a broad, plain hall with buttresses, a transept and a low choir. +u is east."""
    W, U0, U1, H, P = 2.75,-2.7,1.75,2.02,-1.6
    rings(q,[ret((U1-U0)/2,W/2,z,(U0+U1)/2) for z in (P,H)],SE)
    for s in (-1,1):
        f = Peca(q,0.,s*W/2,0.,0. if s < 0 else pi)
        if s < 0:
            for i in range(5):
                u = U0+.5+i*.72
                if u < .2:
                    janelao(f,u,.86,.2,.78,vidro(True))
                    if i == 1:
                        porta(f,u,.34,.62,'Porta castanha',arco=True)
                rings(f,[ret(.075,.16,P,u-.36,-.1),ret(.075,.16,1.05,u-.36,-.1),ret(.075,.1,1.2,u-.36,-.06),ret(.075,.1,1.62,u-.36,-.06),ret(.07,.012,1.86,u-.36,.0)],SE)
        f.block((U0+U1)/2*(1 if s < 0 else -1),-.035,H-.03,U1-U0+.1,.1,.07,'Cantaria')
    # The transept, with a gable towards us.
    t = Peca(q,.9,0.)
    rings(t,[ret(.62,W/2+.42,z) for z in (P,H+.06)],SE)
    f = Peca(t,0.,-W/2-.42)
    f.block(0.,-.03,H+.03,1.34,.1,.07,'Cantaria')
    f.face([(-.62,0.,H+.06),(.62,0.,H+.06),(0.,0.,H+.52)],SE)
    janelao(f,0.,.78,.36,.98,vidro(True))
    for s in (-1,1):
        f.block(s*.56,-.05,(P+H)/2,.14,.12,H-P,SE)
        lathe(f,s*.56,-.02,[(H+.05,.05),(H+.13,.065),(H+.3,.008)],'Cantaria',6)
    duas_aguas(Peca(t,0.,0.,0.,pi/2),W+.98,1.3,H+.07,.46,TELHAS[2],beira=.05)
    # The choir, lower, with canted corners.
    c = Peca(q,U1,0.)
    ch = [(0.,-.95),(.95,-.95),(1.3,-.5),(1.3,.5),(.95,.95),(0.,.95)]
    rings(c,[[(a,b,z) for a,b in ch] for z in (P,1.52)],SE)
    rings(c,[[(a+.06*(a > .1),b*1.06,z) for a,b in ch] for z in (1.46,1.54)],'Cantaria')
    rings(c,[[(a+.08*(a > .1),b*1.08,1.545) for a,b in ch],[(a*.35,b*.06,2.04) for a,b in ch]],TELHAS[2])
    for (a,b),(x,y) in zip(ch[:4],ch[1:4]):
        l = hypot(x-a,y-b)
        janelao(Peca(c,a,b,0.,atan2(y-b,x-a)),l/2,.62,.17,.56,vidro(True))
    # The long roof and the back of the west front, which stands above it.
    duas_aguas(Peca(q,(U0+U1)/2,0.),U1-U0+.02,W+.1,H+.06,.52,TELHAS[1],SE,beira=.05)
    f = Peca(q,U0,0.,0.,-pi/2)
    polygon(f,[(-W/2-.12,P),(W/2+.12,P),(W/2+.12,H+.2),(.62,H+.26),(.5,H+.74),(0.,H+1.),(-.5,H+.74),(-.62,H+.26),(-W/2-.12,H+.2)],-.2,.24,SE)
    for u in (-W/2,-.56,.56,W/2):
        lathe(f,u,-.08,[(H+(.2 if abs(u) > 1. else .3),.06),(H+.36,.075),(H+.6,.008)],'Cantaria',6)
    f.block(0.,-.08,H+1.12,.03,.03,.3,'Ferro')
    f.block(0.,-.08,H+1.18,.15,.03,.03,'Ferro')


def torre_sineira(q):
    """The bell tower: plain white walls between corner pilasters, an open bell floor, pinnacles and a bulbous spire."""
    W, H1, H2, P = 1.06,1.72,2.72,-1.6
    rings(q,[ret(W/2,W/2,z) for z in (P,H2)],'Cal da torre')
    for f,a,k in lados(q,W,W):
        if not a_vista(f):
            continue
        for s in (-1,1):
            f.block(s*(W/2-.075),-.018,(P+H2)/2,.17,.05,H2-P,'Cantaria')
        for z,h,o in ((.02,.14,.05),(H1,.09,.06),(H2-.03,.1,.07)):
            f.block(0.,-o/2,z,W+(2*o if k%2 == 0 else 0.),o,h,'Cantaria')
        if k == 0:
            porta(f,0.,.26,.6,'Porta verde',arco=True)
        janela(f,0.,1.02,.18,.32,vidro(True),liv=1)
        f.face([(u,-.016,z) for u,z in ogiva(0.,H1+.12,.235,H1+.56,False,4)],'Cantaria')
        f.face([(u,-.026,z) for u,z in ogiva(0.,H1+.12,.175,H1+.56,False,4)],'Escuro')
        lathe(f,0.,-.06,[(H1+.26,.12),(H1+.3,.105),(H1+.46,.07),(H1+.54,.03)],'Bronze',8)
        f.block(0.,-.05,H1+.56,.34,.03,.03,'Madeira')
    rings(q,[ret(W/2+.09,W/2+.09,H2+.02),ret(W/2+.09,W/2+.09,H2+.09)],'Cantaria')
    for s in (-1,1):
        for t in (-1,1):
            lathe(q,s*(W/2+.02),t*(W/2+.02),[(H2+.09,.06),(H2+.2,.06),(H2+.24,.075),(H2+.44,.01)],'Cantaria',6)
    lathe(q,0.,0.,[(H2+.09,.45),(H2+.4,.43)],'Cal da torre',8,pi/8)
    lathe(q,0.,0.,[(H2+.38,.48),(H2+.45,.48)],'Cantaria',8,pi/8)
    lathe(q,0.,0.,[(H2+.45,.4),(H2+.55,.47),(H2+.7,.46),(H2+.85,.34),(H2+.98,.19),(H2+1.12,.1),(H2+1.3,.05),(H2+1.42,.012)],'Barra cinzenta',8,pi/8)
    q.vertical(0.,0.,H2+1.36,H2+1.72,.012,'Ferro',n=5)
    lathe(q,0.,0.,[(H2+1.42,.01),(H2+1.46,.045),(H2+1.5,.01)],'Latão',8)
    q.block(.07,0.,H2+1.62,.2,.012,.05,'Latão')


p = city_parts()
SE_Z = alto_em(SE_ONDE[0],SE_ONDE[1])+.12
se(Peca(p,SE_ONDE[0],SE_ONDE[1],SE_Z,SE_ONDE[2],1.02))
p.draw('Sé',0,0,0)
p = city_parts()
TORRE_Z = alto_em(TORRE_ONDE[0],TORRE_ONDE[1])
torre_sineira(Peca(p,TORRE_ONDE[0],TORRE_ONDE[1],TORRE_Z,TORRE_ONDE[2]))
p.draw('Torre sineira',0,0,0)
livre.reserve(SE_ONDE[0]+.1,SE_ONDE[1]-.1,5.9,4.1,SE_ONDE[2],fixed=True)
livre.reserve(SE_ONDE[0]+.6,SE_ONDE[1]-3.,4.6,1.6,-.3,fixed=True)            # a small square in front of it
livre.reserve(TORRE_ONDE[0],TORRE_ONDE[1],1.5,1.9,TORRE_ONDE[2],fixed=True)
for (x,d),(X,D) in zip(SUBIDA,SUBIDA[1:]):
    livre.reserve((x+X)/2,(d+D)/2,hypot(X-x,D-d),.8,atan2(D-d,X-x),fixed=True)
livre.reserve(PRACA[0],PRACA[1]-1.4,PRACA[2],PRACA[3]+2.8,PRACA[4],fixed=True)

# --- The old town -----------------------------------------------------------------------------------------------------
# White limewash with blue and yellow borders, red tiles.
group('04  •  Centro histórico')
ANDAR = .5
MUROS = ['Cal branca']*7+['Cal fresca']*5+['Cal antiga']*3+['Cal creme']*2+['Cal rosada','Cal ocre']
BARRAS = ['Barra azul']*4+['Barra anil']*2+['Barra amarela']*4+['Barra gema']*2+['Barra cinzenta']*2+['Cantaria']*4
CORES = ('Pano vermelho','Pano branco','Pano azul','Pano amarelo','Pano verde','Pano laranja','Pano branco')
CASAS = {}


def chamine(q, u, v, z0, z1, m='Cal branca'):
    """A white chimney with a slotted cap."""
    q.block(u,v,(z0+z1)/2,.17,.15,z1-z0,m)
    q.block(u,v,z1+.012,.22,.2,.026,'Cumeeira')
    q.block(u,v,z1+.05,.12,.1,.05,'Sombra')
    q.block(u,v,z1+.088,.22,.2,.026,'Cumeeira')


def corda(f, u, z, w, passo=.1, v=-.13, h=(.09,.17)):
    """Washing on a line."""
    f.block(u,v,z,w,.008,.008,'Caixilho')
    n = max(3,round(w/passo))
    for i in range(n):
        a = sorte.uniform(*h)
        f.block(u+((i+.5)/n-.5)*w*.92,v,z-a/2,.76*w/n,.012,a,sorte.choice(('Pano branco','Pano branco','Pano vermelho','Pano azul','Pano amarelo','Cal creme','Pano verde')))


def casa(q, w, l, n, *, liv=1, muro=None, barra=None, telha=None, forma='duas', sob=.7, montra=False, arcos=False, roupa=False, varandas=.16, passo=.36, sotao=False):
    """A house of n storeys on a plan of w x l, with a coloured border at the foot, at the corners and round the windows."""
    muro, barra, telha = muro or sorte.choice(MUROS), barra or sorte.choice(BARRAS), telha or sorte.choice(TELHAS)
    H = n*ANDAR+.1
    bordo = barra if sorte.random() < .6 else 'Cantaria'
    q.block(0.,0.,(H-sob)/2,w,l,H+sob,muro)
    for f,a,k in lados(q,w,l):
        if not a_vista(f):
            continue
        if liv:
            painel(f,-a/2,a/2,-sob,.17,-.008,barra)
            painel(f,-a/2,-a/2+.07,.17,H,-.008,barra)
            painel(f,a/2-.07,a/2,.17,H,-.008,barra)
            f.block(0.,-.016,H-.03,a+.032,.05,.05,'Cantaria' if barra == 'Cantaria' else barra)
        m = max(1,int((a-.12)/passo))
        entra = sorte.randrange(m)
        for i in range(n):
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(a-.12), i*ANDAR
                if i == 0:
                    if k == 0 and montra:
                        porta(f,u,.78*passo,.4,vidro(True) if j != entra else 'Porta castanha',bordo)
                        if j%2 == 0:
                            f.block(u,-.1,.45,.86*passo,.2,.016,sorte.choice(CORES))
                    elif k == 0 and j == entra:
                        porta(f,u,.17,.36,sorte.choice(('Porta verde','Porta vermelha','Porta castanha','Porta azul')),bordo,sorte.random() < .3)
                    elif sorte.random() < .7:
                        janela(f,u,.19,.13,.17,vidro(),bordo,min(liv,1))
                    continue
                if k and sorte.random() < .4:
                    continue
                if k == 0 and i == 1 and sorte.random() < varandas:
                    janela(f,u,z+.045,.17,.34,vidro(),bordo,min(liv,1))
                    varanda(f,u,z+.045,.29)
                else:
                    janela(f,u,z+.13,.15,.25,vidro(),bordo,liv)
        if roupa and k == 0 and n > 1:
            corda(f,0.,.98,min(.8,a-.3))
    alto = (.21 if forma == 'duas' else .2)*(l if forma == 'duas' else min(w,l))+.05
    if forma == 'duas':
        duas_aguas(q,w,l,H+.01,alto,telha,muro,cume=liv > 0)
    else:
        telhado(q,w,l,H+.02,alto,telha,cume=liv > 0)
    if sotao:
        t = Peca(q,0.,-.24*l,H+.3*alto)
        t.block(0.,0.,.09,.3,.36,.3,muro)
        janela(Peca(t,0.,-.18),0.,.05,.14,.15,vidro(True),bordo,1)
        duas_aguas(Peca(t,0.,0.,0.,pi/2),.4,.34,.24,.09,telha,muro,.04,False,.24)
    if sorte.random() < .6:
        chamine(q,sorte.choice((-.3,.3))*w,sorte.uniform(.05,.22)*l,H,H+alto+.13,muro)
    return H+alto


def lote(x, d, volta, w, l, n, forca=False, folga=.03, **estilo):
    """Claim a plot and build on it."""
    if abs(x) > lente.reach(d)+.6 or not (forca or livre.fits(x,d,w+folga,l+folga,volta)):
        return False
    livre.reserve(x,d,w+folga,l+folga,volta,fixed=True)
    c, s = cos(volta), sin(volta)
    zs = [alto_em(x+c*u-s*v,d+s*u+c*v) for u in (-w/2,w/2) for v in (-l/2,l/2)]
    z = .5*max(zs[0],zs[2])+.5*sum(zs)/4
    bairro = round((d+30.)/5.)
    casa(Peca(CASAS.setdefault(bairro,city_parts()),x,d,z,volta),w,l,n,sob=z-min(zs)+.25,**estilo)
    return True


def fila(pontos, w=(.95,1.4), l=1.36, n=(2,2,3), recuo=.07, salta=.16, **estilo):
    """A row of houses wall to wall along a line, with a stairway now and then."""
    linha = Linha(pontos,.1)
    s, corrida = .05, 0
    while s < linha.longo-w[0]:
        a = sorte.uniform(*w)
        x, d, t = linha.em(s+a/2,sorte.uniform(-recuo,recuo))
        feito = lote(x,d,t,a,l*sorte.uniform(.92,1.06),sorte.choice(n),**{k: (v() if callable(v) else v) for k,v in estilo.items()})
        s, corrida = s+(a+.03 if feito else .2), corrida+1 if feito else 0
        if corrida > 2 and sorte.random() < salta:
            s, corrida = s+sorte.uniform(.25,.7), 0


ESTILO = dict(liv=1,forma=lambda: sorte.choice(('duas','duas','duas','quatro')),roupa=lambda: sorte.random() < .09,sotao=lambda: sorte.random() < .12)


def arcadas(q, w, l, n, muro, barra):
    """A house on arches at the square."""
    H, m = (n+1)*ANDAR+.12, max(2,round(w/.5))
    b = w/m
    vazada(Peca(q,0.,-l/2),-w/2,w/2,-.3,.62,[(-w/2+(i+.5)*b,.5*b-.065,-.3,.33) for i in range(m)],'Cantaria',esp=.14,ponta=False,n=4)
    painel(Peca(q,0.,-l/2),-w/2,w/2,-.3,.62,.488,'Cal creme')
    for i in range(m):
        painel(Peca(q,0.,-l/2),-w/2+(i+.5)*b-.13,-w/2+(i+.5)*b+.13,0.,.42,.476,vidro(True))
    q.face([(-w/2,-l/2,.0),(w/2,-l/2,.0),(w/2,-l/2+.5,.0),(-w/2,-l/2+.5,.0)],'Lajeado')
    q.block(0.,.25,.16,w,l-.5,.92,muro)
    q.block(0.,0.,(H+.62)/2,w,l,H-.62,muro)
    for s in (-1,1):
        q.block(s*(w/2-.036),-l/2+.26,.16,.06,.48,.92,muro)
    for f,a,k in lados(q,w,l):
        if not a_vista(f):
            continue
        f.block(0.,-.03,.64,a+.05,.07,.05,barra)
        f.block(0.,-.02,H-.03,a+.04,.06,.06,barra)
        for s in (-1,1):
            painel(f,s*(a/2-.04)-.04,s*(a/2-.04)+.04,.66,H,-.008,barra)
        c = m if k == 0 else max(1,int(a/.45))
        for i in range(1,n+1):
            for j in range(c):
                u = ((j+.5)/c-.5)*(a-.06)
                if i == 1 and k == 0:
                    janela(f,u,i*ANDAR+.2,.17,.33,vidro(True),barra)
                    varanda(f,u,i*ANDAR+.2,.3)
                else:
                    janela(f,u,i*ANDAR+.24,.15,.25,vidro(),barra)
    duas_aguas(q,w,l,H+.01,.22*l,sorte.choice(TELHAS),muro)
    return H


# The square: houses on arches behind it and along its right side.
def da_praca(u, v):
    a, b, w, l, t = PRACA
    return a+cos(t)*u-sin(t)*v, b+sin(t)*u+cos(t)*v


p = city_parts()
for u,w,n,muro,barra in ((-2.05,1.5,2,'Cal branca','Barra azul'),(-.6,1.3,2,'Cal creme','Cantaria'),(.75,1.3,3,'Cal fresca','Barra amarela'),(2.1,1.3,2,'Cal branca','Barra anil')):
    x, d = da_praca(u,PRACA[3]/2+.65)
    livre.reserve(x,d,w,1.5,PRACA[4],fixed=True)
    arcadas(Peca(p,x,d,alto_em(x,d-.5),PRACA[4]),w,1.4,n,muro,barra)
for v,w,n,muro,barra in ((1.45,1.4,2,'Cal fresca','Barra amarela'),(.05,1.3,3,'Cal branca','Barra azul'),(-1.35,1.4,2,'Cal antiga','Barra gema')):
    x, d = da_praca(PRACA[2]/2+.62,v)
    livre.reserve(x,d,w,1.5,PRACA[4]-pi/2,fixed=True)
    arcadas(Peca(p,x,d,alto_em(x,d),PRACA[4]-pi/2),w,1.34,n,muro,barra)
p.draw('Praça Rodrigues Lobo • casas',0,0,0)
for v in (1.6,.25,-1.1):
    lote(*da_praca(-PRACA[2]/2-.72,v),PRACA[4]+pi/2,1.3,1.4,sorte.choice((2,3)),True,**dict(ESTILO,forma='duas'))

# Rows round the hill, one above the other, and the front row at the promenade.
fila([RIO_ for RIO_ in FRENTE.p[::8].tolist()],n=(2,3,3),l=1.45,recuo=.05,**dict(ESTILO,liv=2,montra=lambda: sorte.random() < .5,varandas=.3))
for o in (5.3,7.3,9.3,11.3,13.3,15.4,17.6):
    volta_ = []
    for ponto in raios(np.linspace(172.,372.,100)):
        x, d = ponto(o)
        if float(FRENTE.perto(x,d)[0]) > 1.55:
            volta_.append((x,d))
        else:
            if len(volta_) > 6:
                fila(volta_,**ESTILO)
            volta_ = []
    if len(volta_) > 6:
        fila(volta_,**ESTILO)
for bairro,b in CASAS.items():
    b.draw('Casas %d'%bairro,0,0,0)

# --- The river --------------------------------------------------------------------------------------------------------
group('05  •  Rio Lis')
ESPUMA, ROTAS = [], []                              # splashes (x, d, radius, strength) and boats under way (x, d, heading, length, width, strength)


def soleira(i, o):
    """How far along the river the crest of weir i lies, o metres to the left of the middle."""
    s, vies = ACUDES[i]
    return s+vies*np.asarray(o,float)


def nivel(x, d):
    """The level of the water at a place."""
    o, s = RIO.perto(x,d)
    return NIVEIS[int(s > soleira(0,o))+int(s > soleira(1,o))]


def espuma(x, d, o, s):
    """Where the water is white: below the weirs, at the mill wheel and behind the boats."""
    f = np.zeros_like(x)
    for i in (0,1):
        q = s-soleira(i,o)
        f = np.maximum(f,1.05*np.exp(-np.maximum(q-.75,0.)/.8)*(q > .5))
    for a,b,r,k in ESPUMA:
        f = np.maximum(f,k*np.exp(-((x-a)**2+(d-b)**2)/r**2))
    for a,b,t,l,w,k in ROTAS:
        e, v = -(x-a)*cos(t)-(d-b)*sin(t), np.abs((d-b)*cos(t)-(x-a)*sin(t))
        atras = np.maximum(e-l,0.)
        proa = np.exp(-((v-w-.17*np.maximum(e,0.))/(.08+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.+.4*l))*(e > 0.)
        f = np.maximum(f,k*np.maximum(proa,.8*np.exp(-(v/(.7*w+.05*atras))**2)*np.exp(-atras/(1.2+.4*l))*(e > .95*l)))
    return f


def rio():
    """Three sheets of water between the weirs."""
    m = 19
    O = np.linspace(-MEIO-.95,MEIO+.04,m)
    for i,z in enumerate(NIVEIS):
        s0 = soleira(i-1,O)+.52 if i else O*0.
        s1 = soleira(i,O)-.1 if i < 2 else O*0.+RIO.longo
        n = max(2,round(float((s1-s0).mean())/.22))
        T = np.linspace(0.,1.,n+1)[:,None]
        S_, P = s0[None]+T*(s1-s0)[None], np.broadcast_to(O[None],(n+1,m))
        X, D = RIO.campo(S_,P)
        beira = np.minimum(MEIO-P,P+MEIO+.55)
        Z = z+suave(beira/.8)*(.007*np.sin(2.6*S_+1.2*P+.8*np.sin(.7*S_))+.005*np.cos(4.1*S_-2.3*P))
        vs = [xyz(*p) for p in np.stack((X,D,Z),-1).reshape(-1,3).tolist()]
        ob = mesh('Rio Lis',vs,[(a*m+b,(a+1)*m+b,(a+1)*m+b+1,a*m+b+1) for a in range(n) for b in range(m-1)],'Fjord',True)
        for campo,v in (('Espuma',espuma(X,D,P,S_)),('Baixio',np.exp(-np.maximum(P+MEIO+.62,0.)/.5)),('Fundo',suave(beira/1.6))):
            ob.data.attributes.new(name=campo,type='FLOAT',domain='POINT').data.foreach_set('value',np.ascontiguousarray(np.clip(v,0.,1.),np.float32).ravel())


g = bd._Graph(surface('Água branca','f3f8f5',.5))   # streaks run down the weirs
fio = g.node('TexNoise',g.node('VectorMath',g.node('TexCoord').outputs['Object'],(5.,5.,.8),operation='MULTIPLY').outputs[0],None,1.,3.,.6).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',fio,.36,.6,0.,1.).outputs[0],color('93b7ab'),color('f9fcfa')))
p = city_parts()
for i in (0,1):
    alto_, baixo_ = NIVEIS[i],NIVEIS[i+1]
    perfil = ((-.34,alto_-.05),(-.12,alto_+.012),(.0,alto_+.03),(.12,alto_-.02),(.3,alto_-.2),(.5,baixo_+.05),(.72,baixo_+.012),(.95,baixo_-.05))
    for a,b in zip(np.linspace(-MEIO-.6,MEIO,13),np.linspace(-MEIO-.6,MEIO,13)[1:]):
        for (q,z),(r,y) in zip(perfil,perfil[1:]):
            k = [(*map(float,RIO.campo(float(soleira(i,o))+e,o)),h) for e,o,h in ((q,a,z),(r,a,y),(r,b,y),(q,b,z))]
            p.face(k,'Água branca')
    for o in np.arange(-MEIO-.3,MEIO,.44):
        if sorte.random() < .5:
            x, d, t = RIO.em(float(soleira(i,o))-.16,o)
            Peca(p,x,d,alto_,t).block(0.,0.,-.05,.24,sorte.uniform(.24,.38),.22,'Pedra do cais')
p.draw('Açudes',0,0,0)

# --- The water mill ---------------------------------------------------------------------------------------------------
group('06  •  Moinho, ponte e parque')
MOINHO = RIO.cruza(-6.3)+1.55


def moinho(q):
    """A white mill at the weir. Its wheel turns in front of the quay wall."""
    W, L, H = 2.5,1.7,1.28
    c = Peca(q,0.,L/2-.05)
    c.block(0.,0.,H/2-.7,W,L,H+1.4,'Cal fresca')
    for f,a,k in lados(c,W,L):
        if not a_vista(f):
            continue
        painel(f,-a/2,a/2,-.05 if k else -1.2,.2,-.008,'Barra azul' if k else 'Pedra do cais')
        for s in (-1,1):
            painel(f,s*(a/2-.045)-.045,s*(a/2-.045)+.045,.2,H,-.008,'Barra azul')
        f.block(0.,-.02,H-.03,a+.04,.06,.06,'Barra azul')
        if k == 0:
            janela(f,-.92,.42,.24,.32,vidro(True),'Barra azul',2)
            janela(f,.92,.42,.24,.32,vidro(True),'Barra azul',2)
            janela(f,.0,.86,.2,.24,vidro(True),'Barra azul',2)
        else:
            porta(f,-.2,.34,.74,'Porta azul','Barra azul')
            janela(f,.4,.5,.2,.28,vidro(True),'Barra azul',2)
    duas_aguas(c,W,L,H+.01,.46,'Telha','Cal fresca',.11)
    chamine(c,.7,.3,H,H+.72)
    # The wheel: two rims, spokes and paddles.
    r, y, z, a = .82,-.36,-.16,.17
    for v in (y-a,y+a):
        n = 20
        for i in range(n):
            t, e = tau*i/n, tau*(i+1)/n
            k = [(R*cos(b),v,z+R*sin(b)) for R,b in ((r-.1,t),(r,t),(r,e),(r-.1,e))]
            for o in (-.018,.018):
                q.face([(g_,h_+o,j_) for g_,h_,j_ in (k if o < 0 else k[::-1])],'Madeira')
            q.face([(k[1][0],v-.018,k[1][2]),(k[1][0],v+.018,k[1][2]),(k[2][0],v+.018,k[2][2]),(k[2][0],v-.018,k[2][2])],'Madeira')
        for i in range(4):
            t = pi*i/4+.2
            q.tube((-(r-.05)*cos(t),v,z-(r-.05)*sin(t)),((r-.05)*cos(t),v,z+(r-.05)*sin(t)),.026,'Madeira',n=4)
    for i in range(16):
        t = tau*i/16+.1
        u, w = cos(t), sin(t)
        q.add([(r*k*u-s*.012*w,v,z+r*k*w+s*.012*u) for k in (.8,1.06) for v in (y-a,y+a) for s in (1,-1)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Madeira clara')
    q.tube((0.,y-a-.1,z),(0.,.05,z),.06,'Ferro',n=8)
    for s in (-1,1):                                # the bearing in front stands on a beam
        q.block(s*(r+.16),y-.02,-.42,.12,.5,1.4,'Madeira')
    q.block(0.,y-a-.12,z-.09,2*r+.44,.1,.08,'Madeira')
    x, d, _ = q.ponto(.45,y-.1)
    ESPUMA.append((x,d,.8,1.))


p = city_parts()
x, d, t = RIO.em(MOINHO,MEIO)
moinho(Peca(p,x,d,.02,t))
p.draw('Moinho',0,0,0)

# --- The footbridge ---------------------------------------------------------------------------------------------------
PONTE = RIO.cruza(1.1)


def ponte(p):
    """A slim arched footbridge of white steel with a wooden deck."""
    n, L = 18,2.9
    arco = lambda t: .1+.36*sin(pi*(t+1.)/2.)
    pts = [(-L+2*L*i/n) for i in range(n+1)]
    q = Peca(p,*RIO.em(PONTE,0.)[:2],0.,RIO.em(PONTE)[2]-pi/2)
    for a,b in zip(pts,pts[1:]):
        za, zb = arco(a/L), arco(b/L)
        q.face([(a,-.36,za),(b,-.36,zb),(b,.36,zb),(a,.36,za)],'Madeira clara')
        q.face([(a,.36,za-.05),(b,.36,zb-.05),(b,-.36,zb-.05),(a,-.36,za-.05)],'Madeira')
        for v in (-.38,.38):
            q.tube((a,v,za-.05),(b,v,zb-.05),.04,'Pano branco',n=6)
            q.tube((a,v,za+.34),(b,v,zb+.34),.016,'Pano branco',n=4)
            for h in (.12,.23):
                q.tube((a,v,za+h),(b,v,zb+h),.007,'Pano branco',n=3)
    for i,a in enumerate(pts):
        for v in (-.38,.38):
            q.vertical(a,v,arco(a/L)-.05,arco(a/L)+.35,.013,'Pano branco',n=4)
    for s in (-1,1):
        q.block(s*(L-.16),0.,-.5,.36,.9,1.16,'Pedra do cais')


p = city_parts()
ponte(p)
p.draw('Ponte pedonal',0,0,0)
for o in (-1.9,0.,1.9):
    x, d, _ = RIO.em(PONTE,o)
    LUZES.append(((x,d,.95),7.))

# --- Plants -----------------------------------------------------------------------------------------------------------
group('07  •  Árvores e flores')
vento, alem = Random(1254), xyz(0,0,1)-xyz(0,0,0)
FOLHAS = ('26402c','3b5a34','567a42','7a9a55',  '2c4a2b','4a6b35','6c8f45','93ab5a',  '56684a','71835b','93a177','b3bb93',  '4f7a35','74a044','9cc05c','c0d67d',
          '5d8236','86a748','aec566','cddc8c',  '20392b','2f4f37','44664a','5d7d5a',  '2f5a30','4a7f3a','6fa04c','a3c46a')
folhas = Batch([foliage('Folha '+h,h) for h in FOLHAS])
FLORES = ('4c7a3d','d8392f','fbf3e4','f5c842','8d62b4','f0874e','f2a9c0','b03a72')
flores = Batch([foliage('Flor '+h,h) for h in FLORES])
lenha = city_parts()
PINHO, CARVALHO, OLIVA, PLATANO, SALGUEIRO, CIPRESTE, LIMOEIRO = (tuple(range(4*i,4*i+4)) for i in range(7))
SEBE = 4,5,12,13


def ramo(p, w, h, tons, n, folha=.8, extra=2, larga=(.21,.34)):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vento.uniform(-.4,.4), vento.uniform(-.85,1.)
        longe, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        ponta = p+longe*w*sqrt(1-.8*u*u)+alem*h*u
        base = p.lerp(ponta,1.08-folha)
        meio, t = base.lerp(ponta,.52)+alem*.1*h*folha, lado*w*folha*vento.uniform(*larga)
        folhas.face([base,meio-t,ponta,meio+t],vento.choice(tons[1:] if u > .15 else tons[:2]))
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
    miolo(x,d,z+(tronco+k)*h,[(.8*a*k*h,largo*.15*h*sqrt(1.-a*a)) for a in (-.93,-.4,.35,.9)],tons[0])
    for j in range(ramos):
        t, a = (j+.5)/ramos, 2.4*j+vento.uniform(-.2,.2)
        w = largo*h*.3*sin(pi*(.22+.72*t))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(tronco+(.87-tronco)*t)
        if j%4 == 0:
            lenha.tube((x,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        k = h*vento.uniform(.165,.205)*(17/ramos)**.4
        ramo(xyz(*c),k*largo,k,tons,n,folha,extra)
    span.finish()


def pinheiro(x, d, z, h, largo=1., manso=False):
    """A pine: the maritime pine with a ragged crown in tiers, or the stone pine with a flat one."""
    span = TreeSpan(x,d,z,folhas,lenha)
    torto = vento.uniform(-.05,.05)*h
    lenha.tube((x,d,z-.12),(x+torto,d,z+.76*h),.022*h,'Bark',.012*h,5)
    if manso:
        R = .33*h*largo
        miolo(x+torto,d,z+.8*h,[(-.07*h,.5*R),(.0,.8*R),(.06*h,.62*R)],PINHO[0])
        for j in range(15):
            a, r = 2.4*j, R*sqrt((j+.5)/15)
            ramo(xyz(x+torto+r*cos(a),d+r*sin(a),z+h*(.9-.12*(r/R)**2)),.37*R,.08*h,PINHO,6,.95)
    else:
        miolo(x+torto*.8,d,z+.66*h,[(-.24*h,.07*h),(-.05*h,.12*h*largo),(.16*h,.07*h),(.28*h,.02*h)],PINHO[0],6)
        for j in range(15):
            t, a = (j+.5)/15, 2.4*j+vento.uniform(-.3,.3)
            r = h*largo*(.2*(1.-t)**.7+.035)*(1. if j%3 else .5)
            ramo(xyz(x+torto*(.5+.5*t)+r*cos(a),d+r*sin(a),z+h*(.4+.55*t)),h*largo*(.13-.06*t),h*.075,PINHO,6,.95)
    span.finish()


def cipreste(x, d, z, h, n=80):
    """A slender cypress. Its leaves lie close and point up."""
    r, giro = h*vento.uniform(.085,.11), vento.uniform(0.,tau)
    span = TreeSpan(x,d,z,folhas,lenha)
    lenha.tube((x,d,z-.1),(x,d,z+.12*h),.022*h,'Bark',.018*h,5)
    perfil = lambda t: r*min(1.,(t+.05)/.2)**.6*(1.-max(0.,(t-.28)/.74)**1.7)+.006*h
    miolo(x,d,z,[(h*(.06+.9*t),.84*perfil(t)) for t in (0.,.12,.35,.62,.95)],CIPRESTE[0],6)
    for j in range(n):
        t = ((j+.5)/n)**.86
        a, q = 2.39996*j+giro, perfil(t)*vento.uniform(.9,1.08)
        p = xyz(x+q*cos(a),d+q*sin(a),z+h*(.05+.88*t))
        l, s = h*.14*vento.uniform(.75,1.2)*(1.-.35*t), xyz(-sin(a),cos(a),0)*h*.033
        e = p+alem*l+xyz(cos(a),sin(a),0)*l*vento.uniform(.02,.2)
        m = p.lerp(e,.4)
        folhas.face([p,m-s,e,m+s],vento.choice(CIPRESTE[1:]))
    span.finish()


def salgueiro(x, d, z, h, lean=0., cortina=300):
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
    miolo(x,d,z,[(-.04*h,.2*h*largo),(.26*h,.26*h*largo),(.5*h,.13*h*largo)],tons[0],6)
    for j in range(5):
        a, w = 2.4*j, .28*h*largo*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.3+.05*(j%3) if j else .6)),.34*h*largo,.34*h,tons,n,extra=1)
    span.finish()


def flor(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = vento.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(flores.fs)//2%7))
    flores.face([q-s*1.1-alem*.014,q-t*.8,q+s*1.1+alem*.014,q+t*.8],0)          # tilted, so that neighbours never share a plane
    q = q+alem*vento.uniform(.03,.06)
    flores.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+alem*.02,q-s*.5+t*.62+alem*.02],m)


def limoeiro(x, d, z, h, frutos=26):
    """A lemon tree, full of fruit."""
    arvore(x,d,z,h,LIMOEIRO,1.18,24,9,.24,.7,2)
    b = flores
    for j in range(frutos):
        a, u = 2.4*j, vento.uniform(-.55,.8)
        w = .37*h*sqrt(1.-.8*u*u)*vento.uniform(.92,1.06)
        q, r = xyz(x+w*cos(a),d+w*sin(a),z+h*(.6+.3*u)), .034*h
        e, f = xyz(1,0,0)*r, xyz(0,1,0)*r
        topo, fundo_ = q+alem*1.3*r, q-alem*1.3*r
        for s,t in ((-e,-f),(-f,e),(e,f),(f,-e)):
            b.face([q+s,q+t,topo],3)
            b.face([q+t,q+s,fundo_],3)


# The wood on the rock: pines, oaks and wild olives, kept below the walls and the palace.
def folga_ate(x, d, topo):
    """How high something at (x, d) may grow before it covers the row `topo` of the frame."""
    return lente.at(0.,topo,d)[1]


ocupado = []
for _ in range(5200):
    x, d = vento.uniform(-13.,14.8), vento.uniform(-8.,9.)
    o = float(fora(x,d,PLANALTO))
    if not .6 < o < 5.2 or d > 5.5 and abs(x) < 7. or not livre.fits(x,d,.55,.55):
        continue
    if min(risco(x,d,BAIXO),risco(x,d,SUBIDA)+.02) < .36 or hypot(x-GATE[0],d-GATE[1]) < 1.2:
        continue
    r = vento.uniform(.42,.8)
    if any(hypot(x-a,d-b) < .52*(r+q) for a,b,q in ocupado):
        continue
    z = alto_em(x,d)
    frente = abs(x-PX) < 4.6 and d < 0.
    h = min(vento.uniform(1.5,2.5) if vento.random() < .5 else vento.uniform(1.,1.6),folga_ate(x,d,vento.uniform(.492,.53) if frente else vento.uniform(.495,.525) if x < -5.8 else vento.uniform(.446,.475))-z)
    if h < (.26 if x < -5.4 else .5):
        continue
    ocupado.append((x,d,r))
    e = vento.random()
    if h < .8:
        moita(x,d,z,h,vento.choice((CARVALHO,OLIVA)),9,1.3)
    elif e < .4:
        pinheiro(x,d,z,h,vento.uniform(1.,1.3),h < 1.7)
    elif e < .74:
        arvore(x,d,z,h*.9,CARVALHO,vento.uniform(1.05,1.3),17,8,.2)
    else:
        arvore(x,d,z,h*.8,OLIVA,vento.uniform(1.1,1.35),17,8,.2)
print('ARVORES',len(ocupado),flush=True)
folhas.flush('Crown clusters • encosta')['breeze'] = .22

# --- People and small things -------------------------------------------------------------------------------------------
ROUPA = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','e7c04c','6fa3b8')
CALCAS = ('2d3a4e','4a4038','6b6a5c','b9a98a','39465a','8a8f96')
CABELO = ('49342a','322a23','6b4a33','2b2523','c9a279')


def pessoa(q, h=.32, cor=None, saia=None, chapeu=None, sentada=False, parada=False, bracos=0., cabelo=None):
    """Somebody who walks along +u, stands, or sits. bracos lifts the arms, from 0 to 1."""
    cor, perna, pele = cor or sorte.choice(ROUPA), sorte.choice(CALCAS), sorte.choice(('Pele clara','Pele clara','Pele morena'))
    a, b = (0. if sentada or parada else sorte.uniform(.07,.17))*h, -.2*h if sentada else 0.
    for s in (-1,1):
        if sentada:
            q.tube((0.,.06*s*h,.27*h),(.24*h,.06*s*h,.27*h),.055*h,saia or perna,.05*h,n=4)
            q.tube((.24*h,.06*s*h,.29*h),(.26*h,.06*s*h,.02*h),.045*h,perna,.035*h,n=4)
        else:
            q.tube((s*a,.055*s*h,0.),(0.,.045*s*h,.48*h),.042*h,pele if saia else perna,.056*h,n=4)
        mao = (.1*h if sentada else -.9*s*a)*(1.-bracos)+.24*h*bracos, .16*s*h, b+(.48+.3*bracos)*h
        q.tube((0.,.125*s*h,b+.79*h),mao,.036*h,cor,.028*h,n=4)
    if saia:
        lathe(q,0.,0.,[(b+(.3 if sentada else .2)*h,.16*h),(b+.52*h,.09*h)],saia,7)
    q.vertical(0.,0.,b+.43*h,b+.81*h,.1*h,cor,.128*h,n=6)
    q.vertical(0.,0.,b+.8*h,b+.965*h,.055*h,pele,.08*h,n=6)
    tom = cabelo or sorte.choice(CABELO)
    q.vertical(-.012*h,0.,b+.935*h,b+1.015*h,.088*h,chapeu or tom,.055*h,n=6)
    q.vertical(-.035*h,0.,b+.86*h,b+.95*h,.06*h,tom,.07*h,n=5)
    if chapeu:
        q.vertical(0.,0.,b+.92*h,b+.945*h,.17*h,chapeu,.16*h,n=8)


def gente(p, x, d, z, volta=None, h=.32, **mais):
    volta = sorte.uniform(0.,tau) if volta is None else volta
    saia = sorte.choice(ROUPA) if sorte.random() < .28 else None
    pessoa(Peca(p,x,d,z,volta),h*sorte.uniform(.92,1.07),saia=mais.pop('saia',saia),**mais)


def guarda_sol(q, h=.78, r=.46, tons=('Pano branco','Pano vermelho')):
    """A parasol."""
    q.vertical(0.,0.,0.,h,.014,'Madeira',n=5)
    n = 8
    for i in range(n):
        a, b = tau*i/n, tau*(i+1)/n
        q.face([(r*cos(a),r*sin(a),h-.1),(r*cos(b),r*sin(b),h-.1),(0.,0.,h+.07)],tons[i%2])
        q.face([(r*cos(b),r*sin(b),h-.1),(r*cos(a),r*sin(a),h-.1),(0.,0.,h+.05)],tons[i%2])


def mesa(q, tons, k=1., pessoas=2):
    """A café table with a parasol and guests."""
    q = Peca(q,0.,0.,0.,0.,k)
    lathe(q,0.,0.,[(.0,.09),(.02,.02),(.2,.015),(.205,.15),(.22,.15)],'Pano branco',8)
    guarda_sol(q,.8,.42,tons)
    for i in range(3):
        a = tau*i/3+.4
        c = Peca(q,.3*cos(a),.3*sin(a),0.,a+pi)
        c.block(0.,0.,.12,.12,.12,.015,'Madeira clara')
        c.block(-.055,0.,.2,.012,.12,.13,'Madeira clara')
        for s in (-1,1):
            c.block(0.,.05*s,.06,.1,.012,.12,'Ferro')
        if i < pessoas:
            pessoa(Peca(c,-.01,0.,.04),.32,sentada=True,bracos=sorte.choice((0.,.5)))


def grinalda(p, a, b, n=9, cai=.16, bandeiras=True):
    """A string of lamps and pennants between two points."""
    pts = [tuple(a[k]+(b[k]-a[k])*i/n-(cai*4*(i/n)*(1-i/n) if k == 2 else 0.) for k in range(3)) for i in range(n+1)]
    t = atan2(b[1]-a[1],b[0]-a[0])
    for i,(e,f) in enumerate(zip(pts,pts[1:])):
        p.tube(e,f,.006,'Ferro',n=3)
        x, d, z = f
        if i < n-1:
            lathe(p,x,d,[(z-.062,.004),(z-.036,.022),(z-.004,.012)],'Candeia',5)
        if bandeiras:
            m = tuple((e[k]+f[k])/2 for k in range(3))
            w = .055
            k = [(m[0]-w*cos(t),m[1]-w*sin(t),m[2]-.004),(m[0]+w*cos(t),m[1]+w*sin(t),m[2]-.004),(m[0],m[1],m[2]-.13)]
            tom = ('Pano vermelho','Pano amarelo','Pano azul','Pano branco','Pano verde')[i%5]
            p.face(k,tom)
            p.face(k[::-1],tom)


def barco(q, l=1.5, tom='Pano branco', dentro='Madeira clara', remador=True, passageiro=False):
    """A rowing boat, its bow towards +u."""
    w = .2*l
    forma = lambda k, z, b=1.: [(u*l*b,v*w*k,z+.05*l*max(0.,abs(u)*2-.45)**1.5) for u,v in ((.5,0.),(.36,-.62),(.12,-1.),(-.2,-.98),(-.44,-.66),(-.5,0.),(-.44,.66),(-.2,.98),(.12,1.),(.36,.62))][::-1][::-1]
    volta_ = lambda k, z, b=1.: [forma(k,z,b)[i] for i in (0,9,8,7,6,5,4,3,2,1)]
    rings(q,[volta_(.55,-.06,.86),volta_(1.,.1*l,1.)],tom)
    rings(q,[volta_(1.04,.1*l,1.02),volta_(1.04,.112*l,1.02),volta_(.86,.112*l,.93),volta_(.6,.02,.84)],'Madeira',False)
    q.face([(u,v,.022) for u,v,_ in volta_(.6,.02,.84)],dentro)
    for u in (-.3*l,.02*l,.26*l):
        q.block(u,0.,.075*l,.09*l,1.5*w,.02,'Madeira')
    if remador:
        pessoa(Peca(q,.04*l,0.,.02,pi),.36,sentada=True,bracos=.45,chapeu=sorte.choice((None,'Palha')))
        for s in (-1,1):
            q.tube((-.16*l,.35*w*s,.2*l),(-.02*l,2.6*w*s,.01),.012,'Madeira clara',n=4)
            q.block(-.02*l,2.6*w*s,.02,.05,.16,.02,'Madeira clara')
    if passageiro:
        pessoa(Peca(q,-.3*l,0.,.02),.34,sentada=True,saia=sorte.choice(ROUPA))


def pato(q, tom='Cal fresca', k=1.):
    """A duck on the water."""
    q = Peca(q,0.,0.,0.,0.,k)
    lathe(q,0.,0.,[(-.02,.05),(.03,.075),(.07,.05),(.085,.02)],tom,7,stretch=.62)
    q.tube((-.05,0.,.045),(-.12,0.,.09),.035,tom,.008,n=5)
    q.tube((.045,0.,.06),(.075,0.,.13),.02,tom,.022,n=5)
    lathe(q,.085,0.,[(.12,.012),(.14,.027),(.165,.012)],'Barra azul' if tom != 'Cal fresca' else tom,6)
    q.tube((.1,0.,.14),(.135,0.,.134),.012,'Pano laranja',.005,n=4)



# --- The park ---------------------------------------------------------------------------------------------------------
group('08  •  Jardim')


def candeeiro(p, x, d, z, h=1.15, watts=0.):
    """A lamp post with one lantern."""
    p.vertical(x,d,z-.05,z+.12,.04,'Ferro verde',.026,n=6)
    p.vertical(x,d,z+.12,z+h,.018,'Ferro verde',n=5)
    lathe(p,x,d,[(z+h,.035),(z+h+.13,.062)],'Candeia',6)
    lathe(p,x,d,[(z+h+.13,.08),(z+h+.2,.012)],'Ferro verde',6)
    if watts:
        LUZES.append(((x,d,z+h-.06),watts))


def coreto(q):
    """The bandstand: a stone base, eight slim columns and a swept roof."""
    R = 1.18
    lathe(q,0.,0.,[(-.2,R+.1),(.3,R+.1),(.34,R+.16),(.4,R+.16)],'Lajeado',8,pi/8)
    for i in range(3):
        q.block(0.,-R-.12-.12*i,.3-.1*i-.05,.7,.14,.1,'Cantaria')
    for i in range(8):
        a = pi/8+i*pi/4
        x, y = R*cos(a), R*sin(a)
        q.vertical(x,y,.4,1.5,.028,'Ferro verde',n=6)
        rings(q,[ret(.05,.05,1.42,x,y),ret(.07,.07,1.5,x,y)],'Ferro verde')
        X, Y = R*cos(a+pi/4), R*sin(a+pi/4)
        if i != 5:
            for z in (.78,.5):
                q.tube((x,y,z),(X,Y,z),.014,'Ferro verde',n=4)
            for j in range(1,6):
                q.vertical(x+(X-x)*j/6,y+(Y-y)*j/6,.5,.78,.008,'Ferro verde',n=3)
        q.tube((x,y,1.48),(X,Y,1.48),.03,'Pano branco',n=4)
    lathe(q,0.,0.,[(1.5,R+.24),(1.56,R+.26),(1.62,R*.86),(1.76,R*.55),(1.98,R*.26),(2.16,.09),(2.3,.05)],'Zinco',8,pi/8)
    lathe(q,0.,0.,[(2.3,.02),(2.36,.06),(2.44,.02),(2.62,.006)],'Latão',6)
    q.face([(1.1*R*cos(-a),1.1*R*sin(-a),1.49) for a in (pi/8+i*pi/4 for i in range(8))],'Cal creme')
    lathe(q,0.,0.,[(1.36,.05),(1.44,.05)],'Candeia',8)


def fonte(q):
    """The fountain in the middle of the flower bed."""
    for r0,r1,z0,z1,m in ((.78,.8,-.1,.26,'Cantaria'),(.7,.7,.26,.26,'Cantaria')):
        lathe(q,0.,0.,[(z0,r0),(z1,r1)] if z1 > z0 else [(z0,.8),(z0+.002,.7)],m,20,caps=False)
    lathe(q,0.,0.,[(.19,.71),(.195,.001)],'Água da fonte',20,caps=False)
    lathe(q,0.,0.,[(.1,.12),(.5,.07),(.55,.12),(.62,.36),(.66,.37),(.64,.3),(.63,.06),(.84,.05),(.88,.17),(.92,.17),(.9,.03)],'Cantaria',12)
    for i in range(10):
        a = tau*i/10
        c, s = cos(a), sin(a)
        pts = [(.17+.1*t,.92+.1*t-.55*t*t) for t in (0.,.3,.6,.9)] if i%2 else [(.36+.26*t,.65+.12*t-.62*t*t) for t in (0.,.35,.7,1.)]
        for (r,z),(R,Z) in zip(pts,pts[1:]):
            q.tube((r*c,r*s,z),(R*c,R*s,Z),.012,'Água branca',n=3)
    q.vertical(0.,0.,.9,1.32,.02,'Água branca',.006,n=4)


brilho('Água da fonte','7fb3ab','8fd0d8',dict(night=.5,dusk=.3,evening=.05,dawn=.05),.08)


def banco(q, m='Madeira'):
    """A park bench."""
    for y,z,a,b in ((0.,.2,.62,.17),(.1,.34,.62,.02)):
        q.block(0.,y,z,a,b,.02 if b > .1 else .15,m)
    for s in (-1,1):
        q.block(s*.26,.02,.1,.03,.17,.2,'Ferro')


p = city_parts()
x, d = CORETO
coreto(Peca(p,x,d,.02+alto_em(x,d),.1))
p.draw('Coreto',0,0,0)
LUZES.append(((x,d,alto_em(x,d)+1.34),36.))
p = city_parts()
x, d = CANTEIRO
fonte(Peca(p,x,d,alto_em(x,d)+.05))
p.draw('Fonte',0,0,0)
z = alto_em(*CANTEIRO)
for a in np.arange(0.,tau,.115):                    # box hedges in two rings, with spokes between them
    moita(x+1.86*cos(a),d+1.86*sin(a),z-.02,.24,SEBE,6,.95)
for a in np.arange(0.,tau,.2):
    moita(x+1.02*cos(a),d+1.02*sin(a),z-.02,.2,SEBE,6,.95)
folhas.flush('Clipped hedges • canteiro')
for i in range(900):
    a, r = 2.399963*i, sqrt(1.1**2+(1.76**2-1.1**2)*(i+.5)/900)
    k = int(a/tau*8)%8
    flor(x+r*cos(a),d+r*sin(a),z+.05,(1,3,2,4,1,3,2,6)[k],.062)
flores.flush('Terrace flowers • canteiro')

# --- The craft market -------------------------------------------------------------------------------------------------
group('09  •  Feira de artesanato')


def barraca(q, w, tons, artigo, fundo=1.05, h=1.36):
    """A stall under a striped awning with a scalloped edge."""
    n = max(6,2*round(w/.36))
    for s in (-1,1):
        q.vertical(s*(w/2-.05),-fundo/2,-.1,h,.025,'Madeira',n=5)
        q.vertical(s*(w/2-.05),fundo/2,-.1,h+.06,.025,'Madeira',n=5)
    a, topo = fundo/2+.2, h+.36
    for i in range(n):
        u, v, m = -w/2-.06+(w+.12)*i/n, -w/2-.06+(w+.12)*(i+1)/n, tons[i%2]
        q.face([(u,-a,h-.02),(v,-a,h-.02),(v,0.,topo),(u,0.,topo)],m)
        q.face([(v,a,h-.02),(u,a,h-.02),(u,0.,topo),(v,0.,topo)],m)
        c, r = (u+v)/2, (v-u)/2
        q.face([(c-r*cos(t),-a-.004,h-.12-.07*sin(t)) for t in (0.,pi/4,pi/2,3*pi/4,pi)]+[(v,-a-.004,h-.02),(u,-a-.004,h-.02)],m)
    for s in (-1,1):
        k = [(s*(w/2+.05),-a,h-.02),(s*(w/2+.05),a,h-.02),(s*(w/2+.05),0.,topo)]
        q.face(k if s > 0 else k[::-1],tons[0])
    q.block(0.,-.18,.27,w-.18,.62,.56,'Madeira clara')
    q.block(0.,-.2,.56,w-.08,.72,.03,'Pano branco')
    painel(q,-w/2+.04,w/2-.04,.3,.56,-.57,tons[1])
    artigo(Peca(q,0.,-.2,.575),w-.24)
    if fundo > .9:
        q.block(0.,.44,.86,w-.2,.05,.03,'Madeira')
        artigo(Peca(q,0.,.44,.875),w-.3,1)


for n,a in (('Vidro soprado azul','3f8fc4'),('Vidro soprado verde','4fae84'),('Vidro soprado âmbar','f0a23e'),('Vidro soprado rubi','d4475a'),('Vidro soprado claro','bfe3ea')):
    brilho(n,a,a,dict(day=.12,evening=.3,dusk=.5,night=.55,dawn=.2),.12,.1)
SOPRADO = ['Vidro soprado '+n for n in ('azul','verde','âmbar','rubi','claro')]


def vidros(q, w, fila_=0):
    """Blown glass: vases, bottles and bowls."""
    n = round(w/.125)
    for i in range(n):
        for v in ((-.2,.0,.18) if not fila_ else (0.,)):
            r, h, m = sorte.uniform(.028,.05), sorte.uniform(.1,.24), sorte.choice(SOPRADO)
            u = ((i+.5)/n-.5)*w+sorte.uniform(-.015,.015)
            perfil = sorte.choice((((0.,.6),(.25,1.),(.6,.42),(.85,.35),(1.,.62)),((0.,.7),(.5,1.),(1.,1.15)),((0.,.9),(.5,.9),(.68,.32),(1.,.3))))
            lathe(q,u,v,[(h*a,r*b) for a,b in perfil],m,7)


def barros(q, w, fila_=0):
    """Clay: painted figures, jugs and plates."""
    n = round(w/.15)
    for i in range(n):
        for v in ((-.19,.05) if not fila_ else (0.,)):
            u = ((i+.5)/n-.5)*w
            if sorte.random() < .5:
                r, h, m = .045, sorte.uniform(.13,.2), sorte.choice(('Barro','Pano branco','Pano azul','Pano vermelho','Pano amarelo'))
                lathe(q,u,v,[(0.,r),(h*.55,r*.55),(h*.62,r*.7),(h*.74,r*.35)],m,7)
                lathe(q,u,v,[(h*.7,.018),(h*.8,.034),(h*.95,.026),(h,.006)],'Pele clara',6)
            else:
                h = sorte.uniform(.1,.18)
                lathe(q,u,v,[(0.,.03),(h*.4,.058),(h*.75,.03),(h,.042)],sorte.choice(('Barro','Barro','Telha nova')),8)


def cestos(q, w, fila_=0):
    """Baskets, stacked and hung."""
    n = round(w/.2)
    for i in range(n):
        for v in ((-.17,.12) if not fila_ else (0.,)):
            u, r, h, m = ((i+.5)/n-.5)*w, sorte.uniform(.06,.09), sorte.uniform(.07,.14), sorte.choice(('Verga','Palha','Verga','Madeira clara'))
            lathe(q,u,v,[(0.,.72*r),(h,r),(h+.012,r*1.06),(h,.86*r),(.4*h,.7*r)],m,9)
            if sorte.random() < .5:
                for a,b in zip(range(6),range(1,7)):
                    q.tube((u-r*cos(pi*a/6),v,h+r*sin(pi*a/6)),(u-r*cos(pi*b/6),v,h+r*sin(pi*b/6)),.009,m,n=4)


LISTAS = (('Pano vermelho','Pano branco'),('Pano azul','Pano branco'),('Pano verde','Pano branco'),('Pano amarelo','Pano branco'),('Pano laranja','Pano branco'))
p = city_parts()
for x,d,t,w,i,artigo in ((3.1,-37.7,.42,1.9,0,vidros),(5.3,-36.1,.42,1.9,1,barros),(7.6,-34.7,.36,1.9,3,cestos),(10.1,-33.5,.3,1.9,2,vidros),(12.6,-32.5,.25,1.9,4,barros),(15.2,-31.6,.2,1.9,0,cestos)):
    barraca(Peca(p,x,d,baixo_em(x,d),t),w,LISTAS[i],artigo)
    livre.reserve(x,d,w+.5,1.7,t,fixed=True)
for x,d,t,i,artigo in ((-19.6,-26.6,.18,1,cestos),(-17.7,-26.2,.15,0,barros),(-13.4,-23.8,.45,3,vidros),(-15.3,-24.7,.4,2,cestos),(5.6,-18.6,.55,0,barros),(7.4,-17.4,.55,1,cestos)):
    barraca(Peca(p,x,d,alto_em(x,d),t),1.5,LISTAS[i],artigo,.85,1.2)
    livre.reserve(x,d,2.,1.5,t,fixed=True)
    LUZES.append(((x,d-.35,alto_em(x,d)+1.08),12.))
p.draw('Feira',0,0,0)

# --- Houses on the near bank ------------------------------------------------------------------------------------------
group('10  •  Casas do lado de cá')
PERTO = .82                                         # height of a storey this close


def lencois(q, u0, u1, z, n, h=(.26,.44)):
    """Sheets and shirts on a line between two posts, along u."""
    for u in (u0,u1):
        q.vertical(u,0.,0.,z+.04,.016,'Madeira',n=5)
    q.tube((u0,0.,z),(u1,0.,z),.005,'Caixilho',n=3)
    passo = (u1-u0-.1)/n
    for i in range(n):
        a, w = u0+.05+(i+.5)*passo, passo*sorte.uniform(.7,.9)
        b, m = sorte.uniform(*h), sorte.choice(('Pano branco','Pano branco','Pano branco','Pano azul','Pano vermelho','Pano amarelo','Cal creme'))
        y = [.03*sin(5.*a+k) for k in range(4)]
        for (k0,k1) in ((0,1),(1,2),(2,3)):
            c = [(a-w/2+w*k0/3,y[k0]*0.,z),(a-w/2+w*k0/3,y[k0],z-b),(a-w/2+w*k1/3,y[k1],z-b),(a-w/2+w*k1/3,y[k1]*0.,z)]
            q.face(c,m)
            q.face([(u,v+.004,w_) for u,v,w_ in c[::-1]],m)


def vaso(q, u, v, z, r=.09, tom='Barro'):
    """A clay pot. Its plant follows with the leaves."""
    lathe(q,u,v,[(z,.7*r),(z+1.5*r,r),(z+1.75*r,1.12*r),(z+1.75*r,.85*r),(z+1.55*r,.8*r)],tom,9)
    VASOS.append((*q.ponto(u,v,z+1.6*r),r))


VASOS = []


def terraco(q, w, l, H, muro):
    """A roof terrace: a tiled floor, a parapet with a tiled cap, washing, pots, a table and the hut over the stairs."""
    q.face([(-w/2,-l/2,H+.02),(w/2,-l/2,H+.02),(w/2,l/2,H+.02),(-w/2,l/2,H+.02)],'Ladrilho')
    for f,a,k in lados(q,w,l):
        f.block(0.,.06,H+.175,a-(0. if k%2 == 0 else .24),.12,.35,muro)
        f.block(0.,.06,H+.37,a+.07 if k%2 == 0 else a-.31,.19,.05,'Cumeeira')
    lado = sorte.choice((-1,1))
    c = Peca(q,lado*(w/2-.55),l/2-.62,H+.02)
    c.block(0.,0.,.42,.86,.9,.84,muro)
    porta(Peca(c,0.,-.45),0.,.32,.62,'Porta azul','Barra azul',True)
    duas_aguas(c,.86,.9,.85,.2,'Telha clara',muro,.07)
    lencois(Peca(q,-lado*.45,.12*l,H+.02,.06),-.36*w,.3*w,.82,6)
    mesa(Peca(q,-lado*.28*w,-.24*l,H+.02),(('Pano branco','Pano azul'),('Pano amarelo','Pano branco'))[lado > 0],1.35,2)
    for i in range(5):
        vaso(q,(-.42+.21*i)*w,-l/2+.24,H+.02,sorte.uniform(.07,.11))
    vaso(q,-lado*(w/2-.3),l/2-.3,H+.02,.15)
    pessoa(Peca(q,lado*.12*w,.02*l,H+.02,sorte.uniform(1.,2.)),.44,saia='c9503f',bracos=.9,parada=True)


surface('Ladrilho','cf9770',.85,texture=('ab7450',(2.2,2.2,2.2),.008))
city_paving(material('Ladrilho'),.24,.24)


def beiral(f, a, z, sai=.13):
    """The row of tile ends under the edge of a roof."""
    n = round(a/.13)
    for i in range(n):
        u = (i+.5-n/2)*a/n
        f.tube((u,-sai-.012,z-.012),(u,.02,z+.024),.044,'Telha clara',n=6)


def casa_perto(b, x, d, volta, w, l, n, *, muro='Cal branca', barra='Barra azul', plana=False, telha='Telha', z=None, forma='duas', azulejo=False):
    """A house by the viewer: shutters, balconies, a door, a coloured border, and tiles or a terrace on top."""
    z = min(baixo_em(x+a,d+c) for a in (-w/2,w/2) for c in (-l/2,l/2)) if z is None else z
    q = Peca(b,x,d,z,volta)
    H = n*PERTO+.14
    q.block(0.,0.,H/2-.3,w,l,H+.6,muro)
    for f,a,k in lados(q,w,l):
        if not a_vista(f,-.05):
            continue
        painel(f,-a/2,a/2,-.6,.3,-.01,barra)
        for s in (-1,1):
            painel(f,s*(a/2-.07)-.07,s*(a/2-.07)+.07,.3,H,-.01,barra)
        f.block(0.,-.03,H-.05,a+.06,.08,.1,muro if plana else 'Cantaria')
        m = max(1,int(a/1.02))
        for i in range(n):
            for j in range(m):
                u = ((j+.5)/m-.5)*(a-.12)
                if i == 0 and k == 0 and j == m//2:
                    porta(f,u,.42,.72,sorte.choice(('Porta verde','Porta azul','Porta vermelha')),barra,True)
                    f.block(u,-.14,-.02,.7,.28,.06,'Cantaria')
                elif i == 1 and k == 0 and j == m//2:
                    janela(f,u,i*PERTO+.09,.32,.58,vidro(True),barra,1)
                    varanda(f,u,i*PERTO+.09,.66,.24)
                    for s in (-1,0,1):
                        VASOS.append((*f.ponto(u+.2*s,-.2,i*PERTO+.13),.06))
                else:
                    janela(f,u,i*PERTO+.28,.28,.4,vidro(sorte.random() < .6),barra,2,sorte.choice(('Porta verde','Porta azul',None)))
                    if sorte.random() < .4:
                        f.block(u,-.07,i*PERTO+.27,.34,.1,.06,'Barro')
                        for s in (-1,0,1):
                            VASOS.append((*f.ponto(u+.1*s,-.07,i*PERTO+.3),.05))
        if azulejo and k == 0:
            painel(f,-.4*a/m,-.4*a/m+.2,PERTO+.4,PERTO+.7,-.02,'Barra azul')
        if not plana and (k%2 == 0 or forma != 'duas'):
            beiral(f,a,H)
    if plana:
        terraco(q,w,l,H,muro)
    elif forma == 'duas':
        duas_aguas(q,w,l,H+.03,.23*l,telha,muro,.15,True,H)
    else:
        telhado(q,w,l,H+.04,.2*min(w,l)+.1,telha,.16)
    if not plana:
        u, v = sorte.choice((-1,1))*.3*w, .16*l
        q.block(u,v,H+.35,.34,.3,1.1,muro)
        q.block(u,v,H+.92,.42,.38,.05,'Cumeeira')
        for s in (-1,1):
            q.block(u+.1*s,v,H+1.,.05,.24,.12,muro)
        q.block(u,v,H+1.08,.42,.38,.05,'Cumeeira')
    livre.reserve(x,d,w+.3,l+.3,volta,fixed=True)
    return q, H


p = city_parts()
for x,d,t,w,l,n,m,b,plana,telha,forma in (
        (-8.5,-42.2,.14,3.7,3.,1,'Cal branca','Barra azul',True,'Telha',''), (-13.2,-45.6,.08,4.3,3.4,2,'Cal fresca','Barra amarela',False,'Telha nova','duas'), (-18.4,-44.6,-.06,4.4,3.6,2,'Cal branca','Barra anil',True,'Telha',''), (-23.4,-43.6,-.1,4.2,3.6,2,'Cal creme','Barra azul',False,'Telha velha','quatro'),
        (11.6,-43.8,-.12,4.3,3.5,2,'Cal fresca','Barra gema',True,'Telha',''), (16.6,-42.2,-.22,4.4,3.6,2,'Cal branca','Barra azul',False,'Telha','duas'), (21.4,-39.8,-.3,4.2,3.6,2,'Cal branca','Barra amarela',True,'Telha',''),
        (-9.6,-50.6,.1,4.4,3.6,2,'Cal branca','Barra gema',False,'Telha','quatro'), (-15.2,-51.4,.02,4.4,3.6,2,'Cal fresca','Barra azul',True,'Telha',''), (-20.4,-50.4,-.04,4.4,3.6,2,'Cal branca','Barra amarela',False,'Telha','duas'),
        (13.4,-50.6,-.1,4.6,3.8,2,'Cal branca','Barra anil',False,'Telha nova','duas'), (18.8,-48.6,-.2,4.4,3.6,2,'Cal creme','Barra azul',False,'Telha velha','quatro')):
    casa_perto(p,x,d,t,w,l,n,muro=m,barra=b,plana=plana,telha=telha,forma=forma)
p.draw('Casas do lado de cá',0,0,0)


# --- The kitchen garden -----------------------------------------------------------------------------------------------
# Lemon trees behind a white wall, vegetable beds, a well and washing.
group('10  •  Casas do lado de cá')


def muro_branco(p, pontos, h=.58, esp=.16):
    """A whitewashed garden wall with a tiled cap."""
    for (x,d),(X,D) in zip(pontos,pontos[1:]):
        l = hypot(X-x,D-d)
        n = max(1,round(l/1.6))
        for i in range(n):
            a, b = x+(X-x)*(i+.5)/n, d+(D-d)*(i+.5)/n
            q = Peca(p,a,b,baixo_em(a,b),atan2(D-d,X-x))
            q.block(0.,0.,h/2-.2,l/n,esp,h+.4,'Cal branca')
            q.block(0.,0.,h+.022,l/n,esp+.1,.045,'Cumeeira')
            painel(q,-l/n/2,l/n/2,-.3,.16,-esp/2-.008,'Barra azul')


def poco(q):
    """A well with a winch."""
    lathe(q,0.,0.,[(-.2,.42),(.46,.4)],'Pedra do cais',12)
    lathe(q,0.,0.,[(.46,.45),(.54,.45),(.54,.28),(.4,.27)],'Cantaria',12,caps=False)
    q.face([(.28*cos(tau*i/12),.28*sin(tau*i/12),.42) for i in range(12)],'Escuro')
    for s in (-1,1):
        q.block(.4*s,0.,.8,.07,.09,.7,'Madeira')
    q.tube((-.5,0.,1.02),(.5,0.,1.02),.05,'Madeira clara',n=7)
    q.tube((.5,0.,1.02),(.5,-.16,1.1),.014,'Ferro',n=4)
    q.vertical(.06,0.,.66,1.,.008,'Palha',n=3)
    lathe(q,.06,0.,[(.52,.07),(.67,.09)],'Zinco',8,caps=False)


def horta(p, x, d, volta, w, l, linhas=4):
    """A vegetable bed: ridges of dark soil and rows of cabbages, lettuces and beans."""
    q = Peca(p,x,d,baixo_em(x,d),volta)
    for i in range(linhas):
        v = (i+.5)/linhas*l-l/2
        rings(q,[ret(w/2,.4*l/linhas,-.12,0.,v),ret(w/2-.03,.2*l/linhas,.09,0.,v)],'Terra')
        tom, h = ((CIPRESTE,.17),(LIMOEIRO,.22),(OLIVA,.18),(PLATANO,.2))[i%4]
        for j in range(int(w/.27)):
            HORTAS.append((*q.ponto(-w/2+.17+.27*j,v,.07),h*sorte.uniform(.85,1.15),tom))


def galinha(q, tom='Cal fresca'):
    lathe(q,0.,0.,[(.06,.03),(.1,.065),(.16,.05),(.19,.015)],tom,7,stretch=.7)
    q.tube((-.04,0.,.14),(-.11,0.,.22),.03,tom,.012,n=5)
    q.tube((.04,0.,.15),(.075,0.,.23),.026,tom,.022,n=5)
    q.block(.075,0.,.255,.035,.01,.03,'Pano vermelho')
    q.tube((.09,0.,.225),(.12,0.,.215),.01,'Pano amarelo',.003,n=4)
    for s in (-1,1):
        q.vertical(0.,.025*s,0.,.08,.006,'Pano laranja',n=3)


HORTAS = []
p = city_parts()
muro_branco(p,[(-5.7,-42.3),(-2.4,-41.7),(.35,-41.6)])
muro_branco(p,[(1.65,-41.65),(5.2,-41.9),(9.1,-42.7)])
for x in (.35,1.65):
    z = baixo_em(x,-41.62)
    p.block(x,-41.62,z+.32,.24,.24,1.,'Cal branca')
    lathe(p,x,-41.62,[(z+.82,.19),(z+.87,.19),(z+.92,.07),(z+1.,.09),(z+1.08,.01)],'Cumeeira',8)
x, d = -4.1,-46.4
poco(Peca(p,x,d,baixo_em(x,d),.3))
horta(p,4.5,-44.7,-.06,2.6,1.9)
horta(p,7.6,-46.,-.06,2.2,1.9)
horta(p,-4.7,-49.2,.05,2.4,1.8)
lencois(Peca(p,-2.7,-43.7,baixo_em(-2.7,-43.7),.05),-1.4,1.4,.98,7,(.3,.52))
lencois(Peca(p,4.4,-48.2,baixo_em(4.4,-48.2),-.1),-1.3,1.3,.98,6,(.3,.52))
for x,d in ((1.4,-45.2),(1.9,-45.6),(.6,-45.9),(2.3,-46.3),(.2,-47.2),(1.6,-47.3)):
    galinha(Peca(p,x,d,baixo_em(x,d),sorte.uniform(0.,tau),1.25),sorte.choice(('Cal fresca','Telha velha','Madeira')))
x, d = -.7,-46.9                                    # picking lemons: a ladder, two people and full baskets
q = Peca(p,x,d,baixo_em(x,d),.2)
for s in (-1,1):
    q.tube((.11*s,-.5,0.),(.08*s,.05,1.5),.018,'Madeira clara',n=4)
for i in range(6):
    t = (i+.7)/6.6
    q.tube((-.1,-.5+.55*t,1.5*t),(.1,-.5+.55*t,1.5*t),.012,'Madeira clara',n=4)
pessoa(Peca(q,0.,-.26,.62,pi/2),.46,cor='f1e6d2',bracos=1.,parada=True,chapeu='Palha')
pessoa(Peca(q,.62,-.3,0.,2.4),.46,saia='6fa3b8',bracos=.5,parada=True,chapeu='Palha')
for u,v in ((.34,-.62),(.72,-.72),(-.5,-.5)):
    lathe(q,u,v,[(0.,.12),(.17,.17),(.18,.15),(.13,.14)],'Verga',9,caps=False)
    lathe(q,u,v,[(.13,.14),(.2,.09),(.23,.02)],'Limão',8)
mesa(Peca(p,7.4,-49.4,baixo_em(7.4,-49.4),.4),('Pano branco','Pano verde'),1.4,3)
p.draw('Quintal',0,0,0)

p = city_parts()                                    # a jetty where rowing boats are let
s_ = RIO.cruza(-2.9)
x, d, t = RIO.em(s_,-MEIO-.35)
q = Peca(p,x,d,0.,t)
for i in range(9):
    q.block(0.,-.95+.22*i,-.16+.0,.92,.2,.045,'Madeira clara' if i%3 else 'Madeira')
for u in (-.42,.42):
    for v in (-.2,.78):
        q.vertical(u,v,-1.5,.12,.045,'Madeira',n=6)
q.block(.3,-.9,.16,.3,.34,.5,'Barra azul')
q.block(.3,-.9,.44,.4,.44,.05,'Pano branco')
for k,(u,v,tom) in enumerate(((-.72,.5,'Pano vermelho'),(.78,.45,'Barra azul'),(1.5,.3,'Barra amarela'))):
    a, b, _ = q.ponto(u,v)
    barco(Peca(p,a,b,nivel(a,b)+.02,t+pi/2+(.15,-.1,-.2)[k]),1.4,tom,remador=False)
gente(p,*q.ponto(-.1,.35,-.13),t+1.4,.42,parada=True)
gente(p,*q.ponto(.12,-.4,-.13),t-1.2,.42)
p.draw('Cais de madeira',0,0,0)

# --- The distance -----------------------------------------------------------------------------------------------------
group('11  •  Horizonte')


def moinho_de_vento(h, giro=.3):
    """A Portuguese windmill, h to the tip of its cap: a white tower, a cone on top and four triangular sails."""
    b = city_parts()
    lathe(b,0,0,[(-.2*h,.27*h),(0.,.25*h),(.62*h,.2*h)],'Cal fresca',14)
    lathe(b,0,0,[(.0,.262*h),(.1*h,.255*h)],'Barra azul',14)
    lathe(b,0,0,[(.6*h,.235*h),(.66*h,.225*h),(1.*h,.02*h)],'Zinco',14)
    b.block(0,-.24*h,.17*h,.12*h,.04*h,.3*h,'Porta azul')
    y, z, r = -.36*h, .74*h, .62*h
    b.tube((0,.1*h,z+.02*h),(0,y-.05*h,z),.02*h,'Madeira',n=5)
    ponta = [(r*cos(giro+k*pi/4),y,z+r*sin(giro+k*pi/4)) for k in range(8)]
    for k in range(8):
        b.tube((0,y,z),ponta[k],.008*h,'Madeira',n=3)
        b.tube(ponta[k],ponta[(k+1)%8],.004*h,'Madeira',n=3)
    for k in range(0,8,2):
        t = giro+k*pi/4
        e, f = (.12*r*cos(t),y-.01*h,z+.12*r*sin(t)), (.94*r*cos(t),y-.01*h,z+.94*r*sin(t))
        g_ = .62*r*cos(t+pi/4), y-.05*h, z+.62*r*sin(t+pi/4)
        b.face([e,g_,f],'Pano branco')
        b.face([f,g_,e],'Pano branco')
    return b


def estadio(w):
    """The stadium: two rings of seats in many colours, open towards us, with a swept roof on white masts at the back."""
    b = city_parts()
    l, h, n = .74*w, .2*w, 44
    volta_ = lambda k, s, z: (s*w/2*(abs(cos(k))**.7)*(1 if cos(k) > 0 else -1),s*l/2*(abs(sin(k))**.7)*(1 if sin(k) > 0 else -1),z)
    tons = ('f2c230','d8402f','2f6fb3','3f9a58','f08a35','f4efe2','f2c230','2f6fb3')
    alto = lambda k: h*(1.+.32*sin(k))
    for i in range(n):
        k, e = tau*i/n, tau*(i+1)/n
        a, c = alto(k), alto(e)
        b.face([volta_(k,1.,-.3*h),volta_(e,1.,-.3*h),volta_(e,1.04,.86*c),volta_(k,1.04,.86*a)],'e9e4d8')
        b.face([volta_(k,1.045,.36*a),volta_(e,1.045,.36*c),volta_(e,1.05,.52*c),volta_(k,1.05,.52*a)],'cool')
        for j,(s,z,S_,Z) in enumerate(((.62,.06,.72,.24),(.72,.24,.82,.44),(.84,.5,.94,.7),(.94,.7,1.04,.9))):
            b.face([volta_(e,s,z*c),volta_(k,s,z*a),volta_(k,S_,Z*a),volta_(e,S_,Z*c)][::-1],tons[(i*5+j*3+(i*j)%4)%8])
    b.face([volta_(tau*i/n,.63,.05*h) for i in range(n)],'6f9a4c')
    for s in (0,1):
        ks = [pi*(.06+.88*i/14) for i in range(15)]
        for k,e in zip(ks,ks[1:]):
            q = [volta_(k,.8,1.5*alto(k)),volta_(e,.8,1.5*alto(e)),volta_(e,1.12,1.24*alto(e)),volta_(k,1.12,1.24*alto(k))]
            b.face(q[::-1] if s else [(x,y,z-.01*w) for x,y,z in q],'f3f0ea')
    for k in np.linspace(.1,.9,7)*pi:
        x, y, z = volta_(k,1.1,0.)
        b.tube((x,y,-.2*h),(x,y,1.95*h),.008*w,'f7f5ef',n=4)
        b.tube((x,y,1.95*h),volta_(k,.82,1.5*alto(k)),.004*w,'f7f5ef',n=3)
        b.block(.97*x,.97*y,1.95*h,.05*w,.02*w,.03*w,bd._spark('fff0d0',7.))
    return b


def corta(nome, u0):
    """Cut the part of a range of hills left of u0 away, where the sea shows."""
    dados = sc.objects['Valley • '+nome].data
    bm = bmesh.new()
    bm.from_mesh(dados)
    fora_ = [v for v in bm.verts if lente.see(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z)[0] < u0]
    bmesh.ops.delete(bm,geom=fora_,context='VERTS')
    bm.to_mesh(dados)
    bm.free()


def horizonte():
    """From the back: the Atlantic, the dunes, the pine forest, the hill with the windmills; limestone hills on the right."""
    h = HORIZONTE
    bd.water('Atlântico',near=150.,far=270.,level=lente.at(0.,h+.022,150.)[1],top=h,haze=(.12,.42),sky=.4,glitter=2.8,deep='3f84a4')
    fina, cal_ = dict(detail=.7), dict(rock=('d8d0ba','aca48e'))
    bd.hills('Serra ao fundo',[(-4,.0),(1.5,.0),(5,.35),(8,1.),(11,1.7),(14,2.1),(17,1.8),(21,2.4),(26,2.8),(34,2.3)],d=200.,foot=h+.004,haze=.56,sky=.2,seed=61,woods=('6f857c','97a08c'),**fina)
    bd.hills('Dunas',[(-34,.2),(-27,.32),(-21,.2),(-15,.3),(-10,.2),(-5,.27),(0,.2),(4,.16),(9,.0),(34,.0)],d=140.,foot=h+.0185,haze=.24,sky=.2,seed=9,woods=('eed79f','f8eac6'),canopy=0.,**fina)
    bd.hills('Pinhal',[(-34,.6),(-27,.7),(-20,.58),(-13,.68),(-7,.6),(0,.62),(5,.5),(9,.3),(14,.1),(34,.05)],d=128.,foot=h+.032,haze=.26,sky=.08,seed=17,woods=('1f4a38','356848'),canopy=.1,**fina)
    serra = bd.hills('Serra do meio',[(-4,.0),(0,.0),(4,.2),(7.4,.95),(10,1.6),(13,1.45),(16.5,2.2),(20,2.6),(25,2.1),(34,2.7)],d=122.,foot=h+.02,haze=.34,sky=.12,seed=33,woods=('4f7558','a0a87c'),treeline=.62,rugged=.36,mist=.1,**cal_,**fina)
    bd.hills('Pinhal de cá',[(-34,.6),(-26,.74),(-19,.6),(-12,.7),(-5,.62),(1,.55),(6,.3),(10,.1),(34,.0)],d=112.,foot=h+.0415,haze=.16,sky=.04,seed=27,woods=('1b4430','2f5f3c'),canopy=.13,**fina)
    cabecos = bd.hills('Cabeços',[(-4,.0),(2,.0),(5,.3),(8,.85),(10.5,1.15),(13,1.4),(17,1.15),(21,1.6),(27,2.),(34,1.7)],d=106.,foot=h+.041,haze=.2,sky=.05,seed=48,woods=('3d6a48','8d9c68'),rugged=.32,treeline=.95,mist=.08,lights=(26,6,30),**cal_,**fina)
    monte = bd.hills('Monte dos moinhos',[(-34,.75),(-27,1.05),(-21,.62),(-17,.85),(-13.5,1.2),(-10.5,1.15),(-8,1.02),(-5.5,.55),(-2,.12),(2,.05),(34,.0)],d=98.,foot=h+.0545,haze=.12,sky=.03,seed=72,woods=('7d9450','b3b06c'),canopy=.02,**fina)
    for nome in ('Serra ao fundo','Serra do meio','Cabeços'):
        corta(nome,1.5)
    for u,h,giro in ((-8.3,1.25,.35),(-10.4,1.1,.15),(-13.1,1.15,.5),(-15.,1.05,.0),(-18.6,1.1,.6)):
        x, d, z = monte.crest(u)
        bd.put(moinho_de_vento(h/lente.scale(d,z),giro),'Moinho de vento',x,d,z-.12,.25 if u > -12 else .4,haze=.14,paint=True)
    for serra_,us,h,haze in ((serra,(9.9,11.6,13.6,15.8,18.,20.4,22.8),1.5,.3),(cabecos,(8.35,12.4,16.9,21.6),1.9,.16)):
        for i,u in enumerate(us):
            x, d, z = serra_.crest(u)
            bd.put(bd.turbine(h/lente.scale(d,z),angle=.3+.7*i),'Aerogerador',x,d,z-.1,.15,haze=haze,paint=True)


horizonte()
VILA = bd.City('Leiria',83,near=15.,far=73.,top=HORIZONTE+.05,level=.5,turn=.38,shrink=.4,storey=.44,pitch=.36,cell=(8.8,7.2),haze=(.02,.3),start=-9.)
_plano = VILA.ground
VILA.plots, VILA.ground = livre, lambda x,d: _plano(x,d) if d > 15. else alto_em(x,d)


def nos_arredores(x, d):
    """Where the kit's town may stand: outside our own streets, and not behind the rock."""
    u = lente.see(x,d,0.)[0]
    return not -5.2 < u < 7.4 and (d > 8. or fora(x,d,PLANALTO) > 17. and float(FRENTE.perto(x,d)[0]) > 3.)


def bairros(x, d):
    s = VILA.rng.random()
    if d < 34.:
        return 'old' if s < .66 else 'villas' if s < .9 else 'quarter' if s < .94 else 'park'
    if d < 56.:
        return 'villas' if s < .62 else 'quarter' if s < .68 else 'estate' if s < .71 else 'copse' if s < .9 else 'field'
    return 'villas' if s < .36 else 'field' if s < .62 else 'copse' if s < .9 else 'village'


x, z = lente.at(-8.05,HORIZONTE+.0465,84.)
bd.put(estadio(2.6/lente.scale(84.,z)),'Estádio',x,84.,z,.1,haze=.12,flood=.3,paint=True)
VILA.reserve(-8.05/lente.scale(62.,VILA.ground(0.,62.)),62.,4.4,30.,.04)
for i in range(16):
    d = 50.+1.5*i
    VILA.tree((-9.3+2.7*sorte.random())/lente.scale(d,VILA.ground(0.,d)),d,sorte.uniform(.4,.6)*VILA.size(d))
for u,d,h,torres,volta in ((-14.9,17.,4.3,2,.3),(14.6,18.,4.2,2,-.35),(20.2,31.,3.9,1,-.2),(-20.4,33.,3.9,1,.25)):          # parish churches, each with a small square before it
    x = u/lente.scale(d,VILA.ground(0.,d))
    VILA.reserve(x*(1-2.6/(d+60.)),d-2.9*VILA.size(d),2.8*VILA.size(d),3.4*VILA.size(d),volta)
    VILA.put(bd.church(h,torres,wall='cream',roof='redtile',head='dome',cap='stone',slim=1.15),x,d,volta,flood=.11,scale=VILA.size(d),clear=.4)
VILA.fill(bairros,where=nos_arredores,walls=('f4efe3','f7f3ea','efe6d4','f1e2c4','e6cfb4'),roofs=('c4714b','b5674a','cf8458','a85e42'),rise=.18,roof=('hip','hip','flat'),old=('gable','hip','hip'),cypress=.1,pines=.4,lit=.34,lamps=0,leafy=1.2,slabs=(3,4,5),apron=.4)
VILA.stats()

# --- Trees in the park, in town and by the river ------------------------------------------------------------------------
group('07  •  Árvores e flores')
for s in np.arange(4.,RIO.longo-6.,3.1):            # plane trees along the promenade
    x, d, _ = RIO.em(float(s),MEIO+2.15)
    if abs(x-CANTEIRO[0]) < 2.4 or abs(x+7.6) < 1.9 or abs(x-1.) < 1.2 or not livre.fits(x,d,.8,.8):
        continue
    arvore(x,d,alto_em(x,d),vento.uniform(1.9,2.5) if x < 8 else vento.uniform(1.6,2.),PLATANO,1.1,30,9,.34,.66,3)
for x,d,h,tons in ((-22,-24,2.4,PLATANO),(-19.,-21.6,2.2,CARVALHO),(-13.2,-20.4,2.3,PLATANO),(-11.4,-28.6,1.9,PLATANO),(3.4,-20.6,1.9,PLATANO),(1.9,-18.9,1.8,PLATANO),(-4.9,-19.4,1.6,CARVALHO),(-23,-20,2.5,CARVALHO),(-17.,-19.,2.,PLATANO),(-20.8,-29.4,2.2,PLATANO)):
    if livre.fits(x,d,.6,.6):
        arvore(x,d,alto_em(x,d),h,tons,1.1,30,9,.32,.66,3)
plantadas = 0
for _ in range(1500):                               # orange trees, oaks and cypresses in the yards and lanes of the town
    x, d = vento.uniform(-23.,23.), vento.uniform(-15.5,9.)
    if plantadas > 95 or fora(x,d,PLANALTO) < 5. or FRENTE.perto(x,d)[0] < -.9 or not livre.fits(x,d,.42,.42):
        continue
    plantadas += 1
    livre.reserve(x,d,.8,.8,fixed=True)
    if vento.random() < .22:
        cipreste(x,d,alto_em(x,d),vento.uniform(1.4,2.2),60)
    else:
        arvore(x,d,alto_em(x,d),vento.uniform(.9,1.6),vento.choice((LIMOEIRO,CARVALHO,PLATANO)),1.1,12,7,.25)
folhas.flush('Crown clusters • jardim')['breeze'] = .3
for x,d,h,lean in ((-14.6,-39.5,3.,.35),(12.4,-23.2,3.,-.3),(15.6,-22.,2.7,-.2),(-22.5,-39.6,2.8,.3)):
    salgueiro(x,d,baixo_em(x,d),h,lean)
for x,d,h,tons in ((12.4,-26.8,2.7,PLATANO),(18.2,-24.2,2.8,PLATANO),(21.6,-28.2,2.9,CARVALHO),(19.4,-32.6,2.6,PLATANO),(6.6,-30.6,2.2,PLATANO),(15.,-29.2,2.3,PLATANO)):
    arvore(x,d,baixo_em(x,d),h,tons,1.1,34,10,.32,.62,3)
for x,d,h in ((-5.4,-44.7,1.6),(-.6,-44.4,1.8),(3.,-43.4,1.7),(6.5,-43.7,1.7),(9.,-44.6,1.8),(-2.6,-46.6,1.8),(.1,-48.4,2.),(3.,-46.4,1.8),(5.9,-47.8,1.9),(9.4,-47.4,1.9),(-6.6,-47.2,1.9),(-2.4,-50.2,2.),(2.4,-50.8,2.),
              (5.6,-51.2,2.1),(9.4,-51.,2.),(-5.6,-52.6,2.1),(-.4,-53.4,2.1),(3.8,-54.4,2.1),(-12.,-41.6,1.6),(15.2,-38.6,1.8),(8.6,-41.,1.6)):
    limoeiro(x,d,baixo_em(x,d),h)
for x,d,z,h,tons in HORTAS:
    ramo(xyz(x,d,z+.35*h),.42*h,.42*h,tons,5,.9,1)
for i,(x,d,z,r) in enumerate(VASOS):
    if i%4 == 3 and r > .1:
        limoeiro(x,d,z,6.5*r,12)
        continue
    ramo(xyz(x,d,z+.6*r),1.3*r,1.2*r,LIMOEIRO,6,.9,1)
    for j in range(5):
        a = 2.4*j+i
        flor(x+.8*r*cos(a),d+.8*r*sin(a),z+1.35*r,(1,6,5,7,2)[i%5],.045)
for x,d,l in ((-4.9,-42.2,1.3),(-2.4,-41.8,.9),(4.6,-41.95,1.2),(8.3,-42.6,1.)):          # bougainvillea over the wall
    z = baixo_em(x,d)
    for j in range(int(9*l)):
        a, w = x+l*vento.uniform(-.5,.5), z+vento.uniform(.3,.72)
        ramo(xyz(a,d-.1,w),.2,.13,LIMOEIRO,5,.9,1)
        for k in range(11):
            flor(a+vento.gauss(0.,.13),d-.2-vento.uniform(0.,.1),w+vento.gauss(.03,.09),7,.055)
for x,d,h in ((-11.1,-40.7,2.6),(-15.9,-41.6,2.9),(9.2,-39.9,2.4),(19.,-38.4,2.8),(14.,-39.6,2.5)):
    cipreste(x,d,baixo_em(x,d),h,120)
folhas.flush('Crown clusters • margem')['breeze'] = .3
flores.flush('Terrace flowers • limões')
lenha.draw('Troncos',0,0,0)

# --- People, boats and birds ------------------------------------------------------------------------------------------
group('13  •  Vida')
p = city_parts()                                    # boats, their wakes and the ducks
for s,o,volta,l,tom,passageiro,forca in ((RIO.cruza(-2.6),-.35,.2,1.6,'Pano branco',True,.75), (RIO.cruza(2.9),.45,.1,1.5,'Barra azul',False,.7), (RIO.cruza(6.4),-.55,pi-.1,1.5,'Pano vermelho',True,.7), (RIO.cruza(-13.4),.3,.05,1.6,'Barra gema',False,.7), (RIO.cruza(15.),.2,.12,1.4,'Pano verde',True,.7)):
    x, d, t = RIO.em(s,o)
    barco(Peca(p,x,d,nivel(x,d)+.02,t+volta),l,tom,passageiro=passageiro)
    ROTAS.append((x,d,t+volta,.5*l,.2*l,forca))
for i,tom in enumerate(('Barra amarela','Pano branco','Barra anil')):       # moored at the quay
    x, d, t = RIO.em(RIO.cruza(-10.6)+1.9*i,MEIO-.4)
    barco(Peca(p,x,d,nivel(x,d)+.02,t+(0. if i%2 else pi)),1.5,tom,remador=False)
p.draw('Barcos a remos',0,0,0)
p = city_parts()
for x0,d0,n in ((.4,-31.4,5),(-9.4,-36.9,4),(10.2,-22.1,4)):
    for i in range(n):
        x, d = x0+sorte.uniform(-.7,.7), d0+sorte.uniform(-.45,.45)
        pato(Peca(p,x,d,nivel(x,d)+.015,sorte.uniform(-.6,.9)),sorte.choice(('Cal fresca','Cal fresca','Madeira')),1.25)
p.draw('Patos',0,0,0)

p = city_parts()                                    # the promenade: lamps, benches and strollers
for i,s in enumerate(np.arange(3.,RIO.longo-3.,3.4)):
    x, d, t = RIO.em(float(s),MEIO+.42)
    if abs(x) < lente.reach(d) and abs(s-MOINHO) > 1.8 and abs(s-PONTE) > .9:
        candeeiro(p,x,d,alto_em(x,d),1.2,24.)
    x, d, t = RIO.em(float(s)+1.6,MEIO+PASSEIO-.12)
    if abs(x) < lente.reach(d) and abs(s+1.6-PONTE) > 1.2:
        banco(Peca(p,x,d,alto_em(x,d),t))
        if sorte.random() < .5:
            pessoa(Peca(p,x+sorte.uniform(-.15,.15),d-.04,alto_em(x,d)+.04,t-pi/2),.32,sentada=True)
for _ in range(46):
    s, o = sorte.uniform(6.,RIO.longo-5.), MEIO+sorte.uniform(.5,PASSEIO-.15)
    x, d, t = RIO.em(s,o)
    if abs(x) < lente.reach(d) and abs(s-MOINHO) > 1.6:
        gente(p,x,d,alto_em(x,d),t+sorte.choice((0.,pi)))
for x,d in ((-10.4,-24.1),(-6.2,-23.1),(-5.4,-22.6),(.9,-22.4),(2.6,-21.7),(-1.7,-26.3),(-1.9,-18.7),(-8.,-18.9),(-7.3,-19.6),(-14.4,-26.),(-19.9,-28.5),(6.4,-19.7),(6.,-19.9),(-3.9,-25.2),(.4,-24.6),(-.2,-20.4),(-3.2,-20.),(-12.6,-26.3),(-16.4,-23.2),(-16.1,-21.)):
    gente(p,x,d,alto_em(x,d))
for t in (.1,.42,.7):                               # on the bridge
    x, d, a = RIO.em(PONTE,2.9-5.8*t)
    gente(p,x,d,.12+.36*sin(pi*t),a+sorte.choice((-1,1))*pi/2)
x, d = CORETO                                       # the band
for i in range(7):
    a = tau*i/7
    q = Peca(p,x+.72*cos(a),d+.72*sin(a),alto_em(x,d)+.42,a+pi)
    pessoa(q,.33,cor='39506a',parada=i%2 == 0,sentada=i%2 == 1,bracos=.7,chapeu='2d3a4e',saia=None)
    lathe(q,.11,0.,[(.2,.018),(.26,.02),(.32,.055)],'Latão',7)
for i in range(16):
    a = sorte.uniform(-2.9,.1)
    gente(p,x+sorte.uniform(1.9,2.7)*cos(a),d+sorte.uniform(1.9,2.6)*sin(a),alto_em(x,d),a+pi,parada=True)
p.draw('Passeantes',0,0,0)

# The square: the poet on his pedestal, café tables on both sides and lamps.
p = city_parts()
x, d = da_praca(.1,-.1)
q = Peca(p,x,d,alto_em(x,d),PRACA[4])
rings(q,[ret(.42,.42,z) for z in (-.1,.08)],'Cantaria')
rings(q,[ret(.32,.32,z) for z in (.08,.16)],'Cantaria')
rings(q,[ret(.2,.2,.16),ret(.17,.17,.24),ret(.16,.16,.72),ret(.21,.21,.78),ret(.21,.21,.83)],'Cantaria')
f = Peca(q,0.,0.,.83,-pi/2)
lathe(f,0.,0.,[(0.,.1),(.3,.085),(.42,.1),(.5,.045)],'Bronze',8)
lathe(f,0.,0.,[(.49,.03),(.53,.052),(.6,.04),(.62,.01)],'Bronze',7)
for s in (-1,1):
    f.tube((0.,.1*s,.44),(.1,.09*s,.28),.03,'Bronze',.022,n=5)
f.block(.13,.0,.29,.05,.12,.09,'Bronze')
for i,(u,v) in enumerate(((-1.9,1.75),(-1.15,1.95),(-1.95,.85),(-1.9,-.1),(1.7,1.8),(1.85,.9),(1.75,-.05),(.95,1.95),(-1.85,-1.05),(1.8,-1.))):
    x, d = da_praca(u,v)
    mesa(Peca(p,x,d,alto_em(x,d),sorte.uniform(0.,3.)),(('Pano branco','Pano vermelho'),('Pano branco','Pano branco'),('Pano amarelo','Pano branco'))[i%3],1.,sorte.choice((1,2,2,3)))
for u,v in ((-1.,-1.9),(1.1,-1.9),(-1.,.9),(1.05,.95)):
    x, d = da_praca(u,v)
    candeeiro(p,x,d,alto_em(x,d),1.25,13.)
for _ in range(22):
    u, v = sorte.uniform(-1.4,1.3), sorte.uniform(-2.9,1.6)
    if hypot(u,v) > .6:
        x, d = da_praca(u,v)
        gente(p,x,d,alto_em(x,d))
p.draw('Praça',0,0,0)

# The market: sellers, visitors and strings of lamps.
p = city_parts()
BANCAS = ((3.1,-37.7,.42),(5.3,-36.1,.42),(7.6,-34.7,.36),(10.1,-33.5,.3),(12.6,-32.5,.25),(15.2,-31.6,.2))
for x,d,t in BANCAS:
    q = Peca(p,x,d,baixo_em(x,d),t)
    pessoa(Peca(q,sorte.uniform(-.4,.4),.18,0.,-pi/2),.44,bracos=.4,parada=True)
    for _ in range(sorte.choice((2,3))):
        pessoa(Peca(q,sorte.uniform(-.8,.8),-sorte.uniform(.95,1.25),0.,pi/2+sorte.uniform(-.7,.7)),.43*sorte.uniform(.9,1.05),parada=True,saia=sorte.choice((None,None,'c9503f','e2ad55','6fa3b8')),bracos=sorte.choice((0.,0.,.5)))
    LUZES.append((q.ponto(0.,-.45,1.24),18.))
for x,d in ((1.9,-38.6),(4.6,-38.3),(6.5,-37.4),(7.,-37.),(9.2,-36.2),(11.2,-35.),(13.7,-33.9),(2.6,-34.6),(6.4,-32.9),(9.6,-30.8),(12.8,-29.4),(4.3,-33.6),(-2.4,-37.4),(-6.6,-39.4),(-7.1,-39.2),(-12.8,-40.),(17.6,-28.1),(20.4,-26.4)):
    gente(p,x,d,baixo_em(x,d),h=.42)
paus = [(1.75,-36.7),(4.4,-34.6),(7.1,-33.1),(10.,-31.7),(13.1,-30.8),(16.4,-30.2)]
for i,(x,d) in enumerate(paus):
    z = baixo_em(x,d)
    p.vertical(x,d,z-.1,z+2.05,.024,'Pano branco',n=5)
    if i:
        X, D = paus[i-1]
        grinalda(p,(X,D,baixo_em(X,D)+2.02),(x,d,z+2.02),10,.24)
p.draw('Feira • gente',0,0,0)

# --- Life on the lawns ------------------------------------------------------------------------------------------------
group('08  •  Jardim')


def cao(q, tom='Madeira'):
    """A dog on its walk."""
    q.tube((-.09,0.,.13),(.08,0.,.14),.042,tom,.046,n=6)
    q.tube((.07,0.,.15),(.13,0.,.21),.032,tom,.036,n=6)
    q.tube((.13,0.,.205),(.19,0.,.19),.026,tom,.014,n=5)
    q.tube((-.09,0.,.15),(-.15,0.,.22),.014,tom,.006,n=4)
    for u in (-.07,.06):
        for v in (-.025,.025):
            q.vertical(u,v,0.,.12,.012,tom,n=4)


def manta(q, tom, k=1.):
    """A picnic on a rug."""
    q = Peca(q,0.,0.,0.,0.,k)
    for i in range(4):
        for j in range(3):
            q.block(-.3+.2*i,-.2+.2*j,.004,.2,.2,.024,(tom,'Pano branco')[(i+j)%2])
    lathe(q,.05,.02,[(.016,.05),(.09,.075),(.095,.06)],'Verga',7)
    for u,v,a in ((-.22,-.12,.5),(.24,-.08,2.4),(.02,.2,-1.6)):
        pessoa(Peca(q,u,v,.075,a),.32,sentada=True,bracos=sorte.choice((0.,.6)))


def baloico(q):
    """Swings and a slide in a sand pit."""
    for u in (-.75,.35):
        for s in (-1,1):
            q.tube((u,.28*s,0.),(u,0.,1.02),.024,'Pano vermelho',n=5)
    q.tube((-.78,0.,1.02),(.38,0.,1.02),.026,'Pano amarelo',n=6)
    for u,v,crianca in ((-.45,.16,True),(-.05,-.1,False)):
        for s in (-1,1):
            q.tube((u+.09*s,0.,1.),(u+.09*s,v,.3),.007,'Ferro',n=3)
        q.block(u,v,.29,.24,.12,.025,'Pano azul')
        if crianca:
            pessoa(Peca(q,u,v,.3,-pi/2),.26,sentada=True,bracos=.9)
    for s in (-1,1):
        q.tube((.95+.13*s,.4,0.),(.95+.13*s,.4,.74),.02,'Pano azul',n=5)
        q.tube((.95+.13*s,.4,.74),(.95+.13*s,-.5,.1),.02,'Pano azul',n=5)
    for i in range(6):
        q.tube((.83,.41,.1+.11*i),(1.07,.41,.1+.11*i),.012,'Pano azul',n=4)
    q.face([(.83,-.5,.09),(1.07,-.5,.09),(1.07,.4,.72),(.83,.4,.72)],'Pano amarelo')
    pessoa(Peca(q,.95,.1,.52,-pi/2),.25,sentada=True,bracos=1.)


def quiosque(q):
    """A kiosk with an octagonal roof."""
    lathe(q,0.,0.,[(-.05,.52),(.42,.5)],'Barra azul',8,pi/8)
    lathe(q,0.,0.,[(.42,.56),(.46,.56)],'Cantaria',8,pi/8)
    lathe(q,0.,0.,[(.46,.45),(.92,.45)],'Lume',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        q.vertical(.48*cos(a),.48*sin(a),.44,.96,.02,'Pano branco',n=5)
    lathe(q,0.,0.,[(.92,.74),(.97,.76),(1.06,.5),(1.22,.24),(1.34,.05),(1.48,.01)],'Zinco',8,pi/8)


p = city_parts()
for x,d,t,m in ((-12.9,-28.9,.3,'Pano vermelho'),(-6.9,-26.9,-.4,'Pano azul'),(1.7,-20.6,.7,'Pano verde'),(-21.6,-22.6,.2,'Pano amarelo')):
    manta(Peca(p,x,d,alto_em(x,d)+.012,t),m,1.15)
for x,d,t,m in ((13.6,-26.2,.2,'Pano vermelho'),(8.4,-26.4,-.3,'Pano azul'),(20.6,-22.4,.5,'Pano verde')):
    manta(Peca(p,x,d,baixo_em(x,d)+.012,t),m,1.3)
for x,d,t,m in ((-11.2,-26.6,.4,'Madeira'),(2.9,-20.9,.6,'Cal fresca'),(-18.4,-20.4,2.,'Palha')):
    cao(Peca(p,x,d,alto_em(x,d),t,1.2),m)
for x,d,t,m in ((-3.9,-39.1,.3,'Madeira'),(18.8,-27.2,.4,'Pano branco'),(-10.6,-39.8,3.1,'Palha')):
    cao(Peca(p,x,d,baixo_em(x,d),t,1.5),m)
x, d = 16.9,-23.7
q = Peca(p,x,d,baixo_em(x,d)+.02,.25,1.15)
lathe(q,.15,0.,[(-.04,1.5),(.03,1.45)],'Palha',16)
baloico(Peca(q,0.,0.,.03))
x, d = -14.6,-21.8
quiosque(Peca(p,x,d,alto_em(x,d),.2,1.1))
x, d = 11.,-27.4
quiosque(Peca(p,x,d,baixo_em(x,d),.2,1.25))
for i in range(3):
    a = 1.1+1.5*i
    mesa(Peca(p,x+1.35*cos(a),d+1.1*sin(a),baixo_em(x,d),a),('Pano branco','Pano laranja'),1.2,2)
for x,d,h in ((-11.6,-28.,.3),(-10.9,-29.2,.26),(-20.4,-24.1,.3),(-19.3,-23.6,.27),(2.7,-19.2,.3)):
    gente(p,x,d,alto_em(x,d),None,h)
for x,d in ((9.9,-25.2),(14.9,-24.9),(15.6,-25.1),(18.4,-24.8),(19.9,-24.6),(12.4,-28.9),(9.4,-28.2)):
    gente(p,x,d,baixo_em(x,d),None,.41)
for x,d,w in ((-12.6,-24.6,18.),(-4.4,-23.6,0.),(-5.,-22.,18.),(1.3,-22.,18.),(-8.6,-29.2,16.),(-15.6,-18.6,16.),(-20.4,-27.8,16.),(5.2,-20.9,14.)):
    candeeiro(p,x,d,alto_em(x,d),1.2,w)
for x,d,w in ((-13.6,-39.,18.),(-8.2,-38.9,18.),(-3.4,-37.2,20.),(.2,-35.,18.),(18.6,-26.4,18.),(22.2,-24.6,16.),(11.6,-29.,20.),(-.1,-42.4,14.)):
    candeeiro(p,x,d,baixo_em(x,d),1.45,w)
p.draw('Relvados',0,0,0)


def orla(pontos, alto_, passo=.24, h=.2, afasta=.62):
    """Low hedges on both sides of a path."""
    linha = Linha(pontos,.1)
    for s in np.arange(.5,linha.longo-.4,passo):
        for lado in (-1,1):
            x, d, _ = linha.em(float(s),lado*afasta)
            if min(risco(x,d,o) for o in PASSEIOS) > .5 and relvado(np.array(x),np.array(d)) > .06:
                moita(x,d,alto_(x,d)-.02,h,SEBE,6,1.05)


orla(PASSEIOS[0],alto_em)
orla(PASSEIOS[1],alto_em)
folhas.flush('Clipped hedges • alamedas')
for x,d,r,m in ((-13.4,-26.9,.8,(1,3)),(-4.9,-20.4,.7,(4,6)),(1.6,-24.9,.6,(3,2)),(-18.6,-24.,.8,(5,6)),(5.2,-19.4,.6,(1,2)),(-3.6,-26.9,.55,(4,2))):       # round beds
    z = alto_em(x,d)
    for a in np.arange(0.,tau,.24/r):
        moita(x+r*cos(a),d+r*sin(a),z-.02,.17,SEBE,5,1.)
    for i in range(int(210*r*r)):
        a, q = 2.399963*i, .88*r*sqrt((i+.5)/(210*r*r))
        flor(x+q*cos(a),d+q*sin(a),z+.06+.12*(1.-(q/r)**2),m[int(q*5/r)%2],.06)
folhas.flush('Clipped hedges • canteiros')
for _ in range(1500):                               # daisies and poppies in the grass
    if vento.random() < .4:
        x, d = vento.uniform(-24.,8.), vento.uniform(-32.,-17.)
        if relvado(np.array(x),np.array(d)) > .1:
            flor(x,d,alto_em(x,d),vento.choice((2,2,3)),.042)
    else:
        x, d = vento.uniform(-24.,24.), vento.uniform(-55.,-20.)
        if RIO.perto(x,d)[0] < -MEIO-1.5 and livre.fits(x,d,.1,.1) and fora(x,d,FEIRA) > .3 and risco(x,d,VEREDA) > .7:
            flor(x,d,baixo_em(x,d),vento.choice((2,3,3,1)),.05)
flores.flush('Terrace flowers • relvados')

# --- Light and water --------------------------------------------------------------------------------------------------
group('12  •  Luz')
for nome,baixo,alto,forca in ((PACO,5.,11.6,1.05),(MURALHA,3.8,9.,.8),('Cantaria',.6,11.,.35),(SE,SE_Z-.6,SE_Z+3.,.85),('Cal da torre',TORRE_Z-.5,TORRE_Z+4.4,1.05),('Rocha',4.,7.4,.3),('Barra cinzenta',4.,8.,.5)):
    iluminar(nome,baixo,alto,forca)
w = bd._Graph(material('Fjord'))
for soquete,v in (('Roughness',.09),('Metallic',.2),('Specular IOR Level',.5)):
    w.bs.inputs[soquete].default_value = v
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp.elements
rampa[0].color, rampa[1].color = color('2c5f4c'),color('5a8f6c')
marca = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
cor = w.blend(w.math('MULTIPLY',marca('Fundo'),.45),w.bs.inputs['Base Color'].links[0].from_socket,color('1f4d40'))
cor = w.blend(w.math('MULTIPLY',marca('Baixio'),.6),cor,color('a3a676'))
branco = w.math('MULTIPLY',marca('Espuma'),w.node('MapRange',w.noise(1.,3.,(6.,6.,1.)),.3,.56,.25,1.).outputs[0],clamp=True)
w.set(w.bs.inputs['Base Color'],w.blend(branco,cor,color('eef6f1')))
rio()
for (x,d,z),watts in LUZES:
    lamp('Candeeiro',xyz(x,d,z),watts,.06,'ffc27a').visible_glossy = False
