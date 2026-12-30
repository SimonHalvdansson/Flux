"""Rhodes. The Palace of the Grand Master above the walls of the Knights, seen from over the open sea in front of Mandraki harbour and looking
south-west (bearing 217 degrees).

Bearings from the viewer, from memory: the Marine Gate 203, the mosque of Suleiman 216, the three windmills on the mole 217, the clock tower 219, the
Palace 220, the New Market 224, Fort Saint Nicholas 228, Attavyros 230, Monte Smith 231, Filerimos 233, the harbour church 234, the Governor's
Palace 239. The full frame stands for some 60 degrees of the real horizon, and the order from left to right is the true one.

The Palace lies square to the Street of the Knights, so the picture looks at its north-east corner: the north front catches the evening sun, the east
front lies in shade. Its gate between the two round towers looks south, away from the viewer; only the crowns of those towers show above the roofs.
The great pair of round towers in the picture is the Marine Gate. The harbour wall runs from it to the corner at Saint Paul's Gate, the north wall
from there back to the Palace. The mole with the windmills leads from that corner to the fort and to the mouth of the harbour, where a stag and a doe
stand on their columns. Heights are about 1:6, the plan is squeezed much more, the deer, the mills and all boats are drawn larger.
Everything is drawn from memory: the number and the place of the towers, all windows, the plan of the fort, which side of the mouth has the stag, and
the outline of the mountains. Free inventions: every house, boat, stall and person, and the flags.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh
import bpy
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
sea = -.75                              # the quays are at zero
skyline = .4262                         # where the land behind the town meets the hills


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


ashlar('Palace stone','f2d49b','d4ad6c','a27f4c',.17,blend=.55)
ashlar('Rampart stone','e6c48e','bd9560','87683f',.2,blend=.62,stain=(-.1,1.5,'7d6742'))
ashlar('Tower stone','ecca94','c69f67','8d6d43',.2,blend=.6,stain=(-.1,1.3,'7d6742'))
ashlar('Fort stone','ecd3a4','c9a76e','93764a',.17,blend=.6,stain=(-.7,1.2,'75643f'))
ashlar('Mill stone','f2e4c6','d3bd93','a68d62',.15,2.,.55,.07,(-.1,.9,'9c8a62'))
ashlar('Quay stone','dccfb2','b9a783','82745a',.2,blend=.6,stain=(-1.,-.1,'5a5a49'))
ashlar('Knights stone','eccb91','c79f63','93703f',.13,blend=.55)
ashlar('House stone','e9cfa0','c8a773','977a4d',.11,blend=.5)
ashlar('Church stone','f3e2bd','dcc490','ad9462',.14,blend=.45)
ashlar('Rosy stone','f0c9b4','f7ead2','c79a80',.13,1.6,.75,.05)
for name,tone,shade in (
        ('Stone','e6d5b2','c3ab7e'), ('Pale stone','f7ecd2','dfcda6'), ('Grey stone','b9b2a2','8f8875'), ('Paving','cdbfa3','a99776'), ('Pale paving','e8dabb','c9b68e'), ('Asphalt','77736f','5a5753'),
        ('Rock','bda880','8f7a57'), ('Pale rock','d6c39b','a6916a'), ('Wet rock','857659','5d5139'), ('Marble','faf6ec','e2dac8'), ('Old marble','efe6d0','cfc2a2'), ('Sand','ecd7ab','cfb483'),
        ('Lawn','86a256','5f7f3d'), ('Straw','dfcfaa','bfa983'), ('Bark','7d6550','534231'), ('Timber','9a6a48','694530'),
        ('Tile floor','bd7050','94503a'), ('Pale tile floor','d2a07c','aa7b53'), ('Terrazzo','dccfb6','b8a988'), ('Roof felt','a9a294','857e70'), ('Limewash','fbf7ed','e6dece'), ('Market white','fbf6e9','e6dcc6'),
        ('Mosque rose','e2a592','c27e6b'), ('Lead','9ba4aa','757f87'), ('Shingle','8c8074','5f554b')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('White paint','fcf9f1'), ('Red','c63b30'), ('Blue','2862a4'), ('Greek blue','1f5fae'), ('Navy','22365c'), ('Sky blue','7db3d2'), ('Green','3a8560'), ('Dark green','2e5848'), ('Yellow','f1bd42'), ('Orange','e8773a'),
        ('Black','27282d'), ('Skin','d99c72'), ('Dark skin','a06a48'), ('Hair','382921'), ('Rubber','2b2b30'), ('Pink','de8196'), ('Lavender','a193c4'), ('Turquoise','45b1ad'), ('Door','6c4732'),
        ('Green shutter','4d7c5c'), ('Blue shutter','4a7fa8'), ('Brown shutter','7c5842'), ('Trim','f6e9cb'), ('Shade','453629'), ('Clay','c17b57'), ('Slate grey','68747d'), ('Net','e2a33c'), ('Antifouling','9c3b2e'),
        ('Canvas','f9efd8'), ('Seam','dccba6'), ('Rope','c9b48c'), ('Sponge','d9a75a'), ('Straw hat','ead7a4')):
    surface(name,tone,.55)
surface('Zinc','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Iron','2d3134',.42,.4)
surface('Steel','c9cfd1',.25,.7)
surface('Bronze','4f6a58',.42,.55,('2f4038',(4.,4.,4.),.006))
surface('Copper','b9723f',.3,.7)
surface('Planks','b9a07f',.8,texture=('8f775a',(5.,1.2,2.),.01))
surface('Deck','cda36d',.7,texture=('a67c4c',(1.2,6.,2.),.004))
surface('Varnish','8f4f2b',.36,.05,('5f3019',(1.4,6.,3.),.005))
surface('Oak','6d3f25',.45,.05,('432414',(1.4,6.,3.),.005))
surface('Gold','e3ab3a',.3,.6)
surface('Glass','304654',.2,.3)
surface('Collector','24406e',.18,.35)
surface('Lamp glow','ffd693',.32,glow=6.)
surface('Bulb','ffe7b2',.32,glow=7.)
surface('Red light','ff3a2c',.32,glow=6.)
surface('Green light','35e596',.32,glow=6.)
city_paving(material('Pale paving'),.52,.36,radians(-28.))
city_paving(material('Paving'),.6,.42,radians(-28.))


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


walls_of_town = []                      # plaster of the old town: sand, ochre and white
for name,tone,shade,under,wear in (
        ('sand','eed5a5','cfb078','c3a36a',.07), ('snow','fbf5e8','e6dcc6','dccaa2',.03), ('ochre','e6b56a','bf8b44','d3b47c',.08), ('straw','f0dcae','d6bb82','c9ab72',.06), ('cream','f6e9cb','dfcda4','d0b783',.04),
        ('honey','e9c589','c89c5c','c9a56c',.08), ('clay','dfa57c','bb7c54','d6b586',.08), ('shell','f3d9c2','d6b294','cdb285',.05)):
    walls_of_town.append('Plaster '+name)
    plaster(walls_of_town[-1],tone,shade,under,wear)
tiles = [city_pantiles('Tiles '+name,tone,shade) for name,tone,shade in
         (('red','c4704a','8e4932'), ('old','b0704f','7b4a31'), ('pale','cf8a5e','9e5d3c'))]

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

palace = 1.75, 12.6, 38.                # the middle of the Palace, and how far its north front turns to the right
fort = 1.5, -18.1
stag, doe = (4.22,-19.75), (7.05,-20.05)
mills = (-5.35,-3.3), (-2.85,-7.3), (-.45,-11.4)
# Opposite points of the sea side and the harbour side of the mole, from the town to the fort.
sides_of_mole = [((-8.6,1.2),(-5.6,.3)), ((-7.7,-1.6),(-4.9,-.7)), ((-6.4,-3.95),(-3.85,-2.4)), ((-3.9,-7.95),(-1.35,-6.4)), ((-1.5,-12.05),(1.05,-10.5)), ((-.85,-14.6),(1.65,-13.4)), ((-.55,-16.2),(2.3,-15.2))]
bastion = [(-.55,-16.2),(-.95,-17.6),(-.85,-19.2),(-.05,-20.3),(1.2,-20.8),(2.4,-20.7),(3.3,-20.6),(4.1,-20.75),(4.85,-20.35),(5.,-19.4),(4.6,-18.6),(4.05,-17.9),(3.65,-16.6),(3.05,-15.6),(2.3,-15.2)]
# The mole of Naillac, from the town to its round head: the commercial harbour behind it, the open water before it.
naillac = [((-9.3,3.),(-8.6,1.2)), ((-11.,1.8),(-10.3,.1)), ((-13.4,.2),(-12.7,-1.4)), ((-15.3,-1.),(-14.7,-2.5))]
naillac_head = [(-15.3,-1.),(-16.3,-1.3),(-17.,-2.1),(-17.,-3.1),(-16.3,-3.8),(-15.3,-3.6),(-14.7,-2.5)]
# The pier across the mouth of the harbour, inner and outer side.
pier = [((14.2,-12.),(16.,-13.4)), ((11.3,-15.),(12.4,-16.2)), ((8.15,-18.2),(8.95,-19.5))]
pier_head = [(8.15,-18.2),(6.85,-19.15),(6.35,-19.85),(6.45,-20.6),(7.1,-20.95),(7.85,-20.7),(8.95,-19.5)]
harbourside = [(-5.6,.3),(-2.2,1.2),(2.,2.1),(5.2,2.2),(8.6,.2),(11.,-4.4),(12.8,-8.6),(14.2,-12.)]      # the quays of Mandraki
port = [(-40.,10.6),(-22.,6.6),(-15.,4.9),(-10.8,3.5),(-9.3,3.)]                                       # and of the commercial harbour
beach = [(16.,-13.4),(17.4,-15.2),(19.6,-16.5),(23.,-17.2),(28.,-17.3),(40.,-16.2)]
gate = -8.05, 5.37, -20.2                # the Marine Gate and its turn
rampart = [(-40.,15.6),(-27.,11.9),(-19.,9.6),(-13.2,7.7),(-10.3,6.2),(-6.5,4.8),(-4.9,3.7),(.6,5.),(5.2,7.3),(8.4,11.4)]      # the outer face of the walls

town = bd.City('Ρόδος',1522,near=15.,far=84.,top=skyline,level=0.,turn=.36,shrink=.42,cell=(5.,4.3),storey=.55,pitch=.36,street=.4,haze=(.02,.42),sky=.1,paint=58.,start=20.4)
town.hill(palace[0],palace[1]+.4,6.4,2.05,5.4)                       # the castle hill
town.hill(-7.5,17.,8.5,1.25,6.5)                                     # the upper town
town.hill(17.,55.,13.,1.45,12.)                                       # Monte Smith


def front_of(x):
    """The edge of the town at the water."""
    return interpolate(port+[(-8.6,1.2)]+harbourside+beach,x)


def terrain(x, d):
    """Level along the harbour. Behind the walls the castle hill rises, and the town sinks away behind it to stay below the mountains."""
    return town.ground(x,d)*float(eases((d-interpolate(rampart,x)-.4)/2.6)) if d < 30. else town.ground(x,d)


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
traffic = [('schooner',-2.3,-43.6,33.,7.6,1.75,.5), ('sponge',4.9,-47.4,158.,3.6,1.2,0.), ('excursion',12.4,-34.4,157.,5.4,1.5,.8), ('yacht',-14.6,-28.,20.,3.5,1.,.42),
           ('caique',-9.7,-37.4,14.,3.5,1.2,.35), ('caique 2',7.9,-31.4,192.,3.1,1.1,.3), ('caique 3',-15.8,-45.4,-14.,3.5,1.2,.3), ('dinghy',1.7,-27.2,155.,1.7,.7,0.), ('dinghy 2',17.6,-47.4,40.,1.8,.7,0.)]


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

def aegean():
    """The open sea with its swell, the turquoise shallows round the mole and the beach, and the calm water of the harbours in one sheet."""
    water_material()
    rows = rows_of((-71.,-46.,.5),(-46.,-6.,.22),(-6.,3.,.3),(3.,11.4,.55))
    n = 217
    X = np.array([lens.reach(d)+3. for d in rows])*np.linspace(-1.,1.,n)[:,None]
    D = np.broadcast_to(rows,X.shape)
    mole = [a for a,_ in sides_of_mole]+bastion[1:-1]+[b for _,b in sides_of_mole][::-1]
    long = [a for a,_ in naillac]+naillac_head[1:-1]+[b for _,b in naillac][::-1]
    arm = [a for a,_ in pier]+pier_head[1:-1]+[b for _,b in pier][::-1]
    shore = port+[(-8.6,1.2)]+harbourside+beach
    lands = [mole,long,arm,shore+[(60.,60.),(-60.,60.)]]
    land = np.zeros(X.shape,bool)
    off = np.full(X.shape,1e9)
    for loop in lands[:3]:
        land |= enclosed(X,D,loop)
        off = np.minimum(off,distances(X,D,loop+loop[:1]))
    land |= enclosed(X,D,lands[3])
    off = np.minimum(off,distances(X,D,shore))
    # The rough sides: broken stone lies before them.
    rough = np.minimum(np.minimum(distances(X,D,[a for a,_ in sides_of_mole]+bastion[1:9]),distances(X,D,pier_head[3:]+[b for _,b in pier][::-1])),
                       np.minimum(distances(X,D,beach),distances(X,D,naillac_head[2:]+[b for _,b in naillac][::-1])))-.5
    # 1 on the open sea, 0 in the harbours.
    line = [(-60.,6.),*[a for a,_ in naillac[::-1]],(-8.6,1.2),*[((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in sides_of_mole],(1.4,-18.),(4.6,-19.8),(6.8,-20.),*[((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in pier[::-1]],(17.,-10.),(60.,-10.)]
    x, y = [np.array(v) for v in zip(*line)]
    outside = eases((np.interp(X,x,y)-D)/1.6)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    swell = np.sin(1.4*(.5*X+.86*D)+.9*np.sin(.23*X-.3*D))
    Z = (.28+.72*outside)*(.014*np.sin(.9*X+3.2*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(1.1*X-5.1*D+.5*np.cos(1.413*X-.841*D)))
    Z += .045*swell*outside*eases((off-.4)/3.)
    shore_ = np.maximum(0.,rough)
    foam = .3*np.exp(-(np.maximum(0.,off-.04+.4*lap)/.09)**2)*(1.-outside)
    foam = np.maximum(foam,outside*np.exp(-((shore_+.55*lap)/(.2+.5*wild))**2))
    for gap,width,gain in ((1.1,.14,.6),(2.1,.11,.42)):                                  # two broken lines of surf
        foam = np.maximum(foam,gain*outside*np.exp(-((shore_-gap+1.1*lap)/width)**2)*eases((wild-.36)/.3))
    caps = eases((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.5)/.16)*eases((bd._fractal(.16*X,.2*D,48,2)-.05)/.2)*eases((swell+.1)/.6)
    foam = np.maximum(foam,.42*caps*outside*eases((shore_-1.)/3.))
    foam = np.maximum(foam,wakes(X,D))
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    weed = np.clip(.5+1.6*bd._fractal(.55*X+3.,.75*D,53,4),0.,1.)                         # sand and seagrass on the bottom
    u = X*np.array([lens.scale(d,sea) for d in rows])
    near_ = np.exp(-(shore_/3.)**1.3)*(.5+.5*weed)
    fields = dict(
        Foam=np.clip(foam,0.,1.4), Harbour=.66*(1.-outside),
        Shallows=np.clip(np.maximum(.95*near_*outside,.34*np.exp(-off/.9)*(1.-outside)),0.,1.),
        Wind=np.clip(.03+.42*np.clip(.4+1.3*tide,0.,1.)*(.35+.65*np.maximum(1.-outside,eases((-26.-D)/30.)))+.1*np.maximum(0.,swell)*outside,0.,.55),
        **{label: np.exp(-((u-at)/(.5+.03*np.maximum(0.,-8.-D)))**2)*np.interp(D,(-56.,-40.,-8.),(.12,.4,1.)) for label,at in (('Sunset',sunset),('Sunrise',sunrise))})
    use = np.zeros((n-1,rows.size-1),bool)
    wet = ~land|(off < .6)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= wet[i:n-1+i,j:rows.size-1+j]
    i, j = np.nonzero(use)
    m = rows.size
    used, back = np.unique(np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1),return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],(sea+Z).ravel()[used]),1).tolist()]
    ob = mesh('Αιγαίο',points,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])


def ribbon(f, line, r0, r1, z, mat, step=1):
    """A strip along a sampled line, from r0 to r1 metres on its right, draped over the ground."""
    pts = line[::step]+([line[-1]] if (len(line)-1)%step else [])
    for p,q in zip(pts,pts[1:]):
        quad = [(x,d,terrain(x,d)+z) for x,d in (beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0))]
        f.face(quad if r1 > r0 else quad[::-1],mat)


def quay_wall(f, line, low, mat, top=None, cap=.16):
    """A quay wall below a line, land on its left, with a mitred coping of pale stone."""
    out = []
    for k,p in enumerate(line):
        normals = []
        for q,r in ((line[k-1],p) if k else (p,line[1]),(p,line[k+1]) if k+1 < len(line) else (line[k-1],p)):
            n = hypot(r[0]-q[0],r[1]-q[1])
            normals.append(((r[1]-q[1])/n,(q[0]-r[0])/n))                        # towards the water
        (u,v),(s,t) = normals
        c = max(.35,1.+u*s+v*t)
        out.append(((u+s)/c,(v+t)/c,top if top is not None else terrain(*p)))
    for (a,b),(c,e),(u,v,h),(s,t,k) in zip(line,line[1:],out,out[1:]):
        f.face([(a,b,low),(c,e,low),(c,e,k),(a,b,h)],mat)
        if cap:
            o, i, w = .035, cap, .024
            f.face([(a+o*u,b+o*v,h-.09),(c+o*s,e+o*t,k-.09),(c+o*s,e+o*t,k+w),(a+o*u,b+o*v,h+w)],'Pale stone')
            f.face([(a+o*u,b+o*v,h+w),(c+o*s,e+o*t,k+w),(c-i*s,e-i*t,k+w),(a-i*u,b-i*v,h+w)],'Pale stone')


def garden(x, d):
    """Grass on the castle hill, inside the walls and in the old moat beside the Palace."""
    return interpolate(rampart,x)+.8 < d < 13.5 and -5.2 < x < 9.3


def grounds():
    """The quays and streets: level at the water, then over the castle hill to the depth where the kit city begins."""
    f, g = Frame('Road bed'), Frame('Προκυμαίες')
    end = 21.6
    xs = sorted({*np.arange(-36.,36.1,1.2).round(2).tolist(),*[p[0] for p in port+harbourside+beach if abs(p[0]) < 36.],-8.6})
    levels = [2.6,4.4,5.6,6.8,8.2,9.8,11.4,13.,14.6,16.2,17.8,19.4,end]
    for a,b in zip(xs,xs[1:]):
        a, b = a+1e-4, b-1e-4
        inland = 2.3*(a > 15.9)                                                            # the sand before the promenade
        p, q = front_of(a)+inland, front_of(b)+inland
        rows = [(p,q)]+[(d,d) for d in [-9.,-5.,-1.,*levels] if d > max(p,q)+.3]
        for (s,t),(u,v) in zip(rows,rows[1:]):
            f.face([(a,s,terrain(a,s)),(b,t,terrain(b,t)),(b,v,terrain(b,v)),(a,u,terrain(a,u))],'Lawn' if garden((a+b)*.5,(s+u)*.5) else 'Pale paving' if u < 4.5 else 'Paving')
    for pairs,head in ((sides_of_mole,bastion),(pier,pier_head),(naillac,naillac_head)):
        out = 1 if head is not bastion else -1
        for (a,b),(c,e) in zip(pairs,pairs[1:]):
            loop = [a,c,e,b] if head is bastion else [a,c,e,b]
            f.face([(*p,0.) for p in (loop if area(loop) > 0 else loop[::-1])],'Pale paving')
        f.face([(*p,0.) for p in (head if area(head) > 0 else head[::-1])],'Pale paving')
    # The walls of the quays, land on the left of every line.
    quay_wall(g,port,sea-.4,'Quay stone',0.,.2)
    quay_wall(g,harbourside,sea-.4,'Quay stone',0.,.2)
    quay_wall(g,[a for a,_ in sides_of_mole]+bastion[1:-1]+[b for _,b in sides_of_mole][::-1],sea-.4,'Quay stone',0.,.2)
    quay_wall(g,([a for a,_ in naillac]+naillac_head[1:-1]+[b for _,b in naillac][::-1]),sea-.4,'Quay stone',0.,.2)
    quay_wall(g,[a for a,_ in pier]+pier_head[1:-1]+[b for _,b in pier][::-1],sea-.4,'Quay stone',0.,.2)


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
    """A solar water heater: a dark collector below a white tank."""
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


# --- Walls, towers and battlements -----------------------------------------------------------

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


def battered(f, loop, levels, mat):
    """Walls over an outline as rings of (height, metres outwards)."""
    rings = [[(*p,z) for p in swell(loop,t)] for z,t in levels]
    for low,high in zip(rings,rings[1:]):
        for i in range(len(loop)):
            j = (i+1)%len(loop)
            f.face([low[i],low[j],high[j],high[i]],mat)


def course(f, loop, z, out, h, mat='Pale stone'):
    """A string course round an outline."""
    battered(f,loop,[(z-h*.5,0.),(z-h*.38,out),(z+h*.3,out),(z+h*.5,0.)],mat)


def turned(f, loop):
    """An outline of a frame in camera-local metres."""
    return [local(f,*p) for p in loop]


def tooth(g, u, z, w, high, thick, mat):
    a, b, e = u-w*.5, u+w*.5, z+high
    v = [(a,0.,z),(b,0.,z),(b,thick,z),(a,thick,z),(a,0.,e),(b,0.,e),(b,thick,e),(a,thick,e)]
    g.shape(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    g.shape(v,[(4,5,6,7)],'Pale stone')


def teeth(g, w, z, mat, first=0., last=0., merlon=.27, gap=.17, low=.13, high=.23, thick=.11):
    """The crown of a straight wall: a low breastwork with square merlons. first and last leave the corners to the neighbours."""
    a, b = -w*.5+first, w*.5-last
    v = [(a,0.,z),(b,0.,z),(b,thick,z),(a,thick,z),(a,0.,z+low),(b,0.,z+low),(b,thick,z+low),(a,thick,z+low)]
    g.shape(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    g.shape(v,[(4,5,6,7)],'Pale stone')
    n = max(1,round((b-a-merlon)/(merlon+gap)))
    for i in range(n+1):
        tooth(g,a+merlon*.5+(b-a-merlon)*i/n,z+low,merlon,high,thick,mat)


def crown(f, loop, z, mat, **shape):
    """Battlements on every side of an outline. Each corner belongs to the wall that ends there."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        g, w = wall_frame(f,a,b)
        teeth(g,w,z,mat,shape.get('thick',.11),**shape)


def round_crown(f, r, z, mat, merlon=.25, gap=.17, low=.13, high=.23, thick=.11, m=32):
    q = r-thick
    ring = [(cos(2*pi*i/m),sin(2*pi*i/m)) for i in range(m)]
    v = [(s*u,s*w,h) for s,h in ((r,z),(r,z+low),(q,z+low),(q,z)) for u,w in ring]
    for k,tone in enumerate((mat,'Pale stone',mat)):
        f.shape(v,[(k*m+i,k*m+(i+1)%m,k*m+m+(i+1)%m,k*m+m+i) for i in range(m)],tone)
    n = round(2*pi*r/(merlon+gap))
    for i in range(n):
        a, e = 2*pi*i/n, .5*merlon/r
        arc = [a-e,a,a+e]
        v = [(s*cos(t),s*sin(t),h) for t in arc for s,h in ((r,z+low),(r,z+low+high),(q,z+low+high),(q,z+low))]
        f.shape(v,[(4*k,4*k+4,4*k+5,4*k+1) for k in (0,1)]+[(4*k+2,4*k+6,4*k+7,4*k+3) for k in (0,1)]+[(0,1,2,3),(11,10,9,8)],mat)
        f.shape(v,[(4*k+1,4*k+5,4*k+6,4*k+2) for k in (0,1)],'Pale stone')


def corbel(g, u, z, out, h, mat, w=.075):
    """A small stepped stone that carries the crown."""
    v = [(u+s*w*.5,d,e) for s in (-1,1) for d,e in ((.0,z-h),(-.45*out,z-.62*h),(-out,z-.3*h),(-out,z),(0.,z))]
    g.shape(v,[(0,5,6,1),(1,6,7,2),(2,7,8,3),(4,3,2,1,0),(5,6,7,8,9)],mat)


def slit(g, u, z, h=.34, w=.05):
    """An arrow slit in its splayed frame."""
    g.box(u,-.004,z+h*.5,w+.07,.024,h+.09,'Pale stone')
    panel(g,u,-.02,z+h*.5,w,h,'Shade')


def gunport(g, u, z, r=.11):
    """A low splayed opening for a gun, in a frame of slightly paler stone."""
    w, h = 1.5*r, 1.1*r
    v = [(u+i*a,d,z+j*c) for a,c,d in ((1.6*w,1.75*h,-.002),(1.6*w,1.75*h,-.022),(w,h,-.022),(.75*w,.75*h,-.006)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    g.shape(v,[(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in (0,1) for i in range(4)],'Trim' if r > .1 else 'Pale stone')
    g.shape(v,[(8+i,8+(i+1)%4,12+(i+1)%4,12+i) for i in range(4)]+[(12,13,14,15)],'Shade')


def square_tower(f, w, l, foot, h, mat, out=.1, batter=.13, sill=.4, belts=1, windows=(), step=.18, **shape):
    """A square tower round the origin: battered foot, string courses, a crown on corbels. windows: (side 0-3 from the front, u, z, kind)."""
    loop = rectangle(w,l)
    knee = foot+(h-foot)*sill
    battered(f,loop,[(foot,batter),(knee,0.),(h,0.)],mat)
    for i in range(belts):
        course(f,loop,knee+(h-knee)*i/max(1,belts)*.98,.03,.07)
    battered(f,loop,[(h-.02,0.),(h-.02,out),(h+.05,out)],mat)
    wide = swell(loop,out)
    f.face([(*p,h+.05) for p in wide],'Stone')
    crown(f,wide,h+.05,mat,**shape)
    for k,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
        g, n = wall_frame(f,a,b)
        if facing(*turned(f,(a,b))) > -.15:
            m = max(2,round(n/step))
            for i in range(m+1):
                corbel(g,(n-.08)*(i/m-.5),h-.02,out,.17,mat)
        for side,u,z,kind in windows:
            if side == k:
                kind(g,u,z)


def round_tower(f, r, foot, h, mat, out=.1, batter=.12, sill=.42, n=32, step=.18, slits=()):
    """A round tower with a crown on corbels. slits: (angle in degrees from the front, height)."""
    knee = foot+(h-foot)*sill
    lathe(f,[(foot,r+batter),(knee,r),(h,r)],mat,n,lid=False)
    lathe(f,[(knee-.035,r),(knee-.03,r+.03),(knee+.02,r+.03),(knee+.035,r)],'Pale stone',n,lid=False)
    lathe(f,[(h-.02,r),(h-.02,r+out),(h+.05,r+out)],mat,n,lid=False)
    f.face([((r+out)*cos(2*pi*i/n),(r+out)*sin(2*pi*i/n),h+.05) for i in range(n)],'Stone')
    round_crown(f,r+out,h+.05,mat,m=n)
    m = round(2*pi*r/step)
    for i in range(m):
        a = 360.*i/m
        g = f.child(r*sin(radians(a)),-r*cos(radians(a)),0.,a)
        if facing(*turned(g,((-.1,0.),(.1,0.)))) > -.2:
            corbel(g,0.,h-.02,out+.004,.17,mat)
    for a,z in slits:
        slit(f.child((r-.004)*sin(radians(a)),-(r-.004)*cos(radians(a)),0.,a),0.,z)


def curtain(f, a, b, h, mat, foot=-.12, thick=.75, batter=.17, ports=(), first=0., last=0.):
    """A stretch of town wall: battered foot, cordon, wall walk and battlements. The town lies on its left."""
    g, w = wall_frame(f,a,b)
    s, e, knee = -w*.5, w*.5, .95
    g.face([(s,-batter,foot),(e,-batter,foot),(e,0.,knee),(s,0.,knee)],mat)
    g.face([(s,0.,knee),(e,0.,knee),(e,0.,h),(s,0.,h)],mat)
    for z,k in ((knee,.03),(h-.05,.045)):
        g.shape([(u,d,z+v) for u in (s,e) for d,v in ((0.,-.05),(-k,-.03),(-k,.025),(0.,.05))],[(0,4,5,1),(1,5,6,2),(2,6,7,3)],'Pale stone')
    g.face([(s,0.,h),(e,0.,h),(e,thick,h),(s,thick,h)],'Stone')
    g.face([(e,thick,foot),(s,thick,foot),(s,thick,h+.13),(e,thick,h+.13)],mat)
    g.face([(s,thick-.09,h+.13),(e,thick-.09,h+.13),(e,thick,h+.13),(s,thick,h+.13)],'Pale stone')
    g.face([(s,thick-.09,h),(e,thick-.09,h),(e,thick-.09,h+.13),(s,thick-.09,h+.13)],mat)
    teeth(g,w,h,mat,first,last)
    for u,z in ports:
        gunport(g,u,z,.085)
    return g, w


def moulding(f, line, frame, mat, glass=None, depth=.94):
    """A moulded frame along the outline of an opening, given as (x, z) from the left foot over the top to the right foot."""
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


def ogive(w, h, rise, n=5, x=0., z=0.):
    """The outline of a pointed arch that springs at h."""
    r = (w*w*.25+rise*rise)/w
    c, e = r-w*.5, atan2(rise,r-w*.5)
    half = [(c-r*cos(e*i/n),h+r*sin(e*i/n)) for i in range(n+1)]
    return [(x+u,z+v) for u,v in [(-w*.5,0.)]+half+[(-u,v) for u,v in reversed(half[:-1])]+[(w*.5,0.)]]


def pointed(g, u, z, w=.24, h=.36, glass=None, frame=.035):
    """A Gothic window: pointed frame, sill and a slim mullion."""
    line = ogive(w,h,.72*w,5,u,z)
    moulding(g,line,frame,'Pale stone',glass)
    g.box(u,-.02,z-.02,w+.14,.06,.04,'Pale stone')
    if w > .2:
        g.box(u,-.018,z+(h+.3*w)*.5,.022,.016,h+.3*w,'Pale stone')


def crossed(g, u, z, w=.24, h=.36, glass=None):
    """A cross window: stone mullion and transom, a moulded head on brackets."""
    g.box(u,-.006,z+h*.5,w+.1,.032,h+.1,'Pale stone')
    panel(g,u,-.0235,z+h*.5,w,h,glass)
    g.box(u,-.026,z+h*.5,.028,.016,h,'Pale stone')
    g.box(u,-.0265,z+h*.61,w,.016,.028,'Pale stone')
    g.box(u,-.034,z+h+.075,w+.17,.07,.03,'Pale stone')


def climber(name, spots, rng):
    """Bougainvillea against the walls: (x, d, z, width, height, tone)."""
    f = Frame('Bougainvillea • '+name)
    tone = [f'Blossom {i}' for i in range(4)]
    green = [f'Leaf {i}' for i in range(7)]
    for x,d,z,w,h,k in spots:
        for i in range(max(3,round(9*w*h))):
            u, v = rng.uniform(-.5,.5), rng.random()**.8
            s = rng.uniform(.13,.2)
            f.spray(x+u*w*(1.1-.5*v),d-.05*rng.random(),z+v*h,s,.6*s,s,tone[k] if rng.random() < .8 else tone[max(0,k-1)],rng,n=5,shades=tone[:3])
        for i in range(max(2,round(4*w))):
            s = rng.uniform(.14,.2)
            f.spray(x+rng.uniform(-.5,.5)*w,d-.04,z+.05+.12*rng.random(),s,.7*s,s,green[rng.choice((2,3))],rng,n=5,shades=green)


wall_high = 2.05


def town_walls(rng):
    """The harbour wall with its towers, the corner at Saint Paul's Gate and the wall below the Palace."""
    f = Frame('Τείχη')
    for k,(a,b) in enumerate(zip(rampart,rampart[1:])):
        h = wall_high+(.45 if k >= 7 else 0.)+(.35 if k == 8 else 0.)
        n = hypot(b[0]-a[0],b[1]-a[1])
        ports = [(n*((i+.5)/m-.5),1.38) for m in (round(n/2.3),) for i in range(m)] if k != 4 else ()
        curtain(f,a,b,h,'Rampart stone',ports=ports)
        mark([a,b,(b[0]-.75*(b[1]-a[1])/n,b[1]+.75*(b[0]-a[0])/n),(a[0]-.75*(b[1]-a[1])/n,a[1]+.75*(b[0]-a[0])/n)],h+.2)
    g = Frame('Πύργοι των τειχών')
    for (x,d),r,h,t in ((rampart[1],.95,2.95,0.),(rampart[2],.9,2.85,0.),(rampart[3],.8,2.8,0.)):
        round_tower(g.child(x,d+.12,0.,t),r,-.12,h,'Tower stone',slits=((-12.,1.7),(38.,1.7),(14.,.75)))
    # Saint Paul's corner: a square tower with a small gate beside it.
    x, d = rampart[6]
    c = g.child(x+.12,d+.28,0.,-12.)
    square_tower(c,1.7,1.7,-.12,2.95,'Tower stone',belts=2,windows=((0,-.38,1.75,slit),(0,.38,1.75,slit),(1,0.,1.75,slit),(3,0.,1.75,slit)))
    c = g.child(-5.95,4.35,0.,degrees(atan2(rampart[6][1]-rampart[5][1],rampart[6][0]-rampart[5][0])))
    c.box(0.,-.02,.68,1.,.14,1.6,'Tower stone')
    moulding(c.child(0.,-.09,-.02),ogive(.56,.66,.3),.07,'Pale stone','Shade')
    course(c,rectangle(1.,.14,0.,-.02),1.44,.03,.07)
    for (x,d),w,h,t in ((rampart[7],1.45,2.95,18.),(rampart[8],1.55,3.35,36.)):
        c = g.child(x,d+.2,0.,t)
        square_tower(c,w,w,-.12,h,'Tower stone',belts=2,windows=((0,-.3,h*.62,slit),(0,.3,h*.62,slit),(3,0.,h*.62,slit)))
    # The gate through the wall below the Palace: two broad arches for the street into the old town.
    a, b = rampart[7], rampart[8]
    t = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    c = g.child(a[0]+.42*(b[0]-a[0]),a[1]+.42*(b[1]-a[1]),0.,t)
    c.box(0.,-.1,1.02,2.1,.34,2.3,'Tower stone')
    for s in (-1,1):
        moulding(c.child(s*.48,-.27,-.02),ogive(.7,.72,.42),.08,'Pale stone','Shade')
        slit(c.child(s*.48,-.27),0.,1.55,.26)
    course(c,rectangle(2.1,.34,0.,-.1),2.1,.035,.08)
    teeth(c.child(0.,-.27),2.1,2.17,'Tower stone')
    for x,d,u,v in ((-24.4,9.4,-24.,11.4),(-21.,8.4,-20.4,10.3),(-16.4,6.9,-15.9,8.8),(-12.2,5.4,-11.7,7.2),(-3.4,2.5,-3.7,4.2),(-1.2,3.,-1.5,4.7),(2.6,4.2,2.2,6.),(4.5,5.2,3.9,6.8),(7.6,8.3,6.6,9.4)):
        f.light('Τείχη',(x,d,.25),17.,.3,'ffc27c',(u,v,1.3))
    climber('Τείχη',((-12.1,7.05,0.,1.1,1.2,1),(-16.4,8.55,0.,1.6,1.4,0),(-22.4,10.4,0.,1.8,1.3,1),(-3.4,3.95,0.,.9,1.15,0),(-1.7,4.3,0.,1.4,1.45,1),(4.2,6.5,0.,.9,1.2,2),(6.55,8.95,0.,1.,1.5,0)),rng)


def marine_gate():
    """The gate to the commercial harbour between its two great round towers, with a marble relief over the arch."""
    x, d, t = gate
    f = Frame('Θαλασσινή Πύλη',x,d,0.,t)
    for s in (-1,1):
        round_tower(f.child(s*1.17,.16),.76,-.12,3.2,'Tower stone',slits=((-s*24.,2.2),(s*22.,2.2),(0.,1.0)))
    h = 2.62
    f.box(0.,.2,h*.5-.06,1.2,.7,h+.12,'Tower stone')
    f.face([(-.6,-.25,h),(.6,-.25,h),(.6,.55,h),(-.6,.55,h)],'Stone')
    front = f.child(0.,-.15)
    moulding(front.child(0.,0.,-.02),ogive(.62,.72,.36,6),.075,'Marble','Shade')
    moulding(front.child(0.,0.,-.02),ogive(.8,.72,.46,6),.05,'Pale stone')
    # The relief: three figures under small canopies, and three shields below them. No lettering anywhere.
    front.box(0.,-.012,1.72,.62,.05,.5,'Marble')
    panel(front,0.,-.0385,1.71,.54,.4,'Old marble')
    for i,u in enumerate((-.17,0.,.17)):
        k = 1. if i == 1 else .88
        front.lump(u,-.04,1.6,.05,.03,.1*k,'Marble',n=6)
        front.lump(u,-.045,1.72*(1.-.015*(i != 1)),.026,.026,.032,'Marble',n=6)
        front.prism([(u-.075,1.86),(u+.075,1.86),(u,1.96)],-.075,.05,'Marble')
    for u in (-.17,0.,.17):
        front.prism([(u-.045,1.4),(u-.03,1.3),(u,1.265),(u+.03,1.3),(u+.045,1.4)],-.03,.03,'Marble')
    for i in range(6):
        corbel(front,-.4+.16*i,h-.02,.1,.17,'Tower stone')
    front.box(0.,-.05,h+.01,.98,.1,.08,'Tower stone')
    teeth(front.child(0.,-.1,0.),.9,h+.05,'Tower stone')
    f.light('Θαλασσινή Πύλη',(0.,-.5,.7),5.,.2,'ffc27c')
    for s in (-1,1):
        f.light('Θαλασσινή Πύλη',(s*1.1,-2.3,.25),20.,.3,'ffc983',(s*1.,-.6,1.8))
    mark([local(f,*p) for p in rectangle(4.,1.4,0.,.2)],3.1)
# --- The Palace of the Grand Master ----------------------------------------------------------

floor_of_palace = 1.6                   # the terrace it stands on


def palace_of_the_grand_master(rng):
    """A square castle round a court: broad battlemented walls, square towers at the corners and in the fronts, the keep, and the crowns of
    the two round gate towers on the far side."""
    x, d, t = palace
    p = Frame('Παλάτι του Μεγάλου Μαγίστρου',x,d,floor_of_palace,t)
    stone, a, b, h, wing = 'Palace stone', 3.75, 3.45, 2.95, 1.45
    outer, court = rectangle(2*a,2*b), rectangle(2*a-2*wing,2*b-2*wing)
    battered(p,outer,[(-1.75,.36),(.35,.0),(h,.0)],stone)
    course(p,outer,.35,.035,.08)
    course(p,outer,1.72,.028,.06)
    course(p,outer,h-.05,.045,.09)
    for (q,r),(s,u) in zip(zip(outer,outer[1:]+outer[:1]),zip(court,court[1:]+court[:1])):
        p.face([(*q,h),(*r,h),(*u,h),(*s,h)],'Stone')
        p.face([(*u,-.05),(*s,-.05),(*s,h),(*u,h)],stone)
        g, w = wall_frame(p,u,s)
        g.box(0.,.05,h+.06,w,.1,.12,stone)
    p.face([(*q,-.04) for q in court],'Pale paving')
    crown(p,outer,h,stone,merlon=.29,gap=.19)
    # The gallery over the court, seen across the front wings.
    for (q,r) in ((court[3],court[2]),(court[2],court[1])):
        g, w = wall_frame(p,q,r)
        n = 9
        for i in range(n):
            u = w*((i+.5)/n-.5)
            arch(g.child(u,-.004,h-.95),w/n*.7,.42,.16,.03,'Pale stone',panes[4] if i%3 else panes[5],n=6)
    # Towers: (x, d, width, length, height, belts).
    lit = lambda warm=.6: pane(rng,rng.random() < warm)
    def cross(g, u, z): crossed(g,u,z,.23,.36,lit())
    def gothic(g, u, z): pointed(g,u,z,.21,.34,lit())
    def small(g, u, z): crossed(g,u,z,.15,.2,lit(.3))
    for u,v,w,l,top,belts,openings in (
            (-a+.68,-b+.66,1.6,1.56,4.0,3,((0,-.36,2.1,cross),(0,.36,2.1,cross),(0,0.,3.15,gothic),(0,0.,1.0,small),(3,-.36,2.1,cross),(3,.36,2.1,cross),(3,0.,3.15,gothic),(3,0.,1.0,small))),
            (.62,-b+.3,1.25,.86,3.55,2,((0,-.27,2.15,gothic),(0,.27,2.15,gothic),(0,0.,1.05,small))),
            (a-.62,-b+.62,1.48,1.48,4.0,3,((0,-.33,2.1,cross),(0,.33,2.1,cross),(0,0.,3.15,gothic),(0,0.,1.0,small))),
            (1.9,-1.35,1.62,1.62,4.75,3,((0,-.34,3.7,gothic),(0,.34,3.7,gothic),(3,-.34,3.7,gothic),(3,.34,3.7,gothic))),
            (-a+.3,.35,.86,1.3,3.55,2,((3,-.28,2.15,gothic),(3,.28,2.15,gothic),(3,0.,1.05,small))),
            (-a+.64,b-.64,1.5,1.5,3.85,3,((3,-.33,2.1,cross),(3,.33,2.1,cross),(3,0.,3.05,gothic),(3,0.,1.0,small),(0,0.,3.35,slit))),
            (a-.64,b-.64,1.4,1.4,4.1,2,((0,0.,3.3,gothic),(3,0.,3.3,gothic)))):
        square_tower(p.child(u,v),w,l,-1.75,top,stone,batter=.3,sill=.365,belts=belts,windows=openings,merlon=.25,gap=.16)
    for s in (-1,1):                                                          # the round towers of the main gate look south, away from us
        round_tower(p.child(s*.86,b+.18),.64,-1.,4.15,stone,slits=((-20.,3.5),(20.,3.5)))
    # The fronts between the towers.
    north, east = p.child(0.,-b), p.child(-a,0.,0.,-90.)
    for u in (-1.95,-1.5,-1.05,-.6,1.55,2.02):
        crossed(north,u,2.08,.22,.38,lit())
    for u in (-1.95,-1.05,1.78):
        crossed(north,u,1.0,.16,.22,lit(.3))
    for u in (-1.5,-.6):
        slit(north,u,.98,.3)
    for u in (1.98,1.5,1.02):                                                 # east: in this frame x runs from the far end to the near corner
        crossed(east,-u,2.08,.22,.38,lit())
    for u in (.72,1.14,1.56):
        pointed(east,u,2.02,.24,.42,lit(.9))
    for u in (1.5,-1.1,-1.9):
        crossed(east,u,1.0,.16,.22,lit(.3))
    # Buttresses, a stair door with its bridge and the chimneys.
    for u in (-2.17,-.12,1.36,2.5):
        north.box(u,-.06,.95,.12,.16,1.25,stone)
    for u,v in ((-1.2,-2.75),(.2,2.6),(-2.9,-.9),(2.95,.6)):
        p.box(u,v,h+.2,.22,.2,.4,stone)
        p.box(u,v,h+.42,.28,.26,.05,'Pale stone')
    p.box(-1.1,b-.75,h+.16,1.5,.7,.32,stone)
    p.box(-1.1,b-.75,h+.34,1.6,.8,.04,'Pale stone')
    g = p.child(1.9,-1.35,4.8)
    g.tube((0.,0.,0.),(0.,0.,1.35),.022,'White paint',.014,n=6)
    g.lump(0.,0.,1.37,.03,.03,.03,'Gold',n=6)
    flag('Γαλανόλευκη • Παλάτι',*local(g,.012,0.),floor_of_palace+4.8+.82,.74,166.)
    mark(turned(p,outer),floor_of_palace+h)
    # Warm light from the terrace on both fronts, and from the roofs on the keep and the gate towers.
    for at,watts,to in (((-2.5,-b-1.75,.1),46.,(-2.3,-b,1.9)),((-.3,-b-1.9,.1),46.,(-.2,-b,1.9)),((2.6,-b-1.8,.1),46.,(2.4,-b,2.)),((-a-1.7,-2.1,.1),42.,(-a,-2.,1.9)),((-a-1.8,.4,.1),42.,(-a,.4,1.9)),((-a-1.7,2.5,.3),38.,(-a,2.4,2.))):
        p.light('Παλάτι',at,watts,.35,'ffc983',to)
    for at,watts,to in (((1.9,-2.95,3.25),9.,(1.9,-2.1,4.4)),((.3,-1.3,3.4),9.,(1.2,-1.3,4.3)),((-.1,1.6,3.3),12.,(-.1,3.2,4.))):
        p.light('Παλάτι',at,watts,.25,'ffd49a',to)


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


def castle_hill(rng):
    """The gardens between the harbour wall and the Palace: pines, cypresses, palms and a retaining wall."""
    f = Frame('Κήποι του Παλατιού')
    a, b, c = (-4.4,8.8), (.55,6.95), (7.4,12.1)
    line = [(-6.2,10.2),a,(-1.8,7.35),b,(3.6,8.75),c]
    for p,q in zip(line,line[1:]):                                            # the terrace wall
        g, n = wall_frame(f,p,q)
        g.face([(-n*.5,-.05,.2),(n*.5,-.05,.2),(n*.5,0.,1.42),(-n*.5,0.,1.42)],'Rampart stone')
        g.box(0.,.06,1.45,n+.05,.2,.07,'Pale stone')
    return line
# --- The mole: three windmills, the fort and the deer ----------------------------------------

def cloth(f, corners, belly, mat, m=6, k=5, seams=None, reef=None):
    """A bellied sail over four corners (tack, clew, peak, throat). belly is its draught along each axis."""
    a, b, c, e = [np.array(p,float) for p in corners]
    v = np.array(belly,float)
    def at(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(e*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.3+.7*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    net = [at(i/k,j/m) for j in range(m+1) for i in range(k+1)]
    f.shape(net,[(j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i) for j in range(m) for i in range(k)],mat)
    if seams:
        for t in np.linspace(0.,1.,seams+2)[1:-1].tolist():
            line = [at(i/k,t) for i in range(k+1)]
            f.line(line,.007,'Seam',n=3)
    return at


def windmill(x, d, turn, spin, rolled, rng):
    """A round mill of squared stone with a shingled cone. The wheel has twelve spars, stayed from a long pole, and small jib sails."""
    f = Frame('Ανεμόμυλοι',x,d,0.,turn)
    lathe(f,[(-.02,.98),(.1,.98),(.1,.88)],'Quay stone',28,lid=False)
    lathe(f,[(.08,.86),(1.1,.79),(2.28,.75)],'Mill stone',28,lid=False)
    lathe(f,[(2.24,.755),(2.27,.8),(2.34,.8),(2.36,.75)],'Pale stone',28,lid=False)
    rows, r, z = [], .92, 2.33
    for i in range(9):                                                                      # courses of shingles, each over the one below
        q = r-.1
        rows += [(z,r),(z+.022,r),(z+.13,max(.05,q))]
        r, z = max(.07,q+.012), z+.118
    lathe(f,rows,'Shingle',28)
    f.tube((0.,0.,z-.05),(0.,0.,z+.2),.022,'Oak',.012,n=6)
    f.lump(0.,0.,z+.22,.04,.04,.045,'Oak',n=7)
    for a,z,w,h,kind in ((-62.,.1,.34,.44,'door'),(-20.,1.3,.17,.24,'window'),(-74.,1.55,.17,.24,'window'),(24.,.62,.17,.22,'window'),(62.,1.5,.17,.24,'window')):
        r = .86-.075*min(1.,z/1.1)
        g = f.child((r-.012)*sin(radians(a)),-(r-.012)*cos(radians(a)),z,a)
        if kind == 'door':
            g.box(0.,-.07,-.03,.62,.24,.1,'Quay stone')
            arch(g,w,h,.15,.055,'Pale stone','Door',n=8)
            for u in (-.085,.0,.085):
                g.box(u,-.014,.26,.008,.008,.46,'Shade')
        else:
            g.box(0.,-.004,h*.5,w+.09,.04,h+.09,'Pale stone')
            panel(g,0.,-.026,h*.5,w,h,panes[4])
            g.box(0.,-.03,h*.5,.018,.012,h,'Blue shutter')
            g.box(0.,-.0305,h*.6,w,.012,.018,'Blue shutter')
    c, big = f.child(0.,-1.22,2.6), 1.45
    c.tube((0.,1.9,0.),(0.,-.12,0.),.055,'Oak',.05,n=8)
    c.tube((0.,-.1,0.),(0.,-.95,0.),.03,'Oak',.014,n=6)
    c.tube((0.,.05,0.),(0.,-.1,0.),.12,'Oak',.11,n=10)
    at = lambda i, r, q=0.: (r*cos(spin+pi*i/6),q,r*sin(spin+pi*i/6))
    for i in range(12):
        c.tube(at(i,.05),at(i,big),.024,'Timber',.012,n=5)
        c.tube((0.,-.93,0.),at(i,big*.985),.0045,'Rope',n=3)
        c.tube(at(i,big*.985),at(i+1,big*.985),.0045,'Rope',n=3)
        # A jib on every spar: some set, most of them half rolled up.
        full = 0. if rolled or i in (4,9) else rng.choice((.5,.62,.8))
        if full:
            p, q = np.array(at(i,big*.2,-.02)), np.array(at(i,big*.95,-.02))
            e = np.array(at(i+1,big*(.45+.45*full),-.05))
            e = q+(e-q)*(.55+.45*full)
            cloth(c,(tuple(p),tuple(p+(e-p)*.12),tuple(e),tuple(q)),(0.,-.05,0.),'Canvas',4,3)
        else:
            c.tube(at(i,big*.24),at(i,big*.93),.034,'Canvas',.026,n=6)
    mark([local(f,.85*cos(t),.85*sin(t)) for t in (2*pi*k/10 for k in range(10))],3.2)


def boulder(rng, count=15):
    """An angular block of quarry stone: the hull of a few points on a ball, as points and faces."""
    b = bmesh.new()
    for i in range(count):
        z, a = 1.-2.*(i+.5)/count, 2.39996*i+rng.uniform(-.35,.35)
        r, k = sqrt(max(0.,1.-z*z)), rng.uniform(.78,1.08)
        b.verts.new((k*r*cos(a),k*r*sin(a),max(-.6,min(.72,k*z+rng.uniform(-.12,.12)))))
    bmesh.ops.convex_hull(b,input=b.verts[:],use_existing_faces=False)
    bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    b.verts.index_update()
    out = [tuple(v.co) for v in b.verts], [tuple(v.index for v in q.verts) for q in b.faces]
    b.free()
    return out


def rocks(name, spots, rng, size=.36):
    """Broken stone at the foot of the quays: pale on top, dark at the water."""
    f = Frame(name)
    for x,d,s,z in spots:
        r = size*s
        g = f.child(x,d,z,rng.uniform(0.,360.))
        tone = rng.choice(('Rock','Pale rock','Pale rock','Stone')) if z > sea+.1 else rng.choice(('Wet rock','Wet rock','Rock'))
        a, b, c = r*rng.uniform(.95,1.25), r*rng.uniform(.7,.95), r*rng.uniform(.7,.95)
        points, faces = boulder(rng)
        g.shape([(a*u,b*v,c*w) for u,v,w in points],faces,tone)


def armour(rng):
    """Boulders along the sea side of the mole, round the fort and before the pier."""
    spots = []
    outer = [a for a,_ in sides_of_mole]+bastion[1:9]
    loops = [[a for a,_ in pairs]+head[1:-1]+[b for _,b in pairs][::-1] for pairs,head in ((sides_of_mole,bastion),(pier,pier_head),(naillac,naillac_head))]
    for line,count in ((outer,215),([b for _,b in pier]+pier_head[::-1][1:5],96),([b for _,b in naillac]+naillac_head[::-1][1:5],70)):
        pts = walk(line,.12)
        for k in range(count):
            p = pts[rng.randrange(len(pts))]
            r = rng.uniform(.0,.95)
            for s in (-1.,1.):
                x, d = beside(p,s*(.28+r))
                if not any(encloses(q,x,d) for q in loops) and terrain_free(x,d):
                    spots.append((x,d,rng.uniform(.6,1.25)*(1.-.3*r),sea+.24-.36*r+rng.uniform(-.06,.1)))
                    break
    rocks('Ογκόλιθοι',spots,rng)


def terrain_free(x, d):
    """On the open water: in front of the town, and not in the basin of Mandraki or in the harbour mouth."""
    if d > front_of(x)-.2:
        return False
    if hypot(x-5.75,d+19.8) < 1.:
        return False
    if -9.2 < x < 16. and d > -20.2:                                              # the basin lies to the right of the mole and behind the pier
        mole = interpolate(sorted((d_,x_) for x_,d_ in [((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in sides_of_mole]+[(2.,-18.),(4.,-20.6)]),d)
        arm = interpolate(sorted((x_,d_) for x_,d_ in [((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in pier]+[(6.6,-20.3)]),x)
        return x < mole if x < 5.7 else d < arm
    return True


def fort_saint_nicholas(rng):
    """The round tower of 1464 inside its low bastion, with the small white lighthouse on top."""
    x, d = fort
    f = Frame('Άγιος Νικόλαος',x,d,0.,0.)
    skirt = [(-1.9,-.35),(-1.35,-1.55),(-.1,-2.),(1.25,-1.75),(2.05,-.75),(1.95,.65),(1.05,1.65),(-.45,1.85),(-1.6,1.1)]
    battered(f,skirt,[(-.1,.17),(.5,0.),(1.02,0.)],'Fort stone')
    course(f,skirt,.98,.045,.09)
    f.face([(*p,1.02) for p in skirt],'Stone')
    # Its parapet, thick and low, cut by embrasures.
    for k,(a,b) in enumerate(zip(skirt,skirt[1:]+skirt[:1])):
        g, w = wall_frame(f,a,b,1.02)
        thick, n = .22, max(1,round(w/1.0))
        for i in range(n+1):
            p, q = -w*.5+(w*(i-.5)/n+.12 if i else 0.), -w*.5+(w*(i+.5)/n-.12 if i < n else w)
            if q-p > .05:
                c, e = p+(.12 if i == 0 else .05), q-(.12 if i == n else .05)
                v = [(p,0.,0.),(q,0.,0.),(e,thick,0.),(c,thick,0.),(p,0.,.28),(q,0.,.28),(e,thick,.33),(c,thick,.33)]
                g.shape(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Fort stone')
                g.shape(v,[(4,5,6,7)],'Pale stone')
        if k in (0,1,2,3):
            gunport(f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))),0.,.71,.072)
    # The round tower.
    lathe(f,[(.9,1.3),(1.5,1.18),(2.45,1.16)],'Fort stone',36,lid=False)
    lathe(f,[(1.47,1.18),(1.48,1.215),(1.54,1.215),(1.56,1.18)],'Pale stone',36,lid=False)
    lathe(f,[(2.4,1.16),(2.42,1.22),(2.5,1.22),(2.52,1.16)],'Pale stone',36,lid=False)
    f.face([(1.17*cos(2*pi*i/36),1.17*sin(2*pi*i/36),2.5) for i in range(36)],'Stone')
    round_crown(f,1.17,2.5,'Fort stone',merlon=.4,gap=.24,low=.12,high=.17,thick=.17,m=36)
    for a,z in ((-38.,1.95),(6.,1.95),(47.,1.95)):
        slit(f.child(1.158*sin(radians(a)),-1.158*cos(radians(a)),0.,a),0.,z,.26,.07)
    g = f.child(1.26*sin(radians(-14.)),-1.26*cos(radians(-14.)),1.02,-14.)
    arch(g,.3,.32,.15,.05,'Pale stone','Door',n=8)
    # The lighthouse: a white tower with a gallery, a lantern and a green cap.
    g = f.child(.22,.12,2.5)
    lathe(g,[(0.,.5),(.3,.5),(.33,.44)],'Limewash',12)
    lathe(g,[(.3,.33),(1.5,.225)],'White paint',18,lid=False)
    lathe(g,[(1.47,.23),(1.52,.36),(1.58,.36)],'White paint',18)
    for i in range(12):
        a = 2*pi*i/12
        g.tube((.335*cos(a),.335*sin(a),1.58),(.335*cos(a),.335*sin(a),1.76),.007,'White paint',n=3)
    for z in (1.67,1.76):
        g.line([(.335*cos(2*pi*i/16),.335*sin(2*pi*i/16),z) for i in range(17)],.007,'White paint',n=3)
    lathe(g,[(1.58,.17),(1.66,.17)],'White paint',10)
    lathe(g,[(1.66,.15),(1.9,.15)],'Lamp glow',10,lid=False)
    for i in range(5):
        a = 2*pi*i/5+.2
        g.tube((.16*cos(a),.16*sin(a),1.64),(.16*cos(a),.16*sin(a),1.92),.01,'Dark green',n=4)
    lathe(g,[(1.9,.19),(1.93,.2),(2.02,.13),(2.08,.04),(2.18,.015)],'Dark green',12)
    for a,z in ((-20.,.55),(-14.,1.05)):
        panel(g.child(.31*sin(radians(a)),-.315*cos(radians(a)),z,a),0.,-.012,0.,.09,.14,'Blue shutter')
    # Stair, flag, old guns and a few visitors.
    s = f.child(-2.05,.75,0.,-62.)
    for i in range(6):
        s.box(0.,-.75+.16*i,.075+.075*i,.55,.16,.15+.15*i,'Stone')
    q = f.child(.98,-1.12,1.02)
    q.tube((0.,0.,0.),(0.,0.,2.75),.018,'White paint',.012,n=5)
    flag('Γαλανόλευκη • Άγιος Νικόλαος',*local(q,.01,0.),3.25,.72,166.)
    for u,v,t in ((-1.05,-1.35,-28.),(1.35,-1.2,34.)):
        g = f.child(u,v,1.02,t)
        for e in (-1,1):
            g.box(e*.05,.05,.06,.026,.22,.08,'Timber')
        g.tube((0.,.15,.12),(0.,-.26,.15),.04,'Iron',.028,n=7)
    people('Άγιος Νικόλαος • επισκέπτες',[(*local(f,u,v),z,n) for u,v,z,n in ((-.75,-1.45,1.02,2),(.35,-1.6,1.02,1),(1.6,-.2,1.02,2),(-1.45,.1,1.02,1),(.75,-.35,2.5,2),(-.6,-.3,2.5,1),(2.6,-1.75,0.,2),(-1.6,-1.95,0.,1))],rng,.3)
    mark(turned(f,skirt),1.3)
    f.light('Άγιος Νικόλαος',(-1.2,-3.,.35),16.,.3,'ffcb8a',(-.3,-1.,1.3))
    f.light('Άγιος Νικόλαος',(2.6,-1.6,.35),14.,.3,'ffcb8a',(.9,-.4,1.5))
    f.light('Άγιος Νικόλαος',(.22,-.95,2.75),4.,.2,'ffe2b4',(.22,.1,3.4))


def limb(f, path, mat, n=9):
    """A smooth body along (x, z, half width, half height, sideways). Rings share their points, so it shades softly."""
    v = []
    for i,(x,z,w,h,s) in enumerate(path):
        a, b = path[max(0,i-1)], path[min(len(path)-1,i+1)]
        u, e = b[0]-a[0], b[1]-a[1]
        k = hypot(u,e)
        nx, nz = -e/k, u/k
        for j in range(n):
            t = 2*pi*j/n
            v.append((x+nx*h*sin(t),s+w*cos(t),z+nz*h*sin(t)))
    m = len(path)
    f.shape(v,[(n*i+j,n*i+(j+1)%n,n*i+n+(j+1)%n,n*i+n+j)[::-1] for i in range(m-1) for j in range(n)]+[tuple(range(n)),tuple(reversed(range(n*m-n,n*m)))],mat)


def deer(f, male, size=1.12):
    """The bronze of a stag or a doe in side view, its head towards +x."""
    b = 'Bronze'
    g = f.child()
    k = size if male else size*.94
    g.x, g.d, g.z = g.x*k, g.d*k, g.z*k
    slim = 1. if male else .92
    limb(g,[(x,z,w*slim,h*slim,0.) for x,z,w,h in ((-.535,.70,.02,.03),(-.51,.70,.08,.1),(-.43,.695,.13,.16),(-.25,.68,.137,.165),(0.,.66,.137,.16),(.2,.665,.142,.18),(.33,.7,.125,.185),
         (.42,.79,.095,.15),(.485,.92,.072,.112),(.525,1.05,.058,.085),(.56,1.15,.056,.07),(.62,1.21,.058,.066),(.7,1.2,.048,.053),(.78,1.165,.034,.038),(.84,1.14,.028,.03),(.86,1.13,.012,.014))],b,12)
    for s,step in ((-1,.07),(1,-.05)):
        limb(g,[(-.39,.66,.05,.13,s*.075),(-.36,.48,.045,.09,s*.085),(-.43+.3*step,.32,.027,.042,s*.085),(-.42+step*.8,.16,.019,.023,s*.085),(-.405+step,.04,.02,.025,s*.085),(-.385+step,.0,.026,.036,s*.085)],b,8)
        step = -step
        limb(g,[(.31,.66,.045,.1,s*.075),(.31+.2*step,.46,.034,.052,s*.08),(.325+.6*step,.3,.023,.029,s*.08),(.31+.9*step,.15,.017,.019,s*.08),(.32+step,.04,.019,.023,s*.08),(.34+step,.0,.026,.034,s*.08)],b,8)
        ear = [(.55,s*.05,1.225),(.5,s*.12,1.285),(.44,s*.17,1.29),(.49,s*.1,1.235)]
        g.shape(ear+[(x,q+.012*s,z-.018) for x,q,z in ear],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],b)
        if male:
            beam = [(.575,s*.045,1.26),(.52,s*.1,1.38),(.475,s*.17,1.52),(.5,s*.215,1.66),(.58,s*.225,1.78)]
            for (p,q),r in zip(zip(beam,beam[1:]),(.022,.019,.016,.013)):
                g.tube(p,q,r,b,r*.86,n=6)
            for p,q in ((beam[0],(.7,s*.07,1.37)),(beam[1],(.64,s*.15,1.5)),(beam[2],(.62,s*.23,1.63)),(beam[3],(.44,s*.25,1.8))):
                g.tube(p,q,.015,b,.005,n=5)
    g.lump(-.545,0.,.68,.035,.03,.075,b,n=6)


def columns_of_the_deer():
    """A stag and a doe on tall columns where the harbour opens."""
    soft_names.add('Ελάφια')
    f = Frame('Κολόνες των ελαφιών')
    for (x,d),turn,male in ((stag,0.,True),(doe,180.,False)):
        c = f.child(x,d)
        for w,z,h in ((1.25,.06,.12),(1.02,.18,.12)):
            c.box(0.,0.,z,w,w,h,'Stone')
        c.box(0.,0.,.62,.74,.74,.8,'Pale stone')
        c.box(0.,0.,.29,.82,.82,.1,'Marble')
        c.box(0.,0.,1.04,.84,.84,.09,'Marble')
        lathe(c,[(1.08,.33),(1.14,.33),(1.18,.27),(2.4,.262),(4.02,.225),(4.05,.27),(4.1,.27),(4.12,.24),(4.2,.34)],'Church stone',24)
        c.box(0.,0.,4.245,.72,.72,.09,'Marble')
        c.box(0.,0.,4.33,1.02,.4,.08,'Bronze')
        deer(Frame('Ελάφια',x+(-.08 if male else .08),d,4.37,turn),male)
        c.light('Ελάφια',(-.4 if male else .4,-1.15,.4),12.,.25,'ffd9a4',(0.,-.1,2.8))
        c.light('Ελάφια',(.15 if male else -.15,-1.25,4.3),24.,.25,'ffe0b4',(0.,0.,5.15))


def promenade_on_the_mole(rng):
    """People, lamps, benches and mooring posts between the mills."""
    inner, outer = [b for _,b in sides_of_mole], [a for a,_ in sides_of_mole]
    g = Frame('Μώλος • φανάρια')
    spots = []
    for i,p in enumerate(walk(inner,1.05)):
        x, d = beside(p,.2)                                                     # the mole lies on the right of its inner edge
        if hypot(x-inner[0][0],d-inner[0][1]) < .4:
            continue
        lathe(g.child(x,d),[(0.,.055),(.09,.04),(.12,.065),(.15,.06)],'Iron',8)
        if i%3 == 1:
            x, d = beside(p,.42)
            street_lamp(g.child(x,d,0.,degrees(p[2])),.95,1,lit=i%6 == 1,watt=5.)
        if rng.random() < .8:
            x, d = beside(p,rng.uniform(.5,1.05))
            if min(hypot(x-a,d-b) for a,b in mills) > 1.25:
                spots.append((x,d,0.,rng.choice((1,2,2,3))))
    for i,p in enumerate(walk(outer,1.4)):
        x, d = beside(p,-.42)
        if i%2 and min(hypot(x-a,d-b) for a,b in mills) > 1.2 and d < .5:
            bench(g.child(x,d,0.,degrees(p[2])+90.*0),.62)
        elif min(hypot(x-a,d-b) for a,b in mills) > 1.2 and d < .5:
            spots.append((x,d,0.,rng.choice((1,2))))
    people('Μώλος • κόσμος',spots,rng,.31)
    for (x,d),w in zip(mills,(11.,11.,11.)):
        g.light('Ανεμόμυλοι',(x-.2,d-1.75,.4),w,.3,'ffcb8a',(x,d-.6,1.8))
        g.light('Ανεμόμυλοι',(x+1.1,d-2.9,1.5),15.,.3,'ffd9a4',(x+.6,d-1.,2.6))


def bathers(rng):
    """Swimmers off the rocks, and towels in the last sun."""
    f = Frame('Κολυμβητές')
    for x,d,t in ((-4.9,-9.6,20.),(-5.7,-8.3,140.),(-3.4,-13.4,60.),(-3.9,-12.,200.),(-2.6,-16.2,80.),(-6.9,-6.1,330.),(-2.9,-19.6,120.),(18.4,-18.6,30.),(20.2,-19.4,150.),(21.7,-18.9,80.),(17.2,-17.9,220.)):
        g = f.child(x,d,sea+.02,t)
        skin = rng.choice(('Skin','Skin','Dark skin'))
        g.lump(.0,0.,.07,.05,.045,.055,skin,n=7)
        g.lump(-.01,0.,.1,.048,.046,.035,rng.choice(('Hair','Hair','Red','White paint','Yellow')),n=7)
        g.lump(-.14,0.,.015,.12,.07,.035,skin,n=7)
        for s in (-1,1):
            g.tube((-.05,s*.06,.03),(.13,s*(.12 if s > 0 else .06),.045 if s > 0 else .015),.018,skin,n=4)
    for x,d,t,tone in ((-7.05,-1.75,50.,'Yellow'),(-5.35,-5.2,62.,'Sky blue'),(-3.05,-9.05,58.,'Red'),(-.45,-14.1,80.,'White paint')):
        g = f.child(x,d,.03,t)
        g.box(0.,0.,0.,.24,.56,.012,tone)
        g.lump(0.,-.0,.05,.06,.15,.045,'Skin',n=7)
        g.lump(0.,.2,.05,.042,.045,.045,'Hair',n=6)
        for s in (-1,1):
            g.tube((s*.035,-.1,.04),(s*.04,-.27,.03),.024,'Skin',n=4)
# --- Ships and boats -------------------------------------------------------------------------

soft_names = set()                      # lofted shapes that are shaded smoothly


def soft(f, name):
    soft_names.add(name)
    return f.child(name=name)


def hull(f, name, l, b, stations, bands, deck='Deck', *, rake=.06, draft=.05, rub=None, stern=None, bulwark=0., inside=None):
    """A hull along x with its bow towards +x. stations: (position, share of the half beam, height of the side) in lengths,
    bands: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    us, ks, hs = [list(v) for v in zip(*stations)]
    def skin(u, q, s, out=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        foot = .86-.5*max(0.,(u-.08)/.42)**1.3-.2*max(0.,(-u-.36)/.14)
        w = k*(foot+(1.-foot)*max(0.,q)**.75) if q >= 0. else .55*k*foot
        return float(u-rake*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+out), h*l*q if q >= 0. else -draft*l
    fine = sorted({*us,*np.linspace(us[0],us[-1],22).round(4).tolist()})
    g, m = soft(f,name), len(fine)
    edge = [-1.,0.]+[q for q,_ in bands]
    tones = [bands[0][1]]+[t for _,t in bands]
    for q0,q1,tone in zip(edge,edge[1:],tones):
        rows = [q0,(q0+q1)*.5,q1] if q1-q0 > .3 and q0 >= 0. else [q0,q1]
        for s in (-1,1):
            v = [skin(u,q,s) for q in rows for u in fine]
            faces = [(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(len(rows)-1) for i in range(m-1)]
            g.shape(v,[q[::-s] for q in faces],tone)
    cut = lambda u: 1.-bulwark/float(np.interp(u,us,hs))
    for u,v in zip(fine,fine[1:]):
        q, r = cut(u), cut(v)
        f.face([skin(u,q,-1),skin(v,r,-1),skin(v,r,1),skin(u,q,1)],deck)
        if bulwark:
            for s in (-1,1):
                f.face([skin(u,q,s,-.006*l),skin(u,1.,s,-.006*l),skin(v,1.,s,-.006*l),skin(v,r,s,-.006*l)][::s],inside or bands[-1][1])
    if ks[0] > .1:
        f.face([skin(us[0],q,-1) for q in reversed(edge)]+[skin(us[0],q,1) for q in edge],stern or bands[-1][1])
    if rub:
        for s in (-1,1):
            f.line([skin(u,1.,s) for u in fine],.0065*l,rub,n=5)
    return skin


def cabin(f, low, z0, high, z1, mat, roof=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def loop(line):
        return [(x,-w) for x,w in line]+[(x,w) for x,w in reversed(line)]
    a, b = loop(low), loop(high)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat)
    f.face([(*p,z1) for p in b],roof or mat)


def sailor(f, rng, h=.36, shirt=None, seated=False, cap=None):
    """A person at work or at rest on board."""
    shirt = shirt or rng.choice(('White paint','Blue','Red','Sky blue','Navy','Yellow'))
    skin = rng.choice(('Skin','Skin','Dark skin'))
    z = 0. if not seated else -.28*h
    if seated:
        for s in (-1,1):
            f.tube((0.,s*.05*h,.2*h),(.22*h,s*.06*h,.2*h),.055*h,'Navy',n=5)
            f.tube((.22*h,s*.06*h,.2*h),(.24*h,s*.06*h,.0),.045*h,'Navy',.05*h,n=5)
    else:
        for s in (-1,1):
            f.tube((s*.05*h,s*.05*h,0.),(0.,s*.045*h,.46*h),.05*h,'Navy',.055*h,n=5)
    f.tube((0.,0.,.42*h+z),(0.,0.,.8*h+z),.1*h,shirt,.12*h,n=7)
    for s in (-1,1):
        f.tube((0.,s*.11*h,.77*h+z),(.16*h,s*.13*h,.55*h+z),.032*h,skin if s > 0 else shirt,n=4)
    f.lump(0.,0.,.9*h+z,.07*h,.065*h,.085*h,skin,n=7)
    f.lump(-.012*h,0.,.94*h+z,.068*h,.07*h,.06*h,cap or rng.choice(('Hair','Hair','Straw hat','White paint')),n=7)
    if cap == 'Straw hat':
        f.tube((0.,0.,.95*h+z),(0.,0.,.965*h+z),.13*h,cap,n=9)


def at_sea(kind, name):
    """The frame of a boat in the traffic list, and its length."""
    _,x,d,t,l,b,_ = next(r for r in traffic if r[0] == kind)
    return Frame(name,x,d,sea,t), l, b, t


def stripes(f, a, b, n, colours, drop, sag=.0):
    """Signal flags on a line between two points."""
    def at(t):
        p = [u+(v-u)*t for u,v in zip(a,b)]
        return p[0],p[1],p[2]-sag*4.*t*(1.-t)
    f.line([at(i/8) for i in range(9)],.004,'Rope',n=3)
    for i in range(n):
        p, q = at((i+.2)/n), at((i+.8)/n)
        m = [(u+v)*.5 for u,v in zip(p,q)]
        f.face([p,(m[0],m[1]-.02,m[2]-drop),q],colours[i%len(colours)])


def schooner(rng):
    """The wooden schooner off the harbour: gaff sails, topsails and three jibs in cream cotton, and a carved and gilded stern."""
    f, l, b, turn = at_sea('schooner','Σκούνα')
    k = lambda *p: tuple(v*l for v in p)
    v = 'Varnish'
    skin = hull(f,'Σκούνα • σκαρί',l,b,((-.5,.66,.172),(-.45,.77,.16),(-.32,.94,.138),(-.12,1.,.124),(.08,.99,.123),(.24,.86,.134),(.36,.6,.152),(.44,.33,.168),(.49,.1,.18),(.505,.02,.184)),
                ((.1,'Antifouling'),(.16,'White paint'),(.56,v),(.62,'Gold'),(.8,'Oak'),(.86,'White paint'),(1.,v)),'Deck',rake=.09,rub='Oak',stern='Oak',bulwark=.03,inside='White paint')
    for s in (-1,1):                                                          # wales and gun-port lids
        for q in (.34,.8):
            f.line([skin(-.49+.05*i,q,s,.002) for i in range(20)],.0036*l,'Oak',n=4)
        for i in range(6):
            x, d, z = skin(-.34+.105*i,.7,s,.004)
            f.box(x,d,z,.026*l,.008*l,.018*l,'Gold')
            f.box(x,d+s*.002*l,z,.018*l,.009*l,.012*l,'Shade')
    # The transom: a gilded frame, four lit windows, scrolls on both sides and a rosette. No name.
    t = f.child(-.5*l,0.,0.,-90.)                                              # looking at the stern: x to the right is the port side turned about
    edge = [skin(-.5,q,s) for s,qs in ((-1,(.12,.35,.62,.86,1.)),(1,(1.,.86,.62,.35,.12))) for q in qs]
    f.line([(x-.004*l,d,z) for x,d,z in edge],.0055*l,'Gold',n=5)
    w = b*.33
    for z,r in ((.082,.0035),(.128,.0045)):
        f.tube((-.503*l,-w,z*l),(-.503*l,w,z*l),r*l,'Gold',n=5)
    for i in range(4):
        q = (i-1.5)*.043*l
        f.box(-.502*l,q,.105*l,.006*l,.031*l,.036*l,'Gold')
        f.box(-.5045*l,q,.105*l,.004*l,.023*l,.027*l,panes[5] if i%2 else panes[3])
        f.box(-.5065*l,q,.105*l,.002*l,.0035*l,.027*l,'Oak')
    for s in (-1,1):
        for i in range(7):                                                      # scrolls
            a = .5+.62*i
            r = (.021-.0024*i)*l
            f.lump(-.505*l,s*(.085*l+r*cos(a)*.55)*.86,.145*l+r*sin(a)*.6,.004*l,.0052*l,.0052*l,'Gold',n=6)
            f.lump(-.505*l,s*(.052*l-.006*i*l),(.058-.002*(i-3)**2*.35)*l,.0035*l,.0045*l,.0045*l,'Gold',n=5)
    f.lump(-.505*l,0.,.148*l,.005*l,.014*l,.011*l,'Gold',n=9,bands=4)
    f.tube((-.5*l,0.,.18*l),(-.515*l,0.,.205*l),.004*l,'Iron',n=5)               # the stern lantern
    f.tube((-.516*l,0.,.2*l),(-.516*l,0.,.222*l),.0075*l,'Lamp glow',.009*l,n=6)
    f.tube((-.516*l,0.,.222*l),(-.516*l,0.,.232*l),.0105*l,'Gold',.002*l,n=6)
    f.box(-.512*l,0.,.035*l,.018*l,.012*l,.11*l,'Oak')
    # Rails on turned posts, deckhouse, skylight, hatch, boat, barrels, coils, wheel.
    for s in (-1,1):
        posts = [skin(-.48+.041*i,1.,s,-.002*l) for i in range(23)]
        for x,d,z in posts:
            f.tube((x,d,z),(x,d,z+.026*l),.0028*l,'White paint',n=4)
        f.line([(x,d,z+.027*l) for x,d,z in posts],.0042*l,v,n=4)
    cabin(f,[k(-.33,.062),k(-.17,.066)],.105*l,[k(-.33,.062),k(-.17,.066)],.158*l,'White paint')
    cabin(f,[k(-.34,.07),k(-.16,.074)],.158*l,[k(-.34,.07),k(-.16,.074)],.165*l,v,'Deck')
    for s in (-1,1):
        for i in range(4):
            f.box((-.31+.04*i)*l,s*(.0632+.001*i)*l,.135*l,.024*l,.003*l,.02*l,'Gold')
            f.box((-.31+.04*i)*l,s*(.0645+.001*i)*l,.135*l,.017*l,.003*l,.014*l,panes[4])
    f.box(.02*l,0.,.105*l,.08*l,.075*l,.03*l,v)
    f.box(.02*l,0.,.122*l,.086*l,.081*l,.006*l,'Oak')
    f.box(-.06*l,0.,.106*l,.05*l,.05*l,.034*l,v)
    f.box(.27*l,0.,.118*l,.03*l,.06*l,.024*l,'Oak')
    f.tube((.27*l,-.042*l,.128*l),(.27*l,.042*l,.128*l),.0085*l,'Iron',n=8)
    for x,d in ((-.13,-.075),(-.115,-.083),(.1,-.08)):
        f.tube(k(x,d,.094),k(x,d,.12),.0095*l,'Timber',n=8)
    for x,d in ((.07,.07),(.19,-.06),(-.4,.06)):
        f.tube(k(x,d,.1),k(x,d,.108),.014*l,'Rope',n=9)
    f.tube(k(-.415,0.,.13),k(-.415,0.,.165),.006*l,'Oak',n=5)
    for i in range(8):
        a = pi*i/8
        f.tube((-.408*l,-.024*l*cos(a),.166*l-.024*l*sin(a)),(-.408*l,.024*l*cos(a),.166*l+.024*l*sin(a)),.0018*l,v,n=3)
    f.line([(-.408*l,.018*l*cos(2*pi*i/12),.166*l+.018*l*sin(2*pi*i/12)) for i in range(13)],.0026*l,v,n=4)
    # Spars. The wind comes over the starboard bow, so booms and gaffs lie to port.
    port_ = radians(19.)
    f.tube(k(.4,0.,.165),k(.765,0.,.238),.0105*l,v,.005*l,n=7)
    f.lump(*k(.49,0.,.168),.018*l,.012*l,.014*l,'Gold',n=7)                       # the figurehead, a plain gilded scroll
    f.lump(*k(.507,0.,.18),.009*l,.008*l,.011*l,'Gold',n=6)
    rig = ((.165,.84,.25,.225,.555,.2),(-.135,.95,.365,.255,.62,.225))
    s = soft(f,'Σκούνα • πανιά')
    for i,(u,h,boom,gaff,throat,foot) in enumerate(rig):
        f.tube(k(u,0.,.1),k(u-.02,0.,h),.0125*l,'Oak',.0055*l,n=8)
        f.lump(*k(u-.02,0.,h+.004),.008*l,.008*l,.006*l,'Gold',n=6)
        f.box((u-.014)*l,0.,.7*h*l,.016*l,.075*l,.005*l,'Oak')
        end = (u-.01-boom*cos(port_),boom*sin(port_),foot+.012)
        peak = (u-.018-gaff*cos(port_*.8)*.82,gaff*sin(port_*.8)*.82,throat+gaff*.56)
        f.tube(k(u-.008,0.,foot-.006),k(*end),.0062*l,'Oak',.0045*l,n=6)
        f.tube(k(u-.014,0.,throat+.004),tuple(q*l for q in peak),.0052*l,'Oak',.0036*l,n=6)
        lift = lambda q, e: (q[0],q[1],q[2]+e)
        corners = [k(u-.022,.002,foot+.006),k(*lift((end[0]+.012,end[1]*.97,end[2]),.004)),k(peak[0]+.006,peak[1],peak[2]-.012),k(u-.028,.002,throat-.006)]
        cloth(s,corners,(-.004*l,.042*l,0.),'Canvas',9,6,seams=7)
        for j in range(9):                                                       # mast hoops
            z = foot+.02+(throat-foot-.04)*j/8
            f.tube(k(u-.0135*(z/h)-.002,0.,z),k(u-.0135*(z/h)-.002,0.,z+.0035),.0145*l,'Timber',n=8)
        top = [k(u-.03,.003,throat+.03),k(peak[0]+.03,peak[1]*.86,peak[2]+.012),k(u-.031,.002,h-.03),k(u-.026,.002,h-.03)]
        cloth(s,top,(0.,.016*l,0.),'Canvas',6,4,seams=3)
        f.line([tuple(end[q]*l for q in range(3)),k(end[0]+.03,end[1]*.4,.13)],.0016*l,'Rope',n=3)     # sheet
        f.tube(tuple(q*l for q in peak),k(u-.019,0.,.9*h),.0014*l,'Rope',n=3)
        for q in (-1,1):                                                          # shrouds and ratlines
            feet, head = [skin(u-.035+.03*j,1.,q) for j in range(4)], k(u-.0145,q*.004,.71*h)
            for p in feet:
                f.tube(p,head,.0015*l,'Iron',n=3)
            for j in range(1,11):
                e = j/12
                p, r = [tuple(a+(c-a)*e for a,c in zip(g,head)) for g in (feet[0],feet[-1])]
                f.tube(p,r,.0011*l,'Rope',n=3)
            f.tube(k(u-.018,q*.036,.7*h),k(u-.02,0.,.98*h),.0013*l,'Iron',n=3)
    for tack,clew,head,e in (((.5,0.,.2),(.205,.062,.2),(.146,0.,.6),.03),((.635,0.,.222),(.3,.085,.226),(.1435,0.,.71),.036),((.755,0.,.248),(.41,.1,.27),(.1405,0.,.8),.038)):
        cloth(s,[k(*tack),k(*clew),k(head[0]+.006,.004,head[2]-.004),k(*head)],(0.,e*l,0.),'Canvas',9,5,seams=6)
        f.tube(k(*tack),k(*head),.0014*l,'Iron',n=3)
        f.tube(k(*clew),k(clew[0]-.08,clew[1]*1.05,.15),.0014*l,'Rope',n=3)
    f.tube(k(.145,0.,.835),k(-.155,0.,.945),.0013*l,'Iron',n=3)
    f.tube(k(.76,0.,.236),skin(.47,.3,-1),.0014*l,'Iron',n=3)
    # Crew.
    g = f.child(name='Σκούνα • πλήρωμα')
    for u,d,z,a,shirt,cap in ((-.445,.0,.135,0.,'White paint','Straw hat'),(-.37,-.075,.112,-90.,'Blue',None),(-.09,-.075,.096,-70.,'Red',None),(.09,-.045,.094,30.,'White paint','White paint'),(.215,-.055,.104,-40.,'Sky blue',None),(.33,.0,.124,10.,'Yellow',None),(-.02,.06,.096,120.,'White paint',None),(.42,.0,.14,0.,'Navy','White paint')):
        sailor(g.child(*k(u,d,z),a),rng,.41,shirt,cap=cap)
    f.tube(k(-.485,-.03,.175),k(-.53,-.045,.3),.0032*l,v,n=5)
    flag('Γαλανόλευκη • Σκούνα',*local(f,-.529*l,-.0445*l),sea+.262*l,.62,164.)
    f.light('Σκούνα',k(-.3,-.05,.24),5.,.12,'ffc27c')
    f.light('Σκούνα',k(.08,-.05,.24),5.,.12,'ffc27c')
    f.light('Σκούνα',k(-.05,-.42,.16),30.,.35,'ffd9ac',k(-.05,0.,.42))


def caique(f, name, l, rng, paint, trim, *, house=True, nets=True, lamps=0, crew=1, awning=None):
    """A wooden fishing caique, pointed at both ends, with a high stem."""
    b = .35*l
    skin = hull(f,name+' • σκαριά',l,b,((-.5,.05,.215),(-.46,.33,.188),(-.36,.7,.158),(-.18,.96,.136),(.02,1.,.132),(.2,.88,.144),(.33,.63,.168),(.42,.35,.196),(.48,.12,.222),(.505,.02,.235)),
                ((.17,'Antifouling'),(.25,'White paint' if paint != 'White paint' else trim),(.76,paint),(.87,trim),(1.,paint)),'Planks',rake=.09,rub='Varnish',bulwark=.035,inside='White paint' if paint != 'White paint' else 'Sky blue')
    f.tube((.485*l,0.,.2*l),(.52*l,0.,.29*l),.013*l,'Varnish',.009*l,n=6)
    f.tube((-.49*l,0.,.18*l),(-.51*l,0.,.25*l),.012*l,'Varnish',.009*l,n=6)
    for s in (-1,1):
        f.line([skin(-.44+.04*i,.5,s,.002) for i in range(22)],.0045*l,trim,n=4)
        for u in (-.2,.12):
            x, d, z = skin(u,.55,s,.02*l)
            f.lump(x,d,z,.026*l,.016*l,.028*l,'Rubber',n=8)
    z = .105*l
    if house:
        cabin(f,[(-.34*l,.075*l),(-.14*l,.085*l)],z,[(-.335*l,.07*l),(-.145*l,.08*l)],z+.2*l,'White paint')
        f.box(-.24*l,0.,z+.21*l,.25*l,.21*l,.02*l,trim)
        for s in (-1,1):
            for u in (-.29,-.195):
                f.box(u*l,s*.0785*l,z+.14*l,.055*l,.006*l,.06*l,panes[2])
        for d in (-.036,.036):
            f.box(-.138*l,d*l,z+.145*l,.006*l,.05*l,.06*l,panes[2])
    f.tube((.06*l,0.,z),(.045*l,0.,.72*l),.0125*l,'Varnish',.007*l,n=6)
    f.tube((.055*l,0.,.24*l),(-.2*l,0.,.5*l),.007*l,'Varnish',n=5)
    for a in ((.5*l,0.,.27*l),(-.495*l,0.,.24*l)):
        f.tube((.046*l,0.,.7*l),a,.0028*l,'Rope',n=3)
    for s in (-1,1):
        f.tube((.046*l,0.,.66*l),skin(.0,1.,s),.0028*l,'Rope',n=3)
    if awning:
        g = [(-.02*l,.42*l),(.36*l,.33*l)]
        for i in range(4):
            u, v = [.0+.09*q*1. for q in (i,i+1)]
            for s in (-1,1):
                f.face([(u*l,0.,(.44-.12*u)*l),(v*l,0.,(.44-.12*v)*l),(v*l,s*(.15-.14*v)*l,(.38-.12*v)*l),(u*l,s*(.15-.14*u)*l,(.38-.12*u)*l)][::-s],awning if i%2 else 'White paint')
    if nets:
        for u,d,r,tone in ((-.41,.0,.055,'Net'),(.2,.02,.075,'Net'),(.29,-.03,.05,'Orange')):
            f.lump(u*l,d*l,z+.03*l,r*l,r*.9*l,.045*l,tone,rng,n=8,bands=4)
        for i in range(7):
            a = 2.4*i
            f.lump(.2*l+.06*l*cos(a),.02*l+.05*l*sin(a),z+(.055+.01*(i%3))*l,.011*l,.011*l,.009*l,rng.choice(('Orange','White paint','Red')),n=6)
    for i in range(3):
        f.box((-.07+.055*i)*l,(-.06,.055,-.045)[i]*l,z+.02*l,.05*l,.07*l,.035*l,('White paint','Sky blue','Orange')[i])
    for i in range(lamps):                                                      # the big lamps for night fishing, on a bar over the stern
        d = (i-(lamps-1)*.5)*.075*l
        f.tube((-.44*l,d,.2*l),(-.47*l,d,.36*l),.0045*l,'Iron',n=4)
        f.tube((-.47*l,d,.34*l),(-.47*l,d,.375*l),.03*l,'Zinc',.012*l,n=8)
        f.lump(-.47*l,d,.33*l,.018*l,.018*l,.02*l,'Lamp glow',n=7)
    f.lump(.045*l,0.,.73*l,.011*l,.011*l,.013*l,'Lamp glow',n=6)
    for i in range(crew):
        u, d, a = ((.1,-.07,-80.),(-.42,.0,170.),(.31,.0,10.))[i%3]
        sailor(f.child(u*l,d*l,z,a),rng,.38,cap='Straw hat' if i == 0 else None)
    return skin


def sponge_boat(rng):
    """The boat of a sponge diver: sponges drying on deck and on the lines, the air pump, and the diver with his copper helmet on the ladder."""
    f, l, b, turn = at_sea('sponge','Σφουγγαράδικο')
    skin = caique(f,'Σφουγγαράδικο',l,rng,'Greek blue','White paint',house=False,nets=False,crew=0)
    z = .105*l
    for i in range(34):
        a, r = 2.4*i, .095*l*sqrt(i/34.)
        s = rng.uniform(.02,.032)*l
        f.lump(-.2*l+1.35*r*cos(a),r*sin(a),z+.06*l*(1.-r/(.12*l))+.012*l,s,s*.9,s*.8,'Sponge',rng,n=6)
    for a,c,n in (((.046*l,0.,.6*l),(-.49*l,0.,.27*l),11),((.046*l,0.,.6*l),(.5*l,0.,.3*l),10)):                 # strings of sponges
        for i in range(n):
            t = (i+.8)/(n+.6)
            p = [u+(v-u)*t for u,v in zip(a,c)]
            s = rng.uniform(.015,.024)*l
            f.lump(p[0],p[1],p[2]-.02*l,s,s*.9,s*1.1,'Sponge',rng,n=6)
    f.box(.16*l,.02*l,z+.035*l,.09*l,.07*l,.07*l,'Oak')                              # the pump with its two wheels
    for s in (-1,1):
        x, d, h = .16*l, (.02+s*.045)*l, z+.06*l
        f.line([(x+.042*l*cos(2*pi*i/12),d,h+.042*l*sin(2*pi*i/12)) for i in range(13)],.0045*l,'Red',n=4)
        for i in range(3):
            a = pi*i/3
            f.tube((x-.04*l*cos(a),d,h-.04*l*sin(a)),(x+.04*l*cos(a),d,h+.04*l*sin(a)),.003*l,'Red',n=3)
    sailor(f.child(.24*l,.03*l,z,180.),rng,.4,'White paint',cap='Straw hat')
    sailor(f.child(.03*l,-.05*l,z,-90.),rng,.4,'Red')
    sailor(f.child(-.4*l,0.,z+.03*l,0.),rng,.4,'Sky blue')
    # The diver sits on the rail with his feet on the ladder: canvas suit, breastplate and helmet.
    x, d, h = skin(-.06,1.,-1)
    for s in (-1,1):
        f.tube((x+s*.03*l,d-.02*l,h+.01*l),(x+s*.034*l,d-.05*l,-.1*l),.0045*l,'Rope',n=4)
    for i in range(4):
        f.box(x,d-(.028+.007*i)*l,h-.03*l-.035*l*i,.075*l,.014*l,.007*l,'Timber')
    g = f.child(x,d-.012*l,h+.02*l,-90.)
    k = .42
    for s in (-1,1):
        g.tube((0.,s*.06*k,.02*k),(.2*k,s*.07*k,-.02*k),.075*k,'Canvas',n=7)
        g.tube((.2*k,s*.07*k,-.02*k),(.22*k,s*.07*k,-.27*k),.062*k,'Canvas',n=7)
        g.box(.25*k,s*.07*k,-.29*k,.15*k,.085*k,.06*k,'Copper')
        g.tube((0.,s*.13*k,.34*k),(.15*k,s*.15*k,.12*k),.045*k,'Canvas',n=6)
    g.tube((0.,0.,-.02*k),(0.,0.,.36*k),.125*k,'Canvas',.13*k,n=9)
    g.tube((0.,0.,.34*k),(0.,0.,.4*k),.155*k,'Copper',.09*k,n=10)
    g.lump(0.,0.,.51*k,.115*k,.115*k,.125*k,'Copper',n=12,bands=6)
    g.tube((.09*k,0.,.51*k),(.13*k,0.,.51*k),.056*k,'Copper',n=10)
    g.face([(.133*k,.044*k*cos(2*pi*i/10),.51*k+.044*k*sin(2*pi*i/10)) for i in range(10)],panes[1])
    hose = [(-.08*k,0.,.56*k),(-.3*k,.05*k,.62*k),(-.42*k,.02*k,.3*k),(-.62*k,-.1*k,.02*k)]
    g.line(hose,.016*k,'Red',n=5)
    flag('Γαλανόλευκη • Σφουγγαράδικο',*local(f,-.51*l,0.),sea+.27*l,.36,164.)
    f.tube((-.505*l,0.,.2*l),(-.51*l,0.,.4*l),.006*l,'Varnish',n=4)


def excursion_boat(rng):
    """A white day boat on her way back, passengers in the sun and under the awning."""
    f, l, b, turn = at_sea('excursion','Εκδρομικό')
    skin = hull(f,'Εκδρομικό • σκαρί',l,b,((-.5,.84,.13),(-.36,.96,.124),(-.12,1.,.122),(.1,.97,.128),(.26,.8,.144),(.37,.54,.164),(.45,.26,.186),(.51,.02,.206)),
                ((.1,'Antifouling'),(.18,'White paint'),(.24,'Greek blue'),(.74,'White paint'),(.84,'Greek blue'),(1.,'White paint')),'Deck',rake=.1,rub='Greek blue',bulwark=.022)
    a = [(-.42*l,.1*l),(-.1*l,.118*l),(.12*l,.11*l),(.19*l,.075*l),(.22*l,.03*l)]
    in_ = lambda q: [(x-.004*l,w-q*l) for x,w in a]
    cabin(f,a,.1*l,a,.15*l,'White paint')
    cabin(f,in_(.002),.15*l,in_(.004),.192*l,panes[2])
    cabin(f,[(x,w+.006*l) for x,w in a],.192*l,[(x,w+.006*l) for x,w in a],.202*l,'White paint','Deck')
    for (u,w),(v,q),n in zip(a,a[1:],(8,6,3,1)):
        for i in range(u > a[0][0],n+1):
            for s in (-1,1):
                x, d = u+(v-u)*i/n, w+(q-w)*i/n
                f.box(x,s*d,.171*l,.012*l,.008*l,.044*l,'White paint')
    cabin(f,[(.02*l,.06*l),(.1*l,.058*l),(.135*l,.03*l)],.202*l,[(.02*l,.06*l),(.095*l,.055*l),(.125*l,.028*l)],.262*l,'White paint')
    cabin(f,[(.03*l,.0615*l),(.103*l,.0595*l),(.137*l,.031*l)],.226*l,[(.03*l,.0605*l),(.1*l,.0575*l),(.132*l,.03*l)],.25*l,panes[2],'White paint')
    f.box(.07*l,0.,.267*l,.15*l,.145*l,.01*l,'Greek blue')
    n = 8                                                                           # the awning on the upper deck
    for i in range(n):
        u, v = (-.41+.4*i/n)*l, (-.41+.4*(i+1)/n)*l
        for s in (-1,1):
            f.face([(u,0.,.306*l),(v,0.,.306*l),(v,s*.108*l,.286*l),(u,s*.108*l,.286*l)][::-s],'White paint' if i%2 else 'Sky blue')
            f.face([(u,s*.108*l,.286*l),(v,s*.108*l,.286*l),(v,s*.109*l,.272*l),(u,s*.109*l,.272*l)][::-s],'White paint' if i%2 else 'Sky blue')
    for s in (-1,1):
        for i in range(12):
            u = (-.41+.4*i/11)*l
            f.tube((u,s*.104*l,.2*l),(u,s*.104*l,(.288 if i%3 == 0 else .238)*l),.0026*l,'White paint',n=4)
        for z in (.22,.238):
            f.tube((-.41*l,s*.104*l,z*l),(-.01*l,s*.104*l,z*l),.0022*l,'White paint',n=3)
        for i in range(4):
            x, d, z = skin(-.36+.16*i,.6,s,.012*l)
            f.lump(x,d,z,.016*l,.01*l,.018*l,'White paint',n=7)
        f.line([(p[0],p[1]*.95,p[2]+.05*l) for p in (skin(.2+.05*i,1.,s) for i in range(7))],.0024*l,'Steel',n=3)
        for i in range(7):
            p = skin(.2+.05*i,1.,s)
            f.tube((p[0],p[1]*.97,p[2]),(p[0],p[1]*.95,p[2]+.05*l),.002*l,'Steel',n=3)
        for u in (-.3,-.05):
            f.line([(u*l+.015*l*cos(2*pi*i/10),s*.107*l,.222*l+.015*l*sin(2*pi*i/10)) for i in range(11)],.004*l,'Orange',n=4)
    f.tube((.05*l,0.,.27*l),(.035*l,0.,.42*l),.005*l,'White paint',.003*l,n=5)
    f.box(.04*l,0.,.36*l,.006*l,.07*l,.004*l,'White paint')
    f.lump(.035*l,0.,.426*l,.007*l,.007*l,.008*l,'Bulb',n=6)
    stripes(f,(.5*l,0.,.21*l),(.035*l,0.,.41*l),11,('Greek blue','White paint'),.028*l,.012*l)
    stripes(f,(.035*l,0.,.41*l),(-.49*l,0.,.24*l),13,('Greek blue','White paint'),.028*l,.015*l)
    g = f.child(name='Εκδρομικό • επιβάτες')
    for i in range(15):
        u, d = -.385+.0265*i, (-.07,.03,-.045,.075)[i%4]
        f.box(u*l,d*l,.209*l,.018*l,.03*l,.013*l,'Greek blue')
        sailor(g.child(u*l,d*l,.216*l,rng.choice((0.,20.,-30.,-80.))),rng,.33,seated=True)
    for u,d,a in ((.24,-.05,-60.),(.29,.03,20.),(.33,-.02,0.),(.37,.015,30.),(-.46,-.06,200.),(-.45,.04,170.)):
        sailor(g.child(u*l,d*l,.115*l+.02*l*max(0.,(u-.2)/.2),a),rng,.35)
    f.tube((-.49*l,0.,.13*l),(-.51*l,0.,.27*l),.0035*l,'White paint',n=4)
    flag('Γαλανόλευκη • Εκδρομικό',*local(f,-.51*l,0.),sea+.215*l,.4,164.)
    f.light('Εκδρομικό',(-.2*l,-.03*l,.27*l),4.,.12,'ffd9a4')
    f.light('Εκδρομικό',(-.1*l,-.5*l,.2*l),16.,.3,'ffe0b4',(-.05*l,0.,.13*l))


def sailing_yacht(rng):
    """A cruising yacht with everything set."""
    f, l, b, turn = at_sea('yacht','Ιστιοπλοϊκό')
    skin = hull(f,'Ιστιοπλοϊκό • σκαρί',l,b,((-.5,.76,.125),(-.36,.93,.118),(-.14,1.,.113),(.08,.97,.116),(.25,.78,.127),(.39,.46,.142),(.51,.02,.16)),((.1,'Antifouling'),(.17,'White paint'),(.24,'Navy'),(.88,'White paint'),(1.,'Navy')),'Deck',rake=.12,rub='White paint')
    cabin(f,[(-.12*l,.078*l),(.18*l,.062*l),(.28*l,.022*l)],.112*l,[(-.115*l,.066*l),(.14*l,.05*l),(.2*l,.02*l)],.16*l,'White paint')
    for s in (-1,1):
        f.face([(-.09*l,s*.0765*l,.128*l),(.13*l,s*.064*l,.128*l),(.12*l,s*.058*l,.146*l),(-.085*l,s*.071*l,.146*l)][::s if s < 0 else 1][::1 if s < 0 else -1],panes[1])
        f.line([(p[0],p[1]*.95,p[2]+.045*l) for p in (skin(-.48+.12*i,1.,s) for i in range(9))],.0022*l,'Steel',n=3)
        for i in range(9):
            p = skin(-.48+.12*i,1.,s)
            f.tube((p[0],p[1]*.95,p[2]),(p[0],p[1]*.95,p[2]+.045*l),.0022*l,'Steel',n=3)
    mx, h = .08*l, 1.28*l
    f.tube((mx,0.,.11*l),(mx-.02*l,0.,h),.011*l,'Steel',.007*l,n=7)
    f.tube((mx-.012*l,-.085*l,.62*h),(mx-.012*l,.085*l,.62*h),.004*l,'Steel',n=4)
    for s in (-1,1):
        f.line([skin(.05,1.,s),(mx-.012*l,s*.085*l,.62*h),(mx-.019*l,0.,.96*h)],.0024*l,'Zinc',n=3)
    f.tube((mx,0.,.22*l),(-.36*l,.12*l,.232*l),.008*l,'Steel',n=6)
    s = soft(f,'Ιστιοπλοϊκό • πανιά')
    cloth(s,((mx-.014*l,0.,.245*l),(-.355*l,.12*l,.25*l),(mx-.055*l,.006*l,1.25*l),(mx-.03*l,0.,1.25*l)),(0.,.06*l,0.),'White paint',11,6,seams=6)
    cloth(s,((.485*l,0.,.18*l),(-.03*l,.13*l,.2*l),(mx,.006*l,1.12*l),(mx+.004*l,0.,1.12*l)),(0.,.07*l,0.),'White paint',10,6,seams=5)
    f.tube((.5*l,0.,.16*l),(mx-.015*l,0.,1.18*l),.0024*l,'Zinc',n=3)
    f.tube((-.49*l,0.,.13*l),(mx-.02*l,0.,h),.0022*l,'Zinc',n=3)
    g = f.child(name='Ιστιοπλοϊκό • πλήρωμα')
    for u,d,a in ((-.36,-.05,-60.),(-.28,-.06,-80.),(-.4,.03,0.)):
        sailor(g.child(u*l,d*l,.13*l,a),rng,.34,seated=True)
    f.line([(-.46*l,.024*l*cos(2*pi*i/12),.17*l+.024*l*sin(2*pi*i/12)) for i in range(13)],.003*l,'Steel',n=3)


def dinghy(f, l, rng, paint, trim, crew=1, oars=True):
    """A small open rowing boat."""
    skin = hull(f,'Βάρκες • σκαριά',l,.4*l,((-.5,.68,.19),(-.3,.93,.17),(-.02,1.,.165),(.2,.86,.18),(.36,.54,.21),(.46,.22,.245),(.515,.02,.27)),((.16,'Antifouling'),(.76,paint),(1.,trim)),'Planks',rake=.09,rub='Varnish',bulwark=.08,inside='Sky blue')
    for u in (-.3,-.06,.18):
        f.box(u*l,0.,.13*l,.08*l,.33*l*(1.-.5*max(0.,u)),.018*l,'Varnish')
    if oars:
        for s in (-1,1):
            f.tube((-.02*l,s*.08*l,.26*l),(-.14*l,s*.62*l,.04*l),.009*l,'Timber',n=4)
            f.box(-.16*l,s*.69*l,.02*l,.06*l,.14*l,.012*l,'White paint')
    for i in range(crew):
        sailor(f.child((-.06-.22*i)*l,0.,.15*l,180.*(i == 0)),rng,.38,seated=True,cap='Straw hat' if i == 0 else None)


def gull(f, w):
    """A gull gliding on stiff wings."""
    f.lump(0.,0.,0.,.075*w,.22*w,.065*w,'White paint',n=7)
    f.lump(0.,-.2*w,.025*w,.05*w,.06*w,.05*w,'White paint',n=6)
    f.tube((0.,-.24*w,.02*w),(0.,-.32*w,.005*w),.02*w,'Yellow',.006*w,n=4)
    f.face([(-.05*w,.17*w,.0),(.05*w,.17*w,.0),(.08*w,.32*w,.0),(-.08*w,.32*w,.0)],'White paint')
    for s in (-1,1):
        for tone,q in (('White paint',((.04,-.09,.03),(.3,-.15,.12),(.3,.03,.11),(.04,.11,.03))),('Zinc',((.3,-.15,.12),(.5,-.07,.09),(.5,.03,.085),(.3,.03,.11))),('Black',((.5,-.07,.09),(.62,.0,.06),(.5,.03,.085)))):
            f.face([(s*x*w,d*w,z*w) for x,d,z in q][::s],tone)


def boats_at_sea(rng):
    """Everything afloat on the open water."""
    schooner(rng)
    sponge_boat(rng)
    excursion_boat(rng)
    sailing_yacht(rng)
    for kind,paint,trim,lamps,nets,crew,cover in (('caique','White paint','Greek blue',3,True,2,None),('caique 2','Sky blue','White paint',0,True,1,None),('caique 3','White paint','Red',0,True,2,'Greek blue')):
        f, l, b, turn = at_sea(kind,'Καΐκια • '+kind)
        caique(f,'Καΐκια • '+kind,l,rng,paint,trim,lamps=lamps,nets=nets,crew=crew,awning=cover)
        if lamps:
            f.light('Καΐκια',(-.47*l,-.02*l,.42*l),4.,.1,'ffd9a4')
    for kind,paint,trim,crew in (('dinghy','Yellow','White paint',1),('dinghy 2','White paint','Green',2)):
        f, l, b, turn = at_sea(kind,'Βάρκες')
        dinghy(f,l,rng,paint,trim,crew)
    f = Frame('Γλάροι')
    for x,d,z,w,t in ((-5.9,-47.,1.9,.62,40.),(-7.2,-45.,2.7,.56,25.),(3.9,-39.,3.1,.52,-30.),(7.8,-48.,1.5,.62,70.),(-12.,-36.,2.6,.52,10.),(13.6,-46.,2.2,.6,-50.),(-15.5,-48.,1.4,.62,95.),(-3.4,-25.,3.4,.46,20.),(9.6,-27.,3.,.46,-20.),(1.2,-52.5,1.1,.62,55.)):
        gull(f.child(x,d,z,t),w)
    f = Frame('Σημαδούρες')
    for x,d,tone in ((3.6,-24.6,'Green'),(8.6,-24.8,'Red'),(-9.4,-20.5,'Orange'),(16.4,-24.4,'Orange'),(18.8,-24.,'Orange'),(21.2,-23.7,'Orange'),(14.2,-23.8,'Orange')):
        g = f.child(x,d,sea)
        if tone == 'Orange':
            g.lump(0.,0.,.06,.12,.12,.12,tone,n=8)
        else:
            lathe(g,[(-.05,.24),(.14,.24),(.2,.1),(.62,.05),(.66,.05)],tone,10)
            g.lump(0.,0.,.7,.05,.05,.06,'Green light' if tone == 'Green' else 'Red light',n=6)
# --- The old town ----------------------------------------------------------------------------

def inside_wall(x, gap=1.6):
    """The first line of houses behind the harbour wall."""
    return interpolate(rampart,x)+gap


def hall(f, loop, z0, h, mat, floor_mat='Tile floor', *, rail=.15, string=()):
    """A plain stone building with a parapet round its flat roof, over an outline of the frame."""
    deck = terrace(f,loop,z0,h,mat,floor_mat,rail)
    for z in string:
        course(f,loop,z,.025,.05)
    course(f,loop,h-.02,.045,.07)
    return deck


def gothic_front(g, w, z0, z1, rng, *, door=True, bays=None, merlons=False):
    """The face of an inn of the Knights: pointed door, moulded courses, cross windows and shields in marble frames."""
    rows = [z0+.62*(z1-z0)-.14]
    if z1-z0 > 2.2:
        rows = [z0+.42*(z1-z0),z0+.72*(z1-z0)]
    n = bays or max(2,round(w/.62))
    for k,z in enumerate(rows):
        g.box(0.,-.012,z-.09,w-.02,.05,.045,'Pale stone')
        for i in range(n):
            u = w*((i+.5)/n-.5)
            if rng.random() < .3 and k == len(rows)-1:
                pointed(g,u,z,.2,.3,pane(rng,rng.random() < .5))
            else:
                crossed(g,u,z,.21,.3,pane(rng,rng.random() < .5))
    for i in range(1,n):
        if rng.random() < .55:
            u, z = w*(i/n-.5), rows[-1]+.02
            g.box(u,-.012,z+.11,.15,.03,.2,'Marble')
            g.prism([(u-.045,z+.18),(u-.032,z+.08),(u,z+.045),(u+.032,z+.08),(u+.045,z+.18)],-.035,.015,'Old marble')
    if door:
        for u in (-.22*w,.2*w):
            moulding(g.child(u,0.,z0),ogive(.34,.42,.24),.05,'Pale stone','Door' if u < 0 else panes[4])
    for i in range(max(2,round(w/.9))):                                       # gargoyles
        u = w*((i+.5)/max(2,round(w/.9))-.5)
        g.tube((u,0.,z1-.12),(u,-.17,z1-.1),.026,'Pale stone',.02,n=5)
    if merlons:
        teeth(g,w,z1+.15,'Knights stone')


def street_of_the_knights(rng):
    """The inns of the Knights: a row of Gothic fronts in honey stone that steps up towards the Palace."""
    f = Frame('Οδός Ιπποτών')
    a, b = (-13.1,13.5), (-7.75,12.7)
    c = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    x = 0.
    for i,(w,h) in enumerate(((1.3,2.75),(1.15,3.),(1.55,3.2),(1.35,3.5))):
        px, pd = local(c,x+w*.5,.9)
        z = terrain(px,pd)
        loop = rectangle(w-.02,1.7,x+w*.5,.85)
        hall(c,loop,z-.4,h,'Knights stone' if i%2 == 0 else 'House stone',('Tile floor','Terrazzo','Pale tile floor','Tile floor')[i])
        g = c.child(x+w*.5,0.)
        gothic_front(g,w-.02,z,h,rng,merlons=i in (0,2))
        if i%2:
            c.box(x+w*.7,1.1,h+.3,.5,.6,.6,'House stone')
            c.box(x+w*.7,1.1,h+.62,.58,.68,.05,'Pale stone')
        aerial(c.child(x+w*.3,1.2,h))
        mark(turned(c,loop),h+.1)
        reserve(turned(c,loop),.1)
        x += w
    reserve([(-13.2,12.2),(-7.7,11.4),(-7.7,12.8),(-13.2,13.6)])
    people('Οδός Ιπποτών • κόσμος',[(px,pd,terrain(px,pd),2) for px,pd in ((-11.6,12.7),(-9.9,12.4),(-8.4,12.1))],rng,.3)


def hospital(rng):
    """The Hospital of the Knights: a heavy block round a court with a gallery, and a gate chapel in the middle of its front."""
    x, d, t = -16.6, 12.9, -13.
    f = Frame('Νοσοκομείο των Ιπποτών',x,d,0.,t)
    z, h = terrain(x,d), 2.35
    outer, court = rectangle(4.,3.6), rectangle(1.9,1.6)
    battered(f,outer,[(z-.4,0.),(h,0.)],'Knights stone')
    course(f,outer,1.5,.025,.05)
    course(f,outer,h-.02,.045,.07)
    for k,(p,q,r,s) in enumerate(zip(outer,outer[1:]+outer[:1],court,court[1:]+court[:1])):
        f.face([(*p,h),(*q,h),(*s,h),(*r,h)],'Pale tile floor')
        g, w = wall_frame(f,p,q)
        g.box(.04,.05,h+.075,w-.08,.1,.15,'Knights stone')
        f.face([(*s,z),(*r,z),(*r,h),(*s,h)],'Knights stone')
        g, w = wall_frame(f,s,r)
        g.box(0.,.05,h+.05,w+.2*(k%2),.1,.1,'Pale stone')
        for i in range(5):
            arch(g.child(w*((i+.5)/5-.5),-.004,h-.62),w/5*.74,.3,.12,.025,'Pale stone',panes[4],n=6)
    f.face([(*p,z+.02) for p in court],'Paving')
    palm(Frame('Κορμοί').child(*local(f,.1,.1),z),2.,rng,False)
    for u,v in ((-1.45,.2),(1.45,-.3)):
        skylight(f.child(u,v,h),.5,.4)
    gothic_front(f.child(0.,-1.8),3.9,z,h,rng,door=False,bays=7)
    f.box(0.,-1.96,1.45,.8,.42,1.95,'Knights stone')
    f.box(0.,-1.96,2.46,.92,.54,.08,'Pale stone')
    teeth(f.child(0.,-2.23),.92,2.5,'Knights stone')
    pointed(f.child(0.,-2.17),0.,1.8,.26,.34,panes[5])
    mark(turned(f,outer),h+.1)
    reserve(turned(f,outer),.25)


def dome(f, r, z, mat, n=20, rise=1.):
    levels = [(z+r*rise*sin(a),r*cos(a)) for a in (pi*.5*i/6 for i in range(6))]
    lathe(f,levels+[(z+r*rise*.995,.04*r)],mat,n)


def minaret(f, h, r, rng, balconies=2, mat='Limewash'):
    """A slim minaret with its balconies, pointed cap and crescent."""
    f.box(0.,0.,.25*h*.5,2.6*r,2.6*r,.25*h,mat)
    lathe(f,[(.25*h,1.5*r),(.29*h,r),(.8*h,.86*r)],mat,14)
    for z in ((.56,.76) if balconies == 2 else (.72,)):
        lathe(f,[((z-.035)*h,.95*r),(z*h,1.75*r),((z+.004)*h,1.8*r),((z+.028)*h,1.8*r),((z+.03)*h,1.65*r)],'Marble',14)
        f.lump(0.,-1.75*r,(z+.045)*h,.25*r,.25*r,.25*r,'Lamp glow',n=5,bands=2)
    lathe(f,[(.8*h,.86*r),(.8*h,.78*r),(.865*h,.76*r)],mat,14)
    lathe(f,[(.862*h,1.05*r),(.985*h,.06*r)],'Lead',14)
    f.tube((0.,0.,.98*h),(0.,0.,1.02*h),.014,'Gold',n=4)
    f.lump(0.,0.,1.025*h,.028,.012,.028,'Gold',n=6)


def mosque_of_suleiman(rng):
    """The rose-pink mosque at the top of the bazaar street: a domed cube with a porch, and a slender minaret with two balconies."""
    x, d = -5.95, 15.1
    z = terrain(x,d)+.3
    f = Frame('Τζαμί του Σουλεϊμάν',x,d,z,-8.)
    m, w, h = 'Mosque rose', 2.35, 1.75
    loop = rectangle(w,w)
    f.box(0.,0.,h*.5-.4,w,w,h+.8,m)
    course(f,loop,h-.02,.05,.09)
    course(f,loop,1.0,.03,.05)
    for turn in (0.,-90.,90.):
        g = f.child(0.,0.,0.,turn).child(0.,-w*.5)
        for i in range(4):
            u = (i-1.5)*.52
            moulding(g.child(u,-.004,.36),ogive(.2,.26,.16),.035,'Limewash',pane(rng,True))
            moulding(g.child(u,-.004,1.15),ogive(.17,.18,.13),.03,'Limewash',pane(rng,True))
    lathe(f,[(h,1.12),(h+.3,1.08)],m,16)
    lathe(f,[(h+.28,1.14),(h+.34,1.14)],'Limewash',16)
    for i in range(12):
        a = 30.*i
        g = f.child(1.075*sin(radians(a)),-1.075*cos(radians(a)),h+.06,a)
        arch(g,.12,.1,.06,.018,'Limewash',panes[4],n=5)
    dome(f,1.06,h+.34,'Lead',28,.86)
    f.tube((0.,0.,h+1.22),(0.,0.,h+1.5),.016,'Gold',n=5)
    f.lump(0.,0.,h+1.52,.04,.015,.04,'Gold',n=7)
    for s in (-1,1):
        for e in (-1,1):
            dome(f.child(s*.95,e*.95),.27,h+.02,'Lead',12)
    for i in range(5):                                                          # the porch
        u = (i-2)*.52
        f.box(u,-w*.5-.3,1.12,.5,.56,.12,'Limewash')
        dome(f.child(u,-w*.5-.3),.23,1.17,'Lead',12)
    for i in range(6):
        u = (i-2.5)*.5
        f.tube((u,-w*.5-.54,-.2),(u,-w*.5-.54,1.06),.03,'Marble',n=6)
    minaret(f.child(-1.4,.45),5.2,.17,rng)
    for s,e in ((0.,-1.9),(-1.6,-1.2)):
        f.light('Τζαμί του Σουλεϊμάν',(s,e,1.5),7.,.25,'ffd2a0',(s*.4,0.,1.9))
    mark(turned(f,loop),z+h+.2)
    reserve(turned(f,rectangle(3.7,4.6,.2,-1.)))


def clock_tower(rng):
    """The slender tower with the four clocks and a belfry under a curved cap."""
    x, d = -3.7, 17.6
    z = terrain(x,d)
    f = Frame('Το Ρολόι',x,d,z,-14.)
    square = lambda w: rectangle(w,w)
    battered(f,square(.86),[(-.4,.12),(1.5,.0)],'House stone')
    f.box(0.,0.,2.25,.72,.72,1.6,'House stone')
    course(f,square(.86),1.5,.03,.07)
    course(f,square(.72),3.03,.07,.1)
    for turn in (0.,-90.,90.):
        g = f.child(0.,0.,0.,turn).child(0.,-.36)
        for z_ in (1.7,2.1):
            slit(g,0.,z_,.2,.07)
        g.tube((0.,.02,2.68),(0.,-.02,2.68),.21,'Limewash',n=20)
        g.tube((0.,.0,2.68),(0.,-.028,2.68),.175,'Marble',n=20)
        for a,l in ((1.2,.14),(2.6,.1)):
            g.beam((0.,-.034,2.68),(l*cos(a),-.034,2.68+l*sin(a)),.018,.008,'Black')
    f.box(0.,0.,3.36,.5,.5,.62,'Limewash')
    for turn in (0.,-90.,90.):
        g = f.child(0.,0.,0.,turn).child(0.,-.25)
        arch(g.child(0.,-.004,3.1),.24,.24,.12,.03,'Pale stone',panes[4],n=7)
    course(f,square(.5),3.69,.07,.08)
    lathe(f,[(3.72,.4),(3.8,.38),(3.92,.26),(4.,.21),(4.12,.22),(4.24,.16),(4.4,.05),(4.62,.02)],'Lead',12)
    f.lump(0.,0.,4.64,.04,.04,.04,'Gold',n=6)
    mark(turned(f,square(.86)),z+3.8)
    reserve(turned(f,rectangle(1.2,1.2)))


def little_domes(rng):
    """Small domed churches, baths and mosques between the houses."""
    for x,d,r,mat,h,tall in ((-9.3,17.4,.62,'Rosy stone',1.35,0.),(-12.7,18.3,.7,'House stone',1.5,4.1),(-18.2,14.6,.6,'House stone',1.5,0.),(-20.6,17.8,.66,'Limewash',1.6,3.8),(-16.2,18.9,.55,'House stone',1.4,0.),(-24.4,16.4,.62,'House stone',1.6,0.)):
        z = terrain(x,d)
        f = Frame('Τρούλοι',x,d,z,rng.uniform(-24.,8.))
        w = 2.5*r
        loop = rectangle(w,w)
        f.box(0.,0.,h*.5-.2,w,w,h+.4,mat)
        course(f,loop,h-.02,.045,.07)
        lathe(f,[(h,r*1.02),(h+.26,r)],mat,8 if r < .65 else 14)
        lathe(f,[(h+.24,r*1.1),(h+.3,r*1.1)],'Pale stone',14)
        dome(f,r,h+.3,'Lead' if tall else 'Tile floor',18,.8)
        for turn in (0.,-90.,90.):
            g = f.child(0.,0.,0.,turn).child(0.,-w*.5)
            for u in (-.28*w,.28*w):
                arch(g.child(u,-.004,h-.55),.14,.2,.07,.025,'Pale stone',pane(rng,True),n=6)
        if tall:
            minaret(f.child(.95*r+.35,.2),tall,.12,rng,1)
        mark(turned(f,loop),z+h+.2)
        reserve(turned(f,rectangle(w+.7,w+.5,.15 if tall else 0.,0.)))


def old_town(rng):
    """Flat roofed houses in sand, ochre and white behind the walls."""
    reserve([(-4.35,7.2),(9.6,9.4),(9.8,21.),(-4.35,21.)])                            # the castle hill
    loops = [[(a,inside_wall(a)),(b,inside_wall(b)),(b,21.4),(a,21.4)] for a,b in ((-32.,-26.),(-25.6,-19.4),(-19.,-13.6),(-13.2,-8.9),(-8.5,-4.45))]
    parts = [p for loop in loops for block in lanes(loop,rng,13.,.42) for p in lots(block,rng,3.6)]
    parts = [p for p in parts if len(p) > 2 and area(p) > 1.1 and free(p)]
    tones = walls_of_town+['House stone','House stone','Knights stone','Plaster sand','Plaster snow']
    row_of_houses(parts,lambda x,d: rng.choice((1.35,1.5,1.7,1.95,2.15)) if d > 12.6 or x < -9. else rng.choice((1.1,1.25,1.4)),rng,'Παλιά πόλη',tones,lambda x,d: d < 15.,.86)


# --- The Italian quarter outside the walls ----------------------------------------------------

def new_market(rng):
    """The white market hall on the harbour: arcades all round, corner pavilions and a domed middle."""
    x, d, t = 8.95, 4.15, 15.
    f = Frame('Νέα Αγορά',x,d,0.,t)
    m, w, l, h = 'Market white', 5.2, 2.5, 1.12
    loop = rectangle(w,l)
    f.box(0.,.12,h*.5-.06,w,l-.24,h+.08,m)
    f.face([(-w*.5,-l*.5,h-.18),(w*.5,-l*.5,h-.18),(w*.5,-l*.5,h),(-w*.5,-l*.5,h)],m)
    f.face([(-w*.5+.02,-l*.5+.02,h),(w*.5-.02,-l*.5+.02,h),(w*.5-.02,l*.5-.02,h),(-w*.5+.02,l*.5-.02,h)],'Terrazzo')
    for (a,b) in zip(loop,loop[1:]+loop[:1]):
        g, n = wall_frame(f,a,b)
        g.box(0.,.03,h+.09,n-.02,.06,.18,m)
        g.box(0.,-.02,h-.02,n+.05,.088,.05,'Pale stone')
        if facing(*turned(f,(a,b))) < .05:
            continue
        k = round(n/.42)
        for i in range(k):
            u = n*((i+.5)/k-.5)
            if n > 3. and abs(u) < .62:
                continue
            arch(g.child(u,-.004,0.),.3,.5,.16,.035,'Pale stone',panes[rng.choice((3,4,5,4))],n=8)
            if rng.random() < .35 and n > 3.:
                awning(g,u,.62,.36,rng.choice(('Greek blue','Red','Green','Yellow')),.24)
            tooth(g,u,h+.18,.16,.09,.06,m)
    for s in (-1,1):                                                            # corner pavilions
        c = f.child(s*(w*.5-.42),-l*.5+.36)
        c.box(0.,0.,.8,.94,.86,1.7,m)
        course(c,rectangle(.94,.86),1.62,.05,.08)
        arch(c.child(0.,-.434),.42,.72,.22,.05,'Pale stone',panes[4],n=9)
        for u in (-.24,0.,.24):
            arch(c.child(u,-.434,1.24),.13,.15,.07,.022,'Pale stone',panes[3],n=6)
        lathe(c,[(1.65,.4),(1.74,.4)],m,12)
        dome(c,.36,1.74,'Limewash',14,.85)
    c = f.child(0.,-l*.5+.5)                                                     # the middle: a tall arch below an open drum with a dome
    c.box(0.,0.,.95,1.3,1.16,1.95,m)
    course(c,rectangle(1.3,1.16),1.86,.06,.1)
    arch(c.child(0.,-.584),.62,.95,.34,.07,'Pale stone',panes[5],n=10)
    for s in (-1,1):
        c.box(s*.56,-.6,.93,.13,.05,1.86,'Pale stone')
        dome(c.child(s*.5,-.42),.13,1.92,'Limewash',10,1.1)
    lathe(c,[(1.9,.52),(1.98,.52)],'Pale stone',8)
    lathe(c,[(1.98,.34),(2.46,.34)],'Shade',8)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        c.tube((.45*cos(a),.45*sin(a),1.98),(.45*cos(a),.45*sin(a),2.46),.04,'Limewash',n=6)
        g = c.child(.44*sin(2*pi*i/8),-.44*cos(2*pi*i/8),2.24,45.*i)
        arch(g,.24,.1,.1,.03,'Limewash',None,n=6)
    lathe(c,[(2.44,.52),(2.54,.54),(2.58,.48)],'Limewash',16)
    dome(c,.46,2.58,'Limewash',20,.95)
    c.tube((0.,0.,3.),(0.,0.,3.2),.014,'Gold',n=5)
    f.box(0.,.62,h+.16,1.5,.6,.3,m)
    f.light('Νέα Αγορά',(-1.5,-l*.5-1.,.5),7.,.25,'ffd2a0',(-1.4,-l*.5,.8))
    f.light('Νέα Αγορά',(1.5,-l*.5-1.,.5),7.,.25,'ffd2a0',(1.4,-l*.5,.8))
    mark(turned(f,loop),h+.2)
    reserve(turned(f,rectangle(w+.8,l+1.)))
    p = Frame('Μαντράκι • καφενεία')
    for i in range(9):
        u = -2.5+.62*i+rng.uniform(-.06,.06)
        if abs(u) > .4:
            q = local(f,u,-l*.5-.6-.3*(i%2))
            parasol(p.child(*q,0.,rng.uniform(0.,60.)),.32,('White paint','Straw','White paint','Greek blue')[i%4],.5)


def rose_window(g, r, z):
    g.tube((0.,.02,z),(0.,-.03,z),r*1.25,'Pale stone',n=20)
    g.tube((0.,.0,z),(0.,-.036,z),r,panes[5],n=20)
    for i in range(6):
        a = pi*i/6
        g.beam((-r*cos(a),-.04,z-r*sin(a)),(r*cos(a),-.04,z+r*sin(a)),.014,.008,'Pale stone')
    g.tube((0.,0.,z),(0.,-.046,z),.28*r,'Pale stone',n=10)


def harbour_church(rng):
    """The church on the quay: a gabled nave with a rose window, lower aisles, and a slender square bell tower beside it."""
    x, d, t = 14.9, -4.2, -10.
    f = Frame('Ευαγγελισμός',x,d,0.,t)
    m, w, l, h, k = 'Church stone', 1.5, 4.2, 1.95, .62
    for s in (-1,1):                                                            # aisles with a lean-to roof
        a, b = s*w*.5, s*(w*.5+.72)
        loop = [(min(a,b),-l*.5+.25),(max(a,b),-l*.5+.25),(max(a,b),l*.5),(min(a,b),l*.5)]
        for p,q in zip(loop,loop[1:]+loop[:1]):
            f.face([(*p,-.1),(*q,-.1),(*q,1.12+(.3 if abs(q[0]) < w*.5+.1 else 0.)),(*p,1.12+(.3 if abs(p[0]) < w*.5+.1 else 0.))],m)
        q = [(a,-l*.5+.2,1.44),(b+s*.06,-l*.5+.2,1.11),(b+s*.06,l*.5+.05,1.11),(a,l*.5+.05,1.44)]
        f.face(q if s > 0 else q[::-1],tiles[0])
        g = f.child(s*(w*.5+.36),-l*.5+.25)
        arch(g,.34,.5,.17,.045,'Pale stone','Door',n=8)
    f.box(0.,0.,h*.5-.05,w,l,h+.1,m)
    front_ = f.child(0.,-l*.5)
    for q,s in ((-l*.5,1),(l*.5,-1)):
        v = [(-w*.5,q,h),(w*.5,q,h),(0.,q,h+k)]
        f.face(v if s > 0 else v[::-1],m)
    for s in (-1,1):
        v = [(s*(w*.5+.08),-l*.5-.05,h-.05),(s*(w*.5+.08),l*.5+.05,h-.05),(0.,l*.5+.05,h+k+.01),(0.,-l*.5-.05,h+k+.01)]
        f.face(v if s > 0 else v[::-1],tiles[0])
        front_.beam((s*(w*.5+.09),-.05,h-.06),(0.,-.05,h+k+.02),.07,.1,'Pale stone')
        for i in range(4):
            arch(f.child(s*w*.5+s*.004,-1.4+.9*i,1.52,90.*s),.17,.2,.085,.025,'Pale stone',pane(rng,True),n=6)
    moulding(front_.child(0.,-.02,-.02),ogive(.46,.66,.3),.07,'Marble','Door')
    moulding(front_.child(0.,-.0,-.02),ogive(.62,.68,.38),.05,'Pale stone')
    rose_window(front_,.23,1.62)
    course(f,rectangle(w,l),1.16,.025,.05)
    front_.box(0.,-.02,h+k+.18,.035,.035,.32,'Marble')
    front_.box(0.,-.02,h+k+.22,.18,.035,.035,'Marble')
    # The bell tower stands free at the corner towards the harbour.
    c = f.child(-1.92,-1.35)
    s = .74
    loop = rectangle(s,s)
    battered(c,loop,[(-.1,.05),(.35,.0),(4.05,.0)],m)
    for z in (1.35,2.45,3.12):
        course(c,loop,z,.03,.06)
    for turn in (0.,-90.,90.):
        g = c.child(0.,0.,0.,turn).child(0.,-s*.5)
        for z in (.6,1.6,2.05):
            slit(g,0.,z,.22,.06)
        for z in (2.6,3.3):                                                     # double openings of the belfry
            for u in (-.15,.15):
                arch(g.child(u,-.004,z),.2,.3,.1,.028,'Pale stone',panes[4],n=7)
        for u in (-s*.5+.05,s*.5-.05):
            g.box(u,-.012,2.,.1,.03,3.9,'Pale stone')
    course(c,loop,4.03,.08,.1)
    c.box(0.,0.,4.14,s+.1,s+.1,.14,m)
    q = s*.5+.02
    c.shape([(-q,-q,4.21),(q,-q,4.21),(q,q,4.21),(-q,q,4.21),(0.,0.,4.98)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],tiles[0])
    c.tube((0.,0.,4.95),(0.,0.,5.22),.013,'Gold',n=4)
    c.box(0.,0.,5.12,.12,.014,.014,'Gold')
    f.light('Ευαγγελισμός',(-2.2,-3.1,.4),16.,.25,'ffcf98',(-1.9,-1.6,2.6))
    f.light('Ευαγγελισμός',(.4,-3.4,.4),9.,.25,'ffcf98',(0.,-2.1,1.3))
    mark(turned(f,rectangle(3.1,l)),1.7)
    mark(turned(c,loop),4.3)
    reserve(turned(f,rectangle(5.,l+1.,-.4,0.)))


def governors_palace(rng):
    """The government palace on the waterfront: pointed Venetian arches below, twin windows above, all banded in white and pink."""
    x, d, t = 18.7, -9.5, -7.
    f = Frame('Κυβερνείο',x,d,0.,t)
    m, w, l, h = 'Rosy stone', 6.6, 2.4, 2.1
    loop = rectangle(w,l)
    f.box(0.,.1,h*.5-.05,w,l-.2,h+.1,m)
    f.face([(-w*.5,-l*.5,1.02),(w*.5,-l*.5,1.02),(w*.5,-l*.5,h),(-w*.5,-l*.5,h)],m)
    f.face([(-w*.5,-l*.5+.1,1.02),(-w*.5,-l*.5,1.02),(-w*.5,-l*.5,h),(-w*.5,-l*.5+.1,h)],m)
    f.face([(w*.5,-l*.5,1.02),(w*.5,-l*.5+.1,1.02),(w*.5,-l*.5+.1,h),(w*.5,-l*.5,h)],m)
    g = f.child(0.,-l*.5)
    n = 11
    for i in range(n):                                                           # the arcade
        u = w*((i+.5)/n-.5)
        moulding(g.child(u,-.004,0.),ogive(.42,.5,.3,6),.05,'Limewash',panes[(3,4,5,4,3,5)[i%6]])
        if i:
            v = w*(i/n-.5)
            g.tube((v,-.03,0.),(v,-.03,.5),.04,'Marble',n=7)
            g.box(v,-.03,.52,.12,.12,.06,'Marble')
        for s in (-1,1):                                                          # twin windows
            moulding(g.child(u+s*.095,-.004,1.24),ogive(.13,.28,.13,4),.022,'Limewash',pane(rng,rng.random() < .6))
        g.box(u,-.02,1.2,.5,.07,.04,'Limewash')
    for z,k in ((1.06,.05),(h-.02,.06)):
        course(f,loop,z,k,.09,'Limewash')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        q, e = wall_frame(f,a,b)
        teeth(q,e,h+.03,m,.1,merlon=.16,gap=.12,low=.08,high=.17,thick=.09)
    f.face([(-w*.5,-l*.5,h+.03),(w*.5,-l*.5,h+.03),(w*.5,l*.5,h+.03),(-w*.5,l*.5,h+.03)],'Terrazzo')
    c = f.child(-1.25,-l*.5+.42)                                                   # the taller pavilion with a balcony
    c.box(0.,0.,1.38,1.5,1.,2.86,m)
    k = rectangle(1.5,1.)
    course(c,k,2.76,.06,.1,'Limewash')
    for a,b in zip(k,k[1:]+k[:1]):
        q, e = wall_frame(c,a,b)
        teeth(q,e,2.81,m,.1,merlon=.16,gap=.12,low=.08,high=.17,thick=.09)
    q = c.child(0.,-.5)
    moulding(q.child(0.,-.004,0.),ogive(.66,.55,.42,7),.07,'Limewash',panes[5])
    for u in (-.36,-.12,.12,.36):
        moulding(q.child(u,-.004,1.3),ogive(.2,.4,.2,5),.03,'Limewash',panes[4])
    balcony(q,0.,1.22,1.1,rng,False,.2,True)
    for u in (-.4,0.,.4):
        moulding(q.child(u,-.004,2.2),ogive(.15,.2,.14,4),.025,'Limewash',pane(rng,True))
    p = f.child(-1.25,-l*.5+.5,3.05)
    p.tube((0.,0.,-.3),(0.,0.,1.),.016,'White paint',n=5)
    flag('Γαλανόλευκη • Κυβερνείο',*local(p,.01,0.),3.05+.62,.56,166.)
    for u in (-2.6,.6,2.6):
        f.light('Κυβερνείο',(u,-l*.5-1.1,.4),9.,.25,'ffd2a4',(u,-l*.5,1.1))
    mark(turned(f,loop),h+.2)
    reserve(turned(f,rectangle(w+.8,l+1.2)))


def civic(name, x, d, t, w, l, h, mat, rng, *, tower=0., tiled=False, arcade=True):
    """A public building of the twenties: arcade, tall windows, string courses and a balustrade or a tiled roof."""
    f = Frame(name,x,d,0.,t)
    loop = rectangle(w,l)
    prism(f,loop,-.1,h,mat,'Terrazzo')
    course(f,loop,.86,.03,.06)
    course(f,loop,h-.03,.06,.1)
    if tiled:
        tiled_roof(f,loop,h+.02,.36,(),tiles[0],.12)
    else:
        for a,b in zip(loop,loop[1:]+loop[:1]):
            g, n = wall_frame(f,a,b)
            g.box(.03,.04,h+.09,n-.08,.07,.18,mat)
    for a,b in zip(loop,loop[1:]+loop[:1]):
        if facing(*turned(f,(a,b))) < .08:
            continue
        g, n = wall_frame(f,a,b)
        k = max(2,round(n/.5))
        for i in range(k):
            u = n*((i+.5)/k-.5)
            if arcade:
                arch(g.child(u,-.004,0.),.3,.46,.15,.035,'Pale stone',panes[rng.choice((2,3,4,5))],n=7)
            else:
                crossed(g,u,.28,.2,.34,pane(rng))
            for z in np.arange(1.02,h-.45,.56).tolist():
                crossed(g,u,z,.18,.34,pane(rng))
    if tower:
        c = f.child(-w*.5+.5,-l*.5+.5)
        c.box(0.,0.,tower*.5,.8,.8,tower,mat)
        course(c,rectangle(.8,.8),tower-.02,.06,.1)
        for turn in (0.,-90.):
            arch(c.child(0.,0.,0.,turn).child(0.,-.404,tower-.62),.3,.26,.15,.035,'Pale stone',panes[4],n=7)
        q = .46
        c.shape([(-q,-q,tower),(q,-q,tower),(q,q,tower),(-q,q,tower),(0.,0.,tower+.42)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],tiles[0])
    mark(turned(f,loop),h+.1)
    reserve(turned(f,rectangle(w+.5,l+.6)))
    return f


def italian_quarter(rng):
    new_market(rng)
    harbour_church(rng)
    governors_palace(rng)
    civic('Ταχυδρομείο',13.6,1.7,4.,2.7,1.9,1.9,'Church stone',rng)
    civic('Δημαρχείο',18.2,-3.6,-6.,3.6,2.,2.1,'Plaster cream',rng,tower=3.1)
    civic('Θέατρο',22.6,-5.2,-10.,2.9,2.4,2.3,'Limewash',rng,arcade=False)
    # A small old mosque with its minaret under the trees behind the palace of the governors.
    x, d = 17.7, -6.3
    f = Frame('Μουράτ Ρέις',x,d,0.,-12.)
    f.box(0.,0.,.5,1.3,1.2,1.1,'Limewash')
    course(f,rectangle(1.3,1.2),1.04,.04,.06)
    lathe(f,[(1.05,.55),(1.2,.54)],'Limewash',12)
    dome(f,.52,1.2,'Lead',18,.8)
    for u in (-.32,.32):
        arch(f.child(u,-.604,.3),.17,.26,.085,.025,'Pale stone',pane(rng,True),n=6)
    minaret(f.child(-.95,.1),3.9,.115,rng,1)
    mark(turned(f,rectangle(1.3,1.2)),1.4)
    reserve(turned(f,rectangle(2.4,1.8,-.3,0.)))


def new_town(rng):
    """White and pastel houses with balconies between the Italian quarter and the hill."""
    low = [(9.6,8.9),(12.4,5.2),(16.2,3.6),(17.2,.6),(20.6,.3),(30.,.1)]
    loops = [[(a,interpolate(low,a)),(b,interpolate(low,b)),(b,21.4),(a,21.4)] for a,b in ((9.9,13.1),(13.6,17.),(17.5,20.9),(21.4,25.),(25.4,30.))]
    parts = [p for loop in loops for block in lanes(loop,rng,14.,.62) for p in lots(block,rng,4.4)]
    parts = [p for p in parts if len(p) > 2 and area(p) > 1.4 and free(p)]
    tones = ['Plaster snow','Plaster cream','Plaster snow','Plaster shell','Plaster straw','Limewash','Plaster honey','Plaster sand','Plaster ochre','Plaster cream']
    row_of_houses(parts,lambda x,d: rng.choice((1.45,1.7,2.,2.25,2.5)),rng,'Νεοχώρι',tones,lambda x,d: d < 9.,.82)
# --- Life on the quays -----------------------------------------------------------------------

yacht_lines = ((-.5,.78,.13),(-.36,.93,.122),(-.14,1.,.117),(.08,.97,.12),(.25,.78,.131),(.39,.46,.146),(.51,.02,.165))


def moored_yacht(f, l, rng):
    """A yacht on her mooring: furled sails under a cover, spray hood, stays."""
    stripe = rng.choice(('Navy','Greek blue','Navy','Red','Dark green','White paint'))
    hull(f,'Μαντράκι • σκαριά',l,.3*l,yacht_lines,((.12,'Antifouling'),(.22,stripe),(.86,'White paint'),(1.,stripe)),'Deck' if rng.random() < .5 else 'Limewash',rake=.12)
    cabin(f,[(-.12*l,.08*l),(.18*l,.062*l),(.28*l,.022*l)],.114*l,[(-.115*l,.068*l),(.14*l,.05*l),(.2*l,.02*l)],.165*l,'White paint')
    for s in (-1,1):
        q = [(-.09*l,s*.079*l,.13*l),(.13*l,s*.066*l,.13*l),(.12*l,s*.06*l,.149*l),(-.085*l,s*.073*l,.149*l)]
        f.face(q if s < 0 else q[::-1],panes[1])
    cloth_ = rng.choice(('Greek blue','Navy','Greek blue','Straw','Dark green'))
    f.shape([(-.24*l,-.1*l,.12*l),(-.24*l,.1*l,.12*l),(-.1*l,.085*l,.17*l),(-.1*l,-.085*l,.17*l),(-.25*l,-.08*l,.23*l),(-.25*l,.08*l,.23*l),(-.13*l,.07*l,.225*l),(-.13*l,-.07*l,.225*l)],
            [(4,7,6,5),(0,3,7,4),(2,1,5,6),(3,2,6,7)],cloth_)
    mx, h = .08*l, rng.uniform(1.22,1.4)*l
    f.tube((mx,0.,.12*l),(mx-.01*l,0.,h),.012*l,'Steel',.008*l,n=6)
    f.tube((mx,0.,.25*l),(-.36*l,0.,.262*l),.008*l,'Steel',n=4)
    f.tube((mx-.02*l,0.,.285*l),(-.34*l,0.,.285*l),.024*l,cloth_,.017*l,n=7)
    f.tube((mx-.006*l,-.08*l,.62*h),(mx-.006*l,.08*l,.62*h),.004*l,'Steel',n=3)
    f.tube((.49*l,0.,.18*l),(mx+.02*l,0.,.9*h),.0065*l,'White paint',.0035*l,n=4)
    for s in (-1,1):
        f.line([(mx-.02*l,s*.14*l,.125*l),(mx-.006*l,s*.08*l,.62*h),(mx-.01*l,0.,.96*h)],.0028*l,'Zinc',n=3)
        f.tube((-.49*l,s*.1*l,.13*l),(-.62*l,s*.14*l,.2*l),.005*l,'Rope',n=3)
    f.tube((-.48*l,0.,.13*l),(mx-.01*l,0.,h),.0026*l,'Zinc',n=3)
    f.lump(mx-.01*l,0.,h,.011*l,.011*l,.011*l,'Bulb',n=5,bands=2)


def moored(rng):
    """Yachts stern to the mole and the pier, caiques along the quay below the walls."""
    f = Frame('Μαντράκι • σκάφη')
    inner, arm, side = [b for _,b in sides_of_mole], [a for a,_ in pier], harbourside[4:]
    count = 0
    for line,s,first,last,step in ((inner,-1.,1.6,14.6,1.12),(arm,1.,1.1,5.9,1.15),(side,1.,1.1,12.6,1.2)):
        pts = walk(line,.1)
        for k in np.arange(first,last,step).tolist():
            p = pts[min(len(pts)-1,int((k+rng.uniform(-.06,.06))/.1))]
            if rng.random() < .1:
                continue
            l = rng.uniform(2.1,2.9)
            x, d = beside(p,s*(.5*l+.3))
            g = f.child(x,d,sea+.01,degrees(p[2])-90.*s+rng.uniform(-3.,3.))
            count += 1
            if count%5 == 3:
                caique(g,'Μαντράκι',.86*l,rng,rng.choice(('White paint','Sky blue','Greek blue','White paint')),rng.choice(('Greek blue','Red','Green')) if count%2 else 'White paint',crew=0,nets=count%2 == 0)
            else:
                moored_yacht(g,l,rng)
    for x,d,t,l,paint,trim in ((-3.9,.05,14.,2.3,'White paint','Greek blue'),(-1.35,.72,14.,2.1,'Greek blue','White paint'),(1.1,1.3,12.,2.4,'White paint','Red')):
        caique(f.child(x,d,sea+.01,t),'Μαντράκι',l,rng,paint,trim,crew=0,lamps=2 if l > 2.35 else 0)


def liner(rng):
    """A white cruise ship at the quay of the commercial harbour. She carries no name and no company mark."""
    f = Frame('Κρουαζιερόπλοιο',-20.3,4.75,sea,-13.6)
    l, b = 10.4, 1.7
    skin = hull(f,'Κρουαζιερόπλοιο • σκαρί',l,b,((-.5,.72,.1),(-.46,.88,.1),(-.34,1.,.1),(.18,1.,.1),(.3,.84,.104),(.4,.52,.11),(.47,.2,.118),(.505,.02,.124)),((.12,'Greek blue'),(.5,'White paint'),(.54,'Greek blue'),(1.,'White paint')),'Deck',rake=.08)
    for q,n in ((.68,40),(.86,40)):
        for i in range(n):
            x, d, z = skin(-.45+.78*i/n,q,-1,.004)
            f.box(x,d,z,.05,.012,.045,panes[(3,5,2,4,1,0,5)[(i*5+int(10*q))%7]])
    z = .1*l
    for k,(a,c,w,h) in enumerate(((-.47,.31,.78,.26),(-.45,.28,.74,.24),(-.43,.25,.72,.24),(-.4,.21,.7,.24),(-.3,.15,.62,.2))):
        line = [(a*l,w),((c-.06)*l,w),(c*l,.55*w)]
        cabin(f,line,z,line,z+.32*h,'White paint')
        cabin(f,[(u,v-.012) for u,v in line],z+.32*h,[(u,v-.012) for u,v in line],z+.78*h,panes[(1,0,1,2,0)[k]])
        n = round((c-a)*l/.17)
        for i in range(n+1):
            u = a*l+(c-.06-a)*l*i/n
            f.box(u,-w+.002,z+.55*h,.045,.02,.46*h,'White paint')
        cabin(f,[(u,v+.03) for u,v in line],z+.78*h,[(u,v+.03) for u,v in line],z+h,'White paint','Deck')
        f.tube((a*l,-w-.03,z+h+.05),((c-.06)*l,-w-.03,z+h+.05),.006,'White paint',n=3)
        if k == 0:
            for i in range(9):                                                    # boats in their davits
                g = f.child((-.36+.068*i)*l,-w-.1,z+.8*h)
                g.lump(0.,0.,0.,.26,.085,.085,'Orange',n=9,bands=4)
                g.box(0.,0.,.06,.46,.13,.05,'White paint')
        z += h
    f.lump(-.05*l,0.,z+.1,.16,.16,.17,'White paint',n=12,bands=6)
    f.shape([(u*l,s*v,h) for h,e in ((z-.02,0.),(z+.5,.018)) for u,v,s in ((-.33-e,.16,-1),(-.22-.5*e,.2,-1),(-.17-e,.08,-1),(-.17-e,.08,1),(-.22-.5*e,.2,1),(-.33-e,.16,1))],
            [(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[tuple(range(6,12))],'Greek blue')
    f.shape([(u*l,s*v,h) for h,e in ((z+.26,.008),(z+.34,.011)) for u,v,s in ((-.333-e,.168,-1),(-.22-.5*e,.208,-1),(-.167-e,.088,-1),(-.167-e,.088,1),(-.22-.5*e,.208,1),(-.333-e,.168,1))],
            [(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],'White paint')
    f.tube((.08*l,0.,z),(.075*l,0.,z+.75),.03,'White paint',.015,n=6)
    for h,w in ((.35,.4),(.55,.26)):
        f.box(.077*l,0.,z+h,.03,w,.02,'White paint')
    for u in (-.4,-.2,0.,.18):
        f.light('Κρουαζιερόπλοιο',(u*l,-2.3,1.3),18.,.3,'ffe6c4',(u*l,-.6,1.))


road = [(-3.7,2.45),(-1.2,3.),(1.8,3.7),(4.4,3.9),(6.4,2.05),(8.8,1.35),(11.2,-.05),(13.8,-.6),(17.,-.85),(21.,-1.3),(27.,-1.6)]
sea_road = [(14.75,-10.8),(16.2,-11.95),(18.4,-12.75),(21.,-13.4),(24.5,-14.),(30.,-14.2)]
port_road = [(-9.3,4.1),(-12.,5.45),(-15.4,6.55),(-20.,7.85),(-26.,9.75),(-34.,12.1)]


def streets(rng):
    """The roads round the harbours with cars, a bus, lamps, palms and people."""
    f, c = Frame('Παραλιακοί δρόμοι'), Frame('Αυτοκίνητα')
    lamps, trunks, spots = Frame('Μαντράκι • φανάρια'), Frame('Κορμοί'), []
    n = 0
    for line,w,lift in ((road,.92,.016),(sea_road,.92,.016),(port_road,1.,.016)):
        pts = curve(line,.3)
        ribbon(f,pts,-w*.5,w*.5,lift,'Asphalt',2)
        for s in (-1,1):
            ribbon(f,pts,s*w*.5-.035,s*w*.5+.035,lift+.02,'Pale stone',2)
        for i in range(4,len(pts)-2,4):
            ribbon(f,pts[i:i+2],-.018,.018,lift+.006,'White paint')
        for i in range(5,len(pts)-1,6 if line is road else 5):
            if rng.random() < .28:
                continue
            p = pts[i]
            s = 1 if n%2 else -1
            x, d = beside(p,s*w*.24)
            l = rng.uniform(.5,.58)
            n += 1
            if n in (4,15):                                                          # a town bus
                g = c.child(x,d,terrain(x,d)+.02,degrees(p[2])+(0. if s > 0 else 180.))
                g.box(0.,0.,.27,1.25,.31,.4,'White paint')
                g.box(0.,0.,.32,1.2,.318,.15,'Glass')
                g.box(0.,0.,.14,1.255,.316,.06,'Greek blue')
                for u in (-.4,.38):
                    for e in (-1,1):
                        g.tube((u,e*.12,.085),(u,e*.165,.085),.085,'Rubber',n=8)
                continue
            car(c.child(x,d,terrain(x,d)+.02,degrees(p[2])+(0. if s > 0 else 180.)),l,car_paints[(7*n)%len(car_paints)],n%6 == 0)
    # Lamps and people along the edge of the water. Land lies on the left of these lines.
    k = 0
    for line,step in ((harbourside,.95),(port[1:],1.3)):
        for i,p in enumerate(walk(line,step)):
            if abs(lens.see(p[0],p[1],0.)[0]) > 24.:
                continue
            x, d = beside(p,-.22)
            lathe(lamps.child(x,d),[(0.,.055),(.09,.04),(.12,.065),(.15,.06)],'Iron',8)
            if i%3 == 1:
                x, d = beside(p,-.48)
                k += 1
                street_lamp(lamps.child(x,d,0.,degrees(p[2])),1.05,2,lit=k%2 == 1,watt=5.5)
            elif rng.random() < .75:
                x, d = beside(p,rng.uniform(-.95,-.5))
                if free([(x-.2,d-.2),(x+.2,d-.2),(x+.2,d+.2),(x-.2,d+.2)]):
                    spots.append((x,d,0.,rng.choice((1,2,2,3))))
    for x,d,m in ((-3.1,3.55,2),(-.2,4.4,3),(1.95,4.75,2),(3.1,5.4,3),(4.9,5.6,2),(6.3,3.35,2),(7.2,2.1,1),(9.7,2.35,2),(12.2,-1.9,2),(12.6,-6.7,3),(13.4,-7.7,2),(-8.6,4.3,3),(-7.3,3.8,2),(-10.6,5.,2),(-13.3,6.2,2),(-16.9,7.6,2),
                  (17.4,-11.4,2),(19.4,-11.7,3),(21.6,-12.1,2),(15.4,-11.1,2),(16.2,-13.2,2),(20.4,-14.4,2)):
        spots.append((x,d,0.,m))
    people('Μαντράκι • κόσμος',spots,rng,.32)
    # Palms. The deer and the mills keep a calm background.
    for x,d,h in ((-3.05,2.05,1.45),(-1.55,3.95,1.6),(.15,4.05,1.5),(1.1,4.5,1.7),(6.65,8.55,1.6),(7.35,8.95,1.75),(12.35,.35,1.6),(11.55,1.65,1.7),(12.05,-2.9,1.5),(13.95,-8.6,1.6),(14.95,-9.5,1.5),
                  (-10.35,5.2,1.55),(-11.35,6.05,1.7),(-14.5,7.35,1.6),(-17.4,8.35,1.7),(-6.3,3.55,1.5),(-20.4,9.2,1.6),(-23.1,9.95,1.7)):
        palm(trunks.child(x,d,terrain(x,d)),h,rng,d < 5.)
    for i,p in enumerate(walk(sea_road,1.35)):
        x, d = beside(p,.82)
        if i%2:
            palm(trunks.child(x,d,0.),rng.uniform(1.35,1.65),rng)
        elif i%4 == 0:
            street_lamp(lamps.child(x,d,0.,degrees(p[2])),1.1,2,lit=i%8 == 0,watt=5.5)
    # Flower beds, benches and the clipped hedge below the harbour wall.
    b = Frame('Κήποι')
    for x,d in ((-2.3,3.8),(-.75,4.2),(1.2,4.65),(3.95,5.95),(12.9,-1.4),(15.6,-10.6),(17.2,-11.25),(20.2,-11.6)):
        for i in range(3):
            bush(b.child(x+.26*(i-1),d+.05*(i%2),0.),rng.uniform(.15,.2),rng,rng.choice((0,1,2,3,None)))
    for x,d,t in ((-1.1,1.95,14.),(2.9,2.75,2.),(4.4,2.75,2.),(10.2,-1.5,-62.),(12.3,-7.9,-66.)):
        bench(b.child(x,d,0.,t))


def end_of_the_naillac_mole(rng):
    """The stump of the tower of Naillac, a harbour light, nets and a few anglers."""
    f = Frame('Μώλος του Naillac')
    x, d = -15.85, -2.4
    c = f.child(x,d)
    lathe(c,[(-.05,1.02),(.5,.9),(.62,.9)],'Fort stone',20)
    for a,w,h in ((0.,.5,.3),(70.,.4,.5),(150.,.6,.24),(230.,.45,.42)):
        c.box(.66*cos(radians(a)),.66*sin(radians(a)),.62+.5*h,w*(.4+.6*abs(sin(radians(a)))),w*(.4+.6*abs(cos(radians(a)))),h,'Fort stone')
    g = f.child(-14.9,-2.6)
    lathe(g,[(0.,.16),(.2,.15),(1.1,.09),(1.14,.15),(1.18,.15)],'White paint',10)
    lathe(g,[(1.18,.07),(1.32,.07),(1.38,.01)],'Green light',8)
    people('Μώλος του Naillac • ψαράδες',[(-14.2,-2.2,0.,1),(-13.2,-1.1,0.,2),(-11.9,-.2,0.,1),(-12.4,-.6,0.,2),(-10.2,.9,0.,2),(-16.6,-2.9,0.,1)],rng,.31)
    for px,pd,t in ((-12.9,-.4,25.),(-11.2,.5,25.)):
        car(f.child(px,pd,.0,t),.52,rng.choice(car_paints))
    b = Frame('Μαντράκι • σκάφη')
    for px,pd,t,l in ((-13.4,1.1,205.,2.3),(-11.,2.6,205.,2.1)):
        caique(b.child(px,pd,sea+.01,t),'Μαντράκι',l,rng,'White paint','Greek blue',crew=0)


def pier_life(rng):
    """Anglers, lamps, a bench and a heap of nets on the pier across the harbour mouth."""
    f = Frame('Προβλήτα')
    inner, outer = [a for a,_ in pier], [b for _,b in pier]
    spots = [(9.55,-18.6,0.,1),(10.6,-17.5,0.,2),(12.05,-15.7,0.,1),(13.2,-14.6,0.,2),(14.6,-13.3,0.,3),(8.35,-19.35,0.,2),(11.35,-15.75,0.,1)]
    people('Προβλήτα • κόσμος',spots,rng,.32)
    for i,p in enumerate(walk(inner,1.5)):
        x, d = beside(p,-.24)                                                      # the pier lies on the left of its inner edge
        lathe(f.child(x,d),[(0.,.055),(.09,.04),(.12,.065),(.15,.06)],'Iron',8)
        if i in (1,3,5):
            x, d = beside(p,-.62)
            street_lamp(f.child(x,d,0.,degrees(p[2])),1.05,1,lit=i != 3,watt=5.)
    for x,d,t in ((12.35,-15.35,45.),(10.05,-17.6,45.)):
        bench(f.child(x,d,0.,t),.6)
    for x,d,r,tone in ((9.1,-18.35,.24,'Net'),(9.4,-18.05,.17,'Orange'),(13.7,-13.4,.22,'Net')):
        f.lump(x,d,.06,r,.8*r,.11,tone,rng,n=9,bands=4)
    for x,d in ((13.95,-13.05),(13.75,-12.85),(9.05,-18.75)):
        f.box(x,d,.07,.2,.15,.12,rng.choice(('Sky blue','White paint','Orange')))


def elli_beach(rng):
    """Sand, umbrellas and the old diving tower off the beach."""
    s = Frame('Fine shingle')
    xs = [15.4,16.2]+np.arange(17.,37.,1.2).tolist()
    def rows(x):
        e = front_of(max(16.,x))
        return ((e+2.32,-.004),(e+1.25,-.2),(e+.25,-.55),(e-1.,-1.02))
    for a,b in zip(xs,xs[1:]):
        for (p,h),(q,k),(r,i),(t,j) in zip(rows(a),rows(a)[1:],rows(b),rows(b)[1:]):
            s.face([(a,q,k),(b,t,j),(b,r,i),(a,p,h)],'Sand')
    f = Frame('Παραλία Έλλη')
    tones = ('Greek blue','White paint','Straw','Yellow','Red','Turquoise')
    for i in range(22):
        x = 17.1+.52*(i%13)+(.26 if i > 12 else 0.)
        r = 1.72 if i < 13 else .98
        d = front_of(x)+r
        z = -.2+(-.35)*(1.25-r)/1. if r < 1.25 else -.2+.196*(r-1.25)/1.07
        g = f.child(x,d,z,rng.uniform(-20.,20.))
        parasol(g,.25,tones[(i//4+i%2*0)%6],.42,False)
        for e in (-1,1):
            if rng.random() < .8:
                g.box(e*.16,-.02,.06,.11,.34,.03,'White paint')
                if rng.random() < .5:
                    g.lump(e*.16,.0,.1,.045,.13,.035,rng.choice(('Skin','Skin','Dark skin')),n=6)
                    g.lump(e*.16,.16,.1,.035,.038,.036,'Hair',n=6)
    # The diving tower: a slim white frame with three platforms, standing in the water.
    g = f.child(19.9,-20.9,sea,-24.)
    for u in (-.22,.22):
        for v in (-.2,.2):
            g.tube((u,v,-.3),(u*.86,v*.9,2.),.03,'White paint',n=6)
    for z,e in ((.45,.36),(1.1,.5),(1.95,.62)):
        g.box(0.,-.08,z,.56,.5+e*.4,.05,'White paint')
        for u in (-.26,.26):
            g.tube((u,-.2,z+.2),(u,.2,z+.2),.01,'White paint',n=3)
            g.tube((u,.2,z),(u,.2,z+.2),.01,'White paint',n=3)
    for i in range(9):
        g.box(0.,.26,.1+.21*i,.2,.03,.02,'White paint')
    person(g.child(.05,-.1,1.98,200.),rng,.31)
    person(g.child(-.1,.0,.48,160.),rng,.31)


def gardens(rng):
    """Trees between the harbour wall and the Palace, in the moat on the right and round the public buildings."""
    f = Frame('Κορμοί')
    for x,d,h in ((-5.35,9.7,1.5),(-4.55,10.6,1.35),(-3.75,9.4,1.3),(-1.9,8.45,1.0),(8.5,14.9,1.5),(9.4,15.9,1.6)):
        pine(f.child(x,d,terrain(x,d)),h,rng,'Pinus pinea • κάστρο',6)
    for x,d,h in ((-2.9,9.9,1.55),(-2.45,9.35,1.35),(-3.4,11.2,1.75),(2.3,8.35,1.25),(2.75,8.65,1.45),(5.15,10.15,1.5),(5.6,10.5,1.3),(7.45,13.2,1.5),(7.85,13.6,1.7),(-.25,7.65,1.05),(-4.9,12.4,1.7),(-4.55,14.3,1.6)):
        cypress(f.child(x,d,max(terrain(x,d),1.3 if d > 8.6 or x > 0 else terrain(x,d))),h,rng)
    for x,d,h,family in ((9.2,8.1,1.2,'Leaf'),(10.1,8.6,1.3,'Olive'),(9.9,7.2,1.1,'Leaf'),(11.4,6.6,1.15,'Leaf'),(9.6,10.4,1.3,'Pine'),(10.7,3.2,1.05,'Leaf'),(16.6,-6.6,1.35,'Leaf'),(17.9,-6.9,1.45,'Pine'),(20.6,-7.1,1.35,'Leaf'),(21.6,-7.4,1.3,'Olive'),
                         (16.1,.2,1.2,'Leaf'),(19.9,-.3,1.15,'Leaf'),(12.6,-9.,.0,'Leaf'),(20.9,-2.2,1.2,'Olive'),(14.9,-8.1,1.2,'Leaf'),(22.4,-8.9,1.3,'Pine'),(3.9,9.35,.95,'Olive'),(1.35,7.75,.85,'Olive'),(6.45,11.05,.95,'Olive')):
        if h:
            tree(f.child(x,d,terrain(x,d) if d < 8.8 or x > 8. else 1.3),'Avenue foliage • Μαντράκι',family,h,.46*h,rng,6)
    for x,d,h in ((10.15,9.4,1.6),(11.1,8.4,1.5),(17.2,-7.9,1.7),(19.2,-7.3,1.6)):
        cypress(f.child(x,d,terrain(x,d)),h,rng)
    climber('Κήποι',((-3.2,8.0,.45,.8,.9,1),(1.9,7.65,.5,.9,.8,0),(5.6,10.35,.5,1.,.8,1),(10.75,3.7,0.,.5,.8,1),(15.1,-10.35,0.,.6,.9,0)),rng)


def courtyards(rng):
    """Palms, cypresses and trees in the courts between the houses."""
    f = Frame('Κορμοί')
    n = 0
    for _ in range(900):
        x, d = rng.uniform(-26.,26.), rng.uniform(6.,21.)
        if n > 46 or not in_frame(x,d,1.,1.) or -4.6 < x < 9.4 or (x < 0. and d < inside_wall(x)+.4) or (x > 0. and d < 1.5) or height_at(x,d) > -5.:
            continue
        if any(height_at(x+u,d+v) > -5. for u,v in ((-.3,0.),(.3,0.),(0.,-.3),(0.,.3))) and rng.random() < .55:
            continue
        z, k = terrain(x,d), rng.random()
        if not visible(x,d,z+1.7,.0):
            continue
        n += 1
        g = f.child(x,d,z)
        if k < .3:
            palm(g,rng.uniform(1.9,2.5),rng,False)
        elif k < .62:
            cypress(g,rng.uniform(1.9,2.6),rng)
        else:
            tree(g,'Courtyard trees • αυλές',rng.choice(('Leaf','Olive','Pine','Leaf')),rng.uniform(1.6,2.1),rng.uniform(.5,.75),rng,5)
# --- The distance ----------------------------------------------------------------------------

def left_shore(d):
    """Where the town ends at the open sea, far on the left."""
    return interpolate([(15.,-60.),(24.,-28.),(34.,-24.),(45.,-22.3),(60.,-20.6),(84.,-19.),(120.,-18.)],d)


def three_columns(b, h, tone='eedbb2'):
    """What stands of the temple of Apollo: three columns under a piece of the architrave, on a stepped base."""
    for i,z in enumerate((.05,.14,.23)):
        b.block(0.,0.,z*h,(1.75-.12*i)*h,(.72-.1*i)*h,.09*h,tone)
    for i in (-1,0,1):
        x = i*.52*h
        b.vertical(x,0.,.27*h,1.02*h,.095*h,tone,.078*h,n=12)
        b.vertical(x,0.,1.02*h,1.07*h,.1*h,tone,.135*h,n=12)
        b.block(x,0.,1.095*h,.3*h,.3*h,.05*h,tone)
    b.block(-.02*h,0.,1.2*h,1.34*h,.24*h,.16*h,tone)
    b.block(-.18*h,0.,1.32*h,.86*h,.28*h,.08*h,tone)
    for x,y,w in ((1.15,-.3,.24),(-1.2,-.36,.2),(1.45,.2,.18),(-1.5,.1,.22)):
        b.block(x*h,y*h,.08*h,w*h,.2*h,.16*h,tone)
    return b


def monastery(b):
    """The monastery on the flat top: a church with a stout tower, cells and an avenue of cypresses."""
    b.block(0.,0.,.22,1.5,.7,.44,'efe0be')
    b.shape = None
    for s in (-1,1):
        b.face([(-.8,s*.42,.42),(.8,s*.42,.42),(.8,0.,.66),(-.8,0.,.66)][::-s],'b8674a')
    b.block(.95,-.05,.5,.46,.46,1.,'e8d2a4')
    b.block(.95,-.05,1.03,.54,.54,.07,'f4e8cc')
    b.block(-1.35,.1,.17,1.1,.6,.34,'f2e6c8')
    b.block(-1.35,.1,.37,1.16,.66,.06,'b8674a')
    return b


def white_village(name, slopes, u0, t0, count, spread, rng, haze):
    """A handful of white cubes on a hillside, some windows lit."""
    b = city_parts()
    for i in range(count):
        u, t = u0+rng.gauss(0.,spread), min(.95,max(.1,t0+rng.gauss(0.,.07)))
        x, d, z = slopes.slope(u,t)
        w, h = rng.uniform(.34,.6), rng.uniform(.26,.44)
        b.block(x,d-.05,z+.3*h,w,.7*w,1.4*h,rng.choice(('f8f1e2','f4e6cc','fbf6ec','eed9b4')))
        if rng.random() < .4:
            b.block(x,d-.05,z+1.04*h,1.06*w,.76*w,.12*h,'c07a58')
        for k in range(2):
            if rng.random() < .45:
                a = (k-.5)*.4*w
                b.face([(x+a-.05,d-.05-.36*w,z+.35*h),(x+a+.05,d-.05-.36*w,z+.35*h),(x+a+.05,d-.05-.36*w,z+.65*h),(x+a-.05,d-.05-.36*w,z+.65*h)],bd._lantern())
    x, d, z = slopes.slope(u0,max(.1,t0-.05))
    b.block(x,d-.06,z+.24,.36,.44,.48,'fbf6ec')
    b.vertical(x,d-.06,z+.46,z+.6,.15,'c9d2d6',.03,n=8)
    b.block(x+.25,d-.1,z+.36,.13,.13,.72,'fbf6ec')
    bd.put(b,name,0.,0.,0.,0.,haze=haze,flood=.1,paint=True,sky=.05)


def olive_groves(slopes, rng, count=46):
    """Olive trees in rows on the hills. Every grove has its own spacing and bearing."""
    f = Frame('Valley • orchards • ελαιώνες')
    tones = [bd._matter(t,.24,.06,shade=.6,grain=5.) for t in ('5d6e48','6f7f55','7f8c62')]
    for _ in range(count):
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


temple = 11.2, 52.5                     # the columns of Apollo on Monte Smith


def on_monte_smith(x, d):
    return ((x-17.)/12.)**2+((d-54.)/11.)**2


def monte_smith(rng):
    """Olive trees, dry grass and stones round the three columns."""
    olive = [bd._matter(t,.22,.06,shade=.55,grain=5.) for t in ('5f6f45','74835a','87935f','566a42')]
    stone = bd._matter('e6d3a8',.22,.06)
    f = Frame('Ελιές • Μόντε Σμιθ')
    for _ in range(420):
        x, d = rng.uniform(5.,30.), rng.uniform(42.,66.)
        if on_monte_smith(x,d) > .95 or hypot(x-temple[0],(d-temple[1])*.8) < 2.3 or not in_frame(x,d,1.,1.) or rng.random() < .35:
            continue
        r, z = rng.uniform(.26,.46), town.ground(x,d)
        f.tube((x,d,z-.1),(x,d,z+.6*r),.1*r,olive[3],n=4)
        f.lump(x,d,z+1.1*r,r,.9*r,.72*r,olive[rng.randrange(4)],rng,n=7,bands=3)
        f.lump(x+.4*r,d-.3*r,z+1.35*r,.6*r,.55*r,.5*r,olive[rng.randrange(3)],rng,n=6,bands=3)
    for _ in range(24):
        a, r = rng.uniform(0.,2*pi), rng.uniform(1.6,2.9)
        x, d, s = temple[0]+r*cos(a), temple[1]+r*sin(a), rng.uniform(.1,.24)
        f.box(x,d,town.ground(x,d)+.3*s,1.6*s,s,s,stone)


def beyond(rng):
    """The town goes on behind the first houses: old lanes inside the walls, white blocks outside them, and olive trees on Monte Smith."""
    x, d = temple
    town.reserve(x,d-.4,5.2,3.4,.12)
    town.put(three_columns(city_parts(),1.5),x,d,-.1,name='Ναός του Απόλλωνα',haze=.1,flood=.8,sink=.05,clear=.6)
    def kinds(x, d):
        chance = rng.random()
        hill = on_monte_smith(x,d)
        if hill < .8:
            return 'field'
        if hill < 1.35:
            return 'villas' if chance < .7 else 'field'
        if x < 8.+.1*(d-20.) and d < 44.:
            return 'park' if chance < .05 else 'old'
        if d > 68.:
            return rng.choice(('field','villas','copse','villas'))
        return 'park' if chance < .08 else 'villas' if chance < .3 else 'quarter'
    town.fill(kinds,walls=('fbf0d6','f1d9a8','e4bd7e','f6e6c4','dba96a','f2e0bd','fdf7ea','e3b48f'),roofs=('dccba6','c9b388','e9dcbc','c47e58','d6c49c'),trees=('56713f','7d8f55','49653c','8f9c63'),
              floors=(2,3,3,4),roof='flat',old='flat',parks=.05,squares=.02,leafy=.8,lit=.3,lamps=0,paving='c9b48a',lawn='8f9860',crops=('a39d5c','b3a866','959a58','bcae70'),cypress=.2,pines=.2,drape=True,
              where=lambda x,d: x > left_shore(d)+1.)
    monte_smith(rng)
    print(town.stats())
    for label,x,d in (('Monte Smith',17.,54.),('temple',*temple),('left',-20.,50.)):
        print('crest',label,[round(v,3) for v in lens.see(x,d,town.ground(x,d))])


def ranges(rng):
    """Olive hills with white villages, flat-topped Filerimos on the right, and the blue ridges of the island behind each other."""
    foot = skyline+.0008
    # A strip of the open sea on the far left, below a low cape.
    bd.water('Αιγαίο • ανατολικά',near=25.,far=150.,level=-.55,top=skyline-.0012,deep='2f6c92',haze=(.03,.5),sky=.4,glitter=.0,left=-34.,right=-9.)
    bd.mountains('Αττάβυρος',[(-40.,.0),(-19.,.0),(-16.,.5),(-12.6,1.5),(-10.2,2.05),(-8.2,1.9),(-5.8,2.6),(-4.,2.72),(-2.,2.35),(.6,2.1),(2.8,1.8),(5.,1.6),(6.8,1.75),(8.2,2.2),(9.4,2.72),(10.4,3.05),(11.3,3.1),(12.2,2.85),(13.4,2.4),(14.6,2.72),(15.8,2.5),(17.6,1.9),(20.,1.5),(23.,1.2),(40.,.8)],
                 208.,foot,haze=.62,sky=.26,rugged=.55,seed=5,detail=.75,mist=.2)
    bd.mountains('Προφήτης Ηλίας',[(-40.,.0),(-17.5,.0),(-15.2,.7),(-13.2,1.5),(-11.4,1.95),(-9.7,1.72),(-7.9,2.05),(-6.2,1.86),(-4.2,1.5),(-1.6,1.4),(.6,1.2),(2.8,1.3),(5.,1.25),(7.2,1.4),(9.6,1.8),(12.6,2.1),(15.,2.2),(17.6,2.45),(19.6,2.2),(22.4,1.7),(40.,1.)],
                 186.,foot+.0004,haze=.47,sky=.17,rugged=.5,seed=23,detail=.9,mist=.2,treeline=1.,cover=('64785e','8b8f68'))
    fil = bd.hills('Φιλέρημος',[(-40.,.2),(-20.,.35),(-17.6,.62),(-15.5,.95),(-12.8,1.5),(-10.6,1.3),(-8.2,1.52),(-5.6,1.1),(-1.,.8),(3.,.85),(7.4,.9),(9.8,1.2),(11.1,1.72),(12.,2.14),(12.7,2.27),(14.9,2.29),(15.6,2.14),(16.5,1.65),(17.8,1.2),(20.,1.),(40.,.8)],
                   158.,foot+.0008,haze=.32,sky=.1,seed=31,woods=('4c6648','71805a'),canopy=.1,detail=1.,rugged=.34)
    groves = bd.hills('Ελαιώνες',[(-40.,.0),(-17.8,.12),(-14.6,.7),(-11.4,1.12),(-8.4,.95),(-5.2,1.08),(-2.,.8),(1.,.7),(5.,.75),(9.,.9),(13.,1.1),(17.,1.4),(21.,1.3),(40.,1.)],
                      134.,foot+.0016,haze=.23,sky=.06,seed=8,woods=('6a7d4c','a89e60'),canopy=.09,detail=.8,rugged=.4,lights=(46,-14.,24.))
    olive_groves(groves,rng)
    x, d, z = fil.crest(13.5)
    parts, trees, cross = monastery(city_parts()), city_parts(), city_parts()
    for u,v,h in ((-2.2,.2,.9),(-2.5,-.1,.75),(1.5,.1,1.),(1.75,-.1,.8),(.5,.6,.95),(-.4,.6,.9),(2.1,.2,.7)):
        for z0,z1,r0,r1 in ((0.,.3,.05,.13),(.3,.62,.13,.1),(.62,1.,.1,.005)):
            trees.vertical(u,v,z0*h,z1*h,r0*h*1.05,'3f583a',r1*h*1.05,n=7)
    cross.block(0.,0.,.1,.6,.5,.2,'e2d3b0')
    cross.block(0.,0.,1.05,.19,.17,1.9,'eadcbb')
    cross.block(0.,0.,1.42,.92,.17,.19,'eadcbb')
    for part,name,u,flood in ((parts,'Φιλέρημος • μονή',0.,.6),(trees,'Φιλέρημος • κυπαρίσσια',0.,0.)):
        bd.put(part,name,x,d,z-.06,.1,haze=.24,flood=flood,paint=True,sky=.08,scale=1.05)
    x, d, z = fil.crest(12.1)
    bd.put(cross,'Φιλέρημος • σταυρός',x,d,z-.05,.05,haze=.2,flood=.8,paint=True,sky=.08,scale=1.05)
    for name,slopes,u,t,n,s,h in (('Παραδείσι',fil,18.4,.3,16,.6,.26),('Κρεμαστή',groves,15.2,.36,22,.7,.18),('Κοσκινού',groves,-9.8,.34,20,.55,.2),('Καλυθιές',fil,-12.4,.4,16,.5,.28),('Ασγούρου',groves,-2.4,.4,12,.45,.2)):
        white_village(name,slopes,u,t,n,s,rng,h)


# -------------------------------------------------------------------------------------------------

haze(['Stone','Pale stone','Grey stone','White paint','Zinc','Trim','Limewash','Glass','Tile floor','Pale tile floor','Terrazzo','Roof felt','Collector','Clay','Lead','House stone','Knights stone','Bark','Timber','Door','Paving',*walls_of_town,*tiles],11.,48.,.17)
bd.air(evening='c8adb8',day='a9c6e4')
group('01  •  Θάλασσα')
aegean()
group('02  •  Προκυμαίες')
grounds()
elli_beach(Random(1934))
end_of_the_naillac_mole(Random(1400))
pier_life(Random(1401))
group('03  •  Τείχη')
town_walls(Random(1309))
marine_gate()
group('04  •  Παλάτι')
palace_of_the_grand_master(Random(1346))
castle_hill(Random(1347))
group('05  •  Μώλος και ελάφια')
for i,(x,d) in enumerate(mills):
    windmill(x,d,28.,(.12,.31,.05)[i],i == 1,Random(1500+i))
fort_saint_nicholas(Random(1464))
columns_of_the_deer()
promenade_on_the_mole(Random(1466))
armour(Random(1467))
bathers(Random(1468))
group('06  •  Ιταλική συνοικία')
italian_quarter(Random(1912))
new_town(Random(1923))
group('07  •  Παλιά πόλη')
street_of_the_knights(Random(1489))
hospital(Random(1440))
mosque_of_suleiman(Random(1522))
clock_tower(Random(1852))
little_domes(Random(1530))
old_town(Random(1531))
group('08  •  Βάρκες')
boats_at_sea(Random(1523))
moored(Random(1524))
liner(Random(1525))
group('09  •  Δρόμοι και κήποι')
streets(Random(1948))
gardens(Random(1949))
courtyards(Random(1950))
group('10  •  Πίσω από την πόλη')
beyond(Random(1951))
group('11  •  Βουνά')
ranges(Random(1952))
finish()
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.name.split('.')[0] in soft_names:
        for p in ob.data.polygons:
            p.use_smooth = True
