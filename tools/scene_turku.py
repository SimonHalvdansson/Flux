"""Turku. The cathedral above the Aura, and the river on its way past the old town to the castle and the sea.

The camera stands north-east of the church, above the old academic quarter on Piispankatu, and looks south-west (bearing
about 225 degrees). So the choir faces the viewer, the lit north flank runs away to the right and the tower closes the far
end. Upstream of Tuomiokirkkosilta the Aura bows around the hill of the church, then it leaves for the harbour in a long bend.
The order of things from left to right is the true one: the observatory on Vartiovuori, the windmill of Samppalinna, the
cathedral, Suomen Joutsen, the castle, the library with Kakola behind it, St Michael's, the Orthodox church, the art museum.
A picture shows 13 degrees, so both flanks are folded in and the three kilometres to the castle are drawn far shorter.
Beyond the river mouth lies the archipelago: Hirvensalo on the left, Ruissalo on the right, the outer islands behind them.
The evening sun stands in the west, on the right, over the fairway.
"""
from bisect import bisect
from math import asin, atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector

from city_kit import city_bond, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 5.6
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera
from civic import archivolt, frieze, lathe, polygon, rings

lens = bd.Lens()


# --- Lines on the map ------------------------------------------------------------------------

def kayra(points, alku=None):
    """A smooth line through (t, value) points that never overshoots."""
    ts, vs = zip(*points)
    n = len(ts)
    s = [(vs[i+1]-vs[i])/(ts[i+1]-ts[i]) for i in range(n-1)]
    m = [s[0] if alku is None else alku]+[2*a*b/(a+b) if a*b > 0 else 0. for a,b in zip(s,s[1:])]+[s[-1]]

    def f(t):
        t = min(ts[-1],max(ts[0],t))
        i = min(n-2,max(0,bisect(ts,t)-1))
        h = ts[i+1]-ts[i]
        u = (t-ts[i])/h
        return (1+2*u)*(1-u)**2*vs[i]+u*(1-u)**2*h*m[i]+u*u*(3-2*u)*vs[i+1]+u*u*(u-1)*h*m[i+1]
    return f


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


LAHI, KAUKO = 14., 104.                 # the ground is level up to here, and the last house stands there
alku = (lens.see(0.,LAHI+.1,0.)[1]-lens.see(0.,LAHI-.1,0.)[1])/.2
korkeus = kayra([(LAHI,lens.see(0.,LAHI,0.)[1]),(24.,.5065),(40.,.4775),(60.,.4555),(82.,.4355),(KAUKO,.4195)],alku)

town = bd.City('Turku',1229,near=LAHI,far=KAUKO,top=.4195,level=0.,turn=.13,shrink=.42,cell=(9.4,7.6),storey=.5,pitch=.38,
               haze=(.0,.34))
town.base = lambda d: 0. if d <= LAHI else lens.at(0.,korkeus(d),d)[1]
koko = town.size

# The banks of the Aura by depth. The river widens into the harbour, where the castle stands on its cape.
vas = kayra([(-78.,2.7),(-60.,3.6),(-40.,4.85),(-20.,5.85),(-5.,6.3),(10.,6.15),(20.,5.6),(30.,4.85),(45.,3.85),(60.,3.5),(70.,3.4)])
oik = kayra([(-78.,8.3),(-60.,9.),(-40.,9.95),(-20.,10.75),(-5.,11.1),(10.,10.85),(20.,10.2),(30.,9.35),(45.,8.15),(60.,7.7),(72.,8.2),(80.,9.4),(87.,10.4),(93.,9.6),(98.,8.4),(108.,8.)])
MERI = 88.                              # the painted sea begins here


def keski(d):
    return .5*(vas(d)+oik(d))


def suunta(reuna, d):
    """The bearing of a bank as a turn for Frame."""
    return -degrees(atan2(reuna(d+1.)-reuna(d-1.),2.))


def rannikko(x):
    """How far the left bank reaches towards the sound."""
    return 58.+9.*(1.-exp(-max(0.,3.4-x)/11.))


def u_x(u, d):
    """The x that appears u metres right of the middle of the frame at depth d."""
    return u/lens.scale(d,town.base(d))


def vesi(d):
    return town.base(d)-.72*koko(d)


KS, AKSELI = .12, -radians(33.)         # metres of the cathedral, and the bearing of its axis: the tower is farther away and to the right
KIRKKO = (-2.7,1.2)
MAKI = .95
LEVEYS, PITUUS = 4.45, 7.05             # half the axes of the level top of the hill


def kirkkomaki(x, d):
    """Unikankare, the hill of the church: level around the walls, then falling to the streets."""
    a, b = x-KIRKKO[0], d-KIRKKO[1]
    along, across = -a*sin(AKSELI)+b*cos(AKSELI), a*cos(AKSELI)+b*sin(AKSELI)
    return MAKI*(1.-ease((hypot(along/PITUUS,across/LEVEYS)-1.)/.48))


VARTIOVUORI, SAMPPALINNA, KAKOLA, PUOLALA = (u_x(-7.3,39.),39.), (u_x(-3.5,49.),49.), (u_x(12.2,85.),85.), (u_x(20.4,45.),45.)
for (x,d),r,h,q in ((VARTIOVUORI,7.,2.9,5.2),(SAMPPALINNA,4.6,1.6,4.),(KAKOLA,6.2,2.1,4.2),(PUOLALA,4.8,1.9,4.2)):
    town.hill(x,d,r,h,q)


def maa(x, d):
    return town.ground(x,d)+(kirkkomaki(x,d) if d < LAHI else 0.)


# The streets of the near quarter: s runs across them to the right, t away from the viewer. Piispankatu is s = 0.
KATU = 3.
ck, sk = cos(radians(KATU)), sin(radians(KATU))
poikki = ((-7.3,-5.7),(11.8,13.4),(28.2,30.))          # cross streets, from t to t


def ruutu(s, t):
    return -3.4+s*ck+t*sk, -40.-s*sk+t*ck


def paikka(name, s, t, z=0., turn=0.):
    x, d = ruutu(s,t)
    return Frame(name,x,d,maa(x,d)+z,turn-KATU)


def ranta(name, reuna, o, d, z=0., turn=0.):
    """A place o metres from a bank, with its x axis across the river."""
    x = reuna(d)+o
    return Frame(name,x,d,maa(x,d)+z,turn+suunta(reuna,d))


# --- Materials -------------------------------------------------------------------------------

pinnat = []                             # the finishes that also stand far away. They get the air of their distance at the end

for name,tone,shade in (
        ('Rappaus valkoinen','f1ebdd','d5ccbc'), ('Rappaus kerma','ecdcba','ccb68f'), ('Rappaus okra','dfb878','bb9253'), ('Rappaus keltainen','e9c884','c9a15d'), ('Rappaus harmaa','c9c5bd','a19c95'),
        ('Rappaus vihreä','bac4a6','919f80'), ('Rappaus roosa','deb5a1','ba8f7b'), ('Betoni','bdb8ae','928c83'), ('Betoni vaalea','e2ddd2','c2bbae'), ('Kivi','d6ccbb','b0a490'), ('Graniitti','ada59c','857d75'),
        ('Graniitti tumma','827b77','5d5856')):
    surface(name,tone,.8,texture=(shade,(1.3,1.5,1.9),.01))
    pinnat.append(name)
for name,tone,shade in (                # weatherboards: the grain runs level around the house
        ('Punamulta','96402f','6d2d22'), ('Lauta keltainen','dfb262','ba8f43'), ('Lauta kerma','ecdcb6','cbb78c'), ('Lauta valkoinen','f0eadd','cfc6b6'), ('Lauta sininen','87a5b7','658498'),
        ('Lauta vihreä','90a785','6d8662'), ('Lauta harmaa','aca9a1','858279'), ('Lauta roosa','cf957f','ab715e'), ('Lauta ruskea','8a6046','65442f')):
    surface(name,tone,.8,texture=(shade,(.8,.8,19.),.012))
    pinnat.append(name)
for name,tone,shade in (
        ('Pelti musta','4c4e55','36383f'), ('Pelti punainen','83453b','61332b'), ('Pelti vihreä','6f9487','52756a'), ('Pelti harmaa','929ba0','71797f'), ('Pelti ruskea','6b5148','4c3932')):
    surface(name,tone,.52,.12,(shade,(1.1,1.1,1.6),.004))
    pinnat.append(name)
for name,tone,shade,grain in (
        ('Huopa','625d5b','47444a',2.4), ('Huopa harmaa','938f8a','72706c',2.4), ('Kiveys','b7aca0','958a7e',2.4), ('Kiveys vaalea','d2c8b8','b2a796',2.4), ('Nupukivi','a0968c','7b7269',2.6), ('Asfaltti','6d6e76','54555d',1.8),
        ('Sora','d0bd9b','ad9a77',3.), ('Nurmi','7f9d50','5b7a3b',2.2), ('Nurmi tumma','64803f','47602f',2.4), ('Multa','6f5540','4e3a2b',3.), ('Puu','a67c57','7a573c',3.), ('Puu harmaa','a2978a','7a7064',3.), ('Tammi','85583a','5f3d28',3.),
        ('Kallio','a79c94','7c736d',1.6), ('Tuohi','ebe4d8','8d857c',4.), ('Runko','6a5444','4a392e',4.)):
    surface(name,tone,.86,texture=(shade,(grain,)*3,.014))
    pinnat.append(name)
for name,tone in (
        ('Valkoinen','f8f5ec'), ('Punainen','c93a32'), ('Laivasto','25396a'), ('Sininen','3070ad'), ('Vaaleansininen','78b2d0'), ('Keltainen','f0bd3b'), ('Oranssi','ec7c2a'), ('Vihreä','33785a'),
        ('Musta','2a2b30'), ('Iho','dba17b'), ('Iho tumma','a36c49'), ('Hius','3b2b23'), ('Vaalea hius','c9a566'), ('Kumi','2e2e33'), ('Roosa','da7390'), ('Turkoosi','46afa9'), ('Lila','8f69ae')):
    surface(name,tone,.55)
    pinnat.append(name)
for name,tone,shade in (('Tuomiotiili','8f5b49','663d30'), ('Tuomiotiili vaalea','ad7d64','875d49'), ('Tiili','98553f','70392b')):
    city_bond(surface(name,tone,.82,texture=(shade,(1.7,1.9,2.3),.014)))
city_bond(surface('Harmaakivi','a3988c',.82,texture=('766c64',(2.6,2.8,3.4),.03)),True)
surface('Kuparikatto','57585a',.5,.25,('3d3e42',(1.1,1.1,1.6),.006))
surface('Kuparihuippu','4f6a5e',.48,.3,('364a43',(1.1,1.1,1.6),.006))
surface('Rauta','35393e',.45,.4)
surface('Kulta','e9ba4a',.3,.7)
surface('Pronssi','6a5a3f',.42,.35,('43392a',(1.3,1.3,1.3),.006))
surface('Kylki','f6f2e8',.4,.05,('e4dccf',(1.1,1.1,3.),.004))
surface('Köysi','5a493d',.6)
surface('Masto','cf9d5c',.6)
surface('Teräs','b0b9bc',.5,.2,('939ea3',(2.2,2.2,2.6),.006))
surface('Lasi','31495a',.18,.3)
surface('Aurinkopaneeli','2b3c58',.25,.3,('1d2a42',(5.,5.,5.),.001))
surface('Fören keltainen','eda92c',.5,texture=('c9861f',(1.4,1.4,1.4),.004))
surface('Lyhty','ffd796',.32,glow=6.)
surface('Lamppu','ffe2ae',.3,glow=8.)
surface('Punainen valo','ff3b2d',.32,glow=6.)
pinnat += ['Tiili','Rauta','Kulta','Teräs','Lasi']
city_paving(material('Kiveys'),.8,.8,.1)
city_paving(material('Kiveys vaalea'),1.1,.6,.1)
city_paving(material('Nupukivi'),.34,.34,.1)


def hehku(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


ikkunat = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    ikkunat.append('Ikkuna %d'%i)
    surface(ikkunat[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    hehku(ikkunat[-1],tint,gain,(.4,.02,.2,.95,1.05))
    pinnat.append(ikkunat[-1])
surface('Kirkkolasi','37444f',.2,.2,('20262e',(3.,3.,1.5),.001))
hehku('Kirkkolasi','ffb562',1.7,(.16,.01,.04,.8,1.))
foliage('Purje','f8f2e5',('ebe2cf',(1.5,1.5,1.5),.004))
for family,tones in (('Lehmus',('2c4a26','3d6130','52793a','6a9043','84a84f','9dba5f','b7cb74')),
                     ('Vaahtera',('35502a','4a6c33','62853c','7d9d47','99b255','b4c667','cdd982')),
                     ('Koivu',('3d5b2b','557836','6f9340','8bab50','a7c264','c0d47d','d6e19a')),
                     ('Omena',('41602f','5a7c3c','7b9850','a9b67c','dcd0bd','f0dcd6','f8ebe6'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def lasi(rng, warm=False):
    return ikkunat[rng.choice((0,1,2,3,3,4,5) if warm else (0,0,0,1,1,1,2,3,3,4,5))]


# --- Building blocks -------------------------------------------------------------------------

def paikallinen(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def nakyy(f, n, at=(0.,0.,0.)):
    """Whether a surface with this local normal faces the camera."""
    x, d, z = paikallinen(f.p(*at))
    a, b, c = paikallinen(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > 3.


class Osa(city_parts):
    """Local axes inside a shared batch: u across, v away from the front, w up. Turns are in radians."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Osa) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0.,0.)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


def pinta(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def taso(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def sorvi(f, levels, mat, n=8, x=0., d=0., phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def _rima(f, a, b, o, mat):
    """One standing seam from a to b, o to either side."""
    # A low rolled seam. Keep both strips facing up on both slopes so that
    # their baked light agrees with the broad sheet when viewed from above.
    if o[0]*(b[1]-a[1])-o[1]*(b[0]-a[0]) < 0:
        a,b = b,a
    lo, hi = ([(p[0]-o[0],p[1]-o[1],p[2]),(p[0],p[1],p[2]+.014),(p[0]+o[0],p[1]+o[1],p[2])] for p in (a,b))
    for k in (0,1):
        f.face([lo[k],lo[k+1],hi[k+1],hi[k]],mat)


def katto(f, w, l, z, r, mat, muoto='harja', vali=.32):
    """A sheet-metal roof with its ridge along x, gabled or hipped. Slopes that face away stay plain."""
    a, b = w*.5, l*.5
    k = max(.03,a-.8*b) if muoto == 'auma' else a
    n, m = (max(1,round(w/vali)),max(1,round(l/vali))) if vali else (0,0)
    for s in (-1.,1.):
        f.face([(s*a,s*b,z),(-s*a,s*b,z),(-s*k,0.,z+r),(s*k,0.,z+r)],mat)
        if n and nakyy(f,(0.,s*r,b),(0.,s*b*.5,z)):
            for i in range(n+1):
                x = -a+w*i/n
                t = 1. if abs(x) <= k+.001 else max(0.,(a-abs(x))/(a-k))
                if t > .06:
                    _rima(f,(x,s*b,z),(x,s*b*(1.-t),z+r*t),(.017,0.),mat)
        if muoto == 'auma':
            f.face([(s*a,-s*b,z),(s*a,s*b,z),(s*k,0.,z+r)],mat)
            if m and nakyy(f,(s*r,0.,a-k),(s*a*.7,0.,z)):
                for i in range(1,m):
                    d = -b+l*i/m
                    t = 1.-abs(d)/b
                    _rima(f,(s*a,d,z),(s*(a-(a-k)*t),d,z+r*t),(0.,.017),mat)
    if muoto == 'auma':
        f.tube((-k,0.,z+r),(k,0.,z+r),.028,mat,n=5)
        for i in (-1,1):
            for j in (-1,1):
                f.tube((i*a,j*b,z),(i*k,0.,z+r),.022,mat,n=4)
        for i,j,p,q in ((0,-1,w,.04),(0,1,w,.04),(-1,0,.04,l),(1,0,.04,l)):
            f.box(i*a,j*b,z-.03,p,q,.07,mat)
    else:
        f.box(0.,0.,z+r+.01,w,.08,.035,mat)
        for s in (-1,1):                        # barge boards and gutters
            for j in (-1,1):
                f.child(0.,0.,0.,90.).beam((j*b,-s*a,z-.02),(0.,-s*a,z+r-.02),.1,.045,'Valkoinen')
        for j in (-1,1):
            f.box(0.,j*b,z-.03,w,.04,.07,'Valkoinen')
    f.face([(-a,-b,z-.04),(-a,b,z-.04),(a,b,z-.04),(a,-b,z-.04)],mat)


def sivut(f, w, l):
    """The four fronts of a w by l house as (frame, length, seen). A front faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,w),(90.,w*.5,0.,l),(180.,0.,l*.5,w),(-90.,-w*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, nakyy(g,(0.,-1.,0.))


def ikkuna(f, x, z, w, h, rng, karmi='Valkoinen', d=0., warm=False, risti=True):
    pinta(f,x,d-.014,z,w+.075,h+.075,karmi)
    pinta(f,x,d-.027,z,w,h,lasi(rng,warm))
    if risti:
        pinta(f,x,d-.04,z,.022,h,karmi)
        pinta(f,x,d-.04,z+.17*h,w,.022,karmi)


def ovi(g, x, z0, vari='Tammi', portaat=True):
    """A panelled door in its frame, with a step or two down to the street."""
    pinta(g,x,-.015,z0+.24,.36,.5,'Valkoinen')
    pinta(g,x,-.03,z0+.2,.26,.4,vari)
    pinta(g,x,-.03,z0+.445,.26,.06,'Ikkuna 3')
    if portaat:
        g.box(x,-.12,.5*z0-.05,.46,.26,z0+.1,'Graniitti')
        g.box(x,-.28,.25*z0-.05,.52,.14,.5*z0+.1,'Graniitti')


def piippu(f, x, d, z, h, w=.22):
    f.box(x,d,z+h*.5,w,.8*w,h,'Tiili')
    f.box(x,d,z+h+.02,w+.06,.8*w+.06,.045,'Graniitti tumma')


def suippo(w, z0, z1, rise, n=5):
    """The outline of a pointed opening, from its lower left corner."""
    a = [(w/2*(1-(i/n)**1.8),z1-rise+rise*i/n) for i in range(n)]
    return [(-w/2,z0),(w/2,z0)]+a+[(0,z1)]+[(-u,h) for u,h in a[::-1]]


# --- People, traffic and street furniture ------------------------------------------------------

def lyhtypylvas(f, h=1.05, watts=0., varret=1):
    """A lamp post with one or two heads, and a real light if watts is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Rauta',.01*h,n=5)
    f.box(0.,0.,.05*h,.05*h,.05*h,.1*h,'Rauta')
    for s in ((0.,) if varret == 1 else (-1.,1.)):
        if s:
            f.tube((0.,0.,.96*h),(s*.13*h,0.,1.02*h),.008*h,'Rauta',n=4)
        f.lump(s*.13*h,0.,1.05*h,.045*h,.045*h,.05*h,'Lyhty',n=7)
    if watts:
        f.light('Lyhty',(0.,-.05,.95*h),1.6*watts,.1,'ffc27c')


def ihminen(f, rng, h=.38):
    h *= rng.uniform(.88,1.08)
    cloth = rng.choice(('Valkoinen','Valkoinen','Sininen','Punainen','Keltainen','Vaaleansininen','Vihreä','Roosa','Laivasto','Oranssi','Turkoosi','Lila'))
    legs, skin = rng.choice(('Laivasto','Laivasto','Musta','Rappaus kerma','Rappaus harmaa')), rng.choice(('Iho','Iho','Iho','Iho tumma'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,cloth if rng.random() < .6 else skin,n=4)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Hius','Hius','Vaalea hius','Vaalea hius','Punainen','Valkoinen')),.045*h,n=5)


def vaki(name, spots, rng, h=.38):
    """Couples and small groups around (x, d, how many)."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.52*h
            p, q = x+r*cos(a)+rng.uniform(-.03,.03), d+r*sin(a)+rng.uniform(-.03,.03)
            ihminen(f.child(p,q,maa(p,q)+.04,rng.uniform(0.,360.)),rng,h)


def auto(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Lasi')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Kumi',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lamppu')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Punainen valo')


lakat = ('Valkoinen','Teräs','Punainen','Sininen','Laivasto','Musta','Vaaleansininen','Rappaus harmaa','Pelti harmaa')


def bussi(f, l, vari='Keltainen'):
    """A city bus, its nose towards +x."""
    w, h = .25*l, .3*l
    f.box(0.,0.,.5*h+.05*l,l,w,h-.02*l,vari)
    f.box(0.,0.,h+.052*l,.96*l,.9*w,.03*l,'Valkoinen')
    for s in (-1,1):
        f.box(0.,s*w*.5,.66*h+.05*l,.92*l,.02,.36*h,'Lasi')
        for u in (-.32,.32):
            f.tube((u*l,s*.4*w,.055*l),(u*l,s*.52*w,.055*l),.055*l,'Kumi',n=9)
        f.box(.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Lamppu')
        f.box(-.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Punainen valo')
    f.box(.5*l,0.,.68*h+.05*l,.02,.86*w,.42*h,'Lasi')


def pyora(f, rng, ajaja=True, h=.38):
    """A bicycle towards +x, with a rider or parked."""
    vari, r, a = rng.choice(('Punainen','Sininen','Musta','Vihreä','Turkoosi','Oranssi')), .2*h, .31*h
    ring = [(cos(2*pi*i/8),sin(2*pi*i/8)) for i in range(8)]
    for u in (-a,a):
        for (p,q),(b,c) in zip(ring,ring[1:]+ring[:1]):
            for s in (-1,1):
                f.face([(u+r*p,s*.007,r+r*q),(u+r*b,s*.007,r+r*c),(u+.78*r*b,s*.007,r+.78*r*c),(u+.78*r*p,s*.007,r+.78*r*q)][::-s],'Kumi')
    satula, ohjain, poljin = (-.1*h,.54*h), (.22*h,.6*h), (-.02*h,.18*h)
    for p,q in (((-a,r),satula),(satula,poljin),(poljin,(-a,r)),((-.08*h,.48*h),(.23*h,.5*h)),(poljin,(.24*h,.46*h)),((a,r),ohjain)):
        f.tube((p[0],0.,p[1]),(q[0],0.,q[1]),.018*h,vari,n=4)
    f.tube((ohjain[0],-.12*h,ohjain[1]),(ohjain[0],.12*h,ohjain[1]),.016*h,'Musta',n=4)
    f.box(satula[0],0.,.555*h,.14*h,.07*h,.03*h,'Musta')
    if ajaja:
        cloth = rng.choice(('Valkoinen','Keltainen','Sininen','Punainen','Oranssi','Turkoosi','Laivasto'))
        for s in (-1,1):
            f.tube((-.1*h,s*.05*h,.58*h),(.07*h,s*.06*h,.44*h-.07*h*s),.045*h,'Laivasto',n=4)
            f.tube((.07*h,s*.06*h,.44*h-.07*h*s),(-.02*h,s*.06*h,.16*h-.07*h*s),.036*h,'Laivasto',n=4)
            f.tube((.04*h,s*.1*h,.85*h),(.21*h,s*.1*h,.61*h),.028*h,cloth,n=4)
        f.tube((-.1*h,0.,.57*h),(.04*h,0.,.88*h),.085*h,cloth,.1*h,n=6)
        f.lump(.08*h,0.,.98*h,.06*h,.058*h,.075*h,'Iho',n=6)
        f.lump(.07*h,0.,1.02*h,.072*h,.066*h,.052*h,rng.choice(('Punainen','Valkoinen','Keltainen','Musta')),n=6)


def penkki(f, w=.6):
    f.box(0.,0.,.15,w,.17,.03,'Puu')
    f.box(0.,.09,.27,w,.025,.12,'Puu')
    for s in (-1,1):
        f.box(s*w*.38,.01,.07,.035,.16,.15,'Rauta')


def kukkia(f, w, l, rng, z=.03, varit=('Oranssi','Keltainen','Punainen','Valkoinen','Roosa')):
    """A bed or a box of low flowers."""
    f.box(0.,0.,z,w,l,2*z,'Nurmi tumma')
    for i in range(round(40*w*l/.45)):
        f.lump(rng.uniform(-.46,.46)*w,rng.uniform(-.42,.42)*l,2*z+.02,.05,.05,.045,rng.choice(varit),rng,n=5,bands=2)


def varjo(f, r, kangas, h=.74):
    """A parasol."""
    f.tube((0.,0.,0.),(0.,0.,h),.012,'Valkoinen',n=4)
    sorvi(f,[(.8*h,r),(.82*h,.97*r),(1.04*h,.02)],kangas,8)


def poyta(f, rng, kangas=None, k=1.):
    """A café table with its chairs, below a parasol if a cloth is given."""
    f.tube((0.,0.,0.),(0.,0.,.22*k),.014*k,'Rauta',n=4)
    sorvi(f,[(.22*k,.13*k),(.24*k,.13*k)],'Puu',8)
    for a in (rng.uniform(0.,6.28)+j*2.09 for j in range(3)):
        g = f.child(.25*k*cos(a),.25*k*sin(a),0.,degrees(a)-90.)
        g.box(0.,0.,.07*k,.13*k,.13*k,.14*k,'Puu')
        g.box(0.,.065*k,.2*k,.13*k,.02*k,.14*k,'Puu')
    if kangas:
        varjo(f,.45*k,kangas,.74*k)


def aita(name, points, h=.26, mat='Valkoinen', z=0.):
    """A picket fence through (x, d) points."""
    f = Frame(name)
    for (a,b),(p,q) in zip(points,points[1:]):
        m = hypot(p-a,q-b)
        n = max(1,round(m/.13))
        g = f.child(.5*(a+p),.5*(b+q),z+maa(.5*(a+p),.5*(b+q)),degrees(atan2(q-b,p-a)))
        for w in (.3,.78):
            g.box(0.,0.,w*h,m,.025,.03,mat)
        for i in range(n+1):
            x = m*(i/n-.5)
            if i%6 == 0:
                g.box(x,0.,.5*h,.05,.05,1.08*h,mat)
            else:
                for s in (-1,1):
                    pinta(g if s < 0 else g.child(0.,0.,0.,180.),x if s < 0 else -x,-.02,.52*h,.06,h,mat)


tuuli = 24.                             # where the wind blows to. The flags follow it


def siniristi(f, h, l, o=0.):
    """The blue cross of Finland on a white pole. The cloth moves in the app."""
    f.tube((0.,0.,0.),(0.,0.,h),.008+.006*h,'Valkoinen',.007,n=6)
    f.lump(0.,0.,h,.025,.025,.025,'Kulta',n=6)
    us, vs = (0.,.1,.19,.278,.361,.444,.55,.66,.77,.885,1.), (0.,.182,.364,.5,.636,.818,1.)
    b = city_parts()
    m = len(vs)
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.611*l*v-.1*l*u*u) for u in us for v in vs]
    for tone in ('Valkoinen','Sininen'):
        faces = [(i*m+j,i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(us)-1) for j in range(m-1) if (i in (3,4) or j in (2,3)) == (tone == 'Sininen')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    b.draw('Siniristiliput',*paikallinen(f.p(0.,0.,.985*h)),radians(tuuli+o))['breeze'] = 1.


# --- Trees -----------------------------------------------------------------------------------

def puu(f, h, r, rng, count=13, suku='Lehmus', name='Crown clusters • Lehmukset', runko='Runko', sävy=3.1, ala=.3):
    """A broadleaf: a stem and a dome of sprays, paler towards the top."""
    f.tube((0.,0.,-.05),(.01*h,0.,h*(ala+.12)),.03*h**.8,runko,.02*h**.8,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = 1.-2.*(i+.5)/count
        a, q = 2.39996*i+rng.uniform(-.3,.3), .64*r*sqrt(max(0.,1.-.84*c*c))*(1.-.16*c)*rng.uniform(.88,1.1)
        k = r*rng.uniform(.4,.5)*(1.-.12*c)
        crown.spray(q*cos(a),q*sin(a),h*(.5*(1.+ala)-.01+.36*(1.-ala)*c+rng.uniform(-.015,.015)),k,k,.24*(1.-ala)*h*rng.uniform(.9,1.1),
                    '%s %d'%(suku,max(1,min(5,round(sävy+1.35*c+rng.uniform(-.6,.6))))),rng,n=6)
    crown.finish_crown(first)


def lehmus(name, x, d, h, r, rng, count=13):
    puu(Frame(name+' • rungot',x,d,maa(x,d)),h,r,rng,count)


def omenapuu(f, h, rng):
    puu(f,h,.42*h,rng,8,'Omena','Crown clusters • Omenapuut',sävy=3.5,ala=.26)


def koivu(f, h, rng, count=11):
    puu(f,h,.3*h,rng,count,'Koivu','Crown clusters • Koivut','Tuohi',3.2,.24)


def pensas(f, w, l, h, rng, suku='Lehmus 2'):
    """A clipped hedge or a shrub."""
    n = max(1,round(w/(.8*l)))
    for i in range(n):
        f.lump((i-(n-1)*.5)*w/n,0.,.5*h,.62*w/n+.05,.62*l,.56*h,suku,rng,n=7)


# --- Boats -----------------------------------------------------------------------------------

def runko(f, l, beam, vari, raita, sheer=1., pera=False, kansi='Puu'):
    """Swept hull along x with a sheer stripe and a gunwale. The waterline is at zero."""
    last = None
    for u,b,h in ((-.49,.72 if pera else .3,.97),(-.4,.9 if pera else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((vari,vari,raita)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],kansi)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],vari)
        last = flanks


def purje(f, a, b, c, vatsa, mat, n=4):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+vatsa[k]*q for k in range(3)))
        rows.append(row)
    for low,up in zip(rows,rows[1:]):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],mat)
            f.face([up[i],up[i+1],low[i+1],low[i]],mat)


def soutuvene(f, l, vari, rng, soutaja=False):
    """A clinker-built rowing boat, wooden inside."""
    runko(f,l,.34*l,vari,'Valkoinen',.9,False,'Puu')
    for u in (-.3,-.06,.18):
        f.box(u*l,0.,.118*l,.07*l,.28*l,.02*l,'Puu harmaa')
    if soutaja:
        ihminen(f.child(-.06*l,0.,.02*l,90.),rng,.36)
        for s in (-1,1):
            f.tube((.0,s*.12*l,.17*l),(.06*l,s*.46*l,.0),.012*l,'Puu',n=4)


def moottorivene(f, l, raita):
    """A small cabin cruiser."""
    runko(f,l,.34*l,'Kylki',raita,1.05,True,'Puu')
    f.box(.06*l,0.,.18*l,.36*l,.24*l,.11*l,'Valkoinen')
    f.box(.07*l,0.,.205*l,.37*l,.245*l,.05*l,'Lasi')
    f.box(.04*l,0.,.245*l,.4*l,.26*l,.02*l,'Valkoinen')
    f.tube((-.05*l,0.,.25*l),(-.05*l,0.,.42*l),.008*l,'Teräs',n=4)


def purjevene(f, l, raita, tuulessa=1., purjeet=True):
    """A yacht under sail, or with a covered boom at her berth."""
    runko(f,l,.29*l,'Kylki',raita,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Valkoinen')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Teräs',.007*l,n=4)
    if not purjeet:
        f.tube((.06*l,0.,.25*l),(-.36*l,.03*l*tuulessa,.265*l),.026*l,raita,n=5)
        return
    y = .07*l*tuulessa
    f.tube((.07*l,0.,.25*l),(-.38*l,y*1.6,.24*l),.01*l,'Teräs',n=4)
    purje(f,(.065*l,0.,.27*l),(-.37*l,y*1.6,.26*l),(.07*l,0.,.96*m),(0.,y*1.3,0.),'Purje')
    purje(f,(.49*l,0.,.17*l),(.02*l,y*1.5,.2*l),(.1*l,0.,.86*m),(0.,y*1.6,0.),'Purje')


def ravintolalaiva(f, l, kylki, raita, kangas, rng, laituriin=1):
    """A restaurant boat: a lit saloon, tables under an awning on the upper deck and a string of bulbs."""
    w = .23*l
    runko(f,l,w,kylki,raita,.62,True,'Puu')
    z = .082*l
    f.box(-.04*l,0.,z+.045*l,.66*l,.8*w,.09*l,'Valkoinen')
    for s in (-1,1):
        g = f.child(-.04*l,s*.4*w,0.,0. if s < 0 else 180.)
        for i in range(9):
            pinta(g,(i-4)*.07*l,-.012,z+.052*l,.05*l,.045*l,rng.choice(('Ikkuna 5','Ikkuna 3','Ikkuna 2')))
    f.box(-.04*l,0.,z+.096*l,.7*l,.92*w,.012*l,'Puu')
    top = z+.102*l
    for s in (-1,1):                            # rail and awning posts
        f.box(-.04*l,s*.45*w,top+.045*l,.7*l,.008*l,.008*l,'Valkoinen')
        for i in range(6):
            f.tube(((-.38+.136*i)*l,s*.45*w,top),((-.38+.136*i)*l,s*.45*w,top+(.12*l if i in (0,1,3) else .045*l)),.005*l,'Valkoinen',n=4)
    a, b, h = -.39*l, .03*l, top+.12*l
    for s in (-1,1):
        f.face([(a,s*.52*w,h),(b,s*.52*w,h),(b,0.,h+.045*l),(a,0.,h+.045*l)][::-s],kangas)
        f.face([(a,s*.52*w,h-.02*l),(b,s*.52*w,h-.02*l),(b,s*.52*w,h),(a,s*.52*w,h)][::-s],'Valkoinen')
    f.face([(a,-.52*w,h),(a,0.,h+.045*l),(a,.52*w,h)],kangas)
    for i in range(3):                          # open tables forward
        poyta(f.child((.1+.085*i)*l,(-.17,.16,-.12)[i]*w,top),rng,kangas if i == 1 else None,.17*l)
    ihminen(f.child(.05*l,.2*w,top),rng,.07*l)
    ihminen(f.child(.22*l,-.3*w,top,50.),rng,.07*l)
    f.box(.24*l,0.,z+.13*l,.09*l,.42*w,.07*l,'Valkoinen')
    pinta(f.child(.24*l+.046*l,0.,0.,90.),0.,0.,z+.14*l,.38*w,.035*l,'Lasi')
    mast = .3*l, 0., top+.3*l
    f.tube((mast[0],0.,top),mast,.007*l,'Masto',.004*l,n=5)
    ends = ((.5*l,0.,.2*l),mast,(-.48*l,0.,h+.02*l))
    for p,q in zip(ends,ends[1:]):
        line = [tuple(p[k]+(q[k]-p[k])*t/8.-(k == 2)*.05*l*sin(pi*t/8.) for k in range(3)) for t in range(9)]
        f.line(line,.0022*l,'Köysi',n=3)
        for c in line[1:-1]:
            f.lump(*c,.008*l,.008*l,.01*l,'Lyhty',n=4,bands=2)
    f.box(-.1*l,laituriin*(.5*w+.07*l),.11*l,.05*l,.2*l,.012*l,'Puu harmaa')


# --- Ground, streets and quays -----------------------------------------------------------------

def rivit(a, b, askel, kasvu=1.):
    """Depths from a to b, whose steps grow by this factor."""
    out = [a]
    while out[-1] < b-.6*askel:
        out.append(min(b,out[-1]+askel))
        askel *= kasvu
    out[-1] = b
    return out


def kaista(name, s0, s1, t0, t1, z, mat, ns=1, askel=1.):
    """A strip of ground in the street grid."""
    nt = max(1,round((t1-t0)/askel))
    def p(i, j):
        x, d = ruutu(s0+(s1-s0)*i/ns,t0+(t1-t0)*j/nt)
        return xyz(x,d,maa(x,d)+z)
    grid_mesh(name,ns,nt,p,mat)


def nauha(name, reuna, o0, o1, d0, d1, z, mat, n=1, askel=1.2, far=False):
    """A strip along a bank, o0 to o1 metres from it. far lets it shrink with the distance."""
    ds = rivit(d0,d1,askel)
    def p(i, j):
        d = ds[j]
        k = koko(d) if far else 1.
        x = reuna(d)+k*(o0+(o1-o0)*i/n)
        return xyz(x,d,maa(x,d)+k*z)
    grid_mesh(name,n,len(ds)-1,p,mat)


def poikkikatu(name, x0, x1, d0, d1, z, mat, n=24):
    """A piece of a cross street or a square between two lines of sight."""
    m = max(1,round((d1-d0)/1.))
    def p(i, j):
        d = d0+(d1-d0)*j/m
        a, b = (v(d) if callable(v) else v for v in (x0,x1))
        x = a+(b-a)*i/n
        return xyz(x,d,maa(x,d)+z)
    grid_mesh(name,n,m,p,mat)


def alusta():
    """Lawns on the left bank and paving on the right, then the floor below the far town."""
    ulos = lambda d: lens.reach(d)+1.
    for ds,n,pot in ((rivit(-78.,-12.,1.6),20,1.),(rivit(-12.,LAHI+1.,.45),78,1.35)):
        grid_mesh('Continuous park',n,len(ds)-1,lambda i,j: (lambda x,d: xyz(x,d,maa(x,d)))(-ulos(ds[j])+(vas(ds[j])-.3+ulos(ds[j]))*(1.-(1.-i/n)**pot),ds[j]),'Nurmi')
    ds2 = rivit(-78.,LAHI+1.,1.5)
    grid_mesh('Service lane',12,len(ds2)-1,lambda i,j: xyz(oik(ds2[j])+.3+(ulos(ds2[j])+6.-oik(ds2[j]))*i/12,ds2[j],0.),'Kiveys')  # the last tab looks behind the houses
    nauha('Continuous park',oik,10.1,15.4,-78.,-27.6,.02,'Nurmi',3)
    n, m = 44, 46

    def vasen(i, j):
        q = ((n-i)/n)**1.1
        loppu = 58.+9.*(1.-exp(-36.*q/11.))
        d = LAHI+1.+(loppu-LAHI-1.)*min(1.,j/m)+(0.,.8,1.2)[max(0,j-m)]
        x = vas(d)-.3*koko(d)-q*(lens.reach(d)+2.+vas(d))
        return xyz(x,d,maa(x,d)-.07*koko(d) if j <= m else vesi(d)+(.03,-.3)[j-m-1])
    grid_mesh('Plain',n,m+2,vasen,'Nurmi')
    ds3 = rivit(LAHI+1.,KAUKO,1.3,1.012)
    grid_mesh('Plain',40,len(ds3)-1,lambda i,j: (lambda x,d: xyz(x,d,maa(x,d)-.07*koko(d)))(oik(ds3[j])+.3*koko(ds3[j])+(lens.reach(ds3[j])+2.-oik(ds3[j]))*(i/40)**1.1,ds3[j]),'Nurmi')


def kadut(rng):
    """The cobbled streets around Piispankatu, the lanes along both quays and the street over the bridge."""
    valit = ((-38.,poikki[0][0]),(poikki[0][1],poikki[1][0]),(poikki[1][1],poikki[2][0]))
    for a,b in valit:
        for s in (0.,-11.5):
            kaista('Road bed',s-.8,s+.8,a,b,.03,'Nupukivi')
            for o in (-1.,1.):
                kaista('Hand-laid limestone paving',s+min(.8*o,1.25*o),s+max(.8*o,1.25*o),a,b,.05,'Kiveys vaalea')
    for a,b in poikki:
        kaista('Road bed',-25.,4.95,a,b,.03,'Nupukivi',24,.8)
    nauha('Road bed',vas,-3.4,-2.35,-78.,10.3,.05,'Nupukivi',3)
    nauha('Hand-laid limestone paving',vas,-3.7,-3.4,-78.,10.3,.07,'Kiveys vaalea')
    nauha('Gravel',vas,-1.65,-.4,-78.,10.3,.05,'Sora',2)
    nauha('Hand-laid limestone paving',oik,.4,2.1,-78.,10.4,.03,'Kiveys vaalea',2)
    nauha('Road bed',oik,2.1,4.05,-78.,10.4,.02,'Asfaltti')
    nauha('Hand-laid limestone paving',oik,4.05,4.6,-78.,10.4,.04,'Kiveys vaalea')
    raita = Frame('Ajoradan viivat')
    for i in range(52):
        d = -76.+1.65*i
        g = ranta('Ajoradan viivat',oik,3.07,d,.03)
        g.box(0.,0.,0.,.05,.62,.012,'Valkoinen')
    for d0,d1 in ((-40.9,-39.1),(-17.4,-15.6)):
        poikkikatu('Road bed',lambda d: oik(d)+4.6,lambda d: lens.reach(d)+1.,d0,d1,.03,'Asfaltti',6)
    # the street over the bridge, from edge to edge
    poikkikatu('Road bed',lambda d: -lens.reach(d)-1.,lambda d: vas(d)-.3,10.5,12.6,.05,'Asfaltti',60)
    poikkikatu('Road bed',lambda d: oik(d)+.3,lambda d: lens.reach(d)+1.,10.5,12.6,.05,'Asfaltti',12)
    for a,b in ((lambda d: -lens.reach(d)-1.,lambda d: vas(d)-.3),(lambda d: oik(d)+.3,lambda d: lens.reach(d)+1.)):
        poikkikatu('Hand-laid limestone paving',a,b,12.6,13.2,.07,'Kiveys vaalea',40)
    for i in range(34):
        x = -24.+1.4*i
        if not vas(11.5)-.6 < x < oik(11.5)+.6:
            raita.child(x,11.55,maa(x,11.55)+.06).box(0.,0.,0.,.62,.05,.012,'Valkoinen')
    for reuna,s in ((oik,1),):                  # the crossing by the bridge
        for i in range(7):
            raita.child(reuna(9.6)+2.25+.28*i,9.6,.035).box(0.,0.,0.,.15,.9,.012,'Valkoinen')


def rantamuurit(rng):
    """Granite walls and copings along both banks, with ladders, bollards and stairs to the water."""
    k, top = Frame('Rantamuurit'), Frame('Quay coping')
    for reuna,s,loppu in ((vas,-1,58.6),(oik,1,KAUKO)):
        ds = rivit(-78.,loppu,1.05,1.008)
        for a,b in zip(ds,ds[1:]):
            m, n = koko(a), koko(b)
            x, y = reuna(a), reuna(b)
            ja, jb = town.base(a)+.09*m, town.base(b)+.09*n
            f = [(x,a,vesi(a)-.5*m),(y,b,vesi(b)-.5*n),(y,b,jb-.12*n),(x,a,ja-.12*m)]
            k.face(f if s < 0 else f[::-1],'Graniitti tumma')
            o = -.05*s                          # the coping leans out over the wall
            f = [(x+o*m,a,ja-.12*m),(y+o*n,b,jb-.12*n),(y+o*n,b,jb),(x+o*m,a,ja)]
            k.face(f if s < 0 else f[::-1],'Graniitti')
            f = [(x+o*m,a,ja),(y+o*n,b,jb),(y+.36*s*n,b,jb),(x+.36*s*m,a,ja)]
            top.face(f[::-1] if s < 0 else f,'Graniitti')
            f = [(x+.36*s*m,a,ja),(y+.36*s*n,b,jb),(y+.36*s*n,b,jb-.1*n),(x+.36*s*m,a,ja-.1*m)]
            top.face(f[::-1] if s < 0 else f,'Graniitti')
        for i in range(23):
            d = -60.+3.05*i
            g = ranta('Rantamuurit',reuna,.2*s,d,.09)
            sorvi(g,[(0.,.07),(.13,.05),(.14,.085),(.18,.085)],'Rauta',7)
        for i in range(9):
            d = -55.+7.6*i+(2. if s > 0 else 0.)
            g = ranta('Rantamuurit',reuna,-.075*s,d)
            for o in (-.09,.09):
                g.tube((0.,o,-.85),(0.,o,.16),.012,'Rauta',n=4)
            for j in range(5):
                g.tube((0.,-.09,-.68+.17*j),(0.,.09,-.68+.17*j),.01,'Rauta',n=4)


# x, d, heading, length and strength of the wake of all that is under way
kulkijat = [(7.6,-26.,96.,1.25,.4),(9.14,-3.53,-84.,1.5,.9),(6.9,26.,-86.,1.5,.75),(5.6,71.6,-86.,2.2,.8),(-3.4,68.,-150.,1.5,.8),(-12.4,73.5,20.,1.9,.45),(-20.5,77.5,-14.,1.8,.4),(-6.6,79.,200.,1.7,.45),(-25.5,83.,190.,1.7,.4)]


def vedenpinta():
    """The river and the harbour: lanes of wind, wakes, and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    for slot,value in (('Roughness',.15),('Metallic',.24),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('24464b')
    ramp.color_ramp.elements[1].color = color('44706f')

    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']

    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node

    mix = add('ShaderNodeMixRGB')
    link(field('Tuuli'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('83aebd')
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

    parts = []                              # the sun sets on one side and rises on the other. Each has a path of its own
    for label,share in (('Lasku',dict(evening=1.3,dusk=.14)),('Nousu',dict(dawn=.7))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(math('MULTIPLY',math('ADD',*parts).outputs[0],grain((2.4,2.4,1.),.47,.66)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f0f8f6')
    link(math('MULTIPLY',field('Vaahto'),grain((6.4,6.4,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])

    def pinnoita(name, ds, n, vasen, oikea):
        fields = {'Vaahto':[],'Tuuli':[],'Lasku':[],'Nousu':[]}

        def swell(i, j):
            d = ds[j]
            a, b = vasen(d), oikea(d)
            x, k = a+(b-a)*i/n, koko(d)
            froth = 0.
            for p,q,yaw,l,power in kulkijat:
                c, s = cos(radians(yaw)), sin(radians(yaw))
                back, side = -((x-p)*c+(d-q)*s)-.2*l, abs((d-q)*c-(x-p)*s)
                if back > -.6*l and side < 2.*l:
                    e = max(0.,back)
                    rim = exp(-((side-.13*l-.2*e)/(.05*l+.03*e))**2)*(back > 0. or side > .1*l)
                    froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*e))**2)*(back > 0.))*exp(-e/(2.*l)))
            away, u = min(1.,max(0.,(d+20.)/90.)), x*lens.scale(d,vesi(d))
            fields['Vaahto'].append(min(1.,froth))
            fields['Tuuli'].append(max(0.,min(.6,(.08+.36*away)*(.5+.5*sin(.42*d+.9*sin(.3*x+.4)+.12*x)*cos(.23*d-.05*x+1.))+.1*away)))
            for label,place in (('Lasku',sunset),('Nousu',sunrise)):
                fields[label].append(exp(-((u-place)/(.8+.02*max(0.,90.-d)))**2)*min(1.,max(0.,(d+16.)/60.)))
            z = .01*k*sin(1.4*x+3.3*d+.8*sin(.9*x-.6*d))+.007*k*cos(1.9*x-5.2*d)+.018*fields['Vaahto'][-1]*k
            return xyz(x,d,vesi(d)+z)
        ob = grid_mesh(name,n,len(ds)-1,swell,'Fjord')
        for label,values in fields.items():
            ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)

    ulos = lambda d: -lens.reach(d)-1.5
    pinnoita('Aurajoki',rivit(-78.,55.,.42,1.0015),26,lambda d: vas(d)-.05,lambda d: oik(d)+.05)
    # Carry the harbour under the ferry quay and past the lower sea sheet.
    # A sideways glance aft of the steamer otherwise sees sky between them.
    pinnoita('Satama-allas',rivit(55.,MERI+7.,.38),120,lambda d: vas(d)-.05 if d < 55.05 else ulos(d),
             lambda d: oik(d)+.05+min(.85,max(0.,(d-76.)*.17)))


# --- Houses ------------------------------------------------------------------------------------

KRS = .56                               # one storey


def kattoikkuna(f, x, b, z, r, vari, pelti, rng, s=-1):
    """A small gabled dormer on the slope towards -d or +d."""
    g = f.child(x,s*.6*b,z+.4*r,0. if s < 0 else 180.)
    y = .26*b
    g.box(0.,.5*y,.17,.46,y+.09,.5,vari)
    ikkuna(g.child(0.,-.045,0.),0.,.21,.25,.3,rng)
    for e in (-1,1):
        g.face([(e*.28,-.09,.39),(e*.28,1.9*y,.39),(0.,1.9*y,.62),(0.,-.09,.62)][::-e],pelti)
        g.face([(e*.28,-.09,.36),(e*.28,1.9*y,.36),(e*.28,1.9*y,.39),(e*.28,-.09,.39)][::e],'Valkoinen')
    g.face([(-.23,-.05,.4),(.23,-.05,.4),(0.,-.05,.59)],vari)


def talo(f, w, l, n, vari, pelti, rng, *, muoto='harja', lauta=True, h=KRS, r=None, takt=.56, ovet=(0,), kuisti=None, erkkerit=0, savut=1, liike=()):
    """A house of the old quarter: boards with white corners, or plaster with a cornice, below a standing-seam roof."""
    soc, top = .14, .14+n*h+(.14 if lauta else .1)
    r = r or (.44 if muoto == 'harja' else .36)*l
    karmi = 'Lauta harmaa' if vari in ('Lauta valkoinen','Rappaus valkoinen') else 'Valkoinen'
    f.box(0.,0.,.5*soc-.1,w+.05,l+.05,soc+.2,'Graniitti')
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        paaty = muoto == 'harja' and k%2
        g.face([(-.5*m,0.,soc),(.5*m,0.,soc),(.5*m,0.,top)]+([(0.,0.,top+r-.03)] if paaty else [])+[(-.5*m,0.,top)],vari)
        if not seen:
            continue
        bays = max(2,round((m-.3)/takt))
        step = (m-.3)/bays
        for j in range(n):
            z = soc+(j+.56)*h
            for i in range(bays):
                x = (i-(bays-1)*.5)*step
                if j == 0 and k in liike:
                    pinta(g,x,-.014,soc+.25,step-.1,.46,'Rauta')
                    pinta(g,x,-.028,soc+.25,step-.16,.38,rng.choice(('Ikkuna 3','Ikkuna 4','Ikkuna 5')))
                    continue
                if j == 0 and k in ovet and i == bays//2:
                    ovi(g,x,soc,rng.choice(('Tammi','Vihreä','Lauta sininen','Punamulta')))
                    continue
                ikkuna(g,x,z,.22 if lauta else .24,.34 if lauta else .37,rng,karmi)
                if not lauta:
                    g.box(x,-.03,z-.24,.33,.05,.03,'Kivi')
            if j and not lauta:
                g.box(0.,-.018,soc+j*h+.02,m+.03,.04,.04,'Rappaus valkoinen')
        if k in liike:
            kangas = rng.choice(('Oranssi','Purje','Punamulta','Lauta vihreä','Laivasto'))
            g.face([(-.46*m,-.34,soc+.44),(.46*m,-.34,soc+.44),(.46*m,-.02,soc+.56),(-.46*m,-.02,soc+.56)],kangas)
        if paaty:
            ikkuna(g,0.,top+.32*r,.2,.27,rng,karmi)
        for s in (-1,1):
            g.box(s*(.5*m-.035),-.008,.5*(soc+top),.075,.035,top-soc,karmi if lauta else 'Rappaus valkoinen')
        if lauta:
            g.box(0.,-.008,top-.05,m,.03,.09,karmi)
            if n > 1:
                g.box(0.,-.008,soc+h+.05,m,.025,.05,karmi)
        else:
            g.box(0.,-.045,top-.04,m+.09,.1,.09,'Rappaus valkoinen')
    katto(f,w+.26,l+.3,top,r,pelti,muoto)
    for i in range(savut):
        x = (.24 if i else -.2)*w
        piippu(f,x,.1*l,top+.62*r,.55*r+.1)
    b = .5*l+.15
    for i in range(erkkerit):
        x = (i-(erkkerit-1)*.5)*w*.36+.06*w
        for s in (-1,1):
            if nakyy(f,(0.,s*r,b),(x,s*.6*b,top)):
                kattoikkuna(f,x,b,top,r,vari,pelti,rng,s)
    if kuisti is not None:                      # a glazed porch on one front
        g = list(sivut(f,w,l))[kuisti][0]
        g.box(0.,-.24,.36,.86,.5,.7,'Lauta valkoinen')
        for q,m in ((g.child(0.,-.49,0.),.86),(g.child(.43,-.24,0.,90.),.5),(g.child(-.43,-.24,0.,-90.),.5)):
            for i in range(max(2,round(m/.24))):
                e = m/max(2,round(m/.24))
                pinta(q,(i+.5)*e-.5*m,-.012,.45,e-.05,.34,lasi(rng,True))
        g.face([(-.5,-.56,.72),(.5,-.56,.72),(.5,0.,.92),(-.5,0.,.92)],pelti)
    return top+r


def kerrostalo(f, w, l, n, vari, rng, *, h=.52, parvekkeet=(), nauhaikkunat=False, terassi=True, liike=()):
    """A block of flats with a flat roof to live on: parapet, stair head, vents, a terrace with plants."""
    top = .1+n*h
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        g.face([(-.5*m,0.,-.1),(.5*m,0.,-.1),(.5*m,0.,top+.16),(-.5*m,0.,top+.16)],vari)
        if not seen:
            continue
        bays = max(2,round(m/.62))
        step = (m-.16)/bays
        for j in range(n):
            z = .1+(j+.54)*h
            if j == 0 and k in liike:
                for i in range(bays):
                    x = (i-(bays-1)*.5)*step
                    pinta(g,x,-.014,.3,step-.07,.42,'Rauta')
                    pinta(g,x,-.028,.29,step-.13,.34,rng.choice(('Ikkuna 3','Ikkuna 4','Ikkuna 5','Ikkuna 2')))
                g.face([(-.47*m,-.3,.5),(.47*m,-.3,.5),(.47*m,-.02,.6),(-.47*m,-.02,.6)],rng.choice(('Laivasto','Punamulta','Purje','Lauta vihreä')))
                continue
            for i in range(bays):
                x = (i-(bays-1)*.5)*step
                if nauhaikkunat:
                    pinta(g,x,-.014,z,step-.03,.31,'Valkoinen')
                    pinta(g,x,-.026,z,step-.09,.25,lasi(rng))
                else:
                    ikkuna(g,x,z,.27,.32,rng)
                if k in parvekkeet and i%3 == 1 and j:
                    g.box(x,-.13,z-.25,step+.02,.27,.035,'Betoni vaalea')
                    for q,e in ((g.child(x,-.265,0.),step+.02),(g.child(x+.5*step,-.13,0.,90.),.26),(g.child(x-.5*step,-.13,0.,-90.),.26)):
                        pinta(q,0.,0.,z-.13,e,.2,rng.choice(('Lasi','Valkoinen','Teräs')) if not i%2 else 'Valkoinen')
        g.box(0.,-.02,top+.17,m+.05,.12,.05,'Pelti harmaa')
        if j and not nauhaikkunat:
            g.box(0.,-.02,.1+h+.02,m+.03,.05,.04,'Rappaus valkoinen')
    f.face([(-.5*w,-.5*l,top),(.5*w,-.5*l,top),(.5*w,.5*l,top),(-.5*w,.5*l,top)],'Huopa harmaa')
    for s in (-1,1):                            # the inner faces of the parapet
        f.box(s*(.5*w-.045),0.,top+.075,.06,l-.17,.15,vari)
        f.box(0.,s*(.5*l-.045),top+.075,w-.03,.06,.15,vari)
    x, d = rng.choice((-.24,.24))*w, .2*l
    f.box(x,d,top+.25,.9,.7,.5,vari)
    f.box(x,d,top+.52,1.,.8,.05,'Pelti harmaa')
    for i in range(3):
        f.box(x+.9*(1 if x < 0 else -1)+.16*i,d+.1,top+.14,.1,.1,.28,'Teräs')
    f.box(-.6*x,.28*l,top+.12,.5,.34,.2,'Teräs')
    if terassi == 'paneelit':                   # solar panels in rows, tilted south
        for i in range(2):
            for j in range(4):
                g = f.child(-.4*x+(j-1.5)*.13*w,-.1*l-.27*l*i,top+.03)
                g.face([(-.055*w,-.26,.03),(.055*w,-.26,.03),(.055*w,.2,.24),(-.055*w,.2,.24)],'Aurinkopaneeli')
                g.face([(-.055*w,.2,.24),(.055*w,.2,.24),(.055*w,.2,.0),(-.055*w,.2,.0)][::-1],'Teräs')
    elif terassi == 'viher':                    # a planted roof with a path and two small trees
        taso(f,-.4*x,-.2*l,top+.02,.6*w,.46*l,'Nurmi')
        taso(f,-.4*x,-.2*l,top+.03,.6*w,.4,'Kiveys vaalea')
        for i in range(4):
            pensas(f.child(-.4*x+(i-1.5)*.15*w,-.4*l+(i%2)*.06*l,top+.03),.4,.3,.26,rng,'Lehmus %d'%rng.choice((2,3)))
        for i in (-1,1):
            penkki(f.child(-.4*x+i*.16*w,-.13*l,top+.03),)
    elif terassi:
        taso(f,-.4*x,-.22*l,top+.025,.56*w,.4*l,'Puu')
        for i in range(2):
            poyta(f.child(-.4*x+(i-.5)*.26*w,-.24*l,top+.03),rng,rng.choice(('Purje','Oranssi','Punamulta')) if i else None)
        for i in range(3):
            f.box(-.4*x+(i-1)*.17*w,-.42*l,top+.09,.5,.17,.16,'Puu harmaa')
            pensas(f.child(-.4*x+(i-1)*.17*w,-.42*l,top+.14),.46,.16,.18,rng,'Lehmus %d'%rng.choice((2,3)))
        ihminen(f.child(-.4*x,-.12*l,top+.03),rng)
    return top


def jugendtalo(f, w, l, n, vari, pelti, rng, *, h=.54, torni=(-1,-1), liike=()):
    """A stone house of about 1905: bays on the fronts, a round corner turret, a steep metal roof."""
    top = talo(f,w,l,n,vari,pelti,rng,muoto='auma',lauta=False,h=h,r=.3*l,ovet=(),savut=2,erkkerit=2,liike=liike)-.3*l
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        if not seen or k in ():
            continue
        x = .16*m if k%2 else -.1*m
        g.box(x,-.12,.14+h+.5*(n-1.5)*h,.86,.26,(n-1.5)*h,vari)
        for j in range(1,n-1):
            for o in (-.2,.2):
                ikkuna(g.child(0.,-.25,0.),x+o,.14+(j+.62)*h,.22,.34,rng)
        g.face([(x-.47,-.3,.14+(n-.5)*h),(x+.47,-.3,.14+(n-.5)*h),(x+.36,0.,.14+(n-.5)*h+.22),(x-.36,0.,.14+(n-.5)*h+.22)],pelti)
    x, d = torni[0]*(.5*w-.12), torni[1]*(.5*l-.12)
    sorvi(f,[(.14,.42),(top+.34,.42)],vari,12,x,d)
    for j in range(1,n+1):
        for i in range(12):
            g = f.child(x,d,0.,30.*i+15.)
            if nakyy(g,(0.,-1.,0.)) and (i%2 or j == n):
                ikkuna(g,0.,.14+(j+.58 if j < n else j+.4)*h,.15,.32,rng,d=-.408,risti=False)
    sorvi(f,[(top+.3,.47),(top+.38,.47)],'Rappaus valkoinen',12,x,d)
    sorvi(f,[(top+.38,.5),(top+.62,.36),(top+.8,.3),(top+1.35,.02)],'Pelti vihreä',12,x,d)
    f.tube((x,d,top+1.3),(x,d,top+1.62),.012,'Kulta',n=4)
    return top


def pilaririvi(g, x, z0, z1, n, takt, mat='Rappaus valkoinen'):
    """Engaged pilasters below an entablature and a pediment."""
    w = (n-1)*takt+.36
    g.box(x,-.1,.5*(z0+z1),w,.18,z1-z0,'Rappaus kerma' if mat != 'Rappaus kerma' else 'Rappaus valkoinen')
    for i in range(n):
        o = x+(i-(n-1)*.5)*takt
        g.box(o,-.22,.5*(z0+z1),.13,.08,z1-z0,mat)
        g.box(o,-.22,z1-.03,.19,.12,.06,mat)
        g.box(o,-.22,z0+.03,.18,.12,.06,mat)
    g.box(x,-.17,z1+.06,w+.12,.3,.14,mat)
    a, b, c = .5*w+.1, z1+.13, .19*w
    g.prism([(x-a,b),(x+a,b),(x,b+c)],-.34,.36,mat)
    g.face([(x-a+.16,-.35,b+.03),(x+a-.16,-.35,b+.03),(x,-.35,b+c-.08)],'Rappaus kerma')
    return w, b+c


def akatemia(f, w, l, n, vari, pelti, rng, *, h=.66, pilarit=6, takt=.56):
    """A neoclassical academy building: hipped roof, pediment over engaged columns on both long fronts."""
    top = talo(f,w,l,n,vari,pelti,rng,muoto='auma',lauta=False,h=h,r=.27*l,takt=.62,ovet=(),savut=2)-.27*l
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        if k%2 or not seen:
            continue
        z0 = .14+(h if n > 2 else .06)
        leveys, huippu = pilaririvi(g,0.,z0,top-.1,pilarit,takt)
        if n > 2:                               # a rusticated basement with an arcade
            g.box(0.,-.12,.14+.5*h,leveys+.1,.24,h,'Rappaus valkoinen')
        for j in range(n):
            for i in range(pilarit-1):
                x = (i-(pilarit-2)*.5)*takt
                e = -.24 if n > 2 and j == 0 else -.19
                if j == 0 and i == (pilarit-1)//2:
                    pinta(g,x,e-.012,.14+.3,.34,.56,'Valkoinen')
                    pinta(g,x,e-.024,.14+.28,.26,.5,'Tammi')
                else:
                    ikkuna(g,x,.14+(j+.56)*h,.24,.4,rng,d=e)
        g.box(0.,-.42,.06,leveys+.2,.44,.16,'Graniitti')
        g.box(0.,-.6,.02,leveys+.4,.3,.1,'Graniitti')
        r = .27*l                               # the roof of the pediment runs back into the hip
        for s in (-1,1):
            g.face([(s*(.5*leveys+.14),-.38,top+.02),(s*(.5*leveys+.14),.52*l,top+.02),(0.,.52*l,huippu+.03),(0.,-.38,huippu+.03)][::s],pelti)
    return top


def sibeliusmuseo(f, rng):
    """Concrete of 1968: a glazed box under six shallow concrete umbrellas on slim columns."""
    w, l = 3.3, 5.6
    f.box(0.,0.,.05,w+.5,l+.5,.3,'Betoni')
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        g.face([(-.5*m,0.,.2),(.5*m,0.,.2),(.5*m,0.,1.),(-.5*m,0.,1.)],'Betoni')
        if seen:
            n = round(m/.42)
            for i in range(n):
                pinta(g,(i-(n-1)*.5)*m/n,-.014,.62,m/n-.07,.56,'Ikkuna %d'%rng.choice((0,1,2,3,3,4)))
            g.box(0.,-.02,.27,m+.04,.06,.16,'Betoni vaalea')
    taso(f,0.,0.,1.,w,l,'Huopa')
    for i in range(2):
        for j in range(3):
            x, d = (i-.5)*(w+.5)*.5, (j-1)*(l+.5)/3.
            a, b = .25*(w+.5)-.05, (l+.5)/6.-.05
            f.tube((x,d,.9),(x,d,1.1),.12,'Betoni vaalea',n=8)
            low = [(x+p*.3,d+q*.3,1.06) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
            up = [(x+p*a,d+q*b,1.3) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for e in range(4):
                g = (e+1)%4
                f.face([low[e],low[g],up[g],up[e]],'Betoni')
                f.face([up[e],up[g],(*up[g][:2],1.42),(*up[e][:2],1.42)],'Betoni')
                f.face([(*up[e][:2],1.42),(*up[g][:2],1.42),(x+(up[g][0]-x)*.9,d+(up[g][1]-d)*.9,1.42),(x+(up[e][0]-x)*.9,d+(up[e][1]-d)*.9,1.42)],'Betoni')
                f.face([(x+(up[e][0]-x)*.9,d+(up[e][1]-d)*.9,1.42),(x+(up[g][0]-x)*.9,d+(up[g][1]-d)*.9,1.42),(x,d,1.3)],'Huopa harmaa')


# --- The quarter in the foreground ---------------------------------------------------------------

def vasen_ranta(rng):
    """Piispankatu with its wooden and plastered houses, their yards, and the promenade by the river."""
    P = 'Piispankatu • talot %d'
    # s and t of the middle, turn, width, depth, storeys, walls, roof, then what sets the house apart
    talot = (
        # between Piispankatu and the river
        (2.82,-34.4,-90.,4.6,2.7,2,'Lauta keltainen','Pelti musta',dict(kuisti=0,erkkerit=1)),
        (2.82,-27.6,-90.,5.,2.7,2,'Rappaus valkoinen','Pelti punainen',dict(muoto='auma',lauta=False,erkkerit=2,savut=2)),
        (2.82,-21.6,-90.,4.2,2.6,1,'Lauta sininen','Pelti harmaa',dict(kuisti=1,erkkerit=1)),
        (2.82,-15.9,-90.,4.6,2.8,2,'Rappaus kerma','Pelti musta',dict(muoto='auma',lauta=False,savut=2)),
        (2.82,-10.3,-90.,4.2,2.6,2,'Punamulta','Pelti musta',dict(erkkerit=1)),
        (2.82,-3.2,-90.,4.2,2.7,2,'Lauta valkoinen','Pelti punainen',dict(erkkerit=1,kuisti=0)),
        (2.82,9.5,-90.,3.6,2.7,2,'Rappaus roosa','Pelti musta',dict(muoto='auma',lauta=False)),
        # the other side of the street, with the fronts of the corner houses towards the cross streets
        (-2.8,-32.8,90.,4.4,2.7,2,'Punamulta','Pelti musta',dict(erkkerit=1)),
        (-2.8,-27.2,90.,5.,2.8,2,'Lauta kerma','Pelti punainen',dict(erkkerit=1)),
        (-2.8,-21.4,90.,4.4,2.7,1,'Lauta vihreä','Pelti musta',dict(kuisti=0,erkkerit=1)),
        (-2.8,-16.,90.,4.8,2.8,2,'Rappaus keltainen','Pelti harmaa',dict(muoto='auma',lauta=False,erkkerit=2)),
        (-2.85,-10.4,90.,5.,2.9,3,'Rappaus valkoinen','Pelti punainen',dict(muoto='auma',lauta=False,liike=(0,1),h=.53)),
        (-3.55,-4.15,0.,4.4,2.7,2,'Rappaus kerma','Pelti punainen',dict(muoto='auma',lauta=False,liike=(0,1),erkkerit=2)),
        (-2.75,.8,90.,4.2,2.6,2,'Lauta roosa','Pelti musta',dict(kuisti=0,erkkerit=1)),
        (-2.75,5.5,90.,4.2,2.7,1,'Lauta sininen','Pelti harmaa',dict(erkkerit=1)),
        (-2.8,9.7,90.,3.7,2.7,2,'Rappaus valkoinen','Pelti vihreä',dict(muoto='auma',lauta=False,savut=2)),
        (-3.55,15.,0.,4.4,2.7,2,'Lauta keltainen','Pelti punainen',dict(erkkerit=2,savut=2)),
        (-2.75,19.9,90.,4.2,2.6,1,'Punamulta','Pelti harmaa',dict(kuisti=0,erkkerit=1)),
        (-2.8,25.3,90.,5.,2.8,2,'Lauta kerma','Pelti musta',dict(erkkerit=2)),
        # Henrikinkatu
        (-8.6,-26.,-90.,4.6,2.6,2,'Lauta kerma','Pelti musta',dict(erkkerit=1)),
        (-8.6,-20.4,-90.,4.8,2.7,2,'Lauta sininen','Pelti punainen',dict(erkkerit=1)),
        (-8.6,-14.7,-90.,4.6,2.6,1,'Punamulta','Pelti musta',dict(kuisti=2,erkkerit=1)),
        (-8.6,-9.7,-90.,4.2,2.7,2,'Rappaus okra','Pelti ruskea',dict(muoto='auma',lauta=False)),
        (-8.15,-4.15,0.,4.,2.6,2,'Lauta vihreä','Pelti musta',dict(erkkerit=1)),
        (-8.7,1.2,-90.,4.8,2.7,2,'Rappaus keltainen','Pelti musta',dict(muoto='auma',lauta=False,savut=2)),
        (-8.65,6.2,-90.,4.2,2.6,1,'Lauta valkoinen','Pelti punainen',dict(erkkerit=1,kuisti=2)),
        (-8.65,10.2,-90.,3.,2.6,2,'Punamulta','Pelti musta',dict()),
        (-8.15,14.95,0.,4.,2.6,1,'Lauta roosa','Pelti harmaa',dict(kuisti=0,erkkerit=1)),
        (-8.65,20.2,-90.,4.6,2.7,2,'Rappaus kerma','Pelti vihreä',dict(muoto='auma',lauta=False,erkkerit=2)),
        (-8.65,25.7,-90.,4.2,2.7,2,'Lauta kerma','Pelti ruskea',dict(erkkerit=1)),
        (-14.4,-10.3,90.,4.4,2.7,2,'Lauta kerma','Pelti punainen',dict(erkkerit=1)),
        (-14.4,-15.9,90.,4.6,2.7,2,'Rappaus vihreä','Pelti musta',dict(muoto='auma',lauta=False)),
        (-15.1,-4.15,0.,4.5,2.7,2,'Lauta keltainen','Pelti musta',dict(erkkerit=1)),
        (-14.3,1.3,90.,4.6,2.7,2,'Rappaus valkoinen','Pelti punainen',dict(muoto='auma',lauta=False,erkkerit=2)),
        (-14.3,7.9,90.,5.4,2.8,2,'Punamulta','Pelti musta',dict(erkkerit=2,savut=2)),
        (-15.1,15.,0.,4.6,2.7,2,'Rappaus okra','Pelti punainen',dict(muoto='auma',lauta=False,erkkerit=2)),
        (-14.3,20.2,90.,4.4,2.7,2,'Lauta sininen','Pelti musta',dict(kuisti=0,erkkerit=1)),
        (-14.3,25.6,90.,4.2,2.7,1,'Lauta kerma','Pelti punainen',dict(erkkerit=1)),
        (-20.3,15.4,0.,4.4,2.7,2,'Lauta vihreä','Pelti musta',dict(erkkerit=1)),
        (-20.3,21.,-90.,4.6,2.7,2,'Lauta kerma','Pelti punainen',dict(erkkerit=1)),
        (-20.3,26.2,-90.,4.2,2.7,2,'Rappaus valkoinen','Pelti vihreä',dict(muoto='auma',lauta=False)),
        # lower wings in the yards
        (-5.3,-28.4,0.,2.3,1.9,1,'Lauta kerma','Pelti punainen',dict(ovet=())),
        (-5.3,-11.7,0.,2.2,2.,1,'Rappaus valkoinen','Pelti punainen',dict(ovet=(),lauta=False)),
        (-6.1,.1,0.,2.3,1.8,1,'Rappaus keltainen','Pelti musta',dict(ovet=(),lauta=False)),
        (-5.3,24.2,0.,2.3,1.9,1,'Lauta kerma','Pelti musta',dict(ovet=())),
    )
    for i,(s,t,turn,w,l,n,vari,pelti,muut) in enumerate(talot):
        talo(paikka(P%(i%4),s,t,0.,turn),w,l,n,vari,pelti,rng,**muut)
    sibeliusmuseo(paikka('Sibeliusmuseo',2.86,3.4),rng)
    akatemia(paikka('Åbo Akademi',2.86,20.9,0.,-90.),9.4,3.,2,'Rappaus keltainen','Pelti musta',rng)
    # yards: sheds, fences, fruit trees and birches
    for s,t,turn,vari in ((-5.6,-24.6,0.,'Punamulta'),(-5.7,-13.1,0.,'Punamulta'),(-5.7,5.6,0.,'Lauta harmaa'),(-5.7,18.6,0.,'Punamulta'),(-17.3,5.,0.,'Punamulta'),(-17.3,18.8,0.,'Lauta harmaa')):
        g = paikka('Pihavajat',s,t,0.,turn)
        g.box(0.,0.,.32,1.3,.9,.7,vari)
        pinta(g,-.2,-.462,.28,.44,.5,'Puu')
        katto(g,1.54,1.16,.66,.34,'Huopa','harja',0)
    for a,b in ((-24.9,-24.),(-13.2,-12.2),(-.6,.1),(5.6,5.1),(13.7,13.7),(18.4,18.4),(23.4,23.4)):
        aita('Pihojen aidat',[ruutu(-7.1,a),ruutu(-4.3,b)])
    for a,b in ((-31.2,-31.2),(-24.6,-24.6),(-18.9,-18.9),(-12.9,-12.9),(7.2,7.2),(14.5,14.5)):
        aita('Pihojen aidat',[ruutu(1.35,a),ruutu(4.3,b)])
    puut = [(-5.6,-29.4,'o'),(-5.9,-22.,'k'),(-5.4,-18.3,'o'),(-6.2,-16.,'o'),(-5.5,-10.4,'v'),(-6.1,-8.5,'o'),(-5.6,-3.4,'o'),(-5.8,-.9,'k'),(-5.4,2.4,'o'),(-6.2,3.6,'o'),(-5.6,8.,'v'),(-5.9,10.6,'o'),(-5.5,15.2,'o'),(-6.1,16.6,'k'),
            (-5.6,21.,'o'),(-5.9,24.8,'v'),(-5.6,27.2,'o'),(-17.,-4.,'o'),(-17.6,-1.4,'v'),(-16.9,1.8,'o'),(-17.6,7.6,'k'),(-16.9,10.,'o'),(-17.2,15.4,'o'),(-17.6,16.9,'o'),(-17.,21.2,'v'),(-17.6,23.8,'o'),(-17.,26.6,'o'),
            (3.,-31.,'o'),(2.5,-18.7,'o'),(3.2,-12.9,'k'),(2.,7.3,'o'),(3.7,14.7,'o'),(1.9,15.1,'o')]
    for s,t,laji in puut:
        g = paikka('Pihapuut • rungot',s+rng.uniform(-.2,.2),t+rng.uniform(-.2,.2))
        if laji == 'o':
            omenapuu(g,rng.uniform(1.15,1.45),rng)
        elif laji == 'k':
            koivu(g,rng.uniform(2.5,3.),rng)
        else:
            puu(g,rng.uniform(2.3,2.7),1.02,rng,12,'Vaahtera','Crown clusters • Vaahterat')
    for s,t,w,l in ((-5.,-27.2,.9,.5),(-6.4,-19.8,.5,1.),(-4.8,-14.8,.5,.9),(-6.6,.8,.5,1.1),(-4.8,9.6,.6,.9),(-6.5,22.6,.5,1.1),(-16.4,3.4,.6,1.),(-16.3,20.,.5,.9),(4.55,-29.8,.24,1.6),(4.55,.0,.24,1.6),(4.6,16.4,.24,1.6),(4.6,25.2,.24,1.6)):
        kukkia(paikka('Kukkapenkit',s,t),w,l,rng)
    for s,t,l in ((-7.,-28.4,1.7),(-7.,-6.2+1.4,1.4),(-7.,12.,1.3),(4.4,-24.6,1.1),(4.4,-18.6,1.),(4.4,-7.7,.9)):
        pensas(paikka('Crown clusters • Pensaat',s,t,0.,90.),l,.32,.4,rng,'Lehmus %d'%rng.choice((2,3)))


def kadun_elama(rng):
    """Lamps, limes, benches, cars, bicycles and people of the left bank."""
    for i in range(20):
        d = -64.+5.*i
        if d < 9.4:
            lehmus('Rannan lehmukset',vas(d)-2.02,d+rng.uniform(-.3,.3),rng.uniform(2.05,2.4),rng.uniform(.78,.9),rng)
    for i in range(9):
        d = -57.6+7.24*i
        lyhtypylvas(ranta('Rannan lyhdyt',vas,-.55,d),1.15,17.)
        penkki(ranta('Rannan penkit',vas,-1.42,d+1.9,.05,90.))
    for t,s,w in ((-31.,1.05,17.),(-24.6,-1.05,17.),(-18.4,1.05,14.),(-12.6,-1.05,17.),(-4.,1.05,14.),(4.6,-1.05,17.),(10.6,1.05,14.),(14.4,-1.05,0.),(16.6,-1.05,17.),(20.6,1.05,15.),(27.4,-1.05,17.)):
        lyhtypylvas(paikka('Piispankatu • lyhdyt',s,t,.05),1.1,w)
    for t,w in ((-26.4,15.),(-20.,15.),(-14.2,14.),(-9.,15.),(-2.2,14.),(3.6,15.),(10.,14.),(16.8,15.),(24.6,15.)):
        lyhtypylvas(paikka('Piispankatu • lyhdyt',-10.45,t,.05),1.1,w)
    f = 'Piispankatu • autot'
    for t,side,l,van in ((-29.6,1,1.05,False),(-19.8,-1,1.,False),(-15.4,1,1.02,False),(-13.,1,1.2,True),(-2.2,-1,1.02,False),(3.4,1,1.,False),(9.6,-1,1.05,False),(17.6,-1,1.,False),(24.4,-1,1.02,False)):
        auto(paikka(f,.52*side,t,.03,90. if side > 0 else -90.),l,rng.choice(lakat),van)
    for t,side in ((-23.,1),(-11.2,-1),(1.2,1),(8.,1),(17.,-1),(22.4,1)):
        auto(paikka(f,-11.5+.5*side,t,.03,90. if side > 0 else -90.),1.02,rng.choice(lakat))
    for s,k,turn in ((-15.,1,0.),(-6.4,2,180.),(-19.4,0,0.),(1.8,0,180.),(-13.,0,180.)):
        a, b = poikki[k]
        auto(paikka(f,s,.5*(a+b)-.36*(1 if turn == 0. else -1),.03,turn),1.05,rng.choice(lakat),s == -13.)
    for i in range(7):                          # parked along the lane by the river
        d = -58.+rng.uniform(-.2,.2)+(1.35*i if i < 3 else 22.+1.35*(i-3))
        auto(ranta(f,vas,-3.12,d,.05,90.),1.,rng.choice(lakat))
    for d,turn in ((-46.,90.),(-29.,-90.),(-20.4,90.),(-9.6,-90.),(3.8,90.)):
        pyora(ranta('Pyörät',vas,-1.1,d,.05,turn+rng.uniform(-6.,6.)),rng)
    for t,turn in ((-26.4,90.),(-8.6,-90.),(6.6,90.),(19.6,-90.)):
        pyora(paikka('Pyörät',.2,t,.03,turn),rng)
    for i in range(8):
        pyora(paikka('Pyörät',4.75,17.6+.3*i,.02,rng.uniform(-8.,8.)),rng,False)
    spots = []
    for _ in range(40):                         # the promenade
        d = rng.uniform(-60.,9.)
        spots.append((vas(d)+rng.uniform(-1.5,-.5),d,rng.choice((1,1,2,2,3))))
    for _ in range(30):                         # the pavements
        spots.append((*ruutu(rng.choice((-1.05,1.05,-10.5)),rng.uniform(-32.,28.)),rng.choice((1,1,2))))
    for s,t,n in ((-5.2,-28.,2),(-6.4,-12.,2),(-5.,.4,3),(-5.2,17.,2),(-16.6,9.,2),(5.4,20.8,3),(5.6,22.6,2),(5.4,19.,1),(4.9,3.2,2),(.2,29.1,3),(-3.,29.2,2),(3.,29.,2)):
        spots.append((*ruutu(s,t),n))
    vaki('Vasen ranta • väki',spots,rng)
    for s,t in ((-1.04,-24.),(-1.04,-18.7),(1.04,-24.6),(1.04,-13.1),(-1.04,-7.9),(1.04,-6.4+.6),(-1.04,3.1),(1.04,7.3),(-1.04,12.6-1.2),(1.04,14.6),(-1.04,17.4),(-1.04,22.4),(-10.5,-17.4),(-10.5,-2.),(-10.5,8.2),(-10.5,17.6),(-12.5,4.4),(-12.5,17.8)):
        puu(paikka('Katupuut • rungot',s,t,.05),rng.uniform(1.2,1.45),.44,rng,6,sävy=3.4)
    for i,(s,t) in enumerate(((-1.75,-5.1-.62),(-2.7,-5.72),(-3.7,-5.74),(-4.7,-5.72),(-1.05,-12.2),(-1.05,-11.1),(-1.05,-10.))):  # the café on the corner
        poyta(paikka('Kahvilan pöydät',s,t,.05),rng,('Purje','Punamulta','Purje')[i%3],.8)


def oikea_ranta(rng):
    """Läntinen Rantakatu: limes, traffic and tall houses that look across the river."""
    def tontti(d, w, l, o=4.72):
        return ranta('Läntinen Rantakatu',oik,o+.5*l,d,0.,-90.)
    kerrostalo(tontti(-58.2,7.,4.4),7.,4.4,4,'Rappaus kerma',rng,parvekkeet=(0,),terassi='viher')
    jugendtalo(tontti(-50.4,6.8,4.4),6.8,4.4,4,'Rappaus valkoinen','Pelti punainen',rng,torni=(1,-1))
    kerrostalo(tontti(-43.8,4.6,4.4),4.6,4.4,5,'Rappaus harmaa',rng,nauhaikkunat=True,parvekkeet=(0,),terassi='paneelit')
    talo(tontti(-35.8,5.8,4.4),5.8,4.4,4,'Rappaus okra','Pelti vihreä',rng,muoto='auma',lauta=False,h=.54,r=1.2,ovet=(0,),savut=2,erkkerit=2)
    kerrostalo(tontti(-29.,6.4,4.4),6.4,4.4,4,'Rappaus valkoinen',rng,parvekkeet=(0,),liike=(0,))
    jugendtalo(tontti(-21.8,6.2,4.6),6.2,4.6,4,'Rappaus roosa','Pelti musta',rng,torni=(-1,-1),liike=(0,))
    kerrostalo(tontti(-12.,6.2,4.6),6.2,4.6,5,'Rappaus kerma',rng,nauhaikkunat=True,parvekkeet=(0,),liike=(0,),terassi='paneelit')
    talo(tontti(-5.4,5.6,4.6),5.6,4.6,4,'Rappaus valkoinen','Pelti punainen',rng,muoto='auma',lauta=False,h=.54,r=1.25,savut=2,erkkerit=2)
    kerrostalo(tontti(.6,5.2,4.6),5.2,4.6,4,'Rappaus harmaa',rng,parvekkeet=(0,),terassi='viher')
    jugendtalo(tontti(6.8,6.,4.6),6.,4.6,4,'Rappaus keltainen','Pelti vihreä',rng,torni=(-1,-1),liike=(0,3))
    for d,w,n,vari in ((-24.,6.4,4,'Rappaus kerma'),(-12.4,6.2,5,'Rappaus valkoinen'),(-5.2,6.2,4,'Rappaus okra'),(1.8,6.,5,'Rappaus kerma'),(7.4,4.4,4,'Rappaus valkoinen')):
        kerrostalo(ranta('Läntinen Rantakatu • takarivi',oik,13.2,d,0.,-90.),w,4.6,n,vari,rng,terassi=d > -20.)
    for i in range(15):                         # the courtyards behind the houses, which only the last tab shows
        d = -75.+3.3*i
        o = 11.1+(i%2)*1.5
        lehmus('Takapihojen lehmukset',oik(d)+o,d,rng.uniform(2.1,2.6),rng.uniform(.95,1.15),rng,10)
        if i%3 == 1:
            auto(ranta('Läntinen Rantakatu • autot',oik,9.75,d+1.2,0.,90.),1.,rng.choice(lakat))
    for i in range(20):
        d = -62.4+5.*i
        if d > 9.4:
            break
        lehmus('Rannan lehmukset',oik(d)+1.72,d,rng.uniform(2.05,2.4),rng.uniform(.78,.9),rng)
        taso(ranta('Rannan penkit',oik,1.72,d,.045),0.,0.,0.,.5,.5,'Multa')
    for i in range(9):
        d = -60.2+7.24*i
        lyhtypylvas(ranta('Rannan lyhdyt',oik,.62,d+3.,.03),1.15,16. if i%2 == 0 else 0.)
        lyhtypylvas(ranta('Rannan lyhdyt',oik,4.3,d+1.2,.04),1.35,17. if i%2 else 0.)
        penkki(ranta('Rannan penkit',oik,1.45,d+1.8,.03,-90.))
    for d,side,l,kind in ((-57.,1,1.05,''),(-51.,-1,1.05,''),(-47.6,1,1.2,'paku'),(-41.,-1,1.05,''),(-35.,1,2.7,'bussi'),(-30.,-1,1.05,''),(-24.4,1,1.02,''),(-20.4,-1,1.2,'paku'),(-14.,1,1.05,''),(-11.6,1,1.05,''),(-6.,-1,2.7,'bussi'),(.4,1,1.02,''),(4.2,-1,1.05,'')):
        g = ranta('Läntinen Rantakatu • autot',oik,3.07+.47*side,d,.02,90. if side > 0 else -90.)
        if kind == 'bussi':
            bussi(g,l)
        else:
            auto(g,l,rng.choice(lakat),kind == 'paku')
    for d,turn in ((-44.,90.),(-16.,-90.),(-2.6,90.)):
        pyora(ranta('Pyörät',oik,1.8,d,.03,turn),rng)
    spots = []
    for _ in range(26):
        d = rng.uniform(-58.,9.)
        spots.append((oik(d)+rng.choice((rng.uniform(.5,1.),rng.uniform(1.5,1.95),4.35)),d,rng.choice((1,1,2,2,3))))
    vaki('Oikea ranta • väki',spots,rng)
    siniristi(ranta('Liput',oik,.7,-31.4,.03),2.1,.72)


for paper,base,light,gain in (
        ('Helmi','fbf3dc','ffdaa2',1.55),('Jää','c1e9ed','75ddef',1.21),
        ('Sini','658bc2','467be9',.84),('Rusko','f2a154','ff7124',1.34)):
    surface('Lyhty • '+paper,base,.63)
    hehku('Lyhty • '+paper,light,gain,(.28,.034,.22,.92,1.))


def valopolku():
    """An imaginary summer Path of Light. Folded swans float on the Aura."""
    for x,d,yaw,k in ((7.34,-6.67,-145.,1.16),(7.81,-1.22,-139.,.59),
                      (7.68,-8.86,-154.,.62)):
        f = Frame('Valopolku • joutsenet',x,d,vesi(d)+.064*k,yaw)
        def pt(x,y,z):
            return x*k,y*k,z*k
        # A floating dark base, below the lit folds.
        f.lump(*pt(-.03,0,-.056),.53*k,.259*k,.092*k,'Laivasto',n=10)
        for s in (-1,1):
            bow,keel,tail = pt(.42,0,.08),pt(-.09,0,-.022),pt(-.81,0,.354)
            root,tip = pt(.019,.29*s,.22),pt(-.62,.47*s,.814)
            aft = pt(-.406,s*.228,.147)
            crease = pt(-.115,s*.184,.426)
            breast = pt(.33,s*.095,.31)
            for tri,m in [((keel,bow,root),'Jää'),((aft,keel,root),'Helmi'),
                          ((tail,aft,root),'Jää'),((tip,tail,root),'Sini'),
                          ((crease,tip,root),'Helmi'),((root,bow,breast),'Helmi'),
                          ((root,breast,crease),'Jää'),((breast,bow,pt(.42,0,.359)),'Jää')]:
                f.face(tri[::s],'Lyhty • '+m)
        neck = ((.313,.166,.148),(.278,.454,.096),(.17,.757,.073),
                (.211,.958,.071),(.363,1.046,.086),(.499,1.01,.071))
        for (u,w,r),(a,b,q) in zip(neck,neck[1:]):
            f.tube(pt(u,0,w),pt(a,0,b),k*r,'Lyhty • Helmi',k*q,5)
            f.lump(*pt(a,0,b),k*q,k*q,k*q,'Lyhty • Helmi',n=5,bands=2)
        f.tube(pt(.498,0,1.026),pt(.651,0,.924),.057*k,'Lyhty • Rusko',.009*k,5)
        for s in (-1,1):
            f.lump(*pt(.436,.069*s,1.044),.02*k,.012*k,.019*k,'Musta',n=5,bands=2)
        lamp('Valopolku • heijastus',xyz(x,d-.183*k,vesi(d)+.301*k),
             4.1*k*k,.21*k,'8bdbff')


def rantaveneet(rng):
    """Small boats and jetties upstream of the bridge."""
    f = 'Rantaveneet'
    for reuna,s,d,l in ((vas,1,-52.,2.4),(vas,1,-33.6,3.),(vas,1,-13.4,2.6),(oik,-1,-44.8,2.8),(oik,-1,-23.4,3.),(oik,-1,.8,2.4)):
        g = ranta('Laiturit',reuna,.42*s,d)
        z = vesi(d)+.17
        g.box(0.,0.,z,.7,l,.07,'Puu')
        for i in range(round(l/.16)):
            g.box(0.,-.5*l+.08+.16*i,z+.04,.7,.016,.008,'Puu harmaa')
        for i in range(3):
            g.tube((.3*s,(i-1)*.45*l,z-.7),(.3*s,(i-1)*.45*l,z+.26),.035,'Puu harmaa',n=6)
    for reuna,s,d,laji,l in ((vas,1,-55.6,'s',1.1),(vas,1,-49.4,'m',1.6),(vas,1,-46.8,'s',1.),(vas,1,-31.2,'m',1.7),(vas,1,-28.8,'s',1.1),(vas,1,-36.6,'s',1.),(vas,1,-11.2,'m',1.7),(vas,1,-15.8,'s',1.1),(vas,1,-17.6,'s',1.),(vas,1,3.4,'m',1.8),
                             (oik,-1,-47.6,'m',1.8),(oik,-1,-41.8,'s',1.1),(oik,-1,-26.4,'s',1.1),(oik,-1,-20.6,'m',1.8),(oik,-1,-18.,'s',1.),(oik,-1,-8.,'m',2.),(oik,-1,2.8,'s',1.1)):
        g = ranta(f,reuna,(1.05 if abs(d+52.) < 1.5 else .52)*s,d)
        g = Frame(f,*paikallinen(g.origin)[:2],vesi(d)+.01,90.+suunta(reuna,d)+rng.choice((0.,180.))+rng.uniform(-3.,3.))
        if laji == 's':
            soutuvene(g,l,rng.choice(('Lauta valkoinen','Punamulta','Lauta sininen','Lauta vihreä','Lauta keltainen')),rng)
        else:
            moottorivene(g,l,rng.choice(('Laivasto','Punainen','Sininen')))
    for i,(x,d,yaw,l,power) in enumerate(kulkijat):
        g = Frame('Veneet • matkalla',x,d,vesi(d)+.015*koko(d),yaw)
        if i == 0:
            soutuvene(g,l,'Lauta valkoinen',rng,True)
        elif i in (1,2,4):
            moottorivene(g,l,rng.choice(('Laivasto','Punainen')))
        elif i > 4:
            purjevene(g,l,rng.choice(('Laivasto','Punainen','Sininen')),1. if cos(radians(yaw)) > 0 else -1.)
    f = Frame('Joutsenet')                      # swans, the birds on the coat of arms of the full-rigger
    for x,d,yaw in ((6.4,-37.,30.),(6.9,-36.4,10.),(6.5,-35.9,50.),(9.2,-13.,200.),(8.8,-12.4,170.)):
        g = f.child(x,d,vesi(d)+.01,yaw)
        g.lump(0.,0.,.05,.15,.08,.075,'Valkoinen',n=7)
        g.tube((.1,0.,.07),(.15,0.,.2),.018,'Valkoinen',n=5)
        g.lump(.175,0.,.205,.035,.022,.022,'Valkoinen',n=5,bands=2)
        g.box(.215,0.,.2,.03,.015,.012,'Oranssi')


# --- The cathedral ---------------------------------------------------------------------------

def suippoikkuna(f, u, y, z0, z1, w, rise, lasi='Kirkkolasi', kehys='Tuomiotiili vaalea', b=.4, valit=1):
    """A pointed window in real metres, with mullions and a stepped surround."""
    f.face([(u+a,y-.12,h) for a,h in suippo(w+2*b,z0-b,z1+1.3*b,rise+b)],kehys)
    f.face([(u+a,y-.24,h) for a,h in suippo(w,z0,z1,rise)],lasi)
    for i in range(valit):
        c, g = u-w/2+(i+1)*w/(valit+1), .13
        f.face([(c-g,y-.36,z0),(c+g,y-.36,z0),(c+g,y-.36,z1-rise*.6),(c-g,y-.36,z1-rise*.6)],kehys)


def tuki(f, u, y, ulos, h, w=1.5, askelia=2):
    """A stepped buttress that stands out from a wall."""
    for i in range(askelia):
        a, b = ulos*(1-i/askelia), h*(i+1)/askelia
        f.block(u,y-a/2,b/2-.6,w-.1*i,a,b+1.2,'Tuomiotiili')
        polygon(Osa(f,u,y,0.,pi/2),[(-a-.15,b),(0.,b),(0.,b+.75*a/askelia+.7)],-w/2-.1,w+.2,'Harmaakivi')


def polku_(laji, points, w):
    """A walk through (x, d) points, laid over the slope."""
    name, mat = laji
    line = []
    for i in range(len(points)-1):
        a, b, c, e = points[max(0,i-1)], points[i], points[i+1], points[min(len(points)-1,i+2)]
        for j in range(8):
            t = j/8.
            line.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    line.append(points[-1])

    def p(i, j):
        (a,b), (c,e) = line[max(0,j-1)], line[min(len(line)-1,j+1)]
        m = hypot(c-a,e-b)
        x, d = line[j][0]+(i-1)*.5*w*(e-b)/m, line[j][1]-(i-1)*.5*w*(c-a)/m
        return xyz(x,d,maa(x,d)+.045)
    grid_mesh(name,2,len(line)-1,p,mat)


def tuomiokirkko():
    """The medieval church in real metres: u to the north, v from the choir to the tower."""
    kirkko = city_parts()
    m, bort = 44.5*KS, (-sin(AKSELI),cos(AKSELI))
    K = Osa(kirkko,KIRKKO[0]-m*bort[0],KIRKKO[1]-m*bort[1],MAKI-.02,AKSELI,KS)
    TT, TL, HK, KT, KH = 'Tuomiotiili', 'Tuomiotiili vaalea', 'Harmaakivi', 'Kuparikatto', 'Kuparihuippu'
    # The choir: five sides of an octagon under a steep roof.
    lathe(K,0,9.,[(-3,9.8),(3.4,9.8),(3.6,9.3),(25.,9.3),(25.,9.9),(25.8,9.9)],TT,8,pi/8)
    lathe(K,0,9.,[(-3,10.),(3.,10.),(3.4,9.6)],HK,8,pi/8)
    lathe(K,0,9.,[(25.6,10.3),(39.6,.3)],KT,8,pi/8)
    for j in range(-2,3):
        f = Osa(K,0,9.,0,j*pi/4)
        if f.faces():
            suippoikkuna(f,0,-9.3*cos(pi/8),6.5,22.4,3.,3.4,valit=2)
            for i in range(-3,4):
                f.block(i*1.05,-9.35*cos(pi/8),24.1,.55,.6,1.,TL)
    for j in range(-2,2):
        f = Osa(K,0,9.,0,(j+.5)*pi/4)
        if f.faces():
            tuki(f,0,-9.1,2.8,20.5,1.7,3)
    # The nave with its aisles.
    K.block(0,40.5,12.4,17.2,63.,24.8,TT)
    for s in (-1,1):
        K.block(s*8.6,40.5,24.9,.9,63.,.9,TL)
        K.face([(s*9.8,73.,25.2),(s*9.8,9.,25.2),(0,9.,39.6),(0,73.,39.6)][::s],KT)
        K.block(s*12.9,44.55,6.1,8.6,54.9,12.6,TT)      # its end stays behind the gable wall below
        K.block(s*13.,44.5,1.4,9.,55.5,3.4,HK)
        K.face([(s*18.,72.2,12.2),(s*18.,16.6,12.2),(s*8.5,16.6,20.),(s*8.5,72.2,20.)][::s],KT)
        K.block(s*17.3,44.5,12.1,.8,55.4,.8,TL)
        e = Osa(K,0,17.)
        e.face([(s*8.6,0.,0.),(s*17.2,0.,0.),(s*17.2,0.,12.2),(s*8.6,0.,19.4)][::s],TT)
        suippoikkuna(e,s*12.9,0.,4.2,12.4,2.8,2.8)
        f = Osa(K,0,0,0,s*pi/2)
        if not f.faces():
            continue
        for i in range(7):
            v = 17.+(i+.5)*55./7
            suippoikkuna(f,s*v,-17.2,4.4,10.8,2.8,2.6)
            suippoikkuna(f,s*v,-8.6,20.9,24.1,1.7,1.3,valit=0,b=.35)
        for i in range(8):
            tuki(f,s*(17.+i*55./7),-17.2,2.2,10.4,1.6)
        for i in range(27):                       # standing seams of the main roof and the aisle
            v = 10.+i*62.4/26
            for a,b,x,y in ((9.8,0,25.2,39.6),(18.,8.6,12.2,19.9)):
                if a < 10. or v > 17.:
                    K.add([(s*a,v-.12,x),(s*a,v+.12,x),(s*a,v,x+.3),(s*b,v-.12,y),(s*b,v+.12,y),(s*b,v,y+.3)],[(0,2,5,3),(2,1,4,5)] if s > 0 else [(0,3,5,2),(2,5,4,1)],KT)
        for v in (28.,44.,60.):                   # hatches of the attic
            K.block(s*6.2,v,31.,1.6,1.5,1.7,KT)
            K.face([(s*8.6,v-1.1,31.7),(s*8.6,v,33.),(s*4.,v,33.),(s*4.,v-1.1,31.7)][::-s],KT)
            K.face([(s*8.6,v,33.),(s*8.6,v+1.1,31.7),(s*4.,v+1.1,31.7),(s*4.,v,33.)][::-s],KT)
    K.block(0,41.,39.7,.6,64.,.5,KT)
    # Sacristy, chapel and porch on the north side, each with a gable of its own.
    for v,ulos,puoli,seina,harja in ((25.,28.,5.5,9.4,17.6),(50.6,25.,4.6,9.,15.8),(65.4,24.6,3.6,7.6,13.4)):
        syvyys = ulos-16.8
        K.block(ulos-.5*syvyys,v,.5*seina-.1,syvyys,2*puoli,seina,TT)
        K.block(ulos-.5*syvyys+.1,v,1.2,syvyys+.3,2*puoli+.6,3.,HK)
        for s in (-1,1):
            K.face([(ulos+.5,v+s*(puoli+.8),seina-.4),(9.6,v+s*(puoli+.8),seina-.4),(9.6,v,harja+.2),(ulos+.5,v,harja+.2)][::s],KT)
        f = Osa(K,ulos,v,0,pi/2)
        f.face([(-puoli,-.04,seina-.2),(puoli,-.04,seina-.2),(0,-.04,harja-.2)],TT)
        for i in (-2,-1,0,1,2):                   # whitewashed niches step up the gable
            x = i*puoli*.31
            h = seina+.4+(harja-seina)*.78*(1-abs(x)/puoli)
            f.face([(x+a,-.16,b) for a,b in suippo(.18*puoli,seina+.2,max(seina+1.1,h),.7)],'Rappaus valkoinen')
        if v < 60.:
            suippoikkuna(f,0,0.,3.4,seina-1.8,.36*puoli,1.4)
            suippoikkuna(Osa(K,ulos-.5*syvyys,v),0,-puoli,3.4,7.2,1.8,1.4)
        else:                                     # the door of the porch
            f.face([(a,-.14,b) for a,b in suippo(4.4,.2,6.6,2.6)],HK)
            f.face([(a,-.24,b) for a,b in suippo(3.2,.2,5.8,2.2)],'Tammi')
    # The tower.
    q, top = Osa(K,0,80.8), 50.
    q.block(0,0,6.4,18.8,18.8,14.8,TT)
    q.block(0,0,2.,19.2,19.2,5.,HK)
    q.block(0,0,14.2,19.2,19.2,.8,HK)
    q.block(0,0,top/2,17.2,17.2,top,TT)
    for side in range(4):
        f = Osa(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        for t in (-1,1):
            f.block(t*7.6,-8.7,31.,2.2,.7,34.,TT)
        for z in (27.6,37.4,48.):
            f.block(0,-8.85,z,17.9,.8,.6,TL)
        for i in range(12):
            f.block((i-5.5)*1.3,-8.8,top-1.4,.6,.6,1.1,TL)
        for t in (-1,0,1):
            f.face([(t*4.4+a,-8.72,b) for a,b in suippo(2.,17.,25.6,1.8)],TL)
            f.face([(t*4.4+a,-8.72,b) for a,b in suippo(2.,29.4,35.8,1.8)],TL)
        for t in (-1,1):
            suippoikkuna(f,t*3.2,-8.6,38.8,46.8,2.9,2.4,'Musta',valit=1)
            for z in range(6):
                f.block(t*3.2,-8.95,39.6+z,2.7,.3,.3,'Puu harmaa')
        polygon(f,[(-2.9,top+.4),(2.9,top+.4),(2.9,top+5.2),(0,top+8.4),(-2.9,top+5.2)],-9.4,5.,KH)
        z = top+4.
        archivolt(f,0,-9.7,z,2.,2.,.4,.3,'Kulta',18,0,2*pi)
        f.face([(2.*cos(pi*i/9),-9.55,z+2.*sin(pi*i/9)) for i in range(18)],'opal')
        for a,l in ((1.9,1.5),(.4,1.1)):
            f.face([(c*cos(a)-e*sin(a),-9.65,z+c*sin(a)+e*cos(a)) for c,e in ((-.3,-.14),(l,-.1),(l,.1),(-.3,.14))],'Rauta')
    rings(q,[[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)] for z,r in ((top,9.4),(top+.7,9.4),(54.6,6.9),(58.6,5.2),(62.2,4.5))],KH)
    q.block(0,0,62.3,10.2,10.2,.5,KH)
    lathe(q,0,0,[(62.4,4.2),(69.,4.1),(69.,4.9),(69.7,4.9)],KH,8,pi/8)
    for i in range(8):
        f = Osa(q,0,0,0,i*pi/4)
        if f.faces():
            suippoikkuna(f,0,-3.86,63.4,68.2,1.7,1.4,'Musta',KT,.25,0)
    lathe(q,0,0,[(69.7,4.7),(71.6,3.4),(79.2,.35)],KH,8,pi/8)
    lathe(q,0,0,[(78.8,.4),(79.4,.95),(80.2,.95),(80.8,.35)],'Kulta',8)
    q.block(0,0,81.9,.36,.36,2.8,'Kulta')
    q.block(0,0,82.2,1.9,.36,.36,'Kulta')
    kirkko.draw('Tuomiokirkko',0,0,0)
    return K


def kirkkopuisto(K, rng):
    """The hill of the church: gravel walks, limes, a granite wall, steps, the statue of Per Brahe and the light on the walls."""
    def kehä(k, a):
        """A point on the oval of the hill, k times the size of its level top."""
        u, v = LEVEYS*k*cos(a), PITUUS*k*sin(a)
        return KIRKKO[0]+u*cos(AKSELI)-v*sin(AKSELI), KIRKKO[1]+u*sin(AKSELI)+v*cos(AKSELI)
    n = 96
    def polku(i, j):
        x, d = kehä((1.02,.9,.8)[j],2*pi*i/n)
        return xyz(x,d,maa(x,d)+.035)
    grid_mesh('Gravel',n,2,lambda i,j: polku(i,2-j),'Sora')
    # The lantern walk follows the outer edge of the old churchyard.
    walk = Frame('Valopolku • kirkkopiha')
    for i in range(43):
        if i in (7,8,39,40): continue
        x,d = kehä(1.021,3.35+i*.073)
        z = maa(x,d)
        h = .176+.073*sin(.461*i)
        walk.tube((x,d,z-.08),(x,d,z+h),.014,'Rauta',n=4)
        walk.lump(x,d,z+h,.082,.082,.097,'Lyhty • '+('Helmi','Rusko','Helmi','Jää')[i%4],n=6,bands=3)
        if i%8==4:
            lamp('Valopolku • kirkkopiha',xyz(x,d,z+.244),2.18,.188,'ffba64')
    grid_mesh('Hand-laid limestone paving',n,1,lambda i,j: (lambda x,d: xyz(x,d,maa(x,d)+.03))(*kehä((.8,.2)[1-j],2*pi*i/n)),'Kiveys vaalea')
    f, top = Frame('Kirkkopihan muuri'), Frame('Kirkkopihan muuri • kansi')
    muuri = [i for i in range(n) if not (2 <= i <= 5 or 57 <= i <= 60)]
    for i in muuri:                               # the wall around the foot of the hill
        a, b = (kehä(1.44,2*pi*(i+e)/n) for e in (0,1))
        c, e = (kehä(1.41,2*pi*(i+e)/n) for e in (0,1))
        za, zb = maa(*a), maa(*b)
        h = max(za,zb)+.2
        f.face([(*a,za-.1),(*b,zb-.1),(*b,h),(*a,h)],'Harmaakivi')
        f.face([(*e,zb-.1),(*c,za-.1),(*c,h),(*e,h)],'Harmaakivi')
        top.face([(*a,h),(*b,h),(*e,h),(*c,h)],'Graniitti')
    for a in (2*pi*4/n,2*pi*59/n):                # two flights of granite steps
        suunta_ = degrees(AKSELI+atan2(PITUUS*sin(a),LEVEYS*cos(a)))-90.
        m = .047*hypot(PITUUS*sin(a),LEVEYS*cos(a))
        for j in range(9):
            x, d = kehä(1.46-.047*j,a)
            Frame('Kirkkopihan portaat',x,d,0.,suunta_).box(0.,0.,MAKI*(j+1)/9.-.25,1.15,m+.04,.5,'Graniitti')
    polku_(('Gravel','Sora'),[(-2.6,-10.),(-3.4,-8.4),(-4.6,-7.2),(-5.5,-5.6)],.62)
    polku_(('Gravel','Sora'),[(-9.6,-10.4),(-10.2,-8.),(-10.6,-5.2),(-11.8,-2.4),(-12.4,1.4),(-11.6,5.4),(-9.4,9.8)],.7)
    polku_(('Gravel','Sora'),[(-10.4,-5.6),(-14.,-4.6),(-17.4,-5.6),(-22.,-8.)],.6)
    for x,d,turn,w in ((-1.,-7.6,16.,1.5),(-6.9,-7.6,-24.,1.3),(1.4,-6.,28.,1.3)):
        kukkia(Frame('Kirkkopuiston kukat',x,d,maa(x,d)+.04,turn),w,.42,rng)
    puut = [(1.24,1.94),(1.2,2.35),(1.26,2.75),(1.18,3.12),(1.25,3.5),(1.2,3.92),(1.24,4.3),(1.25,5.0),(1.23,5.42),(1.24,5.8),(1.25,.62),(1.22,1.0),(1.26,1.42)]
    for i,(k,a) in enumerate(puut):
        x, d = kehä(k,a)
        etu = 4.2 < a < 5.9                       # keep the ones in front of the choir low
        lehmus('Kirkkopuiston lehmukset',x,d,rng.uniform(1.75,2.) if etu else rng.uniform(2.7,3.2),rng.uniform(.8,.9) if etu else rng.uniform(1.15,1.35),rng,11 if etu else 16)
    for x,d,h in ((-12.4,-6.4,2.9),(-10.6,-7.8,2.6),(-14.6,-5.6,3.),(-12.,-2.2,2.8),(-11.2,1.4,3.1),(-10.6,5.2,3.),(-9.8,8.6,2.9),(-17.4,-4.6,2.8),(-19.2,.6,3.),(-20.4,-6.6,2.9),(-12.8,8.9,2.8),(-16.6,9.2,2.9),(-20.4,9.,3.)):
        lehmus('Brahenpuiston puut',x,d,h,.42*h,rng,14)
    g = Frame('Per Brahe',-10.5,-3.8,maa(-10.5,-3.8),20.)
    sorvi(g,[(0.,.95),(.05,.95)],'Sora',20)
    for w,z0,z1 in ((.62,0.,.12),(.46,.12,.72),(.54,.72,.8)):
        g.box(0.,0.,.5*(z0+z1)+.03,w,w,z1-z0,'Graniitti tumma')
    ihminen_pronssi(g.child(0.,0.,.83),.72)
    for a in range(4):
        kukkia(g.child(1.15*cos(a*pi/2+.78),1.15*sin(a*pi/2+.78),.02,90.*a+45.),.8,.3,rng)
    for x,d,w in ((-9.4,-5.8,16.),(-13.4,-3.4,0.),(-12.2,3.8,16.),(-18.,-7.4,16.),(3.35,-8.2,16.)):
        lyhtypylvas(Frame('Kirkkopuiston lyhdyt',x,d,maa(x,d)),1.15,w)
    for a,w in ((.35,14.),(5.35,14.),(4.7,14.),(3.5,0.),(1.2,0.)):
        x, d = kehä(1.06,a)
        lyhtypylvas(Frame('Kirkkopuiston lyhdyt',x,d,maa(x,d)),1.05,w)
    spots = [(*kehä(rng.uniform(.84,1.),a),c) for a,c in ((.2,2),(.05,3),(5.9,1),(5.6,2),(5.1,3),(4.75,2),(4.4,1),(3.9,2),(.45,2),(.7,4))]
    spots += [(-9.9,-5.2,2),(-11.3,-4.7,1),(-13.1,-1.,2),(2.2,-6.4,2),(3.2,-3.6,1),(2.9,7.6,3),(3.4,9.6,2)]
    vaki('Kirkkopuisto • väki',spots,rng)
    # Floodlights at the foot of the walls.
    for i,(u,v,w,power,a,b,c) in enumerate(((13.,-13.,3.,42.,1.,8.,15.),(38.,10.,2.,46.,14.,34.,14.),(34.,38.,5.,32.,9.,48.,16.),(31.,60.,6.,42.,6.,76.,22.),(17.,64.,27.,60.,3.,79.,50.),(-13.,56.,30.,34.,-4.,74.,46.))):
        lamp('Tuomiokirkko • valo %d'%i,xyz(*K.point(u,v,w)),power,.35,'ffcf96',xyz(*K.point(a,b,c)))


def ihminen_pronssi(g, h):
    """A cloaked figure in bronze."""
    sorvi(g,[(0.,.17*h),(.3*h,.16*h),(.62*h,.13*h),(.78*h,.15*h),(.84*h,.05*h)],'Pronssi',9)
    g.lump(0.,-.01*h,.92*h,.06*h,.065*h,.08*h,'Pronssi',n=8)
    g.lump(0.,-.01*h,.98*h,.12*h,.12*h,.022*h,'Pronssi',n=9,bands=2)
    g.tube((.13*h,0.,.74*h),(.27*h,-.12*h,.62*h),.04*h,'Pronssi',n=5)
    g.tube((-.13*h,0.,.74*h),(-.19*h,-.06*h,.5*h),.042*h,'Pronssi',n=5)


# --- Bridges -------------------------------------------------------------------------------------

def silta(name, d, leveys, kaari, *, laji='kaari', mat='Pelti vihreä', kansi='Asfaltti', valot=0, n=16, nouse=.0):
    """A bridge straight across the river. kaari is how far its deck rises, in metres near the viewer."""
    k = koko(d)
    a, b = vas(d)-.35*k, oik(d)+.35*k
    z0, m, w = town.base(d)+(.06+nouse)*k, b-a, .5*leveys*k
    f = Frame(name,.5*(a+b),d,z0)
    xs = [m*(i/n-.5) for i in range(n+1)]
    zs = [kaari*k*(1.-(2.*x/m)**2) for x in xs]
    t = .13*k
    for (x,z),(p,q) in zip(zip(xs,zs),zip(xs[1:],zs[1:])):
        f.face([(x,-w,z),(p,-w,q),(p,w,q),(x,w,z)],kansi)
        if leveys > 1.4:
            for s in (-1,1):                    # raised pavements
                e = [(x,s*w,z+.03*k),(p,s*w,q+.03*k),(p,s*(w-.3*k),q+.03*k),(x,s*(w-.3*k),z+.03*k)]
                f.face(e if s < 0 else e[::-1],'Kiveys vaalea')
        for s in (-1,1):
            e = [(x,s*w,z-t),(p,s*w,q-t),(p,s*w,q+.04*k),(x,s*w,z+.04*k)]
            f.face(e if s < 0 else e[::-1],mat)
            f.tube((x,s*w,z+.3*k),(p,s*w,q+.3*k),.014*k,mat,n=4)
            f.tube((x,s*w,z+.17*k),(p,s*w,q+.17*k),.009*k,mat,n=3)
            f.tube((x,s*w,z),(x,s*w,z+.3*k),.012*k,mat,n=4)
    if laji == 'kaari':                         # steel ribs below the deck
        for y in (-.92,-.3,.3,.92):
            for i in range(n):
                p = [(x,-.62*k+(.62*k+kaari*k-t-.02*k)*(1.-(2.*x/m)**2)) for x in (xs[i],xs[i+1])]
                e = [(*p[0],),(*p[1],)]
                f.face([(e[0][0],y*w,e[0][1]-.05*k),(e[1][0],y*w,e[1][1]-.05*k),(e[1][0],y*w,e[1][1]+.05*k),(e[0][0],y*w,e[0][1]+.05*k)],mat)
                if y < 0 and i%2:
                    f.box(xs[i],y*w,.5*(p[0][1]+zs[i]-t),.03*k,.03*k,max(.01,zs[i]-t-p[0][1]),mat)
    elif laji == 'pilarit':
        for x in (-.18*m,.18*m):
            z = kaari*k*(1.-(2.*x/m)**2)
            f.box(x,0.,.5*(z-t-.95*k),.28*k,1.8*w,.95*k+z-t,'Betoni')
    elif laji == 'yläkaari':                    # an arch above the deck with hangers
        h = .2*m
        for s in (-1,1):
            arc = [(x,s*w*.95,h*(1.-(2.*x/m)**2)+.02*k) for x in xs]
            f.line(arc,.05*k,'Valkoinen',n=5)
            for p,z in list(zip(arc,zs))[2:-2:2]:
                f.tube((p[0],p[1],z),p,.01*k,'Valkoinen',n=3)
    elif laji == 'köydet':                      # a leaning mast with stays
        x = -.3*m
        f.tube((x,0.,-.7*k),(x-.35*k,0.,1.9*k),.055*k,'Valkoinen',.03*k,n=6)
        for q in (-.12,.02,.16,.3,.44):
            for s in (-1,1):
                f.tube((q*m,s*w,kaari*k*(1.-4*q*q)),(x-.33*k,0.,1.8*k),.008*k,'Teräs',n=3)
    for s in (-1,1):
        f.box(s*(.5*m-.1*k),0.,-.45*k,.5*k,2.*w+.3*k,1.02*k,'Graniitti')
        for y in (-1,1):
            f.box(s*(.5*m-.02*k),y*w,.18*k,.2*k,.2*k,.46*k,'Graniitti')
    for i in range(valot):
        x = m*((i+.5)/valot-.5)
        for s in (-1,1):
            lyhtypylvas(f.child(x,s*w,kaari*k*(1.-(2.*x/m)**2)),1.05*k,(11.*k*k if (i+(s > 0))%2 == 0 else 0.),1)
    return f, xs, zs


def sillat(rng):
    """Tuomiokirkkosilta in front, then the library bridge, Aurasilta, the theatre bridge and Myllysilta."""
    f, xs, zs = silta('Tuomiokirkkosilta',11.5,2.2,.2,valot=2)
    for x,s,l in ((-1.4,-1,1.05),(1.2,1,1.05)):
        z = .2*(1.-(2.*x/(oik(11.5)-vas(11.5)+.7))**2)
        auto(f.child(x,.42*s,z+.01,0. if s < 0 else 180.),l,rng.choice(lakat))
    for x,s,n in ((-.4,-1,2),(.6,-1,1),(2.,1,2),(-2.,1,1),(1.9,-1,2)):
        for i in range(n):
            ihminen(f.child(x+.2*i,.94*s,.2*(1.-(2.*x/5.4)**2)+.03,rng.uniform(0.,360.)),rng)
    for x,s,l,kind in ((-19.6,-1,1.05,''),(-16.8,1,2.7,'bussi'),(-12.4,-1,1.05,''),(-9.2,1,1.05,''),(4.2,-1,1.05,''),(13.2,1,1.05,''),(15.6,-1,2.7,'bussi'),(18.6,1,1.05,''),(20.4,-1,1.05,'')):
        g = Frame('Uudenmaankatu • autot',x,11.55+.5*s,maa(x,11.55+.5*s)+.05,0. if s < 0 else 180.)
        if kind:
            bussi(g,l)
        else:
            auto(g,l,rng.choice(lakat))
    silta('Kirjastosilta',31.6,.95,.34,laji='köydet',mat='Teräs',kansi='Puu',valot=2)
    f, xs, zs = silta('Aurasilta',45.,2.4,.16,laji='pilarit',mat='Betoni vaalea',valot=2)
    k = koko(45.)
    for x,s,l,kind in ((-1.2,-1,1.05,''),(.6,1,2.6,'bussi'),(1.5,-1,1.05,'')):
        g = f.child(x,.45*s*k,.12*k,0. if s < 0 else 180.)
        if kind:
            bussi(g,l*k)
        else:
            auto(g,l*k,rng.choice(lakat))
    silta('Myllysilta',55.8,2.1,.14,laji='pilarit',mat='Betoni vaalea',valot=1)


# --- The old town behind the church ----------------------------------------------------------------

def vanhakaupunki(rng):
    """Akatemiatalo beside the church, the houses of Vanha Suurtori between the tower and the river."""
    x, d = -15.6, 3.2
    akatemia(Frame('Akatemiatalo',x,d,maa(x,d),57.),7.8,3.3,3,'Rappaus kerma','Pelti musta',rng,h=.6,pilarit=6,takt=.6)
    for x,d,turn,w,l,n,vari,pelti in ((-20.9,-3.2,57.,4.6,2.8,2,'Rappaus valkoinen','Pelti punainen'),(-21.4,5.2,57.,5.,2.9,3,'Rappaus okra','Pelti vihreä')):
        talo(Frame('Akatemiatalo • naapurit',x,d,maa(x,d),turn),w,l,n,vari,pelti,rng,muoto='auma',lauta=False,erkkerit=2,savut=2)
    k = koko(20.)
    poikkikatu('Hand-laid limestone paving',-.6,lambda d: vas(d)-1.9*koko(d),14.2,25.4,.03,'Nupukivi',12)
    talo(Frame('Brinkkala',2.35,27.6,maa(2.35,27.6),-6.),4.6,2.7,3,'Rappaus keltainen','Pelti musta',rng,muoto='auma',lauta=False,h=.48,ovet=(0,),savut=2,erkkerit=2)
    talo(Frame('Vanha raatihuone',.3,20.6,maa(.3,20.6),84.),4.4,2.4,2,'Rappaus kerma','Pelti musta',rng,muoto='auma',lauta=False,h=.5,savut=2,erkkerit=1)
    f = Frame('Vanha raatihuone',.3,20.6,maa(.3,20.6)+1.95)
    sorvi(f,[(-.4,.3),(.3,.3)],'Rappaus valkoinen',8)
    sorvi(f,[(.3,.36),(.5,.22),(.95,.02)],'Pelti vihreä',8)
    for x,d,h in ((3.,15.6,2.),(3.2,18.4,1.9),(3.1,21.4,1.9),(2.,24.4,1.8)):
        lehmus('Suurtorin puut',x,d,h,.42*h,rng,9)
    for x,d,c in ((2.2,16.6,'Purje'),(2.3,17.6,'Oranssi'),(2.2,18.8,'Purje'),(2.4,20.,'Punamulta')):
        poyta(Frame('Suurtori • pöydät',x,d,maa(x,d)+.04),rng,c,.95)
    vaki('Suurtori • väki',[(2.6,16.,2),(2.8,17.2,1),(2.5,19.4,3),(2.6,22.,2),(1.9,22.8,2),(2.9,23.4,1),(1.8,25.2,2),(2.4,14.6,2)],rng,.35)
    for x,d,w in ((3.35,16.9,10.),(3.3,20.,0.),(1.5,24.8,9.)):
        lyhtypylvas(Frame('Suurtori • lyhdyt',x,d,maa(x,d)),1.05,w)
    siniristi(Frame('Liput',3.35,14.6,maa(3.35,14.6)),1.9,.62)


# --- The far town --------------------------------------------------------------------------------

def auma(b, x, y, z, w, l, r, mat):
    """A hipped roof on a w by l block in a city_parts batch."""
    a, q = .5*w, .5*l
    if w >= l:
        k = max(.03,a-.8*q)
        ridge = [(x-k,y,z+r),(x+k,y,z+r)]
        fs = [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)]
    else:
        k = max(.03,q-.8*a)
        ridge = [(x,y-k,z+r),(x,y+k,z+r)]
        fs = [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
    b.add([(x-a,y-q,z),(x+a,y-q,z),(x+a,y+q,z),(x-a,y+q,z)]+ridge,fs,mat)


def ruudut(b, x, y, w, l, zs, n, m, pw, ph, rng, mats=('cool','cool','smoke','honey')):
    """Rows of plain windows on the four walls of a block: n on the long fronts, m on the ends."""
    for k in range(4):
        span, out, c = (w,.5*l,n) if k%2 == 0 else (l,.5*w,m)
        for i in range(c):
            u = ((i+.5)/c-.5)*span
            for z in zs:
                b.face([(*bd._turned(x,y,k*pi/2,u+e*pw*.5,out+.012),z+g) for e,g in ((-1,0.),(1,0.),(1,ph),(-1,ph))],rng.choice(mats))


def siipi(b, x, y, w, l, h, r, wall, roof, zs, n, m, rng, pw=.16, ph=.26, z=0.):
    """One wing: walls, a cornice, windows and a hipped roof."""
    b.block(x,y,z+.5*h,w,l,h,wall)
    b.block(x,y,z+h,w+.1,l+.1,.07,'efe7d6')
    auma(b,x,y,z+h+.03,w+.14,l+.14,r,roof)
    ruudut(b,x,y,w,l,[z+q for q in zs],n,m,pw,ph,rng)


def tahtitorni(rng):
    """The old observatory on Vartiovuori: a neoclassical house with a round turret on its roof."""
    b = city_parts()
    siipi(b,0,0,3.4,1.5,1.15,.42,'ecd9a8','5b625f',(.16,.68),9,4,rng)
    for i in range(6):
        b.vertical((i-2.5)*.26,-.95,.08,1.08,.055,'f3ecdc',n=7)
    b.block(0,-.92,.04,1.6,.42,.1,'cfc6b6')
    b.block(0,-.9,1.13,1.62,.44,.12,'f3ecdc')
    polygon(b,[(-.84,1.19),(.84,1.19),(0,1.52)],-1.12,.6,'f3ecdc')
    lathe(b,0,0,[(1.2,.56),(2.,.56),(2.,.63),(2.08,.63)],'ecd9a8',14)
    for k in range(10):
        bd._pane(b,0,0,k*pi/5,.565,0,1.5,.14,.34,'cool',steps=2)
    lathe(b,0,0,[(2.08,.6),(2.3,.5),(2.48,.3),(2.56,.04)],'6d8a80',14)
    b.tube((0,0,2.5),(0,0,3.),.016,'iron',n=4)
    return b


def kirjasto(rng):
    """The main library: the old brick house with its sandstone trim and the pale new wing with walls of glass."""
    b = city_parts()
    b.block(1.1,0,.68,4.4,3.2,1.36,'e6dfd1')
    b.block(1.1,0,1.4,4.6,3.4,.1,'f3eee3')
    b.block(1.1,.3,1.62,3.4,2.2,.4,'dcd5c7')
    for k in range(4):
        span, out, c = (4.4,1.6,16) if k%2 == 0 else (3.2,2.2,12)
        for i in range(c):
            u = ((i+.5)/c-.5)*(span-.3)
            b.face([(*bd._turned(1.1,0,k*pi/2,u+e*.1,out+.012),z) for e,z in ((-1,.12),(1,.12),(1,1.16),(-1,1.16))],rng.choice(('cool','cool','honey','honey')))
    siipi(b,-2.6,-.2,2.3,2.,1.3,.95,'9a4c38','58655f',(.18,.74),6,5,rng,.17,.34)
    for x in (-3.3,-1.9):                       # stepped Dutch gables towards the river
        for w,z,h in ((.8,0.,1.5),(.56,1.5,1.78),(.32,1.78,2.04)):
            b.block(x,-1.2,.5*(z+h),w,.12,h-z,'9a4c38')
            b.block(x,-1.2,h+.02,w+.06,.16,.05,'e3d6bd')
    b.block(-2.6,-.2,2.2,.36,.36,.5,'e3d6bd')
    lathe(b,-2.6,-.2,[(2.42,.3),(2.66,.2),(3.1,.02)],'58786b',8)
    return b


def kakola(rng):
    """The old prison on Kakolanmäki: long granite wings around a taller middle, and the stack of its boiler house."""
    b = city_parts()
    siipi(b,0,0,2.2,1.5,2.,.5,'b8a995','5d5653',(.2,.66,1.12,1.58),6,4,rng,.13,.24)
    for s in (-1,1):
        siipi(b,s*2.7,.1,3.2,1.1,1.5,.38,'c6b8a3','6d4f45',(.2,.62,1.04),11,3,rng,.12,.22)
        siipi(b,s*4.4,-.7,1.1,2.3,1.3,.36,'b8a995','5d5653',(.2,.62),3,7,rng,.12,.22)
    b.vertical(2.6,1.2,0,3.4,.13,'8f5a48',.09,n=8)
    return b


def taidemuseo(rng):
    """The art museum on Puolalanmäki: a granite front between two towers with steep hats."""
    b = city_parts()
    siipi(b,0,0,3.4,1.7,1.3,.6,'b0a89d','6b4a40',(.2,.74),9,4,rng,.18,.32)
    for s in (-1,1):
        b.block(s*1.3,-.85,.95,.62,.62,1.9,'b8b0a5')
        bd._square(b,s*1.3,-.85,[(1.9,.74),(2.5,.3),(2.8,.02)],'6b4a40')
    b.block(0,-1.,.7,1.2,.3,1.4,'b8b0a5')
    polygon(b,[(-.66,1.4),(.66,1.4),(0,1.86)],-1.16,.5,'b8b0a5')
    bd._pane(b,0,-.98,0,.19,0,.06,.36,.66,'smoke')
    return b


def ortodoksit():
    """The Orthodox church: a round nave under a green dome, a pillared porch and low wings in yellow plaster."""
    return bd.domed(4.4,2.9,wall='ecd49a',cap='5c9a86',wings=1.5,drum=.17)


def linna(rng):
    """The castle: the high grey stone house between two square towers, and the lower bailey in front of it."""
    b = city_parts()
    kivi, vaalea, katto_ = 'b3a693', 'd9cdb9', '5f4a40'
    b.block(0,.3,1.05,3.,1.7,2.1,kivi)
    auma(b,0,.3,2.08,3.2,1.9,.85,katto_)
    ruudut(b,0,.3,3.,1.7,(.55,1.1,1.62),7,4,.12,.2,rng,('smoke','smoke','honey'))
    for s in (-1,1):
        x = s*1.95
        bd._square(b,x,.3,[(0,1.5),(2.7,1.42)],kivi)
        b.block(x,.3,2.72,1.54,1.54,.1,vaalea)
        bd._square(b,x,.3,[(2.75,1.62),(3.2,1.1),(3.72,.08)],katto_)
        ruudut(b,x,.3,1.44,1.44,(.7,1.45,2.2),2,2,.13,.22,rng,('smoke','smoke','honey'))
        b.tube((x,.3,3.6),(x,.3,4.05),.014,'iron',n=4)
    # the bailey: long whitewashed ranges around a yard, open to the back where the keep stands
    for x,y,w,l in ((0,-2.3,5.6,.8),(-2.7,-1.2,.8,2.6),(2.7,-1.2,.8,2.6)):
        siipi(b,x,y,w,l,.86,.42,vaalea,'7a4a3c',(.18,.52),max(2,round(w/.42)),max(2,round(l/.42)),rng,.11,.16)
    lathe(b,-3.1,-2.55,[(0,.42),(1.15,.4)],kivi,12)
    lathe(b,-3.1,-2.55,[(1.13,.5),(1.75,.02)],katto_,12)
    b.block(.4,-2.72,.42,.5,.1,.62,'smoke')
    return b


def suomen_joutsen(f, l, rng):
    """The white full-rigger: three masts with six yards each, her sails furled at the museum quay."""
    runko(f,l,.15*l,'Kylki','Kylki',.46,True,'Puu')
    for s in (-1,1):
        f.box(-.03*l,s*.0775*l,.03*l,.8*l,.002*l,.005*l,'Laivasto')
    kansi = .054*l
    for x,w,h in ((-.38,.13,.034),(-.17,.14,.028),(.07,.13,.028),(.32,.1,.034)):
        f.box(x*l,0.,kansi+.5*h*l,w*l,.08*l,h*l,'Valkoinen')
        f.box(x*l,0.,kansi+h*l,(w+.01)*l,.09*l,.004*l,'Puu')
    huiput = []
    for x,h in ((.21,.555),(-.045,.58),(-.29,.52)):
        huiput.append((x*l,0.,h*l))
        f.tube((x*l,0.,kansi),(x*l,0.,.6*h*l),.0066*l,'Masto',.0054*l,n=6)
        f.tube((x*l,0.,.57*h*l),(x*l,0.,h*l),.0042*l,'Masto',.0016*l,n=5)
        for z,w in ((.27,.265),(.39,.25),(.475,.225),(.585,.195),(.69,.16),(.79,.12)):
            y, o = .5*w*l, (x+.009)*l
            f.tube((o,-y,z*h*l),(o,y,z*h*l),.0036*l,'Masto',n=4)
            f.tube((o+.002*l,-.9*y,z*h*l+.007*l),(o+.002*l,.9*y,z*h*l+.007*l),.0062*l,'Purje',n=5)
            for s in (-1,1):
                f.tube((o,s*y,z*h*l),(x*l,0.,min(.98,z+.1)*h*l),.0013*l,'Köysi',n=3)
        for s in (-1,1):
            for o in (-.036,-.018,0.):
                f.tube(((x+o)*l,s*.074*l,.062*l),(x*l,0.,.585*h*l),.0016*l,'Köysi',n=3)
                f.tube(((x+.6*o-.008)*l,s*.02*l,.36*h*l),(x*l,0.,.9*h*l),.0012*l,'Köysi',n=3)
    f.tube((-.29*l,0.,.12*l),(-.43*l,0.,.15*l),.004*l,'Masto',n=4)
    f.tube((.46*l,0.,.074*l),(.63*l,0.,.118*l),.0062*l,'Masto',.003*l,n=5)
    keula = [(.63*l,0.,.118*l),(.58*l,0.,.105*l),(.52*l,0.,.09*l)]
    for p,k in zip(keula,(.97,.8,.62)):
        f.tube(p,(huiput[0][0],0.,k*huiput[0][2]),.0016*l,'Köysi',n=3)
    for p,q in zip(huiput,huiput[1:]):
        for k in (.95,.75,.55):
            f.tube((q[0],0.,k*q[2]),(p[0],0.,(k-.32)*p[2]),.0014*l,'Köysi',n=3)
    f.tube(huiput[2],(-.48*l,0.,.07*l),.0014*l,'Köysi',n=3)
    for x in (-.24,.0,.15):
        for s in (-1,1):
            f.lump(x*l,s*.066*l,kansi+.04*l,.03*l,.012*l,.011*l,'Valkoinen',n=6)
    for a,b in ((keula[0],huiput[0]),(huiput[0],huiput[1]),(huiput[1],huiput[2])):  # lit overall at night
        for i in range(1,6):
            t = i/6.
            f.lump(*(p+(q-p)*t for p,q in zip(a,b)),.0042*l,.0042*l,.0055*l,'Lyhty',n=4,bands=2)


def fori(f, l, rng):
    """The little yellow city ferry, the same at both ends."""
    y = 'Fören keltainen'
    w = .42*l
    vs = [(s*l*a,t*w*.5,z) for z,a in ((-.05*l,.4),(.1*l,.5)) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f.shape(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],y)
    f.box(0.,0.,.105*l,.96*l,.96*w,.012*l,'Puu harmaa')
    for s in (-1,1):
        f.box(0.,s*.36*w,.19*l,.62*l,.2*w,.17*l,y)
        for i in range(5):
            pinta(f.child(0.,s*.462*w,0.,0. if s < 0 else 180.),(i-2)*.115*l,-.004*l,.21*l,.085*l,.075*l,'Ikkuna %d'%(3+i%3))
        for e in (-1,1):
            f.box(s*.49*l,e*.3*w,.15*l,.012*l,.34*w,.09*l,'Valkoinen')
    f.box(0.,0.,.285*l,.74*l,1.02*w,.02*l,'Valkoinen')
    f.box(0.,0.,.33*l,.16*l,.4*w,.08*l,y)
    f.box(0.,0.,.375*l,.19*l,.46*w,.014*l,'Valkoinen')
    f.tube((0.,0.,.375*l),(0.,0.,.52*l),.008*l,'Rauta',n=4)
    for i in range(4):
        ihminen(f.child((.36+.03*(i%2))*(1 if i < 2 else -1)*l,(-.14+.28*(i%2))*w,.11*l,rng.uniform(0.,360.)),rng,.19*l)


def ukkopekka(f, l, rng):
    """A white steamer with a yellow funnel on her way to the archipelago."""
    runko(f,l,.2*l,'Kylki','Musta',.62,True,'Puu')
    z = .08*l
    for x,w,h,zz in ((-.04,.6,.075,z),(.02,.4,.06,z+.085*l)):
        f.box(x*l,0.,zz+.5*h*l,w*l,.13*l,h*l,'Valkoinen')
        f.box(x*l,0.,zz+h*l+.004*l,(w+.05)*l,.165*l,.01*l,'Puu harmaa')
        for s in (-1,1):
            for i in range(round(w/.07)):
                pinta(f.child(x*l,s*.065*l,0.,0. if s < 0 else 180.),(i-.5*(round(w/.07)-1))*.066*l,-.003*l,zz+.55*h*l,.04*l,.032*l,'Ikkuna %d'%(2+i%4))
    f.box(.2*l,0.,z+.19*l,.09*l,.1*l,.07*l,'Tammi')
    f.tube((.02*l,0.,z+.14*l),(-.01*l,0.,z+.33*l),.032*l,'Keltainen',n=9)
    f.tube((-.01*l,0.,z+.33*l),(-.017*l,0.,z+.37*l),.033*l,'Musta',n=9)
    for x,h in ((.31,.4),(-.3,.34)):
        f.tube((x*l,0.,z),(x*l,0.,h*l),.008*l,'Masto',.004*l,n=5)
    for s in (-1,1):
        f.box(-.04*l,s*.088*l,z+.12*l,.62*l,.004*l,.006*l,'Valkoinen')


def kaupunkia(x, d):
    """Where the kit may build: both banks, off the quays, the hilltops and the squares."""
    k = koko(d)
    if x < keski(d):
        if not x < vas(d)-2.3*k or d > rannikko(x)-3.:
            return False
        for (a,b),r,q in ((VARTIOVUORI,5.8,4.4),(SAMPPALINNA,3.2,3.)):
            if ((x-a)/r)**2+((d-b)/q)**2 < 1.:
                return False
        return not (-1.6 < x and d < 29.4)
    if not x > oik(d)+2.5*k or d > 93.:
        return False
    for (a,b),r,q in ((KAKOLA,5.4,3.4),(PUOLALA,2.8,2.4)):
        if ((x-a)/r)**2+((d-b)/q)**2 < 1.:
            return False
    if 33.5 < d < 45. and x < u_x(12.6,42.):         # the lawns around the library
        return False
    return not (u_x(13.8,27.) < x < u_x(18.6,27.) and 21.5 < d < 31.)


def rantakadut(rng):
    """Quays, limes and restaurant boats downstream of the bridge."""
    for reuna,s,loppu in ((vas,-1,57.),(oik,1,90.)):
        o = sorted((s*.3,s*2.4))
        nauha('Hand-laid limestone paving',reuna,*o,13.3,loppu,.02,'Kiveys vaalea',2,1.4,True)
        d = 15.4
        while d < loppu-1.5:
            k = koko(d)
            x = reuna(d)+1.15*s*k
            if all(abs(d-b) > 1.9*k for b in (31.6,45.,55.8)):
                puu(Frame('Rannan lehmukset • runko',x,d,maa(x,d)),2.1*k*rng.uniform(.95,1.05),.86*k,rng,6 if d < 40. else 4)
                if rng.random() < .8:
                    lyhtypylvas(Frame('Alajuoksun lyhdyt',reuna(d+1.7*k)+.6*s*k,d+1.7*k,town.base(d+1.7*k)+.03),1.05*k,10.*k*k if d < 46. and rng.random() < .5 else 0.)
            d += 4.7*k
        spots = [(reuna(d)+s*rng.uniform(.5,1.9)*koko(d),d,rng.choice((1,2,2,3))) for d in (rng.uniform(14.,46.) for _ in range(16))]
        vaki('Alajuoksu • väki',spots,rng,.33)
    laivat = ((vas,1,18.6,4.8,'Laivasto','Valkoinen','Oranssi'),(vas,1,25.,4.4,'Kylki','Punainen','Purje'),(vas,1,37.6,5.,'Pelti vihreä','Valkoinen','Purje'),(vas,1,50.4,5.,'Kylki','Laivasto','Punamulta'),
              (oik,-1,16.8,4.6,'Kylki','Sininen','Vaaleansininen'),(oik,-1,22.8,4.8,'Punamulta','Valkoinen','Purje'),(oik,-1,28.6,4.2,'Musta','Valkoinen','Oranssi'),(oik,-1,38.2,5.2,'Kylki','Punainen','Punamulta'),(oik,-1,43.4,4.4,'Laivasto','Valkoinen','Purje'),
              (oik,-1,50.2,5.,'Kylki','Vihreä','Lauta vihreä'),(oik,-1,60.4,4.6,'Musta','Punainen','Purje'))
    for i,(reuna,s,d,l,kylki,raita,kangas) in enumerate(laivat):
        k = koko(d)
        l *= k
        x = reuna(d)+s*(.13*l+.12*k)
        ravintolalaiva(Frame('Ravintolalaivat',x,d,vesi(d)+.01,90.+suunta(reuna,d)),l,kylki,raita,kangas,rng,1 if s > 0 else -1)
        if i in (0,1,5,6,8):
            lamp('Ravintolalaiva • valo %d'%i,xyz(x-.35*s*k,d-.3*l,vesi(d)+.36*l),6.*k*k,.12,'ffbf78')


def maamerkit(rng):
    """The secondary landmarks, each on the bearing it has from the church."""
    x, d = VARTIOVUORI
    town.put(tahtitorni(rng),x,d,.32,name='Tähtitorni',flood=.35,scale=.95,sink=.05)
    x, d = SAMPPALINNA
    town.put(bd.windmill(2.9,wall='7a6351',cap='4e4a47'),x,d,.35,name='Samppalinnan mylly',flood=.3)
    town.put(kirjasto(rng),u_x(10.3,42.),42.,-.1,name='Kirjasto',flood=.12)
    x, d = KAKOLA
    town.put(kakola(rng),x,d,.1,name='Kakola',flood=.15,scale=.92,sink=.12)
    b = bd.church(9.,1,wall='brick',trim='stone',roof='5f5653',cap='53796c',head='needle',clock=True,slim=1.,nave=.42)
    for s in (-1,1):                            # hatches and a cornice break up the steep roof
        b.block(s*1.43,0.,2.17,.09,3.9,.07,'stone')
        for i in range(3):
            y = 1.15*(i-1)
            b.add([(s*1.12,y-.24,2.56),(s*1.12,y+.24,2.56),(s*1.12,y,2.98),(s*.62,y,2.98)],[(0,1,2),(1,3,2),(0,2,3)] if s > 0 else [(1,0,2),(3,1,2),(2,0,3)],'53796c')
    b.block(0.,0.,3.62,.1,3.9,.07,'53796c')
    town.put(b,*town.spot(14.2,.4665),-.6,name='Mikaelinkirkko',flood=.35)
    town.put(ortodoksit(),u_x(17.,33.4),33.4,-.12,name='Ortodoksinen kirkko',flood=.4)
    x, d = PUOLALA
    town.put(taidemuseo(rng),x,d,-.5,name='Taidemuseo',flood=.3)
    x, d = u_x(7.75,100.), 100.
    bd.put(linna(rng),'Turun linna',x,d,town.base(d)-.05,.16,haze=.2,flood=.5,scale=.93)
    # the market square in front of the Orthodox church
    poikkikatu('Hand-laid limestone paving',lambda d: u_x(14.,27.),lambda d: u_x(18.4,27.),22.,30.8,.03,'Kiveys vaalea',6)
    f = Frame('Kauppatori')
    for i in range(3):
        for j in range(5):
            x, d = u_x(14.7+.85*j,27.), 24.+2.*i
            g = f.child(x,d,maa(x,d)+.04,-6.)
            g.box(0.,0.,.2,.86,.5,.04,'Puu')
            for a in (-1,1):
                for b in (-1,1):
                    g.tube((a*.44,b*.34,0.),(a*.44,b*.34,.5),.014,'Valkoinen',n=4)
            for a in (-1,1):
                g.face([(-.52,a*.44,.48),(.52,a*.44,.48),(.52,0.,.72),(-.52,0.,.72)][::-a],('Oranssi','Oranssi','Purje')[(i+j)%3])
    polku_(('Gravel','Sora'),[(oik(35.)+2.2,34.6),(u_x(9.4,37.),37.2),(u_x(10.3,39.6),39.2)],.7)
    for u,d in ((8.7,34.8),(11.3,35.2),(12.2,38.4),(9.,38.),(12.4,42.2)):
        lehmus('Kirjaston puut',u_x(u,d),d,1.6,.62,rng,6)
    vaki('Kirjasto • väki',[(u_x(u,d),d,n) for u,d,n in ((9.6,36.4,2),(10.,38.4,3),(10.8,37.2,2),(8.8,36.2,1),(11.4,38.4,2))],rng,.31)
    vaki('Kauppatori • väki',[(u_x(rng.uniform(14.2,18.2),27.),rng.uniform(22.6,30.4),rng.choice((1,2,2,3))) for _ in range(18)],rng,.31)


def kumpujen_puut(rng):
    """Oaks, limes and pines on the hills, along the shore of the left bank and on the cape of the castle."""
    f = Frame('Kaukopuut • rungot')
    def istuta(x, d, h, suku='Lehmus'):
        g = f.child(x,d,maa(x,d)-.03)
        g.tube((0.,0.,0.),(0.,0.,.4*h),.03*h,'Runko',n=4)
        crown = g.child(name='Crown clusters • Kaukopuut')
        first = len(crown.parts.faces)
        for i,(a,r,z) in enumerate(((0.,.34,.56),(2.2,.24,.78))):
            crown.spray(.09*h*cos(a)*(i > 0),.09*h*sin(a)*(i > 0),z*h,r*h,r*h,.24*h,'%s %d'%(suku,rng.choice((2,3,3,4))),rng,n=6)
        crown.finish_crown(first)
    for (a,b),rx,ry,tyhja,n,h in ((VARTIOVUORI,6.2,4.8,(2.3,2.2),42,1.6),(SAMPPALINNA,3.6,3.4,(1.5,1.5),16,1.2),(KAKOLA,5.8,3.8,(4.6,1.5),26,1.1),(PUOLALA,3.4,3.,(2.,1.6),16,1.4)):
        k = 0
        for _ in range(900):
            if k >= n:
                break
            u, v = rng.uniform(-1.,1.), rng.uniform(-1.,1.)
            if u*u+v*v > 1. or (u*rx/tyhja[0])**2+(v*ry/tyhja[1])**2 < 1. or abs(u*rx) < 2. and v < 0. and v*ry > -4.:
                continue
            istuta(a+u*rx,b+v*ry,h*rng.uniform(.8,1.2),rng.choice(('Lehmus','Lehmus','Vaahtera')))
            k += 1
    for i in range(54):                         # the shore of the sound
        q = (i+rng.random())/54.
        x = 2.4-q*36.
        d = rannikko(x)-rng.uniform(.4,2.6)
        istuta(x,d,rng.uniform(.9,1.4),rng.choice(('Lehmus','Koivu','Vaahtera')))
    for x,d in ((9.3,95.4),(14.4,97.),(15.2,99.6),(9.4,102.4),(13.8,101.8),(16.4,96.2),(17.6,98.4),(19.,100.),(21.,97.4)):
        istuta(x,d,rng.uniform(.9,1.2))


def satama(rng):
    """The mouth of the Aura: Föri, Suomen Joutsen, the steamer, a marina and the harbour behind the castle."""
    d = 63.4
    fori(Frame('Föri',u_x(4.35,d),d,vesi(d)+.01,-14.),2.2,rng)
    d = 78.6
    f = Frame('Suomen Joutsen',u_x(3.2,d),d,vesi(d)+.02,218.)
    suomen_joutsen(f,6.4,rng)
    f = f.child(-1.5,-1.02,-.02,name='Museolaituri')  # the mole along her far side, out from the right bank
    f.box(0.,0.,.06,8.8,.6,.4,'Graniitti tumma')
    f.box(0.,0.,.27,8.9,.7,.06,'Kiveys vaalea')
    for i in range(6):
        lyhtypylvas(f.child(-3.9+1.5*i,.2,.3),.62)
    x, d, yaw, l, _ = kulkijat[3]
    ukkopekka(Frame('Ukkopekka',x,d,vesi(d)+.01,yaw),2.4,rng)
    f = Frame('Venesatama')
    for u,d,l in ((-4.2,63.8,3.),(-6.6,65.6,3.2),(-12.6,68.,3.)):
        x = u_x(u,d)
        f.box(x,d+.5*l,vesi(d)+.12,.3,l,.06,'Puu harmaa')
        for i in range(6):
            s = 1 if i%2 else -1
            y = d+.5+i*.42
            purjevene(Frame('Venesatama • veneet',x+s*.75,y,vesi(y)+.01,0. if s > 0 else 180.),1.15,rng.choice(('Laivasto','Punainen','Sininen')),1.,False)
    for i in range(7):                          # sheds and tanks on the quay behind the castle
        x, d = 15.6+2.7*i+rng.uniform(-.4,.4), 101.+rng.uniform(-1.5,1.5)
        b = city_parts()
        w, l, h = rng.uniform(1.5,2.3), rng.uniform(.9,1.3), rng.uniform(.4,.62)
        siipi(b,0,0,w,l,h,.2,rng.choice(('d8d0c2','c4a58c','b9c0c0')),rng.choice(('7c4a3e','8b8d8c','5f6668')),(.14,),5,3,rng,.12,.16)
        bd.put(b,'Satama %d'%i,x,d,town.base(d)-.03,.12,haze=.42)


def saaristo(rng):
    """The archipelago: wooded islands one behind the other, with bright sounds between them."""
    meri = bd.water('Airisto',near=MERI-.4,far=170.,level=vesi(MERI)-.82,top=.3935,deep='5f8ea6',haze=(.06,.3),glitter=2.6)

    def saari(name, foot, profile, haze, puita, valot=None):
        """An island from its shore profile, with spruces along the skyline and a rim of bare rock."""
        a, e = profile[0][0], profile[-1][0]
        d = meri.spot(0.,foot)[1]
        found = bd.hills(name,[(-32.,-.5),(a-.5,-.4)]+profile+[(e+.5,-.4),(32.,-.5)],d,foot,haze=haze,skirt=0,detail=.62,mist=.05,canopy=.03,soft=False,
                         woods=('263f33','465f3b'),seed=len(name),**(dict(lights=(valot,a+.5,e-.5)) if valot else {}))
        b, k = city_parts(), lens.scale(d)
        for i in range(puita):
            u, t = a+(e-a)*(i+rng.random())/puita, 0. if i%2 else rng.uniform(.04,.8)
            if abs(u) > 28.:
                continue
            x, y, z = found.crest(u) if not t else found.slope(u,t)
            h, r = rng.uniform(.11,.22)/k, rng.uniform(.045,.075)/k
            tone = rng.choice(('274034','304a38','3b563d','4c6843'))
            if rng.random() < .6:                # a spruce
                b.add([(x-r,y,z-.3*h),(x+r,y,z-.3*h),(x,y-r,z-.3*h),(x,y,z+h)],[(0,2,3),(2,1,3)],tone)
            else:                                # a pine with a round head
                b.add([(x-1.5*r,y,z+.3*h),(x,y-r,z+.1*h),(x+1.5*r,y,z+.3*h),(x+r,y,z+.75*h),(x-r,y,z+.75*h)],[(0,1,2,3,4)],tone)
        n = max(3,round((e-a)/.34))
        for i in range(n):
            u = a+(e-a)*(i+rng.uniform(.1,.9))/n
            x, y, z = found.slope(u,.97)
            w, h = rng.uniform(.1,.3)/k, rng.uniform(.015,.045)/k
            if abs(u) < 28.:
                b.add([(x-w,y-.05,z-.03/k),(x+w,y-.05,z-.03/k),(x+.6*w,y-.03,z+h),(x-.5*w,y-.03,z+1.1*h)],[(0,1,2,3)],rng.choice(('c4b3a2','b5a597','a99a8f')))
        ob = bd.veil(b,haze).draw('Valley • '+name+' • puut',0,0,0)
        ob.visible_shadow = False
    saari('Hirvensalo',.4275,[(-31,.7),(-25,.86),(-20,.8),(-15.5,.94),(-12.4,.66),(-10.2,.42),(-9.3,.04)],.17,620,24)
    saari('Maanpää',.4265,[(-8.1,.03),(-7.2,.36),(-5.8,.46),(-4.5,.3),(-3.7,.03)],.18,130,6)
    saari('Kukola',.4245,[(-2.9,.02),(-2.4,.2),(-1.9,.18),(-1.5,.02)],.2,30)
    saari('Ruissalo',.419,[(9.2,.04),(10.6,.5),(13.4,.72),(18,.84),(24,.74),(31,.95)],.24,420,10)
    saari('Satava',.4155,[(-31,.62),(-22,.7),(-15,.6),(-9.6,.5),(-6.4,.52),(-3.2,.34),(-.9,.26),(.6,.03)],.3,460,8)
    saari('Kuuva',.4145,[(1.75,.02),(2.3,.2),(3.1,.24),(3.7,.02)],.3,34)
    saari('Kakskerta',.4075,[(-14.,.03),(-12.,.3),(-8.,.4),(-4.6,.36),(-2.6,.03)],.42,150)
    saari('Airismaa',.4062,[(1.1,.02),(2.4,.2),(4.,.26),(5.2,.02)],.42,50)
    saari('Rymättylä',.4065,[(6.5,.02),(7.6,.22),(10.,.42),(17.,.52),(24.,.46),(31.,.52)],.42,200)
    saari('Nagu',.3982,[(-31,.22),(-19,.26),(-13.4,.16),(-12.6,.02)],.55,0)
    saari('Seili',.3978,[(-10.8,.02),(-8.,.17),(-3.,.2),(-.6,.14),(.4,.02)],.56,0)
    saari('Pohjanletto',.3972,[(2.4,.02),(3.6,.11),(5.2,.09),(5.8,.02)],.57,0)
    saari('Rymättylän luodot',.3975,[(7.6,.02),(9.6,.16),(16.,.2),(31.,.24)],.56,0)
    for u,top,l,kind,hull,turn,haze in ((5.1,.4175,2.9,'ferry','b8352d',2.6,.12),(-10.,.4215,1.4,'sail','ffffff',.4,.16),(-15.,.4195,1.3,'sail','ffffff',.2,.18),(-12.4,.4115,1.1,'sail','ffffff',.5,.24),
                                          (-7.6,.4175,1.2,'sail','ffffff',2.6,.18),(-22.,.4205,1.2,'sail','ffffff',.3,.18),(-18.8,.4285,1.5,'sail','ffffff',2.9,.14)):
        x, d = meri.spot(u,top)
        bd.put(bd.ship(l,kind,hull=hull),'Airisto • laiva %d'%round(10*u+400),x,d,meri.base(d),turn,haze=haze,paint=True)
    x, d = meri.spot(-2.25,.419)                 # a beacon on its rock beside the fairway
    bd.put(bd.lighthouse(1.5,wall='f1ece2',bands='c2412f'),'Airisto • loisto',x,d,meri.base(d),haze=.2,paint=True)
    for u,l,hull in ((11.6,6.6,'b8352d'),(16.8,6.2,'e4e8ea')):   # the ferries to Stockholm at their berths behind the castle
        d = 109.
        x = u/lens.scale(d,meri.base(d))
        bd.put(bd.ship(l,'ferry',hull=hull),'Satama • lautta %d'%u,x,d,meri.base(d)+.75,.14,haze=.26,paint=True)
    d = 116.
    bd.put(bd.gantry(3.2,3.,tone='a9b4b6'),'Telakan pukkinosturi',20.4/lens.scale(d,meri.base(d)),d,meri.base(d)+.8,.3,haze=.4,paint=True)


def luodot(rng):
    """Bare granite skerries with a few pines and red cottages in the harbour bay."""
    f = Frame('Luodot')
    for u,d,r,mokki in ((-9.8,78.6,1.6,1),(-16.4,82.4,2.,1),(-6.2,84.4,1.2,0),(-20.6,79.4,1.7,1),(-2.2,81.,1.1,1),(-12.6,85.6,1.1,0),(1.75,83.4,.6,0)):
        x = u_x(u,d)
        z = vesi(d)
        for i in range(5):
            a = 2.4*i
            f.lump(x+.5*r*cos(a)*(i > 0),d+.3*r*sin(a)*(i > 0),z-.03,r*rng.uniform(.5,.75),r*rng.uniform(.35,.5),.2+.05*r,'Kallio',rng,n=8)
        for i in range(round(4*r)):
            p, q, h = x+rng.uniform(-.75,.75)*r, d+rng.uniform(-.2,.35)*r, rng.uniform(.6,1.05)
            f.tube((p,q,z+.05),(p,q,z+.15+.6*h),.02,'Runko',n=4)
            crown = f.child(p,q,z+.12,name='Crown clusters • Kaukopuut')
            first = len(crown.parts.faces)
            crown.spray(0.,0.,.72*h,.3*h,.3*h,.26*h,'Lehmus %d'%rng.choice((1,1,2)),rng,n=6)
            crown.finish_crown(first)
        if mokki:
            g = f.child(x-.25*r,d-.35*r,z+.18,rng.uniform(-20.,20.))
            g.box(0.,0.,.12,.55,.36,.3,'Punamulta')
            katto(g,.66,.48,.26,.17,'Pelti musta','harja',0)


# --- Everything in its place ---------------------------------------------------------------------

group('10  •  Tuomiokirkko')
K = tuomiokirkko()
kirkkopuisto(K,Random(1300))
group('11  •  Maa ja kadut')
alusta()
kadut(Random(1))
rantamuurit(Random(2))
group('12  •  Vesi ja veneet')
vedenpinta()
rantaveneet(Random(3))
valopolku()
group('13  •  Piispankatu ja rannat')
vasen_ranta(Random(1827))
kadun_elama(Random(4))
oikea_ranta(Random(5))
sillat(Random(6))
vanhakaupunki(Random(7))
group('14  •  Kaupunki')
rantakadut(Random(8))
maamerkit(Random(9))
kumpujen_puut(Random(10))
town.fill(kinds=lambda x,d: ('villas' if d > rannikko(x)-13. else 'estate' if (x*7.1+d*3.3)%5. < 1.5 else 'quarter') if x < keski(d) else 'quarter' if d < 62. else 'estate' if (x*5.1+d*2.3)%4. < 1.8 else 'quarter',
          walls=('dfc89c','d6ae70','c48a66','a9b0a2','e2d2b2','b98468','c3b79f','cfa06c'),roofs=('54575e','87483b','5f7f72','7f7c78','6a4d43','4b4e55'),
          roof=('hip','flat','hip','flat','gable'),floors=(3,4,4,5),slabs=(4,5,6),where=kaupunkia,fit=True,drape=True,lamps=4,lawn='78914f',leafy=1.5,
          trees=('4d6b39','66823f','7f9a4c','3f5c33'),rise=.3)
town.stats()
group('15  •  Satama ja saaristo')
satama(Random(11))
luodot(Random(12))
saaristo(Random(13))
haze(['Fjord'],20.,92.,.26)
haze(pinnat+['Lehmus %d'%i for i in range(7)]+['Vaahtera %d'%i for i in range(7)]+['Koivu %d'%i for i in range(7)],24.,106.,.34)
haze(['Kylki','Purje','Masto','Köysi','Fören keltainen'],30.,110.,.18)
finish()
