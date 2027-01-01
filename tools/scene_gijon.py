"""Gijón. San Pedro at the end of San Lorenzo beach, below Cimavilla, the Elogio del Horizonte and the port of El Musel."""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

import numpy as np

from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 2.85
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, horizon = -1.8, 47.
skyline = lens.see(0.,horizon,sea)[1]
iglesia = Frame('Iglesia de San Pedro',-3.95,5.03,0.,-115.)     # the axis runs from the square to the sea, east-north-east


# --- Materials -------------------------------------------------------------------------------

def silleria(name, warm, cool, mortar, course, ways):
    """Coursed stone. The blocks run along the horizontal direction ways."""
    mat = surface(name,warm,.8,texture=(cool,(2.3,2.6,3.9),.014))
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
                       ('Brick Width',2.1*course),('Row Height',course),('Mortar Size',.05*course),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .76 if name == 'Arenisca' else .6
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


silleria('Arenisca','d7b583','b0824c','785437',.161,iglesia.x+iglesia.d)
silleria('Muralla','aeaa92','807968','695947',.19,xyz(1.,.7,0.))
silleria('Mampostería','bda784','917c5b','705e44',.1,xyz(1.,.8,0.))
silleria('Ladrillo','b05c3e','8c452f','c09a80',.05,xyz(1.,.7,0.))
silleria('Ladrillo claro','c98a5f','a86b45','d3b18c',.05,xyz(1.,.7,0.))
for name,tone,shade in (
        ('Estuco','f3ebdb','d6cab4'), ('Arenisca lisa','e6c284','c59956'), ('Arenisca parda','b78c54','8a673c'), ('Sombra','4b423a','2c2723'),
        ('Cal','ece2cf','c8baa1'), ('Crema','e7c891','c39f66'), ('Ocre','daa24e','ab7533'), ('Rosa','dea588','b17459'), ('Celeste','a3c1ce','7596a8'),
        ('Verdoso','b5c29b','86936c'), ('Terracota','c67a53','965436'), ('Gris','c2bdb1','948f83'), ('Almagre','b4553c','873b2a'), ('Piedra','d0c0a0','a08f6f'),
        ('Teja','c8714a','954c31'), ('Teja vieja','b0694a','7c4631'), ('Teja parda','9f6a50','6f4636'), ('Teja clara','d28760','a35f3f'), ('Teja vieja clara','ba7857','86503a'),
        ('Teja parda clara','ad7b61','7e533f'), ('Azotea','b4a590','8c7c68'),
        ('Baldosa','d2bf9c','ad9872'), ('Baldosa gris','aca291','857c6b'), ('Asfalto','65656f','4a4a53'), ('Carril bici','a5543c','7f3d2a'), ('Losa','c1ae8b','94845f'),
        ('Hormigón','bfb8a8','938c7c'), ('Hormigón dorado','cdb98f','a08a60'), ('Muelle','b0a48d','83775f'), ('Senda','d9c59c','b49c70'),
        ('Roca','a3937c','6e6050'), ('Roca clara','c2b094','8c7a62'), ('Césped','76964a','527235'), ('Césped claro','8faa53','68873f'), ('Casca','7d6450','52402f'),
        ('Madera','8f6a4a','5f422e'), ('Zinc','aab1b3','7e868a'), ('Carbón','615c5a','45413f'), ('Piscina roja','c4654a','98452f')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8f0'), ('Rojo','cc3529'), ('Azul','2468a4'), ('Azul claro','62a6cc'), ('Verde','2f8159'), ('Amarillo','f4c03d'), ('Naranja','ea752c'), ('Marino','25364f'),
        ('Rosa fuerte','dc6a8b'), ('Lila','9d8fc4'), ('Turquesa','3fb3ae'), ('Piel','dba078'), ('Piel morena','ae7450'), ('Piel clara','edbb98'), ('Pelo','3a2a22'), ('Pelo claro','a8804e'),
        ('Goma','2a2a2e'), ('Carena','8f3b2e'), ('Puerta','5d3d2c'), ('Puerta verde','355a4a'), ('Toalla','f0dfbe')):
    surface(name,tone,.6)
surface('Hierro','2e3335',.42,.4)
surface('Acero','c3c9cb',.25,.7)
surface('Cristal','2f4350',.2,.3)
surface('Barandilla de vidrio','9fc0c9',.18,.2)
surface('Campana','6b5a36',.35,.6)
surface('Farol','ffd693',.32,glow=6.)
surface('Lámpara','ffe7b2',.32,glow=7.)
surface('Señal roja','ff3a2c',.32,glow=6.)
surface('Señal verde','36e79a',.32,glow=5.)

vidrios = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidrios.append('Vidrio %d'%i)
    bs = surface(vidrios[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
bs = surface('Vidriera','253448',.41,.08,('171e2d',(9.,9.,9.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffb45e')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.12,'day':0.,'evening':.059,'dusk':.83,'night':1.5}[phase],frame)
bs = surface('Piscina','35bcc4',.08,.1,('1f98ab',(1.2,1.2,1.2),.006)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('4fe0dc')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.08,'day':.05,'evening':.1,'dusk':.35,'night':.5}[phase],frame)

for family,tones in (
        ('Tamarisco',('4d6350','5e755a','71886a','889e7c','9fb28e','b5c5a1','ccd7b8')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Tojo',('33452a','44592f','586d38','6e8142','889550','a8a855','cdbb52'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','e0668a','f2b63c','8d8fd0')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def half(loop, u, v, c):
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


def sides(loop):
    """Every side of a counterclockwise outline as (u, v, c). A point lies u*x+v*d-c metres inside it."""
    out = []
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        out.append(((b-e)/n,(c-a)/n,((b-e)*a+(c-a)*b)/n))
    return out


def inset(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for u,v,c in sides(loop):
        out = half(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def middle(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def slim(loop, least=.5):
    """Whether a plot is too thin for a house."""
    return 4*pi*area(loop) < least*sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(loop,loop[1:]+loop[:1]))**2


def tidy(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def cut(loop, rng, gap, skew=.1):
    """Cut a block across its longer side and leave a lane between the parts."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,skew)
    u, v = cos(way), sin(way)
    x, d = middle(loop)
    c = x*u+d*v+rng.uniform(-.13,.13)*size
    return half(loop,u,v,c-gap/2), half(loop,-u,-v,-c-gap/2)


def plots(loop, rng, plot):
    """Divide a quarter into rows of houses, with a lane through the larger ones."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.72,1.5):
        return [loop]
    gap = rng.uniform(.45,.65) if size > 12.*plot else 0.
    return [house for part in cut(loop,rng,gap) for house in plots(part,rng,plot)]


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


def across(line, d):
    """The x of a line of (d, x) points at depth d."""
    for (a,x),(b,y) in zip(line,line[1:]):
        if d <= b:
            return x+(y-x)*max(0.,(d-a)/(b-a))
    return line[-1][1]


# --- The lie of the land ---------------------------------------------------------------------

# The top of the sea wall, from the cove round the apse, along the church and then along the whole beach.
muro = curve([(8.8,4.6),(8.9,1.4),(7.2,-1.5),(2.9,-3.25),(-1.5,-1.2),(-5.8,.8),(-7.6,.3),(-8.8,-1.8),(-9.2,-5.6),(-9.25,-11.),(-9.,-17.),
              (-8.5,-24.),(-7.6,-31.),(-6.1,-39.),(-3.9,-47.),(-1.2,-55.),(2.2,-63.),(5.6,-70.)],.25)
corner = min(range(len(muro)),key=lambda i: hypot(muro[i][0]+5.8,muro[i][1]-.8))
paseo = muro[corner:]                 # the promenade proper, towards the viewer
wall_x = sorted((d,x) for x,d,_ in paseo)
orilla = curve([(12.4,2.),(9.6,-1.6),(6.2,-4.2),(3.3,-6.4),(2.2,-10.),(2.1,-16.),(2.8,-23.),(4.2,-31.),(6.3,-39.),(8.9,-46.),(12.4,-53.),(17.,-61.),(23.,-70.)],.25)
shore_x = sorted((d,x) for x,d,_ in orilla)
# Behind Cimavilla the coast of the harbour runs away to the west.
coast = [(24.,-3.6),(27.,-6.6),(31.,-8.8),(36.,-10.4),(41.,-12.),(47.,-13.6),(60.,-15.)]
frentes = [(-7.9,8.3),(-10.9,6.9),(-13.3,4.3),(-15.2,.6),(-16.5,-4.2),(-17.5,-10.),(-18.3,-16.),(-18.9,-22.)]


def barrio(a, b):
    """Cimavilla's own axes: a along the street behind the church, b up towards the headland."""
    return -1.5+.906*a+.423*b, 10.3-.423*a+.906*b


def suelo(x, d):
    """Flat by the beach, sinking towards the horizon, with Cimavilla climbing to the headland."""
    a, b = .906*(x+1.5)-.423*(d-10.3), .423*(x+1.5)+.906*(d-10.3)
    hill = 1.9*ease((a+4.)/9.)*ease((b+1.)/9.)*(1.-ease((d-19.)/6.))
    return -1.72*ease((d-9.)/(horizon-9.))+hill


def far(d):
    """How much the city and the boats shrink on their way to the horizon."""
    return 1.-.58*ease((d-6.)/42.)**.8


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


def ribbon(f, line, r0, r1, lift, mat):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        quad = [beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0)]
        f.face([(x,d,suelo(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


# --- The bay ---------------------------------------------------------------------------------

def offshore(X, D):
    """How far points lie out at sea from the waterline, and where along the beach."""
    px, pd, ph = np.array(orilla).T
    off, along = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,8000):
        x, d = X.ravel()[k:k+8000,None], D.ravel()[k:k+8000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        u, v = x[:,0]-px[i], d[:,0]-pd[i]
        off[k:k+8000] = np.copysign(np.hypot(u,v),v*np.cos(ph[i])-u*np.sin(ph[i]))
        along[k:k+8000] = .25*i
    return off.reshape(X.shape), along.reshape(X.shape)


# Lines of surf: distance from the waterline, height, share of foam and phase.
breakers = ((1.15,.07,1.,.4),(2.7,.12,1.,2.1),(4.7,.15,.9,4.4),(7.1,.17,.75,.9),(10.2,.15,.5,3.3))
rocks = [(12.4,2.),(13.6,5.4),(13.6,8.4),(15.2,11.6),(16.2,16.4),(15.6,21.6),(12.6,26.2),(8.,27.8)]     # surf along the cliffs


def mar():
    """The Cantabrian Sea: green over the sand, lines of surf bending round the bay, blue out to the horizon."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.14),('Metallic',.21),('Specular IOR Level',.31)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('063951')
    ramp.color_ramp.elements[1].color = color('147897')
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
    for label,tone in (('Bajío','2db8a3'),('Viento','469cba')):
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
    link(product(field('Espuma'),grain((3.2,3.2,1.),.2,.5)),lace.inputs[0])
    link(product(field('Espuma'),grain((11.,11.,1.),.28,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    ni, nj = 230, 290
    D = np.repeat([-67.+(horizon+67.)*(j/nj)**.96 for j in range(nj+1)],1)
    left = [across(shore_x,d)-1.3 if d < 2. else 11.1-20.*ease((d-2.)/18.) if d < 22. else min(-8.9,across(coast,d)-3.) for d in D]
    right = [lens.reach(d)+4. for d in D]
    t = np.linspace(0.,1.,ni+1)[:,None]
    X = np.array(left)+(np.array(right)-np.array(left))*(.42*t+.58*t**2.1)
    D = np.broadcast_to(D,X.shape)
    off, s = offshore(X,D)
    cliff = np.min([np.hypot(X-np.clip(a+((X-a)*(p-a)+(D-b)*(q-b))/((p-a)**2+(q-b)**2)*(p-a),min(a,p),max(a,p)),
                             D-np.clip(b+((X-a)*(p-a)+(D-b)*(q-b))/((p-a)**2+(q-b)**2)*(q-b),min(b,q),max(b,q)))
                    for (a,b),(p,q) in zip(rocks,rocks[1:])],axis=0)
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    Z = .012*np.sin(.8*X+3.3*D+roll)+.007*np.cos(.947*X-5.2*D+.67*roll)
    foam = np.zeros(X.shape)
    near = (D < 3.)
    for r,h,share,phase in breakers:
        bend = r*(.1*np.sin(.34*s+phase)+.06*np.sin(.83*s+2.3*phase)+.035*np.sin(2.1*s))
        q = off-r-bend
        whole = np.clip(.62+.75*np.sin(.27*s+1.7*phase)+.35*np.sin(.71*s+phase),0.,1.)          # how much of the crest has broken
        crest = np.where(q < 0.,np.exp(-(q/.17)**2),np.exp(-(q/.55)**2))
        Z += near*h*crest*(.55+.45*whole)
        foam = np.maximum(foam,near*share*whole*np.maximum(np.exp(-((q+.1)/.17)**2),.62*np.exp(-np.maximum(0.,q)/.75)*(q > -.1)))
    wash = off+.18+.16*np.sin(1.1*s)+.1*np.sin(2.7*s+.6)
    foam = np.maximum(foam,near*np.exp(-(wash/.16)**2))
    foam = np.maximum(foam,near*.45*np.exp(-((off-.62-.14*np.sin(1.7*s))/.12)**2))
    foam = np.maximum(foam,.95*np.exp(-(np.maximum(0.,cliff-.12)/(.34+.16*np.sin(1.9*X+1.3*D)))**2)*(D > 1.))
    # A long swell from the north-west reaches the mouth of the bay.
    swell = np.sin(2.5*(.82*X+.57*D)+.6*np.sin(.21*X-.33*D))
    out_there = np.clip((off-9.)/5.,0.,1.)
    Z += .03*swell*out_there*np.clip((44.-D)/20.,0.,1.)
    Z += .022*np.clip((1.6-off)/1.6,0.,1.)*(D < 3.)                                              # the last wave runs up the sand
    away = np.clip((D-6.)/36.,0.,1.)
    u = X*np.array([lens.scale(d) for d in D[0]])
    fields = dict(
        Espuma=np.clip(foam,0.,1.),
        Bajío=np.clip(.78*np.exp(-np.maximum(0.,off)/3.4)*(D < 4.)+.35*np.exp(-np.maximum(0.,cliff)/1.1),0.,1.),
        Viento=np.clip((.08+.5*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.12*away+.1*np.maximum(0.,swell)*out_there,0.,.62),
        **{label:np.exp(-((u-sun_at)/(.42+.034*np.maximum(0.,horizon-D)))**2)*np.clip((D-6.)/16.,0.,1.)
           for label,sun_at in (('Sol',sunset),('Alba',sunrise))})
    ob = grid_mesh('Mar Cantábrico',ni,nj,lambda i,j: xyz(X[i,j],D[i,j],sea+Z[i,j]),'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())


def arena():
    """Fine golden sand, dark and shining where the tide has just left it."""
    tree = surface('Arena','eabd75',.9,texture=('cd944d',(1.1,.62,.8),.019)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange')]
    wet.attribute_name = 'Mojada'
    # Trampled sand: fine dimples that catch the low light.
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .84, 1.05
    shade = add('ShaderNodeVectorMath')
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('896242')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .102
    link(gloss.outputs[0],bs.inputs['Roughness'])
    ni, nj = 90, 270
    D = np.linspace(-70.,1.6,nj+1)
    left = np.array([across(wall_x,d)-.2 for d in D])
    right = np.array([across(shore_x,d)+1.5 for d in D])
    t = np.linspace(0.,1.,ni+1)[:,None]
    X = left+(right-left)*t
    D = np.broadcast_to(D,X.shape)
    off, s = offshore(X,D)
    Z = beach_z(off)
    ob = grid_mesh('Shore',ni,nj,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Arena')
    edge = np.clip((off+1.5+.5*np.sin(.5*s)+.3*np.sin(1.3*s+1.))/.6,0.,1.)
    # Runnels and shallow pools that the ebb leaves behind, parallel to the water.
    pools = np.exp(-((off+3.1+.35*np.sin(.41*s)+.2*np.sin(1.1*s))/.34)**2)*np.clip(1.9*np.sin(.33*s+.8)+.5*np.sin(.9*s)-.3,0.,1.)
    ebb = np.exp(-((off+2.35+.34*np.sin(.83*s)+.18*np.cos(2.4*s))/.39)**2)
    wetness = np.maximum.reduce((edge,np.clip((pools-.29)/.5,0.,1.),.87*ebb))
    ob.data.attributes.new(name='Mojada',type='FLOAT',domain='POINT').data.foreach_set('value',wetness.ravel())


def beach_z(off):
    """Height of the sand at a distance from the waterline."""
    return sea+np.where(off < 0.,.9*(1.-np.exp(np.minimum(0.,off)/7.5))*1.12,-.09*off)


def on_sand(x, d):
    off, _ = offshore(np.array([x]),np.array([d]))
    return float(beach_z(off)[0]), float(off[0])


# --- Sea wall and promenade ------------------------------------------------------------------

def sea_wall():
    f = Frame('Muro de San Lorenzo')
    profile = ((-.07,-2.1),(0.,-.13),(-.06,-.12),(-.06,-.02),(-.02,.02),(.24,.02))      # batter, string course and coping
    mats = ('Muralla','Piedra','Piedra','Piedra','Piedra')
    for p,q in zip(muro,muro[1:]):
        for (a,z),(b,y),mat in zip(profile,profile[1:],mats):
            f.face([(*beside(q,a),z),(*beside(p,a),z),(*beside(p,b),y),(*beside(q,b),y)],mat)


def land():
    """The ground under everything ashore."""
    n = 90
    def west(i, j):
        d = -72.+72.8*j/n
        r = across(wall_x,d)-.1
        return xyz(r+(-46.-r)*(i/24)**1.6,d,-.05)
    grid_mesh('Bank',24,n,west,'Losa')
    def town(i, j):
        d = .8+(horizon+3.-.8)*j/60
        r = 9. if d < 9.5 else 9.-9.*ease((d-9.5)/9.) if d < 24. else across(coast,d)
        x = r+(-46.-r)*(i/46)**1.35
        return xyz(x,d,suelo(x,d)-.05)
    grid_mesh('Bank',46,60,town,'Losa')
    f = Frame('Atrio de San Pedro')
    centre = (2.2,2.6)
    for p,q in zip(muro[:corner],muro[1:corner+1]):
        f.face([(*centre,0.),(*q[:2],0.),(*p[:2],0.)],'Baldosa')
    f.face([(*centre,0.),(8.8,4.6,0.),(8.8,7.4,0.),(-5.8,7.4,0.),(-5.8,.8,0.)],'Baldosa')


# --- Walls, openings and roofs ---------------------------------------------------------------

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


def celosia(f, x, z, w, h, frame=.045):
    """A round-headed window closed with a stone lattice."""
    g = f.child(x,0.,z)
    arch(g,w,h-w*.5,w*.5,frame,'Arenisca parda','Vidriera',depth=1.4)
    for i in (-1,1):
        panel(g,i*w*.17,-.022,h*.46,w*.046,h*.9,'Arenisca lisa')
    rows = max(3,round(h/w*2.25))
    for i in range(1,rows):
        t = i/rows
        panel(g,0.,-.0165,h*t,w*(1. if t < .72 else .7),w*.046,'Arenisca lisa')
    g.box(0.,-.026,-.02,w*1.3,.06,.04,'Arenisca lisa')


def lombard(f, a, b, step, mat='Arenisca lisa', n=4):
    """Little hanging arches between two points on a wall, stepped along a rake."""
    (x0,z0), (x1,z1) = a, b
    count = max(1,round(abs(x1-x0)/step))
    w = abs(x1-x0)/count
    for i in range(count):
        t = (i+.5)/count
        arch(f.child(x0+(x1-x0)*t,0.,z0+(z1-z0)*t-.62*w),w*.7,.16*w,w*.33,w*.15,mat,n=n,depth=1.5)


def tiles(f, a, b, c, e, mat='Teja', step=.13, thick=.028):
    """Rows of rounded tiles down one slope. a-b is the eave, e-c the ridge above it."""
    def at(u, v, lift=0.):
        p = [(1-v)*((1-u)*a[i]+u*b[i])+v*((1-u)*e[i]+u*c[i]) for i in range(3)]
        return p[0], p[1], p[2]+lift
    f.face([a,b,c,e],mat)
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/step))
    for i in range(n):
        u, w = (i+.5)/n, .3/n
        f.shape([at(u-w,0.),at(u,0.,thick),at(u+w,0.),at(u-w,1.),at(u,1.,thick),at(u+w,1.)],
                [(0,1,4,3),(1,2,5,4),(0,2,1)],mat+' clara' if i%3 else mat)


def gabled(f, w, d0, d1, eave, ridge, over=.09, step=.13):
    """A pitched roof along d with verge boards and a ridge."""
    k = (ridge-eave)/w
    for s in (-1,1):
        corners = [(s*(w+over),d0,eave-over*k),(s*(w+over),d1,eave-over*k),(0.,d1,ridge),(0.,d0,ridge)]
        tiles(f,*(corners if s > 0 else [corners[i] for i in (1,0,3,2)]),step=step)
        for d,t in ((d0,-1),(d1,1)):
            f.face([(s*(w+over),d,eave-over*k),(0.,d,ridge),(0.,d,ridge-.07),(s*(w+over),d,eave-over*k-.07)][::s*-t],'Arenisca lisa')
        f.face([(s*(w+over),d0,eave-over*k-.07),(s*(w+over),d1,eave-over*k-.07),(s*(w+over),d1,eave-over*k),(s*(w+over),d0,eave-over*k)][::s],'Arenisca lisa')
    f.tube((0.,d0,ridge+.012),(0.,d1,ridge+.012),.034,'Teja clara',n=5)


pairs = {'Teja':'Teja clara','Teja vieja':'Teja vieja clara','Teja parda':'Teja parda clara'}


def roof(f, loop, z, slope, gables=(), mat='Teja', over=.08, step=.13, rows=True):
    """A tiled roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    lines = sides(loop)
    rising = [i for i in range(len(loop)) if i not in gables]
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for i,(u,v,c) in enumerate(lines):
        wide = half(wide,-u,-v,(over if i in rising else .04)-c)
    for i in rising:
        u, v, c = lines[i]
        part = wide
        for j in rising:
            if j != i:
                p, q, r = lines[j]
                part = half(part,u-p,v-q,c-r)
        part = tidy(part,.02)
        if len(part) < 3:
            continue
        f.face([(x,d,z+slope*(u*x+v*d-c)) for x,d in part],mat)
        rims = list(zip(part,part[1:]+part[:1]))
        for a,b in rims:
            x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
            t = u*x+v*d-c
            if any(j > i and abs(p*x+q*d-r-t) < 1e-4 and abs(p*a[0]+q*a[1]-r-u*a[0]-v*a[1]+c) < 1e-4 for j,(p,q,r) in enumerate(lines) if j in rising):
                f.tube((*a,z+slope*(u*a[0]+v*a[1]-c)+.01),(*b,z+slope*(u*b[0]+v*b[1]-c)+.01),.028,pairs.get(mat,mat),n=4)
        if not rows:
            continue
        along = [x*v-d*u for x,d in part]
        low, high = min(along), max(along)
        n = max(1,round((high-low)/step))
        w, ridge = .3*(high-low)/n, pairs.get(mat,mat)
        for k in range(n):
            s, ts = low+(high-low)*(k+.5)/n, []
            for (a,b),(c1,e) in rims:
                p, q = a*v-b*u-s, c1*v-e*u-s
                if p*q < 0:
                    k1 = p/(p-q)
                    ts.append(u*(a+k1*(c1-a))+v*(b+k1*(e-b))-c)
            if len(ts) > 1 and max(ts)-min(ts) > .12:
                strip = [(v*(s+o)+u*(t+c),v*(t+c)-u*(s+o),z+slope*t+l) for t in (min(ts),max(ts)-.03) for o,l in ((-w,0.),(0.,.026),(w,0.))]
                f.shape(strip,[(0,1,4,3),(1,2,5,4),(0,2,1)],ridge if k%3 else mat)


def gable(lines, rising, a, b):
    """Breaks in the roof line above an upright side, as (x, d, height at unit pitch)."""
    ends = [[u*p[0]+v*p[1]-c for p in (a,b)] for u,v,c in (lines[i] for i in rising)]
    out = []
    for i,(p,q) in enumerate(ends):
        for r,s in ends[i+1:]:
            k = (q-p)-(s-r)
            t = (r-p)/k if abs(k) > 1e-6 else -1.
            if .02 < t < .98 and all(e+(g-e)*t > p+(q-p)*t-1e-6 for e,g in ends):
                out.append((t,p+(q-p)*t))
    return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h) for t,h in sorted(out)]


# --- What hides what -------------------------------------------------------------------------

grid, west_end, south_end = .2, -40., -80.
roofs = np.full((420,680),-9.)


def mark(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(419,int((v-west_end)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(679,int((v-south_end)/grid))) for v in (min(ds),max(ds))]
    x = west_end+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south_end+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def height(x, d):
    i, j = int((x-west_end)/grid), int((d-south_end)/grid)
    return roofs[i,j] if 0 <= i < 420 and 0 <= j < 680 else -9.


def seen(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = -x, -(focus+d)
    n = hypot(u,v)
    return all(z+tan(angle)*s+slack > height(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def in_view(x, d, z=1., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 21.1+margin and top < 1.06


def facing(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = -x, -(focus+d)
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def wall(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- San Pedro -------------------------------------------------------------------------------

wide, long = 3.36, 9.6            # half the width of the five naves, and their length without the apse
arm0, arm1 = 5.9, 8.4             # the raised transept


def tower(f):
    """The bell tower over the porch: stepped corner buttresses, a blind arch, the belfry and a stone spire."""
    r = .84
    prism(f,[(-r,-r),(r,-r),(r,r),(-r,r)],1.2,5.62,'Arenisca')
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a).child(0.,-r)
        for s in (-1,1):
            # Buttresses with a weathered offset half way up.
            x = s*(r-.14)
            g.box(x,-.06,2.4,.3,.13,3.2,'Arenisca')
            g.shape([(x+u*.15,v,z) for u,v,z in ((-1,-.125,4.),(1,-.125,4.),(1,0.,4.22),(-1,0.,4.22),(-1,0.,4.),(1,0.,4.))],[(0,1,2,3),(0,3,4),(1,5,2)],'Arenisca lisa')
            g.box(s*(r+.045),0.,2.2,.09,.3,2.8,'Arenisca')
        arch(g.child(0.,0.,2.7),1.02,2.05,.51,.064,'Arenisca parda',None,n=10,depth=1.48)
        for z in (3.34,4.2):
            g.box(0.,-.012,z+.21,.46,.05,.46,'Arenisca lisa')
            for s in (-1,1):
                arch(g.child(s*.1,-.036,z+.05),.13,.2,.065,.018,'Arenisca lisa','Vidriera',n=5)
        lombard(g,(-r,5.56),(r,5.56),.17)
        g.box(0.,-.045,5.66,2.*r+.18*(a%2),.09,.08,'Arenisca lisa')
        g.box(0.,-.02,5.6,2.*r+.05*(a%2),.05,.05,'Arenisca lisa')
    prism(f,[(-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9)],5.7,5.74,'Arenisca lisa')
    r, c = .74, .2
    ring = [(-r+c,-r),(r-c,-r),(r,-r+c),(r,r-c),(r-c,r),(-r+c,r),(-r,r-c),(-r,-r+c)]
    prism(f,ring,5.72,6.66,'Arenisca')
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a).child(0.,-r)
        arch(g.child(0.,-.002,5.805),.414,.4,.207,.069,'Arenisca parda','Sombra',n=8,depth=1.56)
        g.box(0.,-.067,5.79,.621,.172,.07,'Arenisca lisa')
        g.lump(0.,-.035,6.12,.085,.05,.1,'Campana',n=7,bands=4)
        g.tube((-.13,-.035,6.24),(.13,-.035,6.24),.018,'Madera',n=4)
        # Small gabled stones cover the cut corners.
        h = f.child(0.,0.,0.,90.*a+45.)
        q = -(r-c*.5)*1.414-.006
        h.shape([(-.17,q,5.74),(.17,q,5.74),(0.,q,6.2),(0.,q+.2,5.74)],[(0,1,2),(1,3,2),(3,0,2)],'Arenisca lisa')
    prism(f,[(1.1*x,1.1*d) for x,d in ring],6.64,6.71,'Arenisca lisa')
    prism(f,[(1.18*x,1.18*d) for x,d in ring],6.71,6.76,'Arenisca lisa')
    # Courses of stone step inwards up to the ball and the cross.
    n = 13
    for i in range(n):
        a, b = 1.12*(1.-(i/n)**1.06), 1.12*(1.-((i+1)/n)**1.06)
        z, y = 6.76+1.3*i/n, 6.76+1.3*(i+1)/n
        low, up = [(x*a,d*a,z) for x,d in ring], [(x*(b+.035),d*(b+.035),y) for x,d in ring]
        for k in range(8):
            m = (k+1)%8
            f.face([low[k],low[m],up[m],up[k]],'Arenisca parda' if i%2 else 'Arenisca')
        f.face(up,'Arenisca lisa')
    f.lump(0.,0.,8.12,.075,.075,.075,'Arenisca lisa',n=8,bands=4)
    f.box(0.,0.,8.5,.035,.035,.7,'Hierro')
    f.box(0.,0.,8.62,.34,.035,.035,'Hierro')


def church():
    f = iglesia
    # Steps all round, then the low body of the five naves.
    for k,z in ((.26,.06),(.14,.12)):
        prism(f,[(-wide-k,-.6-k),(wide+k,-.6-k),(wide+k,long+k),(-wide-k,long+k)],-.02,z,'Piedra')
    prism(f,[(-wide,0.),(wide,0.),(wide,long),(-wide,long)],.1,1.5,'Arenisca')
    for s in (-1,1):
        for d0,d1 in ((0.,arm0),(arm1,long)):
            corners = [(s*(wide+.12),d0,1.5),(s*(wide+.12),d1,1.5),(s*1.02,d1,2.26),(s*1.02,d0,2.26)]
            tiles(f,*(corners if s > 0 else [corners[i] for i in (1,0,3,2)]))
        f.face([(s*wide,0.,1.5),(s*1.02,0.,1.5),(s*1.02,0.,2.24)][::s*-1],'Arenisca')
        f.face([(s*wide,long,1.5),(s*1.02,long,1.5),(s*1.02,long,2.24)][::s],'Arenisca')
    # The nave stands a little above its aisles.
    prism(f,[(-1.02,0.),(1.02,0.),(1.02,long),(-1.02,long)],1.5,2.74,'Arenisca')
    gabled(f,1.02,1.9,long+.04,2.74,3.2)
    f.face([(1.02,long,2.7),(0.,long,3.18),(-1.02,long,2.7)][::-1],'Arenisca')
    for s in (-1,1):
        g = f.child(s*1.02,0.,0.,90.*s)
        for d in (2.6,3.7,4.8):
            celosia(g,s*d,2.34,.2,.32,.03)
    # South side: buttresses between small lattice windows, hanging arches below the eaves.
    g = f.child(wide,0.,0.,90.)
    for d in (.16,1.3,2.84,4.38,arm0-.02,arm1+.02,long-.14):
        g.box(d,-.07,.72,.24,.15,1.24,'Arenisca')
        g.shape([(d+u*.12,v,z) for u,v,z in ((-1,-.145,1.34),(1,-.145,1.34),(1,0.,1.46),(-1,0.,1.46),(-1,0.,1.34),(1,0.,1.34))],[(0,1,2,3),(0,3,4),(1,5,2)],'Arenisca lisa')
    for a,b in ((.3,1.16),(1.44,2.7),(2.98,4.24),(4.52,5.76),(arm1+.16,long-.28)):
        lombard(g,(a,1.42),(b,1.42),.15)
    door = g.child(.73,0.,.12)
    arch(door,.6,.66,.3,.055,'Arenisca lisa','Puerta',n=9)
    for x in (-.14,.14):
        for z in (.2,.54):
            panel(door,x,-.018,z,.2,.26,'Madera')
    for d in (2.07,3.61,5.14,9.0):
        celosia(g,d,.5,.314,.674)
    g.box(long*.5,-.05,1.47,long+.1,.12,.07,'Arenisca lisa')
    g.box(long*.5,-.03,.2,long,.07,.2,'Arenisca lisa')
    # The transept rises across the naves.
    prism(f,[(-wide-.1,arm0),(wide+.1,arm0),(wide+.1,arm1),(-wide-.1,arm1)],.1,3.06,'Arenisca')
    t = f.child(0.,(arm0+arm1)*.5,0.,90.)
    w = (arm1-arm0)*.5
    gabled(t,w,-wide-.16,wide+.16,3.06,3.66)
    for s in (-1,1):
        h = f.child(s*(wide+.1),(arm0+arm1)*.5,0.,90.*s)
        h.face([(-w,0.,3.06),(w,0.,3.06),(0.,0.,3.62)],'Arenisca')
        if s < 0:
            continue
        for x in (-.44,0.,.44):
            celosia(h,x,1.58,.314,.954+.164*(x == 0.),.05)
        for x in (-.62,.62):
            celosia(h,x,.52,.27,.56)
        for x in (-w+.13,w-.13):
            h.box(x,-.05,1.5,.26,.11,2.8,'Arenisca')
        lombard(h,(-w,3.),(0.,3.52),.16)
        lombard(h,(0.,3.52),(w,3.),.16)
        arch(h.child(0.,0.,2.96),.2,.0,.1,.03,'Arenisca lisa','Vidriera',n=8)
        h.box(0.,-.03,1.44,2.*w,.08,.07,'Arenisca lisa')
    back = f.child(0.,arm1,0.,180.)
    for s in (-1,1):
        for x in (1.6,2.6):
            celosia(back,s*x,2.36,.24,.46)
        lombard(back,(s*1.1,3.),(s*(wide+.05),3.),.17)
    # A round choir inside a lower ambulatory looks out to sea.
    # Continue the two nave steps around the apse. The base of this
    # semicircle used to stop a step above the paving of the atrium.
    for radius,top in ((2.207,.061),(2.073,.123)):
        walk = [(radius*cos(pi*i/14),long+radius*sin(pi*i/14)) for i in range(15)]
        prism(f,walk,-.041,top,'Piedra')
    for radius,z0,eave,peak in ((1.14,1.5,2.6,3.1),(1.95,.1,1.62,2.24)):
        n = 14
        ring = [(radius*cos(pi*i/n),radius*sin(pi*i/n)+long) for i in range(n+1)]
        inner = 0. if radius < 1.5 else 1.1
        for i,(p,q) in enumerate(zip(ring,ring[1:])):
            f.face([(*p,z0),(*q,z0),(*q,eave),(*p,eave)],'Arenisca')
            c0, c1 = [(inner*cos(pi*(i+k)/n),inner*sin(pi*(i+k)/n)+long,peak) for k in (0,1)]
            o0, o1 = [((radius+.1)*cos(pi*(i+k)/n),(radius+.1)*sin(pi*(i+k)/n)+long,eave-.04) for k in (0,1)]
            if inner:
                tiles(f,o0,o1,c1,c0)
            else:
                f.face([o0,o1,(0.,long,peak)],'Teja' if i%2 else 'Teja clara')
            a = degrees(pi*(i+.5)/n)
            h = f.child((radius*cos(pi*.5/n))*cos(pi*(i+.5)/n),(radius*cos(pi*.5/n))*sin(pi*(i+.5)/n)+long,0.,a+90.)
            step = 2.*radius*sin(pi*.5/n)
            h.box(0.,-.04,eave-.03,step+.03,.1,.07,'Arenisca lisa')
            lombard(h,(-step*.5,eave-.08),(step*.5,eave-.08),.14)
            if radius > 1.5 and i%3 == 1:
                celosia(h,0.,.514,.284,.701)
            elif radius > 1.5 and i%3 == 2 or i in (0,n-1):
                h.box(.16 if i else 0.,-.06,.793,.16,.12,1.37,'Arenisca')
            elif radius < 1.5 and i%3 == 1:
                celosia(h,0.,2.02,.14,.36,.025)
    # The porch and its arcades look west on the Campo Valdés, away from the beach.
    f.prism([(-1.,.1),(1.,.1),(1.,2.94),(0.,3.3),(-1.,2.94)],-.34,2.3,'Arenisca')
    for s in (-1,1):
        eave = [(s*1.1,-.42,2.92),(s*1.1,1.96,2.92),(0.,1.96,3.34),(0.,-.42,3.34)]
        tiles(f,*(eave if s > 0 else [eave[i] for i in (1,0,3,2)]))
        for x in (1.36,2.02,2.68):
            arch(f.child(s*x,0.,.1),.52,.7,.26,.05,'Arenisca lisa','Sombra',n=7)
        celosia(f,s*1.72,1.36,.24,.36)
    arch(f.child(0.,-.34,.1),1.06,1.8,.53,.07,'Arenisca lisa','Sombra',n=10)
    tower(f.child(0.,.98))


def floodlights():
    f = iglesia
    for k,d in enumerate((1.7,4.3,7.2)):
        f.light('San Pedro %d'%k,(wide+1.02,d,.32),26.,.3,'ffc98d',(wide,d+.3,2.))
    f.light('San Pedro • ábside',(1.7,long+2.7,.32),24.,.3,'ffc98d',(.6,long+1.1,1.6))
    f.light('San Pedro • torre',(1.5,2.4,3.1),30.,.25,'ffcf98',(.5,1.1,6.2))
    f.light('San Pedro • campanario',(-1.4,2.6,3.2),24.,.25,'ffcf98',(0.,1.1,6.6))
    f.light('San Pedro • campana',(1.97,.62,5.91),9.,.21,'ffcd84',(.72,.9,6.4))
    f.light('San Pedro • aguja',(.72,2.43,6.65),7.,.25,'ffd79f',(.21,1.46,7.34))
    f.light('San Pedro • crucero',(wide+1.05,6.,.34),16.,.3,'ffc98d',(wide,7.1,2.8))


# --- Cerro de Santa Catalina -----------------------------------------------------------------

cerro_at = 7.4, 17.2
pie = [(15.4,17.),(14.6,21.8),(11.4,25.8),(6.8,27.),(2.8,24.6),(1.2,19.9),(2.6,15.6),(5.2,12.),(7.7,9.),(11.2,8.9),(14.4,12.2)]
cima = [(13.1,17.2),(12.4,20.8),(10.,23.6),(6.8,24.4),(4.2,22.2),(3.2,19.3),(4.1,16.3),(6.2,13.9),(8.2,12.1),(10.6,11.8),(12.5,13.8)]


def outline(loop):
    """Radius of a closed outline round the headland by bearing."""
    ring = curve(loop+loop[:3],.2)
    polar = sorted((atan2(d-cerro_at[1],x-cerro_at[0]),hypot(x-cerro_at[0],d-cerro_at[1])) for x,d,_ in ring)
    a, r = np.array(polar).T
    return lambda t: float(np.interp(t,a,r,period=2*pi))


foot_r, edge_r = outline(pie), outline(cima)


def headland_z(x, d):
    """Height of the headland, and how far down its cliffs a point lies: 0 on the grass, 1 at the foot."""
    a, r = atan2(d-cerro_at[1],x-cerro_at[0]), hypot(x-cerro_at[0],d-cerro_at[1])
    edge = edge_r(a)
    foot = foot_r(a)*(1.+.03*sin(9.*a)+.025*sin(17.*a+1.))
    seaward = ease((cos(a-.55)+.52)/.35)
    crest = 2.3+.14*sin(2.*a+.6)
    if r < edge:
        # Old batteries: long low banks across the grass.
        u, v = .82*(x-6.2)+.57*(d-18.6), .82*(d-18.6)-.57*(x-6.2)
        bank = sum(.16*exp(-((v-c)/.16)**2)*ease((1.7-abs(u))/.4) for c in (-.95,.1,1.1))
        return crest+.3*ease(1.6-1.6*r/edge)+bank, 0.
    t = (r-edge)/(foot-edge)
    low = seaward*(sea-.35)+(1.-seaward)*(suelo(x,d)-.35)
    drop = t**(.8+.5*(1.-seaward))
    ledge = seaward*.13*sin(11.*t+2.*sin(3.*a))*sin(pi*min(1.,t))
    return crest+(low-crest)*min(1.6,drop)+ledge, t*(.35+.65*seaward)


def headland(rng):
    """Grass on top, gorse and bramble on the slopes, bare strata and boulders above the surf."""
    tree = surface('Cerro','93a856',.9,texture=('6b8541',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    where = add('ShaderNodeNewGeometry').outputs['Position']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Matorral',(4.2,4.2,4.2),'39492a','75803f'),('Peña',(1.2,1.2,7.5),'5d5141','bda584')):
        share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(where,size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
        for e,(at,tone) in zip(shade.color_ramp.elements,((.34,low),(.66,high))):
            e.position, e.color = at, color(tone)
        link(noise.outputs['Fac'],shade.inputs[0])
        link(share.outputs['Fac'],mix.inputs[0])
        link(out,mix.inputs[1])
        link(shade.outputs[0],mix.inputs[2])
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    haze(['Cerro'],11.,58.,.42)
    fields = {'Matorral':[],'Peña':[]}
    ni, nj = 180, 64
    def vertex(i, j):
        a = 2*pi*i/ni
        r = foot_r(a)*1.08*(j/nj)**.72
        x, d = cerro_at[0]+r*cos(a), cerro_at[1]+r*sin(a)
        z, t = headland_z(x,d)
        wild = .1*sin(7.*a+2.*t)+.08*sin(19.*a)+.05*sin(43.*a+3.*t)
        steep = ease((cos(a-.45)+.75)/.4)
        fields['Matorral'].append(ease((t-.1-wild)/.16))
        fields['Peña'].append(steep*ease((t-.5-1.3*wild)/.2))
        return xyz(x,d,z)
    ob = grid_mesh('Castle hill',ni,nj,vertex,'Cerro')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)
    # Gorse in clumps along the edge and down the slopes.
    f = Frame('Crown clusters • tojos')
    for k in range(210):
        a, t = rng.uniform(-2.3,2.), rng.uniform(-.04,.62)
        r = edge_r(a)+t*(foot_r(a)-edge_r(a))
        x, d = cerro_at[0]+r*cos(a), cerro_at[1]+r*sin(a)
        s = rng.uniform(.13,.27)
        first = len(f.parts.faces)
        g = f.child(x,d,headland_z(x,d)[0]+.3*s)
        g.spray(0.,0.,0.,1.3*s,1.3*s,.8*s,'Tojo %d'%rng.randint(1,4),rng,n=5)
        g.finish_crown(first)
    # Boulders at the foot of the cliffs and below the church.
    f = Frame('Pedrero')
    def boulder(x, d, s, z=0.):
        f.child(x,d,sea+z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.6,.9),s*rng.uniform(.5,.85),rng.choice(('Roca','Roca','Roca clara')),rng,n=6)
    for k in range(300):
        a = rng.uniform(-1.25,1.9)
        r = foot_r(a)*(1.+.03*sin(9.*a)+.025*sin(17.*a+1.))+rng.gauss(.05,.4)
        boulder(cerro_at[0]+r*cos(a),cerro_at[1]+r*sin(a),rng.uniform(.12,.42)*(1. if k%6 else 1.6),.08*rng.random())
    for k in range(120):
        t = rng.random()
        x, d = 6.9+2.*t+rng.gauss(0.,.24), -3.+3.6*t**1.5+rng.gauss(0.,.3)
        boulder(x+.25,d-.25,rng.uniform(.1,.34))


def loop_path(f, points, w, mat='Senda'):
    line = curve(points,.28)
    for p,q in zip(line,line[1:]):
        quad = [beside(p,-w*.5),beside(p,w*.5),beside(q,w*.5),beside(q,-w*.5)]
        f.face([(x,d,headland_z(x,d)[0]+.035) for x,d in quad],mat)
    return line


def elogio(f):
    """Chillida's open ring of concrete on two unequal piers. x looks east and d north."""
    s = .3
    a, b, t = 5.3*s, 6.8*s, .7*s
    arc = [(60.+40.*(1.-cos(pi*.5*i/12)),5.*sqrt(max(0.,1.-(1.-cos(pi*.5*i/12))**2))) for i in range(13)]
    rim = [(163.+i*(262.-163.)/22,8.) for i in range(23)]                                   # the long arm
    rim += [(262.,0.),(270.,0.),(278.,0.),(286.,0.),(286.,8.)]                              # the west pier
    rim += [(286.+i*(420.-286.)/30,8.) for i in range(1,31)]                                # round the back, over the sea
    rim += [(360.+p,z) for p,z in arc]+[(360.+p,0.) for p in (107.,114.,121.)]              # the east pier with its quarter arch
    rim += [(481.,7.4),(485.,7.4),(489.,7.4)]                                               # and its short arm
    points, faces = [], []
    for p,z in rim:
        c, e = sin(radians(p)), cos(radians(p))
        n = hypot(c/a,e/b)
        u, v = c/a/n, e/b/n
        low = z*s-(.25 if z < .1 else 0.)
        points += [(a*c+u*t,b*e+v*t,low),(a*c+u*t,b*e+v*t,10.*s),(a*c-u*t,b*e-v*t,10.*s),(a*c-u*t,b*e-v*t,low)]
    for i in range(len(rim)-1):
        k = 4*i
        step = abs(rim[i][0]-rim[i+1][0]) < .01
        for j in ((3,) if step else (0,1,2,3)):
            faces.append((k+j,k+4+j,k+4+(j+1)%4,k+(j+1)%4))
    faces += [(0,1,2,3),tuple(range(len(points)-1,len(points)-5,-1))]
    f.shape(points,faces,'Hormigón dorado')


elogio_at = 6.9, 18.3


def hilltop(rng):
    """Paths round the old batteries, visitors for scale and the lights on the sculpture."""
    f = Frame('Sendas del Cerro')
    loop_path(f,[(4.2,16.2),(6.,14.8),(8.2,13.6),(10.6,13.6),(12.,15.4),(11.8,18.8),(10.6,21.6),(8.2,23.),(5.8,22.),(4.8,20.),(4.6,17.8),(5.4,15.6)],.32)
    loop_path(f,[(8.2,13.8),(7.9,15.4),(7.1,16.6)],.28)
    folk = Frame('Paseantes del Cerro')
    for k in range(34):
        a, r = rng.uniform(0.,2*pi), rng.uniform(.2,.9)
        x, d = (cerro_at[0]+r*edge_r(a)*cos(a),cerro_at[1]+r*edge_r(a)*sin(a)) if k%2 else (elogio_at[0]+rng.gauss(0.,1.3),elogio_at[1]-2.+rng.gauss(0.,.8))
        person(folk.child(x,d,headland_z(x,d)[0],360.*rng.random()),rng,.33)
    x, d = elogio_at
    f.child(x,d,headland_z(x,d)[0]).light('Elogio • dentro',(-.2,-.3,.34),30.,.3,'ffd9a6',(.3,.6,2.6))
    f.child(x,d,headland_z(x,d)[0]).light('Elogio • frente',(-.5,-4.2,.5),50.,.3,'ffd9a6',(.1,-.4,2.4))


# --- Cimavilla -------------------------------------------------------------------------------

def window(f, x, z, w, h, rng, near=True):
    panel(f,x,-.011,z+h*.5,w+.07,h+.07,'Piedra' if near else 'Cal')
    glass = vidrio(rng)
    if near:
        for s in (-1,1):
            panel(f,x+s*w*.25,-.016,z+h*.5,w*.42,h*.9,glass)
    else:
        panel(f,x,-.016,z+h*.5,w*.86,h*.9,glass)


def gallery(f, x, z, w, h, rng, tone='Blanco'):
    """A glazed wooden gallery, as everywhere along this coast."""
    f.box(x,-.09,z+h*.5,w,.18,h,tone)
    n = max(3,round(w/.13))
    for i in range(n):
        panel(f,x+w*((i+.5)/n-.5),-.184,z+h*.6,w/n*.74,h*.56,vidrio(rng,True))
    for s in (-1,1):
        panel(f.child(x+s*w*.5,-.09,0.,90.*s),0.,-.004,z+h*.6,.12,h*.56,vidrios[1])


def balcony(f, x, z, w, mat='Hierro'):
    f.box(x,-.08,z-.02,w,.17,.035,'Piedra')
    f.box(x,-.155,z+.16,w,.014,.014,mat)
    n = max(4,round(w/.075))
    for i in range(n+1):
        panel(f,x+w*(i/n-.5),-.155,z+.08,.01,.16,mat)


def front(f, a, b, foot, eave, rng, storey, near):
    """Doors, windows, balconies and galleries on a wall that the camera sees."""
    look = facing(a,b)
    if look < .16:
        return
    g, w = wall(f,a,b)
    if w < .42:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    floors = max(1,round((eave-foot)/storey))
    step, bays = (eave-foot-.05)/floors, max(1,int(w/(.36 if look > .35 else .5)))
    def open_at(u, z):
        x, d = ox+ux*u+ud*.13, od+ud*u-ux*.13
        return height(x,d) < z and seen(x,d,z+.2)
    glazed = {j for j in range(1,floors) if rng.random() < .16} if near and w > .7 else set()
    for j in range(floors):
        z = foot+step*j
        if j in glazed and open_at(0.,z+.1):
            gallery(g,0.,z+.05,w*.92,step*.84,rng)
            continue
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not open_at(u,z+.2) or rng.random() < .06:
                continue
            if not j:
                panel(g,u,-.012,z+.19,.22,.38,rng.choice(('Puerta','Puerta verde','Azul',vidrios[3],vidrios[4],vidrios[5])))
            elif near and rng.random() < .3:
                window(g,u,z+.05,.15,.33,rng)
                balcony(g,u,z+.04,.28)
            else:
                window(g,u,z+.13,.15,.24,rng,near)
    g.box(0.,-.02,eave-.02,w,.05,.045,'Piedra')


def house(f, lot, foot, eave, rng, tone, storey, near=True, pitch=.4):
    """One house: plaster or stone below a low tiled roof."""
    x, d = middle(lot)
    lines = sides(lot)
    span = [hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(lot,lot[1:]+lot[:1])]
    main = max(range(len(lot)),key=span.__getitem__)
    gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < .5 else set()
    rising = [i for i in range(len(lot)) if i not in gables]
    if len(rising) < 2:
        gables, rising = set(), list(range(len(lot)))
    for i,(a,b) in enumerate(zip(lot,lot[1:]+lot[:1])):
        crest = [(p,q,eave+pitch*h) for p,q,h in gable(lines,rising,a,b)] if i in gables else []
        f.face([(*a,foot-.4),(*b,foot-.4),(*b,eave),*reversed(crest),(*a,eave)],tone)
    roof(f,lot,eave,pitch,gables,rng.choice(('Teja','Teja','Teja vieja','Teja parda')),over=.06,step=.12 if near else .17)
    for a,b in zip(lot,lot[1:]+lot[:1]):
        front(f,a,b,foot,eave,rng,storey,near)
    ridge = eave+pitch*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    if rng.random() < .7:
        f.box(x+rng.uniform(-.15,.15),d+rng.uniform(-.15,.15),ridge+.06,.14,.12,.34,rng.choice(('Cal','Ladrillo','Piedra')))


tones = ('Cal','Cal','Crema','Crema','Ocre','Rosa','Celeste','Verdoso','Terracota','Mampostería','Almagre','Gris')
manzanas = {
    'Subida': [(-4.4,.6,.2,2.7),(1.2,4.9,.2,2.6),(5.5,8.9,.1,2.3)],
    'Corrada': [(-4.8,-.4,3.3,5.8),(.2,4.6,3.2,5.6)],
    'Tránsito': [(-5.2,-1.,6.4,8.9),(-.4,1.9,6.2,8.8)],
    'Artillería': [(-5.4,-1.6,9.5,12.)],
}


def cimavilla(rng):
    """The old fishermen's quarter on its slope between the church and the headland."""
    homes = []
    for name,blocks in manzanas.items():
        for a0,a1,b0,b1 in blocks:
            loop = [barrio(*p) for p in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
            for lot in plots(loop,rng,1.55):
                lot = tidy(inset(lot,.008),.2)
                if not lot or area(lot) < .5 or slim(lot):
                    continue
                x, d = middle(lot)
                foot = min(suelo(*p) for p in lot)
                eave = suelo(x,d)+.5*rng.choice((3,3,4,4,5) if name == 'Subida' else (3,3,4,4))*far(d)**.5+rng.uniform(.02,.14)
                homes.append((name,lot,foot,eave,rng.choice(tones)))
                mark(lot,eave+.15)
    for name,lot,foot,eave,tone in homes:
        x, d = middle(lot)
        house(Frame('Cimavilla • '+name),lot,foot,eave,Random(round(97*x+13*d)),tone,.5)


def lookout(rng):
    """The long white school at the top of the quarter, the bend above the club, and the lanterns of the lanes."""
    x, d = barrio(6.9,3.6)
    z = suelo(x,d)
    f = Frame('Cimavilla • Colegio',x,d,z,-26.)
    f.box(0.,.42,.7,3.3,.84,1.9,'Cal')
    f.box(0.,.42,1.67,3.4,.94,.06,'Blanco')
    f.box(-.9,.42,1.84,.7,.5,.3,'Cal')
    for j in range(3):
        for i in range(12):
            panel(f,3.1*((i+.5)/12-.5),-.012,.36+.5*j,.2,.24,vidrio(rng))
        f.box(0.,-.012,.17+.5*j,3.3,.03,.04,'Piedra')
    mark([world(f,*q) for q in ((-1.65,0.),(1.65,0.),(1.65,.84),(-1.65,.84))],z+1.7)
    g = Frame('Mirador del Club')
    rim = curve([(8.85,4.7),(9.1,6.4),(8.9,8.),(8.2,9.2)],.3)
    for p,q in zip(rim,rim[1:]):
        h, w = wall(g,q[:2],p[:2])
        z = .5*(suelo(*p[:2])+suelo(*q[:2]))
        h.box(0.,0.,(z+sea)*.5+.1,w+.05,.2,z-sea+.36,'Mampostería')
        h.box(0.,0.,z+.3,w+.07,.26,.05,'Piedra')
    ribbon(g,curve([barrio(8.6,-.6),(7.2,5.9),(8.1,6.6),(8.2,7.9),(7.4,8.9)],.3),-.55,.55,-.02,'Asfalto')
    for x,d in ((8.55,5.2),(7.2,7.3),(6.4,7.),(8.55,8.2)):
        tree(Frame('Jardines • troncos',x,d,suelo(x,d)),'Crown clusters • tamarindos','Tamarisco',1.1,.5,rng,5,.7)
    for a,b in ((-3.4,-1.2),(.8,-.05),(3.,-1.25),(7.,-.05),(-.2,2.95),(4.95,2.7),(-4.9,6.1),(.1,5.9)):
        x, d = barrio(a,b)
        lamppost(Frame('Faroles de Cimavilla',x,d,suelo(x,d)),1.,watts=9.)
    folk = Frame('Paseantes de Cimavilla')
    for _ in range(26):
        x, d = barrio(rng.uniform(-4.,9.),rng.uniform(-1.3,-.2))
        person(folk.child(x,d,suelo(x,d)+.01,rng.uniform(0.,360.)),rng,.42)


def club(rng):
    """The Real Club Astur de Regatas on the rocks beside the church, with its sea-water pool."""
    f = Frame('Real Club Astur de Regatas',9.4,4.2,0.,-22.)
    prism(f,[(-.7,-1.9),(3.1,-1.9),(3.5,1.2),(-.7,1.6)],sea-.4,-.82,'Blanco','Losa')
    f.box(1.35,-.5,-.79,3.1,1.7,.06,'Piscina roja')
    f.box(1.35,-.5,-.77,2.6,1.2,.08,'Piscina')
    for i in range(12):
        x = -.4+3.5*i/11
        f.tube((x,-1.84,-.8),(x,-1.84,-.56),.014,'Blanco',n=4)
    f.tube((-.4,-1.84,-.57),(3.1,-1.84,-.57),.014,'Blanco',n=4)
    prism(f,[(-.7,1.5),(3.9,1.1),(4.2,3.6),(-.7,3.8)],sea-.4,-.3,'Mampostería','Losa')
    # A white arcade below the house with the round tower.
    for i in range(9):
        arch(f.child(-.3+.46*i,1.49-.04*i,-.8),.3,.22,.15,.03,'Blanco','Sombra',n=5)
    h = f.child(1.7,3.2,-.3,-4.)
    loop = [(-1.3,-.7),(1.3,-.7),(1.3,.7),(-1.3,.7)]
    prism(h,loop,0.,1.05,'Cal')
    roof(h,loop,1.05,.42,over=.12)
    for i in range(6):
        window(h.child(0.,-.7),-1.05+.42*i,.58,.2,.3,rng)
        arch(h.child(-1.05+.42*i,-.7,.02),.26,.24,.13,.025,'Blanco',vidrios[3],n=5)
    tower = h.child(-1.5,-.5)
    lathe(tower,[(0.,.5),(1.62,.5),(1.62,.56),(1.7,.56)],'Cal',14,lid=False)
    lathe(tower,[(1.68,.6),(2.12,.04)],'Teja',14)
    for i in range(14):
        panel(tower.child(0.,0.,0.,360.*i/14).child(0.,-.49),0.,-.004,1.3,.12,.3,vidrios[(3,4,1)[i%3]])
    mark([world(h,*p) for p in loop],1.)
    folk = Frame('Bañistas')
    for x,d in ((-.4,.5),(.3,.62),(1.1,.7),(1.9,.6),(2.6,.62),(-.45,-.3),(3.12,-.4),(3.15,.3),(.1,1.),(2.2,1.02)):
        g = f.child(x,d,-.82,rng.uniform(-40.,40.))
        bather(folk.child(*world(f,x,d),-.8,rng.uniform(-60.,60.)),rng,rng.choice(('lie','sit','stand')),.42)
        if rng.random() < .5:
            parasol(g,.34,rng.choice(('Azul','Rojo','Amarillo')),h=.55)
    f.light('Real Club Astur',(1.4,2.,.2),14.,.2,'ffc98d')


# --- The fronts of the Muro ------------------------------------------------------------------

def block(f, w, l, floors, kind, rng, s=.46, side=1):
    """Flats over the promenade. Front at -d; side +1 shows the right-hand party wall, -1 the left."""
    top = .62+s*floors
    tone, trim = {'terrazas':('Cal','Estuco'),'miradores':('Crema','Estuco'),'ladrillo':('Ladrillo claro','Cal'),'rojo':('Ladrillo','Cal'),
                  'gris':('Gris','Estuco'),'antiguo':(rng.choice(('Ocre','Rosa','Crema','Celeste')),'Piedra')}[kind]
    f.box(0.,l*.5,top*.5-.1,w,l,top+.2,tone)
    # Cafés and shops under awnings.
    for i in range(max(2,round(w/.62))):
        n = max(2,round(w/.62))
        x = w*((i+.5)/n-.5)
        panel(f,x,-.012,.27,w/n*.86,.48,'Hierro')
        for q in (-1,1):
            panel(f,x+q*w/n*.2,-.016,.26,w/n*.36,.42,vidrios[rng.choice((0,3,3,4))])
        if rng.random() < .7:
            cloth = rng.choice(('Rojo','Azul','Verde','Toalla','Naranja','Blanco'))
            f.shape([(x-w/n*.44,0.,.55),(x+w/n*.44,0.,.55),(x+w/n*.44,-.3,.42),(x-w/n*.44,-.3,.42),(x+w/n*.44,-.3,.37),(x-w/n*.44,-.3,.37)],[(0,3,2,1),(3,5,4,2)],cloth)
    f.box(0.,-.03,.58,w+.02,.1,.05,trim)
    bays = max(2,round(w/.5))
    for j in range(floors):
        z = .62+s*j
        if kind in ('terrazas','gris') or (kind == 'ladrillo' and j%2):
            # Balconies right across the front.
            f.box(0.,-.12,z+.015,w*.96,.26,.045,trim)
            f.box(0.,-.235,z+.12,w*.96,.02,.17,'Barandilla de vidrio' if kind == 'gris' else trim)
            for i in range(bays):
                x = w*.94*((i+.5)/bays-.5)
                panel(f,x,-.012,z+.21,w/bays*.72,.36,vidrio(rng))
                if rng.random() < .24:
                    f.box(x,-.17,z+.36,w/bays*.86,.16,.03,rng.choice(('Naranja','Verde','Toalla','Azul claro','Blanco')))
            for i in range(0,bays+1,2):
                f.box(w*.96*(i/bays-.5),-.12,z+.23,.03,.24,s-.04,trim)
        elif kind == 'miradores':
            for i in range(bays):
                x = w*((i+.5)/bays-.5)
                if i%2 == 0:
                    f.box(x,-.11,z+.22,w/bays*.86,.22,s*.98,trim)
                    panel(f,x,-.224,z+.25,w/bays*.76,.27,vidrio(rng))
                    for q in (-1,1):
                        panel(f.child(x+q*w/bays*.43,-.11,0.,90.*q),0.,-.004,z+.25,.16,.27,vidrio(rng))
                else:
                    window(f,x,z+.09,.2,.29,rng)
        elif kind == 'antiguo':
            for i in range(bays):
                x = w*((i+.5)/bays-.5)
                if i == bays//2 and j and j < floors-1:
                    gallery(f,x,z+.03,w/bays*.9,s*.9,rng)
                else:
                    window(f,x,z+.07,.17,.32,rng)
                    balcony(f,x,z+.05,.32)
        else:
            for i in range(bays):
                window(f,w*((i+.5)/bays-.5),z+.1,.24,.26,rng)
            f.box(0.,-.012,z+.02,w,.03,.05,trim)
    # The side towards the viewer.
    g = f.child(side*w*.5,l*.5,0.,90.*side)
    for j in range(floors):
        for x in (-.28*l,.05*l,.33*l):
            if rng.random() < .78:
                panel(g,x,-.008,.62+s*j+.23,.16,.24,vidrio(rng))
        if kind in ('ladrillo','rojo','gris'):
            g.box(0.,-.006,.62+s*j+.01,l,.016,.045,trim)
    # Parapet, set-back attic, lift house, aerials.
    if kind == 'antiguo':
        loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
        f.box(0.,l*.5,top+.04,w+.12,l+.12,.08,trim)
        roof(f,loop,top+.08,.42,over=.05)
        return top
    for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w*.5+.03,l*.5,.06,l-.12),(w*.5-.03,l*.5,.06,l-.12)):
        f.box(x,d,top+.17,a,b,.18,trim)
    f.box(0.,l*.5,top+.09,w-.12,l-.12,.02,'Azotea')
    f.box(0.,l*.56,top+.3,w*.78,l*.56,.4,tone)
    f.box(0.,l*.54,top+.52,w*.86,l*.66,.04,trim)
    for i in range(bays):
        panel(f,w*.76*((i+.5)/bays-.5),l*.28-.008,top+.29,w/bays*.56,.26,vidrio(rng,True))
    f.box(rng.uniform(-.2,.2)*w,l*.62,top+.68,.4,.36,.32,trim)
    x = rng.uniform(-.3,.3)*w
    f.tube((x,l*.5,top+.5),(x,l*.5,top+1.15),.01,'Hierro',n=3)
    for k in range(3):
        f.tube((x-.13,l*.5,top+.9+.08*k),(x+.13,l*.5,top+.9+.08*k),.007,'Hierro',n=3)
    return top


built = []


def seafront():
    """The wall of flats that follows the bay, five to eight floors over the cafés."""
    line = curve(frentes,2.12)
    looks = ('antiguo','miradores','ladrillo','terrazas','rojo','miradores','gris','ladrillo','terrazas','miradores','rojo','terrazas','gris','ladrillo')
    for i,p in enumerate(line[:-1]):
        kind = looks[i%len(looks)]
        floors = (5,6,7,6,8,7,8,7,8,7,8,7,8,7)[i%14]
        w = 1.98 if i%4 != 3 else 1.7
        f = Frame('Muro • fachadas',*p[:2],0.,degrees(p[2])+180.)
        top = block(f,w,2.1,floors,kind,Random(31*i+7),side=-1)
        mark([world(f,*q) for q in ((-w*.5,0.),(w*.5,0.),(w*.5,2.1),(-w*.5,2.1))],top)
        built.append((*world(f,0.,1.05),w+.5,2.7,p[2]+pi))


# --- Boats -----------------------------------------------------------------------------------

def hull(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madera'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Carena',paint,paint,stripe,stripe,'Madera')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def dinghy(f, l, stripe, wind=1.):
    """A sailing dinghy from the Club de Regatas, heeling a little."""
    hull(f,l,.32*l,'Blanco',stripe,.8,True)
    f.tube((.1*l,0.,.08*l),(.06*l,.04*l*wind,1.3*l),.011*l,'Acero',.006*l,n=4)
    for start,end,foot,head,mat in ((.08,-.44,.2,1.26,'Blanco'),(.48,.12,.16,1.,'Blanco')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.07*l*t,wind*l*(.14*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)+.04*t),(foot+(head-foot)*t)*l)
                 for u in (0.,.33,.66,1.)] for t in (0.,.14,.36,.6,.82,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],stripe if j == 1 else mat)
    for x in (-.18,-.02):
        f.lump(x*l,-.1*l*wind,.24*l,.05*l,.06*l,.09*l,'Naranja',n=5,bands=2)
        f.lump(x*l,-.1*l*wind,.36*l,.035*l,.035*l,.04*l,'Piel',n=5,bands=2)


def moored(f, l, stripe):
    """A yacht in the marina: hull, cabin, mast and a furled sail."""
    f.shape([(-.5*l,-.13*l,0.),(.2*l,-.15*l,0.),(.52*l,0.,0.),(.2*l,.15*l,0.),(-.5*l,.13*l,0.),
             (-.5*l,-.14*l,.12*l),(.2*l,-.165*l,.13*l),(.56*l,0.,.16*l),(.2*l,.165*l,.13*l),(-.5*l,.14*l,.12*l)],
            [(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(5,6,7,8,9)],'Blanco')
    f.box(-.04*l,0.,.17*l,.36*l,.17*l,.08*l,'Blanco')
    f.box(-.04*l,0.,.17*l,.3*l,.176*l,.03*l,'Cristal')
    f.tube((.1*l,0.,.12*l),(.1*l,0.,1.35*l),.014*l,'Acero',n=3)
    f.tube((.08*l,0.,.32*l),(-.38*l,0.,.33*l),.03*l,stripe,n=4)


# --- People, traffic and street furniture ----------------------------------------------------

cloths = ('Blanco','Azul','Rojo','Amarillo','Azul claro','Verde','Rosa fuerte','Lila','Marino','Naranja','Turquesa')


def person(f, rng, h=.46):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Blanco',)+cloths)
    legs, skin = rng.choice(('Marino','Marino','Cal','Azul','Piel')), rng.choice(('Piel','Piel','Piel clara','Piel morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Pelo claro','Toalla')),.045*h,n=6)


def bather(f, rng, pose, h=.47):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.68,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    skin, suit = rng.choice(('Piel','Piel','Piel clara','Piel morena')), rng.choice(cloths)
    woman = rng.random() < .5
    hair = rng.choice(('Pelo','Pelo','Pelo claro'))
    if pose in ('lie','sit'):
        cloth, edge = rng.choice(cloths), rng.choice(('Blanco','Toalla','Amarillo'))
        f.box(0.,0.,.008,.27,.6,.016,cloth)
        for d in (-.2,.2):
            f.box(0.,d,.012,.284,.06,.016,edge)
    if pose == 'lie':
        f.lump(0.,.06,.045,.075,.13,.042,skin if not woman else suit,n=6,bands=3)
        f.lump(0.,-.06,.04,.07,.06,.038,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035,-.08,.035),(s*.05,-.26,.028),.026,skin,.018,n=4)
            f.tube((s*.07,.15,.04),(s*.11,.0,.025),.015,skin,n=3)
        f.lump(0.,.23,.05,.04,.045,.042,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06,.02),(0.,.1,.21),.055,skin if not woman else suit,.065,n=6)
        f.lump(0.,.05,.045,.075,.07,.045,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035,.03,.045),(s*.045,-.1,.12),.03,skin,.025,n=4)
            f.tube((s*.045,-.1,.12),(s*.045,-.2,.02),.025,skin,.018,n=4)
            f.tube((s*.065,.1,.19),(s*.06,-.05,.12),.017,skin,n=3)
        f.lump(0.,.1,.265,.036,.04,.044,skin,n=6,bands=2)
        f.tube((0.,.11,.27),(0.,.11,.315),.042,hair,.026,n=6)
        return
    low = .42*h if pose == 'wade' else 0.
    step = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-low)
    if pose != 'wade':
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.036*h,skin,.055*h,n=4)
    for s in (-1,1):
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*step,.46*h) if pose != 'wade' else (s*.3*h,-.08*h,.62*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.55*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,.55*h),(0.,0.,.8*h),.085*h,suit if woman and rng.random() < .5 else skin,.115*h,n=6)
    if woman:
        f.tube((0.,0.,.68*h),(0.,0.,.75*h),.108*h,suit,.118*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,hair,.045*h,n=6)


def surfer(f, rng, riding=False):
    """A wetsuit and a board, under the arm or on the wave."""
    board = rng.choice(('Blanco','Amarillo','Azul claro','Naranja','Turquesa'))
    z, x = (.05,0.) if riding else (.24,.12)
    points = [(-.4,0.,z),(-.3,.07,z),(0.,.1,z),(.28,.07,z),(.44,0.,z+.05*riding),(.28,-.07,z),(0.,-.1,z),(-.3,-.07,z)]
    if riding:
        f.shape(points+[(a,b,c-.03) for a,b,c in points],[tuple(range(8)),tuple(range(15,7,-1)),*[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]],board)
        for s in (-1,1):
            f.tube((s*.11,0.,.05),(s*.03,0.,.23),.02,'Marino',.026,n=4)
            f.tube((0.,s*.05,.36),(s*.1,s*.16,.33),.013,'Marino',n=3)
        f.tube((0.,0.,.22),(.03,0.,.4),.043,'Marino',.05,n=6)
        f.lump(.04,0.,.455,.03,.03,.038,'Piel',n=6,bands=2)
        f.lump(.035,0.,.48,.034,.034,.026,'Pelo claro',n=6,bands=2)
        return
    f.shape([(x,a,c+b) for a,b,c in points]+[(x+.03,a,c+b) for a,b,c in points],
            [tuple(range(8)),tuple(range(15,7,-1)),*[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]],board)
    bather(f,rng,'stand')


def cyclist(f, rng):
    r, tone = .1, rng.choice(('Rojo','Azul','Verde','Marino','Amarillo'))
    cloth, skin = rng.choice(cloths), rng.choice(('Piel','Piel clara','Piel morena'))
    for x in (-.15,.15):
        f.line([(x+r*cos(2*pi*i/9),0.,r+r*sin(2*pi*i/9)) for i in range(10)],.009,'Goma',n=3)
    f.line([(-.15,0.,r),(-.03,0.,r),(.1,0.,.27),(-.06,0.,.27),(-.03,0.,r)],.009,tone,n=3)
    f.line([(.15,0.,r),(.1,0.,.3),(.14,0.,.33)],.009,tone,n=3)
    for s in (-1,1):
        f.line([(-.06,s*.02,.3),(.05,s*.025,.22),(-.02+.03*s,s*.025,.08)],.02,'Marino',n=4)
        f.tube((.03,s*.045,.47),(.13,s*.045,.34),.014,skin,n=3)
    f.tube((-.06,0.,.28),(.03,0.,.5),.046,cloth,.054,n=6)
    f.lump(.06,0.,.56,.033,.03,.04,skin,n=6,bands=2)
    f.tube((.05,0.,.575),(.05,0.,.62),.037,rng.choice(('Blanco','Rojo','Pelo')),.02,n=6)


def parasol(f, r, cloth, other='Blanco', h=.62):
    f.tube((0.,0.,-.05),(.04,0.,h+.12),.011,'Blanco',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a)+.03,r*sin(a),h-.04*cos(a)),(r*cos(b)+.03,r*sin(b),h-.04*cos(b)),(.04,0.,h+.13)],cloth if i%2 else other)


def farola(f, h=1.5, light=True, watts=7.):
    """The white lamps of the promenade, two arms on one mast."""
    lathe(f,[(0.,.055),(.12,.05),(.16,.03),(h*.96,.018)],'Blanco',6)
    for s in (-1,1):
        f.line([(0.,0.,h*.9),(0.,s*.14,h*.98),(0.,s*.3,h*.97)],.012,'Blanco',n=4)
        f.lump(0.,s*.33,h*.945,.07,.07,.05,'Farol',n=7)
    if light:
        f.light('Farola del Muro',(0.,0.,h*.9),watts,.14,'ffca8a')


def flagpole(f, tone, h=1.9, w=.62, edge=None):
    f.tube((0.,0.,0.),(0.,0.,h),.014,'Blanco',.009,n=5)
    f.lump(0.,0.,h+.01,.02,.02,.02,'Amarillo',n=5,bands=2)
    n = 6
    for i in range(n):
        u, v = w*i/n, w*(i+1)/n
        def at(q, z):
            return q,.05*sin(7.*q)*(q/w+.2),h-.02-z-.1*q*q
        for a,b,mat in (((0.,.07,edge),(.07,.25,tone),(.25,.32,edge)) if edge else ((0.,.107,tone[0]),(.107,.214,tone[1]),(.214,.32,tone[2]))):
            f.face([at(u,b),at(v,b),at(v,a),at(u,a)],edge if edge and i in (0,n-1) else mat)


paints = ('Blanco','Blanco','Zinc','Zinc','Rojo','Azul','Marino','Gris','Amarillo','Celeste')


def car(f, l, paint, van=False):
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
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lámpara')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Señal roja')


def bus(f, l):
    f.box(0.,0.,.19*l,l,.24*l,.24*l,'Azul')
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,vidrios[4])
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,'Blanco')
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'Blanco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Goma',n=8)


# --- Planting --------------------------------------------------------------------------------

def palm(f, h, rng, near=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Casca',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Casca',r*.85,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 22 if near else 13
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 7 if near else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if near else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if near and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def tree(f, name, family, h, r, rng, count=7, flat=.62):
    """A broadleaf crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Casca',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


# --- El Muro ---------------------------------------------------------------------------------

bend = min(i for i,p in enumerate(paseo) if p[1] < -1.6)                 # from here the promenade runs along the beach
escalerona_at = min(range(len(paseo)),key=lambda i: abs(paseo[i][1]+38.6))
stairs_at = [min(range(len(paseo)),key=lambda i: abs(paseo[i][1]-d)) for d in (-6.4,-20.,-54.)]


def at_wall(name, i, r=0., z=0.):
    """A frame on the sea wall: x along it, the beach towards -d."""
    p = paseo[i]
    return Frame(name,*beside(p,r),z,degrees(p[2])+180.)


def open_wall(i):
    """Where stairs interrupt the railing."""
    return any(abs(i-k) < 2 for k in stairs_at) or abs(i-escalerona_at) < 10


def railing():
    """The white railing of San Lorenzo: stout cast posts and two rails."""
    f = Frame('Barandilla del Muro')
    last = None
    for i in range(3,len(paseo),2):
        p = paseo[i]
        if open_wall(i) or not in_view(*p[:2]):
            last = None
            continue
        x, d = beside(p,.09)
        g = f.child(x,d,.02,degrees(p[2]))
        g.box(0.,0.,.16,.07,.07,.32,'Blanco')
        g.box(0.,0.,.02,.1,.1,.05,'Blanco')
        g.box(0.,0.,.335,.095,.095,.035,'Blanco')
        if last:
            for z in (.18,.295):
                f.tube((*last,z+.02),(x,d,z+.02),.017,'Blanco',n=5)
        last = x, d
    # A stone balustrade on the terrace round the church.
    f = Frame('Pretil de San Pedro')
    for i in range(0,corner,2):
        g, w = wall(f,beside(muro[i+2],.1),beside(muro[i],.1))
        g.box(0.,0.,.05,w,.16,.1,'Piedra')
        g.box(0.,0.,.32,w,.17,.06,'Piedra')
        for k in range(4):
            g.tube((w*((k+.5)/4-.5),0.,.1),(w*((k+.5)/4-.5),0.,.3),.032,'Piedra',.02,n=5)
        if i%8 == 0:
            g.box(-w*.5,0.,.2,.2,.21,.4,'Piedra')
            g.lump(-w*.5,0.,.46,.08,.08,.08,'Piedra',n=7,bands=4)
        if i%16 == 8:
            # Shielded light beneath the cap, spilling onto the sea wall.
            x,d = beside(muro[i+2],-.076)
            a,b = beside(muro[i+2],-.485)
            f.box(x,d,.26,.086,.086,.074,'Farol')
            f.light('Paseo al atardecer',(a,b,.134),4.8,.326,'ffc17d',(x,d,-1.17))


def flight(f, x0, x1, d0, d1, z0, z1, mat='Hormigón'):
    """Steps down from z0 to z1 between two edges. They run along x when x1 is given, otherwise towards -d."""
    n = max(4,round((z0-z1)/.075))
    for i in range(n):
        z = z0-(z0-z1)*(i+1)/(n+1)
        if x1 is not None:
            a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
            f.box((a+b)*.5,(d0+d1)*.5,(z+z1)*.5-.2,abs(b-a),abs(d1-d0),z-z1+.4,mat)
        else:
            a, b = d0+(d1-d0)*i/n, d0+(d1-d0)*(i+1)/n
            f.box(0.,(a+b)*.5,(z+z1)*.5-.2,2.*x0,abs(b-a),z-z1+.4,mat)


def escalerona():
    """The rationalist stairs of 1933: two flights to a landing, a wide one to the sand and the pillar with the flag."""
    f = at_wall('La Escalerona',escalerona_at)
    foot = -.92
    f.box(0.,-.62,-.75,1.9,1.2,.72,'Hormigón')                         # landing
    f.box(0.,-.62,-.385,1.94,1.24,.03,'Blanco')
    for s in (-1,1):
        flight(f,s*2.35,s*.95,-.04,-.66,.02,-.39,'Hormigón')
        f.prism([(s*2.45,-.9),(s*2.45,.3),(s*2.3,.3),(s*.95,-.12),(s*.95,-.9)][::-s],-.76,.1,'Blanco')
        f.box(s*2.4,-.4,-.35,.1,.8,1.3,'Blanco')
        f.box(s*.98,-1.,-.55,.1,.5,.86,'Blanco')
        f.lump(s*.98,-1.24,-.02,.1,.1,.1,'Farol',n=8,bands=4)
    flight(f,.92,None,-1.22,-2.3,-.39,foot,'Hormigón')
    for s in (-1,1):
        f.shape([(s*.92,-1.22,-1.1),(s*.92,-2.35,-1.1),(s*.92,-2.35,-.74),(s*.92,-1.22,-.2),(s*1.03,-1.22,-1.1),(s*1.03,-2.35,-1.1),(s*1.03,-2.35,-.74),(s*1.03,-1.22,-.2)],
                [(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,5,6,2)],'Blanco')
    # The pillar carries a clock, and the city flag flies from its mast.
    f.box(0.,.06,1.3,.62,.3,2.7,'Hormigón')
    f.box(-.4,.06,.72,.2,.24,1.5,'Hormigón')
    for k in range(5):
        f.box(0.,.06,1.62+.2*k,.68,.36,.05,'Blanco')
    f.child(0.,-.1,.98).tube((0.,.03,0.),(0.,-.02,0.),.2,'Blanco',n=16)
    f.child(0.,-.1,.98).box(0.,-.03,.06,.02,.012,.13,'Hierro')
    f.child(0.,-.1,.98).box(.04,-.03,0.,.1,.012,.02,'Hierro')
    flagpole(f.child(.1,.06,2.6),'Blanco',2.3,1.05,'Rojo')
    f.light('La Escalerona',(0.,-.9,.1),16.,.2,'ffd09a',(0.,.1,2.2))


def beach_stairs():
    for i in stairs_at:
        f = at_wall('Escaleras a la playa',i)
        flight(f,-.3,1.55,-.02,-.56,.0,-.95,'Hormigón')
        f.shape([(-.45,-.6,-1.2),(1.7,-.6,-1.2),(1.7,-.6,-.68),(-.25,-.6,.26),(-.45,-.6,.26),
                 (-.45,-.5,-1.2),(1.7,-.5,-1.2),(1.7,-.5,-.68),(-.25,-.5,.26),(-.45,-.5,.26)],
                [(0,1,2,3,4),(9,8,7,6,5),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],'Muralla')


# The street climbs behind the church to the old quarter.
subida = curve([beside(paseo[bend],3.),(-8.9,3.6),(-7.4,6.7),(-5.9,9.3),barrio(-2.4,-.72),barrio(1.5,-.72),barrio(5.5,-.72),barrio(9.4,-.5)],.3)


def promenade(rng):
    f = Frame('Paseo del Muro')
    near = [p for p in paseo if p[1] > -66.]
    ribbon(f,near,.2,1.98,.0,'Baldosa')
    for r0,r1,mat in ((.34,.42,'Baldosa gris'),(1.36,1.88,'Carril bici'),(1.96,2.08,'Piedra')):
        ribbon(f,near,r0,r1,.018,mat)
    ribbon(f,near[bend:],2.05,4.05,-.025,'Asfalto')
    ribbon(f,near[bend:],4.02,4.14,.018,'Piedra')
    ribbon(f,near[bend:],4.1,4.8,.0,'Baldosa gris')
    ribbon(f,subida,-.8,.8,-.02,'Asfalto')
    for s in (-1,1):
        ribbon(f,subida[4:],s*.8,s*1.02,.012,'Piedra')
    lines = Frame('Marcas del Muro')
    for i in range(bend,len(near)-3,5):
        ribbon(lines,near[i:i+3],3.02,3.07,-.012,'Blanco')
    for i in range(4,len(near),2):
        (x,d), (y,e) = beside(near[i],.46), beside(near[i],1.32)
        g, w = wall(lines,(x,d),(y,e))
        if in_view(x,d):
            g.box(0.,0.,.012,w,.025,.012,'Baldosa gris')
    for i in range(bend+8,len(near),34):                                 # zebra crossings
        for k in range(7):
            ribbon(lines,near[i:i+3],2.2+.26*k,2.34+.26*k,-.01,'Blanco')
    # Lamps on the railing, benches with their backs to the road, summer flags.
    for n,i in enumerate(range(5,len(near),13)):
        p = near[i]
        if not in_view(*p[:2],1.) or open_wall(i):
            continue
        farola(Frame('Farolas del Muro',*beside(p,.2),0.,degrees(p[2])),1.55,light=p[1] > -62.,watts=17.)
        g = Frame('Bancos del Muro',*beside(near[min(len(near)-1,i+5)],1.16),0.,degrees(p[2]))
        g.box(0.,0.,.13,.7,.2,.05,'Piedra')
        for s in (-1,1):
            g.box(s*.26,0.,.05,.09,.17,.11,'Piedra')
    flags = (('Rojo','Amarillo','Rojo'),('Rojo','Blanco','Azul'),'Blanco',('Hierro','Rojo','Amarillo'),
             ('Azul claro','Amarillo','Azul claro'),('Rojo','Blanco','Verde'),'Blanco')
    for n,i in enumerate(range(12,len(near),26)):
        if in_view(*near[i][:2],2.) and not open_wall(i):
            flagpole(Frame('Banderas del Muro',*beside(near[i],.16),0.,-12.),flags[n%7],edge='Rojo' if n%7 in (2,6) else None)
    folk = Frame('Paseantes del Muro')
    for k in range(120):
        p = near[rng.randrange(4,len(near))]
        x, d = beside(p,rng.uniform(.42,1.8) if k%4 else .36)
        if in_view(x,d,.5,.2):
            person(folk.child(x,d,.02,rng.choice((0.,180.))+degrees(p[2])+90.+rng.uniform(-25.,25.)),rng)
    bikes = Frame('Ciclistas del Muro')
    for i in range(16,len(near),19):
        x, d = beside(near[i],1.5+.24*(i%2))
        if in_view(x,d,.5,.2):
            cyclist(bikes.child(x,d,.02,degrees(near[i][2])+180.*(i%2)),rng)
    cars = Frame('Tráfico del Muro')
    depots = set()
    for lane,way in ((2.55,180.),(3.55,0.)):
        i = bend+4
        while i < len(near):
            p = near[i]
            x, d = beside(p,lane)
            if in_view(x,d):
                g = cars.child(x,d,-.02,degrees(p[2])+way)
                if i in depots and lane > 3.:
                    bus(g,2.5)
                    i += 5
                else:
                    car(g,1.02,rng.choice(paints),rng.random() < .12)
            i += rng.randint(9,24)
            if lane > 3. and not depots and i > bend+44:
                depots.add(i)


def lamppost(f, h=1.15, light=True, watts=11.):
    """The dark street lamps on the town side of the road."""
    lathe(f,[(0.,.05),(.1,.045),(.14,.022),(h*.86,.014)],'Hierro',6)
    f.tube((0.,0.,h*.84),(0.,0.,h*.88),.02,'Hierro',.06,n=6)
    f.lump(0.,0.,h*.95,.065,.065,.08,'Farol',n=7)
    if light:
        f.light('Farola',(0.,-.02,h*.8),watts,.12,'ffc07a')


def terraces(rng):
    """Tables under white parasols along the cafés, and the people who sit there or stroll past."""
    line = curve(frentes,.62)
    f, folk = Frame('Terrazas del Muro'), Frame('Paseantes del Muro')
    for i,p in enumerate(line):
        if i%7 in (0,1,2,4,5):
            x, d = beside(p,-.62)
            if in_view(x,d,.5):
                g = f.child(x,d,-.03,rng.uniform(0.,90.))
                parasol(g,.3,*((('Blanco','Blanco'),('Rojo','Rojo'),('Toalla','Blanco'))[i//7%3]),h=.56)
                g.tube((0.,0.,.2),(0.,0.,.22),.11,'Acero',n=8)
                for k in range(3):
                    a = 2.1*k+.4
                    g.box(.21*cos(a),.21*sin(a),.08,.08,.08,.02,'Madera')
                    if rng.random() < .6:
                        person(g.child(.25*cos(a),.25*sin(a),-.12,degrees(a)+90.),rng,.4)
        for r in (-1.15,-1.5):
            if rng.random() < .3:
                x, d = beside(p,r+rng.uniform(-.12,.12))
                person(folk.child(x,d,-.03,degrees(p[2])+rng.choice((90.,-90.))),rng)
        if i%6 == 3:
            x, d = beside(p,-1.72)
            if in_view(x,d,1.):
                lamppost(Frame('Farolas de la calle',x,d,-.03),light=i%12 == 3,watts=15.)


fuente = -15.5, -31.4             # the round fountain of the Jardines del Náutico
quiosco = beside(min(paseo,key=lambda p: abs(p[1]+47.5)),8.95)


def bench(f):
    for z,d,h in ((.14,0.,.03),(.24,.075,.09)):
        f.box(0.,d,z,.62,.17 if h < .05 else .02,h,'Madera')
    for s in (-1,1):
        f.box(s*.25,.02,.06,.03,.15,.14,'Hierro')


def kiosk(f):
    """Papers and ice cream under a pointed zinc roof."""
    lathe(f,[(0.,.6),(.1,.6),(.1,.52),(.86,.52)],'Verde',8)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i+22.5).child(0.,-.482)
        panel(g,0.,-.004,.54,.31,.4,vidrios[5 if i%2 else 3])
        g.box(0.,-.05,.31,.34,.1,.03,'Blanco')
    lathe(f,[(.84,.86),(.9,.86),(1.06,.4),(1.2,.3),(1.36,.03)],'Zinc',8)
    f.tube((0.,0.,1.3),(0.,0.,1.56),.014,'Hierro',n=4)


def gardens(rng):
    """Jardines del Náutico: a round fountain among lawns, palms and tamarisks between the road and the flats."""
    lawn, beds = Frame('Jardines del Náutico'), []
    def bed(i0, i1, r0, r1):
        part = paseo[i0:i1]
        ribbon(lawn,part,r0,r1,.02,'Césped')
        ribbon(lawn,part[1:-1],r0+.14,r1-.14,.036,'Césped claro')
        beds.append((part,r0,r1))
    at = lambda d: min(range(len(paseo)),key=lambda i: abs(paseo[i][1]-d))
    for d0,d1,r0,r1 in ((-4.6,-9.2,5.1,6.7),(-10.6,-17.4,5.1,7.),(-18.8,-25.6,5.1,7.2),(-37.6,-46.4,5.1,8.4),
                        (-38.6,-45.4,9.3,14.),(-48.,-55.4,5.1,9.),(-49.,-64.,10.,16.),(-57.,-64.,5.1,9.)):
        bed(at(d0),at(d1),r0,r1)
    # Four lawns round the fountain, each with a ribbon of flowers.
    x0, d0 = fuente
    ring = [(cos(2*pi*i/72),sin(2*pi*i/72)) for i in range(73)]
    flowers = Frame('Terrace flowers • Náutico')
    for i,((a,b),(c,e)) in enumerate(zip(ring,ring[1:])):
        lawn.face([(x0+1.02*a,d0+1.02*b,.012),(x0+1.9*a,d0+1.9*b,.012),(x0+1.9*c,d0+1.9*e,.012),(x0+1.02*c,d0+1.02*e,.012)],'Baldosa')
        if i%18 < 15:
            for r0,r1,z,mat in ((1.94,4.7,.02,'Césped'),(2.4,4.5,.036,'Césped claro')):
                quad = [(x0+r0*a,d0+r0*b),(x0+r1*a,d0+r1*b),(x0+r1*c,d0+r1*e),(x0+r0*c,d0+r0*e)]
                if max(q[0] for q in quad) < across(wall_x,d0)-4.9:
                    lawn.face([(*q,z) for q in quad],mat)
            if x0+2.2*a < across(wall_x,d0)-5.:
                flowers.lump(x0+2.17*a,d0+2.17*b,.1,.13,.13,.1,('Flor 0','Flor 2','Flor 1')[i//18%3],rng,n=6,bands=2)
                flowers.lump(x0+2.17*(a+c)*.5,d0+2.17*(b+e)*.5,.07,.12,.12,.08,'Plátano 3',rng,n=5,bands=2)
    g = Frame('Fuente del Náutico',x0,d0,0.)
    lathe(g,[(0.,1.),(.16,1.),(.2,.94)],'Piedra',28)
    lathe(g,[(.2,.86),(.206,.86)],'Piscina',28)
    lathe(g,[(.18,.3),(.42,.1),(.46,.34),(.52,.34)],'Piedra',12)
    for i in range(12):
        a = 2*pi*i/12
        g.line([(.62*cos(a),.62*sin(a),.2),(.5*cos(a),.5*sin(a),.46),(.3*cos(a),.3*sin(a),.5)],.014,'Blanco',n=3)
    g.tube((0.,0.,.5),(0.,0.,1.),.035,'Blanco',.012,n=5)
    g.light('Fuente del Náutico',(0.,-1.3,.7),12.,.2,'cfeaff')
    # Trees in loose groups, with hedges where the lawns meet the road.
    planted = []
    def plant(x, d, kind, k=1.):
        if not in_view(x,d,1.,2.6) or hypot(x-quiosco[0],d-quiosco[1]) < 2.1 or min((hypot(x-a,d-b) for a,b in planted),default=9.) < .95:
            return
        planted.append((x,d))
        g = Frame('Jardines • troncos',x,d,.02)
        if kind == 'palma':
            palm(g,rng.uniform(1.7,2.5)*k,rng)
        elif kind == 'tamarindo':
            tree(g,'Crown clusters • tamarindos','Tamarisco',1.2*k,.7*k,rng,6,.6)
        else:
            tree(g,'Crown clusters • plátanos','Plátano',1.7*k,.86*k,rng,8,.8)
    for part,r0,r1 in beds:
        for i in range(1,len(part)-1):
            x, d = beside(part[i],r0+.2)
            if in_view(x,d):
                flowers.lump(x,d,.12,.17,.13,.13,'Tamarisco %d'%rng.randint(0,2),rng,n=6,bands=2)
        kind = rng.choice(('palma','plátano','plátano'))
        for _ in range(max(2,round(len(part)*(r1-r0)/22.))):
            x, d = beside(rng.choice(part[2:-2]),rng.uniform(r0+.7,r1-.4))
            plant(x,d,kind if rng.random() < .7 else rng.choice(('palma','tamarindo','plátano')),rng.uniform(.85,1.15))
        for _ in range(3):
            x, d = beside(rng.choice(part[2:-2]),rng.uniform(r0+.5,r1-.5))
            if hypot(x-quiosco[0],d-quiosco[1]) < 2.1:
                continue
            for k in range(7):
                flowers.lump(x+.2*cos(k),d+.3*sin(1.9*k),.09,.1,.1,.08,'Flor %d'%((len(planted)+k%2)%4),rng,n=5,bands=2)
    for a in (.6,1.9,2.6,3.5,4.4,5.3):
        plant(x0+3.5*cos(a),d0+3.7*sin(a),'palma')
    # Tamarisks along the pavement and the plane trees of the Campo Valdés.
    for i in range(bend+6,len(paseo),17):
        x, d = beside(paseo[i],4.44)
        if in_view(x,d,1.,2.):
            tree(Frame('Jardines • troncos',x,d,0.),'Crown clusters • tamarindos','Tamarisco',1.05,.52,rng,5,.62)
    for i in range(bend+14,len(paseo),34):
        x, d = beside(paseo[i],4.62)
        if in_view(x,d,1.):
            lamppost(Frame('Farolas de la calle',x,d,0.),light=d > -56.)
    for x,d in ((-6.6,2.5),(-7.2,4.2),(-5.8,4.6),(-6.2,6.5),(-4.5,8.4)):
        tree(Frame('Jardines • troncos',x,d,0.),'Crown clusters • plátanos','Plátano',1.8,.82,rng,8,.8)
    folk = Frame('Paseantes del Muro')
    for _ in range(46):
        i = rng.randrange(bend,len(paseo)-8)
        x, d = beside(paseo[i],rng.choice((4.5,4.6,7.7,8.8)) if rng.random() < .7 else rng.uniform(7.5,9.2))
        if in_view(x,d,.5) and min((hypot(x-a,d-b) for a,b in planted),default=9.) > .3:
            person(folk.child(x,d,.02,rng.uniform(0.,360.)),rng)
    for a in range(9):
        person(folk.child(x0+1.5*cos(.7*a),d0+1.5*sin(.7*a),.02,40.*a),rng)
    # Seats round the fountain and along the walks, a kiosk where they cross.
    seats = [(x0+2.9*cos(a),d0+2.9*sin(a),degrees(a)-90.) for a in (-.09,1.48,3.05,4.62)]
    seats += [(*beside(paseo[i],r),degrees(paseo[i][2])+turn) for i in range(at(-37.),at(-62.),16) for r,turn in ((8.55,180.),(9.15,0.))]
    for i,(x,d,turn) in enumerate(seats):
        if in_view(x,d,.4):
            g = Frame('Bancos de los jardines',x,d,.02,turn)
            bench(g)
            if i%3:
                person(folk.child(*world(g,-.14,-.02),-.04,turn),rng,.42)
    x, d = quiosco
    lathe(lawn.child(x,d),[(.0,1.62),(.05,1.62),(.05,1.5)],'Piedra',28)
    lathe(lawn.child(x,d),[(.05,1.5),(.052,1.5)],'Baldosa',28)
    kiosk(Frame('Quiosco del Náutico',x,d,.052,12.))
    for a,r in ((-1.2,1.1),(-1.5,1.),(-1.85,1.15),(-2.7,1.2),(-.3,1.25),(2.6,1.3)):
        person(folk.child(x+r*cos(a),d+r*sin(a),.052,degrees(a)-90.),rng)


# --- The beach -------------------------------------------------------------------------------

def cove(rng):
    """Canvas shelters in the lee of the promenade and the first rocks uncovered by the ebb."""
    f = Frame('Casetas de lona')
    for k,cloth in enumerate(('Azul','Azul','Rojo','Verde','Verde')):
        x, d = -6.69+.899*k,-1.018-.336*k
        hut = f.child(x,d,on_sand(x,d)[0],-18.)
        # Open fronts with striped side curtains, peaked roofs and a short valance.
        for i in range(7):
            a,b = -.385+.11*i,-.275+.11*i
            top,tip = .919-.443*abs(a),.919-.443*abs(b)
            m = cloth if i%2==0 else 'Blanco'
            hut.face([(a,-.46,top),(b,-.46,tip),(b,.41,tip),(a,.41,top)],m)
            hut.face([(a,-.46,top),(a,-.46,.661),(b,-.46,.661),(b,-.46,tip)],m)
            for s in (-.371,.371):
                hut.face([(s,a,-.082),(s,b,-.082),(s,b,.751),(s,a,.751)],m)
        hut.box(0.,.368,.334,.74,.032,.837,cloth)
        for s in (-.35,.35):
            hut.tube((s,-.413,-.082),(s,-.413,.774),.018,'Blanco',n=5)
        if k in (1,3):
            bather(hut.child(0.,-.57,.019,26.),rng,'sit')

    for x,d,r,tone in ((-5.74,-3.4,.59,'Naranja'),(-4.01,-4.5,.518,'Azul'),(-2.17,-4.22,.65,'Rojo'),(-.52,-4.98,.535,'Turquesa')):
        g=f.child(x,d,on_sand(x,d)[0],rng.uniform(-35.,35.))
        parasol(g,r,tone,h=.72)
        g.box(0.,-.41,.04,.701,.272,.02,'Toalla')
        bather(g.child(-.05,-.41,.064,90.),rng,'lie')
    for x,d in ((.714,-4.09),(1.06,-4.45)):
        surfer(f.child(x,d,on_sand(x,d)[0],58.),rng)

    rocks = Frame('Lastras de la orilla')
    for k in range(58):
        t = rng.random()
        x = 3.29+3.83*t+rng.gauss(0.,.31)
        d = -4.289-.61*sin(4.*t)+rng.gauss(0.,.23)
        z,off = on_sand(x,d)
        r = rng.uniform(.083,.352)
        g = rocks.child(x,d,z-.062,rng.uniform(6.,46.))
        g.lump(0.,0.,0.,1.46*r,.921*r,.537*r,
               'Roca' if off<-.41 else 'Sombra',rng,n=6,bands=3)


def beach(rng):
    """A summer afternoon at low tide: parasols on the dry sand, walkers along the water, surfers on their way in."""
    folk, shades = Frame('Bañistas'), Frame('Sombrillas')
    spots = []
    def clear(x, d, gap):
        if any((x-a)**2+(d-b)**2 < gap*gap for a,b in spots):
            return False
        spots.append((x,d))
        return True
    stairs = [paseo[i][:2] for i in (*stairs_at,escalerona_at)]
    colours = (('Rojo','Blanco'),('Azul','Blanco'),('Amarillo','Naranja'),('Verde','Blanco'),('Turquesa','Blanco'),
               ('Rosa fuerte','Amarillo'),('Azul claro','Amarillo'),('Naranja','Blanco'),('Lila','Blanco'),('Marino','Blanco'))
    count = 0
    for _ in range(5000):
        if count > 104:
            break
        d = -64.+58.*rng.random()**.9
        left, right = across(wall_x,d)+.6, across(shore_x,d)
        x = left+(right-left)*rng.random()
        z, off = on_sand(x,d)
        if off > -2.7 or not in_view(x,d,0.,.4) or min(hypot(x-a,d-b) for a,b in stairs) < 2.8 or not clear(x,d,1.05):
            continue
        count += 1
        if count%5 < 4:
            r = rng.uniform(.42,.54)
            parasol(shades.child(x,d,z,rng.uniform(0.,45.)),r,*rng.choice(colours),h=rng.uniform(.58,.7))
        for k in range(rng.choice((1,2,2,3))):
            a = 2.1*k+rng.random()
            q = .34+.1*rng.random()
            u, v = x+q*cos(a), d+q*sin(a)
            bather(folk.child(u,v,on_sand(u,v)[0],rng.uniform(-40.,40.)+(180. if rng.random() < .3 else 0.)),rng,rng.choice(('lie','lie','sit','sit','stand')))
    for k in range(300):
        d = rng.uniform(-64.,-5.)
        x = across(shore_x,d)-(rng.uniform(.2,2.1) if k%4 else -rng.uniform(.4,2.6))
        z, off = on_sand(x,d)
        if not in_view(x,d,0.,.2) or not clear(x,d,.62) or off > 2.2:
            continue
        if off > .15:
            bather(folk.child(x,d,sea+.03,rng.uniform(0.,360.)),rng,'wade')
        elif k%9 == 0:
            surfer(folk.child(x,d,z,rng.uniform(50.,130.)),rng)
        else:
            bather(folk.child(x,d,z,rng.choice((0.,180.))+rng.uniform(-30.,30.)),rng,'stand')
    # Striped windbreaks, as on every northern beach.
    g = Frame('Cortavientos')
    for k in range(60):
        d = rng.uniform(-60.,-8.)
        x = across(wall_x,d)+rng.uniform(1.2,8.)
        z, off = on_sand(x,d)
        if off > -3. or not in_view(x,d,0.,.2) or not clear(x,d,1.):
            continue
        h, (one,two) = g.child(x,d,z,rng.uniform(-50.,50.)), rng.choice(colours)
        for i in range(8):
            a, b = [(.16*j-.64,.1*sin(.7*j)) for j in (i,i+1)]
            h.face([(*a,.03),(*b,.03),(*b,.34),(*a,.34)],one if i%2 else two)
            if i%4 == 0:
                h.tube((*a,-.02),(*a,.4),.012,'Madera',n=4)
    # A net for beach volleyball and the lifeguards' chair.
    g = Frame('Juegos de playa',-2.2,-25.5,on_sand(-2.2,-25.5)[0],-72.)
    for s in (-1,1):
        g.tube((s*1.,0.,0.),(s*1.,0.,.62),.016,'Azul',n=5)
    g.box(0.,0.,.5,2.,.01,.2,'Blanco')
    for x in (-1.6,1.6):
        g.box(0.,x,.01,2.4,.03,.012,'Azul')
    for s in (-1,1):
        g.box(s*1.2,0.,.01,.03,3.2,.012,'Azul')
    for x,d in ((-.5,-.9),(.6,-.6),(-.7,.7),(.4,1.1)):
        bather(g.child(x,d,0.,0. if d > 0 else 180.),rng,'stand')
    g.lump(.1,.3,.86,.045,.045,.045,'Amarillo',n=7,bands=4)
    x, d = -.4, -33.5
    g = Frame('Salvamento',x,d,on_sand(x,d)[0],55.)
    for s in (-1,1):
        for t in (-1,1):
            g.tube((s*.24,t*.24,-.05),(s*.16,t*.16,.78),.02,'Blanco',n=4)
    for z in (.2,.4,.6):
        g.box(0.,-.21+.05*z,z,.38,.03,.03,'Blanco')
    g.box(0.,0.,.8,.44,.44,.04,'Rojo')
    g.box(0.,.2,.98,.42,.03,.36,'Rojo')
    bather(g.child(0.,.02,.8),rng,'sit')
    flagpole(g.child(.5,.2,0.),('Verde','Verde','Verde'),1.7,.42)
    # The surf school keeps its boards in the sand.
    g = Frame('Escuela de surf',-4.9,-15.2,on_sand(-4.9,-15.2)[0],-80.)
    for i in range(7):
        k = g.child(.3*i-1.,0.,0.,90.)
        tone = ('Amarillo','Blanco','Azul claro','Naranja','Turquesa','Blanco','Rojo')[i]
        k.shape([(.0,-.08,-.05),(.0,.08,-.05),(.02,.1,.5),(.04,0.,.84),(.02,-.1,.5)],[(0,1,2,3,4),(4,3,2,1,0)],tone)
    g.box(.1,.8,.36,1.5,.9,.02,'Azul')
    g.shape([(-.65,.35,.36),(.85,.35,.36),(.85,1.25,.36),(-.65,1.25,.36),(.1,.8,.74)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Azul claro')
    for x in (-.62,.82):
        for d in (.38,1.22):
            g.tube((x,d,0.),(x,d,.38),.014,'Blanco',n=4)


def bay(rng):
    """Surfers on the breakers, dinghies from the club and gulls."""
    f = Frame('Surfistas')
    for d,r in ((-13.,4.6),(-19.5,4.7),(-24.,7.1),(-30.,4.6),(-35.,7.2),(-43.,4.7),(-11.,7.2)):
        x = across(shore_x,d)+r+.1
        if in_view(x,d):
            surfer(f.child(x,d,sea+.17,rng.uniform(150.,210.)),rng,True)
    for k in range(16):
        d = rng.uniform(-40.,-9.)
        x = across(shore_x,d)+rng.uniform(5.4,11.)
        if in_view(x,d):
            g = f.child(x,d,sea+.05,rng.uniform(-40.,40.)+180.)
            g.lump(0.,0.,0.,.34,.075,.03,rng.choice(('Blanco','Amarillo','Azul claro','Naranja')),n=8,bands=2)
            g.tube((-.16,0.,.03),(.05,0.,.17),.045,'Marino',.05,n=6)
            g.lump(.08,0.,.23,.034,.034,.04,'Pelo',n=6,bands=2)
    fleet = Frame('Vela ligera')
    for x,d,yaw,l,tone in ((17.2,-3.5,205.,1.7,'Rojo'),(19.6,-8.2,212.,1.8,'Azul'),(15.6,3.6,198.,1.5,'Amarillo'),(20.4,3.,28.,1.6,'Verde'),(18.,9.6,204.,1.4,'Naranja'),
                         (21.8,12.6,30.,1.3,'Rojo'),(19.2,18.,206.,1.15,'Azul claro'),(23.2,21.5,35.,1.05,'Azul'),(17.4,25.4,200.,.95,'Rojo'),(24.6,29.,24.,.85,'Verde')):
        dinghy(fleet.child(x,d,sea+.02,yaw),l,tone,-1. if yaw > 90. else 1.)
    gulls = Frame('Gaviotas')
    for i in range(30):
        x, d, z = ((rng.uniform(6.,16.),rng.uniform(-8.,12.),rng.uniform(.2,3.)) if i < 14 else (rng.uniform(-8.,12.),rng.uniform(-6.,16.),rng.uniform(6.6,10.6)))
        g, lift, k = gulls.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.09), 1.1
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Blanco',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Blanco')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zinc')


# --- The city, its harbour and El Musel ------------------------------------------------------

front_x = sorted((d,x) for x,d,_ in curve(frentes,.4))


def ashore(x, d):
    """The city behind the flats of the Muro, up to the quays of the harbour."""
    if d < 8.7:
        return x < across(front_x,d)-3.2
    if d < 24.:
        return x < -8.4+.26*max(0.,d-13.)
    return x < across(coast,d)-1.7


def iglesiona():
    """The Sagrado Corazón with the figure of Christ high on its tower."""
    b = bd.church(4.6,wall='stone',trim='ece4d4',roof='8f6a58',cap='stone',head='dome',storeys=3)
    top = max(v[2] for v in b.vs)
    x, y = [sum(v[k] for v in b.vs if v[2] > top-.05)/max(1,sum(1 for v in b.vs if v[2] > top-.05)) for k in (0,1)]
    b.block(x,y,top+.08,.3,.3,.2,'ece4d4')
    b.tube((x,y,top+.15),(x,y,top+.98),.17,'f7f2e8',.1,n=7)
    for s in (-1,1):
        b.tube((x+s*.09,y,top+.9),(x+s*.27,y-.1,top+.66),.05,'f7f2e8',n=5)
    b.block(x,y,top+1.08,.13,.13,.18,'f7f2e8')
    return b


def city():
    town = bd.City('Gijón',355,near=9.,far=horizon,top=skyline+.002,level=0.,turn=.42,shrink=.42,cell=(6.2,5.),storey=.44,pitch=.33,
                   street=.5,haze=(.03,.32),start=-4.)
    town.ground = lambda x,d: suelo(x,d)
    town.put(iglesiona(),-10.4,17.6,.5,name='La Iglesiona',flood=.35)
    town.put(bd.church(4.4,spires=2,wall='stone',roof='9c553a',cap='slate',head='spire',storeys=3),-16.6,15.4,.7,name='San Lorenzo',flood=.25)
    town.put(bd.skyscraper(4.6,1.2,.9,style='ribbon',tone='e9e2d4'),-8.6,25.4,.35,name='Torre Bankunión',flood=.1)
    for plot in built:
        town.reserve(*plot)
    town.avenue([(-24.,2.),(-19.,9.),(-14.4,16.),(-11.6,24.),(-13.,34.),(-17.,44.)],1.2,lamps=True)
    town.fill(lambda x,d: 'quarter',walls=('eadbc0','e2c794','d4ae7c','cdc6b8','c08e6c','cf9874','aaa598','dccfb8'),roofs=('b0563a','9a4f33','ba6c45','876151'),
              roof=('flat','flat','hip','hip'),floors=(4,5,5,6,7,8),where=ashore,lamps=4,lit=.36,leafy=.55,trees=('44623f','547347','6b8650','3a5540'))
    town.stats()


def poniente():
    """The second beach of the city, past the marina, and the cranes of the old shipyard."""
    f = Frame('Playa de Poniente')
    rows = [(d,across(coast,d)) for d in [29.5+.5*i for i in range(33)]]
    for (d,x),(e,y) in zip(rows,rows[1:]):
        for r0,r1,z,mat in ((-.35,.9,-.02,'Senda'),(.9,1.35,.03,'Baldosa'),(1.35,1.75,.0,'Césped')):
            f.face([(x-r1,d,suelo(x,d)+z),(x-r0,d,suelo(x,d)+z if r0 > 0. else sea-.04),(y-r0,e,suelo(y,e)+z if r0 > 0. else sea-.04),(y-r1,e,suelo(y,e)+z)],mat)
    for i,(x,d) in enumerate(((-12.6,44.6),(-14.2,45.4))):
        bd.put(bd.crane(1.9-.2*i,'slewing',tone='c9782f'),f'Naval Gijón • grúa {i}',x,d,sea+.1,.4+.5*i,haze=.33)


def plaza(rng):
    """Plaza del Marqués by the harbour: the palace of Revillagigedo between its towers, King Pelayo on his fountain."""
    x, d, k, turn = -6.15, 20.2, .8, -42.
    f = Frame('Palacio de Revillagigedo',x,d,suelo(x,d)-.05,turn)
    w, l, h = 2.1*k, 1.1*k, 1.72*k
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    prism(f,loop,0.,h,'Arenisca')
    roof(f,loop,h,.4)
    for i in range(5):
        u = w*.88*((i+.5)/5-.5)
        arch(f.child(u,0.,.04),.2*k,.28*k,.1*k,.025,'Arenisca lisa',vidrios[3+i%2],n=6)
        for j,q in ((1,.42),(2,.3)):
            window(f,u,h*j/3.+.05,.17*k,q*k,rng)
        balcony(f,u,h/3.+.04,.3*k)
    for z in (h/3.,h*2./3.,h-.03):
        f.box(0.,-.025,z,w,.06,.04,'Arenisca lisa')
    a, b, top = .4*k, .96*k, 2.4*k
    for s in (-1,1):
        t = f.child(s*(w*.5+a),-.06)
        prism(t,[(-a,0.),(a,0.),(a,b),(-a,b)],0.,top,'Arenisca')
        t.box(0.,b*.5,top+.03,2.*a+.1,b+.1,.06,'Arenisca lisa')
        for i in range(4):
            q = (i+.5)/4-.5
            for v in (0.,b):
                t.box(2.*a*q,v,top+.13,.09,.09,.15,'Arenisca lisa')
            for v in (-a,a):
                t.box(v,b*(.5+.62*q),top+.13,.09,.09,.15,'Arenisca lisa')
        for j in range(4):
            window(t,0.,.1+.56*k*j,.2*k,.32*k,rng)
            if j in (1,2):
                balcony(t,0.,.09+.56*k*j,.36*k)
            for v in (.3,.7):
                window(t.child(a,b*v,0.,90.),0.,.12+.56*k*j,.14*k,.26*k,rng)
    f.light('Palacio de Revillagigedo',(-.2,-1.2,.5),20.,.25,'ffcd92',(0.,0.,1.))
    built.append((*world(f,0.,l*.5),w+4.*a+.4,l+.6,radians(turn)))
    ground = Frame('Plaza del Marqués')
    for i in range(3):
        for j in range(8):
            quad = [(-8.+.95*(i+a)+.12*(j+b),12.+.92*(j+b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            ground.face([(x,d,suelo(x,d)+.005) for x,d in quad],'Baldosa gris' if (i+j)%2 else 'Baldosa')
    x, d = -6.3,16.2
    f = Frame('Monumento a Pelayo',x,d,suelo(x,d),-25.)
    lathe(f,[(0.,.44),(.1,.44),(.1,.38)],'Piedra',8)
    lathe(f,[(.07,.38),(.075,.38)],'Piscina',8)
    for z,r,q in ((.3,.24,.5),(.57,.3,.05),(.72,.17,.28),(.87,.22,.04)):
        f.box(0.,0.,z,r,r,q,'Piedra')
    f.tube((0.,0.,.89),(0.,0.,1.13),.055,'Campana',.045,n=7)
    f.tube((0.,0.,1.1),(0.,0.,1.26),.05,'Campana',.06,n=7)
    f.lump(0.,0.,1.32,.035,.035,.045,'Campana',n=6,bands=3)
    f.tube((-.05,0.,1.24),(-.13,-.03,1.42),.018,'Campana',n=5)
    f.box(-.13,-.03,1.48,.018,.018,.16,'Campana')
    f.box(-.13,-.03,1.5,.09,.018,.018,'Campana')
    f.tube((.06,0.,1.24),(.09,-.05,.95),.015,'Campana',n=4)
    for x,d in ((-7.7,13.),(-7.5,15.),(-7.4,17.1),(-5.1,13.6),(-4.9,15.8)):
        tree(Frame('Jardines • troncos',x,d,suelo(x,d)),'Crown clusters • plátanos','Plátano',1.05,.42,rng,6,.8)
    folk = Frame('Paseantes de Cimavilla')
    for _ in range(18):
        x, d = rng.uniform(-7.3,-5.2), rng.uniform(12.2,18.6)
        person(folk.child(x,d,suelo(x,d)+.01,rng.uniform(0.,360.)),rng,.36)
    for x,d in ((-7.1,14.),(-5.4,17.6)):
        lamppost(Frame('Faroles de Cimavilla',x,d,suelo(x,d)),.9,watts=9.)


def marina(rng):
    """The yacht harbour below Cimavilla, with the old mole and the big red letters on the quay."""
    f = Frame('Puerto deportivo')
    quay = sea+.42
    prism(f,[(-9.,24.6),(-2.6,22.6),(-1.6,24.),(-7.2,26.8)],sea-.4,quay,'Muelle','Losa')
    mole = curve([(-1.6,23.2),(.6,26.4),(1.6,30.),(.8,33.8),(-1.8,36.4)],.5)
    for p,q in zip(mole,mole[1:]):
        for r0,r1,z in ((-.42,.36,quay),(-.42,-.26,quay+.26)):
            loop = [beside(q,r1),beside(q,r0),beside(p,r0),beside(p,r1)]
            prism(f,loop,sea-.4 if z == quay else quay-.02,z,'Muelle')
    f.tube((-1.8,36.4,quay),(-1.8,36.4,quay+.8),.09,'Verde',.07,n=8)
    f.lump(-1.8,36.4,quay+.88,.07,.07,.07,'Señal verde',n=6,bands=3)
    for k in range(5):
        a = (-6.4-.55*k,27.2+1.9*k)
        l = 5.2-.3*k
        g = f.child(*a,sea,4.)
        g.box(l*.5,0.,.05,l,.14,.07,'Blanco')
        n = int(l/.27)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .86:
                    s0 = rng.uniform(.5,.72)*far(a[1])**.35
                    moored(g.child((i+.5)*l/n,s*(.12+s0*.5),0.,90.*s),s0,rng.choice(('Azul','Marino','Rojo','Verde','Azul claro')))
    letters = Frame('Letronas',-5.6,25.9,quay,-20.)
    strokes = {'G':[(0,0,1,.2),(0,0,.2,1),(0,.8,1,1),(.8,0,1,.5),(.5,.36,1,.52)],'I':[(.3,0,.6,1)],'J':[(.7,0,1,1),(0,0,1,.2),(0,0,.2,.4)],
               'O':[(0,0,1,.2),(0,.8,1,1),(0,0,.2,1),(.8,0,1,1)],'N':[(0,0,.22,1),(.78,0,1,1),(.2,.55,.5,.95),(.45,.1,.8,.5)]}
    for i,c in enumerate('GIJON'):
        for a,b,c1,e in strokes[c]:
            letters.box(-1.1+.46*i+.36*(a+c1)*.5,0.,.55*(b+e)*.5,.36*(c1-a),.16,.55*(e-b),'Rojo')
    f.light('Puerto deportivo',(-5.4,25.6,quay+1.2),14.,.2,'ffc98d')
    f.light('Puerto deportivo • malecón',(.4,29.4,quay+1.),12.,.2,'ffc98d')


def el_musel(rng):
    """El Musel below Cape Torres: ore and container quays, cranes, two gas tanks and the long breakwater."""
    f = Frame('El Musel')
    prism(f,[(-6.6,43.2),(8.6,42.4),(12.8,43.6),(12.8,46.),(-6.6,46.4)],sea-.3,sea+.13,'Muelle','Hormigón')
    f.beam((12.4,43.6,sea+.16),(23.6,41.6,sea+.16),.34,.4,'Muelle')
    f.tube((23.4,41.62,sea+.2),(23.4,41.62,sea+.85),.07,'Blanco',n=7)
    f.lump(23.4,41.62,sea+.95,.08,.08,.08,'Señal verde',n=6,bands=3)
    for i,(x,h) in enumerate(((-5.6,1.9),(-4.2,2.1),(-2.6,1.9),(.2,2.2),(1.7,2.),(3.4,1.8))):
        kind = 'harbour' if i > 1 else 'slewing'
        bd.put(bd.crane(h,kind,tone=('4f86a8','c9402f','4f86a8','3c6e8f','d9893a','4f86a8')[i],raised=i%2 == 0),
               f'El Musel • grúa {i}',x,43.7,sea+.13,-.2+.1*i if i > 1 else .5,haze=.3)
    # Coal and ore below the cranes, silos, sheds and stacked boxes.
    for x,h,mat in ((-5.4,.26,'Carbón'),(-4.9,.34,'Carbón'),(-4.4,.28,'Carbón'),(-3.4,.3,'Almagre'),(-2.95,.24,'Almagre'),
                    (-1.7,.3,'Carbón'),(-1.2,.36,'Carbón'),(-.7,.26,'Carbón')):
        lathe(f.child(x,45.2,sea+.1),[(0.,1.7*h),(.8*h,.4*h),(h,.05)],mat,9)
    for i in range(6):
        f.tube((4.6+.34*i,45.2,sea+.1),(4.6+.34*i,45.2,sea+.95),.15,'Blanco',n=9)
    for i in range(34):
        f.box(.1+.27*(i%12),44.7+.24*(i//12),sea+.2+.1*rng.randrange(3),.25,.1,.1,rng.choice(('Rojo','Azul','Naranja','Verde','Blanco','Almagre')))
    for x in (9.6,11.2):
        lathe(f.child(x,44.9,sea+.13),[(0.,.66),(.78,.66),(.86,.62),(1.02,.38),(1.08,.02)],'Blanco',22)
        lathe(f.child(x,44.9,sea+.13),[(.74,.69),(.8,.69)],'Zinc',22)
    f.light('El Musel • muelles',(-3.,43.3,sea+1.8),46.,.3,'ffd7a0')
    f.light('El Musel • contenedores',(2.4,43.3,sea+1.8),46.,.3,'ffd7a0')
    f.light('El Musel • gas',(10.4,43.6,sea+1.6),34.,.3,'fff0d0')
    bd.put(bd.ship(3.4,'cargo',hull='8c3a2e'),'Granelero en el muelle',-3.2,42.5,sea,.03,haze=.28)
    bd.put(bd.ship(2.9,'container',hull='2f5f86'),'Portacontenedores',2.6,42.1,sea,3.1,haze=.28)
    bd.put(bd.ship(2.6,'cargo',hull='35506b'),'Granelero fondeado',17.8,37.4,sea,2.7,haze=.24)
    bd.put(bd.ship(2.,'cargo',hull='7a3b30'),'Carbonero',15.2,44.6,sea,2.9,haze=.34)
    bd.put(bd.ship(1.1,'tug',hull='c2412f'),'Remolcador',6.6,39.4,sea,2.9,haze=.2)
    # Aboño lies in the next cove, at the foot of the green hills.
    for x,h,s in ((-17.9,4.,1.5),(-16.4,3.5,1.2)):
        bd.put(bd.chimney(h,tone='d6d0c6',steam=s),'Aboño • chimenea %d'%round(-x),x,45.6,sea,haze=.36)


def reshape(name, place):
    """Move the foot of a painted range. place(u, low) returns its new depth below the horizon, or None to cut it."""
    import bmesh, bpy
    data = bpy.data.objects['Valley • '+name].data
    bm = bmesh.new()
    bm.from_mesh(data)
    away = []
    for v in bm.verts:
        d = S*v.co.x+C*v.co.y
        u, top = lens.see(C*v.co.x-S*v.co.y,d,v.co.z)
        low = place(u,top-skyline)
        if low is None:
            away.append(v)
        else:
            x, z = lens.at(u,skyline+low,d)
            v.co = xyz(x,d,z)
    bmesh.ops.delete(bm,geom=away,context='VERTS')
    bm.to_mesh(data)
    bm.free()


def coastline(tip, end):
    """A shore that slants down from the tip of a cape, for the sea that a tilt uncovers."""
    def place(u, low):
        t = (u-tip)/(end-tip)
        return None if t > 1. else max(low*(2.2 if low > 0. else 1.),.045*t if t > 0. else -1.)
    return place


def horizon_lines():
    """Green hills in the west, Cape Torres over the port and Cape Peñas running out into the bay."""
    bd.hills('Carreño',[(-28.,3.4),(-24.,3.7),(-20.6,3.2),(-17.,3.3),(-13.4,2.5),(-10.4,2.),(-7.6,1.5),(-5.,1.05),(-2.4,.8),(1.,.5),(4.,.2),(5.6,-.1)],
             150.,skyline,haze=.56,woods=('5d7a62','86986a'),detail=.7,seed=3)
    bd.hills('Monte Areo',[(-28.,2.),(-24.,2.3),(-21.,2.5),(-18.2,2.),(-15.6,1.55),(-13.,1.35),(-10.6,.95),(-8.,.75),(-5.6,.45),(-4.,.2),(-3.,-.1)],
             132.,skyline,haze=.4,woods=('48694c','7f9552'),detail=.8,seed=8,lights=(40,-22.,-5.))
    cape = bd.hills('Cabo Torres',[(-3.4,-.1),(-2.4,.3),(-1.2,.8),(.2,1.4),(1.6,1.8),(3.,1.95),(4.2,1.85),(5.,1.6),(5.6,1.2),(6.1,.62),(6.5,.2),(6.7,-.1)],
                    114.,skyline,haze=.28,woods=('55704c','869a56'),rugged=.5,detail=1.,seed=5)
    bd.mountains('Cabo Peñas',[(3.,.3),(6.,.62),(9.,.74),(12.,.66),(14.6,.5),(17.,.4),(19.,.26),(20.4,.12),(20.9,-.1)],
                 160.,skyline,haze=.6,rugged=.35,sky=.16,detail=.75,mist=.1,cover=('60766c','7d8f74'),treeline=.5)
    bd.put(bd.lighthouse(.6),'Faro de Torres',*cape.crest(5.3),haze=.24,paint=True)
    for u in (1.2,2.1,2.9):
        tank = bd.gasometer(.5,tone='efeae0')
        bd.put(tank,'Campa Torres • depósito %d'%round(10*u),*cape.crest(u),haze=.28,paint=True)
    reshape('Carreño',coastline(4.6,5.6))
    reshape('Monte Areo',coastline(-4.,-3.1))
    reshape('Cabo Torres',coastline(6.5,7.4))


def open_sea():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 146.
    (x,z), (y,_) = lens.at(-12.,skyline+.0008,d), lens.at(42.,skyline+.0008,d)
    tree = surface('Mar abierto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('596b89','757f96'),day=('8bb2ce','a0b6c3'),evening=('7191b1','8295a9'),dusk=('404a74','384976'),night=('0b3663','07305a'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    Frame('Valley • Mar abierto').face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],'Mar abierto')

# -------------------------------------------------------------------------------------------------

rng = Random(1934)
haze(['Teja','Teja vieja','Teja parda','Teja clara','Teja vieja clara','Teja parda clara','Cal','Estuco','Crema','Ocre','Rosa','Celeste','Verdoso',
      'Terracota','Gris','Mampostería','Almagre','Ladrillo','Ladrillo claro','Blanco','Piedra','Roca','Roca clara','Losa',
      'Muelle','Hormigón','Hormigón dorado','Zinc','Azul','Rojo','Verde','Naranja','Senda','Azotea',
      *('Tojo %d'%i for i in range(7))],11.,58.,.42)
group('09  •  Mar Cantábrico')
horizon_lines()
open_sea()
mar()
arena()
group('10  •  San Pedro')
land()
sea_wall()
church()
mark([world(iglesia,*p) for p in ((-3.5,0.),(3.5,0.),(3.5,11.5),(-3.5,11.5))],2.7)
floodlights()
group('11  •  Cimavilla')
headland(rng)
elogio(Frame('Elogio del Horizonte',*elogio_at,headland_z(*elogio_at)[0]-.02,-55.))
hilltop(rng)
cimavilla(rng)
lookout(rng)
club(rng)
group('12  •  El Muro')
seafront()
promenade(rng)
railing()
escalerona()
beach_stairs()
gardens(rng)
terraces(rng)
group('13  •  Playa de San Lorenzo')
cove(Random(3516))
beach(rng)
bay(rng)
group('14  •  Puerto y ciudad')
poniente()
plaza(rng)
marina(rng)
el_musel(rng)
city()
finish()
