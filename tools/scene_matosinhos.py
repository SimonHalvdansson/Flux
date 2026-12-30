"""Matosinhos. The Anémona, Janet Echelman's net over the roundabout at the south end of the beach, seen along the beach towards the north-west (bearing 322 degrees).

A steel ring of 42 metres hangs from three leaning masts, painted like the chimneys and lighthouses of this coast. It slopes to the ocean, from 27 down to
13.5 metres above the ground: the low mast stands on the left by the sea wall, a little towards us, so that the throat of the net shows. The Atlantic lies on the
left, the town on the right.
Between them the beach runs away at the bearing of the view, up to the south breakwater of Leixões with its old steam crane, the white cruise terminal and a
ship. Behind the harbour follow the container cranes, the raised leaves of the road bridge, Leça with its lighthouse, the tea house on the rocks and the
tanks of the old refinery. The evening sun stands on the left over the sea.
Moved: the cruise terminal, out on the breakwater left of the beach, still stands some 12 degrees nearer the middle than it does seen from here, the lighthouse 3, and the refinery, the church and the
cranes of the south quay were drawn in from the right. South of the roundabout the beach goes on in the same line. In truth it turns away to the left there.
Not measured but drawn by eye: the places of the three masts, the cables, the shape of the net, the colours of the cranes and the houses.
Made up: the little square with its kiosk, the bed of flowers, the grill on the promenade and the turn of the bridge, which shows both leaves.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

rumo = 322.                                       # bearing of the view
pitch, target = 25., 3.9
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
offing, skyline, solo = 96., .402, .6             # solo: how high the town stands above the sea
mar = lens.recede(12.,-solo,offing,skyline)       # the sea falls away behind the roundabout, so that its horizon climbs the frame


def vira(bearing):
    """The turn of a frame whose façade looks towards a compass bearing."""
    return 180.-bearing+rumo


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','f7f4ec','dfd9cc'), ('Cal velha','ebe3d3','cbc0aa'), ('Creme','efdcb8','cfb58a'), ('Areado','e2c79c','bf9f70'), ('Rosa velho','dfae98','bb8370'), ('Verde água','b9d3c4','8fb0a0'), ('Azul pálido','b6cbd8','8fa9ba'), ('Amarelo torrado','e3b65c','bd8c3c'),
        ('Tijolo','b5684a','8d4a33'), ('Tijolo claro','cd9270','a86d50'), ('Azulejo azul','5f8fb4','3d6890'), ('Azulejo verde','5d9a86','3c7463'), ('Betão','c6c2b8','9b968b'), ('Betão claro','dcd8ce','b9b4a8'),
        ('Granito','cfc8ba','a39b8c'), ('Granito escuro','a19a8e','78716a'), ('Lajedo','ded5c3','bbb09c'), ('Calçada','e6dfd0','c6bca8'), ('Asfalto','5f6066','47474d'), ('Passeio','cfc8bb','aaa294'), ('Ciclovia','b2604a','8f4a3a'), ('Terra batida','d3b183','aa8659'),
        ('Terraço','b9ada0','918679'), ('Telhado','bf7050','944e36'), ('Relvado','86ab4f','5f8638'), ('Madeira','a87a52','6f4c31'), ('Casca','75593f','4a3829'), ('Rocha','9a8c78','655a4c'), ('Rocha clara','bdae94','8a7b66'), ('Rocha molhada','5d5348','38302a'),
        ('Enrocamento','c4bba9','8c8373'), ('Enrocamento claro','ddd6c6','aaa191'), ('Enrocamento molhado','7a7164','4c453d'), ('Muro do molhe','d9d0be','b0a693'), ('Pavimento do cais','b7b0a3','8f887c'), ('Pastilha branca','fbfaf5','e6e6e4')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Branco','fbf8f1'), ('Encarnado','cf2d27'), ('Azul','2467ab'), ('Azul claro','67add4'), ('Azul escuro','1f3557'), ('Verde','2b7d54'), ('Amarelo','f5c33a'), ('Laranja','ee7628'),
        ('Rosa forte','de688d'), ('Lilás','9c8dc6'), ('Turquesa','37b1ad'), ('Lima','a9cf46'), ('Cinza','b8b7b1'), ('Cinza escuro','575c63'), ('Preto','25272b'), ('Pele','dba078'), ('Pele morena','ae7450'), ('Pele clara','edbb98'), ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'),
        ('Borracha','2a2a2e'), ('Obra viva','8f3b2e'), ('Porta','6a4530'), ('Sombra','3b352f'), ('Bronze','4b4138'), ('Ferro velho','5a4238')):
    surface(name,tone,.6)
surface('Mastro branco','fbf7ef',.42)
surface('Mastro encarnado','d3271f',.4)
surface('Rede branca','fdf8ef',.62)
surface('Rede encarnada','d8231d',.6)
surface('Cabo','4a4e55',.5,.3)
surface('Ferro','2e3336',.42,.4)
surface('Inox','c8cdce',.28,.6)
surface('Vidro escuro','2b3a48',.16,.35)
surface('Vidro do terminal','31444f',.14,.35)
surface('Guarda de vidro','a9c6cc',.16,.2)
surface('Pano','f8f3e6',.7)
surface('Lago','4c7f86',.08,.1)
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz de popa','ffe7b2',.32,glow=7.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=6.)
for name,tone,shade in (('Telha','c06f4b','974c32'),('Telha clara','d08d63','aa6a49')):
    city_pantiles(name,tone,shade,rib=.13,course=.12)

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
bs = surface('Lente do farol','f4e6c4',.18,.1,('c9b98f',(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('fff0c4')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',dict(dawn=2.4,day=.15,evening=2.,dusk=6.,night=8.)[phase],frame)

for family,tones in (
        ('Mato',('3b4a2c','4c5f31','647638','7d8b42','959a48','b4a556','cdb968')),
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Metrosídero',('2c4636','3a5a40','4c704a','628556','7c9a64','96ac74','b2bf88'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def glow(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def spline(points, n=12):
    """A smooth line through points of any dimension, n steps between two of them."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(n):
            t = j/n
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(points[0]))))
    return fine+[tuple(points[-1])]


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = spline(points)
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def inside(X, D, loop):
    """Whether points lie in an outline."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    hit = np.zeros(X.shape,bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if b != e:
            hit ^= ((b > D) != (e > D)) & (X < a+(c-a)*(D-b)/(e-b))
    return hit


def to_line(X, D, line):
    """Distance from a polyline, and on which side of it: positive to its right."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    best, side = np.full(X.shape,1e9), np.zeros(X.shape)
    for p,q in zip(line,line[1:]):
        (a,b), (c,e) = p[:2], q[:2]
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        r = np.hypot(X-a-t*u,D-b-t*v)
        side = np.where(r < best,(X-a)*v-(D-b)*u,side)
        best = np.minimum(best,r)
    return best, side


def longe(x, d, line):
    """Metres from a line, for one point."""
    return float(to_line(np.array([x]),np.array([d]),line)[0][0])


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def ribbon(f, line, r0, r1, z, mat):
    """A strip between two offsets to the right of a sampled line, z above the ground or at the height z(x, d) gives."""
    for a,b in zip(line,line[1:]):
        quad = [beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0)]
        f.face([(x,d,z(x,d) if callable(z) else chao(x,d)+z) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def lancil(f, line, r, z0, z1, mat='Lajedo'):
    """The upright edge of a walk along a sampled line, seen from both sides."""
    for a,b in zip(line,line[1:]):
        p, q = beside(a,r), beside(b,r)
        face = [(*p,chao(*p)+z0),(*q,chao(*q)+z0),(*q,chao(*q)+z1),(*p,chao(*p)+z1)]
        f.face(face,mat)
        f.face(face[::-1],mat)


def corda(f, a, b, r, mat):
    """A rope between two points: three sides, no ends."""
    p, q = f.p(*a), f.p(*b)
    way = (q-p).normalized()
    u = way.cross(f.z if abs(way.dot(f.z)) < .8 else f.d).normalized()
    v = way.cross(u)
    ring = [r*(cos(t)*u+sin(t)*v) for t in (pi/2,pi/2+2*pi/3,pi/2+4*pi/3)]
    f.parts.add([e+o for e in (p,q) for o in ring],[(i,(i+1)%3,3+(i+1)%3,3+i) for i in range(3)],mat)


# --- The lie of the land ------------------------------------------------------------------------

praca = 1.4,-2.4                                    # the middle of the roundabout
costa = [(-1.9,-66.),(-2.7,-50.),(-3.6,-41.),(-4.6,-32.),(-5.7,-24.),(-6.9,-16.),(-8.,-8.),(-8.7,-1.),(-9.,6.),(-8.9,12.),(-8.3,18.),(-7.1,24.),(-5.7,29.),(-4.8,32.4)]      # the waterline, from near to far
muro = curve([(6.6,-66.),(5.2,-50.),(4.2,-41.),(3.1,-32.),(1.9,-24.),(.7,-17.),(-1.3,-12.3),(-4.3,-8.8),(-5.9,-4.8),(-6.15,-.7),(-5.2,3.4),(-2.6,7.),(.4,9.9),(2.4,13.4),(3.4,19.),(4.2,25.),(4.9,30.6)],.35)                      # the sea wall
via = curve([(10.2,-66.),(8.7,-50.),(7.7,-41.),(6.6,-32.),(5.4,-24.),(4.1,-16.),(2.6,-8.4)],.4)                                      # the road along the sea from Porto
avenida = curve([(3.1,2.6),(4.6,7.4),(5.6,13.),(6.4,19.),(7.1,25.),(7.7,31.4)],.4)                                                    # the avenue on the seafront
circunvalacao = curve([(6.8,-3.6),(10.5,-5.9),(15.,-8.7),(20.,-11.6),(26.,-14.9),(36.,-20.4)],.4)                                 # the ring road, the border of Porto
molhe = curve([(8.4,30.7),(3.,31.9),(-3.,33.2),(-9.,35.),(-14.5,37.6),(-19.5,41.2),(-23.,45.)],.35)                                  # the south breakwater, from its root to its head
vila = [p[:2] for p in curve(costa,.25)]+[(-1.,33.4),(6.8,33.2),(7.1,39.3),(52.,40.3),(52.,-66.)]                                      # the land south of the harbour
leca = [(-.5,47.6),(1.4,46.5),(4.6,45.2),(7.4,44.),(52.,44.7),(52.,104.),(9.,104.),(5.4,91.),(2.8,80.),(1.,72.),(-.2,66.),(-1.1,61.),(-1.4,55.),(-1.2,51.)]                              # and north of it


def offshore(X, D):
    """How far points lie out at sea, negative on land, and how far along the shore."""
    off, run = np.empty(X.size), np.empty(X.size)
    loops = [np.array(loop) for loop in (vila,leca)]
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        best = np.full(len(x),1e9)
        for m,loop in enumerate(loops):
            (px,pd), (qx,qd) = loop.T, np.roll(loop,-1,axis=0).T
            u, v = qx-px, qd-pd
            t = np.clip(((x-px)*u+(d-pd)*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
            r = np.hypot(x-px-t*u,d-pd-t*v)
            i = np.argmin(r,axis=1)
            near = r[np.arange(len(x)),i]
            level = np.where(np.abs(v) < 1e-9,1e-9,v)
            within = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+u*(d-pd)/level),axis=1)%2
            near = np.where(within,-near,near)
            if m == 0:
                run[k:k+5000] = .25*(i+t[np.arange(len(x)),i])
            best = np.minimum(best,near)
        off[k:k+5000] = best
    return off.reshape(X.shape), run.reshape(X.shape)


_ds = np.arange(-90.,140.,.5)
_sea = np.array([mar(d) for d in _ds])


def swell_line(D):
    return np.interp(D,_ds,_sea)


def areia(off):
    """Height of the sand above the sea by the distance from the waterline."""
    return np.where(off < 0.,.5*(1.-np.exp(np.minimum(0.,off)/4.6)),-.08*off)


def relvas(X, D):
    """The city park: 1 on its lawns between the sea road and the ring road, 0 elsewhere."""
    a, side = to_line(X,D,via)
    b, cross = to_line(X,D,circunvalacao)
    return ease(((np.where(side > 0.,a,-a)-1.5)/.8))*ease((np.where(cross > 0.,b,-b)-1.4)/.8)*(D < -3.)


montes = (14.5,-27.,1.1,5.), (21.5,-24.,1.3,4.6), (11.8,-39.,.9,4.4), (19.5,-38.,1.2,5.4), (26.,-31.,1.5,6.)          # the mounds in the park as (x, d, height, radius)
lago = 15.2,-18.3,3.1,1.5,-24.                                                                                  # and its lake as (x, d, half length, half width, turn)


def lagoa(X, D):
    """Distance from the shore of the lake, negative on the water."""
    a, b, l, w, turn = lago
    t = radians(turn)
    u, v = (X-a)*cos(t)+(D-b)*sin(t), (D-b)*cos(t)-(X-a)*sin(t)
    q = np.hypot(u/l,v/(w*(1.+.3*np.sin(1.1*u+.6))))
    return (q-1.)*w


def relevo(X, D, off):
    """Height of the ground: level streets, mounds in the park, the low rocky land of Leça."""
    sea, inland = swell_line(D), -off
    high = np.full(np.shape(X),solo)
    hills = sum(h*np.exp(-((X-a)**2+(D-b)**2)/r/r) for a,b,h,r in montes)
    park = relvas(X,D)
    high = high+park*(hills*ease((lagoa(X,D)-.2)/2.4)-.3*ease((.25-lagoa(X,D))/.4))
    north = ease((D-43.)/.8)
    high = high*(1.-north)+north*(.42+.75*ease((inland-.4)/5.)+.12*bd._fractal(.5*X,.5*D,5,3))
    walk, side = to_line(X,D,muro)
    high = np.where((side < 0.)&(D < 33.),np.minimum(high,areia(off)-.25),high)
    return sea+np.where(off > 0.,-.35-.4*off,high)


grid, west, south = .25, -11., -66.
_x, _d = np.meshgrid(np.arange(west,48.,grid),np.arange(south,76.,grid),indexing='ij')
_off = offshore(_x,_d)[0]
altura, afora = relevo(_x,_d,_off).tolist(), _off.tolist()


def raster(field, x, d):
    u, v = min(len(field)-1.001,max(0.,(x-west)/grid)), min(len(field[0])-1.001,max(0.,(d-south)/grid))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])


def chao(x, d):
    """The ground under a point."""
    return raster(altura,x,d)


def fundo(x, d):
    """Metres from the shore, positive on land."""
    return -raster(afora,x,d)


def na_areia(x, d):
    """The sand of the beach under a point, and the distance from the waterline."""
    off = -fundo(x,d)
    return mar(d)+float(areia(np.array(off)))+.03*float(bd._fractal(np.array([.5*x]),np.array([.5*d]),71,3)[0]*ease((-off-1.)/2.)), off


def across(line, d):
    """Where a line crosses a depth."""
    for p,q in zip(line,line[1:]):
        if p[1] <= d <= q[1]:
            return p[0]+(q[0]-p[0])*(d-p[1])/max(1e-6,q[1]-p[1])
    return line[0][0] if d < line[0][1] else line[-1][0]


beira = curve(costa,.25)                            # the waterline, sampled


def visto(x, d, z=0., margin=.8):
    """Whether a spot lies in the full frame, with a little to spare."""
    u, v = lens.see(x,d,z)
    return abs(u) < 22.8+margin and v < 1.02


def frente(f):
    """Whether the façade of a frame can be seen."""
    p, n = f.origin, -f.d
    x, d = C*p.x-S*p.y, S*p.x+C*p.y
    a, b = C*n.x-S*n.y, S*n.x+C*n.y
    return a*(lens.x-x)+b*(lens.d-d) > 0.


def plano(p):
    """World to plan."""
    return C*p.x-S*p.y, S*p.x+C*p.y


# --- Ground, sand and water ------------------------------------------------------------------------

def shaded(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def lands():
    """The ground of the town, the park and Leça, with what covers it painted on."""
    tree = surface('Chão','8fae58',.9,texture=('688c40',(1.2,1.2,1.2),.02)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Prado',(.8,.8,.8),'a9ac5e','c6bd72'), ('Lajes',(1.7,1.7,1.7),'c9bfab','e2d9c7'), ('Piso',(1.6,1.6,1.6),'55565b','6c6c70'), ('Trilho',(2.,2.,2.),'c8a878','e2c898'), ('Costeira',(2.2,2.2,2.2),'877a5e','a9a36a'), ('Margem',(4.,4.,7.),'574c40','8c7d68')):
        out = shaded(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])
    for name,xs,ds in (('town',spaced((-7.,9.,.26),(9.,46.,.62)),spaced((-64.,-34.,.8),(-34.,12.,.3),(12.,39.6,.46))), ('north',spaced((-2.4,8.,.3),(8.,46.,.8)),spaced((43.4,71.5,.36)))):
        X, D = np.meshgrid(xs,ds,indexing='ij')
        off = offshore(X,D)[0]
        Z = relevo(X,D,off)
        walk, side = to_line(X,D,muro)
        n = len(ds)
        use = np.zeros((len(xs)-1,n-1),bool)
        shown = (off < .5)&((side > 0.)|(walk < .3)|(D > 40.))
        for i,j in ((0,0),(1,0),(1,1),(0,1)):
            use |= shown[i:len(xs)-1+i,j:n-1+j]
        mx, md = .5*(xs[1:]+xs[:-1])[:,None], .5*(ds[1:]+ds[:-1])
        use &= np.abs(mx) < np.array([lens.reach(d) for d in md])+4.
        use &= lagoa(mx,md[None,:]) > -.5
        i, j = np.nonzero(use)
        faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
        used, back = np.unique(faces,return_inverse=True)
        ob = mesh('Headland',[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),'Chão',True)
        park = relvas(X,D)
        wild = .5*bd._fractal(.7*X,.7*D,32,3)
        built = (D < 41.)*(1.-park)
        r = np.hypot(X-praca[0],D-praca[1])
        paved = np.maximum(ease((3.4-walk)/.3)*(D < 41.),ease((8.8-r)/.3))*(1.-park)
        path = np.min([to_line(X,D,line)[0] for line in trilhos],axis=0)
        inland = -off
        fields = dict(Prado=park*ease((bd._fractal(.22*X,.22*D,52,3)+.12)/.3)*.75, Lajes=paved, Piso=built*(1.-paved), Trilho=park*ease((.34-path)/.12),
                      Costeira=(D > 41.)*ease((3.4+1.6*wild-inland)/1.2), Margem=np.maximum((D > 41.)*ease((.9+.6*wild-inland)/.5),park*ease((.3-lagoa(X,D))/.3)))
        for label,values in fields.items():
            ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])


trilhos = [[p[:2] for p in curve(line,.5)] for line in (
    [(5.1,-12.9),(7.4,-14.6),(9.6,-17.6),(11.2,-21.6),(12.4,-26.),(15.4,-30.4),(20.,-32.6),(27.,-33.)], [(8.2,-35.2),(9.4,-33.),(11.,-31.2),(12.9,-27.6),(16.4,-23.4),(20.4,-20.8),(25.,-20.2),(31.,-21.8)],
    [(12.4,-26.),(9.2,-28.4),(7.7,-29.4)], [(17.2,-31.8),(16.2,-36.),(16.8,-41.),(20.,-46.)])]                       # the paths of the park


def sands():
    """Fine golden sand, dark and shining where the last wave has left it."""
    tree = surface('Areia','ebcd92',.9,texture=('d9b577',(.8,.8,.8),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band, shade = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange','VectorMath')]
    wet.attribute_name = 'Molhada'
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.       # footprints catch the low light
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .84, 1.05
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('a58660')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .14
    link(gloss.outputs[0],bs.inputs['Roughness'])
    ni, nj = 60, 270
    ds = np.linspace(-64.,32.6,nj+1)
    left = np.array([across(beira,d)-1.6 for d in ds])
    right = np.array([across(muro,d)+.14 for d in ds])
    X = left+(right-left)*np.linspace(0.,1.,ni+1)[:,None]
    D = np.broadcast_to(ds,X.shape)
    off, s = offshore(X,D)
    Z = swell_line(D)+areia(off)+.03*bd._fractal(.5*X,.5*D,71,3)*ease((-off-1.)/2.)
    ob = grid_mesh('Shore',ni,nj,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Areia')
    edge = np.clip((off+1.5+.5*np.sin(.5*s)+.3*np.sin(1.3*s+1.))/.6,0.,1.)
    ob.data.attributes.new(name='Molhada',type='FLOAT',domain='POINT').data.foreach_set('value',edge.ravel())


def at_sea(u, d):
    """The point on the water that appears at u in the frame."""
    return u/lens.scale(d,mar(d)), d


# What is under way as (x, d, heading, length, share of the wake).
rota = {'traineira': (-14.6,-13.5,66.,2.1,.9), 'piloto': (-16.8,17.5,18.,1.,1.), 'graneleiro': (*at_sea(-15.4,70.),176.,5.,.3), 'cargueiro': (*at_sea(-4.6,80.),8.,3.6,.4),
        **{'vela %d'%i: (x,d,turn,l,.3) for i,(x,d,turn,l) in enumerate(((-19.6,6.,24.,1.5),(-22.4,14.,205.,1.35),(-20.6,27.,18.,1.15),(*at_sea(-19.6,52.),20.,1.),(*at_sea(-2.7,60.),200.,.95)))},
        **{'kite %d'%i: (x,d,turn,.62,.8) for i,(x,d,turn) in enumerate(((-13.4,-3.2,34.),(-15.6,2.6,214.),(-18.8,-6.4,28.)))}}
# Lines of surf: distance from the shore, height, share of foam and phase.
breakers = ((.9,.07,1.,.4),(2.3,.13,1.,2.1),(4.2,.17,1.,4.4),(6.6,.18,.95,.9),(9.6,.16,.8,3.3),(13.2,.13,.5,5.2))


def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0c4866')
    ramp.color_ramp.elements[1].color = color('217396')
    out = ramp.outputs[0]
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
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Queda'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Baixio','5bb0a4'),('Vento','6aa7c4')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Sol'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.4,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    def torn(out, gain, short, soft):
        """Foam closes where the field is high and breaks up into flecks where it is low."""
        whole, cut = add('ShaderNodeMath'), add('ShaderNodeMapRange')
        whole.operation = 'MULTIPLY_ADD'
        whole.inputs[1].default_value = gain
        link(field('Espuma'),whole.inputs[0])
        link(out,whole.inputs[2])
        cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = short, short+soft
        link(whole.outputs[0],cut.inputs[0])
        return cut.outputs[0]
    link(torn(grain((2.9,2.9,1.),.22,.62),1.45,1.1,.4),lace.inputs[0])
    link(torn(grain((8.5,8.5,1.),.25,.5),1.6,.85,.4),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def wakes(X, D):
    """White water behind the boats under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rota.values():
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(.1+.03*back))**2)*np.exp(-back/(1.5*l))*(s < .42*l)
        trail = np.exp(-(v/(.05+.1*l+.1*back))**2)*np.exp(-back/(2.4*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def ocean():
    """The Atlantic: long lines of surf along the beach, the swell, the sheltered harbour and the path of the sun."""
    sea_material()
    rows = spaced((-64.,-38.,.5),(-38.,14.,.19),(14.,34.,.24),(34.,60.,.4),(60.,offing+3.,.8))
    n = 221
    # Close columns where the surf breaks, wide ones out at sea and under the land.
    t = np.linspace(-1.,1.,n)
    X = np.array([lens.reach(d)+3. for d in rows])*(t-.5*np.sin(pi*(t+.38))/pi*(1.-t*t))[:,None]
    D = np.broadcast_to(rows,X.shape)
    off, s = offshore(X,D)
    r, side = to_line(X,D,molhe)
    basin = (side > 0.)*(D < 50.)*ease((X+23.)/3.)                                                    # behind the breakwater
    armour = np.where(side <= 0.,r-1.,9.)
    open_to = np.clip(1.-basin,0.,1.)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    rocky = np.where(D > 41.,.8,.2)*open_to
    foam = rocky*np.exp(-(np.maximum(0.,off-.1+lap)/(.3+.7*wild))**2)
    foam = np.maximum(foam,open_to*np.exp(-(np.maximum(0.,armour+.6*lap)/(.24+.5*wild))**2)*(D > 26.))
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)                                                  # white water left behind by the last waves
    foam = np.maximum(foam,.8*open_to*ease((drift-.1)/.2)*np.exp(-np.maximum(0.,np.minimum(off,armour+.4))/2.4)*(D < 60.))
    beach = ease((33.5-D)/3.)*open_to
    for reach,h,share,phase in breakers:
        bend = reach*(1.+.09*np.sin(.17*s+phase)+.05*np.sin(.43*s+2.3*phase))+.1*np.sin(1.3*s+phase)
        q = off-bend
        whole = np.clip(.72+.8*np.sin(.13*s+1.7*phase)+.35*np.sin(.39*s+phase),0.,1.)*beach          # each line breaks along long stretches
        crest = np.where(q < 0.,np.exp(-(q/.27)**2),np.exp(-(q/.7)**2))
        wide = .06+.34*np.clip(.5+.5*np.sin(.33*s+2.*phase)+.4*np.sin(.79*s+phase)+.7*bd._fractal(.5*X,.5*D,60+round(10*phase),3),0.,1.)     # some stretches have broken, others only begin
        Z += h*crest*(.4+.6*whole)*beach*(off > 0.)
        foam = np.maximum(foam,share*whole*np.maximum(np.where(q > -.05,np.exp(-((q+.05)/.1)**2),np.exp(-(np.minimum(0.,q+wide)/.16)**2)),.68*np.exp(-np.maximum(0.,-q-wide)/.7)*(q < -wide)))
    foam = np.maximum(foam,beach*np.exp(-((off+.2+.18*np.sin(1.1*s)+.1*np.sin(2.7*s+.6))/.16)**2))
    Z += .02*np.clip((1.4-off)/1.4,0.,1.)*beach                                                       # the last wave runs up the sand
    # The long swell comes in from the west and turns towards the beach.
    swell = np.sin(1.7*off+.5*np.sin(.2*X+.3*D))
    out_there = ease((np.minimum(off,armour+1.)-9.)/7.)*open_to
    Z += .05*swell*out_there*np.clip((44.-D)/34.,0.,1.)
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.6)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.1)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.6*caps*out_there*np.clip((34.-D)/20.,0.,1.))
    foam = np.maximum(foam,wakes(X,D))
    lanes = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)                                                   # smooth lanes and rough patches
    away = np.clip((D-6.)/50.,0.,1.)
    u = X*np.array([lens.scale(d,mar(d)) for d in rows])
    fields = dict(
        Espuma=np.clip(foam,0.,1.4),
        Baixio=np.clip(.85*np.exp(-np.maximum(0.,off)/5.)*beach,0.,1.),
        Vento=np.clip(.05+.5*np.clip(.5+1.3*lanes,0.,1.)*(.2+.8*away)+.14*away+.12*np.maximum(0.,swell)*out_there,0.,.62),
        **{label: np.exp(-((u-at)/(.6+.024*np.maximum(0.,offing-D)))**2)*np.interp(D,(-40.,-10.,30.),(.3,.6,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    level = np.array([mar(d) for d in rows])
    use = np.zeros((n-1,rows.size-1),bool)
    shown = off > -.75
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= shown[i:n-1+i,j:rows.size-1+j]
    i, j = np.nonzero(use)
    m = rows.size
    faces = np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh('Oceano Atlântico',[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],(level+Z).ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def open_sea():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 150.
    z = lens.at(0.,skyline+.0008,d)[1]
    tree = surface('Mar aberto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('4a6d97','747f98'),day=('8eb2cc','a0b6c3'),evening=('6891b6','8297ac'),dusk=('384c78','3a4a75'),night=('143a69','0d345f'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    f = Frame('Valley • Mar aberto')
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-40.,skyline+.0008),(8.,skyline+.0008),(8.,.62),(-40.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mar aberto')


# --- The Anémona -----------------------------------------------------------------------------------

raio, alto_do_anel, queda = 4.2, 5.5, 4.35          # radius of the steel ring, height of its middle and depth of the net
mastros = (120.,8.9,10.5), (310.,9.2,10.5), (218.,5.2,11.)     # the three masts as (bearing from the middle in the plan, length, lean outwards)


def volta(r, a):
    """A point r metres from the middle of the roundabout, which is a little wider than deep."""
    return praca[0]+1.04*r*cos(a), praca[1]+.97*r*sin(a)


def plano_do_anel(x, d):
    """The ring slopes to the ocean, towards its low mast: 13.5 metres on a width of 42."""
    a = radians(mastros[2][0])
    return alto_do_anel-declive*((x-praca[0])*cos(a)+(d-praca[1])*sin(a))


declive = sin(radians(18.7))/cos(radians(18.7))


def anel(a, r=raio):
    x, d = praca[0]+r*cos(a), praca[1]+r*sin(a)
    return x, d, plano_do_anel(x,d)


def saco(q, a):
    """A point of the net at the share q of the radius. It sags in a wide bowl and falls into a throat, and the wind pushes it inland."""
    lose = (1.-q)**1.3
    a = a+.55*lose
    x, d = praca[0]+raio*q*cos(a)+.42*lose, praca[1]+raio*q*sin(a)+.3*lose
    fold = (.075*sin(4.*a+.8)+.035*sin(7.*a+2.))*q*(1.-q)*4.
    return x, d, plano_do_anel(praca[0]+raio*q*cos(a),praca[1]+raio*q*sin(a))-queda*(.4*(1.-q*q)+.6*exp(-(q/.215)**2)*(1.-q)**.3)+fold


def rede():
    """The knotted net: diamond meshes in bands of red and white, with a stout rope where the colours meet."""
    f = Frame('Anémona • rede')
    # Rows of knots at even steps along the sagging line, closer in the throat.
    qs = np.linspace(.985,.05,400)
    line = np.array([saco(q,0.) for q in qs])
    walked = np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))))
    bands = 'rrrbbbbrrrbbbrrbbrrbbrrr'
    rows = len(bands)
    q = [float(np.interp(walked[-1]*(j/rows)**.94,walked,qs)) for j in range(rows+1)]
    tone = dict(r='Rede encarnada',b='Rede branca')
    n = 56
    for j,band in enumerate(bands):
        thick = .031 if q[j] > .5 else .026
        m = n//4 if q[j+1] < .13 else n//2 if q[j+1] < .42 else n                      # every other rope ends where they crowd
        for i in range(m):
            a = 2*pi*(i+.5*(j%2))/m
            for s in (-.5,.5):
                corda(f,saco(q[j],a),saco(q[j+1],a+2*pi*s/m),thick,tone[band])
    for j in range(rows+1):
        edge = j in (0,rows) or bands[j-1] != bands[j]
        if edge:
            m = n if q[j] > .4 else n//2 if q[j] > .13 else n//4
            ring = [saco(q[j],2*pi*(i+.5*(j%2))/m) for i in range(m)]
            for a,b in zip(ring,ring[1:]+ring[:1]):
                corda(f,a,b,.04 if j else .034,tone[bands[min(j,rows-1)]])


def anemona():
    """The steel ring, the leaning masts and the cables between them."""
    f = Frame('Anémona • anel')
    n, m = 72, 8
    points = []
    for i in range(n):
        a = 2*pi*i/n
        x, d, z = anel(a)
        for k in range(m):
            t = 2*pi*k/m
            points.append((x+.085*cos(t)*cos(a),d+.085*cos(t)*sin(a),z+.085*sin(t)))
    f.shape(points,[(i*m+k,((i+1)%n)*m+k,((i+1)%n)*m+(k+1)%m,i*m+(k+1)%m) for i in range(n) for k in range(m)],'Mastro branco')
    for i in range(56):                                                            # lacing between the ring and the net
        a = 2*pi*i/56
        corda(f,anel(a),saco(.985,a),.014,'Cabo')
    f, g = Frame('Anémona • mastros'), Frame('Anémona • cabos')
    for turn,h,lean in mastros:
        a, b = radians(turn), radians(lean)
        x, d = praca[0]+6.5*cos(a), praca[1]+6.5*sin(a)
        z = chao(x,d)
        at = lambda s: (x+s*sin(b)*cos(a),d+s*sin(b)*sin(a),z+s*cos(b))
        wide = lambda s: .23-.12*s/h
        s, stripes = .12, round(h/1.05)
        step = (h-s)/stripes
        for i in range(stripes):
            for k,(low,high) in enumerate(((0.,.6),(.6,1.))):
                p, q = s+(i+low)*step, s+(i+high)*step
                f.tube(at(p),at(q),wide(p),'Mastro encarnado' if k else 'Mastro branco',wide(q),n=12)
        f.tube(at(h),at(h+.07),.14,'Ferro',n=10)
        f.lump(*at(h+.14),.05,.05,.07,'Luz vermelha',n=6,bands=3)
        ocupado.append((x,d,.8))
        foot = 1. if h > 6. else .7                                                # the low one stands beside the cycle track
        lathe(f.child(x,d,z),[(-.1,.52*foot),(.1,.52*foot),(.14,.46*foot),(.16,.3*foot)],'Granito',10)
        for k in range(8):
            t = 2*pi*k/8
            f.tube((x+.36*foot*cos(t),d+.36*foot*sin(t),z+.1),(x+.36*foot*cos(t),d+.36*foot*sin(t),z+.2),.025,'Ferro',n=5)
        for off in (-30.,0.,30.):                                                    # the ring hangs from the head of the mast
            g.tube(at(h-.05),anel(a+radians(off)),.017,'Cabo',n=4)
    for k in range(8):                                                               # floodlights in the lawn
        a = 2*pi*(k+.5)/8
        x, d = volta(3.3,a)
        z = chao(x,d)+.2
        f.box(x,d,z,.16,.1,.1,'Ferro')
        to = saco(.62,a)
        glow(f,'Anémona • projector',(x,d,z+.1),180.,.3,'ffeedd',to,dawn=.12,evening=.03,dusk=.7)


# --- The roundabout and the roads --------------------------------------------------------------------

rotunda, borda = 4.05,6.05                           # the edges of the carriageway
ruas = (via,1.02), (avenida,.84), (circunvalacao,1.3)      # the roads that meet here with half their width


def coroa(f, r0, r1, z, mat, n=108, spans=((0.,2*pi),)):
    for a,b in spans:
        k = max(1,round(n*(b-a)/(2*pi)))
        for i in range(k):
            p, q = a+(b-a)*i/k, a+(b-a)*(i+1)/k
            quad = [volta(r0,p),volta(r1,p),volta(r1,q),volta(r0,q)]
            f.face([(x,d,chao(x,d)+(z(x,d) if callable(z) else z)) for x,d in quad],mat)


def livre_de_ruas(x, d, gap=0.):
    return all(longe(x,d,line) > half+gap for line,half in ruas)


def lawn_material():
    """The lawn of the roundabout, mown in stripes."""
    tree = surface('Relva cortada','8fb855',.86,texture=('78a045',(2.2,2.2,2.2),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    along, wave, band, shade = [add('ShaderNode'+k) for k in ('VectorMath','Math','MapRange','VectorMath')]
    along.operation, wave.operation, shade.operation = 'DOT_PRODUCT', 'SINE', 'SCALE'
    along.inputs[1].default_value = tuple(8.4*xyz(cos(.5),sin(.5),0.))
    link(add('ShaderNodeNewGeometry').outputs['Position'],along.inputs[0])
    link(along.outputs['Value'],wave.inputs[0])
    link(wave.outputs[0],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = -.25, .25
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .86, 1.08
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(shade.outputs[0],bs.inputs['Base Color'])


def largo(rng):
    """The carriageway round the lawn, the islands at its mouths and the three roads."""
    lawn_material()
    f = Frame('Praça • faixas')
    coroa(f,rotunda,borda,.05,'Asfalto')
    for r in (4.72,5.38):                                                             # three lanes
        for k in range(52):
            a = 2*pi*k/52
            coroa(f,r-.014,r+.014,.056,'Branco',108,((a,a+.055),))
    g = Frame('Praça • relvado')
    top = lambda r: .1+.32*(1.-(r/rotunda)**2)
    for r0,r1 in ((3.6,3.86),(2.8,3.6),(1.9,2.8),(.9,1.9)):
        for i in range(48):
            p, q = 2*pi*i/48, 2*pi*(i+1)/48
            g.face([(*volta(r0,p),top(r0)),(*volta(r1,p),top(r1)),(*volta(r1,q),top(r1)),(*volta(r0,q),top(r0))],'Relva cortada')
    g.face([(*volta(.9,2*pi*i/48),top(.9)) for i in range(48)],'Relva cortada')
    ring = [volta(rotunda,2*pi*i/72) for i in range(72)]
    low = [volta(3.86,2*pi*i/72) for i in range(72)]
    for i in range(72):
        j = (i+1)%72
        g.face([(*ring[i],0.),(*ring[j],0.),(*ring[j],.14),(*ring[i],.14)],'Lajedo')
        g.face([(*low[i],.14),(*ring[i],.14),(*ring[j],.14),(*low[j],.14)],'Lajedo')
    e = Frame('Praça • passeios')
    spans, start = [], None                                                              # the outer kerb leaves the mouths of the roads open
    for i in range(361):
        a = radians(i)
        shut = livre_de_ruas(*volta(borda+.12,a),.05) and i < 360
        if shut and start is None:
            start = a
        if not shut and start is not None:
            spans.append((start,a))
            start = None
    for a,b in spans:
        k = max(1,round((b-a)/.06))
        for i in range(k):
            p, q = a+(b-a)*i/k, a+(b-a)*(i+1)/k
            u, v, w, x = volta(borda,p), volta(borda,q), volta(borda+.13,q), volta(borda+.13,p)
            e.face([(*v,chao(*v)-.05),(*u,chao(*u)-.05),(*u,chao(*u)+.095),(*v,chao(*v)+.095)],'Lajedo')
            e.face([(*u,chao(*u)+.095),(*x,chao(*x)+.095),(*w,chao(*w)+.095),(*v,chao(*v)+.095)],'Lajedo')
            e.face([(*w,chao(*w)-.05),(*w,chao(*w)+.095),(*x,chao(*x)+.095),(*x,chao(*x)-.05)][::-1],'Lajedo')
    for line,half in ruas:
        h = Frame('Ruas')
        way = [p for p in line if p[1] > -52. and p[0] < 32.]
        out = [p for p in way if hypot((p[0]-praca[0])/1.04,(p[1]-praca[1])/.97) > borda-.35]
        ribbon(h,out,-half,half,.044,'Asfalto')
        far = [p for p in out if hypot((p[0]-praca[0])/1.04,(p[1]-praca[1])/.97) > borda+.7]
        for a,b in ((-half-.5,-half),(half,half+.5)):
            ribbon(h,far,a,b,.09,'Passeio')
            lancil(h,far,b if a < 0. else a,-.05,.09)
            lancil(h,far,a if a < 0. else b,-.1,.09)
        tail = [p for p in far if hypot(p[0]-praca[0],p[1]-praca[1]) > borda+2.2]
        if line is circunvalacao:                                                          # a planted strip between the carriageways
            ribbon(h,tail,-.2,.2,.1,'Relvado')
            for r in (-.2,.2):
                lancil(h,tail,r,-.05,.1)
        else:
            for r in (-.03,.03):
                ribbon(h,tail,r-.012,r+.012,.05,'Branco')
        for i in range(0,len(tail)-1,3):
            for r in (-.5*half-.05,.5*half+.05) if line is not avenida else ():
                ribbon(h,tail[i:i+2],r-.011,r+.011,.05,'Branco')
        p = far[2] if line is not via else far[-3]                                       # a crossing at every mouth
        for i in range(9):
            r = -half+.12+i*(2.*half-.24)/8.
            x, d = beside(p,r)
            h.child(x,d,chao(x,d)+.052,degrees(p[2])).box(0.,0.,0.,.46,.12,.006,'Branco')
        q = far[0] if line is not via else far[-1]                                       # and an island that parts the traffic
        x, d = q[:2]
        t = degrees(q[2])+(0. if line is not via else 180.)
        k = h.child(x,d,chao(x,d),t)
        prism(k,[(-.62,-.22),(.7,-.05),(.7,.05),(-.62,.22)],0.,.12,'Lajedo')
        k.tube((-.4,0.,.1),(-.4,0.,.42),.012,'Cinza',n=4)
        k.lump(-.4,0.,.46,.012,.075,.075,'Azul',n=8,bands=4)


larguras = []                                       # width of the promenade at each sample of the wall


def passeio_maritimo(rng):
    """The granite promenade on the sea wall, with a cycle track, steps to the sand and benches."""
    f = Frame('Marginal')
    walk = [p for p in muro if -54. < p[1] < 30.6]
    room = []
    for p in walk:                                                                         # up to the kerb of the next road
        r = .4
        while r < 2.7:
            x, d = beside(p,r+.05)
            if hypot((x-praca[0])/1.04,(d-praca[1])/.97) < borda+.17 or not livre_de_ruas(x,d,.56):
                break
            r += .05
        room.append(r)
    n = len(walk)
    low = [min(room[max(0,i-7):i+8]) for i in range(n)]
    room[:] = [sum(low[max(0,i-7):i+8])/len(low[max(0,i-7):i+8]) for i in range(n)]
    larguras.extend(room)
    def strip(i, r0, r1, z, mat):
        a, b = walk[i], walk[i+1]
        (p,q), (u,v) = r0, r1
        f.face([(x,d,chao(x,d)+z) for x,d in (beside(a,u),beside(b,v),beside(b,q),beside(a,p))],mat)
    for i in range(n-1):
        a, b = room[i], room[i+1]
        strip(i,(.1,.1),(a-.52,b-.52),.05,'Granito' if i%6 == 0 else 'Calçada')
        strip(i,(a-.52,b-.52),(a-.46,b-.46),.05,'Lajedo')
        strip(i,(a-.46,b-.46),(a-.06,b-.06),.05,'Ciclovia')
        strip(i,(a-.06,b-.06),(a,b),.05,'Lajedo')
        if i%4 == 0:
            strip(i,(a-.27,b-.27),(a-.25,b-.25),.055,'Branco')
    g = Frame('Paredão')
    for a,b in zip(walk,walk[1:]):
        p, q, u, v = beside(a,-.06), beside(b,-.06), beside(a,.12), beside(b,.12)
        s, t = chao(*beside(a,.7)), chao(*beside(b,.7))
        low, down = mar(a[1])-.1, mar(b[1])-.1
        g.face([(*q,down),(*p,low),(*p,s+.16),(*q,t+.16)],'Muro do molhe')
        g.face([(*p,s+.16),(*u,s+.16),(*v,t+.16),(*q,t+.16)],'Granito')
        g.face([(*u,s-.05),(*v,t-.05),(*v,t+.16),(*u,s+.16)],'Granito')
    for d in (-37.,-27.4,-14.8,7.2,15.4,22.6):
        p = min(muro,key=lambda p: abs(p[1]-d))
        e = g.child(p[0],p[1],chao(*beside(p,.7)),degrees(p[2]))
        for i in range(6):
            e.box(0.,.12+.15*i,-.05-.06*i,.9-.004*i,.149,.24,'Granito')
    h = Frame('Bancos')
    for i,p in enumerate(walk[4:-4:9]):
        x, d = beside(p,.36)
        e = h.child(x,d,chao(x,d)+.05,degrees(p[2]))
        e.box(0.,0.,.1,.62,.17,.035,'Madeira')
        for u in (-.22,.22):
            e.box(u,0.,.04,.06,.14,.09,'Granito escuro')


# --- People, cars and planting ----------------------------------------------------------------------

panos = 'Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás'
ocupado = []                                        # ground taken by houses and trees as (x, d, radius)


def livre(x, d, r):
    return all((x-a)**2+(d-b)**2 > (r+c)**2 for a,b,c in ocupado)


def pessoa(f, rng, h=.33, cloth=None, legs=None, stride=0.):
    """Someone walking, or running if the stride is long."""
    h *= rng.uniform(.88,1.1)
    cloth = cloth or rng.choice(('Branco','Branco')+panos)
    legs, skin = legs or rng.choice(('Azul escuro','Azul escuro','Cal','Azul','Pele')), rng.choice(('Pele','Pele','Pele clara','Pele morena'))
    step = (stride or rng.uniform(.02,.1))*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Cal')),.045*h,n=6)


def banhista(f, rng, pose, h=.36):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.68,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    k = h/.47
    skin, suit = rng.choice(('Pele','Pele','Pele clara','Pele morena')), rng.choice(panos)
    woman, hair = rng.random() < .5, rng.choice(('Cabelo','Cabelo','Cabelo claro'))
    if pose in ('lie','sit'):
        f.box(0.,0.,.008,.27*k,.6*k,.016,rng.choice(panos))
    if pose == 'lie':
        f.lump(0.,.06*k,.045*k,.075*k,.13*k,.042*k,skin if not woman else suit,n=6,bands=3)
        f.lump(0.,-.06*k,.04*k,.07*k,.06*k,.038*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,-.08*k,.035*k),(s*.05*k,-.26*k,.028*k),.026*k,skin,.018*k,n=4)
        f.lump(0.,.23*k,.05*k,.04*k,.045*k,.042*k,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06*k,.02*k),(0.,.1*k,.21*k),.055*k,skin if not woman else suit,.065*k,n=6)
        for s in (-1,1):
            f.tube((s*.035*k,.03*k,.045*k),(s*.045*k,-.1*k,.12*k),.03*k,skin,.025*k,n=4)
            f.tube((s*.045*k,-.1*k,.12*k),(s*.045*k,-.2*k,.02*k),.025*k,skin,.018*k,n=4)
        f.lump(0.,.1*k,.265*k,.036*k,.04*k,.044*k,skin,n=6,bands=2)
        f.tube((0.,.11*k,.27*k),(0.,.11*k,.315*k),.042*k,hair,.026*k,n=6)
        return
    step = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'wade' else 0.)
    if pose != 'wade':
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.036*h,skin,.055*h,n=4)
    for s in (-1,1):
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*step,.46*h) if pose != 'wade' else (s*.3*h,-.08*h,.62*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.55*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,.55*h),(0.,0.,.8*h),.085*h,suit if woman else skin,.115*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,hair,.045*h,n=6)


pranchas = 'Branco','Amarelo','Azul claro','Laranja','Turquesa','Branco','Encarnado','Lima'


def prancha(f, k, mat):
    """A surfboard flat on the ground or the water."""
    points = [(k*a,k*b,k*(.05+c)) for a,b,c in ((-.4,0.,0.),(-.3,.07,0.),(0.,.1,0.),(.28,.07,0.),(.44,0.,.05),(.28,-.07,0.),(0.,-.1,0.),(-.3,-.07,0.))]
    f.shape(points+[(a,b,c-.03*k) for a,b,c in points],[tuple(range(8)),tuple(range(15,7,-1)),*[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]],mat)


def surfista(f, rng, k=.8, vest='Azul escuro'):
    """A wetsuit on a board, riding a wave."""
    prancha(f,k,rng.choice(pranchas))
    for s in (-1,1):
        f.tube((s*.11*k,0.,.05*k),(s*.03*k,0.,.23*k),.02*k,'Azul escuro',.026*k,n=4)
        f.tube((0.,s*.05*k,.36*k),(s*.1*k,s*.16*k,.33*k),.013*k,'Azul escuro',n=3)
    f.tube((0.,0.,.22*k),(.03*k,0.,.4*k),.043*k,vest,.05*k,n=6)
    f.lump(.04*k,0.,.455*k,.03*k,.03*k,.038*k,'Pele',n=6,bands=2)
    f.lump(.035*k,0.,.48*k,.034*k,.034*k,.026*k,'Cabelo claro',n=6,bands=2)


def aluno(f, rng, k=.8, vest='Lima'):
    """A pupil flat on the board, on the sand or waiting behind the break."""
    prancha(f,k,rng.choice(pranchas))
    f.lump(0.,0.,.09*k,.16*k,.05*k,.035*k,vest,n=6,bands=3)
    for s in (-1,1):
        f.tube((-.13*k,s*.025*k,.08*k),(-.36*k,s*.04*k,.07*k),.022*k,'Azul escuro',n=4)
        f.tube((.12*k,s*.045*k,.09*k),(.2*k,s*.13*k,.03*k),.013*k,vest,n=3)
    f.lump(.19*k,0.,.12*k,.034*k,.034*k,.036*k,rng.choice(('Cabelo','Cabelo claro')),n=6,bands=2)


def ciclista(f, l, cloth):
    for x in (-.32,.32):
        f.line([(x*l+.2*l*cos(pi*k/5),0.,.2*l+.2*l*sin(pi*k/5)) for k in range(11)],.016*l,'Borracha',n=3)
    f.line([(-.32*l,0.,.2*l),(-.08*l,0.,.5*l),(.24*l,0.,.52*l),(.32*l,0.,.2*l)],.018*l,cloth,n=3)
    f.tube((-.12*l,0.,.6*l),(.1*l,0.,.92*l),.075*l,cloth,.085*l,n=5)
    f.tube((-.1*l,.04*l,.6*l),(.02*l,.05*l,.24*l),.05*l,'Azul escuro',n=4)
    f.tube((.1*l,0.,.88*l),(.26*l,0.,.6*l),.03*l,'Pele',n=3)
    f.lump(.15*l,0.,1.03*l,.07*l,.065*l,.08*l,'Branco',n=6,bands=2)


tintas = 'Branco','Branco','Inox','Cinza','Encarnado','Azul','Azul escuro','Cinza escuro','Amarelo','Azul claro','Preto'


def carro(f, l, paint, van=False, lit=True):
    """A small car, its nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .36*l
    a, b, c, e = (-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Vidro escuro')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Borracha',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.012*l,.08*l,.04*l,'Luz de popa' if lit else 'Inox')
        f.box(-.5*l,s*.15*l,.18*l,.012*l,.07*l,.04*l,'Luz vermelha' if lit else 'Encarnado')


def autocarro(f, l):
    """The double-decker to Porto in blue and white, without a name on it."""
    w, h = .24*l, .38*l
    f.box(0.,0.,.045*l+.09*l,l,w,.18*l,'Azul')
    f.box(-.004*l,0.,.045*l+.18*l+.5*(h-.18*l),.992*l,.985*w,h-.18*l,'Branco')
    f.box(0.,0.,.175*l,.95*l,w+.012*l,.075*l,'Vidro escuro')
    f.box(0.,0.,.335*l,.96*l,w+.006*l,.08*l,'Vidro escuro')
    f.box(.498*l,0.,.18*l,.012*l,.88*w,.12*l,'Vidro escuro')
    f.box(.494*l,0.,.34*l,.012*l,.88*w,.09*l,'Vidro escuro')
    f.box(.5*l,0.,.268*l,.014*l,.6*w,.03*l,'Lanterna')
    f.box(-.1*l,0.,.045*l+h+.008*l,.3*l,.5*w,.016*l,'Cinza')
    for u in (-.3,.31):
        for s in (-1,1):
            f.tube((u*l,s*.4*w,.05*l),(u*l,s*.515*w,.05*l),.05*l,'Borracha',n=8)
    for s in (-1,1):
        f.box(.503*l,s*.36*w,.09*l,.012*l,.05*l,.025*l,'Luz de popa')
        f.box(-.503*l,s*.36*w,.09*l,.012*l,.04*l,.03*l,'Luz vermelha')


def candeeiro(f, h, watts=0., arms=1, what='Candeeiro da marginal'):
    """A street lamp on a tall mast."""
    f.tube((0.,0.,-.05),(0.,0.,h),.02,'Cinza escuro',.012,n=5)
    f.tube((0.,0.,0.),(0.,0.,.09),.036,'Cinza escuro',n=6)
    for s in (-1,1)[:arms]:
        f.line([(0.,0.,h-.04),(0.,s*.1,h+.03),(0.,s*.26,h+.04)],.01,'Cinza escuro',n=4)
        f.lump(0.,s*.3,h+.025,.045,.075,.02,'Lanterna',n=6,bands=2)
    if watts:
        glow(f,what,(0.,-.3,h-.12),watts,.12,'ffc887')


def parasol(f, r, one, two='Branco', h=.5):
    f.tube((0.,0.,-.05),(.03,0.,h+.1),.01,'Branco',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a)+.02,r*sin(a),h-.04*cos(a)),(r*cos(b)+.02,r*sin(b),h-.04*cos(b)),(.03,0.,h+.12)],one if i%2 else two)


def pinheiro(x, d, h, rng, name='Pinus pinea • parque', count=7, z=None):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f = Frame('Troncos dos pinheiros',x,d,(chao(x,d) if z is None else z)-.04,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.42,.52), rng.uniform(.02,.12)*h
    fork = (lean*.5,0.,.56*h)
    f.tube((0.,0.,0.),fork,.036*h**.8,'Casca',.026*h**.8,n=6)
    for i in range(4):
        a = 1.57*i+rng.random()
        f.tube(fork,(lean+.52*r*cos(a),.52*r*sin(a),.8*h),.02*h**.8,'Casca',.009*h**.8,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/count)
        s = r*rng.uniform(.4,.52)
        crown.spray(q*cos(a),q*sin(a),h*(.9-.06*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.42,'Pinheiro %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def arvore(x, d, h, rng, family='Plátano', name='Crown clusters • parque', count=5, z=None):
    """A round, open crown on a short trunk."""
    f = Frame('Troncos',x,d,(chao(x,d) if z is None else z)-.04,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.05*h,0.,.55*h),.045*h,'Casca',.03*h,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), .3*h*sqrt((i+.2)/count)
        s = h*rng.uniform(.22,.3)
        crown.spray(q*cos(a),q*sin(a),h*(.52+.28*(i+.5)/count),s,s,.8*s,'%s %d'%(family,rng.choice((1,2,3,4))),rng,n=6)
    crown.finish_crown(first)


def moita(x, d, r, rng, z=None, family='Mato', name='Crown clusters • mato'):
    f = Frame(name,x,d,(chao(x,d) if z is None else z)+.2*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.1*r,r,r*rng.uniform(.7,1.),r*rng.uniform(.55,.8),'%s %d'%(family,rng.choice((1,2,2,3,4))),rng,n=5)
    f.finish_crown(first)


def transito(rng):
    """Cars and the double-decker on the roundabout and the roads, cyclists and walkers on the promenade."""
    f, folk, wheels = Frame('Automóveis'), Frame('Passeantes'), Frame('Ciclistas')
    for turn,r in ((8,5.7),(40,4.4),(66,5.05),(96,5.7),(118,4.4),(160,5.05),(222,4.4),(238,5.7),(268,5.05),(296,5.7),(312,4.4),(342,5.05)):
        a = radians(turn)
        x, d = volta(r,a)
        carro(f.child(x,d,chao(x,d)+.05,turn+90.),.84,rng.choice(tintas),turn in (96,268))
    a = radians(196.)
    x, d = volta(5.4,a)
    autocarro(Frame('Autocarro',x,d,.05,196.+90.),2.25)
    for line,half in ruas:
        way = [p for p in line if hypot(p[0]-praca[0],p[1]-praca[1]) > borda+1.5 and visto(*p[:2])]
        for r in (.27*half,.76*half,-.27*half,-.76*half) if line is not avenida else (.5*half,-.5*half):
            i = rng.randint(0,14)
            while i < len(way):
                p = way[i]
                x, d = beside(p,r)
                k = float(tamanho(d))
                carro(f.child(x,d,chao(x,d)+.045,degrees(p[2])+(0. if r > 0. else 180.)),.84*k,rng.choice(tintas),rng.random() < .2)
                i += rng.randint(8,24)
    walk = [p for p in muro if -54. < p[1] < 30.6]
    for i,p in enumerate(walk):
        if not -48. < p[1] < 30.:
            continue
        k = float(tamanho(p[1]))
        for _ in range(rng.choice((0,1,1,2))):
            x, d = beside(p,rng.uniform(.25,max(.3,larguras[i]-.66)))
            pessoa(folk.child(x,d,chao(x,d)+.055,degrees(p[2])+rng.choice((90.,-90.))+rng.uniform(-40.,40.)),rng,.33*k)
        if i%9 == 5:
            x, d = beside(p,larguras[i]-(.36 if i%2 else .16))
            ciclista(wheels.child(x,d,chao(x,d)+.05,degrees(p[2])+(180. if i%2 else 0.)),.4*k,rng.choice(panos))
    for a,r in ((2.5,6.9),(2.8,7.3),(3.6,6.8),(4.1,7.),(4.3,7.6),(5.5,6.9),(5.7,7.4),(.9,6.8),(1.9,6.9)):
        x, d = volta(r,a)
        for k in range(2):
            pessoa(folk.child(x+.24*k,d+.1*k,chao(x,d)+.02,rng.uniform(0.,360.)),rng)
    lamps = Frame('Candeeiros')
    for n,i in enumerate(range(3,len(walk),15)):
        x, d = beside(walk[i],larguras[i]-.56)
        if visto(x,d):
            candeeiro(lamps.child(x,d,chao(x,d)+.05,degrees(walk[i][2])),1.75*float(tamanho(d)),44. if n%2 else 0.,2)
    for line,half in ruas:
        way = [p for p in line if hypot(p[0]-praca[0],p[1]-praca[1]) > borda+1.6 and visto(*p[:2])]
        for n,p in enumerate(way[3::13]):
            x, d = beside(p,half+.3)
            candeeiro(lamps.child(x,d,chao(x,d)+.08,degrees(p[2])+180.),1.75*float(tamanho(d)),40. if n%2 == 0 else 0.)
    for k in range(6):
        a = radians(20.+60.*k)
        x, d = volta(borda+.5,a)
        if livre_de_ruas(x,d,.1):
            candeeiro(lamps.child(x,d,chao(x,d),degrees(a)-90.),2.,46. if k%2 else 0.)


def tamanho(d):
    """How much smaller things are drawn at this depth. The town behind the roundabout shrinks faster than the lens makes it."""
    return np.exp(-.021*np.clip(d-5.,0.,45.))


# --- The beach -------------------------------------------------------------------------------------

toldos = (('Encarnado','Branco'),('Azul','Branco'),('Amarelo','Laranja'),('Verde','Branco'),('Turquesa','Branco'),('Rosa forte','Branco'),('Azul claro','Amarelo'),('Laranja','Branco'),('Azul escuro','Branco'),('Lilás','Amarelo'))


def para_vento(f, rng, n, tones, h=.27):
    """A wind break: striped cloth between poles, bent round the family that lies in its lee."""
    bend, x, d, at = rng.uniform(.2,.42), 0., 0., [(0.,0.)]
    for i in range(n):
        a = bend*(.5*(n-1)-i)
        x, d = x+.36*cos(a), d+.36*sin(a)
        at.append((x,d))
    mx, md = sum(p[0] for p in at)/len(at), sum(p[1] for p in at)/len(at)
    at = [(x-mx,d-md) for x,d in at]
    for i,(p,q) in enumerate(zip(at,at[1:])):
        for j in range(3):
            a, b = [(p[0]+(q[0]-p[0])*t/3.,p[1]+(q[1]-p[1])*t/3.) for t in (j,j+1)]
            cloth = [(*a,.02),(*b,.02),(*b,h),(*a,h)]
            f.face(cloth,tones[(3*i+j)%2])
            f.face(cloth[::-1],tones[(3*i+j)%2])
    for x,d in at:
        f.tube((x,d,-.05),(x,d,h+.07),.011,'Madeira',n=4)


def barraca(f, tones, w=.44):
    """A beach tent of striped canvas, open towards the sun."""
    h, top = .37, .54
    a = w*.5
    for s in (-1,1):
        for j in range(4):
            p, q = -a+w*j/4., -a+w*(j+1)/4.
            wall = [(s*a,p,0.),(s*a,q,0.),(s*a,q,h),(s*a,p,h)]
            f.face(wall if s > 0 else wall[::-1],tones[j%2])
            slope = [(s*(a+.02),p,h-.01),(s*(a+.02),q,h-.01),(0.,q,top),(0.,p,top)]
            f.face(slope if s > 0 else slope[::-1],tones[j%2])
        f.face([(s*a,-a,0.),(s*.42*a,-a,0.),(s*.2*a,-a,top-.09),(s*a,-a,h)][::-s],tones[0])
    f.face([(-.42*a,-a+.01,0.),(.42*a,-a+.01,0.),(.2*a,-a+.01,top-.09),(-.2*a,-a+.01,top-.09)],'Sombra')
    f.face([(-a,-a,h),(-.2*a,-a,top-.09),(.2*a,-a,top-.09),(a,-a,h),(0.,-a,top)],tones[1])


def papagaio(f, rng, tones, tail=1.1):
    """A diamond kite with a tail."""
    a = [(0.,0.,.34),(.24,.05,.06),(0.,0.,-.34),(-.24,.05,.06)]
    for k in range(4):
        tri = [a[k],a[(k+1)%4],(0.,-.03,.06)]
        f.face(tri,tones[k%2])
        f.face(tri[::-1],tones[k%2])
    last = a[2]
    for k in range(7):
        q = (.07*sin(1.7*k)+.05*k,0.,-.34-tail*(k+1)/7.)
        f.tube(last,q,.008,'Branco',n=3)
        f.face([(q[0]-.06,q[1],q[2]-.03),(q[0]+.06,q[1],q[2]+.03),(q[0]+.06,q[1],q[2]-.03),(q[0]-.06,q[1],q[2]+.03)][:3],tones[k%2])
        last = q


def asa(f, w, tones):
    """The crescent of a kite surfer."""
    n = 10
    rows = []
    for i in range(n+1):
        a = pi*(.1+.8*i/n)
        c = .3*w*(sin(a)**.6)
        rows.append(((-.5*w*cos(a),-.5*c,.36*w*sin(a)),(-.5*w*cos(a),.5*c,.36*w*sin(a)+.05*w)))
    for i,(p,q) in enumerate(zip(rows,rows[1:])):
        face = [p[0],q[0],q[1],p[1]]
        f.face(face,tones[(i//2)%2])
        f.face(face[::-1],tones[(i//2)%2])
        f.tube(p[0],q[0],.02*w,'Branco',n=4)


campo, campo_norte = (-1.05,-30.6,7.), (-3.1,15.6,96.)                      # the two football pitches as (x, d, turn)
escola = 1.,-21.                                                             # the surf school


def futebol(f, folk, x, d, turn, l, w, rng, k=1.):
    """Five against five on the sand."""
    z = lambda u,v,e: na_areia(*plan_of(e,u,v))[0]
    e = f.child(x,d,0.,turn)
    for a,b,c,g in ((-l/2,-w/2,l/2,-w/2),(-l/2,w/2,l/2,w/2),(-l/2,-w/2,-l/2,w/2),(l/2,-w/2,l/2,w/2),(0.,-w/2,0.,w/2)):       # lines drawn with tape
        n = 10
        for i in range(n):
            p, q = (a+(c-a)*i/n,b+(g-b)*i/n), (a+(c-a)*(i+1)/n,b+(g-b)*(i+1)/n)
            m = hypot(q[0]-p[0],q[1]-p[1])
            o = (-(q[1]-p[1])/m*.018,(q[0]-p[0])/m*.018)
            e.face([(u,v,z(u,v,e)+.014) for u,v in ((p[0]-o[0],p[1]-o[1]),(q[0]-o[0],q[1]-o[1]),(q[0]+o[0],q[1]+o[1]),(p[0]+o[0],p[1]+o[1]))],'Azul')
    for s in (-1,1):
        g = e.child(s*l/2,0.,z(s*l/2,0.,e))
        for v in (-.42*k,.42*k):
            g.tube((0.,v,0.),(0.,v,.44*k),.02,'Branco',n=5)
            g.tube((0.,v,.44*k),(s*.26*k,v,0.),.01,'Branco',n=3)
        g.tube((0.,-.42*k,.44*k),(0.,.42*k,.44*k),.02,'Branco',n=5)
        for i in range(8):
            v = (-.42+.84*(i+.5)/8)*k
            g.tube((0.,v,.44*k),(s*.26*k,v,0.),.005,'Branco',n=3)
        for i in range(1,4):
            t = i/4.
            g.tube((s*.26*k*t,-.42*k,.44*k*(1.-t)),(s*.26*k*t,.42*k,.44*k*(1.-t)),.005,'Branco',n=3)
    for i,(u,v,way) in enumerate(((-.44,.02,90.),(-.2,-.3,60.),(-.12,.26,110.),(.04,-.08,80.),(.2,.32,120.),(.45,-.02,-90.),(.16,-.36,-70.),(.1,.1,-100.),(-.05,.4,-120.),(-.27,.08,-80.))):
        p = plan_of(e,u*l,v*w)
        g = folk.child(*p,na_areia(*p)[0],turn+way+rng.uniform(-30.,30.))
        pessoa(g,rng,.34*k,'Encarnado' if i < 5 else 'Azul','Branco' if i < 5 else 'Azul escuro',rng.uniform(.14,.24))
    p = plan_of(e,.09*l,-.02*w)
    folk.lump(*p,na_areia(*p)[0]+.04,.042,.042,.042,'Branco',n=7,bands=4)


def plan_of(f, x, d):
    """A point of a frame in the plan."""
    return plano(f.p(x,d,0.))


def praia(rng):
    """An afternoon with a north wind: wind breaks, tents, football, the surf school, bathers and walkers along the water."""
    folk, cloths, shades = Frame('Banhistas'), Frame('Para-ventos'), Frame('Guarda-sóis')
    spots = [(*campo[:2],2.9),(campo[0]-1.7,campo[1]-.2,2.),(campo[0]+1.7,campo[1]+.2,2.),(campo_norte[0],campo_norte[1]-1.2,2.),(campo_norte[0],campo_norte[1]+1.2,2.),(*escola,1.9),(-3.6,20.4,1.3),(-2.7,23.2,1.2)]
    def clear(x, d, gap):
        if any((x-a)**2+(d-b)**2 < max(gap,r)**2 for a,b,r in spots):
            return False
        spots.append((x,d,gap))
        return True
    # Rows of tents in the lee of the wall.
    tents = Frame('Barracas')
    for start,end,rows,tones in ((-46.,-36.4,3,('Azul','Branco')),(4.4,13.6,2,('Verde','Branco')),(-26.6,-24.,2,('Encarnado','Branco'))):
        d = start
        while d < end:
            for k in range(rows):
                p = min(muro,key=lambda p: abs(p[1]-d))
                x, e = beside(p,-.75-.82*k)
                z, off = na_areia(x,e)
                if off < -2.4 and clear(x,e,.5):
                    barraca(tents.child(x,e,z-.01,degrees(p[2])-90.+rng.uniform(-3.,3.)),tones,.46*float(tamanho(e)))
                    if rng.random() < .45:
                        u, v = x-.02, e-.42
                        banhista(folk.child(u,v,na_areia(u,v)[0],rng.uniform(-40.,40.)),rng,rng.choice(('sit','sit','lie')),.36*float(tamanho(e)))
            d += .66
    n = 0
    for _ in range(9000):
        if n > 128:
            break
        d = -49.+79.*rng.random()
        a, b = across(muro,d)-.6, across(beira,d)
        x = a+(b-a)*rng.random()**.85
        z, off = na_areia(x,d)
        k = float(tamanho(d))
        if off > -1.8 or not visto(x,d) or not clear(x,d,.92*k):
            continue
        n += 1
        lay = rng.uniform(-24.,24.)
        if n%7 < 5:
            para_vento(cloths.child(x,d+.12*k,z,lay),rng,rng.choice((2,3,3,4)),rng.choice(toldos),.27*k)
        elif n%7 == 5:
            parasol(shades.child(x,d,z,rng.uniform(0.,45.)),rng.uniform(.3,.38)*k,*rng.choice(toldos),h=rng.uniform(.44,.52)*k)
        for i in range(rng.choice((1,2,2,3))):
            u, v = x+(rng.uniform(-.1,.1)+.27*(i-.7))*k, d-(.16+.1*rng.random())*k
            banhista(folk.child(u,v,na_areia(u,v)[0],rng.uniform(-50.,50.)+(180. if rng.random() < .3 else 0.)),rng,rng.choice(('lie','lie','sit','sit','stand')),.36*k)
    for i in range(250):
        d = rng.uniform(-49.,30.)
        x = across(beira,d)+(rng.uniform(.1,1.4) if i%3 else -rng.uniform(.3,1.9))
        z, off = na_areia(x,d)
        k = float(tamanho(d))
        if not visto(x,d) or not clear(x,d,.44*k):
            continue
        if off > .12:
            banhista(folk.child(x,d,mar(d)+.02,rng.uniform(0.,360.)),rng,'wade',.36*k)
        else:
            banhista(folk.child(x,d,z,rng.choice((0.,180.))+rng.uniform(-30.,30.)),rng,'stand',.36*k)
    f = Frame('Futebol de praia')
    futebol(f,folk,*campo,4.5,2.9,rng)
    futebol(f,folk,*campo_norte,3.6,2.2,rng,.86)
    # Two nets for beach volleyball.
    g = Frame('Voleibol de praia')
    for x,d,turn in ((-3.6,20.4,8.),(-2.7,23.2,8.)):
        k = float(tamanho(d))
        e = g.child(x,d,na_areia(x,d)[0]+.012,turn)
        for s in (-1,1):
            e.tube((s*.82*k,0.,0.),(s*.82*k,0.,.56*k),.014,'Amarelo',n=5)
            e.box(s*.86*k,0.,.012,.025,2.1*k,.012,'Azul')
            e.box(0.,s*1.05*k,.012,1.72*k,.025,.012,'Azul')
        e.box(0.,0.,.44*k,1.64*k,.008,.17*k,'Branco')
        for a,b in ((-.4,-.7),(.45,-.5),(-.5,.6),(.35,.8)):
            banhista(e.child(a*k,b*k,0.,0. if b > 0 else 180.),rng,'stand',.36*k)
    # The surf school: an awning, racks full of boards and a class that learns to paddle on the sand.
    x, d = escola
    g = Frame('Escola de surf',x,d,na_areia(x,d)[0],8.)
    g.shape([(-.2,.35,.46),(1.1,.35,.46),(1.1,1.35,.46),(-.2,1.35,.46),(.45,.85,.86)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Turquesa')
    g.shape([(-.2,.35,.38),(1.1,.35,.38),(1.1,.35,.46),(-.2,.35,.46)],[(0,1,2,3)],'Branco')
    for u in (-.18,1.08):
        for v in (.37,1.33):
            g.tube((u,v,-.02),(u,v,.46),.016,'Branco',n=4)
    g.box(.45,1.,.12,.8,.4,.24,'Madeira')
    for i in range(9):
        k = g.child(-1.36+.13*i,.72+.012*i,.0,84.)
        k.shape([(.0,-.07,-.05),(.0,.07,-.05),(.02,.085,.42),(.05,0.,.7),(.02,-.085,.42)],[(0,1,2,3,4),(4,3,2,1,0)],('Amarelo','Branco','Azul claro','Laranja','Turquesa','Branco','Encarnado','Lima','Rosa forte')[i])
    g.tube((-1.42,.72,.34),(-.26,.82,.34),.016,'Madeira',n=4)
    for i in range(10):
        e = g.child(-1.2+.56*(i%5),-.28-.62*(i//5),.0,90.+rng.uniform(-5.,5.))
        aluno(e,rng,.76)
    pessoa(g.child(.0,.18,0.,0.),rng,.34,'Encarnado','Azul escuro')
    for i in range(4):                                                         # the next class on its way to the water
        u, v = -2.8-.42*i, -20.4+.3*i
        e = Frame('Alunos',u,v,na_areia(u,v)[0],166.+rng.uniform(-8.,8.))
        pessoa(e,rng,.33,'Lima','Azul escuro')
        prancha(e.child(0.,.1,.12),.74,rng.choice(pranchas))
    # The lifeguard under the green flag.
    for x,d in ((-3.4,-25.4),(-5.6,3.4)):
        g = Frame('Nadador-salvador',x,d,na_areia(x,d)[0],-14.)
        for s in (-1,1):
            for t in (-1,1):
                g.tube((s*.2,t*.2,-.05),(s*.13,t*.13,.62),.017,'Branco',n=4)
        g.box(0.,0.,.64,.36,.36,.035,'Encarnado')
        g.box(0.,.17,.79,.34,.025,.3,'Encarnado')
        banhista(g.child(0.,.02,.65),rng,'sit',.32)
        g.tube((.42,.2,0.),(.42,.2,1.5),.013,'Branco',n=4)
        flamula(*plan_of(g,.43,.2),na_areia(x,d)[0]+1.47,.44,'2f9a58')
    # Wooden bars on stilts below the promenade.
    for d,l,tone in ((-34.6,2.2,'Azul'),(-15.2,2.3,'Branco'),(18.2,1.9,'Encarnado')):
        p = min(muro,key=lambda p: abs(p[1]-d))
        x, e = beside(p,-.78)
        g = Frame('Bares de praia',x,e,chao(*beside(p,.7))-.52,degrees(p[2])+180.)
        z = .5
        for a in (-.46,0.,.46):
            for b in (-.44,.44):
                g.box(a*l,b,.0,.07,.07,.9,'Madeira')
        g.box(0.,0.,z,l,1.05,.05,'Madeira')
        g.box(-.2*l,.12,z+.26,.52*l,.62,.48,'Branco')
        g.box(-.2*l,.1,z+.53,.58*l,.78,.05,'Madeira')
        for i in range(4):
            panel(g,(-.4+.133*i)*l,-.197,z+.28,.11*l,.3,vidros[(3,5,4,3)[i]])
        for s in (-1,1):
            panel(g.child(-.2*l+s*.26*l,.12,0.,90.*s),0.,-.006,z+.28,.4,.3,vidros[3])
        for i in range(3):
            u, v = (.16+.13*i)*l, -.2+.32*(i%2)
            parasol(g.child(u,v,z+.02),.27,tone,'Branco',.44)
            g.box(u+.1,v,z+.16,.16,.16,.02,'Branco')
            pessoa(g.child(u-.1,v-.05,z+.02,rng.uniform(0.,360.)),rng,.28)
        for b in (-.51,.51):
            g.box(0.,b,z+.17,l,.015,.02,'Branco')
            for i in range(9):
                g.tube(((i/8-.5)*l,b,z),((i/8-.5)*l,b,z+.17),.008,'Branco',n=3)
        glow(g,'Bar da praia',(.1*l,-.4,z+.42),7.,.12,'ffc27c')
        g.tube((-.47*l,.46,z),(-.47*l,.46,z+1.15),.014,'Branco',n=4)
        flamula(*plan_of(g,-.465*l,.46),chao(*beside(p,.7))-.52+z+1.12,.42,('2467ab','d3271f','e9b63a')[(-34.6,-15.2,18.2).index(d)])
    f = Frame('Surfistas')
    for d,r in ((-33.4,4.3),(-28.2,2.5),(-24.6,6.8),(-20.4,4.4),(-14.8,6.7),(-9.6,4.4),(-4.4,6.8),(.8,4.4),(6.6,6.8),(12.,4.4)):
        x = across(beira,d)-r-.1
        surfista(f.child(x,d,mar(d)+.14,rng.uniform(-25.,30.)),rng,.84*float(tamanho(d)))
    for _ in range(26):                                                       # waiting behind the break
        d = rng.uniform(-34.,14.)
        k = .8*float(tamanho(d))
        g = f.child(across(beira,d)-rng.uniform(7.4,11.4),d,mar(d)+.03,rng.uniform(-40.,40.)+180.)
        g.lump(0.,0.,0.,.34*k,.08*k,.03,rng.choice(pranchas),n=8,bands=2)
        g.tube((-.14*k,0.,.02),(.05*k,0.,.18*k),.045*k,'Azul escuro',.05*k,n=6)
        g.lump(.075*k,0.,.235*k,.034*k,.034*k,.04*k,rng.choice(('Cabelo','Cabelo claro')),n=6,bands=2)
    # Kites, held from the beach.
    g = Frame('Papagaios')
    for x,d,dx,dd,h,tones in ((-2.2,-26.4,-1.6,1.4,2.5,('Encarnado','Amarelo')),(-5.8,6.,-1.9,2.6,3.1,('Azul','Laranja')),(-6.4,-9.4,-2.4,2.,2.7,('Rosa forte','Amarelo'))):
        z = na_areia(x,d)[0]
        pessoa(folk.child(x,d,z,rng.uniform(100.,200.)),rng,.34*float(tamanho(d)))
        papagaio(g.child(x+dx,d+dd,z+h,rng.uniform(-20.,20.)),rng,tones)
        corda(g,(x,d,z+.3),(x+dx,d+dd,z+h+.06),.006,'Branco')


def flamula(x, d, z, w, tone, turn=-.25, tall=.64):
    """A plain flag that flies in the wind."""
    cols, rows = 12, 6
    b, points = city_parts(), []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            points.append((w*(.942+.024*curl)*u,.138*w*u*curl,-w*(v*tall+u*(.104+.082*curl))))
    b.add(points,[(i*(rows+1)+j,i*(rows+1)+j+1,(i+1)*(rows+1)+j+1,(i+1)*(rows+1)+j) for i in range(cols) for j in range(rows)],tone)
    ob = b.draw('Bandeirolas',x,d,z,turn)
    ob['breeze'] = 1.


# --- Boats and gulls -----------------------------------------------------------------------------------

def casco(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madeira'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),(.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Obra viva',paint,paint,stripe,stripe,'Madeira')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def pano(f, a, b, c, belly, mat, n=5, band=None):
    """A sail between tack, clew and head, seen from both sides."""
    rows = []
    for j in range(n+1):
        t = j/n
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+belly[k]*q for k in range(3)))
        rows.append(row)
    for j in range(n):
        for i in range(n):
            quad = [rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
            quad = quad[:3] if j == n-1 else quad
            p, q, r = (f.p(*v) for v in quad[:3])
            f.face(quad if (q-p).cross(r-p).dot(xyz(0.,-1.,.3)) > 0. else quad[::-1],band if band and j == 1 else mat)


def veleiro(f, l, band, wind=1.):
    """A yacht under full sail."""
    casco(f,l,.25*l,'Branco',band,.8,True)
    f.box(-.02*l,0.,.12*l,.3*l,.14*l,.05*l,'Branco')
    m = 1.34*l
    f.tube((.08*l,0.,.1*l),(.05*l,.05*l*wind,m),.01*l,'Inox',.006*l,n=4)
    f.tube((.08*l,0.,.22*l),(-.4*l,.07*l*wind,.24*l),.011*l,'Inox',n=4)
    pano(f,(.06*l,0.,.26*l),(-.39*l,.08*l*wind,.27*l),(.045*l,.05*l*wind,.99*m),(0.,.09*l*wind,0.),'Pano',4,band)
    pano(f,(.5*l,0.,.16*l),(.02*l,.13*l*wind,.22*l),(.09*l,.04*l*wind,.9*m),(0.,.08*l*wind,0.),'Pano',4)


def atracado(f, l, band, rng):
    """A yacht at its berth, sails furled."""
    prism(f,[(-.5*l,-.13*l),(.12*l,-.15*l),(.36*l,-.09*l),(.52*l,0.),(.36*l,.09*l),(.12*l,.15*l),(-.5*l,.13*l)],-.02*l,.13*l,rng.choice(('Branco','Branco','Branco','Azul escuro')),'Branco')
    f.box(-.02*l,0.,.165*l,.38*l,.17*l,.07*l,'Vidro escuro')
    h = l*rng.uniform(1.25,1.5)
    f.tube((.08*l,0.,.13*l),(.08*l,0.,h),.016*l,'Inox',.01*l,n=3)
    f.tube((.08*l,0.,.27*l),(-.38*l,0.,.28*l),.03*l,band,n=4)


def traineira(f, l, paint, stripe):
    """A fishing boat with its wheelhouse forward and the net piled up astern."""
    casco(f,l,.36*l,paint,stripe,1.2,True)
    f.box(.1*l,0.,.25*l,.24*l,.2*l,.22*l,'Branco')
    f.box(.12*l,0.,.3*l,.22*l,.208*l,.07*l,'Vidro escuro')
    f.box(.1*l,0.,.37*l,.3*l,.24*l,.02*l,stripe)
    f.tube((-.04*l,0.,.34*l),(-.04*l,0.,.78*l),.014*l,'Branco',n=4)
    f.tube((-.04*l,0.,.5*l),(-.4*l,0.,.62*l),.01*l,'Branco',n=4)
    f.lump(-.3*l,0.,.13*l,.13*l,.11*l,.08*l,'Turquesa',n=8,bands=4)
    for i in range(5):
        f.lump((-.36+.05*i)*l,(-.08+.04*(i%3))*l,.2*l,.024*l,.024*l,.02*l,'Laranja',n=5,bands=2)
    f.lump(-.04*l,0.,.8*l,.02*l,.02*l,.02*l,'Luz de popa',n=5,bands=2)


def lancha(f, l, paint):
    """The launch of the pilots."""
    casco(f,l,.32*l,paint,'Branco',.9,True)
    f.box(.02*l,0.,.2*l,.36*l,.2*l,.16*l,'Branco')
    f.box(.05*l,0.,.23*l,.34*l,.206*l,.06*l,'Vidro escuro')
    f.box(0.,0.,.29*l,.4*l,.23*l,.02*l,paint)
    f.tube((-.05*l,0.,.3*l),(-.05*l,0.,.5*l),.01*l,'Branco',n=4)


def gaivota(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Branco',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Cinza')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Branco',n=5,bands=2)


def cargueiro(f, l, hull, rng, boxes=False):
    """A ship waiting for its berth."""
    w = .15*l
    casco(f,l,w,hull,hull,.62,True,'Cinza escuro')
    z = .07*l
    if boxes:
        for i in range(9):
            for j in range(3):
                for k in range(rng.choice((2,3,3))):
                    f.box((-.2+.066*i)*l,(j-1.)*.29*w,z+(k+.5)*.024*l,.06*l,.27*w,.0225*l,rng.choice(('Encarnado','Azul','Verde','Laranja','Cinza','Azul claro','Branco','Amarelo')))
    else:
        for i in range(5):
            f.box((-.14+.12*i)*l,0.,z+.012*l,.1*l,.7*w,.03*l,'Obra viva')
        for i in range(4):
            f.tube(((-.08+.12*i)*l,0.,z),((-.08+.12*i)*l,0.,z+.1*l),.008*l,'Amarelo',n=4)
            f.tube(((-.08+.12*i)*l,0.,z+.05*l),((-.02+.12*i)*l,0.,z+.09*l),.005*l,'Amarelo',n=3)
    f.box(-.35*l,0.,z+.07*l,.1*l,.86*w,.14*l,'Branco')
    for k in range(4):
        f.box(-.35*l,0.,z+(.03+.03*k)*l,.102*l,.8*w,.011*l,vidros[(3,4,5,0)[k]])
    f.box(-.43*l,0.,z+.06*l,.04*l,.3*w,.13*l,'Azul')
    f.lump(-.35*l,0.,z+.16*l,.01*l,.01*l,.01*l,'Luz de popa',n=5,bands=2)
    f.lump(.46*l,0.,z+.05*l,.01*l,.01*l,.01*l,'Luz de popa',n=5,bands=2)


def barcos(rng):
    """Everything under way. The wakes are drawn by the sea from the same list."""
    def at(what, name):
        x, d, turn, l, _ = rota[what]
        return Frame(name,x,d,mar(d)+.01,turn), l
    traineira(*at('traineira','Traineira'),'Verde','Branco')
    lancha(*at('piloto','Lancha dos pilotos'),'Laranja')
    f, l = at('graneleiro','Navio ao largo • 1')
    cargueiro(f,l,'Obra viva',rng)
    f, l = at('cargueiro','Navio ao largo • 2')
    cargueiro(f,l,'Azul escuro',rng,True)
    for i in range(5):
        f, l = at('vela %d'%i,'Veleiros')
        veleiro(f,l,('Azul','Encarnado','Verde','Azul escuro','Laranja')[i],-1. if rota['vela %d'%i][2] > 90. else 1.)
    for i,tones in enumerate((('Laranja','Branco'),('Turquesa','Amarelo'),('Encarnado','Branco'))):
        f, l = at('kite %d'%i,'Kitesurf')
        surfista(f,rng,.9,'Encarnado' if i == 1 else 'Azul escuro')
        up = (1.5 if i%2 else -1.3,1.,2.2+.2*i)
        asa(f.child(*up,turn=-rota['kite %d'%i][2]),1.15,tones)
        for s in (-.45,.45):
            corda(f,(.1,.12,.3),(up[0]+s,up[1],up[2]+.12),.004,'Branco')
    f = Frame('Gaivotas')
    x, d, turn, l, _ = rota['traineira']
    for _ in range(9):                                                             # they follow the catch
        gaivota(f.child(x-cos(radians(turn))*rng.uniform(.4,2.2)+rng.uniform(-.6,.6),d-sin(radians(turn))*rng.uniform(.4,2.2)+rng.uniform(-.6,.6),mar(d)+rng.uniform(.8,2.),rng.uniform(0.,360.)),.36,rng.uniform(-.12,.12))
    for x,d,z in ((-9.6,-17.4,1.8),(-10.3,-16.2,2.3),(-9.,-18.6,1.4),(-7.4,-34.2,2.2),(-8.3,-33.2,2.7),(6.2,-20.,2.2),(-11.4,8.8,2.6),(-10.6,9.8,2.1),(-3.4,29.,2.)):
        gaivota(f.child(x,d,z,rng.uniform(0.,360.)),.44*float(tamanho(d)),rng.uniform(-.12,.12))


# --- The town --------------------------------------------------------------------------------------

frentes = curve([(9.3,-3.2),(8.3,-.6),(7.7,3.4),(7.5,8.),(7.7,14.),(8.1,20.),(8.6,26.),(9.2,31.)],.25)                       # the line of the houses along the avenue
estilos = {'varandas': ('Cal','Branco','Guarda de vidro'), 'tijolo': ('Tijolo','Cal','Cal'), 'claro': ('Tijolo claro','Cal','Guarda de vidro'), 'azul': ('Azulejo azul','Branco','Ferro'), 'verde': ('Azulejo verde','Branco','Ferro'),
           'betão': ('Betão claro','Betão','Guarda de vidro'), 'pedra': ('Granito','Branco','Guarda de vidro'), 'creme': ('Creme','Cal','Cal')}


def fachada(e, m, floors, kind, rng, s, g, main):
    """One side of a block: shops under awnings, then balconies, loggias or a grid of concrete."""
    tone, trim, guard = estilos[kind]
    k = s/.5
    bays = max(2,round(m/(.52*k)))
    step = m/bays
    at = lambda i: m*((i+.5)/bays-.5)
    n = max(2,round(m/(.7*k)))
    for i in range(n):
        x = m*((i+.5)/n-.5)
        panel(e,x,-.012,.48*g,m/n*.84,.8*g,vidros[rng.choice((0,3,3,4,5))])
        if main and rng.random() < .5:
            a = m/n*.44
            e.shape([(x-a,-.002,.92*g),(x+a,-.002,.92*g),(x+a,-.3*k,.7*g),(x-a,-.3*k,.7*g),(x+a,-.3*k,.62*g),(x-a,-.3*k,.62*g)],[(0,3,2,1),(3,5,4,2)],rng.choice(('Encarnado','Azul','Verde','Cal','Laranja','Azul escuro')))
    if main:
        e.box(0.,-.03*k,g-.025*k,m+.02,.1*k,.05*k,trim)
    for j in range(floors):
        z = g+s*j
        if main and kind in ('varandas','claro','pedra'):                           # balconies right across the front
            e.box(0.,-.12*k,z+.015*k,m*.96,.26*k,.045*k,trim)
            e.box(0.,-.243*k,z+.12*k,m*.96,.014*k,.165*k,guard)
            for i in range(bays):
                panel(e,at(i),-.012,z+.215*k,step*.76,.35*k,vidro(rng))
                if rng.random() < .14:
                    e.box(at(i),-.17*k,z+.37*k,step*.84,.17*k,.03*k,rng.choice(('Laranja','Verde','Cal','Azul claro','Branco')))
            for i in range(0,bays+1,2):
                e.box(m*.955*(i/bays-.5),-.12*k,z+.235*k,.03*k,.23*k,s-.04*k,trim)
        elif main and kind == 'betão':                                              # a deep grid
            e.box(0.,-.08*k,z+.012*k,m,.17*k,.05*k,trim)
            for i in range(bays):
                panel(e,at(i),-.012,z+.255*k,step*.8,.38*k,vidro(rng))
                if rng.random() < .3:
                    panel(e,at(i)-step*.2,-.03*k,z+.255*k,step*.38,.4*k,'Madeira')
            for i in range(bays+1):
                e.box((m-.05*k)*(i/bays-.5),-.076*k,z+.27*k,.05*k,.156*k,s-.05*k,trim)
        elif main:
            for i in range(bays):
                if i%3 == 1 and (j or kind in ('tijolo','creme')):
                    e.box(at(i),-.1*k,z+.015*k,step*1.1,.21*k,.04*k,trim)
                    e.box(at(i),-.2*k,z+.12*k,step*1.1,.014*k,.17*k,guard)
                    panel(e,at(i),-.012,z+.22*k,step*.8,.36*k,vidro(rng))
                else:
                    e.box(at(i),-.012,z+.25*k,.31*k,.026,.33*k,trim)
                    panel(e,at(i),-.029,z+.25*k,.24*k,.26*k,vidro(rng))
                    e.box(at(i),-.02*k,z+.075*k,.35*k,.06*k,.024*k,trim)
        else:
            for i in range(0,bays,2 if bays > 4 else 1):
                if rng.random() < .8:
                    panel(e,at(i),-.008,z+.25*k,.2*k,.26*k,vidro(rng))
            if kind in ('tijolo','pedra','betão'):
                e.box(0.,-.004,z+.014*k,m*.998,.014,.045*k,trim)


def predio(f, w, l, floors, kind, rng, s=.5):
    """A block of flats, its front at d = 0 towards -d."""
    tone, trim, guard = estilos[kind]
    k, g = s/.5, 1.24*s
    top = g+s*floors
    f.box(0.,l*.5,top*.5-.1,w,l,top+.2,tone)
    for x,d,a,m in ((0.,0.,0.,w),(w*.5,l*.5,90.,l),(-w*.5,l*.5,-90.,l)):
        e = f.child(x,d,0.,a)
        if frente(e):
            fachada(e,m,floors,kind,rng,s,g,a == 0.)
    for x,d,a,b in ((0.,.03*k,w+.01,.06*k),(0.,l-.03*k,w+.01,.06*k),(-w*.5+.03*k,l*.5,.06*k,l-.12*k),(w*.5-.03*k,l*.5,.06*k,l-.12*k)):
        f.box(x,d,top+.085*k,a,b,.17*k,trim)
    f.box(0.,l*.5,top+.006,w-.12*k,l-.12*k,.03,'Terraço')
    z = top
    if floors > 4 and rng.random() < .65:                                        # the top floor stands back
        a, b = .8*w, .56*l
        f.box(0.,.58*l,top+.23*k,a,b,.44*k,tone if kind != 'azul' else 'Cal')
        f.box(0.,.56*l,top+.465*k,a+.12*k,b+.2*k,.045*k,trim)
        n = max(2,round(a/(.5*k)))
        for i in range(n):
            panel(f,a*((i+.5)/n-.5),.3*l-.008,top+.23*k,a/n*.72,.3*k,vidro(rng,True))
        z = top+.48*k
    x = rng.uniform(-.22,.22)*w
    f.box(x,.66*l,z+.17*k,.42*k,.42*k,.36*k,trim)
    f.box(x,.66*l,z+.365*k,.48*k,.48*k,.03*k,'Betão')
    for i in range(rng.choice((1,2,3))):
        f.box((-.36+.2*i)*w*(1 if x > 0. else -1),.8*l,z+.06*k,.15*k,.13*k,.13*k,'Inox')
    if rng.random() < .5:
        for i in range(3):                                                         # solar panels
            u = (.08+.13*i)*w*(1 if x < 0. else -1)
            f.face([(u-.05*w,.52*l,z+.05*k),(u+.05*w,.52*l,z+.05*k),(u+.05*w,.52*l+.2*k,z+.17*k),(u-.05*w,.52*l+.2*k,z+.17*k)],'Azul escuro')
    f.tube((x,.66*l,z+.36*k),(x,.66*l,z+.9*k),.011*k,'Ferro',n=3)
    for i in range(3):
        f.tube((x-.13*k,.66*l,z+(.66+.08*i)*k),(x+.13*k,.66*l,z+(.66+.08*i)*k),.008*k,'Ferro',n=3)
    return top


def quarteiroes(rng):
    """Matosinhos Sul: flats where the canneries stood, in rows across the view and along the ring road."""
    looks = ['varandas','tijolo','pedra','betão','creme','claro','azul','varandas','verde','tijolo','pedra','varandas','claro','betão','creme']
    count = [0]
    ring = [p[:2] for p in circunvalacao]
    def row(points, turn, floors, s, gap=1.):
        """Houses side by side in groups on one walk. points gives the middle of the front for a distance along the row."""
        t = 0.
        while True:
            widths = [rng.uniform(1.95,2.8)*s/.5 for _ in range(rng.choice((2,2,3)))]
            whole = sum(widths)
            x, d, a = points(t+.5*whole)
            if x > lens.reach(d)+1.:
                return
            t += whole+gap
            l = rng.uniform(2.05,2.4)*s/.5
            f = Frame('Quarteirões • %02d'%count[0],x,d,chao(x,d)+.02,a)
            corner = [plan_of(f,u,0.) for u in (-.5*whole,.5*whole)]
            if turn is not None and min(longe(*p,ring) for p in corner) < 5.8:
                continue
            if not any(visto(*p,3.,1.5) for p in corner):
                continue
            count[0] += 1
            f.box(0.,.5*l-.12,.01,whole+.5,l+.75,.1,'Passeio')
            u = -.5*whole
            for w in widths:
                n = rng.choice(floors)
                kind = looks[count[0]*3%len(looks)] if w is widths[0] else rng.choice(looks)
                predio(f.child(u+.5*w,rng.choice((0.,0.,.09)),.06),w-.004,l-rng.choice((0.,.16)),n,kind,rng,s)
                u += w
            ocupado.append((*plan_of(f,0.,.5*l),.5*hypot(whole,l)))
    def along(t):
        """The front of the houses on the ring road."""
        i = min(len(circunvalacao)-1,int(t/.4)+9)
        p = circunvalacao[i]
        return (*beside(p,-2.45),degrees(p[2]))
    row(along,None,(7,7,8,8,9),.5,.9)
    for d0,s,floors in ((-6.6,.5,(6,7,8)),(-2.,.5,(6,7,8,10)),(2.6,.5,(6,6,7,8)),(7.2,.47,(5,6,7)),(11.8,.43,(5,5,6,7)),(16.2,.39,(4,5,5,6))):
        x0 = across(frentes,d0)+.1
        row(lambda t: (x0+t*cos(radians(-8.)),d0+t*sin(radians(-8.)),-8.),-8.,floors,s,.95)


def praceta(rng):
    """The little square beside the roundabout: slabs, trees in a grid, benches and a kiosk."""
    f = Frame('Praceta')
    ring = [volta(borda+.62,radians(a)) for a in range(12,44,4)]
    loop = [(8.15,-1.72),(10.35,-3.06),(10.9,-2.6),(10.75,1.2),(8.3,1.62),(7.,1.98)]+ring[::-1]
    prism(f,loop,-.12,.075,'Lajedo','Calçada')
    for x,d in ((8.75,-1.2),(9.75,-1.8),(10.35,-.75),(9.2,.05),(10.2,.45),(8.45,.85)):
        f.box(x,d,.08,.42,.42,.02,'Terra batida')
        arvore(x,d,rng.uniform(1.15,1.4),rng,'Plátano','Crown clusters • praceta',5,.1)
        ocupado.append((x,d,.4))
    for x,d,turn in ((9.25,-1.05,60.),(8.75,.4,-20.),(9.75,-.45,100.)):
        e = f.child(x,d,.075,turn)
        e.box(0.,0.,.1,.62,.17,.035,'Madeira')
        for u in (-.22,.22):
            e.box(u,0.,.045,.06,.14,.09,'Granito escuro')
    e = f.child(7.75,.95,.075,24.)                                                     # the kiosk
    lathe(e,[(0.,.27),(.42,.27),(.44,.4),(.47,.4),(.66,.07),(.74,.03)],'Verde',8)
    for i in range(8):
        w = e.child(turn=45.*i)
        if frente(w):
            panel(w,0.,-.255,.25,.17,.24,vidros[5])
    for u,v,tone in ((.75,-.2,'Encarnado'),(.7,.42,'Verde')):
        parasol(e.child(u,v,0.),.3,tone,'Branco',.46)
        e.box(u+.12,v,.14,.18,.18,.02,'Branco')
        pessoa(e.child(u-.14,v-.06,0.,rng.uniform(0.,360.)),rng,.29)
    glow(f,'Quiosque',(7.6,.5,.62),6.,.1,'ffd29a')
    folk = Frame('Passeantes')
    for _ in range(12):
        x, d = rng.uniform(8.1,10.4), rng.uniform(-1.5,1.2)
        if livre(x,d,.2):
            pessoa(folk.child(x,d,.08,rng.uniform(0.,360.)),rng)
    # Parked cars and a bus shelter on the side of the ring road.
    cars = Frame('Automóveis')
    for i in range(5):
        carro(cars.child(11.45,-1.9+.66*i,chao(11.45,-1.9)+.02,2.),.8,rng.choice(tintas),False,False)
    e = f.child(9.55,-3.02,.0,-32.)
    for u in (-.5,.5):
        e.tube((u,.12,0.),(u,.12,.44),.014,'Ferro',n=4)
    e.box(0.,.13,.25,1.,.012,.3,'Guarda de vidro')
    e.box(0.,0.,.455,1.14,.36,.025,'Branco')
    e.box(0.,.06,.13,.7,.1,.03,'Madeira')


def jardins(rng):
    """The strip of green along the avenue and the city park between the two roads."""
    f = Frame('Jardins da avenida')
    way = [p for p in avenida if 3.2 < p[1] < 13.4]
    ribbon(f,way,1.5,2.75,.1,'Relvado')
    for r in (1.5,2.75):
        lancil(f,way,r,-.05,.1)
    for n,p in enumerate(way[2::4]):
        x, d = beside(p,2.1)
        arvore(x,d,rng.uniform(.85,1.15),rng,'Metrosídero','Crown clusters • avenida',4)
    for n,p in enumerate([p for p in avenida if 14. < p[1] < 30.][::5]):
        x, d = beside(p,1.1)
        arvore(x,d,.8*float(tamanho(d)),rng,'Metrosídero','Crown clusters • avenida',3)
    f = Frame('Caminhos do parque')
    for k,line in enumerate(trilhos):
        way = [p for p in curve(line,.45) if longe(*p[:2],via) > 1.5 and longe(*p[:2],circunvalacao) > 1.8]
        for r in (-.24,0.):
            ribbon(f,way,r,r+.24,.035+.005*k,'Terra batida')
    # A bed of flowers in the corner between the promenade, the roundabout and the road along the sea.
    f, g = Frame('Canteiro'), Frame('Terrace flowers • canteiro')
    loop = [(-.35,-9.55),(1.05,-9.2),(1.2,-11.35)]
    prism(f,loop[::-1] if (loop[1][0]-loop[0][0])*(loop[2][1]-loop[0][1])-(loop[1][1]-loop[0][1])*(loop[2][0]-loop[0][0]) < 0. else loop,-.1,.15,'Lajedo','Relvado')
    for _ in range(170):
        a, b = sorted((rng.random(),rng.random()))
        u, v, w = .06+.82*a, .06+.82*(b-a), .06+.82*(1.-b)
        x, d = [u*loop[0][i]+v*loop[1][i]+w*loop[2][i] for i in (0,1)]
        g.lump(x,d,.18,.055,.055,.04,('Encarnado','Branco')[int(3.2*(d+.35*x)) % 2],rng,n=5,bands=2)
    # The lake with its reeds.
    a, b, l, w, turn = lago
    t = radians(turn)
    f = Frame('Lago do parque')
    ring = []
    for i in range(56):
        q = 2*pi*i/56
        u = 1.12*l*cos(q)
        v = 1.12*w*sin(q)*(1.+.3*sin(1.1*u+.6))
        ring.append((a+u*cos(t)-v*sin(t),b+u*sin(t)+v*cos(t)))
    z = mar(-18.)+solo-.13
    f.shape([(a,b,z)]+[(x,d,z) for x,d in ring],[(0,1+i,1+(i+1)%56) for i in range(56)],'Lago')
    tufts = Frame('Crown clusters • juncos')
    for _ in range(46):
        q = rng.uniform(0.,2*pi)
        u = l*1.07*cos(q)
        v = 1.07*w*sin(q)*(1.+.3*sin(1.1*u+.6))
        x, d = a+u*cos(t)-v*sin(t), b+u*sin(t)+v*cos(t)
        g = tufts.child(x,d,chao(x,d)+.02)
        first = len(g.parts.faces)
        g.spray(0.,0.,.08,.09,.07,.16,'Mato %d'%rng.choice((3,4,4,5)),rng,n=4)
        g.finish_crown(first)
    ducks = Frame('Patos')
    for _ in range(11):
        u, v = rng.uniform(-.7,.7)*l, rng.uniform(-.5,.5)*w
        x, d = a+u*cos(t)-v*sin(t), b+u*sin(t)+v*cos(t)
        g = ducks.child(x,d,z+.03,rng.uniform(0.,360.))
        g.lump(0.,0.,0.,.085,.045,.04,rng.choice(('Branco','Branco','Bronze')),n=6,bands=2)
        g.lump(.075,0.,.06,.026,.022,.026,'Verde',n=5,bands=2)
    n = 0
    for _ in range(7000):
        if n > 150:
            break
        d = -50.+45.*rng.random()
        x = rng.uniform(5.,30.)
        if not visto(x,d,1.5,1.5) or relvas(np.array(x),np.array(d)) < .93 or float(lagoa(np.array(x),np.array(d))) < .55 or not livre(x,d,.36):
            continue
        if min(longe(x,d,line) for line in trilhos) < .55:
            continue
        grove = float(bd._noise(np.array([.17*x]),np.array([.17*d]),33)[0])
        if grove < .46 and rng.random() < .88:                                      # the open lawns
            continue
        n += 1
        if grove > .55:
            pinheiro(x,d,rng.uniform(1.5,2.2),rng,'Pinus pinea • parque',5)
            ocupado.append((x,d,.4))
        else:
            arvore(x,d,rng.uniform(1.,1.65),rng,rng.choice(('Plátano','Plátano','Mato')),'Crown clusters • parque',5)
            ocupado.append((x,d,.34))
    folk = Frame('Passeantes do parque')
    for line in trilhos:
        for i in range(2,len(line)-1,3):
            x, d = line[i]
            if rng.random() < .55 and visto(x,d):
                x, d = x+rng.uniform(-.2,.2), d+rng.uniform(-.2,.2)
                pessoa(folk.child(x,d,chao(x,d)+.01,rng.uniform(0.,360.)),rng)
    rugs = 0
    for _ in range(900):                                                           # picnics on the lawns
        x, d = rng.uniform(6.,27.), rng.uniform(-46.,-9.)
        if rugs > 22 or not visto(x,d) or relvas(np.array(x),np.array(d)) < .96 or float(lagoa(np.array(x),np.array(d))) < .8 or not livre(x,d,.5) or min(longe(x,d,line) for line in trilhos) < .5:
            continue
        rugs += 1
        ocupado.append((x,d,.3))
        g = folk.child(x,d,chao(x,d)+.012,rng.uniform(0.,360.))
        g.box(0.,0.,.012,.5,.4,.016,rng.choice(panos))
        for u,v,turn in ((-.12,.06,200.),(.13,-.02,20.)):
            banhista(g.child(u,v,.02,turn),rng,'sit',.34)
    lamps = Frame('Candeeiros do parque')
    for x,d in ((11.5,-22.4),(14.6,-29.6),(20.4,-20.2),(10.2,-32.4),(20.4,-32.2)):
        if visto(x,d):
            candeeiro(lamps.child(x,d,chao(x,d)),1.05,16.,1,'Parque da Cidade')


def cidade():
    """Matosinhos behind the seafront, down to the fishing harbour, and Leça on the other side of the docks."""
    t = bd.City('Matosinhos',1853,near=14.,far=39.,top=.424,level=0.,turn=-.14,shrink=.6,cell=(4.,3.2),storey=.38,pitch=.27,street=.42,haze=(.03,.15),start=18.4)
    t.ground = lambda x,d: chao(x,d)+.02
    t.put(bd.church(2.2,2,wall='f6f1e6',trim='stone',roof='redtile',cap='stone',head='dome'),17.6,27.4,-.5,name='Bom Jesus de Matosinhos',flood=.3)
    for x,d,r in ocupado:
        if d > 11.:
            t.reserve(x,d,1.5*r,1.5*r,0.)
    t.reserve(11.2,36.2,5.2,3.,0.)
    for x in (13.4,16.6,19.8):
        t.reserve(x,38.8,1.8,2.,0.)
    def ashore(x, d):
        return x > across(frentes,min(31.,d))+.15 and d < 38.4 and (d < 32.4 or x > 9.2)
    def kinds(x, d):
        n = float(bd._noise(np.array([.21*x]),np.array([.24*d]),77)[0])
        return 'old' if x*lens.scale(d) < 9.8 or d > 27. or n < .42 else 'estate' if n > .66 else 'quarter'
    t.fill(kinds,walls=('faf6ec','f5efe2','f8f3e8','efe3cb','e7c9a2','c9d8dc','b9cfc4','d79a7c'),roofs=('c0643f','b45a3a','cf7a50','a9553a','b9674a'),roof=('hip','flat','flat'),old=('hip','gabled','hip'),
           rise=.2,floors=(2,3,3,4),slabs=(5,6,7),where=ashore,fit=True,parks=0.,squares=0.,lamps=4,lit=.44,leafy=.4,trees=('3f5f3c','4f7347','688b50','365239'),lawn='8a9a5e',paving='b7aea2')
    t.stats()
    t = bd.City('Leça da Palmeira',1893,near=47.,far=71.,top=.4065,level=0.,turn=.16,shrink=.74,cell=(3.1,2.6),storey=.27,pitch=.2,street=.3,haze=(.14,.3),start=48.2)
    t.ground = lambda x,d: chao(x,d)+.015
    for x,d,w,l in ((.9,57.8,2.,1.8),(-.7,65.4,2.4,2.4),(15.6,68.,9.4,5.4),(20.,66.,6.,8.)):
        t.reserve(x,d,w,l,0.)
    t.fill(('old','villas','old','villas'),walls=('faf6ec','f5efe2','f8f3e8','efe3cb','f3e6cc','e6bfa2','cfdde0'),roofs=('c0643f','b45a3a','cf7a50','a9553a'),roof=('hip','flat'),old=('hip','gabled','hip'),
           rise=.2,floors=(2,2,3,3),slabs=(4,5),where=lambda x,d: fundo(x,d) > 1.5 and (d > 48.6 or x < .8) and d < 70.8,fit=True,parks=.04,squares=0.,lamps=3,lit=.4,leafy=.6,pines=.4,trees=('3f5f3c','4f7347','688b50'),lawn='8a9a5e',paving='bdb3a4')
    t.stats()


# --- The port of Leixões ----------------------------------------------------------------------------

def quebra_mar(rng):
    """The south breakwater: blocks towards the open sea, the crest wall with its walk, the road and the berth behind."""
    f = Frame('Molhe sul')
    at = lambda p,r,z: (*beside(p,r),mar(beside(p,r)[1])+z)                                # it falls with the sea, or its far edge would hide the ship
    for p,q in zip(molhe,molhe[1:]):
        for r0,r1,z0,z1,mat,cap in ((-.62,-.34,-.7,.76,'Muro do molhe','Granito'),(-.34,1.55,-.7,.4,'Muro do molhe','Pavimento do cais'),(1.55,1.66,-.7,.44,'Granito','Lajedo')):
            f.face([at(q,r0,z0),at(p,r0,z0),at(p,r0,z1),at(q,r0,z1)],mat)
            f.face([at(p,r1,z0),at(q,r1,z0),at(q,r1,z1),at(p,r1,z1)],mat)
            f.face([at(p,r1,z1),at(q,r1,z1),at(q,r0,z1),at(p,r0,z1)],cap)
    for p,wide in ((molhe[0],0.),(molhe[-1],1.)):                                    # the round head
        if wide:
            g = f.child(*beside(p,.5),mar(p[1]))
            lathe(g,[(-.7,1.5),(.5,1.3),(.52,1.34),(.6,1.34)],'Muro do molhe',20)
            lathe(g,[(.6,.36),(.72,.36),(.74,.2),(1.7,.16),(1.72,.24),(1.78,.24)],'Branco',12)
            lathe(g,[(1.78,.1),(1.94,.1)],'Luz verde',8)
            lathe(g,[(1.94,.14),(2.04,.03)],'Verde',8)
    g = Frame('Enrocamento')
    for i,p in enumerate(molhe[2:]):
        for r,z,k in ((-.86,.46,2),(-1.12,.32,2),(-1.42,.16,2),(-1.72,-.0,1)):
            for _ in range(k):
                x, d = beside(p,r+rng.uniform(-.16,.16))
                b = g.child(x+rng.uniform(-.16,.16),d,mar(d)+z+rng.uniform(-.07,.07),rng.uniform(0.,360.))
                s = rng.uniform(.2,.32)
                mat = rng.choice(('Enrocamento','Enrocamento claro','Enrocamento')) if z > .1 else 'Enrocamento molhado'
                if rng.random() < .55:                                             # a concrete cube, thrown in anyhow
                    a, c = rng.uniform(-.5,.5), rng.uniform(-.5,.5)
                    top = [(u*s*.5-c*s*.2*w,v*s*.5+a*s*.2*w,w*s*.5+(a*v+c*u)*s*.5) for w in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    b.shape(top,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
                else:
                    b.lump(0.,0.,0.,.62*s,.5*s,.46*s,mat,rng,n=6,bands=3)
    lamps, folk, cars = Frame('Candeeiros do molhe'), Frame('Passeantes do molhe'), Frame('Automóveis do molhe')
    for i,p in enumerate(molhe):
        k = float(tamanho(p[1]))
        if i%9 == 5:
            x, d = beside(p,-.2)
            candeeiro(lamps.child(x,d,mar(d)+.4,degrees(p[2])+180.),1.35*k,8. if i%27 == 5 else 0.,1,'Molhe sul')
        if i%3 == 1 and -13. < p[0]:
            x, d = beside(p,rng.uniform(-.56,-.4))
            pessoa(folk.child(x,d,mar(d)+.76,degrees(p[2])+rng.choice((90.,-90.))),rng,.4*k)
    for x in (1.2,-7.8,-9.4,-10.2,-13.):
        p = min(molhe,key=lambda p: abs(p[0]-x))
        y, d = beside(p,.2)
        carro(cars.child(y,d,mar(d)+.41,degrees(p[2])),.8*float(tamanho(d)),rng.choice(tintas),False,False)


def fita(f, keys, side, k=1., mat='Pastilha branca', thick=.12, n=9):
    """A curving band of tiled wall given by (x, d, foot, head), its outer face to the right of the line for side 1."""
    line = [tuple(k*v for v in p) for p in spline(keys,n)]
    turns = [atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip([line[0]]+line[:-1],line[1:]+[line[-1]])]
    rows = []
    for p,a in zip(line,turns):
        out = lambda r: (p[0]+r*side*sin(a),p[1]-r*side*cos(a))
        rows.append([(*out(0.),p[2]),(*out(.05*k),p[3]),(*out(-thick*k),p[3]),(*out(-thick*k),p[2])])
    way = 1 if side > 0 else -1
    for a,b in zip(rows,rows[1:]):
        for i in range(4):
            j = (i+1)%4
            f.face([a[i],b[i],b[j],a[j]][::way],mat)
    for row,w in ((rows[0],-way),(rows[-1],way)):
        f.face(row[::w],mat)


fitas = (((4.6,-.9,0.,.16),(3.2,-1.15,.04,.34),(1.9,-1.25,.1,.5),(.8,-1.42,.16,.6),(-.5,-1.42,.2,.64),(-1.45,-.85,.24,.68),(-1.75,.1,.28,.72),(-1.3,1.,.3,.74)),-1), \
        (((-4.2,.75,.1,.42),(-3.,.35,.3,.7),(-2.1,-.45,.5,.95),(-1.3,-1.15,.66,1.1),(-.2,-1.45,.76,1.18),(.9,-1.22,.84,1.24),(1.6,-.5,.9,1.3),(1.65,.4,.94,1.34),(1.1,1.1,.96,1.36)),1), \
        (((1.7,.6,1.16,1.5),(1.55,-.35,1.2,1.58),(.95,-1.1,1.28,1.68),(0.,-1.34,1.36,1.76),(-.95,-1.08,1.42,1.82),(-1.45,-.35,1.46,1.86),(-1.25,.5,1.48,1.88),(-.5,.95,1.5,1.9)),-1)


def terminal(x, d, turn, k):
    """The cruise terminal: three bands of white tiles that unroll from a drum, one towards the ship, one towards the land and one round the roof."""
    f = Frame('Terminal de cruzeiros',x,d,mar(d)+.4,turn)
    n = 40
    f.shape([(k*(2.35+.0*z)*cos(2*pi*i/n)*(1.+.1*sin(2*pi*i/n)),k*1.72*sin(2*pi*i/n),z) for z in (-1.,.05) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],'Lajedo')
    lathe(f,[(.05,1.16*k),(.62*k,1.2*k),(.64*k,1.3*k),(.72*k,1.3*k),(.74*k,1.18*k),(1.16*k,1.18*k),(1.18*k,1.28*k),(1.26*k,1.28*k),(1.28*k,1.12*k),(1.62*k,1.1*k)],'Vidro do terminal',36,lid=False)
    f.face([(1.12*k*cos(2*pi*i/36),1.12*k*sin(2*pi*i/36),1.62*k) for i in range(36)],'Lajedo')
    for z,h,r in ((.33,.4,1.185),(.95,.32,1.19),(1.45,.26,1.12)):                    # the lit rooms behind
        for i in range(26):
            e = f.child(turn=360.*i/26)
            if frente(e) and i%7 != 6:
                panel(e,0.,-r*k-.006,z*k,.19*k,h*k,vidros[(3,5,4,5,3,4,2)[(3*i+int(9*z))%7]])
    for z,r in ((.68,1.31),(1.22,1.29)):
        lathe(f,[((z-.03)*k,r*k),((z+.03)*k,r*k)],'Branco',36,lid=False)
    for keys,side in fitas:
        fita(f,keys,side,k)
    # The ramp that climbs from the breakwater and the steps of the open-air theatre on the roof.
    for i in range(4):
        r = (.98-.2*i)*k
        f.shape([(r*cos(pi+pi*j/14),r*sin(pi+pi*j/14),1.62*k+.03+z) for z in (0.,.05*(4-i)) for j in range(15)],[(j,j+1,16+j,15+j) for j in range(14)]+[tuple(range(15,30))],'Pastilha branca')
    folk = Random(5)
    for u,v in ((-.3,.4),(.2,.5),(.5,.2),(-.6,.3)):
        pessoa(f.child(u*k,v*k,1.625*k,folk.uniform(0.,360.)),folk,.24)
    for u,v,z,watts,to in ((-2.7,-3.1,.3,60.,(-.8,-.6,.9)),(2.9,-3.1,.3,60.,(.8,-.6,.8)),(0.,-3.3,.3,44.,(0.,-.6,1.2))):
        glow(f,'Terminal de cruzeiros',(u,v,z),watts,.3,'fff0dc',(to[0]*k,to[1]*k,to[2]*k),dawn=.2,evening=.06,dusk=.75)


def paquete(f, l):
    """A cruise ship, bow towards +x: raked bow, tiers of lit balconies, lifeboats, bridge and funnel. No line's name on it."""
    media = .066*l
    last = None
    for u,b,h in ((-.5,.8,.98),(-.46,.94,1.),(-.3,1.,1.),(.2,1.,1.),(.3,.93,1.02),(.38,.72,1.08),(.44,.45,1.16),(.485,.18,1.24),(.52,.01,1.32)):
        rails = [(b*q,z) for q,z in ((.86,-.02*l),(.93,.006*l),(.96,.012*l),(1.,.05*l*h),(1.,.06*l*h))]
        lean = max(0.,u-.3)
        flanks = [[((u-lean*(.34*(1.-min(1.,z/(.06*l)))))*l,s*w*media,z) for w,z in rails] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Obra viva','Azul escuro','Azul escuro','Branco')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Azul claro' if u > .3 else 'Branco')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Azul escuro')
        last = flanks
    step, tall = .0205*l, .06*l
    for k in range(8):
        a, b = -.478+.006*max(0,k-3)*2.2, .335-.004*k-.03*max(0,k-5)
        w, z = media*(1.96 if k else 1.84), tall+step*k
        f.box((a+b)*.5*l,0.,z+step*.5,(b-a)*l,w,step,'Branco')
        f.box((a+b)*.5*l,0.,z+step-.006,(b-a)*l+.05,w+.07,.026,'Branco')
        n = round((b-a)*l/.17)
        for s in (-1,1):
            g = f.child((a+b)*.5*l,s*w*.5,0.,90.+90.*s)
            if not frente(g):
                continue
            if k == 1:
                panel(g,0.,-.004,z+step*.45,(b-a)*l*.94,step*.62,vidros[4])
                for i in range(9):
                    g.lump(((i+.5)/9-.5)*(b-a)*l*.86,-.07,z+step*.42,.026*l,.0062*l,.0066*l,'Laranja',n=8,bands=4)
                    g.box(((i+.5)/9-.5)*(b-a)*l*.86,-.07,z+step*.48,.036*l,.009*l,.0036*l,'Branco')
                continue
            for i in range(n):
                panel(g,((i+.5)/n-.5)*(b-a)*l,-.005,z+step*.46,(b-a)*l/n*.76,step*.6,vidros[(5,3,0,4,2,3,1,4,5,0)[(i*7+3*k+i//9)%10]])
    top = tall+8*step
    f.box(.262*l,0.,tall+6.5*step,.045*l,media*2.36,step*.9,'Branco')
    f.box(-.02*l,0.,top+.012,.22*l,media*1.7,.03,'Madeira')
    f.box(-.01*l,0.,top+.034,.1*l,media*.9,.02,'Turquesa')
    for x,w,h in ((.17,.1,.8),(-.36,.12,.8),(-.17,.05,1.2)):
        f.box(x*l,0.,top+h*step*.5,w*l,media*1.5,h*step,'Branco')
        f.box(x*l,0.,top+h*step,w*l+.06,media*1.56,.03,'Azul claro')
    f.prism([(-.31*l,top),(-.2*l,top),(-.235*l,top+.062*l),(-.315*l,top+.062*l)],-.036*l,.072*l,'Azul')
    f.prism([(-.316*l,top+.062*l),(-.234*l,top+.062*l),(-.24*l,top+.074*l),(-.318*l,top+.074*l)],-.037*l,.074*l,'Preto')
    f.box(-.262*l,0.,top+.034*l,.05*l,.0745*l,.018*l,'Branco')
    f.tube((.2*l,0.,top),(.185*l,0.,top+.075*l),.008*l,'Branco',.004*l,n=6)
    f.box(.192*l,0.,top+.05*l,.012*l,.06*l,.006*l,'Branco')
    for x,r in ((.225,.014),(.13,.018),(-.1,.018)):
        f.lump(x*l,0.,top+step*.8+r*l,r*l,r*l,r*l,'Branco',n=9,bands=5)
    for i in range(27):                                                            # a string of lights along the deck
        f.lump((-.46+.029*i)*l,media*.99,top+.03,.02,.02,.02,'Lanterna',n=4,bands=2)


def trelica(f, a, b, w, h0, h1, n, r, mat):
    """A lattice girder of two walls between two points of the middle of its foot, h0 and h1 high at its ends."""
    a, b = np.array(a), np.array(b)
    way = (b-a)/np.linalg.norm(b-a)
    out = np.array((-way[1],way[0],0.))
    for s in (-.5,.5):
        at = lambda t,up: tuple((a+(b-a)*t+out*s*w+np.array((0.,0.,up*(h0+(h1-h0)*t)))).tolist())
        f.tube(at(0.,0.),at(1.,0.),1.5*r,mat,n=4)
        f.tube(at(0.,1.),at(1.,1.),1.5*r,mat,n=4)
        for i in range(n):
            t, u = i/n, (i+1)/n
            f.tube(at(t,0.),at(t,1.),r,mat,n=3)
            f.tube(at(t,i%2),at(u,1-i%2),r,mat,n=3)
        f.tube(at(1.,0.),at(1.,1.),r,mat,n=3)


def titan(x, d, turn, k):
    """The steam crane of 1885 that set the blocks of the breakwater, restored: a portal on rails, the turning ring and the long lattice jib."""
    mat = 'Ferro velho'
    f = Frame('Titan',x,d,mar(d)+.44,turn)
    for s in (-1,1):
        f.box(0.,s*.46*k,.02,2.6*k,.04*k,.04*k,'Ferro')
        for u in (-.42,.42):
            f.box(u*k,s*.46*k,.09*k,.3*k,.1*k,.1*k,mat)
            f.beam((u*k,s*.46*k,.12*k),(.62*u*k,s*.34*k,.86*k),.07*k,.07*k,mat)
        f.beam((-.4*k,s*.45*k,.2*k),(.3*k,s*.36*k,.8*k),.03*k,.03*k,mat)
        f.beam((.4*k,s*.455*k,.2*k),(-.3*k,s*.355*k,.8*k),.03*k,.03*k,mat)
    f.box(0.,0.,.9*k,.86*k,.84*k,.09*k,mat)
    lathe(f.child(0.,0.,0.),[(.94*k,.36*k),(1.02*k,.36*k),(1.04*k,.4*k),(1.09*k,.4*k)],mat,18)
    g = f.child(0.,0.,1.1*k,7.)
    trelica(g,(0.,0.,0.),(2.9*k,0.,.05*k),.34*k,.46*k,.16*k,11,.014*k,mat)
    trelica(g,(0.,0.,0.),(-1.35*k,0.,.02*k),.34*k,.46*k,.3*k,5,.014*k,mat)
    g.box(-1.02*k,0.,.42*k,.62*k,.46*k,.4*k,'Tijolo claro')                                 # the engine house as counterweight
    g.box(-1.02*k,0.,.64*k,.7*k,.54*k,.05*k,'Cinza escuro')
    g.tube((-1.16*k,0.,.66*k),(-1.16*k,0.,.98*k),.05*k,'Cinza escuro',n=7)
    for u in (-1.18,-.88):
        panel(g,u*k,-.234*k,.42*k,.14*k,.18*k,vidros[3])
    g.box(2.05*k,0.,.24*k,.26*k,.4*k,.09*k,'Encarnado')                                     # the trolley with a block on its chains
    for s in (-1,1):
        g.tube((2.05*k,s*.08*k,.2*k),(2.05*k,s*.05*k,-.42*k),.009*k,'Ferro',n=3)
    g.box(2.05*k,0.,-.52*k,.26*k,.22*k,.2*k,'Betão claro')
    for u,v,z,watts in ((-1.,-1.7,.1,36.),(1.3,-1.5,.1,36.)):
        glow(f,'Titan',(u*k,v*k,z),watts,.2,'ffdcae',(.6*u*k,0.,1.2*k),dawn=.2,evening=.05,dusk=.75)


def portico(f, h, tone, raised, box=None):
    """A container crane on the quay, its boom over the water towards -d."""
    a, b = .2*h, .17*h
    t = .034*h
    for x in (-a,a):
        for d in (-b,b):
            f.box(x,d,.03*h,.12*h,.05*h,.05*h,'Cinza escuro')
            f.beam((x,d,.05*h),(x*.94,d,.63*h),t,t,tone)
        f.beam((x,-b,.3*h),(x,b,.3*h),.8*t,.8*t,tone)
        f.beam((x*.95,-b,.31*h),(x*.95,b,.6*h),.5*t,.5*t,tone)
        f.beam((x*.5,-b,.62*h),(x*.2,-.5*b,h),.8*t,.8*t,tone)
        f.beam((x*.5,b,.62*h),(x*.2,-.5*b,h*.99),.5*t,.5*t,tone)
        f.beam((x*.3,-1.1*b,.655*h),(x*.3,.58*h,.655*h),.8*t,t,tone)
        end = (x*.3,-.5*h,1.22*h) if raised else (x*.3,-1.02*h,.67*h)
        f.beam((x*.3,-1.1*b,.655*h),end,.7*t,.9*t,tone)
        f.tube((x*.2,-.5*b,.99*h),tuple(p+(q-p)*.62 for p,q in zip((x*.3,-1.1*b,.655*h),end)),.005*h,tone,n=3)
        f.tube((x*.2,-.5*b,.99*h),tuple(p+(q-p)*.97 for p,q in zip((x*.3,-1.1*b,.655*h),end)),.005*h,tone,n=3)
        f.tube((x*.2,-.5*b,.99*h),(x*.3,.54*h,.67*h),.005*h,tone,n=3)
    for d,z in ((-b,.62*h),(b,.62*h),(-b,.32*h)):
        f.beam((-a,d,z),(a,d,z),.9*t,.9*t,tone)
    f.box(0.,-.5*b,h,.11*h,.03*h,.03*h,tone)
    f.box(0.,.4*h,.72*h,.17*h,.22*h,.1*h,'Branco')
    d = -.62*h if not raised else -.02*h
    f.box(0.,d,.6*h,.11*h,.08*h,.06*h,'Vidro escuro')
    if box:
        for x in (-.05,.05):
            f.tube((x*h,d,.6*h),(x*h,d,.33*h),.004*h,'Ferro',n=3)
        f.box(0.,d,.29*h,.3*h,.09*h,.08*h,box)
    f.lump(0.,-.5*b,1.03*h,.014*h,.014*h,.02*h,'Luz vermelha',n=5,bands=2)
    f.lump(0.,-1.02*h if not raised else -.5*h,(.69 if not raised else 1.24)*h,.012*h,.012*h,.016*h,'Luz vermelha',n=5,bands=2)


def ponte_movel(x, d, turn, k):
    """The bascule bridge between Matosinhos and Leça with both leaves up."""
    f = Frame('Ponte móvel',x,d,mar(d),turn)
    for s in (-1,1):
        g = f.child(s*1.12*k,0.,0.,0. if s < 0 else 180.)                          # each half looks inwards along +x
        g.box(-.34*k,0.,.14*k,.7*k,1.1*k,1.*k,'Betão claro')
        g.box(-.34*k,0.,.66*k,.76*k,1.16*k,.05*k,'Granito')
        g.box(-1.2*k,0.,.6*k,1.1*k,.72*k,.08*k,'Betão claro')
        a = radians(64.)
        at = lambda u,v,up: ((u*cos(a)-up*sin(a))*k,v*k,(.68+u*sin(a)+up*cos(a))*k)
        deck = [at(u,v,w) for w in (0.,.06) for u,v in ((-.2,-.34),(1.2,-.34),(1.2,.34),(-.2,.34))]
        g.shape(deck,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Azul claro')
        g.face([at(-.18,-.26,.064),at(1.18,-.26,.064),at(1.18,.26,.064),at(-.18,.26,.064)],'Asfalto')
        for i in range(5):
            u = .04+.24*i
            g.face([at(u,-.012,.069),at(u+.12,-.012,.069),at(u+.12,.012,.069),at(u,.012,.069)],'Branco')
        for v in (-.36,.36):
            g.shape([at(-.24,v-.03,-.2),at(-.24,v+.03,-.2),at(-.24,v-.03,.08),at(-.24,v+.03,.08),at(1.2,v-.03,-.03),at(1.2,v+.03,-.03),at(1.2,v-.03,.08),at(1.2,v+.03,.08)],
                    [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],'Branco')
        g.lump(*at(1.22,0.,.06),.03*k,.03*k,.03*k,'Luz vermelha',n=5,bands=2)
    g = f.child(-1.62*k,-.8*k)
    g.box(0.,0.,.9*k,.34*k,.34*k,1.1*k,'Branco')
    g.box(0.,0.,1.5*k,.42*k,.42*k,.2*k,'Vidro escuro')
    g.box(0.,0.,1.62*k,.48*k,.48*k,.05*k,'Branco')


def mercado(x, d, turn, k):
    """The market hall of Matosinhos: a tall parabolic vault of concrete with a glazed front."""
    f = Frame('Mercado municipal',x,d,chao(x,d),turn)
    n, w, h, l = 14, 1.05*k, 1.35*k, 3.1*k
    arc = [(-l*.5+l*i/n,h*(1.-(2.*i/n-1.)**2)) for i in range(n+1)]
    f.face([(u,0.,z) for u,z in arc][::-1],'Vidro do terminal')
    for i in range(n):
        (a,p), (b,q) = arc[i], arc[i+1]
        for off,over,mat in ((0.,.07,'Cal'),):
            f.face([(a,-.12*k,p+over),(b,-.12*k,q+over),(b,2.*w,q+over),(a,2.*w,p+over)],mat)
            f.face([(b,-.12*k,q),(a,-.12*k,p),(a,-.12*k,p+over),(b,-.12*k,q+over)][::-1],mat)
            f.face([(a,-.12*k,p),(a,0.,p),(b,0.,q),(b,-.12*k,q)],mat)
    for i in range(1,n,2):
        u, z = arc[i]
        f.box(u,-.02,.5*z,.035*k,.05,z,'Branco')
    for t in (.32,.62):
        half = .5*l*sqrt(1.-t)
        f.box(0.,-.024,t*h,2.*half,.044,.035*k,'Branco')
    for i in range(6):
        u = (-.36+.144*i)*l
        panel(f,u,-.006,.17*h,.1*l,.26*h,vidros[(3,5,4)[i%3]])
    f.box(0.,-.5*k,.05,1.25*l,1.*k,.1,'Lajedo')
    for i in range(5):
        parasol(f.child((-.4+.2*i)*l,-.62*k,.1),.24*k,('Encarnado','Azul','Verde')[i%3],'Branco',.4*k)


def padrao(rng):
    """The end of the beach: the stone cupola of the Senhor do Padrão and the bronze women who wait for the boats of 1947."""
    f = Frame('Senhor do Padrão',5.35,29.3,chao(5.35,29.3))
    lathe(f,[(-.1,.52),(.06,.52),(.08,.44),(.16,.44)],'Granito',8)
    for u in (-.26,.26):
        for v in (-.26,.26):
            f.tube((u,v,.16),(u,v,.62),.045,'Granito',n=8)
            f.box(u,v,.64,.13,.13,.05,'Granito')
    f.box(0.,0.,.71,.74,.74,.09,'Granito')
    lathe(f,[(.755,.3),(.84,.28),(.94,.2),(1.,.08),(1.06,.05),(1.12,.05)],'Granito',12)
    f.box(0.,0.,1.2,.025,.025,.16,'Granito escuro')
    f.box(0.,0.,1.22,.09,.025,.025,'Granito escuro')
    f.tube((0.,0.,.16),(0.,0.,.5),.05,'Cal',n=6)
    f.box(0.,0.,.44,.18,.03,.04,'Cal')
    glow(f,'Senhor do Padrão',(-.6,-.9,.2),7.,.12,'ffd8a4',(0.,0.,.6),dawn=.2,evening=.05)
    x, d = 2.5,27.2
    g = Frame('Tragédia no Mar',x,d,na_areia(x,d)[0])
    lathe(g,[(-.1,.66),(.05,.62)],'Granito',12)
    for u,v,turn,up in ((-.34,.02,20.,1.),(-.16,-.14,-10.,.3),(.05,.08,10.,1.),(.24,-.12,-30.,.6),(.38,.12,30.,.9)):
        e = g.child(u,v,.05,turn)
        e.tube((0.,0.,0.),(0.,0.,.42),.115,'Bronze',.06,n=8)
        e.lump(0.,0.,.5,.05,.05,.062,'Bronze',n=6,bands=3)
        for s in (-1,1):
            e.tube((s*.05,0.,.4),(s*.13,-.05,.4+.12*up),.022,'Bronze',n=4)
            e.tube((s*.13,-.05,.4+.12*up),(s*.09,-.1,.4+.3*up),.018,'Bronze',n=4)


def porto(rng):
    """Docks, cranes and boats behind the breakwater."""
    f = Frame('Cais')
    for line,side in (([(-4.4,32.7),(-1.,33.4),(6.8,33.2),(7.1,39.3),(30.,39.8)],1),([(.4,47.),(1.4,46.5),(4.6,45.2),(7.4,44.),(34.,44.4)],-1)):
        for (a,b),(c,e) in zip(line,line[1:]):
            n = max(1,round(hypot(c-a,e-b)/1.4))
            for i in range(n):
                p, q = [(a+(c-a)*t,b+(e-b)*t) for t in (i/n,(i+1)/n)]
                m = hypot(q[0]-p[0],q[1]-p[1])
                o = -(q[1]-p[1])/m*side, (q[0]-p[0])/m*side                       # towards the water
                s, t = mar(p[1]), mar(q[1])
                top = .5 if side < 0 else .64
                wall = [(p[0]+o[0]*.06,p[1]+o[1]*.06,s-.6),(q[0]+o[0]*.06,q[1]+o[1]*.06,t-.6),(q[0]+o[0]*.06,q[1]+o[1]*.06,t+top),(p[0]+o[0]*.06,p[1]+o[1]*.06,s+top)]
                f.face(wall[::-side],'Muro do molhe')
                back = -1.5 if side < 0 else -.4
                deck = [(u,v,mar(v)+top) for u,v in ((p[0]+o[0]*.06,p[1]+o[1]*.06),(q[0]+o[0]*.06,q[1]+o[1]*.06),(q[0]+o[0]*back,q[1]+o[1]*back),(p[0]+o[0]*back,p[1]+o[1]*back))]
                f.face(deck[::-side],'Pavimento do cais')
    # The north container quay: cranes in a row and the stacks behind them.
    e = Frame('Gruas do porto')
    a = radians(-22.6)
    for i,(t,h,up,box) in enumerate(((2.4,2.4,True,None),(4.,2.4,False,'Encarnado'),(5.6,2.4,False,'Azul'))):
        x, d = 1.4+t*cos(a)-.52*sin(a), 46.5+t*sin(a)+.52*cos(a)
        portico(e.child(x,d,mar(d)+.5,-30.),h,'Azul',up,box)
    for x,h,up,box in ((13.4,2.7,True,None),(16.6,2.7,False,'Laranja'),(19.8,2.7,True,None)):
        portico(e.child(x,39.2,chao(x,38.6)+.02,150.),h,'Amarelo',up,box)
    for x,h,up in ((11.6,2.5,False),(14.6,2.5,True)):
        portico(e.child(x,45.,mar(45.)+.52,-28.),h,'Azul',up)
    g = Frame('Contentores')
    tones = 'Encarnado','Azul','Verde','Laranja','Cinza','Azul claro','Branco','Amarelo','Obra viva','Azul escuro'
    def stack(x, d, turn, tiers, size=1.):
        if fundo(x,d) > .5 and abs(x*lens.scale(d)) < 24.:
            e = g.child(x,d,max(chao(x,d),mar(d)+.5)+.005,turn)
            for k in range(tiers):
                e.box(0.,0.,.118*size*(k+.5),.58*size,.26*size,.114*size,rng.choice(tones))
    for t in np.arange(.5,6.6,.62).tolist():                                                  # behind the cranes, along the slanting quay
        for j in range(5):
            u = 1.1+.3*j
            stack(1.4+t*cos(a)-u*sin(a),46.5+t*sin(a)+u*cos(a),-22.6,rng.choice((1,2,3,3,4)) if j else rng.choice((0,0,1)))
    for i in range(30):
        for j in range(3):
            stack(8.3+.62*i,45.6+.3*j,.5,rng.choice((0,1,2,3,3,4)))
    for i in range(14):
        x, d = 10.6+.66*i, 38.1
        for k in range(rng.choice((0,1,2,3))):
            g.box(x,d,chao(x,d)+.02+.13*(k+.5),.6,.27,.127,rng.choice(tones))
    ponte_movel(8.15,41.8,58.,1.)
    mercado(10.6,35.6,-6.,1.)
    # Trawlers at the fishing quay, yachts in the marina of Leça, tugs in the basin.
    for i in range(5):
        x = 1.2+1.15*i
        traineira(Frame('Traineiras no cais',x,34.35+.04*i,mar(34.4)+.01,84.+rng.uniform(-6.,6.)),1.25,('Azul','Verde','Encarnado','Azul claro','Laranja')[i],'Branco')
    for i in range(16):
        x, d = -1.6-.36*(i%8), 45.2+.8*(i//8)
        atracado(Frame('Marina de Leça',x,d,mar(d)+.01,84.),.74,rng.choice(('Azul','Encarnado','Verde','Azul escuro')),rng)
    for d in (45.6,):
        f.box(-2.9,d,mar(d)+.06,3.4,.1,.1,'Madeira')
    lancha(Frame('Rebocador',-1.4,39.6,mar(39.6)+.01,200.),1.3,'Encarnado')
    lancha(Frame('Rebocador',3.4,41.6,mar(41.6)+.01,20.),1.1,'Azul')
    # The north breakwater with its light.
    line = curve([(-.5,48.1),(-3.6,47.6),(-7.4,46.6),(-10.4,45.2)],.3)
    g = Frame('Molhe norte')
    for p,q in zip(line,line[1:]):
        s, t = mar(p[1]), mar(q[1])
        a, b, c, e = beside(p,-.3), beside(q,-.3), beside(q,.3), beside(p,.3)
        g.face([(*b,t-.6),(*a,s-.6),(*a,s+.5),(*b,t+.5)],'Muro do molhe')
        g.face([(*e,s+.5),(*c,t+.5),(*b,t+.5),(*a,s+.5)],'Granito')
        for _ in range(2):
            x, d = beside(p,rng.uniform(-.75,-.45))
            g.lump(x,d,mar(d)+rng.uniform(0.,.2),rng.uniform(.12,.2),rng.uniform(.1,.16),.12,'Enrocamento',rng,n=5,bands=3)
    h = g.child(*line[-1][:2],mar(line[-1][1]))
    lathe(h,[(-.6,.72),(.55,.62)],'Muro do molhe',14)
    lathe(h,[(.55,.16),(1.3,.12),(1.32,.17),(1.36,.17)],'Encarnado',10)
    lathe(h,[(1.36,.07),(1.48,.07)],'Luz vermelha',7)
    for x,d,z,watts in ((4.4,43.9,2.2,130.),(12.,43.,2.2,120.),(16.6,37.,2.6,120.),(3.4,34.2,1.4,26.),(10.6,34.,1.,30.)):
        glow(f,'Porto de Leixões',(x,d,mar(d)+z),watts,.3,'ffdca8')
    # Charcoal grills: one on the promenade, one outside the fish restaurants by the harbour.
    g = Frame('Grelhadores')
    for i,(x,d,h) in enumerate(((4.75,23.7,1.5),(8.75,33.6,2.3))):
        e = g.child(x,d,chao(x,d)+.055)
        e.box(0.,0.,.09,.34,.16,.1,'Ferro velho')
        e.box(0.,0.,.148,.3,.12,.012,'Lanterna')
        for s in (-.13,.13):
            e.tube((s,0.,0.),(s,0.,.06),.012,'Ferro',n=4)
        pessoa(e.child(.05,.2),rng,.27,'Branco','Azul escuro')
        bd.plume('Grelhados %d • steam'%(i+1),x,d,chao(x,d)+.22,h,mouth=.06,lean=.45,wide=.13,haze=.1,seed=3+i,paint=False)
        if i == 0:                                                                # tables under parasols beside it
            for u,v in ((-.16,.75),(.3,1.15),(-.1,1.6)):
                parasol(e.child(u,v),.26,'Encarnado','Branco',.42)
                e.box(u+.1,v,.13,.16,.16,.02,'Branco')
                pessoa(e.child(u-.12,v-.05,0.,rng.uniform(0.,360.)),rng,.26)


# --- Leça ------------------------------------------------------------------------------------------------

def leca_da_palmeira(rng):
    """The lighthouse of Boa Nova, the tidal pools between the rocks, the tea house and the old refinery."""
    x, d, h = .95,58.,2.6
    f = Frame('Farol da Boa Nova',x,d,chao(x,d))
    n = 10
    r = lambda t: .17-.075*t**.8
    for i in range(n):
        for a,b,mat in ((0.,.74,'Branco'),(.74,1.,'Cinza escuro')):
            a, b = (i+a)/n, (i+b)/n
            lathe(f,[(.82*h*a,r(a)),(.82*h*b,r(b))],mat,12,phase=0.,lid=False)
    lathe(f,[(.82*h,.13),(.835*h,.155),(.85*h,.155)],'Branco',12)
    lathe(f,[(.85*h,.075),(.92*h,.075)],'Lente do farol',10,lid=False)
    lathe(f,[(.92*h,.1),(.95*h,.08),(.985*h,.015)],'Encarnado',10)
    f.box(.5,.3,.14,.8,.4,.32,'Cal')
    f.box(.5,.3,.32,.86,.46,.05,'Telhado')
    glow(f,'Farol de Leça',(-.7,-1.5,.4),16.,.2,'ffeccc',(0.,0.,1.4),dawn=.2,evening=.05)
    # Rocks along the shore, with foam between them.
    g = Frame('Rochas')
    shore = [p for p in curve([(-.7,48.6)]+[(a,b) for a,b in ((-1.2,51.),(-1.4,55.),(-1.1,61.),(-.2,66.),(.6,70.4))],.24)]
    for p in shore:
        for _ in range(4):
            u, v = p[0]+rng.uniform(-.75,.55), p[1]+rng.uniform(-.2,.2)
            s = rng.uniform(.1,.26)
            low = u < p[0]-.2
            g.child(u,v,mar(v)+(rng.uniform(-.04,.1) if low else rng.uniform(.1,.34)),rng.uniform(0.,360.)).lump(0.,0.,0.,s,.75*s,.5*s,'Rocha molhada' if low else rng.choice(('Rocha','Rocha clara')),rng,n=6,bands=3)
    f = Frame('Piscina das Marés',-.75,56.6,mar(56.6)+.1,6.)
    for u,v,w,l in ((0.,0.,1.15,.62),(.35,-1.05,.7,.4)):
        f.box(u,v,.08,w+.14,l+.14,.3,'Betão claro')
        f.box(u,v,.232,w,l,.012,'Turquesa')
    f.box(.95,.35,.3,.3,1.5,.28,'Betão')
    x, d = -.35,65.6
    f = Frame('Casa de Chá da Boa Nova',x,d,chao(x,d)-.02,-8.)
    f.box(0.,.2,.14,1.5,.7,.36,'Cal')
    for u in (-.55,-.2,.15,.5):
        panel(f,u,-.158,.18,.24,.2,vidros[(3,5,4,5)[int(3*(u+.6))%4]])
    a, b = .86,.5
    f.shape([(-a,-b+.2,.32),(a,-b+.2,.32),(a,b+.2,.32),(-a,b+.2,.32),(-.4,.2,.6),(.4,.2,.6)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Telha')
    f.box(.5,.45,.55,.12,.16,.62,'Branco')
    for i in range(16):
        q = rng.uniform(0.,2*pi)
        g.child(x+1.2*cos(q),d-.2+.7*sin(q),chao(x,d)+rng.uniform(-.1,.12),rng.uniform(0.,360.)).lump(0.,0.,0.,.26,.2,.17,rng.choice(('Rocha','Rocha clara')),rng,n=6,bands=3)


def refinaria(rng):
    """The refinery of Leça, closed since 2021: white tanks and striped chimneys without smoke."""
    f = Frame('Refinaria • depósitos')
    for x,d,r,h in ((12.6,66.6,.62,.56),(14.2,66.2,.62,.56),(15.8,66.7,.7,.6),(17.6,66.2,.62,.52),(13.5,68.4,.66,.56),(15.2,68.6,.6,.62),(16.9,68.5,.7,.56),(19.4,67.4,.8,.6),(21.4,66.6,.7,.56),(23.4,67.2,.8,.6)):
        g = f.child(x,d,chao(x,d))
        lathe(g,[(-.05,r),(h,r),(h+.02,r*1.03),(h+.05,r*1.03),(h+.12,.5*r),(h+.13,.05)],'Branco',18)
        for z in (.33,.66):
            lathe(g,[(z*h,r*1.012),(z*h+.03,r*1.012)],'Cinza',18,lid=False)
    for i,(x,d,h) in enumerate(((11.6,69.4,2.7),(12.5,70.,2.2),(18.4,69.6,2.5),(20.4,69.4,3.))):
        bd.put(bd.chimney(h,tone='e9e3d8',bands='cf3a2c'),'Refinaria • chaminé %d'%(i+1),x,d,chao(x,d),haze=.22)
    g = Frame('Refinaria • colunas')
    for i in range(9):
        x, d, h = 14.4+.42*i+.1*(i%3), 70.2, (.9,1.3,.7,1.5,1.,1.2,.8,1.4,1.)[i]
        z = chao(x,d)
        g.tube((x,d,z),(x,d,z+h),.09,'Inox' if i%2 else 'Cinza',n=8)
        g.lump(x,d,z+h,.09,.09,.06,'Cinza',n=8,bands=3)
        if i:
            g.tube((x-.42,d,z+.4),(x,d,z+.4),.02,'Cinza',n=3)


def aparar(name, left):
    """Let a painted range begin at its cape instead of running on along the horizon."""
    import bmesh
    for ob in [o for o in sc.objects if o.name.startswith('Valley • '+name)]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        gone = [v for v in bm.verts if lens.see(*plano(ob.matrix_basis @ v.co),(ob.matrix_basis @ v.co).z)[0] < left]
        bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()


def horizonte():
    """The low coast towards Vila do Conde with the hills behind it."""
    k = lambda u: 0. if u < 2.1 else 2.4
    bd.hills('Costa de Angeiras',[(1.6,-.1),(2.3,.16),(4.,.3),(6.4,.36),(9.,.5),(12.,.56),(15.,.72),(19.,.66),(23.,.84),(27.,.8),(31.,.9)],118.,skyline,haze=.4,woods=('46604a','7a8a58'),canopy=.07,seed=12,skirt=k,lights=(26,4.,31.))
    aparar('Costa de Angeiras',1.75)
    bd.hills('Serra de São Félix',[(6.4,-.1),(8.6,.24),(10.4,.7),(11.8,1.06),(13.2,.94),(15.,.7),(17.4,1.),(20.,1.4),(22.4,1.22),(25.,1.5),(28.,1.36),(31.,1.6)],146.,skyline,haze=.62,woods=('4f6a62','72866a'),canopy=.03,seed=22,skirt=k)
    aparar('Serra de São Félix',6.6)


# ---------------------------------------------------------------------------------------------------------

group('09  •  Horizonte')
horizonte()
open_sea()
group('10  •  Atlântico')
ocean()
lands()
sands()
barcos(Random(12))
group('11  •  Porto de Leixões')
quebra_mar(Random(31))
terminal(-9.4,36.9,-19.,1.24)
paquete(Frame('Navio de cruzeiro',-13.7,40.35,mar(40.35),152.),8.3)
titan(1.95,32.6,201.,1.02)
porto(Random(32))
group('12  •  Leça')
leca_da_palmeira(Random(33))
refinaria(Random(34))
group('13  •  Anémona')
rede()
anemona()
largo(Random(7))
passeio_maritimo(Random(8))
transito(Random(9))
group('14  •  Praia')
praia(Random(13))
padrao(Random(14))
group('15  •  Matosinhos')
praceta(Random(19))
quarteiroes(Random(20))
jardins(Random(21))
cidade()
haze(['Cal','Cal velha','Creme','Betão','Betão claro','Granito','Granito escuro','Telha','Telha clara','Telhado','Muro do molhe','Lajedo','Calçada','Passeio','Pavimento do cais','Pastilha branca','Enrocamento','Enrocamento claro','Enrocamento molhado','Terraço','Relvado',
      'Branco','Encarnado','Azul','Azul claro','Azul escuro','Verde','Amarelo','Laranja','Cinza','Cinza escuro','Turquesa','Obra viva','Pano','Inox','Vidro escuro','Vidro do terminal','Ferro','Ferro velho','Chão','Rocha','Rocha clara','Rocha molhada',*vidros],16.,92.,.34)
finish()
