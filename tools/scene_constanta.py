"""Constanța. The Casino on its terrace in the Black Sea, over the roofs of the old town, the Carol I mosque and the cathedral."""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14.5, 2.4
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
marea, zare = -1.2, 58.                         # the level of the sea, and how far away it ends
linia = lens.see(0.,zare,marea)[1]              # the horizon in the frame
# The camera looks south-east, 137 degrees. The front with the shell window faces north-north-west.
cazino = Frame('Cazinoul',.6,-1.6,0.,-16.)


# --- Materials -------------------------------------------------------------------------------

def zidarie(name, warm, cool, mortar, course, ways):
    """Coursed stone or brick. The blocks run along the horizontal direction ways."""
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
    body.inputs[0].default_value = .6
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


zidarie('Zid de mare','c4b799','9b8d70','776c56',.2,xyz(1.,.7,0.))
zidarie('Zid vechi','bfaa86','947f5f','726047',.12,xyz(1.,.8,0.))
zidarie('Cărămidă','b4623f','90482e','c5a286',.06,xyz(1.,.7,0.))
zidarie('Cărămidă galbenă','e3c48f','c9a066','b08c5c',.07,xyz(1.,.7,0.))
for name,tone,shade in (
        ('Stuc','f0e5cf','d6c7aa'), ('Ornament','fdf8ec','e9dfcb'), ('Umbră','4c453e','2d2925'),
        ('Var','ece3d1','c9bca3'), ('Crem','ead1a0','c6a76f'), ('Ocru','dcab5a','ad7c39'), ('Roz','dfa88d','b27a5e'), ('Albastru stins','a9c1cd','7b98a8'),
        ('Verzui','b9c6a4','8a9873'), ('Cărămiziu','c8805b','98563a'), ('Gri','c3beb3','958f85'), ('Nisip','dcc6a0','b39a70'), ('Vișiniu','a8493f','7b3029'),
        ('Piatră','d3c4a6','a39174'), ('Piatră deschisă','e6dcc5','c4b596'), ('Marmură','f1ece1','d3cabb'), ('Calcar roșcat','c79a72','9c6f4c'),
        ('Țiglă','c4674a','934a30'), ('Țiglă veche','ac5f46','79432f'), ('Țiglă brună','985a45','693c2e'),
        ('Țiglă deschisă','d07f5f','a1583e'), ('Țiglă veche deschisă','b9755a','854c37'), ('Țiglă brună deschisă','a87059','774a3a'),
        ('Tablă','9aa4a6','737d81'), ('Tablă roșie','94493a','6d3329'), ('Tablă verde','6f8f84','4d6a61'), ('Terasă','b9a892','8f7f6a'),
        ('Ardezie','5d6974','3f4852'), ('Ardezie deschisă','75818b','535e68'), ('Plumb','8b979c','657075'),
        ('Dale','dbcdb1','b7a585'), ('Dale gri','b3a996','8c8270'), ('Dale roșcate','c9a585','a27d5e'),
        ('Pavaj','a2968a','7a7066'), ('Asfalt','666770','4b4c55'), ('Bordură','d0c6b3','a59a86'),
        ('Alee','dccba6','b8a279'), ('Iarbă','7d9c50','567539'),
        ('Stâncă','a3988a','6f665b'), ('Stâncă udă','6e675e','4a453f'), ('Beton','c1baac','948c7e'), ('Chei','b5aa96','887d6b'),
        ('Lemn','91694a','60432e'), ('Scoarță','75604c','4d3e30')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Alb','fbf8f0'), ('Roșu','cb3429'), ('Albastru','2a62a6'), ('Azur','62a6cc'), ('Verde','2f8159'), ('Galben','f3bf3a'),
        ('Portocaliu','ea752c'), ('Bleumarin','25364f'),
        ('Trandafiriu','dc6a8b'), ('Lila','9d8fc4'), ('Turcoaz','3fb3ae'), ('Piele','dba078'),
        ('Piele smeadă','ae7450'), ('Piele albă','edbb98'), ('Păr','3a2a22'), ('Păr blond','a8804e'),
        ('Cauciuc','2a2a2e'), ('Ușă','5d3d2c'), ('Ușă verde','355a4a'), ('Pânză','f1e3c6'), ('Gri naval','b4bec4'), ('Gri naval închis','7f8a92')):
    surface(name,tone,.6)
surface('Fier','2e3335',.42,.4)
surface('Oțel','c3c9cb',.25,.7)
surface('Zinc patinat','596c80',.41,.49,('425571',(3.,5.,2.),.004))
surface('Falț','8091a3',.42,.46)
surface('Tâmplărie','372b31',.51,.14)
surface('Bronz','5f6f58',.42,.45)
surface('Aur','e2b13e',.3,.75)
surface('Marmură neagră','2a2829',.25,.1)
surface('Marchiză','b9cdd0',.16,.2)
surface('Felinar','ffd693',.32,glow=6.)
surface('Far','fff0c2',.3,glow=9.)
surface('Lumină roșie','ff3a2c',.32,glow=6.)
surface('Lumină verde','36e79a',.32,glow=5.)


def stralucire(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


geamuri = []
for i,(base,shade,tint,gain) in enumerate((
        ('43617a','263a4e','986549',.02), ('4d6172','2a3342','c78747',.05), ('3b5268','232b3b','ffc065',.6),
        ('3c4048','1d1e25','ffbe73',1.6), ('4a3f3a','241e22','ef9340',1.2), ('55504f','25242c','ffcb84',1.6))):
    geamuri.append('Geam %d'%i)
    surface(geamuri[-1],base,.24,.2,(shade,(6.,6.,2.),.001))
    stralucire(geamuri[-1],tint,gain,(.46,.02,.28,.9,1.))
# Panes of the great window: sea green, clear and honey, all lit from the hall behind.
vitralii = []
for i,(base,shade,tint,gain) in enumerate((
        ('3f7f8b','265663','ffb94f',1.3), ('5f9aa4','376e7a','fcd9a0',1.55), ('c08a3c','8c5c22','ff952c',1.34),
        ('2f6675','1c4551','ffa653',.84), ('7fb0b2','4b7f85','ffca76',1.18))):
    vitralii.append('Vitraliu %d'%i)
    surface(vitralii[-1],base,.2,.15,(shade,(5.,5.,5.),.001))
    stralucire(vitralii[-1],tint,gain,(.32,.03,.18,.85,1.))

for family,tones in (
        ('Tei',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Salcâm',('46602f','5a7638','71903f','8aa64c','a3ba5e','bccb76','d5dc98')),
        ('Pin',('24402f','305238','3f6441','50764a','648954','7c9c62','98b077')),
        ('Arbust',('3c5733','4f6d3a','648343','7c994f','96ac5f','b0bf74','c9cf8d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','e0668a','f2b63c','8d8fd0','f0e6d2')):
    foliage('Floare %d'%i,tone,(tone,(9.,9.,9.),.02))


def geam(rng, warm=False):
    return geamuri[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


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


def grow(loop, t):
    """Move every side of a convex outline outwards."""
    lines, out = sides(loop), []
    for i,(x,d) in enumerate(loop):
        (u,v,c), (p,q,e) = lines[i-1], lines[i]
        k = u*q-v*p
        out.append((((c-t)*q-(e-t)*v)/k,(u*(e-t)-p*(c-t))/k) if abs(k) > 1e-4 else (x-t*u,d-t*v))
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


def cut(loop, rng, gap, skew=.08):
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
    """Divide a quarter into houses, wall to wall, with a yard or a lane through the larger ones."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.75,1.6):
        return [loop]
    gap = rng.uniform(.4,.6) if size > 9.*plot else 0.
    return [house for part in cut(loop,rng,gap) for house in plots(part,rng,plot)]


def inside(loop, x, d, margin=0.):
    return all(u*x+v*d-c > -margin for u,v,c in sides(loop))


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
    return walk(fine,step)


def walk(fine, step):
    """Even samples along a polyline, as (x, d, heading)."""
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/max(n,1e-9)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1][:2],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


# --- The lie of the land ---------------------------------------------------------------------

# The sea wall from the left edge of the picture, and the cliff above the port on the right.
faleza = curve([(-40.,-22.6),(-33.,-18.4),(-26.,-14.2),(-20.,-10.7),(-14.5,-7.7),(-10.,-5.7),(-5.,-4.1),(0.,-3.3),(6.,-3.1),(11.,-3.3),(12.9,-3.8),(13.9,-5.)],.3)
front_x, front_d = np.array([p[0] for p in faleza]), np.array([p[1] for p in faleza])
front_c = np.array([cos(p[2]) for p in faleza])
cliff_d, cliff_x = (-78.,-58.,-45.,-30.,-18.,-10.,-5.), (19.8,18.6,17.4,16.1,15.1,14.5,13.9)


def inland(x, d):
    """Metres from the sea wall, counted across the promenade."""
    x = min(x,11.)
    return float((np.interp(x,front_x,front_d)-d)*np.interp(x,front_x,front_c))


def cliff(d):
    return float(np.interp(d,cliff_d,cliff_x))


def teren(x, d):
    """Flat along the sea, a green slope, and the old town on its plateau."""
    r = inland(x,d)
    return 1.5*ease((r-7.8)/10.5)+.45*ease((r-20.)/28.)


# The terrace of the casino stands out into the waves, a half circle on a straight foot.
arc = [world(cazino,8.7*cos(t),4.3+8.7*sin(t)) for t in [radians(180.-6.*i) for i in range(31)]]
stanga = [p for p in faleza if p[0] < arc[0][0]-.5]
dreapta = [p for p in faleza if p[0] > arc[-1][0]+.1]
terasa = [stanga[-1][:2],*arc,dreapta[0][:2]]
mal = walk([p[:2] for p in stanga]+arc+[p[:2] for p in dreapta],.25)       # the whole edge of the land


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def frustum(f, low, z0, up, z1, mat, lid=None):
    """Sloping sides between two outlines with equally many corners."""
    n = len(low)
    for i in range(n):
        j = (i+1)%n
        f.face([(*low[i],z0),(*low[j],z0),(*up[j],z1),(*up[i],z1)],mat)
    if lid:
        f.face([(*p,z1) for p in up],lid)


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
        f.face([(x,d,teren(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def rama(f, line, w, mat, depth=.05, proud=.004):
    """A moulding along the left side of a line of (x, z) points on a wall."""
    points, faces = [], []
    for i,(x,z) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        u, v = b[0]-a[0], b[1]-a[1]
        s = w/max(1e-5,hypot(u,v))
        points += [(x-v*s*e,-proud-k*depth,z+u*s*e) for e,k in ((0.,0.),(0.,1.),(1.,.72),(1.,0.))]
        if i:
            k = 4*(i-1)
            faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
    f.shape(points,faces,mat)


def arch(f, w, h, rise, frame, mat, glass=None, n=8, depth=.05):
    """An arched opening with a moulded frame, springing at h. The sill is at zero."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(line)],glass)
    if frame:
        rama(f,line,frame,mat,depth)


# --- The Black Sea ---------------------------------------------------------------------------

# The north breakwater leaves the shore beside the casino, runs out and bends south to the harbour mouth.
dig = curve([(12.2,-4.2),(11.6,1.),(10.4,6.),(9.1,12.),(8.4,19.),(8.3,26.5),(9.5,33.5),(12.6,39.6),(18.2,44.2),(25.,47.4),(33.,49.2)],.3)
dig_d, dig_x = np.array([p[1] for p in dig]), np.array([p[0] for p in dig])
wind = -.77, .64                 # where the waves come from: north-east to east, the viewer's left
bric = -5.63, 29.72, -11.      # Mircea, clearing the old harbour


def ashore(points, X, D):
    """Distance to a sampled shoreline, and how squarely it faces the waves."""
    px, pd, ph = np.array(points).T
    off, bare = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,8000):
        x, d = X.ravel()[k:k+8000,None], D.ravel()[k:k+8000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        u, v = x[:,0]-px[i], d[:,0]-pd[i]
        off[k:k+8000] = np.hypot(u,v)
        bare[k:k+8000] = np.clip(.3-np.sin(ph[i])*wind[0]+np.cos(ph[i])*wind[1],0.,1.)
    return off.reshape(X.shape), bare.reshape(X.shape)


breakers = ((.6,.06,1.,.4),(1.45,.09,1.,2.1),(2.6,.11,1.,4.4),(4.,.11,.9,.9),(5.9,.09,.55,3.3))


def mare():
    """Green water over the rocks, lines of surf round the terrace, bands of blue out to the horizon."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.14),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0d4b70')
    ramp.color_ramp.elements[1].color = color('1f78a2')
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
    for label,tone in (('Adânc','093a60'),('Vânt','6aa9c6'),('Mic','4fb5a9'),('Port','2c7484')):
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
    link(field('Soare'),path.inputs[1])
    link(field('Răsărit'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.4,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f5fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Spumă'),grain((3.4,3.4,1.),.2,.5)),lace.inputs[0])
    link(product(field('Spumă'),grain((11.,11.,1.),.28,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    rows = np.concatenate([np.linspace(-23.,-9.,30,endpoint=False),np.linspace(-9.,15.,135,endpoint=False),
                           15.+(zare-15.)*np.linspace(0.,1.,111)**1.18])
    t = np.linspace(0.,1.,237)
    t = (t+.42*np.sin(2*pi*t)/(2*pi))[:,None]
    reach = np.array([lens.reach(d)+4. for d in rows])
    X = -reach+2.*reach*t
    D = np.broadcast_to(rows,X.shape)
    wave_field('Marea Neagră',X,D)
    # The corner of the harbour under the cliff.
    X, D = np.meshgrid(np.linspace(14.,40.,30),np.linspace(-84.,-22.9,60),indexing='ij')
    wave_field('Marea Neagră • sub mal',X,D)


def wave_field(name, X, D):
    ni, nj = X.shape[0]-1, X.shape[1]-1
    off, bare = ashore(mal,X,D)
    mole, _ = ashore([p for p in dig if p[1] > -2.],X,D)
    harbour = np.clip((X-np.interp(D,dig_d,dig_x)-.2)/1.2,0.,1.)*(D < 49.)
    harbour = np.where((D < -3.) & (X > 13.),1.,harbour)
    open_water = 1.-harbour
    along = .8*X-.6*D
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    Z = (.011*np.sin(.8*X+3.3*D+roll)+.007*np.cos(.947*X-5.2*D+.67*roll))*(1.-.45*harbour)
    foam = np.zeros(X.shape)
    for r,h,share,phase in breakers:
        bend = min(r,4.)*(.16*np.sin(.5*along+phase)+.09*np.sin(1.13*along+2.3*phase)+.05*np.sin(2.4*along))
        q = off-r-bend
        whole = np.clip(.62+.8*np.sin(.71*along+1.7*phase)+.5*np.sin(1.57*along+phase),0.,1.)*bare*open_water     # how much of the crest has broken
        crest = np.where(q < 0.,np.exp(-(q/.15)**2),np.exp(-(q/.45)**2))
        Z += h*crest*(.4+.6*whole)*open_water*bare
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.08)/.17)**2),.72*np.exp(-np.maximum(0.,q)/.75)*(q > -.08)))
    # White water at the foot of the wall and along the breakwater.
    foam = np.maximum(foam,open_water*(.45+.55*bare)*np.exp(-(np.maximum(0.,off-.25)/(.42+.2*np.sin(1.9*along)))**2))
    foam = np.maximum(foam,.95*open_water*np.exp(-(np.maximum(0.,mole-.75)/(.34+.18*np.sin(1.7*D+1.)))**2))
    # A swell from the north-east, with crests that break here and there.
    s = wind[0]*X+wind[1]*D
    swell = np.sin(2.1*s+.7*np.sin(.19*X+.27*D)+1.1*np.sin(.83*along+.6*s)+.8*np.sin(1.9*along-.8*s))
    out_there = np.clip((np.minimum(off,mole)-3.)/5.,0.,1.)*open_water
    Z += .03*swell*out_there*np.clip((46.-D)/20.,0.,1.)
    caps = np.sin(3.1*along+2.3*np.sin(.71*s))*np.sin(1.03*along-2.3*s+1.)*np.sin(.61*along+.93*s+.4)
    foam = np.maximum(foam,.8*np.clip((swell-.74)/.2,0.,1.)*np.clip((caps-.36)/.24,0.,1.)*out_there*np.clip((40.-D)/16.,0.,1.))
    # Carry the bow wave and two lines of broken foam on the existing
    # water grid. This way the crests move with the sea at every tilt.
    x,d,angle=bric
    t=radians(angle)
    aft=2.36-(X-x)*cos(t)-(D-d)*sin(t)
    across=abs((X-x)*sin(t)-(D-d)*cos(t))
    track=np.clip(1.2-aft/12,0.,1.)*np.clip(aft*2,0.,1.)
    bow=across-(.372+.149*aft+.063*np.sin(2.49*aft))
    spray=np.exp(-(bow/.17)**2)*track*(.7+.29*swell)
    foam=np.maximum(foam,spray)
    Z+=.026*spray
    away = np.clip((D-4.)/40.,0.,1.)
    u = X*np.array([lens.scale(d) for d in D[0]])
    fields = {
        'Spumă':np.clip(foam,0.,1.),
        'Mic':np.clip(.82*np.exp(-np.maximum(0.,off-.3)/2.9)+.4*np.exp(-np.maximum(0.,mole-.6)/1.1),0.,1.)*open_water,
        'Port':.6*harbour,
        'Adânc':np.clip(.3+.85*np.sin(.34*D+.8*np.sin(.09*X+1.)+.05*X)*np.cos(.13*D+.04*X),0.,.92)*np.clip((D-3.)/14.,0.,1.),
        'Vânt':np.clip((.08+.56*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.08*away+.12*np.maximum(0.,swell)*out_there,0.,.66),
        **{label:np.exp(-((u-sun_at)/(.42+.034*np.maximum(0.,zare-D)))**2)*np.clip((D-6.)/16.,0.,1.)*open_water
           for label,sun_at in (('Soare',sunset),('Răsărit',sunrise))}}
    ob = grid_mesh(name,ni,nj,lambda i,j: xyz(X[i,j],D[i,j],marea+Z[i,j]),'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())


def larg():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 118.                                     # nearer than the hills, so they rise from behind it
    (x,z), (y,_) = lens.at(-42.,linia+.0008,d), lens.at(42.,linia+.0008,d)
    tree = surface('Larg','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('8a889e','928c9f'),day=('98bee0','9fc2dd'),evening=('90a3bc','99a6b9'),dusk=('605a85','665f88'),night=('1c3c70','203f72'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    Frame('Valley • Larg').face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],'Larg')


def tarmul_de_sud():
    """The low clay cliffs of Agigea and Eforie, far to the south behind the port."""
    bd.mountains('Eforie',[(9.,-2.6),(11.2,-.5),(12.6,.02),(14.4,.24),(16.6,.36),(19.,.44),(21.6,.5),(25.,.56),(30.,.6)],158.,linia,
                 haze=.52,rugged=.3,sky=.14,detail=.7,mist=.1,cover=('8b8f78','a99f80'),treeline=.5,seed=4)
    bd.hills('Agigea',[(12.,-2.6),(15.4,-.5),(16.6,.16),(18.2,.4),(20.,.56),(22.4,.66),(26.,.72),(30.,.74)],128.,linia,
             haze=.36,woods=('66785a','93946a'),detail=.8,seed=7,lights=(60,17.,30.))


# --- Sea wall, rocks and the ground ashore ---------------------------------------------------

quay = -.62


def maluri(rng):
    """The ground, the sea wall with its coping and the retaining wall over the port."""
    apex = int(np.argmax(front_d))
    def bank(i, j):
        d = -78.+(78.-3.12)*(j/96)**.8
        left = -47. if d < front_d[0] else float(np.interp(d,front_d[:apex+1],front_x[:apex+1]))
        right = min(cliff(d),float(np.interp(-d,-front_d[apex:],front_x[apex:])))
        x = left+(right-left)*i/64
        return xyz(x,d,teren(x,d)-.05)
    grid_mesh('Bank',64,96,bank,'Pavaj')
    f = Frame('Terasa Cazinoului')
    centre = world(cazino,0.,3.)
    foot = [beside(p,.24) for p in faleza if terasa[0][0] < p[0] < terasa[-1][0]]
    for p,q in zip(terasa+foot[::-1],terasa[1:]+foot[::-1]+terasa[:1]):
        f.face([(*centre,0.),(*q,0.),(*p,0.)],'Dale')
    f = Frame('Zidul falezei')
    profile = ((-.2,marea-.7),(-.03,-.17),(-.1,-.15),(-.1,.0),(-.05,.03),(.24,.03))      # batter, string course and coping
    for p,q in zip(mal,mal[1:]):
        if lens.see(*p[:2],0.)[0] < -25.:
            continue
        for (a,z),(b,y),mat in zip(profile,profile[1:],('Zid de mare','Piatră deschisă','Piatră deschisă','Piatră deschisă','Piatră deschisă')):
            f.face([(*beside(q,a),z),(*beside(p,a),z),(*beside(p,b),y),(*beside(q,b),y)],mat)
    f = Frame('Malul portului')
    ds = [-4.9-1.4*i for i in range(42)]
    for d,e in zip(ds,ds[1:]):
        x, y = cliff(d), cliff(e)
        top, low = teren(x,d)+.3, teren(y,e)+.3
        f.face([(x+.5,d,quay-.2),(y+.5,e,quay-.2),(y,e,low),(x,d,top)][::-1],'Zid vechi')
        f.face([(x,d,top),(y,e,low),(y-.22,e,low),(x-.22,d,top)][::-1],'Piatră')
        f.face([(x-.22,d,top),(y-.22,e,low),(y-.22,e,low-.5),(x-.22,d,top-.5)][::-1],'Zid vechi')
    # Rough blocks thrown against the wall, wet at the water line.
    f = Frame('Stânci sub faleză')
    for p in mal:
        x, d = p[:2]
        u, _ = lens.see(x,d,marea)
        round_terrace = hypot(x-world(cazino,0,4.3)[0],d-world(cazino,0,4.3)[1]) < 9.2
        if abs(u) > 23. or x > 11.2 or rng.random() > (.95 if round_terrace else .6):
            continue
        for _ in range(2 if round_terrace else 1):
            r = rng.uniform(.16,.4)
            a, b = beside(p,-rng.uniform(.25,1.15 if round_terrace else .8))
            z = marea+rng.uniform(-.1,.22)*(r/.3)
            mat = 'Stâncă' if z > marea+.05 else 'Stâncă udă'
            f.child(a,b,z,rng.uniform(0.,360.)).lump(0.,0.,0.,r*rng.uniform(.9,1.4),r,r*rng.uniform(.6,.9),mat,rng,n=6,bands=3)


def tetrapod(f, r, mat='Beton'):
    """Four blunt legs of concrete, as along every breakwater of this coast."""
    for x,d,z in ((0.,0.,1.),(.94,0.,-.33),(-.47,.82,-.33),(-.47,-.82,-.33)):
        f.tube((0.,0.,0.),(x*r,d*r,z*r),.36*r,mat,.24*r,n=5)


def digul(rng):
    """The north breakwater: a paved crest behind its parapet, armoured on the side of the open sea."""
    f = Frame('Digul de nord')
    out = [p for p in dig if p[1] > -3.2]
    slim_down = lambda d: float(np.interp(d,(4.,48.),(1.,.56)))          # everything shrinks a little faster than the lens does
    for p,q in zip(out,out[1:]):
        k, l = slim_down(p[1]), slim_down(q[1])
        for r0,r1,low,high,mat in ((-.62,.62,-.5,.6,'Beton'),(-.62,-.38,.6,.94,'Piatră')):
            a, b, c, e = beside(p,r0*k), beside(p,r1*k), beside(q,r1*l), beside(q,r0*l)
            z, y = (marea+high*k,marea+high*l)
            w, v = (marea+low,marea+low) if low < 0 else (marea+low*k,marea+low*l)
            f.face([(*a,z),(*b,z),(*c,y),(*e,y)],mat)
            f.face([(*b,w),(*c,v),(*c,y),(*b,z)],mat)
            f.face([(*e,v),(*a,w),(*a,z),(*e,y)],mat)
    lamps = Frame('Digul de nord • felinare')
    for p in out[14::9]:
        k = slim_down(p[1])
        g = lamps.child(*beside(p,-.28*k),marea+.6*k)
        g.tube((0.,0.,0.),(0.,0.,.95*k),.02*k,'Fier',n=4)
        g.lump(0.,0.,1.*k,.06*k,.06*k,.06*k,'Felinar',n=6,bands=3)
    folk = Frame('Digul de nord • pescari')
    for p in out[8:62:3]:
        if rng.random() < .75:
            om(folk.child(*beside(p,rng.uniform(-.1,.5)),marea+.6*slim_down(p[1]),rng.uniform(0.,360.)),rng,.4)
    g = Frame('Stabilopozi')
    for p in out:
        k = slim_down(p[1])
        for r in ((-.85,-1.2) if p[1] < 32. else (-.95,)):
            a, b = beside(p,(r+rng.uniform(-.1,.1))*k)
            tetrapod(g.child(a,b,marea+(.16*k if r > -1. else -.02),rng.uniform(0.,360.)),rng.uniform(.26,.34)*k,'Beton' if rng.random() < .7 else 'Stâncă')


# --- The Casino ------------------------------------------------------------------------------

soclu = .3                                       # the podium
hall, wing = 2.35, 6.                            # half the width of the great hall, and of the whole front


def mirrored(line):
    """A line of (x, z) points from the right to the middle, continued to the left."""
    return line+[(-x,z) for x,z in reversed(line) if x > 1e-6]


def scoica(f, r, foot, spring):
    """The great window: a scallop shell, its ribs fanning out from the sill to a round arch."""
    def at(a, s):
        u, w = cos(a), max(1e-6,sin(a))
        t = r/max(1e-6,abs(u))
        if foot+t*w > spring:
            b = w*(foot-spring)
            t = -b+sqrt(b*b-(foot-spring)**2+r*r)
        return s*t*u, foot+s*t*w
    n, m = 11, 4
    f.face([(*at(pi*i/44,1.)[:1],-.012,at(pi*i/44,1.)[1]) for i in range(45)],'Tâmplărie')
    for i in range(n):
        lobe = pi*(i+.5)/n
        half_a = pi*.5/n
        for k,(s0,s1) in enumerate(((.17,.43),(.47,.7),(.74,.95))):
            gap = .16 if k == 0 else .1
            low = [at(lobe+half_a*(1.-gap)*(2.*j/m-1.),s0) for j in range(m+1)]
            # Every lobe closes in a small arch of its own.
            up = [at(lobe+half_a*(1.-gap)*(2.*j/m-1.),s1-(.075 if k == 2 else .03)*(2.*j/m-1.)**2) for j in range(m+1)]
            mat = vitralii[2] if k == 0 else vitralii[(3,0)[i%2]] if k == 1 else vitralii[(1,4)[i%2]]
            f.face([(x,-.03,z) for x,z in low+up[::-1]],mat)
        if i:
            a = pi*i/n
            f.tube((at(a,.1)[0],-.035,at(a,.1)[1]),(at(a,.985)[0],-.035,at(a,.985)[1]),.016,'Tâmplărie',.024,n=5)
            x,z=at(a,.721)
            f.lump(x,-.069,z,.038,.024,.038,'Aur',n=6,bands=2)
    f.lump(0.,-.05,foot+.07,.2,.07,.16,'Ornament',n=10,bands=4)


def garland(f, x0, x1, z, sag, mat='Ornament', n=7, r=.034):
    for i in range(n):
        t = (i+.5)/n
        f.lump(x0+(x1-x0)*t,-.03,z-sag*4.*t*(1.-t),r*1.15,r*.8,r*(1.+.5*sin(pi*t)),mat,n=5,bands=2)


def urn(f, k=1.):
    lathe(f,[(0.,.09*k),(.05*k,.09*k),(.07*k,.04*k),(.14*k,.05*k),(.24*k,.12*k),(.31*k,.13*k),(.33*k,.09*k),(.4*k,.03*k)],'Ornament',8)


def balusters(f, a, b, z, h=.24, step=.15, mat='Ornament', piers=True):
    """A balustrade between two points of a plan."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.box(0.,0.,.025,n,.09,.05,mat)
    g.box(0.,0.,h-.02,n,.1,.045,mat)
    count = max(1,round(n/step))
    for i in range(count):
        x = n*((i+.5)/count-.5)
        g.tube((x,0.,.04),(x,0.,h-.03),.034,mat,.018,n=4)
    if piers:
        g.box(-n*.5,0.,h*.55,.12,.12,h*1.1,mat)


def fereastra(f, x, z, w, h, rise, rng, crown=True, warm=True):
    """A tall window under a basket arch, with a whiplash frame and a shell for a keystone."""
    g = f.child(x,0.,z)
    glass = geam(rng,warm)
    arch(g,w,h-rise,rise,.05,'Ornament',glass,n=8,depth=.045)
    panel(g,0.,-.02,h*.5,.03,h*.96,'Ornament')
    panel(g,0.,-.02,(h-rise)*.86,w*.96,.03,'Ornament')
    for s in (-1,1):
        panel(g,s*w*.27,-.018,h*.4,.014,h*.74,'Ornament')
    g.box(0.,-.05,-.03,w+.16,.1,.05,'Ornament')
    if crown:
        g.lump(0.,-.06,h+.05,.085,.04,.075,'Ornament',n=8,bands=3)
        for s in (-1,1):
            g.lump(s*.13,-.045,h+.015,.06,.03,.035,'Ornament',n=6,bands=2)


def volute_gable(f, w, z, rise, depth, mat='Stuc', n=9):
    """A small curved gable over an end bay."""
    line = [(w*.5,z),(w*.5,z+rise*.18)]+[(w*.5*(.86*cos(pi*.5*i/n)),z+rise*(.3+.7*sin(pi*.5*i/n))) for i in range(n+1)]
    f.prism(mirrored(line),0.,depth,mat)
    rama(f,mirrored(line)[::-1],.06,'Ornament',.07)


def nava(f):
    """The great hall, its shell window and the barrel of the restored zinc roof."""
    long = 8.7
    eave = 4.05
    crown = [(1.86,eave),(1.86,eave+.34),(1.76,eave+.66),(1.5,eave+.98),(1.1,eave+1.24),(.6,eave+1.41),(0.,eave+1.48)]
    line = mirrored(crown)
    for d,depth in ((-.5,.42),(long-.42,.42)):
        f.prism([(-hall,0.),(hall,0.),(hall,eave),*line,(-hall,eave)],d,depth,'Stuc')
    for s in (-1,1):
        g = f.child(s*hall,long*.5-.25,0.,90.*s)
        panel(g,0.,0.,eave*.5,long-.3,eave,'Stuc')
        g.box(0.,-.05,eave-.05,long-.5,.14,.12,'Ornament')
    # The roof follows the gable, half a hand lower.
    ribs = mirrored([(2.44,eave-.02),(2.36,eave+.22),(2.14,eave+.5),(1.8,eave+.78),
                     (1.36,eave+1.02),(.82,eave+1.2),(0.,eave+1.3)])
    # Fold the zinc itself into standing seams. Slender tubes on top of a
    # smooth barrel broke into little dark dots in the Android textures.
    sections = [(-.1,0.)]
    for k in range(21):
        d = -.1+(long-.3)*(k+.5)/21
        sections.extend(((d-.043,0.),(d-.012,.028),(d+.012,.028),(d+.043,0.)))
    sections.append((long-.4,0.))
    for (a,h),(b,k) in zip(sections,sections[1:]):
        points = [(x*(1+lift/2.44),d,z+lift) for x,z in ribs for d,lift in ((a,h),(b,k))]
        f.shape(points,[(i,i+1,i+3,i+2) for i in range(0,len(points)-2,2)],
                'Falț' if h or k else 'Zinc patinat')
    f.box(0.,long*.5-.2,eave+1.31,.14,long-.6,.05,'Plumb')
    for k in range(36):
        d = .1+.22*k
        f.tube((0.,d,eave+1.32),(0.,d,eave+1.32+(.2 if k%3 else .3)),.02,'Plumb',.004,n=4)
    for s in (-1,1):
        for d in (1.5,3.3,5.1,6.9):
            g = f.child(s*2.12,d,eave+.2,90.*s)
            g.prism([(-.24,0.),(.24,0.),(.24,.2),(.17,.36),(0.,.43),(-.17,.36),(-.24,.2)],-.06,.6,'Plumb')
            g = g.child(0.,-.07)
            arch(g.child(0.,0.,.06),.28,.12,.13,.055,'Ornament',geamuri[4],n=8,depth=.04)

    g = f.child(0.,-.5)
    r, foot, spring = 1.5, 1.82, 2.72
    scoica(g,r,foot,spring)
    ring = [(-r,foot)]+[(-r*cos(pi*i/24),spring+r*sin(pi*i/24)) for i in range(25)]+[(r,foot)]
    rama(g,ring,.2,'Ornament',.17)
    rama(g,[(x*1.15,spring+(z-spring)*1.15 if z > spring else z) for x,z in ring],.07,'Stuc',.1)
    # Shells and bunches of weed ride on the arch, a cartouche crowns it.
    for i in range(1,12):
        a = pi*i/12
        if i != 6:
            g.lump(-1.62*cos(a),-.19,spring+1.62*sin(a),.09,.05,.09,'Ornament',n=7,bands=3)
    c = g.child(0.,0.,spring+1.78)
    c.lump(0.,-.14,.1,.27,.12,.36,'Ornament',n=10,bands=5)
    c.lump(0.,-.23,.12,.15,.06,.22,'Stuc',n=9,bands=4)
    for s in (-1,1):
        c.lump(s*.34,-.12,.02,.19,.08,.12,'Ornament',n=8,bands=3)
        c.lump(s*.56,-.1,-.12,.13,.06,.09,'Ornament',n=7,bands=3)
        garland(g,s*.55,s*1.35,eave+.78,.12)
    rama(g,line[::-1],.1,'Ornament',.12)
    rama(g,[(x*.93,eave+(z-eave)*.9) for x,z in line[::-1]],.035,'Ornament',.05)
    # Fluted pylons end in tall sculpted finials.
    for s in (-1,1):
        p = g.child(s*2.12,-.02)
        p.box(0.,.12,2.2,.5,.42,4.4,'Stuc')
        p.box(0.,.1,.42,.58,.5,.24,'Ornament')
        for x in (-.13,0.,.13):
            p.box(x,-.1,2.35,.07,.05,2.9,'Ornament')
        for z,w in ((4.0,.6),(4.4,.66),(1.62,.56)):
            p.box(0.,.12,z,w,w-.06,.09,'Ornament')
        lathe(p.child(0.,.12,4.44),[(0.,.26),(.12,.24),(.2,.15),(.34,.19),(.52,.23),(.62,.17),(.74,.08),(.96,.02)],'Ornament',10)
        p.lump(0.,-.14,3.72,.17,.07,.2,'Ornament',n=9,bands=4)
        for z in (3.42,3.2,3.02):
            p.lump(0.,-.13,z,.1,.05,.09,'Ornament',n=6,bands=2)
    # Three doors below a balcony and a fan of glass.
    for x in (-.98,0.,.98):
        arch(g.child(x,0.,soclu),.66,.78,.24,.06,'Ornament',geamuri[3 if x else 4],n=9,depth=.06)
        for s in (-1,0,1):
            panel(g,x+.3*s,-.02,soclu+.42,.045,.84,'Lemn')
        for z in (.05,.36,.8):
            panel(g,x,-.022,soclu+z,.64,.05 if z < .5 else .03,'Lemn')
    g.box(0.,-.2,1.66,3.5,.5,.1,'Ornament')
    for i in range(15):
        x = 1.6*(i/7.-1.)
        g.tube((x,-.42,1.7),(x*.985,-.46,1.98),.012,'Fier',n=3)
    g.box(0.,-.45,1.98,3.3,.035,.03,'Fier')
    n = 14
    edge = [(1.72*cos(pi+pi*i/n),-.44-1.02*abs(sin(pi*i/n))**.8,1.42) for i in range(n+1)]
    for p,q in zip(edge,edge[1:]):
        g.face([p,q,(0.,-.42,1.6)],'Marchiză')
        g.tube(p,(0.,-.42,1.61),.012,'Fier',n=3)
        g.tube(p,q,.03,'Fier',n=4)
        g.box((p[0]+q[0])*.5,(p[1]+q[1])*.5,1.35,.05,.03,.1,'Marchiză')
    for s in (-1,1):
        g.tube((s*1.1,-1.1,1.45),(s*1.05,-.06,2.02),.011,'Fier',n=3)
    f.light('Cazinou • marchiză',(0.,-1.05,1.24),22.,.16,'ffd49a')


def aripa(f, s, rng):
    """A wing of two tall floors and a mansard. The round pavilion takes the outer bay on the left."""
    x0, x1, d0, d1, top = hall-.05, wing, .3, 6.9, 3.12
    lo, hi = sorted((s*x0,s*x1))
    loop = [(lo,d0),(hi,d0),(hi,d1),(lo,d1)]
    prism(f,loop,0.,top,'Stuc')
    def ledge(z, out, h, mat='Ornament'):
        a, b = (lo-out,hi) if s < 0 else (lo,hi+out)
        prism(f,[(a,d0-out),(b,d0-out),(b,d1),(a,d1)],z-h*.5,z+h*.5,mat)
    ledge(.36,.09,.14)
    ledge(1.56,.06,.08)
    ledge(top-.36,.04,.05)
    ledge(top-.02,.14,.1)
    # Double standing seams around the hips of the mansard.
    a, b = (.32,.0) if s < 0 else (.0,.32)
    low = [(lo+a,d0+.32),(hi-b,d0+.32),(hi-b,d1),(lo+a,d1)]
    a, b = (.62,.0) if s < 0 else (.0,.62)
    mid = [(lo+a,d0+.62),(hi-b,d0+.62),(hi-b,d1),(lo+a,d1)]
    a, b = (1.3,.0) if s < 0 else (.0,1.3)
    up = [(lo+a,d0+1.3),(hi-b,d0+1.3),(hi-b,d1),(lo+a,d1)]
    frustum(f,low,top+.02,mid,top+.7,'Zinc patinat')
    frustum(f,mid,top+.7,up,top+.98,'Zinc patinat','Plumb')
    for i in (0,1 if s>0 else 3):
        j=(i+1)%4
        bays=max(3,round(hypot(low[i][0]-low[j][0],low[i][1]-low[j][1])/.273))
        for k in range(1,bays):
            t=k/bays
            f.line([((1-t)*row[i][0]+t*row[j][0],(1-t)*row[i][1]+t*row[j][1],top+h)
                    for row,h in ((low,.036),(mid,.719),(up,.993))],.013,'Falț',n=4)
    for (p,q) in zip(mid[:3],mid[1:3]+mid[3:4]):
        f.tube((*p,top+.71),(*q,top+.71),.03,'Plumb',n=4)
    f.box((lo+hi)*.5,(d0+d1)*.5+.8,top+1.1,.7,2.2,.26,'Marchiză')
    faces = [(f.child((lo+hi)*.5,d0),hi-lo,3) if s > 0 else (f.child(-3.42,d0),2.25,2),(f.child(s*x1,(d0+d1)*.5,0.,90.*s),d1-d0,5)]
    for k,(g,w,bays) in enumerate(faces):
        for i in range(bays+1):
            x = w*(i/bays-.5)
            x += .1 if i == 0 else -.1 if i == bays else 0.
            g.box(x,-.03,1.6,.2,.09,top-.4,'Stuc')
            g.box(x,-.05,top-.2,.24,.12,.22,'Ornament')
            g.lump(x,-.12,top-.42,.075,.04,.13,'Ornament',n=6,bands=3)
            urn(g.child(x,-.02,top+.3),.8)
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            width = min(.78,w/bays*.62)
            fereastra(g,x,.52,width,.92,.12,rng,False)
            fereastra(g,x,1.74,width,.98,.26,rng)
            garland(g,x-width*.42,x+width*.42,top-.14,.07,n=6,r=.028)
            h = g.child(x,.34,top+.12)
            if not k or i%2 == 0:
                h.prism([(-.2,0.),(.2,0.),(.2,.2),(.14,.33),(0.,.39),(-.14,.33),(-.2,.2)],0.,.5,'Plumb')
                arch(h.child(0.,-.002,.05),.22,.13,.11,.05,'Ornament',geamuri[4],n=7,depth=.03)
            if i == bays//2 or bays > 3 and i%2 == 0:
                g.box(x,-.16,1.66,width+.22,.32,.05,'Ornament')
                for j in range(7):
                    q = (width+.16)*(j/6.-.5)
                    g.tube((x+q,-.29,1.68),(x+q*1.05,-.32,1.92),.011,'Fier',n=3)
                g.box(x,-.32,1.92,width+.24,.025,.022,'Fier')
        balusters(g,(-w*.5,-.03),(w*.5,-.03),top+.02,.26,.17,piers=False)


def rotonda(f, rng):
    """The round pavilion at the seaward corner, under a ribbed zinc dome."""
    g = f.child(-wing,1.35)
    r, top, n = 1.42, 3.2, 20
    lathe(g,[(0.,r+.06),(.42,r+.06),(.44,r)],'Ornament',n,lid=False)
    lathe(g,[(.4,r),(top,r)],'Stuc',n,lid=False)
    for z,out,h in ((1.56,.06,.08),(top-.34,.04,.05),(top,.15,.1)):
        lathe(g,[(z-h*.5,r),(z-h*.5,r+out),(z+h*.5,r+out),(z+h*.5,r-.1)],'Ornament',n,lid=False)
    lathe(g,[(top+.04,r+.02),(top+.26,r+.0),(top+.62,r*.9),(top+.92,r*.7),(top+1.14,r*.42),(top+1.24,r*.2)],'Zinc patinat',n)
    for h,q in ((.21,1.009),(.47,.953),(.712,.851),(.926,.704)):
        lathe(g,[(top+h-.012,r*q),(top+h+.013,r*q)],'Plumb',n,lid=False)
    for i in range(n):
        a = 2*pi*(i+.5)/n
        rib = (top+.05,r+.04), (top+.27,r+.02), (top+.63,r*.9+.02), (top+.93,r*.7+.02), (top+1.15,r*.42+.02)
        g.line([(q*cos(a),q*sin(a),z) for z,q in rib],.016,'Falț',n=4)
    lathe(g,[(top+1.2,.34),(top+1.27,.34),(top+1.27,.22),(top+1.55,.2),(top+1.6,.28),(top+1.72,.14),(top+1.95,.02)],'Plumb',10)
    for i in range(7):
        h = g.child(0.,0.,0.,139.+26.*i+90.).child(0.,-r*cos(pi/n)-.012)
        fereastra(h,0.,.52,.5,.92,.1,rng,False)
        fereastra(h,0.,1.74,.5,.98,.24,rng)
    for i in range(8):
        a = radians(126.+26.*i)
        g.lump((r+.05)*cos(a),(r+.05)*sin(a),top-.5,.07,.07,.2,'Ornament',n=6,bands=3)


def cazinoul(rng):
    f = cazino
    # Podium and the round steps before the doors.
    prism(f,[(-wing-.3,-.1),(wing+.3,-.1),(wing+.3,9.9),(-wing-.3,9.9)],0.,soclu,'Piatră deschisă')
    for k in range(4):
        r = 2.9-.24*k
        loop = [(r*cos(pi+pi*i/18),-.4-(1.75-.3*k)*abs(sin(pi*i/18))**.75) for i in range(19)]
        prism(f,loop,.0,.075*(k+1),'Marmură')
    nava(f)
    for s in (-1,1):
        aripa(f,s,rng)
    rotonda(f,rng)
    # The end bay on the right lifts its cornice in a curved gable.
    g = f.child(wing-.62,.28)
    volute_gable(g.child(0.,-.02),1.24,3.1,.92,.3)
    arch(g.child(0.,-.03,3.32),.42,.12,.2,.06,'Ornament',geamuri[4],n=9,depth=.05)
    # Towards the sea the restaurant hall, five plain windows below a roof terrace.
    prism(f,[(-5.3,6.9),(5.3,6.9),(5.3,9.6),(-5.3,9.6)],0.,2.3,'Stuc','Dale')
    back = f.child(0.,9.6,0.,180.)
    for i in range(5):
        x = 8.8*((i+.5)/5-.5)
        panel(back,x,-.012,1.2,1.36,1.32,'Ornament')
        for j in (-1,0,1):
            panel(back,x+.42*j,-.02,1.2,.38,1.2,geamuri[5 if j else 3])
    for a,b in (((-5.2,9.5),(5.2,9.5)),((5.2,9.5),(5.2,7.)),((-5.2,7.),(-5.2,9.5))):
        balusters(f,a,b,2.3)
    for s in (-1,1):
        h = f.child(s*5.3,8.25,0.,90.*s)
        for x in (-.7,.7):
            fereastra(h,x,.52,.8,1.3,.05,rng,False)


def proiectoare():
    """Floodlights at the foot of the walls and lamps behind the glass."""
    f = cazino
    for s in (-1,1):
        f.light('Cazinou • pilon',(s*2.3,-2.2,.3),30.,.3,'ffdcae',(s*1.6,-.4,3.6))
        f.light('Cazinou • aripă',(s*4.2,-1.7,.2),30.,.3,'ffd7a4',(s*4.2,.3,2.2))
    f.light('Cazinou • scoica',(0.,-3.6,.4),34.,.3,'ffe0b4',(0.,-.4,4.2))
    f.light('Cazinou • rotondă',(-8.3,-.4,.2),28.,.3,'ffd7a4',(-6.4,1.2,2.4))
    f.light('Cazinou • capăt',(wing+2.,2.6,.2),26.,.3,'ffd7a4',(wing,3.4,2.))
    f.light('Cazinou • acoperiș',(4.1,1.9,5.5),16.,.3,'ffe6c4',(.9,3.4,5.))


# --- What hides what -------------------------------------------------------------------------

grid, west_end, south_end = .2, -40., -82.
roofs = np.full((400,470),-9.)
taken = []                                       # plots that the houses leave free


def mark(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(399,int((v-west_end)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(469,int((v-south_end)/grid))) for v in (min(ds),max(ds))]
    x = west_end+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south_end+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def height(x, d):
    i, j = int((x-west_end)/grid), int((d-south_end)/grid)
    return roofs[i,j] if 0 <= i < 400 and 0 <= j < 470 else -9.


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


def rect(f, x0, x1, d0, d1):
    return [world(f,*p) for p in ((x0,d0),(x1,d0),(x1,d1),(x0,d1))]


# --- Roofs -----------------------------------------------------------------------------------

def roof(f, loop, z, slope, gables=(), mat='Țiglă', over=.08, step=.13, rows=True):
    """A tiled or a sheet metal roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    lines = sides(loop)
    crest = mat+' deschisă' if mat.startswith('Țiglă') else 'Plumb' if mat == 'Ardezie' else mat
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
                f.tube((*a,z+slope*(u*a[0]+v*a[1]-c)+.01),(*b,z+slope*(u*b[0]+v*b[1]-c)+.01),.028,crest,n=4)
        if not rows:
            continue
        along = [x*v-d*u for x,d in part]
        low, high = min(along), max(along)
        n = max(1,round((high-low)/step))
        w = (.3 if mat.startswith('Țiglă') else .07)*(high-low)/n
        for k in range(n):
            s, ts = low+(high-low)*(k+.5)/n, []
            for (a,b),(c1,e) in rims:
                p, q = a*v-b*u-s, c1*v-e*u-s
                if p*q < 0:
                    k1 = p/(p-q)
                    ts.append(u*(a+k1*(c1-a))+v*(b+k1*(e-b))-c)
            if len(ts) > 1 and max(ts)-min(ts) > .12:
                strip = [(v*(s+o)+u*(t+c),v*(t+c)-u*(s+o),z+slope*t+l) for t in (min(ts),max(ts)-.03) for o,l in ((-w,0.),(0.,.026),(w,0.))]
                f.shape(strip,[(0,1,4,3),(1,2,5,4),(0,2,1)],crest if k%3 else mat)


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


# --- The mosque, the cathedral and Ovid's square ---------------------------------------------

moschee = Frame('Marea Moschee Carol I',-4.9,-29.6,teren(-4.9,-28.)-.05,-17.)


def minaret(f):
    """Forty-seven metres in banded stone: an octagonal foot, a tapering round shaft, the balcony and a slim lantern."""
    lathe(f,[(0.,.66),(.16,.66),(.18,.58),(1.75,.56),(1.79,.63),(1.9,.63),(1.94,.56),(2.3,.47)],'Piatră deschisă',8)
    for k in range(3):
        lathe(f,[(.42+.42*k,.584),(.6+.42*k,.581)],'Calcar roșcat',8,lid=False)
    r0, r1, z0, z1, n = .44,.345,2.3,6.75,15
    for i in range(n):
        a, b = i/n, (i+1)/n
        lathe(f,[(z0+(z1-z0)*a,r0+(r1-r0)*a),(z0+(z1-z0)*b,r0+(r1-r0)*b)],'Calcar roșcat' if i%2 else 'Piatră deschisă',18,lid=False)
    for a in (0.,90.,180.,270.):
        for z in (3.2,4.5,5.8):
            panel(f.child(0.,0.,0.,a+20.).child(0.,-(r0-(r0-r1)*(z-z0)/(z1-z0))-.004),0.,0.,z,.07,.24,'Umbră')
    # Honeycomb corbels carry the balcony.
    for i,(r,z) in enumerate(((.4,6.72),(.47,6.82),(.54,6.92),(.61,7.02))):
        lathe(f,[(z,r-.05),(z+.07,r),(z+.1,r)],'Marmură' if i%2 else 'Piatră deschisă',16)
    for i in range(16):
        a = 2*pi*i/16
        f.box(.59*cos(a),.59*sin(a),7.25,.035,.035,.24,'Marmură')
    lathe(f,[(7.34,.575),(7.34,.62),(7.38,.62),(7.38,.575)],'Marmură',16,lid=False)
    for i in range(6):
        lathe(f,[(7.1+.24*i,.255),(7.34+.24*i,.25)],'Calcar roșcat' if i%2 else 'Piatră deschisă',14,lid=False)
    panel(f.child(0.,-.258),0.,0.,7.36,.16,.4,'Ușă')
    lathe(f,[(8.52,.25),(8.56,.33),(8.63,.33),(8.65,.26),(8.8,.26),(8.95,.22),(9.12,.12),(9.24,.035)],'Tablă verde',14)
    f.tube((0.,0.,9.2),(0.,0.,9.5),.022,'Aur',.012,n=5)
    f.line([(.06*cos(radians(30.*i-240.)),0.,9.6+.06*sin(radians(30.*i-240.))) for i in range(11)],.013,'Aur',n=4)


def geamia():
    f = moschee
    w, l, h = 4.1, 4.3, 2.35
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    bands = 11
    for k in range(bands):
        prism(f,loop,h*k/bands,h*(k+1)/bands,'Calcar roșcat' if k%2 else 'Piatră deschisă','Terasă')
    prism(f,grow(loop,.07),h-.04,h+.08,'Marmură','Terasă')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        g, n = wall(f,a,b,h+.08)
        count = int(n/.3)
        for i in range(count):
            x = n*((i+.5)/count-.5)
            g.prism([(x-.1,0.),(x+.1,0.),(x+.1,.13),(x,.25),(x-.1,.13)],-.03,.09,'Piatră deschisă')
    # The dome on its drum, four small ones at the corners.
    c = f.child(0.,l*.5,h)
    lathe(c,[(0.,1.46),(.14,1.46),(.16,1.34),(.62,1.34),(.66,1.44),(.74,1.44)],'Piatră deschisă',16)
    for i in range(16):
        arch(c.child(0.,0.,.2,22.5*i).child(0.,-1.34*cos(pi/16)-.004),.2,.2,.1,.03,'Marmură',geamuri[3+i%2],n=6,depth=.02)
    lathe(c,[(.74,1.37),(.95,1.36),(1.3,1.24),(1.62,.98),(1.85,.64),(1.97,.3),(2.01,.06)],'Plumb',24)
    for i in range(12):
        a = 2*pi*i/12
        c.line([(r*cos(a),r*sin(a),z+.012) for z,r in ((.95,1.36),(1.3,1.24),(1.62,.98),(1.85,.64),(2.,.1))],.017,'Tablă',n=3)
    c.tube((0.,0.,1.98),(0.,0.,2.36),.035,'Aur',.012,n=6)
    c.line([(.08*cos(radians(30.*i-240.)),0.,2.46+.08*sin(radians(30.*i-240.))) for i in range(11)],.017,'Aur',n=4)
    for x in (-1.62,1.62):
        for d in (.44,l-.44):
            lathe(f.child(x,d,h+.06),[(0.,.32),(.18,.32),(.2,.3),(.34,.26),(.46,.15),(.52,.02)],'Plumb',12)
    # Portal of Dobrogea stone with the black door.
    g = f.child(.35,-.02)
    g.prism([(-.86,0.),(.86,0.),(.86,2.86),(.66,2.96),(0.,3.2),(-.66,2.96),(-.86,2.86)],-.34,.36,'Marmură')
    arch(g.child(0.,-.345),1.,1.35,.62,.12,'Piatră deschisă','Marmură neagră',n=12,depth=.05)
    for i in range(3):
        rama(g.child(0.,-.35),[(-.72+.06*i,.0),(-.72+.06*i,2.4-.06*i),(.72-.06*i,2.4-.06*i),(.72-.06*i,0.)],.02,'Calcar roșcat',.03)
    arch(g.child(0.,-.362),.44,.8,.2,.035,'Aur','Ușă',n=8,depth=.02)
    for z in (2.56,2.68):
        g.box(0.,-.36,z,1.3,.05,.05,'Calcar roșcat')
    faces = [(f.child(-1.34,0.),1),(f.child(1.62,0.),1),(f.child(-w*.5,l*.5,0.,-90.),3),(f.child(w*.5,l*.5,0.,90.),3)]
    for g,count in faces:
        for i in range(count):
            x = 1.25*(i-(count-1)*.5)
            for s in (-1,1):
                arch(g.child(x+s*.17,-.002,.75),.24,.72,.14,.04,'Marmură',geamuri[3],n=7,depth=.03)
            g.lump(x,-.02,1.86,.1,.03,.1,'Marmură',n=8,bands=3)
    # The walled court with its arcade and plane tree.
    yard = [(-2.6,-3.1),(2.9,-3.1),(2.9,-.02),(-2.6,-.02)]
    prism(f,yard,.0,.09,'Dale')
    for a,b in ((yard[0],(-.35,-3.1)),((1.05,-3.1),yard[1]),(yard[1],yard[2]),(yard[3],yard[0])):
        g, n = wall(f,a,b,.08)
        g.box(0.,0.,.3,n,.14,.6,'Zid vechi')
        g.box(0.,0.,.63,n+.04,.2,.07,'Piatră deschisă')
    for x in (-.35,1.05):
        f.box(x,-3.1,.6,.24,.24,1.05,'Piatră deschisă')
        lathe(f.child(x,-3.1,1.12),[(0.,.17),(.06,.17),(.2,.02)],'Tablă verde',8)
    lathe(f.child(-1.3,-1.5,.09),[(0.,.42),(.2,.42),(.2,.36),(.24,.36)],'Marmură',8)
    f.tube((-1.3,-1.5,.2),(-1.3,-1.5,.62),.09,'Marmură',.05,n=8)
    minaret(f.child(-1.98,-.62,.0))
    taken.append(rect(f,-3.,3.1,-3.4,l+.4))
    mark(rect(f,-w*.5,w*.5,0.,l),f.origin.z+h+1.2)
    f.light('Minaret • jos',(-2.2,-2.6,.75),52.,.25,'ffd49a',(-2.,-.7,4.6))
    f.light('Minaret • balcon',(-1.2,-1.5,6.9),12.,.12,'ffdca8',(-1.95,-.66,8.2))
    f.light('Moschee • portal',(.7,-2.7,.75),34.,.25,'ffd49a',(.35,-.2,2.))
    f.light('Moschee • cupolă',(1.5,-.5,3.6),26.,.2,'ffdca8',(.2,1.9,3.9))


catedrala_at = 9.7, -23.4
catedrala = Frame('Catedrala Sfinții Petru și Pavel',*catedrala_at,teren(*catedrala_at)-.05,40.)


def turla(f, r, h, cap, n=8):
    """A drum with slender windows below a metal dome and its cross."""
    lathe(f,[(0.,r*1.12),(.1,r*1.12),(.1,r),(h,r),(h+.03,r*1.12),(h+.12,r*1.12)],'Cărămidă galbenă',n)
    for z in (.32,.62,.92):
        if z < h-.2:
            lathe(f,[(h*z,r+.008),(h*z+.06,r+.008)],'Cărămidă',n,lid=False)
    for i in range(n):
        arch(f.child(0.,0.,h*.2,360.*(i+.5*(n%2))/n).child(0.,-r*cos(pi/n)-.006),r*.36,h*.4,r*.18,r*.07,'Piatră deschisă',geamuri[3+i%2],n=6,depth=.025)
    lathe(f,[(h+.12,r*1.05),(h+.12+cap*.3,r*1.02),(h+.12+cap*.62,r*.78),(h+.12+cap*.86,r*.42),(h+.12+cap,r*.1)],'Tablă verde',16)
    z = h+.1+cap
    f.lump(0.,0.,z+.05,.05,.05,.05,'Aur',n=6,bands=3)
    f.box(0.,0.,z+.28,.03,.03,.4,'Aur')
    f.box(0.,0.,z+.34,.2,.03,.03,'Aur')


def catedrala_noua():
    """Brick in cream and red bands, a trefoil plan, the tall dome over the crossing and two belfries at the front."""
    f = catedrala
    w, l, h = 1.55, 6.2, 2.7
    body = [(-w,0.),(w,0.),(w,l),(-w,l)]
    def banded(loop, top):
        prism(f,grow(loop,.05),0.,.3,'Piatră')
        n = 8
        for k in range(n):
            z, y = .3+(top-.3)*k/n, .3+(top-.3)*(k+1)/n
            prism(f,loop,z,y-.075,'Cărămidă galbenă')
            prism(f,loop,y-.075,y,'Cărămidă')
        prism(f,grow(loop,.08),top-.05,top+.06,'Piatră deschisă')
    banded(body,h)
    roof(f,body,h+.06,.42,{0,2},'Tablă verde',over=.08,step=.3)
    for a,b in ((body[0],body[1]),(body[2],body[3])):
        f.face([(*a,h),(*b,h),((a[0]+b[0])*.5,a[1],h+.06+.42*w)],'Cărămidă galbenă')
    # Round arms to the north and the south, and the apse.
    for x,d,a0 in ((-w,3.9,90.),(w,3.9,-90.),(0.,l,0.)):
        n, r = 9, 1.12
        loop = [(x+r*cos(radians(a0+180.*i/n)),d+r*sin(radians(a0+180.*i/n))) for i in range(n+1)]
        banded(loop,2.3)
        mid = middle([loop[0],loop[-1]])
        for p,q in zip(loop,loop[1:]):
            f.face([(*p,2.36),(*q,2.36),(*mid,2.84)],'Tablă verde')
            g, n1 = wall(f,p,q)
            if facing(world(f,*p),world(f,*q)) > .1:
                arch(g.child(0.,-.004,.82),n1*.46,.62,n1*.23,.035,'Piatră deschisă',geamuri[3],n=6,depth=.025)
    turla(f.child(0.,3.9,h+.1),1.1,1.1,1.02,12)
    # The front: a porch on marble columns between two belfries.
    for s in (-1,1):
        g = f.child(s*1.42,.24)
        box = [(-.46,-.46),(.46,-.46),(.46,.46),(-.46,.46)]
        n = 9
        for k in range(n):
            prism(g,box,3.1*k/n,3.1*(k+1)/n-.07,'Cărămidă galbenă')
            prism(g,box,3.1*(k+1)/n-.07,3.1*(k+1)/n,'Cărămidă')
        prism(g,grow(box,.08),3.08,3.2,'Piatră deschisă')
        for a in (0.,90.,-90.):
            k = g.child(0.,0.,0.,a).child(0.,-.465)
            arch(k.child(0.,0.,1.7),.3,.62,.15,.04,'Piatră deschisă',geamuri[3],n=7,depth=.03)
            arch(k.child(0.,0.,.6),.26,.42,.13,.04,'Piatră deschisă',geamuri[1],n=7,depth=.03)
        turla(g.child(0.,0.,3.2),.42,.78,.5)
    for x in (-.78,-.27,.27,.78):
        lathe(f.child(x,-.66,.16),[(0.,.1),(.08,.1),(.1,.065),(1.06,.055),(1.14,.1),(1.22,.1)],'Marmură',8)
    f.box(0.,-.38,.08,2.3,1.,.16,'Piatră deschisă')
    f.box(0.,-.72,.03,2.7,1.5,.08,'Piatră deschisă')
    for i in range(3):
        arch(f.child(-.525+.525*i,-.7,1.36),.42,.0,.2,.07,'Piatră deschisă',None,n=8,depth=.03)
    f.box(0.,-.4,1.76,1.9,.74,.24,'Cărămidă galbenă')
    f.prism([(-1.,1.88),(1.,1.88),(0.,2.36)],-.8,.8,'Cărămidă galbenă')
    f.shape([(-1.1,-.86,1.84),(0.,-.86,2.42),(1.1,-.86,1.84),(-1.1,.0,1.84),(0.,.0,2.42),(1.1,.0,1.84)],[(0,1,4,3),(1,2,5,4)],'Tablă verde')
    for x in (-.52,0.,.52):
        arch(f.child(x,-.005,.16),.34,.7,.17,.04,'Piatră deschisă',geamuri[5 if x == 0. else 4],n=7,depth=.02)
    for s in (-1,1):
        g = f.child(s*w,1.75,0.,90.*s)
        for x in (-.55,.55):
            for z,q in ((.62,.6),(1.6,.5)):
                arch(g.child(x,-.004,z),.28,q,.14,.04,'Piatră deschisă',geamuri[3+(x>0)],n=7,depth=.03)
    taken.append(rect(f,-3.2,3.2,-2.6,l+1.6))
    mark(rect(f,-w-.6,w+.6,0.,l+1.),f.origin.z+h+.3)
    f.light('Catedrală • fațadă',(-1.4,-3.2,.3),30.,.3,'ffd49a',(-.3,0.,2.6))
    f.light('Catedrală • latura de nord',(-4.4,2.8,.3),34.,.3,'ffd49a',(-1.4,3.4,3.))
    f.light('Catedrală • turlă',(-1.5,2.,3.5),14.,.2,'ffdca8',(-.4,3.6,4.8))


muzeu = Frame('Muzeul de Istorie',6.05,-46.2,teren(6.,-46.),-70.)


def primaria_veche(rng):
    """The old town hall on Ovid's square, now the history museum: an arcade, two floors and a loggia below broad eaves."""
    f = muzeu
    w, l, h = 9., 4.9, 3.25
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    prism(f,loop,-.4,h,'Var')
    prism(f,grow(loop,.05),-.4,.98,'Piatră deschisă')
    prism(f,grow(loop,.1),.95,1.06,'Ornament')
    prism(f,grow(loop,.05),2.06,2.13,'Ornament')
    prism(f,grow(loop,.2),h-.08,h+.05,'Lemn')
    roof(f,loop,h+.05,.5,mat='Țiglă veche',over=.32,step=.15)
    mid = [(-1.5,-.24),(1.5,-.24),(1.5,1.6),(-1.5,1.6)]
    prism(f,mid,-.4,h+.5,'Var')
    prism(f,grow(mid,.05),-.4,.98,'Piatră deschisă')
    prism(f,grow(mid,.09),.95,1.06,'Ornament')
    prism(f,grow(mid,.14),h+.46,h+.58,'Lemn')
    roof(f,mid,h+.58,.62,mat='Țiglă veche',over=.24,step=.15)
    for g,n,bays in ((f.child(0.,-.056),w,9),(f.child(w*.5+.056,l*.5,0.,90.),l,5),(f.child(-w*.5-.056,l*.5,0.,-90.),l,5)):
        for i in range(bays):
            x = n*((i+.5)/bays-.5)
            front = bays == 9 and abs(i-4) < 2
            k = g.child(x,-.24 if front else 0.)
            arch(k.child(0.,0.,-.02),.58,.42,.27,.05,'Ornament','Umbră' if bays == 9 else geam(rng),n=8,depth=.04)
            for s in (-1,1):
                arch(k.child(s*.145,.05,1.24),.22,.4,.11,.035,'Ornament',geam(rng,True),n=6,depth=.03)
                arch(k.child(s*.145,.05,2.3),.22,.42,.11,.035,'Ornament',geam(rng,True) if not front else 'Umbră',n=6,depth=.03)
            k.tube((0.,-.01,1.24),(0.,-.01,1.72),.026,'Ornament',n=5)
            k.tube((0.,-.01,2.3),(0.,-.01,2.8),.026,'Ornament',n=5)
    for x,d in ((-3.,.9),(3.,.9),(-2.9,l-.9),(2.9,l-.9),(0.,l*.5+.4)):
        z = h+.05+.5*min(d+.1,l-d+.1,x+w*.5,w*.5-x)
        f.box(x,d,z+.18,.26,.22,.6,'Var')
        f.box(x,d,z+.5,.34,.3,.06,'Țiglă brună')
    for x in (-3.4,-2.4,2.4,3.4):
        k = f.child(x,.62,h+.32)
        k.prism([(-.24,0.),(.24,0.),(.24,.2),(0.,.36),(-.24,.2)],0.,.8,'Țiglă veche')
        panel(k,0.,-.006,.12,.28,.16,geamuri[3])
    taken.append(rect(f,-w*.5-.7,w*.5+.7,-.9,l+.7))
    mark(rect(f,-w*.5,w*.5,0.,l),f.origin.z+h+.9)
    f.light('Muzeu • fațadă',(-2.4,-2.6,.2),30.,.3,'ffd49a',(-1.4,0.,2.2))
    f.light('Muzeu • fațadă',(2.6,-2.6,.2),30.,.3,'ffd49a',(1.6,0.,2.2))


ovidiu = -.3, -47.9


def statuia(f):
    """Ettore Ferrari's Ovid, deep in thought on a plinth of white marble."""
    for r,z in ((.86,.08),(.66,.16)):
        f.box(0.,0.,z*.5,2.*r,2.*r,z,'Piatră deschisă')
    f.box(0.,0.,.66,.62,.62,1.,'Marmură')
    f.box(0.,0.,.24,.78,.78,.16,'Marmură')
    f.box(0.,0.,1.2,.76,.76,.1,'Marmură')
    panel(f,0.,-.316,.74,.36,.5,'Piatră')
    b = f.child(0.,0.,1.25)
    b.tube((0.,0.,0.),(0.,.01,.62),.19,'Bronz',.13,n=9)                # the long toga
    b.tube((0.,.01,.58),(0.,0.,.9),.14,'Bronz',.15,n=9)
    b.tube((-.13,0.,.86),(-.17,-.1,.6),.045,'Bronz',n=5)
    b.tube((-.17,-.1,.6),(.02,-.13,.62),.036,'Bronz',n=5)
    b.tube((.13,0.,.86),(.13,-.12,.7),.045,'Bronz',n=5)
    b.tube((.13,-.12,.7),(.02,-.12,.93),.034,'Bronz',n=5)              # a hand at his chin
    b.lump(0.,-.03,1.03,.075,.085,.1,'Bronz',n=8,bands=4)


# --- People, traffic and street furniture ----------------------------------------------------

haine = ('Alb','Albastru','Roșu','Galben','Azur','Verde','Trandafiriu','Lila','Bleumarin','Portocaliu','Turcoaz')
vopsele = ('Alb','Alb','Oțel','Oțel','Roșu','Albastru','Bleumarin','Gri','Galben','Vișiniu')


def om(f, rng, h=.42):
    h *= rng.uniform(.88,1.1)
    legs, skin = rng.choice(('Bleumarin','Bleumarin','Var','Albastru','Piele')), rng.choice(('Piele','Piele','Piele albă','Piele smeadă'))
    step, cloth = rng.uniform(.02,.1)*h, rng.choice(('Alb',)+haine)
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Păr','Păr','Păr blond','Pânză')),.045*h,n=6)


def masina(f, l, paint):
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    low = [(-.4*k,-.2*k),(.26*k,-.2*k),(.26*k,.2*k),(-.4*k,.2*k)]
    up = [(-.28*k,-.165*k),(.1*k,-.165*k),(.1*k,.165*k),(-.28*k,.165*k)]
    frustum(f,low,.22*k,up,.36*k,geamuri[1])
    f.box(-.09*k,0.,.368*k,.4*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Cauciuc',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Felinar')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Lumină roșie')


def candelabru(f, h=1.5, light=True, watts=15.):
    """Cast iron of the time of the casino: a fluted shaft and three globes on curled arms."""
    lathe(f,[(0.,.1),(.07,.1),(.1,.055),(.24,.05),(.27,.065),(.3,.03),(h*.8,.02),(h*.82,.034),(h*.85,.018)],'Fier',7)
    for a in (0.,120.,240.):
        g = f.child(0.,0.,0.,a)
        g.line([(0.,0.,h*.74),(.13,0.,h*.72),(.21,0.,h*.8)],.013,'Fier',n=4)
        g.lump(.21,0.,h*.86,.062,.062,.066,'Felinar',n=7)
    f.lump(0.,0.,h*.95,.07,.07,.075,'Felinar',n=7)
    if light:
        f.light('Candelabru',(.1,-.16,h*.66),watts,.12,'ffc886')


def felinar(f, h=1.15, light=True, watts=10.):
    """A lantern of the old town."""
    lathe(f,[(0.,.05),(.1,.045),(.14,.022),(h*.84,.014)],'Fier',6)
    lathe(f,[(h*.84,.035),(h*.97,.07)],'Felinar',6,lid=False)
    lathe(f,[(h*.97,.085),(h*1.05,.02)],'Fier',6)
    if light:
        f.light('Felinar',(.03,-.13,h*.74),watts,.1,'ffc07a')


def banca(f):
    for z,d,h in ((.14,0.,.03),(.24,.075,.09)):
        f.box(0.,d,z,.6,.17 if h < .05 else .02,h,'Lemn')
    for s in (-1,1):
        f.box(s*.24,.02,.06,.03,.15,.14,'Fier')


def umbrela(f, r, cloth, other='Alb', h=.6):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Alb',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 else other)


def masa(f, rng, cloth, full=.6):
    """A café table under its parasol."""
    umbrela(f,.34,cloth)
    f.tube((0.,0.,.2),(0.,0.,.22),.12,'Alb',n=8)
    for k in range(3):
        a = 2.1*k+.4
        f.box(.21*cos(a),.21*sin(a),.08,.08,.08,.02,'Lemn')
        if rng.random() < full:
            om(f.child(.25*cos(a),.25*sin(a),-.12,degrees(a)+90.),rng,.4)


def steag(f, h=2.4, w=.7, tones=('Bleumarin','Galben','Roșu')):
    """A flagpole. The tricolour stands upright, blue at the hoist."""
    f.tube((0.,0.,0.),(0.,0.,h),.016,'Alb',.01,n=5)
    f.lump(0.,0.,h+.01,.022,.022,.022,'Aur',n=5,bands=2)
    n = 9
    for i in range(n):
        u, v = w*i/n, w*(i+1)/n
        def at(q, z):
            return q,.06*sin(7.*q/w*.8)*(q/w+.2),h-.02-z-.1*q*q/w
        f.face([at(u,.44*w+.12),at(v,.44*w+.12),at(v,0.),at(u,0.)],tones[i*3//n])


def copac(f, name, family, h, r, rng, count=10, flat=.8):
    """A broadleaf crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.04),(.03*h,0.,h*.62),.05*h**.7,'Scoarță',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.44,.6)
        crown.spray(q*cos(a),q*sin(a),h*.72+(r*.42-q*.5)*flat+rng.uniform(-.08,.08)*h,s,s,s*flat,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def pin(f, name, h, rng):
    """A dark pine or thuja, slim."""
    f.tube((0.,0.,-.04),(0.,0.,h*.4),.04*h**.7,'Scoarță',n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(4):
        t = i/3.
        crown.spray(0.,0.,h*(.32+.5*t),h*(.2-.12*t),h*(.2-.12*t),h*.2,'Pin %d'%rng.randint(1,3),rng,n=6)
    crown.finish_crown(first)


# --- The old town ----------------------------------------------------------------------------

def fereastra_casa(f, x, z, w, h, rng, near=True, trim='Ornament'):
    panel(f,x,-.011,z+h*.5,w+.07,h+.07,trim)
    glass = geam(rng)
    if near:
        for s in (-1,1):
            panel(f,x+s*w*.25,-.016,z+h*.5,w*.42,h*.9,glass)
        f.box(x,-.025,z+h+.05,w+.12,.05,.03,trim)
    else:
        panel(f,x,-.016,z+h*.5,w*.86,h*.9,glass)


def balcon(f, x, z, w):
    f.box(x,-.09,z-.02,w,.19,.035,'Piatră deschisă')
    f.box(x,-.175,z+.17,w,.014,.014,'Fier')
    n = max(4,round(w/.075))
    for i in range(n+1):
        panel(f,x+w*(i/n-.5),-.175,z+.085,.012,.17,'Fier')


def sacnasiu(f, x, z, w, h, rng, tone):
    """A closed wooden bay on brackets, left from the Ottoman town."""
    f.box(x,-.13,z+h*.5,w,.26,h,tone)
    f.box(x,-.14,z+h+.02,w+.08,.3,.04,'Țiglă brună')
    n = max(3,round(w/.17))
    for i in range(n):
        panel(f,x+w*((i+.5)/n-.5),-.264,z+h*.6,w/n*.72,h*.5,geam(rng,True))
    for s in (-1,1):
        f.beam((x+s*w*.4,-.02,z-.16),(x+s*w*.4,-.2,z),.04,.04,'Lemn')
        panel(f.child(x+s*w*.5,-.13,0.,90.*s),0.,-.004,z+h*.6,.16,h*.5,geamuri[2])


def copertina(f, w, z, cloth, out=.34):
    """A striped awning over a shop window."""
    n = max(3,2*round(w/.32)+1)
    for i in range(n):
        x, y = w*(i/n-.5), w*((i+1)/n-.5)
        tone = cloth if i%2 else 'Alb'
        f.face([(x,-out,z),(y,-out,z),(y,-.01,z+.16),(x,-.01,z+.16)],tone)
        f.face([(x,-out,z-.06),(y,-out,z-.06),(y,-out,z),(x,-out,z)],tone)


def antena(f, z, rng):
    """An aerial or a dish on the ridge."""
    if rng.random() < .6:
        f.tube((0.,0.,z),(0.,0.,z+.5),.009,'Fier',n=3)
        for i in range(4):
            f.box(0.,0.,z+.3+.05*i,.24-.03*i,.012,.012,'Fier')
    else:
        g = f.child(0.,0.,z+.16,rng.uniform(-30.,40.))
        g.tube((0.,0.,-.16),(0.,0.,0.),.012,'Fier',n=3)
        g.lump(0.,-.03,.03,.11,.035,.11,'Alb',n=9,bands=3)


def fatada(f, a, b, foot, eave, rng, storey, near, trim):
    """Doors, shops, windows and balconies on a wall that the camera sees."""
    look = facing(a,b)
    if look < .16:
        return
    g, w = wall(f,a,b)
    if w < .42:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    floors = max(1,round((eave-foot)/storey))
    step, bays = (eave-foot-.05)/floors, max(1,int(w/(.42 if look > .35 else .56)))
    def open_at(u, z):
        x, d = ox+ux*u+ud*.13, od+ud*u-ux*.13
        return height(x,d) < z and seen(x,d,z+.2)
    bay = floors-1 if near and floors > 1 and w > 1.1 and rng.random() < .17 else 0
    for j in range(floors):
        z = foot+step*j
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not open_at(u,z+.2) or rng.random() < .05 or bay and j == bay and abs(u) < .5:
                continue
            if not j:
                panel(g,u,-.012,z+.21,.25,.42,rng.choice(('Ușă','Ușă verde','Ușă',geamuri[3],geamuri[4],geamuri[5])))
            elif near and rng.random() < .22:
                fereastra_casa(g,u,z+.05,.18,.38,rng,True,trim)
                balcon(g,u,z+.04,.34)
            else:
                fereastra_casa(g,u,z+.14,.18,.29,rng,near,trim)
        if j and near:
            g.box(0.,-.015,z+.015,w,.035,.03,trim)
    if near and w > .9 and rng.random() < .42 and open_at(0.,foot+.3):
        copertina(g,w*rng.uniform(.6,.86),foot+.45,rng.choice(('Roșu','Verde','Albastru','Pânză','Portocaliu')))
    if bay and open_at(0.,foot+step*bay):
        sacnasiu(g,0.,foot+step*bay+.02,.82,step*.8,rng,rng.choice(('Lemn','Ușă verde','Pânză')))
    g.box(0.,-.03,eave-.025,w,.07,.055,trim)


def acoperis_plat(f, lot, eave, rng, tone, near):
    """A flat roof behind its parapet, with whatever people keep up there."""
    f.face([(*p,eave-.12) for p in lot],'Terasă')
    inner = inset(lot,.09)
    if len(inner) == len(lot):
        for i in range(len(lot)):
            j = (i+1)%len(lot)
            f.face([(*lot[i],eave),(*lot[j],eave),(*inner[j],eave),(*inner[i],eave)],'Piatră deschisă')
            f.face([(*inner[j],eave),(*inner[j],eave-.12),(*inner[i],eave-.12),(*inner[i],eave)],tone)
    x, d = middle(lot)
    g = f.child(x,d,eave-.12,rng.uniform(-20.,20.))
    g.box(rng.uniform(-.3,.3),rng.uniform(-.1,.3),.22,.55,.5,.44,tone)
    if near:
        for _ in range(rng.randint(1,3)):
            g.box(rng.uniform(-.7,.7),rng.uniform(-.6,-.2),.07,.2,.14,.14,'Oțel')
        if rng.random() < .45:
            umbrela(g.child(rng.uniform(-.5,.5),-.42),.3,rng.choice(('Roșu','Albastru','Pânză')),h=.45)


def casa(f, lot, foot, eave, rng, tone, storey, near=True):
    """One house of the peninsula: stucco with mouldings below tiles, sheet metal or a terrace."""
    x, d = middle(lot)
    lines = sides(lot)
    span = [hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(lot,lot[1:]+lot[:1])]
    main = max(range(len(lot)),key=span.__getitem__)
    pick = rng.random()
    metal, tiles = rng.choice(('Tablă','Tablă roșie','Tablă verde','Tablă')), rng.choice(('Țiglă','Țiglă','Țiglă veche','Țiglă brună'))
    cover = 'plat' if pick < .13 else metal if pick < .32 else tiles
    gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < .42 and cover != 'plat' else set()
    rising = [i for i in range(len(lot)) if i not in gables]
    if len(rising) < 2:
        gables, rising = set(), list(range(len(lot)))
    pitch = .44 if cover.startswith('Țiglă') else .27
    for i,(a,b) in enumerate(zip(lot,lot[1:]+lot[:1])):
        crest = [(p,q,eave+pitch*h) for p,q,h in gable(lines,rising,a,b)] if i in gables else []
        f.face([(*a,foot-.4),(*b,foot-.4),(*b,eave),*reversed(crest),(*a,eave)],tone)
    trim = rng.choice(('Ornament','Piatră deschisă','Var') if tone not in ('Var','Crem') else ('Piatră deschisă','Ornament','Gri'))
    ridge = eave
    if cover == 'plat':
        acoperis_plat(f,lot,eave,rng,tone,near)
    else:
        roof(f,lot,eave,pitch,gables,cover,over=.07,step=(.105 if near else .17) if cover.startswith('Țiglă') else .3)
        ridge += pitch*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    for a,b in zip(lot,lot[1:]+lot[:1]):
        fatada(f,a,b,foot,eave,rng,storey,near,trim)
    if rng.random() < .75 and cover != 'plat':
        cx, cd = x+rng.uniform(-.2,.2), d+rng.uniform(-.2,.2)
        f.box(cx,cd,ridge+.03,.17,.15,.42,rng.choice(('Var','Cărămidă','Cărămidă','Piatră')))
        f.box(cx,cd,ridge+.25,.21,.19,.04,'Piatră')
        if rng.random() < .5:
            antena(f.child(cx+.3,cd),ridge-.12,rng)


oras_at, oras_way = (1.5,-41.6), radians(-14.)
piata = [(-10.4,-53.),(5.4,-54.6),(6.8,-41.4),(-8.8,-39.8)]
tonuri = ('Var','Var','Crem','Crem','Ocru','Roz','Albastru stins','Verzui','Cărămiziu','Nisip','Vișiniu','Gri','Stuc')
coloane = ((-33.,-27.6,1.),(-26.7,-21.4,-2.),(-20.5,-15.2,.6),(-14.3,-8.6,-1.),(-7.7,-.8,0.),(.8,6.4,.4),(7.3,12.6,-1.4),(13.4,18.,.6))


def oras(a, b):
    """The street plan: a across the main street, b along it towards the sea."""
    c, s = cos(oras_way), sin(oras_way)
    return oras_at[0]+a*c-b*s, oras_at[1]+a*s+b*c


def liber(lot):
    """Whether a house may stand here: clear of squares, monuments, the green slope and the cliff."""
    for x,d in lot:
        if x > cliff(d)-.9 or inland(x,d) < np.interp(x,(-24.,-16.,-9.5,-8.,5.5,10.5,13.),(12.5,13.,14.,30.,30.,27.,20.)):
            return False
    x, d = middle(lot)
    return in_view(x,d,1.5,4.) and not any(inside(loop,p,q,.2) for loop in (piata,*taken) for p,q in (*lot,(x,d)))


def cartiere(rng):
    homes = []
    for k,(a0,a1,shift) in enumerate(coloane):
        b = -31.+shift
        while b < 26.:
            deep = rng.uniform(4.3,5.6)
            loop = [oras(p,q) for p,q in ((a0,b),(a1,b+.3*sin(b+k)),(a1,b+deep),(a0,b+deep+.3*sin(b)))]
            for lot in plots(loop,rng,5.6):
                lot = tidy(inset(lot,.008),.25)
                if not lot or area(lot) < 1.7 or slim(lot) or not liber(lot):
                    continue
                x, d = middle(lot)
                foot = min(teren(*p) for p in lot)
                floors = rng.choice((2,2,3,3,3,4) if d < -36. else (2,2,2,3))
                homes.append((k,lot,foot,teren(x,d)+.62*floors+rng.uniform(.06,.2),rng.choice(tonuri)))
                mark(lot,homes[-1][3]+.15)
            b += deep+rng.uniform(.75,1.05)
    for k,lot,foot,eave,tone in homes:
        x, d = middle(lot)
        casa(Frame('Orașul vechi • %d'%k),lot,foot,eave,Random(round(97*x+13*d)),tone,.62)
    print('HOUSES',len(homes),flush=True)


def gradini(rng):
    """Trees in the yards and at the corners, wherever the houses leave room."""
    placed = []
    for _ in range(2200):
        x, d = rng.uniform(-23.,16.), rng.uniform(-66.,-16.)
        if len(placed) > 112 or not in_view(x,d,1.,2.) or x > cliff(d)-2.9 or inland(x,d) < 14.:
            continue
        if any(height(x+a,d+b) > -5. for a in (-.8,0.,.8) for b in (-.8,0.,.8)) or any(inside(loop,x,d,.5) for loop in (piata,*taken)):
            continue
        a, b = x-oras_at[0], d-oras_at[1]
        if abs(a*cos(oras_way)+b*sin(oras_way)) < 1.2 or 6.4 < x < 13.4 and -31.4 < d < -24. \
                or -8. < x < 6. and inland(x,d) < 30. or any(hypot(x-p,d-q) < 1.5 for p,q in placed):
            continue
        placed.append((x,d))
        h = rng.uniform(1.5,2.3)
        copac(Frame('Curți • trunchiuri',x,d,teren(x,d)),'Crown clusters • curți',rng.choice(('Tei','Salcâm','Tei')),h,.44*h,rng)


def piata_ovidiu(rng):
    """The square with the exiled poet, cafés and lindens."""
    f = Frame('Piața Ovidiu')
    def at(u, v):
        (a,b), (c,e), (g,h), (i,j) = piata
        return (1-v)*((1-u)*a+u*c)+v*((1-u)*i+u*g), (1-v)*((1-u)*b+u*e)+v*((1-u)*j+u*h)
    n, m = 30, 26
    for i in range(n):
        for j in range(m):
            quad = [at((i+a)/n,(j+b)/m) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            edge = i in (0,1,n-2,n-1) or j in (0,1,m-2,m-1)
            mat = 'Dale gri' if edge or i%6 == 3 or j%6 == 3 else 'Dale roșcate' if (i%6 == 0) != (j%6 == 0) else 'Dale'
            f.face([(x,d,teren(x,d)-.02) for x,d in quad],mat)
    x, d = ovidiu
    statuia(Frame('Statuia lui Ovidiu',x,d,teren(x,d)-.02,-70.))
    bed = Frame('Quayside planting • Ovidiu',x,d,teren(x,d))
    for i in range(150):
        a, r = 2.39996*i, 1.36+.13*((i%5)-2)
        bed.lump(r*cos(a),r*sin(a),.03+.03*(i%2),.075,.075,.065,'Floare %d'%((0,0,2,0,1)[i%5]) if i%2 else 'Arbust %d'%(2+i%3),n=5,bands=2)
    Frame('Statuia lui Ovidiu',x,d,teren(x,d)).light('Ovidiu',(-1.5,-1.3,.2),12.,.2,'ffd49a',(0.,0.,1.5))
    trees = [(.06,.12),(.06,.38),(.07,.64),(.09,.88),(.3,.93),(.52,.94),(.3,.07),(.52,.06),(.74,.07)]
    for u,v in trees:
        x, d = at(u,v)
        copac(Frame('Piața Ovidiu • trunchiuri',x,d,teren(x,d)),'Crown clusters • piață','Tei',1.7,.74,rng)
    folk = Frame('Piața Ovidiu • oameni')
    for k in range(20):
        x, d = at(rng.uniform(.13,.24),.16+.036*k) if k < 12 else at(.36+.05*(k-12),rng.uniform(.8,.87))
        masa(Frame('Piața Ovidiu • cafenele',x,d,teren(x,d)-.02),rng,('Roșu','Pânză','Verde')[k%3])
    for _ in range(74):
        x, d = at(rng.uniform(.26,.93),rng.uniform(.1,.78))
        if hypot(x-ovidiu[0],d-ovidiu[1]) > 1.6:
            om(folk.child(x,d,teren(x,d)-.02,rng.uniform(0.,360.)),rng)
    for u,v,on in ((.2,.5,1),(.34,.82,1),(.36,.2,1),(.62,.84,0),(.66,.18,1)):
        x, d = at(u,v)
        candelabru(Frame('Piața Ovidiu • candelabre',x,d,teren(x,d)-.02),1.5,bool(on),44.)
    taken.append(piata)


def strazi(rng):
    """Lanterns, parked cars and people in the streets of the peninsula."""
    main = [oras(0.,1.1+.5*i) for i in range(17)]
    f = Frame('Strada Arhiepiscopiei')
    line = walk(main,.5)
    ribbon(f,line,-.62,.62,-.02,'Dale gri')
    folk = Frame('Orașul vechi • oameni')
    for _ in range(44):
        x, d = oras(rng.uniform(-.55,.55),rng.uniform(.2,11.5))
        om(folk.child(x,d,teren(x,d)-.01,rng.uniform(0.,360.)),rng)
    lit = 0
    for k,(_,a1,_) in enumerate(coloane):
        for i in range(12):
            x, d = oras(a1+.24,-30.+4.7*i+k%3)
            if in_view(x,d,1.,0.) and height(x,d) < -5. and x < cliff(d)-.6 and inland(x,d) > 13. and seen(x,d,teren(x,d)+.9) \
                    and not any(inside(loop,x,d,.1) for loop in (piata,*taken)):
                lit += 1
                felinar(Frame('Orașul vechi • felinare',x,d,teren(x,d)-.05),1.15,lit%2 == 0,22.)
        for i in range(16):
            x, d = oras(a1+.3,-29.6+3.4*i+k%2)
            if in_view(x,d,1.,1.) and x < cliff(d)-2.9 and inland(x,d) > 14. and not any(inside(loop,x,d,.6) for loop in (piata,*taken)) \
                    and all(height(x+a,d+b) < -5. for a in (-.3,.3) for b in (-.3,.3)):
                h = rng.uniform(1.35,1.75)
                copac(Frame('Orașul vechi • trunchiuri',x,d,teren(x,d)-.05),'Crown clusters • străzi',rng.choice(('Tei','Salcâm')),h,.36*h,rng,9)
        for i in range(30):
            x, d = oras(a1+.42,-29.+1.9*i+.4*(k%3))
            if rng.random() < .5 and a1 != -.8 and in_view(x,d,.5,.5) and height(x,d) < -5. and x < cliff(d)-1. and inland(x,d) > 13.5 \
                    and not any(inside(loop,x,d,.8) for loop in (piata,*taken)):
                masina(Frame('Orașul vechi • mașini',x,d,teren(x,d)-.05,76.),1.,rng.choice(vopsele))
    print('LANTERNS',lit,flush=True)


# --- The slope below the cathedral -----------------------------------------------------------

def bulevard_line():
    """Bulevardul Elisabeta along the sea, then up along the cliff over the port."""
    left = [beside(p,5.) for p in faleza if p[0] < 9.][::6]
    return curve(left+[(10.4,-8.7),(12.1,-10.3),(13.,-13.2),(13.5,-17.),(14.2,-24.),(14.8,-30.),(16.1,-45.),(17.2,-58.),(18.5,-78.)],.3)


sosea = bulevard_line()


def margine(x):
    """How far the green slope reaches inland, in metres from the sea wall."""
    return float(np.interp(x,(-24.,-16.,-9.6,-8.8,-2.4,-1.4,5.6,11.,13.),(11.9,12.4,13.4,19.6,20.2,27.6,27.6,24.,17.)))


def panta(rng):
    """Lawns, the steps on the axis of the casino, and the walls and columns of Tomis."""
    n, m = 110, 30
    def edge(i, t):
        x = -30.+40.*i/n
        for _ in range(3):
            d = float(np.interp(min(x,11.),front_x,front_d))-(7.+(margine(x)-7.)*t)/float(np.interp(min(x,11.),front_x,front_c))
            x = -30.+(cliff(d)-2.4+30.)*i/n
        return x, d
    def lawn(i, j):
        x, d = edge(i,j/m)
        return xyz(x,d,teren(x,d)+.03)
    grid_mesh('Continuous park',n,m,lawn,'Iarbă')
    kerb = Frame('Parcul Catedralei • borduri')
    for i in range(n):
        for (a,b),(p,q) in ((edge(i,1.),edge(i+1,1.)),(edge(i,0.),edge(i+1,0.))):
            g, w = wall(kerb,(a,b),(p,q))
            g.box(0.,0.,(teren(a,b)+teren(p,q))*.5,w+.02,.09,.12,'Bordură')
    # A flight of steps on the axis of the casino, from the mosque down to the boulevard.
    f = Frame('Scara Cazinoului')
    steps = 30
    a, b = world(cazino,.6,-7.9), world(cazino,.6,-19.6)
    way = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    long = hypot(b[0]-a[0],b[1]-a[1])
    for i in range(steps):
        t = (i+.5)/steps
        x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        z = teren(x,d)+.075
        f.child(x,d,z-.4,way).box(0.,0.,.2,long/steps+.02,1.9,.4,'Dale' if i%6 else 'Dale roșcate')
    for s in (-1,1):
        for i in range(0,steps,5):
            t = (i+.5)/steps
            x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            g = f.child(x,d,teren(x,d),way).child(0.,s*1.12)
            g.box(0.,0.,.18,.3,.3,.5,'Piatră deschisă')
            if i%10 == 0:
                candelabru(Frame('Scara Cazinoului • candelabre',*world(g,0.,0.),teren(x,d)+.42),1.2,i%20 == 0,24.)
            else:
                urn(g.child(0.,0.,.43),.62)
    # Foundations of houses and a basilica of the sixth century, with a few columns set up again.
    f = Frame('Parcul arheologic')
    def zid(x0, d0, x1, d1, h=.24, w=.2):
        n = max(1,round(hypot(x1-x0,d1-d0)/.55))
        for i in range(n):
            t = (i+.5)/n
            x, d = x0+(x1-x0)*t, d0+(d1-d0)*t
            tall = h*rng.uniform(.6,1.3)
            g = f.child(x,d,teren(x,d),degrees(atan2(d1-d0,x1-x0)))
            g.box(0.,0.,tall*.5-.05,hypot(x1-x0,d1-d0)/n+.01,w,tall+.1,rng.choice(('Zid vechi','Zid vechi','Piatră')))
    o = Frame('Bazilica',1.5,-27.7,0.,14.)
    def plan(*q):
        (x0,d0), (x1,d1) = world(o,q[0],q[1]), world(o,q[2],q[3])
        zid(x0,d0,x1,d1)
    for q in ((-2.3,-1.2,2.3,-1.2),(-2.3,1.2,2.3,1.2),(-2.3,-1.2,-2.3,1.2),(-2.3,-.42,2.,-.42),(-2.3,.42,2.,.42),
              (-1.2,1.2,-1.2,2.9),(.4,1.2,.4,2.9),(1.9,1.2,1.9,2.9),(-1.2,2.9,1.9,2.9),(-1.2,2.05,.4,2.05)):
        plan(*q)
    for i in range(9):
        a0, a1 = radians(-90.+20.*i), radians(-70.+20.*i)
        plan(2.3+.9*cos(a0),.9*sin(a0),2.3+.9*cos(a1),.9*sin(a1))
    for i,h in enumerate((1.25,1.3,.5,1.28,.36,1.22)):
        for s in (-1,1):
            x, d = world(o,-1.9+.72*i,s*.42)
            tall = h if s > 0 else (.42,1.26,1.3,.3,1.24,.55)[i]
            g = f.child(x,d,teren(x,d)+.16)
            lathe(g,[(0.,.11),(.06,.11),(.08,.075),(tall,.062)],'Marmură',8)
            if tall > 1.:
                lathe(g,[(tall,.07),(tall+.1,.11),(tall+.14,.11)],'Marmură',8)
    # Paths, benches and trees.
    paths = Frame('Parcul Catedralei • alei')
    for points,w in (([oras(.2,8.6),(5.2,-29.8),(7.4,-28.),(9.8,-27.),(11.8,-27.2)],.62),([(4.9,-30.),(4.5,-26.),(3.2,-22.6),(1.6,-20.4),(-.8,-19.6)],.42),
                     ([(-.8,-19.6),(-2.6,-20.6),(-3.6,-22.4)],.42)):
        ribbon(paths,curve(points,.4),-w,w,.044,'Alee')
    for x,d,turn in ((3.2,-23.8,60.),(5.,-25.6,-60.),(.4,-20.6,0.),(2.2,-20.2,-30.),(6.7,-29.2,30.)):
        banca(Frame('Parcul Catedralei • bănci',x,d,teren(x,d)+.05,turn))
    folk = Frame('Parcul Catedralei • oameni')
    for _ in range(34):
        t = rng.random()
        x, d = rng.choice(((4.7+rng.uniform(-.3,.3),-29.6+4.*t),(rng.uniform(-.6,1.6),-19.9+rng.uniform(-.3,.3)),(7.4+4.*t,-27.4+rng.uniform(-.5,.4)),
                           (a[0]+(b[0]-a[0])*t+rng.uniform(-.7,.7),a[1]+(b[1]-a[1])*t),(rng.uniform(-1.,3.6),rng.uniform(-29.,-23.4))))
        om(folk.child(x,d,teren(x,d)+.07,rng.uniform(0.,360.)),rng)
    placed = []
    for _ in range(1500):
        x, d = rng.uniform(-23.,13.), rng.uniform(-34.,-9.)
        r = inland(x,d)
        if len(placed) > 72 or not 7.6 < r < margine(x)-.4 or x > cliff(d)-3.1 or any(inside(loop,x,d,.25) for loop in taken):
            continue
        if any(hypot(x-p,d-q) < 1.35 for p,q in placed) or abs((x-a[0])*(b[1]-a[1])-(d-a[1])*(b[0]-a[0]))/long < 1.75 and r < 21.:
            continue
        if -1.6 < x < 7.4 and r > 17.5 and not (x > 5.9 and r < 21.) or x > 6. and d < -25.6:
            continue
        placed.append((x,d))
        h = rng.uniform(1.25,1.9)
        base = Frame('Panta • trunchiuri',x,d,teren(x,d))
        if rng.random() < .2:
            pin(base,'Crown clusters • panta',h*1.35,rng)
        else:
            copac(base,'Crown clusters • panta',rng.choice(('Tei','Salcâm','Tei','Arbust')),h,.42*h,rng)
    for i,(x,d) in enumerate(((5.4,-28.7),(3.6,-21.4),(8.6,-28.4),(-.4,-23.2))):
        felinar(Frame('Parcul Catedralei • felinare',x,d,teren(x,d)),1.2,i < 3,22.)
    # The terrace that carries the cathedral over the slope.
    f = catedrala
    prism(f,[(-2.5,-1.9),(2.5,-1.9),(2.5,7.8),(-2.5,7.8)],-1.7,.03,'Zid vechi','Dale')
    for p,q in (((-2.42,7.7),(-2.42,-1.)),((2.42,7.7),(-2.42,7.7)),((2.42,-1.),(2.42,7.7))):
        balusters(f,p,q,.03,.22,.2)


# --- The promenade ---------------------------------------------------------------------------

def balustrada():
    """White balusters along the sea and round the terrace, as in the days of the first casino guests."""
    f = Frame('Balustrada falezei')
    for p,q in zip(mal[::4],mal[4::4]):
        a, b = beside(p,.12), beside(q,.12)
        if abs(lens.see(*a,0.)[0]) < 23.4 and a[0] < 11.4:
            balusters(f,a,b,.03,.25,.165)


def chiosc(f, tone):
    """Papers, corn and ice cream under a pointed tin roof."""
    lathe(f,[(0.,.52),(.1,.52),(.1,.44),(.82,.44)],tone,8)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i+22.5).child(0.,-.408)
        panel(g,0.,-.004,.52,.26,.38,geamuri[5 if i%2 else 3])
        g.box(0.,-.05,.3,.3,.1,.03,'Alb')
    lathe(f,[(.8,.72),(.86,.72),(1.,.34),(1.12,.26),(1.28,.03)],'Tablă verde',8)
    f.lump(0.,0.,1.31,.04,.04,.05,'Aur',n=6,bands=2)


def ghiveci(f, rng):
    """A clipped tree in a stone tub."""
    f.box(0.,0.,.13,.3,.3,.26,'Piatră deschisă')
    f.box(0.,0.,.26,.35,.35,.04,'Ornament')
    f.tube((0.,0.,.26),(0.,0.,.46),.025,'Scoarță',n=5)
    for i in range(7):
        a = 2.4*i
        f.lump(.08*cos(a),.08*sin(a),.58+.045*(i%3-1),.14,.14,.13,'Arbust %d'%(2+i%3),rng,n=6,bands=3)


def faleza_cazinoului(rng):
    """The promenade, the square before the casino and the boulevard behind them."""
    near = [p for p in faleza if -25. < p[0] < 11.6]
    f = Frame('Faleza Cazinoului')
    ribbon(f,near,.24,3.02,.0,'Dale')
    for r0,r1,mat in ((.42,.5,'Dale roșcate'),(1.5,1.62,'Dale roșcate'),(2.72,2.8,'Dale roșcate'),(2.98,3.1,'Bordură')):
        ribbon(f,near,r0,r1,.012,mat)
    for i in range(0,len(near)-1,4):
        a, b = beside(near[i],.5), beside(near[i],1.5)
        g, w = wall(f,a,b)
        g.box(0.,0.,.006,w,.03,.012,'Dale roșcate')
    # Lawns with trees on the left, the square before the casino, the boulevard and its pavement.
    left, plaza = [p for p in near if p[0] < -9.], [p for p in near if p[0] > -9.2]
    ribbon(Frame('Faleza • spații verzi'),left,3.06,3.88,.03,'Iarbă')
    ribbon(f,plaza,3.06,3.94,.0,'Dale gri')
    ribbon(f,sosea,-1.02,1.02,-.028,'Asfalt')
    ribbon(f,sosea,-1.14,-.98,.012,'Bordură')
    ribbon(f,sosea,.98,1.14,.012,'Bordură')
    up = next(i for i,p in enumerate(sosea) if p[0] > 9.)
    ribbon(f,sosea[:up],1.12,1.92,.0,'Dale gri')
    ribbon(f,sosea[up:],-1.7,-1.12,.0,'Dale gri')
    lines = Frame('Bulevardul Elisabeta • marcaje')
    for i in range(0,len(sosea)-3,5):
        ribbon(lines,sosea[i:i+3],-.025,.025,-.012,'Alb')
    for c in (-7.4,3.4,9.6):
        i = min(range(len(sosea)),key=lambda k: abs(sosea[k][0]-c)+(sosea[k][1] < -12.)*50.)
        for k in range(7):
            ribbon(lines,sosea[i:i+3],-.84+.26*k,-.7+.26*k,-.01,'Alb')
    cars = Frame('Bulevardul Elisabeta • trafic')
    for lane,way in ((-.5,0.),(.5,180.)):
        i = rng.randrange(4,14)
        while i < len(sosea):
            p = sosea[i]
            x, d = beside(p,lane)
            if in_view(x,d):
                masina(cars.child(x,d,teren(x,d)-.02,degrees(p[2])+way),1.05,rng.choice(vopsele))
            i += rng.randint(9,26)
    # Lamps on the promenade and round the terrace.
    k = 0
    for i in range(6,len(mal),9):
        x, d = beside(mal[i],.42)
        if x > 11.2 or not in_view(x,d,1.,0.):
            continue
        k += 1
        candelabru(Frame('Candelabrele falezei',x,d,.03,degrees(mal[i][2])),1.45,k%2 == 0 and x < 10.4,24.)
    row = [p for p in near if p[0] < -9.4]
    for i in range(3,len(row),6):
        x, d = beside(row[i],3.46)
        if in_view(x,d,1.):
            copac(Frame('Faleza • trunchiuri',x,d,.0),'Crown clusters • faleză',rng.choice(('Tei','Salcâm')),rng.uniform(1.3,1.7),.62,rng)
    for i in range(5,len(near),9):
        if not -8. < near[i][0] < 7.6:
            banca(Frame('Faleza • bănci',*beside(near[i],2.5),.0,degrees(near[i][2])+180.))
    folk = Frame('Faleza • trecători')
    for k in range(190):
        p = rng.choice(near)
        x, d = beside(p,rng.uniform(.5,2.6) if k%4 else .5)
        if in_view(x,d,.5,.2) and not inside(rect(cazino,-2.8,2.8,-2.4,.4),x,d):
            om(folk.child(x,d,.015,rng.choice((0.,180.))+degrees(p[2])+90.+rng.uniform(-25.,25.)),rng)
    # Clipped trees along the square, kiosks on the promenade and tall lamps beside the steps.
    for i in range(0,len(plaza),5):
        x, d = beside(plaza[i],3.5)
        if x < 9.4:
            ghiveci(Frame('Quayside planting • ghivece',x,d,.0,degrees(plaza[i][2])),rng)
    for c,tone in ((-11.4,'Verde'),(-15.8,'Vișiniu'),(8.9,'Verde')):
        p = min(near,key=lambda p: abs(p[0]-c))
        chiosc(Frame('Faleza • chioșcuri',*beside(p,2.1),.0,10.),tone)
    for s in (-1,1):
        candelabru(cazino.child(s*3.3,-1.55,0.),2.,False)
    # Beds with roses before the wings.
    for s in (-1,1):
        g = cazino.child(s*4.4,-1.05,0.,name='Quayside planting • Cazinou')
        for i in range(120):
            mat = 'Arbust %d'%rng.choice((2,3)) if i%2 else 'Floare %d'%rng.choice((0,0,1,4))
            g.lump(rng.uniform(-1.3,1.3),rng.uniform(-.24,.24),.05 if i%2 else .1,.085,.085,.07,mat,n=5,bands=2)
    f = Frame('Drapele')
    for i,(x,tones) in enumerate(((6.6,('Bleumarin','Galben','Roșu')),(7.6,('Bleumarin',)*3),(8.6,('Bleumarin','Galben','Roșu')))):
        steag(f.child(x,-5.,0.,8.),2.6 if i != 1 else 2.45,.72,tones)
    # Coffee on the terrace beside the hall.
    for k in range(12):
        t = radians(-6.+13.*(k%6)) if k > 5 else radians(186.-9.*k)
        x, d = world(cazino,(7.4-.1*(k%2))*cos(t),4.3+(7.4-.1*(k%2))*sin(t))
        masa(Frame('Terasa Cazinoului • cafenea',x,d,.01),rng,('Roșu','Bleumarin','Pânză')[k%3])
    for _ in range(36):
        t, r = rng.choice((radians(rng.uniform(-24.,60.)),radians(rng.uniform(140.,205.)))), rng.uniform(6.7,8.1)
        x, d = world(cazino,r*cos(t),4.3+r*sin(t))
        if not inside(rect(cazino,-7.6,6.4,-.2,9.8),x,d):
            om(folk.child(x,d,.01,rng.uniform(0.,360.)),rng)


def far_genovez():
    """The Genoese lighthouse: eight stone sides without a lamp, and Eminescu's bust before it."""
    x, d = beside(min(faleza,key=lambda p: abs(p[0]+7.8)),3.2)
    f = Frame('Farul Genovez',x,d,.0,8.)
    lathe(f,[(0.,1.25),(.07,1.25)],'Dale gri',16)
    lathe(f,[(.07,.62),(.2,.62),(.22,.54),(.62,.52),(.64,.45)],'Zid vechi',8)
    lathe(f,[(.62,.44),(1.86,.36),(1.88,.42),(1.95,.42),(1.97,.36),(2.1,.37)],'Zid vechi',8)
    lathe(f,[(2.08,.48),(2.16,.5),(2.2,.5)],'Piatră deschisă',8)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        b = 2*pi*(i+1.5)/8
        f.box(.46*cos(a),.46*sin(a),2.3,.03,.03,.2,'Fier')
        f.tube((.46*cos(a),.46*sin(a),2.4),(.46*cos(b),.46*sin(b),2.4),.012,'Fier',n=4)
        g = f.child(0.,0.,0.,45.*i)
        if i%2 == 0:
            panel(g.child(0.,-.372),0.,0.,1.42,.1,.22,'Umbră')
    lathe(f,[(2.2,.27),(2.6,.27)],geamuri[0],8)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        f.box(.275*cos(a),.275*sin(a),2.4,.035,.035,.42,'Fier')
    lathe(f,[(2.6,.34),(2.66,.33),(2.8,.18),(2.86,.07),(2.98,.05),(3.04,.01)],'Tablă verde',10)
    panel(f.child(0.,-.575),0.,0.,.36,.24,.5,'Ușă')
    f.light('Farul Genovez',(-1.2,-1.1,.2),16.,.2,'ffd49a',(0.,0.,1.8))
    b = Frame('Bustul lui Eminescu',*beside(min(faleza,key=lambda p: abs(p[0]+8.3)),1.75),.0,8.)
    b.box(0.,0.,.08,.62,.62,.16,'Piatră deschisă')
    b.box(0.,0.,.46,.26,.26,.66,'Marmură')
    b.lump(0.,0.,.86,.13,.09,.09,'Bronz',n=8,bands=3)
    b.lump(0.,-.01,1.,.07,.075,.09,'Bronz',n=8,bands=4)
    for i in range(20):
        a = 2*pi*i/20
        b.lump(.52*cos(a),.52*sin(a),.05,.1,.1,.09,'Arbust %d'%(2+i%3),n=5,bands=2)


def acvariul():
    """The aquarium in the pavilion of 1911, across the boulevard from the casino."""
    x, d = -10.6, -14.6
    f = Frame('Acvariul',x,d,teren(x,d)-.02,-22.)
    w, l, h = 4.4, 2.1, 1.35
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    prism(f,loop,-.3,h,'Stuc','Terasă')
    prism(f,grow(loop,.05),-.3,.22,'Piatră deschisă')
    prism(f,grow(loop,.1),h-.06,h+.06,'Ornament','Terasă')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        g, n = wall(f,a,b)
        bays = 5 if n > 3. else 2
        for i in range(bays):
            q = n*((i+.5)/bays-.5)
            arch(g.child(q,-.002,.3),.5,.42,.25,.05,'Ornament',geamuri[(3,5,3,4,3)[i]],n=8,depth=.04)
        balusters(f.child(0.,0.,h+.06),a,b,0.,.2,.16)
    f.box(0.,l*.5,h+.26,1.5,1.,.5,'Stuc')
    f.box(0.,l*.5,h+.54,1.66,1.16,.06,'Ornament')
    taken.append(rect(f,-w*.5-.6,w*.5+.6,-.8,l+.7))
    f.light('Acvariul',(0.,-1.2,.3),16.,.2,'ffd49a',(0.,0.,.9))


def comandament(rng):
    """The former Hotel Carol I, the headquarters of the navy: three storeys with their back to the sea."""
    x, d = -20.6, -21.4
    f = Frame('Comandamentul Flotei',x,d,teren(x,d)-.02,29.)
    w, l, h = 10.4, 3., 2.7
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    prism(f,loop,-.4,h,'Var')
    prism(f,grow(loop,.05),-.4,.8,'Piatră deschisă')
    for z,o in ((.82,.08),(1.72,.05),(h-.04,.16)):
        prism(f,grow(loop,o),z-.03,z+.05,'Ornament')
    roof(f,loop,h+.02,.3,mat='Tablă',over=.14,step=.32)
    for s in (-1,0,1):
        g = f.child(s*4.4,-.21)
        block = [(-.9,0.),(.9,0.),(.9,1.),(-.9,1.)]
        prism(g,block,-.4,h+.2,'Var')
        prism(g,grow(block,.1),h+.16,h+.28,'Ornament')
        roof(g,block,h+.28,.5,mat='Tablă',over=.08,step=.3)
    for i in range(17):
        q = w*((i+.5)/17-.5)
        out = -.222 if any(abs(q-s*4.4) < .9 for s in (-1,0,1)) else -.012
        g = f.child(q,out)
        fereastra_casa(g,0.,1.02,.24,.48,rng)
        fereastra_casa(g,0.,1.92,.22,.42,rng)
        panel(g,0.,-.042,.32,.26,.52,geam(rng))
    steag(f.child(0.,.4,h+.6),1.3,.5)
    taken.append(rect(f,-w*.5-.5,w*.5+.5,-1.2,l+.6))
    f.light('Comandamentul Flotei',(-2.6,-1.6,.2),18.,.25,'ffd49a',(-2.4,0.,1.7))


def biserica_catolica():
    """Saint Anthony of Padua: brown brick, a nave and a square campanile."""
    f = Frame('Biserica Sfântul Anton',10.4,-33.4,teren(11.,-32.)-.05,-15.)
    w, l, h = 1.7, 3.8, 1.9
    loop = [(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)]
    prism(f,loop,-.4,h,'Cărămidă')
    roof(f,loop,h,.62,{0,2},'Țiglă brună',over=.08,step=.13)
    f.face([(-w*.5,0.,h),(w*.5,0.,h),(0.,0.,h+.31*w)],'Cărămidă')
    f.face([(w*.5,l,h),(-w*.5,l,h),(0.,l,h+.31*w)],'Cărămidă')
    arch(f.child(0.,-.004,.02),.42,.62,.21,.07,'Piatră deschisă','Ușă',n=9)
    g = f.child(0.,-.02,1.62)
    g.face([(.24*cos(2*pi*i/14),0.,.24*sin(2*pi*i/14)) for i in range(14)],geamuri[4])
    rama(g,[(.26*cos(2*pi*i/14),.26*sin(2*pi*i/14)) for i in range(15)],.05,'Piatră deschisă')
    t = f.child(1.36,.6)
    box = [(-.44,-.44),(.44,-.44),(.44,.44),(-.44,.44)]
    prism(t,box,-.4,4.1,'Cărămidă')
    for z in (1.2,2.2,3.1,4.1):
        prism(t,grow(box,.05),z-.04,z+.04,'Piatră deschisă')
    for a in (0.,90.,-90.):
        k = t.child(0.,0.,0.,a).child(0.,-.445)
        for s in (-1,1):
            arch(k.child(s*.17,0.,3.26),.22,.42,.11,.035,'Piatră deschisă','Umbră',n=6)
        panel(k,0.,-.004,2.62,.14,.4,'Umbră')
    lathe(t.child(0.,0.,4.14),[(0.,.66),(.62,.03)],'Țiglă brună',4)
    t.box(0.,0.,4.94,.03,.03,.36,'Aur')
    t.box(0.,0.,5.,.18,.03,.03,'Aur')
    for z in (-1.1,0.,1.1):
        g = f.child(-w*.5,l*.5+z,0.,-90.)
        arch(g.child(0.,-.004,.6),.24,.62,.12,.04,'Piatră deschisă',geamuri[3],n=7)
    taken.append(rect(f,-1.5,2.4,-1.,l+.5))
    mark(rect(f,-w*.5,w*.5,0.,l),f.origin.z+h+.4)
    f.light('Biserica Sfântul Anton',(-.5,-1.5,.2),13.,.2,'ffd49a',(.6,0.,2.6))



# --- The port --------------------------------------------------------------------------------

def macarale(items, haze):
    for i,(x,d,h,turn,tone,kind) in enumerate(items):
        bd.put(bd.crane(h,kind,tone=tone,raised=i%2 == 0),'Portul • macara %d'%i,x,d,quay,turn,haze=haze)


def magazie(f, l, w, h, wall_mat, cover):
    """A warehouse with a row of sliding doors."""
    loop = [(-l*.5,-w*.5),(l*.5,-w*.5),(l*.5,w*.5),(-l*.5,w*.5)]
    prism(f,loop,0.,h,wall_mat)
    roof(f,loop,h,.42,{1,3},cover,over=.06,step=.3)
    for s in (-1,1):
        f.face([(s*l*.5,-s*w*.5,h),(s*l*.5,s*w*.5,h),(s*l*.5,0.,h+.21*w)],wall_mat)
    for s in (-1,1):
        g = f.child(0.,s*w*.5,0.,0. if s < 0 else 180.)
        n = max(2,round(l/.7))
        for i in range(n):
            x = l*((i+.5)/n-.5)
            panel(g,x,-.012,h*.4,.36,h*.72,'Ușă verde' if i%3 else geamuri[4])
            panel(g,x,-.012,h*.88,.3,h*.12,geamuri[2+i%3])


def silozuri(f):
    """Anghel Saligny's grain silos of 1909, the first in the world of precast concrete."""
    w, l, h = 3.4, 1.3, 2.05
    loop = [(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)]
    prism(f,loop,0.,h,'Piatră')
    prism(f,grow(loop,.11),h-.08,h+.06,'Piatră deschisă')
    roof(f,loop,h+.06,.36,{1,3},'Tablă',over=.05,step=.4)
    for s in (-1,1):
        f.face([(s*w*.5,-s*l*.5,h),(s*w*.5,s*l*.5,h),(s*w*.5,0.,h+.18*l+.06)],'Piatră')
    for i in range(10):
        x = w*(i/9-.5)
        f.box(x*.985,-l*.5-.03,h*.5,.12,.08,h,'Piatră deschisă')
        if i < 9:
            for z in (.3,1.6,1.8):
                panel(f,x+w/18.,-l*.5-.006,z,.16,.14,geamuri[1] if i%3 else geamuri[4])
    f.box(-w*.5+.42,0.,h+.5,.84,l*.9,.98,'Piatră')
    f.box(-w*.5+.42,0.,h+1.,.94,l*.98,.07,'Piatră deschisă')
    for i in range(3):
        panel(f,-w*.5+.17+.25*i,-l*.45-.006,h+.56,.12,.38,geamuri[3])


def far_carol(f):
    """The King Carol I light on the old pier, octagonal and white."""
    lathe(f,[(0.,.44),(.12,.44),(.14,.34),(.4,.32)],'Piatră',8)
    lathe(f,[(.4,.26),(1.22,.2),(1.24,.3),(1.3,.3)],'Alb',8)
    lathe(f,[(1.3,.15),(1.52,.15)],'Far',8)
    lathe(f,[(1.52,.2),(1.68,.09),(1.76,.02)],'Tablă verde',8)


def far_dig(f):
    """The hourglass of bare masonry on the elbow of the breakwater."""
    square = lambda r: [(-r,-r),(r,-r),(r,r),(-r,r)]
    prism(f,square(.56),-.3,.12,'Beton')
    for (z,r),(y,q) in zip(((.12,.42),(.5,.31),(.95,.24),(1.35,.26),(1.7,.36)),((.5,.31),(.95,.24),(1.35,.26),(1.7,.36),(1.78,.4))):
        frustum(f,square(r),z,square(q),y,'Zid vechi','Piatră deschisă')
    lathe(f,[(1.78,.17),(2.02,.17)],'Far',8)
    lathe(f,[(2.02,.22),(2.16,.08),(2.24,.02)],'Fier',8)


def casa_farului(f, light, tone):
    """The two little stone houses that mark the entrance, green and red."""
    square = lambda r: [(-r,-r),(r,-r),(r,r),(-r,r)]
    prism(f,square(.34),-.2,.5,'Zid vechi','Piatră deschisă')
    prism(f,square(.26),.5,.92,'Zid vechi','Piatră deschisă')
    prism(f,square(.31),.9,.97,'Piatră deschisă')
    panel(f,0.,-.262,.72,.16,.2,geamuri[4])
    panel(f,0.,-.342,.2,.18,.36,tone)
    lathe(f,[(.97,.09),(1.16,.09)],light,8)
    lathe(f,[(1.16,.13),(1.26,.02)],tone,8)


def fregata(f, l):
    """A grey frigate of the Romanian navy."""
    last = None
    for u,b,h in ((-.5,.8,.8),(-.3,.95,.78),(0.,1.,.8),(.25,.8,.9),(.42,.36,1.04),(.52,.02,1.2)):
        r, z = .066*l*b, .075*l*h
        ring = [(u*l,-r*.8,-.03*l),(u*l,-r,z),(u*l,r,z),(u*l,r*.8,-.03*l)]
        if last:
            for i in range(3):
                f.face([last[i],ring[i],ring[i+1],last[i+1]],'Gri naval închis' if i == 1 else 'Gri naval')
        else:
            f.face(ring[::-1],'Gri naval')
        last = ring
    for x,w,h,z in ((-.04,.36,.05,.085),(.1,.13,.07,.13),(-.16,.12,.05,.13),(-.36,.12,.05,.08)):
        f.box(x*l,0.,(z+h*.4)*l,w*l,.09*l,h*l,'Gri naval')
    f.box(.165*l,0.,.165*l,.012*l,.085*l,.02*l,geamuri[2])
    f.tube((.07*l,0.,.18*l),(.05*l,0.,.34*l),.014*l,'Gri naval închis',.005*l,n=5)
    f.box(.06*l,0.,.27*l,.012*l,.09*l,.01*l,'Gri naval închis')
    f.tube((-.16*l,0.,.17*l),(-.18*l,0.,.24*l),.026*l,'Gri naval închis',n=7)
    f.lump(.3*l,0.,.09*l,.035*l,.03*l,.03*l,'Gri naval închis',n=7,bands=3)
    f.tube((.32*l,0.,.1*l),(.4*l,0.,.115*l),.006*l,'Gri naval închis',n=4)


def velier(f, l, stripe, lean=1.):
    """A sailing yacht under main and jib."""
    last = None
    for u,b,h in ((-.49,.66,.9),(-.25,.95,.82),(0.,1.,.8),(.25,.78,.88),(.42,.36,1.02),(.52,.02,1.2)):
        r, z = .13*l*b, .1*l*h
        ring = [(u*l*.96,-r*.4,-.05*l),(u*l,-r,z),(u*l,r,z),(u*l*.96,r*.4,-.05*l)]
        if last:
            for i,mat in enumerate(('Alb','Lemn','Alb')):
                f.face([last[i],ring[i],ring[i+1],last[i+1]],mat)
        else:
            f.face(ring[::-1],'Alb')
        last = ring
    f.box(-.02*l,0.,.115*l,.34*l,.13*l,.06*l,'Alb')
    f.tube((.08*l,0.,.08*l),(.05*l,.05*l*lean,1.3*l),.011*l,'Oțel',.006*l,n=4)
    for start,end,foot,head,mat in ((.06,-.44,.2,1.26,'Alb'),(.48,.12,.16,1.02,stripe)):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,lean*l*(.14*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)+.05*t),(foot+(head-foot)*t)*l)
                 for u in (0.,.33,.66,1.)] for t in (0.,.2,.45,.72,1.)]
        for low,up in zip(rows,rows[1:]):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],mat)


def portul(rng):
    f = Frame('Portul Constanța')
    low = marea-.5
    # The quay below the cliff.
    ds = [-4.6-1.2*i for i in range(65)]
    for d,e in zip(ds,ds[1:]):
        x, y = cliff(d), cliff(e)
        f.face([(y+.3,e,quay),(y+4.,e,quay),(x+4.,d,quay),(x+.3,d,quay)],'Beton')
        f.face([(y+4.,e,low),(x+4.,d,low),(x+4.,d,quay),(y+4.,e,quay)],'Chei')
        for r in (2.7,3.4):
            f.face([(y+r,e,quay+.012),(y+r+.05,e,quay+.012),(x+r+.05,d,quay+.012),(x+r,d,quay+.012)],'Fier')
    for loop in ([(13.,-5.),(18.1,-4.7),(17.9,-1.4),(12.4,-1.4)],[(14.8,11.2),(34.,8.2),(34.,11.2),(15.,13.6)],[(17.2,24.4),(36.,21.4),(36.,28.4),(17.6,29.6)]):
        prism(f,loop,low,quay+.001,'Chei','Beton')
    # Warehouses, containers and cranes at the foot of the old town.
    for d,l,mat,cover in ((-7.4,3.,'Cărămidă','Tablă'),(-12.6,3.8,'Var','Țiglă veche'),(-18.6,4.2,'Cărămidă','Tablă roșie'),(-25.,4.,'Var','Tablă')):
        x = cliff(d)+1.45
        magazie(Frame('Portul • magazii',x,d,quay,-83.),l,1.5,1.05,mat,cover)
    boxes = Frame('Portul • containere')
    tones = ('Roșu','Albastru','Portocaliu','Verde','Alb','Vișiniu','Azur','Gri')
    for i in range(3):
        for j in range(4):
            for k in range(rng.choice((1,2,2,3))):
                boxes.box(14.1+.78*i,-3.9+.36*j,quay+.15+.29*k,.72,.3,.28,rng.choice(tones))
    for i in range(16):
        for j in range(3):
            for k in range(rng.choice((1,2,3,3))):
                boxes.box(19.2+.7*i,25.6+.42*j-.1*i,quay+.14+.27*k,.62,.3,.26,rng.choice(tones))
    macarale(((cliff(-9.)+3.1,-9.,3.1,2.2,'3f77a0','harbour'),(cliff(-15.)+3.1,-15.,3.2,2.5,'d9a033','harbour'),(cliff(-21.5)+3.1,-21.5,3.1,2.,'3f77a0','harbour'),
              (16.6,-2.3,2.7,1.2,'d9a033','slewing')),.0)
    macarale(((18.4,11.5,2.7,-.5,'c9402f','harbour'),(21.6,11.,2.8,-.9,'3f77a0','harbour'),(24.8,10.6,2.8,-.4,'3f77a0','harbour')),.08)
    for i,x in enumerate((16.9,20.1,23.4)):
        mat, cover = (('Cărămidă','Tablă'),('Var','Țiglă veche'),('Cărămidă','Tablă roșie'))[i]
        magazie(Frame('Molul vechi • magazii',x,12.7-.16*(x-16.),quay,-8.9),2.7,1.1,.85,mat,cover)
    far_carol(Frame('Farul Regele Carol I',15.45,12.4,quay,10.))
    for i,x in enumerate((20.4,24.5)):
        silozuri(Frame('Silozurile Saligny',x,28.2-.16*(x-20.8),quay,-9.))
    for i,x in enumerate((19.4,21.9,24.4)):
        bd.put(bd.gantry(2.4,1.3),'Portul • macara container %d'%i,x,24.9-.16*(x-19.4),quay,-.16,haze=.2)
    # Ships at the quays, the tug and the frigate.
    bd.put(bd.ship(6.2,'cargo',hull='8c3a2e'),'Vrachier la mol',20.3,9.,marea,-.155,haze=.05)
    bd.put(bd.ship(5.6,'container',hull='2f5f86'),'Portcontainer la dană',22.8,22.6,marea,-.16,haze=.16)
    fregata(Frame('Fregata',14.6,4.4,marea,-14.),5.4)
    bd.put(bd.ship(1.5,'tug',hull='c2412f'),'Remorcher',13.6,16.6,marea,2.3,haze=.08)
    bd.put(bd.ship(1.3,'tug',hull='2f6f9a'),'Pilotină',12.,20.2,marea,1.9,haze=.1)
    # The gate: a spur from the breakwater with the green light, the red one across the water.
    a = (8.4,27.)
    f.beam((a[0]+.3,a[1],marea+.16),(13.4,24.2,marea+.16),.5,.56,'Piatră')
    casa_farului(Frame('Farul verde',13.3,24.25,marea+.48,-20.),'Lumină verde','Verde')
    casa_farului(Frame('Farul roșu',17.8,25.,quay,10.),'Lumină roșie','Roșu')
    far_dig(Frame('Farul digului',9.5,33.4,marea+.42,20.))
    for name,at,w in (('Portul • dană',(cliff(-9.)+1.9,-6.1,1.6),40.),('Portul • dană',(cliff(-17.)+2.3,-15.6,1.7),40.),
                      ('Molul vechi',(18.2,10.9,1.6),46.),('Molul vechi',(22.6,10.3,1.6),46.),
                      ('Portul • terminal',(20.6,23.9,1.8),60.),('Portul • silozuri',(24.4,23.4,1.8),60.)):
        f.light(name,at,w,.3,'ffd7a0')


def mircea():
    """The white barque with yellow rails. Two square-rigged masts,
    a gaff sail on the mizzen and flying jibs at the bowsprit."""
    x,d,turn=bric
    f=Frame('Nava-școală Mircea',x,d,marea,turn)
    k=.072
    # Work in the ship's metres. The waterline is shorter than the deck.
    def point(x,y,z):
        return k*x,k*y,k*z
    def spar(a,b,r,m='Lemn'):
        f.tube(point(*a),point(*b),k*r,m,n=5)
    def light(x,y,z,r=.38):
        f.lump(*point(x,y,z),k*r,k*r,k*r,'Felinar',n=5,bands=2)
    sections=((-36.,-30.,3.1,5.6),(-31.,-27.,4.85,5.3),(-22.,-20.,5.94,3.92),
              (-6.,-5.,6.,3.52),(13.,12.,5.94,3.51),(25.,22.,4.94,4.37),
              (31.,28.,3.01,5.67),(37.6,32.,.24,6.4))
    prev=None
    for along,below,half,height in sections:
        ring=[point(u,s*w,z) for s in (-1,1) for u,w,z in (
              ((below,half*.87,-1.83),(along,half,height-.69),(along,half,height))
              if s<0 else ((along,half,height),(along,half,height-.69),(below,half*.87,-1.83)))]
        if prev:
            for j,m in enumerate(('Alb','Galben','Lemn','Galben','Alb')):
                f.face([prev[j],ring[j],ring[j+1],prev[j+1]],m)
        else:
            f.face(ring,'Alb')
        prev=ring
    f.face(prev[::-1],'Alb')
    for u,w,h in ((-24,7,5.14),(-6,8,3.82),(7,6,4.01),(24,8,4.8)):
        f.box(*point(u,0,h),w*k,6.5*k,1.78*k,'Alb')
        f.box(*point(u,0,h+1.),(w+.6)*k,7.21*k,.31*k,'Lemn')
        light(u,-3.48,h+.42)
    for u in range(-22,18,3):
        spar((u,-6.06,2.04),(u,-5.77,2.04),.368,'Bleumarin')

    # The yards are braced around together, the middle of each sail
    # bellies forward and its lower edge lifts clear of the next yard.
    yard_angle=radians(42.)
    for u,top in ((-19.,39.),(-3.2,44.),(18.,44.)):
        spar((u,0,3.17),(u,0,top),.306,'Galben')
        for s in (-1,1):
            spar((u,0,top-.4),(u-5,s*5.,4.23),.098,'Tâmplărie')
        light(u,0,top)
        if u< -10: continue
        def sheet(v,z,fill=0.):
            return u+v*sin(yard_angle)+fill,v*cos(yard_angle)-.36,z
        yards=((8.,11.8),(15.7,11.5),(22.6,10.9),(29.4,9.82),(36.2,8.78),(42.,7.36))
        for i,((bottom,a),(high,b)) in enumerate(zip(yards,yards[1:])):
            spar(sheet(-b-.45,high),sheet(b+.45,high),.176,'Lemn')
            rows=[]
            for t in (0.,.52,1.):
                rows.append([point(*sheet(s*(a+(b-a)*t),
                                   bottom+1.37+(high-bottom-1.44)*t+.61*(1.-s*s)*(1.-t),
                                   .30+1.64*(1.-s*s)*sin(pi*t)))
                             for s in (-1.,-.53,0.,.53,1.)])
            for low,up in zip(rows,rows[1:]):
                for j in range(4):
                    f.face([low[j],low[j+1],up[j+1],up[j]],'Pânză' if i%2 else 'Alb')
    spar((31.,0.,5.2),(45.36,0.,8.8),.286,'Galben')
    for i in range(3):
        u=45.36-5.4*i
        z=41.-6.4*i
        spar((18.,0.,z),(u,0.,8.8-i*.81),.114,'Lemn')
        f.face([point(19.,0.,z-1.4),point(22.+i,-1.8,10.8),point(u,-.19,8.8-i*.81)],'Pânză' if i%2 else 'Alb')
    spar((-3.2,0.,43.),(-19.,0.,38.3),.077)
    spar((-3.2,0.,43.),(18.,0.,43.),.087)
    spar((-19.,0.,33.8),(-33.,0.,26.5),.216)
    spar((-19.,0.,8.5),(-35.,0.,9.41),.254)
    f.face([point(-19.35,0.,8.73),point(-19.35,0.,33.6),point(-32.84,0.,26.4),point(-34.82,0.,9.69)],'Pânză')
    f.face([point(-19.44,0.,38.1),point(-31.,0.,28.5),point(-19.44,0.,34.45)],'Alb')
    for i,m in enumerate(('Bleumarin','Galben','Roșu')):
        def corner(j,t):
            return point(-32.4-1.917*j-.83*t,-.253*j,26.83-.871*j-3.84*t+.79*sin(2*j))
        f.face([corner(i,0),corner(i+1,0),corner(i+1,1),corner(i,1)],m)
    for u in (-11.,10.):
        f.light('Mircea • vele',point(u,-7.,8.),7.6,.28,'ffd993',point(u+7.,0.,26.))


def rada(rng):
    """Ships at anchor head to the wind. Mircea passes under sail."""
    for i,(x,d,l,kind,hull) in enumerate(((-17.4,47.5,2.9,'cargo','35506b'),(-9.6,53.6,2.4,'cargo','7a3b30'),(-3.2,46.4,3.,'container','2c5a52'),
                                        (9.6,54.,2.3,'cargo','4a4f58'),
                                        (16.,52.4,2.5,'container','35506b'),(-23.4,54.4,2.2,'cargo','8c3a2e'),(22.8,54.6,2.2,'cargo','3b5f7f'))):
        bd.put(bd.ship(l,kind,hull=hull),'Nave la ancoră • %d'%i,x,d,marea,2.72+.05*(i%3),haze=.22+.006*(d-40.))
    mircea()
    fleet = Frame('Veliere')
    for x,d,yaw,l,tone in ((-13.6,9.5,28.,1.7,'Alb'),(-16.4,16.,24.,1.6,'Roșu'),(-9.4,21.,32.,1.35,'Alb'),
                         (4.6,16.8,206.,1.4,'Galben'),(-20.,27.,28.,1.3,'Alb'),(6.,27.5,202.,1.05,'Alb')):
        velier(fleet.child(x,d,marea+.05,yaw),l,tone,-1. if yaw > 90. else 1.)
    gulls = Frame('Pescăruși')
    for i in range(34):
        (x0,x1), (d0,d1), (z0,z1) = ((8.,13.),(-3.,14.),(-.2,2.4)) if i < 14 else ((-10.,8.),(5.,16.),(-.4,3.4)) if i < 24 else ((-9.,9.),(-6.,10.),(6.8,10.))
        x, d, z = rng.uniform(x0,x1), rng.uniform(d0,d1), rng.uniform(z0,z1)
        g, lift, k = gulls.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.09), 1.1
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Alb',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Alb')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Plumb')


# -------------------------------------------------------------------------------------------------

rng = Random(1910)
haze(['Var','Crem','Piatră','Piatră deschisă','Cărămidă','Zid vechi','Beton','Chei','Tablă','Tablă roșie','Tablă verde','Țiglă veche',
      'Fier','Roșu','Albastru','Verde','Portocaliu','Alb','Azur','Vișiniu','Gri','Stâncă','Gri naval','Gri naval închis'],11.,58.,.4)
group('09  •  Marea Neagră')
larg()
tarmul_de_sud()
mare()
haze(['Fjord'],18.,zare,.17)
rada(rng)
group('10  •  Cazinoul')
cazinoul(rng)
proiectoare()
group('11  •  Faleza')
maluri(rng)
digul(rng)
balustrada()
faleza_cazinoului(rng)
far_genovez()
group('12  •  Orașul vechi')
geamia()
catedrala_noua()
primaria_veche(rng)
biserica_catolica()
acvariul()
comandament(rng)
panta(rng)
piata_ovidiu(rng)
cartiere(rng)
strazi(rng)
gradini(rng)
group('13  •  Portul')
portul(rng)
finish()
