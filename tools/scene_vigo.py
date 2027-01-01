"""Vigo. The co-cathedral above the port, with the Castro hill, the mussel rafts and the Cíes at the mouth of the ría."""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 15., 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, quay, horizon = -3.5, -2.9, 51.
skyline = lens.see(0.,horizon,sea)[1]
nave = Frame('Concatedral',-1.5,-6.6,0.,22.)
nave.x, nave.d, nave.z = (.93*v for v in (nave.x,nave.d,nave.z))     # drawn 7.3 m wide, a touch too tall for the phone


# --- Materials -------------------------------------------------------------------------------

def cantaria(name, warm, cool, mortar, course, ways):
    """Coursed granite. The blocks run along the horizontal direction ways."""
    mat = surface(name,warm,.8,texture=(cool,(2.3,2.6,3.9),.015))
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
                       ('Brick Width',2.1*course),('Row Height',course),('Mortar Size',.05*course),
                       ('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .62
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


cantaria('Perpiaño','d3c8b2','ab9f8a','877b69',.17,nave.x+nave.d)
cantaria('Perpiaño escuro','bcb09a','968a76','766b5a',.17,nave.x+nave.d)
cantaria('Cachote','c9bba2','a08f77','857762',.17,xyz(1.,1.,0.))
cantaria('Cachote gris','b9b2a4','918879','776e60',.17,xyz(1.,1.,0.))
cantaria('Cachote dourado','d2b98f','a88f68','8b7555',.17,xyz(1.,1.,0.))
cantaria('Muro','b1a48e','887a66','6f6251',.2,xyz(1.,1.,0.))
for name,tone,shade in (
        ('Cal','f1ebdc','cfc4ae'), ('Crema','eddcb4','c9ae7e'), ('Ocre','e0b46a','b58544'), ('Rosa','e3b7a0','bb8570'),
        ('Celeste','b5cad2','88a3b0'), ('Verdoso','c0c9ae','929d7e'), ('Terra','cc8f6c','9d6347'), ('Gris','c6c6c1','9a9a96'),
        ('Granito','d6cbb7','ab9d87'), ('Cornixa','a89d89','716858'), ('Sombra','4b443f','2c2826'),
        ('Tella clara','cc845b','9d5c3d'), ('Tella vella clara','b87a59','85503a'), ('Tella parda clara','ab7c61','7c5341'), ('Lousado','7f7c80','56555c'), ('Cal afastada','efe6d8','cfc3b2'), ('Crema afastada','e8d5b4','c8af88'),
        ('Rosa afastada','deb9a6','ba907c'), ('Tella afastada','bb7859','94573f'), ('Batea','5f4d42','3f332d'), ('Lousa','a59a88','7d7262'), ('Lousa clara','c8bca6','a09480'), ('Asfalto','6d6b6e','4b4a4e'),
        ('Peirao','b3a995','877c6a'), ('Formigón','c5c0b5','9a948a'), ('Terraza','b9a58e','8d7a66'), ('Barro','bd7a58','8b5038'),
        ('Zinc','a9b0b1','7d8587'), ('Herba','7c9150','57703c'), ('Monte','5d7844','3f5a34'), ('Area','ead6ac','c8ad7c'),
        ('Rocha','9d9282','6f665b'), ('Casca','7a5f49','50392c'), ('Madeira','8a6246','5c3e2c'), ('Bronce','5b6250','383d33')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
# Keep the raised hip caps. Bake the small pantiles into the slope, where the
# phone's depth rounding used to expose dark dots between the overlapping ribs.
for name,tone,shade in (('Tella','d08560','ab5c3b'), ('Tella vella','be7759','914e36'), ('Tella parda','ad795d','82503c')):
    city_pantiles(name,tone,shade,rib=.15,course=.091)
for name,tone in (
        ('Branco','fbf8ef'), ('Vermello','c23a30'), ('Azul','2566a0'), ('Azul claro','6aa3c4'), ('Verde','2f7a5a'), ('Amarelo','f0bb3e'),
        ('Laranxa','e6752f'), ('Mariño','25364d'), ('Porta','5b3c2c'), ('Porta verde','35594a'), ('Pel','d79a70'), ('Pel escura','9a6444'),
        ('Pelo','3a2a22'), ('Goma','2a2a2e'), ('Carena','8f3b2e'), ('Rosa forte','d8708c'), ('Lila','9d8fc0'), ('Corda','8a7457')):
    surface(name,tone,.55)
surface('Ferro','2e3335',.42,.4)
surface('Inox','c3c9cb',.25,.7)
surface('Latón','e3a953',.36,.51)
surface('Marfil','f4e6cc',.45,glow=.42)
surface('Índigo','244c65',.68,texture=('387894',(8.,2.,3.),.018))
surface('Patina','45796b',.41,.22,('274049',(3.,7.,5.),.011))
surface('Aceiro','6f7679',.36,.5)
surface('Granito negro','2b2c31',.22,.1)
surface('Cristal','2f4350',.2,.3)
surface('Farol','ffd693',.32,glow=6.)
surface('Lámpada','ffe7b2',.32,glow=7.)
surface('Vermella de sinal','ff3a2c',.32,glow=6.)
surface('Verde de sinal','36e79a',.32,glow=5.)

city_paving(material('Lousa'),.7,.46,radians(22.))

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
bs = surface('Vidreira','3b404a',.3,.15,('22242e',(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffb765')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.25,'day':0.,'evening':.2,'dusk':.9,'night':1.7}[phase],frame)

for family,tones in (
        ('Piñeiro',('1e3a2b','28492f','37593a','4a6c40','638048','82944f','a2ab62')),
        ('Carballo',('2b452a','3a5830','4d6e37','638541','7c9a4d','97ad5a','b4c06d')),
        ('Oliveira',('5a6a52','6b7b5e','7d8d6c','91a07e','a6b392','bcc6a8','d0d7be')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','e0668a','f0a2b8','8d8fd0')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]

# --- Plan geometry ---------------------------------------------------------------------------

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


def inside(loop, x, d, margin=0.):
    return all(u*x+v*d-c >= margin for u,v,c in sides(loop))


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


def plots(loop, rng, plot=6., lanes=True):
    """Divide a quarter into blocks along narrow lanes and each block into houses."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.72,1.5):
        return [loop]
    gap = 0. if not lanes else rng.uniform(1.05,1.4) if size > 110 else rng.uniform(.8,1.05) if size > 34 else 0.
    return [house for part in cut(loop,rng,gap) for house in plots(part,rng,plot,lanes)]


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


# --- The lie of the land ---------------------------------------------------------------------

def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


# The waterfront from the marina in front to Bouzas, with the dock of O Berbés cut into it.
shore = [(-90.,18.6),(-55.,17.4),(-42.,16.4),(-30.,15.2),(-20.,14.),(-12.,12.8),(-.6,11.2),(-.5,8.6),(4.2,6.2),(6.6,4.6),(8.4,1.6),
         (10.6,-.6),(13.2,-.9),(14.2,.2),(17.8,6.9),(20.6,7.3),(26.,6.2),(32.,4.4),(38.,2.4),(43.,-.6),(47.5,-4.),(49.6,-9.)]
brow = [(-90.,9.2),(-34.,7.5),(-22.,7.7),(-6.,7.5),(0.,6.5),(6.,3.),(12.,-2.6),(20.,-5.),(32.,-7.),(90.,-9.)]
steep = [(-90.,2.7),(-30.,2.4),(-19.,1.2),(0.,1.2),(8.,1.6),(14.,2.6),(90.,3.)]
castro = -11.2, 37.4
pier = [(8.8,-1.6),(25.6,5.1),(24.3,8.5),(5.6,4.)]


def across(line, d):
    for (a,x),(b,y) in zip(line,line[1:]):
        if d <= b:
            return x+(y-x)*(d-a)/(b-a)
    return line[-1][1]


def knoll(x, d):
    """How far the Castro hill rises above the city."""
    return 3.8*ease(1.34-1.34*hypot((x-castro[0])/9.2,(d-castro[1])/9.2))


def ground(x, d):
    """The old town on its terrace, the quays at the water and the Castro hill behind them."""
    w = across(steep,d)
    t = ease((across(brow,d)+w-x)/(2.*w))
    top = (1.3*ease((-7.4-x)/12.)*(1.-ease((d-8.)/22.))-1.1*ease((-15.4-d)/8.)-2.3*ease((d-9.)/26.))
    return quay+(top-quay)*t+knoll(x,d)


def far(d):
    """How much the city and the boats shrink on their way to the horizon."""
    return 1.-.6*ease((d-6.)/50.)**.75

# --- Masonry ---------------------------------------------------------------------------------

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


def spandrel(f, width, head, rise, thickness, mat, top, n=9):
    """Solid stone above a passable opening, including the curved soffit."""
    points, faces = [], []
    for i in range(n+1):
        x, z = -width*.5*cos(pi*i/n), head+rise*sin(pi*i/n)
        points += [(x,0.,z),(x,0.,top),(x,thickness,top),(x,thickness,z)]
        if i:
            faces += [(4*i-4+j,4*i+j,4*i+(j+1)%4,4*i-4+(j+1)%4) for j in (0,2,3)]
    f.shape(points,faces,mat)


pairs = {'Tella':'Tella clara','Tella vella':'Tella vella clara','Tella parda':'Tella parda clara'}


def roof(f, loop, z, slope, gables=(), mat='Tella', over=.11, gable_over=.05):
    """A tiled roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    lines = sides(loop)
    rising = [i for i in range(len(loop)) if i not in gables]
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for i,(u,v,c) in enumerate(lines):
        wide = half(wide,-u,-v,(over if i in rising else gable_over)-c)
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
                f.tube((*a,z+slope*(u*a[0]+v*a[1]-c)+.012),(*b,z+slope*(u*b[0]+v*b[1]-c)+.012),.034,pairs.get(mat,mat),n=4)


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

grid, west, south = .2, -40., -80.
roofs = np.full((420,680),-9.)


def mark(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(419,int((v-west)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(679,int((v-south)/grid))) for v in (min(ds),max(ds))]
    x = west+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def height(x, d):
    i, j = int((x-west)/grid), int((d-south)/grid)
    return roofs[i,j] if 0 <= i < 420 and 0 <= j < 680 else -9.


def seen(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = -x, -(focus+d)
    n = hypot(u,v)
    return all(z+.268*s+slack > height(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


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

# --- Houses ----------------------------------------------------------------------------------

def window(f, x, z, w, h, rng, detail=True):
    """White sashes in a granite surround."""
    if detail:
        f.box(x,-.006,z+h*.5,w+.13,.036,h+.13,'Granito')
        panel(f,x,-.027,z+h*.5,w,h,'Branco')
        glass = vidro(rng)
        for i in (-1,1):
            for k,(t,s) in enumerate(((.3,.52),(.79,.36))):
                panel(f,x+i*w*.235,-.03,z+h*t,w*.41,h*s,glass)
    else:
        panel(f,x,-.012,z+h*.5,w+.08,h+.08,'Granito')
        panel(f,x,-.016,z+h*.5,w*.86,h*.9,vidro(rng))


def gallery(f, x, z, w, h, rng):
    """A glazed white gallery, the mark of a Galician port."""
    f.box(x,-.13,z+h*.5,w,.26,h,'Branco')
    f.box(x,-.15,z-.03,w+.08,.34,.06,'Granito')
    f.box(x,-.14,z+h+.02,w+.07,.32,.045,'Branco')
    n = max(3,round(w/.17))
    for i in range(n):
        glass = vidro(rng)
        for t,s in ((.42,.26),(.74,.28)):
            panel(f,x+w*((i+.5)/n-.5),-.264,z+h*t,w/n*.74,h*s,glass)
        panel(f,x+w*((i+.5)/n-.5),-.263,z+h*.15,w/n*.7,h*.17,'Cal')
    for s in (-1,1):
        g = f.child(x+s*w*.5,-.13,0.,90.*s)
        for t,k in ((.42,.26),(.74,.28)):
            panel(g,0.,-.004,z+h*t,.17,h*k,vidros[1])


def balcony(f, x, z, w, rng, flowers=True):
    f.box(x,-.11,z-.03,w,.24,.06,'Granito')
    f.box(x,-.215,z+.24,w,.02,.02,'Ferro')
    n = max(4,round(w/.085))
    for i in range(n+1):
        panel(f,x+w*(i/n-.5),-.215,z+.12,.014,.24,'Ferro')
    for s in (-1,1):
        f.box(x+s*w*.5,-.11,z+.24,.018,.22,.018,'Ferro')
        f.box(x+s*w*.5,-.21,z+.12,.02,.02,.24,'Ferro')
    if flowers:
        g = f.child(name='Terrace flowers • balcóns')
        for i in range(rng.randint(2,4)):
            g.lump(x+w*rng.uniform(-.4,.4),-.23,z+.2,.06,.05,.06,rng.choice(('Carballo 4','Flor 0','Flor 1','Carballo 3','Flor 2')),rng,n=5,bands=2)


def front(f, a, b, eave, rng, style, near=True):
    """Doors, windows, balconies and galleries on the part of a wall that the camera sees."""
    look = facing(a,b)
    if look < .13:
        return
    g, w = wall(f,a,b)
    if w < .6:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    foot = ground(ox+ud*.2,od-ux*.2)
    floors = max(1,round((eave-foot)/(style['storey']+.01)))
    step, detail = (eave-foot-.1)/floors, near and look > .3
    bays = max(1,int(w/(.64 if look > .3 else .9)))
    def open_at(u, z):
        x, d = ox+ux*u+ud*.13, od+ud*u-ux*.13
        return height(x,d) < z and seen(x,d,z+.3)
    glazed = {j for j in range(1,floors) if rng.random() < style['gallery']} if detail and w > .9 else set()
    for j in range(floors):
        z = foot+step*j
        if j in glazed and open_at(0.,z+.2):
            gallery(g,0.,z+.08,w*rng.choice((.94,.94,.7)),step*.84,rng)
            continue
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not open_at(u,z+.3) or rng.random() < .07:
                continue
            if not j:
                k = rng.random()
                if k < .4:
                    arch(g.child(u,0.,z),.34,.46,.13,.05,'Granito',rng.choice(('Porta','Porta verde',vidros[4],vidros[3],vidros[5])),n=6)
                elif k < .72:
                    g.box(u,-.006,z+.32,.42,.036,.7,'Granito')
                    panel(g,u,-.027,z+.3,.3,.58,rng.choice(('Porta','Porta verde','Azul',vidros[4],vidros[5],vidros[3])))
                else:
                    window(g,u,z+.3,.24,.32,rng,detail)
            elif detail and w/bays > .55 and rng.random() < style['balcony']:
                window(g,u,z+.08,.25,.56,rng)
                balcony(g,u,z+.06,.5,rng,rng.random() < .4)
            else:
                window(g,u,z+.24,.24,.42,rng,detail)
    if detail:
        g.box(0.,-.02,eave-.03,w,.08,.07,'Granito')
        if rng.random() < .4:
            u = rng.choice((-1,1))*(w*.5-.06)
            g.tube((u,-.035,foot),(u,-.035,eave-.05),.016,'Zinc',n=4)




def azotea(f, lot, z, tone, rng):
    """A flat roof with a parapet, washing on a line, pots and a tank."""
    lines = sides(lot)
    inner = []
    for i,p in enumerate(lot):
        (a,b,_), (c,e,_) = lines[i-1], lines[i]
        k = .1/max(.3,1.+a*c+b*e)
        inner.append((p[0]+k*(a+c),p[1]+k*(b+e)))
    top = z+.28
    for i in range(len(lot)):
        j = (i+1)%len(lot)
        f.face([(*lot[i],z),(*lot[j],z),(*lot[j],top),(*lot[i],top)],tone)
        f.face([(*lot[i],top),(*lot[j],top),(*inner[j],top),(*inner[i],top)],'Granito')
        f.face([(*inner[j],z+.02),(*inner[i],z+.02),(*inner[i],top),(*inner[j],top)],tone)
    f.face([(*p,z+.02) for p in inner],'Terraza')
    x, d = middle(lot)
    a, b = max(zip(lot,lot[1:]+lot[:1]),key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    g = f.child(x,d,z+.02,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = min(.46*hypot(b[0]-a[0],b[1]-a[1]),1.1)
    g.box(-.6*n,.3,.34,.62,.5,.68,tone)
    g.box(-.6*n,.3,.7,.7,.58,.05,'Granito')
    panel(g,-.6*n,.045,.28,.24,.5,'Porta verde')
    for s in (-.18,1.):
        g.tube((s*n,-.12,0.),(s*n,-.12,.5),.014,'Ferro',n=4)
    g.tube((-.18*n,-.12,.48),(n,-.12,.48),.006,'Ferro',n=3)
    for i in range(5):
        w = .2*n
        panel(g,n*(-.06+.22*i),-.12,.36,w*.82,.23,rng.choice(('Branco','Branco','Azul claro','Vermello','Rosa forte','Amarelo','Verde')))
    pots = g.child(name='Terrace flowers • balcóns')
    for i in range(3):
        g.tube((n*(.1+.3*i),-.42,0.),(n*(.1+.3*i),-.42,.13),.06,'Barro',.08,n=6)
        pots.lump(n*(.1+.3*i),-.42,.21,.1,.1,.11,rng.choice(('Carballo 3','Flor 0','Flor 1','Carballo 4')),rng,n=6,bands=3)


def aerial(f, x, d, z, rng):
    """A television aerial, there is one on every ridge."""
    g = f.child(x,d,z,rng.uniform(-40.,40.))
    g.tube((0.,0.,-.1),(0.,0.,.8),.013,'Ferro',n=3)
    g.tube((-.24,0.,.74),(.24,0.,.74),.01,'Ferro',n=3)
    for i in range(5):
        g.tube((-.2+.1*i,-.1,.74),(-.2+.1*i,.1,.74),.007,'Ferro',n=3)


def house(f, lot, eave, rng, tone, near, style):
    """One house of the old town: granite or plaster below a low tiled roof."""
    x, d = middle(lot)
    foot = [ground(*p) for p in lot]
    low = min(foot)-.35
    lines = sides(lot)
    pitch = style['pitch']
    # The longest side that looks out on a street carries the eaves, its neighbours are party walls.
    span = [hypot(b[0]-a[0],b[1]-a[1])*(.4 if height((a[0]+b[0])*.5-u*.4,(a[1]+b[1])*.5-v*.4) > eave-.8 else 1.)
            for (a,b),(u,v,_) in zip(zip(lot,lot[1:]+lot[:1]),lines)]
    main = max(range(len(lot)),key=span.__getitem__)
    gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < style['gabled'] else set()
    rising = [i for i in range(len(lot)) if i not in gables]
    if len(rising) < 2:
        gables, rising = set(), list(range(len(lot)))
    for i,(a,b) in enumerate(zip(lot,lot[1:]+lot[:1])):
        crest = [(p,q,eave+pitch*h) for p,q,h in gable(lines,rising,a,b)] if i in gables else []
        f.face([(*a,low),(*b,low),(*b,eave),*reversed(crest),(*a,eave)],tone)
    flat = not gables and rng.random() < style['flat']/(1.-style['gabled'])
    if flat:
        azotea(f,lot,eave,tone,rng)
    else:
        roof(f,lot,eave,pitch,gables,rng.choice(style['roofs']))
    if not in_view(x,d,eave):
        return
    for a,b in zip(lot,lot[1:]+lot[:1]):
        front(f,a,b,eave,rng,style,near)
    if flat:
        return
    # Chimneys and skylights.
    ridge = eave+pitch*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    if rng.random() < .7:
        px, pd = x+rng.uniform(-.4,.4), d+rng.uniform(-.4,.4)
        if inside(lot,px,pd,.3):
            f.box(px,pd,ridge+.05,.24,.2,.62,rng.choice(('Cal','Cachote gris','Terra')))
            f.box(px,pd,ridge+.38,.31,.27,.05,'Granito')
            f.box(px,pd,ridge+.45,.15,.13,.09,'Barro')
    if near and rng.random() < .3:
        aerial(f,x,d,ridge,rng)
    # A skylight in the slope that faces the camera.
    i = min(rising,key=lambda i: lines[i][1]*-1.)
    u, v, c = lines[i]
    if near and v > .5 and rng.random() < .09:
        t, s = .5*max(u*a+v*b-c for a,b in lot)*.62, x*v-d*u+rng.uniform(-.5,.5)
        corners = [(s+p*.15,t+q*.17) for p,q in ((-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9))]
        if all(inside(lot,k*v+u*(r+c),v*(r+c)-k*u,.12) for k,r in corners):
            for grow,lift,mat in ((1.35,.05,'Zinc'),(1.,.06,'Cristal')):
                f.face([((s+(k-s)*grow)*v+u*(t+(r-t)*grow+c),v*(t+(r-t)*grow+c)-(s+(k-s)*grow)*u,eave+pitch*(t+(r-t)*grow)+lift) for k,r in corners],mat)

# --- The co-cathedral ------------------------------------------------------------------------

wide, long, tall = 7.3, 12.4, 5.          # its plain granite body, up to the cornice


def pilaster(f, x, z0, z1, w, out=.07):
    f.box(x,-out*.5,(z0+z1)*.5,w,out,z1-z0,'Perpiaño')
    f.box(x,-out*.5,z1-.035,w+.05,out+.05,.06,'Cornixa')


def stone_cross(f, x, d, z, h):
    f.box(x,d,z+h*.5,.075,.07,h,'Granito')
    f.box(x,d,z+h*.68,h*.52,.066,.075,'Granito')


def octagon(r, c):
    """A square of half width r with its corners cut off."""
    k = r-c
    return [(-k,-r),(k,-r),(r,-k),(r,k),(k,r),(-k,r),(-r,k),(-r,-k)]


def cornice(f, r, c, z, h, out):
    """A dark moulding that steps out above every corner pier."""
    prism(f,octagon(r+out*.45,c),z,z+h*.4,'Granito')
    prism(f,octagon(r+out,c+.02),z+h*.4,z+h,'Cornixa')
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a+45.)
        g.box(0.,-(r-c*.5)*1.414-out*.55,z+h*.68,.62*c+.16,out*1.1,h*.66,'Cornixa')


def bell_tower(f, clock):
    """Clock stage, open belfry, a lesser bell stage and a fluted stone cupola. f stands on the cornice."""
    r, c = .74, .27
    prism(f,octagon(r,c),-.3,.84,'Perpiaño')
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a).child(0.,-r)
        for s in (-1,1):
            g.box(s*.375,-.03,.42,.17,.06,.84,'Perpiaño')
            g.box(s*.375,-.03,1.82,.17,.06,1.5,'Perpiaño')
        n, face = 18, clock and a in (0,3)
        g.face([(.255*cos(2*pi*i/n),-.05,.44+.255*sin(2*pi*i/n)) for i in range(n)],'Cornixa')
        g.face([(.215*cos(2*pi*i/n),-.056,.44+.215*sin(2*pi*i/n)) for i in range(n)],'Marfil' if face else 'Perpiaño')
        if face:
            g.tube((0,-.054,.44),(0,-.083,.44),.023,'Latón',n=8)
            for i in range(12):
                t = pi*i/6
                g.beam((.143*cos(t),-.063,.44+.143*sin(t)),(.195*cos(t),-.063,.44+.195*sin(t)),.023,.008,'Ferro')
            g.beam((0.,-.073,.44),(-.085,-.073,.5),.032,.01,'Ferro')
            g.beam((0.,-.076,.44),(.05,-.076,.6),.027,.009,'Ferro')
        else:
            g.face([(.07*cos(2*pi*i/8),-.062,.44+.07*sin(2*pi*i/8)) for i in range(8)],'Cornixa')
        # The arch of the belfry, open all the way through.
        spandrel(g,.52,2.1,.26,.26,'Perpiaño',2.62,n=10)
        arch(g.child(0.,-.002,1.05),.52,1.05,.26,.055,'Granito',n=10)
        g.box(0.,-.03,2.44,.12,.07,.16,'Granito')
        g.box(0.,.08,1.32,.52,.1,.045,'Granito')
        for i in range(5):
            g.box((i-2)*.1,.08,1.19,.045,.05,.24,'Granito')
    cornice(f,r,c,.84,.19,.19)
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a)
        prism(g,[(.26,-r),(r-c,-r),(r,-(r-c)),(r,-.26),(.48,-.26),(.26,-.48)],1.02,2.62,'Perpiaño')
        # Flat panels on the slanting corners.
        h = f.child(0.,0.,0.,90.*a+45.).child(0.,-(r-c*.5)*1.414)
        for z,k in ((1.5,.72),(2.2,.42)):
            h.box(0.,-.012,z,.24,.03,k,'Perpiaño escuro')
    f.box(0.,0.,1.04,1.02,1.02,.04,'Sombra')
    lathe(f,[(1.44,.235),(1.49,.232),(1.52,.201),(1.56,.171),(1.78,.145),(1.87,.07),(1.919,.058)],'Patina',14)
    lathe(f,[(1.46,.24),(1.484,.232)],'Latón',14)
    f.tube((-.435,0,1.98),(.435,0,1.98),.043,'Ferro',n=6)
    f.prism([(-.2,1.88),(.2,1.88),(.13,2.3),(0.,2.36),(-.13,2.3)],-.05,.1,'Madeira')
    cornice(f,r,c,2.6,.2,.2)
    q, e = .6, .21
    prism(f,octagon(q,e),2.78,3.62,'Perpiaño')
    for a in range(4):
        g = f.child(0.,0.,0.,90.*a).child(0.,-q)
        arch(g.child(0.,-.002,2.94),.25,.3,.125,.05,'Granito','Sombra',n=8)
        for s in (-1,1):
            g.box(s*.3,-.022,3.2,.14,.044,.8,'Perpiaño')
    cornice(f,q,e,3.58,.17,.17)
    # Sixteen fluted ribs make up the cupola.
    n, rows = 48, ((3.74,.6),(3.86,.6),(4.,.56),(4.13,.48),(4.24,.35),(4.32,.18))
    ring = [(cos(2*pi*i/n)*(1.+.05*abs(sin(8*pi*i/n))),sin(2*pi*i/n)*(1.+.05*abs(sin(8*pi*i/n)))) for i in range(n)]
    f.shape([(p*u,p*v,z) for z,p in rows for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)]+[tuple(range(n*5,n*6))],'Cornixa')
    lathe(f,[(4.28,.2),(4.36,.2),(4.38,.1),(4.45,.15),(4.5,.08),(4.72,.07),(4.76,.13),(4.84,.15),(4.91,.09),(4.93,.03)],'Granito',10)
    f.tube((0.,0.,4.9),(0.,0.,5.62),.02,'Ferro',.014,n=5)
    f.beam((-.15,0.,5.4),(.15,0.,5.4),.034,.03,'Ferro')


def portal(f):
    """A deep recess with one plain door, a white tablet and a grille in a half-moon under a great arch."""
    f.box(0.,-.035,2.98,2.3,.09,.09,'Granito')
    g = f.child(0.,0.,3.03)
    arch(g,1.92,.02,.96,.15,'Granito','Perpiaño escuro',n=18,depth=.5)
    arch(g.child(0.,-.02),1.36,.02,.68,.05,'Perpiaño',n=14)
    arch(g.child(0.,-.014,.04),.94,.0,.47,.05,'Granito','Vidreira',n=14)
    for i in range(1,8):
        t = pi*i/8
        g.beam((.1*cos(t),-.034,.04+.1*sin(t)),(.45*cos(t),-.034,.04+.45*sin(t)),.018,.012,'Granito')
    for q in (.2,.33):
        g.line([(q*cos(pi*i/8),-.034,.04+q*sin(pi*i/8)) for i in range(9)],.009,'Granito',n=3)
    for z,w,h,d,mat in ((2.52,1.66,.68,.04,'Granito'),(2.52,1.5,.54,.05,'Perpiaño'),(2.5,.92,.26,.07,'Branco')):
        f.box(0.,-d*.5,z,w,d,h,mat)
    f.box(0.,-.17,2.02,1.72,.34,.07,'Cornixa')
    f.prism([(-.8,2.05),(.8,2.05),(.72,2.13),(-.72,2.13)],-.3,.3,'Zinc')
    for s in (-1,1):
        f.box(s*.62,-.09,1.76,.15,.18,.44,'Granito')
        f.box(s*.62,-.05,1.44,.13,.1,.24,'Granito')
        f.box(s*.48,-.04,.96,.12,.08,1.42,'Granito')
    f.box(0.,-.04,1.68,1.08,.08,.13,'Granito')
    f.box(0.,-.012,.94,.84,.03,1.4,'Porta')
    for x in (-.2,.2):
        for z,h in ((.578,.372),(1.02,.46)):
            f.box(x,-.03,z,.28,.022,h,'Madeira')
            f.box(x,-.045,z,.216,.016,h-.07,'Porta')
        f.tube((x*.318,-.026,.899),(x*.318,-.081,.899),.029,'Latón',n=8)
        f.line([(x*.318+.033*cos(i*pi/5),-.083,.863+.04*sin(i*pi/5)) for i in range(11)],.009,'Latón',n=4)
    f.box(0.,-.034,1.48,.74,.02,.2,'Madeira')
    f.lump(0.,-.2,1.8,.045,.045,.07,'Farol',n=6,bands=3)


def reloxo(f):
    """A decliner: unequal hour angles and a tilted style on the right return.
    The face is turned towards the camera to keep it in view."""
    f.box(0,0,0,1.012,.044,1.121,'Cornixa')
    f.box(0,-.026,0,.974,.027,1.043,'Granito')
    f.box(0,-.046,.564,1.077,.118,.048,'Perpiaño')
    f.box(0,-.047,-.543,1.062,.122,.069,'Perpiaño escuro')
    f.box(0,-.039,.358,.898,.013,.018,'Bronce')
    origin = (-.092,-.051,.276)
    for i,angle in enumerate((-71,-51,-33,-19,-7,3,13,22,33,47,64,84)):
        a = radians(angle)
        u,v = sin(a),cos(a)
        length = min((.517 if u>0 else .33)/abs(u),.724/v)
        end = (origin[0]+u*length,-.055,origin[2]-v*length)
        f.beam(origin,end,.014,.008,'Bronce')
        f.tube(end,(end[0],-.067,end[2]),.026 if i%3==2 else .018,'Ferro',n=5)
    f.tube(origin,(origin[0],-.07,origin[2]),.066,'Latón',n=12)
    f.tube(origin,(.027,-.419,-.123),.019,'Ferro',.011,n=6)
    f.tube((.047,-.048,-.167),(.006,-.371,-.063),.013,'Ferro',n=5)


def modillions(f, a, b, n):
    """Brackets under a cornice, along the line from a to b."""
    for i in range(n):
        t = (i+.5)/n
        f.box(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,.11,.2,.08,'Cornixa')


def cathedral():
    f = nave
    for i,(w,l) in enumerate(((9.3,1.7),(8.8,1.3),(8.3,.9))):
        f.box(.25,.4-l*.5,.05+.09*i,w,l,.1+.18*i-.09*i,'Lousa clara')
    middle_d = long*.5
    for z,h,e,mat in ((2.2,4.4,0.,'Perpiaño'),(.36,.24,.14,'Granito'),(4.46,.11,.09,'Granito'),(4.63,.28,0.,'Perpiaño'),(4.8,.07,.2,'Granito'),(4.915,.17,.44,'Cornixa')):
        f.box(0.,middle_d,z,wide+e,long+e,h,mat)
    # The middle stands forward and carries the pediment.
    c, half_c, out = f, 2.45, .17
    for s in (-1,1):
        c.box(s*(half_c+1.15)*.5,-out*.5+.05,2.2,half_c-1.15,out+.1,4.4,'Perpiaño')
        c.box(s*(half_c+1.15)*.5,-out*.5+.03,.36,half_c-1.15+.05,out+.2,.24,'Granito')
        c.box(s*1.86,-out-.012,2.45,.92,.03,3.7,'Perpiaño')
    c.box(0.,-out*.5+.05,4.3,2.3,out+.1,.2,'Perpiaño')
    # Butt the four projecting courses against the matching courses
    # on the nave. Their horizontal faces used to occupy the same plane.
    for z,h,e,lip,mat in ((4.46,.11,.045,.045,'Granito'),(4.63,.28,0.,0.,'Perpiaño'),
                          (4.8,.07,.1,.1,'Granito'),(4.915,.17,.3,.22,'Cornixa')):
        c.box(0.,-(out+e+lip)*.5,z,2*half_c+2*e,out+e-lip,h,mat)
    for x in (-1.5,1.5):
        panel(c,x,-out-.004,4.62,.16,.12,'Sombra')
    modillions(c,(-half_c-.12,-out-.16,4.79),(half_c+.12,-out-.16,4.79),17)
    for s in (-1,1):
        modillions(c,(s*3.2,-.13,4.79),(s*3.75,-.13,4.79),2)
    rise = 1.46
    # The stone core reaches into the sloping cornice at both corners
    # and into the nave roof behind it. No band of sky under the eaves.
    run = half_c+.36
    c.prism([(-run+.021,4.976),(run-.021,4.976),(0.,5.+rise+.011)],-out,1.999+out,'Perpiaño')
    for s in (-1,1):
        a, b = (s*run,.77,5.03), (0.,.77,5.03+rise)
        c.beam(a,b,.15,2.38,'Cornixa')
        c.beam((a[0]*.99,.8,a[2]+.1),(0.,.8,b[2]+.1),.05,2.3,'Zinc')
        for i in range(9):
            t = (i+.75)/9.5
            c.box(a[0]*(1.-t),-out-.105,5.02+rise*t-.1,.11,.243,.09,'Cornixa')
    c.box(0.,-out-.03,5.66,.42,.08,.3,'Granito')
    for i in range(-4,5):
        a = radians(14*i)
        c.beam((0.,-out-.077,5.57),(.164*sin(a),-out-.077,5.59+.163*cos(a)),.019,.023,'Cornixa')
    # A low tiled roof covers the three naves at once.
    roof(f,[(-wide*.5,1.95),(wide*.5,1.95),(wide*.5,long),(-wide*.5,long)],5.,.36,(0,2),over=.2)
    for d in (1.95,long):
        f.face([(-wide*.5,d,5.),(wide*.5,d,5.),(0.,d,5.+.36*wide*.5)][::1 if d < 5. else -1],'Perpiaño escuro')
    for s in (-1,1):
        g = f.child(s*wide*.5,middle_d,0.,90.*s)
        modillions(g,(-long*.5+.1,-.13,4.79),(long*.5-.1,-.13,4.79),40 if s < 0 else 0)
        for i in range(6):
            pilaster(g,(i-2.5)*2.12,.48,4.4,.42,.09)
        for i in range(5):
            x = (i-2)*2.12
            arch(g.child(x,0.,3.2),1.04,.0,.52,.08,'Granito','Vidreira',n=10)
            for k in (-.2,.2):
                g.box(x+k,-.03,3.42,.05,.05,.44,'Granito')
            if i%2:
                g.box(x,-.02,1.66,.62,.05,.92,'Granito')
                panel(g,x,-.05,1.66,.44,.72,'Vidreira')
        if s < 0:
            arch(g.child(0.,0.,.3),.62,1.,.31,.09,'Granito','Porta',n=8)
            g.box(0.,-.3,.14,1.3,.6,.28,'Lousa clara')
    portal(f)
    reloxo(f.child(3.05,-.008,3.312))
    for s in (-1,1):
        bell_tower(f.child(s*2.72,.98,tall),s > 0)
        # Lanterns either side of the entrance.
        x = 1.316*s
        f.line([(x,-.19,2.296),(x,-.456,2.296),(x,-.456,2.195)],.024,'Ferro',n=5)
        lathe(f.child(x,-.456),[(1.92,.068),(2.146,.106)],'Farol',4,pi/4)
        lathe(f.child(x,-.456),[(2.142,.152),(2.224,.039)],'Ferro',4,pi/4)
        f.light('Entrada',(x,-.476,2.033),5.7,.17,'ffd197')


def floodlights():
    f = nave
    for x in (-2.7,2.7):
        f.light('Fachada',(x*1.15,-3.9,.15),100.,.4,'ffd3a0',(x*.8,0.,3.4))
        f.light('Campanario',(x,.98,6.2),9.,.12,'ffc27c')
        f.light('Cúpula',(x*.3,-.5,6.7),54.,.2,'ffd3a0',(x,.6,8.2))
        f.light('Torre',(x*1.7 if x < 0 else x*.2,-1.4,5.3),34.,.2,'ffcf98',(x,.6,7.4))
    f.light('Pórtico',(0.,-2.6,.15),20.,.3,'ffd3a0',(0.,0.,2.8))
    for d in (3.4,9.2):
        f.light('Nave',(-6.6,d,.3),42.,.35,'ffcb92',(-3.7,d+.6,2.8))

# --- Boats -----------------------------------------------------------------------------------

def hull(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madeira'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Carena',paint,paint,stripe,stripe,'Madeira')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def trawler(f, l, paint, rng):
    """A Berbés trawler: wheelhouse forward, gantry, net drum and a pile of nets."""
    hull(f,l,.32*l,paint,'Branco',1.3)
    f.box(.1*l,0.,.2*l,.24*l,.2*l,.16*l,'Branco')
    f.box(.1*l,0.,.29*l,.29*l,.24*l,.025*l,paint)
    for s in (-1,1):
        panel(f.child(.1*l,s*.1*l,0.,90.+90.*s),0.,-.004,.225*l,.17*l,.06*l,vidros[4])
    panel(f.child(.22*l,0.,0.,90.),0.,-.004,.225*l,.15*l,.06*l,vidros[2])
    for s in (-1,1):
        f.tube((-.36*l,s*.11*l,.12*l),(-.32*l,s*.07*l,.44*l),.012*l,'Laranxa',n=4)
    f.tube((-.32*l,-.07*l,.44*l),(-.32*l,.07*l,.44*l),.012*l,'Laranxa',n=4)
    f.tube((-.22*l,-.09*l,.17*l),(-.22*l,.09*l,.17*l),.045*l,'Verde',n=7)
    f.tube((.04*l,0.,.3*l),(.02*l,0.,.62*l),.01*l,'Branco',n=5)
    f.lump(.02*l,0.,.62*l,.016*l,.016*l,.016*l,'Lámpada',n=5,bands=2)
    f.lump(-.08*l,0.,.13*l,.07*l,.08*l,.05*l,rng.choice(('Azul claro','Verde','Laranxa')),rng,n=7,bands=2)


def yacht(f, l, stripe, wind=1., sails=True):
    hull(f,l,.29*l,'Branco',stripe,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'Branco')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Cristal')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.2*l),.01*l,'Inox',.005*l,n=4)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*wind,.26*l),.012*l,'Inox',n=4)
    if not sails:
        f.tube((.05*l,0.,.27*l),(-.36*l,.045*l*wind,.285*l),.024*l,stripe,n=5)
        for s in (-1,1):
            f.tube((.06*l,0.,1.18*l),(.5*l if s > 0 else -.48*l,0.,.13*l),.004*l,'Inox',n=3)
        return
    for start,end,foot,head,mat in ((.05,-.4,.28,1.16,'Branco'),(.48,.09,.18,1.08,'Branco')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,wind*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],stripe if j == 1 else mat)


def ferry(f, l, band='Azul', tone='Branco'):
    """The catamarans to Cangas and the Cíes, with an open upper deck."""
    for s in (-1,1):
        hull(f.child(0.,s*.11*l),l,.1*l,tone,band,.8)
    f.box(-.04*l,0.,.1*l,.82*l,.3*l,.05*l,tone)
    f.box(-.06*l,0.,.165*l,.72*l,.27*l,.08*l,tone)
    f.box(-.09*l,0.,.21*l,.68*l,.29*l,.014*l,band)
    f.box(.2*l,0.,.25*l,.13*l,.2*l,.07*l,tone)
    for s in (-1,1):
        g = f.child(-.06*l,s*.135*l,0.,90.+90.*s)
        for i in range(10):
            panel(g,(i/9-.5)*.64*l,-.005*l,.172*l,.05*l,.042*l,vidros[(3,4,5)[i%3]])
        f.box(-.12*l,s*.14*l,.262*l,.56*l,.006*l,.006*l,'Inox')
    panel(f.child(.265*l,0.,0.,90.),0.,-.004*l,.26*l,.17*l,.035*l,'Cristal')
    f.box(-.2*l,0.,.33*l,.3*l,.27*l,.01*l,tone)
    for u in (-.33,-.07):
        for s in (-1,1):
            f.box(u*l,s*.125*l,.272*l,.008*l,.008*l,.11*l,tone)
    f.tube((.16*l,0.,.28*l),(.14*l,0.,.44*l),.007*l,tone,n=4)
    f.lump(.14*l,0.,.44*l,.01*l,.01*l,.01*l,'Lámpada',n=5,bands=2)


def liner(f, l):
    """A cruise ship, bow towards +x: raked bow, tiers of lit balconies, lifeboats, bridge and funnel."""
    half_beam = .066*l
    stations = [(-.5,.8,.98),(-.46,.94,1.),(-.3,1.,1.),(.2,1.,1.),(.3,.93,1.02),(.38,.72,1.08),(.44,.45,1.16),(.485,.18,1.24),(.52,.01,1.32)]
    last = None
    for u,b,h in stations:
        rails = [(b*q,z) for q,z in ((.86,-.02*l),(.93,.006*l),(.96,.012*l),(1.,.05*l*h),(1.,.06*l*h))]
        lean = max(0.,u-.3)
        flanks = [[((u-lean*(.34*(1.-min(1.,z/(.06*l)))))*l,s*w*half_beam,z) for w,z in rails] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Carena','Mariño','Branco','Azul')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Azul claro' if u > .3 else 'Branco')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Branco')
        last = flanks
    step, tall = .0205*l, .06*l
    for k in range(8):
        a, b = -.478+.006*max(0,k-3)*2.2, .335-.004*k-.03*max(0,k-5)
        w, z = half_beam*(1.96 if k else 1.84), tall+step*k
        f.box((a+b)*.5*l,0.,z+step*.5,(b-a)*l,w,step,'Branco')
        f.box((a+b)*.5*l,0.,z+step-.006,(b-a)*l+.05,w+.07,.028,'Branco')
        n = round((b-a)*l/.25)
        for s in (-1,1):
            g = f.child((a+b)*.5*l,s*w*.5,0.,90.+90.*s)
            if k == 1:
                # Lifeboats hang in front of the promenade deck.
                panel(g,0.,-.004,z+step*.45,(b-a)*l*.94,step*.62,vidros[4])
                for i in range(9):
                    g.lump(((i+.5)/9-.5)*(b-a)*l*.86,-.09,z+step*.42,.36,.085,.09,'Laranxa',n=8,bands=4)
                    g.box(((i+.5)/9-.5)*(b-a)*l*.86,-.09,z+step*.48,.5,.12,.05,'Branco')
                continue
            for i in range(n):
                panel(g,((i+.5)/n-.5)*(b-a)*l,-.005,z+step*.46,(b-a)*l/n*.76,step*.6,vidros[(5,3,0,4,2,3,1,4,5,0)[(i*7+3*k+i//9)%10]])
        g = f.child(b*l,0.,0.,90.)
        for i in range(6):
            panel(g,(i-2.5)*w/6.6,-.005,z+step*.46,w/8.4,step*.52,vidros[(1,3,0,4,2,5)[(i+k)%6]])
    top = tall+8*step
    f.box(.262*l,0.,tall+6.5*step,.045*l,half_beam*2.36,step*.9,'Branco')
    panel(f.child(.285*l,0.,0.,90.),0.,-.006,tall+6.6*step,half_beam*2.3,step*.5,'Cristal')
    f.box(-.02*l,0.,top+.012,.22*l,half_beam*1.7,.03,'Madeira')
    f.box(-.01*l,0.,top+.034,.1*l,half_beam*.9,.02,'Azul claro')
    for x,w,h in ((.17,.1,.8),(-.36,.12,.8),(-.17,.05,1.2)):
        f.box(x*l,0.,top+h*step*.5,w*l,half_beam*1.5,h*step,'Branco')
        f.box(x*l,0.,top+h*step,w*l+.06,half_beam*1.56,.03,'Azul claro')
    f.prism([(-.31*l,top),(-.2*l,top),(-.235*l,top+.062*l),(-.315*l,top+.062*l)],-.036*l,.072*l,'Azul')
    f.prism([(-.316*l,top+.062*l),(-.234*l,top+.062*l),(-.24*l,top+.074*l),(-.318*l,top+.074*l)],-.037*l,.074*l,'Mariño')
    f.box(-.262*l,0.,top+.034*l,.05*l,.0745*l,.018*l,'Branco')
    f.tube((.2*l,0.,top),(.185*l,0.,top+.075*l),.008*l,'Branco',.004*l,n=6)
    f.box(.192*l,0.,top+.05*l,.012*l,.06*l,.006*l,'Branco')
    for x,r in ((.225,.014),(.13,.018),(-.1,.018)):
        f.lump(x*l,0.,top+step*.8+r*l,r*l,r*l,r*l,'Branco',n=9,bands=5)
    for i in range(27):
        f.lump((-.46+.029*i)*l,-half_beam*.99,top+.03,.022,.022,.022,'Lámpada',n=4,bands=2)


def crane(f, h, raised, tone):
    """Harbour gantry crane."""
    for d in (-.42,.42):
        for s in (-1,1):
            f.beam((s*.72,d,0.),(s*.36,d,.58*h),.12,.1,tone)
            f.box(s*.72,d,.07,.3,.2,.14,'Zinc')
        f.beam((-.62,d,.2*h),(.62,d,.2*h),.07,.07,tone)
        f.beam((-.68,d,.06*h),(.44,d,.45*h),.04,.05,'Zinc')
        f.beam((-1.9,d*.5,.58*h),(.9,d*.5,.58*h),.12,.09,tone)
        tip = (.9+(1.1 if raised else 2.3),d*.5,.58*h+(2. if raised else 0.))
        f.beam((.9,d*.5,.58*h),tip,.1,.08,tone)
        top = (-.1,d*.3,h)
        f.beam((-.36,d,.57*h),top,.08,.08,tone)
        f.beam((.36,d,.57*h),top,.08,.08,tone)
        for p in ((-1.8,d*.5,.6*h),tip):
            f.tube(top,p,.013,'Ferro',n=3)
    f.box(-1.3,0.,.64*h,.6,.6,.24,'Zinc')
    f.box(.5,0.,.52*h,.3,.36,.2,'Amarelo')
    f.lump(-.1,0.,h+.08,.05,.05,.06,'Vermella de sinal',n=5,bands=2)


# --- People, traffic and street furniture ------------------------------------------------------

def lamppost(f, h=1., globes=2, light=True, watts=4.):
    lathe(f,[(0.,.085*h),(.05*h,.085*h),(.08*h,.05*h),(.24*h,.022*h),(.8*h,.016*h)],'Ferro',6)
    spread = .15*h if globes == 2 else 0.
    for s in ((-1,1) if globes == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*spread,0.,.82*h)],.012*h,'Ferro',n=4)
        f.tube((s*spread,0.,.8*h),(s*spread,0.,.85*h),.02*h,'Ferro',.045*h,n=6)
        f.lump(s*spread,0.,.92*h,.068*h,.068*h,.075*h,'Farol',n=7)
    if light:
        f.light('Farol',(0.,-.02,.8*h),watts*h*h,.12*h,'ffc27c')


def person(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Branco','Branco','Azul','Vermello','Amarelo','Azul claro','Verde','Rosa forte','Lila','Mariño','Laranxa','Cal'))
    legs, skin = rng.choice(('Mariño','Mariño','Cal','Porta','Zinc')), rng.choice(('Pel','Pel','Pel','Pel escura'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Madeira','Area','Branco')),.045*h,n=6)


def crowd(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            person(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


paints = ('Branco','Branco','Branco','Zinc','Vermello','Azul','Mariño','Celeste','Amarelo','Gris')


def car(f, l, paint, van=False):
    """A small car, or one of the vans built in Vigo. Nose towards +x."""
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
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lámpada')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Vermella de sinal')


def bus(f, l):
    """The green city buses of Vitrasa."""
    f.box(0.,0.,.19*l,l,.24*l,.24*l,'Verde')
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,vidros[4])
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,'Verde')
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'Branco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Goma',n=8)


def parasol(f, r, cloth, h=.5, table=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Madeira',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 or cloth == 'Branco' else 'Branco')
    if table:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Inox',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Madeira')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Madeira')


def bench(f, w=.6):
    f.box(0.,0.,.12,w,.2,.05,'Granito')
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Granito')


# --- Planting --------------------------------------------------------------------------------

def palm(f, h, rng, near=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Casca',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Casca',r*.85,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeiras'+('' if near else ' do peirao'))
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


def tree(f, name, family, h, r, rng, count=7, flat=.62, trunk=True):
    """Broadleaf, olive or pine crown made of sprays around a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Casca',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def shrub(f, r, rng, bloom=None):
    """A clipped or flowering bush: camellias and hydrangeas grow everywhere in Vigo."""
    g = f.child(name='Terrace flowers • xardíns')
    g.lump(0.,0.,r*.8,r,r,r*.85,'Carballo %d'%rng.randint(1,3),rng,n=7)
    if bloom is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Flor %d'%bloom,rng,n=5,bands=2)

# --- Casco Vello and Porta do Sol ------------------------------------------------------------

real = curve([(3.7,-84.),(3.1,-62.),(2.5,-46.),(2.,-33.),(1.7,-23.),(1.4,-19.4)],.45)               # the lane up to the square
elduayen = curve([(-9.1,-84.),(-10.1,-62.),(-11.4,-41.),(-13.,-22.),(-14.6,0.),(-15.8,15.)],.6)    # along the edge of the old town
canovas = curve([(13.,-84.),(12.4,-60.),(11.7,-44.),(10.9,-30.),(10.1,-16.),(9.4,-7.),(8.4,-.6),(6.2,3.2),(3.4,6.4),(.2,8.2),(-2.6,10.4),(-2.8,13.4)],.6)
quarters = {
    'Triunfo': [[(-7.3,-82.),(2.5,-82.),(1.9,-61.),(-8.3,-60.)], [(-8.4,-58.8),(1.85,-59.8),(1.35,-47.6),(-9.2,-46.8)],
                [(-9.3,-45.6),(1.3,-46.4),(.95,-35.6),(-9.9,-34.4)], [(-10.,-33.2),(.9,-34.4),(.5,-21.),(-7.3,-20.6),(-10.8,-21.)]],
    'Igrexa': [[(-10.8,-19.8),(-7.7,-19.2),(-7.5,-10.4),(-11.5,-10.4)], [(-11.6,-9.2),(-7.4,-9.4),(-10.9,1.),(-11.2,6.),(-12.8,6.)]],
    'Oliva': [[(4.7,-82.),(11.5,-82.),(10.9,-61.),(4.15,-60.6)], [(4.1,-59.4),(10.8,-59.8),(10.3,-47.),(3.6,-46.6)],
              [(3.55,-45.4),(10.2,-45.8),(9.7,-34.),(3.1,-33.6)], [(3.05,-32.4),(9.6,-32.8),(8.9,-20.4),(2.8,-20.4)]],
    'Pedra': [[(6.9,-19.2),(8.8,-19.3),(8.3,-10.4),(6.8,-10.2)]],
}
blocks = {
    'Policarpo Sanz': [[(-40.,-82.),(-11.,-82.),(-11.9,-62.),(-40.,-60.)], [(-40.,-58.4),(-12.1,-60.4),(-13.,-45.),(-40.,-42.)],
                       [(-40.,-40.4),(-17.4,-42.8),(-18.4,-32.4),(-40.,-29.)]],
    'Porta do Sol': [[(-40.,-27.4),(-20.2,-30.),(-20.6,-19.4),(-40.,-17.)], [(-40.,-15.8),(-16.6,-18.4),(-17.4,-6.),(-40.,-3.6)],
                     [(-40.,-2.2),(-17.5,-4.6),(-18.3,8.),(-40.,10.)]],
}
old = dict(gallery=.2,balcony=.34,pitch=.42,gabled=.62,storey=.92,flat=.06,roofs=('Tella','Tella','Tella vella','Tella parda'))
new = dict(gallery=.5,balcony=.5,pitch=.4,gabled=.15,storey=.86,flat=.3,roofs=('Tella','Tella vella','Tella parda','Lousado'))
tones = ('Cachote','Cachote','Cachote gris','Cachote gris','Cachote dourado','Cachote dourado','Cal','Cal','Cal','Crema','Crema','Ocre','Rosa','Celeste','Verdoso','Terra')


def ribbon(f, line, r0, r1, lift, mat):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        quad = [beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0)]
        f.face([(x,d,ground(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def old_town(rng):
    """Granite and painted houses on either side of the lane that climbs to the square."""
    homes = []
    for name,loops in quarters.items():
        for loop in loops:
            for lot in plots(loop,rng):
                lot = tidy(inset(lot,.012),.42)
                if not lot or area(lot) < 1. or slim(lot):
                    continue
                x, d = middle(lot)
                near_square = d > -27. and -8. < x < 7.
                floors = rng.choice((1,2,2)) if near_square else rng.choice((2,2,3,3,3,4)) if d < -20. or x < -9. else rng.choice((2,2,3))
                eave = ground(x,d)+old['storey']*floors+rng.uniform(.05,.3)
                homes.append((name,lot,eave,rng.choice(tones)))
                mark(lot,eave)
    for name,lot,eave,tone in homes:
        x, d = middle(lot)
        house(Frame('Casco Vello • '+name),lot,eave,Random(round(97*x+13*d)),tone,-58. < d,old)


def new_town(rng):
    """The tall houses with white galleries around Porta do Sol, five and six floors high."""
    homes = []
    for name,loops in blocks.items():
        for loop in loops:
            for lot in plots(loop,rng,13.):
                lot = tidy(inset(lot,.012),.6)
                if not lot or area(lot) < 2.4 or slim(lot):
                    continue
                x, d = middle(lot)
                eave = ground(x,d)+new['storey']*rng.choice((4,4,5,5,6))+rng.uniform(.1,.3)
                homes.append((name,lot,eave,rng.choice(('Cachote dourado','Cachote','Cal','Cal','Cal','Crema','Crema','Gris','Rosa','Celeste','Ocre'))))
                mark(lot,eave)
    for name,lot,eave,tone in homes:
        x, d = middle(lot)
        house(Frame('Ensanche • '+name),lot,eave,Random(round(97*x+13*d)),tone,-58. < d and in_view(x,d,eave,0.),new)


def streets(rng):
    f = Frame('Rúas')
    ribbon(f,[p for p in real if p[1] < -24.],-.5,.5,.012,'Lousa clara')
    ways = [('Elduayen',[p for p in elduayen if p[1] < -31.]),('Elduayen',[p for p in elduayen if p[1] > -16.6]),('Cánovas',canovas)]
    # The last stretch of the lane is a flight of broad steps.
    for i in range(16):
        d = -24.1+.52*i
        p = min(real,key=lambda p: abs(p[1]-d))
        f.box(p[0],d+.27,ground(p[0],d+.27)-.2,2.05,.56,.44,'Lousa clara' if i%2 else 'Granito')
    for name,line in ways:
        half_width = 1.05
        ribbon(f,line,-half_width,half_width,.01,'Asfalto')
        for s in (-1,1):
            ribbon(f,line,s*half_width,s*(half_width+.5),.022,'Lousa clara')
        for p,q in list(zip(line,line[1:]))[::2]:
            ribbon(f,[p,q],-.02,.02,.016,'Cal')
    traffic = Frame('Tráfico')
    for _,line in ways:
        for i,p in enumerate(line):
            if p[1] < -62. or p[1] > 12. or i%2 == (i//11)%2 or -33. < p[1] < -30. and line is not canovas:
                continue
            for r,flip in ((.52,0.),(-.52,180.)):
                if rng.random() < (.42 if line is canovas else .33):
                    x, d = beside(p,r)
                    car(traffic.child(x,d,ground(x,d)+.012,degrees(p[2])+flip),.84,rng.choice(paints),rng.random() < .3)
    for line,at,r in ((elduayen,-48.4,.52),(canovas,-24.8,-.52),(elduayen,-5.6,-.52)):
        p = min(line,key=lambda p: abs(p[1]-at))
        x, d = beside(p,r)
        bus(traffic.child(x,d,ground(x,d)+.012,degrees(p[2])+(0. if r > 0 else 180.)),2.2)
    lamps = Frame('Farois')
    for name,line in ways:
        for i,p in enumerate(line):
            if name == 'Elduayen' and i%4 == 1 and p[1] > -66.:
                # Plane trees shade both pavements.
                for s in (-1,1):
                    x, d = beside(p,s*1.36)
                    tree(lamps.child(x,d,ground(x,d)),'Plane trees • Elduayen','Carballo',rng.uniform(1.5,1.8),.74,rng,6,.8)
            if i%7 == 3 and -52. < p[1] < 12.:
                x, d = beside(p,1.3 if i%2 else -1.3)
                lamppost(lamps.child(x,d,ground(x,d),degrees(p[2])+90.),1.2,light=i%14 == 3,watts=13.)
    for i,p in enumerate(real):
        if i%14 == 5 and p[1] > -56.:
            x, d = beside(p,.92 if i%28 == 5 else -.92)
            lamppost(lamps.child(x,d,ground(x,d)),1.,1,light=True,watts=13.)
    # Café tables on the wide pavement, taxis and trees on the way to the square.
    cafe = Frame('Terrazas de Elduayen')
    for i in range(20):
        p = min(elduayen,key=lambda p: abs(p[1]+15.+1.2*i))
        x, d = beside(p,-2.45-.62*(i%2))
        if i%7 != 3:
            parasol(cafe.child(x,d,ground(x,d),rng.uniform(0.,360.)),.36,('Branco','Branco','Verde','Branco','Vermello')[i//4])
    crowd('Elduayen • terrazas',[(*beside(p,rng.uniform(-3.1,-1.9)),ground(*p[:2])+.05,rng.randint(1,3)) for p in elduayen if -15. < p[1] < 9. and rng.random() < .5],rng)
    for i in range(6):
        d = -42.4+1.75*i
        car(traffic.child(-15.9+.02*i,d,ground(-15.9,d)+.01,4.),.84,rng.choice(('Branco','Branco','Zinc','Azul')),i%3 == 1)
        if i%2:
            tree(cafe.child(-14.6,d+.8,ground(-14.6,d)),'Plane trees • Elduayen','Carballo',1.7,.8,rng,7,.8)
    # Strings of bulbs hang over the lane that leads up to the church.
    for i,p in enumerate(real):
        if i%7 == 2 and -58. < p[1] < -21.:
            (a,b), (c,e) = beside(p,-1.25), beside(p,1.25)
            line = [(a+(c-a)*t,b+(e-b)*t,ground(*p[:2])+2.3-1.5*t*(1.-t)) for t in (k/8. for k in range(9))]
            lamps.line(line,.007,'Ferro',n=3)
            for q in line[1:-1]:
                lamps.lump(q[0],q[1],q[2]-.05,.034,.034,.045,'Lámpada',n=5,bands=2)
    crowd('Rúa Real • xente',[(*beside(p,rng.uniform(-.7,.7)),ground(*p[:2])+.03,rng.randint(1,3)) for p in real if p[1] > -58. and rng.random() < .3],rng)
    crowd('Elduayen • xente',[(*q,ground(*q)+.03,rng.randint(1,3)) for q in (beside(p,rng.choice((-1.3,1.3))) for p in elduayen if -50. < p[1] < 10. and rng.random() < .34)],rng)


# --- The square ------------------------------------------------------------------------------

terrace = [(-7.4,-16.2),(6.6,-16.2),(6.5,-4.),(5.3,0.),(1.7,5.6),(-2.,8.4),(-10.6,4.4),(-9.2,-6.)]


def ostras(rng):
    """Four oyster sellers from Rúa Pescadería, brought up to the square."""
    f = Frame('A Pedra • ostras',1.314,-10.701,.031,22.)
    for i in range(4):
        g = f.child(1.115*i)
        colour = 'Índigo' if i%2==0 else 'Patina'
        g.box(0,0,.133,.873,.294,.257,colour)
        g.box(0,0,.269,.936,.328,.04,'Inox')
        for s in (-1,1):
            x = .443*s
            g.tube((x,.174,0),(x,.174,.913),.023,'Madeira',n=5)
            g.tube((x,.174,.462),(x,-.268,.769),.014,'Madeira',n=5)
            g.box(.407*s,-.154,.139,.036,.02,.205,'Branco')
        # Wavy canvas, with the scallops low over the counter.
        for j in range(7):
            a,b = (j-3.5)*.155,(j-2.5)*.155
            m = colour if j%2==0 else 'Branco'
            g.face([(a,-.375,.748),(b,-.375,.748),(b,.412,.976),(a,.412,.976)],m)
            g.face([(a,-.375,.748),(a,-.375,.687),((a+b)/2,-.375,.655),
                    (b,-.375,.687),(b,-.375,.748)],m)
        g.tube((-.54,-.213,.772),(.54,-.213,.772),.018,'Madeira',n=5)
        g.tube((-.54,.198,.893),(.54,.198,.893),.017,'Madeira',n=5)
        for s in (-1,1):
            g.lump(s*.294,-.217,.708,.038,.038,.049,'Lámpada',n=6,bands=3)
        g.light('A Pedra • posto',(0.,-.216,.618),2.19,.19,'ffdc94')
        for k in (-1,0,1):
            t = g.child(k*.292,-.036,.287)
            t.tube((0,0,0),(0,0,.027),.112,'Branco',.128,n=9)
            for j in range(6):
                a = pi*j/3
                x,d = .082*cos(a),.082*sin(a)
                t.tube((x,d,.026),(x,d,.066),.035,'Aceiro',.04,n=6)
                t.tube((x,d,.063),(x,d,.072),.033,'Marfil',.026,n=5)
            t.lump(0.,0.,.063,.046,.036,.031,'Amarelo',n=5,bands=2)
        # An apron and cap, a hand reaching over the ice.
        x = rng.choice((-.154,.037,.22))
        g.tube((x,.247,.079),(x,.247,.394),.064,'Branco',.081,n=6)
        g.box(x,.175,.282,.103,.018,.167,colour)
        for s in (-1,1):
            g.tube((x+s*.074,.247,.367),(x+s*.107,.083,.337),.019,'Pel',n=5)
        g.lump(x,.212,.432,.055,.055,.067,'Pel',n=7,bands=3)
        g.tube((x,.212,.466),(x,.21,.496),.061,'Branco',.049,n=7)
        for j in range(3):
            person(g.child(-.344+.307*j,-.411-.173*(j%2)-rng.random()*.108,.002,169.+rng.uniform(-16.,32.)),rng,.406)
    # Two fish boxes and a short chalkboard propped up against the end.
    for j,turn in enumerate((0.,-12.)):
        g = f.child(-.769,.028,.158*j,turn)
        g.box(0,0,.081,.364,.281,.14,'Azul' if j else 'Azul claro')
        g.box(0,0,.147,.297,.234,.023,'Mariño')
    f.box(-.744,-.374,.213,.312,.104,.436,'Madeira')
    f.box(-.744,-.433,.216,.263,.022,.382,'Mariño')
    for i in range(5):
        f.box(-.744,-.446,.314-.048*i,.192-.035*(i%3),.009,.013,'Branco')


def floreiras(rng):
    """Terracotta tubs by the church steps, with sprays of pink flowers."""
    for s in (-1,1):
        for j in range(3):
            g = nave.child(.25+s*(4.41-.24*j),-1.128+.398*j,.111+j*.144,name='Floreiras')
            lathe(g,[(0.,.106),(.222,.174),(.236,.189),(.269,.189)],'Barro',10)
            lathe(g,[(.263,.162),(.284,.158)],'Casca',10)
            for k in range(9):
                a,h = 2.401*k,rng.uniform(.347,.473)
                u,v = cos(a),sin(a)
                g.tube((0.,0.,.272),(.154*u,.154*v,h),.022,'Verde',.056,5)
                g.lump(.161*u,.161*v,h+.027,.066,.06,.049,
                       ('Rosa forte','Vermello','Branco','Rosa forte')[k%4],n=5,bands=2)


def square(rng):
    """Praza da Igrexa: paving, palms, a cruceiro, parasols, and a balustrade above the port."""
    f = Frame('Praza da Igrexa')
    prism(f,terrace,-3.2,.03,'Muro','Lousa')
    # Pale bands lead to the doorway.
    g = nave.child(name='Praza da Igrexa')
    for x,d,w,l,z in ((0.,-4.9,1.5,6.4,.05),(0.,-3.4,8.6,.34,.042),(0.,-6.4,8.6,.34,.042),(-3.,-4.9,.3,6.4,.034),(3.,-4.9,.3,6.4,.034)):
        g.box(x,d,z-.03,w,l,.06,'Lousa clara')
    line = [(6.4,-9.6),(6.36,-4.),(5.2,-.1),(1.6,5.5),(-1.9,8.2)]
    for a,b in zip(line,line[1:]):
        h, w = wall(f,a,b)
        h.box(0.,0.,.09,w+.1,.2,.14,'Granito')
        h.box(0.,0.,.52,w+.1,.2,.08,'Granito')
        n = round(w/.17)
        for i in range(n):
            h.box(w*((i+.5)/n-.5),0.,.32,.07,.09,.34,'Granito')
        for i in range(round(w/1.7)+(b == line[-1])):
            h.box(w*(i/round(w/1.7)-.5),0.,.32,.2,.24,.62,'Granito')
    # The olive tree, the emblem of the city, grows in a wooden box beside the doorway.
    for g,x,d,h in ((nave,-3.1,-2.5,1.5),(f,5.,-12.7,1.35)):
        o = g.child(x,d,.03,name='Praza da Igrexa')
        o.box(0.,0.,.18,.92,.92,.36,'Porta')
        o.box(0.,0.,.37,.98,.98,.05,'Madeira')
        for a in range(4):
            o.child(0.,0.,0.,90.*a).box(.2,-.47,.18,.05,.03,.34,'Madeira')
        o.line([(0.,0.,.4),(.05,0.,.72),(-.03,.02,1.)],.1,'Casca',n=7)
        for a in range(5):
            o.line([(-.02,.01,.86),(.3*cos(1.26*a),.3*sin(1.26*a),1.14),(.46*cos(1.26*a),.46*sin(1.26*a),1.36)],.045,'Casca',n=5)
        tree(o,'Olive crowns • praza','Oliveira',h,.76*h**.7,rng,11,.72,False)
    for x,d,h in ((5.7,-10.2,2.5),(5.5,-2.6,2.2)):
        o = f.child(x,d,.03)
        lathe(o,[(0.,.32),(.12,.32)],'Granito',10)
        palm(o.child(0.,0.,.08,rng.uniform(0.,360.)),h,rng)
    for i in range(12):
        x, d = 2.7+.72*(i%4)+.2*(i//4), -15.4+.74*(i//4)+.06*i
        parasol(f.child(x,d,.03,rng.uniform(0.,360.)),.36,('Branco','Branco','Vermello')[i%3])
    for i in range(6):
        parasol(f.child(-6.9+.72*(i%3),-15.3+.74*(i//3),.03,rng.uniform(0.,360.)),.36,'Branco')
    for x,d,a in ((-1.9,-14.4,22.),(1.4,-13.6,22.),(5.5,-6.6,86.),(4.9,-1.,70.),(-5.2,-9.2,22.)):
        bench(f.child(x,d,.03,a))
    for x,d,on in ((-5.,-14.9,1),(.2,-15.2,1),(4.4,-8.6,1),(-6.4,-9.,1),(5.9,-5.2,1),(4.,1.4,1)):
        lamppost(f.child(x,d,.03,22.),1.15,light=bool(on),watts=13.)
    ostras(Random(1837))
    floreiras(Random(1296))
    spots = [(rng.uniform(-6.,6.),rng.uniform(-15.8,-8.6),.03,rng.randint(1,3)) for _ in range(38)]
    stalls = Frame('A Pedra • ostras',1.314,-10.701,0.,22.)
    stalls = [world(stalls,u,v) for u,v in ((-1.2,-1.14),(4.08,-1.14),(4.08,.69),(-1.2,.69))]
    spots = [s for s in spots if not inside(stalls,s[0],s[1])]
    spots = [s for s in spots if not inside([world(nave,*p) for p in ((-4.4,-1.2),(4.4,-1.2),(4.4,2.),(-4.4,2.))],s[0],s[1])]
    spots += [(5.9-.1*i,-8.6+1.1*i,.03,rng.randint(1,2)) for i in range(5)]+[(4.4,.4,.03,2),(3.2,2.4,.03,2),(2.1,4.1,.03,1)]
    spots += [(*world(nave,x,-1.7),.03,2) for x in (-1.4,.3,1.8)]
    crowd('Praza da Igrexa • xente',spots,rng)


plaza = [(-18.6,-31.4),(-10.95,-30.7),(-11.1,-16.7),(-19.4,-16.9)]


def sereo(f):
    """O Sereo by Francisco Leiro, 1991: a steel merman stretched out on a curved slab above two black pillars."""
    f.box(0.,0.,.07,3.2,2.4,.14,'Lousa clara')
    for s in (-1,1):
        f.box(s*.44,0.,1.86,.4,.4,3.5,'Granito negro')
    slab, top = [(-.98,3.2),(-.86,3.4),(-.6,3.56),(0.,3.62),(.6,3.56),(.86,3.4),(.98,3.2)], 3.74
    f.prism([*slab,*[(x*.95,z+.14) for x,z in reversed(slab)]],-.36,.72,'Aceiro')
    # He crouches on his scaly arms, the head looks out to sea, and the legs float behind him.
    f.lump(-.12,0.,top+.24,.4,.27,.32,'Aceiro',n=10,bands=5)
    f.lump(.02,0.,top+.64,.66,.32,.35,'Aceiro',n=12,bands=6)
    hump = ((-.46,.72),(-.02,1.3),(.3,1.2),(.7,.7))
    f.shape([(x,s*(.24 if z < 1. else .07),top+z) for s in (-1,1) for x,z in hump],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6)],'Aceiro')
    f.tube((-.46,0.,top+.78),(-.84,0.,top+.74),.17,'Aceiro',.13,n=9)
    f.lump(-1.,0.,top+.66,.19,.17,.26,'Aceiro',n=10,bands=6)
    f.lump(-1.18,0.,top+.6,.06,.045,.07,'Aceiro',n=6)
    f.lump(.64,0.,top+.66,.32,.27,.25,'Aceiro',n=10,bands=5)
    for s,rise in ((-1,0.),(1,.55)):
        f.line([(-.36,s*.26,top+.66),(-.6,s*.34,top+.36),(-.5,s*.3,top+.02)],.1,'Aceiro',n=7)
        for i in range(12):
            f.lump(-.56+.09*(i%3),s*(.36-.01*(i%3)),top+.62-.13*(i//3)-.03*(i%2),.07,.035,.085,'Zinc',n=5,bands=2)
        knee, heel = (1.34,s*.17,top+.6+.62*rise), (1.92,s*.17,top+.66+1.05*rise)
        f.tube((.66,s*.13,top+.64),knee,.16,'Aceiro',.125,n=9)
        f.lump(*knee,.13,.12,.12,'Aceiro',n=8,bands=4)
        f.tube(knee,heel,.12,'Aceiro',.07,n=8)
        f.tube(heel,(2.22,s*.19,top+.74+1.32*rise),.075,'Aceiro',.035,n=7)
    f.light('Sereo',(-1.4,-2.3,.3),22.,.2,'e6ecff',(0.,0.,3.7))


def porta_do_sol(rng):
    """The square above the road tunnel, planes, benches and the merman in the middle."""
    level = .62
    f = Frame('Porta do Sol')
    prism(f,plaza,-1.6,level,'Muro','Lousa')
    for i in range(5):
        f.box(-18.+1.62*i,-24.,level+.004,.26,13.2,.03,'Lousa clara')
    # The avenue dives under the square.
    x = min(elduayen,key=lambda p: abs(p[1]+31.1))[0]
    g, w = wall(f,plaza[0],plaza[1])
    u = (x-(plaza[0][0]+plaza[1][0])*.5)
    panel(g,u,-.02,.02,2.3,1.12,'Sombra')
    g.box(u,-.05,.6,2.66,.14,.16,'Granito')
    for s in (-1,1):
        g.box(u+s*1.24,-.05,0.,.2,.14,1.24,'Granito')
        g.box(u+s*.45,-.03,.44,.3,.03,.05,'Lámpada')
    for a,b in zip(plaza[:2],plaza[1:3]):
        h, n = wall(f,a,b,level)
        h.box(0.,.06,.34,n,.05,.04,'Ferro')
        for i in range(round(n/.3)+1):
            h.box(n*(i/round(n/.3)-.5),.06,.17,.025,.025,.34,'Ferro')
    s = Frame('O Sereo',-14.7,-23.4,level,8.)
    s.x, s.d, s.z = .86*s.x, .86*s.d, .86*s.z
    sereo(s)
    k = Frame('Porta do Sol • verde')
    for x,d in ((-17.6,-29.6),(-17.7,-26.4),(-17.9,-21.),(-18.1,-18.4),(-12.1,-28.8),(-11.9,-19.4),(-14.9,-18.),(-12.,-24.6)):
        k.box(x,d,level+.1,.9,.9,.2,'Granito')
        tree(k.child(x,d,level+.18),'Plane trees • Porta do Sol','Carballo',rng.uniform(1.6,1.9),.86,rng,8,.8)
    for x,d,b in ((-15.9,-26.8,0),(-13.4,-26.6,2),(-13.2,-20.9,1),(-16.4,-20.6,3)):
        for i in range(5):
            shrub(k.child(x+.34*(i-2),d+.1*(i%2),level),.2,rng,b)
    for x,d,a in ((-15.2,-29.4,4.),(-13.,-30.,4.),(-16.6,-23.6,94.),(-12.4,-22.,94.)):
        bench(f.child(x,d,level,a))
    for x,d,on in ((-16.4,-30.4,1),(-12.4,-26.9,1),(-16.6,-22.2,1),(-13.4,-17.8,0)):
        lamppost(f.child(x,d,level),1.25,light=bool(on),watts=13.)
    kiosk = f.child(-17.2,-24.,level,10.)
    lathe(kiosk,[(0.,.5),(.74,.5)],'Porta verde',8)
    lathe(kiosk,[(.3,.51),(.66,.51)],vidros[5],8)
    lathe(kiosk,[(.74,.68),(.79,.68),(1.02,.2),(1.06,.05)],'Zinc',8)
    spots = [(rng.uniform(-17.8,-11.6),rng.uniform(-30.6,-17.4),level,rng.randint(1,3)) for _ in range(34)]
    crowd('Porta do Sol • xente',[s for s in spots if hypot(s[0]+14.7,s[1]+23.4) > 1.9 and hypot(s[0]+17.2,s[1]+24.) > .9],rng)


def yards(rng):
    """Small trees, pots and washing in the gaps between the houses."""
    f, placed = Frame('Patios'), []
    for _ in range(2600):
        x, d = rng.uniform(-11.,9.6), rng.uniform(-62.,-20.5)
        if any(height(x+a,d+b) > -5. for a in (-.34,0.,.34) for b in (-.34,0.,.34)) or any(hypot(x-a,d-b) < 2.3 for a,b in placed):
            continue
        if min(hypot(x-p[0],d-p[1]) for p in real) < 1.5 or min(hypot(x-p[0],d-p[1]) for p in elduayen) < 2.2 or min(hypot(x-p[0],d-p[1]) for p in canovas) < 2.2:
            continue
        placed.append((x,d))
        z = ground(x,d)
        if rng.random() < .3:
            palm(f.child(x,d,z,rng.uniform(0.,360.)),rng.uniform(2.2,3.),rng)
        else:
            tree(f.child(x,d,z),'Courtyard trees • Casco Vello',rng.choice(('Carballo','Oliveira','Piñeiro')),rng.uniform(1.8,2.7),rng.uniform(.6,.8),rng,7,.9)
        if len(placed) == 24:
            break

# --- The port --------------------------------------------------------------------------------

def land():
    """The paved ground, closed by quay walls along the water."""
    ds = sorted({*(-90.+2.*i for i in range(26)),*(-38.+.8*i for i in range(110) if -38.+.8*i < 49.5),*(d for d,_ in shore)})
    def vertex(i, j):
        d = ds[j]
        x = across(shore,d)
        x -= (x+44.)*(1.-i/90.)**1.7
        return xyz(x,d,ground(x,d))
    grid_mesh('Road bed',90,len(ds)-1,vertex,'Lousa')
    f = Frame('Quay coping')
    for i,((a,x),(b,y)) in enumerate(zip(shore,shore[1:])):
        n = hypot(y-x,b-a)
        u, v = (a-b)/n*.4, (y-x)/n*.4
        z = quay+.03+.008*(i%2)               # copings overlap at the corners
        f.face([(y,b,sea-.4),(x,a,sea-.4),(x,a,z),(y,b,z)],'Peirao')
        f.face([(x,a,z),(x+u,a+v,z),(y+u,b+v,z),(y,b,z)],'Granito')
        f.face([(x+u,a+v,z),(x+u,a+v,z-.08),(y+u,b+v,z-.08),(y+u,b+v,z)],'Granito')
    prism(f,pier,sea-.4,quay-.02,'Peirao','Formigón')


def arcades(rng):
    """The Berbés: narrow houses on granite arches along the fishermen's quay."""
    a, b = (-3.6,13.6), (6.4,19.)
    turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    f = Frame('O Berbés',a[0],a[1],quay,turn)
    x, k = 0., .92
    for i,(tone,floors) in enumerate((('Cal',3),('Cachote dourado',3),('Crema',2),('Cachote gris',3),('Celeste',3),('Cachote',2),('Ocre',3),('Cal',3),('Rosa',2))):
        w = rng.uniform(1.5,1.9)
        if x+w > hypot(b[0]-a[0],b[1]-a[1])+.4:
            break
        g = f.child(x+w*.5)
        head, top = 1.02*k, (1.16+.82*(floors-1)+.1)*k
        # A deep arcade below, the rooms above it.
        g.box(0.,1.75,top*.5,w-.02,2.3,top,tone)
        g.box(0.,.36,1.12*k+(top-1.12*k)*.5,w-.02,.72,top-1.12*k,tone)
        panel(g,0.,.592,.5,w-.1,.98,rng.choice((vidros[4],vidros[3],'Porta')))
        for u in (-w*.5+.1,0.,w*.5-.1):
            g.box(u,.12,.4,.2,.24,.8,'Granito')
            g.box(u,.12,.8,.2 if u else .26,.3,.06,'Granito')
        for u in (-1,1):
            spandrel(g.child(u*(w*.25-.025)),w*.5-.25,.82,(w*.5-.25)*.4,.24,'Granito',1.13*k,n=7)
        g.box(0.,-.01,1.13*k,w,.05,.06,'Granito')
        for j in range(1,floors):
            z = (1.16+.82*(j-1))*k
            if (i+j)%3 == 0:
                gallery(g,0.,z+.05,w*.9,.68*k,rng)
                continue
            for u in (-.25,.25):
                window(g,u*w,z+.14,.25,.46*k,rng)
                if (i+j)%2:
                    balcony(g,u*w,z+.1,.5,rng)
        g.box(0.,-.02,top-.03,w,.1,.07,'Granito')
        # Adjacent houses share their gable line. An overhang here puts both
        # neighbours' tiles in the same plane when their storey counts match.
        roof(g,[(-w*.5,0.),(w*.5,0.),(w*.5,2.9),(-w*.5,2.9)],top,.42,(1,3),
             rng.choice(('Tella','Tella vella','Tella parda')),gable_over=0.)
        g.box(w*.3,1.5,top+.72,.24,.2,.5,'Cal')
        if i%2:
            f.light('Soportais',(x+w*.5,.3,.7),7.,.1,'ffbf78')
        x += w
    p = [f.child(0.,0.),f.child(x,0.),f.child(x,2.9),f.child(0.,2.9)]
    mark([world(q,0.,0.) for q in p],quay+2.6)
    # The cruceiro of the fishermen on its steps.
    c = f.child(7.7,-.8)
    for i in range(3):
        c.box(0.,0.,.05+.1*i,.86-.24*i,.86-.24*i,.1,'Lousa clara')
    lathe(c,[(.3,.12),(.5,.11),(.54,.07),(1.5,.055),(1.52,.1),(1.62,.13),(1.68,.13)],'Perpiaño',8)
    stone_cross(c,0.,0.,1.68,.46)


def docks(rng):
    """Trawlers, nets and boxes in the dock, the long market halls and the yards beyond them."""
    f = Frame('Dársena do Berbés')
    colours = ('Azul','Vermello','Verde','Azul claro','Mariño','Laranxa')
    for x,d,l,yaw,tone in ((1.4,12.9,2.5,26.,0),(3.9,14.4,2.6,28.,1),(5.9,15.6,2.3,27.,2),(2.7,11.2,2.2,206.,3),(5.,12.4,2.1,-150.,4),(.6,10.8,1.9,30.,1)):
        trawler(f.child(x,d,sea+.03,yaw),l,colours[tone],rng)
    for i in range(7):
        hull(f.child(3.4+.52*i,8.3-.42*i+.2*(i%2),sea+.03,58.+rng.uniform(-8.,8.)),.85,.3,rng.choice(colours),'Branco',1.1,deck='Madeira')
    n = Frame('Redes e caixas')
    for i in range(26):
        t = rng.random()
        x, d = .9+6.2*t+rng.uniform(-.1,.1), 14.9+3.35*t+rng.uniform(-.1,.25)
        if i%3:
            for k in range(rng.randint(1,3)):
                n.box(x,d,quay+.1+.13*k,.3,.22,.12,rng.choice(('Azul claro','Branco','Laranxa','Azul')))
        else:
            n.lump(x,d,quay+.08,.3,.22,.14,rng.choice(('Verde','Azul claro','Corda')),rng,n=7,bands=3)
    # The Lonxa, where the catch is auctioned, and the ice houses.
    h = Frame('Porto pesqueiro • Lonxa')
    for x,d,w,l,z,yaw,band in ((4.9,23.2,1.7,5.4,1.15,10.,'Azul'),(3.4,30.,1.6,5.6,1.,16.,'Azul claro'),(1.2,36.6,1.5,4.6,.9,20.,'Azul'),(1.5,26.6,1.5,4.2,1.5,12.,'Zinc')):
        g = h.child(x,d,quay,yaw)
        g.box(0.,0.,z*.5,w,l,z,'Cal')
        g.box(0.,0.,z*.86,w+.03,l+.03,z*.12,band)
        g.prism([(-w*.53,z),(w*.53,z),(0.,z+.22)],-l*.51,l*1.02,'Zinc')
        for s,m in ((0,w),(1,l)):
            e = g.child(0.,-l*.5) if not s else g.child(w*.5,0.,0.,90.)
            c = round(m/.42)
            for i in range(c):
                panel(e,m*((i+.5)/c-.5),-.012,z*.36,.26,z*.5,vidros[(3,4,5,2)[i%4]])
        mark([world(g,*p) for p in ((-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5))],quay+z)
    for x,d,l,yaw,tone in ((7.8,22.2,1.8,98.,0),(7.6,25.6,1.7,100.,2),(6.4,29.6,1.6,108.,1),(5.3,33.4,1.5,106.,4),(3.8,37.4,1.3,110.,0)):
        trawler(f.child(x,d,sea+.03,yaw),l,colours[tone],rng)
    # Blue level-luffing cranes stand close together on the shipyard pier.
    prism(Frame('Quay coping'),[(3.6,28.6),(8.4,30.2),(7.9,31.6),(3.2,30.2)],sea-.4,quay+.02,'Peirao','Formigón')
    for i,(x,d,h,yaw) in enumerate(((4.6,29.6,2.7,.5),(5.8,30.,2.9,1.1),(6.7,30.4,2.6,.2),(7.6,30.7,2.8,.8),(2.6,34.4,2.5,.6),(1.2,38.6,2.3,1.))):
        bd.put(bd.crane(h,'slewing',tone=('5f8fb4','7397ad')[i%2]),'Guindastre %d'%(i+1),x,d,quay,yaw,haze=.1+.012*(d-28.))
    bd.put(bd.ship(4.6,'cargo',hull='4d6577',tone='e9e6de'),'Buque en construción',6.1,33.4,sea,2.02,haze=.14)


def ribeira(rng):
    """Boatyards, net lofts and cold stores fill the shore on the way to Bouzas."""
    f, placed = Frame('Ribeira de Coia'), []
    for _ in range(700):
        d = rng.uniform(31.,48.4)
        x = across(shore,d)-rng.uniform(1.2,9.5)
        if ground(x,d) > -2.55 or any(hypot(x-a,d-b) < 1.75*far(d)+.5 for a,b in placed):
            continue
        placed.append((x,d))
        k = far(d)
        w, l, z = rng.uniform(1.3,2.1)*k, rng.uniform(1.6,3.)*k, rng.uniform(.6,1.5)*k
        g = f.child(x,d,ground(x,d),rng.uniform(14.,34.)+rng.choice((0.,90.)))
        tone, shed = rng.choice(('Cal','Cal','Crema','Branco','Gris','Cachote gris')), rng.random() < .55
        g.box(0.,0.,z*.5-.1,w,l,z+.2,tone)
        g.prism([(-w*.53,z),(w*.53,z),(0.,z+w*(.16 if shed else .26))],-l*.53,l*1.06,rng.choice(('Zinc','Zinc','Azul claro') if shed else ('Tella','Tella vella','Tella parda')))
        for a,m,n in ((0.,l,w),(90.,w,l),(-90.,w,l)):
            e = g.child(0.,0.,0.,a).child(0.,-m*.5)
            c = max(2,round(n/(.5*k)))
            for j in range(max(1,round(z/(.62*k)))):
                for i in range(c):
                    panel(e,n*((i+.5)/c-.5),-.012,(.3+.6*j)*k,.24*k,.32*k,vidros[rng.choice((0,1,2,3,4,5))])


def bouzas(rng):
    """The outer mole: white freight halls, thousands of new cars, and the carrier that takes them away."""
    f = Frame('Terminal de Bouzas')
    mole = [(-4.6,43.4),(6.4,42.6),(8.6,43.8),(8.2,45.6),(-6.,47.)]
    prism(f,mole,sea-.4,quay-.05,'Peirao','Formigón')
    for x,d,w,l in ((-2.6,44.4,2.4,1.3),(.1,44.1,2.2,1.3),(2.5,44.,2.,1.3),(-1.6,46.,2.4,.9),(1.4,45.7,2.6,.9)):
        g = f.child(x,d,quay-.05,-4.)
        g.box(0.,0.,.26,w,l,.52,'Branco')
        for i in range(3):
            g.prism([(w*(i/3-.51),.52),(w*((i+1)/3-.49),.52),(w*((i+.5)/3-.5),.64)],-l*.52,l*1.04,('Zinc','Branco','Azul claro')[(i+int(x))%3])
        for i in range(6):
            panel(g,w*((i+.5)/6-.5),-l*.5-.01,.2,.2,.3,vidros[(4,1,3)[i%3]])
    for j in range(6):
        for i in range(13):
            x, d = 4.1+.27*i+.05*j, 43.2+.36*j-.02*i
            if inside(mole,x,d,.18):
                f.box(x,d,quay+.0,.19,.1,.1,rng.choice(paints))
    bd.put(bd.lighthouse(.95,wall='d9d4c8',bands='3b8a5c'),'Faro do peirao',8.2,44.,quay-.05,0.,haze=.24)
    # Its sheer sides make a car carrier look like a floating block.
    g = f.child(5.9,47.2,sea,-6.)
    l = 3.5
    for s in (-1,1):
        outline = [(-.5*l,0.),(.43*l,0.),(.5*l,.3),(-.5*l,.3)]
        g.face([(x,s*.28,z) for x,z in outline][::-s],'Azul')
        g.face([(-.5*l,s*.28,.3),(.5*l,s*.28,.3),(.5*l,s*.28,.72),(-.5*l,s*.28,.72)][::-s],'Celeste')
    g.face([(-.5*l,.28,0.),(-.5*l,-.28,0.),(-.5*l,-.28,.72),(-.5*l,.28,.72)],'Celeste')
    g.face([(.5*l,-.28,.3),(.5*l,.28,.3),(.5*l,.28,.72),(.5*l,-.28,.72)],'Celeste')
    g.face([(-.5*l,-.28,.72),(.5*l,-.28,.72),(.5*l,.28,.72),(-.5*l,.28,.72)],'Zinc')
    g.box(.36*l,0.,.79,.26,.46,.14,'Branco')
    g.box(-.36*l,0.,.81,.26,.2,.18,'Mariño')


def yacht_club(f):
    """Real Club Náutico of 1945: a white block with navy bands, rounded like a stern towards the water."""
    def deck(x0, x1, w, z, h, mat, back=0.):
        r = w*.5
        loop = [(x0,-r),(x1-r,-r)]+[(x1-r+r*sin(a),-r*cos(a)) for a in (pi*i/12 for i in range(1,12))]+[(x1-r,r),(x0+back,r)]
        prism(f,loop,z,z+h,mat)
    for i in range(7):
        for d in (-.95,.95):
            f.tube((-.9+1.05*i,d,-1.),(-.9+1.05*i,d,.1),.1,'Formigón',n=6)
    deck(-1.6,5.9,2.9,0.,.16,'Granito')
    deck(-1.4,5.1,2.4,.16,1.94,'Branco')
    for z in (1.04,2.02):
        deck(-1.45,5.16,2.52,z,.09,'Mariño')
    deck(-.9,3.9,1.9,2.11,.72,'Branco')
    deck(-1.,4.2,2.2,2.83,.08,'Mariño')
    deck(-.2,2.6,1.3,2.91,.3,'Branco')
    deck(-.3,2.8,1.5,3.21,.05,'Mariño')
    # Strips of windows, doors on the promenade, and the name in thin letters.
    for x,n in ((-.7,4),(1.2,5),(3.05,4)):
        for i in range(n):
            panel(f,x+.24*(i-(n-1)*.5),-1.205,1.52,.19,.42,vidros[(4,3,5,4)[i%4]])
    for i in range(9):
        panel(f,-1.05+.6*i,-1.205,.62,.36,.7 if i in (3,4,5) else .5,vidros[(5,4,3)[i%3]])
    for i in range(10):
        panel(f,-.62+.42*i,-.955,2.46,.3,.36,vidros[(3,5,4,0)[i%4]])
    for i,k in enumerate((.09,.09,.1,.05,0.,.1,.06,.09,.09,0.,.1,.1,.1,.06,.03,.1,.1)):
        if k:
            f.box(.1+.17*i,-1.212,1.86,k,.02,.12,'Mariño')
    for a in range(1,12):
        t = pi*a/12
        g = f.child(3.9+1.205*sin(t),-1.205*cos(t),0.,degrees(t))
        panel(g,0.,-.004,1.52,.24,.42,vidros[(3,4,5)[a%3]])
        panel(g,0.,-.004,.62,.24,.46,vidros[(5,3,4)[a%3]])
    for z,x1,r in ((2.11,5.06,1.16),(2.91,4.1,1.02)):
        rail = [(x,-r,z+.27) for x in (-1.3 if z < 2.5 else -.9,.6,2.,x1-r)]+[(x1-r+r*sin(a),-r*cos(a),z+.27) for a in (pi*i/8 for i in range(1,9))]
        f.line(rail,.015,'Mariño',n=4)
        f.line([(x,d,z-.13) for x,d,z in rail],.009,'Mariño',n=3)
        for x,d,_ in rail:
            f.tube((x,d,z),(x,d,z+.27),.012,'Mariño',n=3)
    f.tube((.6,0.,3.2),(.6,0.,4.9),.03,'Branco',.014,n=6)
    f.tube((.2,0.,4.2),(1.,0.,4.2),.014,'Branco',n=4)
    f.face([(.62,0.,4.86),(1.2,-.04,4.78),(1.2,-.04,4.5),(.62,0.,4.56)][::-1],'Azul claro')
    f.light('Náutico',(2.2,-2.6,.5),20.,.2,'ffd9a0',(2.2,-1.2,1.2))


def marina(rng):
    """Pontoons full of yachts in front of the pier, with the club house between them."""
    f = Frame('Dársena da Laxe')
    yacht_club(Frame('Real Club Náutico',14.7,-12.6,quay-.02,4.))
    for d0,x0,x1 in ((-43.4,16.8,25.),(-35.4,16.1,25.),(-27.6,15.4,25.),(-20.4,14.6,25.),(-5.4,12.2,25.)):
        f.box((x0+x1)*.5,d0,sea+.13,x1-x0,.5,.1,'Madeira')
        n = int((x1-x0-.8)/.72)
        for i in range(n):
            x = x0+.9+.72*i
            f.tube((x+.36,d0,sea+.1),(x+.36,d0,sea+.62),.03,'Branco',n=5)
            for s in (-1,1):
                if rng.random() < .84:
                    l = rng.uniform(1.25,1.75)
                    yacht(f.child(x,d0+s*(.36+l*.5),sea+.02,90.*s+rng.uniform(-3.,3.)),l,rng.choice(('Azul','Mariño','Azul','Vermello','Verde')),sails=False)


def station(rng):
    """The ocean terminal on its pier, lorries, passengers and the ship behind it."""
    f = Frame('Estación Marítima',15.2,3.1,quay-.02,21.7)
    f.box(0.,.75,.62,6.6,1.5,1.24,'Cachote dourado')
    f.box(0.,.75,1.26,6.8,1.7,.08,'Granito')
    roof(f,[(-3.3,0.),(3.3,0.),(3.3,1.5),(-3.3,1.5)],1.3,.42)
    for i in range(13):
        arch(f.child(-3.+.5*i,0.,.04),.32,.5,.16,.045,'Granito',vidros[(4,3,5)[i%3]],n=6)
        if i%2 == 0:
            window(f,-3.+.5*i,.92,.2,.22,rng,False)
    f.box(0.,.5,1.35,1.5,1.3,2.7,'Cachote dourado')
    f.box(0.,.5,2.74,1.66,1.46,.08,'Granito')
    roof(f,[(-.75,-.15),(.75,-.15),(.75,1.15),(-.75,1.15)],2.78,.5)
    f.face([(.3*cos(pi*i/8),-.165,2.2+.3*sin(pi*i/8)) for i in range(16)],'Cal')
    f.beam((0.,-.172,2.2),(0.,-.172,2.42),.03,.01,'Ferro')
    f.beam((0.,-.172,2.2),(.14,-.172,2.14),.03,.01,'Ferro')
    arch(f.child(0.,-.15,.04),.6,.9,.3,.07,'Granito',vidros[5],n=8)
    deck = f.child(name='Peirao de Trasatlánticos')
    for i in range(11):
        x = -5.6+1.24*i
        if abs(x) > .9:
            car(deck.child(x,-1.15 if i%2 else -.9,0.,rng.choice((0.,180.))),.8,rng.choice(paints),i%4 == 0)
    for x in (-6.4,-3.6,4.4,7.4):
        lamppost(deck.child(x,-1.5,0.),1.2,light=x in (-3.6,4.4),watts=12.)
    for i in range(16):
        f.tube((-7.+1.02*i,2.05,0.),(-7.+1.02*i,2.05,.14),.05,'Ferro',.07,n=6)
    spots = []
    for _ in range(16):
        x = rng.uniform(-6.5,7.5)
        if abs(x) > 3.6 or rng.random() < .4:
            p = world(deck,x,rng.uniform(-1.6,1.8) if abs(x) > 3.6 else rng.uniform(-1.6,-.3))
            spots.append((*p,quay-.02,rng.randint(1,3)))
    crowd('Peirao • pasaxeiros',spots,rng)
    ship = Frame('Cruceiro',14.1,9.2,sea,201.7)
    liner(ship,15.4)
    for u in (-.3,.1):
        ship.light('Cruceiro',(u*15.4,1.9,2.4),9.,.5,'ffe3b4')


def gardens(rng):
    """Montero Ríos: lawns, palms and planes between the avenue and the marina."""
    f = Frame('Xardíns de Montero Ríos')
    edge = curve([(across(shore,d),d) for d in (-60.,-48.,-36.,-27.,-19.,-13.)],.9)
    ribbon(f,edge,-1.3,-.38,.024,'Lousa clara')
    for i in range(6):
        d0, d1 = -57.+7.*i, -51.2+7.*i
        loop = []
        for d in (d0,(d0+d1)*.5,d1):
            loop.append((across([(q,p) for p,q,_ in canovas],d)+1.7,d))
        right = [(across(shore,d)-1.45,d) for d in (d1,(d0+d1)*.5,d0)]
        if right[1][0]-loop[1][0] < .6:
            continue
        pts = [(*p,ground(*p)+.05) for p in [*right[::-1],*loop[::-1]]]
        f.face(pts,'Herba')
        for a,b in zip(pts,pts[1:]+pts[:1]):
            f.beam(a,b,.07,.07,'Granito')
        x, d = (loop[1][0]+right[1][0])*.5, (d0+d1)*.5
        for k in range(3):
            y = d0+(k+.5)*(d1-d0)/3
            z = ground(x,y)+.05
            if (i+k)%2:
                palm(f.child(x+rng.uniform(-.3,.3),y,z,rng.uniform(0.,360.)),rng.uniform(1.9,2.5),rng,y > -36.)
            else:
                tree(f.child(x+rng.uniform(-.3,.3),y,z),'Promenade leaves • Montero Ríos','Carballo',rng.uniform(1.7,2.1),.95,rng,9)
            for s in (-1,1):
                shrub(f.child(x+s*.7,y+.9,z),.2,rng,rng.randint(0,3))
    for i,p in enumerate(edge):
        if i%6 == 2:
            x, d = beside(p,-1.1)
            lamppost(f.child(x,d,ground(x,d)+.02,degrees(p[2])),1.15,1,light=i%12 == 2,watts=11.)
    crowd('Montero Ríos • xente',[(*beside(p,rng.uniform(-1.15,-.5)),quay+.03,rng.randint(1,3)) for p in edge if rng.random() < .5],rng)

# --- The ría ---------------------------------------------------------------------------------

def water():
    """Deep Atlantic water with bands of wind, and a path of light under the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.3),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0d4461')
    ramp.color_ramp.elements[1].color = color('22708f')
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
    mix = add('ShaderNodeMixRGB')
    link(field('Vento'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('6fabc2')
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
    link(product(field('Sol'),grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.5,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(product(field('Escuma'),grain((5.2,5.2,1.),.2,.6)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Escuma':[],'Vento':[],'Sol':[]}
    def swell(i, j):
        d = -56.+(horizon+56.)*(j/230.)**.9
        left = across(shore,d)-3. if d < 44. else -4.5-34.*ease((d-44.)/5.)
        x = left+(37.-left)*i/200.
        # O Morrazo runs three metres past the open horizon. Keep the
        # last few rows under its sloping tip as the camera tilts.
        d += 3.45*ease((d-48.5)/2.5)*ease((x-8.2)/2.)
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in wakes:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away = min(1.,max(0.,(d-14.)/34.))
        u = x*lens.scale(d)
        fields['Escuma'].append(min(1.,froth))
        fields['Vento'].append(max(0.,min(.6,(.08+.5*away)*(.5+.5*sin(.62*d+.9*sin(.11*x+.4)+.07*x)*cos(.31*d-.05*x+1.))+.12*away)))
        fields['Sol'].append(exp(-((u-sun_at)/(.42+.034*max(0.,horizon-d)))**2)*min(1.,max(0.,(d-6.)/16.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Escuma'][-1]
        return xyz(x,d,sea+z)
    ob = grid_mesh('Ría de Vigo',200,230,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


sun_at = 7.
ferries = ((11.2,23.4,34.,2.7,'Azul'),(8.4,38.6,-112.,1.7,'Vermello'))
inbound = ((8.8,18.6,-112.,2.1,'Verde'),(13.4,15.6,196.,1.9,'Azul'))
regatta = ((17.6,17.4,152.,1.7,'Azul'),(20.4,19.6,148.,1.7,'Vermello'),(15.2,20.8,155.,1.6,'Verde'),(22.6,14.4,30.,1.8,'Mariño'),
           (18.9,12.6,24.,1.7,'Laranxa'),(23.6,23.8,150.,1.6,'Azul'),(11.,48.4,30.,1.,'Azul'),(1.8,49.2,150.,.9,'Vermello'),(-2.2,49.4,20.,.85,'Azul'))
wakes = [(x,d,yaw,l,1.) for x,d,yaw,l,_ in (*ferries,*inbound)]+[(x,d,yaw,.8*l,.45) for x,d,yaw,l,_ in regatta]


def raft(f, k, hut=False):
    """A batea: a raft of eucalyptus beams on floats, with the ropes of mussels below it."""
    for s in (-1,1):
        for u in (-.36,.36):
            f.box(u*k,s*.26*k,.02*k,.2*k,.16*k,.12*k,'Carena')
    for i in range(5):
        f.box(0.,(i/4-.5)*.8*k,.11*k,1.1*k,.04*k,.05*k,'Batea')
    for i in range(12):
        f.box((i/11-.5)*1.06*k,0.,.15*k,.034*k,.9*k,.03*k,'Batea')
    if hut:
        f.box(.18*k,.08*k,.23*k,.26*k,.2*k,.16*k,'Madeira')


def rafts(rng):
    """Rows of mussel rafts at anchor between the port and Cangas."""
    f = Frame('Bateas')
    for j in range(6):
        for i in range(14):
            d = 27.4+3.7*j+.2*i
            x = 5.6+1.*j+(1.95-.15*j)*i+rng.uniform(-.12,.12)
            if max(across(shore,d)+3.4,9.6 if d > 29. else 8.8) < x < across(morrazo,d)-1.2 and rng.random() < .95:
                raft(f.child(x,d+rng.uniform(-.1,.1),sea,14.+rng.uniform(-3.,3.)),1.4*far(d),rng.random() < .3)


def fleet(rng):
    f = Frame('Barcos na ría')
    for x,d,yaw,l,tone in ferries:
        ferry(f.child(x,d,sea+.03,yaw),l,tone)
    for x,d,yaw,l,tone in inbound:
        trawler(f.child(x,d,sea+.03,yaw),l,tone,rng)
    for i,(x,d,yaw,l,tone) in enumerate(regatta):
        yacht(f.child(x,d,sea+.02,yaw),l,tone,1. if i%2 else -1.)


# --- O Morrazo -------------------------------------------------------------------------------

morrazo = [(20.,34.2),(26.,29.8),(31.,26.6),(38.,21.8),(43.5,17.4),(47.,13.9),(50.,11.6),(56.,10.4)]     # its shoreline


def slope(x, d):
    """Wooded hills that rise behind the beaches of Cangas."""
    s = (x-across(morrazo,d))*.8
    if s <= 0.:
        return sea-.4
    u = x*lens.scale(d)
    crest = .55+1.9*ease((u-9.)/14.)+.26*sin(.8*x+.35*d)+.18*sin(1.5*d-.7*x+1.)
    return sea+.1*min(1.,s*3.)+crest*ease(s/8.5)


def north_bank(rng):
    def vertex(i, j):
        d = 20.+34.*i/68.
        left = across(morrazo,d)-.3
        x = left+(lens.reach(d)+4.-left)*(j/44.)**1.25
        return xyz(x,d,slope(x,d))
    # The kit's haze keeps the slopes in tune with the woods on them.
    grid_mesh('Northern shore',68,44,vertex,bd._matter('76905c',(22.,.4,54.,.62)).name)
    f = Frame('Fine shingle • Cangas')
    for a,b in ((34.6,38.4),(41.6,45.)):
        for i in range(12):
            quad = []
            for d,s in ((a+(b-a)*i/12,0.),(a+(b-a)*i/12,1.),(a+(b-a)*(i+1)/12,1.),(a+(b-a)*(i+1)/12,0.)):
                x = across(morrazo,d)-.12+s*(.5*sin(pi*min(1.,max(0.,(d-a)/(b-a))))+.02)
                quad.append((x,d,max(slope(x,d),sea)+.05))
            f.face(quad[::-1],'Area')
    # Cangas climbs from its harbour, white houses below red roofs.
    town, homes = Frame('Cangas'), []
    for _ in range(2600):
        d = rng.uniform(27.,49.)
        s = 6.5*rng.random()**1.8+.3
        x = across(morrazo,d)+s/.8
        dense = exp(-((d-41.)/3.2)**2)+.16
        if rng.random() < dense*(1.-s/8.) and all(hypot(x-a,d-b) > .58 for a,b in homes) and len(homes) < 230:
            homes.append((x,d))
    for x,d in homes:
        k = far(d)
        w, l, h = k*rng.uniform(.62,1.05),k*rng.uniform(.5,.7),k*.4*rng.choice((1,2,2,2,3,3))
        g = town.child(x,d,slope(x,d)-.1,rng.choice((-38.,-30.,-24.,52.,60.))+rng.uniform(-6.,6.))
        g.box(0.,0.,h*.5,w,l,h+.08,rng.choice(('Cal afastada','Cal afastada','Cal afastada','Crema afastada','Rosa afastada')))
        g.prism([(-w*.55,h),(w*.55,h),(0.,h+.2*w)],-l*.56,l*1.12,rng.choice(('Tella afastada','Tella afastada','Lousado')))
        for a,m,n in ((0.,l,w),(90.,w,l),(-90.,w,l)):
            e = g.child(0.,0.,0.,a).child(0.,-m*.5)
            for j in range(max(1,round(h/(.4*k)))):
                for i in (-1,1):
                    panel(e,.23*n*i,-.012,(.22+.4*j)*k,.14*k,.2*k,vidros[rng.choice((0,1,3,3,4,5))])
    f = Frame('Porto de Cangas')
    f.box(across(morrazo,39.4)-1.1,39.2,sea+.05,2.6,.3,.3,'Peirao')
    for i in range(9):
        hull(f.child(across(morrazo,40.3)-.4-.28*i,40.2+.1*(i%2),sea+.02,80.+rng.uniform(-6.,6.)),.42,.15,rng.choice(('Azul','Vermello','Verde')),'Branco')
    x = across(morrazo,42.2)+2.4
    bd.put(bd.church(1.9,wall='stone',roof='9c6a55',cap='stone',head='dome',storeys=2),'San Salvador de Cangas',x,42.2,slope(x,42.2)-.1,-.6,haze=.32,flood=.3)
    # Pine and eucalyptus woods between and above the houses.
    woods = bd.City('O Morrazo',5,near=22.,far=54.,top=skyline,level=sea,haze=(.42,.64))
    for _ in range(5200):
        d = rng.uniform(24.,54.)
        x = rng.uniform(across(morrazo,d)+.5,lens.reach(d)+3.)
        z, r = slope(x,d), rng.uniform(.24,.46)*(.45+.6*far(d))
        if any(hypot(x-a,d-b) < .42+r*.6 for a,b in homes) or z < sea+.16 or sin(.9*x+1.1*d)*sin(.8*d-.5*x) > .5:
            continue
        woods.tree(x,d,r,z-.05)
    woods.fill(where=lambda x,d: False,lamps=0,trees=('4a6d4c','5a7b55','71895c','638052'))


def gulls(rng):
    """Gulls over the fishing dock, the ship and the towers."""
    f = Frame('Gaivotas')
    for i in range(34):
        x, d, z = ((rng.uniform(1.,9.),rng.uniform(8.,19.),rng.uniform(-1.6,1.4)) if i < 14 else
                   (rng.uniform(9.,20.),rng.uniform(-14.,9.),rng.uniform(.4,3.2)) if i < 22 else (rng.uniform(-9.,9.),rng.uniform(-2.,16.),rng.uniform(7.6,11.)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.09), 1. if i < 22 else 1.4
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Branco',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Branco')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zinc')


# --- The horizon -----------------------------------------------------------------------------

def open_sea():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 145.4                             # just before the foot of the islands
    (x,z), (y,_) = lens.at(-9.,skyline+.0008,d), lens.at(15.,skyline+.0008,d)
    tree = surface('Mar aberto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    # From the tone of the modelled water up to the haze.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('596b89','757f96'),day=('8bb2ce','a0b6c3'),evening=('7191b1','8295a9'),dusk=('404a74','384976'),night=('0b3663','07305a'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    Frame('Valley • Mar aberto').face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],'Mar aberto')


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


def coast(tip, end):
    """A shore that slants down from the tip of a cape, for the sea that a tilt uncovers."""
    def place(u, low):
        t = (u-tip)/(end-tip)
        return None if t > 1. else max(low*(2.2 if low > 0. else 1.),.045*t if t > 0. else -1.)
    return place


def horizon_lines():
    """The Cíes across the mouth of the ría, the capes on either side and the hills behind them."""
    bd.mountains('Serra do Galiñeiro',[(-27.,1.9),(-24.,2.3),(-21.6,2.85),(-20.2,2.5),(-18.6,2.7),(-16.4,2.05),(-14.,1.6),(-11.5,1.2),(-9.,.8),(-7.,.5),(-5.6,.2),(-4.6,-.1)],
                 135.,skyline,haze=.52,rugged=.5,sky=.12,detail=.75,mist=.1,cover=('3f5b4c','5d7656'),treeline=1.4)
    outline = ((100,0),(122,46),(145,85),(185,70),(212,40),(230,90),(275,116),(310,92),(330,82),(370,75),(385,66),(410,76),(440,60),(460,68),(490,50),(520,38),(555,0),
               (680,0),(710,65),(738,106),(755,86),(778,110),(800,72),(830,62),(860,54),(890,34),(920,27),(935,30),(965,3),
               (980,3),(1010,40),(1050,62),(1100,71),(1150,70),(1190,50),(1240,55),(1290,38),(1340,42),(1375,60),(1405,92),(1422,76),(1442,117),(1465,66),(1490,106),(1515,127),(1550,120),(1580,82),(1600,40),(1618,0))
    isles = bd.mountains('Illas Cíes',[(-5.6+.0075*x,-.04+.0113*h) for x,h in outline],150.,skyline,haze=.52,rugged=.6,sky=.14,spread=2.6,detail=1.3,mist=.1,
                         cover=('3d5650','5c7058'),treeline=.55)
    bd.put(bd.lighthouse(.42),'Faro de Cíes',*isles.crest(.2),haze=.3,paint=True)
    bd.hills('Monte Facho e O Hío',[(8.,-.1),(8.5,.2),(9.3,.46),(10.2,.4),(11.4,.62),(12.6,.86),(13.8,1.2),(15.2,1.06),(16.8,1.5),(18.6,1.95),(20.2,1.7),(22.,2.2),(24.,2.5),(27.,2.2)],
             128.,skyline,haze=.44,woods=('48664f','70835a'),detail=.75)
    reshape('Serra do Galiñeiro',coast(-4.5,-2.6))
    reshape('Illas Cíes',lambda u, low: low if -4.95 < u < 6.58 else None)
    reshape('Monte Facho e O Hío',coast(7.8,6.95))

# --- Castro ----------------------------------------------------------------------------------

def rampart(f, loop, z0, z1, batter, slots=0):
    """A battered granite wall with a string course, a parapet and embrasures."""
    mid = middle(loop)
    def ring(k, z):
        return [(mid[0]+(x-mid[0])*k,mid[1]+(d-mid[1])*k,z) for x,d in loop]
    low, high = ring(1.+batter,z0), ring(1.,z1)
    for i in range(len(loop)):
        j = (i+1)%len(loop)
        f.face([low[i],low[j],high[j],high[i]],'Muro')
        for k,z,w in ((1.012,z1-.2,.07),(1.012,z1,.05)):
            a, b = ring(k,z)[i], ring(k,z)[j]
            f.beam(a,b,.08,w,'Granito')
        g, n = wall(f,loop[i],loop[j])
        for s in range(slots):
            panel(g,n*((s+.5)/slots-.5),-.03,z1-.1,.14,.09,'Sombra')
    f.face(ring(.998,z1-.03),'Herba')


def fortress():
    """The Castro fort of 1665: two rings of granite, sentry boxes, and the round lookout. Returns its floodlights."""
    f = Frame('Fortaleza do Castro',castro[0]+.5,castro[1]-1.3,ground(*castro),-6.)
    outer = [(-3.6,-1.3),(-2.1,-2.5),(-.5,-1.9),(1.2,-2.5),(3.3,-1.5),(3.7,.7),(2.,1.9),(-2.5,1.8)]
    rampart(f,outer,-1.5,.36,.09,4)
    rampart(f,[(-2.2,-.7),(-.9,-1.4),(1.3,-1.3),(2.3,-.3),(1.7,1.),(-1.7,1.)],.2,1.12,.07,3)
    for x,d in (outer[1],outer[3],outer[4],outer[0]):
        lathe(f.child(x,d),[(.1,.05),(.26,.17),(.62,.17),(.64,.2),(.86,.03)],'Granito',8)
    m = f.child(.5,-.1)
    lathe(m,[(1.,.62),(1.5,.62)],'Perpiaño',16)
    for i in range(16):
        arch(m.child(0.,0.,1.08,22.5*i+11.25).child(0.,-.61),.15,.18,.075,.02,'Granito','Sombra',n=4)
    lathe(m,[(1.5,.55),(1.78,.55)],'Cristal',16)
    lathe(m,[(1.78,.72),(1.86,.72)],'Branco',16)
    arch(f.child(.2,-2.21,-.75,-8.),.32,.4,.16,.05,'Granito','Porta',n=6)
    # The little battlemented tower beside it.
    t = f.child(1.42,.1)
    t.box(0.,0.,1.6,.46,.46,1.2,'Perpiaño')
    t.box(0.,0.,2.12,.54,.54,.08,'Granito')
    for x in (-.2,0.,.2):
        for d in (-.2,0.,.2):
            if x or d:
                t.box(x,d,2.24,.1,.1,.16,'Granito')
    arch(t.child(0.,-.23,1.55),.16,.2,.08,.03,'Granito','Vidreira',n=6)
    f.tube((-1.1,-.2,1.),(-1.1,-.2,2.12),.022,'Branco',n=5)
    # The flag of Galicia: a light blue band from the hoist down across the white.
    for out,tone,cloth in ((0.,'Branco',((0,0),(1,0),(1,1),(0,1))),(.01,'Azul claro',((0,1),(0,.7),(.8,0),(1,0),(1,.3),(.2,1)))):
        f.face([(-1.08+.68*u,-.2-.06*u-out,1.66-.04*u+.42*v) for u,v in cloth],tone)
    f.light('Miradoiro',(.5,-1.5,1.25),6.,.2,'ffd9a8',(.5,-.4,1.9))
    floods = [(x,-4.1) for x in (-2.9,-.1,2.7)]
    for x,d in floods:
        f.light('Fortaleza',(x,d,ground(*world(f,x,d))-ground(*castro)+.35),24.,.3,'ffcf98',(.8*x,-2.2,.1))
    return [world(f,*q) for q in floods]


def castro_hill(rng):
    """The pine-covered hill with the fort, its paths and terraces."""
    def vertex(i, j):
        x, d = castro[0]-12.+24.*i/72., castro[1]-10.5+21.*j/50.
        return xyz(x,d,ground(x,d)+.03-.2*max(0.,hypot((x-castro[0])/11.2,(d-castro[1])/9.6)-.96)*10.)
    grid_mesh('Castle hill',72,50,vertex,'Monte')
    floods = fortress()
    # Two paths wind up to the gate.
    p = Frame('Sendeiros do Castro')
    line = curve([(-3.8,31.2),(-7.,31.4),(-10.8,30.2),(-14.8,31.6),(-14.,33.),(-10.4,32.2),(-7.8,32.8),(-9.2,33.8),(-10.6,34.2)],.4)
    for a,b in zip(line,line[1:]):
        quad = [beside(a,-.16),beside(a,.16),beside(b,.16),beside(b,-.16)]
        p.face([(x,d,ground(x,d)+.07) for x,d in quad],'Terraza')
    for i,q in enumerate(line):
        if i%9 == 4:
            p.lump(*q[:2],ground(*q[:2])+.34,.05,.05,.05,'Farol',n=5,bands=2)
            p.tube((*q[:2],ground(*q[:2])),(*q[:2],ground(*q[:2])+.32),.012,'Ferro',n=3)
    # Woods, leaving out the fort, its glacis, the floodlights and the paths.
    for _ in range(1500):
        a, r = rng.uniform(0.,2*pi), sqrt(rng.random())
        x, d = castro[0]+8.9*r*cos(a), castro[1]+8.8*r*sin(a)
        if (hypot((x-castro[0]-.5)/4.6,(d-castro[1]+1.3)/3.3) < 1. or min(hypot(x-u,d-v) for u,v,_ in line) < .4
                or any(hypot(x-u,d-v) < 1.2 and d > v-.5 for u,v in floods)
                or x > across(shore,d)-2.4 or ground(x,d) < -2.2):
            continue
        town.tree(x,d,rng.uniform(.36,.62),ground(x,d)-.06)

# -------------------------------------------------------------------------------------------------

rng = Random(1609)
haze(['Tella','Tella vella','Tella parda','Tella clara','Muro','Monte','Lousa','Lousa clara','Madeira','Casca','Laranxa','Branco','Cal','Crema','Rosa','Ocre','Granito',
      'Azul','Vermello','Verde','Area','Herba','Zinc','Peirao',*('%s %d'%(k,i) for k in ('Piñeiro','Carballo') for i in range(7))],12.,58.,.42)
haze(['Cal afastada','Crema afastada','Rosa afastada','Tella afastada'],17.,54.,.5)
haze(['Batea','Carena'],16.,58.,.3)
group('09  •  Ría de Vigo')
horizon_lines()
open_sea()
water()
rafts(rng)
fleet(rng)
north_bank(rng)
group('10  •  Concatedral')
cathedral()
mark([world(nave,*p) for p in ((-3.5,0.),(3.5,0.),(3.5,11.4),(-3.5,11.4))],4.2)
floodlights()
group('11  •  Casco Vello')
land()
old_town(rng)
square(rng)
streets(rng)
yards(rng)
group('12  •  Porta do Sol')
new_town(rng)
porta_do_sol(rng)
group('13  •  Porto')
arcades(rng)
docks(rng)
ribeira(rng)
bouzas(rng)
station(rng)
marina(rng)
gardens(rng)
gulls(rng)
group('14  •  Castro e Ensanche')
town = bd.City('Vigo',36,near=13.,far=50.,top=skyline+.002,level=0.,turn=.32,shrink=.42,cell=(8.6,7.),storey=.62,pitch=.46,haze=(.03,.35),start=5.)
town.ground = lambda x, d: ground(x,d)+.02-min(.45,knoll(x,d))     # flat blocks would cut through the foot of the hill
town.reserve(*castro,14.,13.)
castro_hill(rng)
town.avenue([(-15.8,14.4),(-13.4,20.),(-7.2,25.8),(-2.6,30.6),(-1.2,37.),(-3.6,43.)],1.5,lamps=True)
town.put(bd.skyscraper(3.1,1.15,.9,style='ribbon',tone='ece7da'),-7.4,27.4,.35,name='Concello de Vigo',flood=.15)


def ashore(x, d):
    """The city behind the modelled quarters, back from the quays."""
    if x > across(shore,d)-5.6:
        return False
    return d > (max(15.6,20.+.54*(x+3.6)) if x > -13.4 else 12.6)


town.fill(lambda x,d: 'quarter',walls=('efe7d6','e9dbbb','dfc7a2','cfcabf','bfa88a','d3a588','a9a69d','c9ad84'),roofs=('b0633f','9c553a','c07a55','8f6a58'),
          roof=('flat','flat','hip','hip'),floors=(3,4,5,5,6,7),where=ashore,lamps=4,lit=.34,leafy=.7,trees=('44623f','547347','6b8650','3a5540'))
town.stats()
finish()
