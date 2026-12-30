"""Heraklion. The Koules, the Venetian sea fort at the head of the old harbour, seen from over the open sea and looking south by west (bearing 190 degrees).

The fort keeps its two parts: the high rectangle, and the lower round bastion towards the north-east. Its long axis bears about 50 degrees, so the wall with
the sea gate and the lion of Saint Mark looks right and forward into the evening sun. The mole leads right and inland to the town, the long breakwater leaves
to the left. Bearings from the fort, from memory: Dikti 127, Knossos 155, the arsenals 170, Giouchtas 178, Saint Titus 206, the Loggia 208, Saint Minas 219,
the bastion of Saint Andrew 240, Psiloritis 248. The picture squeezes them: Dikti and Knossos stand about 20 degrees nearer to the middle, Psiloritis about 37,
and Saint Titus and Saint Minas follow the street up from the harbour. The Loggia has come down to the quay, and stands between the two as it does in truth (from
the viewer Saint Titus 197, the Loggia 199, Saint Minas 209). Two leave the true order: Giouchtas rises a little left of the middle of the arsenals, and
Psiloritis left of Saint Andrew.
Saint Minas shows its north side with the apse on the left, and is turned a little so that its west front takes the sun. Heights are about 1:5, the plan is
squeezed much more. The size of the lion, the merlons, the Loggia, the ferries, all streets and colours are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 12.5, 2.6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, brink = -.8, 25.6                  # the quays are at zero. The water ends at this depth
skyline = .4262                         # where the plain behind the town meets the hills


# --- Materials -------------------------------------------------------------------------------


def ashlar(name, warm, cool, joint, height, long=2.3, blend=.6, gap=.05, stain=None):
    """Coursed stone on walls of any bearing: the rows are level, the joints follow the wall."""
    mat = surface(name,warm,.84,texture=(cool,(1.6,1.8,2.6),.012))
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
        # Weather: dark and green at the water, streaked by the rain above it.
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


ashlar('Fort stone','ead19f','c9a66d','957849',.17,blend=.6,stain=(-.7,1.9,'7a6442'))
ashlar('Inner stone','eedfbe','d8c293','a89066',.17,blend=.45)
ashlar('Quay stone','d8cdb4','b7a886','82765c',.2,blend=.6,stain=(-1.,-.1,'5f5b48'))
ashlar('Rampart stone','dcc194','b8976a','8c7350',.19,blend=.6)
ashlar('Arsenal stone','e8d2a6','cbae7b','9b8156',.15,blend=.55)
ashlar('Cathedral stone','f7e6c0','e4cb98','bba273',.15,blend=.42)
ashlar('Loggia stone','f3e6ca','dcc9a2','ad976c',.14,blend=.45)
ashlar('Brick','b9704f','9a5640','cdb291',.075,2.6,.7,.09)
for name,tone,shade in (
        ('Stone','e6d9bc','c6b38e'), ('Pale stone','f6eedb','dfd2b4'), ('Grey stone','b9b4a8','918b7e'), ('Paving','cfc5b0','ada18a'), ('Pale paving','e6dcc6','c8bb9f'), ('Asphalt','6f6f74','535358'),
        ('Concrete','cdc8bc','a49e91'), ('Rock','b7a37e','857252'), ('Pale rock','d3c4a0','a4946c'), ('Wet rock','6b6150','443c2f'), ('Marble','faf7ee','e1dacb'), ('Old marble','efe7d2','cfc3a6'), ('Marble shade','b39d72','917b52'),
        ('Lawn','86a256','5f7f3d'), ('Dry grass','b9ae6c','90874b'), ('Straw','dfcfaa','bfa983'), ('Bark','7d6550','534231'), ('Timber','98694a','6a4731'), ('Post','6f5844','463728'),
        ('Tile floor','ba694b','8f4934'), ('Pale tile floor','cf9b79','a5774f'), ('Terrazzo','d6cbb9','b2a792'), ('Roof felt','a09c93','7d7972'), ('Limewash','fbf7ed','e6dece'),
        ('Rust','a8603f','7c432c'), ('Earth','c2a174','97764c')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('White paint','fcf9f1'), ('Red','c63b30'), ('Blue','2862a4'), ('Greek blue','1f5fae'), ('Navy','22365c'), ('Sky blue','7db3d2'), ('Green','3a8560'), ('Dark green','2e5848'), ('Yellow','f1bd42'), ('Orange','e8773a'),
        ('Black','27282d'), ('Skin','d99c72'), ('Dark skin','a06a48'), ('Hair','382921'), ('Rubber','2b2b30'), ('Pink','de8196'), ('Lavender','a193c4'), ('Turquoise','45b1ad'), ('Door','6c4732'),
        ('Green shutter','4d7c5c'), ('Blue shutter','4a7fa8'), ('Brown shutter','7c5842'), ('Trim','f6ecd6'), ('Shade','40362e'), ('Clay','c17b57'), ('Slate grey','68747d'), ('Net','e2a33c')):
    surface(name,tone,.55)
surface('Zinc','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Iron','2d3134',.42,.4)
surface('Steel','c9cfd1',.25,.7)
surface('Planks','b39c80',.8,texture=('8c755c',(5.,1.2,2.),.01))
surface('Varnish','8e5330',.42,.05,('693a20',(1.4,6.,3.),.005))
surface('Gold','e0a93c',.3,.6)
surface('Glass','304654',.2,.3)
surface('Collector','24406e',.18,.35)
surface('Lamp glow','ffd693',.32,glow=6.)
surface('Bulb','ffe7b2',.32,glow=7.)
surface('Red light','ff3a2c',.32,glow=6.)
surface('Green light','35e596',.32,glow=6.)
city_paving(material('Pale paving'),.52,.36,radians(-9.))
city_paving(material('Paving'),.6,.42,radians(-9.))


def plaster(name, tone, shade, under, wear):
    """Painted plaster that has come off in patches."""
    mat = surface(name,tone,.84,texture=(shade,(1.6,1.8,2.9),.01))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    noise, band, mix = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeMixRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1.3, 6.
    link(add('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .7-wear, .73-wear
    link(noise.outputs['Fac'],band.inputs[0])
    link(band.outputs[0],mix.inputs[0])
    bs = tree.nodes['Principled BSDF']
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(under)
    link(mix.outputs[0],bs.inputs['Base Color'])


white, warm = [], []                    # plaster of the town, and the older painted fronts by the harbour
for name,tone,shade,under,wear in (
        ('snow','fcf9f0','e9e3d4','dccfb4',.02), ('chalk','f7f1e2','ded4be','cdbd9d',.04), ('ivory','f5ebcf','dccca6','cdb98f',.04), ('sand','eed9b2','cfb482','c3a878',.05),
        ('pearl','e6e3da','c2bdb1','bdae90',.03), ('mist','dbe5e8','b5c3c9','cfc4a8',.03), ('shell','f3dccb','d5b49d','cdb79a',.04)):
    white.append('Plaster '+name)
    plaster(white[-1],tone,shade,under,wear)
for name,tone,shade,under,wear in (
        ('ochre','e9bf7a','c19550','d6c096',.08), ('coral','e0a083','b97558','d8bb9a',.08), ('honey','ecd09a','cba868','d0bb92',.08), ('azure','a9c9d8','7fa4b8','d5cbb0',.08), ('rose','e8bfae','c4937f','d5bfa2',.07)):
    warm.append('Plaster '+name)
    plaster(warm[-1],tone,shade,under,wear)
tiles = [city_pantiles('Tiles '+name,tone,shade) for name,tone,shade in
         (('red','c4704a','8e4932'), ('old','b0704f','7b4a31'), ('pale','cf8a5e','9e5d3c'))]
cathedral_tiles = city_pantiles('Tiles of Saint Minas','cc7350','984a33')

panes = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    panes.append('Pane %d'%i)
    bs = surface(panes[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pine',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Leaf',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olive',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Palm',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','d9488a','ea7fb0','f1efe4')):
    foliage('Blossom %d'%i,tone,(tone,(9.,9.,9.),.02))
foliage('Orange fruit','ee8a2c',('d06a1a',(9.,9.,9.),.02))


def pane(rng, warm=False):
    return panes[rng.choice((2,3,3,4,4,5) if warm else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def local(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def clip(loop, u, v, c):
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
        out = clip(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def middle(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def within(loop, x, d, margin=0.):
    return all(u*x+v*d-c >= margin for u,v,c in sides(loop))


def tidy(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def halve(loop, rng, skew=.0):
    """Cut a block across its longer side."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,skew) if skew else 0.
    u, v = cos(way), sin(way)
    x, d = middle(loop)
    c = x*u+d*v+rng.uniform(-.1,.1)*size
    return clip(loop,u,v,c), clip(loop,-u,-v,-c)


def lots(loop, rng, plot=6.):
    """Divide a block into houses that stand wall to wall."""
    if len(loop) < 3:
        return []
    if area(loop) < plot*rng.uniform(.78,1.5):
        return [loop]
    return [house for part in halve(loop,rng) for house in lots(part,rng,plot)]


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
    """Even samples of a polyline, as (x, d, heading)."""
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/max(1e-9,n)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1][:2],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def eases(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def interpolate(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/max(1e-9,b-a)
    return line[-1][1]


def encloses(loop, x, d):
    """Whether a point lies inside any simple outline."""
    inside = False
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if (b > d) != (e > d) and x < a+(c-a)*(d-b)/(e-b):
            inside = not inside
    return inside


def enclosed(X, D, loop):
    """Whether each of many points lies in an outline."""
    hit = np.zeros(X.shape,bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if b != e:
            hit ^= ((b > D) != (e > D)) & (X < a+(c-a)*(D-b)/(e-b))
    return hit


def distances(X, D, line):
    """Distance of many points from a polyline."""
    best = np.full(X.shape,1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((X-p[0])*u+(D-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-p[0]-t*u,D-p[1]-t*v))
    return best


def distance(line, x, d):
    """Distance from a polyline of (x, d, ...) points."""
    best = 1e9
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = min(1.,max(0.,((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v)))
        best = min(best,hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


# --- The lie of the land ---------------------------------------------------------------------

koules, axis = (.75,0.), 50.            # the middle of the high part, and the turn of the fort
# Opposite points of the sea side and the harbour side of the mole, from the town round the fort to the breakwater.
sides_of_mole = [((12.,17.8),(9.6,16.2)), ((10.8,13.9),(8.6,12.7)), ((9.6,10.1),(7.5,9.3)), ((8.5,6.7),(6.6,6.8)), ((7.8,4.1),(5.8,5.8)), ((7.3,1.6),(3.8,5.8)), ((6.8,-.8),(1.4,5.6)),
                 ((5.7,-3.),(-.5,4.6)), ((4.1,-4.9),(-2.5,2.3)), ((1.9,-6.4),(-4.3,.1)), ((-.7,-7.2),(-5.,-1.6)), ((-3.4,-7.5),(-5.5,-3.2)), ((-6.2,-7.8),(-7.1,-4.9)),
                 ((-9.8,-9.),(-10.2,-6.2)), ((-14.2,-10.7),(-14.5,-8.)), ((-20.2,-13.2),(-20.5,-10.5)), ((-27.2,-16.1),(-27.5,-13.4)), ((-37.,-20.),(-37.3,-17.3))]
seaward = curve([a for a,_ in sides_of_mole[::-1]],.2)      # from the breakwater to the town, the sea on its right
harbourside = curve([b for _,b in sides_of_mole],.2)
tail = 12                               # from this pair on, a wave wall protects the road on the breakwater
pier = -8.05, -7.15, 6.4                # the small pier that closes the old harbour in the east: x, x, depth of its head
quay = 16.2                             # the edge of the town at the old harbour
port = 18.4                             # and the quay of the great port to the left of it
coast = curve([(12.,17.8),(15.,19.1),(19.,20.5),(24.,22.),(30.,23.6),(40.,26.)],.4)       # the shore to the right of the mole
row = 17.7                              # the first row of houses

_ground = lens.recede(18.6,0.,80.,skyline)


def terrain(x, d):
    """Flat along the harbour. Behind it the ground sinks so that the town stays below the mountains."""
    return _ground(d)


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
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


def rectangle(w, l, x=0., d=0.):
    return [(x-w*.5,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d+l*.5),(x-w*.5,d+l*.5)]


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
    return line


def tiled_roof(f, loop, z, slope, gables=(), mat=None, eaves=.1):
    """A tiled roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    mat = mat or tiles[0]
    lines = sides(loop)
    rising = [i for i in range(len(loop)) if i not in gables]
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for i,(u,v,c) in enumerate(lines):
        wide = clip(wide,-u,-v,(eaves if i in rising else .05)-c)
    for i in rising:
        u, v, c = lines[i]
        part = wide
        for j in rising:
            if j != i:
                p, q, r = lines[j]
                part = clip(part,u-p,v-q,c-r)
        part = tidy(part,.02)
        if len(part) < 3:
            continue
        top = [(x,d,z+slope*(u*x+v*d-c)) for x,d in part]
        f.face(top,mat)
        for (a,b),(p,q) in zip(zip(part,part[1:]+part[:1]),zip(top,top[1:]+top[:1])):
            x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
            t = u*x+v*d-c
            if any(j > i and abs(p1*x+q1*d-r1-t) < 1e-4 and abs(p1*a[0]+q1*a[1]-r1-u*a[0]-v*a[1]+c) < 1e-4 for j,(p1,q1,r1) in enumerate(lines) if j in rising):
                f.tube((p[0],p[1],p[2]+.012),(q[0],q[1],q[2]+.012),.036,mat,n=5)
            elif abs(t+eaves) < 1e-3:
                f.face([(p[0],p[1],p[2]-.045),(q[0],q[1],q[2]-.045),q,p],'Clay')


def gable_breaks(lines, rising, a, b):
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

cell, west, south = .2, -42., -92.
heights = np.full((430,700),-9.)


def mark(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(429,int((v-west)/cell))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(699,int((v-south)/cell))) for v in (min(ds),max(ds))]
    x = west+cell*(np.arange(i0,i1+1)+.5)[:,None]
    d = south+cell*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = heights[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def height_at(x, d):
    i, j = int((x-west)/cell), int((d-south)/cell)
    return heights[i,j] if 0 <= i < 430 and 0 <= j < 700 else -9.


def visible(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+slack > height_at(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def in_frame(x, d, z=1., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.6+margin and top < 1.07


def facing(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def wall_frame(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- The sea ---------------------------------------------------------------------------------

# kind, x, d, heading, length, beam, wake
traffic = [('caique',-.8,-16.2,187.,2.7,.95,.75),('yacht',6.3,-21.6,204.,2.7,.72,.5),('excursion',-5.,-31.6,13.,4.3,1.25,.6),
           ('motor boat',13.6,-17.4,22.,1.6,.5,1.),('rowing boat',8.4,-11.4,158.,1.,.36,.12),('caique',-14.6,-20.4,190.,1.9,.66,.6),('caique',-5.75,3.4,112.,1.15,.42,.25),
           ('dinghy',10.4,-4.6,206.,1.05,.36,.3),('dinghy',13.6,-1.2,212.,1.05,.36,.3),('dinghy',12.4,5.2,28.,1.05,.36,.3),('dinghy',16.4,3.,204.,1.05,.36,.3),('dinghy',18.6,8.6,24.,1.05,.36,.3),
           ('yacht',14.6,-36.4,198.,3.,.8,.5),('yacht',-13.6,-38.,14.,2.8,.76,.5),('yacht',20.4,13.4,196.,1.6,.45,.35),('motor boat',3.4,-43.,196.,1.8,.56,.9),('ferry',-18.2,2.7,184.,8.6,1.7,.55)]
ferry_berths = ((-9.75,13.4,-97.,8.3,'Blue'),(-14.9,13.1,-94.,8.9,'Red'),(-18.2,2.7,184.,8.6,'Turquoise'))      # x, depth, heading, length, colour


def water_material():
    """The water. Shallows, the green of the harbours, wind, foam and the path of the sun are fields on the sheet."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .021
    for slot,value in (('Roughness',.14),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('0a4778'), color('1c7ab2')
    out = bs.inputs['Base Color'].links[0].from_socket
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    for label,tone in (('Harbour','2f8288'),('Shallows','58c2b2'),('Wind','74aecb')):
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
    path, glint = add('ShaderNodeMixRGB'), add('ShaderNodeMath')
    link(field('Sunset'),path.inputs[1])
    link(field('Sunrise'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    glint.operation = 'MULTIPLY'
    link(path.outputs[0],glint.inputs[0])
    link(grain((2.6,2.6,1.),.5,.66),glint.inputs[1])
    link(glint.outputs[0],bs.inputs['Emission Strength'])
    white, surf, lace = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader'), add('ShaderNodeMath')
    white.inputs[0].default_value = color('f4fbfa')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    for k,(scale,low,high,gain,short) in enumerate((((2.9,2.9,1.),.22,.62,1.45,1.1),((8.5,8.5,1.),.25,.5,1.6,.85))):
        # Foam closes where the field is high and breaks up into flecks where it is low.
        whole, cut = add('ShaderNodeMath'), add('ShaderNodeMapRange')
        whole.operation = 'MULTIPLY_ADD'
        whole.inputs[1].default_value = gain
        link(field('Foam'),whole.inputs[0])
        link(grain(scale,low,high),whole.inputs[2])
        cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = short, short+.4
        link(whole.outputs[0],cut.inputs[0])
        link(cut.outputs[0],lace.inputs[k])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def wakes(X, D):
    """White water at the bow and behind the boats under way."""
    out = np.zeros(X.shape)
    for _,x,d,turn,l,b,power in traffic:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        q = .5*l-s                                                          # behind the bow
        fine = l**.6
        arms = np.exp(-((v-.5*b*np.clip(q/(.22*l),0.,1.)-.16*np.maximum(0.,q-.12*l))/(.07+.03*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.5*fine))*(q > -.06)
        trail = np.exp(-(v/(.42*b+.09*np.maximum(0.,q-l)))**2)*np.exp(-np.maximum(0.,q-l)/(1.9*fine))*(q > .97*l)
        bow = np.exp(-((v-.5*b*np.clip(q/(.22*l),0.,1.))/.13)**2)*np.exp(-np.maximum(0.,q)/(.8*fine))*(q > -.2)
        out = np.maximum(out,power*np.maximum(np.maximum(.9*arms,1.1*bow),trail))
    return out


def rows_of(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def gulf():
    """The open sea with its swell, the surf on the boulders, and the calm water of both harbours in one sheet."""
    water_material()
    rows = rows_of((-66.,-40.,.5),(-40.,-5.,.22),(-5.,19.,.3),(19.,brink,.5))
    n = 209
    X = np.array([lens.reach(d)+3. for d in rows])*np.linspace(-1.,1.,n)[:,None]
    D = np.broadcast_to(rows,X.shape)
    mole = [a for a,_ in sides_of_mole]+[b for _,b in sides_of_mole][::-1]
    town_line = [(-60.,port),(pier[0],port),(pier[0],pier[2]),(pier[1],pier[2]),(pier[1],quay),(9.6,quay),(12.,17.8),*[p[:2] for p in coast[1:]]]
    land = enclosed(X,D,mole)|enclosed(X,D,town_line+[(60.,40.),(-60.,40.)])
    off = np.minimum(distances(X,D,mole),distances(X,D,town_line))
    rough = np.minimum(distances(X,D,[a for a,_ in sides_of_mole])-.62,distances(X,D,[p[:2] for p in coast])-.5)       # the edge of the broken stone
    # 1 on the open sea, 0 in the harbours. The mole and the breakwater draw the line.
    x = np.concatenate(([-60.],[b[0] for _,b in sides_of_mole[::-1]],[60.]))
    y = np.concatenate(([-28.],[b[1]+1. for _,b in sides_of_mole[::-1]],[16.]))
    order = np.argsort(x)
    outside = eases((np.interp(X,x[order],y[order])-D)/2.2)
    outside = np.where(X > 9.,1.,outside)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    swell = np.sin(1.55*(.62*X+.78*D)+.9*np.sin(.23*X-.3*D))
    Z = (.28+.72*outside)*(.014*np.sin(.9*X+3.2*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(1.1*X-5.1*D+.5*np.cos(1.413*X-.841*D)))
    Z += .05*swell*outside*eases((off-.4)/3.)
    shore = np.maximum(0.,rough)
    foam = .3*np.exp(-(np.maximum(0.,off-.04+.4*lap)/.09)**2)*(1.-outside)*(D > -46.)
    foam = np.maximum(foam,outside*np.exp(-((shore+.55*lap)/(.34+.8*wild))**2))
    # Two broken lines of surf run in on the stones, with lace between them.
    for gap,width,gain in ((1.25,.17,.8),(2.35,.13,.62)):
        foam = np.maximum(foam,gain*outside*np.exp(-((shore-gap+1.1*lap)/width)**2)*eases((wild-.28)/.3))
    foam = np.maximum(foam,.85*outside*eases((bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)-.08)/.2)*np.exp(-shore/1.7))
    caps = eases((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.47)/.16)*eases((bd._fractal(.16*X,.2*D,48,2)-.0)/.2)*eases((swell+.1)/.6)
    foam = np.maximum(foam,.5*caps*outside*eases((shore-1.)/3.))
    foam = np.maximum(foam,wakes(X,D))
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    u = X*np.array([lens.scale(d,sea) for d in rows])
    fields = dict(
        Foam=np.clip(foam,0.,1.4), Harbour=.72*(1.-outside),
        Shallows=np.clip(.72*np.exp(-shore/1.5)*outside+.2*np.exp(-off/.8)*(1.-outside),0.,1.),
        Wind=np.clip(.04+.5*np.clip(.45+1.3*tide,0.,1.)*(.35+.65*np.maximum(1.-outside,eases((-8.-D)/30.)))+.1*np.maximum(0.,swell)*outside,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.03*np.maximum(0.,brink-D)))**2)*np.interp(D,(-50.,-30.,brink),(.16,.45,1.)) for label,at in (('Sunset',sunset),('Sunrise',sunrise))})
    use = np.zeros((n-1,rows.size-1),bool)
    wet = ~land|(off < .6)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= wet[i:n-1+i,j:rows.size-1+j]
    i, j = np.nonzero(use)
    m = rows.size
    used, back = np.unique(np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1),return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],(sea+Z).ravel()[used]),1).tolist()]
    ob = mesh('Κόλπος του Ηρακλείου',points,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])


def ribbon(f, line, r0, r1, z, mat, step=1):
    """A strip along a sampled line, from r0 to r1 metres on its right, draped over the ground."""
    pts = line[::step]+([line[-1]] if (len(line)-1)%step else [])
    for p,q in zip(pts,pts[1:]):
        quad = [(x,d,terrain(x,d)+z) for x,d in (beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0))]
        f.face(quad if r1 > r0 else quad[::-1],mat)


def quay_wall(f, line, low, mat, top=None, cap=.16):
    """A quay wall below a line, land on its left, with a coping of pale stone."""
    for odd,((a,b),(c,e)) in enumerate(zip(line,line[1:])):
        h, k = top if top is not None else terrain(a,b), top if top is not None else terrain(c,e)
        f.face([(a,b,low),(c,e,low),(c,e,k),(a,b,h)],mat)
        if cap:
            n = hypot(c-a,e-b)
            u, v = (e-b)/n, (a-c)/n                                          # towards the water
            o, i, w = .035, cap, .02+.008*(odd%2)                            # where two copings meet at a corner they lie at different heights
            f.face([(a+o*u,b+o*v,h-.09),(c+o*u,e+o*v,k-.09),(c+o*u,e+o*v,k+w),(a+o*u,b+o*v,h+w)],'Pale stone')
            f.face([(a+o*u,b+o*v,h+w),(c+o*u,e+o*v,k+w),(c-i*u,e-i*v,k+w),(a-i*u,b-i*v,h+w)],'Pale stone')


# --- Small boats ------------------------------------------------------------------------------

def swept_hull(f, l, beam, paint, band, sheer=1., transom=False, deck='Timber'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((paint,paint,band)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def yacht(f, l, band, wind=1., sails=True):
    """A sailing yacht, under sail or with a covered boom at her berth."""
    swept_hull(f,l,.29*l,'White paint',band,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'White paint')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Glass')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.24*l),.014*l,'White paint',.009*l,n=4)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*wind,.26*l),.012*l,'Steel',n=4)
    if not sails:
        f.tube((.05*l,0.,.27*l),(-.36*l,.045*l*wind,.285*l),.024*l,band,n=5)
        return
    for start,end,foot,head,mat in ((.05,-.4,.28,1.2,'White paint'),(.48,.09,.18,1.1,'White paint')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,wind*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 1 else mat)


def rowing_boat(f, l, paint, rng):
    """A small open boat."""
    swept_hull(f,l,.36*l,paint,rng.choice(('White paint','Red','Yellow')),1.15,deck='Sky blue')
    for u in (-.24,.02,.24):
        f.box(u*l,0.,.115*l,.07*l,.3*l,.022*l,'Timber')


def motor_boat(f, l, band):
    swept_hull(f,l,.32*l,'White paint',band,1.,True,'White paint')
    f.box(-.02*l,0.,.2*l,.3*l,.2*l,.1*l,'Glass')
    f.box(-.04*l,0.,.255*l,.34*l,.23*l,.02*l,'White paint')


def street_lamp(f, h=1., globes=2, lit=True, watt=4.):
    lathe(f,[(0.,.085*h),(.05*h,.085*h),(.08*h,.05*h),(.24*h,.022*h),(.8*h,.016*h)],'Iron',6)
    spread = .15*h if globes == 2 else 0.
    for s in ((-1,1) if globes == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*spread,0.,.82*h)],.012*h,'Iron',n=4)
        f.tube((s*spread,0.,.8*h),(s*spread,0.,.85*h),.02*h,'Iron',.045*h,n=6)
        f.lump(s*spread,0.,.92*h,.066*h,.066*h,.075*h,'Lamp glow',n=7)
    if lit:
        f.light('Lamps',(0.,-.02,.8*h),watt*h*h,.12*h,'ffc27c')


def person(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    clothes = rng.choice(('White paint','White paint','Blue','Red','Yellow','Sky blue','Green','Pink','Lavender','Navy','Orange','Turquoise'))
    legs, skin = rng.choice(('Navy','Navy','Limewash','Door','Zinc')), rng.choice(('Skin','Skin','Skin','Dark skin'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,clothes,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Hair','Hair','Timber','Straw','White paint')),.045*h,n=6)


def people(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            person(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


car_paints = ('White paint','White paint','White paint','Zinc','Red','Blue','Navy','Slate grey','Yellow','Sky blue')


def car(f, l, paint, van=False):
    """A small car or van, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Glass')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    if k < .4:
        return
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Rubber',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Bulb')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Red light')


def parasol(f, r, cloth, h=.5, table=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Timber',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 or cloth in ('White paint','Trim') else 'White paint')
    if table:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Steel',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Timber')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Timber')


def bench(f, w=.6):
    f.box(0.,0.,.12,w,.2,.05,'Marble')
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Stone')


# --- Planting --------------------------------------------------------------------------------

def palm(f, h, rng, near=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Bark',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Bark',r*.85,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • φοίνικες'+('' if near else ' • λιμάνι'))
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palm 1',rng,n=6)
    count = 20 if near else 12
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palm %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 6 if near else 4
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


def tree(f, name, family, h, r, rng, count=7, flat=.62, trunk=True):
    """Broadleaf, olive or pine crown made of sprays around a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Bark',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.5,.68)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.08),
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def pine(f, h, rng, name='Pinus pinea', count=7):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    r = .45*h
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Bark',.012*h**.7,n=5)
    tree(f,name,'Pine',h,r,rng,count,.34)


def bush(f, r, rng, bloom=None):
    """A clipped or flowering bush."""
    g = f.child(name='Terrace flowers • κήποι')
    family, tone = rng.choice((('Leaf',3),('Leaf',4),('Pine',4),('Olive',2)))
    g.spray(0.,0.,r*.55,r,r,r*.75,'%s %d'%(family,tone),rng,n=5,shades=['%s %d'%(family,i) for i in range(7)])
    if bloom is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Blossom %d'%bloom,rng,n=5,bands=2)


def cypress(f, h, rng):
    """A slim dark column of foliage."""
    f.tube((0.,0.,-.02),(0.,0.,.14*h),.025*h,'Bark',n=5)
    crown = f.child(name='Courtyard trees • κυπαρίσσια')
    first = len(crown.parts.faces)
    for i in range(6):
        t = i/5.
        r = h*(.105-.085*t**1.6)*(.8 if i == 0 else 1.)
        crown.spray(0.,0.,h*(.15+.78*t),r,r,h*.13,'Pine %d'%rng.choice((0,1,2)),rng,n=5,shades=['Pine %d'%q for q in range(4)])
    crown.finish_crown(first)


# --- Houses ----------------------------------------------------------------------------------

def window(g, u, z, w, h, rng, trim, shutter, fine=True, pediment=False):
    """A tall window in a moulded frame with louvred shutters."""
    if not fine:
        panel(g,u,-.011,z+h*.5,w+.07,h+.07,trim)
        panel(g,u,-.016,z+h*.5,w*.88,h*.92,pane(rng))
        return
    g.box(u,-.008,z+h*.5,w+.11,.036,h+.11,trim)
    panel(g,u,-.029,z+h*.5,w,h,'White paint')
    glass, state = pane(rng), rng.random()
    if state < .3:
        # Closed shutters with a line of light between them.
        for s in (-1,1):
            panel(g,u+s*w*.245,-.033,z+h*.5,w*.44,h*.94,shutter)
    else:
        for s in (-1,1):
            panel(g,u+s*w*.235,-.032,z+h*.5,w*.4,h*.94,glass)
            if state < .72:
                g.box(u+s*w*.74,-.036,z+h*.5,w*.42,.022,h*.98,shutter)
    g.box(u,-.03,z+h+.075,w+.17,.07,.04,trim)
    if pediment:
        g.prism([(u-w*.5-.09,z+h+.095),(u+w*.5+.09,z+h+.095),(u,z+h+.17)],-.055,.05,trim)


def balcony(g, u, z, w, rng, flowers=True, deep=.2, stone=False):
    g.box(u,-deep*.5-.01,z-.025,w,deep+.04,.05,'Marble')
    for s in (-1,1):
        g.box(u+s*w*.36,-deep*.32,z-.08,.045,deep*.6,.07,'Trim')
    if stone:
        g.box(u,-deep,z+.215,w,.05,.03,'Trim')
        n = max(4,round(w/.085))
        for i in range(n+1):
            g.box(u+w*(i/n-.5)*.96,-deep,z+.1,.034,.034,.2,'Trim')
    else:
        g.box(u,-deep,z+.23,w,.018,.018,'Iron')
        n = max(4,round(w/.08))
        for i in range(n+1):
            panel(g,u+w*(i/n-.5),-deep,z+.115,.012,.23,'Iron')
        for s in (-1,1):
            g.box(u+s*w*.5,-deep*.5,z+.23,.016,deep,.016,'Iron')
            g.box(u+s*w*.5,-deep,z+.12,.02,.02,.25,'Iron')
    if flowers:
        h = g.child(name='Terrace flowers • μπαλκόνια')
        for i in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.4,.4),-deep-.01,z+.19,.06,.05,.06,rng.choice(('Leaf 4','Blossom 0','Blossom 1','Leaf 3','Blossom 3')),rng,n=5,bands=2)


def awning(g, u, z, w, tone, deep=.3, plain=False):
    """Striped cloth, or one colour with a pale hem where a whole row of stripes would look like lettering."""
    n = 1 if plain else max(3,round(w/.09))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        g.face([(a,-deep,z-.15),(b,-deep,z-.15),(b,-.02,z),(a,-.02,z)],tone if plain or i%2 else 'White paint')
        g.face([(a,-deep,z-.21),(b,-deep,z-.21),(b,-deep,z-.15),(a,-deep,z-.15)],'Straw' if plain else tone if i%2 else 'White paint')


def front(f, a, b, eaves, rng, style, near, grand=False):
    """Doors, windows, balconies and string courses on the part of a wall that the camera sees."""
    look = facing(a,b)
    if look < .12:
        return
    g, w = wall_frame(f,a,b)
    if w < .55:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    foot = terrain(ox+ud*.25,od-ux*.25)
    floors = max(1,round((eaves-foot-.05)/.62))
    step, fine = (eaves-foot-.08)/floors, near and look > .27
    bays = max(1,int(w/(.58 if look > .27 else .85)))
    trim, shutter, plinth, cover = style
    lift = .004 if abs(ux) > .7 else 0.                                    # the mouldings of two walls meet at the corner
    def free(u, z):
        x, d = ox+ux*u+ud*.14, od+ud*u-ux*.14
        return height_at(x,d) < z and visible(x,d,z+.3)
    mid = bays//2 if bays%2 else -1
    for j in range(floors):
        z = foot+step*j
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not free(u,z+.3):
                continue
            if not j:
                k = rng.random()
                if k < .4 or grand:
                    arch(g.child(u,0.,z),.32,.34,.13,.045,trim,rng.choice(('Door',shutter,panes[4],panes[3],panes[5])),n=6)
                else:
                    g.box(u,-.006,z+.27,.4,.034,.56,trim)
                    panel(g,u,-.034,z+.25,.31,.48,rng.choice(('Door',panes[4],panes[5],panes[3],panes[5])))
                    if fine and k > .78:
                        awning(g,u,z+.58,.48,rng.choice(('Green','Red','Blue','Orange')))
            elif fine and ((grand and j == 1) or i == mid or rng.random() < .4):
                window(g,u,z+.05,.21,.42,rng,trim,shutter,True,grand and j == 1)
                balcony(g,u,z+.03,min(.5,w/bays*.88),rng,rng.random() < .4,stone=grand)
                if cover and not grand and rng.random() < .62:
                    awning(g,u,z+.59,min(.5,w/bays*.88)+.05,cover,.27)
            else:
                window(g,u,z+.16,.2,.31,rng,trim,shutter,fine)
        if fine and j:
            g.box(0.,-.012,z-.015+lift,w,.035,.035,trim)
    if fine:
        # The plinth, corner stones and a heavy cornice on dentils.
        g.box(0.,-.012,foot+.05+lift,w,.03,.12,plinth)
        for s in (-1,1):
            for i in range(int((eaves-foot-.2)/.2)):
                if free(s*(w*.5-.06),foot+.1+.2*i):
                    g.box(s*(w*.5-(.06 if i%2 else .045)),-.012-.5*lift,foot+.2+.2*i+lift,.12 if i%2 else .09,.03,.13,trim)
        g.box(0.,-.045,eaves-.03+lift,w,.13,.06,trim)
        g.box(0.,-.029,eaves-.09+lift,w,.08,.05,trim)
        for i in range(int(w/.13)):
            g.box(w*((i+.5)/int(w/.13)-.5),-.055,eaves-.09,.045,.07,.045,trim)


def washing(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Iron',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Iron',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],
               rng.choice(('White paint','White paint','White paint','Red','Sky blue','Yellow','Pink','Turquoise','Blue','Lavender')))


def pergola(f, w, l, rng, bloom):
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'Timber')
        f.box(x,0.,.49,.04,l+.08,.04,'Timber')
    n = round(l/.09)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.045,.018,'Straw')
    f.box(0.,0.,.17,.32,.22,.025,'Timber')
    if bloom:
        g = f.child(name='Bougainvillea • ταράτσες')
        tone = [f'Blossom {i}' for i in range(4)]
        for i in range(4):
            g.spray(-w*.5+rng.uniform(-.02,.16),l*rng.uniform(-.5,.5),rng.uniform(.3,.6),.17,.17,.15,tone[rng.randint(0,2)],rng,n=5,shades=tone)


def pot(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,'Clay',r,n=7)
    f.child(name='Terrace flowers • γλάστρες').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Leaf 2','Leaf 3','Olive 3','Blossom 0','Blossom 2','Leaf 4')),rng,n=6,bands=3)


def skylight(f, w, l):
    """A glazed light over a stair well."""
    f.box(0.,0.,.07,w,l,.14,'Limewash')
    r = min(w,l)*.46
    for a,b,c in (((-w*.5,-l*.5),(w*.5,-l*.5),0),((w*.5,-l*.5),(w*.5,l*.5),1),((w*.5,l*.5),(-w*.5,l*.5),2),((-w*.5,l*.5),(-w*.5,-l*.5),3)):
        p, q = [(x*(1.-2.*r/w*.98),d*(1.-2.*r/l*.98)) for x,d in (a,b)]
        f.face([(*a,.14),(*b,.14),(*q,.14+r*.7),(*p,.14+r*.7)],panes[2] if c%2 else panes[0])
        f.tube((*a,.145),(*p,.145+r*.7),.012,'White paint',n=4)


def water_tank(g, rng):
    tone = rng.choice(('White paint','White paint','Sky blue','Zinc'))
    if rng.random() < .6:
        g.tube((0.,0.,.05),(0.,0.,.27),.1,tone,n=8)
        g.box(0.,0.,.025,.2,.2,.05,'Stone')
    else:
        g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
        g.box(0.,0.,.04,.16,.12,.08,'Stone')


def aerial(g):
    g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinc',n=3)
    for k,w in ((.6,.12),(.55,.17),(.5,.22)):
        g.box(0.,0.,k,w,.008,.008,'Zinc')


def dish(g):
    g.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinc',n=3)
    g.tube((0.,0.,.15),(.035,-.05,.18),.09,'White paint',.085,n=8)


def heater(g):
    """A solar water heater, as on every roof of Crete: a dark collector below a white tank."""
    for s in (-1,1):
        g.face([(s*.1-.09,-.17,.05),(s*.1+.09,-.17,.05),(s*.1+.09,.1,.29),(s*.1-.09,.1,.29)],'Collector')
        g.beam((s*.17,.13,0.),(s*.17,.13,.3),.02,.02,'Zinc')
    g.tube((-.2,.14,.33),(.2,.14,.33),.068,'White paint',n=8)


def stack(g, rng):
    g.box(0.,0.,.16,.15,.15,.32,rng.choice(('Limewash','Limewash','Tile floor')))
    g.box(0.,0.,.34,.21,.21,.04,'Clay')


def roof_life(f, room, z, rng, near):
    """What stands on the flat roofs: washing, tanks, aerials, awnings, chairs and pots."""
    room = inset(room,.2)
    if len(room) < 3 or area(room) < .25:
        return
    xs, ds = [p[0] for p in room], [p[1] for p in room]
    taken = []
    def place(r):
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if within(room,x,d) and height_at(x,d) < z+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return f.child(x,d,z,rng.uniform(-24.,24.))
    size = area(room)
    for chance,r,draw in (
            (.36*(size > .9),.5,lambda g: washing(g,rng.uniform(.8,1.2),rng)),
            (.28*(size > 1.3 and near),.5,lambda g: pergola(g,.8,.66,rng,rng.random() < .55)),
            (.26*(size > 1.2),.3,lambda g: skylight(g,.5,.4)),
            (.2*near,.34,lambda g: parasol(g,.34,rng.choice(('White paint','Red','Turquoise','Yellow','Green')))),
            (.4,.17,lambda g: water_tank(g,rng)),
            (.4,.1,lambda g: aerial(g)),
            (.36,.12,lambda g: dish(g)),
            (.72,.3,lambda g: heater(g)),
            (.34,.3,lambda g: heater(g)),
            (.16,.13,lambda g: stack(g,rng))):
        if rng.random() < chance:
            g = place(r)
            if g:
                draw(g)
    if near:
        for _ in range(rng.choice((0,1,2,3,4))):
            g = place(.09)
            if g:
                pot(g,.06,rng)


def terrace(f, loop, z, h, wall_mat, floor_mat, rail=.17, edge=.075):
    """A flat-roofed block. Its parapet hides a paved terrace. Returns the outline of the terrace."""
    inner = inset(loop,edge)
    if len(inner) != len(loop):
        prism(f,loop,z,h,wall_mat,floor_mat)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],wall_mat)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],'Trim')
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],wall_mat)
    f.face([(*p,h) for p in inner],floor_mat)
    return inner


floors_of_terraces = ('Tile floor','Tile floor','Pale tile floor','Terrazzo','Limewash','Roof felt','Tile floor')
shutters = ('Green shutter','Blue shutter','Brown shutter','Blue shutter','Green shutter','White paint')


def house(f, plot, eaves, rng, tone, near=True, flat=None, grand=False, tile=None):
    """One house: a painted front with balconies below a lived-in terrace or a tiled roof."""
    x, d = middle(plot)
    low = min(terrain(*p) for p in plot)-.2
    flat = rng.random() < .55 if flat is None else flat
    style = rng.choice(('Trim','Trim','Pale stone','White paint')), rng.choice(shutters), rng.choice(('Stone','Grey stone','Pale stone')), rng.choice(('Green','Blue','Orange','Straw','Straw','Yellow','Sky blue',None))
    lines = sides(plot)
    slope = rng.uniform(.34,.42)
    if flat:
        deck = terrace(f,plot,low,eaves,tone,rng.choice(floors_of_terraces))
        rising = []
    else:
        span = [hypot(b[0]-a[0],b[1]-a[1])*(.4 if height_at((a[0]+b[0])*.5-u*.4,(a[1]+b[1])*.5-v*.4) > eaves-.8 else 1.)
                for (a,b),(u,v,_) in zip(zip(plot,plot[1:]+plot[:1]),lines)]
        main = max(range(len(plot)),key=span.__getitem__)
        gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < .3 and not grand else set()
        rising = [i for i in range(len(plot)) if i not in gables]
        if len(rising) < 2:
            gables, rising = set(), list(range(len(plot)))
        for i,(a,b) in enumerate(zip(plot,plot[1:]+plot[:1])):
            crest = [(p,q,eaves+slope*h) for p,q,h in gable_breaks(lines,rising,a,b)] if i in gables else []
            f.face([(*a,low),(*b,low),(*b,eaves),*reversed(crest),(*a,eaves)],tone)
        tiled_roof(f,plot,eaves,slope,gables,tile or rng.choice(tiles),.088+.005*(round(31*x+17*d)%7))
    if not in_frame(x,d,eaves):
        return
    for a,b in zip(plot,plot[1:]+plot[:1]):
        front(f,a,b,eaves,rng,style,near,grand)
    if flat:
        if not deck:
            return
        if rng.random() < .55 and area(deck) > 1.7:
            # The stairs end in a small room on the roof.
            part = tidy(inset(halve(deck,rng)[rng.randrange(2)],.012))
            if part and area(part) > .4:
                rise = eaves+rng.uniform(.48,.6)
                mark(part,rise)
                upper = terrace(f,part,eaves,rise,rng.choice((tone,'Limewash','Limewash')),rng.choice(('Tile floor','Terrazzo','Pale tile floor')),.07,.05)
                for a,b in zip(part,part[1:]+part[:1]):
                    if facing(a,b) > .35 and height_at((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                        g, w = wall_frame(f,a,b)
                        if w > .5:
                            panel(g,-w*.2,-.008,eaves+.21,.17,.38,rng.choice((style[1],'Door',pane(rng,True))))
                            if w > .9:
                                window(g,w*.22,eaves+.17,.2,.2,rng,'Trim',style[1],False)
                if upper and rng.random() < .5:
                    roof_life(f,upper,rise,rng,False)
        roof_life(f,deck,eaves,rng,near)
        return
    ridge = eaves+slope*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    if rng.random() < .75:
        px, pd = x+rng.uniform(-.4,.4), d+rng.uniform(-.4,.4)
        if within(plot,px,pd,.3):
            f.box(px,pd,ridge+.05,.2,.18,.56,rng.choice(('Limewash','Limewash','Tile floor')))
            f.box(px,pd,ridge+.34,.27,.25,.05,'Trim')
            f.box(px,pd,ridge+.41,.13,.11,.09,'Clay')


taken_plots = []


def reserve(loop, margin=.0):
    """Keep a plot free of houses."""
    x, d = middle(loop)
    taken_plots.append([(x+(p-x)*(1.+margin/max(.1,hypot(p-x,q-d))),d+(q-d)*(1.+margin/max(.1,hypot(p-x,q-d)))) for p,q in loop])


def free(loop, step=.35):
    """Whether a plot is clear of the monuments."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    for x in np.arange(min(xs),max(xs)+.01,step).tolist():
        for d in np.arange(min(ds),max(ds)+.01,step).tolist():
            if within(loop,x,d,-.02) and any(encloses(r,x,d) for r in taken_plots):
                return False
    return True


def lanes(loop, rng, block, street):
    """Cut a quarter into blocks with narrow lanes between them."""
    if len(loop) < 3:
        return []
    if area(loop) < block*rng.uniform(.8,1.5):
        return [loop]
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,.1)
    u, v = cos(way), sin(way)
    x, d = middle(loop)
    c = x*u+d*v+rng.uniform(-.12,.12)*size
    return lanes(clip(loop,u,v,c-street*.5),rng,block,street)+lanes(clip(loop,-u,-v,-c-street*.5),rng,block,street)


def row_of_houses(parts, high, rng, name, tones, near, flat=.8):
    """Build houses from near to far, so that every one knows what stands before it."""
    todo, tint = [], None
    for p in sorted(parts,key=lambda p: middle(p)[1]):
        x, d = middle(p)
        if not in_frame(x,d,0.,4.):
            continue
        todo.append((p,terrain(x,d)+high(x,d)+rng.uniform(-.14,.04)))
    for p,h in todo:
        mark(p,h)
    for p,h in todo:
        x, d = middle(p)
        tint = rng.choice([t for t in tones if t != tint])
        house(Frame('%s %d'%(name,int((d+70.)/6.))),p,h,rng,tint,near(x,d),rng.random() < flat)


# --- The Koules ------------------------------------------------------------------------------

length, breadth, round_r = 6., 6.5, 2.9      # the high part along its axis and across it, and the round bastion
roof, low_roof = 1.95, 1.28


def swell(loop, t):
    """Move the corners of a convex outline outwards along their mitres."""
    out = []
    for i,p in enumerate(loop):
        a, b = loop[i-1], loop[(i+1)%len(loop)]
        m, n = hypot(p[0]-a[0],p[1]-a[1]), hypot(b[0]-p[0],b[1]-p[1])
        u, v = ((p[1]-a[1])/m,(a[0]-p[0])/m), ((b[1]-p[1])/n,(p[0]-b[0])/n)
        k = t/(1.+u[0]*v[0]+u[1]*v[1])
        out.append((p[0]+k*(u[0]+v[0]),p[1]+k*(u[1]+v[1])))
    return out


def battered(f, loop, levels, mat, skip=()):
    """Walls over an outline as rings of (height, metres outwards)."""
    rings = [[(*p,z) for p in swell(loop,t)] for z,t in levels]
    for low,high in zip(rings,rings[1:]):
        for i in range(len(loop)):
            if i not in skip:
                j = (i+1)%len(loop)
                f.face([low[i],low[j],high[j],high[i]],mat)


def merlon(g, u, z, w, thick, high):
    """A broad tooth of the crown with a low pointed top."""
    a, b, e = u-w*.5, u+w*.5, z+high
    v = [(a,0.,z),(b,0.,z),(b,thick,z),(a,thick,z),(a,0.,e),(b,0.,e),(b,thick,e),(a,thick,e),(u,thick*.5,e+.4*w)]
    g.shape(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Fort stone')
    g.shape(v,[(4,5,8),(5,6,8),(6,7,8),(7,4,8)],'Pale stone')


def breastwork(f, a, b, z, count, ports=(), thick=.36, low=.23, high=.2):
    """The crown of a straight wall: a solid band with pointed merlons, cut by gun ports. Mitred at both ends."""
    g, w = wall_frame(f,a,b,z)
    edges = [-w*.5]+[v for p in ports for v in (p-.17,p+.17)]+[w*.5]
    for i in range(0,len(edges),2):
        p, q = edges[i], edges[i+1]
        c, e = p+(thick if i == 0 else .05), q-(thick if i == len(edges)-2 else .05)
        v = [(p,0.,0.),(q,0.,0.),(e,thick,0.),(c,thick,0.),(p,0.,low),(q,0.,low),(e,thick,low),(c,thick,low)]
        g.shape(v,[(0,1,5,4),(2,3,7,6)]+[(1,2,6,5)]*(i < len(edges)-2)+[(3,0,4,7)]*(i > 0),'Fort stone')
        g.shape(v,[(4,5,6,7)],'Pale stone')
    for p in ports:
        g.face([(p-.17,0.,.03),(p+.17,0.,.03),(p+.12,thick,.03),(p-.12,thick,.03)],'Stone')
        g.face([(p-.17,0.,0.),(p+.17,0.,0.),(p+.17,0.,.03),(p-.17,0.,.03)],'Fort stone')
    for i in range(count):
        u = (w-1.)*(i/(count-1)-.5)
        if all(abs(u-p) > .3 for p in ports):
            merlon(g,u,low,.27,thick-.06,high)
    return g, w


def round_crown(f, r, z, a0, a1, count, thick=.52, rise=.42, gap=.2):
    """The thick crown of the round bastion between two angles, cut by embrasures for heavy guns."""
    q, low, m = r-thick, .1, 40
    def arc(s, h):
        return [(s*cos(a0+(a1-a0)*i/m),s*sin(a0+(a1-a0)*i/m),h) for i in range(m+1)]
    rings = [arc(r,z),arc(r,z+low),arc(q,z+low),arc(q,z)]
    for k,mat in enumerate(('Fort stone','Stone','Fort stone')):
        f.shape(rings[k]+rings[k+1],[(i,i+1,m+2+i,m+1+i) for i in range(m)],mat)
    at = [a0+(a1-a0)*(k+.5)/count for k in range(count)]
    starts, ends = [a0]+[a+gap/r for a in at], [a-gap/r for a in at]+[a1]
    for k,(b,c) in enumerate(zip(starts,ends)):
        p, e = b-(.45*gap/r if k else 0.), c+(.45*gap/r if k < count else 0.)           # the openings are narrower inside
        s = max(2,round((c-b)*r/.24))
        v = []
        for i in range(s+1):
            t, w = b+(c-b)*i/s, p+(e-p)*i/s
            v += [(r*cos(t),r*sin(t),z+low),(r*cos(t),r*sin(t),z+rise-.12),(q*cos(w),q*sin(w),z+rise),(q*cos(w),q*sin(w),z+low)]
        f.shape(v,[(4*i,4*i+4,4*i+5,4*i+1) for i in range(s)]+[(4*i+2,4*i+6,4*i+7,4*i+3) for i in range(s)]+[(0,1,2,3),(4*s+3,4*s+2,4*s+1,4*s)],'Fort stone')
        f.shape(v,[(4*i+1,4*i+5,4*i+6,4*i+2) for i in range(s)],'Pale stone')
    return at


def gun(f):
    """An old iron gun on its carriage, its muzzle towards -d."""
    for s in (-1,1):
        f.box(s*.06,.05,.07,.03,.24,.09,'Timber')
        for d in (-.03,.13):
            f.tube((s*.07,d,.04),(s*.1,d,.04),.04,'Iron',n=6)
    f.tube((0.,.17,.14),(0.,-.3,.17),.045,'Iron',.032,n=7)


def gun_port(g, u, z, w, h, muzzle=True):
    """A splayed opening for a gun low in the wall, with a frame of paler stone."""
    a = g.child(u,0.,z)
    arch(a,w,h*.55,h*.45,.07,'Pale stone','Shade',7,.6)
    if muzzle:
        a.tube((0.,.02,.42*h),(0.,-.1,.44*h),.04,'Iron',.036,n=7)


def lion(g, w):
    """The winged lion of Saint Mark with his paw on the book, in relief on a framed marble slab."""
    k, M = w/1.5, 'Marble'
    h = .98*k
    g.box(0.,-.02,0.,w,.05,h,'Marble shade')
    for s in (-1,1):
        g.box(s*(w*.5+.03*k),-.04,0.,.07*k,.1,h+.15*k,'Old marble')
        g.box(0.,-.043,s*(h*.5+.035*k),w-.01,.1,.075*k,'Old marble')
    g.box(0.,-.07,h*.5+.1*k,w+.26*k,.16,.05*k,'Pale stone')
    def p(x, z, out=.1):
        return x*k, -out, z*k
    g.box(*p(0.,-.42,.06),1.34*k,.06,.05*k,M)
    g.lump(*p(.1,-.03,.08),.34*k,.07,.125*k,M,n=10,bands=4)                             # body and chest
    g.lump(*p(-.2,.01,.09),.17*k,.08,.165*k,M,n=9,bands=4)
    g.tube((-.32*k,-.045,.19*k),(-.32*k,-.075,.19*k),.215*k,'Old marble',n=16)           # nimbus, mane, head and muzzle
    g.lump(*p(-.31,.15,.1),.165*k,.06,.18*k,'Old marble',n=9,bands=4)
    g.lump(*p(-.335,.18,.13),.1*k,.07,.115*k,M,n=8,bands=4)
    g.lump(*p(-.36,.135,.18),.055*k,.045,.045*k,M,n=6,bands=3)
    for s in (-1,1):
        g.lump(*p(-.335+s*.07,.285,.13),.03*k,.03,.035*k,M,n=5,bands=2)
    for a,b,c in (((-.22,-.06),(-.25,-.22),(-.27,-.39)),((-.24,-.04),(-.39,-.08),(-.5,-.13)),((.36,-.05),(.46,-.2),(.4,-.39)),((.26,-.08),(.24,-.23),(.16,-.39))):
        g.tube(p(*a),p(*b),.062*k,M,.045*k,n=6)
        g.tube(p(*b),p(*c),.045*k,M,.036*k,n=6)
        g.lump(*p(c[0]-.03,c[1]-.005,.1),.06*k,.045,.034*k,M,n=6,bands=2)
    g.line([p(.42,.02),p(.56,.08),p(.62,.22),p(.55,.33),p(.62,.4)],.022*k,M,n=5)
    g.lump(*p(.63,.41),.05*k,.03,.05*k,M,n=5,bands=2)
    for i in range(6):                                                                   # the wing, feather by feather
        a, l = radians(20.+13.*i), (.6,.62,.6,.55,.47,.36)[i]
        x, z, n = -.1+.02*i, .04+.012*i, .052
        tip = x+l*cos(a), z+l*sin(a)
        u, v = -sin(a)*n, cos(a)*n
        o = .11+.009*i
        g.shape([p(x-u*.5,z-v*.5,o),p(x+.6*(tip[0]-x)-u,z+.6*(tip[1]-z)-v,o+.02),p(*tip,o),p(x+.6*(tip[0]-x)+u,z+.6*(tip[1]-z)+v,o+.02),p(x+u*.5,z+v*.5,o)],[(0,1,2,3,4)],M if i%2 else 'Old marble')
    for s in (-1,1):                                                                     # the open book
        g.shape([p(-.54,-.2,.13),p(-.54+s*.11,-.18,.09),p(-.54+s*.11,.02,.09),p(-.54,0.,.13)],[(0,1,2,3) if s > 0 else (3,2,1,0)],'Limewash')


def light_tower(f, x, d):
    """The round lighthouse on the northern corner of the roof."""
    g = f.child(x,d,roof)
    lathe(g,[(0.,.5),(.14,.5),(.17,.44),(1.5,.36)],'Inner stone',26,lid=False)
    for z in (.62,1.08):
        r = .44-.08*(z-.17)/1.33
        lathe(g,[(z-.03,r-.01),(z,r+.028),(z+.03,r-.01)],'Pale stone',26,lid=False)
    lathe(g,[(1.44,.36),(1.52,.45),(1.6,.45)],'Pale stone',26)
    for i in range(14):
        a = 2*pi*i/14
        g.tube((.42*cos(a),.42*sin(a),1.6),(.42*cos(a),.42*sin(a),1.79),.009,'Iron',n=4)
    ring = [(.42*cos(2*pi*i/20),.42*sin(2*pi*i/20),1.79) for i in range(21)]
    g.line(ring,.012,'Iron',n=4)
    lathe(g,[(1.6,.24),(1.7,.24)],'Dark green',12,lid=False)
    lathe(g,[(1.7,.2),(1.98,.2)],'Lamp glow',12,lid=False)
    for i in range(8):
        a = 2*pi*i/8
        g.tube((.225*cos(a),.225*sin(a),1.7),(.225*cos(a),.225*sin(a),1.98),.013,'Dark green',n=4)
    lathe(g,[(1.98,.28),(2.03,.28),(2.12,.17),(2.2,.07)],'Dark green',12)
    g.lump(0.,0.,2.24,.05,.05,.05,'Gold',n=7)
    for a,z,w,h in ((-62.,.02,.2,.42),(-20.,.72,.13,.2),(-95.,1.16,.12,.18)):
        r = .44-.08*(z-.1)/1.33
        arch(g.child(0.,0.,z,a+90.).child(0.,-r+.006,0.),w,h*.62,h*.38,.035,'Pale stone','Door' if z < .1 else 'Shade',6)
    g.light('Φάρος',(.0,-.5,1.9),5.,.2,'ffd9a0')


def fort(rng):
    """The high part with the lion and the sea gate, the round bastion with its guns, and what stands on the roofs."""
    f = Frame('Κούλες',*koules,0.,axis)
    l, b = length*.5, breadth*.5
    block = [(-l,-b),(l,-b),(l,b),(-l,b)]
    m = 28
    bow = [(-l+round_r*cos(pi/2+pi*i/m),round_r*sin(pi/2+pi*i/m)) for i in range(m+1)]
    foot = -.02
    battered(f,block,((foot,.3),(1.,0.)),'Fort stone')
    battered(f,block,((1.1,0.),(roof,0.)),'Fort stone')
    battered(f,bow,((foot,.32),(.66,0.)),'Fort stone',{m})
    battered(f,bow,((.74,0.),(low_roof,0.)),'Fort stone',{m})
    # The cordons: a round moulding of pale stone all the way round both parts.
    for loop,z in ((swell(block,.012)+swell(block,.012)[:1],1.05),(swell(bow,.012),.7)):
        f.line([(*p,z) for p in loop],.066,'Pale stone',n=7)
    # Roofs.
    f.face([(*p,roof) for p in swell(block,-.35)],'Pale paving')
    e = f.child(-l,0.,0.)
    e.face([((round_r-.5)*cos(pi/2+pi*i/24),(round_r-.5)*sin(pi/2+pi*i/24),low_roof) for i in range(25)],'Pale paving')
    guns = {0:(-1.9,-.15,1.55), 1:(-1.4,.9), 2:(-1.6,.6), 3:()}
    counts = {0:11, 1:12, 2:11, 3:12}
    corners = swell(block,0.)
    for i in range(4):
        breastwork(f,corners[i],corners[(i+1)%4],roof,counts[i],guns[i])
    for x,d in swell(block,-.17):
        g = f.child(x,d,roof+.23)
        g.box(0.,0.,.13,.36,.36,.27,'Fort stone')
        for s,t in ((0,1),(1,2),(2,3),(3,0)):
            c = [(-.18,-.18),(.18,-.18),(.18,.18),(-.18,.18)]
            g.face([(*c[s],.265),(*c[t],.265),(0.,0.,.42)],'Pale stone')
    at = round_crown(e,round_r,low_roof,pi/2,3*pi/2,6)
    for a in at:
        gun(e.child((round_r-.72)*cos(a),(round_r-.72)*sin(a),low_roof,degrees(a)+90.))
    for i,ports in guns.items():
        g, w = wall_frame(f,corners[i],corners[(i+1)%4],roof)
        for u in ports:
            gun(g.child(u,.55,0.))
    # The long wall towards the open sea: gate, lion, gun ports, water spouts.
    g, w = wall_frame(f,*corners[:2])
    lion(g.child(.1,-.0,1.55),1.6)
    gate = g.child(.1,-.27,0.)
    gate.box(0.,.12,.52,1.02,.3,1.04,'Pale stone')
    gate.box(0.,.1,1.0,1.2,.36,.09,'Marble')
    arch(gate.child(0.,-.036,.02),.52,.5,.24,.075,'Marble','Door',10)
    for i in range(3):
        gate.box(0.,-.12-.13*i,.075-.025*i,.95+.16*i,.18,.05,'Stone')
    lean = lambda z: -.3*(1.-z)
    for u in (-2.35,-1.4,1.55,2.5):
        gun_port(g.child(0.,lean(.36)-.01,0.),u,.24,.3,.34)
    for u in (-2.6,-1.35,1.6,2.6):
        gun_port(g.child(0.,-.0,0.),u,1.36,.22,.26,False)
    for i in range(4):
        h, w = wall_frame(f,corners[i],corners[(i+1)%4],0.)
        for k in range(7):
            h.box(w*((k+.5)/7-.5),-.07,roof-.1,.08,.2,.07,'Pale stone')
    # The short wall over the round bastion has a door on its platform.
    g, w = wall_frame(f,corners[3],corners[0])
    arch(g.child(-.5,-.01,low_roof),.34,.36,.17,.06,'Pale stone','Door',8)
    for u in (-2.1,.7,2.1):
        gun_port(g,u,low_roof+.18,.2,.24,False)
    # The round bastion: great ports for guns near the water, small ones above them.
    for i in range(6):
        a = pi/2+pi*(i+.5)/6
        g = e.child(0.,0.,0.,degrees(a)+90.)
        gun_port(g.child(0.,-round_r-.32*(1.-.3/.66)-.004,0.),0.,.12,.38,.42)
        if i%2:
            gun_port(g.child(0.,-round_r+.004,0.),0.,.9,.2,.24,False)
    for i in range(12):
        a = pi/2+pi*(i+.5)/12
        e.child(0.,0.,0.,degrees(a)+90.).box(0.,-round_r-.07,low_roof-.09,.08,.2,.07,'Pale stone')
    mark([local(f,*p) for p in block],roof+.3)
    mark([local(f,*p) for p in bow],low_roof+.3)
    on_the_roof(f,rng)


def on_the_roof(f, rng):
    """The light, the flag, the vents of the vaults, the stump of the minaret and the ramp for the guns."""
    light_tower(f,-1.95,-2.1)
    r = f.child(0.,0.,roof)
    for x,d in ((-.7,-1.9),(-.7,1.7),(.9,1.9),(2.1,-1.8),(-2.2,.6)):
        lathe(r.child(x,d),[(0.,.24),(.13,.24),(.13,.15),(.02,.14)],'Stone',14,lid=False)
        r.face([(x+.145*cos(2*pi*i/10),d+.145*sin(2*pi*i/10),.025) for i in range(10)],'Shade')
    g = r.child(1.9,.55)                                                                 # the ramp comes up from the gate
    g.face([(-.42,-1.02,.012),(.42,-1.02,.012),(.42,1.02,.012),(-.42,1.02,.012)],'Shade')
    for s in (-1,1):
        g.box(s*.5,0.,.11,.16,2.36,.22,'Fort stone')
        g.box(s*.5,0.,.235,.2,2.4,.035,'Pale stone')
    g.box(0.,1.1,.1,.84,.16,.2,'Fort stone')
    g = r.child(.2,2.05)                                                                 # what is left of the minaret
    lathe(g,[(0.,.36),(.34,.36),(.44,.25),(1.02,.235)],'Fort stone',8)
    lathe(g,[(1.02,.28),(1.09,.28)],'Pale stone',8)
    g = r.child(-1.75,1.95)                                                              # the guard room with its low dome
    g.box(0.,0.,.27,.95,.95,.54,'Inner stone')
    g.box(0.,0.,.56,1.05,1.05,.05,'Pale stone')
    lathe(g,[(.585,.44),(.66,.43),(.76,.37),(.86,.25),(.91,.1)],'Limewash',16)
    arch(g.child(0.,-.477,.01),.26,.27,.13,.04,'Pale stone','Door',7)
    for x,d in ((.35,-2.45),(-.2,-2.5),(2.5,-2.4)):
        for i,j,k in ((0,0,0),(1,0,0),(0,1,0),(1,1,0),(.5,.5,1)):
            r.lump(x+.085*i,d+.085*j,.045+.068*k,.045,.045,.045,'Iron',n=6,bands=3)
    r.tube((.35,-.35,0.),(.35,-.35,3.1),.036,'White paint',.02,n=8)
    r.box(.35,-.35,.06,.3,.3,.12,'Marble')
    r.lump(.35,-.35,3.13,.05,.05,.05,'Gold',n=7)
    flag('Γαλανόλευκη • Κούλες',*local(r,.35,-.35),roof+2.02,1.52,166.)
    spots = []
    for x,d,n in ((-.4,-1.2,2),(.9,-2.35,2),(-1.2,-.5,1),(1.1,-1.,3),(1.2,1.,2),(.2,.8,1),(-1.3,1.1,2),(2.4,-1.3,1),(-1.2,-2.5,1),(.7,2.5,2)):
        spots.append((*local(f,x,d),roof,n))
    for x,d,n in ((-3.9,-.9,2),(-4.3,.6,1),(-3.7,1.3,2),(-4.9,-.3,1),(-3.6,-1.8,1)):
        spots.append((*local(f,x,d),low_roof,n))
    people('Κούλες • επισκέπτες',spots,rng,.31)


def flag(name, x, d, z, w, turn):
    """The flag of Greece: nine stripes and a cross in the canton, streaming from a pole in the direction of turn."""
    h, cols, rows = w*2/3., 27, 18
    a, b = cos(radians(turn)), sin(radians(turn))
    def silk(i, j):
        u, v = i/cols, j/rows
        wave = w*(.075*sin(6.6*u+.9*v)*u**.7+.02*sin(14.*u-1.3*v)*u)
        s = w*u*(.965-.02*v)
        return xyz(x+a*s-b*wave,d+b*s+a*wave,z+h*v-.075*w*u*u+.03*w*sin(5.9*u)*u)
    cloth = grid_mesh(name,cols,rows,silk,['Greek blue','White paint'])
    for k,p in enumerate(cloth.data.polygons):
        i, j = divmod(k,rows)
        stripe = (rows-1-j)//2
        white = stripe%2
        if i < 10 and stripe < 5:
            white = i in (4,5) or stripe == 2
        p.material_index = int(white)
    cloth['breeze'] = 1.


# --- The mole and the breakwater -------------------------------------------------------------

def in_view(x, d, z=0.):
    return abs(lens.see(x,d,z)[0]) < 25.4


def boulder(f, x, d, z, r, rng, mat):
    """An angular block of quarry stone."""
    g = f.child(x,d,z,rng.uniform(0.,360.))
    a, b = r*rng.uniform(.8,1.25), r*rng.uniform(.6,.95)
    tip = rng.uniform(-.35,.35)*r
    v = []
    for q,s in ((-.62,1.),(.5*rng.uniform(.8,1.25),rng.uniform(.62,.86))):
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            v.append((i*a*s*rng.uniform(.74,1.12)+tip*(q > 0),j*b*s*rng.uniform(.74,1.12),q*r*rng.uniform(.8,1.15)+tip*.45*i*(q > 0)))
    g.shape(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6),(4,6,7)],mat)


def armour(name, line, rng, wide=1.25, step=.2, count=4, big=(.17,.36)):
    """Quarry stone tipped along a sampled line, on its right hand, from the kerb down into the water."""
    f = Frame(name)
    for p in line[::max(1,round(step/.2))]:
        if not in_view(*p[:2]):
            continue
        for _ in range(count):
            o = wide*rng.random()**.8
            r = rng.uniform(*big)*(1.-.18*o/wide)
            x, d = beside(p,o+.12)
            z = sea+.06+(.62*(1.-(o/wide)**.9))+rng.uniform(-.07,.09)
            low = o > .7*wide or rng.random() < .15
            boulder(f,x+rng.uniform(-.08,.08),d+rng.uniform(-.08,.08),z,r,rng,'Wet rock' if low and rng.random() < .75 else rng.choice(('Rock','Rock','Pale rock','Grey stone')))


def moles(rng):
    """The paved mole round the fort and the head of the breakwater, with kerbs, lamps, benches and the wave wall."""
    f, g = Frame('Road bed'), Frame('Μώλος')
    fine = 6
    def spline(points):
        out = []
        for i in range(len(points)-1):
            p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
            for j in range(fine):
                t = j/fine
                out.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
        return out+[points[-1]]
    outer, inner = spline([a for a,_ in sides_of_mole]), spline([b for _,b in sides_of_mole])
    for i in range(len(outer)-1):
        f.face([(*outer[i],0.),(*inner[i],0.),(*inner[i+1],0.),(*outer[i+1],0.)],'Concrete' if i >= (tail+1)*fine else 'Pale paving')
    quay_wall(g,outer[::-1],sea-.4,'Quay stone',0.,.2)
    quay_wall(g,inner,sea-.4,'Quay stone',0.,.2)
    armour('Βράχια του Κούλε',[p for p in seaward if p[0] > -6.4 and p[1] < 17.4],rng)
    armour('Βράχια του λιμενοβραχίονα',[p for p in seaward if p[0] <= -6.4],rng,1.5,.2,4,(.2,.42))
    # The wave wall of the breakwater, with a sloping top.
    start = tail*fine
    w = Frame('Λιμενοβραχίονας')
    ends = []
    for i in range(start,len(outer)):
        p, q = outer[max(0,i-1)], outer[min(len(outer)-1,i+1)]
        n = hypot(q[0]-p[0],q[1]-p[1])
        u, v = -(q[1]-p[1])/n, (q[0]-p[0])/n                                          # to the right of the line: the sea
        x, d = outer[i]
        ends.append([(x-u*.24,d-v*.24,0.),(x-u*.24,d-v*.24,.27),(x-u*.5,d-v*.5,.34),(x-u*.5,d-v*.5,0.)])
    for a,b in zip(ends,ends[1:]):
        for k in range(3):
            w.face([a[k],a[k+1],b[k+1],b[k]][::-1],'Limewash' if k == 1 else 'Concrete')
    w.face(ends[0][::-1],'Concrete')
    # Lamps, benches and bollards.
    s = Frame('Μώλος • φανάρια')
    k = 0
    for i in range(6,len(harbourside)-4,11):
        p = harbourside[i]
        x, d = beside(p,-.34)
        if not in_view(x,d) or -4.4 < x < 5.4:
            continue
        k += 1
        street_lamp(s.child(x,d,0.,degrees(p[2])),1.12,2,lit=x > -19. and k%2 == 1,watt=4.6)
    for i in range(9,len(harbourside)-4,7):
        p = harbourside[i]
        x, d = beside(p,-.1)
        if in_view(x,d) and height_at(x,d) < 0.:
            lathe(g.child(x,d,.02),[(0.,.05),(.07,.042),(.08,.07),(.12,.07)],'Iron',7)
    for x,d,a in ((8.9,12.6,62.),(8.0,8.9,66.),(7.3,3.4,84.),(6.6,.5,104.),(3.2,-5.2,140.),(-1.6,-6.7,176.),(-9.6,-6.6,198.),(-13.,-7.8,202.)):
        bench(g.child(x,d,0.,a),.62)


# --- The old harbour -------------------------------------------------------------------------

def shore_x(d):
    """The edge of the town at the open sea."""
    line = [(quay,9.6),(17.8,12.)]+[(p[1],p[0]) for p in coast[1:]]
    return interpolate(line,d) if d < line[-1][0] else 90.


def ground():
    """Streets and quays of the town: level at the harbour, then sinking towards the plain. It ends where the kit city begins."""
    f, g = Frame('Road bed'), Frame('Προκυμαίες')
    rows = [quay,17.8,port,19.4,20.4,21.6,23.,24.4,25.6,27.,28.4,30.,31.6]
    for a,b in zip(rows,rows[1:]):
        left = [pier[0] if d <= port and a < port else -lens.reach(d)-4. for d in (a,b)]
        right = [min(shore_x(d),lens.reach(d)+4.) for d in (a,b)]
        cols = 14
        for k in range(cols):
            xs = [[l+(r-l)*(k+e)/cols for e in (0,1)] for l,r in zip(left,right)]
            f.face([(xs[0][0],a,terrain(0.,a)),(xs[0][1],a,terrain(0.,a)),(xs[1][1],b,terrain(0.,b)),(xs[1][0],b,terrain(0.,b))],'Paving' if a > 18. or xs[0][0] < -9. else 'Pale paving')
    f.face([(pier[0],pier[2],0.),(pier[1],pier[2],0.),(pier[1],quay,0.),(pier[0],quay,0.)],'Pale paving')
    left = -lens.reach(port)-4.
    quay_wall(g,[(left,port),(pier[0],port),(pier[0],pier[2]),(pier[1],pier[2]),(pier[1],quay),(9.6,quay)],sea-.4,'Quay stone',0.,.2)
    line = [p[:2] for p in coast if abs(lens.see(*p[:2],0.)[0]) < 27.]
    quay_wall(g,line,sea-.4,'Quay stone',0.,.2)
    armour('Βράχια της παραλίας',[(p[0],p[1],p[2]) for p in walk(line,.2)],Random(31),1.1,.2,3)


def arsenals():
    """Five of the vaulted Venetian shipyards on the south side of the old harbour."""
    f = Frame('Νεώρια',-6.95,row)
    w, l, m, r, gate, spring = 1.46, 3.1, 12, .73, .52, .74
    S = 'Arsenal stone'
    segments = [pi*i/m for i in range(m+1)]
    for k in range(5):
        x = w*(k+.5)
        # The front: piers, then the wall between the arch and the round back of the vault.
        inner = [(x-gate*cos(a),spring+gate*1.04*sin(a)) for a in segments]
        outer = [(x-r*cos(a),spring+.1+r*sin(a)) for a in segments]
        for (a,b),(c,e) in zip(zip(inner,outer),zip(inner[1:],outer[1:])):
            f.face([(a[0],0.,a[1]),(c[0],0.,c[1]),(e[0],0.,e[1]),(b[0],0.,b[1])],S)
            f.face([(a[0],0.,a[1]),(a[0],l-.2,a[1]),(c[0],l-.2,c[1]),(c[0],0.,c[1])],'Inner stone')
            f.face([(b[0],0.,b[1]),(e[0],0.,e[1]),(e[0],l,e[1]),(b[0],l,b[1])],'Stone')
        for s in (-1,1):
            p, q = x+s*gate, x+s*r
            f.face([(min(p,q),0.,0.),(max(p,q),0.,0.),(max(p,q),0.,spring+(.1 if q > p else 0.)),(min(p,q),0.,spring+(0. if q > p else .1))],S)
            f.face([(p,0.,0.),(p,l-.2,0.),(p,l-.2,spring),(p,0.,spring)][::-s],'Inner stone')
            f.box(p+s*.05,-.022,spring+.0,.16,.07,.05,'Pale stone')
        f.face([(x-gate,l-.2,0.),(x+gate,l-.2,0.),*[(p,l-.2,z) for p,z in inner[::-1]]],'Shade')
        # Voussoirs and a moulding along the crown.
        for i in range(m):
            a, b = segments[i]+.02, segments[i+1]-.02
            f.shape([(x-(gate+t)*cos(q),-.03,spring+(gate*1.04+t)*sin(q)) for q,t in ((a,0.),(b,0.),(b,.13),(a,.13))],[(0,1,2,3)],'Pale stone' if i%2 else S)
        f.line([(x-r*cos(a),-.0,spring+.1+r*sin(a)) for a in segments],.035,'Pale stone',n=5)
        f.face([(x-gate,.02,.012),(x+gate,.02,.012),(x+gate,l-.25,.012),(x-gate,l-.25,.012)],'Stone')
        f.light('Νεώρια',(x,.75,.9),7.,.2,'ffb468')
        mark([local(f,*p) for p in rectangle(w,l,x,l*.5)],1.45)
    for s,x in ((-1,0.),(1,5*w)):
        f.face([(x,0.,0.),(x,0.,spring+.1),(x,l,spring+.1),(x,l,0.)][::-s],S)
    # Buttresses between the bays, and a boat under repair in two of them.
    for k in range(6):
        f.box(w*k,-.07,.36,.2,.16,.72,S)
        f.face([(w*k-.1,-.15,.72),(w*k+.1,-.15,.72),(w*k+.1,.0,.86),(w*k-.1,.0,.86)],'Pale stone')
    for k,tone in ((1,'Blue'),(3,'Red')):
        g = f.child(w*(k+.5),.35,.24,-90.)
        swept_hull(g,1.25,.42,'White paint' if k == 1 else 'Sky blue',tone,1.2)
        for u in (-.35,.3):
            g.box(u,0.,-.16,.07,.4,.16,'Timber')


def caique(f, l, paint, band, rng, nets=True, cabin=True):
    """A painted wooden fishing boat with a small wheelhouse, a short mast, and yellow nets aft."""
    swept_hull(f,l,.36*l,paint,band,1.22,deck='Varnish')
    if cabin:
        f.box(-.12*l,0.,.21*l,.22*l,.2*l,.2*l,'White paint')
        f.box(-.115*l,0.,.255*l,.225*l,.206*l,.07*l,panes[rng.choice((0,1,2,3))])
        f.box(-.12*l,0.,.32*l,.28*l,.25*l,.025*l,band if band != 'White paint' else 'Blue')
    else:
        for u in (-.22,.0,.2):
            f.box(u*l,0.,.13*l,.07*l,.3*l,.022*l,'Timber')
    f.tube((.1*l,0.,.1*l),(.1*l,0.,.68*l),.014*l,'Timber',.01*l,n=5)
    f.line([(.1*l,0.,.66*l),(.5*l,0.,.21*l)],.0045*l,'Iron',n=3)
    f.line([(.1*l,0.,.66*l),(-.45*l,0.,.18*l)],.0045*l,'Iron',n=3)
    if nets:
        for i in range(3):
            f.lump((.32-.1*i)*l,.05*l*(-1)**i,.15*l,.07*l,.06*l,.04*l,rng.choice(('Net','Net','Orange','Turquoise')),rng,n=7,bands=2)
        f.lump(-.36*l,0.,.16*l,.08*l,.1*l,.05*l,'Net',rng,n=7,bands=2)


hulls = (('White paint','Blue'),('Sky blue','White paint'),('Blue','White paint'),('Red','White paint'),('Green','White paint'),('White paint','Red'),('Blue','Yellow'),('Turquoise','White paint'),('Yellow','Blue'),('Orange','White paint'))


def small_craft(rng):
    """Boats along the quays of the old harbour, stern to the stone, with a floating pier for the yachts."""
    f = Frame('Παλιό λιμάνι • βάρκες')
    k = 0
    def berth(x, d, turn, l, kind=None):
        nonlocal k
        k += 1
        g = f.child(x,d,sea+.015,turn+rng.uniform(-4.,4.))
        if (kind or rng.choice(('caique','caique','caique','yacht','rowing'))) == 'caique':
            caique(g,l,*hulls[(3*k)%len(hulls)],rng,rng.random() < .7,rng.random() < .75)
        elif kind == 'rowing':
            rowing_boat(g,l*.8,hulls[(3*k)%len(hulls)][0],rng)
        else:
            yacht(g,l*1.12,('Blue','Navy','Red','Turquoise')[k%4],1.,False)
    for i in range(12):                                                                  # along the south quay
        x = -6.3+1.24*i
        berth(x,quay-.86,-90.,rng.uniform(1.15,1.4),'caique' if i%4 else 'yacht')
    line = [p for p in harbourside if 6.7 < p[1] < 14.9 and p[0] > 6.]
    for i in range(3,len(line),6):                                                       # along the mole
        p = line[i]
        berth(*beside(p,.84),degrees(p[2])-90.,rng.uniform(1.15,1.35),'caique' if i%12 else 'yacht')
    for i in range(6):                                                                   # along the small pier
        berth(pier[1]+.84,7.3+1.25*i,0.,rng.uniform(1.1,1.4),'yacht' if i%3 == 1 else 'caique')
    g = Frame('Παλιό λιμάνι • πλωτή εξέδρα',-3.2,9.6,0.,8.)
    g.box(0.,0.,sea+.12,.36,5.2,.1,'Planks')
    for i in range(4):
        for s in (-1,1):
            g.tube((s*.21,-2.3+1.5*i,sea-.2),(s*.21,-2.3+1.5*i,sea+.42),.03,'White paint',n=6)
    for i in range(6):
        for s in (-1,1):
            berth(*local(g,s*.92,-2.15+.86*i),8.+(0. if s > 0 else 180.),rng.uniform(1.12,1.35),'yacht' if (i+(s > 0))%3 else 'caique')
    for x,d,a in ((-5.1,13.4,20.),(1.2,13.,160.)):
        berth(x,d,a,1.1,'rowing')
    # The light on the head of the small pier.
    g = Frame('Μικρός φάρος',(pier[0]+pier[1])*.5,pier[2]+.5)
    lathe(g,[(0.,.26),(.12,.24),(.14,.15),(.78,.1),(.8,.17),(.86,.17)],'Red',12)
    lathe(g,[(.86,.08),(1.02,.08)],'Red light',10)
    lathe(g,[(1.02,.13),(1.12,.03)],'Red',10)
    for i in range(4):
        street_lamp(Frame('Μώλος • φανάρια').child((pier[0]+pier[1])*.5,8.8+2.2*i,0.,90.),1.05,1,lit=i%2 == 0,watt=4.)


# --- The great port --------------------------------------------------------------------------

def loft(f, l, w, h, mat, deck='Planks', keel=None, bow=.16, stern=.82, n=9, sheer=.35, fine=.72):
    """A lofted hull along x with its bow at +l/2 and the waterline at zero."""
    points, faces = [], []
    for i in range(n+1):
        t = i/n
        full = stern+(1.-stern)*sin(min(1.,t/.45)*pi/2.) if t < .45 else cos((t-.45)/.55*pi/2.)**fine
        half = max(.012,w/2.*full)
        x, top = (t-.5)*l, h*(1.+sheer*(1.7*max(0.,t-.45))**2)
        flare = bow*l*max(0.,(t-.62)/.38)**2
        points += [(x-.35*flare,-.55*half,-.12*h),(x,-.92*half,.35*h),(x+.5*flare,-half,top),(x+.5*flare,half,top),(x,.92*half,.35*h),(x-.35*flare,.55*half,-.12*h)]
    for i in range(n):
        k = 6*i
        for a,b,m in ((0,1,keel or mat),(1,2,mat),(3,4,mat),(4,5,keel or mat)):
            faces.append(((k+a,k+6+a,k+6+b,k+b),m))
        faces.append(((k+2,k+8,k+9,k+3),deck))
    faces.append(((0,1,2,3,4,5),mat))
    for m in dict.fromkeys(m for _,m in faces):
        f.shape(points,[q for q,o in faces if o == m],m)


def ferry(f, l, band):
    """A night ferry from Piraeus, bow at +x: white decks full of cabins, a coloured waterline, boats and a raked funnel. She carries no name."""
    W, w = 'White paint', .2*l
    loft(f,l,w,.13*l,W,'Dark green',band,.09,.95,16,.24,.52)
    def side(x):
        t = x/l+.5
        return w*.5*(.95+.05*sin(min(1.,t/.45)*pi/2.) if t < .45 else cos((t-.45)/.55*pi/2.)**.52)
    def strip(x0, x1, z, h, out, mat):
        """A band painted along both sides."""
        n = 14
        for s in (-1,1):
            row_ = [(x0+(x1-x0)*i/n,s*(side(x0+(x1-x0)*i/n)+out)) for i in range(n+1)]
            for p,q in zip(row_,row_[1:]):
                f.face([(*p,z),(*q,z),(*q,z+h),(*p,z+h)][::-s],mat)
    strip(-.49*l,.3*l,.092*l,.014*l,.0015*l,band)
    for s in (-1,1):
        for i in range(30):
            x = (-.46+.0245*i)*l
            f.box(x,s*(side(x)-.001*l),.075*l,.0105*l,.01*l,.0105*l,panes[(0,3,2,4,5)[i*7%5]])
    for k,(a,b,wide,z) in enumerate(((-.462,.235,.985,.13),(-.455,.215,.97,.172),(-.44,.195,.95,.214),(-.37,.17,.92,.256))):
        h, m = .0405, 9
        xs = [(a+(b-.05-a)*i/m)*l for i in range(m+1)]
        flank = [(x,side(x)*wide) for x in xs]
        nose = [((b-.018)*l,side((b-.02)*l)*wide*.8),(b*l,side(b*l)*wide*.42)]
        half = flank+nose
        loop = [(x,-y) for x,y in half]+[(x,y) for x,y in half[::-1]]
        for (p,q) in zip(loop,loop[1:]+loop[:1]):
            f.face([(*p,z*l),(*q,z*l),(*q,(z+h)*l),(*p,(z+h)*l)],W)
        rim = [(x+(.006*l if x > 0. else -.004*l),y*1.035) for x,y in loop]
        f.face([(*p,(z+h)*l) for p in rim],'Deck paint' if k == 3 else W)
        f.face([(*p,(z+h)*l-.0035*l) for p in rim[::-1]],W)
        for p,q in zip(rim,rim[1:]+rim[:1]):
            f.face([(*p,(z+h)*l-.0035*l),(*q,(z+h)*l-.0035*l),(*q,(z+h)*l),(*p,(z+h)*l)],W)
        for s in (-1,1):
            for i in range(round((b-a-.07)/.0215)):
                x = (a+.02+.0215*i)*l
                f.box(x,s*side(x)*wide,(z+.021)*l,.0125*l,.006*l,.0165*l,panes[(3,4,5,2,0,1,3)[(i*5+3*k+(s > 0))%7]])
        for p,q in ((nose[0],nose[1]),((nose[1]),(nose[1][0],-nose[1][1])),((nose[1][0],-nose[1][1]),(nose[0][0],-nose[0][1])),(flank[-1],nose[0]),((nose[0][0],-nose[0][1]),(flank[-1][0],-flank[-1][1]))):
            c, n = f.child((p[0]+q[0])*.5,(p[1]+q[1])*.5,(z+.022)*l,degrees(atan2(p[1]-q[1],p[0]-q[0]))), hypot(p[0]-q[0],p[1]-q[1])
            j = max(1,round(n/(.022*l)))
            for i in range(j):
                c.box(n*((i+.5)/j-.5),0.,0.,.013*l,.006*l,.0165*l,panes[(0,2,1,3,0,4)[(i*3+k)%6]])
    # The bridge with its wings and a band of dark glass, then mast, radar and lights.
    f.box(.118*l,0.,.314*l,.075*l,w*1.06,.034*l,W)
    f.box(.122*l,0.,.317*l,.073*l,w*1.065,.016*l,'Glass')
    f.box(.116*l,0.,.334*l,.086*l,w*1.09,.007*l,W)
    f.tube((.1*l,0.,.336*l),(.092*l,0.,.43*l),.009*l,W,.005*l,n=6)
    f.box(.098*l,0.,.385*l,.01*l,.075*l,.007*l,W)
    f.box(.1*l,0.,.405*l,.008*l,.045*l,.006*l,'Orange')
    f.lump(.092*l,0.,.436*l,.009*l,.009*l,.01*l,'Bulb',n=6)
    for s in (-1,1):
        f.lump(.13*l,s*.54*w,.322*l,.007*l,.007*l,.007*l,'Red light' if s > 0 else 'Green light',n=5,bands=2)
        for i in range(4):
            g = f.child((-.29+.085*i)*l,s*w*.44,.312*l)
            g.lump(0.,0.,0.,.034*l,.0135*l,.0135*l,'Orange',n=8,bands=4)
            for u in (-.03,.03):
                g.beam((u*l,-s*.02*l,-.012*l),(u*l,0.,.022*l),.005*l,.005*l,W)
    # The funnel, raked aft, with two bands.
    g = f.child(-.26*l,0.,.297*l)
    for z0,z1,tone in ((0.,.05,band),(.05,.064,W),(.064,.115,band),(.115,.125,'Black')):
        g.shape([(x*l-.35*z*l,y*l,z*l) for z in (z0,z1) for x,y in ((-.055,-.026),(.034,-.026),(.05,0.),(.034,.026),(-.055,.026))],
                [(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]+[(5,6,7,8,9)],tone)
    for s in (-1,1):
        g.tube((-.055*l,s*.011*l,.12*l),(-.062*l,s*.011*l,.142*l),.006*l,'Black',n=6)
        f.lump(.4*l,s*side(.4*l)*.97,.105*l,.009*l,.005*l,.011*l,'Iron',n=5,bands=2)
    f.box(-.415*l,0.,.2575*l,.05*l,.6*w,.004*l,'Sky blue')
    f.box(.36*l,0.,.152*l,.03*l,.05*l,.03*l,W)


def ferries(rng):
    """White ferries: two with their sterns at the quay, and one that turns to leave."""
    surface('Deck paint','8fb3a4',.7)
    for x,d,turn,l,band in ferry_berths:
        f = Frame('Επιβατηγά',x,d,sea,turn)
        ferry(f,l,band)
        half = .1*l
        mark([local(f,*p) for p in rectangle(l*.9,half*2)],1.6)
        f.light('Επιβατηγά',(.1*l,-.9,.28*l),12.,.3,'ffe2b4',(0.,0.,.2*l))


def cargo(rng):
    """The quay behind the ferries: the passenger terminal, trucks, stacks of containers and three cranes."""
    f = Frame('Επιβατικός σταθμός',-14.6,20.6,0.,4.)
    f.box(0.,0.,.42,6.2,1.5,.84,'White paint')
    f.box(0.,-.02,.5,6.0,1.5,.5,'Glass')
    for i in range(21):
        f.box(-3.+.3*i,-.79,.5,.04,.05,.62,'White paint')
    f.box(0.,-.35,.9,6.6,2.4,.08,'White paint')
    for i in range(7):
        f.tube((-3.+i,-1.4,0.),(-3.+i,-1.4,.88),.035,'White paint',n=6)
    f.light('Επιβατικός σταθμός',(-1.5,-1.2,.7),9.,.25,'ffe0ae')
    mark([local(f,*p) for p in rectangle(6.2,1.6)],.95)
    g = Frame('Εμπορευματοκιβώτια')
    for x,d,n,m in ((-21.4,21.2,3,3),(-24.6,20.6,3,3),(-23.,23.2,4,2),(-19.4,23.4,3,2)):
        for i in range(n):
            for j in range(2):
                for k in range(rng.randint(1,m)):
                    b = g.child(x+.78*i,d+.36*j,terrain(x,d)+.165+.29*k,3.)
                    b.box(0.,0.,0.,.72,.28,.28,rng.choice(('Rust','Blue','Orange','Slate grey','Dark green','White paint','Red','Sky blue')))
    for x,d,h,turn,raised in ((-18.4,19.6,3.1,.3,False),(-22.4,19.7,3.3,-.2,True)):
        bd.put(bd.crane(h,'harbour',tone='3c6e8f' if raised else 'c98a3c',raised=raised),'Γερανοί',x,d,0.,turn,haze=.05)
    t = Frame('Λιμάνι • οχήματα')
    for i,(x,d,a) in enumerate(((-9.6,19.1,8.),(-10.8,19.5,186.),(-12.4,18.95,4.),(-16.9,18.9,2.),(-18.,18.95,180.),(-20.2,19.,4.))):
        g = t.child(x,d,terrain(x,d)+.01,a)
        if i%2:
            car(g,.46,car_paints[i])
        else:                                                                             # a truck
            g.box(-.12,0.,.27,.8,.27,.36,('White paint','Sky blue','White paint')[i//2])
            g.box(.42,0.,.2,.2,.26,.28,('Red','Blue','Green')[i//2])
            g.box(.5,0.,.25,.06,.24,.12,'Glass')
            for u in (-.42,-.3,.36):
                for s in (-1,1):
                    g.tube((u,s*.1,.06),(u,s*.15,.06),.06,'Rubber',n=7)
    for i in range(6):
        street_lamp(Frame('Λιμάνι • φανάρια').child(-9.6-2.7*i,18.75,0.),1.35,1,lit=i in (0,3),watt=5.)


# --- The town --------------------------------------------------------------------------------

avenue = curve([(9.55,16.6),(9.4,18.6),(9.15,21.4),(8.7,24.4),(8.05,27.4),(7.5,30.4)],.3)       # 25 Avgoustou, from the harbour up to the cathedral
titus = 2.95, 24.8, -8.                 # x, depth and turn of Saint Titus
loggia = 3.75, 18.45, 0.                # in the row on the quay, right of Saint Titus and left of the cathedral
minas = 5.35, 34.2, -12.
peter = 14.9, 23.4, 18.


def ceiling(x, d):
    """How high a house may be, so that the monuments behind it stay in sight."""
    top = lens.at(0.,.4160,d)[1]-terrain(x,d)
    u = lens.see(x,d,0.)[0]
    if d < 24. and 1.55 < u < 4.2:
        top = min(top,.95)
    elif 1.9 < u < 7.9 and d < 34.:
        top = min(top,1.28 if d < 28. else 1.2)
    return top


def level_of(x, d):
    storeys = 2.+1.15*float(bd._fractal(np.array([.31*x]),np.array([.37*d]),77,2)[0])+(.7 if d > 24. else 0.)
    return min(ceiling(x,d),.62*max(1.5,min(3.6,storeys))+.1)


def boulevard():
    """The street from the harbour to the cathedral, with marble paving, trees and people."""
    f = Frame('Οδός 25ης Αυγούστου')
    ribbon(f,avenue,.62,-.62,.012,'Marble',2)
    for r in (-.6,.6):
        ribbon(f,avenue,r+.04,r-.04,.022,'Grey stone',2)
    for i in range(0,len(avenue)-1):
        a, b = avenue[i], avenue[i+1]
        taken_plots.append([beside(a,.82),beside(b,.82),beside(b,-.82),beside(a,-.82)])


def harbour_front(rng):
    """Tavernas and painted houses in one row between the arsenals and the street, on both sides of the Loggia."""
    reserve(rectangle(2.6,1.4,*loggia[:2]),.1)
    for x,w,h,tone,flat in ((.75,1.5,1.34,'Plaster honey',True),(5.2,1.55,1.34,'Plaster coral',False),(6.75,1.42,1.66,'Plaster azure',True)):
        plot = [(x,row),(x+w-.002,row),(x+w-.002,row+1.9),(x,row+1.9)]            # wall to wall, a wider joint shows as a black line
        mark(plot,h)
        front_plots.append((plot,h,tone,flat))
    # The corners on both sides of the street.
    for plot,h,tone,flat in (([(6.4,20.2),(8.3,20.2),(8.05,22.2),(6.4,22.2)],1.3,'Plaster snow',True),([(10.3,18.3),(11.75,18.85),(11.2,20.4),(9.95,19.95)],1.36,'Plaster sand',False),([(11.752,18.851),(13.3,19.45),(12.75,21.),(11.202,20.401)],1.98,'Plaster chalk',True),([(13.302,19.451),(14.7,20.),(14.15,21.5),(12.752,21.001)],1.36,'Plaster rose',True)):
        mark(plot,terrain(*middle(plot))+h)
        front_plots.append((plot,terrain(*middle(plot))+h,tone,flat))
    for plot,h,tone,flat in front_plots:
        reserve(plot,.12)
    for plot,h,tone,flat in front_plots:
        house(Frame('Σπίτια του λιμανιού'),plot,h,rng,tone,True,flat)


front_plots = []


def old_town(rng):
    """White houses with flat roofs in narrow lanes, up to the depth where the kit takes over."""
    reserve(rectangle(2.6,2.9,titus[0],titus[1]-.1),.1)
    reserve([(1.6,22.9),(4.6,22.9),(4.6,23.7),(1.6,23.7)])
    reserve([(6.1,19.7),(8.8,19.7),(8.8,22.6),(5.85,22.6)])
    reserve(rectangle(3.6,2.4,*peter[:2]),.1)
    regions = ([(-8.6,21.5),(.6,21.5),(.6,30.7),(-8.6,30.7)], [(.62,20.),(8.4,20.),(8.4,30.7),(.62,30.7)],
               [(9.9,20.7),(12.4,21.4),(12.4,30.9),(8.,30.9)], [(12.6,21.8),(18.8,23.1),(26.,25.4),(26.,31.2),(12.6,31.2)])
    plots_ = []
    for loop in regions:
        for block in lanes(loop,rng,11.,.42):
            plots_ += [p for p in (tidy(q,.12) for q in lots(block,rng,2.9)) if len(p) > 2 and area(p) > .9 and free(p)]
    row_of_houses(plots_,level_of,rng,'Παλιά πόλη',white*3+warm,lambda x,d: d < (28.5 if abs(x) < 15. else 26.),.93)


# --- Churches and palaces --------------------------------------------------------------------

def cross(f, x, d, z, h, mat='Gold'):
    f.lump(x,d,z,.09*h,.09*h,.09*h,mat,n=6)
    f.box(x,d,z+.5*h,.07*h,.05*h,h,mat)
    f.box(x,d,z+.68*h,.5*h,.05*h,.07*h,mat)


def dome(f, r, z, h, mat, n=24, ribs=0, rib_mat=None):
    """A round dome over a drum, and optional ribs."""
    curve_ = [(z+h*sin(a),r*cos(a)) for a in (0.,.2,.42,.65,.88,1.1,1.3,1.46)]
    lathe(f,[*curve_,(z+h,.02)],mat,n)
    for k in range(ribs):
        a = 2*pi*k/ribs
        f.line([((s+.008)*cos(a),(s+.008)*sin(a),q) for q,s in curve_],.013,rib_mat or mat,n=4)


def saint_titus():
    """The cube of Saint Titus with its tall windows and the dome on a round drum."""
    x, d, turn = titus
    z0 = terrain(x,d)
    f = Frame('Άγιος Τίτος',x,d,z0,turn)
    S, T = 'Cathedral stone', 'Pale stone'
    w, l, h = 2.1, 2.3, 1.5
    f.box(0.,0.,.06,w+.3,l+.3,.16,'Stone')
    f.box(0.,0.,h*.5,w,l,h,S)
    f.box(0.,0.,h+.03,w+.16,l+.16,.07,T)
    f.box(0.,0.,h+.15,w+.02,l+.02,.18,S)
    f.box(0.,0.,h+.255,w+.12,l+.12,.045,T)
    f.box(0.,0.,.8,w+.05,l+.05,.05,T)
    for turn_,span,far in ((0.,w,l*.5),(90.,l,w*.5),(-90.,l,w*.5)):
        g = f.child(0.,0.,0.,turn_).child(0.,-far,0.)
        for i in range(4):
            g.box(span*(i/3-.5)*.95,-.03,h*.5,.13,.08,h,T)
        for i in range(3):
            u = span*(i/3-1/3)*.95
            for z,q in ((.18,.4),(.92,.34)):
                arch(g.child(u,-.012,z),.2,q*.62,q*.38,.045,T,panes[(2,3,1)[i]],7)
            g.lump(u,-.03,1.41,.045,.03,.045,T,n=6,bands=2)
        for i in range(7):                                                                 # the pierced crest along the roof
            u = span*((i+.5)/7-.5)
            g.prism([(u-.1,h+.275),(u+.1,h+.275),(u,h+.42)],.04,.05,T)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        g = f.child(i*w*.47,j*l*.47,h+.27)
        g.box(0.,0.,.1,.16,.16,.2,T)
        g.lump(0.,0.,.25,.07,.07,.09,T,n=7)
    r = .66
    f.box(0.,0.,h+.36,1.5,1.5,.24,S)
    f.box(0.,0.,h+.49,1.58,1.58,.04,T)
    top = h+1.0
    lathe(f,[(h+.5,r),(top,r)],S,24,lid=False)
    lathe(f,[(top,r+.02),(top+.03,r+.08),(top+.08,r+.08)],T,24)
    for i in range(12):
        a = 30.*i
        g = f.child(0.,0.,0.,a).child(0.,-r,0.)
        arch(g.child(0.,-.0,h+.6),.13,.18,.075,.03,T,panes[(2,3,0)[i%3]],6)
        f.tube(((r+.025)*cos(radians(a+15.)),(r+.025)*sin(radians(a+15.)),h+.52),((r+.025)*cos(radians(a+15.)),(r+.025)*sin(radians(a+15.)),top),.03,T,n=6)
    dome(f,r-.01,top+.08,.54,'Limewash',24,8,T)
    lathe(f,[(top+.6,.1),(top+.72,.09),(top+.75,.12),(top+.83,.02)],T,8)
    cross(f,0.,0.,top+.84,.26)
    mark([local(f,*p) for p in rectangle(w,l)],z0+h+.2)
    f.light('Άγιος Τίτος',(.2,-l*.5-1.1,.6),9.,.25,'ffcf94',(0.,-.2,1.5))
    f.light('Άγιος Τίτος',(1.25,-1.3,h+.7),5.,.2,'ffcf94',(0.,0.,top))


def the_loggia():
    """The Venetian Loggia, now the town hall: two storeys of arches between half columns, with a balustrade on top."""
    x, d, turn = loggia
    f = Frame('Λότζια',x,d,terrain(x,d),turn)
    S, T = 'Loggia stone', 'Pale stone'
    w, l, h = 2.34, 1.1, .74
    f.box(0.,0.,.03,w+.24,l+.24,.1,'Stone')
    f.box(0.,0.,h,w-.1,l-.1,2*h,'Shade')
    for turn_,span,far,n in ((0.,w,l*.5,7),(90.,l,w*.5,3),(-90.,l,w*.5,3)):
        g = f.child(0.,0.,0.,turn_).child(0.,-far,0.)
        step = span/n
        for j in range(2):
            z = .08+j*h
            for i in range(n):
                u = span*((i+.5)/n-.5)
                a = g.child(u,0.,z)
                line = arch(a,step*.62,.3,step*.31,.03,T,None if not j else panes[(3,4,2)[i%3]],8)
                outer = [(-step*.5,0.),*[(-step*.5+step*k/8.,h-.13) for k in range(9)],(step*.5,0.)]
                for p,q,s,t in zip(line,line[1:],outer,outer[1:]):
                    a.face([(p[0],0.,p[1]),(q[0],0.,q[1]),(t[0],0.,t[1]),(s[0],0.,s[1])],S)
                a.box(0.,.0,.07,step*.6,.04,.13,T)                                         # the low balustrade in every arch
            for i in range(n+1):
                u = span*(i/n-.5)
                g.tube((u,-.012,z),(u,-.012,z+h-.15),.034,T,.03,n=8)
                g.box(u,-.012,z+h-.135,.095,.09,.03,T)
                g.box(u,-.012,z+.03,.095,.09,.06,T)
            g.box(0.,-.02,z+h-.075,span+.05,.1,.09,S)
            for i in range(n*2+1):
                g.box(span*(i/(2*n)-.5),-.073,z+h-.075,.035,.02,.07,T)
            g.box(0.,-.04,z+h-.018,span+.12,.17,.034,T)
        z = .08+2*h
        g.box(0.,.0,z+.17,span+.04,.07,.035,T)
        for i in range(n*4):
            g.tube((span*((i+.5)/(4*n)-.5),0.,z),(span*((i+.5)/(4*n)-.5),0.,z+.16),.017,T,n=5)
        for i in range(0,n+1,1 if n < 4 else 2):
            u = span*(i/n-.5)
            g.box(u,0.,z+.1,.08,.09,.2,T)
            g.lump(u,0.,z+.25,.035,.035,.055,T,n=6)
    f.box(0.,0.,.08+2*h,w-.06,l-.06,.03,'Terrazzo')
    mark([local(f,*p) for p in rectangle(w,l)],terrain(x,d)+2*h+.1)
    f.light('Λότζια',(-.6,-1.3,.5),7.,.25,'ffc98c',(-.4,0.,1.1))
    f.light('Λότζια',(.8,-1.35,.35),7.,.25,'ffc98c',(.6,0.,1.1))


def gable(f, x0, x1, half, z, rise, mat, out=.07):
    """A tiled roof along x."""
    for s in (-1,1):
        f.face([(x0-out,s*(half+out),z-rise*out/half),(x1+out,s*(half+out),z-rise*out/half),(x1+out,0.,z+rise),(x0-out,0.,z+rise)][::-s],mat)
        f.face([(x0-out,s*(half+out),z-rise*out/half-.04),(x1+out,s*(half+out),z-rise*out/half-.04),(x1+out,s*(half+out),z-rise*out/half),(x0-out,s*(half+out),z-rise*out/half)][::-s],'Clay')
    f.tube((x0-out,0.,z+rise+.01),(x1+out,0.,z+rise+.01),.03,mat,n=5)


def saint_minas():
    """The cathedral from the north: apse on the left, the red dome on its drum, and the two bell towers of the west front on the right."""
    x, d, turn = minas
    z0 = terrain(x,d)
    f = Frame('Άγιος Μηνάς',x,d,z0,turn)
    S, T, R = 'Cathedral stone', 'Pale stone', cathedral_tiles
    l, w, low, high = 4.2, 2.75, 1.42, 2.02
    f.box(0.,0.,.07,l+.4,w+.5,.18,'Marble')
    f.box(0.,0.,low*.5,l-.5,w,low,S)
    f.box(0.,0.,low+.03,l-.42,w+.12,.07,T)
    f.box(0.,0.,.76,l-.46,w+.06,.05,T)
    for s in (-1,1):                                                                       # lean-to roofs over the aisles
        f.face([(-l*.5+.2,s*(w*.5+.08),low+.07),(l*.5-.2,s*(w*.5+.08),low+.07),(l*.5-.2,s*.62,low+.3),(-l*.5+.2,s*.62,low+.3)][::-s],R)
    f.box(0.,0.,(low+high)*.5,l-.42,1.24,high-low,S)
    f.box(0.,0.,high+.02,l-.36,1.32,.05,T)
    gable(f,-l*.5+.2,l*.5-.25,.64,high+.045,.24,R)
    # The transept with its pediment looks towards the harbour.
    f.box(0.,0.,high*.5,1.32,w+.24,high,S)
    f.box(0.,0.,high+.02,1.42,w+.34,.05,T)
    for s in (-1,1):
        g = f.child(0.,s*(w*.5+.12),0.,0. if s < 0 else 180.)
        g.prism([(-.7,high+.05),(.7,high+.05),(0.,high+.38)],.02,.05,S)
        g.beam((-.75,-.01,high+.05),(0.,-.01,high+.42),.05,.1,T)
        g.beam((.75,-.01,high+.05),(0.,-.01,high+.42),.05,.1,T)
        for u in (-.62,.62):
            g.box(u,-.025,high*.5,.12,.07,high,T)
        arch(g.child(0.,-.02,1.0),.52,.42,.3,.06,T,panes[2],10)
        for u in (-.13,.13):
            g.tube((u,-.045,1.02),(u,-.045,1.62),.018,T,n=5)
        g.lump(0.,-.03,high+.2,.08,.03,.08,T,n=10,bands=2)
        # The side porch on two columns.
        for u in (-.4,.4):
            g.tube((u,-.4,.16),(u,-.4,.72),.045,'Marble',.04,n=8)
        g.box(0.,-.24,.76,1.02,.46,.07,T)
        g.prism([(-.53,.8),(.53,.8),(0.,.99)],-.26,.4,S)
        arch(g.child(0.,-.02,.16),.32,.34,.16,.05,T,'Door',8)
        for i in range(3):
            g.box(0.,-.5-.1*i,.11-.035*i,1.2+.1*i,.14,.05,'Marble')
    for u0,u1,n in ((-l*.5+.28,-.72,3),(.72,l*.5-.62,2)):
        for i in range(n):
            u = u0+(u1-u0)*(i+.5)/n
            for s in (-1,1):
                g = f.child(u,s*w*.5,0.,0. if s < 0 else 180.)
                arch(g.child(0.,-.012,.24),.2,.27,.1,.045,T,panes[(2,4,1)[i]],7)
                arch(g.child(0.,-.012,.88),.2,.3,.1,.045,T,panes[(3,2,0)[i]],7)
                g.box((u1-u0)/n*.5,-.02,low*.5,.07,.06,low,T)
    # The apses.
    for y,r,h in ((0.,.6,1.72),(-.92,.36,1.3),(.92,.36,1.3)):
        g = f.child(-l*.5+.26,y,0.)
        arc = [(r*cos(pi/2+pi*i/14),r*sin(pi/2+pi*i/14)) for i in range(15)]
        for a,b in zip(arc,arc[1:]):
            g.face([(*a,0.),(*b,0.),(*b,h),(*a,h)],S)
            g.face([(a[0]*1.06,a[1]*1.06,h),(b[0]*1.06,b[1]*1.06,h),(0.,0.,h+.3*r+.12)],R)
            g.face([(a[0]*1.06,a[1]*1.06,h-.05),(b[0]*1.06,b[1]*1.06,h-.05),(b[0]*1.06,b[1]*1.06,h),(a[0]*1.06,a[1]*1.06,h)],T)
        for i in range(3):
            c = g.child(0.,0.,0.,180.+(i-1)*52.+90.)
            arch(c.child(0.,-r+.004,.55*h),.2*r+.06,.2*h,.08,.03,T,panes[(2,3,1)[i]],6)
    # The drum with its colonnade of windows, and the red dome.
    r, foot, top = .72, high+.1, 2.66
    f.box(0.,0.,high+.14,1.62,1.62,.26,S)
    f.box(0.,0.,high+.28,1.7,1.7,.04,T)
    lathe(f,[(foot,r),(top,r)],S,32,lid=False)
    for i in range(16):
        a = 22.5*i
        g = f.child(0.,0.,0.,a).child(0.,-r,0.)
        arch(g.child(0.,-.0,high+.33),.12,.15,.065,.025,T,panes[(2,3,2,0)[i%4]],6)
        b = radians(a+11.25)
        f.tube(((r+.03)*cos(b),(r+.03)*sin(b),high+.3),((r+.03)*cos(b),(r+.03)*sin(b),top),.026,T,n=6)
    lathe(f,[(top,r+.02),(top+.025,r+.1),(top+.075,r+.1)],T,32)
    dome(f,r+.02,top+.075,.62,R,32,16,'Clay')
    lathe(f,[(top+.67,.1),(top+.79,.09),(top+.82,.13),(top+.92,.02)],T,8)
    cross(f,0.,0.,top+.93,.34)
    # The bell towers.
    e = .66
    for s in (-1,1):
        g = f.child(l*.5-.3,s*(w*.5-.22),0.)
        g.box(0.,0.,.98,e,e,1.96,S)
        for z,b,h in ((.76,.06,.05),(1.42,.08,.06),(1.97,.14,.07),(2.68,.14,.07)):
            g.box(0.,0.,z,e+b,e+b,h,T)
        g.box(0.,0.,2.33,e-.3,e-.3,.7,'Shade')
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            g.box(i*(e*.5-.075),j*(e*.5-.075),2.33,.15,.15,.68,S)
        for k in range(4):
            c = g.child(0.,0.,0.,90.*k).child(0.,-e*.5,0.)
            c.box(0.,.05,2.6,e-.2,.08,.12,S)
            arch(c.child(0.,.0,2.02),.36,.34,.18,.035,T,None,8)
            c.box(0.,.0,2.07,.36,.03,.1,T)
            c.tube((0.,.08,2.2),(0.,.08,2.36),.075,'Gold',.04,n=8)
            arch(c.child(0.,-.008,1.02),.16,.24,.08,.035,T,panes[(2,1,3,0)[k]],6)
            arch(c.child(0.,-.008,.3),.16,.24,.08,.035,T,panes[(1,2,0,3)[k]],6)
            if k in (0,1):
                c.tube((0.,-.006,1.7),(0.,-.03,1.7),.13,T,n=14)
                c.tube((0.,-.025,1.7),(0.,-.036,1.7),.105,'Limewash',n=14)
                c.beam((0.,-.042,1.7),(.05,-.042,1.74),.016,.008,'Black')
                c.beam((0.,-.042,1.7),(-.02,-.042,1.785),.012,.008,'Black')
        lathe(g,[(2.71,.27),(2.97,.27)],S,8,lid=False)
        for k in range(8):
            c = g.child(0.,0.,0.,45.*k).child(0.,-.25,0.)
            panel(c,0.,-.006,2.85,.09,.17,'Shade')
        lathe(g,[(2.97,.33),(3.02,.33)],T,8)
        dome(g,.28,3.02,.3,R,16)
        cross(g,0.,0.,3.32,.26)
    # The west front: three doors behind round arches, a gable and a rose.
    g = f.child(l*.5,0.,0.,90.)
    g.box(0.,.12,1.0,1.7,.3,2.0,S)
    g.prism([(-.86,2.0),(.86,2.0),(0.,2.42)],.1,.26,S)
    for s in (-1,1):
        g.beam((s*.9,-.02,2.),(0.,-.02,2.46),.05,.1,T)
    for i in range(3):
        arch(g.child((i-1)*.5,-.04,.16),.34,.5,.17,.05,T,'Shade',8)
        arch(g.child((i-1)*.5,-.04,1.1),.24,.3,.12,.04,T,panes[(2,3,2)[i]],7)
    g.tube((0.,-.04,1.86),(0.,-.06,1.86),.15,T,n=14)
    g.tube((0.,-.055,1.86),(0.,-.065,1.86),.11,panes[3],n=14)
    mark([local(f,*p) for p in rectangle(l,w)],z0+1.9)
    mark([local(f,*p) for p in rectangle(.7,w-.3,l*.5-.3)],z0+3.)
    for at,watts,to in (((-1.5,-2.6,.8),15.,(-1.2,0.,1.2)),((1.6,-2.6,.8),17.,(1.8,0.,1.7)),((.9,-1.5,2.25),8.,(0.,0.,2.9)),((3.3,-1.3,1.),10.,(1.9,-.4,1.8))):
        f.light('Άγιος Μηνάς',at,watts,.3,'ffcf94',to)


def saint_peter():
    """The Dominican church of Saint Peter on the shore, a long hall with buttresses and pointed windows."""
    x, d, turn = peter
    f = Frame('Άγιος Πέτρος των Δομινικανών',x,d,terrain(x,d),turn)
    S, T = 'Arsenal stone', 'Pale stone'
    l, w, h = 3.3, 1.35, 1.32
    f.box(0.,0.,h*.5,l,w,h,S)
    f.box(0.,0.,h+.02,l+.08,w+.08,.05,T)
    gable(f,-l*.5,l*.5,w*.5,h+.05,.42,tiles[1],.06)
    for s in (-1,1):
        f.shape([(s*l*.5,-w*.5,h+.03),(s*l*.5,w*.5,h+.03),(s*l*.5,0.,h+.46)],[(0,1,2) if s > 0 else (2,1,0)],S)
    for i in range(5):
        u = l*((i+.5)/5-.5)
        g = f.child(u,-w*.5,0.)
        arch(g.child(0.,-.01,.42),.22,.4,.2,.05,T,panes[(2,1,3,2,0)[i]],6)
        g.box(l/10.,-.08,.5,.15,.2,1.,S)
        g.face([(l/10.-.075,-.18,1.),(l/10.+.075,-.18,1.),(l/10.+.075,0.,1.18),(l/10.-.075,0.,1.18)],T)
    f.box(-l*.5-.55,.1,.36,1.1,.9,.72,S)
    f.box(-l*.5-.55,.1,.74,1.18,.98,.05,T)
    mark([local(f,*p) for p in rectangle(l,w)],terrain(x,d)+1.4)
    f.light('Άγιος Πέτρος',(.2,-1.9,.5),9.,.3,'ffcb90',(.1,0.,.9))


# --- Walls, plain and mountains --------------------------------------------------------------

def z_of(loop):
    return sum(p[1] for p in loop)/len(loop)


def bastion(f, loop, high, rng, trees=5, sink=.1):
    """An arrow-shaped bastion: battered walls with a cordon, a low breastwork and a grown-over platform."""
    z = min(terrain(*p) for p in loop)
    battered(f,loop,((z-sink,.34),(z+high*.72,.04),(z+high*.72+.02,.0),(z+high+.16,0.)),'Rampart stone')
    ring = swell(loop,.02)
    f.line([(*p,z+high*.72) for p in ring+ring[:1]],.07,'Pale stone',n=6)
    inner = swell(loop,-.2)
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z+high+.16),(*b,z+high+.16),(*e,z+high+.16),(*c,z+high+.16)],'Pale stone')
        f.face([(*e,z+high),(*c,z+high),(*c,z+high+.16),(*e,z+high+.16)],'Rampart stone')
    f.face([(*p,z+high) for p in inner],'Rampart lawn')
    x, d = middle(loop)
    mark(loop,z+high+.2)
    deep, k = swell(loop,-.7), .92*exp(-.0149*(z_of(loop)-18.6))                          # trees shrink with the town
    xs, ds = [p[0] for p in deep], [p[1] for p in deep]
    for _ in range(trees*4):
        a, b = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
        if trees and within(deep,a,b):
            trees -= 1
            kind = rng.random()
            g = f.child(a,b,z+high)
            if kind < (.55 if k > .7 else 1.):
                pine(g,rng.uniform(1.1,1.5)*k,rng,'Pinus pinea • τείχη',5)
            else:
                palm(g,rng.uniform(1.2,1.5)*k,rng,False)
    return z+high


def curtain(f, a, b, high, wide=1.1):
    """A stretch of rampart between two bastions: a wall on both sides and grass on top."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    u, v = (b[0]-a[0])/n, (b[1]-a[1])/n
    m = max(1,round(n/2.4))
    pts = [(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m) for i in range(m+1)]
    for p,q in zip(pts,pts[1:]):
        s, t = terrain(*p), terrain(*q)
        c = [(p[0]+v*wide*k,p[1]-u*wide*k) for k in (.5,-.5)]+[(q[0]+v*wide*k,q[1]-u*wide*k) for k in (.5,-.5)]
        f.face([(*c[0],s-.1),(*c[2],t-.1),(*c[2],t+high),(*c[0],s+high)],'Rampart stone')
        f.face([(*c[3],t-.1),(*c[1],s-.1),(*c[1],s+high),(*c[3],t+high)],'Rampart stone')
        f.face([(*c[0],s+high),(*c[2],t+high),(*c[3],t+high),(*c[1],s+high)],'Rampart lawn')
        for k in (0,1):
            f.tube((*c[k],s+high+.02),(*c[k+2],t+high+.02),.05,'Pale stone',n=5)
        mark([c[1],c[0],c[2],c[3]],s+high)


# The corners of the star, from the shore by the port round to the western shore.
star = dict(sabbionara=[(-15.6,23.6),(-12.,24.3),(-11.7,27.2),(-14.7,28.4),(-18.9,26.)],
            vitturi=[(-15.8,38.6),(-12.,39.6),(-11.6,42.4),(-14.6,44.4),(-18.6,42.6)],
            martinengo=[(-6.4,45.4),(-1.6,45.4),(-1.,48.4),(-4.,51.4),(-7.2,48.4)],
            bethlehem=[(6.6,46.6),(10.6,46.6),(11.4,49.2),(8.6,51.6),(5.8,49.4)],
            andrew=[(24.4,26.6),(28.6,26.2),(30.2,28.4),(27.4,30.8),(24.2,29.8)])


def star_walls(rng):
    """The Venetian land walls close the old town behind, with thick bastions grown over with pines."""
    f = Frame('Ενετικά τείχη')
    for a,b,h in (((-13.4,28.),(-13.8,39.2),1.25),((-12.,41.4),(-6.6,46.4),1.45),((-1.4,46.2),(6.4,47.4),1.45),((10.8,47.2),(18.,41.),1.4),((18.,41.),(25.4,29.4),1.25)):
        curtain(f,a,b,h)
        for _ in range(3):                                                                 # trees in loose groups on the old earthwork
            t = rng.uniform(.06,.94)
            for i in range(rng.choice((1,2,3,3))):
                s = min(.97,max(.03,t+rng.gauss(0.,.035)))
                x, d = a[0]+(b[0]-a[0])*s+rng.uniform(-.3,.3), a[1]+(b[1]-a[1])*s+rng.uniform(-.25,.25)
                k = .92*exp(-.0149*(d-18.6))*rng.uniform(.72,1.2)
                g = f.child(x,d,terrain(x,d)+h)
                kind = rng.random()
                if kind < .5:
                    tree(g,'Avenue foliage • τείχη',rng.choice(('Leaf','Olive','Olive','Pine')),1.05*k,.55*k,rng,4)
                elif kind < .75:
                    pine(g,1.35*k,rng,'Pinus pinea • τείχη',4)
                else:
                    cypress(g,1.5*k,rng)
    for name,loop in star.items():
        high = 1.8 if name in ('martinengo','bethlehem','vitturi') else 1.35
        top = bastion(Frame('Προμαχώνας • '+name),loop,high,rng,{'martinengo':4,'sabbionara':7,'andrew':6}.get(name,5))
        if name == 'martinengo':                                                          # the plain cross on the grave of Kazantzakis
            g = Frame('Τάφος του Καζαντζάκη',-3.6,47.2,top)
            g.box(0.,0.,.09,.9,.7,.18,'Grey stone')
            g.box(0.,.12,.72,.08,.08,1.15,'Timber')
            g.box(0.,.12,.98,.62,.08,.08,'Timber')


def beyond(rng):
    """The town inside and outside the walls. It thins out into vineyards and olive groves at the foot of the hills."""
    town = bd.City('Ηράκλειο',828,near=18.6,far=80.,top=skyline,level=-.03,turn=.36,shrink=.4,cell=(5.,4.3),storey=.55,pitch=.36,street=.4,haze=(.01,.42),sky=.1,paint=54.,start=30.6)
    town.reserve(minas[0]-.1,minas[1]-.6,6.2,5.2,radians(minas[2]))
    for a,b in (((-13.4,30.),(-13.8,39.2)),((-12.,41.4),(-6.6,46.4)),((-1.4,46.2),(6.4,47.4)),((10.8,47.2),(18.,41.)),((18.,41.),(25.4,29.4))):
        n = hypot(b[0]-a[0],b[1]-a[1])
        town.reserve((a[0]+b[0])*.5,(a[1]+b[1])*.5-.4,n,2.6,atan2(b[1]-a[1],b[0]-a[0]))
    for loop in star.values():
        x, d = middle(loop)
        town.reserve(x,d-.5,max(p[0] for p in loop)-min(p[0] for p in loop)+.6,max(p[1] for p in loop)-min(p[1] for p in loop)+1.8)
    inside = [(-13.4,24.),(-13.8,40.),(-12.,42.),(-4.,48.),(8.,49.),(18.,41.),(25.4,29.4),(25.4,20.),(-13.4,20.)]
    inner_line = [(-13.4,30.),(-13.8,39.),(-6.6,45.4),(-1.4,45.),(6.4,46.4),(10.8,46.4),(18.,41.),(25.4,29.4)]
    def kinds(x, d):
        chance = rng.random()
        if encloses(inside,x,d):
            if distance(inner_line,x,d) < 5.2:                                            # low houses and gardens at the foot of the walls
                return 'park' if chance < .34 and d > 40. else 'villas'
            return 'park' if chance < .05 else 'old'
        if d > 70. or (d > 60. and chance < .35):
            return rng.choice(('copse','field','villas','copse'))
        return 'park' if chance < .07 else 'villas' if chance < .2 else 'quarter'
    town.fill(kinds,walls=('fbf7ec','f3ead6','efe0bf','f8f3e6','e9d6b4','e3ded2','dfe6e6'),roofs=('d8cfbf','c9bda9','e6dfd0','bf7a58','cfc6b8'),trees=('56713f','7d8f55','49653c','8f9c63'),
              floors=(2,3,3,4),roof='flat',old='flat',parks=.05,squares=.02,leafy=.8,lit=.3,lamps=0,paving='b5ab9a',lawn='8b9660',crops=('8f9c5c','a9a663','b9a86a','7f9159'),cypress=.2,pines=.2)
    return town


def olive_groves(slopes, rng):
    """Olive trees in rows on the hills. Every grove has its own spacing and bearing."""
    f = Frame('Valley • orchards • ελαιώνες')
    tones = [bd._matter(t,.24,.06,shade=.6,grain=5.) for t in ('5d6e48','6f7f55','7f8c62')]
    for _ in range(46):
        u0, t0, gap = rng.uniform(-23.,23.), rng.uniform(.12,.7), rng.uniform(.2,.27)
        for i in range(rng.randint(4,8)):
            for j in range(rng.randint(2,4)):
                if rng.random() < .1:
                    continue
                u, t = u0+gap*i+.09*j+rng.uniform(-.03,.03), t0+.075*j+.012*i
                if t < .98:
                    x, d, z = slopes.slope(u,t)
                    r = rng.uniform(.085,.125)
                    f.lump(x,d-.1,z+.8*r,r,r,.8*r,tones[(i+j)%3],rng,n=5,bands=2)


def knossos(b):
    """The rebuilt palace on its knoll: red columns that taper downwards, the bull on the wall behind them, and horns of stone on the roof."""
    red, cap, wall, pale = '9e3426', '2b2623', 'e3cfa4', 'f2e6cb'
    for x,y,z,w,l,h,m in ((0.,.3,.2,3.4,1.4,.4,'cdb68b'),(-1.05,.4,.75,1.2,1.1,.75,wall),(.75,.55,.7,1.7,.9,.6,wall),(-1.05,.4,1.98,1.36,1.24,.12,pale),(-1.05,.4,2.1,1.24,1.12,.12,'b9472f'),(.75,.5,1.06,1.86,1.06,.1,pale),(1.3,.7,1.32,.8,.6,.44,'d9a85e'),(1.3,.7,1.58,.92,.72,.08,pale)):
        b.block(x,y,z,w,l,h,m)
    b.block(-1.05,.92,1.52,1.1,.1,.8,'c98f4c')
    b.block(-1.05,.84,1.5,.8,.08,.42,'8d4a30')
    for i in range(4):
        x = -1.55+.335*i
        b.vertical(x,-.05,1.13,1.72,.075,red,n=8)
        b.vertical(x,-.05,1.72,1.8,.12,cap,n=8)
        b.vertical(x,-.05,1.8,1.92,.1,pale,n=4)
    for i in range(3):
        x = .2+.5*i
        b.vertical(x,.02,.4,.92,.07,red,n=8)
        b.vertical(x,.02,.92,1.,.11,cap,n=8)
    for x,z,s in ((-1.05,2.16,.5),(1.3,1.62,.34)):
        b.block(x,-.1,z+.05*s,s,.12,.12*s,pale)
        for e in (-1,1):
            b.face([(x+e*.5*s,-.16,z+.1*s),(x+e*.24*s,-.16,z+.1*s),(x+e*.46*s,-.16,z+.66*s)][::e],pale)
    return b


def cypresses(b, spots):
    for x,y,h in spots:
        for z0,z1,r0,r1 in ((0.,.3,.05,.13),(.3,.62,.13,.1),(.62,1.,.1,.005)):
            b.vertical(x,y,z0*h,z1*h,r0*h*1.05,('3d5637','4a6540')[round(7*x)%2],r1*h*1.05,n=7)


def mountains(rng):
    """Olive hills, then Dikti on the left, the sleeping face of Giouchtas in the middle, and the snow of Psiloritis on the right."""
    bd.air(evening='b9a4c4',day='a8c6e6')
    foot = skyline+.0008
    bd.mountains('Δίκτη',[(-40.,1.4),(-27.,1.7),(-23.,2.),(-20.,2.4),(-18.2,2.2),(-16.6,2.75),(-15.4,2.55),(-14.1,2.95),(-12.9,2.68),(-11.4,2.2),(-9.8,1.75),(-7.8,1.35),(-5.,1.05),(-2.,.9),(2.,.8),(8.,.8),(40.,.8)],
                 208.,foot,haze=.6,sky=.24,rugged=.8,seed=5,snow=2.1,detail=.7,mist=.2)
    psiloritis = [(-40.,.2),(-7.,.4),(-4.,.8),(-2.,1.02),(0.,1.1),(1.8,1.2),(3.,1.5),(4.1,1.95),(5.2,2.35),(6.2,2.68),(7.,2.98),(7.7,3.18),(8.4,3.04),(9.2,3.2),(10.3,2.92),(11.6,2.7),(13.2,2.42),(15.,2.1),(17.4,1.8),(20.,1.55),(24.,1.3),(40.,1.)]
    bd.mountains('Ψηλορείτης',psiloritis,188.,foot+.0004,haze=.42,sky=.16,rugged=.85,seed=23,snow=1.72,treeline=.36,detail=.95,mist=.2,cover=('66775f','8b8a62'),rock=('a59b9c','7c7388'))
    # Giouchtas from the north: forehead, nose, mouth and beard of a man lying on his back.
    bd.mountains('Γιούχτας',[(-40.,.0),(-8.7,.05),(-8.,.7),(-7.4,1.35),(-6.9,1.85),(-6.4,2.18),(-5.9,2.32),(-5.45,2.28),(-5.2,2.06),(-5.02,2.2),(-4.78,2.5),(-4.56,2.7),(-4.4,2.62),(-4.28,2.28),(-4.17,2.1),(-4.03,2.24),(-3.9,2.26),(-3.8,2.12),(-3.68,2.22),(-3.54,2.24),(-3.4,2.04),(-3.2,2.22),(-2.9,2.38),(-2.56,2.3),(-2.24,2.02),(-1.94,1.52),(-1.62,1.),(-1.2,.55),(-.6,.25),(.3,.05),(40.,.0)],
                 160.,foot+.0008,haze=.3,sky=.1,rugged=.22,seed=31,treeline=.5,detail=1.25,mist=.16,spread=4.2,cover=('5f7354','8c8b5c'),rock=('a89a8a','82766f'))
    bd.mountains('Στρούμπουλας',[(u,1.3*h) for u,h in ((-40.,.0),(12.5,.0),(14.2,.3),(15.8,.72),(17.,1.3),(17.9,1.78),(18.5,1.86),(19.2,1.62),(20.4,1.05),(21.8,.75),(24.,.62),(40.,.5))],
                 154.,foot+.0008,haze=.29,sky=.1,rugged=.6,seed=43,treeline=.4,detail=.8,mist=.16,cover=('64755a','92905f'),rock=('a89a8a','7d727a'))
    groves = bd.hills('Ελαιώνες',[(-40.,1.3),(-26.,1.35),(-20.,1.65),(-15.,1.45),(-11.6,1.55),(-9.,1.8),(-7.2,1.84),(-5.4,1.5),(-3.,1.2),(-.5,1.3),(2.,1.15),(5.,1.35),(9.,1.7),(13.,1.45),(17.,1.75),(22.,1.9),(40.,1.5)],
                      134.,foot+.0016,haze=.24,sky=.06,seed=8,woods=('5f7449','a09a5e'),canopy=.1,detail=.8,rugged=.4,lights=(60,-24.,24.))
    bd.hills('Αμπελώνες',[(-40.,.8),(-22.,.95),(-16.,.8),(-12.,.9),(-9.2,1.15),(-7.2,1.27),(-5.6,1.),(-2.,.72),(2.,.84),(6.,.68),(11.,.95),(16.,.8),(22.,1.05),(40.,.8)],
             112.,foot+.0026,haze=.18,sky=.05,seed=14,woods=('74864a','b3a362'),canopy=.09,detail=.75,rugged=.4)
    olive_groves(groves,rng)
    d = 104.
    x, z = lens.at(-7.6,skyline-.0254,d)
    palace, trees = city_parts(), city_parts()
    knossos(palace)
    cypresses(trees,((-2.2,.7,1.5),(-1.95,1.4,1.7),(2.,.6,1.45),(2.35,1.2,1.75),(.2,1.7,1.8),(-.35,1.6,1.5),(2.7,.4,1.1),(-2.65,.3,1.15)))
    for parts,name,flood in ((palace,'Κνωσός',.6),(trees,'Κνωσός • κυπαρίσσια',0.)):           # only the palace is floodlit
        bd.put(parts,name,x,d,z,.12,haze=.1,flood=flood,paint=True,sky=.05,scale=.72)


# --- Boats at sea ----------------------------------------------------------------------------

def excursion_boat(f, l, rng):
    """A wooden two-master for day trips, with striped awnings and a full deck."""
    swept_hull(f,l,.27*l,'Varnish','White paint',1.5,True,'Planks')
    for s in (-1,1):                                                                       # rails
        rail = [(u*l,s*b*l,z*l) for u,b,z in ((-.46,.106,.235),(-.2,.133,.215),(.05,.135,.21),(.27,.108,.225),(.44,.046,.26))]
        f.line(rail,.006*l,'White paint',n=4)
        for x,d,z in rail:
            f.tube((x,d,z-.045*l),(x,d,z),.006*l,'White paint',n=4)
        for i in range(5):
            f.lump((-.3+.14*i)*l,s*.128*l,.115*l,.016*l,.008*l,.016*l,'Rubber',n=7)
    f.box(-.26*l,0.,.235*l,.26*l,.17*l,.13*l,'Varnish')
    f.box(-.26*l,0.,.25*l,.264*l,.174*l,.05*l,'Glass')
    f.box(-.26*l,0.,.305*l,.29*l,.2*l,.015*l,'White paint')
    f.box(.12*l,0.,.2*l,.12*l,.1*l,.05*l,'Varnish')
    for x,h in ((-.12,.95),(.2,1.1)):
        f.tube((x*l,0.,.14*l),(x*l,0.,h*l),.013*l,'Timber',.007*l,n=6)
        f.tube((x*l,0.,.33*l),((x-.24)*l,0.,.35*l),.009*l,'Timber',n=5)
        f.tube(((x-.02)*l,0.,.352*l),((x-.22)*l,0.,.368*l),.018*l,'Limewash',n=6)
        for s in (-1,1):
            f.tube((x*l,0.,.9*h*l),((x-.05)*l,s*.125*l,.2*l),.003*l,'Iron',n=3)
        f.lump(x*l,0.,h*l,.012*l,.012*l,.014*l,'Bulb',n=5,bands=2)
    f.tube((.2*l,0.,1.05*l),(.62*l,0.,.3*l),.003*l,'Iron',n=3)
    f.tube((-.12*l,0.,.93*l),(.2*l,0.,1.05*l),.003*l,'Iron',n=3)
    f.tube((-.12*l,0.,.93*l),(-.5*l,0.,.27*l),.003*l,'Iron',n=3)
    f.tube((.46*l,0.,.24*l),(.63*l,0.,.31*l),.012*l,'Timber',.006*l,n=6)                    # bowsprit
    for i in range(8):                                                                     # awning
        a, b = (-.1+.0325*i)*l, (-.1+.0325*(i+1))*l
        f.face([(a,-.11*l,.35*l),(b,-.11*l,.35*l),(b,0.,.385*l),(a,0.,.385*l)],'Blue' if i%2 else 'White paint')
        f.face([(b,.11*l,.35*l),(a,.11*l,.35*l),(a,0.,.385*l),(b,0.,.385*l)],'Blue' if i%2 else 'White paint')
    for x in (-.09,.15):
        for s in (-1,1):
            f.tube((x*l,s*.105*l,.17*l),(x*l,s*.105*l,.35*l),.006*l,'White paint',n=4)
    spots = [(-.02,.06),(.05,-.05),(.1,.05),(.0,-.07),(-.07,0.),(.28,.04),(.32,-.03),(.36,.01),(-.44,.04),(-.43,-.05),(.24,-.06),(.06,.08)]
    for x,s in spots:
        person(f.child(x*l,s*l,.165*l,rng.uniform(0.,360.)),rng,.28)
    f.tube((-.485*l,0.,.24*l),(-.52*l,0.,.42*l),.006*l,'White paint',n=4)


def dinghy(f, l, band):
    """A child of the sailing club in a small boat with one sail."""
    swept_hull(f,l,.36*l,'White paint',band,.8,True,'White paint')
    f.tube((.2*l,0.,.1*l),(.2*l,0.,1.3*l),.016*l,'Steel',.012*l,n=4)
    rows = [[((.19-.62*(1.-.72*t)*u)*l,.1*l*sin(pi*u*.8)*(1.-.4*t),(.3+.98*t+.1*u*(1.-t))*l) for u in (0.,.35,.7,1.)] for t in (0.,.25,.5,.75,1.)]
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(3):
            f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 3 else 'White paint')
    person(f.child(-.2*l,-.08*l,.06*l,80.),rng_boats,.2)


rng_boats = Random(7)


def gull(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'White paint',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4),(2,3,1,0),(4,3,2)],'White paint')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'White paint',n=5,bands=2)


def lights_at_sea(f, l, high=0.):
    """Side lights, a stern light, and a lamp at the masthead."""
    for s,tone in ((-1,'Green light'),(1,'Red light')):
        f.lump(.36*l,s*.075*l,.16*l,.026,.026,.026,tone,n=5,bands=2)
    f.lump(-.47*l,0.,.16*l,.026,.026,.026,'Bulb',n=5,bands=2)
    if high:
        f.lump(.06*l,0.,high*l,.03,.03,.035,'Bulb',n=5,bands=2)


def at_sea(rng):
    """Everything under way. The sea draws the wakes from the same list."""
    for i,(kind,x,d,yaw,l,b,_) in enumerate(traffic):
        f = Frame('Βάρκες στο πέλαγος',x,d,sea+.015,yaw)
        if kind == 'caique':
            caique(f,l,*(('Blue','White paint'),('White paint','Red'),('White paint','Blue'))[i%3],rng)
            lights_at_sea(f,l,.68)
            for u,s in ((-.32,.06),(.2,-.03)):
                person(f.child(u*l,s*l,.1*l,60.),rng,.3 if l > 2. else .24)
            if l > 2.5:
                for k in range(11):
                    gull(Frame('Γλάροι',x+1.5+rng.uniform(-1.5,1.3),d-.2+rng.uniform(-1.,1.),sea+rng.uniform(.9,2.2),180.+rng.uniform(-45.,45.)),.5,rng.uniform(-.12,.12))
        elif kind == 'yacht':
            yacht(f,l,('Blue','Navy','Red')[i%3],1. if yaw < 90. else -1.)
            lights_at_sea(f,l,1.26)
            for u,s in ((-.3,.05),(-.36,-.05)):
                person(f.child(u*l,s*l,.11*l,60.),rng,.26)
        elif kind == 'excursion':
            excursion_boat(f,l,rng)
            lights_at_sea(f,l)
        elif kind == 'dinghy':
            dinghy(f,l,('Orange','Turquoise','Yellow')[i%3])
        elif kind == 'rowing boat':
            rowing_boat(f,l,'Turquoise',rng)
            person(f.child(-.2*l,0.,.1*l,60.),rng,.27)
            f.line([(-.12*l,.1,.34*l),(.3*l,.55,.62*l),(.42*l,.75,.5*l)],.006,'Post',n=3)
        elif kind == 'motor boat':
            motor_boat(f,l,('Blue','Red')[i%2])
            lights_at_sea(f,l)
            person(f.child(-.2*l,0.,.12*l,60.),rng,.26)
    for x,d,z,a in ((2.2,-9.4,1.6,200.),(6.9,-6.2,2.2,170.),(-7.6,-11.6,1.4,190.),(8.2,-1.4,2.6,150.),(-1.4,-10.8,2.4,210.)):
        gull(Frame('Γλάροι',x,d,z,a),.46,rng.uniform(-.1,.1))
    for x,d,tone,glow in ((-10.6,-15.4,'Green','Green light'),(9.4,-15.6,'Red','Red light')):
        f = Frame('Σημαδούρες',x,d,sea)
        lathe(f,[(-.12,.17),(.05,.22),(.17,.19),(.2,.07)],tone,10)
        lathe(f,[(.2,.08),(.7,.045)],tone,6)
        f.lump(0.,0.,.77,.06,.06,.08,glow,n=7)


# --- People and planting ---------------------------------------------------------------------

def angler(f, rng):
    """Someone fishing from the edge, the rod out over the water (-d)."""
    person(f,rng,.33)
    f.tube((.05,-.08,.2),(.1,-.75,.52),.008,'Post',.004,n=4)
    f.tube((.1,-.75,.52),(.1,-1.05,-.3),.0025,'White paint',n=3)
    f.box(.2,.1,.05,.12,.1,.1,rng.choice(('Red','Blue','Green')))


def crowd(rng):
    """The evening stroll on the mole, anglers on the kerb, tables on the quay, joggers on the breakwater."""
    spots = []
    for i in range(6,len(harbourside)-2,3):
        p = harbourside[i]
        if rng.random() < .74:
            wide = 1.9 if p[1] > 5. else 1.
            x, d = beside(p,-rng.uniform(.5,wide))
            if in_view(x,d) and height_at(x,d) < 0. and x > -21.:
                spots.append((x,d,0.,rng.choice((1,1,2,2,2,3,4))))
    for x,d,n in ((6.2,2.4,3),(5.9,3.9,2),(6.9,3.2,2),(6.4,.3,2),(5.2,-1.6,2),(4.2,-3.2,3),(3.1,-4.2,2),(2.,-5.4,4),(.7,-6.1,2),(-1.,-6.5,2),(-2.8,-6.6,1),(-4.8,-5.9,3),(-5.4,-4.6,2),(-6.2,-6.2,2),(7.1,5.2,3),(7.6,6.8,2),(4.1,-2.2,1)):
        spots.append((x,d,0.,n))
    people('Βόλτα στον μώλο',spots,rng,.33)
    f = Frame('Ψαράδες')
    for i in (52,60,78,96,113,117,139,150,171):
        p = seaward[min(i,len(seaward)-1)]
        x, d = beside(p,-.16)
        if in_view(x,d):
            angler(f.child(x,d,.02,degrees(p[2])+90.+rng.uniform(-20.,20.)),rng)
    spots = []
    for i in range(26):
        spots.append((-6.7+.62*i+rng.uniform(-.2,.2),quay+rng.uniform(.3,1.25),0.,rng.choice((1,2,2,3))))
    for x,d,n in ((-7.6,8.2,1),(-7.6,11.,2),(-7.6,13.6,2),(9.5,15.6,3),(10.2,16.6,2),(10.6,14.2,2)):
        spots.append((x,d,0.,n))
    for i in range(4,len(avenue)-3,3):
        x, d = beside(avenue[i],rng.uniform(-.45,.45))
        spots.append((x,d,terrain(x,d)+.02,rng.choice((1,2,2))))
    for i in range(0,len(coast)-6,3):
        x, d = beside(coast[i],-.55)
        if in_view(x,d):
            spots.append((x,d,0.,rng.choice((1,1,2))))
    people('Κόσμος στην προκυμαία',[(x,d,z,n) for x,d,z,n in spots if height_at(x,d) < z+.2],rng,.32)
    # Taverna tables under awnings and parasols.
    t = Frame('Ταβέρνες')
    for i,x in enumerate((1.05,1.87,5.3,6.04,6.78,7.52)):                                   # none before the Loggia
        g = t.child(x,quay+.72+.16*(i%2),0.,rng.uniform(-12.,12.))
        parasol(g,.36,('Straw','Turquoise','Yellow')[i%3],.52)
    for i,(x,w,tone) in enumerate(((1.5,1.35,'Blue'),(5.97,1.4,'Green'),(7.46,1.28,'Red'))):
        awning(t.child(x,row,0.),0.,.62,w,tone,.62,plain=True)
        if i%2 == 0:
            t.light('Ταβέρνες',(x,row-.5,.72),6.,.2,'ffbe78')
        for s in (-1,1):
            t.tube((x+s*w*.48,row-.6,0.),(x+s*w*.48,row-.6,.44),.012,'White paint',n=4)


def orange_tree(f, h, rng):
    first_tree = f.child(name='Courtyard trees • νεραντζιές')
    tree(f,'Courtyard trees • νεραντζιές','Leaf',h,.34*h,rng,5,.8)
    for _ in range(6):
        a, q = rng.uniform(0.,2*pi), .3*h
        first_tree.lump(q*cos(a),q*sin(a),h*rng.uniform(.72,1.),.03,.03,.03,'Orange fruit',n=5,bands=2)


def coast_road(rng):
    """The road along the open shore west of the mole, with palms, lamps and cars."""
    line = [p for p in coast if abs(lens.see(*p[:2],0.)[0]) < 26.]
    f = Frame('Παραλιακή λεωφόρος')
    ribbon(f,line,-1.05,-2.05,.012,'Asphalt',2)
    for r in (-1.03,-2.07):
        ribbon(f,line,r+.03,r-.03,.03,'Pale stone',2)
    for a,b in zip(line,line[1:]):                                                         # the parapet on the sea wall
        g, n = wall_frame(f,beside(a,-.12),beside(b,-.12))
        g.box(0.,0.,.13,n+.01,.14,.26,'Quay stone')
        g.box(0.,0.,.275,n+.02,.19,.035,'Pale stone')
    c, p = Frame('Παραλιακή λεωφόρος • αυτοκίνητα'), Frame('Παραλιακή λεωφόρος • φοίνικες')
    for i in range(5,len(line)-1,4):
        q = line[i]
        lane = -1.32 if i%8 < 4 else -1.78
        x, d = beside(q,lane)
        car(c.child(x,d,terrain(x,d)+.02,degrees(q[2])+(0. if i%8 < 4 else 180.)),.46,car_paints[(5*i)%len(car_paints)],i%5 == 0)
    for i in range(4,len(line)-1,6):
        x, d = beside(line[i],-.78)
        palm(p.child(x,d,terrain(x,d)),rng.uniform(1.25,1.6),rng,line[i][0] < 17.)
        x, d = beside(line[min(len(line)-1,i+3)],-.62)
        street_lamp(Frame('Μώλος • φανάρια').child(x,d,terrain(x,d),degrees(line[i][2])),1.15,2,lit=i%12 == 4,watt=5.)


def green(rng):
    """Palms and tamarisks on the quays, orange trees and bougainvillea between the houses."""
    f = Frame('Κορμοί')
    for x,d,h in ((8.35,17.3,1.7),(9.95,17.35,1.75),(-7.75,17.4,1.6),(.62,17.05,1.5),(10.7,17.75,1.6),(5.05,17.15,1.45)):
        palm(f.child(x,d,terrain(x,d)),h,rng)
    for x,d,h in ((-9.4,20.4,1.5),(-11.2,20.9,1.6),(-8.9,21.9,1.4),(1.5,23.3,1.5),(4.5,23.3,1.45),(2.7,30.9,1.5),(8.3,31.3,1.5),(4.6,31.4,1.35),(12.4,22.4,1.5),(16.9,24.8,1.5),(-19.6,24.2,1.6),(-21.5,25.1,1.5),(-10.4,23.6,1.5)):
        palm(f.child(x,d,terrain(x,d)),h,rng,False)
    for x,d in ((8.4,19.9),(10.1,20.9),(8.35,24.6),(9.7,23.6),(2.,23.15),(3.4,23.2),(4.,23.3),(3.6,31.1),(5.6,31.),(6.6,31.2),(7.5,31.1)):
        orange_tree(f.child(x,d,terrain(x,d)),rng.uniform(.8,.98),rng)
    for x,d,h in ((-19.9,26.6,1.7),(-9.2,24.2,1.6),(3.9,30.6,1.5),(7.9,30.9,1.6),(13.6,24.9,1.6),(17.6,25.2,1.5),(22.3,26.,1.6),(-22.8,25.4,1.7)):
        cypress(f.child(x,d,terrain(x,d)),h,rng)
    for x,d,h in ((-9.9,22.4,1.3),(-10.8,24.6,1.5),(-9.6,26.4,1.4),(-10.6,28.6,1.6),(-20.6,28.4,1.5),(-22.4,27.6,1.6),(-24.,29.,1.5),(23.4,25.2,1.4),(12.2,24.2,1.2),(13.,25.6,1.4)):
        (pine if h > 1.45 else tree)(*((f.child(x,d,terrain(x,d)),h,rng) if h > 1.45 else (f.child(x,d,terrain(x,d)),'Avenue foliage • αλμυρίκια','Olive',h,.42*h,rng,5)))
    b = Frame('Bougainvillea • Παλιά πόλη')
    tone = ['Blossom %d'%i for i in range(4)]
    for x,d,z in ((.7,row-.06,.7),(6.75,row-.06,.95),(8.12,row-.06,1.0),(10.3,18.25,.9),(13.3,19.4,.9)):
        for _ in range(4):
            b.spray(x+rng.uniform(-.14,.14),d,z+rng.uniform(-.3,.25),.16,.12,.16,tone[rng.randint(0,2)],rng,n=5,shades=tone)


def street_lights():
    """Lamps along the street up to the cathedral."""
    f = Frame('Οδός 25ης Αυγούστου • φανάρια')
    for i,p in enumerate(avenue[4::6]):
        x, d = beside(p,.7 if i%2 else -.7)
        street_lamp(f.child(x,d,terrain(x,d),90.),1.,1,lit=i in (0,2,4,6),watt=5.)


def floodlights():
    """Warm light on the fort, the arsenals and the square of the cathedral."""
    f = Frame('Κούλες • προβολείς')
    for at,watts,to in (((4.9,-5.3,.62),36.,(3.2,-2.2,1.4)),((2.1,-6.5,.62),34.,(1.3,-3.6,1.2)),((-1.7,-7.3,.62),30.,(-1.4,-4.6,.8)),((-5.6,-5.8,.62),30.,(-3.6,-2.9,.8)),((7.1,-2.4,.62),30.,(4.6,-.4,1.2))):
        f.light('Κούλες',at,watts,.35,'ffcb8a',to)
    for x,d in ((.9,.6),(-.7,-1.4)):
        f.light('Κούλες',(x,d,roof+1.1),6.,.3,'ffd6a0')


# -------------------------------------------------------------------------------------------------

surface('Rampart lawn','93a05c',.85,texture=('6f8246',(2.2,2.2,2.2),.015))
haze(['Concrete','Quay stone','Asphalt','Zinc','White paint','Lamp glow','Slate grey','Black','Post','Bark','Navy','Orange','Rust','Door','Pale stone','Stone','Plaster honey','Paving','Glass','Blue','Red','Green','Turquoise','Sky blue','Yellow','Timber',
      'Terrazzo','Roof felt','Tile floor','Pale tile floor','Limewash','Trim','Collector','Clay','Cathedral stone','Loggia stone',cathedral_tiles,*white,*tiles],20.,52.,.16)
haze(['Rampart stone','Rampart lawn'],22.,60.,.4)
group('01  •  Θάλασσα')
gulf()
group('02  •  Μώλος')
group('03  •  Κούλες')
fort(Random(1523))
moles(Random(1303))
group('04  •  Παλιό λιμάνι')
ground()
arsenals()
small_craft(Random(1452))
group('05  •  Επιβατικό λιμάνι')
ferries(Random(1965))
cargo(Random(1966))
group('06  •  Παλιά πόλη')
boulevard()
saint_titus()
the_loggia()
saint_minas()
saint_peter()
harbour_front(Random(1628))
old_town(Random(1629))
group('07  •  Τείχη και πεδιάδα')
star_walls(Random(1648))
beyond(Random(1669))
group('08  •  Βουνά')
mountains(Random(1900))
group('09  •  Βάρκες και κόσμος')
at_sea(Random(1913))
crowd(Random(1914))
coast_road(Random(1915))
group('10  •  Πράσινο και φώτα')
green(Random(1916))
street_lights()
floodlights()
finish()
