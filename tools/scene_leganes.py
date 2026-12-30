"""Leganés. The ruined church of San Pedro beside the lagoon of Polvoranca, looking north-north-east (bearing 22 degrees).

The evening sun stands on the left. The church is drawn with its choir in the east, so the park sees the south flank and, at a
slant, the west front. The lagoon of La Recomba lies 300 m to its north-east and is pulled up to its right shoulder.
The lens covers 13 degrees and the picture 87, so the horizon is squeezed in two layers, each in its true order:
behind, Peñalara (347 degrees), the lighthouse of Moncloa (26), the five towers (28), the Royal Palace (32), Torrespaña (45);
before them the town, with the stadium of Butarque (50), the university (58), San Salvador (68) and the bullring (74).
In truth the town stands to the right of Madrid. Here it lies in front of it.
Free are the front, the drum, the broken tops, the footings, the hide, the fig tree, the stork and the floodlights.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving, city_parts
from country_homes import Frame, finish, leaf
from civic import lathe, rings
from hillside import aim_camera, color, focus, foliage, key, material, mesh, moments, sunrise, sunset, surface

pitch, target = 17., 4.4
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
nivel, vega = -.45, .3                  # the lagoon, and the ground of the town beyond it
horizonte = .42
templo, giro, cerro = (-2.65,-.6), 28., 1.35     # the church: its middle, its turn and the height of the rise


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Ladrillo','c4805c','965b40',.88,.022), ('Ladrillo claro','dba27a','b67c58',.88,.02), ('Ladrillo oscuro','9d583e','6c3626',.88,.02),
        ('Ladrillo roto','c98a68','9a5e44',.95,.04), ('Ladrillo naranja','c9754a','9f5636',.86,.016), ('Ladrillo pardo','ae6a4a','854a33',.86,.016),
        ('Sillería','d2c7b2','a0937f',.86,.022), ('Granito','c9c4ba','99948a',.84,.014), ('Enlucido','ead9ba','c2a47c',.92,.02),
        ('Imposta','e9dfcc','cbbda2',.84,.01), ('Revoco blanco','f0e9da','d6cbb6',.84,.012), ('Revoco crema','ecd8b0','cfb68a',.84,.012),
        ('Arena','e0c79c','c2a375',.95,.014), ('Carril','b9654a','96503a',.92,.008), ('Tierra','a98a60','80633f',.96,.03),
        ('Grava','b8b0a3','948c80',.92,.016), ('Terraza','bd7453','985438',.84,.014),
        ('Corteza pino','9a6a4b','63402c',.92,.04), ('Corteza','84715a','57483a',.92,.03), ('Corteza taray','7c5b4c','523a31',.92,.02),
        ('Madera','a87a50','73502f',.72,.012), ('Tablas','b8946a','8c6a47',.72,.012), ('Brezo','8a6f4c','5f4a31',.95,.03)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3f7f55'),
        ('Toldo','2f7a4c'), ('Amarillo','efbf42'), ('Naranja','e67d30'), ('Rosa','dd8098'), ('Lila','9c8cc4'), ('Gris','b6b4ae'),
        ('Gris oscuro','5f6166'), ('Beige','d9c8a6'), ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'), ('Pelo claro','a67f50'),
        ('Goma','29292d'), ('Persiana','cfc7b6'), ('Sombra','3a302a'), ('Negro','2b2b30'), ('Pico','e2a03a'), ('Garza','a9b2bb'),
        ('Garza oscura','5d6a78'), ('Ánade','2f6a52')):
    surface(name,tone,.6)
surface('Hierro','2f3438',.42,.4)
surface('Aluminio','d8dbda',.34,.3)
surface('Farol','ffd693',.32,glow=6.)
city_pantiles('Teja','c9764e','96502f',rib=.12,course=.07)
city_pantiles('Teja vieja','b56a49','83452e',rib=.12,course=.07)
horas = 'dawn','day','evening','dusk','night'


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


def aparejo(name, largo, alto, junta, segundo, mortero, share=.7):
    """Courses of brick or stone that keep their length on a wall of any bearing, the sides of the drum included."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    place, split, side, unit, run, high, uv, bond, mix, bump = [add('ShaderNode'+k) for k in (
        'NewGeometry','SeparateXYZ','CombineXYZ','VectorMath','VectorMath','SeparateXYZ','CombineXYZ','TexBrick','MixRGB','Bump')]
    minus = add('ShaderNodeMath')
    minus.operation, minus.inputs[1].default_value = 'MULTIPLY', -1.
    link(place.outputs['True Normal'],split.inputs[0])
    link(split.outputs[1],minus.inputs[0])
    link(minus.outputs[0],side.inputs[0])
    link(split.outputs[0],side.inputs[1])
    unit.operation, run.operation = 'NORMALIZE', 'DOT_PRODUCT'
    link(side.outputs[0],unit.inputs[0])
    link(place.outputs['Position'],run.inputs[0])
    link(unit.outputs[0],run.inputs[1])
    link(place.outputs['Position'],high.inputs[0])
    link(run.outputs['Value'],uv.inputs[0])
    link(high.outputs[2],uv.inputs[1])
    link(uv.outputs[0],bond.inputs['Vector'])
    for slot,value in (('Scale',1.),('Brick Width',largo),('Row Height',alto),('Mortar Size',junta),('Mortar Smooth',.6)):
        bond.inputs[slot].default_value = value
    for slot,tone in (('Color1','fffdf5'),('Color2',segundo),('Mortar',mortero)):
        bond.inputs[slot].default_value = color(tone)
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', share
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(bond.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump.invert = True
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .014, .5
    link(bond.outputs['Fac'],bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])


def manchas(name, tone, scale, low, high, share=1.):
    """Stains and bare patches: another tone where a noise runs high."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    size, noise, band, mix = [add('ShaderNode'+k) for k in ('VectorMath','TexNoise','MapRange','MixRGB')]
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 5.
    for slot,value in (('From Min',low),('From Max',high),('To Max',share)):
        band.inputs[slot].default_value = value
    link(noise.outputs['Fac'],band.inputs[0])
    link(band.outputs[0],mix.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(tone)
    link(mix.outputs[0],bs.inputs['Base Color'])


for name in ('Ladrillo','Ladrillo claro','Ladrillo oscuro'):
    aparejo(name,.25,.096,.0085,'cfae9f','b7a294')
manchas('Ladrillo','e0c09c',(.5,.5,.8),.52,.72,.72)              # lime that has washed out of the joints
manchas('Ladrillo','74463a',(1.1,1.1,.3),.55,.76,.6)
aparejo('Sillería',.62,.27,.01,'ded5c4','8f8472')
manchas('Enlucido','b3684a',(1.1,1.1,1.3),.5,.56,.9)               # brick where the plaster has come off
for name in ('Ladrillo naranja','Ladrillo pardo'):
    for node in city_bond(material(name)).node_tree.nodes:
        if node.type == 'TEX_BRICK':
            for slot,value in (('Brick Width',.25),('Row Height',.096),('Mortar Size',.0075)):
                node.inputs[slot].default_value = value
            for slot,tone in (('Color2','cfb0a2'),('Mortar','a89184')):
                node.inputs[slot].default_value = color(tone)
vidrios = []
for i,(tone,shade,tint,gain) in enumerate((('4b5f70','2b3a4b','986549',.02), ('525f6a','303943','c78747',.05), ('445666','2a3342','ffc065',.6),
                                           ('454447','232329','ffbe73',1.6), ('4d4039','2c2428','f0a258',1.), ('5a534f','2d2b32','ffd291',2.1))):
    vidrios.append(f'Vidrio {i}')
    surface(vidrios[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidrios[-1],tint,gain,(.4,.02,.27,.95,1.05))

for family,tones in (
        ('Pino',('26402b','355433','456a3a','597f42','70944c','8ca957','a9bb68')),
        ('Encina',('2a3a2a','37492f','485c39','5c7045','728552','8c9b64','a7b17b')),
        ('Sauce',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Chopo',('35502c','486636','5d7d3e','769448','90aa55','abc067','c6d381')),
        ('Taray',('56683f','6f7f4c','8f8f66','c08a92','d9a0a8','eab9bd','f6d6d3')),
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


# The shore from the foot of the church round the front, out of the picture on the right, and back behind the choir.
orilla = curva([(4.,-4.),(3.2,-8.),(2.2,-12.6),(2.7,-17.4),(5.6,-21.4),(10.4,-23.6),(16.,-24.4),(22.,-23.2),(29.,-18.),(33.,-8.),(33.,3.),(29.,10.6),
                (21.,12.6),(14.6,12.),(8.8,12.8),(3.6,13.),(-.4,12.2),(-1.6,10.6),(.9,8.8),(3.9,6.6),(5.5,3.),(5.2,-1.),(4.,-4.)],.6)
contorno = np.array([p[:2] for p in orilla[:-1]])
lados = np.concatenate((contorno,np.roll(contorno,-1,0)-contorno),1).T
isla = 12.6, -4.2, 2.2                     # an islet of reeds: x, d, radius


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
    s = np.concatenate(out).reshape(X.shape)
    return np.maximum(s,isla[2]-np.hypot((X-isla[0])/1.5,D-isla[1]))


def relieve(X, D):
    """Height of the ground: a bank that dips below the lagoon, a rolling meadow and the rise with its flat top."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    s = tierra(X,D)
    z = nivel-.4+.94*suave((s+2.)/4.6)+.13*np.clip((s-3.)/6.,0.,1.)*(1.+np.sin(.31*X+.17*D)*np.cos(.23*D-.11*X))
    z = z+suave(s/4.)*(.95*np.exp(-((X+15.5)/6.)**2-((D+30.)/7.)**2)+.6*np.exp(-((X-16.)/6.)**2-((D+39.)/6.)**2))
    c, n = cos(radians(giro)), sin(radians(giro))
    u, v = (X-templo[0])*c+(D-templo[1])*n, (D-templo[1])*c-(X-templo[0])*n
    top = suave((9.8-np.hypot(u/1.22,v))/4.5)*suave(s/2.4)
    z = z*(1.-top)+(cerro+.04*np.sin(1.3*X)*np.cos(1.1*D))*top
    t = suave((D-9.)/4.)*suave(s/2.)
    return z*(1.-t)+vega*t


suelos = [*np.meshgrid(np.linspace(-34.,34.,137),np.linspace(-66.,16.5,166),indexing='ij')]
suelos += [tierra(*suelos),relieve(*suelos)]


def en_malla(field, x, d):
    """A value of the ground mesh at any point."""
    i, j = min(135.99,max(0.,(x+34.)*2.)), min(164.99,max(0.,(d+66.)*2.))
    a, b, u, v = int(i), int(j), i%1., j%1.
    q = suelos[field]
    return float((q[a,b]*(1.-u)+q[a+1,b]*u)*(1.-v)+(q[a,b+1]*(1.-u)+q[a+1,b+1]*u)*v)


def suelo(x, d):
    return en_malla(3,x,d)


def pradera():
    """A spring meadow with dry and flowering patches, and wet earth along the water."""
    tree = surface('Pradera','8aa550',.94,texture=('607f3a',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Seco',1.7,'aaa757','d2bd70'),('Florido',5.2,'9aa94c','e6cf5c'),('Húmedo',3.,'6a6242','94865c'),
                                 ('Pinaza',2.4,'9c7a4c','c2a06a')):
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


pinos = [(-15.8,-27.6,6.4,3.1),(-12.8,-32.4,5.4,2.6),(-17.4,-34.6,6.2,3.),(-20.4,-28.,6.6,3.2),(-19.4,-18.4,5.8,2.8),(-11.6,-41.4,4.6,2.2),
         (-3.8,-20.6,5.4,2.7),(15.6,-37.6,5.6,2.8),(19.8,-34.4,6.2,3.),(11.4,-43.8,4.6,2.3),(-19.8,-6.4,5.4,2.6),(-16.6,2.2,5.,2.4)]


def hundido(X, D):
    """How far the ground gives way below the paths, so that their ribbons lie clear of it."""
    out = np.zeros(X.shape)
    for line,w in ((camino,1.5),(vuelta,1.05),(carril,1.35)):
        a = np.array([p[:2] for p in line])
        b = a[1:]-a[:-1]
        u, v = X[...,None]-a[:-1,0], D[...,None]-a[:-1,1]
        t = np.clip((u*b[:,0]+v*b[:,1])/(b*b).sum(1),0.,1.)
        out = np.maximum(out,suave((w/2+.55-np.hypot(u-t*b[:,0],v-t*b[:,1]).min(-1))/.3))
    return .07*out


def praderas():
    pradera()
    X, D, s, Z = suelos
    pinaza = sum(np.exp(-((X-x)/(1.1*r))**2-((D-d)/(1.3*r))**2) for x,d,h,r in pinos)
    c, n = cos(radians(giro)), sin(radians(giro))
    u, v = (X-templo[0])*c+(D-templo[1])*n, (D-templo[1])*c-(X-templo[0])*n
    seco = np.exp(-(np.hypot(u/1.3,v)/6.4)**4)
    malla('Shore',X,D,Z-hundido(X,D),esquinas(s > -1.4)&esquinas(en_cuadro(X,D),np.logical_and),'Pradera',
          dict(Húmedo=.9*np.clip(1.-np.abs(s-.1)/1.,0.,1.),Pinaza=.8*pinaza*np.clip((s-1.)/2.,0.,1.),
               Florido=.8*np.clip(bd._fractal(X/5.,D/7.,8,3)*3.4-.1,0.,1.)*np.clip((s-2.)/3.,0.,1.),
               Seco=np.clip(.8*np.clip(bd._fractal(X/8.,D/11.,31,3)*3.+.1,0.,1.)+.75*seco,0.,1.)*np.clip((s-1.)/3.,0.,1.)))


def laguna():
    """The lagoon, with lanes of wind and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,value in (('Roughness',.1),('Metallic',.3),('Specular IOR Level',.42)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('24564f')
    ramp.color_ramp.elements[1].color = color('4b8f80')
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
    for label,tone in (('Viento','9ccabc'),('Somero','8f9a63')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        link(mix.outputs[0],bs.inputs['Base Color'])
    noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = 2.4, 2.4, 1.
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .5, .67
    link(noise.outputs['Fac'],band.inputs[0])
    parts = []                                             # the sun sets on one side and rises on the other
    for label,share in (('Tarde',dict(evening=1.2,dusk=.16)),('Mañana',dict(dawn=.8))):
        node = maths('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(maths('MULTIPLY',maths('ADD',*parts).outputs[0],band.outputs[0]).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    X, D = np.meshgrid(np.linspace(-4.,36.,161),np.linspace(-27.,14.5,200),indexing='ij')
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    shore = tierra(X,D)
    U = X*focus/(focus+D*cos(angle))
    light = {label:np.exp(-((U-place)/(1.1+.035*np.maximum(0.,10.-D)))**2) for label,place in (('Tarde',sunset),('Mañana',sunrise))}
    Z = nivel+.011*np.sin(.8*X+3.3*D+roll)+.007*np.cos(.947*X-5.2*D+.67*roll)
    malla('Laguna de la Recomba',X,D,Z,esquinas(shore < .9),'Fjord',
          dict(Somero=.6*np.clip(1.+shore/1.6,0.,1.),
               Viento=np.clip((.1+.02*(D+14.))*(.5+.5*np.sin(.52*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.27*D-.05*X+1.)),0.,.5),**light))


# --- Building blocks -------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def rota(rng, points, step=.22, rough=.09):
    """The broken top of a wall: courses of brick that step along (x, height) points. Level stretches stay whole."""
    out, x, end = [], points[0][0], points[-1][0]
    while x < end-1e-6:
        q = min(end,x+rng.uniform(.6,1.5)*step)
        q = end if end-q < .4*step else q
        m = (x+q)/2
        a, b = next((a,b) for a,b in zip(points,points[1:]) if a[0] <= m <= b[0])
        z = a[1]+(b[1]-a[1])*(m-a[0])/(b[0]-a[0])
        if a[1] != b[1]:
            z = .1*round((z+rng.gauss(0.,rough))/.1)+.013*(len(out)%3)
        out.append((round(x,4),round(q,4),z))
        x = q
    return out


def restar(whole, taken):
    """The parts of some intervals that others do not cover."""
    for lo,hi in taken:
        whole = [(a,b) for p,q in whole for a,b in ((p,min(q,lo)),(max(p,hi),q)) if b-a > 1e-4]
    return whole


def tapia(f, cima, gr, fuera, dentro=None, vanos=(), z0=0., k=1., canto='Ladrillo roto'):
    """A wall seen from both sides, gr thick, its outer face at d=0. cima lists (x0, x1, height), as rota() returns it.

    vanos are openings (x, sill, width, height, shape): shape 0 is square, 1 has a round arch, 2 is a circle. Where the top is broken
    below its arch, an opening stands open to the sky. k narrows the inner face, for walls that meet at an angle.
    """
    dentro = dentro or fuera
    xs = {v for a,b,_ in cima for v in (a,b)}
    for x,s,w,h,shape in vanos:
        xs |= {round(x-w/2*cos(pi*i/10),4) for i in range(11)} if shape else {round(x-w/2,4),round(x+w/2,4)}
    xs = sorted(v for v in xs if cima[0][0] <= v <= cima[-1][1])
    def borde(v, x):                                       # where an opening begins and ends above x
        c, s, w, h, shape = v
        r = w/2
        bow = sqrt(max(0.,r*r-(x-c)**2)) if shape else r
        return s+r-bow if shape == 2 else s, s+h-r+bow if shape else s+h
    strips = []
    for a,b in zip(xs,xs[1:]):
        m = (a+b)/2
        top = next(z for p,q,z in cima if p <= m <= q)
        solid, low = [], (z0,z0)
        for v in sorted((v for v in vanos if abs(m-v[0]) < v[2]/2),key=lambda v: v[1]):
            (la,ha), (lb,hb) = borde(v,a), borde(v,b)
            if min(la,lb) > low[0]+1e-4 and low[0] < top:
                solid.append((*low,min(la,top),min(lb,top)))
            low = ha, hb
        if max(low) < top-.02:
            solid.append((*low,top,top))
        strips.append((a,b,solid))
        for la,lb,ha,hb in solid:
            f.face([(a,0.,la),(b,0.,lb),(b,0.,hb),(a,0.,ha)],fuera)
            f.face([(b*k,gr,lb),(a*k,gr,la),(a*k,gr,ha),(b*k,gr,hb)],dentro)
            f.face([(a,0.,ha),(b,0.,hb),(b*k,gr,hb),(a*k,gr,ha)],canto if ha == hb == top else fuera)
            if min(la,lb) > z0:
                f.face([(a,0.,la),(a*k,gr,la),(b*k,gr,lb),(b,0.,lb)],fuera)
    sides = [((),strips[0])]+list(zip(strips,strips[1:]))+[(strips[-1],())]
    for left,right in sides:
        x = right[0] if right else left[1]
        p = [(lb,hb) for _,lb,_,hb in left[2]] if left else []
        q = [(la,ha) for la,_,ha,_ in right[2]] if right else []
        for lo,hi in restar(p,q):
            f.face([(x,0.,lo),(x*k,gr,lo),(x*k,gr,hi),(x,0.,hi)],fuera)
        for lo,hi in restar(q,p):
            f.face([(x*k,gr,lo),(x,0.,lo),(x,0.,hi),(x*k,gr,hi)],fuera)


def rosca(f, x, z, r, b, mat, out=.04, n=12, t0=0., t1=pi):
    """The voussoirs of an arch: a flat ring around its opening."""
    for i in range(n):
        u, v = t0+(t1-t0)*i/n, t0+(t1-t0)*(i+1)/n
        p, q, s, t = [(x+k*cos(a),z+k*sin(a)) for k,a in ((r,u),(r+b,u),(r+b,v),(r,v))]
        f.face([(p[0],-out,p[1]),(q[0],-out,q[1]),(s[0],-out,s[1]),(t[0],-out,t[1])],mat)
        f.face([(q[0],-out,q[1]),(q[0],0.,q[1]),(s[0],0.,s[1]),(s[0],-out,s[1])],mat)
        f.face([(t[0],-out,t[1]),(t[0],0.,t[1]),(p[0],0.,p[1]),(p[0],-out,p[1])],mat)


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


# --- San Pedro -------------------------------------------------------------------------------

def liso(a, b, z):
    return [(a,b,z)]


def pilastra(f, x, z0, z1, w=.32, out=.1, mat='Ladrillo claro', cap=True):
    f.box(x,-out/2,(z0+z1-.03)/2,w,out+.02,z1-.03-z0,mat)
    if cap:
        f.box(x,-out/2-.03,z1-.05,w+.12,out+.1,.1,'Sillería')


def zócalo(f, runs, h=.68, out=.09):
    """The plinth of cut stone, left open at the doors."""
    for a,b in runs:
        f.box((a+b)/2,-out/2+.02,h/2-.15,b-a,out+.04,h+.3,'Sillería')
        f.box((a+b)/2,-out/2,h+.02,b-a+.02,out+.1,.07,'Sillería')


def fachada(f, rng):
    """The west front: a tall middle with the stone portal, and two low wings that sweep up to it."""
    top = rota(rng,[(-1.95,5.3),(-1.35,5.3),(-.8,6.),(-.2,6.7),(.15,6.8),(.5,6.2),(1.,5.9),(1.5,5.3),(1.95,5.)],.2,.05)
    tapia(f,top,.45,'Ladrillo','Enlucido',[(0.,0.,1.1,2.25,1),(0.,3.55,.8,1.05,0),(0.,5.2,.62,.62,2)])
    for s in (-1,1):
        steps = [(1.95+.15*i,1.95+.15*(i+1),2.75+1.5*(1.-(i+.5)/7)**2.2) for i in range(7)]
        tapia(f,steps if s > 0 else [(-b,-a,z) for a,b,z in steps[::-1]],.4,'Ladrillo','Enlucido',canto='Sillería')
        for x,h in ((1.74,4.85),(.98,4.85)):
            pilastra(f,s*x,.66,h if s < 0 or x < 1.5 else 4.6,.3,.12)
        pilastra(f,s*2.84,.66,2.62,.3,.12)
        f.lump(s*2.86,.1,3.0,.17,.17,.19,'Sillería',n=9,bands=5)
        zócalo(f,[sorted((s*.86,s*3.03))])
        f.box(s*2.45,-.05,2.66,1.1,.22,.09,'Sillería')
    f.box(-.35,-.09,4.96,3.3,.34,.16,'Sillería')             # the cornice, broken off at its south end
    f.box(-.62,-.13,5.09,2.76,.42,.08,'Sillería')
    rosca(f,0.,5.51,.31,.13,'Sillería',.05,16,0.,2*pi)
    for s in (-1,1):                                         # the portal
        f.box(s*.69,-.12,1.02,.24,.28,2.04,'Sillería')
        f.box(s*.69,-.15,2.08,.34,.36,.1,'Sillería')
        f.box(s*.47,-.1,4.06,.13,.16,1.24,'Sillería')
    rosca(f,0.,1.7,.55,.16,'Sillería',.13,14)
    f.box(0.,-.13,2.5,1.9,.34,.16,'Sillería')
    f.box(0.,-.16,2.63,2.04,.42,.09,'Sillería')
    for s in (-1,1):
        f.prism([(s*.96,2.67),(s*.5,3.02),(s*.36,2.96),(s*.62,2.67)][::-s],-.3,.28,'Sillería')
    f.box(0.,-.06,3.0,.5,.12,.64,'Sillería')                 # a niche whose saint is gone
    placa(f,0.,-.124,2.98,.3,.46,'Sombra')
    for z,w in ((3.48,1.16),(4.68,1.2)):
        f.box(0.,-.1,z,w,.24,.1,'Sillería')
    f.box(0.,-.4,.04,1.7,.8,.22,'Sillería')
    f.box(0.,-.66,-.02,2.2,1.24,.18,'Sillería')


def tambor(f, rng):
    """The drum over the crossing, open to the sky since the dome fell in. Its rim has crumbled on the side of the park."""
    base, ap, gr = 5.15, 1.56, .3
    w = 2*ap*tan(pi/8)
    for k in range(4):                                       # a square body, then the step to eight sides
        g = f.child(0.,0.,0.,90.*k).child(0.,-1.76)
        r = 1.76-.42*(k%2)
        tapia(g,liso(-r,r,base+.55),.42,'Ladrillo','Enlucido',z0=base-.12)
        g.box(0.,-.06,base+.5-.004*(k%2),3.52+.36*(k%2),.18,.12,'Sillería')
        g.box(0.,-.045,base+.03-.004*(k%2),3.52+.18*(k%2),.09,.09,'Ladrillo claro')
        r = ap/cos(pi/8)
        a, b = radians(-45.-22.5), radians(-45.+22.5)
        f.child(0.,0.,0.,90.*k).face([(r*cos(a),r*sin(a),base+.57),(1.7,-1.7,base+.57),(r*cos(b),r*sin(b),base+.57)],'Teja vieja')
    def alto(a):
        a = (a+pi)%(2*pi)-pi
        dip = max(0.,1.-abs(a-radians(-62.))/.95), max(0.,1.-abs(a-radians(168.))/.5)
        return 8.45-1.5*min(1.,1.5*dip[0])-.7*dip[1]
    for k in range(8):
        a = pi*k/4
        c = f.child(ap*cos(a),ap*sin(a),0.,degrees(a)+90.)
        ends = [(w*(i/4-.5),alto(a+pi/4*(i/4-.5))) for i in range(5)]
        whole = min(z for _,z in ends) > 8.4
        tapia(c,liso(-w/2,w/2,8.45) if whole else rota(rng,ends,.17,.07),gr,'Ladrillo','Enlucido',
              [(0.,6.22,.62,1.5,1)],base+.5,(ap-gr)/ap)
        for s in (-1,1):
            h = min(7.95,alto(a+s*pi/8)-.12)
            c.box(s*(w/2-.08),-.05,(base+.6+h)/2,.2,.14,h-base-.6,'Ladrillo claro')
        c.box(0.,-.05,6.16,.86,.16,.09,'Sillería')
        if alto(a) > 7.8:
            rosca(c,0.,7.41,.31,.11,'Ladrillo claro',.05,10)
        if whole:
            c.box(0.,-.08,8.02,w+.12,.24,.12,'Sillería')
            c.box(0.,-.12,8.14,w+.2,.34,.09,'Sillería')


def san_pedro(rng):
    """San Pedro de Polvoranca: a Latin cross of brick on a stone plinth, without a roof since the village died out.

    Walls, plinth, plan and chapels follow the records. The drum, the front and the line of the broken tops are free.
    """
    f = Frame('San Pedro',*templo,cerro-.02,giro)
    b, e, claro = 'Ladrillo', 'Enlucido', 'Ladrillo claro'
    fachada(f.child(-4.8,0.,0.,-90.),rng)
    cruce, h = 1.6, 5.03
    # The nave above its chapels. The near wall has lost its middle, so that one looks in.
    ventanas = [(x,3.25,.56,1.05,1) for x in (-1.5,0.,1.5)]
    arcos = [(x,0.,.98,2.15,1) for x in (-1.5,0.,1.5)]
    for way,line in ((1,[(-2.2,5.),(-1.9,5.),(-1.2,4.5),(-.6,3.5),(.1,3.1),(.6,3.6),(1.,4.5),(1.6,h),(2.35,h)]),(-1,[(-2.35,h),(.3,h),(1.,4.8),(2.2,h)])):
        g = f.child(-2.45,-1.7*way,0.,0. if way > 0 else 180.)
        tapia(g,rota(rng,line),.36,b,e,arcos+ventanas)
        for x,z,_,k,_ in ventanas:
            if way < 0 or abs(x) > .5:
                rosca(g,x,z+k-.28,.28,.12,claro,.045,9)
        for x in (-1.5,0.,1.5):
            rosca(g,x,1.66,.49,.14,claro,.045,10)
        for x in (-.75,.75):
            pilastra(g,x,0.,min(3.4 if way > 0 else 4.6,4.6),.26,.08,claro,False)
        g.box(1.6 if way > 0 else 0.,-.06,h-.06,1.5 if way > 0 else 4.6,.22,.13,'Sillería')
        # The chapels: a row of buttresses, with one bay down to its lower courses.
        o = f.child(-2.35,-3.02*way,0.,0. if way > 0 else 180.)
        low = [(-2.25,2.72),(-.9,2.72),(-.62,1.5),(-.2,1.),(.3,.8),(.62,1.3),(.85,2.1),(1.1,2.45),(2.25,2.6)]
        tapia(o,rota(rng,low if way > 0 else [(-2.25,2.72),(1.,2.72),(2.25,2.2)],.18),.34,b,e,
              [(x,1.32,.84,.6,1) for x in (-1.5,1.5)])
        zócalo(o,[(-2.3,2.3)])
        for x in (-1.5,1.5):
            rosca(o,x,1.5,.42,.12,claro,.045,9)
            o.box(x,-.04,1.27,1.02,.14,.08,'Sillería')
        for x,z in ((-2.1,2.5),(-.75,2.3),(.75,1.5 if way > 0 else 2.3),(2.1,2.3)):
            o.box(x,-.12,z/2,.34,.26,z,claro)
            o.shape([(x-.19,-.27,z),(x+.19,-.27,z),(x+.19,0.,z+.22),(x-.19,0.,z+.22),(x-.19,0.,z),(x+.19,0.,z)],
                    [(0,1,2,3),(0,3,4),(1,5,2)],'Sillería')
        o.box(-1.55,-.05,2.62,1.3,.18,.1,'Sillería')
        for x in (-.75,.75):                                 # the walls between the chapels
            g = f.child(-2.45+x,-1.7*way,0.,-90.) if way > 0 else f.child(-2.21+x,1.7,0.,90.)
            tapia(g,rota(rng,[(-0.02,2.55),(.5,2.4),(.98,2.3 if x < 0. else 1.5)],.2),.24,b,e)
    # The transept, with its gable ends, and the arches that carry the drum.
    for way in (1,-1):
        line = [(-1.7,h),(-1.2,h),(-.6,5.7),(-.1,6.2),(.3,5.95),(.8,5.5),(1.3,5.15),(1.7,4.5)] if way > 0 else [(-1.7,4.6),(-1.,h),(-.2,6.),(.3,6.),(1.3,h),(1.7,h)]
        g = f.child(cruce,-3.2*way,0.,0. if way > 0 else 180.)
        tapia(g,rota(rng,line),.38,b,e,[(0.,2.35,.86,1.6,1),(0.,4.42,.5,.5,2)])
        rosca(g,0.,3.52,.43,.15,claro,.05,12)
        rosca(g,0.,4.67,.25,.1,claro,.05,14,0.,2*pi)
        g.box(0.,-.05,2.29,1.12,.16,.1,'Sillería')
        zócalo(g,[(-1.74,1.74)])
        for x,z in ((-1.52,4.85),(1.52,4.25)):
            pilastra(g,x,.66,z,.34,.1)
        g.box(-1.15,-.07,h-.06,1.2,.24,.13,'Sillería')
        for x,turn,z in ((-1.7,-90.,h),(1.7,90.,4.6)):       # the cheeks of the arm
            c = f.child(cruce+1.007*x,-2.45*way,0.,turn)
            tapia(c,[(p,q,r-.007) for p,q,r in rota(rng,[(-.755,z if way*turn < 0 else h),(.755,h if way*turn < 0 else z)])],.34,b,e)
            zócalo(c,[(-.76,.76)])
        tapia(f.child(cruce,-1.7*way,0.,0. if way > 0 else 180.),liso(-1.7,1.7,h+.02),.36,b,e,[(0.,0.,2.4,4.5,1)])
        tapia(f.child(cruce+1.7*way,0.,0.,90.*way),liso(-1.7,1.7,h+.02),.36,e,e,[(0.,0.,2.4,4.5,1)])
    tambor(f.child(cruce,0.),rng)
    # The choir.
    for way in (1,-1):
        g = f.child(4.05,-1.7*way,0.,0. if way > 0 else 180.)
        ends = [(-.75,h),(-.35,h),(.05,4.4),(.75,3.5)]
        tapia(g,rota(rng,ends if way > 0 else [(-x,z) for x,z in ends[::-1]]),.36,b,e,[(0.,2.7,.5,1.1,1)])
        rosca(g,0.,3.55,.25,.11,claro,.045,9)
        zócalo(g,[(-.78,.78)])
        pilastra(g,.62*way,.66,3.3,.28,.1,claro,False)
    g = f.child(4.81,0.,0.,90.)
    tapia(g,rota(rng,[(-1.69,3.5),(-1.,3.1),(-.3,3.9),(.5,4.6),(1.69,4.4)]),.36,b,e,[(0.,2.6,.7,.7,2)])
    zócalo(g,[(-1.74,1.74)])
    # Holes that the scaffolding left, in rows.
    for g,xs,zs in ((f.child(cruce,-3.2),(-1.05,1.05),(1.3,2.1,2.9,3.7)),(f.child(4.05,-1.7),(-.45,.45),(1.3,2.1)),
                    (f.child(-4.8,0.,0.,-90.),(-1.36,1.36),(1.2,2.1,3.,3.9))):
        for x in xs:
            for z in zs:
                placa(g,x,-.006,z,.09,.09,'Sombra')
    for at,watts,to in (((-2.6,-7.4,.4),150.,(-2.4,-2.6,2.6)),((2.6,-7.6,.4),170.,(1.6,-2.8,4.4)),((-8.6,-1.2,.4),150.,(-4.8,0.,3.4)),
                        ((-2.4,.2,.3),60.,(-2.4,1.7,4.2)),((1.6,-.3,.5),120.,(1.6,.3,7.6))):
        f.light('Focos',at,watts,.3,'ffc98e',to)


def cigüeña(f, h):
    """A white stork on its nest of sticks."""
    f.lump(0.,0.,.02,.42,.4,.17,'Brezo',Random(4),n=11,bands=4)
    for i in range(26):
        a = 2.4*i
        f.tube((.3*cos(a),.28*sin(a),.02+.012*(i%7)),(.52*cos(a+.7),.5*sin(a+.7),.06+.014*(i%5)),.014,'Corteza',n=3)
    garza(f.child(0.,0.,.2,-28.),h,True)
    f.child(0.,0.,.2,-28.).shape([(-.42*h,0.,.44*h),(-.16*h,-.09*h,.6*h),(-.16*h,.09*h,.6*h),(-.18*h,0.,.47*h)],[(0,1,2),(0,3,1),(0,2,3)],'Negro')


def ruinas(rng):
    """Fallen brick below the breach, plants on the walls, a fig tree in the nave and footings of the lost village."""
    c, s = cos(radians(giro)), sin(radians(giro))
    def en(u, v):
        return templo[0]+u*c-v*s, templo[1]+u*s+v*c
    f = Frame('Escombros')
    for i in range(170):
        a, b, many = ((-2.3,-3.7,.8),(-2.3,-2.4,.6),(4.9,-2.,.5),(5.3,.2,.6),(2.6,-3.9,.6))[(0,0,0,1,1,2,3,4)[i%8]]
        x, d = en(a+rng.gauss(0.,.9*many),b+rng.gauss(0.,.42*many))
        k = rng.uniform(.07,.17)
        g = f.child(x,d,suelo(x,d)+.3*k+(.3*max(0.,1.-hypot(x-en(a,b)[0],d-en(a,b)[1])/.8) if i%8 < 5 else 0.),rng.uniform(0.,180.))
        g.shape([(u*k*(1.+.3*w),v*.7*k,w*.45*k+.2*k*u*(i%3-1)) for w in (-1,1) for v in (-1,1) for u in (-1,1)],
                [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],rng.choice(('Ladrillo roto','Ladrillo roto','Ladrillo oscuro','Sillería')))
    m = Frame('Crown clusters • matas del muro',*templo,cerro,giro)
    for u,v,z,r in ((-3.2,-1.55,4.4,.2),(-2.5,-1.5,3.25,.26),(-1.8,-1.55,3.9,.16),(-3.9,-2.9,2.75,.22),(-1.9,-2.9,1.1,.24),(2.9,-3.05,4.9,.22),
                    (4.5,-1.6,3.6,.2),(4.7,.6,4.,.24),(.55,-1.2,8.1,.16),(2.6,-.6,7.35,.24),(-4.7,1.5,5.5,.2),(-4.7,-2.6,3.05,.2),(-1.,-2.95,2.6,.2)):
        first = len(m.parts.faces)
        for i in range(38):
            a, up = 2.39996*i+rng.random(), rng.uniform(-.5,1.)
            q = .5*r*sqrt(1.-up*up)*rng.uniform(.3,1.)
            leaf(m,(u+q*cos(a),v+q*sin(a),z+r*(.3+.4*up)),r*rng.uniform(.5,1.05),.34*r,a+rng.uniform(-.5,.5),r*(.6*up+rng.uniform(-.35,.25)),
                 '%s %d'%(('Encina','Sauce')[i%3 == 0],rng.choice((2,3,4,5))))
        m.finish_crown(first)
    cigüeña(Frame('Cigüeña',*en(-4.58,.02),cerro+6.76),.92)
    x, d = en(-2.3,.1)
    arbol('Higuera',x,d,4.3,1.25,'Sauce',rng,9,.82,leaves=44,k=.62)
    g = Frame('Despoblado')
    for x,d,w,l,turn in ((-13.6,-20.6,3.4,2.6,18.),(-7.4,-16.6,2.8,2.2,40.),(-16.9,-10.6,2.6,3.2,-12.)):
        h = g.child(x,d,suelo(x,d)-.1,turn)
        for a,b,q,t in ((0.,-l/2,w,0.),(0.,l/2,w,180.),(-w/2,0.,l-.52,-90.),(w/2,0.,l-.52,90.)):
            tapia(h.child(a,b,0.,t),rota(rng,[(-q/2,.5),(-.15*q,.28),(.2*q,.42),(q/2,.34)],.3,.07),.26,'Sillería',canto='Ladrillo roto')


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


def pino(name, x, d, h, r, rng):
    """An umbrella pine: a bare, slightly bent trunk that forks high up under a flat, dense crown."""
    f = Frame(name+' • troncos',x,d,suelo(x,d),rng.uniform(-50.,50.))
    lean = rng.uniform(.05,.14)*h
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
        almohada(crown,x,y,z,s,.62*s,rng.choice((3,4,4,5,5)),rng,72)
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


def taray(name, x, d, h, r, rng, z=None):
    """A tamarisk in flower: bent stems that fan out of one foot, hung with feathery pink plumes."""
    f = Frame(name+' • troncos',x,d,suelo(x,d) if z is None else z)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(9):
        a, out, up = 2.39996*i+rng.uniform(-.3,.3), r*rng.uniform(.3,.86)*(.35 if i == 0 else 1.), h*rng.uniform(.78,1.)
        up *= 1.-.24*out/r
        way = [(0.,0.,-.1),(.16*out,.34*up),(.48*out,.68*up),(.82*out,.92*up),(1.05*out,.9*up)]
        way = [way[0]]+[(q*cos(a),q*sin(a),v) for q,v in way[1:]]
        for j,(p,q) in enumerate(zip(way,way[1:])):
            f.tube(p,q,(.02-.0045*j)*h,'Corteza taray',(.0155-.0045*j)*h,n=5)
        for t,s in ((.55,.3),(.8,.32),(1.,.26)):
            u = t*out
            mechón(crown,u*cos(a),u*sin(a),up*(.62+.34*t),s*r,.24*r,'Taray',rng.choice((1,2,2,3)),rng,18,.8)
        for j in range(20):                                # plumes that rise from the stem and bend over
            t, b = rng.uniform(.3,1.05), a+rng.uniform(-1.5,1.5)
            px, py, pz = t*out*cos(a), t*out*sin(a), up*(.5+.46*t)+rng.uniform(-.02,.1)*h
            l, tone = r*rng.uniform(.3,.5), rng.choice((3,4,4,5,5,6))
            last = px, py, pz
            for m in range(1,6):
                v = m/5
                p = px+l*v*cos(b), py+l*v*sin(b), pz+l*(.95*v-1.15*v*v)
                w = .075*r*(1.-.55*v)
                for q in (-1,1):
                    crown.face([last,(p[0]-q*w*sin(b),p[1]+q*w*cos(b),p[2]-.4*w),p],'Taray %d'%max(2,min(6,tone+rng.choice((-1,0,0,1)))))
                crown.face([(last[0],last[1],last[2]-.5*w),p,(p[0],p[1],p[2]+.9*w)],'Taray %d'%tone)
                last = p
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


# --- People, bicycles and birds --------------------------------------------------------------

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


def gente(name, spots, rng, h=.6):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gente • '+name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.62*h
            u, v = x+r*cos(a)+rng.uniform(-.1,.1)*h, d+r*sin(a)+rng.uniform(-.1,.1)*h
            persona(f.child(u,v,suelo(u,v)+.04,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .68*h)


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


def garza(f, h, blanca=False, pesca=False):
    """A heron on its long legs, facing +x: grey with a dark crest, or a white egret. pesca lowers its neck to strike."""
    a, b, legs = ('Blanco','Blanco','Negro') if blanca else ('Garza','Garza oscura','Pico')
    for s in (-1,1):
        f.line([(.02*h,s*.03*h,-.2*h),(-.01*h,s*.03*h,.2*h),(.0,s*.025*h,.46*h)],.011*h,legs,n=4)
    f.lump(-.03*h,0.,.55*h,.2*h,.085*h,.1*h,a,n=9,bands=5)
    f.shape([(-.36*h,0.,.47*h),(-.05*h,-.07*h,.63*h),(-.05*h,.07*h,.63*h),(-.08*h,0.,.5*h)],[(0,1,2),(0,3,1),(0,2,3)],b)
    way = ([(.12*h,.58*h),(.2*h,.7*h),(.3*h,.72*h),(.38*h,.62*h),(.43*h,.5*h)] if pesca else
           [(.12*h,.58*h),(.19*h,.68*h),(.14*h,.8*h),(.15*h,.92*h),(.2*h,.97*h)])
    for i,((x,z),(u,v)) in enumerate(zip(way,way[1:])):
        f.tube((x,0.,z),(u,0.,v),(.038-.006*i)*h,a,(.032-.006*i)*h,n=6)
    (x,z), down = way[-1], .13*h if pesca else .015*h
    f.lump(x+.02*h,0.,z,.05*h,.028*h,.03*h,a,n=7)
    f.tube((x+.05*h,0.,z-.2*down),(x+.18*h,0.,z-down),.014*h,'Pico',.002*h,n=5)
    if not blanca:
        f.face([(x+.02*h,0.,z+.03*h),(x-.13*h,0.,z-.01*h),(x-.01*h,0.,z+.005*h)],'Negro')
        f.face([(x-.01*h,0.,z+.005*h),(x-.13*h,0.,z-.01*h),(x+.02*h,0.,z+.03*h)],'Negro')


def ánade(f, k):
    """A mallard on the water."""
    f.lump(0.,0.,.06*k,.22*k,.12*k,.1*k,'Gris',n=8,bands=4)
    f.lump(-.17*k,0.,.1*k,.1*k,.07*k,.05*k,'Negro',n=6)
    f.lump(.12*k,0.,.07*k,.1*k,.105*k,.09*k,'Madera',n=7)
    f.tube((.16*k,0.,.1*k),(.2*k,0.,.24*k),.045*k,'Ánade',n=6)
    f.lump(.21*k,0.,.27*k,.07*k,.055*k,.055*k,'Ánade',n=7)
    f.box(.29*k,0.,.26*k,.08*k,.05*k,.02*k,'Pico')


# --- The park --------------------------------------------------------------------------------

camino = curva([(-6.,-62.),(-2.6,-53.),(.8,-45.6),(1.4,-38.6),(-1.2,-32.),(-5.6,-27.),(-9.8,-22.),(-12.4,-16.2),(-12.8,-10.),(-11.2,-5.8),(-9.,-3.9),(-7.65,-3.3)],.6)
carril = curva([(-27.,-39.),(-19.,-43.4),(-10.,-45.),(-1.,-43.2),(6.,-38.6),(12.,-33.2),(17.6,-29.8),(24.,-28.4),(33.,-28.)],.6)
vuelta = curva([(-12.4,-15.6),(-7.4,-13.4),(-2.6,-11.2),(.2,-8.),(1.9,-3.6),(3.1,1.2),(1.9,5.2),(-2.2,8.),(-7.6,8.8),(-13.,6.6),(-15.6,1.6),(-15.,-4.6),(-12.8,-9.6)],.6)


def cinta(name, line, w, mat, lift=.035, o=0.):
    """A ribbon over the ground along a sampled line."""
    f = Frame(name)
    fine = [q for a,b in zip(line,line[1:]) for q in (a,((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(sin(a[2])+sin(b[2]),cos(a[2])+cos(b[2]))))]+[line[-1]]
    n = 4 if w > .5 else 1
    edges = [[al_lado(p,o+(k/n-.5)*w) for k in range(n+1)] for p in fine]
    for a,b in zip(edges,edges[1:]):
        for i in range(n):
            f.face([(*q,suelo(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])],mat)


def lejos_de(line, x, d):
    return min(hypot(x-p[0],d-p[1]) for p in line)


def farola(f, h=1.5, watts=0.):
    f.tube((0.,0.,0.),(0.,0.,.14),.05,'Hierro',.035,n=6)
    f.tube((0.,0.,.14),(0.,0.,h),.022,'Hierro',.016,n=5)
    f.tube((0.,0.,h),(0.,0.,h+.15),.045,'Farol',.07,n=6)
    f.tube((0.,0.,h+.15),(0.,0.,h+.23),.085,'Hierro',.015,n=6)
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


def merendero(x, d, turn, rng, guests=3):
    """A picnic table of planks with its two benches."""
    f = Frame('Merenderos',x,d,suelo(x,d),turn)
    for i in range(5):
        f.box(0.,-.24+.12*i,.42,1.3,.1,.035,'Tablas')
    for s in (-1,1):
        f.box(0.,s*.5,.25,1.3,.16,.035,'Tablas')
        f.beam((s*.45,-.5,.24),(s*.45,.5,.24),.05,.05,'Madera')
        for q in (-1,1):
            f.beam((s*.45,q*.46,0.),(s*.45,q*.16,.41),.05,.05,'Madera')
    for i,(u,v) in enumerate(((-.34,-.5),(.3,.5),(-.1,.5),(.38,-.5))[:guests]):
        g, coat = f.child(u,v,.27,0. if v > 0 else 180.), rng.choice(ropa)
        g.tube((0.,0.,0.),(0.,0.,.26),.09,coat,.08,n=7)
        for s in (-1,1):
            g.line([(s*.05,0.,.03),(s*.06,-.18,.04),(s*.06,-.2,-.22)],.035,'Marino',n=5)
        g.lump(0.,0.,.34,.055,.06,.07,'Piel',n=7)
        g.lump(0.,.015,.37,.062,.062,.055,rng.choice(('Pelo','Pelo claro','Pelo')),n=7)
    f.box(-.1,0.,.47,.2,.14,.1,rng.choice(('Rojo','Azul','Beige')))


def mantel(x, d, turn, tela, rng, guests=3):
    """A picnic on the grass: a striped cloth, a basket and people sitting round it."""
    f = Frame('Meriendas',x,d,suelo(x,d),turn)
    for i in range(7):
        a, b = -.62+.177*i, -.62+.177*(i+1)
        f.face([(p,q,suelo(*[x+p*cos(radians(turn))-q*sin(radians(turn)),d+p*sin(radians(turn))+q*cos(radians(turn))])-suelo(x,d)+.05)
                for p,q in ((a,-.46),(b,-.46),(b,.46),(a,.46))],tela if i%2 else 'Blanco')
    f.box(.12,.08,.13,.24,.16,.14,'Tablas')
    for i,(u,v) in enumerate(((-.5,.1),(.34,-.34),(.46,.34),(-.2,.5))[:guests]):
        g, coat = f.child(u,v,.05,degrees(atan2(v,u))-90.), rng.choice(ropa)
        g.tube((0.,0.,.03),(0.,.02,.3),.1,coat,.085,n=7)
        for s in (-1,1):
            g.line([(s*.05,0.,.06),(s*.11,-.18,.09),(s*.03,-.3,.04)],.036,'Marino',n=5)
        g.lump(0.,0.,.385,.055,.06,.07,'Piel',n=7)
        g.lump(0.,.015,.415,.062,.062,.055,rng.choice(('Pelo','Pelo claro','Pelo')),n=7)


def observatorio(rng):
    """The hide for watching birds: a wooden cabin on posts among the reeds, and the boardwalk that leads to it."""
    x, d, turn = 7.4, -16.6, 16.
    f = Frame('Observatorio',x,d,nivel,turn)
    for u in (-1.,1.):
        for v in (-.7,.7):
            f.tube((u,v,-.7),(u,v,1.),.06,'Corteza',n=6)
    f.box(0.,0.,.62,2.3,1.7,.1,'Tablas')
    for z,h in ((.98,.62),(1.72,.34)):                       # walls with a slit for the eyes
        f.box(0.,.75,z,2.2,.07,h,'Tablas')
        for s in (-1,1):
            f.box(s*1.07,0.,z,.07,1.5,h,'Tablas')
        for i in range(12):
            f.box(-1.05+.19*i,.79,z,.02,.02,h,'Madera')
    f.box(0.,-.75,1.1,1.1,.07,.86,'Tablas')
    for u in (-1.05,1.05):
        for v in (-.74,.74):
            f.box(u,v,1.25,.09,.09,1.2,'Madera')
    f.shape([(-1.35,-1.05,1.8),(1.35,-1.05,1.8),(1.35,1.05,2.16),(-1.35,1.05,2.16),(-1.35,-1.05,1.7),(1.35,-1.05,1.7),(1.35,1.05,2.06),(-1.35,1.05,2.06)],
            [(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3),(7,6,5,4),(6,7,3,2)],'Brezo')
    n = 22
    for i in range(n):                                       # the boardwalk runs back to the shore
        f.box(0.,-1.05-.21*i,.6+.01*i,.98,.19,.05,'Tablas' if i%4 else 'Madera')
    for s in (-1,1):
        for i in range(6):
            v = -1.1-.88*i
            f.tube((s*.5,v,-.6),(s*.5,v,1.12),.035,'Corteza',n=5)
        for z in (.86,1.1):
            f.beam((s*.5,-1.1,z),(s*.5,-5.5,z+.05),.05,.04,'Madera')
    for u,v,t in ((-.25,-2.2,30.),(.2,-3.6,200.)):
        persona(f.child(u,v,.66,t),rng,.6)


def cartel(x, d, turn):
    """A board about the church and the village around it."""
    f = Frame('Carteles',x,d,suelo(x,d),turn)
    for s in (-1,1):
        f.box(s*.34,0.,.36,.06,.06,.76,'Madera')
    f.box(0.,-.03,.6,.84,.04,.46,'Toldo')
    placa(f,0.,-.055,.6,.74,.36,'Beige')
    placa(f,-.18,-.06,.6,.28,.24,'Ladrillo roto')
    for i in range(3):
        placa(f,.17,-.06,.68-.08*i,.28,.025,'Gris oscuro')


def parque(rng):
    """Sand paths, the red cycle track with its riders, tables below the pines, lamps and walkers."""
    cinta('Camino',camino,1.5,'Arena')
    cinta('Vuelta',vuelta,1.05,'Arena',.03)
    cinta('Carril bici',carril,1.35,'Carril',.05)
    for i in range(0,len(carril)-3,5):
        cinta('Carril bici • raya',carril[i:i+3],.06,'Blanco',.065)
    for k in (-.72,.72):
        cinta('Carril bici • bordes',carril,.08,'Granito',.07,k)
    for t,way in ((.16,1),(.235,1),(.33,-1),(.47,1),(.585,-1),(.62,-1),(.8,1)):
        p = carril[round(t*(len(carril)-1))]
        x, d = al_lado(p,.3*way)
        ciclista(Frame('Ciclistas',x,d,suelo(x,d)+.06,degrees(p[2])+(0. if way > 0 else 180.)),.62,rng)
    p = camino[round(.6*(len(camino)-1))]
    ciclista(Frame('Ciclistas',*al_lado(p,.3),suelo(*al_lado(p,.3))+.05,degrees(p[2])),.62,rng)
    for t,r in ((.2,-1.3),(.34,1.3),(.5,-1.3),(.63,1.3),(.76,-1.3),(.9,1.3)):
        x, d = al_lado(camino[round(t*(len(camino)-1))],r)
        farola(Frame('Farolas',x,d,suelo(x,d)),1.7,18.)
    for t,r in ((.12,.95),(.34,.95),(.5,.9),(.68,.95)):
        x, d = al_lado(vuelta[round(t*(len(vuelta)-1))],r)
        farola(Frame('Farolas',x,d,suelo(x,d)),1.5,12.)
    for t,r in ((.13,1.3),(.3,1.3),(.66,1.3),(.8,1.3)):
        x, d = al_lado(carril[round(t*(len(carril)-1))],r)
        farola(Frame('Farolas',x,d,suelo(x,d)),1.7,16.)
    for line,t,r in ((camino,.28,1.25),(camino,.44,-1.25),(camino,.7,1.2),(vuelta,.2,1.),(vuelta,.3,1.),(vuelta,.4,1.),(carril,.72,-1.4)):
        p = line[round(t*(len(line)-1))]
        x, d = al_lado(p,r)
        banco(Frame('Bancos',x,d,suelo(x,d),degrees(p[2])+(0. if r < 0 else 180.)),1.1)
    for x,d,turn in ((-15.,-24.6,20.),(-11.6,-29.4,-30.),(-17.8,-31.2,60.),(17.8,-36.4,-15.),(-5.4,-19.4,35.)):
        merendero(x,d,turn,rng,rng.choice((2,3,4)))
    for x,d,turn,tela,n in ((.7,-19.4,20.,'Rojo',3),(-7.4,-31.,-25.,'Azul',2),(5.8,-32.4,35.,'Rojo',4),(-3.6,-37.4,-10.,'Verde',3),(-5.6,-10.8,15.,'Azul',2)):
        mantel(x,d,turn,tela,rng,n)
    cartel(-9.9,-6.6,-12.)
    cartel(5.2,-24.4,14.)
    spots = [(*al_lado(camino[round(t*(len(camino)-1))],rng.uniform(-.4,.4)),n)
             for t,n in ((.22,2),(.31,3),(.4,1),(.47,2),(.55,2),(.68,3),(.8,2),(.88,1),(.95,3))]
    spots += [(*al_lado(vuelta[round(t*(len(vuelta)-1))],rng.uniform(-.2,.2)),n) for t,n in ((.09,2),(.17,1),(.25,3),(.33,2),(.42,1),(.6,2),(.8,2))]
    gente('paseo',spots+[(-7.9,-6.6,2),(-4.4,-7.6,3),(-1.,-6.2,2)],rng,.6)


def riberas(rng):
    """Reeds round the water, herons in the shallows, ducks, and tamarisks that lean over the shore."""
    for i,p in enumerate(orilla[:-1]):
        x, d = p[:2]
        thick = .5+.5*sin(.43*i+1.3*sin(.19*i))
        if hypot(x-8.6,d+22.6) < 1.8 or abs(x) > 27. or x < 6. and -13. < d < 5. and thick < .8:
            continue
        for _ in range(round(15.*max(0.,thick-.1))):
            a, b = al_lado(p,rng.uniform(-1.1,.9))
            a, b = a+rng.uniform(-.4,.4), b+rng.uniform(-.4,.4)
            carrizo(Frame('Crown clusters • carrizo %d'%(2*int(x > 10.)+int(d < 0.)),a,b,max(nivel-.1,suelo(a,b)),rng.uniform(-25.,25.)),
                    rng.uniform(.8,1.35),rng)
    x, d, r = isla
    for i in range(86):
        a, q = rng.uniform(0.,2*pi), r*sqrt(rng.uniform(.25,1.05))
        u, v = x+1.5*q*cos(a), d+q*sin(a)
        carrizo(Frame('Crown clusters • carrizo 4',u,v,max(nivel-.1,suelo(u,v)),rng.uniform(-25.,25.)),rng.uniform(.75,1.3),rng)
    for i,(u,v,h,q) in enumerate(((1.4,-13.6,2.7,1.5),(1.8,-18.8,3.1,1.8),(12.6,-25.2,3.1,1.8),(18.,-25.4,3.3,1.9),(23.4,-24.4,3.,1.7),(6.1,5.6,2.4,1.4),
                                  (2.6,9.4,2.6,1.5),(x-.4,d+.5,2.5,1.5),(x+1.9,d-.1,2.,1.1),(19.4,13.7,2.8,1.6),(11.4,13.7,2.7,1.5))):
        taray('Tarays %d'%(i%4),u,v,h,q,rng)
    f = Frame('Garzas')
    for u,v,h,turn,blanca,pesca in ((4.6,-7.4,1.15,200.,0,0),(5.9,-10.3,1.1,-20.,0,1),(6.1,.2,1.05,10.,1,0),(6.7,-3.4,1.,160.,1,1),(4.4,-14.4,1.15,20.,0,0),
                                    (9.2,-3.4,1.05,190.,0,0),(16.,-6.2,1.05,-10.,1,0),(12.6,-20.8,1.1,170.,0,1),(16.4,-21.8,1.1,20.,1,0),(8.4,10.7,1.,0.,1,0),
                                    (18.8,5.6,1.05,180.,0,0),(20.6,-18.4,1.1,160.,0,0)):
        garza(f.child(u,v,nivel+.02,turn+rng.uniform(-14.,14.)),h,blanca,pesca)
    g, swum = Frame('Ánades'), []
    for u,v,n in ((8.,-9.2,4),(11.4,3.8,4),(17.2,-11.4,5),(7.8,3.2,3),(20.6,-.4,4),(14.8,8.4,4),(11.8,-14.6,5)):
        for i in range(n):
            for _ in range(20):
                a, b = u+rng.uniform(-1.2,1.2), v+rng.uniform(-.9,.9)
                if all(hypot(a-p,b-q) > .7 for p,q in swum):
                    break
            swum.append((a,b))
            ánade(g.child(a,b,nivel,rng.uniform(-40.,40.)+(180. if u > 12. else 0.)),1.05)


def arboleda(rng):
    """Umbrella pines on the knolls, holm oaks, willows and poplars beyond the church and the water."""
    for x,d,h,r in pinos:
        pino('Pinos %d'%int(x > 0.),x,d,h,r,rng)
    for x,d,h,r in ((-21.,-12.,3.4,1.9),(-18.6,-47.,2.8,1.6),(17.8,-46.2,2.8,1.6),(-22.4,-1.6,3.4,1.9),(22.8,-32.,2.8,1.6),(3.4,-29.6,2.6,1.5)):
        arbol('Encinas %d'%int(x > 0.),x,d,h,r,'Encina',rng,11,.86,leaves=58,k=.56)
    for x,d,h,r in ((-9.4,11.8,2.9,1.4),(-13.2,10.4,3.2,1.6),(-3.6,12.4,2.8,1.4),(14.6,14.4,2.4,1.2),(16.4,14.,2.6,1.3),(23.6,14.,3.,1.5),(-18.4,11.6,3.2,1.6),(-23.4,9.6,3.2,1.6)):
        arbol('Sauces %d'%int(x > 0.),x,d,h,r,'Sauce',rng,8,.9,leaves=40,k=.7)
    for x,d,h in ((-16.2,13.2,4.8),(-14.9,13.8,5.2),(-21.2,12.6,5.),(-6.6,13.4,4.4),(-5.5,13.8,4.8),(-2.4,14.2,4.6),(22.2,13.6,3.6),(29.,13.2,4.6)):
        chopo('Chopos',x,d,h,rng)


def hierbas(rng):
    """Tufts of long grass, poppies and daisies in drifts, and broom on the slopes."""
    f, g = Frame('Crown clusters • hierbas'), Frame('Terrace flowers • amapolas')
    clumps = [(rng.uniform(-20.,20.),rng.uniform(-52.,-13.),rng.choice((0,0,0,3,4,6))) for _ in range(76)]
    sparse = camino[::3]+carril[::3]+vuelta[::3]
    for i in range(5600):
        if i%4:
            x, d, tone = clumps[i%76]
            x, d = x+rng.gauss(0.,1.), d+rng.gauss(0.,.7)
        else:
            x, d, tone = rng.uniform(-21.,21.), rng.uniform(-50.,-8.), 3
        if en_malla(2,x,d) < 1.1 or lejos_de(sparse,x,d) < 1.4:
            continue
        z, h, first = suelo(x,d), rng.uniform(.1,.24), len(f.parts.faces)
        for k in range(6):
            a = 2.4*k+rng.random()
            f.face([(x+.02*cos(a+1.6),d+.02*sin(a+1.6),z-.02),(x-.02*cos(a+1.6),d-.02*sin(a+1.6),z-.02),
                    (x+.55*h*cos(a),d+.55*h*sin(a),z+h*rng.uniform(.7,1.2))],
                   '%s %d'%rng.choice((('Sauce',3),('Sauce',4),('Encina',5),('Carrizo',4),('Carrizo',5))))
        f.finish_crown(first)
        if i%4 and i%2:
            g.lump(x,d,z+1.1*h,.06,.06,.045,'Flor %d'%tone,rng,n=5,bands=2)
    for x,d,r,tone in ((-8.6,-10.6,.6,4),(-10.2,-12.,.5,4),(-4.,-9.6,.5,4),(.4,-10.6,.5,3),(-16.4,-16.,.75,4),(-17.8,-21.6,.7,3),(-6.2,-36.4,.7,4),(-7.6,-38.2,.6,4),
                       (7.8,-42.6,.7,4),(9.2,-44.4,.7,3),(3.4,-26.4,.6,4),(8.6,-28.6,.6,3),(-1.4,-15.4,.55,4),(.4,-23.,.6,3),(14.2,-28.4,.6,4),(-4.6,-48.4,.6,4),(5.4,-49.,.6,4),(-14.8,-47.6,.7,4),
                       (14.6,-48.,.7,4),(-12.6,-35.8,.6,4),(-9.8,-45.4,.55,3),(-1.8,-34.2,.55,4),(7.2,-34.4,.55,4),(11.2,-31.2,.5,3),(18.2,-31.6,.6,4),(-15.6,-19.4,.6,4),(9.6,-47.6,.6,4),(-2.2,-50.6,.6,3),(-8.2,-50.8,.6,4),(-19.,2.8,.7,4),(-12.2,1.2,.5,4),(-15.,7.8,.6,3),(-20.,-23.6,.6,4),(20.2,-40.4,.7,4)):
        retama(x,d,r,rng,tone)


# --- The town ----------------------------------------------------------------------------------

def terraza(f, x, d, z, p, s, tono, rng, tela):
    """One balcony of a block: open below an awning, or glazed in by its owners."""
    f.box(x,-.19*s+d,z+.05*s,.98*p,.4*s,.08*s,'Imposta')
    placa(f,x,d-.008,z+.5*s,.84*p,.82*s,vidrio(rng))
    f.box(x,d-.37*s,z+.22*s,.98*p,.045*s,.3*s,tono)
    for q in (-1,1):
        f.box(x+q*.47*p,d-.2*s,z+.22*s,.045*s,.36*s,.3*s,tono)
    kind = rng.random()
    if kind < .25:
        f.box(x,d-.19*s,z+.66*s,.95*p,.37*s,.54*s,rng.choice(vidrios[:3]))
        f.box(x,d-.19*s,z+.955*s,.98*p,.41*s,.06*s,'Blanco')
    elif kind < .72:
        toldo(f,x,d-.02,z+.99*s,.96*p,rng.choice((.46,.5,.34))*s,rng.choice((.2,.3,.36))*s,tela if rng.random() < .9 else rng.choice(('Beige','Azul','Blanco')))


def bloque(f, w, l, n, rng, s=.54, tono='Ladrillo naranja', techo='plano', tela='Toldo'):
    """The flats of Arroyo Culebro: orange-brown face brick and dark, upright windows."""
    low = .4*s
    top = low+n*s
    f.box(0.,l/2,top/2-.3,w,l,top+.6,tono)
    m = max(3,3*round(w/(3.4*s)))
    p = w/m
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.07*s,'Imposta')
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                terraza(f,x,0.,z,p,s,tono,rng,tela)
                continue
            placa(f,x,-.02,z+.53*s,.5*p,.66*s,'Imposta')
            placa(f,x,-.026,z+.53*s,.42*p,.58*s,vidrio(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.032,z+.82*s-shut/2,.42*p,shut,'Persiana')
    for q in (-1,1):                                       # the ends, with two lines of windows
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(n):
            for x in (-.22*l,.2*l):
                placa(g,x,-.02,low+(j+.55)*s,.3*s,.5*s,'Imposta')
                placa(g,x,-.026,low+(j+.55)*s,.22*s,.42*s,vidrio(rng))
    if techo == 'teja':
        cuatro_aguas(f.child(0.,l/2),w,l,top+.04,.15*l,rng.choice(('Teja','Teja vieja')),.14)
        lift = top+.12*l
    else:
        f.box(0.,l/2,top+.02,w-.06,l-.06,.05,rng.choice(('Grava','Terraza')))
        for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w/2+.03,l/2,.06,l-.2),(w/2-.03,l/2,.06,l-.2)):
            f.box(x,d,top+.13,a,b,.25,tono)
            f.box(x,d,top+.26,a+.03,b+.03,.03,'Imposta')
        lift = top
    for i in range(max(2,round(w/2.4))):
        x = w*((i+.5)/max(2,round(w/2.4))-.5)
        f.box(x,.6*l,lift+.25*s,.9*s,.7*s,.9*s,tono)
        f.box(x,.6*l,lift+.72*s,s,.8*s,.05,'Imposta')
    return top


def saledizo(b, x, y, w, l, eave, ridge, mat):
    """A saddle roof along the longer side."""
    if w > l:
        rows = [(x+i*w/2,y+j,z) for i in (-1,1) for j,z in ((l/2,eave),(-l/2,eave),(0.,ridge))]
    else:
        rows = [(x+j,y+i*l/2,z) for i in (-1,1) for j,z in ((-w/2,eave),(w/2,eave),(0.,ridge))]
    b.add(rows,[(0,3,5,2),(4,1,2,5),(0,2,1),(3,4,5)],mat)


def san_salvador(h):
    """San Salvador: the brick parish church of the old town, with a slate spire on its tower."""
    b = city_parts()
    brick, trim, slate = 'bb6f50', 'efdcbc', '566274'
    b.block(.36*h,.26*h,.17*h,.5*h,.84*h,.34*h,brick)
    saledizo(b,.36*h,.26*h,.54*h,.88*h,.34*h,.45*h,'b5603f')
    b.block(.36*h,.36*h,.2*h,.86*h,.26*h,.4*h,brick)
    saledizo(b,.36*h,.36*h,.9*h,.3*h,.4*h,.48*h,'b5603f')
    lathe(b,.36*h,.36*h,[(.44*h,.15*h),(.56*h,.15*h)],brick,8,pi/8)
    lathe(b,.36*h,.36*h,[(.56*h,.17*h),(.61*h,.13*h),(.68*h,.03*h),(.74*h,.01*h)],slate,8,pi/8)
    bd._shaft(b,0.,0.,0.,.55*h,.17*h,brick,trim,3)
    w, z, k = .17*h, .55*h, .46*h
    bd._square(b,0.,0.,[(z,1.18*w),(z+.06*k,1.02*w),(z+.19*k,.66*w),(z+.4*k,.36*w)],slate)
    bd._square(b,0.,0.,[(z+.4*k,.27*w),(z+.5*k,.27*w)],slate)
    bd._square(b,0.,0.,[(z+.5*k,.42*w),(z+.59*k,.17*w),(z+.96*k,.02*w)],slate)
    b.vertical(0.,0.,z+.93*k,z+1.07*k,.03*w,'bronze',n=4)
    for i in range(4):
        bd._pane(b,.36*h,.26*h,-pi/2,.252*h,(i-1.5)*.18*h,.14*h,.06*h,.13*h,'honey' if i%2 else 'cool')
        bd._pane(b,.36*h,.26*h,0.,.422*h,(i-1.5)*.1*h,.12*h,.045*h,.12*h,'honey' if i%2 else 'cool')
    return b


def la_cubierta(w):
    """The covered bullring: a round brick house with arcades, under a white dome whose two halves slide apart."""
    b = city_parts()
    r, h, n = w/2, .2*w, 32
    lathe(b,0.,0.,[(0.,r),(h,r)],'b96a4a',n)
    for z,k in ((.02*w,1.012),(.095*w,1.012),(h,1.03)):
        lathe(b,0.,0.,[(z,k*r),(z+.014*w,k*r)],'f0e2c8',n)
    for i in range(n):
        a = 2*pi*(i+.5)/n
        bd._pane(b,0.,0.,a,1.002*r,0.,.03*w,.055*w,.055*w,'honey' if i%3 else 'cool')
        bd._pane(b,0.,0.,a,1.002*r,0.,.115*w,.05*w,.065*w,'cool' if i%4 else 'honey')
    dome = [(h+.014*w+.15*w*sin(t),.98*r*cos(t)) for t in (0.,.25,.5,.75,1.,1.25)]
    lathe(b,0.,0.,dome,'e6ebee',n)
    for i in range(16):
        a = 2*pi*i/16
        for (z,q),(y,p) in zip(dome,dome[1:]):
            b.tube((1.006*q*cos(a),1.006*q*sin(a),z+.004*w),(1.006*p*cos(a),1.006*p*sin(a),y+.004*w),.006*w,'9fb0bb',n=3)
    lathe(b,0.,0.,[(dome[-1][0]-.01*w,.33*r),(dome[-1][0]+.02*w,.33*r),(dome[-1][0]+.045*w,.02*r)],'f6f7f4',16)
    return b


def butarque(w):
    """The stadium of Butarque: four stands with blue seats round the pitch, a roof over one of them, four masts."""
    b = city_parts()
    l, h = .78*w, .13*w
    b.block(0.,0.,.012*w,.66*w,.44*w,.024*w,'5f8a48')
    for a,b_,c,out in ((0.,w,.44*w,.39*w),(pi,w,.44*w,.39*w),(pi/2,l,.66*w,.5*w),(-pi/2,l,.66*w,.5*w)):
        c_, s_ = cos(a), sin(a)
        def at(u, v, z):
            return u*c_-v*s_, u*s_+v*c_, z
        back, front = -out, -out+.15*w
        b.face([at(-b_/2,back,0.),at(b_/2,back,0.),at(b_/2,back,h),at(-b_/2,back,h)],'eceae4')
        b.face([at(-b_/2,back,.62*h),at(b_/2,back,.62*h),at(b_/2,back,.8*h),at(-b_/2,back,.8*h)][::1],'2f5fa8')
        b.face([at(-c/2,front,.03*w),at(c/2,front,.03*w),at(b_/2,back,h),at(-b_/2,back,h)],'3f6fb8')
    b.block(0.,.36*w,1.5*h,.9*w,.19*w,.06*h,'f3f3ef')
    for i in range(7):
        b.vertical((i/6-.5)*.84*w,.385*w,h,1.5*h,.006*w,'d8d4cc',n=4)
    for i in (-1,1):
        for j in (-1,1):
            b.vertical(i*.52*w,j*.41*w,0.,3.1*h,.009*w,'cfd2d4',n=5)
            b.block(i*.51*w,j*.4*w,3.1*h,.07*w,.02*w,.05*w,bd._spark('fff0d0',7.))
    return b


def cuartel(w):
    """The former barracks by Sabatini, now the university: four brick wings round a court, stone at the door and corners."""
    b = city_parts()
    l, t, h = .72*w, .16*w, .22*w
    brick = bd.facade('b8664a',.062*w,.066*w,pane=(.44,.6),frame='efe2ca',lit=.4)
    for x,y,a,q in ((0.,-.5*l+.5*t,w,t),(0.,.5*l-.5*t,w,t),(-.5*w+.5*t,0.,t,l-2.*t),(.5*w-.5*t,0.,t,l-2.*t)):
        b.block(x,y,.5*h,a,q,h,brick)
        b.block(x,y,h,a+.02*w,q+.02*w,.012*w,'efe2ca')
        rings(b,[[(x+u*(a/2+.015*w)*k-(u*a/2*k if a > q else 0.)*0.,y+v*(q/2+.015*w)*m,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for z,k,m in ((h+.006*w,1.,1.),(h+.055*w,max(.02,(a-t)/a) if a > q else .04,.04 if a > q else max(.02,(q-t)/q)))],'b8643f')
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.485*w,j*(.5*l-.015*w),.5*h,.05*w,.05*w,h+.01*w,'dccfb8')
    b.block(0.,-.5*l-.004*w,.5*h,.16*w,.03*w,h+.03*w,'e6dac4')
    b.add([(-.09*w,-.5*l-.02*w,h+.02*w),(.09*w,-.5*l-.02*w,h+.02*w),(0.,-.5*l-.02*w,h+.07*w),(-.09*w,-.5*l+.04*w,h+.02*w),(.09*w,-.5*l+.04*w,h+.02*w),(0.,-.5*l+.04*w,h+.07*w)],
          [(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],'e6dac4')
    bd._pane(b,0.,0.,0.,.5*l+.02*w,0.,0.,.06*w,.12*w,'smoke')
    return b


# --- Madrid and the Guadarrama -------------------------------------------------------------------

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


def palacio(w):
    """The Royal Palace above the Manzanares: a long white block on its terrace, and the dome of the chapel."""
    b = city_parts()
    stone, white, lead = 'eee3d0', 'fdf7ea', '7e8896'
    h = .24*w
    b.block(0.,0.,.06*w,1.22*w,.5*w,.12*w,'cdbfa6')
    b.block(0.,0.,.12*w+h/2,w,.4*w,h,stone)
    for z in (.12*w+.34*h,.12*w+.97*h):
        b.block(0.,0.,z,1.02*w,.42*w,.05*h,white)
    for s in (-1,0,1):
        b.block(s*.43*w,-.2*w,.12*w+h/2,.13*w,.03*w,1.04*h,stone)
    for i in range(17):
        x = (i/16-.5)*.95*w
        for z,t in ((.1,.16),(.42,.3),(.78,.1)):
            bd._pane(b,0.,0.,0.,.217*w,x,.12*w+z*h,.026*w,t*h,'honey' if (3*i)%5 < 2 and z > .3 else 'cool',steps=2)
        b.vertical(x+.03*w,-.21*w,.12*w+.36*h,.12*w+.93*h,.006*w,white,n=4)
    lathe(b,.1*w,.1*w,[(.12*w+h,.07*w),(.12*w+1.25*h,.07*w)],stone,12)
    lathe(b,.1*w,.1*w,[(.12*w+1.25*h+.08*w*sin(t),.075*w*cos(t)) for t in (0.,.4,.8,1.2)]+[(.12*w+1.25*h+.13*w,.004*w)],lead,12)
    return b


def almudena(h):
    """The cathedral beside the palace: slate roofs, a ribbed dome and two towers."""
    b = city_parts()
    wall, trim, slate = 'e6dac5', 'fbf4e4', '6c7f98'
    b.block(0.,0.,.21*h,1.05*h,.3*h,.42*h,wall)
    saledizo(b,0.,0.,1.08*h,.34*h,.42*h,.53*h,slate)
    b.block(0.,0.,.21*h,.3*h,.62*h,.42*h,wall)
    saledizo(b,0.,0.,.33*h,.66*h,.42*h,.53*h,slate)
    r = .15*h
    lathe(b,0.,0.,[(.42*h,1.05*r),(.66*h,1.05*r),(.66*h,1.16*r),(.69*h,1.16*r)],wall,12)
    for i in range(12):
        bd._pane(b,0.,0.,i*pi/6,1.05*r,0.,.55*h,.3*r,.09*h,'honey' if i%3 else 'cool',steps=2)
    lathe(b,0.,0.,[(.69*h+.2*h*sin(t),1.06*r*cos(t)) for t in (0.,.3,.6,.9,1.2)],slate,14)
    lathe(b,0.,0.,[(.87*h,.24*r),(.95*h,.22*r),(.95*h,.3*r),(1.02*h,.02*r)],trim,8)
    for s in (-1,1):
        bd._shaft(b,-.5*h,s*.2*h,0.,.58*h,.13*h,wall,trim,3)
        bd._head(b,-.5*h,s*.2*h,.58*h,.13*h,.28*h,'helm',slate,trim)
    return b


def faro(h):
    """The mast of Moncloa with its half-moon deck."""
    b = city_parts()
    lathe(b,0.,0.,[(0.,.034*h),(.84*h,.024*h)],'c9ccd2',8)
    ring = [(.15*h*sin(a),-.15*h*cos(a)) for a in [(i/9.-.5)*3.7 for i in range(10)]]
    back = [(.62*x,.62*y+.03*h) for x,y in ring[::-1]]
    for z,t,m in ((.8*h,.035*h,'dfe3e8'),(.835*h,.03*h,bd._spark('ffd79a',3.)),(.865*h,.02*h,'eef1f4')):
        rings(b,[[(*q,z+k*t) for q in ring+back] for k in (0,1)],m)
    lathe(b,0.,0.,[(.88*h,.03*h),(.93*h,.012*h),(1.08*h,.003*h)],'b9bec6',6)
    return b


def madrid(rng):
    """Madrid, 12 to 20 km away, from the lighthouse of Moncloa on the left to Torrespaña on the right."""
    k, pie = 1.24/lens.scale(131.), horizonte-.008
    def en(u, parts, name, turn=0., haze=.24, top=pie):
        x, z = lens.at(u,top,131.)
        bd.put(parts,name,x,131.,z,turn,haze=haze,paint=True,scale=k)
    en(.8,faro(1.15),'Faro de Moncloa',.2)
    for u,h,w,kind in ((1.22,1.4,.34,'caleido'),(1.71,1.86,.37,'espacio'),(2.2,2.08,.37,'cristal'),(2.67,1.94,.35,'escamas'),(3.17,2.06,.4,'pórtico')):
        en(u,torre_madrid(kind,h,w),'Cuatro Torres',.25,.22)
    en(4.26,bd.skyscraper(1.42,.3,.24,style='fins',crown='flat',tone='e4e0d6',pitch=.075,storey=.09),'Torre Picasso',.2,.3)
    en(4.6,bd.skyscraper(1.05,.34,.24,style='glass',crown='flat',tone='6a5a50',pitch=.08,storey=.09),'Azca',.2,.3)
    en(5.32,palacio(1.75),'Palacio Real',.12,.12,pie+.001)
    en(6.46,almudena(1.1),'Almudena',.5,.12,pie+.001)
    en(7.1,bd.domed(.9,.62,wall='d9a878',cap='7a828e',portico=False,turrets=2,wings=1.1),'San Francisco el Grande',.3,.16,pie+.002)
    en(7.52,bd.skyscraper(.98,.3,.24,style='stone',crown='steps',tone='dccbab',pitch=.075,storey=.09),'Telefónica',.2,.24)
    en(8.04,bd.tv_tower(2.1,pod=.66,wide=1.9,mast='d9d4cc'),'Torrespaña',0.,.2)
    b = city_parts()
    walls = [bd._matter(t,shade=.86) for t in ('d9c8ae','c9ac8e','b98f77','e3dccd','a9b1b6')]
    for i in range(170):
        u = -2.6+13.6*(i+rng.random())/170
        h, w = rng.uniform(.2,.5)*(1.5 if i%11 == 4 else 1.)*(1. if .6 < u < 8. else .75), rng.uniform(.12,.26)
        b.block(u,rng.uniform(-.2,.2),h/2,w,.12,h,rng.choice(walls))
        if rng.random() < .6:
            b.block(u,-.34,rng.uniform(.3,.85)*h,.5*w,.01,.03,rng.choice(('honey','amber','cool')))
    for u,a in ((2.92,-1),(3.16,1)):                       # the leaning pair at the Plaza de Castilla
        b.add([(u+q*.08-a*.12*z,v*.08,.98*z) for z in (0.,1.) for q,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
              [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],bd._matter('6b5f5c',shade=.8))
    en(0.,b,'Madrid',0.,.32)


# -------------------------------------------------------------------------------------------------

rng = Random(1787)
group('09  •  Laguna de Polvoranca')
praderas()
laguna()
riberas(rng)
observatorio(rng)
group('10  •  San Pedro')
san_pedro(rng)
ruinas(rng)
group('11  •  Parque')
parque(rng)
arboleda(rng)
hierbas(Random(9))
group('12  •  Arroyo Culebro')
bloques = ((18.4,18.6,7.2,2.1,4,-9.,'Ladrillo naranja','plano'),(25.8,17.4,7.,2.1,5,-14.,'Ladrillo pardo','teja'),(24.4,23.6,7.2,2.1,4,-6.,'Ladrillo naranja','plano'))
for x,d,w,l,n,turn,tono,techo in bloques:
    bloque(Frame('Bloques',x,d,vega,turn),w,l,n,rng,.42,tono,techo)
group('13  •  Leganés')
ciudad = bd.City('Leganés',62,near=14.,far=106.,top=horizonte+.004,level=vega-.04,turn=.24,shrink=.38,cell=(7.4,6.2),storey=.38,pitch=.3,
                 street=.44,haze=(.02,.46),start=4.)
for x,d,w,l,_,turn,*_ in bloques:
    a = radians(turn)
    ciudad.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+.8,l+1.2,a)
hitos = []
for parts,name,u,top,turn,flood,half in ((butarque(3.7),'Butarque',3.5,.455,.16,.25,2.2),(cuartel(3.7),'Universidad Carlos III',4.2,.4335,-.1,.25,1.7),
                                         (san_salvador(3.9),'San Salvador',6.2,.468,.9,.2,1.2),(la_cubierta(5.),'La Cubierta',8.9,.461,0.,.3,2.4)):
    x, d = ciudad.spot(u,top)
    ciudad.put(parts,x,d,turn,name=name,flood=flood)
    hitos.append((u,d,half))


def barrio(x, d):
    r, u = ciudad.rng.random(), x*lens.scale(d)
    if u < -3.5-.05*d:                                     # the park and dry fields, then the woods towards the Casa de Campo
        return 'copse' if r < .4 else 'park' if r < .62 else 'field' if d < 60. or r < .8 else 'estate'
    for v,far,half in hitos:                               # low ground before the landmarks
        if abs(u-v) < half and far-(11. if far < 50. else 24.) < d < far:
            return 'square' if d > far-5. else 'villas' if r < .6 else 'park'
    if hypot(u-6.4,.4*(d-26.)) < 2.6:
        return 'old' if r < .9 else 'square'
    if d < 20.:                                            # gardens before the first houses
        return 'park' if r < .5 else 'villas' if r < .84 else 'copse'
    return 'quarter' if r < .46 else 'estate' if r < .72 and d > 36. else 'villas' if r < .84 else 'park'


ciudad.fill(barrio,walls=('c9754a','b8643f','a85a3e','d9b48c','e6dcc8','cf8a5e','bf7552'),roofs=('b5653f','a3573a','c27c55','a9a39a'),
            roof=('hip','flat','flat'),rise=.17,pines=.26,slabs=(5,6,7,8),crops=('b8ab5c','cdb86c','8a9a54','a9a85a'),
            lit=.34,lamps=5,floors=(2,3,3,4),where=lambda x,d: d > 14.2 and float(tierra([x],[d])[0]) > 2.6,fit=True,leafy=1.05)
ciudad.stats()
group('14  •  Madrid y Guadarrama')
bd.air(day='c3d3e6')
bd.hills('Casa de Campo',[(-40,1.),(-27,.95),(-21,1.1),(-16.4,.8),(-12.,1.02),(-8.4,.8),(-5.,.92),(-1.6,.7),(2.2,.5),(5.8,.42),(9.6,.6),
                          (13.4,.7),(18.,1.),(24.,.8),(40,.9)],
         d=118.,foot=horizonte+.001,haze=.17,woods=('2f4735','546b46'),seed=5,lights=(26,-20.,20.),detail=.62)
madrid(Random(28))
bd.hills('Monte de El Pardo',[(-40,1.1),(-25,1.3),(-19.6,1.1),(-14.6,1.3),(-10.,1.),(-5.,1.1),(-2.4,1.),(1.4,1.16),(5.4,.9),(9.,1.1),(12.6,1.),
                              (17.,1.2),(22.,1.),(40,1.1)],
         d=148.,foot=horizonte-.001,haze=.34,sky=.08,woods=('45604c','7a8a66'),mist=.5,seed=12,detail=.55)
bd.mountains('Guadarrama',[(-40,1.1),(-26,1.5),(-21,1.9),(-18.6,1.6),(-16.,1.9),(-14.,1.75),(-12.6,2.15),(-11.9,1.95),(-11.2,2.2),(-10.4,1.95),(-9.4,2.35),
                           (-8.6,2.3),(-7.1,3.2),(-6.2,2.8),(-5.2,2.),(-4.2,2.05),(-2.8,2.1),(-1.2,1.75),(.6,1.5),(2.4,1.2),(4.6,1.05),(7.4,1.15),
                           (10,.95),(14,.9),(18,.75),(40,.5)],
             d=205.,foot=horizonte-.002,haze=.36,sky=.18,rugged=.6,snow=1.6,treeline=.42,rock=('8f90a4','666a88'),
             cover=('55667a','7a8696'),seed=23,detail=.8)
finish()
