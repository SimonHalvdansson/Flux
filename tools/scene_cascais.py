"""Cascais. The Santa Marta lighthouse at the mouth of its cove, from the sea towards the north-west (bearing about 320 degrees).

The south-east corner of the fort points at the viewer. The faces on the left look south and take the evening sun, those on
the right look east. Behind the cove follow the Casa de Santa Maria, the stone bridge and the palace of the Counts of Castro
Guimarães, on the right the marina, the citadel and the bay, on the left the road to Guincho past Boca do Inferno.
Drawn nearer the middle than they are: the capes by some 15 to 20 degrees, the marina and the bay by 15, the Pena palace by 40.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 13., 5.2
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
offing, skyline = 100., .431
mar = lens.recede(12.,0.,offing,skyline)          # the sea falls away behind the cove, so that its horizon climbs the frame
farol_at, terraco, norte = (-3.3,0.), 2.2, -40.   # norte turns a frame so that its façade looks due south
leste = cos(radians(norte)), sin(radians(norte))  # east in the plan, as (x, d)


# --- Materials -------------------------------------------------------------------------------

def courses(name, warm, cool, joint, height, ways, long=2.3, offset=.5, blend=.6, rough=.82, gap=.045, mottle=(2.3,2.6,3.4)):
    """Coursed stone or a field of tiles. The rows run along the horizontal direction ways."""
    mat = surface(name,warm,rough,texture=(cool,mottle,.012))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = ways
    link(where,along.inputs[0])
    split, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    bond.offset = offset
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',long*height),('Row Height',height),('Mortar Size',gap*height),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


_axes = Frame('Eixos',0.,0.,0.,norte)
square_on = _axes.x+_axes.d          # follows the walls that look south and those that look east
courses('Azulejo branco','f8f6ee','e9e8e1','c9ccc9',.13,square_on,1.,0.,.7,.3,.07)
courses('Azulejo azul','2b67ad','20549a','6d93bf',.13,square_on,1.,0.,.7,.3,.07)
courses('Azulejo do museu','f4f1e8','e4e2da','cfd0cb',.1,square_on,1.,0.,.6,.35,.08)
courses('Cantaria do forte','dcc396','bf9d69','93754a',.17,square_on)
courses('Cantaria da ponte','d8bb84','b28c54','856338',.15,square_on)
courses('Cantaria do palácio','dccaa6','bba37a','8f7853',.15,square_on)
courses('Cantaria da cidadela','d6c09a','b69d74','8c7450',.2,xyz(.8,.62,0.))
courses('Pedra do molhe','cfc2a6','ab9b7c','86775c',.24,xyz(.15,1.,0.))
for name,tone,shade in (
        ('Cal','f7f3e8','dcd5c4'), ('Cal antiga','ece4d2','c9bda4'), ('Ocre','e2ad55','bd8437'), ('Creme','f0dcb0','d0b27d'), ('Rosa velho','dda68c','b98068'), ('Sangue de boi','a8453a','7d2f2a'),
        ('Lioz','f0e5cf','cdbd9d'), ('Lioz rosado','e3c3a5','c09c7d'), ('Pedra','cdb385','a08658'), ('Pedra escura','9a8259','715d3e'),
        ('Telha','c96a40','9c4a2c'), ('Telha clara','da8456','b0603a'), ('Telha velha','a95739','7f3d29'), ('Beiral','e6d6b8','b79f79'),
        ('Rocha','d6b57a','9c7a48'), ('Rocha clara','eddaae','c4a26a'), ('Rocha cinza','d3c6a6','a3936f'), ('Rocha molhada','75624c','46392c'), ('Enrocamento','c3b594','857759'), ('Enrocamento claro','ddd1b4','a4977a'),
        ('Calçada','efe8d8','d2c7b0'), ('Lajedo','dccdae','b7a581'), ('Asfalto','66666c','4c4b51'), ('Ciclovia','b3604a','8c4535'), ('Terra batida','d9b880','b28e58'),
        ('Relva','7fa04f','587a39'), ('Betão','c9c4b7','9d978a'), ('Betão vermelho','b9604a','914433'), ('Pontão','b99a74','8a6c4c'), ('Casca','7a5c45','4d392b'), ('Madeira','9a6c48','64442d'), ('Cobre','8fb3a0','658a79')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Branco','fbf8f0'), ('Encarnado','c92f28'), ('Azul','2369ad'), ('Azul claro','68aed4'), ('Azul escuro','213a5e'), ('Verde','2c7f55'), ('Amarelo','f5c23a'), ('Laranja','ec7529'),
        ('Rosa forte','de6a8d'), ('Lilás','9e8fc6'), ('Turquesa','3ab4ae'), ('Cinza','b9b7b0'), ('Pele','dba078'), ('Pele morena','ae7450'), ('Pele clara','edbb98'), ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'),
        ('Borracha','2a2a2e'), ('Obra viva','8f3b2e'), ('Bronze','5b4a34'), ('Porta','5d4030'), ('Portadas','a8342b'), ('Sombra','40362d'), ('Rede','3a7f8c')):
    surface(name,tone,.6)
surface('Vermelho do farol','c62a23',.34)
surface('Golfinho','4d6276',.28)
surface('Golfinho claro','d9dcd6',.3)
surface('Poça','3d8f9c',.07,.3)
surface('Sargaço','53654a',.38,texture=('263d36',(5.,6.,4.),.027))
surface('Pena','23303c',.44,texture=('0e1721',(4.,6.,4.),.008))
surface('Areia','efd8a4',.9,texture=('d9ba80',(3.,3.,3.),.01))
surface('Ferro','2e3335',.42,.4)
surface('Inox','c8cdce',.28,.6)
surface('Vidro escuro','2b3a48',.16,.35)
surface('Pano','f8f3e6',.7)
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz de popa','ffe7b2',.32,glow=7.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
for name,tone,shade,tint,hours in (
        ('Lente do farol','f4e6c4','c9b98f','ffe0a0',dict(dawn=3.,day=.2,evening=2.6,dusk=7.,night=9.)),
        ('Vitral','8fa6b0','4e6470','ffcf8c',dict(dawn=.5,day=.02,evening=.6,dusk=1.6,night=2.2))):
    bs = surface(name,tone,.18,.1,(shade,(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)

for family,tones in (
        ('Mato',('3b4a2c','4c5f31','647638','7d8b42','959a48','b4a556','cdb968')),
        ('Chorão',('4a5f34','5e7a3c','76903f','8da54a','a3b456','b9964f','c97a4a')),
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Cipreste',('1d3524','28452b','355633','44673a','557844','6d8b52','84a062'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('e0559a','c93d7c','f08fb8','f2c42f','b0367a')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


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


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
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


def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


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


def inset(loop, r):
    """Move the sides of a counterclockwise outline inwards by r, outwards if r is negative."""
    out = []
    for k in range(len(loop)):
        (a,b), (c,e), (g,h) = loop[k-1], loop[k], loop[(k+1)%len(loop)]
        u, v = (c-a,e-b), (g-c,h-e)
        m, n = hypot(*u), hypot(*v)
        p, q = (-u[1]/m,u[0]/m), (-v[1]/n,v[0]/n)
        s = r/max(.3,1.+p[0]*q[0]+p[1]*q[1])
        out.append((c+s*(p[0]+q[0]),e+s*(p[1]+q[1])))
    return out


def wall(f, loop, foot, top, floor, mat, coping='Lioz', batter=.1, thick=.26, gaps=()):
    """A battered curtain wall round an outline, seen from inside and out. gaps are sides left open."""
    outer, inner = inset(loop,-batter*(top-foot)), inset(loop,thick)
    for i in range(len(loop)):
        if i in gaps:
            continue
        j = (i+1)%len(loop)
        a, b, p, q = loop[i], loop[j], inner[i], inner[j]
        f.face([(*outer[i],foot),(*outer[j],foot),(*b,top),(*a,top)],mat)
        f.face([(*a,top),(*b,top),(*q,top),(*p,top)],coping)
        f.face([(*q,floor),(*p,floor),(*p,top),(*q,top)],mat)


def along(loop, i):
    """A side of an outline as (midpoint, length, heading in degrees). A frame turned by it looks outwards."""
    a, b = loop[i], loop[(i+1)%len(loop)]
    return ((a[0]+b[0])*.5,(a[1]+b[1])*.5), hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))


# --- The coast and the lie of the land -------------------------------------------------------

def at_sea(u, d):
    """The point on the water that appears at u in the frame."""
    return u/lens.scale(d,mar(d)), d


# The shore from the dunes of Guincho past Cabo Raso, Guia and Boca do Inferno to the fort, round the cove, along the marina and into the bay.
capes = [at_sea(u,d) for u,d in ((-.6,88.),(-2.,79.),(-4.2,70.),(-5.6,63.),(-6.2,58.),(-5.8,54.),(-4.6,49.5),(-4.4,45.5),(-5.9,41.5),(-7.4,38.),(-7.6,34.4),(-6.6,31.2),
                                 (-5.5,28.),(-5.7,25.),(-7.4,22.8),(-8.5,19.8),(-8.3,16.8),(-7.4,14.6),(-6.8,12.4),(-7.3,10.2))]
costa = capes+[(-9.4,8.),(-10.9,5.8),(-11.3,3.2),(-10.9,.6),(-11.2,-2.4),(-10.5,-5.8),(-8.7,-8.8),(-6.1,-11.),(-3.3,-11.9),(-.9,-10.8),(.9,-8.2),(2.1,-5.),(2.6,-1.8),(2.6,1.2),
               (3.1,3.4),(4.3,4.5),(5.8,5.4),(6.6,7.),(6.9,9.2),(6.6,11.4),(6.6,13.4),(7.3,14.9),(7.9,16.3),(7.7,17.8),(7.2,19.4),(7.4,21.4),(8.4,22.4),(9.6,21.8),(10.3,20.),(10.4,17.8),(10.4,15.6),
               (10.7,13.3),(11.2,11.2),(12.,9.7),(13.1,9.),(14.9,10.8),(17.4,13.8),(19.8,16.5),(21.9,18.5),(22.4,20.7),(21.3,23.4),(19.7,26.),(18.9,29.4),(19.3,33.),(21.2,36.),(24.4,38.2),(28.6,39.8),(34.,41.),(44.,42.)]
areais = ((7.5,16.1,1.25),(19.4,30.4,3.5),(23.2,37.4,3.3),(-2.6,79.,7.))                       # beaches as (x, d, radius)
lajes = ((-8.1,-13.6,2.5,1.,-24.),(-3.4,-15.6,2.6,.95,6.),(1.3,-13.2,1.5,.75,28.),(-12.9,-8.6,1.3,.8,-50.),(4.7,-8.2,.95,.55,40.),(-13.9,-1.6,1.1,.6,-70.),(-6.6,-18.2,1.5,.5,-8.),
         (-15.6,-12.8,.9,.5,10.),(-12.4,14.6,1.,.5,60.),(-11.4,27.,.9,.4,40.),(.2,-18.4,.8,.36,20.))   # flat ledges off the point as (x, d, length, width, turn)


def areal(x, d):
    """Share of sand along the shore, 0 on the rocks."""
    return np.clip(2.6*np.max([1.2-((x-a)**2+(d-b)**2)/r/r for a,b,r in areais],axis=0),0.,1.)


recorte = []         # how far the shore bulges out to sea at every quarter of a metre


def shoreline():
    """The closed outline of the land. Rocks break up the line, sand and quays keep it smooth."""
    x, d, h = np.array(curve(costa,.25)).T
    s = .25*np.arange(x.size)
    rough = (1.-areal(x,d))*np.interp(d,(20.,60.),(1.,.8))*np.where(x > 11.4,.08,1.)*np.where((x > 2.6)&(d > 2.),.45,1.)
    out = rough*(.72*bd._fractal(.36*s,0.*s+.5,11,4,.62)-.04)
    recorte[:] = out.tolist()
    x, d = x+out*np.sin(h), d-out*np.cos(h)
    return np.concatenate((np.stack((x,d),1),[(44.,112.),(at_sea(-.6,88.)[0],112.)]))


linde = shoreline()


def offshore(X, D):
    """How far points lie out at sea, negative on land, and how far along the shore."""
    px, pd = linde.T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    off, run = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        near = np.full(len(x),1e9)
        for j in (i-1,i):
            u, v = qx[j]-px[j], qd[j]-pd[j]
            t = np.clip(((x[:,0]-px[j])*u+(d[:,0]-pd[j])*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
            near = np.minimum(near,np.hypot(x[:,0]-px[j]-t*u,d[:,0]-pd[j]-t*v))
        inside = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        off[k:k+5000] = np.where(inside,-near,near)
        run[k:k+5000] = .25*i
    return off.reshape(X.shape), run.reshape(X.shape)


def ledges(X, D):
    """Distance from the flat ledges that lie awash off the point, negative on them."""
    out = np.full(np.shape(X),9.)
    ragged = .3*bd._fractal(.9*X,.9*D,17,3)
    for a,b,l,w,turn in lajes:
        t = radians(turn)
        u, v = (X-a)*cos(t)+(D-b)*sin(t), (D-b)*cos(t)-(X-a)*sin(t)
        q = np.hypot(u/l,v/w)
        out = np.minimum(out,(q-1.+ragged)*w*np.clip(.6+.4*q,1.,2.))
    return out


_ds = np.arange(-90.,140.,.5)
_sea = np.array([mar(d) for d in _ds])
_low, _high = [np.array([g(d) for d in _ds]) for g in (lens.recede(15.,1.6,offing,.4255),lens.recede(15.,1.75,offing,.4085))]


def swell_line(D):
    return np.interp(D,_ds,_sea)


bancadas = (-.12,.2), (.95,.46), (2.,.74), (3.2,1.), (4.5,1.24), (6.,1.46)          # the beds of the point: metres from the shore, height of the top
degraus = (0.,.5,1.5,2.6,3.8,5.2,7.,8.), (-.1,0.,.22,.5,.76,1.,1.24,1.3)            # the ground hidden below them




def ponta(X, D):
    """1 on the low point below the fort, 0 on the cliffs."""
    r = np.hypot((X+4.4)/1.05,D+2.)
    return ease(np.where(D < -2.,14.-r,11.5-r)/4.)


def relevo(X, D, off):
    """Height of the ground: limestone shelves below the fort, cliffs along the coast, the town climbing away on the right."""
    sea = swell_line(D)
    climb = ease((X+6.)/19.)
    top = np.interp(D,_ds,_low)+climb*(np.interp(D,_ds,_high)-np.interp(D,_ds,_low))
    inland = -off
    rough = bd._fractal(.55*X,.55*D,5,4)
    # The point: broad shelves that the sea has cut into the limestone.
    point = ponta(X,D)
    shelf = np.interp(inland+.55*rough,*degraus)
    cliff = (top-sea)*np.interp(inland+.16*rough,(0.,.22,.42,.62,.95,1.35),(0.,.42,.5,.82,.88,1.))
    high = cliff+(shelf-cliff)*point
    # The town comes down to the bay, and the quay of the marina is level.
    low = .5+.12*np.maximum(0.,inland-2.4)
    high = high+(np.minimum(high,low)-high)*ease((X-14.)/3.)*ease((D-22.)/3.)*ease((62.-D)/18.)
    level = ease((X-12.2)/.9)*ease((24.-D)/1.5)
    high = high+(np.minimum(high,.3)-high)*level*ease((3.9-inland)/.5)
    # A beach lies in front of the same slope.
    strand = np.where(D > 60.,5.,np.where(D > 25.,2.2,1.1))
    sand = .03+.13*np.minimum(inland,strand)
    sand = sand+(high-sand)*np.clip((inland-strand)/.5,0.,1.)
    high = high+(sand-high)*areal(X,D)
    # The dunes of Guincho climb over the last cape.
    dune = np.exp(-((X+4.6)/5.)**2-((D-72.)/9.)**2)
    high = high+.35*dune*np.clip(inland/3.,0.,1.)
    floor = -.35-.4*np.maximum(0.,off)*(1.-.7*areal(X,D))
    awash = ledges(X,D)
    flat = .2+.16*rough-.62*ease((awash+.32)/.5)
    return sea+np.where(off > 0.,np.maximum(floor,flat),high)


grid, west, south = .25, -34., -24.
_x, _d = np.meshgrid(np.arange(west,38.,grid),np.arange(south,106.,grid),indexing='ij')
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


# --- Rock, turf and sand ---------------------------------------------------------------------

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


def coast_material():
    """Dry turf over honey-coloured limestone in thin beds, dark at the waterline, with sand in the coves."""
    tree = surface('Costa','a6ad62',.9,texture=('7f8b48',(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Mato',(3.8,3.8,3.8),'59652f','8f9048'), ('Terra',(1.6,1.6,1.6),'c39a5c','dcc08c'), ('Rocha',(1.5,1.5,3.2),'b08447','f2dcab',(.3,.62),6.),
                 ('Areia',(1.4,1.4,1.4),'dcb87c','f1d7a4'), ('Molhada',(4.,4.,7.),'43362a','7d6546')):
        out = shaded(tree,out,*look)
        if look[0] == 'Rocha':
            out = shaded(tree,out,'Fendas',(.7,.7,9.5),'f0d9a8','94703f',(.46,.68),3.)
    tree.links.new(out,bs.inputs['Base Color'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def terrain(name, xs, ds, keep=None, fine=True, sunk=0.):
    """A piece of ground over uneven rows and columns, with what covers it painted on."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    off, Z = offshore(X,D)[0], None
    Z = relevo(X,D,off)-sunk
    sea = swell_line(D)
    soft, inland, awash = areal(X,D), -off, ledges(X,D)
    U, V = X, D
    if fine:
        # Broken rock: push the faces of the cliffs about.
        face = (1.-soft)*ease((1.9-inland)/.7)*ease((inland+.5)/.4)
        a, b, c = [bd._fractal(1.25*X+7.*k,1.25*D,20+k,3) for k in range(3)]
        U, V, Z = X+.2*face*a, D+.2*face*b, Z+.1*face*c
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    near = (off < .9)|(awash < .5)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= near[i:len(xs)-1+i,j:n-1+j]
    if keep:
        use &= keep(.25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]),.25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1]))
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),'Costa',True)
    normal = np.empty(3*len(faces),np.float32)
    ob.data.polygons.foreach_get('normal',normal)
    ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > .84).tolist())          # broken faces catch the light one by one
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = .5*bd._fractal(1.1*X,1.1*D,32,3)
    point = ponta(X,D)
    strand = np.where(D > 60.,5.,np.where(D > 25.,2.2,1.1))
    edge = np.where(off > 0.,0.,inland-soft*strand)
    bare = 1.5+9.*point+.9*wild
    rock = np.where(off > 0.,1.,ease((bare-edge)/.5))*(1.-soft*(edge < .1))
    earth = ease((bare+1.-edge)/1.1)
    bush = ease((bd._fractal(.62*X+.2*D,.8*D,33,5,.62)+.3*wild+.05)/.3)*ease((edge-bare)/.8)
    dune = np.exp(-((X+4.6)/5.)**2-((D-72.)/9.)**2)
    fields = dict(Rocha=rock,Fendas=rock*np.clip(.34+.6*ease((rise-.35)/.9),0.,1.),Terra=np.maximum(earth*.75,.8*ease((bd._fractal(.4*X,.5*D,39,3)-.25)/.2)*(D > 24.)),Mato=bush*(1.-soft)*(1.-.8*dune),
                  Areia=np.maximum(soft*ease((inland+.6)/.3)*ease((strand+.1-inland)/.4),ease((dune-.45+.3*wild)/.25)*(D > 58.)),
                  Molhada=(1.-.75*soft)*ease((sea+.3+.3*wild-Z)/.2))
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


def lands():
    coast_material()
    terrain('Headland',spaced((-17.4,-11.6,.26),(-11.6,13.4,.17)),spaced((-20.,-12.,.18),(-12.,8.,.17),(8.,23.,.2)))
    terrain('Headland',spaced((-19.,-13.,.4),(-13.,1.,.26)),spaced((22.8,48.,.3),(48.,64.,.5),(64.,104.,1.)),sunk=.03)
    terrain('Bank',spaced((13.4,40.,.6)),spaced((7.,23.,.6)),fine=False)
    terrain('Bank',spaced((1.,40.,.8)),spaced((22.8,46.,.6),(46.,104.,1.4)),fine=False,sunk=.03)


# --- The Atlantic ----------------------------------------------------------------------------

# What is under way: the regatta as (x, d, heading, length, colour of the band, spinnaker), fishing boats as (x, d, heading, length, paint), dolphins as (x, d, heading, length, leap).
fleet = [(x,d,(198. if spi else 146.)+turn,l,band,spi) for x,d,l,turn,band,spi in (
    (-13.4,-38.5,3.1,3.,'Azul',('Encarnado','Branco')), (-18.6,-31.,2.7,-5.,'Verde',('Verde','Amarelo')), (-9.8,-28.8,2.6,-2.,'Encarnado',('Azul','Branco')), (-20.2,-20.4,2.3,6.,'Azul escuro',('Laranja','Branco')),
    (-15.2,-18.6,2.2,2.,'Encarnado',None), (-19.6,-8.6,1.9,-4.,'Azul',('Rosa forte','Branco')), (-16.4,-.6,1.7,5.,'Verde',('Azul claro','Branco')), (-21.,6.2,1.55,-3.,'Azul escuro',None),
    (-17.6,14.6,1.35,1.,'Encarnado',('Amarelo','Azul')), (-21.8,24.,1.15,-6.,'Azul',None), (-17.2,30.6,1.,4.,'Verde',('Encarnado','Branco')), (-20.4,41.,.85,0.,'Azul',None), (-15.8,48.,.75,5.,'Encarnado',None))]
pesqueiros = (5.4,-31.,58.,3.3,'Azul'), (9.,-12.4,74.,2.1,'Encarnado')
golfinhos = (-3.4,-42.6,16.,2.,.06), (-1.1,-44.,10.,1.9,.02), (-5.6,-44.8,20.,1.9,.05), (1.2,-41.6,8.,1.85,0.)      # only backs and fins: the water moves on the phone, a leap would hang still
rumos = [(x,d,turn,l,.75) for x,d,turn,l,*_ in fleet]+[(x,d,turn,l,1.) for x,d,turn,l,_ in pesqueiros]

# Lines of surf: distance from the rocks, height, share of foam and phase.
breakers = ((1.15,.1,1.,.4),(2.7,.14,1.,2.1),(4.9,.16,.85,4.4),(7.7,.16,.6,.9),(11.2,.13,.4,3.3))
molhe = [(13.2,9.6),(13.5,4.),(14.1,-3.),(15.,-11.),(16.1,-19.),(17.1,-25.5),(17.6,-29.)]                 # the outer mole of the marina, from its root to its head


def to_line(X, D, line):
    """Distance from a polyline, and on which side of it: positive to its right."""
    best, side = np.full(X.shape,1e9), np.zeros(X.shape)
    for (a,b),(c,e) in zip(line,line[1:]):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        r = np.hypot(X-a-t*u,D-b-t*v)
        side = np.where(r < best,(X-a)*v-(D-b)*u,side)
        best = np.minimum(best,r)
    return best, side


def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0b4a6e')
    ramp.color_ramp.elements[1].color = color('1f79a2')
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
    for label,tone in (('Baixio','53bfb1'),('Vento','6aa7c4')):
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
    link(product(field('Espuma'),grain((2.9,2.9,1.),.2,.5)),lace.inputs[0])
    link(product(field('Espuma'),grain((7.5,7.5,1.),.24,.44)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def exposure(X, D):
    """How much of the swell reaches a place: all on the point and the capes, little in the cove, none in the marina."""
    cove = ease((X-1.6)/3.)*ease((D+2.)/7.)*(X < 14.)
    bay = ease((X-15.)/4.)*ease((D-14.)/6.)
    r, side = to_line(X,D,molhe)
    basin = (side < 0.)*(X > 12.6)*ease((30.+D)/10.)*ease((26.-D)/4.)
    return np.clip(1.-.62*cove-.95*basin-.7*bay,0.05,1.)*np.interp(D,(20.,70.),(1.,.7)), basin


def wakes(X, D):
    """White water behind the boats under way, and where the dolphins break the surface."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rumos:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(.15+.03*back))**2)*np.exp(-back/(1.5*l))*(s < .42*l)
        trail = np.exp(-(v/(.08+.1*l+.1*back))**2)*np.exp(-back/(2.4*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    for x,d,_,l,rise in golfinhos:
        r = np.hypot((X-x)/(.5*l),(D-d)/(.2*l))
        out = np.maximum(out,(.66-.5*rise)*np.exp(-((r-.95)/.3)**2)*(.75+.25*np.sin(9.*X/l+x)))
    return out


def waters(name, X, D):
    """The sea with its swell, the surf along the rocks, the shallows and the path of the sun."""
    off, s = offshore(X,D)
    awash = np.maximum(-.4,ledges(X,D))
    r, side = to_line(X,D,molhe)
    armour = np.where(side > 0.,r-1.8,9.)+3.*(D > 7.)
    soft = areal(X,D)
    open_to, basin = exposure(X,D)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = open_to*np.exp(-(np.maximum(0.,off-.19)/(.32+.56*wild))**2)
    foam = np.maximum(foam,open_to*np.exp(-(np.maximum(0.,awash)/(.2+.4*wild))**2))
    foam = np.maximum(foam,.8*np.exp(-(np.maximum(0.,armour)/(.18+.35*wild))**2))
    # White water left behind by the last waves, in long drifts.
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)
    rocks = np.minimum(np.minimum(off,awash+.4),armour+.5)
    foam = np.maximum(foam,.85*open_to*ease((drift-.12)/.2)*np.exp(-np.maximum(0.,rocks)/2.))
    # The swell bends round the point: its crests follow the shore and the ledges.
    ring = np.minimum(off,np.where(D < 8.,awash+2.2,9.))
    for reach,h,share,phase in breakers:
        small = np.where(D > 26.,.5,1.)
        bend = reach*small*(1.+.16*np.sin(.31*s+phase)+.09*np.sin(.83*s+2.3*phase)+.05*np.sin(2.1*s))
        q = (ring-bend)/small**.5
        whole = np.clip(.45+.85*np.sin(.33*s+1.7*phase)+.4*np.sin(.79*s+phase),0.,1.)*open_to**1.5
        crest = np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.6)**2))
        Z += h*small*crest*(.4+.6*whole)*open_to*(off > 0.)
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.1)/.19)**2),.62*np.exp(-np.maximum(0.,q)/.7)*(q > -.1)))
    # The long swell comes in from the west.
    swell = np.sin(1.9*(.52*X+.85*D)+.7*np.sin(.2*X+.3*D))
    out_there = ease((np.minimum(off,armour+1.)-2.)/6.)*(1.-basin)
    Z += .045*swell*out_there*np.clip((50.-D)/40.,0.,1.)
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.62)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.12)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.55*caps*out_there*np.clip((22.-D)/14.,0.,1.))
    foam = np.maximum(foam,wakes(X,D))
    away = np.clip((D-6.)/50.,0.,1.)
    scale = np.array([lens.scale(d,mar(d)) for d in D[0]])
    u = X*scale
    fields = dict(
        Espuma=np.clip(foam*(1.+.33*open_to),0.,1.3),
        Baixio=np.clip((.8*np.exp(-np.maximum(0.,off)/np.where(D > 26.,2.4,1.7))*(.4+.6*np.maximum(soft,(X > 2.6)&(D > -2.)))+.45*np.exp(-np.maximum(0.,awash)/.7)*(D < 8.))*(1.-.7*basin),0.,1.),
        Vento=np.clip((.08+.5*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.14*away+.12*np.maximum(0.,swell)*out_there,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.019*np.maximum(0.,offing-D)))**2)*np.interp(D,(-50.,-30.,30.),(.16,.5,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    n = X.shape[1]
    level = np.array([mar(d) for d in D[0]])
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()]
    used = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        used |= off[i:X.shape[0]-1+i,j:n-1+j] > -.75
    i, j = np.nonzero(used)
    ob = mesh(name,points,np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in D[0]])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def ocean():
    sea_material()
    rows = spaced((-64.,-20.,.34),(-20.,12.,.2),(12.,24.,.26),(24.,60.,.5),(60.,offing+3.,.8))
    reach = np.array([lens.reach(d)+3. for d in rows])
    t = np.linspace(-1.,1.,181)[:,None]
    waters('Oceano Atlântico',reach*t,np.broadcast_to(rows,(181,rows.size)))


def open_sea():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 146.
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
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-40.,skyline+.0008),(1.,skyline+.0008),(1.,.62),(-40.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mar aberto')


# --- Openings and roofs ----------------------------------------------------------------------

def opening(f, w, h, rise, frame, mat, glass=None, n=8, out=.05, back=-.008):
    """A round-headed opening springing at h, with its sill at zero and a moulded surround."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        f.face([(x,back,z) for x,z in reversed(line)],glass)
    if frame:
        points, faces = [], []
        for i,(x,z) in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            u, v = b[0]-a[0], b[1]-a[1]
            s = frame/max(1e-5,hypot(u,v))
            points += [(x-v*s*e,-.004-out*k,z+u*s*e) for e,k in ((0.,0.),(0.,1.),(1.,.7),(1.,0.))]
            if i:
                k = 4*(i-1)
                faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
        f.shape(points,faces,mat)


def window(f, x, z, w, h, glass, frame='Lioz', t=.05, sill=True, bars='Branco'):
    """A window with stone jambs, a sill and a cross of glazing bars."""
    panel(f,x,-.006,z,w,h,glass)
    for s in (-1,1):
        f.box(x+s*(w+t)*.5,-.02,z,t,.04,h+2.*t,frame)
    f.box(x,-.025,z+(h+t)*.5,w,.05,t,frame)
    if sill:
        f.box(x,-.04,z-(h+t)*.5,w+2.6*t,.08,t,frame)
    if bars:
        panel(f,x,-.012,z,.18*t+.008,h,bars)
        panel(f,x,-.012,z+.16*h,w,.18*t+.008,bars)


def pantiles(f, a, b, c, e, step=.13, mats=('Telha','Telha','Telha clara','Telha velha'), seed=1):
    """A roof slope from the eave a-b up to the ridge e-c, laid with rows of round tiles."""
    a, b, c, e = [np.array(p) for p in (a,b,c,e)]
    face = lambda points,mat: f.face([tuple(p.tolist()) for p in points],mat)
    face((a,b,c,e) if np.linalg.norm(c-e) > 1e-4 else (a,b,c),'Telha velha')
    run = b-a
    size = np.linalg.norm(run)
    run = run/size
    up = (e-a)-np.dot(e-a,run)*run
    left, right = np.dot(e-a,run), size-np.dot(c-a,run)
    normal = np.cross(run,up)
    normal = normal/np.linalg.norm(normal)
    n, rng = max(2,round(size/step)), Random(seed)
    for i in range(n):
        s = (i+.5)*size/n
        t = min(1.,s/max(1e-6,left) if s < left else 1.,(size-s)/max(1e-6,right) if size-s < right else 1.)
        if t < .08:
            continue
        w = .36*size/n
        foot, head = a+run*s-up*.012, a+run*s+up*t
        ridge = normal*.3*size/n
        mat = rng.choice(mats)
        for p,q in ((foot-run*w,foot+ridge),(foot+ridge,foot+run*w)):
            face((p,q,q+head-foot,p+head-foot),mat)
        face((foot-run*w,foot+run*w,foot+ridge),'Telha velha')


def hipped(f, x, d, z, w, l, h, o=.1, step=.13, seed=1, eaves='Beiral'):
    """A hipped roof of pantiles over a plan w x l, its eaves at z."""
    a, b = w*.5+o, l*.5+o
    r = min(a,b)
    c = [(x-a,d-b,z),(x+a,d-b,z),(x+a,d+b,z),(x-a,d+b,z)]
    ends = [(x-a+r,d,z+h),(x+a-r,d,z+h)] if w >= l else [(x,d-b+r,z+h),(x,d+b-r,z+h)]
    sides = ((0,1,1,0),(1,2,1,1),(2,3,0,1),(3,0,0,0)) if w >= l else ((0,1,0,0),(1,2,1,0),(2,3,1,1),(3,0,0,1))
    for k,(i,j,p,q) in enumerate(sides):
        pantiles(f,c[i],c[j],ends[p],ends[q],step,seed=seed+k)
    f.box(x,d,z-.03,2.*a-.02,2.*b-.02,.05,eaves)
    for i,j in ((0,0),(1,1),(2,1),(3,0)) if w >= l else ((0,0),(1,0),(2,1),(3,1)):
        f.tube((c[i][0],c[i][1],z+.02),(ends[j][0],ends[j][1],z+h+.015),.035,'Telha',n=5)
    if hypot(ends[0][0]-ends[1][0],ends[0][1]-ends[1][1]) > .02:
        f.tube((*ends[0][:2],z+h+.015),(*ends[1][:2],z+h+.015),.04,'Telha clara',n=5)


def arcade(f, x0, x1, count, top, r, spring, depth, mat, trim=None, n=8, back=None):
    """A wall in the plane d = 0 with round arches through it. The soffits reach depth inwards."""
    bay = (x1-x0)/count
    for k in range(count):
        a, b = x0+bay*k, x0+bay*(k+1)
        m = (a+b)*.5
        arc = [(m-r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]
        f.face([(a,0.,0.),(m-r,0.,0.),(m-r,0.,spring),(a,0.,spring)],mat)
        f.face([(m+r,0.,0.),(b,0.,0.),(b,0.,spring),(m+r,0.,spring)],mat)
        rim = [(a,spring)]+[(a+(b-a)*i/n,top) for i in range(n+1)]+[(b,spring)]
        f.face([(a,0.,spring),(m-r,0.,spring),(a,0.,top)],mat)
        f.face([(m+r,0.,spring),(b,0.,spring),(b,0.,top)],mat)
        for i in range(n):
            f.face([(arc[i][0],0.,arc[i][1]),(arc[i+1][0],0.,arc[i+1][1]),(rim[i+2][0],0.,rim[i+2][1]),(rim[i+1][0],0.,rim[i+1][1])],mat)
        line = [(m-r,0.)]+arc+[(m+r,0.)]
        for p,q in zip(line,line[1:]):
            f.face([(p[0],0.,p[1]),(p[0],depth,p[1]),(q[0],depth,q[1]),(q[0],0.,q[1])],trim or mat)
        if back:
            f.face([(x,depth,z) for x,z in reversed(line)],back)
        if trim:
            opening(f.child(m,0.,0.),2.*r,spring,r,.3*r if r > .3 else .07,trim,None,n,.03)


# --- Farol de Santa Marta --------------------------------------------------------------------

shaft_foot, field = .42, 1.27          # height of the plinth and of each of the five fields of tiles


def lighthouse():
    f = Frame('Farol de Santa Marta',*farol_at,terraco,norte)
    sq = sqrt(2.)
    lathe(f,[(-.1,1.34*sq),(.1,1.34*sq),(.12,1.27*sq),(shaft_foot-.06,1.27*sq),(shaft_foot,1.16*sq)],'Lioz',4,pi/4)
    half = lambda z: 1.13-.012*(z-shaft_foot)
    for k in range(5):
        z0, z1 = shaft_foot+field*k, shaft_foot+field*(k+1)
        lathe(f,[(z0,half(z0)*sq),(z1,half(z1)*sq)],'Azulejo azul' if k%2 else 'Azulejo branco',4,pi/4,lid=False)
    top = shaft_foot+5.*field
    # Windows light the stair. The door opens towards the keepers' houses.
    for turn,openings in ((0.,((0.,1.2),(0.,3.74),(0.,6.12))),(90.,((0.,2.42),(0.,4.96))),(270.,((0.,3.74),))):
        a = radians(turn)
        for x,z in openings:
            g = f.child(half(z)*sin(a),-half(z)*cos(a),0.,turn)
            window(g,x,z,.26,.436,vidros[1 if z > 3. else 2],'Lioz',.066,bars='Azul escuro')
            g.box(x,-.058,z+.266,.466,.095,.069,'Lioz')
    g = f.child(-1.16,0.,0.,270.)
    opening(g.child(0.,-.02,.1),.42,.62,.21,.08,'Lioz','Porta')
    # Cornice, brackets and gallery.
    lathe(f,[(top-.1,half(top)*sq),(top-.06,(half(top)+.05)*sq),(top+.02,(half(top)+.07)*sq),(top+.05,(half(top)+.02)*sq)],'Lioz',4,pi/4,lid=False)
    for k in range(4):
        g = f.child(turn=90.*k)
        for i in range(5):
            x = -.86+.43*i
            g.shape([(x+s*.05,y,z) for s in (-1,1) for y,z in ((-half(top),top+.02),(-half(top),top+.24),(-1.32,top+.24),(-1.32,top+.17))],
                    [(0,3,2,1),(4,5,6,7),(0,4,7,3),(3,7,6,2)],'Lioz')
    deck = top+.24
    lathe(f,[(deck-.02,1.36*sq),(deck+.02,1.42*sq),(deck+.08,1.42*sq)],'Lioz',4,pi/4)
    deck += .08
    for k in range(4):
        g = f.child(turn=90.*k)
        for i in range(8):
            x = -1.34+2.68*i/8.
            g.tube((x,-1.34,deck),(x,-1.34,deck+.44),.022 if i == 0 else .011,'Branco',n=4)
        for z in (.15,.3,.44):
            g.tube((-1.34,-1.34,deck+z),(1.34,-1.34,deck+z),.018 if z > .4 else .011,'Branco',n=4)
    # The watch room and the red lantern.
    lathe(f,[(deck,.86*sq),(deck+.5,.84*sq),(deck+.52,.92*sq),(deck+.58,.92*sq)],'Cal',4,pi/4)
    g = f.child(0.,-.85,deck)
    panel(g,0.,-.004,.24,.26,.4,'Porta')
    z = deck+.58
    lathe(f,[(z,.68),(z+.05,.68),(z+.05,.6),(z+.26,.6),(z+.28,.64),(z+.31,.64)],'Vermelho do farol',14)
    # Horizontal prisms around the equatorial belt of the Fresnel lens.
    for i in range(7):
        h = z+.31+.087*i
        r = .475+.048*sin((i+.5)*pi/7)
        lathe(f,[(h,r-.034),(h+.063,r),(h+.087,r-.035)],
              'Lente do farol' if 1 < i < 5 else 'Vitral',14,lid=False)
    for i in range(14):
        a, b = [2*pi*(i+j)/14 for j in (0,1)]
        p, q = [(.55*cos(t),.55*sin(t)) for t in (a,b)]
        f.tube((*p,z+.3),(*p,z+.94),.017,'Vermelho do farol',n=4)
        f.tube((*p,z+.62),(*q,z+.62),.013,'Vermelho do farol',n=4)
    lathe(f,[(z+.9,.6),(z+.96,.66),(z+1.,.64),(z+1.16,.48),(z+1.3,.27),(z+1.37,.12),(z+1.41,.14),(z+1.49,.13),(z+1.53,.03)],'Vermelho do farol',14)
    f.tube((0.,0.,z+1.5),(0.,0.,z+1.86),.012,'Ferro',.006,n=4)
    f.face([(-.02,0.,z+1.68),(.22,0.,z+1.65),(.22,0.,z+1.78),(-.02,0.,z+1.75)],'Ferro')
    # Rail round the lantern.
    ring = [(.88*cos(pi*i/8),.88*sin(pi*i/8)) for i in range(17)]
    for p,q in zip(ring,ring[1:]):
        f.tube((*p,z),(*p,z+.28),.009,'Branco',n=3)
        f.tube((*p,z+.28),(*q,z+.28),.011,'Branco',n=3)
    return z


forte = [(1.95,-2.1),(1.75,6.9),(-3.2,7.7),(-7.7,6.7),(-7.9,-1.1),(-3.4,-1.9)]                 # the fort round the lighthouse, as (east, north)


def fort():
    """The little fort of the seventeenth century: battered walls, embrasures towards the sea and a paved terrace."""
    f = Frame('Forte de Santa Marta',*farol_at,terraco,norte)
    wall(f,forte,-2.1,.2,0.,'Cantaria do forte','Lioz',.1,.34)
    f.face([(*p,.0) for p in inset(forte,.3)],'Calçada')
    for i in range(6):
        middle, length, turn = along(forte,i)
        g = f.child(*middle,0.,turn)
        g.box(0.,-.02,-.14,length+.06,.1,.09,'Lioz')
        guns = {0:4,5:3,4:3}.get(i,0)
        if not guns:
            g.box(0.,.17,.34,length-.2,.3,.28,'Cantaria do forte')
            g.box(0.,.17,.5,length-.16,.36,.05,'Lioz')
            continue
        # Merlons with splayed cheeks between the embrasures.
        pitch_ = length/guns
        for k in range(guns+1):
            a, b = max(-length*.5+(.4 if (i-1)%6 in (0,4,5) else .02),(k-.5)*pitch_-length*.5+.13), min(length*.5-.02,(k+.5)*pitch_-length*.5-.13)
            for lo,hi,z0,z1,mat in ((0.,.34,.2,.5,'Cantaria do forte'),(-.03,.37,.5,.55,'Lioz')):
                u, v = (.09 if 0 < k else 0.), (.09 if k < guns else 0.)
                g.shape([(a-u*0.,lo,z0),(b+v*0.,lo,z0),(b-v,hi,z0),(a+u,hi,z0),(a,lo,z1),(b,lo,z1),(b-v,hi,z1),(a+u,hi,z1)],
                        [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
    return f


def museum(rng):
    """The keepers' houses, now the lighthouse museum, clad in white tiles from the foot to the ridge, and the low white wing beside them."""
    f = Frame('Museu do Farol',*farol_at,terraco,norte)
    white = 'Azulejo do museu'
    for x,d,w,l,h,turn in ((-5.9,.6,1.75,3.1,1.12,0.),(-3.5,3.5,1.75,3.1,1.12,0.),(-.35,5.4,1.7,3.,1.1,90.)):
        g = f.child(x,d,0.,turn)
        g.box(0.,0.,h*.5,w,l,h,white)
        rise = .62
        g.shape([(-w*.5,-l*.5,h),(w*.5,-l*.5,h),(w*.5,l*.5,h),(-w*.5,l*.5,h),(0.,-l*.5,h+rise),(0.,l*.5,h+rise)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],white)
        for turned,out,span in ((0.,l*.5,w),(90.,w*.5,l),(180.,l*.5,w),(270.,w*.5,l)):
            a = radians(turned)
            side = g.child(out*sin(a),-out*cos(a),0.,turned)
            for k in range(1 if span == w else 3):
                u = 0. if span == w else (k-1)*span*.3
                door = k == 1 or span == w
                glass = vidros[rng.choice((0,1,2))]
                high = .89 if door else .406
                z = .491 if door else .594
                window(side,u,z,.346,high,glass,'Cal antiga',.056,bars=None)
                for s in (-1,1):
                    panel(side,u+.155*s,-.021,z,.038,high,'Azul escuro')
                panel(side,u,-.024,z+high*.28,.31,.022,'Inox')
                if door:
                    side.box(u+.093,-.031,z,.018,.027,.164,'Inox')
            if span == w:
                for j in range(4):
                    side.box(0.,-.026,1.21+j*.044,.278,.053,.021,'Inox')
                side.box(-.423,-.033,.593,.207,.076,.371,'Azul escuro')
                for j in range(3):
                    panel(side,-.423,-.074,.684-j*.051,.13 if j==0 else .089,.019,'Pano')
            else:
                side.box(0.,-.023,h-.026,l-.031,.069,.044,'Lioz')
    f.box(-7.05,3.,.36,.85,6.2,.72,'Cal')
    for i in range(6):
        panel(f.child(-6.62,.6+.95*i,0.,90.),0.,-.006,.34,.5,.5,vidros[(3,5,2)[i%3]])
    f.box(-1.2,1.,.05,1.6,2.6,.1,'Lajedo')
    # A shallow sheet of water and stone benches in the courtyard.
    f.box(-3.6,.1,.06,1.5,.5,.12,'Lioz')
    f.box(-3.6,.1,.117,1.371,.394,.038,'Poça')
    for x,d,l in ((-4.6,-1.1,1.4),(-1.9,-1.25,1.1),(.95,3.2,.24)):
        f.box(x,d,.12,l,.22,.24,'Lioz')
    for x,d in ((-6.6,-.7),(1.2,.4),(1.1,4.9)):
        # Old guns on the battery.
        g = f.child(x,d,0.,90. if x > 0. else 0.)
        g.box(0.,.1,.1,.26,.44,.12,'Madeira')
        g.tube((0.,.3,.24),(0.,-.42,.27),.075,'Ferro',.055,n=7)
    # Visitors on the battery, by an observation telescope.
    tour = Random(2019)
    for x,d,a,h in ((1.254,1.494,102.,.665),(1.125,1.788,111.,.46),(1.196,2.586,83.,.62),
                    (-3.218,-1.08,-30.,.651),(-2.852,-1.027,-77.,.601),(-5.171,-1.013,-8.,.562)):
        person(f.child(x,d,0.,a),tour,h)
    g = f.child(1.427,2.586,0.,90.)
    lathe(g,[(0.,.122),(.044,.126),(.112,.048),(.468,.036),(.529,.071)],'Inox',8)
    g.tube((0.,.142,.546),(0.,-.222,.595),.064,'Azul escuro',.099,n=9)
    g.tube((0.,-.21,.595),(0.,-.257,.598),.1,'Inox',n=9)
    g.tube((0.,-.249,.598),(0.,-.268,.599),.071,'Vidro escuro',n=9)


# --- Casa de Santa Maria and the cove ----------------------------------------------------------

casa_at, casa_turn, casa_z = (2.5,8.6), -28., 1.62
courses('Azulejo em painel','f1efe6','3f74b4','dfe3e2',.075,square_on,1.,0.,.85,.35,.05,(9.,9.,9.))


def balustrade(f, a, b, z, h=.24, step=.12, mat='Lioz'):
    """Turned posts under a rail between two points of the plan."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(a[0],a[1],z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.box(n*.5,0.,.02,n+.06,.09,.04,mat)
    g.box(n*.5,0.,h,n+.06,.1,.04,mat)
    count = max(2,round(n/step))
    for i in range(count+1):
        x = n*i/count
        if i%6 == 0 or i == count:
            g.box(x,0.,h*.5,.07,.09,h,mat)
        else:
            g.tube((x,0.,.04),(x,0.,h-.02),.018,mat,.018,n=5)


def chimney(f, x, d, z0, z1, w=.24, mat='Cal'):
    """A tall whitewashed chimney with a tiled cap."""
    f.box(x,d,(z0+z1)*.5,w,w*.8,z1-z0,mat)
    f.box(x,d,z1+.02,w+.07,w*.8+.07,.05,'Telha')
    for s in (-1,1):
        f.box(x+s*w*.32,d,z1+.1,.05,w*.7,.13,mat)
    f.shape([(x-w*.62,d-w*.55,z1+.16),(x+w*.62,d-w*.55,z1+.16),(x+w*.62,d+w*.55,z1+.16),(x-w*.62,d+w*.55,z1+.16),(x,d-w*.55,z1+.28),(x,d+w*.55,z1+.28)],
            [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],'Telha')


def santa_maria(rng):
    """Raul Lino's house of 1902 on the edge of the cove: three wings of different height, ochre and white, with tiled walls."""
    f = Frame('Casa de Santa Maria',*casa_at,casa_z,casa_turn)
    # The south wing, two floors high, with a loggia in front.
    f.box(0.,1.15,1.05,3.7,2.3,2.1,'Ocre')
    hipped(f,0.,1.15,2.12,3.7,2.3,.72,.16,.12,5)
    g = f.child(0.,0.)
    panel(g,-1.53,-.005,.3,.6,.6,'Azulejo em painel')
    panel(g,1.53,-.005,.3,.6,.6,'Azulejo em painel')
    for x in (-1.5,-.5,.5,1.5):
        window(g,x,1.5,.3,.52,vidro(rng,True),'Lioz',.055)
        for s in (-1,1):
            g.box(x+s*.27,-.022,1.5,.15,.03,.52,'Portadas')
    g.box(0.,-.02,1.06,3.74,.06,.05,'Lioz')
    porch = f.child(0.,-.78)
    arcade(porch,-1.22,1.22,3,1.02,.3,.5,.14,'Cal','Azulejo em painel',8)
    for s in (-1,1):
        side = f.child(s*1.22,-.39,0.,90.*s)
        arcade(side,-.39,.39,1,1.02,.24,.5,.14,'Cal','Azulejo em painel',8)
    f.box(0.,-.39,.01,2.5,.84,.04,'Calçada')
    f.box(0.,-.4,1.05,2.62,.92,.08,'Lioz')
    for a,b in (((-1.26,-.8),(1.26,-.8)),((-1.26,-.8),(-1.26,-.02)),((1.26,-.8),(1.26,-.02))):
        balustrade(f,a,b,1.09)
    f.box(0.,-.02,.4,.5,.05,.8,'Porta')
    # The wing along the cove, with an arcade towards the water.
    f.box(.86,4.25,.92,2.,3.9,1.84,'Cal')
    hipped(f,.86,4.25,1.86,2.,3.9,.62,.14,.12,9)
    g = f.child(1.86,4.25,0.,90.)
    for i in range(5):
        x = -1.6+.8*i
        opening(g.child(x),.42,.44,.21,.06,'Lioz','Vitral' if i%2 else 'Sombra')
        if i < 4:
            panel(g,x+.4,-.005,.3,.22,.6,'Azulejo em painel')
        window(g,x,1.38,.26,.42,vidro(rng,True),'Lioz',.05)
        for s in (-1,1):
            g.box(x+s*.23,-.02,1.38,.13,.03,.42,'Portadas')
    g.box(0.,-.02,.86,3.9,.06,.05,'Lioz')
    # The little tower, two storeys above the roofs.
    t = f.child(-1.32,2.75)
    t.box(0.,0.,1.72,1.16,1.16,3.44,'Cal')
    t.box(0.,0.,2.5,1.22,1.22,.06,'Lioz')
    for k in range(4):
        g = t.child(turn=90.*k).child(0.,-.58)
        for s in (-1,1):
            opening(g.child(s*.23,0.,2.78),.24,.26,.12,.045,'Lioz',vidros[(2,4,3,5)[k]])
        panel(g,0.,-.005,3.3,1.12,.16,'Azulejo em painel')
    hipped(t,0.,0.,3.46,1.16,1.16,.62,.14,.11,3)
    lathe(t.child(0.,0.,4.06),[(0.,.05),(.1,.07),(.2,.02)],'Telha',6)
    # The low wing on the garden side and the chimneys.
    f.box(-2.6,1.5,.55,1.5,2.,1.1,'Cal')
    hipped(f,-2.6,1.5,1.12,1.5,2.,.42,.12,.12,14)
    g = f.child(-2.6,.5)
    for x in (-.36,.36):
        window(g,x,.58,.28,.46,vidro(rng,True),'Lioz',.05)
    panel(g,0.,-.005,.16,1.5,.32,'Azulejo em painel')
    side = f.child(-3.35,1.5,0.,270.)
    for x in (-.5,.4):
        window(side,x,.6,.28,.44,vidro(rng,True),'Lioz',.05)
    chimney(f,.7,1.55,2.4,3.42)
    chimney(f,1.25,3.6,2.1,3.05,.22)
    chimney(f,-2.5,2.1,1.3,2.15,.2,'Ocre')
    # A dovecote on the garden wall.
    g = f.child(-3.2,3.6)
    lathe(g,[(-.3,.3),(1.15,.27),(1.17,.33),(1.2,.33)],'Cal',10)
    lathe(g,[(1.2,.36),(1.62,.02)],'Telha',10)
    return f


enseada = [(-3.9,-2.3),(1.3,-2.6),(2.8,-1.3),(2.9,3.2),(2.7,6.5),(-1.4,6.9),(-3.9,5.)]          # the terrace of the house, in its own axes


def cove_walls():
    """The walled terrace that carries the house above the water, with a stair down to the rocks."""
    f = Frame('Muralha da enseada',*casa_at,casa_z,casa_turn)
    wall(f,enseada,-2.2,.16,.0,'Cantaria da ponte','Lioz',.1,.16)
    f.face([(*p,.0) for p in inset(enseada,.14)],'Lajedo')
    for i in (0,1,2):
        middle, length, turn = along(enseada,i)
        g = f.child(*middle,0.,turn)
        balustrade(g,(-length*.5+.1,.08),(length*.5-.1,.08),.16)
        for k in range(max(1,int(length/1.4))):
            x = -length*.5+.7+1.4*k
            g.shape([(x-.16,-.36,-2.2),(x+.16,-.36,-2.2),(x+.14,-.02,-.12),(x-.14,-.02,-.12),(x-.16,0.,-2.2),(x+.16,0.,-2.2)],[(0,1,2,3),(1,5,2),(0,3,4)],'Cantaria da ponte')
    # Arches of the old boathouse in the wall below the wing.
    middle, length, turn = along(enseada,2)
    g = f.child(*middle,-1.62,turn).child(0.,-.17)
    for x in (-1.1,.3,1.6):
        opening(g.child(x),.56,.5,.28,.1,'Lioz','Sombra')


# --- The bridge and the palace -------------------------------------------------------------------

ponte_at, ponte_turn, tabuleiro = (8.75,18.1), -13., 1.5


def bridge():
    """The stone bridge of the 1870s that carries the coast road over the mouth of the Mochos stream."""
    x, d = ponte_at
    low = mar(d)-.3
    f = Frame('Ponte de Santa Marta',x,d,low,ponte_turn)
    top, half, r, spring = tabuleiro-low, .72, 1.05, .66
    for turn in (0.,180.):
        g = f.child(0.,0.,0.,turn).child(0.,-half)
        arcade(g,-2.5,2.5,1,top,r,spring,half*2. if turn == 0. else .01,'Cantaria da ponte',None,14)
        opening(g,2.*r,spring,r,.16,'Lioz',None,14,.03)
        g.box(0.,-.02,top-.02,5.,.1,.08,'Lioz')
        g.box(0.,.08,top+.16,5.,.16,.32,'Cantaria da ponte')
        g.box(0.,.08,top+.34,5.06,.22,.05,'Lioz')
        for i in range(4):
            u = -1.68+1.12*i
            g.box(u,-.01,top+.17,.62,.03,.2,'Azulejo em painel')
        for u in (-2.5,2.5):
            g.box(u,.06,top+.24,.26,.28,.5,'Lioz')
            g.shape([(u-.15,-.1,top+.49),(u+.15,-.1,top+.49),(u+.15,.22,top+.49),(u-.15,.22,top+.49),(u,.06,top+.68)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Lioz')
    f.face([(-2.5,-half,top+.01),(2.5,-half,top+.01),(2.5,half,top+.01),(-2.5,half,top+.01)],'Asfalto')
    return f


palacio_at, palacio_turn = (9.7,25.2), -33.


def battlements(f, a, b, z, mat, h=.2, step=.24, thick=.12):
    """Pointed merlons along a wall."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(a[0],a[1],z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    count = max(1,round(n/step))
    for i in range(count):
        x, w = n*(i+.5)/count, n/count*.3
        g.shape([(x-w,0.,0.),(x+w,0.,0.),(x+w,thick,0.),(x-w,thick,0.),(x-w,0.,h*.6),(x+w,0.,h*.6),(x+w,thick,h*.6),(x-w,thick,h*.6),(x,0.,h),(x,thick,h)],
                [(0,1,5,8,4),(1,2,6,5),(2,3,7,9,6),(3,0,4,7),(4,8,9,7),(8,5,6,9)],mat)


def palace(rng):
    """The Torre de São Sebastião, built about 1900 for Jorge O'Neill, now the museum of the Counts of Castro Guimarães."""
    x, d = palacio_at
    f = Frame('Palácio Condes de Castro Guimarães',x,d,chao(x,d)-.02,palacio_turn)
    stone, trim = 'Cantaria do palácio', 'Lioz'
    # High plinth with buttresses, where the sea reaches the foot at high tide.
    prism(f,[(-3.2,-2.1),(2.9,-2.1),(3.1,2.4),(-3.2,2.4)],-1.6,.16,'Cantaria da ponte','Lajedo')
    for i in range(6):
        u = -2.9+1.12*i
        f.shape([(u-.16,-2.46,-1.5),(u+.16,-2.46,-1.5),(u+.12,-2.1,.02),(u-.12,-2.1,.02),(u-.16,-2.1,-1.5),(u+.16,-2.1,-1.5)],[(0,1,2,3),(1,5,2),(0,3,4)],'Cantaria da ponte')
    battlements(f,(-3.2,-2.1),(2.9,-2.1),.16,stone,.24)
    # The house round its cloister.
    f.box(.3,.3,.95,4.4,2.5,1.9,stone)
    f.box(.3,.3,1.93,4.5,2.6,.07,trim)
    hipped(f,.3,.35,1.97,4.0,2.1,.55,.04,.13,21)
    for a,b in (((-1.9,-.98),(2.52,-.98)),((2.52,-.98),(2.52,1.56))):
        battlements(f,a,b,1.96,stone)
    g = f.child(.3,-.95)
    opening(g.child(-.7,0.,.32),1.,.52,.5,.12,trim,'Vitral',12)
    for s in (-1,1):
        g.tube((-.7+s*.17,-.02,.32),(-.7+s*.17,-.02,1.26),.025,trim,n=5)
    for u in (.55,1.2,1.85):
        opening(g.child(u,0.,.3),.32,.5,.16,.06,trim,vidro(rng,True))
        opening(g.child(u,0.,1.2),.24,.34,.12,.05,trim,vidro(rng,True))
    g = f.child(2.5,.3,0.,90.)
    arcade(g.child(0.,-.02),-1.2,1.2,3,1.02,.28,.5,.1,stone,None,8,'Sombra')
    for u in (-.8,0.,.8):
        opening(g.child(u,0.,1.24),.24,.32,.12,.05,trim,vidro(rng,True))
    # The great tower: square for three floors, then octagonal under a tiled cone.
    t = f.child(-2.05,-.9)
    t.box(0.,0.,1.35,1.36,1.36,3.3,stone)
    for z in (1.02,2.06):
        t.box(0.,0.,z,1.42,1.42,.06,trim)
    for k in range(4):
        g = t.child(turn=90.*k).child(0.,-.68)
        opening(g.child(0.,0.,.34),.36,.36,.18,.06,trim,vidros[(3,5,2,4)[k]])
        for s in (-1,1):
            opening(g.child(s*.2,0.,1.28),.24,.36,.12,.05,trim,vidros[(5,3,2,4)[k]])
        g.box(0.,-.14,2.2,.74,.3,.06,trim)
        for u in (-.33,-.11,.11,.33):
            g.box(u,-.26,2.32,.03,.03,.2,trim)
        g.box(0.,-.26,2.43,.74,.05,.04,trim)
        opening(g.child(0.,0.,2.24),.28,.38,.14,.05,trim,vidros[(4,2,5,3)[k]])
    lathe(t,[(2.96,.7*sqrt(2.)),(3.02,.78*sqrt(2.)),(3.08,.78*sqrt(2.))],trim,4,pi/4)
    for k in range(4):
        g = t.child(turn=90.*k)
        battlements(g,(-.76,-.76),(.76,-.76),3.08,stone,.2,.25,.1)
    lathe(t,[(3.06,.56),(4.02,.56),(4.05,.64),(4.12,.64)],stone,8)
    for k in range(8):
        opening(t.child(turn=45.*k).child(0.,-.56*cos(pi/8),3.36),.2,.34,.1,.04,trim,vidros[(3,2,5,4)[k%4]],6)
    lathe(t,[(4.12,.7),(4.3,.58),(5.05,.06),(5.12,.07),(5.2,.01)],'Telha',12)
    t.tube((0.,0.,5.15),(0.,0.,5.5),.012,'Ferro',.006,n=4)
    # The round tower on the other corner, and the chimney.
    t = f.child(2.52,-1.)
    lathe(t,[(-.2,.5),(2.22,.46),(2.26,.54),(2.34,.54)],stone,12)
    lathe(t,[(2.34,.56),(3.2,.02)],'Telha',12)
    for a in (-20.,25.,70.):
        for z in (.5,1.4):
            opening(t.child(turn=a).child(0.,-.485,z),.18,.3,.09,.04,trim,vidro(rng,True),6)
    chimney(f,.9,.9,2.2,3.1,.24,'Cal antiga')
    return f


# --- The road to Guincho -------------------------------------------------------------------------

def small(d):
    """How much smaller things are drawn behind the cove. The plan is compressed towards the horizon."""
    return float(np.interp(d,(0.,9.,18.,30.,46.,62.,90.),(1.,.8,.64,.46,.32,.23,.15)))


ao_longo = cos(radians(ponte_turn)), sin(radians(ponte_turn))           # the way over the bridge, from west to east
estrada = curve([(30.,44.),(26.,43.),(21.,41.),(17.,36.6),(16.4,31.),(16.,26.6),(14.,23.),(12.6,20.),(ponte_at[0]+2.6*ao_longo[0],ponte_at[1]+2.6*ao_longo[1]),(ponte_at[0]-2.6*ao_longo[0],ponte_at[1]-2.6*ao_longo[1]),
                 (3.9,20.1),(1.,21.),(-2.2,20.8),(-4.2,20.2),(-5.8,21.2)]+[at_sea(u,d) for u,d in ((-4.8,24.4),(-4.3,28.),(-5.3,31.6),(-6.2,35.6),(-4.9,41.5),(-3.3,46.5),(-4.4,53.),(-5.,59.),(-4.1,66.),(-2.,76.),(-.4,86.))],.3)
plots = []          # what stands on the ground, as (x, d, radius)


def lay(x, d):
    """The road surface: the ground, or the deck of the bridge."""
    u, v = (x-ponte_at[0])*ao_longo[0]+(d-ponte_at[1])*ao_longo[1], (d-ponte_at[1])*ao_longo[0]-(x-ponte_at[0])*ao_longo[1]
    if abs(v) < 1.6 and abs(u) < 5.:
        t = float(ease((5.-abs(u))/2.3))
        return chao(x,d)*(1.-t)+(tabuleiro+.012)*t if abs(u) > 2.5 else tabuleiro+.012
    return chao(x,d)


def ribbon(f, line, r0, r1, lift, mat, ground=lay, wide=True):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        k, l = (small(p[1])/.64,small(q[1])/.64) if wide else (1.,1.)
        quad = [beside(p,r0*k),beside(p,r1*k),beside(q,r1*l),beside(q,r0*l)]
        f.face([(x,d,ground(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def from_road(x, d):
    """Distance from the middle of the road, measured in its own width."""
    p = min(estrada,key=lambda p: (p[0]-x)**2+(p[1]-d)**2)
    return hypot(p[0]-x,p[1]-d)/(small(p[1])/.64)


def coast_road():
    f = Frame('Avenida Rei Humberto II')
    ribbon(f,estrada,-.56,.56,.03,'Asfalto')
    walk = Frame('Passeio marítimo')
    ribbon(walk,estrada,-.98,-.56,.05,'Calçada')
    ribbon(walk,[p for p in estrada if p[0] < 1.],-1.32,-1.02,.045,'Ciclovia')
    ribbon(walk,estrada,.56,.8,.05,'Calçada')
    # Retaining walls wherever an edge of the road stands clear of the ground.
    for p,q in zip(estrada,estrada[1:]):
        if max(hypot(r[0]-ponte_at[0],r[1]-ponte_at[1]) for r in (p,q)) < 2.5 or p[1] > 46.:
            continue
        for r in (-.98,.8):
            i, j = beside(p,r*small(p[1])/.64), beside(q,r*small(q[1])/.64)
            z, y = lay(*i)+.05, lay(*j)+.05
            if max(z-chao(*i),y-chao(*j)) > .1:
                quad = [(*j,min(y-.1,chao(*j)-.4)),(*i,min(z-.1,chao(*i)-.4)),(*i,z),(*j,y)]
                f.face(quad if r < 0. else quad[::-1],'Cantaria da ponte')
    lines = Frame('Marcas da estrada')
    for i in range(0,len(estrada)-1,3):
        ribbon(lines,estrada[i:i+2],-.02,.02,.036,'Branco')


def person(f, rng, h=.55):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Branco','Branco','Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás','Azul escuro'))
    legs, skin = rng.choice(('Azul escuro','Azul escuro','Cal','Azul','Pele')), rng.choice(('Pele','Pele','Pele clara','Pele morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Cal')),.045*h,n=6)


def car(f, l, paint, van=False, lit=True):
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .36*l
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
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


def cyclist(f, l, cloth):
    for x in (-.32,.32):
        ring = [(x*l+.2*l*cos(pi*k/5),0.,.2*l+.2*l*sin(pi*k/5)) for k in range(11)]
        f.line(ring,.016*l,'Borracha',n=3)
    f.line([(-.32*l,0.,.2*l),(-.08*l,0.,.5*l),(.24*l,0.,.52*l),(.32*l,0.,.2*l)],.018*l,cloth,n=3)
    f.tube((-.12*l,0.,.6*l),(.1*l,0.,.92*l),.075*l,cloth,.085*l,n=5)
    f.tube((-.1*l,.04*l,.6*l),(.02*l,.05*l,.24*l),.05*l,'Azul escuro',n=4)
    f.tube((.1*l,0.,.88*l),(.26*l,0.,.6*l),.03*l,'Pele',n=3)
    f.lump(.15*l,0.,1.03*l,.07*l,.065*l,.08*l,'Branco',n=6,bands=2)


def traffic(rng):
    paints = ('Branco','Branco','Inox','Inox','Encarnado','Azul','Azul escuro','Cinza','Amarelo','Azul claro')
    f, wheels, folk = Frame('Automóveis'), Frame('Ciclistas'), Frame('Passeantes da avenida')
    i = 6
    while i < len(estrada)-6:
        p, k = estrada[i], small(estrada[i][1])
        s = rng.choice((-1,1))
        x, d = beside(p,s*.28*k/.64)
        if abs(lens.see(x,d,0.)[0]) < 23.:
            car(f.child(x,d,lay(x,d)+.035,degrees(p[2])+(0. if s > 0 else 180.)),.95*k,rng.choice(paints),rng.random() < .24)
        i += rng.randint(7,17)
    for i in range(60,len(estrada)-4,13):
        p, k = estrada[i], small(estrada[i][1])
        if p[0] < 0. and rng.random() < .75:
            x, d = beside(p,-1.17*k/.64)
            cyclist(wheels.child(x,d,lay(x,d)+.05,degrees(p[2])+rng.choice((0.,180.))),.42*k,rng.choice(('Encarnado','Amarelo','Azul','Branco','Laranja')))
    for i in range(4,len(estrada),3):
        p, k = estrada[i], small(estrada[i][1])
        for _ in range(rng.choice((0,1,1,2))):
            x, d = beside(p,(rng.uniform(-.94,-.62) if rng.random() < .75 else rng.uniform(.6,.76))*k/.64)
            if abs(lens.see(x,d,0.)[0]) < 23.:
                person(folk.child(x,d,lay(x,d)+.05,rng.uniform(0.,360.)),rng,.58*k)


def lamppost(f, h, watts=0.):
    """The iron lamps of the seafront, with a lantern on a curved arm."""
    f.tube((0.,0.,0.),(0.,0.,h),.02,'Ferro',.013,n=5)
    f.box(0.,0.,.05,.07,.07,.1,'Ferro')
    f.line([(0.,0.,h),(0.,-.1,h+.07),(0.,-.2,h+.03)],.011,'Ferro',n=4)
    f.shape([(u*.035,-.2+v*.035,h-.12) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(u*.06,-.2+v*.06,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Lanterna')
    f.box(0.,-.2,h+.02,.15,.15,.035,'Ferro')
    if watts:
        glow(f,'Candeeiro da avenida',(0.,-.24,h-.2),watts,.12,'ffc887')


def street_lamps():
    """Lamps along the road and the quay. Only those near the cove throw light of their own, the others glow."""
    f = Frame('Candeeiros da avenida')
    for i in range(3,len(estrada)-6,6):
        p = estrada[i]
        k = small(p[1])/.64
        if p[0] < 0. and p[1] > 24. and (i//6)%(3 if p[1] < 40. else 5):
            continue
        x, d = beside(p,-.9*k if p[0] < ponte_at[0] else .7*k)
        if d > 62. or abs(lens.see(x,d,0.)[0]) > 23.:
            continue
        near = p[1] < 26. and (i//6)%2 == 0 or p[0] > 15. and (i//6)%3 == 0
        lamppost(f.child(x,d,lay(x,d)+.04,degrees(p[2])+(180. if p[0] < ponte_at[0] else 0.)),1.3*k,9.*k if near else 0.)
    f = Frame('Candeeiros do cais')
    for n,i in enumerate(range(5,len(cais)-2,6)):
        x, d = beside(cais[i],.0)
        lamppost(f.child(x,d,mar(d)+.52,degrees(cais[i][2])+180.),1.05,8. if n%2 == 0 else 0.)


def floodlights():
    """Projectors on the rocks and terraces. In the evening the sun does the work."""
    dim = dict(dawn=.16,evening=.07,dusk=.7)
    f = Frame('Projectores do farol',*farol_at,terraco,norte)
    for x,d,to in ((-.5,-7.4,(0.,-1.1,4.6)),(7.4,.5,(1.1,0.,4.6))):
        glow(f,'Farol de Santa Marta',(x,d,1.3),190.,.7,'ffe6c6',to,**dim)
    for x,d,to in ((-5.4,-4.6,(-5.4,-1.4,-.5)),(5.,5.6,(1.9,4.9,-.5))):
        glow(f,'Forte de Santa Marta',(x,d,-.2),24.,.5,'ffc98e',to,**dim)
    for x,d in ((-4.7,1.7),(-1.9,2.6)):
        glow(f,'Pátio do museu',(x,d,.9),9.,.2,'ffd8a4',**dim)
    f = Frame('Projectores da casa',*casa_at,casa_z,casa_turn)
    glow(f,'Alpendre',(0.,-.42,.82),7.,.12,'ffc27c',**dim)
    glow(f,'Terraço da casa',(-2.,-1.6,.5),13.,.2,'ffc98e',(-.8,.2,1.2),**dim)
    glow(f,'Ala da enseada',(2.72,4.4,.12),11.,.2,'ffd096',(1.86,4.2,1.3),**dim)
    f = Frame('Projectores da ponte',*ponte_at,mar(ponte_at[1]),ponte_turn)
    glow(f,'Arco da ponte',(0.,-.1,.3),12.,.2,'ffc27c',**dim)
    x, d = palacio_at
    f = Frame('Projectores do palácio',x,d,chao(x,d),palacio_turn)
    for name,at,watts,to in (('fachada',(.9,-4.2,-.2),46.,(.4,-1.,1.1)),('torre',(-3.1,-4.1,.3),52.,(-2.05,-1.5,3.2)),('torreão',(4.6,-2.6,-.1),24.,(2.6,-1.,1.3))):
        glow(f,'Palácio • '+name,at,watts,.4,'ffcb92',to,**dim)
    x, d = -5.7,13.7
    f = Frame('Projectores do hotel',x,d,chao(x,d),norte)
    glow(f,'Hotel',(.3,-1.5,.35),13.,.2,'ffd29a',(.2,0.,1.),**dim)


# --- Marina --------------------------------------------------------------------------------------

def outer_mole(rng):
    """The breakwater of the marina: rock armour to the sea, a parapet and a walk behind it, and the light on its head."""
    f = Frame('Molhe da marina')
    line, top = curve(molhe,.5), .7
    for p,q in zip(line,line[1:]):
        for r0,r1,z0,z1,mat,cap in ((-.8,.95,-1.2,top,'Pedra do molhe','Lajedo'),(.62,.95,top,top+.46,'Pedra do molhe','Lioz')):
            a, b, c, e = beside(p,r0), beside(q,r0), beside(q,r1), beside(p,r1)
            f.face([(*b,z0),(*a,z0),(*a,z1),(*b,z1)],mat)
            f.face([(*e,z0),(*c,z0),(*c,z1),(*e,z1)],mat)
            f.face([(*a,z1),(*e,z1),(*c,z1),(*b,z1)],cap)
    # The round head and its light.
    x, d, h = line[-1]
    g = f.child(x,d,0.)
    lathe(g,[(-1.2,1.35),(top,1.3)],'Pedra do molhe',16,lid=False)
    g.face([(1.3*cos(2*pi*i/16),1.3*sin(2*pi*i/16),top+.004) for i in range(16)],'Lajedo')
    t = Frame('Farolim do molhe',x,d-.1,top)
    lathe(t,[(0.,.42),(.12,.42),(.14,.3),(.3,.27)],'Lioz',10)
    for k in range(4):
        lathe(t,[(.3+.36*k,.25-.012*k),(.66+.36*k,.238-.012*k)],'Verde' if k%2 else 'Branco',10,lid=False)
    lathe(t,[(1.74,.24),(1.78,.3),(1.82,.3)],'Branco',10)
    lathe(t,[(1.82,.13),(2.02,.13)],'Luz verde',8)
    lathe(t,[(2.02,.17),(2.12,.05),(2.16,.02)],'Verde',8)
    glow(t,'Farolim do molhe',(-.5,-.5,2.),5.,.1,'7dffc0',dawn=.5,evening=.3)
    # Rock armour, heaviest at the head.
    rocks = Frame('Enrocamento')
    for i,p in enumerate(line):
        near = float(np.interp(p[1],(-30.,8.),(1.25,.8)))
        for _ in range(7):
            r = .95+abs(rng.gauss(0.,.62))
            a, b = beside(p,r)
            s = rng.uniform(.2,.42)*near
            z = max(-.15,.6-.62*(r-.95))+rng.uniform(-.12,.1)
            rocks.child(a+rng.uniform(-.2,.2),b+rng.uniform(-.2,.2),z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.65,.95),s*rng.uniform(.55,.85),
                'Rocha molhada' if z < .08 and rng.random() < .7 else rng.choice(('Enrocamento','Enrocamento claro')),rng,n=6)
    for i in range(46):
        a = rng.uniform(.62*pi,2.02*pi)
        r = 1.35+abs(rng.gauss(0.,.55))
        s, z = rng.uniform(.28,.52), max(-.15,.5-.62*(r-1.35))
        rocks.child(x+r*cos(a),d+r*sin(a),z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*.8,s*.72,'Rocha molhada' if z < .06 else rng.choice(('Enrocamento','Enrocamento claro')),rng,n=6)
    folk, posts = Frame('Passeantes do molhe'), Frame('Candeeiros do molhe')
    for i in range(5,len(line)-3,3):
        if rng.random() < .8:
            a, b = beside(line[i],rng.uniform(-.55,.45))
            person(folk.child(a,b,top,rng.uniform(0.,360.)),rng,.5)
    for n,i in enumerate(range(6,len(line)-2,11)):
        a, b = beside(line[i],.53)
        lamppost(posts.child(a,b,top,degrees(line[i][2])),1.25,14. if n%2 == 0 else 0.)
    for i in range(4,len(line)-4,9):
        a, b = beside(line[i],-.68)
        g = f.child(a,b,top)
        lathe(g,[(0.,.06),(.1,.05),(.12,.09),(.16,.08)],'Ferro',6)


def hull(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madeira'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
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


def moored(f, l, band, rng, sail=True):
    """A yacht at its berth, sails furled. Few faces, there are many of them."""
    prism(f,[(-.5*l,-.13*l),(.12*l,-.15*l),(.36*l,-.09*l),(.52*l,0.),(.36*l,.09*l),(.12*l,.15*l),(-.5*l,.13*l)],-.02*l,.13*l,rng.choice(('Branco','Branco','Branco','Azul escuro')),'Branco')
    f.box(-.02*l,0.,.16*l,.4*l,.17*l,.07*l,'Branco')
    f.box(-.02*l,0.,.165*l,.34*l,.176*l,.03*l,'Vidro escuro')
    if not sail:
        f.box(-.08*l,0.,.25*l,.24*l,.17*l,.12*l,'Branco')
        f.box(-.06*l,0.,.255*l,.21*l,.176*l,.05*l,'Vidro escuro')
        return
    h = l*rng.uniform(1.2,1.45)
    f.tube((.08*l,0.,.13*l),(.08*l,0.,h),.012*l,'Inox',.008*l,n=4)
    f.tube((.08*l,0.,.27*l),(-.38*l,0.,.28*l),.026*l,band,n=5)
    f.tube((.09*l,-.09*l,.72*h),(.09*l,.09*l,.72*h),.005*l,'Inox',n=3)
    for x in (.5,-.48):
        f.tube((.08*l,0.,.98*h),(x*l,0.,.13*l),.004*l,'Inox',n=3)


def marina(rng):
    """Pontoons with yachts behind the mole, and the white arcade of shops below the citadel."""
    deck, f = Frame('Pontões da marina'), Frame('Marina de Cascais')
    bands = ('Azul','Azul escuro','Branco','Encarnado','Verde','Azul claro')
    for d,a,b in ((-20.5,18.6,34.),(-13.6,17.6,34.),(-6.8,16.7,34.),(-.2,16.,33.),(6.,15.6,31.),(11.6,18.4,30.)):
        h, tilt, b = mar(d), .035, min(b,lens.reach(d)+2.4)
        k = small(max(0.,d))
        slip = .66*k
        deck.child((a+b)*.5,d+tilt*(b-a)*.5,h+.12,degrees(tilt)).box(0.,0.,0.,b-a,.34*k,.1,'Pontão')
        n = int((b-a)/slip)
        for i in range(n):
            x = a+(i+.5)*slip
            for s in (-1,1):
                if rng.random() < .12:
                    continue
                l = rng.uniform(1.3,1.95)*k
                y = d+tilt*(x-a)+s*(.2*k+.52*l)
                if abs(lens.see(x,y,h)[0]) > 24.3 or to_line(np.array([[x]]),np.array([[y]]),molhe)[0][0,0] < 1.7:
                    continue
                moored(f.child(x,y,h+.02,90.*s+rng.uniform(-2.,2.)),l,rng.choice(bands),rng,rng.random() < .82)
        for i in range(0,n,5):
            x = a+(i+.3)*slip
            deck.box(x,d+tilt*(x-a),h+.32,.07,.07,.34,'Branco')
            deck.box(x,d+tilt*(x-a),h+.5,.09,.09,.05,'Lanterna')
    for x,d in ((21.,-13.),(24.,-.2),(22.,11.8)):
        glow(deck,'Marina',(x,d-.4,mar(d)+1.6),16.,.3,'ffd9a6',dawn=.12,evening=.05)


# --- Citadel and quay ----------------------------------------------------------------------------

cidadela = [(13.7,12.6),(15.4,14.9),(15.1,15.6),(17.6,18.5),(18.3,18.2),(20.9,20.),(20.1,23.4),(18.,23.),(16.,22.4),(14.,19.4),(14.1,18.2),(12.8,15.8)]
adarve = 1.95                      # level of the terrace behind its walls
cais = [p for p in curve(costa,.5) if p[0] > 12.7 and p[1] < 22.5]


def quayside(rng):
    """The quay along the marina with its white shops, awnings and palms."""
    f = Frame('Cais da marina')
    for p,q in zip(cais,cais[1:]):
        a, b, c, e = beside(p,-3.1), beside(p,.3), beside(q,.3), beside(q,-3.1)
        z, y = mar(p[1])+.48, mar(q[1])+.48
        f.face([(*a,z),(*b,z),(*c,y),(*e,y)],'Lajedo')
        f.face([(*b,z-1.2),(*c,y-1.2),(*c,y),(*b,z)],'Pedra do molhe')
        g, h = beside(p,.12), beside(q,.12)
        f.face([(*g,z+.05),(*b,z+.05),(*c,y+.05),(*h,y+.05)],'Lioz')
        f.face([(*b,z),(*c,y),(*c,y+.05),(*b,z+.05)],'Lioz')
    shops, folk = Frame('Lojas da marina'), Frame('Passeantes da marina')
    for i in range(7,len(cais)-3,4):
        p = cais[i]
        x, d = beside(p,-1.75)
        g = shops.child(x,d,mar(p[1])+.47,degrees(p[2]))
        g.box(0.,.45,.34,1.86,.9,.68,'Cal')
        g.box(0.,.4,.7,1.94,1.06,.06,'Branco')
        for k in range(3):
            panel(g,-.6+.6*k,-.006,.27,.48,.44,vidros[rng.choice((3,4,5,5))])
        if i%8 == 3:
            tone = rng.choice(('Azul','Encarnado','Verde','Amarelo'))
            for k in range(6):
                u = -.86+.29*k
                g.shape([(u,0.,.56),(u+.29,0.,.56),(u+.29,-.42,.4),(u,-.42,.4)],[(0,3,2,1)],tone if k%2 else 'Branco')
        else:
            for u in (-.55,.1,.7):
                g.tube((u,-.5,0.),(u,-.5,.42),.012,'Inox',n=4)
                lathe(g.child(u,-.5),[(.36,.26),(.46,.02)],rng.choice(('Branco','Branco','Azul','Creme')),8)
    for _ in range(46):
        p = rng.choice(cais)
        x, d = beside(p,rng.uniform(-1.,.05))
        person(folk.child(x,d,mar(p[1])+.48,rng.uniform(0.,360.)),rng,.36)


def citadel(rng):
    """The bastioned citadel of the seventeenth century, with sentry boxes on its salients and the palace and inn inside."""
    f = Frame('Cidadela de Cascais')
    wall(f,cidadela,-.5,adarve+.42,adarve,'Cantaria da cidadela','Lioz',.12,.3)
    f.face([(*p,adarve) for p in inset(cidadela,.28)],'Lajedo')
    for i in range(len(cidadela)):
        middle, length, turn = along(cidadela,i)
        g = f.child(*middle,0.,turn)
        g.box(0.,-.03,adarve+.02,length+.04,.1,.08,'Lioz')
    for x,d in (cidadela[0],cidadela[5],cidadela[11]):
        # Sentry boxes on a corbelled foot.
        g = f.child(x,d,adarve)
        lathe(g,[(-.35,.05),(-.05,.24),(0.,.27),(.62,.27),(.64,.32),(.7,.32),(.82,.22),(.92,.06),(1.02,.05),(1.06,.01)],'Lioz',8)
        for a in (-60.,0.,60.):
            panel(g.child(turn=a).child(0.,-.255),0.,0.,.36,.07,.26,'Sombra')
    def block(x, d, w, l, h, turn, tone, floors, bays, rise=.42, roof=True):
        g = f.child(x,d,adarve,turn)
        g.box(0.,l*.5,h*.5,w,l,h,tone)
        for side,span in ((g,w),(g.child(w*.5,l*.5,0.,90.),l),(g.child(-w*.5,l*.5,0.,270.),l)):
            n = bays if span == w else max(2,round(bays*l/w))
            for k in range(floors):
                for i in range(n):
                    window(side,span*((i+.5)/n-.5),h*(k+.52)/floors,.15,.24,vidro(rng,True),'Lioz',.03,bars=None)
        if roof:
            hipped(g,0.,l*.5,h,w,l,rise,.07,.13,round(7*x))
        else:
            g.box(0.,l*.5,h+.04,w+.06,l+.06,.08,'Branco')
        return g
    turn = 49.
    block(16.5,18.7,3.,1.2,1.02,turn,'Rosa velho',2,8)                        # the palace of the citadel
    block(14.5,16.5,1.7,1.,.86,turn,'Cal',2,5)
    block(18.7,20.5,1.7,1.1,1.2,turn-6.,'Cal',3,7,roof=False)                 # the new wing of the inn
    block(15.3,19.6,2.4,.9,.8,turn+3.,'Creme',2,7)
    # The old tower of Santo António in the seaward corner.
    g = f.child(14.45,14.75,adarve)
    lathe(g,[(-.4,.62),(.95,.55),(.97,.62),(1.1,.62)],'Cantaria da cidadela',12)
    for i in range(12):
        a = 2*pi*i/12
        g.child(.56*cos(a),.56*sin(a),0.,degrees(a)).box(0.,0.,1.18,.1,.16,.18,'Cantaria da cidadela')
    # The flag.
    f.tube((19.9,21.4,adarve),(19.9,21.4,adarve+2.4),.022,'Branco',.012,n=5)
    wave = [(19.92+.16*i,21.4+.05*sin(1.5*i)) for i in range(6)]
    for i,(p,q) in enumerate(zip(wave,wave[1:])):
        f.face([(*p,adarve+1.84),(*q,adarve+1.84),(*q,adarve+2.34),(*p,adarve+2.34)],'Verde' if i < 2 else 'Encarnado')
    f.face([(wave[2][0]+.09*cos(pi*k/4),wave[2][1]-.03,adarve+2.09+.09*sin(pi*k/4)) for k in range(8)],'Amarelo')
    for x,d,to in ((15.4,12.8,(14.6,15.)),(18.2,16.2,(16.6,17.6)),(20.8,18.2,(19.8,20.))):
        glow(f,'Cidadela',(x,d,.75),20.,.3,'ffc98e',(*to,1.6),dawn=.15,evening=.05)


def hotel(rng):
    """The Farol Hotel: a white mansion of the nineteenth century with a dark glass wing over the rocks."""
    x, d = -5.7, 13.7
    f = Frame('Farol Hotel',x,d,chao(x,d)-.03,norte)
    f.box(0.,.8,.86,2.5,1.6,1.72,'Cal')
    hipped(f,0.,.8,1.74,2.5,1.6,.5,.1,.12,33)
    for side,span in ((f,2.5),(f.child(1.25,.8,0.,90.),1.6),(f.child(-1.25,.8,0.,270.),1.6)):
        n = 5 if span > 2. else 3
        for k in range(3):
            for i in range(n):
                window(side,span*((i+.5)/n-.5),.3+.56*k,.18,.32,vidro(rng,True),'Lioz',.035,bars=None)
        for z in (.58,1.14):
            side.box(0.,-.02,z,span,.05,.035,'Lioz')
    g = f.child(-2.45,.1)
    g.box(0.,.6,.62,2.3,1.2,1.24,'Vidro escuro')
    for i in range(8):
        g.box(-1.15+2.3*i/7,-.01,.62,.03,.04,1.24,'Ferro')
    for z in (.42,.82):
        g.box(0.,-.01,z,2.3,.04,.04,'Branco')
        for i in range(7):
            if rng.random() < .7:
                panel(g,-.98+.328*i,-.03,z-.2,.27,.3,vidros[rng.choice((3,4,5))])
    g.box(0.,.6,1.27,2.4,1.3,.06,'Branco')
    # The pool and its deck above the cliff.
    g = f.child(-1.5,-1.35)
    g.box(0.,.1,.02,3.,1.5,.1,'Pontão')
    g.box(-.2,.1,.05,1.7,.7,.1,'Turquesa')
    for i in range(4):
        g.tube((1.05,-.4+.36*i,.07),(1.05,-.4+.36*i,.4),.01,'Inox',n=4)
        lathe(g.child(1.05,-.4+.36*i),[(.34,.2),(.42,.02)],'Branco',8)
    plots.extend(((x,d+.8,1.9),(x-2.2,d+1.6,1.9)))


# --- The bay -------------------------------------------------------------------------------------

def aiola(f, l, paint, stripe, rng, rich=False):
    """The small painted boats of the fishermen, high at the bow."""
    hull(f,l,.38*l,paint,stripe,1.3,True,'Azul claro' if rng.random() < .4 else 'Madeira')
    for u in (-.22,.06):
        f.box(u*l,0.,.13*l,.07*l,.3*l,.022*l,'Madeira')
    if rich:
        f.lump(-.32*l,0.,.14*l,.09*l,.1*l,.05*l,rng.choice(('Rede','Laranja')),rng,n=6,bands=2)


def bay(rng):
    """Fishing boats at their moorings off the Ribeira beach, some drawn up on the sand."""
    f = Frame('Barcos da baía')
    paints = ('Azul','Encarnado','Verde','Amarelo','Branco','Azul claro','Laranja','Turquesa')
    n = 0
    while n < 34:
        x, d = rng.uniform(21.6,31.), rng.uniform(27.,41.)
        if -fundo(x,d) < .7 or abs(lens.see(x,d,mar(d))[0]) > 24. or any(hypot(x-a,(d-b)*.8) < .85 for a,b,_ in moorings):
            continue
        moorings.append((x,d,0.))
        l = rng.uniform(.8,1.15)
        aiola(f.child(x,d,mar(d)+.03,200.+rng.uniform(-14.,14.)),l,rng.choice(paints),rng.choice(('Branco','Amarelo','Encarnado','Azul')),rng,rng.random() < .4)
        n += 1
    for k in range(9):
        x, d = 20.1+.34*k+rng.uniform(-.1,.1), 31.8+.72*k
        if .2 < fundo(x,d) < 2.2:
            moorings.append((x,d,0.))
            aiola(f.child(x,d,chao(x,d)+.07,rng.uniform(150.,210.)),.8,rng.choice(paints),'Branco',rng)
    sand, n = Frame('Banhistas da baía'), 0
    for _ in range(4000):
        x, d = rng.uniform(18.4,31.), rng.uniform(28.,44.)
        if n > 95:
            break
        if not .25 < fundo(x,d) < 2.3 or areal(x,d) < .4 or any(hypot(x-a,d-b) < .45 for a,b,_ in moorings):
            continue
        n += 1
        g = sand.child(x,d,chao(x,d)+.01,rng.uniform(0.,360.))
        if n%4:
            person(g,rng,.27)
        else:
            parasol(g,.62,rng)


moorings = []


def parasol(g, h, rng):
    """A striped sunshade stuck into the sand."""
    g.tube((0.,0.,0.),(.05*h,0.,h),.028*h,'Inox',n=4)
    tones = rng.choice((('Encarnado','Branco'),('Azul','Branco'),('Amarelo','Laranja'),('Turquesa','Branco')))
    ring = [(.6*h*cos(pi*i/4),.6*h*sin(pi*i/4),.8*h) for i in range(8)]
    for i in range(8):
        g.face([ring[i],ring[(i+1)%8],(.05*h,0.,1.04*h)],tones[i%2])


def beach(rng):
    """The small beach at the head of the cove, with towels, parasols, bathers and kayaks."""
    f = Frame('Praia de Santa Marta')
    n = 0
    for _ in range(900):
        x, d = rng.uniform(5.2,8.4), rng.uniform(13.4,17.)
        if n > 26:
            break
        if not .05 < fundo(x,d) < 1.15 or areal(x,d) < .3:
            continue
        n += 1
        g = f.child(x,d,chao(x,d)+.01,rng.uniform(0.,360.))
        if n%5 == 0:
            parasol(g,.42,rng)
        elif n%3 == 0:
            g.box(0.,0.,.008,.3,.14,.014,rng.choice(('Encarnado','Azul claro','Amarelo','Turquesa','Rosa forte')))
            g.tube((-.12,0.,.045),(.05,0.,.05),.035,'Pele',n=5)
            g.lump(.09,0.,.055,.03,.03,.032,'Cabelo',n=5,bands=2)
        else:
            person(g,rng,.38)
    water = Frame('Banhistas')
    for x,d in ((7.9,13.4),(8.3,12.1),(7.7,11.),(8.8,13.),(8.1,14.4)):
        water.lump(x,d,mar(d)+.03,.045,.045,.06,'Pele',n=5,bands=2)
    for i,(x,d,turn,tone) in enumerate(((8.4,8.6,40.,'Amarelo'),(6.4,1.8,70.,'Laranja'),(7.4,3.2,95.,'Azul claro'),(9.2,10.4,60.,'Encarnado'))):
        g = Frame('Caiaques',x,d,mar(d)+.03,turn)
        g.shape([(-.6,0.,.03),(-.2,-.1,.02),(.2,-.1,.02),(.6,0.,.04),(.2,.1,.02),(-.2,.1,.02),(0.,0.,.09)],[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],tone)
        if i%2:
            person(g.child(0.,0.,.03),rng,.5)                                   # a paddler standing on a board
            g.tube((.05,-.16,.02),(.02,-.05,.5),.01,'Madeira',n=4)
        else:
            g.tube((0.,0.,.06),(0.,0.,.26),.055,'Encarnado' if tone == 'Amarelo' else 'Azul',n=6)
            g.lump(0.,0.,.32,.04,.04,.05,'Pele',n=6,bands=2)
            g.tube((.06,-.3,.12),(.06,.3,.26),.01,'Branco',n=4)


# --- Pines, palms and scrub ------------------------------------------------------------------------

def pine(x, d, h, rng, name='Pinus pinea • avenida', count=7, z=None):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f = Frame('Troncos dos pinheiros',x,d,(chao(x,d) if z is None else z)-.04,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.4,.5), rng.uniform(.02,.12)*h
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


def cypress(x, d, h, rng, z=None):
    f = Frame('Troncos dos ciprestes',x,d,(chao(x,d) if z is None else z)-.03)
    f.tube((0.,0.,0.),(0.,0.,.3*h),.03*h,'Casca',.02*h,n=5)
    crown = f.child(name='Crown clusters • ciprestes')
    first = len(crown.parts.faces)
    for i in range(5):
        s = h*(.13-.018*i)
        crown.spray(.012*h*sin(2.*i),0.,h*(.22+.165*i),s,s,.15*h,'Cipreste %d'%(1+(i+rng.randint(0,2))%4),rng,n=5)
    crown.finish_crown(first)


def palm(x, d, h, rng, z=None, name='Crown clusters • palmeiras'):
    """A date palm with folded fronds."""
    f = Frame('Troncos das palmeiras',x,d,(chao(x,d) if z is None else z)-.02,rng.uniform(0.,360.))
    lean, r = rng.uniform(-.05,.05)*h, .042*h**.6
    f.tube((0.,0.,0.),(lean,0.,h),r*1.1,'Casca',r*.85,n=6)
    crown = f.child(lean,0.,h,name=name)
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.5,r*1.5,r*1.7,'Palma 1',rng,n=6)
    count = 15
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .6*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        spine = [at(j/5.) for j in range(6)]
        for j in range(5):
            p, q = spine[j], spine[j+1]
            u, v = [.13*length*sin(pi*(.08+.9*k/5.)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
    crown.finish_crown(first)


def clear(x, d, gap=.2):
    """Whether a spot is free of buildings, the road and the edge of the cliff."""
    return all(hypot(x-a,d-b) > r+gap for a,b,r in plots) and from_road(x,d) > 1.5+.4*gap


parque = (8.2,33.), (5.4,4.6)             # the Marechal Carmona park, middle and half axes


def gardens(rng):
    """Pines round the villas, along the road and in the park of the palace, palms on the quay, cypresses in the gardens."""
    for x,d,h in ((.2,13.6,2.4),(1.6,15.2,2.5),(-1.4,15.4,2.2),(2.6,17.6,2.3),(4.6,18.2,2.1),(-3.4,16.8,2.4),(-2.6,13.2,2.1),(-7.6,17.4,2.3),(-8.6,19.,2.1),
                  (-1.9,27.2,1.7),(.4,28.2,1.6),(1.9,27.4,1.8),(-3.3,29.6,1.5),(6.2,24.2,2.3),(5.2,26.,2.4),(12.9,26.4,2.2),(13.6,24.6,2.),(12.4,23.2,2.1),(5.8,29.,2.2),(9.6,29.6,2.2)):
        pine(x,d,h,rng,'Pinus pinea • jardins',8)
    n = 0
    (a,b), (p,q) = parque
    while n < 30:
        t, r = rng.uniform(0.,2*pi), sqrt(rng.random())
        x, d = a+p*r*cos(t), b+q*r*sin(t)
        if clear(x,d,.5) and all(hypot(x-u,d-v) > .95 for u,v,_ in grove) and d > 28.:
            grove.append((x,d,0.))
            pine(x,d,rng.uniform(1.3,1.9),rng,'Pinus pinea • parque',6)
            n += 1
    for x,d,h in ((.2,8.4,1.9),(-.3,9.6,2.1),(.9,11.4,1.8),(6.7,16.9,1.7),(-3.9,11.6,1.8),(12.,28.4,1.4),(7.2,27.4,1.5)):
        cypress(x,d,h,rng)
    for i in range(4,len(cais)-2,3):
        x, d = beside(cais[i],-.75)
        palm(x,d,1.35,rng,mar(cais[i][1])+.47)
    for i in range(70,len(estrada)-10,9):
        p, k = estrada[i], small(estrada[i][1])
        x, d = beside(p,1.25*k/.64)
        if d < 60. and abs(lens.see(x,d,0.)[0]) < 23.5 and fundo(x,d) > .5:
            if rng.random() < .45:
                palm(x,d,1.9*k,rng)
            else:
                pine(x,d,2.6*k,rng,'Pinus pinea • avenida',6)


grove = []


def scrub(rng):
    """Low scrub on the cliff tops and mats of ice plant in flower."""
    f = Frame('Crown clusters • mato')
    n = 0
    for _ in range(9000):
        if n > 210:
            break
        x, d = rng.uniform(-17.,14.), rng.uniform(-6.,62.)
        k = small(max(0.,d))
        inland = fundo(x,d)
        if not .7 < inland < 4.5 or not clear(x,d,.35) or areal(x,d) > .2 or abs(lens.see(x,d,0.)[0]) > 23. or hypot(x+4.,d-2.) < 9. or d < 4. and x < 3.:
            continue
        if float(bd._fractal(np.array([.62*x+.2*d]),np.array([.8*d]),33,5,.62)[0]) < -.02:
            continue
        n += 1
        for _ in range(rng.choice((2,3,4))):
            a, b, s = x+rng.gauss(0.,.4*k), d+rng.gauss(0.,.3*k), rng.uniform(.17,.32)*k
            if fundo(a,b) < .5 or not clear(a,b,.2):
                continue
            first = len(f.parts.faces)
            g = f.child(a,b,chao(a,b)+.2*s)
            g.spray(0.,0.,0.,1.3*s,1.3*s,.8*s,'Mato %d'%rng.randint(1,4),rng,n=5)
            g.finish_crown(first)
    f = Frame('Terrace flowers • chorão')
    for p in curve(costa,.3):
        if p[0] > 11. or p[1] > 40. or not abs(lens.see(p[0],p[1],0.)[0]) < 23.:
            continue
        k = small(max(0.,p[1]))
        for _ in range(2):
            x, d = beside(p,-rng.uniform(.8,1.9))
            if rng.random() < .35 or areal(x,d) > .15 or not clear(x,d,.1) or hypot(x+4.4,d+2.) < 10.5:
                continue
            for _ in range(rng.randint(2,4)):
                a, b, s = x+rng.gauss(0.,.2), d+rng.gauss(0.,.2), rng.uniform(.06,.12)*k/.7
                f.lump(a,b,chao(a,b)+.2*s,1.4*s,1.4*s,.5*s,rng.choice(('Chorão 3','Chorão 4','Flor 0','Flor 0','Flor 1','Flor 3')),n=5,bands=2)


def rocks(rng):
    """Slabs of limestone broken from the beds: at the foot of the cliffs, on the shelves of the point and on the ledges."""
    f = Frame('Rochas')
    def slab(x, d, z, s, mat, n=6, flat=.5):
        f.child(x,d,z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.6,.95),s*rng.uniform(.7,1.)*flat,mat,rng,n=n)
    for p in curve(costa,.24):
        if p[0] > 11.4 and p[1] < 26. or p[1] > 62. or abs(lens.see(p[0],p[1],0.)[0]) > 23.5 or areal(*p[:2]) > .35:
            continue
        k = float(np.interp(p[1],(-4.,20.,50.),(1.,.7,.42)))
        crowd = float(bd._noise(np.array([.6*p[0]]),np.array([.6*p[1]]),97)[0])
        for _ in range(0 if crowd < .34 else 1 if crowd < .5 else 3):
            r = rng.gauss(.08,.3)*k
            s = rng.uniform(.11,.3)*k*(rng.uniform(1.4,2.1) if rng.random() < .16 else 1.)
            x, d = beside(p,r)
            wet = r > -.12
            slab(x,d,mar(d)+(.03 if wet else .3)*rng.random(),s,'Rocha molhada' if wet and rng.random() < .75 else rng.choice(('Rocha','Rocha clara')),flat=.7)
    shelves(rng)
    for _ in range(70):
        x, d = rng.uniform(-11.5,2.8), rng.uniform(-12.,5.)
        if fundo(x,d) < .2 or hypot(x+4.4,d+2.) > 11. or inside(world_to_fort(x,d),inset(forte,-.3)):
            continue
        z, s = chao(x,d), rng.uniform(.09,.24)
        slab(x,d,z+.22+.3*s,s,'Rocha molhada' if z < .2+.2*rng.random() else rng.choice(('Rocha','Rocha clara','Rocha cinza')),rng.choice((5,6,7)),.7)
    for a,b,l,w,turn in lajes:
        t = radians(turn)
        for _ in range(int(22*l*w)+8):
            q, v = sqrt(rng.random())*1.02, rng.uniform(0.,2*pi)
            x, d = a+q*l*cos(v)*cos(t)-q*w*sin(v)*sin(t), b+q*l*cos(v)*sin(t)+q*w*sin(v)*cos(t)
            slab(x,d,mar(d)+.02+.14*(1.-q),rng.uniform(.16,.4)*(1. if d < 5. else .7),'Rocha molhada' if q > .6 or rng.random() < .4 else rng.choice(('Rocha','Rocha clara')),flat=.4)


def bed(f, l, w, h, rng, wet=False):
    """A slab broken from a bed of limestone: a flat top, a rough edge and an undercut foot."""
    n = rng.choice((5,6,7))
    turns = [2*pi*(i+rng.uniform(-.26,.26))/n for i in range(n)]
    size = [rng.uniform(.8,1.12) for _ in turns]
    tilt = rng.uniform(-.03,.03), rng.uniform(-.02,.04)
    level = lambda k,z: [(.5*l*k*q*cos(a),.5*w*k*q*sin(a),z+tilt[0]*l*cos(a)+tilt[1]*w*sin(a)) for a,q in zip(turns,size)]
    points = level(.94,-.3*h)+level(1.,.7*h)+level(.94,h)
    side, top = ('Rocha molhada','Rocha') if wet else (rng.choice(('Rocha','Rocha cinza')),rng.choice(('Rocha clara','Rocha clara','Rocha cinza')))
    f.shape(points,[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in (0,1) for i in range(n)],side)
    f.face(points[2*n:],top)


def corvo_marinho(f, spread):
    """Cormorants rest low, then stand and hold their flight feathers out to dry."""
    for s in (-1,1):
        f.tube((.012,s*.035,.0),(-.025,s*.034,.124),.016,'Pena',n=4)
        f.tube((-.024,s*.035,.016),(.056,s*.046,.012),.013,'Pena',.021,n=4)
    f.lump(-.015,0.,.173,.132,.071,.103,'Pena',n=8,bands=4)
    f.tube((-.062,0.,.154),(-.251,0.,.071),.052,'Pena',.023,n=6)
    neck = .384 if spread else .322
    f.tube((.04,0.,.181),(.096,0.,neck-.014),.068,'Pena',.03,n=6)
    f.lump(.116,0.,neck,.059,.036,.039,'Pena',n=7,bands=3)
    f.tube((.126,0.,neck-.014),(.216,0.,neck-.012),.022,'Amarelo',.007,n=5)
    if spread:
        for s in (-1,1):
            f.shape([(.047,0.,.255),(-.091,0.,.119),(.0,.206*s,.334),
                     (-.136,.19*s,.231),(-.048,.394*s,.294),(-.133,.385*s,.206)],
                    [(0,1,3,2),(2,3,5,4)],'Pena')
            for j in range(5):
                f.tube((-.071-.013*j,.364*s,.273-.014*j),
                       (-.154-.032*j,(.492-.031*j)*s,.214-.02*j),.025,'Pena',.011,n=4)


def shelves(rng):
    """The point: beds of limestone that the sea has cut back one behind the other, with open joints, pools and fallen slabs."""
    f, loose, wet = Frame('Bancadas de calcário'), Frame('Lajes soltas'), Frame('Poças de maré')
    line = curve(costa,.25)
    first, last = [i for i,p in enumerate(line) if p[1] < 7.4 and p[0] < 3.4][::len([p for p in line if p[1] < 7.4 and p[0] < 3.4])-1]
    def at(s, inland, k):
        """The point s metres along the shore and so far behind its edge."""
        i = min(last-1.001,first+s/.25)
        j, t = int(i), i-int(i)
        p, q = line[j], line[j+1]
        bulge = (recorte[j]*(1.-t)+recorte[j+1]*t)*exp(-.45*k)
        a, b = beside(p,bulge-inland), beside(q,bulge-inland)
        return a[0]*(1.-t)+b[0]*t, a[1]*(1.-t)+b[1]*t
    total = .25*(last-first)-.3
    for k,(reach,h) in enumerate(bancadas):
        floor = bancadas[k-1][1] if k else -.35
        behind = bancadas[k+1][0]+1.3 if k < 5 else 8.6
        # The broken edge: straight breaks along the joints, some of them opened by the sea.
        edge, s = [], rng.uniform(0.,.4)
        while s < total-1.:
            o = reach+(.62 if k else .1)*float(bd._fractal(np.array([.3*s+7.3*k]),np.array([3.1*k]),61,3)[0])+rng.uniform(-.1,.12)*(1. if k else .5)
            edge.append((s,o))
            if rng.random() < .24:
                w, deep = rng.uniform(.08,.2), rng.uniform(.25,.7)
                edge += [(s+.05,o+deep),(s+.05+w,o+.9*deep),(s+.1+w,o+rng.uniform(-.08,.1))]
                s += w+.1
            s += rng.uniform(.35,1.15)
        drop = h-floor+.12
        front = ((0.,0.),(.045,.035),(.06,-.04),(.45*drop,-.02),(.45*drop+.02,-.075),(drop,-.03))
        rows = []
        for s,o in edge:
            shake = [rng.uniform(-.018,.018) for _ in front]
            rows.append([(*at(s,o-out-e,k),h-z) for (z,out),e in zip(front,shake)]
                        +[(*at(s,o+t,k),h+z) for t,z in ((.07,.012),(.5,.02),(max(.9,behind-o),.03))])
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            tone = float(bd._noise(np.array([.45*edge[j][0]+3.*k]),np.array([2.7*k]),95)[0])+rng.uniform(-.2,.2)
            side = ('Rocha molhada','Rocha molhada','Rocha')[rng.randrange(3)] if k == 0 else 'Rocha' if tone > .42 else 'Rocha cinza'
            top = 'Rocha cinza' if tone < .3 else 'Rocha clara' if tone < .85 or k > 3 else 'Rocha'
            for r in range(5):
                f.face([a[r+1],b[r+1],b[r],a[r]],'Rocha molhada' if r == 3 and k < 2 else 'Rocha' if r in (1,3) else side)
            for p,q in ((0,6),(6,7),(7,8)):
                f.face([a[p],b[p],b[q],a[q]],top)
        # Cracks run inwards from the edge.
        for s,o in edge[1::2]:
            if rng.random() < .55:
                x, w, trail = s, rng.uniform(.016,.034), []
                for t in range(5):
                    trail.append((x,o+.02+t*rng.uniform(.2,.32)))
                    x += rng.uniform(-.12,.12)
                for i,((u,a),(v,b)) in enumerate(zip(trail,trail[1:])):
                    m, n = w*(1.-.2*i), w*(.8-.2*i)
                    f.face([(*at(q,r,k),h+.026) for q,r in ((u-m,a),(u+m,a),(v+n,b),(v-n,b))],'Rocha molhada')
        # Flakes left over from the bed above, and blocks fallen from the next edge.
        for _ in range((16,18,16,14,10,6)[k]):
            s, t = rng.uniform(.5,total-1.), rng.random()
            fallen = t > .5 and k < 5
            inland = behind-1.3-rng.uniform(.1,.45) if fallen else reach+rng.uniform(.4,1.)*(behind-1.3-reach)*.8
            l = rng.uniform(.28,.7) if fallen else rng.uniform(.5,1.5)
            x, d = at(s,inland,k)
            if inside(world_to_fort(x,d),inset(forte,-.4)):
                continue
            turn = degrees(line[first+int(s/.25)][2])+rng.gauss(0.,16.)
            bed(loose.child(x,d,h+.01,turn),l,l*rng.uniform(.42,.68),l*rng.uniform(.28,.5) if fallen else rng.uniform(.06,.11),rng,k == 0)
    # Pools that the tide leaves behind.
    for s,k,l,w in ((7.6,1,.62,.3),(10.4,2,.8,.36),(13.6,1,.9,.34),(15.,3,.5,.24),(16.9,2,.95,.38),(19.4,1,.6,.28),(20.4,3,.62,.3),(22.6,2,.7,.32),(25.6,1,.55,.26)):
        reach, h = bancadas[k]
        x, d = at(s,reach+.62,k)
        g = wet.child(x,d,h+.045,degrees(line[first+int(s/.25)][2]))
        rim = [1.+.17*sin(3.*a+s)+.119*sin(5.*a+k) for a in [pi*i/10 for i in range(20)]]
        for lift,wide,mat in ((0.,1.17,'Rocha molhada'),(.013,1.,'Poça')):
            g.face([(wide*l*r*cos(pi*i/10),wide*w*r*sin(pi*i/10),lift) for i,r in enumerate(rim)],mat)
    # Scatter small wet stones and ribbons of exposed weed along the joints.
    tide = Random(1456)
    for i in range(88):
        s,k = tide.uniform(6.,total-1.),tide.choice((0,0,0,1,1,2))
        reach,h = bancadas[k]
        x,d = at(s,reach+tide.uniform(.167,.596),k)
        g = wet.child(x,d,h+.009,degrees(line[first+int(s/.25)][2]))
        for j in range(tide.randint(3,7)):
            u,v = tide.uniform(-.49,.49),tide.uniform(-.176,.176)
            r = tide.uniform(.056,.161)
            g.lump(u,v,.015,r*1.18,r*.73,tide.uniform(.038,.086),
                   tide.choice(('Sargaço','Sargaço','Rocha molhada','Rocha')),n=6,bands=3)
    # Small pockets of flowering ice plant only on the upper, dry rock.
    for s,k in ((12.8,4),(14.9,3),(16.1,4),(17.7,4),(18.3,4),(22.4,4),(23.1,3),(25.7,3)):
        reach,h = bancadas[k]
        x,d = at(s,reach+.511,k)
        if inside(world_to_fort(x,d),inset(forte,-.27)):
            continue
        g = loose.child(x,d,h+.024,degrees(line[first+int(s/.25)][2]))
        for j in range(18):
            u,v = tide.uniform(-.588,.588),tide.uniform(-.183,.183)
            r = tide.uniform(.082,.201)
            g.lump(u,v,.04,r,r*.853,.117,'Sargaço' if j%2 else 'Relva',n=6,bands=3)
            if j%3:
                g.lump(u,v,.149,.062,.054,.039,'Rosa forte' if j%4 else 'Lilás',n=5,bands=2)
    birds = Frame('Corvos-marinhos')
    for s,k,turn,spread in ((15.42,1,38.,False),(16.21,1,83.,True),(21.86,1,-168.,False),
                            (22.43,1,142.,False),(24.32,2,-86.,True)):
        reach,h = bancadas[k]
        x,d = at(s,reach+.461,k)
        g = birds.child(x,d,h+.015,turn)
        g.lump(0.,0.,.031,.291,.203,.129,'Rocha cinza',n=7,bands=4)
        corvo_marinho(g.child(0.,0.,.152),spread)


def world_to_fort(x, d):
    """A point of the plan in the axes of the fort."""
    u, v = x-farol_at[0], d-farol_at[1]
    return u*leste[0]+v*leste[1], v*leste[0]-u*leste[1]


def inside(p, loop):
    hit = False
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if (b > p[1]) != (e > p[1]) and p[0] < a+(c-a)*(p[1]-b)/(e-b):
            hit = not hit
    return hit


# --- Boats at sea ----------------------------------------------------------------------------------

def canvas(f, a, b, c, belly, mat, n=4, stripe=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t, row = j/(n+1.), []
        for i in range(n+1):
            u = i/n
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t+belly[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],stripe if stripe and j == 1 else mat)


def yacht(f, l, band, wind=1., spinnaker=None):
    """A keelboat of the regattas that Cascais is known for."""
    hull(f,l,.25*l,'Branco',band,.8,True)
    f.box(-.02*l,0.,.12*l,.3*l,.14*l,.05*l,'Branco')
    m = 1.34*l
    f.tube((.08*l,0.,.1*l),(.05*l,.05*l*wind,m),.01*l,'Inox',.006*l,n=4)
    f.tube((.08*l,0.,.22*l),(-.4*l,.07*l*wind,.24*l),.011*l,'Inox',n=4)
    canvas(f,(.06*l,0.,.26*l),(-.39*l,.08*l*wind,.27*l),(.045*l,.05*l*wind,.99*m),(0.,.09*l*wind,0.),'Pano',4,band)
    crew = 'Azul escuro' if band != 'Azul escuro' else 'Encarnado'
    for x,h in ((-.33,.2),(-.23,.18),(-.1,.185)):
        f.tube((x*l,-.08*l*wind,.12*l),(x*l,-.09*l*wind,h*l),.024*l,crew,.03*l,n=6)
        f.tube((x*l,-.09*l*wind,(h-.01)*l),((x+.06)*l,-.05*l*wind,(h-.04)*l),.011*l,crew,n=4)
        f.lump(x*l,-.09*l*wind,(h+.026)*l,.019*l,.019*l,.023*l,'Pele',n=6)
        f.tube((x*l,-.09*l*wind,(h+.03)*l),(x*l,-.09*l*wind,(h+.052)*l),.021*l,'Branco',.012*l,n=6)
    if not spinnaker:
        canvas(f,(.5*l,0.,.16*l),(.02*l,.13*l*wind,.22*l),(.09*l,.04*l*wind,.9*m),(0.,.08*l*wind,0.),'Pano',4)
        return
    rows = []
    for j in range(7):
        t = j/6.
        w = .34*l*(1.-.9*t**2.2)
        rows.append([(.42*l+.32*l*sin(pi*(.12+.72*t))*cos(1.35*u)-.28*l*t*t,wind*(.1*l+w*sin(1.35*u)),.3*l+(.88*m-.3*l)*t) for u in (-1.,-.66,-.33,0.,.33,.66,1.)])
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(6):
            f.face([low[i],low[i+1],up[i+1],up[i]],spinnaker[0] if (i in (2,3)) != (j > 3) else spinnaker[1])
    # Its pole, the sheet to the stern and the halyard.
    tack, clew = sorted((rows[0][0],rows[0][-1]),key=lambda p: abs(p[1]))
    f.tube((.09*l,0.,.24*l),tack,.008*l,'Inox',n=4)
    f.tube(clew,(-.42*l,.06*l*wind,.14*l),.004*l,'Ferro',n=3)
    f.tube(rows[-1][3],(.055*l,.045*l*wind,.93*m),.004*l,'Ferro',n=3)


def trawler(f, l, paint, stripe):
    """An inshore fishing boat with its wheelhouse forward, a mast and pots astern."""
    hull(f,l,.36*l,paint,stripe,1.2,True)
    f.box(.1*l,0.,.25*l,.24*l,.2*l,.22*l,'Branco')
    f.box(.12*l,0.,.3*l,.22*l,.208*l,.07*l,'Vidro escuro')
    f.box(.1*l,0.,.37*l,.3*l,.24*l,.02*l,stripe)
    f.tube((-.04*l,0.,.34*l),(-.04*l,0.,.78*l),.012*l,'Branco',n=4)
    f.tube((-.04*l,0.,.5*l),(-.4*l,0.,.62*l),.009*l,'Branco',n=4)
    for i in range(7):
        f.lump((-.2-.07*(i%4))*l,(-.07+.12*(i//4))*l,.15*l,.04*l,.04*l,.045*l,('Laranja','Rede','Amarelo')[i%3],n=6,bands=2)
    f.lump(.3*l,.03*l,.21*l,.03*l,.03*l,.05*l,'Amarelo',n=5,bands=2)
    f.lump(.3*l,.03*l,.28*l,.024*l,.024*l,.028*l,'Pele',n=5,bands=2)
    f.lump(-.04*l,0.,.8*l,.02*l,.02*l,.02*l,'Luz de popa',n=5,bands=2)


def gull(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Branco',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Cinza')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Branco',n=5,bands=2)


def dolphin(f, l, leap):
    """A dolphin on its way over or through the surface, dark on the back and pale below."""
    n, lift = 12, (.62*leap+.1)*l
    ring = [(cos(2*pi*(i+.5)/n),sin(2*pi*(i+.5)/n)) for i in range(n)]
    spine = [(t,(t-.5)*.96*l,lift*(1.-(2.*t-1.)**2*(1.35 if t < .5 else 1.5))-(.05 if leap > .1 else .1)*l) for t in (0.,.06,.14,.25,.38,.52,.66,.78,.86,.9,.95,1.)]
    size = (.012,.02,.036,.062,.088,.1,.096,.078,.056,.03,.022,.01)
    points = []
    for (t,x,z),r in zip(spine,size):
        points += [(x,r*l*u,z+1.12*r*l*v) for u,v in ring]
    faces = [[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for i in range(n) if (0 <= i < n//2) == back] for back in (True,False) for j in range(len(spine)-1)]
    m = len(spine)-1
    f.shape(points,[q for part in faces[:m] for q in part],'Golfinho')
    f.shape(points,[q for part in faces[m:] for q in part],'Golfinho claro')
    _, x, z = spine[5]
    f.shape([(x+.03*l,-.012*l,z+.1*l),(x-.13*l,-.01*l,z+.095*l),(x-.13*l,0.,z+.23*l),(x+.03*l,.012*l,z+.1*l),(x-.13*l,.01*l,z+.095*l)],[(0,1,2),(3,2,4)],'Golfinho')
    _, x, z = spine[7]
    for s in (-1,1):
        f.shape([(x+.04*l,s*.06*l,z-.03*l),(x-.05*l,s*.07*l,z-.04*l),(x-.09*l,s*.17*l,z-.13*l)],[(0,1,2),(0,2,1)],'Golfinho')
    _, x, z = spine[0]
    f.shape([(x+.05*l,0.,z+.01*l),(x-.07*l,-.13*l,z+.01*l),(x-.02*l,0.,z),(x-.07*l,.13*l,z+.01*l)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],'Golfinho')
    # Drops thrown up where it left the water.
    if leap > .15:
        spatter = Random(int(1000*leap))
        for _ in range(26):
            a, r = spatter.uniform(0.,2*pi), spatter.uniform(.02,.2)*l
            f.lump(-.5*l+r*cos(a),r*sin(a),spatter.uniform(.0,.24)*l*(1.-2.5*r/l),*[spatter.uniform(.007,.018)*l]*3,'Branco',n=4,bands=2)


def boats(rng):
    """A regatta running down the bay, fishermen on their way home and ships bound for the Tagus."""
    for x,d,turn,l,band,spi in fleet:
        yacht(Frame('Regata',x,d,mar(d)+.02,turn),l,band,-1. if spi else 1.,spi)
    for x,d in ((-7.4,-35.2),(-23.,-1.)):
        f = Frame('Balizas',x,d,mar(d))
        f.tube((0.,0.,-.1),(0.,0.,.5),.26,'Laranja',.05,n=10)
    for x,d,turn,l,paint in pesqueiros:
        trawler(Frame('Pesqueiros',x,d,.03,turn),l,paint,'Branco')
    aiola(Frame('Aiolas',3.8,-20.6,.04,24.),1.35,'Verde','Amarelo',rng,True)
    person(Frame('Aiolas',3.7,-20.6,.2,100.),rng,.5)
    aiola(Frame('Aiolas',7.6,-3.4,.04,160.),1.2,'Amarelo','Azul',rng,True)
    person(Frame('Aiolas',7.6,-3.4,.2,210.),rng,.48)
    f = Frame('Gaivotas')
    for x,d,z in ((6.1,-30.2,2.9),(7.4,-29.4,3.4),(5.2,-31.6,2.4),(8.2,-31.4,2.2),(4.6,-28.6,3.1),(9.,-12.,2.),(10.2,-11.4,2.5),(-6.2,-15.8,1.3),(-9.2,-12.8,1.9),(1.8,-3.2,6.2),(-7.4,-1.2,6.9),(-11.4,2.2,4.2),(11.2,6.4,3.8)):
        gull(f.child(x,d,z,rng.uniform(0.,360.)),.62 if d < -20. else .46,rng.uniform(-.12,.12))
    for x,d,s in ((-7.9,-13.4,.2),(-3.,-15.5,.22),(1.5,-13.1,.18),(-9.,-13.9,.2)):
        g = f.child(x,d,chao(x,d)+.05,rng.uniform(0.,360.))
        g.lump(0.,0.,.1,.12,.06,.07,'Branco',n=6,bands=3)
        g.lump(.1,0.,.2,.045,.045,.045,'Branco',n=5,bands=2)
    # Common dolphins off the point.
    f = Frame('Golfinhos')
    for x,d,turn,l,rise in golfinhos:
        dolphin(f.child(x,d,0.,turn),l,rise)
    # Marks of the pots of the octopus fishermen.
    for x,d in ((1.6,-24.4),(9.8,-22.6),(11.2,-34.6),(3.2,-37.8),(-4.6,-30.4)):
        g = Frame('Boias',x,d,.02)
        g.lump(0.,0.,.05,.11,.11,.1,rng.choice(('Laranja','Encarnado')),n=7)
        g.tube((0.,0.,.1),(0.,0.,.62),.014,'Madeira',n=4)
        g.face([(0.,0.,.42),(.22,0.,.46),(.22,0.,.6),(0.,0.,.62)],'Azul escuro')
    bd.put(bd.ship(4.4,'container',hull='2f5f86'),'Porta-contentores',*at_sea(-17.4,86.),mar(86.),.16,haze=.34)
    bd.put(bd.ship(3.,'cruise',hull='f2efe8'),'Navio de cruzeiro',*at_sea(-12.6,66.),mar(66.),2.9,haze=.2,flood=.2)


# --- Town and horizon --------------------------------------------------------------------------------

def ashore(x, d):
    """Where the blocks of the kit may stand."""
    if d < 22.6 or d > 96. or from_road(x,d) < 1.75:
        return False
    if x < -1.5 and d > 58.:
        return False                                                            # the open coast before Guincho
    if any(hypot(x-a,d-b) < r+.4 for a,b,r in plots):
        return False
    return fundo(x,d) > (2.6 if d < 60. else 4.)


def casa_das_historias():
    """The Paula Rego museum: red concrete, with the two truncated pyramids that give it away."""
    x, d = -.4,32.6
    f = Frame('Casa das Histórias',x,d,chao(x,d)-.03,-28.)
    f.box(0.,.7,.34,3.3,1.7,.72,'Betão vermelho')
    for u,v,h in ((-.95,.55,1.72),(.75,.95,1.72)):
        a, b = .5, .16
        f.shape([(u+i*a,v+j*a,.66) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(u+i*b,v+j*b,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Betão vermelho')
        f.box(u,v,h+.03,.26,.26,.05,'Vidro escuro')
    for u in (-.2,.35,1.3):
        panel(f,u,-.16,.32,.3,.46,vidros[4])
    glow(f,'Casa das Histórias',(-.4,-1.4,.4),10.,.2,'ffc48c',(-.1,.4,1.1),dawn=.1,evening=.05)
    plots.append((x,d+.7,2.1))


def guia():
    """The Guia lighthouse, an eight-sided white tower on the coast road."""
    x, d = -8.6,33.6
    f = Frame('Farol da Guia',x,d,chao(x,d)-.03)
    f.box(.55,.35,.24,.9,.6,.5,'Cal')
    hipped(f,.55,.35,.5,.9,.6,.18,.04,.1,2)
    lathe(f,[(0.,.27),(1.3,.21),(1.32,.27),(1.38,.27)],'Cal',8)
    lathe(f,[(1.38,.15),(1.6,.15)],'Lente do farol',8)
    lathe(f,[(1.6,.19),(1.72,.1),(1.8,.02)],'Vermelho do farol',8)
    plots.append((x,d,1.1))


def town(rng):
    casa_das_historias()
    guia()
    t = bd.City('Cascais',1364,near=26.,far=96.,top=.4185,level=0.,turn=.62,shrink=.3,cell=(5.6,4.6),storey=.36,pitch=.28,street=.4,haze=(.05,.4),start=22.4)
    t.ground = lambda x,d: chao(x,d)+.025
    t.put(bd.church(3.9,2,wall='f6f1e6',trim='stone',roof='redtile',cap='stone',head='dome'),13.6,33.4,-.45,name='Nossa Senhora da Assunção',flood=.35)
    t.put(bd.castle(1.9,1.7,wall='efe2c4',roof='b5563c',towers=1,keep=True),23.4,43.4,-.3,name='Palácio Seixas',flood=.3)
    for plot in plots:
        t.reserve(plot[0],plot[1],2.*plot[2],2.*plot[2],0.)
    def kinds(x, d):
        (a,b), (p,q) = parque
        if ((x-a)/p)**2+((d-b)/q)**2 < 1.:
            return 'park'
        if x < -2.5:
            return 'villas'
        n = float(bd._noise(np.array([.17*x]),np.array([.2*d]),77)[0])
        if d > 42. and n > .62:
            return 'estate'
        return 'old' if x > 12. and d < 48. else 'villas' if n < .45 or x < 4. else 'quarter'
    t.fill(kinds,walls=('faf6ec','f5efe2','f8f3e8','efe3cb','f3e6cc','e9cfae','e6bfa2','f6f2ea'),roofs=('c0643f','b45a3a','cf7a50','a9553a','b9674a'),roof=('hip','hip','flat'),old=('hip','gabled','hip'),
           rise=.2,floors=(2,3,3,4,5),slabs=(5,6,7,8),where=ashore,fit=True,lamps=4,lit=.44,leafy=.85,pines=.5,cypress=.12,trees=('3f5f3c','4f7347','688b50','365239'),lawn='8a9a5e',paving='c9bda6')
    t.stats()


def clouds(name, d, points, tall, haze=.3, seed=3):
    """The bank of cloud that the north-west wind lays along the crest of the Serra. points are (u, top) of the crest."""
    us, tops = np.array(points).T
    U, T = np.meshgrid(np.linspace(us[0],us[-1],240),np.linspace(0.,1.,44),indexing='ij')
    t = (U-us[0])/(us[-1]-us[0])
    crest = np.convolve(np.pad(tops,3,mode='edge'),np.ones(7)/7.,mode='valid')
    foot = np.interp(U,us,crest)
    height = tall*(.35+.65*np.sin(pi*np.clip(t,0.,1.))**.6)
    top = foot-(T-.42)*height/lens.rise
    X, Z = np.empty(U.shape), np.empty(U.shape)
    for i in range(U.shape[0]):
        for j in range(U.shape[1]):
            X[i,j], Z[i,j] = lens.at(U[i,j],top[i,j],d)
    v = T*height
    billow = lambda a,b: bd._fractal(.62*a+.35*b,1.35*b-.18*a,seed,4,.5)
    puffs, step = billow(U,v), .12
    normal = np.stack((-(billow(U+step,v)-puffs)*4.2,np.full(U.shape,.8),1.35*(T-.36)-(billow(U,v+step)-puffs)*3.),-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    body = 1.05-np.abs((T-.4)/np.where(T > .4,.56,.4))**1.8*1.1+.95*puffs+.3*bd._fractal(.34*U,0.*U+.7,seed+4,2)
    share = np.clip((body-.18)/.75,0.,1.)
    share = share*share*(3.-2.*share)*ease(T/.2)*ease((1.-T)/.16)*ease(t/.16)*ease((1.-t)/.22)*.9
    suns = bd._suns()
    sun = [np.clip(.42+.5*(normal@np.array(suns[p])),.1,1.) for p in ('evening','dawn','day')]
    mat = bd._painted(name,haze,.34,(3.,.02),'e4dcdc')
    nt = mat.node_tree
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, bare, cover = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    cover.attribute_name = 'Cover'
    nt.links.new(cover.outputs['Fac'],shown.inputs[0])
    nt.links.new(bare.outputs[0],shown.inputs[1])
    moon, both, open_up = (nt.nodes.new('ShaderNode'+k) for k in ('Emission','AddShader','Attribute'))
    open_up.attribute_name = 'Openness'
    for frame,phase in moments:
        key(moon.inputs[0],'default_value',color('6f7dbb',{'night':.5,'dusk':.2}.get(phase,0.)),frame)
    nt.links.new(open_up.outputs['Fac'],moon.inputs[1])
    nt.links.new(end.links[0].from_socket,both.inputs[0])
    nt.links.new(moon.outputs[0],both.inputs[1])
    nt.links.new(both.outputs[0],shown.inputs[2])
    nt.links.new(shown.outputs[0],end)
    m, n = U.shape
    i, j = np.meshgrid(np.arange(m-1),np.arange(n-1),indexing='ij')
    k = (i*n+j).ravel()
    points = [xyz(*p) for p in np.stack((X.ravel(),np.full(X.size,float(d)),Z.ravel()),1).tolist()]
    ob = mesh('Valley • '+name,points,np.stack((k,k+n,k+n+1,k+1),1).tolist(),mat,True)
    ones = np.ones(U.shape)
    for label,kind,slot,data in (('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)),('Tint','FLOAT_COLOR','color',np.stack((.72*ones,.7*ones,.74*ones,ones),-1)),
                                 ('Openness','FLOAT','value',.75+.3*normal[...,2]),('Mist','FLOAT','value',haze*ones),('Cover','FLOAT','value',share)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def end_range(name, left):
    """Let a painted range stop at its cape instead of running on along the horizon."""
    import bmesh, bpy
    for ob in [o for o in bpy.data.objects if o.name.startswith('Valley • '+name)]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        gone = []
        for v in bm.verts:
            p = ob.matrix_basis @ v.co
            if lens.see(C*p.x-S*p.y,S*p.x+C*p.y,p.z)[0] < left:
                gone.append(v)
        bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()


def pena():
    """The palace of Pena on its peak: a yellow drum, a red clock tower and domes."""
    from city_kit import city_parts
    b = city_parts()
    b.block(-.9,0.,.55,1.5,1.2,1.1,'e9bb4a')
    b.vertical(-1.7,-.3,0.,1.7,.42,'eec257',n=10)
    b.vertical(-1.7,-.3,1.7,2.1,.3,'d8a63c',n=10)
    b.block(.5,0.,.6,1.3,1.1,1.2,'c4553f')
    b.block(.75,-.1,1.4,.6,.6,2.8,'cc5f45')
    b.vertical(.75,-.1,2.8,3.3,.2,'e6c06a',n=8)
    b.block(1.6,.1,.4,1.,.9,.8,'d9a84a')
    b.vertical(2.05,-.1,0.,1.5,.26,'c4553f',n=8)
    return b


def horizon_lines():
    """The Serra de Sintra: from Cabo da Roca over Peninha and Monge to Cruz Alta, Pena and the Moorish castle, falling to the plain in the east."""
    crest = [(-3.4,-.05),(-3.,.27),(-2.5,.52),(-1.8,.72),(-1.1,1.02),(-.4,1.42),(.2,1.86),(.6,2.1),(1.,2.24),(1.4,2.08),(1.9,2.02),(2.4,2.2),(2.8,2.32),(3.2,2.2),(3.6,2.26),(4.,2.5),(4.3,2.6),(4.55,2.48),(4.9,2.66),(5.25,2.5),
             (5.6,2.3),(6.2,2.16),(6.9,2.1),(7.6,2.12),(8.1,2.26),(8.5,2.34),(8.9,2.16),(9.5,1.86),(10.4,1.62),(11.5,1.42),(13.,1.24),(15.5,1.1),(18.,1.02),(22.,.9),(31.,.8)]
    serra = bd.mountains('Serra de Sintra',[(u,.93*h) for u,h in crest],152.,skyline,haze=.3,sky=.08,rugged=.42,rock=('8c8890','5f5c68'),cover=('3c5244','56694d'),treeline=1.3,canopy=.035,mist=.16,seed=12,detail=.9,
                         lights=(60,1.,16.),skirt=lambda u: 0. if u < -1.5 else 2.6)
    bd.hills('Malveira da Serra',[(-3.,-.05),(-1.6,.2),(0.,.42),(2.,.72),(4.,.92),(6.4,1.05),(9.,1.2),(12.,1.12),(15.,.95),(19.,.86),(24.,.8),(31.,.75)],128.,skyline,haze=.2,woods=('4a6448','7f8f58'),
             detail=.8,seed=8,lights=(90,2.,22.),skirt=lambda u: 0. if u < -1.5 else 2.6)
    end_range('Serra de Sintra',-3.4)
    end_range('Malveira da Serra',-2.6)
    k = 1./lens.scale(152.)
    x, d, z = serra.crest(4.92)
    bd.put(pena(),'Palácio da Pena',x,d-.6,z-.06,.1,haze=.14,flood=.6,paint=True,scale=.21*k)
    from city_kit import city_parts
    b = city_parts()
    for i in range(9):
        b.block(-1.2+.3*i,0.,.16+.1*sin(1.3*i),.31,.2,.4,'9c948c')
    for u,h in ((-1.1,.75),(.1,.95),(1.2,.7)):
        b.block(u,0.,h*.5,.3,.3,h,'a59d94')
    x, d, z = serra.crest(8.5)
    bd.put(b,'Castelo dos Mouros',x,d-.6,z-.05,.1,haze=.24,flood=.3,paint=True,scale=.32*k)
    return serra


# -----------------------------------------------------------------------------------------------------

rng = Random(1868)
group('09  •  Oceano Atlântico')
serra = horizon_lines()
clouds('Nuvens da Serra',159.,[(u,lens.see(*serra.crest(u))[1]-.0085) for u in np.linspace(-1.6,16.,48).tolist()],2.5)
clouds('Véu do Monge',149.,[(u,lens.see(*serra.crest(u))[1]+.002) for u in np.linspace(-.9,4.1,24).tolist()],1.05,seed=9)
open_sea()
ocean()
group('10  •  Farol de Santa Marta')
lands()
lighthouse()
fort()
museum(rng)
group('11  •  Enseada de Santa Marta')
plots.extend([(-4.6,4.6,6.4),(casa_at[0]+1.2,casa_at[1]+2.4,4.7),(palacio_at[0]+.4,palacio_at[1]+.6,3.4),(17.,18.2,5.2)])
hotel(rng)
santa_maria(rng)
cove_walls()
bridge()
palace(rng)
coast_road()
traffic(rng)
street_lamps()
floodlights()
beach(rng)
rocks(rng)
gardens(rng)
scrub(rng)
group('12  •  Marina e cidadela')
outer_mole(rng)
quayside(rng)
marina(rng)
citadel(rng)
boats(rng)
group('13  •  Cascais')
bay(rng)
town(rng)
haze(['Cal','Cal antiga','Ocre','Creme','Rosa velho','Lioz','Telha','Telha clara','Telha velha','Beiral','Betão vermelho','Cantaria da ponte','Cantaria do palácio','Cantaria da cidadela','Lajedo','Calçada',
      'Asfalto','Ciclovia','Casca','Madeira','Branco','Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Inox','Vidro escuro','Vitral',*vidros],14.,90.,.4)
haze(['Costa','Rocha','Rocha clara','Rocha molhada'],18.,96.,.34)
finish()
