"""Amadora. The Águas Livres aqueduct strides across the valley at Damaia, looking west-north-west (bearing 292 degrees).

The evening sun stands on the left. The railway to Sintra passes under the tallest arch and runs on to the next station.
Nineteen arches, the highest 18 m tall. Which way they face, the tone of the stone and the railway below them are assumptions.
Pena and the Moorish castle stand 2 degrees right of their true place, behind a range drawn narrower than it is. Moved into the
picture: the palace of Queluz (from 276 to 286 degrees), the windmill of Falagueira (317 to 302), the hill of Brandoa (358 to 317),
and the park with its round lake, which lies more than a kilometre away. Murals, allotments, court and floodlights are invented.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving, city_parts
from civic import lathe
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, material, mesh, moments, sunrise, sunset, surface

pitch, target = 13., 5.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
horizonte = .412


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Calcário','cdb998','9a8465',.92,.03), ('Cantaria','dccdb1','b39d7e',.86,.016), ('Cantaria clara','e8dcc4','c4b08f',.86,.014),
        ('Laje','bfb09a','94836b',.9,.02), ('Laje clara','cfc2ad','a59580',.9,.02), ('Reboco velho','dcc8a6','b39b78',.92,.02),
        ('Reboco branco','f1ebde','d8cdb9',.84,.012), ('Reboco creme','efdcb6','d2ba8f',.84,.012), ('Reboco ocre','e0b06a','bf8f4e',.84,.012),
        ('Reboco rosa','e3ab90','c4866a',.84,.012), ('Reboco azul','b9cfd6','93adb6',.84,.012), ('Reboco verde','c4cfae','9dab86',.84,.012),
        ('Reboco cinza','cfc9bd','aca495',.84,.012), ('Terraço','c0714f','975338',.84,.014), ('Tela','b9b2a6','968f83',.92,.016),
        ('Betão','c6c0b4','9f978b',.86,.014), ('Calçada','e4dccf','c5baa8',.86,.01), ('Basalto','55525a','3d3b43',.84,.01), ('Saibro','dfc69a','bf9f70',.94,.014),
        ('Asfalto','6d6b70','545156',.88,.012), ('Balastro','988c7d','6f6558',.95,.03), ('Travessa','8d8376','6b6257',.9,.02), ('Terra','8a6444','5d412c',.95,.02),
        ('Terra clara','a57c55','7a5839',.95,.02), ('Pedra seca','c2b192','8d7a5c',.92,.03),
        ('Casca','84715a','57483a',.92,.03), ('Casca clara','a8967c','7a6a55',.92,.03), ('Casca de pinheiro','9a6a4b','63402c',.92,.04),
        ('Madeira','a87a50','73502f',.72,.012), ('Tábuas','b8946a','8c6a47',.72,.012),
        ('Madeira velha','8f7c69','65564a',.9,.02), ('Fibrocimento','b7b3aa','8f8b83',.9,.014), ('Cana','cdb27a','a08650',.9,.014)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Branco','f7f3ea'), ('Vermelho','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marinho','28384f'), ('Verde','3f7f55'), ('Verde escuro','2c5a43'),
        ('Amarelo','f2c230'), ('Laranja','e67d30'), ('Rosa','dd8098'), ('Lilás','9c8cc4'), ('Cinza','b6b4ae'), ('Cinza escuro','5f6166'), ('Bege','d9c8a6'),
        ('Pele','d9a07a'), ('Pele escura','a56d49'), ('Pele negra','6b4530'), ('Cabelo','33261f'), ('Cabelo claro','a67f50'), ('Borracha','29292d'), ('Palha','e3c878'),
        ('Estore','d9d0bd'), ('Sombra','3a302a'), ('Preto','2b2b30'), ('Bico','e58a2c'), ('Pato','2f6a52')):
    surface(name,tone,.6)
tintas = dict(preta='241f2b', branca='f8f3e6', azul='1c78ad', clara='7cc7dc', noite='22305e', amarela='ffcb3d', laranja='f78b36', vermelha='dd3a35', magenta='dc4a86',
              roxa='5f3189', verde='3aa06a', menta='8fd3b4', pele='c98256', castanha='8c4c2a', rosa='f5a7ad', creme='f6e3bd')
for name,tone in tintas.items():                             # the colours of the murals
    surface('Tinta '+name,tone,.8)
city_paving(material('Calçada'),.2,.2,radians(24.))
city_bond(material('Pedra seca'),course=.13)
city_bond(material('Reboco velho'),course=.3)
city_pantiles('Telha','cd7a50','9a5233',rib=.12,course=.07)
city_pantiles('Telha velha','b96c4a','87482f',rib=.12,course=.07)
for name,tone,shade in (('Azulejo azul','a9c3d6','6f94b4'),('Azulejo verde','a5c0a4','6f9477'),('Azulejo mel','dcb272','b08345')):
    surface(name,tone,.34,texture=(shade,(9.,9.,9.),.004))
    city_paving(material(name),.14,.14,radians(-40.))
surface('Ferro','2f3438',.42,.4)
surface('Zinco','aeb3b4',.35,.5)
surface('Alumínio','d8dbda',.34,.3)
surface('Bronze','7c6a4d',.36,.5)
surface('Painel solar','2a3a5a',.2,.35)
surface('Candeeiro','ffd693',.32,glow=6.)
surface('Farolim','ff4030',.32,glow=3.)
surface('Espuma','f4fbff',.3,glow=.2)
horas = 'dawn','day','evening','dusk','night'


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


def alvenaria(name, size, junta='a89374'):
    """Rubble: stones of all shapes, each in a tone of its own, in pale mortar."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    flat, edge, cell, joint, tone, shade, mix = [add('ShaderNode'+k) for k in ('VectorMath','TexVoronoi','TexVoronoi','MapRange','MapRange','MixRGB','MixRGB')]
    flat.operation = 'MULTIPLY'
    flat.inputs[1].default_value = (1./size,1./size,1.5/size)
    link(add('ShaderNodeNewGeometry').outputs['Position'],flat.inputs[0])
    edge.feature = 'DISTANCE_TO_EDGE'
    for node in (edge,cell):
        node.inputs['Scale'].default_value = 1.
        link(flat.outputs[0],node.inputs['Vector'])
    for node,(a,b,c,d),out in ((joint,(.02,.09,0.,1.),edge.outputs['Distance']),(tone,(0.,1.,.78,1.12),cell.outputs['Color'])):
        for slot,value in zip(('From Min','From Max','To Min','To Max'),(a,b,c,d)):
            node.inputs[slot].default_value = value
        link(out,node.inputs[0])
    shade.blend_type, shade.inputs[0].default_value = 'MULTIPLY', 1.
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[1])
    link(tone.outputs[0],shade.inputs[2])
    mix.inputs[1].default_value = color(junta)
    link(joint.outputs[0],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


alvenaria('Calcário',.34)
vidros = []
for i,(tone,shade,tint,gain) in enumerate((('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6),
                                           ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))):
    vidros.append(f'Vidro {i}')
    surface(vidros[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidros[-1],tint,gain,(.4,.02,.27,.95,1.05))
surface('Comboio','ecece7',.34,.18,('d2d4d2',(1.6,1.6,1.6),.002))
surface('Comboio amarelo','f4b921',.36,.05,('dc9d10',(1.6,1.6,1.6),.002))
surface('Comboio vidro','2f363e',.16,.3)
luz('Comboio vidro','ffdca8',1.,(.3,.0,.07,.9,1.1))
luz('Espuma','eaf4ff',1.,(.2,.1,.16,.8,1.1))

for family,tones in (
        ('Plátano',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Jacarandá',('5b4a94','7162ae','8779c2','9e90d3','b4a7e1','c9beed','ded6f6')),
        ('Oliveira',('3c4b3a','4e5f49','62745a','788a6c','8fa081','a7b697','bfcbb0')),
        ('Pinheiro',('26402b','355433','456a3a','597f42','70944c','8ca957','a9bb68')),
        ('Laranjeira',('24452a','315932','42703b','578646','709c53','8db266','a9c67d')),
        ('Palmeira',('2d4a33','3d6238','54752f','708c3a','8aa647','a9ba58','c3cf78')),
        ('Horta',('2c4f2b','3c6732','50803a','699a45','86b153','a5c666','c4d984')),
        ('Couve',('3a5a4a','4d7059','64886b','7c9f7f','95b494','aec8aa','c8dac3'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','c23c86')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan ------------------------------------------------------------------------------------

def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def curva(points, step):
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
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= l
    return out+[(*fine[-1],out[-1][2])]


def ao_lado(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


eixo = .6,-2.,radians(-40.)                                 # the middle of the tallest arch, and how the arcade is turned


def aq(x, b):
    """A point x metres to the right along the arcade and b metres behind its near face."""
    return eixo[0]+x*cos(eixo[2])-b*sin(eixo[2]), eixo[1]+x*sin(eixo[2])+b*cos(eixo[2])


via = curva([(-7.2,-84.),(-7.9,-62.),(-8.2,-44.),(-6.9,-28.),(-3.8,-12.4),(.55,-2.),(5.7,6.6),(10.2,14.6),(13.4,24.6),(14.9,33.),(15.5,38.)],.3)
via_x, via_d, via_c = (np.array(v) for v in ([p[0] for p in via],[p[1] for p in via],[sin(p[2]) for p in via]))
estrada = curva([(-36.,3.),(-27.,-2.4),(-21.6,-5.6),(-17.2,-8.2),(-13.4,-7.5),(-11.,-3.7),(-9.2,.1),aq(-8.85,0.),aq(-8.85,3.6)],.4)       # it passes under the second arch on the left
rua = [(*aq(-3.6-.4*i,5.2),radians(140.)) for i in range(90)]                       # the street behind the arcade
rua_dir = [(*aq(4.6+.4*i,5.),radians(-40.)) for i in range(82)]                      # and beyond the railway
estr_x, estr_d = np.array([p[0] for p in estrada]), np.array([p[1]-2./max(.3,cos(p[2])) for p in estrada])      # the near edge of its pavement
lago = 3.8, -31., 5.
socalcos = (-3.4,-6.,.2),(-6.,-8.6,.66),(-8.6,-11.2,1.14),(-11.2,-13.8,1.64),(-13.8,-16.4,2.12),(-16.4,-19.,2.56)       # terraces: near and far edge from the railway, height

cidade = bd.City('Amadora',37,near=14.,far=104.,top=horizonte+.003,level=0.,turn=-.5,shrink=.36,cell=(8.6,7.),storey=.46,pitch=.36,
                 street=.5,haze=(.02,.46),start=12.)
fundo = np.linspace(-100.,120.,881)
alturas = np.array([cidade.base(d) for d in fundo])
montes = [(8.9,47.,4.2,2.8,5.),(23.,62.,9.,3.7,12.),(33.,68.,11.,3.6,15.)]             # hills: x, d, radius, height, depth. The mill, and Brandoa
planos = [(12.8,-42.,3.9,1.1,2.2),(-5.5,46.6,6.2,1.25,3.6)]     # level places: x, d, radius, height over the valley, width of the slope. The court, and the palace


def lado(x, d):
    """Metres to the right of the railway."""
    return (x-np.interp(d,via_d,via_x))*np.interp(d,via_d,via_c)


def relevo(X, D):
    """Height of the ground: a flat valley floor along the railway, and slopes on both sides."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    s = lado(X,D)
    largo = suave((np.hypot(X-lago[0],D-lago[1])-lago[2]-2.6)/4.5)              # level ground round the lake
    z = np.where(s < 0.,3.3*suave((-s-2.4)/21.),.34*suave((s-1.9)/1.6)+2.3*suave((s-14.)/14.)*largo)
    z = np.interp(D,fundo,alturas)+z*(1.-suave((D-17.)/38.))
    z = z+sum(h*np.exp(-((X-x)/r)**2-((D-d)/q)**2) for x,d,r,h,q in montes)
    for x,d,r,h,soft in planos:
        k = suave((np.hypot(X-x,D-d)-r)/soft)
        z = z*k+(float(np.interp(d,fundo,alturas))+h)*(1.-k)
    return z


def na_horta(X, D, m=0.):
    """Whether a point lies on the terraces of the allotments, m metres inside their edges."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    s = lado(X,D)
    return (s < socalcos[0][0]-m)&(s > socalcos[-1][1]+m)&(D < np.minimum(np.interp(X,estr_x,estr_d),-5.2-.839*(X-.6))-m)


def chão(x, d):
    if na_horta(x,d):
        s = float(lado(x,d))
        return next((z for a,b,z in socalcos if b <= s <= a),socalcos[-1][2])
    return float(relevo([x],[d])[0])


cidade.ground = lambda x,d: float(relevo([x],[d])[0])


def malha(name, X, D, Z, use, mat, fields):
    """A mesh over the marked cells of a grid, with fields for its material."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack([np.broadcast_to(q,X.shape).ravel()[used] for q in (X,D,Z)],1)
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',
            np.clip(np.broadcast_to(values,X.shape),0.,1.).astype(np.float32).ravel()[used])
    return ob


def cantos(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def no_quadro(X, D, spare=2.):
    """Whether a point of the ground can come into the picture."""
    return np.abs(X) < 21.12*(focus+D*cos(angle)+1.)/focus*1.24+spare


jacarandás = [(-1.6,-22.4,3.,1.5),(2.6,-20.6,3.2,1.6),(7.2,-21.2,3.4,1.7),(11.4,-24.4,3.1,1.55),(13.4,-31.4,3.2,1.6),(-3.1,-38.8,3.,1.5),(10.6,-40.2,3.2,1.6),
              (1.8,-43.8,3.2,1.6),(12.6,-15.4,2.9,1.4),(-3.2,-51.2,3.3,1.65),(7.4,-52.6,3.4,1.7),(19.6,-37.,3.1,1.5)]       # x, d, height, radius of the crown


def relva():
    """Grass with dry patches, and violet petals below the jacarandas."""
    tree = surface('Relva','84a04c',.94,texture=('5c7c38',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high,soft in (('Seco',1.7,'a7a556','cdb96c',2.2),('Pétalas',5.5,'9f8fd6','c5b8ec',.9)):
        share, noise, shade, mix, size, sum_, step = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath','Math','MapRange')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = (scale,)*3
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
        for e,at,tone in zip(shade.color_ramp.elements,(.34,.66),(low,high)):
            e.position, e.color = at, color(tone)
        link(noise.outputs['Fac'],shade.inputs[0])
        link(share.outputs['Fac'],sum_.inputs[0])
        link(noise.outputs['Fac'],sum_.inputs[1])
        for slot,value in zip(('From Min','From Max'),(.9-.18*soft,.9+.18*soft)):
            step.inputs[slot].default_value = value
        link(sum_.outputs[0],step.inputs[0])
        link(step.outputs[0],mix.inputs[0])
        link(out,mix.inputs[1])
        link(shade.outputs[0],mix.inputs[2])
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


def terreno():
    relva()
    X, D = np.meshgrid(np.linspace(-36.,36.,145),np.linspace(-78.,31.,219),indexing='ij')
    fim = (D < 17.)|((X < -9.)&((eixo[0]-X)*sin(eixo[2])+(D-eixo[1])*cos(eixo[2]) < 8.4))       # the city goes on from here
    aberto = (np.hypot(X-lago[0],D-lago[1]) > lago[2]+.45)&~na_horta(X,D,3.)
    petals = sum(np.exp(-(((X-x)/(1.1*r))**2+((D-d)/(1.1*r))**2)**1.6) for x,d,_,r in jacarandás)
    malha('Continuous park',X,D,relevo(X,D)-.02-.34*na_horta(X,D),cantos(aberto&fim,np.logical_and)&cantos(no_quadro(X,D),np.logical_and),'Relva',
          dict(Seco=.75*np.clip(bd._fractal(X/8.,D/11.,31,3)*3.+.2,0.,1.),Pétalas=.95*petals))


def água():
    """The round lake, with lanes of wind and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.3),('Specular IOR Level',.38)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('1f6262')
    ramp.color_ramp.elements[1].color = color('4fa394')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def maths(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    mix = add('ShaderNodeMixRGB')
    link(field('Vento'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('a8d6c8')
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
    parts = []
    for label,share in (('Tarde',dict(evening=1.1,dusk=.16)),('Manhã',dict(dawn=.8))):      # a path of light for the setting and the rising sun
        node = maths('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = maths('ADD',*parts).outputs[0]
    link(maths('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(maths('MULTIPLY',field('Espuma'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    x0, d0, r0 = lago
    X, D = np.meshgrid(np.linspace(x0-r0-.2,x0+r0+.2,81),np.linspace(d0-r0-.2,d0+r0+.2,81),indexing='ij')
    roll = .7*np.sin(.9*X+.7*D)+.4*np.cos(1.6*X-.9*D)
    froth = np.zeros(X.shape)
    for a,b,h in repuxos:
        r = np.hypot(X-a,D-b)
        froth = np.maximum(froth,.95*np.exp(-(r/(.16*h+.1))**2)+.4*np.exp(-r/(.3*h+.2))*(.5+.5*np.cos(9.*r)))
    U = X*focus/(focus+D*cos(angle))
    light = {label:.8*np.exp(-((U-place)/2.2)**2) for label,place in (('Tarde',.5),('Manhã',5.))}
    Z = .1+.01*np.sin(1.1*X+3.9*D+roll)+.007*np.cos(1.3*X-5.6*D+.67*roll)+.02*froth
    malha('Lago do Parque',X,D,Z,cantos(np.hypot(X-x0,D-d0) < r0+.12,np.logical_and),'Fjord',
          dict(Espuma=np.minimum(1.,froth),Vento=.36*(.5+.5*np.sin(.9*D+.9*np.sin(.3*X+.4)))**2,**light))


repuxos = [(lago[0],lago[1],2.5)]+[(lago[0]+1.8*cos(2*pi*i/8),lago[1]+1.8*sin(2*pi*i/8),.9) for i in range(8)]       # the jets of the lake: x, d, height


# --- Building blocks -------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def faixa(f, line, a, b, z, mat):
    """The strip between two offsets to the right of a sampled line. z is a height, or a function of (x, d)."""
    at = z if callable(z) else lambda x,d: z
    for p,q in zip(line,line[1:]):
        f.face([(x,d,at(x,d)) for x,d in (ao_lado(p,b),ao_lado(q,b),ao_lado(q,a),ao_lado(p,a))],mat)


def acima(h):
    return lambda x,d: chão(x,d)+h


def muro(f, line, r, lo, hi, thick, mat, cap=None):
    """A wall r metres to the right of a sampled line, seen from its right side and from above. lo and hi may be functions of (x, d)."""
    at = lambda z,p: z(*p) if callable(z) else z
    for p,q in zip(line,line[1:]):
        a, b, c, e = ao_lado(p,r), ao_lado(q,r), ao_lado(q,r-thick), ao_lado(p,r-thick)
        f.face([(*a,at(lo,a)),(*b,at(lo,b)),(*b,at(hi,b)),(*a,at(hi,a))],mat)
        f.face([(*c,at(lo,b)),(*e,at(lo,a)),(*e,at(hi,a)),(*c,at(hi,b))],mat)
        f.face([(*a,at(hi,a)),(*b,at(hi,b)),(*c,at(hi,b)),(*e,at(hi,a))],cap or mat)


def toldo(f, x, d, z, w, l, drop, pano):
    """An awning of w x l that hangs out of the wall at (x, d, z)."""
    a, b = x-.5*w, x+.5*w
    f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.05),(a,d-l,z-drop-.05)],[(3,2,1,0),(5,4,2,3)],pano)
    for x in (a,b):
        f.face([(x,d,z),(x,d-l,z-drop),(x,d-l,z-drop-.05)][::1 if x == a else -1],pano)


# --- Murals ------------------------------------------------------------------------------------

class Pintura:
    """A painting of w x h metres: shapes laid over one another, then cut into strips of one colour, so that no two coats share a place."""
    def __init__(self, w, h, fundo, dx=.012, dz=.028):
        self.w, self.h, self.dx = w, h, w/round(w/dx)
        self.dz = h/round(h/dz)
        self.X, self.Z = np.meshgrid(np.arange(round(w/self.dx))*self.dx+self.dx/2-w/2,np.arange(round(h/self.dz))*self.dz+self.dz/2,indexing='ij')
        self.names, self.cor = [fundo], np.zeros(self.X.shape,int)

    def pinta(self, mask, cor):
        if cor not in self.names:
            self.names.append(cor)
        self.cor[mask] = self.names.index(cor)

    def dentro(self, pts):
        inside = np.zeros(self.X.shape,bool)
        for (a,b),(p,q) in zip(pts,list(pts[1:])+[pts[0]]):
            if b != q:
                inside ^= ((b > self.Z) != (q > self.Z))&(self.X < a+(self.Z-b)*(p-a)/(q-b))
        return inside

    def traço(self, pts, w, cor='preta'):
        near = np.zeros(self.X.shape,bool)
        for (a,b),(p,q) in zip(pts,pts[1:]):
            u, v = p-a, q-b
            t = np.clip(((self.X-a)*u+(self.Z-b)*v)/(u*u+v*v+1e-12),0.,1.)
            near |= np.hypot(self.X-a-t*u,self.Z-b-t*v) < w/2
        self.pinta(near,cor)

    def forma(self, pts, cor, linha=0.):
        self.pinta(self.dentro(pts),cor)
        if linha:
            self.traço(list(pts)+[pts[0]],linha)

    def elipse(self, x, z, rx, rz, cor, linha=0., a0=0., a1=360., turn=0., n=28):
        c, s = cos(radians(turn)), sin(radians(turn))
        ring = [(rx*cos(radians(a0+(a1-a0)*i/n)),rz*sin(radians(a0+(a1-a0)*i/n))) for i in range(n if a1-a0 >= 360. else n+1)]
        self.forma([(x+u*c-v*s,z+u*s+v*c) for u,v in ring],cor,linha)

    def raios(self, x, z, n, cor, r=99., turn=0.):
        """Rays of a sun."""
        a = (np.degrees(np.arctan2(self.Z-z,self.X-x))-turn)*n/360.
        self.pinta((a-np.floor(a) < .5)&(np.hypot(self.X-x,self.Z-z) < r),cor)

    def pontos(self, mask, cor, step, size):
        """The dots of a cheap print. size is their radius in steps, a number or an array."""
        u, v = (self.X+self.Z)/step, (self.X-self.Z)/step
        self.pinta(mask&(np.hypot(u-np.round(u),v-np.round(v)) < size),cor)

    def letra(self, text, x, z, h, cor, linha=0.):
        """Block letters, each drawn as strokes in a box of .7 x 1."""
        glyphs = dict(B=[[(0,0),(0,1),(.42,1),(.55,.88),(.55,.64),(.42,.53),(0,.53)],[(.42,.53),(.6,.4),(.6,.13),(.44,0),(0,0)]],
                      D=[[(0,0),(0,1),(.36,1),(.6,.76),(.6,.24),(.36,0),(0,0)]],Z=[[(0,1),(.6,1),(0,0),(.6,0)]],A=[[(0,0),(.3,1),(.6,0)],[(.12,.34),(.48,.34)]],
                      S=[[(.58,.86),(.42,1),(.16,1),(.02,.84),(.05,.62),(.54,.4),(.58,.18),(.44,0),(.16,0),(0,.14)]],O=[[(.3,1),(.05,.8),(0,.5),(.05,.2),(.3,0),(.55,.2),(.6,.5),(.55,.8),(.3,1)]],
                      M=[[(0,0),(0,1),(.32,.45),(.64,1),(.64,0)]],R=[[(0,0),(0,1),(.42,1),(.58,.86),(.58,.64),(.42,.5),(0,.5)],[(.3,.5),(.6,0)]],I=[[(.3,0),(.3,1)]],
                      N=[[(0,0),(0,1),(.6,0),(.6,1)]])
        glyphs['!'] = [[(.3,1),(.3,.36)],[(.3,.08),(.3,.06)]]
        for coat,wide in ((('preta',linha),) if linha else ())+((cor,.2*h),):
            for i,c in enumerate(text):
                for way in glyphs.get(c,()):
                    self.traço([(x+h*(.86*i+u),z+h*v) for u,v in way],wide,coat)

    def assenta(self, f, at):
        """Lay it on a wall or a floor of a frame. at(u, v) gives the point for a place in the picture."""
        n, m = self.cor.shape
        for k,name in enumerate(self.names):
            pts, faces = [], []
            for j in range(m):
                row = np.concatenate(([0],(self.cor[:,j] == k).astype(int),[0]))
                step = np.diff(row)
                for a,b in zip(np.nonzero(step == 1)[0],np.nonzero(step == -1)[0]):
                    u, v = float(a*self.dx-self.w/2), float(b*self.dx-self.w/2)
                    faces.append(tuple(range(len(pts),len(pts)+4)))
                    pts += [at(u,j*self.dz),at(v,j*self.dz),at(v,(j+1)*self.dz),at(u,(j+1)*self.dz)]
            if faces:
                f.shape(pts,faces,'Tinta '+name)


def aviadora(w, h):
    """A girl with flying goggles in front of a comic sunburst."""
    p = Pintura(w,h,'laranja')
    c = h-2.15
    p.raios(0.,c,22,'amarela',turn=4.)
    p.pontos(p.Z < 2.6,'magenta',.15,np.clip(.62*(2.7-p.Z)/1.7,0.,.6))
    p.pinta(p.Z < .9,'magenta')
    for x,z,rx,rz in ((.72,c-.1,.55,.6),(1.12,c-.42,.42,.4),(1.3,c+.12,.36,.34),(.95,c+.42,.42,.4),(-.72,c-.25,.36,.55),(1.5,c-.75,.3,.24)):
        p.elipse(x,z,rx,rz,'roxa',.055)                    # hair in the wind
    for x,z,rx,rz in ((.78,c-.12,.5,.52),(1.1,c-.36,.34,.3),(.95,c+.36,.32,.28)):
        p.elipse(x,z,rx,rz,'roxa')
    p.forma([(-1.5,0.),(-1.28,c-1.6),(-.62,c-1.1),(.62,c-1.1),(1.28,c-1.6),(1.5,0.)],'azul',.07)       # the flying jacket
    p.traço([(0.,0.),(0.,c-1.2)],.06)
    p.forma([(-.3,c-1.2),(-.26,c-.7),(.26,c-.7),(.3,c-1.2)],'castanha',.05)
    p.forma([(-.7,c-1.05),(-.3,c-.86),(.34,c-.9),(.9,c-.72),(1.35,c-.9),(w/2+.1,c-.6),(w/2+.1,c-1.12),(1.3,c-1.36),(.85,c-1.14),(.4,c-1.3),(-.3,c-1.3)],'branca',.06)
    for x in (-.45,-.1,.25,.62,1.,1.38):                   # stripes of the scarf
        p.traço([(x,c-1.2+.1*sin(3.*x)),(x+.1,c-.98+.1*sin(3.*x))],.09,'vermelha')
    p.elipse(0.,c,.72,.9,'pele',.065)
    p.elipse(-.36,c-.28,.15,.1,'rosa')
    p.elipse(.36,c-.28,.15,.1,'rosa')
    for s in (-1,1):
        p.elipse(s*.28,c+.02,.19,.23,'branca',.05)
        p.elipse(s*.28+.05,c+.02,.1,.14,'preta')
        p.elipse(s*.28+.09,c+.08,.04,.05,'branca')
        p.traço([(s*.12,c+.32),(s*.28,c+.38),(s*.46,c+.31)],.06)
    p.traço([(.02,c-.05),(-.06,c-.2),(.05,c-.22)],.045)
    p.elipse(.02,c-.42,.3,.24,'vermelha',.05,180.,360.)
    p.forma([(-.26,c-.43),(.3,c-.43),(.25,c-.51),(-.21,c-.51)],'branca')
    cap = [(.8*cos(radians(a)),.3+.86*sin(radians(a))) for a in range(0,181,10)]
    p.forma([(x,c+z) for x,z in cap]+[(-.84,c-.3),(-.66,c-.34),(-.62,c+.24),(0.,c+.42),(.62,c+.24),(.66,c-.34),(.84,c-.3)],'castanha',.065)
    p.traço([(-.8,c+.5),(.8,c+.5)],.17)
    p.traço([(-.8,c+.5),(.8,c+.5)],.09,'creme')
    for s in (-1,1):
        p.elipse(s*.32,c+.55,.31,.26,'vermelha',.06)
        p.elipse(s*.32,c+.55,.21,.17,'clara',.04)
        p.traço([(s*.32-.08,c+.5),(s*.32+.04,c+.63)],.05,'branca')
    star = [((.62 if i%2 else .43)*cos(2*pi*i/18)-.98,(.56 if i%2 else .38)*sin(2*pi*i/18)+h-.62) for i in range(18)]
    p.forma(star,'branca',.06)
    p.letra('BD!',-1.3,h-.8,.36,'vermelha')
    p.forma([(.78,h-.95),(1.52,h-.42),(1.12,h-1.04)],'branca',.045)       # a paper plane
    p.forma([(1.0,h-1.0),(1.52,h-.42),(1.12,h-1.04)],'clara',.045)
    return p


def baleia(w, h):
    """A whale that swims through the night with a windmill on its back."""
    p = Pintura(w,h,'noite')
    rng = Random(3)
    for _ in range(26):
        x, z, r = rng.uniform(-w/2,w/2), rng.uniform(.5*h,h), rng.uniform(.018,.05)
        p.elipse(x,z,r,r,'amarela')
    p.elipse(-.8,h-.62,.36,.36,'amarela')
    p.elipse(-.66,h-.54,.31,.31,'noite')
    for k in range(5):                                     # waves like scales
        z = .25+.27*k
        for i in range(-1,round(w/.5)+2):
            x = -w/2+.5*i+.25*(k%2)
            for r,tone in ((.3,'branca'),(.25,'azul'),(.16,'branca'),(.11,'clara')):
                p.pinta((np.hypot(p.X-x,p.Z-1.55+z) < r)&(p.Z > 1.55-z-.04)&(p.Z < 1.62),tone)
    c = 2.25
    p.forma([(-1.25,c+.1),(-1.1,c+.62),(-.55,c+.88),(.15,c+.8),(.7,c+.5),(.98,c+.42),(1.06,c+.95),(1.4,c+1.08),(1.32,c+.62),(1.12,c+.2),(.62,c-.14),(-.1,c-.42),(-.8,c-.36)],'clara',.055)
    p.forma([(-1.24,c+.1),(-.7,c+.02),(-.1,c+.0),(.5,c+.02),(.6,c-.12),(-.1,c-.4),(-.8,c-.34)],'branca',.03)
    for x in (-.95,-.7,-.45,-.2,.05):
        p.traço([(x,c-.02),(x+.1,c-.3)],.025)
    p.elipse(-.86,c+.3,.07,.08,'preta')
    p.elipse(-.84,c+.32,.025,.03,'branca')
    p.forma([(-.35,c-.08),(-.1,c-.52),(.16,c-.5),(.02,c+.02)],'azul',.04)
    p.forma([(-.5,c+.84),(-.42,c+1.5),(-.12,c+1.5),(-.04,c+.82)],'branca',.045)       # the mill
    p.forma([(-.5,c+1.48),(-.27,c+1.82),(-.04,c+1.48)],'vermelha',.045)
    for a in (35.,125.,215.,305.):
        q = -.27+.62*cos(radians(a)), c+1.5+.62*sin(radians(a))
        o = -.27+.56*cos(radians(a+32.)), c+1.5+.56*sin(radians(a+32.))
        p.forma([(-.27,c+1.5),q,o],'creme',.035)
    for x,t in ((.12,'rosa'),(.36,'laranja')):
        p.forma([(x,c+.68),(x,c+.98),(x+.11,c+1.12),(x+.22,c+.98),(x+.22,c+.62)],t,.035)
    p.traço([(.95,c+1.3),(.86,c+1.62)],.05,'clara')
    return p


def tiras(w, h):
    """A page of a comic: six panels."""
    p = Pintura(w,h,'branca')
    m, g = .1, .09
    a, b = (w-2*m-g)/2, (h-2*m-2*g)/3
    def quadro(i, j):
        x, z = -w/2+m+i*(a+g), m+j*(b+g)
        return x, z, (p.X > x)&(p.X < x+a)&(p.Z > z)&(p.Z < z+b), [(x,z),(x+a,z),(x+a,z+b),(x,z+b),(x,z)]
    for i,j,tone in ((0,0,'verde'),(1,0,'noite'),(0,1,'magenta'),(1,1,'laranja'),(0,2,'amarela'),(1,2,'clara')):
        x, z, mask, edge = quadro(i,j)
        p.pinta(mask,tone)
        u, v = x+a/2, z+b/2
        keep = p.cor.copy()
        if (i,j) == (0,2):                                 # an eye wide open
            p.elipse(u,v,.44*a,.3*b,'branca',.05)
            p.elipse(u+.04,v,.15*a,.2*b,'azul',.04)
            p.elipse(u+.06,v+.02,.06*a,.09*b,'preta')
            p.traço([(u-.44*a,v+.3*b),(u,v+.42*b),(u+.44*a,v+.26*b)],.06)
        elif (i,j) == (1,2):                               # the yellow train
            p.forma([(u-.32*a,z+.06),(u-.34*a,v+.18*b),(u-.2*a,v+.36*b),(u+.2*a,v+.36*b),(u+.34*a,v+.18*b),(u+.32*a,z+.06)],'amarela',.05)
            p.forma([(u-.26*a,v),(u-.22*a,v+.24*b),(u+.22*a,v+.24*b),(u+.26*a,v)],'noite',.03)
            for s in (-1,1):
                p.elipse(u+s*.2*a,v-.24*b,.06*a,.07*b,'branca',.025)
        elif (i,j) == (0,1):                               # a bang
            p.raios(u,v,14,'amarela')
            p.forma([(u+(.48 if k%2 else .3)*a*cos(2*pi*k/16),v+(.48 if k%2 else .3)*b*sin(2*pi*k/16)) for k in range(16)],'branca',.045)
            p.letra('ZAS!',u-.34*a,v-.13*b,.27*b,'vermelha')
        elif (i,j) == (1,1):                               # a cat with a cape
            p.pontos(mask&(p.Z < v),'vermelha',.11,.34)
            p.forma([(u-.1*a,v-.4*b),(u-.14*a,v),(u-.46*a,v-.3*b)],'vermelha',.04)
            p.forma([(u-.16*a,v-.44*b),(u-.12*a,v+.02*b),(u+.2*a,v+.02*b),(u+.24*a,v-.44*b)],'preta')
            p.forma([(u-.22*a,v+.02*b),(u-.24*a,v+.42*b),(u-.08*a,v+.28*b),(u+.14*a,v+.28*b),(u+.3*a,v+.42*b),(u+.28*a,v+.02*b),(u+.02*a,v-.08*b)],'preta')
            for s in (-1,1):
                p.elipse(u+.03*a+s*.12*a,v+.13*b,.07*a,.07*b,'amarela')
                p.elipse(u+.04*a+s*.12*a,v+.13*b,.02*a,.06*b,'preta')
        elif (i,j) == (0,0):                               # arches
            p.elipse(u+.24*a,v+.24*b,.14*a,.14*a,'amarela',.03)
            p.forma([(x,z),(x+a,z),(x+a,v+.1*b),(x,v+.1*b)],'creme',.04)
            for k in range(3):
                q = x+a*(k+.5)/3
                p.elipse(q,v-.16*b,.12*a,.12*a,'verde',.03)
                p.forma([(q-.12*a,z),(q+.12*a,z),(q+.12*a,v-.16*b),(q-.12*a,v-.16*b)],'verde')
        else:                                              # the moon behind a balloon of speech
            p.elipse(u-.1*a,v,.3*a,.3*a,'amarela')
            p.elipse(u+.1*a,v+.2*b,.32*a,.2*b,'branca',.04)
            p.forma([(u+.05*a,v+.06*b),(u-.06*a,v-.14*b),(u+.18*a,v+.03*b)],'branca')
            for k in range(3):
                p.elipse(u+.1*a+(k-1)*.17*a,v+.2*b,.04*a,.04*a,'preta')
        p.cor[~mask] = keep[~mask]
        p.traço(edge,.055)
    return p


def campo(w, l):
    """The painted floor of a street court."""
    p = Pintura(w,l,'azul',.03,.03)
    p.elipse(-.3*w,.2*l,.34*w,.5*l,'magenta')
    p.elipse(.34*w,.8*l,.3*w,.5*l,'laranja')
    p.elipse(.1*w,.1*l,.2*w,.3*l,'amarela')
    p.elipse(-.36*w,.9*l,.17*w,.3*l,'menta')
    m = .1
    for a,b in (((-w/2+m,m),(w/2-m,m)),((w/2-m,m),(w/2-m,l-m)),((w/2-m,l-m),(-w/2+m,l-m)),((-w/2+m,l-m),(-w/2+m,m)),((0.,m),(0.,l-m))):
        p.traço([a,b],.06,'branca')
    ring = [(.13*w*cos(radians(t)),l/2+.13*w*sin(radians(t))) for t in range(0,361,10)]
    p.traço(ring,.06,'branca')
    for s in (-1,1):
        p.traço([(s*(w/2-m),l/2-.8),(s*(w/2-1.1),l/2-.8),(s*(w/2-1.1),l/2+.8),(s*(w/2-m),l/2+.8)],.06,'branca')
        p.traço([(s*(w/2-m-1.6*cos(radians(t))),l/2+1.35*sin(radians(t))) for t in range(-90,91,10)],.05,'branca')
    return p


def cravo(w, h):
    """A red carnation, the flower of the April revolution."""
    p = Pintura(w,h,'amarela')
    c, r = .64*h, .33*h
    p.raios(0.,c,18,'laranja')
    for pts in ([(.03,c),(.09,.3*h),(-.05,-.1)],):
        p.traço(pts,.19)
        p.traço(pts,.11,'verde')
    for q in (-1,1):
        p.forma([(.02,.1*h),(q*.4*w,.4*h),(q*.47*w,.3*h),(q*.3*w,.12*h)],'verde',.045)
    p.forma([(-.15,c-1.25*r),(.2,c-1.25*r),(.28,c-.5*r),(-.24,c-.5*r)],'verde',.045)
    for k,tone in ((1.,'vermelha'),(.7,'magenta'),(.42,'vermelha')):
        p.forma([(k*r*(1.12 if i%2 else .9)*cos(2*pi*i/26),c+k*r*(1.02 if i%2 else .8)*sin(2*pi*i/26)) for i in range(26)],tone,.045)
    return p


# --- The aqueduct ----------------------------------------------------------------------------

grosso, fecho, cinta, beiral, cume = 1.25, 5.65, 6.0, 6.9, 7.2         # thickness, crown of the arches, string course, eaves, ridge
metade = 3.4, 3.4, 3.3, 3.2, 3.05, 2.85, 2.6, 2.3, 2., 1.7             # the spans from the middle outwards
pilar = 1.05
vãos = [(0.,metade[0])]                                                # the 19 arches: middle and span
for s in (-1,1):
    x = 0.
    for v,w in zip(metade,metade[1:]):
        x += s*(.5*v+pilar+.5*w)
        vãos.append((x,w))
vãos.sort()


def arco(f, x, z0, z1, wide, w, crown, deep, mat, n=12):
    """A stretch of wall from z0 to z1 with a round arch of width w through it."""
    r, a, b = w/2, x-wide/2, x+wide/2
    spring = crown-r
    arc = [(x+r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]
    for d,s in ((0.,1),(deep,-1)):
        f.face([(a,d,z0),(x-r,d,z0),(x-r,d,z1),(a,d,z1)][::s],mat)
        f.face([(x+r,d,z0),(b,d,z0),(b,d,z1),(x+r,d,z1)][::s],mat)
        for (u,v),(p,q) in zip(arc,arc[1:]):
            f.face([(u,d,v),(u,d,z1),(p,d,z1),(p,d,q)][::s],mat)
    for (u,v),(p,q) in zip(arc,arc[1:]):
        f.face([(u,0.,v),(p,0.,q),(p,deep,q),(u,deep,v)],mat)
    f.face([(x-r,0.,z0),(x-r,deep,z0),(x-r,deep,spring),(x-r,0.,spring)],mat)
    f.face([(x+r,deep,z0),(x+r,0.,z0),(x+r,0.,spring),(x+r,deep,spring)],mat)


def aduelas(f, x, spring, r, rng, deep=.42):
    """The ring of wedge-shaped stones around an arch."""
    n = 2*round(pi*(r+.2)/.36/2)+1
    for i in range(n):
        a, b = pi*(i+.03)/n, pi*(i+.97)/n
        o = r+deep*(1.12 if i == n//2 else (1.,.86)[i%2])
        pts = [(x+q*cos(t),d,spring+q*sin(t)) for d in (-.05,.12) for q,t in ((r-.02,a),(o,a),(o,b),(r-.02,b))]
        f.shape(pts,[(0,1,2,3),(1,5,6,2),(3,7,4,0),(0,4,5,1),(2,6,7,3)],rng.choice(('Cantaria','Cantaria','Cantaria clara')))


def claraboia(f, x):
    """A turret with louvres over the channel, for light and air."""
    c = .5*grosso
    f.box(x,c,beiral+.55,1.02,grosso+.1,1.1,'Reboco velho')
    for s in (-1,1):
        for e in (-1,1):
            f.box(x+s*.46,c+e*(.5*grosso),beiral+.55,.15,.16,1.1,'Cantaria')
    f.box(x,c,beiral+1.12,1.24,grosso+.34,.12,'Cantaria clara')
    for d,s in ((-.05,1),(grosso+.05,-1)):
        g = f.child(x,d,0.,0. if s > 0 else 180.)
        for u in (-.17,.17):
            placa(g,u,-.006,beiral+.62,.17,.56,'Sombra')
            for k in range(4):
                g.box(u,-.015,beiral+.42+.13*k,.17,.03,.03,'Cantaria')
    a, b, z = .6, .5*grosso+.15, beiral+1.18
    rim = [(x-a,c-b),(x+a,c-b),(x+a,c+b),(x-a,c+b)]
    for p,q in zip(rim,rim[1:]+rim[:1]):
        f.face([(*p,z),(*q,z),(x,c,z+.62)],'Laje clara')
    f.lump(x,c,z+.66,.085,.085,.1,'Cantaria clara',n=8,bands=4)


def aqueduto(rng):
    """Nineteen round arches of limestone, the highest 18 m tall, and the covered channel on top."""
    f = Frame('Aqueduto das Águas Livres',eixo[0],eixo[1],0.,degrees(eixo[2]))
    solo = lambda x: min(float(relevo(*aq(x,b))) for b in (0.,grosso))
    for x,w in vãos:
        arco(f,x,min(solo(x-.5*w-.5),solo(x+.5*w+.5))-.5,cinta,w+pilar,w,fecho,grosso,'Calcário')
        aduelas(f,x,fecho-.5*w,.5*w,rng)
    piers = [(.5*(x+.5*w+y-.5*v),min(fecho-.5*w,fecho-.5*v)) for (x,w),(y,v) in zip(vãos,vãos[1:])]
    for x,spring in piers:
        low = solo(x)
        f.box(x,.5*grosso,low+.02,pilar+.22,grosso+.22,.7,'Cantaria')
        f.box(x,.5*grosso,low+.42,pilar+.12,grosso+.12,.1,'Cantaria clara')
        f.box(x,.5*grosso,spring-.09,pilar+.16,grosso+.16,.18,'Cantaria clara')
        z, j = low+.48, 0
        while z < spring-.36:                              # quoins, long and short
            for s in (-1,1):
                w = (.36,.24)[(j+(s > 0))%2]
                f.box(x+s*(.5*pilar-.5*w+.015),.1,z+.14,w,.25,.27,rng.choice(('Cantaria','Cantaria clara')))
            z, j = z+.29, j+1
    x0, x1 = vãos[0][0]-.5*vãos[0][1]-3., vãos[-1][0]+.5*vãos[-1][1]+3.
    for s,x in ((-1,x0),(1,x1)):                           # the solid ends
        f.box(x-s*1.24,.5*grosso,.5*(cinta+1.2),3.-.5*pilar+.02,grosso-.03,cinta-1.2,'Calcário')
    m, l = .5*(x0+x1), x1-x0
    f.box(m,.5*grosso,cinta+.06,l,grosso+.2,.14,'Cantaria')
    f.box(m,.5*grosso,.5*(cinta+beiral)+.06,l-.06,grosso-.04,beiral-cinta-.12,'Reboco velho')
    f.box(m,.5*grosso,beiral,l,grosso+.22,.1,'Cantaria')
    n = round(l/.62)
    for i in range(n):                                     # slabs over the channel
        a, b = x0+l*i/n+.008, x0+l*(i+1)/n-.008
        for d,e in ((-.13,.5*grosso),(grosso+.13,.5*grosso)):
            f.face([(a,d,beiral+.05),(b,d,beiral+.05),(b,e,cume),(a,e,cume)][::1 if d < 0 else -1],rng.choice(('Laje','Laje','Laje clara')))
    for x,_ in vãos:                                       # slits that air the channel
        f.box(x,.015,.5*(cinta+beiral)+.02,.3,.02,.46,'Cantaria')
        placa(f,x,-.002,.5*(cinta+beiral)+.02,.12,.32,'Sombra')
    for i,(x,spring) in enumerate(piers):
        if i%3 == 2:
            claraboia(f,x)
        if 2 <= i <= 15:
            f.light('Projetores',(x,-1.3,solo(x)+.25),44.,.2,'ffc48a',(x,.0,4.6))
        if i%4 == 1:                                       # capers rooted in the joints
            trepadeira(f.child(x+rng.uniform(-.2,.2),0.,rng.choice((cinta-.05,spring+.25)),name='Crown clusters • alcaparras'),.8,rng.uniform(.9,1.4),rng)


# --- The railway -----------------------------------------------------------------------------------

def leito(d):
    return float(np.interp(d,fundo,alturas))


def carruagem(f, l, cabine=0):
    """A car of the Sintra line along x: ribbed steel, yellow doors and ends. cabine=1 has the cab at +x, -1 at the other end."""
    def corte(x, k, h):
        return [(x,y*k,.2+(z-.2)*h) for y,z in ((-.4,.2),(.4,.2),(.43,.42),(.43,.98),(.34,1.16),(.14,1.22),(-.14,1.22),(-.34,1.16),(-.43,.98),(-.43,.42))]
    a, b = -l/2, l/2
    rows = [corte(a,1.,1.),corte(b,1.,1.)]
    if cabine > 0:
        rows = [corte(a,1.,1.),corte(b-.34,1.,1.),corte(b-.05,.94,.93),corte(b,.9,.5)]
    elif cabine < 0:
        rows = [corte(a,.9,.5),corte(a+.05,.94,.93),corte(a+.34,1.,1.),corte(b,1.,1.)]
    n = len(rows[0])
    for r,(p,q) in enumerate(zip(rows,rows[1:])):
        nose = cabine and (r > 0 if cabine > 0 else r < 2)
        for i in range(n):
            j = (i+1)%n
            f.face([p[i],q[i],q[j],p[j]],'Comboio amarelo' if nose else 'Zinco' if 4 <= i <= 6 else 'Comboio')
    f.face(rows[0][::-1],'Comboio amarelo' if cabine < 0 else 'Cinza escuro')
    f.face(rows[-1],'Comboio amarelo' if cabine > 0 else 'Cinza escuro')
    if cabine:
        s = 1 if cabine > 0 else -1
        g = f.child(s*(l/2),0.,0.,90.*s)
        g.shape([(-.33,.022,.74),(.33,.022,.74),(.29,.042,1.08),(-.29,.042,1.08)],[(0,1,2,3)],'Comboio vidro')
        placa(g,0.,-.03,.66,.72,.05,'Preto')
        for u in (-.27,.27):
            placa(g,u,-.012,.5,.12,.08,'Candeeiro')
        g.box(0.,.02,.24,.74,.1,.1,'Cinza escuro')
    lo, hi = a+(.5 if cabine < 0 else .1), b-(.5 if cabine > 0 else .1)
    for s in (-1,1):
        g = f.child(0.,s*.43,0.,0. if s < 0 else 180.)
        for i in range(9):
            x = -s*(lo+(hi-lo)*(i+.5)/9) if s > 0 else lo+(hi-lo)*(i+.5)/9
            if i in (1,4,7):
                placa(g,x,-.012,.64,.42,.78,'Comboio amarelo')
                placa(g,x,-.02,.76,.28,.36,'Comboio vidro')
            else:
                placa(g,x,-.012,.78,.46,.3,'Comboio vidro')
        for z in (.46,.53):
            g.box(.5*(lo+hi)*(-s),-.008,z,hi-lo,.016,.02,'Zinco')
    for x in (a+.8,b-.8):
        f.box(x,0.,.12,1.,.62,.16,'Cinza escuro')
    f.box(0.,0.,1.25,.4*l,.42,.08,'Cinza')


def comboio(t, d, cars, way=-1, l=5.2):
    """A train on the track t metres beside the middle, its front at depth d, the other cars behind it (way=-1: it comes towards us)."""
    c0 = min(range(len(via)),key=lambda i: abs(via[i][1]-d))
    for k in range(cars):
        c, h = c0-way*round((k+.5)*(l+.14)/.3), round(.36*l/.3)
        (a,b), (p,q) = ao_lado(via[c-h],t), ao_lado(via[c+h],t)
        m = .5*(a+p), .5*(b+q)
        carruagem(Frame('Comboio',*m,leito(m[1])+.17,degrees(atan2(q-b,p-a))),l,way if k == 0 else -way if k == cars-1 else 0)


def ferrovia():
    """The line to Sintra: two tracks with their wires, and fences on both sides."""
    f = Frame('Linha de Sintra')
    ali = lambda h: lambda x,d: leito(d)+h
    faixa(f,via,-1.42,1.42,ali(.1),'Balastro')
    for s in (-1,1):
        for p,q in zip(via,via[1:]):
            a, b, c, e = ao_lado(p,s*1.42), ao_lado(q,s*1.42), ao_lado(q,s*1.8), ao_lado(p,s*1.8)
            f.face([(*a,leito(p[1])+.1),(*b,leito(q[1])+.1),(*c,leito(q[1])-.08),(*e,leito(p[1])-.08)][::-s],'Balastro')
    for t in (-.62,.62):
        for p in via:
            if -74. < p[1] < 30.:
                x, d = ao_lado(p,t)
                f.child(x,d,leito(d)+.1,degrees(p[2])).box(0.,0.,.02,.11,.74,.04,'Travessa')
        for r in (-.23,.23):
            faixa(f,via,t+r-.026,t+r+.026,ali(.17),'Alumínio')
    comboio(.62,-8.4,6)
    comboio(-.62,30.,3,1)
    w = Frame('Catenária')
    for i in range(18,len(via)-22,22):
        p, q = via[i], via[i+22]
        g = Frame('Catenária',p[0],p[1],leito(p[1]),degrees(p[2]))
        for s in (-1,1):
            g.tube((0.,s*1.62,-.1),(0.,s*1.62,2.25),.038,'Zinco',.028,n=6)
            g.tube((0.,s*1.62,2.05),(0.,s*.55,2.05),.018,'Zinco',n=4)
            g.tube((0.,s*1.62,1.6),(0.,s*.7,2.02),.012,'Zinco',n=3)
        for s in (-.62,.62):
            for h in (1.72,2.03):
                w.tube((*ao_lado(p,s),leito(p[1])+h),(*ao_lado(q,s),leito(q[1])+h),.007,'Ferro',n=3)
    v = Frame('Vedação')                                    # wire fences
    for s in (-1,1):
        posts = [ao_lado(p,s*2.25) for p in via[::4] if p[1] < 13. and not -4.4 < p[1] < 1.6]
        for x,d in posts:
            v.tube((x,d,chão(x,d)-.1),(x,d,chão(x,d)+.46),.022,'Betão',n=4)
        for (x,d),(p,q) in zip(posts,posts[1:]):
            if hypot(p-x,q-d) < 1.6:
                for h in (.12,.28,.44):
                    v.tube((x,d,chão(x,d)+h),(p,q,chão(p,q)+h),.006,'Zinco',n=3)


def estação(rng):
    """The station: platforms under long roofs and a footbridge."""
    f = Frame('Estação')
    part = [p for p in via if 17. < p[1] < 33.]
    at = lambda h: lambda x,d: leito(d)+h
    for s in (-1,1):
        lo, hi = (1.5,3.3) if s > 0 else (-3.3,-1.5)
        faixa(f,part,lo,hi,at(.42),'Calçada')
        faixa(f,part,*((1.5,1.62) if s > 0 else (-1.62,-1.5)),at(.435),'Amarelo')
        for r in (lo,hi):
            for p,q in zip(part,part[1:]):
                a, b = ao_lado(p,r), ao_lado(q,r)
                f.face([(*a,leito(p[1])-.1),(*b,leito(q[1])-.1),(*b,leito(q[1])+.42),(*a,leito(p[1])+.42)],'Betão')
        roof = part[14:-14]
        c = s*2.45
        faixa(f,roof,c-.55,c+.55,at(1.9),'Reboco ocre')
        for r in (c-.55,c+.55):
            for p,q in zip(roof,roof[1:]):
                a, b = ao_lado(p,r), ao_lado(q,r)
                f.face([(*a,leito(p[1])+1.76),(*b,leito(q[1])+1.76),(*b,leito(q[1])+1.92),(*a,leito(p[1])+1.92)],'Branco')
        for p in roof[2::7]:
            x, d = ao_lado(p,s*2.7)
            f.tube((x,d,leito(d)+.4),(x,d,leito(d)+1.88),.05,'Verde escuro',n=6)
        for p in roof[4::14]:
            x, d = ao_lado(p,s*2.4)
            f.light('Cais',(x,d,leito(d)+1.7),9.,.15,'fff0d6')
        for _ in range(9):
            x, d = ao_lado(rng.choice(part[3:-3]),s*rng.uniform(1.9,3.))
            pessoa(Frame('Gente • estação',x,d,leito(d)+.43,rng.uniform(0.,360.)),rng,.5)


# --- Planting ----------------------------------------------------------------------------------------

def tufo(f, x, d, z, rx, rz, family, tone, rng, n=20, k=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.74*rx,.74*rx,.7*rz,'%s %d'%(family,max(0,tone-1)),rng,n=7,bands=4)
    start = rng.uniform(0.,2.*pi)
    for i in range(n):
        a, v, r = start+2.39996*i, 1.84*(i+rng.uniform(.1,.9))/n-.84, rng.uniform(.68,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,0,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),k*rx*rng.uniform(.24,.4),.16*k*rx,a+.8*j,rz*(.26*v+rng.uniform(-.2,.2)),
                 '%s %d'%(family,max(0,min(6,hue+(j == 0)))))


def trepadeira(f, w, h, rng, n=90, tons=('Horta 1','Horta 2','Horta 2','Horta 3','Horta 3','Horta 4')):
    """A creeper that hangs down a wall: strands of small leaves, thick at the root and thin at the tips."""
    first = len(f.parts.faces)
    fios = [(rng.uniform(-.5,.5)*w,h*rng.uniform(.45,1.)) for _ in range(6)]
    for i in range(n):
        u, tall = fios[i%6]
        t = rng.random()**1.25
        leaf(f,(u*(.35+.65*t)+rng.gauss(0.,.08*(1.15-t)*w),-.03-.13*rng.random()*(1.-.6*t),.1-tall*t),rng.uniform(.13,.21),.07,
             -.5*pi+rng.uniform(-1.4,1.4),-rng.uniform(-.03,.12),rng.choice(tons))
    f.finish_crown(first)


def árvore(name, x, d, h, r, family, rng, count=6, flat=.85, casca='Casca', leaves=34, z=None, k=.82, fruta=None):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    f = Frame(name+' • troncos',x,d,chão(x,d) if z is None else z)
    lean, middle = rng.uniform(-.03,.03)*h, h-r*flat*.9
    fork = lean, 0., .42*h
    f.tube((0.,0.,-.06),fork,.026*h+.006,casca,.018*h,n=6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h,casca,.006*h,n=3)
    crown = f.child(lean,0.,0.,name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.48,.6)
        tufo(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.06,.06)*r,s,s*flat*1.05,family,rng.choice((2,2,3,3,4)),rng,leaves,k)
    if fruta:
        for i in range(16):
            a, v = 2.39996*i, rng.uniform(-.5,.6)
            q = .98*r*sqrt(1.-v*v)
            crown.lump(q*cos(a),q*sin(a),middle+flat*r*v,.055,.055,.055,fruta,n=5,bands=3)
    crown.finish_crown(first)


def jacarandá(name, x, d, h, r, rng, fine=True):
    """A jacaranda in full bloom: a vase of bare limbs below loose violet clouds, with hardly a leaf yet."""
    f = Frame(name+' • troncos',x,d,chão(x,d),rng.uniform(0.,360.))
    fork = .02*h, 0., .3*h
    f.tube((0.,0.,-.06),fork,.034*h,'Casca clara',.024*h,n=7)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    limbs = 5 if fine else 4
    for i in range(limbs):
        a = 2*pi*(i+rng.uniform(-.2,.2))/limbs
        knee = .02*h+.34*r*cos(a), .34*r*sin(a), .52*h
        f.tube(fork,knee,.018*h,'Casca clara',.013*h,n=5)
        for b in ((-.5,.45) if fine else (0.,)):
            tip = r*rng.uniform(.6,.78)*cos(a+b), r*rng.uniform(.6,.78)*sin(a+b), h*rng.uniform(.72,.8)
            f.tube(knee,tip,.011*h,'Casca clara',.005*h,n=4)
            s = r*rng.uniform(.36,.46)*(1. if fine else 1.2)
            tufo(crown,tip[0],tip[1],tip[2]+.2*s,s,.72*s,'Jacarandá',rng.choice((2,3,3,4)),rng,40 if fine else 22,.62 if fine else .85)
    for i in range(6 if fine else 3):
        a, q = 2.39996*i+rng.random(), r*.3*sqrt(i/5)
        s = r*rng.uniform(.38,.46)*(1. if fine else 1.2)
        tufo(crown,q*cos(a),q*sin(a),h*rng.uniform(.86,.93),s,.7*s,'Jacarandá',rng.choice((3,3,4)),rng,40 if fine else 22,.62 if fine else .85)
    if fine:
        for i in range(26):                                # young leaves
            a, q = 2.39996*i, r*sqrt((i+.5)/26)
            leaf(crown,(q*cos(a),q*sin(a),h*(.9-.16*(q/r)**2)),.14*r,.05*r,a,.05*r,'Horta %d'%rng.choice((4,5)))
    crown.finish_crown(first)


def pinheiro(name, x, d, h, r, rng):
    """An umbrella pine: a bare, slightly bent trunk that forks high up under a flat, dense crown."""
    f = Frame(name+' • troncos',x,d,chão(x,d),rng.uniform(-50.,50.))
    lean = rng.uniform(.05,.14)*h
    way = [(0.,0.,-.1),(.12*lean,.02*h,.2*h),(.42*lean,.03*h,.4*h),(.8*lean,.0,.58*h)]
    for i,(a,b) in enumerate(zip(way,way[1:])):
        f.tube(a,b,h*(.043-.006*i),'Casca de pinheiro',h*(.037-.006*i),n=8)
    crown = f.child(name='Pinus pinea • '+name)
    first = len(crown.parts.faces)
    count = 15
    for i in range(count):
        a, t = 2.39996*i+rng.uniform(-.2,.2), (i+.12)/count
        q, s = .72*r*sqrt(t), r*rng.uniform(.34,.42)
        u, v, z = lean+q*cos(a), q*sin(a), h*(.9-.17*t**1.3)+rng.uniform(-.015,.015)*h
        if i%2 == 0:
            mid = lean*.9+.45*q*cos(a), .45*q*sin(a), .7*h
            f.tube(way[-1],mid,.019*h,'Casca de pinheiro',.013*h,n=5)
            f.tube(mid,(u,v,z-.2*s),.013*h,'Casca de pinheiro',.006*h,n=4)
        tone, rz = rng.choice((3,4,4,5,5)), .62*s
        crown.lump(u,v,z,.92*s,.92*s,.8*rz,'Pinheiro %d'%max(0,tone-2),rng,n=11,bands=6)
        for j in range(26):
            b = 2*pi*(j+rng.random())/26
            leaf(crown,(u+.84*s*cos(b),v+.84*s*sin(b),z+rng.uniform(-.3,.2)*rz),s*rng.uniform(.16,.27),.055*s,b+rng.uniform(-.7,.7),-rz*rng.uniform(.0,.3),
                 'Pinheiro %d'%max(0,min(6,tone-rng.choice((0,1,1,2)))))
        for j in range(62):
            b, o = 2.39996*j+rng.uniform(-.2,.2), s*sqrt((j+.5)/62)
            w = rz*.74*sqrt(max(0.,1.-(o/s)**2))
            for m in (-1,0,1):
                leaf(crown,(u+o*cos(b),v+o*sin(b),z+w-.05*s),s*rng.uniform(.14,.26),.055*s,b+1.1*m+rng.uniform(-.4,.4),rz*rng.uniform(.12,.42),
                     'Pinheiro %d'%max(0,min(6,tone+round(1.9*w/rz-.8)+rng.choice((-1,0,0,1)))))
    crown.finish_crown(first)


def palmeira(name, x, d, h, rng, size=.9, count=30):
    """A Canary palm: a stout trunk and a round head of arching fronds."""
    f = Frame(name+' • troncos',x,d,chão(x,d))
    lean, side, thick = rng.uniform(0.,.05)*h, rng.uniform(0.,2.*pi), .09*size
    a, b = lean*cos(side), lean*sin(side)
    f.tube((0.,0.,-.05),(0.,0.,.1),thick*1.5,'Casca clara',thick*1.1,8)
    f.tube((0.,0.,.09),(a,b,h),thick*1.1,'Casca clara',thick*.95,8)
    crown = f.child(a,b,h,degrees(rng.uniform(0.,2.*pi)),name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    crown.lump(0.,0.,.01,thick*1.9,thick*1.9,thick*2.1,'Madeira',rng,n=7)
    for i in range(count):
        y = (i+.5)/count                                   # from the oldest frond to the upright heart
        turn = 2.39996*i+rng.uniform(-.14,.14)
        rise, bend = radians(-26.+112.*y**.8+rng.gauss(0.,4.)), radians(78.-24.*y+rng.uniform(-9.,9.))
        length = size*(.84+.26*sin(pi*min(1.,1.1*y)))*rng.uniform(.9,1.08)
        ca, sa = cos(turn), sin(turn)
        q, z, spine, steps = 0., 0., [], 6
        for j in range(steps+1):
            t = j/steps
            e = rise-bend*t**1.3
            spine.append((q,z,e,t))
            q, z = q+length/steps*cos(e-bend*.5/steps), z+length/steps*sin(e-bend*.5/steps)
        tone = 1.+3.4*y+rng.uniform(-.7,.9)
        for (q0,z0,e,t),(q1,z1,_,t1) in zip(spine,spine[1:]):
            w = length*.24*sin(pi*(.14+.8*(t+t1)/2))**.8
            ahead, lift = w*(.5+.75*t), w*(.34*y-.36)
            for s in (-1,1):
                tip = q1+ahead*cos(e)-lift*sin(e), z1+ahead*sin(e)+lift*cos(e)
                p, o = (q0*ca,q0*sa,z0), (q1*ca,q1*sa,z1)
                v = (tip[0]*ca-s*w*sa,tip[0]*sa+s*w*ca,tip[1])
                crown.face((p,o,v) if s > 0 else (o,p,v),'Palmeira %d'%max(0,min(6,int(tone+(.5 if s > 0 else 0.)+.9*t))))
    crown.finish_crown(first)


def moita(x, d, r, rng, family='Oliveira', flor=None, name='matas'):
    """A shrub, some of them in flower."""
    f = Frame('Crown clusters • '+name,x,d,chão(x,d))
    first = len(f.parts.faces)
    for i in range(3):
        a = 2.1*i+rng.random()
        tufo(f,.4*r*cos(a),.4*r*sin(a),.62*r,.66*r,.6*r,family,rng.choice((2,3,3,4)),rng,16,.8)
    if flor is not None:
        for i in range(30):
            a, c = 2.39996*i, rng.uniform(-.1,1.)
            q = r*1.03*sqrt(1.-c*c)
            leaf(f,(q*cos(a),q*sin(a),r*(.45+.8*c)),.2*r,.15*r,a+rng.uniform(-1.,1.),.05*r,'Flor %d'%flor)
    f.finish_crown(first)


def sebe(line, h, w, rng, family='Laranjeira', flor=None):
    """A clipped hedge along a line of points, with flowers if wanted."""
    f = Frame('Clipped hedges • sebes')
    for p,q in zip(line,line[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        n = max(1,round(l/.24))
        for i in range(n):
            t = (i+.5)/n
            x, d = p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])
            f.lump(x,d,chão(x,d)+.48*h,.62*l/n+.05,.6*w,.62*h,'%s %d'%(family,rng.choice((2,3,3,4))),rng,n=7)
            for _ in range(3 if flor is not None else 1):
                f.lump(x+rng.uniform(-.1,.1),d+rng.uniform(-.4,.4)*w,chão(x,d)+h*rng.uniform(.7,1.06),.07,.07,.06,
                       'Flor %d'%flor if flor is not None else '%s %d'%(family,rng.choice((4,5))),rng,n=5,bands=2)


def canteiro(x, d, w, l, tons, rng, turn=0.):
    """A bed of flowers in rows."""
    f = Frame('Terrace flowers • canteiros',x,d,chão(x,d),turn)
    Frame('Canteiros',x,d,chão(x,d),turn).box(0.,0.,.03,w,l,.1,'Terra')
    for j,tone in enumerate(tons):
        v = l*((j+.5)/len(tons)-.5)
        for i in range(max(2,round(w/.15))):
            u = w*((i+.5)/max(2,round(w/.15))-.5)
            f.lump(u,v,.11,.07,.07,.07,'Horta %d'%rng.choice((2,3)),rng,n=5,bands=2)
            f.lump(u+rng.uniform(-.03,.03),v,.18,.06,.06,.05,'Flor %d'%tone,rng,n=5,bands=2)


# --- People and street furniture -------------------------------------------------------------

roupa = 'Branco','Branco','Azul','Vermelho','Amarelo','Verde','Celeste','Rosa','Lilás','Marinho','Laranja','Bege','Cinza'


def pessoa(f, rng, h=.6, chapéu=False):
    h *= rng.uniform(.9,1.08)
    coat = rng.choice(roupa)
    legs, skin = rng.choice(('Marinho','Marinho','Cinza escuro','Bege','Sombra','Azul')), rng.choice(('Pele','Pele','Pele escura','Pele negra'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22 and not chapéu:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    if chapéu:
        f.tube((0.,0.,.94*h),(0.,0.,.955*h),.16*h,'Palha',n=9)
        f.tube((0.,0.,.95*h),(0.,0.,1.02*h),.075*h,'Palha',.06*h,n=7)
    else:
        f.lump(0.,.018*h,.935*h,.072*h,.072*h,.07*h,rng.choice(('Cabelo','Cabelo','Cabelo','Cabelo claro','Cinza')),n=6)


def gente(name, spots, rng, h=.6):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gente • '+name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.62*h
            u, v = x+r*cos(a)+rng.uniform(-.1,.1)*h, d+r*sin(a)+rng.uniform(-.1,.1)*h
            pessoa(f.child(u,v,chão(u,v)+.04,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .68*h)


def candeeiro(f, h=1.5, watts=0.):
    """A park lamp with a lantern."""
    f.tube((0.,0.,-.1),(0.,0.,.14),.05,'Ferro',.035,n=6)
    f.tube((0.,0.,.14),(0.,0.,h),.022,'Ferro',.016,n=5)
    f.tube((0.,0.,h),(0.,0.,h+.15),.05,'Candeeiro',.08,n=6)
    f.tube((0.,0.,h+.15),(0.,0.,h+.24),.1,'Ferro',.015,n=6)
    if watts:
        f.light('Candeeiro',(0.,-.18,h-.08),watts,.08,'ffc583')


def poste(f, h=2.3, watts=0., s=1):
    """A street lamp with an arm over the road."""
    f.tube((0.,0.,-.1),(0.,0.,h),.032,'Zinco',.02,n=6)
    f.tube((0.,0.,h-.02),(0.,-s*.5,h+.08),.015,'Zinco',n=4)
    f.box(0.,-s*.58,h+.08,.09,.26,.035,'Zinco')
    f.box(0.,-s*.58,h+.055,.07,.2,.02,'Candeeiro')
    if watts:
        f.light('Rua',(0.,-s*.58,h-.05),watts,.1,'ffd09a')


def banco(f, k=1.):
    """A slatted park bench, seen from its front."""
    for i in range(3):
        f.box(0.,k*(-.09+.085*i),k*.24,k*.98,k*.065,k*.03,'Madeira')
    for i in range(2):
        f.box(0.,k*.13,k*(.36+.1*i),k*.98,k*.025,k*.075,'Madeira')
    for s in (-1,1):
        f.box(s*k*.38,k*.01,k*.12,k*.04,k*.24,k*.23,'Ferro')
        f.beam((s*k*.38,k*.13,k*.2),(s*k*.38,k*.15,k*.5),k*.035,k*.03,'Ferro')


def sombrinha(f, pano, rng, r=.62, h=1.12):
    """A parasol over a table with chairs, and somebody at it."""
    f.tube((0.,0.,0.),(0.,0.,h+.16),.018,'Alumínio',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.2)],pano if i%2 else 'Branco')
        f.face([(*p,h-.06),(*q,h-.06),(*q,h),(*p,h)],pano)
    f.tube((0.,0.,.36),(0.,0.,.39),.23,'Branco',n=9)
    for a in (.4,2.5,4.5):
        u, v = .42*cos(a), .42*sin(a)
        f.box(u,v,.2,.17,.17,.03,'Alumínio')
        f.box(u*1.2,v*1.2,.3,.05,.17,.22,'Alumínio')
        if rng.random() < .75:
            f.tube((u,v,.2),(u,v,.46),.075,rng.choice(roupa),.06,n=6)
            f.lump(u,v,.53,.05,.05,.06,'Pele',n=6)
            f.lump(u*1.03,v*1.03,.55,.055,.055,.045,'Cabelo',n=6)


def carro(f, l, tinta):
    """A car, nose towards +x."""
    f.box(0.,0.,.16*l,l,.42*l,.14*l,tinta)
    low, top = [(-.42*l,-.2*l),(.27*l,-.2*l),(.27*l,.2*l),(-.42*l,.2*l)], [(-.31*l,-.165*l),(.1*l,-.165*l),(.1*l,.165*l),(-.31*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.23*l),(*low[j],.23*l),(*top[j],.355*l),(*top[i],.355*l)],'Vidro 0')
    f.box(-.105*l,0.,.363*l,.43*l,.35*l,.025*l,tinta)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Borracha',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.18*l,.01*l,.08*l,.045*l,'Candeeiro')
        f.box(-.5*l,s*.14*l,.18*l,.01*l,.08*l,.045*l,'Farolim')


def autocarro(f, l=3.4):
    """A yellow town bus, nose towards +x."""
    f.box(0.,0.,.155*l,l,.215*l,.17*l,'Comboio amarelo')
    f.box(0.,0.,.2*l,l*1.004,.222*l,.085*l,'Comboio vidro')
    for i in range(7):
        f.box((i/6-.5)*.97*l,0.,.2*l,.014*l,.226*l,.087*l,'Comboio amarelo')
    f.box(0.,0.,.255*l,.99*l,.21*l,.03*l,'Branco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.112*l,.045*l),.045*l,'Borracha',n=9)
    for s in (-1,1):
        f.box(.5*l,s*.075*l,.1*l,.01*l,.03*l,.02*l,'Candeeiro')
        f.box(-.5*l,s*.08*l,.1*l,.01*l,.02*l,.03*l,'Farolim')


def ciclista(f, h, rng):
    """A cyclist riding towards +x."""
    for x in (-.32,.32):
        f.tube((x*h,-.012*h,.2*h),(x*h,.012*h,.2*h),.2*h,'Borracha',n=12)
        f.tube((x*h,-.022*h,.2*h),(x*h,.022*h,.2*h),.155*h,'Cinza',n=12)
    f.line([(-.32*h,0.,.2*h),(-.08*h,0.,.55*h),(.26*h,0.,.57*h),(.32*h,0.,.2*h)],.02*h,rng.choice(('Vermelho','Azul','Verde')),n=4)
    for s in (-1,1):
        f.line([(-.1*h,s*.05*h,.68*h),(.1*h,s*.06*h,.52*h),(.02*h,s*.06*h,(.26-.08*s)*h)],.045*h,'Marinho',n=5)
        f.tube((.04*h,s*.09*h,h),(.25*h,s*.1*h,.7*h),.03*h,'Pele',n=4)
    f.tube((-.1*h,0.,.64*h),(.02*h,0.,1.06*h),.1*h,rng.choice(('Branco','Amarelo','Vermelho','Laranja')),.12*h,n=7)
    f.lump(.05*h,0.,1.17*h,.075*h,.07*h,.085*h,'Pele',n=7)
    f.lump(.04*h,0.,1.22*h,.09*h,.08*h,.06*h,rng.choice(('Branco','Vermelho','Amarelo')),n=7)


def merenda(x, d, rng, tela):
    """A picnic on a chequered cloth."""
    f = Frame('Merendas',x,d,chão(x,d)+.05,rng.uniform(-30.,30.))
    ocupados.append((x,d,1.1,.95,0.))
    for i in range(4):
        for j in range(3):
            a, b = -.8+.4*i, -.6+.4*j
            f.face([(a,b,.0),(a+.4,b,.0),(a+.4,b+.4,.0),(a,b+.4,.0)],tela if (i+j)%2 else 'Branco')
    f.box(.1,0.,.12,.32,.2,.2,'Tábuas')
    f.tube((-.3,.1,0.),(-.3,.1,.16),.04,'Verde escuro',.025,n=6)
    for u,v in ((-.75,-.35),(.72,.3),(-.55,.62),(.7,-.5))[:rng.randint(3,4)]:
        g = f.child(u,v,0.,degrees(atan2(v,u))+90.)
        g.tube((0.,0.,.02),(0.,.03,.27),.09,rng.choice(roupa),.08,n=7)
        for s in (-1,1):
            g.line([(s*.05,0.,.05),(s*.09,-.2,.14),(s*.08,-.34,.03)],.035,rng.choice(('Marinho','Bege','Pele')),n=5)
        g.lump(0.,.02,.36,.055,.06,.07,'Pele',n=7)
        g.lump(0.,.035,.39,.062,.062,.055,rng.choice(('Cabelo','Cabelo claro','Cabelo')),n=7)


def cão(f, k, pelo):
    """A dog, nose towards +x."""
    f.lump(0.,0.,.26*k,.24*k,.09*k,.1*k,pelo,n=7,bands=4)
    f.lump(.27*k,0.,.38*k,.09*k,.075*k,.08*k,pelo,n=7,bands=4)
    f.lump(.36*k,0.,.35*k,.06*k,.04*k,.04*k,pelo,n=6,bands=3)
    f.tube((.18*k,0.,.28*k),(.26*k,0.,.38*k),.06*k,pelo,n=5)
    for s in (-1,1):
        f.lump(.23*k,s*.07*k,.4*k,.035*k,.02*k,.07*k,'Sombra',n=5,bands=3)
        for u in (-.15,.15):
            f.tube((u*k,s*.05*k,0.),(u*k,s*.05*k,.22*k),.025*k,pelo,n=4)
    f.tube((-.22*k,0.,.3*k),(-.36*k,0.,.44*k),.02*k,pelo,n=4)


def rodovia(line, half, rng, cars, name='Rua', passeios=(1,1)):
    """A street with pavements, parked and moving cars. passeios says which sides, right and left, have a pavement."""
    f = Frame(name)
    faixa(f,line,-half,half,acima(.05),'Asfalto')
    for s,on in ((1,passeios[0]),(-1,passeios[1])):
        if on:
            lo, hi = (half,half+.6) if s > 0 else (-half-.6,-half)
            faixa(f,line,lo,hi,acima(.1),'Calçada')
            for r in (lo,hi):
                for p,q in zip(line,line[1:]):
                    a, b = ao_lado(p,r), ao_lado(q,r)
                    f.face([(*a,chão(*a)-.06),(*b,chão(*b)-.06),(*b,chão(*b)+.1),(*a,chão(*a)+.1)],'Cantaria clara')
    for i in range(0,len(line)-2,4):
        faixa(f,line[i:i+2],-.03,.03,acima(.062),'Branco')
    for t,side,kind in cars:
        p = line[round(t*(len(line)-1))]
        x, d = ao_lado(p,side*(half-.3) if kind == 'parado' else side*.48*half)
        g = Frame('Carros',x,d,chão(x,d)+.06,degrees(p[2])+(180. if side < 0 else 0.))
        if kind == 'autocarro':
            autocarro(g)
        else:
            carro(g,1.3,rng.choice(('Branco','Branco','Cinza','Cinza escuro','Vermelho','Azul','Marinho','Preto','Bege')))


# --- Houses and blocks -----------------------------------------------------------------------

def roupa_estendida(f, x, d, z, w, h, rng):
    """Washing on a line below a window."""
    f.tube((x-w/2,d-.12,z),(x+w/2,d-.12,z),.005,'Zinco',n=3)
    n = max(2,round(w/.11))
    for i in range(n):
        u, tall = x+w*((i+.5)/n-.5), h*rng.uniform(.6,1.)
        placa(f,u,d-.125,z-tall/2,.78*w/n,tall,rng.choice(('Branco','Branco','Celeste','Vermelho','Amarelo','Rosa','Azul','Lilás')))


def dos_prédios(f, w, l, z, rng, parede, friso, k=1.):
    """A flat roof in use: parapet, lift house, tanks, solar heaters, washing, pots and aerials."""
    f.box(0.,l/2,z+.02,w-.06,l-.06,.05,rng.choice(('Terraço','Terraço','Tela')))
    for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w/2+.03,l/2,.06,l-.12),(w/2-.03,l/2,.06,l-.12)):
        f.box(x,d,z+.12,a,b,.24,parede)
        f.box(x,d,z+.255,a+.03,b+(.03 if b < .1 else -.03),.03,friso)
    parts = max(1,round(w/2.2))
    for i in range(parts):
        c, p = w*((i+.5)/parts-.5), w/parts
        s = rng.choice((-1,1))
        x, d = c+.24*p*s, l*rng.uniform(.6,.7)
        f.box(x,d,z+.33,.62,.8,.62,parede)
        f.box(x,d,z+.66,.72,.9,.05,friso)
        placa(f,x,d-.412,z+.25,.2,.42,'Verde escuro')
        f.tube((x+.2,d,z+.68),(x+.2,d,z+1.35),.012,'Alumínio',n=3)
        for j in range(4):
            f.tube((x+.08,d,z+1.02+.08*j),(x+.32,d,z+1.02+.08*j),.007,'Alumínio',n=3)
        f.box(x-.15,d-.1,z+.74,.02,.02,.14,'Alumínio')
        f.lump(x-.15,d-.16,z+.82,.12,.04,.12,'Branco',n=8,bands=4)
        kind = rng.random()
        u = c-.22*p*s
        if kind < .34:                                     # washing
            y = l*.34
            for q in (-1,1):
                f.tube((u+q*p*.24,y,z),(u+q*p*.24,y,z+.5),.012,'Ferro',n=3)
            f.tube((u-p*.24,y,z+.48),(u+p*.24,y,z+.48),.005,'Ferro',n=3)
            for j in range(5):
                h = .26-.05*(j%3)
                placa(f,u+p*(-.18+.09*j),y-.006,z+.475-h/2,p*.075,h,rng.choice(('Branco','Branco','Celeste','Vermelho','Amarelo','Rosa')))
        elif kind < .62:                                   # solar heaters with their tanks
            for j in (-1,1):
                a = u+j*.3
                f.shape([(a-.2,l*.26,z+.06),(a+.2,l*.26,z+.06),(a+.2,l*.26+.34,z+.32),(a-.2,l*.26+.34,z+.32)],[(0,1,2,3)],'Painel solar')
                f.tube((a-.22,l*.26+.38,z+.36),(a+.22,l*.26+.38,z+.36),.075,'Alumínio',n=8)
        elif kind < .82:                                   # water tanks
            for j in range(2):
                f.tube((u-.2+.42*j,l*.36,z+.04),(u-.2+.42*j,l*.36,z+.4),.16,rng.choice(('Fibrocimento','Celeste','Branco')),.16,9)
        else:                                              # a loft for pigeons
            f.box(u,l*.4,z+.24,.7,.42,.4,'Celeste')
            f.box(u,l*.4,z+.46,.8,.52,.04,'Fibrocimento')
            placa(f,u,l*.4-.212,z+.26,.5,.2,'Sombra')
        for _ in range(3):
            v = c+p*rng.uniform(-.42,.42)
            f.tube((v,.18,z+.04),(v,.18,z+.18),.06,'Telha velha',.08,6)
            f.child(name='Terrace flowers • terraços').lump(v,.18,z+.27,.11,.1,.13,rng.choice(('Oliveira 3','Laranjeira 3','Horta 3','Flor 0')),rng,n=6)


def telhado(f, w, l, z, rise, tone='Telha', over=.12):
    """A tiled hip roof with a pale cornice, its ridge along the longer side."""
    a, b, foot = w/2+over, l/2+over, z-.02
    r, q = max(.03,a-.86*b), max(.03,b-.86*a)
    c = [(-a,-b,foot),(a,-b,foot),(a,b,foot),(-a,b,foot)]
    if w >= l:
        e, o = (-r,0.,z+rise), (r,0.,z+rise)
        faces = [c[0],c[1],o,e],[c[2],c[3],e,o],[c[1],c[2],o],[c[3],c[0],e]
    else:
        e, o = (0.,-q,z+rise), (0.,q,z+rise)
        faces = [c[1],c[2],o,e],[c[3],c[0],e,o],[c[0],c[1],e],[c[2],c[3],o]
    for face in faces:
        f.face(face,tone)
    f.tube(e,o,.045,'Telha velha',n=5)
    f.box(0.,0.,z-.06,2*a-.04,2*b-.04,.07,'Cantaria clara')


def varanda(f, x, d, z, p, s, friso, rng, pano):
    """One balcony of a block: open below an awning, or glazed in by its owners."""
    f.box(x,-.19*s+d,z+.05*s,.98*p,.4*s,.08*s,friso)
    placa(f,x,d-.008,z+.5*s,.84*p,.82*s,vidro(rng))
    kind = rng.random()
    if kind < .42:
        f.box(x,d-.19*s,z+.24*s,.96*p,.38*s,.32*s,friso)
        f.box(x,d-.19*s,z+.66*s,.95*p,.37*s,.54*s,rng.choice(vidros[:3]))
        for i in range(5):
            f.box(x+.95*p*(i/4-.5),d-.375*s,z+.66*s,.035*s,.03*s,.54*s,'Branco')
        f.box(x,d-.19*s,z+.955*s,.98*p,.41*s,.06*s,'Branco')
        return
    f.box(x,d-.37*s,z+.22*s,.965*p,.045*s,.3*s,friso)
    f.box(x,d-.37*s,z+.42*s,.965*p,.03*s,.03*s,'Alumínio')
    for q in (-1,1):
        f.box(x+q*.47*p,d-.2*s,z+.22*s,.045*s,.36*s,.3*s,friso)
    if kind < .7:
        toldo(f,x,d-.02,z+.99*s,.96*p,rng.choice((.46,.5,.34))*s,rng.choice((.2,.3,.36))*s,pano if rng.random() < .85 else rng.choice(('Bege','Azul','Laranja','Branco')))
    elif kind < .88:
        roupa_estendida(f,x,d-.32*s,z+.78*s,.8*p,.34*s,rng)
    if rng.random() < .3:
        g = f.child(name='Terrace flowers • varandas')
        for q in (-.3,0.,.3):
            g.lump(x+q*p,d-.4*s,z+.42*s,.07,.05,.06,'Flor %d'%rng.choice((0,0,1,4)),rng,n=5,bands=2)


def prédio(f, w, l, n, rng, s=.6, parede='Reboco creme', friso='Reboco branco', lojas=True, telha=False, pano='Verde', azulejo=None, empena=(1,1), fine=True):
    """A block of flats: shops, balconies that are half glazed in, windows with roller blinds, washing and air conditioners.

    azulejo clads the bays beside the balconies in tiles. empena says which ends, left and right, have windows.
    """
    low = (1.05 if lojas else .4)*s
    top = low+n*s
    f.box(0.,l/2,top/2-.5,w,l,top+1.,parede)
    m = max(3,3*round(w/(3.4*s)))
    p = w/m
    for i in range(m if lojas else 0):                     # shops and doorways
        x = w*((i+.5)/m-.5)
        if i%6 == 4:
            placa(f,x,-.012,.45*s,.62*p,.88*s,'Cantaria')
            placa(f,x,-.02,.42*s,.4*p,.8*s,vidros[3])
            f.box(x,-.12*s,.94*s,.9*p,.36*s,.07*s,'Betão')
            continue
        placa(f,x,-.012,.42*s,.86*p,.7*s,vidro(rng,True))
        f.box(x,-.03,.86*s,.9*p,.06,.17*s,rng.choice(('Vermelho','Azul','Verde','Branco','Amarelo','Cinza escuro','Laranja')))
        if fine and rng.random() < .5:
            toldo(f,x,-.06,.8*s,.88*p,.6*s,.2*s,rng.choice(('Vermelho','Verde','Bege','Azul','Laranja')))
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.08*s,friso)
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                varanda(f,x,0.,z,p,s,friso,rng,pano)
                continue
            if azulejo:
                placa(f,x,-.012,z+.52*s,.96*p,.88*s,azulejo)
            placa(f,x,-.022,z+.53*s,.56*p,.62*s,'Cantaria clara')
            placa(f,x,-.03,z+.53*s,.46*p,.52*s,vidro(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.038,z+.79*s-shut/2,.46*p,shut,'Estore')
            if fine and rng.random() < .16:
                f.box(x+.1*p,-.1*s,z+.13*s,.3*p,.16*s,.17*s,'Branco')
            elif fine and rng.random() < .16:
                roupa_estendida(f,x,-.02,z+.2*s,.6*p,.3*s,rng)
    for q,on in ((-1,empena[0]),(1,empena[1])):
        if on:
            g = f.child(q*w/2,l/2,0.,90.*q)
            for j in range(n):
                for x in (-.24*l,.22*l):
                    placa(g,x,-.02,low+(j+.55)*s,.32*s,.46*s,'Cantaria clara')
                    placa(g,x,-.028,low+(j+.55)*s,.24*s,.38*s,vidro(rng))
    if telha:
        telhado(f.child(0.,l/2),w,l,top+.04,.16*l,rng.choice(('Telha','Telha velha')))
        for i in range(max(2,round(w/2.6))):
            x = w*((i+.5)/max(2,round(w/2.6))-.5)
            f.box(x,.62*l,top+.3,.34,.3,.62,parede)
            f.box(x,.62*l,top+.63,.42,.38,.04,'Telha')
    else:
        dos_prédios(f,w,l,top,rng,parede,friso)
    return top


def casa(f, w, l, n, rng, s=.62, parede='Reboco branco', cor='Azul', telha='Telha'):
    """A house of the old village: limewash with a band of colour, stone frames, a tiled roof."""
    h, m = s*n+.12, max(2,round(w/.78))
    f.box(0.,l/2,h/2-.4,w,l,h+.8,parede)
    f.box(0.,-.012,.02,w+.02,.04,.42,cor)
    for x in (-1,1):
        f.box(x*(w/2-.05),-.012,h/2,.12,.04,h,cor)
    for j in range(n):
        for i in range(m):
            x, z = w*((i+.5)/m-.5), .1+s*j
            door = j == 0 and i%2 == 0
            tall = .8*s if door or (j and rng.random() < .3) else .52*s
            base = z if door or tall > .6*s else z+.22*s
            placa(f,x,-.02,base+tall/2,.42,tall+.09,'Cantaria clara')
            placa(f,x,-.028,base+tall/2,.31,tall,rng.choice(('Verde','Vermelho','Madeira')) if door else vidro(rng))
            if not door:
                f.box(x,-.036,base+tall/2,.025,.012,tall,'Branco')
            if j and tall > .6*s:
                f.box(x,-.1,z+.0,.5,.2,.04,'Cantaria')
                f.box(x,-.19,z+.27,.5,.018,.018,'Ferro')
                for k in range(6):
                    f.box(x-.225+.09*k,-.19,z+.15,.012,.012,.24,'Ferro')
            elif j and rng.random() < .3:
                roupa_estendida(f,x,-.02,base-.03,.46,.22,rng)
            elif not door and rng.random() < .4:
                f.child(name='Terrace flowers • janelas').lump(x,-.06,base-.0,.16,.05,.06,'Flor %d'%rng.choice((0,0,1,4)),rng,n=6)
    f.box(0.,l/2,h+.02,w+.06,l+.2,.08,'Cantaria clara')
    rise, e = .19*l, .14
    for d,way in ((-e,1),(l+e,-1)):
        f.face([(-w/2-.03,d,h+.04),(w/2+.03,d,h+.04),(w/2+.03,l/2,h+.04+rise),(-w/2-.03,l/2,h+.04+rise)][::way],telha)
    for q in (-1,1):
        x = q*w/2
        f.face([(x,0.,h),(x,l,h),(x,l/2,h+.02+rise)][::q],parede)
    f.tube((-w/2-.03,l/2,h+.05+rise),(w/2+.03,l/2,h+.05+rise),.04,'Telha velha',n=5)
    x = w*rng.uniform(-.3,.3)
    f.box(x,.66*l,h+rise+.1,.26,.2,.42,parede)
    f.box(x,.66*l,h+rise+.33,.32,.26,.04,'Telha')
    return h+rise


# --- The allotments ----------------------------------------------------------------------------------

culturas = 'alface','galega','tomate','feijão','batata','abóbora','milho','flores','alface','tomate','galega','pousio','batata'


def talhão(f, w, l, kind, rng):
    """A bed of w x l metres, its rows along x, the front at d = 0."""
    g = f.child(name='Terrace flowers • hortas')
    f.box(0.,.5*l,-.02,w,l,.1,'Terra')
    step = dict(alface=.24,galega=.42,tomate=.46,feijão=.5,batata=.34,abóbora=.55,milho=.3,flores=.26,pousio=.22)[kind]
    n = max(1,int((l-.08)/step))
    for j in range(n):
        d = step*(j+.5)+.5*(l-n*step)
        f.shape([(-.5*w+.05,d-.08,.028),(.5*w-.05,d-.08,.028),(.5*w-.05,d+.08,.028),(-.5*w+.05,d+.08,.028),(-.5*w+.05,d,.08),(.5*w-.05,d,.08)],
                [(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)],'Terra')
        if kind == 'pousio':
            continue
        if kind in ('tomate','feijão'):                    # climbers on canes
            tall = .5 if kind == 'tomate' else .72
            m = max(2,round(w/.32))
            for i in range(m+1):
                x = (i/m-.5)*(w-.16)
                for s in (-1,1):
                    f.tube((x,d+s*.11,.03),(x,d-s*.02,tall+.07),.009,'Cana',n=3)
            f.tube((-.5*w+.06,d,tall),(.5*w-.06,d,tall),.009,'Cana',n=3)
            for i in range(round(w/.2)):
                x = (i+.5)*.2-.5*w
                for z in (.16,.36) if kind == 'tomate' else (.16,.36,.56):
                    g.lump(x+rng.uniform(-.03,.03),d+rng.uniform(-.03,.03),z,.12,.1,.12,'Horta %d'%rng.choice((1,2,2,3)),rng,n=5,bands=3)
                if kind == 'tomate' and rng.random() < .7:
                    g.lump(x,d-.1,rng.uniform(.14,.4),.036,.036,.036,'Flor 0',n=5,bands=2)
            continue
        gap = dict(alface=.22,galega=.34,batata=.24,abóbora=.42,milho=.2,flores=.18)[kind]
        for i in range(int((w-.12)/gap)):
            x = (i+.5)*gap-.5*int((w-.12)/gap)*gap+rng.uniform(-.02,.02)
            if kind == 'alface':
                g.lump(x,d,.12,.085,.085,.07,('Horta 5','Horta 4','Horta 6')[(j//2)%3] if j%3 else 'Couve 4',rng,n=6,bands=2)
            elif kind == 'galega':                         # the tall kale of caldo verde
                tall = rng.uniform(.3,.46)
                g.tube((x,d,.05),(x,d,tall),.016,'Couve 5',.014,4)
                for k in range(8):
                    leaf(g,(x,d,tall-.02*k),.19,.075,2.4*k+rng.random(),.07-.022*k,'Couve %d'%rng.choice((2,3,3,4,5)))
            elif kind == 'batata':
                for k in range(3):
                    g.lump(x+.07*cos(2.1*k),d+.06*sin(2.1*k),.13,.08,.075,.07,'Horta %d'%rng.choice((2,3,3,4)),rng,n=5,bands=2)
            elif kind == 'abóbora':
                for k in range(3):
                    leaf(g,(x,d,.09),.24,.13,2.1*k+rng.random(),.07,'Horta %d'%rng.choice((2,3,4)))
                g.lump(x,d+rng.uniform(-.1,.1),.11,.13,.12,.07,'Horta %d'%rng.choice((2,3)),rng,n=6,bands=2)
                if rng.random() < .4:
                    g.lump(x,d-.17,.13,.1,.1,.075,'Laranja',n=8,bands=3)
            elif kind == 'milho':
                g.tube((x,d,.03),(x,d,.62),.014,'Horta 4',.007,3)
                for k in range(5):
                    leaf(g,(x,d,.14+.1*k),.26,.036,2.4*k+rng.random(),.07,'Horta %d'%rng.choice((3,4,5)))
                g.lump(x,d,.66,.02,.02,.07,'Horta 6',n=4,bands=2)
            else:
                g.lump(x,d,.13,.065,.065,.08,'Horta %d'%rng.choice((2,3)),rng,n=5,bands=2)
                g.lump(x,d,.23,.055,.055,.045,'Flor %d'%((j*2)%7),rng,n=5,bands=2)


def tanque(f, w=1.1, l=.8, h=.34):
    """A square water tank with a pipe."""
    for x,d,a,b in ((0.,0.,w,.08),(0.,l,w,.08),(-.5*w+.04,.5*l,.08,l-.08),(.5*w-.04,.5*l,.08,l-.08)):
        f.box(x,d,.5*h-.06,a,b,h+.12,'Betão')
    f.child(name='Tanques • água').face([(-.5*w+.07,.03,h-.06),(.5*w-.07,.03,h-.06),(.5*w-.07,l-.03,h-.06),(-.5*w+.07,l-.03,h-.06)],'Fjord')
    f.line([(.5*w-.12,l+.04,0.),(.5*w-.12,l+.04,h+.16),(.5*w-.12,l-.14,h+.16)],.018,'Zinco',n=4)


def barracão(f, rng, w=1.3, l=1.,):
    """A tool shed made of what was at hand, below a sheet of corrugated roofing."""
    h = .74
    walls = rng.choice((('Madeira velha','Madeira'),('Fibrocimento','Verde'),('Tábuas','Celeste'),('Reboco branco','Verde escuro')))
    f.shape([(-.5*w,0.,-.08),(.5*w,0.,-.08),(.5*w,l,-.08),(-.5*w,l,-.08),(-.5*w,0.,h),(.5*w,0.,h),(.5*w,l,h+.18),(-.5*w,l,h+.18)],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],walls[0])
    f.box(-.18*w,-.014,.3,.34,.03,.6,walls[1])
    f.box(.24*w,-.014,.42,.28,.03,.22,vidro(rng))
    for i in range(9):
        a, b = (i/9-.5)*(w+.2), ((i+1)/9-.5)*(w+.2)
        m = .5*(a+b)
        f.shape([(a,-.14,h),(m,-.14,h+.035),(b,-.14,h),(b,l+.08,h+.22),(m,l+.08,h+.255),(a,l+.08,h+.22)],[(0,1,4,5),(1,2,3,4)],'Fibrocimento' if i%4 else 'Zinco')
    f.tube((.5*w+.16,.14,-.04),(.5*w+.16,.14,.34),.12,rng.choice(('Azul','Madeira','Zinco')),.12,9)


def latada(f, w, l, rng):
    """Vines on a frame over a table."""
    for x in (-.5*w,.5*w):
        for d in (0.,l):
            f.tube((x,d,-.05),(x,d,.86),.028,'Madeira velha',n=5)
    for d in (0.,.25*l,.5*l,.75*l,l):
        f.tube((-.5*w-.08,d,.87),(.5*w+.08,d,.87),.018,'Madeira velha',n=4)
    g = f.child(name='Crown clusters • latadas')
    first = len(g.parts.faces)
    for i in range(70):
        x, d = rng.uniform(-.55,.55)*w, rng.uniform(-.1,1.1)*l
        for k in range(3):
            leaf(g,(x,d,.9+rng.uniform(-.05,.1)),.22,.09,2.1*k+rng.random(),rng.uniform(-.08,.05),'Horta %d'%rng.choice((2,3,3,4,5)))
    for i in range(9):
        g.lump(rng.uniform(-.45,.45)*w,rng.uniform(0.,.8)*l,.76,.045,.045,.08,'Flor 6',rng,n=5,bands=3)
    g.finish_crown(first)
    for i in range(7):                                     # a string of bulbs
        f.lump((i/6-.5)*w,-.02,.8-.09*sin(pi*i/6),.03,.03,.04,'Candeeiro',n=6,bands=3)
    f.light('Latadas',(0.,.1*l,.66),5.,.08,'ffc070')
    f.box(0.,.5*l,.36,.6*w,.36,.04,'Tábuas')
    for s in (-1,1):
        f.box(0.,.5*l+.34*s,.22,.6*w,.14,.035,'Tábuas')
        f.box(s*.22*w,.5*l,.17,.05,.3,.34,'Madeira')


def canas(f, a, b, h, rng):
    """A reed fence between two points, uneven at the top."""
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.13))
    turn, w = degrees(atan2(b[1]-a[1],b[0]-a[0])), hypot(b[0]-a[0],b[1]-a[1])/n
    for i in range(n):
        t, tall = (i+.5)/n, h*rng.uniform(.88,1.12)
        f.child(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2],turn).box(0.,0.,.5*tall-.04,w*.94,.02,tall+.08,rng.choice(('Cana','Cana','Tábuas')))


def hortas(rng):
    """The kitchen gardens on their terraces beside the railway: walls, beds, sheds, tanks, reed fences and fruit trees."""
    f, h = Frame('Worked earth'), Frame('Hortas')
    n = 0
    for k,(a,b,z) in enumerate(socalcos):
        line = [p for p in via if p[1] > -76. and bool(na_horta(*ao_lado(p,.5*(a+b)),.2))]
        below = lambda x,d: (socalcos[k-1][2] if k else float(relevo([x],[d])[0]))-.12
        faixa(f,line,b-.02,a-.44,z,'Terra clara')
        faixa(f,line,a-.46,a-.1,z+.012,'Saibro')
        muro(h,line,a,below,z+.05,.2,'Pedra seca')
        i = 4+3*(k%2)
        while i < len(line)-9:
            w = rng.uniform(2.1,3.1)
            c = line[min(len(line)-1,i+round(.5*w/.3))]
            i += round(w/.3)
            if i >= len(line):
                break
            x, d = ao_lado(c,a-.55)
            u, v = lens.see(x,d,z)
            if abs(u) > 24.5 or v > 1.2:
                continue
            g, room = h.child(x,d,z,degrees(c[2])), a-b-.72
            n += 1
            crop = culturas[(5*n+k)%len(culturas)]
            if n%7 == 3:
                barracão(g.child(-.5*w+.8,.7),rng)
                talhão(g.child(.72,0.),w-1.66,room,crop,rng)
            elif n%7 == 5:
                tanque(g.child(-.5*w+.7,.5))
                talhão(g.child(.62,0.),w-1.5,room,crop,rng)
            elif n%11 == 7:
                latada(g.child(0.,.2),w-.7,room-.5,rng)
            else:
                talhão(g,w-.26,room,crop,rng)
            if n%2 == 0:
                e = ao_lado(line[min(len(line)-1,i)],a-.6), ao_lado(line[min(len(line)-1,i)],b+.1)
                canas(h,(*e[0],z),(*e[1],z),.52,rng)
            if n%5 == 1:
                p = ao_lado(line[min(len(line)-1,i)],b+.4)
                family, fruit = rng.choice((('Laranjeira','Laranja'),('Oliveira',None),('Laranjeira','Amarelo'),('Plátano',None)))
                árvore('fruteiras',*p,rng.uniform(1.3,1.7),rng.uniform(.6,.78),family,rng,6,z=z,fruta=fruit)
            if n%6 == 2:
                p = ao_lado(c,a-.3)
                pessoa(Frame('Gente • hortas',*p,z+.02,rng.uniform(0.,360.)),rng,.6,True)


# --- The park --------------------------------------------------------------------------------------

trilhos = []


def livre(x, d, m=.3):
    """Whether a point lies at least m metres beside every path laid so far."""
    return all(min(hypot(p[0]-x,p[1]-d) for p in line) > r+m for line,r in trilhos)


def caminho(name, line, w, mat, lift=.035, o=0.):
    """A path laid over the ground along a sampled line."""
    f = Frame(name)
    trilhos.append((line,.5*w+abs(o)))
    edges = [[ao_lado(p,o+k*w) for k in (-.5,0.,.5)] for p in line]
    for a,b in zip(edges,edges[1:]):
        for i in (0,1):
            f.face([(*q,chão(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])],mat)
        for i,way in ((0,-1),(2,1)):
            f.face([(*a[i],chão(*a[i])-.14),(*b[i],chão(*b[i])-.14),(*b[i],chão(*b[i])+lift),(*a[i],chão(*a[i])+lift)][::way],'Cantaria')


def pato(f, k, branco=False):
    """A duck on the water: a mallard, or a white one."""
    a = 'Branco' if branco else 'Cinza'
    f.lump(0.,0.,.06*k,.22*k,.12*k,.1*k,a,n=8,bands=4)
    f.lump(-.17*k,0.,.1*k,.1*k,.07*k,.05*k,a if branco else 'Preto',n=6)
    if not branco:
        f.lump(.12*k,0.,.07*k,.1*k,.105*k,.09*k,'Madeira',n=7)
    f.tube((.16*k,0.,.1*k),(.2*k,0.,.24*k),.045*k,a if branco else 'Pato',n=6)
    f.lump(.21*k,0.,.27*k,.07*k,.055*k,.055*k,a if branco else 'Pato',n=7)
    f.box(.29*k,0.,.26*k,.08*k,.05*k,.02*k,'Bico')


def jato(f, h, reach, n, rng, r, a0=0., fan=2*pi):
    """A jet: strands that rise together, bend over and fall as drops."""
    for i in range(n):
        a, k, w, o = a0+fan*(((i*.618)%1.)-.5), rng.uniform(.8,1.), reach*rng.uniform(.75,1.15), r*rng.uniform(1.,4.)
        def at(t):
            return (o+w*t)*cos(a), (o+w*t)*sin(a), 4.*k*h*t*(1.-t)+.3*o
        ts = (0.,.1,.2,.3,.4,.5,.58,.66)
        for p,q in zip(ts,ts[1:]):
            f.tube(at(p),at(q),r*(1.-.5*p),'Espuma',r*(1.-.5*q),n=4)
        for j in range(8):
            t = .66+.34*(j+rng.random())/8
            x, y, z = at(t)
            f.lump(x+rng.gauss(0.,.35*r),y+rng.gauss(0.,.35*r),z,.75*r,.75*r,r*rng.uniform(1.2,2.6),'Espuma',n=4,bands=2)


def parque(rng):
    """The round lake and its rim, the paths, the kiosk, the court and the people."""
    x0, d0, r0 = lago
    f = Frame('Lago')
    n = 56
    ring = lambda r,z: [(x0+r*cos(2*pi*i/n),d0+r*sin(2*pi*i/n),z) for i in range(n)]
    def anel(a, b, z, mat):
        p, q = ring(a,z), ring(b,z)
        for i in range(n):
            j = (i+1)%n
            f.face([p[i],q[i],q[j],p[j]],mat)
    for a,b,z,mat in ((r0,r0+.42,.5,'Cantaria clara'),(r0+.42,r0+.6,.375,'Basalto'),(r0+.6,r0+1.5,.375,'Calçada'),(r0+1.5,r0+1.62,.375,'Basalto'),(r0+1.62,r0+2.2,.375,'Calçada')):
        anel(a,b,z,mat)
    for r,lo,hi,s in ((r0,-.05,.5,-1),(r0+.42,.36,.5,1),(r0+2.2,.25,.375,1)):
        p, q = ring(r,lo), ring(r,hi)
        for i in range(n):
            j = (i+1)%n
            f.face([p[i],p[j],q[j],q[i]][::s],'Cantaria')
    for i in range(28):                                    # a wave of black stones, as in the squares of Lisbon
        a, b = 2*pi*i/28, 2*pi*(i+.5)/28
        for t,s in ((a,1),(b,-1)):
            c = r0+1.05
            pts = [(x0+(c+q)*cos(t+u),d0+(c+q)*sin(t+u),.384) for q,u in ((-.3*s,.0),(.0,.052),(.3*s,.0),(0.,-.052))]
            f.face(pts[::s],'Basalto')
    g = Frame('Repuxos',x0,d0,.1)
    for share,reach,m in ((1.,.045,14),(.8,.085,16),(.54,.13,14)):
        jato(g,share*repuxos[0][2],reach*repuxos[0][2],m,rng,.018)
    g.tube((0.,0.,-.05),(0.,0.,.1),.1,'Zinco',n=8)
    g.light('Repuxos',(0.,-.8,.2),16.,.12,'cfe6ff',(0.,0.,1.8))
    for a in (.6,2.7):
        g.light('Repuxos',(1.9*cos(a),-1.9*sin(a),.3),7.,.1,'bfdcff')
    for x,d,h in repuxos[1:]:
        jato(Frame('Repuxos',x,d,.1),h,1.5,5,rng,.014,atan2(d0-d,x0-x),.1)
    p = Frame('Patos')
    for x,d,m,branco in ((-2.9,-1.2,4,0),(2.7,1.9,3,1),(1.6,-3.2,4,0),(-1.8,3.2,3,0)):
        for i in range(m):
            pato(p.child(x0+x+.5*i+rng.uniform(-.1,.1),d0+d+.36*(i%2)+rng.uniform(-.1,.1),.1,rng.uniform(-40.,40.)+(180. if x > 0. else 0.)),1.15,branco and i != 1)
    passeio = [(p[0]+3.4*p_[0],p[1]+3.4*p_[1]) for p in via[::9] if -76. < p[1] < -13. for p_ in ((sin(p[2]),-cos(p[2])),)]
    praça = curva([(-1.4,-15.6),(1.6,-15.8),(6.6,-17.4),(11.4,-20.4),(14.4,-24.6)],.5)
    caminho('Passeios',curva(passeio,.5),1.3,'Calçada',.03)
    caminho('Passeios',praça,1.5,'Calçada',.04)
    caminho('Passeios',curva([(3.6,-23.9),(3.2,-20.),(1.8,-15.8)],.5),1.2,'Calçada',.05)
    caminho('Passeios',curva([(10.9,-32.),(15.,-33.4),(19.6,-33.8),(26.,-35.)],.5),1.3,'Calçada',.05)
    caminho('Passeios',curva([(1.6,-38.),(.4,-42.6),(1.8,-48.),(7.4,-51.6),(14.6,-52.4),(26.,-51.)],.5),1.3,'Calçada',.05)
    caminho('Passeios',curva([(1.8,-48.),(-1.4,-54.),(-2.6,-62.),(-2.6,-76.)],.5),1.3,'Calçada',.04)
    sebe([(p[0]+2.55*p_[0],p[1]+2.55*p_[1]) for p in via[::4] if -76. < p[1] < -7. for p_ in ((sin(p[2]),-cos(p[2])),)],.5,.4,rng,'Laranjeira',6)
    for x,d,h,r in jacarandás:
        jacarandá('jacarandás do parque',x,d,h,r,rng)
    for i in range(12):
        t = 2*pi*(i+.5)/12
        candeeiro(Frame('Candeeiros',x0+(r0+2.5)*cos(t),d0+(r0+2.5)*sin(t),.36),1.6,12. if i%2 else 0.)
    for i in range(8):
        t = 2*pi*i/8+.2
        banco(Frame('Bancos',x0+(r0+2.)*cos(t),d0+(r0+2.)*sin(t),.375,degrees(t)-90.),1.05)
    for k in (0,2,3):
        t = pi/4+pi/2*k
        canteiro(x0+(r0+3.6)*cos(t),d0+(r0+3.6)*sin(t),2.2,.7,((4,0,3),(6,3,1),(0,4,5),(1,6,3))[k],rng,degrees(t)+90.)
    quiosque(rng,.5,-17.7)
    canteiro(5.6,-12.4,2.6,.7,(6,3,1),rng,-24.)
    c = Frame('Campo de jogos',12.8,-43.8,chão(12.8,-43.8)+.02,-16.)
    c.box(0.,1.8,.0,6.6,4.2,.1,'Betão')
    campo(6.2,3.8).assenta(c.child(0.,-.1),lambda u,v: (u,v,.064))
    for s in (-1,1):
        b = c.child(s*3.1,1.8,.06,90.*s)
        b.tube((0.,0.,0.),(0.,0.,1.15),.035,'Zinco',n=6)
        b.beam((0.,0.,1.1),(0.,.34,1.22),.04,.04,'Zinco')
        b.box(0.,.36,1.3,.62,.03,.42,'Branco')
        b.tube((0.,.5,1.16),(0.,.5,1.18),.12,'Vermelho',n=9)
    for u,v in ((-1.7,1.2),(-.7,2.5),(.4,1.5),(1.3,2.7),(2.,1.1),(-2.4,2.6)):
        pessoa(c.child(u,v,.07,rng.uniform(0.,360.)),rng,.58)
    spots = [(x0+(r0+q)*cos(t),d0+(r0+q)*sin(t),m) for t,q,m in ((.5,1.2,2),(1.1,1.4,3),(1.9,1.1,2),(2.5,1.3,1),(3.3,1.2,2),(4.1,1.4,2),(4.7,1.,3),(5.3,1.3,2),(5.9,1.2,2))]
    gente('parque',spots+[(-1.6,-26.,2),(-3.4,-31.,1),(-3.6,-44.,2),(1.2,-46.,2),(8.,-51.4,3),(16.4,-52.2,2),(-1.7,-56.,2),(16.8,-33.6,2),(-2.7,-36.,1),(4.4,-16.6,2),(8.4,-18.2,3),(2.6,-18.8,2)],rng,.6)
    for x,d,h,r in ((17.2,-49.4,5.4,2.7),(17.4,-58.6,5.6,2.8),(20.6,-43.,5.,2.5)):
        pinheiro('pinheiros',x,d,h,r,rng)
    for x,d,h in ((16.2,-37.6,2.7),(18.6,-29.6,2.5),(.2,-24.6,2.2),(8.2,-46.6,2.6)):
        palmeira('palmeiras',x,d,h,rng,1.15)
    for x,d,r,flor in ((10.8,-37.6,.55,0),(12.,-37.,.5,3),(-1.2,-20.6,.45,1),(12.4,-28.,.5,6),(5.4,-46.2,.55,1),(6.5,-46.8,.5,3),(10.2,-55.4,.6,6),(17.6,-54.6,.6,0),(9.4,-37.9,.5,4),(15.6,-47.6,.5,5),(11.4,-48.6,.5,1),
                       (3.6,-56.6,.6,5),(-4.4,-60.4,.6,6),(20.4,-31.4,.55,1)):
        moita(x,d,r,rng,'Laranjeira',flor)
    for x,d,tela in ((4.5,-43.4,'Vermelho'),(5.8,-54.8,'Azul'),(13.4,-55.2,'Verde')):
        merenda(x,d,rng,tela)
    p = min(via,key=lambda p: abs(p[1]+45.6))
    for x,d,turn in ((*ao_lado(p,3.5),degrees(p[2])),(10.4,-52.,-6.)):
        ciclista(Frame('Gente • bicicletas',x,d,chão(x,d)+.05,turn),.62,rng)
    for x,d,turn,pelo in ((-.2,-55.4,60.,'Madeira'),(7.2,-50.6,170.,'Branco'),(9.6,-20.6,150.,'Sombra')):
        cão(Frame('Gente • cães',x,d,chão(x,d)+.05,turn),.8,pelo)


def vago(x, d):
    """Whether grass grows at a point: no path, rail, bed, lake, street or house there."""
    s, b = float(lado(x,d)), (x-eixo[0])*-sin(eixo[2])+(d-eixo[1])*cos(eixo[2])
    return (b < -.5 and (s > 2.9 or -3.2 < s < -2.4 or s < -3.4) and not na_horta(x,d,-.6) and livre(x,d,.12)
            and hypot(x-lago[0],d-lago[1]) > lago[2]+2.5 and hypot(x-.5,d+17.7) > 2.7 and min(hypot(p[0]-x,p[1]-d) for p in estrada) > 1.9
            and all(abs((x-u)*cos(t)+(d-v)*sin(t)) > a or abs((d-v)*cos(t)-(x-u)*sin(t)) > c for u,v,a,c,t in ocupados))


def ervas(rng):
    """Tufts of long grass, poppies and daisies on the lawns."""
    f, g = Frame('Crown clusters • ervas'), Frame('Terrace flowers • papoilas')
    manchas = [(rng.uniform(-3.,18.),rng.uniform(-60.,-37.),rng.choice((0,0,3,3,4,6))) for _ in range(30)]+[
               (rng.uniform(-19.,-9.),rng.uniform(-3.,8.),rng.choice((0,0,3,4))) for _ in range(12)]
    for i in range(3400):
        if i%3:
            x, d, tone = manchas[i%len(manchas)]
            x, d = x+rng.gauss(0.,.9), d+rng.gauss(0.,.7)
        else:
            tone = 3
            if i%2:
                x, d = rng.uniform(-4.,18.), rng.uniform(-62.,-12.)
            else:
                p = via[rng.randrange(20,200)]
                x, d = ao_lado(p,rng.uniform(-3.3,-2.4)) if i%4 else (rng.uniform(-20.,-8.),rng.uniform(-4.,9.))
        if not vago(x,d):
            continue
        z, h, first = chão(x,d), rng.uniform(.09,.22), len(f.parts.faces)
        for k in range(6):
            a = 2.4*k+rng.random()
            f.face([(x+.02*cos(a+1.6),d+.02*sin(a+1.6),z-.03),(x-.02*cos(a+1.6),d-.02*sin(a+1.6),z-.03),
                    (x+.55*h*cos(a),d+.55*h*sin(a),z+h*rng.uniform(.7,1.2))],rng.choice(('Plátano 3','Plátano 4','Plátano 5','Horta 4','Horta 5')))
        f.finish_crown(first)
        if i%3 and i%2:
            g.lump(x,d,z+1.1*h,.05,.05,.04,'Flor %d'%tone,rng,n=5,bands=2)


def quiosque(rng, x, d):
    """A green kiosk with its tables."""
    z = chão(x,d)
    Frame('Passeios',x,d,z).tube((0.,0.,-.5),(0.,0.,.06),2.5,'Calçada',n=30)
    f = Frame('Quiosque',x,d,z+.06,-6.)
    for k in range(8):
        a = 2*pi*(k+.5)/8
        g = f.child(.62*cos(a),.62*sin(a),0.,degrees(a)+90.)
        g.box(0.,.02,.28,.5,.05,.56,'Verde escuro')
        placa(g,0.,.0,.78,.44,.42,vidros[4])
        g.box(.25,.02,.55,.05,.06,1.1,'Verde')
    for (r,z0),(q,z1) in zip(((.95,1.08),(.9,1.12),(.4,1.42)),((.9,1.12),(.4,1.42),(.08,1.66))):
        f.tube((0.,0.,z0),(0.,0.,z1),r,'Verde escuro',q,n=8)
    f.lump(0.,0.,1.7,.06,.06,.09,'Zinco',n=6)
    for i,a in enumerate((-2.7,-1.9,-1.1,-.3,.5,2.9)):
        sombrinha(f.child(1.72*cos(a),1.72*sin(a),0.,40.*i),('Vermelho','Amarelo','Verde')[i%3],rng)
    f.light('Quiosque',(0.,-1.,.95),9.,.15,'ffd49a')


# --- The horizon -------------------------------------------------------------------------------------

def moinho():
    """A Portuguese tower mill: a whitewashed cylinder, a cap that turns, and four sails of canvas."""
    b = city_parts()
    lathe(b,0.,0.,[(-.4,.86),(.16,.86)],'5b83ad',22)
    lathe(b,0.,0.,[(.16,.85),(1.7,.72)],'f6f1e6',22)
    lathe(b,0.,0.,[(1.66,.8),(1.74,.8),(2.42,.05)],'5d4a40',22)
    b.block(0.,-.8,.36,.34,.14,.72,'5b83ad')
    b.block(.42,-.66,1.15,.2,.12,.24,'honey')
    b.block(-.4,-.66,.95,.2,.12,.24,'cool')
    hub = (0.,-1.12,1.86)
    b.tube((0.,.2,1.98),hub,.05,'6d4a33')
    for k in range(8):
        a = 2*pi*(k+.35)/8
        tip = (1.7*cos(a),-1.16,1.86+1.7*sin(a))
        b.tube(hub,tip,.028,'6d4a33')
        if k%2 == 0:                                       # canvas between two spokes
            e = 2*pi*(k+.35+.92)/8
            q = (1.5*cos(e),-1.24,1.86+1.5*sin(e))
            o = (.2*cos(e),-1.14,1.86+.2*sin(e))
            b.add([o,tip,q],[(0,1,2),(2,1,0)],'fbf6ea')
    for k in range(8):
        a, e = 2*pi*(k+.35)/8, 2*pi*(k+1.35)/8
        b.tube((1.7*cos(a),-1.16,1.86+1.7*sin(a)),(1.7*cos(e),-1.16,1.86+1.7*sin(e)),.012,'cbb99a')
    return b


def queluz():
    """The garden front of the palace: a blue hall between pink wings, white pilasters, and the pavilion with its columns."""
    b = city_parts()
    pink, blue, white, tile = 'ec968f','84b2de','fbf6ec','c27a58'
    def ala(x, w, h, tone, bays, d=1.1, y=0.):
        b.block(x,y+d/2,h/2-.3,w,d,h+.6,tone)
        b.block(x,y+d/2,h+.02,w+.12,d+.12,.09,white)
        b.block(x,y+d/2,.5*h,w+.03,d+.03,.05,white)
        for i in range(bays):
            u = x+w*((i+.5)/bays-.5)
            for z in (.27*h,.74*h):
                b.block(u,y-.012,z,.5*w/bays,.03,.32*h,white)
                b.block(u,y-.03,z,.32*w/bays,.03,.25*h,('honey','cool','amber')[(i+int(9*z))%3])
        for i in range(bays+1):
            b.block(x+w*(i/bays-.5),y-.03,h/2,.045,.06,h,white)
        a, e, r = w/2+.03, d/2+.03, .3
        q, c = max(.05,a-e), y+d/2
        o = [(x-a,c-e,h+.07),(x+a,c-e,h+.07),(x+a,c+e,h+.07),(x-a,c+e,h+.07),(x-q,c,h+r),(x+q,c,h+r)]
        b.add(o,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],tile)
    ala(-2.15,2.1,.98,pink,6)
    ala(2.15,2.1,.98,pink,6)
    ala(0.,2.2,1.16,blue,7,1.2,-.12)
    b.add([(-.8,-.2,1.24),(.8,-.2,1.24),(0.,-.2,1.62),(-.8,-.05,1.24),(.8,-.05,1.24),(0.,-.05,1.62)],[(0,1,2),(1,4,5,2),(4,3,5),(3,0,2,5)],white)
    ala(-3.95,1.5,1.1,blue,4,2.2,-1.3)                      # the Robillion pavilion
    for i in range(9):
        b.vertical(-4.64+.17*i,-1.5,0.,.95,.032,white,n=6)
    b.block(-3.95,-1.5,1.,1.56,.22,.09,white)
    for k in range(5):
        b.block(-3.95,-1.75-.12*k,-.05*k,1.5+.16*k,.16,.12,white)
    ala(3.9,1.3,1.,pink,4,2.,-1.1)
    b.vertical(3.2,.7,.9,1.5,.24,white,n=8)
    lathe(b,3.2,.7,[(1.5,.28),(1.66,.26),(1.86,.14),(2.02,.03)],'8b8f99',10)
    for i in range(4):                                     # clipped hedges, statues and the basin of Neptune
        for j in range(2):
            x, y = -1.95+1.3*i, -1.1-1.1*j
            b.block(x,y,-.12,1.,.8,.34,'53754a')
            b.block(x,y,-.09,.74,.54,.34,('c9708a','e2b45c')[(i+j)%2])
            b.block(x,y,-.07,.52,.34,.34,'6f8f56')
    for i in range(7):
        b.block(-2.6+.87*i,-.42,.12,.07,.07,.4,white)
    b.vertical(0.,-1.62,-.1,.1,.34,white,n=14)
    b.vertical(0.,-1.62,.1,.11,.28,'9ec9d2',n=14)
    return b


def pena():
    """The palace of Pena on its peak: a yellow drum and terraces, a red clock tower, and domes."""
    b = city_parts()
    b.block(0.,.1,-.1,3.9,1.5,.9,'b9a184')
    b.block(-.95,0.,.75,1.5,1.2,1.2,'eebb45')
    b.vertical(-1.72,-.3,0.,1.85,.44,'f2c44f',n=12)
    lathe(b,-1.72,-.3,[(1.85,.5),(1.95,.5),(2.1,.36),(2.3,.06)],'d99f34',12)
    for x in (-1.25,-.85,-.45):
        b.block(x,-.62,.85,.2,.04,.5,'6b5a49')
    b.block(.1,.1,.7,.8,1.,1.,'9b7f98')
    b.block(.72,0.,.8,.9,1.,1.4,'c9543d')
    b.block(.78,-.15,1.6,.56,.56,2.7,'d45f44')
    b.block(.78,-.15,2.95,.68,.68,.12,'e8c472')
    lathe(b,.78,-.15,[(3.,.26),(3.3,.26),(3.5,.14),(3.72,.02)],'ecc35f',9)
    b.block(.78,-.445,2.45,.22,.03,.22,'honey')
    b.block(1.5,.1,.55,1.,.9,1.,'e2ab44')
    b.vertical(2.02,-.1,-.2,1.5,.26,'c9543d',n=9)
    lathe(b,2.02,-.1,[(1.5,.3),(1.6,.3),(1.85,.03)],'ecc35f',9)
    for i in range(11):                                    # battlements
        b.block(-1.95+.39*i,-.62,.42,.16,.08,.16,'c9b392')
    return b


def mouros(points):
    """The wall of the Moorish castle, which climbs over the rocks from tower to tower. points are (x, z)."""
    b = city_parts()
    for (x,z),(u,w) in zip(points,points[1:]):
        n = max(2,round((u-x)/.16))
        for i in range(n):
            t = (i+.5)/n
            b.block(x+(u-x)*t,0.,z+(w-z)*t+.02,(u-x)/n*.98,.16,.52 if i%2 else .44,'a79e92')
    for x,z in points:
        b.block(x,-.02,z+.22,.3,.3,.9,'b4aa9c')
        for s in (-1,1):
            b.block(x+.1*s,-.02,z+.71,.09,.3,.1,'b4aa9c')
    x, z = points[2]
    b.tube((x,0.,z+.6),(x,0.,z+1.3),.02,'d8d2c4')
    b.block(x+.17,0.,z+1.2,.32,.02,.18,'3f8f55')
    return b


def acaba(name, left):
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


# -------------------------------------------------------------------------------------------------

rng = Random(1748)                                          # the year in which the water first ran
group('09  •  Vale da Damaia')
terreno()
água()
group('10  •  Aqueduto das Águas Livres')
aqueduto(rng)
group('11  •  Linha de Sintra')
ferrovia()
estação(rng)
group('12  •  Prédios')
ocupados = [(13.3,-42.1,3.7,2.5,radians(-16.))]             # the court, then the houses: middle, half width, half length, turn


def lote(x, d, w, l, turn, spare=.4):
    """Keep the plot of a house free of the city that is filled in later."""
    a = radians(turn)
    cidade.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+2*spare,l+2*spare,a)
    ocupados.append((x-.5*l*sin(a),d+.5*l*cos(a),.5*w+.3,.5*l+.3,a))


torre = Frame('Prédios',4.5,18.8,chão(4.5,18.8),68.)        # the tower with the largest mural
alto = prédio(torre,5.2,3.3,9,rng,.6,'Reboco creme','Reboco branco',empena=(0,1),pano='Laranja')
aviadora(3.3,alto-.02).assenta(torre.child(-2.6,1.65,0.,-90.),lambda u,v: (u,-.03,v+.01))
torre.child(-2.6,1.65,0.,-90.).light('Mural',(0.,-2.6,2.2),60.,.3,'ffe0b8',(0.,0.,4.4))
lote(4.5,18.8,5.2,3.3,68.,1.4)
esq = Frame('Prédios',-19.2,-3.8,chão(-19.2,-3.8),-32.)
alto = prédio(esq,7.4,2.9,6,rng,.6,'Reboco rosa','Reboco branco',empena=(1,0),pano='Verde')
baleia(2.9,alto-.02).assenta(esq.child(3.7,1.45,0.,90.),lambda u,v: (u,-.03,v+.01))
lote(-19.2,-3.8,7.4,2.9,-32.)
dir_ = Frame('Prédios',18.9,-24.8,chão(18.9,-24.8),-24.)
alto = prédio(dir_,5.6,2.9,5,rng,.6,'Reboco verde','Reboco branco',empena=(1,1),pano='Vermelho')
dir_.box(-4.1,1.45,.5*alto-.35,2.6,2.9,alto+1.3,'Reboco branco')
dos_prédios(dir_.child(-4.1,0.),2.6,2.9,alto+.3,rng,'Reboco branco','Reboco branco')
lote(18.9,-24.8,5.6,2.9,-24.)
lote(18.9-4.1*cos(radians(-24.)),-24.8-4.1*sin(radians(-24.)),2.6,2.9,-24.)
tiras(2.6,alto-.02).assenta(dir_.child(-4.1,0.),lambda u,v: (u,-.02,v+.26))
for x,b,w,l,n,turn,tono,friso,telha,azul in ((9.4,8.2,6.6,2.9,7,-40.,'Reboco ocre','Reboco creme',False,None),(17.4,8.2,7.6,2.9,5,-40.,'Reboco branco','Reboco azul',True,'Azulejo azul'),
                                             (26.,8.2,7.6,2.9,6,-40.,'Reboco rosa','Reboco branco',False,None),(-27.6,7.4,6.4,2.9,4,-40.,'Reboco creme','Reboco branco',True,'Azulejo verde'),
                                             (-34.8,7.4,6.8,2.9,4,-40.,'Reboco branco','Reboco cinza',True,None)):
    x, d = aq(x,b)
    prédio(Frame('Prédios',x,d,chão(x,d),turn),w,l,n,rng,.6,tono,friso,True,telha,azulejo=azul)
    lote(x,d,w,l,turn)
x = -6.4
for i,(w,n,tono,cor) in enumerate(((2.5,3,'Reboco branco','Azul'),(2.2,3,'Reboco creme','Reboco branco'),(2.7,2,'Reboco rosa','Reboco branco'),(2.3,2,'Reboco branco','Reboco ocre'),
                                   (2.6,2,'Azulejo azul','Cantaria clara'),(2.4,2,'Reboco ocre','Reboco branco'),(2.5,2,'Reboco branco','Vermelho'))):
    a, d = aq(x-.5*w,7.4)
    f = Frame('Casas da Damaia',a,d,chão(a,d),-40.)
    casa(f,w,2.4,n,rng,.62,tono,cor,rng.choice(('Telha','Telha','Telha velha')))
    if i == 0:                                              # a mural on the gable that shows under the arches
        cravo(2.28,1.9).assenta(f.child(.5*w,1.2,0.,90.),lambda u,v: (u,-.02,v+.02))
    lote(a,d,w,2.4,-40.,.2)
    x -= w+.02
for a,b in ((-6.3,-4.),(1.1,6.)):                           # garden walls on both sides of the railway, with bougainvillea
    n = round((b-a)/.4)
    muro(Frame('Casas da Damaia'),[(*aq(a+(b-a)*i/n,9.4),radians(-40.)) for i in range(n+1)],0.,lambda x,d: chão(x,d)-.5,lambda x,d: chão(x,d)+1.15,.16,'Reboco branco','Telha velha')
    for i in range(round((b-a)/1.1)):
        x, d = aq(a+.7+1.1*i,9.38)
        trepadeira(Frame('Crown clusters • buganvílias',x,d,chão(x,d)+1.15,-40.),1.2,.9,rng,110,('Flor 6','Flor 6','Flor 1','Flor 0','Horta 3','Horta 4'))
group('13  •  Ruas')
rodovia(estrada,.95,rng,((.2,1,''),(.42,1,''),(.55,-1,''),(.72,1,''),(.918,-1,'autocarro')),'Estrada da Damaia')
rodovia(rua,.95,rng,((.08,1,'parado'),(.13,-1,'parado'),(.24,1,'parado'),(.31,-1,''),(.4,1,'parado'),(.45,1,'parado'),(.52,-1,'parado'),(.6,1,''),(.7,-1,'parado'),(.78,1,'parado')),'Rua do Aqueduto')
rodovia(rua_dir,.95,rng,((.04,1,'parado'),(.09,1,'parado'),(.16,-1,''),(.24,1,'parado'),(.33,-1,'parado'),(.42,1,'autocarro'),(.56,-1,''),(.66,1,'parado')),'Rua do Aqueduto')
for line,ts,s in ((estrada,(.12,.34,.56,.74),1),(rua,(.05,.22,.39,.56),-1),(rua_dir,(.06,.24,.42,.6),1)):
    for i,t in enumerate(ts):
        p = line[round(t*(len(line)-1))]
        x, d = ao_lado(p,s*1.4)
        poste(Frame('Candeeiros',x,d,chão(x,d)+.08,degrees(p[2])),2.3,16. if i%2 == 0 else 0.,-s)
for i,x in enumerate((-4.6,-12.6,-16.4,-20.,8.9,13.2,17.4,21.4)):
    jacarandá('jacarandás da rua',*aq(x,2.7),2.5,1.15,rng,False)
gente('rua',[(*aq(x,b),n) for x,b,n in ((-6.4,3.3,2),(-10.6,6.7,2),(-13.2,3.3,1),(-15.4,6.7,3),(-18.,3.4,2),(5.6,3.2,2),(7.4,6.9,3),(10.8,3.2,1),(12.4,6.8,2),(-3.,3.2,2),(-22.,6.7,2))],rng,.6)
gente('estrada',[(*ao_lado(estrada[i],1.25*s),n) for i,s,n in ((30,1,2),(41,1,1),(50,1,3),(58,-1,2),(70,1,2))],rng,.6)
esplanada = curva([(13.2,-26.8),(16.4,-28.2),(20.,-29.8),(26.,-32.4)],.5)
caminho('Passeios',esplanada,2.2,'Calçada',.045,-.4)
for i,t in enumerate((.1,.3,.5,.72)):
    p = esplanada[round(t*(len(esplanada)-1))]
    sombrinha(Frame('Esplanada',*ao_lado(p,.1),chão(*ao_lado(p,.1))+.05,30.*i),('Vermelho','Bege')[i%2],rng)
caminho('Passeios',curva([(-14.35,-6.35),(-14.3,-4.4),(-13.6,-1.4),aq(-13.12,-3.),aq(-13.12,.6),aq(-13.12,3.2)],.4),1.1,'Saibro',.04)
for x,d,h,r in ((-15.8,-.6,1.7,.85),(-17.6,2.4,1.9,.95),(-11.6,1.4,1.6,.8),(-15.2,4.6,1.8,.9),(-19.6,6.4,1.9,.95),(-11.2,4.7,1.5,.75),(-22.4,8.6,1.8,.9)):
    árvore('oliveiras',x,d,h,r,'Oliveira',rng,7,.8,leaves=30,k=.8)
for x,b,r,flor in ((-3.5,-2.1,.4,1),(3.8,-2.3,.42,0),(8.,-2.2,.42,3),(12.4,-2.4,.45,1),(4.6,-3.2,.38,4),(-9.5,-1.9,.4,1),(-17.2,-2.1,.42,6),(-21.,-2.,.4,3),(9.2,-3.4,.42,6),(13.8,-3.6,.45,0)):
    moita(*aq(x,b),r,rng,'Laranjeira',flor,'loendros')
for x,d,n in ((-13.9,-2.4,2),(-13.2,1.6,1),(-16.6,-2.6,2),(-13.2,5.,2)):
    gente('olival',[(x,d,n)],rng,.6)
cão(Frame('Gente • cães',-12.6,1.9,chão(-12.6,1.9),200.),.8,'Tábuas')
group('14  •  Parque')
parque(rng)
ervas(Random(8))
group('15  •  Hortas')
hortas(Random(5))
group('16  •  Amadora')
for p in via[::4]:
    cidade.reserve(p[0],p[1],3.8,3.2,p[2]-pi/2)
for p in via[::6]:
    if 16. < p[1] < 34.:
        cidade.reserve(p[0],p[1],8.2,3.2,p[2]-pi/2)
sítio = lambda u,top: cidade.spot(u,top)
cidade.put(moinho(),montes[0][0],montes[0][1]-1.2,-.5,name='Moinho da Falagueira',scale=1.12,flood=.5,haze=.03,clear=1.6)
cidade.reserve(-5.6,31.2,9.4,30.).put(queluz(),-5.5,47.6,-.42,name='Palácio de Queluz',scale=1.12,flood=.7,haze=.05)
for k in range(5):                                          # trees beside its garden
    for q in (-1,1):
        cidade.tree(-5.6+4.6*q,34.+1.9*k,.55)
sorte = Random(12)


def bairro(x, d):
    r, u = sorte.random(), lens.see(x,d,0.)[0]
    if -10.4 < x < -.8 and d < 47.:                         # the gardens of the palace
        return 'park'
    if d < 24.:
        return 'old' if u < 3. and r < .6 else 'quarter' if r < .92 else 'park'
    if u < 1.5:                                             # low roofs in front of the serra
        return 'old' if r < .4 else 'quarter' if r < .8 else 'villas' if r < .9 else 'park'
    if u > 10.:                                             # Brandoa, dense and steep
        return 'old' if r < .5 else 'quarter' if r < .96 else 'park'
    return 'quarter' if r < .56 else 'estate' if r < .7 and 36. < d < 62. else 'old' if r < .92 else 'park'


frente = lambda x,d: (x-eixo[0])*-sin(eixo[2])+(d-eixo[1])*cos(eixo[2])
cidade.fill(bairro,walls=('f5eee1','f2dcb6','ebcb93','e8b9a0','f1e7d6','dcd4c4','c6d6d8'),roofs=('c4734d','b46440','cf855b','b9674a'),
            roof=('hip','hip','flat'),rise=.17,pines=.1,slabs=(6,7,8,9),lit=.34,lamps=5,floors=(3,3,4,5),
            where=lambda x,d: frente(x,d) > (10.4 if lado(x,d) < 0. else 13.) and d > 12.,apron=.5,leafy=1.,drape=True)
cidade.stats()
group('17  •  Serra de Sintra')
bd.air(day='c3d3e6')
serra = bd.mountains('Serra de Sintra',[(-40,.0),(-8.,.0),(-7.4,.3),(-6.9,.85),(-6.3,1.5),(-5.7,1.9),(-5.2,1.98),(-4.6,2.12),(-4.1,1.85),(-3.6,2.),(-3.1,2.5),(-2.8,2.45),
                                        (-2.45,2.8),(-2.1,2.35),(-1.7,2.22),(-1.25,2.5),(-.8,2.2),(-.1,1.4),(.7,.9),(1.8,.62),(4.,.5),(40,.4)],
                     d=170.,foot=horizonte-.001,haze=.3,sky=.08,rugged=.46,rock=('8c8890','5f5c68'),cover=('3c5244','56694d'),treeline=1.3,
                     canopy=.035,mist=.16,seed=9,detail=1.,lights=(60,-6.4,2.),skirt=lambda u: 0. if u < -6.4 else 2.6)
acaba('Serra de Sintra',-7.9)
k = 1./lens.scale(170.)
x, d, z = serra.crest(-2.45)
bd.put(pena(),'Palácio da Pena',x,d-.7,z-.1,.1,haze=.1,flood=.7,paint=True,scale=.25*k)
pts = [(u,*serra.crest(u)) for u in (-1.7,-1.45,-1.2,-.95,-.7)]
x, d, z = serra.crest(-1.2)
bd.put(mouros([((p[1]-x)/(.36*k),(p[3]-z)/(.36*k)) for p in pts]),'Castelo dos Mouros',x,d-.7,z-.04,0.,haze=.2,flood=.35,paint=True,scale=.36*k)
bd.hills('Serra da Carregueira',[(-40,0.),(2.,.0),(4.,.5),(6.4,.95),(9.,1.2),(12.,1.5),(15.,1.35),(18.,1.6),(22.,1.4),(27.,1.2),(40,1.)],
         d=140.,foot=horizonte+.0005,haze=.2,sky=.06,woods=('3b5640','6a7d50'),seed=5,detail=.8,lights=(40,4.,22.))
bd.water('Atlântico',near=176.,far=236.,level=lens.at(0.,horizonte+.004,176.)[1],top=.3915,left=-34.,right=-5.2,deep='2f6f96',haze=(.04,.22),glitter=1.6)
finish()
