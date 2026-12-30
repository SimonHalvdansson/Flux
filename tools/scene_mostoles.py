"""Móstoles. The brick tower of the Asunción across the lake of El Soto, looking east-north-east (bearing 70 degrees).

The evening sun stands on the left. The park lies 3 km west of the old centre, which is pulled across to the far shore. The order
from left to right is the true one: the Guadarrama (326 to 33 degrees), Madrid's five towers (47), Torrespaña (62), the station of
El Soto (76), the CA2M (95), the church (98), the hermitage (99) and the Plaza del Pradillo (100). It is squeezed into the
13 degrees that the picture covers: the centre is drawn 27 degrees nearer the middle than it lies, the towers 21, the summit of
the sierra 72. The church is turned by 85 degrees, so that its apse, which looks east, shows from the park.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving, city_parts
from country_homes import Frame, finish, leaf
from civic import lathe, tricolour
from hillside import aim_camera, color, focus, foliage, key, material, mesh, moments, sunrise, sunset, surface

pitch, target = 16., 4.1
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
nivel, villa = -.4, .6                  # the lake, and the ground of the town above the far shore
horizonte = .406


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Ladrillo','b9613f','8d4329',.86,.016), ('Ladrillo claro','cd8459','a8603c',.86,.016), ('Ladrillo oscuro','95503a','6d3425',.86,.016),
        ('Ladrillo viejo','bd7f5e','925840',.88,.02), ('Ladrillo tostado','cf9670','a86f4e',.88,.02),
        ('Ladrillo hondo','96664a','6e4632',.9,.02), ('Mampostería','cdb692','9a835f',.9,.03), ('Granito','c9c4ba','99948a',.84,.014),
        ('Caliza','e6dac2','c1b194',.84,.012), ('Imposta','e9dfcc','cbbda2',.84,.01),
        ('Revoco blanco','f0e9da','d6cbb6',.84,.012), ('Revoco crema','ecd8b0','cfb68a',.84,.012),
        ('Revoco ocre','dcab68','b98a49',.84,.012), ('Revoco rosa','dea78a','bc8066',.84,.012),
        ('Arena','ddc49a','bd9f70',.94,.014), ('Losa','d3c6b0','b0a18a',.86,.012), ('Losa clara','e0d6c4','c2b59f',.86,.012),
        ('Asfalto','6b6a6e','525055',.88,.012), ('Balasto','a2978a','7a7066',.95,.03),
        ('Terraza','bd7453','985438',.84,.014), ('Grava','b8b0a3','948c80',.92,.016), ('Hormigón','c5bfb3','9d968b',.86,.014),
        ('Corteza pino','9a6a4b','63402c',.92,.04), ('Corteza','84715a','57483a',.92,.03), ('Madera','a87a50','73502f',.72,.012),
        ('Tablas','b8946a','8c6a47',.72,.012)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3f7f55'),
        ('Toldo','2f7a4c'), ('Amarillo','efbf42'),
        ('Naranja','e67d30'), ('Rosa','dd8098'), ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris oscuro','5f6166'), ('Beige','d9c8a6'),
        ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'),
        ('Pelo claro','a67f50'), ('Goma','29292d'), ('Persiana','cfc7b6'), ('Sombra','3a302a'), ('Negro','2b2b30'), ('Pico','e58a2c'),
        ('Ánade','2f6a52'), ('Bus','5aa048')):
    surface(name,tone,.6)
for name in ('Ladrillo','Ladrillo claro','Ladrillo oscuro','Ladrillo viejo','Ladrillo tostado','Ladrillo hondo'):
    for node in city_bond(material(name)).node_tree.nodes:
        if node.type == 'TEX_BRICK':
            for slot,value in (('Brick Width',.25),('Row Height',.096),('Mortar Size',.0075)):
                node.inputs[slot].default_value = value
            for slot,tone in (('Color2','cfb0a2'),('Mortar','a89184')):
                node.inputs[slot].default_value = color(tone)
city_paving(material('Losa'),.42,.42,radians(24.))
city_paving(material('Losa clara'),.5,.25,radians(-8.))
city_pantiles('Teja','c9764e','96502f',rib=.12,course=.07)
city_pantiles('Teja vieja','b56a49','83452e',rib=.12,course=.07)
city_bond(surface('Pizarra','66707c',.6,.1,('454d59',(2.,2.,2.),.01)),course=.08)
surface('Hierro','2f3438',.42,.4)
surface('Zinc','aeb3b4',.35,.5)
surface('Aluminio','d8dbda',.34,.3)
surface('Bronce','7c6a4d',.36,.5)
surface('Bronce verde','5f7a66',.42,.4)
surface('Grafito','4d5157',.4,.25,('393c42',(2.,2.,2.),.004))
surface('Chapa blanca','eef0ee',.34,.12,('d6dad9',(2.,2.,2.),.003))
surface('Farol','ffd693',.32,glow=6.)
surface('Piloto','ff4030',.32,glow=3.)
surface('Espuma','f4fbff',.3,glow=.2)
surface('Agua clara','86bfc4',.1,.12)
horas = 'dawn','day','evening','dusk','night'


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


def mampuesto(name, size):
    """Rubble: stones of all shapes, each in a tone of its own, in pale mortar."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    flat, edge, cell, joint, tone, shade, mix = [add('ShaderNode'+k) for k in ('VectorMath','TexVoronoi','TexVoronoi','MapRange','MapRange',
                                                                               'MixRGB','MixRGB')]
    flat.operation = 'MULTIPLY'
    flat.inputs[1].default_value = (1./size,1./size,1.5/size)
    link(add('ShaderNodeNewGeometry').outputs['Position'],flat.inputs[0])
    edge.feature = 'DISTANCE_TO_EDGE'
    for node in (edge,cell):
        node.inputs['Scale'].default_value = 1.
        link(flat.outputs[0],node.inputs['Vector'])
    for node,(a,b,c,d),out in ((joint,(.03,.1,0.,1.),edge.outputs['Distance']),(tone,(0.,1.,.72,1.12),cell.outputs['Color'])):
        for slot,value in zip(('From Min','From Max','To Min','To Max'),(a,b,c,d)):
            node.inputs[slot].default_value = value
        link(out,node.inputs[0])
    shade.blend_type, shade.inputs[0].default_value = 'MULTIPLY', 1.
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[1])
    link(tone.outputs[0],shade.inputs[2])
    mix.inputs[1].default_value = color('b8a488')
    link(joint.outputs[0],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


mampuesto('Mampostería',.3)
vidrios = []
for i,(tone,shade,tint,gain) in enumerate((('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6),
                                           ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))):
    vidrios.append(f'Vidrio {i}')
    surface(vidrios[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidrios[-1],tint,gain,(.4,.02,.27,.95,1.05))
for i,(tone,shade,gain) in enumerate((('7fa3ae','5c8493',.6),('9dbbc2','7a9da7',.8),('c4d3d2','a0b6b8',1.))):
    surface(f'Cristalera {i}',tone,.14,.35,(shade,(1.8,1.8,1.2),.001))
    luz(f'Cristalera {i}','ffe2b0',gain,(.35,.0,.25,1.,1.2))
surface('Tren blanco','f1f1ee',.3,.1,('dcdedd',(1.6,1.6,1.6),.002))
surface('Tren rojo','cf2a2c',.32,.1,('ad2024',(1.6,1.6,1.6),.002))
surface('Tren interior','33383f',.16,.3)
luz('Tren interior','ffe9c4',1.5,(.3,.0,.07,.9,1.1))
luz('Espuma','eaf4ff',1.,(.2,.1,.16,.8,1.1))

for family,tones in (
        ('Pino',('26402b','355433','456a3a','597f42','70944c','8ca957','a9bb68')),
        ('Encina',('2a3a2a','37492f','485c39','5c7045','728552','8c9b64','a7b17b')),
        ('Plátano',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Chopo',('35502c','486636','5d7d3e','769448','90aa55','abc067','c6d381')),
        ('Cercis',('7c3a63','9a4c7c','b86292','cf7ea8','de99bb','ebb6cd','f5d2de')),
        ('Carrizo',('4f5c31','687538','858f42','a4a24d','bfac5d','d3bb76','e6d3a0'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','8d6fc0')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Ground ----------------------------------------------------------------------------------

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


def al_lado(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


# The far shore from left to right, walled in stone, and the natural one from there round the front and back.
muelle = curva([(-16.6,-5.6),(-12.8,-2.5),(-8.,-.7),(-2.6,.1),(3.,.2),(8.4,-.5),(12.8,-2.5),(16.2,-6.)],.6)
natural = curva([(16.2,-6.),(17.8,-10.4),(17.7,-15.6),(15.9,-20.2),(14.,-24.6),(13.4,-29.2),(14.,-33.2),(12.4,-36.8),(8.4,-39.3),
                 (3.2,-40.5),(-1.8,-40.5),(-6.2,-39.),(-9.2,-36.),
                 (-10.4,-32.6),(-12.2,-28.4),(-15.6,-24.6),(-18.2,-19.6),(-18.8,-13.8),(-18.,-9.),(-16.6,-5.6)],.7)
contorno = np.array([p[:2] for p in muelle[:-1]+natural[:-1]])
lados = np.concatenate((contorno,np.roll(contorno,-1,0)-contorno),1).T


def tierra(X, D):
    """Distance to the shoreline, positive on land."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    out = []
    for x,y in zip(np.array_split(X.ravel(),X.size//4096+1),np.array_split(D.ravel(),X.size//4096+1)):
        (a,b,u,v), x, y = lados, x[:,None], y[:,None]
        t = np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0.,1.)
        near = np.hypot(x-a-t*u,y-b-t*v).min(1)
        across = ((b > y) != (b+v > y))&(x < a+(y-b)*u/np.where(v == 0.,1e-9,v))
        out.append(np.where(across.sum(1)%2,-near,near))
    return np.concatenate(out).reshape(X.shape)


def relieve(X, D):
    """Height of the ground: a bank that dips below the lake, rolling park, and the town on its terrace."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    s = tierra(X,D)
    z = nivel-.36+.78*suave((s+2.)/4.6)+.12*np.clip((s-3.)/6.,0.,1.)*(1.+np.sin(.31*X+.17*D)*np.cos(.23*D-.11*X))
    z = z+.7*np.exp(-((X+16.)/4.)**2-((D+33.)/6.)**2)*suave(s/3.)
    t = suave(np.minimum(s-2.6,D-1.5+4.5*suave((np.abs(X)-10.)/6.))/2.)    # the terrace reaches further out at both ends
    z = z*(1.-t)+villa*t
    return np.where((np.abs(X-4.6) < 1.5)&(D > 1.9)&(D < 4.9),np.minimum(z,-.1),z)            # below the steps


def suelo(x, d):
    return float(relieve([x],[d])[0])


def pradera():
    """Grass with dry patches, and wet earth along the water."""
    tree = surface('Pradera','84a04c',.94,texture=('5c7c38',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Seco',1.7,'a7a556','cdb96c'),('Húmedo',3.,'6a6242','94865c'),('Pinaza',2.4,'9c7a4c','c2a06a')):
        share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = (scale,)*3
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
        for e,at,tone in zip(shade.color_ramp.elements,(.34,.66),(low,high)):
            e.position, e.color = at, color(tone)
        link(noise.outputs['Fac'],shade.inputs[0])
        link(share.outputs['Fac'],mix.inputs[0])
        link(out,mix.inputs[1])
        link(shade.outputs[0],mix.inputs[2])
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


def malla(name, X, D, Z, use, mat, fields):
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


def esquinas(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def en_cuadro(X, D, spare=2.):
    """Whether a point of the ground can come into the picture."""
    return np.abs(X) < 21.12*(focus+D*cos(angle)+1.)/focus*1.24+spare


pinar = [(-15.2,-31.,4.6),(-14.6,-38.,4.2),(-13.6,-45.4,3.6),(14.8,-46.,3.2),(17.4,-39.,3.4),(18.,-28.,3.)]      # needles under the pines: x, d, radius


def orillas():
    pradera()
    X, D = np.meshgrid(np.linspace(-34.,34.,137),np.linspace(-70.,14.5,170),indexing='ij')
    s = tierra(X,D)
    pinaza = sum(np.exp(-((X-x)/r)**2-((D-d)/(1.3*r))**2) for x,d,r in pinar)
    malla('Shore',X,D,relieve(X,D),esquinas(s > -1.4)&esquinas(en_cuadro(X,D),np.logical_and),'Pradera',
          dict(Húmedo=.9*np.clip(1.-np.abs(s-.1)/1.,0.,1.),Pinaza=.8*pinaza*np.clip((s-1.)/2.,0.,1.),
               Seco=.85*np.clip(bd._fractal(X/8.,D/11.,31,3)*3.+.15,0.,1.)*np.clip((s-2.)/3.,0.,1.)*(D < 0.)))


# The jets of the lake: x, d and height, the tall one first. Rowing boats: x, d, heading, length.
centro = -3.6, -8.8
surtidores = [(*centro,4.7)]+[(centro[0]+2.7*cos(2*pi*(i+.25)/12),centro[1]+2.7*sin(2*pi*(i+.25)/12),1.25) for i in range(12)]
barcas = [(2.9,-6.2,192.,1.6),(7.4,-10.2,24.,1.6),(-8.8,-17.6,-32.,1.75),(1.2,-23.8,158.,1.8),(7.4,-28.4,48.,1.8),(-4.6,-31.4,12.,1.85),
          (12.2,-15.6,-20.,1.7)]


def lago():
    """The lake, with lanes of wind, rings around the jets and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.3),('Specular IOR Level',.38)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('1c5650')
    ramp.color_ramp.elements[1].color = color('43907c')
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
    link(field('Viento'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('9ac8b8')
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
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Tarde',dict(evening=1.2,dusk=.16)),('Mañana',dict(dawn=.8))):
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
    rows = -45.+47.*np.linspace(0.,1.,176)**.92
    X, D = np.meshgrid(np.linspace(-21.,21.,151),rows,indexing='ij')
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    froth = np.zeros(X.shape)
    for a,b,h in surtidores:
        r = np.hypot(X-a,D-b)
        froth = np.maximum(froth,.95*np.exp(-(r/(.16*h+.1))**2)+.4*np.exp(-r/(.3*h+.2))*(.5+.5*np.cos(9.*r)))
    for a,b,yaw,l in barcas:
        c, n = cos(radians(yaw)), sin(radians(yaw))
        back, side = -((X-a)*c+(D-b)*n), np.abs((D-b)*c-(X-a)*n)
        froth = np.maximum(froth,.3*np.exp(-((side-.2*l-.14*np.maximum(0.,back))/.09)**2)*(back > -.3*l)*np.exp(-np.maximum(0.,back)/(1.1*l)))
    shore = tierra(X,D)
    away = np.clip((D+30.)/34.,0.,1.)
    U = X*focus/(focus+D*cos(angle))
    light = {label:np.exp(-((U-place)/(1.1+.035*np.maximum(0.,10.-D)))**2)*np.clip((D+48.)/26.,0.,1.)
             for label,place in (('Tarde',sunset),('Mañana',sunrise))}
    Z = nivel+.013*np.sin(.8*X+3.3*D+roll)+.008*np.cos(.947*X-5.2*D+.67*roll)+.02*froth
    malla('Lago de El Soto',X,D,Z,esquinas(shore < .9),'Fjord',
          dict(Espuma=np.minimum(1.,froth),
               Viento=np.clip((.06+.3*away)*(.5+.5*np.sin(.52*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.27*D-.05*X+1.))+.06*away,0.,.55),**light))


# --- Building blocks -------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def franja(f, line, a, b, z, mat):
    """The strip between two offsets to the right of a sampled line."""
    for p,q in zip(line,line[1:]):
        f.face([(*al_lado(p,b),z),(*al_lado(q,b),z),(*al_lado(q,a),z),(*al_lado(p,a),z)],mat)


def muro(f, line, r, lo, hi, thick, mat, cap=None):
    """A wall r metres to the right of a sampled line, seen from its right side and from above."""
    for p,q in zip(line,line[1:]):
        a, b, c, e = al_lado(p,r), al_lado(q,r), al_lado(q,r-thick), al_lado(p,r-thick)
        f.face([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],mat)
        f.face([(*c,lo),(*e,lo),(*e,hi),(*c,hi)],mat)
        f.face([(*a,hi),(*b,hi),(*c,hi),(*e,hi)],cap or mat)


def vano(f, x, z0, z1, ancho, w, h, hondo, mat, fondo=None, pie=0., d=0., n=8):
    """A stretch of wall with a round-arched opening, w wide and h high, set back by hondo."""
    r, a, b, sill = w/2, x-ancho/2, x+ancho/2, z0+pie
    spring = sill+h-r
    arc = [(x+r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]
    f.face([(a,d,z0),(x-r,d,z0),(x-r,d,z1),(a,d,z1)],mat)
    f.face([(x+r,d,z0),(b,d,z0),(b,d,z1),(x+r,d,z1)],mat)
    if pie:
        f.face([(x-r,d,z0),(x+r,d,z0),(x+r,d,sill),(x-r,d,sill)],mat)
        f.face([(x-r,d,sill),(x+r,d,sill),(x+r,d+hondo,sill),(x-r,d+hondo,sill)],mat)
    for (u,v),(p,q) in zip(arc,arc[1:]):
        f.face([(u,d,v),(u,d,z1),(p,d,z1),(p,d,q)],mat)
        f.face([(u,d,v),(p,d,q),(p,d+hondo,q),(u,d+hondo,v)],mat)
    f.face([(x-r,d,sill),(x-r,d+hondo,sill),(x-r,d+hondo,spring),(x-r,d,spring)],mat)
    f.face([(x+r,d+hondo,sill),(x+r,d,sill),(x+r,d,spring),(x+r,d+hondo,spring)],mat)
    if fondo:
        f.face([(u,d+hondo,v) for u,v in [(x-r,sill),(x+r,sill)]+arc[1:-1]],fondo)


def dos_aguas(f, w, l, z, rise, mat, teja='Teja', alero=.12):
    """A tiled saddle roof over w x l, its ridge along x through the middle."""
    a, b, foot = w/2+.6*alero, l/2+alero, z-rise*alero/(l/2)
    for s in (-1,1):
        f.face([(s*a,s*b,foot),(-s*a,s*b,foot),(-s*a,0.,z+rise),(s*a,0.,z+rise)],teja)
        f.face([(s*a,s*b,foot-.06),(-s*a,s*b,foot-.06),(-s*a,s*b,foot),(s*a,s*b,foot)],'Imposta')
        x = s*w/2
        f.face([(x,-l/2,z-.02),(x,l/2,z-.02),(x,0.,z+rise-.03)][::s],mat)
        f.face([(s*a,-s*b,foot-.02),(s*a,0.,z+rise-.02),(s*a,0.,z+rise),(s*a,-s*b,foot)],'Imposta')
        f.face([(s*a,0.,z+rise-.02),(s*a,s*b,foot-.02),(s*a,s*b,foot),(s*a,0.,z+rise)],'Imposta')
    f.box(0.,0.,z-.05,w+alero,l+1.4*alero,.07,'Imposta')
    f.tube((-a,0.,z+rise),(a,0.,z+rise),.05,'Teja vieja',n=5)


def cuatro_aguas(f, w, l, z, rise, teja='Teja', alero=.12):
    """A tiled hip roof, its ridge along the longer side."""
    a, b, foot = w/2+alero, l/2+alero, z-.02
    r = max(0.,a-b), max(0.,b-a)
    p, q = (-r[0],-r[1],z+rise), (r[0],r[1],z+rise)
    c = [(-a,-b,foot),(a,-b,foot),(a,b,foot),(-a,b,foot)]
    if w >= l:
        for face in ([c[0],c[1],q,p],[c[2],c[3],p,q],[c[1],c[2],q],[c[3],c[0],p]):
            f.face(face,teja)
    else:
        for face in ([c[1],c[2],q,p],[c[3],c[0],p,q],[c[0],c[1],p],[c[2],c[3],q]):
            f.face(face,teja)
    f.box(0.,0.,z-.06,2*a,2*b,.07,'Imposta')


def toldo(f, x, d, z, w, l, drop, tela):
    """An awning of w x l that hangs out of the wall at (x, d, z)."""
    a, b = x-.5*w, x+.5*w
    f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.05),(a,d-l,z-drop-.05)],[(3,2,1,0),(5,4,2,3)],tela)
    for x in (a,b):
        f.face([(x,d,z),(x,d-l,z-drop),(x,d-l,z-drop-.05)][::1 if x == a else -1],tela)


# --- Planting --------------------------------------------------------------------------------

def mechón(f, x, d, z, rx, rz, family, tone, rng, n=20, k=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.74*rx,.74*rx,.7*rz,'%s %d'%(family,max(0,tone-1)),rng,n=7,bands=4)
    start = rng.uniform(0.,2.*pi)
    for i in range(n):
        a, v, r = start+2.39996*i, 1.84*(i+rng.uniform(.1,.9))/n-.84, rng.uniform(.68,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,0,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),k*rx*rng.uniform(.24,.4),.16*k*rx,a+.8*j,rz*(.26*v+rng.uniform(-.2,.2)),
                 '%s %d'%(family,max(0,min(6,hue+(j == 0)))))


def almohada(f, x, d, z, rx, rz, tone, rng, n):
    """A cushion of pine needles: dark below, with short upright tufts on top."""
    f.lump(x,d,z,.92*rx,.92*rx,.8*rz,'Pino %d'%max(0,tone-2),rng,n=11,bands=6)
    for i in range(round(.4*n)):
        a = 2*pi*(i+rng.random())/round(.4*n)
        leaf(f,(x+.84*rx*cos(a),d+.84*rx*sin(a),z+rng.uniform(-.3,.2)*rz),rx*rng.uniform(.16,.27),.055*rx,a+rng.uniform(-.7,.7),
             -rz*rng.uniform(.0,.3),'Pino %d'%max(0,min(6,tone-rng.choice((0,1,1,2)))))
    for i in range(n):
        a, q = 2.39996*i+rng.uniform(-.2,.2), rx*sqrt((i+.5)/n)
        h = rz*.74*sqrt(max(0.,1.-(q/rx)**2))
        for j in (-1,0,1):
            leaf(f,(x+q*cos(a),d+q*sin(a),z+h-.05*rx),rx*rng.uniform(.13,.24),.05*rx,a+1.1*j+rng.uniform(-.4,.4),rz*rng.uniform(.12,.42),
                 'Pino %d'%max(0,min(6,tone+round(1.9*h/rz-.8)+rng.choice((-1,0,0,1)))))


def pino(name, x, d, h, r, rng, lean=0.):
    """An umbrella pine: a bare, slightly bent trunk that forks high up under a flat, dense crown."""
    f = Frame(name+' • troncos',x,d,suelo(x,d),rng.uniform(-50.,50.) if not lean else 0.)
    lean = lean or rng.uniform(.05,.14)*h
    way = [(0.,0.,-.1),(.12*lean,.02*h,.2*h),(.42*lean,.03*h,.4*h),(.8*lean,.0,.58*h)]
    for i,(a,b) in enumerate(zip(way,way[1:])):
        f.tube(a,b,h*(.043-.006*i),'Corteza pino',h*(.037-.006*i),n=8)
    crown = f.child(name='Pinus pinea • '+name)
    first = len(crown.parts.faces)
    count = 17
    for i in range(count):
        a, t = 2.39996*i+rng.uniform(-.2,.2), (i+.12)/count
        q, s = .72*r*sqrt(t), r*rng.uniform(.34,.42)
        x, y, z = lean+q*cos(a), q*sin(a), h*(.9-.17*t**1.3)+rng.uniform(-.015,.015)*h
        if i%2 == 0:
            mid = lean*.9+.45*q*cos(a), .45*q*sin(a), .7*h
            f.tube(way[-1],mid,.019*h,'Corteza pino',.013*h,n=5)
            f.tube(mid,(x,y,z-.2*s),.013*h,'Corteza pino',.006*h,n=4)
        almohada(crown,x,y,z,s,.62*s,rng.choice((3,4,4,5,5)),rng,84)
    crown.finish_crown(first)


def arbol(name, x, d, h, r, family, rng, count=6, flat=.85, corteza='Corteza', leaves=36, z=None, k=.82):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    f = Frame(name+' • troncos',x,d,suelo(x,d) if z is None else z)
    lean, middle = rng.uniform(-.03,.03)*h, h-r*flat*.9
    fork = lean, 0., .42*h
    f.tube((0.,0.,-.06),fork,.026*h+.006,corteza,.018*h,n=6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h,corteza,.006*h,n=3)
    crown = f.child(lean,0.,0.,name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.48,.6)
        mechón(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.06,.06)*r,s,s*flat*1.05,family,rng.choice((2,2,3,3,4)),rng,leaves,k)
    crown.finish_crown(first)


def chopo(name, x, d, h, rng):
    """A Lombardy poplar."""
    f = Frame(name+' • troncos',x,d,suelo(x,d))
    f.tube((0.,0.,-.06),(0.,0.,.5*h),.02*h,'Corteza',.01*h,n=6)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(15):
        t = (i+.5)/15
        s = h*(.088*sin(pi*min(1.,.16+.84*t))**.7+.012)
        mechón(crown,.025*h*cos(2.4*i),.025*h*sin(2.4*i),h*(.14+.84*t),s,.075*h,'Chopo',rng.choice((2,3,3,4)),rng,24)
    crown.finish_crown(first)


def carrizo(f, h, rng):
    """A clump of common reed with its plumes."""
    def hoja(a, b, bend, wide, mat):
        mid = tuple(.5*(p+q) for p,q in zip(a,b))
        mid = mid[0]-bend*.4*(b[0]-a[0]), mid[1]-bend*.4*(b[1]-a[1]), mid[2]+bend*(b[2]-a[2])
        f.face([(a[0]-.6*wide,a[1],a[2]),(a[0]+.6*wide,a[1],a[2]),(mid[0]+wide,mid[1],mid[2]),(mid[0]-wide,mid[1],mid[2])],mat)
        f.face([(mid[0]-wide,mid[1],mid[2]),(mid[0]+wide,mid[1],mid[2]),b],mat)
    first = len(f.parts.faces)
    for _ in range(10):
        a, r = rng.uniform(0.,2*pi), .19*h*sqrt(rng.random())
        foot = r*cos(a), r*sin(a), -.12*h
        out, high = rng.uniform(.04,.3)*h, rng.uniform(.6,1.02)*h
        hoja(foot,(foot[0]+out*cos(a)+.06*h,foot[1]+out*sin(a),high),rng.uniform(.02,.16),.016*h*rng.uniform(.8,1.3),
             'Carrizo %d'%rng.choice((0,1,1,2,2,3,3,4)))
    for _ in range(3):
        a, r = rng.uniform(0.,2*pi), .17*h*sqrt(rng.random())
        x, d, z = r*cos(a), r*sin(a), rng.uniform(.98,1.2)*h
        f.face([(x-.006*h,d,0.),(x+.006*h,d,0.),(x+.035*h,d,z-.1*h),(x+.025*h,d,z-.1*h)],'Carrizo 4')
        f.face([(x+.03*h,d,z-.13*h),(x+.062*h,d,z-.04*h),(x+.08*h,d,z+.05*h),(x+.022*h,d,z-.03*h)],'Carrizo %d'%rng.choice((4,5,5,6)))
    f.finish_crown(first)


# --- People and street furniture -------------------------------------------------------------

ropa = 'Blanco','Blanco','Azul','Rojo','Amarillo','Verde','Celeste','Rosa','Lila','Marino','Naranja','Beige','Gris'


def persona(f, rng, h=.6):
    h *= rng.uniform(.9,1.08)
    coat = rng.choice(ropa)
    legs, skin = rng.choice(('Marino','Marino','Gris oscuro','Beige','Sombra','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.018*h,.935*h,.072*h,.072*h,.07*h,rng.choice(('Pelo','Pelo','Pelo','Pelo claro','Gris','Beige')),n=6)


def gente(name, spots, rng, h=.6, z=None):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gente • '+name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.62*h
            u, v = x+r*cos(a)+rng.uniform(-.1,.1)*h, d+r*sin(a)+rng.uniform(-.1,.1)*h
            persona(f.child(u,v,(suelo(u,v) if z is None else z)+.03,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .68*h)


# --- The church --------------------------------------------------------------------------------

viejo, claro = 'Ladrillo viejo', 'Ladrillo tostado'


def esquinillas(f, w, d, z, h, n, mat):
    """A sawtooth frieze: bricks laid with a corner outwards."""
    e = .5*w/n
    for i in range(n):
        x = -.5*w+e*(2*i+1)
        f.shape([(x-e,d,z),(x,d-.8*e,z),(x+e,d,z),(x-e,d,z+h),(x,d-.8*e,z+h),(x+e,d,z+h)],[(0,1,4,3),(1,2,5,4),(3,4,5),(2,1,0)],mat)


def campana(f, x, d, z, r):
    """A bell below its headstock."""
    f.box(x,d,z+1.5*r,2.6*r,.5*r,.5*r,'Madera')
    for (a,h),(b,k) in zip(((.34,1.3),(.5,1.1),(.6,.5),(1.,0.)),((.5,1.1),(.6,.5),(1.,0.),(.96,-.06))):
        f.tube((x,d,z+h*r),(x,d,z+k*r),a*r,'Bronce',b*r,n=9)


def torre(f, a):
    """The Mudejar tower: rubble at the foot, blind arches above it, and two open arches a side for the bells."""
    h0, h1, h2, h3, h4 = 2.3, 4.15, 5.45, 7.2, 7.46
    f.box(0.,0.,h0/2-.2,a-.02,a-.02,h0+.4,'Mampostería')
    f.box(0.,0.,.14,a+.14,a+.14,.42,'Granito')
    for u in (-1,1):
        for v in (-1,1):
            for i in range(6):                             # quoins of brick, long and short
                w = .5 if i%2 else .34
                f.box(u*(a/2-w/2+.025),v*(a/2-w/2+.025),.52+.33*i,w,w,.24,viejo)
    for z in (.98,1.62):
        f.box(0.,0.,z,a+.02,a+.02,.075,viejo)
    f.box(0.,0.,(h0+h3)/2,a-.36,a-.36,h3-h0,'Sombra')
    for k in range(4):
        g = f.child(0.,0.,0.,90.*k).child(0.,-a/2)
        for i in (-1,1):                                   # two tall arches, one frame inside the other
            vano(g,i*a/4,h0,h1,a/2,.31*a,1.5,.07,viejo,None,.14)
            vano(g,i*a/4,h0,h1,.36*a,.2*a,1.34,.08,claro,'Ladrillo hondo',.2,.07)
        for i in range(3):
            vano(g,a*(i-1)/3,h1,h2,a/3,.2*a,.92,.1,viejo,'Ladrillo hondo',.14)
        for i in (-1,1):
            vano(g,i*a/4,h2,h3,a/2,.25*a,1.26,.3,viejo,None,.16,n=10)
            campana(g,i*a/4,.2,h2+.64,.19)
            g.box(i*a/4,.1,h2+.3,.25*a,.03,.03,'Hierro')
        f.light('Campanario',(0.,0.,h2+.5),5.,.1,'ffb468') if k == 0 else None
        for z,h in ((h1,.17),(h3-.02,.2)):
            esquinillas(g,a,.0,z-.2,h-.04,12,claro)
    for z,o in ((h0,.1),(h1,.14),(h2,.16),(h3+.02,.18),(h3+.12,.28),(h4-.06,.38)):
        f.box(0.,0.,z,a+o,a+o,.09,claro)
    cuatro_aguas(f,a+.2,a+.2,h4+.04,.88,'Teja vieja',.14)
    f.lump(0.,0.,h4+.98,.1,.1,.11,'Bronce',n=9,bands=5)
    f.tube((0.,0.,h4+1.),(0.,0.,h4+1.55),.02,'Hierro',n=5)
    f.box(0.,0.,h4+1.38,.26,.025,.035,'Hierro')


def ábside(f, r, tiers, n=9):
    """The round choir with its rows of blind arches, one over the other."""
    f.tube((0.,0.,-.2),(0.,0.,.42),r+.1,'Mampostería',n=36)
    top = tiers[-1][1]
    for z0,z1 in tiers:
        wide = 2.*r*sin(pi/(2*n))
        for k in range(-1,n+1):
            phi = pi*((k+.5)/n-.5)
            if -1 < k < n:
                g = f.child((r*cos(pi/(2*n)))*cos(phi),(r*cos(pi/(2*n)))*sin(phi),0.,degrees(phi)+90.)
            else:                                          # one more bay on the straight walls beside it
                g = f.child(-wide/2,-r if k < 0 else r,0.,0. if k < 0 else 180.)
            vano(g,0.,z0,z1,wide+.012,.76*wide,z1-z0-.2,.07,viejo,None,.0,n=7)
            vano(g,0.,z0,z1-.1,.8*wide,.5*wide,z1-z0-.33,.08,claro,'Ladrillo hondo',.0,.07,n=7)
        f.tube((0.,0.,z1-.05),(0.,0.,z1+.04),r+.07,claro,n=36)
    for i in range(27):                                    # brick corbels under the eaves
        phi = pi*((i+.5)/27-.5)
        f.child((r+.08)*cos(phi),(r+.08)*sin(phi),top+.12,degrees(phi)+90.).box(0.,0.,0.,.1,.2,.16,claro)
    f.tube((0.,0.,top+.2),(0.,0.,top+.27),r+.24,'Imposta',n=36)
    f.tube((0.,0.,top+.26),(0.,0.,top+1.42),r+.3,'Teja vieja',.02,n=36)


def lienzo(f, w, h, bays, door=None):
    """A nave wall in the Toledan manner: rubble set in frames of brick, a high window in every bay."""
    p = w/bays
    f.box(0.,.2,h/2,w,.4,h,viejo)
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        for j in range(3):
            if i != door or j == 2:
                placa(f,x,-.012,.62+.86*j,.7*p,.58,'Mampostería')
        f.box(x-p/2,-.05,h/2,.24,.16,h,claro)
        z = h-.78
        vano(f.child(x,-.05),0.,z-.1,z+.66,.56,.3,.6,.12,claro,vidrios[4],.08,n=7)
    f.box(w/2,-.05,h/2,.24,.16,h,claro)
    f.box(0.,-.06,.16,w+.2,.2,.5,'Granito')
    f.box(0.,-.05,h-.06,w+.1,.24,.14,claro)
    if door is not None:
        x = w*((door+.5)/bays-.5)
        g = f.child(x,-.1)
        vano(g,0.,0.,1.9,1.16,.66,1.5,.22,'Granito','Madera',n=10)
        g.box(0.,-.02,1.94,1.36,.3,.1,'Granito')
        g.box(0.,-.24,.03,1.5,.5,.12,'Granito')
        g.face([(-.8,-.62,2.02),(.8,-.62,2.02),(.8,.06,2.42),(-.8,.06,2.42)],'Teja')
        g.box(0.,-.3,2.0,1.6,.62,.05,'Madera')
        for s in (-1,1):
            g.tube((s*.72,-.55,0.),(s*.72,-.55,2.),.045,'Madera',n=6)


def iglesia():
    """Nuestra Señora de la Asunción. The apse points right here and east in truth; the side of the tower is an assumption."""
    f = Frame('Asunción',1.2,9.2,villa,-15.)
    h, r = 3.15, 2.05
    f.box(-1.45,0.,h/2-.2,4.5,4.5,h+.4,viejo)
    lienzo(f.child(-2.5,-2.27),2.4,h,2,0)
    lienzo(f.child(-1.45,2.27,0.,180.),4.5,h,3)
    dos_aguas(f.child(-1.45,0.),4.5,4.7,h+.05,1.36,viejo,'Teja vieja',.2)
    f.box(1.5,0.,h/2-.2,1.5,2*r+.1,h+.4,viejo)
    dos_aguas(f.child(1.35,0.),1.6,2*r+.1,h+.02,1.2,viejo,'Teja vieja',.2)
    ábside(f.child(2.25,0.),r,((.42,1.3),(1.3,2.18),(2.18,3.02)))
    torre(f.child(-.12,-3.4),2.5)
    # The sacristy in the corner between the tower and the choir.
    g = f.child(1.55,-2.7)
    g.box(0.,0.,.8,.9,1.2,1.6,'Revoco crema')
    g.face([(-.5,-.7,1.6),(.52,-.7,1.6),(.52,.62,2.),(-.5,.62,2.)],'Teja')
    placa(g,.08,-.606,.95,.3,.42,vidrios[3])
    for at,watts,to in (((-3.6,-6.4,.3),120.,(-1.2,-1.4,3.)),((.5,-7.7,.5),230.,(-.1,-3.4,5.4)),((2.6,-6.6,.6),200.,(.4,-3.,5.)),
                        ((5.4,-3.2,.3),60.,(2.4,-.6,2.4))):
        f.light('Focos',at,watts,.3,'ffc98e',to)


# --- The hermitage, the art centre and the square ------------------------------------------------

def ermita():
    """Nuestra Señora de los Santos: a small baroque cross with a drum, a dome and a lantern."""
    f = Frame('Ermita de los Santos',7.3,14.,villa,-9.)
    b, m = 'Ladrillo tostado', 'Mampostería'
    for x,d,w,l,h in ((0.,-.9,2.1,3.4,2.3),(0.,.9,4.1,1.9,2.3),(0.,2.4,1.9,1.5,2.3)):
        f.box(x,d,h/2-.1,w,l,h+.2,b)
        f.box(x,d,h+.02,w+.16,l+.16,.09,'Imposta')
    dos_aguas(f.child(0.,-.9,0.,90.),3.4,2.1,2.36,.62,b,'Teja',.12)
    dos_aguas(f.child(0.,.9),4.1,1.9,2.36,.56,b,'Teja',.12)
    for s in (-1,1):                                       # rubble panels between the brick piers
        placa(f,s*1.56,-.058,1.2,.66,1.5,m)
        placa(f,s*1.56,-.07,1.5,.26,.5,'Imposta')
        placa(f,s*1.56,-.078,1.5,.18,.42,vidrios[3])
    g = f.child(0.,-2.6)
    for s in (-1,1):
        placa(g,s*.7,-.012,1.05,.42,1.7,m)
    vano(g.child(0.,-.06),0.,0.,1.42,.94,.52,1.16,.14,'Granito','Madera',n=9)
    g.box(0.,-.08,1.46,1.04,.18,.09,'Granito')
    vano(g.child(0.,-.02),0.,1.62,2.24,.46,.26,.46,.1,'Imposta',vidrios[4],.07,n=7)
    g.prism([(-1.05,2.3),(1.05,2.3),(.42,2.86),(-.42,2.86)],-.03,.24,b)
    e = g.child(0.,-.03,2.8)                                # the bell gable
    vano(e,0.,0.,.72,.84,.36,.58,.24,b,None,.1,n=8)
    vano(e.child(0.,.24,0.,180.),0.,0.,.72,.84,.36,.58,.0,b,None,.1,n=8)
    for s in (-1,1):
        e.face([(s*.42,0.,0.),(s*.42,.24,0.),(s*.42,.24,.72),(s*.42,0.,.72)][::s],b)
    e.box(0.,.12,.75,.98,.32,.07,'Imposta')
    e.prism([(-.44,.78),(.44,.78),(0.,1.04)],0.,.24,b)
    campana(e,0.,.12,.26,.1)
    e.tube((0.,.12,1.02),(0.,.12,1.36),.012,'Hierro',n=4)
    e.box(0.,.12,1.26,.16,.02,.02,'Hierro')
    t, r = f.child(0.,.9), 1.06                            # the drum over the crossing
    for k in range(8):
        a = 2*pi*(k+.5)/8
        c = t.child(r*cos(pi/8)*cos(a),r*cos(pi/8)*sin(a),0.,degrees(a)+90.)
        wide = 2*r*sin(pi/8)
        vano(c,0.,2.3,3.5,wide+.01,.3,.74,.09,b,vidrios[4],.28,n=7)
        c.box(-wide/2,0.,2.9,.13,.13,1.2,'Imposta')
    for z,o in ((2.42,.08),(3.5,.12),(3.58,.2)):
        t.tube((0.,0.,z),(0.,0.,z+.07),r+o,'Imposta',n=8)
    last = r+.16, 3.64
    for q,z in ((1.08,3.86),(.9,4.14),(.64,4.36),(.34,4.5)):
        t.tube((0.,0.,last[1]),(0.,0.,z),last[0],'Pizarra',q,n=8)
        last = q, z
    t.tube((0.,0.,4.48),(0.,0.,4.56),.36,'Imposta',n=8)
    t.tube((0.,0.,4.56),(0.,0.,4.98),.23,vidrios[5],n=8)
    for k in range(8):
        a = 2*pi*k/8
        t.tube((.24*cos(a),.24*sin(a),4.56),(.24*cos(a),.24*sin(a),4.98),.035,'Imposta',n=4)
    t.tube((0.,0.,4.98),(0.,0.,5.04),.34,'Imposta',n=8)
    t.tube((0.,0.,5.04),(0.,0.,5.46),.3,'Pizarra',.03,n=8)
    t.lump(0.,0.,5.5,.06,.06,.06,'Bronce',n=7)
    t.tube((0.,0.,5.5),(0.,0.,5.86),.013,'Hierro',n=4)
    t.box(0.,0.,5.74,.18,.02,.02,'Hierro')
    f.light('Focos',(-2.2,-4.6,.3),60.,.3,'ffc98e',(0.,0.,2.6))


def ca2m():
    """The Centro de Arte Dos de Mayo: three boxes, each pushed off the one below."""
    f = Frame('CA2M',-5.7,16.8,villa-.1,8.)
    def caja(x, d, z, w, l, h, mat, step, lines):
        f.box(x,d,z+h/2,w,l,h,mat)
        for k,(u,v,wide) in enumerate(((x,d-l/2,w),(x+w/2,d,l),(x-w/2,d,l))):
            g = f.child(u,v,0.,(0.,90.,-90.)[k])
            for i in range(1,round(wide/step)):
                g.box(wide*(i/round(wide/step)-.5),-.012,z+h/2,.035,.05,h-.04,lines)
    caja(0.,0.,0.,3.5,2.8,1.2,'Grafito',.42,'Hierro')
    caja(.45,-.22,1.2,3.1,2.8,1.15,'Chapa blanca',.24,'Aluminio')
    caja(-.35,.05,2.35,2.6,2.3,.85,'Cristalera 0',.29,'Grafito')
    f.box(-.35,.05,3.23,2.7,2.4,.08,'Grafito')
    placa(f,-.4,-1.412,.5,1.9,.84,vidrios[5])
    for i in range(6):
        placa(f,-1.35+.38*i,-1.42,.5,.04,.84,'Hierro')
    placa(f,.8,-1.632,1.86,1.3,.46,vidrios[4])
    f.light('CA2M',(-.4,-2.1,.7),14.,.2,'ffe2bc')


def fuente(x, d):
    """The fountain of the fishes: a round basin, and four fish that carry the upper bowl."""
    f = Frame('Fuente de los Peces',x,d,villa)
    for r,z,h,mat in ((1.32,-.1,.18,'Granito'),(1.12,.08,.32,'Caliza')):
        f.tube((0.,0.,z),(0.,0.,z+h),r,mat,n=28)
    f.tube((0.,0.,.38),(0.,0.,.44),1.17,'Caliza',n=28)
    f.tube((0.,0.,.4),(0.,0.,.45),1.,'Agua clara',n=28)
    f.tube((0.,0.,.4),(0.,0.,.66),.3,'Caliza',.24,n=10)
    for k in range(4):                                     # head down, tail curled up to the bowl
        a = pi*(k+.5)/2
        c, s = cos(a), sin(a)
        way = [(.36,.56,.09),(.27,.6,.12),(.2,.78,.11),(.2,.98,.08),(.27,1.14,.05),(.36,1.2,.02)]
        for (p,z,r),(q,w,o) in zip(way,way[1:]):
            f.tube((p*c,p*s,z),(q*c,q*s,w),r,'Bronce verde',o,n=6)
        f.face([(.32*c-.1*s,.32*s+.1*c,1.24),(.24*c,.24*s,1.1),(.32*c+.1*s,.32*s-.1*c,1.24)],'Bronce verde')
        pts = [(.36+1.2*t*.5,.58+.42*t-1.15*t*t*.5) for t in (0.,.25,.5,.75,1.)]
        f.line([(p*c,p*s,max(.45,z)) for p,z in pts],.016,'Espuma',n=4)
    f.tube((0.,0.,.6),(0.,0.,1.2),.1,'Caliza',.08,n=8)
    f.tube((0.,0.,1.18),(0.,0.,1.34),.2,'Caliza',.52,n=16)
    f.tube((0.,0.,1.34),(0.,0.,1.38),.55,'Caliza',n=16)
    f.lump(0.,0.,1.5,.12,.12,.17,'Caliza',n=8,bands=4)
    for i in range(10):
        a = 2*pi*i/10
        f.line([((.14+.3*t)*cos(a),(.14+.3*t)*sin(a),1.6+.9*t-1.6*t*t) for t in (0.,.3,.6,.9,1.2)],.012,'Espuma',n=3)
        f.line([((.55+.1*t)*cos(a+.3),(.55+.1*t)*sin(a+.3),1.36-.9*t*t) for t in (0.,.5,1.)],.012,'Espuma',n=3)
    f.light('Fuente',(0.,-.8,.62),7.,.1,'dff0ff')


def torrejón(x, d):
    """Mayor Andrés Torrejón, who called Spain to arms against Napoleon on 2 May 1808, in bronze on a stone plinth."""
    f = Frame('Andrés Torrejón',x,d,villa,-10.)
    for w,z,h,mat in ((1.7,.0,.14,'Granito'),(1.4,.14,.14,'Granito'),(1.02,.28,.3,'Granito'),(.8,.58,.86,'Caliza'),(.98,1.44,.12,'Caliza')):
        f.box(0.,0.,z+h/2,w,w,h,mat)
    placa(f,0.,-.408,1.02,.5,.4,'Bronce')
    g, h, b = f.child(0.,0.,1.56), 1.12, 'Bronce'
    for s in (-1,1):
        g.tube((s*.1*h,-.02*h*s,0.),(s*.055*h,0.,.48*h),.05*h,b,.065*h,n=7)
    g.tube((0.,0.,.4*h),(0.,0.,.82*h),.15*h,b,.13*h,n=9)   # the long coat, the staff of office and the raised arm
    g.tube((0.,.03*h,.2*h),(0.,.02*h,.5*h),.17*h,b,.14*h,n=9)
    g.line([(.12*h,0.,.77*h),(.27*h,-.08*h,.86*h),(.34*h,-.16*h,1.04*h)],.042*h,b,n=6)
    g.line([(-.12*h,0.,.77*h),(-.2*h,-.04*h,.58*h),(-.16*h,-.14*h,.46*h)],.042*h,b,n=6)
    g.tube((-.17*h,-.15*h,0.),(-.16*h,-.13*h,.62*h),.014*h,b,n=5)
    g.lump(0.,-.01*h,.93*h,.062*h,.066*h,.08*h,b,n=8,bands=5)
    g.tube((0.,0.,.97*h),(0.,0.,1.0*h),.11*h,b,n=9)
    g.tube((0.,0.,1.*h),(0.,0.,1.07*h),.07*h,b,.06*h,n=8)
    for s in (-1,1):
        f.lump(s*.62,-.62,.36,.2,.2,.18,'Encina 4',Random(3),n=7)
    f.light('Monumento',(-.9,-1.5,.2),6.,.1,'ffd6a4',(0.,0.,2.))


# --- Houses and blocks ---------------------------------------------------------------------------

def casa(f, w, l, n, rng, s=.62, tono=None):
    """A house of the old centre: render over a stone foot, balconies of iron, a tiled roof."""
    tono = tono or rng.choice(('Revoco blanco','Revoco crema','Revoco ocre','Revoco rosa','Ladrillo tostado'))
    h, m = s*n+.12, max(2,round(w/.72))
    f.box(0.,l/2,h/2-.2,w,l,h+.4,tono)
    f.box(0.,-.01,.09,w+.02,.04,.3,'Granito')
    for j in range(n):
        for i in range(m):
            x, z = w*((i+.5)/m-.5), .08+s*j
            tall = .78*s if j or i%2 else .7*s
            placa(f,x,-.006,z+.06*s+tall/2,.4,tall+.05,'Imposta')
            placa(f,x,-.012,z+.06*s+tall/2,.29,tall-.03,vidrio(rng) if j or rng.random() < .6 else 'Madera')
            if j and (i+j)%2 == 0:
                f.box(x,-.09,z+.03,.5,.18,.035,'Granito')
                for k in range(6):
                    f.box(x-.225+.09*k,-.17,z+.15,.012,.012,.22,'Hierro')
                f.box(x,-.17,z+.26,.48,.018,.018,'Hierro')
                if rng.random() < .4:
                    f.child(x,-.17,z+.08,name='Terrace flowers • balcones').lump(0.,0.,.08,.17,.06,.08,'Flor %d'%rng.choice((0,0,1,4)),rng,n=6)
    f.box(0.,l/2,h+.02,w+.06,l+.2,.08,'Imposta')
    rise, e = .2*l, .14
    for d,way in ((-e,1),(l+e,-1)):
        f.face([(-w/2-.03,d,h+.04),(w/2+.03,d,h+.04),(w/2+.03,l/2,h+.04+rise),(-w/2-.03,l/2,h+.04+rise)][::way],
               rng.choice(('Teja','Teja','Teja vieja')))
    for s_ in (-1,1):
        x = s_*w/2
        f.face([(x,0.,h),(x,l,h),(x,l/2,h+.02+rise)][::s_],tono)
    f.tube((-w/2-.03,l/2,h+.05+rise),(w/2+.03,l/2,h+.05+rise),.04,'Teja vieja',n=5)
    x = w*rng.uniform(-.3,.3)
    f.box(x,.62*l,h+rise+.12,.2,.2,.4,tono)
    f.box(x,.62*l,h+rise+.34,.26,.26,.04,'Teja')
    return h+rise


def terraza(f, x, d, z, p, s, tono, rng, tela):
    """One balcony of a block: open below an awning, or glazed in by its owners."""
    f.box(x,-.19*s+d,z+.05*s,.98*p,.4*s,.08*s,'Imposta')
    placa(f,x,d-.008,z+.5*s,.84*p,.82*s,vidrio(rng))
    kind = rng.random()
    if kind < .3:
        f.box(x,d-.19*s,z+.24*s,.96*p,.38*s,.32*s,tono)
        f.box(x,d-.19*s,z+.66*s,.95*p,.37*s,.54*s,rng.choice(vidrios[:3]+['Cristalera 0']))
        for i in range(5):
            f.box(x+.95*p*(i/4-.5),d-.375*s,z+.66*s,.035*s,.03*s,.54*s,'Blanco')
        f.box(x,d-.19*s,z+.955*s,.98*p,.41*s,.06*s,'Blanco')
        return
    f.box(x,d-.37*s,z+.22*s,.98*p,.045*s,.3*s,tono)
    f.box(x,d-.37*s,z+.42*s,.98*p,.03*s,.03*s,'Aluminio')
    for q in (-1,1):
        f.box(x+q*.47*p,d-.2*s,z+.22*s,.045*s,.36*s,.3*s,tono)
    if kind < .84:
        toldo(f,x,d-.02,z+.99*s,.96*p,rng.choice((.46,.5,.34))*s,rng.choice((.2,.3,.36))*s,
              tela if rng.random() < .9 else rng.choice(('Beige','Azul','Naranja','Blanco')))
    elif kind < .93:                                       # washing
        for i in range(4):
            placa(f,x+p*(-.3+.2*i),d-.4*s,z+(.62-.03*(i%2))*s,.14*p,.26*s,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))


def bloque(f, w, l, n, rng, s=.62, tono='Ladrillo', bajos=True, techo='teja', fine=True, tela='Toldo'):
    """A long brick block of the seventies, its front full of windows and terraces."""
    low = (1.05 if bajos else .35)*s
    top = low+n*s
    f.box(0.,l/2,top/2-.3,w,l,top+.6,tono)
    m = max(3,3*round(w/(3.5*s)))
    p = w/m
    for i in range(m if bajos else 0):                     # shops, doorways and their awnings
        x = w*((i+.5)/m-.5)
        if i%6 == 4:
            placa(f,x,-.012,.45*s,.62*p,.88*s,'Imposta')
            placa(f,x,-.02,.42*s,.4*p,.8*s,vidrios[3])
            f.box(x,-.12*s,.94*s,.9*p,.36*s,.07*s,'Hormigón')
            continue
        placa(f,x,-.012,.42*s,.86*p,.7*s,vidrio(rng,True))
        f.box(x,-.03,.86*s,.9*p,.06,.17*s,rng.choice(('Rojo','Azul','Verde','Blanco','Amarillo','Gris oscuro','Naranja')))
        if fine and rng.random() < .4:
            toldo(f,x,-.06,.8*s,.88*p,.5*s,.18*s,rng.choice(('Rojo','Verde','Beige','Azul','Toldo')))
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.09*s,'Imposta')
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                terraza(f,x,0.,z,p,s,tono,rng,tela)
                continue
            placa(f,x,-.02,z+.53*s,.56*p,.62*s,'Imposta')
            placa(f,x,-.026,z+.53*s,.46*p,.52*s,vidrio(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.032,z+.79*s-shut/2,.46*p,shut,'Persiana')
            if fine and rng.random() < .16:
                f.box(x+.1*p,-.1*s,z+.13*s,.3*p,.16*s,.17*s,'Blanco')
    for q in (-1,1):                                       # the ends: brick, with one line of small windows
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(n):
            for x in (-.22*l,.2*l):
                placa(g,x,-.02,low+(j+.55)*s,.3*s,.46*s,'Imposta')
                placa(g,x,-.026,low+(j+.55)*s,.22*s,.38*s,vidrio(rng))
    if techo == 'teja':
        cuatro_aguas(f.child(0.,l/2),w,l,top+.04,.15*l,rng.choice(('Teja','Teja vieja')),.14)
        lift = top+.12*l
    else:
        f.box(0.,l/2,top+.02,w-.06,l-.06,.05,rng.choice(('Grava','Terraza')))
        for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w/2+.03,l/2,.06,l),(w/2-.03,l/2,.06,l)):
            f.box(x,d,top+.12,a,b,.26,tono)
            f.box(x,d,top+.26,a+.03,b+.03,.03,'Imposta')
        lift = top
    for i in range(max(2,round(w/2.4))):
        x = w*((i+.5)/max(2,round(w/2.4))-.5)
        f.box(x,.6*l,lift+.25*s,.9*s,.7*s,.9*s,tono)
        f.box(x,.6*l,lift+.72*s,s,.8*s,.05,'Imposta')
        a = x+.75*s
        f.tube((a,.55*l,lift),(a,.55*l,lift+1.5*s),.012,'Aluminio',n=3)
        for k in range(4):
            f.tube((a-.16*s,.55*l,lift+(1.16+.09*k)*s),(a+.16*s,.55*l,lift+(1.16+.09*k)*s),.008,'Aluminio',n=3)
    return top


# --- The railway -----------------------------------------------------------------------------------

via = curva([(-9.,4.8),(-7.,6.4),(-5.1,8.9),(-3.9,12.2),(-3.3,16.),(-3.1,20.),(-3.1,26.)],.3)


def coche(f, l, cabina=0):
    """A car of the white and red suburban train, along x. cabina=1 rounds off the end at +x, -1 the other."""
    def corte(x, k, h):
        return [(x,y*k,.16+(z-.16)*h) for y,z in ((-.46,.16),(.46,.16),(.5,.4),(.5,.96),(.4,1.14),(.16,1.2),(-.16,1.2),(-.4,1.14),(-.5,.96),(-.5,.4))]
    a, b = -l/2, l/2
    rows = [corte(a,1.,1.),corte(b,1.,1.)]
    if cabina > 0:
        rows = [corte(a,1.,1.),corte(b-.5,1.,1.),corte(b-.12,.94,.8),corte(b,.86,.46)]
    elif cabina < 0:
        rows = [corte(a,.86,.46),corte(a+.12,.94,.8),corte(a+.5,1.,1.),corte(b,1.,1.)]
    n = len(rows[0])
    for r,(p,q) in enumerate(zip(rows,rows[1:])):
        nose = cabina and (r > 0 if cabina > 0 else r < 2)
        for i in range(n):
            j = (i+1)%n
            mat = 'Tren rojo' if i in (1,9) else 'Tren blanco'
            if nose:
                mat = 'Tren interior' if 2 <= i <= 8 and (r == 1) else 'Tren rojo'
            f.face([p[i],q[i],q[j],p[j]],mat)
    f.face(rows[0][::-1],'Tren rojo' if cabina < 0 else 'Gris oscuro')
    f.face(rows[-1],'Tren rojo' if cabina > 0 else 'Gris oscuro')
    lo, hi = a+(.6 if cabina < 0 else .12), b-(.6 if cabina > 0 else .12)
    for s in (-1,1):
        g = f.child(0.,s*.5,0.,0. if s < 0 else 180.)
        for i in range(6):
            x = s*-1*(lo+(hi-lo)*(i+.5)/6) if s > 0 else lo+(hi-lo)*(i+.5)/6
            if i in (1,4):
                placa(g,x,-.012,.62,.46,.86,'Tren rojo')
                placa(g,x,-.02,.74,.32,.42,'Tren interior')
            else:
                placa(g,x,-.012,.74,.62,.34,'Tren interior')
    for x in (a+.75,b-.75):
        f.box(x,0.,.1,.9,.8,.16,'Gris oscuro')
    f.box(0.,0.,1.22,.5*l,.5,.07,'Gris')


def ferrocarril():
    f = Frame('Vía')
    line = via[2:]
    franja(f,line,-1.,1.,villa+.03,'Balasto')
    for i,p in enumerate(line):
        if i%2 == 0 and p[1] < 16.:
            f.child(p[0],p[1],villa+.05,degrees(p[2])).box(0.,0.,0.,.16,1.4,.05,'Hormigón')
    for r in (-.42,.42):
        franja(f,line,r-.03,r+.03,villa+.1,'Zinc')
    e = via[2]
    g = Frame('Vía',e[0],e[1],villa,degrees(e[2]))        # the line ends here
    for s in (-1,1):
        g.beam((0.,s*.4,.05),(.0,s*.4,.62),.1,.1,'Rojo')
        g.tube((.5,s*.4,.05),(0.,s*.4,.55),.04,'Rojo',n=4)
    g.box(-.05,0.,.6,.12,1.2,.18,'Rojo')
    for k,(c,end) in enumerate(((13,-1),(30,0),(47,1))):
        p, q = via[c-8], via[c+8]
        mid = (p[0]+q[0])/2, (p[1]+q[1])/2
        coche(Frame('Cercanías',mid[0],mid[1],villa+.08,degrees(atan2(q[1]-p[1],q[0]-p[0]))),4.9,end)
    for c in (4,22,40):                                    # masts and wires
        p = via[c]
        g = Frame('Catenaria',p[0],p[1],villa,degrees(p[2]))
        g.tube((0.,1.05,0.),(0.,1.05,2.05),.035,'Zinc',n=5)
        g.tube((0.,1.05,1.86),(0.,-.1,1.86),.018,'Zinc',n=4)
        g.tube((0.,1.05,1.5),(0.,.2,1.84),.012,'Zinc',n=3)
    w = Frame('Catenaria')
    for p,q in zip(via[3::6],via[9::6]):
        for z in (1.62,1.84):
            w.tube((p[0],p[1],villa+z),(q[0],q[1],villa+z),.008,'Hierro',n=3)
    # The platform on the far side, below its canopy.
    a = Frame('Estación')
    part = via[4:40]
    muro(a,[(p[0],p[1],p[2]) for p in part],-.62,villa-.1,villa+.3,1.5,'Hormigón','Losa')
    franja(a,part,-.78,-.62,villa+.31,'Amarillo')
    for c in range(6,38,6):
        p = via[c]
        g = Frame('Estación',p[0],p[1],villa+.3,degrees(p[2]))
        g.tube((0.,1.5,0.),(0.,1.5,1.5),.045,'Tren rojo',n=6)
        g.beam((0.,1.5,1.4),(0.,.75,1.6),.05,.05,'Tren rojo')
    franja(a,part,-2.4,-.7,villa+1.92,'Chapa blanca')
    franja(a,[(p[0],p[1],p[2]) for p in part],-2.4,-.7,villa+1.9,'Chapa blanca')
    for p,q in zip(part,part[1:]):
        u, v = al_lado(p,-.7), al_lado(q,-.7)
        a.face([(*u,villa+1.78),(*v,villa+1.78),(*v,villa+1.94),(*u,villa+1.94)],'Tren rojo')
    for c in (10,24):
        x, d = al_lado(via[c],-1.5)
        a.light('Andén',(x,d,villa+1.6),9.,.15,'fff0d6')


# --- The far shore -----------------------------------------------------------------------------------

def orilla_d(x):
    """Depth of the walled shore at x."""
    return float(np.interp(x,[p[0] for p in muelle],[p[1] for p in muelle]))


def farola(f, h=1.5, watts=0., arms=1):
    """A lamp post with a lantern, or with two."""
    f.tube((0.,0.,0.),(0.,0.,.14),.05,'Hierro',.035,n=6)
    f.tube((0.,0.,.14),(0.,0.,h),.022,'Hierro',.016,n=5)
    for s in (-1,1) if arms == 2 else (0,):
        x, z = s*.2, h-(.06 if s else 0.)
        if s:
            f.tube((0.,0.,h-.2),(x,0.,z),.012,'Hierro',n=3)
        f.tube((x,0.,z),(x,0.,z+.15),.045,'Farol',.07,n=6)
        f.tube((x,0.,z+.15),(x,0.,z+.23),.085,'Hierro',.015,n=6)
    if watts:
        f.light('Farola',(0.,-.18,h-.08),watts,.08,'ffc583')


def banco(f, k=1.):
    """A slatted park bench, seen from its front."""
    for i in range(3):
        f.box(0.,k*(-.09+.085*i),k*.24,k*.98,k*.065,k*.03,'Madera')
    for i in range(2):
        f.box(0.,k*.13,k*(.36+.1*i),k*.98,k*.025,k*.075,'Madera')
    for s in (-1,1):
        f.box(s*k*.38,k*.01,k*.12,k*.04,k*.24,k*.23,'Hierro')
        f.beam((s*k*.38,k*.13,k*.2),(s*k*.38,k*.15,k*.5),k*.035,k*.03,'Hierro')


def sombrilla(f, tela, rng, r=.62, h=1.12):
    """A parasol over a table with chairs, and somebody at it."""
    f.tube((0.,0.,0.),(0.,0.,h+.16),.018,'Aluminio',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.2)],tela if i%2 else 'Blanco')
        f.face([(*p,h-.06),(*q,h-.06),(*q,h),(*p,h)],tela)
    f.tube((0.,0.,.36),(0.,0.,.39),.23,'Blanco',n=9)
    for a in (.4,2.5,4.5):
        u, v = .42*cos(a), .42*sin(a)
        f.box(u,v,.2,.17,.17,.03,'Aluminio')
        f.box(u*1.2,v*1.2,.3,.05,.17,.22,'Aluminio')
        if rng.random() < .75:
            f.tube((u,v,.2),(u,v,.46),.075,rng.choice(ropa),.06,n=6)
            f.lump(u,v,.53,.05,.05,.06,'Piel',n=6)
            f.lump(u*1.03,v*1.03,.55,.055,.055,.045,'Pelo',n=6)


def turismo(f, l, lak):
    """A car, nose towards +x."""
    f.box(0.,0.,.16*l,l,.42*l,.14*l,lak)
    low, top = [(-.42*l,-.2*l),(.27*l,-.2*l),(.27*l,.2*l),(-.42*l,.2*l)], [(-.31*l,-.165*l),(.1*l,-.165*l),(.1*l,.165*l),(-.31*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.23*l),(*low[j],.23*l),(*top[j],.355*l),(*top[i],.355*l)],'Tren interior')
    f.box(-.105*l,0.,.363*l,.43*l,.35*l,.025*l,lak)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.18*l,.01*l,.08*l,.045*l,'Farol')
        f.box(-.5*l,s*.14*l,.18*l,.01*l,.08*l,.045*l,'Piloto')


def autobús(f, l):
    """A green bus of the regional lines, nose towards +x."""
    f.box(0.,0.,.155*l,l,.215*l,.17*l,'Bus')
    f.box(0.,0.,.2*l,l*1.004,.222*l,.085*l,'Tren interior')
    for i in range(7):
        f.box((i/6-.5)*.97*l,0.,.2*l,.014*l,.226*l,.087*l,'Bus')
    f.box(0.,0.,.255*l,.99*l,.21*l,.03*l,'Blanco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.112*l,.045*l),.045*l,'Goma',n=9)
    for s in (-1,1):
        f.box(.5*l,s*.075*l,.1*l,.01*l,.03*l,.02*l,'Farol')
        f.box(-.5*l,s*.08*l,.1*l,.01*l,.02*l,.03*l,'Piloto')


def jardines(rng):
    """The lawns between the promenade and the street: a path to the station, hedges and small trees."""
    cinta('Senda',curva([(-9.8,1.),(-10.6,2.6),(-10.4,4.2),(-9.6,5.2)],.4),1.1,'Arena')
    seto = Frame('Clipped hedges • setos')
    for a,b in (((-21.6,2.6),(-12.6,4.3)),((13.6,2.6),(22.6,.2)),((-7.8,3.4),(-4.6,5.8))):
        n, turn = round(hypot(b[0]-a[0],b[1]-a[1])/.3), degrees(atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            t = (i+.5)/n
            x, d = a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])
            g = seto.child(x,d,suelo(x,d),turn)
            g.box(0.,0.,.2,.3,.34,.5,'Encina 3')
            for k in range(5):
                g.lump(rng.uniform(-.15,.15),rng.choice((-.14,0.,.14)),rng.uniform(.3,.46),.1,.08,.08,'Encina %d'%rng.choice((3,4,5)),rng,n=5,bands=3)
    for x,d,h,family in ((-17.6,1.2,2.4,'Plátano'),(-15.,2.,2.,'Cercis'),(-12.,1.6,2.2,'Encina'),(17.6,-.6,2.3,'Plátano'),
                         (-13.6,10.2,2.4,'Plátano'),(-8.,10.6,2.2,'Cercis'),(-6.2,3.6,1.7,'Plátano'),(-15.8,10.6,2.5,'Plátano'),
                         (-11.6,9.4,2.3,'Encina'),(-9.6,8.6,1.9,'Plátano'),(-19.4,2.,2.2,'Plátano'),(20.4,-1.8,2.4,'Cercis')):
        arbol('Jardines',x,d,h,.4*h,family,rng,6)


def quiosco(rng):
    """The kiosk on the promenade and its tables."""
    x, d = -6.9, orilla_d(-6.9)+1.9
    f = Frame('Quiosco',x,d,.08,-6.)
    for k in range(8):
        a = 2*pi*(k+.5)/8
        g = f.child(.62*cos(a),.62*sin(a),0.,degrees(a)+90.)
        g.box(0.,.02,.28,.5,.05,.56,'Toldo')
        placa(g,0.,.0,.78,.44,.42,vidrios[4])
        g.box(.25,.02,.55,.05,.06,1.1,'Blanco')
    for (r,z),(q,w) in zip(((.95,1.08),(.9,1.12),(.4,1.42)),((.9,1.12),(.4,1.42),(.08,1.66))):
        f.tube((0.,0.,z),(0.,0.,w),r,'Zinc',q,n=8)
    f.lump(0.,0.,1.7,.06,.06,.09,'Zinc',n=6)
    for i,(u,v) in enumerate(((-1.9,-.4),(-3.2,.3),(1.8,-.5),(3.,.1),(-2.2,.95),(4.3,-.3))):
        sombrilla(Frame('Terraza del quiosco',x+u,orilla_d(x+u)+1.6+v,.07,rng.uniform(0.,90.)),('Rojo','Toldo','Amarillo')[i%3],rng)
    f.light('Quiosco',(0.,-1.,.95),9.,.15,'ffd49a')


def juegos():
    """A small playground."""
    x, d = 12.2, 1.6
    z = suelo(x,d)
    f = Frame('Juegos',x,d,z,-14.)
    f.tube((0.,0.,-.02),(0.,0.,.05),1.75,'Arena',n=22)
    for u in (-.3,.3):
        for v in (-.3,.3):
            f.tube((u-.4,v,0.),(u-.4,v,1.5),.04,'Azul',n=6)
    f.box(-.4,0.,.72,.72,.72,.06,'Madera')
    f.tube((-.4,0.,1.42),(-.4,0.,1.95),.58,'Rojo',.03,n=4)
    f.shape([(-.05,-.2,.74),(-.05,.2,.74),(.95,.2,.06),(.95,-.2,.06)],[(0,3,2,1)],'Amarillo')
    for v in (-.21,.21):
        f.beam((-.05,v,.8),(.95,v,.12),.1,.03,'Rojo')
    for i in range(4):
        f.box(-.86-.08*(3-i),0.,.15*(i+1),.12,.5,.04,'Naranja')
    for u in (-1.3,.5):                                    # swings
        for s in (-1,1):
            f.tube((u,1.+.3*s,0.),(u,1.,1.25),.03,'Rojo',n=5)
    f.tube((-1.3,1.,1.25),(.5,1.,1.25),.03,'Rojo',n=5)
    for u in (-.85,-.05):
        for s in (-.1,.1):
            f.tube((u+s,1.,1.25),(u+s,.86,.4),.008,'Hierro',n=3)
        f.box(u,.86,.4,.24,.12,.03,'Goma')


def escalinata():
    """The steps from the promenade up to the square."""
    f = Frame('Escalinata',4.4,0.,0.,-4.)
    for i in range(6):
        d, z = 2.75+.33*i, .09*(i+1)+.02
        f.box(0.,d+.6,z-.15,3.,1.2,.3,'Losa clara' if i%2 else 'Granito')
    for s in (-1,1):
        f.box(s*1.64,3.7,.3,.26,2.3,.86,'Granito')
        f.tube((s*1.64,2.75,.72),(s*1.64,2.75,.98),.2,'Caliza',.28,n=10)
        g = f.child(s*1.64,2.75,1.02,name='Terrace flowers • escalinata')
        r = Random(4+s)
        for k in range(9):
            a = 2.4*k
            g.lump(.16*cos(a),.16*sin(a),.03+.05*(k%2),.1,.1,.09,'Flor %d'%r.choice((0,0,1,3)),r,n=5,bands=2)


def talud(rng):
    """Beds on the slope below the church."""
    f = Frame('Terrace flowers • talud')
    for (x0,x1),tones in (((-3.,2.6),(0,3,4)),((6.2,9.8),(1,3,6))):
        n = round((x1-x0)/.17)
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n
            for j,tone in enumerate(tones):
                d = orilla_d(x)+3.35+.42*j+rng.uniform(-.07,.07)
                z = suelo(x,d)
                f.lump(x+rng.uniform(-.05,.05),d,z+.06,.12,.12,.1,'Plátano %d'%rng.choice((2,3,4)),rng,n=5,bands=2)
                for _ in range(2):
                    f.lump(x+rng.uniform(-.09,.09),d+rng.uniform(-.1,.1),z+.15,.07,.07,.055,'Flor %d'%tone,rng,n=5,bands=2)


def paseo(rng):
    """The walled shore with its promenade, trees, lamps and benches."""
    f = Frame('Muelle')
    muro(f,muelle,0.,-1.2,.1,.4,'Granito')
    franja(f,muelle,-2.6,-.4,.06,'Losa clara')
    for p in (muelle[0],muelle[-1]):                       # a pier with an urn where the wall ends
        x, d = al_lado(p,-.35)
        f.box(x,d,-.1,.95,.95,1.5,'Granito')
        f.box(x,d,.68,1.1,1.1,.09,'Caliza')
        f.tube((x,d,.72),(x,d,1.),.2,'Caliza',.32,n=10)
        g = Frame('Terrace flowers • muelle',x,d,1.05)
        for k in range(9):
            g.lump(.2*cos(2.4*k),.2*sin(2.4*k),.03+.05*(k%2),.12,.12,.1,'Flor %d'%(0,3,4)[k%3],rng,n=5,bands=2)
    for p in muelle[3::4]:                                 # railing
        x, d = al_lado(p,-.18)
        f.tube((x,d,.1),(x,d,.52),.018,'Hierro',n=4)
    for z in (.3,.51):
        for p,q in zip(muelle[3::4],muelle[7::4]):
            f.tube((*al_lado(p,-.18),z),(*al_lado(q,-.18),z),.01,'Hierro',n=3)
    for i,x in enumerate((-14.6,-12.2,-9.,-4.6,-2.2,8.2,10.4,12.8,15.2)):
        arbol('Paseo %d'%int(x > 0.),x,orilla_d(x)+2.5,rng.uniform(2.3,2.8),rng.uniform(.85,1.05),('Plátano','Cercis','Plátano')[i%3],rng,7)
    for i,x in enumerate((-13.4,-10.9,-7.8,-5.4,-3.2,-.8,1.6,4.,7.2,9.6,12.,14.4)):
        farola(Frame('Farolas',x,orilla_d(x)+.62,.06),1.5,11.)
    for x in (-13.2,-11.,-1.9,.6,2.3,7.,9.6,11.6,13.8):
        banco(Frame('Bancos',x,orilla_d(x)+2.2,.06,rng.uniform(-6.,6.)))
    spots = [(x,orilla_d(x)+rng.uniform(.9,2.),rng.choice((1,2,2,3))) for x in (-12.2,-7.1,-5.2,-3.7,-1.6,.6,1.9,3.3,5.2,6.6,8.,9.4,10.8,13.)]
    gente('paseo',spots,rng,.58,.06)


def plaza(rng):
    """The Plaza del Pradillo and the ground around the church."""
    f = Frame('Plaza del Pradillo')
    for loop,mat,z in (([(-5.,7.6),(-2.4,5.),(1.6,4.5),(4.2,4.5),(7.6,4.2),(12.2,3.),(13.6,9.6),(11.,14.),(-2.6,14.2)],'Losa',.02),):
        f.face([(x,d,villa+z) for x,d in loop],mat)
    fuente(6.6,5.9)
    torrejón(8.1,7.5)
    for x,d in ((9.9,5.),(10.2,8.4),(12.,6.),(-3.4,6.2)):
        arbol('Plaza',x,d,1.9,.72,rng.choice(('Plátano','Encina')),rng,5,z=villa)
    for i,(x,d) in enumerate(((5.,5.3),(8.3,4.7),(11.8,4.6),(-1.6,5.6))):
        farola(Frame('Farolas',x,d,villa),1.6,10. if i < 3 else 0.,2)
    gente('plaza',[(5.5,6.6,2),(6.,4.6,3),(7.7,5.6,2),(7.4,4.5,1),(6.9,7.9,2),(9.2,6.,3),(4.4,4.9,2),(3.2,5.,2),(-1.2,5.3,2),(8.9,4.4,2),
                   (6.,9.4,2),(8.,9.6,3),(10.9,5.6,2)],rng,.58,villa)
    f.tube((9.2,9.,villa),(9.2,9.,villa+3.5),.035,'Aluminio',.02,n=6)
    f.lump(9.2,9.,villa+3.54,.05,.05,.05,'Bronce',n=6)
    tricolour('Bandera',9.22,9.,villa+3.46,1.15,['c60b1e']*2+['ffc400']*5+['c60b1e']*2,.2)
    for i,(x,d) in enumerate(((11.3,8.4),(12.6,7.6),(9.6,9.8))):
        sombrilla(Frame('Terraza de la plaza',x,d,villa,20.*i),('Rojo','Beige','Rojo')[i],rng)


def calle(line, half, rng, cars, name='Calle'):
    """A street with parked and moving cars."""
    f = Frame(name)
    franja(f,line,-half-.55,half+.55,villa+.03,'Losa clara')
    franja(f,line,-half,half,villa+.045,'Asfalto')
    for i in range(0,len(line)-2,4):
        franja(f,line[i:i+3],-.025,.025,villa+.055,'Blanco')
    for i,(t,side,kind) in enumerate(cars):
        p = line[round(t*(len(line)-1))]
        x, d = al_lado(p,side*.5*half if kind != 'aparcado' else side*(half-.24))
        g = Frame('Coches',x,d,villa+.05,degrees(p[2])+(180. if side < 0 else 0.))
        if kind == 'bus':
            autobús(g,3.4)
        else:
            turismo(g,1.32,rng.choice(('Blanco','Blanco','Gris','Gris oscuro','Rojo','Azul','Marino','Negro','Beige')))


# --- The lake -----------------------------------------------------------------------------------------

def chorro(f, h, reach, n, rng, r, a0=0., fan=2*pi):
    """A jet: strands that rise together, bend over and fall as drops."""
    for i in range(n):
        a, k, w = a0+fan*(((i*.618)%1.)-.5), rng.uniform(.8,1.), reach*rng.uniform(.75,1.15)
        def at(t):
            return w*t*cos(a), w*t*sin(a), 4.*k*h*t*(1.-t)
        ts = (0.,.1,.2,.3,.4,.5,.58,.66)
        for p,q in zip(ts,ts[1:]):
            f.tube(at(p),at(q),r*(1.-.5*p),'Espuma',r*(1.-.5*q),n=4)
        for j in range(9):
            t = .66+.34*(j+rng.random())/9
            x, y, z = at(t)
            f.lump(x+rng.gauss(0.,.35*r),y+rng.gauss(0.,.35*r),z,.75*r,.75*r,r*rng.uniform(1.2,2.8),'Espuma',n=4,bands=2)


def fuentes(rng):
    """The jets, lit from below at night: a tall plume inside a ring of low arcs."""
    x, d, h = surtidores[0]
    f = Frame('Surtidores',x,d,nivel)
    for share,reach,n in ((1.,.045,16),(.82,.085,18),(.56,.13,16)):
        chorro(f,share*h,reach*h,n,rng,.021)
    f.tube((0.,0.,-.05),(0.,0.,.12),.12,'Zinc',n=8)
    f.light('Surtidores',(0.,-.9,.25),26.,.15,'cfe6ff',(0.,0.,3.))
    for a in (.4,1.6,2.8):
        f.light('Surtidores',(2.6*cos(a),-2.6*sin(a),.35),9.,.12,'bfdcff')
    for u,v,k in surtidores[1:]:
        g = Frame('Surtidores',u,v,nivel)
        chorro(g,k,1.75,5,rng,.017,atan2(d-v,x-u),.1)
        g.tube((0.,0.,-.05),(0.,0.,.08),.05,'Zinc',n=6)


def barca(f, l, tono, rng, crew=2):
    """A rowing boat with its oars, bow towards +x."""
    last = None
    for u,b,h in ((-.48,.62,1.02),(-.36,.86,.9),(-.12,1.,.8),(.14,.94,.8),(.34,.62,.94),(.5,.03,1.24)):
        r, top = .185*l*b, .15*l*h
        rail = [(u*l,s*r*w,z) for s,w,z in ((-1,1.05,top),(-1,.95,.35*top),(-1,.3,-.05*l),(1,.3,-.05*l),(1,.95,.35*top),(1,1.05,top))]
        if last:
            for j in range(5):
                f.face([last[j],last[j+1],rail[j+1],rail[j]][::-1],tono)
                p, q = ([(x,y*.9,max(z*.94,.03*l)) for x,y,z in e] for e in (last,rail))
                f.face([p[j],p[j+1],q[j+1],q[j]],'Tablas')
            for j in (0,5):
                f.tube(last[j],rail[j],.014*l,'Blanco',n=4)
        else:
            f.face(rail,tono)
        last = rail
    for u in (-.3,-.02,.22):
        f.box(u*l,0.,.1*l,.09*l,.31*l,.022*l,'Madera')
    for s in (-1,1):
        f.tube((-.04*l,s*.1*l,.2*l),(-.12*l,s*.62*l,.0),.011*l,'Madera',n=4)
        f.box(-.13*l,s*.66*l,-.005*l,.05*l,.14*l,.014*l,'Tablas')
    for i in range(crew):
        g = f.child((-.02,-.3,.24)[i]*l,(0.,.04,-.03)[i]*l,.11*l,90. if i else -90.)
        coat = rng.choice(('Rojo','Blanco','Azul','Amarillo','Naranja','Rosa'))
        k = .56 if i < 2 else .42
        g.tube((0.,0.,0.),(0.,0.,.42*k),.13*k,coat,.14*k,n=7)
        for s in (-1,1):
            g.tube((s*.07*k,0.,.06*k),(s*.08*k,-.3*k,.08*k),.06*k,'Marino',n=5)
            g.tube((s*.15*k,0.,.36*k),(s*.18*k,-.24*k,.24*k),.04*k,'Piel',n=4)
        g.lump(0.,0.,.54*k,.085*k,.09*k,.11*k,'Piel',n=7)
        g.lump(0.,.02*k,.585*k,.095*k,.095*k,.085*k,rng.choice(('Pelo','Pelo','Pelo claro','Beige')),n=7)


def ánade(f, k, blanco=False):
    """A duck on the water: a mallard, or a white one."""
    a = 'Blanco' if blanco else 'Gris'
    f.lump(0.,0.,.06*k,.22*k,.12*k,.1*k,a,n=8,bands=4)
    f.lump(-.17*k,0.,.1*k,.1*k,.07*k,.05*k,a if blanco else 'Negro',n=6)
    if not blanco:
        f.lump(.12*k,0.,.07*k,.1*k,.105*k,.09*k,'Madera',n=7)
    f.tube((.16*k,0.,.1*k),(.2*k,0.,.24*k),.045*k,a if blanco else 'Ánade',n=6)
    f.lump(.21*k,0.,.27*k,.07*k,.055*k,.055*k,a if blanco else 'Ánade',n=7)
    f.box(.29*k,0.,.26*k,.08*k,.05*k,.02*k,'Pico')


def embarcadero(rng):
    """The landing stage with its rowing boats and the hut where they are let."""
    x0, d0, turn, l = 11.8, -36.6, 158., 8.4
    f = Frame('Embarcadero',x0,d0,nivel,turn)
    n = round(l/.24)
    for i in range(n):
        f.box((i+.5)*l/n-.8,0.,.36,l/n-.03,1.3,.06,'Tablas' if i%5 else 'Madera')
    for s in (-1,1):
        f.box(l/2-.8,s*.5,.28,l,.1,.1,'Corteza')
        for i in range(6):
            u = -.4+i*(l-.7)/5
            f.tube((u,s*.68,-.8),(u,s*.68,.72),.07,'Corteza',n=7)
            f.tube((u,s*.68,.72),(u,s*.68,.77),.078,'Blanco',n=7)
    tones = 'Rojo','Blanco','Azul','Toldo','Amarillo','Blanco','Rojo','Celeste'
    for i in range(8):
        s = -1 if i%2 else 1
        barca(f.child(1.5+1.55*(i//2),s*1.95,.04,-90.*s+rng.uniform(-6.,6.)),1.8,tones[i],rng,0)
    for u,v in ((1.2,.2),(3.1,-.25),(3.6,.1),(6.2,-.1)):
        persona(f.child(u,v,.39,rng.uniform(0.,360.)),rng,.62)
    farola(f.child(7.2,-.45,.38),1.3,14.)
    x, d = 13.9, -39.4
    g = Frame('Caseta de barcas',x,d,suelo(x,d)-.05,-32.)
    g.box(0.,0.,.62,2.1,1.5,1.24,'Tablas')
    for i in range(9):
        g.box(-1.+.25*i,-.755,.62,.03,.02,1.2,'Madera')
    cuatro_aguas(g,2.1,1.5,1.24,.56,'Teja',.22)
    placa(g,-.42,-.77,.72,.8,.5,vidrios[4])
    g.box(-.42,-.86,.45,.96,.24,.05,'Madera')
    placa(g,.6,-.77,.55,.5,1.,'Toldo')
    toldo(g,-.42,-.76,1.12,1.,.5,.2,'Rojo')


def flota(rng):
    """Boats and ducks on the water."""
    tones = 'Rojo','Azul','Blanco','Toldo','Amarillo','Rojo','Blanco'
    for i,(x,d,yaw,l) in enumerate(barcas):
        barca(Frame('Barcas',x,d,nivel+.03,yaw),l,tones[i],rng,2 if i%3 else 3)
    f, swum = Frame('Ánades'), []
    for x,d,n,blanco in ((-9.6,-27.4,4,0),(-5.6,-35.8,5,0),(1.6,-37.2,4,1),(10.6,-24.6,4,0),(-13.8,-9.,3,1),(5.4,-19.4,3,0),(12.4,-6.8,4,0),
                         (-2.2,-20.6,3,0)):
        for i in range(n):
            for _ in range(20):
                u, v = x+rng.uniform(-1.3,1.3), d+rng.uniform(-1.,1.)
                if all(hypot(u-a,v-b) > .75 for a,b in swum):
                    break
            swum.append((u,v))
            ánade(f.child(u,v,nivel,rng.uniform(-40.,40.)+(180. if x > 5. else 0.)),1.25 if d < -20. else 1.,blanco and i != 1)


# --- The near shore -----------------------------------------------------------------------------------

senda = curva([(-21.,-24.),(-19.4,-31.6),(-16.4,-38.2),(-11.9,-42.4),(-6.2,-44.5),(0.,-45.2),(6.6,-44.5),(12.6,-42.2),(17.2,-38.4),
               (19.4,-32.),(20.6,-24.),(20.9,-14.),(19.4,-7.4),(15.4,-3.6)],.6)


def cinta(name, line, w, mat, lift=.035, o=0.):
    """A ribbon over the ground along a sampled line."""
    f = Frame(name)
    edges = [[al_lado(p,o+k*w) for k in (-.5,0.,.5)] for p in line]
    for a,b in zip(edges,edges[1:]):
        for i in (0,1):
            f.face([(*q,suelo(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])],mat)


def cañaveral(rng):
    """Reed beds along the natural shore, open where one comes to the water."""
    for i,p in enumerate(natural[4:-3]):
        x, d = p[:2]
        if hypot(x-11.8,d+37.) < 2.6 or -3.6 < x < 4.6 and d < -38.:
            continue
        thick = .5+.5*sin(.47*i+1.3*sin(.21*i))
        for _ in range(round(16.*max(0.,thick-.12))):
            a, b = al_lado(p,rng.uniform(-1.,1.3))
            a, b = a+rng.uniform(-.4,.4), b+rng.uniform(-.4,.4)
            f = Frame('Crown clusters • carrizo %d'%(2*int(x > 0.)+int(d < -28.)),a,b,max(nivel-.1,suelo(a,b)),rng.uniform(-25.,25.))
            carrizo(f,rng.uniform(1.,1.6)*(1.+.004*max(0.,-d)),rng)


def lavanda(f, x, d, r, rng, tone=6):
    """A cushion of lavender in flower."""
    z = suelo(x,d)
    f.lump(x,d,z+.3*r,.8*r,.8*r,.42*r,'Encina %d'%rng.choice((4,5)),rng,n=7)
    for i in range(26):
        a, q = 2.39996*i, r*sqrt((i+.5)/26)
        u, v = x+.72*q*cos(a), d+.72*q*sin(a)
        p, w = x+1.15*q*cos(a), d+1.15*q*sin(a)
        h = z+r*(1.02-.42*(q/r)**2)*rng.uniform(.88,1.1)
        f.face([(u-.012,v,z+.3*r),(u+.012,v,z+.3*r),(p,w,h)],'Encina 5')
        f.face([(p-.05*r,w,h-.2*r),(p+.05*r,w,h-.2*r),(p+.03*r,w,h+.1*r),(p-.03*r,w,h+.1*r)],'Flor %d'%tone)


def ciclista(f, h, rng):
    """A cyclist riding towards +x."""
    for x in (-.32,.32):
        f.tube((x*h,-.012*h,.2*h),(x*h,.012*h,.2*h),.2*h,'Goma',n=12)
        f.tube((x*h,-.022*h,.2*h),(x*h,.022*h,.2*h),.155*h,'Gris',n=12)
    f.line([(-.32*h,0.,.2*h),(-.08*h,0.,.55*h),(.26*h,0.,.57*h),(.32*h,0.,.2*h)],.02*h,rng.choice(('Rojo','Azul','Negro','Toldo')),n=4)
    for s in (-1,1):
        f.line([(-.1*h,s*.05*h,.68*h),(.1*h,s*.06*h,.52*h),(.02*h,s*.06*h,(.26-.08*s)*h)],.045*h,'Marino',n=5)
        f.tube((.04*h,s*.09*h,h),(.25*h,s*.1*h,.7*h),.03*h,'Piel',n=4)
    f.tube((-.1*h,0.,.64*h),(.02*h,0.,1.06*h),.1*h,rng.choice(('Blanco','Amarillo','Rojo','Naranja')),.12*h,n=7)
    f.lump(.05*h,0.,1.17*h,.075*h,.07*h,.085*h,'Piel',n=7)
    f.lump(.04*h,0.,1.22*h,.09*h,.08*h,.06*h,rng.choice(('Blanco','Rojo','Amarillo')),n=7)


def merienda(x, d, rng, tela):
    """A picnic on a cloth."""
    f = Frame('Meriendas',x,d,suelo(x,d)+.05,rng.uniform(-30.,30.))
    for i in range(4):
        for j in range(3):
            a, b = -.8+.4*i, -.6+.4*j
            f.face([(a,b,.0),(a+.4,b,.0),(a+.4,b+.4,.0),(a,b+.4,.0)],tela if (i+j)%2 else 'Blanco')
    f.box(.1,0.,.12,.32,.2,.2,'Tablas')
    f.tube((-.3,.1,0.),(-.3,.1,.16),.04,'Toldo',.025,n=6)
    for i,(u,v) in enumerate(((-.75,-.35),(.72,.3),(-.55,.62),(.7,-.5))[:rng.randint(3,4)]):
        g = f.child(u,v,0.,degrees(atan2(v,u))+90.)
        coat = rng.choice(ropa)
        g.tube((0.,0.,.02),(0.,.03,.27),.09,coat,.08,n=7)
        for s in (-1,1):
            g.line([(s*.05,0.,.05),(s*.09,-.2,.14),(s*.08,-.34,.03)],.035,rng.choice(('Marino','Beige','Piel')),n=5)
        g.lump(0.,.02,.36,.055,.06,.07,'Piel',n=7)
        g.lump(0.,.035,.39,.062,.062,.055,rng.choice(('Pelo','Pelo claro','Pelo')),n=7)


def ribera(rng):
    """The path below the pines, with benches, lamps, lavender and visitors."""
    cinta('Senda',senda,1.7,'Arena')
    oeste = curva([(-21.,-24.),(-20.9,-14.),(-19.2,-6.8),(-15.6,-3.2)],.6)
    cinta('Senda',oeste,1.7,'Arena')
    for k in (-.93,.93):
        cinta('Senda • bordes',senda,.1,'Granito',.06,k)
        cinta('Senda • bordes',oeste,.1,'Granito',.06,k)
    def junto(t, r):
        p = senda[round(t*(len(senda)-1))]
        x, d = al_lado(p,r)
        return x, d, degrees(p[2])
    for t,r in ((.16,-1.5),(.33,-1.5),(.47,-1.45),(.57,-1.45),(.7,-1.5)):
        x, d, turn = junto(t,r)
        banco(Frame('Bancos',x,d,suelo(x,d),turn),1.12)
    for i,t in enumerate((.12,.24,.36,.46,.55,.65,.76,.87)):
        x, d, turn = junto(t,1.4 if i%2 else -1.3)
        farola(Frame('Farolas',x,d,suelo(x,d)),1.75,20.)
    f = Frame('Terrace flowers • lavanda')
    for t0,t1,r,tone in ((.26,.35,1.5,6),(.38,.45,1.5,6),(.49,.56,1.55,6),(.6,.68,1.5,6),(.29,.33,-1.6,4),(.5,.545,-1.7,6),(.62,.66,-1.65,3)):
        n = round((t1-t0)*len(senda)*.6/.5)
        for i in range(n):
            x, d, _ = junto(t0+(t1-t0)*(i+.5)/n,r+rng.uniform(-.14,.2)*(1 if r > 0 else -1))
            lavanda(f,x+rng.uniform(-.1,.1),d,rng.uniform(.3,.42),rng,tone)
    spots = [(*junto(t,rng.uniform(-.5,.5))[:2],n) for t,n in ((.2,2),(.29,1),(.345,3),(.4,2),(.44,1),(.485,2),(.53,2),(.59,3),(.64,1),
                                                               (.69,2),(.75,2),(.82,1))]
    gente('senda',spots,rng,.64)
    for t,way in ((.375,1),(.515,-1),(.62,1),(.8,-1)):
        x, d, turn = junto(t,.35*way)
        ciclista(Frame('Ciclistas',x,d,suelo(x,d)+.04,turn+(0. if way > 0 else 180.)),.62,rng)
    for x,d,tela in ((-14.8,-42.4,'Rojo'),(16.4,-42.8,'Azul'),(-16.6,-34.4,'Toldo'),(4.6,-48.4,'Rojo'),(-7.2,-48.3,'Azul')):
        merienda(x,d,rng,tela)
    # A post and rail fence of round timber along the front of the water.
    g = Frame('Valla de madera')
    line = [p for p in natural if p[1] < -35.4 and not hypot(p[0]-11.8,p[1]+37.) < 2.2]
    posts = [(*al_lado(p,1.45),suelo(*al_lado(p,1.45))) for p in line[::2]]
    for x,d,z in posts:
        g.tube((x,d,z-.1),(x,d,z+.5),.05,'Corteza pino',n=6)
    for (x,d,z),(u,v,w) in zip(posts,posts[1:]):
        if hypot(u-x,v-d) < 2.:
            for h in (.24,.43):
                g.tube((x,d,z+h),(u,v,w+h),.034,'Corteza pino',n=5)


def lejos_de(line, x, d):
    return min(hypot(x-p[0],d-p[1]) for p in line)


def retama(x, d, r, rng, tone=4):
    """A bush of broom in flower, or of white rockrose."""
    f = Frame('Crown clusters • matas %d'%int(x > 0.),x,d,suelo(x,d))
    first = len(f.parts.faces)
    for i in range(4):
        a = 2.4*i+rng.random()
        mechón(f,.42*r*cos(a)*(i > 0),.42*r*sin(a)*(i > 0),r*(.62 if i else .8),.62*r,.56*r,'Encina',rng.choice((3,4,4)),rng,26,.72)
    for i in range(46):
        a, c = 2.39996*i, rng.uniform(-.1,1.)
        q = r*1.03*sqrt(1.-c*c)
        leaf(f,(q*cos(a),q*sin(a),r*(.5+.86*c)),.17*r,.13*r,a+rng.uniform(-1.,1.),.05*r,'Flor %d'%tone)
    f.finish_crown(first)


def hierbas(rng):
    """Tufts of long grass, poppies and daisies on the near lawn, and bushes at its edges."""
    f, g = Frame('Crown clusters • hierbas'), Frame('Terrace flowers • amapolas')
    clumps = [(rng.uniform(-17.,17.),rng.uniform(-58.,-36.),rng.choice((0,0,3,4,6))) for _ in range(34)]
    for i in range(2600):
        if i%3:
            x, d, tone = clumps[i%34]
            x, d = x+rng.gauss(0.,.9), d+rng.gauss(0.,.7)
        else:
            x, d, tone = rng.uniform(-18.,18.), rng.uniform(-58.,-30.), 3
        if float(tierra([x],[d])[0]) < 1.1 or lejos_de(senda[::3],x,d) < 1.5:
            continue
        z, h, first = suelo(x,d), rng.uniform(.1,.24), len(f.parts.faces)
        for k in range(6):
            a = 2.4*k+rng.random()
            f.face([(x+.02*cos(a+1.6),d+.02*sin(a+1.6),z-.02),(x-.02*cos(a+1.6),d-.02*sin(a+1.6),z-.02),
                    (x+.55*h*cos(a),d+.55*h*sin(a),z+h*rng.uniform(.7,1.2))],
                   '%s %d'%rng.choice((('Plátano',3),('Plátano',4),('Encina',5),('Carrizo',4),('Carrizo',5))))
        f.finish_crown(first)
        if i%3 and i%2:
            g.lump(x,d,z+1.1*h,.06,.06,.045,'Flor %d'%tone,rng,n=5,bands=2)
    for x,d,r,tone in ((-17.9,-29.,.8,4),(-9.4,-51.6,.75,4),(-13.6,-54.4,.8,3),(9.6,-51.4,.75,3),(12.4,-54.,.8,4),(16.4,-34.6,.7,4),
                       (-17.4,-6.8,.8,4),(17.6,-7.6,.8,3),(18.4,-10.4,.7,4),(-18.4,-9.6,.7,3),(-3.,-54.2,.6,3),(1.8,-55.,.6,4),
                       (-19.6,-26.6,.7,3),(15.8,-37.4,.6,3),(-12.6,3.6,.5,3),(-10.,4.2,.55,4),(11.6,-52.4,.5,4),(-15.8,-49.4,.7,3),(17.,-46.4,.7,4)):
        retama(x,d,r,rng,tone)


def arboleda(rng):
    """Umbrella pines and holm oaks on the banks, poplars further back."""
    for i,(x,d,h,r) in enumerate(((-15.6,-30.6,6.2,3.1),(-13.,-34.6,5.2,2.6),(-16.,-39.2,6.,3.),(-11.4,-47.6,4.8,2.4),(-19.2,-34.,6.8,3.2),
                                  (13.4,-47.2,4.8,2.4),(17.2,-41.,5.8,2.9),(17.8,-29.6,5.6,2.8),(20.4,-36.,6.4,3.))):
        pino('Pinos %d'%int(x > 0.),x,d,h,r,rng)
    for x,d,h,r in ((-19.6,-23.4,3.4,1.9),(-21.4,-16.,3.6,2.),(-20.8,-9.2,3.2,1.8),(19.8,-20.4,3.4,1.9),(21.,-12.,3.4,1.9),
                    (-19.4,-45.4,3.,1.7),(18.8,-49.,3.,1.7),(-15.4,-52.,2.6,1.5),(15.4,-53.6,2.4,1.4)):
        arbol('Encinas %d'%int(x > 0.),x,d,h,r,'Encina',rng,12,.86,leaves=64,k=.54)
    for i in range(5):
        chopo('Chopos',18.6+1.1*i,-7.6+1.9*i,rng.uniform(4.6,5.6),rng)
        chopo('Chopos',-19.4-.9*i,-5.6+1.7*i,rng.uniform(4.2,5.2),rng)


# --- The horizon ----------------------------------------------------------------------------------------

def hospital():
    """The Rey Juan Carlos hospital: two oval drums on a dark plinth."""
    b = city_parts()
    b.block(0.,0.,.42,6.4,3.4,.84,'32363c')
    for k in range(3):
        b.block(0.,-.02,.2+.26*k,6.46,3.46,.05,'8f969a')
    for x in (-1.6,1.6):
        ring = []
        for z,r in ((.84,1.34),(1.,1.38),(2.5,1.38),(2.62,1.3)):
            ring.append([(x+r*cos(2*pi*i/22),.92*r*sin(2*pi*i/22),z) for i in range(22)])
        n = 22
        for p,q in zip(ring,ring[1:]):
            b.add(p+q,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'d3d7d6')
        b.add(ring[-1],[tuple(range(n))],'a8adaf')
        for j in range(4):
            for i in range(22):
                a = 2*pi*(i+.5*(j%2))/22
                c, s = cos(a), sin(a)
                u, v, z = x+1.39*c, .92*1.39*s, 1.16+.36*j
                b.add([(u-.09*s*m,v+.09*c*m,z+.09*o) for m,o in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],('honey','cool','smoke')[(i*7+j*3)%3])
    return b


def torre_madrid(kind, h, w):
    """One of the five towers of the north, by its crown."""
    b = city_parts()
    glass, bright, stone = bd._matter('54738a',shade=.8), bd._matter('8fb0c0',shade=.85), bd._matter('bdb8ae',shade=.85)
    if kind == 'pórtico':                                  # glass bodies hung between two cores
        for s in (-1,1):
            b.block(s*.42*w,0.,h/2,.16*w,.8*w,h,stone)
        for k in range(3):
            b.block(0.,0.,h*(.17+.29*k),.68*w,.7*w,.26*h,glass)
        b.block(0.,0.,.975*h,w,.8*w,.05*h,stone)
    elif kind == 'escamas':
        lathe(b,0.,0.,[(0.,.5*w),(.97*h,.5*w),(h,.4*w)],bright,16)
        for k in range(8):
            lathe(b,0.,0.,[(h*(.1+.11*k),.52*w),(h*(.115+.11*k),.52*w)],glass,16)
    elif kind == 'cristal':
        for x,z,a in ((-.24*w,h,-1),(.24*w,.93*h,1)):
            b.add([(x+u*.24*w,v*.4*w,q+(.05*h*a*u if q else 0.)) for q in (0.,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
                  [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],glass if a < 0 else bright)
    elif kind == 'espacio':
        lathe(b,0.,0.,[(h*t,w*(.52-.16*t*t)) for t in (0.,.25,.5,.75,.9,1.)],glass,4,pi/4+.3)
    else:
        b.block(0.,0.,h/2,.62*w,.8*w,h,bright)
        b.block(0.,0.,.06*h,1.6*w,w,.12*h,stone)
    for k in range(round(h/.16)):
        b.block(.12*w*sin(5.*k),-.45*w,.12+.16*k,.34*w,.02,.03,('honey','cool','amber')[k%3])
    return b


def madrid(rng):
    """Madrid, 20 to 25 km away: the five towers of the north, the leaning pair, the centre with its towers, and Torrespaña."""
    k = 1./lens.scale(131.)
    def en(u, top, parts, name, turn=0., haze=.24):
        x, z = lens.at(u,top,131.)
        bd.put(parts,name,x,131.,z,turn,haze=haze,paint=True,scale=k)
    pie = horizonte-.011
    for u,h,w,kind in ((-8.05,1.4,.34,'caleido'),(-7.42,1.85,.38,'espacio'),(-6.8,2.08,.38,'cristal'),(-6.2,1.92,.36,'escamas'),
                       (-5.56,2.06,.42,'pórtico')):
        en(u,pie,torre_madrid(kind,h,w),'Cuatro Torres',.25)
    en(-3.4,pie,bd.tv_tower(1.95,pod=.66,wide=1.8,mast='d9d4cc'),'Torrespaña')
    b = city_parts()
    walls = [bd._matter(t,shade=.86) for t in ('d9c8ae','c9ac8e','b98f77','e3dccd','a9b1b6')]
    for i in range(64):
        u = -5.3+4.4*(i+rng.random())/64-(2.9 if i%5 == 0 else 0.)
        h, w = rng.uniform(.25,.6)*(1.5 if i%9 == 4 else 1.), rng.uniform(.12,.26)
        b.block(u,rng.uniform(-.2,.2),h/2,w,.12,h,rng.choice(walls))
        if rng.random() < .6:
            b.block(u,-.34,rng.uniform(.3,.85)*h,.5*w,.01,.03,rng.choice(('honey','amber','cool')))
    for u,a in ((-4.95,-1),(-4.6,1)):                      # the leaning pair at the Plaza de Castilla
        b.add([(u+q*.09-a*.13*z,v*.08,.86*z) for z in (0.,1.) for q,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
              [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],bd._matter('6b5f5c',shade=.8))
    b.block(-4.1,0.,.55,.17,.12,1.1,walls[3])
    en(0.,pie,b,'Madrid',0.,.32)


# -------------------------------------------------------------------------------------------------

rng = Random(1808)
group('09  •  Lago de El Soto')
orillas()
lago()
fuentes(rng)
flota(rng)
embarcadero(rng)
group('10  •  Asunción')
iglesia()
plaza(rng)
escalinata()
group('11  •  Ermita y CA2M')
ermita()
ca2m()
casas = []
for x,d,w,l,n,turn,tono in ((10.6,12.,2.2,1.9,2,-9.,'Revoco blanco'),(12.8,11.6,2.1,1.9,3,-10.,'Revoco ocre'),
                            (14.7,11.2,1.7,1.9,2,-10.,'Revoco crema'),(4.2,14.6,2.2,1.9,3,-6.,'Revoco crema'),
                           (10.2,15.6,2.4,2.,3,4.,'Revoco rosa'),(12.7,15.9,2.2,2.,2,6.,'Revoco blanco'),
                           (15.,15.6,2.1,2.,3,-4.,'Ladrillo claro'),(9.6,18.6,2.6,2.,2,9.,'Revoco crema'),
                           (12.4,19.,2.5,2.,3,-3.,'Revoco blanco'),(3.4,18.8,2.6,2.,3,-9.,'Revoco ocre')):
    casa(Frame('Casas del centro',x,d,villa-.02*max(0.,d-12.),turn),w,l,n,rng,.66,tono)
    casas.append((x,d,w,l,turn))
group('12  •  Cercanías')
ferrocarril()
group('13  •  Bloques')
bloques = ((-18.4,7.2,9.6,2.7,6,9.,'Ladrillo','teja'), (-10.6,12.6,7.4,2.5,4,4.,'Ladrillo claro','plano'),
           (17.8,5.6,9.6,2.7,6,-11.,'Ladrillo','teja'), (19.8,12.8,8.,2.5,5,-7.,'Ladrillo oscuro','plano'))
for x,d,w,l,n,turn,tono,techo in bloques:
    bloque(Frame('Bloques',x,d,villa,turn),w,l,n,rng,.58,tono,True,techo)
calle(curva([(-26.,3.4),(-20.,4.2),(-14.6,5.1),(-13.,5.8)],.4),.62,rng,((.2,1,''),(.5,-1,'bus'),(.75,1,'')))
calle(curva([(12.8,4.3),(16.,3.5),(20.,2.5),(26.,.8)],.4),.62,rng,((.16,1,''),(.4,-1,''),(.62,1,'bus'),(.8,-1,'')))
group('14  •  Paseo')
paseo(rng)
talud(rng)
jardines(rng)
quiosco(rng)
juegos()
group('15  •  Ribera')
ribera(rng)
cañaveral(rng)
arboleda(rng)
hierbas(Random(9))
group('16  •  Móstoles')
ciudad = bd.City('Móstoles',41,near=12.5,far=106.,top=horizonte+.004,level=villa-.04,turn=.22,shrink=.38,cell=(8.4,7.),storey=.46,pitch=.36,
                 street=.5,haze=(.02,.46),start=3.)
for x,d,w,l,_,turn,*_ in bloques:
    a = radians(turn)
    ciudad.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+.8,l+1.2,a)
ciudad.reserve(-5.7,16.8,4.2,3.6,.14)
for x,d,w,l,turn in casas:
    a = radians(turn)
    ciudad.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+.2,l+.5,a)
ciudad.reserve(7.3,14.,4.8,6.6,-.16)
for p in via[::4]:
    ciudad.reserve(p[0],p[1],2.,3.2,p[2]-pi/2)
ciudad.put(hospital(),*ciudad.spot(-2.5,.408),.12,name='Hospital Rey Juan Carlos',scale=.95,flood=.25)


def barrio(x, d):
    r = ciudad.rng.random()
    if d < 22.:
        return 'old' if r < .5 and abs(x) < 15. else 'quarter' if r < .94 else 'park'
    return 'quarter' if r < .5 else 'estate' if r < .8 else 'villas' if r < .87 else 'park'


ciudad.fill(barrio,walls=('b9694b','a85a3e','c98b63','d9b48c','e6dcc8','9a5540','bf7552'),roofs=('b5653f','a3573a','c27c55','a9a39a'),
            roof=('hip','flat','hip'),rise=.17,pines=.2,slabs=(5,6,7,8),
            lit=.34,lamps=5,floors=(3,4,4,5),where=lambda x,d: d > 12.4,apron=.5,leafy=1.6)
ciudad.stats()
group('17  •  Madrid y Guadarrama')
bd.air(day='c3d3e6')
bd.hills('Casa de Campo',[(-40,1.),(-27,.95),(-21,1.1),(-16.4,.8),(-12.,1.02),(-8.4,.74),(-5.,.9),(-1.6,.66),(2.2,.88),(5.8,.62),(9.6,.92),
                          (13.4,.7),(18.,1.),(24.,.8),(40,.9)],
         d=118.,foot=horizonte+.001,haze=.17,woods=('2f4735','546b46'),seed=5,lights=(26,-20.,20.),detail=.62)
madrid(Random(28))
bd.hills('Monte de El Pardo',[(-40,1.3),(-25,1.5),(-19.6,1.2),(-14.6,1.42),(-10.,1.1),(-2.4,1.2),(1.4,1.36),(5.4,1.08),(9.,1.3),(12.6,1.12),
                              (17.,1.4),(22.,1.2),(40,1.3)],
         d=148.,foot=horizonte-.001,haze=.34,sky=.08,woods=('45604c','7a8a66'),mist=.5,seed=12,detail=.55)
bd.mountains('Guadarrama',[(-40,1.2),(-26,1.8),(-21,2.2),(-18.6,1.8),(-15.8,2.3),(-13.8,2.),(-12.2,2.36),(-10.6,2.1),(-9.2,2.7),(-7.9,3.),
                           (-6.6,2.55),(-5.,2.3),(-3.4,2.56),(-1.6,2.46),(.2,2.5),(1.8,2.1),(3.6,1.8),(5.4,1.86),(7.4,1.5),(10,1.3),
                           (14,1.1),(18,.9),(40,.6)],
             d=205.,foot=horizonte-.002,haze=.44,sky=.18,rugged=.6,snow=1.95,treeline=.45,rock=('8f90a4','666a88'),
             cover=('55667a','7a8696'),seed=23,detail=.8)
finish()
