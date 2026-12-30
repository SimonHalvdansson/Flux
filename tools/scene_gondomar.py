"""Gondomar. The Casa Branca of Gramido on the Douro, from above the river towards the east-south-east (bearing 110 degrees).

The viewer hovers off Valbom, a few kilometres above Porto, and looks upstream. North lies to the left: the manor of the
Convention of 1847 with its tall house of 1802, which has long balconies to the river, and the older two-storey wing with
an outside stair and a porch on granite columns. The south bank with Avintes follows on the right, and between the two the
river winds up to the dam of Crestuma-Lever and the quartzite ridges of the Serras do Porto.
Moved to fit the frame: Monte Crasto (bearing 52 degrees) stands some 50 degrees further left, the arena (64) 35, always
to the right of the hill. The parish church of Valbom, whose front looks west here as it should, lies north-north-west,
behind the viewer. The dam (134) belongs 20 degrees further right. The river makes one bend more than it has, so the
quay and the river front of the manor turn some 55 degrees towards the viewer. Nothing changes banks. Which end of the
house the old wing stands at is an assumption, and the gold filigree heart on its lookout is an invention.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from hillside import TreeSpan, aim_camera, color, foliage, key, moments

tilt, reach = radians(15.), 200.
aim_camera(xyz(-.5,-reach*cos(tilt),2.+reach*sin(tilt)),15.,480.)
sc['orbit_target'] = tuple(xyz(-.5,-3.,2.))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour

sorte = Random(1847)

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Cal','fdf9f0','e6dfd1'), ('Reboco branco','f7f1e4','dcd2c0'), ('Reboco creme','f1e2c4','d6c098'), ('Reboco ocre','e6bd6e','c4964a'),
        ('Reboco amarelo','f3d896','d6b567'), ('Reboco rosa','e4b19b','c58d76'), ('Reboco azul','b3cad6','8ba9b9'), ('Reboco verde','c0cca8','9aaa80'),
        ('Reboco cinza','d3cec4','aea79b'), ('Reboco grená','ad5a48','87402f'), ('Cantaria','bfb7a9','978d7f'), ('Cantaria escura','9b9386','766e63'),
        ('Lajes','cfc6b6','aaa090'), ('Asfalto','7b7874','62605d'), ('Saibro','dcc9a4','bda57c'), ('Areia','e6d3ab','c8b083'), ('Terra','8b6a49','68492f'),
        ('Betão','c3beb4','9f998f'), ('Basalto','6e6964','56514d')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade,course in (('Calçada','b5aa9a','8d8375',.13), ('Calçada clara','d6ccbb','b5aa98',.13), ('Granito','aaa193','7f766a',.2), ('Muralha','a1988a','766d61',.24)):
    city_bond(surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.016)),True,course=course)
for name,tone,shade in (('Telha','c06a3f','8b482c'), ('Telha nova','cd7f4b','9a5733'), ('Telha velha','a4603f','734029'), ('Telha clara','c8925f','94643f'),
                        ('Telha escura','8a5740','5e3a2b')):
    city_pantiles(name,tone,shade)
for name,tone,shade in (('Pinho','c79a63','99703f'), ('Tábuas','a98d6d','7f6649'), ('Mogno','8a4f30','5f321d'), ('Breu','3d302a','261d19')):
    surface(name,tone,.68,texture=(shade,(4.,4.,.9),.01))
surface('Ferro','2d3432',.45,.45)
surface('Zinco','a9b1b4',.45,.35,('858e93',(1.2,1.2,1.8),.006))
surface('Caixilho','f8f5ec',.5)
surface('Porta verde','2f5a45',.55)
surface('Porta','6c4430',.6)
surface('Ouro','f4b63f',.3,.55,('d98a1c',(3.,3.,3.),.004))
surface('Lanterna','ffd99c',.3,glow=2.8)
surface('Casco branco','f7f6f1',.35)
surface('Vidro barco','3b5563',.16,.35)
surface('Lona','f4ead3',.8)
surface('Rede','c9b48a',.9)
surface('Rede verde','6f9a86',.9)
surface('Laranja','ee7a33',.6)
surface('Espuma','f4f9f7',.5)
surface('Espuma leve','cfe0dc',.5)
surface('Espuma fina','9dbcb2',.5)
vidros = ('cool','smoke','cool','curtain','cool','honey','smoke','curtain','amber','cool')


def azulejo(name, tone, shade, figure, size=.17):
    """A tiled house front. Small diamonds repeat over the whole wall."""
    g = bd._Graph(surface(name,tone,.34,texture=(shade,(1.9,2.1,1.7),.004)))
    at = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position'])
    along = g.math('ADD',at.outputs[0],at.outputs[1])
    turned = g.node('VectorRotate',g.node('CombineXYZ',along,at.outputs[2],.31).outputs[0],rotation_type='Z_AXIS')
    turned.inputs['Angle'].default_value = pi/4
    check = g.node('TexChecker',turned.outputs[0])
    check.inputs['Scale'].default_value = 1/size
    base = g.bs.inputs['Base Color']
    g.set(base,g.blend(check.outputs['Fac'],base.links[0].from_socket,color(figure)))
    return name


azulejos = [azulejo(*row) for row in (('Azulejo azul','e2e9ea','c5d3da','8dafc7'), ('Azulejo cobalto','b1c6d6','90acc1','5e86aa'),
                                      ('Azulejo verde','d2dfc8','b0c4a5','86a98a'), ('Azulejo mel','f1e0b2','dcc286','d8ad60'))]


def pedra_seca(name, a, b, junta, size=.15):
    """Dry-stone masonry, drawn by the shader. The stones are cut out of space, so they run on round every corner."""
    g = bd._Graph(surface(name,a,.9))
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1/size,1/size,1.6/size),operation='MULTIPLY').outputs[0]
    stone = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    edge = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    joint = g.node('MapRange',edge,.02,.12,.8,0.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(joint,g.blend(stone.outputs[0],color(a),color(b)),color(junta)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .025
    g.set(bump.inputs['Height'],g.node('MapRange',edge,.0,.14,0.,1.).outputs[0])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


pedra_seca('Muro','b3a896','857b6c','5f574c')
pedra_seca('Enrocamento','a49b8c','746c5f','4c473f',.36)


# --- Geometry --------------------------------------------------------------------------------------------------------
class Lugar(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def ponto(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.ponto(*p) if isinstance(self.into,Lugar) else p

    def dentro(self, x, d):
        """Local metres of a point of the scene."""
        a, b = x-self.at[0], d-self.at[1]
        return (a*self.c+b*self.s)/self.k**2, (b*self.c-a*self.s)/self.k**2

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def disco(f, u, y, z, r, m, n=14):
    f.face([(u+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)],m)


def lados(q, w, l, all=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Lugar(q,0,0,0,k*pi/2)
        a, b = f.ponto(0,0), f.ponto(0,1)
        if all or b[1]-a[1] > .05*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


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


def paralela(points, o):
    """The line o metres to the left of a line, with mitred corners. o may change along the way."""
    n, out = len(points), []
    for i,p in enumerate(points):
        a, b = points[max(0,i-1)], points[min(n-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        k = o(p[1]) if callable(o) else o
        out.append((p[0]-(b[1]-a[1])/l*k,p[1]+(b[0]-a[0])/l*k))
    return out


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


def troco(line, d0, d1):
    """The part of a line between two depths."""
    return [p[:2] for p in line if d0 <= p[1] <= d1]


# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Vale do Douro')
vale = bd.City('Vale do Douro',1847,near=2.,far=106.,top=.431,level=0.,turn=.42,shrink=.3,cell=(8.,6.4),storey=.58,pitch=.36,
               street=.12,warp=.22,haze=(.02,.44),sky=.1,paint=60.,start=4.)
lens = vale.lens
_d = np.linspace(-92.,106.,500)
_z, _k = np.array([vale.base(d) for d in _d]), np.array([vale.size(d) for d in _d])


def ponto(u, topo):
    """The place on the valley floor that appears at u and topo in the frame."""
    a, b = -90., vale.far
    for _ in range(40):
        d = (a+b)/2
        a, b = (d,b) if lens.see(0.,d,vale.base(d))[1] > topo else (a,d)
    return u/lens.scale(d,vale.base(d)), d


# Both banks as they appear in the frame, from the viewer upstream.
NORTE = liso([ponto(*p) for p in ((-1.4,1.18),(-2.3,1.),(-4.,.9),(-6.4,.81),(-8.8,.74),(-9.9,.70),(-8.9,.672),(-5.6,.648),(-2.,.629),(1.6,.610),(4.,.592),(5.,.572),
                                  (4.9,.55),(4.1,.53),(2.9,.513),(1.8,.499),(1.,.487),(.7,.476),(1.,.466),(1.8,.457),(2.7,.449),(3.6,.442),(4.3,.4365),(4.6,.432))],.5)
SUL = liso([ponto(*p) for p in ((16.4,1.18),(17.6,1.),(17.9,.9),(17.,.81),(15.6,.73),(14.,.67),(12.8,.62),(11.6,.585),(10.6,.555),(9.5,.533),(8.1,.515),(6.6,.501),(5.4,.489),
                                (4.5,.478),(4.1,.468),(4.1,.459),(4.6,.451),(5.2,.4435),(5.6,.437),(5.7,.432))],.5)
ESTRADA = liso([(-8.5,-92.),(-8.6,-72.),(-8.7,-60.),(-9.6,-50.),(-11.4,-40.),(-14.2,-31.),(-16.2,-24.),(-16.6,-16.),(-14.9,-8.),(-11.,-1.6),(-6.,2.8),(-1.8,6.8),(-.4,12.),
                (-1.,20.),(-2.2,30.),(-3.,44.),(-2.,60.),(-.4,80.),(1.6,106.)],.5)
CAIS = 6.                                                           # depth at which the quay ends and the natural bank begins


def chao(d):
    return np.interp(d,_d,_z)


def medida(d):
    return np.interp(d,_d,_k)


def mini(d):
    """How much smaller houses, trees and people are drawn up the valley."""
    return exp(-.0165*max(0.,d+8.))


def _troncos(line, every=4):
    p = np.array([q[:2] for q in line[:-1:every]]+[line[-1][:2]])
    return p[:-1], p[1:]-p[:-1]


_linhas = {id(line): _troncos(line) for line in (NORTE,SUL,ESTRADA)}


def lado(line, x, d):
    """Distance from a line in metres, positive on its left for somebody who looks upstream. Takes numbers and arrays."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    p, w = _linhas[id(line)]
    a, b = x.reshape(-1,1)-p[:,0], d.reshape(-1,1)-p[:,1]
    t = np.clip((a*w[:,0]+b*w[:,1])/(w*w).sum(1),0.,1.)
    e, f = a-t*w[:,0], b-t*w[:,1]
    r = np.hypot(e,f)
    i = r.argmin(1)
    n = np.arange(len(i))
    side = np.where(w[i,0]*f[n,i]-w[i,1]*e[n,i] >= 0.,1.,-1.)
    return (side*r[n,i]).reshape(x.shape)


def an(line, d):
    """x of a bank at depth d."""
    return np.interp(d,[p[1] for p in line],[p[0] for p in line])


DEGRAU = .74                                                        # height of a terrace


def socalcos(d):
    """Where the south bank is terraced: 1 on the fields, 0 in the woods."""
    return suave((d+13.)/2.5)*(1.-suave((d-9.5)/2.5))+suave((d-19.)/2.)*(1.-suave((d-29.)/2.))


def encosta_sul(x, d):
    """The south bank before its terraces are cut."""
    k = medida(d)
    s = -lado(SUL,x,d)/k
    h = np.interp(d,(-60.,-30.,-14.,0.,8.,14.,20.,26.,34.,42.,52.,64.,80.,106.),(8.4,8.,7.4,7.,5.4,4.4,5.2,4.8,3.2,4.2,2.8,2.6,2.2,1.4))
    onda = .9*np.sin(.31*x+.17*d)+.7*np.sin(.53*x-.29*d+1.3)
    return h*suave((s-1.1)/17.)*(1.+.045*onda)


def relevo(x, d):
    """Height of the slopes above the valley floor, in metres of the foreground."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    k = medida(d)
    n, s, rua = lado(NORTE,x,d)/k, -lado(SUL,x,d)/k, lado(ESTRADA,x,d)/k
    h = np.interp(d,(-60.,-30.,-8.,4.,14.,24.,34.,46.,60.,80.,106.),(6.8,7.2,7.,6.4,4.8,3.2,3.4,4.,3.4,2.6,1.6))
    onda = .9*np.sin(.27*x-.21*d)+.7*np.sin(.47*x+.33*d+.8)
    norte = h*suave((rua-1.5)/19.)*(1.+.05*onda)+4.3*np.exp(-((x+8.4)/4.2)**2-((d-43.)/7.)**2)
    sul = encosta_sul(x,d)
    q = sul/DEGRAU
    t = q-np.floor(q)
    corte = DEGRAU*(np.floor(q)+.1*t+.9*suave((t-.8)/.2))
    cheio = suave((sul-.3)/.3)*suave((5.6-sul)/.6)*socalcos(d)
    sul = sul+(corte-sul)*cheio
    # Below the banks the ground dives under the water. The quay has a wall of its own.
    praia = suave((d-CAIS+1.)/3.)
    norte = norte-1.75*(1.-suave((n+.55-.75*(1.-praia))/np.where(praia > .5,1.7,.5)))
    sul = sul-1.75*(1.-suave((s+.5)/1.9))
    return np.where(n > s,norte,sul)-.05*(1.-suave((d-14.)/6.))


def altura(x, d):
    return chao(d)+relevo(x,d)*medida(d)


def boden(x, d):
    return float(altura(x,d))


vale.ground = boden


def crasto(x, d):
    """1 on the summit of Monte Crasto, falling to 0 around it."""
    return np.exp(-((np.asarray(x,float)+8.4)/4.2)**2-((np.asarray(d,float)-43.)/7.)**2)


def onda_larga(x, d):
    """A slow noise between -1 and 1 that decides between woods and fields."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    return .5*np.sin(.33*x+.11*d+1.1)+.3*np.sin(.19*d-.41*x)+.2*np.sin(.71*x+.37*d+2.)


def mata(x, d):
    """Where woods grow, from 0 to 1."""
    k = medida(d)
    n, s = lado(NORTE,x,d)/k, -lado(SUL,x,d)/k
    perto = suave((s-2.6)/1.6)*(1.-suave((d+13.5)/2.))                                  # the slope next to the viewer
    crista = suave((s-15.)/2.)*suave((d+13.5)/2.)*(1.-suave((d-34.)/4.))                 # above the terraces
    meio = suave((s-2.)/1.4)*np.maximum(suave((d-11.8)/1.5)*(1.-suave((d-18.6)/1.5)),0.)
    longe = suave((d-31.)/3.)*suave((onda_larga(x,d)+.02)/.22)*suave((np.maximum(n,s)-1.4)/1.)
    return np.clip(np.maximum.reduce([perto,crista,meio,longe,suave((crasto(x,d)-.12)/.16)]),0.,1.)


def praia(x, d):
    """Sand and shingle where the water meets the natural banks."""
    k = medida(d)
    n, s = lado(NORTE,x,d)/k, -lado(SUL,x,d)/k
    beira = .62+.3*np.sin(.55*d)+.16*np.sin(1.27*d+1.)
    return np.maximum((1.-suave((s-beira)/.22))*(s > -4.),(1.-suave((n-beira*.8)/.22))*(n > -4.)*(np.asarray(d) > CAIS+1.))


def encosta():
    """Grass and undergrowth, with the brown of bracken and fallen bark in it. Sand and woodland floor come from the mesh."""
    g = bd._Graph(surface('Encosta','76904b',.92))
    fine, wide = g.noise(1.,4.,(2.3,2.3,2.3)), g.noise(1.,2.,(.36,.36,.36))
    grass = g.blend(g.node('MapRange',fine,.3,.7).outputs[0],color('587838'),color('8fa658'))
    grass = g.blend(g.math('MULTIPLY',g.node('MapRange',wide,.5,.68).outputs[0],.55),grass,color('a69f5e'))
    def camada(nome):
        a = g.node('Attribute')
        a.attribute_name = nome
        return a.outputs['Fac']
    floor = g.blend(g.node('MapRange',fine,.35,.65).outputs[0],color('3f5a30'),color('66733f'))
    grass = g.blend(g.math('MULTIPLY',camada('mata'),.85),grass,floor)
    sand = g.blend(g.node('MapRange',fine,.35,.65).outputs[0],color('cdb88e'),color('ead9b4'))
    g.set(g.bs.inputs['Base Color'],g.blend(camada('praia'),grass,sand))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4, .05
    g.set(bump.inputs['Height'],fine)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    bd._fade(material('Encosta'),vale.haze,vale.sky)


encosta()


def terreno(name, norte, d0, d1, passo, n=116):
    m = round((d1-d0)/passo)
    D = np.repeat(np.linspace(d0,d1,m+1)[:,None],n+1,1)
    k, far = medida(D[:,0]), np.array([lens.reach(d) for d in D[:,0]])+3.+4.*(1.-suave((D[:,0]+24.)/12.))
    a, b = (lens.x-far,an(NORTE,D[:,0])+.7*k) if norte else (an(SUL,D[:,0])-.6*k,lens.x+far)
    t = np.linspace(0.,1.,n+1)
    # Finer near the water, where the terraces and the beach are.
    t = 1.-(1.-t)**1.3 if norte else t**1.3
    X = a[:,None]+(b-a)[:,None]*t
    points = [tuple(xyz(*p)) for p in zip(X.ravel(),D.ravel(),altura(X,D).ravel())]
    faces = [(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(m) for j in range(n)]
    ob = mesh(name,points,faces,'Encosta',True)
    for nome,valor in (('mata',mata(X,D)),('praia',praia(X,D))):
        ob.data.attributes.new(nome,'FLOAT','POINT').data.foreach_set('value',valor.ravel().astype(np.float32))


for norte in (True,False):
    terreno('Castle hill',norte,-72.,60.,.75)
    terreno('Valley • encosta',norte,60.,106.,1.5,90)

group('09  •  Douro')


def rio():
    """Deep green water. Ripples too short for the mesh go into the normal and draw out the reflections."""
    g = bd._Graph(material('Fjord'))
    a, b = g.nt.nodes['Color Ramp'].color_ramp.elements
    a.color, b.color = color('123f33'), color('4b8b70')
    g.bs.inputs['Roughness'].default_value, g.bs.inputs['Metallic'].default_value = .1, .42
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    place = g.node('NewGeometry').outputs['Position']
    def onda(u, v):
        return g.node('VectorMath',place,xyz(u,v,0.),operation='DOT_PRODUCT').outputs['Value']
    bend, height = g.math('MULTIPLY',g.math('SINE',onda(.51,-.43)),.9), 0.
    for u,v,h in ((1.03,6.95,.008),(2.41,-13.7,.004),(4.43,16.1,.002)):
        height = g.math('MULTIPLY_ADD',g.math('SINE',g.math('ADD',onda(u,v),bend)),h,height)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = 1., 1.
    g.set(bump.inputs['Height'],g.math('MULTIPLY',height,g.math('MULTIPLY_ADD',g.math('SINE',onda(.36,.31)),.3,.7)))
    g.nt.links.new(bump.outputs[0],g.nt.nodes['Bump'].inputs['Normal'])
    bd._fade(material('Fjord'),vale.haze,vale.sky)


rio()


def agua(d):
    """The river falls away with the valley floor, as the picture asks for."""
    return float(chao(d))-1.05*float(medida(d))


def lencol(name, d0, d1, mat, n=48, passo=.45):
    m = round((d1-d0)/passo)
    def at(i, j):
        d = d0+(d1-d0)*j/m
        k = float(medida(d))
        a, b = float(an(NORTE,d))-.95*k, float(an(SUL,d))+.95*k
        x = a+(b-a)*i/n
        return xyz(x,d,agua(d)+k*(.011*sin(1.31*x+1.9*d+.67*sin(.8*x+.9*d))+.007*sin(2.3*x+4.4*d+.7*cos(1.9*d))))
    grid_mesh(name,n,m,at,mat)


lencol('Douro',-72.,60.,'Fjord')
longe = material('Fjord').copy()
longe.name = 'Douro longe'
lencol('Valley • Douro',60.,106.,longe,30,.8)

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Cais de Gramido')
livre = vale.plots                                                  # shared with the houses that the kit builds further up
MARGEM = troco(NORTE,-73.,CAIS+1.)


def faixa(name, line, a, b, mat, z=.0, d=None):
    """A strip of paving between two offsets of a line. z is its height above the valley floor."""
    p, q = paralela(line,a), paralela(line,b)
    vs, fs = [], []
    for e,f in zip(p,q):
        vs += [xyz(*e,float(chao(e[1]))+z),xyz(*f,float(chao(f[1]))+z)]
    fs = [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(p)-1)]
    mesh(name,vs,fs,mat)


def perfil(b, line, rows, m, solo=None):
    """Sweep (offset to the left, height) pairs along a line. solo(x, d) gives the ground, else it is the valley floor."""
    foot = [solo(*p[:2]) if solo else float(chao(p[1])) for p in line]
    paths = [[(x,d,f+z) for (x,d),f in zip(paralela(line,o),foot)] for o,z in rows]
    for k,(p,q) in enumerate(zip(paths,paths[1:])):
        for i in range(len(line)-1):
            b.face([p[i],p[i+1],q[i+1],q[i]],m[k%len(m)] if isinstance(m,tuple) else m)


b = city_parts()
perfil(b,MARGEM[::2]+MARGEM[-1:],((0.,-1.9),(0.,-.07),(-.07,-.07),(-.07,.06),(.42,.06),(.42,-.1)),('Muralha','Cantaria','Cantaria','Lajes','Cantaria'))
b.draw('Quay coping',0,0,0)
faixa('Road bed',MARGEM[::2]+MARGEM[-1:],.42,4.3,'Calçada',.012)


def calcada_portuguesa():
    """A wave of dark stones runs through the pale cobbles, between two straight borders."""
    vs, fs, way = [], [], passos(MARGEM,.2)
    for j,(o,a,w) in enumerate(((2.35,.34,.075),(1.62,0.,.045),(3.08,0.,.045))):
        for i,(x,d,t) in enumerate(way):
            m = o+a*sin(2*pi*i*.2/1.9)
            for e in (-w,w):
                vs.append(xyz(x-(m+e)*sin(t),d+(m+e)*cos(t),float(chao(d))+.018))
            if i:
                n = len(vs)
                fs.append((n-4,n-2,n-1,n-3))
    mesh('Road bed',vs,fs,'Basalto')


calcada_portuguesa()
RUA = [p for p in ESTRADA if -74. < p[1] < 26.]


def estrada():
    """The Marginal, with its pavements. It climbs nowhere: the slope begins behind it."""
    vs = {'Asfalto':[], 'Lajes':[]}
    for name,a,b,z,m in (('Road bed',-1.,1.,.02,'Asfalto'),('Road bed',1.,1.5,.07,'Lajes'),('Road bed',-1.5,-1.,.07,'Lajes')):
        k = lambda o: (lambda d: o*float(medida(d))*max(.6,mini(d)))
        p, q = paralela(RUA[::2],k(a)), paralela(RUA[::2],k(b))
        pts = [xyz(*e,boden(*c[:2])+z) for e,f,c in zip(p,q,RUA[::2]) for e in (e,f)]
        mesh(name,pts,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(p)-1)],m)


estrada()

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Casa Branca de Gramido')
CASA = -3.55,-5.85,.03,.55,.9                                       # x, d, ground, turn and scale


def moldura(f, u, y, z, w, h, k, out, m='Cantaria'):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def guilhotina(f, u, y, z, w, h, *, trim='Cantaria', nivel=2, vidro=None, peitoril=True):
    """A sash window in the wall v = y. The bars keep clear of the quarter points of the glass."""
    vidro = vidro or sorte.choice(vidros)
    if nivel < 2:
        quad(f,u,y-.012,z-.04,w+.1,h+.09,trim)
        quad(f,u,y-.02,z,w,h,vidro)
        if nivel:
            quad(f,u,y-.026,z,.02,h,'Caixilho')
            quad(f,u,y-.027,z+.52*h,w,.022,'Caixilho')
        return
    moldura(f,u,y,z,w,h,.065,.045,trim)
    quad(f,u,y-.008,z,w,h,vidro)
    for a in (-w/2+.014,0.,w/2-.014):
        quad(f,u+a,y-.016,z,.024,h,'Caixilho')
    for a in (.012,.35*h,.52*h,.7*h,h-.012):
        quad(f,u,y-.018,z+a-.01,w,.024 if a == .52*h else .018,'Caixilho')
    if peitoril:
        f.block(u,y-.05,z-.085,w+.2,.1,.045,trim)
        f.block(u,y-.04,z+h+.1,w+.2,.09,.05,trim)


def sacada(f, u, y, z, w, h, vidro=None):
    """A pair of glazed doors on to a balcony."""
    moldura(f,u,y,z,w,h,.065,.045)
    quad(f,u,y-.008,z,w,h,vidro or sorte.choice(vidros))
    quad(f,u,y-.014,z,w,.24*h,'Caixilho')
    for a in (-w/2+.016,0.,w/2-.016):
        quad(f,u+a,y-.016,z,.032,h,'Caixilho')
    for a in (.44*h,.66*h,.85*h,h-.014):
        quad(f,u,y-.018,z+a-.01,w,.018,'Caixilho')
    f.block(u,y-.045,z+h+.105,w+.22,.1,.05,'Cantaria')


def grade(f, u, y, z, w, h=.4, gap=.1, m='Ferro'):
    """An iron railing in the plane v = y, with a scroll between every fourth pair of bars."""
    for t,r in ((h,.03),(.8*h,.016),(.04,.02)):
        f.block(u,y,z+t,w,.026,r,m)
    n = max(3,round(w/gap))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-.002,z,.016,h,m)


def varanda_corrida(f, u, y, z, w, fora=.42):
    """A balcony along the whole front: granite slabs on corbels with an iron railing."""
    f.block(u,y-fora/2,z-.045,w,fora,.09,'Cantaria')
    f.block(u,y-fora/2+.03,z-.11,w-.1,fora-.08,.045,'Cantaria escura')
    n = max(2,round(w/.62))
    for i in range(n+1):
        a = u+(i/n-.5)*(w-.24)
        f.block(a,y-.13,z-.2,.11,.26,.15,'Cantaria')
        f.block(a,y-.06,z-.32,.09,.12,.1,'Cantaria')
    grade(f,u,y-fora+.03,z,w-.04)
    for s in (-1,1):
        g = Lugar(f,u+s*(w/2-.02),y-fora/2,0.,pi/2)
        grade(g,0.,0.,z,fora-.06)


def telhado(q, w, l, z, rise, m='Telha', o=.2, cume='Telha clara', beiral=True):
    """A hipped roof of clay tiles over a plan of w x l, with a double row of tiles at the eaves."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-.86*b),.01) if w >= l else (.01,max(.03,b-.86*a))
    if beiral:
        rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in ((a-.12,b-.12,z-.1),(a-.05,b-.05,z-.045))],cume)
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in ((a,b,z-.045),(a,b,z),(e,g,z+rise))],m)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*a,t*b,z+.015),(s*e,t*g,z+rise+.01),.042,cume,n=5)
    q.tube((-e,-g,z+rise+.01),(e,g,z+rise+.01),.05,cume,n=5)


def chamine(q, u, v, z0, z1, w=.3, l=.2, m='Cal'):
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m)
    q.block(u,v,z1+.02,w+.1,l+.1,.05,'Cantaria')
    for s in (-1,1):
        q.block(u+s*.27*w,v,z1+.1,.05,l-.04,.12,m)
    q.block(u,v,z1+.18,w+.06,l+.06,.04,'Telha velha')


def cantaria(g, w, l, h, soco=.34, k=.2):
    """Granite on a plastered block: plinth, corner pilasters and cornice."""
    for _,f,span,y in lados(g,w,l):
        f.block(0,y-.02,soco/2-.3,span+.1,.09,soco+.6,'Cantaria')
        for e in (-1,1):
            f.block(e*(span/2-k/2+.02),y-.012,(h+soco)/2,k,.07,h-soco,'Cantaria')
        f.block(0,y-.05,h-.16,span+.12,.13,.09,'Cantaria')
        f.block(0,y-.08,h-.08,span+.22,.2,.08,'Cantaria')


def casa_nova(q, w=6.7, l=4.6, h=4.1):
    """The house of 1802: three storeys, five bays, long balconies on the river front."""
    q.block(0,0,h/2-.3,w,l,h+.6,'Cal')
    cantaria(q,w,l,h)
    for k,f,span,y in lados(q,w,l):
        if k:
            for z,a in ((.62,.62),(1.98,.74),(3.12,.6)):
                for i in range(3):
                    guilhotina(f,(i-1)*1.3,y,z,.44,a)
            continue
        c = [(i-2)*1.22 for i in range(5)]
        for i in (0,4):
            guilhotina(f,c[i],y,.6,.46,.62)
        for i in (1,3):
            moldura(f,c[i],y,.03,.54,1.04,.075,.05)
            quad(f,c[i],y-.012,.03,.54,1.04,'Porta verde')
            quad(f,c[i],y-.018,.78,.44,.22,'honey')
            quad(f,c[i],y-.02,.05,.022,.68,'Ferro')
        # The main door under a flat arch, with a step.
        moldura(f,0.,y,.05,.74,1.12,.1,.07)
        quad(f,0.,y-.012,.05,.74,1.12,'Porta verde')
        quad(f,0.,y-.02,.86,.62,.25,'honey')
        quad(f,0.,y-.022,.05,.024,.76,'Ferro')
        f.block(0.,y-.2,.02,1.2,.4,.1,'Lajes')
        for z,a in ((1.46,.92),(2.78,.86)):
            varanda_corrida(f,0.,y,z,6.05,.44 if z < 2 else .36)
            for u in c:
                sacada(f,u,y,z+.01,.5,a)
    telhado(q,w,l,h,1.35,'Telha',.24)
    for u,v,z in ((-1.9,.5,5.45),(2.1,.45,5.4)):
        chamine(q,u,v,h+.2,z,.46,.3)


def casa_velha(q, w=3.1, l=5.4, h=2.42):
    """The older wing: a farmhouse of two storeys. An outside stair climbs to the porch on its granite columns."""
    porch = 1.15
    back = Lugar(q,0,porch/2)
    back.block(0,0,h/2-.3,w,l-porch,h+.6,'Cal')
    v0, piso = -l/2, 1.2
    for k,f,span,y in lados(back,w,l-porch):
        f.block(0,y-.02,-.15,span+.08,.08,.7,'Cantaria')
        for e in (-1,1):
            f.block(e*(span/2-.08),y-.01,(h+.2)/2,.18,.05,h-.2,'Cantaria')
        f.block(0,y-.05,h-.06,span+.12,.13,.09,'Cantaria')
        if k == 3:
            for i in range(4):
                u = (i-1.5)*1.02
                guilhotina(f,u,y,1.42,.38,.56)
                if i == 1:
                    moldura(f,u,y,.02,.62,.84,.07,.045)
                    quad(f,u,y-.012,.02,.62,.84,'Porta')
                elif i != 2:
                    guilhotina(f,u,y,.42,.3,.34,peitoril=False)
        else:
            sacada(f,.5,y,piso+.02,.44,.86,'honey')
            guilhotina(f,-.55,y,1.5,.36,.52)
            quad(f,-.2,y-.012,-.1,1.3,.96,'smoke')
    # The porch: a granite arch below, columns on a parapet above.
    f = Lugar(q,0,v0)
    f.block(0,porch/2,piso-.05,w,porch,.12,'Lajes')
    for s in (-1,1):
        f.block(s*(w/2-.17),porch/2,(piso-.1)/2-.2,.34,porch,piso+.3,'Granito')
    polygon(f,[(-w/2+.34,piso-.11)]+[((w/2-.34)*cos(pi-pi*i/12),.52+.42*sin(pi*i/12)) for i in range(13)]+[(w/2-.34,piso-.11)],.03,.16,'Granito')
    f.block(0,.07,piso+.17,w,.13,.34,'Cal')
    f.block(0,.07,piso+.36,w+.06,.19,.05,'Cantaria')
    f.block(-w/2+.07,porch/2,piso+.17,.13,porch-.02,.34,'Cal')
    f.block(-w/2+.07,porch/2,piso+.36,.19,porch,.05,'Cantaria')
    for u,v in ((-w/2+.1,.08),(-.5,.08),(.5,.08),(w/2-.1,.08),(-w/2+.1,porch-.12)):
        lathe(f,u,v,[(piso+.385,.1),(piso+.43,.1),(piso+.45,.066),(h-.17,.056),(h-.14,.09),(h-.09,.1)],'Cantaria',8,pi/8)
    f.block(0,.09,h-.04,w+.06,.17,.1,'Pinho')
    f.block(-w/2+.09,porch/2,h-.04,.17,porch,.1,'Pinho')
    # The stair runs along the front and turns into the porch at its left end.
    n = 8
    for i in range(n):
        u, z = w/2+.62-(i+.5)*.27, piso*(i+1)/n
        f.block(u,-.34,z/2-.2,.28,.66,z+.4,'Granito')
        f.block(u-.01,-.36,z+.012,.31,.72,.035,'Lajes')
    u0, u1 = w/2+.62, w/2+.62-n*.27
    f.block((u1-w/2)/2-.0,-.34,piso/2-.2,abs(u1+w/2)+.0,.66,piso+.35,'Granito')
    f.block((u1-w/2)/2,-.36,piso+.01,abs(u1+w/2)+.04,.74,.04,'Lajes')
    top = [(u0,.2),(u1,piso+.2),(-w/2,piso+.2)]
    for (a,p),(c,q_) in zip(top,top[1:]):
        f.face([(c,-.69,q_-.24),(a,-.69,p-.24),(a,-.69,p+.18),(c,-.69,q_+.18)],'Cal')
        f.face([(a,-.58,p-.24),(c,-.58,q_-.24),(c,-.58,q_+.18),(a,-.58,p+.18)],'Cal')
        f.face([(c,-.71,q_+.18),(a,-.71,p+.18),(a,-.56,p+.18),(c,-.56,q_+.18)],'Cantaria')
        f.face([(c,-.71,q_+.13),(a,-.71,p+.13),(a,-.71,p+.18),(c,-.71,q_+.18)],'Cantaria')
    f.block(u0+.06,-.63,.18,.16,.16,.56,'Cantaria')
    lathe(f,u0+.06,-.63,[(.46,.05),(.5,.1),(.58,.11),(.66,.05),(.7,.02)],'Cantaria',8)
    telhado(q,w,l,h,.98,'Telha velha',.2)
    chamine(q,.6,1.4,h+.2,h+1.25,.4,.26)


b = city_parts()
Q = Lugar(b,*CASA)
casa_nova(Lugar(Q,1.75,0.,0.))
casa_velha(Lugar(Q,-3.14,.25,0.))
b.draw('Casa Branca',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Pomar e jardim')
surface('Sebe','4d7038',.9,texture=('2f4a24',(9.,9.,9.),.03))
surface('Relva','86a34f',.92,texture=('64813a',(2.1,2.1,2.1),.01))


def pele(q, pts, m, dentro):
    """A face whose normal points away from the point dentro."""
    a, b, c = (Vector(p) for p in pts[:3])
    q.face(pts if (b-a).cross(c-a).dot(a-Vector(dentro)) >= 0. else pts[::-1],m)


def muro(b, line, h=.42, m='Cal', capa='Cantaria', t=.075, fundo=.3, solo=None):
    """A garden wall with a stone coping."""
    e = t+.035
    perfil(b,line,((-t,-fundo),(-t,h),(-e,h),(-e,h+.055),(e,h+.055),(e,h),(t,h),(t,-fundo)),(m,capa,capa,capa,capa,capa,m),solo)


def pilar(b, x, d, z, h=.66, w=.2, turn=0., bola=True):
    f = Lugar(b,x,d,z,turn)
    f.block(0,0,h/2-.1,w,w,h+.2,'Cantaria')
    f.block(0,0,h+.02,w+.08,w+.08,.05,'Cantaria')
    if bola:
        lathe(f,0,0,[(h+.045,.03),(h+.07,.05),(h+.12,.075),(h+.18,.06),(h+.23,.015)],'Cantaria',8)


def no_solar(u, v):
    """Garden metres beside the manor to the scene."""
    return Q.ponto(u,v)[:2]


# The garden wall runs from the foot of the stair along the promenade, turns at the far corner and comes back beside the road.
frente = [p for p in paralela([q for q in NORTE if -24. < q[1] < 0.],4.5) if no_solar(-13.,0.)[0] < p[0] and Q.c*(p[0]-CASA[0])+Q.s*(p[1]-CASA[1]) < -.95 and p[1] > -18.9]
tras = [p for p in paralela([q[:2] for q in ESTRADA if -18.5 < q[1] < 4.],-1.8)]
b = city_parts()
cerca = [tras[0],frente[0]]
muro(b,frente[::-1])
muro(b,[frente[0],((frente[0][0]+tras[0][0])/2,(frente[0][1]+tras[0][1])/2),tras[0]])
muro(b,tras)
for x,d in (frente[-1],frente[0],tras[0]):
    pilar(b,x,d,0.,.66,.22,CASA[3])
b.draw('Muro do jardim',0,0,0)
mesh('Gravel',[xyz(x,d,-.012) for x,d in frente+[no_solar(-.8,-2.3),no_solar(-1.6,2.),no_solar(-1.6,4.)]+[p for p in tras if p[0] < -8.5][::-1]],
     [tuple(range(len(frente)+3+sum(p[0] < -8.5 for p in tras)))],'Saibro')

adro = [p for p in paralela([q for q in NORTE if -16. < q[1] < -5.],4.25) for u,v in [Lugar(None,*CASA).dentro(*p)] if u > -1.6 and v < -2.32]
adro += [no_solar(Lugar(None,*CASA).dentro(*adro[-1])[0],-2.2),no_solar(-1.5,-2.2)]
mesh('Road bed',[xyz(x,d,.004) for x,d in adro],[tuple(range(len(adro)))],'Calçada clara')
sebes, flores = city_parts(), city_parts()
canteiro = Random(12)


def sebe(u0, v0, u1, v1, h=.17, t=.11):
    """A clipped box hedge between two points of the garden."""
    f = Lugar(Q,(u0+u1)/2,(v0+v1)/2,-.03,atan2(v1-v0,u1-u0))
    f = Lugar(sebes,*f.ponto(0,0,0),CASA[3]+f.turn,CASA[4])
    h += .006*(len(sebes.fs)//6%5)                                  # no two tops in one plane where they meet
    f.block(0,0,h/2,hypot(u1-u0,v1-v0)+.84*t,t,h,'Sebe')


def flor(x, d, z, tone, r=.05):
    a = canteiro.uniform(0,pi)
    for t in (a,a+pi/2):
        u, v = r*cos(t), r*sin(t)
        flores.face([(x-u,d-v,z),(x,d,z-r*.5),(x+u,d+v,z),(x,d,z+r*.9)],tone)


def quatro_canteiros(u, v, w=1.75, gap=.62):
    """The parterre: four beds edged in box round a granite fountain."""
    for i in (-1,1):
        for j in (-1,1):
            a, c = u+i*(w+gap)/2, v+j*(w+gap)/2
            q = [(a-w/2,c-w/2),(a+w/2,c-w/2),(a+w/2,c+w/2),(a-w/2,c+w/2)]
            # The corner that looks to the fountain is cut off.
            k = {(-1,-1):2,(1,-1):3,(1,1):0,(-1,1):1}[i,j]
            cut = [(q[k][0]+(q[k-1][0]-q[k][0])*.42,q[k][1]+(q[k-1][1]-q[k][1])*.42),
                   (q[k][0]+(q[(k+1)%4][0]-q[k][0])*.42,q[k][1]+(q[(k+1)%4][1]-q[k][1])*.42)]
            q = q[:k]+cut+q[k+1:]
            mesh('Gravel',[xyz(*no_solar(*p),.004) for p in q],[tuple(range(5))],'Relva')
            for p,e in zip(q,q[1:]+q[:1]):
                sebe(*p,*e)
            tone = {(-1,-1):('e2553f','f07a52'),(1,-1):('f4c33c','f8dd7a'),(1,1):('e58fb1','f3bfd2'),(-1,1):('fbf4ea','c9a7dd')}[i,j]
            for _ in range(46):
                e, g = canteiro.uniform(-.36,.36)*w, canteiro.uniform(-.36,.36)*w
                x, d = no_solar(a+e,c+g)
                if hypot(a+e-u,c+g-v) > .92:
                    flor(x,d,.075+canteiro.uniform(0.,.05),canteiro.choice(tone))
    b = city_parts()
    f = Lugar(b,*no_solar(u,v),0.,CASA[3])
    lathe(f,0,0,[(-.05,.56),(.16,.56),(.16,.62),(.22,.62)],'Cantaria',8,pi/8)
    lathe(f,0,0,[(.2,.52),(.222,.52)],'Vidro barco',8,pi/8)
    lathe(f,0,0,[(.1,.12),(.3,.08),(.42,.07),(.46,.27),(.52,.3),(.53,.26),(.56,.06),(.7,.05),(.74,.12),(.79,.13),(.8,.03),(.9,.02)],'Cantaria',10)
    b.draw('Chafariz',0,0,0)


quatro_canteiros(-8.3,-1.1)
for u0,v0,u1,v1 in ((-4.75,-3.42,-1.3,-3.42),(-5.3,-3.6,-5.3,-2.),(-12.2,1.1,-6.2,1.1),(-5.3,1.5,-5.3,3.6)):
    sebe(u0,v0,u1,v1,.24,.17)
sebes.draw('Boxwood',0,0,0)
flores.draw('Terrace flowers • garden',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Arvoredo')
TONS = ('46632f','5f8238','7c9f48','9aba5c','b9cc72',      # 0-4 planes, oaks, limes
        '4c6b58','678a70','86a486','a7bd9c',                # 5-8 eucalyptus
        '2c4630','416038','597a45',                         # 9-11 pines
        '2b4d2f','3b6a38','558445',                         # 12-14 camellias, oranges, laurels
        '7f9c56','9cb76b','bccd86',                         # 15-17 willows, olives
        'e9782f','f4b53f','d94f63','f3c6d4')                # 18-21 fruit and blossom
folha = Batch([foliage('Folha '+h,h) for h in TONS]
              +[foliage('Copa '+h,h,(k,(8.,8.,8.),.05)) for h,k in (('486a34','2f4a24'),('587a64','40604c'),('3b5a3b','284029'),('2f5232','1f3a24'),('7c9653','566f39'))])
GEMA = {'carvalho':((0,1,2,2,3),22), 'platano':((1,2,3,3,4),22), 'eucalipto':((5,6,7,8,7),23), 'pinheiro':((9,10,11,11,10),24), 'camelia':((12,13,14,14,13),25),
        'laranjeira':((12,13,14,14,14),25), 'salgueiro':((15,16,17,16,17),26), 'oliveira':((15,16,8,16,7),26)}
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


def arvore(x, d, h, kind='carvalho', z=None, larga=1., perto=None):
    """One tree of the foreground. Its kind decides about trunk, outline and colour."""
    z = boden(x,d) if z is None else z
    n = perto if perto is not None else 2 if d < 2. else 1 if d < 16. else 0
    tones, core = GEMA[kind]
    span = TreeSpan(x,d,z,folha,ramos)
    if kind in ('eucalipto','pinheiro'):
        # Tall bare trunks. The gum carries loose tufts up to the top, the pine a flat, broken crown.
        gum = kind == 'eucalipto'
        lean = vento.uniform(-.05,.05)*h, vento.uniform(-.03,.03)*h
        ramos.tube((x,d,z-.2),(x+lean[0],d+lean[1],z+.86*h),(.013 if gum else .02)*h,'Casca clara' if gum else 'Casca parda',.005*h,5)
        m = (6,9,12,14)[n]
        for j in range(m):
            t = (j+.5)/m
            y = (.3+.66*t) if gum else (.6+.34*t)
            w = larga*h*((.115*(1.25-t)+.02) if gum else (.2*sin(pi*(.3+.62*t))))
            a = 2.4*j+vento.uniform(-.3,.3)
            c = x+lean[0]*y+w*cos(a), d+lean[1]*y+w*sin(a), z+h*y
            if n and j%2 == 0:
                ramos.tube((x+lean[0]*(y-.1),d+lean[1]*(y-.1),z+h*(y-.1)),c,.006*h,'Casca clara' if gum else 'Casca parda',.002*h,3)
            k = larga*h*(.105 if gum else .15)*vento.uniform(.85,1.15)*(1.2,1.05,1.,1.)[n]
            miolo(*c,.45*k,.5*k if gum else .28*k,core,5)
            tufo(xyz(*c),k,.95*k if gum else .55*k,tones,(6,9,12,14)[n],.88)
    else:
        low = {'salgueiro':.14,'camelia':.1,'laranjeira':.3,'oliveira':.3}.get(kind,.3)
        m, leaves_ = ((8,7),(15,9),(25,11),(44,12))[n]
        ramos.tube((x,d,z-.2),(x,d,z+(low+.2)*h),.03*h,'Casca clara' if kind == 'platano' else 'Casca parda',.014*h,5)
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+vento.uniform(-.2,.2)
            w = larga*h*.31*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
            c = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.86-low)*t))
            k = h*vento.uniform(.16,.2)*(15/m)**(.34 if m > 15 else .42)
            tufo(c,k*larga,k*(1.25 if kind == 'salgueiro' else 1.),tones,leaves_,(.86,.84,.78,.72)[n])
            if kind == 'laranjeira' and n and j%2:
                e = c+xyz(cos(a),sin(a),.2)*k*.8
                folha.face([e-up*.035,e+xyz(.035,-.02,0),e+up*.035,e-xyz(.035,-.02,0)],18)
            elif kind == 'camelia' and n and j%2 == 0:
                e = c+xyz(cos(a),sin(a),.3)*k*.85
                folha.face([e-up*.03,e+xyz(.034,-.02,0),e+up*.03,e-xyz(.034,-.02,0)],20 if j%4 else 21)
        miolo(x,d,z+h*(.5*low+.46),(.2,.19,.18,.18)[n]*larga*h,(.4-.5*low)*h,core)
    span.finish()


def cipreste(x, d, h, z=None):
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,folha,ramos)
    miolo(x,d,z+.5*h,.085*h,.5*h,24,6)
    for j in range(26):
        t, a = (j+.5)/26, 2.4*j
        w = .1*h*sin(pi*min(1.,.16+.8*t))**.7
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(.04+.86*t))
        side = xyz(-sin(a),cos(a),0)*.045*h
        folha.face([p-side,p+up*.13*h-xyz(cos(a),sin(a),0)*.03*h,p+side],vento.choice((9,10,10,11)))
    span.finish()


for name,tone,shade in (('Casca clara','cfc3ae','9f917b'), ('Casca parda','6d5442','4a382b')):
    surface(name,tone,.85,texture=(shade,(5.,5.,1.2),.01))


def recolhe():
    """Hand the trees over in rows, so that near ones hide far ones."""
    global ramos
    ramos.draw('Crown clusters • branches',0,0,0)
    ramos = city_parts()
    ob = folha.flush('Crown clusters')
    if ob:
        ob['breeze'] = .3


def planta(x, d, h, kind, larga=1., z=None, folga=None, perto=None):
    """Note a tree. It is dropped where something stands already."""
    r = (.16 if kind in ('eucalipto','pinheiro','cipreste') else .24)*h if folga is None else folga
    if r and not livre.fits(x,d,2*r,2*r):
        return False
    plantadas.append((d,x,h,kind,larga,z,perto))
    livre.reserve(x,d,1.3*r,1.3*r,fixed=True)
    return True

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Casas de Valbom')
rebocos = ('Reboco branco','Reboco branco','Cal','Reboco creme','Reboco creme','Reboco ocre','Reboco amarelo','Reboco rosa','Reboco azul','Reboco verde','Reboco cinza','Reboco grená')
telhas = ('Telha','Telha','Telha nova','Telha velha','Telha velha')


def duas_aguas(q, w, l, z, rise, m='Telha', o=.12, muro_='Cal', cume='Telha clara'):
    """A gabled roof. The ridge runs along u."""
    a, b = w/2+o, l/2+o
    for s in (-1,1):
        pele(q,[(-a,s*b,z-.02),(a,s*b,z-.02),(a,0,z+rise),(-a,0,z+rise)],m,(0,0,z-1))
        pele(q,[(-a,s*b,z-.07),(a,s*b,z-.07),(a,s*b,z-.02),(-a,s*b,z-.02)],cume,(0,0,z-.04))
        pele(q,[(s*w/2,-l/2,z-.05),(s*w/2,l/2,z-.05),(s*w/2,0,z+rise*(1-o/b)-.02)],muro_,(0,0,z))
        for t in (-1,1):
            pele(q,[(s*a,t*b,z-.07),(s*a,t*b,z-.02),(s*a,0,z+rise),(s*a,0,z+rise-.05)],cume,(0,0,z))
    q.tube((-a,0,z+rise+.005),(a,0,z+rise+.005),.035,cume,n=5)


def janela(f, u, y, z, w, h, nivel, vidro=None, trim='Cantaria'):
    guilhotina(f,u,y,z,w,h,trim=trim,nivel=nivel,vidro=vidro)


def casa(q, w, l, n, *, h=.92, muro_=None, telha=None, nivel=2, azul=None, sacada_=None, empena=False, loja=False, fundo=1.1, trim='Cantaria', luz=.3):
    """A house of the parish: plastered or tiled, with granite corners, sash windows and a roof of clay tiles."""
    muro_, telha = muro_ or sorte.choice(rebocos), telha or sorte.choice(telhas)
    H = n*h+.12
    q.block(0,0,(H-fundo)/2,w,l,H+fundo,muro_)
    for k,f,span,y in lados(q,w,l):
        f.block(0,y-.012,(.16-fundo)/2,span+.04,.05,.16+fundo,trim)
        if azul and k == 0:
            quad(f,0,y-.006,.16,span-.14,H-.3,azul)
        if nivel:
            for e in (-1,1):
                f.block(e*(span/2-.05),y-.01,H/2,.13,.05,H-.02,trim)
            f.block(0,y-.03,H-.05,span+.08,.1,.09,trim)
            if n > 1 and nivel > 1:
                f.block(0,y-.012,h+.04,span,.05,.05,trim)
        m = max(1,int((span-.3)/.78))
        porta = m//2 if k == 0 else -1
        for i in range(n):
            for j in range(m):
                u, z = ((j+.5)/m-.5)*(span-.3), .06+i*h
                glas = sorte.choice(('honey','curtain','amber','honey')) if sorte.random() < luz else sorte.choice(('cool','smoke','cool','smoke','curtain'))
                if i == 0 and j == porta:
                    if nivel > 1:
                        moldura(f,u,y,z-.06,.36,.72,.055,.04,trim)
                    else:
                        quad(f,u,y-.018,z-.06,.46,.78,trim)
                    quad(f,u,y-.024,z-.06,.36,.72,sorte.choice(('Porta','Porta verde','Porta')))
                elif i == 0 and loja and k == 0:
                    quad(f,u,y-.014,z+.04,.58,.62,trim)
                    quad(f,u,y-.022,z+.08,.5,.52,'honey')
                elif i and k == 0 and sacada_ is not None and (sacada_ < 0 or j == sacada_):
                    if nivel > 1:
                        sacada(f,u,y,z+.04,.36,.68,glas)
                    else:
                        quad(f,u,y-.014,z+.04,.46,.72,trim)
                        quad(f,u,y-.02,z+.04,.36,.66,glas)
                    if sacada_ >= 0:
                        f.block(u,y-.13,z+.0,.7,.26,.05,trim)
                        grade(f,u,y-.24,z+.02,.68,.28,.12)
                elif not (k and i == 0 and j%2):
                    janela(f,u,y,z+.24,.31,.44,nivel,glas,trim)
            if i and k == 0 and sacada_ is not None and sacada_ < 0:
                f.block(0,y-.14,i*h+.06,span-.3,.28,.055,trim)
                grade(f,0,y-.26,i*h+.08,span-.34,.28,.12)
    if empena:
        duas_aguas(q,w,l,H,.3*l,telha,.13,muro_)
    else:
        telhado(q,w,l,H,.32*min(w,l),telha,.15)
    u = sorte.uniform(-.26,.26)*w
    top = H+(.3*l if empena else .32*min(w,l))*.8
    q.block(u,.16*l,(H+top)/2+.16,.24,.2,top-H+.4,'Cal' if muro_ != 'Cal' else trim)
    q.block(u,.16*l,top+.38,.3,.26,.05,telha)
    return H


def chao_da_casa(x, d, w, l, turn, k):
    """The highest ground under a house: it is dug into the slope behind and stands on masonry in front."""
    c, s = cos(turn), sin(turn)
    z = [boden(x+k*(c*u-s*v),d+k*(s*u+c*v)) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2)]
    return .6*max(z)+.4*sum(z)/len(z), min(z)


casario, casas = {}, []


def ergue(x, d, turn, w=2.6, l=2.3, n=2, *, k=None, folga=.3, zona='Casas de Valbom', **estilo):
    """Build a house if its plot is free. k is its scale."""
    k = k or .98*mini(d)*max(.8,float(medida(d)))
    if not livre.fits(x,d,k*(w+folga),k*(l+folga),turn):
        return False
    livre.reserve(x,d,k*(w+folga),k*(l+folga),turn,fixed=True)
    z, low = chao_da_casa(x,d,w,l,turn,k)
    q = Lugar(casario.setdefault((zona,round(d/12.)),city_parts()),x,d,z,turn,k)
    estilo.setdefault('nivel',2 if d < 1. else 1 if d < 24. else 0)
    H = casa(q,w,l,n,fundo=max(.6,(z-low)/k+.5),**estilo)
    casas.append((x,d,z,turn,w*k,l*k,H*k))
    return True


# Keep clear what is there: the manor and its garden, the promenade, the road and both banks.
livre.reserve(*no_solar(1.75,-.1),7.2,5.4,CASA[3],fixed=True)
livre.reserve(*no_solar(-3.1,.1),3.6,6.6,CASA[3],fixed=True)
livre.reserve(*no_solar(-8.3,-1.1),4.6,4.6,CASA[3],fixed=True)
for x,d,a in passos(RUA,1.2):
    k = float(medida(d))*max(.6,mini(d))
    livre.reserve(x,d,1.3,3.3*k,a,fixed=True)
for x,d,a in passos(troco(NORTE,-74.,8.),1.2):
    livre.reserve(x-2.1*cos(a-pi/2),d-2.1*sin(a-pi/2),1.3,4.6,a,fixed=True)

# Lanes that climb from the Marginal.
VIELAS = [liso(p,.5) for p in ([(-17.4,-21.),(-20.4,-18.6),(-25.,-16.6),(-31.,-15.8),(-38.,-14.)],
                               [(-13.,-3.2),(-14.6,.4),(-18.4,3.6),(-24.,5.4),(-31.,5.4)],
                               [(-9.4,-47.),(-15.,-45.),(-21.,-43.6),(-29.,-44.),(-40.,-44.)],
                               [(-1.6,10.6),(-4.4,12.6),(-8.4,14.),(-14.,15.2),(-22.,15.4)])]
for line in VIELAS:
    k = [.5*float(medida(p[1]))*mini(p[1]) for p in line]
    p, q = [[(e[0]-(b[1]-a[1])/hypot(b[0]-a[0],b[1]-a[1])*s*w,e[1]+(b[0]-a[0])/hypot(b[0]-a[0],b[1]-a[1])*s*w)
             for e,a,b,w in zip(line,[line[0]]+line,line[1:]+[line[-1]],k)] for s in (-1,1)]
    pts = [xyz(*e,max(boden(*e),boden(*c[:2]))+.035) for e,f,c in zip(p,q,line) for e in (e,f)]
    mesh('Road bed',pts,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(p)-1)],'Calçada')
    for x,d,a in passos(line,1.):
        livre.reserve(x,d,1.05,1.3*float(medida(d))*mini(d),a,fixed=True)


def cruz(q, u, v, z, h=.4, m='Cantaria'):
    q.block(u,v,z+h/2,.12*h,.12*h,h,m)
    q.block(u,v,z+.68*h,.6*h,.11*h,.12*h,m)


def capela(q, w=1.7, l=2.7, h=1.5, fundo=1.4, telha='Telha', trim='Cantaria', nivel=2):
    """A white chapel with a bell gable. Its front is v = -l/2."""
    q.block(0,0,(h-fundo)/2,w,l,h+fundo,'Cal')
    duas_aguas(Lugar(q,0,0,0,pi/2),l-.1,w,h,.42*w,telha,.1,'Cal')
    for k,f,span,y in lados(q,w,l):
        f.block(0,y-.012,(.18-fundo)/2,span+.04,.05,.18+fundo,trim)
        for e in (-1,1):
            f.block(e*(span/2-.07),y-.012,h/2,.16,.06,h,trim)
        f.block(0,y-.03,h-.04,span+.1,.12,.09,trim)
        if k:
            for e in (-.24,.24):
                janela(f,e*span,y,.62,.24,.42,nivel and 1)
    f = Lugar(q,0,-l/2)
    polygon(f,[(-w/2,h),(w/2,h),(.2,h+.42*w+.02),(-.2,h+.42*w+.02)],-.04,.16,'Cal')
    for s in (-1,1):
        f.tube((s*(w/2+.05),-.05,h+.03),(s*.2,-.05,h+.42*w+.06),.055,trim,n=5)
        lathe(f,s*(w/2-.06),.05,[(h,.1),(h+.08,.1),(h+.1,.05),(h+.2,.07),(h+.42,.01)],trim,6)
    z = h+.42*w
    for s in (-1,1):
        f.block(s*.19,.04,z+.2,.12,.2,.44,trim)
    f.block(0,.04,z+.45,.6,.26,.08,trim)
    f.block(0,.04,z+.53,.34,.2,.1,trim)
    lathe(f,0,.04,[(z+.08,.12),(z+.14,.1),(z+.28,.06),(z+.36,.03)],'bronze',8)
    cruz(f,0,.04,z+.57,.34,trim)
    moldura(f,0,0,.02,.5,.9,.08,.06,trim)
    quad(f,0,-.012,.02,.5,.9,'Porta verde')
    f.block(0,-.06,1.02,.78,.12,.06,trim)
    quad(f,0,-.02,1.2,.24,.26,'honey')
    f.block(0,-.2,-.03,.9,.4,.1,'Lajes')


def igreja(q):
    """The parish church of Valbom: white with grey bands, a triangular gable with a cross, and a tower with a bulbous cap."""
    w, l, h, g = 2.8, 5.6, 2.7, 'Reboco cinza'
    q.block(0,0,(h-1.4)/2,w,l,h+1.4,'Cal')
    duas_aguas(Lugar(q,0,0,0,pi/2),l-.3,w,h,.36*w,'Telha',.1,'Cal')
    for k,f,span,y in lados(q,w,l):
        f.block(0,y-.012,-.55,span+.04,.05,1.5,g)
        for e in (-1,1):
            f.block(e*(span/2-.11),y-.014,h/2,.24,.07,h,g)
        f.block(0,y-.05,h-.07,span+.14,.16,.14,g)
        if k:
            for i in range(4):
                arch(f,((i+.5)/4-.5)*(span-.7),y-.014,1.1,.46,1.06,.24,g,8)
                arch(f,((i+.5)/4-.5)*(span-.7),y-.02,1.16,.34,.94,.18,'honey' if i%2 else 'cool',8)
    f = Lugar(q,0,-l/2)
    polygon(f,[(-w/2,h),(w/2,h),(0,h+.46*w)],-.05,.2,'Cal')
    for s in (-1,1):
        f.tube((s*(w/2+.04),-.06,h+.04),(0,-.06,h+.46*w+.05),.075,g,n=5)
    disco(f,0,-.066,h+.52,.17,'cool')
    archivolt(f,0,-.06,h+.52,.17,.17,.06,.05,g,14,0,2*pi)
    cruz(f,0,.04,h+.46*w+.05,.62,g)
    lathe(f,w/2-.13,.05,[(h,.15),(h+.1,.15),(h+.13,.07),(h+.24,.13),(h+.4,.1),(h+.72,.01)],g,8)
    moldura(f,0,0,.02,.78,1.26,.12,.08,g)
    quad(f,0,-.014,.02,.78,1.26,'Mogno')
    f.block(0,-.07,1.43,1.16,.16,.09,g)
    polygon(f,[(-.55,1.47),(.55,1.47),(0,1.76)],-.12,.1,g)
    arch(f,0,-.02,1.84,.5,.62,.25,g,10)
    arch(f,0,-.028,1.89,.38,.5,.19,'honey',10)
    for i in range(3):
        f.block(0,-.32-.13*i,-.02-.07*i,1.5+.26*i,.64+.26*i,.07,'Lajes')
    # The tower at the left-hand corner of the front.
    t = Lugar(q,-w/2-.55,-l/2+.66)
    a, y = 1.24, -.62
    t.block(0,0,1.4,a,a,5.6,'Cal')
    for _,f,span,y in lados(t,a,a):
        for e in (-1,1):
            f.block(e*(a/2-.08),y-.012,1.4,.17,.05,5.6,g)
        for z in (.1,h-.07,4.1):
            f.block(0,y-.03,z,a+.1,.12,.12,g)
        arch(f,0,y-.014,2.98,.56,.94,.28,g,10)
        arch(f,0,y-.02,3.02,.42,.84,.21,'reveal',10)
        lathe(f,0,y-.03,[(3.1,.14),(3.16,.12),(3.34,.07),(3.42,.03)],'bronze',8)
        disco(f,0,y-.03,2.32,.17,'opal')
        archivolt(f,0,y-.03,2.32,.17,.17,.05,.04,g,12,0,2*pi)
        guilhotina(f,0,y,1.2,.24,.4,trim=g,nivel=1,vidro='smoke')
    t.block(0,0,4.24,a+.2,a+.2,.09,g)
    for i in (-1,1):
        for j in (-1,1):
            lathe(t,i*.58,j*.58,[(4.28,.1),(4.38,.1),(4.41,.05),(4.5,.08),(4.74,.01)],g,6)
    lathe(t,0,0,[(4.28,.6),(4.42,.6),(4.46,.5),(4.6,.5),(4.66,.6),(4.86,.64),(5.06,.54),(5.24,.32),(5.4,.17),(5.5,.16),(5.62,.2),(5.72,.14),(5.86,.05)],g,12)
    cruz(t,0,0,5.84,.6,'iron')


def monumento(fn, name, x, d, turn, k, folga=None, z=None):
    """Build something in its own metres and stand it in the valley."""
    if folga:
        livre.reserve(x,d,folga[0]*k,folga[1]*k,turn,fixed=True)
    b = city_parts()
    fn(Lugar(b,x,d,0.,turn,k))
    if d > 6.:
        bd.veil(b,vale.air(d)*.8,.55,vale.sky)
    return b.draw(name,0,0,boden(x,d) if z is None else z)


IGREJA, ARENA, CRASTO = (-9.35,8.8), (-4.9,36.), (-8.4,43.)
monumento(igreja,'Igreja de Valbom',*IGREJA,.36,1.08*mini(IGREJA[1])*float(medida(IGREJA[1])),(4.6,7.),boden(*IGREJA)+.12)


def arena(q):
    """The arena of Gondomar, low and round."""
    lathe(q,0,0,[(-1.2,2.7),(.72,2.7),(.72,2.84),(.94,2.84),(.94,2.6),(1.02,2.5),(1.1,.4)],'Reboco cinza',36)
    for i in range(1,36,2):
        quad(Lugar(q,0,0,0,i*pi/18),0,-2.71,.2,.34,.4,'honey' if i%4 == 1 else 'cool')
    q.block(0,-2.9,.3,1.5,.6,.1,'Betão')
    lathe(q,1.2,.4,[(1.,.3),(1.2,.3)],'Zinco',10)


def santo_isidoro(q):
    capela(q,2.,3.2,1.7,1.4,nivel=1)
    q.block(-2.9,.9,.4,1.9,1.5,1.4,'Cal')
    duas_aguas(Lugar(q,-2.9,.9),1.9,1.5,1.1,.42,'Telha',.12)


monumento(arena,'Arena',*ARENA,.4,.52,(6.4,6.4),boden(*ARENA)+.2)      # on a level terrace cut into the slope
livre.reserve(ARENA[0]+.3,ARENA[1]-3.,3.4,4.,fixed=True)             # a clear view of it and of the chapels
monumento(santo_isidoro,'Capela de Santo Isidoro',*CRASTO,.5,.36,(4.4,3.8))

# Houses along the Marginal and the lanes. Fronts look to the street, a few stand free in their gardens.

def correnteza(line, off, passo, d0=-90., d1=60., *, vira=0., falha=.12, andares=(2,2,2,3), larg=(2.2,2.9), fundo=(2.,2.5), encosta_=0., **estilo):
    """A row of houses beside a street. A positive offset puts them on its left-hand side."""
    fim = 0.
    for x,d,a in passos(line,.25):
        k = .98*mini(d)*max(.8,float(medida(d)))
        fim -= .25
        if fim > 0. or not d0 < d < d1:
            continue
        w, l = sorte.uniform(*larg), sorte.uniform(*fundo)
        if sorte.random() < falha:
            fim = k*w*.7
            continue
        s = 1. if off > 0 else -1.
        o = abs(off)*k+k*l/2+encosta_
        px, pd = x-sin(a)*s*o, d+cos(a)*s*o
        look = dict(azul=sorte.choice(azulejos) if sorte.random() < .22 else None,sacada_=sorte.choice((None,None,-1,0,1)),empena=sorte.random() < .25,loja=sorte.random() < .15)
        if ergue(px,pd,a+(0. if s > 0 else pi)+vira+sorte.uniform(-.04,.04),w,l,sorte.choice(andares),folga=.04,**{**look,**estilo}):
            fim = k*(w*passo)


correnteza(ESTRADA,1.75,1.03,-15.5,27.)
correnteza(ESTRADA,1.75,1.02,-64.,-20.,falha=.2,andares=(1,2,2,2,3),larg=(2.,3.2))
correnteza(VIELAS[1],.75,1.12)
correnteza(VIELAS[1],-.75,1.12)
correnteza(VIELAS[3],.7,1.1)
correnteza(VIELAS[3],-.7,1.15)
correnteza(VIELAS[0],-.8,1.35,vira=.2,andares=(1,2,2))
correnteza(VIELAS[0],.8,1.35,vira=-.3,andares=(1,2,2))
correnteza(VIELAS[2],-.8,1.6,vira=.2,andares=(1,2,2))
correnteza(VIELAS[2],.8,1.6,vira=-.4,andares=(1,2,2))
# Villas and farm cottages between the lanes.
for _ in range(420):
    d = sorte.uniform(-60.,26.)
    x = sorte.uniform(lens.x-lens.reach(d)*.98,-1.)
    if float(lado(ESTRADA,x,d)) < 3.4 or relevo(x,d) > 6.6 or float(crasto(x,d)) > .1 or (d > 12. and x > -13. and sorte.random() < .4):
        continue
    ergue(x,d,sorte.uniform(-.1,.9),sorte.uniform(2.2,3.),sorte.uniform(2.,2.5),sorte.choice((1,2,2,2,3) if d > -14. else (1,2,2)),folga=1.6 if d < -12. else .7,
          sacada_=sorte.choice((None,-1,0)),azul=sorte.choice(azulejos) if sorte.random() < .1 else None,empena=sorte.random() < .3)
for (zona,_),parts in casario.items():
    parts.draw(zona,0,0,0)
print('CASAS',len(casas),flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Margem sul')


def curva(n, d, fora=26.):
    """x of a contour line of the south bank, n terraces above the water meadow. None where the slope never gets there."""
    x0 = float(an(SUL,d))
    xs = np.linspace(x0+.6,x0+fora,240)
    h = encosta_sul(xs,np.full(240,float(d)))
    over = np.nonzero(h > DEGRAU*n)[0]
    if not len(over) or over[0] == 0:
        return None
    i = over[0]
    return float(xs[i-1]+(xs[i]-xs[i-1])*(DEGRAU*n-h[i-1])/(h[i]-h[i-1]))


def contornos(n, d0, d1, passo=.5):
    """The contour line in pieces without jumps."""
    runs, run = [], []
    for d in np.arange(d0,d1+.01,passo):
        x = curva(n,d) if float(socalcos(d)) > .55 else None
        if x is None or (run and abs(x-run[-1][0]) > 1.3*passo+.5):
            runs.append(run)
            run = []
        if x is not None:
            run.append((x,float(d)))
    return [r for r in runs+[run] if len(r) > 2]


ZONAS = (-12.,11.5),(20.,30.5)


def muros_de_socalco():
    """Dry-stone walls hold up the terraces."""
    b = city_parts()
    for d0,d1 in ZONAS:
        for n in range(7):
            for run in contornos(n+.84,d0,d1):
                low = [(x,d,float(chao(d))+float(medida(d))*DEGRAU*(n+.02)) for x,d in run]
                top = [(x+.05,d,float(chao(d))+float(medida(d))*(DEGRAU*(n+1)+.07)) for x,d in run]
                back = [(x+.2,d,z) for x,d,z in top]
                for i in range(len(run)-1):
                    q = (run[i][0]+3.,run[i][1],low[i][2])
                    pele(b,[low[i],low[i+1],top[i+1],top[i]],'Muro',q)
                    pele(b,[top[i],top[i+1],back[i+1],back[i]],'Cantaria escura',(q[0],q[1],q[2]-3.))
                pele(b,[low[0],top[0],back[0]],'Muro',(run[0][0],run[0][1]+3.,low[0][2]))
    b.draw('Socalcos',0,0,0)


muros_de_socalco()


def quinta(q, celeiro=True, muro_='Granito', nivel=2):
    """A farm of the south bank: granite house with an outside stair and a wooden veranda, a barn beside it."""
    H = casa(q,2.7,2.2,2,muro_=muro_,telha='Telha velha',nivel=nivel,sacada_=None,empena=False,fundo=1.6,trim='Cantaria')
    f = Lugar(q,0,-1.1)
    f.block(.5,-.3,.98,1.6,.6,.07,'Pinho')
    for u in (-.26,.5,1.26):
        f.vertical(u,-.55,-.4,1.86,.035,'Pinho',n=5)
    f.block(.5,-.3,1.86,1.8,.76,.05,'Telha velha')
    grade(f,.5,-.57,1.,1.55,.3,.14,'Pinho')
    for i in range(6):
        f.block(-.5-.19*i,-.3,.44-.155*i,.19,.52,.98,'Granito')
    if celeiro:
        c = Lugar(q,2.75,.35)
        c.block(0,0,.0,1.9,1.5,2.,'Granito')
        duas_aguas(c,1.9,1.5,1.,.42,'Telha escura',.12,'Tábuas')
        for _,g,span,y in lados(c,1.9,1.5):
            quad(g,0,y-.02,.0,.7,.76,'Mogno')


def espigueiro(q, l=2.):
    """A granary for maize on granite feet, with slatted sides."""
    for u in (-.42*l,0,.42*l):
        for v in (-.2,.2):
            q.vertical(u,v,-.4,.42,.05,'Cantaria',.035,n=6)
            q.vertical(u,v,.42,.47,.12,'Cantaria',n=8)
    q.block(0,0,.51,l,.62,.08,'Cantaria')
    q.block(0,0,.83,l-.06,.52,.56,'Mogno')
    for k,f,span,y in lados(q,l-.06,.52):
        for i in range(round(span/.12)):
            f.block((i+.5)*.12-span/2,y-.012,.83,.055,.03,.56,'Pinho')
    duas_aguas(q,l,.62,1.12,.26,'Telha velha',.1,'Cantaria')
    for s in (-1,1):
        cruz(q,s*l/2,0,1.36,.24)


def palheiro(q, h=1.1):
    """A haystack round its pole."""
    lathe(q,0,0,[(-.3,.3),(0.,.36),(.35*h,.42),(.62*h,.32),(.9*h,.1),(h,.03)],'Palha',10)
    q.vertical(0,0,h-.1,h+.22,.02,'Pinho',n=4)


surface('Palha','d9bd74',.95,texture=('b39349',(5.,5.,1.4),.02))


def no_socalco(fn, name, n, d, turn, k=1., folga=(3.2,2.8), lado_=0.):
    """Stand something on terrace n of the south bank at depth d."""
    x, k = curva(n+.42,d)+lado_, k*mini(d)*float(medida(d))
    monumento(fn,name,x,d,turn,k,folga,float(chao(d))+float(medida(d))*(DEGRAU*(n+.06)))
    return x, d


QUINTAS = [no_socalco(quinta,'Quinta de Avintes',3,1.5,-.35,1.02,(6.4,3.4)), no_socalco(lambda q: quinta(q,True,'Granito',1),'Quinta de Avintes',2,9.6,-.5,1.06,(6.4,3.4)),
           no_socalco(lambda q: quinta(q,False,'Cal',1),'Quinta de Avintes',2,22.4,-.42,1.15,(4.,3.6)), no_socalco(lambda q: quinta(q,True,'Granito',1),'Quinta de Avintes',3,27.6,-.5,1.1,(6.4,3.4)),
           no_socalco(lambda q: quinta(q,True,'Reboco creme',2),'Quinta de Avintes',4,-8.4,-.3,1.,(6.4,3.4))]
no_socalco(espigueiro,'Espigueiro',2,3.6,.15,1.05,(2.4,1.2))
no_socalco(espigueiro,'Espigueiro',1,10.8,-.2,1.1,(2.4,1.2))
no_socalco(palheiro,'Palheiro',2,-.6,0.,1.,(1.2,1.2))
no_socalco(palheiro,'Palheiro',2,-1.9,0.,.86,(1.2,1.2))
no_socalco(palheiro,'Palheiro',3,20.9,0.,1.1,(1.2,1.2))
CAPELA = (8.4,15.6)
monumento(capela,'Capela da margem sul',*CAPELA,-.3,1.12*mini(CAPELA[1])*float(medida(CAPELA[1])),(2.8,4.),boden(*CAPELA)+.1)
livre.reserve(CAPELA[0]+.1,CAPELA[1]-4.2,2.5,6.4,fixed=True)
for x,d in QUINTAS[1:4]:
    livre.reserve(x-.2,d-2.6*mini(d),3.*mini(d),3.2*mini(d),fixed=True)

# Vines, maize and orchards on the terraces.
VIDEIRA = ('5f8a36','82a742','a4c256','c7d06a')
vinha = Batch([foliage('Vinha '+h,h) for h in VIDEIRA]+[foliage('Milho '+h,h) for h in ('8aa83e','b8bf55','d9c868')])
estacas = city_parts()


def cepas(n, d0, d1, passo=.4):
    """A row of vines on wires along a contour line."""
    for run in contornos(n,d0,d1,passo):
        for x,d in run:
            k = float(medida(d))*mini(d)**.6
            if not livre.fits(x,d,.3,.3):
                continue
            z = boden(x,d)
            for j in range(5):
                a, h = vento.uniform(0,2*pi), k*vento.uniform(.18,.46)
                p = xyz(x+.1*k*cos(a),d+vento.uniform(-.5,.5)*passo,z+h)
                e = p+xyz(cos(a),sin(a),vento.uniform(-.5,.3))*.17*k
                s = xyz(-sin(a),cos(a),0)*.09*k
                m = p.lerp(e,.5)
                vinha.face([p,m-s,e,m+s],vento.choice((0,1,1,2,2,3)))
            if round(d/passo)%3 == 0:
                estacas.block(x,d,z+.2*k,.03*k,.03*k,.5*k,'Pinho')


def milho(n, d0, d1, passo=.24):
    for run in contornos(n,d0,d1,passo):
        for x,d in run:
            k = float(medida(d))*mini(d)**.6
            if not livre.fits(x,d,.25,.25):
                continue
            x, z = x+vento.uniform(-.05,.05), boden(x,d)
            for j in range(4):
                a = vento.uniform(0,2*pi)
                p = xyz(x,d,z+.1*k*j)
                m, e = p+xyz(.07*cos(a),.07*sin(a),.16)*k, p+xyz(.17*cos(a),.17*sin(a),.12+.1*(j == 3))*k
                s = xyz(-sin(a),cos(a),0)*.024*k
                vinha.face([p,m-s,e,m+s],4 if j < 3 else vento.choice((5,6)))


for d0,d1 in ZONAS:
    for n in range(1,7):
        if (n+int(d0)) % 4 == 1:
            for f in (.16,.34,.52,.7):
                milho(n+f,d0,d1)
        else:
            for f in (.2,.5) if n < 5 else (.35,):
                cepas(n+f,d0,d1)
estacas.draw('Estacas',0,0,0)
ob = vinha.flush('Bank scrub • vinha')
ob['breeze'] = .2

# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Serras do Porto')
montemuro = bd.mountains('Montemuro',[(-31,.8),(-16,1.1),(-8,1.3),(-3,1.7),(.6,2.1),(3,1.9),(5.4,1.25),(7,1.1),(9.4,1.5),(12.5,2.1),(17,2.4),(23,1.8),(31,1.2)],d=216.,foot=.424,
                         haze=.68,sky=.22,rugged=.35,seed=3,detail=.66)
iria = bd.mountains('Santa Iria',[(-31,2.3),(-21,2.6),(-17.5,3.),(-14,2.1),(-10,1.5),(-6,1.6),(-2.6,2.75),(.4,1.8),(3.,1.),(6,.6),(9,.8),(13,1.4),(19,1.9),(31,1.5)],d=178.,foot=.4265,
                    haze=.46,sky=.13,rugged=.55,seed=7,cover=('4f6a58','71835c'),treeline=.8,detail=.76)
flores = bd.hills('Serra das Flores',[(-31,1.7),(-22,2.),(-15,1.5),(-9,1.3),(-5,1.2),(-1,1.15),(2,.75),(4.9,.2),(7.2,.6),(10,1.3),(15,1.8),(20,2.1),(31,1.9)],d=147.,foot=.4285,haze=.31,seed=5,detail=.76,lights=14)
covelo = bd.hills('Covelo',[(-31,1.4),(-20,1.4),(-13,1.),(-7,.75),(-2,.5),(1.4,.2),(3.8,-.3),(5.8,-.2),(8.4,.6),(12,1.2),(18,1.5),(24,1.6),(31,1.4)],d=126.,foot=.431,haze=.19,seed=9,detail=.76,lights=16)
for u,h,a in ((-.4,.85,.2),(.5,.9,1.3),(1.4,.85,.7),(2.4,.9,1.8),(3.3,.8,.4)):
    bd.put(bd.turbine(h,angle=a),'Aerogerador',*montemuro.crest(u),.25,haze=.5,sky=.2,paint=True)

# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Cais, rampa e barcos')


class Rampa(Lugar):
    """Local axes that climb with u, for boats pulled up on the slipway."""
    def __init__(self, into, x, d, z, turn, scale=1., sobe=0.):
        super().__init__(into,x,d,z,turn,scale)
        self.sobe = sobe

    def add(self, vs, fs, m):
        super().add([(u,v,w+self.sobe*u) for u,v,w in vs],fs,m)


trapos = ('c94f3d','f0c04a','3f6fa8','efe6d6','5f8f5a','8a4f7d','2f3f55','e08a4a','d9d2c4')
cabelo = ('49342a','322a23','c9a279','8a8178','2a2422')
pele_ = ('c98f68','e0ad86','a8714e')


def gente(q, u, v, z, h=.5, cor=None, sentado=False, chapeu=None):
    """One person. Seated people have their legs in front of them, towards +u."""
    cor = cor or sorte.choice(trapos)
    calca = sorte.choice(('293445','443b3a','4a595f','594236','c9bda6'))
    if sentado:
        for s in (-1,1):
            q.tube((u,v+s*.07*h,z+.05*h),(u+.27*h,v+s*.07*h,z+.05*h),.05*h,calca,n=4)
            q.tube((u+.27*h,v+s*.07*h,z+.05*h),(u+.29*h,v+s*.07*h,z-.18*h),.04*h,calca,n=4)
        z -= .4*h
    else:
        for s in (-1,1):
            q.tube((u,v+s*.075*h,z),(u,v+s*.04*h,z+.46*h),.052*h,calca,n=4)
    q.vertical(u,v,z+.4*h,z+.81*h,.11*h,cor,.14*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.062*h,sorte.choice(pele_),.083*h,n=6)
    if chapeu:
        q.vertical(u,v,z+.92*h,z+.95*h,.2*h,chapeu,.19*h,n=8)
        q.vertical(u,v,z+.95*h,z+1.05*h,.1*h,chapeu,.08*h,n=6)
    else:
        q.vertical(u,v,z+.92*h,z+1.01*h,.095*h,sorte.choice(cabelo),.06*h,n=6)


PINTURAS = (('c23b2e','f3efe2','2f6aa5'),('2e7a57','f2c84b','f3efe2'),('2f6aa5','f3efe2','c23b2e'),('e3a536','2c5f8f','f3efe2'),('f3efe2','c23b2e','2e7a57'),('3a8aa0','f3efe2','e3a536'))


def valboeiro(q, L=2.5, tinta=0, carga=True, remos=True):
    """The boat of Valbom: slender and flat, painted in bands, with a square stern and a bow that reaches far out over the water."""
    a, b_, c = PINTURAS[tinta%len(PINTURAS)]
    B = .105*L
    secs = [(-.5,.66,.012,.105),(-.3,.92,0.,.082),(-.05,1.,0.,.076),(.16,.86,.004,.09),(.32,.56,.03,.122),(.44,.26,.075,.165),(.53,.055,.13,.208)]
    secs = [(t*L,k*B,z0*L,z1*L) for t,k,z0,z1 in secs]
    def linhas(u, k, z0, z1):
        return [(0.,z0),(.62*k,z0+.02*L*(k/B)),(.86*k,z0+.5*(z1-z0)),(.97*k,z0+.78*(z1-z0)),(1.03*k,z1)]
    for p,q_ in zip(secs,secs[1:]):
        P, R = linhas(*p), linhas(*q_)
        core = ((p[0]+q_[0])/2,0.,(p[3]+q_[3])/2)
        for s in (-1,1):
            for i,m in enumerate(('Breu',a,b_,c)):
                pele(q,[(p[0],s*P[i][0],P[i][1]),(q_[0],s*R[i][0],R[i][1]),(q_[0],s*R[i+1][0],R[i+1][1]),(p[0],s*P[i+1][0],P[i+1][1])],m,core)
            # Gunwale, and the planking inside.
            pele(q,[(p[0],s*P[4][0],p[3]),(q_[0],s*R[4][0],q_[3]),(q_[0],s*.8*R[4][0],q_[3]),(p[0],s*.8*P[4][0],p[3])],c,(core[0],0,core[2]-1))
            pele(q,[(p[0],s*.8*P[4][0],p[3]),(q_[0],s*.8*R[4][0],q_[3]),(q_[0],s*.66*R[1][0],R[1][1]+.012*L),(p[0],s*.66*P[1][0],P[1][1]+.012*L)],'Tábuas',(core[0],s*5.,core[2]))
        q.face([(p[0],-.66*P[1][0],P[1][1]+.012*L),(q_[0],-.66*R[1][0],R[1][1]+.012*L),(q_[0],.66*R[1][0],R[1][1]+.012*L),(p[0],.66*P[1][0],P[1][1]+.012*L)],'Pinho')
    u, k, z0, z1 = secs[0]
    P = linhas(u,k,z0,z1)
    pele(q,[(u,-w,z) for w,z in P[::-1]]+[(u,w,z) for w,z in P[1:]],b_,(0,0,z1))
    pele(q,[(u+.03,-w*.8,z) for w,z in P[::-1]]+[(u+.03,w*.8,z) for w,z in P[1:]],'Tábuas',(-L,0,z1))
    for t in (-.28,-.06,.17):
        q.block(t*L,0,.062*L,.05*L,1.6*B*(.9 if t < .1 else .78),.012*L,'Pinho')
    if carga:
        for t,m in ((-.17,'Rede verde'),(.06,'Rede')):
            lathe(q,t*L,0,[(.02*L,.06*L),(.05*L,.062*L),(.074*L,.03*L)],m,7,stretch=1.1)
    if remos:
        for s in (-1,1):
            q.tube((-.3*L,s*.4*B,.085*L),(.3*L,s*.82*B,.12*L),.007*L,'Pinho',n=4)
            q.block(-.35*L,s*.36*B,.082*L,.12*L,.03*L,.01*L,'Pinho')


RAMPA = (-4.75,-17.5,.0), radians(-46.), 5.9, 3.3
b = city_parts()
f = Lugar(b,*RAMPA[0],RAMPA[1])
W, comp = RAMPA[3]/2, RAMPA[2]
QUEDA = 1.42/comp
f.face([(-.5,-W,.075),(comp,-W,.075-QUEDA*(comp+.5)),(comp,W,.075-QUEDA*(comp+.5)),(-.5,W,.075)],'Calçada clara')
for s in (-1,1):
    pele(f,[(-.5,s*W,.075),(comp,s*W,.075-QUEDA*(comp+.5)),(comp,s*W,-2.),(-.5,s*W,-2.)],'Muralha',(1.,0.,-1.))
    g = Rampa(f,0.,s*W,.075-.5*QUEDA,0.,1.,-QUEDA)
    g.block(comp/2-.25,0.,.03,comp+.5,.24,.09,'Cantaria')
for i in range(1,12):
    u = -.5+i*.5
    Rampa(f,0.,0.,.075-.5*QUEDA,0.,1.,-QUEDA).block(u,0.,.004,.05,2*W-.3,.016,'Cantaria')
for i,(u,v,L,tinta) in enumerate(((1.45,-1.12,2.7,0),(1.75,-.36,2.55,1),(1.5,.42,2.7,2),(1.85,1.14,2.5,3))):
    g = Rampa(f,u,v,.105-QUEDA*(u+.5),pi+(-.05,.03,-.02,.06)[i],1.,QUEDA)
    valboeiro(g,L,tinta,i != 1,i != 2)
b.draw('Rampa dos barcos',0,0,0)


def esteira(name, x, d, a, l, w, n=60, k=1., volta=0.):
    """A wake: two bow waves that open out, and the churned water behind the stern. volta bends it."""
    b, r = city_parts(), Random(round(100*l+7*n))
    def onda(u, v, t, e, m):
        # Bend the straight wake into a curve behind the boat.
        q = min(0.,u+.5*l)
        c = volta*q*abs(q)
        x1, d1 = u*cos(a)-(v+c)*sin(a), u*sin(a)+(v+c)*cos(a)
        h = a+m+atan2(2.*volta*abs(q),1.)
        s, g = cos(h), sin(h)
        p, o = e[0], e[1]
        z = .034+.0011*(len(b.fs)%9)
        b.face([(x1-p*s,d1-p*g,z),(x1+o*g,d1-o*s,z),(x1+p*s,d1+p*g,z),(x1-o*g,d1+o*s,z)],('Espuma','Espuma leve','Espuma fina')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.6*t)*r.uniform(.6,1.2)*k
            onda((.5-1.7*t)*l,s*w*(.12+1.35*t**.8)+r.uniform(-.08,.08)*t,1.25*t,(.38*e,(.022+.03*t)*e),atan2(s*w*1.1*max(t,.03)**-.2,-1.7*l))
    for i in range(round(1.4*n)):
        t = r.random()**2.2
        e = (1-.4*t)*r.uniform(.5,1.2)*k
        onda(-.5*l-.85*l*t,w*r.uniform(-.3,.3)*(1+.5*t),t*r.uniform(.8,1.3),(.42*e,.05*e),r.uniform(-.1,.1))
    b.draw('Esteira • '+name,x,d,agua(d))


def casco(q, L, B, cor, borda, proa=.3, faixa='Casco branco', conves='Pinho', fundo_='Breu', popa=.8):
    """A round-bilged hull with its bow towards +u. borda is the height of the gunwale at stern, waist and bow."""
    ts = [-.5,-.42,-.2,0.,.12,.22,.31,.39,.45,.5]
    def larg(t):
        return max(.03,(1-((t-.5+proa)/proa)**2.2)**.65) if t > .5-proa else 1-(1-popa)*max(0.,(-.3-t)/.2)**1.6
    def alt(t):
        return borda[1]+(borda[2]-borda[1])*max(0.,(t-.02)/.48)**2+(borda[0]-borda[1])*max(0.,(-.15-t)/.35)**2
    def anel(k, z, g=1.):
        lado_ = [(t*L*g,.5*B*larg(t)*k,z(t)) for t in ts]
        return [(u,-v,h) for u,v,h in lado_]+[(u,v,h) for u,v,h in lado_[::-1]]
    rings(q,[anel(.6,lambda t: -.16,.94),anel(.92,lambda t: .025,.97)],fundo_,False)
    rings(q,[anel(.92,lambda t: .025,.97),anel(1.,lambda t: alt(t)-.07)],cor,False)
    rings(q,[anel(1.,lambda t: alt(t)-.07),anel(1.03,lambda t: alt(t)-.05,1.003),anel(1.03,alt,1.003),anel(.94,alt,.99)],faixa,False)
    for a,b in zip(ts,ts[1:]):
        q.face([(a*L*.99,-.475*B*larg(a),alt(a)-.05),(b*L*.99,-.475*B*larg(b),alt(b)-.05),(b*L*.99,.475*B*larg(b),alt(b)-.05),(a*L*.99,.475*B*larg(a),alt(a)-.05)],conves)
    return alt


def balaustre(q, u0, u1, v, z, h=.17, m='Casco branco', passo=.36):
    n = max(2,round((u1-u0)/passo))
    for s in (-1,1):
        for t in (.55,1.):
            q.tube((u0,s*v,z+t*h),(u1,s*v,z+t*h),.009,m,n=3)
        for i in range(n+1):
            q.block(u0+(u1-u0)*i/n,s*v,z+h/2,.013,.013,h,m)


def conves_com_janelas(q, u0, u1, w, z, h, n, vidros_=('Vidro barco','Vidro barco','honey','cool')):
    q.block((u0+u1)/2,0,z+h/2,u1-u0,w,h,'Casco branco')
    for s in (-1,1):
        f = Lugar(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(n):
            quad(f,((i+.5)/n-.5)*(u1-u0-.12),-w/2-.012,.3*h,.76*(u1-u0-.12)/n,.5*h,sorte.choice(vidros_))


def cruzeiro(q, L=6.6, B=1.24):
    """A white cruise boat of the Douro: two decks of cabins, a sun deck with an awning, the wheelhouse forward."""
    alt = casco(q,L,B,'Casco branco',(.36,.32,.5),.16,'2f5f8f','Pinho','2b3d52',.86)
    conves_com_janelas(q,-.45*L,.33*L,B-.14,.27,.32,15)
    q.block(-.06*L,0,.605,.8*L,B-.02,.035,'Casco branco')
    q.block(-.06*L,0,.583,.805*L,B,.018,'2f5f8f')
    conves_com_janelas(q,-.4*L,.27*L,B-.24,.62,.3,12)
    q.block(-.065*L,0,.935,.72*L,B-.08,.035,'Casco branco')
    balaustre(q,-.42*L,.28*L,B/2-.07,.95,.17)
    balaustre(q,-.485*L,-.45*L,B/2-.1,.32,.17)
    # Wheelhouse.
    q.block(.21*L,0,1.0,.42,.78,.12,'Casco branco')
    q.block(.21*L,0,1.14,.39,.74,.18,'Vidro barco')
    q.block(.2*L,0,1.25,.52,.88,.045,'Casco branco')
    q.vertical(.19*L,0,1.27,1.62,.012,'Casco branco',n=4)
    q.block(.19*L,0,1.5,.03,.3,.025,'Casco branco')
    q.block(-.13*L,0,1.26,2.1,.94,.03,'Lona')
    for u in (-1.,0,1.):
        for v in (-.44,.44):
            q.vertical(-.13*L+u,v,.95,1.25,.012,'Casco branco',n=4)
    for i in range(9):
        gente(q,(-.27+.042*i)*L,(-.3,.18,-.06,.34)[i%4],.955,.36)
    for i in range(5):
        q.block((.035+.03*i)*L,(-1)**i*.25,.99,.3,.13,.03,('2f8fb0','f2c84b','f4efe4')[i%3])
    for v in (-1,1):
        for u in (-.3,-.05,.2):
            lathe(q,u*L,v*(B/2+.03),[(.12,.05),(.2,.05)],'2b3d52',6)
    q.tube((-.49*L,0,.36),(-.52*L,0,.98),.012,'Casco branco',n=4)
    bandeiras.append((*q.ponto(-.52*L,0,.97),.42))


bandeiras, luzes = [], []


def quatro_remos(q, n=4, cor='Casco branco', pas='2f6aa5'):
    """A coxed four in the middle of the stroke, or a single scull."""
    L = 1.05+.6*n
    rings(q,[[(u*L,v*w,z) for v,z in ((-1.,.08),(-.6,0.),(.6,0.),(1.,.08),(0.,.1))] for u,w in ((-.5,.008),(-.32,.075),(0.,.1),(.32,.075),(.5,.008))],cor)
    for i in range(n):
        u = (i-(n-1)/2)*.6-.1
        q.vertical(u,0,.08,.28,.05,'f4efe4' if i%2 else 'c23b2e',.06,n=6)
        q.vertical(u,0,.28,.37,.034,pele_[i%3],.04,n=6)
        q.vertical(u,0,.35,.4,.042,cabelo[i%5],.026,n=6)
        for s in ((-1,1) if n == 1 else ((-1)**i,)):
            q.tube((u+.12,s*.04,.2),(u+.26,s*1.0,.03),.009,'Pinho',n=4)
            q.face([(u+.24,s*.84,.055),(u+.32,s*.86,.055),(u+.34,s*1.08,.03),(u+.25,s*1.08,.03)][::s],pas)
            q.tube((u+.02,s*.05,.25),(u+.14,s*.12,.2),.016,pele_[i%3],n=4)
    if n > 1:
        gente(q,(n/2+.02)*.6+.1,0,.1,.38,'2b3d52',True)


def lancha(q, L=1.8, cor='Casco branco', volk=1):
    """A small motor boat with a windscreen."""
    B = .36*L
    casco(q,L,B,cor,(.2,.17,.31),.42,'Casco branco' if cor != 'Casco branco' else '2f5f8f')
    q.block(.12*L,0,.23,.3*L,.62*B,.17,'Casco branco')
    rings(q,[[(-.05*L,-.3*B,.31),(.2*L,-.26*B,.31),(.2*L,.26*B,.31),(-.05*L,.3*B,.31)],[(-.05*L,-.26*B,.46),(.09*L,-.22*B,.46),(.09*L,.22*B,.46),(-.05*L,.26*B,.46)]],'Vidro barco')
    q.block(-.49*L,0,.24,.13,.16,.24,'Breu')
    for i in range(volk):
        gente(q,-.22*L,(-.1,.12)[i%2],.12,.42)


def veleiro(q, L=2.3, cor='2f5f8f'):
    """A yacht at its berth, sails furled."""
    casco(q,L,.31*L,cor,(.22,.18,.3),.42,'Casco branco')
    q.block(.02*L,0,.25,.36*L,.5*.31*L,.13,'Casco branco')
    q.vertical(.1*L,0,.2,2.7,.02,'Zinco',.012,n=5)
    q.tube((.1*L,0,.5),(-.4*L,0,.52),.016,'Zinco',n=4)
    q.tube((.08*L,0,.56),(-.38*L,0,.57),.045,'Lona',.03,n=5)
    for u in (.49,-.49):
        q.tube((.1*L,0,2.66),(u*L,0,.28),.0045,'Zinco',n=3)


# The small marina below the promenade.
MARINA = (-7.6,-31.5), radians(-14.)
b = city_parts()
f = Lugar(b,*MARINA[0],agua(-30.),MARINA[1])
for u,v,w,l in ((3.9,0.,8.6,.9),(2.2,-1.35,.42,1.9),(4.6,-1.35,.42,1.9),(7.,-1.35,.42,1.9),(3.4,1.35,.42,1.9),(5.9,1.35,.42,1.9)):
    f.block(u,v,.1 if w > 5. else .108,w,l,.14,'Pinho')
    f.block(u,v,.03,w-.06,l-.06,.16,'Betão')
for u,v in ((.3,.55),(4.,.55),(8.,.55),(2.2,-2.4),(4.6,-2.4),(7.,-2.4),(3.4,2.4),(5.9,2.4)):
    f.vertical(u,v,-.6,.95,.06,'Betão',n=7)
    lathe(f,u,v,[(.95,.07),(1.06,.01)],'Casco branco',7)
f.block(-.9,.1,.62,1.9,.7,.06,'Pinho')                              # gangway from the quay
for v in (-.22,.42):
    f.tube((-1.8,v,1.45),(.1,v,.6),.015,'Zinco',n=4)
for u,v,t,fn in ((1.35,-1.5,pi/2,lambda q: lancha(q,1.9)),(3.35,-1.5,-pi/2,lambda q: veleiro(q,2.3)),(5.7,-1.5,pi/2,lambda q: lancha(q,2.,'2e7a57')),(8.,-1.45,-pi/2,lambda q: lancha(q,1.8,'c23b2e')),
                 (2.4,1.5,-pi/2,lambda q: valboeiro(q,2.4,4)),(4.6,1.5,pi/2,lambda q: veleiro(q,2.5,'Casco branco')),(6.9,1.5,-pi/2,lambda q: lancha(q,2.1))):
    fn(Lugar(f,u,v,0.,t+sorte.uniform(-.05,.05)))
for u,v in ((1.2,.1),(5.2,-.1),(6.4,.15)):
    gente(f,u,v,.17,.48)
b.draw('Marina de Gramido',0,0,0)
luzes += [(*f.ponto(u,.3,1.1),20.) for u in (1.6,5.4)]

# On the river.
b = city_parts()
CRUZEIRO = 6.42,-8.9,radians(250.)
cruzeiro(Lugar(b,CRUZEIRO[0],CRUZEIRO[1],agua(-9.),CRUZEIRO[2]))
b.draw('Cruzeiro do Douro',0,0,0)
esteira('Cruzeiro',*CRUZEIRO,6.6,1.4,90,1.1,.03)
for i,(x,d) in enumerate(((1.6,-22.6),(5.3,-19.6),(8.7,-16.8))):
    b, a = city_parts(), radians(222.)
    quatro_remos(Lugar(b,x,d,agua(d)-.02,a),4,'Casco branco',('2f6aa5','c23b2e','2e7a57')[i])
    b.draw('Remadores',0,0,0)
    esteira('Remadores',x,d,a,3.4,.42,22,.5)
b = city_parts()
q = Lugar(b,5.6,-1.2,agua(-1.),radians(112.),.94)
valboeiro(q,2.5,1,True,False)
gente(q,-.75,0,.2,.52,'3f6fa8',chapeu='Palha')
q.tube((-.8,.12,.75),(-1.75,.2,-.05),.014,'Pinho',n=4)
for t,(x,d,a,tinta) in enumerate(((5.05,.7,1.75,0),(4.72,2.7,1.8,2),(-2.6,-17.2,.62,5))):
    k = mini(d)
    valboeiro(Lugar(b,x,d,agua(d),a,k),2.4,tinta,t != 1)
b.draw('Valboeiros',0,0,0)
esteira('Valboeiro',5.6,-1.2,radians(112.),2.4,.4,18,.5)
b = city_parts()
for x,d,a,tinta in ((2.6,-33.5,radians(24.),2),(9.6,-43.,radians(151.),0)):
    # Fishing for shad: one man hauls the net over the side, the other keeps the boat against the stream.
    q = Lugar(b,x,d,agua(d),a)
    valboeiro(q,2.6,tinta,False,False)
    gente(q,.42,-.05,.19,.52,'f0c04a',chapeu='2f3f55')
    gente(q,-.8,0.,.19,.52,'3f6fa8',chapeu='Palha')
    q.tube((-.86,.1,.75),(-1.9,.3,-.05),.013,'Pinho',n=4)
    q.tube((.5,-.16,.5),(.75,-.5,.02),.02,'Rede',.05,n=5)
    for i in range(15):
        t = i/14
        q.block(.75+1.9*sin(1.5*t),-.5-1.7*t,.035,.055,.055,.05,'Laranja')
for i,(x,d,a,cor) in enumerate(((.4,-47.,1.9,'e8542f'),(1.8,-45.2,2.1,'f2c230'),(3.3,-47.4,1.8,'2b9ab8'),(6.2,-29.6,2.5,'e8542f'))):
    q = Lugar(b,x,d,agua(d)+.01,a)
    rings(q,[[(u*1.5,v*w,z) for v,z in ((-1.,.06),(-.6,0.),(.6,0.),(1.,.06),(0.,.11))] for u,w in ((-.5,.006),(-.3,.1),(0.,.13),(.3,.1),(.5,.006))],cor)
    gente(q,-.06,0,.1,.44,('2b3d52','c94f3d','f0c04a')[i%3],True)
    for s in (-1,1):
        q.tube((.02,0.,.3),(.12*s,s*.52,.3+.2*s),.008,'Breu',n=3)
        q.block(.12*s,s*.58,.3+.22*s,.05,.16,.02,'f4efe4')
b.draw('Barcos de pesca',0,0,0)


def gaivota(q, x, d, z, a, w=.34):
    f = Lugar(q,x,d,z,a)
    f.tube((-.11,0,0),(.1,0,.015),.028,'Casco branco',.012,n=5)
    for s in (-1,1):
        for keer in (1,-1):
            f.face([(.05,0,.02),(.03,s*.5*w,.09),(-.02,s*.5*w,.085),(-.05,0,.02)][::keer],'Casco branco')
            f.face([(.03,s*.5*w,.09),(-.04,s*w,.05),(-.02,s*.5*w,.085)][::keer],'Zinco')


b = city_parts()
for x,d,z,a in ((8.8,-13.6,1.9,2.2),(9.9,-12.4,2.5,2.5),(8.1,-6.2,3.,2.),(-1.4,-26.,1.6,.6),(.1,-27.6,2.2,.9),(5.,-38.,1.8,1.4)):
    gaivota(b,x,d,z,a)
b.draw('Gaivotas',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Passeio ribeirinho')
rua_ = city_parts()


def candeeiro(x, d, z, h=1.5, potencia=0., braco=None):
    """A cast-iron lamp of the promenade. Only some carry a real light."""
    lathe(rua_,x,d,[(z,.05*h),(z+.1*h,.034*h),(z+.2*h,.018*h),(z+.78*h,.013*h),(z+.8*h,.045*h)],'Ferro',6)
    lathe(rua_,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'opal',6)
    lathe(rua_,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Ferro',6)
    if potencia:
        luzes.append((x,d,z+.86*h,potencia))


def banco(x, d, z, turn):
    f = Lugar(rua_,x,d,z,turn)
    for u in (-.32,.32):
        f.block(u,0,.09,.05,.22,.18,'Cantaria')
    f.block(0,-.03,.2,.86,.22,.035,'Pinho')
    f.block(0,.09,.36,.86,.03,.12,'Pinho')


def deslocado(x, d, a, o):
    """o metres to the left of a line with heading a."""
    return x-o*sin(a), d+o*cos(a)


passeio = passos(MARGEM,5.2,2.4)
for i,(x,d,a) in enumerate(passeio):
    if hypot(x+4.75,d+17.5) < 2.6 or hypot(x-5.2,d+5.2) < 1.2:
        continue
    candeeiro(*deslocado(x,d,a,.78),.0,1.55,54.)
for i,(x,d,a) in enumerate(passos(MARGEM,5.2,5.)):
    if d > -24.5 or d < -70.:
        continue
    X, D = deslocado(x,d,a,3.4)
    planta(X,D,sorte.uniform(3.1,3.6),'platano',1.05,0.,0.,3)
    lathe(rua_,X,D,[(.014,.42),(.03,.42)],'Terra',8,pi/8)
    banco(*deslocado(x,d,a,2.55),.012,a+pi/2+pi)
for x,d,h in ((2.35,.6,2.9),(1.2,4.4,2.6),(.35,8.2,2.2)):
    planta(x,d,h,'platano',1.05,0. if d < 2. else None,0.,3)
    lathe(rua_,x,d,[(boden(x,d)+.06,.4),(boden(x,d)+.08,.4)],'Terra',8,pi/8)
for x,d,a in ((-9.2,-17.8,radians(222.)),(-6.4,-15.2,radians(222.)),(.2,-10.9,radians(222.)),(2.3,-8.6,radians(215.))):
    banco(x,d,.012,a+pi/2)

# Nets hang up to dry beside the slipway.
def rede(x, d, turn, w=1.7, h=.72, m='Rede'):
    f = Lugar(rua_,x,d,.012,turn)
    for u in (-w/2,w/2):
        f.tube((u,0,0),(u,0,h+.24),.022,'Tábuas',n=5)
    f.tube((-w/2,0,h+.18),(w/2,0,h+.18),.012,'Tábuas',n=4)
    flecha = lambda u: h+.17-.07*sin(pi*(u/w+.5))
    n = 11
    for i in range(-5,n+1):
        for s in (-1,1):
            # Diagonal meshes, cut off at the edges of the net.
            u0, u1 = -w/2+i*w/n, -w/2+(i+5)*w/n
            a, c = max(0.,(-w/2-u0)/(u1-u0)), min(1.,(w/2-u0)/(u1-u0))
            if c <= a:
                continue
            p, q = (u0+a*(u1-u0),a), (u0+c*(u1-u0),c)
            z0, z1 = (.1+(flecha(e[0])-.1)*(e[1] if s > 0 else 1-e[1]) for e in (p,q))
            f.face([(p[0]-.008,-.012*s,z0),(p[0]+.008,-.012*s,z0),(q[0]+.008,-.012*s,z1),(q[0]-.008,-.012*s,z1)],m)
    for i in range(8):
        f.block((i+.5)/8*w-w/2,0,.09,.05,.05,.05,'Laranja')


for x,d,t,m in ((-9.1,-20.2,.62,'Rede verde'),(-7.4,-18.9,.7,'Rede'),(-1.9,-13.6,.72,'Rede')):
    rede(x,d,t,1.75,.74,m)
f = Lugar(rua_,-2.6,-14.5,.012,.75)
for u,v,m in ((0.,0.,'Rede'),(.42,.12,'Rede verde')):
    lathe(f,u,v,[(0.,.26),(.09,.24),(.17,.1)],m,8)
for u,v in ((-.5,.1),(-.62,-.16),(.85,-.05)):
    f.block(u,v,.1,.26,.2,.2,'Pinho')
# A boat upside down on trestles, being tarred.
f = Lugar(rua_,-8.3,-22.4,.34,1.3)
for u in (-.7,.55):
    f.block(u,0,-.2,.08,.6,.06,'Pinho')
    for v in (-.24,.24):
        f.block(u,v,-.27,.05,.05,.24,'Pinho')
casco_virado = [[(t*2.3,s*k*.24,z) for s,z in ((-1.,0.),(-.8,.17),(.8,.17),(1.,0.))] for t,k in ((-.5,.66),(-.2,.98),(.1,.94),(.34,.55),(.5,.08))]
for a,b in zip(casco_virado,casco_virado[1:]):
    for i,m in enumerate(('c23b2e','Breu','c23b2e')):
        pele(f,[a[i],b[i],b[i+1],a[i+1]],m,((a[0][0]+b[0][0])/2,0,-.1))
f.face([casco_virado[0][i] for i in (3,2,1,0)],'f3efe2')

# Cafe tables beside the manor.
def guarda_sol(x, d, r=.62, h=1.02, m='Lona', gente_=2):
    lathe(rua_,x,d,[(.014,.16),(.05,.16),(.055,.02),(h,.018)],'Ferro',7)
    lathe(rua_,x,d,[(h-.13,r),(h-.1,r),(h+.1,.03),(h+.15,.02)],m,8,pi/8)
    lathe(rua_,x,d,[(.36,.27),(.385,.27)],'Casco branco',10)
    a0 = sorte.uniform(0,pi)
    for i in range(3):
        a = a0+i*2*pi/3
        f = Lugar(rua_,x+.5*cos(a),d+.5*sin(a),.012,a+pi)
        f.block(0,0,.2,.22,.22,.025,'Pinho')
        f.block(-.1,0,.33,.025,.22,.2,'Pinho')
        for e in (-.09,.09):
            f.block(e,0,.1,.02,.2,.2,'Ferro')
        if i < gente_:
            gente(f,-.03,0,.22,.46,None,True)


for x,d,n in ((1.75,-3.5,2),(2.95,-2.7,3),(1.35,-2.,1),(2.6,-1.2,2),(3.5,-4.4,2)):
    guarda_sol(x,d,.62,1.02,'Lona' if n != 1 else 'Casco branco',n)

# The lookout with the heart of gold filigree.
MIRADOURO = 5.35,-5.3
lathe(rua_,*MIRADOURO,[(-1.95,1.12),(-.02,1.12),(-.02,1.22),(.058,1.22)],'Muralha',20)
lathe(rua_,*MIRADOURO,[(.03,1.05),(.066,1.05)],'Calçada clara',20)


def coracao(q, H=2.05):
    """A heart in gold filigree, as the goldsmiths of Gondomar make them: a double rim, scrolls inside and a flame on top."""
    k = H/38.
    curva_ = lambda t, e=1.: (e*k*16*sin(t)**3, 1.02*H*.5+e*k*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))+k*1.5)
    def fio(points, r, n=5):
        for (a,b),(c,d) in zip(points,points[1:]):
            q.tube((a,0.,b),(c,0.,d),r,'Ouro',n=n)
    n = 44
    fio([curva_(2*pi*i/n) for i in range(n+1)],.056,6)
    fio([curva_(2*pi*i/n,.82) for i in range(n+1)],.03,5)
    for i in range(30):
        # Beads between the two rims.
        u, z = curva_(2*pi*(i+.5)/30,.91)
        q.block(u,0.,z,.07,.06,.07,'Ouro')
    def voluta(u, z, r, a, s=1, voltas=1.6):
        m = 15
        fio([(u+r*(1-.86*i/m)*cos(a+s*2*pi*voltas*i/m),z+r*(1-.86*i/m)*sin(a+s*2*pi*voltas*i/m)) for i in range(m+1)],.022,4)
    for s in (-1,1):
        for u,z,r,a in ((.36,1.36,.235,-.6),(.63,1.5,.14,.6),(.19,.93,.17,.4),(.47,1.03,.15,-.2),(.13,.6,.105,1.),(.16,1.6,.115,-1.4),(.4,1.66,.09,.3),(.66,1.24,.1,2.),(.3,.72,.09,-.9),(.1,1.2,.085,2.4)):
            voluta(s*u*H/2.05,z*H/2.05,r*H/2.05,a if s > 0 else pi-a,s)
    fio([(0.,.36*H/2.05),(0.,1.28*H/2.05)],.017,4)
    # The flame above the cleft.
    z = 1.62*H/2.05
    for t,h in ((-.62,.42),(-.3,.55),(0.,.62),(.3,.55),(.62,.42)):
        fio([(0.,z),(.5*h*sin(t)-.04*cos(t),z+.5*h*cos(t)),(h*sin(t),z+h*cos(t)),(.5*h*sin(t)+.05*cos(t),z+.52*h*cos(t)),(0.,z)],.022,4)
        q.block(h*sin(t),0.,z+h*cos(t)+.02,.055,.05,.055,'Ouro')


f = Lugar(rua_,*MIRADOURO,.066,.08)
f.block(0,0,.13,.95,.5,.26,'Cantaria')
f.block(0,0,.29,.78,.38,.07,'Cantaria')
coracao(Lugar(f,0,0,.2))
for i in range(9):
    a = -1.75+i*3.1/8
    lathe(rua_,MIRADOURO[0]+1.1*cos(a),MIRADOURO[1]+1.1*sin(a),[(.058,.03),(.36,.024),(.4,.034),(.42,.01)],'Ferro',6)
    if i < 8:
        c = a+3.1/8
        for h in (.2,.36):
            rua_.tube((MIRADOURO[0]+1.1*cos(a),MIRADOURO[1]+1.1*sin(a),h),(MIRADOURO[0]+1.1*cos(c),MIRADOURO[1]+1.1*sin(c),h),.012,'Ferro',n=4)

# The flag before the manor.
x, d = no_solar(-5.6,-4.2)
lathe(rua_,x,d,[(0.,.1),(.12,.1),(.13,.035),(3.5,.022),(3.52,.05),(3.6,.02)],'Casco branco',7)
tricolour('Bandeira de Portugal',x+.03,d,3.44,1.02,('1f7a4a','1f7a4a','c8342e','c8342e','c8342e'),-.25,vertical=True)
for x,d,z,w in bandeiras:
    tricolour('Bandeira do cruzeiro',x,d,z,w,('1f7a4a','1f7a4a','c8342e','c8342e','c8342e'),.9,vertical=True)

grupos = [(*deslocado(x,d,a,sorte.uniform(1.2,2.4)),.02,sorte.choice((1,2,2,3))) for x,d,a in passos(MARGEM,3.7,1.6) if -70. < d and hypot(x+4.75,d+17.5) > 2.8]
grupos += [(*no_solar(u,v),.0,n) for u,v,n in ((1.75,-3.3,3),(3.4,-3.1,2),(-6.1,-3.6,2),(-10.6,-1.2,2),(-8.4,-3.7,2),(.2,-3.5,2))]+[(4.6,-6.4,.07,2),(5.95,-5.75,.07,1),(-5.2,-19.2,-.36,1)]
strollers('Gente no passeio',31,grupos,trapos,.5)
strollers('Gente na Marginal',33,[(*deslocado(x,d,a,(-1.25 if i%2 else 1.25)*float(medida(d))*max(.6,mini(d))),boden(x,d)+.09,sorte.choice((1,2,2))) for i,(x,d,a) in enumerate(passos(RUA,4.3,2.))],trapos,.45)


def pescador(x, d, a):
    """An angler on the edge of the quay, his rod over the water."""
    f = Lugar(rua_,x,d,.06,a)
    gente(f,0,0,0.,.5,chapeu=sorte.choice(('Palha','2f3f55')))
    f.tube((.08,.06,.3),(1.5,.02,.86),.009,'Pinho',.004,n=4)
    f.tube((1.5,.02,.86),(1.56,.02,-1.),.0012,'Rede',n=3)
    f.block(-.25,.2,.07,.18,.16,.15,'2f6aa5')


for x,d,a in passos(MARGEM,9.7,6.4):
    if d > -48. and hypot(x+4.75,d+17.5) > 3. and hypot(x-5.2,d+5.2) > 2. and d < 2.:
        pescador(*deslocado(x,d,a,.2),a-pi/2+sorte.uniform(-.3,.3))


def bicicleta(x, d, z, a, cor):
    f = Lugar(rua_,x,d,z,a,.95)
    for u in (-.27,.27):
        for i in range(10):
            e, g = i*pi/5, (i+1)*pi/5
            f.tube((u+.17*cos(e),0,.17+.17*sin(e)),(u+.17*cos(g),0,.17+.17*sin(g)),.012,'Breu',n=3)
    for p,q in (((-.27,.17),(-.08,.36)),((-.08,.36),(.2,.38)),((.2,.38),(.27,.17)),((-.02,.17),(.2,.38)),((-.02,.17),(-.1,.42)),((.2,.38),(.17,.5))):
        f.tube((p[0],0,p[1]),(q[0],0,q[1]),.013,cor,n=4)
    gente(f,-.07,0,.24,.46,cor,chapeu='f4efe4')


for x,d,a in passos(MARGEM,17.,9.):
    if d < -20.:
        bicicleta(*deslocado(x,d,a,1.9),.012,a+(pi if sorte.random() < .5 else 0.),sorte.choice(trapos))
for i,(x,d,a) in enumerate(passos(RUA,6.4,2.)):
    k = float(medida(d))*max(.6,mini(d))
    if d < 24.:
        X, D = deslocado(x,d,a,(1.32 if i%2 else -1.32)*k)
        candeeiro(X,D,boden(x,d)+.07,1.6*k,50.*k*k if i%2 == 0 else 0.)
for x,d,a in passos([p for p in RUA if p[1] < 14.],1.7):
    k = float(medida(d))
    f = Lugar(rua_,x,d,boden(x,d)+.027,a)
    f.face([(-.36*k,-.022*k,0),(.36*k,-.022*k,0),(.36*k,.022*k,0),(-.36*k,.022*k,0)],'Casco branco')
rua_.draw('Passeio',0,0,0)

from civic import saloon
for i,(x,d,a) in enumerate(passos(RUA,7.3,3.)):
    k = float(medida(d))*max(.6,mini(d))
    s = 1 if i%2 else -1
    X, D = deslocado(x,d,a,s*.46*k)
    if d < 22.:
        saloon('Carro',X,D,boden(x,d)+.02-.0*k,1.24*k,a+(pi if s > 0 else 0.),sorte.choice(('c23b2e','f3efe2','2f5f8f','9aa3a8','2b3238','d9a441','5f7f6a')))

# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Praias, garças e bosques')


BANCO = 7.55,5.2,radians(101.)


def banco_de_areia(L=2.9, B=.74, n=26, m=7):
    x, d, a = BANCO
    pts = [xyz(x,d,agua(d)+.15)]
    for j in range(1,m+1):
        t = j/m
        for i in range(n):
            e = 2*pi*i/n
            r = t*(1.+.12*sin(2*e+.6)+.08*sin(5*e))
            u, v = L*r*cos(e), B*r*sin(e)
            pts.append(xyz(x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a),agua(d)+.15-.3*t**2.2+.012*sin(7*u+4*v)))
    faces = [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,m) for i in range(n)]
    mesh('Shore',pts,faces,'Areia',True)


banco_de_areia()


def garca(q, x, d, z, a, h=.5, m='Casco branco', pesca=False):
    """A heron or an egret on its long legs."""
    f = Lugar(q,x,d,z,a,h/.5)
    for v in (-.025,.025):
        f.tube((0,v,0),(.01,v,.22),.007,'Breu',n=3)
    f.tube((-.15,0,.21),(-.02,0,.25),.012,m,.05,n=6)
    f.tube((-.02,0,.25),(.09,0,.3),.05,m,.028,n=6)
    neck = ((.09,.3),(.15,.28),(.2,.2),(.27,.16)) if pesca else ((.09,.3),(.13,.36),(.1,.42),(.12,.48))
    for p,q_ in zip(neck,neck[1:]):
        f.tube((p[0],0,p[1]),(q_[0],0,q_[1]),.016,m,n=5)
    u, w = neck[-1]
    f.tube((u-.01,0,w),(u+.05,0,w-.005),.02,m,.013,n=5)
    f.tube((u+.05,0,w-.005),(u+.15,0,w-(.05 if pesca else .015)),.008,'e3a536',.002,n=4)


b = city_parts()
for i,(u,v,a,pesca) in enumerate(((-1.7,.1,2.6,False),(-.6,-.3,3.6,True),(.7,.15,.5,False),(1.9,-.1,2.9,False),(2.3,.35,4.,True))):
    x, d, t = BANCO
    X, D = x+u*cos(t)-v*sin(t), d+u*sin(t)+v*cos(t)
    garca(b,X,D,agua(d)+.1,a,.56,'Casco branco' if i%2 else 'Zinco',pesca)
b.draw('Garças',0,0,0)


def canicos(x, d, n=16, h=.42, r=.3):
    """A stand of reeds."""
    z, k = max(boden(x,d),agua(d)-.1), float(medida(d))
    span = TreeSpan(x,d,z,folha)
    for _ in range(n):
        a, q = vento.uniform(0,2*pi), r*k*sqrt(vento.random())
        p = xyz(x+q*cos(a),d+q*sin(a),z)
        e = p+xyz(.12*cos(a),.12*sin(a),1.)*h*k*vento.uniform(.7,1.2)
        s = xyz(.016,-.007,0)*k
        folha.face([p-s,p+s,p.lerp(e,.6)+s*.8,e,p.lerp(e,.6)-s*.8],vento.choice((2,3,15,16,17)))
    span.finish()


juncos = []
for line,s,d0,d1,passo in ((SUL,-1.,-66.,46.,1.15),(NORTE,1.,9.,46.,1.5)):
    for x,d,a in passos(line,passo):
        if d0 < d < d1 and sin(.62*d+x)+.6*sin(1.7*d) > .35:
            juncos.append((*deslocado(x,d,a,s*vento.uniform(-.3,.35)*float(medida(d))),20,.44))
for u,v in ((2.5,-.3),(2.8,0.),(2.5,.4),(2.,.62),(1.1,.7)):
    x, d, t = BANCO
    juncos.append((x+u*cos(t)-v*sin(t),d+u*sin(t)+v*cos(t),22,.46))
juncos.sort(key=lambda q: -q[1])


def bosque(tentativas, d0, d1, escolhe):
    """Try places at random. escolhe(x, d) returns height, kind and spread, or None."""
    for _ in range(tentativas):
        d = vento.uniform(d0,d1)
        x = lens.x+vento.uniform(-1.,1.)*(lens.reach(d)+(5. if d < -14. else 1.))
        t = escolhe(x,d)
        if t:
            # Deep in the woods of the south bank fewer leaves are enough.
            planta(x,d,*t,perto=1 if x > 8. and d < -12. and float(lado(SUL,x,d)) < -4.5 else None)


def mata_sul(x, d):
    s = -float(lado(SUL,x,d))
    if s < .9:
        return None
    k = mini(d)**.8
    if s < 3.:
        return (vento.uniform(1.7,2.7)*k,vento.choice(('salgueiro','salgueiro','carvalho')),1.05) if vento.random() < .5 else None
    if d > -13. and (s < 15.5 or d > 11.) and (d < 11. or float(mata(x,d)) < .5):
        return None
    if s < 8.:
        return vento.uniform(2.2,3.2)*k, vento.choice(('carvalho','carvalho','eucalipto','oliveira')), 1.05
    kind = vento.choice(('eucalipto','eucalipto','pinheiro','pinheiro','carvalho'))
    return (vento.uniform(3.8,5.2) if kind == 'eucalipto' else vento.uniform(2.8,3.8))*k, kind, 1.1


def quintais(x, d):
    """Gardens of Valbom."""
    r = float(lado(ESTRADA,x,d))
    if r < 2.4 or float(lado(NORTE,x,d)) < 4.6:
        return None
    k = mini(d)**.8
    kind = vento.choice(('laranjeira','laranjeira','oliveira','carvalho','camelia','camelia','pinheiro','cipreste'))
    h = dict(laranjeira=1.5,oliveira=1.7,camelia=1.7,carvalho=2.5,pinheiro=3.,cipreste=2.8)[kind]
    return h*vento.uniform(.85,1.2)*k, kind, 1.1


# The garden of the manor first.
for u,v,h,kind in ((-5.9,2.9,3.3,'carvalho'),(-8.6,3.4,2.9,'camelia'),(-11.2,2.4,2.4,'camelia'),(-1.6,4.4,4.1,'carvalho'),(1.4,4.5,3.8,'pinheiro'),(4.6,3.9,3.5,'carvalho'),(6.5,3.4,2.6,'camelia'),
                   (-6.2,-4.5,1.35,'laranjeira'),(-7.9,-4.8,1.4,'laranjeira'),(-9.6,-5.1,1.35,'laranjeira'),(-11.3,-5.5,1.4,'laranjeira'),(-3.9,-4.05,1.05,'camelia'),(-2.2,-3.9,1.,'camelia'),(-13.4,-3.6,2.7,'platano'),(-12.4,-1.2,2.2,'camelia')):
    planta(*no_solar(u,v),h,kind,1.05,-.05,0.)
# Willows and boulders break the line of the beaches.
pedras = city_parts()
for line,s,d0,d1,passo in ((SUL,-1.,-68.,58.,.62),(NORTE,1.,CAIS+2.,58.,.62)):
    for x,d,a in passos(line,passo):
        if not d0 < d < d1:
            continue
        k = float(medida(d))*mini(d)**.4
        if sin(.47*d+.9)+.7*sin(1.13*d+2.) > .1 and d < 24.:
            planta(*deslocado(x,d,a,s*vento.uniform(.75,1.5)*float(medida(d))),vento.uniform(1.,1.75)*k,vento.choice(('salgueiro','salgueiro','carvalho')),1.35,None,.22*k,1)
        for _ in range(2):
            if vento.random() < .34:
                X, D = deslocado(x,d,a,s*vento.uniform(-.25,.7)*float(medida(d)))
                r, z = vento.uniform(.07,.2)*k, max(boden(X,D),agua(D)-.06)
                g, n = vento.uniform(0,1), 6
                aneis = [[(X+r*q*vento.uniform(.8,1.15)*cos(2*pi*(j+g)/n),D+r*q*vento.uniform(.8,1.15)*sin(2*pi*(j+g)/n),z+h*r) for j in range(n)] for q,h in ((1.05,-.4),(1.,.25),(.55,.62))]
                rings(pedras,aneis,'Granito' if vento.random() < .6 else 'Enrocamento')
pedras.draw('Penedos',0,0,0)
bosque(1500,-66.,-6.,lambda x,d: mata_sul(x,d) if x > 8. else None)
bosque(1100,-6.,24.,lambda x,d: mata_sul(x,d) if x > 5. else None)
bosque(1500,-66.,24.,lambda x,d: quintais(x,d) if x < 0. else None)
# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Rio acima')


def barragem(d=50.):
    """The dam of Crestuma-Lever: eight gates between concrete piers, with a road on top."""
    x0, x1, k = float(an(NORTE,d))-.35, float(an(SUL,d))+.35, float(medida(d))
    b, w = city_parts(), (x1-x0)/k
    b.block(0,0,.06,w,.3,.5,'Betão')
    for i in range(9):
        b.block((i/8-.5)*w*.97,-.04,.42,.13,.5,1.05,'Betão')
        b.block((i/8-.5)*w*.97,.02,1.,.2,.34,.12,'Reboco branco')
    b.block(0,.06,.84,w,.24,.09,'Betão')
    for i in range(8):
        c = ((i+.5)/8-.5)*w*.97
        b.block(c,.02,.5,w/8-.15,.05,.4,'2f6f78')
        pele(b,[(c-.13,-.18,.3),(c+.13,-.18,.3),(c+.17,-.6,.03),(c-.17,-.6,.03)],'Espuma',(c,1.,-1.))
    b.block(-w/2-.3,.1,.5,.8,.7,1.4,'Reboco branco')
    b.block(-w/2-.3,-.26,.75,.6,.02,.3,'honey')
    bd.put(b,'Barragem de Crestuma-Lever',(x0+x1)/2,d,agua(d),0.,haze=vale.air(d)*.7,flood=.4,scale=k)


barragem()


def terra_livre(x, d):
    """Where the kit may lay out the far town, villages and fields."""
    k = float(medida(d))
    n, s = float(lado(NORTE,x,d))/k, -float(lado(SUL,x,d))/k
    if n > 0.:
        return n > 2. and d > 25. and float(crasto(x,d)) < .14 and float(mata(x,d)) < .6
    return s > 2.6 and d > 32. and float(mata(x,d)) < .6


def uso(x, d):
    """Town around Gondomar on the left, scattered farms elsewhere."""
    g = sorte.random()
    if x < -9.-.05*(d-30.) and d < 82.:
        return 'villas' if g < .6 else 'quarter' if g < .86 else 'park'
    return 'field' if g < .52 else 'villas' if g < .84 else 'copse'


for _ in range(6400):
    d = 23.+81.*vento.random()**.85
    x = lens.x+vento.uniform(-1.,1.)*(lens.reach(d)+1.)
    k = float(medida(d))
    n, s = float(lado(NORTE,x,d))/k, -float(lado(SUL,x,d))/k
    if max(n,s) < .5 or (n > 0. and d < 25.) or not livre.fits(x,d,.7*k,.7*k):
        continue
    m = float(mata(x,d))
    if vento.random() < (.97*m if m > .3 else .5 if max(n,s) < 1.7 and sin(.7*d) > -.3 else .05 if d > 24. else 0.):
        vale.tree(x,d,vento.uniform(.42,.72)*k)
for x,d,a in passos([p for p in ESTRADA if 26. < p[1] < 80.],2.6):
    vale.spark(x+.4,d,1.6)
for x,d,t,h in ((1.05,33.,.3,1.35),(8.9,36.5,-.4,1.3),(-3.6,57.,.4,1.5)):
    monumento(lambda q: capela(q,1.6,3.,1.6,1.2,nivel=1),'Capela no vale',x,d,t,h*mini(d)*float(medida(d)),(3.4,4.4))
vale.fill(uso,where=terra_livre,fit=True,drape=True,walls=('f6efe0','efe0c2','f4e7d2','e8c98f','e6bfa8','f8f4ea','dcd6ca'),roofs=('b0603c','a4573a','bf7448','96523a'),roof='hip',
          old=('hip','gable'),rise=.32,lamps=5,lit=.3,glow=.6,paving='a89d8e',lawn='86a050',crops=('8fa653','b9b562','a3b157','7f9a4c','c9bd70','9a8a5e'),trees=('4a6a3a','66833f','3a5a38','7f9a4a'),
          pines=.1,cypress=.03,leafy=.7)
vale.stats()

# ---------------------------------------------------------------------------------------------------------------------
plantadas.sort()
for i,(d,x,h,kind,larga,z,perto) in enumerate(plantadas[::-1]):
    if kind == 'cipreste':
        cipreste(x,d,h,z)
    else:
        arvore(x,d,h,kind,z,larga,perto)
    if i%24 == 23:
        recolhe()
recolhe()
for i,(x,d,n,h) in enumerate(juncos):
    canicos(x,d,n,h)
recolhe()
print('ARVORES',len(plantadas),flush=True)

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
for u,v,z,p,watts in ((-.3,-6.2,.2,(-.2,-2.3,2.4),46.),(2.2,-6.4,.2,(1.8,-2.3,2.6),50.),(4.8,-5.6,.2,(4.,-2.3,2.5),46.),(-3.9,-6.4,.2,(-3.2,-2.5,1.6),34.),(-7.2,-3.4,.2,(-4.7,-.4,1.4),26.),(-7.,3.6,.6,(-4.7,2.6,1.6),14.)):
    holofote('Casa Branca • Luz',(*no_solar(u,v),z),(*no_solar(*p[:2]),p[2]),watts,.7)
q = Lugar(Lugar(city_parts()),*IGREJA,boden(*IGREJA)+.12,.36,1.08*mini(IGREJA[1])*float(medida(IGREJA[1])))
for u,v,z,p,watts in ((.6,-6.4,.6,(.2,-2.8,2.),26.),(-3.6,-6.2,1.,(-1.9,-2.8,3.6),26.)):
    holofote('Igreja • Luz',q.ponto(u,v,z),q.ponto(*p),watts,.5)
q = Lugar(Lugar(city_parts()),*CAPELA,boden(*CAPELA)+.1,-.3,.7)
holofote('Capela • Luz',q.ponto(.3,-3.6,.5),q.ponto(0.,-1.3,1.),10.,.4)
q = Lugar(Lugar(city_parts()),*CRASTO,boden(*CRASTO),.5,.36)
holofote('Santo Isidoro • Luz',q.ponto(.6,-6.,1.),q.ponto(0.,-1.4,1.),9.,.4)
for s in (-1,1):
    holofote('Coração • Luz',(MIRADOURO[0]+.75*s,MIRADOURO[1]-1.5,.3),(MIRADOURO[0],MIRADOURO[1],1.35),11.,.25,'ffd28a')
lamp('Esplanada',xyz(2.5,-2.7,1.5),16.,.5,'ffc27c')
q = Lugar(Lugar(city_parts()),CRUZEIRO[0],CRUZEIRO[1],agua(-9.),CRUZEIRO[2])
for u in (-1.9,.6):
    lamp('Cruzeiro • Luz',xyz(*q.ponto(u,0.,1.2)),7.,.4,'ffd9a8')
for x,d in QUINTAS:
    k = mini(d)*float(medida(d))
    lamp('Quinta • Luz',xyz(x-.9*k,d-1.9*k,boden(x,d)+.9*k),7.*k,.12,'ffb96e')
