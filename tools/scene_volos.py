"""Volos. The Argo sets out from the harbour, seen from above the Pagasetic Gulf, looking north-east (bearing 42 degrees).

True order from left to right: Olympus 328 and Ossa 337 (far away, both moved in to the left edge), the railway station 0, the university 38, Makrinitsa 39
with the summit of Pelion behind it, Portaria 54, Saints Constantine and Helen 71, the hill of Goritsa 90 (both flanks are drawn closer to the middle).
The quay runs from west-north-west to east-south-east, so it recedes to the right. The galley heads for the open gulf in the south-south-east before a north
wind, which also blows the flags towards the right and the viewer. The choir of the church lies in the east, so its west front looks left.

Drawn from memory and unchecked: the fronts of the university, the tobacco warehouse, the station, the brickworks and the church, the place of its bell tower,
the ferry, the outline of the ridges and the chapel on Goritsa. Invented: the pair of ram's horns on the sail, the bathing pier and the pines in the lower
right corner (the point of Pefkakia lies on that side of the bay), and the small museum.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 13., 2.7
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea = -.42                              # the water. The quay lies at zero
skyline, plain_edge = .468, .4265       # where the town meets the mountain, and the plain of Thessaly the far ranges
strand = 17.                            # bearing of the quay in the picture


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Stone','dccfb2','b9a785'), ('Pale stone','efe4cb','d3c3a1'), ('Paving','d6cab4','b7a88e'), ('Coping','e9dfc8','c6b796'), ('Asphalt','7d7c7d','5f5e63'), ('Concrete','d2cbbd','aaa191'),
        ('Rock','b9a888','85765a'), ('Wet rock','6d6452','463f31'), ('Marble','faf6ea','e0d9c8'), ('Brick','b9694a','8c4631'), ('Timber','a0714b','6c4a31'), ('Grey timber','b59f83','85705a'), ('Bark','7b6450','51402f'),
        ('Rope','cdb184','9c8054'), ('Roof felt','b1aba0','8b857b'), ('Terrace tile','c98a68','a3664a'), ('Limewash','fbf7ec','e4dbc8'), ('Straw','e0cd9f','bca070'), ('Slate','8d959c','646c75'), ('Tread','8f8c86','6b6862')):
    surface(name,tone,.82,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('White','fdfaf2'), ('Red','c8372c'), ('Blue','2b66ac'), ('Greek blue','1f5fae'), ('Navy','22365c'), ('Sky blue','79b4d6'), ('Green','3f8a63'), ('Yellow','f2c14a'), ('Orange','ea7c39'), ('Black','26272b'),
        ('Skin','d99c72'), ('Dark skin','b0744f'), ('Hair','33251e'), ('Pink','e08c9c'), ('Lavender','a497c8'), ('Turquoise','47b3ae'), ('Door','6d4a34'), ('Trim','f7eed9'), ('Shade','3f3730'), ('Shutter green','55806a'),
        ('Shutter blue','4c80ab'), ('Shutter brown','83604a'), ('Net','e0a53e'), ('Linen','fbf5e6'), ('Crimson','b3262b'), ('Rail','8a949a')):
    surface(name,tone,.58)
surface('Iron','2d3134',.42,.4)
surface('Steel','c9cfd1',.28,.65)
surface('Gold','e2ad43',.3,.6)
surface('Bronze','c98d43',.34,.68,('8a5a2c',(3.,3.,3.),.006))
surface('Glass','32495a',.2,.3)
surface('Collector','26426f',.18,.35)
surface('Pitch','2c2724',.5,texture=('191614',(2.,6.,3.),.006))
for i,(tone,shade) in enumerate((('b98350','8a5a34'),('a87243','7a4c2b'),('c79462','996a40'),('946039','6a4227'))):
    surface('Strake %d'%i,tone,.55,.04,(shade,(1.3,1.3,9.),.006))
surface('Red ochre','b8452f',.6,texture=('8c2f21',(2.,2.,6.),.004))
surface('Deck','c9a678',.74,texture=('a17d52',(1.6,1.6,4.),.006))
surface('Planks','c2ab88',.8,texture=('967f5f',(4.,1.6,2.),.01))
surface('Varnish','93562f',.42,.05,('6a3a20',(1.4,6.,3.),.005))
surface('Lamp glow','ffd693',.32,glow=6.)
surface('Fire','ff8a2a',.42,glow=3.5)
surface('Bulb','ffe7b2',.32,glow=7.)
surface('Red light','ff3a2c',.32,glow=6.)
surface('Green light','35e596',.32,glow=6.)
city_paving(material('Paving'),.62,.44,radians(strand))


def cloth(name, tone, share):
    """Canvas that lets the light through."""
    tree = surface(name,tone,.85,texture=(tone,(3.,3.,.6),.002)).node_tree
    thin, mix = tree.nodes.new('ShaderNodeBsdfTranslucent'), tree.nodes.new('ShaderNodeMixShader')
    thin.inputs[0].default_value = color(tone)
    mix.inputs[0].default_value = share
    out = tree.nodes['Material Output'].inputs['Surface']
    tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    tree.links.new(thin.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out)


for name,tone,share in (('Sail 0','f6e6c4',.5), ('Sail 1','efdcb5',.5), ('Sail seam','cdb387',.4), ('Sail red','c03a2a',.4), ('Canvas','fbf7ee',.35), ('Canvas blue','2f6fb4',.3)):
    cloth(name,tone,share)
white, warm = [], []                    # the plaster of the flats, and of the older painted houses
for name,tone,shade in (('snow','fcf9f0','e8e2d3'), ('chalk','f8f2e4','ddd4c0'), ('ivory','f5ecd4','dbcbaa'), ('cream','f3e3bf','d6be90'), ('pearl','ece8de','cac4b6'), ('shell','f4e0cf','d4b8a1')):
    white.append('Plaster '+name)
    surface(white[-1],tone,.84,texture=(shade,(1.6,1.8,2.9),.008))
for name,tone,shade in (('ochre','e9ba68','c08f49'), ('honey','eecf90','caa65f'), ('coral','e0a182','b87756'), ('azure','b0ccd9','86a8b8'), ('rose','ebc5b4','c89a86')):
    warm.append('Plaster '+name)
    surface(warm[-1],tone,.84,texture=(shade,(1.6,1.8,2.9),.008))
tiles = [city_pantiles('Tiles '+name,tone,shade) for name,tone,shade in (('red','c66e4b','904a32'), ('old','b47251','7d4c33'), ('pale','d08f63','a0603f'))]

panes = []
for i,(base,shade,tint,gain) in enumerate((
        ('5a7a92','35495e','986549',.02), ('697b87','383e4d','c78747',.05), ('4d667a','2d3345','ffc065',.6),
        ('4e4f53','252529','ffbe73',1.7), ('5c4f47','2e262a','ef8b35',1.3), ('68645f','2f2d36','ffd291',2.2))):
    panes.append('Pane %d'%i)
    bs = surface(panes[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pine',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Leaf',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olive',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Palm',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('b3245c','c22f6a','d9488a','ea7fb0','f3b3cd','f1efe4','f6e3a2')):
    foliage('Blossom %d'%i,tone,(tone,(9.,9.,9.),.02))


def pane(rng, lit=False):
    return panes[rng.choice((2,3,3,4,4,5) if lit else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def smooth(points, step):
    """A smooth line through points of any dimension, about `step` metres apart."""
    out = []
    P = [np.array(p,float) for p in points]
    for i in range(len(P)-1):
        a, b, c, e = P[max(0,i-1)], P[i], P[i+1], P[min(len(P)-1,i+2)]
        n = max(1,round(float(np.linalg.norm(c-b))/step))
        for j in range(n):
            t = j/n
            out.append(tuple((.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)).tolist()))
    return out+[tuple(P[-1].tolist())]


def eases(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def rows_of(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def enclosed(X, D, loop):
    """Which points lie inside an outline."""
    inside = np.zeros(np.shape(X),bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if b != e:
            inside ^= ((b > D) != (e > D)) & (X < (c-a)*(D-b)/(e-b)+a)
    return inside


def distances(X, D, line):
    """Distance of every point from a polyline."""
    best = np.full(np.shape(X),1e9)
    for (a,b),(c,e) in zip(line,line[1:]):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
    return best


cs, sn = cos(radians(strand)), sin(radians(strand))


def quay(s, r=0.):
    """Camera-local (x, d) of a point s metres along the quay and r metres inland."""
    return s*cs-r*sn, .9+s*sn+r*cs


def inland(x, d):
    """The same backwards: (s, r)."""
    return x*cs+(d-.9)*sn, (d-.9)*cs-x*sn


def waterfront(name):
    """A frame on the quay: x runs along it to the right, d inland."""
    return Frame(name,*quay(0.),0.,strand)


# The shore from left to right: the quay, the beach of Anavros, the rocks below Goritsa.
quay_end = 12.6
beach = smooth([quay(quay_end),(13.5,4.5),(15.2,3.6),(16.6,1.9),(17.7,.2),(19.4,-1.2),(21.8,-2.),(25.,-2.2),(30.,-2.6),(38.,-2.4)],.5)
coast = [quay(-40.),*beach]
mainland = coast+[(60.,60.),(-60.,60.)]
# The point of Pefkakia in the lower right corner, on this side of the bay.
cape = smooth([(44.,-29.),(27.,-31.5),(20.6,-33.4),(16.6,-36.6),(14.,-40.6),(13.4,-45.4),(14.6,-50.6),(16.8,-56.),(19.6,-63.),(23.,-72.)],.6)
point = cape+[(60.,-72.),(60.,-29.)]


# --- Frames ----------------------------------------------------------------------------------

class Scaled(Frame):
    """A frame whose metre is k metres of the scene, for things that are larger or smaller than drawn."""
    def child(self, *args, **options):
        g = Frame.child(self,*args,**options)
        g.__class__, g.k = Scaled, self.k
        return g

    def tube(self, a, b, radius, mat, end=None, n=7):
        Frame.tube(self,a,b,radius*self.k,mat,None if end is None else end*self.k,n)

    def beam(self, a, b, width, depth, mat):
        Frame.beam(self,a,b,width*self.k,depth,mat)


def scaled(f, k):
    """The same frame with a metre k times as long."""
    g = f.child()
    g.__class__, g.k = Scaled, k*getattr(f,'k',1.)
    g.x, g.d, g.z = k*f.x, k*f.d, k*f.z
    return g


def spot(f):
    """The origin of a frame in camera-local metres: x to the right, d away, z up."""
    return tuple(float(f.origin.dot(xyz(*axis))) for axis in ((1,0,0),(0,1,0),(0,0,1)))


def skin(name, grids):
    """One smooth mesh from grids of points. Every grid is (rows, material or function of row and column)."""
    vs, fs, ids, mats = [], [], [], {}
    for rows,mat in grids:
        k, n = len(vs), len(rows[0])
        vs += [p for row in rows for p in row]
        for i in range(len(rows)-1):
            for j in range(n-1):
                m = mat(i,j) if callable(mat) else mat
                fs.append((k+i*n+j,k+i*n+j+1,k+(i+1)*n+j+1,k+(i+1)*n+j))
                ids.append(mats.setdefault(m,len(mats)))
    return mesh(name,vs,fs,list(mats),True,ids)


def lathe(f, levels, mat, n=8, lid=True, phase=0.):
    """Rings of (height, radius) round the axis of the frame."""
    rings = [[(r*cos(phase+2*pi*i/n),r*sin(phase+2*pi*i/n),z) for i in range(n)] for z,r in levels]
    pts = [p for ring in rings for p in ring]
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n)]
    f.shape(pts,fs+([tuple(range((len(levels)-1)*n,len(levels)*n))] if lid else []),mat)


def hip(f, w, l, z, rise, mat, eaves=.08, lip='Trim'):
    """A hipped roof over w x l metres."""
    a, b = w*.5+eaves, l*.5+eaves
    if lip:
        f.box(0.,0.,z-.02,2*a,2*b,.04,lip)
    p, q = (max(.03,a-b),0.) if a >= b else (0.,max(.03,b-a))
    c = [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z),(-p,-q,z+rise),(p,q,z+rise)]
    f.shape(c,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if a >= b else [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],mat)


def gable(f, w, l, z, rise, mat, wall, eaves=.07, over=.05):
    """A saddle roof whose ridge runs inland (d). The gables stand in front and behind."""
    a, b, t = w*.5, l*.5, .035
    k = rise/a
    for y,s in ((-b,1),(b,-1)):
        f.face([(-a,y,z),(a,y,z),(0.,y,z+rise)][::s],wall)
    x, y, low = a+eaves, b+over, z-eaves*k
    for s in (-1,1):
        f.face([(s*x,-y,low+t),(s*x,y,low+t),(0.,y,z+rise+t),(0.,-y,z+rise+t)][::s],mat)
        f.face([(s*x,-y,low),(s*x,-y,low+t),(0.,-y,z+rise+t),(0.,-y,z+rise)][::s],mat)
        f.face([(s*x,-y,low),(s*x,y,low),(s*x,y,low+t),(s*x,-y,low+t)][::s],mat)


def arched(f, x, z, w, h, mat, y=-.012, n=6, frame=None, border=.03):
    """A round-headed opening on a wall that looks towards -d."""
    def outline(w, h, y):
        r = w*.5
        return [(x-r,y,z),(x+r,y,z)]+[(x+r*cos(pi*i/n),y,z+h-r+r*sin(pi*i/n)) for i in range(n+1)]
    if frame:
        f.face(outline(w+2*border,h+border,y+.004),frame)
    f.face(outline(w,h,y),mat)


def flag(f, h, l=.6):
    """The flag of Greece on a pole of height h. The north wind blows it towards the right and the viewer."""
    f.tube((0.,0.,0.),(0.,0.,h),.011,'White',.008,n=5)
    f.lump(0.,0.,h+.015,.02,.02,.02,'Gold',n=6,bands=2)
    x, d, z = spot(f)
    rows = []
    for i in range(15):
        u = i/14.
        a, b = .8*l*u+.05*l*sin(5.4*u)*u, -.6*l*u+.1*l*sin(7.6*u+.6)*u
        rows.append([xyz(x+a,d+b,z+h-.02-l*.667*j/9.-.1*l*u*u+.02*l*sin(6.*u)) for j in range(10)])
    def mat(i, j):
        if i < 5 and j < 5:
            return 'White' if i == 2 or j == 2 else 'Greek blue'
        return 'White' if j%2 else 'Greek blue'
    skin('Σημαία',[(rows,mat)])['breeze'] = 1.


def lit_lamp(f, at, watts, radius=.12, tone='ffc27c'):
    f.light('Lamps',at,watts,radius,tone)


# --- People ----------------------------------------------------------------------------------

def person(f, rng, h=.24):
    h *= rng.uniform(.88,1.1)
    shirt = rng.choice(('White','White','Blue','Red','Yellow','Sky blue','Green','Pink','Lavender','Navy','Orange','Turquoise'))
    legs, tone = rng.choice(('Navy','Navy','Limewash','Door','Steel')), rng.choice(('Skin','Skin','Skin','Dark skin'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,tone,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,shirt,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,tone,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Hair','Hair','Timber','Straw','White')),.045*h,n=6)


def people(name, spots, rng, h=.24):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.56*h
            person(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


# --- The gulf --------------------------------------------------------------------------------

# Where the Argo lies: x, d, heading, and the length of her hull. She holds course for the open sea in the south.
argo_at, argo_turn, argo_k, argo_long = (-.2,-14.6), -30., 1.2, 15.6
# Everything else under way: kind, x, d, heading, length, beam, strength of the wake.
traffic = [('caique',-4.15,-51.6,168.,4.3,1.5,.8), ('lamp boat',-.1,-52.5,168.,1.5,.6,.45), ('lamp boat',1.9,-52.95,168.,1.5,.6,.45), ('caique',-12.,-29.5,24.,3.5,1.22,.8), ('caique',17.6,-16.,205.,2.6,.92,.7),
           ('yacht',9.9,-27.,18.,3.7,1.05,.8), ('yacht',-13.9,-12.6,200.,2.4,.7,.5), ('yacht',-15.3,-43.,30.,4.,1.15,.8), ('launch',11.6,-9.9,196.,2.1,.66,1.),
           ('dinghy',12.6,-3.9,150.,1.05,.4,.3), ('dinghy',14.3,-5.4,146.,1.05,.4,.3), ('dinghy',12.,-6.4,152.,1.05,.4,.3), ('dinghy',15.9,-7.4,150.,1.05,.4,.3)]


def water_material():
    """Shallows, wind, foam and the path of the low sun are fields on the sheet."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.38)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('0b4b79'), color('1f82b3')
    out = bs.inputs['Base Color'].links[0].from_socket
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def grain(scale, low, high):
        size, noise, band = add('ShaderNodeVectorMath'), add('ShaderNodeTexNoise'), add('ShaderNodeMapRange')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    for label,tone in (('Shallows','57c0b4'),('Wind','78b1ce')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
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
    white_, surf, lace = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader'), add('ShaderNodeMath')
    white_.inputs[0].default_value = color('f4fbfa')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    for k,(scale,low,high,gain,short) in enumerate((((2.9,2.9,1.),.22,.62,1.45,1.1),((9.,9.,1.),.25,.5,1.6,.85))):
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
    link(white_.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def wake(X, D, x, d, turn, l, b, power):
    """White water at the bow, along the sides and behind a boat under way."""
    t = radians(turn)
    s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
    q = .5*l-s
    fine = l**.6
    flank = .5*b*np.clip(q/(.22*l),0.,1.)
    arms = np.exp(-((v-flank-.16*np.maximum(0.,q-.12*l))/(.07+.03*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.5*fine))*(q > -.06)
    trail = np.exp(-(v/(.42*b+.09*np.maximum(0.,q-l)))**2)*np.exp(-np.maximum(0.,q-l)/(1.9*fine))*(q > .97*l)
    bow = np.exp(-((v-flank)/.13)**2)*np.exp(-np.maximum(0.,q)/(.8*fine))*(q > -.2)
    return power*np.maximum(np.maximum(.9*arms,1.1*bow),trail)


def gulf():
    """The bay in one sheet, finest round the Argo."""
    water_material()
    rows = rows_of((-72.,-44.,.6),(-44.,-25.,.32),(-25.,-5.,.165),(-5.,9.,.3))
    cols = rows_of((-31.,-9.5,.42),(-9.5,12.5,.165),(12.5,31.,.42))
    X = cols[:,None]/np.array([lens.scale(d,sea) for d in rows])
    D = np.broadcast_to(rows,X.shape)
    dry = enclosed(X,D,mainland)|enclosed(X,D,point)
    wall, sand, rocks = distances(X,D,[quay(-40.),quay(quay_end)]), distances(X,D,beach[:14]), np.minimum(distances(X,D,beach[13:]),distances(X,D,cape))
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    off = np.minimum(np.minimum(wall,sand),rocks)
    swell = np.sin(1.3*(.34*X+.94*D)+.9*np.sin(.23*X-.3*D))
    Z = .012*np.sin(.9*X+3.2*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(1.1*X-5.1*D+.5*np.cos(1.413*X-.841*D))+.022*swell*eases((off-.4)/3.)
    foam = .3*np.exp(-(np.maximum(0.,wall-.04+.4*lap)/.08)**2)
    foam = np.maximum(foam,np.exp(-((np.minimum(sand+.1,rocks)+.55*lap)/(.2+.42*wild))**2))
    foam = np.maximum(foam,.6*np.exp(-((np.minimum(sand+.1,rocks)-.95+1.1*lap)/.14)**2)*eases((wild-.36)/.3))
    caps = eases((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.5)/.16)*eases((bd._fractal(.16*X,.2*D,48,2)-.04)/.2)*eases((swell+.1)/.6)
    foam = np.maximum(foam,.42*caps*eases((off-1.)/3.))
    for _,x,d,turn,l,b,power in traffic:
        foam = np.maximum(foam,wake(X,D,x,d,turn,l,b,power))
    foam = np.maximum(foam,wake(X,D,*argo_at,argo_turn,argo_long,2.1,1.))
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    u = X*np.array([lens.scale(d,sea) for d in rows])
    wide, fade = .5+.03*np.maximum(0.,3.-D), np.interp(D,(-60.,-32.,0.),(.12,.42,1.))
    fields = dict(
        Foam=np.clip(foam,0.,1.4),
        Shallows=np.clip(.72*np.exp(-np.minimum(sand/2.6,rocks/1.7))+.2*np.exp(-wall/.8),0.,1.),
        Wind=np.clip(.05+.5*np.clip(.45+1.3*tide,0.,1.)*(.35+.65*eases((-8.-D)/26.))+.07*np.maximum(0.,swell),0.,.6),
        Sunset=np.exp(-((u-sunset)/wide)**2)*fade, Sunrise=np.exp(-((u-sunrise)/wide)**2)*fade)
    wet = ~dry|(off < .5)
    n, m = X.shape
    use = np.zeros((n-1,m-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= wet[i:n-1+i,j:m-1+j]
    i, j = np.nonzero(use)
    used, back = np.unique(np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1),return_inverse=True)
    pts = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],sea+Z.ravel()[used]),1).tolist()]
    ob = mesh('Παγασητικός',pts,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])


# --- Ground and quay -------------------------------------------------------------------------

inner = 10.6                            # how far inland the scene's own streets reach before the kit takes over


def ground():
    """Paved ground behind the quay, and the wall with its coping."""
    f = Frame('Road bed')
    ss = rows_of((-40.,quay_end,2.4)).tolist()
    for a,b in zip(ss,ss[1:]):
        for p,q in ((.12,3.),(3.,inner+.5)):
            f.face([(*quay(a,p),0.),(*quay(b,p),0.),(*quay(b,q),0.),(*quay(a,q),0.)],'Paving' if p < 3. else 'Concrete')
    # The paving turns inland at Saints Constantine and Helen, where
    # the straight quay joins the sand in front of the church.
    from city_details import ground_patch
    ground_patch('Paving',(quay_end-.48,quay_end+1.25),(1.45,6.8),0.,
                 place=quay,cells=(4,9),below=.044)
    g = waterfront('Προκυμαία')
    for a,b in zip(ss,ss[1:]):
        g.box((a+b)*.5,.2,-.45,b-a,.36,.8,'Stone')
    n = round((quay_end+34.)/.95)
    for i in range(n):
        s = -34.+(i+.5)*(quay_end+34.)/n
        g.box(s,.17,.012,.93*(quay_end+34.)/n,.46,.1,'Coping')
        if i%3 == 1:
            lathe(g.child(s,.2,.06),[(0.,.055),(.05,.04),(.1,.065),(.13,.05)],'Iron',7)


# --- The Argo --------------------------------------------------------------------------------

# Keel and gunwale (x, z) and half the breadth, from the tip of the curled stern to the stem.
ribs = [(-5.36,2.86,-5.5,2.74,.02), (-5.7,3.1,-5.74,2.9,.035), (-6.16,3.12,-6.06,2.86,.05), (-6.6,2.86,-6.38,2.56,.07), (-6.88,2.36,-6.56,2.1,.1), (-6.94,1.78,-6.5,1.7,.16), (-6.78,1.18,-6.2,1.4,.28), (-6.42,.62,-5.74,1.19,.45),
        (-5.94,.2,-5.16,1.03,.6), (-5.3,-.08,-4.5,.92,.73), (-4.4,-.18,-3.7,.84,.83), (-3.,-.2,-2.6,.78,.9), (-1.5,-.2,-1.4,.74,.94), (0.,-.2,0.,.73,.95), (1.6,-.2,1.6,.75,.92), (3.,-.2,3.,.81,.84), (4.1,-.2,4.06,.91,.7),
        (4.95,-.2,4.84,1.04,.5), (5.52,-.2,5.36,1.18,.28), (5.84,-.2,5.7,1.3,.07)]
ribs = np.array(smooth(ribs,.24))
strakes = ((0.,'Pitch'),(.16,'Pitch'),(.32,'Strake 1'),(.43,'Strake 0'),(.54,'Strake 2'),(.65,'Strake 0'),(.76,'Red ochre'),(.88,'Strake 3'),(1.,None))
seats = [-4.02+.337*i for i in range(25)]


def plank(i, t, s=1.):
    """A point on the side of the hull: station, share of the height, side."""
    xk, zk, xs, zs, b = ribs[i]
    full = min(1.,b/.8)
    y = .022+b*(full*(1.-(1.-t)**3)+(1.-full)*t**.8)
    return float(xk+(xs-xk)*t), float(s*y), float(zk+(zs-zk)*t)


def beam_at(x, z):
    """Half the breadth of the hull where it is x forward and z high."""
    at = [plank(i,min(1.,max(0.,(z-ribs[i][1])/(ribs[i][3]-ribs[i][1])))) for i in range(len(ribs)//3,len(ribs))]
    return float(np.interp(x,[q[0] for q in at],[q[1] for q in at]))


def rail_at(x):
    """Gunwale of the hull at x: half breadth and height."""
    at = [plank(i,1.) for i in range(len(ribs)//3,len(ribs))]
    return tuple(float(np.interp(x,[q[0] for q in at],[q[k] for q in at])) for k in (1,2))


def argonaut(f, h, tunic, cloak=None, hair='Hair', reach=None, helmet=False):
    """A standing figure that looks towards +x, with a cloak and one arm out to a point."""
    for s in (-1,1):
        f.tube((.0,s*.06*h,0.),(.01*h,s*.05*h,.44*h),.036*h,'Skin',.05*h,n=5)
    f.tube((0.,0.,.38*h),(0.,0.,.6*h),.13*h,tunic,.1*h,n=7)
    f.tube((0.,0.,.6*h),(0.,0.,.82*h),.1*h,tunic,.115*h,n=7)
    f.lump(.01*h,0.,.91*h,.06*h,.058*h,.075*h,'Skin',n=7)
    f.lump(-.015*h,0.,.94*h,.07*h,.068*h,.06*h,'Bronze' if helmet else hair,n=7)
    if helmet:
        f.face([(-.12*h,0.,.9*h),(.05*h,0.,1.02*h),(-.02*h,0.,1.09*h),(-.13*h,0.,1.02*h)],'Crimson')
    for s in (-1,1):
        end = reach if reach and s < 0 else (.1*h,s*.17*h,.5*h)
        f.tube((0.,s*.12*h,.78*h),end,.03*h,'Skin',.024*h,n=5)
    if cloak:
        rows = [[(-.06*h-.1*h*t*cos(1.2*a)-.05*h*t,.135*h*(1.+.5*t)*a,(.83-.6*t)*h) for a in (-1.,-.5,0.,.5,1.)] for t in (0.,.35,.7,1.)]
        for p,q in zip(rows,rows[1:]):
            for i in range(4):
                f.face([p[i],p[i+1],q[i+1],q[i]],cloak)


def rower(f, side, tunic, hair):
    """An oarsman on his bench, his face towards the stern (+x of his own frame)."""
    lean = .035
    f.tube((0.,0.,0.),(lean,0.,.33),.082,tunic,.1,n=6)
    f.lump(.06,0.,.03,.15,.1,.06,tunic,n=6,bands=2)
    f.lump(lean*1.25,0.,.44,.056,.054,.07,'Skin',n=6)
    f.lump(lean*1.25-.016,0.,.468,.064,.062,.052,hair,n=6,bands=2)
    for s in (-1,1):
        # Grip the shaft at two different points, mirrored on the two banks.
        t = (.2-side*s*.066)/2.72
        elbow = (.15,s*.127,.19)
        f.tube((lean,s*.1,.29),elbow,.029,tunic,.026,n=4)
        f.tube(elbow,(.30+.22*t,s*.066,.25-.83*t),.025,'Skin',.02,n=4)


def sun_shield(f):
    """Painted timber with a hammered boss. Each point sits on the curved face."""
    rim = [(.148*cos(i*pi/8),0.,.148*sin(i*pi/8)) for i in range(16)]
    inside = [(.87*x,-.019,.87*z) for x,_,z in rim]
    for i in range(16):
        f.face([rim[i-1],rim[i],inside[i],inside[i-1]],'Gold')
    f.face(inside,'Navy')
    f.face([(x*(.91 if i%2 == 0 else .37),-.024,z*(.91 if i%2 == 0 else .37))
            for i,(x,_,z) in enumerate(inside)],'Yellow')
    f.lump(0.,-.027,0.,.04,.025,.04,'Gold',n=8,bands=2)


def brazier(f, x, y, deck, rim, h, power):
    """Deck standard with a flared basket and a flame caught by the wind."""
    f.tube((x,y,deck),(x,y,rim-.06),.032,'Strake 3',.024,n=6)
    g = f.child(x,y,rim)
    lathe(g,[(-.14,.036),(-.065,.094),(-.02,.113),(0.,.108)],'Bronze',8)
    for i in range(8):
        a = pi*i/4
        g.tube((.08*cos(a),.08*sin(a),-.065),(.114*cos(a),.114*sin(a),.034),.01,'Gold',n=4)
    g.tube((0.,0.,-.01),(-.022,.006,h*.43),.083,'Fire',.06,n=7)
    g.tube((-.022,.006,h*.43),(-.14,0.,h),.06,'Lamp glow',.002,n=7)
    g.tube((.049,-.044,.002),(.013,-.058,h*.58),.04,'Bulb',.003,n=5)
    lit_lamp(g,(0.,0.,h*.7),power,.128,'ffac56')


def argo():
    """A slender galley of timber: ram, eye, high curled stern, twenty-five oars a side, a square sail set before the north wind."""
    rng = Random(1510)
    f = scaled(Frame('Αργώ',*argo_at,sea,argo_turn),argo_k)
    n = len(ribs)
    levels = [t for t,_ in strakes]
    grids = []
    for s in (-1,1):
        rows = [[f.p(*plank(i,t,s)) for t in levels] for i in range(n)]
        grids.append((rows if s < 0 else rows[::-1],lambda i,j: strakes[j][1]))
    skin('Αργώ • σκαρί',grids)
    # The post at the stern and the stem at the bow, both swept out of the keel.
    spine = [(float(r[0]),0.,float(r[1])) for r in ribs[:next(i for i in range(n) if ribs[i][0] > -5.4 and ribs[i][1] < .1)]]
    for a,b in zip(spine,spine[1:]):
        f.beam((a[0],0.,a[2]),(b[0],0.,b[2]),.085,.12,'Strake 3')
    stem = smooth([(5.72,0.,-.2),(5.86,0.,.4),(5.88,0.,1.),(5.86,0.,1.5),(5.96,0.,1.86),(6.2,0.,2.06),(6.46,0.,2.02)],.2)
    for i,(a,b) in enumerate(zip(stem,stem[1:])):
        k = 1.-.55*max(0.,i-4)/(len(stem)-5)
        f.beam(a,b,.17*k,.13*k,'Strake 3')
    f.lump(6.5,0.,1.98,.075,.07,.085,'Gold',n=8)
    for i,(up_,out,mat) in enumerate(((.62,.34,'Red ochre'),(.74,.12,'Strake 2'),(.78,-.12,'Red ochre'),(.7,-.36,'Strake 2'),(.52,-.56,'Red ochre'))):       # the fan of feathers at the tip
        line = smooth([(-5.62+.04*i,0.,2.88),(-5.5+.45*(.3-out*.3),0.,2.98+.4*up_),(-5.42-.75*out,0.,2.92+up_)],.12)
        for j,(a,b) in enumerate(zip(line,line[1:])):
            f.beam(a,b,.11*(1.-.6*j/len(line)),.044+.007*((2*i)%5),mat)
    for s in (-1,1):
        for t,r,mat in ((.76,.02,'Strake 3'),(.54,.017,'Strake 3')):                                                                      # wales
            line = [plank(i,t,s) for i in range(0,n,2)]
            for (a,b,c),(p,q,e) in zip(line,line[1:]):
                f.tube((a,b+s*.012,c),(p,q+s*.012,e),r,mat,n=5)
        first = n//4
        for i in range(first,n-1):                                                                                                       # rail and bulwark
            (a,b,c), (p,q,e) = plank(i,1.,s), plank(i+1,1.,s)
            top = [(a,b+s*.03,c+.03),(p,q+s*.03,e+.03),(p,q-s*.06,e+.03),(a,b-s*.06,c+.03)]
            f.face(top if s < 0 else top[::-1],'Strake 2')
            side_ = [(a,b+s*.03,c-.02),(p,q+s*.03,e-.02),(p,q+s*.03,e+.03),(a,b+s*.03,c+.03)]
            f.face(side_ if s < 0 else side_[::-1],'Strake 3')
            low = max(.3,c-.42), max(.3,e-.42)
            wall_ = [(a,b-s*.06,c+.03),(p,q-s*.06,e+.03),(p,q-s*.09,low[1]),(a,b-s*.09,low[0])]
            f.face(wall_ if s < 0 else wall_[::-1],'Strake 1')
        for i in range(n//3,n-6):                                                                                                         # a plain row of cream studs on the red strake
            if i%2:
                x, y, z = plank(i,.82,s)
                f.box(x,y+s*.006,z,.07,.014,.05,'Linen')
    decks = [(-5.5,.86),(-4.5,.8),(-4.34,.36),(4.2,.36),(4.3,.72),(5.3,.9)]                                                            # steersman's deck, benches, foredeck
    for (a,za),(b,zb) in zip(decks,decks[1:]):
        m = max(1,round((b-a)/.9))
        for k in range(m):
            p, q = a+(b-a)*k/m, a+(b-a)*(k+1)/m
            yp, yq = rail_at(p)[0]-.06, rail_at(q)[0]-.06
            f.face([(p,-yp,za+(zb-za)*k/m),(q,-yq,za+(zb-za)*(k+1)/m),(q,yq,za+(zb-za)*(k+1)/m),(p,yp,za+(zb-za)*k/m)],'Deck')
    f.box(0.,0.,.5,8.3,.24,.05,'Strake 2')                                                                                              # the gangway down the middle
    for i,x in enumerate(seats):
        half, high = rail_at(x)
        f.box(x,0.,.52,.13,2.*half-.2,.04,'Strake 1')
        for s in (-1,1):
            if i%4 == 2:
                sun_shield(f.child(x-.12,s*(half+.072),high-.132,0. if s < 0 else 180.))
            rower(f.child(x+.06,s*.5,.55,180.),s,rng.choice(('Linen','Linen','Limewash')),rng.choice(('Hair','Hair','Hair','Timber','Straw')))
            # The oars all lie at the same angle, their blades just in the water.
            a, b = (x-.24,s*.3,.8), (x-.46,s*3.02,-.03)
            u = [q-p for p,q in zip(a,b)]
            t = (half-.3)/2.72
            x0, z0 = a[0]+t*u[0], a[2]+t*u[2]
            # A dark, bronze-edged oar port at the actual intersection with the planking.
            y0 = beam_at(x0,z0)
            f.tube((x0,s*(y0-.015),z0),(x0,s*(y0+.041),z0),.061,'Bronze',n=8)
            f.tube((x0,s*(y0+.04),z0),(x0,s*(y0+.046),z0),.048,'Pitch',n=8)
            f.tube(a,b,.029,'Strake 2',.024,n=5)
            wide = .088
            p, q = [b[k]-.09*u[k] for k in range(3)], [b[k]+.07*u[k] for k in range(3)]
            f.shape([(p[0]-.02,p[1],p[2]+.012),(p[0]+.02,p[1],p[2]+.012),(q[0]+wide,q[1],q[2]+.012),(q[0]-wide,q[1],q[2]+.012),(b[0]-.05-wide*.7,b[1]+s*.42,b[2]-.08),(b[0]-.05+wide*.7,b[1]+s*.42,b[2]-.08)],
                    [(0,1,2,3)[::s],(3,2,5,4)[::s]],'Limewash')
            splash(f,b[0]-.02,b[1]+s*.16,rng)
    # The eye on both bows, laid on the planks in small pieces.
    for s in (-1,1):
        for w,h,x,z,slim,out,mat in ((.46,.27,4.8,.68,.4,.012,'Black'),(.4,.215,4.8,.68,.42,.02,'White'),(.17,.18,4.84,.69,0.,.028,'Blue'),(.085,.09,4.85,.69,0.,.036,'Black')):
            rings = []
            for r in (.02,.34,.67,1.):
                loop = [(x+r*w*cos(pi*k/12),z+r*h*sin(pi*k/12)*(1.-slim*abs(cos(pi*k/12))**1.5)) for k in range(24)]
                rings.append([(q,s*(beam_at(q,e)+out),e) for q,e in loop])
            for p,q in zip(rings,rings[1:]):
                for k in range(24):
                    f.face([p[k],q[k],q[(k+1)%24],p[(k+1)%24]][::-s],mat)
    # A ram sheathed in bronze.
    ram = [[(x,-.5*w,z-.5*h),(x,.5*w,z-.5*h),(x,.5*w,z+.5*h),(x,-.5*w,z+.5*h)] for x,w,h,z in ((5.35,.34,.4,.12),(5.8,.24,.36,.12),(6.4,.16,.24,.1),(6.95,.1,.14,.09))]
    for a,b in zip(ram,ram[1:]):
        for k in range(4):
            f.face([a[k],a[(k+1)%4],b[(k+1)%4],b[k]][::-1],'Bronze')
    f.face(ram[-1][::-1],'Bronze')
    for z in (.02,.1,.18):
        f.box(6.78,0.,z,.46,.24,.03,'Bronze')
    # Two steering oars and the men on deck.
    for s in (-1,1):
        f.tube((-4.78,s*.5,1.62),(-5.72,s*.98,.02),.034,'Strake 2',n=6)
        f.shape([(-5.44,s*.86,.52),(-5.24,s*.78,.4),(-5.72,s*1.02,-.2),(-6.02,s*1.1,-.12)],[(0,1,2,3)],'Strake 3')
        f.tube((-4.78,s*.5,1.6),(-4.72,s*.2,1.6),.02,'Strake 3',n=5)
    argonaut(f.child(-4.95,0.,.84),.8,'Limewash','Blue',reach=(.2,-.2,.72))
    argonaut(f.child(4.72,.02,.8),.84,'Linen','Crimson',helmet=True,reach=(.26,-.16,.62))
    f.tube((4.98,-.14,.8),(4.98,-.14,2.02),.014,'Strake 3',n=5)
    f.tube((4.98,-.14,2.02),(4.98,-.14,2.2),.035,'Bronze',.003,n=5)
    bard = f.child(-.62,0.,.53)
    argonaut(bard,.74,'Yellow',reach=(.16,-.1,.5))
    for a,b in (((.16,-.16,.34),(.2,-.24,.62)),((.16,-.02,.34),(.2,.06,.62)),((.2,-.24,.6),(.2,.06,.6)),((.16,-.16,.35),(.16,-.02,.35))):
        bard.tube(a,b,.016,'Gold',n=4)
    argonaut(f.child(1.55,0.,.53),.78,'Linen','Yellow',hair='Straw')
    for x,mat,inner_ in ((-4.62,'Bronze','Crimson'),(-5.02,'White','Blue'),(-5.42,'Crimson','Gold')):
        for s in (-1,1):
            y, z = rail_at(x)
            g = f.child(x,s*(y+.05),z-.1,0. if s < 0 else 180.)
            for r,out,m in ((.189,.0,mat),(.137,.02,inner_),(.069,.035,mat)):
                loop = [(r*cos(2*pi*k/14),-out,r*sin(2*pi*k/14)) for k in range(14)]
                g.face(loop,m)
            g.lump(0.,-.038,0.,.035,.025,.035,'Gold',n=7,bands=2)
    rigging(f)
    brazier(f,-5.46,-.2,.82,1.94,.29,27.)
    brazier(f,5.23,.03,.86,1.71,.225,24.)
    for i,x in enumerate((-3.13,-1.1,.93,2.94)):
        half, high = rail_at(x)
        for s in (-1,1):
            brazier(f,x,s*half,high,high+.51,.185+s*(.018,-.022,.031,-.009)[i],11.)
    # Raking light on the fabric picks up the belly between the bolt ropes.
    f.light('Αργώ • πανί',(3.05,-1.74,1.74),99.,1.1,'ffd186',(.83,-.27,3.61))
    for x in (-4.,-.3,3.35):
        f.light('Αργώ • κουπιά',(x,-3.1,2.2),33.,1.75,'ffbc74',(x,-.7,.62))


def splash(f, x, y, rng):
    """A ring of foam where a blade enters the water."""
    n = 9
    inner_, outer = [], []
    for k in range(n):
        a, r = 2*pi*k/n, rng.uniform(.8,1.25)
        inner_.append((x+.1*cos(a)*r,y+.07*sin(a)*r,.026))
        outer.append((x+.2*cos(a)*r,y+.14*sin(a)*r,.02))
    for k in range(n):
        if rng.random() < .82:
            f.face([inner_[k],outer[k],outer[(k+1)%n],inner_[(k+1)%n]],'Foam')


def rigging(f):
    """Mast, yard and sail. The ornament is a plain pair of ram's horns in red between two bands."""
    foot, top, brace = .38, 5.72, radians(62.)
    mast = .3
    f.tube((mast,0.,foot-.1),(mast,0.,top),.075,'Strake 1',.045,n=9)
    f.lump(mast,0.,top+.05,.07,.07,.08,'Gold',n=8)
    ey, nx = (cos(brace),sin(brace)), (sin(brace),-cos(brace))
    yard, half = 5.12, 2.5
    def sail(u, v, out=0.):
        """u from -1 to 1 across, v from 0 at the foot to 1 at the yard."""
        w = (2.2+.2*v)*u
        belly = .62*(1.-u*u*.92)*sin(pi*(.14+.74*(1.-v)))+.05+out
        z = 1.72+.1*(1.-u*u)*(1.-v)+(yard-.05-1.72)*v
        return mast+ey[0]*w+nx[0]*belly,ey[1]*w+nx[1]*belly,z
    f.tube((mast+nx[0]*.06-ey[0]*half,nx[1]*.06-ey[1]*half,yard),(mast+nx[0]*.06,nx[1]*.06,yard+.02),.03,'Strake 1',.055,n=7)
    f.tube((mast+nx[0]*.06,nx[1]*.06,yard+.02),(mast+nx[0]*.06+ey[0]*half,nx[1]*.06+ey[1]*half,yard),.055,'Strake 1',.03,n=7)
    cols, rows = 24, 18
    skin('Αργώ • πανί',[([[f.p(*sail(-1.+2.*i/cols,j/rows)) for j in range(rows+1)] for i in range(cols+1)][::-1],
                         lambda i,j: 'Sail %d'%((i//3)%2))])
    def on_sail(p, q, out=.02):
        """A point p metres right of the middle of the canvas and q metres above it."""
        return sail(p/2.3,.5+q/3.35,out)
    def ribbon(line, wide):
        """A red line painted on the canvas through (p, q). It narrows from wide[0] to wide[1]."""
        pts = []
        for k,(p,q) in enumerate(line):
            (a,b), (c,e) = line[max(0,k-1)], line[min(len(line)-1,k+1)]
            m, w = max(1e-6,hypot(c-a,e-b)), .5*(wide[0]+(wide[1]-wide[0])*k/(len(line)-1))
            pts.append((on_sail(p-(e-b)/m*w,q+(c-a)/m*w),on_sail(p+(e-b)/m*w,q-(c-a)/m*w)))
        for (a,b),(c,e) in zip(pts,pts[1:]):
            f.face([a,b,e,c],'Sail red')
    for q,wide in ((-1.4,.15),(-1.2,.05),(1.4,.15),(1.2,.05)):
        ribbon([(-2.24+4.48*k/24.,q) for k in range(25)],(wide,wide))
    for s in (-1,1):                                                                      # the horns curl outwards from the brow
        horn = []
        for k in range(46):
            t = k/45.
            a, r = radians(140.-590.*t), .76-.6*t**.8
            horn.append((s*(.74+r*cos(a)),.12+r*sin(a)))
        ribbon(horn,(.23,.07))
    face_ = [(.66,.05),(.52,.2),(.24,.24),(-.06,.2),(-.34,.15),(-.56,.12),(-.66,.05)]                   # the brow and muzzle between them
    for (q,a),(r,b) in zip(face_,face_[1:]):
        for k in range(4):
            t, u = k/2.-1., (k+1)/2.-1.
            f.face([on_sail(a*t,q,.024),on_sail(a*u,q,.024),on_sail(b*u,r,.024),on_sail(b*t,r,.024)][::-1],'Sail red')
    for u in (-.75,-.5,-.25,0.,.25,.5,.75):                                                                                            # brails
        f.line([sail(u,v,.028) for v in (0.,.25,.5,.75,1.)],.008,'Rope',n=3)
    f.line([sail(-1.+k/8.,0.,.0) for k in range(17)],.018,'Rope',n=4)
    for s in (-1,1):
        f.line([sail(s,v) for v in (0.,.25,.5,.75,1.)],.016,'Rope',n=4)
        for x in (-.75,-.2,.55,1.05):                                                                                                  # shrouds
            y, z = rail_at(x)
            f.tube((x,s*(y-.02),z),(mast,s*.03,top-.32),.011,'Rope',n=3)
        a = sail(s,0.)
        f.tube(a,(-1.6 if s < 0 else -.5,s*.86,.8),.01,'Rope',n=3)                                                                     # sheets and braces
        f.tube((mast+s*ey[0]*half,s*ey[1]*half,yard),(-4.5,s*.62,1.),.009,'Rope',n=3)
        f.tube((mast+s*ey[0]*half*.6,s*ey[1]*half*.6,yard),(mast,0.,top-.1),.009,'Rope',n=3)
    f.tube((mast,0.,top-.12),(5.86,0.,1.6),.013,'Rope',n=3)
    f.tube((mast,0.,top-.12),(-6.3,0.,2.7),.013,'Rope',n=3)
    # A red pennant streams towards the bow.
    pole = f.p(mast,0.,top+.12)
    def silk(i, j):
        u, v = i/16., (j/3.-.5)*(1.-.75*i/16.)
        p = f.p(mast+nx[0]*1.1*u+.05*sin(9.*u)*u,nx[1]*1.1*u+.06*cos(8.*u)*u,top+.2+.2*v-.12*u*u)
        return p
    flag_ = grid_mesh('Αργώ • φλάμπουρο',16,3,silk,'Crimson')
    flag_['breeze'] = 1.


# --- Boats -----------------------------------------------------------------------------------

def hull(f, l, beam, high, bands, deck, stern=.72, keel=.3, sheer=.45, n=14):
    """A boat along x with a raised bow. bands are (share of the height, material), stern is the breadth of the transom, or 0 for a pointed stern."""
    def station(i):
        q = i/n
        u = -.5+q
        fore = max(0.,(q-.52)/.48)
        aft = max(0.,(.34-q)/.34)
        b = .5*beam*(1.-fore**2.1)*(1.-(1.-stern)*aft**(1.6 if stern else 2.2))
        top = high*(1.+sheer*fore**1.8+(.12 if stern else .34)*aft**2)
        return u, max(.004,b), top, .035*l*fore**2
    def inside(b):
        """The inner edge of the gunwale. It stays on its own side where the boat runs to a point."""
        return (1. if b > 0 else -1.)*max(.45*abs(b),abs(b)-.03*beam)
    rows = {-1:[], 1:[]}
    for i in range(n+1):
        u, b, top, rake = station(i)
        for s in (-1,1):
            rows[s].append([(u*l+rake*(t-.2),s*b*(1.-(1.-t)**2.6*(.9-.35*keel)),-.12*l*.3*(1.-t)+top*t) for t,_ in bands])
    for s in (-1,1):
        for i in range(n):
            for j in range(len(bands)-1):
                quad = [rows[s][i][j],rows[s][i+1][j],rows[s][i+1][j+1],rows[s][i][j+1]]
                f.face(quad if s < 0 else quad[::-1],bands[j][1])
            (a,b,c), (p,q,e) = rows[s][i][-1], rows[s][i+1][-1]
            if min(abs(b),abs(q)) < .09*beam:                                             # a small deck closes the point of the bow
                if s < 0:
                    f.face([(a,b,c),(p,q,e),(p,-q,e),(a,-b,c)],bands[-2][1])
                continue
            m, k = inside(b), inside(q)
            f.face([(a,b,c),(p,q,e),(p,k,e),(a,m,c)][::-s],bands[-2][1])
            f.face([(a,m,c),(p,k,e),(p,k,.72*e),(a,m,.72*c)][::-s],deck)
    if stern:
        f.face([*rows[-1][0],*rows[1][0][::-1]][::-1],bands[1][1])
    for i in range(n):
        (_,b0,c0), (_,b1,c1) = rows[1][i][-1], rows[1][i+1][-1]
        a0, a1 = rows[1][i][-1][0], rows[1][i+1][-1][0]
        if min(b0,b1) < .09*beam:
            continue
        f.face([(a0,-inside(b0),.72*c0),(a1,-inside(b1),.72*c1),(a1,inside(b1),.72*c1),(a0,inside(b0),.72*c0)],deck)


def mast_lights(f, l, high):
    for s,tone in ((-1,'Green light'),(1,'Red light')):
        f.lump(.34*l,s*.09*l,.2*l,.026,.026,.026,tone,n=5,bands=2)
    f.lump(0.,0.,high,.03,.03,.035,'Bulb',n=5,bands=2)


def sail_of(f, l, tack, head, clew, belly, mat, stripe=None):
    """A triangular sail between three points in lengths of the boat."""
    rows = []
    for j in range(7):
        t = j/6.
        row = []
        for i in range(5):
            u = i/4.*(1.-t)
            p = [tack[k]*(1.-t-u)+head[k]*t+clew[k]*u for k in range(3)]
            row.append((p[0]*l,(p[1]+belly*sin(pi*i/4.)*(1.-t)**.6)*l,p[2]*l))
        rows.append(row)
    for j in range(6):
        for i in range(4):
            f.face([rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]],stripe if stripe and j == 1 else mat)


def yacht(f, l, band, wind, rng):
    """A sloop under sail."""
    hull(f,l,.29*l,.115*l,((0.,'Navy'),(.3,'White'),(.72,band),(.84,'White'),(1.,None)),'Planks',.7)
    f.box(-.03*l,0.,.13*l,.36*l,.17*l,.06*l,'White')
    f.box(-.02*l,0.,.135*l,.26*l,.176*l,.026*l,'Glass')
    f.tube((.07*l,0.,.1*l),(.07*l,0.,1.28*l),.011*l,'Steel',.008*l,n=5)
    f.tube((.07*l,0.,.24*l),(-.4*l,.06*l*wind,.25*l),.011*l,'Steel',n=4)
    sail_of(f,l,(.055,0.,.26),(.065,0.,1.24),(-.4,.06*wind,.27),.07*wind,'Canvas',band)
    sail_of(f,l,(.5,0.,.17),(.085,0.,1.13),(.0,.12*wind,.2),.08*wind,'Canvas')
    f.line([(.5*l,0.,.16*l),(.07*l,0.,1.27*l),(-.49*l,0.,.13*l)],.003*l,'Steel',n=3)
    mast_lights(f,l,1.3*l)
    for u,s in ((-.3,.05),(-.37,-.05)):
        person(f.child(u*l,s*l,.085*l,60.),rng,.17*l)


def caique(f, l, paint, band, rng, crew=2, nets=True):
    """A painted wooden fishing boat, pointed at both ends, with a small wheelhouse aft, a short mast and heaps of net."""
    hull(f,l,.35*l,.15*l,((0.,'Red ochre'),(.26,paint),(.62,paint),(.76,band),(.9,paint),(1.,None)),'Varnish',0.,sheer=.75)
    f.tube((.49*l,0.,.02*l),(.53*l,0.,.31*l),.016*l,'Varnish',.012*l,n=5)
    f.tube((-.49*l,0.,.02*l),(-.5*l,0.,.24*l),.014*l,'Varnish',n=5)
    for s in (-1,1):
        f.line([(-.42*l,s*.08*l,.22*l),(-.24*l,s*.15*l,.21*l),(.0,s*.16*l,.21*l)],.005*l,'Timber',n=3)
    f.box(-.2*l,0.,.2*l,.19*l,.17*l,.2*l,'White')
    f.box(-.195*l,0.,.255*l,.196*l,.176*l,.07*l,panes[2])
    for u in (-.1,.0,.1):
        f.box((-.2+u*.9)*l,0.,.255*l,.012*l,.18*l,.075*l,'White')
    f.box(-.2*l,0.,.31*l,.26*l,.22*l,.02*l,band if band != 'White' else 'Blue')
    f.tube((.1*l,0.,.1*l),(.1*l,0.,.74*l),.013*l,'Varnish',.009*l,n=5)
    f.tube((.1*l,0.,.3*l),(-.12*l,.05*l,.52*l),.009*l,'Varnish',n=4)
    f.line([(.52*l,0.,.3*l),(.1*l,0.,.72*l),(-.49*l,0.,.24*l)],.0035*l,'Rope',n=3)
    f.lump(.1*l,0.,.76*l,.014*l,.014*l,.02*l,'Bulb',n=5,bands=2)
    if nets:
        for x,y,r,m in ((.28,.04,.09,'Net'),(.2,-.05,.08,'Net'),(.33,-.03,.06,'Orange'),(-.36,.02,.08,'Net'),(-.38,-.05,.05,'Turquoise')):
            f.lump(x*l,y*l,.145*l,r*l,r*.8*l,.055*l,m,rng,n=8,bands=3)
        for x,y in ((.36,.05),(.24,.09),(.13,.11),(-.33,.07)):
            f.lump(x*l,y*l,.19*l,.02*l,.02*l,.02*l,rng.choice(('Orange','Red','White')),n=6,bands=2)
    for s in (-1,1):
        for u in (-.16,.08):
            f.tube((u*l,s*.18*l,.1*l),(u*l,s*.2*l,.1*l),.03*l,'Black',n=8)
    for x,y in ((.02,-.06),(.17,.04),(-.04,.08))[:crew]:
        person(f.child(x*l,y*l,.11*l,rng.uniform(0.,360.)),rng,.165*l)


def dinghy(f, l, band, rng):
    """A child of the sailing club alone in a small boat."""
    hull(f,l,.4*l,.17*l,((0.,'White'),(.5,'White'),(.75,band),(1.,None)),'Limewash',.8,n=8)
    f.tube((.22*l,0.,.1*l),(.22*l,0.,1.3*l),.016*l,'Steel',.012*l,n=4)
    sail_of(f,l,(.2,0.,.3),(.2,0.,1.28),(-.42,.12,.34),.1,'Canvas',band)
    person(f.child(-.2*l,-.08*l,.08*l,80.),rng,.4*l)


def launch(f, l, band, rng):
    """A white motor boat."""
    hull(f,l,.32*l,.15*l,((0.,'Navy'),(.3,'White'),(.7,band),(.82,'White'),(1.,None)),'Planks',.85)
    f.box(-.02*l,0.,.2*l,.34*l,.2*l,.09*l,'Glass')
    f.box(-.05*l,0.,.255*l,.42*l,.24*l,.022*l,'White')
    f.tube((-.2*l,0.,.26*l),(-.24*l,0.,.42*l),.01*l,'White',n=4)
    f.lump(-.24*l,0.,.43*l,.014*l,.014*l,.018*l,'Bulb',n=5,bands=2)
    person(f.child(-.32*l,.04*l,.11*l,60.),rng,.17*l)


def lamp_boat(f, l, rng):
    """One of the small boats with a strong lamp that a fishing caique tows out for the night."""
    hull(f,l,.38*l,.2*l,((0.,'Red ochre'),(.3,'White'),(.72,'Greek blue'),(1.,None)),'Varnish',.55,sheer=.6,n=9)
    for u in (-.18,.14):
        f.box(u*l,0.,.17*l,.09*l,.3*l,.02*l,'Planks')
    f.tube((-.4*l,0.,.1*l),(-.4*l,0.,.52*l),.014*l,'Iron',n=5)
    f.tube((-.4*l,0.,.52*l),(-.47*l,0.,.58*l),.012*l,'Iron',n=4)
    g = f.child(-.47*l,0.,.5*l)
    lathe(g,[(.05*l,.1*l),(.085*l,.04*l),(.1*l,.015*l)],'White',10)
    g.lump(0.,0.,.035*l,.055*l,.055*l,.05*l,'Lamp glow',n=8)
    lit_lamp(g,(0.,0.,-.02*l),22.,.08,'ffe0a8')


def fleet(rng):
    """The boats under way. The bay draws their wakes from the same list."""
    colours = [('White','Orange'),('Sky blue','White'),('White','Blue')]
    k, tow = 0, []
    for kind,x,d,turn,l,_,_ in traffic:
        f = Frame('Βάρκες',x,d,sea+.01,turn)
        if kind == 'caique':
            caique(f,l,*colours[k%3],rng)
            tow += [f.child(-.49*l,0.,.2*l)] if k == 0 else []
            k += 1
        elif kind == 'yacht':
            yacht(f,l,rng.choice(('Blue','Red','Navy')),1. if cos(radians(turn)) < 0. else -1.,rng)
        elif kind == 'dinghy':
            dinghy(f,l,rng.choice(('Orange','Turquoise','Yellow','Red')),rng)
        elif kind == 'lamp boat':
            lamp_boat(f,l,rng)
            tow += [f.child(.52*l,0.,.2*l),f.child(-.46*l,0.,.16*l)]
        else:
            launch(f,l,'Blue',rng)
    for i,(s,l) in enumerate(((2.9,1.25),(4.6,1.1),(6.2,1.35),(8.2,1.15),(9.9,1.3),(11.4,1.05),(-2.1,1.2),(-3.7,1.1))):              # small boats at the quay
        f = Frame('Βάρκες • προκυμαία',*quay(s,-.42-.05*(i%2)),sea+.01,strand+(180. if i%3 == 1 else 0.)+rng.uniform(-3.,3.))
        if i%3 == 2:
            hull(f,l,.38*l,.19*l,((0.,'Red ochre'),(.3,'White'),(.72,('Greek blue','Orange')[i%2]),(1.,None)),'Varnish',.55,sheer=.6,n=9)
            f.box(-.1*l,0.,.18*l,.09*l,.3*l,.02*l,'Planks')
        else:
            caique(f,l,*(('Sky blue','White'),('White','Greek blue'),('White','Orange'),('Orange','White'))[i%4],rng,1)
    rope = Frame('Βάρκες • σχοινί')
    for a,b in zip(tow[::2],tow[1::2]):
        (x,d,z), (p,q,r) = spot(a), spot(b)
        rope.line([(x+(p-x)*t,d+(q-d)*t,z+(r-z)*t-.5*t*(1.-t)) for t in (0.,.25,.5,.75,1.)],.012,'Rope',n=3)
    floats = smooth([(-7.4,-51.4),(-10.2,-51.9),(-13.4,-53.6),(-15.2,-56.6),(-14.8,-60.),(-12.,-62.6)],.52)   # the floats of a net laid out in a bow
    for i,(x,d) in enumerate(floats):
        r = .15 if i%6 == 0 else .085
        rope.lump(x,d,sea+.04,r,r,r*.9,'Orange' if i%6 == 0 else 'Yellow',n=10,bands=5)
    for x,d,z,l,turn,bank in ((-7.,-50.6,2.2,.62,150.,.02),(-5.5,-49.2,3.1,.6,100.,-.03),(-2.6,-50.,2.5,.6,205.,.03),(-8.4,-53.4,1.5,.62,20.,.02),(-1.2,-54.6,1.6,.62,170.,-.02),(-6.2,-55.,1.2,.62,60.,.03),
                              (6.6,-20.,3.6,.46,30.,.03),(7.9,-18.4,4.4,.46,60.,-.02),(5.4,-24.,1.6,.48,140.,.02),(11.2,-22.,3.1,.46,190.,.03),(-9.4,-20.,2.3,.46,10.,.02),(-15.6,-24.,3.,.48,40.,.03)):
        gull(Frame('Γλάροι',x,d,sea+z,turn),l,bank)


def ferry(f, l):
    """The white ferry to the Sporades, moored along the quay."""
    hull(f,l,.19*l,.07*l,((0.,'Red ochre'),(.22,'White'),(.5,'Blue'),(.66,'White'),(1.,None)),'Green',.9,sheer=.35,n=16)
    for z,a,b,w,mat in ((.052,-.47,.3,.176,'White'),(.092,-.46,.24,.168,'White'),(.132,-.36,.19,.15,'White')):
        f.box((a+b)*.5*l,0.,(z+.018)*l,(b-a)*l,w*l,.038*l,mat)
        n = round((b-a)*l/.14)
        for i in range(n):
            for s in (-1,1):
                x = (a+(i+.5)*(b-a)/n)*l
                f.box(x,s*(.5*w*l+.004),(z+.02)*l,.075,.012,.016*l,panes[3 if (i*7+round(z*100))%3 else 2])
        f.box((a+b)*.5*l-.01*l,0.,(z+.038)*l,(b-a+.03)*l,(w+.012)*l,.006*l,'White')
        for s in (-1,1):
            f.box((a+b)*.5*l-.01*l,s*(.5*w+.004)*l,(z+.049)*l,(b-a+.02)*l,.01,.01,'Rail')
    f.box(.15*l,0.,.186*l,.09*l,.15*l,.034*l,'White')
    f.box(.196*l,0.,.19*l,.012,.14*l,.016*l,'Glass')
    lathe(f.child(-.2*l,0.,.17*l),[(0.,.034*l),(.05*l,.03*l),(.072*l,.031*l)],'Blue',12)
    f.tube((-.2*l,0.,.236*l),(-.2*l,0.,.247*l),.032*l,'White',n=12)
    f.tube((.13*l,0.,.2*l),(.13*l,0.,.3*l),.005*l,'White',n=5)
    for s in (-1,1):
        for x in (-.3,-.08,.06):
            f.lump(x*l,s*.074*l,.165*l,.024*l,.009*l,.011*l,'Orange',n=7,bands=3)
    for x,z in ((.13,.305),(-.44,.15),(.3,.1)):
        f.lump(x*l,0.,z*l,.035,.035,.035,'Bulb',n=5,bands=2)
    for x in (-.3,.1):
        lit_lamp(f,(x*l,.16*l,.2*l),5.,.1)
    flag(f.child(-.47*l,0.,.1*l),.17*l,.42)


def gull(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'White',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4),(2,3,1,0),(4,3,2)],'White')


# --- Houses ----------------------------------------------------------------------------------

def opening(f, x, z, w, h, rng, frame='Trim', shutters=None, y=0., bars=1, lit=False):
    """A window on a wall that looks towards -d: frame, glass, a bar off the middle and folded shutters."""
    f.box(x,y-.008,z+h*.5,w+.05,.03,h+.05,frame)
    f.box(x,y-.018,z+h*.5,w,.022,h,pane(rng,lit))
    if bars:
        f.box(x+.04*w,y-.03,z+h*.5,.014,.012,h,frame)
    if shutters:
        for s in (-1,1):
            f.box(x+s*(w*.5+.2*w),y-.024,z+h*.5,.34*w,.03,h+.02,shutters)


def awning(f, x, z, w, deep, cloth_, y=0., plain=False):
    """Striped canvas let down over a balcony or a shop."""
    n = 1 if plain else max(3,round(w/.09))
    for i in range(n):
        a, b = x-w*.5+w*i/n, x-w*.5+w*(i+1)/n
        m = cloth_ if plain or i%2 == 0 else 'Canvas'
        f.face([(a,y-deep,z-.55*deep),(b,y-deep,z-.55*deep),(b,y,z),(a,y,z)],m)
        f.face([(a,y-deep,z-.55*deep-.05),(b,y-deep,z-.55*deep-.05),(b,y-deep,z-.55*deep),(a,y-deep,z-.55*deep)],m)


def heater(f):
    """A solar water heater: collector and tank."""
    f.shape([(-.15,-.1,.03),(.15,-.1,.03),(.15,.1,.17),(-.15,.1,.17)],[(0,1,2,3)],'Collector')
    f.shape([(-.15,-.1,.03),(.15,-.1,.03),(.15,.1,.17),(-.15,.1,.17)],[(3,2,1,0)],'Steel')
    f.tube((-.17,.13,.19),(.17,.13,.19),.048,'White',n=7)
    for s in (-1,1):
        f.tube((s*.12,.1,0.),(s*.12,.12,.18),.01,'Steel',n=3)


def flats(f, w, l, floors, storey, rng, wall, fine=True, shop=True, tone=None):
    """A block of flats: balconies with rails and awnings along the front, a set-back top floor, heaters and aerials on the roof."""
    h = floors*storey
    f.box(0.,l*.5,h*.5,w,l,h,wall)
    bays = max(2,round(w/.46))
    pitch_ = w/bays
    tone = tone or rng.choice(('Canvas blue','Red','Green','Orange','Yellow','Navy','Turquoise'))
    solid, deep = rng.random() < .4, .2
    if shop:
        f.box(0.,-.012,storey*.46,w-.1,.03,storey*.72,pane(rng,True))
        for i in range(1,bays):
            f.box(-w*.5+i*pitch_,-.03,storey*.46,.035,.03,storey*.74,wall)
        awning(f,0.,storey*.98,w-.12,.34,tone)
    for k in range(1 if shop else 0,floors):
        z = k*storey
        full = rng.random() < .55
        spans = [(0.,w-.06)] if full else [(-w*.27,w*.42),(w*.27,w*.42)]
        for x,wide in spans:
            f.box(x,-.5*deep,z+.012,wide,deep,.035,'White')
            if solid:
                f.box(x,-deep+.012,z+.09,wide,.02,.12,wall if wall != 'Plaster snow' else 'White')
                f.box(x,-deep+.012,z+.165,wide,.014,.014,'Rail')
            else:
                for q in ((.07,.115,.16) if fine else (.09,.16)):
                    f.box(x,-deep+.01,z+q,wide,.01,.011,'Rail')
                for q in range(max(2,round(wide/.3))+1):
                    f.box(x+wide*(q/max(2,round(wide/.3))-.5)*.985,-deep+.01,z+.09,.012,.012,.14,'Rail')
        for i in range(bays):
            x = -w*.5+(i+.5)*pitch_
            f.box(x,-.006,z+storey*.45,pitch_*.6,.024,storey*.72,'Trim')
            f.box(x,-.014,z+storey*.44,pitch_*.5,.022,storey*.66,pane(rng))
            if rng.random() < .3:
                awning(f,x,z+storey*.93,pitch_*.92,.17,tone if rng.random() < .75 else rng.choice(('Red','Green','Canvas blue','Orange')),plain=not fine)
            elif rng.random() < .12:
                f.lump(x+.08,-deep+.05,z+.2,.09,.05,.06,'Leaf %d'%rng.randint(2,4),rng,n=6,bands=2)
    for s in (-1,1):                                                                      # windows on the side walls
        g = f.child(s*w*.5,l*.5,0.,90.*s)
        for k in range(1,floors):
            for q in (-.26,.24):
                if rng.random() < .8:
                    g.box(q*l,-.006,(k+.5)*storey,.17,.02,storey*.5,pane(rng))
    # The coping projects beyond the plaster. Its foot used to share a strip
    # of the façade, enough to flicker after mobile vertex quantisation.
    for a,b,c,e in ((0.,.022,w+.032,.076),(0.,l-.022,w+.032,.076),
                    (-w*.5+.022,l*.5,.076,l-.12),(w*.5-.022,l*.5,.076,l-.12)):
        f.box(a,b,h+.045,c,e,.11,wall if rng.random() < .5 else 'White')
    f.box(0.,l*.5,h+.004,w-.13,l-.13,.008,rng.choice(('Roof felt','Concrete','Terrace tile','Limewash')))
    if w > 1.2 and rng.random() < .75:                                                    # the set-back floor on top
        a = w*rng.uniform(.4,.6)
        x = rng.choice((-1,1))*(w-a)*.32
        f.box(x,l*.6,h+storey*.42-.009,a,l*.56,storey*.84+.018,wall)
        f.box(x,l*.6,h+storey*.85,a+.12,l*.56+.12,.03,'White')
        f.box(x-.1*a,l*.32-.006,h+storey*.42,a*.5,.02,storey*.56,pane(rng))
        roof = [(-x*.9,l*.5)]
    else:
        roof = [(-w*.22,l*.5),(w*.24,l*.6)]
    for x,y in roof:
        heater(f.child(x+rng.uniform(-.08,.08),y,h+.01,rng.uniform(-14.,14.)))
    if fine:
        x = rng.uniform(-.35,.35)*w
        f.tube((x,l*.8,h),(x,l*.8,h+.5),.008,'Steel',n=3)
        for q in (.36,.42,.48):
            f.box(x,l*.8,h+q,.18,.006,.006,'Steel')


def villa(f, w, l, floors, storey, rng, wall, tile, shutters='Shutter green'):
    """A town house of around 1900: string courses, shuttered windows, a small balcony and a tiled hip."""
    h = floors*storey
    f.box(0.,l*.5,h*.5,w,l,h,wall)
    f.box(0.,l*.5,.09,w+.05,l+.05,.18,'Pale stone')
    for k in range(1,floors+1):
        f.box(0.,l*.5,k*storey-.015,w+.06,l+.06,.045 if k < floors else .08,'Trim')
    for s in (-1,1):
        f.box(s*(w*.5-.05),-.012,h*.5,.1,.03,h,'Trim')
    bays = max(3,round(w/.44))
    for k in range(floors):
        for i in range(bays):
            x = -w*.5+w*(i+.5)/bays
            if k == 0 and i == bays//2:
                arched(f,x,.02,.24,storey*.78,'Door',-.02,6,'Trim')
            else:
                opening(f,x,k*storey+storey*.24,.17,storey*.54,rng,'Trim',shutters if k else None)
        g = f.child(-w*.5,l*.5,0.,-90.)
        for q in (-.28,0.,.28):
            opening(g,q*l,k*storey+storey*.24,.16,storey*.52,rng,'Trim',shutters if k else None,bars=0)
    for x in (0.,) if bays%2 else ():
        f.box(x,-.1,storey+.02,.46,.2,.04,'Marble')
        for q in (.09,.16):
            f.box(x,-.19,storey+q,.46,.01,.012,'Iron')
        for q in (-.22,-.11,0.,.11,.22):
            f.box(x+q,-.19,storey+.1,.01,.01,.13,'Iron')
    hip(f.child(0.,l*.5,h+.03),w,l,0.,.2*min(w,l),tile,.09)


def university(f):
    """The long university building on the waterfront: a plain neoclassical front of seventeen bays with a middle and two end pavilions."""
    rng = Random(1520)
    w, l, storey, floors = 5.5, 1.9, .56, 4
    h, base = floors*storey, .16
    wall = 'Plaster ivory'
    bays, step = 17, w/17.
    f.box(0.,l*.5,h*.5,w,l,h,wall)
    f.box(0.,l*.5,base*.5,w+.08,l+.08,base,'Pale stone')
    pavilions = ((-6.5*step,4*step),(0.,5*step),(6.5*step,4*step))
    for x,wide in pavilions:
        f.box(x,-.04,h*.5,wide,.12,h,wall)
        f.box(x,-.045,base*.5,wide+.05,.16,base,'Pale stone')
    for k,(z,t,out) in enumerate(((storey,.05,.05),(2*storey,.03,.03),(3*storey,.03,.03),(h,.09,.1))):
        f.box(0.,l*.5,z,w+2*out,l+2*out,t,'Trim')
        for x,wide in pavilions:
            f.box(x,-.06-.5*out,z+.004,wide+2*out-.012,.13+out,t,'Trim')
    for i in range(bays):
        x = (i-8)*step
        front_ = -.1 if any(abs(x-c) < wide*.5 for c,wide in pavilions) else 0.
        for k in range(floors):
            if k == 0:
                arched(f,x,base+.02,.2,storey*.62,'Door' if i in (7,8,9) else pane(rng),front_-.012,7,'Trim',.025)
            else:
                opening(f,x,k*storey+.12,.155,storey*(.62 if k == 1 else .54),rng,'Trim',None,front_)
                if k == 1:
                    f.box(x,front_-.03,k*storey+.12+storey*.62+.05,.24,.05,.03,'Trim')
    for x,wide in pavilions:                                                              # flat pilasters between their windows
        for i in range(round(wide/step)+1):
            f.box(x-wide*.5+i*step+(.024 if i == 0 else -.024 if i == round(wide/step) else 0.),-.112,(h+storey)*.5+.01,.05,.03,h-storey-.08,'Trim')
    for s in (-1,1):                                                                      # end walls
        g = f.child(s*w*.5,l*.5,0.,90.*s)
        for k in range(floors):
            for q in (-.6,-.2,.2,.6):
                if k == 0:
                    arched(g,q,base+.02,.19,storey*.6,pane(rng),-.012,6,'Trim',.025)
                else:
                    opening(g,q,k*storey+.12,.15,storey*.54,rng)
    roof = f.child(0.,l*.5,h+.045)
    hip(roof,w,l,0.,.34,tiles[0],.1,None)
    f.prism([(-2.5*step-.06,h+.05),(2.5*step+.06,h+.05),(0.,h+.45)],-.13,.6,wall)          # pediment over the middle
    for s in (-1,1):
        f.beam((s*(2.5*step+.12),-.15,h+.045),(0.,-.15,h+.475),.05,.1,'Trim')
    f.tube((0.,-.146,h+.2),(0.,-.13,h+.2),.075,'Trim',n=14)
    f.tube((0.,-.152,h+.2),(0.,-.14,h+.2),.052,'Glass',n=14)
    for i in range(3):
        f.box(0.,-.15-.09*(2-i),.02+.035*i,.9+.12*(2-i),.18,.04,'Marble')
    flag(f.child(0.,.1,h+.44),.72,.62)
    for x in (-2.,0.,2.):
        lit_lamp(f,(x,-.75,.4),9.,.12,'ffcf96')


def warehouse(f):
    """A former tobacco warehouse in yellow, with rows of segmental windows and red tiles."""
    rng = Random(1521)
    w, l, storey = 2.9, 2.3, .6
    h = 3*storey
    f.box(0.,l*.5,h*.5,w,l,h,'Plaster ochre')
    f.box(0.,l*.5,.07,w+.05,l+.05,.14,'Stone')
    for z in (storey,2*storey):
        f.box(0.,l*.5,z,w+.05,l+.05,.04,'Trim')
    f.box(0.,l*.5,h-.02,w+.1,l+.1,.07,'Trim')
    for s in (-1,1):
        f.box(s*(w*.5-.07),-.01,h*.5,.14,.035,h,'Trim')
    for g,wide,n in ((f,w,8),(f.child(-w*.5,l*.5,0.,-90.),l,6),(f.child(w*.5,l*.5,0.,90.),l,6)):
        for k in range(3):
            for i in range(n):
                x = -wide*.5+wide*(i+.5)/n
                door = k == 0 and i == n//2 and g is f
                arched(g,x,k*storey+(.02 if door else .14),.2 if not door else .26,storey*(.62 if not door else .74),'Door' if door else pane(rng),-.014,5,'Trim',.03)
    hip(f.child(0.,l*.5,h+.02),w,l,0.,.52,tiles[0],.1)
    for x in (-.9,.9):
        lit_lamp(f,(x,-.7,.4),7.,.12,'ffca8c')


def church(f):
    """Saints Constantine and Helen: pale stone, three aisles under tiles, a dome on an eight-sided drum. The choir lies in the east, so the west front looks left.

    The frame looks out of the west door, its d axis runs to the choir.
    """
    wall, trim = 'Plaster cream', 'Trim'
    w, l, h = 1.5, 3.1, 1.32
    f.box(0.,l*.5,.06,w+1.05,l+.4,.12,'Pale stone')
    f.box(0.,l*.5,h*.5,w*.62,l,h,wall)                                                    # nave
    gable(f.child(0.,l*.5,h),w*.62,l,0.,.26,tiles[1],wall,.06,.04)
    for s in (-1,1):                                                                      # aisles
        f.box(s*w*.5,l*.5,.42,w*.42,l*.96,.84,wall)
        a, b = s*(w*.71+.06), s*w*.3
        f.shape([(a,.02,.82),(a,l-.02,.82),(b,l-.02,1.08),(b,.02,1.08)],[(0,1,2,3)[::s]],tiles[1])
        f.shape([(s*w*.29,.055,.84),(s*w*.71,.055,.84),(s*w*.29,.055,1.06)],[(0,1,2)[::s]],wall)
    y = l*.56                                                                             # transept
    t = f.child(0.,y,0.,90.)
    t.box(0.,0.,h*.5,w*.62,w*1.62,h,wall)
    gable(t.child(0.,0.,h+.004),w*.62,w*1.62,0.,.26,tiles[1],wall,.06,.04)
    f.box(0.,y,h+.2,.96,.96,.4,wall)
    f.box(0.,y,h+.4,1.04,1.04,.05,trim)
    g = f.child(0.,y,h+.42)                                                               # drum and dome
    lathe(g,[(0.,.5),(.5,.5)],wall,8,False,pi/8)
    lathe(g,[(.5,.55),(.56,.55)],trim,8,True,pi/8)
    for k in range(8):
        a = 45.*k
        q = g.child(.462*sin(radians(a)),-.462*cos(radians(a)),0.,a)
        arched(q,0.,.1,.17,.34,'Glass',-.012,6,trim,.025)
    lathe(g,[(.56+.46*sin(pi/2*i/7),.52*cos(pi/2*i/7) if i < 7 else .05) for i in range(8)],tiles[1],24)
    cross(g.child(0.,0.,1.),.26)
    for s in (-1,1):                                                                      # windows along the sides
        side_ = f.child(s*w*.71,l*.5,0.,90.*s)
        for q in (-1.12,-.62,.86,1.24):
            arched(side_,q,.28,.17,.4,'Glass',-.012,6,trim,.025)
        e = f.child(s*w*.81,y,0.,90.*s)
        arched(e,0.,.3,.42,.8,'Glass',-.014,8,trim,.04)
        f.tube((s*w*.815,y,1.4),(s*(w*.815+.012),y,1.4),.09,'Glass',n=12)
    arched(f,0.,.12,.34,.62,'Door',-.014,8,trim,.05)                                      # west front
    arched(f,0.,.86,.3,.36,'Glass',-.014,8,trim,.04)
    for s in (-1,1):
        arched(f.child(0.,.055),s*w*.5,.12,.2,.46,'Door',-.014,7,trim,.035)
    f.box(0.,-.17,.8,.74,.36,.04,trim)
    for s in (-1,1):
        f.tube((s*.32,-.3,.12),(s*.32,-.3,.79),.032,'Marble',n=8)
    for i in range(3):
        f.box(0.,-.32-.1*i,.1-.03*i,1.3+.1*i,.12,.03,'Marble')
    lathe(f.child(0.,l,0.),[(0.,.42),(.95,.42)],wall,16,False)                             # apse
    lathe(f.child(0.,l,.95),[(0.,.46),(.05,.45),(.3,.05)],tiles[1],16)
    for x,y,z,watt in ((-.9,-1.1,.35,8.),(-w*.95,y-1.,.35,8.),(-w*.95,y+1.2,.35,7.),(-.75,y-.75,h+.5,5.)):    # floodlights
        lit_lamp(f,(x,y,z),watt,.1,'ffd29c')


def cross(f, h, mat='Gold'):
    f.box(0.,0.,h*.5,.03,.03,h,mat)
    f.box(0.,0.,h*.66,h*.55,.028,.03,mat)


def bell_tower(f):
    """The tall separate bell tower, more open from storey to storey."""
    wall, trim, w = 'Plaster cream', 'Trim', .66
    f.box(0.,0.,.09,w+.16,w+.16,.18,'Pale stone')
    levels = ((.0,1.5),(1.5,2.35),(2.35,3.1),(3.1,3.75))
    for k,(a,b) in enumerate(levels):
        s = w-.04*k
        f.box(0.,0.,(a+b)*.5,s,s,b-a,wall)
        f.box(0.,0.,b,s+.1,s+.1,.06,trim)
        for q in range(4):
            g = f.child(0.,0.,0.,90.*q).child(0.,-s*.5)
            if k == 0:
                arched(g,0.,.5,.15,.5,'Shade',-.012,6,trim,.03)
            else:
                n = (1,2,3)[k-1]
                for i in range(n):
                    arched(g,(i-(n-1)*.5)*s*.29,a+.12,s*.21,(b-a)*.68,'Shade',-.012,6,trim,.02)
    s = w-.12
    hip(f.child(0.,0.,3.78),s,s,0.,.4,tiles[1],.08)
    cross(f.child(0.,0.,4.16),.28)
    for x,y,z,watt in ((-.75,-.8,.4,8.),(0.,0.,3.4,3.)):
        lit_lamp(f,(x,y,z),watt,.08,'ffd29c')


def station(f):
    """The railway station of 1884: two storeys between lower wings, with a timber canopy over the platform."""
    rng = Random(1522)
    for x,w,floors in ((0.,2.2,2),(-2.15,2.1,1),(2.15,2.1,1)):
        g = f.child(x)
        h, l = floors*.62, 1.5
        g.box(0.,l*.5,h*.5,w,l,h,'Plaster honey')
        g.box(0.,l*.5,.06,w+.05,l+.05,.12,'Pale stone')
        for k in range(1,floors+1):
            g.box(0.,l*.5,k*.62-.01,w+.08,l+.08,.06,'Trim')
        n = 5
        for k in range(floors):
            for i in range(n):
                q = -w*.5+w*(i+.5)/n
                arched(g,q,k*.62+(.03 if k == 0 else .14),.22,.46 if k == 0 else .38,'Door' if k == 0 and i in (1,2,3) else pane(rng,k == 0),-.014,6,'Trim',.03)
            e = g.child(-w*.5,l*.5,0.,-90.)
            for q in (-.42,0.,.42):
                arched(e,q,k*.62+.13,.2,.38,pane(rng),-.014,6,'Trim',.03)
        hip(g.child(0.,l*.5,h+.02),w,l,0.,.36,tiles[0],.1)
    f.box(0.,-.42,.66,6.2,.7,.04,'Grey timber')
    f.box(0.,-.78,.62,6.2,.03,.12,'Timber')
    for i in range(9):
        x = -3.+.75*i
        f.tube((x,-.72,0.),(x,-.72,.62),.022,'Shutter green',n=6)
        f.beam((x,-.72,.44),(x+.14,-.72,.62),.018,.018,'Shutter green')
    for x in (-2.1,0.,2.1):
        lit_lamp(f,(x,-.5,.52),5.,.1,'ffcb8c')


def train(f):
    """The narrow-gauge train of Pelion: a small black engine and five varnished wooden carriages. The engine stands on the right."""
    rng = Random(1523)
    f.box(-.95,0.,.012,9.5,.5,.03,'Roof felt')
    for s in (-1,1):
        f.box(-.95,s*.1,.036,9.5,.022,.022,'Steel')
    x = 2.7
    g = f.child(x,0.,.05)
    for u in (-.22,-.02,.18):
        for s in (-1,1):
            g.tube((u,s*.085,.075),(u,s*.115,.075),.075,'Red ochre',n=10)
    g.box(-.02,0.,.13,.78,.2,.05,'Black')
    g.tube((-.12,0.,.26),(.36,0.,.26),.105,'Black',n=12)
    g.tube((.36,0.,.26),(.375,0.,.26),.08,'Iron',n=12)
    for u in (0.,.14,.28):
        g.tube((u,0.,.26),(u+.02,0.,.26),.109,'Bronze',n=12)
    g.tube((.28,0.,.34),(.28,0.,.54),.035,'Black',.05,n=9)
    lathe(g.child(.08,0.,.35),[(0.,.045),(.05,.04),(.075,.012)],'Bronze',9)
    g.box(-.27,0.,.29,.27,.25,.28,'Black')
    g.box(-.27,-.126,.34,.13,.012,.11,panes[4])
    g.box(-.27,0.,.44,.33,.3,.025,'Red ochre')
    g.box(.42,0.,.12,.03,.22,.05,'Red ochre')
    g.lump(.385,0.,.37,.022,.03,.03,'Bulb',n=6,bands=2)
    for i in range(5):
        c = f.child(x-1.16-1.22*i,0.,.05)
        c.box(0.,0.,.1,1.08,.2,.04,'Iron')
        c.box(0.,0.,.21,1.06,.26,.18,'Varnish')
        c.box(0.,0.,.355,1.02,.24,.12,panes[3])
        for q in range(7):
            c.box(-.51+.17*q,0.,.355,.035,.262,.125,'Varnish')
        c.box(0.,0.,.425,1.12,.3,.025,'Limewash')
        c.box(0.,0.,.442,1.08,.18,.02,'Limewash')
        for u in (-.36,.36):
            for s in (-1,1):
                c.tube((u,s*.08,.05),(u,s*.105,.05),.05,'Iron',n=8)
    return x+.28


def brickworks(f):
    """The old brick and tile works with its tall chimney."""
    for x,y,w,l,h in ((0.,0.,3.4,1.1,.7),(.5,1.5,2.6,1.,.86)):
        f.box(x,y+l*.5,h*.5,w,l,h,'Brick')
        g = f.child(x,y+l*.5,h,90.)
        gable(g,l,w,0.,.3,tiles[1],'Brick')
        for i in range(8):
            arched(f,x-w*.5+w*(i+.5)/8,.16 if h > .7 else .12,.18,.34,panes[(3*i)%4],y-.012,5,'Pale stone',.02)
    c = f.child(-1.1,1.8)
    c.box(0.,0.,.3,.56,.56,.6,'Brick')
    lathe(c,[(.6,.2),(2.2,.165),(3.7,.13)],'Brick',14)
    lathe(c,[(3.7,.16),(3.8,.17),(3.92,.15)],'Pale stone',14)


# --- Along the water -------------------------------------------------------------------------

def street_lamp(f, h=1., lit=True, watt=5.):
    lathe(f,[(0.,.07*h),(.05*h,.07*h),(.08*h,.045*h),(.24*h,.02*h),(.8*h,.015*h)],'Iron',6)
    for s in (-1,1):
        f.line([(0.,0.,.72*h),(s*.14*h,0.,.78*h),(s*.14*h,0.,.84*h)],.012*h,'Iron',n=4)
        f.lump(s*.14*h,0.,.9*h,.06*h,.06*h,.07*h,'Lamp glow',n=7)
    if lit:
        lit_lamp(f,(0.,-.02,.86*h),watt*h*h,.1*h)


def bench(f, w=.5):
    f.box(0.,0.,.1,w,.17,.035,'Grey timber')
    f.box(0.,.08,.19,w,.03,.09,'Grey timber')
    for s in (-1,1):
        f.box(s*w*.38,0.,.045,.05,.15,.09,'Iron')


def palm(f, h, rng, near=True):
    """A date palm with feathered fronds."""
    lean = rng.uniform(-.05,.05)*h
    r = .04*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Bark',r*.9,n=6)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Bark',r*.85,n=6)
    crown = f.child(lean,0.,h,name='Crown clusters • φοίνικες')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palm 1',rng,n=6)
    count = 19 if near else 12
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        long = .6*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palm %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = long*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),long*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 5 if near else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.08 if near else .15)*long*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if near and j:
                    leaf(crown,p,long*(.3-.022*j),long*.05,a+s*(1.15-.07*j),-long*(.1+.02*j),mat)
    crown.finish_crown(first)


def tree(f, name, family, h, r, rng, count=7, flat=.62, trunk=True, close=False):
    """Broadleaf, olive or pine crown made of sprays round a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Bark',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.5,.68)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.08),'%s %d'%(family,rng.randint(2,4)),rng,n=6,close=close)
    crown.finish_crown(first)


def pine(f, h, rng, name='Pinus pinea', count=7, close=False):
    """An Aleppo pine: a bent trunk that forks below a wide, loose crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Bark',.012*h**.7,n=5)
    tree(f,name,'Pine',h,.45*h,rng,count,.42,close=close)


def big_pine(f, h, rng, name):
    """A stone pine close to the viewer: an open fan of limbs under a flat dome of many small tufts."""
    limbs = 7
    f.tube((0.,0.,-.1),(.04*h,0.,.3*h),.045*h**.8,'Bark',.034*h**.8,n=9)
    f.tube((.04*h,0.,.3*h),(.02*h,.02*h,.56*h),.034*h**.8,'Bark',.028*h**.8,n=9)
    for i in range(limbs):
        a = 2*pi*i/limbs+rng.uniform(-.2,.2)
        r = .3*h*rng.uniform(.75,1.1)
        f.tube((.02*h,.02*h,.53*h),(.02*h+.5*r*cos(a),.02*h+.5*r*sin(a),.68*h),.02*h**.8,'Bark',.014*h**.8,n=6)
        f.tube((.02*h+.5*r*cos(a),.02*h+.5*r*sin(a),.68*h),(.02*h+r*cos(a),.02*h+r*sin(a),.8*h),.014*h**.8,'Bark',.007*h**.8,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    n = 34
    for i in range(n):
        a, q = 2.39996*i, sqrt((i+.4)/n)
        s = h*rng.uniform(.095,.13)
        crown.spray(.43*h*q*cos(a),.43*h*q*sin(a),h*(.93-.17*q**2.2)+rng.uniform(-.02,.02)*h,s,s,.62*s,'Pine %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


def tavern(f, w, rng, tone):
    """Tables with blue chairs under a long awning."""
    awning(f,0.,.62,w,.62,tone)
    for s in (-1,1):
        f.tube((s*(w*.5-.03),-.6,0.),(s*(w*.5-.03),-.6,.3),.014,'White',n=4)
    n = max(2,round(w/.46))
    for i in range(n):
        for y in (-.36,-.86):
            x = w*((i+.5)/n-.5)+rng.uniform(-.04,.04)
            f.box(x,y,.17,.17,.17,.02,rng.choice(('White','Greek blue','White')))
            f.tube((x,y,0.),(x,y,.16),.012,'Iron',n=4)
            for a in range(4):
                if rng.random() < .85:
                    c = f.child(x,y,0.,90.*a+rng.uniform(-12.,12.)).child(0.,-.15)
                    c.box(0.,0.,.1,.09,.09,.02,'Greek blue')
                    c.box(0.,-.04,.16,.09,.014,.11,'Greek blue')
                    if rng.random() < .4:
                        c.tube((0.,.01,.11),(0.,.015,.24),.036,rng.choice(('White','Red','Yellow','Sky blue','Navy','Pink')),.042,n=5)
                        c.lump(0.,.015,.275,.026,.026,.034,'Skin',n=5,bands=2)
                        c.lump(0.,.005,.288,.03,.03,.028,'Hair',n=5,bands=2)


def promenade(rng):
    """Palms, lamps, benches and the evening stroll."""
    f = waterfront('Παραλία')
    for i,s in enumerate(np.arange(-24.2,12.2,1.42).tolist()):
        if -11.3 < s < -10.2:
            continue
        palm(f.child(s,1.05),rng.uniform(1.25,1.6),rng,-14. < s < 13.)
        lathe(f.child(s,1.05),[(0.,.2),(.04,.2)],'Coping',10)
        street_lamp(f.child(s+.71,.62),.95,-20. < s)
        if i%2:
            bench(f.child(s+.71,1.35,0.,180.))
    spots = []
    for _ in range(74):
        s = rng.uniform(-19.,12.)
        spots.append((*quay(s,rng.uniform(.6,2.4)),0.,rng.choice((1,1,2,2,2,3))))
    people('Βόλτα στην παραλία',spots,rng)
    for s,tone in ((-10.75,'Yellow'),(7.05,'Canvas blue')):                               # two kiosks
        g = f.child(s,2.5)
        g.box(0.,0.,.27,.42,.4,.54,'Shutter green')
        g.box(0.,-.206,.33,.34,.02,.26,panes[4])
        g.box(0.,-.24,.12,.4,.1,.2,'Limewash')
        for i in range(5):
            g.box(-.15+.075*i,-.296,.13,.06,.012,.14,rng.choice(('Red','Yellow','Sky blue','White','Orange')))
        for x,y,w,l in ((0.,-.36,.72,.36),(0.,.3,.72,.24)):
            g.face([(-.36,y-l*.5,.5 if y < 0 else .64),(.36,y-l*.5,.5 if y < 0 else .64),(.36,y+l*.5,.64 if y < 0 else .52),(-.36,y+l*.5,.64 if y < 0 else .52)],tone)
        g.box(0.,0.,.56,.5,.46,.04,'White')
        lit_lamp(g,(0.,-.42,.42),3.,.06)


def houses(rng):
    """The rows behind the promenade. The town of the kit begins behind them."""
    f = waterfront('Παραλία • σπίτια')
    s = -.75
    for i,(w,kind,floors) in enumerate(((1.45,'flats',4),(1.2,'villa',2),(1.55,'flats',5),(1.25,'villa',3),(1.5,'flats',4))):
        g = f.child(s+w*.5,3.3)
        if kind == 'flats':
            flats(g,w-.05,2.1,floors,.39,rng,white[(2*i)%len(white)])
        else:
            villa(g,w-.05,1.9,floors,.46,rng,warm[(i*3+1)%len(warm)],tiles[i%3],('Shutter green','Shutter blue','Shutter brown')[i%3])
        tavern(f.child(s+w*.5,3.28),w-.16,rng,('Canvas blue','Canvas blue','Green','Canvas blue','Red')[i])
        lit_lamp(f,(s+w*.5,2.75,.42),4.,.08,'ffc37e')
        s += w
    for a,b in ((-26.,-20.2),(-13.,7.1)):
        s = a
        while s < b-1.:
            w = rng.uniform(1.3,1.85)
            if rng.random() < .24:
                villa(f.child(s+w*.5,6.6),w-.06,2.,rng.choice((2,3)),.45,rng,rng.choice(warm),rng.choice(tiles),rng.choice(('Shutter green','Shutter blue','Shutter brown')))
            else:
                flats(f.child(s+w*.5,6.55+rng.uniform(-.1,.1)),w-.06,rng.uniform(2.,2.4),rng.choice((4,4,5,5,6)),.38,rng,rng.choice(white),False,False)
            s += w+(.42 if rng.random() < .25 else 0.)
    for s,r,w,l,floors in ((-16.2,12.6,1.7,2.2,4),(-14.4,12.4,1.8,2.3,5),(-12.4,12.5,1.6,2.2,4),(-25.2,11.4,1.8,2.2,4),(-23.2,11.6,1.7,2.2,5)):
        flats(f.child(s,r,floor(quay(s,r)[1])),w,l,floors,.37,rng,rng.choice(white),False,False)


def groves(rng):
    """Plane trees, pines and orange trees on the squares behind the quay."""
    f = waterfront('Πλατείες')
    spots = [(-12.35,3.7),(-11.7,4.7),(-12.6,5.5),(-10.75,4.1),(-11.2,6.1),(-12.2,7.6),(-22.4,3.6),(-21.2,4.3),(-23.7,4.2),(-20.6,5.6),(-22.6,5.4),(-24.6,5.2),
             (-15.2,8.),(-14.2,8.9),(-16.2,9.1),(-15.,9.9),(-13.7,7.7),(-16.9,10.9),(-14.1,10.9),(-21.8,8.7),(-22.6,9.9),(-21.6,11.6),(9.7,8.2),(10.3,9.6),(9.4,10.3),(11.,8.1),(10.9,11.),(9.9,12.1),(11.9,9.6),(11.9,12.)]
    for i,(s,r) in enumerate(spots):
        h = rng.uniform(1.05,1.6)
        family, flat = (('Leaf',.72),('Leaf',.66),('Pine',.45))[i%3]
        tree(f.child(s+rng.uniform(-.15,.15),r+rng.uniform(-.15,.15)),'Courtyard trees • πλατείες',family,h,.46*h,rng,5,flat)
    for i in range(14):                                                                   # small orange trees in front of the houses
        s = -7.4+.98*i if i < 1 else (-6.7+.62*(i-1) if i < 10 else 6.9+.7*(i-10))
        if -1.2 < s < 6.6:
            continue
        g = f.child(s,2.62)
        lathe(g,[(0.,.13),(.05,.13)],'Coping',8)
        tree(g,'Orchards • νεραντζιές','Leaf',.62,.24,rng,3,.9)
    for x,y,w,l in ((-10.5,3.35,1.3,.45),(-22.6,3.05,2.6,.5)):                               # flower beds
        f.box(x,y,.05,w,l,.1,'Coping')
        for i in range(round(w/.2)):
            f.child(x-w*.5+.12+.2*i,y,.1,name='Terrace flowers • παρτέρια').spray(0.,0.,.05,.12,.14,.09,'Blossom %d'%rng.randrange(4),rng,n=5)


def floor(d):
    """Height of the ground behind the quay. It follows the kit town away from the viewer."""
    return base(d) if d > 12. else 0.


base = lens.recede(12.,-.03,88.,skyline)


def anavros(rng):
    """The gardens and the beach to the right of the church."""
    f = Frame('Άναυρος')
    g = f.child(12.2,8.4,0.,20.)                                                          # a small museum among the trees
    g.box(0.,.6,.36,2.1,1.1,.72,'Plaster honey')
    g.box(0.,.6,.05,2.3,1.3,.1,'Pale stone')
    g.box(0.,.6,.72,2.2,1.2,.07,'Trim')
    hip(g.child(0.,.6,.76),2.1,1.1,0.,.26,tiles[0],.06)
    for x in (-.84,-.56,.56,.84):
        opening(g,x,.2,.16,.36,rng)
    g.prism([(-.4,.78),(.4,.78),(0.,.98)],-.28,.5,'Trim')
    g.box(0.,-.175,.05,.92,.25,.1,'Marble')
    for x in (-.33,-.11,.11,.33):
        g.tube((x,-.22,.1),(x,-.22,.74),.034,'Marble',.029,n=9)
    lit_lamp(g,(0.,-.6,.3),7.,.1,'ffd29c')
    for i,(x,d) in enumerate(((10.3,9.6),(11.,10.8),(10.6,7.3),(13.6,7.3),(14.6,8.5),(14.,10.1),(12.6,10.9),(15.4,10.),(13.2,12.),(15.4,7.),(16.4,11.6),(14.9,12.6),(11.9,13.),(17.6,13.))):
        h = rng.uniform(1.1,1.6)
        if i%3 == 1:
            palm(f.child(x,d,floor(d)),h+.1,rng,False)
        else:
            tree(f.child(x,d,floor(d)-.04),'Courtyard trees • Άναυρος',('Pine','Leaf')[i%2],h,.46*h,rng,5,(.45,.7)[i%2])
    for i in range(11):                                                                   # parasols on the sand
        x, d = beach[4+i][0]+rng.uniform(.3,.9)-.1*i, beach[4+i][1]+rng.uniform(.5,.95)
        parasol(f.child(x,d,-.16),.22,rng.choice(('Canvas blue','Orange','Yellow','Red')))
        for k in range(rng.choice((1,2))):
            bather(f.child(x+rng.uniform(-.5,.5),d-rng.uniform(.1,.7),-.17,rng.uniform(0.,360.)),rng,rng.choice(('lie','lie','stand')),.26)


def parasol(f, r, cloth_, h=.42):
    f.tube((0.,0.,0.),(0.,0.,h+.1),.01,'White',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.1)],cloth_ if i%2 else 'Canvas')


def goritsa_height(X, D):
    """The hill of Goritsa rises from the rocks at the right edge of the picture."""
    out = 3.5*np.exp(-((X-22.6)/5.)**2-((D-9.5)/5.4)**2)+1.2*np.exp(-((X-18.6)/2.7)**2-((D-6.5)/3.6)**2)
    return out*(1.+.12*bd._fractal(.5*X,.5*D,71,3))


def shore_material():
    """Dry grass, needles and bare earth, with sand where the field of the mesh says so."""
    tree = surface('Hill','8f8f58',.92,texture=('5f6c3d',(1.5,1.5,1.5),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    share, mix = tree.nodes.new('ShaderNodeAttribute'), tree.nodes.new('ShaderNodeMixRGB')
    share.attribute_name = 'Sand'
    tree.links.new(share.outputs['Fac'],mix.inputs[0])
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color('dcc79c')
    tree.links.new(mix.outputs[0],bs.inputs['Base Color'])


def land(xs, ds, height, sand):
    """Ground on a grid. Returns a function for the height at a point."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z, share = height(X,D), np.clip(sand(X,D),0.,1.)
    ob = grid_mesh('Wooded shore',len(xs)-1,len(ds)-1,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Hill')
    ob.data.attributes.new(name='Sand',type='FLOAT',domain='POINT').data.foreach_set('value',share.ravel().astype(np.float32))
    def at(x, d):
        i, j = int(np.argmin(np.abs(xs-x))), int(np.argmin(np.abs(ds-d)))
        return float(Z[i,j])
    return at


def goritsa(rng):
    """Pines up to the bare top with its chapel and the remains of the old wall; sand and rocks along the water."""
    def height(X, D):
        away, dry = distances(X,D,beach), enclosed(X,D,mainland)
        flat = np.clip(1.-(X-15.)/3.5,0.,1.)
        low = np.where(dry,-.45+eases(away/(.5+1.3*flat))*.438,-.45-.5*np.minimum(1.,away))
        return low+goritsa_height(X,D)*eases(away/1.4)+np.vectorize(floor)(D)
    def sand(X, D):
        return 1.3*np.exp(-(distances(X,D,beach)/1.3)**2)*np.clip(1.6-(X-15.)/2.,.35,1.)
    at = land(np.linspace(11.2,40.,110),np.linspace(-4.2,21.,112),height,sand)
    f = Frame('Γορίτσα')
    n = 0
    while n < 330:
        x, d = rng.uniform(15.6,31.), rng.uniform(-.9,13.)
        z = at(x,d)-floor(d)
        if z < .2 or z > 3.5 or abs(x*lens.scale(d)) > 24.5 or hypot(x-22.4,d-9.6) < .8:
            continue
        h = rng.uniform(.6,1.)*(1.-.015*d)
        g = f.child(x,d,at(x,d)-.05)
        if n%4 == 3:                                                                      # low mastic and olive between the pines
            g.child(name='Pinus pinea • Γορίτσα').spray(0.,0.,.12,.24,.24,.17,'Olive %d'%rng.randint(1,3),rng,n=6)
        else:
            g.tube((0.,0.,0.),(.03*h,0.,.6*h),.045*h**.7,'Bark',.03*h,n=5)
            crown = g.child(name='Pinus pinea • Γορίτσα')
            crown.spray(0.,0.,.74*h,.42*h,.42*h,.3*h,'Pine %d'%rng.randint(2,5),rng,n=6)
        n += 1
    x, d = 22.2,9.
    g = f.child(x,d,at(x,d)-.05,-35.)
    g.box(0.,.4,.24,.5,.8,.48,'Limewash')
    gable(g.child(0.,.4,.48),.5,.8,0.,.18,tiles[1],'Limewash')
    arched(g,0.,.02,.14,.3,'Door',-.012,6,'Trim')
    lit_lamp(g,(-.1,-.4,.3),2.,.06)
    for i in range(46):                                                                   # rocks along the water
        k = 13+rng.randrange(len(beach)-24)
        x, d = beach[k][0]+rng.uniform(-.25,.25), beach[k][1]+rng.uniform(-.35,.35)
        r = rng.uniform(.14,.4)
        f.lump(x,d,sea+.05,r,r*.8,r*.6,rng.choice(('Rock','Rock','Wet rock')),rng,n=7,bands=3)


# --- The point on this side of the bay -------------------------------------------------------

def bather(f, rng, pose, h=.72):
    """Someone at the water: 'stand', 'sit', 'lie' or 'swim'."""
    tone, suit = rng.choice(('Skin','Skin','Dark skin')), rng.choice(('Red','Navy','Turquoise','Yellow','Blue','Pink','Black'))
    if pose == 'swim':
        f.lump(0.,0.,.03*h,.07*h,.07*h,.085*h,tone,n=7)
        f.lump(-.01*h,.01*h,.07*h,.078*h,.078*h,.065*h,'Hair',n=7,bands=2)
        f.lump(-.2*h,0.,-.02*h,.17*h,.12*h,.05*h,suit if rng.random() < .5 else tone,n=7,bands=2)
        f.tube((-.1*h,.1*h,.0),(.16*h,.24*h,.06*h),.03*h,tone,.022*h,n=5)
        f.tube((-.1*h,-.1*h,.0),(.22*h,-.16*h,.01*h),.03*h,tone,.022*h,n=5)
        return
    if pose == 'lie':
        f.box(0.,0.,.012,1.15*h,.4*h,.02,rng.choice(('Red','Blue','Yellow','Turquoise','Pink','White')))
        f.tube((-.2*h,0.,.08*h),(.22*h,0.,.085*h),.085*h,tone,.1*h,n=6)
        f.box(-.18*h,0.,.09*h,.16*h,.2*h,.13*h,suit)
        f.lump(.38*h,0.,.09*h,.075*h,.065*h,.07*h,'Hair',n=6)
        for s in (-1,1):
            f.tube((-.22*h,s*.05*h,.07*h),(-.62*h,s*.07*h,.05*h),.045*h,tone,.03*h,n=5)
        return
    if pose == 'sit':
        for s in (-1,1):
            f.tube((0.,s*.06*h,.05*h),(.24*h,s*.06*h,.06*h),.05*h,tone,.042*h,n=5)
            f.tube((.24*h,s*.06*h,.06*h),(.27*h,s*.06*h,-.24*h),.038*h,tone,.028*h,n=5)
            f.tube((.0,s*.11*h,.36*h),(-.1*h,s*.17*h,.02*h),.028*h,tone,n=4)
        z = 0.
    else:
        for s in (-1,1):
            f.tube((.02*h*s,s*.06*h,0.),(0.,s*.05*h,.46*h),.035*h,tone,.052*h,n=5)
            f.tube((0.,s*.11*h,.78*h),(.05*h*s,s*.17*h,.45*h),.028*h,tone,n=4)
        z = .44*h
    f.tube((0.,0.,z),(0.,0.,z+.14*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,z+.13*h),(0.,0.,z+.4*h),.085*h,tone if rng.random() < .5 else suit,.11*h,n=6)
    f.lump(0.,0.,z+.49*h,.065*h,.062*h,.08*h,tone,n=7)
    f.lump(-.015*h,0.,z+.52*h,.073*h,.07*h,.06*h,rng.choice(('Hair','Hair','Straw')),n=7,bands=2)


def pefkakia(rng):
    """The point of Pefkakia in the lower right corner: rocks, pines, and a timber pier with bathers."""
    def height(X, D):
        away, dry = distances(X,D,cape), enclosed(X,D,point)
        rough = .22*bd._fractal(.7*X,.7*D,81,4)
        return np.where(dry,-.6+eases(away/1.1)*.72+.34*np.minimum(4.5,away)*(1.+.3*rough)+rough*eases(away/1.),-.6-.5*np.minimum(1.6,away))
    at = land(np.linspace(11.6,34.,90),np.linspace(-74.,-27.,120),height,lambda X,D: 1.15*np.exp(-(distances(X,D,cape)/1.)**2))
    f = Frame('Πευκάκια')
    for x,d,h in ((16.4,-42.9,3.7),(18.1,-46.6,4.4),(16.1,-47.9,2.8),(17.3,-54.8,3.9),(19.4,-39.6,3.9),(20.4,-51.,4.6)):
        big_pine(f.child(x,d,at(x,d)-.1,rng.uniform(0.,360.)),h,rng,'Pinus pinea • Πευκάκια')
    for x,d in ((15.7,-52.4),(16.9,-52.2),(15.5,-44.9),(14.9,-42.4)):                       # oleanders
        r = rng.uniform(.4,.55)
        g = f.child(x,d,at(x,d)-.05,name='Terrace flowers • πικροδάφνες')
        g.spray(0.,0.,r*.7,r,r,r*.8,'Leaf 3',rng,n=6)
        for k in range(3):
            g.spray(.5*r*cos(2.1*k),.5*r*sin(2.1*k),r*1.1,.45*r,.45*r,.35*r,'Blossom %d'%rng.randint(1,3),rng,n=5)
    for i in range(64):
        k = rng.randrange(4,len(cape)-3)
        x, d = cape[k][0]+rng.uniform(-.4,.7), cape[k][1]+rng.uniform(-.4,.4)
        r = rng.uniform(.2,.62)
        f.lump(x,d,sea+.08,r,r*.82,r*.62,rng.choice(('Rock','Rock','Wet rock')),rng,n=8,bands=4)
    for i in range(26):
        x, d = rng.uniform(14.6,24.), rng.uniform(-62.,-35.)
        z = at(x,d)
        if z > .1:
            r = rng.uniform(.25,.5)
            f.child(x,d,z-.05,name='Terrace flowers • σχίνα').spray(0.,0.,r*.5,r,r,r*.7,'%s %d'%(rng.choice(('Olive','Leaf')),3),rng,n=6)
    a, b = (16.2,-50.9), (2.1,-48.6)                                                        # the pier
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = Frame('Προβλήτα',a[0],a[1],.26,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    for i in range(round(n/.17)):
        g.box((i+.5)*n/round(n/.17),0.,rng.uniform(-.006,.006),.155,1.3,.05,rng.choice(('Planks','Planks','Grey timber')))
    for s in (-1,1):
        g.box(n*.5,s*.5,-.07,n,.1,.1,'Grey timber')
    for i in range(7):
        for s in (-1,1):
            g.tube((n*(i+.6)/6.6,s*.56,-1.25),(n*(i+.6)/6.6,s*.56,.12 if i < 6 else .34),.075,'Grey timber',n=8)
    g.tube((n-.25,-.62,.42),(n-.25,-.62,-.9),.022,'Steel',n=5)
    g.tube((n-.6,-.62,.42),(n-.6,-.62,-.9),.022,'Steel',n=5)
    for z in (-.55,-.35,-.15):
        g.box(n-.42,-.62,z,.35,.03,.03,'Steel')
    for x,y,pose,turn in ((n-1.6,.18,'lie',4.),(n-3.1,-.2,'lie',176.),(n-.1,.1,'sit',0.),(n-2.2,-.5,'sit',-90.),(n-4.6,.1,'stand',150.),(n-5.2,-.15,'stand',-20.),(n-.9,-.3,'stand',-70.)):
        bather(g.child(x,y,.03,turn),rng,pose)
    parasol(g.child(n-2.35,.28,.03),.72,'Canvas blue',1.05)
    g.box(n-3.9,.42,.12,.26,.2,.2,'Red')
    for x in (n-.4,n*.45):
        g.tube((x,.56,.0),(x,.56,1.5),.03,'Grey timber',n=6)
        g.lump(x,.56,1.55,.075,.075,.09,'Lamp glow',n=8)
        lit_lamp(g,(x,.5,1.42),14.,.09)
    for x,d,turn in ((4.2,-52.4,200.),(6.5,-53.4,20.),(.7,-47.4,150.),(4.9,-45.,70.),(8.3,-52.2,250.),(2.,-44.6,190.)):
        bather(Frame('Κολυμβητές',x,d,sea+.02,turn),rng,'swim')
    ring_ = Frame('Κολυμβητές',5.3,-52.9,sea+.05)
    for i in range(12):
        ring_.tube((.24*cos(pi*i/6),.24*sin(pi*i/6),0.),(.24*cos(pi*(i+1)/6),.24*sin(pi*(i+1)/6),0.),.07,'Orange' if i%4 < 2 else 'White',n=6)


# --- The town and the mountain ---------------------------------------------------------------

outskirts = (-24.,-13.,-8.5,-3.4), (41.,45.,55.,100.)     # how far the town reaches at a place in the picture: left of the mountain it ends at the plain


def town():
    """The kit town from the third row of houses to the foot of Pelion."""
    t = bd.City('Βόλος',911,near=12.,far=88.,top=skyline,level=-.03,turn=radians(strand),shrink=.42,cell=(4.4,3.7),storey=.37,pitch=.32,street=.42,haze=(.01,.22),sky=.06,paint=66.,start=1.5)
    def where(x, d):
        s, r = inland(x,d)
        u = x*lens.scale(d)
        return r > inner+.4 and (s < 9.4 or r > 13.2) and goritsa_height(x,d) < .3 and d < np.interp(u,*outskirts) and not (-27. < s < -11. and r < 15.2)
    chance = Random(77)
    t.fill(lambda x,d: 'villas' if d > 60. else chance.choice(('quarter','quarter','quarter','quarter','old','park')),walls=('fdf9ef','f8f0dc','f1dfb8','faf4e6','ecd3a6','e9e5da','f3d9c4','dfe8ea'),roofs=('d8cfbf','c56f4c','e6dfd0','c47e5b','cfc6b8','b86848'),
           trees=('4f6d3a','68864a','41592f','8a9c5c'),floors=(3,4,4,5,5,6),roof=('flat','flat','flat','hip'),old=('gabled','flat','gabled'),parks=.05,squares=.02,leafy=1.1,lit=.3,lamps=0,rise=.2,
           paving='b4ac9d',lawn='71884c',where=where,cypress=.14,pines=.18,apron=.5)
    t.stats()
    return t


def plain():
    """The plain of Thessaly beyond the town on the left, golden before the harvest. The foot of Pelion bounds it on the right."""
    edge = (40.,60.,88.,104.,122.,142.,170.), (-9.4,-6.6,-3.3,-4.8,-7.4,-10.2,-12.4)
    land_ = bd.plain('Θεσσαλικός κάμπος',912,near=40.,far=170.,level=base(40.)-.03,top=plain_edge,turn=.4,shrink=.3,haze=(.03,.36),fill=False)
    outer = lens.recede(88.,base(88.)-.03,170.,plain_edge)
    land_.base = lambda d: base(d)-.03 if d < 88. else outer(d)
    rng = Random(913)
    for (a,b),(c,e) in zip(zip(*edge),list(zip(*edge))[1:]):                              # a belt of trees along the foot of the mountain
        for i in range(16 if a >= 88. else 0):
            t = rng.random()
            d, u = a+(c-a)*t, b+(e-b)*t+rng.gauss(-.2,.22)
            land_.tree(u/lens.scale(d),d,rng.uniform(.34,.62)*land_.size(d)*1.3)
    draw = Random(914)
    return land_.fill(lambda x,d: draw.choices(('field','copse','villas'),(.92,.05,.03))[0],where=lambda x,d: x*lens.scale(d) < np.interp(d,*edge),paving='c2a964',lamps=0,glow=.12,leafy=.6,
                      roofs=('b5603f','a3583c','c07a52'),walls=('f6eeda','efe0c0','e6cfa6'),crops=('f0bf4c','e0a93c','f7d067','d3b24a','a9ad4e','eab344'),trees=('55703a','6f8b45','465f30'))


def olives():
    """Groves and scattered houses between the last streets and the foot of Pelion. The later tabs look into them over the roofs."""
    draw = Random(915)
    grove = bd.plain('Ελαιώνας',916,near=86.,far=142.,level=base(86.)-.04,top=skyline-.0002,turn=-.3,shrink=.7,cell=(9.,6.5),haze=(.1,.22),paint=60.,fill=False)
    grove.fill(lambda x,d: draw.choices(('copse','field','villas'),(.5,.36,.14))[0],where=lambda x,d: -4.6+.05*(d-86.) < x*lens.scale(d) < 21.,paving='8f955c',lamps=0,glow=.1,leafy=.42,
               roofs=('b5603f','c07a52'),walls=('f6eeda','efe0c0'),crops=('8f9f58','a8ab60','7f9350','b9b26c'),trees=('6d8152','7f9064','56703f'))


def mountains():
    """Olympus and the cone of Ossa far on the left, then Pelion ridge before ridge."""
    bd.air(evening='b9a6c2',day='9cbde2')
    far = plain_edge+.0008
    bd.mountains('Όλυμπος',[(-40.,.5),(-27.,1.),(-24.6,1.75),(-22.6,2.5),(-21.2,2.95),(-20.1,3.2),(-19.1,2.95),(-17.8,2.45),(-16.,1.6),(-14.,1.),(-11.,.7),(40.,.4)],236.,far,haze=.58,sky=.26,rugged=.95,seed=31,snow=1.75,treeline=.4,detail=.7)
    bd.mountains('Όσσα',[(-40.,.3),(-19.,.5),(-17.4,1.),(-15.9,1.8),(-14.75,2.42),(-14.4,2.5),(-14.,2.38),(-12.9,1.75),(-11.4,1.05),(-9.8,.7),(-6.,.6),(40.,.3)],222.,far+.0004,haze=.48,sky=.2,rugged=.6,seed=33,treeline=.55,detail=.75)
    bd.mountains('Μαυροβούνι',[(-40.,.2),(-15.,.3),(-12.6,.7),(-10.6,1.2),(-8.6,1.5),(-6.6,1.62),(-4.,1.5),(0.,1.3),(40.,.4)],210.,far+.0008,haze=.42,sky=.16,rugged=.5,seed=35,treeline=.8,detail=.75)
    foot = skyline+.0008
    bd.mountains('Πήλιο',[(-40.,-.3),(-13.6,-.2),(-11.8,.5),(-9.6,1.6),(-7.6,2.5),(-5.4,3.5),(-3.4,4.35),(-1.4,5.),(.4,5.35),(1.7,5.5),(3.,5.25),(4.6,4.7),(6.2,4.2),(7.4,4.05),(8.8,4.3),(10.6,4.85),(12.2,5.1),(13.8,4.95),(15.6,4.45),(17.4,4.1),(19.4,3.8),(22.,3.4),(26.,3.),(40.,2.)],
                 188.,foot,haze=.25,sky=.1,rugged=.62,seed=37,snow=5.02,treeline=.96,cover=('4c6a4a','7a8f56'),rock=('a59a90','857a74'),mist=.16)
    slope = bd.mountains('Μακρινίτσα',[(-40.,-.5),(-12.,-.2),(-10.,.5),(-8.,1.1),(-6.,2.),(-4.2,3.),(-2.6,3.55),(-1.2,3.75),(.2,3.5),(1.5,2.75),(2.5,2.2),(3.2,2.35),(4.2,2.9),(5.2,3.15),(6.4,2.95),(7.9,2.4),(9.8,2.),(12.,2.3),(14.,2.6),(16.,2.2),(19.,2.),(23.,1.6),(40.,1.)],
                         166.,foot+.0006,haze=.15,sky=.06,rugged=.5,seed=41,treeline=1.5,cover=('3f6138','7c9448'),canopy=.05,mist=.12)
    low = bd.hills('Πρόποδες',[(-40.,-.5),(-9.,-.1),(-7.,.5),(-5.,1.),(-3.,1.3),(-1.,1.15),(1.,.8),(2.4,1.15),(4.,1.5),(5.6,1.4),(7.8,1.1),(10.,1.4),(13.,1.7),(16.,1.4),(20.,1.3),(40.,.8)],
                   144.,foot+.0012,haze=.07,sky=.04,seed=43,woods=('5b7443','9aa65c'),canopy=.05,mist=.08)
    rng = Random(1540)
    track(slope,[(3.,.98),(1.9,.9),(3.9,.8),(2.2,.72),(3.7,.64),(2.1,.58),(1.2,.62)])
    track(slope,[(7.2,.99),(8.6,.88),(6.4,.78),(7.8,.68),(6.6,.62)])
    village('Μακρινίτσα',slope,[(u,t) for u in np.arange(-4.6,1.3,.36).tolist() for t in (.3,.4,.5,.6)],rng,.34,.13)
    village('Πορταριά',slope,[(u,t) for u in np.arange(3.5,6.9,.38).tolist() for t in (.3,.42,.54)],rng,.3,.13)
    village('Άνω Βόλος',low,[(u,t) for u in np.arange(-5.,13.,.42).tolist() for t in (.35,.55,.75)],rng,.24,.07,share=.42)


def mansion(b, x, d, z, w, turn, rng):
    """A tall house of Pelion: whitewashed stone below, a projecting upper floor with a row of windows, a roof of grey slabs."""
    c, s = cos(turn), sin(turn)
    def at(u, v, q):
        return x+u*c-v*s,d+u*s+v*c,z+q
    def body(wide, deep, low, high, mat):
        pts = [at(i*wide*.5,j*deep*.5,q) for q in (low,high) for j in (-1,1) for i in (-1,1)]
        b.add(pts,[(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)
    tone = rng.choice(('fbf6ea','f6ecd8','fdfaf1','efe2c6','f3e6d0'))
    h, l, up_ = w*rng.uniform(.46,.72), w*.8, w*.38
    body(w,l,-.7*w,h,rng.choice((tone,tone,'d8ccb6')))
    body(1.16*w,1.14*l,h,h+up_,tone)
    e, k, r = .68*w, .66*l, h+up_
    ridge = max(.03,e-k)
    pts = [at(*p) for p in ((-e,-k,r),(e,-k,r),(e,k,r),(-e,k,r),(-ridge,0.,r+.3*w),(ridge,0.,r+.3*w))]
    b.add(pts,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],rng.choice(('8f949a','9da1a4','7f858c')))
    b.add([at(*p) for p in ((-e,-k,r-.03*w),(e,-k,r-.03*w),(e,-k,r),(-e,-k,r))],[(0,1,2,3)],'6f747a')
    for i in range(4):
        u = (i-1.5)*.27*w
        b.add([at(u+a*.085*w,-.57*l-.01*w,h+q*up_) for a,q in ((-1,.22),(1,.22),(1,.8),(-1,.8))],[(0,1,2,3)],panes[rng.choice((0,0,1,1,2,3,4,5))])
    for u,q in ((-.27,.5),(.27,.5),(0.,.42)):
        b.add([at(u*w+a*.065*w,-.5*l-.01*w,q*h+e_*.15*w) for a,e_ in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],panes[rng.choice((0,1,1,3))])


def village(name, slope, spots, rng, wide, haze, share=.72):
    """Houses in rows along the contour lines of a painted slope, with trees between them."""
    b, wood = city_parts(), city_parts()
    k = 1./lens.scale(slope.slope(0.,.4)[1])
    for u,t in spots:
        x, d, z = slope.slope(u+rng.uniform(-.12,.12),t+rng.uniform(-.045,.045))
        if rng.random() < share:
            w = wide*k*rng.uniform(.78,1.2)
            mansion(b,x,d-.3*w,z,w,rng.uniform(-.5,.5),rng)
            for i in range(2):
                r = w*rng.uniform(.2,.34)
                lump(wood,x+rng.choice((-1,1))*rng.uniform(.3,.75)*w,d-.85*w,z-.36*w+.3*r,r,rng.choice(('4a6b3a','5d7d43','6f8b4a','7f9650')),rng)
        else:
            r = wide*k*rng.uniform(.4,.7)
            for i in range(3):
                lump(wood,x+rng.uniform(-.7,.7)*r,d-.2*r+rng.uniform(-.3,.3)*r,z+r*rng.uniform(.4,1.),r*rng.uniform(.6,.95),rng.choice(('4a6b3a','5d7d43','6f8b4a')),rng)
    for parts,label in ((b,' • σπίτια'),(wood,' • δέντρα')):
        ob = bd.veil(parts,haze).draw('Valley • '+name+label,0,0,0)
        if ob:
            ob.visible_shadow = False


def track(slope, bends):
    """A pale mountain road in hairpins on a painted slope."""
    b = city_parts()
    line = [slope.slope(u,t) for u,t in smooth(bends,.07)]
    k = 1./lens.scale(line[0][1])
    line = [tuple(sum(q[j] for q in line[max(0,i-3):i+4])/len(line[max(0,i-3):i+4]) for j in range(3)) for i in range(len(line))]
    pts = [[(x,d-.12*k,z+(h+.045)*k) for h in (-.032,.032)] for x,d,z in line]
    for p,q in zip(pts,pts[1:]):
        b.add([p[0],q[0],q[1],p[1]],[(0,1,2,3),(3,2,1,0)],'d9c9a6')
    ob = bd.veil(b,.16).draw('Valley • δρόμος',0,0,0)
    ob.visible_shadow = False


def lump(b, x, d, z, r, mat, rng, n=7):
    """A rounded crown for a batch of the kit."""
    rows = [[(x+r*c_*cos(2*pi*i/n)*rng.uniform(.85,1.15),d+r*c_*sin(2*pi*i/n),z+r*s_) for i in range(n)] for c_,s_ in ((.55,-.7),(1.,-.1),(.75,.55),(.05,.9))]
    pts = [p for row in rows for p in row]
    b.add(pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)],mat)


group('01  •  Παγασητικός')
gulf()
ground()
group('02  •  Αργώ')
argo()
group('03  •  Βάρκες')
fleet(Random(1530))
ferry(Frame('Πλοίο',*quay(-11.4,-.85),sea+.01,strand+180.),5.6)
group('04  •  Παραλία')
promenade(Random(1531))
houses(Random(1532))
university(scaled(waterfront('Πανεπιστήμιο').child(-3.75,3.15),.96))
warehouse(waterfront('Καπναποθήκη').child(-8.55,3.5))
station(waterfront('Σταθμός').child(-16.3,5.1))
engine = waterfront('Τρενάκι του Πηλίου').child(-15.2,3.1)
bd.plume('Τρενάκι του Πηλίου • steam',*spot(engine.child(train(engine),0.,.58)),1.7,mouth=.045,lean=.55,wide=.14,haze=0.,seed=5,paint=False)
flag(waterfront('Παραλία').child(4.5,.62),2.4,.85)
groves(Random(1536))
brickworks(waterfront('Πλινθοκεραμοποιείο').child(-19.,10.4))
church(scaled(Frame('Άγιος Κωνσταντίνος',7.1,6.6,0.,strand-65.),.94))
bell_tower(scaled(Frame('Άγιος Κωνσταντίνος • καμπαναριό',6.25,7.5,0.,strand-65.),.92))
group('05  •  Άναυρος και Γορίτσα')
shore_material()
anavros(Random(1533))
goritsa(Random(1534))
pefkakia(Random(1535))
group('06  •  Πόλη')
town()
plain()
olives()
group('07  •  Βουνά')
mountains()
finish()
