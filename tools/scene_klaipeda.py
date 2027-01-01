"""Klaipėda. The barquentine Meridianas at the old-town quay of the Danė, looking south-west (229 degrees) towards the lagoon.

The eye hangs over the north bank, some 290 m from the ship. Bearings from there, and the order in the picture: the ramparts of the castle
(220 degrees) on the left, the ship (229) in the middle, the bascule bridge Biržos tiltas (235) and the ferry terminal at the mouth of the
river (236) on the right, the ferry landing on the spit (246) farther right. The horizon is the lagoon, the Curonian Spit with its pines and
dunes and a last line of the Baltic. The evening sun stands on the right, over the strait.
The distances are pressed together, and the river is turned some 25 degrees across the view, so that the ship shows her port side instead of
her bow alone. The notes give three masts, square sails forward and fore-and-aft sails behind them, 51.7 m overall, white canvas, signal
flags and white light in the rig above warm light on deck. Which way her bow points and at which bank she lies, the lines of the hull, the
shape of the bridge, the castle, the terminal and the cranes are assumptions, drawn without photographs. The market with amber and smoked
fish on the near bank, the houses, the boats and the kurėnas, a fishing boat of the lagoon with its carved weathervane, are invented.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 14., 190., 2.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import lathe, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

lot, lens = Random(1252), bd.Lens()       # the year in which the castle was founded
žemė = lens.recede(9.,0.,112.,.4205)      # one ground from the quays to the lagoon


def dydis(d):
    """How much smaller things are drawn at this depth."""
    return exp(-.01523*min(51.,max(0.,d-9.)))


def vanduo(d):
    return žemė(d)-.8*dydis(d)


for name,tone,shade in (
        ('Balta','f6f3ea','dfd8ca'), ('Kreminė','efe2c4','d2bf98'), ('Ochra','e3b769','c3934a'), ('Žalsva','c3d3b0','a0b38c'), ('Rausva','e4b99c','c69378'), ('Melsva','bccbd1','9aacb5'),
        ('Grindinys','9c948a','6f6a64'), ('Plokštės','c3bbae','a0968a'), ('Aikštė','b9a996','94846f'), ('Takas','b0705a','8c5444'), ('Žvyras','d6c8aa','b3a384'), ('Granitas','aeaaa3','85827d'),
        ('Pieva','84a04f','5f7d39'), ('Pieva šviesi','97b05b','6f8c42'), ('Akmuo','b2aa9c','888075'), ('Kiemai','bcaea6','a1948c'), ('Lentos','b1946c','85693f'), ('Smėlis','e2d2a8','c4b183')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
city_paving(material('Plokštės'),.66,.44,.2)
city_paving(material('Grindinys'),.3,.2,.6)
city_paving(material('Aikštė'),.42,.28,.35)
for name,tone,shade in (('Plytos','ab563b','7c3828'), ('Plytos tamsios','8d4736','633026'), ('Plytos šviesios','bf7a55','965539'), ('Krantinės mūras','a19a90','726d68')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Čerpės','c4603d','914229'), ('Čerpės senos','ab5a3e','7d402c'), ('Čerpės tamsios','8e4836','653125'), ('Čerpės šviesios','cf7852','a05538')):
    city_pantiles(name,tone,shade,rib=.17,course=.13)
for name,tone,rough,metal in (
        ('Sija','45342b',.75,0.), ('Sija ruda','5d4130',.75,0.), ('Geležis','2c3335',.45,.35), ('Ąžuolas','8a6240',.6,0.), ('Stiebas','c08a50',.42,0.), ('Lakas','8c4a26',.35,0.), ('Virvė','4a443c',.8,0.),
        ('Korpusas','f3ecdc',.42,0.), ('Juosta','5b7d95',.45,0.), ('Dugnas','7d302a',.5,0.), ('Auksas','efbe58',.3,.6), ('Cinkas','9aa3a8',.45,.2), ('Guma','26282b',.8,0.),
        ('Raudona','c33a2c',.5,0.), ('Mėlyna','2f5f8f',.5,0.), ('Jūros','2f6f7c',.5,0.), ('Geltona','e6b03c',.5,0.), ('Žalia','3f7d57',.5,0.), ('Audinys','fbf6ea',.75,0.),
        ('Plienas','8ba0a6',.45,.15), ('Derva','3a2f29',.6,0.), ('Varis','7fae9e',.5,.3)):
    surface(name,tone,rough,metal)


def švytėjimas(name, tone, stiklas=None, **jėga):
    """A surface that shines by itself, with a strength for each time of day. stiklas is its colour without the light."""
    mat = surface(name,tone,.6 if stiklas is None else .3,0,None,1.)
    if stiklas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(stiklas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',jėga[m],f)


švytėjimas('Šviesus langas','ffb868',day=.12,evening=.8,dusk=1.1,night=1.,dawn=.6)
švytėjimas('Lemputė','ffd9a0','f3e6cc',day=.05,evening=1.2,dusk=3.,night=3.4,dawn=1.)
švytėjimas('Gintaras','ff8a1c','e07a18',day=.2,evening=.6,dusk=.8,night=.9,dawn=.4)
for name,tone in (('Drobė','fbf8f0'),('Drobė šviesi','f1ecdf'),('Drobė ruda','cf9460'),('Drobė ruda siūlė','bf8250')):
    # Canvas lets some of the light through. At night the lamps on deck light it.
    mat = foliage(name,tone)
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('eef0f6')
    for f,m in moments:
        key(shader.inputs['Emission Strength'],'default_value',dict(night=.2,dusk=.1).get(m,0.),f)
stiklai = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
vasara = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
plaukai = ('49342a','322a23','c9a279')


class Rėmas(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.kampas = turn+(into.kampas if isinstance(into,Rėmas) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Rėmas) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def žingsniai(a, b, žingsnis):
    n = max(1,round(abs(b-a)/žingsnis))
    return [a+(b-a)*i/n for i in range(n+1)]


class Krantas:
    """A shore as a line of points with the land on its left."""
    def __init__(self, taškai, apvalinti=4):
        for _ in range(apvalinti):        # cut the corners until they are round
            taškai = [taškai[0],*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(taškai,taškai[1:]) for t in (.25,.75)],taškai[-1]]
        self.taškai, self.kelias = taškai, [0.]
        for a,b in zip(taškai,taškai[1:]):
            self.kelias.append(self.kelias[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.ilgis = self.kelias[-1]
        self.A = np.array(taškai)

    def at(self, s, o=0.):
        """The point o metres inland after s metres, and the course there."""
        def op(s):
            s = min(max(s,0.),self.ilgis)
            i = min(bisect_right(self.kelias,s)-1,len(self.taškai)-2)
            t = (s-self.kelias[i])/max(1e-6,self.kelias[i+1]-self.kelias[i])
            (x,d), (X,D) = self.taškai[i:i+2]
            return x+(X-x)*t, d+(D-d)*t
        (x,d), (X,D), (p,q) = op(s-.3), op(s+.3), op(s)
        a = atan2(D-d,X-x)
        return p-o*sin(a), q+o*cos(a), a

    def ties(self, d=None, x=None, nuo=0.):
        """How far along the way it first reaches a depth or a distance from the middle."""
        k, tikslas = (1,d) if x is None else (0,x)
        for a,b,s,t in zip(self.taškai,self.taškai[1:],self.kelias,self.kelias[1:]):
            if t > nuo and min(a[k],b[k]) <= tikslas <= max(a[k],b[k]) and a[k] != b[k]:
                return s+(t-s)*(tikslas-a[k])/(b[k]-a[k])
        return min((abs(p[k]-tikslas),s) for p,s in zip(self.taškai,self.kelias))[1]

    def toli(self, x, d):
        """Distance from the water, negative beyond the shore. Takes arrays too."""
        P = np.stack(np.broadcast_arrays(x,d),-1).astype(float)[...,None,:]
        a, e = self.A[:-1], self.A[1:]-self.A[:-1]
        t = np.clip(((P-a)*e).sum(-1)/np.maximum((e*e).sum(-1),1e-9),0.,1.)
        r = P-a-t[...,None]*e
        w = np.hypot(r[...,0],r[...,1])
        i = w.argmin(-1)
        kraštas = e[...,0]*r[...,1]-e[...,1]*r[...,0]
        return np.take_along_axis(w*np.sign(kraštas),i[...,None],-1)[...,0]


group('09  •  Danė')
SX, SD, KURSAS = -.45, 0., radians(40.)   # the middle of the ship, and how far the quay turns away from the picture plane
MARIOS = 92.                              # the painted lagoon begins here
ax, ad = cos(KURSAS), sin(KURSAS)
prie = lambda t, o=0.: (SX+ax*t-ad*o,SD+ad*t+ax*o)      # t metres along the ship towards her stern, o metres towards the town
kairė = Krantas([(-60.,-19.),(-40.,-16.),(-28.,-13.4),(-20.,-10.8),(-14.2,-8.),prie(-10.5,2.),prie(-7.,2.),prie(0.,2.),prie(6.,2.),prie(8.6,2.),(6.8,9.4),(7.3,12.4),(6.9,17.),(5.8,22.),(4.9,26.),
                 (4.,32.),(3.,38.),(1.6,42.6),(-1.,45.6),(-6.,47.6),(-15.,48.8),(-30.,51.),(-62.,55.)],3)
dešinė = Krantas([(62.,60.),(42.,57.),(26.,54.),(15.,51.6),(10.,49.),(9.1,45.),(9.9,40.6),(11.1,35.),(12.4,29.),(13.1,24.),(14.2,17.),(14.5,9.5),(13.4,2.),(11.,-5.),(7.8,-11.6),(4.6,-18.),
                  (1.9,-25.),(-.4,-33.),(-2.5,-42.),(-3.9,-52.),(-4.9,-64.),(-5.7,-86.)],3)
kontūras = [*kairė.taškai,(-62.,MARIOS),(62.,MARIOS),*dešinė.taškai,(-62.,-86.)]
griovys = []                              # the outer and the inner edge of the castle moat, filled in below


def viduje(X, D, kraštas):
    """Which of the points lie within an outline."""
    viduj = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(kraštas,kraštas[1:]+kraštas[:1]):
        if d != q:
            viduj ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return viduj


def vandenyje(X, D):
    w = viduje(X,D,kontūras)
    return w | (viduje(X,D,griovys[0]) & ~viduje(X,D,griovys[1])) if griovys else w


PLAUKIA = []                              # boats under way: bow, course, length, half width and strength of the wake


def banga(x, d):
    h = np.sin(.9*x+.5*d)+.5*np.sin(.3*x-1.1*d)
    return .009*np.cos(1.9*x-.7*d+h)+.005*np.sin(4.1*x+1.3*d+.6*h)+.003*np.sin(2.3*x-6.2*d)


def putos(x, d):
    """Foam along the bow waves and behind the stern of the boats under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,jėga in PLAUKIA:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        po = np.maximum(e-L,0.)
        nosis = np.exp(-((t-b-.2*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1*L))*(e > 0)
        galas = .8*np.exp(-(t/(.6*b+.05*po))**2)*np.exp(-po/(.9*L))*(e > .9*L)
        f = np.maximum(f,jėga*np.maximum(nosis,galas))
    return f


def lieti_vandenį():
    ds = [-86.]
    while ds[-1] < MARIOS:                # the cells grow with the distance
        ds.append(min(MARIOS,ds[-1]+.27*(1.+max(0.,ds[-1]-6.)/26.)))
    ds, us = np.array(ds), np.arange(-88,89)
    pločiai = np.maximum(.30,.30*(1.+np.maximum(0.,ds-6.)/34.))
    X, D = us[:,None]*pločiai[None,:], np.broadcast_to(ds,(len(us),len(ds)))
    N = vandenyje(X,D)
    # The moat is little wider than two of the distant water cells. Carry
    # the last row under its stone lining, including the pointed bastions.
    moat = N & (np.hypot((X-PILIS[0])/1.18,D-PILIS[1]) < 11.)
    N[1:] |= moat[:-1]
    N[:-1] |= moat[1:]
    N[:,1:] |= moat[:,:-1]
    N[:,:-1] |= moat[:,1:]
    i, j = np.nonzero(N[:-1,:-1]|N[1:,:-1]|N[1:,1:]|N[:-1,1:])
    n = len(ds)
    kampai = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, atgal = np.unique(kampai,return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    F = putos(x,d)
    lygis = {float(b): vanduo(float(b)) for b in ds}
    points = [xyz(float(a),float(b),lygis[float(b)]+float(h)) for a,b,h in zip(x,d,banga(x,d)*np.clip(1.4-d/60.,.3,1.)+.02*F)]
    ob = mesh('Danė',points,atgal.reshape(-1,4).tolist(),'Fjord',True)
    u = x*np.array([lens.scale(float(b),lygis[float(b)]) for b in d])
    šviesa = lambda vieta: np.exp(-((u-vieta)/(.8+.03*np.maximum(0.,-d)))**2)*np.clip((d+40.)/40.,0.,1.)
    for label,vertė in (('Putos',F),('Vakaras',šviesa(SAULĖ)),('Rytas',šviesa(-SAULĖ)*np.clip((d-6.)/20.,0.,1.)),('Toli',np.clip((d-8.)/84.,0.,1.))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',vertė.astype(np.float32))


SAULĖ = 7.                                # the evening sun stands this far to the right in the frame, the dawn sun to the left
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f4a55'), color('548a93')


def mazgas(rūšis, *įvestys, **savybės):
    """A shader node with its inputs: numbers, colours or outputs of other nodes."""
    k = nt.nodes.new('ShaderNode'+rūšis)
    for vardas,vertė in savybės.items():
        setattr(k,vardas,vertė)
    for i,vertė in enumerate(įvestys):
        if hasattr(vertė,'node'):
            nt.links.new(vertė,k.inputs[i])
        elif vertė is not None:
            k.inputs[i].default_value = vertė
    return k


def grūdai(mastelis, nuo, iki):
    """Noise that breaks foam and light into flecks."""
    kur = mazgas('VectorMath',mazgas('NewGeometry').outputs['Position'],mastelis,operation='MULTIPLY')
    triukšmas = mazgas('TexNoise',kur.outputs[0])
    triukšmas.inputs['Scale'].default_value, triukšmas.inputs['Detail'].default_value = 1., 2.6
    return mazgas('MapRange',triukšmas.outputs[0],nuo,iki).outputs[0]


takas = []                                # the low sun leaves a path on the water, on the other side at dawn
for label,dalis in (('Vakaras',dict(evening=1.1,dusk=.12)),('Rytas',dict(dawn=.6))):
    k = mazgas('Math',mazgas('Attribute',attribute_name=label).outputs['Fac'],0.,operation='MULTIPLY')
    for f,m in moments:
        key(k.inputs[1],'default_value',dalis.get(m,0.),f)
    takas.append(k.outputs[0])
nt.links.new(mazgas('Math',mazgas('Math',*takas,operation='ADD').outputs[0],grūdai((1.5,4.2,1.),.5,.68),operation='MULTIPLY').outputs[0],shader.inputs['Emission Strength'])
shader.inputs['Emission Color'].default_value = color('ffc98a')
baltos = mazgas('BsdfDiffuse',color('eef6f5'))
mišinys = mazgas('MixShader',mazgas('Math',mazgas('Attribute',attribute_name='Putos').outputs['Fac'],grūdai((4.6,4.6,1.),.24,.64),operation='MULTIPLY').outputs[0],shader.outputs[0],baltos.outputs[0])
nt.links.new(mišinys.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


ribos = []                                # lines along which the paving changes
EILĖS = ((-19.,12.8),(-33.4,11.8),(-47.6,10.4),(-61.6,9.2))              # the rows of houses on the right: depth of their middle, left end
TURGUS = 11.6                             # the market is this wide, from the water
town = bd.City('Senamiestis',1252,near=9.,far=60.,top=.4365,level=0.,turn=.52,shrink=.46,cell=(8.6,7.),storey=.8,pitch=.5,street=.62,warp=.2,haze=(.03,.38),sky=.1,start=4.)
town.base = lambda d: žemė(d)-.03
PILIS = -11.4, 33.6                       # the middle of the castle


def mieste(x, d):
    """Where the streets of the town kit lie. They bring their own floor."""
    k, r = kairė.toli(x,d), dešinė.toli(x,d)
    return (k > 8.6) & (d > 13.) & (np.asarray(x) < 8.) & (np.hypot((np.asarray(x)-PILIS[0])/1.15,np.asarray(d)-PILIS[1]) > 8.6) & ~aikštėje(x,d) | (r > 4.) & (d > 24.) & (np.asarray(x) > 8.)


def aikštėje(x, d):
    """The open square between the first houses and the ramparts."""
    x, d = np.asarray(x), np.asarray(d)
    return (np.abs(x+10.6) < 5.4) & (d > 6.) & (d < 30.)


def danga(x, d):
    """The paving at a place."""
    k, r = float(kairė.toli(x,d)), float(dešinė.toli(x,d))
    if k > 0.:
        if k < .34:
            return 'Granitas'
        if d > 28. and hypot((x-PILIS[0])/1.15,d-PILIS[1]) < 9.:
            return 'Pieva'
        if k < 2.3:
            return 'Plokštės'
        return 'Aikštė' if aikštėje(x,d) else 'Grindinys'
    if r < .34:
        return 'Granitas'
    if r < 2.:
        return 'Plokštės'
    if r < 2.95:
        return 'Takas'
    for e,x0 in EILĖS:                    # a lane before every row of houses
        if e-5. < d < e-2. and x > x0-1.4:
            return 'Plokštės' if d > e-2.8 else 'Grindinys'
    if d < -14.:
        return 'Aikštė' if r < TURGUS else 'Pieva'
    return 'Žvyras' if 6.6 < r < 7.7 else 'Pieva'


def kloti():
    """The land from the shores to the streets of the town, cut along every change of paving."""
    from mathutils.geometry import delaunay_2d_cdt
    linijos = [kontūras+kontūras[:1],*(g+g[:1] for g in griovys),*ribos]
    taškai, briaunos = [], []
    for linija in linijos:
        k = len(taškai)
        taškai.extend(Vector(p) for p in linija)
        briaunos.extend((k+i,k+i+1) for i in range(len(linija)-1))
    for j,d in enumerate(np.arange(-84.,64.,1.6)):
        taškai.extend(Vector((x+.8*(j%2),d)) for x in np.arange(-44.,44.,1.6))
    vs, _, fs, *_ = delaunay_2d_cdt(taškai,briaunos,[],0,1e-4)
    P = np.array([v[:] for v in vs])
    F = np.array(fs)
    x, d = P[F].mean(1).T
    k = np.maximum(kairė.toli(x,d),dešinė.toli(x,d))
    sausa, miestas = ~vandenyje(x,d) & (np.abs(x) < 43.) & (d > -86.) & (d < 63.) & (k < 34.), mieste(x,d-1.)
    p, žemiau = city_parts(), city_parts()
    for f in F[sausa & ~miestas]:
        a, b = P[f].mean(0)
        p.face([(float(u),float(v),žemė(float(v))) for u,v in P[f]],danga(a,b))
    for f in F[sausa & miestas]:          # shows in the gaps between the blocks of the town
        žemiau.face([(float(u),float(v),žemė(float(v))-.24) for u,v in P[f]],'Kiemai')
    p.draw('Road bed',0,0,0)
    žemiau.draw('Gravel',0,0,0)


def juosta(krantas, s0, s1, *atstumai):
    """Cut the paving at these distances from the water."""
    for o in atstumai:
        ribos.append([krantas.at(s,o)[:2] for s in žingsniai(s0,s1,.8)])


K0, K1 = kairė.ties(x=-34.), kairė.ties(d=49.)
D0, D1 = dešinė.ties(d=47.), dešinė.ilgis-1.
juosta(kairė,K0,K1,.34,2.3)
juosta(dešinė,D0,D1,.34,2.,2.95,6.6,7.7,TURGUS)
ribos.append([(5.,-14.),(24.,-14.)])
for e,x0 in EILĖS:
    ribos += [[(x0-1.4,e-o),(43.,e-o)] for o in (5.,2.8,2.)]+[[(x0-1.4,e-5.),(x0-1.4,e-2.)]]
mūras = city_parts()
for krantas,s0,s1 in ((kairė,kairė.ties(x=-40.),kairė.ties(x=-32.,nuo=K1)),(dešinė,dešinė.ties(x=34.),dešinė.ilgis)):         # the quay walls and a kerb on top
    ss = žingsniai(s0,s1,.8)
    for a,b in zip(ss,ss[1:]):
        (x,d,_), (X,D,_), (p,q,_), (P,Q,_), (e,f,_), (E,F,_) = (krantas.at(s,o) for s,o in ((a,0.),(b,0.),(a,-.05),(b,-.05),(a,.24),(b,.24)))
        k, z, Z = dydis(d), žemė(d), žemė(D)
        mūras.face([(x,d,vanduo(d)-.45),(X,D,vanduo(D)-.45),(X,D,Z-.06*k),(x,d,z-.06*k)],'Krantinės mūras')
        mūras.face([(p,q,z-.08*k),(P,Q,Z-.08*k),(P,Q,Z+.07*k),(p,q,z+.07*k)],'Akmuo')
        mūras.face([(p,q,z+.07*k),(P,Q,Z+.07*k),(E,F,Z+.07*k),(e,f,z+.07*k)],'Akmuo')
        mūras.face([(e,f,z+.07*k),(E,F,Z+.07*k),(E,F,Z-.02),(e,f,z-.02)],'Akmuo')
mūras.draw('Krantinių mūrai',0,0,0)


group('10  •  Dalys')
def matomos(q, w, l, riba=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.point(0.,0.)[0]/distance
    for k in range(4):
        a = q.kampas+k*pi/2
        if cos(a)-X*sin(a) > riba:
            yield Rėmas(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def skydas(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def sija(f, a, b, t, y, m):
    """A timber from a to b, both (u, z), in the plane v = y."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n, e = -(b[1]-a[1])/l*t/2, (b[0]-a[0])/l*t/2
    f.face([(a[0]-n,y,a[1]-e),(b[0]-n,y,b[1]-e),(b[0]+n,y,b[1]+e),(a[0]+n,y,a[1]+e)],m)


def langas(f, u, y, z, w, h, rėmas='Balta', fijn=1, stiklas=None, langinės=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .035
    skydas(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.02,rėmas)
    skydas(f,u-w/2,u+w/2,z,z+h,y-.03,stiklas or lot.choice(stiklai))
    if fijn > 1:
        f.block(u,y-.05,z-.055,w+.14,.09,.035,rėmas)
        skydas(f,u+.04*w-.014,u+.04*w+.014,z,z+h,y-.038,rėmas)
        skydas(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.028,y-.041,rėmas)
    if langinės:
        for t in (-1,1):
            c = u+t*(.75*w+.014)
            skydas(f,c-.2*w,c+.2*w,z-.02,z+h+.02,y-.026,langinės)


def dvišlaitis(q, u, v, w, l, h, rise, stogas, siena=None, over=.09, turn=0., *, inset=.12):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Rėmas(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],stogas)
        r.face([(t*(a+over),t*b,-k*over-.07),(t*(a+over),-t*b,-k*over-.07),(0,-t*b,rise-.07),(0,t*b,rise-.07)],'Sija')
        for e in (-1,1):                  # the verge
            r.face([(t*(a+over),e*b,-k*over-.07),(0,e*b,rise-.07),(0,e*b,rise+.01),(t*(a+over),e*b,-k*over+.01)][::t*e],'Sija')
        if siena:
            r.face([(t*a,t*(b-inset),0),(-t*a,t*(b-inset),0),(0,t*(b-inset),rise-.04)],siena)
        if inset < .05:
            # Close the ends of the tiles along the long eave, below the verge.
            x = t*(a+over)
            r.face([(x,-t*b,-k*over-.07),(x,t*b,-k*over-.07),
                    (x,t*b,-k*over),(x,-t*b,-k*over)],'Sija')
    r.tube((0,-b,rise),(0,b,rise),.05,stogas,n=5)


def keturšlaitis(q, w, l, h, rise, stogas, over=.1):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-.85*b), max(.03,b-.85*a)
    pėda = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.06) for u,v in pėda],[(u,v,h) for u,v in pėda],[(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],stogas)


def kaminas(q, u, v, z0, z1, w=.3):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,lot.choice(('Plytos','Plytos tamsios','Plytos šviesios')))
    q.block(u,v,z1,w*1.25,w*1.5,.07,'Akmuo')
    for s in (-1,1):
        q.block(u,v+s*.09,z1+.1,.1,.1,.14,'Čerpės senos')


def stoglangis(q, u, v0, t, h, k, w, f, siena, stogas):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    gale = v+f/k
    skydas(q,u-w/2,u+w/2,z,z+f,v,'Balta')
    langas(q,u,v,z+.18*f,.66*w,.64*f)
    q.face([(u+w/2,v,z),(u+w/2,gale,z+f),(u+w/2,v,z+f)],siena)
    q.face([(u-w/2,v,z+f),(u-w/2,gale,z+f),(u-w/2,v,z)],siena)
    keteros = f+.42*w                     # a small gable of its own
    q.face([(u-w/2,v,z+f),(u+w/2,v,z+f),(u,v,z+keteros)],siena)
    for t_ in (-1,1):
        q.face([(u+t_*(w/2+.07),v-.09,z+f-.05),(u+t_*(w/2+.07),gale+.05,z+f-.05),(u,v+keteros/k,z+keteros+.03),(u,v-.09,z+keteros+.03)][::t_],stogas)


def žmogus(q, u, v, z, rūbas, h=.6, kepurė=None):
    """Someone on board or on the quay."""
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,rūbas,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,kepurė or lot.choice(plaukai),.06*h,n=6)


šviesos, vėliavos = [], []


group('11  •  Meridianas')
L, B = 15.5, 3.3                          # length and beam of the hull. One metre of the real ship is .37 here
STOTYS = (-.5,-.485,-.45,-.39,-.3,-.17,0.,.15,.27,.36,.42,.46,.485,.5)


def bortas(t):
    """The sheer: height of the rail above the water, t from the stern at -.5 to the bow at .5."""
    return 1.02+.86*max(0.,(t+.02)/.52)**2.1+.42*max(0.,(-t-.06)/.44)**2


def korpusas(q):
    """A white hull with a clipper bow, a counter stern and a blue band under the rail."""
    def plotis(t, k):
        """Half the beam at a station. k runs from 0 at the water line to 1 at the rail."""
        nosis = (1-max(0.,(t-.02)/.48)**(1.75+1.1*k))**(.95-.3*k)
        galas = 1-(.96-.56*k)*max(0.,(-t-.12)/.38)**(1.7+.7*k)
        return max(.018,.5*B*(.93+.07*k)*nosis*galas)

    def žiedas(k, z):
        ilgis = (lambda t: t*L*(.885+.115*k)+(.12+.02*k if t < 0 else 0.)*(1-k))
        šonas = [(ilgis(t),plotis(t,k),z(t)) for t in STOTYS]
        return [(u,-v,h) for u,v,h in šonas]+šonas[::-1]
    lygiai = [(0.,lambda t: -.3,'Dugnas'),(.12,lambda t: .1,'Dugnas'),(.16,lambda t: .15,'Korpusas'),(.4,lambda t: .4*bortas(t),'Korpusas'),(.62,lambda t: .64*bortas(t),'Korpusas'),(.8,lambda t: .79*bortas(t),'Juosta'),
              (.83,lambda t: .815*bortas(t),'Auksas'),(.98,lambda t: .97*bortas(t),'Korpusas')]
    for (k,z,_),(K,Z,m) in zip(lygiai,lygiai[1:]):
        rings(q,[žiedas(k,z),žiedas(K,Z)],m,False)
    viršus = žiedas(1.,bortas)
    rings(q,[žiedas(.98,lambda t: .97*bortas(t)),[(u,1.03*v,z) for u,v,z in viršus],[(u,1.03*v,z+.05) for u,v,z in viršus],[(.992*u,.93*v,z+.05) for u,v,z in viršus],[(.99*u,.92*v,z-.32) for u,v,z in viršus]],'Lakas',False)
    for a,b in zip(STOTYS,STOTYS[1:]):
        denis = [(t*L*.99,s*.92*plotis(t,1.),bortas(t)-.3) for t,s in ((a,-1),(b,-1),(b,1),(a,1))]
        q.face(denis,'Lentos')
    for t in (-.34,-.27,-.2,-.13,-.06,.01,.08,.15,.22,.29):             # portholes
        for s in (-1,1):
            u, v, z = t*L*.955, s*(plotis(t,.45)+.012), .47*bortas(t)
            q.tube((u,v-s*.03,z),(u,v,z),.075,'Auksas',n=8)
            q.tube((u,v-s*.02,z),(u,v+s*.008,z),.055,'Šviesus langas',n=8)
    for s in (-1,1):                      # carving at the bow and the anchor
        a, b = [(t*L*.985,s*(plotis(t,.9)+.02),.9*bortas(t)) for t in (.44,.492)]
        q.tube(a,b,.03,'Auksas',.012,n=4)
        u, v, z = .4*L, s*(plotis(.4,.7)+.06), .66*bortas(.4)
        q.tube((u,v,z),(u-.06,v,z-.46),.03,'Geležis',n=5)
        q.tube((u-.2,v,z-.4),(u+.08,v,z-.46),.028,'Geležis',n=5)
    return plotis


def burė(q, a, b, c, e, pūsti, n=9, k=8, kryptis=(0.,1.,0.), lenkti=0., audinys=('Drobė','Drobė šviesi')):
    """A sail between tack a, clew b, peak c and throat e, filled by the wind along kryptis. Its cloths run upright."""
    def op(s, t):
        g = pūsti*4*s*(1-s)*(.42+.58*sin(pi*min(1.,.16+.84*t)))
        p = [(A*(1-s)+B_*s)*(1-t)+(E*(1-s)+C_*s)*t+g*w for A,B_,C_,E,w in zip(a,b,c,e,kryptis)]
        p[2] += lenkti*4*s*(1-s)*(1-t)    # the foot rises in the middle
        return p
    for i in range(n):
        for j in range(k):
            keturi = op(i/n,j/k), op((i+1)/n,j/k), op((i+1)/n,(j+1)/k), op(i/n,(j+1)/k)
            for x,r in ((.009,1),(-.009,-1)):
                q.face([tuple(p+x*w for p,w in zip(P,kryptis)) for P in keturi][::r],audinys[i%3 == 2])


def takelažas(q):
    """Masts, yards, sails and lines. +u is the bow, +v the port side, which looks at the viewer."""
    virvė = lambda a, b, r=.011: q.tube(a,b,r,'Virvė',n=3)
    z0 = .7
    stiebai = {'fokas':(4.15,10.7,4.7),'grotas':(-.15,11.1,5.4),'bizanė':(-4.3,10.1,4.9)}
    for u,H,g in stiebai.values():
        q.vertical(u,0,z0,.62*H,.13,'Stiebas',.1,n=9)
        q.vertical(u+.06,0,.57*H,.86*H,.085,'Stiebas',.06,n=8)
        q.vertical(u+.06,0,.84*H,H,.055,'Balta',.03,n=7)
        q.block(u+.04,0,.6*H,.36,.62,.05,'Lakas')                          # the top
        lathe(q,u+.06,0,[(H,.05),(H+.03,.065),(H+.07,.05),(H+.09,.01)],'Auksas',7)
        for s in (-1,1):                                                   # shrouds and ratlines
            galai = [(u-.12-.34*i,s*(.5*B*.99),bortas((u-.3)/L)+.02) for i in range(4)]
            for i,g_ in enumerate(galai):
                virvė(g_,(u,s*.1,.6*H),.013)
            virvė(galai[-1],(u+.05,0,.9*H),.009)
            for i in range(1,13):
                t = i/13.5
                p, r = ([a+(b-a)*t for a,b in zip(g_,(u,s*.1,.6*H))] for g_ in (galai[0],galai[-1]))
                virvė(p,r,.007)
    # The foremast carries four square sails, braced round so that they face the viewer.
    F = 4.15
    rėjos = ((4.62,5.4,50.),(5.6,4.9,48.),(7.1,4.3,45.),(8.7,3.4,42.),(9.95,2.5,40.))
    galas = lambda i, s, k=1.: (F+.13-sin(radians(rėjos[i][2]))*s*k*rėjos[i][1]/2,cos(radians(rėjos[i][2]))*s*k*rėjos[i][1]/2+.05,rėjos[i][0])
    for i,(z,l,a) in enumerate(rėjos):
        for s in (-1,1):
            q.tube((F+.13,.05,z),galas(i,s),.065-.008*i,'Lakas',.03,n=6)
            virvė(galas(i,s,.97),(F+.05,0,z+1.05 if i < 4 else 10.7),.008)
    for i in range(5):
        a = radians(rėjos[i][2])
        w = cos(a), sin(a), 0.            # to leeward: forward and to port
        viršus = [galas(i,s,.93) for s in (-1,1)]
        if i:
            apačia = [galas(i-1,s,.93) for s in (-1,1)]
            zb = .13
        else:                             # the course ends above the deck
            apačia = [(p[0]+.28*w[0],p[1]+.28*w[1],2.55) for p in viršus]
            zb = 0.
        b_, a_ = [(p[0],p[1],p[2]+zb) for p in apačia]
        c_, e_ = [(p[0],p[1],p[2]-.06) for p in viršus][1], [(p[0],p[1],p[2]-.06) for p in viršus][0]
        burė(q,b_,a_,c_,e_,(.62,.3,.46,.44,.32)[i],10,8 if i in (0,2) else 5,w,(.42,.1,.16,.16,.12)[i])
    # Gaff sails with topsails on the main and the mizzen, their booms let out to port.
    for (u,H,g),ilgis,zb,giko,zg in ((stiebai['grotas'],3.75,2.1,11.,6.5),(stiebai['bizanė'],4.3,2.2,13.,5.9)):
        a, e = radians(giko), radians(giko+7)
        nuo = lambda l, z, k: (u-.12-l*cos(k),l*sin(k),z)
        gafelis = .74*ilgis
        q.tube(nuo(0.,zb,a),nuo(ilgis,zb+.12,a),.07,'Stiebas',.045,n=6)
        q.tube(nuo(0.,zg,e),nuo(gafelis,zg+.62*gafelis,e),.055,'Stiebas',.03,n=6)
        virvė(nuo(ilgis,zb+.12,a),nuo(gafelis,zg+.62*gafelis,e),.008)
        virvė(nuo(gafelis*.6,zg+.37*gafelis,e),(u,0,.82*H),.008)
        virvė(nuo(.8*ilgis,zb+.1,a),(u-.8*ilgis,0,1.),.012)
        burė(q,nuo(.06,zb+.12,a),nuo(.95*ilgis,zb+.24,a),nuo(.95*gafelis,zg+.57*gafelis,e),nuo(.05,zg-.04,e),.42,10,9)
        burė(q,nuo(.04,zg+.18,e),nuo(.93*gafelis,zg+.64*gafelis,e),(u-.02,.04,.95*H),(u-.04,.03,.955*H),.2,6,6)
        x = nuo(gafelis,zg+.62*gafelis,e)
        if zg == 5.9:
            vėliavos.append((*q.point(*x),.95,('f2c230','2f7a4c','b9352f')))
    # Staysails between the masts, jibs over the bowsprit.
    N = L/2+3.1                           # the end of the bowsprit
    q.tube((.42*L,0,1.72),(N,0,2.62),.1,'Stiebas',.05,n=8)
    q.tube((L/2+1.6,0,2.2),(L/2+1.5,0,1.35),.03,'Stiebas',n=5)              # dolphin striker
    for a,b in (((L/2+1.5,0,1.35),(N-.1,0,2.58)),((L/2+1.5,0,1.35),(.485*L,0,.7))):
        virvė(a,b)
    štagai = (((F+.08,0,5.),(.49*L,0,1.95)),((F+.08,0,7.4),(L/2+1.5,0,2.24)),((F+.08,0,9.2),(N-.12,0,2.62)),((F+.08,0,10.5),(N-.05,0,2.66)),
              ((-.1,0,6.7),(3.7,0,1.6)),((-.1,0,9.6),(F-.05,0,6.6)),((-4.2,0,6.1),(-.3,0,2.)),((-4.2,0,9.),(-.2,0,7.)),((F,0,10.6),(-.1,0,10.9)),((-.1,0,10.9),(-4.25,0,9.9)))
    for a,b in štagai:
        virvė(a,b)
    kelyje = lambda š, t: tuple(p+(r-p)*t for p,r in zip(*štagai[š]))
    for š,t0,t1,gale,pūsti in ((0,.93,.12,(F+.9,.62,2.05),.2),(1,.95,.1,(F+1.35,.74,2.5),.3),(2,.96,.08,(F+2.1,.72,3.1),.32),(4,.86,.08,(.55,.5,2.2),.26),(5,.9,.06,(.35,.34,6.35),.2),(6,.88,.1,(-3.5,.46,2.6),.24)):
        a, c = kelyje(š,t0), kelyje(š,t1)
        burė(q,a,gale,c,c,pūsti,6,7)
    # Dressed overall: signal flags and small lamps from the bowsprit over the trucks to the stern.
    linija = [(N,0,2.7),(F+.06,0,10.78),(-.09,0,11.18),(-4.24,0,10.18),(-L/2-.2,0,2.1)]
    signalai = ('c33a2c','f6f3ea','2f5f8f','e6b03c','f6f3ea','c33a2c','2c3335','e6b03c','2f5f8f')
    for i,(a,b) in enumerate(zip(linija,linija[1:])):
        l = sqrt(sum((q_-p)**2 for p,q_ in zip(a,b)))
        op = lambda t: tuple(p+(r-p)*t-(.045*l*4*t*(1-t) if k == 2 else 0.) for k,(p,r) in enumerate(zip(a,b)))
        n = round(l/.4)
        for j in range(8):
            virvė(op(j/8),op((j+1)/8),.009)
        for j in range(n):
            t0, t1 = (j+.2)/n, (j+.82)/n
            (u0,v0,w0), (u1,v1,w1) = op(t0), op(t1)
            m, M_ = signalai[(3*j+i)%9], signalai[(3*j+i+4)%9]
            uh = (0.,-.2) if abs(w1-w0) < abs(u1-u0) else (-.2 if u1 > u0 else .2,0.)
            uh = (.2*(1 if i == 0 else -1),0.) if i in (0,3) else uh
            for e,r in ((.006,1),(-.006,-1)):
                for s0,s1,ton in ((0.,.5,m),(.5,1.,M_ if j%2 else m)):
                    q.face([(u0+uh[0]*s0,v0+e,w0+uh[1]*s0),(u1+uh[0]*s0,v1+e,w1+uh[1]*s0),(u1+uh[0]*s1,v1+e,w1+uh[1]*s1),(u0+uh[0]*s1,v0+e,w0+uh[1]*s1)][::r],ton)
            q.block(*op((j+.02)/n),.05,.05,.05,'Lemputė')
    return stiebai


def antstatai(q):
    """Deckhouses of varnished wood with lit windows, tables under small awnings, boats and rings."""
    def namelis(u0, u1, b, z, h, m, stogas, n):
        u, l = (u0+u1)/2, u1-u0
        q.block(u,0,z+h/2,l,b,h,m)
        q.block(u,0,z+h+.03,l+.16,b+.18,.06,stogas)
        for f,span,uit,k in ((Rėmas(q,u,0,z,k*pi/2),l if k%2 == 0 else b,(b if k%2 == 0 else l)/2,k) for k in range(4)):
            m_ = n if k%2 == 0 else 2
            for i in range(m_):
                langas(f,((i+.5)/m_-.5)*.92*span,-uit,.36*h,.6*span/m_,.4*h,'Balta',1,'Šviesus langas')
    denis = lambda u: bortas(u/L)-.3
    namelis(-6.3,-4.9,1.5,denis(-5.6),.62,'Lakas','Balta',3)
    namelis(-3.6,-1.1,1.7,denis(-2.4),.6,'Lakas','Balta',5)
    namelis(1.1,3.1,1.5,denis(2.),.6,'Balta','Lakas',4)
    q.block(5.3,0,denis(5.3)+.12,.8,.9,.24,'Lakas')
    q.tube((5.95,-.3,denis(6.)+.16),(5.95,.3,denis(6.)+.16),.13,'Geležis',n=9)
    lathe(q,-6.9,0,[(denis(-6.9),.05),(denis(-6.9)+.4,.05)],'Lakas',6)       # the wheel
    q.tube((-6.93,0,denis(-6.9)+.42),(-6.97,0,denis(-6.9)+.42),.2,'Lakas',n=10)
    for s in (-1,1):                      # two boats on their davits
        c = Rėmas(q,-4.1,s*1.52,bortas(-.26)+.34)
        rings(c,[[(1.05*a*k,.26*b*k,z) for a,b in ((-1,-.35),(-.5,-1),(.5,-1),(1,0),(.5,1),(-.5,1),(-1,.35))] for k,z in ((.7,-.14),(.95,.02),(1.,.14))],'Balta')
        for u in (-.7,.7):
            c.tube((u,-s*.3,-.5),(u,-s*.18,.42),.025,'Balta',n=4)
            c.tube((u,-s*.18,.42),(u,s*.02,.46),.022,'Balta',n=4)
        for u in (-.6,1.9):
            z = bortas(u/L)-.02
            q.tube((u,s*1.6,z+.13),(u,s*1.66,z+.13),.13,'Balta',n=10)
            q.tube((u,s*1.655,z+.13),(u,s*1.668,z+.13),.05,'Raudona',n=8)
    r = Random(1948)
    for i,(u,v) in enumerate(((.45,.75),(.35,-.8),(-1.5,1.12),(-2.7,1.14),(3.7,.85),(3.6,-.8),(4.9,.8),(-6.6,.85),(-5.2,1.02))):
        z = denis(u)
        q.vertical(u,v,z,z+.27,.02,'Geležis',n=4)
        q.vertical(u,v,z+.26,z+.29,.17,'Balta',n=9)
        for s in (-1,1) if i%3 else (1,):
            žmogus(q,u+s*.3,v,z,r.choice(vasara),.56)


laivas = city_parts()
q = Rėmas(laivas,SX,SD,vanduo(SD),KURSAS+pi)
korpusas(q)
takelažas(q)
antstatai(q)
for t,s in ((-.46,6.6),(-.4,3.),(.43,-6.),(.36,-2.6)):                       # mooring lines
    x, d = prie(s,2.17)
    u, v = -(x-SX)*ax-(d-SD)*ad, (x-SX)*ad-(d-SD)*ax
    q.tube((t*L,-1.2,bortas(t)-.1),(u,v,.95),.02,'Kreminė',n=4)
f = Rėmas(q,1.7,-1.45,bortas(.1)-.02)                                      # the gangway with its canopy
f.face([(-.3,.1,.0),(-.3,-1.9,-.1),(.3,-1.9,-.1),(.3,.1,.0)],'Lentos')
for u in (-.3,.3):
    f.tube((u,.1,.36),(u,-1.9,.28),.018,'Balta',n=4)
    for v in (.05,-.6,-1.25,-1.85):
        f.vertical(u,v,-.08,.36,.014,'Balta',n=4)
laivas.draw('Meridianas',0,0,0)


group('12  •  Biržos tiltas')
def tiltas(p, a, b, w=2.3):
    """A low steel bridge with two bascule leaves between stone piers. The counterweights sit under the small cabins."""
    (x,d), (X,D) = a, b
    ilgis, turn = hypot(X-x,D-d), atan2(D-d,X-x)
    m = (d+D)/2
    q = Rėmas(p,(x+X)/2,m,žemė(m),turn)
    lygis, P = vanduo(m)-žemė(m), .25*ilgis
    denis = lambda u: .16+.3*(1-min(1.,abs(u)/(ilgis/2))**2)
    us = žingsniai(-ilgis/2-.7,ilgis/2+.7,.45)
    for u,U in zip(us,us[1:]):
        for v0,v1,m_ in ((-w/2,-w/2+.36,'Plokštės'),(-w/2+.36,w/2-.36,'Asfaltas'),(w/2-.36,w/2,'Plokštės')):
            q.face([(u,v0,denis(u)),(U,v0,denis(U)),(U,v1,denis(U)),(u,v1,denis(u))],m_)
        for s in (-1,1):
            for z,r in ((.2,.014),(.42,.026)):
                q.tube((u,s*(w/2-.04),denis(u)+z),(U,s*(w/2-.04),denis(U)+z),r,'Plienas',n=4)
            q.vertical(u,s*(w/2-.04),denis(u),denis(u)+.42,.022,'Plienas',n=4)
    for s in (-1,1):                      # plate girders, deepest at the piers and shallow where the leaves meet
        for u0,u1,h0,h1 in ((-ilgis/2-.1,-P,.2,.46),(-P,-.02,.62,.16),(.02,P,.16,.62),(P,ilgis/2+.1,.46,.2)):
            ks = žingsniai(0.,1.,.2)
            for k,K in zip(ks,ks[1:]):
                e, E, g, G = u0+(u1-u0)*k, u0+(u1-u0)*K, h0+(h1-h0)*(k if h0 < h1 else 1-(1-k)**2), h0+(h1-h0)*(K if h0 < h1 else 1-(1-K)**2)
                y = s*(w/2+.02)
                q.face([(e,y,denis(e)-g),(E,y,denis(E)-G),(E,y,denis(E)+.03),(e,y,denis(e)+.03)][::-s],'Plienas')
                q.block(e,y+s*.02,denis(e)-g/2,.035,.05,g,'Plienas')
                q.tube((e,y+s*.02,denis(e)-g),(E,y+s*.02,denis(E)-G),.035,'Plienas',n=4)
        q.tube((-ilgis/2-.1,s*(w/2+.04),denis(-ilgis/2)+.02),(-P,s*(w/2+.04),denis(P)+.02),.035,'Plienas',n=4)
        q.tube((P,s*(w/2+.04),denis(P)+.02),(ilgis/2+.1,s*(w/2+.04),denis(ilgis/2)+.02),.035,'Plienas',n=4)
    for s in (-1,1):
        q.block(s*P,0,(lygis-.4+denis(P)-.12)/2,.8,w+.5,denis(P)-.12-lygis+.4,'Granitas')
        for t in (-1,1):                  # cutwaters and the cabins of the bridge keepers
            rings(q,[[(s*P+e,t*(w/2+.25+f),z) for e,f in ((-.4,0.),(.4,0.),(0.,.42))][::t] for z in (lygis-.4,.02)],'Granitas')
            q.block(s*P,t*(w/2+.12),denis(P)-.03,1.,.72,.1,'Akmuo')
            c = Rėmas(q,s*P,t*(w/2+.12),denis(P)+.02)
            c.block(0,0,.34,.52,.5,.68,'Kreminė')
            keturšlaitis(c,.52,.5,.68,.3,'Varis',.07)
            for f,span,uit,k in matomos(c,.52,.5):
                langas(f,0,-uit,.24,.24,.28,'Balta',1,'Šviesus langas')
    return q, denis


surface('Asfaltas','6d6a6b',.8,texture=('565355',(2.2,2.4,2.8),.008))
ta, tb = (4.75,26.3), (13.25,23.7)
p = city_parts()
tilto, denis = tiltas(p,ta,tb)
bd.put(p,'Biržos tiltas',0.,0.,0.,haze=.05)


group('13  •  Senamiestis prie Danės')
def karkasas(f, l, y, z, h, n, t=.07, m='Sija', langai=(), spyriai=True):
    """The timbers of one storey: sill, rail, plate and posts, braces at both ends and windows in the bays of langai."""
    for k in (t/2,.36*h,h-t/2):
        skydas(f,-l/2,l/2,z+k-t/2,z+k+t/2,y-.012,m)
    b = l/n
    for i in range(n+1):
        c = min(l/2-t/2,max(-l/2+t/2,-l/2+i*b))
        skydas(f,c-t/2,c+t/2,z,z+h,y-.016,m)
    for i in range(n):
        u = -l/2+(i+.5)*b
        if i in langai:
            langas(f,u,y,z+.46*h,min(.36,.56*b),.36*h,'Balta',2)
        elif spyriai and i in (0,n-1):
            a, e = (u-b/2+t/2,u+b/2-t/2)[::1 if i else -1]
            sija(f,(a,z+.4*h),(e,z+h-t),t*.8,y-.0135,m)
            sija(f,(e,z+t),(a,z+.34*h),t*.8,y-.0135,m)


def anga(f, u, y, z, w, h, m='Žalia'):
    """A pair of loading doors with their iron straps."""
    skydas(f,u-w/2-.05,u+w/2+.05,z-.02,z+h+.05,y-.02,'Sija')
    skydas(f,u-w/2,u+w/2,z,z+h,y-.03,m)
    skydas(f,u-.012,u+.012,z,z+h,y-.036,'Sija')
    for t in (.2,.78):
        skydas(f,u-w/2+.03,u+w/2-.03,z+t*h,z+t*h+.03,y-.034,'Geležis')


def durys(f, u, y, h, w=.4, m=None):
    f.block(u,y-.08,.04,w+.2,.2,.08,'Akmuo')
    skydas(f,u-w/2-.05,u+w/2+.05,.08,h*1.28+.05,y-.02,'Balta')
    skydas(f,u-w/2,u+w/2,.08,h,y-.03,m or lot.choice(('2f4a3c','5a2f28','27384e','7a4a2a','7a2f2b')))
    skydas(f,u-w/2,u+w/2,h+.04,h*1.28,y-.03,'honey')


def markizė(f, u, y, z, w, uit, m, val=.26):
    """A striped awning."""
    n = max(3,round(w/.26))
    for i in range(n):
        a, b, t = u-w/2+w*i/n, u-w/2+w*(i+1)/n, m if i%2 else 'Audinys'
        f.face([(a,y-uit,z-val),(b,y-uit,z-val),(b,y-.03,z),(a,y-.03,z)],t)
        f.face([(a,y-uit,z-val-.11),(b,y-uit,z-val-.11),(b,y-uit,z-val),(a,y-uit,z-val)],t)


def vitrina(f, y, span, h, m):
    """The glass front of a cafe under its awning."""
    n = max(2,round(span/.7))
    skydas(f,-span/2+.08,span/2-.08,.08,h,y-.016,'3a3f45')
    for i in range(n):
        a = (i-n/2)*(span-.16)/n
        skydas(f,a+.04,a+(span-.16)/n-.04,.16,h-.07,y-.03,('honey','amber','honey','cool')[lot.randrange(4)])
    f.block(0,y-.05,h+.08,span-.06,.08,.15,'3a3f45')
    if m:
        markizė(f,0,y-.03,h+.03,span-.14,.8,m)


def namas(p, x, d, turn, w, l, h, aukštai, siena, stogas, skydu=True, rise=None, *, sijos=None, rėmai='Balta', langinės=None, kavinė=None, stoglangiai=0, kaminai=1, fijn=2, z=None, asys=None, mūrinis=True):
    """A house of w x l on plan and h to the eaves, front towards -v. skydu turns its gable to the street, sijos is the colour of a timber frame."""
    q = Rėmas(p,x,d,žemė(d) if z is None else z,turn)
    s, a, b = h/aukštai, w/2, l/2
    rise = rise or (.62*w if skydu else .52*l)
    q.block(0,0,h/2-.3,w,l,h+.6,siena)
    for f,span,uit,k in matomos(q,w,l):
        n = asys if asys and k%2 == 0 else max(1,round(span/(.86*s)))
        t, dr = span/n, lot.randrange(n)
        f.block(0,-uit-.005,.09,span+.05,.07,.18,'Akmuo')
        for j in range(aukštai):
            pirmas = j == 0
            if kavinė and pirmas and k in (0,1,3):
                vitrina(f,-uit,span,.84*s,kavinė if k == 0 else None)
                continue
            if sijos and (j or not mūrinis):
                m_ = max(2,round(span/.56))
                viduryje = {m_//2} if m_%2 else set()
                karkasas(f,span,-uit,j*s,s,m_,.075,sijos,{i for i in range(1,m_-1) if i%2 == (m_//2+1)%2}-(viduryje if k == 0 else set()))
                if k == 0:
                    anga(f,0.,-uit-.012,j*s+.12,.5,.68*s,langinės or 'Žalia')
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == 0 and pirmas and i == dr:
                    durys(f,u,-uit,.62*s)
                elif k%2 == 0 or lot.random() < .75:
                    langas(f,u,-uit,(j+.26)*s,min(.5*t,.42*s),.54*s,rėmai,fijn if k == 0 else 1,None,langinės if k == 0 and not sijos else None)
            if j and not sijos:
                f.block(0,-uit,j*s,span+.04,.05,.06,rėmai)
    k = 2*rise/(w if skydu else l)
    if skydu:
        dvišlaitis(q,0,0,w,l+.24,h,rise,stogas,siena)
        for e,f in ((-1,q),(1,Rėmas(q,0,0,0,pi))):
            y = -b
            if e > 0 and cos(q.kampas) > 0:
                continue
            if sijos:
                for t_ in (.02,.36,.68):
                    c = a*(1-t_)
                    skydas(f,-c+.02,c-.02,h+t_*rise,h+t_*rise+.07,y-.012,sijos)
                for c in (-1,1):
                    sija(f,(c*(a-.04),h),(0,h+rise-.05),.09,y-.0145,sijos)
                    skydas(f,c*.3*w-.035,c*.3*w+.035,h,h+.36*rise,y-.016,sijos)
                    skydas(f,c*.13*w-.035,c*.13*w+.035,h,h+.68*rise,y-.016,sijos)
                anga(f,0.,y-.012,h+.1,.44,.26*rise,langinės or 'Žalia')
                langas(f,0.,y,h+.44*rise,.24,.18*rise,'Balta',1)
                f.block(0,y-.3,h+.9*rise,.09,.7,.1,'Sija')
                f.vertical(0,y-.58,h+.58*rise,h+.88*rise,.012,'Geležis',n=3)
                f.block(0,y-.58,h+.55*rise,.09,.06,.12,'Geležis')
            else:
                for u,t_ in ((-.17*w,.1),(.17*w,.1),(0,.5)):
                    langas(f,u,y,h+t_*rise,.26*s,.4*s,rėmai,fijn)
    else:
        dvišlaitis(q,0,0,l,w+.16,h,rise,stogas,siena,.1,pi/2)
        for f,span,uit,j in matomos(q,w,l):
            if j%2:
                if sijos:
                    for t_ in (.02,.4):
                        skydas(f,-(1-t_)*b+.02,(1-t_)*b-.02,h+t_*rise,h+t_*rise+.07,-uit-.012,sijos)
                    for c in (-1,1):
                        sija(f,(c*(b-.04),h),(0,h+rise-.05),.09,-uit-.0145,sijos)
                langas(f,0,-uit,h+.14*rise,.3*s,.42*s,rėmai)
        for i in range(stoglangiai):
            stoglangis(q,((i+.5)/stoglangiai-.5)*.86*w,-b,.2*b,h,k,min(.8*s,.6),min(.62*s,.5),siena,stogas)
    q.block(0,0,h-.04,w+.1,l+.1,.09,'Sija' if sijos else rėmai)
    for i in range(kaminai):
        kaminas(q,(.28 if i else -.3)*w*lot.uniform(.85,1.1),lot.uniform(.06,.2)*l,h+.1,h+rise*(.8 if skydu else 1.02)+lot.uniform(.25,.5)*s)
    return q


FRONTAS = 3.5                             # from the water to the fronts
eilė = Krantas([kairė.at(s,FRONTAS)[:2] for s in žingsniai(kairė.ties(x=-34.),kairė.ties(d=20.),.6)],0)
p, s0 = city_parts(), eilė.ties(x=-26.4)
for įrašas in (                           # from the left edge of the picture to the bridge, a number is the width of a lane
        (4.,4.2,3.1,3,'Ochra','Čerpės senos',False,2.1,dict(stoglangiai=2,kaminai=2)),
        (3.8,5.2,2.9,3,'Plytos','Čerpės',True,2.7,dict(sijos='Sija')),
        (3.9,5.4,3.,3,'Plytos tamsios','Čerpės senos',True,2.8,dict(sijos='Sija',langinės='Raudona')), .9,
        (3.,4.,2.3,2,'Žalsva','Čerpės',True,1.9,dict(kavinė='Mėlyna')),
        (5.,4.4,2.2,2,'Plytos šviesios','Čerpės tamsios',False,2.1,dict(sijos='Sija ruda',stoglangiai=3)),
        (3.2,3.8,2.2,2,'Kreminė','Čerpės',False,1.8,dict(stoglangiai=2,langinės='Žalia')), 1.3,
        (4.4,4.6,2.1,2,'Plytos','Čerpės šviesios',False,2.4,dict(sijos='Sija',stoglangiai=2)),
        (3.,4.,2.9,3,'Ochra','Čerpės',True,1.9,dict(kavinė='Raudona')),
        (3.6,5.,2.7,3,'Plytos šviesios','Čerpės tamsios',True,2.5,dict(sijos='Sija ruda')),
        (3.5,4.,2.3,2,'Balta','Čerpės',False,2.,dict(stoglangiai=2)), .9,
        (3.2,4.2,2.8,3,'Žalsva','Čerpės senos',False,1.9,dict(stoglangiai=2,kavinė='Žalia'))):
    if isinstance(įrašas,float):
        s0 += įrašas
        continue
    w, l, h, aukštai, siena, stogas, skydu, rise, look = įrašas
    x, d, t = eilė.at(s0+w/2,l/2)
    namas(p,x,d,t,w,l,h,aukštai,siena,stogas,skydu,rise,**look)
    s0 += w+.02
p.draw('Danės krantinė • namai',0,0,0)


group('14  •  Piliavietė')
def bastionai(k):
    """The outline of the ramparts, a square with four pointed bastions, k metres outside its crest."""
    kampai = []
    for i in range(4):
        a = pi/4+i*pi/2+.32
        for da,r in ((-.42,4.25),(-.36,5.),(0.,7.6),(.36,5.),(.42,4.25)):
            kampai.append((PILIS[0]+1.18*(r+k)*cos(a+da),PILIS[1]+(r+k)*sin(a+da)))
    return kampai


griovys[:] = [bastionai(3.1),bastionai(1.25)]


def pilis():
    """Grassy ramparts with a brick foot, the brick museum in the old curtain wall and the stump of the great tower."""
    p, z = city_parts(), žemė(PILIS[1])-.05
    žiedai = [[(x,d,z+h) for x,d in bastionai(k)] for k,h in ((1.05,0.),(0.,1.8),(-.8,1.86),(-2.2,.5))]
    rings(p,žiedai[:3],'Pieva',False)
    rings(p,žiedai[2:],'Pieva šviesi',False)
    p.draw('Castle hill',0,0,0)
    p = city_parts()
    for i, ring in enumerate(griovys):
        for (x,d),(X,D) in zip(ring,ring[1:]+ring[:1]):
            wall = [(x,d,vanduo(d)-.3),(X,D,vanduo(D)-.3),
                    (X,D,žemė(D)+.012),(x,d,žemė(d)+.012)]
            p.face(wall[::1 if i else -1],'Krantinės mūras')
    q = Rėmas(p,PILIS[0],PILIS[1],z,.32)
    b = Rėmas(q,.4,1.6)
    b.block(0,0,1.1,6.4,1.5,2.4,'Plytos')
    dvišlaitis(b,0,0,1.5,6.4,2.3,1.,'Čerpės','Plytos',.08,pi/2,inset=.02)
    for f,span,uit,k in matomos(b,6.4,1.5):
        n = 8 if k%2 == 0 else 2
        for i in range(n):
            langas(f,((i+.5)/n-.5)*span,-uit,1.35,.34,.62,'Balta',1)
    lathe(q,-2.6,-1.6,[(0.,1.2),(2.5,1.1),(2.5,.8),(1.9,.78)],'Plytos tamsios',18)
    for i in range(5):                    # broken teeth on the stump
        a = 2*pi*i/5
        q.block(-2.6+.95*cos(a),-1.6+.95*sin(a),2.6,.32,.32,.3,'Plytos')
    q.vertical(-2.6,-1.6,1.9,4.9,.04,'Balta',n=6)
    vėliavos.append((*q.point(-2.6,-1.6,4.85),1.25,('f2c230','2f7a4c','b9352f')))
    bd.put(p,'Piliavietė',0.,0.,0.,haze=.06)


pilis()


group('15  •  Miestas')
rūšys = Random(23)


def kvartalai(x, d):
    r = rūšys.random()
    if x > 8.:
        return 'quarter' if r < .6 else 'old' if r < .74 else 'park' if r < .9 else 'villas'
    return 'old' if r < .82 else 'quarter' if r < .9 else 'park'


def sausumoje(x, d):
    k, r = float(kairė.toli(x,d)), float(dešinė.toli(x,d))
    if d > 56.5:
        return False
    if x < 8. and k > 0.:
        return k > (FRONTAS+5.2 if d < 24. else 1.6) and hypot((x-PILIS[0])/1.18,d-PILIS[1]) > 10.4 and not bool(aikštėje(x,d))
    return r > 3.6 and d > 23.


town.fill(kvartalai,where=sausumoje,fit=True,apron=.5,walls=('efe0c2','e2bd7c','c9d4b8','b0674c','f1ebe0','d9a585'),roofs=('b85c40','9c4b36','a8553d','7f4538','c06a49'),
          old=('gabled','gable','gable'),floors=(1,2,2,3),roof=('gable','gable','hip'),lit=.34,glow=1.1,lamps=4,rise=.6,leafy=.8)
town.stats()


group('16  •  Uostas, marios ir nerija')
KRANTAS, KIMAS = .4085, .3915             # the shore of the spit and the horizon of the Baltic in the frame
bd.water('Kuršių marios',near=MARIOS-.4,far=132.,level=vanduo(MARIOS)-.08,top=KRANTAS,deep='5a8c9e',haze=(.04,.2),glitter=2.6)
bd.water('Baltija',near=168.,far=232.,level=lens.at(0.,.4045,168.)[1],top=KIMAS,deep='4a7d97',haze=(.16,.4),glitter=2.2)
bd.hills('Kuršių nerija',[(-40,.6),(-30,.76),(-22,.6),(-16,.8),(-11,.62),(-7,.76),(-3.5,.56),(0,.7),(3.5,.6),(7,.5),(10,.62),(13,.52),(17,.74),(22,.6),(28,.7),(40,.6)],d=132.,foot=KRANTAS+.0006,haze=.2,skirt=0,
         woods=('2c4a3c','4b6b46'),canopy=.16,detail=1.,seed=11,mist=.05)
bd.hills('Smiltynės kopos',[(-40,-.2),(-20.6,-.2),(-19.6,.1),(-18.2,.2),(-17.2,.1),(-16.4,-.2),(-13.6,-.2),(-12.8,.12),(-11.8,.18),(-10.8,.06),(-10.2,-.2),(1,-.2),(3,.16),(5.2,.24),(7,.1),(8.4,-.2),(14,-.2),(16,.18),(18,.27),(20,.14),(21.4,-.2),(40,-.2)],
         d=128.,foot=KRANTAS+.0012,haze=.12,skirt=0,woods=('dcc690','ecdcb0'),canopy=.0,detail=.8,seed=5,mist=.02)
bd.hills('Pajūrio kopos',[(-40,.1),(-26,.4),(-20,.8),(-15,.46),(-8.6,.88),(-5,.4),(2,.76),(6,.4),(11.4,.8),(15,.44),(20.5,.84),(26,.4),(40,.3)],d=146.,foot=KRANTAS-.0022,haze=.26,skirt=0,
         woods=('d9c79c','eadcb6'),canopy=.0,detail=.8,seed=8,mist=.05)
p = city_parts()                          # the ferry landing on the spit
q = Rėmas(p,0,0)
q.block(0,0,.42,3.4,.8,.84,'f4f1e8')
q.block(0,-.02,.4,3.2,.82,.26,'5d6f7a')
q.block(0,0,.9,3.8,1.1,.12,'b8674c')
q.block(-2.6,0,.6,.7,.7,1.2,'f4f1e8')
q.block(-2.6,0,1.26,.9,.9,.12,'b8674c')
q.block(.6,-1.4,.07,7.,.7,.14,'c9bda6')
x, z = lens.at(11.1,KRANTAS+.0016,127.4)
bd.put(p,'Smiltynės perkėla',x,127.4,z,.06,haze=.14,paint=True)
for u,h,tonas in ((9.9,3.5,'b9694a'),(12.2,3.4,'5f7f97'),(14.4,3.7,'5f7f97'),(16.6,3.4,'c79a4a'),(18.8,3.8,'5f7f97'),(21.,3.4,'b9694a'),(23.2,3.7,'5f7f97')):
    d = 51.5
    x = u/lens.scale(d,žemė(d))
    bd.put(bd.crane(h,'harbour',tone=tonas),'Uosto kranas',x,d,žemė(d)-.05,.5,haze=.3)
p = city_parts()                          # the ferry terminal at the mouth of the river
q = Rėmas(p,0,0)
q.block(0,0,.5,4.4,1.7,1.,'Balta')
q.block(0,-.02,.52,4.3,1.72,.5,'cool')
q.block(0,0,1.06,4.7,2.,.12,'Cinkas')
bd.put(p,'Senoji perkėla',12.1,46.4,žemė(46.4)-.05,.25,haze=.14)
bd.put(bd.ship(5.,'ferry',hull='f4f5f1'),'Baltas keltas',8.4/lens.scale(87.,vanduo(87.)),87.,vanduo(87.)-.02,.12,haze=.04)


group('17  •  Laivai ir valtys')
ŠONAS = (-.5,-.47,-.42,-.34,-.22,-.06,.1,.24,.33,.4,.45,.48,.5)
vieta = lambda p, x, d, a, k=1.: Rėmas(p,x,d,vanduo(d),a,k)


def kėbulas(q, l, b, spalva, bortai, nosis=.4, galas=.1, plotis=.85, juosta='Lakas', denis='Lentos', dugnas='Dugnas', gylis=.05):
    """A small hull with its bow towards +u. bortai is the height of the gunwale at the stern, amidships and at the bow, gylis how deep the floor lies."""
    def platus(t):
        if t > .5-nosis:
            return max(.05,(1-((t-.5+nosis)/nosis)**2.2)**.65)
        return 1-(1-plotis)*max(0.,(-.5+galas-t)/galas)**1.8

    def aukštis(t):
        return bortai[1]+(bortai[2]-bortai[1])*max(0.,(t-.05)/.45)**2+(bortai[0]-bortai[1])*max(0.,(-.1-t)/.4)**2

    def žiedas(k, z, g=1.):
        šonas = [(t*l*g,.5*b*platus(t)*k,z(t)) for t in ŠONAS]
        return [(u,-v,h) for u,v,h in šonas]+šonas[::-1]
    rings(q,[žiedas(.7,lambda t: -.2,.95),žiedas(.93,lambda t: .03,.975)],dugnas,False)
    rings(q,[žiedas(.93,lambda t: .03,.975),žiedas(1.,lambda t: aukštis(t)-.07)],spalva,False)
    rings(q,[žiedas(1.,lambda t: aukštis(t)-.07),žiedas(1.05,lambda t: aukštis(t)-.05,1.005),žiedas(1.05,aukštis,1.005),žiedas(.9,aukštis,.985)],juosta,False)
    rings(q,[žiedas(.9,aukštis,.985),žiedas(.87,lambda t: aukštis(t)-gylis,.98)],denis,False)
    for a,b_ in zip(ŠONAS,ŠONAS[1:]):
        q.face([(t*l*.98,s*.44*b*platus(t),aukštis(t)-gylis) for t,s in ((a,-1),(b_,-1),(b_,1),(a,1))],denis)
    return aukštis


def sėdintis(q, u, v, z, rūbas, h=.58, rng=lot):
    q.vertical(u,v,z,z+.36*h,.12*h,rūbas,.145*h,n=6)
    q.vertical(u,v,z+.36*h,z+.5*h,.06*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.47*h,z+.56*h,.095*h,rng.choice(plaukai),.06*h,n=6)


def plaukia(x, d, a, l, b, jėga=.8):
    """Give a boat under way its wake."""
    PLAUKIA.append((x+.5*l*cos(a),d+.5*l*sin(a),a,l,.46*b,jėga))
    return x, d, a


def valtis(p, x, d, a, spalva, l=2.2, irkluoja=()):
    """A rowing boat, empty with its oars inside or with people in it."""
    q = vieta(p,x,d,a)
    kėbulas(q,l,.38*l,spalva,(.34,.27,.46),.44,.1,.7,'Lakas' if spalva == 'Balta' else 'Audinys','Lentos',gylis=.17)
    for t in (-.32,.0,.26):
        q.block(t*l,0,.23,.15,.31*l*(1. if t < .2 else .8),.03,'Kreminė')
    for s in (-1,1):
        if irkluoja:
            q.tube((-.02,s*.36,.38),(-.34,s*1.2,.03),.016,'Kreminė',n=4)
            q.tube((-.27,s*1.04,.1),(-.37,s*1.3,.0),.04,'Kreminė',n=4)
        else:
            q.tube((-.36*l,s*.05*l,.28),(.3*l,s*.1*l,.29),.016,'Kreminė',n=4)
    for i,rūbas in enumerate(irkluoja):
        sėdintis(q,(.02,-.3,.27)[i]*l,0,.24,rūbas)


def baidarė(p, x, d, a, spalva, rūbas):
    q = vieta(p,*plaukia(x,d,a,2.,.3,.35))
    rings(q,[[(2.*u,v*b,z) for v,z in ((-1.,.1),(-.6,0.),(.6,0.),(1.,.1),(0.,.17))] for u,b in ((-.5,.01),(-.34,.13),(0.,.18),(.34,.13),(.5,.01))],spalva)
    sėdintis(q,-.05,0,.12,rūbas)
    q.tube((.16,-.58,.2),(.16,.58,.5),.016,'Kreminė',n=4)
    for s in (-1,1):
        q.block(.16,s*.56,.35+.15*s,.03,.2,.1,'Geltona')


def gulbė(p, x, d, a, k=1.5):
    q = vieta(p,x,d,a,k)
    q.tube((-.12,0,.045),(.09,0,.05),.065,'Balta',.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,'Balta',.05,n=5)
    q.tube((.09,0,.06),(.14,0,.2),.017,'Balta',n=5)
    q.tube((.14,0,.2),(.195,0,.18),.019,'e07f3f',.009,n=5)


def vėtrungė(q, u, v, z, w=.85):
    """The painted weathervane of a fishing boat, two fields in a frame with small houses on the rim."""
    q.vertical(u,v,z-.3,z+.62*w,.016,'Geležis',n=4)
    for a,b,m in ((.02,.5,'2b2a2a'),(.5,.98,'f4efe0')):
        q.block(u-(a+b)/2*w,v,z+.2*w,(b-a)*w,.03,.36*w,m)
    for h in (0.,.41):
        q.block(u-.5*w,v,z+h*w,1.04*w,.05,.04,'Raudona')
    for i,h in enumerate((.12,.2,.14,.24,.12)):
        q.block(u-(.12+.19*i)*w,v,z+(.43+h/2)*w,.11*w,.034,h*w,('Geltona','Raudona','Mėlyna')[i%3])
    for r in (-1,1):
        q.face([(u-1.02*w,v+.004*r,z+.36*w),(u-1.62*w,v+.07,z+.22*w),(u-1.02*w,v+.004*r,z+.06*w)][::r],'Raudona')


def kurėnas(p, x, d, a, pusė=1, k=1., spalva=None):
    """A flat-bottomed boat of the lagoon fishermen, tarred, with a spritsail and a carved weathervane. pusė is the side to which the sail swings."""
    q, l = vieta(p,x,d,a,k), 5.6
    kėbulas(q,l,1.6,'Derva',(.66,.46,.92),.34,.12,.6,'Lakas','Lentos','Sija',.27)
    for t in (-.26,.0,.2,.33):
        q.block(t*l,0,.42,.2,1.2 if t < .3 else .8,.04,'Lentos')
    m = .15*l
    q.vertical(m,0,.2,5.,.07,'Stiebas',.04,n=7)
    c, s = cos(radians(46)), pusė*sin(radians(46))
    nuo = lambda r, z: (m-.07-r*c,r*s,z)
    audinys = ('Drobė',spalva) if spalva else ('Drobė ruda','Drobė ruda siūlė')
    burė(q,nuo(0.,1.),nuo(2.5,1.25),nuo(2.35,4.3),nuo(0.,3.9),.3,8,7,(s,c,0.),audinys=audinys)
    q.tube(nuo(.02,1.15),nuo(2.42,4.36),.03,'Stiebas',.02,n=5)
    for e in (-1,1):
        q.tube((m-.5,e*.74,.5),(m,0,4.4),.012,'Virvė',n=3)
    q.tube((.48*l,0,.88),(m,0,4.5),.012,'Virvė',n=3)
    vėtrungė(q,m,0.,5.05)
    # A string of amber bulbs on the forestay. The carved vane above still
    # turns a dark silhouette against the river in the evening.
    for i in range(7):
        t = .06+i*.133
        u, z = .48*l*(1.-t)+m*t,.88*(1.-t)+4.5*t
        q.vertical(u,0.,z-.1,z,.057,'Lemputė',.04,n=6)
    šviesos.append((q.point(.27,-.28*pusė,1.31),.027*k*k))
    if spalva:
        crew = Random(spalva)
        for u,v,m_ in ((-1.45,.23,'Geltona'),(-.38,-.44,'Mėlyna'),(1.68,-.22,'Raudona')):
            sėdintis(q,u,v,.43,m_,.71,crew)
        for t in (-1.85,-.73,.27,1.32):
            q.tube((t,-.78,.53),(t+.05,-.82,.2),.092,spalva,.074,n=6)
    q.block(-.36*l,0,.62,.6,.7,.3,'Lakas')
    for i in range(4):                    # baskets and nets
        q.vertical(-.5+.42*i,-.28+.2*(i%2),.24,.44,.13,('Lentos','Kreminė')[i%2],.16,n=8)


def jachta(p, x, d, a, spalva='Balta', l=3.8, užvalkalas='Mėlyna'):
    """A moored sailing yacht, the sail under its cover on the boom."""
    q = vieta(p,x,d,a)
    kėbulas(q,l,.31*l,spalva,(.4,.36,.5),.56,.12,.76,'Lakas' if spalva == 'Balta' else 'Balta','Lentos','Mėlyna')
    q.block(.04*l,0,.47,.36*l,.17*l,.17,'Balta')
    for s in (-1,1):
        q.block(.04*l,s*(.085*l+.004),.48,.28*l,.012,.07,'smoke')
    q.block(-.3*l,0,.4,.2*l,.15*l,.06,'Lakas')
    m, H = .1*l, 1.36*l
    q.vertical(m,0,.4,H,.034,'Cinkas',.022,n=6)
    q.tube((m,0,.86),(-.36*l,0,.9),.028,'Cinkas',n=5)
    q.tube((m-.05,0,.94),(-.34*l,0,.97),.075,užvalkalas,.05,n=6)
    for s in (-1,1):
        q.tube((m,0,.64*H),(m-.04,s*.24,.62*H),.012,'Cinkas',n=3)
        q.tube((m-.04,s*.24,.62*H),(m,0,.97*H),.007,'Virvė',n=3)
        q.tube((m-.1,s*.14*l,.38),(m-.04,s*.24,.62*H),.007,'Virvė',n=3)
    q.tube((.48*l,0,.5),(m,0,.97*H),.03,'Audinys',.008,n=4)
    q.tube((-.49*l,0,.42),(m,0,H),.007,'Virvė',n=3)


def ekskursinis(p, x, d, a):
    """The excursion boat: a glazed saloon and an open upper deck with passengers."""
    L, B = 6.6, 1.7
    q = vieta(p,*plaukia(x,d,a,L,B,1.))
    kėbulas(q,L,B,'Balta',(.5,.42,.66),.34,.1,.84,'Mėlyna','Lentos','Mėlyna')
    u0, u1 = -.36*L, .22*L
    q.block((u0+u1)/2,0,.62,u1-u0,1.26,.42,'Balta')
    for s in (-1,1):
        for i in range(7):
            u = u0+(i+.5)*(u1-u0)/7
            q.block(u,s*.632,.66,.8*(u1-u0)/7,.012,.24,'Šviesus langas' if i%3 else 'cool')
    q.block((u0+u1)/2,0,.86,u1-u0+.2,1.44,.06,'Balta')
    for s in (-1,1):                      # rails round the upper deck
        q.tube((u0,s*.66,1.2),(u1-.5,s*.66,1.2),.018,'Mėlyna',n=4)
        for i in range(7):
            q.vertical(u0+i*(u1-.5-u0)/6,s*.66,.88,1.2,.012,'Mėlyna',n=4)
    q.block(u1-.36,0,1.12,.6,.86,.48,'Balta')                              # the wheelhouse
    for s in (-1,1):
        q.block(u1-.36,s*.434,1.2,.44,.012,.2,'cool')
    q.block(u1-.056,0,1.2,.012,.7,.2,'cool')
    q.block(u1-.36,0,1.39,.76,1.02,.05,'Mėlyna')
    q.vertical(u1-.36,0,1.4,1.95,.02,'Balta',n=4)
    r = Random(7)
    for i in range(6):
        for s in (-1,1):
            if r.random() < .8:
                sėdintis(q,u0+.4+.44*i,s*.34,.94,r.choice(vasara),.54)
    žmogus(q,.36*L,.12,.44,'27384e',.56)
    vėliavos.append((*q.point(-.49*L,0,1.42),.7,('f2c230','2f7a4c','b9352f')))
    q.vertical(-.49*L,0,.5,1.44,.016,'Balta',n=4)


def katerėlis(p, x, d, a, spalva):
    """An open motor boat with two people."""
    q = vieta(p,*plaukia(x,d,a,2.5,.9,1.))
    kėbulas(q,2.5,.92,spalva,(.36,.3,.5),.44,.1,.84,'Balta' if spalva != 'Balta' else 'Lakas','Lentos',gylis=.14)
    q.block(.3,0,.44,.5,.6,.2,'Balta')
    q.face([(.42,-.3,.54),(.42,.3,.54),(.28,.27,.76),(.28,-.27,.76)],'cool')
    q.block(-1.18,0,.42,.18,.2,.3,'Guma')
    sėdintis(q,-.1,.12,.26,'c9503f')
    sėdintis(q,-.6,-.14,.26,'f1e6d2')


def žvejys(p, x, d, a):
    """A small fishing cutter coming home, crates and a net on deck."""
    L = 5.2
    q = vieta(p,*plaukia(x,d,a,L,1.8,1.))
    h = kėbulas(q,L,1.8,'Jūros',(.6,.48,.98),.42,.12,.82,'Balta','Lentos','Dugnas',.2)
    q.block(-.2*L,0,.74,1.2,1.,.94,'Balta')
    for s in (-1,1):
        for u in (-.32,.08):
            q.block(-.2*L+u,s*.506,.98,.3,.012,.26,'cool')
    for v in (-.28,.0,.28):
        q.block(-.2*L+.606,v,.98,.012,.22,.26,'Šviesus langas' if v else 'cool')
    q.block(-.2*L,0,1.24,1.4,1.2,.07,'Raudona')
    q.vertical(-.2*L-.3,.2,1.27,1.6,.09,'Geležis',n=7)
    q.vertical(.12*L,0,.3,3.,.05,'Stiebas',.03,n=6)
    q.tube((.12*L,0,1.1),(-.06*L,.0,2.5),.03,'Stiebas',n=5)
    for e in ((.47*L,0,.95),(-.46*L,0,.6),(-.02*L,.8,.5),(-.02*L,-.8,.5)):
        q.tube((.12*L,0,2.9),e,.01,'Virvė',n=3)
    for i in range(7):
        q.block(.02*L+.36*(i%3),-.42+.42*(i//3),.38+.02*(i%2),.32,.36,.18,('Raudona','Mėlyna','Geltona')[i%3])
    lathe(q,.31*L,0,[(.34,.34),(.5,.3),(.6,.14)],'Žalia',10)
    q.vertical(.12*L,0,2.94,3.05,.045,'Lemputė',n=6)
    žmogus(q,.24*L,-.36,.34,'e2ad55',.6)
    žmogus(q,-.38*L,.2,.36,'c33a2c',.6)


def žuvėdra(p, x, d, z, a, k=.5, posvyris=.2):
    """A gull gliding on stretched wings."""
    q = Rėmas(p,x,d,z,a,k)
    q.tube((-.3,0,0),(.24,0,.04),.07,'Balta',.045,n=6)
    q.tube((.24,0,.04),(.38,0,.03),.05,'Balta',.012,n=5)
    q.face([(-.3,-.03,.01),(-.5,-.12,.0),(-.5,.12,.0),(-.3,.03,.01)],'Balta')
    for s in (-1,1):
        b, g = (.02,s*.5,.2+s*posvyris*.5), (-.16,s*1.05,.1+s*posvyris)
        for r in (-1,1):
            q.face([(.16,s*.04,.03+.004*r),(.18,b[1],b[2]+.004*r),(-.06,b[1],b[2]-.02+.004*r),(-.14,s*.04,.02+.004*r)][::r*s],'Balta')
            q.face([(.18,b[1],b[2]+.004*r),(g[0]+.04,g[1],g[2]+.004*r),(-.06,b[1],b[2]-.02+.004*r)][::r*s],'8f989d')


p = city_parts()
žvejys(p,-13.8,-52.2,.42)
šviesos += [((-13.4,-52.4,žemė(-52.)+1.3),.5),((-14.4,-38.4,žemė(-38.)+.9),.6),((-20.6,-38.6,žemė(-38.)+.9),.6),((-6.2,-46.4,žemė(-46.)+.7),.6)]
for x,d,z,a,b_ in ((-16.6,-53.4,2.6,.5,.3),(-18.6,-50.4,3.1,.2,-.2),(-17.6,-56.4,1.7,.8,.1),(-11.,-47.8,3.4,.3,.35),(-19.8,-46.4,2.2,.6,.1),(-7.4,-26.6,2.6,2.7,.3)):
    žuvėdra(p,x,d,z,a,.62,b_)
p.draw('Žvejų laivas',0,0,0)
p = city_parts()
s = dešinė.ties(d=-30.6)
x, d, a = dešinė.at(s,-1.06)
kurėnas(p,x,d,a+pi,1)
# Two smaller visitors in the Dangė flotilla, sailing in line towards the old town.
for x,d,a,k,m in ((-5.46,-22.9,.47,.78,'Raudona'),(-14.34,-24.6,.28,.63,'Jūros')):
    kurėnas(p,*plaukia(x,d,a,5.6*k,1.6*k,.55),1,k,m)
p.draw('Kurėnas',0,0,0)
p = city_parts()
tiltelis = Rėmas(p,-33.,-37.6,vanduo(-37.),.05)                            # a jetty with yachts at the left edge
for i in range(56):
    tiltelis.block(.18+.36*i,0,.36+.006*(i%2),.33,1.,.06,'Lentos')
for v in (-.42,.42):
    tiltelis.block(10.,v,.27,20.1,.1,.12,'Sija ruda')
for i in range(9):
    for v in (-.58,.58):
        tiltelis.vertical(.4+2.42*i,v,-.5,.86,.085,'Sija ruda',n=7)
        tiltelis.vertical(.4+2.42*i,v,.86,.9,.1,'Balta',.06,n=7)
for u,v,spalva,užvalkalas,k in ((18.2,2.62,'Balta','Mėlyna',1),(15.6,2.7,'Jūros','Kreminė',1),(12.9,2.6,'Balta','Raudona',1),(10.2,2.7,'Balta','Mėlyna',1),(17.,-2.66,'Mėlyna','Kreminė',-1),(13.9,-2.6,'Balta','Žalia',-1),(11.2,-2.66,'Raudona','Kreminė',-1)):
    x, d, _ = tiltelis.point(u,v)
    jachta(p,x,d,.05+k*pi/2,spalva,3.7+.14*(u%1.),užvalkalas)
p.draw('Jachtos',0,0,0)
p = city_parts()
SP = dešinė.ties(d=-40.4)                 # the pontoon with the rowing boats
eil = [dešinė.at(SP+i*.5,-3.55) for i in range(24)]
for i,(x,d,a) in enumerate(eil):
    vieta(p,x,d,a).block(0,0,.2+.006*(i%2),.47,.82,.12,'Lentos')
    if i%5 == 1:
        vieta(p,x,d,a).block(0,0,.06,.6,.7,.18,'Cinkas')
        vieta(p,x,d,a).vertical(0,-.46,-.4,1.2,.05,'Balta',n=7)
x, d, a = dešinė.at(SP+.5,-3.2)
X, D, _ = dešinė.at(SP+.5,.12)
for s in (-1,1):                          # the gangway down from the quay
    p.tube((x,d+.34*s,vanduo(d)+.62),(X,D+.34*s,žemė(D)+.44),.022,'Balta',n=4)
    for t in (0.,.33,.66,1.):
        p.vertical(x+(X-x)*t,d+(D-d)*t+.34*s,vanduo(d)+.24+(žemė(D)+.07-vanduo(d)-.24)*t,vanduo(d)+.64+(žemė(D)+.44-vanduo(d)-.64)*t,.016,'Balta',n=4)
p.face([(x,d-.32,vanduo(d)+.28),(X,D-.32,žemė(D)+.09),(X,D+.32,žemė(D)+.09),(x,d+.32,vanduo(d)+.28)],'Lentos')
for i,(spalva,pusė) in enumerate((('Raudona',1),('Mėlyna',-1),('Geltona',1),('Raudona',-1),('Balta',1),('Žalia',-1),('Mėlyna',1),('Geltona',-1),('Žalia',1),('Balta',-1))):
    x, d, a = dešinė.at(SP+1.9+.94*i,-3.55+pusė*1.62)
    valtis(p,x,d,a+pi/2 if pusė > 0 else a-pi/2,spalva)
p.draw('Valčių nuoma',0,0,0)
p = city_parts()
ekskursinis(p,-10.61,-14.28,.36)
p.draw('Ekskursinis laivas',0,0,0)
p = city_parts()
valtis(p,*plaukia(-7.4,-29.,.62,2.2,.8,.3),'Balta',2.3,('f1e6d2','c9503f'))
baidarė(p,4.4,-9.8,.98,'Raudona','e2ad55')
baidarė(p,2.4,-11.4,.86,'Geltona','3f6a8f')
katerėlis(p,10.4,8.6,1.75,'Mėlyna')
for x,d,a in ((-5.2,-36.,.5),(-4.5,-36.9,1.1),(-6.4,-36.6,.1),(-13.4,-28.4,2.6),(-14.3,-27.8,3.2),(-3.6,-14.2,.7),(-2.8,-14.9,.4)):
    gulbė(p,x,d,a)
p.draw('Valtys ir gulbės',0,0,0)
for x,d,h in ((-22.4,60.,2.1),(-27.4,70.,2.),(-17.,74.,1.9),(5.6,70.,1.7),(27.,68.,2.)):                         # white sails on the lagoon
    p = city_parts()
    for u0,u1,z in ((-.03,-.4,1.),(.04,.32,.78)):
        for r in (-1,1):
            p.face([(u0*h,0,.12*h),(u1*h,0,.14*h),(u0*h,0,z*h)][::r],'Drobė')
    rings(p,[[(u*h,v*h,0.) for u,v in ((-.42,-.05),(.3,-.06),(.46,0.),(.3,.06),(-.42,.05))],[(u*h,v*h,.1*h) for u,v in ((-.46,-.07),(.34,-.08),(.54,0.),(.34,.08),(-.46,.07))]],'Balta')
    bd.put(p,'Burė mariose',x,d,vanduo(d),.2,haze=.12)


group('18  •  Turgus prie vandens')
def žibintas(p, x, d, h=1.8, watt=1.2, z=None):
    """A lamp post with a lantern on top."""
    z = žemė(d) if z is None else z
    p.vertical(x,d,z,z+.2,.07,'Geležis',.045,n=7)
    p.vertical(x,d,z+.2,z+h,.03,'Geležis',.022,n=6)
    lathe(p,x,d,[(z+h,.05),(z+h+.19,.092)],'opal',6)
    lathe(p,x,d,[(z+h+.19,.118),(z+h+.28,.02)],'Geležis',6)
    if watt:
        šviesos.append(((x,d,z+h-.1),watt))


def stulpelis(p, x, d):
    z = žemė(d)
    lathe(p,x,d,[(z,.09),(z+.06,.09),(z+.09,.06),(z+.24,.056),(z+.27,.09),(z+.35,.075)],'Geležis',8)


def suolas(p, x, d, a):
    q = Rėmas(p,x,d,žemė(d),a,1.45)
    q.block(0,0,.13,.62,.2,.03,'Ąžuolas')
    q.block(0,.1,.24,.62,.025,.12,'Ąžuolas')
    for u in (-.24,.24):
        q.block(u,.02,.07,.04,.2,.14,'Geležis')


def skėtis(p, x, d, m='Audinys', s=.62, h=1.16):
    z = žemė(d)
    p.vertical(x,d,z,z+h,.022,'Geležis',n=4)
    lathe(p,x,d,[(z+h-.26,s),(z+h-.2,s),(z+h,.04)],m,8,pi/8,caps=False)


def staliukas(p, x, d, a, svečiai=2):
    q = Rėmas(p,x,d,žemė(d),a,1.45)
    q.vertical(0,0,0,.17,.02,'Geležis',n=4)
    q.vertical(0,0,.16,.18,.12,'Balta',n=8)
    for s in (-1,1):
        q.block(s*.23,0,.1,.11,.11,.02,'Ąžuolas')
        q.block(s*.28,0,.17,.02,.11,.14,'Ąžuolas')
        if svečiai:
            svečiai -= 1
            sėdintis(q,s*.23,0,.11,lot.choice(vasara),.4)


def dviratis(p, x, d, a, važiuoja=None, z=None):
    """A bicycle, with someone upright in the saddle if važiuoja names a coat."""
    q = Rėmas(p,x,d,žemė(d) if z is None else z,a,1.85)
    m = '2f3a4c' if važiuoja else lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Guma',n=8)
    for a_,b_ in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(a_,b_,.008,m,n=3)
    if not važiuoja:
        return
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,važiuoja,n=4)
    q.vertical(-.032,0,.14,.27,.034,važiuoja,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,lot.choice(plaukai),.016,n=6)


def automobilis(p, x, d, a, spalva):
    q = Rėmas(p,x,d,žemė(d)+.012,a,1.8)
    def dėžė(eilės, m):
        rings(q,[[(o+c*l,e*w,h) for c,e in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,h in eilės],m)
    dėžė([(0,.44,.18,.05),(0,.45,.185,.12),(-.01,.42,.175,.18)],spalva)
    dėžė([(-.05,.31,.16,.18),(-.07,.21,.135,.29)],'cool')
    q.block(-.07,0,.297,.41,.26,.016,spalva)
    for s in (-1,1):
        for v in (-.11,.11):
            q.block(.445*s,v,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        for u in (-.28,.28):
            q.block(u,.17*s,.055,.16,.045,.11,'Guma')


gėlės = []                                # places for flowers: x, d, height, radius, count, colours


def žuvis(q, a, b, r=.045, m='b9772f'):
    """A smoked fish from its tail a to its head b."""
    mid = tuple(p+(s-p)*.62 for p,s in zip(a,b))
    q.tube(a,mid,.35*r,m,r,n=5)
    q.tube(mid,b,r,m,.3*r,n=5)


def prekystalis(p, x, d, a, audinys, prekės, w=2.2, l=1.15):
    """A market stall under a striped cloth. prekės is what it sells: amber, smoked fish, bread or flowers."""
    q, r = Rėmas(p,x,d,žemė(d),a), Random(round(100*x+d))
    q.block(0,.06,.18,.94*w,.66,.36,'Lentos')
    skydas(q,-.47*w,.47*w,.03,.4,-.3,audinys)
    lenta = lambda t: .4+.26*t            # the sloping counter, t from the front edge to the back
    q.face([(-.49*w,-.36,lenta(0)),(.49*w,-.36,lenta(0)),(.49*w,.42,lenta(1)),(-.49*w,.42,lenta(1))],'3a2f33' if prekės == 'gintaras' else 'Kreminė')
    q.face([(-.49*w,-.36,lenta(0)-.05),(.49*w,-.36,lenta(0)-.05),(.49*w,-.36,lenta(0)),(-.49*w,-.36,lenta(0))],'Lentos')
    if prekės == 'gintaras':              # trays with amber, strings of beads along the front bar
        for i in range(12):
            for j in range(4):
                u, c, k = ((i+.5+.25*(j%2)-.125)/12-.5)*.94*w, .14+.24*j, r.uniform(.034,.066)
                z = lenta(c)
                lathe(q,u,-.36+.78*c,[(z,.6*k),(z+.7*k,k),(z+1.5*k,.6*k)],'Gintaras' if (i+2*j)%5 else 'f4d58a',6)
        for i in range(9):
            u, h = ((i+.5)/9-.5)*.94*w, r.uniform(.2,.34)
            for s in (-1,1):
                q.tube((u+s*.05,-.58,1.02),(u,-.58,1.02-h),.018,'Gintaras',n=5)
            q.block(u,-.58,.99-h,.06,.05,.08,'Gintaras')
    elif prekės == 'žuvis':               # a row of fish on the rod, more of them on the counter
        q.tube((-.48*w,-.56,1.03),(.48*w,-.56,1.03),.016,'Geležis',n=4)
        for i in range(13):
            u = ((i+.5)/13-.5)*.94*w
            žuvis(q,(u,-.56,1.02),(u,-.56,.68-.05*(i%2)),.05,('c98a3c','a8672c','d9a052')[i%3])
        for i in range(9):
            for j in range(2):
                u = ((i+.5)/9-.5)*.9*w
                a_, b_ = [(u+.03*j,-.36+.78*t,lenta(t)+.05) for t in ((.08,.5),(.52,.94))[j]]
                žuvis(q,b_,a_,.055,('b9772f','d9a052','9a5a28')[(i+j)%3])
    elif prekės == 'duona':
        for i in range(8):
            for j in range(3):
                u, t = ((i+.5)/8-.5)*.9*w, .18+.32*j
                q.tube((u-.08,-.36+.78*t,lenta(t)+.06),(u+.08,-.36+.78*t,lenta(t)+.06),.07,('6b4226','b9783f','8a5a30','e9c56a')[(i+2*j)%4],n=7)
    else:
        for i in range(6):
            for j in range(2):
                u, t = ((i+.5)/6-.5)*.9*w, .25+.5*j
                q.vertical(u,-.36+.78*t,lenta(t)-.02,lenta(t)+.13,.09,'Cinkas',.11,n=7)
                X, D, Z = q.point(u,-.36+.78*t,lenta(t)+.1)
                gėlės.append((X,D,Z-žemė(D),.12,9,(i+j)%5))
        for i in range(5):
            X, D, _ = q.point((i-2)*.42,-.72)
            q.vertical((i-2)*.42,-.72,.005,.2,.09,'Cinkas',.12,n=7)
            gėlės.append((X,D,.17,.13,11,(i+2)%5))
    for u in (-.5*w,.5*w):
        for v in (-.6,.52):
            q.vertical(u,v,0.,1.06+.12*(v > 0),.024,'Balta',n=4)
    n = 10                                # the cloth
    for i in range(n):
        u0, u1 = (i/n-.5)*1.1*w, ((i+1)/n-.5)*1.1*w
        m = audinys if i%2 else 'Audinys'
        q.face([(u0,-.74,1.06),(u1,-.74,1.06),(u1,.0,1.44),(u0,.0,1.44)],m)
        q.face([(u0,.0,1.44),(u1,.0,1.44),(u1,.68,1.16),(u0,.68,1.16)],m)
        q.face([(u0,-.74,.93),(u1,-.74,.93),(u1,-.74,1.06),(u0,-.74,1.06)],m)
    for e in (-1,1):                      # its gables
        q.face([(e*.55*w,-.74,1.06),(e*.55*w,.68,1.16),(e*.55*w,.0,1.44)][::-e],'Audinys')
    žmogus(q,r.uniform(-.25,.25)*w,.58,0.,r.choice(vasara),.62)
    X, D, Z = q.point(0,-.3,.98)
    šviesos.append(((X,D,Z),.42))


def rūkykla(p, x, d, a):
    """The smokehouse of the fishermen: a tarred wooden hut with a brick stack, its door open on the rods with fish."""
    q = Rėmas(p,x,d,žemė(d),a)
    q.block(0,0,.68,2.3,1.7,1.36,'Derva')
    for f,span,uit,k in matomos(q,2.3,1.7):
        n = round(span/.24)
        for i in range(n+1):
            u = (i/n-.5)*(span-.05)
            skydas(f,u-.018,u+.018,.02,1.34,-uit-.012,'Sija ruda')
    dvišlaitis(q,0,0,1.7,2.4,1.36,.8,'Čerpės senos','Derva',.14,pi/2)
    skydas(q,-.62,.42,.04,1.12,-.878,'Balta')
    skydas(q,-.56,.36,.04,1.06,-.888,'Šviesus langas')
    for j,z in enumerate((.98,.6)):
        q.tube((-.56,-.9-.014*j,z),(.36,-.9-.014*j,z),.012,'Geležis',n=4)
        for i in range(7):
            u = -.5+.135*i
            žuvis(q,(u,-.92,z),(u,-.92,z-.27),.036,('8a4f22','a8672c')[i%2])
    q.block(.8,-.92,.5,.62,.05,.98,'Raudona')                               # the open leaf of the door
    q.block(.62,.2,1.9,.42,.42,1.5,'Plytos')
    q.block(.62,.2,2.66,.54,.54,.09,'Akmuo')
    q.block(-1.5,-.5,.28,.5,.8,.5,'Lentos')                                # split wood
    for i in range(12):
        q.tube((-1.5-.2+.14*(i%4),-.93,.12+.17*(i//4)),(-1.5-.2+.14*(i%4),-.1,.12+.17*(i//4)),.066,'Kreminė',n=6)
    X, D, Z = q.point(.62,.2,2.7)
    bd.plume('Žuvies rūkykla',X,D,Z,3.6,mouth=.13,lean=.34,wide=.13,haze=.02,seed=4,paint=False)
    šviesos.append((q.point(-.1,-1.3,.8),.7))


p = city_parts()
for i,d0 in enumerate((11.,4.6,-1.8,-8.4,-15.,-21.6,-28.,-34.6,-41.,-47.4,-54.,-60.)):
    žibintas(p,*dešinė.at(dešinė.ties(d=d0),.62)[:2],1.9,1.25)
for s in žingsniai(dešinė.ties(d=22.),dešinė.ties(d=-62.),3.1):
    stulpelis(p,*dešinė.at(s,.17)[:2])
for d0 in (14.,7.8,1.4,-5.2,-11.8,-18.2,-24.8,-31.4,-37.8,-44.2,-50.6):
    x, d, a = dešinė.at(dešinė.ties(d=d0),1.72)
    suolas(p,x,d,a)
for s in žingsniai(kairė.ties(x=-28.),kairė.ties(d=14.),4.9):
    žibintas(p,*kairė.at(s,.62)[:2],1.7,1.1)
for s in žingsniai(kairė.ties(x=-30.),kairė.ties(d=20.),2.9):
    stulpelis(p,*kairė.at(s,.17)[:2])
for x0 in (-24.6,-20.4,-16.2):
    x, d, a = kairė.at(kairė.ties(x=x0),1.1)
    suolas(p,x,d,a+pi)
for d0 in (8.4,-1.,-9.2,-19.6,-26.2,-32.8,-39.4,-45.8,-52.4):             # tubs with flowers
    x, d, a = dešinė.at(dešinė.ties(d=d0),3.42)
    lathe(p,x,d,[(žemė(d),.24),(žemė(d)+.26,.3),(žemė(d)+.26,.25),(žemė(d)+.2,.25)],'Ąžuolas',10)
    gėlės.append((x,d,.19,.24,26,int(d0)%5))
for s in žingsniai(kairė.ties(x=-23.4),kairė.ties(x=-11.),2.45):
    x, d, a = kairė.at(s,2.9)
    lathe(p,x,d,[(žemė(d),.2),(žemė(d)+.24,.26),(žemė(d)+.24,.21),(žemė(d)+.18,.21)],'Plytos',8)
    gėlės.append((x,d,.17,.2,18,int(x)%5))
p.draw('Krantinių žibintai',0,0,0)


def tinklai(p, s, ilgis=3.):
    """Fishing nets hung up to dry beside the boat, with a few crates."""
    x, d, a = dešinė.at(s,1.28)
    q = Rėmas(p,x,d,žemė(d),a)
    n = 3
    for i in range(n+1):
        q.vertical((i/n-.5)*ilgis,0,0,1.2,.028,'Sija ruda',.022,n=5)
    q.tube((-.5*ilgis,0,1.16),(.5*ilgis,0,1.16),.016,'Sija ruda',n=4)
    kraštas = lambda u: .3+.16*sin(5.2*u)+.1*sin(11.*u)
    # Offset the two families of threads and give the bottom line actual
    # floats. At phone resolution a flat, dense grid broke up into noise.
    for i in range(17):
        u = ((i+.5)/17-.5)*ilgis
        h = kraštas(u)
        q.tube((u-.084,-.018,1.16),(u+.04,-.036,h),.014,'Virvė',n=4)
        q.tube((u+.074,.012,1.16),(u-.028,.007,h),.015,'Virvė',n=4)
        q.vertical(u,-.016,h-.045,h+.034,.055,('Geltona','Raudona','Kreminė')[i%3],.044,n=7)
        if i:
            q.tube((u-ilgis/17,-.015,kraštas(u-ilgis/17)),(u,-.015,h),.016,'Virvė',n=4)
    for i in range(4):
        u = (i/3-.5)*ilgis
        q.vertical(u,0.,1.18,1.34,.054,'Lemputė',n=7)
        q.vertical(u,0.,1.34,1.4,.079,'Varis',.02,n=7)
    šviesos.append((q.point(0.,-.28,1.3),.11))
    for i,(u,v,z) in enumerate(((ilgis/2+.5,.1,0.),(ilgis/2+.96,.05,0.),(ilgis/2+.72,.08,.2))):
        q.block(u,v,z+.1,.42,.32,.18,('Mėlyna','Raudona','Lentos')[i])


p = city_parts()
tinklai(p,dešinė.ties(d=-29.))
p.draw('Tinklai',0,0,0)
p = city_parts()
for x,d,a,audinys,prekės in (
        (1.7,-46.6,-.2,'Mėlyna','gintaras'),(5.,-46.,-.12,'Raudona','žuvis'),(3.2,-39.,-.24,'Geltona','duona'),(6.8,-38.6,-.16,'Žalia','gėlės'),
        (2.4,-54.6,-.16,'Žalia','duona'),(5.7,-54.,-.1,'Mėlyna','gintaras'),(9.2,-34.4,-.2,'Raudona','gintaras')):
    prekystalis(p,x,d,a,audinys,prekės)
p.draw('Turgaus prekystaliai',0,0,0)
p = city_parts()
rūkykla(p,6.3,-32.,-.28)
p.draw('Žuvies rūkykla',0,0,0)
p = city_parts()
r = Random(5)
for i,(x,d) in enumerate(((8.3,-20.6),(10.,-19.6),(11.6,-18.4),(7.4,-23.4),(9.2,-22.6),(10.9,-21.6),(6.4,-26.4),(8.2,-25.8))):       # the cafe by the river
    skėtis(p,x,d,'Audinys' if i%3 else 'Raudona',.78,1.34)
    staliukas(p,x+.05,d-.1,r.uniform(-.5,.5),2)
s0 = kairė.ties(x=-15.4)
for i in range(4):                        # tables in front of the old houses
    x, d, a = kairė.at(s0+1.35*i,1.7)
    skėtis(p,x,d,'Audinys' if i%2 else 'Mėlyna',.62,1.2)
    staliukas(p,x+.05,d-.1,a+r.uniform(-.4,.4),2)
p.draw('Kavinės prie vandens',0,0,0)


group('19  •  Dešinysis krantas')
p = city_parts()
for (e,x),namai in zip(EILĖS,(
        ((3.6,2.2,2,'Ochra','Čerpės',True,1.9,{}),(4.4,2.1,2,'Žalsva','Čerpės tamsios',False,1.9,dict(stoglangiai=2,langinės='Žalia')),(3.8,2.3,2,'Kreminė','Čerpės senos',True,2.,{})),
        ((4.4,2.2,2,'Balta','Čerpės senos',False,2.,dict(stoglangiai=2,langinės='Mėlyna')),(3.6,2.3,2,'Rausva','Čerpės',True,1.9,{}),(4.2,2.1,2,'Ochra','Čerpės tamsios',False,1.9,dict(stoglangiai=2))),
        ((3.8,2.3,2,'Žalsva','Čerpės',True,2.,dict(kavinė='Raudona')),(4.6,2.1,2,'Kreminė','Čerpės senos',False,2.,dict(stoglangiai=3,langinės='Raudona')),(3.8,2.2,2,'Plytos šviesios','Čerpės',True,2.,dict(sijos='Sija ruda'))),
        ((4.8,2.2,2,'Ochra','Čerpės tamsios',False,2.1,dict(stoglangiai=2,kaminai=2)),(4.,2.3,2,'Balta','Čerpės',True,2.1,{}),(4.6,2.2,2,'Melsva','Čerpės senos',False,2.,dict(stoglangiai=2))))):
    for w,h,aukštai,siena,stogas,skydu,rise,look in namai:
        namas(p,x+w/2,e,0.,w,4.,h,aukštai,siena,stogas,skydu,rise,**look)
        x += w+.02
for x,d,a,m in ((14.6,-23.2,0.,'c33a2c'),(19.6,-23.1,pi,'e9e6df'),(13.4,-37.5,pi,'35506b'),(17.4,-37.6,0.,'d9a441'),(12.6,-51.9,0.,'e9e6df'),(16.2,-51.8,pi,'4c6b58')):
    automobilis(p,x,d,a,m)
p.draw('Dešiniojo kranto namai',0,0,0)


group('20  •  Želdiniai')
crowns = Batch([foliage('Lapai '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a')])
šakos, sodas = city_parts(), Random(1807)
žiedai = Batch([foliage('Žiedas '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])
gyvatvorės = city_parts()
liepa, klevas, uosis, beržas, bukas = (1,2,3,4), (0,1,10,3), (0,1,2,3), (10,3,4,7), (11,11,12,13)


def šakelė(p, w, h, tint, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+sodas.uniform(-.4,.4), sodas.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*sodas.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],sodas.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,sodas.uniform(.35,1.05))
            e = q+(out*.3+side*sodas.choice((-.42,.42))+up*sodas.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*sodas.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            crowns.face([q,m-s,e,m+s],sodas.choice(tint[1:] if u > -.1 else tint[:2]))


def medis(x, d, h, plotis=1., tint=liepa, šakų=32, n=13, leaf=.8):
    z = žemė(d)
    span = TreeSpan(x,d,z,crowns,šakos)
    šakos.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(šakų):
        t, a = (j+.5)/šakų, 2.4*j+sodas.uniform(-.2,.2)
        w = plotis*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            šakos.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*sodas.uniform(.16,.2)*(18/šakų)**.36
        šakelė(xyz(*c),k*plotis,k,tint,n,leaf)
    span.finish()


def eilė_baigta():
    """Draw the trees so far, so that each batch keeps its own depth."""
    global šakos
    šakos.draw('Crown clusters • branches',0,0,0)
    šakos = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def gyvatvorė(taškai, h=.5, b=.34, tint=(5,2,1,3), tankis=52):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(taškai,taškai[1:]):
        l, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = žemė((d0+d1)/2)
        Rėmas(gyvatvorės,x0,d0,z,a).block(l/2,0,.45*h,l,.84*b,.94*h,'Gyvatvorė')
        for _ in range(round(l*tankis)):
            t, s = sodas.random(), sodas.choice((-1,0,0,1))
            w, y = (sodas.uniform(-.5,.5)*b, h*sodas.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*sodas.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([sodas.uniform(-1,1) for _ in range(3)]).normalized()*sodas.uniform(.07,.12)
            f = e.orthogonal().normalized()*e.length*.6
            crowns.face([c-e,c-f,c+e,c+f],sodas.choice(tint))


def lysvė(x, d, a, b, n, spalvos, turn=0., z=.03, k=1.4):
    """A bed of flowers."""
    for _ in range(n):
        t, r = sodas.uniform(0,2*pi), sqrt(sodas.random())
        u, v = a*r*cos(t), b*r*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,žemė(D)+z)
        h, w = k*sodas.uniform(.07,.15), k*sodas.uniform(.028,.045)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(2):
            s = (e if i else f)*w*1.5
            žiedai.face([q-s*.4,q+s*.4,q+s+up*h*.8,q-s+up*h*.8],sodas.choice((5,6)))
        top = q+up*h
        žiedai.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],sodas.choice(spalvos))


def pievoje(x, d):
    """Move a tree to the right until it stands on grass."""
    while danga(x,d) != 'Pieva' or danga(x-.3,d) != 'Pieva' or danga(x+.3,d) != 'Pieva':
        x += .2
    return x, d


surface('Gyvatvorė','31492b',.9)
SPALVOS = ((0,0,4),(1,1,1),(4,4,0),(2,2,2),(3,3,0))
for x,d,z,b,n,i in gėlės:
    lysvė(x,d,b,b,n,SPALVOS[i],z=z)
for i,d0 in enumerate((-8.,-2.6,2.8,8.2,13.6,19.)):                       # limes along the promenade
    x, d, _ = dešinė.at(dešinė.ties(d=d0),4.7)
    medis(*pievoje(x,d),sodas.uniform(3.2,3.6)*dydis(d),1.,liepa,56,16)
eilė_baigta()
for x,d,h,t in ((20.4,-9.6,3.8,klevas),(23.6,-7.2,4.,uosis),(22.2,-1.4,3.7,liepa),(25.4,2.2,3.9,klevas),(23.2,5.4,3.5,beržas),(24.6,10.,3.5,uosis),(22.4,14.6,3.2,klevas),(20.2,18.2,2.9,liepa),(24.4,19.4,3.,bukas),(17.4,-12.2,3.1,beržas)):
    medis(*pievoje(x,d),h*dydis(d),1.,t,48,15)
eilė_baigta()
for x,d,h,t in ((9.6,-29.4,3.5,liepa),(8.3,-43.6,3.3,klevas),(8.,-57.4,3.8,liepa),(10.7,-15.6,2.4,beržas)):                       # on the market
    medis(x,d,h,1.05,t,62,16)
eilė_baigta()
for x,d,h,t in ((14.2,-28.6,2.7,klevas),(17.6,-27.2,3.2,liepa),(21.,-28.4,3.,uosis),(12.8,-43.,2.6,beržas),(15.8,-41.6,3.1,liepa),(18.8,-42.8,3.,bukas),(11.8,-56.8,2.8,uosis),(14.8,-55.6,3.2,klevas),(17.6,-57.,3.,liepa),
                (13.6,-15.2,2.2,klevas),(23.,-15.6,3.,liepa),(24.2,-26.2,3.2,klevas)):
    medis(x,d,h,1.,t,48,15)
eilė_baigta()
for x,d,h,t in ((-21.4,21.6,2.6,klevas),(-18.6,19.6,2.4,liepa),(-20.6,25.4,2.4,uosis),(-15.6,15.,2.3,liepa),(-13.6,20.6,2.2,beržas),(-6.8,14.6,2.3,klevas),(-5.8,19.2,2.3,liepa),(-6.6,9.,2.2,liepa),(-14.8,10.2,2.2,liepa),
                (-1.6,31.,2.,liepa),(-.2,36.4,1.9,klevas),(-3.,41.4,1.8,liepa),(-9.4,46.,1.7,beržas),(-15.,46.6,1.7,liepa),(-20.6,43.6,1.8,klevas),(-22.4,36.,2.,liepa),(-22.,30.6,2.2,liepa)):        # around the castle
    medis(x,d,h,1.,t,38,13)
eilė_baigta()
for s,o,h in ((eilė.ties(x=-19.3),-.9,2.3),(eilė.ties(x=-26.),-.9,2.5)):                                           # limes on the old quay
    medis(*eilė.at(s,o)[:2],h,1.,liepa,40,14)
eilė_baigta()
for x,d,w,l in ((12.4,-29.6,6.,5.6),(11.2,-44.,5.4,5.),(10.4,-58.2,5.,5.)):                                        # back gardens
    gyvatvorė([(x,d+l),(x,d),(x+2.*w,d)],.46,.3)
    for i in range(4):
        lysvė(x+1.6+2.6*i,d+1.1+.5*(i%2),.9,.5,34,SPALVOS[(i+int(d))%5])
for d0 in (-10.4,-5.4,.4,6.):                                                                                  # beds along the gravel path
    x, d, a = dešinė.at(dešinė.ties(d=d0),8.9)
    lysvė(x,d,1.5,.55,90,SPALVOS[int(d0)%5],a)
eilė_baigta()
gyvatvorės.draw('Gyvatvorės',0,0,0)
žiedai.flush('Terrace flowers')['breeze'] = .3


group('21  •  Žmonės')
r, eina = Random(1923), []
for n,krantas,s0,s1,o0,o1 in ((46,dešinė,dešinė.ties(d=20.),dešinė.ties(d=-60.),.5,1.8),(10,dešinė,dešinė.ties(d=18.),dešinė.ties(d=-12.),6.8,7.5),(40,kairė,kairė.ties(x=-28.),kairė.ties(d=16.),.5,1.4),(30,kairė,kairė.ties(x=-28.),kairė.ties(d=16.),1.6,3.2)):
    for _ in range(n):
        x, d, _a = krantas.at(r.uniform(s0,s1),r.uniform(o0,o1))
        eina.append((x,d,žemė(d)+.01,r.choice((1,2,2,3))))
for x0,x1,d0,d1,n in ((.9,8.4,-49.6,-48.,14),(1.6,8.4,-43.4,-41.4,12),(1.4,8.6,-57.6,-56.4,8),(3.6,8.6,-36.4,-34.6,9),(7.6,9.4,-29.6,-28.,4),(11.,21.,-23.6,-22.,5),(10.6,19.,-38.,-36.4,5),(9.6,17.,-52.2,-50.6,5),(12.6,15.6,-14.,-12.6,2)):
    for _ in range(n):
        x, d = r.uniform(x0,x1), r.uniform(d0,d1)
        eina.append((x,d,žemė(d)+.01,r.choice((1,2,2,3))))
strollers('Klaipėdiečiai',9,eina,vasara,.6)
p = city_parts()
for krantas,s,o,k in ((dešinė,dešinė.ties(d=8.),2.5,1),(dešinė,dešinė.ties(d=-3.6),2.6,-1),(dešinė,dešinė.ties(d=-14.6),2.4,1),(dešinė,dešinė.ties(d=-27.),2.6,-1),(dešinė,dešinė.ties(d=-37.4),2.4,1),(dešinė,dešinė.ties(d=-39.),2.5,1),
                    (dešinė,dešinė.ties(d=-47.8),2.6,-1),(kairė,kairė.ties(x=-22.4),1.6,1),(kairė,kairė.ties(x=-18.),1.4,-1)):
    x, d, a = krantas.at(s,o)
    dviratis(p,x,d,a+(0. if k > 0 else pi),r.choice(vasara))
for d0,n in ((-15.4,6),):                                                   # racks beside the cycle path
    for i in range(n):
        x, d, a = dešinė.at(dešinė.ties(d=d0)+.52*i,3.55)
        dviratis(p,x,d,a+pi/2+r.uniform(-.1,.1))
for u,k in ((-2.6,1),(1.8,-1)):                                            # on the bridge
    x, d, z = tilto.point(u,.3*k,denis(u)+.01)
    dviratis(p,x,d,tilto.kampas+(0. if k > 0 else pi),r.choice(vasara),z)
p.draw('Dviračiai',0,0,0)
eina = []
for _ in range(9):
    u = r.uniform(-4.,4.)
    eina.append((*tilto.point(u,r.choice((-.95,.95)),denis(u)+.01),r.choice((1,2))))
strollers('Ant tilto',4,eina,vasara,.42)
for i,(x,d,z,w,m) in enumerate(vėliavos):
    tricolour('Vėliava %d'%(i+1),x,d,z,w,m,.3-.14*(i%3))


group('22  •  Šviesos')
for (x,d,z),k in šviesos:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Klaipėda • žibintas',xyz(x,d,z),115.*k*dydis(d)**2,.12,'ffc47c').visible_glossy = False
laive = Rėmas(None,SX,SD,vanduo(SD),KURSAS+pi)
for u in (-5.6,-2.4,2.,4.9):              # warm light on deck
    lamp('Denio šviesa',xyz(*laive.point(u,.6,1.9)),46.,.1,'ffb868').visible_glossy = False
for (u,v,z),(U,V,W),k in (((6.4,3.6,2.),(4.3,.4,6.8),420.),((1.8,4.,2.),(-1.6,.4,6.),420.),((-2.6,4.,2.),(-6.2,.6,5.4),420.)):                         # white light into the sails
    lamp('Burių šviesa',xyz(*laive.point(u,v,z)),k,.5,'e8eeff',xyz(*laive.point(U,V,W))).visible_glossy = False
for (x,d,z),(X,D,Z),k in (((-13.6,24.4,.6),(-11.,33.,2.),130.),((-8.,24.6,.6),(-11.6,33.,2.6),130.),((6.,20.6,-.2),(8.,25.,.2),70.),((11.6,18.8,-.2),(10.4,24.4,.2),70.)):
    lamp('Prožektorius',xyz(x,d,žemė(d)+z),k,.4,'ffdcae',xyz(X,D,žemė(D)+Z)).visible_glossy = False


# The ground and the water come last: the moat and the wakes are known now.
kloti()
lieti_vandenį()
