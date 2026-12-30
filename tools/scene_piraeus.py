"""Piraeus. The little round harbour of Mikrolimano below the hill of Kastella, from above the sea outside its entrance, looking north-west (bearing 305 degrees).

The two moles close the oval of the basin like a shell. Coming from the sea the red light stands on the left and the green one on the right. A wide walk with lamps
and benches runs round the moorings, behind it the ring of restaurants. The yacht club stands on its rock at the southern end, on the left. The hill rises right
behind the harbour, with the open-air theatre and the chapel of the Prophet Elias on top.
Bearings from the viewpoint: Salamis 269 (its middle), the main port 286, the municipal theatre 300, the top of Kastella 305, Aigaleo 354, the football stadium 5,
Parnitha 10, the arena of Neo Faliro 25 degrees. The frame stands for about 60 degrees, so all that lies beyond 335 degrees is drawn 30 to 55 degrees nearer to the
middle, in its true order, and Salamis about 15. The municipal theatre stands 2 degrees farther left than it is, clear of the hill's shoulder.
The plan is squeezed to about a third, the houses are 1:5 at the quay and shrink on their way up. The lights, the chapel on the point, the small bay, which way the
municipal and the hill theatre face, the outline of the ranges and all colours are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 15., 2.2
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, haven = -.45, -1.55                # the water, and the level of the main port behind the hill. The quays of Mikrolimano are at zero
skyline, offing = .4245, .4065          # where the plain meets Aigaleo, and the sea meets Salamis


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


ashlar('Quay stone','d8cdb4','b7a886','82765c',.17,blend=.6,stain=(-.62,-.12,'5f5b48'))
ashlar('Garden wall','dccfb0','b9a681','8c7c5e',.13,blend=.6)
ashlar('Theatre stone','f4e8cb','dfcda4','b09b72',.15,blend=.4)
for name,tone,shade in (
        ('Stone','e6d9bc','c6b38e'), ('Pale stone','f6eedb','dfd2b4'), ('Grey stone','b9b4a8','918b7e'), ('Paving','cfc5b0','ada18a'), ('Pale paving','e6dcc6','c8bb9f'), ('Asphalt','77777b','5a5a60'),
        ('Concrete','d0cabc','a79f8d'), ('Rock','c0ad88','8c7a59'), ('Pale rock','d8caa8','ab9c78'), ('Wet rock','6b6150','443c2f'), ('Marble','faf7ee','e1dacb'),
        ('Straw','dfcfaa','bfa983'), ('Bark','7d6550','534231'), ('Timber','98694a','6a4731'), ('Post','6f5844','463728'), ('Rope','c9a876','9a7a4c'),
        ('Tile floor','ba694b','8f4934'), ('Pale tile floor','cf9b79','a5774f'), ('Terrazzo','d6cbb9','b2a792'), ('Roof felt','a09c93','7d7972'), ('Limewash','fbf7ed','e6dece'), ('Rust','a8603f','7c432c')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('White paint','fcf9f1'), ('Red','c63b30'), ('Blue','2862a4'), ('Greek blue','1f5fae'), ('Navy','22365c'), ('Sky blue','7db3d2'), ('Green','3a8560'), ('Dark green','2e5848'), ('Yellow','f1bd42'), ('Orange','e8773a'),
        ('Black','27282d'), ('Skin','d99c72'), ('Dark skin','a06a48'), ('Hair','382921'), ('Rubber','2b2b30'), ('Pink','de8196'), ('Lavender','a193c4'), ('Turquoise','45b1ad'), ('Door','6c4732'), ('Blue door','2f6ea8'),
        ('Green shutter','4d7c5c'), ('Blue shutter','4a7fa8'), ('Brown shutter','7c5842'), ('Trim','f6ecd6'), ('Shade','40362e'), ('Clay','c17b57'), ('Slate grey','68747d'), ('Net','e2a33c'), ('Octopus','9c5b57')):
    surface(name,tone,.55)
surface('Zinc','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Iron','2d3134',.42,.4)
surface('Steel','c9cfd1',.25,.7)
surface('Planks','b39c80',.8,texture=('8c755c',(5.,1.2,2.),.01))
surface('Varnish','8e5330',.42,.05,('693a20',(1.4,6.,3.),.005))
surface('Gold','e0a93c',.3,.6)
surface('Glass','304654',.2,.3)
surface('Collector','24406e',.18,.35)
surface('Deck paint','8fb3a4',.7)
surface('Lamp glow','ffd693',.32,glow=6.)
surface('Bulb','ffe7b2',.32,glow=7.)
surface('Red light','ff3a2c',.32,glow=6.)
surface('Green light','35e596',.32,glow=6.)
city_paving(material('Pale paving'),.52,.36,radians(24.))
city_paving(material('Paving'),.6,.42,radians(24.))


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


white, warm = [], []                    # the plaster of most houses, and of the older painted fronts
for name,tone,shade,under,wear in (
        ('snow','fcf9f0','e9e3d4','dccfb4',.02), ('chalk','f7f1e2','ded4be','cdbd9d',.03), ('ivory','f5ebcf','dccca6','cdb98f',.03), ('cream','f3e2bb','d9c08d','c9b07c',.04),
        ('pearl','ebe7dc','c9c3b4','bdae90',.03), ('shell','f3dccb','d5b49d','cdb79a',.03)):
    white.append('Plaster '+name)
    plaster(white[-1],tone,shade,under,wear)
for name,tone,shade,under,wear in (
        ('ochre','e6b45f','bd8a41','d6c096',.05), ('honey','eccb88','cba25b','d0bb92',.05), ('coral','dd9a79','b56f50','d8bb9a',.06), ('azure','a9c9d8','7fa4b8','d5cbb0',.05), ('rose','e8bfae','c4937f','d5bfa2',.05)):
    warm.append('Plaster '+name)
    plaster(warm[-1],tone,shade,under,wear)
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


# --- The basin and the lie of the land -------------------------------------------------------

cx, cd, rx, rd = .1, -.7, 6.7, 8.9      # the oval of the harbour
west_root, east_root = 218., -40.       # where the moles leave the land, as angles on the oval


def shell(t, r=0.):
    """The point r metres outside the oval of the basin at the angle t, and the bearing of the way round."""
    a = radians(t)
    u, v = cos(a)/rx, sin(a)/rd
    n = hypot(u,v)
    return cx+rx*cos(a)+r*u/n, cd+rd*sin(a)+r*v/n, degrees(atan2(v,u))-90.


_turns = np.linspace(west_root,east_root,1200)
_steps = np.array([shell(t)[:2] for t in _turns])
_run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(_steps,axis=0).T))))
quay = float(_run[-1])                  # the length of the quay from mole to mole


def edge(s, r=0.):
    """The place r metres behind the water s metres along the quay: x, d and the bearing of the quay. Its left hand is land."""
    return shell(float(np.interp(s,_run,_turns)),r)


def at_quay(f, s, r=0., z=0.):
    """A frame on the quay that looks out over the water."""
    x, d, turn = edge(s,r)
    return f.child(x,d,z,turn)


def plot(s0, s1, r0, r1):
    """A piece of ground between two circles round the harbour, counterclockwise from its front."""
    return [edge(s0,r0)[:2],edge(s1,r0)[:2],edge(s1,r1)[:2],edge(s0,r1)[:2]]


oval = [shell(t)[:2] for t in np.linspace(0.,360.,181)]
basin = [edge(s)[:2] for s in np.linspace(0.,quay,130).tolist()]
mole_width = 1.3
west_mole = [(shell(t)[:2],shell(t,mole_width)[:2]) for t in np.linspace(west_root,258.,40).tolist()]          # inner and outer edge
east_mole = [(shell(t)[:2],shell(t,mole_width)[:2]) for t in np.linspace(east_root,-74.,34).tolist()]
walk_, tables_, houses_ = 2.1, 3.35, 4.95              # how far the walk, the covered tables and the restaurants reach from the water

# The rocky shore from the root of the western mole round the headland to the beach below Kastella, and the shore on the right with the quay of the marina.
west_shore = [west_mole[0][1],(-6.6,-8.6),(-6.6,-10.0),(-5.7,-11.4),(-4.9,-12.8),(-5.4,-14.2),(-7.4,-15.),(-10.0,-14.4),(-12.2,-13.0),(-13.9,-10.8),(-15.2,-8.3),(-16.4,-6.2),(-18.2,-5.0),(-20.8,-4.6),(-23.4,-5.3),(-26.2,-6.8),(-31.,-7.8),(-46.,-9.2)]
east_shore = [east_mole[0][1],(6.7,-8.5),(7.5,-9.8),(8.9,-10.9),(10.4,-11.4),(11.9,-10.9),(13.,-9.3),(13.4,-6.8),(13.2,-4.2)]
marina = [(13.2,-4.2),(13.3,-1.6),(14.,.7),(16.,2.6),(19.2,3.9),(24.,5.),(31.,6.),(46.,7.6)]
breakwater = [(12.7,-10.),(14.,-9.8),(15.9,-8.8),(18.6,-7.1),(22.,-5.2),(26.,-3.5),(31.,-1.9),(46.,1.5)]       # in front of the yachts on the right
skerries = [(-8.1,-20.4,.75), (-9.9,-18.9,.4), (-12.6,-17.6,.5), (8.,-13.6,.38)]                            # rocks standing off the point, x, d and radius
port_edge, far_edge = 15.3, 28.4        # the near and the far quay of the main port
port_end = -3.4                         # its eastern end behind the hill


def natural(points, rough, seed):
    """A line through the points, broken up by rocks except on the beach."""
    line = curve(points,.2)
    x, d, h = np.array(line).T
    s = .2*np.arange(x.size)
    ends = eases(s/1.2)*eases((s[-1]-s)/1.2)
    out = rough*(1.-beach_share(x,d))*ends*(.55*bd._fractal(.42*s,0.*s+.5,seed,4,.62)-.02)
    return np.stack((x+out*np.sin(h),d-out*np.cos(h)),1).tolist()


def beach_share(X, D):
    """1 on the sand of the little bay, 0 on the rocks."""
    return eases((3.4-np.abs(X+20.7))/1.3)*eases((-1.5-D)/1.)


west_line, east_line = natural(west_shore,1.,11), natural(east_shore,.7,12)
marina_line = [p[:2] for p in curve(marina,.4)]
mainland = basin+east_line+marina_line+[(46.,40.),(-46.,40.)]+west_line[::-1]

theatre_at, stage = (1.5,18.7), 2.5    # the hill theatre and the level of its orchestra
chapel_at = 4.75, 18.9                  # the Prophet Elias
top_level = 3.4
club_at = -11.4, -9.1, -14.             # the yacht club and its turn
point_at = -6.95, -12.75                # the chapel on the point
theatre_spot, theatre_turn = (-5.6,13.), 7.      # the municipal theatre, on a terrace at the foot of the hill
church_spot = -12.4, 11.6               # the domed church above the port


def turned(X, D, a):
    c, s = cos(radians(a)), sin(radians(a))
    return X*c-D*s, X*s+D*c


def base(X, D):
    """The land without its hills: level round the harbour, sinking to the main port on the left and towards the plain on the right."""
    return (haven+.3)*eases((D-13.6)/1.6)*eases((-3.-X)/1.6)+np.interp(D,_ds,_plain)*eases((X-6.)/4.)


_ds = np.arange(-70.,150.,.5)
_fall = lens.recede(11.,0.,84.,skyline)
_plain = np.array([_fall(d) for d in _ds])


def relief(X, D):
    """Height of the ground, how far it is to the natural shore, and the share of sand."""
    r = distances(X,D,oval)
    inside = ((X-cx)/rx)**2+((D-cd)/rd)**2 < 1.
    r = np.where(inside,-r,r)
    shore = np.minimum(distances(X,D,west_line),distances(X,D,east_line))
    land = base(X,D)
    # Kastella: steep towards the harbour, broad on top.
    across = np.exp(-(np.abs(X-1.9)/np.where(X < 1.9,4.5,5.4))**2.9)
    hill = top_level*(1.-(1.-np.clip((r-5.8)/6.4,0.,1.))**1.7)*across*eases((D-3.)/6.)*eases((27.5-D)/5.)
    # Its lower shoulder on the left, above the headland and the beach.
    shoulder = np.interp(D,(-15.,-11.5,-5.,2.,8.,13.2,15.),(.9,1.25,1.75,1.9,1.05,.5,0.))*eases((r-5.8)/3.6)*eases((-7.-X)/2.5)*np.interp(X,(-46.,-28.,-18.,-10.),(.55,.7,1.,1.))
    land = land+hill+shoulder
    # The orchestra and the stage of the theatre are level.
    a, b = X-theatre_at[0], D-theatre_at[1]
    bowl = np.hypot(a,b)
    seats = stage+np.clip((bowl-.62)/1.4,0.,1.)*(top_level-stage)-.12
    land = land+(np.where(b > 0.,seats,stage-.02)-land)*np.where(b > 0.,eases((2.35-bowl)/.3),eases((2.15-np.abs(a))/.3)*eases((b+1.)/.25))
    # Level ground under the municipal theatre, the church and the yacht club, and the low point with its chapel.
    for (x,d),w,l,z in ((theatre_spot,1.7,1.5,.8),(church_spot,1.5,1.7,.75)):
        land = land+(z-land)*eases((w-np.abs(X-x))/.35)*eases((l-np.abs(D-d-.7))/.35)
    u, v = turned(X-club_at[0],D-club_at[1],-club_at[2])
    land = land+(1.3-land)*eases((3.1-np.abs(u))/.5)*eases((1.75-np.abs(v))/.5)
    land = land+.3*eases((2.-np.hypot((X-point_at[0])/1.15,D-point_at[1]))/.8)
    # Cliffs in broken beds at the water, sand in the bay.
    rough = bd._fractal(.8*X,.8*D,5,4)
    sand = beach_share(X,D)
    wide = np.interp(land,(0.,1.6),(.7,1.25))
    cliff = np.interp((shore+.3*rough)/wide,(0.,.1,.36,.5,.86,1.,1.4),(0.,.3,.4,.68,.76,.96,1.))
    beach = np.interp(shore,(0.,1.9,2.1,2.7),(.04,.3,.42,1.))
    share = cliff+(beach-cliff)*sand
    near = shore < 3.
    high = np.where(near,sea+(land-sea)*share,land)
    return high, np.where(inside,-1.,shore), sand


pace, west, south = .2, -46., -18.
_x, _d = np.meshgrid(np.arange(west,46.01,pace),np.arange(south,46.01,pace),indexing='ij')
_high, _shore, _ = relief(_x,_d)
_land = enclosed(_x,_d,mainland)
_water = (_d > port_edge)&(_d < far_edge)&(_x < port_end)
_high = np.where(_water,haven,np.where(_land,_high,sea))
_table, columns, ranks = _high.tolist(), _high.shape[0], _high.shape[1]


def terrain(x, d):
    """The ground under a point."""
    u, v = min(columns-1.001,max(0.,(x-west)/pace)), min(ranks-1.001,max(0.,(d-south)/pace))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*_table[i][j]+v*_table[i][j+1])+u*((1.-v)*_table[i+1][j]+v*_table[i+1][j+1])


def size(x, d):
    """How large things are drawn: whole at the quay, less on the hill and towards the port."""
    return float(np.interp(d,(11.5,20.5,30.),(1.,.66,.56)))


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

heights = _high.copy()


def mark(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(columns-1,round((v-west)/pace))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(ranks-1,round((v-south)/pace))) for v in (min(ds),max(ds))]
    x, d = west+pace*np.arange(i0,i1+1)[:,None], south+pace*np.arange(j0,j1+1)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= -.02
    part = heights[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def height_at(x, d):
    i, j = round((x-west)/pace), round((d-south)/pace)
    return heights[i,j] if 0 <= i < columns and 0 <= j < ranks else -9.


def visible(x, d, z, slack=.3):
    """Whether the camera sees a point over the hill and the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+slack > height_at(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.,11.5))


def in_frame(x, d, z=1., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.8+margin and top < 1.07


def facing(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def wall_frame(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


class Small(Frame):
    """A frame whose metre is k metres of the scene, for houses that shrink on their way up the hill."""
    def child(self, x=0., d=0., z=0., turn=0., name=None):
        return shrunk(Frame.child(self,x,d,z,turn,name),1.,self.k)

    def plain(self):
        f = Frame.__new__(Frame)
        f.origin, f.parts, f.x, f.d, f.z = self.origin, self.parts, self.x/self.k, self.d/self.k, self.z/self.k
        return f

    def tube(self, a, b, radius, mat, end=None, n=7):
        k = self.k
        self.plain().tube([k*v for v in a],[k*v for v in b],k*radius,mat,None if end is None else k*end,n)

    def beam(self, a, b, width, depth, mat):
        k = self.k
        self.plain().beam([k*v for v in a],[k*v for v in b],k*width,k*depth,mat)


def shrunk(f, k, was=1.):
    """The same frame with a metre k times as long."""
    g = Small.__new__(Small)
    g.origin, g.parts, g.k, g.x, g.d, g.z = f.origin, f.parts, k*was, k*f.x, k*f.d, k*f.z
    return g


# --- People ----------------------------------------------------------------------------------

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


# --- Boats -----------------------------------------------------------------------------------

hulls = [('White paint','Blue'),('Blue','White paint'),('White paint','Red'),('Sky blue','White paint'),('White paint','Greek blue'),('Greek blue','Yellow'),('White paint','Green'),('Turquoise','White paint'),('White paint','Navy'),('Red','White paint'),('White paint','Orange')]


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
    """A sailing yacht under sail, or at her berth with a covered boom, a rolled jib, stays, a sprayhood and an ensign."""
    swept_hull(f,l,.29*l,'White paint',band,.85,True,'Planks')
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'White paint')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Glass')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.24*l),.012*l,'White paint',.008*l,n=5)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*wind,.26*l),.012*l,'Steel',n=4)
    if not sails:
        f.tube((.05*l,0.,.272*l),(-.37*l,.045*l*wind,.288*l),.026*l,band,.02*l,n=6)
        f.tube((.47*l,0.,.2*l),(.08*l,0.,1.12*l),.0085*l,'Trim' if wind > 0. else band,.004*l,n=4)
        for a,b in (((-.48,.0,.15),(.06,0.,1.23)),((.0,.13,.12),(.06,0.,.92)),((.0,-.13,.12),(.06,0.,.92))):
            f.tube([v*l for v in a],[v*l for v in b],.0024*l,'Steel',n=3)
        f.box(.06*l,0.,.8*l,.01*l,.15*l,.008*l,'White paint')
        for s in (-1,1):
            f.tube((-.17*l,s*.085*l,.15*l),(-.2*l,s*.08*l,.22*l),.005*l,'Steel',n=3)
            for u in (-.28,-.06,.16):
                f.lump(u*l,s*.152*l,.075*l,.012*l,.012*l,.028*l,'White paint' if s > 0 else band,n=5,bands=2)
        f.shape([(-.11*l,-.085*l,.165*l),(-.11*l,.085*l,.165*l),(-.2*l,.09*l,.235*l),(-.2*l,-.09*l,.235*l)],[(0,1,2,3)],band)
        f.tube((-.485*l,0.,.13*l),(-.53*l,0.,.27*l),.005*l,'White paint',n=3)
        f.face([(-.5*l,.002*l,.2*l),(-.53*l,.002*l,.27*l),(-.62*l,.02*l,.25*l),(-.59*l,.02*l,.185*l)],'Greek blue')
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


def angler(f, rng):
    """Someone fishing from the edge, the rod out over the water (-d)."""
    person(f,rng,.33)
    f.tube((.05,-.08,.2),(.1,-.75,.52),.008,'Post',.004,n=4)
    f.tube((.1,-.75,.52),(.1,-1.05,-.3),.0025,'White paint',n=3)
    f.box(.2,.1,.05,.12,.1,.1,rng.choice(('Red','Blue','Green')))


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


def dinghy(f, l, band, rng):
    """A child of the sailing club in a small boat with one sail."""
    swept_hull(f,l,.36*l,'White paint',band,.8,True,'White paint')
    f.tube((.2*l,0.,.1*l),(.2*l,0.,1.3*l),.016*l,'Steel',.012*l,n=4)
    rows = [[((.19-.62*(1.-.72*t)*u)*l,.1*l*sin(pi*u*.8)*(1.-.4*t),(.3+.98*t+.1*u*(1.-t))*l) for u in (0.,.35,.7,1.)] for t in (0.,.25,.5,.75,1.)]
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(3):
            f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 3 else 'White paint')
    person(f.child(-.2*l,-.08*l,.06*l,80.),rng,.2)




def launch(f, l, band):
    """A white motor yacht with a flying bridge."""
    swept_hull(f,l,.31*l,'White paint',band,1.15,True,'Planks')
    for z,a,b,w,h in ((.17,-.3,.2,.24,.1),(.262,-.26,.06,.2,.08)):
        low = [(a*l,-.5*w*l),(b*l,-.5*w*l),(b*l,.5*w*l),(a*l,.5*w*l)]
        up = [((a+.02)*l,-.45*w*l),((b-.09)*l,-.45*w*l),((b-.09)*l,.45*w*l),((a+.02)*l,.45*w*l)]
        for i in range(4):
            j = (i+1)%4
            f.face([(*low[i],(z-.05)*l),(*low[j],(z-.05)*l),(*low[j],z*l),(*low[i],z*l)],'White paint')
            f.face([(*low[i],z*l),(*low[j],z*l),(*up[j],(z+h-.05)*l),(*up[i],(z+h-.05)*l)],'Glass')
        f.box((a+b-.05)*.5*l,0.,(z+h-.042)*l,(b-a)*l,.96*w*l,.016*l,'White paint')
    f.tube((-.2*l,0.,.3*l),(-.23*l,0.,.46*l),.012*l,'White paint',.006*l,n=4)
    f.box(-.21*l,0.,.4*l,.02*l,.1*l,.012*l,'White paint')
    for s in (-1,1):
        f.line([(-.1*l,s*.14*l,.21*l),(.2*l,s*.12*l,.22*l),(.46*l,s*.025*l,.27*l)],.004*l,'Steel',n=3)


def small_craft(rng):
    """The boats of Mikrolimano, moored with their sterns to the stone: yachts near the club on the left, fishing boats on the right."""
    f = Frame('Μικρολίμανο • σκάφη')
    k = 0
    def berth(x, d, turn, l, kind):
        nonlocal k
        k += 1
        g = f.child(x,d,sea+.012+.006*(k%3),turn+rng.uniform(-3.5,3.5))
        if kind == 'caique':
            caique(g,l,*hulls[(3*k)%len(hulls)],rng,rng.random() < .75,rng.random() < .8)
        elif kind == 'rowing':
            rowing_boat(g,l,hulls[(5*k)%len(hulls)][0],rng)
        elif kind == 'launch':
            launch(g,l,('Navy','Blue','Greek blue')[k%3])
        elif kind == 'motor':
            motor_boat(g,l,('Blue','Red','Navy','Turquoise')[k%4])
        else:
            yacht(g,l,('Blue','Navy','Greek blue','Red','Turquoise','Blue','White paint')[k%7],1. if k%2 else -1.,False)
    s = .75
    while s < quay-.6:
        share = s/quay
        if share < .42:
            kind = rng.choice(('yacht','yacht','yacht','launch','yacht','caique'))
        elif share < .62:
            kind = rng.choice(('caique','yacht','caique','motor'))
        else:
            kind = rng.choice(('caique','caique','caique','caique','rowing','yacht'))
        l = {'yacht':rng.uniform(1.75,2.25), 'launch':rng.uniform(1.8,2.2), 'caique':rng.uniform(1.3,1.75), 'motor':1.25, 'rowing':.95}[kind]
        wide = {'yacht':.29, 'launch':.31, 'caique':.36, 'motor':.32, 'rowing':.36}[kind]*l
        s += .5*wide+.17
        x, d, turn = edge(s,-.5*l-.2)
        if hypot((x-cx)/rx,(d-cd)/rd) < .97 and not .47 < share < .475:
            berth(x,d,turn-90.,l,kind)
            for e in (-1,1):                                                  # stern lines
                a, b = edge(s+e*.3*wide,-.24)[:2], edge(s+e*.42*wide,.1)[:2]
                f.tube((*a,sea+.17),(*b,.05),.005,'Rope',n=3)
        s += .5*wide+.12
    for mole,first,kind in ((west_mole,3,'yacht'),(east_mole,4,'caique')):
        line = [p for p,_ in mole]
        i = first
        while i < len(line)-3:
            a, b = line[i], line[i+1]
            n = hypot(b[0]-a[0],b[1]-a[1])
            u, v = (cx-a[0]), (cd-a[1])
            m = hypot(u,v)
            l = rng.uniform(1.3,1.7) if kind == 'caique' else rng.uniform(1.6,1.95)
            berth(a[0]+u/m*(.5*l+.2),a[1]+v/m*(.5*l+.2),degrees(atan2(v,u)),l,kind)
            i += max(2,round((.36*l+.34)/n))
    # A few lie at buoys in the middle.
    for x,d,a,l,kind in ((-1.7,1.9,205.,1.2,'rowing'),(2.4,-1.2,150.,1.5,'caique'),(-1.2,-4.6,196.,1.75,'yacht')):
        berth(x,d,a,l,kind)
        t = radians(a)
        f.lump(x+(.5*l+.3)*cos(t),d+(.5*l+.3)*sin(t),sea+.03,.07,.07,.08,'Orange',n=8,bands=3)


def under_way(rng):
    """Everything under way. The sea draws the wakes from the same list."""
    for i,(kind,x,d,yaw,l,_,_) in enumerate(traffic):
        f = Frame('Βάρκες στο πέλαγος',x,d,sea+.015,yaw)
        if kind in ('caique','fishing boat'):
            caique(f,l,*(('Blue','White paint') if i%2 == 0 else ('White paint','Red')),rng)
            lights_at_sea(f,l,.68)
            for u,s in ((-.33,.07),(.22,-.03)):
                person(f.child(u*l,s*l,.1*l,60.),rng,.31)
            if l > 2.9:
                for _ in range(9):
                    gull(Frame('Γλάροι',x+1.2+rng.uniform(-1.4,1.3),d-1.4+rng.uniform(-1.2,.8),sea+rng.uniform(.8,2.),rng.uniform(90.,150.)),.48,rng.uniform(-.12,.12))
        elif kind == 'yacht':
            yacht(f,l,('Blue','Navy','Red')[i%3],1. if yaw < 90. else -1.)
            lights_at_sea(f,l,1.26)
            for u,s in ((-.3,.05),(-.36,-.05)):
                person(f.child(u*l,s*l,.11*l,60.),rng,.27)
        elif kind == 'dinghy':
            dinghy(f,l,('Orange','Turquoise','Yellow')[i%3],rng)
        elif kind == 'rowing boat':
            rowing_boat(f,l,'Red',rng)
            person(f.child(-.1*l,0.,.08*l,200.),rng,.27)
            for s in (-1,1):
                f.tube((-.02*l,s*.14*l,.2*l),(-.12*l,s*.62*l,.03*l),.008,'Timber',n=4)
        elif kind == 'motor boat':
            motor_boat(f,l,('Blue','Red')[i%2])
            lights_at_sea(f,l)
            person(f.child(-.2*l,0.,.12*l,60.),rng,.26)
    for x,d,z,a in ((2.9,-13.8,1.7,200.),(6.9,-15.2,2.2,170.),(-5.6,-24.6,1.5,190.),(8.2,-9.4,2.5,150.),(-1.4,-27.8,2.2,210.),(-10.8,-22.,1.3,165.)):
        gull(Frame('Γλάροι',x,d,z,a),.46,rng.uniform(-.1,.1))
    for x,d,tone,glow in ((-4.6,-17.6,'Red','Red light'),(6.3,-16.8,'Green','Green light')):
        f = Frame('Σημαδούρες',x,d,sea)
        lathe(f,[(-.12,.17),(.05,.22),(.17,.19),(.2,.07)],tone,10)
        lathe(f,[(.2,.08),(.7,.045)],tone,6)
        f.lump(0.,0.,.77,.06,.06,.08,glow,n=7)


# --- Street furniture, plants and roofs ------------------------------------------------------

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


# --- The sea ---------------------------------------------------------------------------------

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


# Everything under way: kind, x, d, heading, length, beam and the strength of its wake.
traffic = [('caique',1.45,-19.6,117.,3.1,1.1,1.), ('yacht',-4.7,-33.4,18.,3.3,.95,.75), ('fishing boat',4.7,-44.4,163.,2.5,.9,.8),
           ('dinghy',9.6,-24.6,64.,1.3,.46,.3), ('dinghy',7.3,-27.4,58.,1.3,.46,.3), ('dinghy',11.9,-28.6,66.,1.3,.46,.3), ('dinghy',10.1,-31.6,61.,1.3,.46,.3), ('motor boat',13.2,-20.6,74.,1.1,.36,.35),
           ('motor boat',-15.6,-24.5,12.,1.9,.62,1.), ('yacht',17.4,-37.2,166.,3.2,.9,.7), ('caique',-17.6,-45.,30.,2.4,.86,.8), ('rowing boat',.4,-2.9,100.,1.05,.38,.25)]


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


def calm(X, D):
    """1 in the basin and behind the breakwater of the marina, 0 on the open sea."""
    r = np.hypot((X-cx)/rx,(D-cd)/rd)
    inside = eases((1.04-r)/.16)*eases((D+10.4)/2.6)
    return np.maximum(inside,eases((D-np.interp(X,*np.array(breakwater).T))/1.2)*(X > 10.5))


def open_sea():
    """The sea before the moles with its swell, the surf on the rocks, and the still water of the harbour in one sheet."""
    water_material()
    rows = rows_of((-66.,-40.,.5),(-40.,-24.,.27),(-24.,-3.,.19),(-3.,9.,.28))
    n = 217
    X = np.array([lens.reach(d)+3. for d in rows])*np.linspace(-1.,1.,n)[:,None]
    D = np.broadcast_to(rows,X.shape)
    moles_ = [[p for p,_ in mole]+[q for _,q in mole][::-1] for mole in (west_mole,east_mole)]
    land = enclosed(X,D,mainland)|enclosed(X,D,moles_[0])|enclosed(X,D,moles_[1])
    walls = np.minimum(distances(X,D,basin),distances(X,D,marina_line))
    stones = np.minimum(np.minimum(distances(X,D,[q for _,q in west_mole]),distances(X,D,[q for _,q in east_mole]))-.55,distances(X,D,breakwater)-.6)
    rocks = np.minimum(distances(X,D,west_line),distances(X,D,east_line))
    off = np.minimum(np.minimum(walls,rocks),np.minimum(distances(X,D,moles_[0]),distances(X,D,moles_[1])))
    shore = np.maximum(0.,np.minimum(stones,rocks))
    for x,d,r in skerries:
        shore = np.minimum(shore,np.maximum(0.,np.hypot((X-x)/1.15,(D-d)/.8)-.8*r)+.12)
    outside = 1.-calm(X,D)
    sand = beach_share(X,D-1.6)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    swell = np.sin(1.55*(-.38*X+.92*D)+.9*np.sin(.23*X-.3*D))
    Z = (.3+.7*outside)*(.012*np.sin(.9*X+3.2*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(1.1*X-5.1*D+.5*np.cos(1.413*X-.841*D)))
    Z += .04*swell*outside*eases((off-.4)/3.)
    foam = .26*np.exp(-(np.maximum(0.,off-.04+.4*lap)/.08)**2)*(1.-outside)
    foam = np.maximum(foam,outside*np.exp(-((shore+.55*lap)/(.24+.55*wild))**2))
    # Two broken lines of surf run in on the stones and the sand, with lace between them.
    for gap,width,gain in ((1.05,.15,.72),(2.,.12,.5)):
        foam = np.maximum(foam,gain*outside*np.exp(-((shore-gap+1.1*lap)/width)**2)*eases((wild-.32+.2*sand)/.3))
    foam = np.maximum(foam,.8*outside*eases((bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)-.1)/.2)*np.exp(-shore/1.2))
    caps = eases((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.5)/.16)*eases((bd._fractal(.16*X,.2*D,48,2)-.04)/.2)*eases((swell+.1)/.6)
    foam = np.maximum(foam,.42*caps*outside*eases((shore-1.)/3.))
    foam = np.maximum(foam,wakes(X,D))
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    u = X*np.array([lens.scale(d,sea) for d in rows])
    fields = dict(
        Foam=np.clip(foam,0.,1.4), Harbour=.62*(1.-outside),
        Shallows=np.clip((.66+.2*sand)*np.exp(-shore/(1.6+1.5*sand))*outside+.18*np.exp(-off/.7)*(1.-outside),0.,1.),
        Wind=np.clip(.04+.5*np.clip(.45+1.3*tide,0.,1.)*(.3+.7*outside*eases((-12.-D)/26.))+.09*np.maximum(0.,swell)*outside,0.,.6),
        **path_of_light(u,D,8.2))
    sheet('Σαρωνικός',X,D,sea+Z,fields,~land|(off < .5))


def path_of_light(u, D, brink):
    """The path of the setting and of the rising sun on the water, narrow at the back."""
    wide = .5+.03*np.maximum(0.,brink-D)
    fade = np.interp(D,(-50.,-30.,brink),(.16,.42,1.))
    return {label: np.exp(-((u-at)/wide)**2)*fade for label,at in (('Sunset',sunset),('Sunrise',sunrise))}


def sheet(name, X, D, Z, fields, wet):
    """Water on a grid, only where it is wet."""
    n, m = X.shape
    use = np.zeros((n-1,m-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= wet[i:n-1+i,j:m-1+j]
    i, j = np.nonzero(use)
    used, back = np.unique(np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1),return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])


def port_water():
    """The main port behind the hill, at its own lower level."""
    ds = np.linspace(port_edge-.05,far_edge+.05,46)
    X, D = np.meshgrid(np.linspace(-lens.reach(far_edge)-3.,port_end,110),ds,indexing='ij')
    Z = haven+.009*np.sin(1.3*X+4.1*D)+.007*np.cos(2.1*X-3.3*D)
    tide = bd._fractal(.1*X,.6*D,52,3)
    u = X*np.array([lens.scale(d,haven) for d in ds])
    sheet('Κεντρικό λιμάνι',X,D,Z,dict(Harbour=.35+0.*X,Wind=np.clip(.12+.5*tide,0.,.5),**path_of_light(u,D,far_edge)),np.ones(X.shape,bool))


# --- Shore, quay and moles -------------------------------------------------------------------

def blend(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Lay a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, large = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    large.operation = 'MULTIPLY'
    large.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],large.inputs[0])
    link(large.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def shore_material():
    """Dry earth and scrub over the pale marl of the coast, dark at the waterline, with sand in the bay and paving between the houses."""
    tree = surface('Coast','b7a578',.92,texture=('917f57',(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Scrub',(3.2,3.2,3.2),'5a693c','95965a'), ('Bare rock',(1.5,1.5,3.),'9c8862','e2d2ad',(.32,.64),6.), ('Beds',(.6,.6,8.),'e9dcbc','86714d',(.42,.7),3.),
                 ('Sand',(1.4,1.4,1.4),'dcc08c','f1dcb0'), ('Lane',(2.,2.,2.),'b3a894','d2c8b2'), ('Wet',(4.,4.,7.),'3d3528','6f614a')):
        out = blend(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])


paved = [edge(s,.02)[:2] for s in np.linspace(0.,quay,130).tolist()]+[edge(s,4.6)[:2] for s in np.linspace(quay,0.,130).tolist()]
sunk = [edge(s,-.3)[:2] for s in np.linspace(0.,quay,130).tolist()]+[edge(s,5.75)[:2] for s in np.linspace(quay,0.,130).tolist()]


def built(X, D):
    """1 where houses stand wall to wall, 0 on the headland, the top of the hill and the rocks."""
    r = distances(X,D,oval)
    town = eases((r-3.)/1.)*eases((D-np.interp(X,(-31.,-26.,-22.,-18.6,-15.4,-12.4,-10.4,-9.),(-2.6,-2.,-1.1,-1.4,-3.1,-4.,-3.8,-3.)))/.5)
    top = eases((3.6-np.hypot((X-2.6)/1.3,D-19.6))/.8)
    return town*(1.-top)


def shore():
    """The rocks, the bay and the hill, with what covers them painted on. It ends below the paving of the harbour."""
    shore_material()
    xs = rows_of((-28.,-23.4,.4),(-23.4,-4.6,.17),(-4.6,6.,.36),(6.,14.,.17),(14.,28.,.5))
    ds = rows_of((-15.6,-3.2,.17),(-3.2,9.,.3),(9.,31.,.42))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z, off, sand = relief(X,D)
    r = np.where(((X-cx)/rx)**2+((D-cd)/rd)**2 < 1.,-1.,1.)*distances(X,D,oval)
    # Broken rock: push the faces of the cliffs about.
    face = (1.-sand)*eases((1.7-off)/.6)*eases((off+.4)/.4)*eases((r-4.9)/.4+3.*~enclosed(X,D,sunk))
    a, b, c = [bd._fractal(1.25*X+7.*k,1.25*D,20+k,3) for k in range(3)]
    U, V, Z = X+.17*face*a, D+.17*face*b, Z+.08*face*c
    Z = Z-.07*enclosed(X,D,sunk)                                            # below the paving round the harbour
    land = enclosed(X,D,mainland)
    Z = np.where(land,Z,sea-.04-.7*off)                                     # it goes on below the water
    dry = (land|((off < .5)&(distances(X,D,marina_line) > .4)))&~enclosed(X,D,paved)&(r > 0.)&~((D > port_edge)&(X < port_end-.4))&~((D > 11.3)&(X > 10.6))
    n = len(ds)
    use = np.ones((len(xs)-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use &= dry[i:len(xs)-1+i,j:n-1+j]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh('Shore',points,back.reshape(-1,4).tolist(),'Coast',True)
    normal = np.empty(3*len(faces),np.float32)
    ob.data.polygons.foreach_get('normal',normal)
    ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > .84).tolist())          # broken faces catch the light one by one
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = .5*bd._fractal(1.1*X,1.1*D,32,3)
    rock = np.maximum(eases((rise-.8+.4*wild)/.4),eases((.5+.5*wild-off)/.3))*eases((3.-off)/.6)*(1.-sand)
    lane = built(X,D)*(1.-eases((rise-.75)/.35))
    scrub = eases((bd._fractal(.62*X+.2*D,.8*D,33,5,.62)+.3*wild+.06)/.3)*(1.-sand)
    fields = {'Bare rock':rock, 'Beds':.8*rock*np.clip(.25+.6*eases((rise-.35)/.9),0.,1.), 'Scrub':.72*scrub*(1.-rock)*(1.-lane), 'Lane':lane*(1.-rock),
              'Sand':sand*eases((3.1+.4*wild-off)/.5), 'Wet':(1.-.55*sand)*eases((sea+.22+.3*wild-Z)/.18)}
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])


def quay_wall(f, line, low, mat, top=0., cap=.16):
    """A quay wall below a line, land on its left, with a coping of pale stone."""
    for (a,b),(c,e) in zip(line,line[1:]):
        f.face([(a,b,low),(c,e,low),(c,e,top-.02),(a,b,top-.02)],mat)
        n = hypot(c-a,e-b)
        u, v = (e-b)/n, (a-c)/n                                             # towards the water
        o, i, w = .035, cap, top+.022
        f.face([(a+o*u,b+o*v,top-.08),(c+o*u,e+o*v,top-.08),(c+o*u,e+o*v,w),(a+o*u,b+o*v,w)],'Pale stone')
        f.face([(a+o*u,b+o*v,w),(c+o*u,e+o*v,w),(c-i*u,e-i*v,w),(a-i*u,b-i*v,w)],'Pale stone')


def paving():
    """The wide walk round the harbour, the ground below the tables and the street behind the restaurants."""
    f = Frame('Road bed')
    ts = np.linspace(0.,quay,74).tolist()
    for a,b in zip(ts,ts[1:]):
        for r0,r1,z,mat in ((.1,1.42,0.,'Pale paving'),(1.42,1.6,.004,'Grey stone'),(1.6,walk_,0.,'Pale paving'),(walk_,houses_+.2,-.012,'Paving'),(houses_+.2,houses_+.95,-.02,'Asphalt')):
            f.face([(*edge(s,r)[:2],z) for s,r in ((a,r0),(b,r0),(b,r1),(a,r1))],mat)
    g = Frame('Μικρολίμανο • κρηπίδωμα')
    quay_wall(g,basin,sea-.5,'Quay stone')
    quay_wall(g,[edge(quay,1.2)[:2],edge(quay,3.6)[:2],edge(quay,houses_+.98)[:2]],sea-.5,'Quay stone')      # its two ends
    quay_wall(g,[edge(0.,houses_+.98)[:2],edge(0.,3.6)[:2],edge(0.,1.2)[:2]],sea-.5,'Quay stone')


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


def armour(name, line, rng, wide=1., count=4, big=(.15,.32), high=.42):
    """Quarry stone tipped along a line, on its right hand, from the kerb down into the water."""
    f = Frame(name)
    for p in walk(line,.2):
        if not in_frame(*p[:2],0.):
            continue
        for _ in range(count):
            o = wide*rng.random()**.8
            r = rng.uniform(*big)*(1.-.18*o/wide)
            x, d = beside(p,o+.1)
            z = sea+.05+high*(1.-(o/wide)**.9)+rng.uniform(-.06,.08)
            low = o > .7*wide or rng.random() < .15
            boulder(f,x+rng.uniform(-.08,.08),d+rng.uniform(-.08,.08),z,r,rng,'Wet rock' if low and rng.random() < .7 else rng.choice(('Rock','Pale rock','Pale rock','Grey stone')))


def slab(f, x, d, z, l, w, h, turn, rng, wet=False):
    """A slab broken from a bed of rock: a flat top, a rough edge and an undercut foot."""
    g = f.child(x,d,z,turn)
    n = rng.choice((5,6,7))
    turns = [2*pi*(i+rng.uniform(-.26,.26))/n for i in range(n)]
    wide = [rng.uniform(.8,1.12) for _ in turns]
    tilt = rng.uniform(-.04,.04), rng.uniform(-.03,.05)
    points = [(.5*l*k*q*cos(a),.5*w*k*q*sin(a),z+tilt[0]*l*cos(a)+tilt[1]*w*sin(a)) for k,z in ((.92,-.3*h),(1.,.7*h),(.94,h)) for a,q in zip(turns,wide)]
    side, top = ('Wet rock',rng.choice(('Rock','Wet rock'))) if wet else (rng.choice(('Rock','Rock','Pale rock')),rng.choice(('Pale rock','Pale rock','Rock')))
    g.shape(points,[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in (0,1) for i in range(n)],side)
    g.face(points[2*n:],top)


def moles(rng):
    """The two curved moles that close the harbour like a shell: paved, with stones on the outside, lamps, and a light on each head."""
    f, g = Frame('Road bed'), Frame('Μώλοι')
    for k,(mole,red) in enumerate(((west_mole,True),(east_mole,False))):
        inner, outer = [p for p,_ in mole], [q for _,q in mole]
        for (a,b),(c,e) in zip(mole,mole[1:]):
            loop = [(*a,0.),(*b,0.),(*e,0.),(*c,0.)]
            f.face(loop if k == 0 else loop[::-1],'Pale paving')
        # The head is a round of masonry.
        (a,b),(c,e) = mole[-1]
        x, d = (a+c)*.5, (b+e)*.5
        head = Frame('Μώλοι • ακρομώλια',x,d)
        lathe(head,[(sea-.5,.95),(-.1,.88),(-.1,.94),(.024,.94)],'Quay stone',20)
        head.face([(.8*cos(2*pi*i/20),.8*sin(2*pi*i/20),.03) for i in range(20)],'Pale paving')
        for line,flip in ((inner,k == 0),(outer,k == 1)):
            quay_wall(g,line[::-1] if flip else line,sea-.5,'Quay stone')
        armour('Μώλοι • ογκόλιθοι',(outer if k == 0 else outer[::-1]),rng)
        around = [(x+.86*cos(t),d+.86*sin(t)) for t in np.linspace(radians(205. if k == 0 else 185.),radians(355. if k == 0 else 335.),16).tolist()]
        armour('Μώλοι • ογκόλιθοι',around,rng,.8)
        light_tower(Frame('Φανάρια λιμανιού',x,d,.03),red)


def light_tower(f, red):
    """A small round tower with a gallery and a lantern in the colour of its side of the entrance."""
    tone = 'Red' if red else 'Green'
    lathe(f,[(0.,.3),(.1,.29),(.12,.2),(.5,.165)],'White paint',14)
    lathe(f,[(.5,.166),(.72,.146)],tone,14)
    lathe(f,[(.72,.146),(.95,.128),(.96,.2),(1.02,.2)],'White paint',14)
    lathe(f,[(1.02,.085),(1.22,.085)],'Red light' if red else 'Green light',10)
    for i in range(8):
        a = 2*pi*i/8
        f.tube((.18*cos(a),.18*sin(a),1.02),(.18*cos(a),.18*sin(a),1.13),.007,'White paint',n=4)
        b = 2*pi*(i+1)/8
        f.tube((.18*cos(a),.18*sin(a),1.13),(.18*cos(b),.18*sin(b),1.13),.007,'White paint',n=4)
    lathe(f,[(1.22,.12),(1.26,.12),(1.35,.03),(1.4,.012)],tone,12)
    f.box(0.,-.195,.2,.13,.03,.3,'Door')


def lamp_post(f, h=1.05, lit=True, watt=8., arms=1):
    """A slim modern lamp of the new promenade: a square post with a flat head."""
    f.box(0.,0.,.03,.09,.09,.06,'Iron')
    f.box(0.,0.,h*.5,.024,.028,h,'Iron')
    for s in ((-1,1) if arms == 2 else (-1,)):
        f.box(0.,s*.11,h,.05,.22,.022,'Iron')
        f.box(0.,s*.15,h-.017,.04,.12,.014,'Lamp glow')
    if lit:
        f.light('Lamps',(0.,-.13,h-.06),watt,.11,'ffc98a')


# --- Houses ----------------------------------------------------------------------------------

shutters = ('Blue shutter','Green shutter','Green shutter','Brown shutter','Brown shutter','White paint','Zinc')
decks = ('Tile floor','Pale tile floor','Pale tile floor','Terrazzo','Terrazzo','Roof felt','Limewash')
stairs = [(.512,5.35,9.2,.56), (.548,5.95,10.7,.42), (.466,5.95,10.2,.42)]        # the flights up the hill: share of the quay, first and last radius, width


def window(g, u, z, w, h, rng, trim, shutter, fine=True):
    """A tall window in a moulded frame with louvred shutters."""
    if not fine:
        panel(g,u,-.011,z+h*.5,w+.07,h+.07,trim)
        panel(g,u,-.018,z+h*.5,w*.88,h*.92,pane(rng))
        return
    g.box(u,-.008,z+h*.5,w+.1,.036,h+.1,trim)
    panel(g,u,-.029,z+h*.5,w,h,'White paint')
    glass, state = pane(rng), rng.random()
    if state < .25:
        for s in (-1,1):                                                    # closed, with a line of light between them
            panel(g,u+s*w*.245,-.034,z+h*.5,w*.44,h*.94,shutter)
    else:
        for s in (-1,1):
            panel(g,u+s*w*.235,-.033,z+h*.5,w*.4,h*.94,glass)
            if state < .7:
                g.box(u+s*w*.74,-.036,z+h*.5,w*.42,.022,h*.98,shutter)


def rail(g, u, z, w, deep, mat='Iron', side=True):
    """Iron railings round a balcony."""
    g.box(u,-deep,z+.23,w,.018,.018,mat)
    n = max(3,round(w/.1))
    for i in range(n+1):
        panel(g,u+w*(i/n-.5),-deep,z+.115,.012,.23,mat)
    if side:
        for s in (-1,1):
            g.box(u+s*w*.5,-deep*.5,z+.23,.016,deep,.016,mat)


def balcony(g, u, z, w, rng, flowers=True, deep=.2):
    g.box(u,-deep*.5-.01,z-.025,w,deep+.04,.05,'Marble')
    rail(g,u,z,w,deep)
    if flowers:
        h = g.child(name='Terrace flowers • μπαλκόνια')
        for _ in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.4,.4),-deep-.01,z+.19,.06,.05,.06,rng.choice(('Leaf 4','Blossom 0','Blossom 1','Leaf 3','Blossom 3')),rng,n=5,bands=2)


def awning(g, u, z, w, tone, deep=.3, plain=False):
    """Striped cloth, or one colour with a pale hem where a whole row of stripes would look like lettering."""
    n = 1 if plain else max(3,round(w/.1))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        g.face([(a,-deep,z-.15),(b,-deep,z-.15),(b,-.02,z),(a,-.02,z)],tone if plain or i%2 else 'White paint')
        g.face([(a,-deep,z-.21),(b,-deep,z-.21),(b,-deep,z-.15),(a,-deep,z-.15)],'Straw' if plain else tone if i%2 else 'White paint')


def front(f, a, b, foot, eaves, floors, rng, style, k, near, block):
    """Doors, windows and balconies on the part of a wall that the camera sees. A metre here is k metres."""
    look = facing(a,b)
    if look < .13:
        return
    g, w = wall_frame(f,a,b,foot)
    g, w, high = shrunk(g,k), w/k, (eaves-foot)/k
    if w < .5 or high < .4:
        return
    step, fine = (high-.06)/floors, near and look > .3
    bays = max(1,int(w/(.56 if look > .3 else .85)))
    trim, shutter, cover = style
    n = hypot(b[0]-a[0],b[1]-a[1])
    ux, ud = (b[0]-a[0])/n, (b[1]-a[1])/n
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    def seen(u, z):
        x, d = ox+k*(ux*u+ud*.18), od+k*(ud*u-ux*.18)
        return height_at(x,d) < foot+k*z and visible(x,d,foot+k*(z+.25))
    for j in range(floors):
        z = step*j
        if block and j and look > .3 and seen(0.,z+.3):
            # A flat with a balcony along the whole front, glass doors behind it and one awning over all of it.
            wide = w-.1 if w < 1.7 else w-.24
            g.box(0.,-.17,z-.02,wide,.34,.05,'Limewash')
            if block == 'solid':
                g.box(0.,-.335,z+.1,wide,.025,.2,trim)
            else:
                rail(g,0.,z,wide,.33,'White paint' if block == 'white' else 'Iron',near)
            for i in range(bays):
                u = w*((i+.5)/bays-.5)
                panel(g,u,-.012,z+.24,.36,.44,'White paint')
                for s in (-1,1):
                    panel(g,u+s*.085,-.02,z+.24,.15,.4,pane(rng))
            if cover and rng.random() < .72:
                part = rng.choice((1.,1.,.5))
                awning(g,wide*(.5-.5*part)*rng.choice((-1,1)),z+step-.08,wide*part-.04,cover,.4,True)
            if near and rng.random() < .5:
                h = g.child(name='Terrace flowers • μπαλκόνια')
                for i in range(rng.randint(2,4)):
                    h.lump(wide*rng.uniform(-.45,.45),-.31,z+.17,.07,.06,.08,rng.choice(('Leaf 4','Leaf 2','Blossom 0','Leaf 3','Olive 3')),rng,n=5,bands=2)
            continue
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not seen(u,z+.3):
                continue
            if not j:
                e = rng.random()
                if e < .3 and fine:
                    arch(g.child(u,0.,.0),.3,.34,.12,.045,trim,rng.choice(('Door',shutter,'Blue door',panes[4],panes[3])),n=6)
                elif e < .75:
                    g.box(u,-.006,.26,.36,.034,.52,trim)
                    panel(g,u,-.034,.24,.28,.46,rng.choice(('Door','Blue door',panes[4],panes[5],panes[3],shutter)))
                else:
                    window(g,u,.16,.2,.28,rng,trim,shutter,fine)
            elif fine and rng.random() < .4:
                window(g,u,z+.04,.21,.4,rng,trim,shutter)
                balcony(g,u,z+.03,min(.5,w/bays*.88),rng,rng.random() < .4)
                if cover and rng.random() < .5:
                    awning(g,u,z+.57,min(.5,w/bays*.88)+.05,cover,.27)
            else:
                window(g,u,z+.15,.2,.3,rng,trim,shutter,fine)
        if fine and j:
            g.box(0.,-.012,z-.015,w,.035,.035,trim)
    if fine and not block:
        g.box(0.,-.04,high-.03,w,.1,.055,trim)


def terrace(f, loop, z, h, wall_mat, floor_mat, rise=.17, edge_=.075):
    """A flat-roofed block. Its parapet hides a paved terrace. Returns the outline of the terrace."""
    inner = inset(loop,edge_)
    if len(inner) != len(loop):
        prism(f,loop,z,h,wall_mat,floor_mat)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rise),(*a,h+rise)],wall_mat)
        f.face([(*a,h+rise),(*b,h+rise),(*e,h+rise),(*c,h+rise)],'Trim')
        f.face([(*e,h),(*c,h),(*c,h+rise),(*e,h+rise)],wall_mat)
    f.face([(*p,h) for p in inner],floor_mat)
    return inner


def roof_life(f, room, z, rng, k, near):
    """What stands on the flat roofs: washing, tanks, aerials, awnings, chairs and pots."""
    room = inset(room,.2*k)
    if len(room) < 3 or area(room) < .25*k*k:
        return
    xs, ds = [p[0] for p in room], [p[1] for p in room]
    taken = []
    def place(r):
        r *= k
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if within(room,x,d) and height_at(x,d) < z+.3 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return shrunk(f.child(x,d,z,rng.uniform(-24.,24.)),k)
    large = area(room)/k**2
    for chance,r,draw in (
            (.3*(large > .9),.5,lambda g: washing(g,rng.uniform(.8,1.2),rng)),
            (.34*(large > 1.3 and near),.5,lambda g: pergola(g,.8,.66,rng,rng.random() < .55)),
            (.2*(large > 1.2),.3,lambda g: skylight(g,.5,.4)),
            (.3*near,.34,lambda g: parasol(g,.34,rng.choice(('White paint','Blue','Turquoise','Yellow','White paint')))),
            (.3,.17,lambda g: water_tank(g,rng)),
            (.4,.1,lambda g: aerial(g)),
            (.3,.12,lambda g: dish(g)),
            (.7,.3,lambda g: heater(g)),
            (.3,.3,lambda g: heater(g))):
        if rng.random() < chance:
            g = place(r)
            if g:
                draw(g)
    if near:
        for _ in range(rng.choice((0,1,2,3,4))):
            g = place(.09)
            if g:
                pot(g,.06,rng)


def house(f, plot_, eaves, floors, rng, tone, k, near=True, kind='flat', tile=None):
    """One house: a painted front with balconies below a lived-in terrace or a tiled roof."""
    x, d = middle(plot_)
    low = min(terrain(*p) for p in plot_)-.15
    block = rng.choice(('solid','white','iron')) if kind == 'block' else ''
    style = rng.choice(('Trim','Trim','Pale stone','White paint')), rng.choice(shutters), rng.choice(('Green','Blue','Orange','Straw','Straw','Trim','Yellow','Sky blue',None))
    lines = sides(plot_)
    slope = rng.uniform(.34,.42)
    if kind != 'tiled':
        deck = terrace(f,plot_,low,eaves,tone,rng.choice(decks),.17*k,.075*k)
    else:
        gables = {1,3} if rng.random() < .3 and len(plot_) == 4 else set()
        rising = [i for i in range(len(plot_)) if i not in gables]
        for i,(a,b) in enumerate(zip(plot_,plot_[1:]+plot_[:1])):
            crest = [(p,q,eaves+slope*h) for p,q,h in gable_breaks(lines,rising,a,b)] if i in gables else []
            f.face([(*a,low),(*b,low),(*b,eaves),*reversed(crest),(*a,eaves)],tone)
        tiled_roof(f,plot_,eaves,slope,gables,tile or rng.choice(tiles),(.09+.005*(round(31*x+17*d)%7))*k)
    for i,(a,b) in enumerate(zip(plot_,plot_[1:]+plot_[:1])):
        u, v, _ = lines[i]
        mx, md = (a[0]+b[0])*.5-u*.1, (a[1]+b[1])*.5-v*.1
        foot = max(low,min(terrain(mx,md),eaves-.3))
        storeys = max(1,min(floors,round((eaves-foot)/(.56*k))))
        front(f,a,b,foot,eaves,storeys,rng,style,k,near,block if i == 0 else '')
    if kind == 'tiled':
        ridge = eaves+slope*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
        if rng.random() < .75:
            px, pd = x+rng.uniform(-.3,.3)*k, d+rng.uniform(-.3,.3)*k
            if within(plot_,px,pd,.25*k):
                g = shrunk(f.child(px,pd,ridge),k)
                g.box(0.,0.,.03,.18,.16,.5,rng.choice(('Limewash','Limewash','Tile floor')))
                g.box(0.,0.,.3,.24,.22,.05,'Trim')
                g.box(0.,0.,.36,.11,.1,.08,'Clay')
        return
    if not deck:
        return
    if rng.random() < .5 and area(deck) > 1.3*k*k:
        # The stairs end in a small room on the roof.
        part = tidy(inset(halve(deck,rng)[rng.randrange(2)],.012))
        if part and area(part) > .4*k*k:
            rise = eaves+rng.uniform(.46,.56)*k
            mark(part,rise)
            upper = terrace(f,part,eaves,rise,rng.choice((tone,'Limewash','Limewash')),rng.choice(('Tile floor','Terrazzo','Pale tile floor')),.07*k,.05*k)
            for a,b in zip(part,part[1:]+part[:1]):
                if facing(a,b) > .35 and height_at((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.15:
                    g, w = wall_frame(f,a,b,eaves)
                    g, w = shrunk(g,k), w/k
                    if w > .5:
                        panel(g,-w*.2,-.008,.21,.17,.38,rng.choice((style[1],'Door',pane(rng,True))))
                        if w > .9:
                            window(g,w*.22,.17,.2,.2,rng,'Trim',style[1],False)
            if upper and rng.random() < .4:
                roof_life(f,upper,rise,rng,k,False)
    roof_life(f,deck,eaves,rng,k,near)


taken_plots = []


def reserve(loop):
    """Keep a plot free of houses."""
    taken_plots.append(loop)


def crowded(loop):
    """Whether a plot touches a reserved one."""
    points = loop+[middle(loop)]+[((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in zip(loop,loop[1:]+loop[:1])]
    return any(encloses(r,*p) for r in taken_plots for p in points)


def ground_for_houses(x, d):
    """Whether a house may stand here."""
    if (d > port_edge-1.7 and x < port_end+.3) or (x < -8.4 and d < -4.4) or d > 25.5 or x < -27. or (d > 11. and x > 10.4) or (d < -5.5 and x > 0.) or not encloses(mainland,x,d) or encloses(oval,x,d):
        return False
    return distance(west_line,x,d) > (2.6 if x < -17. else 1.1) and distance(marina_line,x,d) > 3.1 and distance(east_line,x,d) > 1. and (abs(x-theatre_at[0]) > 2.35 or d < 17.45) and hypot(x-chapel_at[0],d-chapel_at[1]) > 1.45 and not (x > 13.2 and d < 17.)


def ceiling(x, d):
    """The highest roof that keeps the port on the left, the theatre and the sky free."""
    u, _ = lens.see(x,d,1.)
    return lens.at(0.,interpolate([(-30.,.463),(-5.4,.463),(-2.4,.392),(-.9,.392),(-.6,.405),(3.4,.405),(3.7,.39),(5.8,.39),(9.,.428),(30.,.44)],u),d)[1]


def inland(line):
    """Places r metres behind a line along the coast, s metres from its left end: x, d and the bearing of the line."""
    fine = curve(line,.1)
    x, d, h = np.array(fine).T
    at = .1*np.arange(x.size)
    def spot(s, r=0.):
        a = float(np.interp(s,at,h))
        return float(np.interp(s,at,x))-r*sin(a), float(np.interp(s,at,d))+r*cos(a), degrees(a)
    return spot, float(at[-1])


def row_of_houses(guide, long, r, mine, flights_, rng):
    """One row of plots along a guide line, wall to wall, with their roofs below the ceiling. Marks what they hide."""
    out = []
    deep = 1.24*size(0.,guide(.5*long,r)[1])*rng.uniform(.95,1.05)
    s = 0.
    while s < long:
        x, d, _ = guide(s,r+.5*deep)
        if not mine(x,d) or not ground_for_houses(x,d) or not in_frame(x,d,2.,.6):
            s += .12
            continue
        k = size(x,d)
        old = hypot(x-chapel_at[0],d-chapel_at[1]) < 3.8                                # the old mansions round the Prophet Elias
        kind = rng.choices(('flat','block','tiled'),(1.,.0,3.) if old else (5.,3.2,2.))[0]
        wide = k*{'flat':rng.uniform(1.15,1.85),'block':rng.uniform(1.5,2.1),'tiled':rng.uniform(1.3,1.9)}[kind]
        a, e = guide(s,r), s
        while e < long and hypot(guide(e,r)[0]-a[0],guide(e,r)[1]-a[1]) < wide:
            e += .03
        gap = [(q,.5*w*(e-s)/wide+.03) for q,w in flights_]                      # stop at a flight of stairs
        hit = next(((q,h) for q,h in gap if s < q+h and e > q-h),None)
        if hit:
            if s < hit[0]-hit[1]-.55*(e-s):
                e = hit[0]-hit[1]
            else:
                s = max(s+.05,hit[0]+hit[1])
                continue
        back = r+deep*rng.uniform(.88,1.)
        loop = [guide(s,r+rng.choice((0.,0.,.08)))[:2],guide(e-.012,r+rng.choice((0.,0.,.08)))[:2],guide(e-.012,back)[:2],guide(s,back)[:2]]
        edges = [((p[0]+q[0])*.5,(p[1]+q[1])*.5) for p,q in zip(loop,loop[1:]+loop[:1])]
        if not all(ground_for_houses(*p) for p in loop) or crowded(loop) or any(height_at(*inner) > terrain(*inner)+.35 for inner in [middle(loop)]+[(.8*p[0]+.2*middle(loop)[0],.8*p[1]+.2*middle(loop)[1]) for p in loop+edges]):
            s += .2
            continue
        foot, behind = terrain(*edges[0]), terrain(*edges[2])
        floors = rng.choice({'flat':(1,2,2,2,3),'block':(3,3,4),'tiled':(1,2,2)}[kind])
        top = ceiling(*middle(loop))
        while floors > 1 and foot+floors*.58*k > top:
            floors -= 1
        eaves = max(foot+floors*.58*k*rng.uniform(.97,1.05),behind+.3*k)
        if eaves < top+.25 and (visible(*middle(loop),eaves+.1) or visible(*loop[0],eaves) or visible(*loop[1],eaves)):
            out.append((loop,eaves,floors,k,kind))
            mark(loop,eaves+.1*k)
        s = e
    return out, deep


def hillside(rng):
    """The houses of Kastella: rings round the harbour that climb the hill like the seats of a theatre, and rows above the bay on the left."""
    on_ring = lambda x,d: atan2((d-cd)/rd,(x-cx)/rx) < radians(153.) and (d > cd or x > 0.)
    lots_ = []
    r = houses_+1.02
    while r < 21.:
        row, deep = row_of_houses(edge,quay,r,on_ring,[(share*quay,w) for share,_,_,w in stairs],rng)
        lots_.append(row)
        r += deep+rng.uniform(.3,.42)*size(0.,edge(.52*quay,r)[1])
    guide, long = inland([(-31.,-2.),(-26.,-1.4),(-22.,-.5),(-18.6,-.8),(-15.4,-2.5),(-12.4,-3.4),(-10.4,-3.2)])
    r = 0.
    while r < 13.:
        row, deep = row_of_houses(guide,long,r,lambda x,d: not on_ring(x,d) and distance(oval,x,d) > houses_+1.6,[],rng)
        lots_.append(row)
        r += deep+rng.uniform(.4,.6)
    last = None
    for i,row in enumerate(lots_):
        f = Frame('Καστέλλα • %d'%(1+i//2))
        for loop,eaves,floors,k,kind in row:
            last = tone = rng.choice([t for t in white+white+warm if t != last])
            house(f,loop,eaves,floors,rng,tone,k,loop[0][1] < (19. if abs(lens.see(*middle(loop),eaves)[0]) < 11.5 else 6.),kind)
    print('HOUSES',sum(map(len,lots_)))


def flights(rng):
    """The stairs between the rings of houses, with a rail in the middle, lamps and pots."""
    f = Frame('Σκαλιά της Καστέλλας')
    for n,(share,r0,r1,w) in enumerate(stairs):
        r, z = r0, None
        steps = round((r1-r0)/.085)
        for i in range(steps):
            r = r0+(r1-r0)*i/steps
            x, d, turn = edge(share*quay,r)
            z = terrain(x,d)+.05
            g = f.child(x,d,z,turn)
            wide = (r1-r0)/steps
            up = max(.03,terrain(*edge(share*quay,r+wide)[:2])-terrain(x,d)+.01)
            g.box(0.,wide*.5,-.5*up,w,wide*1.02,up+.03,'Pale stone' if i%2 else 'Stone')
            if i%8 == 4:
                for s in (-1,1):
                    pot(shrunk(g.child(s*(w*.5-.05),wide*.5,.015),.8),.06,rng)
        for a in np.arange(r0+.2,r1-.4,.9).tolist():
            p, q = [(*edge(share*quay,t)[:2],terrain(*edge(share*quay,t)[:2])) for t in (a,a+.9)]
            f.tube((p[0],p[1],p[2]+.05),(p[0],p[1],p[2]+.36),.012,'Iron',n=4)
            f.tube((p[0],p[1],p[2]+.35),(q[0],q[1],q[2]+.35),.012,'Iron',n=4)
        for i,t in enumerate(np.arange(r0+.6,r1,1.5).tolist()):
            x, d, turn = edge(share*quay+(.5*w-.04)/(1.+t/5.)*(1 if i%2 else -1),t)
            street_lamp(shrunk(f.child(x,d,terrain(x,d)+.04,turn),size(x,d)),.9,1,lit=n == 0 and i%2 == 0,watt=3.2)


# --- The ring of restaurants -----------------------------------------------------------------

def table(f, rng, cloth, chair, seats=4):
    """A laid table with taverna chairs."""
    f.box(0.,0.,.155,.2,.2,.015,cloth)
    f.box(0.,0.,.075,.03,.03,.15,'Timber')
    turn = rng.uniform(-8.,8.)
    for i in range(seats):
        g = f.child(0.,0.,0.,turn+90.*i+180.*(seats == 2)*(i == 1)-90.*(seats == 2)*(i == 1))
        g.box(0.,-.17,.09,.085,.08,.012,'Straw')
        g.box(0.,-.21,.12,.085,.012,.14,chair)
        g.box(0.,-.17,.042,.075,.07,.085,chair)
    if rng.random() < .4:
        f.lump(.03,.02,.18,.016,.016,.03,'Lamp glow',n=5,bands=2)


def bulbs(f, a, b, sag, n):
    """A string of bulbs between two points."""
    at = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-sag*4.*t*(1.-t)) for t in np.linspace(0.,1.,n+1).tolist()]
    f.line(at,.0045,'Iron',n=3)
    for x,d,z in at[1:-1]:
        f.lump(x,d,z-.02,.013,.013,.017,'Bulb',n=5,bands=2)


def restaurants(rng):
    """Low houses round the harbour, one restaurant beside the other, with covered tables between them and the walk."""
    h, t = Frame('Μικρολίμανο • ταβέρνες'), Frame('Μικρολίμανο • τραπέζια')
    s, i = .95, 0
    fronts = []
    end = quay-.9
    while s < end-.6:
        x, d, _ = edge(s,tables_)
        w = rng.uniform(1.35,2.05)
        e = s
        while e < end and hypot(edge(e,tables_)[0]-x,edge(e,tables_)[1]-d) < w:
            e += .02
        gap = [(share*quay,.5*wide/(1.+tables_/5.)+.02) for share,r0,_,wide in stairs if r0 < 5.5]
        hit = next(((q,g) for q,g in gap if s < q+g and e > q-g),None)
        if hit:
            if s < hit[0]-hit[1]-.35:
                e = hit[0]-hit[1]
            else:
                s = hit[0]+hit[1]
                continue
        fronts.append((s,e))
        s = e
    plots = []
    for i,(s,e) in enumerate(fronts):
        floors = (1,2,1,2,2,1,1,2)[i%8]
        loop = plot(s,e-.01,tables_,houses_-.06*(i%3))
        eaves = floors*.62+(.05,.0,.09)[i%3]
        mark(loop,eaves+.12)
        plots.append((loop,eaves,floors))
    clothes = ('White paint','Greek blue','White paint','Trim','Blue','White paint','Sky blue')
    for i,((s,e),(loop,eaves,floors)) in enumerate(zip(fronts,plots)):
        tone = (white+white+warm)[(5*i+3)%(2*len(white)+len(warm))] if i%4 else 'Plaster snow'
        trim, cover, chair = ('Trim','White paint','Blue shutter')[i%3], clothes[i%7], ('Blue','Timber','Greek blue','White paint','Timber')[i%5]
        deck = terrace(h,loop,-.1,eaves,tone,rng.choice(decks),.15,.07)
        # The open front of the ground floor.
        g, w = wall_frame(h,loop[0],loop[1])
        if facing(loop[0],loop[1]) > .05:
            n = max(2,round(w/.5))
            g.box(0.,-.012,.57,w-.04,.05,.07,trim)
            for j in range(n):
                u = w*((j+.5)/n-.5)
                panel(g,u,-.008,.26,w/n*.94,.5,'White paint' if i%2 else 'Door')
                for q in (-1,1):
                    panel(g,u+q*w/n*.225,-.016,.26,w/n*.38,.44,panes[(4,5,3,5,4)[(i+j+(q > 0))%5]])
            if floors > 1:
                m = max(1,round(w/.6))
                if i%3 != 1:
                    g.box(0.,-.15,.645,w-.12,.3,.045,'Marble')
                    rail(g,0.,.665,w-.12,.29,'White paint' if i%2 else 'Iron')
                for j in range(m):
                    window(g,w*((j+.5)/m-.5),.72,.22,.38,rng,trim,shutters[(i+j//9)%7],True)
        for a,b in zip(loop[1:],loop[2:]+loop[:1]):
            front(h,a,b,0.,eaves,floors,rng,(trim,shutters[i%7],None),1.,abs(lens.see(*a,0.)[0]) < 13.,'')
        if deck:
            if i%3 == 0 and w > 1.45:
                # Tables on the roof below a timber frame with cloth.
                x, d = middle(deck)
                g2 = h.child(x,d,eaves,edge(.5*(s+e))[2])
                wide = w*.9
                for u in (-.45,0.,.45):
                    for v in (-.42,.42):
                        g2.box(u*wide,v,.24,.03,.03,.48,'Timber')
                    g2.box(u*wide,0.,.485,.035,.94,.035,'Timber')
                for v in np.linspace(-.42,.42,9).tolist():
                    g2.box(0.,v,.51,wide,.04,.015,'Straw')
                for u in (-.28,.08,.4):
                    table(g2.child(u*w*.8,rng.uniform(-.2,.2)),rng,'White paint',chair)
                bulbs(g2,(-.45*wide,-.44,.47),(.45*wide,-.44,.47),.03,max(4,round(wide/.16)))
            else:
                roof_life(h,deck,eaves,rng,1.,True)
        # The cloth over the tables, on posts at the edge of the walk.
        a, b = edge(s,walk_+.12)[:2], edge(e-.01,walk_+.12)[:2]
        z0, z1 = .5+.02*(i%2), .62+.02*(i%2)
        strips = 1 if i%3 else max(4,round(w/.17))
        for j in range(strips):
            p, q = j/strips, (j+1)/strips
            mix = lambda m,n,v: (m[0]+(n[0]-m[0])*v,m[1]+(n[1]-m[1])*v)
            tone2 = cover if strips == 1 or j%2 else ('White paint' if cover != 'White paint' else 'Greek blue')
            c = [mix(a,b,p+.012*(j == 0)),mix(a,b,q-.012*(j == strips-1)),mix(loop[0],loop[1],q-.012*(j == strips-1)),mix(loop[0],loop[1],p+.012*(j == 0))]
            t.face([(*c[0],z0),(*c[1],z0),(*c[2],z1),(*c[3],z1)],tone2)
            t.face([(*c[0],z0-.075),(*c[1],z0-.075),(*c[1],z0),(*c[0],z0)],tone2)
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.8))
        for j in range(n+1):
            v = .02+.96*j/n
            x, d = a[0]+(b[0]-a[0])*v, a[1]+(b[1]-a[1])*v
            t.tube((x,d,0.),(x,d,z0),.014,'White paint',n=5)
        x, d, turn = edge(.5*(s+e),walk_+.1)
        line = t.child(x,d,0.,turn)
        wide = hypot(b[0]-a[0],b[1]-a[1])
        bulbs(line,(-.48*wide,-.03,z0-.06),(.48*wide,-.03,z0-.06),.045,max(4,round(wide/.15)))
        # Planters between the restaurants, and the tables.
        g3 = t.child(*edge(s,walk_+.62)[:2],0.,edge(s)[2]+90.)
        g3.box(0.,0.,.07,.8,.09,.14,'Limewash' if i%2 else 'Clay')
        green_ = g3.child(name='Terrace flowers • ζαρντινιέρες')
        for u in (-.3,-.1,.1,.3):
            green_.lump(u,0.,.19,.1,.07,.08,rng.choice(('Leaf 3','Leaf 4','Olive 3','Blossom 0','Leaf 2')),rng,n=5,bands=2)
        for v in (.36,.82):
            m = max(1,int(edge_width(s,e,walk_+v)/.56))
            for j in range(m):
                x, d, turn = edge(s+(e-s)*(j+.5)/m,walk_+v+rng.uniform(-.03,.03))
                if rng.random() < .93:
                    g4 = t.child(x,d,0.,turn+rng.uniform(-6.,6.))
                    table(g4,rng,('White paint','White paint','Sky blue')[i%3],chair,4)
                    if rng.random() < .45:
                        diner(g4.child(0.,-.15,0.,180.),rng)
                    if rng.random() < .45:
                        diner(g4.child(0.,.15,0.,0.),rng)
        if i%2 == 0:
            x, d, turn = edge(.5*(s+e),walk_+.7)
            t.light('Ταβέρνες',(x,d,.46),8.,.24,'ffc07a')
    return fronts


def edge_width(s, e, r):
    a, b = edge(s,r), edge(e,r)
    return hypot(b[0]-a[0],b[1]-a[1])


def diner(f, rng):
    """Someone sitting at a table, facing -d."""
    clothes = rng.choice(('White paint','Blue','Red','Yellow','Sky blue','Green','Pink','Lavender','Navy','Orange'))
    f.tube((0.,0.,.1),(0.,-.01,.22),.032,clothes,.036,n=6)
    f.lump(0.,-.01,.26,.021,.023,.027,rng.choice(('Skin','Skin','Dark skin')),n=6,bands=2)
    f.tube((0.,0.,.268),(0.,0.,.29),.025,rng.choice(('Hair','Hair','Timber','Straw','White paint')),.014,n=6)
    for s in (-1,1):
        f.tube((s*.018,-.01,.11),(s*.02,-.09,.1),.014,rng.choice(('Navy','Door','Zinc')),n=4)


def promenade(rng):
    """What stands on the walk: slim lamps, benches, bollards, nets, crates, and octopus drying on a line."""
    f = Frame('Μικρολίμανο • περίπατος')
    n = round(quay/2.05)
    for i in range(n):
        s = quay*(i+.5)/n
        lamp_post(at_quay(f,s,1.51),1.12,i%2 == 0,9.,2)
        if i%2:
            bench(at_quay(f,s+.62,1.3),.52)
    for i in range(round(quay/1.1)):
        g = at_quay(f,(i+.5)*1.1,.13,.02)
        lathe(g,[(0.,.045),(.06,.036),(.07,.06),(.1,.06)],'Iron',7)
    nets = Frame('Μικρολίμανο • δίχτυα')
    for i in range(9):
        s = quay*(.64+.035*i)
        g = at_quay(nets,s,rng.uniform(.45,.75),.0)
        if i%3 < 2:
            for _ in range(3):
                nets_tone = rng.choice(('Net','Net','Orange','Turquoise'))
                g.lump(rng.uniform(-.2,.2),rng.uniform(-.1,.1),.05,rng.uniform(.14,.2),rng.uniform(.1,.15),.07,nets_tone,rng,n=8,bands=3)
            g.line([(-.26,0.,.05),(0.,.03,.13),(.24,-.02,.05)],.012,'Orange',n=4)
        else:
            for j in range(4):
                g.box(-.2+.14*(j%3),.1*(j//3),.05+.1*(j//3),.13,.1,.09,('Blue','White paint','Yellow')[j%3])
    # Octopus on a line by the restaurants of the fishermen's side.
    for share in (.655,.79):
        g = at_quay(nets,share*quay,1.85)
        for s in (-1,1):
            g.tube((s*.42,0.,0.),(s*.42,0.,.52),.014,'Timber',n=5)
        g.line([(-.42,0.,.5),(0.,0.,.475),(.42,0.,.5)],.005,'Rope',n=3)
        for i in range(6):
            x = -.34+.135*i
            g.lump(x,0.,.44,.022,.018,.03,'Octopus',n=6,bands=3)
            for a in range(5):
                c = 2*pi*a/5
                g.line([(x,0.,.42),(x+.03*cos(c),.02*sin(c),.36),(x+.022*cos(c),.02*sin(c),.27+.02*(a%2))],.006,'Octopus',n=3)


# --- The hill top, the club and the point ----------------------------------------------------

def cross(f, x, d, z, h, mat='Gold'):
    f.lump(x,d,z,.09*h,.09*h,.09*h,mat,n=6)
    f.box(x,d,z+.5*h,.07*h,.05*h,h,mat)
    f.box(x,d,z+.68*h,.5*h,.05*h,.07*h,mat)


def dome(f, r, z, h, mat, n=24):
    """A round dome over a drum."""
    lathe(f,[*((z+h*sin(a),r*cos(a)) for a in (0.,.2,.42,.65,.88,1.1,1.3,1.46)),(z+h,.02)],mat,n)


def chapel(f, roof, dome_mat, sill='Greek blue'):
    """A small Orthodox chapel: the entrance with its bell gable in the west (-d), the apse in the east."""
    W = 'Limewash'
    f.box(0.,.82,-.1,1.34,2.1,.24,'Pale stone')
    f.box(0.,-.34,-.13,.9,.3,.14,'Stone')
    loop = rectangle(1.02,1.7,0.,.85)
    prism(f,loop,0.,.8,W)
    # The nave under a gabled roof, crossed by a short transept below the dome.
    for s in (-1,1):
        f.face([(s*.6,-.06,.765),(s*.6,1.76,.765),(0.,1.76,1.09),(0.,-.06,1.09)][::s],roof)
        f.face([(s*.6,-.06,.725),(s*.6,1.76,.725),(s*.6,1.76,.765),(s*.6,-.06,.765)][::s],'Trim')
        f.face([(s*.6,-.06,.725),(0.,-.06,1.05),(0.,-.06,1.09),(s*.6,-.06,.765)][::-s],'Trim')
    f.face([(-.51,0.,.8),(.51,0.,.8),(0.,0.,1.06)],W)
    f.face([(.51,1.7,.8),(-.51,1.7,.8),(0.,1.7,1.06)],W)
    lathe(f.child(0.,.95),[(.78,.37),(1.12,.37),(1.12,.335),(1.36,.335),(1.38,.385),(1.43,.385)],W,16)
    dome(f.child(0.,.95),.36,1.43,.34,dome_mat,20)
    cross(f,0.,.95,1.78,.27)
    for i in range(8):
        g = f.child(0.,.95,0.,45.*i+22.5)
        g.box(0.,-.327,1.235,.07,.03,.17,'Glass')
    # The apse with its own low roof.
    a = f.child(0.,1.7)
    ring_ = [(.34*cos(t),.34*sin(t)) for t in np.linspace(0.,pi,9).tolist()]
    for p,q in zip(ring_,ring_[1:]):
        a.face([(*p,0.),(*q,0.),(*q,.62),(*p,.62)],W)
        a.face([(p[0]*1.12,p[1]*1.12,.61),(q[0]*1.12,q[1]*1.12,.61),(0.,0.,.8)],roof)
    a.box(0.,.335,.36,.06,.03,.2,'Glass')
    # Door, windows and the bell gable.
    arch(f,.3,.36,.13,.05,'Marble',sill,n=8)
    for s in (-1,1):
        g = f.child(s*.51,.85,0.,90.*s)
        for u in (-.5,0.,.5):
            arch(g.child(u,0.,.3),.12,.16,.06,.022,'Marble',panes[4],n=6)
    loop = [(-.3,.0),(.3,.0),(.3,.3),(.17,.36),(.1,.46),(0.,.5),(-.1,.46),(-.17,.36),(-.3,.3)]
    b = f.child(0.,.02,.98)
    b.prism(loop,0.,.12,W)
    for s in (-1,1):
        arch(b.child(s*.13,0.,.06),.13,.12,.065,.015,'Marble','Shade',n=6)
        lathe(b.child(s*.13,-.02,.1),[(0.,.045),(.035,.036),(.08,.022),(.1,.01)],'Gold',8)
    cross(b,0.,.06,.5,.2,'Iron')


def open_air_theatre(rng):
    """The theatre on top of Kastella: a fan of stone benches that looks out over the harbour, with an audience in the evening."""
    f = Frame('Βεάκειο Θέατρο',*theatre_at,stage)
    n, inner, outer = 9, .66, 2.02
    rise = (top_level-stage)/n
    arc = lambda r,k: [(r*cos(t),r*sin(t)) for t in np.linspace(radians(4.),radians(176.),k).tolist()]
    f.face([(x,d,.012) for x,d in arc(.7,25)],'Pale paving')
    for i in range(n):
        r0, r1, z = inner+(outer-inner)*i/n, inner+(outer-inner)*(i+1)/n, rise*(i+1)
        a, b, m = arc(r0,27), arc(r1,27), arc(r0+.45*(r1-r0),27)
        for j in range(26):
            f.face([(*a[j+1],z-rise),(*a[j],z-rise),(*a[j],z),(*a[j+1],z)],'Theatre stone')
            f.face([(*a[j],z),(*m[j],z),(*m[j+1],z),(*a[j+1],z)][::-1],'Marble')
            f.face([(*m[j],z),(*b[j],z),(*b[j+1],z),(*m[j+1],z)][::-1],'Stone')
        for t in (4.,47.,90.,133.,176.):                                      # the gangways
            g = f.child(0.,0.,0.,t-90.)
            g.box(0.,.5*(r0+r1),z+.004,.09,r1-r0,.02,'Grey stone')
    back = arc(outer,27)
    for p,q in zip(back,back[1:]):
        f.face([(*p,top_level-stage),(*q,top_level-stage),(*q,top_level-stage+.14),(*p,top_level-stage+.14)][::-1],'Stone')
        p2, q2 = [(1.045*x,1.045*d) for x,d in (p,q)]
        f.face([(*p,top_level-stage+.14),(*q,top_level-stage+.14),(*q2,top_level-stage+.14),(*p2,top_level-stage+.14)][::-1],'Pale stone')
        f.face([(*p2,-.4),(*q2,-.4),(*q2,top_level-stage+.14),(*p2,top_level-stage+.14)],'Stone')
    # The stage on the near side, its wings and the light masts.
    f.box(0.,-.42,.045,2.3,.62,.15,'Planks')
    f.box(0.,-.735,-.02,2.34,.03,.24,'Timber')
    for s in (-1,1):
        f.box(s*1.32,-.36,.2,.3,.5,.62,'Plaster chalk')
        f.box(s*1.32,-.36,.53,.35,.55,.05,'Trim')
        for u,v in ((1.62,.35),(2.12,1.25)):
            f.tube((s*u,v,0.),(s*u,v,1.22),.022,'Iron',.014,n=5)
            f.box(s*u,v-.03,1.2,.2,.05,.09,'Bulb')
        f.light('Βεάκειο Θέατρο',(s*1.6,.1,1.15),13.,.16,'ffd9a4',(0.,.9,.3))
    crowd_ = Frame('Βεάκειο Θέατρο • κοινό',*theatre_at,stage)
    for i in range(n):
        r = inner+(outer-inner)*(i+.24)/n
        for j in range(round(9+3.*i)):
            t = 8.+164.*(j+rng.uniform(.2,.8))/round(9+3.*i)
            if rng.random() < .62 and all(abs(t-g) > 3. for g in (47.,90.,133.)):
                g = crowd_.child(r*cos(radians(t)),r*sin(radians(t)),rise*(i+1),t-90.)
                g.tube((0.,0.,0.),(0.,0.,.075),.024,rng.choice(('White paint','Blue','Red','Yellow','Sky blue','Green','Pink','Navy','Orange')),.02,n=5)
                g.lump(0.,0.,.1,.017,.017,.021,rng.choice(('Skin','Skin','Dark skin')),n=5,bands=2)
    for x,d,a in ((-.42,-.4,10.),(-.12,-.5,-20.),(.3,-.42,30.),(.52,-.3,-40.)):
        person(crowd_.child(x,d,.12,a),rng,.2)


def hill_top(rng):
    """The Prophet Elias on its walled terrace beside the theatre."""
    x, d = chapel_at
    z = terrain(x,d)+.06
    g = Frame('Προφήτης Ηλίας • κήπος',x,d,z,8.)
    prism(g,rectangle(2.2,1.9,.1,.1),-1.1,0.,'Garden wall','Pale paving')
    for u,v,w,l in ((.1,-.8,2.2,.09),(-.955,.1,.09,1.7),(1.155,.1,.09,1.7)):
        g.box(u,v,.07,w,l,.16,'Garden wall')
        g.box(u,v,.16,w+.03,l+.03,.03,'Pale stone')
    f = shrunk(g.child(.32,.52,.06,207.,'Προφήτης Ηλίας'),.62)
    chapel(f,'Tiles pale','Tiles pale','Door')
    f.light('Προφήτης Ηλίας',(1.7,2.9,.5),12.,.2,'ffd49a',(.3,1.2,.9))
    f.light('Προφήτης Ηλίας',(1.9,.3,.5),8.,.2,'ffd49a',(.3,.8,.7))
    for u,v in ((-.75,-.6),(-.35,-.62),(.95,-.6)):
        pot(g.child(u,v),.055,rng)


def bathing_deck(f, w, l, high):
    """A timber deck on piles over the rocks."""
    n = round(l/.13)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),high-.02,w,l/n-.012,.035,'Planks')
    for s in (-1,1):
        f.box(s*w*.42,0.,high-.07,.05,l,.07,'Timber')
        for u in np.linspace(-.44,.44,max(2,round(l/.8))).tolist():
            f.tube((s*w*.42,u*l,sea-.35-f.origin.z),(s*w*.42,u*l,high-.05),.04,'Post',n=6)
        f.line([(s*w*.48,-.46*l,high+.3),(s*w*.48,.4*l,high+.3)],.012,'White paint',n=4)
        for u in np.linspace(-.46,.4,max(3,round(l/.5))).tolist():
            f.tube((s*w*.48,u*l,high),(s*w*.48,u*l,high+.3),.012,'White paint',n=4)


def yacht_club(rng):
    """The yacht club on its rock at the southern end of the harbour: a long white house of two storeys with a round salon, terraces and blue awnings."""
    x, d, turn = club_at
    f = Frame('Ναυτικός Όμιλος',x,d,1.3,turn)
    W, low, high = 'Plaster snow', .72, 1.36
    prism(f,rectangle(5.7,3.,0.,0.),-.75,.02,'Garden wall','Pale tile floor')
    # The ground floor with its long glazed front, and the smaller storey on it.
    loop = rectangle(4.9,1.75,.1,.45)
    terrace(f,loop,0.,low,W,'Pale tile floor',.1,.07)
    upper = rectangle(3.1,1.3,.55,.62)
    terrace(f,upper,low,high,W,'Terrazzo',.12,.07)
    for a,b,z0,z1,floor in ((loop[0],loop[1],0.,low,0),(upper[0],upper[1],low,high,1),(loop[1],loop[2],0.,low,0),(loop[3],loop[0],0.,low,0),(upper[1],upper[2],low,high,1),(upper[3],upper[0],low,high,1)):
        g, w = wall_frame(f,a,b,z0)
        n = max(1,round(w/.44))
        g.box(0.,-.02,z1-z0-.11,w-.06,.06,.06,'Trim')
        for i in range(n):
            u = w*((i+.5)/n-.5)
            g.box(u,-.008,.3,w/n*.86,.03,.5,'White paint')
            for s in (-1,1):
                panel(g,u+s*w/n*.21,-.026,.3,w/n*.36,.45,panes[(3,4,5,4,2,3,5)[(i+2*floor+(s > 0))%7]])
    # The round salon on the seaward corner.
    g = f.child(-2.35,-.42)
    lathe(g,[(0.,.78),(.1,.78),(.1,.74),(.16,.74)],W,24)
    lathe(g,[(.16,.715),(.58,.715)],'Glass',24)
    lathe(g,[(.58,.74),(.72,.74),(.72,.86),(.78,.86)],W,24)
    lathe(g,[(.78,.68),(.8,.68)],'Pale tile floor',24)
    for i in range(24):
        a = 2*pi*(i+.5)/24
        if sin(a) < .5:
            g.box(.725*cos(a),.725*sin(a),.37,.03,.03,.42,'White paint')
            g.tube((.82*cos(a),.82*sin(a),.78),(.82*cos(a),.82*sin(a),1.),.008,'White paint',n=3)
            b = 2*pi*(i+1.5)/24
            g.tube((.82*cos(a),.82*sin(a),1.),(.82*cos(b),.82*sin(b),1.),.009,'White paint',n=3)
    # The terrace over the sea with its awning, tables and rail.
    for i in range(9):
        u0, u1 = -1.35+3.9*i/9, -1.35+3.9*(i+1)/9
        tone = 'Greek blue' if i%2 else 'White paint'
        f.face([(u0,-1.32,.5),(u1,-1.32,.5),(u1,-.44,.64),(u0,-.44,.64)],tone)
        f.face([(u0,-1.32,.42),(u1,-1.32,.42),(u1,-1.32,.5),(u0,-1.32,.5)],tone)
    for u in (-1.33,.0,1.28,2.53):
        f.tube((u,-1.3,.02),(u,-1.3,.5),.018,'White paint',n=5)
    for i in range(6):
        table(f.child(-1.05+.68*i,-.86,.02),rng,'White paint','Blue')
        if i%2:
            diner(f.child(-1.05+.68*i,-.71,.02),rng)
    bulbs(f,(-1.33,-1.33,.44),(2.53,-1.33,.44),.04,20)
    for u in np.linspace(-2.8,2.8,23).tolist():
        f.tube((u,-1.44,.02),(u,-1.44,.3),.01,'White paint',n=4)
    for z in (.3,.17):
        f.tube((-2.8,-1.44,z),(2.8,-1.44,z),.01,'White paint',n=4)
    for i,(u,v) in enumerate(((-.75,-.05),(.0,.0),(-1.6,.3))):
        parasol(f.child(u if i < 2 else -1.5,(.2 if i < 2 else .5),low+.01),.34,'White paint',.46)
    mark([local(f,*p) for p in rectangle(5.1,2.2,0.,.3)],1.3+high)
    for u,v,w in ((-.6,-1.1,6.),(1.7,-1.1,6.),(-2.35,-1.6,5.)):
        f.light('Ναυτικός Όμιλος',(u,v,.44),w,.2,'ffcb8a')
    # The mast with its yard and gaff, and the flag.
    g = f.child(-2.55,1.15,0.)
    g.tube((0.,0.,-.1),(0.,0.,2.65),.03,'White paint',.016,n=7)
    g.tube((-.55,0.,1.75),(.55,0.,1.75),.013,'White paint',n=5)
    for s in (-1,1):
        g.tube((s*.55,0.,1.75),(0.,0.,2.5),.004,'Iron',n=3)
        g.tube((s*.55,0.,1.75),(s*.3,0.,0.),.004,'Iron',n=3)
    x, d = local(g,.03,0.)
    flag('Σημαία του Ναυτικού Ομίλου',x,d,1.3+2.05,.82,8.)
    # Steps down to the point, and the timber deck of the bathers.
    bathing_deck(Frame('Εξέδρα λουομένων',-10.1,-15.1,0.,14.),1.7,2.1,.06)
    a, b = local(f,2.2,-1.62), (-8.9,-12.75)
    k = Frame('Ναυτικός Όμιλος • σκαλιά')
    n = round(hypot(b[0]-a[0],b[1]-a[1])/.16)
    for i in range(n):
        t = i/(n-1.)
        px, pd = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        z = 1.28+(.32-1.28)*t
        k.child(px,pd,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))).box(0.,0.,-.1,.165,.52 if i%2 else .5,.22,'Pale stone' if i%2 else 'Stone')


def the_point(rng):
    """The chapel on the low point, whitewashed with a blue dome, and the rocks along the water."""
    x, d = point_at
    z = terrain(x,d)
    f = shrunk(Frame('Εκκλησάκι στην άκρη',x+.45,d+.55,z+.13,215.),.92)
    chapel(f,'Limewash','Greek blue')
    f.light('Εκκλησάκι',(1.7,2.5,.35),7.,.2,'ffd09a',(.3,1.2,.8))
    f.light('Εκκλησάκι',(2.1,.6,.35),6.,.2,'ffd09a',(.4,.9,.7))
    g = Frame('Βράχια')
    for p in walk(west_line,.42)+walk(east_line,.42)[:-9]:
        if not in_frame(*p[:2],0.,.8) or p[1] > -6.6 or beach_share(np.array(p[0]),np.array(p[1])) > .25:
            continue
        for _ in range(2):
            o = rng.uniform(-.35,.65)
            x, d = beside(p,o)
            slab(g,x,d,sea+rng.uniform(-.04,.08)+max(0.,.2-.3*o),rng.uniform(.55,1.2),rng.uniform(.4,.85),rng.uniform(.09,.2),degrees(p[2])+rng.uniform(-30.,30.),rng,o > .3)
    for x,d,r in skerries:
        n = max(6,round(17*r))
        for i in range(n):
            a, q = 2.39996*i, r*sqrt((i+.3)/n)
            low = q > .5*r
            slab(g,x+1.1*q*cos(a),d+.75*q*sin(a),sea+.02+.3*r*(1.-q/r),rng.uniform(.5,.9)*max(.45,r),rng.uniform(.35,.65)*max(.45,r),rng.uniform(.08,.17),rng.uniform(0.,180.),rng,low)
            if low:
                boulder(g,x+1.35*q*cos(a+.7),d+.9*q*sin(a+.7),sea-.02,rng.uniform(.1,.2),rng,rng.choice(('Wet rock','Rock')))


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
        blank = stripe%2
        if i < 10 and stripe < 5:
            blank = i in (4,5) or stripe == 2
        p.material_index = int(blank)
    cloth['breeze'] = 1.


# --- The bay of Faliro on the right ----------------------------------------------------------

def ribbon(f, line, r0, r1, z, mat, step=1):
    """A strip along a sampled line, from r0 to r1 metres on its left."""
    pts = line[::step]+([line[-1]] if (len(line)-1)%step else [])
    for p,q in zip(pts,pts[1:]):
        f.face([(*beside(a,-r),z) for a,r in ((p,r0),(q,r0),(q,r1),(p,r1))],mat)


def yacht_harbour(rng):
    """The marina of Neo Faliro: a breakwater of quarry stone, floating pontoons and yachts, and the quay below the coast road."""
    f = Frame('Μαρίνα')
    line = [p for p in curve(marina,.4) if p[0] < 27.]
    quay_wall(f,[p[:2] for p in line],sea-.5,'Quay stone')
    outer = [p for p in curve(breakwater,.4) if p[0] < 28.]
    g = Frame('Μαρίνα • ογκόλιθοι')
    for p in outer:
        for _ in range(6):
            o = rng.uniform(-.62,.62)
            x, d = beside(p,o)
            boulder(g,x+rng.uniform(-.1,.1),d,sea+.42*(1.-abs(o)/.62)+rng.uniform(-.05,.1),rng.uniform(.17,.33),rng,'Wet rock' if abs(o) > .5 and rng.random() < .6 else rng.choice(('Rock','Pale rock','Pale rock','Grey stone')))
    b = Frame('Μαρίνα • σκάφη')
    k = 0
    for i,(x,l) in enumerate(((15.1,4.6),(17.7,5.2),(20.4,5.5),(23.1,5.3),(25.8,5.))):
        d = float(np.interp(x,[p[0] for p in line],[p[1] for p in line]))
        g = f.child(x+.35,d-.5*l-.02,sea,9.)
        g.box(0.,0.,.1,.34,l,.1,'Planks')
        for j in range(5):
            for s in (-1,1):
                g.tube((s*.2,(j/4.-.5)*l*.94,-.2),(s*.2,(j/4.-.5)*l*.94,.5),.028,'White paint',n=6)
        for j in range(3):
            lamp_post(g.child(0.,(.35*j-.38)*l,.14,90.),.72,j == 1 and i in (0,2,3),3.)
        n = int(l/.68)
        for j in range(n):
            for s in (-1,1):
                k += 1
                size_ = rng.uniform(1.25,1.75)
                x0, d0 = local(g,s*(.24+.5*size_),l*((j+.5)/n-.5))
                h = b.child(x0,d0,sea+.012+.006*(k%3),9.+(0. if s > 0 else 180.)+rng.uniform(-3.,3.))
                if rng.random() < .24:
                    launch(h,size_*1.05,('Navy','Blue','Greek blue')[k%3])
                elif rng.random() < .92:
                    yacht(h,size_,('Blue','Navy','Red','Turquoise','White paint')[k%5],1. if k%2 else -1.,False)
    # The road along the shore with palms, lamps, cars and the tram.
    road = [p for p in curve(marina,.4) if p[0] < 28. and p[1] > -3.2]
    r = Frame('Road bed')
    ribbon(r,road,.1,.78,.012,'Pale paving',2)
    ribbon(r,road,.86,1.72,.014,'Asphalt',2)
    ribbon(r,road,1.8,2.66,.012,'Paving',2)
    f2 = Frame('Παραλιακή')
    for a,b_ in ((.78,.86),(1.72,1.8),(2.66,2.72)):
        ribbon(f2,road,a,b_,.04,'Pale stone',2)
    for o in (2.0,2.1,2.32,2.42):
        ribbon(f2,road,o,o+.022,.026,'Steel',1)
    for i,p in enumerate(road[2::2]):
        if i%2 == 0:
            q = beside(p,-1.285)
            f2.child(*q,.018,degrees(p[2])).box(0.,0.,0.,.26,.03,.006,'White paint')
    for i,p in enumerate(road[3::7]):
        x, d = beside(p,-.42)
        lamp_post(f2.child(x,d,.012,degrees(p[2])+180.),1.35,i%2 == 0,5.,1)
    for i,p in enumerate(road[6::5]):
        x, d = beside(p,-(1.76 if i%2 else .6))
        palm(f2.child(x,d,.02),rng.uniform(1.25,1.55),rng,p[0] < 17.)
    c = Frame('Παραλιακή • αυτοκίνητα')
    for i in range(3,len(road)-2,4):
        p = road[i]
        x, d = beside(p,-(1.08 if i%8 < 4 else 1.5))
        car(c.child(x,d,.02,degrees(p[2])+(0. if i%8 < 4 else 180.)),.44,('White paint','Zinc','Blue','Red','Black','White paint','Sky blue')[i*5%7],i%5 == 0)
    tram(Frame('Τραμ'),[p for p in road if 15.4 < p[0] < 20.6],2.2)
    shelter = road[int(len(road)*.74)]
    x, d = beside(shelter,-2.95)
    g = f2.child(x,d,0.,degrees(shelter[2]))
    g.box(0.,0.,.03,2.1,.36,.06,'Pale stone')
    for u in (-.7,0.,.7):
        g.box(u,.1,.28,.03,.03,.5,'Steel')
    g.box(0.,.02,.54,1.7,.32,.03,'White paint')
    g.box(0.,.12,.3,1.36,.012,.36,'Glass')


def tram(f, line, off):
    """A tram in five sections that follows the track."""
    pts = [beside(p,-off) for p in line]
    run = [0.]
    for a,b in zip(pts,pts[1:]):
        run.append(run[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    at = lambda s: (float(np.interp(s,run,[p[0] for p in pts])),float(np.interp(s,run,[p[1] for p in pts])))
    s = .5*(run[-1]-3.6)
    for i,l in enumerate((.86,.5,.86,.5,.86)):
        a, b = at(s), at(s+l)
        g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,.03,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(0.,0.,.13,l-.02,.3,.16,'White paint')
        g.box(0.,0.,.08,l-.015,.31,.05,'Greek blue')
        g.box(0.,0.,.28,l-.02,.306,.15,'Glass')
        g.box(0.,0.,.38,l-.02,.3,.06,'White paint')
        for e in (-1,1):
            for u in np.linspace(-.5,.5,max(2,round(l/.22))+1).tolist()[1:-1]:
                g.box(u*l,e*.152,.28,.03,.01,.15,'White paint')
        if i == 2:
            g.line([(-.12,0.,.41),(.04,0.,.52),(-.08,0.,.62)],.008,'Iron',n=4)
        if i in (0,4):
            e = -1 if i == 0 else 1
            g.box(e*(.5*l-.004),0.,.27,.02,.27,.2,'Glass')
            for v in (-.1,.1):
                g.box(e*(.5*l+.002),v,.1,.02,.05,.03,'Bulb' if e > 0 else 'Red light')
        s += l+.012


def arena():
    """The arena of Neo Faliro: a round bowl on leaning concrete ribs below a roof like a saddle."""
    f = Frame('Στάδιο Ειρήνης και Φιλίας',19.6,12.,.0,14.)
    a, b, n = 3.05, 2.6, 60
    def ring_(s, z, wave=0.):
        return [(s*a*cos(2*pi*i/n),s*b*sin(2*pi*i/n),z+wave*cos(4*pi*i/n)) for i in range(n)]
    def band(p, q, mat):
        f.shape(p+q,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
    band(ring_(1.2,-.3),ring_(1.2,.2),'Concrete')
    band(ring_(1.2,.2),ring_(.8,.2),'Pale paving')
    band(ring_(.83,.2),ring_(.86,.52),panes[4])
    band(ring_(.86,.52),ring_(1.06,1.5,.17),'Concrete')
    band(ring_(1.075,1.5,.17),ring_(1.085,1.66,.17),'Limewash')
    band(ring_(1.085,1.66,.17),ring_(1.,1.67,.155),'Limewash')
    band(ring_(1.,1.67,.155),ring_(1.,1.6,.155),'Limewash')
    for s,t in ((1.,.8),(.8,.6),(.6,.4),(.4,.2)):
        band(ring_(s,1.6+.02*(1.-s),.155*s*s),ring_(t,1.6+.02*(1.-t),.155*t*t),'White paint')
    f.face([(x,d,z) for x,d,z in ring_(.2,1.616,.006)],'White paint')
    for u in np.linspace(-.86,.86,13).tolist():                             # the cables of the roof
        run = [(u*a,v*b*sqrt(1.-u*u),1.632+.155*(u*u-(1.-u*u)*v*v)) for v in np.linspace(-.98,.98,9).tolist()]
        f.line(run,.008,'Zinc',n=3)
    for i in range(0,n):                                                    # the ribs
        t = 2*pi*(i+.5)/n
        u, v = cos(t), sin(t)
        if v > .55:
            continue
        w = .17*cos(2*t)
        p, q = (.85*a*u,.85*b*v,.2), (1.1*a*u,1.1*b*v,1.56+w)
        g = f.child(p[0],p[1],0.,degrees(atan2(b*v,a*u)))
        k = hypot(q[0]-p[0],q[1]-p[1])
        g.beam((0.,0.,.18),(k,0.,q[2]),.13,.055,'Pale stone')
    for i in range(0,n,2):
        t = 2*pi*i/n
        if sin(t) < .4:
            f.box(.835*a*cos(t),.835*b*sin(t),.36,.05,.05,.34,'Limewash')
    for u in (-1.5,1.5):                                                    # stairs up to the terrace
        for i in range(5):
            f.box(u,-1.2*b*sqrt(1.-(u/1.2/a)**2)-.05-.09*i,.16-.04*i,1.1,.1,.05,'Pale stone')
    for u,v in ((-2.7,-2.5),(.4,-3.3),(3.1,-2.1)):
        f.light('Στάδιο Ειρήνης και Φιλίας',(u,v,.3),26.,.3,'ffd6a4',(.75*u,.75*v,1.1))
    mark([local(f,x,d) for x,d,_ in ring_(1.1,0.)][::3],1.7)


def football_ground():
    """The Karaiskakis stadium: four covered stands behind red masts."""
    x0, d0, k = 15.4, 21.4, .8
    f = shrunk(Frame('Στάδιο Καραϊσκάκη',x0,d0,terrain(x0,d0),24.),k)
    n = 56
    def ring_(w, l, z, e=.5):
        out = []
        for i in range(n):
            t = 2*pi*i/n
            c, s = cos(t), sin(t)
            out.append((w*abs(c)**e*(1 if c > 0 else -1),l*abs(s)**e*(1 if s > 0 else -1),z))
        return out
    def band(p, q, mat):
        f.shape(p+q,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
    band(ring_(3.,2.35,-.4),ring_(3.,2.35,.42),'Concrete')
    band(ring_(3.,2.35,.42),ring_(3.08,2.43,.95),'Zinc')
    for i,(w,z,h) in enumerate(((3.012,.12,.2),(3.04,.52,.07),(3.075,.74,.07))):
        band(ring_(w,w-.65,z),ring_(w+.01,w-.64,z+h),(panes[4],'Red','Red')[i])
    band(ring_(3.2,2.55,1.04),ring_(3.2,2.55,1.1),'White paint')
    band(ring_(3.2,2.55,1.1),ring_(1.95,1.35,1.2,.6),'White paint')
    band(ring_(1.95,1.35,1.2,.6),ring_(1.95,1.35,1.14,.6),'Red')
    band(ring_(1.95,1.35,1.14,.6),ring_(3.2,2.55,1.04),'Zinc')
    band(ring_(2.9,2.25,.95),ring_(1.72,1.12,.12,.6),'Red')
    f.face([(x,d,.1) for x,d,_ in ring_(1.75,1.15,0.,.6)],'Leaf 4')
    for i in range(14):
        t = 2*pi*(i+.5)/14
        c, s = cos(t), sin(t)
        x, d = 3.3*abs(c)**.5*(1 if c > 0 else -1), 2.66*abs(s)**.5*(1 if s > 0 else -1)
        for e in (-1,1):
            f.tube((x+e*.13*abs(s),d+e*.13*abs(c),-.1),(1.06*x,1.06*d,2.),.035,'Red',.026,n=5)
        f.tube((1.06*x,1.06*d,1.98),(.68*x,.62*d,1.18),.012,'Red',n=4)
        f.tube((1.06*x,1.06*d,1.98),(1.14*x,1.14*d,0.),.012,'Red',n=4)
        f.box(1.03*x,1.03*d,1.95,.2,.12,.08,'Bulb')
    for u,v in ((-2.2,-3.6),(1.8,-3.6)):
        f.light('Στάδιο Καραϊσκάκη',(u,v,.5),16.,.3,'ffd0b0',(.8*u,.6*v,.9))
    f.light('Στάδιο Καραϊσκάκη',(0.,.3,1.),14.,.4,'fff0d8')
    return x0, d0


def esplanade(rng):
    """The open ground between the tram, the arena and the stadium: rows of pines and palms, flagpoles, people on their way."""
    f = Frame('Εσπλανάδα')
    for i in range(16):
        u = -4.6+.62*i
        x, d = 19.6+u*cos(radians(14.))+3.9*sin(radians(14.)), 12.+u*sin(radians(14.))-3.9*cos(radians(14.))
        if i%3 == 1:
            palm(f.child(x,d,0.),rng.uniform(1.1,1.35),rng,False)
        elif i%3 == 2:
            bench(f.child(x,d,0.,14.),.5)
    for x,d,h in ((13.7,10.2,1.2),(14.4,12.1,1.3),(13.6,14.4,1.2),(15.3,14.8,1.25),(17.,16.1,1.2),(12.9,16.6,1.15),(12.7,12.6,1.1),(24.4,11.,1.3),(24.9,9.2,1.25),(25.6,12.6,1.3),(15.6,9.,1.1),(18.6,17.4,1.1),(12.3,19.4,1.1),(12.1,22.6,1.)):
        if height_at(x,d) < .3:
            pine(f.child(x,d,terrain(x,d)),h,rng,count=6)
    for i in range(7):                                                      # flagpoles without a country
        g = f.child(15.6+.4*i,7.9+.1*i,0.)
        g.tube((0.,0.,0.),(0.,0.,1.25),.012,'White paint',n=5)
    spots = []
    for _ in range(26):
        x, d = rng.uniform(13.4,24.6), rng.uniform(6.6,15.)
        if ((x-19.6)/3.9)**2+((d-12.)/3.3)**2 > 1. and distance([p[:2] for p in curve(marina,.8)],x,d) > 3. and height_at(x,d) < .3:
            spots.append((x,d,terrain(x,d),rng.choice((1,2,2,3))))
    people('Εσπλανάδα • κόσμος',spots,rng,.3)


def faliro(rng):
    """The kit town from the arena to the foot of Aigaleo."""
    town = bd.City('Νέο Φάληρο',831,near=11.,far=84.,top=skyline,level=-.035,turn=.33,shrink=.36,cell=(4.6,3.9),storey=.42,pitch=.33,street=.36,haze=(.01,.44),sky=.1,paint=52.,start=8.6)
    grow = town.tree
    town.tree = lambda x,d,r,z=None: grow(x,d,r,z) if d > 31. else None      # the scene has its own trees up here
    town.reserve(19.6,11.6,8.6,8.4,radians(14.))
    town.reserve(15.4,21.4,6.6,5.6,radians(24.))
    line = [p[:2] for p in curve(marina,.8)]
    def where(x, d):
        u = x*lens.scale(d)
        if d < 27.:
            return x > 10.2+.06*(d-11.) and distance(line,x,d) > 4.4 and not (12.6 < x < 24.6 and d < 18.)
        return u > 3.4
    def kinds(x, d):
        chance = rng.random()
        if d < 27. and x < 13.:
            return 'quarter'
        return 'park' if chance < .07 else 'estate' if chance < .16 and d > 34. else 'quarter'
    town.fill(kinds,walls=('fbf7ec','f3ead6','efe0bf','f8f3e6','e9d6b4','e6e2d8','dfe6e6'),roofs=('d8cfbf','c9bda9','e6dfd0','bf7a58','cfc6b8'),trees=('56713f','7d8f55','49653c','8f9c63'),
              floors=(3,4,4,5,6),roof='flat',old='flat',parks=.05,squares=.02,leafy=.7,lit=.3,lamps=0,paving='b0a899',lawn='8b9660',where=where,cypress=.1,pines=.3,apron=.5,slabs=(6,7,8))
    town.stats()


# --- The main port on the left ---------------------------------------------------------------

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


def main_port():
    """Quays, ferries, warehouses and the grain silos of the main port."""
    left = -lens.reach(far_edge)-3.
    f, g = Frame('Road bed'), Frame('Κεντρικό λιμάνι • κρηπιδώματα')
    deck = haven+.32
    for a,b in zip(np.linspace(left,port_end,12).tolist(),np.linspace(left,port_end,12).tolist()[1:]):
        f.face([(a,port_edge-1.6,deck),(b,port_edge-1.6,deck),(b,port_edge,deck),(a,port_edge,deck)],'Concrete')
    quay_wall(g,[(port_end,port_edge),(left,port_edge)],haven-.4,'Quay stone',deck)
    # The far quay: a breakwater on the left, wharves on the right.
    f.face([(-16.4,far_edge,deck),(port_end,far_edge,deck),(port_end,far_edge+3.,deck),(-16.4,far_edge+3.,deck)],'Concrete')
    quay_wall(g,[(-16.4,far_edge),(port_end,far_edge)],haven-.4,'Quay stone',deck)
    quay_wall(g,[(port_end,far_edge),(port_end,port_edge)],haven-.4,'Quay stone',deck)
    f.face([(left,far_edge+.1,deck),(-17.9,far_edge+.1,deck),(-17.9,far_edge+.75,deck),(left,far_edge+.75,deck)],'Concrete')
    quay_wall(g,[(left,far_edge+.1),(-17.9,far_edge+.1)],haven-.4,'Quay stone',deck)
    for x,red in ((-17.9,False),(-16.6,True)):
        light_tower(shrunk(Frame('Κεντρικό λιμάνι • φάροι',x,far_edge+.45,deck),.9),red)
    for i,(u,d,l,yaw,band) in enumerate(((-7.05,24.6,5.3,176.,'Greek blue'),(-13.4,25.6,5.,6.,'Navy'),(-19.4,24.,4.8,171.,'Blue'))):
        h = Frame('Πλοία της γραμμής',u/lens.scale(d,haven),d,haven,yaw)
        ferry(h,l,band)
        if i < 2:
            h.light('Πλοία της γραμμής',(-.05*l,(1 if yaw > 90. else -1)*1.9,.28*l),14.,.4,'ffe0b4',(-.05*l,0.,.18*l))
    for x,d,yaw,l in ((-11.6,23.4,20.,.9),(-9.9,27.2,200.,.8)):
        h = Frame('Ρυμουλκά',x,d,haven,yaw)
        swept_hull(h,l,.36*l,'Black','Red',1.3,True,'Rust')
        h.box(.06*l,0.,.3*l,.3*l,.22*l,.24*l,'White paint')
        h.box(.08*l,0.,.36*l,.31*l,.23*l,.07*l,'Glass')
        h.tube((-.14*l,0.,.2*l),(-.15*l,0.,.56*l),.05*l,'Red',.045*l,n=7)
    s = Frame('Κεντρικό λιμάνι • αποθήκες')
    for x,w,l,h,tone in ((-14.6,2.6,1.3,.55,'Plaster honey'),(-11.8,2.2,1.2,.6,'Plaster chalk'),(-6.9,2.1,1.2,.5,'Plaster ivory')):
        loop = rectangle(w,l,x,far_edge+1.6)
        prism(s,loop,deck-.05,deck+h,tone)
        tiled_roof(s,loop,deck+h,.3,(1,3),tiles[1],.06)
        for i in range(int(w/.42)):
            panel(s,x+w*((i+.5)/int(w/.42)-.5),far_edge+1.6-.5*l-.012,deck+.2,.2,.34,panes[(0,3,1,4)[i%4]])
    # The silos: a row of tall round bins below a head house.
    for i in range(6):
        lathe(s.child(-9.9+.36*i,far_edge+1.7,deck),[(0.,.185),(1.55,.185)],'Plaster chalk',12)
    s.box(-9.,far_edge+1.7,deck+1.66,2.3,.34,.26,'Plaster chalk')
    s.box(-8.,far_edge+1.7,deck+1.05,.34,.42,2.1,'Plaster pearl')


def municipal_theatre(rng):
    """The Municipal Theatre: a long neoclassical block with a porch of columns below a pediment."""
    x, d = theatre_spot
    k = .72
    z = max(terrain(x+u,d+v) for u in (-1.,0.,1.) for v in (-.9,0.))
    f = shrunk(Frame('Δημοτικό Θέατρο',x,d,z,theatre_turn),k)
    W, T = 'Theatre stone', 'Marble'
    f.box(0.,1.5,-.35,4.7,3.5,.9,'Stone')
    loop = rectangle(4.3,3.,0.,1.62)
    prism(f,loop,.1,1.62,W,'Roof felt')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        g, w = wall_frame(f,a,b,0.)
        for z0,h,o in ((.1,.16,.05),(.84,.06,.035),(1.44,.05,.03),(1.52,.08,.09)):
            g.box(0.,-.5*o+.004,z0+.5*h,w+2*o,o,h,T)
        g.box(0.,-.0,1.68,w,.1,.14,W)
        g.box(0.,-.0,1.76,w+.04,.13,.03,T)
        n = round(w/.42)
        for i in range(n):
            u = w*((i+.5)/n-.5)
            if a == loop[0] and abs(u) < 1.05:
                continue
            arch(g.child(u,0.,.3),.17,.3,.09,.03,T,panes[(4,3,5,4)[i%4]],n=6)
            window(g,u,.98,.17,.32,rng,T,'White paint',True)
            g.box(u+.5*w/n,-.018,1.16,.055,.036,.62,T)
    # The porch: steps, four columns, entablature and pediment.
    for i in range(4):
        f.box(0.,-.62+.07*i,.02+.035*i,2.5-.05*i,.72-.14*i+.3,.04,T)
    f.box(0.,-.18,.1,2.3,.62,.14,'Pale stone')
    for i in range(4):
        x0 = -.93+.62*i
        lathe(f.child(x0,-.4,.17),[(0.,.105),(.05,.105),(.07,.083),(1.02,.068),(1.05,.09),(1.12,.115),(1.15,.115)],T,12)
        if i < 3:
            arch(f.child(x0+.31,.12,.17),.26,.46,.13,.035,T,panes[(4,5,4)[i]],n=8)
    f.box(0.,-.16,1.41,2.2,.62,.18,W)
    f.box(0.,-.17,1.52,2.32,.72,.05,T)
    f.prism([(-1.14,1.545),(1.14,1.545),(0.,2.0)],-.46,.66,W)
    for s in (-1,1):
        f.beam((s*1.2,-.45,1.55),(0.,-.45,2.03),.06,.12,T)
        f.lump(s*1.14,-.42,1.64,.05,.05,.08,T,n=6)
        f.face([(s*1.2,-.5,1.59),(s*1.2,.3,1.59),(0.,.3,2.07),(0.,-.5,2.07)][::s],'Zinc')
    f.lump(0.,-.42,2.14,.06,.05,.1,T,n=6)
    # The stage house behind.
    f.box(0.,2.3,1.95,2.6,1.3,.62,W)
    f.box(0.,2.3,2.28,2.74,1.44,.05,T)
    for u,w in ((-1.7,14.),(1.7,14.),(0.,16.)):
        f.light('Δημοτικό Θέατρο',(u,-1.8,.25),w,.2,'ffd39a',(.8*u,.0,1.))


def domed_church(x, d, turn, k):
    """A cathedral of the port town: a cross below a high dome, two bell towers in the west."""
    f = shrunk(Frame('Αγία Τριάδα',x,d,terrain(x,d),turn),k)
    W, T, R = 'Plaster ivory', 'Marble', tiles[0]
    f.box(0.,1.5,-.2,2.7,3.9,.5,'Pale stone')
    loop = rectangle(1.5,3.,0.,1.55)
    prism(f,loop,0.,1.15,W)
    tiled_roof(f,loop,1.15,.45,(0,2),R,.07)
    for y in (0.,3.05):
        f.face([(-.75,y,1.15),(.75,y,1.15),(0.,y,1.49)][::1 if y == 0. else -1],W)
    cross_ = rectangle(2.5,1.3,0.,1.75)
    prism(f,cross_,0.,1.1,W)
    tiled_roof(f,cross_,1.1,.45,(1,3),R,.07)
    for s in (-1,1):
        f.face([(s*1.25,1.1,1.1),(s*1.25,2.4,1.1),(s*1.25,1.75,1.4)][::s],W)
        g = f.child(s*1.25,1.75,0.,90.*s)
        for u in (-.3,0.,.3):
            arch(g.child(u,0.,.35+.12*(u == 0.)),.16,.34,.08,.03,T,panes[4],n=6)
        t = f.child(s*.62,.15)
        t.box(0.,0.,.95,.5,.5,1.9,W)
        for z in (.7,1.3,1.9):
            t.box(0.,0.,z,.56,.56,.05,T)
        for a in range(4):
            arch(t.child(0.,0.,1.42,90.*a).child(0.,-.25),.22,.24,.11,.03,T,'Shade',n=6)
        lathe(t,[(1.92,.23),(2.05,.23),(2.05,.27)],W,8)
        dome(t,.26,2.05,.24,R,12)
        cross(t,0.,0.,2.28,.2)
    c = f.child(0.,1.75)
    lathe(c,[(1.1,.62),(1.62,.6),(1.62,.66),(1.7,.66)],W,20)
    dome(c,.62,1.7,.56,R,24)
    cross(c,0.,0.,2.25,.3)
    for i in range(10):
        c.child(0.,0.,0.,36.*i).box(0.,-.6,1.4,.12,.04,.28,panes[4])
    a = f.child(0.,3.05)
    ring_ = [(.5*cos(t),.5*sin(t)) for t in np.linspace(0.,pi,9).tolist()]
    for p,q in zip(ring_,ring_[1:]):
        a.face([(*p,0.),(*q,0.),(*q,.92),(*p,.92)],W)
        a.face([(1.1*p[0],1.1*p[1],.9),(1.1*q[0],1.1*q[1],.9),(0.,0.,1.2)],R)
    arch(f.child(0.,.04),.34,.44,.17,.05,T,'Door',n=8)
    f.light('Αγία Τριάδα',(1.9,4.4,.5),12.,.2,'ffd6a0',(.3,2.,1.4))
    f.light('Αγία Τριάδα',(-2.3,3.4,.5),10.,.2,'ffd6a0',(-.3,2.,1.4))


def across_the_port():
    """The town on the far side, harbour cranes, and the strait with ships at anchor."""
    far = bd.City('Δραπετσώνα',832,near=31.,far=47.,top=.4155,level=haven+.3,turn=.22,shrink=.62,cell=(2.7,2.3),storey=.25,pitch=.22,street=.2,haze=(.2,.4),sky=.12,paint=30.,start=31.2)
    far.fill(('quarter',),walls=('fbf7ec','f3ead6','efe0bf','e9d6b4','e6e2d8'),roofs=('d8cfbf','c9bda9','e6dfd0','bf7a58'),trees=('5d7548','7d8f55'),floors=(2,3,3,4,5),roof='flat',old='flat',parks=.06,squares=0.,leafy=.6,lit=.34,lamps=0,
             paving='b0a899',where=lambda x,d: -4.6 > x*lens.scale(d) and x > -15.8-.1*(d-31.),pines=.3)
    for u,d,h,turn,tone in ((-15.7,29.4,3.1,1.45,'3f77a8'),(-14.6,29.5,3.1,1.45,'3f77a8'),(-12.,30.2,2.7,1.7,'5a8fb0')):
        x = u/lens.scale(d,haven)
        bd.put(bd.crane(h,'harbour',tone=tone,raised=True),'Γερανοί',x,d,haven+.3,turn,haze=.12,flood=.12)
    strait = bd.water('Στενό της Σαλαμίνας',near=28.9,far=130.,level=haven,top=offing,deep='3f7ea4',haze=(.12,.5),sky=.3,glitter=.8,left=-30.,right=-3.6)
    for u,top,l,kind,turn,hull in ((-21.4,.4135,4.4,'cargo',.15,'7a2f2a'),(-18.7,.4105,3.8,'container',2.9,'2f4a63'),(-16.9,.4155,3.2,'cargo',.3,'24384c'),(-10.2,.4092,3.4,'cargo',3.,'5b3a34'),(-6.6,.4086,3.,'ferry',.1,'2f5f9a'),(-20.2,.4082,3.4,'cargo',.05,'33475a')):
        x, d = strait.spot(u,top)
        bd.put(bd.ship(l,kind,hull=hull),'Αγκυροβόλιο',x,d,strait.base(d),turn,haze=strait.air(d),paint=True,sky=.2,scale=1.)


# --- The horizon -----------------------------------------------------------------------------

def mountains():
    """Salamis bare and low on the left with paler Geraneia behind it, the grey ridge of Aigaleo right of the middle, Parnitha far off on the right."""
    bd.air(evening='c4a6b8',day='abc8e4')
    bd.mountains('Γεράνεια',[(-40.,.6),(-23.,.75),(-19.6,1.05),(-16.,1.5),(-13.6,1.72),(-11.6,1.5),(-9.,1.2),(-7.,1.32),(-5.,1.0),(-3.,.8),(0.,.75),(4.,.7),(10.,.7),(40.,.6)],
                 230.,offing,haze=.74,sky=.3,rugged=.5,seed=61,detail=.6,mist=.12,skirt=0.)
    bd.mountains('Σαλαμίνα',[(-40.,.5),(-26.,.8),(-23.,1.02),(-21.,1.3),(-19.2,1.22),(-17.4,1.62),(-15.6,1.5),(-13.6,1.2),(-11.8,1.28),(-10.,.95),(-8.2,.74),(-6.6,.8),(-5.2,.5),(-3.9,.22),(-3.,.0),(0.,-.3),(40.,-.3)],
                 190.,offing+.0004,haze=.46,sky=.2,rugged=.55,seed=17,treeline=.3,detail=.85,mist=.16,cover=('7d7f5c','a39a70'),rock=('b3a38c','8c7d72'),skirt=0.)
    foot = skyline+.0008
    bd.mountains('Πάρνηθα',[(-40.,.0),(3.,.2),(7.,.7),(10.,1.2),(13.,1.8),(14.9,2.3),(16.4,2.62),(17.6,2.88),(18.8,2.74),(20.,2.82),(21.6,2.4),(24.,1.9),(40.,1.2)],
                 216.,foot,haze=.66,sky=.26,rugged=.7,seed=29,treeline=.5,detail=.7,mist=.18,cover=('5f7263','7b8268'))
    bd.mountains('Αιγάλεω',[(-40.,.2),(-3.,.3),(0.,.5),(2.6,.76),(5.,1.05),(6.8,1.34),(8.,1.72),(9.2,2.06),(10.4,2.36),(11.3,2.52),(12.2,2.4),(13.2,2.08),(14.2,1.8),(15.4,1.44),(17.,1.12),(19.,.9),(22.,.78),(40.,.6)],
                 172.,foot+.0008,haze=.4,sky=.14,rugged=.72,seed=37,treeline=.34,detail=.95,mist=.2,cover=('6f7656','94906a'),rock=('b9b1a6','8b8481'))
    bd.hills('Κορυδαλλός',[(-40.,.2),(0.,.4),(4.,.62),(7.,.7),(10.,.95),(13.,.75),(16.,.9),(19.,.72),(23.,.85),(40.,.7)],
             140.,foot+.0016,haze=.3,sky=.08,seed=9,woods=('6d7a52','98935f'),canopy=.08,detail=.75,rugged=.4,lights=(50,3.,24.))


# --- People, trees and lamps -----------------------------------------------------------------

def bather(f, rng, pose, h=.4):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.7,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    skin, suit = rng.choice(('Skin','Skin','Skin','Dark skin')), rng.choice(('Red','Blue','Yellow','Turquoise','Navy','Orange','Pink','White paint'))
    woman, hair = rng.random() < .5, rng.choice(('Hair','Hair','Straw'))
    k = h/.47
    if pose in ('lie','sit'):
        f.box(0.,0.,.008,.24,.54,.016,rng.choice(('Red','Blue','Yellow','Turquoise','Orange','Pink','White paint')))
    if pose == 'lie':
        f.lump(0.,.06,.045,.07,.12,.04,suit if woman else skin,n=6,bands=3)
        f.lump(0.,-.06,.04,.066,.06,.036,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035,-.08,.035),(s*.05,-.25,.028),.025,skin,.018,n=4)
            f.tube((s*.07,.15,.04),(s*.11,.0,.025),.015,skin,n=3)
        f.lump(0.,.22,.05,.038,.042,.04,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06*k,.02),(0.,.1*k,.21*k),.055*k,suit if woman else skin,.065*k,n=6)
        f.lump(0.,.05*k,.045*k,.075*k,.07*k,.045*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,.03*k,.045*k),(s*.045*k,-.1*k,.12*k),.03*k,skin,.025*k,n=4)
            f.tube((s*.045*k,-.1*k,.12*k),(s*.045*k,-.2*k,.02),.025*k,skin,.018*k,n=4)
            f.tube((s*.065*k,.1*k,.19*k),(s*.06*k,-.05*k,.12*k),.017*k,skin,n=3)
        f.lump(0.,.1*k,.265*k,.036*k,.04*k,.044*k,skin,n=6,bands=2)
        f.tube((0.,.11*k,.27*k),(0.,.11*k,.315*k),.042*k,hair,.026*k,n=6)
        return
    step = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'wade' else 0.)
    for s in (-1,1):
        if pose != 'wade':
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.036*h,skin,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*step,.46*h) if pose != 'wade' else (s*.3*h,-.08*h,.62*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.55*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,.55*h),(0.,0.,.8*h),.085*h,suit if woman else skin,.115*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,hair,.045*h,n=6)


def swimmers(rng):
    """Bathers on the rocks of the point, on the sand of the bay, and in the water."""
    f = Frame('Λουόμενοι')
    line = [p for p in curve(west_shore,.3) if p[1] < -11.2 and p[0] > -12.]
    for p in line:
        if rng.random() < .5:
            x, d = beside(p,-rng.uniform(.15,.75))
            z = terrain(x,d)
            if hypot(x-point_at[0]-.3,d-point_at[1]-.9) > 1.35 and z < .75:
                bather(f.child(x,d,max(z,sea+.3)+.12,rng.uniform(-60.,60.)),rng,rng.choice(('lie','sit','sit','stand')))
    for u,v,pose in ((-.45,-.55,'lie'),(-.1,-.5,'lie'),(.4,-.3,'sit'),(-.4,.35,'lie'),(.35,.45,'stand'),(.05,.1,'sit')):   # on the deck of the club
        t = radians(14.)
        bather(f.child(-10.1+u*cos(t)-v*sin(t),-15.1+u*sin(t)+v*cos(t),.065,rng.uniform(-30.,30.)),rng,pose)
    for x,d in ((-6.2,-16.4),(-7.4,-17.3),(-9.3,-16.8),(-4.5,-15.6),(-10.6,-15.9),(-5.1,-17.9),(-20.4,-7.6),(-21.6,-8.6),(-19.4,-8.9)):
        bather(f.child(x,d,sea+.03,rng.uniform(-60.,60.)),rng,'wade')
    for x,d,a in ((-3.4,-16.9,30.),(-8.6,-22.6,160.),(-3.,-21.6,200.)):                       # swimming
        g = f.child(x,d,sea+.02,a)
        g.lump(.12,0.,.03,.045,.04,.045,rng.choice(('Hair','Red','White paint')),n=6,bands=2)
        g.lump(-.05,0.,-.01,.14,.05,.035,'Skin',n=6,bands=2)
        g.tube((.1,.05,.0),(.24,.1,.02),.014,'Skin',n=3)
    for x,d in ((-22.2,-3.4),(-20.9,-3.2),(-19.6,-3.3),(-21.6,-2.6),(-20.2,-2.4),(-22.8,-2.7),(-18.9,-2.7)):
        z = terrain(x,d)
        parasol(f.child(x,d,z),.36,rng.choice(('Red','Yellow','Turquoise','White paint','Blue')),.5,False)
        bather(f.child(x+.34,d-.1,z+.01,rng.uniform(-30.,30.)),rng,rng.choice(('lie','sit')))


def crowd(rng):
    """The evening stroll round the harbour and out to the lights, and anglers on the moles."""
    spots = []
    for i in range(round(quay/.62)):
        s = .62*(i+.5)
        if rng.random() < .62:
            x, d, _ = edge(s,rng.choice((rng.uniform(.4,1.2),rng.uniform(1.65,2.)))) 
            spots.append((x,d,.0,rng.choice((1,1,2,2,2,3))))
    for mole in (west_mole,east_mole):
        for i in range(4,len(mole)-2,5):
            (a,b),(c,e) = mole[i]
            t = rng.uniform(.3,.7)
            spots.append((a+(c-a)*t,b+(e-b)*t,0.,rng.choice((1,2,2,3))))
    people('Βόλτα στο Μικρολίμανο',spots,rng,.32)
    f = Frame('Ψαράδες')
    for mole,picks in ((west_mole,(9,20,31)),(east_mole,(8,19,28))):
        for i in picks:
            (a,b),(c,e) = mole[i]
            x, d = a+(c-a)*.88, b+(e-b)*.88
            angler(f.child(x,d,.02,degrees(atan2(e-b,c-a))+90.+rng.uniform(-15.,15.)),rng)
    lanes = []
    for share,r0,r1,_ in stairs:
        for r in np.arange(r0+.5,r1,1.3).tolist():
            x, d, _ = edge(share*quay+rng.uniform(-.08,.08),r)
            lanes.append((x,d,terrain(x,d)+.07,1))
    people('Καστέλλα • κόσμος',lanes,rng,.24)


def mole_lamps():
    """Lamps and benches on the moles."""
    f = Frame('Μώλοι • φανάρια')
    for mole,picks in ((west_mole,(4,14,24,34)),(east_mole,(4,13,22,30))):
        for k,i in enumerate(picks):
            (a,b),(c,e) = mole[i]
            turn = degrees(atan2(e-b,c-a))-90.
            lamp_post(f.child(a+(c-a)*.8,b+(e-b)*.8,0.,turn+180.),1.05,k%2 == 1,8.,1)
            if i+4 < len(mole):
                (a,b),(c,e) = mole[i+4]
                bench(f.child(a+(c-a)*.8,b+(e-b)*.8,0.,turn+180.),.52)


def green(rng):
    """Umbrella pines on the hill and the headland, cypresses by the chapels, tamarisks and palms along the water."""
    f = Frame('Κορμοί')
    for i in range(17):                                                       # a grove behind the seats of the theatre
        a = radians(12.+156.*(i+rng.uniform(-.3,.3))/16.)
        out = rng.uniform(0.,.75)
        x, d = theatre_at[0]+(2.4+out)*cos(a), theatre_at[1]+(2.3+out)*sin(a)
        pine(f.child(x,d,terrain(x,d)),rng.uniform(.5,.86)-.1*out,rng,'Pinus pinea • Καστέλλα',6)
        x, d = theatre_at[0]+2.3*cos(a+.06), theatre_at[1]+2.22*sin(a+.06)
        bush(f.child(x,d,terrain(x,d)-.04),rng.uniform(.12,.22),rng)
    for x,d,h in ((-1.35,18.7,.8),(-1.6,19.8,.78),(-1.2,17.8,.7),(4.2,20.3,.8),(5.9,20.2,.76),(3.95,17.4,.66),(5.2,20.9,.74),(6.35,19.1,.74),(6.9,18.2,.72)):
        pine(f.child(x,d,terrain(x,d)),h,rng,'Pinus pinea • Καστέλλα',7)
    for x,d,h in ((-14.9,-8.2,1.55),(-13.6,-6.9,1.7),(-12.1,-6.2,1.6),(-10.3,-6.3,1.75),(-9.,-6.9,1.5),(-15.6,-6.4,1.6),(-8.3,-10.6,1.35),(-8.6,-5.4,1.5),(-14.1,-9.9,1.3),(-16.5,-4.7,1.5)):
        pine(f.child(x,d,terrain(x,d)),h,rng)
    for x,d,h in ((3.85,17.9,.95),(5.95,18.2,.95),(5.35,20.1,.95),(-8.55,-11.55,1.2),(-6.1,-11.0,1.1)):
        cypress(f.child(x,d,terrain(x,d)),h,rng)
    for i in range(15):                                                       # tamarisks and shrubs on the slope above the bay
        x = -26.4+.86*i+rng.uniform(-.25,.25)
        d = float(np.interp(x,(-31.,-26.,-22.,-18.6,-15.4,-12.4),(-3.1,-2.5,-1.6,-1.9,-3.6,-4.6)))+rng.uniform(-.25,.1)
        if i%3 == 1:
            tree(f.child(x,d,terrain(x,d)),'Avenue foliage • αλμυρίκια','Olive',rng.uniform(.8,1.05),.42,rng,5)
        else:
            bush(f.child(x,d,terrain(x,d)-.04),rng.uniform(.2,.34),rng,rng.choice((None,None,0,2)))
    for x,d,r in ((-10.,-12.9,.8),(-11.9,-11.9,.9),(-13.,-11.1,.75),(-8.95,-8.2,.7)):
        tree(f.child(x,d,terrain(x,d)),'Avenue foliage • αλμυρίκια','Olive',1.15,.52*r+.1,rng,5)
    for s in (1.1,3.1,quay-1.3,quay-3.2):
        x, d, _ = edge(s,1.52)
        palm(f.child(x,d,0.),rng.uniform(1.35,1.6),rng)
    for i,share in enumerate((.17,.235,.3,.37,.45,.6,.67,.73,.8,.86)):
        x, d, _ = edge(share*quay+.45,1.52)
        tree(f.child(x,d,0.),'Avenue foliage • Μικρολίμανο','Olive' if i%2 else 'Leaf',1.02,.33,rng,5)
    # Trees and climbing flowers between the houses.
    n = 0
    for _ in range(900):
        x, d = rng.uniform(-15.,12.), rng.uniform(-3.,20.)
        if n > 34:
            break
        if distance(oval,x,d) < 6. or (d > 17.2 and abs(x-theatre_at[0]) < 2.5) or height_at(x,d) > terrain(x,d)+.1 or not ground_for_houses(x,d) or not visible(x,d,terrain(x,d)+.7,.1):
            continue
        k = size(x,d)
        g = f.child(x,d,terrain(x,d))
        if n%3 == 0:
            cypress(g,1.25*k,rng)
        else:
            tree(g,'Courtyard trees • αυλές',rng.choice(('Leaf','Olive','Leaf','Pine')),1.05*k,.4*k,rng,4)
        mark([(x-.3*k,d-.3*k),(x+.3*k,d-.3*k),(x+.3*k,d+.3*k),(x-.3*k,d+.3*k)],terrain(x,d)+.8*k)
        n += 1
    b = Frame('Bougainvillea • Καστέλλα')
    tone = ['Blossom %d'%i for i in range(4)]
    for share,r0,r1,w in stairs:
        for r in np.arange(r0+.7,r1-.3,1.15).tolist():
            x, d, _ = edge(share*quay+(.5*w+.06)/(1.+r/5.)*rng.choice((-1,1)),r)
            for _ in range(3):
                b.spray(x+rng.uniform(-.08,.08),d+rng.uniform(-.1,.1),terrain(x,d)+rng.uniform(.25,.6),.15,.13,.15,tone[rng.randint(0,2)],rng,n=5,shades=tone)


def lanes(rng):
    """A few lamps in the lanes of the hill."""
    f = Frame('Καστέλλα • φανάρια')
    n = 0
    for _ in range(400):
        s, r = rng.uniform(.1,.9)*quay, rng.choice((5.75,7.3,8.75,10.2,11.6))
        x, d, turn = edge(s,r)
        if n >= 9:
            return
        if not ground_for_houses(x,d) or not visible(x,d,terrain(x,d)+.8,.05) or any(hypot(x-a,d-b) < 2.6 for a,b in lit):
            continue
        lit.append((x,d))
        g = shrunk(f.child(x,d,terrain(x,d),turn),size(x,d))
        street_lamp(g,1.1,1,True,5.)
        n += 1


lit = []


def right_shore(rng):
    """The end of the walk on the right: rocks with a tamarisk, a bench and people fishing."""
    f = Frame('Κορμοί')
    for x,d,r in ((9.6,-10.2,.5),(11.9,-8.9,.45)):
        tree(f.child(x,d,terrain(x,d)),'Avenue foliage • αλμυρίκια','Olive',1.1,r,rng,5)
    for x,d in ((10.7,-9.6),(12.4,-7.6),(12.5,-6.2),(8.4,-9.7)):
        bush(f.child(x,d,terrain(x,d)-.04),rng.uniform(.18,.28),rng,rng.choice((None,2)))
    g = Frame('Ψαράδες')
    for x,d,a in ((8.,-9.3,-20.),(9.2,-10.45,5.),(11.5,-10.2,25.)):
        angler(g.child(x,d,terrain(x,d)+.08,a),rng)
    bench(Frame('Μώλοι').child(10.9,-7.9,terrain(10.9,-7.9)+.02,30.),.52)


# -------------------------------------------------------------------------------------------------

haze(['Concrete','Quay stone','Asphalt','Zinc','White paint','Lamp glow','Slate grey','Black','Post','Bark','Navy','Orange','Rust','Door','Pale stone','Stone','Paving','Pale paving','Glass','Blue','Greek blue','Red','Green','Turquoise','Sky blue','Yellow','Timber',
      'Terrazzo','Roof felt','Tile floor','Pale tile floor','Limewash','Trim','Collector','Clay','Marble','Theatre stone','Deck paint',*white,*warm,*tiles],20.,52.,.16)
reserve(rectangle(3.2,3.3,theatre_spot[0],theatre_spot[1]+.7))
reserve(rectangle(2.7,3.4,church_spot[0],church_spot[1]+.8))
group('01  •  Θάλασσα')
open_sea()
port_water()
group('02  •  Μικρολίμανο')
shore()
paving()
moles(Random(1303))
mole_lamps()
promenade(Random(1304))
restaurants(Random(1305))
group('03  •  Καστέλλα')
hillside(Random(1306))
flights(Random(1307))
open_air_theatre(Random(1308))
hill_top(Random(1309))
group('04  •  Ακρωτήρι')
yacht_club(Random(1310))
the_point(Random(1311))
group('05  •  Βάρκες')
small_craft(Random(1312))
under_way(Random(1313))
group('06  •  Κεντρικό λιμάνι')
municipal_theatre(Random(1314))
domed_church(*church_spot,215.,.74)
main_port()
across_the_port()
group('07  •  Νέο Φάληρο')
yacht_harbour(Random(1317))
arena()
football_ground()
faliro(Random(1318))
esplanade(Random(1323))
group('08  •  Βουνά')
mountains()
group('09  •  Κόσμος')
swimmers(Random(1319))
crowd(Random(1320))
group('10  •  Πράσινο και φώτα')
green(Random(1321))
lanes(Random(1322))
right_shore(Random(1324))
finish()
