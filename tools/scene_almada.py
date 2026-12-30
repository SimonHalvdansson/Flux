"""Almada. Cristo Rei on its headland above the Tagus, from over the river towards the south (bearing about 187 degrees).

The figure looks north to Lisbon, so the viewer meets its face. West is on the right: the 25 de Abril bridge, the mouth of
the river, the beach of Caparica with the Atlantic and the evening sun. East is on the left: the old town with its castle,
the lift of Boca do Vento, Cacilhas and the shipyard. Seen from two kilometres out the castle lies 50 degrees left of the
axis, the frigate 68, the gantry 54, Formosinho 40, Caparica 40 right. All of them are drawn nearer to the middle.

Liberties: the side span is a third of its length, the river bends away to the south behind the bridge, the frigate lies
at the quay instead of in her dock, the lighthouse of Bugio is moved into the frame, and the face of the fossil cliff is
turned a little towards the viewer.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 13., 4.8
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
rim, offing, skyline = 8., 100., .43          # the plateau is level up to rim and meets the skyline at offing
cristo = -3., 0.
doca = (-20.8,-15.8), (.6,8.8)                # the great dock of the shipyard
torre, rumo = (5.6,-10.), -68.                # south tower of the bridge, and the way to Lisbon as a turn of the frame


# --- Materials -------------------------------------------------------------------------------

def juntas(name, step, share, dark, axis=2):
    """Horizontal joints, such as the lifts of a concrete wall."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    split = add('ShaderNodeSeparateXYZ')
    link(add('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    out = split.outputs[axis]
    for op,value in (('DIVIDE',step),('FRACT',None),('LESS_THAN',share)):
        node = add('ShaderNodeMath')
        node.operation = op
        link(out,node.inputs[0])
        if value is not None:
            node.inputs[1].default_value = value
        out = node.outputs[0]
    mix = add('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[2].default_value = (dark,dark,dark,1.)
    link(out,mix.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(mix.outputs[0],bs.inputs['Base Color'])


# The concrete and the red of the bridge are the ones that Lisbon shows from the other bank.
surface('Betão do monumento','d2c6b4',.86,texture=('998475',(1.5,1.5,.34),.012))
surface('Betão da figura','d9cebd',.84,texture=('b09d88',(2.2,2.2,.8),.01))
juntas('Betão do monumento',.21,.07,.8)
surface('Vermelho da ponte','b24336',.5,.08,texture=('8f3228',(1.2,1.2,1.2),.004))
surface('Pendurais','845950',.5,.2)
surface('Tabuleiro','8a6b63',.8)
for name,tone,shade in (
        ('Cal','f7f3e9','dcd5c5'), ('Cal velha','ebe3d2','c3b8a2'), ('Creme','f1dfb6','d0b483'), ('Ocre','e4b965','bd8b41'), ('Rosa velho','e0ad97','b98370'), ('Azul pálido','c0d1db','93aebd'), ('Verde água','c5d2bd','98ab92'),
        ('Reboco gasto','d3c3a6','a08c70'), ('Reboco rosado','cfa48e','9c7462'), ('Tijolo','b86b4f','8c4c38'), ('Cantaria','e6d8bd','bfa983'), ('Pedra do castelo','d5bf97','a68c62'), ('Betão','c9c2b4','9d9484'),
        ('Pilar claro','a49c97','857d78'), ('Pilar','989699','77757a'), ('Lajedo','e2d5bb','c0ae8c'), ('Calçada','ece4d3','cbbfa7'), ('Cais','b9ab92','857961'), ('Muralha','9f9179','6b604d'), ('Asfalto','68686e','4e4d54'),
        ('Terra','c9a570','9c7a4a'), ('Relva','86a352','5d7c3b'), ('Casca','7d5e46','4e3a2b'), ('Madeira','9a6c48','63432c'), ('Carvalho','b3855a','7f5838'), ('Beiral','eadfc8','bba989'),
        ('Tela','c9c6be','9c988e'), ('Ferrugem','a4583c','6f3524'), ('Chapa','b9bfc0','8a9295'), ('Vermelho Lisnave','c2412f','8e2c22')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
city_paving(material('Lajedo'),.5,.5,radians(12.))
for name,tone,shade in (('Telha','c4643f','98472c'), ('Telha clara','d58255','ac5b39'), ('Telha velha','a55a3e','7a3d2a')):
    city_pantiles(name,tone,shade)
for name,tone in (
        ('Branco','fbf8f1'), ('Laranja','f07a22'), ('Laranja escuro','cc5a17'), ('Encarnado','c8302a'), ('Azul','2769ac'), ('Azul claro','6db0d6'), ('Azul escuro','1f3a5f'), ('Teatro azul','2f6fb5'), ('Verde','2c7f55'), ('Verde escuro','24483c'),
        ('Amarelo','f6c437'), ('Rosa forte','dd6a8c'), ('Lilás','9e8fc6'), ('Turquesa','3ab4ae'), ('Preto','26272b'), ('Cinza','b8b8b4'), ('Cinza escuro','5b5f66'), ('Pele','dba078'), ('Pele morena','ab7350'), ('Pele clara','edbb98'),
        ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'), ('Borracha','2a2a2e'), ('Obra viva','8c3a2d'), ('Porta','5d4030'), ('Sombra','40372f'), ('Vela crua','f0e4c8'), ('Vela tinta','b4552f')):
    surface(name,tone,.58)
surface('Ferro','2e3335',.42,.4)
surface('Inox','c8cdce',.28,.6)
surface('Vidro claro','a9c6cf',.14,.3)
surface('Vidro escuro','2b3a48',.16,.35)
surface('Água da doca','3f7f8c',.12,.2,('27545f',(1.,1.,1.),.004))
surface('Cruz','6a5446',.6,.2,('4a3a31',(3.,3.,3.),.004))
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz branca','fff0cc',.3,glow=8.)
surface('Luz da ponte','ffe2a8',.3,glow=9.)
surface('Farol de carro','ffb651',.3,glow=3.3)
surface('Farolim','ff6519',.3,glow=2.75)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('56748a','33475b','986549',.02), ('64737f','353e4c','c78747',.05), ('4b6277','2c3444','ffc065',.6),
        ('4a4b4f','232329','ffbe73',1.6), ('584b44','2b2328','ef9340',1.2), ('656060','2d2b34','ffd291',2.))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.5,day=.02,evening=.55,dusk=.95,night=1.05)[phase]*gain,frame)

for family,tones in (
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Oliveira',('3f4f38','55664a','6d7d5c','85946f','9faa84','b7be9a','ccd0b2')),
        ('Mato',('39482c','4a5e32','627639','7c8c42','969b4a','b3a657','cbb868')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d83c7c','c42c68','f2b63c')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


def luz(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp with its own hours, given as shares of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.14,dusk=.8,night=1.)|share)[phase],frame)


# --- The lie of the land ---------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def _profile():
    """Heights of the plateau over depth. Beyond the rim it climbs the frame at an even rate, right to the horizon."""
    d = np.arange(-90.,140.,.2)
    v0 = lens.see(0.,rim,-.9)[1]
    s0, w = (lens.see(0.,rim-.1,-.9)[1]-lens.see(0.,rim+.1,-.9)[1])/.2, 8.
    s1 = (v0-skyline-.0035-s0*w)/(offing-rim-w)
    t = np.clip(d-rim,0.,offing-rim)
    v = v0-s1*t-(s0-s1)*w*(1.-np.exp(-t/w))
    return d, np.array([-.9 if e <= rim else lens.at(0.,float(q),e)[1] for e,q in zip(d.tolist(),v)])


_ds, _plain = _profile()
_river = _plain-np.interp(_ds,(2.,12.,20.,30.,45.,60.,100.),(4.3,3.5,2.75,2.05,1.35,.95,.5))


_esc = np.array([lens.scale(float(d),float(z)) for d,z in zip(_ds,_plain)])


def escala(d):
    """How large a metre on the plateau appears at a depth."""
    return np.interp(d,_ds,_esc)


def plano(d):
    return np.interp(d,_ds,_plain) if np.ndim(d) else float(np.interp(d,_ds,_plain))


def rio(d):
    return np.interp(d,_ds,_river) if np.ndim(d) else float(np.interp(d,_ds,_river))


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
    """A point r metres to the right of a sampled line. Along the shore that is out on the river."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


margem = curve([(-62.,-12.6),(-42.,-12.2),(-30.,-11.8),(-22.,-11.4),(-16.,-11.),(-12.,-10.7),(-9.,-10.3),(-6.4,-9.7),(-4.,-9.),(-1.6,-8.),(.8,-6.4),(2.3,-4.4),(3.3,-1.8),(4.2,1.4),(5.6,5.),(7.8,9.2),(10.8,14.2),(14.6,19.8),(19.2,26.),(25.4,34.),(34.,44.),(46.,56.)],.25)


def _coast():
    """The closed outline of the land. Rocks break up the line on the headland and along the far bank, quays keep it straight."""
    x, d, h = np.array(margem).T
    s = .25*np.arange(x.size)
    out = .7*bd._fractal(.42*s,0.*s+.5,11,4,.6)*np.interp(x,(-5.4,-4.,1.,8.,20.),(0.,1.,.9,.8,.5))
    return np.concatenate((np.stack((x+out*np.sin(h),d-out*np.cos(h)),1),[(46.,130.),(-62.,130.)]))


linde = _coast()


def inland(X, D):
    """Metres from the shore, negative on the river."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd = linde.T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    out = np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        near = np.full(len(x),1e9)
        for j in (i-1,i):
            u, v = qx[j]-px[j], qd[j]-pd[j]
            t = np.clip(((x[:,0]-px[j])*u+(d[:,0]-pd[j])*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
            near = np.minimum(near,np.hypot(x[:,0]-px[j]-t*u,d[:,0]-pd[j]-t*v))
        inside = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        out[k:k+5000] = np.where(inside,near,-near)
    return out.reshape(X.shape)


def mesa(X, D, x, d, w, l, fall):
    """1 on a level plot of 2w x 2l metres, falling to 0 around it."""
    return ease(1.-np.hypot(np.maximum(np.abs(X-x)-w,0.),np.maximum(np.abs(D-d)-l,0.))/fall)


def baixa(X, D):
    """1 on the low ground of Cacilhas with the shipyard and on the spit of Trafaria, 0 on the plateau."""
    return np.maximum(ease((-12.7-X)/4.)*(1.-ease((D-10.)/20.)),ease((X*escala(D)-16.4)/3.2)*ease((D-19.)/5.))


def cimo(X, D):
    """The land without its cliffs: the plateau, the terrace of the sanctuary, the castle hill and the low ground in the east."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    top = plano(D)+.9*mesa(X,D,-2.7,.3,2.6,4.1,2.4)+.75*mesa(X,D,-8.,-3.9,1.4,1.7,2.)
    (a,b), (c,e) = doca[0], doca[1]
    dock = (X > a-.25) & (X < b+.25) & (D > c-.25) & (D < e+.25)
    return top+(rio(D)+np.where(X < 0.,.5,.2)-top)*baixa(X,D)-np.where(dock,1.1,0.)


def relevo(X, D, w):
    """Height of the ground, w metres from the shore: a quay or a rocky toe, then the cliff."""
    river, top = rio(D), cimo(X,D)
    rough = bd._fractal(.8*X,.8*D,5,4)
    far = D > 1.5
    small = np.interp(D,(1.5,12.,20.,30.,45.),(1.,.82,.64,.48,.32))
    foot = np.where(X < -5.,.5,np.interp(X,(-5.,-4.3,-3.8,-1.6,-1.),(.5,.14,.4,.4,.14)))*small
    r0 = np.where(far,.3*small,np.interp(X,(-15.,-7.4,-6.6,-5.,-4.3,-3.8,-1.6,-1.,2.),(2.75,2.75,2.3,2.2,.4,1.25,1.25,.3,.3)))
    r1 = np.where(far,3.1*small,np.interp(X,(-15.,-7.4,-6.6,-5.,-3.6,-1.,.6,2.),(4.1,4.1,3.9,4.,4.7,4.4,3.7,3.2)))
    t = (w+.3*small*rough-r0)/(r1-r0)
    step = np.interp(t,(0.,.14,.4,.54,.76,.88,1.),(0.,.2,.42,.64,.8,.96,1.))
    land = river+foot+(top-river-foot)*step
    edge = np.where((X < -5.) & ~far,.28,0.)                                    # below the paving of the quay
    return np.where(w > edge,land,river-.4-.35*np.clip(edge-w,0.,2.))


grade, oeste, norte = .25, -34., -16.
_x, _d = np.meshgrid(np.arange(oeste,48.,grade),np.arange(norte,104.,grade),indexing='ij')
_w = inland(_x,_d)
_altura, _fundo = relevo(_x,_d,_w).tolist(), _w.tolist()


def raster(field, x, d):
    u, v = min(len(field)-1.001,max(0.,(x-oeste)/grade)), min(len(field[0])-1.001,max(0.,(d-norte)/grade))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])


def chao(x, d):
    """The ground under a point."""
    return raster(_altura,x,d)


def dentro(x, d):
    """Metres from the shore, positive on land."""
    return raster(_fundo,x,d)


def declive(x, d, step=.45):
    """Steepness of the ground round a point."""
    return hypot(chao(x+step,d)-chao(x-step,d),chao(x,d+step)-chao(x,d-step))/(2.*step)


def no_quadro(x, d):
    """Where the ground at a point appears, as (u, top)."""
    return lens.see(x,d,chao(x,d))


def costa(u):
    """The waterline of Caparica in the frame: a long beach that runs straight for the horizon."""
    return skyline+.0011+.00215*np.maximum(0.,np.asarray(u,float)-1.6)


def largo(u):
    """How wide the bands behind the beach appear."""
    return np.clip((np.asarray(u,float)-1.)/21.,.02,1.5)


def limite(u):
    """Where the modelled land ends in the frame. On the right the painted coast begins there, below the skyline."""
    u = np.asarray(u,float)
    return costa(u)+.0025+.024*largo(u)*(u > 1.)+.003*np.clip(u/9.,0.,1.)


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def loft(f, rings, mat, lid=True):
    """Join rings of points, given from the bottom up and counterclockwise."""
    n = len(rings[0])
    f.shape([p for r in rings for p in r],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]
            +([tuple(range(n*len(rings)-n,n*len(rings)))] if lid else []),mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    loft(f,[[(r*u,r*v,z) for u,v in ring] for z,r in levels],mat,lid)


def blocos(f, levels, mat):
    """Stack rectangles given as (height, half width, half depth)."""
    loft(f,[[(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)] for z,a,b in levels],mat)


def ribbon(f, line, r0, r1, z, mat):
    """A strip between two offsets to the right of a sampled line, z above the ground or at the height z(x, d) gives."""
    for a,b in zip(line,line[1:]):
        quad = [beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0)]
        f.face([(x,d,z(x,d) if callable(z) else chao(x,d)+z) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def zugewandt(f):
    """True if the front of a frame can be seen from the camera."""
    return -f.d.dot(xyz(0.,1.,0.)) < .06


def lugar(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return C*p.x-S*p.y, S*p.x+C*p.y


# --- Ground, cliffs and quays ----------------------------------------------------------------

def mancha(tree, out, label, tone, scale=(2.,2.,2.), sharp=.22, wild=1.3):
    """Lay a tone over a colour where a field of the mesh says so, with a broken edge. The tone is a colour or a socket."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, size, mix = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','VectorMath','MixRGB')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
    grown, edge = add('ShaderNodeMath'), add('ShaderNodeMapRange')
    grown.operation = 'MULTIPLY_ADD'
    grown.inputs[1].default_value = wild
    link(noise.outputs['Fac'],grown.inputs[0])
    link(share.outputs['Fac'],grown.inputs[2])
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = .5*wild+.5-sharp, .5*wild+.5+sharp
    link(grown.outputs[0],edge.inputs[0])
    link(edge.outputs[0],mix.inputs[0])
    link(out,mix.inputs[1])
    if isinstance(tone,str):
        mix.inputs[2].default_value = color(tone)
    else:
        link(tone,mix.inputs[2])
    return mix.outputs[0]


def manchado(tree, low, high, scale, span=(.36,.64)):
    """Two tones mottled into each other."""
    add, link = tree.nodes.new, tree.links.new
    size, noise, ramp = [add('ShaderNode'+k) for k in ('VectorMath','TexNoise','ValToRGB')]
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 5.
    for e,at,tone in zip(ramp.color_ramp.elements,span,(low,high)):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],ramp.inputs[0])
    return ramp.outputs[0]


def estratos(tree):
    """Beds of ochre sand, marl and shell limestone, slightly bent, with channels that the rain has cut."""
    add, link = tree.nodes.new, tree.links.new
    place, bend, split, bed, ramp = [add('ShaderNode'+k) for k in ('NewGeometry','TexNoise','SeparateXYZ','TexNoise','ValToRGB')]
    link(place.outputs['Position'],bend.inputs[0])
    link(place.outputs['Position'],split.inputs[0])
    bend.inputs['Scale'].default_value, bend.inputs['Detail'].default_value = .5, 5.
    lift, up = add('ShaderNodeMath'), add('ShaderNodeMath')
    lift.operation = up.operation = 'MULTIPLY_ADD'
    lift.inputs[1].default_value, up.inputs[1].default_value, up.inputs[2].default_value = .7, 1.75, 0.
    link(bend.outputs['Fac'],lift.inputs[0])
    link(split.outputs[2],lift.inputs[2])
    link(lift.outputs[0],up.inputs[0])
    bed.noise_dimensions = '1D'
    bed.inputs['Scale'].default_value, bed.inputs['Detail'].default_value = 1., 2.4
    link(up.outputs[0],bed.inputs['W'])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = .3, color('b9925e')
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = .74, color('c7a06b')
    for at,tone in ((.41,'cfa468'),(.44,'e6cb98'),(.495,'dcb97e'),(.52,'c29560'),(.57,'d5ae72'),(.6,'ebd3a3'),(.66,'d8b278')):
        ramp.color_ramp.elements.new(at).color = color(tone)
    link(bed.outputs['Fac'],ramp.inputs[0])
    blur, wear = manchado(tree,'bf955c','e2c288',(.9,.9,1.5),(.36,.66)), add('ShaderNodeMixRGB')
    wear.inputs[0].default_value = .45                                # weathered faces hide the beds here and there
    link(ramp.outputs[0],wear.inputs[1])
    link(blur,wear.inputs[2])
    rain = manchado(tree,'a08a76','ffffff',(2.3,2.3,.28),(.38,.5))
    mix = add('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .8
    link(wear.outputs[0],mix.inputs[1])
    link(rain,mix.inputs[2])
    crumb = add('ShaderNodeMixRGB')                                   # pits and rubble
    crumb.blend_type = 'MULTIPLY'
    crumb.inputs[0].default_value = .5
    link(mix.outputs[0],crumb.inputs[1])
    link(manchado(tree,'a58c70','ffffff',(5.5,5.5,9.),(.4,.52)),crumb.inputs[2])
    return crumb.outputs[0]


def arriba_material():
    """Dry turf over beds of ochre sandstone, scrub on the ledges, dark at the waterline."""
    tree = surface('Arriba','a3ab5e',.92,texture=('7c8746',(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    out = mancha(tree,out,'Terra',manchado(tree,'bf9a5e','dcc08c',(1.5,1.5,1.5)))
    out = mancha(tree,out,'Rocha',estratos(tree),(1.6,1.6,1.6),.16,1.)
    out = mancha(tree,out,'Mato',manchado(tree,'4c6030','8a944c',(4.,4.,4.)),(2.6,2.6,3.6),.12,1.6)
    out = mancha(tree,out,'Praia',manchado(tree,'e2c791','f3dfae',(2.,2.,2.)),(1.6,1.6,1.6),.3,.6)
    out = mancha(tree,out,'Molhada',manchado(tree,'4a3d30','85714f',(4.,4.,7.)),(3.,3.,3.),.3,.5)
    tree.links.new(out,bs.inputs['Base Color'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def terreno(name, xs, ds, keep, mat='Arriba', rough=1., sunk=0.):
    """A piece of ground over uneven rows and columns, with what covers it painted on."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    w = inland(X,D)
    Z = relevo(X,D,w)-sunk
    U, V = X, D
    river, top = rio(D), cimo(X,D)
    high = np.clip((Z+sunk-river)/np.maximum(.3,top-river),0.,1.)
    face = ease((w-.1)/.4)*ease((1.-high)/.12)*np.where(X < -5.,ease((w-2.6)/.4),1.)
    if rough:
        a, b, c = [bd._fractal(1.4*X+7.*k,1.4*D,20+k,3) for k in range(3)]
        rib = 1.-2.*np.abs(bd._fractal(.95*X,.95*D,27,3))                      # buttresses between the channels
        size = rough*face*np.interp(D,(2.,20.,45.),(1.,.7,.4))
        U, V, Z = X+size*(.2*a+.16*rib*(X > -1.)), D+size*(.2*b-.24*rib), Z+.16*size*c
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= w[i:len(xs)-1+i,j:n-1+j] > -.7
    use &= keep(.25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]),.25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1]),.25*(w[1:,1:]+w[:-1,1:]+w[1:,:-1]+w[:-1,:-1]))
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),mat,True)
    if mat != 'Arriba':
        return ob
    normal = np.empty(3*len(faces),np.float32)
    ob.data.polygons.foreach_get('normal',normal)
    ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > .84).tolist())          # broken faces catch the light one by one
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = bd._fractal(.9*X,.9*D,32,4)
    bare = ease((rise-.75+.55*wild)/.5)*ease((w+.2)/.3)
    spit = ease((X*escala(D)-17.4)/1.6)*(D > 20.)
    fields = dict(Rocha=np.where(w > 0.,bare,1.)*(1.-spit),Terra=np.clip(ease((rise-.3+.5*wild)/.4)*.8+.5*ease((bd._fractal(.5*X,.5*D,39,3)-.1)/.2),0.,1.),
                  Mato=np.clip(.62*ease((bd._fractal(.7*X,.8*D,33,5,.62)+.12)/.3)*ease((rise-.15)/.25)*(1.-.4*bare)+.3*ease((high-.72)/.2)*bare,0.,1.)*(1.-spit),
                  Praia=spit*ease((1.5-w)/.5),Molhada=ease((river+.2+.16*wild-Z)/.14)*(X > -5.2)*(1.-.7*spit))
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


cidade_haze = (9.,.02,offing,.4)


def terras():
    arriba_material()
    terreno('Almada • hillside',spaced((-27.,-14.,.42),(-14.,5.2,.24)),spaced((-13.4,5.6,.24),(5.6,10.,.34)),lambda x,d,w: w < 40.)
    terreno('Almada • promontory',spaced((4.,46.,.5)),spaced((2.2,58.,.5)),lambda x,d,w: (w < np.interp(d,(0.,20.,50.),(5.2,4.4,3.4))) & ((x > 5.2)|(d > 10.)))
    # Ground below the town, seen through the same air as its houses. It ends where the painted coast begins.
    far = bd._matter('97a35c',cidade_haze,.1,shade=.8,grain=.8)
    terreno('Plain',spaced((-58.,58.,2.)),spaced((9.6,offing,1.6)),
            lambda x,d,w: (w > np.interp(d,(0.,20.,50.),(4.2,3.4,2.4))) & np.vectorize(lambda a,b: no_quadro(a,b)[1] > limite(no_quadro(a,b)[0])-.001)(x,d),far,0.,.1)


def cais():
    """Quay walls and their paving from the shipyard to the lift, along the foot of the cliff."""
    f = Frame('Cais do Ginjal')
    line = [p for p in margem if -31. < p[0] < -4.9]
    for a,b in zip(line,line[1:]):
        (p,q), (r,s) = beside(a,.03), beside(b,.03)
        for z0,z1,mat in ((-.5,.1,'Sombra'),(.1,.4,'Muralha')):
            f.face([(p,q,rio(q)+z0),(r,s,rio(s)+z0),(r,s,rio(s)+z1),(p,q,rio(q)+z1)],mat)
    ribbon(f,line,.07,-.2,lambda x,d: rio(d)+.545,'Cantaria')
    ribbon(f,line,.07,.0701,lambda x,d: rio(d)+.545,'Cantaria')
    for a,b in zip(line,line[1:]):
        (p,q), (r,s) = beside(a,.07), beside(b,.07)
        f.face([(p,q,rio(q)+.4),(r,s,rio(s)+.4),(r,s,rio(s)+.545),(p,q,rio(q)+.545)],'Cantaria')
    ribbon(f,line,-.2,-1.05,lambda x,d: rio(d)+.53,'Cais')
    a = line[-1]                                                      # the last quay ends in a flight of steps
    for i in range(6):
        g = f.child(*beside(a,-.5),rio(a[1]),degrees(a[2]))
        g.box(.09+.16*i,0.,.18-.08*i,.17,1.14,.7,'Muralha')
        g.box(.09+.16*i,-.02,.54-.08*i,.18,1.16,.03,'Cantaria')
    for p in line[6::11]:                                             # bollards
        x, d = beside(p,-.12)
        f.tube((x,d,rio(d)+.53),(x,d,rio(d)+.65),.035,'Ferro',.05,n=7)


# --- The Tagus -------------------------------------------------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
rota = [(-2.3,-22.6,-17.,4.4,.85), (17.2,-1.6,46.,5.6,.7), (-13.4,-28.6,14.,2.5,.4), (-10.6,-19.4,172.,2.6,.6), (4.6,-33.,158.,2.,.45), (-17.6,-23.6,20.,1.6,.4), (12.2,1.6,35.,1.15,.35),
        (8.9,-26.6,40.,1.1,.6), (-4.6,-14.4,8.,.95,.5), (20.6,8.4,235.,.9,.5)]


def tejo_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('124a70')
    ramp.color_ramp.elements[1].color = color('2f79a4')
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
    # The sheet falls towards the bend but mirrors the sky as level water does.
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Queda'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Baixio','6fae9c'),('Vento','65b7e3')):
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
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',dict(dawn=.5,evening=1.3,dusk=.16).get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Espuma'),grain((3.2,3.2,1.),.2,.5)),lace.inputs[0])
    link(product(field('Espuma'),grain((6.5,6.5,1.),.24,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def esteiras(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rota:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.1*l-.2*(back+.24*l))/(.07+.03*back))**2)*np.exp(-back/(.8*l))*(s < .4*l)
        trail = np.exp(-(v/(.05+.07*l+.06*back))**2)*np.exp(-back/(1.2*l))*(s < -.4*l)
        out = np.maximum(out,power*np.maximum(.75*arms,trail))
    return out


def tejo():
    """The river with its tide, the wakes and the path of the sun."""
    tejo_material()
    rows = spaced((-82.,-58.,1.4),(-58.,-42.,.5),(-42.,-6.,.26),(-6.,24.,.4),(24.,58.,.9))
    t = np.linspace(-1.,1.,211)[:,None]
    X = np.array([lens.reach(d)+3. for d in rows])*t
    D = np.broadcast_to(rows,X.shape)
    w = inland(X,D)
    calm = np.interp(D,(-20.,20.,50.),(1.,.5,.15))
    Z = calm*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    wild = np.clip(.5+.9*bd._fractal(.5*X,.5*D,41,3),0.,1.)
    foam = .7*wild*np.exp(-(np.maximum(0.,-w-.05)/(.12+.22*wild))**2)*(X > -5.)
    a = radians(rumo)                                                          # the tide breaks on the pier of the bridge
    s, v = (X-torre[0])*cos(a)+(D-torre[1])*sin(a), (D-torre[1])*cos(a)-(X-torre[0])*sin(a)
    ring = np.hypot(np.maximum(np.abs(s)-.75,0.),np.maximum(np.abs(v)-1.5,0.))
    foam = np.maximum(foam,.9*np.exp(-((ring-.12)/.16)**2))
    foam = np.maximum(foam,.5*np.exp(-(s/.9)**2)*np.exp(-np.maximum(0.,v-1.5)/2.2)*(v > 1.4)*wild)
    foam = np.maximum(foam,esteiras(X,D))
    # Smooth lanes and rough patches, drawn out along the current.
    tide = bd._fractal(.07*X+.02*D,.42*D-.06*X,47,4)
    away = np.clip((D+4.)/50.,0.,1.)
    fields = dict(
        Espuma=np.clip(foam,0.,1.),
        Baixio=np.clip(.55*np.exp(-np.maximum(0.,-w)/1.5)*np.interp(X,(-6.,-3.),(.4,1.)),0.,1.),
        Vento=np.clip(.1+.55*np.clip(.5+1.3*tide,0.,1.)*(.35+.65*away)+.22*away,0.,.7),
        **{label:np.exp(-((X*np.array([lens.scale(d,rio(d)) for d in rows])-at)/(.8+.03*np.maximum(0.,-14.-D)))**2)*np.interp(D,(-70.,-26.,-8.,30.),(.3,.9,1.,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(rio(D)+Z).ravel()),1).tolist()]
    use = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= w[i:X.shape[0]-1+i,j:n-1+j] < 1.1
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh('Tejo',[points[k] for k in used],back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])
    slope = np.array([(rio(d+.2)-rio(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


# --- Cristo Rei ------------------------------------------------------------------------------

def figura(f, h):
    """The figure: a column of folds, wide sleeves on level arms, the head bowed a little towards the river. It looks towards -d."""
    vs, fs = [], []
    def skin(rings, lid=True, foot=False):
        n, k = len(rings[0]), len(vs)
        vs.extend(f.p(float(h*x),float(h*d),float(h*z)) for r in rings for x,d,z in r)
        m = len(rings)
        fs.extend((k+n*j+i,k+n*j+(i+1)%n,k+n*j+n+(i+1)%n,k+n*j+n+i) for j in range(m-1) for i in range(n))
        if lid:
            fs.append(tuple(range(k+n*m-n,k+n*m)))
        if foot:
            fs.append(tuple(range(k,k+n))[::-1])
    def ovo(x, d, z, a, b, c, n=16, m=10):
        skin([[(x+a*cos(p)*cos(2*pi*i/n),d+b*cos(p)*sin(2*pi*i/n),z+c*sin(p)) for i in range(n)] for p in (pi*((j+.5)/m-.5) for j in range(m))],True,True)
    n = 64
    zs, half, deep = zip(*((0.,.132,.112),(.05,.129,.109),(.16,.119,.1),(.3,.113,.094),(.45,.111,.089),(.57,.115,.087),(.66,.121,.085),(.73,.124,.08),(.775,.11,.072),(.803,.078,.058),(.826,.046,.044)))
    robe = []
    for j in range(38):
        z = .826*j/37
        a, b = np.interp(z,zs,half), np.interp(z,zs,deep)
        k = .03+.085*(1.-z/.826)**.8
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            r = 1.+k*(.62*sin(9*t+.9*sin(4.2*z+t))+.38*sin(17*t+2.6*z))
            ring.append((a*r*cos(t),b*r*sin(t),z))
        robe.append(ring)
    skin(robe,True,True)
    for s in (-1,1):                                                  # sleeves, wrists and open hands
        arm = []
        for j in range(17):
            u = .05+.36*j/16
            top, low = np.interp(u,(.05,.12,.25,.41),(.806,.806,.8,.797)), np.interp(u,(.05,.11,.15,.22,.31,.41),(.5,.575,.628,.662,.676,.672))
            y = np.interp(u,(.05,.2,.41),(.066,.05,.041))
            ring = []
            for i in range(20):
                t = 2*pi*i/20
                q = sin(t)
                fold = 1.+.16*sin(3.2*pi*(.5+.5*q)+9.*u)*abs(cos(t))
                ring.append((s*u,y*fold*np.sign(cos(t))*abs(cos(t))**.7*(1.-.25*max(0.,q)),(top+low)/2+(top-low)/2*q))
            arm.append(ring[::-1] if s < 0 else ring)
        skin(arm,True)
        hand = ((.395,.024,.024),(.42,.02,.021),(.44,.0165,.018),(.455,.0165,.02),(.47,.0145,.0245),(.485,.012,.0245),(.5,.0095,.021),(.515,.0075,.0165),(.528,.004,.008))
        skin([[(s*u,-.002+a*cos(2*pi*i/12)*s,.758+.05*(u-.44)+b*sin(2*pi*i/12)) for i in range(12)] for u,a,b in hand])
        skin([[(s*(.458+.03*t),-.012-.006*t+(.0065-.003*t)*cos(2*pi*i/7)*s,.772+.022*t+(.0065-.003*t)*sin(2*pi*i/7)) for i in range(7)] for t in (0.,.5,1.)])
    # Head and hair, the beard, the mantle over the left shoulder, the heart on the breast.
    ovo(0.,-.004,.838,.026,.028,.03)
    ovo(0.,-.016,.905,.036,.042,.054)
    ovo(0.,.008,.912,.044,.044,.052)
    for s in (-1,1):
        ovo(s*.035,.004,.872,.016,.028,.044)
    ovo(0.,.03,.862,.04,.022,.05)
    ovo(0.,-.04,.868,.022,.019,.03)
    ovo(0.,-.055,.903,.0055,.006,.014,8,6)
    ovo(0.,-.046,.926,.024,.012,.007,10,6)
    def front(x, z):
        a, b = np.interp(z,zs,half), np.interp(z,zs,deep)
        return -b*sqrt(max(.02,1.-(x/a)**2))
    for k in range(6):
        line = []
        for i in range(15):
            t = i/14
            z = .782-.012*k-(.3+.045*k)*t**1.25
            x = .088-.012*k-(.19-.012*k)*t
            line.append((x,front(x,z)-.004,z))
        skin([[(x+.0085*cos(2*pi*i/7),d+.0085*sin(2*pi*i/7)-.002,z) for i in range(7)] for x,d,z in line[::-1]],True,True)
    ovo(.006,-.094,.69,.013,.012,.015,10,6)
    mesh('Cristo Rei • figura',vs,fs,'Betão da figura',True)


def pedestal(f, h):
    """Four tapering piers that join in arches on all sides below the viewing terrace."""
    mat = 'Betão do monumento'
    z0, spring, top = .5, 6.25, 7.42
    def flare(z):
        return (1.-(z-z0)/(top-z0))**1.4
    outer = lambda z: (.8+.47*flare(z),.7+.42*flare(z))
    inner = lambda z: (.37+.15*flare(z),.31+.13*flare(z))
    def pier(z):
        (X,Y), (x,y) = outer(z), inner(z)
        w, l, e, c = X-x, Y-y, .05, .05
        return [(x,y),(X,y),(X,y+.28*l),(X-e,y+.35*l),(X-e,y+.65*l),(X,y+.72*l),(X,Y-c),(X-c,Y),(x+.72*w,Y),(x+.65*w,Y-e),(x+.35*w,Y-e),(x+.28*w,Y),(x,Y)]
    levels = [z0+(top-z0)*i/14 for i in range(15)]
    for sx in (-1,1):
        for sy in (-1,1):
            rings = [[(sx*x,sy*y,z) for x,y in pier(z)][::sx*sy] for z in levels]
            loft(f,rings,mat,False)
    # The arches. Each wall fills the gap between two piers above its curve.
    n = 14
    for side in range(4):
        across = side%2 == 0
        s = 1 if side < 2 else -1
        def at(t, z, r):
            """t runs from pier to pier, r from the inside (0) to the outside of the wall."""
            (X,Y), (x,y) = outer(z), inner(z)
            a, p, q = (x,y,Y) if across else (y,x,X)
            u, v = t*a, s*(p+(q-p)*r-(.02 if r else 0.))
            return (u,v,z) if across else (v,u,z)
        crown = 6.98 if across else 6.9
        ts = [-1.+2.*i/n for i in range(n+1)]
        zs = [spring+(crown-spring)*sqrt(max(0.,1.-t*t)) for t in ts]
        turn = (s < 0) == across
        for i in range(n):
            for r in (0.,1.):
                quad = [at(ts[i],zs[i],r),at(ts[i+1],zs[i+1],r),at(ts[i+1],top,r),at(ts[i],top,r)]
                f.face(quad if turn == (r == 1.) else quad[::-1],mat)
            quad = [at(ts[i],zs[i],0.),at(ts[i+1],zs[i+1],0.),at(ts[i+1],zs[i+1],1.),at(ts[i],zs[i],1.)]
            f.face(quad if turn else quad[::-1],mat)
    (X,Y) = outer(top)
    f.face([(-X,Y,top-.02),(X,Y,top-.02),(X,-Y,top-.02),(-X,-Y,top-.02)],mat)
    blocos(f,((top-.02,X,Y),(top+.1,X+.02,Y+.02),(top+.16,X+.13,Y+.13),(top+.3,X+.17,Y+.17),(top+.38,X+.17,Y+.17)),mat)
    # Parapet of the viewing terrace, a few visitors behind it, the block below the figure.
    a, b, t = X+.17, Y+.17, top+.38
    for x,d,w,l in ((0.,-b+.03,2*a,.06),(0.,b-.03,2*a,.06),(-a+.03,0.,.06,2*b),(a-.03,0.,.06,2*b)):
        f.box(x,d,t+.05,w,l,.1,mat)
    blocos(f,((t,.56,.5),(t+.2,.56,.5),(t+.2,.5,.44),(h-.1,.48,.42),(h-.1,.42,.36),(h,.41,.35)),mat)
    rng = Random(4)
    for i in range(16):
        x = -.86+1.72*i/15
        pessoa(f.child(x,-b+.13+.03*(i%2),t,rng.uniform(-40.,40.)),rng,.2)
    # The building at the foot, with the chapel behind the portal.
    blocos(f,((-.3,1.78,1.6),(.06,1.78,1.6),(.06,1.62,1.44),(.14,1.62,1.44),(.14,1.44,1.27),(.56,1.4,1.23),(.56,1.46,1.29),(.62,1.46,1.29)),mat)
    g = f.child(0.,-1.26)
    for x in (-.98,-.7,-.42,.42,.7,.98):
        panel(g,x,-.012,.36,.12,.26,vidros[3])
    panel(g,0.,-.014,.34,.42,.4,'Porta')
    panel(g,0.,-.02,.35,.34,.32,vidros[5])
    g.box(0.,-.08,.565,.62,.2,.03,'Cantaria')


def santuario():
    """The terrace of the sanctuary with the monument, lawns, olive trees and the High Cross that came from Fátima."""
    x, d = cristo
    f = Frame('Cristo Rei',x,d,.03,7.)                                # the figure looks due north
    pedestal(f,8.2)
    figura(f.child(0.,0.,8.2),2.8)
    # By night the piers stand in white light and the vaults below the terrace in blue.
    for sx in (-1,1):
        luz(f,'Cristo Rei • pilares',(1.9*sx,-3.,.3),150.,.3,'fff1da',(.7*sx,-.6,3.6),evening=.02,dawn=.2)
        luz(f,'Cristo Rei • figura',(2.6*sx,-3.4,6.4),190.,.25,'f3f1ff',(.3*sx,0.,9.7),evening=.02,dawn=.2)
    luz(f,'Cristo Rei • abóbada',(0.,-.1,3.2),120.,.3,'3a6cff',evening=0.,dawn=.1)
    luz(f,'Cristo Rei • abóbada',(0.,0.,6.1),60.,.2,'3a6cff',evening=0.,dawn=.1)
    luz(f,'Cristo Rei • lado',(4.4,.6,.4),120.,.3,'fff1da',(1.,0.,3.8),evening=0.,dawn=.2)


terraco = [(-5.2,-3.3),(-4.3,-3.95),(-1.7,-3.95),(-.5,-3.2),(0.,-1.4),(0.,2.2),(-.8,4.),(-4.9,4.3),(-5.5,3.),(-5.6,-1.8)]


def adro(rng):
    f = Frame('Adro do santuário')
    prism(f,terraco,-.9,.03,'Muralha','Lajedo')
    for a,b in zip(terraco,terraco[1:]+terraco[:1]):
        n = hypot(b[0]-a[0],b[1]-a[1])
        g = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(n*.5,.05,.11,n,.1,.18,'Cal')
        g.box(n*.5,.05,.215,n+.03,.14,.03,'Cantaria')
    for loop in ([(-5.2,-1.2),(-4.75,-2.7),(-4.35,-2.7),(-4.6,-1.),(-4.75,1.6),(-5.2,1.9)],[(-1.5,-3.),(-.75,-2.6),(-.35,-1.2),(-.8,-1.1),(-1.2,-2.3)],[(-.75,.2),(-.3,.2),(-.3,1.9),(-.9,2.9),(-1.1,2.6),(-.75,1.6)],[(-4.6,2.6),(-2.6,2.7),(-2.6,3.4),(-4.6,3.5)]):
        prism(f,loop,.03,.07,'Cantaria','Relva')
    for i in range(34):
        x, d = rng.uniform(-5.2,-.3), rng.uniform(-3.7,2.2)
        if abs(x-cristo[0]) > 1.95 or d < -1.75:
            pessoa(f.child(x,d,.03,rng.uniform(0.,360.)),rng,.19)
    for x,d,turn in ((-4.4,-3.25,0.),(-2.2,-3.3,0.),(-1.1,-3.05,-28.)):
        g = f.child(x,d,.03,turn)                                     # benches with a view of Lisbon
        g.box(0.,0.,.08,.42,.1,.03,'Carvalho')
        g.box(0.,0.,.04,.34,.07,.08,'Cantaria')
    g = f.child(-4.95,3.7,.03,7.)                                     # the High Cross
    g.box(0.,0.,.09,.6,.6,.18,'Cantaria')
    g.box(0.,0.,1.3,.11,.11,2.3,'Cruz')
    g.box(0.,0.,1.9,.98,.1,.11,'Cruz')


# --- The bridge ------------------------------------------------------------------------------

meio, ancora, fim = 36., -18., 54.             # midspan, anchorage and the end behind the viewer's right shoulder, along the bridge


def via(s):
    """Height of the roadway."""
    return -.5+.35*(1.-((s-meio)/meio)**2) if s > 0. else -.5


def cabo(s):
    top, low = 11., via(meio)+.42
    if s >= 0.:
        return low+(top-low)*((meio-s)/meio)**2
    t = s/ancora
    return top+(.05-top)*t-.7*sin(pi*t)


def carro(f, l, paint, van=False):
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
    for s in (-1,1):
        f.box(0.,s*.19*l,.06*l,.86*l,.05*l,.1*l,'Borracha')
        f.box(.5*l,s*.14*l,.17*l,.02*l,.09*l,.06*l,'Farol de carro')
        f.box(-.5*l,s*.15*l,.18*l,.02*l,.08*l,.05*l,'Farolim')


tintas = 'Branco','Preto','Cinza','Azul','Encarnado','Branco','Cinza escuro','Azul claro','Cinza','Amarelo','Verde'


def ponte(rng):
    """25 de Abril: the south tower with its crossed braces, the stiffening truss with rails inside, two cables and their hangers."""
    red = 'Vermelho da ponte'
    f = Frame('Ponte 25 de Abril',*torre,0.,rumo)
    water = rio(torre[1])
    half, deep = .96, .92
    # The pier, a cellular caisson that shows only its cap.
    loft(f,[[(a*x,b*y,z) for x,y in ((-1.,-.8),(-.8,-1.),(.8,-1.),(1.,-.8),(1.,.8),(.8,1.),(-.8,1.),(-1.,.8))] for z,a,b in ((water-.6,.92,1.72),(water+.55,.88,1.66),(water+.55,.96,1.74),(water+.72,.96,1.74))],'Pilar claro')
    foot, top = water+.72, 11.
    side = lambda z: 1.3-.3*(z-foot)/(top-foot)
    for s in (-1,1):                                                  # legs: a web between two flanges
        for x,w,l in ((-.2,.09,.34),(.2,.09,.34),(0.,.34,.22)):
            f.shape([(x+i*w*.5,s*side(z)+j*l*.5,z) for z in (foot,top) for j in (-1,1) for i in (-1,1)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),red)
        for i in range(17):
            z = foot+.3+(top-foot-.6)*i/16
            f.box(0.,s*side(z),z,.5,.35,.05,red)
        f.box(0.,s*side(foot),foot+.09,.72,.56,.18,red)
        f.box(0.,s*side(top),top+.05,.6,.44,.1,red)                   # saddle
        f.box(0.,s*side(top),top+.17,.42,.18,.16,red)
        f.lump(0.,s*side(top),top+.32,.06,.06,.08,'Luz vermelha',n=6)
    levels = foot+.25, via(0.)-deep-.24, via(0.)+.98, 3.3, 5.85, 8.4, top-.12
    for a,b in zip(levels,levels[1:]):
        if a == levels[1]:
            continue
        for x in (-.13,.13):
            for s in (-1,1):
                f.beam((x,-s*(side(a)-.12),a),(x,s*(side(b)-.12),b),.13,.07,red)
        f.box(0.,0.,(a+b)*.5,.36,.34,.34,red)
    for z in levels[1:]:
        f.box(0.,0.,z,.34,2.*side(z)-.2,.17,red)
    # Stiffening truss, cross beams and roadway.
    k = round(fim-ancora)
    for i in range(k):
        s = ancora+i
        z0, z1 = via(s), via(s+1.)
        for y in (-half,half):
            for h,w in ((-.13,.1),(-deep,.1)):
                f.shape([(s+u,y+j*w*.5,z+h+m*w*.5) for u,z in ((0.,z0),(1.,z1)) for m in (-1,1) for j in (-1,1)],((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),red)
            f.box(s,y,z0-(deep+.13)*.5,.06,.06,deep-.13,red)
            a, b = (z0-.17,z1-deep+.03) if i%2 else (z0-deep+.03,z1-.17)
            f.tube((s,y,a),(s+1.,y,b),.034,red,n=4)
        f.box(s,0.,z0-.16,.07,2*half,.1,red)
        f.box(s,0.,z0-deep,.07,2*half,.08,red)
        for y,w,h,mat in ((0.,2*half+.12,0.,'Tabuleiro'),(0.,1.3,-deep+.07,'Cinza escuro')):
            f.shape([(s+u,j*w*.5,z+h+m) for u,z in ((0.,z0),(1.,z1)) for m in (-.05,0.) for j in (-1,1)],((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(0,2,3,1),(4,5,7,6)),mat)
        for y,w,h,mat in ((half+.02,.05,.13,red),(-half-.02,.05,.13,red),(0.,.07,.09,'Pilar claro')):
            f.shape([(s+u,y+j*w*.5,z+m) for u,z in ((0.,z0),(1.,z1)) for m in (0.,h) for j in (-1,1)],((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),mat)
        for y in (-.63,-.33,.33,.63):                                # lane marks
            f.face([(s+u,y+j*.012,(z0 if u < .5 else z1)+.008) for u,j in ((.1,-1),(.55,-1),(.55,1),(.1,1))],'Branco')
    # Cables and hangers.
    for y in (-half-.02,half+.02):
        for a,b in ((ancora,0.),(0.,fim)):
            n = round((b-a)/1.5)
            pts = [(a+(b-a)*i/n,y,cabo(a+(b-a)*i/n)) for i in range(n+1)]
            f.line(pts,.062,red,n=6)
        for i in range(k+1):
            s = ancora+i
            z = cabo(s)
            if abs(s) > .6 and z > via(s)+.2:
                f.tube((s,y,via(s)),(s,y,z),.017,'Pendurais',n=3)
                if i%2 == 0:
                    f.lump(s,y,z+.075,.035,.035,.035,'Luz da ponte',n=5,bands=2)
    for i in range(round((fim-ancora)/2.6)):                          # lamps beside the roadway
        s = ancora+1.3+2.6*i
        for y in (-half,half):
            f.tube((s,y,via(s)),(s,y,via(s)+.52),.012,'Ferro',n=4)
            f.tube((s,y,via(s)+.52),(s,.8*y,via(s)+.56),.01,'Ferro',n=3)
            f.lump(s,.78*y,via(s)+.55,.05,.035,.024,'Luz da ponte',n=6,bands=2)
    # The anchorage in the edge of the plateau.
    g = f.child(ancora-1.6,0.,0.)
    loft(g,[[(x,y,z) for x,y,z in ((-1.3,-1.45,z),(1.7-.5*t,-1.45+.1*t,z),(1.7-.5*t,1.45-.1*t,z),(-1.3,1.45,z))] for z,t in ((-2.6,0.),(-.62,1.))],'Pilar claro')
    for y in (-1.12,1.12):
        g.shape([(x,y+j*.24,z) for x,z in ((-1.2,-.62),(1.3,-.62),(1.3,.1),(.2,.34),(-1.2,-.1)) for j in (-1,1)],((0,2,4,6,8),(9,7,5,3,1),(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,9,8),(8,9,1,0)),'Pilar')
    # Traffic. Everyone keeps to the right.
    for i in range(46):
        lane = rng.choice((.2,.48,.78))*rng.choice((-1,1))
        s = ancora+1.+(fim-ancora-2.)*(i+rng.uniform(.1,.9))/46
        g = f.child(s,lane,via(s)+.01,0. if lane < 0. else 180.)
        if rng.random() < .12:                                        # a coach or a lorry
            l, paint = rng.uniform(.85,1.05), rng.choice(('Branco','Azul','Verde','Amarelo'))
            g.box(0.,0.,.2,l,.2,.3,paint)
            g.box(.02,0.,.25,.94*l,.205,.1,'Vidro escuro')
            for y in (-1,1):
                g.box(.5*l,y*.07,.1,.015,.04,.03,'Farol de carro')
                g.box(-.5*l,y*.07,.1,.015,.04,.03,'Farolim')
        else:
            carro(g,.4,rng.choice(tintas),rng.random() < .25)
    # A Fertagus train on the lower deck.
    for i in range(4):
        s = -12.4+2.32*i
        g = f.child(s,-.32,via(s)-deep+.1)
        g.box(0.,0.,.25,2.24,.34,.42,'Cinza')
        g.box(0.,0.,.1,2.25,.35,.09,'Azul')
        for z in (.2,.34):
            for y in (-1,1):
                g.box(0.,y*.172,z,2.05,.008,.075,vidros[3])
    for s,watts in ((-9.,26.),(9.,30.),(20.,34.),(30.,34.)):
        luz(f,'Ponte • tabuleiro',(s,0.,via(s)+1.1),watts,.3,'ffcf94')
    for s in (-1,1):
        luz(f,'Ponte • torre',(1.9*s,-1.4,.4),170.,.3,'ff8a62',(0.,0.,6.6),evening=.03)
    luz(f,'Ponte • pilar',(-1.6,-2.8,water+1.),50.,.3,'ff9d72',(0.,0.,-2.6),evening=.03)


# --- People, trees and houses ----------------------------------------------------------------

stoffe = 'Encarnado','Azul','Amarelo','Turquesa','Rosa forte','Laranja','Lilás','Azul claro','Verde','Creme'


def pessoa(f, rng, h=.2):
    h *= rng.uniform(.88,1.1)
    cloth, legs = rng.choice(('Branco','Branco')+stoffe), rng.choice(('Azul escuro','Azul escuro','Creme','Porta','Azul'))
    skin, step = rng.choice(('Pele','Pele','Pele clara','Pele morena')), rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.06*h,s*step,0.),(s*.05*h,0.,.46*h),.05*h,legs,.06*h,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.12*h,cloth,.14*h,n=5)
    f.lump(0.,0.,.91*h,.08*h,.08*h,.095*h,skin,n=5,bands=2)
    f.lump(0.,.015*h,.95*h,.085*h,.085*h,.075*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Branco')),n=5,bands=2)


def pinheiro(x, d, h, rng, name='Crown clusters • pinheiros mansos', count=7, z=None):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f = Frame('Troncos',x,d,(chao(x,d) if z is None else z)-.05,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.42,.54), rng.uniform(.02,.14)*h
    fork = (lean*.5,0.,.55*h)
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


def arvore(x, d, h, rng, family='Oliveira', name='Crown clusters • oliveiras', count=5, z=None):
    """A round, open crown on a short trunk."""
    f = Frame('Troncos',x,d,(chao(x,d) if z is None else z)-.04,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.05*h,0.,.55*h),.05*h,'Casca',.03*h,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), .3*h*sqrt((i+.2)/count)
        s = h*rng.uniform(.22,.3)
        crown.spray(q*cos(a),q*sin(a),h*(.52+.28*(i+.5)/count),s,s,.8*s,'%s %d'%(family,rng.choice((1,2,3,4))),rng,n=6)
    crown.finish_crown(first)


def moita(x, d, r, rng, z=None, flower=None):
    """Lentisk and broom on the slope."""
    f = Frame('Crown clusters • mato',x,d,(chao(x,d) if z is None else z)-.1*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.4*r,r,r*rng.uniform(.7,1.),r*rng.uniform(.5,.8),'Mato %d'%rng.choice((1,2,2,3,4)),rng,n=6)
    if flower is not None:
        for i in range(5):
            a = 2.4*i+rng.random()
            f.lump(.6*r*cos(a),.6*r*sin(a),r*rng.uniform(.6,.95),.2*r,.2*r,.14*r,'Flor %d'%flower,rng,n=5,bands=2)
    f.finish_crown(first)


def telhado(f, w, l, h, rise, mat, kind='hip', over=.07):
    """Clay tiles over a plan centred on the frame, with a pale moulding below the eaves."""
    a, b = w*.5+over, l*.5+over
    f.box(0.,0.,h-.02,w+.7*over,l+.7*over,.06,'Beiral')
    c = [(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
    if kind == 'gable':
        p, q = ((-a,0.,h+rise),(a,0.,h+rise)) if w >= l else ((0.,-b,h+rise),(0.,b,h+rise))
    elif a >= b:
        p, q = (-max(.03,a-.8*b),0.,h+rise), (max(.03,a-.8*b),0.,h+rise)
    else:
        p, q = (0.,-max(.03,b-.8*a),h+rise), (0.,max(.03,b-.8*a),h+rise)
    wall = 'Cal velha' if kind == 'gable' else mat
    if w >= l:
        faces = ((c[0],c[1],q,p),mat), ((c[2],c[3],p,q),mat), ((c[1],c[2],q),wall), ((c[3],c[0],p),wall)
    else:
        faces = ((c[1],c[2],q,p),mat), ((c[3],c[0],p,q),mat), ((c[0],c[1],p),wall), ((c[2],c[3],q),wall)
    for face,m in faces:
        f.face(face,m)


paredes = 'Cal','Cal','Cal','Cal velha','Creme','Ocre','Rosa velho','Azul pálido','Cal','Verde água'


def casa(f, w, l, floors, wall, rng, h=.36, kind='hip', roof=None, shop=False, base=.6):
    """A town house, its front at d = 0 towards -d. Only the walls that can be seen get windows."""
    top = floors*h+.06
    f.box(0.,l*.5,top*.5-base*.5,w,l,top+base,wall)
    f.box(0.,-.006,.05-base*.5,w,.03,base+.12,'Cantaria')
    roof = roof or rng.choice(('Telha','Telha','Telha clara','Telha velha'))
    if kind == 'flat':
        f.box(0.,l*.5,top+.01,w-.12,l-.12,.03,'Tela')
        for x,d,a,b in ((0.,.03,w+.03,.08),(0.,l-.03,w+.03,.08),(-w*.5+.03,l*.5,.08,l),(w*.5-.03,l*.5,.08,l)):
            f.box(x,d,top+.07,a,b,.16,wall)
        f.box(rng.uniform(-.2,.2)*w,.66*l,top+.17,.32,.36,.32,'Cal velha')
        for _ in range(2):
            f.box(rng.uniform(-.36,.36)*w,rng.uniform(.25,.5)*l,top+.08,.12,.1,.11,'Chapa')
    else:
        telhado(f.child(0.,l*.5),w,l,top+.03,rng.uniform(.34,.42)*min(w,l),roof,kind)
        f.box(rng.uniform(-.3,.3)*w,rng.uniform(.35,.6)*l,top+.36*min(w,l)*.8+.1,.1,.12,.34,'Cal')
    shutter = rng.choice((None,None,'Verde escuro','Encarnado','Azul'))
    for x,d,a,m in ((0.,0.,0.,w),(w*.5,l*.5,90.,l),(-w*.5,l*.5,-90.,l)):
        e = f.child(x,d,0.,a)
        if not zugewandt(e):
            continue
        n = max(1,round((m-.1)/.36))
        door = rng.randrange(n)
        for j in range(floors):
            for i in range(n):
                u, z = ((i+.5)/n-.5)*(m-.08), (j+.56)*h
                if j == 0 and a == 0. and (shop or i == door):
                    if shop and i != door:
                        panel(e,u,-.024,.19,.27,.26,vidros[rng.choice((3,5,4))])
                        continue
                    panel(e,u,-.024,.16,.2,.32,'Cantaria')
                    panel(e,u,-.03,.145,.14,.28,rng.choice(('Porta','Verde escuro','Encarnado','Azul')))
                    continue
                tall = j == 1 and floors > 1 and a == 0.
                q = .24 if tall else .19
                panel(e,u,-.008,z-(.02 if tall else 0.),.18,q+.05,'Cantaria')
                panel(e,u,-.014,z-(.02 if tall else 0.),.125,q,vidro(rng))
                if shutter and rng.random() < .75:
                    for s in (-1,1):
                        panel(e,u+s*.118,-.018,z-(.02 if tall else 0.),.055,q,shutter)
                if tall and rng.random() < .55:
                    e.box(u,-.05,z-.16,.26,.1,.02,'Cantaria')
                    e.box(u,-.095,z-.1,.26,.012,.1,'Ferro')
        if shop and a == 0.:
            e.box(0.,-.1,.345,.92*m,.2,.03,rng.choice(('Encarnado','Verde','Amarelo','Branco','Azul')))
    return top


feitas = []                 # houses of our own as (x, d, radius)


def fila(name, a, b, l, floors, rng, *, gap=.02, kinds=('hip','hip','gable','flat'), walls=paredes, h=.36, w=(.95,1.6), shops=0., skip=0.):
    """A row of houses from a to b, their fronts to the right of that way, each on its own piece of the slope."""
    n, turn = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    s = 0.
    while s < n-.6*w[0]:
        m = min(rng.uniform(*w),n-s)
        if n-s-m < .6*w[0]:
            m = n-s
        x, d = a[0]+(s+.5*m)*cos(turn), a[1]+(s+.5*m)*sin(turn)
        s += m+gap
        if rng.random() < skip:
            continue
        f = Frame(name,x,d,0.,degrees(turn))
        z = [chao(*lugar(f,p*m*.5,q)) for p in (-1,1) for q in (0.,l)]
        g = f.child(0.,0.,min(z)+.35*(max(z)-min(z)))
        casa(g,m,l*rng.uniform(.92,1.05),rng.choice(floors),rng.choice(walls),rng,h,rng.choice(kinds),shop=rng.random() < shops,base=.4+max(z)-min(z))
        feitas.append((*lugar(f,0.,.5*l),.5*hypot(m,l)))


# --- Almada Velha ----------------------------------------------------------------------------

def virado(f, points):
    """The points of a face, turned so that it looks at the camera."""
    a, b, c = (f.p(*p) for p in points[:3])
    return points if (b-a).cross(c-a).dot(xyz(0.,-1.,.23)) > 0. else points[::-1]


def muro(f, a, b, h, rng, thick=.16, low=.7):
    """A battered wall with battlements. Its outside lies to the right of the way from a to b."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    mat = 'Pedra do castelo'
    g.shape([(x,d,z) for d,z in ((-.14,-low),(0.,h),(thick,h),(thick,-low)) for x in (0.,n)],((0,1,3,2),(2,3,5,4),(4,5,7,6),(0,2,4,6),(1,7,5,3)),mat)
    g.box(n*.5,-.015,h-.1,n,.05,.04,'Cantaria')
    k = max(2,round(n/.27))
    for i in range(k):
        x = (i+.5)*n/k
        g.box(x,.05,h+.07,.15,.11,.16,mat)
        if i%3 == 1:
            g.box(x+.1,-.075,.45*h,.035,.02,.17,'Sombra')


def torre_quadrada(f, w, h, rng):
    """A square tower with corbelled battlements."""
    mat = 'Pedra do castelo'
    blocos(f,((-.8,.55*w,.55*w),(h-.16,.5*w,.5*w),(h-.1,.56*w,.56*w),(h,.56*w,.56*w)),mat)
    for a in range(4):
        g = f.child(0.,0.,h,90.*a)
        for i in range(4):
            g.box((i-1.5)*.36*w,-.5*w,.07,.18*w,.1,.15,mat)
        panel(g,0.,-.535*w,-.55*h,.05,.2,'Sombra')


def castelo(rng):
    """The old fort above the river: walls on the edge of the cliff, two towers and the trees of its garden."""
    x, d = -8.,-4.
    f = Frame('Castelo de Almada',x,d,chao(x,d),3.)
    plan = [(-1.42,-1.2),(-.55,-1.62),(.7,-1.62),(1.42,-1.05),(1.42,1.05),(.55,1.6),(-1.2,1.55)]
    for a,b in zip(plan,plan[1:]+plan[:1]):
        muro(f,a,b,.92,rng)
    torre_quadrada(f.child(-1.3,-1.05),.72,1.5,rng)
    torre_quadrada(f.child(1.26,-.88),.62,1.32,rng)
    g = f.child(.25,.35,.02,-6.)
    casa(g,1.5,.8,2,'Cal',rng,.36,'hip','Telha')
    f.tube((-1.3,-1.05,1.5),(-1.3,-1.05,2.7),.018,'Inox',.012,n=5)
    p = lugar(f,-1.28,-1.05)
    tricolour('Castelo • bandeira',*p,chao(x,d)+2.68,.62,('2f7d4c','2f7d4c','c5322f','c5322f','c5322f'),.12,vertical=True)
    for a,b,h in ((-.75,.1,1.35),(-.2,-.75,1.05),(.55,-.7,1.15),(-.7,1.,1.5),(1.,.1,1.3)):
        arvore(*lugar(f,a,b),h,rng,'Plátano','Crown clusters • jardim do castelo',6)
    luz(f,'Castelo • muralha',(-.2,-3.4,.3),70.,.4,'ffd39a',(0.,-1.4,.5),evening=.02)
    feitas.append((x,d,2.1))


def cruz(f, x, d, z, h, mat='Cantaria'):
    f.box(x,d,z+.5*h,.12*h,.1*h,h,mat)
    f.box(x,d,z+.66*h,.62*h,.1*h,.13*h,mat)


def igreja(name, x, d, turn, rng, w=1.2, l=2.3, h=1.25, side=-1):
    """A whitewashed parish church: stone edges, a gable with its round window, one bell tower."""
    f = Frame(name,x,d,min(chao(x,d),chao(x,d+l)),turn)
    f.box(0.,l*.5,h*.5-.3,w,l,h+.6,'Cal')
    telhado(f.child(0.,l*.5+.05),w,l,h,.42*w,'Telha','gable',.05)
    f.prism([(-w*.56,-.6),(w*.56,-.6),(w*.56,h),(w*.3,h+.16),(0.,h+.46),(-w*.3,h+.16),(-w*.56,h)],-.05,.12,'Cal')
    for s in (-1,1):
        f.box(s*w*.53,-.07,h*.5-.3,.1,.06,h+.6,'Cantaria')
    f.box(0.,-.07,h-.02,w*1.16,.07,.06,'Cantaria')
    f.box(0.,-.07,.26,.34,.05,.56,'Cantaria')
    panel(f,0.,-.1,.23,.24,.48,'Verde escuro')
    panel(f,0.,-.066,.74,.24,.3,'Cantaria')
    panel(f,0.,-.072,.74,.16,.22,vidros[3])
    lathe(f.child(0.,-.06,h+.16),((0.,.1),(.001,.1)),'Cantaria',12)
    cruz(f,0.,0.,h+.44,.3)
    t = f.child(side*w*.78,.16)
    k = .56
    t.box(0.,0.,(h+.95)*.5-.3,k,k,h+1.55,'Cal')
    for a in range(4):
        g = t.child(0.,0.,0.,90.*a)
        for s in (-1,1):
            g.box(s*k*.46,-k*.5,(h+.95)*.5-.3,.07,.05,h+1.55,'Cantaria')
        panel(g,0.,-k*.5-.008,h+.62,.2,.36,'Sombra')
        g.box(0.,-k*.5,h+.3,k+.06,.06,.05,'Cantaria')
        g.box(0.,-k*.5,h+.95,k+.1,.08,.07,'Cantaria')
    loft(t,[[(r*k*u,r*k*v,z) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for z,r in ((h+.98,1.),(h+1.12,.86),(h+1.3,.5),(h+1.5,.12),(h+1.62,.05))],'Cal velha')
    cruz(t,0.,0.,h+1.6,.26,'Ferro')
    luz(f,name+' • luz',(.2,-1.5,.25),26.,.25,'ffcf8e',(0.,0.,1.),evening=.02)
    feitas.append((*lugar(f,0.,l*.5),.6*l))


def casa_da_cerca(rng):
    """The mansion on the edge of the cliff, white with stone corners, and its garden in terraces."""
    x, d = -5.95,-4.7
    f = Frame('Casa da Cerca',x,d,chao(x,d),4.)
    casa(f,1.15,.85,2,'Cal',rng,.42,'hip','Telha')
    f.box(.02,-.3,-.62,1.5,.62,1.3,'Muralha')
    f.box(.02,-.3,.04,1.46,.58,.02,'Relva')
    f.box(.02,-.6,.12,1.5,.05,.2,'Cal')
    f.box(.02,-.6,.23,1.54,.09,.03,'Cantaria')
    for i in range(5):
        g = f.child(-.56+.28*i,-.42,.05,name='Crown clusters • jardim da Cerca')
        g.lump(0.,0.,.07,.09,.08,.09,'Mato %d'%(2+i%2),rng,n=7)
        if i%2:
            g.lump(0.,-.03,.13,.07,.05,.04,'Flor %d'%(i//2),rng,n=6,bands=2)
    feitas.append((x,d+.4,.9))


def elevador():
    """The lift of Boca do Vento: a glazed shaft in a white frame, and the footbridge to the edge of the town."""
    x, d = -6.35,-7.55
    z0, z1 = rio(d)+.5, chao(x,-5.35)+.08
    f = Frame('Elevador da Boca do Vento',x,d,z0,6.)
    h = z1-z0
    f.box(0.,.24,h*.5+.2,.34,.16,h+.4,'Betão')
    f.box(0.,0.,.16,.8,.66,.32,'Betão')
    for i in range(12):                                               # panes between the rings
        z = .34+(h-.34)*(i+.5)/12
        for a in (0.,90.,-90.):
            g = f.child(0.,0.,0.,a)
            panel(g,0.,-.19,z,.33,(h-.34)/12-.03,'Vidro 4' if i in (6,7) else 'Vidro claro')
        f.box(0.,0.,z+(h-.34)/24,.43,.43,.035,'Branco')
    for a,b in ((-1,-1),(1,-1),(-1,1),(1,1)):
        f.box(.2*a,.2*b,h*.5+.2,.05,.05,h+.4,'Branco')
    f.box(0.,.02,.34+(h-.34)*.58,.3,.3,.4,vidros[5])
    f.box(0.,.06,h+.42,.62,.66,.1,'Branco')
    f.box(0.,.06,h+.55,.36,.4,.18,'Cinza')
    n = -5.3-d                                                        # the footbridge
    f.box(0.,.2+n*.5,h-.03,.36,n,.06,'Betão')
    f.box(0.,.2+n*.5,h-.12,.12,n,.14,'Branco')
    for s in (-1,1):
        for z in (.12,.24):
            f.tube((s*.17,.2,h+z),(s*.17,.2+n,h+z),.011,'Branco',n=4)
        for i in range(9):
            f.tube((s*.17,.2+n*i/8,h),(s*.17,.2+n*i/8,h+.24),.012,'Branco',n=4)
    rng = Random(12)
    for i in range(4):
        pessoa(f.child(rng.uniform(-.08,.08),.5+.4*i,h,rng.uniform(0.,360.)),rng,.2)
    luz(f,'Elevador • cabina',(0.,-1.3,h*.6),16.,.2,'fff0cc',(0.,0.,h*.55),evening=.05)


def largo_velho(rng):
    """The old town: tight rows on the plateau and down the slope towards Cacilhas."""
    for d,x0,x1,floors in ((-5.75,-13.2,-9.95,(2,2,3)),(-4.1,-14.6,-11.9,(2,3,3)),(-2.45,-15.4,-9.9,(2,3,3)),(-1.05,-15.8,-6.5,(2,3,3,4)),
                           (.7,-15.4,-8.3,(3,3,4)),(2.4,-15.,-6.4,(3,3,4,4)),(-7.3,-16.7,-14.3,(2,3))):
        fila('Almada Velha',(x0,d),(x1,d+rng.uniform(-.1,.25)),1.1,floors,rng,shops=.25)
    igreja('Igreja de Santiago',-10.85,-4.5,8.,rng)
    igreja('Seminário de São Paulo',-7.1,.62,4.,rng,1.05,1.9,1.15,1)
    for x,d,h in ((-10.4,-6.1,2.2),(-6.7,-2.1,2.4),(-11.7,.1,2.)):    # street lights that colour the walls at night
        luz(Frame('Candeeiros',x,d,chao(x,d)),'Almada Velha • rua',(0.,-.3,h),24.,.3,'ffc27c',evening=.06)


# --- The waterfront --------------------------------------------------------------------------

def mural(f, w, h, rng):
    """A painted front: bold sweeps of colour with a round form in front."""
    tones = rng.sample(('Turquesa','Amarelo','Rosa forte','Laranja','Azul','Lilás','Verde','Encarnado','Azul claro'),5)
    panel(f,0.,-.012,h*.5,w,h,tones[0])
    for k,mat in enumerate(tones[1:4]):
        base, slope = rng.uniform(.05,.55)*h, rng.uniform(-.3,.3)*h
        low = [(-w*.5+w*i/8,min(h,max(0.,base+slope*(i/8-.5)+.12*h*sin(1.1*i+2.*k)))) for i in range(9)]
        for (a,p),(b,q) in zip(low,low[1:]):
            t = .16*h
            f.face([(a,-.014-.002*k,p),(b,-.014-.002*k,q),(b,-.014-.002*k,min(h,q+t)),(a,-.014-.002*k,min(h,p+t))],mat)
    r, x = .3*h, rng.uniform(-.25,.25)*w
    f.face([(x+r*cos(2*pi*i/16),-.024,.52*h+r*sin(2*pi*i/16)) for i in range(16)],tones[4])
    f.face([(x+.55*r*cos(2*pi*i/16),-.027,.52*h+.55*r*sin(2*pi*i/16)) for i in range(16)],'Branco')
    f.face([(x+.25*r*cos(2*pi*i/12),-.03,.52*h+.25*r*sin(2*pi*i/12)) for i in range(12)],'Preto')


def armazem(f, w, l, floors, rng, painted=False, ruin=False):
    """One of the empty warehouses of the Cais do Ginjal."""
    h = .43
    top = floors*h+.08
    wall = rng.choice(('Reboco gasto','Cal velha','Reboco rosado','Ocre','Reboco gasto','Tijolo'))
    f.box(0.,l*.5,top*.5-.1,w,l,top+.2,wall)
    if ruin:
        f.box(0.,l*.5,top+.004,w-.16,l-.16,.012,'Sombra')
        for i in range(5):
            f.box((i-2.)*.2*w,.05,top+.04+.05*(i%2),.2*w,.1,.12+.1*(i%2),wall)
    else:
        telhado(f.child(0.,l*.5),w,l,top,.3*min(w,l),rng.choice(('Telha velha','Telha velha','Telha')),rng.choice(('hip','gable')),.04)
    if painted:
        mural(f,w-.04,top-.05,rng)
    n = max(2,round(w/.42))
    for j in range(floors):
        for i in range(n):
            x, z = ((i+.5)/n-.5)*(w-.1), (j+.52)*h
            if painted and (j or rng.random() < .5):
                continue
            if j == 0:
                mat = rng.choice(('Sombra','Porta','Verde escuro','Ferrugem','Chapa'))
                panel(f,x,-.034,.2,.25,.4,'Cantaria')
                panel(f,x,-.04,.185,.19,.35,mat)
            else:
                panel(f,x,-.01,z,.2,.27,'Cantaria')
                panel(f,x,-.016,z,.14,.21,rng.choice(('Sombra','Sombra','Tijolo',vidro(rng))))
    f.box(0.,-.02,floors*h,w,.05,.04,'Cantaria')


def ginjal(rng):
    """The long narrow quay with its warehouses, then the two restaurants that set their yellow tables on the edge."""
    line = [p for p in margem if -14.1 < p[0] < -8.9]
    i = 0
    while i < len(line)-4:
        n = min(rng.randrange(5,9),len(line)-1-i)
        a, b = beside(line[i],-1.1), beside(line[i+n],-1.1)
        w = hypot(b[0]-a[0],b[1]-a[1])
        x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
        f = Frame('Cais do Ginjal • armazéns',x,d,rio(d)+.53,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        k = i//5
        armazem(f,w-.03,1.3,rng.choice((2,2,3)),rng,k%3 == 1,k%5 == 3)
        i += n
    line = [p for p in margem if -8.8 < p[0] < -7.5]
    for p,wall in ((line[1],'Ocre'),(line[-2],'Cal')):
        x, d = beside(p,-1.15)
        f = Frame('Ponto Final',x,d,rio(d)+.53,degrees(p[2]))
        casa(f,.92,.95,2,wall,rng,.38,'hip','Telha',True)
    f = Frame('Ponto Final • mesas')
    line = [p for p in margem if -8.9 < p[0] < -5.6]
    for i,p in enumerate(line):
        x, d = beside(p,-.3 if i%2 else -.62)
        g = f.child(x,d,rio(d)+.53,degrees(p[2])+rng.uniform(-8.,8.))
        g.box(0.,0.,.13,.17,.13,.02,'Amarelo')
        g.box(0.,0.,.06,.03,.03,.12,'Amarelo')
        for s in (-1,1):
            g.box(s*.14,0.,.065,.07,.08,.02,'Amarelo')
            g.box(s*.172,0.,.12,.014,.08,.1,'Amarelo')
            if rng.random() < .7:
                pessoa(g.child(s*.14,0.,.0,90.*s),rng,.17)
        if i%4 == 1:
            g.tube((.0,.09,0.),(0.,.09,.36),.01,'Inox',n=4)
            lathe(g.child(0.,.09,.29),((0.,.19),(.09,.012)),'Creme',8)
    for i,p in enumerate(line[1::4]):
        x, d = beside(p,-.95)
        candeeiro(f.child(x,d,rio(d)+.53),.62)
    x, d = beside(line[len(line)//2],-.6)
    luz(f,'Ponto Final • luz',(x,d,rio(d)+1.5),26.,.25,'ffc98a',evening=.12)
    x, d = beside(margem[min(range(len(margem)),key=lambda i: abs(margem[i][0]+12.))],.9)
    luz(f,'Ginjal • luz',(x,d,rio(d)+1.7),46.,.3,'ffb976',(x,d+2.,rio(d)+1.),evening=.05)


def candeeiro(f, h=.6, arm=0.):
    f.tube((0.,0.,0.),(0.,0.,h),.013,'Ferro',.009,n=5)
    f.lump(arm,0.,h+.03,.035,.035,.04,'Lanterna',n=6,bands=2)


def jardim_do_rio(rng):
    """The lawn below the lift."""
    f = Frame('Jardim do Rio')
    line = [p for p in margem if -7.4 < p[0] < -4.95]
    ribbon(f,line,-1.05,-2.2,lambda x,d: rio(d)+.545,'Relva')
    for i,p in enumerate(line[1::2]):
        x, d = beside(p,-1.5-.35*(i%2))
        if abs(x+6.35) > .55:
            arvore(x,d,rng.uniform(.62,.85),rng,'Plátano','Crown clusters • Jardim do Rio',4,rio(d)+.54)
    for i in range(7):
        x, d = beside(rng.choice(line),rng.uniform(-1.9,-1.15))
        pessoa(f.child(x,d,rio(d)+.55,rng.uniform(0.,360.)),rng,.18)


def arealva(rng):
    """The ruined estate of Arealva on its own landing below the monument."""
    f = Frame('Quinta da Arealva')
    line = [p for p in margem if -3.75 < p[0] < -1.5]
    for a,b in zip(line,line[1:]):
        (p,q), (r,s) = beside(a,.05), beside(b,.05)
        f.face([(p,q,rio(q)-.5),(r,s,rio(s)-.5),(r,s,rio(s)+.44),(p,q,rio(q)+.44)],'Muralha')
    ribbon(f,line,.05,-.5,lambda x,d: rio(d)+.44,'Cais')
    for i,w,h in ((2,.8,.75),(5,.62,1.05),(8,.7,.6)):
        if i >= len(line):
            break
        x, d = beside(line[i],-.5)
        g = f.child(x,d,rio(d)+.4,degrees(line[i][2]))
        g.box(0.,.34,h*.5-.1,w,.62,h+.2,rng.choice(('Reboco gasto','Reboco rosado')))
        g.box(0.,.34,h+.003,w-.14,.48,.012,'Sombra')
        for k in range(3):
            g.box((k-1)*w*.33,.06,h+.05+.04*(k%2),w*.3,.12,.12+.08*(k%2),'Reboco gasto')
            panel(g,(k-1)*w*.3,-.008,.22,.13,.3,'Sombra')
            if h > .8:
                panel(g,(k-1)*w*.3,-.008,.74,.11,.2,'Sombra')


# --- Cacilhas and the shipyard ---------------------------------------------------------------

def casco(f, l, beam, h, mat, band='Branco', deck='Madeira', stern=.75, sheer=.22, low='Obra viva', boot=.2, rail=.8):
    """A hull along x, its bow towards +x: below the boot top, the side, a band below the edge of the deck."""
    n, last = 14, None
    for i in range(n+1):
        t = i/n
        bow, aft = max(0.,(t-.56)/.44), max(0.,(.16-t)/.16)
        b = max(.004,beam*.5*(1.-bow**2.4)*(1.-(1.-stern)*aft**1.6))
        w = max(.004,beam*.48*(1.-min(1.,max(0.,(t-.5)/.47))**1.8)*(1.-(1.-.7*stern)*aft**1.4))
        top = h*(1.+sheer*bow**1.6+.35*sheer*aft)
        ring = []
        for z,y,back in ((-.16*h,.86*w,.075),(boot*h,w,.06),(rail*top,w+.86*(b-w),.02),(top,b,0.)):
            ring.append((l*(t-.5)-back*l*bow**1.5,y,z))
        if last:
            for (a,p,z),(c,q,y),(e,r,v),(g,s,u),m in zip(last,ring,ring[1:],last[1:],(low,mat,band)):
                f.face([(a,-p,z),(c,-q,y),(e,-r,v),(g,-s,u)],m)
                f.face([(c,q,y),(a,p,z),(g,s,u),(e,r,v)],m)
            (a,p,z), (c,q,y) = last[3], ring[3]
            f.face([(a,-p*.96,z-.03*h),(c,-q*.96,y-.03*h),(c,q*.96,y-.03*h),(a,p*.96,z-.03*h)],deck)
        else:
            for (a,p,z),(c,q,y),m in zip(ring,ring[1:],(low,mat,band)):
                f.face([(a,p,z),(a,-p,z),(c,-q,y),(c,q,y)],m)
        last = ring


def conves(f, a, b, w, z, h, mat, rng, pane=.17, nose=.3, warm=True):
    """A deckhouse from x = a to b with a rounded front and a row of windows on the sides that can be seen."""
    loop = [(a,-w/2),(b-nose*w,-w/2),(b-.07*w,-.3*w),(b,0.),(b-.07*w,.3*w),(b-nose*w,w/2),(a,w/2)]
    prism(f,loop,z,z+h,mat)
    m = b-a-nose*w
    n = max(1,int(m/pane))
    for s,turn in ((-1,0.),(1,180.)):
        e = f.child(a+m*.5,s*w*.5,z,turn)
        if zugewandt(e):
            for i in range(n):
                panel(e,((i+.5)/n-.5)*(m-.04),-.006,.56*h,.7*m/n,.44*h,vidro(rng,warm))
    for p,q in zip(loop[1:5],loop[2:6]):
        k = hypot(q[0]-p[0],q[1]-p[1])
        e = f.child((p[0]+q[0])*.5,(p[1]+q[1])*.5,z,degrees(atan2(q[1]-p[1],q[0]-p[0])))
        if zugewandt(e):
            panel(e,0.,-.006,.58*h,.72*k,.44*h,vidro(rng,warm))


def guarda(f, loop, z, h, mat='Branco'):
    """A railing round a deck."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.22))
        for k in (.55,1.):
            f.tube((*a,z+k*h),(*b,z+k*h),.007,mat,n=3)
        for i in range(n):
            x, y = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
            f.tube((x,y,z),(x,y,z+h),.007,mat,n=3)


def cacilheiro(f, l, rng):
    """One of the orange river ferries: two closed decks, a sun deck, the bridge and a short funnel."""
    h, w = .095*l, .235*l
    casco(f,l,w,h,'Laranja','Branco','Cinza',.72,.24,'Azul escuro',.16)
    f.box(-.02*l,0.,.72*h,.86*l,1.015*w,.05*h,'Laranja escuro')
    z = .96*h
    conves(f,-.43*l,.35*l,.9*w,z,.082*l,'Branco',rng)
    z += .082*l
    prism(f,[(-.45*l,-.49*w),(.3*l,-.49*w),(.37*l,-.2*w),(.37*l,.2*w),(.3*l,.49*w),(-.45*l,.49*w)],z,z+.012*l,'Laranja')
    z += .012*l
    conves(f,-.37*l,.27*l,.8*w,z,.074*l,'Branco',rng)
    z += .074*l
    loop = [(-.4*l,-.44*w),(.26*l,-.44*w),(.31*l,-.18*w),(.31*l,.18*w),(.26*l,.44*w),(-.4*l,.44*w)]
    prism(f,loop,z,z+.01*l,'Laranja')
    z += .01*l
    guarda(f,loop,z,.03*l)
    conves(f,.1*l,.24*l,.5*w,z,.058*l,'Branco',rng,.1,.35)
    f.box(.165*l,0.,z+.062*l,.17*l,.56*w,.008*l,'Laranja')
    loft(f,[[(-.17*l+a*.045*l-t*.012*l,b*.13*w,z+t*.085*l) for a,b in ((-1.,-.6),(-.5,-1.),(.5,-1.),(1.,-.6),(1.,.6),(.5,1.),(-.5,1.),(-1.,.6))] for t in (0.,.7)],'Laranja')
    loft(f,[[(-.17*l+a*.045*l-t*.012*l,b*.13*w,z+t*.085*l) for a,b in ((-1.,-.6),(-.5,-1.),(.5,-1.),(1.,-.6),(1.,.6),(.5,1.),(-.5,1.),(-1.,.6))] for t in (.7,1.)],'Preto')
    f.tube((.12*l,0.,z+.06*l),(.1*l,0.,z+.16*l),.006*l,'Branco',.003*l,n=5)
    f.lump(.1*l,0.,z+.165*l,.009*l,.009*l,.009*l,'Luz branca',n=6,bands=2)
    for s,mat in ((-1,'Luz verde'),(1,'Luz vermelha')):
        f.lump(.2*l,s*.27*w,z+.05*l,.007*l,.007*l,.007*l,mat,n=5,bands=2)
        for i in range(3):
            f.tube(((-.33+.06*i)*l,s*.34*w,z+.012*l),((-.29+.06*i)*l,s*.34*w,z+.012*l),.011*l,'Branco',n=7)
    for i in range(11):
        pessoa(f.child(rng.uniform(-.36,.07)*l,rng.uniform(-.34,.34)*w,z,rng.uniform(0.,360.)),rng,.19)


def fragata(rng):
    """Dom Fernando II e Glória, the last of the sailing frigates, black and white with furled sails."""
    x, d = -19.35,-13.75
    f = Frame('Dom Fernando II e Glória',x,d,rio(d),16.)
    l, w, h = 4.3, .98, .62
    casco(f,l,w,h,'Preto','Preto','Madeira',.68,.2,'Obra viva',.24,.9)
    n = 14                                                            # the white strake with its gun ports
    for i in range(n):
        a, b = -.44+.86*i/n, -.44+.86*(i+1)/n
        def half(t):
            bow, aft = max(0.,(t+.5-.56)/.44), max(0.,(.16-t-.5)/.16)
            deck = w*.5*(1.-bow**2.4)*(1.-.32*aft**1.6)
            low = w*.48*(1.-min(1.,max(0.,t/.47))**1.8)*(1.-.52*aft**1.4)
            return low+.62*(deck-low)
        for p,q,e,m in ((a,b,.012,'Branco'),(a+.3*(b-a),a+.72*(b-a),.018,'Sombra')):
            u, v = (.56*h,.78*h) if m == 'Branco' else (.6*h,.74*h)
            f.face([(p*l,-half(p)-e,u),(q*l,-half(q)-e,u),(q*l,-half(q)-e-.01,v),(p*l,-half(p)-e-.01,v)],m)
    f.box(-.4*l,0.,h+.09,.17*l,.62*w,.16,'Preto')
    f.box(-.4*l,-.32*w,h+.09,.14*l,.01,.05,'Ocre')
    f.box(-.4*l,0.,h+.18,.18*l,.64*w,.03,'Ocre')
    for i in range(3):
        panel(f.child(-.47*l,-.33*w,h+.09),.05*l*i,-.006,0.,.05,.07,vidros[4])
    f.tube((.46*l,0.,h*1.1),(.74*l,0.,h*1.1+.42),.032,'Carvalho',.014,n=6)
    tops = []
    for x0,tall,reach in ((-.3,3.1,.62),(.0,4.1,.86),(.27,3.8,.8)):
        x0 *= l
        f.tube((x0,0.,h*.6),(x0-.03*tall,0.,.62*tall),.05,'Ocre',.036,n=7)
        f.tube((x0-.03*tall,0.,.6*tall),(x0-.045*tall,0.,tall),.03,'Carvalho',.013,n=6)
        f.box(x0-.02*tall,0.,.5*tall,.22,.3,.03,'Preto')
        tops.append((x0-.045*tall,0.,tall))
        for k,(z,r) in enumerate(((.36,1.),(.56,.8),(.74,.6),(.88,.42))):
            y, m = z*tall, r*reach
            a = radians(63.)                                          # braced hard round, so that they show from the river
            p, q = (x0-.03*tall-m*sin(a),-m*cos(a),y), (x0-.03*tall+m*sin(a),m*cos(a),y)
            f.tube(p,q,.02,'Carvalho',n=5)
            f.tube(tuple(.9*u+.1*v for u,v in zip(p,q)),tuple(.1*u+.9*v for u,v in zip(p,q)),(.034,.032,.028,.022)[k],'Vela crua',n=6)
        for s in (-1,1):
            for k in range(4):
                f.tube((x0+(k-1.5)*.09-.05,s*w*.47,h*.95),(x0-.02*tall,s*.05,.5*tall),.006,'Preto',n=3)
            for k in range(5):
                t = .15+.15*k
                f.tube((x0+(-.135-.05)*(1-t)-.02*tall*t,s*(w*.47*(1-t)+.05*t),h*.95+(.5*tall-h*.95)*t),(x0+(.135-.05)*(1-t)-.02*tall*t,s*(w*.47*(1-t)+.05*t),h*.95+(.5*tall-h*.95)*t),.005,'Preto',n=3)
    stays = [(.74*l,0.,h*1.1+.42)]+tops[::-1]+[(-.49*l,0.,h+.15)]
    for a,b in zip(stays,stays[1:]):
        f.tube(a,b,.006,'Preto',n=3)
    for t in (.62,.8):
        f.tube((.46*l+.28*l*(t-.3),0.,h*1.1+.42*(t-.3)*1.4),(tops[2][0],0.,t*tops[2][2]),.006,'Preto',n=3)
    f.tube((-.48*l,0.,h+.1),(-.56*l,0.,h+.75),.014,'Carvalho',n=5)
    p = lugar(f,-.56*l,0.)
    tricolour('Fragata • bandeira',*p,rio(d)+h+.74,.44,('2f7d4c','2f7d4c','c5322f','c5322f','c5322f'),.3,vertical=True)
    luz(f,'Fragata • luz',(.3,-2.4,.5),44.,.3,'ffdcae',(0.,0.,1.2),evening=.03)


def terminal(rng):
    """The ferry terminal of Cacilhas with its pontoon, the red lighthouse and the square behind."""
    d = -11.2
    f = Frame('Terminal de Cacilhas',-15.5,d,rio(d)+.53,3.)
    f.box(0.,1.25,.26,2.3,.8,.52,'Branco')
    for i in range(9):
        panel(f,(i-4.)*.245,.842,.26,.21,.36,vidros[(i*3)%6])
    for i in range(10):                                               # a roof in shallow waves
        a, b = -1.3+2.6*i/10, -1.3+2.6*(i+1)/10
        u, v = .6+.05*sin(1.9*i), .6+.05*sin(1.9*(i+1))
        f.shape([(x,y,z+h) for x,z in ((a,u),(b,v)) for y in (.62,1.8) for h in (0.,.04)],((0,4,5,1),(1,5,7,3),(6,2,3,7),(4,6,7,5),(2,0,1,3)),'Laranja')
    f.box(0.,-1.05,-.47,2.5,.62,.3,'Cinza escuro')                    # the pontoon and its gangway
    f.box(0.,-1.05,-.31,2.52,.64,.03,'Amarelo')
    f.box(0.,-1.05,.12,2.3,.56,.04,'Branco')
    for x in (-1.05,-.35,.35,1.05):
        f.tube((x,-1.05,-.3),(x,-1.05,.12),.02,'Inox',n=5)
    for s in (-1,1):
        f.shape([(s*.5+i*.13,y,z+h) for y,z in ((-.8,-.3),(.12,.02)) for i in (-1,1) for h in (0.,.05)],((0,2,3,1),(1,3,7,5),(5,7,6,4),(4,6,2,0),(0,1,5,4),(2,6,7,3)),'Inox')
    cacilheiro(Frame('Cacilheiro no cais',-15.2,-13.05,rio(-13.),183.),3.2,rng)
    p = min(margem,key=lambda p: abs(p[0]+13.9))
    x, d = beside(p,-.45)
    g = Frame('Farol de Cacilhas',x,d,rio(d)+.53)
    lathe(g,((0.,.24),(.12,.24),(.12,.17),(.95,.125),(.95,.2),(1.,.2)),'Encarnado',12)
    lathe(g.child(0.,0.,1.),((0.,.09),(.2,.09)),'Lanterna',10)
    lathe(g.child(0.,0.,1.2),((0.,.14),(.05,.12),(.15,.02),(.24,.008)),'Encarnado',12)
    guarda(g,[(.19*cos(pi*i/4),.19*sin(pi*i/4)) for i in range(8)],1.,.1,'Encarnado')
    luz(g,'Farol de Cacilhas',(0.,-.5,1.2),12.,.1,'ffdd9a',evening=.05)


def pavimento(name, x0, x1, d0, d1, mat, lift=.03, step=.8, holes=()):
    """Paving that follows the ground, with openings left for docks."""
    f = Frame(name)
    xs, ds = spaced((x0,x1,step)).tolist(), spaced((d0,d1,step)).tolist()
    for a,b in zip(xs,xs[1:]):
        for c,e in zip(ds,ds[1:]):
            if any(p < (a+b)*.5 < q and r < (c+e)*.5 < s for p,q,r,s in holes):
                continue
            f.face([(x,d,rio(d)+.5+lift) for x,d in ((a,c),(b,c),(b,e),(a,e))],mat)


def letras(f, text, x, z, h, mat, d=0.):
    """Block letters on a wall, centred on x."""
    font = dict(L=[(0,1,0,0),(0,0,.6,0)],I=[(0,0,0,1)],S=[(.6,1,0,1),(0,1,0,.5),(0,.5,.6,.5),(.6,.5,.6,0),(.6,0,0,0)],
                N=[(0,0,0,1),(0,1,.6,0),(.6,0,.6,1)],A=[(0,0,.3,1),(.3,1,.6,0),(.1,.36,.5,.36)],V=[(0,1,.3,0),(.3,0,.6,1)],E=[(.6,1,0,1),(0,1,0,0),(0,0,.6,0),(0,.5,.5,.5)])
    wide = [0. if c == 'I' else .6 for c in text]
    at = x-(sum(wide)+.42*(len(text)-1))*h*.5
    for c,w in zip(text,wide):
        for j,(a,b,p,q) in enumerate(font[c]):
            n = hypot(p-a,q-b)
            s, t = (p-a)/n*.09, (q-b)/n*.09
            f.face([(at+u*h,d-.003*j,z+v*h) for u,v in ((a-s+t,b-t-s),(p+s+t,q+t-s),(p+s-t,q+t+s),(a-s-t,b-t+s))],mat)
        at += (w+.42)*h


def lisnave(rng):
    """The silent shipyard of Margueira: the great dock with its red portal crane, sheds and two jib cranes."""
    (x0,x1), (d0,d1) = doca
    pavimento('Lisnave • terrapleno',-25.6,-13.8,-.8,10.4,'Betão',.03,.8,((x0,x1,d0,d1),))
    f = Frame('Lisnave • doca')
    ds = np.linspace(d0,d1,13).tolist()
    for a,b in zip(ds,ds[1:]):                                        # stepped walls and still water
        f.face([(x0,b,rio(b)-.3),(x0,a,rio(a)-.3),(x0,a,rio(a)+.54),(x0,b,rio(b)+.54)][::-1],'Muralha')
        f.face([(x1,a,rio(a)-.3),(x1,b,rio(b)-.3),(x1,b,rio(b)+.54),(x1,a,rio(a)+.54)][::-1],'Muralha')
        f.face([(x0,a,rio(a)+.06),(x1,a,rio(a)+.06),(x1,b,rio(b)+.06),(x0,b,rio(b)+.06)],'Água da doca')
        for x in (x0-.12,x1+.12):
            f.face([(x-.12,a,rio(a)+.545),(x+.12,a,rio(a)+.545),(x+.12,b,rio(b)+.545),(x-.12,b,rio(b)+.545)],'Amarelo' if ds.index(a)%2 else 'Cais')
    f.face([(x0,d1,rio(d1)-.3),(x1,d1,rio(d1)-.3),(x1,d1,rio(d1)+.54),(x0,d1,rio(d1)+.54)],'Muralha')
    # The portal: twin girders on two pairs of legs, high enough to lift the bow of a tanker.
    d, h, red = 4.2, 6.9, 'Vermelho Lisnave'
    g = Frame('Lisnave • pórtico',-18.3,d,rio(d)+.53,-4.)
    a = 2.95
    for s in (-1,1):
        for y in (-1,1):
            g.beam((s*a,y*.95,.3),(s*(a-.1),y*.26,h-.5),.3,.26,red)
            g.box(s*a,y*.95,.16,.36,.62,.26,'Cinza escuro')
        g.box(s*a,0.,.42,.26,2.1,.22,red)
        g.box(s*(a-.045),0.,h*.5,.2,1.12,.16,red)
        g.beam((s*a,-.9,.5),(s*(a-.045),.55,h*.5),.1,.1,red)
        g.beam((s*a,.9,.5),(s*(a-.045),-.55,h*.5),.1,.1,red)
    for y in (-.3,.3):
        g.box(0.,y,h-.22,2*a+1.5,.24,.66,red)
        g.box(0.,y,h+.13,2*a+1.52,.3,.05,'Cinza')
    letras(g,'LISNAVE',0.,h-.42,.4,'Branco',-.432)
    g.box(1.2,0.,h+.32,.95,.72,.34,'Branco')
    g.box(1.2,0.,h+.52,1.,.76,.05,red)
    g.box(-1.6,0.,h+.28,.6,.62,.26,'Cinza')
    for x in (1.,1.4):
        g.tube((x,0.,h-.5),(x,0.,3.6),.012,'Ferro',n=4)
    g.box(1.2,0.,3.5,.55,.16,.18,'Amarelo')
    g.box(-2.2,-.2,h-.72,.4,.4,.34,vidros[3])
    for x in (-a-.7,0.,a+.7):
        g.lump(x,-.3,h+.24,.07,.07,.08,'Luz vermelha',n=6)
    guarda(g,[(-a-.7,-.42),(a+.7,-.42)],h+.15,.16,'Branco')
    luz(g,'Lisnave • pórtico',(0.,-3.6,1.4),150.,.4,'ffb08a',(0.,0.,5.2),evening=.03)
    # Sheds with rusty roofs.
    for x,d,w,l,h in ((-23.3,1.4,2.6,4.6,1.5),(-14.6,2.2,1.9,4.2,1.3),(-14.8,7.4,2.2,2.6,1.1)):
        g = Frame('Lisnave • naves',x,d,rio(d)+.45)
        g.box(0.,l*.5,h*.5,w,l,h,'Chapa')
        g.prism([(-w*.5,h),(w*.5,h),(w*.5,h+.08),(0.,h+.42),(-w*.5,h+.08)],l*.5,l,'Ferrugem')
        n = round(w/.4)
        for i in range(n):
            panel(g,((i+.5)/n-.5)*w,-.01,.72*h,.26,.24,vidros[(5*i)%3])
        for i in (-1,1):
            panel(g,i*w*.23,-.012,.27*h,.36*w,.52*h,'Azul' if i < 0 else 'Ferrugem')
    for x,d,turn,mat in ((-21.6,2.6,.5,'3c6e8f'),(-15.3,1.,2.4,'c9a23a')):
        bd.put(bd.crane(3.7,'harbour',tone=mat),'Lisnave • guindaste',x,d,rio(d)+.52,turn)


def cacilhas(rng):
    """The square by the ferries and the streets behind it, on the low ground at the river."""
    pavimento('Cacilhas • largo',-25.6,-13.4,-10.4,-8.4,'Calçada',.035,.66)
    for d,x0,x1,floors in ((-8.35,-24.,-14.9,(3,3,4,4)),(-6.2,-24.,-17.2,(2,3,3,4)),(-4.1,-24.,-17.6,(2,3,3)),(-2.2,-24.,-21.4,(2,3))):
        fila('Cacilhas',(x0,d),(x1,d),1.15,floors,rng,shops=.6 if d < -8. else .1)
    f = Frame('Cacilhas • candeeiros')
    for i in range(11):
        x = -23.4+.84*i
        candeeiro(f.child(x,-9.95,rio(-9.95)+.54),.66)
        if i%2:
            palmeira(x+.4,-9.15,rng.uniform(1.1,1.5),rng,rio(-9.15)+.53)
    for i in range(26):
        d = rng.uniform(-10.9,-8.7)
        pessoa(f.child(rng.uniform(-22.8,-14.2),d,rio(d)+.545,rng.uniform(0.,360.)),rng,.19)
    # A tram of the south bank at its last stop.
    for i in range(4):
        g = f.child(-20.6+.74*i,-9.5,rio(-9.5)+.55)
        g.box(0.,0.,.2,.72,.26,.3,'Branco')
        g.box(0.,0.,.07,.73,.28,.07,'Azul')
        g.box(0.,0.,.24,.62,.274,.14,vidros[4])
        g.box(0.,0.,.37,.5,.2,.05,'Cinza escuro')
    for i in range(7):
        carro(f.child(-23.+1.35*i+rng.uniform(-.2,.2),-8.85,rio(-8.85)+.54,0. if i%2 else 180.),.42,rng.choice(tintas))
    for x in (-21.6,-17.6):
        luz(f,'Cacilhas • largo',(x,-10.3,rio(-10.)+2.),42.,.35,'ffc684',evening=.07)


def palmeira(x, d, h, rng, z=None):
    """A Canary palm: a stout trunk under a round head of arching fronds."""
    f = Frame('Troncos',x,d,(chao(x,d) if z is None else z)-.03,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(0.,0.,.74*h),.045*h**.7,'Casca',.04*h**.7,n=7)
    g = f.child(0.,0.,.74*h,name='Crown clusters • palmeiras')
    first = len(g.parts.faces)
    for i in range(17):
        a, lift = 2.39996*i, .8-1.25*(i/17.)
        r, mat = .42*h*rng.uniform(.85,1.1), 'Palma %d'%rng.choice((1,2,3,3,4))
        spine = [(r*t*cos(a)*cos(lift*.7),r*t*sin(a)*cos(lift*.7),r*(t*sin(lift)+.2*t-.75*t*t)) for t in (0.,.3,.6,.85,1.)]
        for k,(p,q) in enumerate(zip(spine,spine[1:])):
            u, v = (.05,.1,.085,.05,.006)[k]*h, (.05,.1,.085,.05,.006)[k+1]*h
            s, c = -sin(a), cos(a)
            for m in (-1,1):
                quad = [p,q,(q[0]+m*s*v,q[1]+m*c*v,q[2]-.45*v),(p[0]+m*s*u,p[1]+m*c*u,p[2]-.45*u)]
                g.face(quad if m < 0 else quad[::-1],mat)
    g.finish_crown(first)


# --- On the river ----------------------------------------------------------------------------

def pano(f, a, b, c, belly, mat, stripe=None, n=5):
    """A sail between tack, clew and head, filled by the wind."""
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
            f.face(virado(f,quad[:3] if j == n-1 else quad),stripe if stripe and j == 1 else mat)


def veleiro(f, l, band, wind=1., spinnaker=None):
    """A yacht heeling a little under full sail."""
    casco(f,l,.29*l,.13*l,'Branco',band,'Madeira',.8,.3,'Obra viva',.18)
    conves(f,-.1*l,.24*l,.17*l,.12*l,.055*l,'Branco',Random(3),.09*l,.5,False)
    m = 1.34*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Inox',.006*l,n=5)
    f.tube((.08*l,0.,.24*l),(-.42*l,.08*l*wind,.26*l),.01*l,'Inox',n=5)
    pano(f,(.06*l,0.,.27*l),(-.41*l,.08*l*wind,.29*l),(.07*l,0.,.985*m),(0.,.1*l*wind,0.),'Branco',band)
    pano(f,(.5*l,0.,.19*l),(.0,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.1*l*wind,0.),spinnaker or 'Branco')
    f.tube((.51*l,0.,.17*l),(.08*l,0.,.93*m),.003*l,'Inox',n=3)
    for x in (-.3,-.38):
        pessoa(f.child(x*l,-.05*l*wind,.12*l,90.),Random(round(100*l)),.16)


def varino(f, l):
    """A cargo barge of the Tagus: a high painted bow, a raking mast, tanned sails."""
    casco(f,l,.27*l,.12*l,'Preto','Verde','Madeira',.72,1.05,'Obra viva',.3,.74)
    for i,mat in enumerate(('Encarnado','Amarelo','Azul claro','Branco')):
        f.box((.26-.075*i)*l,-.125*l+.012*i*l*0.,.1*l,.045*l,.012*l,.028*l,mat)
    f.box(-.3*l,0.,.13*l,.2*l,.16*l,.06*l,'Encarnado')
    f.tube((.12*l,0.,.05*l),(-.02*l,0.,1.02*l),.015*l,'Carvalho',.008*l,n=6)
    f.tube((.08*l,.01*l,.27*l),(-.44*l,.1*l,.27*l),.009*l,'Carvalho',n=5)
    f.tube((.03*l,.01*l,.74*l),(-.36*l,.08*l,1.*l),.008*l,'Carvalho',n=5)
    pano(f,(.07*l,0.,.28*l),(-.43*l,.09*l,.29*l),(-.34*l,.07*l,.97*l),(0.,.09*l,0.),'Vela tinta')
    pano(f,(.07*l,0.,.28*l),(-.34*l,.07*l,.97*l),(.03*l,0.,.75*l),(0.,.06*l,0.),'Vela tinta')
    pano(f,(.53*l,0.,.27*l),(.1*l,.12*l,.23*l),(0.,0.,.88*l),(0.,.09*l,0.),'Vela crua')
    f.tube((.54*l,0.,.27*l),(-.02*l,0.,.99*l),.004*l,'Preto',n=3)
    pessoa(f.child(-.4*l,0.,.12*l,-90.),Random(5),.17)


def porta_contentores(f, l, rng):
    """A container ship on her way out."""
    w, h = .155*l, .085*l
    casco(f,l,w,h,'Azul escuro','Azul escuro','Cinza escuro',.86,.3,'Obra viva',.3)
    z = .96*h
    tones = 'Encarnado','Azul','Verde','Laranja','Cinza','Azul claro','Ferrugem','Branco','Amarelo'
    for i in range(9):
        x = (-.2+.066*i)*l
        rows, tiers = (3 if i > 7 else 4), rng.choice((2,3,3,4)) if i < 8 else 2
        for j in range(rows):
            for k in range(max(1,tiers-(rng.random() < .3))):
                f.box(x,(j-(rows-1)*.5)*.225*w,z+(k+.5)*.0215*l,.061*l,.215*w,.0205*l,rng.choice(tones))
    f.box(-.33*l,0.,z+.09*l,.075*l,.86*w,.18*l,'Branco')
    e = f.child(-.33*l,0.,z)
    for s,turn in ((-1,0.),(1,180.)):
        g = e.child(0.,s*.43*w,0.,turn)
        if zugewandt(g):
            for j in range(6):
                for i in range(4):
                    panel(g,(i-1.5)*.017*l,-.006,(.02+.024*j)*l,.011*l,.012*l,vidro(rng,True))
    for s in (-1,1):
        g = e.child(s*.0375*l,0.,0.,90.*s)
        if zugewandt(g):
            for j in range(6):
                for i in range(5):
                    panel(g,(i-2)*.16*w,-.006,(.02+.024*j)*l,.1*w,.012*l,vidro(rng,True))
    f.box(-.325*l,0.,z+.172*l,.055*l,1.06*w,.018*l,'Branco')
    f.box(-.32*l,0.,z+.172*l,.057*l,1.02*w,.009*l,'Vidro escuro')
    f.box(-.41*l,0.,z+.07*l,.04*l,.3*w,.14*l,'Encarnado')
    f.box(-.41*l,0.,z+.147*l,.042*l,.32*w,.02*l,'Preto')
    f.tube((-.33*l,0.,z+.18*l),(-.33*l,0.,z+.24*l),.004*l,'Branco',n=5)
    for x,y in ((-.33,.245),(.46,.09)):
        f.lump(x*l,0.,z+y*l,.006*l,.006*l,.006*l,'Luz branca',n=6,bands=2)
    f.tube((.46*l,0.,z),(.46*l,0.,z+.09*l),.004*l,'Branco',n=5)


def lancha(f, l, mat, rng):
    """A small open boat with an angler or two."""
    casco(f,l,.34*l,.13*l,mat,'Branco','Madeira',.8,.4,'Obra viva',.2)
    f.box(.02*l,0.,.17*l,.2*l,.2*l,.12*l,'Branco')
    f.box(.05*l,0.,.21*l,.15*l,.205*l,.05*l,'Vidro escuro')
    f.box(-.48*l,0.,.13*l,.05*l,.06*l,.13*l,'Cinza escuro')
    pessoa(f.child(-.26*l,.04*l,.1*l,rng.uniform(0.,360.)),rng,.18)


def gaivota(x, d, z, turn, span=.42, bank=.0):
    f = Frame('Gaivotas',x,d,z,turn)
    f.tube((-.16*span,0.,0.),(.2*span,0.,.01*span),.05*span,'Branco',.03*span,n=5)
    for s in (-1,1):
        a, b, c = (.06*span,0.,.02*span), (.1*span,s*.26*span,(.13+s*bank)*span), (-.06*span,s*.52*span,(.05+s*2.*bank)*span)
        p, q = (-.1*span,0.,.02*span), (-.05*span,s*.26*span,(.12+s*bank)*span)
        f.face(virado(f,[a,b,q,p]),'Branco')
        f.face(virado(f,[b,c,q]),'Cinza')


def barcos(rng):
    """Everything under way. The wakes are drawn by the river from the same list."""
    def at(i, name):
        x, d, turn, l, _ = rota[i]
        return Frame(name,x,d,rio(d),turn), l
    f, l = at(0,'Cacilheiro')
    cacilheiro(f,l,rng)
    f, l = at(1,'Porta-contentores')
    porta_contentores(f,l,rng)
    f, l = at(2,'Varino')
    varino(f,l)
    f, l = at(3,'Cacilheiro distante')
    cacilheiro(f,l,rng)
    for i,band,wind in ((4,'Azul',1.),(5,'Encarnado',-1.),(6,'Turquesa',1.)):
        f, l = at(i,'Veleiros')
        veleiro(f,l,band,wind,'Laranja' if i == 5 else None)
    for i,mat in ((7,'Azul claro'),(8,'Encarnado'),(9,'Verde')):
        f, l = at(i,'Lanchas')
        lancha(f,l,mat,rng)
    for x,d,z,turn,bank in ((-7.4,-20.,1.6,20.,.1),(-6.6,-19.4,2.,35.,-.06),(-8.3,-20.6,2.3,10.,.05),(1.9,-22.,.2,150.,.1),(2.8,-22.6,-.2,170.,-.08),(-13.,-16.,-.6,30.,.08),(12.6,-20.,3.4,200.,.05),(13.6,-20.8,3.9,190.,-.05)):
        gaivota(x,d,z,turn,.5,bank)


# --- Planting --------------------------------------------------------------------------------

def longe_da_ponte(x, d):
    """Distance from the axis of the bridge."""
    a = radians(rumo)
    return abs((d-torre[1])*cos(a)-(x-torre[0])*sin(a))


def vegetacao(rng):
    """Umbrella pines round the sanctuary, olive trees on the terrace, scrub on every ledge of the cliffs."""
    for x,d,h in ((-6.15,-2.5,1.05),(-6.35,-.6,1.2),(-6.15,2.9,1.25),(-5.3,5.1,1.3),(-3.9,5.4,1.15),(-2.5,5.2,1.05),(.55,-2.35,.85),(.72,3.1,.95),(2.7,2.7,1.05),(3.1,4.6,1.2),(2.1,5.2,1.1),(3.9,6.6,1.25),(2.9,7.3,1.15),(1.5,8.,1.),(4.9,8.6,1.2),(-.35,-3.5,.7)):
        if longe_da_ponte(x,d) > 1.35:
            pinheiro(x,d,h,rng)
            feitas.append((x,d,.45))
    for x,d in ((-4.95,-2.2),(-4.98,-.8),(-5.,.6),(-.62,-2.3),(-.6,-1.6),(-.62,.8),(-.62,1.6),(-4.2,3.1),(-3.1,3.05)):
        arvore(x,d,.62,rng,z=.05)
    def free(x, d, r):
        return all(hypot(x-a,d-b) > r+c for a,b,c in feitas) and not (-5.9 < x < .3 and -4.2 < d < 4.6) and not (d > 6. and abs(x+2.) < 1.7)
    placed = 0
    for _ in range(9500):
        x, d = rng.uniform(-16.5,6.4), rng.uniform(-9.6,12.)
        w = dentro(x,d)
        if w < .35 or not free(x,d,.12):
            continue
        z = chao(x,d)
        low = z-rio(d)
        if x < -5. and (low < .75 or w < 2.6) or -4.2 < x < -1.3 and w < 1.4:
            continue
        slope = hypot(chao(x+.2,d)-chao(x-.2,d),chao(x,d+.2)-chao(x,d-.2))/.4
        near = longe_da_ponte(x,d)
        if near < .95 and low > 1.5:
            continue
        if slope > .5:
            high = (z-rio(d))/max(.5,plano(d)-rio(d))                  # thick on the brow, thin at the foot
            if rng.random() < (.26+.5*high if slope > 1.3 else .7):
                moita(x,d,rng.uniform(.09,.19)*(1.25 if slope < 1.3 else 1.),rng,flower=rng.choice((None,)*9+(2,)))
                placed += 1
        elif d < 7.5 and near > 1.3 and rng.random() < .2:
            if rng.random() < .3:
                pinheiro(x,d,rng.uniform(.8,1.2),rng)
                feitas.append((x,d,.42))
            elif rng.random() < .5:
                arvore(x,d,rng.uniform(.5,.8),rng)
                feitas.append((x,d,.3))
            else:
                moita(x,d,rng.uniform(.14,.26),rng,flower=rng.choice((None,None,None,0,2)))
                feitas.append((x,d,.2))
            placed += 1
    for _ in range(900):                                              # the wooded slope between the town and the shipyard
        x, d = rng.uniform(-18.5,-9.5), rng.uniform(8.5,30.)
        if declive(x,d) > .16 and free(x,d,.2) and rng.random() < .55:
            k = float(np.interp(d,(8.,30.),(.9,.6)))
            if rng.random() < .4:
                pinheiro(x,d,1.1*k*rng.uniform(.8,1.2),rng,'Crown clusters • encosta',5)
            else:
                arvore(x,d,.85*k*rng.uniform(.8,1.2),rng,'Plátano','Crown clusters • encosta',4)
            feitas.append((x,d,.3*k))
    for _ in range(420):                                              # the pine wood that runs from Trafaria to the ocean
        x, d = rng.uniform(17.,40.), rng.uniform(24.,64.)
        u, v = no_quadro(x,d)
        if 14.6 < u < 27. and v > float(limite(u))+.002 and dentro(x,d) > 2.4 and free(x,d,.25) and rng.random() < .6:
            k = float(np.interp(d,(24.,64.),(.62,.38)))
            pinheiro(x,d,1.15*k*rng.uniform(.75,1.2),rng,'Crown clusters • pinhal da Trafaria',4)
            feitas.append((x,d,.25))
    # The far bank as far as Trafaria, everything smaller with the distance.
    for _ in range(1500):
        p = rng.choice(margem)
        if not 1.4 < p[1] < 47.:
            continue
        k = float(np.interp(p[1],(1.,20.,47.),(1.,.62,.36)))
        w = rng.uniform(.4,5.2)*k
        x, d = beside(p,-w)
        if longe_da_ponte(x,d) < 1.5 and d < 8. or not free(x,d,.15):
            continue
        if baixa(x,d) > .5:
            if rng.random() < .3:
                pinheiro(x,d,1.*k*rng.uniform(.8,1.2),rng,'Crown clusters • Trafaria',5)
        elif w > 3.*k:
            if rng.random() < .3:
                pinheiro(x,d,1.15*k*rng.uniform(.8,1.2),rng,'Crown clusters • outra margem',5)
        elif rng.random() < .4:
            moita(x,d,rng.uniform(.11,.24)*k,rng)


# --- The plateau -----------------------------------------------------------------------------

eixo = [(-1.9,8.8),(-2.3,10.8),(-2.1,13.6),(-1.2,17.4),(.3,23.),(1.3,31.),(1.,42.),(-.8,54.),(-3.4,68.),(-5.,84.),(-5.4,99.)]


def livre(x, d):
    """Where the blocks of the kit may stand."""
    if d < 3.6 or dentro(x,d) < np.interp(d,(4.,12.,25.,50.),(4.4,3.6,2.8,2.)):
        return False
    if x < -13.4 and d < 11.4 or -6.2 < x < 1.8 and d < 9.4 or x < -5.4 and d < 4.4:
        return False                                                            # the shipyard, the sanctuary with the anchorage, the old town
    u, v = no_quadro(x,d)
    return v > float(limite(u))+.003 and not (u > 17.4 and v > float(limite(u))+.017) and declive(x,d) < .2+.1*(d > 30.)


def autoestrada(t, rng):
    """The motorway from the landing over the toll plaza to the south, with its traffic."""
    t.avenue(eixo,2.5,trees=False,lamps=False)
    f = Frame('Autoestrada do Sul')
    near = curve([(-1.14,6.69),(-1.56,7.75),(-1.95,9.),(-2.28,10.8),(-2.1,13.6)],.3)
    top = lambda x,d: float(np.interp(d,(6.7,9.6),(-.5,chao(x,d)+.12))) if d < 9.6 else chao(x,d)+.12
    ribbon(f,near,1.04,-1.04,top,'Asfalto')
    for r in (-1.04,1.04):
        for a,b in zip(near,near[1:]):
            p, q = beside(a,r), beside(b,r)
            quad = [(*p,chao(*p)-.2),(*q,chao(*q)-.2),(*q,top(*q)+.09),(*p,top(*p)+.09)]
            f.face(virado(f,quad),'Pilar claro')
    for r in (-.5,.5):
        ribbon(f,near[::2],r+.015,r-.015,lambda x,d: top(x,d)+.01,'Branco')
    g = f.child(-2.3,11.7,chao(-2.3,11.7)+.12,4.)                     # toll booths under one long roof
    g.box(0.,0.,-.02,4.7,2.2,.04,'Asfalto')
    g.box(0.,0.,.74,4.8,.72,.1,'Branco')
    g.box(0.,-.37,.74,4.8,.02,.06,'Verde')
    for i in range(8):
        x = (i-3.5)*.62
        g.box(x,0.,.35,.1,.3,.7,'Cinza')
        g.box(x,-.2,.2,.14,.2,.34,vidros[5])
        g.lump(x+.31,-.36,.64,.05,.03,.04,'Luz verde' if i%3 else 'Luz vermelha',n=6,bands=2)
    t.reserve(-2.3,11.7,5.6,3.2,radians(4.))
    luz(g,'Portagem',(0.,-1.1,1.1),40.,.4,'ffe0ac',evening=.08)
    g = Frame('Autoestrada • candeeiros')
    walked = 0.
    for p in curve(eixo,.5)[8:]:
        k = t.size(p[1])
        walked += .5
        if walked > 2.3*k:
            walked = 0.
            x, d, h = p[0],p[1],.85*k
            z = chao(x,d)+.1
            g.tube((x,d,z),(x,d,z+h),.016*k,'Ferro',n=4)
            for s in (-1,1):
                e = beside(p,s*.24*k)
                g.tube((x,d,z+h),(*e,z+h+.04*k),.011*k,'Ferro',n=3)
                g.lump(*e,z+h+.03*k,.06*k,.05*k,.032*k,'Luz da ponte',n=6,bands=2)
    way = curve(eixo,1.)
    for i in range(4,len(way)-22):
        p = way[i]
        k = .42*t.size(p[1])
        for s in (-1,1):
            if rng.random() < .62:
                x, d = beside(p,s*rng.uniform(.25,.62)*(1. if p[1] < 14. else .9))
                carro(f.child(x,d,chao(x,d)+.14,degrees(p[2])+(0. if s > 0 else 180.)),k,rng.choice(tintas),rng.random() < .2)


def cidade():
    """The plateau: perimeter blocks of the centre, the slabs of Pragal, the park and the suburbs towards the pine woods."""
    rng = Random(31)
    t = bd.City('Cidade',1973,near=9.,far=offing,top=skyline+.0035,level=-.9,turn=.32,shrink=.4,cell=(6.2,4.9),storey=.36,pitch=.29,street=.44,haze=cidade_haze[1::2],start=3.6)
    t.ground = lambda x,d: chao(x,d)+.02
    posts = []
    def spark(x, d, height=1.):
        """Street lamps: posts of their own near the camera, points of light further away."""
        if d > 27.:
            bd.City.spark(t,x,d,height)
        elif not posts or min(hypot(x-a,d-b) for a,b in posts) > .7:
            posts.append((x,d))
    t.spark = spark
    autoestrada(t,rng)
    # The blue theatre, the hospital above the motorway, and the towers of the seventies.
    x, d = -8.7,14.2
    t.reserve(x,d,3.4,3.,.1)
    f = Frame('Teatro Azul',x,d,chao(x,d)-.1,5.)
    f.box(0.,0.,.95,2.5,1.8,1.9,'Teatro azul')
    f.box(-.35,.2,2.2,1.3,1.1,.9,'Teatro azul')
    f.box(.5,-.98,.45,1.3,.3,.8,'Cal')
    panel(f,.5,-1.14,.42,1.1,.46,vidros[5])
    for i in range(9):
        panel(f,-1.1+.27*i,-.906,1.25+.26*((i*5)%3-1),.07,.4,vidros[(2*i)%5])
    t.put(bd.skyscraper(2.3,3.6,1.1,style='ribbon',tone='ecdfc6',podium=False),5.2,25.,.12,name='Hospital Garcia de Orta')
    t.put(bd.skyscraper(1.4,1.2,2.6,style='ribbon',tone='e4d3b4',podium=False),3.5,26.4,.12,name='Hospital Garcia de Orta • ala')
    for x,d,h,w,tone in ((-13.6,21.,3.4,1.5,'efd2b4'),(-11.2,22.4,3.1,1.5,'dfe7e6'),(-5.6,20.4,3.,1.4,'f0dcae'),(9.4,24.5,3.,1.4,'f2e3c8'),(11.2,26.,2.7,1.4,'d9e4e2'),(-19.,33.,3.3,1.5,'f0cfb2'),(-8.,35.,2.9,1.4,'e6ecea'),
                         (-5.8,36.,3.2,1.4,'efd0b0'),(5.4,33.5,2.6,1.3,'f3dfb4'),(-25.,46.,3.,1.6,'e9ddcb'),(-14.,52.,3.,1.5,'dfe5e2'),(-12.,53.5,2.7,1.5,'efcdb4'),(4.6,58.,2.4,1.4,'eee0c6')):
        t.put(bd.skyscraper(h*t.size(d)/t.size(20.),w*t.size(d)/t.size(20.),1.1*t.size(d)/t.size(20.),style='slab',tone=tone,podium=False),x,d,.32,name='Cidade • torres')
    def kinds(x, d):
        u, v = no_quadro(x,d)
        n = float(bd._noise(np.array([.15*x]),np.array([.17*d]),77)[0])
        if v < float(limite(u))+.016 and u > 3. or u > 15.4:
            return 'copse'
        if 2.6 < u < 7.6 and 40. < d < 54.:
            return 'park'
        if x < -14. and d < 20.:
            return 'industry' if n > .1 else 'quarter'
        if d < 26.:
            return 'estate' if n > .15 or u > 1. else 'quarter'
        if d > 78.:
            return 'copse' if n > -.05 else 'villas'
        return 'copse' if n > .5 else 'estate' if n > .1 else 'quarter' if n > -.4 else 'villas'
    t.fill(kinds,walls=('faf6ec','f6f0e2','f3e6cc','f0d79f','ecc08f','e6ab93','c6d7de','cfdcc2','f8f4ea'),roofs=('c0643f','b45a3a','cf7a50','a9553a','b9674a'),roof=('hip','hip','flat'),
           rise=.2,floors=(3,4,4,5,6),slabs=(6,8,9,11),where=livre,fit=True,lamps=6,lit=.4,leafy=.85,pines=.45,cypress=.06,trees=('3f5f3c','4f7347','688b50','365239'),lawn='8a9a5e',paving='bcb09b')
    t.stats()
    f = Frame('Cidade • candeeiros')
    for x,d in posts:
        candeeiro(f.child(x,d,chao(x,d)),.6*t.size(d))


def margem_oeste(rng):
    """Down the river: the oil tanks of Porto Brandão, then the flat spit of Trafaria with its grain silos."""
    white, grey, sand = (bd._matter(tone,cidade_haze,.1,shade=.84,grain=1.2) for tone in ('f4f1e8','cfcabd','e3b98c'))
    red = bd._matter('c56a45',cidade_haze,.1,shade=.8,grain=1.4)
    def spot(u, w):
        p = min((p for p in margem if p[1] > 4.),key=lambda p: abs(p[0]*float(escala(p[1]))-u))
        x, d = beside(p,-w)
        return x, d, p[2]
    f = Frame('Porto Brandão')
    for u,w in ((9.3,3.7),(10.1,3.9),(10.9,3.5),(11.8,3.6)):
        x, d, a = spot(u,w)
        r = .52*float(np.interp(d,(8.,24.),(1.,.72)))
        g = f.child(x,d,chao(x,d)-.12)
        lathe(g,((0.,r),(.95*r+.12,r)),white,18,lid=False)
        lathe(g,((.95*r+.12,r),(1.12*r+.12,.1*r)),grey,18)
        feitas.append((x,d,r+.1))
    f = Frame('Trafaria')
    x, d, a = spot(19.6,1.5)
    g = f.child(x,d,chao(x,d)-.05,degrees(a)-8.)
    for i in range(7):
        for j in range(2):
            lathe(g.child((i-3)*.3,j*.3),((0.,.15),(1.55,.15)),grey,12)
    g.box(-.1,.15,1.66,1.9,.5,.24,white)
    g.box(-.98,.15,1.05,.42,.62,2.1,white)
    g.beam((.95,.1,1.62),(3.1,-1.7,.62),.12,.14,grey)
    g.box(3.1,-1.75,.3,.3,.3,.75,white)
    for i in range(6):
        g.box(1.2+.42*i,-1.75,.0,.07,.3,.42,grey)
    g.box(2.2,-1.75,.24,2.7,.42,.08,grey)
    feitas.append((x,d,1.2))
    for u in np.arange(9.,26.,.62):                                   # the road along the bank
        x, d, a = spot(float(u),.9)
        if u < 16.5:                                                  # on the level ground above the cliff
            for w in np.arange(1.2,5.,.2):
                x, d, a = spot(float(u),float(w))
                if chao(x,d) > rio(d)+.8*(plano(d)-rio(d)) and declive(x,d,.2) < .3:
                    break
        k = float(np.interp(d,(8.,50.),(.8,.42)))
        candeeiro(f.child(x,d,chao(x,d)-.02),.62*k)
        f.lump(x,d,chao(x,d)+.62*k,.05*k,.05*k,.05*k,'Luz da ponte',n=6,bands=2)
    for k in range(110):                                              # the village between river and sea
        u, w = rng.uniform(17.4,26.), rng.uniform(1.,9.)
        x, d, a = spot(u,w)
        if d > 58. or any(hypot(x-p,d-q) < r+.4 for p,q,r in feitas):
            continue
        uu, v = no_quadro(x,d)
        if v < float(limite(uu))+.004 or baixa(x,d) < .8:
            continue
        s = float(np.interp(d,(25.,55.),(.62,.42)))
        wide, deep, h = rng.uniform(.8,1.5)*s, .8*s, rng.choice((.5,.8,.8,1.1))*s
        g = f.child(x,d,chao(x,d)-.04,rng.choice((0.,6.,-8.,82.)))
        g.box(0.,0.,h*.5,wide,deep,h,rng.choice((white,white,sand)))
        telhado(g,wide,deep,h,.24*s,red,'hip',.04*s)
        for i in range(3):
            panel(g,(i-1)*.3*wide,-deep*.5-.008,.55*h,.13*s,.2*s,vidro(rng))
        feitas.append((x,d,.5*wide))


# --- The horizon -----------------------------------------------------------------------------

def faixa(name, us, low, high, d, mat):
    """A painted strip between two lines of the frame, given as functions of u."""
    f = Frame('Valley • '+name)
    for a,b in zip(us,us[1:]):
        quad = []
        for u,line in ((a,low),(b,low),(b,high),(a,high)):
            x, z = lens.at(float(u),float(line(u)),d)
            quad.append((float(x),d,float(z)))
        f.face(quad,mat)


def aparar(name, right):
    """Let a painted range stop at its cape instead of running on along the horizon."""
    import bmesh
    for ob in [o for o in sc.objects if o.name.startswith('Valley • '+name)]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        gone = []
        for v in bm.verts:
            p = ob.matrix_basis @ v.co
            if lens.see(C*p.x-S*p.y,S*p.x+C*p.y,p.z)[0] > right:
                gone.append(v)
        bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()


def horizonte(rng):
    """Arrábida falling to Cabo Espichel, then the open Atlantic with the long beach, the fossil cliff and the pine woods in front."""
    level = lens.at(0.,.6,106.)[1]
    bd.water('Atlântico',near=106.,far=150.,level=level,top=skyline,deep='2f6d8c',haze=(.1,.34),glitter=3.,left=-1.)
    crest = [(-31.,.95),(-27.,1.2),(-24.6,1.42),(-22.8,1.2),(-21.,1.34),(-19.4,1.72),(-18.,1.96),(-17.,1.8),(-15.8,1.62),(-14.6,1.66),(-13.6,1.36),(-12.2,1.12),(-10.4,.96),(-8.8,.92),(-7.6,1.),(-6.4,.8),(-4.6,.66),(-2.6,.6),(-.6,.55),(.8,.5),(1.35,.42),(1.7,-.05)]
    bd.mountains('Arrábida',crest,146.,skyline,haze=.32,sky=.08,rugged=.4,rock=('b0a596','857b72'),cover=('4c6350','73805c'),treeline=1.3,canopy=.03,mist=.16,seed=21,detail=.9,skirt=lambda u: 0. if u > .6 else 2.6)
    aparar('Arrábida',1.72)
    bd.hills('Azeitão',[(-31.,.5),(-26.,.62),(-22.,.5),(-18.,.42),(-14.,.5),(-10.,.4),(-6.,.32),(-3.,.26),(-1.,.2),(.6,.15),(1.5,.06),(1.8,-.05)],122.,skyline+.0006,haze=.22,woods=('4a6448','7f8f58'),detail=.8,seed=8,lights=(70,-24.,-1.))
    aparar('Azeitão',1.66)
    us = np.linspace(1.4,31.,150).tolist()
    air = .28
    def woods(u):
        return float(costa(u)+.0172*largo(u)+.0014-.0011*largo(u)**.5*(1.+sin(6.7*u)*sin(2.9*u+1.)+.6*sin(15.1*u)))
    faixa('rebentação',us,lambda u: costa(u)+.0005,lambda u: costa(u)-.002*largo(u),105.6,bd._matter('f0f3f0',.24,.08,shade=.92))
    faixa('praia',us,lambda u: costa(u)+.0062*largo(u)+.0008,lambda u: costa(u),105.4,bd._matter('f3dda8',.16,.06,shade=.9))
    faixa('terras da costa',us,lambda u: costa(u)+.0145*largo(u)+.0012,lambda u: costa(u)+.006*largo(u)+.0007,105.2,bd._matter('8f9c5c',air,.08,shade=.7,grain=.7))
    faixa('arriba fóssil',us,lambda u: costa(u)+.0215*largo(u)+.0014,lambda u: costa(u)+(.0112+.0013*sin(2.3*u)*sin(.9*u))*largo(u)+.0011,105.,bd._matter('dca262',.16,.05,shade=.7,grain=1.1))
    faixa('pinhal',us,lambda u: .64,woods,104.8,bd._matter('4d6843',air,.08,shade=.62,grain=2.2))
    f = Frame('Valley • luzes da costa')
    for i in range(46):
        u = 6.+18.*(i+rng.random())/46
        x, z = lens.at(u,float(costa(u)+rng.uniform(.0066,.0074)*largo(u)+.0009),105.05)
        r = .016+.018*float(largo(u))
        f.lump(float(x),105.05,float(z),r,.004,r,'Luz da ponte',n=6,bands=2)
    # The white blocks of Caparica behind the beach, and the round fort of Bugio in the mouth of the river.
    white, roof = bd._matter('f3ecdf',.3,.08,shade=.86), bd._matter('c98a6c',.3,.08,shade=.86)
    f = Frame('Valley • Costa da Caparica')
    for i in range(74):
        u = rng.gauss(17.8,2.5)
        if not 9.5 < u < 25.:
            continue
        k = float(largo(u))
        back = rng.random()
        x, z = lens.at(u,float(costa(u)+(.0072+.0062*back)*k+.001),105.15-.03*back)
        x, d, z = float(x), 105.15-.03*back, float(z)
        tall = rng.random() < .3*np.exp(-((u-17.8)/2.)**2)
        w, h = rng.uniform(.3,.55)*k, (rng.uniform(.38,.55) if tall else rng.uniform(.12,.2))*k
        f.box(x,d,z+h*.5,w,.004,h,white)
        if not tall:
            f.box(x,d-.001,z+h+.018,w+.03,.004,.04,roof)
        for j in range(rng.randrange(0,3)):
            f.box(x+rng.uniform(-.36,.36)*w,d-.004,z+h*rng.uniform(.3,.75),.035,.004,.035,vidros[rng.choice((3,5,2))])
    f = Frame('Valley • Farol do Bugio')
    x, z = lens.at(20.2,skyline+.0135,105.9)
    x, z = float(x), float(z)
    f.box(x,105.9,z-.015,1.3,.02,.05,bd._matter('f3dda8',.16,.06))
    lathe(f.child(x,105.9,z),((0.,.36),(.2,.35)),bd._matter('cdbb9c',.24,.06),16)
    lathe(f.child(x,105.9,z+.2),((0.,.1),(.42,.075)),white,10)
    lathe(f.child(x,105.9,z+.62),((0.,.07),(.08,.07),(.16,.015)),'Lanterna',8)


# --- Build -----------------------------------------------------------------------------------

group('09  •  Horizonte')
horizonte(Random(5))
group('10  •  Tejo')
tejo()
terras()
cais()
barcos(Random(17))
group('11  •  Cristo Rei')
santuario()
adro(Random(6))
group('12  •  Ponte 25 de Abril')
ponte(Random(7))
group('13  •  Almada Velha')
castelo(Random(8))
casa_da_cerca(Random(9))
elevador()
largo_velho(Random(10))
group('14  •  Ginjal')
ginjal(Random(11))
jardim_do_rio(Random(12))
arealva(Random(13))
group('15  •  Cacilhas e Lisnave')
fragata(Random(14))
terminal(Random(15))
cacilhas(Random(16))
lisnave(Random(18))
group('16  •  Cidade')
cidade()
margem_oeste(Random(19))
group('17  •  Vegetação')
vegetacao(Random(20))
haze(['Arriba']+['%s %d'%(family,i) for family in ('Pinheiro','Mato') for i in range(7)],7.,70.,.34)
finish()
