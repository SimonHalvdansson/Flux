"""Oeiras. The sea fort of São Julião da Barra at the mouth of the Tagus, from above the beach of Carcavelos towards the south-east (bearing 142 degrees).

The gate and its ravelin look north, to the lower left. Two bastions face the land, three stand over the surf, and the white
light tower rises from the courtyard. Behind the fort follow the beach of Torre, the ocean pool and the marina, the town, the
round fort of Bugio on its sandbank, and on the horizon Trafaria, the cliffs of Caparica, the Arrábida hills and Cape Espichel.
The evening sun stands on the right.
Drawn nearer the middle than they are, seen from the fort: the marina and the silos by 25 to 35 degrees, Bugio, Arrábida and
Cape Espichel by 10 to 15. The railway runs closer to the beach than it does. The palace of the Marquis of Pombal stands two
kilometres inland, behind the viewer, and is left out.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

rumo = 142.                                       # bearing of the view
pitch, target = 25., 3.9
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
offing, skyline = 96., .402
mar = lens.recede(11.5,0.,offing,skyline)         # the sea falls away behind the fort, so that its horizon climbs the frame


def vira(bearing):
    """The turn of a frame whose façade looks towards a compass bearing."""
    return 180.-bearing+rumo


# --- Materials -------------------------------------------------------------------------------

def courses(name, warm, cool, joint, height, long=2.3, blend=.6, gap=.05, mottle=(1.6,1.8,2.6), stain=None):
    """Coursed stone on walls of any bearing: the rows are level, the joints follow the wall."""
    mat = surface(name,warm,.84,texture=(cool,mottle,.012))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    place, cross, split, rise, uv, bond = [add('ShaderNode'+k) for k in ('NewGeometry','VectorMath','SeparateXYZ','SeparateXYZ','CombineXYZ','TexBrick')]
    cross.operation = 'CROSS_PRODUCT'
    link(place.outputs['True Normal'],cross.inputs[0])
    link(place.outputs['Position'],cross.inputs[1])
    link(cross.outputs[0],split.inputs[0])
    link(place.outputs['Position'],rise.inputs[0])
    link(split.outputs[2],uv.inputs[0])
    link(rise.outputs[2],uv.inputs[1])
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',long*height),('Row Height',height),('Mortar Size',gap*height),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    out = body.outputs[0]
    if stain:
        # Weather: the wall is darker at its foot and streaked by the rain.
        low, high, tone = stain
        size, noise, band, both, mix = [add('ShaderNode'+k) for k in ('VectorMath','TexNoise','MapRange','Math','MixRGB')]
        size.operation, both.operation = 'MULTIPLY', 'MULTIPLY'
        size.inputs[1].default_value = 2.6, 2.6, .5
        link(place.outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 3.
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = high, low
        link(rise.outputs[2],band.inputs[0])
        link(band.outputs[0],both.inputs[0])
        link(noise.outputs['Fac'],both.inputs[1])
        link(both.outputs[0],mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


courses('Muralha','ead5a9','cfb37f','a2875a',.19,blend=.55,stain=(.1,2.2,'86704e'))
courses('Muralha baixa','dcc699','bda274','8f7850',.2,blend=.6,stain=(-.2,1.3,'6f5f45'))
courses('Muro da praia','d8c8a6','b9a681','8f7f60',.16)
courses('Pedra do molhe','cfc2a6','ab9b7c','86775c',.24)
for name,tone,shade in (
        ('Cal','f8f4ea','e0d9ca'), ('Cal antiga','eee6d4','cfc4ac'), ('Ocre','e4b35f','c18c42'), ('Creme','f1deb4','d3b683'), ('Rosa velho','e0ab93','bd866f'), ('Azul pálido','bcd0da','96afbd'),
        ('Lioz','f2e8d3','d2c4a6'), ('Parapeito','f3e3bd','d6bf8c'), ('Pedra','cdb385','a08658'), ('Pedra escura','9a8259','715d3e'),
        ('Telha','bd6c49','96492f'), ('Telha clara','d08f66','ab6a48'), ('Telha velha','9c5a42','744031'), ('Beiral','e6d6b8','b79f79'),
        ('Rocha','ac8b5c','745735'), ('Rocha clara','cbb07c','977847'), ('Rocha cinza','a99b80','776a53'), ('Rocha molhada','6f5d48','43372a'), ('Enrocamento','c3b594','857759'), ('Enrocamento claro','ddd1b4','a4977a'),
        ('Calçada','efe8d8','d2c7b0'), ('Lajedo','e6d8b8','c4b38c'), ('Terreiro','cfae80','b18b5a'), ('Asfalto','66666c','4c4b51'), ('Passeio','d9d0bd','b8ad96'), ('Terra batida','ddbd86','b69361'), ('Saibro','e6cc98','c6a56a'), ('Balastro','a3988a','6d6459'), ('Travessa','8c8479','655d53'),
        ('Relva','86a850','5c7f3a'), ('Relvado','93b45a','6b8e42'), ('Fosso','a9a862','7f8246'), ('Betão','c9c4b7','9d978a'), ('Pontão','b99a74','8a6c4c'), ('Casca','7a5c45','4d392b'), ('Madeira','9a6c48','64442d')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Branco','fbf8f0'), ('Encarnado','c92f28'), ('Azul','2369ad'), ('Azul claro','68aed4'), ('Azul escuro','213a5e'), ('Verde','2c7f55'), ('Amarelo','f5c23a'), ('Laranja','ec7529'),
        ('Rosa forte','de6a8d'), ('Lilás','9e8fc6'), ('Turquesa','3ab4ae'), ('Cinza','b9b7b0'), ('Cinza escuro','5b6066'), ('Preto','26282c'), ('Pele','dba078'), ('Pele morena','ae7450'), ('Pele clara','edbb98'), ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'),
        ('Borracha','2a2a2e'), ('Obra viva','8f3b2e'), ('Porta','6b4632'), ('Portadas','35694f'), ('Sombra','40362d'), ('Bronze','3f4440')):
    surface(name,tone,.6)
surface('Vermelho do farol','c62a23',.34)
surface('Ferro','2e3335',.42,.4)
surface('Inox','c8cdce',.28,.6)
surface('Vidro escuro','2b3a48',.16,.35)
surface('Pano','f8f3e6',.7)
surface('Piscina','49c3cf',.08,.1)
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz de popa','ffe7b2',.32,glow=7.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=6.)
for name,tone,shade in (('Telha de canudo','bf6d49','964b31'),('Telha de canudo clara','cf8c62','a9684a'),('Telha de canudo velha','a25c43','7a4131')):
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
for name,tone,shade,tint,hours in (('Lente do farol','f4e6c4','c9b98f','ff8d6a',dict(dawn=2.4,day=.15,evening=2.,dusk=6.,night=8.)),
                                   ('Lente do Bugio','e6f0d8','b9c9a8','8dffb0',dict(dawn=2.4,day=.15,evening=2.,dusk=6.,night=8.))):
    bs = surface(name,tone,.18,.1,(shade,(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)

for family,tones in (
        ('Mato',('3b4a2c','4c5f31','647638','7d8b42','959a48','b4a556','cdb968')),
        ('Chorão',('4a5f34','5e7a3c','76903f','8da54a','a3b456','b9964f','c97a4a')),
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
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


def along(loop, i):
    """A side of an outline as (midpoint, length, heading in degrees). A frame turned by it looks outwards."""
    a, b = loop[i], loop[(i+1)%len(loop)]
    return ((a[0]+b[0])*.5,(a[1]+b[1])*.5), hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))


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
    for (a,b),(c,e) in zip(line,line[1:]):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        r = np.hypot(X-a-t*u,D-b-t*v)
        side = np.where(r < best,(X-a)*v-(D-b)*u,side)
        best = np.minimum(best,r)
    return best, side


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


# --- The star ----------------------------------------------------------------------------------

centro = -.15,.7                                 # two bastions towards the land, three towards the sea
estrela = []
for bearing,tip,wide,broad,close,neck in ((-86,7.6,17,5.94,12.5,4.8),(-13,7.7,17,5.89,12.5,4.75),(52,7.12,16.5,5.7,12,4.75),(125,7.12,16.5,5.7,12,4.75),(185,7.79,18,6.03,13,4.84)):
    for turn,r in ((-close,neck),(-wide,broad),(0.,tip),(wide,broad),(close,neck)):
        t = radians(bearing+turn)
        estrela.append((centro[0]+r*cos(t),centro[1]+1.25*r*sin(t)))
baluartes = [estrela[5*i:5*i+5] for i in range(5)]
nucleo = [estrela[i] for i in (0,4,5,9,10,14,15,19,20,24)]
fundo_fosso, esplanada, adarve = .2, 1.25, 2.3   # floor of the ditch, top of the glacis, platform of the fort
porta, _, porta_turn = along(estrela,24)                                        # the curtain with the gate


def G(s, t):
    """A point s metres along the gate curtain and t metres in front of it."""
    a = radians(porta_turn)
    return porta[0]+s*cos(a)+t*sin(a), porta[1]+s*sin(a)-t*cos(a)


revelim = [G(-2.1,2.4),G(0.,6.),G(2.1,2.4)]
contra = [(-6.4,3.64),(-8.6,1.84),(-9.45,-.44),(-7.2,-3.1),G(0.,7.5),(-2.62,-7.47),(.32,-10.5),(1.84,-9.47)]     # the outer edge of the ditch, from Torre beach to Carcavelos
p, q = estrela[2], estrela[3]
fosso = contra+[(p[0]+.5*(q[0]-p[0]),p[1]+.5*(q[1]-p[1])),estrela[2],estrela[1],estrela[0],estrela[24],estrela[23],estrela[22],estrela[21]]
bateria_oeste = [(1.47,-7.05),(3.65,-7.2),(6.2,-4.7),(6.1,-2.25),estrela[6],estrela[5],estrela[4],estrela[3]]      # low batteries in front of the curtains over the sea
bateria_sul = [(6.4,0.),(7.6,1.74),(6.97,4.7),(5.36,6.6),(4.3,6.3),estrela[11],estrela[10],estrela[9],estrela[8]]


# --- The coast and the lie of the land -----------------------------------------------------------

# The shore from the rocks of the little fort along Carcavelos, round the headland, past Torre and the marina and up the Tagus.
costa = [(12.6,-68.),(11.6,-54.),(10.4,-44.),(9.3,-39.),(8.2,-35.6),(7.4,-33.),(7.,-30.8),(6.2,-29.),(5.5,-27.9),(5.25,-26.),(5.1,-22.),(4.8,-18.),(4.3,-14.8),(3.9,-12.5),
         (4.6,-10.7),(6.1,-8.8),(7.7,-6.4),(8.65,-3.8),(8.85,-1.3),(8.5,1.1),(8.2,3.5),(7.6,6.1),(6.5,8.4),(4.9,10.1),(2.8,10.4),(.6,9.9),(-1.7,10.2),(-4.1,10.9),(-6.1,10.4),(-7.,8.8),(-7.2,7.),
         (-7.9,5.5),(-9.3,4.7),(-10.7,5.1),(-11.5,6.4),(-12.6,8.4),(-13.2,11.),(-12.5,13.2),(-10.,14.4),(-7.4,15.2),(-6.,16.4),(-4.6,17.4),(-3.9,19.2),(-4.2,21.4),(-5.9,23.4),(-8.9,24.5),(-13.,23.8),(-17.6,23.9),(-24.,25.2),(-32.,26.6),(-46.,28.)]
estrada = curve([(-1.8,-68.),(-1.7,-54.),(-1.8,-43.),(-2.4,-35.),(-3.6,-27.5),(-5.7,-20.8),(-8.7,-15.6),(-12.1,-11.),(-15.,-5.6),(-17.4,1.),(-19.4,8.),(-21.8,15.),(-25.4,21.6),(-32.,28.)],.4)       # the Marginal
linha = curve([(-4.9,-68.),(-4.9,-54.),(-5.05,-43.),(-5.7,-38.),(-7.1,-33.),(-9.,-27.5),(-11.8,-21.),(-15.2,-15.6),(-19.4,-11.4),(-26.,-7.4),(-38.,-3.)],.4)                                                        # the railway to Cascais
muro = curve([(.35,-68.),(.35,-52.),(.2,-42.),(-.3,-34.),(-1.3,-26.5),(-2.1,-21.),(-2.3,-17.),(-1.6,-14.4),(-.2,-13.),(1.4,-12.4),(3.4,-12.1)],.35)                                                      # the sea wall of Carcavelos
acesso = curve([(-7.3,-17.4),(-6.2,-14.4),(-5.1,-11.5),(-4.75,-9.7),(-4.75,-7.9)],.3)                                    # the lane to the bridge
areais = (-9.4,5.1,1.7), (-4.3,18.8,1.9)                                                            # Torre and Santo Amaro as (x, d, radius)
molhe = [(-12.2,8.2),(-9.8,8.5),(-7.9,9.6),(-6.8,11.5),(-6.6,13.4)]                                                     # the mole of the marina, from its root to its head
lajes = ((9.5,-6.9,1.2,.5,48.),(10.3,-2.4,1.1,.45,80.),(7.4,-10.5,1.1,.45,32.),(9.7,3.4,.9,.4,-60.),(5.8,-12.7,.8,.34,20.),(8.7,7.9,1.,.4,-50.),(2.6,12.4,1.2,.45,5.),(-3.2,12.8,.9,.35,-8.),
         (9.3,-29.2,.9,.4,70.),(10.3,-35.3,1.1,.5,40.),(12.4,-9.2,.8,.3,40.))                                         # ledges awash off the headland as (x, d, length, width, turn)


def areal(x, d):
    """Share of sand along the coves."""
    return np.clip(2.6*np.max([1.2-((x-a)**2+(d-b)**2)/r/r for a,b,r in areais],axis=0),0.,1.)


def shoreline():
    """The closed outline of the land. Rocks break up the line, sand and quays keep it smooth."""
    x, d, h = np.array(curve(costa,.25)).T
    s = .25*np.arange(x.size)
    beach = np.where((d < -12.4)&(d > -28.2),0.,1.)
    out = beach*(1.-areal(x,d))*np.where(x < -7.2,.3,1.)*(.62*bd._fractal(.42*s,0.*s+.5,11,4,.62)-.02)
    x, d = x+out*np.sin(h), d-out*np.cos(h)
    return np.concatenate((np.stack((x,d),1),[(-46.,-68.)]))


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
        in_land = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        off[k:k+5000] = np.where(in_land,-near,near)
        run[k:k+5000] = .25*i
    return off.reshape(X.shape), run.reshape(X.shape)


def ledges(X, D):
    """Distance from the flat ledges that lie awash, negative on them."""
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


def swell_line(D):
    return np.interp(D,_ds,_sea)


def praia(X, D):
    """True on the sand of Carcavelos, below the sea wall."""
    r, side = to_line(X,D,[p[:2] for p in muro])
    return (side > 0.)&(D < -11.9)


def areia(off):
    """Height of the sand of Carcavelos by the distance from the waterline."""
    return np.where(off < 0.,.6*(1.-np.exp(np.minimum(0.,off)/5.)),-.08*off)


def relevo(X, D, off):
    """Height of the ground: rocks round the fort, the level glacis, the coast road and the slope with the villas behind it."""
    sea, inland = swell_line(D), -off
    rough = bd._fractal(.6*X,.6*D,5,4)
    r, side = to_line(X,D,[p[:2] for p in estrada])
    left = np.where(side < 0.,r,-r)
    q, side = to_line(X,D,[p[:2] for p in linha])
    level = left-np.where(side < 0.,q,-q)*ease((2.3-q)/1.)                # no slope across the tracks
    high = np.interp(D,(-20.,-8.,4.,16.),(.92,1.2,1.5,1.3))+2.5*(1.-np.exp(-np.maximum(0.,level-1.5)/13.))
    high = high+.05*rough*ease((r-1.5)/1.)*ease((q-1.6)/1.)
    # The glacis is level along the ditch.
    moat = np.where(inside(X,D,fosso),0.,to_line(X,D,contra)[0])
    high = high+(esplanada-high)*ease((3.4-moat)/2.6)
    # The promenade lies free on top of the sea wall.
    walk, side = to_line(X,D,[p[:2] for p in muro])
    high = np.where(side < 0.,np.minimum(high,.88+.9*np.maximum(0.,walk-1.4)),high)
    # Rocks round the headland, a low shore at Torre and along the Tagus.
    rocks = np.interp(inland+.34*rough,(0.,.3,.8,1.6,2.5,3.2),(.02,.34,.6,.86,1.12,1.6))
    low = .3+np.where(D > 13.,.13,.19)*np.maximum(0.,inland-.5)+2.*ease((2.6-r)/1.2)                   # the road keeps its level on a bank
    left_shore = ease((-7.4-X)/1.4)*ease((D-1.5)/2.)
    left_shore = np.where(D > 13.,1.,left_shore)
    high = np.minimum(high,np.where((D > -13.6)&(X > -11.),rocks+(np.minimum(low,2.6)-rocks)*left_shore,np.minimum(low+3.*(D < -5.),np.interp(D,(13.,13.5,18.,24.),(4.,1.9,1.3,.7)))))
    for work in (bateria_oeste,bateria_sul):
        high = np.minimum(high,.8+.7*np.where(inside(X,D,work),0.,np.maximum(0.,to_line(X,D,work+work[:1])[0]-.3)))
    soft = areal(X,D)
    sand = .03+.13*np.minimum(inland,1.6)
    sand = sand+(high-sand)*np.clip((inland-1.6)/.6,0.,1.)
    high = high+(sand-high)*soft
    high = np.where(praia(X,D),np.minimum(high,areia(off)-.3),high)
    floor = -.35-.4*np.maximum(0.,off)*(1.-.7*soft)
    awash = ledges(X,D)
    flat = .2+.16*rough-.62*ease((awash+.32)/.5)
    return sea+np.where(off > 0.,np.maximum(floor,flat),high)


grid, west, south = .25, -47., -68.
_x, _d = np.meshgrid(np.arange(west,16.,grid),np.arange(south,48.,grid),indexing='ij')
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
    """The sand of Carcavelos under a point, and the distance from the waterline."""
    off = -fundo(x,d)
    return float(areia(np.array(off))), off


def across(line, d):
    """Where a line crosses a depth."""
    for p,q in zip(line,line[1:]):
        if p[1] <= d <= q[1]:
            return p[0]+(q[0]-p[0])*(d-p[1])/max(1e-6,q[1]-p[1])
    return line[0][0] if d < line[0][1] else line[-1][0]


def visto(x, d, z=0., margin=.8):
    """Whether a spot lies in the full frame, with a little to spare."""
    u, v = lens.see(x,d,z)
    return abs(u) < 22.3+margin and v < 1.03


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
    """Dry turf and mown lawns over limestone in thin beds, dark at the waterline, with sand in the coves."""
    tree = surface('Costa','a9ab66',.9,texture=('838b4c',(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Jardim',(1.1,1.1,1.1),'6f9244','93b35a'), ('Terra',(1.6,1.6,1.6),'c3a064','dcc48e'), ('Mato',(3.8,3.8,3.8),'59652f','8f9048'), ('Rocha',(1.7,1.7,3.6),'6d5434','ccb07c',(.32,.62),7.),
                 ('Areia',(1.4,1.4,1.4),'dcb87c','f1d7a4'), ('Molhada',(4.,4.,7.),'43362a','7d6546')):
        out = shaded(tree,out,*look)
        if look[0] == 'Rocha':
            out = shaded(tree,out,'Fendas',(.7,.7,9.5),'c9ad7a','664c2d',(.44,.66),3.)
    tree.links.new(out,bs.inputs['Base Color'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def lands():
    """The ground over uneven rows and columns, close round the fort, with what covers it painted on."""
    coast_material()
    xs, ds = spaced((-46.,-24.,.8),(-24.,-11.4,.42),(-11.4,11.8,.18)), spaced((-66.,-40.,.8),(-40.,-13.6,.42),(-13.6,13.6,.18),(13.6,40.,.42))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    off = offshore(X,D)[0]
    Z = relevo(X,D,off)
    sea = swell_line(D)
    soft, inland, awash = areal(X,D), -off, ledges(X,D)
    head = (1.-ease((-6.6-X)/1.6)*ease((D-.5)/2.))*(D > -13.6)                       # the headland of the fort is bare rock at its edge
    face = (1.-soft)*ease((1.7-inland)/.6)*ease((inland+.5)/.4)*head
    a, b, c = [bd._fractal(1.25*X+7.*k,1.25*D,20+k,3) for k in range(3)]
    U, V, Z = X+.16*face*a, D+.16*face*b, Z+.12*face*c
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    near = (off < .9)|(awash < .5)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= near[i:len(xs)-1+i,j:n-1+j]
    mx, md = .25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]), .25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1])
    sandy = praia(X,D)&(X < 3.7)                                                     # nothing sticks out in front of the sea wall
    use &= ~inside(mx,md,fosso)&(to_line(mx,md,contra)[0] > .16)&~(inside(mx,md,estrela)&(to_line(mx,md,fosso+fosso[:1])[0] < .6))&~(sandy[1:,1:]|sandy[:-1,1:]|sandy[1:,:-1]|sandy[:-1,:-1])&(np.abs(mx) < np.array([lens.reach(d) for d in .5*(ds[1:]+ds[:-1])])+5.)
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh('Headland',points,back.reshape(-1,4).tolist(),'Costa',True)
    normal = np.empty(3*len(faces),np.float32)
    ob.data.polygons.foreach_get('normal',normal)
    ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > .84).tolist())          # broken faces catch the light one by one
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = .5*bd._fractal(1.1*X,1.1*D,32,3)
    edge = np.where(off > 0.,0.,inland-1.6*soft)
    bare = .5+1.7*head+.8*wild
    rock = np.where(off > 0.,1.,ease((bare-edge)/.5))*(1.-soft*(edge < .1))
    moat = to_line(X,D,contra)[0]
    lawn = ease((3.2+1.2*wild-moat)/.8)*ease((edge-bare)/.5)
    lawn = np.maximum(lawn,ease((bd._fractal(.22*X,.22*D,52,2)-.02)/.12)*(X < -8.)*(D < 12.))
    fields = dict(Rocha=rock,Fendas=rock*np.clip(.34+.6*ease((rise-.35)/.9),0.,1.),Jardim=lawn,Terra=np.maximum(ease((bare+.8-edge)/.9)*.7,.6*ease((bd._fractal(.4*X,.5*D,39,3)-.16)/.2)*(1.-lawn)),
                  Mato=ease((bd._fractal(.62*X+.2*D,.8*D,33,5,.62)+.3*wild+.02)/.3)*ease((edge-bare)/.8)*(1.-soft)*(1.-lawn)*.7,
                  Areia=soft*ease((inland+.6)/.3)*ease((1.9-inland)/.4),
                  Molhada=(1.-.75*soft)*ease((sea+.26+.3*wild-Z)/.2))
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])


def sands():
    """Fine golden sand, dark and shining where the last wave has left it."""
    tree = surface('Areia','ecd094',.9,texture=('dbb878',(.8,.8,.8),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band, shade = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange','VectorMath')]
    wet.attribute_name = 'Molhada'
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.       # footprints catch the low light
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .85, 1.05
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('9c7a50')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    link(gloss.outputs[0],bs.inputs['Roughness'])
    ni, nj = 64, 200
    ds = np.linspace(-66.,-11.2,nj+1)
    shore = [p for p in curve(costa,.25) if p[1] < -9.]
    left = np.array([across(muro,d)-.12 if d < -13.2 else across(muro,-13.2)-.12+(d+13.2)*1.8 for d in ds])
    right = np.array([across(shore,d)+1.7 for d in ds])
    X = left+(right-left)*np.linspace(0.,1.,ni+1)[:,None]
    D = np.broadcast_to(ds,X.shape)
    off, s = offshore(X,D)
    Z = areia(off)+.03*bd._fractal(.5*X,.5*D,71,3)*ease((-off-1.)/2.)
    ob = grid_mesh('Shore',ni,nj,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Areia')
    edge = np.clip((off+1.1+.4*np.sin(.5*s)+.25*np.sin(1.3*s+1.))/.5,0.,1.)
    pools = np.exp(-((off+2.4+.35*np.sin(.41*s)+.2*np.sin(1.1*s))/.3)**2)*np.clip(1.9*np.sin(.33*s+.8)+.5*np.sin(.9*s)-.3,0.,1.)
    ob.data.attributes.new(name='Molhada',type='FLOAT',domain='POINT').data.foreach_set('value',np.maximum(edge,.8*np.clip((pools-.4)/.25,0.,1.)).ravel())


# --- The Atlantic ----------------------------------------------------------------------------

def at_sea(u, d):
    """The point on the water that appears at u in the frame."""
    return u/lens.scale(d,mar(d)), d


bugio_at = at_sea(-4.1,37.)
# What is under way as (x, d, heading, length, share of the wake).
rota = {'navio': (*at_sea(7.,50.),5.,5.5,.7), 'veleiro alto': (*at_sea(2.5,33.),-47.,3.5,.35), 'piloto': (*at_sea(8.4,30.),196.,.95,1.), 'pesca': (15.6,-13.,64.,2.,.8), 'lancha': (*at_sea(-17.4,49.),12.,.8,.7),
        **{'vela %d'%i: (x,d,turn,l,.35) for i,(x,d,turn,l) in enumerate(((13.6,14.6,24.,1.35),(17.4,20.5,200.,1.3),(12.,25.,18.,1.05),(20.,6.4,206.,1.6),(19.2,-20.,30.,2.1),(*at_sea(-1.7,27.),22.,1.),(*at_sea(13.6,46.),200.,.9),(*at_sea(17.6,38.),16.,.95),(*at_sea(-13.4,47.),190.,.7)))}}
# Lines of surf: distance from the shore, height, share of foam and phase.
breakers = ((1.05,.08,1.,.4),(2.4,.14,1.,2.1),(4.3,.17,.9,4.4),(6.8,.17,.7,.9),(10.,.14,.45,3.3))


def costa_sul(u):
    """The waterline of the south bank and of Caparica in the frame, nearest on the left."""
    return skyline+.0012+.0112*(1.-np.exp(-np.maximum(0.,2.5-np.asarray(u,float))/9.))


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


def exposure(X, D):
    """How much of the swell reaches a place: all on the beach and the headland, little at Torre and up the river, none in the marina."""
    r, side = to_line(X,D,molhe)
    basin = (side < 0.)*(X < -5.6)*(D > 6.)*ease((16.2-D)/1.2)
    lee = ease((-5.4-X)/2.)*ease((D-1.)/3.)
    return np.clip(1.-.72*lee-basin,0.,1.)*np.interp(D,(16.,60.),(1.,.6)), basin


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
    """The sea with its swell, the surf on the beach and round the headland, the shallows and the path of the sun."""
    sea_material()
    rows = spaced((-66.,-40.,.5),(-40.,-13.,.2),(-13.,14.,.19),(14.,30.,.28),(30.,60.,.5),(60.,offing+3.,.8))
    n = 211
    X = np.array([lens.reach(d)+3. for d in rows])*np.linspace(-1.,1.,n)[:,None]
    D = np.broadcast_to(rows,X.shape)
    off, s = offshore(X,D)
    awash = np.maximum(-.4,ledges(X,D))
    r, side = to_line(X,D,molhe)
    armour = np.where(side > 0.,r-.75,9.)
    bank = (np.hypot((X-bugio_at[0]-.3)/2.5,(D-bugio_at[1])/1.7)-1.)*1.4                         # the sandbank of Bugio
    open_to, basin = exposure(X,D)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    rocky = np.where((D < -12.)&(D > -28.),.25,1.)
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    foam = rocky*open_to*np.exp(-(np.maximum(0.,off-.1+lap)/(.42+.95*wild))**2)
    foam = np.maximum(foam,open_to*np.exp(-(np.maximum(0.,awash+1.2*lap)/(.26+.5*wild))**2))
    foam = np.maximum(foam,.8*np.exp(-(np.maximum(0.,armour)/(.12+.25*wild))**2))
    foam = np.maximum(foam,.95*np.exp(-(np.maximum(0.,bank-.05)/(.16+.4*wild))**2))
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)                                                  # white water left behind by the last waves
    rocks = np.minimum(np.minimum(off,awash+.4),np.minimum(armour+.6,bank+.2))
    foam = np.maximum(foam,.9*open_to*ease((drift-.08)/.2)*np.exp(-np.maximum(0.,rocks)/2.2))
    # The swell bends round the headland: its crests follow the shore and the ledges.
    ring = np.minimum(off,np.where(D < 12.,awash+2.2,9.))
    for reach,h,share,phase in breakers:
        small = np.where(D > 20.,.5,1.)
        bend = reach*small*(1.+.14*np.sin(.31*s+phase)+.08*np.sin(.83*s+2.3*phase)+.04*np.sin(2.1*s))
        q = (ring-bend)/small**.5
        whole = np.clip(.5+.85*np.sin(.33*s+1.7*phase)+.4*np.sin(.79*s+phase),0.,1.)*open_to**1.5
        crest = np.where(q < 0.,np.exp(-(q/.18)**2),np.exp(-(q/.6)**2))
        Z += h*small*crest*(.4+.6*whole)*open_to*(off > 0.)
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.1)/.18)**2),.62*np.exp(-np.maximum(0.,q)/.75)*(q > -.1)))
    foam = np.maximum(foam,(D < -12.)*np.exp(-((off+.18+.16*np.sin(1.1*s)+.1*np.sin(2.7*s+.6))/.16)**2))
    Z += .02*np.clip((1.4-off)/1.4,0.,1.)*(D < -11.)*(D > -28.)                                     # the last wave runs up the sand
    # The long swell comes in from the west.
    swell = np.sin(1.9*(-.8*X+.6*D)+.7*np.sin(.2*X+.3*D))
    out_there = ease((np.minimum(off,armour+1.)-2.)/6.)*(1.-basin)
    Z += .045*swell*out_there*np.clip((44.-D)/34.,0.,1.)
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.6)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.1)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.55*caps*out_there*np.clip((30.-D)/20.,0.,1.))
    foam = np.maximum(foam,wakes(X,D))
    # Smooth lanes and rough patches, drawn out along the current of the Tagus.
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    away = np.clip((D-6.)/50.,0.,1.)
    u = X*np.array([lens.scale(d,mar(d)) for d in rows])
    fields = dict(
        Espuma=np.clip(foam*(1.+.4*open_to*np.exp(-np.maximum(0.,off)/.5)),0.,1.4),
        Baixio=np.clip((.8*np.exp(-np.maximum(0.,off)/np.where(D < -12.,3.,1.7))*(D < 30.)+.45*np.exp(-np.maximum(0.,awash)/.7)*(D < 14.)+.6*np.exp(-np.maximum(0.,bank)/1.1))*(1.-.6*basin),0.,1.),
        Vento=np.clip(.05+.5*np.clip(.5+1.3*tide,0.,1.)*(.2+.8*away)+.14*away+.12*np.maximum(0.,swell)*out_there,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.02*np.maximum(0.,offing-D)))**2)*np.interp(D,(-50.,-30.,30.),(.16,.5,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    level = np.array([mar(d) for d in rows])
    v = np.array([lens.see(0.,d,z)[1] for d,z in zip(rows,level)])
    use = np.zeros((n-1,rows.size-1),bool)
    shown = (off > -.75)&(v[None,:] > np.minimum(costa_sul(u),skyline+.02)-.0009)                      # the water ends at the painted shore
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= shown[i:n-1+i,j:rows.size-1+j]
    i, j = np.nonzero(use)
    m = rows.size
    faces = np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],(level+Z).ravel()[used]),1).tolist()]
    ob = mesh('Oceano Atlântico',points,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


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
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-1.,skyline+.0008),(40.,skyline+.0008),(40.,.62),(-1.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mar aberto')


# --- Openings and roofs ----------------------------------------------------------------------

def opening(f, w, h, rise, frame, mat, glass=None, n=8, out=.04, back=-.008):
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


def window(f, x, z, w, h, glass, frame='Lioz', t=.04, bars='Branco', shutter=None):
    """A window with stone jambs, a sill and glazing bars, and shutters folded back."""
    panel(f,x,-.006,z,w,h,glass)
    for s in (-1,1):
        f.box(x+s*(w+t)*.5,-.014,z,t,.028,h+2.*t,frame)
        if shutter:
            f.box(x+s*(w+.5*w+2.*t)*.5+s*.01,-.012,z,.44*w,.02,h,shutter)
    f.box(x,-.018,z+(h+t)*.5,w,.036,t,frame)
    f.box(x,-.03,z-(h+t)*.5,w+2.4*t,.06,t,frame)
    if bars:
        panel(f,x,-.012,z,.12*t+.008,h,bars)
        panel(f,x,-.012,z+.14*h,w,.12*t+.008,bars)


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


def hipped(f, x, d, z, w, l, h, o=.08, step=.13, seed=1, ends=True):
    """A roof of round tiles over a plan w x l, its eaves at z, hipped or with gables across x."""
    a, b = w*.5+o, l*.5+o
    c = [(x-a,d-b,z),(x+a,d-b,z),(x+a,d+b,z),(x-a,d+b,z)]
    f.box(x,d,z-.03,2.*a-.02,2.*b-.02,.05,'Beiral')
    if not ends:
        p, q = (x-a,d,z+h), (x+a,d,z+h)
        pantiles(f,c[0],c[1],q,p,step,seed=seed)
        pantiles(f,c[2],c[3],p,q,step,seed=seed+1)
        for s in (-1,1):
            e = x+s*(w*.5-.004)
            f.face([(e,d-s*l*.5,z-.01),(e,d+s*l*.5,z-.01),(e,d,z+h*l*.5/b)],'Cal')
    else:
        r = min(a,b)
        p, q = ((x-max(.03,a-.8*r),d,z+h),(x+max(.03,a-.8*r),d,z+h)) if w >= l else ((x,d-max(.03,b-.8*r),z+h),(x,d+max(.03,b-.8*r),z+h))
        sides = ((0,1,q,p),(1,2,q,q),(2,3,p,q),(3,0,p,p)) if w >= l else ((0,1,p,p),(1,2,q,p),(2,3,q,q),(3,0,p,q))
        for k,(i,j,u,v) in enumerate(sides):
            pantiles(f,c[i],c[j],u,v,step,seed=seed+k)
        for i,u in ((0,p),(1,q),(2,q),(3,p)) if w >= l else ((0,p),(1,p),(2,q),(3,q)):
            f.tube((c[i][0],c[i][1],z+.02),(u[0],u[1],z+h+.015),.03,'Telha',n=5)
    if hypot(p[0]-q[0],p[1]-q[1]) > .08:
        f.tube((*p[:2],z+h+.015),(*q[:2],z+h+.015),.034,'Telha clara',n=5)


# --- São Julião da Barra ---------------------------------------------------------------------

def frente(f):
    """True if the front of a frame can be seen from the camera."""
    return -f.d.dot(xyz(0.,1.,0.)) < .06


def escarpa(f, loop, foot, top, mat, skip=(), batter=.07):
    """The battered walls of a work, with a round moulding along the top."""
    low, lip = inset(loop,-batter*(top-foot)), inset(loop,-.055)
    for i in range(len(loop)):
        if i in skip:
            continue
        j = (i+1)%len(loop)
        a, b = loop[i], loop[j]
        f.face([(*low[i],foot),(*low[j],foot),(*b,top-.12),(*a,top-.12)],mat)
        f.face([(*a,top-.12),(*b,top-.12),(*lip[j],top-.09),(*lip[i],top-.09)],'Lioz')
        f.face([(*lip[i],top-.09),(*lip[j],top-.09),(*lip[j],top-.03),(*lip[i],top-.03)],'Lioz')
        f.face([(*lip[i],top-.03),(*lip[j],top-.03),(*b,top),(*a,top)],'Lioz')


def parapeito(f, loop, z, mat, skip=(), thick=.4, low=.13, high=.44, pitch=1.15, blind=()):
    """A thick parapet with embrasures that open outwards. Returns the embrasures as (x, d, heading)."""
    back, guns, n = inset(loop,thick), [], len(loop)
    for i in range(n):
        if i in skip:
            continue
        j = (i+1)%n
        a, b, p, q = [np.array(v) for v in (loop[i],loop[j],back[i],back[j])]
        size = float(np.linalg.norm(b-a))
        m = 0 if i in blind else max(1,round(size/pitch))
        at = lambda t,inner,h: (*((p+(q-p)*t) if inner else (a+(b-a)*t)).tolist(),z+h)
        f.face([at(0.,0,0.),at(1.,0,0.),at(1.,0,low),at(0.,0,low)],mat)
        f.face([at(1.,1,0.),at(0.,1,0.),at(0.,1,low),at(1.,1,low)],mat)
        f.face([at(0.,0,low),at(1.,0,low),at(1.,1,low),at(0.,1,low)],'Parapeito')
        cuts = [(k+.5)/m for k in range(m)]
        wide, tight = .19/size, .1/size
        edges = [(0.,0.)]+[e for c in cuts for e in ((c-wide,c-tight),(c+wide,c+tight))]+[(1.,1.)]
        for k in range(0,len(edges),2):
            (s,u), (t,v) = edges[k], edges[k+1]
            top, crown = high-.07, high
            f.face([at(s,0,low),at(t,0,low),at(t,0,top),at(s,0,top)],mat)
            f.face([at(v,1,low),at(u,1,low),at(u,1,crown),at(v,1,crown)],mat)
            f.face([at(s,0,top),at(t,0,top),at(v,1,crown),at(u,1,crown)],'Parapeito')
            if k or (i-1)%n in skip:
                f.face([at(u,1,low),at(s,0,low),at(s,0,top),at(u,1,crown)],mat)
            if k+2 < len(edges) or j in skip:
                f.face([at(t,0,low),at(v,1,low),at(v,1,crown),at(t,0,top)],mat)
        for c in cuts:
            x, d, _ = at(c,1,0.)
            guns.append((x,d,degrees(atan2(b[1]-a[1],b[0]-a[0]))))
    return guns


def canhao(f):
    """An iron gun on its garrison carriage, its muzzle towards -d."""
    for s in (-1,1):
        f.shape([(s*.075,-.08,.04),(s*.075,.2,.04),(s*.075,.2,.1),(s*.075,.04,.17),(s*.075,-.08,.17),(s*.045,-.08,.04),(s*.045,.2,.04),(s*.045,.2,.1),(s*.045,.04,.17),(s*.045,-.08,.17)],
                [(0,1,2,3,4),(9,8,7,6,5),(4,3,8,9),(3,2,7,8),(2,1,6,7)][::1],'Madeira')
        for d in (-.04,.15):
            f.tube((s*.07,d,.045),(s*.105,d,.045),.045,'Bronze',n=6)
    f.tube((0.,.2,.17),(0.,-.3,.2),.05,'Bronze',.034,n=7)
    f.lump(0.,.215,.17,.03,.03,.03,'Bronze',n=5,bands=2)


def guarita(f, x, d, z, turn, k=1.):
    """A round sentry box on a corbel, its door towards the platform."""
    g = f.child(x,d,z,turn)
    lathe(g,[(-.62*k,.03*k),(-.5*k,.1*k),(-.3*k,.2*k),(-.12*k,.27*k),(-.06*k,.33*k),(.0,.33*k),(.03*k,.28*k)],'Lioz',12,lid=False)
    lathe(g,[(.03*k,.28*k),(.86*k,.28*k)],'Cal antiga',12,lid=False)
    lathe(g,[(.86*k,.28*k),(.88*k,.345*k),(.94*k,.345*k),(.96*k,.3*k),(1.1*k,.27*k),(1.22*k,.2*k),(1.31*k,.1*k),(1.36*k,.045*k),(1.42*k,.06*k),(1.47*k,.05*k),(1.52*k,.01*k)],'Lioz',12)
    for a in (-75.,-25.,25.,75.):
        e = g.child(0.,0.,0.,a)
        panel(e,0.,-.276*k,.52*k,.055*k,.3*k,'Sombra')


def capitel(f, w, z0, z1, trim='Lioz', deep=.05):
    """A pilaster with base and cap."""
    f.box(0.,-deep*.5,(z0+z1)*.5,w,deep,z1-z0,trim)
    f.box(0.,-deep*.6,z0+.05,1.3*w,1.2*deep,.1,trim)
    f.box(0.,-deep*.7,z1-.04,1.4*w,1.4*deep,.08,trim)


def porta_de_armas():
    """The gate in the northern curtain: a rusticated portal with the royal arms, and the bridge over the ditch."""
    f = Frame('Porta de armas',*porta,0.,porta_turn)
    z = esplanada+.04
    # A block of dressed stone stands a little before the wall.
    prism(f,[(-.82,-.12),(.82,-.12),(.82,.42),(-.82,.42)],fundo_fosso,adarve+.52,'Muralha','Lioz')
    f.box(0.,.13,adarve+.55,1.8,.64,.08,'Lioz')
    g = f.child(0.,-.125,z)
    opening(g,.56,.5,.28,.12,'Lioz','Sombra',10,.05)
    for s in (-1,1):
        for u in (.48,.7):
            capitel(g.child(s*u,0.,0.),.1,-.04,adarve+.36-z)
    f.box(0.,-.17,adarve+.44,1.66,.12,.12,'Lioz')
    f.shape([(-.62,-.17,adarve+.59),(.62,-.17,adarve+.59),(0.,-.17,adarve+1.),(-.62,.3,adarve+.59),(.62,.3,adarve+.59),(0.,.3,adarve+1.)],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5)],'Cal antiga')
    for s in (-1,1):
        f.beam((s*.68,-.19,adarve+.6),(0.,-.19,adarve+1.05),.07,.06,'Lioz')
        lathe(f.child(s*.76,.1,adarve+.59),[(0.,.09),(.1,.06),(.16,.11),(.27,.12),(.37,.05),(.42,.01)],'Lioz',8)
    # The arms: a shield below a crown.
    g = f.child(0.,-.18,adarve+.02)
    g.shape([(-.17,-.03,.2),(.17,-.03,.2),(.17,-.03,-.02),(0.,-.03,-.2),(-.17,-.03,-.02),(-.17,.03,.2),(.17,.03,.2),(.17,.03,-.02),(0.,.03,-.2),(-.17,.03,-.02)],[(4,3,2,1,0),(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9)],'Lioz')
    g.shape([(-.1,-.036,.13),(.1,-.036,.13),(.1,-.036,-.02),(0.,-.036,-.12),(-.1,-.036,-.02)],[(4,3,2,1,0)],'Azul escuro')
    g.box(0.,-.01,.25,.26,.05,.09,'Amarelo')
    # The bridge from the ravelin: two arches and low parapets.
    g = f.child(0.,-1.3)
    ponte_de_pedra(g,2.44,.74,z,fundo_fosso,2)
    # The second bridge, from the ravelin to the road.
    (x,d), _, turn = along(revelim,1)
    g = Frame('Porta de armas',x,d,0.,turn)
    ponte_de_pedra(g.child(0.,-.72),1.7,.66,z,fundo_fosso,1)
    for s in (-1,1):
        g.box(s*.46,.14,z+.42,.2,.36,.84,'Muralha baixa')
        g.box(s*.46,.14,z+.87,.26,.42,.07,'Lioz')
        g.lump(s*.46,.14,z+.99,.09,.09,.09,'Lioz',n=8)


def ponte_de_pedra(f, l, w, z, foot, arches):
    """A stone bridge along d with round arches, its middle at the origin."""
    bay = l/arches
    for s in (-1,1):
        g = f.child(s*w*.5,0.,0.,90.*s)
        for k in range(arches):
            m = -l*.5+bay*(k+.5)
            r = min(.36*bay,z-.22-foot)
            arc = [(m-r*cos(pi*i/8),max(foot,z-.2-r)+r*sin(pi*i/8)) for i in range(9)]
            rim = [(m-bay*.5+bay*i/8,z-.06) for i in range(9)]
            g.face([(m-bay*.5,0.,foot),(arc[0][0],0.,foot),(*arc[0][:1],0.,arc[0][1]),(m-bay*.5,0.,z-.06)],'Muralha baixa')
            g.face([(arc[8][0],0.,foot),(m+bay*.5,0.,foot),(m+bay*.5,0.,z-.06),(arc[8][0],0.,arc[8][1])],'Muralha baixa')
            for i in range(8):
                g.face([(arc[i][0],0.,arc[i][1]),(arc[i+1][0],0.,arc[i+1][1]),(rim[i+1][0],0.,z-.06),(rim[i][0],0.,z-.06)],'Muralha baixa')
                if s < 0:
                    g.face([(arc[i][0],0.,arc[i][1]),(arc[i][0],w,arc[i][1]),(arc[i+1][0],w,arc[i+1][1]),(arc[i+1][0],0.,arc[i+1][1])],'Sombra')
        g.box(0.,.045,z+.09,l,.09,.3,'Cal antiga')
        g.box(0.,.045,z+.255,l,.13,.03,'Lioz')
    f.box(0.,0.,z-.03,w-.18,l,.06,'Lajedo')


def caserna(l, w, h, rise, side, rng, kind='hip', base=1.02, seed=1, storeys=1):
    """A range of vaulted casemates behind a curtain. Its front with round arches looks into the courtyard."""
    (x,d), _, turn = along(estrela,side)
    f = Frame('Casernas',x,d,adarve,turn+180.).child(0.,-base-w*.5)
    f.box(0.,0.,h*.5,l,w,h,'Cal')
    f.box(0.,0.,.05,l+.05,w+.05,.1,'Lioz')
    f.box(0.,0.,h-.05,l+.05,w+.05,.05,'Lioz')
    hipped(f,0.,0.,h+.02,l,w,rise,.07,.12,seed,kind == 'hip')
    n = max(2,round(l/.62))
    for a,m in ((0.,l),(180.,l),(90.,w),(-90.,w)):
        g = f.child((m == w)*(.5*l if a > 0. else -.5*l),(m != w)*(-.5*w if a == 0. else .5*w),0.,a)
        if not frente(g):
            continue
        if m == w:
            window(g,0.,.36+.0*h,.17,.24,vidro(rng,True),shutter='Portadas')
            continue
        for i in range(n):
            u = ((i+.5)/n-.5)*(l-.16)
            if a == 0.:
                opening(g.child(u,0.,0.),.3,.3,.15,.05,'Lioz','Porta' if i%3 == 1 else vidros[rng.choice((2,3,4))],7)
            else:
                window(g,u,.36,.16,.22,vidro(rng,True),shutter='Portadas')
            if storeys > 1:
                window(g,u,.86,.17,.26,vidro(rng,True),shutter='Portadas')
    for i in range(1,max(2,n//2)):
        u = (i/(n//2)-.5)*l
        f.box(u,.24*w,h+.72*rise,.13,.16,.36,'Cal')
        f.box(u,.24*w,h+.72*rise+.19,.17,.2,.04,'Telha')
    return f


def capela(f, l, w):
    """The end of a range serves as the chapel: a bell gable, a cross and an oculus."""
    g = f.child(.5*l+.02,0.,0.,90.)
    g.shape([(x,y,z) for y in (-.05,.09) for x,z in ((-.44,0.),(.44,0.),(.44,.86),(.24,1.),(.2,1.42),(-.2,1.42),(-.24,1.),(-.44,.86))],
            [(0,1,2,3,4,5,6,7),(15,14,13,12,11,10,9,8)]+[(i,8+i,8+(i+1)%8,(i+1)%8) for i in range(8)],'Cal')
    g.shape([(-.26,-.07,1.42),(.26,-.07,1.42),(0.,-.07,1.62),(-.26,.11,1.42),(.26,.11,1.42),(0.,.11,1.62)],[(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],'Lioz')
    e = g.child(0.,-.055,0.)
    opening(e,.26,.34,.13,.05,'Lioz','Porta')
    opening(e.child(0.,0.,1.1),.2,.12,.1,.03,'Lioz','Sombra')
    e.lump(0.,-.02,1.17,.055,.05,.07,'Bronze',n=7)
    g.tube((0.,.02,1.6),(0.,.02,1.86),.013,'Ferro',n=4)
    g.box(0.,.02,1.78,.13,.02,.02,'Ferro')


def farol():
    """The white light tower: three storeys, a gallery with a sentry box at each corner, a lantern on top."""
    f = Frame('Farol de São Julião',*centro,adarve,vira(322.)+8.)
    sq = sqrt(2.)
    lathe(f,[(0.,1.02*sq),(.14,1.02*sq),(.17,.95*sq)],'Lioz',4,pi/4)
    half = lambda z: .86-.035*z
    levels = .12, 1.02, 1.92, 2.78
    for a,b in zip(levels,levels[1:]):
        lathe(f,[(a,half(a)*sq),(b-.07,half(b)*sq)],'Cal',4,pi/4,lid=False)
        lathe(f,[(b-.07,half(b)*sq),(b-.05,(half(b)+.055)*sq),(b,(half(b)+.055)*sq),(b+.02,half(b)*sq)],'Lioz',4,pi/4,lid=False)
    for k in range(4):                                                       # dressed corners
        g = f.child(turn=90.*k)
        for i in range(11):
            z = .28+.225*i
            g.box(-half(z)+.09,-half(z)+.005,z,.2 if i%2 else .12,.03,.19,'Lioz')
            g.box(-half(z)+.005,-half(z)+.09,z,.03,.12 if i%2 else .2,.19,'Lioz')
        for j,z in enumerate((.56,1.44,2.3)):
            e = g.child(0.,-half(z)-.012)
            if frente(e):
                if j:
                    window(e,-.26,z,.22,.36,vidros[(3,5,4)[(j+k)%3]])
                    window(e,.26,z,.22,.36,vidros[(5,3,2)[(j+k)%3]])
                else:
                    opening(e.child(0.,0.,.14),.34,.42,.17,.07,'Lioz','Porta')
                    window(e,.5,.62,.16,.24,vidros[4])
                    window(e,-.5,.62,.16,.24,vidros[2])
    z = levels[-1]
    r = half(z)
    lathe(f,[(z,r*sq),(z+.1,(r+.16)*sq),(z+.16,(r+.18)*sq),(z+.2,(r+.18)*sq)],'Lioz',4,pi/4)
    z += .2
    loop = [((r+.14)*u,(r+.14)*v) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    parapeito(f,loop,z,'Cal',thick=.09,low=.12,high=.3,pitch=.34)
    for u,v in loop:
        guarita(f,1.04*u,1.04*v,z-.02,degrees(atan2(v,u))+90.,.6)
    # The watch room and the red lantern.
    lathe(f,[(z,.47*sq),(z+.62,.45*sq),(z+.64,.52*sq),(z+.7,.52*sq)],'Cal',4,pi/4)
    for k in range(4):
        e = f.child(turn=90.*k).child(0.,-.465)
        if frente(e):
            window(e,0.,z+.32,.2,.26,vidros[5])
    z += .7
    lathe(f,[(z,.42),(z+.06,.42),(z+.06,.36),(z+.12,.36)],'Vermelho do farol',12)
    lathe(f,[(z+.12,.31),(z+.56,.31)],'Lente do farol',12,lid=False)
    for i in range(12):
        a, b = [2*pi*(i+j)/12 for j in (0,1)]
        p, q = [(.33*cos(t),.33*sin(t)) for t in (a,b)]
        f.tube((*p,z+.11),(*p,z+.57),.013,'Vermelho do farol',n=4)
        f.tube((*p,z+.34),(*q,z+.34),.009,'Vermelho do farol',n=3)
    lathe(f,[(z+.54,.37),(z+.59,.42),(z+.62,.4),(z+.74,.3),(z+.84,.15),(z+.88,.07),(z+.92,.09),(z+.98,.08),(z+1.01,.02)],'Vermelho do farol',12)
    f.tube((0.,0.,z+1.),(0.,0.,z+1.3),.01,'Ferro',.005,n=4)
    ring = [(.5*cos(pi*i/6),.5*sin(pi*i/6)) for i in range(13)]
    for p,q in zip(ring,ring[1:]):
        f.tube((*p,z),(*p,z+.2),.008,'Branco',n=3)
        f.tube((*p,z+.2),(*q,z+.2),.009,'Branco',n=3)
    return adarve+z


def fortaleza(rng):
    """The star itself, its low batteries over the sea, the ravelin and the ditch."""
    f, walls = Frame('Baluartes de São Julião'), Frame('Muralhas de São Julião')
    escarpa(walls,estrela,-.1,adarve,'Muralha')
    guns = [(*g,adarve) for g in parapeito(walls,estrela,adarve,'Muralha',blind=(24,))]
    f.face([(*p,adarve) for p in nucleo],'Terreiro')
    for k,b in enumerate(baluartes):
        f.face([(*p,adarve) for p in b],'Terreiro')
        turf = inset(b,.58)
        f.face([(*p,adarve+.03) for p in turf],'Relvado')
        for i in range(5):
            a, c = turf[i], turf[(i+1)%5]
            f.face([(*a,adarve),(*c,adarve),(*c,adarve+.03),(*a,adarve+.03)],'Lioz')
    for loop,z,skip in ((bateria_oeste,1.22,(3,4,5,6,7)),(bateria_sul,1.18,(4,5,6,7,8))):
        escarpa(walls,loop,-.5,z,'Muralha baixa',skip)
        guns += [(*g,z) for g in parapeito(walls,loop,z,'Muralha baixa',skip,high=.4)]
        f.face([(*p,z) for p in loop],'Lajedo')
    # The ravelin has no wall behind, so that the fort commands it.
    escarpa(walls,revelim,fundo_fosso,esplanada+.02,'Muralha baixa')
    f.face([(*p,esplanada+.02) for p in revelim],'Saibro')
    (a,b), (c,e) = revelim[1:]
    for p,q,blind in ((revelim[0],revelim[1],False),(revelim[1],(a+.39*(c-a),b+.39*(e-b)),True),((a+.61*(c-a),b+.61*(e-b)),revelim[2],True)):
        n, t = hypot(q[0]-p[0],q[1]-p[1]), atan2(q[1]-p[1],q[0]-p[0])
        loop = [p,q,(q[0]-.3*sin(t),q[1]+.3*cos(t)),(p[0]-.3*sin(t),p[1]+.3*cos(t))]
        guns += [(*g,esplanada+.02) for g in parapeito(walls,loop,esplanada+.02,'Muralha baixa',(1,2,3),thick=.3,high=.4,blind=(0,) if blind else ())]
    for i,(x,d,turn,z) in enumerate(guns):
        g = f.child(x,d,z+.005*(i%3),turn)
        g.box(0.,.2,.02,.44,.44,.045,'Lioz')
        if rng.random() < .86:
            canhao(g.child(0.,.1,.042))
    for k in range(5):
        x, d = estrela[5*k+2]
        guarita(walls,x+.06*(centro[0]-x)/8.,d+.06*(centro[1]-d)/8.,adarve+.16,degrees(atan2(d-centro[1],x-centro[0]))+90.,1.12)
    # The ditch with its outer wall and a coping that covers the edge of the turf.
    f.face([(*p,fundo_fosso) for p in fosso],'Fosso')
    rim = inset(contra+[estrela[2],estrela[0],estrela[24],estrela[22]],-.46)[:len(contra)]
    for i in range(len(contra)-1):
        a, b, p, q = contra[i], contra[i+1], rim[i], rim[i+1]
        walls.face([(*b,fundo_fosso),(*a,fundo_fosso),(*a,esplanada+.04),(*b,esplanada+.04)],'Muralha baixa')
        walls.face([(*p,esplanada+.04),(*q,esplanada+.04),(*b,esplanada+.04),(*a,esplanada+.04)],'Lioz')
        walls.face([(*p,.2),(*q,.2),(*q,esplanada+.04),(*p,esplanada+.04)],'Muralha baixa')
    # Walls across both ends of the ditch keep the sea out.
    for a,b in ((contra[0],estrela[21]),(contra[-1],fosso[len(contra)])):
        n, turn = hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))
        g = walls.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,turn)
        g.box(0.,0.,.65,n+.2,.3,1.5,'Muralha baixa')
        g.box(0.,0.,1.42,n+.1,.38,.05,'Lioz')


def recinto(rng):
    """Inside the star: five ranges of casemates round the courtyard, the governor's house, the chapel and the well."""
    caserna(4.1,1.08,.62,.36,24,rng,'gable',1.05,3)
    caserna(2.9,1.08,.62,.36,4,rng,'gable',1.05,5)
    f = caserna(2.75,1.1,.7,.42,9,rng,'gable',1.05,7)
    caserna(2.7,1.25,1.18,.5,14,rng,'hip',1.05,9,2)                               # the governor's house
    capela(caserna(2.2,1.1,.72,.42,19,rng,'gable',1.05,11),2.2,1.1)
    f = Frame('Praça de armas',*centro,adarve)
    # Setts laid as a wind rose round the tower.
    for i in range(16):
        a, b, c = [2*pi*(i+k)/16 for k in (-.5,0.,.5)]
        r = 2.15 if i%2 == 0 else 1.75
        f.face([(1.3*cos(a),1.3*1.1*sin(a),.012),(r*cos(b),r*1.1*sin(b),.012),(1.3*cos(c),1.3*1.1*sin(c),.012)],'Calçada')
    x, d = -1.25,2.2                                                          # the head of the cistern
    g = f.child(x,d-centro[1]-.2,0.)
    lathe(g,[(0.,.34),(.05,.34),(.05,.24),(.24,.24),(.24,.28),(.29,.28)],'Lioz',8)
    for s in (-1,1):
        g.tube((s*.2,0.,.28),(s*.2,0.,.62),.018,'Ferro',n=4)
    g.tube((-.22,0.,.62),(.22,0.,.62),.018,'Ferro',n=4)


# --- People, cars and planting ---------------------------------------------------------------

panos = 'Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás'
ocupado = []                                        # ground taken by houses and trees as (x, d, radius)


def livre(x, d, r):
    return all((x-a)**2+(d-b)**2 > (r+c)**2 for a,b,c in ocupado)


def pessoa(f, rng, h=.3):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Branco','Branco')+panos)
    legs, skin = rng.choice(('Azul escuro','Azul escuro','Cal','Azul','Pele')), rng.choice(('Pele','Pele','Pele clara','Pele morena'))
    step = rng.uniform(.02,.1)*h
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


def visitantes(rng):
    """Visitors in the courtyard, on the bastions and on the bridges, and anglers on the rocks."""
    f, n = Frame('Visitantes do forte'), 0
    ranges = []
    for side,l,w in ((24,4.1,1.08),(4,2.9,1.08),(9,2.75,1.1),(14,2.7,1.25),(19,2.2,1.1)):
        (x,d), _, turn = along(estrela,side)
        t = radians(turn+180.)
        ranges.append((x+(1.05+.5*w)*sin(t),d-(1.05+.5*w)*cos(t),t,.5*l+.2,.5*w+.2))
    for _ in range(900):
        x, d = centro[0]+rng.uniform(-6.,6.), centro[1]+rng.uniform(-7.,7.)
        if n > 25 or not inside(x,d,inset(estrela,1.)) or max(abs(x-centro[0]),abs(d-centro[1])) < 1.35 or any(abs((x-a)*cos(t)+(d-b)*sin(t)) < u and abs((d-b)*cos(t)-(x-a)*sin(t)) < v for a,b,t,u,v in ranges):
            continue
        n += 1
        pessoa(f.child(x,d,adarve+.03,rng.uniform(0.,360.)),rng,.29)
    for t in (.6,1.5,2.2):
        x, d = G(rng.uniform(-.16,.16),t)
        pessoa(f.child(x,d,esplanada+.05,rng.uniform(0.,360.)),rng,.29)
    g = Frame('Pescadores')
    for x,d in ((5.7,-8.5),(7.5,-5.8),(8.3,-3.),(8.25,.2)):
        e = g.child(x,d,chao(x,d)+.02,degrees(atan2(d+2.,x-1.))+90.+rng.uniform(-14.,14.))
        pessoa(e,rng,.3)
        e.tube((.04,-.06,.17),(.05,-.62,.46),.006,'Madeira',.003,n=3)


def surfista(f, rng, k=.8):
    """A wetsuit on a board, riding a wave."""
    points = [(k*a,k*b,k*(.05+c)) for a,b,c in ((-.4,0.,0.),(-.3,.07,0.),(0.,.1,0.),(.28,.07,0.),(.44,0.,.05),(.28,-.07,0.),(0.,-.1,0.),(-.3,-.07,0.))]
    f.shape(points+[(a,b,c-.03*k) for a,b,c in points],[tuple(range(8)),tuple(range(15,7,-1)),*[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]],rng.choice(('Branco','Amarelo','Azul claro','Laranja','Turquesa')))
    for s in (-1,1):
        f.tube((s*.11*k,0.,.05*k),(s*.03*k,0.,.23*k),.02*k,'Azul escuro',.026*k,n=4)
        f.tube((0.,s*.05*k,.36*k),(s*.1*k,s*.16*k,.33*k),.013*k,'Azul escuro',n=3)
    f.tube((0.,0.,.22*k),(.03*k,0.,.4*k),.043*k,'Azul escuro',.05*k,n=6)
    f.lump(.04*k,0.,.455*k,.03*k,.03*k,.038*k,'Pele',n=6,bands=2)
    f.lump(.035*k,0.,.48*k,.034*k,.034*k,.026*k,'Cabelo claro',n=6,bands=2)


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


def autocarro(f, l, rng, paint='Amarelo'):
    """A town bus, without a name on it."""
    w, h = .24*l, .27*l
    f.box(0.,0.,.06*l+h*.5,l,w,h,paint)
    f.box(0.,0.,.06*l+h+.012*l,.9*l,.8*w,.024*l,'Branco')
    f.box(0.,0.,.22*l,.94*l,w+.012*l,.1*l,'Vidro escuro')
    f.box(.5*l,0.,.21*l,.012*l,.86*w,.14*l,'Vidro escuro')
    f.box(.5*l,0.,.305*l,.016*l,.6*w,.03*l,'Lanterna')
    for u in (-.3,.31):
        for s in (-1,1):
            f.tube((u*l,s*.4*w,.05*l),(u*l,s*.51*w,.05*l),.05*l,'Borracha',n=8)
    for s in (-1,1):
        f.box(.503*l,s*.36*w,.1*l,.012*l,.05*l,.025*l,'Luz de popa')
        f.box(-.503*l,s*.36*w,.1*l,.012*l,.04*l,.03*l,'Luz vermelha')


def candeeiro(f, h, watts=0., arms=1):
    """A street lamp on a tall mast."""
    f.tube((0.,0.,-.05),(0.,0.,h),.018,'Cinza escuro',.011,n=5)
    f.tube((0.,0.,0.),(0.,0.,.09),.034,'Cinza escuro',n=6)
    for s in (-1,1)[:arms]:
        f.line([(0.,0.,h-.04),(0.,s*.1,h+.03),(0.,s*.26,h+.04)],.009,'Cinza escuro',n=4)
        f.lump(0.,s*.3,h+.025,.045,.075,.02,'Lanterna',n=6,bands=2)
    if watts:
        glow(f,'Candeeiro da Marginal',(0.,-.3,h-.12),watts,.12,'ffc887')


def parasol(f, r, one, two='Branco', h=.5):
    f.tube((0.,0.,-.05),(.03,0.,h+.1),.01,'Branco',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a)+.02,r*sin(a),h-.04*cos(a)),(r*cos(b)+.02,r*sin(b),h-.04*cos(b)),(.03,0.,h+.12)],one if i%2 else two)


def pinheiro(x, d, h, rng, name='Pinus pinea • jardins', count=7, z=None):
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


def arvore(x, d, h, rng, family='Plátano', name='Crown clusters • jardins', count=5, z=None):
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


def palmeira(x, d, h, rng, z=None, name='Crown clusters • palmeiras'):
    """A date palm with folded fronds."""
    f = Frame('Troncos das palmeiras',x,d,(chao(x,d) if z is None else z)-.02,rng.uniform(0.,360.))
    lean, r = rng.uniform(-.05,.05)*h, .042*h**.6
    f.tube((0.,0.,0.),(lean,0.,h),r*1.1,'Casca',r*.85,n=6)
    crown = f.child(lean,0.,h,name=name)
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.5,r*1.5,r*1.7,'Palma 1',rng,n=6)
    count = 14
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


def moita(x, d, r, rng, z=None, family='Mato', name='Crown clusters • mato'):
    f = Frame(name,x,d,(chao(x,d) if z is None else z)+.2*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.1*r,r,r*rng.uniform(.7,1.),r*rng.uniform(.55,.8),'%s %d'%(family,rng.choice((1,2,2,3,4))),rng,n=5)
    f.finish_crown(first)


# --- The Marginal and the railway --------------------------------------------------------------

meio = .86                                           # half the width of the carriageway


def lancil(f, line, r, z0, z1, mat='Lioz'):
    """The upright edge of a walk along a sampled line."""
    for a,b in zip(line,line[1:]):
        p, q = beside(a,r), beside(b,r)
        face = [(*p,chao(*p)+z0),(*q,chao(*q)+z0),(*q,chao(*q)+z1),(*p,chao(*p)+z1)]
        f.face(face,mat)
        f.face(face[::-1],mat)


def alto_muro(x, d):
    return max(.98,chao(x,d)+.05)


def marginal(rng):
    """The four lanes of the coast road, its walks and the promenade on the sea wall of Carcavelos."""
    f = Frame('Avenida Marginal')
    way = [p for p in estrada if -50. < p[1] < 25.]
    ribbon(f,way,-meio,meio,.05,'Asfalto')
    for a,b in ((-meio-.36,-meio),(meio,meio+.3)):
        ribbon(f,way,a,b,.085,'Passeio')
        lancil(f,way,a,-.1,.085)
        lancil(f,way,b,-.1,.085)
    ribbon(f,way,-.035,-.012,.056,'Branco')
    ribbon(f,way,.012,.035,.056,'Branco')
    for i in range(0,len(way)-1,3):
        for r in (-.43,.43):
            ribbon(f,way[i:i+2],r-.012,r+.012,.056,'Branco')
    for d in (-36.5,-23.2,-16.6):                                             # crossings
        p = min(way,key=lambda p: abs(p[1]-d))
        for i in range(8):
            r = -meio+.12+i*(2.*meio-.24)/7.
            x, e = beside(p,r)
            f.child(x,e,chao(x,e)+.058,degrees(p[2])).box(0.,0.,0.,.42,.11,.006,'Branco')
    g = Frame('Paredão de Carcavelos')
    walk = [p for p in muro if p[1] > -50.]
    ribbon(g,walk,-1.12,-.1,alto_muro,'Calçada')
    lancil(g,walk,-1.12,-.3,.06)
    for a,b in zip(walk,walk[1:]):
        p, q, u, v = beside(a,.05), beside(b,.05), beside(a,-.14), beside(b,-.14)
        s, t = alto_muro(*beside(a,-.7)), alto_muro(*beside(b,-.7))
        g.face([(a[0],a[1],-.1),(b[0],b[1],-.1),(b[0],b[1],t+.03),(a[0],a[1],s+.03)],'Muro da praia')
        g.face([(*p,s+.03),(*q,t+.03),(*q,t+.1),(*p,s+.1)],'Lioz')
        g.face([(*p,s+.1),(*q,t+.1),(*v,t+.1),(*u,s+.1)],'Lioz')
        g.face([(*v,t-.05),(*u,s-.05),(*u,s+.1),(*v,t+.1)],'Lioz')
    for d in (-39.,-29.6,-19.4):                                               # steps down to the sand
        p = min(muro,key=lambda p: abs(p[1]-d))
        e = g.child(p[0],p[1],0.,degrees(p[2]))
        for i in range(6):
            e.box(0.,-.12-.15*i,.5-.045*i,.8-.004*i,.149,.92-.09*i,'Lioz')
    # The lane to the gate of the fort, with a gravel car park beside it.
    lane = [p for p in acesso if to_line(np.array([p[0]]),np.array([p[1]]),[q[:2] for q in estrada])[0][0] > meio+.12]
    ribbon(g,lane,-.34,.34,.05,'Calçada')
    for s in (-1,1):
        ribbon(g,lane,*sorted((s*.34,s*.42)),.075,'Lioz')
    lot = [(-4.5,-21.2),(-3.62,-20.9),(-3.7,-15.7),(-5.1,-13.9),(-6.05,-16.6)]
    prism(g,lot,.7,.99,'Lioz','Saibro')
    for i in range(9):
        x, d = -4.14,-20.2+.47*i
        if rng.random() < .85:
            carro(g.child(x,d,.99,rng.uniform(-3.,3.)+rng.choice((0.,180.))),.68,rng.choice(tintas),rng.random() < .2,False)
    for i in range(4):
        carro(g.child(-5.42+.2*i,-17.1+.62*i,.99,62.),.68,rng.choice(tintas),False,False)
    ocupado.append((-4.6,-17.6,2.1))


def transito(rng):
    """Traffic on the Marginal, cyclists and walkers on the promenade."""
    f, folk, wheels = Frame('Automóveis'), Frame('Passeantes'), Frame('Ciclistas')
    way = [(i,p) for i,p in enumerate(estrada) if -47. < p[1] < 22.]
    for r,first in ((.22,2),(.64,5),(-.22,0),(-.64,4)):
        i = first
        while i < len(way):
            p = way[i][1]
            x, d = beside(p,r)
            if visto(x,d):
                turn = degrees(p[2])+(0. if r > 0. else 180.)
                if (r,i) == (.64,5) or r == -.64 and 58 < i < 64:
                    autocarro(f.child(x,d,chao(x,d)+.05,turn),1.75,rng)
                    i += 4
                else:
                    carro(f.child(x,d,chao(x,d)+.05,turn),.72,rng.choice(tintas),rng.random() < .2)
            i += rng.randint(5,15)
    walk = [p for p in muro if p[1] > -46.]
    for i,p in enumerate(walk):
        for _ in range(rng.choice((0,1,1,2))):
            x, d = beside(p,-rng.uniform(.24,.95))
            pessoa(folk.child(x,d,alto_muro(x,d),rng.choice((90.,-90.))+rng.uniform(-40.,40.)),rng,.31)
        if i%13 == 6:
            x, d = beside(p,-.94)
            ciclista(wheels.child(x,d,alto_muro(x,d),degrees(p[2])+rng.choice((0.,180.))),.36,rng.choice(panos))
    for p in acesso[4:-2:3]:
        x, d = beside(p,rng.uniform(-.2,.2))
        pessoa(folk.child(x,d,chao(x,d)+.05,rng.uniform(0.,360.)),rng,.28)
    lamps = Frame('Candeeiros da Marginal')
    for n,i in enumerate(range(2,len(estrada),10)):
        p = estrada[i]
        if not -46. < p[1] < 22.:
            continue
        x, d = beside(p,-meio-.24)
        candeeiro(lamps.child(x,d,chao(x,d)+.08,degrees(p[2])+180.),1.7,17. if p[1] < 8. and n%2 else 0.)
    for n,p in enumerate(walk[3:-4:9]):
        x, d = beside(p,-1.02)
        candeeiro(lamps.child(x,d,alto_muro(x,d),degrees(p[2])),1.15,9. if n%2 else 0.,2)
    for i in (2,14,26):
        x, d = beside(acesso[i],.52)
        candeeiro(lamps.child(x,d,chao(x,d)+.02,degrees(acesso[i][2])),1.,7. if i == 14 else 0.)


def carruagem(f, l, cab=0):
    """A car of the suburban train along x. cab=1 has the driver at +x, -1 at the other end."""
    k = l/5.2
    def cut(x, w, h):
        return [(x,y*w*k,(.2+(z-.2)*h)*k) for y,z in ((-.4,.2),(.4,.2),(.43,.42),(.43,.98),(.34,1.16),(.14,1.22),(-.14,1.22),(-.34,1.16),(-.43,.98),(-.43,.42))]
    a, b = -l/2, l/2
    rows = [cut(a,1.,1.),cut(b,1.,1.)]
    if cab > 0:
        rows = [cut(a,1.,1.),cut(b-.34*k,1.,1.),cut(b-.05*k,.94,.93),cut(b,.9,.5)]
    elif cab < 0:
        rows = [cut(a,.9,.5),cut(a+.05*k,.94,.93),cut(a+.34*k,1.,1.),cut(b,1.,1.)]
    for r,(p,q) in enumerate(zip(rows,rows[1:])):
        nose = cab and (r > 0 if cab > 0 else r < 2)
        for i in range(10):
            j = (i+1)%10
            f.face([p[i],q[i],q[j],p[j]],'Encarnado' if nose else 'Cinza' if 4 <= i <= 6 else 'Branco')
    f.face(rows[0][::-1],'Encarnado' if cab < 0 else 'Cinza escuro')
    f.face(rows[-1],'Encarnado' if cab > 0 else 'Cinza escuro')
    if cab:
        s = 1 if cab > 0 else -1
        g = f.child(s*l/2,0.,0.,90.*s)
        g.face([(-.33*k,.022*k,.74*k),(.33*k,.022*k,.74*k),(.29*k,.042*k,1.08*k),(-.29*k,.042*k,1.08*k)],'Vidro escuro')
        for u in (-.27,.27):
            panel(g,u*k,-.012,.5*k,.12*k,.08*k,'Luz de popa' if cab < 0 else 'Luz vermelha')
    lo, hi = a+(.5 if cab < 0 else .1)*k, b-(.5 if cab > 0 else .1)*k
    for s in (-1,1):
        g = f.child(0.,s*.43*k,0.,0. if s < 0 else 180.)
        g.box(-s*(lo+hi)*.5,-.004,.5*k,hi-lo,.008,.05*k,'Encarnado')
        for i in range(9):
            x = -s*(lo+(hi-lo)*(i+.5)/9)
            if i in (1,4,7):
                panel(g,x,-.012,.66*k,.42*k,.76*k,'Amarelo')
                panel(g,x,-.018,.78*k,.28*k,.34*k,vidros[4])
            else:
                panel(g,x,-.012,.78*k,.46*k,.3*k,vidros[3 if i%2 else 5])
    for x in (a+.8*k,b-.8*k):
        f.box(x,0.,.12*k,k,.62*k,.16*k,'Cinza escuro')
    f.box(0.,0.,1.25*k,.4*l,.42*k,.08*k,'Cinza')


def ferrovia(rng):
    """The line from Lisbon to Cascais: two tracks with their wires, and a train on its way to Cascais."""
    f = Frame('Linha de Cascais')
    way = [p for p in linha if p[1] > -52. and p[0] > -30.]
    ribbon(f,way,-.98,.98,.06,'Balastro')
    lancil(f,way,-.98,-.12,.06,'Balastro')
    lancil(f,way,.98,-.12,.06,'Balastro')
    fine = [p for p in curve([p[:2] for p in way],.27)]
    for t in (-.43,.43):
        for p in fine:
            x, d = beside(p,t)
            f.child(x,d,chao(x,d)+.075,degrees(p[2])).box(0.,0.,0.,.09,.58,.05,'Travessa')
        for r in (-.17,.17):
            ribbon(f,way,t+r-.016,t+r+.016,.125,'Inox')
    # Four cars on the far track, the driver looking at us.
    i = min(range(len(linha)),key=lambda i: abs(linha[i][1]+36.4))
    l = 2.75
    for k in range(4):
        c, h = i+round((k+.5)*(l+.08)/.4), round(.36*l/.4)
        (a,b), (p,q) = beside(linha[c-h],-.43), beside(linha[c+h],-.43)
        x, d = .5*(a+p), .5*(b+q)
        carruagem(Frame('Comboio da linha',x,d,chao(x,d)+.1,degrees(atan2(q-b,p-a))),l,-1 if k == 0 else 1 if k == 3 else 0)
    g = Frame('Catenária')
    posts = way[4::12]
    for a,b in zip(posts,posts[1:]):
        e = g.child(a[0],a[1],chao(*a[:2]),degrees(a[2]))
        for s in (-1,1):
            e.tube((0.,s*1.1,-.1),(0.,s*1.1,1.36),.024,'Inox',.018,n=5)
            e.tube((0.,s*1.1,1.24),(0.,s*.4,1.24),.011,'Inox',n=4)
            for h in (1.02,1.2):
                p, q = beside(a,s*.43), beside(b,s*.43)
                g.tube((*p,chao(*p)+h),(*q,chao(*q)+h),.0045,'Ferro',n=3)


# --- Villas ------------------------------------------------------------------------------------

def casa(f, w, l, floors, wall, rng, h=.4, kind='hip', porch=False, base=.5, shutter=None, tiles=None, balcony=.4):
    """A house, its front at d = 0 towards -d. Only the walls that can be seen get windows."""
    top = floors*h+.06
    f.box(0.,l*.5,top*.5-base*.5,w,l,top+base,wall)
    f.box(0.,l*.5,.06-base*.5,w+.03,l+.03,base+.12,'Lioz')
    if kind == 'flat':
        for x,d,a,b in ((0.,.03,w+.04,.08),(0.,l-.03,w+.04,.08),(-w*.5+.03,l*.5,.08,l-.12),(w*.5-.03,l*.5,.08,l-.12)):
            f.box(x,d,top+.07,a,b,.16,wall)
        f.box(0.,l*.5,top+.01,w-.12,l-.12,.03,'Terra batida')
        f.box(rng.uniform(-.2,.2)*w,.66*l,top+.17,.32,.36,.32,'Cal antiga')
    elif tiles:
        a, b = w*.5+.07, l*.5+.07
        rise, r = .36*min(w,l), min(a,b)
        f.box(0.,l*.5,top+.01,w+.08,l+.08,.05,'Beiral')
        c = [(-a,-.07,top+.03),(a,-.07,top+.03),(a,l+.07,top+.03),(-a,l+.07,top+.03)]
        m = l*.5
        p, q = ((-max(.03,a-.8*r),m,top+rise),(max(.03,a-.8*r),m,top+rise)) if a >= b else ((0.,m-max(.03,b-.8*r),top+rise),(0.,m+max(.03,b-.8*r),top+rise))
        for face in (((c[0],c[1],q,p),(c[1],c[2],q),(c[2],c[3],p,q),(c[3],c[0],p)) if a >= b else ((c[0],c[1],p),(c[1],c[2],q,p),(c[2],c[3],q),(c[3],c[0],p,q))):
            f.face(face,tiles)
    else:
        hipped(f,0.,l*.5,top+.03,w,l,.38*min(w,l),.09,.12,rng.randrange(99),kind == 'hip')
        f.box(rng.uniform(-.3,.3)*w,l*rng.uniform(.4,.6),top+.36*min(w,l),.13,.16,.36,'Cal')
    shutter = shutter if shutter is not None else rng.choice(('','','Portadas','Azul','Encarnado'))
    for x,d,a,m in ((0.,0.,0.,w),(w*.5,l*.5,90.,l),(-w*.5,l*.5,-90.,l),(0.,l,180.,w)):
        e = f.child(x,d,0.,a)
        if not frente(e):
            continue
        n = max(1,round((m-.1)/.46))
        door = rng.randrange(n)
        for j in range(floors):
            for i in range(n):
                u, z = ((i+.5)/n-.5)*(m-.1), (j+.55)*h
                if j == 0 and a == 0. and (i == door or porch):
                    opening(e.child(u,0.,.04),.2,.2,.1,.03,'Lioz','Porta' if i == door else vidro(rng,True),6,.02)
                    continue
                window(e,u,z,.15,.21,vidro(rng),t=.025,bars='Branco',shutter=shutter or None)
                if j == floors-1 and floors > 1 and a in (0.,90.,-90.) and rng.random() < balcony*(a == 0.):
                    e.box(u,-.07,z-.16,.32,.14,.02,'Lioz')
                    e.box(u,-.135,z-.09,.32,.01,.012,'Ferro')
                    for t in (-.15,-.075,0.,.075,.15):
                        e.tube((u+t,-.135,z-.15),(u+t,-.135,z-.09),.004,'Ferro',n=3)
    if porch:                                                                  # a tiled veranda on round arches
        g = f.child(0.,-.42)
        n = max(2,round(w/.55))
        for i in range(n+1):
            x = (i/n-.5)*(w-.1)
            g.box(x,0.,.17,.07,.07,.34,wall)
        g.box(0.,0.,.38,w,.08,.09,wall)
        for s in (-1,1):
            g.box(s*(w*.5-.03),.21,.38,.06,.42,.09,wall)
        pantiles(g,(-w*.5-.05,-.08,.43),(w*.5+.05,-.08,.43),(w*.5+.05,.42,.58),(-w*.5-.05,.42,.58),.12,seed=rng.randrange(99))
        g.box(0.,.2,.02,w+.1,.56,.05,'Lajedo')
    return top


def jardim(f, w, l, rng, pool=True, z=.0):
    """The garden of a villa: a wall with hedges behind it, a lawn, a pool and something in flower."""
    for x,d,a,b in ((0.,-l*.5,w,.07),(0.,l*.5,w,.07),(-w*.5,0.,.07,l),(w*.5,0.,.07,l)):
        f.box(x,d,z+.06,a,b,.36,'Cal antiga')
        f.box(x,d,z+.25+.005*(a < b),a+.03,b+.03,.03,'Lioz')
    if pool:
        x, d = rng.choice((-1,1))*.24*w, -.3*l
        f.box(x,d,z+.02,1.1,.66,.05,'Lajedo')
        f.box(x,d,z+.047,.9,.46,.012,'Piscina')


def vivendas(rng):
    """White villas with tiled roofs and verandas among the pines, on both sides of the railway."""
    walls = 'Cal','Cal','Cal','Cal','Cal antiga','Creme','Rosa velho','Ocre','Azul pálido'
    def plot(line, i, r, w, l, face, floors=(2,2,1,3), porch=.5, deep=1.):
        p = line[i]
        x, d = beside(p,r)
        turn = degrees(p[2])+(0. if face > 0 else 180.)+rng.uniform(-5.,5.)
        if not visto(x,d,1.5,2.) or not livre(x,d,.5*hypot(w,l)*.8) or fundo(x,d) < 1.6 or d > 7.5:
            return
        f = Frame('Vivendas',x,d,0.,turn)
        spots = [(x+a*cos(p[2])-b*sin(p[2]),d+a*sin(p[2])+b*cos(p[2])) for a in (-w*.4,w*.4) for b in (-l*.4,l*.4)]
        z = [chao(*q) for q in spots]
        level = .6*max(z)+.4*min(z)
        g = f.child(0.,0.,level)
        jardim(g,w*1.55,l*1.9*deep,rng,rng.random() < .55)
        flat = rng.random() < .16
        casa(g.child(0.,-.36*l),w,l,rng.choice(floors),'Cal' if flat else rng.choice(walls),rng,kind='flat' if flat else 'hip',porch=not flat and rng.random() < porch,base=.4+max(z)-min(z))
        for u,v in rng.sample([(-.6,-.72),(.6,-.72),(-.62,.78),(.62,.78),(-.64,0.),(.64,0.)],rng.choice((1,2,2,3))):       # trees in the corners of the garden
            q, r = x+u*w*cos(radians(turn))-v*l*deep*sin(radians(turn)), d+u*w*sin(radians(turn))+v*l*deep*cos(radians(turn))
            if rng.random() < .3:
                pinheiro(q,r,rng.uniform(1.2,1.7),rng,'Pinus pinea • vivendas',4,level)
            else:
                arvore(q,r,rng.uniform(.6,.95),rng,rng.choice(('Plátano','Mato')),'Crown clusters • vivendas',3,level)
        if rng.random() < .6:                                              # a wing at right angles
            s = rng.choice((-1,1))
            casa(g.child(s*(.5*w+.32),-.05*l,.007),.68,.72*l,1,'Cal',rng,base=.4+max(z)-min(z))
        ocupado.append((x,d,.62*hypot(w,l)))
    # Between the road and the tracks, looking over the beach.
    for i in range(6,len(estrada),9):
        p = estrada[i]
        if -50. < p[1] < -15.:
            gap = min(hypot(p[0]-q[0],p[1]-q[1]) for q in linha)
            if gap > 4.:
                plot(estrada,i,-(.5*(gap-.98+meio+.4)),1.45,1.15,1,(2,2,3),.7,.72)
    # Inland, in rows on both sides of two residential streets.
    for r,face in ((-2.5,1),(-6.3,-1),(-8.9,1),(-12.4,-1),(-15.,1)):
        for i in range(4+int(-r)%5,len(linha),9):
            p = linha[i]
            if -52. < p[1] < -7.:
                plot(linha,i,r+rng.uniform(-.15,.15),rng.uniform(1.3,1.8),rng.uniform(1.1,1.35),face)
    f = Frame('Ruas de Carcavelos')
    way = [p for p in linha if p[1] > -54. and p[0] > -31.]
    for r in (-4.4,-10.65):
        ribbon(f,way,r-.42,r+.42,.045,'Asfalto')
        for a,b in ((r-.62,r-.42),(r+.42,r+.62)):
            ribbon(f,way,a,b,.07,'Passeio')
        cars = Frame('Automóveis')
        for i in range(3,len(way)-2,5):
            x, d = beside(way[i],r+rng.choice((-.3,.3)))
            if rng.random() < .5 and visto(x,d):
                carro(cars.child(x,d,chao(x,d)+.045,degrees(way[i][2])+rng.choice((0.,180.))),.68,rng.choice(tintas),rng.random() < .2,False)
        for k,i in enumerate(range(5,len(way)-2,13)):
            x, d = beside(way[i],r+.52)
            if visto(x,d):
                candeeiro(Frame('Candeeiros das ruas',x,d,chao(x,d)+.05,degrees(way[i][2])),1.2,8. if k%2 == 0 else 0.)


# --- Carcavelos --------------------------------------------------------------------------------

def carcavelos(rng):
    """A summer afternoon: parasols on the dry sand, volleyball courts, walkers along the water and surfers on the breakers."""
    folk, shades = Frame('Banhistas'), Frame('Guarda-sóis')
    spots = [(.9,-23.4,1.7),(2.9,-34.2,1.6),(-.9,-17.6,1.),(3.2,-19.8,.7),(*fortim_at,1.9)]     # kept free for the nets, the surf school, the lifeguard and the fort
    def clear(x, d, gap):
        if any((x-a)**2+(d-b)**2 < max(gap,r)**2 for a,b,r in spots):
            return False
        spots.append((x,d,gap))
        return True
    colours = (('Encarnado','Branco'),('Azul','Branco'),('Amarelo','Laranja'),('Verde','Branco'),('Turquesa','Branco'),('Rosa forte','Amarelo'),('Azul claro','Amarelo'),('Laranja','Branco'),('Lilás','Branco'),('Azul escuro','Branco'))
    shore = [p for p in curve(costa,.25) if p[1] < -9.]
    n = 0
    for _ in range(6000):
        if n > 92:
            break
        d = -45.+31.6*rng.random()**.85
        a, b = across(muro,d)+.5, across(shore,d)
        x = a+(b-a)*rng.random()
        z, off = na_areia(x,d)
        if off > -1.7 or not visto(x,d) or not clear(x,d,.74):
            continue
        n += 1
        if n%5 < 4:
            parasol(shades.child(x,d,z,rng.uniform(0.,45.)),rng.uniform(.33,.42),*rng.choice(colours),h=rng.uniform(.46,.55))
        for k in range(rng.choice((1,2,2))):
            t = 2.1*k+rng.random()
            q = .3+.08*rng.random()
            u, v = x+q*cos(t), d+q*sin(t)
            banhista(folk.child(u,v,na_areia(u,v)[0],rng.uniform(-40.,40.)+(180. if rng.random() < .3 else 0.)),rng,rng.choice(('lie','lie','sit','sit','stand')))
    for k in range(210):
        d = rng.uniform(-44.,-12.6)
        x = across(shore,d)-(rng.uniform(.1,1.5) if k%3 else -rng.uniform(.3,2.))
        z, off = na_areia(x,d)
        if not visto(x,d) or not clear(x,d,.46) or fundo(x,d) > 1.6 or d < -28. and x > 4.5:
            continue
        if off > .12:
            banhista(folk.child(x,d,.02,rng.uniform(0.,360.)),rng,'wade')
        else:
            banhista(folk.child(x,d,z,rng.choice((0.,180.))+rng.uniform(-30.,30.)),rng,'stand')
    # Two nets for beach volleyball with their courts marked by tapes.
    g = Frame('Voleibol de praia')
    for x,d,turn in ((.9,-22.7,82.),(1.1,-25.2,82.)):
        e = g.child(x,d,na_areia(x,d)[0]+.01,turn)
        for s in (-1,1):
            e.tube((s*.82,0.,0.),(s*.82,0.,.56),.014,'Azul',n=5)
            e.box(s*.86,0.,.012,.025,2.3,.012,'Azul')
            e.box(0.,s*1.15,.012,1.72,.025,.012,'Azul')
        e.box(0.,0.,.44,1.64,.008,.17,'Branco')
        for z in (.36,.44,.52):
            e.box(0.,0.,z,1.66,.014,.014,'Azul')
        for a,b in ((-.4,-.7),(.45,-.5),(-.5,.6),(.35,.85)):
            banhista(e.child(a,b,0.,0. if b > 0 else 180.),rng,'stand')
    # The surf school keeps its boards in the sand beside a blue awning.
    g = Frame('Escola de surf',2.9,-34.2,na_areia(2.9,-34.2)[0],-70.)
    for i in range(8):
        k = g.child(.27*i-1.,-.1,0.,86.)
        k.shape([(.0,-.07,-.05),(.0,.07,-.05),(.02,.085,.42),(.04,0.,.7),(.02,-.085,.42)],[(0,1,2,3,4),(4,3,2,1,0)],('Amarelo','Branco','Azul claro','Laranja','Turquesa','Branco','Encarnado','Verde')[i])
    g.shape([(-.65,.35,.42),(.85,.35,.42),(.85,1.25,.42),(-.65,1.25,.42),(.1,.8,.78)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Azul')
    for x in (-.62,.82):
        for d in (.38,1.22):
            g.tube((x,d,-.02),(x,d,.44),.014,'Branco',n=4)
    g = Frame('Nadador-salvador',3.2,-19.8,na_areia(3.2,-19.8)[0],70.)
    for s in (-1,1):
        for t in (-1,1):
            g.tube((s*.2,t*.2,-.05),(s*.13,t*.13,.62),.017,'Branco',n=4)
    g.box(0.,0.,.64,.36,.36,.035,'Encarnado')
    g.box(0.,.17,.79,.34,.025,.3,'Encarnado')
    banhista(g.child(0.,.02,.65),rng,'sit',.32)
    g.tube((.42,.2,0.),(.42,.2,1.3),.012,'Branco',n=4)
    g.face([(.42,.2,1.02),(.76,.24,1.),(.76,.24,1.24),(.42,.2,1.28)],'Verde')
    g.face([(.42,.2,1.28),(.76,.24,1.24),(.76,.24,1.),(.42,.2,1.02)],'Verde')
    # Wooden bars on the promenade with terraces under parasols.
    for d,l,tone in ((-37.6,2.3,'Azul'),(-28.8,2.,'Branco'),(-20.6,2.2,'Encarnado')):
        p = min(muro,key=lambda p: abs(p[1]-d))
        x, e = beside(p,.72)
        g = Frame('Bares de praia',x,e,na_areia(x,e)[0],degrees(p[2]))
        z = .56
        for a in (-.46,0.,.46):
            for b in (-.44,.44):
                g.box(a*l,b,.2,.07,.07,.9,'Madeira')
        g.box(0.,0.,z,l,1.05,.05,'Madeira')
        g.box(-.2*l,.12,z+.26,.52*l,.62,.48,'Branco')
        g.box(-.2*l,.1,z+.53,.58*l,.78,.05,'Madeira')
        for i in range(4):
            panel(g,(-.4+.133*i)*l,-.197,z+.28,.11*l,.3,vidros[(3,5,4,3)[i]])
        g.box(-.2*l,-.3,z+.46,.56*l,.24,.02,tone)
        for i in range(3):
            u, v = (.16+.13*i)*l, -.2+.32*(i%2)
            parasol(g.child(u,v,z+.02),.27,tone,'Branco',.44)
            g.box(u+.1,v,z+.16,.16,.16,.02,'Branco')
            pessoa(g.child(u-.1,v-.05,z+.02,rng.uniform(0.,360.)),rng,.28)
        g.box(0.,-.51,z+.17,l,.015,.02,'Branco')
        for i in range(9):
            g.tube(((i/8-.5)*l,-.51,z),((i/8-.5)*l,-.51,z+.17),.008,'Branco',n=3)
        glow(g,'Bar da praia',(.1*l,-.4,z+.42),7.,.12,'ffc27c')
    f = Frame('Surfistas')
    for d,r in ((-15.6,2.5),(-18.8,4.4),(-22.4,4.3),(-24.8,6.9),(-26.6,4.4),(-20.2,6.9),(-13.2,4.4)):
        x = across(shore,d)+r+.1
        surfista(f.child(x,d,.16,rng.uniform(150.,205.)),rng)
    for k in range(15):                                                       # waiting behind the break
        d = rng.uniform(-27.,-12.)
        g = f.child(across(shore,d)+rng.uniform(7.2,11.),d,.04,rng.uniform(-40.,40.)+180.)
        g.lump(0.,0.,0.,.27,.06,.025,rng.choice(('Branco','Amarelo','Azul claro','Laranja')),n=8,bands=2)
        g.tube((-.12,0.,.02),(.04,0.,.14),.036,'Azul escuro',.04,n=6)
        g.lump(.065,0.,.185,.027,.027,.032,'Cabelo',n=6,bands=2)


fortim_at = 6.05,-31.


def fortim():
    """The little round fort at the western end of the beach."""
    x, d = fortim_at
    f = Frame('Forte do Junqueiro',x,d,0.,20.)
    lathe(f,[(-.5,1.2),(.98,1.07)],'Muralha baixa',28,lid=False)
    lathe(f,[(.98,1.07),(1.,1.11),(1.06,1.11),(1.08,1.07),(1.12,1.07)],'Lioz',28,lid=False)
    f.face([(1.*cos(2*pi*i/28),1.*sin(2*pi*i/28),1.12) for i in range(28)],'Lajedo')
    n = 14
    for i in range(n):                                                         # merlons and the gaps between them
        a, b = 2*pi*(i+.16)/n, 2*pi*(i+.84)/n
        ring = [(r*cos(t),r*sin(t)) for t,r in ((a,1.07),(.5*(a+b),1.075),(b,1.07),(b,.86),(.5*(a+b),.86),(a,.86))]
        prism(f,ring,1.12,1.42,'Muralha baixa','Parapeito')
    g = f.child(.05,.1,1.12,-12.)
    g.box(0.,0.,.22,.8,.62,.44,'Cal')
    hipped(g,0.,0.,.46,.8,.62,.26,.05,.1,4)
    opening(g.child(0.,-.312,0.),.17,.2,.085,.03,'Lioz','Porta')
    for u in (-.26,.26):
        window(g.child(0.,-.306),u,.24,.1,.15,vidros[5],t=.02)
    guarita(f,-.98,-.42,1.1,-65.,.62)
    glow(f,'Forte do Junqueiro',(-2.1,-1.5,.7),13.,.3,'ffcb92',(0.,0.,.7),dawn=.16,evening=.05)


def rochas(rng):
    """Slabs of limestone broken from the beds: round the headland, below the little fort and on the ledges."""
    f = Frame('Rochas')
    def slab(x, d, z, s, mat, n=6, flat=.5):
        f.child(x,d,z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.6,.95),s*rng.uniform(.7,1.)*flat,mat,rng,n=n)
    def bed(x, d, z, l, w, h, turn, wet=False):
        """A slab with a flat top, a rough edge and an undercut foot."""
        g, n = f.child(x,d,z,turn), rng.choice((5,6,7))
        turns, size = [2*pi*(i+rng.uniform(-.26,.26))/n for i in range(n)], [rng.uniform(.8,1.12) for _ in range(n)]
        tilt = rng.uniform(-.04,.04), rng.uniform(-.03,.05)
        level = lambda k,z: [(.5*l*k*q*cos(a),.5*w*k*q*sin(a),z+tilt[0]*l*cos(a)+tilt[1]*w*sin(a)) for a,q in zip(turns,size)]
        points = level(.92,-.5*h)+level(1.,.7*h)+level(.94,h)
        g.shape(points,[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in (0,1) for i in range(n)],'Rocha molhada' if wet else rng.choice(('Rocha','Rocha cinza')))
        g.face(points[2*n:],'Rocha' if wet else rng.choice(('Rocha clara','Rocha clara','Rocha cinza')))
    line = curve(costa,.2)
    for p in line:
        x, d = p[:2]
        stony = -12.8 < d < 14. and x > -7.2 or -40. < d < -28.
        if not stony or areal(x,d) > .3:
            continue
        crowd = float(bd._noise(np.array([.6*x]),np.array([.6*d]),97)[0])
        for _ in range(1 if crowd < .3 else 2 if crowd < .5 else 3):
            r = rng.gauss(.05,.34)
            s = rng.uniform(.1,.26)*(rng.uniform(1.3,1.9) if rng.random() < .16 else 1.)
            a, b = beside(p,r)
            wet = r > -.1
            slab(a,b,mar(b)+(.03 if wet else .26)*rng.random(),s,'Rocha molhada' if wet and rng.random() < .75 else rng.choice(('Rocha','Rocha clara')),flat=.7)
        for _ in range((rng.random() < .75)+(rng.random() < .45) if d > -13. else 0):       # beds of rock, stepping back from the sea
            r = rng.uniform(.2,2.1)
            a, b = beside(p,-r)
            if not inside(a,b,bateria_oeste) and not inside(a,b,bateria_sul) and not inside(a,b,inset(estrela,-.5)) and not inside(a,b,fosso) and (b > -11.4 or a > 4.):
                bed(a,b,chao(a,b)-.02,rng.uniform(.5,1.15),rng.uniform(.36,.7),rng.uniform(.07,.17),degrees(p[2])+rng.uniform(-22.,22.),r < .4)
    for i in range(70):                                                        # the rocks that carry the little fort
        a, r = rng.uniform(0.,2*pi), rng.uniform(1.05,2.1)
        x, d = fortim_at[0]+r*cos(a), fortim_at[1]+1.15*r*sin(a)
        if x < fortim_at[0]-1.95 and rng.random() < .7:
            continue
        slab(x,d,.4-.3*(r-1.05)+rng.uniform(-.1,.1),rng.uniform(.18,.42),'Rocha molhada' if r > 1.8 else rng.choice(('Rocha','Rocha clara','Rocha cinza')),flat=.8)
    for a,b,l,w,turn in lajes:
        t = radians(turn)
        for _ in range(int(20*l*w)+7):
            q, v = sqrt(rng.random())*1.02, rng.uniform(0.,2*pi)
            x, d = a+q*l*cos(v)*cos(t)-q*w*sin(v)*sin(t), b+q*l*cos(v)*sin(t)+q*w*sin(v)*cos(t)
            slab(x,d,mar(d)+.02+.14*(1.-q),rng.uniform(.16,.36),'Rocha molhada' if q > .6 or rng.random() < .4 else rng.choice(('Rocha','Rocha clara')),flat=.42)


# --- Torre, the pool and the marina ------------------------------------------------------------

cais = curve([(-12.9,8.7),(-13.2,11.),(-12.5,13.2),(-10.,14.4),(-7.6,15.1),(-6.5,16.)],.4)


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


def veleiro(f, l, band, wind=1., crew=True):
    """A yacht under full sail."""
    casco(f,l,.25*l,'Branco',band,.8,True)
    f.box(-.02*l,0.,.12*l,.3*l,.14*l,.05*l,'Branco')
    m = 1.34*l
    f.tube((.08*l,0.,.1*l),(.05*l,.05*l*wind,m),.01*l,'Inox',.006*l,n=4)
    f.tube((.08*l,0.,.22*l),(-.4*l,.07*l*wind,.24*l),.011*l,'Inox',n=4)
    pano(f,(.06*l,0.,.26*l),(-.39*l,.08*l*wind,.27*l),(.045*l,.05*l*wind,.99*m),(0.,.09*l*wind,0.),'Pano',4,band)
    pano(f,(.5*l,0.,.16*l),(.02*l,.13*l*wind,.22*l),(.09*l,.04*l*wind,.9*m),(0.,.08*l*wind,0.),'Pano',4)
    if crew:
        for x,h in ((-.33,.2),(-.2,.18)):
            f.tube((x*l,-.08*l*wind,.12*l),(x*l,-.09*l*wind,h*l),.024*l,'Encarnado',.03*l,n=6)
            f.lump(x*l,-.09*l*wind,(h+.026)*l,.019*l,.019*l,.023*l,'Pele',n=6)


def atracado(f, l, band, rng, sail=True):
    """A yacht at its berth, sails furled. Few faces, there are many of them."""
    prism(f,[(-.5*l,-.13*l),(.12*l,-.15*l),(.36*l,-.09*l),(.52*l,0.),(.36*l,.09*l),(.12*l,.15*l),(-.5*l,.13*l)],-.02*l,.13*l,rng.choice(('Branco','Branco','Branco','Azul escuro')),'Branco')
    f.box(-.02*l,0.,.16*l,.4*l,.17*l,.07*l,'Branco')
    f.box(-.02*l,0.,.165*l,.34*l,.176*l,.03*l,'Vidro escuro')
    if not sail:
        f.box(-.08*l,0.,.25*l,.24*l,.17*l,.12*l,'Branco')
        f.box(-.06*l,0.,.255*l,.21*l,.176*l,.05*l,'Vidro escuro')
        return
    h = l*rng.uniform(1.25,1.5)
    f.tube((.08*l,0.,.13*l),(.08*l,0.,h),.014*l,'Inox',.009*l,n=4)
    f.tube((.08*l,0.,.27*l),(-.38*l,0.,.28*l),.026*l,band,n=5)
    f.tube((.09*l,-.09*l,.72*h),(.09*l,.09*l,.72*h),.006*l,'Inox',n=3)
    for x in (.5,-.48):
        f.tube((.08*l,0.,.98*h),(x*l,0.,.13*l),.004*l,'Inox',n=3)


def marina(rng):
    """The beach of Torre, the ocean pool, the mole with its light and the yachts behind it."""
    f = Frame('Porto de recreio de Oeiras')
    top = lambda x,d: mar(d)+.44
    for a,b in zip(cais,cais[1:]):                                         # the quay
        f.face([(*b[:2],mar(b[1])-.5),(*a[:2],mar(a[1])-.5),(*a[:2],top(*a[:2])),(*b[:2],top(*b[:2]))][::-1],'Pedra do molhe')
    ribbon(f,cais,-1.3,0.,top,'Calçada')
    ribbon(f,cais,-.14,.03,lambda x,d: top(x,d)+.04,'Lioz')
    line, h = curve(molhe,.35), .62
    for p,q in zip(line,line[1:]):
        for r0,r1,z0,z1,mat,cap in ((-.42,.5,-.8,h,'Pedra do molhe','Lajedo'),(.3,.5,h,h+.24,'Pedra do molhe','Lioz')):
            a, b, c, e = beside(p,r0), beside(q,r0), beside(q,r1), beside(p,r1)
            s, t = mar(p[1]), mar(q[1])
            f.face([(*b,t+z0),(*a,s+z0),(*a,s+z1),(*b,t+z1)],mat)
            f.face([(*e,s+z0),(*c,t+z0),(*c,t+z1),(*e,s+z1)],mat)
            f.face([(*a,s+z1),(*e,s+z1),(*c,t+z1),(*b,t+z1)],cap)
    x, d, _ = line[-1]
    g = f.child(x,d,mar(d))
    lathe(g,[(-.8,.72),(h+.004,.68)],'Pedra do molhe',14)
    t = Frame('Farolim da marina',x,d,mar(d)+h)
    lathe(t,[(0.,.2),(.08,.2),(.1,.14),(.86,.11),(.88,.16),(.92,.16)],'Encarnado',10)
    lathe(t,[(.92,.075),(1.06,.075)],'Luz vermelha',8)
    lathe(t,[(1.06,.1),(1.14,.03),(1.17,.01)],'Encarnado',8)
    rocks = Frame('Enrocamento')
    for p in line:
        for _ in range(4):
            r = .5+abs(rng.gauss(0.,.3))
            a, b = beside(p,r)
            s, z = rng.uniform(.13,.26), max(-.08,.42-.6*(r-.5))+rng.uniform(-.06,.06)
            rocks.child(a+rng.uniform(-.1,.1),b+rng.uniform(-.1,.1),mar(b)+z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.65,.95),s*rng.uniform(.55,.85),
                'Rocha molhada' if z < .06 else rng.choice(('Enrocamento','Enrocamento claro')),rng,n=6)
    for i in range(26):
        a, r = rng.uniform(-.7*pi,.8*pi), .7+abs(rng.gauss(0.,.28))
        s, z = rng.uniform(.14,.26), max(-.08,.4-.6*(r-.7))
        rocks.child(x+r*cos(a),d+r*sin(a),mar(d+r*sin(a))+z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*.8,s*.72,'Rocha molhada' if z < .06 else rng.choice(('Enrocamento','Enrocamento claro')),rng,n=6)
    # Pontoons with yachts on both sides.
    boats, deck = Frame('Veleiros da marina'), Frame('Pontões')
    bands = 'Azul','Azul escuro','Branco','Encarnado','Verde','Azul claro'
    for d,a,b in ((9.9,-12.4,-9.2),(11.15,-12.7,-7.9),(12.4,-12.3,-7.6),(13.35,-11.4,-7.5)):
        z = mar(d)
        deck.child((a+b)*.5,d,z+.1).box(0.,0.,0.,b-a,.17,.07,'Pontão')
        n = int((b-a)/.4)
        for i in range(n):
            for s in ((-1,1) if d < 13. else (-1,)):
                if rng.random() < .1:
                    continue
                l = rng.uniform(.74,1.02)
                y = d+s*(.1+.5*l)
                if to_line(np.array([a+(i+.5)*.4]),np.array([y]),molhe)[0][0] < .75:
                    continue
                atracado(boats.child(a+(i+.5)*.4,y,mar(y)+.015,90.*s+rng.uniform(-2.,2.)),l,rng.choice(bands),rng,rng.random() < .84)
    # Restaurants under one long awning on the quay, with offices above.
    g = Frame('Esplanadas da marina')
    for i in range(11,len(cais)-4,3):
        x, d = beside(cais[i],-1.75)
        e = g.child(x,d,top(x,d)-.02,degrees(cais[i][2]))
        e.box(0.,.3,.33,1.2,.9,.72,rng.choice(('Cal','Cal','Creme')))
        e.box(0.,.3,.71,1.26,.96,.05,'Lioz')
        for u in (-.4,0.,.4):
            panel(e,u,-.156,.2,.3,.28,vidros[rng.choice((3,5,4))])
            window(e.child(0.,-.15),u,.54,.16,.16,vidro(rng),t=.02,bars=None)
        e.box(0.,-.36,.4,1.18,.42,.02,rng.choice(('Azul','Branco','Encarnado')))
        ocupado.append((x,d,.8))
    # The pool: a paved platform over the rocks with two basins.
    g = Frame('Piscina oceânica',-9.95,7.15,0.,6.)
    prism(g,[(-1.55,-.78),(1.4,-.78),(1.62,-.4),(1.62,.72),(-1.55,.72)],-.6,.46,'Pedra do molhe','Lajedo')
    for x,d,w,l in ((-.2,.05,1.9,.78),(1.18,.1,.42,.5)):
        g.box(x,d,.475,w+.12,l+.12,.03,'Lioz')
        g.box(x,d,.494,w,l,.012,'Piscina')
    for i in range(1,5):
        g.box(-.2,.05-.39+.156*i,.502,1.86,.012,.004,'Azul escuro')
    for x in (-1.35,-1.05,.95):
        parasol(g.child(x,-.58,.46),.2,'Turquesa','Branco',.32)
    for x,d in ((-.9,-.5),(-.3,-.56),(.4,-.5),(1.3,-.5),(-1.35,.4)):
        banhista(g.child(x,d,.46,rng.uniform(0.,360.)),rng,rng.choice(('stand','sit')),.26)
    g.box(-1.1,.9,.72,1.1,.4,.52,'Branco')
    for i in range(4):
        panel(g,-1.5+.27*i,.692,.74,.2,.3,vidros[3 if i%2 else 5])
    ocupado.append((-9.95,7.15,1.9))
    folk, shades = Frame('Banhistas da Torre'), Frame('Guarda-sóis')
    n = 0
    for _ in range(500):
        x, d = rng.uniform(-11.,-7.8), rng.uniform(3.4,5.8)
        if n > 20 or not .3 < fundo(x,d) < 1.5 or areal(x,d) < .5:
            continue
        n += 1
        if n%3 == 0:
            parasol(shades.child(x,d,chao(x,d)),.24,*rng.choice((('Encarnado','Branco'),('Azul','Branco'),('Amarelo','Laranja'))),h=.36)
        else:
            banhista(folk.child(x,d,chao(x,d)+.01,rng.uniform(0.,360.)),rng,rng.choice(('stand','lie','sit')),.25)


# --- Oeiras ------------------------------------------------------------------------------------

def campus(rng):
    """The low white blocks of the university above the Marginal, with glass fronts and lawns between them."""
    f = Frame('Campus de Carcavelos',-19.5,-5.4,0.,42.)
    level = chao(-19.5,-5.4)+.12
    for x,d,w,l,h in ((0.,0.,4.9,1.3,1.02),(-1.65,2.1,1.5,2.6,1.4),(1.55,2.1,1.6,2.4,1.02)):
        f.box(x,d,level+h*.5-.4,w,l,h+.8,'Cal')
        f.box(x,d,level+h+.03,w+.24,l+.24,.09,'Branco')
        f.box(x,d,level+h+.08,w-.2,l-.2,.02,'Terra batida')
        for i in range(3):
            f.box(x+(i-1)*.28*w,d+.1,level+h+.16,.3,.34,.16,'Cinza')
        for a,m,off in ((0.,w,l*.5),(-90.,l,w*.5),(90.,l,w*.5)):
            e = f.child(x+(0. if a == 0. else off*(1 if a > 0. else -1)),d-(off if a == 0. else 0.),level,a)
            if not frente(e):
                continue
            n = max(2,round(m/.3))
            for j in range(round(h/.46)):
                for i in range(n):
                    panel(e,((i+.5)/n-.5)*(m-.1),-.01,.27+.47*j,.82*(m-.1)/n,.32,vidros[rng.choice((0,0,0,1,1,2,2,3))])
            for i in range(n+1):
                e.box((i/n-.5)*(m-.1),-.06,.5*h,.03,.12,h,'Branco')
    ocupado.append((-19.9,-4.7,3.3))
    for x,d in ((-2.,-1.4),(.5,-1.5),(3.1,.4)):
        p = f.p(x,d,0.)
        arvore(C*p.x-S*p.y,S*p.x+C*p.y,1.2,rng)
    glow(f,'Campus',(0.,-1.9,level+.55),12.,.3,'ffe0b4',(0.,-.6,level+.3))


def ashore(x, d):
    """Where the blocks of the kit may stand."""
    if any(hypot(x-a,d-b) < r+.35 for a,b,r in ocupado):
        return False
    if to_line(np.array([x]),np.array([d]),[p[:2] for p in estrada])[0][0] < 1.5:
        return False
    return fundo(x,d) > (1.9 if d < 17. else 1.1)


def casario(rng):
    """The old streets above the marina: small white houses with tiled roofs, pines between them."""
    walls = 'Cal','Cal','Cal','Cal antiga','Creme','Rosa velho','Ocre','Azul pálido'
    f = Frame('Casas de Oeiras')
    n = 0
    for _ in range(3000):
        x, d = rng.uniform(-21.5,-10.8), rng.uniform(7.4,22.8)
        w, l = rng.uniform(.9,1.45), rng.uniform(.8,1.05)
        r = .5*hypot(w,l)
        if n > 74 or not visto(x,d,1.) or not livre(x,d,.8*r) or fundo(x,d) < 1.3 or float(to_line(np.array([x]),np.array([d]),[p[:2] for p in estrada])[0][0]) < 1.25+.6*r or to_line(np.array([x]),np.array([d]),[p[:2] for p in cais])[0][0] < 2.4 and d < 16.:
            continue
        n += 1
        turn = 28.+rng.choice((0.,0.,90.,-90.,180.))+rng.uniform(-6.,6.)
        z = [chao(x+a,d+b) for a in (-.45*w,.45*w) for b in (-.45*l,.45*l)]
        k = float(np.interp(d,(7.,24.),(1.,.86)))
        casa(f.child(x,d,.5*(max(z)+min(z)),turn).child(0.,-.5*l),w*k,l*k,rng.choice((2,2,3,1) if d < 16. else (1,2,2)),rng.choice(walls),rng,.37*k,base=.3+max(z)-min(z),tiles=rng.choice(('Telha de canudo','Telha de canudo','Telha de canudo clara','Telha de canudo velha')),balcony=.2)
        ocupado.append((x,d,.8*r))
    m = 0
    for _ in range(3000):
        x, d = rng.uniform(-22.,-7.), rng.uniform(8.,31.)
        if m > 46 or not visto(x,d,1.) or not livre(x,d,.3) or fundo(x,d) < 1.2 or float(to_line(np.array([x]),np.array([d]),[p[:2] for p in estrada])[0][0]) < 1.4 or to_line(np.array([x]),np.array([d]),[p[:2] for p in cais])[0][0] < 1.6 and d < 16.:
            continue
        m += 1
        ocupado.append((x,d,.3))
        if rng.random() < .55:
            pinheiro(x,d,rng.uniform(1.2,1.7),rng,'Pinus pinea • Oeiras',5)
        else:
            arvore(x,d,rng.uniform(.8,1.1),rng,name='Crown clusters • Oeiras',count=4)


def cidade():
    """Oeiras further up the river: tiled roofs and a few taller blocks."""
    t = bd.City('Oeiras',1759,near=20.,far=36.,top=.43,level=0.,turn=.5,shrink=.8,cell=(4.,3.3),storey=.34,pitch=.26,street=.34,haze=(.05,.16),start=15.)
    t.ground = lambda x,d: chao(x,d)+.02
    t.put(bd.church(2.5,2,wall='f6f1e6',trim='stone',roof='redtile',cap='stone',head='dome'),-13.4,19.4,-.65,name='Nossa Senhora da Purificação',flood=.3)
    for x,d,r in ocupado:
        if d > 12.:
            t.reserve(x,d,2.*r,2.*r,0.)
    def kinds(x, d):
        n = float(bd._noise(np.array([.2*x]),np.array([.24*d]),77)[0])
        return 'estate' if x < -17. and n > .56 else 'villas' if n < .3 else 'old'
    t.fill(kinds,walls=('faf6ec','f5efe2','f8f3e8','efe3cb','f3e6cc','e9cfae','e6bfa2','f6f2ea'),roofs=('c0643f','b45a3a','cf7a50','a9553a','b9674a'),roof=('hip','hip','flat'),old=('hip','gabled','hip'),
           rise=.2,floors=(1,2,2,3),slabs=(3,4,4),where=ashore,fit=True,parks=0.,squares=0.,lamps=3,lit=.44,leafy=.4,pines=.7,cypress=.1,trees=('3f5f3c','4f7347','688b50','365239'),lawn='8a9a5e',paving='c9bda6')
    t.stats()


# --- On the water ------------------------------------------------------------------------------

def bugio():
    """São Lourenço da Cabeça Seca: a round fort within a round wall, the light tower in the middle, alone on its sandbank."""
    x, d = bugio_at
    z = mar(d)
    f = Frame('Forte do Bugio',x,d,z)
    first = Random(4)
    rings_, n = ((-.12,1.55),(.05,1.25),(.13,.9)), 28
    ring = [(1.+.12*sin(3*2*pi*i/n+1.)+.07*sin(5*2*pi*i/n)) for i in range(n)]
    f.shape([(.3+1.62*r*q*cos(2*pi*i/n),r*q*sin(2*pi*i/n),h) for h,r in rings_ for i,q in enumerate(ring)],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in (0,1) for i in range(n)]+[tuple(range(2*n,3*n))],'Areia do banco')
    lathe(f,[(.0,1.16),(.44,1.08)],'Muralha',32,lid=False)
    lathe(f,[(.44,1.08),(.46,1.12),(.5,1.12),(.51,1.08),(.6,1.08)],'Lioz',32,lid=False)
    f.face([(1.*cos(2*pi*i/32),1.*sin(2*pi*i/32),.5) for i in range(32)],'Lajedo')
    f.shape([(r*cos(2*pi*i/32),r*sin(2*pi*i/32),h) for r,h in ((1.08,.6),(.98,.6),(.98,.48)) for i in range(32)],[(32*j+i,32*j+(i+1)%32,32*j+32+(i+1)%32,32*j+32+i) for j in (0,1) for i in range(32)],'Parapeito')
    lathe(f,[(.5,.64),(.98,.6)],'Muralha',24,lid=False)
    lathe(f,[(.98,.6),(1.,.64),(1.04,.64),(1.05,.6),(1.12,.6)],'Lioz',24,lid=False)
    f.face([(.56*cos(2*pi*i/24),.56*sin(2*pi*i/24),1.04) for i in range(24)],'Lajedo')
    f.shape([(r*cos(2*pi*i/24),r*sin(2*pi*i/24),h) for r,h in ((.6,1.12),(.54,1.12),(.54,1.03)) for i in range(24)],[(24*j+i,24*j+(i+1)%24,24*j+24+(i+1)%24,24*j+24+i) for j in (0,1) for i in range(24)],'Parapeito')
    for k in range(9):
        e = f.child(turn=40.*k-14.)
        panel(e,0.,-.632,.72,.1,.16,vidros[(3,2,5)[k%3]] if frente(e) else 'Sombra')
    lathe(f,[(1.04,.21),(1.16,.2),(2.04,.155),(2.06,.2),(2.12,.2)],'Cal',14)
    lathe(f,[(2.12,.1),(2.3,.1)],'Lente do Bugio',10,lid=False)
    lathe(f,[(2.3,.13),(2.38,.09),(2.44,.02)],'Vermelho do farol',10)
    for h in (1.44,1.76):
        panel(f,0.,-.2+.05*(h-1.2),h,.06,.1,vidros[3])
    guarita(f,-1.02,-.36,.5,-70.,.42)
    guarita(f,1.02,-.36,.5,70.,.42)
    for i in range(9):
        a = first.uniform(0.,2*pi)
        f.lump(.3+2.1*cos(a),1.1*sin(a),.02,.16,.12,.07,'Rocha molhada',first,n=6)


def vela_redonda(f, x, z0, z1, w0, w1, yaw, belly, cross=False):
    """A square sail on its yard, filled from behind, with the cross of the Order of Christ on the great ones."""
    c, s, n, m = cos(yaw), sin(yaw), 6, 4
    def at(u, t, out=0.):
        w = (w0+(w1-w0)*t)*u
        q = belly*(1.-(2.*u)**2*.8)*sin(pi*(.12+.8*t))+out
        return x+w*s+q*c, w*c-q*s, z0+(z1-z0)*t
    for j in range(m):
        for i in range(n):
            quad = [at(i/n-.5,j/m),at((i+1)/n-.5,j/m),at((i+1)/n-.5,(j+1)/m),at(i/n-.5,(j+1)/m)]
            f.face(quad,'Pano')
            f.face(quad[::-1],'Pano')
    f.tube(at(-.54,1.),at(.54,1.),.012*abs(w0)+.004,'Madeira',n=4)
    if cross:
        for out,way in ((.02,1),(-.02,-1)):
            for a,b,p,q in ((-.05,.05,.16,.86),(-.21,.21,.44,.6)):
                for i in range(6):
                    e, g, h, k = (a,b,p+(q-p)*i/6,p+(q-p)*(i+1)/6) if q-p > .4 else (a+(b-a)*i/6,a+(b-a)*(i+1)/6,p,q)
                    f.face([at(e,h,out),at(g,h,out),at(g,k,out),at(e,k,out)][::way],'Encarnado')


def navio_escola(f, l):
    """A white three-masted barque of the navy under sail, the red cross on her courses."""
    casco(f,l,.15*l,'Branco','Amarelo',.62,False)
    f.box(-.3*l,0.,.1*l,.12*l,.07*l,.03*l,'Branco')
    f.box(.02*l,0.,.1*l,.2*l,.06*l,.025*l,'Madeira')
    for x,h in ((-.3,.7),(-.02,.86),(.25,.82)):
        f.tube((x*l,0.,.05*l),(x*l,0.,h*l),.008*l,'Madeira',.004*l,n=5)
        for s in (-1,1):
            f.tube((x*l,0.,.74*h*l),((x-.05)*l,s*.07*l,.1*l),.002*l,'Ferro',n=3)
    f.tube((.48*l,0.,.13*l),(.68*l,0.,.22*l),.006*l,'Madeira',.003*l,n=4)
    yaw = .56                                                                 # the yards are braced round, close to the wind
    for x,k in ((-.02,1.),(.25,.95)):
        for z0,z1,w0,w1,cross in ((.13,.33,.34,.32,True),(.345,.52,.31,.26,False),(.535,.66,.25,.2,False),(.675,.78,.19,.14,False)):
            vela_redonda(f,x*l,k*z0*l,k*z1*l,w0*l,w1*l,yaw,.035*l,cross)
    pano(f,(-.31*l,0.,.16*l),(-.52*l,.05*l,.17*l),(-.31*l,0.,.6*l),(0.,.03*l,0.),'Pano',4)
    for a,b,c in ((.66,.3,.7),(.58,.29,.56),(.5,.28,.42)):
        pano(f,(a*l,0.,(.21-.1*(.66-a))*l),(b*l,.035*l,.17*l),(.26*l,0.,c*l),(0.,.03*l,0.),'Pano',4)
    f.face([(-.52*l,0.,.16*l),(-.6*l,.01*l,.15*l),(-.6*l,.01*l,.2*l),(-.52*l,0.,.21*l)],'Encarnado')
    f.face([(-.52*l,0.,.21*l),(-.6*l,.01*l,.2*l),(-.6*l,.01*l,.15*l),(-.52*l,0.,.16*l)],'Encarnado')


def porta_contentores(f, l, rng):
    """A container ship on her way out."""
    w = .15*l
    casco(f,l,w,'Azul escuro','Azul escuro',.62,True,'Cinza escuro')
    z = .068*l
    for i in range(10):
        x, tiers = (-.21+.062*i)*l, rng.choice((2,3,3,4)) if i < 9 else 2
        for j in range(4 if i < 8 else 3):
            for k in range(max(1,tiers-(rng.random() < .3))):
                f.box(x,(j-(1.5 if i < 8 else 1.))*.225*w,z+(k+.5)*.0215*l,.057*l,.215*w,.0205*l,rng.choice(('Encarnado','Azul','Verde','Laranja','Cinza','Azul claro','Obra viva','Branco','Amarelo')))
    f.box(-.33*l,0.,z+.09*l,.075*l,.86*w,.18*l,'Branco')
    e = f.child(-.33*l,0.,z)
    for turn,m,off,n in ((0.,.075*l,.43*w,4),(180.,.075*l,.43*w,4),(90.,.86*w,.0375*l,5),(-90.,.86*w,.0375*l,5)):
        a = radians(turn)
        g = e.child(off*sin(a),-off*cos(a),0.,turn)
        if frente(g):
            for j in range(6):
                for i in range(n):
                    panel(g,((i+.5)/n-.5)*m*.9,-.006,(.02+.024*j)*l,.6*m/n,.012*l,vidro(rng,True))
    f.box(-.325*l,0.,z+.172*l,.055*l,1.06*w,.018*l,'Branco')
    f.box(-.32*l,0.,z+.172*l,.057*l,1.02*w,.009*l,'Vidro escuro')
    f.box(-.41*l,0.,z+.07*l,.04*l,.3*w,.14*l,'Encarnado')
    f.box(-.41*l,0.,z+.147*l,.042*l,.32*w,.02*l,'Preto')
    f.tube((-.33*l,0.,z+.18*l),(-.33*l,0.,z+.24*l),.004*l,'Branco',n=5)
    for x,y in ((-.33,.245),(.46,.09)):
        f.lump(x*l,0.,z+y*l,.007*l,.007*l,.007*l,'Luz de popa',n=6,bands=2)
    f.tube((.46*l,0.,z),(.46*l,0.,z+.09*l),.004*l,'Branco',n=5)


def traineira(f, l, paint, stripe):
    """A small fishing boat with its wheelhouse forward and pots astern."""
    casco(f,l,.36*l,paint,stripe,1.2,True)
    f.box(.1*l,0.,.25*l,.24*l,.2*l,.22*l,'Branco')
    f.box(.12*l,0.,.3*l,.22*l,.208*l,.07*l,'Vidro escuro')
    f.box(.1*l,0.,.37*l,.3*l,.24*l,.02*l,stripe)
    f.tube((-.04*l,0.,.34*l),(-.04*l,0.,.78*l),.012*l,'Branco',n=4)
    f.tube((-.04*l,0.,.5*l),(-.4*l,0.,.62*l),.009*l,'Branco',n=4)
    for i in range(7):
        f.lump((-.2-.07*(i%4))*l,(-.07+.12*(i//4))*l,.15*l,.04*l,.04*l,.045*l,('Laranja','Turquesa','Amarelo')[i%3],n=6,bands=2)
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


def barcos(rng):
    """Everything under way. The wakes are drawn by the sea from the same list."""
    def at(what, name):
        x, d, turn, l, _ = rota[what]
        return Frame(name,x,d,mar(d)+.01,turn), l
    porta_contentores(*at('navio','Porta-contentores'),rng)
    navio_escola(*at('veleiro alto','Navio-escola'))
    lancha(*at('piloto','Lancha dos pilotos'),'Laranja')
    lancha(*at('lancha','Lancha dos pilotos'),'Azul')
    f, l = at('pesca','Traineira')
    traineira(f,l,'Azul','Branco')
    for i in range(9):
        f, l = at('vela %d'%i,'Veleiros')
        veleiro(f,l,('Azul','Encarnado','Verde','Azul escuro','Laranja','Azul claro')[i%6],-1. if rota['vela %d'%i][2] > 90. else 1.,l > 1.2)
    for x,d,tone in ((14.8,9.4,'Verde'),(*at_sea(7.7,40.),'Encarnado'),(*at_sea(-1.,46.),'Verde')):                          # buoys of the southern channel
        f = Frame('Boias',x,d,mar(d))
        lathe(f,[(-.05,.2),(.12,.2),(.16,.12),(.62,.05)],tone,8)
        f.lump(0.,0.,.68,.05,.05,.05,'Luz vermelha' if tone == 'Encarnado' else 'Luz verde',n=6,bands=2)
    f = Frame('Gaivotas')
    for i,(x,d,z) in enumerate(((10.6,-14.,1.9),(11.4,-13.2,2.4),(9.8,-15.,1.5),(16.4,-13.8,2.6),(17.1,-12.8,2.1),(14.6,-14.4,1.7),(9.4,4.2,3.4),(10.3,5.,3.),(-6.4,10.4,4.4),(-3.2,3.4,6.3),(3.4,-3.4,5.3),(8.9,-29.6,2.7),(6.4,-32.6,3.1),(12.6,-31.4,1.6))):
        gaivota(f.child(x,d,z,rng.uniform(0.,360.)),.44,rng.uniform(-.12,.12))


# --- Planting, flag and floodlights --------------------------------------------------------------

def jardins(rng):
    """Umbrella pines round the villas and on the glacis, palms on the promenade, scrub along the road."""
    for x,d,h in ((-10.9,-3.4,2.1),(-11.8,-1.6,2.3),(-12.2,1.2,2.),(-13.6,-.4,2.2),(-12.9,-6.2,2.2),(-11.,-7.6,1.9),(-13.4,3.4,1.9),(-14.6,5.2,1.8),(-6.9,-12.,1.9),(-8.1,-11.4,2.1),(-7.4,-13.4,1.7),(-3.4,-13.2,1.8),(-2.9,-15.4,1.6)):
        if livre(x,d,.3):
            pinheiro(x,d,h,rng,'Pinus pinea • esplanada',8)
            ocupado.append((x,d,.35))
    n = 0
    for _ in range(4000):
        if n > 74:
            break
        d = -46.+53.*rng.random()
        x = -23.+22.*rng.random()
        if not visto(x,d,1.,1.5) or fundo(x,d) < 1.2 or not livre(x,d,.42) or praia(np.array(x),np.array(d)) or inside(x,d,fosso) or inside(x,d,inset(estrela,-.6)) or x > -7.6 and d > 1.:
            continue
        q = [to_line(np.array([x]),np.array([d]),[p[:2] for p in line])[0][0] for line in (estrada,linha)]
        r = to_line(np.array([x]),np.array([d]),[p[:2] for p in acesso])[0][0]
        if q[0] < 1.55 or q[1] < 1.6 or r < .8 or min(abs(q[1]-4.4),abs(q[1]-10.65)) < .75 and d < -5. or float(to_line(np.array([x]),np.array([d]),contra)[0][0]) < 1.5 or x > across(muro,d)-1.6 and d < -12.:
            continue
        ocupado.append((x,d,.42))
        n += 1
        if rng.random() < .62:
            pinheiro(x,d,rng.uniform(1.5,2.2),rng,'Pinus pinea • jardins',6)
        elif rng.random() < .3:
            palmeira(x,d,rng.uniform(1.,1.5),rng)
        else:
            arvore(x,d,rng.uniform(1.,1.45),rng)
    for i,p in enumerate(muro):
        if -47. < p[1] < -17. and i%8 == 3:
            x, d = beside(p,-1.3)
            if hypot(x+4.6,d+17.6) > 2.3 and to_line(np.array([x]),np.array([d]),[q[:2] for q in estrada])[0][0] > meio+.1:
                palmeira(x,d,1.35,rng,alto_muro(x,d))
    for p in cais[4::4]:
        x, d = beside(p,-.75)
        palmeira(x,d,.95,rng,mar(d)+.42)
    for _ in range(420):                                                      # scrub and agaves at the edge of the rocks and along the lane
        p = rng.choice(estrada if rng.random() < .5 else acesso)
        r = rng.choice((-1,1))*rng.uniform(1.45,1.9) if p in estrada else rng.choice((-1,1))*rng.uniform(.62,.9)
        x, d = beside(p,r)
        if visto(x,d) and -46. < d < 12. and livre(x,d,.12) and fundo(x,d) > .9 and not inside(x,d,fosso) and float(to_line(np.array([x]),np.array([d]),contra)[0][0]) > .75 and (d > -12. or x < across(muro,d)-1.5):
            if rng.random() < .24:
                moita(x,d,rng.uniform(.09,.17),rng)
    f = Frame('Terrace flowers • chorão')
    for p in curve(costa,.3):
        if not (-12.6 < p[1] < 13. and p[0] > -7.) or areal(p[0],p[1]) > .2:
            continue
        patch = float(bd._noise(np.array([.55*p[0]]),np.array([.55*p[1]]),61)[0])
        for _ in range(2):
            x, d = beside(p,-rng.uniform(1.,2.3))
            if patch < .5 or rng.random() < .25 or inside(x,d,bateria_oeste) or inside(x,d,bateria_sul) or inside(x,d,inset(estrela,-.4)) or inside(x,d,fosso):
                continue
            for _ in range(rng.randint(2,4)):
                a, b, s = x+rng.gauss(0.,.14), d+rng.gauss(0.,.14), rng.uniform(.05,.1)
                f.lump(a,b,chao(a,b)+.2*s,1.4*s,1.4*s,.5*s,rng.choice(('Chorão 1','Chorão 2','Chorão 2','Chorão 3','Chorão 4','Flor 1')),n=5,bands=2)


def bandeira(x, d, z, w, turn):
    """The flag of Portugal: green at the hoist, red in the fly, the golden sphere and the shield on the seam."""
    cols, rows = 30, 18
    b, tall = city_parts(), w*2/3
    points = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            points.append((w*(.942+.024*curl)*u,.138*w*u*curl,-w*(v*2/3+u*(.104+.082*curl))))
    tones = {}
    for i in range(cols):
        for j in range(rows):
            a, c = ((i+.5)/cols-.4)*w, ((j+.5)/rows-.5)*tall
            r = hypot(a,c)/tall
            tone = ('f4f2ee' if r < .07 else 'c8232c') if r < .15 else 'f0c93a' if r < .26 else '1f7a45' if a < 0. else 'd3222b'
            t = i*(rows+1)+j
            tones.setdefault(tone,[]).append((t,t+1,t+rows+2,t+rows+1))
    for tone in ['1f7a45']+[k for k in tones if k != '1f7a45']:
        used = sorted({v for quad in tones[tone] for v in quad})
        local = {v:i for i,v in enumerate(used)}
        b.add([points[i] for i in used],[tuple(local[k] for k in quad) for quad in tones[tone]],tone)
    ob = b.draw('Bandeira de Portugal',x,d,z,turn)
    ob['breeze'] = 1.


def mastro():
    """The flagstaff on the bastion towards the land."""
    x, d = -6.1,-.3
    f = Frame('Mastro da bandeira',x,d,adarve)
    lathe(f,[(0.,.16),(.12,.16),(.14,.06)],'Lioz',8)
    f.tube((0.,0.,.1),(0.,0.,2.9),.026,'Branco',.015,n=6)
    f.lump(0.,0.,2.93,.035,.035,.035,'Amarelo',n=6,bands=3)
    bandeira(x+.02,d,adarve+2.84,1.15,-.25)


def projectores():
    """Floodlights in the ditch, on the rocks and in the courtyard. In the evening the sun does the work."""
    dim = dict(dawn=.16,evening=.04,dusk=.7)
    f = Frame('Projectores do forte')
    def flood(name, at, watts, size, to, tone='ffcf98'):
        glow(f,'São Julião • '+name,at,watts,size,tone,to,**dim)
    for name,at,watts,to in (
            ('baluarte do mastro',(-8.35,-1.45,.55),44.,(-7.2,-.55,1.5)), ('baluarte do mastro',(-6.95,-2.95,.55),44.,(-6.1,-1.75,1.5)),
            ('cortina da porta',(*G(-1.7,1.5),.5),40.,(*G(-1.9,0.),1.5)), ('cortina da porta',(*G(1.75,1.5),.5),40.,(*G(1.9,0.),1.5)),
            ('baluarte norte',(-2.15,-7.6,.55),50.,(-.9,-7.,1.5)), ('baluarte norte',(-.75,-9.05,.55),50.,(.1,-8.2,1.5)),
            ('baluarte norte poente',(3.,-9.2,2.1),64.,(1.2,-7.4,1.5)), ('cortina poente',(4.5,-5.9,2.3),64.,(2.8,-3.5,1.8)),
            ('baluarte poente',(7.9,-4.6,2.),70.,(6.2,-2.2,1.6)), ('bateria',(6.4,-7.6,1.7),44.,(4.9,-5.8,.8)),
            ('baluarte sul',(7.4,5.5,.85),34.,(4.8,5.6,1.7)), ('baluarte nascente',(-6.5,4.9,.8),40.,(-4.8,3.2,1.5))):
        flood(name,at,watts,.35,to)
    x, d = centro
    for a,b,watts in ((-1.9,-2.5,30.),(2.1,-2.3,30.)):
        flood('farol',(x+a,d+b,adarve+1.5),watts,.3,(x,d-.5,adarve+2.5),'fff0d8')
    for a,b in ((-1.9,1.9),(1.8,2.2)):
        glow(f,'São Julião • praça',(x+a,d+b,adarve+1.),8.,.15,'ffd6a0',**dim)
    glow(f,'Porta de armas',(*G(0.,1.),2.1),7.,.12,'ffcf98',**dim)
    glow(f,'São Julião • luz',(x,d-.6,adarve+4.2),6.,.1,'ff8d6a',dawn=.4,evening=.2)
    x, d = bugio_at
    z = mar(d)
    glow(f,'Bugio',(x-1.6,d-2.6,z+.5),60.,.4,'ffd9a8',(x,d-.5,z+.9),**dim)
    glow(f,'Bugio • luz',(x,d-.3,z+2.5),4.,.1,'9dffc0',dawn=.4,evening=.2)
    x, d, _ = curve(molhe,.35)[-1]
    glow(f,'Farolim da marina',(x-.3,d-.3,mar(d)+1.7),2.5,.08,'ff6a50')
    for u,e in ((-11.8,10.6),(-9.2,13.9)):
        glow(f,'Marina',(u,e,mar(e)+1.3),10.,.2,'ffdcae')
    x, d = rota['navio'][:2]
    glow(f,'Porta-contentores',(x,d-1.8,mar(d)+1.6),26.,.3,'ffe2b6',(x,d,mar(d)+.6),**dim)
    x, d = rota['veleiro alto'][:2]
    glow(f,'Navio-escola',(x-.2,d-1.7,mar(d)+.5),16.,.2,'ffe9c8',(x,d,mar(d)+1.2),**dim)


# --- The horizon -----------------------------------------------------------------------------

def faixa(name, us, low, high, d, mat):
    """A painted strip between two lines of the frame, which are functions of u like its distance."""
    f = Frame('Valley • '+name)
    for a,b in zip(us,us[1:]):
        quad = []
        for u,line in ((a,low),(b,low),(b,high),(a,high)):
            x, z = lens.at(float(u),float(line(u)),d(u))
            quad.append((float(x),d(u),float(z)))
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


cabo = 5.4                                           # where Cape Espichel ends in the frame


def horizonte(rng):
    """The south bank: Trafaria with its silos, the golden cliffs and the beach of Caparica, Arrábida behind them, the plateau that ends at Cape Espichel."""
    crest = [(-31.,.5),(-26.,.56),(-22.,.5),(-18.5,.56),(-15.,.5),(-12.4,.56),(-10.6,.52),(-9.2,.6),(-8.,.54),(-6.9,.62),(-6.1,.78),(-5.3,1.02),(-4.5,1.2),(-3.7,1.1),(-2.9,1.24),(-2.,1.),(-1.,.8),(.1,.74),(1.4,.6),(2.8,.58),(4.2,.54),(5.,.5),(cabo,.26),(cabo+.3,-.1)]
    bd.mountains('Arrábida',crest,146.,skyline,haze=.3,sky=.08,rugged=.4,rock=('b0a596','857b72'),cover=('4c6350','73805c'),treeline=1.3,canopy=.03,mist=.16,seed=21,detail=.9,skirt=lambda u: 0. if u > 1. else 2.6)
    aparar('Arrábida',cabo+.12)
    top = lambda u: float(1.3*(1.-exp(-max(0.,2.4-u)/8.))+.06)                                # height of the fossil cliff in metres of the frame
    k = 1./lens.rise
    ds = np.arange(30.,offing+2.,.25)
    vs = np.array([lens.see(0.,d,mar(d))[1] for d in ds])
    def behind(off):
        """The distance right behind the end of the water, so that no gap opens between them when the view tilts."""
        return lambda u: float(np.interp(.0013-float(costa_sul(u)),-vs,ds))+off
    def size(u):
        """Metres at the painted shore for one metre at a hundred, so that things keep their size in the frame."""
        d = behind(1.)(u)
        return float(.64/lens.scale(d,mar(d)))
    us = np.linspace(-31.,3.4,170).tolist()
    faixa('praia',us,lambda u: .64,lambda u: costa_sul(u)-.18*top(u)*k,behind(1.6),bd._matter('f3dda8',.14,.06,shade=.9))
    faixa('rebentação',us,lambda u: costa_sul(u)+.0004,lambda u: costa_sul(u)-.0011,behind(1.5),bd._matter('f4f6f4',.2,.08,shade=.94))
    crag = lambda u: costa_sul(u)-(.86+.1*sin(2.3*u)*sin(.99*u+1.))*top(u)*k
    f, step, far = Frame('Valley • arriba fóssil'), us[1]-us[0], behind(1.4)
    lean = [rng.uniform(-.5,.5)*step for _ in us]
    for i in range(len(us)-1):                                                       # gullies catch the light one by one
        quad = []
        for j,line in ((i,None),(i+1,None),(i+1,crag),(i,crag)):
            u = us[j]+(lean[j] if line else -lean[j])
            x, z = lens.at(u,float(line(u)) if line else float(costa_sul(u)-.16*top(u)*k),far(us[j]))
            quad.append((float(x),far(us[j]),float(z)))
        f.face(quad,bd._matter(('e9b45e','d79a48','f4cd86','c98a45')[rng.randrange(4)],.1,.04,shade=.72,grain=1.3))
    fine = np.linspace(-31.,3.4,700)
    crowns = np.maximum(np.abs(np.sin(4.3*fine+1.6*np.sin(.9*fine))),.8*np.abs(np.sin(6.1*fine+1.1*np.sin(1.7*fine)+1.)))
    canopy = dict(zip(fine.tolist(),(.94+.16*crowns+.1*bd._fractal(.5*fine,0.*fine+.3,31,3)).tolist()))
    faixa('pinhal',fine.tolist(),lambda u: costa_sul(u)-.74*top(u)*k,lambda u: costa_sul(u)-max(.86,canopy[u])*top(u)*k,behind(1.2),bd._matter('4d6843',.18,.08,shade=.62,grain=2.2))
    white, roof = bd._matter('f3ecdf',.22,.08,shade=.86), bd._matter('c98a6c',.22,.08,shade=.86)
    f = Frame('Valley • Costa da Caparica')
    for i in range(110):                                                             # white blocks behind the beach, Trafaria on the left
        u = rng.gauss(-7.6,1.9) if i%2 else rng.uniform(-22.,-11.6)
        if u > -3.4:
            continue
        s, back = float(1.+.5*ease((-6.-u)/9.))*size(u), rng.random()
        d = behind(1.1-.04*back)(u)
        x, z = [float(v) for v in lens.at(u,float(costa_sul(u)-(.15+.09*back)*top(u)*k),d)]
        w, h = rng.uniform(.22,.44)*s, rng.uniform(.14,.36 if i%2 else .24)*s
        f.box(x,d,z+h*.5,w,.004,h,white)
        if h < .2*s:
            f.box(x,d-.001,z+h+.018*s,w+.03*s,.004,.04*s,roof)
        for j in range(rng.randrange(0,3)):
            f.box(x+rng.uniform(-.36,.36)*w,d-.004,z+h*rng.uniform(.3,.75),.035*s,.004,.035*s,vidros[rng.choice((3,5,2))])
    # The grain silos of Trafaria: a battery of tall cylinders with a gallery on top, and the pier in front.
    f, grey, pale = Frame('Valley • Silos da Trafaria'), bd._matter('d5cdbd',.16,.06,shade=.84), bd._matter('eae3d4',.16,.06,shade=.88)
    q, d = size(-13.6), behind(.7)(-13.6)
    x, z = [float(v) for v in lens.at(-13.6,float(costa_sul(-13.6)+.0004),d)]
    g = f.child(x,d,z)
    block = lambda x,d,z,w,l,h,mat: g.box(q*x,q*d,q*z,q*w,q*l,q*h,mat)
    for i in range(11):
        lathe(g.child(q*(-1.6+.29*i),0.,0.),[(0.,.155*q),(1.28*q,.155*q)],pale if i%2 else grey,8)
    block(-.15,0.,1.38,3.3,.2,.2,grey)
    block(1.75,0.,.95,.4,.3,1.9,pale)
    block(-2.3,0.,.35,.9,.3,.7,grey)
    block(-.4,-.1,.06,6.4,.1,.07,grey)
    for i in range(9):
        block(-3.4+.75*i,-.1,-.02,.05,.08,.16,grey)
    for u in (-1.2,.4):
        g.beam((q*u,-.12*q,.1*q),(q*(u-.3),-.12*q,1.05*q),.07*q,.06*q,grey)
        g.beam((q*(u-.3),-.12*q,1.*q),(q*(u+.55),-.12*q,.8*q),.05*q,.05*q,grey)


# -----------------------------------------------------------------------------------------------------

surface('Areia do banco','f0d9a0',.9,texture=('dcbd80',(2.,2.,2.),.012))
group('09  •  Horizonte')
horizonte(Random(5))
open_sea()
group('10  •  Atlântico')
ocean()
lands()
sands()
rochas(Random(11))
barcos(Random(12))
bugio()
group('11  •  São Julião da Barra')
fortaleza(Random(7))
porta_de_armas()
recinto(Random(8))
farol()
mastro()
visitantes(Random(9))
projectores()
group('12  •  Carcavelos')
fortim()
carcavelos(Random(13))
marginal(Random(14))
transito(Random(15))
ferrovia(Random(16))
group('13  •  Oeiras')
marina(Random(17))
campus(Random(19))
vivendas(Random(20))
jardins(Random(21))
casario(Random(22))
cidade()
haze(['Cal','Cal antiga','Ocre','Creme','Rosa velho','Lioz','Telha','Telha clara','Telha velha','Telha de canudo','Beiral','Pedra do molhe','Lajedo','Calçada','Saibro','Relvado','Pontão','Casca','Madeira','Muralha','Parapeito','Areia do banco',
      'Branco','Encarnado','Azul','Azul claro','Azul escuro','Verde','Amarelo','Laranja','Cinza','Pano','Inox','Vidro escuro','Vermelho do farol',*vidros],13.,90.,.34)
haze(['Costa','Rocha','Rocha clara','Rocha molhada','Enrocamento','Enrocamento claro']+['%s %d'%(family,i) for family in ('Pinheiro','Palma','Mato') for i in range(7)],15.,96.,.32)
finish()
