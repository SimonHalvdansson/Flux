"""Patras on its gulf: the cathedral of Saint Andrew by the waterfront, with the Rio-Antirrio bridge on the horizon.

The camera looks north-north-east, bearing 30 degrees, along the shore from above the southern seafront. The
harbour lies on the left, the lower town climbs to the castle on the right. The west front of the cathedral is
turned to the sea and catches the evening sun, which stands on the left. Varasova, Klokova, the castle and
Panachaiko lie farther out to the sides than the picture reaches and have moved in towards the bridge.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving
from civic import saloon
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 13.5, 3.2
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, horizon = -1., 33.             # the quay is at zero. The gulf ends in a crisp line at this depth
skyline = lens.see(0.,horizon,sea)[1]


# --- Lines and ground ------------------------------------------------------------------------

class Route:
    """A curved shore, street or railway. Stations run away from the viewer, offsets to its right."""
    def __init__(self, points):
        last, self.curve = len(points)-1, []
        for i in range(last):
            a, b, c, e = [points[min(last,max(0,i+k))] for k in (-1,0,1,2)]
            for j in range(16):
                t = j/16.
                self.curve.append(tuple(.5*(2.*q+(r-p)*t+(2.*p-5.*q+4.*r-s)*t*t+(3.*q-p-3.*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)))
        self.curve.append(points[-1])
        self.stations = [0.]
        for a,b in zip(self.curve,self.curve[1:]):
            self.stations.append(self.stations[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.length = self.stations[-1]

    def at(self, s, offset=0.):
        i = min(len(self.curve)-2,max(0,int(np.searchsorted(self.stations,s))-1))
        (x,d), (u,v) = self.curve[i], self.curve[i+1]
        n = self.stations[i+1]-self.stations[i]
        t, a, b = (s-self.stations[i])/n, (u-x)/n, (v-d)/n
        return x+(u-x)*t+offset*b, d+(v-d)*t-offset*a

    def turn(self, s):
        """Heading in degrees from the x axis."""
        (x,d), (u,v) = self.at(max(0.,s-.25)), self.at(min(self.length,s+.25))
        return degrees(atan2(v-d,u-x))

    def station(self, d):
        return float(np.interp(d,[p[1] for p in self.curve],self.stations))

    def x(self, d, offset=0.):
        """Where the line at this offset runs at a given depth."""
        s = self.station(d)
        for _ in range(3):
            s += d-self.at(s,offset)[1]
        return self.at(s,offset)[0]


# The quay, then the harbour basins behind the pier.
quay = Route([(-22.6,-74.),(-18.6,-54.),(-15.2,-40.),(-12.4,-28.),(-10.1,-18.),(-8.3,-9.5),(-7.1,-2.),(-6.5,5.),(-6.1,11.),(-5.,15.4),(-3.2,19.6),(-1.7,24.),(-.5,28.6),(.8,33.)])
street = Route([(12.4,-78.),(9.7,-60.),(7.4,-45.),(5.2,-31.),(3.4,-19.),(2.7,-13.5)])      # Αγίου Ανδρέου, leads up to the church


def ground(x, d):
    """Level by the sea, rising inland to the castle."""
    z = 0.
    for a,b,r,q,h in ((13.6,22.6,6.8,5.8,3.1),(22.5,17.,8.,9.,2.3)):
        z += h*exp(-((x-a)/r)**2-((d-b)/q)**2)
    return z


# --- Materials -------------------------------------------------------------------------------

panes = []


def finishes():
    for name,tone,shade in (
            ('Cathedral plaster','f6e9cd','dcc69d'), ('Cathedral ashlar','eedbb4','cdb384'), ('Cathedral trim','fffaef','e6d9c0'),
            ('Ochre church','ecc67a','c99a4e'), ('Wall white','faf4e7','ddd0ba'), ('Wall cream','f4e4bf','d2b985'), ('Wall ochre','e6b86f','bb8a45'), ('Wall honey','eecd92','c9a162'),
            ('Wall rose','e6b7a0','c08b73'), ('Wall terracotta','cf8260','a45e42'), ('Wall sky','bfd3dc','94aebb'), ('Wall sage','c9d3b7','a0ad8b'), ('Wall dove','dcd8cd','b5b0a4'),
            ('Moulding','fbf3e2','ddcfb5'), ('Marble','f7f1e6','d8cfc0'), ('Paving','dfd3bd','beaf95'), ('Paving rose','d3a58a','b18468'), ('Paving grey','b9b3a8','96908a'),
            ('Quay stone','d3c3a3','aa9877'), ('Ballast','a39789','7c7166'), ('Asphalt','6d6c72','515157'), ('Concrete','cbc2b4','a49a8b'), ('Cobbles','b9a78e','93826b'),
            ('Clay floor','c08263','9c6248'), ('Cement floor','d6c9b4','b3a48c'), ('Grey felt','a39c92','7f7870'), ('Castle stone','c9b590','9a8462'), ('Castle rubble','b8a07a','8a7453'),
            ('Roman brick','c07a57','965739'), ('Seat marble','f1e6d0','cbbb9c'), ('Lawn','83a052','5f7f3b'), ('Dry grass','b7ab6c','8f8a50'), ('Earth','b39673','8c7152'), ('Rock','a8977e','7d6e59'),
            ('Bark','7b6350','52402f'), ('Palm trunk','8c7359','614d3a'), ('Timber','96683f','664329'), ('Deck','c6a273','99764c'), ('Rail steel','8c8a8b','68676a')):
        surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
    for name,tone,rough,metal in (
            ('White','fbf8f0',.5,0.), ('Red','c8352c',.5,0.), ('Blue','2a66a8',.5,0.), ('Navy','20365c',.5,0.), ('Pale blue','7fb3d0',.5,0.), ('Green','2f7a55',.6,0.), ('Yellow','efbc3e',.6,0.),
            ('Orange','e67a34',.6,0.), ('Black','27272c',.6,0.), ('Wine','8a3240',.6,0.), ('Teal','2f8d90',.6,0.), ('Straw','efd9a5',.7,0.), ('Pink','e08a9c',.6,0.), ('Lilac','a393c6',.6,0.),
            ('Skin','d99d74',.6,0.), ('Hair','3a2a21',.7,0.), ('Rubber','2a2a2e',.8,0.), ('Door brown','6b4531',.6,0.), ('Shutter green','557d62',.7,0.), ('Shutter brown','85603f',.7,0.),
            ('Shutter blue','6f93a8',.7,0.), ('Shutter grey','a3aaa8',.7,0.), ('Recess','4b3b33',.9,0.), ('Iron','2f3236',.45,.4), ('Steel','c9ced1',.3,.7), ('Zinc','aab4b8',.45,.3), ('Tank','e8ebee',.3,.35),
            ('Collector','22334f',.14,.35), ('Glass','31444f',.18,.3), ('Terracotta','bf6f4c',.7,0.), ('Road paint','f3efe4',.7,0.), ('Hull red','a5382d',.5,0.), ('Sailcloth','fdf8ee',.75,0.),
            ('Crane blue','3f719f',.5,.1), ('Bridge white','f4f6f7',.45,0.), ('Pool','3f9db0',.08,.1), ('Spray','eaf6f8',.3,0.), ('Bronze','55624f',.45,.5)):
        surface(name,tone,rough,metal)
    gold = surface('Gold','e2ae49',.26,.75).node_tree.nodes['Principled BSDF']
    gold.inputs['Emission Color'].default_value = color('ffb648')
    for frame,phase in moments:
        key(gold.inputs['Emission Strength'],'default_value',{'night':.55,'dusk':.35,'evening':.1}.get(phase,0.),frame)
    surface('Bell chamber','6a5647',.9,glow=.12)
    city_pantiles('Dome tile','d9a084','ad7259',rib=.13,course=.1)
    for name,tone,glow in (('Lamp glass','ffdc9c',5.5), ('Bulb','ffe6b4',7.), ('Red light','ff4434',6.), ('Green light','39e69a',6.), ('Shop light','ffcb84',2.4)):
        surface(name,tone,.35,glow=glow)
    city_paving(material('Paving'),.55,.4,radians(8.))
    city_paving(material('Marble'),.62,.62,radians(38.))
    city_paving(material('Cobbles'),.2,.12)
    city_bond(material('Quay stone'),True,course=.12)
    city_bond(material('Castle stone'),True,course=.09)
    city_bond(material('Roman brick'),course=.06)
    # Rooms are lit one by one. Dark panes mirror the sky.
    for i,(tone,shade,tint,gain) in enumerate((('5a7486','35475a','ffb060',.02), ('66808c','394c58','ffb060',.05), ('4d6271','2b3746','ffb060',.35),
                                               ('4f4a4a','2a2526','ffc074',1.7), ('5a4a40','30231f','ff9a42',1.25), ('625a52','302c2e','ffdc9e',2.1))):
        panes.append('Pane %d'%i)
        bs = surface(panes[-1],tone,.2,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(tint)
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',{'night':1.05,'dusk':.95,'evening':.7,'dawn':.5,'day':.02}[phase]*gain,frame)
    for family,tones in {'Palm':('2d4b30','3b6236','517a36','6d9140','8bab4b','abc05d','c6d47c'), 'Citrus':('23412b','2f5730','437138','5c8a40','7ba34d','9ab95f','b9cd7e'),
                         'Pine':('223b2a','2e4d30','40633a','577b43','728f4d','90a65a','adbc70'), 'Cypress':('1b3325','25432c','325535','44693f','5a7f49','74934f','90a863'),
                         'Olive':('566650','687a5b','7c8d6a','91a07d','a7b390','bcc6a5','d0d8bb')}.items():
        for i,tone in enumerate(tones):
            foliage(f'{family} {i}',tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
    for i,tone in enumerate(('c4306f','da4f90','ec86b5','f7efe2')):
        foliage(f'Bloom {i}',tone,(tone,(9.,9.,9.),.02))


tiles = [city_pantiles('Clay '+name,tone,shade) for name,tone,shade in
         (('red','c56f49','8e4730'), ('old','ae6a4b','784630'), ('pale','d18a62','a0603f'), ('brown','a26a4d','704433'))]


def pane(rng, lit=.42):
    return panes[rng.choice((2,3,3,4,4,5)) if rng.random() < lit else rng.choice((0,0,1,1,2))]


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    """An upright sheet that faces the viewer, z at its centre."""
    f.face([(x-w/2.,d,z-h/2.),(x+w/2.,d,z-h/2.),(x+w/2.,d,z+h/2.),(x-w/2.,d,z+h/2.)],mat)


def slab(f, x, d, z, w, l, mat):
    f.face([(x-w/2.,d-l/2.,z),(x+w/2.,d-l/2.,z),(x+w/2.,d+l/2.,z),(x-w/2.,d+l/2.,z)],mat)


def turned(f, rows, mat, n=12, phase=None, lid=True, a0=0., a1=2.*pi):
    """Stacked regular polygons given as (radius, height), or a part of the turn."""
    whole = a1-a0 > 6.28
    phase = pi/n if phase is None else phase
    m = n if whole else n+1
    ring = [(cos(phase+a0+(a1-a0)*i/n),sin(phase+a0+(a1-a0)*i/n)) for i in range(m)]
    faces = [(m*j+i,m*j+(i+1)%m,m*j+m+(i+1)%m,m*j+m+i) for j in range(len(rows)-1) for i in range(n)]
    if lid and rows[-1][0] > .001:
        faces.append(tuple(range(m*len(rows)-m,m*len(rows))))
    f.shape([(r*u,r*v,z) for r,z in rows for u,v in ring],faces,mat)


def round_head(w, h, n=8):
    """Outline of an opening with a round head, anticlockwise from the lower left."""
    r = w/2.
    return [(-r,0.),(r,0.)]+[(r*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1)]


def opening(f, w, h, mat, frame=None, border=.05, proud=.03, n=8):
    """A round-headed window or door on the wall, its sill at zero, with a raised surround."""
    if frame:
        outer, inner = round_head(w+2.*border,h+border,n), round_head(w,h,n)
        f.shape([(x,-proud,z) for x,z in outer]+[(x,-proud,z) for x,z in inner]+[(x,0.,z) for x,z in outer]+[(x,-.006,z) for x,z in inner],
                [(i,(i+1)%len(outer),(i+1)%len(outer)+len(outer),i+len(outer)) for i in range(1,len(outer))]
                +[(i+2*len(outer),(i+1)%len(outer)+2*len(outer),(i+1)%len(outer),i) for i in range(1,len(outer))]
                +[(i+len(outer),(i+1)%len(outer)+len(outer),(i+1)%len(outer)+3*len(outer),i+3*len(outer)) for i in range(1,len(outer))],frame)
    f.face([(x,-.008,z) for x,z in round_head(w,h,n)],mat)


def arcade(f, x, w, h, rise, top, deep, mat, n=8):
    """One bay of solid wall over a passable arch: the spandrels in front, and the curved soffit."""
    points, faces = [], []
    for i in range(n+1):
        u, v = x-w/2.*cos(pi*i/n), h+rise*sin(pi*i/n)
        points += [(u,0.,v),(u,0.,top),(u,deep,v)]
        if i:
            k = 3*i-3
            faces += [(k,k+3,k+4,k+1),(k+3,k,k+2,k+5)]
    f.shape(points,faces,mat)


def cross(f, z, h, mat='Gold', r=.03):
    """A cross that faces the front of its frame."""
    f.tube((0.,0.,z),(0.,0.,z+h),r,mat,n=5)
    f.tube((-.3*h,0.,z+.66*h),(.3*h,0.,z+.66*h),r,mat,n=5)


def smooth(name, x, d, z, rows, mat, n=48):
    """A smooth surface of revolution about an upright axis, rows as (radius, height)."""
    vs = [xyz(x+r*cos(2.*pi*i/n),d+r*sin(2.*pi*i/n),z+h) for r,h in rows for i in range(n)]
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    return mesh(name,vs,fs,mat,True)


def local(f, x, d):
    """Camera-local position (x, d) of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*bd.C-p.y*bd.S, p.x*bd.S+p.y*bd.C


def facing(f):
    """How squarely the front of a frame looks at the camera."""
    x, d = local(f,0.,0.)
    u, v = local(f,0.,-1.)
    return ((u-x)*(lens.x-x)+(v-d)*(lens.d-d))/hypot(lens.x-x,lens.d-d)


def in_frame(x, d, z=0., margin=1.5):
    """Whether a spot shows in the picture, or on the right when the camera moves to the last tab."""
    u, top = lens.see(x,d,z)
    return (abs(u) < 22.8+margin or 0. < x < 20.9+.3*margin) and top < 1.06


# --- The gulf and its mountains --------------------------------------------------------------

def gulf():
    """Blue water, paler over the footing of the quay, with a path of light below the sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('0b4a70'), color('1f79a2')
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
    for label,tone in (('Shoal','4fb0ac'),('Breeze','63a3c2')):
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
    path = add('ShaderNodeMixRGB')
    link(field('Sunset'),path.inputs[1])
    link(field('Sunrise'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.4,'dusk':.16}.get(phase,0.)),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2faf9')
    link(product(field('Foam'),grain((5.,5.,1.),.3,.52)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])

    ni, nj = 130, 240
    rows = [-62.+(horizon+62.)*(j/nj)**.94 for j in range(nj+1)]
    left, right = np.array([-lens.reach(d)-3. for d in rows]), np.array([quay.x(d)+1.2 for d in rows])
    t = np.linspace(0.,1.,ni+1)[:,None]
    X = left+(right-left)*(1.-(1.-t)**1.5)
    D = np.broadcast_to(np.array(rows),X.shape)
    edge = np.broadcast_to(np.array([quay.x(d) for d in rows]),X.shape)-X          # distance from the quay wall
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    Z = .013*np.sin(.8*X+3.3*D+roll)+.008*np.cos(.947*X-5.2*D+.67*roll)
    foam = np.zeros(X.shape)
    for boat in wakes:
        foam = np.maximum(foam,boat(X,D))
    foam = np.maximum(foam,.55*np.exp(-(np.maximum(0.,edge)/(.13+.05*np.sin(2.3*D)))**2))
    away = np.clip((D+8.)/36.,0.,1.)
    u = X*np.array([lens.scale(d) for d in rows])
    fields = dict(
        Foam=np.clip(foam,0.,1.), Shoal=np.clip(.62*np.exp(-np.maximum(0.,edge)/1.5),0.,1.),
        Breeze=np.clip((.1+.5*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.14*away,0.,.62),
        **{label:np.exp(-((u-sun_at)/(.42+.034*np.maximum(0.,horizon-D)))**2)*np.clip((D+4.)/16.,0.,1.) for label,sun_at in (('Sunset',sunset),('Sunrise',sunrise))})
    ob = grid_mesh('Πατραϊκός κόλπος',ni,nj,lambda i,j: xyz(X[i,j],D[i,j],sea+Z[i,j]),'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    bd.water('Ανοιχτή θάλασσα',near=horizon-1.,far=112.,level=sea-.03,top=skyline+.0004,deep='2a6680',haze=(.04,.4))


wakes = []


def wake(x, d, heading, l, w, strength=.8):
    """Broken water behind a ship. Its stern lies at x, d and it moves along the heading in degrees."""
    c, s = cos(radians(heading)), sin(radians(heading))
    def draw(X, D):
        back, side = -((X-x)*c+(D-d)*s), (D-d)*c-(X-x)*s
        spread = w*(.5+.09*np.maximum(0.,back)/w)
        churn = np.exp(-(side/spread)**2)*np.exp(-np.maximum(0.,back)/(.5*l))
        arms = .7*np.exp(-((np.abs(side)-spread*1.35-.16*np.maximum(0.,back))/(.07+.03*np.maximum(0.,back)))**2)*np.exp(-np.maximum(0.,back)/(.7*l))
        return strength*np.maximum(churn,arms)*(back > -.1)
    wakes.append(draw)


def mountains():
    """Varasova and Klokova rise bare from the water, snow lies on the ranges of Aetolia, Panachaiko stands on the right."""
    bd.air(evening='a99fc6',day='a6c5e6')
    foot = skyline+.0006
    bare = dict(rock=('a39a95','74697a'),cover=('7b8067','98916d'))
    bd.mountains('Παναιτωλικό',[(-30,.9),(-23,1.),(-17,1.5),(-14.6,2.),(-13.2,2.35),(-12.2,2.2),(-11.2,2.5),(-10,2.1),(-7,1.6),(-3,1.3),(4,.8),(20,.6)],
                 208.,foot,haze=.48,sky=.22,rugged=.75,seed=5,snow=1.45,detail=.55,skirt=0.)
    bd.mountains('Βαρδούσια',[(-30,.3),(-9,.6),(-6.6,1.7),(-5.2,2.3),(-4.3,2.62),(-3.5,2.4),(-2.6,2.95),(-1.7,2.7),(-.9,3.02),(.1,2.5),(1.2,2.1),(2.6,1.4),(4.6,.9),(6.6,1.2),(8.4,1.9),(9.8,1.7),(13,1.3),(24,1.)],
                 196.,foot,haze=.38,sky=.16,rugged=.85,seed=9,snow=1.6,detail=.72,skirt=0.)
    bd.mountains('Βαράσοβα',[(-34,.0),(-23.6,.0),(-22.4,.35),(-20.9,1.15),(-19.4,2.0),(-18.5,2.62),(-17.6,2.86),(-16.4,2.9),(-15.6,2.66),(-14.9,1.95),(-14.2,1.1),(-13.5,.5),(-12.6,.16),(-11.,.0),(30,.0)],
                 172.,foot,haze=.32,sky=.12,rugged=.8,seed=21,treeline=.16,detail=.8,skirt=0.,spread=5.6,**bare)
    bd.mountains('Ναύπακτος',[(-30,.0),(-9.,.0),(-7.6,.5),(-6.,1.1),(-4.4,1.42),(-2.8,1.3),(-1.2,1.6),(.6,1.5),(2.,1.1),(3.6,.75),(6.,.6),(9.,.8),(30.,.8)],
                 160.,foot,haze=.3,sky=.1,rugged=.7,seed=14,treeline=.7,detail=.62,skirt=0.)
    bd.mountains('Κλόκοβα',[(-34,.0),(-13.6,.0),(-12.9,.3),(-11.9,1.05),(-10.9,2.0),(-10.1,2.9),(-9.5,3.42),(-8.7,3.62),(-7.7,3.58),(-7.05,3.2),(-6.3,2.3),(-5.5,1.35),(-4.7,.65),(-3.8,.25),(-2.6,.0),(30,.0)],
                 146.,foot,haze=.2,sky=.06,rugged=.85,seed=33,treeline=.14,detail=.92,skirt=0.,spread=6.,**bare)
    bd.mountains('Παναχαϊκό',[(-30,.0),(4.,.0),(5.4,.5),(6.8,1.3),(8.,2.5),(9.2,3.6),(10.2,4.15),(11.2,4.05),(12.4,4.8),(13.5,5.2),(14.6,4.85),(15.8,5.05),(17.4,4.2),(19.6,3.5),(22.,3.1),(25.,2.6),(32,2.0)],
                 134.,foot+.001,haze=.21,sky=.06,rugged=.85,seed=41,snow=3.2,treeline=.45,detail=.78,skirt=lambda u: 0. if u < 3. else 2.6)
    bd.hills('Ρίο και Καστελλόκαμπος',[(-30,.0),(1.,.0),(3.,.3),(5.6,.75),(8.,1.05),(11.,1.6),(14.,1.9),(17.,2.5),(21.,2.7),(32,2.8)],
             96.,foot+.001,haze=.2,seed=8,rugged=.55,lights=(90,3.,30.),canopy=.12,detail=.72,woods=('41583f','8a8c58'),skirt=lambda u: 0. if u < 2. else 2.6)


def gefyra():
    """Rio-Antirrio: four pylons on wide piers in deep water, each with four splayed legs and white fans of cables."""
    near, far, deck = (-1.45,25.), (-11.35,30.2), .6
    f = Frame('Γέφυρα Ρίου–Αντιρρίου',near[0],near[1],sea,degrees(atan2(far[1]-near[1],far[0]-near[0])))
    l = hypot(far[0]-near[0],far[1]-near[1])
    f.box(l*.5,0.,deck,l*1.2,.3,.08,'Bridge white')
    f.box(l*.5,0.,deck+.045,l*1.2,.24,.02,'Asphalt')
    spots = (.122,.372,.622,.872)
    top, head = 2.62, 1.9
    for t in spots:
        g = f.child(t*l)
        turned(g,[(.42,-.3),(.38,.05),(.16,.14),(.15,.32),(.33,.5),(.34,.56)],'Concrete',8)
        for a in (-1,1):
            for b in (-1,1):
                g.tube((a*.3,b*.2,.56),(0.,0.,head),.05,'Bridge glow',.05,n=5)
        g.tube((0.,0.,head-.05),(0.,0.,top),.06,'Bridge glow',.05,n=6)
        reach = .5*(spots[1]-spots[0])*l*.95
        for s in (-1,1):
            for j in range(9):
                u = reach*(j+1.4)/10.
                for b in (-.11,.11):
                    g.beam((0.,b*.25,head+.06+.6*(j+.5)/9.),(s*u,b,deck+.05),.013,.013,'Cable')
        g.lump(0.,0.,top+.03,.035,.035,.035,'Red light',n=5,bands=2)
    for t in (-.08,-.04,0.,1.,1.04,1.08):
        f.box(t*l,0.,.28,.05,.24,.58,'Concrete')


# --- The cathedral of Saint Andrew -----------------------------------------------------------

church_x, church_d, church_turn = 3.8, .7, 38.      # the south flank faces right of the viewer, the west front left


def gable_window(g, r, spring, sill):
    """Three tall lights below a lunette, inside the wide round arch at the end of an arm."""
    h = spring-sill+r
    opening(g.child(0.,0.,sill),2.*r,h,panes[2],'Cathedral trim',.1,.07,14)
    for x in (-.36*r,.36*r):
        g.box(x,-.03,sill+.5*(spring-sill+.1),.075,.05,spring-sill+.1,'Cathedral trim')
        g.tube((x,-.06,sill),(x,-.06,spring-.08),.035,'Marble',n=6)
        g.box(x,-.05,spring-.04,.13,.1,.07,'Marble')
    g.box(0.,-.035,spring+.06,2.*r,.05,.07,'Cathedral trim')
    g.box(0.,-.035,sill+.44*(spring-sill),2.*r,.035,.035,'Cathedral trim')
    for x,w in ((-.68*r,.6*r),(0.,.66*r),(.68*r,.6*r)):
        # Every light has its own round head below the bar.
        for s in (-1,1):
            points = [(x+s*w/2.,spring+.03)]+[(x+s*w/2.*cos(pi*i/8),spring-w/2.+.02+w/2.*sin(pi*i/8)) for i in range(5)]
            g.face([(u,-.022,z) for u,z in (points if s < 0 else points[::-1])],'Cathedral trim')
        g.box(x,-.02,sill+.5*(spring-sill)-.1,.022,.02,spring-sill-.2,'Cathedral trim')
    for i in range(1,6):
        a = pi*i/6
        g.beam((.3*r*cos(a),-.02,spring+.09+.3*r*sin(a)),(.97*r*cos(a),-.02,spring+.09+.94*r*sin(a)),.03,.03,'Cathedral trim')
    opening(g.child(0.,-.012,spring+.1-.3*r),.6*r,.6*r,panes[3],'Cathedral trim',.035,.03,10)


def archivolt(g, r, width, proud, spring, mat, n=18, foot=0.):
    """A moulded half ring on the wall, continued down to its foot."""
    rim = [(-(r+width),-foot),*((-(r+width)*cos(pi*i/n),(r+width)*sin(pi*i/n)) for i in range(n+1)),(r+width,-foot)]
    core = [(-r,-foot),*((-r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)),(r,-foot)]
    m = len(rim)
    points = [(x,d,spring+z) for line,d in ((rim,0.),(rim,-proud),(core,-proud),(core,0.)) for x,z in line]
    g.shape(points,[(j*m+i,j*m+m+i,j*m+m+i+1,j*m+i+1) for j in range(3) for i in range(m-1)],mat)


def arm_front(g, half, r, spring, crown):
    """The end wall of an arm: a round gable over the great window."""
    n = 18
    outline = [(-half,0.),(half,0.),(half,spring-.25),(r,spring-.25)]+[(r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]+[(-r,spring-.25),(-half,spring-.25)]
    g.prism(outline,0.,.26,'Cathedral plaster')
    archivolt(g,r-.13,.2,.078,spring,'Cathedral trim')
    archivolt(g,r-.34,.09,.045,spring,'Cathedral trim',foot=.9)
    gable_window(g,.72*r,spring-.02,crown+.24)
    g.box(0.,-.04,crown,2.*half,.12,.1,'Cathedral trim')
    g.box(0.,-.02,crown-.1,2.*half,.07,.06,'Cathedral trim')


def small_dome(name, g, r, z, h, crossed=.5, n=8):
    """A tiled cap with pale ribs and a gilded cross."""
    x, d = local(g,0.,0.)
    rows = [(1.08*r,0.),(1.02*r,.05*h)]+[(r*cos(pi/2*i/7),.05*h+.95*h*sin(pi/2*i/7)) for i in range(1,7)]+[(.02,h)]
    smooth(name,x,d,g.p(0.,0.,z).z,rows,'Dome tile',24)
    for i in range(n):
        a = 2.*pi*(i+.5)/n
        path = [(1.015*q*cos(a),1.015*q*sin(a),z+.01+v) for q,v in rows[1:-1]]
        g.line(path,.02*sqrt(r/.4),'Cathedral trim',n=4)
    g.lump(0.,0.,z+h+.02,.055,.055,.06,'Gold',n=6)
    cross(g,z+h+.04,crossed)


def lantern(g, r, z, h, n=8, slim=.8):
    """An open belfry or a drum: arches between piers on a regular plan."""
    turned(g,[(1.16*r,z-.05),(1.16*r,z+.02),(1.03*r,z+.04)],'Cathedral trim',n)
    turned(g,[(.62*r,z),(.62*r,z+h-.02)],'Bell chamber',n)
    side = 2.*r*sin(pi/n)
    for i in range(n):
        a = 2.*pi*i/n
        b = g.child(r*cos(pi/n)*sin(a),-r*cos(pi/n)*cos(a),z,degrees(a))
        if facing(b) < -.35:
            panel(b,0.,0.,h*.5,side,h,'Cathedral plaster')
            continue
        w = side*slim*.76
        rise = .5*w
        for s in (-1,1):
            b.box(s*(side+w)/4.,.04,.5*h,(side-w)/2.,.08,h,'Cathedral plaster')
        arcade(b,0.,w,h-rise-.12*h,rise,h,.08,'Cathedral plaster',6)
        archivolt(b,rise,.03,.02,h-rise-.12*h,'Cathedral trim',6)
    turned(g,[(1.05*r,z+h-.03),(1.2*r,z+h+.02),(1.2*r,z+h+.07)],'Cathedral trim',n)


def stage(g, half, z0, z1, windows, w, h, faces=(-90.,0.)):
    """Slender windows on the visible sides of a square tower."""
    for turn in faces:
        s = g.child(0.,0.,0.,turn).child(0.,-half)
        for u in ((0.,) if windows == 1 else (-.24*half*2,.24*half*2)):
            opening(s.child(u,0.,z0+.5*(z1-z0-h)),w,h,panes[1],'Cathedral trim',.035,.03,6)


def turret(name, g, w, shaft, belfry, dome, crossed):
    """A square tower at the shoulder of a gable, with an eight-sided belfry and a dome."""
    g.box(0.,0.,shaft*.5,w,w,shaft,'Cathedral plaster')
    for z in (1.86,shaft-.06):
        g.box(0.,0.,z,w+.13,w+.13,.1,'Cathedral trim')
    g.box(0.,0.,.27,w+.1,w+.1,.54,'Cathedral ashlar')
    for a in (-1,1):
        for b in (-1,1):
            g.box(a*(w/2.-.035),b*(w/2.-.035),shaft*.5-.03,.1,.1,shaft,'Cathedral trim')
    stage(g,w/2.,.6,1.75,1,.24*w,.72)
    stage(g,w/2.,2.05,3.3,1,.27*w,.86)
    if shaft > 4.6:
        stage(g,w/2.,3.45,4.75,2,.17*w,.86)
    lantern(g,.5*w,shaft+.02,belfry)
    small_dome(name,g,.53*w,shaft+belfry+.09,dome,crossed)


def cathedral():
    f = Frame('Άγιος Ανδρέας',church_x,church_d,0.,church_turn)
    P, T = 'Cathedral plaster', 'Cathedral trim'
    west, east, side, half, r, spring, low = 4.9, 4.4, 4.35, 1.86, 1.6, 3.5, 1.86
    base = .24
    # Platform with broad steps below the west and south doors.
    edge, bay = half+.35, 3.6
    for a,h in ((.62,.08),(.44,.16),(.26,.24)):
        q, e = bay+a, edge+a
        for x0,x1,d0,d1 in ((-q,q,-q,q),(-west-a,-q,-e,e),(q,east+a,-e,e),(-e,e,-side-a,-q),(-e,e,q,side+a)):
            f.box((x0+x1)/2.,(d0+d1)/2.,h/2.,x1-x0,d1-d0,h,'Marble')
    g = f.child(z=base)
    # Four arms under barrel vaults.
    n = 18
    for turn,reach in ((0.,side),(90.,east),(180.,side),(-90.,west)):
        a = g.child(0.,0.,0.,turn)
        a.box(0.,-(reach+1.9)/2.+.12,spring*.5,2.*half-.04,reach-1.9-.2,spring,P)
        ring = [(r*.97*cos(pi*i/n),spring+r*.97*sin(pi*i/n)) for i in range(n+1)]
        a.shape([(x,d,z) for d in (-reach+.2,-1.9) for x,z in ring],[(i,i+1,n+2+i,n+1+i) for i in range(n)],'Dome tile')
        for s in (-1,1):
            # Lead valleys beside the vault.
            a.face([(s*r*.96,-reach+.2,spring+.02),(s*half,-reach+.2,spring-.02),(s*half,-1.9,spring-.02),(s*r*.96,-1.9,spring+.02)][::s],'Zinc')
        for i in (3,6,9,12,15):
            u, v = r*.985*cos(pi*i/n), spring+r*.985*sin(pi*i/n)
            a.tube((u,-reach+.24,v),(u,-1.95,v),.022,T,n=4)
        arm_front(a.child(0.,-reach),half,r,spring,low)
    # Bays between the arms, each under a dome of its own.
    for sx in (-1,1):
        for sd in (-1,1):
            q = g.child(sx*2.72,sd*2.72)
            q.box(0.,0.,1.68,1.72,1.72,3.36,P)
            q.box(0.,0.,.15,1.82,1.82,.3,'Cathedral ashlar')
            for z,k in ((low,.1),(3.34,.18)):
                q.box(0.,0.,z,1.72+k,1.72+k,.1,T)
            for a,b in ((-1,-1),(1,-1),(-1,1),(1,1)):
                q.box(a*.81,b*.81,1.68,.17,.17,3.3,T)
            q.shape([(-.86,-.86,3.39),(.86,-.86,3.39),(.86,.86,3.39),(-.86,.86,3.39),(-.5,-.5,3.68),(.5,-.5,3.68),(.5,.5,3.68),(-.5,.5,3.68)],
                    [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Dome tile')
            for turn,seen in ((-90.,sx < 0),(0.,sd < 0)):
                if seen:
                    s = q.child(0.,0.,0.,turn).child(0.,-.86)
                    for u in (-.36,.36):
                        opening(s.child(u,0.,.62),.32,.92,panes[(2,1)[u > 0]],T,.05,.035)
                        opening(s.child(u,0.,2.14),.32,.92,panes[(1,2)[u > 0]],T,.05,.035)
            lantern(q,.72,3.62,.98,10,.86)
            small_dome('Άγιος Ανδρέας • τρούλος %d%d'%(sx,sd),q,.74,4.66,.78,.52,10)
    # A pair of turrets at every gable. Those of the west front are the bell towers.
    for turn,reach in ((0.,side),(90.,east),(180.,side)):
        for s in (-1,1):
            t = g.child(0.,0.,0.,turn).child(s*1.78,-reach+.3)
            t = t.child(0.,0.,0.,-turn)
            turret('Άγιος Ανδρέας • πυργίσκος %d%d'%(turn,s),t,.78,4.02,.72,.5,.46)
    for s in (-1,1):
        turret('Άγιος Ανδρέας • κωδωνοστάσιο %d'%s,g.child(-west+.36,s*2.06),1.08,5.0,.98,.7,.6)
    # Crossing, drum and the great dome.
    g.box(0.,0.,3.9,3.9,3.9,2.3,P)
    g.box(0.,0.,5.05,4.06,4.06,.12,T)
    turned(g,[(2.62,5.1),(1.98,5.36)],'Dome tile',4,pi/4,False)
    turned(g,[(1.98,5.3),(1.98,5.46),(1.86,5.5)],T,40)
    m, rd, z0, h = 20, 1.8, 5.48, 1.42
    turned(g,[(1.66,z0),(1.66,z0+h)],'Bell chamber',m)
    pitch_ = 2.*rd*sin(pi/m)
    for i in range(m):
        a = 2.*pi*i/m
        b = g.child(rd*cos(pi/m)*sin(a),-rd*cos(pi/m)*cos(a),z0,degrees(a))
        if facing(b) < -.3:
            panel(b,0.,0.,h*.5,pitch_,h,P)
            continue
        w = .66*pitch_
        for s in (-1,1):
            b.box(s*(pitch_+w)/4.,.05,.5*h,(pitch_-w)/2.,.1,h,P)
        arcade(b,0.,w,h-.5*w-.2,.5*w,h,.1,P,8)
        archivolt(b,.5*w,.045,.035,h-.5*w-.2,T,8)
        panel(b,0.,.07,.5*(h-.2),w,h-.2,panes[(1,2,1,3)[i%4]])
        b.tube((pitch_/2.,-.02,0.),(pitch_/2.,-.02,h-.5*w-.2),.045,'Marble',n=6)
        b.box(pitch_/2.,-.02,h-.5*w-.17,.13,.1,.07,T)
    top = z0+h
    turned(g,[(1.8,top-.04),(1.9,top),(1.9,top+.07),(2.02,top+.1),(2.02,top+.19),(1.86,top+.22)],T,40)
    rows = [(1.86,0.),(1.86,.1)]+[(1.86*cos(pi/2*i/12)**.94,.1+1.66*sin(pi/2*i/12)) for i in range(1,12)]+[(.1,1.77)]
    smooth('Άγιος Ανδρέας • μεγάλος τρούλος',church_x,church_d,base+top+.2,rows,'Dome tile',64)
    for i in range(m):
        a = 2.*pi*(i+.5)/m
        g.line([(1.008*q*cos(a),1.008*q*sin(a),top+.21+v) for q,v in rows[1:-1]],.036,T,n=5)
    crown = top+.2+1.77
    turned(g,[(.24,crown-.06),(.27,crown+.02),(.2,crown+.08),(.12,crown+.18)],'Gold',12)
    g.lump(0.,0.,crown+.24,.13,.13,.12,'Gold',n=8,bands=4)
    cross(g.child(turn=-90.),crown+.3,.98,r=.045)
    # Three doors behind an open porch on the west side.
    p = g.child(-west,0.,0.,-90.)
    wide, deep = 2.9, .82
    for i in range(3):
        x = (i-1)*.94
        w = .66
        for s in (-1,1):
            p.tube((x+s*.4,-deep+.09,.0),(x+s*.4,-deep+.09,.92),.055,'Marble',.048,n=8)
            p.box(x+s*.4,-deep+.09,.96,.15,.17,.09,T)
        arcade(p.child(0.,-deep),x,.8,1.,.36,1.62,.2,P,10)
        archivolt(p.child(x,-deep),.37,.06,.035,1.,T,10)
        opening(p.child(x,-.01,.0),w,1.18,'Door brown',T,.07,.04)
        opening(p.child(x,-.03,.78),w*.86,.36,panes[3],None)
    for s in (-1,1):
        p.box(s*(wide/2.+.02),-deep+.1,.81,.18,.24,1.62,P)
        p.box(s*(wide/2.+.02),-deep/2.,1.45,.14,deep,.34,P)
    p.box(0.,-deep/2.-.02,1.66,wide+.36,deep+.2,.1,T)
    p.box(0.,-deep/2.,1.74,wide+.2,deep+.06,.08,'Dome tile')
    for i in range(12):
        p.tube(((i/11.-.5)*(wide+.1),-deep-.02,1.76),((i/11.-.5)*(wide+.1),-deep-.02,1.96),.022,'Marble',n=4)
    p.box(0.,-deep-.02,1.98,wide+.2,.07,.05,'Marble')
    # South door with two windows, framed in marble.
    s = g.child(0.,-side)
    for x,w,h in ((-.82,.4,.98),(0.,.62,1.3),(.82,.4,.98)):
        opening(s.child(x,0.,.02 if x == 0. else .42),w,h if x == 0. else h-.12,'Door brown' if x == 0. else panes[3],T,.08,.06,10)
    s.box(0.,-.05,1.52,.98,.16,.07,'Marble')
    # Apses on the east side.
    e = g.child(east,0.)
    for d,q,h in ((0.,1.05,2.9),(-1.3,.55,2.2),(1.3,.55,2.2)):
        c = e.child(0.,d)
        turned(c,[(q,0.),(q,h),(q+.06,h+.04),(q+.06,h+.12)],P,14)
        turned(c,[(q+.02,h+.1),(q*.86,h+.42*q),(q*.5,h+.72*q),(0.,h+.84*q)],'Dome tile',14)
    for x,d,z,watts,toward in ((-8.2,-1.5,.2,34.,(-4.9,-1.,2.7)), (-8.2,1.7,.2,34.,(-4.9,1.4,2.7)), (-1.7,-7.7,.2,30.,(-1.1,-4.3,2.7)), (2.1,-7.5,.2,30.,(1.2,-4.3,2.7)),
                                (-5.7,-5.7,.2,26.,(-3.2,-3.2,2.5)), (5.6,-5.6,.2,16.,(3.4,-3.4,2.2)), (-3.5,-.9,5.4,13.,(-1.,-.4,7.6)), (-.7,-3.5,5.4,13.,(-.3,-1.,7.6)), (2.9,-2.7,5.3,10.,(.9,-.8,7.4))):
        g.light('Άγιος Ανδρέας • προβολείς',(x,d,z),watts,.25,'ffd3a0',toward)


# --- Planting --------------------------------------------------------------------------------

def palm(f, h, rng, near=True):
    """A date palm. Feathered fronds close by, folded ones farther off."""
    lean, r = rng.uniform(-.04,.04)*h, .044*h**.6
    f.tube((0.,0.,-.03),(lean*.4,0.,h*.5),r*1.2,'Palm trunk',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Palm trunk',r*.95,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • φοίνικες' if near else 'Crown clusters • φοίνικες μακριά')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.7,r*1.7,r*1.9,'Palm 1',rng,n=6)
    count, steps = (24,6) if near else (15,4)
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .6*h**.5*rng.uniform(.86,1.12)*(1.-.2*y)
        mat = 'Palm %d'%min(6,int(1.1+3.5*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a), q*sin(a), length*((.5+.78*y)*t-(1.18-.55*y)*t*t)
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.075 if near else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                b, c = (q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v), (p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u)
                crown.face([p,q,b,c][::s],mat)
                if near and j:
                    leaf(crown,p,length*(.31-.024*j),length*.048,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def tree(f, family, h, r, rng, count=6, flat=.7, label='Crown clusters • δέντρα', trunk=.62, tones=(2,4)):
    """A broadleaf crown of a few sprays around a short trunk."""
    f.tube((0.,0.,-.03),(.03*h,0.,h*trunk),.045*h**.7,'Bark',.03*h**.7,n=6)
    crown = f.child(name=label)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.6*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.32-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,'%s %d'%(family,rng.randint(*tones)),rng,n=6)
    crown.finish_crown(first)


def orange_tree(f, h, rng):
    """A clipped bitter orange, with fruit."""
    f.tube((0.,0.,-.02),(0.,0.,h*.5),.035,'Bark',n=5)
    crown = f.child(name='Crown clusters • νεραντζιές')
    first = len(crown.parts.faces)
    for i in range(3):
        a, s = 2.1*i+rng.random(), h*rng.uniform(.25,.31)
        crown.spray(.1*h*cos(a),.1*h*sin(a),h*(.66+.05*(i%2)),s,s,s*.92,'Citrus %d'%rng.randint(2,3),rng,n=6)
    for i in range(7):
        a, z = 2.4*i+rng.random(), rng.uniform(-.55,.6)
        crown.lump(.3*h*cos(a)*sqrt(1.-z*z),.3*h*sin(a)*sqrt(1.-z*z),h*(.68+.26*z),.034,.034,.034,'Orange',n=4,bands=2)
    crown.finish_crown(first)


def pine(f, h, rng):
    """An Aleppo pine with an open, wind-blown crown."""
    lean = rng.uniform(-.12,.12)*h
    f.tube((0.,0.,-.05),(lean*.5,0.,.4*h),.035*h**.8,'Bark',.026*h**.8,n=6)
    f.tube((lean*.5,0.,.4*h),(lean,0.,.8*h),.026*h**.8,'Bark',.012*h**.8,n=5)
    crown = f.child(name='Pinus pinea • κάστρο')
    first = len(crown.parts.faces)
    for i in range(5):
        a, z = 2.4*i+rng.random(), .54+.1*i
        s = h*(.29-.032*i)
        crown.spray(lean*z+.17*h*cos(a)*(1.-.17*i),.17*h*sin(a)*(1.-.17*i),h*z,s,s,.5*s,'Pine %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


def cypress(f, h, rng):
    f.tube((0.,0.,-.03),(0.,0.,.2*h),.03*h**.7,'Bark',n=5)
    crown = f.child(name='Crown clusters • κυπαρίσσια')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5.
        r = .115*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Cypress %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first)


def shrub(f, r, rng, bloom=None):
    """A garden bush, in flower if bloom names a colour."""
    g = f.child(name='Terrace flowers • κήποι')
    family, tone = rng.choice((('Citrus',3),('Citrus',4),('Pine',4),('Olive',2)))
    g.spray(0.,0.,.55*r,r,r,.75*r,f'{family} {tone}',rng,n=5)
    if bloom is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(.72*r*cos(a),.72*r*sin(a),r*rng.uniform(.8,1.5),.27*r,.27*r,.25*r,f'Bloom {bloom}',rng,n=5,bands=2)


def bougainvillea(f, w, h, rng):
    """A curtain of blossom against a wall or over a parapet."""
    g = f.child(name='Bougainvillea • μπουκαμβίλιες')
    shades = [f'Bloom {i}' for i in range(3)]
    for i in range(max(2,round(3.2*w*h/.3))):
        g.spray(rng.uniform(-.45,.45)*w,-.05,h*rng.uniform(.15,.95),.16,.12,.17,rng.choice(shades),rng,n=5,shades=shades)


def pot(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,'Terracotta',r,n=7)
    f.child(name='Terrace flowers • γλάστρες').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Citrus 3','Citrus 4','Olive 3','Bloom 0','Bloom 2','Citrus 2')),rng,n=6,bands=3)


# --- People and street furniture -------------------------------------------------------------

shirts = ('White','White','Blue','Red','Yellow','Pale blue','Green','Pink','Lilac','Navy','Orange','Teal','Straw')


def person(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    legs, step = rng.choice(('Navy','Navy','Straw','Door brown','Zinc','Black')), rng.uniform(.02,.1)*h
    shirt = rng.choice(shirts)
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,'Skin',n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,shirt,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,'Skin',n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Hair','Hair','Timber','Straw','White')),.045*h,n=6)


def people(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2.*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            person(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def lantern_post(f, h=1., globes=2, power=None, tone='ffc27c'):
    """A cast-iron street lamp with milk-glass globes. Only a few of them carry a light source."""
    turned(f,[(.085*h,0.),(.085*h,.05*h),(.05*h,.08*h),(.022*h,.24*h),(.016*h,.8*h)],'Iron',6)
    reach = .15*h if globes == 2 else 0.
    for s in ((-1,1) if globes == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*reach,0.,.82*h)],.012*h,'Iron',n=4)
        f.tube((s*reach,0.,.8*h),(s*reach,0.,.85*h),.02*h,'Iron',.045*h,n=6)
        f.lump(s*reach,0.,.92*h,.068*h,.068*h,.078*h,'Lamp glass',n=7)
    if power:
        f.light('Φανάρι',(0.,-.02,.8*h),power*h*h,.12*h,tone)


def bench(f, w=.55):
    f.box(0.,0.,.12,w,.17,.035,'Timber')
    f.box(0.,.09,.22,w,.025,.1,'Timber')
    for s in (-1,1):
        f.box(s*w*.38,0.,.055,.03,.15,.11,'Iron')


def parasol(f, r, cloth, h=.55, table=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Timber',n=4)
    for i in range(8):
        a, b = 2.*pi*i/8, 2.*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 or cloth in ('White','Straw') else 'White')
    if table:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Steel',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Timber')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Timber')


def awning(g, u, z, w, tone, out=.3, drop=.15):
    """A striped canvas awning, wound out over a shop or a balcony."""
    n = max(3,round(w/.1)) if tone not in ('White','Straw') else 1
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        mat = tone if i%2 == 0 else 'White'
        g.face([(a,-out,z-drop),(b,-out,z-drop),(b,-.015,z),(a,-.015,z)],mat)
        g.face([(a,-out,z-drop-.055),(b,-out,z-drop-.055),(b,-out,z-drop),(a,-out,z-drop)],mat)


def kiosk(f, rng):
    """A periptero: newspapers and drinks under a wide awning on every corner of a Greek town."""
    f.box(0.,0.,.4,.62,.5,.8,'Pale blue')
    f.box(0.,0.,.52,.66,.54,.3,'Shop light')
    f.box(0.,0.,.85,1.05,.92,.06,'White')
    f.box(0.,-.02,.93,.9,.05,.14,'Yellow')
    for turn in (0.,90.,180.,270.):
        awning(f.child(0.,0.,0.,turn).child(0.,-.44),0.,.84,1.,'Green',.26,.1)
    for s in (-1,1):
        f.box(s*.5,-.32,.24,.2,.2,.48,'White')
        f.box(s*.5,-.425,.26,.15,.01,.36,'Red')
    for i in range(6):
        f.box(-.3+.12*i,-.33,.14,.1,.12,.26,rng.choice(shirts))


# --- Traffic ---------------------------------------------------------------------------------

paints = ('f2f1ec','f2f1ec','dfe2e4','b9bfc4','c03a2e','2f62a0','31353c','e8b23b','8d9aa3','4f7f72')


def car(label, x, d, z, heading, rng, l=.86, paint=None, taxi=False):
    saloon(label,x,d,z,l,radians(heading),paint or rng.choice(paints),taxi=taxi)


def scooter(f, tone):
    """A parked scooter, front towards +x."""
    for x in (-.11,.125):
        f.tube((x,-.018,.045),(x,.018,.045),.045,'Rubber',n=8)
    f.prism([(-.155,.07),(-.03,.06),(0.,.045),(.07,.045),(.11,.1),(.13,.2),(.105,.2),(.06,.078),(0.,.078),(-.02,.13),(-.155,.14)],-.026,.052,tone)
    f.box(-.085,0.,.15,.14,.05,.025,'Black')
    f.tube((.112,-.055,.215),(.112,.055,.215),.008,'Black',n=4)


def bus(f, l, tone='Blue'):
    """A town bus, front towards +x."""
    f.box(0.,0.,.19*l,l,.24*l,.24*l,tone)
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,panes[4])
    for i in range(6):
        f.box((i/5.-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,tone)
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'White')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Rubber',n=8)


# --- The seafront ----------------------------------------------------------------------------

def ribbon(name, route, d0, d1, left, right, z, mat, step=.8):
    """A strip of paving between two offsets of a route, from one depth to another."""
    f = Frame(name)
    s0, s1 = route.station(d0), route.station(d1)
    n = max(1,round((s1-s0)/step))
    a, b = [[(*route.at(s0+(s1-s0)*i/n,o),z) for i in range(n+1)] for o in (left,right)]
    for i in range(n):
        f.face([a[i],b[i],b[i+1],a[i+1]],mat)


promenade, bed, lanes, track, kerb = (0.,1.55), (1.55,2.1), (2.1,3.75), (4.02,4.86), 5.3      # offsets from the edge of the quay


def seafront(rng):
    """Akti Dymaion: a promenade under date palms, two lanes of traffic and the metre-gauge line to Rio."""
    wall = Frame('Προκυμαία')
    n = round(quay.length/.7)
    points = [quay.at(quay.length*i/n) for i in range(n+1)]
    for a,b in zip(points,points[1:]):
        wall.face([(*b,sea-.7),(*a,sea-.7),(*a,.05),(*b,.05)],'Quay stone')
    ribbon('Quay coping',quay,-74.,33.,0.,.3,.05,'Quay stone',.7)
    ribbon('Quay coping',quay,-74.,15.,.3,promenade[1],.03,'Paving rose')
    ribbon('Road bed',quay,-74.,15.,*bed,.035,'Lawn')
    ribbon('Road bed',quay,-74.,15.,*lanes,.02,'Asphalt')
    ribbon('Road bed',quay,-74.,15.,lanes[1],track[0],.035,'Lawn')
    ribbon('Road bed',quay,-74.,15.,*track,.03,'Ballast')
    ribbon('Road bed',quay,-74.,15.,track[1],kerb,.035,'Paving')
    ribbon('Road bed',quay,15.,33.,.8,1.9,.02,'Asphalt')
    ribbon('Road bed',quay,15.,33.,1.9,2.3,.03,'Paving')
    line = Frame('Γραμμή Πάτρα–Ρίο')
    s0, s1 = quay.station(-58.), quay.station(14.)
    middle, n = .5*(track[0]+track[1]), round((s1-s0)/.24)
    for i in range(n):
        s = s0+(s1-s0)*i/n
        x, d = quay.at(s,middle)
        slab(line.child(x,d,.042,quay.turn(s)),0.,0.,0.,.09,.5,'Concrete')
    for side in (-.15,.15):
        rails = [quay.at(s0+(s1-s0)*i/90.,middle+side) for i in range(91)]
        for a,b in zip(rails,rails[1:]):
            line.beam((*a,.06),(*b,.06),.035,.03,'Rail steel')
    marks = Frame('Διαγράμμιση')
    s = s0
    while s < s1:
        quad = [quay.at(s,2.9),quay.at(s,2.95),quay.at(s+.55,2.95),quay.at(s+.55,2.9)]
        marks.face([(*p,.028) for p in quad],'Road paint')
        s += 1.25
    for d in (-37.5,-15.2,-6.6):
        s = quay.station(d)
        for i in range(8):
            o = lanes[0]+.12+i*.2
            marks.face([(*quay.at(t,u),.03) for t,u in ((s,o),(s,o+.1),(s+.6,o+.1),(s+.6,o))],'Road paint')
    trees, posts = Frame('Φοίνικες παραλίας'), Frame('Φανάρια παραλίας')
    s = quay.station(-57.)
    i = 0
    while s < quay.station(13.):
        for o in (.5*(bed[0]+bed[1]),3.88):
            x, d = quay.at(s+(o > 3.)*1.1,o)
            if in_frame(x,d,1.):
                palm(trees.child(x,d,.03),rng.uniform(1.35,1.85)*(1. if d < -8. else .88),rng)
        x, d = quay.at(s+1.15,.34)
        if in_frame(x,d,1.) and i%2 == 0:
            lantern_post(posts.child(x,d,.04,quay.turn(s)-90.),.98,2,9. if i%4 == 0 and d < 9. else None)
        x, d = quay.at(s+.4,1.32)
        if in_frame(x,d,.5) and i%2:
            bench(posts.child(x,d,.04,quay.turn(s)+90.))
        for k in range(2):
            x, d = quay.at(s+.55+.8*k,bed[0]+.27)
            if in_frame(x,d,.3):
                shrub(trees.child(x,d,.03),rng.uniform(.13,.19),rng,rng.choice((0,1,2,3,None)))
        s += 2.35
        i += 1
    spots = []
    for _ in range(64):
        s = rng.uniform(quay.station(-52.),quay.station(12.))
        x, d = quay.at(s,rng.uniform(.45,1.35))
        if in_frame(x,d,.3):
            spots.append((x,d,.04,rng.choice((1,1,2,2,3))))
    people('Περίπατος',spots,rng)
    # Traffic keeps to the right.
    s, k = quay.station(-56.)+.6, 0
    while s < quay.station(11.):
        for o,back in ((3.36,0.),(2.5,180.)):
            t = s+rng.uniform(-.5,.5)+(back > 0.)*1.1
            x, d = quay.at(t,o)
            if rng.random() < .62 and in_frame(x,d,.3,.5) and not -39. < d < -36.4 and not -16.6 < d < -14.:
                k += 1
                car('Παραλία • αυτοκίνητο %02d'%k,x,d,.025,quay.turn(t)+back,rng,rng.uniform(.8,.92),taxi=rng.random() < .16,paint=None)
        s += rng.uniform(2.,3.4)
    s = quay.station(-28.5)
    bus(Frame('Αστικό λεωφορείο',*quay.at(s,3.36),.025,quay.turn(s)),2.1)


def railcar(f, l, front=0):
    """One half of a light railcar for the suburban line, nose towards +x where front is 1."""
    w, floor = .5, .1
    outline = [(-l/2.,floor),(l/2.,floor),(l/2.+front*.1,.26),(l/2.+front*.02,.5),(l/2.-front*.12,.66),(-l/2.,.66)]
    if front < 0:
        outline = [(-l/2.,floor),(l/2.,floor),(l/2.,.66),(-l/2.+.12,.66),(-l/2.-.02,.5),(-l/2.-.1,.26)]
    f.prism(outline,-w/2.,w,'White')
    for s in (-1,1):
        f.box(0.,s*w/2.,.44,l*.96,.02,.17,panes[1])
        f.box(0.,s*w/2.,.22,l,.018,.075,'Blue')
        f.box(0.,s*w/2.,.29,l,.016,.02,'Red')
        n = round(l/.42)
        for i in range(n+1):
            f.box((i/n-.5)*l*.94,s*w/2.,.44,.03,.026,.18,'White')
        for x in (-.24*l,.24*l):
            f.box(x,s*w/2.,.36,.2,.026,.44,'Red')
            f.box(x,s*w/2.,.43,.15,.032,.2,panes[2])
    f.box(0.,0.,.7,l*.5,.3,.08,'Zinc')
    if front:
        x = front*(l/2.+.035)
        f.shape([(x,-.2,.32),(x,.2,.32),(x-front*.06,.2,.55),(x-front*.06,-.2,.55)],[(0,1,2,3)[::front]],panes[0])
        for s in (-1,1):
            f.box(front*(l/2.+.09),s*.16,.24,.02,.06,.04,'Bulb' if front > 0 else 'Red light')
    for x in (-.32*l,.32*l):
        f.box(x,0.,.08,.5,.38,.09,'Rubber')


def train(d):
    """The suburban railcar on its way from Agios Andreas to Rio."""
    s = quay.station(d)
    middle = .5*(track[0]+track[1])
    for i,(l,front) in enumerate(((1.95,-1),(.72,0),(1.95,1))):
        at = s+(-1.42,0.,1.42)[i]
        railcar(Frame('Προαστιακός',*quay.at(at,middle),.05,quay.turn(at)),l,front)


# --- Boats -----------------------------------------------------------------------------------

def hull(f, l, w, h, mat, deck='Deck', keel=None, bow=.16, stern=.82, n=9, sheer=.35):
    """A lofted hull along x with its bow at +l/2, the waterline at zero."""
    points, faces = [], []
    for i in range(n+1):
        t = i/n
        full = stern+(1.-stern)*sin(min(1.,t/.45)*pi/2.) if t < .45 else cos((t-.45)/.55*pi/2.)**.72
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


def caique(f, l, tone, rng):
    """A painted wooden fishing boat."""
    w = .34*l
    hull(f,l,w,.17*l,tone,'Deck','Hull red',.12,.6,9,.9)
    f.box(-.12*l,0.,.26*l,.24*l,.2*l,.2*l,'White')
    f.box(-.11*l,0.,.29*l,.25*l,.21*l,.07*l,panes[0])
    f.box(-.12*l,0.,.37*l,.29*l,.25*l,.025*l,rng.choice((tone,'Blue','White')))
    f.tube((.12*l,0.,.15*l),(.12*l,0.,.72*l),.014*l,'Timber',n=5)
    f.line([(.12*l,0.,.7*l),(.55*l,0.,.27*l)],.004*l,'Iron',n=3)
    f.line([(.12*l,0.,.7*l),(-.44*l,0.,.22*l)],.004*l,'Iron',n=3)
    for i in range(3):
        f.lump(.3*l-.07*l*i,.06*l*(-1)**i,.2*l,.05*l,.05*l,.035*l,rng.choice(('Yellow','Orange','Straw')),n=6,bands=2)


def yacht(f, l, rng, sails=True, tone='White'):
    hull(f,l,.29*l,.11*l,tone,'Deck','Navy',.1,.7,9,.35)
    f.shape([(-.2*l,-.075*l,.115*l),(.16*l,-.055*l,.12*l),(.16*l,.055*l,.12*l),(-.2*l,.075*l,.115*l),(-.18*l,-.06*l,.175*l),(.08*l,-.04*l,.165*l),(.08*l,.04*l,.165*l),(-.18*l,.06*l,.175*l)],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'White')
    f.box(-.05*l,-.058*l,.147*l,.18*l,.012*l,.022*l,panes[0])
    top = 1.18*l
    f.tube((.06*l,0.,.12*l),(.06*l,0.,top),.011*l,'Steel',.007*l,n=5)
    f.tube((.06*l,0.,.24*l),(-.38*l,0.,.23*l),.009*l,'Steel',n=5)
    f.line([(.06*l,0.,top),(.5*l,0.,.14*l)],.003*l,'Steel',n=3)
    f.line([(.06*l,0.,top),(-.48*l,0.,.13*l)],.003*l,'Steel',n=3)
    if not sails:
        f.tube((.02*l,0.,.265*l),(-.36*l,0.,.255*l),.022*l,rng.choice(('Blue','Navy','Sailcloth')),n=6)
        return
    n = 5
    side = rng.choice((-1,1))
    main = [[(.05*l-(.41*l*(1.-j/n)**1.1+.02*l)*i/3.,side*.09*l*sin(pi*i/3.*.8)*(1.-.6*j/n),.27*l+(top-.3*l)*j/n) for i in range(4)] for j in range(n+1)]
    jib = [[(.47*l-(.41*l*j/n)-(.36*l*(1.-j/n))*i/3.,side*.08*l*sin(pi*i/3.*.9)*(1.-.7*j/n),.17*l+(top*.8-.17*l)*j/n) for i in range(4)] for j in range(n+1)]
    stripe = rng.choice(('Red','Blue','Teal','Sailcloth','Sailcloth'))
    for sheet in (main,jib):
        for j in range(n):
            for i in range(3):
                quad = [sheet[j][i],sheet[j][i+1],sheet[j+1][i+1],sheet[j+1][i]]
                f.face(quad,stripe if sheet is main and j == 1 else 'Sailcloth')


def ferry(f, l=6.6):
    """An Adriatic ferry bound for Italy: white decks, a blue band and twin funnels."""
    w = .17*l
    hull(f,l,w,.115*l,'White','Green',None,.07,.94,12,.25)
    f.box(-.04*l,0.,.012*l,.86*l,w*.985,.05*l,'Navy')
    for s in (-1,1):
        f.box(-.06*l,s*w*.492,.085*l,.8*l,.01*l,.012*l,'Blue')
        for i in range(24):
            f.box((-.42+.032*i)*l,s*w*.497,.064*l,.012*l,.008*l,.011*l,panes[(0,3,2,4)[i*7%4]])
    levels = ((-.45,.3,.92,.115,.043),(-.43,.27,.9,.158,.037),(-.41,.235,.86,.195,.037),(-.1,.205,.8,.232,.034))
    for k,(a,b,width,z,h) in enumerate(levels):
        x, q = (a+b)*.5*l, (b-a)*l
        f.shape([(a*l,-w/2.*width,z*l),(b*l,-w/2.*width,z*l),(b*l,w/2.*width,z*l),(a*l,w/2.*width,z*l),
                 (a*l,-w/2.*width,(z+h)*l),((b-.018)*l,-w/2.*width,(z+h)*l),((b-.018)*l,w/2.*width,(z+h)*l),(a*l,w/2.*width,(z+h)*l)],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'White')
        f.box(x,0.,(z+h)*l,q*1.01,w*width*1.04,.005*l,'White')
        m = round(q/(.021*l))
        for s in (-1,1):
            f.box(x-.01*l,s*w/2.*width,(z+.55*h)*l,q*.93,.006*l,.36*h*l,panes[1])
            for i in range(m):
                if (i*5+k)%3:
                    f.box(x+q*.9*((i+.5)/m-.5),s*(w/2.*width+.002*l),(z+.55*h)*l,.011*l,.008*l,.3*h*l,panes[(3,4,5,2)[(i*3+k)%4]])
        f.shape([((b-.002)*l,-w*.4*width,(z+.35*h)*l),((b-.002)*l,w*.4*width,(z+.35*h)*l),((b-.013)*l,w*.4*width,(z+.8*h)*l),((b-.013)*l,-w*.4*width,(z+.8*h)*l)],[(0,1,2,3)],panes[0])
    # Bridge, lifeboats, funnels and mast.
    f.box(.17*l,0.,.282*l,.07*l,w*.98,.026*l,'White')
    f.box(.19*l,0.,.284*l,.035*l,w*.985,.014*l,panes[0])
    for s in (-1,1):
        for i in range(4):
            g = f.child((-.3+.1*i)*l,s*w*.47,.208*l)
            g.lump(0.,0.,0.,.03*l,.011*l,.012*l,'Orange',n=7,bands=3)
        g = f.child(-.27*l,s*w*.25,.232*l)
        g.shape([(x+(.012*l if z else 0.),y,z) for z in (0.,.095*l) for x,y in ((-.045*l,-.02*l),(.03*l,-.02*l),(.03*l,.02*l),(-.045*l,.02*l))],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Blue')
        g.box(-.0025*l,0.,.062*l,.078*l,.043*l,.02*l,'White')
        g.box(.005*l,0.,.098*l,.06*l,.032*l,.012*l,'Black')
    f.tube((.13*l,0.,.29*l),(.12*l,0.,.375*l),.008*l,'White',.004*l,n=5)
    f.box(.125*l,0.,.34*l,.008*l,.06*l,.006*l,'White')
    f.lump(.06*l,0.,.285*l,.016*l,.016*l,.018*l,'White',n=8)
    f.box(-.33*l,0.,.236*l,.08*l,.5*w,.004*l,'Pale blue')
    f.box(-.492*l,0.,.075*l,.012*l,.74*w,.07*l,'Steel')


def rio_ferry(f, l, tone):
    """An open double-ended ferry of the kind that still crosses below the bridge."""
    hull(f,l,.27*l,.07*l,tone,'Green',None,.02,.9,8,.1)
    for s in (-1,1):
        f.box(0.,s*.115*l,.13*l,.52*l,.04*l,.09*l,'White')
        f.box(0.,s*.137*l,.14*l,.46*l,.006*l,.03*l,panes[3])
        f.shape([(s*.5*l,-.09*l,.07*l),(s*.5*l,.09*l,.07*l),(s*.6*l,.09*l,.16*l),(s*.6*l,-.09*l,.16*l)],[(0,1,2,3)[::s]],'Steel')
    f.box(0.,0.,.2*l,.2*l,.29*l,.045*l,'White')
    f.box(0.,0.,.235*l,.11*l,.2*l,.04*l,'White')
    f.box(0.,0.,.24*l,.114*l,.204*l,.018*l,panes[0])
    f.tube((-.07*l,0.,.22*l),(-.07*l,0.,.33*l),.012*l,'Yellow',n=6)
    for i in range(4):
        f.box((-.2+.13*i)*l,.02*l*(-1)**i,.095*l,.075*l,.04*l,.035*l,('Red','White','Blue','Yellow')[i])


# --- Harbour ---------------------------------------------------------------------------------

def faros(x, d):
    """The stone lighthouse that Patras built again at the edge of the water."""
    f = Frame('Φάρος',x,d,.065)
    turned(f,[(.66,0.),(.66,.12)],'Quay stone',8)
    turned(f,[(.55,.12),(.55,.6),(.6,.62),(.6,.69),(.54,.7)],'Cathedral ashlar',8)
    for i in range(8):
        a = 2.*pi*i/8.
        g = f.child(.55*cos(pi/8)*sin(a),-.55*cos(pi/8)*cos(a),.14,degrees(a))
        if facing(g) > -.1:
            opening(g,.2,.36,panes[(3,1,5)[i%3]] if i else 'Door brown','Moulding',.03,.02,6)
    turned(f,[(.3,.69),(.285,.8),(.215,2.42),(.24,2.48),(.31,2.54),(.31,2.6)],'Cathedral ashlar',20)
    for z,a in ((1.05,.3),(1.55,-.5),(2.05,.3)):
        g = f.child(.262*sin(a),-.262*cos(a),z,degrees(a))
        opening(g.child(0.,.02),.09,.2,'Recess','Moulding',.025,.03,6)
    for i in range(12):
        a = 2.*pi*i/12.
        f.tube((.29*cos(a),.29*sin(a),2.6),(.29*cos(a),.29*sin(a),2.74),.008,'White',n=3)
    for z in (2.67,2.74):
        f.line([(.29*cos(2.*pi*i/16.),.29*sin(2.*pi*i/16.),z) for i in range(17)],.008,'White',n=3)
    turned(f,[(.17,2.6),(.17,2.7),(.155,2.71)],'White',10)
    turned(f,[(.13,2.7),(.13,2.94)],'Bulb',10)
    for i in range(10):
        a = 2.*pi*(i+.5)/10.
        f.tube((.145*cos(a),.145*sin(a),2.7),(.145*cos(a),.145*sin(a),2.95),.009,'Green',n=3)
    turned(f,[(.19,2.94),(.19,2.97),(.14,3.06),(.05,3.13),(.03,3.2),(0.,3.22)],'Green',12)
    f.light('Φάρος',(0.,-.5,2.9),30.,.12,'ffd79a',(0.,-3.,.6))


def mole(name, points, width, top, coping='Quay stone', paved='Paving'):
    """A quay that runs out into the water, with a round head."""
    route = Route(points) if len(points) > 2 else Route([points[0],((points[0][0]+points[1][0])/2.,(points[0][1]+points[1][1])/2.),points[1]])
    n = max(4,round(route.length/.6))
    rim = [route.at(route.length*i/n,-width/2.) for i in range(n+1)]
    x, d = route.at(route.length)
    a = radians(route.turn(route.length))
    rim += [(x+width/2.*cos(a+pi/2.-pi*i/8.),d+width/2.*sin(a+pi/2.-pi*i/8.)) for i in range(1,8)]
    rim += [route.at(route.length*(1.-i/n),width/2.) for i in range(n+1)]
    f, w = Frame('Quay coping'), Frame(name)
    for (p,q) in zip(rim,rim[1:]):
        w.face([(*p,sea-.7),(*q,sea-.7),(*q,top),(*p,top)][::-1],coping)
    for i in range(n):
        s, t = route.length*i/n, route.length*(i+1)/n
        for u,v,m,z in ((-width/2.,-width/2.+.14,coping,0.),(-width/2.+.14,width/2.-.14,paved,-.005),(width/2.-.14,width/2.,coping,0.)):
            f.face([(*route.at(s,u),top+z),(*route.at(s,v),top+z),(*route.at(t,v),top+z),(*route.at(t,u),top+z)],m)
    f.face([(*p,top) for p in rim[n:n+9]][::-1],paved)
    return route


def harbour(rng):
    """Lighthouse, the pier of Saint Nicholas with its evening strollers, boats at the quay and out in the gulf."""
    jetty = mole('Μώλος του φάρου',[(-6.45,1.4),(-7.9,1.7),(-9.1,2.1)],1.5,.065)
    faros(-8.95,2.05)
    pier = mole('Μώλος Αγίου Νικολάου',[(-5.75,11.35),(-9.4,12.7),(-13.8,15.3)],1.25,.07)
    posts, spots = Frame('Φανάρια του μώλου'), []
    for i in range(9):
        s = 1.1+i*(pier.length-1.6)/8.
        x, d = pier.at(s,(-.42,.42)[i%2])
        lantern_post(posts.child(x,d,.07),.8,1,6. if i in (1,4,7) else None)
        if i%2:
            bench(posts.child(*pier.at(s+.5,-.36),.07,pier.turn(s)),.45)
    for _ in range(26):
        spots.append((*pier.at(rng.uniform(.6,pier.length),rng.uniform(-.38,.38)),.07,rng.choice((1,2,2,3))))
    for _ in range(5):
        spots.append((*jetty.at(rng.uniform(.5,1.6),rng.uniform(-.5,.5)),.065,rng.choice((1,2,2))))
    people('Βόλτα στον μώλο',spots,rng,.31)
    x, d = pier.at(pier.length+.12)
    g = Frame('Φανός του μώλου',x,d,.07)
    turned(g,[(.2,0.),(.18,.06),(.1,.1),(.075,.75),(.13,.78),(.13,.82)],'White',8)
    turned(g,[(.07,.82),(.07,.95),(.1,.96),(0.,1.05)],'Red',8)
    g.lump(0.,-.03,.89,.075,.075,.06,'Red light',n=6)
    # The ferry has just left its berth.
    h = 166.
    ferry(Frame('Πλοίο για Ανκόνα',-7.1,19.7,sea,h),5.9)
    wake(-7.1+2.8*cos(radians(h-180.)),19.7+2.8*sin(radians(h-180.)),h,4.4,1.,.85)
    for i,(x,d,l,h,tone) in enumerate(((-13.6,27.6,1.25,12.,'Blue'),(-11.8,24.8,1.35,196.,'Green'),(-4.4,25.6,1.15,150.,'Red'))):
        rio_ferry(Frame('Φέρι Ρίου %d'%i,x,d,sea,h),l,tone)
        wake(x-.5*l*cos(radians(h)),d-.5*l*sin(radians(h)),h,2.,.36,.7)
    # Fishing boats and yachts along the quay.
    tones = ('Blue','White','Pale blue','Red','Teal','Yellow','White','Navy')
    for i,d in enumerate((-33.,-30.8,-28.9,-24.6,-22.9,-20.6,-13.6,-11.9,-9.7,-4.2,-2.4,4.6,5.9,7.3,8.7)):
        s = quay.station(d)
        l = rng.uniform(1.15,1.5)
        x, y = quay.at(s,-.3-l*.52)
        g = Frame('Καΐκια',x,y,sea+.02,quay.turn(s)+90.+rng.uniform(-9.,9.))
        caique(g,l,tones[i%8],rng) if i%4 != 2 or d > 0. else yacht(g,l*1.12,rng,False)
    for x,d,l,h in ((-14.2,-9.4,2.1,38.),(-17.8,-2.6,1.9,24.),(-12.2,-1.2,1.7,57.),(-19.6,7.4,1.7,20.),(-15.4,5.2,1.5,205.),(-18.2,17.4,1.35,30.),(-12.6,9.2,1.35,32.),(-16.4,-17.6,2.1,48.),(-20.2,22.4,1.1,200.)):
        g = Frame('Ιστιοφόρα',x,d,sea,h)
        yacht(g,l,rng,True,rng.choice(('White','White','Navy','Red')))
        wake(x-.48*l*cos(radians(h)),d-.48*l*sin(radians(h)),h,1.1,.3,.45)
    for x,d,l,h,tone in ((-13.2,-21.6,1.5,75.,'Blue'),(-19.4,-10.4,1.4,160.,'Red'),(-20.4,1.6,1.3,20.,'White')):
        caique(Frame('Καΐκια',x,d,sea+.02,h),l,tone,rng)
        wake(x-.45*l*cos(radians(h)),d-.45*l*sin(radians(h)),h,1.7,.4,.6)


def old_harbour(rng):
    """The quay north of the pier: planes and palms, the harbour office, parked cars."""
    f, posts = Frame('Παλιό λιμάνι'), Frame('Φανάρια παραλίας')
    s, i = quay.station(15.4), 0
    while s < quay.station(32.):
        x, d = quay.at(s,.52)
        k = 1.-.012*(d-15.)
        if i%3 == 2:
            lantern_post(posts.child(x,d,.03,quay.turn(s)-90.),.78*k,1,6. if i%6 == 2 else None)
        else:
            palm(f.child(x,d,.0),rng.uniform(.95,1.25)*k,rng,False)
        if rng.random() < .55:
            t = s+.4
            car('Λιμάνι • αυτοκίνητο %02d'%i,*quay.at(t,1.62 if i%2 else 1.12),.025,quay.turn(t)+(0. if i%2 else 180.),rng,.72*k)
        s += 1.02
        i += 1
    s = quay.station(17.6)
    g = Frame('Λιμεναρχείο',*quay.at(s,2.7),.0,quay.turn(s)-90.)
    g.box(0.,0.,.36,.9,2.3,.72,'Wall white')
    g.box(0.,0.,.75,1.02,2.42,.07,'Blue')
    for z in (.2,.52):
        for j in range(3):
            panel(g,-.28+.28*j,-1.156,z,.17,.2,pane(rng,.5))


# --- Plots -----------------------------------------------------------------------------------

def cut(loop, u, v, c):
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
    out = loop
    for u,v,c in sides(loop):
        out = cut(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def centre(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def inside(loop, x, d, margin=0.):
    return all(u*x+v*d-c >= margin for u,v,c in sides(loop))


def tidy(loop, least=.05):
    """Drop the short sides that cutting leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def split(loop, rng, gap=0.):
    """Cut a block across its longer side."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2.) > span(way):
        way += pi/2.
    u, v, size = cos(way), sin(way), span(way)
    x, d = centre(loop)
    c = x*u+d*v+rng.uniform(-.11,.11)*size
    return cut(loop,u,v,c-gap/2.), cut(loop,-u,-v,-c-gap/2.)


def plots(loop, rng, size):
    if len(loop) < 3:
        return []
    if area(loop) < size*rng.uniform(.75,1.45):
        return [loop]
    return [p for part in split(loop,rng) for p in plots(part,rng,size)]


# How tall the town is at every spot, so nothing is drawn where a nearer house hides it.
cell, map_x, map_d = .2, -40., -80.
heights = np.full((400,500),-9.)


def raise_map(loop, h):
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(399,int((v-map_x)/cell))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(499,int((v-map_d)/cell))) for v in (min(ds),max(ds))]
    x, d = map_x+cell*(np.arange(i0,i1+1)+.5)[:,None], map_d+cell*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = heights[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def roofline(x, d):
    i, j = int((x-map_x)/cell), int((d-map_d)/cell)
    return heights[i,j] if 0 <= i < 400 and 0 <= j < 500 else -9.


def seen(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+slack > roofline(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def square_on(a, b):
    """How squarely a wall from a to b looks at the camera."""
    u, v = lens.x-(a[0]+b[0])*.5, lens.d-(a[1]+b[1])*.5
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def wall_frame(f, a, b, z=0.):
    """A frame on one side of an outline, and the length of that side."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Houses ----------------------------------------------------------------------------------

storey_old, storey_new = .7, .62
walls_old = ('Wall ochre','Wall ochre','Wall cream','Wall cream','Wall honey','Wall honey','Wall rose','Wall rose','Wall terracotta','Wall white','Wall white','Wall sky','Wall sage')
walls_new = ('Wall white','Wall white','Wall cream','Wall cream','Wall dove','Wall honey','Wall rose','Wall ochre','Wall sky')
cloths = ('Green','Blue','Orange','Straw','Wine','White','Teal','Red')


def tall_window(g, u, z, w, h, rng, shutters, frame='Moulding', hood=True):
    """A French window or a sash in a moulded frame, with folding shutters."""
    g.box(u,-.008,z+h*.5,w+.1,.034,h+.1,frame)
    panel(g,u,-.028,z+h*.5,w,h,'White')
    glass = pane(rng)
    for s in (-1,1):
        panel(g,u+s*w*.235,-.031,z+h*.47,w*.4,h*.84,glass)
        if shutters and rng.random() < .85:
            g.box(u+s*(w*.72+.03),-.03,z+h*.5,w*.42,.022,h*.98,shutters)
    if hood:
        g.box(u,-.034,z+h+.075,w+.17,.075,.04,frame)


def iron_balcony(g, u, z, w, rng, deep=.22, plants=True):
    g.box(u,-deep*.5-.01,z-.025,w,deep+.04,.05,'Marble')
    for s in (-1,1):
        g.face([(u+s*(w*.5-.09)-.02,0.,z-.05),(u+s*(w*.5-.09)+.02,0.,z-.05),(u+s*(w*.5-.09)+.02,-deep*.8,z-.05),(u+s*(w*.5-.09)-.02,-deep*.8,z-.05)],'Marble')
        g.box(u+s*(w*.5-.09),-.07,z-.1,.04,.12,.1,'Marble')
    g.box(u,-deep,z+.23,w,.018,.018,'Iron')
    n = max(4,round(w/.075))
    for i in range(n+1):
        panel(g,u+w*(i/n-.5),-deep,z+.115,.011,.23,'Iron')
    for s in (-1,1):
        g.box(u+s*w*.5,-deep*.5,z+.23,.016,deep,.016,'Iron')
    if plants:
        h = g.child(name='Terrace flowers • μπαλκόνια')
        for i in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.42,.42),-deep-.01,z+.2,.065,.05,.065,rng.choice(('Citrus 4','Bloom 0','Bloom 1','Citrus 3','Bloom 3')),rng,n=5,bands=2)


def stoa(g, w, h, rng, deep=.44, trim='Moulding'):
    """A ground floor of round arches with a covered walk and lit shops behind it."""
    n = max(1,round(w/.74))
    step = w/n
    gap, rise = step*.72, step*.34
    for i in range(n):
        x = w*((i+.5)/n-.5)
        arcade(g,x,gap,h-rise-.16,rise,h,.13,trim,7)
        for s in (-1,1):
            g.box(x+s*(step+gap)/4.,.065,(h-rise-.16)*.5,(step-gap)/2.,.13,h-rise-.16,trim)
        g.box(x-step/2.,.05,h-rise-.17,(step-gap)+.05,.18,.045,'Moulding')
        k = rng.random()
        panel(g,x,deep-.012,h*.42,step*.72,h*.72,'Shop light' if k < .55 else rng.choice(('Door brown',panes[3],panes[4],'Glass')))
        if k > .8:
            g.box(x,deep-.03,h*.86,step*.7,.03,.1,rng.choice(('Red','Blue','Green','Yellow')))
    slab(g,0.,deep*.5,h-.02,w,deep,'Moulding')
    panel(g,0.,deep,h*.5,w,h,'Wall cream')
    slab(g,0.,deep*.5,.03,w,deep,'Marble')
    g.box(0.,-.03,h+.02,w,.07,.06,'Moulding')


def shopfront(g, u, z, w, rng, old):
    k = rng.random()
    if old and k < .4:
        opening(g.child(u,0.,z),.34,.56,rng.choice(('Door brown','Shutter green','Shutter brown',panes[3],panes[4])),'Moulding',.045,.03,6)
        return
    g.box(u,-.006,z+.27,w*.84,.034,.56,'Moulding')
    panel(g,u,-.026,z+.25,w*.72,.48,rng.choice(('Shop light','Shop light','Shop light',panes[4],'Glass','Door brown')))
    if rng.random() < .5:
        awning(g,u,z+.58,w*.95,rng.choice(cloths),.28,.12)


def old_front(g, w, foot, top, floors, rng, style, visible, arcaded, fine):
    """A neoclassical front: tall shuttered windows, marble balconies, a cornice."""
    trim, shutters = style
    s = (top-foot-.12)/floors
    bays = max(1,round(w/.66))
    if arcaded:
        stoa(g.child(0.,0.,foot),w,s*.98,rng)
    middle = (bays-1)/2.
    for j in range(floors):
        z = foot+s*j
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if not visible(u,z+.35):
                continue
            if j == 0:
                if not arcaded:
                    shopfront(g,u,z+.02,w/bays,rng,True)
                continue
            if fine and j == 1 and (abs(i-middle) < 1. or rng.random() < .22):
                tall_window(g,u,z+.05,.23,.47,rng,shutters)
                iron_balcony(g,u,z+.03,min(.62,w/bays*.94),rng,plants=rng.random() < .6)
            else:
                tall_window(g,u,z+.15,.22,.36,rng,shutters if fine else None,hood=fine)
        if j and fine:
            g.box(0.,-.014,z-.01,w,.04,.045,trim)
    if fine:
        for u in (-w/2.+.05,w/2.-.05):
            panel(g,u,-.012,foot+(top-foot)*.5+(s*.5 if arcaded else 0.),.1,top-foot-(s if arcaded else 0.),trim)
    g.box(0.,-.045,top-.04,w,.13,.07,trim)
    g.box(0.,-.025,top-.1,w,.08,.05,trim)
    if fine:
        n = int(w/.14)
        for i in range(n):
            g.box(w*((i+.5)/n-.5),-.06,top-.1,.045,.06,.045,trim)


def new_front(g, w, foot, top, floors, rng, style, visible, arcaded, fine):
    """A post-war front: balconies across every storey, blinds, awnings and potted plants."""
    trim, cloth, solid = style
    s = (top-foot-.1)/floors
    bays = max(1,round(w/.86))
    step = w/bays
    if arcaded:
        stoa(g.child(0.,0.,foot),w,s*.98,rng,trim=trim)
    for j in range(floors):
        z = foot+s*j
        if not visible(0.,z+.4) and not visible(-.3*w,z+.4) and not visible(.3*w,z+.4):
            continue
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if j == 0:
                if not arcaded:
                    shopfront(g,u,z+.02,step*.96,rng,False)
                continue
            wide = step*(.72 if (3*j+i)%4 else .48)
            panel(g,u,-.008,z+.3,wide+.06,.5,'White')
            panel(g,u,-.014,z+.3,wide,.44,pane(rng))
            panel(g,u,-.018,z+.3,.025,.44,'White')
            if rng.random() < .25:
                panel(g,u,-.02,z+.44,wide,.17,'Cement floor')
        if j == 0:
            continue
        g.box(0.,-.19,z-.02,w*.97,.38,.05,trim)
        if solid:
            g.box(0.,-.37,z+.12,w*.97,.025,.24,trim)
        else:
            g.box(0.,-.37,z+.23,w*.97,.018,.018,'Iron')
            n = round(w/.085)
            for i in range(n+1):
                panel(g,w*.97*(i/n-.5),-.37,z+.11,.011,.23,'Iron')
        for e in (-1,1):
            g.box(e*w*.485,-.19,z+.12,.02,.36,.24,trim)
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if rng.random() < .26:
                awning(g,u,z+s-.06,step*.92,cloth if rng.random() < .75 else rng.choice(cloths),.42,.2)
        if fine:
            h = g.child(name='Terrace flowers • μπαλκόνια')
            for i in range(rng.randint(1,3)):
                h.lump(rng.uniform(-.44,.44)*w,-.33,z+.27,rng.uniform(.07,.14),.06,rng.uniform(.06,.11),'Citrus %d'%rng.randint(2,4),rng,n=5,bands=2)


def hip_roof(f, loop, z, slope, mat, eaves=.12, trim=True):
    """Pantiles that rise from every side at the same pitch."""
    lines = sides(loop)
    wide = inset([(-90.,-120.),(90.,-120.),(90.,120.),(-90.,120.)],0.)
    for u,v,c in lines:
        wide = cut(wide,-u,-v,eaves-c)
    ridge = 0.
    for i,(u,v,c) in enumerate(lines):
        part = wide
        for j,(p,q,r) in enumerate(lines):
            if j != i:
                part = cut(part,u-p,v-q,c-r)
        part = tidy(part,.02)
        if len(part) < 3:
            continue
        top = [(x,d,z+slope*(u*x+v*d-c)) for x,d in part]
        ridge = max(ridge,max(p[2] for p in top))
        f.face(top,mat)
        for (a,b),(p,q) in zip(zip(part,part[1:]+part[:1]),zip(top,top[1:]+top[:1])):
            t = u*(a[0]+b[0])*.5+v*(a[1]+b[1])*.5-c
            if abs(t+eaves) < 1e-3:
                f.face([(p[0],p[1],p[2]-.045),(q[0],q[1],q[2]-.045),q,p],'Terracotta')
            elif trim and any(j > i and abs(k*(a[0]+b[0])*.5+m*(a[1]+b[1])*.5-r-t) < 1e-4 for j,(k,m,r) in enumerate(lines)):
                f.tube((p[0],p[1],p[2]+.01),(q[0],q[1],q[2]+.01),.034,mat,n=4)
    return ridge


def parapet(f, loop, z, top, wall, floor, rail=.17, edge=.07):
    """A flat-roofed block. Its parapet surrounds the terrace, whose outline is returned."""
    inner = inset(loop,edge)
    if len(inner) != len(loop):
        for a,b in zip(loop,loop[1:]+loop[:1]):
            f.face([(*a,z),(*b,z),(*b,top),(*a,top)],wall)
        f.face([(*p,top) for p in loop],floor)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,top+rail),(*a,top+rail)],wall)
        f.face([(*a,top+rail),(*b,top+rail),(*e,top+rail),(*c,top+rail)],'Moulding')
        f.face([(*e,top),(*c,top),(*c,top+rail),(*e,top+rail)],wall)
    f.face([(*p,top) for p in inner],floor)
    return inner


def heater(f, rng):
    """A solar water heater. Every roof has some, turned towards the south."""
    south = xyz(sin(radians(30.)),-cos(radians(30.)),0.)
    x, d = south.dot(f.x), south.dot(f.d)
    g, w = f.child(turn=degrees(atan2(x,-d))+rng.uniform(-9.,9.)), rng.uniform(.3,.42)
    g.face([(-w/2.,-.26,.06),(w/2.,-.26,.06),(w/2.,.13,.34),(-w/2.,.13,.34)],'Collector')
    g.face([(-w/2.,.13,.33),(w/2.,.13,.33),(w/2.,.13,0.),(-w/2.,.13,0.)][::-1],'Steel')
    g.tube((-w*.56,.16,.37),(w*.56,.16,.37),.075,'Tank',n=7)


def washing(f, w, rng):
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Iron',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Iron',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],rng.choice(('White','White','White','Red','Pale blue','Yellow','Pink','Teal','Blue','Lilac')))


def vine_pergola(f, w, l, rng):
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'White')
        f.box(x,0.,.49,.04,l+.08,.04,'White')
    n = round(l/.11)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.04,.018,'White')
    f.box(0.,0.,.17,.32,.22,.025,'Timber')
    for s in (-1,1):
        f.box(s*.25,0.,.1,.1,.12,.03,'White')
        f.box(s*.3,0.,.17,.02,.12,.15,'White')
    if rng.random() < .7:
        g = f.child(name='Bougainvillea • μπουκαμβίλιες')
        shades = [f'Bloom {i}' for i in range(3)] if rng.random() < .55 else [f'Citrus {i}' for i in range(2,6)]
        for i in range(5):
            g.spray(-w*.5+rng.uniform(-.02,.3),l*rng.uniform(-.5,.5),rng.uniform(.4,.62),.17,.17,.13,rng.choice(shades),rng,n=5,shades=shades)


def aerial(f):
    f.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinc',n=3)
    for z,w in ((.6,.12),(.55,.17),(.5,.22)):
        f.box(0.,0.,z,w,.008,.008,'Zinc')


def dish(f):
    f.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinc',n=3)
    f.tube((0.,0.,.15),(.035,-.05,.18),.09,'White',.085,n=8)


def cooler(f):
    f.box(0.,0.,.1,.2,.12,.17,'White')
    panel(f,-.02,-.062,.1,.12,.12,'Zinc')


def life(f, terrace, z, rng):
    """What stands on the flat roofs: heaters, washing, pergolas, aerials, chairs and pots."""
    room = inset(terrace,.17)
    if len(room) < 3 or area(room) < .25:
        return
    xs, ds, taken, size = [p[0] for p in room], [p[1] for p in room], [], area(room)
    def spot(r):
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if inside(room,x,d) and roofline(x,d) < z+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return f.child(x,d,z,rng.uniform(-16.,16.))
    for _ in range(rng.choice((0,1,1,2)) if size > .8 else rng.choice((0,1))):
        g = spot(.26)
        if g:
            heater(g,rng)
    for chance,r,draw in ((.3*(size > .9),.5,lambda g: washing(g,rng.uniform(.8,1.2),rng)), (.26*(size > 1.3),.5,lambda g: vine_pergola(g,.8,.66,rng)),
                          (.16,.34,lambda g: parasol(g,.34,rng.choice(('White','Red','Teal','Yellow','Green')))), (.5,.1,aerial), (.4,.12,dish), (.4,.13,cooler)):
        if rng.random() < chance:
            g = spot(r)
            if g:
                draw(g)
    for _ in range(rng.choice((0,1,2,3))):
        g = spot(.09)
        if g:
            pot(g,.06,rng)


def house(f, loop, top, rng, wall, new, floors, arcaded=(), fine=True):
    """One house on its plot, drawn only where the camera can see it."""
    x, d = centre(loop)
    foot = min(ground(*p) for p in loop)
    low = foot-.35
    if not in_frame(x,d,top):
        return
    style = ((rng.choice(('Wall white','Wall white','Moulding',wall)),rng.choice(cloths),rng.random() < .55) if new
             else (rng.choice(('Moulding','Moulding','Marble','White')),rng.choice(('Shutter green','Shutter green','Shutter brown','Shutter blue','Shutter grey'))))
    for i,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
        walk = i in arcaded
        s = (top-foot-(.1 if new else .12))/floors
        if not new:
            z = foot+s*.98 if walk else low
            f.face([(*a,z),(*b,z),(*b,top),(*a,top)],wall)
        if square_on(a,b) < .12:
            continue
        g, w = wall_frame(f,a,b)
        if w < .5:
            continue
        mx, md, ux, ud = (a[0]+b[0])*.5, (a[1]+b[1])*.5, (b[0]-a[0])/w, (b[1]-a[1])/w
        def visible(u, z):
            p, q = mx+ux*u+ud*.14, md+ud*u-ux*.14
            return roofline(p,q) < z and seen(p,q,z+.25)
        (new_front if new else old_front)(g,w,foot,top,floors,rng,style,visible,walk,fine and square_on(a,b) > (.15 if walk else .27))
        luck = Random(round(61.*mx+37.*md))
        if new and fine and not walk and visible(0.,top-.1) and square_on(a,b) > .5 and luck.random() < .2:
            # Blossom that hangs over the parapet.
            bougainvillea(g.child(luck.uniform(-.3,.3)*w,0.,top-.24),min(.9,.6*w),.46,luck)
    if not new:
        ridge = hip_roof(f,loop,top,rng.uniform(.32,.4),rng.choice(tiles),trim=fine)
        if rng.random() < .6:
            px, pd = x+rng.uniform(-.4,.4), d+rng.uniform(-.4,.4)
            if inside(loop,px,pd,.3):
                f.box(px,pd,ridge-.02,.19,.17,.5,'Wall white')
                f.box(px,pd,ridge+.25,.26,.24,.05,'Moulding')
                f.box(px,pd,ridge+.32,.13,.11,.09,'Terracotta')
        return
    skip = [i for i in arcaded]
    terrace = parapet(f,loop,low if not skip else foot+(top-foot-.1)/floors*.98,top,wall,rng.choice(('Clay floor','Clay floor','Cement floor','Cement floor','Grey felt')))
    if skip:
        for i,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
            if i not in skip:
                f.face([(*a,low),(*b,low),(*b,foot+(top-foot-.1)/floors*.98),(*a,foot+(top-foot-.1)/floors*.98)],wall)
    if not terrace:
        return
    if rng.random() < .62 and area(terrace) > 1.7:
        # A set-back flat or the stair head on the roof.
        part = tidy(inset(split(terrace,rng)[rng.randrange(2)],.012))
        if part and area(part) > .4:
            rise = top+rng.uniform(.5,.62)
            raise_map(part,rise)
            upper = parapet(f,part,top,rise,rng.choice((wall,'Wall white','Wall white')),rng.choice(('Cement floor','Grey felt','Clay floor')),.07,.05)
            for a,b in zip(part,part[1:]+part[:1]):
                if square_on(a,b) > .35:
                    g, w = wall_frame(f,a,b)
                    if w > .5:
                        panel(g,-w*.2,-.008,top+.21,.17,.38,rng.choice(('Door brown','Shutter green',pane(rng,.8))))
                    if w > .9:
                        panel(g,w*.2,-.008,top+.29,w*.36,.3,'White')
                        panel(g,w*.2,-.013,top+.29,w*.33,.25,pane(rng,.6))
                        if rng.random() < .5:
                            awning(g,.05*w,top+.54,w*.8,style[1],.36,.14)
            if upper and rng.random() < .7:
                life(f,upper,rise,rng)
    life(f,terrace,top,rng)


# --- The lower town --------------------------------------------------------------------------

lane = 1.5                                 # half the width of the street that leads to the church
crossings = ((-60.6,-62.),(-48.8,-50.2),(-38.,-39.4),(-27.2,-28.6))


def between(d0, d1, left, right):
    """A block between two lines, each a function of depth."""
    return [(left(d0),d0),(right(d0),d0),(right(d1),d1),(left(d1),d1)]


def yard(f, loop, rng):
    """A garden court: gravel, a few trees and somebody's washing."""
    f.face([(*p,ground(*p)+.02) for p in loop],rng.choice(('Earth','Lawn','Paving')))
    x, d = centre(loop)
    r = min(u*x+v*d-c for u,v,c in sides(loop))
    kind = rng.random()
    if kind < .4:
        for i in range(3):
            a = 2.1*i+rng.random()
            orange_tree(f.child(x+.62*r*cos(a),d+.62*r*sin(a),.0),rng.uniform(.85,1.1),rng)
    elif kind < .7:
        palm(f.child(x,d),rng.uniform(1.5,2.2),rng)
        for i in range(4):
            shrub(f.child(x+.7*r*cos(1.6*i),d+.7*r*sin(1.6*i),.02),rng.uniform(.16,.26),rng,rng.choice((0,1,None)))
    else:
        tree(f.child(x,d),rng.choice(('Citrus','Pine','Olive')),rng.uniform(1.3,1.7),min(1.1,.95*r),rng,7,label='Crown clusters • αυλές')


def lower_quarters(rng):
    """Blocks from the turn of the last century and concrete flats, on both sides of Agiou Andreou."""
    coast = lambda d: quay.x(d,kerb+.4)
    left, right = lambda d: street.x(d,-lane), lambda d: street.x(d,lane)
    west, east = lambda d: street.x(d,9.3), lambda d: street.x(d,11.)
    edge = lambda d: 25.
    middle = lambda d: .5*(coast(d)+left(d))
    jobs = []
    def block(name, loop, new, tall, walk=None, size=6.6, yards=.1):
        for plot in plots(loop,rng,size):
            plot = tidy(inset(plot,.012),.45)
            if not plot or area(plot) < 1.5:
                continue
            x, d = centre(plot)
            on_walk = tuple(i for i,(a,b) in enumerate(zip(plot,plot[1:]+plot[:1])) if walk and walk((a[0]+b[0])*.5,(a[1]+b[1])*.5))
            if not on_walk and rng.random() < yards:
                jobs.append((name,plot,None,None,0,()))
                continue
            modern = rng.random() < (new*.5 if on_walk else new)
            floors = rng.choice(tall[1] if modern else tall[0])
            top = ground(x,d)+floors*(storey_new if modern else storey_old)+rng.uniform(.1,.26)
            raise_map(plot,top)
            jobs.append((name,plot,top,modern,floors,on_walk))
    by_street = lambda x,d: abs(x-right(d)) < .2
    low, high = ((2,2,2,3),(2,3,3)), ((2,2,3,3),(3,3,4,4,5))
    rows = [(-76.,crossings[0][1])]+[(crossings[i][0],crossings[i+1][1]) for i in range(3)]+[(crossings[3][0],-17.4)]
    for k,(d0,d1) in enumerate(rows):
        tall = low if k > 2 else high
        if k == 3:
            block('Παραλία',between(d0,d1,coast,lambda d: -1.9),.45,low)
            block('Στοές της πλατείας',between(-31.6,d1,lambda d: -.7,left),.0,((2,3),(3,)),lambda x,d: d < -31.4,7.5,0.)
        elif k == 4:
            block('Παραλία',between(d0,d1,coast,left),.4,low)
        else:
            block('Παραλία',between(d0,d1,coast,lambda d: middle(d)-.55),.4,tall)
            block('Παραλία',between(d0,d1,lambda d: middle(d)+.55,left),.34,tall)
        up = -16.8 if k == 4 else d1
        block('Αγίου Ανδρέου',between(d0,up,right,west),.34,tall,by_street)
        block('Μαιζώνος',between(d0,up,east,edge),.42,tall)
    for name,plot,top,modern,floors,walk in jobs:
        x, d = centre(plot)
        own = Random(round(97.*x+13.*d))
        if top is None:
            if in_frame(x,d,1.):
                yard(Frame('Αυλές'),plot,own)
        else:
            house(Frame(name+(' • πολυκατοικίες' if modern else ' • νεοκλασικά')),plot,top,own,own.choice(walls_new if modern else walls_old),modern,floors,walk,-68. < d)


def agiou_andreou(rng):
    """The street that leads to the church, with orange trees, lamps and café tables under the arcades."""
    ribbon('Road bed',street,-76.,-13.6,-lane+.02,lane-.02,.027,'Paving')
    ribbon('Road bed',street,-76.,-13.6,-.62,.42,.034,'Cobbles')
    f, posts = Frame('Αγίου Ανδρέου • δρόμος'), Frame('Φανάρια του δρόμου')
    s, i, spots = street.station(-62.), 0, []
    while s < street.station(-14.):
        x, d = street.at(s,-1.1)
        orange_tree(f.child(x,d,.02),rng.uniform(.95,1.15),rng)
        if i%2 == 0:
            x, d = street.at(s+1.,-1.1)
            lantern_post(posts.child(x,d,.03,street.turn(s)-90.),.95,1,5.5 if i%4 == 0 else None)
        elif rng.random() < .8:
            x, d = street.at(s+.9,.95)
            cloth = rng.choice(cloths)
            if min(abs(d+19.1),abs(d+27.8)) > 1.35:
                parasol(f.child(x,d,.03),.4,cloth)
        for _ in range(2):
            x, d = street.at(s+rng.uniform(0.,2.),rng.uniform(-.6,1.3))
            count = rng.choice((1,1,2,2,3))
            if not -32. < d < -15.:
                spots.append((x,d,.03,count))
        s += 2.05
        i += 1
    people('Αγίου Ανδρέου • κόσμος',spots,rng)


def karnavali():
    """A make-believe procession down Agiou Andreou. Two floats from a
    carnival workshop, a smiling sun and a tiny ship with a star for a sail."""
    r = Random(1829)
    def on_route(d,u=0.):
        s = street.station(d)
        return Frame('Καρναβάλι',*street.at(s,u),.044,street.turn(s)-90.)
    for i,d in enumerate((-19.1,-27.8)):
        f = on_route(d,-.05)
        base,trim = ('Teal','Pale blue') if i else ('Wine','Orange')
        f.box(0.,0.,.254,1.12,1.77,.29,base)
        f.box(0.,0.,.425,1.22,1.84,.063,trim)
        for s in (-1,1):
            for y in (-.59,.57):
                f.tube((.48*s,y,.15),(.586*s,y,.15),.146,'Rubber',n=10)
                f.tube((.59*s,y,.15),(.599*s,y,.15),.086,'Gold',n=8)
            for j in range(8):
                f.lump(s*.594,(j-3.5)*.217,.326,.047,.058,.056,'Bulb' if j%2 else 'Yellow',n=6,bands=2)
            person(f.child(.345*s,.615,.464),r,.38)
        for j in range(7):
            f.lump((j-3)*.177,-.9,.281,.065,.061,.086,'Bulb' if j%2 else trim,n=6,bands=2)
        f.light('Φώτα',(.0,-.77,.56),3.2,.17,'ffbd58' if not i else '62c9ff',(.0,.0,1.31))
        f.light('Φώτα',(.0,-1.32,.26),.72,.13,'ffcd7c')
        if not i:
            p = f.child(0.,0.,1.28,-21.)
            for j in range(16):
                a = j*pi/8
                def sun(offset,radius,y):
                    return (radius*cos(a+offset),y,radius*sin(a+offset))
                p.face([sun(-.194,.48,0.),sun(.195,.48,0.),sun(.06,.968 if j%2 else .798,.05)],'Orange' if j%2 else 'Red')
                p.tube(sun(0.,.55,-.01),sun(.06,.912 if j%2 else .758,.024),.068,'Yellow',.011,n=5)
                p.lump(*sun(0.,.61,-.064),.039,.043,.039,'Lamp glass',n=6,bands=2)
            p.lump(0.,0.,0.,.599,.362,.6,'Yellow',n=18,bands=8)
            for s in (-1,1):
                p.lump(.19*s,-.347,.071,.06,.052,.085,'Navy',n=8,bands=4)
                p.lump(.31*s,-.304,-.105,.092,.054,.067,'Orange',n=8,bands=3)
            p.line([(.251*cos(pi*j/10),-.349,-.146-.104*sin(pi*j/10)) for j in range(11)],.027,'Wine',n=5)
            p.lump(0.,-.38,-.052,.076,.094,.073,'Orange',n=8,bands=4)
        else:
            p = f.child(0.,0.,.47,18.)
            p.tube((0.,0.,0.),(0.,0.,1.694),.035,'Gold',n=5)
            p.lump(.0,.0,.206,.743,.248,.244,'Blue',n=12,bands=4)
            for j in range(5):
                p.lump((j-2)*.239,-.21,.241,.055,.048,.061,'Bulb',n=6,bands=3)
            for j in range(10):
                def point(k):
                    a = pi*.5+k*pi/5
                    q = .67 if k%2==0 else .32
                    return (q*cos(a),-.049,1.013+q*sin(a))
                p.face([point(j),point(j+1),(.0,-.22,1.013)],'Orange' if j%2 else 'Yellow')
            p.lump(.0,-.251,1.013,.122,.069,.122,'Bulb',n=7,bands=4)
            p.light('Άστρο',(.0,-.568,.835),1.88,.146,'ffd98e',(.0,.0,1.09))
    for i in range(38):
        d = -15.6-.413*i
        if min(abs(d+19.1),abs(d+27.8)) < 1.3:
            continue
        for side in (-1,1):
            f = on_route(d,r.uniform(.11,.45)*side-.04)
            person(f,r,.37)
            if i%3==0:
                f.tube((.072,0.,.183),(.081,0.,.639),.012,'Timber',n=5)
                f.lump(.081,0.,.68,.112,.107,.139,r.choice(('Pink','Orange','Yellow','Blue','Red')),n=7,bands=4)


def plateia(rng):
    """A small square with a plane tree, set in front of a row of arcades."""
    f = Frame('Πλατεία')
    x0, x1 = -.7, street.x(-35.,-lane)
    ground_f = Frame('Road bed')
    ground_f.face([(x0,-37.9,.012),(street.x(-37.9,-lane),-37.9,.012),(street.x(-31.6,-lane),-31.6,.012),(x0,-31.6,.012)],'Marble')
    cx, cd = .5*(x0+x1), -34.6
    turned(f.child(cx,cd),[(.95,0.),(.95,.16),(.86,.18),(.84,.1)],'Marble',16)
    tree(f.child(cx,cd,.08),'Citrus',2.,1.25,rng,9,label='Crown clusters • πλάτανος',tones=(3,4))
    for i,(x,d) in enumerate(((x0+.7,-32.6),(x0+1.7,-32.5),(x1-1.4,-32.6),(x1-.5,-32.7),(x0+.8,-33.8),(x1-.6,-34.))):
        parasol(f.child(x,d,.02),.4,('White','Red','White','Green','Straw','Blue')[i])
    kiosk(f.child(x0+.75,-36.6,.02,-14.),rng)
    lantern_post(Frame('Φανάρια του δρόμου').child(x0+1.9,-36.2,.02),1.,2,8.)
    lantern_post(Frame('Φανάρια του δρόμου').child(x1-.7,-36.4,.02),1.,2)
    people('Πλατεία • κόσμος',[(rng.uniform(x0+.5,x1-.3),rng.uniform(-37.2,-32.2),.02,rng.choice((1,2,2,3))) for _ in range(12)],rng)


def cross_streets(rng):
    """Asphalt between the blocks, with parked cars."""
    f, n = Frame('Road bed'), 0
    for d0,d1 in crossings:
        f.face([(quay.x(d1,kerb),d1+.12,.022),(27.,d1+.12,.022),(27.,d0-.12,.022),(quay.x(d0,kerb),d0-.12,.022)],'Asphalt')
        x = quay.x(d0,kerb)+1.
        while x < 22.:
            if abs(x-street.x(d0)) > 2.2 and rng.random() < .4 and in_frame(x,d0,.3,.3):
                n += 1
                car('Στενά • αυτοκίνητο %02d'%n,x,.5*(d0+d1)+rng.choice((-.28,.28)),.03,rng.choice((0.,180.)),rng,rng.uniform(.8,.9))
            x += rng.uniform(1.3,2.6)
    ribbon('Road bed',street,-76.,-14.6,9.35,10.95,.03,'Asphalt')


def back_lanes(rng):
    """Lamps, orange trees and parked scooters in the narrow streets behind the front."""
    f, posts, spots = Frame('Στενά'), Frame('Φανάρια του δρόμου'), []
    middle = lambda d: .5*(quay.x(d,kerb+.4)+street.x(d,-lane))
    for i,d in enumerate((-58.2,-55.2,-52.2,-46.9,-43.8,-40.9)):
        lantern_post(posts.child(middle(d)+(.4,-.4)[i%2],d,-.02),.9,1,6.)
        orange_tree(f.child(middle(d+1.5)+(-.3,.3)[i%2],d+1.5,-.02),rng.uniform(.85,1.),rng)
        spots.append((middle(d-.7),d-.7,-.02,rng.choice((1,2))))
    for i,d in enumerate((-55.,-43.5,-33.2,-22.4)):
        lantern_post(posts.child(street.x(d,9.5),d,.03),.9,1,6.)
        car('Μαιζώνος • αυτοκίνητο %d'%i,street.x(d+1.7,10.6),d+1.7,.032,street.turn(street.station(d))+180.*(i%2),rng,.84)
    # The lane that leads from the little square to the shore.
    for d in (-36.6,-30.9):
        orange_tree(f.child(-1.55,d,-.02),1.,rng)
    lantern_post(posts.child(-1.62,-34.9,-.02),.95,1,7.)
    for i,tone in enumerate(('Red','White','Teal')):
        scooter(f.child(-1.62+.06*i,-34.1+.55*i,-.02,rng.uniform(-24.,6.)),tone)
    for x,d in ((-2.2,-38.2),(-3.2,-27.5)):
        lantern_post(posts.child(x,d,.022),.9,1,6.)
    spots += [(-1.05,-35.8,-.02,2),(-1.1,-33.1,-.02,1),(-1.,-31.6,-.02,2),(-1.15,-29.6,-.02,1)]
    people('Στενά • κόσμος',spots,rng)


# --- Squares by the cathedral ----------------------------------------------------------------

def soft(points, rounds=2):
    """Round the corners of a bed or a lawn."""
    for _ in range(rounds):
        points = [tuple(.75*a+.25*b if k == 0 else .25*a+.75*b for a,b in zip(p,q)) for p,q in zip(points,points[1:]+points[:1]) for k in (0,1)]
    return points


def raised_bed(points, z, rng, bushes, h=.07, blooms=(0,1,2,3,None,None)):
    """Lawn inside a marble kerb, with bushes along the edge."""
    f = Frame('Παρτέρια')
    rim = soft(points)
    core = inset(rim,.09)
    for a,b in zip(rim,rim[1:]+rim[:1]):
        f.face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],'Marble')
    f.face([(*p,z+h) for p in rim],'Marble')
    f.face([(*p,z+h+.012) for p in core],'Lawn')
    line = inset(rim,.32)
    n = len(line)
    for i in range(bushes):
        t = (i+rng.uniform(.2,.8))*n/bushes
        a, b = line[int(t)%n], line[(int(t)+1)%n]
        k = t-int(t)
        shrub(f.child(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,z+h),rng.uniform(.13,.21),rng,rng.choice(blooms))
    return f


def fountain(x, d, z, r):
    f = Frame('Σιντριβάνι',x,d,z)
    turned(f,[(r,0.),(r,.17),(r+.05,.18),(r+.05,.23),(r-.09,.23),(r-.09,.12)],'Marble',24,lid=False)
    turned(f,[(r-.08,.15),(0.,.15)],'Pool',24,lid=False)
    turned(f,[(.16,.1),(.1,.2),(.08,.42),(.4*r,.52),(.42*r,.57)],'Marble',16,lid=False)
    turned(f,[(.41*r,.56),(0.,.56)],'Pool',16,lid=False)
    turned(f,[(.07,.55),(.05,.72),(.17*r,.8),(.18*r,.83),(0.,.82)],'Marble',12)
    for i in range(16):
        a = 2.*pi*i/16.
        c, s = cos(a), sin(a)
        f.line([(.4*r*c,.4*r*s,.57),(.47*r*c,.47*r*s,.53),(.53*r*c,.53*r*s,.36),(.56*r*c,.56*r*s,.16)],.013,'Spray',n=3)
    for i in range(6):
        a = 2.*pi*i/6.
        c, s = cos(a), sin(a)
        f.line([(.12*r*c,.12*r*s,.83),(.2*r*c,.2*r*s,.8),(.27*r*c,.27*r*s,.57)],.012,'Spray',n=3)


def flag(name, x, d, z, w, h, paint, tones):
    """A flag that streams to the left of its pole. paint picks a tone for every cell of the cloth."""
    cols, rows = 18, 9
    def silk(i, j):
        u, v = i/cols, j/rows
        return xyz(x-w*u*(.97-.02*v),d+.07*w*sin(7.4*u+.8*v)*u+.02*w*sin(15.*u-1.3*v)*u,z+h*v-.09*w*u*u+.04*w*sin(5.9*u)*u)
    cloth = grid_mesh(name,cols,rows,silk,tones)
    for k,p in enumerate(cloth.data.polygons):
        p.material_index = paint(*divmod(k,rows))
    cloth['breeze'] = 1.


def greek(i, j):
    """Nine stripes with a cross in the canton."""
    if i < 6 and j > 3:
        return int(i in (2,3) or j == 6)
    return int((8-j)%2)


def cathedral_square(rng):
    """Marble paving, date palms and a round fountain between the street and the church."""
    f, d = Frame('Road bed'), -16.4
    coast = lambda d: quay.x(d,kerb+.02)
    while d < 5.9:
        f.face([(coast(d),d,.014),(9.4,d,.014),(9.4,d+2.,.014),(coast(d+2.),d+2.,.014)],'Marble')
        d += 2.
    loop = [(coast(-16.2)+.3,-16.2),(9.2,-16.2),(9.2,5.4),(coast(5.4)+.1,5.4)]
    a = radians(church_turn)
    for u,v in ((cos(a),sin(a)),(-sin(a),cos(a))):
        for i in range(-12,13):
            c = church_x*u+church_d*v+i*1.9
            strip = cut(cut(loop,u,v,c+.07),-u,-v,-c+.07)
            if len(strip) > 2:
                f.face([(*p,.022+.004*(u < 0.)) for p in strip],'Paving rose')
    fountain(2.75,-9.7,.02,1.12)
    beds = ([(-3.5,-14.6),(.9,-14.6),(.8,-11.4),(-.4,-8.5),(-2.7,-8.5)], [(4.7,-14.6),(8.8,-14.6),(8.8,-8.4),(6.5,-7.7),(4.9,-11.2)])
    for points in beds:
        raised_bed(points,.02,rng,20)
    g = Frame('Πλατεία Αγίου Ανδρέα')
    for x,d,h in ((-2.9,-13.9,1.5),(-2.3,-9.5,1.35),(.2,-13.7,1.45),(-.9,-11.4,1.3),(5.4,-13.8,1.5),(8.,-13.9,1.6),(8.1,-9.4,1.45),(5.9,-10.6,1.3)):
        palm(g.child(x,d,.08),h,rng)
    for x,d in ((-1.4,-13.2),(6.8,-12.2)):
        cypress(g.child(x,d,.08),1.5,rng)
    for x,d in ((-1.6,-9.9),(-2.6,-11.8),(7.2,-10.2),(6.9,-14.),(.1,-10.4)):
        orange_tree(g.child(x,d,.07),rng.uniform(.85,1.),rng)
    for i,(x,d) in enumerate(((1.25,-14.2),(4.35,-14.2),(1.1,-7.3),(4.9,-7.4),(-3.3,-7.4),(8.9,-6.9),(9.,-1.4),(-2.2,-.4))):
        lantern_post(Frame('Φανάρια της πλατείας').child(x,d,.02),1.05,2,7. if i in (0,1,2,3,5) else None)
    for a in (.6,1.5,2.5,3.6,4.7,5.6):
        bench(g.child(2.75+1.75*cos(a),-9.7+1.75*sin(a),.02,degrees(a)-90.))
    kiosk(g.child(-3.,-6.5,.02,16.),rng)
    for x,d in ((8.4,-5.9),(9.2,-4.7),(8.9,-3.4)):
        parasol(g.child(x,d,.02),.38,rng.choice(('White','Straw','Red')))
    spots = []
    while len(spots) < 40:
        x, d = rng.uniform(-3.6,9.),rng.uniform(-15.6,-4.4)
        if hypot(x-2.75,d+9.7) > 1.5 and not any(inside(soft(b),x,d,-.12) for b in beds) and x > coast(d)+.3 and d < -4.6-.35*abs(x-2.6):
            spots.append((x,d,.02,rng.choice((1,1,2,2,3,4))))
    people('Πλατεία Αγίου Ανδρέα • κόσμος',spots,rng)
    # A wedding on the steps of the west front.
    h = Frame('Γάμος',church_x,church_d,.26,church_turn).child(-6.05,0.,0.,-90.)
    person(h.child(.1,0.),rng)
    h.tube((-.12,0.,0.),(-.12,0.,.27),.13,'White',.04,n=8)
    h.lump(-.12,0.,.3,.028,.028,.033,'Skin',n=6,bands=2)
    h.lump(-.12,.02,.31,.035,.035,.035,'Hair',n=6,bands=2)
    for i in range(16):
        person(h.child(rng.uniform(-1.,1.),-rng.uniform(.3,1.1),-.23,rng.uniform(130.,230.)),rng)
    poles = Frame('Ιστοί')
    for x,d,name,paint,tones,w in ((-2.75,-5.,'Ελληνική σημαία',greek,['Blue','White'],1.02),(-1.72,-5.5,'Σημαία της εκκλησίας',lambda i,j: int(7 < i < 11 and 2 < j < 6),['Yellow','Black'],.86)):
        poles.tube((x,d,0.),(x,d,2.75),.026,'White',.016,n=6)
        poles.lump(x,d,2.78,.04,.04,.04,'Gold',n=6)
        flag(name,x-.02,d,2.1,w,.62*w,paint,tones)


def old_church():
    """The older church of Saint Andrew beside the new one, over the spring where the apostle taught."""
    f = Frame('Παλαιός Άγιος Ανδρέας',11.35,-9.1,.0,church_turn-6.)
    P, T, l, w, h = 'Ochre church', 'Moulding', 4.3, 2.3, 1.72
    f.box(0.,0.,.06,l+.5,w+.5,.12,'Marble')
    f.box(0.,0.,h*.5+.1,l,w,h,P)
    f.box(0.,0.,.24,l+.08,w+.08,.28,'Cathedral ashlar')
    f.box(0.,0.,h+.08,l+.16,w+.16,.1,T)
    rise = .62
    for s in (-1,1):
        f.face([(-l/2.-.1,s*(w/2.+.14),h+.08),(l/2.+.1,s*(w/2.+.14),h+.08),(l/2.+.1,0.,h+.13+rise),(-l/2.-.1,0.,h+.13+rise)][::-s],'Clay red')
    f.tube((-l/2.-.1,0.,h+.14+rise),(l/2.+.1,0.,h+.14+rise),.04,'Clay red',n=5)
    south = f.child(0.,-w/2.)
    for i in range(5):
        u = (i-2)*.78+.1
        opening(south.child(u,0.,.56),.3,.86,panes[(1,3,2,1,3)[i]],T,.05,.035)
        south.box(u+.39,-.03,h*.5+.1,.1,.07,h-.1,T)
    front = f.child(-l/2.,0.,0.,-90.)
    front.prism([(-w/2.-.1,h+.1),(w/2.+.1,h+.1),(0.,h+.16+rise)],-.03,.12,P)
    for s in (-1,1):
        front.beam((s*(w/2.+.12),-.05,h+.12),(0.,-.05,h+.2+rise),.09,.1,T)
    opening(front.child(0.,0.,.12),.5,1.12,'Door brown',T,.07,.05,10)
    opening(front.child(0.,0.,1.36),.34,.42,panes[3],T,.05,.04,8)
    for s in (-1,1):
        t = front.child(s*(w/2.-.12),.2)
        t.box(0.,0.,1.1,.62,.62,2.2,P)
        for z in (.96,1.76,2.2):
            t.box(0.,0.,z,.7,.7,.07,T)
        opening(t.child(0.,-.31,.3),.22,.5,panes[1],T,.04,.03,6)
        opening(t.child(0.,-.31,1.08),.22,.5,panes[1],T,.04,.03,6)
        for turn in (0.,90.):
            side = t.child(0.,0.,0.,turn).child(0.,-.31)
            opening(side.child(0.,0.,1.84),.2,.3,'Bell chamber',T,.03,.02,6)
        t = t.child(0.,0.,0.,0.)
        turned(t,[(.32,2.23),(.32,2.3),(.29,2.42),(.2,2.56),(.08,2.63),(0.,2.65)],'Clay red',8)
        cross(t,2.64,.32,r=.02)
    apse = f.child(l/2.,0.)
    turned(apse,[(.72,0.),(.72,1.45),(.78,1.5),(.72,1.52),(.45,1.78),(0.,1.92)],P,12)
    # The spring, under a small marble canopy.
    s = Frame('Πηγή Αγίου Ανδρέα',9.75,-6.35,.02,18.)
    s.box(0.,0.,.05,.9,.8,.1,'Marble')
    for a in (-1,1):
        for b in (-1,1):
            s.tube((a*.32,b*.27,.1),(a*.32,b*.27,.62),.035,'Marble',n=6)
    s.box(0.,0.,.65,.84,.74,.06,'Marble')
    for a in (-1,1):
        s.face([(-.44,a*.39,.68),(.44,a*.39,.68),(.44,0.,.86),(-.44,0.,.86)][::-a],'Clay old')
    s.box(0.,.1,.24,.3,.3,.28,'Marble')
    rng = Random(8)
    g = Frame('Κήπος του παλαιού ναού')
    for x,d,h in ((8.4,-12.6,1.35),(13.,-6.2,1.5)):
        cypress(g.child(x+1.2,d,.02),h+.4,rng)
    for x,d in ((9.9,-13.2),(12.8,-12.9),(13.2,-10.4)):
        orange_tree(g.child(x,d,.02),1.,rng)
    tree(g.child(8.9,-10.9,.02),'Pine',1.5,.85,rng,7,label='Crown clusters • κήπος')
    f.light('Παλαιός ναός',(-1.6,-2.2,.5),9.,.2,'ffc684',(-.6,0.,1.4))


def psila_alonia(rng):
    """The raised square above the shore: tall palms, a pond, cafés and a balustrade towards the gulf."""
    x0, x1, d0, d1, z = 13.9, 26., -11.6, 3.4, .52
    f, g = Frame('Ψηλά Αλώνια'), Frame('Road bed')
    f.box((x0+x1)/2.,(d0+d1)/2.,z/2.,x1-x0,d1-d0,z,'Quay stone')
    f.box((x0+x1)/2.,d0-.03,z,x1-x0+.1,.16,.06,'Marble')
    f.box(x0-.03,(d0+d1)/2.,z,.16,d1-d0+.1,.06,'Marble')
    g.face([(x0+.05,d0+.05,z+.012),(x1,d0+.05,z+.012),(x1,d1,z+.012),(x0+.05,d1,z+.012)],'Paving')
    # Balustrade with a gap for the stairs.
    for a,b in (((x0+.06,d0+.06),(x0+1.7,d0+.06)),((x0+3.3,d0+.06),(x1,d0+.06)),((x0+.06,d0+.06),(x0+.06,d1))):
        n = round(hypot(b[0]-a[0],b[1]-a[1])/.16)
        for i in range(n+1):
            t = i/n
            f.tube((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z+.24),.026,'Marble',n=4)
        f.beam((*a,z+.26),(*b,z+.26),.08,.05,'Marble')
    for i in range(5):
        f.box(x0+2.5,d0-.16*(4-i)-.1,z*(i+.5)/10.,1.5,.17,z*(i+1)/5.,'Marble')
    cx, cd = 18.4,-3.9
    fountain(cx,cd,z+.01,1.35)
    beds = [[(x0+.9,-10.6),(17.2,-10.6),(17.2,-6.2),(x0+.9,-5.)], [(18.6,-10.6),(24.6,-10.6),(24.6,-5.2),(20.,-6.3)],
            [(x0+.9,-3.6),(16.2,-3.2),(17.,-1.2),(x0+.9,1.2)], [(20.4,-2.4),(24.6,-3.),(24.6,1.4),(19.6,.6)]]
    for points in beds:
        raised_bed(points,z+.01,rng,16)
    for x,d,h in ((15.4,-9.8,2.3),(16.6,-7.2,2.5),(15.3,-6.,2.2),(19.4,-9.6,2.4),(21.6,-9.3,2.2),(21.,-6.6,2.5),(23.4,-6.,2.3),(15.4,-2.8,2.4),(15.9,-.6,2.2),(21.6,-1.6,2.5),(20.6,-.2,2.2),(23.2,.2,2.4)):
        palm(f.child(x,d,z+.08),h,rng)
    for x,d in ((14.9,-8.1),(18.,-11.),(22.8,-7.9),(16.4,-2.4),(22.7,-2.1),(15.1,.4)):
        orange_tree(f.child(x,d,z+.05),1.05,rng)
    for x,d,power in ((17.7,-8.6,7.),(14.6,-4.3,None),(18.3,-1.2,7.),(20.2,-4.6,None),(17.8,2.4,None),(22.4,2.4,6.)):
        lantern_post(f.child(x,d,z+.01),1.15,2,power)
    for i in range(7):
        parasol(f.child(15.2+1.2*i,2.3+.25*(i%2),z+.01),.42,('White','Red','White','Green','White','Straw','Blue')[i])
    spots = []
    while len(spots) < 30:
        x, d = rng.uniform(14.4,22.5),rng.uniform(-11.2,3.)
        if hypot(x-cx,d-cd) > 1.7 and not any(inside(soft(b),x,d,-.1) for b in beds):
            spots.append((x,d,z+.01,rng.choice((1,2,2,3))))
    people('Ψηλά Αλώνια • κόσμος',spots,rng)
    # A bronze bishop on a marble plinth: Germanos raises the banner of 1821.
    s = f.child(16.2,-4.55,z)
    s.box(0.,0.,.12,.6,.6,.24,'Marble')
    s.box(0.,0.,.5,.34,.34,.55,'Marble')
    s.tube((0.,0.,.77),(0.,0.,1.2),.12,'Bronze',.07,n=7)
    s.lump(0.,0.,1.27,.055,.055,.07,'Bronze',n=6)
    s.tube((.13,-.02,.8),(.16,-.04,1.66),.012,'Bronze',n=4)
    s.face([(.16,-.04,1.38),(.42,-.02,1.36),(.42,-.02,1.62),(.16,-.04,1.64)],'Bronze')
    s.face([(.16,-.035,1.38),(.16,-.035,1.64),(.42,-.015,1.62),(.42,-.015,1.36)],'Bronze')


def arcades(rng):
    """Neoclassical houses over open arcades, on the way up to the castle."""
    d, x = 3.9, 9.35
    for i,(w,floors,wall) in enumerate(((2.25,2,'Wall ochre'),(1.95,3,'Wall rose'),(2.3,2,'Wall cream'))):
        loop = [(x,d),(x+w-.02,d),(x+w-.02,d+2.7),(x,d+2.7)]
        top = floors*storey_old+.16
        raise_map(loop,top)
        house(Frame('Στοές • νεοκλασικά'),loop,top,Random(50+i),rng.choice((wall,wall)),False,floors,(0,))
        x += w
    for u,v in ((9.6,2.3),(11.4,2.5),(13.2,2.2)):
        orange_tree(Frame('Κήπος του παλαιού ναού').child(u,v,.02),1.,rng)
    n = 0
    for u in (9.9,11.1,12.4):
        n += 1
        car('Στοές • αυτοκίνητο %d'%n,u,1.2,.02,rng.choice((0.,180.)),rng,.84)
    people('Στοές • κόσμος',[(rng.uniform(9.5,13.6),rng.uniform(-4.5,3.4),.02,rng.choice((1,2,2))) for _ in range(12)],rng)


# --- Castle, odeon and the upper town --------------------------------------------------------

walls_line = [(8.7,20.8),(11.5,18.9),(15.7,18.5),(18.6,20.3),(18.8,24.4),(14.7,26.3),(9.7,25.)]
castle_top = 3.5


def crenels(f, a, b, z, mat, out=0., w=.15, gap=.14, h=.17, deep=.13):
    l = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])/2.,(a[1]+b[1])/2.,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = max(1,int(l/(w+gap)))
    for i in range(n):
        g.box(l*((i+.5)/n-.5),deep/2.-out,h/2.,w,deep,h,mat)


def castle(rng):
    """The Byzantine castle on the site of the ancient acropolis, with its long curtain wall and inner keep."""
    f = Frame('Κάστρο')
    for a,b in zip(walls_line,walls_line[1:]+walls_line[:1]):
        front = square_on(a,b) > .05
        low = min(ground(*a),ground(*b))-.5
        l = hypot(b[0]-a[0],b[1]-a[1])
        g = f.child((a[0]+b[0])/2.,(a[1]+b[1])/2.,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(0.,.2,(low+castle_top)/2.,l,.4,castle_top-low,'Castle stone')
        if front:
            g.shape([(-l/2.,-.22,low),(l/2.,-.22,low),(l/2.,0.,low+(castle_top-low)*.45),(-l/2.,0.,low+(castle_top-low)*.45)],[(0,1,2,3)],'Castle rubble')
            g.box(0.,-.02,castle_top-.12,l,.06,.05,'Castle rubble')
        crenels(f,a,b,castle_top,'Castle stone')
    for (x,d),kind,r,h in zip(walls_line,('round','square','square','round','square','square','round'),(.72,.62,.66,.78,.6,.6,.6),(.62,.5,.6,.8,.5,.5,.5)):
        low, top = ground(x,d)-.6, castle_top+h
        g = f.child(x,d,0.,-14.)
        if kind == 'round':
            turned(g,[(r*1.14,low),(r,low+.7*(top-low)*.6),(r,top)],'Castle stone',16)
            n = 11
            for j in range(n):
                a = 2.*pi*j/n
                g.child((r-.07)*cos(a),(r-.07)*sin(a),0.,degrees(a)+90.).box(0.,0.,top+.085,.2,.13,.17,'Castle stone')
        else:
            g.box(0.,0.,(low+top)/2.,2.*r,2.*r,top-low,'Castle stone')
            for turn in (0.,90.,180.,270.):
                s = g.child(0.,0.,0.,turn)
                crenels(s,(-r,-r),(r,-r),top,'Castle stone')
        opening(g.child(0.,-r-.0,top-.75),.13,.34,'Recess','Castle rubble',.04,.03,6)
    # The gate, reached by the stairs.
    a, b = walls_line[1], walls_line[2]
    g = f.child(a[0]+.36*(b[0]-a[0]),a[1]+.36*(b[1]-a[1]),0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    z = ground(13.,18.6)
    g.box(0.,-.02,(z+castle_top)/2.+.05,1.1,.5,castle_top-z+.3,'Castle stone')
    crenels(g,(-.55,-.27),(.55,-.27),castle_top+.2,'Castle stone')
    opening(g.child(0.,-.27,z-.02),.46,.8,'Recess','Castle rubble',.08,.04,8)
    # Inner ward in the north-east corner.
    x, d, w, l = 16.1, 23.6, 2.7, 2.2
    low, top = ground(x,d)-.6, castle_top+1.05
    g = f.child(x,d,0.,-14.)
    g.box(0.,0.,(low+top)/2.,w,l,top-low,'Castle rubble')
    for turn,a,b in ((0.,w,l),(90.,l,w),(180.,w,l),(270.,l,w)):
        s = g.child(0.,0.,0.,turn)
        crenels(s,(-a/2.,-b/2.),(a/2.,-b/2.),top,'Castle rubble')
    for u,v,r,h in ((-w/2.,-l/2.,.42,.45),(w/2.,-l/2.,.42,.35),(.5,.5,.62,1.05)):
        s = g.child(u,v)
        turned(s,[(r,low),(r,top+h)],'Castle stone',12)
        for j in range(8):
            a = 2.*pi*j/8.
            s.child((r-.06)*cos(a),(r-.06)*sin(a),0.,degrees(a)+90.).box(0.,0.,top+h+.08,.2,.12,.16,'Castle stone')
    for u in (-.7,.1,.8):
        opening(g.child(u,-l/2.,top-.72),.14,.32,'Recess','Castle stone',.03,.03,6)
    p = g.child(.5,.5,top+1.05)
    p.tube((0.,0.,0.),(0.,0.,1.25),.02,'White',n=5)
    X, D = local(p,0.,0.)
    flag('Σημαία του κάστρου',X-.02,D,top+1.85,.78,.5,greek,['Blue','White'])
    garden = Frame('Κήπος του κάστρου')
    for x,d,h in ((11.,21.6,1.6),(12.6,22.9,1.9),(13.7,21.,1.5),(12.2,24.4,1.7),(10.6,23.3,1.5),(14.2,24.9,1.7),(17.4,21.6,1.5)):
        pine(garden.child(x,d,ground(x,d)-.05),h,rng)
    for x,d in ((13.1,20.4),(15.,21.),(11.7,20.6),(16.9,22.)):
        cypress(garden.child(x,d,ground(x,d)-.05),rng.uniform(1.3,1.7),rng)
    for x,d,watts,toward in ((8.2,17.4,30.,(9.4,20.4)),(11.6,16.2,34.,(12.,19.)),(14.9,17.3,13.,(14.7,18.9)),(16.8,17.5,13.,(16.6,19.4)),(18.1,17.8,15.,(18.3,20.4))):
        z = ground(x,d)+(.5 if x > 18. else 0.)        # above the roofs at the last tower
        garden.light('Κάστρο • προβολείς',(x,d,z+.7),watts,.3,'ffbe78',(*toward,castle_top-.3))
    garden.light('Κάστρο • προβολείς',(14.2,21.9,castle_top+.1),14.,.2,'ffbe78',(15.9,23.2,castle_top+.9))


steps_line = Route([(9.9,11.2),(10.5,13.4),(11.9,15.4),(12.9,17.2),(13.0,18.4)])


def castle_hill(rng):
    """Grass and rock below the walls, and the long flight of steps from Agiou Nikolaou street."""
    x0, x1, d0, d1, step = 5.6, 21.8, 14.2, 29.6, .45
    nx, nd = round((x1-x0)/step), round((d1-d0)/step)
    f = Frame('Castle hill')
    for i in range(nx):
        for j in range(nd):
            x, d = x0+(i+.5)*step, d0+(j+.5)*step
            if on_hill(x,d,1.18):
                q = [(x0+(i+a)*step,d0+(j+b)*step) for a,b in ((0,0),(1,0),(1,1),(0,1))]
                f.face([(*p,town_ground(*p)-.02) for p in q],'Dry grass' if (sin(1.7*x+.8*d)+sin(2.3*d-.9*x)) > -.55 else 'Rock')
    g = Frame('Σκάλες Αγίου Νικολάου')
    # The districts leave a strip free for the stair and its trees. Carry
    # the hillside down below the landings to the lane behind the church.
    verge = Frame('Road bed')
    for i in range(18):
        for j in range(20):
            x,d = 7.75+.5*i,8.5+.5*j
            verge.face([(u,v,town_ground(u,v)-.112) for u,v in
                        ((x,d),(x+.5,d),(x+.5,d+.5),(x,d+.5))],'Dry grass')
    n = 46
    for i in range(n):
        s = steps_line.length*(i+.5)/n
        x, d = steps_line.at(s)
        z = town_ground(x,d)
        h = g.child(x,d,0.,steps_line.turn(s)-90.)
        h.box(0.,0.,z-.06,.9,steps_line.length/n*1.04,.26,'Marble')
        for e in (-1,1):
            h.box(e*.49,0.,z,.08,steps_line.length/n*1.04,.34,'Quay stone')
    for i in range(6):
        s = steps_line.length*(i+.4)/6.
        for e in (-1,1):
            x, d = steps_line.at(s,e*.78)
            if (i+(e > 0))%2:
                cypress(g.child(x,d,town_ground(x,d)),rng.uniform(.9,1.2),rng)
            else:
                lantern_post(g.child(x,d,town_ground(x,d)),.62,1,6. if i in (0,1,2,4) else None)
    spots = [steps_line.at(rng.uniform(.3,steps_line.length-.3),rng.uniform(-.3,.3)) for _ in range(14)]
    people('Σκάλες • κόσμος',[(x,d,town_ground(x,d)+.07,1) for x,d in spots],rng,.24)
    for _ in range(46):
        a, r = rng.uniform(0.,2.*pi), rng.uniform(.98,1.17)
        x, d = 13.7+6.1*r*cos(a), 22.4+4.9*r*sin(a)
        if d < 24.6 and min(hypot(x-p,d-q) for p,q in steps_line.curve) > .9 and all(hypot(x-p,d-q) > .9 for p,q in walls_line):
            (pine if rng.random() < .55 else cypress)(g.child(x,d,town_ground(x,d)),rng.uniform(.8,1.25),rng)


def odeon(rng):
    """The Roman odeon: marble seats in a half circle of brick, open to the south."""
    x, d = 18.1, 6.4
    z = .34
    f = Frame('Ρωμαϊκό Ωδείο',x,d,z,16.)
    f.box(0.,.6,-.25,6.4,5.4,.5,'Paving')
    rows, r0, tread, rise, n = 11, .8, .165, .125, 28
    def ring(a, r, h):
        return r*sin(a), r*cos(a), h
    for k in range(rows):
        r, h = r0+k*tread+(.16 if k > 5 else 0.), .1+k*rise+(.12 if k > 5 else 0.)
        for i in range(n):
            a, b = -pi/2.+pi*i/n, -pi/2.+pi*(i+1)/n
            stair = i in (4,9,14,19,23)
            f.face([ring(a,r,h-rise-.1*(k == 6)),ring(b,r,h-rise-.1*(k == 6)),ring(b,r,h),ring(a,r,h)][::-1],'Moulding')
            f.face([ring(a,r,h),ring(b,r,h),ring(b,r+tread+(.16 if k == 5 else 0.),h),ring(a,r+tread+(.16 if k == 5 else 0.),h)][::-1],'Quay stone' if stair or k == 5 else 'Seat marble')
    out, top = r0+rows*tread+.16, .1+rows*rise+.32
    for i in range(n):
        a, b = -pi/2.+pi*i/n, -pi/2.+pi*(i+1)/n
        for p,q,lo,hi,flip in ((out,out,.0,top,1),(out+.24,out+.24,-.5,top,-1)):
            f.face([ring(a,p,lo),ring(b,p,lo),ring(b,q,hi),ring(a,q,hi)][::-flip],'Roman brick')
        f.face([ring(a,out,top),ring(b,out,top),ring(b,out+.24,top),ring(a,out+.24,top)][::-1],'Roman brick')
    for s in (-1,1):
        # Retaining walls step down towards the stage.
        for k in range(4):
            u = r0+.1+(out+.12-r0)*(k+.5)/4.
            f.box(s*u,-.09,(top*(k+1)/4.)/2.,(out+.12-r0)/4.,.18,top*(k+1)/4.,'Roman brick')
    turned(f,[(r0,.02),(0.,.021)],'Marble',28,lid=False)
    f.box(0.,-.62,.09,3.4,.66,.18,'Seat marble')
    f.box(0.,-1.02,.3,4.3,.16,.6,'Roman brick')
    for i in range(7):
        g = f.child((i-3)*.56,-1.1)
        opening(g.child(0.,0.,.06),.24,.42,'Recess','Seat marble',.035,.03,6)
    for i in range(18):
        a, k = rng.uniform(-1.2,1.2), rng.randrange(1,10)
        r = r0+k*tread+(.16 if k > 5 else 0.)+.07
        g = f.child(*ring(a,r,.1+k*rise+(.12 if k > 5 else 0.)),turn=-degrees(a))
        g.tube((0.,0.,0.),(0.,0.,.1),.035,rng.choice(shirts),n=5)
        g.lump(0.,0.,.13,.024,.024,.03,'Skin',n=5,bands=2)
    f.light('Ωδείο',(0.,-.4,1.3),16.,.3,'ffc887',(0.,1.4,.5))
    g = Frame('Κήπος του ωδείου')
    for x,d,h in ((14.7,4.9,1.3),(21.6,4.6,1.5),(14.7,9.4,1.4),(22.2,7.4,1.5)):
        cypress(g.child(x,d,town_ground(x,d)-.02),h,rng)
    for x,d in ((15.5,3.9),(20.8,3.9)):
        tree(g.child(x,d,.1),'Olive',1.1,.6,rng,5,label='Crown clusters • ωδείο')
    for a,b in ((14.9,5.8),(21.2,9.2)):
        lantern_post(g.child(a,b,town_ground(a,b)),.9,1,5. if a < 16. else None)


def town_ground(x, d):
    return ground(x,d)+min(0.,fall(d))


fall = lens.recede(8.,0.,horizon,skyline+.002)


def on_hill(x, d, grow=1.):
    return ((x-13.7)/(6.2*grow))**2+((d-22.4)/(5.*grow))**2 < 1.


def ashore(x, d):
    if x < quay.x(d,5.2 if d < 14. else 2.4) or on_hill(x,d):
        return False
    return 11. > d or d > 19. or min(hypot(x-p,d-q) for p,q in steps_line.curve) > .85


def upper_town():
    town = bd.City('Πάτρα',214,near=8.,far=horizon,top=skyline+.002,level=0.,turn=.31,shrink=.42,cell=(4.7,4.),storey=.42,pitch=.31,street=.46,haze=(.03,.32),start=6.6)
    town.ground = town_ground
    town.reserve(18.1,6.9,7.4,6.6,.2)
    town.reserve(11.7,5.3,6.6,3.6)
    pantokrator = bd.domed(2.5,2.3,wall='cream',cap='slate',turrets=4,wings=1.2)
    town.put(pantokrator,14.1,11.6,.55,name='Παντοκράτορας',flood=.25)
    town.put(bd.church(2.9,spires=2,wall='cream',roof='redtile',cap='copper',head='dome',storeys=3),6.6,12.4,.5,name='Ευαγγελίστρια',flood=.25)
    town.put(bd.church(2.6,spires=2,wall='ochre',roof='redtile',cap='slate',head='dome',storeys=2),20.4,18.4,.6,name='Παντάνασσα',flood=.12)
    town.fill(lambda x,d: 'old' if 9. < x and d < 19. else 'quarter',walls=('f0e6d2','e9d8b4','dcc497','d8d2c6','e2bfa2','cf9874','f4efe4','e6c78f'),roofs=('b9603f','a65237','c0754d','8e5a44'),
              roof=('flat','flat','flat','hip'),old=('hip','hip','flat'),rise=.2,floors=None,where=ashore,fit=True,drape=True,lamps=0,lit=.34,leafy=.7,cypress=.12,trees=('44623f','547347','6b8650','3a5540'))
    town.stats()
    # Lamps in front of the churches and in a few streets, all below the eaves.
    f, spots, rng = Frame('Πάτρα • φώτα'), [(14.86,10.36),(7.22,11.26),(21.08,17.41)], Random(77)
    for _ in range(4000):
        x, d = rng.uniform(15.,27.), rng.uniform(9.,25.)
        if len(spots) < 8 and ashore(x,d) and town.plots.fits(x,d,.34,.34) and in_frame(x,d,0.,-1.) and all(hypot(x-a,d-b) > 3. for a,b in spots):
            spots.append((x,d))
    for x,d in spots:
        f.light('Πάτρα • φώτα',(x,d,town_ground(x,d)+.5),9.,.2,'ffc07a')


def paving():
    """The floor below everything, a little lower than the streets themselves."""
    f, d = Frame('Road bed'), -80.
    while d < 7.4:
        f.face([(quay.x(d,.12),d,-.02),(28.,d,-.02),(28.,d+1.,-.02),(quay.x(d+1.,.12),d+1.,-.02)],'Paving')
        d += 1.
    while d < 33.:
        f.face([(quay.x(d,.12),d,-.02),(quay.x(d,5.),d,-.02),(quay.x(d+1.,5.),d+1.,-.02),(quay.x(d+1.,.12),d+1.,-.02)],'Paving')
        if d >= 26.:
            # Carry the shore behind the last roofs. A sideways look past
            # the dome used to reveal the gulf under the end of this road.
            f.face([(quay.x(d,5.),d,-.02),(14.,d,-.14),
                    (14.,d+1.,-.14),(quay.x(d+1.,5.),d+1.,-.02)],'Dry grass')
        d += 1.


# --- Build -----------------------------------------------------------------------------------

finishes()
for name,tone,gain in (('Bridge glow','eef2f6',1.7),('Cable','eef3f8',.9)):
    bs = surface(name,tone,.45).node_tree.nodes['Principled BSDF']
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*{'night':1.,'dusk':.6}.get(phase,0.),frame)
        key(bs.inputs['Emission Color'],'default_value',color('3f86ff' if name == 'Bridge glow' else 'cfe2ff'),frame)
group('05  •  Gulf')
harbour(Random(11))
karnavali()
finish()
gulf()
mountains()
gefyra()
finish()
group('10  •  Cathedral')
cathedral()
finish()
group('12  •  Seafront')
paving()
seafront(Random(23))
train(-8.4)
old_harbour(Random(44))
cathedral_square(Random(3))
old_church()
finish()
group('14  •  Lower town')
lower_quarters(Random(7))
agiou_andreou(Random(31))
plateia(Random(5))
cross_streets(Random(17))
back_lanes(Random(29))
finish()
group('16  •  Upper town')
psila_alonia(Random(9))
arcades(Random(12))
odeon(Random(6))
castle_hill(Random(14))
castle(Random(4))
finish()
upper_town()
finish()
