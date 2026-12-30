"""Coimbra. The university on its hill above the Mondego, seen from the heights of Santa Clara on the left bank.

The camera looks east-north-east, bearing 65 degrees, from about 40.2043 N 8.4363 W, 920 m from the clock tower. North is on the left. The west lies
behind us, and by the rule for bearings under 90 degrees the evening sun stands on the left. Santa Cruz lies at 40 degrees, the tower at 65, the
library and the road bridge at 69, the Pedro e Inês footbridge at 114 and the ruins of Santa Clara-a-Velha at 127. That order from left to right is
kept, but heights are enlarged and distances drawn together: Santa Cruz stands nearer to the tower, and the footbridge and the ruins are brought in
from beyond the right edge.

The tower shows its south-west side, with the clock above the open bell stage. The library stands beside it, long side to the river, since its portal
opens on the courtyard behind. Not confirmed are the outline of the hills on the horizon, the piers of the bridges, the ornament and the lighting of
the tower and the places of the hospital, the seminary and the stadium. The park, its kiosk and the stairs through the old town are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments, sunrise, sunset

queda = radians(13.)
aim_camera(xyz(0.,-focus*cos(queda),8.+focus*sin(queda)),13.,480.)
sc['orbit_target'] = tuple(xyz(0.,2.,6.))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings, saloon

sorte, livre, lente = Random(1290), Plots(), bd.Lens()        # the year in which the university was founded
AGUA, CAIS, ALTA, PLANALTO = -.6, .36, 6., 1.9               # the river, its quay, the courtyard of the university and the town behind it
HORIZONTE = .425

# --- Materials -------------------------------------------------------------------------------------------------------


def mancha(g, escala, de, ate, forca=1.):
    """Clouds of noise between nothing and forca."""
    return g.node('MapRange',g.noise(1.,4.,escala),de,ate,0.,forca).outputs[0]


def cal(nome, tom, sombra, velho='b9a387'):
    """Limewash: clouded, with streaks of rain."""
    g = bd._Graph(surface(nome,tom,.88,texture=(sombra,(1.6,1.6,2.2),.01)))
    base = g.bs.inputs['Base Color']
    cor = g.blend(mancha(g,(1.2,1.2,1.5),.55,.78,.38),base.links[0].from_socket,color(velho))
    g.set(base,g.blend(mancha(g,(3.6,3.6,.42),.6,.8,.26),cor,color('8d7c69')))
    return nome


def pedra(nome, tom, sombra, fiada=.16, velho='a8967a', escorre=.3):
    """Limestone in courses, darker where the rain runs down."""
    g = bd._Graph(city_bond(surface(nome,tom,.86,texture=(sombra,(2.3,2.3,2.7),.016)),True,course=fiada))
    base = g.bs.inputs['Base Color']
    cor = g.blend(mancha(g,(.9,.9,1.2),.52,.75,.4),base.links[0].from_socket,color(velho))
    g.set(base,g.blend(mancha(g,(3.1,3.1,.36),.57,.78,escorre),cor,color('6f6353')))
    return nome


for n,a,b in (
        ('branca','f6f0e3','ded3bd'), ('alva','f3ebdb','d6c9b1'), ('creme','f3e4c6','d8c49d'), ('marfim','ecdfc8','cdbd9f'), ('ocre','e5b86e','c0904c'), ('amarela','f0d291','d0ab62'),
        ('rosa','e8c3ab','c99c82'), ('pérola','dcd8cc','bab3a4'), ('salmão','dfa583','bb7c5c')):
    cal('Cal '+n,a,b)
for n,a,b,f in (('Ançã','f2e8d2','d6c8a8',.15), ('Ançã clara','f8f0df','e2d5ba',.21), ('dourada','dcc291','b59867',.13), ('do cais','cdc3ad','9f947e',.2), ('molhada','7d7663','58543f',.2)):
    pedra('Pedra '+n,a,b,f)
for n,a,b in (('Cantaria','efe6d2','cfc1a3'), ('Soco','bdb09a','988b75'), ('Betão','d6d0c3','b0a898'), ('Ombreira','d9cdb4','b8aa8d')):
    surface(n,a,.84,texture=(b,(2.6,2.8,3.),.012))
TELHAS = [city_pantiles(n,a,b,rib=.13) for n,a,b in (('Telha','c8734a','8d4a2f'), ('Telha nova','d88a5b','a45e3a'), ('Telha velha','ae694b','744532'), ('Telha rosada','ca8062','945340'))]
surface('Cumeeira','dc9a70',.8,texture=('b0683f',(3.,3.,3.),.01))
for n,a in (('Porta verde','335c48'), ('Porta vermelha','8c3b2d'), ('Porta castanha','6d4631'), ('Porta azul','3b5c78'), ('Caixilho','f7f2e6'), ('Portada','4c7059'), ('Sombra','40372f')):
    surface(n,a,.6)
surface('Ferro','2b3032',.45,.45)


def luz(nome, tom, brilho, horas, rough=.3, metal=0.):
    """A surface with a light of its own that follows the hours."""
    bs = surface(nome,tom,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(brilho)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',horas.get(phase,0.),frame)
    return nome


HORAS = dict(dawn=.3,day=.012,evening=.3,dusk=.85,night=1.05)
VIDROS = []
for i,(a,b,c,k) in enumerate((('48667c','2a3b4e','986549',.02), ('56646c','2f343f','c78747',.05), ('41576a','252c3c','ffc065',.6), ('45464c','202128','ffbe73',1.6), ('52463f','292227','ef8b35',1.2), ('58544f','2b2930','ffd291',2.1))):
    VIDROS.append(luz('Vidro %d'%i,a,c,{p: k*v for p,v in HORAS.items()},.24,.2))


def vidro(r, quente=False):
    return VIDROS[r.choice((2,3,3,4,4,5) if quente else (0,0,1,1,2,2,3,3,4,5))]


# --- Geometry --------------------------------------------------------------------------------------------------------


class Eixos(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from it, w up."""
    def __init__(self, dentro, x=0., d=0., z=0., volta=0., k=1.):
        super().__init__()
        self.dentro, self.x, self.d, self.z, self.k = dentro, x, d, z, k
        self.c, self.s = cos(volta)*k, sin(volta)*k

    def ponto(self, u, v, w=0.):
        p = self.x+self.c*u-self.s*v, self.d+self.s*u+self.c*v, self.z+self.k*w
        return self.dentro.ponto(*p) if isinstance(self.dentro,Eixos) else p

    def add(self, vs, fs, m):
        x, d, z, c, s, k = self.x, self.d, self.z, self.c, self.s, self.k
        self.dentro.add([(x+c*u-s*v,d+s*u+c*v,z+k*w) for u,v,w in vs],fs,m)


def quadro(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def ruido(x, y, semente, oitavas=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),semente,oitavas)


def linha(pontos, passo):
    """Even samples of a smooth line through the points."""
    n, fino = len(pontos), []
    for i in range(n-1):
        p = [pontos[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fino.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(p[0]))))
    fino.append(tuple(pontos[-1]))
    out, resto = [], 0.
    for p,q in zip(fino,fino[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while resto < l:
            out.append(tuple(a+resto/l*(b-a) for a,b in zip(p,q)))
            resto += passo
        resto -= l
    return out+[fino[-1]]


def passos(via, passo, inicio=None):
    """Points and headings at a regular distance along a line."""
    out, resto = [], passo/2 if inicio is None else inicio
    for p,q in zip(via,via[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while resto < l:
            t = resto/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            resto += passo
        resto -= l
    return out


def ao_lado(x, d, a, o):
    """o metres to the left of a line with heading a."""
    return x-o*sin(a), d+o*cos(a)


# --- The lie of the land ---------------------------------------------------------------------------------------------

def margem(x):
    """Edge of the quay on the far bank. The river comes from the right, out of the distance."""
    x = np.asarray(x,float)
    return -6.9+.11*x+.034*np.maximum(0.,x-9.5)**2


def praia(x):
    """The water's edge on the near bank."""
    x = np.asarray(x,float)
    return -27.4+.09*x+.32*np.sin(.33*x+1.)+.14*np.sin(.9*x)+.052*np.maximum(0.,x-8.)**2


_p = np.array([(-34,-12,.36),(-34,0,.4),(-34,12,1.2),(-34,22,2.4),(-26,-10,.36),(-26,2,.4),(-26,12,1.3),(-26,22,2.6),(-20,-9,.36),(-20,-1,.38),(-20,6,.5),(-20,13,1.5),(-20,22,2.6),
               (-15,-8,.36),(-15,0,.4),(-15,7,.6),(-15,13,1.4),(-15,22,2.2),(-11,-8,.36),(-11,-2,.38),(-11,4,.6),(-11,9,1.),(-11,14,1.5),(-11,22,1.9),
               (-8,-7.8,.36),(-8,-3,.42),(-8,1,.6),(-8,4.5,.95),(-8,8,2.2),(-8,11,3.3),(-8,15,3.7),(-8,22,2.6),(-5.2,-7.4,.36),(-5.2,-4,.5),(-5.2,-1,1.2),(-5.2,2.5,2.3),(-5.2,6,3.5),(-5.2,9,4.7),(-5.2,12,5.1),(-5.2,18,5.1),
               (-2,-7,.36),(-2,-4.2,.42),(-2,-1.4,1.3),(-2,2,2.6),(-2,5.5,4.),(-2,8.6,5.1),(-2,14,5.1),(-2,20,5.),(1.4,-6.8,.36),(1.4,-3.6,.4),(1.4,-1,1.4),(1.4,2.4,2.9),(1.4,5.4,4.3),(1.4,7.6,5.1),(1.4,14,5.1),(1.4,20,5.),
               (5,-6.3,.36),(5,-3,.4),(5,-.4,1.4),(5,2.6,3.1),(5,4.8,4.6),(5,6.,5.1),(5,12,5.1),(5,20,5.),(8.5,-6,.36),(8.5,-2.8,.42),(8.5,.4,1.3),(8.5,4.,2.8),(8.5,7.6,4.4),(8.5,10,5.1),(8.5,18,5.),
               (12,-5.4,.36),(12,-2.2,.42),(12,2.6,1.2),(12,7,2.4),(12,12,3.9),(12,18,4.3),(16,-3.6,.36),(16,1.5,.5),(16,7,1.3),(16,13,2.4),(16,20,3.1),
               (20,-.4,.36),(20,5,.45),(20,11,1.1),(20,18,2.1),(24,3,.36),(24,9,.4),(24,16,1.1),(24,22,1.7),(30,10,.36),(30,16,.5),(30,22,1.1),(36,18,.36),(36,24,.6)],float)
_c, _z = _p[:,:2]/10., _p[:,2]
_z = _z+.19*(_z-CAIS)*suave((_z-.6)/3.)                       # the hill is steeper than the sketch of its heights


def _placa(r2):
    return .5*r2*np.log(r2+1e-9)


_n = len(_p)
_t = np.concatenate((np.ones((_n,1)),_c),1)
_w = np.linalg.solve(np.block([[_placa(((_c[:,None]-_c[None])**2).sum(-1))+.004*np.eye(_n),_t],[_t.T,np.zeros((3,3))]]),np.concatenate((_z,np.zeros(3))))


def relevo(x, d):
    """The hill: a thin plate bent through the heights above."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    q = np.stack((x.ravel(),d.ravel()),1)/10.
    out = np.concatenate([_placa(((p[:,None]-_c[None])**2).sum(-1))@_w[:-3]+_w[-3]+p@_w[-2:] for p in np.array_split(q,len(q)//4000+1)])
    out, atras = np.clip(out.reshape(x.shape),CAIS,ALTA), suave((d-19.5)/6.)
    return out*(1.-atras)+atras*np.minimum(out,PLANALTO)


class Malha:
    """A function sampled on a grid once, read between its points ever after."""
    def __init__(self, a, b, passo, fn):
        self.a, self.passo = a, passo
        self.rows = fn(*np.meshgrid(np.arange(a[0],b[0]+passo,passo),np.arange(a[1],b[1]+passo,passo),indexing='ij')).tolist()

    def __call__(self, x, d):
        u, v = [min(n-1.001,max(0.,(p-a)/self.passo)) for p,a,n in zip((x,d),self.a,(len(self.rows),len(self.rows[0])))]
        i, j = int(u), int(v)
        u, v, p, q = u-i, v-j, self.rows[i], self.rows[i+1]
        return (1.-u)*((1.-v)*p[j]+v*p[j+1])+u*((1.-v)*q[j]+v*q[j+1])


chao = Malha((-36.,-12.),(36.,26.),.25,relevo)


def manto(nome, X, D, Z, m, fica=None, **campos):
    """A height field over a grid. fica leaves out cells, campos become attributes of the mesh."""
    n = X.shape[1]
    i, j = np.nonzero(np.ones((X.shape[0]-1,n-1),bool) if fica is None else fica)
    faces = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    usados, volta = np.unique(faces,return_inverse=True)
    ob = mesh(nome,[xyz(*p) for p in np.stack((X.ravel()[usados],D.ravel()[usados],Z.ravel()[usados]),1).tolist()],volta.reshape(-1,4).tolist(),m,True)
    for campo,valores in campos.items():
        ob.data.attributes.new(name=campo,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(np.broadcast_to(valores,X.shape),0.,1.).astype(np.float32).ravel()[usados])
    return ob

# --- Houses ----------------------------------------------------------------------------------------------------------
# Tall, narrow and stacked: limewash, limestone round every window, low hipped roofs of clay tiles.
ANDAR = .5
MUROS = ['Cal branca']*5+['Cal alva']*4+['Cal creme']*3+['Cal marfim']*2+['Cal ocre','Cal ocre','Cal amarela','Cal rosa','Cal rosa','Cal pérola','Cal salmão']
CASAS, bairros = [], {}


def lados(q, w, l):
    """The four walls of a box, front first: number, axes with the wall in the plane v = y, width, y."""
    for k,(a,b) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        yield k, Eixos(q,0,0,0,k*pi/2), a, -b/2


class Tapa:
    """What the houses in front already hide, as a height in the frame for every column."""
    def __init__(self):
        self.alto = [-99.]*600

    def ponto(self, p):
        u, top = lente.see(*p)
        return u, (.5-top)*lente.rise

    def esconde(self, p, folga=.14):
        u, y = self.ponto(p)
        i = round(10*(u+30.))
        return 3 <= i < 597 and y < min(self.alto[i-3:i+4])-folga

    def cobre(self, pontos):
        us, ys = zip(*map(self.ponto,pontos))
        for i in range(max(0,round(10*(min(us)+30.))),min(599,round(10*(max(us)+30.)))+1):
            self.alto[i] = max(self.alto[i],min(ys))


tapa = Tapa()


def janela(f, u, y, z, w, h, m, *, liv=1, bordo='Cantaria', portada=None):
    """A window in the wall v = y. (u, z) is the middle of its sill. The bars keep clear of the quarter points of the glass."""
    if liv:
        quadro(f,u,y-.012,z-.035,w+.075,h+.075,bordo)
    quadro(f,u,y-.02,z,w,h,m)
    if liv:
        quadro(f,u+.007,y-.026,z,.02,h-.022,'Caixilho')
        quadro(f,u,y-.028,z+.63*h,w,.018,'Caixilho')
        quadro(f,u,y-.024,z+h-.022,w,.022,'Sombra')
    if liv > 1:
        f.block(u,y-.035,z-.045,w+.13,.07,.03,bordo)
        if portada:
            for s in (-1,1):
                f.block(u+s*(.78*w+.03),y-.021,z+h/2,.5*w,.022,h+.02,portada)


def porta(f, u, y, w, h, m, bordo='Cantaria', arco=False):
    """A door from the pavement up, with a round or a straight head."""
    for k,(a,b,o,c) in enumerate(((w+.1,h+.055,.016,bordo),(w,h,.024,m))):
        r = a/2
        if arco:
            f.face([(u-r,y-o,-.02),(u+r,y-o,-.02)]+[(u+r*cos(pi*i/8),y-o,b-r+r*sin(pi*i/8)) for i in range(9)],c)
        else:
            quadro(f,u,y-o,-.02,a,b,c)


def grade(f, u, y, z, w, h=.19, gap=.07, m='Ferro'):
    """An iron railing in the plane v = y."""
    f.block(u,y,z+h,w,.018,.018,m)
    n = max(3,round(w/gap))
    for i in range(n+1):
        quadro(f,u+(i/n-.5)*(w-.02),y-.002,z,.011,h,m)


def varanda(f, u, y, z, w, m='Cantaria'):
    """A narrow balcony on two brackets."""
    f.block(u,y-.085,z-.02,w,.17,.035,m)
    for s in (-1,1):
        f.block(u+s*.34*w,y-.05,z-.06,.04,.1,.05,m)
        f.block(u+s*(w/2-.01),y-.085,z+.19,.016,.17,.016,'Ferro')
    grade(f,u,y-.165,z,w-.01)


def estendal(f, u, y, z, w):
    """Washing on a line below a window."""
    f.block(u,y-.13,z,w,.008,.008,'Caixilho')
    for s in (-1,1):
        f.block(u+s*.46*w,y-.07,z,.01,.13,.012,'Ferro')
    n = max(3,round(w/.095))
    for i in range(n):
        h = sorte.uniform(.09,.17)
        f.block(u+((i+.5)/n-.5)*w*.9,y-.13,z-h/2,.76*w/n,.012,h,sorte.choice(('f6f2ea','f6f2ea','c9544a','6f93b0','e2b04f','f3ead8','7d9c86')))


def telhado(q, w, l, z, alto, m, o=.1, cume=True):
    """A hipped roof over a plan of w x l, with ridge tiles."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-b),.01) if w >= l else (.01,max(.03,b-a))
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in ((a-.07,b-.07,z-.07),(a,b,z-.04),(a,b,z),(e,g,z+alto))],m)
    if cume:
        for s in (-1,1):
            for t in (-1,1):
                q.tube((s*a,t*b,z+.006),(s*e,t*g,z+alto+.006),.022,'Cumeeira',n=4)
        q.tube((-e,-g,z+alto+.008),(e,g,z+alto+.008),.027,'Cumeeira',n=5)


def duas_aguas(q, w, l, z, alto, m, muro=None, o=.1, cume=True, beira=.06):
    """A gabled roof. The ridge runs along u, muro closes the gables."""
    a, b = w/2+beira, l/2+o
    for s in (-1,1):
        cima, baixo = [(-a,s*b,z),(a,s*b,z),(a,0,z+alto),(-a,0,z+alto)], [(-a,s*b,z-.045),(a,s*b,z-.045),(a,s*b,z),(-a,s*b,z)]
        for k in (cima,baixo):
            q.face(k if s < 0 else k[::-1],m)
        if muro:
            k = [(s*w/2,-l/2,z-.01),(s*w/2,l/2,z-.01),(s*w/2,0,z+alto*(1.-o/b)-.03)]
            q.face(k if s > 0 else k[::-1],muro)
        for t in (-1,1):
            k = [(s*a,t*b,z-.045),(s*a,t*b,z),(s*a,0,z+alto),(s*a,0,z+alto-.05)]
            q.face(k if s*t < 0 else k[::-1],m)
    if cume:
        q.tube((-a,0,z+alto+.004),(a,0,z+alto+.004),.027,'Cumeeira',n=5)


def chamine(q, u, v, z0, z1, m='Cal alva'):
    """A chimney with a slab on four feet."""
    q.block(u,v,(z0+z1)/2,.19,.15,z1-z0,m)
    q.block(u,v,z1+.012,.23,.19,.03,'Cantaria')
    q.block(u,v,z1+.05,.13,.1,.05,'Sombra')
    q.block(u,v,z1+.088,.24,.2,.026,'Cumeeira')


def trapeira(q, u, v, z, m, telha):
    """A dormer with a little gabled roof."""
    q.block(u,v,z+.06,.27,.34,.3,m)
    janela(q,u,v-.17,z+.02,.14,.15,VIDROS[2],liv=1)
    duas_aguas(Eixos(q,u,v,0,pi/2),.36,.3,z+.215,.085,telha,m,.05,False)


def casa(q, w, l, n, ve, *, h=ANDAR, muro=None, telha=None, liv=1, forma='quatro', gira=False, fundo=.6, luz=.34, varandas=.2, cunhal=False, portada=None, sotao=False, comercio=False, passo=.36, inclina=.2, azulejo=False, mirante=False, roupa=0):
    """A house with n storeys on a plan of w x l, its front at v = -l/2. ve(k, p) tells whether a point of wall k can be seen."""
    muro, telha = muro or sorte.choice(MUROS), telha or sorte.choice(TELHAS)
    H = n*h+.08
    q.block(0,0,(H-fundo)/2,w,l,H+fundo,muro)
    if cunhal or liv > 1:
        for s in (-1,1):
            q.block(s*(w/2-.035),-l/2+.03,(H-fundo)/2-.01,.09,.09,H+fundo-.02,'Cantaria')
    for k,f,span,y in lados(q,w,l):
        if not (ve(k,f.ponto(0,y-.2,H)) or ve(k,f.ponto(-.4*span,y-.2,H)) or ve(k,f.ponto(.4*span,y-.2,H))):
            continue
        f.block(0,y-.016,H-.03,span+.032,.05,.05,'Cantaria')
        if liv:
            quadro(f,0,y-.008,-fundo,span,.13+fundo,'Soco')
        if azulejo and k == 0:
            quadro(f,0,y-.006,h,span-.18,H-h-.05,azulejo)
        m = max(1,int((span-.08)/passo))
        entra = sorte.randrange(m) if k == 0 else -1
        for i in range(n):
            nobre = i == 1 and k == 0 and sorte.random() < varandas
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(span-.06), i*h
                if not ve(k,f.ponto(u,y-.2,z+h)):
                    continue
                vidro_ = vidro(sorte,sorte.random() < luz)
                if i == 0:
                    if comercio and k == 0:
                        porta(f,u,y,.8*passo,.4,vidro(sorte,True) if j != entra else 'Porta castanha')
                        if j % 2:
                            f.block(u,y-.1,.42,.84*passo,.2,.014,sorte.choice(('b4453a','e9dcc0','3f6a5c','d9a441')))
                    elif j == entra:
                        porta(f,u,y,.17,.36,sorte.choice(('Porta verde','Porta vermelha','Porta castanha','Porta castanha','Porta azul')),arco=sorte.random() < .4)
                    elif sorte.random() < .7:
                        janela(f,u,y,.19,.13,.17,vidro_,liv=min(1,liv))
                    continue
                if k and sorte.random() < .34:                # fewer windows in the side walls
                    continue
                if nobre and (j-m//2) % 2 == 0:
                    janela(f,u,y,z+.045,.17,.35,vidro_,liv=min(1,liv))
                    varanda(f,u,y,z+.045,.29)
                else:
                    janela(f,u,y,z+.12,.155,.26 if i < n-1 or n < 3 else .21,vidro_,liv=liv,portada=portada)
                    if roupa and i == roupa and j == m//2:
                        estendal(f,u,y,z+.07,min(.8,span-.3))
    alto = inclina*(w if gira else l) if forma == 'duas' else inclina*min(w,l)+.03
    if forma == 'duas':
        duas_aguas(Eixos(q,0,0,0,pi/2) if gira else q,l if gira else w,w if gira else l,H+.02,alto,telha,muro,cume=liv > 0)
    elif forma == 'plano':
        q.block(0,0,H+.06,w+.05,l+.05,.12,'Betão')
        alto = .12
    else:
        telhado(q,w,l,H+.02,alto,telha,cume=liv > 0)
    if mirante:                                               # a glazed lookout on the roof
        g = Eixos(q,0,.02*l,H+.45*alto)
        g.block(0,0,.2,.62,.5,.5,muro)
        for _,f,span,y in lados(g,.62,.5):
            quadro(f,0,y-.01,.16,span-.1,.22,vidro(sorte,True))
            for t in (-.17,.0,.18):
                quadro(f,t*span,y-.016,.16,.022,.22,'Caixilho')
        telhado(g,.62,.5,.47,.13,telha,.07)
    elif sotao and forma != 'plano':
        for u in ((-.24*w,.24*w) if w > 1.2 else (0.,)):
            trapeira(q,u,-.27*l,H+.35*alto,muro,telha)
    if forma != 'plano' and sorte.random() < .72:
        u, v = sorte.choice((-1,1))*.3*w, sorte.uniform(-.02,.2)*l
        chamine(q,u,v,H+.02,H+alto+.14,muro)
    return H+alto


def lote(x, d, volta, w=1.2, l=1.4, n=3, *, forca=False, bairro='Alta', piso=None, folga=.03, **estilo):
    """Claim a plot. The houses are built together at the end, from front to back."""
    if not forca and not livre.fits(x,d,w+folga,l+folga,volta):
        return False
    livre.reserve(x,d,w+folga,l+folga,volta,fixed=True)
    c, s = cos(volta), sin(volta)
    z = [chao(x+c*u-s*v,d+s*u+c*v) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2)]
    base = .5*max(z)+.5*sum(z)/len(z) if piso is None else piso
    CASAS.append((d,x,volta,w,l,n,base,base-min(z)+.25,bairro,estilo))
    return True


def dentro(p, casa_, folga=.02):
    d, x, volta, w, l, n, z, *_, estilo = casa_
    c, s, a, b = cos(volta), sin(volta), p[0]-x, p[1]-d
    return abs(c*a+s*b) < w/2+folga and abs(c*b-s*a) < l/2+folga and p[2] < z+n*estilo.get('h',ANDAR)+.1


def erguer():
    """Build the houses. Windows that a neighbour or the row in front hides are left out."""
    for c in sorted(CASAS,key=lambda c: c[0]-.5*c[4]):
        d, x, volta, w, l, n, z, fundo, bairro, estilo = c
        perto = [o for o in CASAS if o is not c and hypot(o[1]-x,o[0]-d) < .75*(w+l+o[3]+o[4])/2+.4]
        def ve(k, p):
            return cos(volta+k*pi/2-.12*np.sign(p[0])) > -.2 and not any(dentro(p,o) for o in perto) and not tapa.esconde(p)
        q = Eixos(bairros.setdefault((bairro,round(d/9.)),city_parts()),x,d,z,volta)
        alto = casa(q,w,l,n,ve,fundo=fundo,**estilo)
        tapa.cobre([q.ponto(s*w/2,-l/2,n*estilo.get('h',ANDAR)) for s in (-1,1)])
    for (nome,i),p in bairros.items():
        p.draw('%s • casas %d'%(nome,i),0,0,0)


# The lines of the streets follow the slope.

def curva(z, x0=1.4, de=-12.5, ate=13.5, passo=.25):
    """The contour of the hill at height z, from left to right."""
    d0 = min((abs(chao(x0,i/20.)-z),i/20.) for i in range(-120,160))[1]
    ramos = []
    for s in (-1,1):
        x, d, ramo_ = x0, d0, []
        for _ in range(120):
            gx, gd = (chao(x+.4,d)-chao(x-.4,d))/.8, (chao(x,d+.4)-chao(x,d-.4))/.8
            g = hypot(gx,gd)
            if g < .09:
                break
            x, d = x+s*passo*gd/g, d-s*passo*gx/g
            e = max(-.2,min(.2,(z-chao(x,d))/g))
            x, d = x+e*gx/g, d+e*gd/g
            if not de < x < ate or d > 20.:
                break
            ramo_.append((x,d))
        ramos.append(ramo_)
    return ramos[0][::-1]+[(x0,d0)]+ramos[1]


def por_sorte(k, v):
    """Draw one entry of a style: does this house have it, or for the washing on which floor."""
    if k in ('cunhal','sotao','comercio','mirante'):
        return sorte.random() < v
    if k == 'roupa':
        return sorte.choice((1,2,2)) if sorte.random() < v else 0
    return v


def fila(via, *, w=(.92,1.38), l=1.38, n=(2,3,3,4), salta=.12, recuo=.1, bairro='Alta', **estilo):
    """A row of houses whose middles stand on a line, wall to wall, with a stairway now and then."""
    tramos, x, d = [0.], [p[0] for p in via], [p[1] for p in via]
    for p,q in zip(via,via[1:]):
        tramos.append(tramos[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    s, corrida = sorte.uniform(.0,.3), 0
    while True:
        a = sorte.uniform(*w)
        if s+a > tramos[-1]:
            break
        p, q, m = [(float(np.interp(s+t*a,tramos,x)),float(np.interp(s+t*a,tramos,d))) for t in (.05,.95,.5)]
        volta = atan2(q[1]-p[1],q[0]-p[0])
        o, b = sorte.uniform(-recuo,recuo), l*sorte.uniform(.9,1.06)
        feito = lote(*ao_lado(*m,volta,o),volta,a,b,sorte.choice(n(m[0]) if callable(n) else n),bairro=bairro,folga=.02,
                     **{k: por_sorte(k,v) for k,v in estilo.items()})
        corrida = corrida+1 if feito else 0
        s += a+.03 if feito else .25
        if corrida > 3 and sorte.random() < salta*corrida/3.:
            s, corrida = s+sorte.uniform(.3,.6), 0


# --- Stonework -------------------------------------------------------------------------------------------------------

def arcada(f, u, y, z, w, h, W, H, prof, m, n=8, achata=1.):
    """A piece of wall W x H, its front at v = y, with an arched opening w x h right through it."""
    r, k = w/2, w/2*achata
    dentro_ = [(u-r,z)]+[(u-r*cos(pi*i/n),z+h-k+k*sin(pi*i/n)) for i in range(n+1)]+[(u+r,z)]
    fora = [(u-W/2,z),(u-W/2,z+h-k)]+[(u-W/2+W*i/n,z+H) for i in range(1,n)]+[(u+W/2,z+h-k),(u+W/2,z)]
    for i in range(n+2):
        lado = [dentro_[i],dentro_[i+1],fora[i+1]]+([(u-W/2,z+H)] if i == 1 else [(u+W/2,z+H)] if i == n else [])+[fora[i]]
        f.face([(a,y,b) for a,b in lado],m)
        f.face([(a,y+prof,b) for a,b in lado[::-1]],m)
        (a,b), (c,e) = dentro_[i:i+2]
        f.face([(a,y,b),(a,y+prof,b),(c,y+prof,e),(c,y,e)],m)


def coroa(q, w, l, z, passos_, m):
    """A stepped moulding round a block of w x l. passos_: (height, overhang)."""
    frieze(q,0,0,[(z+a,w+2*b,l+2*b) for a,b in passos_],m)


def balaustrada(f, w, y, z, h=.26, m='Cantaria', gap=.095, postes=True):
    """A stone balustrade in the plane v = y, its rail on small turned posts."""
    f.block(0,y,z+.02,w,.075,.04,m)
    f.block(0,y,z+h-.018,w,.085,.036,m)
    n = max(2,round(w/gap))
    for i in range(1,n):
        f.tube(((i/n-.5)*w,y,z+.04),((i/n-.5)*w,y,z+h-.036),.021,m,.015,4)
    if postes:
        for s in (-1,1):
            f.block(s*w/2,y,z+h/2+.01,.1,.1,h+.02,m)


def urna(q, u, v, z, k=1., m='Cantaria'):
    lathe(q,u,v,[(z+a*k,b*k) for a,b in ((0,.05),(.03,.05),(.05,.025),(.12,.07),(.17,.075),(.2,.04),(.23,.045),(.31,.0))],m,8)


def janela_alta(f, u, y, z, w, h, m, *, frontao=True, k=1., bordo='Cantaria', arco=False):
    """A tall window with a moulded frame, a sill and a pediment."""
    e = .05*k
    if arco:
        r = w/2
        f.face([(u-r-e,y-.012,z-e),(u+r+e,y-.012,z-e)]+[(u+(r+e)*cos(pi*i/8),y-.012,z+h-r+(r+e)*sin(pi*i/8)) for i in range(9)],bordo)
        f.face([(u-r,y-.02,z),(u+r,y-.02,z)]+[(u+r*cos(pi*i/8),y-.02,z+h-r+r*sin(pi*i/8)) for i in range(9)],m)
    else:
        for s in (-1,1):
            f.block(u+s*(w/2+e/2),y-.012,z+h/2,e,.05,h+2*e,bordo)
        f.block(u,y-.014,z+h+e/2,w,.046,e,bordo)
        quadro(f,u,y-.007,z,w,h,m)
    f.block(u,y-.03,z-e/2,w+3*e,.075,e,bordo)
    for a in (-.21,.19):
        quadro(f,u+a*w,y-.026,z,.016,h-(w*.12 if arco else 0.),'Caixilho')
    for a in (.3,.63):
        quadro(f,u,y-.028,z+a*h,w,.016,'Caixilho')
    if frontao:
        polygon(f,[(u-w/2-1.6*e,z+h+1.3*e),(u+w/2+1.6*e,z+h+1.3*e),(u,z+h+1.3*e+.3*w)],y-.05,.05,bordo)


def mostrador(f, y, z, r):
    """The face of a clock: a ring of stone, the lit dial, its hours and hands."""
    for a,o,m in ((1.24,.03,'Cantaria'),(1.,.036,'Mostrador')):
        f.face([(a*r*cos(tau*i/24),y-o,z+a*r*sin(tau*i/24)) for i in range(24)],m)
        if a > 1:
            f.add([(a*r*cos(tau*i/24),y-b,z+a*r*sin(tau*i/24)) for b in (o,0) for i in range(24)],[(i,i+24,(i+1)%24+24,(i+1)%24) for i in range(24)],m)
    for i in range(12):
        a, b = tau*i/12, .022*r/.27
        c, s = cos(a), sin(a)
        f.face([(p*c-t*s,y-.041,z+p*s+t*c) for p,t in ((.74*r,-b/2),(.92*r,-b/2),(.92*r,b/2),(.74*r,b/2))],'Ferro')
    for a,l,b in ((radians(118),.52,.036),(radians(24),.76,.026)):      # ten past eleven
        c, s, b = cos(a), sin(a), b*r/.27
        f.face([(p*c-t*s,y-.046,z+p*s+t*c) for p,t in ((-.12*r,-b/2),(l*r,-b/4),(l*r,b/4),(-.12*r,b/2))],'Ferro')


luz('Mostrador','f6efdc','ffe3ae',dict(dawn=.35,evening=.12,dusk=1.1,night=1.5),.5)
surface('Bronze antigo','7b6a43',.42,.6,texture=('4a5a4b',(6.,6.,6.),.004))


def sino(q, z, r):
    """A bell under its beam."""
    q.block(0,0,z+1.7*r,2.7*r,.09,.08,'Porta castanha')
    lathe(q,0,0,[(z,r),(z+.1*r,.96*r),(z+.55*r,.68*r),(z+1.15*r,.52*r),(z+1.4*r,.3*r),(z+1.62*r,.1*r)],'Bronze antigo',14)


# --- The university --------------------------------------------------------------------------------------------------
TORRE, VOLTA = (-.9,10.2), radians(-28.)                      # the west fronts look at us from the left, the sun is on them
ANCA, CLARA = 'Pedra Ançã', 'Pedra Ançã clara'


def torre(q):
    """The tower of the clock: a plain shaft, the belfry with its open arches, the dials above and a terrace with a balustrade on top."""
    coroa(q,1.52,1.52,0.,((-.6,.13),(.34,.13),(.38,.08),(.46,.06)),ANCA)
    q.block(0,0,2.02,1.46,1.46,3.3,CLARA)
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*.63,t*.63,2.02,.27,.27,3.28,'Cantaria')
    coroa(q,1.5,1.5,1.86,((0.,.01),(.03,.07),(.1,.09),(.14,.03)),'Cantaria')
    coroa(q,1.5,1.5,3.6,((-.12,.01),(-.04,.03),(0.,.1),(.07,.16),(.12,.17),(.16,.08)),'Cantaria')
    for _,f,w,y in lados(q,1.46,1.46):
        for z,h in ((.72,.4),(1.34,.2),(2.24,.44),(2.98,.24)):
            janela_alta(f,0,y-.004,z,.24 if h > .3 else .2,h,VIDROS[1],frontao=h > .3)
        quadro(f,0,y-.004,.56,.8,.06,'Cantaria')
    q.block(0,0,3.86,1.36,1.36,.2,CLARA)                      # the floor of the bells
    for _,f,w,y in lados(q,1.4,1.4):
        arcada(f,0,y,3.94,.66,1.,1.4,1.18,.2,CLARA,10)
        archivolt(f,0,y-.03,4.61,.33,.33,.065,.05,'Cantaria',10)
        f.block(0,y-.03,4.99,.12,.09,.16,'Cantaria')
        for s in (-1,1):
            for a in (.44,.6):
                f.block(s*a,y-.025,4.5,.095,.06,1.06,'Cantaria')
                f.block(s*a,y-.032,5.0,.125,.08,.05,'Cantaria')
            f.block(s*.355,y+.08,4.6,.07,.24,.04,'Cantaria')
        balaustrada(f,.62,y+.08,3.96,.2,gap=.1,postes=False)
        sino(Eixos(f,0,y+.36),4.28,.21)
    q.block(0,0,4.5,.3,.3,1.1,'Sombra')
    q.block(0,0,5.145,1.4,1.4,.05,CLARA)
    coroa(q,1.4,1.4,5.17,((-.05,.01),(0.,.06),(.05,.15),(.1,.17),(.13,.06)),'Cantaria')
    q.block(0,0,5.68,1.1,1.1,.84,CLARA)                       # the clocks
    for _,f,w,y in lados(q,1.1,1.1):
        mostrador(f,y-.02,5.7,.27)
        for s in (-1,1):
            f.block(s*.48,y-.02,5.68,.12,.06,.8,'Cantaria')
            polygon(f,[(s*.55,5.32),(s*.78,5.32),(s*.72,5.46),(s*.62,5.52),(s*.6,5.72),(s*.55,5.8)][::s],y+.03,.09,'Cantaria')
        f.add([(.42*cos(pi*i/10),y-.05+t,6.04+.17*sin(pi*i/10)) for t in (0.,.1) for i in range(11)],[tuple(range(11)),tuple(range(21,10,-1))]+[(i,i+11,i+12,i+1) for i in range(10)],'Cantaria')
    for s in (-1,1):
        for t in (-1,1):
            urna(q,s*.72,t*.72,5.29,.95)
    coroa(q,1.1,1.1,6.12,((-.05,.01),(0.,.04),(.04,.12),(.09,.14),(.12,.06)),'Cantaria')
    q.block(0,0,6.25,1.16,1.16,.05,CLARA)
    for _,f,w,y in lados(q,1.2,1.2):
        balaustrada(f,1.14,y+.02,6.26,.24,gap=.088)
        f.block(0,y+.02,6.4,.13,.1,.27,'Cantaria')
    for s in (-1,1):
        for t in (-1,1):
            urna(q,s*.58,t*.58,6.52,.9)


def ala(q, w, l, H, vaos, *, m='Cal alva', fundo=.8, telha='Telha', filas=((.22,.3),(.98,.42)), alto=.42, cunhal='Cantaria', frontao=(False,True), lw=.2, so=(0,1,3), telhas=True, cimalha=.1):
    """A wing of the palace: rows of windows (sill, height), cornerstones, a cornice and a hipped roof."""
    q.block(0,0,(H-fundo)/2,w,l,H+fundo,m)
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*(w/2-.06),t*(l/2-.06),(H-fundo)/2-.02,.16,.16,H+fundo-.04,cunhal)
    coroa(q,w,l,H,((-.09,.005),(-.05,.03),(0.,cimalha*.6),(.05,cimalha)),'Cantaria')
    for k,f,span,y in lados(q,w,l):
        if k in so:
            n = vaos if k in (0,2) else max(1,round(vaos*l/w))
            f.block(0,y-.012,(.16-fundo)/2,span+.02,.05,.16+fundo,'Pedra do cais')
            for (z,h),fr in zip(filas,frontao):
                for j in range(n):
                    u = ((j+.5)/n-.5)*(span-.2)
                    janela_alta(f,u,y,z,lw,h,vidro(sorte,sorte.random() < .4),frontao=fr,k=.8)
    if telhas:
        telhado(q,w,l,H+.05,alto,telha,.12)


def capela(q, w=2.6, l=1.5, H=1.72):
    """The chapel of São Miguel: buttresses with pinnacles and tall windows between them."""
    q.block(0,0,(H-.9)/2,w,l,H+.9,'Cal alva')
    coroa(q,w,l,H,((-.08,.005),(-.03,.05),(.03,.09)),'Cantaria')
    f, y = q, -l/2
    for i in range(4):
        u = (i/3-.5)*(w-.16)
        q.block(u,y-.09,.36,.15,.2,2.5,ANCA)
        rings(q,[[(u-.075,y-.19,1.61),(u+.075,y-.19,1.61),(u+.075,y,1.61),(u-.075,y,1.61)],[(u-.075,y-.03,1.8),(u+.075,y-.03,1.8),(u+.075,y,1.8),(u-.075,y,1.8)]],ANCA)
        lathe(q,u,y-.1,[(1.62,.05),(1.78,.045),(1.8,.065),(2.02,.0)],'Cantaria',6)
    for i in range(3):
        janela_alta(f,((i+.5)/3-.5)*(w-.16),y,.42,.26,.86,VIDROS[(3,5,3)[i]],arco=True,frontao=False)
    duas_aguas(q,w,l,H+.04,.42,'Telha velha','Cal alva',.12)
    g = Eixos(q,w/2-.3,0,H+.3)                                # a small bell-cote
    arcada(g,0,-.06,0.,.17,.3,.34,.42,.12,ANCA,6)
    polygon(g,[(-.2,.42),(.2,.42),(0.,.58)],-.07,.14,'Cantaria')


def biblioteca(q, w=4., l=2.15, H=2.42, fundo=2.4):
    """The library: giant pilasters, two tiers of windows, a heavy cornice, and the old prison in the high base below."""
    q.block(0,0,(H-fundo)/2,w,l,H+fundo,CLARA)
    coroa(q,w,l,-.02,((-.07,.05),(0.,.09),(.05,.03)),'Cantaria')
    coroa(q,w,l,H,((-.3,.005),(-.27,.045),(-.22,.03),(-.05,.035),(0.,.1),(.06,.2),(.11,.21),(.14,.1)),'Cantaria')
    for k,f,span,y in lados(q,w,l):
        n = 6 if k in (0,2) else 3
        for j in range(n+1):
            u = (j/n-.5)*(span-.2)
            f.block(u,y-.03,1.07,.17,.1,2.1,ANCA)
            f.block(u,y-.04,.08,.22,.13,.16,'Cantaria')
            f.block(u,y-.045,2.1,.23,.14,.07,'Cantaria')
            f.block(u,y-.04,-1.2,.24,.16,2.24,'Pedra do cais')
        for j in range(n):
            u = ((j+.5)/n-.5)*(span-.2)
            janela_alta(f,u,y,.24,.25,.56,VIDROS[(1,3,1,4,3,1)[j]],frontao=True)
            janela_alta(f,u,y,1.24,.25,.66,VIDROS[(3,4,3,5,4,3)[j]],arco=True,frontao=False)
            janela(f,u,y,-.62,.13,.2,VIDROS[1])
            if j % 2:
                janela(f,u,y,-1.3,.13,.16,VIDROS[1])
    telhado(q,w,l,H+.14,.62,'Telha',.16)
    for u in (-1.3,1.3):
        urna(q,u,0,H+.74,.8)


def via_latina(f, span, y):
    """The colonnade of the palace on the courtyard, with its pediment in the middle."""
    n = 13
    f.block(0,y-.22,.16,span,.5,.32,ANCA)
    for i in range(n):
        u = (i/(n-1)-.5)*(span-.2)
        if abs(u) > .6:
            f.vertical(u,y-.36,.32,1.12,.045,'Cantaria',.038,8)
            f.block(u,y-.36,1.14,.12,.12,.05,'Cantaria')
    f.block(0,y-.22,1.22,span,.42,.12,'Cantaria')
    quadro(f,0,y-.004,.34,span-.1,.78,'Sombra')
    f.block(0,y-.3,1.05,1.24,.5,1.5,CLARA)
    for s in (-1,0,1):
        arcada(f,s*.38,y-.58,.3,.24,.62,.38,.86,.06,CLARA,6)
        quadro(f,s*.38,y-.556,.3,.24,.6,'Sombra')
    for s in (-1.5,-.5,.5,1.5):
        f.block(s*.4,y-.58,1.02,.07,.08,1.4,'Cantaria')
    polygon(f,[(-.72,1.8),(.72,1.8),(0.,2.22)],y-.64,.6,'Cantaria')
    urna(f,0,y-.34,2.2,.8)


def universidade():
    p = city_parts()
    q = Eixos(p,*TORRE,ALTA,VOLTA,.94)
    torre(q)
    capela(Eixos(q,2.18,.9))
    biblioteca(Eixos(q,5.75,1.2))
    ala(Eixos(q,-2.95,1.),4.1,1.9,1.95,9,telha='Telha velha',fundo=1.6)                                       # the Gerais, the old halls of the law school
    g = Eixos(q,-.7,5.4)                                                                                       # the royal palace, north of the courtyard
    ala(g,1.9,8.2,2.6,2,filas=((.3,.4),(1.5,.5)),so=(0,1),alto=.5)
    for k,f,span,y in lados(g,1.9,8.2):
        if k == 1:
            via_latina(f,span-.4,y)
    ala(Eixos(q,3.8,9.),7.6,1.7,2.35,15,telha='Telha nova',filas=((.3,.36),(1.32,.5)),so=(0,1))               # the east wing
    q.block(4.9,4.9,-.42,6.2,7.4,.84,'Pedra do cais')                                                          # the courtyard
    for a,b,c,t in ((8.,5.6,5.6,pi/2),):
        balaustrada(Eixos(q,a,b,0.,t),c,0.,0.)
    q.block(6.6,5.6,.12,.7,.7,.24,'Cantaria')                                                                  # the king on his pedestal
    q.block(6.6,5.6,.55,.42,.42,.7,ANCA)
    lathe(q,6.6,5.6,[(.9,.17),(1.15,.13),(1.5,.15),(1.62,.06),(1.66,.07),(1.78,.065),(1.84,.09),(1.88,.03)],CLARA,9)
    p.draw('Paço das Escolas',0,0,0)
    return q


group('02  •  Universidade')
ESCOLAS = universidade()
for u,v,w,l in ((0.,0.,1.8,1.8),(2.2,.9,2.9,1.9),(5.75,1.2,4.5,2.7),(-2.95,1.,4.4,2.2),(-.7,5.4,2.2,8.6),(3.8,9.,8.,2.),(4.4,5.,7.6,6.4)):
    x, d, _ = ESCOLAS.ponto(u,v)
    livre.reserve(x,d,.94*w,.94*l,VOLTA,fixed=True)


# --- Ground ----------------------------------------------------------------------------------------------------------

def ate_linha(X, D, pontos):
    """Distance from a chain of stretches, and the position along it."""
    perto, onde, soma = np.full(np.shape(X),1e9), np.zeros(np.shape(X)), 0.
    for a,b in zip(pontos,pontos[1:]):
        u, v = b[0]-a[0], b[1]-a[1]
        l = hypot(u,v)
        t = np.clip(((X-a[0])*u+(D-a[1])*v)/(l*l),0.,1.)
        q = np.hypot(X-a[0]-t*u,D-a[1]-t*v)
        onde = np.where(q < perto,soma+t*l,onde)
        perto, soma = np.minimum(perto,q), soma+l
    return perto, onde


def campo(g, nome):
    node = g.node('Attribute')
    node.attribute_name = nome
    return node.outputs['Fac']


def relvado(nome, tons, campos, bump=.03):
    """Grass in patches. campos paint attributes of the mesh over it."""
    g = bd._Graph(surface(nome,tons[0],.92,texture=(tons[1],(1.4,1.4,1.4),bump)))
    base = g.bs.inputs['Base Color']
    cor = g.blend(mancha(g,(.42,.42,.42),.44,.66,.75),base.links[0].from_socket,color(tons[2]))
    cor = g.blend(mancha(g,(5.,5.,5.),.55,.74,.4),cor,color(tons[3]))
    for campo_,tom in campos:
        chao_ = g.blend(mancha(g,(3.1,3.1,3.1),.42,.62,.6),color(tom),color(bd._shade(tom,.84)))
        chao_ = g.blend(mancha(g,(11.,11.,11.),.5,.6,.35),chao_,color(bd._shade(tom,.72)))
        cor = g.blend(campo(g,campo_),cor,chao_)
    g.set(base,cor)
    return nome


PONTE = (6.7,-27.6), (.9,-6.6)                                # the road bridge, from the near bank to the Portagem
SUL = linha([PONTE[0],(8.1,-32.5),(9.6,-38.),(11.4,-44.5),(13.6,-52.),(16.4,-61.),(19.,-69.)],.5)       # its road on our side
LARGO = .92                                                   # half the carriageway


def altura_estrada(s):
    """Height of the road on the near bank, s metres from the bridge."""
    return .98-.62*suave(np.asarray(s)/15.)


def margem_sul(x, d):
    """The park on the near bank: a grassy shore, a level lawn, and the bank of the road that leaves the bridge."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    t = praia(x)-d
    z = AGUA-.5+.98*suave((t+1.3)/3.)+.2*suave((t-2.)/14.)+.05*(ruido(.3*x,.3*d,5)-.5)*suave((t-1.)/3.)
    q, s = ate_linha(x,d,SUL)
    k = suave((3.4-q)/1.9)*suave((t+.4)/.8)
    return z*(1.-k)+k*(altura_estrada(s)-.03)


relva = Malha((-34.,-74.),(36.,20.),.3,margem_sul)
VIA, _soma = [], 0.
for p,q in zip([SUL[0]]+SUL,SUL):
    _soma += hypot(q[0]-p[0],q[1]-p[1])
    VIA.append((*q,float(altura_estrada(_soma))))


def fita(nome, via, de, ate, m, z=None, sobe=0., n=1):
    """A ribbon along a line, between two distances to the left of its middle, n strips wide."""
    vs = []
    for i,p in enumerate(via):
        a, b = via[max(0,i-1)], via[min(len(via)-1,i+1)]
        t = atan2(b[1]-a[1],b[0]-a[0])
        for k in range(n+1):
            x, d = ao_lado(p[0],p[1],t,de+(ate-de)*k/n)
            vs.append(xyz(x,d,(p[2] if z is None else z(x,d))+sobe))
    return mesh(nome,vs,[(j,j+n+1,j+n+2,j+1) for i in range(len(via)-1) for j in range(i*(n+1),i*(n+1)+n)],m,True)


group('03  •  Colina e margens')
relvado('Encosta',('87965a','5f7443','a3a164','4f6a3e'),(('Rua','c3b59d'),('Terra','a8906b')))
relvado('Relva do parque',('759445','54773a','90a653','4c7036'),(('Terra','a08c62'),('Lodo','6d6a4c')))
_x, _t = np.linspace(-36.,36.,241)[:,None], np.concatenate(([0.,.004],np.linspace(.09,1.,96)**1.35))[None]
X = np.broadcast_to(_x,(241,98))
D = margem(_x)+.08+_t*(27.-margem(_x))
CONTORNOS = [curva(z) for z in (.95,1.8,2.7,3.6,4.45,5.25)]
_rua = np.minimum.reduce([ate_linha(X,D,[ao_lado(*p[:2],0.,-1.) for p in c[::3]])[0] for c in CONTORNOS])
_z = np.where(D < margem(X)+.05,CAIS,relevo(X,D))-.02-.3*suave((D-margem(X)-np.where(X < 0,15.5,11.5))/2.)*suave((np.abs(X)-9.5)/2.)*suave((3.4-relevo(X,D))/.4)-.4*suave((D-22.)/3.)
manto('Castle hill',X,D,_z,'Encosta',
      Rua=np.maximum(suave(1.7-1.6*_rua),suave((1.1-relevo(X,D))/.4)),Terra=suave(1.6*ruido(.5*X,.5*D,31)-.55))
_t = np.concatenate((np.linspace(-1.6,3.,24),3.+np.linspace(.03,1.,62)**1.3*44.))[None]
X = np.broadcast_to(np.linspace(-34.,38.,181)[:,None],(181,86))
D = praia(X)-_t
Z = margem_sul(X,D)
manto('Bank',X,D,Z,'Relva do parque',Terra=.6*suave(1.7*ruido(.35*X,.35*D,77)-.75),Lodo=np.exp(-((Z-AGUA)/.16)**2))


# --- The river -------------------------------------------------------------------------------------------------------
PLOVI = []                                                    # what is under way: x, d, heading, length, share of the beam, strength of its wake


def agua_do_rio():
    """Still green water, darker in the middle, with silky lanes, a pale edge and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    material('Fjord').node_tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,v in (('Roughness',.1),('Metallic',.28),('Specular IOR Level',.45)):
        g.bs.inputs[slot].default_value = v
    base = g.bs.inputs['Base Color']
    ramp = base.links[0].from_node.color_ramp.elements
    ramp[0].color, ramp[1].color = color('26563f'), color('4a7b59')
    cor = base.links[0].from_socket
    for nome,tom in (('Fundo','1c4637'),('Baixio','86995f'),('Brisa','94b8a2')):
        cor = g.blend(campo(g,nome),cor,color(tom))
    cor = g.blend(g.math('MULTIPLY',campo(g,'Espuma'),mancha(g,(7.,7.,1.),.3,.55)),cor,color('eef6f2'))
    g.set(base,cor)
    brilho = None
    for nome,horas in (('Poente',dict(evening=1.1,dusk=.18)),('Nascente',dict(dawn=.8))):
        parte = g.math('MULTIPLY',campo(g,nome),g.daily({p: horas.get(p,0.) for p in ('dawn','day','evening','dusk','night')}))
        brilho = parte if brilho is None else g.math('ADD',brilho,parte)
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',brilho,mancha(g,(1.5,5.2,1.),.52,.69)))
    g.bs.inputs['Emission Color'].default_value = color('ffcb8e')


def mondego():
    agua_do_rio()
    n, m = 229, 84
    X = np.broadcast_to(np.linspace(-34.,38.,n)[:,None],(n,m))
    cima, baixo = margem(X)+.12, praia(X)-1.1
    T = np.broadcast_to(np.linspace(0.,1.,m)[None],(n,m))
    D = cima+T*(baixo-cima)
    beira = np.minimum(cima-D,D-baixo-.6)
    vivo = suave(beira/3.)
    Z = (.3+.5*vivo)*(.012*np.sin(.7*X+2.9*D+.8*np.sin(.55*X+.4*D))+.008*np.cos(1.1*X-4.3*D+.6*np.cos(1.2*X-.7*D)))
    espuma = np.zeros(X.shape)
    for x,d,a,l,b,forca in PLOVI:
        s, v = (X-x)*cos(a)+(D-d)*sin(a), np.abs((D-d)*cos(a)-(X-x)*sin(a))
        atras, q = np.maximum(0.,-s-.35*l), .46*l-s
        braco = np.exp(-((v-.04*l-.27*q)/(.06+.05*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.2*l))*(q > 0.)*(v > .5*b*l)
        esteira = np.exp(-(v/(.05+.6*b*l+.05*atras))**2)*np.exp(-atras/(1.7*l+.6))*(s < -.4*l)
        espuma = np.maximum(espuma,forca*np.maximum(.8*braco,esteira))
        Z = Z+.025*forca*braco
    nuvem = np.clip(.5+.7*ruido(.17*X,.2*D,41),0.,1.)
    sede = np.clip(.5+.5*np.sin(.55*D+.8*np.sin(.13*X+.4)+.08*X),0.,1.)*np.clip(.5+.5*np.cos(.27*D-.21*X+.8),0.,1.)
    U = X*np.vectorize(lambda d: lente.scale(d,AGUA))(D)
    sol = {nome: np.exp(-((U-u)/(.55+.075*np.maximum(0.,cima-D)))**2)*suave(beira/2.) for nome,u in (('Poente',sunset),('Nascente',sunrise))}
    manto('Mondego',X[:,::-1],D[:,::-1],(AGUA+Z)[:,::-1],'Fjord',Espuma=espuma[:,::-1],Fundo=(.75*suave((beira-2.)/5.)*suave(2.2*nuvem-.5))[:,::-1],
          Baixio=(.75*np.exp(-np.maximum(0.,D-praia(X)+.2)/(.7+1.3*nuvem)))[:,::-1],Brisa=(.5*sede**1.6*vivo)[:,::-1],**{k: v[:,::-1] for k,v in sol.items()})


def cais():
    """The quay wall of the far bank, its coping, a railing and stairs down to the water."""
    p, borda = city_parts(), [(x,float(margem(x))) for x in np.arange(-36.,36.01,.75)]
    for a,b in zip(borda,borda[1:]):
        l, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
        f = Eixos(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,t)
        f.block(0,.12,-.34,l,.26,1.34,'Pedra do cais')
        quadro(f,0,-.016,-1.,l,.52,'Pedra molhada')
        f.block(0,.1,CAIS+.03,l,.34,.06,'Cantaria')
    p.draw('Cais do Mondego',0,0,0)
    g = city_parts()
    for x,d,t in passos(borda,.74):
        f = Eixos(g,x,d+.06,CAIS+.06,t)
        f.block(0,0,.13,.03,.03,.26,'Ferro')
        for z in (.12,.25):
            f.block(0,0,z,.74,.018,.018,'Ferro')
    g.draw('Guarda do cais',0,0,0)


# --- The other old landmarks -----------------------------------------------------------------------------------------

def ameias(q, w, l, z, m, passo=.19, so=(0,1,2,3)):
    """Pointed battlements along the top of a block."""
    for k,f,span,y in lados(q,w,l):
        if k in so:
            n = max(2,round(span/passo))
            for i in range(n):
                u = ((i+.5)/n-.5)*span
                f.block(u,y+.045,z+.055,.56*span/n,.088,.11,m)
                rings(f,[[(u-a,y+.001,b),(u+a,y+.001,b),(u+a,y+.089,b),(u-a,y+.089,b)] for a,b in ((.28*span/n,z+.11),(.03*span/n,z+.165))],m)


def portal(f, u, y, z, w, h, m='Pedra dourada', n=4, fundo='Porta castanha', passo=.045):
    """A deep Romanesque doorway: arches within arches."""
    for i in range(n):
        a = w+2*passo*(n-1-i)
        archivolt(f,u,y-.008*(n-i),z+h-w/2,a/2,a/2,passo,.06,m,10)
        for s in (-1,1):
            f.block(u+s*(a/2+passo/2),y-.008*(n-i)+.03,z+(h-w/2)/2,passo,.06,h-w/2,m)
    r = w/2
    f.face([(u-r,y-.004,z),(u+r,y-.004,z)]+[(u+r*cos(pi*i/10),y-.004,z+h-r+r*sin(pi*i/10)) for i in range(11)],fundo)


def se_velha(q, w=2.15, l=3.3, H=1.5):
    """The old cathedral of the twelfth century: a small fortress of golden stone."""
    m = 'Pedra dourada'
    q.block(0,0,(H-1.4)/2,w,l,H+1.4,m)
    ameias(q,w,l,H,m)
    duas_aguas(Eixos(q,0,.1,0,pi/2),l-.4,w-.34,H-.04,.16,'Telha velha',None,0.,False)
    for s in (-1,1):
        q.block(s*(w/2-.1),-l/2-.03,(H-1.2)/2,.32,.24,H+1.2,m)
        ameias(Eixos(q,s*(w/2-.1),-l/2-.03),.32,.24,H+.001,m,.13,(0,1,3))
        q.vertical(s*(w/2-.1),-l/2-.16,-.6,H-.1,.045,m,n=7)
        for z in (.42,.95):
            janela_alta(q,s*.62,-l/2,z,.07,.24,'Sombra',arco=True,frontao=False,k=.6,bordo=m)
    q.block(0,-l/2-.2,(1.3-1.2)/2,.98,.44,1.3+1.2,m)           # the body of the doorway
    ameias(Eixos(q,0,-l/2-.2),.98,.44,1.3,m,.17,(0,1,3))
    portal(q,0,-l/2-.42,0.,.3,.56,n=5)
    portal(q,0,-l/2-.42,.7,.2,.42,n=3,fundo=VIDROS[4],passo=.04)
    f = Eixos(q,0,0,0,-pi/2)                                   # the white Renaissance door in the north wall
    f.block(.55,-w/2-.05,.5,.62,.13,1.3,CLARA)
    portal(f,.55,-w/2-.115,-.12,.2,.46,CLARA,3)
    archivolt(f,.55,-w/2-.14,.72,.17,.2,.05,.06,'Cantaria',8)
    quadro(f,.55,-w/2-.118,.52,.24,.24,'Sombra')
    for u in (-.9,-.35,1.2):
        janela_alta(f,u,-w/2,.8,.08,.3,'Sombra',arco=True,frontao=False,k=.6,bordo=m)
    q.block(0,.75,H+.22,.72,.72,.5,m)                          # the squat tower over the crossing
    for _,f,span,y in lados(Eixos(q,0,.75),.72,.72):
        janela_alta(f,0,y,H+.12,.15,.2,VIDROS[3],arco=True,frontao=False,k=.6,bordo='Cantaria')
    coroa(Eixos(q,0,.75),.72,.72,H+.47,((-.03,.01),(.02,.05),(.05,.05)),'Cantaria')
    lathe(q,0,.75,[(H+.52,.36),(H+.62,.31),(H+.72,.2),(H+.78,.06),(H+.86,.05),(H+.94,0.)],'Telha rosada',8,pi/8)


def santa_cruz(q, w=2.6, l=4.2):
    """Santa Cruz: a pale front with two short towers and pinnacles, crowded with statues round the door."""
    m = CLARA
    q.block(0,.35,.95,w-.5,l-.7,2.5,'Cal alva')
    duas_aguas(Eixos(q,0,.35,0,pi/2),l-.7,w-.5,2.2,.4,'Telha',"Cal alva")
    q.block(0,-l/2+.3,.85,1.4,.5,2.7,m)
    coroa(Eixos(q,0,-l/2+.3),1.4,.5,2.2,((-.06,.0),(0.,.06),(.05,.07)),'Cantaria')
    for s in (-1,1):
        t = Eixos(q,s*(w/2-.32),-l/2+.3)
        t.block(0,0,.78,.66,.66,2.7,m)
        for a in (-1,1):
            for b in (-1,1):
                t.block(a*.3,b*.3,.85,.13,.13,2.86,ANCA)
                lathe(t,a*.3,b*.3,[(2.27,.07),(2.31,.075),(2.36,.045),(2.62,0.)],'Cantaria',6)
        for z in (.72,1.44,2.1):
            coroa(t,.66,.66,z,((0.,.02),(.03,.05),(.07,.02)),'Cantaria')
        for _,f,span,y in lados(t,.66,.66):
            janela_alta(f,0,y,1.62,.17,.36,'Sombra',arco=True,frontao=False,k=.7)
            janela_alta(f,0,y,.94,.12,.28,VIDROS[1],arco=True,frontao=False,k=.7)
        coroa(t,.66,.66,2.17,((-.03,.01),(.02,.07),(.07,.07),(.09,.03)),'Cantaria')
        rings(t,[[(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z)] for a,z in ((.27,2.24),(.16,2.58),(.02,2.95))],ANCA)
        lathe(t,0,0,[(2.9,.03),(2.97,.05),(3.04,0.)],'Cantaria',6)
    f, y = q, -l/2+.05
    portal(f,0,y-.05,-.05,.42,.86,m,5,passo=.055)
    for s in (-1,1):
        for a,h in ((.4,1.36),(.57,1.2)):
            f.block(s*a,y-.06,h/2,.09,.14,h,ANCA)
            lathe(f,s*a,y-.06,[(h,.05),(h+.1,.045),(h+.28,0.)],'Cantaria',6)
            lathe(f,s*a,y-.15,[(.5,.03),(.62,.035),(.72,.02),(.77,.028),(.8,0.)],m,6)
    for u in (-.22,0.,.22):
        lathe(f,u,y-.08,[(.99,.034),(1.13,.04),(1.24,.022),(1.29,.032),(1.33,0.)],m,6)
    f.block(0,y-.06,.965,.72,.13,.04,'Cantaria')
    janela_alta(f,0,y-.004,1.42,.36,.62,VIDROS[3],arco=True,frontao=False)
    for u in (-.45,0.,.45):
        lathe(f,u,-l/2+.3,[(2.25,.05),(2.34,.045),(2.62 if u else 2.8,0.)],'Cantaria',6)


def se_nova(q, w=3., l=4.4):
    """The new cathedral, once the church of the Jesuits: a broad front in two storeys with a curved gable, its towers behind."""
    m = CLARA
    q.block(0,.3,.8,w-.6,l-.6,2.6,'Cal alva')
    telhado(Eixos(q,0,.3),w-.6,l-.6,2.12,.4,'Telha')
    q.block(0,-l/2+.2,.7,w,.42,2.4,m)
    coroa(Eixos(q,0,-l/2+.2),w,.42,1.9,((-.08,.01),(0.,.09),(.05,.1)),'Cantaria')
    y = -l/2-.01
    for i,u in enumerate((-1.4,-.92,-.44,.44,.92,1.4)):
        q.block(u,y-.03,.9,.13,.08,1.94,ANCA)
        lathe(q,u,-l/2+.2,[(1.95,.07),(2.05,.05),(2.4,0.)],'Cantaria',4,pi/4)
    q.block(0,-l/2+.2,2.25,1.5,.34,.62,m)
    polygon(q,[(-.75,2.56),(.75,2.56),(.5,2.72),(.36,2.95),(0.,3.08),(-.36,2.95),(-.5,2.72)],-l/2+.04,.3,m)
    janela_alta(q,0,-l/2+.03,2.06,.3,.42,VIDROS[3],arco=True,frontao=False)
    for u in (-1.16,-.68,.68,1.16):
        porta(Eixos(q,u,0,.0),0,y,.24,.62,'Porta castanha') if abs(u) < .9 else None
        janela_alta(q,u,y,1.05,.2,.44,VIDROS[1])
    porta(q,0,y,.36,.86,'Porta castanha',arco=True)
    janela_alta(q,0,y,1.12,.3,.52,VIDROS[4])
    for s in (-1,1):
        t = Eixos(q,s*(w/2-.3),l/2-.9)
        t.block(0,0,1.6,.6,.6,3.2,m)
        coroa(t,.6,.6,2.5,((0.,.02),(.03,.06),(.07,.02)),'Cantaria')
        for _,f,span,y_ in lados(t,.6,.6):
            janela_alta(f,0,y_,2.66,.2,.4,'Sombra',arco=True,frontao=False,k=.7)
        coroa(t,.6,.6,3.2,((-.03,.01),(.02,.07),(.07,.07)),'Cantaria')
        rings(t,[[(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z)] for a,z in ((.3,3.27),(.24,3.44),(.1,3.56),(.02,3.82))],'Telha rosada')


def machado_de_castro(q, w=3.2, l=1.1):
    """The double loggia of the old bishop's palace, on its high Roman vaults."""
    q.block(0,l/2-.17,-.05,w-.06,.4,2.8,'Cal alva')
    q.block(0,0,-.55,w,l,1.1,ANCA)
    n = 9
    for i in range(n):
        u = ((i+.5)/n-.5)*w
        for z,h in ((.0,.62),(.72,.5)):
            arcada(q,u,-l/2,z+.0,w/n-.075,h,w/n,.68 if z == 0. else .6,.09,CLARA,7)
        arcada(q,u,-l/2-.03,-1.05,.2,.5,w/n,.86,.05,ANCA,6)
        quadro(q,u,-l/2-.008,-1.05,.24,.55,'Sombra')
    for z in (-.02,.7,1.33):
        q.block(0,-l/2+.04,z,w+.06,.2,.05,'Cantaria')
    for f_z in (0.,.72):
        balaustrada(q,w,-l/2+.04,f_z,.17,gap=.1,postes=False)
    q.block(0,0,.69,w-.02,l-.04,.03,'Cantaria')
    telhado(q,w,l,1.38,.3,'Telha velha',.1)


def almedina(q):
    """The gate tower of the old wall, with its pointed passage."""
    q.block(0,.1,.72,1.1,.9,2.6,'Pedra dourada')
    ameias(Eixos(q,0,.1),1.1,.9,2.02,'Pedra dourada',.2)
    portal(q,0,-.352,0.,.34,.72,n=3,fundo='Sombra')
    for u,z in ((-.28,1.1),(.28,1.1),(0.,1.5)):
        janela_alta(q,u,-.35,z,.11,.26,VIDROS[4],arco=True,frontao=False,k=.7)


def astoria(q, w=1.7, l=2.1, n=5):
    """The wedge-shaped hotel of the twenties at the bridgehead: rounded bays and a dome on the corner."""
    m, H = 'Cal creme', n*ANDAR+.12
    planta = [(-w/2,l/2),(-w/2,-l/2+.5),(-.36,-l/2+.02),(.36,-l/2+.02),(w/2,-l/2+.5),(w/2,l/2)]
    rings(q,[[(u,v,z) for u,v in planta] for z in (-.6,H)],m)
    for z in (.62,H-.12,H):
        rings(q,[[(u*a,v*a,z+b) for u,v in planta] for a,b in ((1.,-.03),(1.06,.0),(1.07,.04),(1.,.06))],'Cantaria')
    for (a,b),(c,d) in zip(planta,planta[1:]):
        span, f = hypot(c-a,d-b), Eixos(q,(a+c)/2,(b+d)/2,0.,atan2(d-b,c-a))
        k = max(1,round(span/.36))
        for i in range(n):
            for j in range(k):
                u = ((j+.5)/k-.5)*(span-.06)
                if i == 0:
                    porta(f,u,0.,.24,.46,vidro(sorte,True),arco=True)
                else:
                    janela(f,u,0.,i*ANDAR+.12,.17,.3,vidro(sorte))
                    if (i == 1 or i == 3) and span > .5:
                        varanda(f,u,0.,i*ANDAR+.12,.29)
    rings(q,[[(u*a,v*a,z) for u,v in planta] for a,z in ((1.04,H+.05),(.86,H+.34),(.5,H+.4))],'Telha')
    c = Eixos(q,0,-l/2+.42,H)
    lathe(c,0,0,[(-.1,.42),(.42,.42),(.44,.48),(.5,.48)],m,12)
    for i in range(12):
        f = Eixos(c,0,0,0,tau*(i+.5)/12)
        janela(f,0,-.42*cos(pi/12),.06,.12,.26,VIDROS[3],liv=0)
    lathe(c,0,0,[(.5,.42),(.62,.4),(.76,.31),(.86,.17),(.9,.07),(1.02,.06),(1.08,.02),(1.26,0.)],'zinc',12)


def monumento(nome, fn, x, d, volta, z=None, sobe=0., **opcoes):
    p = city_parts()
    fn(Eixos(p,x,d,(chao(x,d) if z is None else z)+sobe,volta),**opcoes)
    p.draw(nome,0,0,0)


def arcos_do_jardim(q, n=11, w=.62, h=1.3):
    """The aqueduct by the botanical garden."""
    for i in range(n):
        u = (i-(n-1)/2)*w
        arcada(q,u,-.13,-2.2,w-.17,h+1.98,w,h+2.42,.26,ANCA,8)
        archivolt(q,u,-.15,h-.22-(w-.17)/2,(w-.17)/2,(w-.17)/2,.05,.04,'Cantaria',8)
    q.block(0,0,h+.25,n*w+.1,.34,.07,'Cantaria')
    lathe(q,0,0,[(h+.28,.13),(h+.5,.13),(h+.53,.17),(h+.68,.0)],'Cantaria',4,pi/4)


group('04  •  Monumentos')
SE_VELHA, S_CRUZ = (-4.5,3.7,radians(-14.)), (-7.75,6.3,radians(6.))
monumento('Sé Velha',se_velha,*SE_VELHA,z=2.75)
monumento('Santa Cruz',santa_cruz,*S_CRUZ,z=.92)
monumento('Sé Nova',se_nova,-4.9,17.2,radians(6.),z=5.6)
monumento('Museu Machado de Castro',machado_de_castro,-5.3,9.5,radians(16.),z=5.45)
monumento('Torre de Almedina',almedina,-3.1,-1.1,radians(12.),z=1.25)
monumento('Arcos do Jardim',arcos_do_jardim,10.9,12.7,radians(-13.),z=5.5)
monumento('Hotel na Portagem',astoria,-1.75,-4.55,radians(24.),z=.42)
for x,d,w,l,t in ((*SE_VELHA[:2],2.5,4.4,SE_VELHA[2]),(-5.05,1.15,2.5,1.4,SE_VELHA[2]),(*S_CRUZ[:2],2.8,4.6,S_CRUZ[2]),(-7.4,1.9,3.2,4.4,S_CRUZ[2]),(-4.9,17.2,3.4,4.8,.1),(-5.3,9.5,3.4,1.5,.28),(-3.1,-1.,1.3,1.2,.2),(-1.75,-4.55,1.9,2.3,.42),(.6,-5.3,3.,1.9,.1),(10.9,12.7,7.4,.9,radians(-13.)),(10.45,10.9,6.4,2.6,radians(-13.))):
    livre.reserve(x,d,w,l,t,fixed=True)


# --- The bridges -----------------------------------------------------------------------------------------------------
LUZES = []                                                    # position and power of the real lamps


def candeeiro(q, u, v, z, h=.62, braco=0., watts=0.):
    """A street lamp, on a bracket if braco is given."""
    q.vertical(u,v,z,z+h,.016,'Ferro',.01,6)
    q.block(u,v,z+.03,.055,.055,.07,'Ferro')
    a = u+braco
    if braco:
        q.tube((u,v,z+h-.02),(a,v,z+h+.02),.01,'Ferro',n=4)
    lathe(q,a,v,[(z+h-.05,.02),(z+h-.01,.045),(z+h+.05,.05)],'honey',7)
    lathe(q,a,v,[(z+h+.05,.06),(z+h+.09,.03),(z+h+.12,.0)],'Ferro',7)
    if watts:
        LUZES.append((q.ponto(a+.09,v,z+h-.12),watts))        # beside and below the lantern, which would shut it in


def eixo(a, b):
    """Middle, heading and length of the stretch from a to b."""
    return (a[0]+b[0])/2, (a[1]+b[1])/2, atan2(b[1]-a[1],b[0]-a[0]), hypot(b[0]-a[0],b[1]-a[1])


def tabuleiro(s):
    """Height of the carriageway, s metres from the near end."""
    l = eixo(*PONTE)[3]
    return .98+.05*sin(pi*min(1.,max(0.,s/l)))-.3*max(0.,s/l-.5)


def ponte_de_santa_clara(vaos=5, larg=2.24):
    """The road bridge: long, low and flat, on slender piers."""
    p = city_parts()
    x, d, a, l = eixo(*PONTE)
    q = Eixos(p,*PONTE[0],0.,a)
    n = 14
    for i in range(vaos*n):
        s0, s1 = l*i/(vaos*n), l*(i+1)/(vaos*n)
        z0, z1 = tabuleiro(s0), tabuleiro(s1)
        b0, b1 = [z-.17-.36*abs(2*((s*vaos/l) % 1.)-1.)**2.2 if 1e-6 < s < l-1e-6 else z-.53 for s,z in ((s0,z0),(s1,z1))]
        for v,m,o in ((-larg/2,'Betão',0.),(larg/2,'Betão',0.)):
            k = [(s0,v*.86,b0),(s1,v*.86,b1),(s1,v*.86,z1-.1),(s0,v*.86,z0-.1)]
            q.face(k if v < 0 else k[::-1],m)
        q.face([(s0,larg*.43,b0),(s1,larg*.43,b1),(s1,-larg*.43,b1),(s0,-larg*.43,b0)],'Betão')
        for v0,v1,h,m in ((-larg/2,-LARGO,.045,'Passeio'),(-LARGO,LARGO,0.,'Asfalto'),(LARGO,larg/2,.045,'Passeio')):
            q.face([(s0,v0,z0+h),(s1,v0,z1+h),(s1,v1,z1+h),(s0,v1,z0+h)],m)
        for s in (-1,1):
            k = [(s0,s*larg/2,z0-.1),(s1,s*larg/2,z1-.1),(s1,s*larg/2,z1+.045),(s0,s*larg/2,z0+.045)]
            q.face(k if s < 0 else k[::-1],'Cantaria')
            k = [(s0,s*larg*.43,z0-.1),(s1,s*larg*.43,z1-.1),(s1,s*larg/2,z1-.1),(s0,s*larg/2,z0-.1)]
            q.face(k if s > 0 else k[::-1],'Betão')
            k = [(s0,s*LARGO,z0),(s1,s*LARGO,z1),(s1,s*LARGO,z1+.045),(s0,s*LARGO,z0+.045)]
            q.face(k if s > 0 else k[::-1],'Cantaria')
    for i in range(1,vaos):
        s = l*i/vaos
        z = tabuleiro(s)-.5
        rings(q,[[(s+u*k,v*k2,h) for u,v in ((-.2,-.78),(0.,-1.02),(.2,-.78),(.2,.78),(0.,1.02),(-.2,.78))] for h,k,k2 in ((-1.6,1.15,1.05),(-.45,1.15,1.05),(-.42,1.,1.),(z,.9,.95))],'Pedra do cais')
    for s in (-1,1):                                          # rails, lamps on alternate sides
        v = s*(larg/2-.05)
        for i in range(round(l/.52)):
            u = (i+.5)*.52
            z = tabuleiro(u)+.045
            q.block(u,v,z+.13,.035,.035,.26,'Guarda')
            for h in (.09,.17):
                q.block(u,v,z+h,.52,.014,.014,'Guarda')
            q.block(u,v,z+.262,.524,.045,.022,'Guarda')
        for i in range(8):
            u = (i+(.3 if s < 0 else .8))*l/8
            candeeiro(q,u,v,tabuleiro(u)+.05,.84,watts=30. if i % 2 == (s > 0) else 0.)
    for i in range(round(l/.9)):
        u = (i+.4)*.9
        z = tabuleiro(u+.2)+.004
        q.face([(u,-.018,z),(u+.42,-.018,z),(u+.42,.018,z),(u,.018,z)],'Traço')
    for s in (-1,1):
        q.block(l+.3,s*(larg/2-.02),.5,.62,.34,1.1,'Pedra do cais')                                            # abutments
        q.block(-.35,s*(larg/2-.02),.45,.76,.34,1.4,'Pedra do cais')
        for u in (l+.3,-.35):
            lathe(q,u,s*(larg/2-.02),[(1.03 if u > 1 else 1.12,.13),(1.25,.11),(1.3,.16),(1.36,.05)],'Cantaria',8)
    p.draw('Ponte de Santa Clara',0,0,0)


for n,a,b in (('Asfalto','6e6a68','57534f'), ('Passeio','cfc4b0','b0a48e')):
    surface(n,a,.9,texture=(b,(2.2,2.2,2.2),.008))
surface('Traço','f1ece0',.7)
surface('Guarda','dfe2df',.45,.3)
surface('Soalho','a97f55',.8,texture=('7d5a3a',(5.,5.,5.),.01))
VITRAL = [luz('Vitral '+n,a,b,dict(dawn=.12,evening=.08,dusk=.5,night=.75),.2) for n,a,b in (('azul','3f8fce','5fb2ff'),('amarelo','f0c23c','ffd75e'),('rosa','dd5b8f','ff7fb0'),('verde','5dae5b','8ae07e'))]
PEDONAL = (18.6,-19.3), (11.6,-6.0)


def ponte_pedonal():
    """The footbridge upstream: a slim deck of timber that widens to a small square in midstream, between folded panes of coloured glass."""
    p = city_parts()
    x, d, a, l = eixo(*PEDONAL)
    q = Eixos(p,*PEDONAL[0],0.,a)
    n = 48
    def corte(s):
        t = s/l
        return .46+.62*sin(pi*t)**1.3, .3+.36*exp(-((t-.5)/.13)**2)                                              # height, half width
    for i in range(n):
        s0, s1 = l*i/n, l*(i+1)/n
        (z0,b0), (z1,b1) = corte(s0), corte(s1)
        q.face([(s0,-b0,z0),(s1,-b1,z1),(s1,b1,z1),(s0,b0,z0)],'Soalho')
        q.face([(s0,b0,z0-.13),(s1,b1,z1-.13),(s1,-b1,z1-.13),(s0,-b0,z0-.13)],'Guarda')
        for s in (-1,1):
            k = [(s0,s*b0,z0-.13),(s1,s*b1,z1-.13),(s1,s*b1,z1),(s0,s*b0,z0)]
            q.face(k if s < 0 else k[::-1],'Guarda')
            o0, o1 = (.03 if i % 2 else -.03), (-.03 if i % 2 else .03)                                        # the panes stand in a zigzag
            a, c = (s0,s*(b0-.05)+o0,z0), (s1,s*(b1-.05)+o1,z1)
            q.face([(*a[:2],z0+.015),(*c[:2],z1+.015),(*c[:2],z1+.2),(*a[:2],z0+.2)],VITRAL[(i//2+(s > 0)*2) % 4])
            q.tube((a[0],a[1],z0+.215),(c[0],c[1],z1+.215),.011,'Guarda',n=4)
    for s in (-1,1):                                          # two flat arches that spring from the water, a little out of line
        for v in (-.16,.16):
            for i in range(14):
                r = [(l*(.5+.36*k),v,AGUA-.25+(corte(l*(.5+.36*k))[0]-.16-AGUA+.25)*(1.-abs(k)**2.2)) for k in (s*i/14,s*(i+1)/14)]
                q.tube(*r,.045,'Guarda',n=6)
        q.block(l*(.5+.36*s),0,AGUA-.15,.6,.8,.5,'Pedra do cais')
    p.draw('Ponte Pedro e Inês',0,0,0)


group('05  •  Pontes')
ponte_de_santa_clara()
ponte_pedonal()
for a,b,w in ((*PONTE,2.6),(PONTE[1],(.55,-4.7),2.4),(*PEDONAL,1.6)):
    x, d, t, l = eixo(a,b)
    livre.reserve(x,d,l+.6,w,t,fixed=True)

# --- The stacked houses ----------------------------------------------------------------------------------------------
group('06  •  Alta e Baixa')


def frente(de, ate, n, w, l, bairro, **estilo):
    """A straight front of houses between two points."""
    x, d, t, comp = eixo(de,ate)
    k = max(1,round(comp/w))
    for i in range(k):
        s = (i+.5)/k
        lote(de[0]+s*(ate[0]-de[0]),de[1]+s*(ate[1]-de[1]),t,comp/k-.03,l,sorte.choice(n),bairro=bairro,**estilo)


# Along the quay: the station at the far left, then the hotels, banks and cafés down to the Portagem.
ESTACAO = (-15.6,float(margem(-15.6))+3.3,.1)
livre.reserve(*ESTACAO[:2],5.6,2.2,ESTACAO[2],fixed=True)
CAISAL = [(x,float(margem(x))+3.12) for x in np.arange(-35.,-2.9,.5)]
fila(CAISAL,w=(1.25,1.9),l=1.5,n=(3,4,4,5),salta=.25,recuo=.03,bairro='Avenida',comercio=.8,sotao=.5,cunhal=.7,varandas=.55)
frente((1.95,-3.25),(6.4,-2.75),(4,4,5),1.5,1.5,'Avenida',comercio=True,cunhal=True,varandas=.7,sotao=True)
frente((-.5,-2.75),(1.65,-2.65),(4,4),1.1,1.25,'Avenida',comercio=True,cunhal=True,varandas=.8)
lote(-10.95,5.5,radians(6.),2.7,1.6,3,bairro='Baixa',muro='Cal alva',cunhal=True,varandas=1.,telha='Telha',forca=True)                                # the town hall beside Santa Cruz
# The terraces of the old town, one above the other.
for i,linha_ in enumerate(CONTORNOS):
    fila(linha_,l=(1.36,1.36,1.34,1.32,1.3,1.25)[i],n=((3,3,4),(2,3,3,4),(2,3,3,4),(2,3,3,4),(2,3,3),(1,2,2,3))[i],bairro='Alta %d'%i,sotao=.2,mirante=.05,varandas=.3,roupa=.2)
# The lower town: narrow houses back to back between the river and Santa Cruz.
for i in range(11):
    fila([(x,float(margem(x))+5.1+1.62*i+.25*sin(.6*x+1.7*i)) for x in np.arange(-35.,-5.6-.5*max(0,i-2),.5)],w=(.85,1.35),l=1.32,n=lambda x: (2,2,2,3) if -11.6 < x < -6.6 else (2,3,3,4),salta=.2,bairro='Baixa',forma=('quatro','quatro','duas')[i%3],liv=1 if i < 3 else 0,recuo=.12)
for i in range(6):                                            # looser on the right, among gardens
    fila([(x,float(margem(x))+4.05+2.4*i+.3*sin(.5*x+i)*(i > 0)) for x in np.arange(7.2+1.2*i,30.,.5)],w=(1.,1.6),l=1.35,n=(2,2,3),salta=1.5,recuo=.2,bairro='Alegria',liv=1 if i < 3 else 0,sotao=.2)
erguer()
cais()

# --- The distance ----------------------------------------------------------------------------------------------------
group('07  •  Cidade e serras')


def horizonte():
    fina = dict(detail=.8)
    bd.hills('Serra do Caramulo',[(-34,2.5),(-27,2.9),(-20,2.6),(-14,2.2),(-9,2.),(-4,2.35),(1,2.55),(6,2.2),(11,2.6),(18,3.),(26,3.3),(34,2.6)],d=222.,foot=HORIZONTE-.003,haze=.74,sky=.3,seed=71,woods=('5c7672','6f8a80'),**fina)
    bd.hills('Serra da Lousã',[(-34,1.9),(-28,2.2),(-23,2.4),(-18,1.9),(-13,1.35),(-7,1.15),(-2,1.2),(3,1.55),(7,2.2),(11,3.),(14.5,3.5),(18,3.2),(22,2.6),(28,2.),(34,1.8)],d=190.,foot=HORIZONTE-.002,haze=.53,sky=.16,seed=23,woods=('3a6752','5a8058'),rugged=.3,**fina)
    bd.hills('Serra do Roxo',[(-34,1.4),(-28,1.2),(-22,1.55),(-16,1.95),(-11,1.3),(-6,.85),(-1,1.),(4,1.45),(8,1.2),(13,.95),(18,1.5),(23,1.95),(28,1.4),(34,1.2)],d=158.,foot=HORIZONTE-.001,haze=.35,sky=.08,seed=5,woods=('3b6249','688150'),lights=26,**fina)
    bd.hills('Vale de Canas',[(-34,.8),(-27,.95),(-20,.6),(-14,.8),(-9,1.05),(-3,.6),(3,.5),(8,.95),(12,1.15),(17,.65),(22,.8),(28,1.),(34,.9)],d=128.,foot=HORIZONTE,haze=.23,sky=.05,seed=14,woods=('2b5033','5f7a3a'),canopy=.12,lights=44,**fina)
    town = bd.City('Coimbra',37,near=22.,far=104.,top=HORIZONTE,level=PLANALTO,turn=.42,shrink=.42,storey=.44,pitch=.36,cell=(9.,7.6),haze=(.02,.42),start=9.)
    campo_ = town.ground
    town.plots, town.ground = livre, lambda x,d: campo_(x,d) if d > 26. else chao(x,d)+float(suave((d-20.)/6.))*(campo_(x,d)-chao(x,d))
    return town


def nos_arredores(x, d):
    """Where the town of the kit may stand: behind our own rows, off the hill of the university."""
    return d > 25. or (chao(x,d) < 3.2 and abs(x) > 11. and d > float(margem(x))+(20. if x < 0 else 15.))


def bairro_novo(x, d):
    """Old streets below the hill, then the white flats, villas and groves of the newer quarters."""
    acaso = TOWN.rng.random()
    if d < 30.:
        return 'old' if acaso < .55 else 'quarter' if acaso < .88 else 'park'
    if d < 52.:
        return 'quarter' if acaso < .5 else 'villas' if acaso < .72 else 'estate' if acaso < .84 else 'copse' if acaso < .93 else 'park'
    return 'estate' if acaso < .2 else 'quarter' if acaso < .5 else 'villas' if acaso < .74 else 'copse'


TOWN = horizonte()
for nome,parte,u,top,volta,k in (('Hospital',bd.skyscraper(2.6,6.4,1.5,style='slab',podium=False),-8.6,.449,.14,1.), ('Hospital • ala',bd.skyscraper(1.7,3.,2.,style='slab',podium=False),-11.6,.452,.5,1.),
                                 ('Seminário',bd.domed(3.3,2.3,wall='cream',cap='redtile',turrets=2),12.3,.497,-.3,1.), ('Estádio',bd.stadium(7.4,masts=0),14.6,.447,.2,1.), ('Torre do Arnado',bd.skyscraper(3.5,1.1,style='stone',podium=False),-16.8,.52,.3,1.),
                                 ('Santo António',bd.church(2.6,2,wall='cream',roof='redtile',head='pyramid',cap='redtile'),4.6,.438,.4,1.)):
    x, d = TOWN.spot(u,top)
    TOWN.put(parte,x,d,volta,name='Coimbra • '+nome,flood=.12 if nome != 'Estádio' else 0.,scale=TOWN.size(d)*k)
TOWN.fill(bairro_novo,where=nos_arredores,rise=.17,roof=('hip','flat','flat'),old=('hip','hip','gable'),cypress=.2,pines=.26,lit=.34,lamps=0,leafy=1.15,slabs=(4,5,6,8),apron=.45)
TOWN.stats()

# --- Trees -----------------------------------------------------------------------------------------------------------
folhas = Batch([foliage('Folha '+h,h) for h in
                ('2f5033','44703c','618b45','80a34f','9db85d','6a8740','8ba54a','a8bb5e','c3cc79','7d9d55','9cb868','b6cb7f','d2dc9e',
                 '233f2e','32553a','446b45','5f8453','43683a','66893f','8bab56','b06aa6','8d79c6','e4e0cc','d95a3f','e8b93f','e58fae')])
troncos, vento = city_parts(), Random(1537)
AZINHO, PLATANO, CHOUPO, CIPRESTE, PALMA = (0,1,2,3,4), (5,6,7,8), (9,10,11,12), (13,14,15,16), (17,18,19)
LILAS, FLORES = (20,21,20,21), (22,23,24,25)
surface('Casca','857460',.95,texture=('5b4d3f',(4.,4.,1.2),.01))


def ramo(p, w, h, tons, n, folha=.78, extra=2):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vento.uniform(-.4,.4), vento.uniform(-.85,1.)
        fora, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        ponta = p+fora*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(ponta,1.08-folha)
        meio, t = base.lerp(ponta,.52)+up*.1*h*folha, lado*w*folha*vento.uniform(.2,.33)
        folhas.face([base,meio-t,ponta,meio+t],vento.choice(tons[1:] if u > .15 else tons[:2]))
        for _ in range(extra):
            q = p.lerp(ponta,vento.uniform(.35,1.05))
            e = q+(fora*.3+lado*vento.choice((-.42,.42))+up*vento.uniform(-.3,.24))*w*folha
            s = (e-q).cross(up).normalized()*w*folha*vento.uniform(.11,.18)
            m = q.lerp(e,.55)+up*.05*w*folha
            folhas.face([q,m-s,e,m+s],vento.choice(tons[1:] if u > -.1 else tons[:2]))


def miolo(x, d, z, linhas, tom, n=7):
    """The dark inside of a crown: rings of (height, radius)."""
    aneis = [[xyz(x+r*vento.uniform(.85,1.15)*cos(tau*j/n),d+r*vento.uniform(.85,1.15)*sin(tau*j/n),z+h) for j in range(n)] for h,r in linhas]
    for a,b in zip(aneis,aneis[1:]):
        for j in range(n):
            folhas.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tom)
    folhas.face(aneis[-1],tom)


def arvore(x, d, z, h, tons=AZINHO, largo=1., ramos=16, n=9, flor=None, folha=.78):
    """A broad-leaved tree: a short trunk and a domed crown. Tall trees take more branches."""
    span = TreeSpan(x,d,z,folhas,troncos)
    troncos.tube((x,d,z-.08),(x,d,z+.45*h),.027*h,'Casca',.014*h,6)
    k = .22 if h > 2. else .15
    miolo(x,d,z+.6*h,[(1.1*a*k*h,largo*k*h*sqrt(1.-a*a)) for a in (-.93,-.4,.35,.9)],tons[h < 2.],7)
    for j in range(ramos):
        t, a = (j+.5)/ramos, 2.4*j+vento.uniform(-.2,.2)
        w = largo*h*.31*sin(pi*(.22+.72*t))*(1. if j%3 else .55)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%max(2,ramos//6) == 0 and h > 1.4:
            troncos.tube((x,d,z+.38*h),c,.011*h,'Casca',.004*h,4)
        k = h*vento.uniform(.17,.21)*(18/ramos)**.42
        ramo(xyz(*c),k*largo,k,flor if flor and vento.random() < .75 else tons,n,folha)
    span.finish()


def cipreste(x, d, z, h, n=110):
    """A slender cypress. Its leaves lie close and point up."""
    r, giro = h*vento.uniform(.085,.11), vento.uniform(0.,tau)
    span = TreeSpan(x,d,z,folhas,troncos)
    troncos.tube((x,d,z-.08),(x,d,z+.12*h),.022*h,'Casca',.018*h,5)
    perfil = lambda t: r*min(1.,(t+.05)/.2)**.6*(1.-max(0.,(t-.28)/.74)**1.7)+.006*h
    miolo(x,d,z,[(h*(.06+.9*t),.84*perfil(t)) for t in (0.,.12,.35,.62,.95)],13,6)
    for j in range(n):
        t = ((j+.5)/n)**.86
        a, q = 2.39996*j+giro, perfil(t)*vento.uniform(.9,1.08)
        p = xyz(x+q*cos(a),d+q*sin(a),z+h*(.05+.88*t))
        l, s = h*.13*vento.uniform(.75,1.2)*(1.-.35*t), xyz(-sin(a),cos(a),0)*h*.028
        e = p+up*l+xyz(cos(a),sin(a),0)*l*vento.uniform(.02,.2)
        m = p.lerp(e,.4)
        folhas.face([p,m-s,e,m+s],vento.choice(CIPRESTE[:3] if cos(a-.4) > -.2 else CIPRESTE[1:]))
    span.finish()


def choupo(x, d, z, h, ramos=76):
    """A Lombardy poplar."""
    span = TreeSpan(x,d,z,folhas,troncos)
    troncos.tube((x,d,z-.08),(x,d,z+.8*h),.018*h,'Casca',.004*h,5)
    for j in range(ramos):
        t, a = (j+.5)/ramos, 2.4*j
        w = h*.1*min(1.,3.4*(t+.08))*(1.08-t)**.55
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.074*(1.15-.6*t),h*.075,CHOUPO,8,.66,3)
    miolo(x,d,z,[(h*(.1+.82*t),h*.05*min(1.,4.*(t+.08))*(1.05-t)**.6) for t in (0.,.15,.45,.75,.98)],9,6)
    span.finish()


def salgueiro(x, d, z, h, lean=0., cortina=330):
    """A weeping willow: a few boughs, each with a curtain of strands."""
    span = TreeSpan(x,d,z,folhas,troncos)
    X, D, a0 = x+lean*h*.5, d+.03*h, vento.uniform(0,6.)
    troncos.tube((x,d,z-.15),(X,D,z+.46*h),.036*h,'Casca',.024*h,7)
    galhos = [(0.,0.,.96,.19)]+[(vento.uniform(.2,.29)*cos(a0+tau*j/7),vento.uniform(.2,.29)*sin(a0+tau*j/7),vento.uniform(.72,.92),vento.uniform(.12,.17)) for j in range(7)]
    for u,v,alto,r in galhos:
        c = X+u*h, D+v*h, z+(alto-.07)*h
        troncos.tube((X,D,z+.44*h),c,.014*h,'Casca',.005*h,4)
        for j in range(4):
            a = 2.4*j+a0
            ramo(xyz(c[0]+.45*r*h*cos(a)*(j > 0),c[1]+.45*r*h*sin(a)*(j > 0),c[2]+(0. if j else .03)*h),.8*r*h,.07*h,CHOUPO,8,.5)
    for j in range(cortina):
        u, v, alto, r = galhos[j%8]
        a, w = 2.4*j+vento.uniform(-.3,.3), r*(.35+.65*sqrt(vento.random()))
        q = xyz(X+(u+w*cos(a))*h,D+(v+w*sin(a))*h,z+(alto-.05-.66*w*w/r)*h)
        longe = hypot(u+w*cos(a),v+w*sin(a))
        baixo = (vento.uniform(.05,.2) if longe > .22 else vento.uniform(.25,.5))+.1*sin(3.*a0+5.*atan2(v+w*sin(a),u+w*cos(a)))
        fora, lado, tom = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), vento.choice(CHOUPO)
        for i in range(max(3,round((alto-.06-baixo)/.08))):
            e = q-up*.08*h+fora*(.008 if i < 3 else -.002)*h+lado*vento.uniform(-.01,.01)*h
            s = 1 if (i+j)%2 else -1
            m = q.lerp(e,.5)+lado*s*.016*h
            folhas.face([q,m-lado*.01*h,e+lado*s*.012*h,m+lado*.01*h],tom if i%3 else vento.choice(CHOUPO))
            q = e
    span.finish()


def palmeira(x, d, z, h, n=15):
    """A Canary palm: a stout trunk and a round head of feathered fronds."""
    span = TreeSpan(x,d,z,folhas,troncos)
    troncos.tube((x,d,z-.05),(x,d,z+h),.042*h,'Casca',.05*h,7)
    raiz, r = xyz(x,d,z+h), .46*h
    for j in range(n):
        a, sobe = 2.4*j, 1.05-1.5*(j+.5)/n
        fora, lado = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        pontos = [raiz+fora*r*t*(1.-.12*t)+up*r*(sobe*t-.95*t*t) for t in (0.,.28,.55,.8,1.)]
        for i in range(4):
            p, q = pontos[i], pontos[i+1]
            w0, w1 = r*(.05,.2,.21,.14)[i], r*(.2,.21,.14,.02)[i]
            for s in (-1,1):
                folhas.face([p,q,q+lado*s*w1-up*.35*w1,p+lado*s*w0-up*.35*w0][::s],PALMA[(j+i+(s > 0))%3])
    span.finish()


def moita(x, d, z, h, tons=AZINHO, n=7, largo=1., flor=None):
    """A shrub."""
    span = TreeSpan(x,d,z,folhas)
    for j in range(5):
        a, w = 2.4*j, .3*h*largo*(j > 0)
        ramo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .56)),.36*h*largo,.32*h,flor if flor and j%2 else tons,n,extra=1)
    span.finish()


def plantar(x, d, h, especie='azinho', r=None, z=None, **mais):
    """Plant a tree if its place is free."""
    r = r or dict(cipreste=.085,palmeira=.12,moita=.3).get(especie,.2)*h
    if not livre.fits(x,d,2*r,2*r):
        return False
    livre.reserve(x,d,1.5*r,1.5*r,fixed=True)
    z = (chao(x,d) if d > float(margem(x)) else relva(x,d)) if z is None else z
    if especie == 'cipreste':
        cipreste(x,d,z,h)
    elif especie == 'palmeira':
        palmeira(x,d,z,h)
    elif especie == 'moita':
        moita(x,d,z,h,**mais)
    else:
        arvore(x,d,z,h,dict(azinho=AZINHO,platano=PLATANO,choupo=CHOUPO)[especie],**mais)
    return True


def estacao(q, w=5., l=1.7, H=1.35):
    """The station by the river: a long hall with arches, a taller middle and a clock."""
    ala(q,w,l,H,11,m='Cal alva',fundo=.6,filas=((.74,.36),),frontao=(False,),alto=.34,so=(0,1,3))
    for s in (-1,1):
        for i in range(4):
            porta(q,s*(.95+.42*i),-l/2-.004,.26,.52,VIDROS[(3,5,4,3)[i]],arco=True)
    q.block(0,-l/2-.02,.85,1.3,.5,1.9,CLARA)
    coroa(Eixos(q,0,-l/2-.02),1.3,.5,1.8,((-.06,.01),(0.,.07),(.05,.08)),'Cantaria')
    for u in (-.4,0.,.4):
        porta(q,u,-l/2-.27,.28,.7,VIDROS[4],arco=True)
        janela_alta(q,u,-l/2-.27,1.12,.22,.5,VIDROS[3],arco=True,frontao=False)
    polygon(q,[(-.62,1.85),(.62,1.85),(.4,2.06),(.3,2.3),(-.3,2.3),(-.4,2.06)],-l/2-.2,.3,CLARA)
    mostrador(q,-l/2-.2,2.04,.17)
    q.block(0,-l/2-.42,.62,2.*2.2,.55,.04,'Guarda')
    for i in range(8):
        q.vertical((i/7-.5)*4.2,-l/2-.64,0.,.6,.018,'Guarda',n=6)


monumento('Estação',estacao,*ESTACAO,z=CAIS+.02)


def escadas(pontos, w, nome='Escadas'):
    """A flight of stone steps up the slope between two low walls."""
    p, via = city_parts(), linha(pontos,.13)
    z = [chao(*v) for v in via]
    for i,((x,d),(e,f)) in enumerate(zip(via,via[1:])):
        a, alto = atan2(f-d,e-x), max(z[i],z[i+1])+.05
        q = Eixos(p,(x+e)/2,(d+f)/2,alto,a)
        q.block(0,0,-.14,.15,w,.28,('Cantaria','Pedra Ançã')[i % 2])
        if i % 2 == 0:
            for s in (-1,1):
                q.block(.06,s*(w/2+.05),-.08,.28,.1,.62,'Pedra do cais')
        livre.reserve((x+e)/2,(d+f)/2,.2,w+.3,a,fixed=True)
    p.draw(nome,0,0,0)


def socalco(a, b, h=.42, m='Pedra do cais'):
    """A retaining wall across the slope, with a coping."""
    x, d, t, l = eixo(a,b)
    p, n = city_parts(), max(1,round(l/.5))
    for i in range(n):
        s = (i+.5)/n
        u, v = a[0]+s*(b[0]-a[0]), a[1]+s*(b[1]-a[1])
        q = Eixos(p,u,v,chao(u,v),t)
        q.block(0,0,h/2-.3,l/n+.003,.14,h+.6,m)
        q.block(0,0,h+.02,l/n+.002,.2,.05,'Cantaria')
    p.draw('Socalcos',0,0,0)


for pontos,w in (([(-3.3,-.1),(-3.7,.9),(-4.9,1.35)],.5), ([(-5.9,5.3),(-5.5,6.6),(-4.3,7.6)],.46), ([(1.9,-2.1),(2.1,-.6),(2.0,1.2)],.36), ([(7.6,-1.6),(7.4,.6),(7.7,2.6),(7.2,4.6)],.4), ([(-7.2,7.4),(-6.6,8.4),(-6.9,9.6)],.36)):
    escadas(pontos,w,'Quebra-Costas')
for a,b in (((-5.2,6.0),(-3.4,5.75)), ((-4.8,7.0),(-3.1,6.7)), ((2.6,5.45),(5.4,3.9)), ((5.8,4.4),(7.2,4.9))):
    socalco(a,b)


def estatua(x, d):
    """The minister on his column in the middle of the Portagem, among flower beds."""
    p, z = city_parts(), chao(x,d)
    q = Eixos(p,x,d,z)
    lathe(q,0,0,[(-.1,.62),(.07,.62),(.09,.56),(.1,.56)],'Cantaria',20)
    lathe(q,0,0,[(.0,.53),(.13,.5)],'Encosta',20)
    for r,z0,z1 in ((.3,.1,.2),(.23,.2,.34),(.17,.34,.95)):
        q.block(0,0,(z0+z1)/2,2*r,2*r,z1-z0,CLARA)
    q.block(0,0,.97,.42,.42,.05,'Cantaria')
    lathe(q,0,0,[(.99,.1),(1.2,.08),(1.38,.1),(1.44,.04),(1.47,.045),(1.54,.045),(1.58,.02)],'Bronze antigo',8)
    p.draw('Estátua na Portagem',0,0,0)


estatua(.55,-5.45)
group('08  •  Avenida e jardins')
AVENIDA = [(x,float(margem(x))+1.78) for x in np.arange(-36.,-.4,.6)]
MARGINAL = linha([(1.9,-4.85),(5.,float(margem(5.))+2.05),(9.,float(margem(9.))+2.25),(14.,float(margem(14.))+2.4),(20.,float(margem(20.))+2.5),(26.,float(margem(26.))+2.6),(33.,float(margem(33.))+2.6)],.6)
for via in (AVENIDA,MARGINAL):
    fita('Road bed',via,-.42,.42,'Asfalto',chao,.012)
    for x,d,a in passos(via,.55):
        livre.reserve(x,d,.55,.9,a,fixed=True)
for x,d,h,especie in ((2.9,5.1,1.5,'cipreste'), (3.5,4.75,1.8,'cipreste'), (7.9,6.6,1.9,'cipreste'), (8.4,7.4,1.6,'cipreste'), (-.9,7.2,1.3,'palmeira'), (1.2,6.7,1.5,'palmeira'), (8.9,8.7,1.7,'palmeira'), (6.9,5.3,1.3,'palmeira'), (-3.2,7.6,1.4,'cipreste'), (-6.6,7.3,1.6,'cipreste')):
    plantar(x,d,h,especie)
for i in range(26):                                           # the botanical garden below the arches keeps low
    u, v = vento.uniform(-3.,3.), vento.uniform(-2.7,-.8)
    x, d = 10.9+.974*u+.225*v, 12.7-.225*u+.974*v
    moita(x,d,chao(x,d),vento.uniform(.3,.55),flor=LILAS if i % 7 == 0 else None)
for x,d,h,especie in ((-12.4,11.4,1.4,'azinho'), (-13.4,12.2,1.5,'azinho'), (-14.6,11.7,1.3,'azinho'), (-12.9,12.9,1.6,'cipreste'), (-15.8,12.4,1.4,'azinho'), (-11.4,12.3,1.3,'azinho'), (-14.1,13.2,1.5,'azinho'), (-4.3,6.35,1.1,'azinho'), (-3.6,7.1,.55,'moita'), (-5.0,7.75,1.5,'cipreste'), (-3.75,6.2,.5,'moita'), (-6.35,6.2,1.2,'azinho'), (-6.5,4.9,1.5,'cipreste'), (-6.15,3.4,1.1,'azinho'), (-5.05,6.45,.5,'moita'), (3.4,5.35,1.2,'azinho'), (4.6,4.9,.5,'moita'), (6.2,5.1,1.2,'azinho')):
    plantar(x,d,h,especie,.16,**(dict(ramos=14,n=8,folha=.7) if especie == 'azinho' else {}))
for _ in range(900):                                          # gardens wherever the rows leave room
    x, d = vento.uniform(-13.,17.), vento.uniform(-3.5,20.)
    z = chao(x,d)
    if z < .7 or tapa.esconde((x,d,z+1.3),.0):
        continue
    especie = vento.choice(('azinho','azinho','azinho','cipreste','cipreste','palmeira','moita','moita'))
    h = dict(azinho=vento.uniform(.9,1.5),cipreste=vento.uniform(1.1,1.9),palmeira=vento.uniform(1.,1.4),moita=vento.uniform(.4,.65))[especie]
    mais = dict(ramos=13,n=8,folha=.7,flor=LILAS if vento.random() < .07 else None) if especie == 'azinho' else {}
    plantar(x,d,h,especie,.24 if especie in ('azinho','palmeira') else .15,**mais)
for x in np.arange(-33.,31.,1.18):                            # planes along the avenue on the quay
    if not -3.2 < x < 1.9 and vento.random() < .66:
        plantar(x,float(margem(x))+.74+.1*vento.random(),vento.uniform(1.25,1.6),'platano',.3,ramos=15,n=9,folha=.66)
for i in range(16):                                           # the park upstream of the bridge
    for k in (1.75,2.5):
        x = 3.3+.72*i+.2*k
        plantar(x,float(margem(x))+.55*k-.1,vento.uniform(1.2,1.7),vento.choice(('platano','azinho')),.33,ramos=15,n=9,folha=.66)

# --- Our bank --------------------------------------------------------------------------------------------------------
# A park of lawns under poplars and willows, with paths, a landing stage and the road that comes off the bridge.
group('09  •  Parque do rio')
for n,a,b in (('Saibro','d8c6a0','bda780'), ('Tábua','a5835c','7b5d3e'), ('Areia','e3d2a6','cbb789')):
    surface(n,a,.92,texture=(b,(2.4,2.4,2.4),.012))
MARGEM_VIA = linha([(-34.,float(praia(-34.))-3.6),(-22.,float(praia(-22.))-3.7),(-13.,float(praia(-13.))-4.1),(-6.,float(praia(-6.))-3.5),(-.5,float(praia(-.5))-3.6),(3.4,float(praia(3.4))-4.6),(6.2,-36.),(7.85,-38.)],.4)
SAIBROS = [(MARGEM_VIA,.5), (linha([(-25.,-54.),(-17.,-47.5),(-10.,-43.6),(-4.2,-42.4),(1.2,-41.),(4.8,-38.2),(6.2,-36.3)],.4),.42), (linha([(-4.2,-42.4),(-4.9,-48.),(-3.2,-55.),(-2.6,-66.)],.4),.42),
           (linha([(12.1,-33.6),(16.,-31.),(21.,-26.4),(26.,-18.6),(31.,-7.)],.4),.42)]
for via,w in SAIBROS:
    fita('Gravel',via,-w,w,'Saibro',lambda x,d: float(margem_sul(x,d)),.034,4)
    for x,d,a in passos(via,.5):
        livre.reserve(x,d,.5,2*w+.1,a,fixed=True)
fita('Road bed',VIA,-LARGO,LARGO,'Asfalto')
for s in (-1,1):
    fita('Towpath',VIA,s*LARGO if s > 0 else -LARGO-.42,LARGO+.42 if s > 0 else -LARGO,'Passeio',sobe=.045)
b = city_parts()
for (x0,d0,z0),(x1,d1,z1) in zip(VIA[1:],VIA[2:]):            # kerbs and the broken line
    x, d, a, l = eixo((x0,d0),(x1,d1))
    q = Eixos(b,x,d,(z0+z1)/2,a)
    livre.reserve(x,d,l,3.,a,fixed=True)
    for s in (-1,1):
        q.block(0,s*(LARGO+.02),.02,l+.01,.05,.07,'Cantaria')
for x,d,a in passos([v[:2] for v in VIA],.9,.7):
    z = float(altura_estrada(ate_linha(np.array(x),np.array(d),SUL)[1]))+.006
    Eixos(b,x,d,z,a).face([(-.21,-.02,0.),(.21,-.02,0.),(.21,.02,0.),(-.21,.02,0.)],'Traço')
b.draw('Rua do parque',0,0,0)

# --- People ----------------------------------------------------------------------------------------------------------
ROUPA = ('c94f45','3f6fa3','f2ead9','e7b548','5d8c66','8a5a86','d97f56','2f4157','a9c7d6','e58fae','f6f3ec','7a8c55')
CABELO = ('3a2a20','2a211d','6a4a31','a57f4c','8f8a84','1f1b1a')
PELE = ('d9a27c','c98f68','e6b794','a9714f')
FITAS = ('f0c53d','c8323a','3f74c4','f4efe2','e58a34','7fc1e6','5ba05e')
gente = city_parts()


def pessoa(f, h=.3, cor=None, saia=None, passo=None, chapeu=None, saco=False, sentada=False, criancas=False):
    """Somebody who walks along +u, stands, or sits."""
    cor, perna, pele = cor or sorte.choice(ROUPA), sorte.choice(('2d3a4e','4a4038','6b6a5c','b9a98a','39465a')), sorte.choice(PELE)
    p, z = 0. if sentada else (sorte.uniform(.06,.16) if passo is None else passo)*h, -.2*h if sentada else 0.
    for s in (-1,1):
        if sentada:
            f.tube((0.,s*.06*h,.27*h),(.24*h,s*.06*h,.27*h),.055*h,saia or perna,.05*h,n=4)
            f.tube((.24*h,s*.06*h,.29*h),(.26*h,s*.06*h,.0),.045*h,perna,.035*h,n=4)
        else:
            f.tube((s*p,s*.055*h,0.),(0.,s*.045*h,.47*h),.042*h,pele if saia else perna,.056*h,n=4)
        f.tube((0.,s*.125*h,z+.79*h),(-s*p*.9+(.12*h if sentada else 0.),s*.16*h,z+.48*h),.036*h,cor,.03*h,n=4)
    if saia:
        lathe(f,0.,0.,[(z+(.3 if sentada else .2)*h,.16*h),(z+.5*h,.095*h)],saia,7)
    f.vertical(0.,0.,z+.42*h,z+.81*h,.1*h,cor,.13*h,n=6)
    f.vertical(0.,0.,z+.8*h,z+.965*h,.055*h,pele,.08*h,n=6)
    f.vertical(-.012*h,0.,z+.935*h,z+1.015*h,.088*h,chapeu or sorte.choice(CABELO),.055*h,n=6)
    f.vertical(-.035*h,0.,z+.86*h,z+.95*h,.06*h,sorte.choice(CABELO),.07*h,n=5)
    if chapeu:
        f.vertical(0.,0.,z+.92*h,z+.945*h,.17*h,chapeu,.16*h,n=8)
    if saco:
        f.block(-.02*h,.2*h,.42*h,.17*h,.07*h,.17*h,sorte.choice(('8a4b2f','c9a262','43566b')))


surface('Capa','20202a',.86,texture=('14141b',(5.,5.,3.),.01))
surface('Camisa','f5f3ec',.8)
surface('Guitarra','c98a45',.35)


def estudante(f, h=.66, saia=False, instrumento=None, sentado=False, fitas=0, vira=0.):
    """A student in the black suit and the long cape of the university."""
    pele, cabelo, z = sorte.choice(PELE), sorte.choice(CABELO), -.2*h if sentado else 0.
    for s in (-1,1):
        if sentado:
            f.tube((0.,s*.065*h,.27*h),(.25*h,s*.07*h,.28*h),.055*h,'Capa',.05*h,n=6)
            f.tube((.25*h,s*.07*h,.3*h),(.27*h,s*.07*h,.03*h),.045*h,'Capa',.036*h,n=6)
            f.block(.3*h,s*.07*h,.02*h,.12*h,.055*h,.045*h,'17171c')
        else:
            f.tube((.01*h,s*.06*h,.03*h),(0.,s*.045*h,.5*h),.04*h,'2b2b33' if saia else 'Capa',.055*h,n=6)
            f.block(.04*h,s*.06*h,.02*h,.13*h,.055*h,.045*h,'17171c')
    if saia and not sentado:
        lathe(f,0.,0.,[(.3*h,.1*h),(.52*h,.09*h)],'Capa',9)
    f.vertical(0.,0.,z+.45*h,z+.81*h,.095*h,'Capa',.12*h,n=9)
    f.add([(.128*h,.05*h,z+.81*h),(.128*h,-.05*h,z+.81*h),(.112*h,0.,z+.6*h)],[(0,1,2)],'Camisa')
    f.block(.132*h,0.,z+.73*h,.008*h,.018*h,.13*h,'17171c')
    # The cape hangs from the shoulders and stays open in front.
    chao_, n = .05*h if not sentado else .02*h, 11
    aneis = []
    for t,r in ((0.,.1),(.06,.15),(.3,.175),(.65,.2),(1.,.235)):
        aneis.append([(-r*h*cos(a)*(1.+.05*sin(5*a+3.*t)*t)-.01*h,r*h*sin(a)*(1.+.05*sin(5*a+3.*t)*t),z+.85*h+(chao_-z-.85*h)*t) for a in [radians(-128.+256.*i/(n-1)) for i in range(n)]])
    for p,q in zip(aneis,aneis[1:]):
        for i in range(n-1):
            f.face([p[i],p[i+1],q[i+1],q[i]],'Capa')
    f.vertical(0.,0.,z+.82*h,z+.965*h,.05*h,pele,.078*h,n=9)
    f.vertical(-.012*h,0.,z+.94*h,z+1.015*h,.086*h,cabelo,.05*h,n=9)
    f.vertical(-.035*h,0.,z+.86*h,z+.96*h,.062*h,cabelo,.07*h,n=7)
    if saia:                                                  # long hair
        f.vertical(-.05*h,0.,z+.78*h,z+.95*h,.06*h,cabelo,.07*h,n=7)
    if instrumento:                                           # the pear-shaped guitar of Coimbra, or a viola
        g = Eixos(f,.17*h,-.02*h,z+.52*h)
        viola = instrumento == 'viola'
        for u0,v0,r in ((0.,-.05,.095),(0.,.045,.07)) if viola else ((0.,-.03,.1),(0.,.03,.075)):
            g.tube((u0*h,v0*h,.1*(v0+.05)*h),(u0*h+(.05+.02*(v0 > 0.))*h,v0*h,.1*(v0+.05)*h),r*h,'Guitarra',n=12)
        g.tube((.052*h,-.03*h,.0),(.054*h,-.03*h,.0),.026*h,'17171c',n=8)
        g.tube((.045*h,.06*h,.02*h),(.045*h,.36*h,.14*h),.016*h,'5a3a26',n=4)
        g.block(.045*h,.385*h,.15*h,.02*h,.06*h,.045*h,'5a3a26')
        for s,(b,c) in ((-1,(-.02,.02)),(1,(.24,.09))):
            f.tube((0.,s*.12*h,z+.78*h),(.1*h,s*.2*h,z+.56*h),.036*h,'Capa',.032*h,n=5)
            f.tube((.1*h,s*.2*h,z+.56*h),(.23*h,b*h,z+(.52+c)*h),.032*h,'Capa',.024*h,n=5)
            f.block(.235*h,b*h,z+(.52+c)*h,.035*h,.04*h,.035*h,pele)
    else:
        for s in (-1,1):
            f.tube((0.,s*.13*h,z+.78*h),(.05*h,s*.17*h,z+.5*h),.034*h,'Capa',.028*h,n=5)
            f.block(.055*h,s*.17*h,z+.475*h,.035*h,.03*h,.045*h,pele)
    if fitas:                                                 # the ribbons of the faculties hang from a folder
        f.block(.15*h,-.21*h,z+.5*h,.03*h,.22*h,.13*h,'17171c')
        for i in range(fitas):
            v, baixo = -(.115+.19*(i+.5)/fitas)*h, z+(.2+.035*(i*2 % 3))*h
            f.face([(.185*h,v-.014*h,baixo),(.185*h,v+.014*h,baixo),(.169*h,v+.013*h,z+.45*h),(.169*h,v-.013*h,z+.45*h)],FITAS[i % 7])


def alguem(x, d, volta=None, h=.5, z=None, **mais):
    z = (relva(x,d) if d < float(praia(x)) else chao(x,d)) if z is None else z
    pessoa(Eixos(gente,x,d,z+.01,sorte.uniform(0,tau) if volta is None else volta),h*sorte.uniform(.94,1.06),**mais)


# --- Wheels ----------------------------------------------------------------------------------------------------------

def roda(q, u, v, r, w=.05):
    s = 1 if v > 0 else -1
    q.tube((u,v-s*w,r),(u,v,r),r,'Ferro',n=10)
    q.tube((u,v-s*.004,r),(u,v+s*.004,r),.55*r,'zinc',n=8)


def autocarro(q, l=2.15, w=.5, h=.6, tom='f2eee4', faixa='f0b62c'):
    """A town bus, its nose towards +u."""
    r = .085
    rings(q,[[(u*l/2+e*a,v*w/2*b,z) for u,v,a in ((-1,-1,0.),(.96,-1,0.),(1,-.8,1.),(1,.8,1.),(.96,1,0.),(-1,1,0.))] for z,e,b in ((.07,0.,.98),(.25,.012,1.),(.36,.0,1.),(h-.04,-.05,.97),(h,-.08,.9))],tom)
    for s in (-1,1):
        f = Eixos(q,0,0,0,0 if s < 0 else pi)
        quadro(f,0,-w/2-.005,.14,l*.955,.09,faixa)
        quadro(f,.02*s,-w/2-.004,.3,l*.93,.2,'cool')
        for i in range(8):
            quadro(f,(i/7-.5)*l*.92,-w/2-.009,.3,.022,.2,tom)
        for u in (-.31,.33):
            roda(q,u*l,s*(w/2+.004),r)
            quadro(f,u*l*-s,-w/2-.007,.1,2.3*r,.1,'Sombra')
        q.block(-l/2-.004,s*.37*w,.2,.014,.07,.06,'c22f26')
        q.block(l/2+.004,s*.36*w,.16,.02,.08,.05,'opal')
    q.add([(l/2-.002,-.42*w,.29),(l/2-.002,.42*w,.29),(l/2-.045,.41*w,.52),(l/2-.045,-.41*w,.52)],[(0,1,2,3)],'curtain')
    q.add([(-l/2-.002,.36*w,.32),(-l/2-.002,-.36*w,.32),(-l/2-.002,-.36*w,.5),(-l/2-.002,.36*w,.5)],[(0,1,2,3)],'cool')
    q.block(-.1*l,0,h+.03,.5*l,.6*w,.06,'d9d5ca')


def na_ponte(s, faixa_, tom, l=.78, taxi=False):
    """A car on the bridge. faixa_ is -1 on the way to the town, 1 on the way back."""
    x, d, a, _ = eixo(*PONTE)
    u, v = ao_lado(PONTE[0][0]+s*cos(a),PONTE[0][1]+s*sin(a),a,.46*faixa_)
    saloon('Automóveis',u,v,tabuleiro(s)+.006,l,a+(0. if faixa_ < 0 else pi),tom,taxi=taxi)


def na_estrada(s, faixa_, tom, l=.84):
    x, d, a = passos([v[:2] for v in VIA],1e4,s)[0]
    z = float(altura_estrada(s))+.006
    saloon('Automóveis',*ao_lado(x,d,a,-.46*faixa_),z,l,a+(pi if faixa_ < 0 else 0.),tom)


group('10  •  Trânsito')
for s,k,tom in ((3.1,-1,'b9423a'), (7.4,1,'e9e4d8'), (11.2,-1,'5f7f9c'), (15.4,1,'c9ccc8'), (18.7,-1,'e8ddc2'), (1.6,1,'35424f')):
    na_ponte(s,k,tom)
for s,k,tom in ((2.6,-1,'d8d3c6'), (8.6,1,'8a2f2b'), (13.4,-1,'3d6a86'), (19.8,1,'e9e4d8'), (27.,-1,'6d7f5d'), (33.,1,'c9ccc8')):
    na_estrada(s,k,tom)
b = city_parts()
x, d, a, _ = eixo(*PONTE)
for s,k in ((13.3,1),(6.,-1)):
    u, v = ao_lado(PONTE[0][0]+s*cos(a),PONTE[0][1]+s*sin(a),a,.46*k)
    autocarro(Eixos(b,u,v,tabuleiro(s)+.008,a+(0. if k < 0 else pi)))
x, d, a = passos(AVENIDA,1e4,17.6)[0]
autocarro(Eixos(b,*ao_lado(x,d,a,.02),chao(x,d)+.02,a,.86))
b.draw('Autocarros',0,0,0)
for s,tom in ((3.2,'e9e4d8'),(6.4,'b9423a'),(9.3,'5f7f9c'),(12.2,'d9b45a'),(21.6,'c9ccc8'),(24.4,'35424f'),(27.6,'e9e4d8'),(30.6,'8a2f2b')):
    x, d, a = passos(AVENIDA,1e4,s)[0]
    saloon('Automóveis',x,d,chao(x,d)+.018,.7,a+(pi if s < 13. else 0.),tom)
for s,tom in ((6.2,'e9e4d8'),(10.7,'3d6a86'),(15.6,'b9423a'),(20.4,'e8ddc2'),(24.8,'5f7f9c')):
    x, d, a = passos(MARGINAL,1e4,s)[0]
    saloon('Automóveis',x,d,chao(x,d)+.018,.7,a,tom)

# --- Boats -----------------------------------------------------------------------------------------------------------
group('11  •  Barcos')
surface('Breu','33302e',.6,texture=('211f1e',(4.,4.,2.),.006))
surface('Pano','f1e7d0',.9,texture=('d9cbaa',(3.,3.,.7),.012))


def casco(f, l, b, alto, cores, proa=(.9,.55), n=16, cheio=2.3, fundo=.12, chao_='Tábua', borda='Tábua'):
    """An open hull along u, its bow towards +u. cores: strakes from the water up, proa: how much bow and stern rise."""
    def corte(u):
        t = abs(2.*u/l)
        w = .5*b*(1.-t**cheio)**.8+.012*b
        return w, alto*(1.+(proa[0] if u > 0 else proa[1])*t**3.2)
    us = [l*(i/n-.5) for i in range(n+1)]
    faixas = [-.5]+[i/len(cores) for i in range(len(cores)+1)]
    for u0,u1 in zip(us,us[1:]):
        (w0,h0), (w1,h1) = corte(u0), corte(u1)
        def p(u, w, h, q, s):
            return u, s*w*(.74+.26*max(0.,q)**.7 if q >= 0 else .6), h*q if q >= 0 else -fundo
        for s in (-1,1):
            for q0,q1,m in zip(faixas,faixas[1:],[cores[0]]+list(cores)):
                k = [p(u0,w0,h0,q0,s),p(u1,w1,h1,q0,s),p(u1,w1,h1,q1,s),p(u0,w0,h0,q1,s)]
                f.face(k if s < 0 else k[::-1],m)
            a, c = p(u0,w0,h0,1.,s), p(u1,w1,h1,1.,s)
            f.tube(a,c,.016*b+.006,borda,n=5)
            k = [(a[0],a[1]-s*.02*b,a[2]),(c[0],c[1]-s*.02*b,c[2]),(c[0],.7*c[1],.35*alto),(a[0],.7*a[1],.35*alto)]
            f.face(k if s > 0 else k[::-1],chao_)
        f.face([(u0,-.7*w0,.35*alto),(u1,-.7*w1,.35*alto),(u1,.7*w1,.35*alto),(u0,.7*w0,.35*alto)],chao_)
    return corte


def a_flutuar(x, d, volta, l=0., b=.3, esteira=0.):
    """Axes on the water. Whatever moves gets a wake."""
    if esteira:
        PLOVI.append((x,d,volta,l,b,esteira))
    return x, d, AGUA, volta


def barca_serrana(q, l=3.7):
    """The flat river barge that used to bring firewood down from the hills, under its square sail."""
    casco(q,l,.74,.24,('Breu','Breu','Tábua'),(1.5,1.1),18,2.6,.1)
    q.tube((-.15,0,.05),(-.15,0,2.35),.032,'Tábua',.02,7)
    q, inteiro = Eixos(q,-.15,0,0,radians(-58.)), q
    q.tube((-.06,-.78,2.12),(-.06,.78,2.18),.022,'Tábua',.022,6)
    n, m = 10, 10
    def vela(i, j):
        t, u = j/m, i/n-.5
        return -.08+.34*sin(pi*(.12+.8*t))*(1.-(2*u)**2*.55), u*(1.5+.1*t), 2.12-1.5*t+.06*cos(pi*u)*t+.06*(u+.5)*(1.-t)
    for i in range(n):
        for j in range(m):
            q.face([vela(i,j+1),vela(i+1,j+1),vela(i+1,j),vela(i,j)][::-1],'Pano')
    cantos, q = [q.ponto(*vela(i,m)) for i in (0,n)], inteiro
    for s,c in zip((-1,1),cantos):
        a, b_ = c[0]-q.x, c[1]-q.d
        q.tube(((a*q.c+b_*q.s),(b_*q.c-a*q.s),c[2]-q.z),(-1.25,s*.24,.3),.007,'Tábua',n=3)
        q.tube((-.15,0,2.3),(1.35,s*.12,.36),.006,'Tábua',n=3)
    for i in range(5):                                        # firewood
        for j in range(3):
            q.tube((.35+.05*j,-.22+.11*i,.17+.07*j),(1.08-.05*j,-.22+.11*i,.17+.07*j),.042,('Casca','Tábua','Casca')[(i+j)%3],n=6)
    pessoa(Eixos(q,-1.12,.06,.12,0.),.6,'f2ead9',chapeu='3a332c',passo=.1)
    q.tube((-1.0,.16,.62),(-2.35,.3,-.1),.014,'Tábua',n=5)
    q.block(-2.25,.29,-.06,.42,.03,.09,'Tábua')
    pessoa(Eixos(q,1.32,-.04,.16,pi),.56,'7a8c55',chapeu='d9bf8a',sentada=True)


def oito(q, l=3.5, cor='f4f1ea', camisa='2b2d36'):
    """A rowing eight with its cox, the blades just out of the water."""
    casco(q,l,.15,.055,(cor,),(.2,.2),18,3.2,.03,cor,cor)
    for i in range(8):
        u, s = (i-3.4)*.32, 1 if i%2 else -1
        q.tube((u,0,.03),(u-.05,0,.2),.036,camisa,.045,6)
        q.vertical(u-.055,0,.2,.275,.022,sorte.choice(PELE),.03,6)
        q.vertical(u-.055,0,.26,.29,.03,sorte.choice(CABELO),.02,6)
        q.tube((u+.02,0,.07),(u+.14,0,.08),.022,sorte.choice(PELE),n=4)
        q.tube((u-.04,-.03,.17),(u+.09,s*.07,.13),.013,camisa,n=4)
        q.tube((u+.1,-s*.04,.13),(u+.02,s*.62,.04),.007,'e9e2cf',n=4)
        q.block(u+.015,s*.68,.038,.055,.15,.012,'c83a34')
    q.vertical(-1.42,0,.03,.2,.04,'c83a34',.045,6)
    q.vertical(-1.42,0,.2,.28,.025,sorte.choice(PELE),.03,6)


def barco_a_remos(q, l=1.25, cor='3f7f9f', gente_=True):
    casco(q,l,.42,.15,('f3eee0',cor),(.45,.25),10,2.2,.05)
    for u in (-.28,.06):
        q.block(u*l,0,.12,.09,.34,.02,'Tábua')
    for s in (-1,1):
        q.tube((.03,s*.17,.17),(-.28 if gente_ else .3,s*(.62 if gente_ else .2),.02 if gente_ else .15),.01,'Tábua',n=4)
        if gente_:
            q.block(-.31,s*.68,.012,.05,.13,.012,'Tábua')
    if gente_:
        pessoa(Eixos(q,.06*l,0,.06,pi),.4,sentada=True)
        pessoa(Eixos(q,-.28*l,0,.06,0.),.4,sentada=True,saia=sorte.choice((None,'c9493c','e7b548')))


def gaivota(q, cor):
    """A pedal boat."""
    for s in (-1,1):
        rings(q,[[(u*.36,s*.15+v*.075,z) for u,v in ((-1,-1),(.75,-1),(1,0),(.75,1),(-1,1))] for z in (-.05,.1)],cor)
    q.block(-.08,0,.11,.44,.36,.03,'f4f1e8')
    q.block(-.12,0,.18,.1,.32,.1,cor)
    q.block(-.2,0,.26,.04,.32,.16,cor)
    q.block(.2,0,.17,.1,.22,.09,cor)


def barco_de_passeio(q, l=4.6, b=1.16):
    """A flat excursion boat: a glazed saloon, a sun deck under an awning."""
    casco(q,l,b,.3,('2f5f77','f4f1e8','f4f1e8'),(.35,.1),18,5.5,.12,'Soalho','f4f1e8')
    q.block(-.15,0,.44,3.2,.92,.4,'f4f1e8')
    for _,f,span,y in lados(Eixos(q,-.15,0),3.2,.92):
        n = round(span/.29)
        for i in range(n):
            quadro(f,((i+.5)/n-.5)*(span-.06),y-.006,.37,.235,.2,VIDROS[(1,3,1,2)[i%4]])
    q.block(-.15,0,.66,3.36,1.04,.04,'e8e4d8')
    for s in (-1,1):
        for i in range(9):
            q.block(-1.78+.41*i,s*.49,.77,.014,.014,.2,'Guarda')
        q.block(-.14,s*.49,.87,3.3,.016,.016,'Guarda')
        for u in (-1.6,-.6,.4):
            q.block(u,s*.42,.96,.02,.02,.58,'Guarda')
    rings(q,[[(u,v,z) for u,v in ((-1.75,-.5),(.55,-.5),(.55,.5),(-1.75,.5))] for z in (1.24,1.27)],'2f5f77')
    q.block(1.12,0,.82,.36,.6,.3,'f4f1e8')
    quadro(Eixos(q,1.31,0,0,pi/2),0,0.,.74,.5,.2,'cool')
    for u in (-1.35,-.85,-.35,.2,.72):
        for v in (-.24,.22):
            if sorte.random() < .8:
                pessoa(Eixos(q,u,v,.68,sorte.choice((0.,pi/2,-pi/2))),.4,sentada=sorte.random() < .6)
    q.tube((-2.12,0,.34),(-2.2,0,.86),.012,'Guarda',n=5)
    for i,m in enumerate(('3f8f57','c8443c')):
        q.face([(-2.2-.13*i,.0,.62),(-2.33-.13*i,.02,.61),(-2.33-.13*i,.02,.83),(-2.2-.13*i,0.,.84)],m)


for nome,fn,(x,d,a),l,b,forca,mais in (
        ('Barca serrana',barca_serrana,(-4.6,-20.6,radians(-9.)),3.7,.2,.5,{}), ('Barco de passeio',barco_de_passeio,(-13.6,-14.4,radians(4.)),4.6,.25,.6,{}),
        ('Oito com timoneiro',oito,(-.6,-13.2,radians(186.)),3.5,.05,.35,{}), ('Oito com timoneiro',oito,(10.8,-14.6,radians(197.)),3.5,.05,.35,dict(cor='e9c14a',camisa='f3efe6')),
        ('Barco a remos',barco_a_remos,(1.6,-22.6,radians(152.)),1.2,.3,.25,{}), ('Barco a remos',barco_a_remos,(-9.9,-23.4,radians(24.)),1.2,.3,.25,dict(cor='b8443a')), ('Barco a remos',barco_a_remos,(15.6,-16.3,radians(60.)),1.2,.3,.2,dict(cor='5d8c66'))):
    p = city_parts()
    fn(Eixos(p,*a_flutuar(x,d,a,l,b,forca)),**mais)
    p.draw(nome,0,0,0)
mondego()

# --- What stands in the park -----------------------------------------------------------------------------------------
group('12  •  No parque')
mobilia = city_parts()


def no_parque(x, d, volta=0., z=None, k=1.):
    return Eixos(mobilia,x,d,relva(x,d) if z is None else z,volta,k)


def banco(x, d, volta):
    q = no_parque(x,d,volta)
    for i in range(3):
        q.block(0,-.07+.075*i,.2,.82,.055,.022,'Tábua')
    for i in range(2):
        q.block(0,.12+.015*i,.3+.1*i,.82,.02,.065,'Tábua')
    for s in (-1,1):
        q.block(s*.33,.02,.1,.03,.2,.2,'Ferro')
        q.tube((s*.33,.11,.1),(s*.33,.15,.44),.012,'Ferro',n=4)
    livre.reserve(x,d,1.,.5,volta,fixed=True)


def mesa(q, u, v, toldo, k=1.):
    """A café table under a parasol, with its chairs."""
    q = Eixos(q,u,v,0.,0.,k)
    lathe(q,0,0,[(0.,.1),(.02,.1),(.03,.015),(.33,.015),(.34,.2),(.36,.2)],'Guarda',9)
    q.vertical(0,0,.3,1.02,.014,'Tábua',n=5)
    lathe(q,0,0,[(.84,.58),(.87,.58),(1.06,.03)],toldo,8,pi/8)
    for i in range(3):
        a = tau*i/3+u
        c = Eixos(q,.36*cos(a),.36*sin(a),0.,a)
        c.block(0,0,.17,.17,.17,.02,'Tábua')
        c.block(.08,0,.29,.015,.17,.2,'Tábua')
        for s in (-1,1):
            c.block(.06*s,0,.08,.014,.15,.16,'Ferro')


def quiosque(x, d, volta):
    """An eight-sided kiosk with a bell-shaped roof, and its tables."""
    q = no_parque(x,d,volta)
    lathe(q,0,0,[(-.2,1.75),(.05,1.75)],'Pedra Ançã',20)
    q = Eixos(q,0,0,.05)
    lathe(q,0,.25,[(0.,.56),(.44,.56),(.46,.62),(.5,.62)],'Porta verde',8,pi/8)
    lathe(q,0,.25,[(.5,.46),(1.1,.46)],'honey',8,pi/8)
    for i in range(8):
        a = tau*i/8+pi/8
        q.vertical(.54*cos(a),.25+.54*sin(a),.46,1.14,.024,'Porta verde',n=5)
    lathe(q,0,.25,[(1.1,.62),(1.14,.78),(1.18,.78),(1.26,.56),(1.36,.36),(1.52,.2),(1.62,.13),(1.66,.15),(1.7,.05),(1.86,.0)],'Porta verde',16,pi/16)
    for i in range(16):
        a = tau*(i+.5)/16
        q.face([(.79*cos(a-.19),.25+.79*sin(a-.19),1.15),(.79*cos(a+.19),.25+.79*sin(a+.19),1.15),(.8*cos(a),.25+.8*sin(a),1.05)],'Caixilho')
    for i,(u,v) in enumerate(((-1.15,-.5),(-.3,-1.1),(.75,-.95),(1.25,-.05))):
        mesa(q,u,v,('b8443a','f3eee0','b8443a','f3eee0')[i],.9)
    pessoa(Eixos(q,0,-.02,0.,-pi/2),.5,'f3eee0')
    livre.reserve(x,d,3.6,3.6,volta,fixed=True)


def baloicos(x, d, volta):
    """The playground: sand, swings at rest, a slide, a climbing dome and springers."""
    q = no_parque(x,d,volta)
    rings(q,[[(r*1.25*cos(tau*i/26),r*sin(tau*i/26),z) for i in range(26)] for r,z in ((2.3,-.2),(2.3,.03))],'Cantaria')
    rings(q,[[(r*1.25*cos(tau*i/26),r*sin(tau*i/26),z) for i in range(26)] for r,z in ((2.22,.0),(2.22,.036))],'Areia')
    q = Eixos(q,0,0,.036)
    for u in (-2.25,-.75):                                    # swings
        for s in (-1,1):
            q.tube((u,.55+s*.32,0),(u,.55,1.1),.026,'c8443c',n=6)
    q.tube((-2.35,.55,1.1),(-.65,.55,1.1),.026,'c8443c',n=6)
    for u in (-1.86,-1.14):
        for s in (-1,1):
            q.tube((u+s*.1,.55,1.09),(u+s*.1,.55,.26),.006,'Ferro',n=3)
        q.block(u,.55,.25,.25,.11,.025,'2f3a44')
    pessoa(Eixos(q,-1.14,.55,.17,-pi/2),.34,'e7b548',sentada=True)
    g = Eixos(q,1.35,.5,0.,radians(200.))                     # the slide on its tower
    for a in (-.22,.22):
        for c in (-.22,.22):
            g.vertical(a,c,0,1.2,.026,'3f74a4',n=6)
    g.block(0,0,.62,.5,.5,.04,'Tábua')
    rings(g,[[(-.32,-.32,1.2),(.32,-.32,1.2),(.32,.32,1.2),(-.32,.32,1.2)],[(-.02,-.02,1.52),(.02,-.02,1.52),(.02,.02,1.52),(-.02,.02,1.52)]],'e7b548')
    pontos = [(.24,.64),(.6,.46),(1.,.2),(1.25,.1),(1.5,.09)]
    for (a,h),(c,k) in zip(pontos,pontos[1:]):
        g.face([(a,-.15,h),(c,-.15,k),(c,.15,k),(a,.15,h)],'e7b548')
        for s in (-1,1):
            g.tube((a,s*.16,h+.05),(c,s*.16,k+.05),.022,'c8443c',n=5)
    for i in range(6):
        g.block(-.24,0,.1*i+.08,.02,.36,.022,'c8443c')
    pessoa(Eixos(g,0,0,.64,0.),.33,'c94f45')
    for i,(u,v,m) in enumerate(((.2,-1.1,'5d8c66'),(.95,-1.25,'e58a34'),(-.6,-1.2,'3f74a4'))):                 # springers
        q.vertical(u,v,0,.16,.05,'Ferro',n=7)
        q.block(u,v,.2,.36,.1,.09,m)
        q.tube((u+.16,v,.22),(u+.22,v,.38),.045,m,.04,6)
    pessoa(Eixos(q,.2,-1.1,.2,0.),.33,'e58fae',sentada=True)
    livre.reserve(x,d,6.2,5.,volta,fixed=True)


def trapiche(x, d, volta):
    """A wooden landing stage with rowing boats and pedal boats."""
    q = Eixos(mobilia,x,d,-.2,volta)
    for i in range(20):
        q.block(-.35+.2*i,0,0,.18,.86,.04,'Tábua')
    for u in (.4,1.5,2.6,3.5):
        for s in (-1,1):
            q.vertical(u,s*.4,-.9,.22,.035,'Casca',n=6)
    q.block(3.05,0,-.002,1.4,2.7,.045,'Tábua')
    for i,(u,v,t,cor) in enumerate(((1.2,-.92,.1,'c8443c'),(1.95,-.98,-.05,'e7b548'),(1.15,.95,-.1,'3f74a4'),(1.95,.98,.08,'5d8c66'))):
        gaivota(Eixos(mobilia,*q.ponto(u,v)[:2],AGUA+.02,volta+t),cor)
    for u,v,cor in ((3.3,-1.72,'c94f45'),(3.35,1.75,'3f7f9f')):
        barco_a_remos(Eixos(mobilia,*q.ponto(u,v)[:2],AGUA,volta+radians(4.)),1.2,cor,False)


def coreto(x, d):
    """The bandstand of the park across the water."""
    q = Eixos(mobilia,x,d,chao(x,d))
    lathe(q,0,0,[(-.2,.62),(.2,.62),(.22,.66),(.25,.66)],'Pedra Ançã',8,pi/8)
    for i in range(8):
        a = tau*i/8+pi/8
        q.vertical(.54*cos(a),.54*sin(a),.25,.92,.018,'Porta verde',n=5)
    lathe(q,0,0,[(.9,.6),(.94,.72),(.98,.72),(1.12,.4),(1.2,.16),(1.24,.18),(1.3,.04),(1.42,0.)],'c4583f',8,pi/8)
    livre.reserve(x,d,1.5,1.5,fixed=True)


def santa_clara_velha(q):
    """The Gothic convent that the river drowned: three naves with buttresses, lancets, a rose window and a stump of a tower."""
    m, w, l, H = 'Pedra dourada', 4.6, 1.9, 1.55
    q.block(0,0,(H-.8)/2,w,l,H+.8,m)
    duas_aguas(q,w,l,H,.42,'Telha velha',m,.08)
    for k,f,span,y in lados(q,w,l):
        n = 6 if k in (0,2) else 1
        for i in range(n+1):
            f.block((i/n-.5)*(span-.16),y-.1,.5,.17,.24,1.8,ANCA)
            rings(f,[[((i/n-.5)*(span-.16)+a,b,z) for a,b in ((-.085,y-c),(.085,y-c),(.085,y),(-.085,y))] for c,z in ((.22,1.4),(.02,1.56))],ANCA)
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.16)
            if k in (0,2):
                janela_alta(f,u,y,.42,.16,.82,'Sombra',arco=True,frontao=False,k=.8)
            else:
                for r,o,c in ((.4,.02,'Cantaria'),(.32,.026,'Sombra')):
                    f.face([(r*cos(tau*j/18),y-o,1.12+r*sin(tau*j/18)) for j in range(18)],c)
                for j in range(6):
                    a = pi*j/6
                    f.face([(e*.32*cos(a)-g*sin(a)*.012,y-.031-.001*j,1.12+e*.32*sin(a)+g*cos(a)*.012) for e,g in ((-1,-1),(1,-1),(1,1),(-1,1))],'Cantaria')
                portal(f,0.,y-.03,-.1,.3,.6,m,3)
    t = Eixos(q,1.75,.35)
    t.block(0,0,1.2,.8,.8,2.6,m)
    for _,f,span,y in lados(t,.8,.8):
        janela_alta(f,0,y,1.98,.18,.32,'Sombra',arco=True,frontao=False,k=.8)
    rings(t,[[(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z)] for a,z in ((.46,2.5),(.46,2.56),(.02,2.86))],'Telha velha')
    for u,v,a,h in ((-1.6,-1.9,1.7,.24),(-.2,-1.9,.9,.42),(1.5,-1.95,1.4,.2),(-2.3,-2.6,.1,.3),(-.9,-3.2,2.4,.18),(1.2,-3.3,1.1,.3)):                     # what is left of the cloister
        q.block(u,v,h/2-.2,a,.16,h+.4,m)


quiosque(3.1,-37.9,radians(-12.))
baloicos(-10.9,-38.6,radians(8.))
trapiche(-.2,float(praia(-.2))-.5,radians(82.))
coreto(6.6,float(margem(6.6))+1.05)
b = city_parts()
RUINA = (15.4,-36.6,radians(-20.))
santa_clara_velha(Eixos(b,RUINA[0],RUINA[1],relva(*RUINA[:2])-.05,RUINA[2]))
b.draw('Santa Clara-a-Velha',0,0,0)
livre.reserve(*RUINA[:2],5.4,3.2,RUINA[2],fixed=True)
livre.reserve(*ao_lado(*RUINA,-2.6),5.4,2.6,RUINA[2],fixed=True)
for via,o,passo,inicio in ((MARGEM_VIA,.78,4.1,1.6),(SAIBROS[1][0],.66,5.2,3.),(SAIBROS[3][0],.66,4.4,2.)):
    for x,d,a in passos(via,passo,inicio):
        if not 5.4 < x < 12.:
            banco(*ao_lado(x,d,a,-o),a+pi)
for i,(x,d,a) in enumerate(passos(MARGEM_VIA,5.3,3.4)+passos(SAIBROS[1][0],6.,1.)):
    if not 5.6 < x < 12.:
        x, d = ao_lado(x,d,a,.7)
        candeeiro(no_parque(x,d),0,0,0,1.75,watts=130. if i % 2 == 0 and abs(x) < 17. else 0.)
        livre.reserve(x,d,.3,.3,fixed=True)
for i,(x,d,a) in enumerate(passos([v[:2] for v in VIA],6.2,3.2)):
    x, d = ao_lado(x,d,a,1.22*(1 if i % 2 else -1))
    candeeiro(Eixos(mobilia,x,d,float(altura_estrada(6.2*i+3.2))+.04,a+(-pi/2 if i % 2 else pi/2)),0,0,0,2.,.32,130. if i < 5 else 0.)

# The serenade: students in their capes round two guitars, and those who listen.
SERENATA = (-2.7,-36.9)
b = city_parts()
for u,v,a,mais in ((-.52,.12,-62.,dict(instrumento='guitarra')), (.5,.1,-112.,dict(instrumento='viola')), (-.02,.36,-90.,{}), (-1.02,.34,-58.,dict(saia=True,fitas=6)), (.98,.36,-124.,dict(fitas=7)),
                   (-1.42,-.12,-34.,dict(saia=True,h=.63)), (1.4,-.1,-146.,dict(saia=True,fitas=5,h=.63)), (.48,.62,-98.,dict(h=.69)), (-.5,.64,-80.,dict(h=.68,fitas=4))):
    x, d = SERENATA[0]+1.2*u, SERENATA[1]+1.2*v
    estudante(Eixos(b,x,d,relva(x,d)+.004,radians(a)),1.2*mais.pop('h',.66),**mais)
for x,d,a,mais in ((3.6,-34.55,190.,dict(saia=True,fitas=5)), (3.25,-34.6,5.,dict(fitas=6)), (-7.3,-31.5,20.,dict(fitas=5)), (-7.0,-31.15,215.,dict(saia=True))):          # others on their way along the river
    estudante(Eixos(b,x,d,relva(x,d)+.02,radians(a)),.6,**mais)
b.draw('Estudantes de capa',0,0,0)
livre.reserve(*SERENATA,4.8,3.8,fixed=True)
for u,v,a,mais in ((-2.1,-1.5,40.,dict(sentada=True,cor='f2ead9')), (-1.7,-1.7,55.,dict(sentada=True,saia='c94f45')), (.3,-1.85,92.,dict(sentada=True,cor='3f6fa3')), (.72,-1.8,100.,dict(sentada=True,saia='e7b548')), (2.2,-1.2,140.,dict(cor='5d8c66')), (2.6,-1.0,150.,dict(saia='8a5a86'))):
    x, d = SERENATA[0]+u, SERENATA[1]+v
    alguem(x,d,radians(a),.52,z=relva(x,d)-(.1 if mais.get('sentada') else 0.),**mais)
b = city_parts()
for x,d,a,m in ((-4.6,-38.5,.2,'c8443c'), (-2.2,-38.75,-.1,'3f74a4'), (-7.0,-39.6,.5,'e7b548'), (2.0,-43.4,.3,'5d8c66'), (-12.4,-45.6,-.3,'c8443c')):               # rugs on the grass
    q = Eixos(b,x,d,relva(x,d)+.03,a)
    q.block(0,0,0,1.,.72,.02,m)
    for u in (-.28,0.,.28):
        q.block(u,0,.002,.06,.722,.02,'f3eee0')
    lathe(q,.3,.18,[(.01,.09),(.1,.11),(.11,.1)],'c39a5c',9)
b.draw('Mantas',0,0,0)
for x,d,mais in ((-7.15,-39.5,dict(sentada=True,cor='f2ead9')), (-6.75,-39.75,dict(sentada=True,saia='c94f45')), (1.85,-43.5,dict(sentada=True)), (2.2,-43.3,dict(sentada=True)), (-12.6,-45.6,dict(sentada=True)), (-12.1,-45.5,dict(sentada=True,saia='3f6fa3'))):
    alguem(x,d,h=.5,z=relva(x,d)-.08,**mais)
for via,o,s,sentido,mais in ((MARGEM_VIA,.1,6.4,1,{}),(MARGEM_VIA,-.15,6.9,1,dict(saia='c94f45')),(MARGEM_VIA,.18,12.6,-1,dict(saco=True)),(MARGEM_VIA,-.1,17.6,1,dict(cor='e7b548')),(MARGEM_VIA,.15,18.1,1,dict(saia='2f4157')),(MARGEM_VIA,-.2,24.2,-1,{}),(MARGEM_VIA,.12,30.6,1,dict(saco=True,cor='3f6fa3')),
                             (SAIBROS[1][0],.1,5.,1,{}),(SAIBROS[1][0],-.12,14.2,-1,dict(saia='5d8c66')),(SAIBROS[1][0],.14,14.7,-1,{}),(SAIBROS[1][0],0.,28.4,1,dict(cor='c94f45')),(SAIBROS[2][0],.08,4.6,1,{}),(SAIBROS[2][0],-.1,9.4,-1,dict(saia='e58fae')),(SAIBROS[3][0],.05,3.,1,{}),(SAIBROS[3][0],-.12,9.2,-1,dict(cor='f6f3ec')),(SAIBROS[3][0],.1,15.4,1,{})):
    x, d, a = passos(via,1e4,s)[0]
    alguem(*ao_lado(x,d,a,o),a+(0. if sentido > 0 else pi),.52,**mais)
for x,d,h,mais in ((-8.4,-36.7,.5,dict(cor='3f6fa3')), (-8.1,-37.3,.5,dict(saia='f6f3ec',cor='c94f45')), (-12.9,-41.6,.5,{}), (-13.3,-41.2,.34,dict(cor='e7b548')), (-9.6,-41.4,.33,dict(cor='5d8c66')), (.35,-28.9,.5,{}), (-.25,-26.2,.48,dict(cor='f2ead9')), (.1,-25.4,.48,dict(saia='c94f45')),
                   (13.2,-33.6,.48,{}), (13.6,-33.2,.48,dict(saia='e7b548')), (17.6,-39.8,.48,dict(cor='f2ead9')), (8.3,-46.3,.5,{}), (7.9,-46.9,.5,dict(saia='3f6fa3'))):
    alguem(x,d,h=h,z=-.16 if -28.5 < d < -25. else None,**mais)
for s,o,m in ((9.6,.1,'c94f45'),(21.4,-.12,'f2ead9')):         # cyclists on the river path
    x, d, a = passos(MARGEM_VIA,1e4,s)[0]
    q = no_parque(*ao_lado(x,d,a,o),a,k=.92)
    for u in (-.27,.27):
        q.tube((u,-.012,.17),(u,.012,.17),.165,'Ferro',n=16)
        q.tube((u,-.014,.17),(u,.014,.17),.14,'8b8f8c',n=16)
    for p,r in (((-.27,0,.17),(-.1,0,.42)),((-.1,0,.42),(.2,0,.44)),((.2,0,.46),(.27,0,.17)),((-.27,0,.17),(.0,0,.16)),((.0,0,.16),(.2,0,.42)),((0.,0,.16),(-.1,0,.46))):
        q.tube(p,r,.014,'3f74a4',n=5)
    q.block(-.11,0,.48,.14,.07,.03,'Ferro')
    q.tube((.2,-.14,.54),(.2,.14,.54),.012,'Ferro',n=4)
    for t in (-1,1):
        q.tube((-.1,t*.04,.5),(.08,t*.05,.36),.035,'2f3a4a',.03,5)
        q.tube((.08,t*.05,.36),(.0+t*.03,t*.05,.12),.028,'2f3a4a',.022,5)
        q.tube((.0,t*.08,.8),(.19,t*.11,.56),.022,m,.018,4)
    q.tube((-.1,0,.48),(.02,0,.84),.062,m,.075,7)
    q.vertical(.05,0,.84,.98,.045,sorte.choice(PELE),.05,7)
    lathe(q,.05,0,[(.95,.07),(1.0,.065),(1.04,.02)],'e7b548',7)
for x,d,a in ((-3.4,-27.9,.4),(-3.0,-28.15,.9),(-3.7,-28.3,-.2),(-2.6,-27.6,2.6),(4.,-27.7,2.9),(4.4,-27.4,2.5),(-16.2,-27.6,.3),(-15.8,-27.9,.6)):                                                  # ducks
    q = Eixos(mobilia,x,d,AGUA+.005,a)
    lathe(q,0,0,[(-.02,.05),(.03,.075),(.07,.05),(.085,.01)],sorte.choice(('8a7358','6d6a62','d9d2c0')),8,stretch=.62)
    q.tube((.055,0,.06),(.085,0,.125),.022,'3f6b4c',.024,6)
    q.tube((.09,0,.125),(.13,0,.12),.012,'e0a13a',.008,4)
for x in np.arange(-26.,25.,.62):                             # on the promenade above the quay
    if vento.random() < .55 and not .1 < x < 2.:
        alguem(x,float(margem(x))+vento.uniform(.42,.62) if vento.random() < .6 else float(margem(x))+1.12,vento.choice((0.,pi)),.3,z=CAIS+.02,saia=vento.choice((None,None,'c94f45','f2ead9')))
for x,d,r,n,h in ((.55,-5.45,1.3,13,.3), (-7.6,2.6,1.3,14,.29), (-5.2,1.1,.8,7,.28), (-15.6,-6.2,1.9,12,.3), (3.6,-4.4,1.4,6,.29), (-3.4,-2.6,.6,4,.28), (-2.4,8.3,.8,4,.27)):
    for i in range(n):                                        # on the squares
        a, k = 2.4*i, r*sqrt((i+.8)/n)
        if k > .75 or r < 1.:
            alguem(x+k*cos(a),d+.6*k*sin(a),h=h,saia=vento.choice((None,None,'c94f45','3f6fa3')))
for u,v in ((8.0,3.4),(7.8,4.6),(7.7,5.9),(7.4,7.1),(6.9,4.2),(5.7,3.6),(5.2,5.8),(6.9,7.4),(6.1,6.8)):                             # in the courtyard of the university
    x, d, z = ESCOLAS.ponto(u-.3,v,0.)
    if u % 1. < .75:
        estudante(Eixos(gente,x,d,z,vento.uniform(0,tau)),.27)
    else:
        alguem(x,d,h=.26,z=z)
for u,v in ((-.42,-.5),(.4,-.5),(.5,.2)):                      # and up on the tower
    alguem(*ESCOLAS.ponto(u,v)[:2],h=.21,z=ESCOLAS.ponto(0,0,6.28)[2])
gente.draw('Pessoas',0,0,0)
for i,x in enumerate(np.arange(-25.5,25.,2.35)):               # lamps along the quay and on the squares
    if not -.2 < x < 1.9:
        candeeiro(Eixos(mobilia,x,float(margem(x))+.3,CAIS+.04),0,0,0,.72,watts=36. if i % 2 else 0.)
for x,d,w in ((-.35,-5.9,14.), (1.5,-4.5,14.), (-6.7,1.3,12.), (-8.9,2.9,12.), (-4.1,1.5,9.), (-5.75,6.1,8.), (-2.7,7.7,8.), (2.25,-.4,7.), (7.35,1.5,8.), (-13.,-6.1,0.), (-18.,-6.4,0.), (4.6,4.2,7.), (9.4,4.9,8.), (12.6,3.,8.), (-10.4,2.2,8.), (-16.6,4.6,9.), (17.4,3.1,8.)):
    candeeiro(Eixos(mobilia,x,d,chao(x,d)-.02),0,0,0,.68,watts=2.2*w)
mobilia.draw('Mobiliário do parque',0,0,0)

# --- Planting by the river -------------------------------------------------------------------------------------------
group('13  •  Árvores')
for x,d,h in ((-19.6,-33.5,5.6), (-18.2,-32.6,5.1), (-17.,-33.9,5.8), (-15.8,-32.9,5.), (-20.9,-34.8,5.2), (-14.6,-34.2,5.3), (-22.4,-33.4,5.5), (17.9,-28.4,4.6), (19.2,-27.2,5.), (20.4,-25.6,4.5)):
    livre.reserve(x,d,.5,.5,fixed=True)
    choupo(x,d,relva(x,d),h)
for x,d,h,lean in ((-9.3,-29.4,3.,.12), (-13.2,-30.1,3.3,-.1), (4.6,-28.7,2.3,-.1), (12.9,-26.6,3.,.1)):
    livre.reserve(x,d,.7,.7,fixed=True)
    salgueiro(x,d,relva(x,d),h,lean)
for x,d,h,esp,largo in ((-16.6,-47.,4.6,'platano',1.05), (-20.,-42.,4.2,'platano',1.), (-9.6,-49.,4.2,'platano',1.), (-14.6,-54.5,4.8,'azinho',1.), (16.3,-47.4,4.4,'platano',1.05), (20.,-42.4,4.2,'azinho',1.), (6.6,-52.5,3.9,'platano',1.), (1.6,-54.,4.2,'azinho',1.), (-22.4,-49.6,4.6,'azinho',1.),
                        (18.4,-53.6,4.6,'platano',1.), (9.2,-59.4,4.6,'platano',1.), (-7.4,-60.,4.6,'platano',1.), (22.6,-35.,4.,'platano',1.), (23.6,-49.,4.6,'platano',1.), (-24.4,-57.,5.,'platano',1.), (-18.4,-61.,5.,'platano',1.), (3.8,-62.,4.8,'azinho',1.), (24.2,-60.,5.,'azinho',1.)):
    plantar(x,d,h,esp,.5,largo=largo,ramos=70,n=13,folha=.6)
for x,d,h in ((-7.2,-42.6,.7), (-7.9,-42.2,.55), (6.4,-41.2,.6), (6.9,-42.1,.75), (5.9,-33.4,.55), (-14.2,-37.2,.6), (12.6,-39.4,.7), (13.2,-41.6,.6), (-5.6,-46.6,.6), (.8,-46.,.7), (1.5,-46.5,.55)):
    plantar(x,d,h,'moita',.25,flor=FLORES if vento.random() < .6 else None)
for x in np.arange(-24.,27.,.42):                             # reeds and sedge along the water
    if not (-1.4 < x < 1.2 or 5. < x < 9.6) and vento.random() < .8:
        d = float(praia(x))-.72+vento.uniform(-.22,.12)
        for _ in range(9):
            a, c, k = x+vento.uniform(-.2,.2), d+vento.uniform(-.14,.14), vento.uniform(.2,.46)
            raiz, w = xyz(a,c,AGUA-.04), xyz(1,vento.uniform(-.6,.6),0)*.018
            folhas.face([raiz-w,raiz+w,raiz+up*k+xyz(vento.uniform(-.08,.16)*k,vento.uniform(-.1,.1)*k,0)],vento.choice((2,3,4,6,9,10)))
troncos.draw('Crown clusters • troncos',0,0,0)
ob = folhas.flush('Crown clusters')
ob['breeze'] = .3

# --- Light -----------------------------------------------------------------------------------------------------------
group('14  •  Luzes')
HORAS_DOS_FOCOS = dict(night=1.,dusk=.8,evening=.1,dawn=.3,day=0.)


def foco(nome, p, alvo, watts, tamanho=.4, tom='ffcc90'):
    """A floodlight from p towards alvo. It is off by day."""
    ob = lamp(nome,xyz(*p),watts,tamanho,tom,xyz(*alvo))
    for frame,phase in moments:
        key(ob.data,'energy',watts*HORAS_DOS_FOCOS[phase],frame)


for p,w in LUZES:
    lamp('Candeeiro',xyz(*p),w,.06,'ffc27a').visible_glossy = False                                           # the lanterns are mirrored, not the lights in them
E_ = ESCOLAS.ponto
for (u,v,w),(a,b,c),watts in (((-1.9,-2.6,1.2),(-.2,-.7,4.4),46.), ((1.8,-2.6,1.2),(.2,-.7,4.6),46.), ((0.,-.2,4.05),(0.,.1,5.),5.), ((4.6,-1.9,-.3),(4.6,0.,1.4),30.), ((7.,-1.9,-.3),(6.8,0.,1.4),30.), ((-3.,-1.9,.0),(-3.,0.,1.2),20.), ((3.8,4.6,.4),(3.6,8.,1.6),22.), ((8.6,2.,.4),(7.9,1.2,1.4),14.)):
    foco('Universidade • foco',E_(u,v,w),E_(a,b,c),watts)
for (x,d,z),(a,b,c),watts in (((-5.4,.6,2.6),(-4.8,2.1,3.6),16.), ((-7.8,1.8,1.3),(-7.75,4.2,2.3),18.), ((-4.9,13.2,6.4),(-4.9,15.,7.4),14.), ((10.6,11.,5.6),(10.9,12.6,6.2),12.), ((-1.9,-6.3,.6),(-1.75,-5.4,2.),9.), ((-15.6,-6.4,.6),(-15.6,-4.6,1.5),12.), ((13.2,-39.8,.3),(14.8,-37.6,1.2),20.)):
    foco('Monumentos • foco',(x,d,z),(a,b,c),watts)
for t in (.2,.5,.8):
    x, d, a, l = eixo(*PEDONAL)
    lamp('Ponte Pedro e Inês • luz',xyz(PEDONAL[0][0]+t*(PEDONAL[1][0]-PEDONAL[0][0]),PEDONAL[0][1]+t*(PEDONAL[1][1]-PEDONAL[0][1]),1.45),7.,.1,'ffd9a0')
lamp('Quiosque • luz',xyz(3.1,-39.6,1.1),34.,.12,'ffc27a')
