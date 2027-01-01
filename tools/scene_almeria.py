"""Almería. The Alcazaba and the cube houses of La Chanca from above the western edge of the quarter, looking east by south (bearing 100 degrees).

The frame stands for some 70 degrees. The fortress really lies 17 to 29 degrees left of the axis and runs away from the viewer.
Here it is pulled into the middle, turned 35 degrees clockwise to show its long south wall, and shortened to a third. San Cristóbal,
the fishing harbour, Sierra Alhamilla (20 to 62 degrees) and Cabo de Gata (118) are pulled in as well, in their true order.
The square with the Indalo, the places of the caves, the marina and the churches in the distance are composed. Plan and towers of
the fortress, the cathedral's tower, the pier, the monument on San Cristóbal and all colours are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_details import ground_patch
from city_kit import city_bond, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 4.5
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
skyline, llano, mar = .379, .5, -.32    # the horizon, the streets of the lower town, the harbour


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','f2ebdc','d9cfbc'), ('Sillar claro','ecd3a6','cdac79'), ('Losa','c3b399','9f8d73'), ('Losa clara','dfd3bf','bdae96'), ('Solado','c4a57c','a08158'),
        ('Asfalto','77757a','55535a'), ('Hormigón','c9c2b5','9d958a'), ('Baldosín','bf7050','93503a'), ('Baldosín claro','d2a283','a87d5e'), ('Terrazo','c8bca6','a29580'), ('Tela asfáltica','94908b','716d69'), ('Launa','a89e98','81776f'),
        ('Grava','dcc79f','b9a177'), ('Corteza','7c644e','51402f'), ('Madera','9a6b47','6b4630'), ('Tabla','b8986f','8a6a49'), ('Escollera','a39886','75695a'), ('Ladrillo','b3674a','894733'),
        ('Teja','c0714b','8b4932'), ('Red verde','3f8d78','2d6a5c'), ('Red ocre','c98a45','9a6632'), ('Césped','809c4f','5b783a')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8ef'), ('Rojo','c8382d'), ('Azul','2766a5'), ('Azul claro','74aecb'), ('Azul marino','22365c'), ('Verde','2f7a58'), ('Verde botella','2d5546'), ('Amarillo','f0bb3f'), ('Naranja','e97832'),
        ('Negro','26272c'), ('Piel','d99c72'), ('Piel morena','a06a48'), ('Pelo','382921'), ('Goma','2b2b30'), ('Rosa fuerte','dc7290'), ('Lila','9f90c2'), ('Turquesa','42afab'), ('Puerta','6a4631'),
        ('Almagra','a8432f'), ('Añil','2f55a4'), ('Moldura','f3e8d0'), ('Sombra','413833'), ('Barro','bf7a57')):
    surface(name,tone,.55)
surface('Zinc','a4b0b7',.46,.2,('78868f',(2.4,2.4,1.2),.006))
surface('Hierro','2c3033',.42,.4)
surface('Tabla lejana','a58a68',.8)
surface('Mineral','7d4331',.6,.3,('57291f',(2.,2.,3.),.006))          # the red ironwork of the ore pier
surface('Acero','8f9a9f',.4,.5)
surface('Dorado','d9a441',.3,.7)
surface('Cristal','2f4553',.2,.3)
surface('Alberca','3f8d92',.07,.3,('2b6670',(1.2,1.2,1.2),.004))
surface('Farol','ffd693',.32,glow=6.)
surface('Bombilla','ffe7b2',.32,glow=7.)
surface('Luz roja','ff3a2c',.32,glow=6.)
surface('Luz verde','35e596',.32,glow=6.)
city_bond(surface('Tapial','d0a87c',.92,texture=('a67d55',(.8,.8,1.9),.04)),course=.2)
city_bond(surface('Tapial viejo','bf9468',.94,texture=('8f6b48',(1.1,1.1,1.7),.06)),course=.2)
city_bond(surface('Sillar','ead0a2',.84,texture=('c8a676',(1.1,1.1,1.6),.022)),True,course=.165)
city_bond(surface('Arenisca','eccd97',.84,texture=('caa56c',(1.,1.,1.5),.02)),True,course=.15)
city_bond(surface('Arenisca lejana','e0ba84',.84,texture=('b98d57',(1.,1.,1.5),.02)),True,course=.15)
city_paving(material('Losa'),.5,.36,.3)
city_paving(material('Losa clara'),.46,.34,radians(20.))


def enlucido(name, tone, shade, bajo, gasto):
    """Limewash that has come off in patches."""
    mat = surface(name,tone,.86,texture=(shade,(1.4,1.6,2.6),.012))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    noise, band, mix = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeMixRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1.4, 6.
    link(add('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .7-gasto, .725-gasto
    link(noise.outputs['Fac'],band.inputs[0])
    link(band.outputs[0],mix.inputs[0])
    bs = tree.nodes['Principled BSDF']
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(bajo)
    link(mix.outputs[0],bs.inputs['Base Color'])


for name,tone,shade,bajo,gasto in (
        ('Fachada blanca','f1e9da','dacfba','cfba96',.05), ('Fachada hueso','e9dac0','cebb98','c3a97d',.06), ('Fachada ocre','dc9d48','b67a33','dfc592',.08), ('Fachada albero','eac06c','c6984c','e2cda3',.07),
        ('Fachada azul','3f82c2','2f659d','c5d3da',.08), ('Fachada celeste','86b8d4','6695b2','ddd8c8',.08), ('Fachada rosa','df8b8c','b8686b','e4c6b2',.08), ('Fachada almagra','bf553f','913c2d','d5a47e',.09),
        ('Fachada verde','7cb597','5a8d73','d4d3ba',.08), ('Fachada salmón','e6a47b','bf7b57','e3c7ab',.08)):
    enlucido(name,tone,shade,bajo,gasto)
blancos = ('Fachada blanca','Fachada hueso')
colores = ('Fachada ocre','Fachada albero','Fachada azul','Fachada celeste','Fachada rosa','Fachada almagra','Fachada verde','Fachada salmón')

ventanas = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    ventanas.append('Ventana %d'%i)
    bs = surface(ventanas[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pino',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Ficus',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olivo',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Ciprés',('1c3426','27432c','335335','42643c','557645','6d8a50','88a05f')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','d9488a','ea7fb0','f1efe4')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def cristal(rng, calido=False):
    return ventanas[rng.choice((2,3,3,4,4,5) if calido else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def mundo(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def corta(loop, u, v, c):
    """The part of a convex outline with x*u + d*v below c."""
    out = []
    for a,b in zip(loop,loop[1:]+loop[:1]):
        p, q = a[0]*u+a[1]*v-c, b[0]*u+b[1]*v-c
        if p <= 0:
            out.append(a)
        if p*q < 0:
            t = p/(p-q)
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return out


def lados(loop):
    """Every side of a counterclockwise outline as (u, v, c). A point lies u*x+v*d-c metres inside it."""
    out = []
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = max(1e-9,hypot(c-a,e-b))
        out.append(((b-e)/n,(c-a)/n,((b-e)*a+(c-a)*b)/n))
    return out


def encoge(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for u,v,c in lados(loop):
        out = corta(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def centro(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def dentro(loop, x, d, margen=0.):
    return all(u*x+v*d-c >= margen for u,v,c in lados(loop))


def flaco(loop, least=.5):
    """Whether a plot is too thin for a house."""
    return 4*pi*area(loop) < least*sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(loop,loop[1:]+loop[:1]))**2


def limpia(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def parte(loop, rng, hueco, sesgo=.06):
    """Cut a block across its longer side and leave a lane between the parts."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,sesgo)
    u, v = cos(way), sin(way)
    x, d = centro(loop)
    c = x*u+d*v+rng.uniform(-.13,.13)*size
    return corta(loop,u,v,c-hueco/2), corta(loop,-u,-v,-c-hueco/2)


def solares(loop, rng, plot):
    """Divide a block into the plots of single houses."""
    if len(loop) < 3:
        return []
    if area(loop) < plot*rng.uniform(.72,1.5):
        return [loop]
    return [house for part in parte(loop,rng,0.) for house in solares(part,rng,plot)]


def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/max(1e-9,n)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1][:2],out[-1][2])]


def junto(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def lejos(line, x, d):
    """Distance from a polyline."""
    best = 1e9
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = min(1.,max(0.,((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v)))
        best = min(best,hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


# --- The lie of the land ---------------------------------------------------------------------

orilla = ((-96.,17.4),(-60.,15.8),(-40.,15.),(-16.,15.4),(0.,15.9),(10.,15.),(20.,12.8),(30.,9.6),(40.,6.6),(48.,4.4),(56.,2.2),(64.,.4),(72.,-.9),(80.,-1.6),(90.,-1.5),(104.,-.6))    # edge of the quay, (d, x)


def costa(d):
    return float(np.interp(d,*zip(*orilla)))


town = bd.City('Almería',560,near=24.,far=104.,top=skyline,level=llano,turn=.42,shrink=.42,cell=(8.6,7.2),storey=.56,pitch=.42,street=.5,haze=(.03,.46),start=23.)
lomas = ((-27.,28.,9.,.9),)              # rises in the plain as x, d, radius and height
for rise in lomas:
    town.hill(*rise)

# The ridge of the fortress: a straight axis, t metres along it from the west and o metres to the south.
eje, rumbo = (-6.1,-5.4), radians(60.)
ct, st = cos(rumbo), sin(rumbo)
cresta = ((-9.,4.),(-6.8,5.),(-3.7,5.7),(-2.3,7.1),(-.6,7.6),(8.4,7.6),(9.7,6.2),(14.6,5.5),(15.8,4.9),(21.,4.),(25.4,3.3))
ancho = ((-9.,.8),(-6.6,3.2),(-3.6,3.7),(-2.,2.8),(0.,2.9),(8.,3.),(10.,2.5),(21.,2.2),(25.4,.7))
cerro = (-12.2,12.6)                     # San Cristóbal
# Surveyed points (x, d, z) of the quarter and the gully behind it.
cotas = np.array((
    (-46.,-96.,9.),(-18.,-94.,7.),(0.,-94.,5.),(12.,-94.,2.4),(20.,-94.,.6),(46.,-94.,.5),(-46.,-72.,8.),(-17.,-72.,5.6),(-6.,-72.,4.4),(3.,-72.,3.2),(10.,-72.,1.8),(16.,-72.,.6),
    (-46.,-55.,7.),(-18.,-55.,4.4),(-8.,-55.,2.9),(0.,-55.,1.9),(8.,-55.,1.1),(15.,-55.,.5),(-46.,-41.,6.6),(-20.,-41.,3.8),(-9.,-41.,2.),(0.,-41.,1.),(7.,-41.,.7),(14.,-41.,.5),
    (-46.,-29.,6.8),(-20.,-29.,4.2),(-10.,-29.,2.6),(-1.,-29.,2.),(6.,-29.,1.2),(13.,-29.,.5),(-46.,-18.,6.8),(-20.,-18.,4.6),(-12.,-18.,3.1),(-5.,-18.,3.1),(1.,-18.,2.7),(7.,-18.,1.4),(13.,-18.,.5),
    (-30.,-6.,5.),(-16.,-6.,3.4),(-10.5,-6.,2.4),(2.,-6.,2.6),(8.,-6.,1.3),(13.,-6.,.5),(-30.,8.,4.4),(-18.,8.,3.),(-8.5,6.,1.7),(8.,8.,1.),(10.5,8.,.7),(13.,8.,.5),
    (-30.,24.,3.4),(-16.,24.,2.),(-4.,24.,1.),(8.,24.,.5),(20.,24.,.5),(46.,24.,.5),(46.,-40.,.5),(46.,-10.,.5),(30.,-70.,.5)))


def en_loma(x, d):
    """A point in the axes of the fortress."""
    x, d = x-eje[0], d-eje[1]
    return ct*x+st*d, st*x-ct*d


def loma(t, o):
    return eje[0]+ct*t+st*o, eje[1]+st*t-ct*o


def lamina(X, D):
    """A thin plate through the surveyed points."""
    def bend(r2):
        return .5*r2*np.log(r2+1e-9)
    x, d, z = cotas.T
    n = len(z)
    a = np.zeros((n+3,n+3))
    a[:n,:n] = bend((x[:,None]-x)**2+(d[:,None]-d)**2)
    a[:n,n:] = np.stack((np.ones(n),x,d),1)
    a[n:,:n] = a[:n,n:].T
    w = np.linalg.solve(a,np.concatenate((z,np.zeros(3))))
    out = w[n]+w[n+1]*X+w[n+2]*D
    for k in range(n):
        out = out+w[k]*bend((X-x[k])**2+(D-d[k])**2)
    return out


def caida(q, risco=1.4, falda=.5):
    """How far rock has fallen q metres outside the edge of a height: a cliff, then scree."""
    return risco*suave(q/.7)+falda*np.maximum(0.,q-.4)


paso, oeste, sur = .2, -46., -96.
_x, _d = oeste+paso*np.arange(461), sur+paso*np.arange(631)


def relieve():
    """Heights on a fine grid: everything together, the soil alone, and how much is bare rock."""
    X, D = np.meshgrid(_x,_d,indexing='ij')
    share = suave((D-13.)/10.)
    Z = lamina(X,D)*(1.-share)+np.array([town.base(d) for d in _d])*share
    for x,d,r,h in lomas:
        Z = Z+share*h*np.exp(-((X-x)/r)**2-((D-d)/r)**2)
    shore = np.interp(_d,*zip(*orilla))
    Z = np.where(X > shore-3.,llano+(Z-llano)*suave((shore-X)/3.),Z)
    Z = np.maximum(Z,llano)
    rough, fine = bd._fractal(.55*X,.55*D,5,4), bd._fractal(1.9*X,1.9*D,12,3,.6)
    blocks = np.round(3.*bd._fractal(.9*X+.4*rough,.9*D,21,2))/3.
    T, O = (X-eje[0])*ct+(D-eje[1])*st, (X-eje[0])*st-(D-eje[1])*ct
    half = np.interp(T,*zip(*ancho))
    out = np.hypot(np.maximum(0.,np.abs(O)-half),np.maximum(0.,np.abs(T-8.2)-17.2))
    ridge = np.interp(T,*zip(*cresta))-caida(np.maximum(0.,out+.55*rough+.5*blocks)*(out > 0.),falda=.5+.7*suave((T-1.)/6.)*(O > 0.))
    knoll = np.hypot((X-cerro[0])/1.25,D-cerro[1])-1.7
    knoll = 5.2-caida(np.maximum(0.,knoll+.5*rough+.4*blocks),1.2,.62)
    rock = np.maximum(ridge,knoll)
    # The beds of the rock weather into ledges and risers, except on the level tops.
    bare = suave(np.where(ridge > knoll,np.maximum(out,np.where(T < -.8,.6,0.)),1.)/.5)
    bed = .74
    s = rock/bed+.75*rough+.12*fine
    f = s-np.floor(s)
    rock = rock+bare*(.8*bed*(np.clip((f-.5)/.3,0.,1.)-f+.35)+.1*fine)
    soil = Z
    share = suave((rock-Z+.1)/.2)
    Z = np.maximum(Z,rock)
    for x,d,turn,w in cuevas:
        # A level forecourt, and the rock cut upright behind it.
        c, s = cos(radians(turn)), sin(radians(turn))
        U, V = (X-x)*c+(D-d)*s, (D-d)*c-(X-x)*s
        floor = float(Z[int((x+.5*s-oeste)/paso),int((d-.5*c-sur)/paso)])
        court = suave((.5*w+.5-np.abs(U))/.4)*suave((V+1.15)/.35)*(V < .12)
        Z = Z+(floor-.14-Z)*court
        back = suave((.5*w+.75-np.abs(U))/.5)*suave((2.1-V)/.9)*(V >= .12)
        raised = np.maximum(Z,Z+(floor+1.3+.2*rough-Z)*back)
        cut = suave((raised-Z)/.2)
        share, bare, Z = np.maximum(share,cut), np.maximum(bare,cut), raised
        suelos_cueva.append(floor)
    hollow = bd._blur(Z,3)-Z
    return Z, soil, share, bare, np.clip(.5+1.9*hollow,0.,1.)


# Cave houses in the cliffs as x, d, turn in degrees and width of the front.
cuevas = ((-9.2,-10.2,-24.,1.5),(-6.9,-9.6,-6.,1.7),(-4.6,-8.9,10.,1.5),(-2.4,-7.9,26.,1.6),(-11.2,-12.4,-34.,1.4),(-8.6,-14.4,-10.,1.6),(-6.2,-14.6,2.,1.5),(-3.6,-13.6,16.,1.7),(-1.2,-11.8,32.,1.4),
          (-13.4,4.6,-14.,1.3),(-11.4,5.6,-4.,1.4),(-14.8,7.6,-20.,1.3))
suelos_cueva = []
alturas_suelo, tierra, roca, desnudo, grieta = relieve()


def terreno(x, d):
    """The ground, streets and rock alike."""
    if not (oeste < x < _x[-1]-paso and sur < d < _d[-1]-paso):
        return town.ground(x,d)
    i, j = int((x-oeste)/paso), int((d-sur)/paso)
    u, v = (x-_x[i])/paso, (d-_d[j])/paso
    z = alturas_suelo
    return float((1-u)*(1-v)*z[i,j]+u*(1-v)*z[i+1,j]+(1-u)*v*z[i,j+1]+u*v*z[i+1,j+1])


def nivel_mar(d):
    """The sea sinks towards the horizon together with the town, and meets the skyline with it."""
    return town.base(d)-(llano-mar)*town.size(d)*(1.-min(1.,max(0.,(d-30.)/74.))**2)


# --- What hides what -------------------------------------------------------------------------

techos = np.full((461,631),-9.)


def marca(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(460,int((v-oeste)/paso))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(630,int((v-sur)/paso))) for v in (min(ds),max(ds))]
    x, d = _x[i0:i1+1,None]+.5*paso, _d[None,j0:j1+1]+.5*paso
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in lados(loop):
        mask &= u*x+v*d-c >= 0.
    part = techos[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def altura(x, d):
    i, j = int((x-oeste)/paso), int((d-sur)/paso)
    return techos[i,j] if 0 <= i < 461 and 0 <= j < 631 else -9.


def visto(x, d, z, holgura=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+holgura > altura(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def en_cuadro(x, d, z=1., margen=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.6+margen and top < 1.07


def de_frente(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def pared(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Masonry ---------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def torno(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def rectangulo(w, l, x=0., d=0.):
    return [(x-w/2,d-l/2),(x+w/2,d-l/2),(x+w/2,d+l/2),(x-w/2,d+l/2)]


def pretil(f, loop, z, h, muro, suelo, rail=.17, edge=.075, borde='Moldura'):
    """A flat-roofed block. Its parapet hides a terrace. Returns the outline of the terrace."""
    inner = encoge(loop,edge)
    if len(inner) != len(loop):
        prisma(f,loop,z,h,muro,suelo)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],muro)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],borde)
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],muro)
    f.face([(*p,h) for p in inner],suelo)
    return inner


# --- Planting, people and traffic ------------------------------------------------------------

def palmera(f, h, rng, cerca=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Corteza',r*.9,n=7 if cerca else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Corteza',r*.85,n=7 if cerca else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras'+('' if cerca else ' del puerto'))
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 22 if cerca else 14
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 7 if cerca else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if cerca else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if cerca and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbol(f, name, family, h, r, rng, count=7, flat=.62):
    """Broadleaf, olive or pine crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Corteza',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def cipres(f, h, rng):
    f.tube((0.,0.,-.02),(0.,0.,.2*h),.03*h**.7,'Corteza',n=5)
    crown = f.child(name='Crown clusters • cipreses')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .115*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Ciprés %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first)


def pita(f, r, rng, flor=False):
    """An agave: a rosette of stiff grey leaves, sometimes with its tall flower."""
    g = f.child(name='Terrace flowers • pitas')
    for i in range(13):
        a, y = 2.39996*i, i/12.
        u, v = cos(a), sin(a)
        l, z, w = r*(1.-.35*y), r*(.25+1.05*y), .13*r
        g.face([(-w*v,w*u,.02),(w*v,-w*u,.02),(l*u,l*v,z)],'Olivo %d'%rng.randint(1,4))
        g.face([(l*u,l*v,z),(w*v,-w*u,.02),(-w*v,w*u,.02)],'Olivo %d'%rng.randint(1,4))
    if flor:
        f.tube((0.,0.,0.),(.05,0.,4.2*r),.05*r,'Corteza',.03*r,n=4)
        for i in range(6):
            a = 2.4*i
            g.lump(.05+.32*r*cos(a),.32*r*sin(a),(3.+.22*i)*r,.2*r,.2*r,.07*r,'Olivo %d'%(3+i%3),rng,n=5,bands=2)


def chumbera(f, r, rng):
    """A prickly pear: flat pads that grow out of each other."""
    g = f.child(name='Terrace flowers • chumberas')
    for i in range(7):
        a = 2.4*i+rng.random()
        x, d, z = .5*r*cos(a), .5*r*sin(a), .3*r
        for j in range(rng.choice((2,3,3))):
            t = rng.uniform(0.,pi)
            c, s, w = cos(t), sin(t), r*rng.uniform(.24,.34)
            ring = [(x+w*cos(k*pi/3+.5)*c,d+w*cos(k*pi/3+.5)*s,z+1.15*w*sin(k*pi/3+.5)) for k in range(6)]
            g.face(ring,'Ficus %d'%rng.randint(5,6))
            g.face(ring[::-1],'Olivo %d'%rng.randint(2,4))
            x, d, z = x+.35*w*cos(a)+rng.uniform(-.1,.1)*r, d+.35*w*sin(a)+rng.uniform(-.1,.1)*r, z+1.5*w


def mata(f, r, rng, flor=None):
    """A low bush, sometimes in flower."""
    g = f.child(name='Terrace flowers • matas')
    familia, tone = rng.choice((('Ficus',3),('Olivo',3),('Olivo',4),('Olivo',2)))
    g.spray(0.,0.,r*.55,r,r,r*.75,'%s %d'%(familia,tone),rng,n=5,shades=['%s %d'%(familia,i) for i in range(7)])
    if flor is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Flor %d'%flor,rng,n=5,bands=2)


def persona(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    ropa = rng.choice(('Blanco','Blanco','Azul','Rojo','Amarillo','Azul claro','Verde','Rosa fuerte','Lila','Azul marino','Naranja','Turquesa'))
    legs, skin = rng.choice(('Azul marino','Azul marino','Cal','Puerta','Zinc')), rng.choice(('Piel','Piel','Piel morena','Piel morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,ropa,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Pelo','Grava','Blanco')),.045*h,n=6)


def gente(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, how many) on the ground."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            p, q = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            persona(f.child(p,q,terreno(p,q),rng.uniform(0.,360.)),rng,h)


pinturas = ('Blanco','Blanco','Blanco','Zinc','Rojo','Azul','Azul marino','Acero','Amarillo','Zinc')


def coche(f, l, paint, furgon=False):
    """A small car or van, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if furgon else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if furgon else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if furgon and i != 1 else 'Cristal')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Bombilla')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Luz roja')


def autobus(f, l, tono='Rojo'):
    f.box(0.,0.,.19*l,l,.24*l,.24*l,tono)
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,ventanas[4])
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,tono)
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'Blanco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Goma',n=8)


def farola(f, h=1., luz=True, watts=4., brazos=1):
    """A slim street lamp with one or two arms."""
    torno(f,[(0.,.06*h),(.06*h,.05*h),(.12*h,.022*h),(.92*h,.014*h)],'Hierro',6)
    for s in ((1,) if brazos == 1 else (-1,1)):
        f.line([(0.,0.,.9*h),(s*.1*h,0.,.98*h),(s*.22*h,0.,.98*h)],.012*h,'Hierro',n=4)
        f.box(s*.24*h,0.,.965*h,.12*h,.06*h,.025*h,'Farol')
    if luz:
        f.light('Farola',(0.,-.02,.85*h),watts*h*h,.12*h,'ffc27c')


def sombrilla(f, r, tela, h=.5):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Madera',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],tela if i%2 or tela in ('Blanco','Moldura') else 'Blanco')
    f.tube((0.,0.,.14),(0.,0.,.16),.12,'Blanco',n=8)
    for i in range(3):
        a = 2.1*i+.4
        x, d = .21*cos(a), .21*sin(a)
        f.box(x,d,.075,.08,.08,.02,'Azul')
        f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Azul')


# --- Houses ----------------------------------------------------------------------------------

puertas = ('Azul','Azul','Añil','Verde','Verde botella','Puerta','Puerta','Almagra','Turquesa','Madera')
vivos = ('Azul','Azul','Añil','Turquesa','Amarillo','Naranja','Almagra','Rosa fuerte','Verde','Lila','Azul claro')          # paint around doors and windows


def hueco(g, u, z, w, h, marco, rng, fino, reja=True):
    """A window in a band of bright paint, barred on the ground floor."""
    panel(g,u,-.011,z+h*.5,w+.12,h+.12,marco)
    panel(g,u,-.017,z+h*.5,w,h,cristal(rng))
    if not fino:
        return
    g.box(u,-.02,z-.03,w+.13,.06,.03,'Blanco')
    if reja:
        for k in range(5):
            panel(g,u+w*(k/4-.5),-.034,z+h*.5,.012,h+.05,'Hierro')
        for k in (.12,.88):
            panel(g,u,-.034,z+h*k,w+.03,.012,'Hierro')
    else:
        panel(g,u,-.02,z+h*.5,.016,h,'Blanco')
        if rng.random() < .5:
            tone = rng.choice(('Verde','Blanco','Azul','Madera','Verde botella'))
            for s in (-1,1):
                g.box(u+s*w*.77,-.024,z+h*.5,w*.44,.02,h*.98,tone)
    if rng.random() < .3:
        k = g.child(name='Terrace flowers • rejas')
        for i in range(3):
            k.lump(u+w*rng.uniform(-.45,.45),-.06,z+.02,.045,.04,.05,rng.choice(('Ficus 4','Flor 0','Flor 1','Ficus 3','Flor 2')),rng,n=5,bands=2)


def puerta(g, u, z, marco, rng, fino, w=.25, h=.5):
    panel(g,u,-.011,z+h*.5+.03,w+.13,h+.09,marco)
    k = rng.random()
    if k < .22 and fino:
        # A curtain of strips keeps the flies out.
        a, b = rng.choice((('Blanco','Azul'),('Blanco','Rojo'),('Amarillo','Verde'),('Blanco','Turquesa')))
        for i in range(6):
            panel(g,u+w*((i+.5)/6-.5),-.018-.006*(i%2),z+h*.5,w/6,h,a if i%2 else b)
    else:
        panel(g,u,-.017,z+h*.5,w,h,rng.choice(puertas) if k < .8 else ventanas[rng.choice((3,4,5))])
    if fino:
        g.box(u,-.07,z-.03,w+.16,.15,.08,'Losa clara')


def balcon(g, u, z, w, rng, hondo=.19):
    g.box(u,-hondo*.5-.01,z-.025,w,hondo+.04,.05,'Moldura')
    g.box(u,-hondo,z+.23,w,.018,.018,'Hierro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        panel(g,u+w*(i/n-.5),-hondo,z+.115,.012,.23,'Hierro')
    for s in (-1,1):
        g.box(u+s*w*.5,-hondo*.5,z+.23,.016,hondo,.016,'Hierro')
    if rng.random() < .5:
        h = g.child(name='Terrace flowers • balcones')
        for i in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.4,.4),-hondo-.01,z+.19,.06,.05,.06,rng.choice(('Ficus 4','Flor 0','Flor 1','Ficus 3','Flor 3')),rng,n=5,bands=2)


def fachada(f, a, b, alero, rng, estilo, cerca):
    """Doors, windows and a painted plinth on the part of a wall that the camera sees."""
    mira = de_frente(a,b)
    if mira < .12:
        return
    g, w = pared(f,a,b)
    if w < .5:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    pie = lambda u: terreno(ox+ux*u+ud*.12,od+ud*u-ux*.12)
    marco, zocalo, urbana = estilo
    fino = cerca and mira > .27
    def libre(u, z):
        x, d = ox+ux*u+ud*.14, od+ud*u-ux*.14
        return altura(x,d) < z and visto(x,d,z+.25)
    if zocalo and not urbana and any(libre(u,pie(u)+.1) for u in (-.4*w,0.,.4*w)):
        p, q = pie(-w*.5), pie(w*.5)
        g.face([(-w*.5,-.007,p-.25),(w*.5,-.007,q-.25),(w*.5,-.007,q+.2),(-w*.5,-.007,p+.2)],zocalo)
    if not urbana and zocalo and rng.random() < .4:
        g.face([(-w*.5,-.007,alero-.03),(w*.5,-.007,alero-.03),(w*.5,-.007,alero+.07),(-w*.5,-.007,alero+.07)],zocalo)
    suelo = pie(0.)
    if fino and not urbana and w > 1.45 and alero-suelo < 1.05 and rng.random() < .3 and all(altura(ox+ux*u+ud*.42,od+ud*u-ux*.42) < 0. for u in (-.4*w,0.,.4*w)):
        # Outside stairs to the roof.
        way, n = rng.choice((-1,1)), 6
        for i in range(n):
            h = (alero-suelo)*(i+1)/n
            g.box(way*(-.5*w+.12+.16*i),-.14,suelo+h/2-.1,.165,.26,h+.2,'Cal')
    pisos = max(1,round((alero-suelo-.06)/(.62 if urbana else .7)))
    alto = (alero-suelo-.06)/pisos
    vanos = max(1,int(w/((.58 if urbana else .72) if mira > .27 else .95)))
    entra = rng.randrange(vanos)
    for j in range(pisos):
        for i in range(vanos):
            u = w*((i+.5)/vanos-.5)
            z = pie(u) if not j else suelo+alto*j
            if not libre(u,z+.32):
                continue
            if not j:
                if i == entra and mira > .2:
                    puerta(g,u,z+.02,marco,rng,fino)
                elif rng.random() < .82:
                    hueco(g,u,z+.24,.19,.22,marco,rng,fino)
            elif urbana and fino and rng.random() < .5:
                panel(g,u,-.011,z+.25,.32,.5,marco)
                panel(g,u,-.017,z+.24,.21,.42,cristal(rng))
                balcon(g,u,z+.03,min(.46,w/vanos*.86),rng)
            else:
                hueco(g,u,z+.2,.18,.26,marco,rng,fino,False)
    if fino and urbana:
        g.box(0.,-.03,alero-.02,w,.09,.05,marco)


def tendido(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Hierro',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Hierro',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],
               rng.choice(('Blanco','Blanco','Blanco','Rojo','Azul claro','Amarillo','Rosa fuerte','Turquesa','Azul','Lila')))


def toldo(f, w, l, rng):
    """A sun sail on four poles, or an arbour of canes with a vine."""
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.03,.03,.48,'Madera')
    if rng.random() < .5:
        tone = rng.choice(('Blanco','Azul claro','Verde','Naranja','Amarillo'))
        n = 5
        for i in range(n):
            f.face([(w*(i/n-.5),-l*.55,.46),(w*((i+1)/n-.5),-l*.55,.46),(w*((i+1)/n-.5),l*.5,.5),(w*(i/n-.5),l*.5,.5)],tone if i%2 else 'Blanco')
    else:
        n = round(l/.09)
        for i in range(n):
            f.box(0.,l*((i+.5)/n-.5),.5,w+.1,.045,.018,'Tabla')
        g = f.child(name='Bougainvillea • azoteas')
        tone = [f'Flor {i}' for i in range(4)] if rng.random() < .6 else [f'Ficus {i}' for i in range(1,5)]
        for i in range(4):
            g.spray(-w*.5+rng.uniform(-.02,.2),l*rng.uniform(-.5,.5),rng.uniform(.3,.6),.17,.17,.15,tone[rng.randint(0,2)],rng,n=5,shades=tone)
    f.box(0.,0.,.17,.32,.22,.025,'Madera')
    for x in (-.25,.25):
        f.box(x,0.,.1,.1,.12,.03,'Blanco')
        f.box(x*1.2,0.,.17,.02,.12,.15,'Blanco')


def maceta(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,'Barro',r,n=7)
    f.child(name='Terrace flowers • macetas').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Ficus 2','Ficus 3','Olivo 3','Flor 0','Flor 2','Ficus 4')),rng,n=6,bands=3)


def palomar(g, rng):
    """A pigeon loft of painted boards."""
    tone = rng.choice(('Azul','Turquesa','Verde','Rojo'))
    g.box(0.,0.,.2,.42,.3,.4,'Tabla')
    g.box(0.,0.,.42,.5,.38,.03,tone)
    for i in range(3):
        for j in range(2):
            panel(g,-.13+.13*i,-.156,.14+.14*j,.07,.08,'Sombra')
    g.box(0.,-.19,.07,.42,.08,.015,tone)
    for i in range(3):
        g.lump(rng.uniform(-.2,.2),rng.uniform(-.1,.1),.455,.03,.02,.022,'Blanco',n=5,bands=2)


def deposito(g, rng):
    tone = rng.choice(('Blanco','Blanco','Azul claro','Zinc','Negro'))
    if rng.random() < .6:
        g.tube((0.,0.,.05),(0.,0.,.27),.1,tone,n=8)
        g.box(0.,0.,.025,.2,.2,.05,'Ladrillo')
    else:
        g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
        g.box(0.,0.,.04,.16,.12,.08,'Ladrillo')


def antena(g):
    g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinc',n=3)
    for k,w in ((.6,.12),(.55,.17),(.5,.22)):
        g.box(0.,0.,k,w,.008,.008,'Zinc')


def parabolica(g):
    g.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinc',n=3)
    g.tube((0.,0.,.15),(.035,-.05,.18),.09,'Blanco',.085,n=8)


def chimenea(g, rng):
    g.box(0.,0.,.16,.14,.14,.32,'Cal')
    for s in (-1,1):
        g.box(s*.05,0.,.35,.03,.14,.07,'Cal')
    g.box(0.,0.,.395,.19,.19,.03,rng.choice(('Barro','Cal')))


def vida(f, techo, z, rng, cerca):
    """What stands on the flat roofs: washing, tanks, aerials, awnings, pigeon lofts and pots."""
    sala = encoge(techo,.18)
    if len(sala) < 3 or area(sala) < .2:
        return
    xs, ds = [p[0] for p in sala], [p[1] for p in sala]
    taken = []
    def sitio(r):
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if dentro(sala,x,d) and altura(x,d) < z+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return f.child(x,d,z,rng.uniform(-24.,24.))
    size = area(sala)
    for chance,r,draw in (
            (.4*(size > .7),.42,lambda g: tendido(g,rng.uniform(.7,1.1),rng)),
            (.3*(size > 1. and cerca),.45,lambda g: toldo(g,.74,.62,rng)),
            (.12*cerca,.26,lambda g: palomar(g,rng)),
            (.42,.17,lambda g: deposito(g,rng)),
            (.4,.1,antena),
            (.36,.12,parabolica),
            (.4,.13,lambda g: chimenea(g,rng))):
        if rng.random() < chance:
            g = sitio(r)
            if g:
                draw(g)
    if cerca:
        for _ in range(rng.choice((0,1,2,2,3))):
            g = sitio(.09)
            if g:
                maceta(g,.055,rng)


azoteas = ('Baldosín','Baldosín','Baldosín claro','Terrazo','Cal','Launa','Launa','Tela asfáltica','Cal')


def casa(f, solar, alero, rng, tono, cerca, urbana=False):
    """One cube with its painted front and a lived-in flat roof."""
    x, d = centro(solar)
    low = min(terreno(*p) for p in solar)-.35
    marco = 'Moldura' if urbana else rng.choice(vivos) if tono in blancos else rng.choice(('Blanco','Blanco','Blanco','Amarillo','Azul'))
    zocalo = rng.choice((None,marco,marco)) if tono in blancos else rng.choice((None,'Cal',marco))
    techo = pretil(f,solar,low,alero,tono,rng.choice(azoteas),rng.uniform(.09,.18),.065,'Cal' if rng.random() < .7 else tono)
    if not en_cuadro(x,d,alero):
        return
    for a,b in zip(solar,solar[1:]+solar[:1]):
        fachada(f,a,b,alero,rng,(marco,zocalo,urbana),cerca)
    if not techo:
        return
    if rng.random() < .42 and area(techo) > 1.5:
        # The stairs end in a small room on the roof.
        part = limpia(encoge(parte(techo,rng,0.)[rng.randrange(2)],.012))
        if part and area(part) > .35:
            rise = alero+rng.uniform(.46,.58)
            marca(part,rise)
            upper = pretil(f,part,alero,rise,rng.choice((tono,'Cal','Cal')),rng.choice(('Baldosín','Terrazo','Launa')),.06,.05,'Cal')
            for a,b in zip(part,part[1:]+part[:1]):
                if de_frente(a,b) > .35 and altura((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                    g, w = pared(f,a,b)
                    if w > .45:
                        panel(g,-w*.2,-.011,alero+.2,.17,.36,rng.choice((*puertas,cristal(rng,True))))
                        if w > .85:
                            hueco(g,w*.22,alero+.16,.16,.18,marco,rng,False)
            if upper and rng.random() < .4:
                vida(f,upper,rise,rng,False)
    vida(f,techo,alero,rng,cerca)


# --- The quarters ----------------------------------------------------------------------------

cuesta = curva([(3.4,-90.),(2.6,-74.),(.2,-60.),(-.4,-49.),(1.7,-39.),(2.8,-30.),(1.2,-22.5),(-2.2,-17.6)],.4)          # the street up to the caves
bajada = curva([(1.9,-38.),(6.2,-34.),(9.4,-31.6)],.4)                 # down to the harbour
ronda = curva([(12.4,-96.),(11.4,-74.),(10.7,-54.),(10.4,-36.),(11.4,-20.),(13.1,-8.),(13.5,4.),(12.5,14.),(10.2,23.)],.5)               # the coast road
calles = ((cuesta,.62),(bajada,.5),(ronda,1.65))
ronda_x, ronda_d = zip(*(p[:2] for p in ronda))
plazas = ((.2,-49.,1.7),(-2.4,-17.2,1.5))
catedral_en, catedral_giro = (7.5,-2.6), 18.


def en_plaza(u, v):
    """A point in the axes of the cathedral."""
    c, s = cos(radians(catedral_giro)), sin(radians(catedral_giro))
    return catedral_en[0]+u*c-v*s, catedral_en[1]+u*s+v*c


def habitable(x, d):
    """Where a house may stand: off the streets, the steep rock, the fortress and the harbour."""
    if not (-30. < x < float(np.interp(d,ronda_d,ronda_x))-1.6 and -88. < d < 22.):
        return False
    if any(lejos(line,x,d) < half-.02 for line,half in calles) or any(hypot(x-a,d-b) < r for a,b,r in plazas):
        return False
    t, o = en_loma(x,d)
    if t > -3.2 and abs(o) < 4.2+.6*(o > 0.) or hypot((x-cerro[0])/1.25,d-cerro[1]) < 3.4:
        return False
    c, s = cos(radians(catedral_giro)), sin(radians(catedral_giro))
    u, v = (x-catedral_en[0])*c+(d-catedral_en[1])*s, (d-catedral_en[1])*c-(x-catedral_en[0])*s
    if -4.2 < u < 5.1 and -4.1 < v < 7.4:
        return False
    for a,b,turn,w in cuevas:
        c, s = cos(radians(turn)), sin(radians(turn))
        u, v = (x-a)*c+(d-b)*s, (d-b)*c-(x-a)*s
        if abs(u) < .5*w+.4 and -1.5 < v < 1.4:
            return False
    i, j = int((x-oeste)/paso), int((d-sur)/paso)
    z = alturas_suelo
    return hypot(z[i+2,j]-z[i-2,j],z[i,j+2]-z[i,j-2])/(4*paso) < .55


def trozos(loop):
    """What the streets leave of a block: a piece on either side."""
    out = [loop]
    for line,half in calles:
        rest = []
        for piece in out:
            x, d = centro(piece)
            points = [(x,d)]+[(a+(c-a)*t,b+(e-b)*t) for (a,b),(c,e) in zip(piece,piece[1:]+piece[:1]) for t in (0.,.25,.5,.75)]
            if min(lejos(line,*q) for q in points) > half:
                rest.append(piece)
                continue
            p = min(line,key=lambda q: hypot(q[0]-x,q[1]-d))
            u, v = sin(p[2]), -cos(p[2])
            c = p[0]*u+p[1]*v
            rest += [k for k in (corta(piece,-u,-v,-c-half),corta(piece,u,v,c-half)) if len(k) > 2 and area(k) > .8]
        out = rest
    return out


def bloques(rng, a=5., b=4.1, giro=radians(11.), torcido=.2):
    """Blocks of a crooked net of lanes, pulled back from everything that must stay free."""
    nudos = {}
    def nudo(i, j):
        if (i,j) not in nudos:
            u, v = (i+rng.uniform(-1.,1.)*torcido)*a, (j+rng.uniform(-1.,1.)*torcido)*b
            u, v = u+1.3*sin(.17*v+.6)+.5*sin(.41*v), v+1.1*sin(.15*u+1.)
            nudos[i,j] = u*cos(giro)-v*sin(giro), -34.+u*sin(giro)+v*cos(giro)
        return nudos[i,j]
    for i in range(-12,12):
        for j in range(-20,20):
            quad = [nudo(*q) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            if any((c[0]-e[0])*(k[1]-c[1])-(c[1]-e[1])*(k[0]-c[0]) < .05 for e,c,k in zip(quad,quad[1:]+quad[:1],quad[2:]+quad[:2])):
                continue
            for loop in trozos(encoge(quad,rng.uniform(.28,.4))):
                x, d = centro(loop)
                if not habitable(x,d) or not en_cuadro(x,d,terreno(x,d)+.8,3.):
                    continue
                out = []
                for p,q in loop:
                    low, high = 0., 1.
                    if not habitable(p,q):
                        for _ in range(8):
                            t = (low+high)/2
                            low, high = (t,high) if habitable(x+(p-x)*t,d+(q-d)*t) else (low,t)
                        p, q = x+(p-x)*low, d+(q-d)*low
                    out.append((p,q))
                if all((c[0]-e[0])*(k[1]-c[1])-(c[1]-e[1])*(k[0]-c[0]) > -.01 for e,c,k in zip(out,out[1:]+out[:1],out[2:]+out[:2])):
                    yield out


def barrio(rng):
    """La Chanca: single cubes in lime and bright paint, taller houses towards the cathedral and the harbour."""
    casas = []
    def nueva(solar, urbana):
        x, d = centro(solar)
        pisos = rng.choice((1,1,2)) if 3. < x < 11. and -15. < d < -5. else rng.choice((2,2,3,3)) if urbana else rng.choice((1,1,1,1,2))
        zs = [terreno(*p) for p in solar]
        alero = max(terreno(x,d),.5*sum(zs)/len(zs)+.5*max(zs))+(.6 if urbana else .68)*pisos+rng.uniform(.06,.2)
        casas.append((solar,alero,rng.choice(blancos) if rng.random() < (.7 if urbana else .5) else rng.choice(colores),urbana))
        marca(solar,alero)
    ciudadela = lambda x,d: d > -9. and x > -2. or x > 6.4
    for loop in bloques(rng):
        if len(loop) < 3 or area(loop) < 1.4:
            continue
        urbana = ciudadela(*centro(loop))
        for solar in solares(loop,rng,5.4 if urbana else 3.5):
            solar = limpia(encoge(solar,.01),.3)
            if solar and area(solar) > 1. and not flaco(solar):
                nueva(solar,urbana)
    # Single houses where the net left a gap.
    for _ in range(26000):
        x, d = rng.uniform(-24.,11.), rng.uniform(-80.,20.)
        if altura(x,d) > -9. or not en_cuadro(x,d,terreno(x,d)+.8,2.):
            continue
        w, l, a = rng.uniform(1.,2.1), rng.uniform(1.,2.), radians(11.)+rng.gauss(0.,.16)
        at = lambda u,v: (x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a))
        if all(habitable(*at(u*w,v*l)) and altura(*at(u*(w+.4),v*(l+.4))) < -8. for u in (-.5,-.17,.17,.5) for v in (-.5,-.17,.17,.5)):
            nueva([at(u*w/2,v*l/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],ciudadela(x,d))
    faroles = []
    f = Frame('La Chanca • faroles')
    for solar,*_ in rng.sample(casas,len(casas)):
        a, b = max(zip(solar,solar[1:]+solar[:1]),key=lambda e: de_frente(*e))
        x, d = (a[0]+b[0])/2, (a[1]+b[1])/2
        z = terreno(x,d)+.86
        if len(faroles) < 34 and de_frente(a,b) > .8 and en_cuadro(x,d,z,-1.5) and visto(x,d-.2,z,.1) and altura(x,d-.45) < 0. and all(hypot(x-p,d-q) > 4.6 for p,q in faroles):
            faroles.append((x,d))
            g, _ = pared(f,a,b,z)
            g.tube((0.,0.,0.),(0.,-.17,.06),.01,'Hierro',n=4)
            g.lump(0.,-.19,-.02,.035,.035,.05,'Farol',n=6)
            g.light('La Chanca • Farol',(0.,-.34,0.),3.6,.06,'ffbd72')
    for solar,alero,tono,urbana in casas:
        x, d = centro(solar)
        nombre = 'Almedina' if urbana else 'La Chanca'
        casa(Frame(nombre+' • %d'%max(0,min(8,int((d+90.)/11.)))),solar,alero,Random(round(97*x+13*d)),tono,-74. < d and en_cuadro(x,d,alero,-1.),urbana)
    print('CASAS',len(casas),flush=True)


# --- The Alcazaba ----------------------------------------------------------------------------

def almena(f, x, d, z, a, mat, w=.2, t=.13, h=.17, punta=.1):
    """A merlon with its pointed cap, or a flat one without punta."""
    c, s = cos(a), sin(a)
    q = [(x+u*c-v*s,d+u*s+v*c) for u,v in ((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2))]
    f.shape([(*p,z-.02) for p in q]+[(*p,z+h) for p in q]+[(x,d,z+h+punta)],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+([(4,5,8),(5,6,8),(6,7,8),(7,4,8)] if punta else [(4,5,6,7)]),mat)


def lienzo(f, puntos, corona, mat, grosor=.3, tramo=1.25, cada=.36, hondo=.5, punta=.1):
    """A curtain wall along (x, d) points, its outer face on the right. The top steps down the slope."""
    for (a,c),(p,q) in zip(puntos,puntos[1:]):
        n = hypot(p-a,q-c)
        u, v = (p-a)/n, (q-c)/n
        ex, ed, way = v, -u, atan2(v,u)
        m = max(1,round(n/tramo))
        for k in range(m):
            s0, s1 = n*k/m, n*(k+1)/m
            top = corona(a+u*(s0+s1)/2,c+v*(s0+s1)/2)
            rows = []
            for s in (s0,s1):
                x, d = a+u*s, c+v*s
                foot = min(terreno(x,d),terreno(x+.35*ex,d+.35*ed))-hondo
                g = .035*(top-foot)
                rows.append([(x+g*ex,d+g*ed,foot),(x,d,top+.15),(x-.12*ex,d-.12*ed,top+.15),(x-.12*ex,d-.12*ed,top),(x-grosor*ex,d-grosor*ed,top),(x-grosor*ex,d-grosor*ed,foot)])
            for i in range(5):
                f.face([rows[0][i],rows[1][i],rows[1][i+1],rows[0][i+1]],mat)
            f.face(rows[0][::-1],mat)
            f.face(rows[1],mat)
            count = max(1,round((s1-s0)/cada))
            for i in range(count):
                s = s0+(s1-s0)*(i+.5)/count
                almena(f,a+u*s-.06*ex,c+v*s-.06*ed,top+.15,way,mat,punta=punta)


def torre(f, x, d, a, w, l, alto, mat, hondo=.6, cada=.36, punta=.1):
    """A square, slightly battered tower with a terrace behind its merlons."""
    g = f.child(x,d,0.,a)
    foot = min(terreno(*mundo(g,i*w/2,j*l/2)) for i in (-1,1) for j in (-1,1))-hondo
    k = .03*(alto-foot)
    low, up, inner = rectangulo(w+2*k,l+2*k), rectangulo(w,l), rectangulo(w-.26,l-.26)
    for i in range(4):
        j = (i+1)%4
        g.face([(*low[i],foot),(*low[j],foot),(*up[j],alto+.16),(*up[i],alto+.16)],mat)
        g.face([(*up[i],alto+.16),(*up[j],alto+.16),(*inner[j],alto+.16),(*inner[i],alto+.16)],mat)
        g.face([(*inner[j],alto),(*inner[i],alto),(*inner[i],alto+.16),(*inner[j],alto+.16)],mat)
        b, c = rectangulo(w-.13,l-.13)[i], rectangulo(w-.13,l-.13)[j]
        n = max(2,round(hypot(c[0]-b[0],c[1]-b[1])/cada))
        for m in range(n):
            almena(g,b[0]+(c[0]-b[0])*m/n,b[1]+(c[1]-b[1])*m/n,alto+.16,i*pi/2,mat,punta=punta)
    g.face([(*p,alto) for p in inner],'Solado')
    for i in range(1 if w < 1.1 else 2):
        panel(g,0.,-l/2-.012-k*(.5+.6*i)/(alto-foot),alto-.5-.6*i,.05,.26,'Sombra')
    marca([mundo(g,*p) for p in up],alto)
    return g


def cubo(f, x, d, r, alto, mat='Sillar', hondo=.8, n=28):
    """A round tower for guns: a sloping foot, a moulding, a parapet with broad gaps and loops shaped like a cross and a ball."""
    foot = min(terreno(x+r*cos(a),d+r*sin(a)) for a in (0.,1.5,3.,4.5))-hondo
    g = f.child(x,d,0.)
    knee = foot+.42*(alto-foot)
    torno(g,[(foot,1.2*r),(knee,1.05*r),(alto-.22,r)],mat,n,lid=False)
    torno(g,[(knee-.03,1.05*r),(knee,1.09*r),(knee+.06,1.09*r),(knee+.1,1.045*r)],'Sillar claro',n,lid=False)
    torno(g,[(alto-.22,r),(alto-.19,1.05*r),(alto-.12,1.05*r),(alto-.09,r),(alto+.16,r)],'Sillar claro',n,lid=False)
    torno(g,[(alto+.16,r),(alto+.16,.8*r),(alto,.8*r)],'Sillar claro',n,lid=False)
    torno(g,[(alto,.82*r)],'Solado',n)
    m = max(7,round(2*pi*r/.62))
    for k in range(m):
        ring = [(cos(a),sin(a)) for a in (2*pi*(k+t)/m for t in (.18,.5,.82))]
        rows = [[(s*c,s*e,z) for c,e in ring] for s,z in ((r,alto+.15),(r,alto+.33),(.93*r,alto+.42),(.8*r,alto+.42),(.8*r,alto+.15))]
        for p,q in zip(rows,rows[1:]):
            for i in range(2):
                g.face([p[i],p[i+1],q[i+1],q[i]],mat)
        g.face([row[0] for row in rows][::-1],mat)
        g.face([row[2] for row in rows],mat)
    for k,z in ((-3,.62),(1,.62),(4,.62),(-1,1.35),(3,1.35)):
        if alto-z < knee+.25:
            continue
        s = (alto-.22-(alto-z))/(alto-.22-knee)
        h, q = g.child(0.,0.,alto-z,k*360./n), (r+.05*r*s)*cos(pi/n)+.012
        panel(h,0.,-q,.06,.035,.24,'Sombra')
        panel(h,0.,-q-.004,.08,.13,.035,'Sombra')
        h.face([(.05*cos(i*pi/4),-q,-.1+.05*sin(i*pi/4)) for i in range(8)],'Sombra')
    marca([(x+r*cos(a),d+r*sin(a)) for a in [2*pi*i/10 for i in range(10)]],alto)
    return g


adarve = ((-3.,8.9),(8.5,8.9),(9.2,6.8),(14.6,6.1),(15.8,5.5),(21.,4.6),(25.4,3.9))


def sobre(x, d):
    """Height of the wall walk: a little above the ground inside the fortress, higher on the north side."""
    t, o = en_loma(x,d)
    return float(np.interp(t,*zip(*adarve)))-.12*o


def bandera(label, x, d, z, width, campo, cruz, rot=0.):
    """A flag with a cross from edge to edge, in the breeze."""
    cols, rows = 18, 10
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            vertices.append((width*(.942+.024*curl)*u,.138*width*u*curl,-width*(v*2/3+u*(.104+.082*curl))))
    for tint in (campo,cruz):
        faces = []
        for i in range(cols):
            for j in range(rows):
                if (i in (8,9) or j in (4,5)) == (tint == cruz):
                    t = i*(rows+1)+j
                    faces.append((t,t+1,t+rows+2,t+rows+1))
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


def asta(f, x, d, z, h, chi, width=.6, rot=.12):
    """A flagstaff with the flag of Spain, of Andalusia or of Almería."""
    f.tube((x,d,z),(x,d,z+h),.024,'Blanco',.014,n=6)
    f.lump(x,d,z+h+.02,.03,.03,.03,'Dorado',n=6)
    p, top = mundo(f,x,d), f.p(x,d,z+h-.02).z
    if chi == 'Almería':
        bandera('Banderas • Almería',*p,top,width,'fbf8ef','c8382d',rot)
    else:
        tricolour('Banderas • '+chi,*p,top,width,('c8202c','f4bd2c','f4bd2c','c8202c') if chi == 'España' else ('1d7a4c','fbf8ef','1d7a4c'),rot)


def homenaje():
    """The keep in the middle of the castle, with its coat of arms, twin windows and flags."""
    f, alto = Frame('Alcazaba • Torre del Homenaje'), 10.9
    g = torre(f,*loma(4.9,.2),-30.,2.4,2.3,alto,'Sillar',punta=0.)
    lean = lambda z: .03*(alto+.16-z)
    for z,h in ((alto-.18,.09),(alto-1.45,.07)):
        g.box(0.,0.,z,2.5+2*lean(z),2.4+2*lean(z),h,'Sillar claro')
    for turn,l,us in ((0.,2.3,(-.62,.62)),(90.,2.4,(-.55,.55))):
        k, z = g.child(0.,0.,0.,turn), alto-1.2
        for u in us:
            e = l/2+lean(z)+.012
            panel(k,u,-e,z+.27,.4,.72,'Sillar claro')
            for s in (-1,1):
                k.face([(u+s*.085+a,-e-.008,z+b) for a,b in ((-.06,0.),(.06,0.),(.06,.42),(.03,.49),(0.,.52),(-.03,.49),(-.06,.42))],ventanas[4])
        z = alto-1.88
        e = l/2+lean(z)+.012
        k.face([(a,-e,z+b) for a,b in ((0.,-.26),(.2,-.1),(.2,.22),(-.2,.22),(-.2,-.1))],'Sillar claro')
        k.face([(.7*a,-e-.012,z+.02+.7*b) for a,b in ((0.,-.26),(.2,-.1),(.2,.22),(-.2,.22),(-.2,-.1))],'Almagra')
    g.box(.5,.4,alto+.22,.7,.7,.44,'Sillar claro')
    g.box(.5,.4,alto+.46,.8,.8,.05,'Solado')
    for u,v,h,chi,w in ((-.7,-.55,1.3,'España',.72),(.2,-.75,1.12,'Andalucía',.6),(.85,-.35,1.12,'Almería',.6)):
        asta(g,u,v,alto,h,chi,w)


def alcazaba():
    f = Frame('Alcazaba • Castillo cristiano')
    recinto = [loma(*p) for p in ((1.5,2.35),(6.9,2.75),(8.9,2.7),(8.9,-2.7),(3.9,-2.7),(.9,-1.),(1.5,2.35))]
    lienzo(f,recinto,lambda x,d: 8.9,'Sillar',.34,2.,.5,.8,0.)
    for (t,o),r,h in (((.7,-1.),1.22,9.5),((1.5,2.35),1.08,9.3),((6.9,2.7),1.02,9.3),((4.,-2.7),.9,9.2)):
        cubo(f,*loma(t,o),r,h)
    homenaje()
    f = Frame('Alcazaba • Murallas')
    for s in (1,-1):
        line = [loma(t,s*o) for t,o in ((9.,2.5),(15.6,2.35),(21.,2.15),(24.,1.2),(25.2,0.))]
        lienzo(f,line[::s],sobre,'Tapial')
        for t,o,w in ((12.2,2.5,.9),(15.7,2.36,1.25),(19.,2.24,.85),(21.8,2.,.9)):
            x, d = loma(t,s*o)
            torre(f,x,d,-30.,w,w,sobre(x,d)+(.7 if w > 1. else .36),'Tapial')
    torre(f,*loma(24.8,.1),-30.,1.1,1.1,4.5,'Tapial')
    # The Muro de la Vela crosses the ridge, with the bell that once called the watch.
    lienzo(f,[loma(15.6,2.2),loma(15.6,-2.2)],lambda x,d: 6.5,'Tapial',punta=.1)
    x, d = loma(15.6,-.3)
    g = f.child(x,d,6.4,-30.)
    for s in (-1,1):
        g.box(s*.3,0.,.45,.2,.3,.9,'Sillar claro')
    g.box(0.,0.,.98,.95,.34,.18,'Sillar claro')
    g.prism([(-.46,1.07),(.46,1.07),(0.,1.32)],-.16,.32,'Sillar claro')
    torno(g.child(0.,0.,.42),[(0.,.15),(.05,.14),(.2,.09),(.27,.03)],'Dorado',10)


def recintos(rng):
    """Inside the walls: the hermitage and the white houses above, gardens with channels and cypresses below."""
    f = Frame('Alcazaba • Segundo recinto')
    suelo_en = lambda t,o: terreno(*loma(t,o))
    # San Juan, once a mosque.
    x, d = loma(12.7,.5)
    g = f.child(x,d,suelo_en(12.7,.5)-.1,60.)
    for a,b in zip(rectangulo(2.5,1.4),rectangulo(2.5,1.4)[1:]+rectangulo(2.5,1.4)[:1]):
        g.face([(*a,-.3),(*b,-.3),(*b,1.15),(*a,1.15)],'Fachada albero')
    for s in (-1,1):
        g.face([(-s*1.33,-s*.8,1.08),(s*1.33,-s*.8,1.08),(s*1.33,0.,1.55),(-s*1.33,0.,1.55)],'Teja')
        g.face([(s*1.25,-s*.7,1.15),(s*1.25,s*.7,1.15),(s*1.25,0.,1.52)],'Fachada albero')
    for u in (-.7,.1,.8):
        panel(g,u,-.712,.7,.16,.4,ventanas[4])
    h = g.child(-1.25,0.,1.5,90.)
    h.box(0.,0.,.25,.5,.16,.5,'Fachada albero')
    h.prism([(-.27,.5),(.27,.5),(0.,.68)],-.09,.18,'Teja')
    panel(h,0.,-.092,.27,.17,.24,'Sombra')
    for t,o,w,l,h in ((10.6,-1.3,1.2,1.1,.8),(11.5,-.2,.9,1.1,.7),(14.2,-1.4,1.3,1.,.85),(10.6,1.1,1.1,.9,.6)):
        x, d = loma(t,o)
        k = f.child(x,d,suelo_en(t,o),60.)
        pretil(k,rectangulo(w,l),-.3,h,'Fachada blanca','Baldosín claro',.1,.06,'Cal')
        panel(k.child(-w/2,0.,0.,-90.),0.,-.011,.25,.2,.44,'Verde botella')
    # The gardens: clipped hedges round pools, terrace under terrace.
    f, seto, flor = Frame('Alcazaba • Jardines'), Frame('Clipped hedges • Alcazaba'), Frame('Terrace flowers • Alcazaba')
    for t,o in ((17.2,.9),(17.2,-1.),(19.4,.8),(19.5,-.9),(21.6,.5),(21.7,-.9)):
        x, d = loma(t,o)
        z = suelo_en(t,o)+.05
        k, e, b = f.child(x,d,z,60.), seto.child(x,d,z,60.), flor.child(x,d,z,60.)
        k.box(0.,0.,-.1,1.7,1.4,.26,'Sillar claro')
        k.box(0.,0.,.04,1.3,.2,.02,'Alberca')
        for s in (-1,1):
            e.box(0.,s*.52,.14,1.5,.13,.24,'Ciprés 3')
            e.box(s*.74,0.,.14,.12,.66,.24,'Ciprés 2')
            for i in range(5):
                b.lump(-.5+.25*i,s*.31,.13,.1,.08,.1,rng.choice(('Flor 0','Flor 1','Flor 3','Ficus 4','Ficus 5')),rng,n=5,bands=2)
    arboles = Frame('Alcazaba • Árboles')
    for t,o,h in ((16.6,1.6,1.5),(16.6,.1,1.7),(16.7,-1.6,1.6),(18.3,1.6,1.4),(18.3,-.1,1.6),(18.4,-1.7,1.5),(20.5,1.4,1.4),(20.6,-.2,1.6),(20.7,-1.5,1.5),(22.8,.9,1.3),(22.9,-.7,1.5),(23.8,.1,1.2),(9.8,0.,1.3),(14.8,1.5,1.2)):
        x, d = loma(t,o)
        cipres(arboles.child(x,d,suelo_en(t,o)),h*rng.uniform(.92,1.1),rng)
    for t,o,h in ((17.6,0.,1.9),(19.4,-1.7,2.2),(21.,.5,1.9),(13.9,1.6,1.8),(22.,-1.3,1.7),(10.,-2.,1.9)):
        x, d = loma(t,o)
        palmera(arboles.child(x,d,suelo_en(t,o)),h,rng)
    for t,o in ((11.6,1.5),(13.4,-.6),(18.,1.),(19.9,-.2),(22.4,.1)):
        x, d = loma(t,o)
        arbol(arboles.child(x,d,suelo_en(t,o)),'Olive crowns • Alcazaba','Olivo',.8,.42,rng,5)


def rampa():
    """The approach climbs in two bends below the south wall to the gate tower."""
    f = Frame('Alcazaba • Acceso')
    line = [(*loma(24.6,6.6),1.4),(*loma(17.4,5.7),2.7),(*loma(17.,4.7),2.95),(*loma(21.4,3.5),3.75)]
    for (a,b,z),(c,e,y) in zip(line,line[1:]):
        n = hypot(c-a,e-b)
        ux, ud = (c-a)/n*.42, (e-b)/n*.42
        quad = [(a+ud,b-ux,z),(c+ud,e-ux,y),(c-ud,e+ux,y),(a-ud,b+ux,z)]
        f.face(quad,'Solado')
        for (p,q,h),(r,s,k) in ((quad[0],quad[1]),(quad[2],quad[3])):
            wx, wd = (s-q)/hypot(r-p,s-q)*.07, -(r-p)/hypot(r-p,s-q)*.07
            for i in range(m := max(1,round(n/.8))):
                t0, t1 = i/m, (i+1)/m
                p0, p1 = [(p+(r-p)*t,q+(s-q)*t,h+(k-h)*t) for t in (t0,t1)]
                foot = min(terreno(p0[0],p0[1]),terreno(p1[0],p1[1]),p0[2]-.2)-.4
                f.face([(p0[0]+wx,p0[1]+wd,foot),(p1[0]+wx,p1[1]+wd,foot),(p1[0]+wx,p1[1]+wd,p1[2]+.17),(p0[0]+wx,p0[1]+wd,p0[2]+.17)],'Tapial')
                f.face([(p0[0]+wx,p0[1]+wd,p0[2]+.17),(p1[0]+wx,p1[1]+wd,p1[2]+.17),(p1[0]-wx,p1[1]-wd,p1[2]+.17),(p0[0]-wx,p0[1]-wd,p0[2]+.17)],'Sillar claro')
                f.face([(p1[0]-wx,p1[1]-wd,p1[2]-.02),(p0[0]-wx,p0[1]-wd,p0[2]-.02),(p0[0]-wx,p0[1]-wd,p0[2]+.17),(p1[0]-wx,p1[1]-wd,p1[2]+.17)],'Tapial')
    g = torre(f,*loma(21.7,3.),-30.,1.25,1.1,5.5,'Tapial')
    g.face([(a,-.55-.05,4.+b) for a,b in ((-.26,-.4),(.26,-.4),(.26,.12),(.31,.24),(.2,.42),(0.,.5),(-.2,.42),(-.31,.24),(-.26,.12))],'Ladrillo')
    g.face([(.78*a,-.55-.062,3.98+.8*b) for a,b in ((-.26,-.46),(.26,-.46),(.26,.12),(.31,.24),(.2,.42),(0.,.5),(-.2,.42),(-.31,.24),(-.26,.12))],'Sombra')


def jairan():
    """The wall of Jayrán: down from the ridge, through the gully and up to San Cristóbal with its towers and the white Christ."""
    f = Frame('Muralla de Jayrán')
    line = [loma(9.6,-2.5),(-6.6,6.2),(-8.8,9.),(-11.4,11.4)]
    lienzo(f,line[::-1],lambda x,d: terreno(x,d)+1.15,'Tapial viejo')
    for x,d,w in ((-5.6,4.9,1.),(-7.7,7.6,1.),(-9.9,10.,1.05)):
        torre(f,x,d,30.,w,w,terreno(x,d)+1.75,'Tapial viejo')
    x, d = cerro
    lienzo(f,[(x-2.6,d+.3),(x-1.,d-1.6),(x+1.4,d-1.3),(x+2.,d+.8)],lambda x,d: 5.3,'Tapial viejo')
    for a,b,w,h in ((-2.6,.3,1.1,6.1),(1.5,-1.2,1.15,6.2),(2.,.9,1.,6.),(-.3,2.,1.1,6.2)):
        torre(f,x+a,d+b,12.,w,w,h,'Tapial viejo')
    g = Frame('San Cristóbal • Sagrado Corazón',x-.5,d-.3,5.1,8.)
    for z,w,h in ((.15,1.5,.3),(.42,1.2,.26),(1.05,.62,1.),(1.6,.78,.12)):
        g.box(0.,0.,z,w,w,h,'Cal')
    panel(g,0.,-.32,1.1,.2,.3,'Dorado')
    torno(g.child(0.,0.,1.66),[(0.,.25),(.08,.25),(.5,.17),(.92,.2),(1.02,.09)],'Cal',9)
    for s in (-1,1):
        g.beam((s*.14,0.,2.55),(s*.44,-.05,2.62),.13,.11,'Cal')
        g.beam((s*.4,-.04,2.62),(s*.6,-.1,2.7),.09,.08,'Cal')
    g.lump(0.,-.01,2.82,.1,.11,.13,'Cal',n=8,bands=4)


def cueva(f, x, d, z, turn, w, rng):
    """A house dug into the cliff: a limewashed front, a door, a window and a chimney that grows out of the rock."""
    g = f.child(x,d,z,turn)
    h = rng.uniform(.86,1.)
    tono = rng.choice(('Fachada blanca','Fachada blanca','Fachada hueso','Fachada celeste','Fachada albero','Fachada rosa','Fachada azul'))
    marco = rng.choice(vivos) if tono in blancos else 'Blanco'
    k = [rng.uniform(-.06,.06) for _ in range(4)]
    g.prism([(-.5*w,-.3),(.5*w,-.3),(.51*w,.68*h+k[0]),(.36*w,.95*h+k[1]),(.02*w,1.04*h),(-.33*w,.97*h+k[2]),(-.52*w,.7*h+k[3])],0.,.55,tono)
    g.face([(-.5*w,-.007,-.05),(.5*w,-.007,-.05),(.5*w,-.007,.18),(-.5*w,-.007,.18)],marco)
    s = rng.choice((-1,1))
    puerta(g,s*.2*w,.02,marco,rng,True,.25,.5)
    hueco(g,-s*.22*w,.27,.19,.2,marco,rng,True)
    g.box(0.,-.52,-.02,w+.5,1.,.07,'Losa clara')
    for a in (-1,1):
        g.box(a*.3*w+a*.08,-1.,.07,.42*w,.08,.24,'Cal')
    for i in range(rng.choice((1,2,3))):
        maceta(g.child(rng.uniform(-.45,.45)*w,-.86,.02),.055,rng)
    c = g.child(rng.uniform(-.2,.2)*w,1.15,h+.05)
    torno(c,[(-.4,.13),(.34,.1),(.36,.14),(.41,.14),(.52,.04)],'Cal',8)
    g.lump(-s*.02*w,-.05,.62,.03,.03,.045,'Farol',n=5,bands=2)
    g.light('Cuevas • portal',(-s*.02*w,-.246,.55),1.85,.089,'ffc481')


def baile(g):
    """Two dancers, one hand aloft. Each tier of the skirt follows the same sweeping pleats."""
    for s,dress,trim in ((-1,'Rojo','Blanco'),(1,'Negro','Rojo')):
        f = g.child(.298*s,-.058*s,0.,-s*41.)
        def hem(i,z,r):
            a = pi*i/9
            return (.104*s*(1.-z/.42)+r*cos(a),r*sin(a),z+.036*(1.-z/.42)*cos(a*3))
        for z,r in ((.043,.269),(.143,.217),(.236,.176)):
            for i in range(18):
                R = r+(.034 if i%2 else -.02)
                S = r+(.034 if not i%2 else -.02)
                f.face([hem(i,z,R),hem(i+1,z,S),hem(i+1,z+.04,S-.016),hem(i,z+.04,R-.016)],trim)
                f.face([hem(i,z+.04,R-.016),hem(i+1,z+.04,S-.016),hem(i+1,.38,.074),hem(i,.38,.074)],dress)
        f.tube((0.,0.,.364),(-s*.047,0.,.539),.076,dress,.118,n=7)
        f.lump(-s*.055,0.,.65,.065,.067,.084,'Piel',n=7)
        f.lump(-s*.055,.021,.695,.072,.069,.059,'Pelo',n=7)
        f.lump(-s*.055,.088,.697,.046,.046,.047,'Pelo',n=6)
        f.lump(s*.006,-.027,.71,.037,.042,.036,'Rojo',n=6)
        f.line([(.042*s,0.,.522),(.211*s,.01,.726),(.01*s,0.,.882),(-.047*s,-.025,.852)],.028,'Piel',n=5)
        f.line([(-.13*s,0.,.512),(-.28*s,-.055,.426),(-.19*s,-.202,.381)],.029,'Piel',n=5)


def tablao():
    """An open-air stage on a stone terrace, level with the upper cave houses."""
    x,d = -4.93,-15.52
    h = suelos_cueva[2]-.218
    f = Frame('Tablao de las cuevas',x,d,h,5.)
    f.box(0.,0.,-1.344,2.88,1.28,1.836,'Tapial')
    for u in (-1.313,-.461,.461,1.313):
        f.box(u,-.637,-1.341,.161,.21,1.861,'Sillar')
        f.box(u,-.663,-.535,.221,.256,.221,'Cal')
    for i in range(12):
        f.box(1.688,.596-.143*i,-1.156-.073*i,.416,.151,2.292-.146*i,'Losa clara')
    f.box(0.,0.,-.234,2.97,1.33,.434,'Cal')
    for i in range(10):
        f.box(0.,-.612+.136*i,-.02,3.014,.131,.04,'Tabla' if i%3 else 'Madera')
    f.box(0.,-.671,-.153,2.989,.034,.117,'Añil')
    baile(f)
    for s in (-1,1):
        # Bent knees and a guitar resting on the player's lap.
        k = f.child(s*.897,.164,0.,s*-34.)
        k.box(0.,.012,.137,.213,.191,.256,'Madera')
        for j in (-1,1):
            k.line([(j*.051,.012,.3),(j*.076,-.197,.26),(j*.092,-.225,.039)],.047,'Negro',n=5)
        k.tube((0.,.021,.28),(0.,0.,.536),.081,'Blanco',.114,n=7)
        k.lump(0.,-.014,.641,.066,.072,.083,'Piel morena',n=7)
        k.lump(0.,-.014,.697,.071,.074,.055,'Pelo',n=7)
        k.lump(-.069,-.167,.367,.135,.052,.128,'Naranja',n=8,bands=4)
        k.lump(.061,-.167,.414,.094,.052,.086,'Amarillo',n=8,bands=4)
        k.lump(.021,-.217,.404,.034,.01,.034,'Negro',n=6)
        k.tube((.074,-.16,.424),(.373,-.158,.569),.024,'Puerta',n=5)
        k.line([(-.093,0.,.521),(-.178,-.154,.496),(-.061,-.215,.39)],.024,'Piel morena',n=4)
        k.line([(.089,0.,.521),(.155,-.081,.355),(.239,-.17,.52)],.024,'Piel morena',n=4)
        f.tube((1.398*s,.42,0.),(1.398*s,.42,1.528),.026,'Hierro',n=5)
        k = f.child(s*1.277,-.39)
        torno(k,[(0.,.087),(.19,.148),(.232,.157)],'Barro')
        for i in range(10):
            k.lump(.111*cos(2.4*i),.111*sin(2.4*i),.261+.064*cos(i),.054,.059,.063,'Rojo' if i%3 else 'Verde',n=5)
        f.light('Tablao',(s*.917,-.733,1.14),9.,.134,'ffcf92',(0.,0.,.3))
    line = [(1.4*t,.42,1.136+.375*t*t) for t in np.linspace(-1.,1.,15).tolist()]
    f.line(line,.009,'Hierro',n=3)
    for i,(x,d,z) in enumerate(line[1:-1]):
        f.lump(x,d,z-.061,.054,.054,.079,'Farol' if i%3 else 'Rojo',n=6)


def cuevas_habitadas(rng):
    f = Frame('Cuevas')
    for (x,d,turn,w),z in zip(cuevas,suelos_cueva):
        cueva(f,x,d,z,turn,w,rng)
    tablao()


# --- The lower town --------------------------------------------------------------------------

def catedral():
    """The Encarnación, built as a fortress against raids from the sea: buttresses, merlons and a flat roof for guns."""
    f, k = Frame('Catedral de la Encarnación',*catedral_en,llano+.35,catedral_giro), 1.14
    f.x, f.d, f.z = [k*v for v in (f.x,f.d,f.z)]
    m, claro = 'Arenisca', 'Sillar claro'
    def coronado(loop, z, h, paso=.3):
        """A block with a parapet of merlons."""
        inner = encoge(loop,.13)
        for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
            f.face([(*a,z),(*b,z),(*b,h+.12),(*a,h+.12)],m)
            f.face([(*a,h+.12),(*b,h+.12),(*e,h+.12),(*c,h+.12)],claro)
            f.face([(*e,h),(*c,h),(*c,h+.12),(*e,h+.12)],m)
            g, w = pared(f,a,b)
            g.box(0.,-.02,h-.03,w+.06,.09,.06,claro)
            n = max(2,round(w/paso))
            for i in range(n):
                almena(g,w*((i+.5)/n-.5),.065,h+.12,0.,m,.17,.12,.14,.07)
        f.face([(*p,h) for p in inner],'Solado')
        marca([mundo(f,*p) for p in loop],llano+.35+k*h)
    nave, claustro = rectangulo(3.3,5.2,0.,2.6), rectangulo(2.3,3.9,2.8,2.4)
    coronado(nave,-.9,2.35)
    coronado(claustro,-.9,1.3)
    # The cloister is open in the middle, with orange trees.
    f.box(2.85,2.5,1.33,1.2,2.1,.1,'Césped')
    for i in range(2):
        for j in range(3):
            f.child(2.6+.5*i,1.9+.6*j,1.38,name='Terrace flowers • claustro').lump(0.,0.,.16,.17,.17,.16,'Ficus %d'%(2+(i+j)%3),Random(i*7+j),n=7)
    # Buttresses along the side of the plaza and on the front.
    for d0 in (.9,1.95,3.,4.05,5.1):
        f.box(-1.78,d0,.75,.3,.26,3.3,m)
        f.prism([(-1.93,2.4),(-1.63,2.4),(-1.63,2.72)],d0-.13,.26,claro)
    for u in (.12,1.5):
        f.box(u,-.13,.85,.3,.3,3.5,m)
        f.box(u,-.13,2.63,.36,.36,.07,claro)
        torno(f.child(u,-.13,2.66),[(0.,.15),(.2,.09),(.36,.02)],claro,6)
    # The west door: two storeys of columns under a pediment.
    g = f.child(.81,0.)
    g.box(0.,-.05,.62,.86,.1,1.24,claro)
    g.box(0.,-.07,1.27,.98,.16,.09,claro)
    g.prism([(-.46,1.32),(.46,1.32),(0.,1.58)],-.1,.12,claro)
    for s in (-1,1):
        for u in (.26,.4):
            g.tube((s*u,-.13,.04),(s*u,-.13,1.2),.035,claro,.03,n=7)
    g.face([(a,-.112,b) for a,b in ((-.19,.0),(.19,.0),(.19,.62),(.13,.76),(0.,.82),(-.13,.76),(-.19,.62))],'Puerta')
    g.face([(.17*cos(i*pi/5),-.012,1.92+.17*sin(i*pi/5)) for i in range(10)],claro)
    g.face([(.12*cos(i*pi/5),-.02,1.92+.12*sin(i*pi/5)) for i in range(10)],ventanas[3])
    # The great door towards the plaza, on the left.
    g = f.child(-1.65,2.47,0.,-90.)
    g.box(0.,-.08,.6,.8,.16,1.2,claro)
    g.box(0.,-.1,1.25,.92,.24,.1,claro)
    g.box(0.,-.06,1.6,.46,.12,.6,claro)
    g.prism([(-.27,1.9),(.27,1.9),(0.,2.08)],-.1,.12,claro)
    panel(g,0.,-.165,.4,.36,.76,'Puerta')
    panel(g,0.,-.125,1.6,.24,.36,ventanas[3])
    for d0 in (1.43,3.52,4.58):
        k = f.child(-1.65,d0,0.,-90.)
        k.face([(a,-.012,1.35+b) for a,b in ((-.1,0.),(.1,0.),(.1,.42),(.06,.52),(0.,.56),(-.06,.52),(-.1,.42))],ventanas[4])
    # The bell tower on the corner of the plaza.
    t = f.child(-1.55,.35)
    t.box(0.,0.,1.1,1.3,1.3,4.,m)
    for z,w in ((1.6,1.4),(3.1,1.44)):
        t.box(0.,0.,z,w,w,.08,claro)
    t.box(0.,0.,3.5,1.04,1.04,.8,m)
    t.box(0.,0.,3.93,1.18,1.18,.08,claro)
    t.box(0.,0.,4.16,.6,.6,.4,m)
    t.box(0.,0.,4.39,.7,.7,.06,claro)
    torno(t.child(0.,0.,4.41),[(0.,.3),(.12,.27),(.24,.16),(.32,.05),(.55,.012)],claro,8)
    for turn in (0.,-90.,90.):
        k = t.child(0.,0.,0.,turn)
        for u in (-.24,.24):
            k.face([(u+a,-.532,3.2+b) for a,b in ((-.11,0.),(.11,0.),(.11,.34),(.07,.44),(0.,.48),(-.07,.44),(-.11,.34))],'Sombra')
            k.lump(u,-.54,3.42,.055,.03,.06,'Dorado',n=6)
        panel(k,0.,-.312,4.15,.17,.24,'Sombra')
        panel(k,0.,-.662,2.3,.09,.42,'Sombra')
    marca([mundo(t,*p) for p in rectangulo(1.3,1.3)],llano+.35+3.4)
    # Round towers at the corners of the choir and the cloister.
    for u,v,r,h in ((3.95,.45,.42,1.75),(3.95,4.35,.42,1.7),(-1.5,5.3,.62,2.3),(0.,5.75,.75,2.2),(1.5,5.3,.62,2.3)):
        k = f.child(u,v)
        torno(k,[(-.9,1.04*r),(h-.1,r),(h-.07,1.1*r),(h,1.1*r),(h+.02,r),(h+.14,r)],m,16)
        for i in range(8):
            a = pi/4*i
            almena(k,.86*r*cos(a),.86*r*sin(a),h+.14,a+pi/2,m,.15,.11,.13,.07)
    torno(f.child(0.,3.7,2.35),[(0.,.78),(.42,.74),(.46,.82),(.52,.82),(.6,.66),(.78,.3),(.84,.1),(1.05,.08),(1.12,.02)],claro,8)
    for i in range(8):
        k = f.child(0.,3.7,2.35,45.*i)
        panel(k,0.,-.76*cos(pi/8)-.012,.24,.16,.22,ventanas[3])


def calzada(rng):
    """The coast road with its palms, parked vans and the promenade of the Parque Nicolás Salmerón."""
    f, g, h = Frame('Road bed'), Frame('Avenida • marcas'), Frame('Avenida • aceras')
    def tira(k, p, q, r0, r1, lift, mat):
        k.face([(x,d,terreno(x,d)+lift) for x,d in (junto(p,r0),junto(p,r1),junto(q,r1),junto(q,r0))],mat)
    for i,(p,q) in enumerate(zip(ronda,ronda[1:])):
        for r0,r1 in ((-1.05,-.35),(-.35,.35),(.35,1.05)):
            tira(f,p,q,r0,r1,.03,'Asfalto')
        for r0,r1 in ((-1.6,-1.05),(1.05,1.7)):
            tira(h,p,q,r0,r1,.075,'Losa clara')
        if i%2:
            tira(g,p,q,-.02,.02,.045,'Blanco')
    coches = Frame('Coches')
    for i in range(26):
        k = rng.randrange(6,len(ronda)-4)
        s = rng.choice((-1,1))
        x, d = junto(ronda[k],s*.55)
        coche(coches.child(x,d,terreno(x,d)+.04,degrees(ronda[k][2])+(0. if s > 0 else 180.)),rng.uniform(.76,.9),rng.choice(pinturas),rng.random() < .22)
    k = 58
    x, d = junto(ronda[k],.52)
    autobus(coches.child(x,d,terreno(x,d)+.04,degrees(ronda[k][2])),2.1,'Rojo')
    arboles = Frame('Avenida • palmeras')
    for i in range(3,len(ronda)-1,7):
        for r in (-1.35,1.4):
            x, d = junto(ronda[i],r)
            if en_cuadro(x,d,1.,.4):
                palmera(arboles.child(x,d,terreno(x,d)),rng.uniform(1.7,2.3),rng,d < -20.)
    for i in range(6,len(ronda)-1,14):
        x, d = junto(ronda[i],-1.2)
        farola(arboles.child(x,d,terreno(x,d),degrees(ronda[i][2])-90.),1.5,i%28 == 6,3.4)


def parque(rng):
    """Old rubber trees and palms between the lower town and the harbour."""
    f = Frame('Parque Nicolás Salmerón')
    for k in range(6,len(ronda)):
        x, d = junto(ronda[k],2.15)
        if not -9. < d < 22. or x > costa(d)-.4:
            continue
        if k%4 == 0:
            arbol(f.child(x,d,terreno(x,d)),'Garden trunks • parque','Ficus',1.05,.62,rng,6,.7)
        elif k%4 == 2:
            palmera(f.child(x+.2,d,terreno(x,d)),rng.uniform(1.5,2.1),rng,False)


# --- The harbour -----------------------------------------------------------------------------

def casco(f, l, ancho, paint, borda, alto=1., cubierta='Tabla'):
    """An open hull, its bow towards +x and the water line at zero."""
    n = 9
    def half(t):
        return ancho*.5*(1.-max(0.,(t-.45)/.55)**2.2)*(.8+.2*min(1.,t/.25))
    rows = []
    for i in range(n+1):
        t = i/n
        x, w, sheer = l*(t-.5), max(.004,half(t)), .1*l*alto*(1.+.75*max(0.,t-.4)**1.6)
        rows.append([(x+(.05*l*t if t > .8 else 0.),0.,-.03*l),(x,-.72*w,-.02*l),(x,-w,.45*sheer),(x+.03*l*t*t,-1.03*w,sheer)])
    for s in (1,-1):
        line = [[(x,s*y,z) for x,y,z in row] for row in rows]
        for p,q in zip(line,line[1:]):
            for k,mat in ((0,'Almagra'),(1,paint),(2,paint)):
                f.face([p[k],q[k],q[k+1],p[k+1]][::s],mat)
            a, b = p[3], q[3]
            f.face([a,b,(b[0],.88*b[1],b[2]),(a[0],.88*a[1],a[2])][::s],borda)
            f.face([(a[0],.88*a[1],a[2]),(b[0],.88*b[1],b[2]),(b[0],.86*b[1],.5*b[2]),(a[0],.86*a[1],.5*a[2])][::s],'Blanco')
        f.face([line[0][0],line[0][1],line[0][2],line[0][3],(line[0][3][0],0.,line[0][3][2])][::-s],paint)
    deck = [(r[3][0],.86*r[3][1],.5*r[3][2]) for r in rows]
    for p,q in zip(deck,deck[1:]):
        f.face([p,q,(q[0],-q[1],q[2]),(p[0],-p[1],p[2])],cubierta)


def pesquero(f, l, paint, rng):
    """A trawler with its wheelhouse forward, gantry, booms and nets."""
    casco(f,l,.33*l,paint,'Blanco',1.35)
    f.box(.12*l,0.,.21*l,.26*l,.21*l,.19*l,'Blanco')
    f.box(.12*l,0.,.315*l,.32*l,.25*l,.025*l,paint)
    f.box(.07*l,0.,.36*l,.12*l,.13*l,.07*l,'Blanco')
    for s in (-1,1):
        panel(f.child(.12*l,s*.105*l,0.,90.+90.*s),0.,-.006,.25*l,.2*l,.06*l,ventanas[4])
    panel(f.child(.25*l,0.,0.,90.),0.,-.006,.25*l,.17*l,.06*l,ventanas[3])
    for s in (-1,1):
        f.tube((-.4*l,s*.12*l,.1*l),(-.36*l,s*.08*l,.5*l),.013*l,'Naranja',n=4)
        f.tube((.02*l,s*.04*l,.33*l),(-.2*l,s*.26*l,.62*l),.008*l,'Blanco',n=4)
    f.tube((-.36*l,-.09*l,.5*l),(-.36*l,.09*l,.5*l),.013*l,'Naranja',n=4)
    f.tube((.02*l,0.,.32*l),(0.,0.,.78*l),.011*l,'Blanco',.006*l,n=5)
    f.tube((0.,0.,.76*l),(-.36*l,0.,.5*l),.004*l,'Hierro',n=3)
    f.tube((0.,0.,.76*l),(.46*l,0.,.2*l),.004*l,'Hierro',n=3)
    f.lump(0.,0.,.79*l,.016*l,.016*l,.018*l,'Bombilla',n=5,bands=2)
    f.lump(-.2*l,.02*l,.13*l,.1*l,.09*l,.06*l,rng.choice(('Red verde','Red ocre','Naranja')),rng,n=7,bands=3)
    for i in range(4):
        f.box((-.32+.05*i)*l,-.06*l,.1*l,.04*l,.06*l,.035*l,rng.choice(('Blanco','Azul','Amarillo')))


def barca(f, l, paint, rng):
    casco(f,l,.36*l,paint,rng.choice(('Blanco','Blanco','Rojo','Amarillo')),1.1)
    for u in (-.24,.02,.24):
        f.box(u*l,0.,.1*l,.07*l,.3*l,.022*l,'Madera')


def muelle(f, line, w, top, mat='Hormigón', borde='Losa clara'):
    """A jetty along (x, d) points with fenders and bollards."""
    for (a,b),(c,e) in zip(line,line[1:]):
        n = hypot(c-a,e-b)
        g = f.child((a+c)/2,(b+e)/2,0.,degrees(atan2(e-b,c-a)))
        g.box(0.,0.,(top+mar-.5)/2,n,w,top-mar+.5,mat)
        for s in (-1,1):
            g.box(0.,s*(w/2-.07),top+.02,n,.14,.04,borde)
            for i in range(m := max(1,int(n/1.1))):
                u = n*((i+.5)/m-.5)
                g.box(u,s*(w/2+.02),mar+.28,.1,.06,.34,'Goma')
                torno(g.child(u+.2,s*(w/2-.12),top+.03),[(0.,.03),(.07,.025),(.08,.045),(.1,.04)],'Hierro',6)


def orillas():
    """The edge of the quays, down to the water."""
    f = Frame('Quay coping')
    ds = [-94.+.8*i for i in range(150)]
    for a,b in zip(ds,ds[1:]):
        if b > 25.:
            break
        p, q = (costa(a),a), (costa(b),b)
        f.face([(p[0]-.35,p[1],llano+.04),(p[0]+.03,p[1],llano+.04),(q[0]+.03,q[1],llano+.04),(q[0]-.35,q[1],llano+.04)],'Losa clara')
        f.face([(p[0]+.03,p[1],mar-.5),(q[0]+.03,q[1],mar-.5),(q[0]+.03,q[1],llano+.04),(p[0]+.03,p[1],llano+.04)],'Hormigón')


def puerto_pesquero(rng):
    """The fishing harbour below La Chanca: jetties, trawlers, nets drying on the quay and the market hall."""
    f, top = Frame('Puerto pesquero'), llano
    muelle(f,[(15.2,-27.),(21.,-25.4)],1.3,top-.1)
    muelle(f,[(15.,-44.),(19.4,-42.8)],1.2,top-.1)
    flota = Frame('Flota pesquera')
    tonos = ('Azul','Azul','Blanco','Verde','Rojo','Azul marino','Turquesa','Blanco')
    for i,(x,d,a,l) in enumerate(((17.4,-23.6,195.,2.7),(20.,-22.9,14.,2.5),(17.2,-28.4,12.,2.9),(20.1,-27.4,196.,2.6),(16.6,-41.6,192.,2.6),(17.,-45.6,15.,2.8),(19.8,-45.,200.,2.4),
                                  (16.4,-17.4,91.,2.7),(16.55,-13.6,-88.,2.6),(16.7,-9.7,92.,2.5),(16.7,-51.4,88.,2.7),(16.9,-55.2,-94.,2.5))):
        pesquero(flota.child(x,d,mar+.03,a+rng.uniform(-3.,3.)),l,tonos[i%8],rng)
    for i in range(9):
        barca(flota.child(15.3+rng.uniform(-.1,.15),-37.2+.92*i,mar+.03,rng.uniform(-8.,8.)),rng.uniform(1.,1.3),rng.choice(('Azul','Blanco','Verde','Rojo','Turquesa')),rng)
    # The market hall and the net stores.
    for x,d,w,l,h,tone,roof in ((13.4,-39.,1.5,7.6,1.15,'Fachada blanca','Zinc'),(13.7,-52.6,1.4,5.2,.95,'Fachada celeste','Zinc'),(13.2,-21.6,1.3,4.4,.9,'Fachada blanca','Zinc')):
        a = 90.+degrees(atan2(costa(d+2.)-costa(d-2.),4.))*-1.
        g = f.child(x,d,top,a-90.)
        prisma(g,rectangulo(w,l),-.1,h,tone,roof)
        for s in (-1,1):
            g.face([(s*(w/2+.12),-s*(l/2+.1),h-.02),(s*(w/2+.12),s*(l/2+.1),h-.02),(0.,s*(l/2+.1),h+.3),(0.,-s*(l/2+.1),h+.3)],roof)
            g.face([(s*w/2,s*l/2,h),(-s*w/2,s*l/2,h),(0.,s*l/2,h+.28)],tone)
            k = g.child(s*w/2,0.,0.,90.*s)
            for i in range(m := int(l/.8)):
                u = l*((i+.5)/m-.5)
                panel(k,u,-.011,.36,.46,.7,('Azul','Sombra')[i%3 == 1])
                panel(k,u,-.011,.86,.4,.12,ventanas[3+i%2])
        marca([mundo(g,*p) for p in rectangulo(w,l)],top+h)
    for i in range(10):
        x, d = 14.1+rng.uniform(-.3,.3), -47.+4.2*i+rng.uniform(-.8,.8)
        if altura(x,d) < 0.:
            f.child(x,d,top).lump(0.,0.,.05,rng.uniform(.3,.5),rng.uniform(.4,.7),.13,rng.choice(('Red verde','Red ocre','Red verde','Azul')),rng,n=9,bands=3)
    for i in range(26):
        x, d = 14.3+rng.uniform(-.5,.3), rng.uniform(-60.,-8.)
        if altura(x,d) < 0.:
            for j in range(rng.choice((1,2,3))):
                f.box(x,d,top+.07+.11*j,.24,.17,.1,rng.choice(('Blanco','Azul','Amarillo','Naranja','Azul claro')))


def dique(rng):
    """The breakwater with its lamp, and what lies in the lee of it."""
    f = Frame('Dique de Poniente')
    line = curva([(27.,-34.),(22.8,-14.),(21.5,2.),(20.,14.),(17.4,25.)],.55)
    for i,p in enumerate(line):
        for o in (-1.3,-.85,.85,1.35):
            x, d = junto(p,o)
            r = rng.uniform(.24,.42)
            f.lump(x+rng.uniform(-.1,.1),d+rng.uniform(-.1,.1),mar+.16*(1.5-abs(o))+.05,r,r*rng.uniform(.8,1.2),r*.8,'Escollera',rng,n=6,bands=4)
    for p,q in zip(line,line[1:]):
        a, b, c, e = junto(p,-.75), junto(p,.75), junto(q,.75), junto(q,-.75)
        f.face([(*a,.3),(*b,.3),(*c,.3),(*e,.3)],'Hormigón')
        f.face([(*e,mar-.4),(*a,mar-.4),(*a,.3),(*e,.3)][::-1],'Hormigón')
        b, c, k, m = junto(p,.45), junto(q,.45), junto(q,.75), junto(p,.75)
        f.face([(*b,.3),(*b,.62),(*c,.62),(*c,.3)][::-1],'Hormigón')
        f.face([(*b,.62),(*m,.62),(*k,.62),(*c,.62)],'Losa clara')
        f.face([(*m,mar),(*k,mar),(*k,.62),(*m,.62)],'Hormigón')
    for i in range(4,len(line)-6,13):
        x, d = junto(line[i],-.45)
        farola(f.child(x,d,.3,degrees(line[i][2])),1.1,i in (30,56),2.6)
    x, d, _ = line[-1]
    g = f.child(x,d,.3)
    torno(g,[(0.,.3),(.14,.3),(.16,.17),(1.05,.12),(1.08,.2),(1.14,.2)],'Verde',10)
    g.lump(0.,0.,1.27,.09,.09,.12,'Luz verde',n=8)


def ferry(f, l):
    """The white ferry to Melilla and Oran, with a blue band and a raked funnel."""
    n = 14
    def half(t):
        return .083*l*(1.-max(0.,(t-.72)/.28)**2.3)*(.93+.07*min(1.,t/.1))
    rows = [[(l*(i/n-.5)+(.04*l*z/.09 if i > 11 else 0.)*(i-11)/3.,-max(.004,half(i/n))*k,z*l) for z,k in ((-.02,.86),(.012,.97),(.045,1.),(.058,1.),(.095,1.))] for i in range(n+1)]
    for s in (1,-1):
        for p,q in zip(rows,rows[1:]):
            for k,mat in enumerate(('Almagra','Blanco','Añil','Blanco')):
                f.face([(a,s*b,c) for a,b,c in (p[k],q[k],q[k+1],p[k+1])][::s],mat)
    f.face([(a,s*b,c) for s,row in ((1,rows[0]),(-1,rows[0][::-1])) for a,b,c in row][::-1],'Blanco')
    for p,q in zip(rows,rows[1:]):
        f.face([p[4],q[4],(q[4][0],-q[4][1],q[4][2]),(p[4][0],-p[4][1],p[4][2])],'Verde')
    for k,(a,b,z,w,h) in enumerate(((-.47,.3,.095,.158,.042),(-.45,.27,.137,.15,.034),(-.4,.25,.171,.142,.032),(-.1,.22,.203,.134,.03))):
        x, m = (a+b)*.5*l, round((b-a)*l/.16)
        f.box(x,0.,(z+h*.5)*l,(b-a)*l,w*l,h*l,'Blanco')
        f.box(x,0.,(z+h)*l,(b-a+.012)*l,(w+.012)*l,.005*l,'Moldura')
        for s in (-1,1):
            g = f.child(x,s*w*.5*l,0.,90.+90.*s)
            for i in range(m):
                panel(g,(b-a)*l*((i+.5)/m-.5),-.007,(z+h*.52)*l,.09,.36*h*l,ventanas[(3,4,5,3)[(i*7+k*3)%4]])
    panel(f.child(.22*l,0.,0.,90.),0.,-.007,.221*l,.12*l,.013*l,'Cristal')
    f.prism([(-.33*l,.203*l),(-.22*l,.203*l),(-.25*l,.3*l),(-.35*l,.3*l)],-.04*l,.08*l,'Añil')
    f.prism([(-.352*l,.3*l),(-.248*l,.3*l),(-.252*l,.315*l),(-.357*l,.315*l)],-.041*l,.082*l,'Rojo')
    for s in (-1,1):
        for i in range(4):
            f.lump((-.12+.09*i)*l,s*.081*l,.186*l,.03*l,.011*l,.011*l,'Naranja',n=6)
    f.tube((.15*l,0.,.23*l),(.13*l,0.,.33*l),.005*l,'Blanco',n=5)
    f.lump(.13*l,0.,.33*l,.007*l,.007*l,.007*l,'Bombilla',n=5,bands=2)


def puerto_mercante():
    """The passenger quay with a ferry alongside, and another one on its way out to the gulf."""
    f = Frame('Muelle de Levante')
    muelle(f,[(8.6,32.6),(15.4,34.6)],1.7,llano-.35)
    ferry(Frame('Ferry',12.6,31.6,nivel_mar(31.6)+.03,196.4),5.2)
    ferry(Frame('Ferry en ruta',10.6,54.,nivel_mar(54.)+.02,24.),3.)
    g = f.child(9.6,33.,llano-.35,16.4)
    g.box(0.,.2,.3,1.7,.8,.6,'Blanco')
    g.box(0.,.2,.62,1.84,.94,.05,'Zinc')
    panel(g,0.,-.211,.34,1.5,.26,ventanas[4])


def cable_ingles():
    """The ore pier of 1904: sandstone arches ashore, then iron columns and lattice girders out over the water."""
    x, d, a = 4.1,47.6,16.
    k, h = .84, 1.75
    g = Frame('Cable Inglés',x,d,nivel_mar(d)-.05,a)
    # The viaduct, four arches of cut stone.
    piedra, hierro = 'Arenisca lejana', 'Mineral'
    for i in range(4):
        u = -3.1+.82*i
        for s in (-1,1):
            line = [(-.41,-.4),(-.29,-.4),(-.29,.75*h-.25)]+[(-.29*cos(pi*j/6),.75*h-.25+.29*sin(pi*j/6)) for j in range(1,6)]+[(.29,.75*h-.25),(.29,-.4),(.41,-.4)]
            for p,q in zip(line[1:-1],line[2:-1]):
                g.face([(u+p[0],s*.42,p[1]),(u+q[0],s*.42,q[1]),(u+q[0],s*.42,h),(u+p[0],s*.42,h)][::-s],piedra)
            for b in (-.35,.35):
                g.box(u+b,s*.415,h/2-.2,.12,.012,h+.4,piedra)
        for p,q in zip(line[1:-1],line[2:-1]):
            g.face([(u+p[0],-.42,p[1]),(u+p[0],.42,p[1]),(u+q[0],.42,q[1]),(u+q[0],-.42,q[1])],piedra)
        g.box(u,0.,h+.03,.84,.94,.08,piedra)
    # Four towers of iron columns on round feet, the deck and its girders.
    n, paso_ = 5, 1.18
    for i in range(n):
        u = .3+paso_*i
        for v in (-.36,.36):
            for e in (-.16,.16):
                g.tube((u+e,v,-.3),(u+.6*e,.9*v,h-.05),.032,hierro,n=5)
                torno(g.child(u+e,v,-.4),[(0.,.1),(.5,.09)],piedra,7)
        for z in (.55,1.1):
            for v in (-.35,.35):
                g.beam((u-.16,v,z),(u+.16,v,z),.03,.03,hierro)
            g.box(u,0.,z,.03,.7,.03,hierro)
        for z0,z1 in ((.1,.55),(.55,1.1),(1.1,1.6)):
            for v in (-.36,.36):
                g.beam((u-.15,v,z0),(u+.15,v,z1),.018,.018,hierro)
                g.beam((u+.15,v,z0),(u-.15,v,z1),.018,.018,hierro)
    long = paso_*(n-1)+.9
    u0 = -.15
    for v in (-.42,.42):
        for z in (h-.26,h):
            g.box(u0+long/2,v,z,long,.05,.045,hierro)
        m = round(long/.27)
        for i in range(m):
            p, q = u0+long*i/m, u0+long*(i+1)/m
            g.beam((p,v,h-.26),(q,v,h),.022,.022,hierro)
            g.beam((p,v,h),(q,v,h-.26),.022,.022,hierro)
    g.box(u0+long/2,0.,h+.05,long+.1,1.,.06,'Tabla lejana')
    for v in (-.5,.5):
        g.box(u0+long/2-1.4,v,h+.27,long+2.9,.014,.014,hierro)
        for i in range(26):
            g.box(-3.4+(long+3.2)*i/25,v,h+.17,.014,.014,.2,hierro)
    for i in range(4):
        g.beam((.5+i*1.2,-.46,h-.1),(.5+i*1.2,-.95,h-.75),.1,.03,hierro)          # the chutes for the ore


# --- Life in the quarter ---------------------------------------------------------------------

def indalo(g, x, d, z, h, mat='Almagra'):
    """The little man with the rainbow from the caves of Los Vélez, painted for luck."""
    w = .085*h
    for a,b in (((0.,.34),(0.,.8)),((0.,.36),(-.2,.0)),((0.,.36),(.2,.0)),((-.3,.62),(.3,.62)),((-.2,.0),(-.27,.0)),((.2,.0),(.27,.0))):
        g.beam((x+a[0]*h,d,z+a[1]*h),(x+b[0]*h,d,z+b[1]*h),w,.02,mat)
    g.lump(x,d,z+.84*h,.075*h,.02,.075*h,mat,n=8)
    arc = [(x-.3*h*cos(pi*i/10),z+.62*h+.44*h*sin(pi*i/10)) for i in range(11)]
    for (a,b),(p,q) in zip(arc,arc[1:]):
        g.beam((a,d,b),(p,d,q),.75*w,.02,mat)


def plazuela(rng):
    """The small square at the foot of the caves: a fountain with the Indalo, a bar, two palms."""
    x, d, r = plazas[1]
    f = Frame('Plaza de las Cuevas')
    z = terreno(x,d)
    g = f.child(x-.55,d+.75,z,8.)
    g.box(0.,.06,.5,.95,.14,1.2,'Cal')
    g.box(0.,.06,1.12,1.05,.2,.06,'Moldura')
    indalo(g,0.,-.022,.32,.68)
    g.box(0.,-.2,.09,.95,.42,.26,'Cal')
    g.box(0.,-.2,.225,.8,.3,.02,'Alberca')
    g.light('Fuente del Indalo',(0.,-.412,.434),2.,.087,'ffe2a9',(0.,0.,.668))
    for a,b,tone in ((.75,-.1,'Azul'),(1.05,-.75,'Blanco'),(.25,-.8,'Azul')):
        sombrilla(f.child(x+a,d+b,terreno(x+a,d+b),rng.uniform(0.,90.)),.33,tone)
    palmera(f.child(x-1.25,d+.1,terreno(x-1.25,d+.1)),1.9,rng)
    palmera(f.child(x+1.3,d+.55,terreno(x+1.3,d+.55)),1.6,rng)
    x, d, r = plazas[0]
    for a,b,h in ((-.9,.5,1.9),(.8,-.3,1.7)):
        palmera(f.child(x+a,d+b,terreno(x+a,d+b)),h,rng)
    arbol(f.child(x-.1,d+.9,terreno(x,d+.9)),'Courtyard trees • placeta','Ficus',.95,.5,rng,6,.7)
    k = f.child(x-.2,d-.5,terreno(x-.2,d-.5),6.)
    for i in range(3):
        k.box(-.5+.5*i,0.,.2,.42,.3,.03,'Tabla')
        k.box(-.5+.5*i,0.,.1,.36,.24,.17,'Madera')
        for j in range(4):
            k.lump(-.62+.5*i+.08*j,rng.uniform(-.08,.08),.24,.04,.05,.035,rng.choice(('Rojo','Naranja','Amarillo','Verde')),n=5,bands=2)
        k.face([(-.72+.5*i,-.26,.52),(-.28+.5*i,-.26,.52),(-.28+.5*i,.2,.62),(-.72+.5*i,.2,.62)],('Blanco','Rojo','Azul')[i])
        for s in (-1,1):
            k.tube((-.5+.5*i+s*.2,-.2,0.),(-.5+.5*i+s*.2,-.2,.53),.01,'Hierro',n=4)


def vecinos(rng):
    """People in the streets and squares, parked cars, chairs at the doors."""
    spots = []
    for k in range(4,len(cuesta)-1,3):
        p = cuesta[k]
        if rng.random() < .62 and en_cuadro(p[0],p[1],terreno(*p[:2])):
            spots.append((*junto(p,rng.uniform(-.34,.34)),rng.choice((1,1,2,2,3))))
    for k in range(2,len(bajada)-2,5):
        spots.append((*junto(bajada[k],rng.uniform(-.25,.25)),rng.choice((1,2))))
    for x,d,r in plazas:
        spots += [(x+rng.uniform(-.7,.7)*r,d+rng.uniform(-.7,.3)*r,rng.choice((1,2,2,3))) for _ in range(6)]
    for k in range(8,len(ronda)-6,6):
        spots.append((*junto(ronda[k],rng.choice((-1.35,1.42))),rng.choice((1,1,2,2))))
    for u,v in ((-3.,-2.4),(-1.2,-1.9),(.6,-2.1),(-3.,.6),(2.6,-1.8),(-3.4,2.6),(1.4,-3.2),(-2.1,-3.1)):
        spots.append((*en_plaza(u,v),rng.choice((1,2,2,3))))
    gente('Vecinos',spots,rng)
    f = Frame('Coches • La Chanca')
    for k,s in ((9,.3),(22,-.3),(70,.3),(96,-.3),(104,.3)):
        if k < len(cuesta):
            x, d = junto(cuesta[k],s)
            coche(f.child(x,d,terreno(x,d),degrees(cuesta[k][2])+rng.choice((0.,180.))),.76,rng.choice(pinturas))


def plaza_catedral(rng):
    f = Frame('Plaza de la Catedral')
    for u,v,h in ((-3.7,-1.2,2.4),(-3.7,.6,2.5),(-3.75,2.5,2.4),(-3.8,4.4,2.3),(-2.4,-3.3,2.1),(3.,-2.9,2.),(4.6,-2.3,2.)):
        x, d = en_plaza(u,v)
        palmera(f.child(x,d,terreno(x,d)),h,rng)
    for u,v in ((-3.,-.3),(.3,-2.9),(3.8,-2.6)):
        x, d = en_plaza(u,v)
        farola(f.child(x,d,terreno(x,d),catedral_giro),1.15,True,3.4,2)


def monte_vivo(rng):
    """Agaves, prickly pears, thyme and loose blocks on the ledges."""
    f = Frame('Peñas y pitas')
    placed = []
    for _ in range(5200):
        x, d = rng.uniform(-18.,9.), rng.uniform(-17.,16.)
        i, j = int((x-oeste)/paso), int((d-sur)/paso)
        if len(placed) > 170 or desnudo[i,j] < .7 or roca[i,j] < .8:
            continue
        z = alturas_suelo
        if hypot(z[i+1,j]-z[i-1,j],z[i,j+1]-z[i,j-1])/(2*paso) > .75 or any(hypot(x-a,d-b) < .62 for a,b in placed):
            continue
        if any(hypot(x-a,d-b) < .75*w+.35 for a,b,_,w in cuevas) or altura(x,d) > -9. or not visto(x,d,terreno(x,d)+.2):
            continue
        placed.append((x,d))
        g, k = f.child(x,d,terreno(x,d)-.03,rng.uniform(0.,360.)), rng.random()
        if k < .3:
            pita(g,rng.uniform(.22,.34),rng,rng.random() < .3)
        elif k < .52:
            chumbera(g,rng.uniform(.26,.42),rng)
        elif k < .86:
            mata(g,rng.uniform(.13,.24),rng,3 if rng.random() < .15 else None)
        else:
            g.lump(0.,0.,.04,rng.uniform(.16,.34),rng.uniform(.14,.28),rng.uniform(.12,.22),'Risco',rng,n=6,bands=3)


def lona(f, a, b, c, panza, mat='Blanco', n=5):
    """A sail between tack, clew and head, filled by the wind."""
    grid = []
    for j in range(n+1):
        t = j/n
        p, q = ([u+(w-u)*t for u,w in zip(e,c)] for e in (a,b))
        grid.append([(p[0]+(q[0]-p[0])*k/4,p[1]+(q[1]-p[1])*k/4+panza*sin(pi*k/4)*(1.-t),p[2]+(q[2]-p[2])*k/4) for k in range(5)])
    for p,q in zip(grid[:-1],grid[1:-1]):
        for k in range(4):
            f.face([p[k],p[k+1],q[k+1],q[k]],mat)
    for k in range(4):
        f.face([grid[-2][k],grid[-2][k+1],c],mat)


def velero(f, l, tono, rng, viento=0.):
    """A yacht at its berth with the sail furled on the boom, or under sail with the wind on one side."""
    casco(f,l,.3*l,'Blanco',tono,.8,'Tabla')
    f.box(.02*l,0.,.085*l,.4*l,.17*l,.07*l,'Blanco')
    f.box(.03*l,0.,.095*l,.3*l,.176*l,.028*l,'Cristal')
    f.tube((.08*l,0.,.08*l),(.08*l,0.,1.25*l),.01*l,'Zinc',.006*l,n=4)
    if viento:
        lona(f,(.06*l,0.,.24*l),(-.38*l,.1*l*viento,.25*l),(.07*l,0.,1.2*l),.07*l*viento)
        lona(f,(.47*l,0.,.13*l),(.02*l,.14*l*viento,.2*l),(.1*l,0.,1.08*l),.07*l*viento)
        return
    f.tube((.08*l,0.,.24*l),(-.34*l,0.,.25*l),.024*l,tono,n=5)
    for a in (.48,-.47):
        f.tube((.08*l,0.,1.22*l),(a*l,0.,.08*l),.003*l,'Zinc',n=3)


def club_de_mar(rng):
    """Yachts on two pontoons in the lee of the breakwater."""
    f, g = Frame('Club de Mar • pantalanes'), Frame('Club de Mar • veleros')
    for d0,length in ((1.6,3.3),(7.4,2.9)):
        x0 = costa(d0)
        f.box(x0+length/2,d0,mar+.12,length,.42,.12,'Tabla')
        for i in range(int(length/.62)):
            for s in (-1,1):
                if rng.random() < .9:
                    velero(g.child(x0+.55+.62*i,d0+s*1.02,mar+.03,s*90.+rng.uniform(-3.,3.)),rng.uniform(1.25,1.65),rng.choice(('Añil','Azul','Verde','Almagra','Azul marino')),rng)
    velero(g.child(17.5,13.,mar+.03,98.),1.6,'Añil',rng)          # on its way out


def en_el_golfo(rng):
    """Sails off the harbour, and freighters waiting on the horizon."""
    f = Frame('Regata')
    for u,d,l,turn,viento,tono in ((8.95,82.,1.5,200.,1.,'Añil'),(12.6,66.,1.6,168.,-1.,'Rojo'),(13.7,71.,1.5,172.,-1.,'Añil'),(16.6,58.,1.6,195.,1.,'Azul'),(19.6,78.,1.5,20.,1.,'Rojo')):
        velero(f.child(u/lens.scale(d,nivel_mar(d)),d,nivel_mar(d)+.02,turn),l*town.size(d),tono,rng,viento)
    for u,d,l,kind,tone,turn in ((15.2,98.,3.9,'cargo','7a3b32',.12),(20.6,95.,4.6,'container','2f5f86',3.)):
        bd.put(bd.ship(l,kind,hull=tone),'Mercante • '+kind,u/lens.scale(d,nivel_mar(d)),d,nivel_mar(d)-.05,turn,haze=.36,flood=.2)


def gaviotas(rng):
    """Gulls gliding over the harbour, and others at rest on the breakwater."""
    f = Frame('Gaviotas')
    for x,d,z,l in ((14.6,-21.,4.4,.56),(16.,-19.4,5.2,.54),(17.6,-20.6,3.9,.56),(16.8,-4.,4.2,.5),(18.4,-2.2,5.,.5),(9.6,-13.,5.6,.5),(8.2,-14.2,6.3,.5)):
        g, banda = f.child(x,d,z,rng.uniform(130.,230.)), rng.uniform(-.12,.12)
        g.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Blanco',n=6,bands=3)
        g.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Blanco',n=5,bands=2)
        for s in (-1,1):
            g.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+banda*s)*l),(-.05*l,s*.3*l,(.12+banda*s)*l),(-.06*l,s*.62*l,(.04+2.*banda*s)*l)],[(0,1,3,2),(2,3,4)],'Zinc')
    for x,d in ((22.05,-6.3),(21.95,-4.9),(21.9,-4.2),(21.6,4.6),(21.5,5.1),(20.,15.4),(18.6,21.6)):
        g = f.child(x+.35,d,.62,rng.uniform(0.,360.))
        g.lump(0.,0.,.1,.12,.06,.06,'Blanco',n=6,bands=3)
        g.lump(.1,0.,.17,.04,.035,.035,'Blanco',n=5,bands=2)
        g.lump(-.03,0.,.125,.12,.065,.04,'Zinc',n=6,bands=2)


def foco(name, at, toward, watts, tone='ffc078'):
    """A floodlight that is switched on when the sun has gone."""
    data = lamp(name,xyz(*at),watts,.3,tone,xyz(*toward)).data
    for frame,phase in moments:
        key(data,'energy',watts*dict(night=1.12,dusk=1.,evening=.1,dawn=.4,day=0.)[phase],frame)


def focos():
    for (t,o,z),(a,b,c),w in (
            ((-3.6,-4.,8.3),(.7,-1.,8.7),34.),((-3.1,.8,8.5),(1.2,.6,8.7),32.),((-1.4,5.6,8.1),(1.5,2.4,8.5),36.),((4.4,6.4,7.9),(6.,2.7,8.4),38.),((2.6,-.8,9.2),(4.6,.2,10.4),20.),((5.4,2.,9.2),(5.,.3,10.4),20.),
            ((10.6,5.9,5.6),(11.4,2.5,6.),30.),((14.6,5.7,5.),(15.,2.4,5.6),30.),((18.6,5.4,4.2),(18.6,2.3,4.8),28.),((22.6,4.8,3.6),(23.6,1.2,4.2),24.)):
        x, d = loma(t,o)
        foco('Alcazaba • Foco',(x,d,max(z,terreno(x,d)+.5)),(*loma(a,b),c),w)
    x, d = cerro
    foco('San Cristóbal • Foco',(x-.6,d-3.4,6.3),(x-.5,d-.4,7.2),22.,'ffdfae')
    foco('Muralla de Jayrán • Foco',(-8.6,5.4,3.9),(-8.,8.4,3.6),26.)
    for (u,v,z),(a,b,h),w in (((-1.6,-3.2,1.2),(-1.6,.2,3.3),24.),((1.6,-3.2,1.1),(.9,0.,2.2),22.),((-4.,1.6,1.3),(-1.8,2.6,2.2),18.)):
        foco('Catedral • Foco',(*en_plaza(u,v),llano+z),(*en_plaza(a,b),llano+h),w,'ffc98c')
    foco('Cable Inglés • Foco',(6.4,44.6,nivel_mar(45.)+1.2),(6.8,48.4,nivel_mar(48.)+1.),20.)


# --- Ground, sea and far shores --------------------------------------------------------------

def suelo():
    """Paving and trodden earth between the houses."""
    def spaced(*spans):
        return [a+(b-a)*k/n for a,b,step in spans for n in (max(1,round((b-a)/step)),) for k in range(n)]+[spans[-1][1]]
    # Overlap the distant waterfront past the top of the approach road.
    # At full tilt the ground used to stop just short of the next mesh.
    rows, cols = spaced((-94.,-20.,.9),(-20.,18.,.5),(18.,25.,.7),(25.,28.6,.6)), spaced((0.,.4,.02),(.4,.9,.009),(.9,1.,.02))
    index, vs, fs = {}, [], []
    for i,k in enumerate(cols):
        for j,d in enumerate(rows):
            x = -44.+(costa(d)+44.)*k
            a, b = min(460,max(0,int((x-oeste)/paso))), min(630,int((d-sur)/paso))
            if alturas_suelo[a,b]-tierra[a,b] < 1.8:
                via = .14*(abs(x-float(np.interp(d,ronda_d,ronda_x))) < 1.5)
                index[i,j] = len(vs)
                vs.append(xyz(x,d,float(tierra[a,b])-(.12+.06*max(0.,d-25.) if d > 23.5 else via)))
    for (i,j),k in index.items():
        q = index.get((i+1,j)),index.get((i+1,j+1)),index.get((i,j+1))
        if None not in q:
            fs.append((k,*q))
    mesh('Road bed',vs,fs,'Losa',True)
    # The reserve around San Pedro cuts through two city blocks. A narrow
    # paved lane keeps the sea from appearing between them at full tilt.
    ground_patch(bd._matter('c4ad94',town.haze,town.sky,shade=.8,grain=.8),
                 (-3.,1.5), (37.,58.), lambda x,d: town.base(d), cells=(6,21), below=.16)


def riscos():
    """The ridge and San Cristóbal: ochre beds, dark in the clefts, with sand on the ledges."""
    tree = surface('Risco','c79a68',.95).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    def noise(scale, detail):
        size, node = add('ShaderNodeVectorMath'), add('ShaderNodeTexNoise')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],node.inputs['Vector'])
        node.inputs['Scale'].default_value, node.inputs['Detail'].default_value = 1., detail
        return node.outputs['Fac']
    def ramp(source, *stops):
        node = add('ShaderNodeValToRGB')
        link(source,node.inputs[0])
        for t,tone in stops[1:-1]:
            node.color_ramp.elements.new(t).color = color(tone)
        for e,(t,tone) in zip((node.color_ramp.elements[0],node.color_ramp.elements[-1]),(stops[0],stops[-1])):
            e.position, e.color = t, color(tone)
        return node.outputs[0]
    def blend(kind, share, a, b):
        node = add('ShaderNodeMixRGB')
        node.blend_type = kind
        for socket,v in zip(node.inputs,(share,a,b)):
            if isinstance(v,float):
                socket.default_value = v
            elif isinstance(v,str):
                socket.default_value = color(v)
            else:
                link(v,socket)
        return node.outputs[0]
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    beds, grain = noise((.5,.5,4.6),4.), noise((2.6,2.6,3.2),5.)
    stone = ramp(beds,(.34,'836850'),(.45,'ad8c66'),(.53,'cdb189'),(.6,'9b7d5f'),(.7,'bd9e78'))
    stone = blend('MULTIPLY',.55,stone,ramp(grain,(.3,'a08f80'),(.62,'fffaf2')))
    # Level places catch dust and thyme.
    split, flat = add('ShaderNodeSeparateXYZ'), add('ShaderNodeMapRange')
    link(add('ShaderNodeNewGeometry').outputs['Normal'],split.inputs[0])
    link(split.outputs[2],flat.inputs[0])
    flat.inputs['From Min'].default_value, flat.inputs['From Max'].default_value = .6, 1.
    dust = ramp(noise((1.3,1.3,1.3),4.),(.36,'8c8a55'),(.46,'b39d66'),(.56,'d5b988'),(.7,'e0c698'))
    out = blend('MIX',flat.outputs[0],stone,dust)
    out = blend('MIX',field('Recinto'),out,ramp(noise((1.6,1.6,1.6),3.),(.35,'c3a578'),(.65,'dcc59c')))
    out = blend('MULTIPLY',1.,out,ramp(field('Grieta'),(.3,'ffffff'),(.52,'f3e9de'),(.85,'6d5546')))
    link(out,bs.inputs['Base Color'])
    bump = add('ShaderNodeBump')
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .06, .7
    link(blend('MULTIPLY',1.,grain,beds),bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    # A finer grid than the terrain's, broken up a little more. Without the sway it would show as columns.
    fino = .14
    x, d = np.arange(-23.,12.,fino), np.arange(-21.,25.9,fino)
    X, D = np.meshgrid(x,d,indexing='ij')
    i, j = np.clip(((X-oeste)/paso).astype(int),0,459), np.clip(((D-sur)/paso).astype(int),0,629)
    U, V = (X-_x[i])/paso, (D-_d[j])/paso
    def sample(a):
        return (1.-U)*(1.-V)*a[i,j]+U*(1.-V)*a[i+1,j]+(1.-U)*V*a[i,j+1]+U*V*a[i+1,j+1]
    rock, bare, crack = sample(roca), sample(desnudo), sample(grieta)
    Z = sample(alturas_suelo)-.35*(1.-rock)+.075*rock*bare*bd._fractal(4.3*X,4.3*D,33,2)
    sway = np.random.default_rng(3).uniform(-.36,.36,(2,*X.shape))*fino*bare
    keep = rock > .02
    keep[1:] |= keep[:-1]
    keep[:-1] |= keep[1:]
    keep[:,1:] |= keep[:,:-1]
    keep[:,:-1] |= keep[:,1:]
    index = np.cumsum(keep.ravel()).reshape(keep.shape)-1
    vs = [xyz(*p) for p in np.stack((X+sway[0],D+sway[1],Z),2)[keep].tolist()]
    whole = keep[:-1,:-1] & keep[1:,:-1] & keep[1:,1:] & keep[:-1,1:]
    fs = np.stack((index[:-1,:-1],index[1:,:-1],index[1:,1:],index[:-1,1:]),2)[whole].tolist()
    ob = mesh('Castle hill',vs,fs,'Risco',False)
    for label,values in (('Recinto',1.-bare),('Grieta',crack)):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values[keep].astype(np.float32))


def agua():
    """The harbour and the gulf. The sheet falls towards the horizon but mirrors the sky as level water does."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('0c4a70'), color('1f7ca4')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Caída'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    mix = add('ShaderNodeMixRGB')
    link(field('Viento'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('74b1c9')
    link(mix.outputs[0],bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Poniente'),path.inputs[1])
    link(field('Levante'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.6,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    link(product(path.outputs[0],grain((2.4,2.4,1.),.5,.67)),bs.inputs['Emission Strength'])
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(product(field('Espuma'),grain((5.2,5.2,1.),.2,.6)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    rows = np.concatenate((np.linspace(-94.,24.,150),24.+80.*np.linspace(0.,1.,81)[1:]**1.1))
    left = np.interp(rows,*zip(*orilla))-.6
    right = np.array([lens.reach(d)+3. for d in rows])
    t = np.linspace(0.,1.,121)[:,None]
    X = left+(right-left)*(.4*t+.6*t**1.6)
    D = np.broadcast_to(rows,X.shape)
    away = np.clip((D-10.)/50.,0.,1.)
    calm = 1.-.7*away
    Z = calm*(.011*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = np.zeros(X.shape)
    for x,d,turn,l,power in estelas:
        a = radians(turn)
        s, v = (X-x)*cos(a)+(D-d)*sin(a), (D-d)*cos(a)-(X-x)*sin(a)
        rear = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(rear+.3*l))/(.12+.03*rear))**2)*np.exp(-rear/(1.5*l))*(s < .42*l)
        foam = np.maximum(foam,power*np.maximum(.8*arms,np.exp(-(v/(.06+.1*l+.1*rear))**2)*np.exp(-rear/(2.4*l))*(s < -.36*l)))
    scale = np.array([lens.scale(d,nivel_mar(d)) for d in rows])
    fields = dict(Espuma=foam,
                  Viento=np.clip((.07+.42*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.12*away,0.,.6),
                  **{label: np.exp(-((X*scale-at)/(.7+.02*np.maximum(0.,50.-D)))**2)*np.interp(D,(-10.,14.,34.),(0.,.5,1.)) for label,at in (('Poniente',sunset),('Levante',sunrise))})
    level = np.array([nivel_mar(d) for d in rows])
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()]
    i, j = np.meshgrid(np.arange(X.shape[0]-1),np.arange(n-1),indexing='ij')
    k = (i*n+j).ravel()
    ob = mesh('Golfo de Almería',points,np.stack((k,k+n,k+n+1,k+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    slope = np.array([(nivel_mar(d+.2)-nivel_mar(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    ob.data.attributes.new('Caída','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


estelas = ((17.5,13.,98.,2.3,.9),(10.6,54.,24.,3.,.8))        # wakes as x, d, heading, length and strength


def campo(x):
    """Where the town ends and the greenhouses begin."""
    return 34.5+1.3*max(0.,x+19.)


def invernaderos(land, plana):
    """The silver sea of plastic: low greenhouses with many ridges, block by block across the plain."""
    rng = Random(77)
    batch = city_parts()
    lonas = [bd._matter(tone,land.haze,land.sky,shade=.9,bump=0.).name for tone in ('f3f7f7','dfe9ee','ecefe9','cfdde4')]
    d = 33.
    while d < 128.:
        k = land.size(d)*(.95 if d < 104. else .8)
        l, x = rng.uniform(1.9,2.7)*k, -lens.reach(d)-2.
        while x < costa(min(104.,d))-2.:
            w = rng.uniform(3.2,6.5)*k
            if plana(x+w/2,d) and plana(x,d+l/2) and rng.random() < .78:
                mat, across, n = rng.choice(lonas), rng.random() < .5, 0
                span = .62*k
                n = max(2,round((w if across else l)/span))
                for i in range(n):
                    a, b = i/n, (i+1)/n
                    for p,q,y,z in ((a,(a+b)/2,0.,.13*k),((a+b)/2,b,.13*k,0.)):
                        quad = ((x+w*p,d,y),(x+w*q,d,z),(x+w*q,d+l,z),(x+w*p,d+l,y)) if across else ((x,d+l*p,y),(x+w,d+l*p,y),(x+w,d+l*q,z),(x,d+l*q,z))
                        batch.face([(u,v,land.base(v)+.2*k+h) for u,v,h in quad],mat)
                batch.face([(x,d,land.base(d)),(x+w,d,land.base(d)),(x+w,d,land.base(d)+.2*k),(x,d,land.base(d)+.2*k)],mat)
            x += w+rng.choice((.22,.22,.22,.9))*k
        d += l+rng.choice((.25,.25,.25,.8))*k
    batch.draw('Valley • Invernaderos',0.,0.,0.,0.).visible_shadow = False


def horizonte():
    """The gulf and the plain of greenhouses, bare Sierra Alhamilla and the volcanoes of Cabo de Gata."""
    bd.water('Golfo',near=103.,far=150.,level=nivel_mar(103.)-.25,top=skyline+.0004,left=-3.,glitter=1.)
    bd.mountains('Sierra Alhamilla',[(-31.,1.1),(-24.,1.7),(-20.5,2.3),(-17.4,2.05),(-14.6,2.55),(-12.4,2.1),(-10.4,1.4),(-8.8,.85),(-7.2,.62),(-5.2,.7),(-3.4,.42),(-1.,.3),(2.,.15),(4.,-.9),(6.,-2.),(31.,-2.)],196.,skyline,
                 haze=.5,sky=.12,rugged=.8,rock=('a08478','7f6a6c'),cover=('8d8168','9a8c6e'),treeline=.12,seed=5)
    cabo = bd.mountains('Cabo de Gata',[(-31.,-2.),(-6.,-2.),(-3.,-.5),(-1.2,.4),(-.2,.95),(.7,.5),(1.6,.75),(2.4,1.3),(3.2,.6),(4.,.9),(4.7,.42),(5.5,.52),(6.2,.1),(6.8,-1.),(8.,-2.),(31.,-2.)],176.,skyline,
                 haze=.58,sky=.16,rugged=.7,rock=('8f7672','75626a'),cover=('85795f','8f8468'),treeline=.1,seed=8,skirt=0.)
    x, d, z = cabo.crest(5.75)
    bd.put(bd.lighthouse(1.05,bands=None),'Faro de Cabo de Gata',x,d,z-.05,haze=.3,paint=True)
    plana = lambda x,d: x < costa(min(104.,d))-2. and d > campo(x)-1.5
    land = bd.plain('Campo de Níjar',7,near=32.,far=150.,level=town.base(32.)-.1,top=skyline-.001,haze=(.2,.58),crops=('b79c6c','a88e60','c3ab7c','8f9660','7f8d58'),woods=0.,villages=0.,leafy=.12,where=plana)
    invernaderos(land,plana)


def lugar(u, d):
    """The spot at depth d that appears u metres from the middle of the frame."""
    return u/lens.scale(d,town.base(d)), d


def monumentos():
    """What rises above the flat roofs: Santiago, San Sebastián, San Pedro, the railway station, El Zapillo at its beach and the stadium."""
    crema = dict(wall='efdcb6',trim='fbf0d8',roof='b9694a',clock=False)
    for name,(x,d),turn,parts in (
            ('Santiago',lugar(-9.1,32.),.75,bd.church(4.2,1,cap='b9694a',head='pyramid',slim=1.05,**{**crema,'wall':'e2bd85'})),
            ('San Sebastián',lugar(-15.3,32.),.6,bd.church(3.7,1,cap='4f7f9e',head='dome',crossing='dome',slim=.95,**crema)),
            ('San Pedro',lugar(-.55,46.),.35,bd.church(3.1,2,cap='4f7f9e',head='dome',crossing='dome',slim=.95,**crema)),
            ('Estación',lugar(2.6,44.),.5,bd.hall(2.5,1.7,1.3,wall='c88a64',roof='8fa0a6',trim='f3e6cb')),
            ('Estadio de los Juegos Mediterráneos',lugar(-18.6,36.),.3,bd.stadium(4.8,3.9,1.15,tone='f1ece1',roof='fbf8f0',masts=4))):
        town.put(parts,x,d,turn,name=name,flood=.3)
    for u,d in ((2.9,40.8),(-18.,31.6)):                                      # open ground in front of the station and the stadium
        town.reserve(*lugar(u,d),4.,3.,.3)
    for u,d,h,w,l,tone in ((1.35,51.5,1.8,.7,.4,'f3ead8'),(.8,54.,2.2,.6,.4,'ead7bb'),(.25,56.5,1.9,.6,.4,'f6f1e4'),(-1.6,60.,1.6,.7,.4,'e6cdb4')):
        town.put(bd.skyscraper(h,w,l,style='slab',tone=tone,storey=.2,pitch=.17,podium=False),*lugar(u,d),.3,name='El Zapillo')


def paseo(rng):
    """The promenade and the beach of El Zapillo between the town and the sea, with a row of palms."""
    muro, arena = bd._matter('cbb79a',town.haze,town.sky).name, bd._matter('e8d3a4',town.haze,town.sky).name
    f = Frame('Shore')
    ds = [24.6+.9*i for i in range(89)]
    for a,b in zip(ds,ds[1:]):
        rows = []
        for d in (a,b):
            x, z, k = costa(d), town.base(d), town.size(d)
            sand = min(1.,max(0.,(d-49.)/3.))
            rows.append([(x-2.4*k,d,z+.02),(x-.7*k*sand,d,z+.02),(x+.05+1.1*k*sand,d,nivel_mar(d)-.06-.5*(1.-sand)*k)])
        f.face([rows[0][0],rows[0][1],rows[1][1],rows[1][0]],muro)
        f.face([rows[0][1],rows[0][2],rows[1][2],rows[1][1]],arena if a > 49. else muro)
    g, d = Frame('Palmeras • Paseo'), 26.
    while d < 62.:
        k = town.size(d)
        palmera(g.child(costa(d)-1.05*k,d,town.base(d)),rng.uniform(1.1,1.4)*k,rng,False)
        d += 2.3*k


def ciudad():
    """Flat roofs between the cathedral and the beaches, with towers and domes."""
    monumentos()
    town.fill(('old','quarter','quarter','quarter','villas'),roof='flat',old='flat',walls=('f6f1e6','efe4cf','f3e6cc','e6cfa6','f7f4ec','e9bfa0','dcd3c4'),
              roofs=('c9b59c','bd8d6d','d8cdbb','b7a898'),trees=('4d6638','5f7d42','3c5736'),leafy=.3,parks=0.,squares=.05,lit=.3,lamps=7,
              paving='b9ab97',where=lambda x,d: x < costa(d)-2.2*town.size(d) and d < campo(x) and not (d < 25.5 and x > -2.),fit=True,apron=0.)
    town.stats()


rng = Random(1955)
group('09  •  Alcazaba')
suelo()
riscos()
agua()
alcazaba()
recintos(rng)
rampa()
jairan()
group('10  •  Catedral y puerto pesquero')
catedral()
puerto_pesquero(rng)
group('11  •  La Chanca')
barrio(rng)
cuevas_habitadas(rng)
plazuela(rng)
plaza_catedral(rng)
calzada(rng)
parque(rng)
vecinos(rng)
monte_vivo(rng)
group('12  •  Golfo')
orillas()
dique(rng)
club_de_mar(rng)
puerto_mercante()
cable_ingles()
en_el_golfo(rng)
gaviotas(rng)
focos()
group('13  •  Ciudad y campo')
paseo(rng)
ciudad()
horizonte()
for name in ('Mineral','Tabla lejana','Arenisca lejana','Blanco','Añil','Rojo','Almagra','Moldura','Verde','Naranja','Cristal','Hormigón','Losa clara','Zinc','Corteza',*ventanas[3:],*('Palma %d'%i for i in range(7))):
    bd._fade(material(name),(town.near,0.,town.far,town.haze[3]),town.sky)
finish()
