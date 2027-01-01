"""Marbella. The white old town and its bell tower below La Concha, seen from over the sea.

The camera hangs over the Mediterranean off the town beach and looks north-north-west, bearing 345 degrees. The coast runs almost square across the
picture, its right end a little farther away. From the left: the marina and the slim lighthouse (300 to 304 degrees), the peak of La Concha
(324, 1,215 m), the Alameda gardens at the upper end of the Avenida del Mar (331), the orange tree square with the town hall (340) and the church of
the Encarnación (345) with its tower of 33 m. We see the church from the south: the long side with the ochre Puerta del Sol, the tower at the west
end on the left. The evening sun stands on the left.

Tower, houses and trees are about 1:5, people a little larger. The ground between them is pressed together and the angles on the left are squeezed
towards the middle, so that lighthouse, peak and gardens keep their order inside the phone's strip. Not in the notes and drawn from memory: the
outline of the ridges, all details of the church and the lighthouse, the town hall, the castle walls on the right, the plan of the marina. Free
inventions: every block, house, bronze and boat.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

inclina, mira = 12.6, 5.4
aim_camera(xyz(0.,-focus*cos(radians(inclina)),mira+focus*sin(radians(inclina))),inclina,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mar = -.75                              # the sea
giro = 3.5                              # the coast against the picture plane, in degrees
torre_en = .05, 15.4, -13.              # foot of the bell tower and the turn of the church
alto = .458                             # where the town ends in the frame


# --- Materials ---------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','fbf6ea','e2d8c4'), ('Cal fría','f3f3ef','d5d6d3'), ('Cal crema','f6e9d0','dcc9a6'), ('Cal rosada','f5e0cf','d9bba3'), ('Hormigón gris','cbc5ba','a7a094'),
        ('Albero','dfa64f','b77d33'), ('Piedra ocre','d8a55a','a97838'), ('Mármol','f0e8da','d6cab6'), ('Losa','e2d3b8','c4b293'), ('Losa rosa','d9b498','ba9074'), ('Barro','c17a52','96553a'),
        ('Baldosín','c98d67','a56c4c'), ('Terrazo','d8ccb8','b8aa93'), ('Albero pisado','e0c08c','c19c66'), ('Césped','7f9f4a','5c7d38'), ('Asfalto','77777c','5d5d63'),
        ('Corteza','8a7058','5c4735'), ('Estípite','a08464','715a42'), ('Madera','a9764c','7a5034'), ('Teca','c39662','976f43'), ('Paja','c9a566','97743f'), ('Pantalán','b8a68a','937f64')):
    surface(name,tone,.82,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Tapial','c39c6d','93703f',.13), ('Sillar','d7bd90','ae9163',.17), ('Mampostería','cbbd9f','a08f70',.15), ('Escollera','b9ae9c','877c6c',.33)):
    city_bond(surface(name,tone,.84,texture=(shade,(2.6,2.8,3.1),.016)),course=course)
for name,tone in (
        ('Blanco','fdfaf2'), ('Rojo','d23f33'), ('Azul','2f6fb5'), ('Azul marino','20365e'), ('Celeste','78b9dc'), ('Verde','2f8f63'), ('Verde botella','2c5b48'), ('Amarillo','f6c83e'), ('Naranja','ec7d38'), ('Turquesa','3fb3ae'),
        ('Rosa','e58aa0'), ('Lila','a898cc'), ('Añil','33589f'), ('Almagra','a4472f'), ('Negro','26272c'), ('Piel','dfa27a'), ('Piel morena','a46d4a'), ('Piel clara','eebc98'), ('Pelo','392a22'), ('Pelo claro','a9814f'),
        ('Lona','f7f0e0'), ('Lona cruda','ead9b6'), ('Vela roja','b4532f'), ('Vela roja clara','c8693d'), ('Costura','8f4026'), ('Puerta','70462f'), ('Persiana','cfd8cf'), ('Persiana verde','5f8d70'), ('Marco','f7f2e6'), ('Sombra','4b4038'),
        ('Sardina','a9b4b8'), ('Goma','2b2b30'), ('Patente','8e3a30'), ('Casco azul','1f3d63'), ('Gris claro','c9cdce')):
    surface(name,tone,.55)
surface('Hierro','2c3034',.45,.4)
surface('Zinc','a9a9a5',.55,.2)
surface('Inox','cfd4d6',.25,.7)
surface('Bronce','7f6f4e',.46,.35,('4f5a47',(5.,5.,3.),.006))
surface('Cristal','26404f',.16,.35)
surface('Azulejo','3f6fa8',.35,0.,('e9efe9',(9.,9.,9.),.002))
surface('Bombilla','ffe7b2',.32,glow=7.)
surface('Brasa','ff7a2c',.5,glow=5.)
city_paving(material('Losa'),.5,.34,radians(giro))
city_paving(material('Mármol'),.7,.46,radians(giro))
tejas = [city_pantiles('Teja '+name,tone,shade,rib=.17,course=.1) for name,tone,shade in
         (('roja','c97a50','8d4c33'), ('vieja','bb7c56','825238'), ('clara','d99a6c','a66a45'), ('tostada','ad6b4c','764433'))]


def luminoso(name, tone, rough, metal, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Linterna','fff0c8',.25,0.,'ffe09a',dict(dawn=1.2,day=.1,evening=1.1,dusk=5.,night=9.))
luminoso('Baliza roja','d8322b',.35,0.,'ff2a1c',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
luminoso('Baliza verde','1f9a5c',.35,0.,'22ff86',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))

luminoso('Cristal del yate','22333f',.15,.35,'ffc274',dict(dawn=.35,day=0.,evening=.1,dusk=1.1,night=1.7))

vidrios = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6a82','2a3d52','986549',.02), ('55656f','2e3440','c78747',.05), ('41576a','252c3c','ffc065',.6),
        ('45464c','202128','ffbe73',1.6), ('52463f','292227','ef8b35',1.2), ('57534f','2a2830','ffd291',2.1))):
    vidrios.append('Vidrio %d'%i)
    bs = surface(vidrios[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palma',('2f4d2c','3f6233','4f7539','648a42','7d9e4b','97b25a','b3c470')),
        ('Pino',('203b28','2b4d2f','3a6035','4c733c','638746','7d9b52','9db063')),
        ('Ficus',('23422a','2f5631','3e6b38','52803f','6b964a','86aa57','a6bf6a')),
        ('Naranjo',('264a2a','335f31','43753a','578a42','6f9f4c','8ab25a','a8c56c')),
        ('Ciprés',('1f3828','28472f','345838','456b41','5b7f4b','759356','92a866')),
        ('Buganvilla',('7d1f52','9c2963','b93774','cf4d88','dd6b9c','e98fb2','f2b2c8'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3322f','e85f7d','f0b040','f6f1e6')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))
foliage('Naranja madura','ee8a2a',('ee8a2a',(9.,9.,9.),.02))


def vidrio(rng, calido=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if calido else (0,0,1,1,2,2,3,3,4,5))]


# --- The lie of the land -------------------------------------------------------------------------

def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


ciudad = bd.City('Marbella',1485,near=24.,far=92.,top=alto,level=.95,turn=.34,shrink=.42,cell=(8.,6.6),storey=.5,pitch=.38,street=.5,haze=(.03,.3),start=23.4,paint=64.)
ciudad.hill(3.5,16.,10.,1.2,6.5)         # the old town stands on a rise


def suelo(x, d):
    """Ground of the town: level behind the promenade, then up to the church and on to the kit city."""
    if d >= 24.:
        return ciudad.ground(x,d)
    return .95*suave((d-5.)/19.)+1.2*exp(-((x-3.5)/10.)**2-((d-16.)/6.5)**2)*suave((d-4.)/6.)


def costa(x):
    """Offset of everything along the shore: the coast recedes a little towards the right."""
    return tan(radians(giro))*x


def orilla(x):
    """Depth of the waterline along the beach."""
    return -9.4+costa(x)+.42*sin(.23*x+.8)+.2*sin(.61*x+2.)


muro_playa = -1.75                      # the wall between the beach and the promenade, at x = 0


def arena_z(off):
    """Height of the sand so many metres ashore of the waterline."""
    return mar+(.6*(1.-exp(-off/3.6)) if off > 0. else .11*off)


def en_arena(x, d):
    return arena_z(d-orilla(x))


# --- Pieces -------------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, tapa=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],tapa or mat)


def rect(w, l, x=0., d=0.):
    """An outline of width w. Its front stands at depth d and it is l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def dos_aguas(f, w, l, z, pendiente, mat, muro, vuelo=.06, x=0., d=0.):
    """A tiled roof with its ridge along x over a house whose front stands at depth d."""
    h = pendiente*l*.5
    low, a, b = z-pendiente*vuelo, x-w*.5-.03, x+w*.5+.03
    f.face([(a,d-vuelo,low),(b,d-vuelo,low),(b,d+l*.5,z+h),(a,d+l*.5,z+h)],mat)
    f.face([(b,d+l+vuelo,low),(a,d+l+vuelo,low),(a,d+l*.5,z+h),(b,d+l*.5,z+h)],mat)
    f.face([(x+w*.5,d,z),(x+w*.5,d+l,z),(x+w*.5,d+l*.5,z+h)],muro)
    f.face([(x-w*.5,d+l,z),(x-w*.5,d,z),(x-w*.5,d+l*.5,z+h)],muro)
    f.face([(a,d-vuelo,low-.035),(b,d-vuelo,low-.035),(b,d-vuelo,low),(a,d-vuelo,low)],'Barro')
    f.tube((a,d+l*.5,z+h+.006),(b,d+l*.5,z+h+.006),.026,mat,n=5)
    return z+h


# --- The Mediterranean ----------------------------------------------------------------------------

# What is afloat, as (kind, x, d, heading, length, strength of the wake).
flota = [('yate',4.4,-31.5,196.,8.6,1.), ('queche',-5.3,-28.5,14.,4.5,.55), ('jabega',-1.2,-41.4,18.,3.6,.5), ('lancha',13.4,-19.2,10.,1.7,1.1), ('barco',14.8,-43.5,166.,3.1,.9)]
flota.append(('carmen',-4.23,-36.84,8.,3.94,.47))
escollera = [(-9.9,-13.6),(-10.6,-15.1),(-12.2,-16.5),(-15.6,-17.7),(-23.,-18.6),(-34.,-19.2)]         # the mole of the marina from its head to the left
contradique = [(-8.75,-2.3),(-8.8,-6.),(-8.95,-9.7)]                               # the short one beside the beach
espigon = [(16.4,-7.4),(16.1,-11.),(15.2,-14.2)]                                     # a groyne at the far end of the beach


def tramo(X, D, a, b):
    """Distance of points from the stretch a-b."""
    u, v = b[0]-a[0], b[1]-a[1]
    t = np.clip(((X-a[0])*u+(D-a[1])*v)/(u*u+v*v),0.,1.)
    return np.hypot(X-a[0]-t*u,D-a[1]-t*v)


def lejos_de(X, D, line):
    return np.min([tramo(X,D,a,b) for a,b in zip(line,line[1:])],axis=0)


def material_del_mar():
    """Clear and green over the sand, deep blue farther out, with silky lanes, foam and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.14),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0d4a78')
    ramp.color_ramp.elements[1].color = color('1f7db0')
    out = ramp.outputs[0]
    def campo(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def calculo(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    for label,tone in (('Pradera','0c3f5e'),('Bajos','55c6bb'),('Brisa','7cb9d6')):
        mix = add('ShaderNodeMixRGB')
        link(campo(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grano(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on the left and rises on the right. Each has a path of its own.
    parts = []
    for label,share in (('Poniente',dict(evening=1.25,dusk=.16)),('Levante',dict(dawn=.8))):
        node = calculo('MULTIPLY',campo(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sol = calculo('ADD',*parts).outputs[0]
    link(calculo('MULTIPLY',sol,grano((1.5,4.6,1.),.52,.68)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f5fbfa')
    encaje = calculo('SMOOTH_MIN',calculo('MULTIPLY',campo('Espuma'),grano((3.4,3.4,1.),.2,.5)).outputs[0],calculo('MULTIPLY',campo('Espuma'),grano((10.,10.,1.),.26,.46)).outputs[0])
    encaje.inputs[2].default_value = .1
    link(encaje.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


olas = ((.45,.035,1.,.4),(1.25,.06,.95,2.1),(2.5,.065,.6,4.4))                    # distance from the waterline, height, share of foam and phase


def mediterraneo():
    """The sheet of water, its rows parallel to the beach."""
    material_del_mar()
    near = [-.7+.1*i for i in range(44)]
    step = .12
    while near[-1] < 68.:
        near.append(near[-1]+step)
        step = min(.62,step*1.035)
    off = np.array(near)
    u = np.linspace(-1.,1.,251)[:,None]
    wide = np.array([lens.reach(-9.4-o)+4.5 for o in off])
    X = u*wide
    OFF = np.broadcast_to(off,X.shape)
    D = np.vectorize(orilla)(X)-OFF
    playa = np.clip((X+8.3)/.5,0.,1.)*(1.-np.clip((X-15.6)/.6,0.,1.)*np.clip((17.4-X)/.6,0.,1.))
    calma = np.where(X < -9.2,np.clip((-D-18.4)/3.,0.,1.),1.)                       # still water inside the marina
    Z = calma*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = np.zeros(X.shape)
    for reach,h,share,phase in olas:
        bend = reach*(1.+.16*np.sin(.41*X+phase)+.1*np.sin(.93*X+2.3*phase)+.05*np.sin(2.3*X))
        q = OFF-bend
        roto = np.clip(.5+.8*np.sin(.36*X+1.7*phase)+.4*np.sin(.83*X+phase),0.,1.)*playa            # how much of the crest has broken
        cresta = np.where(q < 0.,np.exp(-(q/.13)**2),np.exp(-(q/.4)**2))
        Z += h*cresta*(.5+.5*roto)*(OFF > 0.)*playa
        foam = np.maximum(foam,share*roto*np.maximum(np.exp(-((q+.07)/.12)**2),.6*np.exp(-np.maximum(0.,q)/.45)*(q > -.07)))
    lamido = OFF+.12+.13*np.sin(1.1*X)+.08*np.sin(2.7*X+.6)
    foam = np.maximum(foam,np.exp(-(lamido/.13)**2)*playa)
    Z += .02*np.clip((1.2-OFF)/1.2,0.,1.)*playa
    for line,r in ((escollera,1.35),(contradique,.95),(espigon,1.05)):
        q = lejos_de(X,D,line)
        foam = np.maximum(foam,.8*np.exp(-((q-r-.1*np.sin(3.*X+2.*D))/.16)**2))
    for kind,x,d,rumbo,l,fuerza in flota:                                             # white water behind whatever is under way
        t = radians(rumbo)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        back = np.maximum(0.,-s-.3*l)
        w, q = {'yate': .1, 'queche': .13, 'jabega': .1}.get(kind,.17), .47*l-s                 # half beam, distance from the bow
        arms = np.exp(-((v-.03*l-.3*q)/(.07+.045*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.1*l))*(q > 0.)*(v > w*l)
        costado = w*l*(1.-np.clip((s/l-.1)/.42,0.,1.)**1.6)
        borde = np.exp(-(np.maximum(0.,v-costado)/.1)**2)*np.clip(q/.1,0.,1.)*(s > -.52*l)
        trail = np.exp(-(v/(.05+.75*w*l+.06*back))**2)*np.exp(-back/(1.9*l+1.))*(s < -.38*l)
        foam = np.maximum(foam,fuerza*np.maximum(np.maximum(.8*arms,.62*borde),trail))
        Z += .03*fuerza*arms
    mancha = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
    barra = np.exp(-((OFF-4.6-1.*np.sin(.17*X)-.5*np.sin(.41*X+1.))/1.5)**2)*mancha              # a sandbank off the beach
    pradera = np.clip(1.9*bd._fractal(.13*X+3.,.21*D+1.,47,4)+.05,0.,1.)*np.clip((OFF-4.)/4.,0.,1.)      # meadows of sea grass
    seda = np.clip(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X),0.,1.)*np.clip(.5+.5*np.cos(.31*D-.23*X+.8),0.,1.)
    k = np.array([[lens.scale(d,mar)] for d in (-9.4-off)]).ravel()
    v = X*k
    fields = dict(Espuma=np.clip(foam,0.,1.),
                  Bajos=np.clip(.86*np.exp(-np.maximum(0.,OFF)/(2.6+1.8*mancha))*np.clip((X+8.6)/.8,.35,1.)+.32*barra,0.,1.),
                  Pradera=.55*pradera, Brisa=np.clip(.42*seda**1.5,0.,.5),
                  **{label: np.exp(-((v-at)/(.65+.05*np.maximum(0.,OFF-6.)))**2)*np.clip((OFF-1.)/6.,0.,1.) for label,at in (('Poniente',sunset),('Levante',sunrise))})
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(mar+Z).ravel()),1).tolist()]
    i, j = np.meshgrid(np.arange(X.shape[0]-1),np.arange(n-1),indexing='ij')
    q = (i*n+j).ravel()
    faces = np.stack((q+1,q,q+n,q+n+1),1).tolist()
    # The still water of the marina goes on from the first row up to the quay.
    c = int(np.sum(X[:,0] < -8.62))
    row, base = [n*j for j in range(c)], len(points)
    for k in range(1,25):
        t = k/24.
        points += [xyz(x,d+(-1.75+costa(x)-d)*t,mar+z*(1.-t)+.006*sin(1.7*x+.55*k)*sin(.8*k-.5*x)) for x,d,z in zip(X[:c,0].tolist(),D[:c,0].tolist(),Z[:c,0].tolist())]
        fresh = [base+c*(k-1)+j for j in range(c)]
        faces += [(row[j],row[j+1],fresh[j+1],fresh[j]) for j in range(c-1)]
        row = fresh
    ob = mesh('Mediterráneo',points,faces,'Fjord',True)
    puerto_ = dict(Bajos=.3,Pradera=.2,Brisa=.12)
    for label,values in fields.items():
        dentro = np.full(24*c,puerto_.get(label,0.))
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.concatenate((values.ravel(),dentro)).astype(np.float32))


def playa():
    """Coarse golden sand, dark and shining where the last wave has just left it."""
    tree = surface('Arena','ecd2a4',.9,texture=('d8b985',(.9,.9,.9),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange')]
    wet.attribute_name = 'Mojada'
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.            # trampled sand
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .85, 1.05
    shade = add('ShaderNodeVectorMath')
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('a07d52')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    link(gloss.outputs[0],bs.inputs['Roughness'])
    nx, nd, mojada = 150, 34, []
    def at(i, j):
        x = -8.7+37.7*i/nx
        a, b = orilla(x)-1.4, muro_playa+costa(x)+.06
        d = a+(b-a)*(j/nd)**1.12
        off = d-orilla(x)
        mojada.append(min(1.,max(0.,(.95+.3*sin(.7*x)+.18*sin(1.9*x+1.)-off)/.4)))
        return xyz(x,d,arena_z(off)+.012*sin(1.3*x+.4*d)*cos(.9*d-.3*x)*min(1.,max(0.,off)))
    ob = grid_mesh('Shore',nx,nd,at,'Arena')
    ob.data.attributes.new(name='Mojada',type='FLOAT',domain='POINT').data.foreach_set('value',mojada)


# --- La Concha and the ranges beside it ---------------------------------------------------------------

cresta = ((-26.31,0.17), (-21.71,0.55), (-18.26,0.94), (-15.38,1.34), (-13.2,1.66), (-11.59,1.92), (-10.32,2.2), (-9.29,2.5), (-8.48,2.95), (-7.85,3.7), (-7.33,4.66),
          (-6.93,5.52), (-6.47,6.05), (-6.01,6.42), (-5.55,6.49), (-5.09,6.31), (-4.63,5.9), (-4.11,5.59), (-3.42,5.26), (-2.68,4.73), (-1.93,4.41), (-1.01,3.5),
          (-0.2,2.85), (0.72,2.27), (1.87,2.05), (3.13,1.76), (4.74,1.46), (7.04,1.09), (9.92,0.73), (13.37,0.39), (17.39,0.12))
# Buttresses in front of the crest: foot of the spine on the crest, lean, reach, height there, fall to both sides.
espolones = ((-5.66,0.1,0.93,6.33,1.15), (-7.16,-0.42,0.86,5.23,1.25), (-3.94,0.42,0.9,5.45,1.2), (-1.87,0.3,0.98,4.3,1.1), (-9.17,-0.34,1,2.66,0.9), (0.77,0.4,1,2.23,0.95), (-12.05,-0.2,1,2.04,0.7), (3.82,0.3,1,1.62,0.75))


def la_concha(d=182., haze=.15):
    """La Concha, 1,215 m: a bold pyramid of pale marble. Buttresses run down from the crest, scree lies in the gullies, pines cover the foot.
    The outline is drawn from memory, light and shade follow the relief."""
    left, right, spread = -26.3, 17.4, 7.8
    nu, nf, nw = round((right-left)/.08), 330, 116
    us, ws = np.linspace(left,right,nu+1), np.linspace(0.,spread,nf+1)
    px, ph = np.array(cresta).T
    top = float(ph.max())
    line = sum(np.interp(us+o,px,ph) for o in (-.16,-.08,0.,.08,.16))/5.
    grande = np.clip(line/4.,.12,1.)
    line = line+grande*(.13*bd._fractal(us*1.1,us*0+2.7,5,3)+.07*bd._fractal(us*3.3,us*0+7.1,9,4,.6))
    U, W = np.meshgrid(us,ws,indexing='ij')
    F = W/spread
    base = np.interp(U+.5*bd._noise(U*.3,W*.35+2.,21)*np.minimum(1.,2.5*F),us,line)
    plein = np.clip(base/3.2,.1,1.)
    haut = base*(1.-F)**1.7
    for u0,lean,reach,h0,k in espolones:
        axis = u0+lean*W+.26*bd._noise(W*.7,W*0+u0,29)
        spine = h0*(1.-np.clip(F/reach,0.,1.)**1.12)-k*np.abs(U-axis)*(1.-.35*F)
        a, b = haut, np.minimum(spine,base+.05)
        haut = np.maximum(a,b)+.09*np.exp(-np.abs(a-b)/.22)
    haut = haut+.24*bd._fractal(U*.8,W*.7,45,4)*np.sin(pi*np.minimum(1.,F*1.1))**.7*plein
    # Ribs of uneven width, then finer runnels that follow the fall of the slope.
    phase = U/.85+.9*bd._noise(U*.5,W*.4,39)
    rib = 1.-np.abs(2.*(phase-np.floor(phase))-1.)
    haut = haut+.2*(rib**.8-.5)*np.sin(pi*np.minimum(1.,.08+1.1*F))**.7*plein*(.5+.8*np.abs(bd._noise(np.floor(phase)*1.7,W*.2,43)))
    gu, gw = np.gradient(haut,us,ws)
    cut, cu, cw, prof = np.zeros_like(haut), np.zeros_like(haut), np.zeros_like(haut), .15
    for k,tile in enumerate((.8,1.7,3.6)):
        h, a, b = bd._gullies(U*tile+3.7*k,W*tile*.7,-1.35*gu-cu,-1.35*gw-cw,41+17*k)
        cut = cut+prof*(h-.55)/tile*.66
        cu, cw = cu+a*prof*1.2, cw+b*prof*1.2
        prof *= .78
    haut = haut+cut*np.clip(F*9.,.1,1.)*np.clip((1.-F)*2.6,0.,1.)*plein
    # Beds of rock that dip to the right and break off at the buttresses.
    bed = .52
    q = (haut+.1*U+.3*bd._fractal(U*.3,W*.3,51,3))/bed
    n, r = np.floor(q), q-np.floor(q)
    step = r-.5
    rock = np.clip(.75+1.1*bd._fractal(U*.5+3.1*n,n*1.7,57,3),0.,1.)*np.clip((haut-2.2)/1.2,0.,1.)*np.clip(F*14.,0.,1.)
    haut = haut+bed*.42*rock*(np.clip(step*3.2,-.5,.5)-step)
    gu, gw = np.gradient(haut,us,ws)
    steep = np.sqrt(gu*gu+gw*gw)
    creux = bd._blur(haut,6)-haut
    tache, fin = bd._fractal(U*1.2,W*1.5,61,4), bd._fractal(U*5.3,W*6.1,63,3,.6)
    scree = np.clip((creux-.05)*7.,0.,1.)*np.clip((haut-1.6)/1.,0.,1.)*np.clip(2.6-steep,0.,1.)
    scrub = np.clip(1.24-.25*haut+1.1*tache+.7*fin+1.4*np.clip(creux,0.,.2)-.35*np.clip(steep-1.4,0.,2.),0.,1.)*(1.-.7*scree)
    pines = np.clip((2.3-haut+1.5*tache+2.6*np.clip(creux,-.1,.25))/.5,0.,1.)
    haut = haut+.075*pines*(.5+.75*bd._noise(U*6.3,W*7.3,71)+.45*bd._noise(U*12.9,W*14.7,73))+.02*scrub*fin
    gu, gw = np.gradient(haut,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1.)
    sun, suns = [], bd._suns()
    for when in ('evening','dawn','day'):
        x, w, z = suns[when]
        sun.append(np.clip((-gu*x-gw*w+z)/norm,0.,1.)*bd._shadow(haut,us[1]-us[0],ws[1],suns[when]))
    sun[2] = .62*sun[2]
    open_ = np.clip(1.-(bd._blur(haut,5)-haut)/.2*.5,.4,1.35)*(.66+.3/norm)
    def tone(h):
        return np.array(color(h)[:3])
    def blend(a, b, t):
        return a*(1.-t[...,None])+b*t[...,None]
    stone = blend(tone('dccbb1'),tone('9f8e7b'),np.clip(.5+.9*bd._fractal(U*1.7,q*.9,81,4),0.,1.))
    stone = blend(stone,tone('cf9f78'),.42*np.clip(1.7*bd._fractal(U*2.6+.4*q,q*.35,83,3)-.05,0.,1.)*np.clip(steep-.6,0.,1.))          # rusty stains
    stone = blend(stone,tone('7c716d'),.42*np.exp(-((r-.5)/.12)**2)*rock)
    stone = blend(stone,tone('d0c1a8'),.7*scree)
    green = blend(tone('5a6d43'),tone('8a8752'),np.clip(.5+1.2*bd._noise(U*.8,W*1.3,87),0.,1.))
    wood = blend(tone('2b4833'),tone('4a6d40'),np.clip(.5+1.3*bd._noise(U*2.9,W*3.3,89),0.,1.))
    tint = blend(blend(stone,green,.88*scrub),wood,pines)
    # Rows of the mesh stand closer together where the face is steep.
    run = np.sqrt(np.diff(ws)**2+np.mean(np.abs(np.diff(haut[(us > -9.) & (us < 1.)],axis=1)),0)**2)
    arc = np.concatenate(((0.,),np.cumsum(run)))
    row = np.interp(np.linspace(0.,arc[-1],nw+1),arc,np.arange(nf+1.))
    lo = np.minimum(nf-1,row.astype(int))
    part = row-lo
    def pick(v):
        t = part[None,:,None] if v.ndim == 3 else part[None]
        return v[:,lo]*(1.-t)+v[:,lo+1]*t
    haut, tint, open_, *sun = (pick(v) for v in (haut,tint,open_,*sun))
    ws = np.interp(row,np.arange(nf+1.),ws)
    points, foot, climb = np.empty((nu+1,nw+1,3)), (.5-alto)*lens.rise, .3
    for j in range(nw+1):
        depth = d-ws[j]/lens.scale(d)*.9
        v = foot+climb*(1.-ws[j]/spread)+haut[:,j]*(1.-climb/top)-1.2*max(0.,ws[j]/spread-.92)/.08
        a = depth-lens.d
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j] = np.stack((lens.x+us*(a*lens.c-b*lens.s)/focus,np.full_like(us,depth),lens.z+b),1)
    mist = np.clip(haze+.26*(1.-np.clip(haut/2.8,0.,1.))**1.4*(1.-haze),0.,.97)
    below = points[:,-1:].copy()
    below[:,0,2] -= bd.SKIRT/lens.scale(d)
    points = np.concatenate((points,below),1)
    tint, open_, mist, *sun = (np.concatenate((v,v[:,-1:]),1) for v in (tint,open_,mist,*sun))
    world = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    mean = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in tint.reshape(-1,3).mean(0))
    ob = mesh('Valley • La Concha',world.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),bd._painted('La Concha',haze,.05,(11.,.09),mean),True)
    def field(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    rgba = np.ones((nu+1,n,4))
    rgba[...,:3] = np.stack(sun,-1)
    field('Sunlight','FLOAT_COLOR','color',rgba)
    rgba = rgba.copy()
    rgba[...,:3] = tint
    field('Tint','FLOAT_COLOR','color',rgba)
    field('Openness','FLOAT','value',open_)
    field('Mist','FLOAT','value',mist)
    ob.visible_shadow = ob.visible_diffuse = False
    return bd.Range(lens,us,line,nw,points)


def villas(rng, monte, count, u0, u1, t0, t1, veil, k=1.):
    """White villas with tiled roofs, pools and cypresses on a painted slope."""
    b, e = city_parts(), k/lens.scale(monte.points[0,0,1])
    wall, shade, roof, pane, pool, tree = (bd._matter(t,veil,.05) for t in ('fbf4e6','ddd0ba','c4714c','45525c','4fb6c4','2f4a33'))
    light = bd._spark('ffc27a',4.5,veil)
    done = []
    for _ in range(count*12):
        u, t = rng.uniform(u0,u1), rng.uniform(t0,t1)
        if len(done) == count or any(abs(u-p) < .62*k and abs(t-q) < .1 for p,q in done):
            continue
        done.append((u,t))
        x, d, z = monte.slope(u,t)
        w, h, two = rng.uniform(.3,.46)*e, rng.uniform(.11,.14)*e, rng.random() < .55
        d -= .3*e
        b.block(x,d,z+.3*h,w,.22*e,1.6*h,wall)
        b.block(x,d,z+1.13*h,1.08*w,.26*e,.11*h,roof)
        b.add([(x-.54*w,d-.13*e,z+1.18*h),(x+.54*w,d-.13*e,z+1.18*h),(x+.34*w,d,z+1.75*h),(x-.34*w,d,z+1.75*h)],[(0,1,2,3)],roof)
        if two:
            s = rng.choice((-1,1))
            b.block(x+s*.18*w,d+.02*e,z+1.6*h,.5*w,.18*e,1.5*h,wall)
            b.add([(x+s*.18*w-.29*w,d-.09*e,z+2.35*h),(x+s*.18*w+.29*w,d-.09*e,z+2.35*h),(x+s*.18*w+.12*w,d+.02*e,z+2.85*h),(x+s*.18*w-.12*w,d+.02*e,z+2.85*h)],[(0,1,2,3)],roof)
            b.block(x+s*.18*w,d-.075*e,z+1.75*h,.12*w,.004,.55*h,light if rng.random() < .6 else pane)
        for i in range(3):
            b.block(x+(i-1)*.3*w,d-.113*e,z+.5*h,.13*w,.004,.5*h,light if rng.random() < .5 else pane)
        b.block(x+.1*w,d-.24*e,z-.42*h,1.5*w,.2*e,.5*h,shade)
        if rng.random() < .4:
            b.block(x+.3*w,d-.27*e,z-.14*h,.5*w,.08*e,.06*h,pool)
        for i in range(rng.choice((1,2,3))):
            a = x+rng.choice((-1,1))*rng.uniform(.66,1.)*w
            q = rng.uniform(.2,.34)*e
            b.add([(a-.045*e,d,z-.1*e),(a+.045*e,d,z-.1*e),(a+.035*e,d,z+.5*q),(a,d,z+q),(a-.035*e,d,z+.5*q)],[(0,1,2,3,4)],tree)
    ob = b.draw('Valley • villas de Nagüeles %d'%len(bpy.data.objects),0,0,0)
    ob.visible_shadow = False


def horizonte(rng):
    """Far left the hills of Istán, then La Concha, on her right the paler crest of the Sierra Blanca, in front green hills with white villas."""
    bd.mountains('Sierra Real',[(-31.,2.),(-27.,2.35),(-23.5,2.75),(-20.,2.5),(-17.,2.85),(-14.,2.45),(-11.,2.05),(-7.,1.6),(-2.,1.2),(6.,1.),(11.,1.4),(14.5,1.9),(17.5,2.3),(20.5,2.6),(23.,2.45),(27.,2.1),(31.,1.7)],246.,alto,haze=.6,sky=.2,rugged=.5,treeline=.5,seed=21,detail=.5)
    bd.mountains('Sierra Blanca',[(-31.,.2),(-6.,.6),(-2.6,1.7),(-.8,2.),(.7,2.15),(2.,2.6),(3.2,3.35),(4.4,4.),(5.4,4.3),(6.3,3.8),(7.3,3.55),(8.5,3.75),(9.8,3.45),(11.2,2.8),(12.8,2.2),(15.,1.6),(18.,1.1),(22.,.7),(31.,.3)],216.,alto,haze=.38,sky=.11,rugged=.8,treeline=.42,
                 rock=('cdbeab','958986'),cover=('587059','868a68'),seed=27,detail=.85)
    la_concha()
    lejos = bd.hills('Nagüeles',[(-31.,2.2),(-26.,2.5),(-21.,2.1),(-17.,2.35),(-14.,1.95),(-11.,1.7),(-8.,1.5),(-5.,1.35),(-2.4,1.55),(.4,1.4),(3.4,1.65),(6.4,1.95),(9.4,2.2),(12.4,2.45),(16.,2.15),(20.,2.5),(25.,2.3),(31.,2.)],150.,alto,haze=.2,woods=('3a5a43','6f8354'),canopy=.13,seed=19,detail=.85,lights=(90,-21.,21.))
    villas(rng,lejos,46,-20.,20.,.1,.6,.18,.66)
    cerca = bd.hills('El Mirador',[(-31.,1.4),(-26.,1.1),(-22.,1.5),(-18.,1.2),(-14.6,1.4),(-11.6,1.),(-8.4,1.15),(-5.4,.75),(-2.6,.95),(.6,.8),(3.6,1.1),(7.,1.25),(10.4,1.5),(14.,1.2),(18.,1.55),(22.,1.2),(26.,1.4),(31.,1.1)],122.,alto,haze=.1,woods=('2f5038','62784a'),canopy=.16,seed=43,detail=.85,lights=(70,-21.,21.))
    villas(rng,cerca,36,-20.,20.,.08,.5,.1,.8)


def cuatro_aguas(f, w, l, z, pendiente, mat, vuelo=.07, x=0., d=0.):
    """A hipped roof over a rectangle whose front stands at depth d."""
    a, b = w*.5+vuelo, l*.5+vuelo
    m = min(a,b)
    p, q, low, h = max(.03,a-m), max(.03,b-m), z-pendiente*vuelo, pendiente*m
    c = d+l*.5
    ring = [(x-a,c-b,low),(x+a,c-b,low),(x+a,c+b,low),(x-a,c+b,low)]
    if a > b:
        r, s = (x-p,c,low+h), (x+p,c,low+h)
        sides = ([ring[0],ring[1],s,r],[ring[1],ring[2],s],[ring[2],ring[3],r,s],[ring[3],ring[0],r])
        hips = ((0,r),(1,s),(2,s),(3,r))
    else:
        r, s = (x,c-q,low+h), (x,c+q,low+h)
        sides = ([ring[0],ring[1],r],[ring[1],ring[2],s,r],[ring[2],ring[3],s],[ring[3],ring[0],r,s])
        hips = ((0,r),(1,r),(2,s),(3,s))
    for side in sides:
        f.face(side,mat)
    for i in range(4):
        a_, b_ = ring[i], ring[(i+1)%4]
        f.face([(*a_[:2],low-.035),(*b_[:2],low-.035),b_,a_],'Barro')
    f.tube(r,s,.024,mat,n=5)
    for i,e in hips:
        f.tube(ring[i],e,.02,mat,n=4)
    return low+h


def torno(f, levels, mat, n=8, fase=None, tapa=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if tapa else []),mat)


def arco(f, x, z, w, h, mat, d=0., n=8, marco=None, borde=.05, vidrio_=None):
    """A round-arched opening. h is the height of the springing above the sill z."""
    def line(e):
        return [(x-w*.5-e,z-(e > 0.)*.02)]+[(x-(w*.5+e)*cos(pi*i/n),z+h+(w*.5+e)*sin(pi*i/n)) for i in range(n+1)]+[(x+w*.5+e,z-(e > 0.)*.02)]
    if marco:
        f.face([(u,d-.008,v) for u,v in reversed(line(borde))],marco)
    f.face([(u,d-.014,v) for u,v in reversed(line(0.))],mat)


# --- Planting -------------------------------------------------------------------------------------

def palmera(f, h, rng, cerca=True, datil=False):
    """A slim fan palm of the seafront, or a stout date palm. Feathered fronds, the lowest ones hang."""
    lean, r = rng.uniform(-.05,.05)*h, (.044 if datil else .032)*h**.7
    f.tube((0.,0.,-.05),(lean*.4,0.,h*.5),r*1.2,'Estípite',r*.86,n=7 if cerca else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.86,'Estípite',r*(1.2 if datil else .95),n=7 if cerca else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,r*1.8,r*1.8,r*2.,'Palma 1',rng,n=6)
    count, steps = (21,6) if cerca else (15,4)
    for i in range(count):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(count-1.)
        length = (.6 if datil else .5)*h**.5*rng.uniform(.86,1.12)*(1.-.2*y)
        mat = 'Palma %d'%min(6,int(.9+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.44+.8*y)*t-(1.14-.55*y)*t*t)
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if cerca else .13)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if cerca and j:
                    leaf(crown,p,length*(.3-.023*j),length*.048,a+s*(1.15-.075*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbol(f, name, family, h, r, rng, count=7, flat=.65, tronco=True, tonos=(2,4)):
    """A crown made of sprays around a short trunk."""
    if tronco:
        f.tube((0.,0.,-.05),(.03*h,0.,h*.62),.05*h**.7,'Corteza',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.05),'%s %d'%(family,rng.randint(*tonos)),rng,n=6)
    crown.finish_crown(first)


def pino(f, h, rng, count=6):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Corteza',.012*h**.7,n=4)
    arbol(f,'Pinus pinea','Pino',h,.45*h,rng,count,.34)


def cipres(f, h, rng):
    f.tube((0.,0.,-.05),(0.,0.,.2*h),.03*h**.7,'Corteza',n=5)
    crown = f.child(name='Crown clusters • cipreses')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .11*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Ciprés %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first)


def naranjo(f, h, rng):
    """An orange tree with a clipped round crown full of fruit."""
    f.tube((0.,0.,-.03),(0.,0.,h*.6),.03*h,'Corteza',.022*h,n=5)
    crown = f.child(name='Crown clusters • naranjos')
    first = len(crown.parts.faces)
    r = .34*h
    for i in range(5):
        a, q = 2.39996*i+rng.random(), .5*r*sqrt(i/4.)
        s = r*rng.uniform(.62,.74)
        crown.spray(q*cos(a),q*sin(a),h*.77+(.2*r if i == 0 else rng.uniform(-.09,.07)*h),s,s,s*.86,'Naranjo %d'%rng.randint(2,4),rng,n=6)
    for i in range(14):
        a, t = 2.39996*i, 1.-1.6*(i+.5)/14.
        q = sqrt(1.-t*t)*.98
        crown.lump(r*q*cos(a),r*q*sin(a),h*.77+.8*r*t,.044*h,.044*h,.044*h,'Naranja madura',n=5,bands=2)
    crown.finish_crown(first)


def buganvilla(f, puntos, r, rng):
    """Sprays of magenta bracts at (x, d, z) points of a frame."""
    g = f.child(name='Bougainvillea • muros')
    for x,d,z in puntos:
        s = r*rng.uniform(.75,1.2)
        g.spray(x,d,z,s,s*.7,s*.85,'Buganvilla %d'%rng.randint(1,4),rng,n=5)


def macetas(f, puntos, rng, k=1.):
    """Blue pots with geraniums that hang on a white wall, given as (x, z)."""
    g = f.child(name='Terrace flowers • geranios')
    for x,z in puntos:
        f.box(x,-.035,z,.07*k,.06*k,.06*k,'Añil')
        g.lump(x,-.045,z+.06*k,.06*k,.05*k,.05*k,rng.choice(('Flor 0','Flor 0','Flor 1','Flor 3')),rng,n=5,bands=2)
        g.lump(x+.02*k,-.03,z+.035*k,.065*k,.04*k,.03*k,'Naranjo 3',rng,n=5,bands=2)


# --- The white houses ----------------------------------------------------------------------------------

PISO = .54
tapan = []                              # what stands in front: (from x, to x, depth and height of the ridge)
cales = ('Cal','Cal','Cal','Cal','Cal fría','Cal fría','Cal crema','Cal rosada')


def visible_desde(x, d):
    """The lowest point of a front at depth d that shows above the roofs before it."""
    return max([-9.]+[z-(d-q)*.2235 for a,b,q,z in tapan if q < d and a < x < b])


def ventana(f, x, z, w, h, rng, *, marco='Marco', reja=False, persiana=None, calido=False, d=0.):
    """A window: two leaves in a painted surround, with shutters or an iron grille."""
    panel(f,x,d-.008,z+h*.5,w+.08,h+.08,marco)
    for s in (-1,1):
        panel(f,x+s*w*.245,d-.014,z+h*.5,w*.43,h*.93,vidrio(rng,calido))
    if reja:
        for k in range(4):
            panel(f,x+w*(.62*k/1.5-.62),d-.05,z+h*.5,.012,h+.05,'Hierro')
        for k in (.14,.86):
            panel(f,x,d-.046,z+h*k,w*1.3,.012,'Hierro')
    elif persiana:
        for s in (-1,1):
            f.box(x+s*w*.82,d-.016,z+h*.5,w*.44,.022,h*1.03,persiana)


def balcon(f, x, z, w, rng, *, hondo=.17, d=0.):
    """A shallow balcony with an iron rail and flowers on it."""
    f.box(x,d-hondo*.5,z-.02,w,hondo,.04,'Marco')
    f.box(x,d-hondo,z+.22,w,.016,.016,'Hierro')
    n = max(4,round(w/.075))
    for i in range(n+1):
        panel(f,x+w*(i/n-.5)*.98,d-hondo-.002,z+.11,.011,.22,'Hierro')
    for s in (-1,1):
        f.box(x+s*w*.5,d-hondo*.5,z+.22,.014,hondo,.014,'Hierro')
    if rng.random() < .62:
        macetas(f.child(0.,d-hondo-.01),[(x+w*u,z+.12) for u in ((-.3,.3) if w < .4 else (-.36,0.,.36))],rng,.95)


def puerta(f, x, z, rng, *, w=.24, h=.44, marco='Marco', d=0.):
    panel(f,x,d-.008,z+h*.5+.02,w+.12,h+.08,marco)
    panel(f,x,d-.014,z+h*.5,w,h,rng.choice(('Puerta','Puerta','Madera','Añil','Verde botella')))
    f.box(x,d-.06,z-.02,w+.12,.13,.05,'Losa')


def chimenea(f, x, d, z, h):
    f.box(x,d,z+h*.5,.13,.13,h,'Cal')
    f.box(x,d,z+h+.045,.09,.09,.09,'Sombra')
    f.box(x,d,z+h+.1,.19,.19,.025,'Barro')


def azotea(f, w, l, z, muro, rng, vida=True):
    """A flat roof behind a parapet, with washing, pots and a stair hut."""
    t, h = .075, .17
    for x,d,p,q in ((0.,t*.5,w,t),(0.,l-t*.5,w,t),(-w*.5+t*.5,l*.5,t,l-2*t),(w*.5-t*.5,l*.5,t,l-2*t)):
        f.box(x,d,z+h*.5,p,q,h,muro)
    panel_plano(f,0.,l*.5,z+.012,w-2*t,l-2*t,rng.choice(('Baldosín','Baldosín','Terrazo')))
    if not vida:
        return
    s = rng.choice((-1,1))
    if w > 1.35:
        f.box(s*(w*.5-.36),l*.7,z+.24,.5,.52,.48,muro)
        f.box(s*(w*.5-.36),l*.7,z+.495,.58,.6,.03,'Barro')
        panel(f,s*(w*.5-.36),l*.7-.268,z+.19,.17,.36,rng.choice(('Puerta','Añil')))
    else:
        f.box(s*(w*.5-.28),l*.72,z+.1,.24,.2,.2,'Zinc')
    k = rng.random()
    if k < .4:
        x0, d0 = -s*.08*w, l*.42
        n = 5
        for e in (-1,1):
            f.tube((x0+e*.4,d0,z),(x0+e*.4,d0,z+.36),.01,'Hierro',n=3)
        f.tube((x0-.4,d0,z+.35),(x0+.4,d0,z+.35),.004,'Hierro',n=3)
        for i in range(n):
            if rng.random() < .86:
                a = x0+.8*((i+.5)/n-.5)
                f.face([(a-.055,d0-.004,z+.345),(a-.055,d0-.014,z+.345-rng.uniform(.13,.23)),(a+.055,d0-.01,z+.345-rng.uniform(.13,.23)),(a+.055,d0-.004,z+.345)],rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))
    elif k < .72:
        sombrilla(f.child(-s*.16*w,l*.42,z+.01,rng.uniform(0.,90.)),.34,rng.choice(('Lona','Lona cruda','Celeste','Naranja')),'Lona',.42)
        for e in (-1,1):
            f.box(-s*.16*w+e*.2,l*.42,z+.08,.1,.1,.02,'Madera')
            f.box(-s*.16*w+e*.25,l*.42,z+.14,.02,.1,.13,'Madera')
    macetas(f.child(0.,0.,z),[(w*rng.uniform(-.42,.42),h-.03) for _ in range(rng.choice((1,2,3)))],rng)


def panel_plano(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def sombrilla(f, r, tela, otra='Lona', h=.6, lados=8):
    """A sunshade in two colours on a white pole."""
    f.tube((0.,0.,-.05),(0.,0.,h+.1),.012,'Blanco',n=4)
    ring = [(r*cos(2*pi*i/lados),r*sin(2*pi*i/lados),h) for i in range(lados)]
    for i in range(lados):
        m = tela if i%2 else otra
        f.face([ring[i],ring[(i+1)%lados],(0.,0.,h+.32*r)],m)
        f.face([(*ring[i][:2],h-.05),(*ring[(i+1)%lados][:2],h-.05),ring[(i+1)%lados],ring[i]],m)


def casa(f, w, l, pisos, rng, *, techo='teja', ver=-9., muro=None, vida=True):
    """A narrow white house. ver is the height from which its front shows above the roofs before it."""
    muro = muro or rng.choice(cales)
    h = .62+PISO*(pisos-1)+.12
    prisma(f,rect(w,l),-.8,h,muro,'Terrazo')
    marco = rng.choice(('Marco','Marco','Marco','Albero','Cal crema','Hormigón gris'))
    if muro != 'Cal' and marco == 'Cal crema':
        marco = 'Marco'
    zocalo = rng.choice(('Albero','Albero','Añil','Almagra','Hormigón gris',None,None))
    if zocalo and ver < .2:
        f.face([(-w*.5,-.006,-.5),(w*.5,-.006,-.5),(w*.5,-.006,.19),(-w*.5,-.006,.19)],zocalo)
    n = max(1,round(w/.62))
    entra, contra = rng.randrange(n), rng.choice((None,'Persiana verde','Madera','Persiana','Añil'))
    noble = rng.random() < .55
    for i in range(pisos):
        z = .02 if i == 0 else .62+PISO*(i-1)
        if z+.42 < ver:
            continue
        for j in range(n):
            x = w*((j+.5)/n-.5)
            if i == 0:
                if j == entra:
                    puerta(f,x,.03,rng,marco=marco)
                else:
                    ventana(f,x,.2,.18,.24,rng,marco=marco,reja=True)
                if ver < .3 and rng.random() < .7:
                    macetas(f,[(x+.23,.2+.13*k) for k in range(rng.choice((2,3)))] if n > 1 or j != entra else [(x+s*.24,.28) for s in (-1,1)],rng)
            elif noble and (j+i)%2 == 0:
                panel(f,x,-.008,z+.22,.27,.46,marco)
                for s in (-1,1):
                    panel(f,x+s*.052,-.014,z+.22,.088,.4,vidrio(rng))
                balcon(f,x,z+.02,min(.44,w/n*.86),rng)
            else:
                ventana(f,x,z+.13,.17,.25,rng,marco=marco,persiana=contra)
    if techo == 'teja':
        teja, p = rng.choice(tejas), rng.uniform(.33,.42)
        f.box(0.,-.02,h-.035,w,.06,.05,marco)
        dos_aguas(f,w,l,h,p,teja,muro)
        if rng.random() < .55:
            chimenea(f,rng.uniform(-.3,.3)*w,l*rng.uniform(.34,.44),h+.12,rng.uniform(.26,.36))
        elif rng.random() < .4:
            f.tube((.3*w,l*.6,h+.1),(.3*w,l*.6,h+.72),.008,'Zinc',n=3)
            for v,u in ((.68,.1),(.62,.15),(.56,.2)):
                f.box(.3*w,l*.6,h+v,u,.007,.007,'Zinc')
        return h+p*l*.5
    if techo == 'cuatro':
        f.box(0.,-.02,h-.035,w,.06,.05,marco)
        return cuatro_aguas(f,w,l,h,.38,rng.choice(tejas))
    azotea(f,w,l,h,muro,rng,vida)
    return h+.17


# --- Street furniture and people ---------------------------------------------------------------------------

def farola(f, h=1.15, brazos=2, luz=True, watt=4.):
    """A lamp post with one or two lanterns on curved arms."""
    torno(f,[(-.03,.06*h),(.05*h,.06*h),(.08*h,.034*h),(.22*h,.02*h),(.86*h,.014*h)],'Hierro',6)
    for s in ((-1,1) if brazos == 2 else (1,)):
        q = s*.16*h
        f.line([(0.,0.,.8*h),(.5*q,0.,.93*h),(q,0.,.95*h)],.011*h,'Hierro',n=4)
        f.lump(q,0.,.87*h,.045*h,.045*h,.05*h,'Bombilla',n=6)
        torno(f,[(.91*h,.06*h),(.94*h,.04*h),(.96*h,.01*h)],'Hierro',6,x=q)
    if luz:
        f.light('Farola',(0.,-.03,.8*h),watt*h*h,.1*h,'ffc27c')


ropas = ('Blanco','Blanco','Azul','Rojo','Amarillo','Celeste','Verde','Rosa','Lila','Azul marino','Naranja','Turquesa','Lona')
trajes = ('Rojo','Azul','Amarillo','Turquesa','Naranja','Rosa','Verde','Azul marino','Negro','Blanco','Lila')
pieles = ('Piel','Piel','Piel clara','Piel morena')
pelos = ('Pelo','Pelo','Pelo claro','Negro')


def cabeza(f, rng, x, d, z, h, piel):
    f.lump(x,d,z,.065*h,.07*h,.085*h,piel,n=6,bands=2)
    if rng.random() < .2:
        torno(f,[(z+.05*h,.15*h),(z+.065*h,.15*h),(z+.07*h,.075*h),(z+.13*h,.06*h)],'Paja',7,x=x,d=d)
    else:
        f.tube((x,d+.012*h,z+.02*h),(x,d+.012*h,z+.1*h),.077*h,rng.choice(pelos),.045*h,n=6)


def persona(f, rng, h=.33):
    """Someone on a stroll, in trousers, shorts or a summer dress."""
    h *= rng.uniform(.88,1.08)
    piel, ropa = rng.choice(pieles), rng.choice(ropas)
    paso, vestido, corto = rng.uniform(.03,.11)*h, rng.random() < .3, rng.random() < .5
    bajo = piel if vestido or corto else rng.choice(('Azul marino','Lona cruda','Gris claro','Blanco'))
    for s in (-1,1):
        f.tube((s*.05*h,s*paso,0.),(s*.045*h,0.,.46*h),.036*h,bajo,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*paso,.46*h),.028*h,piel,n=3)
    if vestido:
        f.tube((0.,0.,.27*h),(0.,0.,.56*h),.15*h,ropa,.085*h,n=6)
    elif corto:
        f.tube((0.,0.,.32*h),(0.,0.,.52*h),.115*h,rng.choice(trajes),.1*h,n=6)
    f.tube((0.,0.,.5*h),(0.,0.,.8*h),.09*h,ropa,.118*h,n=6)
    cabeza(f,rng,0.,0.,.9*h,h,piel)


def gente(f, grupos, rng, h=.33):
    """Couples and small groups around (x, d, z, how many) of a frame."""
    for x,d,z,n in grupos:
        a = rng.uniform(0.,2*pi)
        for k in range(n):
            r = (k-(n-1)*.5)*.18
            persona(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def sentado(f, rng, h=.34, z=.1, ropa=None, brazos=0.):
    """Someone on a seat whose top is at z, looking towards negative depth. brazos stretches the arms forward."""
    piel, ropa = rng.choice(pieles), ropa or rng.choice(ropas)
    f.tube((0.,.02*h,z),(0.,.04*h,z+.36*h),.1*h,ropa,.118*h,n=6)
    for s in (-1,1):
        f.tube((s*.055*h,.0,z+.05*h),(s*.07*h,-.24*h,z+.05*h),.055*h,rng.choice((piel,'Azul marino','Lona cruda')),.045*h,n=4)
        f.tube((s*.07*h,-.24*h,z+.05*h),(s*.07*h,-.24*h,max(.0,z-.2*h)),.042*h,piel,n=3)
        f.tube((s*.115*h,.03*h,z+.32*h),(s*.1*h,(-.12-brazos)*h,z+.16*h+.1*brazos*h),.028*h,piel,n=3)
    cabeza(f,rng,0.,.03*h,z+.46*h,h,piel)


def banista(f, rng, pose, h=.4, toalla=True):
    """Someone in a swimsuit: lying or sitting on a towel, standing, or up to the waist in the sea."""
    if pose != 'tumbado':
        h *= rng.choice((.66,.92,1.,1.,1.06))
    piel, traje, ella = rng.choice(pieles), rng.choice(trajes), rng.random() < .5
    if pose in ('tumbado','sentado') and toalla:
        f.box(0.,0.,.008,.25,.56,.016,rng.choice(trajes))
        for d in (-.19,.19):
            f.box(0.,d,.012,.262,.05,.016,rng.choice(('Blanco','Lona cruda','Amarillo')))
    if pose == 'tumbado':
        f.lump(0.,.06,.045,.07,.12,.04,traje if ella else piel,n=6)
        f.lump(0.,-.06,.04,.065,.06,.036,traje,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.033,-.08,.035),(s*.045,-.25,.026),.024,piel,.017,n=4)
            f.tube((s*.065,.14,.038),(s*.1,.0,.024),.014,piel,n=3)
        f.lump(0.,.215,.048,.037,.042,.04,rng.choice(pelos),n=6,bands=2)
        return
    if pose == 'sentado':
        f.tube((0.,.12*h,.04*h),(0.,.22*h,.46*h),.115*h,traje if ella else piel,.135*h,n=6)
        f.lump(0.,.1*h,.09*h,.155*h,.15*h,.095*h,traje,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.075*h,.06*h,.09*h),(s*.095*h,-.21*h,.25*h),.062*h,piel,.052*h,n=4)
            f.tube((s*.095*h,-.21*h,.25*h),(s*.095*h,-.43*h,.04*h),.05*h,piel,.036*h,n=4)
            f.tube((s*.14*h,.2*h,.4*h),(s*.125*h,-.1*h,.25*h),.034*h,piel,n=3)
        cabeza(f,rng,0.,.22*h,.56*h,h,piel)
        return
    paso = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'agua' else 0.)
    for s in (-1,1):
        if pose != 'agua':
            f.tube((s*.05*h,s*paso,0.),(s*.045*h,0.,.46*h),.036*h,piel,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*paso,.46*h) if pose != 'agua' else (s*.3*h,-.08*h,.62*h),.03*h,piel,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.56*h),.095*h,traje,.09*h,n=6)
    f.tube((0.,0.,.56*h),(0.,0.,.8*h),.085*h,traje if ella and rng.random() < .5 else piel,.115*h,n=6)
    if ella:
        f.tube((0.,0.,.68*h),(0.,0.,.75*h),.108*h,traje,.118*h,n=6)
    cabeza(f,rng,0.,0.,.9*h,h,piel)


def mesa(f, rng, sillas=3, tono=None):
    """A round table. About half of the chairs are taken."""
    torno(f,[(-.01,.014),(.155,.014),(.156,.1),(.172,.1)],'Blanco',8)
    tono, a = tono or rng.choice(('Madera','Azul','Blanco','Verde botella')), rng.uniform(0.,360.)
    for i in range(sillas):
        g = f.child(0.,0.,0.,a+360.*i/sillas)
        g.box(0.,-.2,.045,.075,.075,.09,tono)
        g.box(0.,-.244,.15,.085,.012,.13,tono)
        if rng.random() < .5:
            sentado(g.child(0.,-.19,0.,180.),rng,.32,.09)


def banco(f, w=.5, mat='Azulejo'):
    """A bench with a tiled back."""
    f.box(0.,0.,.045,w,.15,.11,'Cal')
    f.box(0.,0.,.108,w+.02,.17,.018,'Piedra ocre')
    f.box(0.,.075,.19,w,.035,.17,mat)
    f.box(0.,.075,.283,w+.02,.05,.018,'Piedra ocre')


def toldo(f, x, d, z, w, sale, cae, mat, otra='Lona', tiras=4):
    """A striped awning that slopes down from a wall, with a valance."""
    for i in range(tiras):
        a, b, m = x+w*(i/tiras-.5), x+w*((i+1)/tiras-.5), otra if i%2 else mat
        f.face([(a,d-sale,z-cae),(b,d-sale,z-cae),(b,d,z),(a,d,z)],m)
        f.face([(a,d-sale-.003,z-cae-.045),(b,d-sale-.003,z-cae-.045),(b,d-sale,z-cae),(a,d-sale,z-cae)],m)
    f.face([(x+w*.5,d-sale,z-cae),(x+w*.5,d,z-cae),(x+w*.5,d,z)],mat)
    f.face([(x-w*.5,d,z-cae),(x-w*.5,d-sale,z-cae),(x-w*.5,d,z)],mat)


# --- Boats ----------------------------------------------------------------------------------------------------

def casco(f, l, b, secciones, bandas, cubierta='Teca', *, lanza=.05, calado=.05, regala=None):
    """A hull along x with its bow towards +x. secciones: (position, share of the half beam, height of the deck) in hull lengths,
    bandas: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    us, ks, hs = zip(*secciones)
    def piel(u, q, s, fuera=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        pie = .88-.5*max(0.,(u-.1)/.42)**1.3
        w = k*(pie+(1.-pie)*max(0.,q)**.8) if q >= 0. else .55*k*pie
        return float(u-lanza*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+fuera), h*l*q if q >= 0. else -calado*l
    cortes = [-1.,0.]+[q for q,_ in bandas]
    tonos = [bandas[0][1]]+[m for _,m in bandas]
    for u0,u1 in zip(us,us[1:]):
        for s in (-1,1):
            for q0,q1,m in zip(cortes,cortes[1:],tonos):
                quad = [piel(u0,q0,s),piel(u1,q0,s),piel(u1,q1,s),piel(u0,q1,s)]
                f.face(quad[::-s],m)
        f.face([piel(u0,1.,-1),piel(u1,1.,-1),piel(u1,1.,1),piel(u0,1.,1)],cubierta)
    f.face([piel(us[0],q,-1) for q in reversed(cortes)]+[piel(us[0],q,1) for q in cortes],bandas[-1][1])
    if regala:
        for s in (-1,1):
            f.line([piel(u,1.,s) for u in us],.008*l,regala,n=4)
    return piel


def caseta(f, abajo, z0, arriba, z1, mat, tapa=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def loop(line):
        return [(x,-w) for x,w in line]+[(x,w) for x,w in reversed(line)]
    a, b = loop(abajo), loop(arriba)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat[i%len(mat)] if isinstance(mat,(list,tuple)) else mat)
    f.face([(*p,z1) for p in b],tapa or (mat if isinstance(mat,str) else 'Blanco'))


def vela(f, esquinas, bolsa, mat, m=9, k=6, costura=None):
    """A bellied sail over four corners (tack, clew, peak, throat). bolsa is the draught along each axis."""
    a, b, c, d = [np.array(p,float) for p in esquinas]
    v = np.array(bolsa,float)
    def at(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    grid = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],mat[(j//2)%2] if isinstance(mat,tuple) else mat)
    if costura:
        for j in range(1,m):
            for i in range(k):
                f.tube(grid[j][i],grid[j][i+1],.006,costura,n=3)
    return at


def yate(x, d, rumbo, l, rng):
    """A white motor yacht with three decks, tenders on the aft deck and people in the sun."""
    f = Frame('Yate',x,d,mar,rumbo)
    b = .205*l
    secciones = ((-.47,.86,.056),(-.42,.94,.056),(-.25,1.,.057),(0.,1.,.06),(.14,.95,.064),(.24,.84,.069),(.33,.67,.076),(.41,.45,.085),(.47,.22,.094),(.515,.02,.102))
    piel = casco(f,l,b,secciones,((.14,'Azul marino'),(.2,'Blanco'),(.92,'Blanco'),(1.,'Gris claro')),'Teca',calado=.03)
    # Dark ports along the hull and the boot of the swimming platform.
    for s in (-1,1):
        for u0,u1 in ((-.3,-.2),(-.19,-.09),(-.08,.02),(.03,.12)):
            f.face([piel(u,q,s,.012) for u,q in ((u0,.42),(u1,.42),(u1+.008,.74),(u0+.008,.74))][::-s],'Cristal del yate')
        for u in (.18,.225,.27,.315):
            f.face([piel(u+.007*cos(a),.6+.1*sin(a),s,.012) for a in (pi*i/4 for i in range(8))][::-s],'Cristal del yate')
    f.box(-.5*l,0.,.012*l,.075*l,.86*b,.012*l,'Teca')
    for s in (-1,1):
        for i in range(4):
            f.box((-.488+.012*i)*l,s*.36*b,(.02+.0085*i)*l,.013*l,.15*b,.009*l,'Blanco')
    panel(f.child(-.4715*l,0.,0.,-90.),0.,-.004,.034*l,.42*b,.026*l,'Gris claro')
    def capa(z0, z1, line, mat, dentro=.0, tapa=None):
        a = [(u*l,w*l) for u,w in line]
        caseta(f,a,z0*l,[(p-dentro*l,max(.004,q-.5*dentro*l)) for p,q in a],z1*l,mat,tapa)
    # The main deck: a long saloon, open aft.
    casa1 = [(-.27,.072),(-.16,.079),(-.04,.08),(.06,.077),(.14,.066),(.2,.045),(.235,.015)]
    capa(.056,.071,casa1,'Blanco')
    capa(.071,.099,casa1,'Cristal del yate',.004)
    capa(.099,.106,[(-.4,.091),(-.3,.095),(-.1,.095),(.05,.089),(.15,.076),(.215,.05),(.25,.014)],'Blanco',0.,'Teca')
    for u in (-.37,-.29):
        for s in (-1,1):
            f.box(u*l,s*.08*l,.078*l,.012*l,.006*l,.05*l,'Blanco')
    for line,z0,z1 in ((casa1,.071,.099),((((-.19,.059),(-.08,.065),(.02,.063),(.08,.052),(.12,.031))),.117,.141)):
        for (u0,w0),(u1,w1) in zip(line,line[1:]):
            for t in (.0,.36,.68):
                u, w = u0+(u1-u0)*t, w0+(w1-w0)*t
                for s in (-1,1):
                    f.box(u*l,s*(w*l-.012),(z0+z1)*.5*l,.022,.03,(z1-z0)*l,'Blanco')
    f.box(-.33*l,0.,.068*l,.045*l,.06*l,.006*l,'Madera')
    f.box(-.33*l,0.,.061*l,.01*l,.01*l,.012*l,'Inox')
    f.box(-.395*l,0.,.066*l,.025*l,.12*l,.016*l,'Lona')
    f.box(-.41*l,0.,.074*l,.008*l,.12*l,.022*l,'Lona')
    # The owner's deck with its own terrace.
    casa2 = [(-.19,.059),(-.08,.065),(.02,.063),(.08,.052),(.12,.031),(.137,.01)]
    capa(.106,.117,casa2,'Blanco')
    capa(.117,.141,casa2,'Cristal del yate',.006)
    capa(.141,.148,[(-.29,.074),(-.18,.078),(-.05,.079),(.04,.074),(.1,.056),(.145,.032),(.158,.01)],'Blanco',0.,'Teca')
    for s in (-1,1):
        f.box(-.265*l,s*.066*l,.124*l,.01*l,.005*l,.036*l,'Blanco')
    # The sun deck: windscreen, wheel, sofas, awning on the radar arch.
    capa(.148,.156,[(-.24,.066),(-.05,.07),(.03,.062),(.075,.04),(.09,.012)],'Blanco',0.,'Teca')
    caseta(f,[(.0*l,.063*l),(.045*l,.053*l),(.075*l,.034*l),(.086*l,.01*l)],.156*l,[(-.02*l,.058*l),(.022*l,.048*l),(.05*l,.03*l),(.06*l,.008*l)],.169*l,'Cristal','Blanco')
    for s in (-1,1):
        f.face([(-.115*l,s*.064*l,.155*l),(-.085*l,s*.064*l,.155*l),(-.13*l,s*.052*l,.198*l),(-.15*l,s*.052*l,.198*l)][::s],'Blanco')
        f.face([(-.115*l,s*.056*l,.155*l),(-.085*l,s*.056*l,.155*l),(-.13*l,s*.045*l,.198*l),(-.15*l,s*.045*l,.198*l)][::-s],'Blanco')
        f.face([(-.085*l,s*.064*l,.155*l),(-.085*l,s*.056*l,.155*l),(-.13*l,s*.045*l,.198*l),(-.13*l,s*.052*l,.198*l)][::s],'Blanco')
        f.lump(-.14*l,s*.034*l,.212*l,.013*l,.013*l,.014*l,'Blanco',n=9,bands=4)
    f.box(-.125*l,0.,.2*l,.075*l,.118*l,.007*l,'Blanco')
    f.box(-.13*l,0.,.215*l,.012*l,.018*l,.024*l,'Blanco')
    f.box(-.13*l,0.,.2285*l,.009*l,.07*l,.005*l,'Blanco')
    f.tube((-.15*l,0.,.2*l),(-.165*l,0.,.275*l),.0032*l,'Blanco',.0018*l,n=5)
    f.box(-.16*l,0.,.25*l,.004*l,.034*l,.004*l,'Blanco')
    f.lump(-.165*l,0.,.277*l,.004*l,.004*l,.004*l,'Bombilla',n=5,bands=2)
    for u,v,p,q in ((-.2,.0,.02,.1),(-.06,-.036,.07,.018),(-.06,.036,.07,.018)):
        f.box(u*l,v*l,.161*l,p*l,q*l,.011*l,'Lona')
    f.box(-.055*l,0.,.163*l,.04*l,.03*l,.004*l,'Madera')
    # Sun beds and the hatch on the foredeck, the anchor gear.
    for v in (-.03,.0,.03):
        f.box(.29*l,v*l,.078*l,.05*l,.026*l,.007*l,'Lona')
        f.box(.262*l,v*l,.0815*l,.01*l,.022*l,.008*l,'Azul marino')
    f.box(.375*l,0.,.084*l,.03*l,.035*l,.004*l,'Gris claro')
    f.box(.44*l,0.,.094*l,.022*l,.014*l,.009*l,'Inox')
    # Rails.
    for s in (-1,1):
        us = [.03+.0405*i for i in range(12)]
        alto_ = [(p[0],p[1]*.965,p[2]+.0215*l) for p in (piel(u,1.,s) for u in us)]
        f.line(alto_,.0016*l,'Inox',n=3)
        f.line([(p[0],p[1],p[2]-.01*l) for p in alto_],.0009*l,'Inox',n=3)
        for p in alto_:
            f.tube((p[0],p[1],p[2]-.0225*l),p,.0011*l,'Inox',n=3)
        for z,line in ((.106,((-.395,.089),(-.33,.092),(-.275,.0925))),(.148,((-.285,.072),(-.245,.073)))):
            top = [(u*l,s*w*l,(z+.018)*l) for u,w in line]
            f.line(top,.0014*l,'Inox',n=3)
            for p in top:
                f.tube((p[0],p[1],z*l),p,.001*l,'Inox',n=3)
    for z,u,w in ((.106,-.395,.089),(.148,-.285,.072)):
        f.tube((u*l,-w*l,(z+.018)*l),(u*l,w*l,(z+.018)*l),.0014*l,'Inox',n=3)
    # A tender and a jet ski on the owner's terrace.
    t = f.child(-.335*l,.03*l,.113*l,4.)
    casco(t,.075*l,.03*l,((-.5,.8,.2),(-.1,1.,.2),(.25,.8,.23),(.42,.42,.28),(.5,.05,.33)),((1.,'Gris claro'),),'Goma',calado=.05)
    t.box(-.004*l,0.,.02*l,.012*l,.014*l,.016*l,'Blanco')
    t = f.child(-.345*l,-.045*l,.112*l,-3.)
    casco(t,.036*l,.013*l,((-.5,.8,.2),(0.,1.,.22),(.3,.6,.3),(.5,.05,.4)),((.5,'Blanco'),(1.,'Rojo')),'Negro',calado=.05)
    # People on board.
    g = f.child(name='Yate • gente')
    for u,v,z,a in ((-.392,-.034,.072,90.),(-.392,.03,.072,90.),(-.197,.02,.1555,90.),(-.197,-.026,.1555,90.),(-.055,.034,.1555,0.)):
        sentado(g.child(u*l,v*l,z*l,a),rng,.36,.03)
    for u,v,a in ((.292,-.03,90.),(.29,.03,90.)):
        banista(g.child(u*l,v*l,.0815*l,a),rng,'tumbado',.36,False)
    persona(g.child(.035*l,.0,.156*l,-90.),rng,.35)
    persona(g.child(-.36*l,-.076*l,.1065*l,20.),rng,.35)
    persona(g.child(.4*l,-.022*l,.0845*l,-60.),rng,.35)
    persona(g.child(-.495*l,.03*l,.018*l,70.),rng,.35)
    p = f.p(-.41*l,0.,.153*l)
    f.tube((-.405*l,0.,.106*l),(-.412*l,0.,.156*l),.0018*l,'Madera',n=4)
    bandera('Yate • bandera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.44,radians(rumbo+162.))
    f.light('Yate',(-.33*l,-.0,.094*l),9.,.12,'ffc98a')
    f.light('Yate',(-.21*l,-.02*l,.19*l),6.,.12,'ffc98a')
    f.light('Yate',(-.48*l,0.,.045*l),5.,.1,'9fd8ff')
    f.light('Yate',(.3*l,-.3*l,.12*l),16.,.3,'ffd9a8',(.05*l,-.08*l,.04*l))


def queche(x, d, rumbo, l, rng):
    """A gaff ketch of the old sort under tan sails, varnished rail and a long bowsprit."""
    f = Frame('Queche',x,d,mar,rumbo)
    b = .27*l
    piel = casco(f,l,b,((-.5,.42,.135),(-.44,.62,.125),(-.3,.86,.112),(-.1,1.,.104),(.1,.97,.107),(.25,.8,.117),(.37,.52,.133),(.46,.2,.15),(.51,.02,.164)),
                 ((.12,'Patente'),(.2,'Lona'),(.8,'Casco azul'),(.9,'Lona'),(1.,'Madera')),'Teca',regala='Madera',lanza=.09)
    m = 'Madera'
    f.box(-.02*l,0.,.125*l,.22*l,.11*l,.045*l,m)
    f.box(-.02*l,0.,.151*l,.24*l,.13*l,.012*l,'Lona')
    f.box(.2*l,0.,.13*l,.07*l,.07*l,.03*l,m)
    for i in range(4):
        for s in (-1,1):
            panel(f.child((-.095+.05*i)*l,s*.0555*l,0.,90.+90.*s),0.,-.003,.127*l,.03*l,.022*l,vidrios[(3,5,2,3)[i]])
    f.box(-.28*l,0.,.12*l,.2*l,.12*l,.02*l,'Teca')
    f.tube((-.36*l,0.,.12*l),(-.36*l,0.,.175*l),.006*l,m,n=4)
    f.line([(-.365*l,.036*l*cos(a),(.185+.036*sin(a))*l) for a in (pi*i/4 for i in range(9))],.004*l,m,n=3)
    f.tube((.44*l,0.,.155*l),(.74*l,0.,.225*l),.012*l,m,.007*l,n=6)
    # Masts and spars. The sails stand out to the side of the viewer.
    mx, zx, v = .13*l, -.33*l, -1.
    f.tube((mx,0.,.1*l),(mx-.012*l,0.,1.22*l),.015*l,m,.008*l,n=7)
    f.tube((zx,0.,.1*l),(zx-.01*l,0.,.8*l),.011*l,m,.006*l,n=7)
    roja = ('Vela roja','Vela roja clara')
    boom, gaff, throat = (-.27*l,v*.1*l,.235*l), (-.2*l,v*.15*l,1.05*l), (mx-.02*l,0.,.8*l)
    f.tube((mx-.015*l,0.,.225*l),boom,.0085*l,m,.007*l,n=5)
    f.tube(throat,gaff,.0075*l,m,.0055*l,n=5)
    vela(f,((mx-.022*l,0.,.24*l),(boom[0],boom[1],.245*l),gaff,throat),(0.,v*.065*l,0.),roja,12,8,'Costura')
    vela(f,((mx-.018*l,0.,.83*l),(gaff[0]+.03*l,gaff[1]*.86,1.045*l),(mx-.01*l,0.,1.2*l),(mx-.012*l,0.,1.19*l)),(0.,v*.02*l,0.),roja[1],5,5)
    boom, gaff, throat = (-.61*l,v*.07*l,.24*l), (-.545*l,v*.1*l,.73*l), (zx-.015*l,0.,.55*l)
    f.tube((zx-.01*l,0.,.225*l),boom,.0065*l,m,.005*l,n=5)
    f.tube(throat,gaff,.006*l,m,.0045*l,n=5)
    vela(f,((zx-.017*l,0.,.235*l),(boom[0],boom[1],.25*l),gaff,throat),(0.,v*.045*l,0.),roja,9,6,'Costura')
    top = mx-.01*l
    for tack,clew,head,k in (((.72*l,0.,.235*l),(.31*l,v*.1*l,.265*l),(top+.035*l,0.,1.08*l),9),((.5*l,0.,.195*l),(.19*l,v*.1*l,.225*l),(top+.02*l,0.,.8*l),8)):
        vela(f,(tack,clew,head,(head[0]+.004*l,head[1],head[2]-.004*l)),(0.,v*.055*l,0.),roja[1] if k == 9 else roja[0],k,5,'Costura')
        f.tube(tack,(head[0],0.,head[2]+.03*l),.0024*l,'Zinc',n=3)
    for s in (-1,1):
        for u,h,base in ((.02,.94*l,mx),(.1,.94*l,mx),(-.02,.66*l,zx)):
            p = piel((base/l)-u,1.,s)
            f.tube(p,(base-.01*l,0.,h),.0022*l,'Zinc',n=3)
    f.tube((top,0.,1.2*l),(zx-.01*l,0.,.79*l),.002*l,'Zinc',n=3)
    # Dress the ketch for the seaward procession. The little pennants hang
    # in the clear triangle between the mainsail and mizzen.
    for i in range(12):
        t = (i+.5)/12
        u,z = top*(1.-t)+(zx-.01*l)*t,(1.2-.41*t)*l
        f.lump(u,0.,z,.023,.023,.024,'Bombilla',n=5,bands=2)
        f.face([(u-.048,.0,z-.04),(u-.012,-.037,z-.183),(u+.057,0.,z+.045)],
               ('Blanco','Rojo','Amarillo','Celeste')[i%4])
    f.light('Queche • vela',(.16*l,-.128*l,.215*l),2.4,.1,'ffd18b',(.04*l,-.069*l,.6*l))
    g = f.child(name='Queche • gente')
    persona(g.child(-.39*l,.0,.13*l,-90.),rng,.36)
    for u,s,a in ((-.27,.07,0.),(-.21,-.07,180.),(-.3,-.07,180.),(.24,.05,20.)):
        sentado(g.child(u*l,s*l,.12*l,a),rng,.35,.06)
    p = f.p(-.52*l,0.,.3*l)
    f.tube((-.49*l,0.,.14*l),(-.522*l,0.,.31*l),.005*l,m,n=4)
    bandera('Queche • bandera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.36,radians(rumbo+168.))
    f.tube((top,0.,1.2*l),(top,0.,1.32*l),.003*l,m,n=3)
    f.face([(top,0.,1.31*l),(top-.13*l,v*.03*l,1.29*l),(top,0.,1.265*l)],'Rojo')
    f.light('Queche',(-.25*l,-.02*l,.24*l),5.,.1,'ffc98a')


def carmen(x, d, rumbo, l, _):
    """An open fishing boat carrying an image of the patron saint under a flower arch."""
    rng = Random(167)
    f = Frame('Virgen del Carmen',x,d,mar,rumbo)
    casco(f,l,1.24,((-.5,.42,.145),(-.424,.81,.131),(-.21,.98,.118),(.05,1.,.113),
                    (.25,.91,.13),(.42,.53,.161),(.51,.04,.212)),
          ((.15,'Patente'),(.34,'Turquesa'),(.82,'Blanco'),(.92,'Azul'),(1.,'Rojo')),'Teca',regala='Azul')
    for s in (-1,1):
        for i in range(7):
            u = (i-3)*.394
            v = s*(.612-.111*(u/1.2)**2)
            f.tube((u,v,.469),(u+.052,v,.245),.054,'Lona',.049,n=6)
            f.lump(u,v,.474,.068,.071,.072,'Rojo' if i%2 else 'Blanco',n=6,bands=3)
        f.box(-.032,s*.327,.444,2.83,.19,.089,'Lona cruda')
        for u in (-1.24,-.92,-.628,.74,1.03,1.316):
            sentado(f.child(u,s*.338,.495,90.+90.*s),rng,.47,.015,rng.choice(('Blanco','Lona','Celeste','Azul')))
    # A gilded pedestal, blue mantle, face, child, veil and starburst.
    p = f.child(.074,0.,.465)
    p.box(0.,0.,.145,.86,.79,.294,'Azul marino')
    p.box(0.,0.,.323,.94,.821,.065,'Amarillo')
    p.tube((0.,0.,.354),(0.,0.,.875),.241,'Celeste',.071,n=9)
    p.tube((0.,-.068,.354),(0.,-.068,.839),.181,'Lona',.064,n=8)
    p.lump(.0,.0,.941,.118,.13,.152,'Blanco',n=8,bands=4)
    p.lump(.0,-.081,.934,.075,.089,.098,'Piel',n=7,bands=3)
    p.lump(.128,-.167,.753,.078,.054,.109,'Lona cruda',n=6,bands=3)
    p.lump(.138,-.17,.868,.053,.055,.061,'Piel',n=6,bands=3)
    for i in range(13):
        a = pi*i/12.
        p.tube((.12*cos(a),.028,.96+.12*sin(a)),(.218*cos(a),.028,.96+.248*sin(a)),.019,'Amarillo',.006,n=4)
    for v in (-.24,.24):
        for i in range(18):
            a = pi*i/17
            u,z = .468*cos(a),.36+.97*sin(a)
            p.lump(u,v,z,.071,.065,.104,('Rojo','Rosa','Blanco','Blanco')[i%4],n=6,bands=3)
            if i%3 == 1:
                p.lump(u,v-.058,z,.037,.039,.039,'Bombilla',n=6,bands=2)
    for i in range(11):
        p.lump((i-5)*.085,-.411,.363,.063,.067,.071,'Blanco' if i%2 else 'Rosa',n=6,bands=2)
    p.light('Carmen • flores',(0.,-.51,.649),1.9,.16,'ffd498',(0.,0.,.73))
    for u in (-1.66,1.72):
        f.tube((u,.0,.51),(u,.0,1.066),.028,'Teca',n=5)
        f.lump(u,0.,1.105,.072,.072,.084,'Bombilla',n=7,bands=3)
        f.light('Carmen • farol',(u,-.12,1.0),.9,.08,'ffcf80')


def jabega(x, d, rumbo, l, rng):
    """A jábega, the slender rowing boat of the Málaga coast, with an eye painted on her bow: seven at the oars and a cox."""
    f = Frame('Jábega',x,d,mar,rumbo)
    casco(f,l,.2*l,((-.5,.04,.15),(-.44,.36,.115),(-.32,.7,.09),(-.15,.95,.078),(.05,1.,.077),(.22,.84,.086),(.36,.52,.108),(.45,.22,.14),(.52,.02,.195)),
          ((.24,'Rojo'),(.72,'Blanco'),(.86,'Verde'),(1.,'Amarillo')),'Madera',lanza=.07,regala='Verde')
    f.tube((.515*l,0.,.18*l),(.545*l,0.,.255*l),.013*l,'Rojo',.006*l,n=5)
    f.tube((-.495*l,0.,.14*l),(-.52*l,0.,.19*l),.01*l,'Rojo',.005*l,n=5)
    for s in (-1,1):                                                            # the eye
        g = f.child(.365*l,s*.0495*l,.064*l,90.+90.*s+s*26.)
        for r,m,e in ((.026,'Blanco',.006),(.017,'Azul',.012),(.008,'Negro',.018)):
            g.face([(r*l*cos(a),-e,r*.8*l*sin(a)) for a in (pi*i/5 for i in range(10))],m)
    k, camisa = .52, 'Rojo'
    g = f.child(name='Jábega • remeros')
    for i in range(7):
        u, s = -.27*l+.094*l*i, 1 if i%2 else -1
        f.box(u,0.,.07*l,.025*l,.17*l,.012*l,'Teca')
        q = g.child(u,s*.026*l,.074*l,-90.)                                       # they look aft
        q.tube((0.,.02*k,.0),(0.,-.12*k,.36*k),.105*k,camisa,.12*k,n=6)
        piel = rng.choice(pieles)
        cabeza(q,rng,0.,-.16*k,.46*k,k,piel)
        for e in (-1,1):
            q.tube((e*.05*k,-.02*k,.03*k),(e*.055*k,-.34*k,.05*k),.05*k,'Negro',.035*k,n=4)
            q.tube((e*.11*k,-.11*k,.31*k),(e*.05*k+.03*k,-.46*k,.24*k),.026*k,piel,n=3)
        hand, lock = (u-.46*k,s*.018*l,.076*l+.24*k), (u-.17*k,s*.1*l,.09*l)
        t = 2.5
        end = tuple(a+(c-a)*t for a,c in zip(hand,lock))
        end = (end[0]+.06*l,end[1],-.012*l)
        f.tube(hand,lock,.0055*l,'Teca',n=4)
        f.tube(lock,end,.0055*l,'Teca',n=4)
        w = [(end[0]+(end[0]-lock[0])*z+o,end[1]+(end[1]-lock[1])*z,end[2]+(end[2]-lock[2])*z*.6) for z,o in ((-.12,-.012*l),(-.12,.012*l),(.14,.018*l),(.14,-.018*l))]
        f.face(w,'Amarillo')
    q = g.child(-.405*l,0.,.1*l,90.)
    sentado(q,rng,k,.02,'Blanco',.4)
    f.tube((-.36*l,.0,.175*l),(-.62*l,.06*l,-.01*l),.006*l,'Teca',n=4)


def tabla(f, rng, k=.42):
    """Someone standing on a paddle board."""
    tono, l = rng.choice(('Turquesa','Naranja','Amarillo','Blanco','Rosa')), 1.12
    line = [(.5*l*cos(pi*i/7),.085*l*sin(pi*i/7)**.7) for i in range(8)]
    loop = [(x,-w) for x,w in reversed(line)]+[(x,w) for x,w in line[1:-1]]
    f.face([(*p,.055) for p in loop],tono)
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,-.01),(*b,-.01),(*b,.055),(*a,.055)],'Lona')
    f.box(.05*l,0.,.058,.3*l,.1*l,.006,'Gris claro')
    g = f.child(name='Tablas • gente')
    piel, traje, ella = rng.choice(pieles), rng.choice(trajes), rng.random() < .5
    for s in (-1,1):
        g.tube((s*.07,0.,.06),(s*.03*k,.0,.5*k+.04),.038*k,piel,.058*k,n=4)
    g.tube((0.,0.,.42*k+.05),(0.,0.,.57*k+.05),.098*k,traje,.09*k,n=6)
    g.tube((0.,0.,.57*k+.05),(.03*k,0.,.82*k+.04),.086*k,traje if ella else piel,.115*k,n=6)
    cabeza(g,rng,.04*k,0.,.92*k+.04,k,piel)
    a, b = (.16*k,-.1*k,1.02*k), (.34*k,-.52*k,-.02)
    f.tube(a,b,.0085,'Negro',n=4)
    f.face([(b[0]-.025,b[1]-.012,b[2]+.13),(b[0]+.035,b[1]-.0,b[2]+.13),(b[0]+.05,b[1]-.05,b[2]-.05),(b[0]-.02,b[1]-.06,b[2]-.05)],tono)
    for s,q in ((-1,.96),(1,.55)):
        p = tuple(u+(v-u)*(1.-q) for u,v in zip(a,b))
        g.tube((.03*k,s*.11*k,.78*k+.04),p,.03*k,piel,n=3)


def hidropedal(f, rng, tono, gente_=True):
    """A pedal boat: two floats, four seats and a slide."""
    for s in (-1,1):
        casco(f.child(0.,s*.23),1.25,.2,((-.5,.8,.13),(-.2,1.,.13),(.2,1.,.13),(.4,.6,.16),(.5,.05,.2)),((1.,tono),),'Blanco',calado=.05)
    f.box(-.05,0.,.17,.72,.5,.03,'Blanco')
    for x in (-.2,.14):
        for s in (-1,1):
            f.box(x,s*.12,.225,.17,.18,.07,tono)
            f.box(x-.085,s*.12,.3,.025,.18,.16,tono)
            if gente_ and (x > 0. or s > 0):
                sentado(f.child(x,s*.12,.0,90.,name='Hidropedales • gente'),rng,.38,.26,rng.choice(trajes))
    # The slide at the stern.
    f.face([(-.36,-.075,.5),(-.36,.075,.5),(-.62,.075,.2),(-.62,-.075,.2)][::-1],'Amarillo')
    f.face([(-.62,-.075,.2),(-.62,.075,.2),(-.78,.075,.12),(-.78,-.075,.12)][::-1],'Amarillo')
    for s in (-1,1):
        f.line([(-.34,s*.085,.17),(-.36,s*.085,.54),(-.62,s*.085,.25),(-.78,s*.085,.16)],.012,'Blanco',n=3)


def balandro(f, l, rng, tono='Blanco', liston='Azul marino', velas=False, cerca=False):
    """A cruising yacht, at her berth with the sail under its cover or under white canvas."""
    casco(f,l,.29*l,((-.5,.78,.13),(-.36,.93,.122),(-.16,1.,.117),(.06,.98,.12),(.25,.78,.132),(.4,.43,.148),(.51,.02,.168)),((.1,'Patente'),(.2,liston),(.86,tono),(1.,liston)),'Teca')
    caseta(f,[(-.14*l,.08*l),(.2*l,.062*l),(.29*l,.024*l)],.118*l,[(-.135*l,.066*l),(.14*l,.05*l),(.2*l,.02*l)],.17*l,'Blanco')
    for s in (-1,1):
        panel(f.child(.02*l,s*.0755*l,0.,90.+90.*s-4.*s),0.,.0,.147*l,.22*l,.02*l,'Vidrio 3')
    f.box(-.29*l,0.,.128*l,.25*l,.14*l,.02*l,'Teca')
    mx, alto_ = .09*l, 1.3*l
    f.tube((mx,0.,.1*l),(mx,0.,alto_),.013*l,'Inox',.009*l,n=5)
    for h,w in ((.56,.09),(.92,.065)):
        f.tube((mx,-w*l,h*l),(mx,w*l,h*l),.0045*l,'Inox',n=3)
    for s in (-1,1):
        f.line([(mx-.02*l,s*.135*l,.12*l),(mx,s*.09*l,.56*l),(mx,s*.065*l,.92*l),(mx,0.,1.25*l)],.0028*l,'Zinc',n=3)
    if velas:
        v = velas
        f.tube((mx,0.,.24*l),(-.38*l,.11*v*l,.25*l),.01*l,'Inox',n=5)
        vela(f,((mx-.015*l,0.,.27*l),(-.37*l,.11*v*l,.27*l),(mx-.05*l,.004*l,1.27*l),(mx-.012*l,0.,1.27*l)),(-.01*l,v*.075*l,0.),'Lona',12 if cerca else 7,7 if cerca else 4,'Costura' if cerca == 2 else None)
        vela(f,((.47*l,0.,.18*l),(-.04*l,.13*v*l,.2*l),(mx+.02*l,0.,1.15*l),(mx+.025*l,0.,1.14*l)),(0.,v*.075*l,0.),'Lona',11 if cerca else 6,6 if cerca else 4)
    else:
        f.tube((mx-.01*l,0.,.27*l),(-.35*l,0.,.285*l),.026*l,liston if liston != 'Blanco' else 'Azul marino',.02*l,n=6)
        f.tube((.49*l,0.,.19*l),(mx+.01*l,0.,1.2*l),.012*l,rng.choice(('Lona','Lona',liston)),.006*l,n=4)
        f.box(-.14*l,0.,.2*l,.1*l,.15*l,.06*l,rng.choice(('Azul marino',liston,'Lona')))


def lancha(f, l, rng, tono='Blanco', liston='Azul'):
    """A motor cruiser with a raked windscreen."""
    casco(f,l,.33*l,((-.5,.86,.13),(-.3,.97,.13),(0.,1.,.138),(.2,.85,.152),(.36,.55,.17),(.46,.24,.185),(.51,.02,.197)),((.14,'Patente'),(.62,tono),(.76,liston),(1.,tono)),'Blanco')
    f.box(-.33*l,0.,.137*l,.27*l,.24*l,.018*l,'Teca')
    caseta(f,[(-.2*l,.11*l),(.12*l,.09*l),(.22*l,.05*l)],.14*l,[(-.17*l,.09*l),(.02*l,.075*l),(.07*l,.04*l)],.26*l,'Cristal','Blanco')
    f.box(-.09*l,0.,.268*l,.24*l,.2*l,.016*l,'Blanco')
    f.tube((-.15*l,0.,.27*l),(-.18*l,0.,.39*l),.009*l,'Blanco',n=4)
    f.box(-.17*l,0.,.36*l,.03*l,.15*l,.012*l,'Blanco')
    f.box(-.4*l,0.,.17*l,.09*l,.2*l,.05*l,rng.choice(('Lona','Azul marino','Lona cruda')))


def gaviota(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.085*w,.23*w,.07*w,'Blanco',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.31*w,-.005*w),.032*w,'Amarillo',.01*w,n=4)
    f.face([(-.05*w,.18*w,.0),(.05*w,.18*w,.0),(.075*w,.32*w,.0),(-.075*w,.32*w,.0)],'Blanco')
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Gris claro')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.44*w,-.05*w,.1*w),(s*.42*w,.045*w,.1*w),(s*.3*w,.03*w,.12*w)][::s],'Gris claro')
        f.face([(s*.44*w,-.05*w,.1*w),(s*.55*w,.04*w,.07*w),(s*.42*w,.045*w,.1*w)][::s],'Negro')


# --- The seafront ---------------------------------------------------------------------------------------------

ALTO = .46                              # a storey of the blocks on the seafront
telas = ('Rojo','Azul','Verde botella','Naranja','Turquesa','Lona cruda','Azul marino','Almagra')


def macetero(f, x, d, z, w, rng, flor=True):
    """A trough of green along a parapet, some of it in flower."""
    g = f.child(name='Terrace flowers • terrazas')
    n = max(2,round(w/.17))
    for i in range(n):
        u = x+w*((i+.5)/n-.5)
        g.lump(u,d,z+.03,.1,.055,rng.uniform(.045,.08),'Naranjo %d'%rng.randint(2,4),rng,n=6,bands=2)
        if flor and rng.random() < .6:
            g.lump(u+rng.uniform(-.03,.03),d-.03,z+.07,.05,.04,.035,rng.choice(('Flor 0','Flor 1','Flor 3','Buganvilla 3')),rng,n=5,bands=2)


def terraza(f, w, z, n, rng, peto, tela, *, hondo=.32, plantas=.5, sol=.5):
    """One storey with a terrace right across: glazing at the back, partitions, a parapet with plants, awnings."""
    b = w/n
    f.box(0.,-hondo*.5,z-.02,w+.04,hondo,.045,'Cal')
    if peto == 'cristal':
        f.box(0.,-hondo+.02,z+.09,w,.012,.15,'Gris claro')
        f.box(0.,-hondo+.02,z+.176,w+.02,.024,.02,'Inox')
    elif peto == 'hierro':
        f.box(0.,-hondo+.02,z+.18,w+.02,.02,.018,'Hierro')
        for i in range(round(w/.08)+1):
            panel(f,w*(i/round(w/.08)-.5)*.985,-hondo+.018,z+.09,.012,.17,'Hierro')
    else:
        f.box(0.,-hondo+.02,z+.088,w+.024,.034,.175,peto)
    for j in range(n+1):
        f.box(w*(j/n-.5)*.985,-hondo*.45,z+.5*ALTO-.01,.03,hondo*.8,ALTO-.07,'Cal')
    for j in range(n):
        x = w*((j+.5)/n-.5)
        panel(f,x,-.006,z+.19,b*.82,.39,'Marco')
        for s in (-1,1):
            panel(f,x+s*b*.195,-.013,z+.185,b*.35,.34,vidrio(rng))
        if rng.random() < sol:
            toldo(f,x,-hondo*.86,z+ALTO-.06,b*.9,.2,.14,tela,tiras=3)
        if rng.random() < plantas and peto != 'hierro':
            macetero(f,x+rng.uniform(-.1,.1)*b,-hondo+.02,z+.18,b*rng.uniform(.4,.8),rng)
        elif rng.random() < .25:
            sentado(f.child(x,-hondo*.45,z),rng,.3,.09)


def tienda(f, w, n, rng, tela, abierto=True):
    """The ground floor: a restaurant or a shop behind wide panes, with one long awning."""
    b = w/n
    for j in range(n):
        x = w*((j+.5)/n-.5)
        for s in (-1,1):
            panel(f,x+s*b*.2,-.012,.215,b*.36,.35,vidrio(rng,True))
    f.box(0.,-.02,.02,w,.05,.09,rng.choice(('Azulejo','Piedra ocre','Hormigón gris')))
    if abierto:
        toldo(f,0.,-.0,.475,w*.97,.52,.15,tela,tiras=max(4,2*round(w/.5)+1))


def tejado(f, w, l, z, rng, d=0.):
    """The lived-in flat roof of a block: parapet, a set-back flat with its own terrace, sunshades, vents."""
    t, h = .07, .15
    for x,e,p,q in ((0.,t*.5,w,t),(0.,l-t*.5,w,t),(-w*.5+t*.5,l*.5,t,l-2*t),(w*.5-t*.5,l*.5,t,l-2*t)):
        f.box(x,d+e,z+h*.5,p,q,h,'Cal')
    panel_plano(f,0.,d+l*.5,z+.012,w-2*t,l-2*t,rng.choice(('Baldosín','Terrazo','Baldosín')))
    s, a = rng.choice((-1,1)), w*rng.uniform(.42,.56)
    g = f.child(s*(w*.5-a*.5-t),d+l*.5)
    prisma(g,rect(a,l*.4),z,z+.42,'Cal fría','Terrazo')
    g.box(0.,l*.2-.03,z+.43,a+.1,l*.4+.16,.03,'Cal')
    n = max(1,round(a/.45))
    for j in range(n):
        for e in (-1,1):
            panel(g,a*((j+.5)/n-.5)+e*a/n*.2,-.01,z+.19,a/n*.34,.3,vidrio(rng))
    if rng.random() < .6:
        toldo(g,0.,-.05,z+.41,a*.9,.3,.12,rng.choice(telas),tiras=5)
    u = -s*(w*.5-(w-a)*.5+.02)
    sombrilla(f.child(u,d+l*.3,z+.01,rng.uniform(0.,90.)),.36,rng.choice(telas),'Lona',.46)
    for e in (-1,1):
        f.box(u+e*.19,d+l*.3-.04,z+.05,.12,.34,.04,'Lona')
    macetero(f,u,d+.05,z+h,(w-a)*.7,rng)
    for _ in range(rng.choice((1,2,3))):
        f.box(u+rng.uniform(-.2,.2),d+l*rng.uniform(.66,.84),z+.07,.17,.13,.13,'Zinc')
    if rng.random() < .5:
        torno(f,[(z,.11),(z+.24,.11),(z+.28,.03)],rng.choice(('Gris claro','Celeste')),9,x=u,d=d+l*.8)


def bloque(f, w, l, pisos, rng, estilo, tela, abierto=True):
    """An apartment block of the seafront in one of four manners. Returns the height of its roof."""
    n, h = max(2,round(w/.8)), .52+ALTO*(pisos-1)
    muro = rng.choice(('Cal','Cal','Cal fría','Cal crema','Cal rosada'))
    if estilo == 'escalonado':                                                   # every storey stands a little farther back
        paso = min(.44,(l-.9)/max(1,pisos-1))
        for i in range(pisos):
            z0, z1, e = 0. if i == 0 else .52+ALTO*(i-1), .52+ALTO*i, paso*i
            prisma(f,rect(w,l-e,0.,e),z0-(.4 if i == 0 else 0.),z1,muro,'Baldosín')
            g = f.child(0.,e,z0)
            if i == 0:
                tienda(g,w,n,rng,tela,abierto)
                continue
            f.box(0.,e-paso+.03,z0+.085,w+.02,.05,.19,'Cal')
            for s in (-1,1):
                f.box(s*(w*.5-.02),e-paso*.5+.03,z0+.085,.045,paso-.06,.186,'Cal')
            for j in range(n):
                x, b = w*((j+.5)/n-.5), w/n
                panel(g,x,-.006,.19,b*.82,.39,'Marco')
                for s in (-1,1):
                    panel(g,x+s*b*.195,-.013,.185,b*.35,.34,vidrio(rng))
                if rng.random() < .5:
                    toldo(g,x,0.,ALTO-.03,b*.88,.27,.14,tela,tiras=3)
                elif rng.random() < .6:
                    sombrilla(g.child(x,-paso*.5,.0,rng.uniform(0.,90.)),.26,tela,'Lona',.36)
                macetero(f,x,e-paso+.03,z0+.17,b*.8,rng)
        tejado(f,w,l-paso*(pisos-1),h,rng,paso*(pisos-1))
        return h+.15
    prisma(f,rect(w,l),-.4,h,muro,'Terrazo')
    tienda(f,w,n,rng,tela,abierto)
    peto = rng.choice(('Cal','cristal','cristal','Cal')) if estilo == 'terrazas' else 'hierro'
    for i in range(1,pisos):
        z = .52+ALTO*(i-1)
        if estilo == 'terrazas':
            terraza(f,w,z,n,rng,peto,tela)
            continue
        for j in range(n):
            x, b = w*((j+.5)/n-.5), w/n
            if estilo == 'arcos':                                                # a loggia behind round arches
                panel(f,x,-.006,z+.2,b*.9,.4,'Cal crema' if muro != 'Cal crema' else 'Cal')
                arco(f,x,z+.03,b*.62,.17,vidrio(rng),-.008,8,'Piedra ocre',.045)
                panel(f,x,-.03,z+.07,b*.6,.012,'Hierro')
                panel(f,x,-.03,z+.14,b*.6,.012,'Hierro')
            elif (i+j)%2 == 0:
                panel(f,x,-.007,z+.2,.36,.4,'Marco')
                for s in (-1,1):
                    panel(f,x+s*.074,-.014,z+.195,.13,.35,vidrio(rng))
                balcon(f,x,z+.0,min(.56,b*.84),rng,hondo=.22)
                if rng.random() < .5:
                    toldo(f,x,-.0,z+ALTO-.03,min(.54,b*.8),.2,.12,tela,tiras=3)
            else:
                ventana(f,x,z+.12,.22,.26,rng,persiana='Persiana verde' if muro == 'Cal' else 'Persiana')
    if estilo == 'arcos':
        f.box(0.,-.02,h-.03,w+.02,.08,.06,'Piedra ocre')
        return cuatro_aguas(f,w,l,h,.36,rng.choice(tejas),.12)
    f.box(0.,-.02,h-.02,w+.02,.09,.05,'Cal')
    tejado(f,w,l,h,rng)
    return h+.15


# from x to x along the shore, storeys, manner and colour of the awnings
primera = ((-31.4,-28.6,5,'terrazas','Azul'), (-28.2,-25.6,4,'balcones','Verde botella'), (-25.2,-22.6,6,'terrazas','Lona cruda'), (-22.2,-19.6,5,'balcones','Azul marino'), (-19.2,-16.6,4,'terrazas','Naranja'),
           (-16.2,-13.6,6,'terrazas','Turquesa'), (-13.2,-10.9,4,'escalonado','Rojo'), (-7.55,-6.2,4,'balcones','Azul marino'), (-3.65,-1.2,3,'escalonado','Rojo'), (-.95,1.45,2,'arcos','Verde botella'),
           (1.65,3.85,3,'terrazas','Azul'), (5.35,8.,3,'balcones','Naranja'), (8.25,10.7,4,'terrazas','Turquesa'), (11.,13.3,3,'escalonado','Azul marino'), (13.6,16.2,5,'terrazas','Rojo'), (16.6,18.9,4,'balcones','Verde botella'),
           (19.3,22.1,5,'terrazas','Azul'), (22.5,25.,4,'escalonado','Lona cruda'), (25.4,28.2,5,'balcones','Azul marino'), (28.6,31.4,4,'terrazas','Naranja'))


def paseo(name='Paseo Marítimo'):
    """The axes of the seafront: x along the shore, d inland, level with the promenade."""
    return Frame(name,0.,0.,0.,giro)


def primera_linea(rng):
    """The first row behind the promenade, low in front of the old town, higher towards both sides, and the second row beside it."""
    for i,(a,b,pisos,estilo,tela) in enumerate(primera):
        f = paseo('Primera línea %d'%(i//5)).child((a+b)*.5,1.5+rng.uniform(-.05,.1))
        l = rng.uniform(2.1,2.5)
        h = bloque(f,b-a,l,pisos,rng,estilo,tela)
        tapan.append((a,b,costa((a+b)*.5)+1.5+l*.5,h))
    for a,b,d,pisos,estilo in ((-31.,-27.6,6.2,7,'balcones'),(-27.,-23.8,6.4,6,'terrazas'),(-23.2,-20.4,6.1,7,'balcones'),(-19.6,-17.,6.4,6,'balcones'),(-16.2,-13.4,6.2,7,'terrazas'),(-12.8,-10.4,6.5,5,'balcones'),
                               (14.4,17.,6.3,5,'balcones'),(17.8,20.6,6.2,6,'terrazas'),(21.2,24.,6.5,6,'balcones'),(24.6,27.6,6.2,7,'terrazas'),(28.2,31.,6.4,6,'balcones')):
        f = paseo('Segunda línea').child((a+b)*.5,d,suelo((a+b)*.5,d))
        h = bloque(f,b-a,2.4,pisos,rng,estilo,rng.choice(telas),False)
        tapan.append((a,b,costa((a+b)*.5)+d+1.2,h+suelo((a+b)*.5,d)))


# --- Ground, promenade and avenue ---------------------------------------------------------------------------------

avenida = -6.05, -3.75, 1.66, 6.5        # the Avenida del Mar: from x to x along the shore, from the promenade to the gardens
alameda = -8.2, -3., 6.55, 11.           # the gardens at its upper end
escalera = 3.98, 5.12, 4.6, 12.7         # the stepped lane that climbs from the seafront to the portal of the church
bajadas = -7.2, -2.4, 3.2, 8.6, 14.      # where steps lead down to the beach


def terreno():
    """The ground of the town and the paved seafront."""
    def at(i, j):
        x = -32.+i
        a = 1.4+costa(x)
        d = a+(24.3-a)*j/44.
        return xyz(x,d,suelo(x,d)-.05)
    grid_mesh('Bank',64,44,at,'Losa')
    f = paseo('Open forum')
    for i in range(33):
        a, b = -33.+2.*i, -31.+2.*i
        for t0,t1,m in ((-1.72,-1.2,'Losa rosa'),(-1.2,.12,'Losa'),(.12,.42,'Losa rosa'),(.42,1.66,'Losa')):
            f.face([(a,t0,0.),(b,t0,0.),(b,t1,0.),(a,t1,0.)],m)
    f = paseo('Road bed')
    for i in range(33):
        a, b = -33.+2.*i, -31.+2.*i
        q = [(a,4.3),(b,4.3),(b,5.6),(a,5.6)]
        f.face([(s,t,.0) for s,t in q],'Asfalto')
    # The wall towards the beach, broken by the steps, and the edge of the quay beside the marina.
    f = paseo()
    cut = [-8.5]+[v for s in bajadas for v in (s-.5,s+.5)]+[29.5]
    for a,b in zip(cut[::2],cut[1::2]):
        f.box((a+b)*.5,-1.76,-.12,b-a,.11,.5,'Cal')
        f.box((a+b)*.5,-1.76,.145,b-a+.04,.17,.035,'Piedra ocre')
    for s in bajadas:
        # The first riser used to stop short of the pavement, showing the
        # distant hillside between the steps when tilting the phone down.
        f.box(s,-1.7475,-.176,1.,.055,.352,'Losa rosa')
        for i in range(4):
            f.box(s,-1.86-.17*i,-.23-.03*i,1.,.17,.4-.06*i,'Losa')
        for k in range(17):
            t = -2.55-.2*k
            p = f.p(s,t,0.)
            f.box(s,t,en_arena(p.x*C-p.y*S,p.x*S+p.y*C)+.015,.8,.17,.05,'Teca')
    g = paseo('Muelle')
    g.box(-20.9,-1.86,-.62,24.6,.28,1.28,'Mampostería')
    g.box(-20.9,-1.87,.03,24.6,.34,.07,'Sillar')


def esculturas(rng):
    """The Avenida del Mar: marble paving, planted borders, basins and three bronzes on plinths."""
    a, b, t0, t1 = avenida
    f = paseo('Hand-laid limestone paving')
    n = 6
    for i in range(n):
        u, v = t0+(t1-t0)*i/n, t0+(t1-t0)*(i+1)/n
        zu, zv = [suelo(-4.9,t+costa(-4.9)) for t in (u,v)]
        f.face([(a,u,zu),(b,u,zu),(b,v,zv),(a,v,zv)],'Mármol')
    f = paseo('Avenida del Mar')
    m = 'Bronce'
    mid = (a+b)*.5
    for t,w in ((2.05,1.),(3.4,1.),(4.7,1.)):
        f.box(mid,t,.07,.98,.8,.16,'Piedra ocre')
        f.box(mid,t,.152,.86,.68,.012,'Turquesa')
        f.box(mid,t,.26,.36,.36,.46,'Cal')
        f.box(mid,t,.495,.42,.42,.03,'Piedra ocre')
    # A runner, a rider and a woman with raised arms: free inventions, all in dark bronze.
    g = f.child(mid,2.05,.51,-20.)
    g.tube((-.02,0.,.3),(.03,0.,.58),.05,m,.065,n=7)
    g.lump(.06,0.,.68,.042,.042,.055,m,n=7)
    g.line([(-.02,.03,.31),(.13,.05,.22),(.1,.05,.02)],.034,m,n=5)
    g.line([(-.02,-.03,.31),(-.12,-.05,.17),(-.27,-.05,.2)],.034,m,n=5)
    g.line([(.02,.07,.54),(-.12,.1,.44),(-.18,.09,.56)],.022,m,n=4)
    g.line([(.02,-.07,.54),(.14,-.1,.45),(.24,-.09,.55)],.022,m,n=4)
    g = f.child(mid,3.4,.51,195.)
    g.lump(0.,0.,.33,.2,.085,.095,m,n=8,bands=4)
    for x,s,e in ((.13,1,.06),(.12,-1,-.05),(-.13,1,-.06),(-.12,-1,.04)):
        g.line([(x,s*.045,.29),(x+e*.4,s*.05,.15),(x+e,s*.05,.0)],.024,m,n=4)
    g.tube((.15,0.,.38),(.26,0.,.56),.055,m,.034,n=6)
    g.tube((.245,0.,.57),(.35,0.,.5),.04,m,.024,n=6)
    g.line([(-.19,0.,.36),(-.27,0.,.28),(-.27,0.,.12)],.022,m,n=4)
    g.tube((0.,0.,.4),(.01,0.,.62),.048,m,.062,n=7)
    g.lump(.015,0.,.72,.04,.04,.052,m,n=7)
    for s in (-1,1):
        g.line([(0.,s*.05,.42),(.07,s*.1,.33),(.03,s*.11,.18)],.026,m,n=4)
        g.line([(.01,s*.065,.59),(.09,s*.07,.5),(.17,s*.02,.5)],.02,m,n=4)
    g = f.child(mid,4.7,.51)
    torno(g,[(0.,.13),(.25,.075),(.36,.06),(.5,.085),(.58,.05)],m,8)
    g.lump(0.,0.,.66,.042,.045,.055,m,n=7)
    for s in (-1,1):
        g.line([(s*.07,0.,.53),(s*.16,.0,.68),(s*.09,.0,.86)],.022,m,n=4)
    torno(g,[(.84,.13),(.87,.13)],m,10)
    # Borders with palms and low hedges on both sides.
    h = f.child(name='Clipped hedges • avenida')
    for s in (a+.16,b-.16):
        f.box(s,3.9,.045,.3,4.2,.14,'Cal')
        for i in range(15):
            h.lump(s,1.95+.28*i,.15,.13,.17,.1,'Naranjo %d'%rng.randint(2,3),rng,n=6,bands=2)
            if i%2:
                h.lump(s+rng.uniform(-.05,.05),1.95+.28*i,.23,.07,.07,.05,'Flor %d'%rng.choice((0,1,3)),rng,n=5,bands=2)
    p = f.child(name='Avenida • troncos')
    for t in (2.2,3.7,5.2):
        for s in (a+.16,b-.16):
            palmera(p.child(s,t,.05,rng.uniform(0.,360.)),rng.uniform(2.15,2.6),rng)
    for t in (2.7,4.1,5.7):
        farola(f.child(a+.52,t,.0,90.),1.1,1,t != 4.1,8.)
    gente(f.child(name='Avenida • gente'),[(mid+s,t,.01,n) for s,t,n in ((-.68,1.9,2),(.7,2.6,2),(-.66,3.1,1),(.72,3.9,3),(-.7,4.4,2),(.66,5.2,2),(.0,5.7,3),(-.35,2.75,1),(.3,4.05,2),(0.,1.15,3))],rng)


def jardines(rng):
    """The Alameda: four beds under broad old trees round a tiled fountain, benches of coloured tiles and a kiosk for flowers."""
    a, b, d0, d1 = alameda
    p, q, u, v = -5.98, -4.62, 8.05, 9.5
    f = Frame('Gravel')
    def cuadro(g, x0, x1, y0, y1, mat, z=0., n=3):
        for i in range(n):
            s, t = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n
            g.face([(x,y,suelo(x,y)+z) for x,y in ((x0,s),(x1,s),(x1,t),(x0,t))],mat)
    cuadro(f,p,q,d0,d1,'Albero pisado',n=8)
    for x0,x1 in ((a,p),(q,b)):
        cuadro(f,x0,x1,u,v,'Albero pisado')
    g = Frame('Field')
    h, k = Frame('Clipped hedges • Alameda'), Frame('Alameda')
    beds = [(a,p,d0,u),(q,b,d0,u),(a,p,v,d1),(q,b,v,d1)]
    for x0,x1,y0,y1 in beds:
        cuadro(g,x0,x1,y0,y1,'Césped',n=2)
        for x,y,l,turn in (((x0+x1)*.5,y0+.08,x1-x0,0.),((x0+x1)*.5,y1-.08,x1-x0,0.),(x0+.08,(y0+y1)*.5,y1-y0,90.),(x1-.08,(y0+y1)*.5,y1-y0,90.)):
            c = h.child(x,y,suelo(x,y),turn)
            for i in range(round(l/.3)):
                c.lump(.3*(i+.5)-l*.5,0.,.09,.18,.09,.12,'Naranjo %d'%rng.randint(1,3),rng,n=6,bands=2)
    t = Frame('Alameda • troncos')
    for x,y,s,r in ((-7.7,7.05,1.95,.8),(-6.65,7.35,1.75,.7),(-3.6,7.2,1.6,.62),(-7.6,10.2,2.2,.85),(-6.55,10.4,2.1,.78),(-4.1,10.35,1.95,.72),(-3.3,10.1,1.7,.62)):
        arbol(t.child(x,y,suelo(x,y)),'Garden trunks • Alameda','Ficus',s,r,rng,8,.62)
    for x,y,s in ((-6.2,6.75,3.),(-4.4,6.8,2.8),(-7.1,9.75,3.5),(-4.25,9.75,3.3)):
        palmera(t.child(x,y,suelo(x,y),rng.uniform(0.,360.)),s,rng,True,rng.random() < .4)
    x, y = (p+q)*.5, (u+v)*.5
    c = k.child(x,y,suelo(x,y))
    torno(c,[(-.1,.56),(.2,.56),(.22,.5)],'Azulejo',8,tapa=False)
    torno(c,[(.22,.5),(.14,.47)],'Turquesa',8)
    torno(c,[(.1,.09),(.4,.06),(.42,.26),(.48,.28),(.5,.05),(.72,.045),(.74,.15),(.78,.16),(.8,.04),(.9,.02)],'Mármol',8)
    for x,y,turn in ((p-.02,7.5,-90.),(q+.02,7.4,90.),(p-.02,10.3,-90.),(q+.02,10.3,90.)):
        banco(k.child(x,y,suelo(x,y),turn),.62)
    c = k.child(-3.35,6.25,suelo(-3.35,6.25),-6.)                                 # the kiosk
    torno(c,[(0.,.3),(.55,.3)],'Verde botella',8)
    torno(c,[(.54,.42),(.6,.4),(.78,.05),(.84,.02)],'Zinc',8)
    for i in range(3):
        c.box(-.26+.26*i,-.4,.08,.2,.16,.16,'Madera')
        c.child(name='Terrace flowers • kiosco').lump(-.26+.26*i,-.4,.21,.11,.09,.09,('Flor 0','Flor 2','Flor 1')[i],rng,n=6)
    for x,y in ((p+.12,6.75),(q-.12,9.35)):
        farola(k.child(x,y,suelo(x,y)),1.15,2,True,9.)
    gente(k.child(name='Alameda • gente'),[(x,y,suelo(x,y),n) for x,y,n in ((-5.3,6.9,2),(-5.6,7.6,1),(-3.6,6.0,2),(-5.1,9.9,2),(-5.9,8.6,2),(-6.8,8.7,2))],rng)


def promenade(rng):
    """Two rows of palms, lamps, tiled benches and the evening stroll."""
    f = paseo()
    p = f.child(name='Paseo • troncos')
    parterre = f.child(name='Clipped hedges • paseo')
    for i in range(24):
        s = -29.6+2.6*i
        if min(abs(s-b) for b in bajadas) < .62:
            s += .75
        for t,h in ((-1.42,rng.uniform(1.95,2.5)),(.27,rng.uniform(1.75,2.25))):
            if t > 0.:
                s += 1.3
                if avenida[0]+.2 < s < avenida[1]-.2 or escalera[0]-.1 < s < escalera[1]+.1:
                    continue
            cerca = abs(s) < 13.
            torno(f,[(0.,.24),(.05,.24),(.055,.2)],'Barro',8,x=s,d=t)
            for k in range(4):
                a = 1.57*k+.4
                parterre.lump(s+.11*cos(a),t+.11*sin(a),.08,.09,.09,.055,('Naranjo 3','Flor 0','Naranjo 2','Flor 3')[k],rng,n=5,bands=2)
            palmera(p.child(s,t,.03,rng.uniform(0.,360.)),h,rng,cerca)
    for i in range(17):
        s = -27.6+3.4*i
        if min(abs(s-b) for b in bajadas) < .5:
            s += .6
        farola(f.child(s,-1.52,0.),1.3,2,-24. < s < 24.,8.5)
        if i%2 or abs(s) < 11.:
            banco(f.child(s+.95,-1.18,0.,180.),.55)
    spots = []
    for _ in range(400):
        s, t = rng.uniform(-22.,22.), rng.uniform(-.95,-.02)
        if all(hypot(s-a,(t-b)*1.4) > .48 for a,b,_,_ in spots):
            spots.append((s,t,.0,rng.choice((1,2,2,2,3))))
        if len(spots) == 56:
            break
    gente(f.child(name='Paseantes'),spots,rng)
    # Restaurant tables under the awnings.
    m = f.child(name='Terrazas del paseo')
    for a,b,_,_,tela in primera:
        if b < -21. or a > 22.:
            continue
        for i in range(max(2,round((b-a)/.62))):
            s = a+.3+(b-a-.6)*i/max(1,round((b-a)/.62)-1)
            if escalera[0]-.15 < s < escalera[1]+.15 or min((s-(-28.3+2.6*k))**2 for k in range(24)) < .09:
                continue
            q = m.child(s+rng.uniform(-.05,.05),.72+rng.uniform(-.05,.05),0.)
            mesa(q,rng,2,'Madera' if i%2 else 'Azul')
            if i%2 == 0 and rng.random() < .8:
                sombrilla(q,.38,tela,'Lona',.6,8)


# --- The beach -----------------------------------------------------------------------------------------------------

libre = []                               # taken places on the sand: (x, d, radius)


def en_playa(s, t):
    """World position and height of a place on the sand, given along the shore."""
    p = paseo().p(s,t,0.)
    x, d = p.x*C-p.y*S, p.x*S+p.y*C
    return x, d, en_arena(x,d)


def cabe(x, d, r):
    if any(hypot(x-a,d-b) < r+q for a,b,q in libre):
        return False
    libre.append((x,d,r))
    return True


def hamaca(f, rng, tela, ocupada=False):
    f.box(0.,-.06,.12,.2,.44,.028,tela)
    f.face([(-.1,.16,.13),(.1,.16,.13),(.1,.31,.26),(-.1,.31,.26)],tela)
    for u in (-.085,.085):
        for v in (-.23,.12):
            f.box(u,v,.055,.02,.02,.11,'Madera')
    if ocupada:
        banista(f.child(0.,-.02,.13),rng,'tumbado',.4,False)


def rancho(f, rng, tela):
    """A thatched shade on a pole with two sunbeds."""
    f.tube((0.,0.,-.05),(0.,0.,.7),.022,'Madera',n=5)
    torno(f,[(.52,.52),(.545,.53),(.62,.4),(.74,.15),(.82,.02)],'Paja',9)
    for s in (-1,1):
        hamaca(f.child(s*.27,-.04,0.),rng,tela,rng.random() < .5)


def chiringuito(f, rng, tela):
    """A beach bar: a white hut under a thatched roof, a counter with stools and tables on a deck beneath a reed canopy."""
    f.box(0.,-.35,.02,3.1,2.5,.13,'Teca')
    prisma(f,rect(1.9,.85,0.,-.1),.05,.86,'Cal')
    panel(f,0.,-.112,.56,1.6,.3,'Vidrio 5')
    f.box(0.,-.2,.4,1.7,.2,.04,'Madera')
    for i in range(7):
        f.lump(-.7+.233*i,-.2,.47,.028,.028,.06,('Verde','Naranja','Rojo','Verde botella','Amarillo')[i%5],n=5,bands=2)
    cuatro_aguas(f,2.25,1.25,.88,.62,'Paja',.12,0.,-.33)
    for u in (-1.42,0.,1.42):
        for v in (-1.52,-.62):
            f.box(u,v,.42,.045,.045,.74,'Madera')
    f.box(0.,-1.07,.8,3.05,1.05,.03,'Paja')
    f.box(0.,-1.6,.79,3.1,.03,.06,tela)
    for i in range(4):
        g = f.child(-.66+.44*i,-.38,.085)
        g.box(0.,0.,.11,.03,.03,.22,'Hierro')
        torno(g,[(.21,.06),(.235,.06)],tela,7)
        if i != 2:
            sentado(g.child(0.,0.,0.,180.),rng,.36,.23)
    for u,v in ((-1.05,-1.12),(0.,-1.2),(1.05,-1.12)):
        mesa(f.child(u,v,.085),rng,3,tela)
    for u,v in ((-2.05,-.75),(2.05,-.75),(-2.1,-1.85),(2.05,-1.9),(-.7,-2.15),(.75,-2.2)):
        g = f.child(u,v,.0)
        sombrilla(g,.42,tela,'Lona',.64,8)
        mesa(g,rng,3,'Madera')
    for (a,b),(c,d) in (((-1.52,-1.62),(1.52,-1.62)),((-1.52,-1.62),(-2.4,-2.3)),((1.52,-1.62),(2.4,-2.35))):
        for i in range(8):
            q = i/7.
            f.lump(a+(c-a)*q,b+(d-b)*q-.02,.76-.12*sin(pi*q)+(.1*q if abs(c) > 2 else 0.),.02,.02,.025,'Bombilla',n=5,bands=2)
    for u in (-2.4,2.4):
        f.tube((u,-2.33,-.05),(u,-2.33,.88),.018,'Blanco',n=4)
    f.light('Chiringuito',(-.75,-.9,.66),6.,.12,'ffc27a')
    f.light('Chiringuito',(.8,-.9,.66),6.,.12,'ffc27a')


def espetero(f, rng, humo=None):
    """An old rowing boat full of sand. Sardines on reeds roast beside the embers."""
    casco(f.child(0.,0.,.12),1.55,.5,((-.5,.5,.27),(-.38,.8,.235),(-.15,1.,.215),(.1,.98,.22),(.28,.76,.245),(.41,.42,.285),(.51,.03,.35)),((.35,'Azul'),(.8,'Blanco'),(1.,'Rojo')),'Albero pisado',calado=.04,regala='Blanco')
    for x in (-.4,.38):
        f.box(x,0.,.08,.09,.4,.2,'Madera')
    f.lump(-.05,.03,.45,.42,.13,.05,'Albero',rng,n=9,bands=4)
    for i in range(5):
        f.tube((-.36+.14*i,.03,.49),(-.24+.14*i,.06,.51),.024,'Corteza',n=4)
        f.lump(-.31+.14*i,.03,.51,.05,.04,.03,'Brasa',n=5,bands=2)
    for i in range(6):
        x = -.4+.145*i
        f.tube((x,-.1,.45),(x+.02,-.03,.83),.008,'Paja',n=3)
        for j in range(4):
            t = .3+.16*j
            f.lump(x+.02*t,-.1+.07*t-.008,.45+.38*t,.055,.012,.02,'Sardina',n=6,bands=2)
    c = f.child(.08,.5,0.,10.)
    persona(c,Random(8),.4)
    f.light('Espetos',(-.05,-.12,.68),3.2,.08,'ff8a3c')
    if humo:
        p = f.p(-.05,.05,.62)
        bd.plume(humo,p.x*C-p.y*S,p.x*S+p.y*C,p.z,1.5,mouth=.1,lean=.55,wide=.13,haze=.05,seed=5,paint=False)


def barca(f, l, tonos, rng):
    """A small fishing boat drawn up on the sand."""
    f = f.child(0.,0.,.07*l)
    casco(f,l,.36*l,((-.5,.62,.2),(-.36,.86,.17),(-.12,1.,.155),(.12,.96,.16),(.3,.72,.185),(.42,.4,.22),(.51,.03,.28)),((.3,tonos[0]),(.85,tonos[1]),(1.,tonos[2])),'Madera',calado=.06,regala=tonos[2])
    for u in (-.25,.0,.22):
        f.box(u*l,0.,.175*l,.06*l,.3*l,.02*l,tonos[1])
    f.lump(-.12*l,.02*l,.19*l,.1*l,.08*l,.05*l,rng.choice(('Verde botella','Naranja','Azul')),rng,n=7,bands=3)
    f.tube((.3*l,-.07*l,.21*l),(-.42*l,-.1*l,.22*l),.012*l,'Teca',n=4)


def vida_de_playa(rng):
    """Everything on the sand: bars, thatched shades, boats, the lifeguard and a crowd under coloured sunshades."""
    for s in bajadas:
        for t in (-2.2,-2.9,-3.6,-4.3,-5.,-5.7):
            x, d, _ = en_playa(s,t)
            libre.append((x,d,.45))
    for s,t,tela,turn in ((-4.85,-3.35,'Azul',giro),(6.05,-3.3,'Rojo',giro),(18.6,-3.4,'Turquesa',giro)):
        x, d, z = en_playa(s,t)
        chiringuito(Frame('Chiringuito %d'%(s > 0),x,d,z,turn),rng,tela)
        for u,v in ((-1.8,-1.3),(-.6,-1.3),(.6,-1.3),(1.8,-1.3),(-.8,0.),(.8,0.),(-1.4,-.4),(1.4,-.4)):
            libre.append((x+u,d+v,.7))
    for s,t,turn,humo in ((-2.05,-6.55,14.,None),(7.75,-6.35,-12.,'Espetos')):
        x, d, z = en_playa(s,t)
        libre.append((x,d,1.))
        espetero(Frame('Espeteros',x,d,z,turn),rng,humo)
    f = Frame('Ranchos')
    for g0,tela,n in ((-.85,'Azul',4),(10.1,'Rojo',4),(21.2,'Naranja',4)):
        for i in range(n):
            for j in range(2):
                x, d, z = en_playa(g0+1.02*i+.2*j,-3.15-1.35*j)
                if cabe(x,d,.5):
                    rancho(f.child(x,d,z,giro+4.),rng,tela)
    # The lifeguard's chair, boats on the sand, pedal boats for hire.
    x, d, z = en_playa(3.15,-7.05)
    libre.append((x,d,.7))
    f = Frame('Socorrista',x,d,z,-18.)
    for u in (-1,1):
        for v in (-1,1):
            f.tube((u*.27,v*.27,-.05),(u*.17,v*.17,.8),.024,'Blanco',n=5)
    for h in (.27,.52):
        for s in (-1,1):
            f.box(s*.225,0.,h,.028,.42,.028,'Blanco')
    f.box(0.,0.,.82,.48,.44,.045,'Rojo')
    f.box(0.,.16,1.,.36,.035,.32,'Rojo')
    sentado(f.child(0.,.02,.84),rng,.4,.05,'Rojo')
    sombrilla(f.child(.0,.08,.84),.4,'Rojo','Blanco',.62)
    f.tube((-.24,.22,.82),(-.24,.22,1.62),.011,'Blanco',n=4)
    p = f.p(-.24,.22,1.6)
    tricolour('Socorrista • bandera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.3,('2f9f5c',),.2)
    f = Frame('Barcas')
    for s,t,turn,l,tonos in ((-6.45,-6.9,62.,1.3,('Almagra','Blanco','Azul')),(-5.5,-7.05,74.,1.15,('Azul','Celeste','Blanco')),(-4.65,-6.8,66.,1.25,('Verde botella','Blanco','Rojo')),(16.9,-5.6,58.,1.2,('Azul','Blanco','Amarillo'))):
        x, d, z = en_playa(s,t)
        libre.append((x,d,.62))
        barca(f.child(x,d,z,180.+turn),l,tonos,rng)
    f = Frame('Hidropedales')
    for s,t,turn,tono in ((10.1,-7.1,78.,'Amarillo'),(11.05,-7.2,84.,'Rojo'),(12.,-7.05,80.,'Azul'),(-7.6,-7.15,86.,'Naranja')):
        x, d, z = en_playa(s,t)
        libre.append((x,d,.62))
        hidropedal(f.child(x,d,z+.06,180.+turn),rng,tono,False)
    p = Frame('Playa • troncos')
    for s,t,h in ((-7.95,-2.75,2.5),(-7.75,-3.35,2.1),(1.15,-2.3,2.3),(1.75,-2.45,1.9),(9.55,-2.4,2.4),(14.75,-2.5,2.3),(15.2,-3.,2.)):
        x, d, z = en_playa(s,t)
        libre.append((x,d,.25))
        palmera(p.child(x,d,z,rng.uniform(0.,360.)),h,rng,True,h > 2.35)
    folk, shade = Frame('Bañistas'), Frame('Sombrillas')
    pares = (('Rojo','Blanco'),('Azul','Blanco'),('Amarillo','Blanco'),('Verde','Blanco'),('Naranja','Amarillo'),('Turquesa','Blanco'),('Celeste','Azul'),('Rosa','Blanco'),('Amarillo','Rojo'),('Lila','Blanco'),('Azul marino','Blanco'))
    n = m = 0
    for _ in range(3000):
        s = rng.uniform(-7.9,24.)
        x, d, z = en_playa(s,rng.uniform(-8.35,-2.3))
        off = d-orilla(x)
        if n < 62 and off > 1. and cabe(x,d,.42):
            sombrilla(shade.child(x,d,z,rng.uniform(0.,45.)),rng.uniform(.38,.46),*pares[n%len(pares)],h=rng.uniform(.56,.66))
            a = rng.uniform(0.,2*pi)
            for i in range(rng.choice((1,2,2,2))):
                u, v = x+.4*cos(a+2.2*i), d+.4*sin(a+2.2*i)
                banista(folk.child(u,v,en_arena(u,v),rng.uniform(-50.,50.)),rng,rng.choice(('tumbado','sentado','sentado','pie')))
            n += 1
        elif n >= 62 and m < 24 and off > .4 and cabe(x,d,.2):
            banista(folk.child(x,d,z,rng.uniform(0.,360.)),rng,rng.choice(('pie','pie','sentado')))
            m += 1
    # At the water's edge and in the shallows.
    for i in range(54):
        x = rng.uniform(-7.4,15.) if i%5 else rng.uniform(17.6,24.)
        off = rng.uniform(-2.3,.3)
        d = orilla(x)+off
        if off > -.45:
            banista(folk.child(x,d,max(en_arena(x,d),mar-.05),rng.uniform(0.,360.)),rng,'pie')
        else:
            banista(folk.child(x,d,mar+.02,rng.uniform(0.,360.)),rng,'agua')


# --- The marina and the lighthouse ------------------------------------------------------------------------------------------

def faro(rng):
    """The slim white lighthouse beside the marina: two galleries, narrow windows, a glazed lantern."""
    x, t = -8.36, 2.65
    f = paseo('Faro').child(x,t,0.)
    torno(f,[(-.1,.66),(.5,.66),(.56,.7),(.62,.7)],'Cal',8)
    torno(f,[(.6,.36),(4.6,.235)],'Cal',14,tapa=False)
    for z,r in ((4.45,.42),(5.1,.36)):
        torno(f,[(z-.14,.235),(z-.02,r),(z+.04,r)],'Cal',14)
        ring = [(r*.95*cos(2*pi*i/14),r*.95*sin(2*pi*i/14)) for i in range(14)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            f.tube((*a,z+.03),(*a,z+.24),.009,'Blanco',n=3)
            for h in (.14,.24):
                f.tube((*a,z+h),(*b,z+h),.009,'Blanco',n=3)
    torno(f,[(4.48,.225),(5.0,.215)],'Cal',14,tapa=False)
    torno(f,[(5.13,.2),(5.24,.2)],'Azul marino',12)
    torno(f,[(5.24,.17),(5.62,.17)],'Linterna',10,tapa=False)
    for i in range(10):
        a = 2*pi*i/10
        f.tube((.185*cos(a),.185*sin(a),5.23),(.185*cos(a),.185*sin(a),5.64),.008,'Hierro',n=3)
    torno(f,[(5.62,.24),(5.68,.23),(5.84,.09),(5.88,.05)],'Azul marino',12)
    f.lump(0.,0.,5.93,.05,.05,.055,'Azul marino',n=7)
    f.tube((0.,0.,5.95),(0.,0.,6.2),.009,'Hierro',n=4)
    for z in (1.35,2.35,3.35):
        r = .36-.125*(z-.6)/4.
        panel(f,0.,-r-.006,z,.09,.3,'Azul marino')
        panel(f,0.,-r-.012,z,.05,.24,'Vidrio 3')
    for i in range(3):
        g = f.child(0.,0.,0.,-45.+45.*i)
        panel(g,0.,-.615,.24,.24,.36,'Puerta' if i == 1 else 'Vidrio 2')
    f.light('Faro',(0.,-.5,5.45),13.,.12,'ffe0a0')
    f.light('Faro',(-.6,-1.3,.7),12.,.2,'ffdca8',(0.,0.,3.4))
    t = f.child(name='Paseo • troncos')
    for u,v,h in ((-1.05,.3,2.7),(-.78,-.62,2.1),(-1.5,-.5,2.4)):
        palmera(t.child(u,v,0.,rng.uniform(0.,360.)),h,rng)


def al_lado(line):
    """Unit vectors to the left of a polyline at each of its points, lengthened at the bends."""
    s = [(-(q[1]-p[1])/hypot(q[0]-p[0],q[1]-p[1]),(q[0]-p[0])/hypot(q[0]-p[0],q[1]-p[1])) for p,q in zip(line,line[1:])]
    out = []
    for i in range(len(line)):
        a, b = s[max(0,i-1)], s[min(len(s)-1,i)]
        k = 2./((a[0]+b[0])**2+(a[1]+b[1])**2)
        out.append(((a[0]+b[0])*k,(a[1]+b[1])*k))
    return out


def dique(f, line, w, z0, z1, mat, fuera=0., corto=0.):
    """A wall of constant width along a polyline without gaps at the bends. fuera shifts it to the left, corto takes a little off both ends."""
    n = al_lado(line)
    def hacia(p, q):
        k = corto/hypot(q[0]-p[0],q[1]-p[1])
        return p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k
    line = [hacia(line[0],line[1])]+list(line[1:-1])+[hacia(line[-1],line[-2])]
    left, right = [[(x+u*(fuera+s*w*.5),d+v*(fuera+s*w*.5)) for (x,d),(u,v) in zip(line,n)] for s in (1,-1)]
    for i in range(len(line)-1):
        a, b, c, e = right[i], right[i+1], left[i+1], left[i]
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
        f.face([(*c,z0),(*e,z0),(*e,z1),(*c,z1)],mat)
        f.face([(*a,z1),(*b,z1),(*c,z1),(*e,z1)],mat)
    f.face([(*left[0],z0),(*right[0],z0),(*right[0],z1),(*left[0],z1)],mat)
    f.face([(*right[-1],z0),(*left[-1],z0),(*left[-1],z1),(*right[-1],z1)],mat)


def rocas(f, line, rng, filas, paso=.4):
    """Boulders along a mole in courses given as (offset to the left, height of their middle, size)."""
    n = al_lado(line)
    for i in range(len(line)-1):
        (x0,d0), (x1,d1), (a0,b0), (a1,b1) = line[i], line[i+1], n[i], n[i+1]
        for o,z,size in filas:
            k = max(1,round(hypot(x1-x0,d1-d0)/(paso*size/.27)))
            for j in range(k):
                t, w = (j+rng.uniform(.2,.8))/k, o+rng.uniform(-.09,.09)
                s = size*rng.uniform(.78,1.2)
                f.lump(x0+(x1-x0)*t+w*(a0+(a1-a0)*t),d0+(d1-d0)*t+w*(b0+(b1-b0)*t),mar+z+rng.uniform(-.05,.05),s*1.12,s,s*.82,'Escollera',rng,n=6)


def puerto(rng):
    """The yacht harbour on the left: quay, pontoons with yachts and motor boats, the long mole with its light."""
    f = Frame('Puerto')
    g = Frame('Escollera • muelles')
    dique(g,escollera,1.2,mar-.4,mar+.62,'Hormigón gris')                        # the walk on the mole and its parapet towards the sea
    dique(g,escollera,.16,mar+.5,mar+.98,'Cal',.5,.05)
    dique(g,contradique,.9,mar-.4,mar+.52,'Hormigón gris')
    dique(g,contradique,.13,mar+.4,mar+.8,'Cal',.36,.05)
    g = Frame('Escollera • rocas')
    rocas(g,escollera,rng,((.74,.42,.25),(1.02,.2,.28),(1.32,-.02,.27)))
    rocas(g,contradique,rng,((.58,.3,.2),(.82,.1,.22)))
    for x,d in ((escollera[0][0]+.75,escollera[0][1]+.2),(escollera[0][0]+.8,escollera[0][1]-.35),(escollera[0][0]+.45,escollera[0][1]+.72),(contradique[-1][0]+.35,contradique[-1][1]-.55),(contradique[-1][0]-.25,contradique[-1][1]-.6)):
        for k in range(3):
            s = rng.uniform(.2,.3)
            g.lump(x+rng.uniform(-.14,.14),d+rng.uniform(-.14,.14),mar+.02+.14*k,s*1.1,s,s*.8,'Escollera',rng,n=6)
    rocas(g,espigon,rng,((-.78,0.,.25),(-.46,.2,.27),(-.14,.33,.27),(.17,.34,.26),(.48,.2,.27),(.8,0.,.25)),.42)
    for (x,d),h,m,tone in ((escollera[0],1.35,'Baliza roja','ff4a34'),(contradique[-1],1.2,'Baliza verde','3cff96')):
        g = f.child(x,d,mar+(.62 if m == 'Baliza roja' else .5))
        base = 'Rojo' if m == 'Baliza roja' else 'Verde'
        torno(g,[(-.2,.36),(.12,.34),(.16,.2)],'Cal',8)
        torno(g,[(.14,.15),(h*.72,.105)],base,10)
        torno(g,[(h*.72,.12),(h*.76,.2),(h*.8,.2)],'Blanco',10)
        torno(g,[(h*.8,.07),(h*.95,.07)],m,8)
        torno(g,[(h*.95,.1),(h*1.05,.02)],base,8)
        g.light('Baliza',(0.,-.32,h*.86),2.2,.08,tone)
    # Pontoons at right angles to the quay.
    g = Frame('Pantalanes')
    n = 0
    for i,x in enumerate((-10.9,-14.6,-18.3,-22.,-25.7)):
        a, b = -2.1+costa(x), -11.6
        g.box(x,(a+b)*.5,mar+.16,.5,a-b,.1,'Pantalán')
        for k in range(9):
            g.tube((x,a-1.05*k-.5,mar-.3),(x,a-1.05*k-.5,mar+.5),.045,'Gris claro',n=6)
        for k in range(7):
            for s in (-1,1):
                if rng.random() < .1:
                    continue
                y, l = a-1.1-1.3*k, rng.uniform(1.15,1.6)
                h = Frame('Barcos del puerto %d'%(i//2),x+s*(.3+.52*l),y,mar,0. if s < 0 else 180.)
                tono, liston = rng.choice(('Blanco','Blanco','Blanco','Casco azul','Lona')), rng.choice(('Azul marino','Rojo','Azul','Verde botella','Turquesa'))
                (lancha if rng.random() < .34 else balandro)(h,l,rng,tono,liston)
        if i < 4:
            g.light('Pantalán',(x,-6.,mar+.8),5.,.12,'ffd9a0')
    # Along the quay: the harbour office, a boat crane and more masts.
    q = paseo('Capitanía').child(-11.5,.1,0.)
    prisma(q,rect(2.,.95),-.05,.62,'Cal','Baldosín')
    toldo(q,0.,0.,.56,1.9,.36,.13,'Azul marino',tiras=7)
    for j in range(4):
        panel(q,-.72+.48*j,-.012,.24,.34,.36,vidrio(rng,True))
    prisma(q.child(.45,.3),rect(.8,.6),.62,1.2,'Cal fría')
    panel(q.child(.45,.3),0.,-.012,.95,.66,.26,'Vidrio 3')
    q.box(.45,.6,1.215,.96,.76,.035,'Azul marino')


# --- The church of the Encarnación ----------------------------------------------------------------------

def moldura(f, w, l, z, x=0., d=0., h=.1, sale=.07, mat='Piedra ocre'):
    """A cornice round a rectangular shaft centred on (x, d). Its top is at z."""
    rows = ((z-h,.004),(z-.55*h,.35*sale),(z-.45*h,.8*sale),(z-.1*h,sale),(z,sale),(z+.03,.01))
    f.shape([(x+i*(w*.5+e),d+j*(l*.5+e),v) for v,e in rows for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(5) for i in range(4)],mat)


def pinaculo(f, x, d, z, h, mat='Piedra ocre'):
    f.box(x,d,z+.16*h,.3*h,.3*h,.32*h,mat)
    torno(f,[(z+.32*h,.08*h),(z+.44*h,.15*h),(z+.6*h,.13*h),(z+.7*h,.05*h),(z+.78*h,.09*h),(z+.9*h,.07*h),(z+h,.004)],mat,7,x=x,d=d)


def campanario(f, w):
    """The tower at the west end: two plain white stages between ochre quoins, the belfry and a small octagon under a tiled cap."""
    c = w*.5
    f.box(c,c,-.24,w+.14,w+.14,1.2,'Piedra ocre')
    f.box(c,c,.385,w+.08,w+.08,.05,'Piedra ocre')
    levels = ((.4,2.62,w),(2.72,4.5,w-.08),(4.6,6.02,w-.14))
    for z0,z1,q in levels:
        f.box(c,c,(z0+z1)*.5,q,q,z1-z0+.06,'Cal')
        moldura(f,q,q,z1+.08,c,c,.13,.09)
    moldura(f,w-.14,w-.14,6.2,c,c,.16,.15)
    for lado in range(4):
        g = f.child(c,c,0.,90.*lado)
        for z0,z1,q in levels[:2]:
            n = round((z1-z0-.1)/.155)
            for i in range(n):
                z, t = z0+(z1-z0-.1)*(i+.5)/n, .24 if i%2 else .15
                for s in (-1,1):
                    panel(g,s*(q*.5-t*.5),-q*.5-.007,z,t,(z1-z0-.1)/n*.93,'Piedra ocre')
        q = levels[1][2]*.5
        arco(g,0.,1.35,.17,.32,'Sombra',-levels[0][2]*.5,6,'Piedra ocre',.06)
        arco(g,0.,3.2,.24,.44,'Vidrio 1',-q,8,'Piedra ocre',.07)
        balcon(g,0.,3.16,.5,Random(3),hondo=.13,d=-q)
        q = levels[2][2]*.5
        for s in (-1,1):
            f_ = g.child(0.,-q)
            for e in (.36,.64):
                f_.box(s*e,-.03,5.27,.1,.06,1.16,'Piedra ocre')
                f_.box(s*e,-.04,4.73,.14,.09,.1,'Piedra ocre')
                f_.box(s*e,-.04,5.83,.14,.09,.08,'Piedra ocre')
        arco(g,0.,4.72,.46,.74,'Sombra',-q,10,'Piedra ocre',.07)
        h = g.child(0.,-q-.03,5.18)
        torno(h,[(-.2,.17),(-.16,.155),(.0,.115),(.12,.1),(.18,.04)],'Bronce',10)
        h.box(0.,.0,.2,.5,.05,.05,'Madera')
        h.tube((0.,0.,-.26),(0.,0.,-.1),.02,'Hierro',n=4)
        g.box(0.,-q-.03,4.7,.6,.07,.04,'Piedra ocre')
    for i in (-1,1):
        for j in (-1,1):
            pinaculo(f,c+i*(w*.5-.04),c+j*(w*.5-.04),6.2,.52)
    for lado in range(4):
        g = f.child(c,c,6.2,90.*lado)
        for i in range(7):
            torno(g,[(0.,.03),(.05,.018),(.1,.034),(.16,.018),(.2,.03)],'Cal',5,tapa=False,x=(i-3)*.18,d=-(w*.5-.05))
        g.box(0.,-(w*.5-.05),.225,w-.34,.075,.05,'Piedra ocre')
    r = .56
    torno(f,[(6.2,r+.05),(6.34,r+.05),(6.35,r)],'Piedra ocre',8,tapa=False,x=c,d=c)
    torno(f,[(6.33,r),(7.,r)],'Cal',8,tapa=False,x=c,d=c)
    torno(f,[(6.96,r+.01),(7.,r+.08),(7.06,r+.12),(7.09,r+.12)],'Piedra ocre',8,x=c,d=c)
    for i in range(8):
        g = f.child(c,c,0.,45.*i)
        arco(g,0.,6.45,.2,.27,'Sombra',-r*cos(pi/8),6,'Piedra ocre',.035)
    torno(f,[(7.09,r+.13),(7.3,.44),(7.55,.24),(7.78,.075),(7.84,.05)],tejas[1],8,x=c,d=c)
    for i in range(8):
        a, line = pi/8+pi*i/4, ((7.1,r+.13),(7.3,.44),(7.55,.24),(7.78,.075))
        for (z0,r0),(z1,r1) in zip(line,line[1:]):
            f.tube((c+r0*cos(a),c+r0*sin(a),z0),(c+r1*cos(a),c+r1*sin(a),z1),.022,'Azulejo',n=4)
    f.lump(c,c,7.89,.07,.07,.075,'Bronce',n=8,bands=4)
    f.tube((c,c,7.94),(c,c,8.3),.014,'Hierro',n=4)
    f.box(c,c,8.17,.17,.018,.022,'Hierro')


def puerta_del_sol(f, x):
    """The ochre portal of carved stone: a deep door between paired columns, a niche above and curling Rococo gables."""
    m = 'Piedra ocre'
    f.box(x,-.05,.6,1.42,.16,1.5,m)
    f.box(x,-.1,-.2,1.6,.4,.36,'Sillar')
    f.box(x,-.2,-.28,1.8,.6,.3,'Sillar')
    arco(f,x,.0,.52,.62,'Puerta',-.13,10,'Albero',.09)
    for i in range(3):
        panel(f,x+(i-1)*.165,-.15,.42,.012,.8,'Sombra')
    for s in (-1,1):
        for e in (.44,.62):
            f.box(x+s*e,-.19,.09,.13,.14,.24,m)
            torno(f,[(.21,.055),(.24,.042),(1.1,.036),(1.14,.055)],m,7,x=x+s*e,d=-.19)
            f.box(x+s*e,-.19,1.17,.12,.13,.06,m)
        f.box(x+s*.53,-.17,1.27,.36,.2,.14,m)
    f.box(x,-.14,1.27,1.4,.14,.12,m)
    f.box(x,-.17,1.365,1.56,.26,.05,m)
    # The upper storey with its niche, volutes and a broken curved gable.
    f.box(x,-.05,1.78,.74,.16,.8,m)
    arco(f,x,1.5,.26,.3,'Albero',-.13,8,'Sillar',.05)
    torno(f,[(1.5,.07),(1.66,.05),(1.76,.06),(1.8,.03)],'Mármol',6,x=x,d=-.19)
    f.lump(x,-.19,1.84,.03,.03,.035,'Mármol',n=6,bands=2)
    for s in (-1,1):
        torno(f,[(1.42,.04),(2.02,.032)],m,6,x=x+s*.3,d=-.17)
        line = [(.4,2.08),(.52,1.9),(.55,1.68),(.68,1.5),(.72,1.4)]
        for (a,z0),(b,z1) in zip(line,line[1:]):
            q = [(x+s*.37,-.09,z0),(x+s*a,-.09,z0),(x+s*b,-.09,z1),(x+s*.37,-.09,z1)]
            f.face(q[::-s],m)
            f.tube((x+s*a,-.1,z0),(x+s*b,-.1,z1),.032,m,n=5)
        f.line([(x+s*.46,-.13,2.14),(x+s*.36,-.13,2.28),(x+s*.2,-.13,2.36),(x+s*.13,-.13,2.3)],.04,m,n=5)
        pinaculo(f,x+s*.68,-.16,1.39,.36)
    f.box(x,-.12,2.13,.92,.24,.06,m)
    f.face([(x+.42*cos(pi*i/10),-.06,2.14+.34*sin(pi*i/10)) for i in range(10,-1,-1)][::-1],m)
    pinaculo(f,x,-.12,2.3,.44)


def iglesia(rng):
    """Our Lady of the Encarnación: nave between two aisles, the higher chancel at the east end, the tower at the west end."""
    x, d, giro_ = torre_en
    z0 = suelo(x+3.4,d+.2)
    f = Frame('Encarnación',x,d,z0,giro_)
    w, l, m, blanca = 1.76, 7.3, 'Piedra ocre', 'Cal'
    campanario(f.child(name='Encarnación • torre'),w)
    a, b = w, w+l                                   # the nave from west to east
    y1, y2, ancho = 1.32, 3.72, 5.04
    # The aisles with their lean-to roofs.
    prisma(f,[(a-.1,.02),(b,.02),(b,ancho),(a-.1,ancho)],-.9,2.04,blanca)
    f.box((a+b)*.5,.0,.02,l,.07,.5,m)
    f.box((a+b)*.5,-.02,2.03,l,.12,.09,m)
    for s,u,v in ((1,-.1,y1),(-1,ancho+.1,y2)):
        q = [(a,u,2.05),(b+.05,u,2.05),(b+.05,v,2.52),(a,v,2.52)]
        f.face(q[::s],tejas[0])
        f.face([(b,min(u,v)+.1*(s > 0),2.0),(b,max(u,v)-.1*(s < 0),2.0),(b,v,2.5)],blanca)
    f.face([(a,-.1,2.01),(b+.05,-.1,2.01),(b+.05,-.1,2.05),(a,-.1,2.05)],'Barro')
    # The nave.
    prisma(f,[(a-.1,y1),(b,y1),(b,y2),(a-.1,y2)],2.,3.3,blanca)
    f.box((a+b)*.5,y1-.02,3.27,l,.1,.08,m)
    dos_aguas(f,l+.1,y2-y1,3.3,.44,tejas[1],blanca,.09,x=(a+b)*.5-.05,d=y1)
    puerta_del_sol(f,a+.94)
    for i,u in enumerate((3.72,4.86,6.0)):
        f.box(u,-.1,.6,.2,.24,2.1,blanca)
        f.shape([(u-.13,-.24,1.63),(u+.13,-.24,1.63),(u+.13,.0,1.9),(u-.13,.0,1.9),(u-.13,-.24,1.58),(u+.13,-.24,1.58)],[(0,1,2,3),(4,5,1,0)],tejas[0])
        f.box(u,-.12,.0,.27,.3,.5,m)
    for u in (4.29,5.43,6.52):
        arco(f,u,1.02,.2,.34,vidrio(rng,True),0.,8,m,.055)
    for u in (3.2,4.45,5.7,6.6):
        arco(f,u,2.74,.2,.2,vidrio(rng,True),y1,8,m,.045)
    # The chancel stands higher, with a four-sided roof, and a chapel in front of it.
    e0, e1 = b-1.95, b+.2
    prisma(f,[(e0,y1-.24),(e1,y1-.24),(e1,y2+.24),(e0,y2+.24)],-.9,3.82,blanca)
    g = f.child((e0+e1)*.5,y1-.24)
    g.box(0.,-.02,3.78,e1-e0+.02,.1,.1,m)
    g.child((e1-e0)*.5,(y2-y1+.48)*.5,0.,90.).box(0.,-.02,3.784,y2-y1+.5,.1,.1,m)
    cima = cuatro_aguas(g,e1-e0,y2-y1+.48,3.83,.46,tejas[1],.1)
    g.lump(0.,(y2-y1+.48)*.5,cima+.08,.07,.07,.08,m,n=7,bands=3)
    g.tube((0.,(y2-y1+.48)*.5,cima+.12),(0.,(y2-y1+.48)*.5,cima+.42),.012,'Hierro',n=4)
    g.box(0.,(y2-y1+.48)*.5,cima+.33,.13,.014,.016,'Hierro')
    arco(g,0.,2.86,.26,.3,vidrio(rng,True),0.,8,m,.055)
    h = f.child((e0+e1)*.5+.04,-.42)
    prisma(h,rect(e1-e0-.1,1.5),-.9,2.34,blanca)
    h.box(0.,-.02,2.3,e1-e0-.08,.1,.09,m)
    h.box(0.,-.02,.02,e1-e0-.08,.08,.5,m)
    cuatro_aguas(h,e1-e0-.1,1.5,2.35,.4,tejas[2],.08)
    for u in (-.45,.45):
        arco(h,u,1.12,.22,.4,vidrio(rng,True),0.,8,m,.055)
    k = f.child(e1,(y1+y2)*.5,0.,90.)
    arco(k,0.,2.2,.3,.46,vidrio(rng,True),0.,8,m,.06)
    palmera(Frame('Plaza de la Iglesia • troncos',x+6.9,d-3.,suelo(x+6.9,d-3.)),3.3,rng)
    palmera(Frame('Plaza de la Iglesia • troncos',x+3.7,d-2.45,suelo(x+3.7,d-2.45)),2.7,rng)


def murallas(rng):
    """What is left of the Moorish castle beside the church: brown walls of rubble on ashlar, with square towers."""
    f = Frame('Murallas')
    puntos = ((10.9,14.9),(13.1,14.5),(15.6,15.2),(17.8,16.8))
    def almena(g, x, d, z, w=.2, t=.18):
        g.box(x,d,z+.11,w,t,.22,'Tapial')
        g.shape([(x-w*.5,d-t*.5,z+.22),(x+w*.5,d-t*.5,z+.22),(x+w*.5,d+t*.5,z+.22),(x-w*.5,d+t*.5,z+.22),(x,d,z+.31)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Tapial')
    for (x0,d0),(x1,d1) in zip(puntos,puntos[1:]):
        n = hypot(x1-x0,d1-d0)
        g = f.child((x0+x1)*.5,(d0+d1)*.5,suelo((x0+x1)*.5,(d0+d1)*.5),degrees(atan2(d1-d0,x1-x0)))
        g.box(0.,.0,.7,n,.34,2.9,'Tapial')
        g.box(0.,-.02,.05,n,.36,.9,'Sillar')
        k = round(n/.42)
        for i in range(k):
            if rng.random() < .72:
                almena(g,n*((i+.5)/k-.5),-.06,2.15)
        for i in range(5):
            panel(g,n*rng.uniform(-.42,.42),-.176,rng.uniform(.9,1.8),.06,.06,'Sombra')
    for i,((x,d),w,h) in enumerate(zip(puntos,(1.25,1.4,1.2,1.3),(3.1,3.5,2.8,3.))):
        g = f.child(x,d-.12,suelo(x,d),(-9.,-2.,18.,30.)[i])
        g.box(0.,0.,h*.5-.35,w,1.15,h+.7,'Tapial')
        g.box(0.,0.,.1,w+.05,1.2,1.,'Sillar')
        g.box(0.,0.,h-.02,w+.06,1.21,.07,'Sillar')
        for j in range(4):
            for s in (-1,1):
                if rng.random() < .85:
                    almena(g,w*((j+.5)/4-.5),s*.47,h)
        for s in (-1,1):
            if rng.random() < .85:
                almena(g,s*(w*.5-.1),.0,h,.18,.2)
        arco(g,.0,1.5,.12,.26,'Sombra',-.575,6,'Sillar',.04)
        for j in range(4):
            panel(g,w*(-.36+.24*j),-.58,2.2,.05,.05,'Sombra')
    for x,d,a,b in ((12.,12.75,12.4,15.),(16.1,13.2,16.,16.)):
        f.light('Murallas',(x,d,suelo(x,d)+.35),26.,.25,'ffc27c',(a,b,suelo(a,b)+1.9))
    g = Frame('Murallas • troncos')
    for x,d,h in ((11.7,16.4,2.7),(13.4,16.9,3.1),(14.5,16.6,2.6),(16.3,18.1,2.9)):
        cipres(g.child(x,d,suelo(x,d)),h,rng)
    for x,d,h in ((12.6,18.,3.3),(15.6,18.2,3.4)):
        pino(g.child(x,d,suelo(x,d),rng.uniform(0.,360.)),h,rng,7)


# --- The orange tree square ------------------------------------------------------------------------------

plaza = -2.55, 15.5, 4.2, 4.2           # middle, width and depth


def bandera(name, x, d, z, w, rot=0.):
    """The flag of Spain. The yellow band is as wide as the two red ones."""
    tricolour(name,x,d,z,w,('c8322c','f2bf33','f2bf33','c8322c'),rot)


def plaza_de_los_naranjos(rng):
    """Orange trees round a fountain, café tables under pale sunshades and the town hall of 1568 at the far side."""
    x0, d0, w, l = plaza
    f = Frame('Plaza de los Naranjos')
    def en(u, v):
        return x0+u, d0+v, suelo(x0+u,d0+v)
    g = f.child(*en(0.,-.1))
    torno(g,[(-.2,.62),(.2,.62),(.22,.55)],'Piedra ocre',8,tapa=False)
    torno(g,[(.22,.55),(.12,.52)],'Turquesa',8)
    torno(g,[(.1,.1),(.5,.07),(.52,.3),(.58,.32),(.6,.06),(.86,.05),(.92,.09),(.98,.02)],'Mármol',8)
    k = f.child(name='Plaza • troncos')
    for u,v,h in ((-1.6,-1.5,1.),(-.75,-1.62,.94),(.75,-1.6,1.02),(1.6,-1.45,.95),(-1.75,-.35,1.04),(1.72,-.3,1.),(-1.6,.9,.98),(1.65,.95,1.05),(-.7,1.15,1.),(.8,1.2,.96)):
        naranjo(k.child(*en(u,v)),1.12*h,rng)
    t = f.child(name='Plaza • terrazas')
    for u,v in ((-1.15,-1.05),(1.2,-1.),(-1.1,.35),(1.12,.42),(.05,-1.25)):
        q = t.child(*en(u,v),rng.uniform(0.,90.))
        sombrilla(q,.4,'Lona cruda','Lona',.62)
        mesa(q,rng,2)
    # The town hall: white, with ochre stone round doors and windows and a long balcony.
    h = Frame('Ayuntamiento',x0,d0+l*.5+.75,suelo(x0,d0+l*.5+.75),-3.)
    prisma(h,rect(4.1,1.9),-.8,1.86,'Cal')
    h.box(0.,-.02,1.82,4.12,.12,.09,'Piedra ocre')
    cuatro_aguas(h,4.1,1.9,1.87,.4,tejas[1],.1)
    for i in range(5):
        u = .8*(i-2)
        arco(h,u,.02,.3 if i != 2 else .42,.42,'Sombra' if i%2 else 'Puerta',0.,8,'Piedra ocre',.06)
        ventana(h,u,1.06,.24,.46,rng,marco='Piedra ocre',calido=True)
        panel(h,u,-.012,1.64,.4,.05,'Piedra ocre')
    balcon(h,0.,1.02,3.1,rng,hondo=.24)
    for s in (-1,1):
        h.tube((s*.4,-.2,1.12),(s*.5,-.52,1.75),.011,'Blanco',n=4)
    for s in (-1,1):
        p = h.p(s*.5,-.52,1.75)
        bandera('Ayuntamiento • bandera %d'%s,p.x*C-p.y*S,p.x*S+p.y*C,p.z,.36,radians(-60. if s < 0 else -40.))
    for u,v in ((-1.95,1.3),(1.9,-1.9)):
        farola(f.child(*en(u,v)),1.05,1,True,8.)
    gente(f.child(name='Vecinos'),[(*en(u,v),n) for u,v,n in ((-.4,.6,2),(.55,-.6,2),(-1.2,-1.75,2),(1.,1.6,3),(0.,1.55,2),(-1.7,.3,1),(.4,.9,1))],rng)


# --- The old town ----------------------------------------------------------------------------------------------------

def libre_de_casas(a, b, d0, d1):
    """Whether a house from x = a to b and from d0 to d1 keeps clear of squares, gardens, the lane, the church and the castle."""
    for x0,x1,y0,y1 in ((escalera[0]-.04,escalera[1]+.04,0.,14.), (alameda[0]-.25,alameda[1]+.2,5.,alameda[3]+.15), (-6.15,-.25,13.05,20.4), (-2.95,3.9,11.,16.),
                        (-.3,9.5,12.85,21.2), (5.2,6.,11.,14.), (9.9,18.6,13.1,17.9)):
        if a < x1 and b > x0 and d0 < y1 and d1 > y0:
            return False
    return True


def casco_antiguo(rng):
    """Rows of narrow white houses under tiled roofs that climb towards the church, with palms, cypresses and bougainvillea between them."""
    filas = ((6.55,1.85),(8.95,1.8),(11.25,1.65),(13.75,1.85),(16.2,1.85),(18.6,1.85),(21.1,1.9))
    huecos = []
    for i,(d,l) in enumerate(filas):
        ancho = 23.6 if d < 12. else 27.6
        x = -ancho+rng.uniform(0.,.8)
        while x < ancho:
            w = rng.uniform(1.2,1.95)
            a, b = x, x+w
            if not libre_de_casas(a,b,d-.1,d+l+.1):
                for w in (w*.85,w*.7,1.05,.9):                                   # a narrower one may still fit
                    b = a+w
                    if libre_de_casas(a,b,d-.1,d+l+.1):
                        break
                else:
                    x += .16
                    continue
            c, q = (a+b)*.5, d+rng.uniform(-.16,.12)
            z = suelo(c,q+.4*l)
            lejos = abs(c) > 14.
            bajo = -3. < c < 9.9 and d > 8. or -.5 < c < 1. and d > 6.
            pisos = 1 if bajo and rng.random() < .72 else rng.choice((2,2,2,3)) if d > 11. or lejos else 2
            techo = rng.choice(('teja','teja','teja','teja','cuatro','plano','plano')) if pisos > 1 else rng.choice(('teja','teja','plano'))
            turn = rng.uniform(-3.5,3.5) if w > 1.1 else 0.
            f = Frame('Casco antiguo %d'%(2*i+(c > 0.)),c,q,z,turn)
            ver = visible_desde(c,q)-z
            h = casa(f,w-.02,l,pisos,rng,techo=techo,ver=ver,vida=not lejos)
            tapan.append((a,b,q+.5*l,z+h))
            if ver < h-.5 and rng.random() < .3:
                s, base = rng.choice((-1,1)), max(ver,.35)
                buganvilla(f,[(s*(w*.5-.12)+rng.uniform(-.05,.05),-.06,z_) for z_ in np.arange(base,h-.12,.15).tolist()]+[(s*(w*.5-.12-.16*k),-.07,h-.16) for k in range(1,4)],.13,rng)
            x = b+rng.choice((.0,.0,.0,.03,.03,.62))
            if x-b > .5:
                huecos.append((b+.31,q+.4*l))
    t = Frame('Casco antiguo • troncos')
    for x,d in huecos:
        z, k = suelo(x,d), rng.random()
        if k < .34:
            cipres(t.child(x,d,z),rng.uniform(2.1,2.9),rng)
        elif k < .62:
            palmera(t.child(x,d,z,rng.uniform(0.,360.)),rng.uniform(2.3,3.1),rng,abs(x) < 12.)
        elif k < .85:
            arbol(t.child(x,d,z),'Garden trunks • patios','Ficus',rng.uniform(1.6,2.1),.5,rng,5,.8)


def callejon(rng):
    """The stepped lane between white walls, with pots on both sides, up to the square in front of the church."""
    x0, x1, d0, d1 = escalera
    mid, w, n = (x0+x1)*.5, x1-x0, 27
    f = Frame('Callejón')
    for i in range(n):
        a, b = d0+(d1-d0)*i/n, d0+(d1-d0)*(i+1)/n
        z = suelo(mid,b)+.02
        f.box(mid,(a+b)*.5,z-.2,w,b-a,.4,'Losa')
        f.box(mid,a+.014,z+.004,w-.02,.036,.012,'Cal')
        if i%2 and i > 2:
            for s in (-1,1):
                x = mid+s*(w*.5-.13)
                f.tube((x,(a+b)*.5,z),(x,(a+b)*.5,z+.11),.05,'Añil' if (i+s)%4 else 'Barro',.068,n=7)
                g = f.child(name='Terrace flowers • callejón')
                g.lump(x,(a+b)*.5,z+.17,.1,.1,.075,'Naranjo 3',rng,n=6,bands=2)
                g.lump(x+.01,(a+b)*.5-.03,z+.21,.075,.07,.05,rng.choice(('Flor 0','Flor 1','Flor 0','Flor 3','Buganvilla 3')),rng,n=6,bands=2)
    # An arch with a lantern halfway up.
    z = suelo(mid,8.6)
    for s in (-1,1):
        f.box(mid+s*(w*.5-.06),8.64,z+.5,.14,.24,1.3,'Cal')
    ring = [(mid-(w*.5-.12)*cos(pi*i/10),z+1.02+.3*sin(pi*i/10)) for i in range(11)]
    for (a,u),(b,v) in zip(ring,ring[1:]):
        f.face([(a,8.512,u),(b,8.512,v),(b,8.512,z+1.52),(a,8.512,z+1.52)],'Cal')
    f.box(mid,8.62,z+1.56,w+.02,.34,.08,tejas[0])
    f.lump(mid,8.46,z+1.16,.05,.05,.07,'Bombilla',n=6)
    f.light('Farol',(mid,8.36,z+1.1),3.2,.08,'ffc27c')
    f.light('Farol',(mid,11.2,suelo(mid,11.2)+.9),3.2,.08,'ffc27c')
    f.light('Farol',(mid,5.6,.8),3.,.08,'ffc27c')
    buganvilla(f,[(x0+.1,8.42,z+1.5),(x0+.3,8.42,z+1.62),(x0+.52,8.42,z+1.66),(x0+.06,8.42,z+1.3)],.16,rng)
    gente(f.child(name='Vecinos'),[(mid+s,d,suelo(mid,d+.15)+.02,n) for s,d,n in ((-.1,5.3,2),(.15,7.1,2),(-.15,9.6,1),(.1,11.4,2))],rng)


def plaza_iglesia(rng):
    """The square before the portal: orange trees, benches, people after mass."""
    f = Frame('Plaza de la Iglesia')
    t = f.child(name='Plaza de la Iglesia • troncos')
    x0, d0, _ = torre_en
    for x,d,h in ((x0+.3,d0-1.5,1.1),(x0+1.5,d0-2.,1.05),(x0+5.45,d0-2.9,1.12),(x0+.1,d0-3.1,1.)):
        naranjo(t.child(x,d,suelo(x,d)),h,rng)
    for x,d,a in ((x0+.9,d0-1.45,-10.),(x0+4.9,d0-2.7,-12.)):
        banco(f.child(x,d,suelo(x,d),a),.6)
    for x,d in ((x0+1.95,d0-1.15),(x0+4.6,d0-1.85)):
        farola(f.child(x,d,suelo(x,d)),1.1,1,False)
    gente(f.child(name='Vecinos'),[(x,d,suelo(x,d),n) for x,d,n in ((x0+2.7,d0-1.6,3),(x0+3.6,d0-2.1,2),(x0+2.2,d0-2.6,2),(x0+1.,d0-2.7,2),(x0+4.2,d0-3.,3),(x0+3.1,d0-3.3,1))],rng)
    # Floodlights for the tower, the portal and the long wall.
    for x,d,z,to,watt in ((x0-.7,d0-2.2,1.6,(x0+.8,d0+.4,5.2),62.),(x0-1.7,d0-1.4,4.4,(x0+.7,d0+.3,7.3),44.),(x0+3.,d0-2.3,1.6,(x0+3.2,d0-.6,2.9),20.),(x0+7.2,d0-3.6,2.2,(x0+6.6,d0-.4,4.4),34.)):
        f.light('Iglesia',(x,d,suelo(x,d)+z-1.2),watt,.3,'ffcf92',to)
    f.light('Iglesia',(x0+.86,d0+.6,suelo(x0,d0)+5.1),5.,.1,'ffc27c')
    f.light('Iglesia',(x0+2.7,d0-.5,suelo(x0,d0)+3.1),20.,.2,'ffcf92',(x0+1.2,d0+.5,suelo(x0,d0)+6.2))
    for x,d in ((-7.2,13.2),(-9.6,15.7),(-12.6,13.2),(7.4,8.5),(12.6,10.9),(9.2,10.9),(15.5,18.2),(2.4,8.6)):
        f.light('Callejas',(x,d,suelo(x,d)+1.2),5.5,.1,'ffc27c')
    # A little chapel with a bell gable at the corner of the orange tree square.
    g = Frame('Ermita',-5.55,13.3,suelo(-5.55,13.3),4.)
    prisma(g,rect(1.05,1.9),-.6,1.05,'Cal')
    g.shape([(-.525,-.01,1.05),(.525,-.01,1.05),(.2,-.01,1.42),(.2,-.01,1.75),(-.2,-.01,1.75),(-.2,-.01,1.42),(-.525,.1,1.05),(.525,.1,1.05),(.2,.1,1.42),(.2,.1,1.75),(-.2,.1,1.75),(-.2,.1,1.42)],
            [(0,1,2,3,4,5),(11,10,9,8,7,6),(1,7,8,2),(2,8,9,3),(3,9,10,4),(4,10,11,5),(5,11,6,0)],'Cal')
    arco(g,0.,1.45,.17,.12,'Sombra',-.01,6,'Piedra ocre',.03)
    g.lump(0.,-.03,1.52,.05,.04,.06,'Bronce',n=6)
    g.shape([(-.26,-.04,1.75),(.26,-.04,1.75),(.26,.13,1.75),(-.26,.13,1.75),(0.,-.04,1.92),(0.,.13,1.92)],[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5)],tejas[0])
    arco(g,0.,.02,.32,.42,'Puerta',0.,8,'Piedra ocre',.07)
    dos_aguas(g.child(.525,.95+.06,0.,90.),1.78,1.05,1.05,.62,tejas[2],'Cal',.05)


# --- On the water --------------------------------------------------------------------------------------------------------

def mar_vivo(rng):
    """The boats between the beach and the viewer."""
    for kind,x,d,rumbo,l,_ in flota:
        {'yate': yate, 'queche': queche, 'jabega': jabega, 'lancha': lanchero, 'barco': pesquero, 'carmen': carmen}[kind](x,d,rumbo,l,rng)
    f = Frame('Tablas')
    for x,d,a in ((2.3,-20.6,12.),(3.9,-18.2,-160.),(5.7,-20.1,20.),(7.1,-17.4,8.),(-9.4,-21.,30.)):
        tabla(f.child(x,d,mar,a),rng)
    f = Frame('Hidropedales')
    for x,d,a,tono in ((-2.7,-14.2,24.,'Amarillo'),(.35,-15.9,168.,'Rojo'),(11.4,-14.8,200.,'Turquesa')):
        hidropedal(f.child(x,d,mar+.03,a),rng,tono)
    patin(9.1,-15.4,-14.,2.1,rng)
    f = Frame('Kayaks')
    kayak(f.child(5.3,-43.8,mar,163.),2.1,'Naranja',rng)
    kayak(f.child(7.9,-41.3,mar,170.),2.,'Turquesa',rng)
    balandro(Frame('Balandros',-16.4,-28.,mar,24.),3.5,rng,'Blanco','Azul marino',-1,1)
    balandro(Frame('Balandros',17.2,-26.5,mar,168.),3.9,rng,'Blanco','Turquesa',1,1)
    balandro(Frame('Balandros',21.6,-39.,mar,12.),4.6,rng,'Casco azul','Lona',-1,1)
    f = Frame('Boyas')
    for i in range(23):
        x = -6.8+.98*i
        if x < 15.4:
            f.lump(x,orilla(x)-4.6+.12*sin(1.9*i),mar+.05,.085,.085,.08,'Amarillo',n=7)
    f = Frame('Nadadores')
    for _ in range(15):
        x = rng.uniform(-6.6,14.)
        g = f.child(x,orilla(x)-rng.uniform(2.3,4.1),mar,rng.uniform(0.,360.))
        piel = rng.choice(pieles)
        g.lump(0.,0.,.05,.045,.045,.06,rng.choice(('Pelo','Pelo','Pelo claro','Amarillo','Rojo')),n=6)
        g.lump(-.09,0.,.01,.1,.06,.03,piel,n=6,bands=2)
        g.line([(-.02,.06,.02),(.09,.1,.09),(.19,.07,.0)],.018,piel,n=4)
    f = Frame('Gaviotas')
    for x,d,z,w,a in ((3.4,-41.5,1.6,.85,-60.),(4.9,-42.6,2.3,.76,-40.),(-8.3,-37.5,1.1,.74,120.),(1.9,-46.5,1.2,.85,60.),(-5.8,-41.,1.7,.8,-110.),(9.3,-36.,4.3,.7,20.),(-14.6,-40.,2.,.8,-30.),(13.8,-43.,2.6,.8,70.)):
        gaviota(f.child(x,d,z,a),w)


def patin(x, d, rumbo, l, rng):
    """A beach catamaran under a striped sail, two people on the trampoline."""
    f = Frame('Patín',x,d,mar,rumbo)
    for s in (-1,1):
        casco(f.child(0.,s*.24*l),l,.1*l,((-.5,.7,.09),(-.2,1.,.09),(.2,.9,.095),(.4,.5,.11),(.5,.05,.13)),((1.,'Blanco'),),'Naranja',calado=.03)
    f.box(-.06*l,0.,.105*l,.4*l,.48*l,.012*l,'Negro')
    for u in (-.27,.15):
        f.tube((u*l,-.26*l,.11*l),(u*l,.26*l,.11*l),.012*l,'Inox',n=5)
    f.tube((.15*l,0.,.1*l),(.12*l,-.02*l,1.45*l),.012*l,'Inox',.008*l,n=5)
    vela(f,((.135*l,0.,.2*l),(-.42*l,-.13*l,.23*l),(.0*l,-.03*l,1.4*l),(.12*l,-.02*l,1.41*l)),(0.,-.06*l,0.),('Naranja','Amarillo'),10,5)
    vela(f,((.46*l,0.,.17*l),(.16*l,-.09*l,.2*l),(.14*l,-.015*l,1.05*l),(.145*l,-.015*l,1.04*l)),(0.,-.05*l,0.),'Blanco',7,4)
    g = f.child(name='Patín • gente')
    for u,a in ((-.16,180.),(.02,180.)):
        sentado(g.child(u*l,.16*l,.11*l,a+0.),rng,.38,.03,rng.choice(trajes))


def kayak(f, l, tono, rng, k=.5):
    """A sea kayak for two, both with their paddles on the same side."""
    casco(f,l,.17*l,((-.5,.03,.1),(-.4,.42,.082),(-.2,.92,.072),(.0,1.,.07),(.2,.9,.074),(.38,.46,.086),(.51,.02,.108)),((.45,tono),(1.,'Blanco')),tono,calado=.02)
    g = f.child(name='Kayaks • gente')
    for u in (-.17,.13):
        torno(f,[(.071*l,.062*l),(.08*l,.066*l),(.082*l,.05*l)],'Negro',9,x=u*l)
        q = g.child(u*l,0.,.05*l,90.)
        ropa, piel = rng.choice(('Rojo','Amarillo','Turquesa')), rng.choice(pieles)
        q.tube((0.,.03*k,0.),(0.,.05*k,.36*k),.1*k,ropa,.12*k,n=6)
        cabeza(q,rng,0.,.04*k,.46*k,k,piel)
        a, b = (-.46*k,-.2*k,.02*k), (.5*k,-.3*k,.52*k)
        f_ = f.child(u*l,0.,.05*l,90.)
        f_.tube(a,b,.0085,'Lona',n=4)
        for s,t in ((-1,.33),(1,.64)):
            q.tube((s*.115*k,.04*k,.32*k),tuple(p+(r-p)*t for p,r in zip(a,b)),.028*k,piel,n=3)
        for (x,d,z),s in ((a,-1),(b,1)):
            f_.face([(x,d-.035,z-.035),(x+s*.19,d-.035,z+s*.06),(x+s*.19,d+.035,z+.04+s*.065),(x,d+.035,z+.035)],'Lona')


def lanchero(x, d, rumbo, l, rng):
    """A motor boat that tows a yellow banana with four riders."""
    f = Frame('Lancha',x,d,mar,rumbo)
    casco(f,l,.36*l,((-.5,.9,.17),(-.2,1.,.17),(.1,.95,.18),(.3,.7,.2),(.43,.36,.225),(.51,.03,.25)),((.5,'Blanco'),(.7,'Rojo'),(1.,'Blanco')),'Gris claro',calado=.06)
    f.box(.02*l,0.,.24*l,.12*l,.18*l,.12*l,'Blanco')
    f.face([(.08*l,-.1*l,.28*l),(.08*l,.1*l,.28*l),(.0*l,.09*l,.42*l),(.0*l,-.09*l,.42*l)],'Cristal')
    f.box(-.54*l,0.,.2*l,.1*l,.13*l,.2*l,'Negro')
    g = f.child(name='Lancha • gente')
    persona(g.child(-.1*l,0.,.18*l,-90.),rng,.38)
    sentado(g.child(-.33*l,.06*l,.18*l,90.),rng,.38,.08)
    p = f.child(-2.45,.12,0.)
    f.tube((-.5*l,0.,.2*l),(-1.72,.12,.12),.006,'Lona',n=3)
    p.tube((-.72,0.,.07),(.62,0.,.07),.09,'Amarillo',n=8)
    p.tube((.62,0.,.07),(.84,0.,.2),.09,'Amarillo',.03,n=8)
    for s in (-1,1):
        p.tube((-.6,s*.2,.04),(.5,s*.2,.04),.05,'Azul',n=6)
    for i in range(4):
        q = f.child(-2.45-.52+.32*i,.12,.0,90.,name='Lancha • gente')
        sentado(q,rng,.37,.15,'Naranja',.5)


def pesquero(x, d, rumbo, l, rng):
    """A small fishing boat of wood that comes home with gulls round her."""
    f = Frame('Pesquero',x,d,mar,rumbo)
    piel = casco(f,l,.36*l,((-.5,.62,.17),(-.4,.84,.155),(-.2,1.,.145),(.05,1.,.15),(.24,.86,.17),(.38,.56,.205),(.47,.22,.24),(.52,.03,.27)),((.14,'Patente'),(.62,'Azul'),(.78,'Blanco'),(1.,'Rojo')),'Teca',regala='Blanco')
    caseta(f,[(-.34*l,.085*l),(-.08*l,.085*l)],.15*l,[(-.33*l,.08*l),(-.1*l,.08*l)],.36*l,'Blanco')
    f.box(-.215*l,0.,.372*l,.3*l,.2*l,.018*l,'Azul')
    for s in (-1,1):
        for u in (-.27,-.16):
            panel(f.child(u*l,s*.084*l,0.,90.+90.*s),0.,-.004,.29*l,.07*l,.07*l,'Vidrio 3')
    k = f.child(-.088*l,0.,0.,90.)
    for i in (-1,1):
        panel(k,i*.04*l,-.004,.295*l,.06*l,.07*l,'Vidrio 5')
    f.tube((.06*l,0.,.15*l),(.05*l,0.,.8*l),.014*l,'Madera',.009*l,n=5)
    f.tube((.05*l,0.,.3*l),(-.3*l,0.,.62*l),.009*l,'Madera',n=4)
    for u in (.5,-.34):
        f.tube((.05*l,0.,.78*l),(u*l,0.,.27*l if u > 0 else .38*l),.003*l,'Zinc',n=3)
    f.lump(-.42*l,0.,.21*l,.06*l,.1*l,.06*l,'Verde botella',rng,n=8,bands=4)
    for i in range(5):
        f.box((.12+.055*i)*l,(-.07,.05,-.03,.07,.0)[i]*l,.185*l+.01*i,.05*l,.08*l,.035*l,('Lona','Celeste','Naranja','Celeste','Lona')[i])
    for i in range(4):
        for s in (-1,1):
            u = -.3+.18*i
            p = piel(u,.72,s,.02)
            f.lump(*p,.022*l,.014*l,.022*l,'Goma',n=7)
    g = f.child(name='Pesquero • gente')
    persona(g.child(.02*l,-.08*l,.15*l,-30.),rng,.4)
    persona(g.child(.3*l,.02*l,.18*l,60.),rng,.4)
    f.light('Pesquero',(.03*l,-.0,.42*l),4.,.1,'ffd9a0')


group('01  •  Sierra Blanca')
horizonte(Random(1215))
ciudad.fill(('quarter','quarter','estate','villas','villas'),walls=('f7f1e4','f1e6d2','f5e7cd','ebd9bf','f4efe6'),roofs=('c57c55','b86f4c','d08e69','cbb79c'),trees=('4b6b3b','39583a','5f7c45','7d9150'),
            roof=('hip','flat','gable','flat'),floors=(2,3,3,4),rise=.2,lit=.3,lamps=6,cypress=.16,pines=.34,paving='c0b098',lawn='7d9156',slabs=(4,5,6),drape=True)
ciudad.stats()
group('02  •  Mediterráneo')
mediterraneo()
playa()
group('03  •  Marbella')
terreno()
primera_linea(Random(21))
casco_antiguo(Random(1485))
iglesia(Random(1618))
plaza_iglesia(Random(33))
plaza_de_los_naranjos(Random(1568))
murallas(Random(10))
callejon(Random(4))
jardines(Random(15))
esculturas(Random(6))
promenade(Random(7))
faro(Random(1974))
puerto(Random(8))
group('04  •  Playa')
vida_de_playa(Random(9))
mar_vivo(Random(12))
finish()
