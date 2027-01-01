"""A Coruña. The Tower of Hercules on its headland, looking south-south-west (bearing about 190 degrees) over the isthmus.

The façade with the two bronze doors faces north-east, the sunlit side north-west. Monte Alto and the harbour lie to the left,
the bay of Orzán and Riazor and Monte de San Pedro to the right, with the open Atlantic beyond.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 14., 4.81
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, horizon = -5., 55.6
skyline = lens.see(0.,horizon,sea)[1]
torre = Frame('Torre de Hércules',-2.5,0.,0.,-40.)


# --- Materials -------------------------------------------------------------------------------

def silleria(name, warm, cool, mortar, course, ways, blend=.6):
    """Coursed granite. The blocks run along the horizontal direction ways."""
    mat = surface(name,warm,.82,texture=(cool,(2.3,2.6,3.4),.014))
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
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),('Scale',1.),
                       ('Brick Width',2.3*course),('Row Height',course),('Mortar Size',.045*course),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


silleria('Granito da Torre','e2c48f','b5925f','8a6d48',.115,torre.x+torre.d)
silleria('Granito do recinto','cfc0a2','a89878','82745a',.15,xyz(1.,.6,0.))
silleria('Muro do paseo','c3b69c','9c8e74','776a54',.17,xyz(1.,.8,0.))
for name,tone,shade in (
        ('Granito liso','ecd3a2','c4a26d'), ('Granito fondo','b3935f','86693f'), ('Granito claro','d8ccb4','b0a288'), ('Granito gris','aaa598','7d786d'),
        ('Estuco','f3ede0','d8cdb9'), ('Cal','ece4d4','cabda6'), ('Crema','ead2a0','c5a670'), ('Ocre','d9a65c','ac7a3c'), ('Rosa','dcae92','b28065'), ('Celeste','a9c3cd','7d99a8'),
        ('Terra','b9805c','8c5a3c'), ('Gris','c0bdb4','938f86'), ('Ladrillo','b56a4a','8c4a33'), ('Pardo','a28465','775c42'),
        ('Tella','c56f4a','924b32'), ('Tella vella','a9654a','764431'), ('Lousa','8d8b86','66645f'), ('Azotea','b3a696','8a7e6e'),
        ('Baldosa','d6c7a8','b3a180'), ('Baldosa gris','b0a797','8a8070'), ('Asfalto','65656c','4b4b52'), ('Carril bici','a85a43','81402e'), ('Senda','cfba90','a99067'),
        ('Lousado','c4b594','988867'), ('Formigón','c6c0b2','9a9484'), ('Formigón branco','e6e3da','bfbab0'), ('Peirao','b2a893','857b68'),
        ('Rocha','bca582','7d6a4f'), ('Rocha clara','d3bf9b','9c8560'), ('Rocha mollada','4e463b','2c2822'), ('Céspede','7e9f4c','587a37'), ('Campo','6fa04a','558338'),
        ('Casca','7d6450','52402f'), ('Madeira','946e4c','634530'), ('Zinc','b3b9ba','868e91'), ('Corten','a55a33','713820'), ('Lousa verde 0','93a79c','6b7f75'), ('Lousa verde 1','85998e','5f736a'), ('Lousa verde 2','a2b3a6','7b8e83')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Branco','fbf8f0'), ('Vermello','c9352a'), ('Azul','2468a4'), ('Azul claro','62a6cc'), ('Verde','2f8159'), ('Amarelo','f4c03d'), ('Laranxa','ea752c'), ('Mariño','25364f'),
        ('Rosa forte','dc6a8b'), ('Lila','9d8fc4'), ('Turquesa','3fb3ae'), ('Pel','dba078'), ('Pel morena','ae7450'), ('Pel clara','edbb98'), ('Pelo','3a2a22'), ('Pelo claro','a8804e'),
        ('Goma','2a2a2e'), ('Carena','8f3b2e'), ('Bronce','5b4a34'), ('Porta','5d4030'), ('Sombra','40382f')):
    surface(name,tone,.6)
for name,tone in (('Esmalte mar','2f6fae'), ('Esmalte ceo','7fb4d6'), ('Esmalte mariño','1e3a66'), ('Esmalte branco','f4eee0'), ('Esmalte area','d9b985'), ('Esmalte negro','2b2a2e'),
                  ('Esmalte verde','3d8a55'), ('Esmalte vermello','b93a34'), ('Esmalte ouro','e2ab3a'), ('Esmalte violeta','7c5aa0')):
    surface(name,tone,.42,texture=(tone,(5.,5.,5.),.003))
surface('Area fina','efd8a4',.9,texture=('d9ba80',(3.,3.,3.),.01))
surface('Ferro','2e3335',.42,.4)
surface('Aceiro','c3c9cb',.28,.65)
surface('Cristal','36495a',.2,.3)
surface('Varanda de vidro','9fc0c9',.18,.2)
surface('Farol','ffd693',.32,glow=6.)
surface('Lámpada','ffe7b2',.32,glow=7.)
surface('Sinal vermello','ff3a2c',.32,glow=6.)
surface('Sinal verde','36e79a',.32,glow=5.)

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
        ('Lanterna','d8dcd2','9fb0b4','ffe3a0',dict(dawn=2.2,day=.12,evening=2.4,dusk=6.,night=7.)),
        ('Cristal das Galerías','bcd0d6','6f8894','ffc57c',dict(dawn=.16,day=0.,evening=.2,dusk=.5,night=.62)),
        ('Obelisco','a9c6cf','6f97a6','bfe6ff',dict(dawn=.3,day=.02,evening=.16,dusk=1.3,night=1.9))):
    bs = surface(name,tone,.18,.15,(shade,(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)

for family,tones in (
        ('Toxo',('38482c','4a5e30','61753a','788b40','93993f','c0a53a','e3bd3c')),
        ('Uz',('4a4133','5d4b3f','74584f','8d6766','a47a80','b88f98','cba9ae')),
        ('Piñeiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Prádano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('e48bb0','d76a9a','f3b7cc','f0c23a')):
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
    fine.append(points[-1])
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


# --- The coast and the lie of the land -------------------------------------------------------

# The shore from Punta Herminia round the headland, As Lapas, the Aquarium and the bay to Monte de San Pedro.
atlantico = [(-46.,-14.5),(-31.,-15.),(-24.,-16.5),(-20.,-19.4),(-16.5,-21.8),(-13.,-22.2),(-10.8,-19.8),(-9.9,-16.2),(-8.6,-14.2),(-7.1,-14.6),
             (-6.1,-17.2),(-5.,-20.6),(-2.6,-23.),(.8,-23.8),(3.8,-22.4),(6.,-19.6),(7.3,-16.),(8.,-12.),(8.,-7.8),(7.2,-3.8),(6.,-.4),(4.8,2.4),(3.1,4.4),(2.6,6.2),
             (3.8,7.8),(6.4,8.4),(7.9,9.6),(7.6,11.2),(5.6,12.6),(4.,14.4),(2.7,17.6),(1.3,21.4),(-.3,25.2),(-1.9,28.8),(-2.9,32.),(-2.9,35.),(-1.9,37.8),(-.1,39.7),(2.,40.6),(3.8,40.5),
             (4.8,39.8),(5.8,40.2),(7.2,41.4),(8.5,43.2),(9.2,45.4),(8.9,47.8),(7.4,50.),(5.2,51.6),(4.,53.6),(3.6,59.)]
ria = [(-46.,48.4),(-32.,48.),(-22.,46.8),(-14.,45.8),(-9.8,43.8),(-8.,40.8),(-8.7,37.),(-12.,32.6),(-14.6,28.4),(-18.6,25.),(-22.,20.),(-23.,14.),(-31.,12.),(-46.,12.)]
areais = ((-8.3,-12.4,2.7),(2.7,6.,1.6),(-2.9,34.,2.4),(-2.,37.4,2.4),(.2,39.7,2.4),(2.4,40.5,2.2))        # beaches as (x, d, radius)


def areal(x, d):
    """Share of sand along the shore, 0 on the rocks."""
    return np.clip(2.6*np.max([1.2-((x-a)**2+(d-b)**2)/r/r for a,b,r in areais],axis=0),0.,1.)


def shoreline():
    """The closed outline of the land, with the sea on its right. Rocks break up the line, sand keeps it smooth."""
    x, d, h = np.array(curve(atlantico,.2)).T
    s = .2*np.arange(x.size)
    rough = (1.-areal(x,d))*np.where(d < 12.,1.,.55)*(d < 57.)
    out = rough*(.62*bd._fractal(.42*s,0.*s+.5,11,4,.62)-.05)
    x, d = x+out*np.sin(h), d-out*np.cos(h)
    p, q, _ = np.array(curve(ria,.3)).T
    return np.concatenate((np.stack((x,d),1),[(-46.,59.)],np.stack((p,q),1)))


linde = shoreline()
illotes = [(-4.4,-28.6,.9),(-2.9,-29.6,.5),(5.2,-27.4,1.),(6.6,-26.2,.55),(11.4,-18.4,1.1),(12.6,-17.2,.6),(11.6,-7.4,.7),(-13.4,-27.,.9),(10.6,8.6,.7),(9.9,13.6,.5),(-22.,-25.,1.1)]


def offshore(X, D):
    """How far points lie out at sea, negative on land, and how far along the shore."""
    px, pd = linde.T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    off, along = np.empty(X.size), np.empty(X.size)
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
        along[k:k+5000] = .2*i
    return off.reshape(X.shape), along.reshape(X.shape)


rosa_at, rosa_r, rosa_tilt = (3.9,-10.6), 2.5, .15
menhires_at = -6.6, -9.4


def relevo(X, D, off):
    """Height of the ground: the Tower's hill, the cliffs, the town sinking to the isthmus and Monte de San Pedro."""
    base = np.interp(D,(-30.,-4.,9.,14.,24.,34.,43.,58.),(-3.25,-3.1,-2.75,-2.6,-3.,-4.25,-4.4,-4.45))
    r = np.hypot(X-torre_at[0],(D-.3)/1.22)
    wild = np.clip((r-4.)/4.,0.,1.)*np.clip((13.-D)/3.,0.,1.)
    z = base*ease((r-3.7)/12.4)+.16*wild*bd._fractal(.31*X,.31*D,5,3)
    z += -.5*ease((-8.-X)/5.)*(D < 13.)*ease((2.-D)/8.)
    for (a,b),reach,tilt in ((rosa_at,rosa_r+.35,rosa_tilt),(menhires_at,1.7,.1)):
        q = np.hypot(X-a,D-b)
        flat = base_at(a,b)+tilt*(D-b)
        z = z+(flat-z)*(1.-ease((q-reach)/1.5))
    z += -1.15*ease(2.4-np.hypot(X-6.3,D-10.1))                                          # the low rocks of the Aquarium
    z += np.clip((D-45.)/10.,0.,1.)*(.35+.95*ease((-4.5-X)/7.))*(X < 4.)                 # the suburbs climb a little
    z += (2.05*ease((X-2.7)/2.4)*(1.-.3*ease((X-7.2)/2.6))+.16*bd._fractal(.6*X,.6*D,9,3)*ease((X-3.)/1.5))*ease((D-40.4)/3.6)
    # Cliffs: a steep face with ledges, or a gentle slope of sand.
    inland = -off
    ledge = .1*np.sin(9.*np.clip(inland,0.,2.)+3.*bd._noise(.7*X,.7*D,3))
    high = np.where(D > 42.5,1.5,np.where(D > 12.5,.95,1.55))
    t = np.clip(inland/high+ledge*np.clip(inland,0.,.4),0.,1.)
    rock = sea-.5+(z-sea+.5)*t**.72
    # A beach lies in front of the same slope, wide in the bay and a few steps deep in the coves.
    strand = strand_at(D)
    sand = sea+.02+.17*np.minimum(inland,strand)
    sand = sand+(z-sand)*np.clip((inland-strand)/np.where(D > 20.,.2,np.where(X < 0.,2.3,1.1)),0.,1.)**.8
    soft = areal(X,D)
    z = rock+(sand-rock)*soft
    return np.where(off > 0.,sea-.35-.4*off*(1.-.7*soft),z)


def strand_at(D):
    return np.where(D > 20.,3.1,1.5)


def base_at(a, b):
    r = hypot(a-torre_at[0],(b-.3)/1.22)
    return float(np.interp(b,(-30.,-4.,9.),(-3.25,-3.1,-2.75))*ease((r-3.7)/12.4))


torre_at = -2.5, 0.
grid, west, south = .2, -46., -26.
_x, _d = np.meshgrid(np.arange(west,13.,grid),np.arange(south,60.,grid),indexing='ij')
_off = offshore(_x,_d)[0]
altura, afora = relevo(_x,_d,_off).tolist(), _off.tolist()


def raster(field, x, d):
    u, v = min(len(field)-1.001,max(0.,(x-west)/grid)), min(len(field[0])-1.001,max(0.,(d-south)/grid))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])


def chan(x, d):
    """The ground under a point."""
    return raster(altura,x,d)


def fondo(x, d):
    """Metres from the shore, positive on land."""
    return -raster(afora,x,d)


# --- Headland --------------------------------------------------------------------------------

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


def cape_material():
    """Short grass, heath and gorse, pale granite with a dark foot, and sand in the coves."""
    tree = surface('Cabo','9db25c',.9,texture=('6f8b43',(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Mato',(3.8,3.8,3.8),'56602f','948a4c'), ('Pena',(1.7,1.7,1.1),'8a7252','dcc7a0',(.3,.62),6.),
                 ('Area',(1.4,1.4,1.4),'d3ae72','ecd09a'), ('Mollada',(5.,5.,5.),'2a2620','5d5140')):
        out = shaded(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])


def terrain(name, xs, ds, keep, mat='Cabo', fine=True, join=None):
    """A piece of ground over uneven rows and columns, with what grows there painted on."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    off = offshore(X,D)[0]
    Z = relevo(X,D,off)
    soft, inland = areal(X,D), -off
    if fine:
        # Broken rock: push the cliff faces about.
        cliff = (1.-soft)*ease((1.9-inland)/.7)*ease((inland+.5)/.4)
        a, b, c = [bd._fractal(1.15*X+7.*k,1.15*D,20+k,3) for k in range(3)]
        U, V, Z = X+.24*cliff*a, D+.24*cliff*b, Z+.2*cliff*c
    else:
        U, V = X, D
    if join is not None:
        # Bind the fine mesh to the two coarse edges behind the stadium.
        # Even the jittered cliff tops have to meet the paving here.
        ax,ad = join
        def edge(x,d):
            return relevo(x,d,offshore(x,d)[0])
        U[0],V[0] = xs[0],ds
        U[:,0],V[:,0] = xs,ds[0]
        Z[0] = np.interp(ds,ad,edge(np.full_like(ad,xs[0]),ad))
        Z[:,0] = np.interp(xs,ax,edge(ax,np.full_like(ax,ds[0])))
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    near = off < .9
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= near[i:len(xs)-1+i,j:n-1+j]
    mx, md = .25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]), .25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1])
    use &= keep(mx,md)
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),mat,True)
    if mat == 'Cabo':
        r = np.hypot(X-torre_at[0],(D-.3)/1.22)
        patch = bd._fractal(.3*X,.3*D,31,4)
        wild = .5*bd._fractal(1.1*X,1.1*D,32,3)
        rise = inland-soft*strand_at(D)
        rock = np.clip(ease((1.4+.9*wild-rise)/.3)*(1.-soft*(rise < 0.))+ease((patch-.4+.3*wild)/.1)*ease((r-6.)/3.)*(D < 12.),0.,1.)
        smooth = np.minimum(np.hypot(X-rosa_at[0],D-rosa_at[1])-rosa_r,np.hypot(X-menhires_at[0],D-menhires_at[1])-1.2)
        bush = ease((bd._fractal(.62*X+.2*D,.8*D,33,5,.62)+.3*wild+.02+.12*ease((-6.-D)/9.))/.3)*ease((r-4.6)/2.4)*ease((smooth-.2)/.9)
        fields = dict(Pena=rock*ease((smooth+.1)/.5),Mato=bush*(1.-soft)*(1.-.4*(D > 40.)),Area=soft*ease((inland+.6)/.3)*ease((.1-rise)/.2),
                      Mollada=(1.-.75*soft)*ease((sea+.62+.35*wild-Z)/.2))
        for label,values in fields.items():
            ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


town_at = 12.6          # the park ends and the town begins


def lands():
    cape_material()
    terrain('Headland',spaced((-27.,-12.,.26),(-12.,3.,.17),(3.,9.4,.13)),spaced((-25.6,-13.,.13),(-13.,town_at,.18)),
            lambda x,d: np.full(x.shape,True))
    xs = spaced((-46.,-24.,1.1),(-24.,3.2,.45),(3.2,9.4,.45))
    ds = spaced((town_at,40.4,.4),(40.4,59.,.54))
    terrain('Bank',xs,ds,lambda x,d: ~((x > 3.2)&(d > 40.4)),'Lousado',fine=False)
    # The first row and column subdivide every edge of the bank exactly.
    hill_x = np.r_[np.linspace(3.2,9.4,3*(xs>3.2).sum()+1),np.linspace(9.4,10.4,7)[1:]]
    hill_d = np.linspace(40.4,59.,3*(ds>40.4).sum()+1)
    terrain('Castle hill',hill_x,hill_d,lambda x,d: np.full(x.shape,True),join=(xs,ds))


def strand():
    """Orzán and Riazor: golden sand in one long crescent, dark where the last wave has left it."""
    tree = surface('Area da praia','ecc885',.9,texture=('d6ac68',(.8,.8,.8),.012)).node_tree
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss = [tree.nodes.new('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange')]
    wet.attribute_name = 'Mollada'
    tree.links.new(wet.outputs['Fac'],mix.inputs[0])
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color('9c784d')
    tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    tree.links.new(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    tree.links.new(gloss.outputs[0],bs.inputs['Roughness'])
    # Rows across the beach follow the waterline.
    line = [p for p in curve(atlantico,.2) if 29.5 < p[1] < 41.2 and p[0] < 4.6]
    across = np.linspace(-.7,3.35,28)
    points, damp = [], []
    for p in line:
        soft = float(areal(*p[:2]))
        for t in across:
            x, d = beside(p,-t)
            points.append(xyz(x,d,sea+.045+.17*min(t,3.1)-.6*(1.-soft)))
            damp.append(float(ease((.62-t+.14*sin(4.*p[1]))/.25)))
    n = len(across)
    ob = mesh('Shore • Orzán e Riazor',points,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(line)-1) for j in range(n-1)],'Area da praia',True)
    ob.data.attributes.new(name='Mollada',type='FLOAT',domain='POINT').data.foreach_set('value',damp)


# --- The Atlantic ----------------------------------------------------------------------------

# Lines of surf: distance from the rocks, height, share of foam and phase.
breakers = ((1.25,.1,1.,.4),(2.9,.15,1.,2.1),(5.1,.17,.85,4.4),(7.9,.17,.6,.9),(11.4,.14,.4,3.3))


def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0a4364')
    ramp.color_ramp.elements[1].color = color('1c6e98')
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
    for label,tone in (('Baixío','4fb8ad'),('Vento','5f9fbf')):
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
    link(product(field('Escuma'),grain((2.9,2.9,1.),.2,.5)),lace.inputs[0])
    link(product(field('Escuma'),grain((7.5,7.5,1.),.24,.44)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def waters(name, X, D):
    """The sea with its swell, the surf along the rocks, the shallows and the path of the sun."""
    off, s = offshore(X,D)
    isles = np.min([np.hypot(X-a,D-b)-.92*r for a,b,r in illotes],axis=0)
    soft = areal(X,D)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    # Where the swell meets the coast: all along the headland, less in the bay, hardly in the harbour.
    open_to = np.interp(D,(-20.,-6.,3.,12.,30.,36.,46.,56.),(1.,1.,.55,.8,.6,.55,.7,.3))*np.where(X < -9.,(D < 5.)*1.,1.)
    Z = .014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
    foam = open_to*np.exp(-(np.maximum(0.,off-.12)/(.24+.5*wild))**2)
    foam = np.maximum(foam,np.exp(-(np.maximum(0.,isles)/(.22+.5*wild))**2)*np.interp(D,(5.,14.),(1.,.5)))
    # White water left behind by the last waves, in long drifts.
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)
    foam = np.maximum(foam,.8*open_to*ease((drift-.12)/.2)*np.exp(-np.maximum(0.,off)/2.1))
    foam = np.maximum(foam,.7*ease((drift-.1)/.2)*np.exp(-np.maximum(0.,isles)/1.)*(D < 5.))
    for r,h,share,phase in breakers:
        small = np.where(D > 30.,.42,1.)
        bend = r*small*(1.+.16*np.sin(.31*s+phase)+.09*np.sin(.83*s+2.3*phase)+.05*np.sin(2.1*s))
        q = (off-bend)/small**.5
        whole = np.clip(.45+.85*np.sin(.33*s+1.7*phase)+.4*np.sin(.79*s+phase),0.,1.)*np.where(D > 30.,1.,ease((3.-D)/6.))
        crest = np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.6)**2))
        Z += h*small*crest*(.4+.6*whole)*np.where(D > 30.,1.,ease((8.-D)/8.))*(off > 0.)
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.1)/.19)**2),.62*np.exp(-np.maximum(0.,q)/.7)*(q > -.1)))
    # The long swell comes in from the north-west.
    swell = np.sin(2.1*(-.72*X+.69*D)+.7*np.sin(.2*X+.3*D))
    out_there = ease((off-2.)/6.)*np.where(X < -9.,(D < 8.)*1.,1.)
    Z += .045*swell*out_there*np.clip((40.-D)/22.,0.,1.)
    # A few crests tumble far out.
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.62)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.12)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.55*caps*out_there*np.clip((22.-D)/14.,0.,1.))
    away = np.clip((D-6.)/40.,0.,1.)
    u = X*np.array([lens.scale(d) for d in D[0]])
    fields = dict(
        Escuma=np.clip(foam,0.,1.),
        Baixío=np.clip(.85*np.exp(-np.maximum(0.,off)/np.where(D > 26.,3.2,1.5))*(.35+.65*np.maximum(soft,(D > 30.)&(X > -4.)))
                       +.3*np.exp(-np.maximum(0.,off)/1.2)+.3*np.exp(-np.maximum(0.,isles)/.8),0.,1.),
        Vento=np.clip((.08+.5*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.12*away+.12*np.maximum(0.,swell)*out_there,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.03*np.maximum(0.,horizon-D)))**2)*np.clip((D+4.)/20.,0.,1.) for label,at in (('Sol',sunset),('Alba',sunrise))})
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(sea+Z).ravel()),1).tolist()]
    used = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        used |= off[i:X.shape[0]-1+i,j:n-1+j] > -.75
    i, j = np.nonzero(used)
    ob = mesh(name,points,np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())


def ocean():
    sea_material()
    rows = spaced((-47.,-12.,.15),(-12.,12.,.3),(12.,horizon,.42))
    left = np.interp(rows,(-14.4,-9.,-4.,0.,4.,7.,12.,16.,20.,25.,30.,35.,39.,41.,44.,49.,53.,horizon),(0.,5.6,5.2,3.4,1.8,1.2,3.2,2.2,1.,-1.2,-3.4,-4.2,-1.4,2.,6.4,6.4,4.2,3.))
    reach = np.array([lens.reach(d)+3. for d in rows])
    left = np.where(rows < -14.4,-reach,left+(-reach-left)*np.clip((-9.-rows)/5.4,0.,1.))
    t = np.linspace(0.,1.,151)[:,None]
    waters('Mar do Orzán',left+(reach-left)*t,np.broadcast_to(rows,(151,rows.size)))
    rows = spaced((9.,horizon,.6))
    reach = np.array([lens.reach(d)+3. for d in rows])
    t = np.linspace(0.,1.,61)[:,None]
    right = np.interp(rows,(9.,20.,28.,36.,41.,46.,56.),(-20.,-20.,-13.,-9.,-7.6,-8.,-8.))
    waters('Ría da Coruña',-reach+(right+reach)*t,np.broadcast_to(rows,(61,rows.size)))


def open_sea():
    """Water behind the horizon, up to the shore of Arteixo. It only shows when a tilt lifts the eye over the near sea."""
    d = 146.
    z = lens.at(0.,skyline+.0008,d)[1]
    shore = [lens.at(u,skyline+low,d) for u,low in ((9.6,.0008),(9.,.0035),(8.1,.009),(7.,.018),(5.9,.03),(5.2,.045),(4.8,.07),(4.6,.3))]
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
    for (a,p),(b,q) in zip(shore,shore[1:]):
        f.face([(b,d,q),(lens.at(46.,skyline,d)[0],d,q),(lens.at(46.,skyline,d)[0],d,p),(a,d,p)],'Mar aberto')


# --- Torre de Hércules -----------------------------------------------------------------------

side, shaft = 1.21, 6.9           # half the width of the shaft, and its height


def pierced(f, half, top, holes, mat):
    """A wall in the plane d = 0 with rectangular recesses given as (x, z, w, h, depth, back)."""
    xs = sorted({-half,half,*(round(x+s*w*.5,4) for x,_,w,_,_,_ in holes for s in (-1,1))})
    zs = sorted({0.,top,*(round(z+s*h*.5,4) for _,z,_,h,_,_ in holes for s in (-1,1))})
    for a,b in zip(xs,xs[1:]):
        for c,e in zip(zs,zs[1:]):
            u, v = (a+b)*.5, (c+e)*.5
            if not any(abs(u-x) < w*.5 and abs(v-z) < h*.5 for x,z,w,h,_,_ in holes):
                f.face([(a,0.,c),(b,0.,c),(b,0.,e),(a,0.,e)],mat)
    for x,z,w,h,depth,back in holes:
        a, b, c, e = x-w*.5, x+w*.5, z-h*.5, z+h*.5
        f.face([(a,depth,c),(b,depth,c),(b,depth,e),(a,depth,e)],back)
        for p,q in (((a,c),(b,c)),((b,c),(b,e)),((b,e),(a,e)),((a,e),(a,c))):
            f.face([(p[0],0.,p[1]),(q[0],0.,q[1]),(q[0],depth,q[1]),(p[0],depth,p[1])],'Granito liso')


def surround(f, x, z, w, h, t=.055, out=.035):
    """The neoclassical frame of a window: jambs, an eared lintel under a drip mould, and a sill."""
    for s in (-1,1):
        f.box(x+s*(w+t)*.5,-out*.5,z,t,out,h,'Granito liso')
    f.box(x,-out*.6,z+(h+t)*.5,w+3.4*t,out*1.2,t,'Granito liso')
    f.box(x,-out*.95,z+h*.5+t*1.25,w+4.2*t,out*1.9,t*.5,'Granito liso')
    f.box(x,-out*.75,z-h*.5-t*.4,w+2.6*t,out*1.5,t*.8,'Granito liso')


def helix(f, z0, z1):
    """One turn's share of the band that winds up the tower where the Roman ramp ran."""
    a, out, t = side+.035, .05, .042
    f.shape([(x,y,z+v) for x,z in ((-a,z0),(a,z1)) for y,v in ((.01,-t),(-out*.55,-t),(-out,-.3*t),(-out,.7*t),(.01,t))],
            [(j,j+5,j+6,j+1) for j in range(4)]+[(0,1,2,3,4),(9,8,7,6,5)],'Granito liso')


def shaft_face(f, rows, first, doors=False):
    """A side of the shaft. rows are the heights of its pairs of windows, first the foot of the lowest band."""
    holes = [(s*.46,z,.29,.46,.07,'Granito fondo') for z in rows for s in (-1,1)]
    if doors:
        holes += [(s*.36,.37,.36,.74,.1,'Bronce') for s in (-1,1)]
    pierced(f,side,shaft,holes,'Granito da Torre')
    for x,z,w,h,_,_ in holes[:2*len(rows)]:
        surround(f,x,z,w,h)
    if doors:
        for s in (-1,1):
            surround(f,s*.36,.37,.36,.74,.06,.045)
            for i in (-1,1):
                for z in (.13,.35,.57):
                    f.box(s*.36+i*.08,.09,z,.115,.025,.17,'Madeira')
            f.box(s*.36,.09,.37,.014,.03,.72,'Sombra')
    for s in (-1,1):
        panel(f,s*(side-.15),-.003,shaft*.5+.28,.02,shaft-.9,'Granito fondo')
    k = 0
    while first+1.26*k < shaft-.4:
        helix(f,first+1.26*k,first+1.26*k+.315)
        k += 1


def octagon(f, r, z0, z1, mat='Granito da Torre'):
    """An eight-sided drum, r to the middle of a side."""
    lathe(f,[(z0,r/cos(pi/8)),(z1,r/cos(pi/8))],mat,8,pi/8)


def tower():
    f = torre
    # Seen from outside every side starts a quarter turn of the band higher than the one to its left.
    for i,(rows,first,doors) in enumerate((((1.83,3.09,4.35,5.61),1.,True),((.89,2.15,3.41,4.67,5.93),1.315,False),((1.2,2.46,3.72,4.98,6.24),1.63,False),((1.51,2.77,4.03,5.29),.685,False))):
        turn = 90.*i
        a = radians(turn)
        shaft_face(f.child(side*sin(a),-side*cos(a),0.,turn),rows,first,doors)
    sq = sqrt(2.)
    lathe(f,[(0.,(side+.09)*sq),(.12,(side+.09)*sq),(.17,(side+.03)*sq)],'Granito liso',4,pi/4,lid=False)
    lathe(f,[(shaft-.09,(side+.0)*sq),(shaft-.05,(side+.06)*sq),(shaft+.02,(side+.07)*sq),(shaft+.09,(side+.19)*sq),(shaft+.17,(side+.21)*sq),(shaft+.2,(side+.02)*sq)],'Granito liso',4,pi/4)
    # A concave skirt carries the square over to the octagon, with a stone pyramid leaning on every corner.
    foot, w, r = shaft+.2, side-.01, 1.03
    e, m = r*sin(pi/8)/cos(pi/8), 5
    skirt = [(w+(e-w)*i/m,-r-(w-r)*(1.-sin(pi*.5*i/m)),foot+.36*(1.-cos(pi*.5*i/m))) for i in range(m+1)]
    tip = r/sq+.004,-r/sq-.004,foot+1.08
    rim = skirt+[tuple(a+(b-a)*i/m for a,b in zip(skirt[-1],tip)) for i in range(1,m+1)]
    spur = [(w+(tip[0]-w)*i/m*.5,-w-(tip[1]+w)*-i/m*.5,foot+1.08*(i/m*.5)**1.55) for i in range(2*m+1)]
    for k in range(4):
        g = f.child(0.,0.,0.,90.*k)
        for (x0,y0,z0),(x1,y1,z1) in zip(skirt,skirt[1:]):
            g.face([(-x0,y0,z0),(x0,y0,z0),(x1,y1,z1),(-x1,y1,z1)],'Granito da Torre')
        for i in range(2*m):
            a, b, c, h = rim[i], spur[i], spur[i+1], rim[i+1]
            g.face([a,b,c,h] if i else [b,c,h],'Granito da Torre')
            g.face([(-p[1],-p[0],p[2]) for p in ([b,a,h,c] if i else [b,h,c])],'Granito da Torre')
    # The octagon of 1790 with its tall windows, the terrace and the smaller drum under the lamp.
    z1, z2 = shaft+1.72, shaft+2.8
    octagon(f,r,foot,z1)
    for k in range(8):
        g = f.child(r*sin(k*pi/4),-r*cos(k*pi/4),0.,45.*k)
        if k%2 == 0:
            panel(g,0.,-.004,foot+.9,.2,.5,vidros[(2,3,4,1)[k//2]])
            surround(g,0.,foot+.9,.2,.5,.045,.03)
        else:
            for x,z,p,q in ((-.27,z1-.42,.025,.5),(.27,z1-.42,.025,.5),(0.,z1-.16,.56,.025)):
                panel(g,x,-.004,z,p,q,'Granito fondo')
    lathe(f,[(z1-.02,r/cos(pi/8)),(z1+.03,(r+.05)/cos(pi/8)),(z1+.09,(r+.12)/cos(pi/8)),(z1+.13,(r+.12)/cos(pi/8)),(z1+.13,(r+.04)/cos(pi/8)),(z1+.27,(r+.04)/cos(pi/8)),
             (z1+.27,(r-.06)/cos(pi/8)),(z1+.14,(r-.06)/cos(pi/8))],'Granito liso',8,pi/8)
    r2 = .57
    octagon(f,r2,z1+.13,z2)
    for k in range(8):
        g = f.child(r2*sin(k*pi/4),-r2*cos(k*pi/4),0.,45.*k)
        arch(g.child(0.,0.,z1+.3),.2,.42,.1,.035,'Granito liso','Granito fondo' if k%2 else vidros[3-k//2%3],n=6)
    lathe(f,[(z2-.02,r2/cos(pi/8)),(z2+.03,(r2+.05)/cos(pi/8)),(z2+.07,(r2+.12)/cos(pi/8)),(z2+.11,(r2+.12)/cos(pi/8))],'Granito liso',8,pi/8)
    # Stair turret on the east side, its dome no taller than the drum.
    g = f.child(-.56,-.22,z1+.13)
    lathe(g,[(0.,.24),(.56,.24),(.58,.29),(.64,.29)],'Granito da Torre',8)
    lathe(g,[(.64,.27),(.74,.24),(.82,.16),(.87,.05),(.93,.04),(.95,.01)],'Granito liso',8)
    panel(g.child(0.,-.222),0.,-.004,.28,.11,.32,'Porta')
    # Gallery, lantern and dome.
    deck = z2+.11
    rail = (r2+.09)/cos(pi/8)
    ring = [(rail*cos(pi/8+k*pi/4),rail*sin(pi/8+k*pi/4)) for k in range(9)]
    for a,b in zip(ring,ring[1:]):
        for z in (.1,.2):
            f.tube((*a,deck+z),(*b,deck+z),.008,'Aceiro',n=4)
        for t in (0.,.25,.5,.75):
            x, d = a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])
            f.tube((x,d,deck),(x,d,deck+.2),.006 if t else .01,'Aceiro',n=4)
    lathe(f,[(deck,.42),(deck+.14,.42),(deck+.15,.39)],'Granito liso',12)
    lathe(f,[(deck+.15,.36),(deck+.52,.36)],'Lanterna',12)
    for k in range(12):
        a = pi/12+k*pi/6
        f.tube((.37*cos(a),.37*sin(a),deck+.14),(.37*cos(a),.37*sin(a),deck+.53),.011,'Aceiro',n=4)
    lathe(f,[(deck+.33,.372),(deck+.345,.372)],'Aceiro',12)
    lathe(f,[(deck+.52,.4),(deck+.56,.41),(deck+.6,.38),(deck+.7,.31),(deck+.78,.2),(deck+.82,.09),(deck+.88,.07),(deck+.92,.04)],'Zinc',12)
    f.lump(0.,0.,deck+.97,.055,.055,.055,'Zinc',n=8,bands=5)
    # The tall finial of the stair, behind the lamp.
    g = f.child(-.06,.6,z1+.13)
    lathe(g,[(0.,.21),(.5,.195),(.51,.21),(.55,.21),(.56,.19),(1.1,.165),(1.11,.18),(1.14,.18),(1.15,.155),(1.62,.125),(1.63,.14),(1.66,.14),(1.67,.115),(2.1,.085),(2.11,.105),(2.14,.105),(2.3,.012)],'Granito da Torre',10)
    g.tube((0.,0.,2.28),(0.,0.,2.72),.009,'Ferro',.005,n=4)
    return deck


def arch(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94):
    """An arched opening with a moulded reveal, springing at h. The sill is at zero."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(line)],glass)
    if frame:
        points, faces = [], []
        for i,(x,z) in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            u, v = b[0]-a[0], b[1]-a[1]
            s = frame/max(1e-5,hypot(u,v))
            points += [(x-v*s*e,-.004-frame*k,z+u*s*e) for e,k in ((0.,0.),(0.,depth),(1.,depth*.66),(1.,0.))]
            if i:
                k = 4*(i-1)
                faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
        f.shape(points,faces,mat)


def precinct():
    """The round platform with its parapet, open towards the avenue on the east."""
    f = Frame('Recinto da Torre',*torre_at)
    n, r = 40, 3.25
    for z0,z1,a,b,mat in ((-1.5,.0,r,r,'Granito do recinto'),(.0,.05,r+.05,r+.05,'Granito liso')):
        lathe(f,[(z0,a),(z1,b)],mat,n,lid=False)
    gap = lambda a: abs(atan2(sin(a-pi),cos(a-pi))) < .2                     # the way in
    ring = [2*pi*i/n for i in range(n+1)]
    f.face([((r+.05)*cos(a),(r+.05)*sin(a),.05) for a in ring[:-1]],'Baldosa')
    for a,b in zip(ring,ring[1:]):
        if gap((a+b)*.5):
            continue
        p = [(q*cos(t),q*sin(t)) for q,t in ((r+.05,a),(r+.05,b),(r-.1,b),(r-.1,a))]
        prism(f,p,.05,.22,'Granito do recinto','Granito liso')
    for k,t in enumerate((.6,1.4,2.2,4.1,4.9,5.6)):
        lathe(f.child(2.2*cos(t),2.2*sin(t),.05),[(0.,.16),(.09,.16)],'Granito claro',8)
    # The way in, between two low walls.
    f.box(-r-.42,0.,-.12,.94,1.16,.29,'Baldosa')
    for s in (-1,1):
        f.box(-r-.42,s*.64,-.1,.94,.12,.64,'Granito do recinto')
        f.box(-r-.42,s*.64,.24,.98,.16,.05,'Granito liso')
    return f


def floodlights():
    f = torre
    # Projectors out on the lawn wash the whole shaft at night. In the evening the sun does the work.
    for name,at,to,watts in (('fachada',(.7,-6.1,.1),(0.,-side,5.),140.),('poñente',(6.1,-.6,.1),(side,0.,5.),140.)):
        glow(f,'Torre • '+name,at,watts,.6,'ffc98a',to,dawn=.2,evening=.12,dusk=.7)
        g = f.child(1.04*at[0],1.04*at[1],-.36,degrees(atan2(at[0],-at[1])))
        plots.append((*world(f,*at[:2]),.6))
        for x in (-.2,.2):
            g.box(x,.02,.12,.2,.12,.18,'Ferro')
            panel(g.child(x,.085,.12,180.),0.,0.,0.,.16,.13,'Farol')
    z = shaft+.3
    for name,x,d in (('fachada',0.,-side),('poñente',side,0.)):
        f.light('Octógono • '+name,(x*1.25,d*1.25,z-.02),6.,.2,'ffd096',(x*.6,d*.6,z+1.4))
    for x,d in ((.3,-.78),(.78,-.3)):
        f.light('Balcón do faro',(x,d,shaft+1.9),5.,.12,'ffd9a0',(.4*x,.4*d,shaft+2.7))


# --- Rosa dos Ventos -------------------------------------------------------------------------

def compass_rose():
    """Correa Corredoira's mosaic: an eight-pointed star over the sea, ringed by the emblems of the Celtic nations."""
    x, d = rosa_at
    z = base_at(x,d)
    f = Frame('Rosa dos Ventos',x,d,z)
    def disc(points, lift, mat):
        f.face([(a,b,rosa_tilt*b+lift) for a,b in points],mat)
    def circle(r, n=48, start=0.):
        return [(r*cos(start+2*pi*i/n),r*sin(start+2*pi*i/n)) for i in range(n)]
    def ring(r0, r1, lift, mats, n=48):
        for i in range(n):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            disc([(r1*cos(a),r1*sin(a)),(r1*cos(b),r1*sin(b)),(r0*cos(b),r0*sin(b)),(r0*cos(a),r0*sin(a))],lift,mats[i*len(mats)//n if len(mats) > 2 else i%len(mats)])
    lip = [(p,rosa_tilt*p[1]) for p in circle(rosa_r+.12)]
    for (a,e),(b,g) in zip(lip,lip[1:]+lip[:1]):
        f.face([(*a,e-.4),(*b,g-.4),(*b,g+.05),(*a,e+.05)],'Granito claro')
    ring(rosa_r-.08,rosa_r+.12,.05,['Granito claro','Granito gris'],64)
    ring(rosa_r-.3,rosa_r-.08,.05,['Esmalte mariño'],64)
    disc(circle(rosa_r-.3),.05,'Esmalte mar')
    ring(1.62,1.7,.056,['Esmalte ceo'])
    north = radians(10.)                 # true north lies towards the viewer, a little to the left
    def ray(a, r, w, base, light, dark):
        c, s = cos(a), sin(a)
        for q,mat in ((-1,light),(1,dark)):
            tri = [(0.,0.),(base*c-q*w*s,base*s+q*w*c),(r*c,r*s)]
            disc(tri if q < 0 else tri[::-1],.062+.004*(r > 1.8),mat)
    for i in range(8):
        a = -pi/2-north+pi/4*i
        if i%2:
            ray(a,1.58,.2,.4,'Esmalte ouro','Esmalte area')
    for i in range(0,8,2):
        ray(-pi/2-north+pi/4*i,2.12,.3,.5,'Esmalte branco','Esmalte area')
    disc(circle(.17,16),.072,'Esmalte mariño')
    disc(circle(.09,12),.076,'Esmalte ouro')
    # Emblems between the rays: shamrock, thistle, dragon, scallop, skull, triskelion, chalice, ermine.
    def blot(a, b, r, mat, n=10):
        disc([(a+r*cos(2*pi*i/n),b+r*sin(2*pi*i/n)) for i in range(n)],.066,mat)
    for i in range(8):
        a = -pi/2-north+pi/4*(i+.5)
        u, v = 1.36*cos(a), 1.36*sin(a)
        blot(u,v,.25,('Esmalte ceo','Esmalte branco')[i%2],14)
        def b(p, q, r, mat, n=8):
            disc([(u+p+r*cos(2*pi*k/n),v+q+r*sin(2*pi*k/n)) for k in range(n)],.071,mat)
        if i == 0:
            for p,q in ((-.08,-.01),(.08,-.01),(0.,.1)):
                b(p,q,.075,'Esmalte verde')
        elif i == 1:
            b(0.,.05,.1,'Esmalte violeta')
            b(0.,-.08,.07,'Esmalte verde')
        elif i == 2:
            b(-.04,.02,.1,'Esmalte vermello')
            b(.09,.07,.06,'Esmalte ouro')
        elif i == 3:
            b(0.,.02,.13,'Esmalte ouro',7)
            b(0.,-.12,.045,'Esmalte ouro')
        elif i == 4:
            b(0.,.04,.11,'Esmalte negro')
            b(0.,-.08,.06,'Esmalte negro')
        elif i == 5:
            for k in range(3):
                b(.09*cos(2.1*k+.5),.09*sin(2.1*k+.5),.065,'Esmalte vermello')
        elif i == 6:
            b(0.,.08,.1,'Esmalte ouro',6)
            b(0.,-.1,.06,'Esmalte ouro')
        else:
            b(0.,.04,.06,'Esmalte negro',4)
            b(0.,-.08,.09,'Esmalte negro',3)
    f.light('Rosa dos Ventos',(-1.2,-1.9,1.),12.,.3,'ffe0b0',(0.,.3,0.))


# --- Rocks, heath and paths ------------------------------------------------------------------

def in_view(x, d, z=0., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 21.1+margin and top < 1.06


def rocks(rng):
    """Fallen blocks along the foot of the cliffs, the skerries in the surf and pale outcrops in the grass."""
    f = Frame('Cons')
    def boulder(x, d, z, s, mat, n=6, flat=.8):
        f.child(x,d,z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.62,.95),s*rng.uniform(.6,1.)*flat,mat,rng,n=n)
    shore = [p for p in curve(atlantico,.21) if p[1] < 32. or p[0] > 4.4]
    for p in shore:
        if not in_view(*p[:2],sea) or areal(*p[:2]) > .35:
            continue
        near = p[1] < 12.
        for _ in range(2 if near else 1):
            r = rng.gauss(.12,.34)
            s = rng.uniform(.12,.34)*(1. if near else .7)*(1.7 if rng.random() < .1 else 1.)
            x, d = beside(p,r)
            wet = r > -.1
            boulder(x,d,sea+(.04 if wet else .3)*rng.random(),s,'Rocha mollada' if wet and rng.random() < .75 else rng.choice(('Rocha','Rocha clara')))
        if near and rng.random() < .16:
            # Ledges that the sea has not worn down yet.
            x, d = beside(p,rng.uniform(-.25,.3))
            s = rng.uniform(.38,.72)
            boulder(x,d,sea+.05,s,'Rocha mollada',8,.6)
            boulder(x+.1*s,d+.25*s,sea+.3*s,.82*s,rng.choice(('Rocha','Rocha clara')),8,.7)
    for _ in range(26):
        # Where the sand of Riazor ends against the hill.
        t = rng.random()
        x, d = 4.15+.5*t+rng.gauss(0.,.13), 39.9+1.7*t+rng.gauss(0.,.13)
        boulder(x,d,chan(x,d)+.02,rng.uniform(.09,.22),rng.choice(('Rocha','Rocha clara')))
    for a,b,r in illotes:
        boulder(a,b,sea-.05,r*.78,'Rocha',8,.62)
        boulder(a+.2*r,b+.1*r,sea+.22*r,r*.5,'Rocha clara',7,.7)
        for _ in range(9):
            t, q = rng.uniform(0.,2*pi), r*rng.uniform(.55,1.05)
            boulder(a+q*cos(t),b+q*sin(t),sea-.03,r*rng.uniform(.16,.36),'Rocha mollada' if q > .7*r else 'Rocha')
    for _ in range(420):
        x, d = rng.uniform(-22.,7.6), rng.uniform(-22.,9.)
        field = float(bd._fractal(np.array([.3*x]),np.array([.3*d]),31,4)[0])
        if field < .34 or fondo(x,d) < 1.7 or not free(x,d,.4) or hypot(x-torre_at[0],d) < 6.:
            continue
        s = rng.uniform(.09,.3)*(1.6 if rng.random() < .12 else 1.)
        boulder(x,d,chan(x,d)-.12*s,s,rng.choice(('Rocha clara','Rocha','Rocha clara')),6,.62)


def crags(rng):
    """Jointed granite in the cliffs: blocks standing out of the slope, with tongues of turf between them."""
    f = Frame('Cantís')
    for i,p in enumerate(curve(atlantico,.19)):
        if 12.4 < p[1] < 40.8 or p[1] > 52.4 or not in_view(*p[:2],sea+1.):
            continue
        k = 1. if p[1] < 12.4 else .62
        soft = float(areal(*p[:2]))
        for j in range(8):
            r = (.05+.25*j+rng.uniform(-.09,.09))*(1. if p[1] < 12.4 else .8)+soft*float(strand_at(p[1]))*1.05
            x, d = beside(p,-r)
            x += rng.uniform(-.09,.09)
            turf = float(bd._fractal(np.array([.9*x+3.]),np.array([.9*d]),61,3)[0])
            if turf > (.62 if p[1] < 12.4 else .95)-.16*j or fondo(x,d) < .03 or rng.random() < .09*j or not free(x,d,.12):
                continue
            s = k*rng.uniform(.17,.36)*(1.-.05*j)*(1.45 if rng.random() < .1 else 1.)
            z = chan(x,d)
            mat = 'Rocha mollada' if z < sea+.42*k+.2*rng.random() and soft < .4 else rng.choice(('Rocha','Rocha clara','Rocha clara','Rocha'))
            f.child(x,d,z-.12*s,degrees(p[2])+rng.gauss(0.,24.)).lump(0.,0.,0.,s*rng.uniform(.8,1.25),s*rng.uniform(.6,.95),s*rng.uniform(.6,1.25),mat,rng,n=rng.choice((5,6,7)),bands=3+(s > .24))


plots = []          # what stands on the headland, as (x, d, radius)
trails = []         # sampled footpaths, as (points, half width)


def free(x, d, gap=.2):
    """Whether a spot on the headland is clear of paths and monuments."""
    if any(hypot(x-a,d-b) < r+gap for a,b,r in plots):
        return False
    return all(min((x-p[0])**2+(d-p[1])**2 for p in line) > (w+gap)**2 for line,w in trails)


def trail(name, points, w, mat='Senda', lift=.022, step=.26):
    """A path laid over the ground."""
    f = Frame(name)
    line = curve(points,step)
    lift += .003*(len(trails)%7)
    trails.append((line,w*.5))
    for i,(p,q) in enumerate(zip(line,line[1:])):
        a, b = [w*.5*(1.+.12*sin(1.7*j)+.08*sin(4.1*j)) if mat == 'Senda' else w*.5 for j in (i,i+1)]
        for r0,r1,s0,s1 in ((-a,0.,-b,0.),(0.,a,0.,b)):
            quad = [beside(p,r0),beside(p,r1),beside(q,s1),beside(q,s0)]
            f.face([(x,d,chan(x,d)+lift) for x,d in quad],mat)
    return line


def paths():
    """The avenue from the town, the ring round the Tower and the trodden ways to the rose, the stones and the shore."""
    t = torre_at
    trail('Ground cover • avenida',[(t[0]-4.1,0.),(-8.6,.5),(-11.4,1.9),(-14.6,4.2),(-18.4,6.6),(-24.,8.4)],1.15,'Baldosa',.026)
    trail('Ground cover • sendas',[(t[0]+4.7*cos(a),.2+4.9*sin(a)) for a in [-2.95+5.9*i/16 for i in range(17)]],.42)
    for points,w in (([(-1.6,-4.8),(.2,-6.4),(1.,-8.4),(1.35,-10.2)],.36), ([(3.4,-13.1),(3.2,-14.8),(1.6,-17.2),(-.8,-19.2),(-3.,-18.6),(-4.2,-15.6),(-4.9,-12.4),(-5.6,-11.)],.3),
                     ([(-7.6,-7.8),(-7.4,-5.6),(-6.6,-3.4),(-5.7,-2.3)],.34), ([(-8.3,-9.4),(-10.6,-9.2),(-13.2,-10.4),(-15.8,-13.2),(-17.6,-16.6),(-18.2,-18.6)],.32),
                     ([(5.2,-8.3),(5.2,-6.4),(4.4,-3.6),(3.2,-1.2),(1.6,1.4),(.6,4.2),(.5,7.2),(.9,10.4),(1.2,12.4)],.36), ([(-13.2,-10.4),(-13.6,-6.4),(-12.8,-2.),(-11.8,1.6)],.34),
                     ([(-17.6,-16.6),(-20.4,-13.4),(-24.,-11.6)],.3), ([(-13.6,-6.4),(-17.6,-4.6),(-23.,-4.6)],.3)):
        trail('Ground cover • sendas',points,w)


def heath(rng):
    """Gorse in flower, bell heather and cushions of thrift along the edge."""
    f = Frame('Crown clusters • toxos')
    clumps = 0
    while clumps < 96:
        a, b = rng.uniform(-22.5,8.), rng.uniform(-23.,11.)
        field = float(bd._fractal(np.array([.62*a+.2*b]),np.array([.8*b]),33,5,.62)[0])
        if field < .02 or fondo(a,b) < .9 or not free(a,b,.4) or hypot(a-torre_at[0],b) < 5.8 or not in_view(a,b,chan(a,b)):
            continue
        clumps += 1
        family = 'Uz' if rng.random() < .3 else 'Toxo'
        wide = rng.uniform(.25,.75)
        for k in range(rng.choice((2,3,4,5,6,7))):
            x, d = a+rng.gauss(0.,wide), b+rng.gauss(0.,.8*wide)
            if not free(x,d,.14) or fondo(x,d) < .7:
                continue
            s = rng.uniform(.14,.3)*(1.25 if k == 0 else 1.)
            first = len(f.parts.faces)
            g = f.child(x,d,chan(x,d)+.24*s)
            tone = rng.randint(2,4) if family == 'Uz' else rng.choice((1,2,3,3,4,5))
            g.spray(0.,0.,0.,1.3*s,1.3*s,(.55 if family == 'Uz' else .82)*s,f'{family} {tone}',rng,n=5)
            g.finish_crown(first)
    # Loose tufts of longer grass keep the meadow from looking mown.
    f = Frame('Crown clusters • herba')
    n = 0
    while n < 3200:
        a, b = rng.uniform(-23.5,7.6), rng.uniform(-22.6,12.)
        if fondo(a,b) < .8 or hypot(a-torre_at[0],b) < 4.9 or not free(a,b,.1) or not in_view(a,b,chan(a,b)):
            continue
        field = float(bd._fractal(np.array([.5*a]),np.array([.7*b]),71,3)[0])
        if field < rng.uniform(-.5,.5):
            continue
        n += 1
        z, s = chan(a,b)-.01, rng.uniform(.06,.12)
        first = len(f.parts.faces)
        tone = rng.choice(('Prádano 4','Prádano 5','Prádano 6','Toxo 4','Prádano 3'))
        for k in range(5):
            t = 2*pi*k/5+rng.random()
            u, v = cos(t), sin(t)
            f.face([(a-.16*s*v,b+.16*s*u,z),(a+.16*s*v,b-.16*s*u,z),(a+.75*s*u,b+.75*s*v,z+s*rng.uniform(.8,1.25))],tone)
        f.finish_crown(first)
    f = Frame('Terrace flowers • herba de namorar')
    for p in curve(atlantico,.17):
        if p[1] > 9. or not in_view(*p[:2],-3.):
            continue
        r = rng.uniform(.95,2.2)
        x, d = beside(p,-r)
        if rng.random() < .3 or not free(x,d,.12) or areal(x,d) > .1:
            continue
        s = rng.uniform(.045,.1)
        for k in range(rng.randint(1,4)):
            a, b = x+rng.gauss(0.,.12), d+rng.gauss(0.,.12)
            f.lump(a,b,chan(a,b)+.3*s,s,s,.7*s,'Flor %d'%rng.choice((0,0,1,2)),n=5,bands=2)


# --- Sculptures and visitors -----------------------------------------------------------------

def on_ground(name, x, d, turn=0., lift=0.):
    return Frame(name,x,d,chan(x,d)+lift,turn)


def menhirs(rng):
    """Manolo Paz's family of menhirs for peace, each pierced by a square window."""
    a, b = menhires_at
    for i in range(12):
        t = 2*pi*i/12+rng.uniform(-.1,.1)
        r = 1.18 if i%3 else .74
        x, d = a+r*cos(t), b+1.05*r*sin(t)
        f = on_ground('Menhires pola Paz',x,d,degrees(rng.uniform(-.5,.5)),-.06)
        h, w, l = rng.uniform(.82,1.12), rng.uniform(.27,.36), rng.uniform(.16,.22)
        z0, z1, q = h*.5, h*.5+.15, .075
        mat = rng.choice(('Granito gris','Granito claro','Granito gris'))
        def slab(x0, x1, z0, z1, taper0, taper1):
            f.shape([(u*(taper1 if z == z1 else taper0),v*l*(.42 if z == z1 else .5),z) for z in (z0,z1) for u,v in ((x0,-1),(x1,-1),(x1,1),(x0,1))],
                    [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],mat)
        slab(-w*.5,w*.5,0.,z0,1.,.96)
        slab(-w*.5,-q,z0,z1,.96,.93)
        slab(q,w*.5,z0,z1,.96,.93)
        slab(-w*.5,w*.5,z1,h*.93,.93,.8)
        slab(-w*.4,w*.4,h*.93,h,.9,.6)
    f = on_ground('Menhires pola Paz',a,b)
    f.light('Menhires',(.1,-.3,.25),8.,.25,'ffdba6',(.2,1.,.7))
    plots.append((a,b,1.5))


def breogan():
    """The mythical king with his round shield, at the foot of the avenue to the Tower."""
    x, d = -8.5,1.65
    f = on_ground('Breogán',x,d,-18.)
    f.box(0.,0.,.1,.62,.62,.22,'Granito claro')
    f.box(0.,0.,.4,.4,.4,.42,'Granito claro')
    for s in (-1,1):
        f.tube((s*.07,s*.05,.6),(s*.055,0.,.98),.06,'Granito gris',.07,n=6)
    f.tube((0.,0.,.94),(0.,0.,1.36),.115,'Granito gris',.15,n=8)
    f.shape([(-.16,-.02,1.34),(.16,-.02,1.34),(.2,.14,.62),(-.2,.14,.62),(0.,.2,1.3),(0.,.26,.62)],[(0,1,4),(1,2,5,4),(0,4,5,3),(0,3,2,1)],'Granito gris')
    f.lump(0.,-.01,1.47,.07,.075,.09,'Granito gris',n=7,bands=4)
    f.tube((0.,-.01,1.5),(0.,-.01,1.6),.075,'Granito gris',.02,n=7)
    f.tube((-.14,0.,1.3),(-.24,-.12,1.02),.04,'Granito gris',n=5)
    f.child(-.24,-.17,.98).tube((0.,.02,0.),(0.,-.02,0.),.19,'Granito claro',n=14)
    f.child(-.24,-.17,.98).tube((0.,-.02,0.),(0.,-.045,0.),.06,'Granito claro',n=8)
    f.tube((.14,0.,1.3),(.24,-.05,1.),.04,'Granito gris',n=5)
    f.tube((.25,-.06,.55),(.25,-.06,1.72),.016,'Ferro',n=4)
    f.light('Breogán',(.3,-.9,.2),7.,.15,'ffd9a0',(0.,0.,1.1))
    plots.append((x,d,.6))


def sculptures():
    """Works along the shore: Ara Solis, the shell of Punta Herminia, the Hydra and the chariot of the sun."""
    x, d = .9,-19.9
    f = on_ground('Ara Solis',x,d,24.,-.08)
    for s in (-1,1):
        f.box(s*.34,0.,.46,.26,.34,1.,'Granito claro')
    f.box(0.,0.,1.08,1.08,.38,.26,'Granito gris')
    f.box(0.,.06,.12,.44,.36,.3,'Granito gris')
    plots.append((x,d,.8))
    # Moncho Amigo's shell: a steel horn that sings in the wind.
    x, d = -17.4,-18.6
    f = on_ground('Caracola',x,d,-24.)
    turnline = [(.62-.13*i+.05*cos(.8*i),-.34+.12*i,.42+.09*i+.12*sin(.9*i)) for i in range(9)]
    for i,(p,q) in enumerate(zip(turnline,turnline[1:])):
        f.tube(p,q,.4*(1.-i/9.)**.8+.03,'Corten',.4*(1.-(i+1)/9.)**.8+.03,n=10)
    f.tube(turnline[0],(turnline[0][0]+.03,turnline[0][1]-.03,.43),.44,'Corten',n=12)
    f.tube((turnline[0][0]+.04,turnline[0][1]-.04,.434),(turnline[0][0]+.046,turnline[0][1]-.046,.436),.37,'Sombra',n=12)
    f.box(.3,0.,.08,.9,.5,.2,'Granito gris')
    plots.append((x,d,.8))
    # Three bent sheets of steel, the chariot of the sun.
    x, d = 5.1,-15.3
    f = on_ground('Carro do Sol',x,d,-30.)
    for i,(w,h) in enumerate(((.34,.78),(.4,1.02),(.3,.66))):
        g = f.child(-.36+.36*i,.06*i,0.,-18.+18.*i)
        g.shape([(-w*.5,0.,-.05),(w*.5,0.,-.05),(w*.42,-.1,h*.6),(w*.12,-.02,h),(-w*.46,-.08,h*.7),(-w*.5,.03,-.05),(w*.5,.03,-.05),(w*.42,-.07,h*.6),(w*.12,.01,h),(-w*.46,-.05,h*.7)],
                [(0,1,2,3,4),(9,8,7,6,5),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],'Corten')
    plots.append((x,d,.7))
    x, d = -1.7,-20.3
    f = on_ground('Hidra de Lerna',x,d,12.)
    for i in range(5):
        a = .5*(i-2)
        f.line([(.1*i-.2,0.,-.05),(.16*(i-2),-.05,.32),(.3*sin(a),-.2,.5+.1*cos(a)),(.42*sin(a),-.4,.42)],.03,'Aceiro',n=5)
    plots.append((x,d,.5))


def house_of_words():
    """The walled Moorish cemetery of 1937, its horseshoe gates and a small dome over blue mosaic."""
    x, d = -15.4,-9.
    f = on_ground('Casa das Palabras',x,d,-16.,-.1)
    w, h = 1.35, .62
    for k in range(4):
        g = f.child(w*sin(k*pi/2),-w*cos(k*pi/2),0.,90.*k)
        for x0,x1 in ((-w,-.24),(.24,w)):
            g.box((x0+x1)*.5,.05,h*.5,x1-x0,.12,h,'Ocre')
        g.box(0.,.05,h+.12,.9,.18,.28,'Ocre')
        for s in (-1,1):
            g.box(s*.33,.05,h*.5+.06,.2,.2,h+.12,'Crema')
        n = 8
        arc = [(.27*sin(pi*(1.18*(i/n)-.59)),.36+.25*cos(pi*(1.18*(i/n)-.59))) for i in range(n+1)]
        for p,q in zip(arc,arc[1:]):
            g.face([(p[0],-.057,p[1]),(q[0],-.057,q[1]),(q[0]*1.3,-.057,max(q[1]+.07,.3)),(p[0]*1.3,-.057,max(p[1]+.07,.3))],'Vermello')
        for i in range(9):
            if abs(i-4) > 1:
                g.box((i/8-.5)*2.*w,.05,h+.06,.1,.12,.1,'Crema')
        lathe(f.child(w*(1 if k in (0,1) else -1),w*(1 if k in (1,2) else -1)),[(0.,.13),(h+.14,.13),(h+.2,.17),(h+.34,.02)],'Crema',8)
    f.face([(-w,-w,.03),(w,-w,.03),(w,w,.03),(-w,w,.03)],'Baldosa')
    lathe(f,[(0.,.46),(.42,.46),(.46,.52),(.52,.52)],'Ocre',8)
    lathe(f,[(.52,.44),(.66,.45),(.84,.36),(.96,.2),(1.04,.04),(1.14,.01)],'Esmalte mar',12)
    f.light('Casa das Palabras',(0.,-.9,.25),8.,.2,'ffcf90',(0.,0.,.5))
    plots.append((x,d,2.1))


cloths = ('Branco','Azul','Vermello','Amarelo','Azul claro','Verde','Rosa forte','Lila','Mariño','Laranxa','Turquesa')


def person(f, rng, h=.36):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Branco',)+cloths)
    legs, skin = rng.choice(('Mariño','Mariño','Cal','Azul','Pel')), rng.choice(('Pel','Pel','Pel clara','Pel morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Pelo claro','Cal')),.045*h,n=6)


def papaventos():
    """Families flying kites on the headland. Bow the sail and carry its tail out to sea."""
    f = Frame('Papaventos')
    rng = Random(421)
    def fly(x,d,dx,dz,k,turn,c):
        z = chan(x,d)
        # One hand on the reel, the other feeding the line.
        g = f.child(x,d,z)
        for s in (-1,1):
            g.tube((s*.054,.021*s,0.),(s*.02,0.,.159),.019,'Mariño',n=4)
            g.tube((s*.038,0.,.26),(.115+.036*s,-.054,.29+.036*s),.014,'Pel',n=4)
        g.tube((0.,0.,.141),(-.018,0.,.285),.034,c[0],.049,n=6)
        g.lump(.004,0.,.324,.031,.033,.04,'Pel',n=6,bands=2)
        g.lump(.0,0.,.347,.044,.039,.031,c[1],n=6,bands=2)
        person(g.child(-.21,.091,.01,-56.),rng,.421)
        g.line([(.151+t*(dx-.151),-.054+.174*t+.144*t*(1.-t),
                 .326+(dz-.326)*t-1.12*t*(1.-t)) for t in np.linspace(0.,1.,9).tolist()],.008,'Branco',n=3)
        sail = g.child(dx,.12,dz,turn)
        # Four pieces of ripstop on each side of the spine. The wingtips
        # curve back from the reel and the leading edge leans into the wind.
        def point(u,v):
            return k*(u+.28*v),k*(.16*abs(u)+.13*abs(v)),k*(v-.25*u)
        def cloth(a,b,hue):
            p = [point(*a),point(*b),point(.0,.0)]
            sail.face(p,hue)
            sail.face(p[::-1],hue)
        for s in (-1,1):
            cloth((0.,.49),(.43*s,.087),c[0] if s>0 else c[1])
            cloth((.43*s,.087),(.319*s,-.1),'Branco')
            cloth((.319*s,-.1),(.153*s,-.381),c[1] if s>0 else c[0])
            cloth((.153*s,-.381),(0.,-.64),c[0] if s>0 else c[1])
        tip = point(0.,-.64)
        def tail(t,v):
            return (tip[0]+k*(1.3*t+.119*sin(8*t)),tip[1]+k*.18*sin(10*t),
                    tip[2]+k*(v-.21*sin(8*t)-.34*t-.13*sin(3.7*t)))
        for j in range(16):
            a,b = j/16,(j+1)/16
            p = [tail(a,-.029),tail(b,-.029),tail(b,.029),tail(a,.029)]
            m = c[0] if j%5 else 'Branco'
            sail.face(p,m)
            sail.face(p[::-1],m)
            if j%5==2:
                for s in (-1,1):
                    p = [tail(b,0.),tail(b+.028,.113*s),tail(b-.026,.1*s)]
                    sail.face(p,c[1])
                    sail.face(p[::-1],c[1])
    fly(-2.92,-11.92,4.53,4.16,1.04,17.,('Vermello','Amarelo'))
    fly(-9.33,-9.71,4.18,2.84,.744,-12.,('Azul','Turquesa'))
    fly(2.1,-6.65,7.21,4.91,.891,8.,('Laranxa','Azul'))


def visitors(rng):
    """Walkers on every path, groups on the rose and round the Tower, and a few dogs."""
    f = Frame('Paseantes')
    def stand(x, d, lift=.02):
        if in_view(x,d,chan(x,d),0.):
            person(f.child(x,d,chan(x,d)+lift,rng.uniform(0.,360.)),rng)
    for line,w in trails:
        k = rng.randint(2,7)
        while k < len(line):
            a = rng.uniform(-.7,.7)*w
            for i in range(rng.choice((1,1,2,2,3))):
                x, d = beside(line[k],a+rng.uniform(-.14,.14))
                stand(x+.14*i,d+rng.uniform(-.1,.1))
            k += rng.randint(9,19)
    for _ in range(11):
        a, r = rng.uniform(0.,2*pi), rng.uniform(.3,2.1)
        x, d = rosa_at[0]+r*cos(a), rosa_at[1]+r*sin(a)
        person(f.child(x,d,base_at(*rosa_at)+rosa_tilt*(d-rosa_at[1])+.07,rng.uniform(0.,360.)),rng)
    for _ in range(26):
        a, r = rng.uniform(-3.,.6), rng.uniform(1.95,2.95)
        x, d = torre_at[0]+r*cos(a), torre_at[1]+r*sin(a)
        person(f.child(x,d,.055,rng.uniform(0.,360.)),rng)
    for _ in range(8):
        stand(menhires_at[0]+rng.gauss(0.,.6),menhires_at[1]+rng.gauss(0.,.6))
    for x,d,cloth in ((-.6,-13.6,'Amarelo'),(-.2,-13.4,'Azul'),(-1.3,-16.4,'Vermello'),(-3.4,-8.2,'Branco'),(-9.6,-6.2,'Turquesa')):
        # Picnics and sunbathers in the grass.
        g = on_ground('Paseantes',x,d,rng.uniform(-40.,40.))
        g.face([(-.3,-.22,.03),(.3,-.22,.03),(.3,.22,.05),(-.3,.22,.05)],cloth)
        for s in (-1,1):
            g.tube((s*.16,.02,.04),(s*.15,.06,.2),.045,rng.choice(cloths),.05,n=6)
            g.lump(s*.15,.07,.25,.032,.034,.04,'Pel',n=6,bands=2)
            g.tube((s*.16,0.,.07),(s*.17,-.2,.05),.03,'Mariño',n=4)
    for i,(line,w) in enumerate(trails[2:6]):
        p = line[len(line)//2]
        x, d = beside(p,.2)
        g = on_ground('Cans',x,d,degrees(p[2]))
        mat = ('Pelo claro','Pelo','Cal','Terra')[i]
        g.lump(0.,0.,.1,.1,.04,.045,mat,n=6,bands=3)
        g.lump(.11,0.,.15,.04,.03,.035,mat,n=5,bands=2)
        for u in (-.06,.06):
            for s in (-1,1):
                g.tube((u,s*.02,0.),(u,s*.02,.08),.011,mat,n=3)


def golf(rng):
    """Two greens of the municipal pitch and putt between the avenue and the shore."""
    turf, sand, f = Frame('Ground cover • greens'), Frame('Ground cover • búnkers'), Frame('Campo de golf')
    def patch(g, x, d, a, b, turn, mat, lift, wave=.09, n=26):
        c, s = cos(turn), sin(turn)
        rings = [[(x+q*(a*c*cos(t)-b*s*sin(t))*(1.+wave*sin(3.*t+x)),d+q*(a*s*cos(t)+b*c*sin(t))*(1.+wave*sin(3.*t+x))) for t in [2*pi*i/n for i in range(n)]] for q in (.34,.68,1.)]
        up = lambda p: (*p,chan(*p)+lift)
        g.face([up(p) for p in rings[0]],mat)
        for inner,outer in zip(rings,rings[1:]):
            for i in range(n):
                j = (i+1)%n
                g.face([up(inner[i]),up(outer[i]),up(outer[j]),up(inner[j])],mat)
    for x,d,a,b,turn,holes in ((-17.4,-1.5,1.5,.85,.25,((1.75,.55),(-1.9,-.2))),(-20.5,2.,1.35,.9,-.3,((1.7,-.6),(-.4,-1.35)))):
        patch(turf,x,d,a+.22,b+.2,turn,'Céspede',.016)
        patch(turf,x,d,a,b,turn,'Campo',.026)
        for u,v in holes:
            patch(sand,x+u,d+v,.42,.26,turn+.5,'Area fina',.022,.16,16)
        plots.append((x,d,a+.55))
        z = chan(x+.2,d)
        f.tube((x+.2,d,z),(x+.2,d,z+.66),.011,'Branco',n=4)
        f.face([(x+.2,d,z+.66),(x+.2,d,z+.52),(x+.42,d-.02,z+.59)],'Vermello')
        for u,v in ((.62,-.12),(-.35,.2),(-.6,-.1)):
            person(f.child(x+u,d+v,chan(x+u,d+v)+.026,rng.uniform(0.,360.)),rng)
        x, d = x-.95, d-.3
        f.child(x,d,chan(x,d),20.).shape([(-.05,-.04,.05),(.05,-.04,.05),(.05,.04,.05),(-.05,.04,.05),(-.03,.05,.32),(.06,.05,.32),(.06,.13,.32),(-.03,.13,.32)],
                                         [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Mariño')


def car_park(rng):
    """Where the visitors leave their cars, below the avenue, with the low granite reception building."""
    f = Frame('Aparcadoiro da Torre')
    line = curve([(-18.7,10.),(-16.,10.15),(-13.1,10.25)],.35)
    ribbon(f,line,-.86,.86,.035,'Asfalto')
    ribbon(f,line,.86,.98,.05,'Granito claro')
    ribbon(f,line,-.98,-.86,.05,'Granito claro')
    for i,p in enumerate(line[1:-1]):
        for r0,r1,side in ((-.84,-.3,-1),(.3,.84,1)):
            a, b = [beside(p,r) for r in (r0,r1)]
            c, s = .02*cos(p[2]), .02*sin(p[2])
            f.face([(a[0]-c,a[1]-s,chan(*a)+.044),(b[0]-c,b[1]-s,chan(*b)+.044),(b[0]+c,b[1]+s,chan(*b)+.044),(a[0]+c,a[1]+s,chan(*a)+.044)],'Branco')
            if rng.random() < .74 and i < len(line)-3:
                x, d = beside(p,.57*side)
                x += .175
                car(Frame('Coches de visitantes',x,d,chan(x,d)+.04,degrees(p[2])+90.*side),.54,rng.choice(paints),rng.random() < .16,False)
    x, d = -11.4,9.4
    f = Frame('Recepción de visitantes',x,d,chan(x,d)-.04,8.)
    f.box(0.,0.,.3,1.9,.8,.62,'Granito claro')
    f.box(-.1,-.04,.64,2.2,1.05,.07,'Formigón branco')
    for i in range(6):
        panel(f,-.72+.26*i,-.405,.3,.21,.42,vidros[(4,5,3,5,4,3)[i]])
    for i,tone in enumerate(('Azul claro','Branco','Amarelo')):
        f.tube((-1.5-.3*i,-.3,0.),(-1.5-.3*i,-.3,1.15),.012,'Aceiro',n=4)
        f.face([(-1.5-.3*i,-.3,1.14),(-1.5-.3*i,-.3,.96),(-1.23-.3*i,-.33,.94),(-1.23-.3*i,-.33,1.12)],tone)
    for k in range(5):
        person(f.child(rng.uniform(-1.6,1.),rng.uniform(-1.,-.65),chan(x,d-.8)-chan(x,d)+.05,rng.uniform(0.,360.)),rng)
    plots.extend(((-17.9,10.05,1.05),(-16.4,10.1,1.05),(-14.9,10.2,1.05),(-13.6,10.2,1.05),(x-.5,d,1.),(x+.5,d,1.)))


def cove(rng):
    """Steps down the slope to the little beach, a rail beside them and a few bathers."""
    line = curve([(-10.2,-9.3),(-9.5,-10.2),(-8.7,-11.),(-8.6,-11.9),(-8.3,-12.8)],.13)
    f, g = Frame('Escaleira da cala'), Frame('Varanda da cala')
    for i,p in enumerate(line):
        z = min(chan(*beside(p,r)) for r in (-.15,0.,.15))+.03
        f.child(p[0],p[1],z,degrees(p[2])).box(0.,0.,-.06,.15,.4,.16,'Granito claro')
        if i%4 == 0:
            x, d = beside(p,.2)
            g.tube((x,d,z),(x,d,z+.22),.012,'Madeira',n=4)
            if i:
                g.tube((*last[:2],last[2]+.2),(x,d,z+.2),.01,'Madeira',n=4)
            last = x, d, z
    for x,d,cloth,turn in ((-8.95,-13.3,'Amarelo',14.),(-7.75,-13.35,'Azul claro',-22.),(-8.3,-13.7,'Vermello',4.)):
        g = on_ground('Bañistas da cala',x,d,turn,.01)
        g.face([(-.17,-.3,.02),(.17,-.3,.02),(.17,.3,.035),(-.17,.3,.035)],cloth)
        if cloth != 'Vermello':
            g.tube((0.,.1,.05),(0.,-.06,.055),.05,'Pel',.045,n=6)
            g.lump(0.,.19,.06,.035,.045,.035,'Pelo',n=6,bands=2)
            for s in (-1,1):
                g.tube((s*.03,-.06,.045),(s*.035,-.27,.04),.02,'Pel',n=4)
    for x,d in ((-8.1,-12.95),(-8.65,-13.9),(-7.6,-13.95)):
        person(on_ground('Bañistas da cala',x,d,rng.uniform(0.,360.),.01),rng)


def signs():
    """Benches, bins and enamelled panels beside the paths."""
    for i,(line,w) in enumerate(trails[1:9]):
        for t in (.3,.72):
            p = line[int(t*(len(line)-1))]
            side = 1 if i%2 else -1
            x, d = beside(p,side*(w+.24))
            if not in_view(x,d,chan(x,d)):
                continue
            g = on_ground('Bancos do parque',x,d,degrees(p[2])+(90. if side < 0 else -90.)+90.)
            if t < .5:
                g.box(0.,0.,.1,.5,.14,.05,'Granito claro')
                for s in (-1,1):
                    g.box(s*.17,0.,.04,.07,.12,.1,'Granito claro')
            else:
                g.box(0.,0.,.14,.03,.03,.3,'Corten')
                g.box(0.,-.02,.3,.3,.03,.17,'Esmalte mariño')


# --- Monte Alto and the promenade ------------------------------------------------------------

built = []          # plots that the far city leaves free, as (x, d, w, l, turn)


def ribbon(f, line, r0, r1, lift, mat, ground=chan):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        quad = [beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0)]
        f.face([(x,d,ground(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def galleries(f, x, z, w, h, floors, rng, out=.12):
    """White glazed balconies stacked over several floors, the sign of the city."""
    f.box(x,-out*.5,z+h*floors*.5,w,out,h*floors,'Branco')
    n = max(4,round(w/.115))
    for j in range(floors):
        y = z+h*(j+.5)
        for i in range(n):
            u = x+w*((i+.5)/n-.5)
            panel(f,u,-out-.004,y+.12*h,w/n*.74,h*.5,'Cristal das Galerías' if rng.random() < .72 else vidro(rng,True))
            panel(f,u,-out-.004,y-.32*h,w/n*.7,h*.2,'Cal')
        for s in (-1,1):
            panel(f.child(x+s*w*.5,-out*.5,0.,90.*s),0.,-.004,y+.12*h,out*.7,h*.5,'Cristal das Galerías')
    f.box(x,-out*.5,z+h*floors+.02,w+.05,out+.05,.04,'Branco')


def block(f, w, l, floors, kind, rng, s=.32, side=1, near=True):
    """A town house. Front at -d; side +1 shows the right-hand party wall, -1 the left."""
    base = .42*s/.32
    top = base+s*floors
    tone, trim = {'galerías':(rng.choice(('Cal','Crema','Estuco')),'Branco'),'granito':('Granito claro','Granito gris'),'terrazas':(rng.choice(('Estuco','Cal','Gris')),'Estuco'),
                  'ladrillo':('Ladrillo','Cal'),'cor':(rng.choice(('Ocre','Rosa','Celeste','Terra','Crema')),'Estuco'),'pardo':('Pardo','Cal')}[kind]
    f.box(0.,l*.5,top*.5-.2,w,l,top+.4,tone)
    n = max(2,round(w/.42))
    if near:
        for i in range(n):
            x = w*((i+.5)/n-.5)
            panel(f,x,-.008,base*.46,w/n*.78,base*.76,vidros[rng.choice((0,3,3,4))] if i%3 else 'Porta')
            if rng.random() < .5:
                f.shape([(x-w/n*.42,0.,base*.95),(x+w/n*.42,0.,base*.95),(x+w/n*.42,-.2,base*.76),(x-w/n*.42,-.2,base*.76)],[(0,3,2,1)],rng.choice(('Vermello','Azul','Verde','Branco','Laranxa')))
    f.box(0.,-.015,base,w+.02,.06,.035,trim)
    bays = max(2,round(w/(.34 if near else .3)))
    if kind == 'galerías':
        galleries(f,0.,base+.02,w*.96,s,floors,rng,.12*s/.32)
    else:
        for j in range(floors):
            z = base+s*j
            strip = kind == 'terrazas' or kind in ('ladrillo','pardo') and j%2
            if strip:
                f.box(0.,-.08*s/.32,z+.02,w*.94,.17*s/.32,.03,trim)
                f.box(0.,-.155*s/.32,z+.09*s/.32,w*.94,.014,.12*s/.32,'Varanda de vidro' if kind == 'terrazas' else trim)
            for i in range(bays):
                x = w*((i+.5)/bays-.5)
                if strip:
                    panel(f,x,-.007,z+.16*s/.32,w/bays*.72,.24*s/.32,vidro(rng))
                else:
                    panel(f,x,-.005,z+.165*s/.32,.17*s/.32,.25*s/.32,trim)
                    panel(f,x,-.01,z+.165*s/.32,.125*s/.32,.21*s/.32,vidro(rng))
                    if near and kind in ('granito','cor') and (i+j)%2:
                        f.box(x,-.05,z+.035,.2,.1,.02,'Ferro')
                        f.box(x,-.095,z+.1,.2,.01,.012,'Ferro')
    g = f.child(side*w*.5,l*.5,0.,90.*side)
    for j in range(floors):
        for x in (-.28*l,.05*l,.33*l):
            if rng.random() < .78:
                panel(g,x,-.006,base+s*j+.165*s/.32,.12*s/.32,.19*s/.32,vidro(rng))
    # Roofs: tiles with a dormer, or a terrace with its parapet, lift house and aerial.
    if kind in ('granito','cor') or kind == 'galerías' and rng.random() < .6:
        o, mat = .07, rng.choice(('Tella','Tella vella'))
        h, r = .32*min(w,l), min(w,l)*.5
        a, b = (w*.5+o,l*.5+o)
        ridge = [(-(w*.5-r)-.01,l*.5,top+h),((w*.5-r)+.01,l*.5,top+h)] if w >= l else [(0.,l*.5-(l*.5-r)-.01,top+h),(0.,l*.5+(l*.5-r)+.01,top+h)]
        c = [(-a,l*.5-b,top),(a,l*.5-b,top),(a,l*.5+b,top),(-a,l*.5+b,top)]
        if w >= l:
            f.shape(c+ridge,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)
        else:
            f.shape(c+ridge,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],mat)
        f.box(0.,l*.5,top-.02,w+.1,l+.1,.05,trim)
        f.box(rng.uniform(-.25,.25)*w,l*.62,top+h*.8,.13,.13,.34*h+.2,'Ladrillo')
        return top+h
    for x,d,a,b in ((0.,.02,w,.04),(0.,l-.02,w,.04),(-w*.5+.02,l*.5,.04,l-.08),(w*.5-.02,l*.5,.04,l-.08)):
        f.box(x,d,top+.1,a,b,.12,trim)
    f.box(0.,l*.5,top+.055,w-.08,l-.08,.012,'Azotea')
    f.box(0.,l*.58,top+.19,w*.74,l*.5,.3,tone)
    f.box(rng.uniform(-.2,.2)*w,l*.64,top+.44,.28,.26,.24,trim)
    if near:
        x = rng.uniform(-.3,.3)*w
        f.tube((x,l*.5,top+.3),(x,l*.5,top+.8),.008,'Ferro',n=3)
        for k in range(3):
            f.tube((x-.09,l*.5,top+.62+.06*k),(x+.09,l*.5,top+.62+.06*k),.005,'Ferro',n=3)
    return top+.5


avenida = curve([(-31.,11.2),(-23.,12.1),(-15.,12.7),(-7.,13.),(-1.,13.),(2.,12.9),(3.6,12.6)],.3)


def monte_alto():
    """The first row of houses across the avenue from the park."""
    looks = ('cor','galerías','terrazas','granito','galerías','ladrillo','galerías','terrazas','cor','galerías','granito','galerías')
    r = Random(28)
    x = -21.6
    k = 0
    while x < -2.9:
        w = r.choice((1.15,1.3,1.45,1.6))
        i = min(range(len(avenida)),key=lambda i: abs(avenida[i][0]-x-w*.5))
        p = avenida[i]
        a, b = beside(p,-1.35)
        if fondo(a,b+.8) > .9:
            f = Frame('Monte Alto • fachadas',a,b,chan(a,b)-.03,degrees(p[2]))
            l = 1.5
            kind = looks[k%len(looks)]
            block(f,w,l,{'cor':3,'granito':4,'galerías':r.choice((4,5)),'terrazas':6,'ladrillo':5}[kind],kind,Random(31*k+7),side=1 if a < 0 else -1)
            built.append((*world(f,0.,l*.5),w+.2,l+.5,p[2]))
            k += 1
        x += w+(.03 if k%4 else .75)


paints = ('Branco','Branco','Zinc','Zinc','Vermello','Azul','Mariño','Gris','Amarelo','Celeste')


def car(f, l, paint, van=False, lit=True):
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Cristal')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lámpada' if lit else 'Aceiro')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Sinal vermello' if lit else 'Vermello')


def bus(f, l):
    f.box(0.,0.,.19*l,l,.24*l,.24*l,'Vermello')
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,vidros[4])
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,'Branco')
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'Branco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Goma',n=8)


def farola(f, h=1.15, watts=0.):
    """The red lamps of the Paseo Marítimo: a square mast with enamel plates and a prism of light."""
    f.box(0.,0.,.05,.1,.1,.1,'Granito gris')
    f.box(0.,0.,h*.5,.042,.042,h,'Vermello')
    f.box(0.,0.,h*.3,.064,.064,h*.26,'Esmalte branco')
    f.box(0.,0.,h*.3,.068,.068,h*.05,'Esmalte mar')
    f.shape([(u*.03,v*.03,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(u*.052,v*.052,h+.15*h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Farol')
    f.box(0.,0.,h*1.16,.13,.13,.03,'Vermello')
    if watts:
        f.light('Farola do paseo',(0.,-.02,h+.05),watts,.12,'ffc887')


def tree(f, name, family, h, r, rng, count=6, flat=.72):
    """A broadleaf crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Casca',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


# The promenade keeps a step behind the cliffs and climbs down to the back of the beaches.
_shore = [p for p in curve(atlantico,.5) if 14. < p[1] < 41. and p[0] < (4.2 if p[1] < 20. else 2.5)]
paseo = curve([(4.35,10.9),(4.,12.3)]+[beside(p,-(.85+2.75*float(ease(1.4*areal(*p[:2]))))) for p in _shore[::3]],.25)


def promenade(rng):
    """The Paseo Marítimo: paving, the red cycle lane, a white railing and the red lamps."""
    f = Frame('Paseo Marítimo')
    ribbon(f,paseo,-.62,.32,.035,'Baldosa')
    ribbon(f,paseo,-.55,-.24,.045,'Carril bici')
    f = Frame('Muro do paseo')
    for p,q in zip(paseo,paseo[1:]):
        (a,b), (c,e) = beside(p,.33), beside(q,.33)
        (u,v), (w,y) = beside(p,.4), beside(q,.4)
        z0, z1 = chan(*beside(p,.1))+.05, chan(*beside(q,.1))+.05
        f.face([(u,v,z0-.75),(w,y,z1-.75),(w,y,z1),(u,v,z0)][::-1],'Muro do paseo')
        f.face([(a,b,z0),(u,v,z0),(w,y,z1),(c,e,z1)],'Granito claro')
    f = Frame('Varanda do paseo')
    last = None
    for i in range(0,len(paseo),2):
        x, d = beside(paseo[i],.34)
        z = chan(*beside(paseo[i],.1))+.05
        f.box(x,d,z+.09,.025,.025,.2,'Branco')
        if last:
            for h in (.11,.18):
                f.tube((*last[:2],last[2]+h),(x,d,z+h),.009,'Branco',n=4)
        last = x, d, z
    f = Frame('Farolas do paseo')
    for n,i in enumerate(range(3,len(paseo),12)):
        p = paseo[i]
        k = 1.-.4*float(ease((p[1]-14.)/26.))
        farola(f.child(*beside(p,.2),chan(*p[:2])+.04,degrees(p[2])),1.15*k,9.*k*k)
    folk = Frame('Paseantes do paseo')
    for _ in range(95):
        p = rng.choice(paseo)
        x, d = beside(p,rng.uniform(-.5,.2))
        person(folk.child(x,d,chan(x,d)+.045,rng.uniform(0.,360.)),rng,.36*(1.-.42*float(ease((p[1]-12.)/26.))))


def avenue(rng):
    """Avenida de Navarra between the park and the houses: traffic, plane trees and lamps."""
    f = Frame('Avenida de Navarra')
    ribbon(f,avenida,-.45,.5,.02,'Asfalto')
    ribbon(f,avenida,-1.35,-.45,.045,'Baldosa gris')
    ribbon(f,avenida,.5,.95,.045,'Baldosa')
    for i in range(0,len(avenida)-3,5):
        ribbon(f,avenida[i:i+3],.0,.04,.028,'Branco')
    cars = Frame('Tráfico')
    i = 4
    while i < len(avenida)-4:
        p, way = avenida[i], rng.random() < .5
        x, d = beside(p,.27 if way else -.2)
        if in_view(x,d,-2.6):
            g = cars.child(x,d,chan(x,d)+.025,degrees(p[2])+(0. if way else 180.))
            bus(g,1.35) if rng.random() < .1 else car(g,rng.uniform(.62,.72),rng.choice(paints),rng.random() < .16)
        i += rng.randint(3,9)
    for n,i in enumerate(range(6,len(avenida)-4,7)):
        p = avenida[i]
        x, d = beside(p,.78)
        if not in_view(x,d,-2.):
            continue
        if n%3 == 1:
            g = on_ground('Farolas da avenida',x,d,degrees(p[2]))
            lathe(g,[(0.,.04),(.1,.03),(.95,.014)],'Ferro',6)
            g.lump(0.,0.,1.,.055,.055,.07,'Farol',n=7)
            g.light('Farola da avenida',(0.,-.02,.86),8.,.12,'ffc07a')
        else:
            tree(on_ground('Árbores da avenida • troncos',x,d),'Crown clusters • avenida','Prádano',rng.uniform(.82,1.02),rng.uniform(.44,.54),rng,9,.9)


def strollers(rng):
    """People on the pavements of the avenue and on the sand of As Lapas."""
    f = Frame('Paseantes da avenida')
    for _ in range(70):
        p = rng.choice(avenida)
        x, d = beside(p,rng.choice((rng.uniform(-1.2,-.6),rng.uniform(-1.2,-.6),rng.uniform(.6,.85))))
        if in_view(x,d,-2.6,0.):
            person(f.child(x,d,chan(x,d)+.05,rng.uniform(0.,360.)),rng,.34)
    f = Frame('Bañistas das Lapas')
    for i in range(9):
        a, r = rng.uniform(0.,2*pi), rng.uniform(.1,.75)
        x, d = 2.35+r*cos(a), 6.05+.8*r*sin(a)
        if fondo(x,d) < .12:
            continue
        g = f.child(x,d,chan(x,d)+.01,rng.uniform(0.,360.))
        if i%3:
            person(g,rng,.33)
        else:
            g.face([(-.14,-.24,.015),(.14,-.24,.015),(.14,.24,.03),(-.14,.24,.03)],rng.choice(cloths))


def aquarium():
    """Aquarium Finisterrae on its rocks: stepped concrete halls, a glazed corner and the round pools of the seals."""
    x, d = 5.9, 10.5
    z = chan(x,d)
    f = Frame('Aquarium Finisterrae',x,d,z,24.)
    f.box(0.,0.,.02,3.,1.7,.5,'Granito gris')
    f.box(-.45,.2,.6,1.7,1.05,.75,'Formigón branco')
    f.box(.62,.1,.46,.9,1.2,.5,'Formigón')
    f.prism([(-1.34,.95),(.44,.95),(.44,1.06),(-1.34,1.36)],-.38,1.17,'Formigón')
    for i in range(6):
        panel(f,-1.16+.28*i,-.33,.62,.22,.44,vidros[(3,4,2,3,5,4)[i]])
        f.box(-1.02+.28*i,-.36,.62,.03,.06,.5,'Formigón')
    f.box(-.45,-.36,.9,1.74,.1,.05,'Azul')
    panel(f,.62,-.505,.5,.74,.26,vidros[5])
    f.box(.62,.1,.73,.96,1.26,.05,'Formigón branco')
    for u,v in ((.36,-.1),(.84,.34)):
        f.box(u,v,.8,.26,.26,.1,'Varanda de vidro')
    for i in range(12):
        f.box(-1.42+.26*i,-.84,.33,.016,.016,.14,'Branco')
    f.box(0.,-.84,.4,3.,.02,.02,'Branco')
    for i in range(5):
        panel(f,-1.1+.42*i,-.856,.02,.26,.2,vidros[(4,2,5,3,4)[i]])
    g = f.child(1.5,0.,0.,90.)
    for i in range(4):
        panel(g,-.55+.36*i,-.006,.04,.22,.24,vidros[(4,5,3,4)[i]])
    for u,v,r in ((1.45,-.75,.34),(.7,-1.05,.26)):
        g = f.child(u,v,-.62)
        lathe(g,[(0.,r+.07),(.5,r+.07),(.5,r)],'Formigón',16,lid=False)
        lathe(g,[(.44,r),(.445,r)],'Turquesa',16)
    f.light('Aquarium',(-.4,-1.,.5),8.,.2,'ffd9a6',(-.4,0.,.6))
    built.append((x,d,3.4,2.2,radians(24.)))


def domus(rng):
    """Isozaki and Portela's Domus: a sail of green slate that swells towards the bay, on a granite podium with broad steps."""
    x, d = .3, 15.35
    f = Frame('Domus',x,d,chan(x,d)-.05,40.)
    n, m, w, h = 34, 11, 3.7, 1.28
    def at(i, j):
        u, v = i/n*2.-1., j/m
        return u*w*.5, -.62*(1.-u*u)*(1.-.3*v*v)-.1*sin(pi*v)+.14*v*v, .16+h*v*(1.-.13*u*u)
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],'Lousa verde %d'%rng.choice((0,0,1,1,2)))
    rim = [at(i,m) for i in range(n+1)]
    f.shape(rim+[(p[0]*.96,max(.3,p[1]+.34),p[2]-.06) for p in rim],[(i,i+1,n+2+i,n+1+i) for i in range(n)],'Zinc')
    f.box(0.,.72,.52,w*.95,.84,1.1,'Granito claro')
    for i in range(5):
        f.prism([(-1.55+.64*i,1.07),(-1.05+.64*i,1.07),(-1.05+.64*i,1.25)],.42,.62,'Zinc')
    for i in range(6):
        for s in (-1,1):
            panel(f.child(s*w*.476,.72,0.,90.*s),-.32+.128*i,-.004,.55,.075,.62,vidros[(3,4,1)[i%3]])
    f.box(0.,.2,-.05,w+.5,2.,.42,'Granito gris')
    for i in range(9):
        f.box(.1,-.86-.1*i,.1-.075*i,2.5+.09*i,.12,.16,'Granito claro')
    # Botero's Roman soldier guards the terrace.
    g = f.child(-1.62,-.62,.16)
    g.box(0.,0.,.05,.17,.17,.1,'Granito claro')
    for s in (-1,1):
        g.tube((s*.03,0.,.1),(s*.035,0.,.22),.03,'Bronce',.036,n=6)
        g.lump(s*.085,-.01,.31,.025,.03,.06,'Bronce',n=6,bands=3)
    g.lump(0.,0.,.3,.075,.06,.095,'Bronce',n=8,bands=4)
    g.lump(0.,-.005,.42,.036,.036,.04,'Bronce',n=7,bands=3)
    f.light('Domus',(.5,-2.5,.3),20.,.3,'ffe0b4',(0.,-.3,.8))
    built.append((*world(f,0.,.3),w+.4,2.4,radians(40.)))


# --- The bay, San Pedro and the harbour ------------------------------------------------------

def seafront(rng):
    """The flats behind Orzán beach."""
    looks = ('terrazas','galerías','pardo','ladrillo','galerías','terrazas','cor','galerías')
    r, k = Random(61), 0
    line = [p for p in paseo if 30.5 < p[1] < 43. and p[0] < .4]
    i = 0
    while i < len(line):
        w = r.choice((1.05,1.2,1.35))
        p = line[min(len(line)-1,i+int(w*2.))]
        a, b = beside(p,-1.1)
        f = Frame('Orzán • fachadas',a,b,chan(a,b)-.05,degrees(p[2]))
        kind = looks[k%len(looks)]
        block(f,w,1.05,{'cor':6,'galerías':8}.get(kind,r.choice((8,9,10))),kind,Random(17*k+5),s=.165,side=-1,near=False)
        built.append((*world(f,0.,.5),w+.25,1.5,p[2]))
        i += int((w+.05)/.25)+1
        k += 1


def dock_front(rng):
    """Tall flats along the Linares Rivas side of the port, with the trees of the gardens before them."""
    looks = ('terrazas','galerías','ladrillo','terrazas','galerías','cor','terrazas','pardo','galerías')
    r = Random(83)
    line = curve([(-33.,50.6),(-25.,49.3),(-19.,48.3),(-14.,47.3),(-8.9,46.2)],.25)
    i, k = 0, 0
    while i < len(line)-3:
        w = r.choice((.95,1.05,1.2,1.35))
        p = line[min(len(line)-1,i+int(w*2.))]
        if in_view(*p[:2],-4.) and not -11.2 < p[0]+.5*w < -9.3:
            f = Frame('Linares Rivas • fachadas',p[0],p[1],chan(*p[:2])-.04,degrees(p[2]))
            kind = looks[k%len(looks)]
            block(f,w,.9,{'cor':5,'galerías':6}.get(kind,r.choice((7,8,9))),kind,Random(23*k+11),s=.15,side=1,near=False)
            built.append((*world(f,0.,.45),w+.2,1.3,p[2]))
        i += int((w+.05)/.25)+1+(2 if k%4 == 3 else 0)
        k += 1
    f = Frame('Avenida do Porto')
    ribbon(f,line,.78,1.42,.03,'Asfalto')
    ribbon(f,line,.12,.74,.03,'Céspede')
    for i in range(6,len(line)-4,9):
        p = line[i+rng.randint(0,4)]
        x, d = beside(p,rng.choice((.95,1.24)))
        if in_view(x,d,-4.):
            car(Frame('Tráfico do porto',x,d,chan(x,d)+.035,degrees(p[2])),.36,rng.choice(paints),rng.random() < .3)
    for n,p in enumerate(line[::2]):
        x, d = beside(p,.3+.24*(n%2))
        if in_view(x,d,-4.):
            family = 'Palma' if n%5 == 2 else 'Prádano'
            tree(on_ground('Xardíns de Méndez Núñez • troncos',x,d),'Crown clusters • Méndez Núñez',family,r.uniform(.42,.54),r.uniform(.25,.33),rng,5,.9)


def marina(rng):
    """Yachts along the pontoons between San Antón and the old town."""
    f = Frame('Porto deportivo')
    for a,b in (((-17.6,30.6),(-14.2,34.9)),((-16.4,29.5),(-13.1,33.8))):
        n = hypot(b[0]-a[0],b[1]-a[1])
        turn = atan2(b[1]-a[1],b[0]-a[0])
        f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,sea+.07,degrees(turn)).box(0.,0.,0.,n,.13,.08,'Madeira')
        for i in range(int(n/.34)):
            for s in (-1,1):
                if rng.random() < .16:
                    continue
                t = (i+.5)*.34/n
                l = rng.uniform(.5,.68)
                g = f.child(a[0]+t*(b[0]-a[0])+s*sin(turn)*(.1+l*.5),a[1]+t*(b[1]-a[1])-s*cos(turn)*(.1+l*.5),sea+.02,degrees(turn)-90.*s)
                hull(g,l,.3*l,rng.choice(('Branco','Branco','Branco','Mariño')),rng.choice(('Azul','Vermello','Mariño','Verde')),.8,True)
                g.box(.02*l,0.,.17*l,.4*l,.17*l,.07*l,'Branco')
                if rng.random() < .8:
                    g.tube((.1*l,0.,.1*l),(.1*l,0.,l*rng.uniform(1.15,1.4)),.01*l,'Aceiro',n=3)
                    g.tube((.1*l,0.,.27*l),(-.36*l,0.,.27*l),.02*l,rng.choice(('Azul','Mariño','Branco')),n=4)


def palexco():
    """The congress centre on the liner quay: glass halls under a sharply folded white roof."""
    f = Frame('Palexco',-11.9,44.45,sea+.4,14.)
    f.box(0.,0.,.24,2.3,.9,.48,'Cristal')
    for i in range(9):
        f.box(-1.1+.275*i,-.46,.24,.03,.03,.48,'Branco')
    edge = [(-1.35,.5),(-.95,.78),(-.5,.44),(-.1,.92),(.35,.5),(.75,.8),(1.3,.42)]
    for (x0,z0),(x1,z1) in zip(edge,edge[1:]):
        k = .72 if z1 > z0 else 1.
        f.shape([(x0,-.62,z0),(x1,-.62,z1),(x1,.6,z1*.86),(x0,.6,z0*.86)],[(0,1,2,3)],'Formigón branco')
        f.face([(x0,-.62,min(z0,.44)),(x1,-.62,min(z1,.44)),(x1,-.62,z1),(x0,-.62,z0)],'Estuco' if k == 1. else 'Formigón branco')


def riazor(rng):
    """Umbrellas and bathers on the sand, the Marathon tower beside the stadium and the crystal obelisk of the millennium."""
    f, folk = Frame('Praia de Riazor'), Frame('Bañistas')
    line = [p for p in curve(atlantico,.2) if 32.5 < p[1] < 41. and p[0] < 4.2]
    for k in range(120):
        p = rng.choice(line)
        r = rng.uniform(.5,2.9)
        x, d = beside(p,-r)
        z = sea+.05+.17*r
        if k%3 == 0:
            cloth = rng.choice(cloths)
            h = .27
            f.tube((x,d,z),(x+.02,d,z+h),.008,'Branco',n=3)
            for i in range(6):
                a, b = pi*i/3, pi*(i+1)/3
                f.face([(x+.17*cos(a),d+.17*sin(a),z+h-.05),(x+.17*cos(b),d+.17*sin(b),z+h-.05),(x,d,z+h+.02)],cloth if i%2 else 'Branco')
        else:
            tone, skin = rng.choice(cloths), rng.choice(('Pel','Pel clara','Pel morena'))
            folk.tube((x,d,z),(x,d,z+.09),.018,skin,.024,n=4)
            folk.tube((x,d,z+.09),(x,d,z+.17),.026,tone,.028,n=5)
            folk.lump(x,d,z+.2,.02,.02,.024,skin,n=5,bands=2)
    for k in range(26):
        p = rng.choice(line[6:])
        x, d = beside(p,rng.uniform(.5,3.6))
        g = folk.child(x,d,sea+.03,rng.uniform(0.,360.))
        board = rng.choice(('Branco','Amarelo','Laranxa','Turquesa'))
        g.box(0.,0.,.02,.3,.08,.025,board)
        g.tube((-.04,0.,.03),(.05,0.,.16 if k%3 else .07),.026,'Mariño',n=5)
        g.lump(.06,0.,.19 if k%3 else .09,.022,.022,.026,'Pel',n=5,bands=2)
    x, d = 3.25,44.4
    f = Frame('Torre de Maratón',x,d,chan(x,d)-.05,18.)
    for j,(w,h) in enumerate(((.36,.3),(.33,.3),(.3,.3),(.27,.26))):
        z = .31*j
        for u in (-1,1):
            for v in (-1,1):
                f.box(u*w*.42,v*w*.42,z+h*.5,.07,.07,h,'Cal')
        f.box(0.,0.,z+h,w+.05,w+.05,.05,'Estuco')
    f.tube((0.,0.,1.2),(0.,0.,1.75),.012,'Branco',n=4)
    x, d = 4.35,42.1
    f = Frame('Obelisco Millennium',x,d,chan(x,d),20.)
    lathe(f,[(-.1,.34),(.08,.34),(.08,.24),(.14,.24)],'Granito claro',12)
    lathe(f,[(.14,.15),(1.95,.075),(2.12,.008)],'Obelisco',4,pi/4)
    for z in (.5,.9,1.3,1.7):
        r = .15-.075*(z-.14)/1.81+.006
        lathe(f,[(z,r),(z+.025,r)],'Aceiro',4,pi/4,lid=False)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        f.tube((u*.108,v*.108,.14),(u*.054,v*.054,1.95),.011,'Aceiro',n=4)
    f.light('Obelisco',(-.3,-.7,.2),6.,.15,'cfe8ff',(0.,0.,1.2))


def monte_san_pedro(rng):
    """The old battery on its headland: the glass ball that climbs the cliff, the dome, the guns, lawns and a maze."""
    f = Frame('Ascensor de San Pedro')
    lo, hi = (6.7,42.3), (6.1,44.9)
    way = [(lo[0]+t*(hi[0]-lo[0]),lo[1]+t*(hi[1]-lo[1])) for t in [i/16 for i in range(17)]]
    level = [chan(*p)+.12 for p in way]
    level = [max(level[i],.25*level[max(0,i-1)]+.5*level[i]+.25*level[min(16,i+1)]) for i in range(17)]
    for s in (-1,1):
        f.line([(x+s*.11,d,z) for (x,d),z in zip(way,level)],.024,'Branco',n=5)
    for (x,d),z in zip(way[1::2],level[1::2]):
        f.box(x,d,z-.03,.32,.05,.03,'Aceiro')
        f.tube((x,d,z-.03),(x,d,chan(x,d)-.05),.022,'Formigón',n=4)
    r, (x,d), z = .27, way[8], level[8]+.3
    f.lump(x,d-.02,z,r,r,r,'Obelisco',n=14,bands=8)
    for i in range(3):
        t = i*pi/3
        f.line([(x+1.02*r*cos(q)*cos(t),d-.02+1.02*r*cos(q)*sin(t),z+1.02*r*sin(q)) for q in [2*pi*j/14 for j in range(15)]],.009,'Aceiro',n=3)
    f.box(x,d-.02,z-.02,2.05*r,2.05*r,.03,'Aceiro')
    for (u,v),w in ((lo,.5),(hi,.6)):
        f.box(u,v+.2*(1 if v > 43. else -1),chan(u,v)+.1,w,.3,.28,'Formigón branco')
    g = on_ground('Cúpula Atlántica',5.3,47.4)
    lathe(g,[(-.2,.62),(.12,.62),(.12,.56),(.2,.56)],'Formigón branco',18)
    lathe(g,[(.2,.55),(.36,.52),(.52,.42),(.62,.28),(.68,.1),(.69,.01)],'Obelisco',16)
    for i in range(8):
        t = pi*i/8
        g.line([(q*cos(t),q*sin(t),h) for q,h in ((-.56,.2),(-.53,.36),(-.43,.52),(-.28,.63),(0.,.7),(.28,.63),(.43,.52),(.53,.36),(.56,.2))],.008,'Aceiro',n=3)
    for x,d,turn in ((7.5,45.7,12.),(8.05,47.6,22.)):
        g = on_ground('Batería de San Pedro',x,d,turn)
        lathe(g,[(-.2,.36),(.05,.36),(.05,.3)],'Formigón',14)
        g.box(-.05,0.,.17,.5,.36,.26,'Lousa')
        g.prism([(.2,.04),(.34,.04),(.2,.3)],-.18,.36,'Lousa')
        g.tube((.2,0.,.2),(1.02,0.,.3),.035,'Lousa',.026,n=7)
    path = lambda points,w: ribbon(Frame('Sendas de San Pedro'),curve(points,.22),-w*.5,w*.5,.03,'Senda')
    path([(3.4,44.2),(4.6,44.6),(6.2,45.2),(7.6,46.4),(8.1,48.2),(7.,49.4),(5.6,49.6),(4.4,48.4),(4.4,46.4),(4.9,44.9)],.2)
    path([(6.4,45.4),(6.3,47.2),(5.6,49.4)],.16)
    g = Frame('Clipped hedges • labirinto')
    for r in (.2,.36,.52):
        for i in range(16):
            if (i+round(9*r))%8:
                t, q = 2*pi*i/16, 2*pi*(i+1)/16
                x, d = 6.95+r*cos((t+q)/2), 48.1+r*sin((t+q)/2)
                g.child(x,d,chan(x,d),degrees((t+q)/2)+90.).box(0.,0.,.05,2*r*sin(pi/16)+.02,.05,.12,'Prádano 2')
    for x,d in ((4.3,45.6),(4.7,49.),(5.9,46.),(3.9,47.2),(6.,49.2),(3.7,45.2)):
        tree(on_ground('Árbores de San Pedro • troncos',x,d),'Crown clusters • San Pedro','Piñeiro',rng.uniform(.46,.62),rng.uniform(.26,.34),rng,6,.85)
    bush = Frame('Crown clusters • toxos de San Pedro')
    n = 0
    while n < 17:
        a, b = rng.uniform(3.6,8.8),rng.uniform(41.6,50.4)
        if fondo(a,b) < .6:
            continue
        n += 1
        wide = rng.uniform(.16,.42)
        for _ in range(rng.randint(3,8)):
            x, d = a+rng.gauss(0.,wide), b+rng.gauss(0.,.7*wide)
            if fondo(x,d) < .4 or hypot(x-5.3,d-47.4) < .9 or hypot(x-6.95,d-48.1) < .8:
                continue
            s = rng.uniform(.07,.17)
            first = len(bush.parts.faces)
            g = bush.child(x,d,chan(x,d)+.12*s)
            g.spray(0.,0.,0.,1.35*s,1.35*s,.72*s,'Toxo %d'%rng.choice((1,2,2,3,3,4,5)),rng,n=5)
            g.finish_crown(first)
    folk = Frame('Paseantes de San Pedro')
    for _ in range(16):
        x, d = rng.uniform(4.2,8.),rng.uniform(44.8,49.2)
        person(folk.child(x,d,chan(x,d)+.02,rng.uniform(0.,360.)),rng,.2)
    f.light('San Pedro',(5.3,46.2,chan(5.3,46.2)+.3),7.,.2,'ffe2b8',(5.3,47.2,chan(5.3,47.2)+.4))


def control_tower(f, h):
    """The port's control tower on the breakwater: two white slabs, a glazed cabin between them and a glass foot."""
    f.box(0.,0.,.12,1.1,.8,.5,'Cristal')
    f.box(0.,0.,.4,1.2,.9,.06,'Formigón branco')
    for s,top in ((-1,h),(1,h*.93)):
        f.box(s*.17,0.,top*.5,.1,.3,top,'Formigón branco')
    f.box(0.,.02,h*.4,.24,.14,h*.8,'Cristal')
    for i in range(1,12):
        f.box(0.,0.,h*.07*i,.25,.2,.03,'Aceiro')
    f.box(0.,0.,h*.8,.62,.5,.22,'Cristal')
    for z in (.755,.848):
        f.box(0.,0.,h*z,.7,.58,.05,'Formigón branco')
    for i in range(6):
        panel(f,-.24+.096*i,-.254,h*.8,.07,.16,vidros[(5,3,5,4,5,3)[i]])
    f.tube((-.17,0.,h),(-.17,0.,h*1.14),.014,'Aceiro',n=4)
    f.lump(-.17,0.,h*1.15,.035,.035,.035,'Sinal vermello',n=6,bands=3)


def quay_wall(f, loop, top, mat='Peirao', paving='Formigón', low=sea-.4):
    prism(f,loop,low,top,mat,paving)


def harbour(rng):
    """San Antón on its rock, the breakwater with the control tower, the cruise quay, containers and cranes."""
    top = sea+.4
    f = Frame('Dique Barrié de la Maza')
    mole = curve([(-19.4,33.6),(-16.4,37.6),(-12.8,40.6),(-9.4,41.5)],.6)
    for p,q in zip(mole,mole[1:]):
        for r0,r1,low,z in ((-.4,.42,sea-.4,top),(.3,.41,top-.02,top+.3)):
            quay_wall(f,[beside(p,r1),beside(q,r1),beside(q,r0),beside(p,r0)],z,low=low)
    control_tower(Frame('Torre de control',-9.75,41.45,top,24.),3.5)
    f.tube((-9.1,41.6,top),(-9.1,41.6,top+.55),.06,'Verde',n=7)
    f.lump(-9.1,41.6,top+.62,.055,.055,.055,'Sinal verde',n=6,bands=3)
    f.light('Torre de control',(-10.,40.7,top+.3),10.,.2,'ffe6c4',(-9.75,41.4,top+2.6))
    # Castelo de San Antón, once an island.
    x, d = -20.2,32.6
    f = Frame('Castelo de San Antón',x,d,sea,18.)
    for i in range(16):
        a = 2*pi*i/16
        f.lump(1.55*cos(a),1.25*sin(a),.02,.42,.38,.3,rng.choice(('Rocha','Rocha mollada','Rocha clara')),rng,n=6)
    loop = [(-1.35,-.5),(-.9,-1.05),(.7,-1.1),(1.4,-.55),(1.45,.6),(.6,1.05),(-1.,1.),(-1.4,.4)]
    prism(f,loop,-.3,.95,'Granito do recinto','Céspede')
    prism(f,[(.86*a,.86*b) for a,b in loop],.9,1.12,'Granito do recinto','Baldosa')
    f.box(.1,.15,1.42,1.1,.7,.62,'Cal')
    f.shape([(-.5,-.25,1.73),(.7,-.25,1.73),(.7,.55,1.73),(-.5,.55,1.73),(-.3,.15,1.95),(.5,.15,1.95)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Tella')
    lathe(f.child(-.85,-.55,1.05),[(0.,.17),(.4,.17),(.42,.2),(.62,.02)],'Granito claro',8)
    f.light('San Antón',(-.2,-1.9,.3),12.,.25,'ffcf94',(0.,-.6,.8))
    # Quays along the far shore.
    f = Frame('Peiraos')
    for loop in ([(-30.,46.4),(-19.4,45.),(-19.,46.6),(-30.,48.4)],[(-17.8,44.),(-12.6,43.2),(-10.4,42.9),(-9.6,44.6),(-17.6,46.6)]):
        quay_wall(f,loop,top)
    for i in range(64):
        u, v = -29.6+.31*(i%32),46.95+.3*(i//32)
        n = rng.choice((0,1,2,2,3))
        for j in range(n):
            f.box(u,v,top+.07+.125*j,.28,.13,.115,rng.choice(('Vermello','Azul','Laranxa','Verde','Branco','Terra','Mariño')))
    for i,(x,d,h,kind,tone) in enumerate(((-27.,46.3,2.2,'harbour','4f86a8'),(-24.6,46.,2.3,'harbour','c9402f'),(-22.2,45.7,2.1,'harbour','4f86a8'),(-16.4,44.,1.9,'harbour','d9893a'),(-14.6,43.75,1.7,'slewing','c9402f'))):
        bd.put(bd.crane(h,kind,tone=tone,raised=i%2 == 0),f'Porto • grúa {i}',x,d,top,-.12+.05*i,haze=.2)
    sheds = Frame('Naves do porto')
    x = -31.2
    while x < -19.6:
        w = rng.uniform(1.1,1.9)
        g = sheds.child(x+w*.5,48.55-.164*(x+w*.5+30.),top-.05,-9.3)
        tone, roof = rng.choice((('Branco','Azul claro'),('Azul claro','Zinc'),('Crema','Tella vella'),('Branco','Zinc'),('Ladrillo','Zinc')))
        g.box(0.,0.,.3,w,.62,.6,tone)
        g.shape([(-w*.5-.03,-.36,.58),(w*.5+.03,-.36,.58),(w*.5+.03,.36,.58),(-w*.5-.03,.36,.58),(-w*.5-.03,0.,.8),(w*.5+.03,0.,.8)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],roof)
        for i in range(int(w/.32)):
            panel(g,-w*.5+.2+.32*i,-.315,.2,.2,.32,rng.choice(('Azul','Cristal','Gris',vidros[4])))
        x += w+rng.choice((.06,.06,.4))
    glow(f,'Peirao de contedores',(-25.8,45.5,top+1.9),18.,.3,'ffd7a0',dawn=.1,evening=.04)
    glow(f,'Peirao de Calvo Sotelo',(-14.,43.2,top+1.5),18.,.3,'ffd7a0',dawn=.1,evening=.04)
    bd.put(bd.ship(5.4,'cruise',hull='f2efe8'),'Cruceiro',-16.2,40.6,sea,.62,haze=.08,flood=.3)
    bd.put(bd.ship(3.1,'container',hull='2f5f86'),'Portacontedores',-24.8,44.6,sea,3.02,haze=.18)
    bd.put(bd.ship(1.1,'tug',hull='c2412f'),'Remolcador',-13.6,38.6,sea,2.6,haze=.12)
    bd.put(bd.ship(1.5,'ferry',hull='2468a4'),'Lancha de pasaxe',-19.6,40.4,sea,2.9,haze=.14)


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
                for j,tone in enumerate(('Carena',paint,paint,stripe,stripe,'Madeira')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def dinghy(f, l, stripe, wind=1.):
    """A yacht from the Real Club Náutico, heeling a little."""
    hull(f,l,.32*l,'Branco',stripe,.8,True)
    f.tube((.1*l,0.,.08*l),(.06*l,.04*l*wind,1.3*l),.011*l,'Aceiro',.006*l,n=4)
    for start,end,foot,head,mat in ((.08,-.44,.2,1.26,'Branco'),(.48,.12,.16,1.,'Branco')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.07*l*t,wind*l*(.14*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)+.04*t),(foot+(head-foot)*t)*l)
                 for u in (0.,.33,.66,1.)] for t in (0.,.14,.36,.6,.82,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],stripe if j == 1 else mat)
    for x in (-.18,-.02):
        f.lump(x*l,-.1*l*wind,.24*l,.05*l,.06*l,.09*l,'Laranxa',n=5,bands=2)
        f.lump(x*l,-.1*l*wind,.36*l,.035*l,.035*l,.04*l,'Pel',n=5,bands=2)


def trainera(f, l, paint, crew, rng):
    """A racing trainera: thirteen oars in time and a cox standing in the stern."""
    hull(f,l,.13*l,paint,'Branco',.55)
    for i in range(6):
        x = (-.3+.115*i)*l
        for s in (-1,1):
            f.tube((x,s*.02*l,.05*l),(x-.03*l,s*.02*l,.12*l),.019*l,crew,.022*l,n=5)
            f.lump(x-.034*l,s*.02*l,.14*l,.013*l,.013*l,.016*l,'Pel',n=5,bands=2)
            f.tube((x-.02*l,s*.03*l,.085*l),(x+.05*l,s*.27*l,.012*l),.0045*l,'Madeira',n=3)
            f.box(x+.056*l,s*.29*l,.008*l,.03*l,.05*l,.008*l,'Branco')
    f.tube((-.42*l,0.,.06*l),(-.42*l,0.,.17*l),.02*l,crew,.024*l,n=5)
    f.lump(-.42*l,0.,.195*l,.014*l,.014*l,.017*l,'Pel',n=5,bands=2)
    f.tube((-.4*l,0.,.13*l),(-.6*l,.05*l,.01*l),.005*l,'Madeira',n=3)


def fishing_boat(f, l, paint, stripe):
    """An inshore boat with its wheelhouse forward, a mast and nets astern."""
    hull(f,l,.36*l,paint,stripe,1.15,True)
    f.box(.1*l,0.,.24*l,.24*l,.2*l,.22*l,'Branco')
    f.box(.12*l,0.,.29*l,.22*l,.208*l,.07*l,'Cristal')
    f.box(.1*l,0.,.36*l,.3*l,.24*l,.02*l,stripe)
    f.tube((-.04*l,0.,.34*l),(-.04*l,0.,.74*l),.012*l,'Branco',n=4)
    f.tube((-.04*l,0.,.5*l),(-.4*l,0.,.6*l),.009*l,'Branco',n=4)
    f.lump(-.3*l,0.,.13*l,.1*l,.1*l,.06*l,'Verde',n=6,bands=3)
    f.lump(-.04*l,0.,.76*l,.018*l,.018*l,.018*l,'Lámpada',n=5,bands=2)


def gull(f, l, bank):
    """Wings spread, seen from the shore."""
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Branco',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Gris')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Branco',n=5,bands=2)


def boats(rng):
    """Sails in the bay, two traineras at practice, fishing boats coming home and ships out at sea."""
    for i,(x,d,l,turn,stripe,wind) in enumerate(((5.2,20.4,.85,150.,'Vermello',1.),(7.2,25.6,.8,166.,'Azul',1.),(3.4,28.6,.72,140.,'Verde',1.),(6.2,33.2,.66,158.,'Laranxa',1.),(9.6,30.2,.74,20.,'Azul claro',-1.),
                                                (13.4,19.4,.95,155.,'Mariño',1.),(17.6,25.2,.9,160.,'Vermello',1.),(12.,37.,.66,150.,'Amarelo',1.),(16.4,9.4,1.1,150.,'Azul',1.),(19.8,38.4,.7,25.,'Verde',-1.),(-22.6,38.4,.7,140.,'Azul',1.))):
        dinghy(Frame('Balandros',x,d,sea+.02,turn),l,stripe,wind)
    # The sailing school of the bay, with its coach in an orange launch.
    for i in range(8):
        a = 2.39996*i
        r = 1.5*sqrt((i+.4)/8.)
        dinghy(Frame('Optimist',9.7+1.15*r*cos(a),16.2+1.3*r*sin(a),sea+.02,150.+rng.uniform(-24.,24.)),.44,('Vermello','Amarelo','Azul claro','Laranxa')[i%4])
    f = Frame('Optimist',11.7,14.9,sea+.02,196.)
    hull(f,.62,.26,'Laranxa','Gris',.7,True)
    for x in (-.12,.06):
        f.lump(x,0.,.13,.035,.035,.055,'Mariño',n=5,bands=2)
        f.lump(x,0.,.2,.024,.024,.028,'Pel',n=5,bands=2)
    trainera(Frame('Traineras',8.1,3.6,sea+.02,118.),1.9,'Azul','Azul claro',rng)
    trainera(Frame('Traineras',10.,6.4,sea+.02,122.),1.9,'Vermello','Branco',rng)
    fishing_boat(Frame('Pesqueiros',13.2,-3.4,sea+.02,152.),1.7,'Verde','Vermello')
    fishing_boat(Frame('Pesqueiros',17.8,-14.2,sea+.02,170.),1.9,'Azul','Amarelo')
    fishing_boat(Frame('Pesqueiros',-19.6,-31.5,sea+.02,20.),1.8,'Vermello','Branco')
    f = Frame('Gaivotas')
    for a,b,z in ((13.4,-4.2,-3.),(12.6,-3.,-2.6),(14.2,-2.6,-2.5),(17.2,-14.8,-2.8),(18.6,-13.4,-2.4),(5.6,-25.4,-2.7),(3.2,-26.6,-3.1),(6.9,-21.6,-1.4),(-7.2,-19.4,-2.3),(-8.9,-21.8,-2.9),(1.6,-5.4,3.1),(-6.4,2.2,5.4)):
        gull(f.child(a,b,z,rng.uniform(0.,360.)),.42,rng.uniform(-.12,.12))
    bd.put(bd.ship(3.6,'cargo',hull='35506b'),'Cargueiro',16.2,46.6,sea,2.9,haze=.24)
    bd.put(bd.ship(2.4,'container',hull='7a3b30'),'Portacontedores no horizonte',11.2,53.2,sea,3.1,haze=.36)


# --- The city --------------------------------------------------------------------------------

def ashore(x, d):
    """Where the blocks of the kit may stand."""
    if d < town_at+3.3 or d > 56.5 or x > 3.3 and d > 40.:
        return False
    if x < -8.7 and 39. < d < np.interp(x,(-33.,-19.,-8.7),(51.8,49.5,47.4)):
        return False                                                                    # the docks
    return fondo(x,d) > (4.6 if 32. < d < 44.5 and x > -5. else 1.75 if d < 40. else 1.1)


def hercon():
    """Torre Hercón: white bands between tall piers, an open dark floor low down and two set-back storeys."""
    b = bd.skyscraper(4.5,.86,.86,style='ribbon',tone='f1ede4',storey=.15,pitch=.2,podium=False)
    for x in (-.46,.46):
        for y in (-.46,.46):
            b.block(x,y,2.2,.13,.13,4.4,'e8e2d6')
    b.block(0,0,.92,.9,.9,.14,'4a4a4e')
    b.block(0,0,4.6,.6,.6,.3,'e8e2d6')
    b.vertical(0,0,4.7,5.3,.018,'d8d4cc',n=4)
    return b


def science_house():
    """The Casa das Ciencias in the wooded park of Santa Margarita: an octagon with the dome of its planetarium."""
    x, d = park_at[0]-.1, park_at[1]-.5
    f = on_ground('Casa das Ciencias',x,d,10.)
    lathe(f,[(-.3,.42),(.34,.42),(.36,.47),(.4,.47)],'Granito claro',8)
    lathe(f,[(.4,.3),(.78,.3),(.8,.35),(.84,.35)],'Granito claro',8)
    lathe(f,[(.84,.25),(.95,.23),(1.05,.15),(1.1,.03),(1.22,.01)],'Zinc',12)
    for k in range(8):
        g = f.child(.42*cos(pi/8)*sin(k*pi/4),-.42*cos(pi/8)*cos(k*pi/4),0.,45.*k)
        panel(g,0.,-.005,.17,.13,.2,vidros[(3,5)[k%2]])
    built.append((x,d,1.2,1.2,0.))


park_at = .75, 51.3


def city():
    town = bd.City('A Coruña',355,near=town_at+2.,far=horizon+1.5,top=skyline+.002,level=0.,turn=.34,shrink=.42,cell=(4.4,3.6),storey=.3,pitch=.235,
                   street=.38,haze=(.03,.3),start=town_at)
    town.ground = lambda x,d: chan(x,d)+.022
    town.put(hercon(),-6.9,47.,.4,name='Torre Hercón',flood=.12)
    town.put(bd.stadium(3.1,2.3,.66,tone='eae6dc',roof='f3f1ea',masts=4),1.2,46.4,.2,name='Estadio de Riazor',flood=.2)
    town.put(bd.domed(2.3,1.5,wall='efe4cf',cap='b5533c',turrets=2,wings=1.8,portico=False),-8.2,29.,.35,name='Pazo de María Pita',flood=.4)
    # The towers of the old town: Santa María do Campo, Santo Domingo and the twin towers of San Xurxo.
    town.put(bd.church(2.9,1,wall='stone',trim='cream',roof='redtile',cap='stone',head='spire',clock=False),-13.5,26.7,.9,name='Colexiata de Santa María do Campo',flood=.3)
    town.put(bd.church(3.1,1,wall='cream',trim='stone',roof='redtile',cap='stone',head='dome',slim=.9),-16.2,23.4,.6,name='Santo Domingo',flood=.3)
    town.put(bd.church(2.5,2,wall='stone',trim='cream',roof='redtile',cap='stone',head='dome'),-10.8,30.3,.5,name='San Xurxo',flood=.3)
    science_house()
    for plot in built:
        town.reserve(*plot)
    def kinds(x, d):
        if hypot((x-park_at[0])/2.3,(d-park_at[1])/1.9) < 1.:
            return 'park'
        return 'estate' if d > 49.5 and float(bd._noise(np.array([.31*x]),np.array([.4*d]),77)[0]) > .56 else 'quarter'
    town.fill(kinds,walls=('f1eadc','ece1cc','e6d6b6','f3efe6','d9c3a0','cfd2ce','e2c9a6','d8b492'),roofs=('b0563a','9a4f33','a89d90','876151','8e8a84'),
              roof=('flat','flat','hip','hip'),floors=(4,5,5,6,7,8),where=ashore,lamps=4,lit=.36,leafy=.85,slabs=(8,9,11),trees=('44623f','547347','6b8650','3a5540'))
    town.stats()


def end_range(name, right):
    """Let a painted range stop at its cape instead of running on below the horizon."""
    import bmesh, bpy
    data = bpy.data.objects['Valley • '+name].data
    bm = bmesh.new()
    bm.from_mesh(data)
    gone = [v for v in bm.verts if lens.see(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z)[0] > right]
    bmesh.ops.delete(bm,geom=gone,context='VERTS')
    bm.to_mesh(data)
    bm.free()


def horizon_lines():
    """Hills with eucalyptus and turbines behind the city, thinning out towards the ocean on the right."""
    far = bd.hills('Montes de Arteixo',[(-30.,2.3),(-25.,2.8),(-20.,2.3),(-15.,2.5),(-11.,1.9),(-7.6,2.2),(-4.4,1.45),(-1.5,1.3),(1.,1.65),(3.2,1.3),(5.,.9),(7.,.4),(8.4,.15),(9.4,-.1)],
                   158.,skyline,haze=.55,woods=('5a7862','7f9468'),detail=.7,seed=3)
    bd.hills('Oleiros',[(-31.,1.5),(-27.,1.9),(-23.,1.5),(-19.,1.8),(-15.5,1.1),(-12.5,.9),(-10.,.5),(-8.,.1),(-7.4,-.1)],
             132.,skyline,haze=.38,woods=('4a6b4e','7f9552'),detail=.8,seed=8,lights=(40,-24.,-10.))
    bd.mountains('Cabo de Santo Adrián',[(9.6,-.1),(10.6,.1),(12.5,.2),(15.,.34),(18.,.3),(20.4,.42),(22.5,.3),(24.,.1),(24.6,-.1)],
                 162.,skyline,haze=.66,rugged=.35,sky=.18,detail=.75,mist=.1,cover=('60766c','7d8f74'),treeline=.5)
    end_range('Oleiros',-7.4)
    for i,(u,h) in enumerate(((-.6,.95),(.5,.85),(1.6,.9),(2.7,.75),(-13.4,.95),(-14.8,.9),(-16.2,.95))):
        bd.put(bd.turbine(h/lens.scale(158.),angle=.4+.7*i),f'Parque eólico {i}',*far.crest(u),.15*i-.3,haze=.42,paint=True)

# -------------------------------------------------------------------------------------------------

rng = Random(1788)
group('09  •  Atlántico')
horizon_lines()
open_sea()
ocean()
group('10  •  Torre de Hércules')
lands()
strand()
tower()
precinct()
floodlights()
group('11  •  Parque escultórico')
compass_rose()
plots.append((*rosa_at,rosa_r+.2))
menhirs(rng)
breogan()
sculptures()
house_of_words()
paths()
golf(rng)
car_park(rng)
rocks(rng)
crags(rng)
heath(rng)
visitors(rng)
papaventos()
cove(rng)
signs()
group('12  •  Monte Alto')
monte_alto()
avenue(rng)
strollers(rng)
aquarium()
domus(rng)
promenade(rng)
group('13  •  Enseada e porto')
seafront(rng)
dock_front(rng)
riazor(rng)
monte_san_pedro(rng)
harbour(rng)
palexco()
marina(rng)
boats(rng)
group('14  •  Cidade')
city()
haze(['Estuco','Cal','Crema','Ocre','Rosa','Celeste','Ladrillo','Pardo','Gris','Tella','Tella vella','Azotea','Branco','Granito claro','Granito gris','Granito do recinto','Peirao','Formigón',
      'Formigón branco','Lousado','Area da praia','Aceiro','Zinc','Vermello','Azul','Laranxa','Verde','Terra','Mariño','Lousa','Obelisco',
      'Cristal','Cristal das Galerías','Varanda de vidro','Senda','Muro do paseo','Baldosa','Carril bici','Casca','Madeira',*vidros],11.,58.,.34)
haze(['Cabo','Céspede','Campo','Rocha','Rocha clara','Rocha mollada'],14.,58.,.24)
finish()
