"""Saarbrücken. The Old Bridge and the palace on its rock from above St. Johann's market, looking west-south-west (247 degrees).

The Saar runs from left to right and away. Four things stand differently from the map, and all bearings are from memory:
the palace is turned some 45 degrees towards the viewer to show its garden front with Gottfried Böhm's glass pavilion,
the street to the Ludwigskirche starts beside the palace church instead of at the next bridge, that bridge is nearer,
and the Völklingen ironworks and the spoil heap with its steel walk, farther right, have moved in from beyond the right edge.
The ironworks have been cold since 1986: no smoke.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, ziel = 12.6, 3.4
neigung = radians(pitch)
aim_camera(xyz(0.,-focus*cos(neigung),ziel+focus*sin(neigung)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, strollers, tricolour

wuerfel, lens = Random(1546), bd.Lens()
WASSER, AUTOBAHN, TIEF, HOCH = -.95, -.5, .55, 2.7
scheiben = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','cool')

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Putz weiß','f7f2e6','e2d9c8'), ('Putz creme','f4e4c4','dcc59e'), ('Putz gelb','efcd8a','d4a861'), ('Putz rosa','e8bca4','cd9680'),
        ('Putz blau','bccdd4','96abb5'), ('Putz grün','c6cfb0','a3ae8a'), ('Putz rot','c67c64','a35c48'), ('Putz ocker','e0b277','c08f55'),
        ('Putz grau','dbd8cf','bcb8ae'), ('Putz apricot','f0cda2','d5a878'), ('Schlossweiß','fbf8f0','e8e3d8'), ('Schlossgrau','b8bfc3','9aa2a8'),
        ('Kirchenputz','f3e7d0','dccbab'), ('Beton','d3d0c8','b2aea5'), ('Beton hell','e6e2d8','c9c4b8'),
        ('Kies','d3c3a3','b3a182'), ('Asphalt','6e6f75','56575e'), ('Rasen','86a052','64803c'), ('Wiese','93a75a','6f8743'),
        ('Hecke','4d7038','37562a'), ('Erde','8d7758','69573f'), ('Theaterstein','ebe0ca','d2c4a8'), ('Kupfer','7fae9c','5a8a78')):
    surface(name,tone,.8,texture=(shade,(2.3,2.5,1.7),.013))
for name,tone,shade in (('Sandstein','d6bc92','b2946a'), ('Sandstein hell','ead9b8','cdb88f'), ('Ludwigsstein','ecd6a6','cfb27c'), ('Brückenstein','cdb290','a58a69'),
                        ('Ufermauer','a99b86','837663'), ('Schlossmauer','c2a883','98805f')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.016)),True)
for name,tone,shade in (('Schiefer','58657a','3f4a5c'), ('Schiefer hell','6b788c','4e5a6d'), ('Schiefer dunkel','454f61','333c4b')):
    city_bond(surface(name,tone,.52,texture=(shade,(2.1,2.3,3.4),.012)),course=.075)
for name,tone,shade in (('Ziegel','b8593a','84392a'), ('Ziegel alt','9f4f39','6f3428'), ('Ziegel braun','8b5443','5f372c'), ('Ziegel hell','c96f48','964a31')):
    city_pantiles(name,tone,shade,rib=.115)
surface('Fels','b58a63',.9,texture=('7a563d',(.8,.8,5.6),.06))
surface('Fels dunkel','8d6a4d',.9,texture=('5d4433',(1.,1.,6.4),.05))
city_paving(surface('Marktpflaster','cbbba2',.78,texture=('a99880',(1.7,1.9,1.),.01)),.42,.27,radians(-30))
city_paving(surface('Pflaster','c0b19b',.8,texture=('9a8b77',(.9,1.1,1.),.01)),.46,.3,radians(12))
for name,tone in (('Böhmstahl','e8ecee'),('Stahl','8e9aa3'),('Schmiedeeisen','2c3034'),('Rost','8a5a41'),('Leitplanke','c3c8cb')):
    surface(name,tone,.42,.35)
surface('Gold','e0ad3f',.3,.8)
surface('Holz','8b5c3b',.66,texture=('5f3c26',(4.,4.,.8),.012))
surface('Markierung','f2efe6',.7)
surface('Glas hell','9fbccb',.16,.3,texture=('6e93a8',(1.6,1.6,1.1),.001))
surface('Glas blau','5f8197',.15,.35,texture=('3f5d72',(1.6,1.6,1.1),.001))
surface('Festsaal','ffce85',.3,glow=2.1)
surface('Buntglas','d98a58',.35,glow=1.5)
surface('Leuchte','ffe2ad',.3,glow=5.2)
for name,tone in (('Tuch creme','f2e7cf'),('Tuch rot','bd4a3c'),('Tuch grün','6e8f6a'),('Tuch gelb','e6b64f'),('Tuch blau','557fa0'),
                  ('Laden grün','56735a'),('Laden grau','8d979c'),('Laden rot','8c4a3c'),('Laden blau','5f7f94'),('Tür','6b4632'),('Bootsweiß','f8f6ef')):
    surface(name,tone,.66)
putze = ('Putz weiß','Putz creme','Putz gelb','Putz rosa','Putz blau','Putz grün','Putz rot','Putz ocker','Putz grau','Putz apricot','Putz creme')
barock = ('Schlossweiß','Putz weiß','Putz grau','Putz weiß','Putz creme')
bunt = ('Schiefer','Ziegel','Schiefer hell','Ziegel alt','Ziegel braun','Schiefer','Ziegel hell','Schiefer dunkel')
grau = ('Schiefer','Schiefer hell','Schiefer dunkel','Schiefer')


# --- Geometry --------------------------------------------------------------------------------------------------------
class Bau(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Bau) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def linie(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def platte(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def seiten(q, w, l, blind=(), rand=-.07):
    """The walls of a block of w x l that a tab can see: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        if k in blind:
            continue
        f, half = Bau(q,0,0,0,k*pi/2), (w if k%2 else l)/2
        a, b = f.point(0,-half), f.point(0,-half-1)
        n, v = (b[0]-a[0],b[1]-a[1]), (lens.x-a[0],lens.d-a[1])
        if n[0]*v[0]+n[1]*v[1] > rand*hypot(*n)*hypot(*v):
            yield k, f, (l if k%2 else w), -half


# The river: s metres downstream, t metres across towards the palace, both from the middle of the Old Bridge.
FLUSS = radians(22.)
cf, sf, tf = cos(FLUSS), sin(FLUSS), sin(FLUSS)/cos(FLUSS)
MITTE = 5., 0.
NAH, FERN = -7.2, 8.3


def ort(s, t):
    return MITTE[0]+s*cf-t*sf, MITTE[1]+s*sf+t*cf


def lage(x, d):
    u, v = x-MITTE[0], d-MITTE[1]
    return u*cf+v*sf, v*cf-u*sf


def rand_fern(x, t=12.4):
    """Depth of the line t = const above the motorway at this x."""
    return t*cf+(x-MITTE[0]+t*sf)*tf


stadt = bd.City('Alt-Saarbrücken',1762,near=24.,far=106.,top=.418,level=TIEF,turn=.31,shrink=.4,cell=(8.8,7.2),storey=.54,pitch=.42,
                street=.5,haze=(.04,.46),paint=64.,start=19.)
# The Triller behind the palace and the Reppersberg on the left, with their villas.
stadt.hill(-3.,86.,17.,2.1,13.).hill(-24.,74.,13.,2.6,14.).hill(16.,96.,12.,1.1,10.)
# A low rise lifts the Ludwigskirche above the roofs around it.
stadt.hill(8.4,48.,7.,.95,8.)


def ufer(t):
    """The near bank falls a little from the old town to the promenade."""
    return -.25*glatt((t+15.6)/3.2)


def felskante(x):
    """The edge of the palace terrace. It turns away from the river beside the bridge."""
    return max(rand_fern(x),10.9+1.55*(x+1.1)) if x > -1.1 else rand_fern(x)


def berg(x, d):
    """The top of the palace rock."""
    return stadt.base(d)+(HOCH-TIEF)*glatt((x+25.2)/6.6)*glatt((31.-d)/5.)


def boden(x, d):
    s, t = lage(x,d)
    if t < 0.:
        return ufer(t)
    if x < .9 and d > felskante(x):
        return berg(x,d)
    return stadt.ground(x,d)


def band(p, s0, s1, profil, m, schritt=1.3):
    """Extrude a cross section of (t, z) along the river. It runs from the near side to the far side."""
    n = max(1,round((s1-s0)/schritt))
    for i in range(n):
        a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        for (t,z),(r,h) in zip(profil,profil[1:]):
            p.face([(*ort(a,t),z),(*ort(b,t),z),(*ort(b,r),h),(*ort(a,r),h)],m)


group('09  •  Saar')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .028
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('235459'), color('6d9c98')


def welle(i, j):
    s, t = -44.+.33*i, -7.4+.4*j
    x, d = ort(s,t)
    return xyz(x,d,WASSER+.016*sin(1.9*s+2.*sin(.45*t))+.009*sin(4.7*s-1.3*t)+.006*sin(3.1*t+1.7*s))


grid_mesh('Saar',272,40,welle,'Fjord')

group('10  •  Ufer')


def grund(i, j):
    s, t = -50.+1.2*i, -76.+(76.+NAH)*j/58
    x, d = ort(s,t)
    return xyz(x,d,ufer(t))


ob = grid_mesh('Road bed',80,58,grund,'Pflaster')
for m in ('Rasen','Asphalt','Kies'):
    ob.data.materials.append(material(m))
for face in ob.data.polygons:
    i, j = divmod(face.index,58)
    s, t = -49.4+1.2*i, -76.+(76.+NAH)*(j+.5)/58
    if t > -8.6:
        face.material_index = 3
    elif t > -14.2 and s < -4.2:
        face.material_index = 1
    elif -15.4 < t < -13.6:
        face.material_index = 2
p = city_parts()
band(p,-46.,48.,[(NAH,-.25),(NAH,-2.4)],'Ufermauer')
band(p,-46.,48.,[(FERN,-2.4),(FERN,-.22),(FERN+.2,-.22),(FERN+.2,AUTOBAHN-.05)],'Ufermauer')
p.draw('Ufermauern',0,0,0)
p = city_parts()
band(p,-46.,48.,[(FERN+.18,AUTOBAHN),(12.5,AUTOBAHN)],'Asphalt',2.)
p.draw('Road bed',0,0,0)
p = city_parts()
for t0,t1 in ((8.62,8.66),(10.02,10.06),(10.6,10.64),(12.04,12.08)):
    band(p,-46.,48.,[(t0,AUTOBAHN+.008),(t1,AUTOBAHN+.008)],'Markierung',4.)
for i in range(94):
    for t in (9.34,11.32):
        band(p,-46.+i,-45.55+i,[(t-.02,AUTOBAHN+.008),(t+.02,AUTOBAHN+.008)],'Markierung',4.)
band(p,-46.,48.,[(10.24,AUTOBAHN),(10.28,AUTOBAHN+.2),(10.38,AUTOBAHN+.2),(10.42,AUTOBAHN)],'Beton hell',4.)
# The wall below the riverside streets, left of the rock and right of the bridge.
for s0,s1 in ((-46.,-27.),(-1.2,48.)):
    band(p,s0,s1,[(12.3,AUTOBAHN-.2),(12.36,TIEF+.16),(12.5,TIEF+.16),(12.5,TIEF-.1)],'Ufermauer',2.)
p.draw('Stadtautobahn',0,0,0)


def flachufer(i, j):
    s, t = -48.+1.2*i, 12.45+13.5*j/12
    x, d = ort(s,t)
    return xyz(x,d,stadt.base(d)-.02-.14*glatt((t-17.6)/3.))


grid_mesh('Plain',80,12,flachufer,'Pflaster')


group('11  •  Schlossfelsen')
felsen = Random(1009)
LINKS, SPALTEN = -31.4, 154
stufen = [felsen.uniform(-.13,.13) for _ in range(12)]


def felslinie(n=SPALTEN):
    """Points along the foot of the rock from the left to the bridge, with the bearing of the edge."""
    out = []
    for i in range(n+1):
        x = LINKS+(.9-LINKS)*i/n
        a, b = max(LINKS,x-.12), min(.9,x+.12)
        out.append((x,felskante(x),atan2(felskante(b)-felskante(a),b-a)))
    return out


kante = felslinie()


def felshoehe(x, d):
    """How far the natural rock reaches up the wall. It is highest upstream, where the terrace wall is low."""
    low, top = AUTOBAHN-.3, berg(x,d+.3)
    return low+(top-low)*(.5+.24*glatt((-9.-x)/4.)+.1*sin(1.1*x)+.06*sin(2.9*x+1.)+.03*sin(7.3*x))


def fels(i, j, rows=22):
    x, d, t = kante[i]
    k = j/rows
    z = AUTOBAHN-.3+(felshoehe(x,d)-AUTOBAHN+.3)*k
    # Beds of sandstone stand out by turns, and clefts cut through them.
    out = .42*(1-k)**1.2+.13+.1*sin(2.3*x+3.*k)+stufen[j//2%12]*(.55+.45*sin(1.7*x+j//2))-.17*max(0.,sin(4.1*x+1.3*sin(3.*k)+.7*x*x))**6
    if j == rows:
        out = -.12
    return xyz(x+out*sin(t),d-out*cos(t),z)


grid_mesh('Felswand',SPALTEN,22,fels,'Fels')
p = city_parts()
for (x,d,t),(u,v,r) in zip(kante,kante[1:]):
    a, b = berg(x,d+.3)+.2, berg(u,v+.3)+.2
    sec = [[(q[0]+o*sin(q[2]),q[1]-o*cos(q[2]),z) for o,z in ((.14,-.3),(.02,h-.32),(.09,h-.3),(.09,h-.24),(-.02,h-.24),(-.02,h),(.05,h),(.05,h+.06),(-.17,h+.06),
                                                                  (-.17,h),(-.12,h),(-.12,h-.4))] for q,h in (((x,d,t),a),((u,v,r),b))]
    for k in range(11):
        p.face([sec[0][k],sec[1][k],sec[1][k+1],sec[0][k+1]],'Schlossmauer' if k in (0,4,10) else 'Sandstein hell')
# Buttresses, with blind arches between them below the palace.
for i in range(SPALTEN-4,3,-8):
    x, d, t = kante[i]
    h = berg(x,d+.3)
    if h < 1.6:
        continue
    q = Bau(p,x,d,0.,t)
    rings(q,[[(-.16,-.36,z),(.16,-.36,z),(.16,.05,z),(-.16,.05,z)] if k == 0 else [(-.12,-.13,z),(.12,-.13,z),(.12,.05,z),(-.12,.05,z)]
             for k,z in enumerate((AUTOBAHN,h-.3))],'Schlossmauer')
    if x > -9.6 and i < SPALTEN-4:
        u, v, r = kante[i+4]
        f = Bau(p,u,v,0.,r)
        arch(f,0,-.085,.95,.74,1.18,.37,'Fels dunkel',10)
        archivolt(f,0,-.12,.95+1.18-.37,.37,.37,.075,.05,'Sandstein hell',10)
p.draw('Schlossmauer',0,0,0)


def terrasse(i, j):
    x = LINKS+(.9-LINKS)*i/64
    a = felskante(x)+.1
    d = a+(31.-a)*(j/26)
    return xyz(x,d,berg(x,d))


ob = grid_mesh('Castle hill',64,26,terrasse,'Kies')
ob.data.materials.append(material('Wiese'))
for face in ob.data.polygons:
    if face.index//26 < 42:
        face.material_index = 1
p = city_parts()
# The side of the rock towards the church. It faces away from the picture.
p.face([(.9,14.,-.2),(.9,31.,-.2),(.9,31.,.6),(.9,26.,HOCH+.2),(.9,14.,HOCH+.2)],'Schlossmauer')
p.draw('Schlossmauer Nord',0,0,0)


group('12  •  Alte Brücke')
# Eight of the fourteen arches of 1549 are left. The motorway took the others, and a steel span replaces them.
ALT, STAHL, HALB = 17.35, 21.75, .72
weiten = (1.4,1.55,1.8,2.1,2.3,2.05,1.65,1.35)


def fahrbahn(u):
    return .02+.78*glatt((u+1.)/11.)-.25*glatt((u-17.4)/4.6)


bogen, u = [], 1.05
for i,w in enumerate(weiten):
    rise = w*(.36 if i in (3,4) else .5)  # two wide flat arches among the round ones
    bogen.append((u,u+w,min(fahrbahn(u),fahrbahn(u+w))-.21-rise,rise))
    u += w+.3
pfeiler = [(b+c)/2 for (_,b,*_),(c,*_) in zip(bogen,bogen[1:])]


def alte_bruecke(p):
    q = Bau(p,*ort(0.,-9.),0.,FLUSS+pi/2)
    cuts = sorted({round(u,4) for u in [i*ALT/60 for i in range(61)]+[a+(b-a)*(1-cos(pi*k/16))/2 for a,b,*_ in bogen for k in range(17)]})
    for s,t in zip(cuts,cuts[1:]):
        if t-s < .002:
            continue
        offen = next((g for g in bogen if g[0] < (s+t)/2 < g[1]),None)
        lo = -2.4, -2.4
        if offen:
            a, b, z, r = offen
            lo = tuple(z+r*sqrt(max(0.,1-((2*u-a-b)/(b-a))**2)) for u in (s,t))
        hi = fahrbahn(s), fahrbahn(t)
        q.face([(s,-HALB,lo[0]),(t,-HALB,lo[1]),(t,-HALB,hi[1]),(s,-HALB,hi[0])],'Brückenstein')
        q.face([(t,HALB,lo[1]),(s,HALB,lo[0]),(s,HALB,hi[0]),(t,HALB,hi[1])],'Brückenstein')
        if offen:
            q.face([(s,HALB,lo[0]),(t,HALB,lo[1]),(t,-HALB,lo[1]),(s,-HALB,lo[0])],'Brückenstein')
        q.face([(s,-HALB,hi[0]),(t,-HALB,hi[1]),(t,HALB,hi[1]),(s,HALB,hi[0])],'Marktpflaster')
        for v in (-1,1):
            for lo_,hi_,w,o,m in ((-.07,0.,.1,.045,'Sandstein hell'),(0.,.25,.1,-.05,'Brückenstein'),(.25,.31,.17,-.04,'Sandstein hell')):
                y0, y1 = v*(HALB+o)-w/2, v*(HALB+o)+w/2
                q.add([(u,y,fahrbahn(u)+h) for h in (lo_,hi_) for y in (y0,y1) for u in (s,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7),(1,0,2,3)),m)
    for a,b,z,r in bogen:
        q.face([(a,-HALB,-2.4),(a,HALB,-2.4),(a,HALB,z),(a,-HALB,z)],'Brückenstein')
        q.face([(b,HALB,-2.4),(b,-HALB,-2.4),(b,-HALB,z),(b,HALB,z)],'Brückenstein')
        for f,u in ((Bau(q,0,0,0),(a+b)/2),(Bau(q,ALT,0,0,pi),ALT-(a+b)/2)):
            archivolt(f,u,-HALB-.035,z,(b-a)/2,r,.13,.05,'Sandstein hell',16)
    for u in pfeiler:
        w = .2
        for v,reach in ((-1,.4),(1,.62)):
            y = v*HALB
            plan = [(u-w,y),(u,y+v*reach),(u+w,y)]
            rings(q,[[(a,b,z) for a,b in plan][::1 if v < 0 else -1] for z in (-2.4,-.3)],'Brückenstein')
            top = [(u-w,y,-.3),(u,y+v*reach,-.3),(u+w,y,-.3),(u,y,.02)]
            for i,j in ((0,1),(1,2)):
                tri = [top[i],top[j],top[3]]
                q.face(tri if v < 0 else tri[::-1],'Sandstein hell')
    # The steel span over the motorway, on the last stone pier and the foot of the rock.
    q.block(ALT+.05,0,-.9,.5,2*HALB+.24,3.1,'Brückenstein')
    n = 8
    for i in range(n):
        a, b = ALT+.28+(STAHL-ALT-.28)*i/n, ALT+.28+(STAHL-ALT-.28)*(i+1)/n
        za, zb = fahrbahn(a), fahrbahn(b)
        platte(q,[(a,-.62,za-.06),(b,-.62,zb-.06),(a,.62,za-.06),(b,.62,zb-.06)],'Beton',.05)
        for v in (-.66,.66):
            platte(q,[(a,v-.03,za-.24),(b,v-.03,zb-.24),(a,v+.03,za-.24),(b,v+.03,zb-.24)],'Stahl',.24)
            q.tube((a,v,za+.3),(b,v,zb+.3),.018,'Stahl',n=5)
            q.tube((a,v,za+.16),(b,v,zb+.16),.009,'Stahl',n=4)
            q.tube((a,v,za),(a,v,za+.3),.013,'Stahl',n=4)
    return q


p = city_parts()
bruecke = alte_bruecke(p)
p.draw('Alte Brücke',0,0,0)


group('13  •  Häuser')
plots = Plots()


def fenster(f, u, y, z, w, h, rahmen='Sandstein hell', laden=None, detail=2, glas=None, schluss=False):
    """A casement in the wall v = y with its surround, sill and open shutters."""
    glas = glas or wuerfel.choice(scheiben)
    if detail < 2:
        quad(f,u,y-.012,z-.03,w+.07,h+.06,rahmen)
        quad(f,u,y-.022,z,w,h,glas)
        for o in (-1,1) if laden else ():
            quad(f,u+o*(.75*w+.045),y-.018,z-.01,.46*w,h+.02,laden)
        return
    quad(f,u,y-.012,z-.04,w+.1,h+.09,rahmen)
    quad(f,u,y-.022,z,w,h,glas)
    quad(f,u+.004,y-.03,z,.022,h,'joinery')
    quad(f,u,y-.03,z+.61*h,w,.018,'joinery')
    f.block(u,y-.035,z-.045,w+.15,.07,.032,rahmen)
    if schluss:
        f.block(u,y-.03,z+h+.05,.055,.05,.09,rahmen)
    for o in (-1,1) if laden else ():
        f.block(u+o*(.77*w+.03),y-.027,z+h/2,.5*w,.026,h+.03,laden)


def satteldach(q, w, l, z, rise, m, wall=None, o=.11, first='Ziegel braun', blind=()):
    """A gabled roof with its ridge along u."""
    a, b, drop = w/2+(0. if 1 in blind and 3 in blind else .05), l/2, rise*o/(l/2)
    platte(q,[(-a,-b-o,z-drop),(a,-b-o,z-drop),(-a,0.,z+rise),(a,0.,z+rise)],m)
    platte(q,[(-a,0.,z+rise),(a,0.,z+rise),(-a,b+o,z-drop),(a,b+o,z-drop)],m)
    for k in (-1,1) if wall else ():
        tri = [(k*w/2,-b,z),(k*w/2,b,z),(k*w/2,0.,z+rise)]
        q.face(tri if k > 0 else tri[::-1],wall)
    q.tube((-a,0.,z+rise+.045),(a,0.,z+rise+.045),.036,first,n=5)


def walmdach(q, w, l, z, rise, m, o=.1, first='Schiefer dunkel', steil=.8):
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-steil*b),.02) if w >= l else (.02,max(.03,b-steil*a))
    base, top = [(-a,-b),(a,-b),(a,b),(-a,b)], [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.026,first,n=4)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.034,first,n=5)


def mansarde(q, w, l, z, low, high, m, wall=None, first='Schiefer dunkel', giebel=True, ein=.24):
    """A steep lower slope and a flat upper one. Terraced houses keep their party walls, others are hipped."""
    b, k = l/2+.09, l/2-ein
    if giebel:
        a = w/2
        prof = [(-b,z),(-k,z+low),(0.,z+low+high),(k,z+low),(b,z)]
        for (v,h),(r,i) in zip(prof,prof[1:]):
            q.face([(-a,v,h),(a,v,h),(a,r,i),(-a,r,i)],m)
        for s in (-1,1):
            side = [(s*a,v,h) for v,h in prof]
            q.face(side[::-1] if s > 0 else side,wall or m)
        for v in (-1,1):
            q.block(0,v*b,z-.03,w,.05,.07,'Sandstein hell')
            q.block(0,v*(k+.01),z+low,w+.01,.05,.04,first)
        q.tube((-a,0.,z+low+high),(a,0.,z+low+high),.036,first,n=5)
        return
    a, c = w/2+.09, w/2-ein
    e, g = (max(.03,c-.8*k),.02) if w >= l else (.02,max(.03,k-.8*c))
    rows = [[(-u,-v,h),(u,-v,h),(u,v,h),(-u,v,h)] for u,v,h in ((a,b,z-.06),(a,b,z),(c,k,z+low),(e,g,z+low+high))]
    rings(q,rows[:3],m,False)
    rings(q,rows[2:],m,False)
    for r,s in zip(rows[1:],rows[2:]):
        for i in range(4):
            q.tube(r[i],s[i],.026,first,n=4)
    for i in range(4):
        q.tube(rows[2][i],rows[2][(i+1)%4],.026,first,n=4)


def gaube(q, u, y, z, w=.3, h=.34, wall='Putz weiß', dach='Schiefer', tief=.5, detail=2, glas=None):
    """A dormer whose window stands in the plane v = y."""
    q.block(u,y+tief/2,z+h/2,w,tief,h,wall)
    fenster(q,u,y,z+.05,.66*w,h-.11,'Sandstein hell',None,min(1,detail),glas)
    platte(q,[(u-.62*w,y-.06,z+h),(u,y-.06,z+h+.28*w),(u-.62*w,y+tief,z+h),(u,y+tief,z+h+.28*w)],dach,.025)
    platte(q,[(u,y-.06,z+h+.28*w),(u+.62*w,y-.06,z+h),(u,y+tief,z+h+.28*w),(u+.62*w,y+tief,z+h)],dach,.025)
    q.face([(u-.5*w,y,z+h),(u+.5*w,y,z+h),(u,y,z+h+.26*w)],wall)


def schornstein(q, u, v, z0, z1, w=.17, m=None):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,m or wuerfel.choice(('Putz weiß','brick','brick','Putz grau')))
    q.block(u,v,z1+.02,1.3*w,1.6*w,.045,'Sandstein')
    for o in (-1,1):
        q.vertical(u,v+o*.3*w,z1+.04,z1+.15,.3*w,'Ziegel braun',n=6)


kisten = []


def haus(p, x, d, z, w, l, n, turn=0., *, s=.56, wall='Putz creme', dach='Schiefer', rahmen='Sandstein hell', art='mansarde', laden=None,
         lokal=None, detail=2, gauben=2, kamine=1, blind=()):
    """A town house of w x l on n storeys, centred on (x, d). Its front looks towards -v. lokal is the colour of the awning of a café."""
    q = Bau(p,x,d,z,turn)
    h = n*s+.1
    q.block(0,0,(h-1.)/2,w,l,h+1.,wall)
    first = 'Ziegel braun' if dach.startswith('Ziegel') else 'Schiefer dunkel'
    for k,f,span,y in seiten(q,w,l,blind):
        m = max(1,round(span/.66))
        for j in range(n):
            for i in range(m):
                u = ((i+.5)/m-.5)*span*.96
                if j == 0 and lokal and k == 0:
                    quad(f,u,y-.012,.0,.52,.84*s,rahmen)
                    quad(f,u,y-.022,.05,.42,.7*s,wuerfel.choice(('honey','amber','honey','smoke')))
                    if detail > 1:
                        quad(f,u+.05,y-.03,.05,.02,.7*s,'Tür')
                elif j == 0 and (i*7+n+round(9*w))%4 == 0:
                    quad(f,u,y-.012,0.,.33,.84*s,rahmen)
                    quad(f,u,y-.022,0.,.24,.76*s,wuerfel.choice(('Tür','Laden grün','Laden blau','Tür')))
                else:
                    top = j == n-1 and n > 3
                    fenster(f,u,y,(j+.27)*s+.05,.23,(.44 if top else .56)*s,rahmen,laden if j else None,detail,schluss=detail > 1 and j == 1)
        if detail > 1:
            quad(f,0,y-.008,0.,span,.12,'Sandstein')
            for e in (-1,1):
                quad(f,e*(span/2-.05),y-.009,.12,.1,h-.2,rahmen)
            f.block(0,y,s+.05,span+.02,.05,.045,rahmen)
        f.block(0,y-.02,h-.04,span+.06,.1,.07,rahmen)
        if lokal and k == 0:
            platte(f,[(-.46*span,y-.46,.6*s),(.46*span,y-.46,.6*s),(-.46*span,y-.03,.92*s),(.46*span,y-.03,.92*s)],lokal,.02)
            quad(f,0,y-.462,.6*s-.07,.92*span,.08,'Tuch creme' if lokal != 'Tuch creme' else 'Tuch rot')
        elif detail > 1 and k == 0 and wuerfel.random() < .45:
            for i in range(m):
                u = ((i+.5)/m-.5)*span*.96
                kisten.append((f.point(u,y-.08,1.27*s+.02),f.turn+q.turn,.26))
    if art == 'mansarde':
        low, high = .6*s+.06, .13*l
        mansarde(q,w,l,h,low,high,dach,wall,first,bool(blind))
        steil, oben = (h+.08,low), h+low+high
    elif art == 'giebel':
        r = .52*w
        satteldach(Bau(q,0,0,0,pi/2),l,w,h,r,dach,wall,first=first,o=.08)
        steil, oben = None, h+r
        for y0,j in ((-l/2,0),):
            for i,(u,e) in enumerate(((0.,.16*r),(0.,.52*r)) if w < 2.3 else ((-.3,.12*r),(.3,.12*r),(0.,.5*r))):
                fenster(q,u,y0,h+e,.2,.26,rahmen,None,min(detail,1))
    elif art == 'walm':
        r = .3*min(w,l)+.08
        walmdach(q,w,l,h,r,dach,first=first)
        steil, oben = (h+.05,.6*r), h+r
    else:
        r = .34*l
        satteldach(q,w,l,h,r,dach,wall,first=first,blind=blind)
        steil, oben = (h+.12*r,.7*r), h+r
    if steil and gauben:
        g = min(gauben,max(1,int(w/.62)))
        for i in range(g):
            u = ((i+.5)/g-.5)*w*.86
            y = -l/2+(.05 if art == 'mansarde' else .3*l*.42)
            gaube(q,u,y,steil[0],.32,min(.34,steil[1]+.05),wall if wuerfel.random() < .5 else 'Putz weiß',dach,.42 if art == 'mansarde' else .56,detail)
    for i in range(kamine):
        u = (.36 if i%2 else -.35)*w*wuerfel.uniform(.8,1.1)
        schornstein(q,u,(.16 if i < 2 else -.18)*l*wuerfel.uniform(.4,1.2),h,oben+wuerfel.uniform(.08,.24))
    return q


def zeile(name, seed, points, *, w=(1.9,2.7), l=(2.3,2.8), n=(3,3,4), detail=2, s=(.53,.59), lokale=0., gaps=0., arten=('mansarde','sattel','mansarde','giebel','sattel'),
          putz=putze, dach=bunt, where=None, step=.08, high=9., z=None, gauben=(1,2,2,3), dunst=0.):
    """Houses side by side. Their fronts follow the points, which run from left to right as seen from the street."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last, row = 0., (None,None), []
    k, m = r.uniform(*w), r.uniform(*l)
    while at+k < run[-1]+.35:
        a, b, c, e = linie(xs,at), linie(ds,at), linie(xs,at+k), linie(ds,at+k)
        t = atan2(e-b,c-a)
        o = m/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+1.2 or not plots.fits(x,d,.94*k,.9*m,t) or (where and not where(x,d)):
            at += .25
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        if d > 14.:
            stadt.reserve(x,d,k+.3,m+.3,t)
        row.append((at,at+k,x,d,k,m,t))
        at += k+(r.uniform(.5,1.2) if r.random() < gaps else 0.)
        k, m = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,m,t) in enumerate(row):
        base = boden(x,d) if z is None else z
        last = r.choice([q for q in putz if q != last[0]]), r.choice([q for q in dach if q != last[1]])
        blind = tuple(side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near)
        haus(p,x,d,base,k+.006,m,min(high,r.choice(n)),t,s=r.uniform(*s),wall=last[0],dach=last[1],art=r.choice(arten),
             rahmen=r.choice(('Sandstein hell','Sandstein hell','Sandstein','joinery')),laden=r.choice((None,'Laden grün','Laden grau','Laden rot','Laden blau',None)),
             lokal=r.choice(('Tuch creme','Tuch rot','Tuch grün','Tuch gelb','Tuch creme')) if r.random() < lokale else None,
             detail=detail,gauben=r.choice(gauben),kamine=r.choice((1,1,2)),blind=blind)
    if dunst:
        bd.veil(p,dunst)
    p.draw(name,0,0,0)
    return row


group('14  •  Schloss')
SCHLOSS = -5.05, 14.5, HOCH, -.1


def fassade(f, u0, u1, y, n, detail=2):
    """Three storeys of windows between two pilaster strips, with their string courses."""
    t = (u1-u0)/n
    for z,h in ((.24,.42),(.98,.44),(1.69,.3)):
        for i in range(n):
            fenster(f,u0+(i+.5)*t,y,z,.185,h,'Schlossgrau',None,detail,wuerfel.choice(('cool','smoke','cool','cool','honey','curtain','amber')),schluss=detail > 1 and h > .4)
    for e in (u0+.05,u1-.05):
        f.block(e,y-.012,1.1,.1,.04,2.1,'Schlossgrau')
    for z,h in ((.05,.14),(.87,.05),(1.59,.05)):
        f.block((u0+u1)/2,y-.02,z,u1-u0-.004,.06,h,'Schlossgrau')
    f.block((u0+u1)/2,y-.05,2.12,u1-u0+.08,.16,.09,'Schlossweiß')


def boehmbau(q):
    """Gottfried Böhm's pavilion of steel and glass: pairs of tall columns, a band at every floor, a hall under the roof."""
    f, w, tief = Bau(q,0,-.46,0), 1.2, 3.1
    f.block(0,tief/2+.05,1.42,2*w-.12,tief-.1,2.84,'Glas blau')
    stufe = (.06,.86,1.58,2.2,2.88)
    toene = ('smoke','Glas blau','cool'), ('Glas blau','Glas hell','Glas blau','cool'), ('Glas hell','Glas blau','Glas hell'), ('Festsaal',)
    felder = ((-w+.07,-.58,2,0.),(-.46,.46,4,-.16),(.58,w-.07,2,0.))
    for u0,u1,n,y in felder:
        for j in range(4):
            lo, hi = stufe[j]+.045, stufe[j+1]-.045
            for i in range(n):
                a, b = u0+(u1-u0)*i/n+.012, u0+(u1-u0)*(i+1)/n-.012
                for z0,z1 in ((lo,lo+.36*(hi-lo)-.01),(lo+.36*(hi-lo)+.01,hi)):
                    quad(f,(a+b)/2,y,z0,b-a,z1-z0,wuerfel.choice(toene[j]))
        for i in range(1,n):
            f.block(u0+(u1-u0)*i/n,y-.012,1.45,.022,.03,2.7,'Böhmstahl')
        if y:
            f.block(0,y/2+.01,1.45,.92,-y,2.76,'Böhmstahl')
    for j,z in enumerate(stufe):
        k = .12 if j == 4 else 0.
        f.block(0,.02-k/2,z,2*w+.12+k,.2+k,.075,'Böhmstahl')
        f.block(0,-.17-k/2,z+.004,1.12+k,.2+k,.075,'Böhmstahl')
    for u,y in ((-w,-.12),(-.52,-.32),(.52,-.32),(w,-.12)):
        for o in (-.05,.05):
            f.vertical(u+o,y,0.,3.02,.026,'Böhmstahl',n=7)
        f.block(u,y,3.03,.2,.12,.05,'Böhmstahl')
    # The hall stands clear of the old roofs, with glass on its flanks as well.
    for k in (1,3):
        g = Bau(f,0,tief/2,0,k*pi/2)
        for i in range(6):
            quad(g,((i+.5)/6-.5)*(tief-.16),-w+.02,2.3,.45,.5,wuerfel.choice(toene[3]))
        g.block(0,-w+.01,2.88,tief,.1,.075,'Böhmstahl')
    f.block(0,tief/2,2.95,2*w+.24,tief+.24,.06,'Böhmstahl')
    low = [(-w,0.),(w,0.),(w,tief),(-w,tief)]
    top = [(-w+.42,.42),(w-.42,.42),(w-.42,tief-.42),(-w+.42,tief-.42)]
    rings(f,[[(u,v,z) for u,v in r] for r,z in ((low,2.98),(top,3.36))],'Glas hell')
    for i in range(4):
        (a,b), (c,e) = low[i], low[(i+1)%4]
        (g,h), (k,m) = top[i], top[(i+1)%4]
        for j in range(6):
            t = j/6
            f.tube((a+(c-a)*t,b+(e-b)*t,2.99),(g+(k-g)*t,h+(m-h)*t,3.37),.014,'Böhmstahl',n=4)
        f.tube((g,h,3.37),(k,m,3.37),.024,'Böhmstahl',n=5)
    f.block(0,tief/2,3.38,2*w-.8,tief-.8,.05,'Stahl')
    f.block(0,tief/2,3.46,.7,1.2,.14,'Glas hell')
    f.block(0,tief/2,3.54,.8,1.3,.03,'Böhmstahl')
    # The gable over the middle bay.
    y = -.2
    for a,b in ((-.44,-.02),(.02,.44)):
        za, zb = 3.24+.32*(1-abs(a)/.5), 3.24+.32*(1-abs(b)/.5)
        f.face([(a,y,2.99),(b,y,2.99),(b,y,zb),(a,y,za)],'Festsaal')
    for a,b in (((-.5,3.22),(0.,3.6)),((0.,3.6),(.5,3.22))):
        platte(f,[(a[0],y-.05,a[1]),(b[0],y-.05,b[1]),(a[0],1.,a[1]),(b[0],1.,b[1])],'Böhmstahl',.035)


def schloss(q):
    w, e, h = 4.15, 1.5, 2.16
    q.block(0,1.1,(h-.6)/2,2*(w-e)+.02,2.2,h+.6,'Schlossweiß')
    for s in (-1,1):
        q.block(s*(w-e/2),1.05,(h-.6)/2,e,2.5,h+.6,'Schlossweiß')
        q.block(s*(w-1.),4.8,(h-.6)/2,1.8,5.1,h+.6,'Schlossweiß')
        q.block(s*(w-.95),7.9,(h-.6)/2,2.1,1.3,h+.6,'Schlossweiß')
        a, b = sorted((s*1.24,s*(w-e)))
        fassade(q,a,b,0.,4)
        a, b = sorted((s*(w-e),s*w))
        fassade(q,a,b,-.2,3)
        mansarde(Bau(q,s*(w-e/2),1.05,0),e,2.5,h+.04,.42,.5,'Schiefer',giebel=False)
        satteldach(Bau(q,s*(w-1.),4.8,0,pi/2),5.2,1.8,h+.04,.68,'Schiefer',first='Schiefer dunkel')
        mansarde(Bau(q,s*(w-.95),7.9,0),2.1,1.3,h+.04,.4,.36,'Schiefer',giebel=False)
        gaube(q,s*(w-e/2),-.17,h+.1,.34,.34,'Schlossweiß')
        for u in (1.62,2.24):
            gaube(q,s*u,.3,h+.24,.26,.27,'Schlossweiß')
        for u,v in ((1.95,1.45),(3.05,1.7),(3.4,4.),(3.,6.4)):
            schornstein(q,s*u,v,h,h+1.12,.17,'Schlossweiß')
    f = Bau(q,0,0,0,pi/2)
    fassade(f,-.2,2.3,-w,4)
    fassade(f,2.3,7.25,-w+.1,10,1)
    fassade(f,7.25,8.55,-w-.1,3,1)
    satteldach(Bau(q,0,1.1,0),2*(w-e)+1.1,2.2,h+.04,.84,'Schiefer',first='Schiefer dunkel',o=.12)
    boehmbau(q)


p = city_parts()
palais = Bau(p,*SCHLOSS)
schloss(palais)
p.draw('Saarbrücker Schloss',0,0,0)


def beet(p, punkte, z, h, m, rand=None):
    """A flat bed over a polygon, counterclockwise from above."""
    n = len(punkte)
    p.add([(*q,z+k) for k in (-.1,h) for q in punkte],[tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    for (a,b),(c,e) in zip(punkte,punkte[1:]+punkte[:1]) if rand else ():
        Bau(p,(a+c)/2,(b+e)/2,z,atan2(e-b,c-a)).block(0,0,.07,hypot(c-a,e-b)+.05,.09,.2,rand)


def front(u, v):
    return palais.point(u,v)[:2]


p = city_parts()
garten = []
for u0,u1 in ((-4.6,-2.75),(-2.35,-.75),(.75,2.35),(2.75,3.9)):
    nah = [(front(u,-1.)[0],felskante(front(u,-1.)[0])+.75) for u in (u0,u1)]
    fernab = [front(u,-1.15) for u in (u0,u1)]
    beet(p,[nah[0],nah[1],fernab[1],fernab[0]],HOCH,.035,'Rasen','Hecke')
    mitte = [sum(q[k] for q in nah+fernab)/4 for k in (0,1)]
    garten.append(mitte)
    beet(p,[(mitte[0]+.4*cos(a)*(1+.25*cos(4*a)),mitte[1]+.5*sin(a)*(1+.25*cos(4*a))) for a in (k*pi/8 for k in range(16))],HOCH+.03,.03,'Erde')
q = Bau(p,*front(0,-2.6),HOCH,SCHLOSS[3])
lathe(q,0,0,[(0.,.62),(.16,.62),(.2,.66),(.24,.66),(.24,.56),(.15,.56)],'Sandstein hell',20)
q.add([(.55*cos(k*pi/9),.55*sin(k*pi/9),.19) for k in range(18)],[tuple(range(18))],'Glas hell')
lathe(q,0,0,[(.15,.07),(.42,.05),(.45,.22),(.5,.24)],'Sandstein hell',12)
p.draw('Schlossgarten',0,0,0)


group('15  •  Schlosskirche')
KIRCHE = 3.75, 15.6, 1.65, -.24


def spitzbogen(f, u, y, z, w, h, glas='Buntglas', rahmen='Sandstein', n=5):
    """A lancet with two mullions, in the wall v = y."""
    def form(w, h, z):
        # Two arcs of a circle with the radius w meet in the point.
        half, k = w/2, h-.866*w
        links = [(half-w*cos(pi/3*i/n),z+k+w*sin(pi/3*i/n)) for i in range(n+1)]
        return [(-half,z),(half,z)]+[(-a,b) for a,b in links]+[(a,b) for a,b in links[::-1][1:]]
    f.face([(u+a,y-.012,b) for a,b in form(w+.13,h+.1,z-.05)],rahmen)
    f.face([(u+a,y-.024,b) for a,b in form(w,h,z)],glas)
    for k in (-1,1):
        quad(f,u+k*w*.18,y-.034,z,.018,h-.62*w,rahmen)
    f.block(u,y-.04,z-.07,w+.16,.09,.04,rahmen)


def schlosskirche(q):
    b, c, he = 1.02, .84, 1.75
    chor = [(-c,1.35),(-c,.6),(-.38,0.),(.38,0.),(c,.6),(c,1.35)]
    rings(q,[[(u,v,z) for u,v in chor] for z in (-1.1,he-.12)],'Kirchenputz')
    q.block(0,3.45,(he-1.1)/2,2*b,4.3,he+1.1,'Kirchenputz')
    satteldach(Bau(q,0,3.45,0,pi/2),4.3,2*b,he,1.28,'Schiefer','Kirchenputz',first='Schiefer dunkel',o=.1)
    trauf, spitze = [(u*1.1,v*1.05-.06,he-.1) for u,v in chor], (0.,1.2,he+.98)
    for a,e in zip(trauf,trauf[1:]):
        q.face([a,e,spitze],'Schiefer')
        q.tube(e,spitze,.022,'Schiefer dunkel',n=4)
    # Polygon, windows and buttresses of the choir.
    for i,((a,e),(g,h)) in enumerate(zip(chor,chor[1:])):
        f = Bau(q,(a+g)/2,(e+h)/2,0,atan2(h-e,g-a))
        l = hypot(g-a,h-e)
        spitzbogen(f,0,0,.38,.3,1.12)
        f.block(0,-.012,.1,l,.05,.12,'Sandstein')
        f.block(0,-.03,he-.13,l+.05,.1,.07,'Sandstein')
    for (u,v),t in zip(chor[1:5],(-1.18,-.42,.42,1.18)):
        f = Bau(q,u,v,0,t)
        f.block(0,-.09,.3,.13,.3,1.7,'Sandstein hell')
        platte(f,[(-.08,-.27,1.12),(.08,-.27,1.12),(-.08,.06,1.4),(.08,.06,1.4)],'Schiefer',.03)
    for k,f,y in ((1,Bau(q,0,0,0,pi/2),-b),(3,Bau(q,0,0,0,-pi/2),-b)):
        for i in range(4):
            u = 1.78+1.02*i
            u = u if k == 1 else -u
            spitzbogen(f,u,y,.42,.32,1.05)
            f.block(u+.51,y-.1,.25,.14,.3,1.7,'Sandstein hell')
            platte(f,[(u+.43,y-.28,1.08),(u+.59,y-.28,1.08),(u+.43,y+.04,1.36),(u+.59,y+.04,1.36)],'Schiefer',.03)
        f.block(0 if k > 4 else (3.45 if k == 1 else -3.45),y-.03,he-.05,4.3,.1,.07,'Sandstein')
    # The tower over the south-west corner, with the baroque cap of 1743.
    t = Bau(q,-.74,5.15,0)
    w = .52
    t.block(0,0,.95,2*w,2*w,4.1,'Kirchenputz')
    for e in (-1,1):
        for o in (-1,1):
            t.block(e*(w-.04),o*(w-.04),.95,.14,.14,4.11,'Sandstein')
    for z in (.9,1.95,3.):
        t.block(0,0,z,2*w+.1,2*w+.1,.07,'Sandstein')
    for k in range(4):
        f = Bau(t,0,0,0,k*pi/2)
        spitzbogen(f,0,-w,2.2,.2,.58,'smoke')
        quad(f,0,-w-.012,1.2,.1,.4,'reveal')
    lathe(t,0,0,[(3.03,.5),(3.62,.5),(3.62,.57),(3.68,.57)],'Kirchenputz',8,pi/8)
    for k in range(8):
        f = Bau(t,0,0,0,k*pi/4)
        arch(f,0,-.47,3.12,.18,.42,.09,'smoke',6)
    lathe(t,0,0,[(3.68,.62),(3.74,.64),(3.86,.6),(4.02,.44),(4.14,.27),(4.2,.2)],'Schiefer',8,pi/8)
    lathe(t,0,0,[(4.2,.17),(4.42,.17)],'Kupfer',8,pi/8)
    lathe(t,0,0,[(4.42,.23),(4.47,.25),(4.58,.26),(4.68,.17),(4.76,.07),(4.92,.02)],'Schiefer',8,pi/8)
    t.vertical(0,0,4.9,5.12,.012,'Gold',n=5)
    lathe(t,0,0,[(5.02,.01),(5.05,.035),(5.09,.01)],'Gold',6)
    t.block(0,0,5.2,.02,.02,.18,'Gold')
    t.block(0,0,5.22,.11,.02,.02,'Gold')


p = city_parts()
dom = Bau(p,*KIRCHE)
schlosskirche(dom)
# Its terrace, the stair beside the palace rock and the walls towards the bridge.
ecken = [(2.35,14.4),(5.6,14.4),(6.4,17.),(6.4,22.6),(2.35,22.6)]
p.add([(*q,z) for z in (-.3,KIRCHE[2]-.02) for q in ecken],[(5,6,7,8,9),(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9)],'Schlossmauer')
for a,e,o in ((ecken[0],ecken[1],0.),(ecken[1],ecken[2],.005)):
    f = Bau(p,(a[0]+e[0])/2,(a[1]+e[1])/2,KIRCHE[2]+o,atan2(e[1]-a[1],e[0]-a[0]))
    f.block(0,.06,.1,hypot(e[0]-a[0],e[1]-a[1])+.02,.16,.26,'Schlossmauer')
    f.block(0,.06,.25,hypot(e[0]-a[0],e[1]-a[1])+.08,.22,.05,'Sandstein hell')
for i in range(26):
    p.block(1.625,14.1+.19*i,(TIEF+(i+1)*(HOCH-TIEF)/26-.4)/2,1.46,.2,TIEF+(i+1)*(HOCH-TIEF)/26+.4,'Sandstein hell' if i%9 else 'Sandstein')
p.draw('Schlosskirche',0,0,0)
plots.reserve(3.8,17.6,5.6,9.6,0.,fixed=True)
plots.reserve(-4.7,18.6,9.6,10.6,SCHLOSS[3],fixed=True)
stadt.reserve(-6.,21.,17.,18.,0.)
stadt.reserve(4.,18.5,5.,8.6,0.)


group('16  •  Ludwigskirche')
LUDWIG = *stadt.spot(7.15,.4375), .11
lk = .84


def figur(q, u, v, z, h=.3):
    """One of the statues on the balustrade."""
    lathe(q,u,v,[(z,.055),(z+.06,.055),(z+.06,.04)],'Ludwigsstein',6)
    lathe(q,u,v,[(z+.06,.055),(z+.4*h,.05),(z+.78*h,.06),(z+.84*h,.02)],'Sandstein hell',6)
    lathe(q,u,v,[(z+.82*h,.012),(z+.9*h,.034),(z+h,.01)],'Sandstein hell',6)


def ludwigskirche(q):
    a, lang, quer, h = 1.12, 2.55, 2.3, 2.3
    m = 'Ludwigsstein'
    q.block(0,0,(h-.6)/2,2*a,2*lang,h+.6,m)
    q.block(0,0,(h-.61)/2,2*quer,2*a+.004,h+.59,m)
    for w,l in ((2*a,2*lang),(2*quer,2*a)):
        for z,o,t in ((.08,.06,.16),(1.86,.1,.1),(h-.02,.18,.08)):
            q.block(0,0,z+(.003 if w > l else 0.),w+o,l+o,t,'Sandstein hell')
    for k,y,span in ((0,-lang,2*a),(1,-quer,2*a),(3,-quer,2*a)):
        f = Bau(q,0,0,0,k*pi/2)
        for u in (-1.02,-.66,.66,1.02):
            f.block(u,y-.03,1.,.12,.1,1.66,'Sandstein hell')
            f.block(u,y-.04,1.76,.17,.14,.1,'Sandstein hell')
        arch(f,0,y-.03,.9,.72,.88,.36,'Sandstein hell',12)
        arch(f,0,y-.045,.95,.56,.76,.28,wuerfel.choice(('smoke','cool','honey')),12)
        for u in (-.09,.1):
            quad(f,u,y-.055,.95,.02,.62,'joinery')
        quad(f,0,y-.03,0.,.6,.8,'Sandstein hell')
        quad(f,0,y-.045,.05,.42,.66,'Tür')
        f.add([(-.42,y-.1,.8),(.42,y-.1,.8),(0.,y-.1,.96),(-.42,y,.8),(.42,y,.8),(0.,y,.96)],[(0,1,2),(1,4,5,2),(3,0,2,5),(0,3,4,1)],'Sandstein hell')
        for u in (-.84,.84):
            arch(f,u,y-.012,.5,.2,.62,.1,'reveal',8)
            figur(f,u,y-.05,.5,.4)
        # The curved gable with the eye of God in a glory of rays.
        bogenfeld = [(-.62,h),(.62,h)]+[(.62*cos(i*pi/12),h+.42*sin(i*pi/12)) for i in range(1,12)]
        f.add([(u,v,z) for v in (y-.1,y+.1) for u,z in bogenfeld],[tuple(range(13)),tuple(range(25,12,-1))]
              +[(i,i+13,(i+1)%13+13,(i+1)%13) for i in range(13)],'Sandstein hell')
        f.add([(.13*cos(i*pi/8)*(1+.5*(i%2)),y-.115,h+.17+.13*sin(i*pi/8)*(1+.5*(i%2))) for i in range(16)],[tuple(range(16))],'Gold')
        for u in (-1.06,-.76,.76,1.06):
            figur(f,u,y+.02,h+.2,.36)
        for s in (-1,1):
            f.block(s*.9,y+.02,h+.16,.52,.07,.05,'Sandstein hell')
            for i in range(6):
                f.block(s*(.68+.09*i),y+.02,h+.07,.035,.04,.16,'Sandstein hell')
    for k,y,u0,u1 in ((1,-a,-lang,-a),(3,-a,a,lang),(0,-a,a,quer),(0,-a,-quer,-a)):
        f = Bau(q,0,0,0,k*pi/2)
        mid = (u0+u1)/2
        arch(f,mid,y-.012,.5,.6,1.2,.3,'Sandstein hell',10)
        arch(f,mid,y-.024,.56,.46,1.08,.23,wuerfel.choice(('smoke','cool','curtain')),10)
        for u in (-.075,.08):
            quad(f,mid+u,y-.034,.56,.018,.84,'joinery')
        f.block(mid,y+.02,h+.16,u1-u0,.07,.05,'Sandstein hell')
        for i in range(12):
            f.block(u0+(u1-u0)*(i+.5)/12,y+.02,h+.07,.035,.04,.16,'Sandstein hell')
        figur(f,mid,y+.02,h+.2,.36)
    satteldach(Bau(q,0,0,0,pi/2),2*lang-.5,2*a-.4,h+.02,.52,'Schiefer',m,first='Schiefer dunkel',o=.06)
    satteldach(q,2*quer-.5,2*a-.4,h+.016,.51,'Schiefer',m,first='Schiefer dunkel',o=.06)
    # The square tower on the west arm ends in a terrace, without a cap.
    t, w = Bau(q,0,lang+.62,0), .66
    t.block(0,0,1.4,2*w,2*w,4.,m)
    t.block(0,0,4.1,2*w-.12,2*w-.12,1.5,m)
    for z,o in ((2.32,.14),(3.36,.18),(4.86,.16)):
        t.block(0,0,z,2*w+o,2*w+o,.09,'Sandstein hell')
    for k in range(4):
        f = Bau(t,0,0,0,k*pi/2)
        arch(f,0,-w-.012,2.5,.4,.72,.2,'Sandstein hell',9)
        arch(f,0,-w-.024,2.55,.28,.6,.14,'smoke',9)
        arch(f,0,-w+.048,3.56,.5,1.1,.25,'Sandstein hell',10)
        arch(f,0,-w+.036,3.62,.36,.98,.18,'reveal',10)
        for u in (-.5,.5):
            f.block(u,-w+.03,4.1,.13,.1,1.44,'Sandstein hell')
        f.block(0,-w+.1,5.14,2*w-.2,.07,.05,'Sandstein hell')
        for i in range(9):
            f.block((i/8-.5)*(2*w-.34),-w+.1,5.02,.035,.04,.2,'Sandstein hell')
        lathe(f,-w+.1,-w+.1,[(4.9,.08),(5.2,.08),(5.24,.1),(5.28,.05),(5.36,.1),(5.44,.08),(5.52,.02)],'Sandstein hell',7)


p = city_parts()
ludwig = Bau(p,*LUDWIG[:2],stadt.ground(*LUDWIG[:2]),LUDWIG[2],lk)
ludwigskirche(ludwig)
p.draw('Ludwigskirche',0,0,0)


def platz(u, v):
    return ludwig.point(u,v)[:2]


stadt.reserve(*platz(0,.5),6.4,8.6,LUDWIG[2])


group('17  •  Ludwigsplatz und Vorstadt')
zeile('Vorstadt • Häuser am Ufer',171,[ort(11.7,14.4),ort(41.,14.4)],w=(1.9,2.7),l=(2.2,2.6),n=(2,3,3),s=(.5,.55),
      putz=('Putz weiß','Putz creme','Schlossweiß','Putz grau','Putz gelb','Putz rosa'),dach=grau+('Ziegel alt',),arten=('mansarde','mansarde','sattel','giebel'))
p = city_parts()
lt = LUDWIG[2]
for u,v,a,w in ((-4.7,-2.6,1,2.9),(-4.7,.9,1,2.9),(-4.7,4.4,1,2.9),(4.7,-2.6,-1,2.9),(4.7,.9,-1,2.9),(4.7,4.4,-1,2.9),(-3.,7.6,0,2.7),(3.,7.6,0,2.7)):
    x, d = platz(u,v)
    stadt.reserve(x,d,w*lk+.3,2.3,lt+a*pi/2)
    haus(Bau(p,x,d,stadt.ground(x,d)-.05,lt+a*pi/2,lk),0,0,0,w,1.9,2,0.,s=.56,wall=wuerfel.choice(('Schlossweiß','Putz weiß','Schlossweiß','Putz grau')),dach=wuerfel.choice(grau),
         rahmen='Schlossgrau',art='mansarde',detail=1,gauben=3,kamine=2)
bd.veil(p,.1)
p.draw('Palais am Ludwigsplatz',0,0,0)
# The street from the river to its front, with two rows of limes. In the city it starts at the next bridge.
ACHSE = (8.35,15.4), platz(0,-3.6)


def achse(o, t):
    """A point t of the way along the street and o metres to the right of its middle."""
    (x,d), (u,v) = ACHSE
    l = hypot(u-x,v-d)
    return x+(u-x)*t+o*(v-d)/l, d+(v-d)*t-o*(u-x)/l


def abseits(x, d):
    """Distance from the middle of this street."""
    (a,b), (u,v) = ACHSE
    l = hypot(u-a,v-b)
    return abs((x-a)*(v-b)-(d-b)*(u-a))/l if d < v else 9.


def strasse(i, j):
    x, d = achse((-2.15,-1.2,-1.1,1.1,1.2,2.15)[i],j/30)
    return xyz(x,d,stadt.ground(x,d)+(.012 if i in (2,3) else .03))


ob = grid_mesh('Road bed',5,30,strasse,'Kies')
for m in ('Sandstein hell','Marktpflaster'):
    ob.data.materials.append(material(m))
for face in ob.data.polygons:
    face.material_index = (0,1,2,1,0)[face.index//30]
stadt.reserve(*achse(0,.5),4.7,hypot(ACHSE[1][0]-ACHSE[0][0],ACHSE[1][1]-ACHSE[0][1]),atan2(ACHSE[0][0]-ACHSE[1][0],ACHSE[1][1]-ACHSE[0][1]))


def landtag(q):
    """The former casino of 1866 in its park, the seat of the state parliament."""
    w, l, h = 4.8, 2.3, 1.5
    for b,t,o in ((w,l,0.),(1.7,l+.3,.004)):
        q.block(0,0,(h-.8)/2+o,b,t,h+.8,'Putz creme')
        q.block(0,0,h+.02+o,b+.18,t+.18,.09,'Sandstein hell')
        q.block(0,0,.76+o,b+.08,t+.08,.05,'Sandstein hell')
    walmdach(q,w,l,h+.07,.55,'Schiefer')
    giebel = [(-.96,-1.3,h+.07),(.96,-1.3,h+.07),(0.,-1.3,h+.5)]
    q.face(giebel,'Putz creme')
    platte(q,[(-1.04,-1.4,h+.05),(0.,-1.4,h+.52),(-1.04,0.,h+.05),(0.,0.,h+.52)],'Schiefer',.04)
    platte(q,[(0.,-1.4,h+.52),(1.04,-1.4,h+.05),(0.,0.,h+.52),(1.04,0.,h+.05)],'Schiefer',.04)
    for i in range(9):
        u, y = (i-4)*.5, -1.3 if 3 <= i <= 5 else -1.15
        arch(q,u,y-.012,.08,.32,.6,.16,'Sandstein hell',8)
        arch(q,u,y-.024,.08,.24,.53,.12,wuerfel.choice(('cool','smoke','honey')),8)
        fenster(q,u,y,.86,.22,.42,'Sandstein hell',None,2)
    f = Bau(q,0,0,0,pi/2)
    for i in range(4):
        fenster(f,(i-1.5)*.52,-w/2,.86,.22,.42,'Sandstein hell',None,2)
        fenster(f,(i-1.5)*.52,-w/2,.12,.22,.46,'Sandstein hell',None,2)
    for u in (-1.5,1.5):
        schornstein(q,u,.2,h,h+.95,.16,'Putz creme')


LANDTAG = -14.9, 9.9, .16
p = city_parts()
landtag(Bau(p,*LANDTAG[:2],berg(*LANDTAG[:2])-.03,LANDTAG[2]))
p.draw('Landtag',0,0,0)
plots.reserve(*LANDTAG[:2],5.6,3.4,LANDTAG[2],fixed=True)
zeile('Schlossplatz • Stengelhäuser',173,[(-30.6,19.8),(-10.6,23.)],w=(2.5,3.2),l=(2.2,2.5),n=(2,3,3),s=(.54,.58),putz=barock,dach=grau,arten=('mansarde','mansarde','sattel'),gaps=.2)
fried = bd.church(4.4,1,wall='cream',trim='sandstone',roof='slate',cap='slate',head='onion',slim=.95)
stadt.put(fried,*stadt.spot(12.3,.4465),.5,flood=.25,haze=.12,name='Friedenskirche')
jakob = bd.church(8.2,1,wall='sandstone',trim='stone',roof='slate',cap='slate',head='spire')
stadt.put(jakob,*stadt.spot(-12.4,.4385),.7,flood=.25,haze=.16,scale=.8,name='Sankt Jakob')
rathaus = bd.tower(4.6,.95,wall='cream',trim='sandstone',head='onion',cap='slate',storeys=3)
stadt.put(rathaus,.9,30.5,.2,haze=.05,flood=.25,name='Altes Rathaus',scale=.95)


def frei(x, d):
    """Where the far town may stand: behind the riverside row and clear of the palace rock."""
    return lage(x,d)[1] > 18.2 and not (x < 1.4 and d < 31.4) and abseits(x,d) > 2.


def viertel(x, d):
    hang = stadt.ground(x,d)-stadt.base(d)
    if hang > .7:
        return 'copse' if stadt.rng.random() < (.62 if hang > 1.6 else .34) else 'villas'
    if d < 44.:
        return 'old'
    return stadt.rng.choices(('quarter','old','villas','park'),(5,2,2,1))[0]


group('18  •  St. Johann')
platzrand = dict(w=(2.,2.7),l=(2.4,2.8),lokale=.75,n=(3,3,4))
zeile('Markt • Häuser zum Fluss',181,[(-5.5,-30.6),(2.7,-27.4)],arten=('giebel','mansarde','sattel','giebel'),**platzrand)
zeile('Markt • linke Seite',182,[(-10.3,-54.),(-6.,-31.7)],**platzrand)
zeile('Markt • rechte Seite',183,[(6.1,-28.),(10.4,-54.)],**platzrand)
# The river side: a lower row, with the street to the bridge between its two halves.
zeile('Saarstraße • links',184,[ort(-37.,-20.4),ort(-8.4,-20.4)],w=(1.9,2.6),l=(2.1,2.4),n=(2,3,3),s=(.52,.56))
zeile('Saarstraße • rechts',185,[ort(-5.4,-20.4),ort(16.,-20.4)],w=(1.9,2.6),l=(2.1,2.4),n=(3,3,2),s=(.52,.56))
hinten = (-27.,-33.4,-39.8,-46.2,-52.6,-59.)
for k,t in enumerate(hinten):
    zeile(f'Sankt Johann • Reihe {k+1} links',190+k,[ort(-46.,t),ort(-20.,t)],w=(2.,2.8),l=(2.1,2.5),n=(3,3,4),detail=2 if t < -30 else 1,where=lambda x,d: x < -8.6)
    zeile(f'Sankt Johann • Reihe {k+1} rechts',200+k,[ort(-16.,t),ort(12.,t)],w=(2.,2.8),l=(2.1,2.5),n=(3,3,4),detail=2 if t < -30 else 1,where=lambda x,d: x > 8.6)


def markt(x, d):
    return -5.7-.2*(-30.5-d) < x < 5.8+.17*(-27.5-d) and d < -29.5


def gasse(x, d):
    """The street from the market to the bridge."""
    return -30. < d < -8. and abs(x-(4.5+.203*(d+28.))) < 1.1


for face in bpy.data.objects['Road bed'].data.polygons:
    i, j = divmod(face.index,58)
    s, t = -49.4+1.2*i, -76.+(76.+NAH)*(j+.5)/58
    x, d = ort(s,t)
    if any(front+2.5 < t < front+4.6 for front in hinten) and not -9. < x < 9.:
        face.material_index = 1


def brunnen(q):
    """The market fountain of 1759: an obelisk over a basin with eight sides and an iron railing."""
    for r,h in ((1.5,.06),(1.3,.12)):
        lathe(q,0,0,[(-.05,r),(h,r)],'Sandstein',8,pi/8)
    lathe(q,0,0,[(.12,1.),(.17,1.04),(.23,.98),(.46,.96),(.52,1.05),(.58,1.05),(.58,.9),(.46,.88)],'Sandstein hell',8,pi/8)
    q.add([(.89*cos((k+.5)*pi/4),.89*sin((k+.5)*pi/4),.5) for k in range(8)],[tuple(range(8))],'Glas hell')
    for z,w,h in ((.42,.78,.3),(.6,.66,.14),(.93,.52,.56),(1.24,.64,.07),(1.3,.56,.06)):
        q.block(0,0,z,w,w,h,'Sandstein hell')
    for k in range(4):
        f = Bau(q,0,0,0,k*pi/2)
        quad(f,0,-.268,.74,.34,.4,'Sandstein')
        ball_ = [(.085*cos(a),-.285,.95+.1*sin(a)) for a in (i*pi/5 for i in range(10))]
        f.add(ball_,[tuple(range(10))],'bronze')
        f.tube((0,-.27,.9),(0,-.4,.87),.022,'bronze',n=6)
        lathe(f,-.24,-.24,[(1.32,.05),(1.38,.07),(1.44,.05),(1.5,.02)],'Sandstein hell',8)
    rings(q,[[(u*w,v*w,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((1.32,.23),(1.42,.23),(1.46,.19),(3.,.105),(3.13,.012))],'Sandstein')
    for z,w in ((1.86,.176),(2.34,.146),(2.8,.121)):
        q.block(0,0,z,2*w+.05,2*w+.05,.035,'Sandstein hell')
    lathe(q,0,0,[(3.1,.02),(3.16,.03),(3.2,.075),(3.26,.09),(3.32,.075),(3.36,.02)],'Gold',10)
    for k in range(8):
        a = (k+.5)*pi/4
        q.tube((0,0,3.29),(.17*cos(a),0,3.29+.17*sin(a)),.012,'Gold',n=4,tip=.002)
    # The railing stands on the second step.
    for k in range(8):
        a, b = (k+.5)*pi/4, (k+1.5)*pi/4
        p0, p1 = (1.2*cos(a),1.2*sin(a)), (1.2*cos(b),1.2*sin(b))
        q.vertical(*p0,.12,.62,.022,'Schmiedeeisen',n=6)
        lathe(q,*p0,[(.6,.02),(.64,.04),(.69,.012)],'Gold',6)
        for z in (.24,.54):
            q.tube((*p0,z),(*p1,z),.011,'Schmiedeeisen',n=4)
        for i in range(1,8):
            u, v = p0[0]+(p1[0]-p0[0])*i/8, p0[1]+(p1[1]-p0[1])*i/8
            q.tube((u,v,.24),(u,v,.6 if i%2 else .56),.007,'Schmiedeeisen',n=3)


BRUNNEN = .2, -39.5
p = city_parts()
brunnen(Bau(p,*BRUNNEN,boden(*BRUNNEN),.2,1.08))
p.draw('Marktbrunnen',0,0,0)
plots.reserve(*BRUNNEN,3.6,3.6,0.,fixed=True)


def schirm(p, x, d, z, r, m, turn):
    """A parasol over a table with four chairs."""
    q = Bau(p,x,d,z,turn)
    q.vertical(0,0,0,.56,.012,'joinery',n=5)
    rand, oben = [(r*cos(k*pi/4),r*sin(k*pi/4),.45) for k in range(8)], (0.,0.,.62)
    for k in range(8):
        q.face([rand[k],rand[(k+1)%8],oben],m)
        q.face([rand[(k+1)%8],rand[k],(0.,0.,.6)],m)
        a, b = rand[k], rand[(k+1)%8]
        q.face([(*a[:2],.415),(*b[:2],.415),b,a],m)
    lathe(q,0,0,[(.15,.1),(.165,.1)],'joinery',8)
    for k in range(4):
        a = k*pi/2+.5
        u, v = .19*cos(a), .19*sin(a)
        q.block(u,v,.09,.075,.075,.012,'Holz')
        q.block(u*1.2,v*1.2,.14,.07,.03,.09,'Holz')


p, tuch = city_parts(), Random(7)
runde = []
cafes = [((-4.9,-33.6),(-.2,-31.7),2,'Tuch creme'),((.9,-31.3),(3.1,-30.5),2,'Tuch rot'),((-8.7,-50.6),(-7.6,-44.8),2,'Tuch grün'),((-7.4,-42.6),(-6.4,-36.6),2,'Tuch creme'),
         ((8.2,-51.),(7.3,-45.4),2,'Tuch rot'),((6.8,-42.4),(5.9,-35.6),2,'Tuch gelb'),((-4.8,-53.6),(-1.4,-53.2),2,'Tuch creme'),((3.,-53.4),(5.8,-54.),2,'Tuch blau'),((-.6,-56.6),(2.6,-56.8),2,'Tuch rot')]
for (x0,d0),(x1,d1),reihen,m in cafes:
    lang = hypot(x1-x0,d1-d0)
    n = max(2,round(lang/.92))
    e, f = (x1-x0)/lang, (d1-d0)/lang
    hin = -1. if x0 < -5. or d0 > -32. else 1.
    for i in range(n):
        for j in range(reihen):
            o = .85*j*(1. if hin < 0 else -1.)
            x = x0+(x1-x0)*(i+.5*(j%2)*.9)/(n-1)+f*o+tuch.uniform(-.05,.05)
            d = d0+(d1-d0)*(i+.5*(j%2)*.9)/(n-1)-e*o*(1. if abs(e) > .7 else 1.)+tuch.uniform(-.05,.05)
            if plots.fits(x,d,.5,.5):
                schirm(p,x,d,boden(x,d),tuch.uniform(.33,.39),m if tuch.random() < .85 else 'Tuch creme',tuch.uniform(0,1.5))
                plots.reserve(x,d,.6,.6,fixed=True)
                runde.append((x,d))
# Three flower stalls beside the fountain.
for x,d,a,m in ((-3.3,-43.6,.3,'Tuch grün'),(-3.9,-46.1,.35,'Tuch creme'),(4.,-45.,-.4,'Tuch rot')):
    q = Bau(p,x,d,boden(x,d),a)
    q.block(0,.1,.13,1.1,.5,.26,'Holz')
    for u in (-.55,.55):
        for v in (-.24,.44):
            q.vertical(u,v,0,.62,.014,'joinery',n=5)
    platte(q,[(-.68,-.42,.55),(.68,-.42,.55),(-.68,.55,.78),(.68,.55,.78)],m,.025)
    for i in range(7):
        kisten.append((q.point(-.48+.16*i,.1-.12*(i%2),.27),a,.14))
    plots.reserve(x,d,1.4,1.2,a,fixed=True)
p.draw('Markt • Schirme',0,0,0)


group('19  •  Staatstheater')


def theater(q):
    """The neoclassical theatre of 1938 with a round portico."""
    m, hell = 'Theaterstein', 'Sandstein hell'
    q.block(0,3.4,1.,5.,5.6,3.2,m)
    q.block(0,3.4,2.62,5.16,5.76,.1,hell)
    q.block(0,3.4,2.74,4.86,5.46,.16,m)
    q.block(0,6.1,2.1,3.7,3.6,4.8,m)
    q.block(0,6.1,4.53,3.84,3.74,.1,hell)
    for k,l,half in ((1,3.6,1.85),(3,3.6,1.85),(0,3.7,1.8),(2,3.7,1.8)):
        f = Bau(q,0,6.1,0,k*pi/2)
        for i in range(4):
            u = (i-1.5)*.82
            f.block(u-.41,-half-.02,3.6,.1,.07,1.5,hell)
            quad(f,u,-half-.012,3.02,.56,1.1,hell)
            quad(f,u,-half-.024,3.08,.44,.98,'Putz grau')
        f.block(1.64,-half-.02,3.6,.1,.07,1.5,hell)
        f.block(0,-half-.03,2.84,l+.02,.1,.07,hell)
    walmdach(Bau(q,0,6.1,0),3.7,3.6,4.58,.42,'Kupfer',first='Kupfer')
    walmdach(Bau(q,0,2.3,0),4.4,3.,2.82,.4,'Kupfer',first='Kupfer')
    for k in (0,1,3):
        f = Bau(q,0,3.4,0,k*pi/2)
        half, l = (2.8,5.) if k == 0 else (2.5,5.6)
        for i in range(7 if k else 2):
            u = ((i+.5)/7-.5)*l if k else (-2.1,2.1)[i]
            f.block(u-.3,-half-.02,1.2,.12,.08,2.7,hell) if k else None
            quad(f,u,-half-.012,.62,.36,1.36,hell)
            quad(f,u,-half-.024,.68,.26,1.24,wuerfel.choice(('smoke','cool','honey')))
            quad(f,u+.01,-half-.034,.68,.02,1.24,'joinery')
            quad(f,u,-half-.034,1.3,.26,.02,'joinery')
        quad(f,0,-half-.008,0.,l,.3,'Sandstein')
    # The portico: a half round of steps, ten columns, an entablature and a glowing foyer behind.
    r = 2.15
    for i,(o,z) in enumerate(((.5,.05),(.34,.11),(.18,.17))):
        q.add([((r+o)*cos(a),.62+(r+o)*sin(a),h) for h in (-.2,z) for a in (pi+k*pi/20 for k in range(21))],
              [tuple(range(21,42))]+[(k,k+1,k+22,k+21) for k in range(20)],hell)
    for k in range(10):
        a = pi+(k+.5)*pi/10
        u, v = r*cos(a), .62+r*sin(a)
        lathe(q,u,v,[(.17,.17),(.23,.17),(.25,.135),(1.95,.112),(1.98,.15),(2.04,.17)],hell,12)
    for z,h,o,mat in ((2.13,.18,.13,m),(2.32,.2,.08,m),(2.46,.08,.26,hell),(2.62,.24,.1,m),(2.77,.06,.18,hell)):
        ring = [((r+o)*cos(a),.62+(r+o)*sin(a)) for a in (pi+k*pi/24 for k in range(25))]
        q.add([(*c,z+e*h/2) for e in (-1,1) for c in ring],[tuple(range(25,50)),tuple(range(24,-1,-1))]+[(k,k+1,k+26,k+25) for k in range(24)],mat)
    for i in range(5):
        u = (i-2)*.66
        quad(q,u,.585,.2,.44,1.62,hell)
        quad(q,u,.572,.22,.34,1.5,'Festsaal' if i%2 == 0 else 'honey')
        quad(q,u+.006,.562,.22,.02,1.5,'joinery')


THEATER = ort(-22.6,-11.6)
p = city_parts()
haus_t = Bau(p,*THEATER,boden(*THEATER),pi/2+FLUSS,.92)
theater(haus_t)
p.draw('Staatstheater',0,0,0)
plots.reserve(*haus_t.point(0,3.2)[:2],6.4,11.4,pi/2+FLUSS,fixed=True)


group('20  •  Berliner Promenade')


def block(q, w, l, n, *, wall='Beton hell', s=.5, balkon=True):
    """A flat-roofed post-war block with long balconies."""
    h = n*s+.12
    q.block(0,0,(h-.8)/2,w,l,h+.8,wall)
    q.block(0,0,h+.03,w+.16,l+.16,.09,'Beton')
    q.block(0,0,h+.085,w-.1,l-.1,.03,'Kies')
    q.block(.18*w,.05*l,h+.22,.24*w,.42*l,.34,wall)
    q.block(-.26*w,-.1*l,h+.15,.12*w,.2*l,.14,'Stahl')
    for k,f,span,y in seiten(q,w,l):
        m = max(2,round(span/.62))
        for j in range(n):
            for i in range(m):
                u = ((i+.5)/m-.5)*span*.97
                if j == 0:
                    quad(f,u,y-.012,.04,.5,s-.12,wuerfel.choice(('honey','smoke','amber','cool')))
                else:
                    quad(f,u-.06,y-.012,j*s+.12,.3,s-.16,wuerfel.choice(('cool','smoke','cool','curtain','honey','cool')))
                    quad(f,u+.17,y-.012,j*s+.12,.1,s-.16,'joinery')
            if j and balkon and k in (0,2):
                f.block(0,y-.16,j*s+.06,.97*span,.32,.05,'Beton')
                f.block(0,y-.31,j*s+.2,.97*span,.025,.2,wuerfel.choice(('Glas hell','Beton hell','Glas hell')))
                for i in range(m//2+1):
                    f.block((i/(m//2)-.5)*span*.965,y-.16,j*s+.29,.03,.3,.42,wall)
        if k == 0:
            f.block(0,y-.24,s+.02,span,.5,.05,wuerfel.choice(('Tuch creme','Beton','Tuch rot')))
    return h


p = city_parts()
for s,t,w,l,n,m in ((7.6,-14.,5.4,2.3,4,'Beton hell'),(14.4,-14.2,6.2,2.4,5,'Putz grau'),(21.6,-14.,5.2,2.4,4,'Putz creme')):
    x, d = ort(s,t)
    if plots.fits(x,d,w,l,FLUSS):
        block(Bau(p,x,d,boden(x,d),FLUSS),w,l,n,wall=m)
        plots.reserve(x,d,w,l,FLUSS,fixed=True)
p.draw('Berliner Promenade',0,0,0)
# The promenade deck hangs over the river bank on slender piers.
p = city_parts()
band(p,4.4,30.,[(-10.4,.3),(-6.6,.3),(-6.6,.19),(-10.4,.19)],'Beton hell',2.)
band(p,4.4,30.,[(-6.72,.3),(-6.72,.36),(-6.6,.36),(-6.6,.3)],'Beton',2.)
f = Bau(p,*ort(4.4,-8.5),0.,FLUSS-pi/2)
quad(f,0,0,-.25,3.8,.55,'Beton hell')
for i in range(20):
    x, d = ort(4.6+1.3*i,-6.66)
    p.vertical(x,d,.3,.62,.012,'Stahl',n=4)
    x, d = ort(5.+1.3*i,-6.95)
    p.vertical(x,d,-2.2,.2,.05,'Beton',n=6)
for z in (.44,.53,.62):
    band(p,4.6,29.3,[(-6.672,z-.008),(-6.672,z+.008),(-6.648,z+.008),(-6.648,z-.008)],'Stahl',2.)
p.draw('Promenadendeck',0,0,0)


group('21  •  Biergarten')
p = city_parts()
for i in range(24):
    s, t = -19.4+1.35*(i%12)+.4*(i//12), (-10.9,-12.7)[i//12]
    x, d = ort(s,t)
    if not plots.fits(x,d,.9,.7,FLUSS):
        continue
    q = Bau(p,x,d,boden(x,d),FLUSS+(.0 if i%3 else .12))
    q.block(0,0,.16,.72,.17,.018,'Holz')
    for o in (-.18,.18):
        q.block(0,o,.095,.72,.075,.016,'Holz')
        for u in (-.28,.28):
            q.block(u,o,.045,.02,.05,.09,'Stahl')
    for u in (-.28,.28):
        q.block(u,0,.08,.025,.12,.15,'Stahl')
q = Bau(p,*ort(-5.6,-11.2),boden(*ort(-5.6,-11.2)),FLUSS+pi/2)
q.block(0,0,.32,1.7,1.1,.9,'Putz creme')
quad(q,0,-.562,.24,1.4,.36,'Festsaal')
q.block(0,-.66,.2,1.6,.2,.05,'Holz')
satteldach(q,1.7,1.1,.77,.42,'Schiefer','Putz creme',o=.24,first='Schiefer dunkel')
plots.reserve(*ort(-5.6,-11.2),1.8,2.2,FLUSS+pi/2,fixed=True)
# A string of lamps between the chestnuts, and the railing on the quay.
for s0,t0,s1,t1 in ((-19.6,-11.8,-13.4,-11.8),(-13.4,-11.8,-7.2,-11.8),(-19.6,-9.9,-13.4,-9.9),(-13.4,-9.9,-7.2,-9.9)):
    last = None
    for i in range(13):
        k = i/12
        x, d = ort(s0+(s1-s0)*k,t0+(t1-t0)*k)
        z = .86-.8*k*(1-k)
        if last:
            p.tube(last,(x,d,z),.006,'Schmiedeeisen',n=3)
        last = (x,d,z)
        lathe(p,x,d,[(z-.05,.006),(z-.03,.024),(z-.005,.006)],'Leuchte',6)
for i in range(70):
    s = -31.+.5*i
    x, d = ort(s,-7.32)
    p.vertical(x,d,-.25,.02,.011,'Schmiedeeisen',n=4)
for z in (-.1,.02):
    band(p,-31.,3.5,[(-7.332,z-.008),(-7.332,z+.008),(-7.308,z+.008),(-7.308,z-.008)],'Schmiedeeisen',2.)
p.draw('Biergarten',0,0,0)


group('22  •  Schiffe und Boote')


def rumpf(q, stationen, m, deck=None):
    """A hull lofted from the bow: (u, half beam, height of the keel, height of the rail)."""
    ringe = [[(u,b,o),(u,-b,o),(u,-.82*b,k),(u,.82*b,k)] for u,b,k,o in stationen]
    for r,s in zip(ringe,ringe[1:]):
        for i in (1,3) if deck else (0,1,3):
            q.face([s[i],s[(i+1)%4],r[(i+1)%4],r[i]],m)
        if deck:
            (u,b,_,o), (v,c,_,h) = [next(e for e in stationen if e[0] == g[0][0]) for g in (r,s)]
            q.face([(v,.92*c,h-.05),(v,-.92*c,h-.05),(u,-.92*b,o-.05),(u,.92*b,o-.05)],deck)
            for k in (-1,1):
                rail = [(u,k*b,o),(u,k*.92*b,o),(v,k*.92*c,h),(v,k*c,h)]
                q.face(rail if k < 0 else rail[::-1],m)
                inner = [(u,k*.92*b,o),(u,k*.92*b,o-.05),(v,k*.92*c,h-.05),(v,k*.92*c,h)]
                q.face(inner if k < 0 else inner[::-1],m)
    q.face(ringe[-1][::-1],m)


def ausflugsschiff(q, L=6.):
    """A white tour boat with a glazed saloon and an open deck above."""
    rumpf(q,[(L/2,.04,.02,.36),(.43*L,.3,-.12,.32),(.34*L,.5,-.12,.29),(.15*L,.58,-.12,.27),(-.38*L,.58,-.12,.27),(-.47*L,.5,-.12,.29),(-.5*L,.42,-.08,.3)],'Bootsweiß','Holz')
    band_ = [(.34*L,.502),(.15*L,.582),(-.38*L,.582),(-.47*L,.502)]
    for (a,b),(c,e) in zip(band_,band_[1:]):
        for k in (-1,1):
            strip = [(c,k*(e+.004),.12),(a,k*(b+.004),.12),(a,k*(b+.004),.18),(c,k*(e+.004),.18)]
            q.face(strip if k < 0 else strip[::-1],'Laden blau')
    q.block(-.06*L,0,.42,.66*L,.94,.4,'Bootsweiß')
    for k in (-1,1):
        f = Bau(q,-.06*L,0,0,0 if k < 0 else pi)
        n = 13
        for i in range(n):
            quad(f,((i+.5)/n-.5)*.64*L,-.482,.35,.64*L/n-.05,.2,('honey','cool','honey','amber')[i%4])
    f = Bau(q,.27*L,0,0,pi/2)
    for u in (-.24,.24):
        quad(f,u,-.012,.36,.38,.19,'cool')
    q.block(-.06*L,0,.635,.69*L,1.02,.04,'Bootsweiß')
    q.block(.2*L,0,.78,.09*L,.6,.26,'Bootsweiß')
    f = Bau(q,.245*L,0,0,pi/2)
    quad(f,0,-.012,.76,.5,.12,'cool')
    q.block(.195*L,0,.925,.12*L,.7,.03,'Laden blau')
    for k in (-1,1):
        for i in range(12):
            q.vertical(-.39*L+.047*L*i,k*.49,.65,.8,.008,'Stahl',n=4)
        for z in (.73,.8):
            q.tube((-.39*L,k*.49,z),(.13*L,k*.49,z),.008,'Stahl',n=4)
        for i in range(6):
            q.block(-.33*L+.075*L*i,k*.24,.72,.05,.34,.05,'Holz')
    # Sun canvas over the after deck.
    for u in (-.36*L,-.12*L):
        for k in (-1,1):
            q.vertical(u,k*.42,.65,1.,.01,'Stahl',n=4)
    platte(q,[(-.39*L,-.5,.98),(-.09*L,-.5,.98),(-.39*L,0,1.07),(-.09*L,0,1.07)],'Tuch creme',.016)
    platte(q,[(-.39*L,0,1.07),(-.09*L,0,1.07),(-.39*L,.5,.98),(-.09*L,.5,.98)],'Tuch creme',.016)
    q.vertical(-.49*L,0,.28,.72,.01,'joinery',n=5)
    for i,m in enumerate(('1e2024','b3282d','e0ad3f')):
        tuch = [(-.49*L,0,.7-.06*i),(-.55*L,.05,.69-.06*i),(-.55*L,.05,.63-.06*i),(-.49*L,0,.64-.06*i)]
        q.face(tuch,m)
        q.face(tuch[::-1],m)


def achter(q, farbe, L=3.5):
    """A rowing eight with its cox. The blades are in the water."""
    rumpf(q,[(L/2,.012,0.,.07),(.36*L,.05,-.03,.06),(.1*L,.075,-.03,.055),(-.3*L,.07,-.03,.055),(-.42*L,.045,-.03,.06),(-.5*L,.012,0.,.065)],farbe)
    for i in range(9):
        u = .33*L-.083*L*i
        lathe(q,u,0,[(.05,.036),(.17,.046),(.2,.022)],'Bootsweiß' if i < 8 else 'Tuch rot',6)
        lathe(q,u,0,[(.19,.018),(.22,.029),(.26,.01)],'c1845a',6)
        if i == 8:
            break
        k = 1 if i%2 else -1
        q.tube((u-.03,0,.15),(u-.11,k*.08,.1),.013,'c1845a',n=4)
        q.tube((u-.11,k*.05,.1),(u-.2,k*.74,.012),.008,'joinery',n=4)
        tip = [(u-.2,k*.7,.0),(u-.23,k*.84,.0),(u-.19,k*.84,.035),(u-.17,k*.7,.035)]
        q.face(tip,farbe)
        q.face(tip[::-1],farbe)


def schwan(q, g=1.):
    lathe(q,0,0,[(-.01,.03),(.02,.07),(.05,.075),(.08,.045),(.095,.01)],'Schlossweiß',8)
    q.tube((-.03,0,.05),(-.13,0,.09),.04,'Schlossweiß',tip=.008,n=6)
    q.tube((.05,0,.05),(.095,0,.12),.022,'Schlossweiß',tip=.014,n=5)
    q.tube((.095,0,.12),(.08,0,.175),.014,'Schlossweiß',tip=.012,n=5)
    q.tube((.075,0,.18),(.115,0,.172),.017,'Schlossweiß',tip=.01,n=5)
    q.tube((.113,0,.172),(.135,0,.165),.008,'Tuch gelb',tip=.002,n=4)


p = city_parts()
SCHIFF = ort(-8.8,.5)
schiff = Bau(p,*SCHIFF,WASSER,FLUSS+pi+.05)
ausflugsschiff(schiff)
p.draw('Ausflugsschiff',0,0,0)
p = city_parts()
for s,t,a,m in ((-11.9,4.4,.03,'Tuch rot'),(-3.9,5.7,pi-.04,'Tuch gelb'),(9.4,1.4,.05,'Tuch blau')):
    achter(Bau(p,*ort(s,t),WASSER+.02,FLUSS+a),m)
teich = Random(5)
for i in range(11):
    s, t = (teich.uniform(-4.9,-1.3),teich.uniform(-2.9,1.6)) if i < 7 else (teich.uniform(-19.,-3.),teich.uniform(-6.6,-5.2))
    schwan(Bau(p,*ort(s,t),WASSER+.012,teich.uniform(0,2*pi),1.15 if i < 7 else .62))
p.draw('Ruderer und Schwäne',0,0,0)


group('23  •  Autobahn und Wilhelm-Heinrich-Brücke')


def auto(p, x, d, z, turn, farbe, art='wagen'):
    """A small car, or a lorry with a box."""
    q = Bau(p,x,d,z,turn)
    if art == 'lkw':
        q.block(-.12,0,.27,1.05,.34,.36,farbe)
        q.block(.53,0,.2,.22,.32,.3,'Bootsweiß')
        quad(Bau(q,.64,0,0,pi/2),0,-.004,.2,.28,.12,'smoke')
        raeder = (-.48,-.1,.5)
    else:
        q.block(0,0,.105,.76,.3,.12,farbe)
        rings(q,[[(u*a+o,v*b,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a,b,o in ((.165,.25,.135,-.03),(.245,.17,.115,-.04))],'smoke')
        q.block(-.04,0,.25,.34,.225,.014,farbe)
        raeder = (-.24,.24)
    vorn = .645 if art == 'lkw' else .384
    for v in (-.1,.1):
        q.block(vorn,v,.115,.012,.06,.035,'Leuchte')
        q.block(-vorn,v,.12,.012,.06,.03,'Tuch rot')
    for u in raeder:
        for v in (-.145,.145):
            q.tube((u,v-.02,.055),(u,v+.02,.055),.055,'2b2d30',n=8)


verkehr, p = Random(1963), city_parts()
lacke = ('f0eee8','b9bdc2','3a4048','8d2f2a','2f4a6b','d9d6cd','5b6b57','c9a24a')
for t,hin,phase in ((9.05,pi,0.),(9.68,pi,3.1),(10.98,0.,1.4),(11.7,0.,5.)):
    s = -40.+phase
    while s < 44.:
        art = 'lkw' if verkehr.random() < .13 else 'wagen'
        auto(p,*ort(s,t),AUTOBAHN+.006,FLUSS+hin,verkehr.choice(lacke),art)
        s += verkehr.uniform(3.2,8.2)
p.draw('Autobahn • Verkehr',0,0,0)
p = city_parts()
# Masts between the carriageways.
masten = [ort(s,10.33) for s in (-33.,-26.,-19.,-12.,-5.,5.5,12.5,19.5,26.5)]
for x,d in masten:
    q = Bau(p,x,d,AUTOBAHN+.18,FLUSS)
    q.vertical(0,0,0,1.75,.028,'Stahl',.018,n=6)
    for v in (-1,1):
        q.tube((0,0,1.74),(0,v*.5,1.84),.014,'Stahl',n=4)
        q.block(0,v*.55,1.84,.07,.22,.03,'Stahl')
        q.block(0,v*.55,1.82,.05,.18,.012,'Leuchte')
# The next bridge downstream: a flat concrete beam on slender piers.
WHB = 17.8
q = Bau(p,*ort(WHB,-7.6),0.,FLUSS+pi/2)
lang = 20.8
q.block(lang/2,0,.62,lang,1.9,.12,'Beton hell')
q.block(lang/2,0,.47,lang,1.2,.2,'Beton')
q.block(lang/2,0,.69,lang-.02,1.3,.03,'Asphalt')
for u in (4.6,10.9,15.95):
    q.block(u,0,-.8,.34,1.1,2.4,'Beton')
for v in (-.93,.93):
    for i in range(43):
        q.vertical(.2+.486*i,v,.68,.92,.01,'Stahl',n=4)
    for z in (.8,.92):
        q.tube((0,v,z),(lang,v,z),.011,'Stahl',n=4)
for i,(u,v,a) in enumerate(((2.,-.32,0),(5.1,.32,pi),(7.6,-.32,0),(9.8,.32,pi),(12.2,-.32,0),(14.6,.32,pi),(17.4,-.32,0))):
    auto(q,u,v,.707,a,lacke[i])
p.draw('Wilhelm-Heinrich-Brücke',0,0,0)


group('24  •  Horizont')
stadt.fill(kinds=viertel,where=frei,fit=True,walls=('f2ece0','ebe0c8','e6d2ae','dcd8ce','f4e6cc','cfa98c','c9c6bd'),
           roofs=('56616f','67727f','4c5663','8c5344','a4634a','6b5750'),roof=('mansard','gable','hip'),old=('gable','mansard','gabled','gable'),
           floors=None,lit=.3,lamps=0,leafy=1.1,lawn='7f9455',trees=('45612f','5f7a3c','35502f','75894a'))
stadt.stats()
bd.hills('Warndt',[(-31,2.),(-20,2.),(-11,1.5),(-4,1.1),(1,1.45),(5,1.9),(11,2.1),(16,2.6),(22,3.),(31,2.6)],188.,.4195,haze=.4,sky=.1,seed=5,woods=('4a6356','6d8066'))
bd.hills('Spicherer Höhen',[(-31,2.7),(-24,3.2),(-18,3.),(-13.5,2.2),(-9.5,1.2),(-6,.5),(-2,.05),(6,0),(31,0)],150.,.4205,haze=.25,sky=.05,lights=36,seed=9,
         woods=('38533c','62794a'))
halde = bd.mountains('Bergehalde',[(17.9,0),(19.,.7),(20.4,3.45),(21.4,3.48),(23.1,.85),(24.3,0)],142.,.4205,haze=.24,sky=.07,rugged=.16,soft=False,treeline=.5,mist=.1,
                     rock=('8d8078','746a66'),cover=('5b6d4c','7d8456'),seed=21)
# The steel walk on the heap: two leaning towers, joined at the top.
p = city_parts()
def gitter(p, a, b, w, n):
    """A flat lattice girder between two points of the plane d = 0."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    e, f = -(b[1]-a[1])/l*w/2, (b[0]-a[0])/l*w/2
    at = lambda t, k: (a[0]+(b[0]-a[0])*t+k*e,0.,a[1]+(b[1]-a[1])*t+k*f)
    for k in (-1,1):
        p.tube(at(0,k),at(1,k),.03,'Stahl',n=4)
    for i in range(n):
        p.tube(at(i/n,-1 if i%2 else 1),at((i+1)/n,1 if i%2 else -1),.018,'Stahl',n=3)
gitter(p,(-.62,0.),(-.22,1.),.13,6)
gitter(p,(.62,0.),(.4,.88),.13,6)
gitter(p,(-.3,.98),(.46,.84),.13,5)
x, d, z = halde.crest(20.9)
bd.put(p,'Bergehalde • Polygon',x,d-.3,z-.05,.1,haze=.12,paint=True,scale=1.05)


def huette(p):
    """The old ironworks: six blast furnaces with their inclined hoists, hot stoves, gas mains and stacks."""
    for i in range(6):
        x = -4.4+1.6*i
        lathe(p,x,0,[(0,.3),(.5,.34),(.9,.3),(1.5,.2),(1.75,.2),(1.8,.28),(1.95,.28),(2.,.12),(2.35,.09),(2.4,.14),(2.5,.05)],'Rost',9)
        p.tube((x-.16,-.1,2.35),(x+.75,-.4,.15),.07,'5c4a44',n=5)
        for z in (.7,1.2,1.7):
            p.block(x,0,z,.9,.7,.05,'5c4a44')
        for u in (-.4,.4):
            for v in (-.3,.3):
                p.vertical(x+u,v,0,1.75,.03,'5c4a44',n=4)
        p.tube((x,0,2.45),(x+.3,.3,2.7),.05,'Rost',n=5)
    p.tube((-4.4,.3,2.7),(4.2,.3,2.7),.09,'7a5a4c',n=6)
    for i in range(9):
        lathe(p,-3.9+1.02*i,1.1,[(0,.22),(1.7,.22),(1.86,.18),(1.95,.06)],'8f7568',9)
    p.block(-.2,-.75,.24,9.6,.7,.48,'6d5a52')
    for x,h in ((-5.6,3.9),(-2.8,3.5),(1.2,3.7),(5.2,4.2)):
        lathe(p,x,1.6,[(0,.16),(h,.1)],'9c7a68',9)
    lathe(p,6.6,.6,[(0,.85),(1.5,.85),(1.62,.7),(1.7,.1)],'7c6a62',14)


p = city_parts()
huette(p)
GROSS, DREH = 1.4, -.16
x, z = lens.at(14.1,.4115,128.)
bd.put(p,'Völklinger Hütte',x,128.,z,DREH,haze=.2,paint=True,scale=GROSS,flood=.15)


group('25  •  Bäume und Blumen')
crowns = Batch([foliage('Laub '+h,h) for h in ('2f4a2b','42642f','587d38','77963f','97aa4d','24382b','33502f','3d5a3a')])
twigs, wald = city_parts(), Random(45)


def busch(p, r, h, shade, n, leaf=1.):
    """A tuft of leaves around the end of a branch."""
    for j in range(n):
        a, u = 2.4*j+wald.uniform(-.4,.4), wald.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wald.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wald.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wald.uniform(.35,1.05))
            e = q+(out*.3+side*wald.choice((-.42,.42))+up*wald.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wald.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wald.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, z, h, spread=1., shade=(0,1,2,3,4), sprigs=22, n=8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wald.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*wald.uniform(.16,.2)*(18/sprigs)**.36
        busch(xyz(*c),k*spread,k,shade,n)
    span.finish()


def rundbank(p, x, d, z):
    for z0,r0,r1 in ((.1,.3,.42),(.105,.1,.24)):
        rings(p,[[(x+r*cos(a),d+r*sin(a),z+h) for a in (k*pi/6 for k in range(12))] for r,h in ((r1,z0-.02),(r1,z0),(r0,z0))],'Holz' if r1 > .3 else 'Erde',False)
    for k in range(6):
        p.block(x+.36*cos(k*pi/3),d+.36*sin(k*pi/3),z+.04,.03,.03,.09,'Schmiedeeisen')


baenke = city_parts()
kastanie, platane, linde = (5,0,1,2,2), (0,1,2,3,4), (6,1,2,3,3)
for x,d,h in ((-3.7,-36.,2.35),(4.1,-35.4,2.3),(-4.5,-40.6,2.5),(4.9,-41.4,2.45),(-3.,-49.6,2.5),(3.3,-49.4,2.55),(-5.6,-55.6,2.3),(6.8,-56.,2.3),
              (-8.2,-59.2,2.4),(-2.9,-59.8,2.3),(.9,-60.2,2.4),(4.6,-59.6,2.3),(8.4,-59.8,2.4)):
    baum(x,d,boden(x,d),h,1.22,platane,32,9)
    rundbank(baenke,x,d,boden(x,d))
    plots.reserve(x,d,.9,.9,fixed=True)
baenke.draw('Markt • Bänke',0,0,0)
for i in range(7):
    for t,h in ((-10.1,1.72),(-12.3,1.95)):
        x, d = ort(-20.2+2.15*i+.7*(t < -11.),t)
        if plots.fits(x,d,.5,.5):
            baum(x,d,boden(x,d),h*wald.uniform(.92,1.08),1.25,kastanie,24,8)
# Limes on the palace terrace, and between the houses of both banks.
for x,o,h in ((-29.6,1.6,1.8),(-28.4,4.6,2.3),(-27.,1.5,1.9),(-26.2,5.4,2.4),(-24.4,1.3,1.7),(-23.4,4.2,2.2),(-22.2,1.4,1.9),(-21.4,6.4,2.5),(-20.3,1.7,2.),(-19.6,4.6,2.4),(-18.6,1.2,1.7),(-18.9,8.6,2.3),(-12.2,1.3,1.6),(-11.6,3.4,2.),
              (-10.9,6.4,2.3),(-10.3,1.4,1.6),(-10.2,4.4,1.9),(-10.7,9.4,2.3),(-16.8,8.2,2.2),(-14.2,8.8,2.4),(-12.4,8.4,2.2)):
    d = felskante(x)+o
    if plots.fits(x,d,.6,.6):
        baum(x,d,berg(x,d),h,1.12,linde,22,8)
for x,d in ((-.15,16.6),(.1,19.4),(-.2,22.6),(-9.9,20.6),(-10.3,24.),(5.9,20.9),(2.9,22.2)):
    z = KIRCHE[2] if x > 2. else HOCH
    baum(x,d,z,wald.uniform(1.3,1.7),1.,linde,20,8)
for i in range(9):
    for o in (-1.65,1.65):
        x, d = achse(o,.1+.095*i)
        baum(x,d,stadt.ground(x,d),1.25*stadt.size(d)*wald.uniform(.9,1.08),1.,linde,15,7)
for i in range(15):
    x, d = ort(12.2+2.05*i,13.05)
    baum(x,d,TIEF,wald.uniform(1.05,1.3),1.1,platane,16,7)
for x,d in [ort(s,t) for s,t in ((-33.4,-13.6),(-20.6,-15.),(-20.4,-8.8),(-36.,-9.5),(-34.,-7.9),(3.6,-12.6),(-2.6,-13.6),(-3.2,-17.),(5.6,-17.4),(11.2,-17.5),(17.8,-17.3))]:
    baum(x,d,boden(x,d),wald.uniform(1.5,2.),1.1,wald.choice((linde,kastanie)),22,8)
gesetzt = 0
for _ in range(500):
    x, d = wald.uniform(-22.,22.), wald.uniform(-56.,-20.)
    if gesetzt < 34 and not markt(x,d) and not gasse(x,d) and abs(x) < lens.reach(d)+.6 and plots.fits(x,d,1.05,1.05):
        plots.reserve(x,d,1.6,1.6,fixed=True)
        baum(x,d,boden(x,d),wald.uniform(1.2,1.9),1.05,wald.choice((linde,platane,kastanie)),19,8)
        gesetzt += 1
# Bushes in the clefts of the rock.
for _ in range(110):
    i, k = wald.randrange(4,SPALTEN-3), wald.uniform(.1,1.)
    x, d, t = kante[i]
    z = AUTOBAHN+k*(felshoehe(x,d)-AUTOBAHN)
    o = .42*(1-k)**1.3+.12
    span = TreeSpan(x,d,z,crowns)
    busch(xyz(x+o*sin(t),d-o*cos(t),z),wald.uniform(.14,.3),wald.uniform(.12,.24),(5,0,1,2),7)
    span.finish()
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .3
blumen, strauss = Batch([foliage('Blüte '+h,h) for h in ('c8344a','e2657c','f3e6ea','dd8a34','4f7a3a','62883f','8a5aa6')]), Random(4)


def blueten(x, d, z, r, n, tones):
    for j in range(n):
        a, o = 2.4*j+strauss.uniform(-.5,.5), r*sqrt((j+.5)/n)
        c = xyz(x+o*cos(a),d+o*sin(a),z+strauss.uniform(.01,.05))
        k = strauss.uniform(.024,.042)
        e, f = xyz(cos(a),sin(a),.35)*k, xyz(-sin(a),cos(a),.1)*k
        blumen.face([c-e,c-f*.8,c+e,c+f*.8],strauss.choice(tones) if j%3 else strauss.choice((4,5)))


for (x,d,z),a,w in kisten:
    tones = strauss.choice(((0,0,1),(1,2),(0,2),(3,0),(6,2)))
    for i in range(3):
        o = (i-1)*.36*w
        blueten(x+o*cos(a),d+o*sin(a),z,.07,9,tones)
for x,d in garten:
    for k in range(16):
        a = k*pi/8
        r = .3*(1+.25*cos(4*a))
        blueten(x+r*cos(a),d+1.25*r*sin(a),HOCH+.05,.1,8,((0,1),(3,2))[k%2])
blumen.flush('Balkone • geraniums')


group('26  •  Menschen')
kleider = ['c65d4c','3f5f86','efe7d8','6f8a5a','d9a441','7a4d6b','2f3d4c','a9c0cf','b98a63','f0c9c0']
leute, gruppen = Random(77), []
for name,(x,d,z),w in (('Fahne am Schloss',palais.point(-4.95,-2.1),.62),('Fahne am Schlossgarten',palais.point(4.5,-1.6),.62),('Fahne am Landtag',(-17.9,7.4,berg(-17.9,7.4)),.55)):
    p = city_parts()
    p.vertical(x,d,z-.05,z+1.72,.018,'joinery',.011,n=6)
    lathe(p,x,d,[(z+1.7,.012),(z+1.74,.03),(z+1.78,.01)],'Gold',6)
    p.draw(name+' • Mast',0,0,0)
    tricolour(name,x+.02,d,z+1.66,w,('22252b','c5322f','e6b33d'),.2)
for _ in range(900):
    x, d = leute.uniform(-9.,9.5), leute.uniform(-56.5,-30.)
    if len(gruppen) < 62 and markt(x,d) and plots.fits(x,d,.5,.5) and all(hypot(x-a,d-b) > .85 for a,b,*_ in gruppen):
        gruppen.append((x,d,boden(x,d),leute.choice((1,2,2,3,4))))
for d in (-27.,-24.2,-21.5,-18.4,-15.6,-12.4,-10.):
    x = 4.5+.203*(d+28.)+leute.uniform(-.5,.5)
    gruppen.append((x,d,boden(x,d),leute.choice((1,2,2,3))))
for i in range(13):
    u = 1.2+1.55*i
    gruppen.append((*bruecke.point(u,leute.uniform(-.4,.4),fahrbahn(u))[:2],fahrbahn(u)+.004,leute.choice((1,2,2,3))))
for i in range(13):
    x, d = ort(-28.+2.3*i+leute.uniform(-.5,.5),leute.uniform(-8.4,-7.8))
    gruppen.append((x,d,boden(x,d),leute.choice((1,2,2))))
for u,v in ((-3.7,-.8),(-2.5,-1.8),(-1.2,-2.4),(1.1,-1.6),(2.55,-1.2),(3.3,-.8)):
    gruppen.append((*front(u,v),HOCH,2))
for x,d in ((.6,13.4),(1.7,13.),(3.4,13.7),(4.6,14.),(7.2,16.2),(10.6,17.2)):
    gruppen.append((x,d,TIEF+.01,2))
for o,t,k in ((-.5,.08,2),(.6,.16,3),(-.2,.27,2),(.7,.4,2),(-.6,.55,2)):
    x, d = achse(o,t)
    gruppen.append((x,d,stadt.ground(x,d)+.014,k))
strollers('Spaziergänger',12,gruppen,kleider,.33)


group('27  •  Licht')


def laterne(p, x, d, z, h=.92, watt=0., tint='ffc27a'):
    """A cast-iron lantern. Only some of them carry a real light."""
    q = Bau(p,x,d,z,0.,h)
    lathe(q,0,0,[(0,.05),(.05,.045),(.07,.022),(.72,.014),(.74,.03)],'Schmiedeeisen',6)
    lathe(q,0,0,[(.75,.045),(.92,.075)],'Leuchte',6)
    lathe(q,0,0,[(.92,.09),(.98,.03),(1.03,.008)],'Schmiedeeisen',6)
    if watt:
        lamp(f'Laterne {x:.1f} {d:.1f}',xyz(x,d,z+1.12*h),watt,.1,tint)


def strahler(name, x, d, z, ziel, watt, size=.3, tint='ffcf92'):
    lamp(name,xyz(x,d,z),watt,size,tint,xyz(*ziel))


p = city_parts()
for x,d,w in ((-2.7,-37.6,26.),(3.3,-37.9,26.),(-3.5,-42.4,0),(3.4,-43.2,26.),(-5.2,-46.8,26.),(5.6,-47.6,26.),(-1.9,-52.,28.),(2.2,-51.4,0),(3.7,-28.6,20.),(6.4,-22.,20.),
              (7.5,-15.6,18.),(-1.6,-33.8,22.),(2.4,-33.2,0)):
    laterne(p,x,d,boden(x,d),1.,w)
for i,u in enumerate((.6,3.3,6.1,9.1,12.2,15.2,17.6)):
    for v in (-1,1):
        x, d, _ = bruecke.point(u,v*(HALB-.05),0.)
        laterne(p,x,d,fahrbahn(u)+.3,.62,11. if v > 0 and i%2 == 0 else 0.)
for i,s in enumerate((-30.,-25.,-19.6,-15.4,-11.2,-7.,-3.)):
    x, d = ort(s,-7.7)
    laterne(p,x,d,boden(x,d),.95,17. if i in (1,3,5) else 0.)
for i in range(7):
    x, d = ort(6.+3.3*i,-7.1)
    laterne(p,x,d,.3,.8,14. if i in (0,2) else 0.)
for o,t,w in ((-1.15,.06,0.),(1.15,.06,14.),(-1.15,.34,13.),(1.15,.34,0.),(-1.15,.62,0.),(1.15,.62,11.)):
    x, d = achse(o,t)
    laterne(p,x,d,stadt.ground(x,d),.85*stadt.size(d),w)
for u,v in ((-3.7,-1.3),(-2.55,-.7),(2.55,-.7),(3.75,-1.2)):
    laterne(p,*front(u,v),HOCH,.62)
for i in range(8):
    x, d = ort(9.4+3.4*i,12.8)
    laterne(p,x,d,TIEF,.8,16. if i in (0,2,4) else 0.)
p.draw('Laternen',0,0,0)
for x,d in masten[2:8:2]:
    lamp('Autobahnmast',xyz(x,d,AUTOBAHN+1.9),30.,.2,'ffb765')
for u,v,ziel,w in ((-3.6,-2.6,(-3.4,0,1.2),20.),(-1.9,-2.7,(-2.,0,1.3),18.),(1.9,-2.7,(2.,0,1.3),18.),(3.6,-2.6,(3.4,0,1.2),20.),(0.,-2.4,(0.,0,2.),12.)):
    strahler('Schloss • Strahler',*palais.point(u,v,.15),palais.point(*ziel),w)
lamp('Schloss • Festsaal',xyz(*palais.point(0,1.,3.75)),7.,.4,'ffc27a')
for u,v,ziel,w in ((0.,-2.2,(0.,1.,1.4),18.),(-2.1,1.6,(-.9,3.4,1.2),16.),(-2.4,5.2,(-1.1,5.15,3.4),22.),(-.7,2.7,(-.74,4.7,3.6),16.)):
    strahler('Schlosskirche • Strahler',*dom.point(u,v,.15 if v < 2.5 or v > 4. else 2.9),dom.point(*ziel),w)
for u,v,ziel,w in ((-1.6,-5.2,(-.4,-2.5,1.6),34.),(1.8,-5.2,(.5,-2.5,1.6),34.),(-3.,-2.6,(-1.6,-1.1,1.4),22.),(3.,-2.6,(1.6,-1.1,1.4),22.),(-1.,1.4,(0.,2.6,4.),13.),(1.2,1.4,(0.,2.6,4.),13.)):
    strahler('Ludwigskirche • Strahler',*ludwig.point(u,v,.2 if v < 0 else 3.),ludwig.point(*ziel),w)
for i in (62,87,107,127,143):
    x, d, t = kante[i]
    strahler('Felsen • Strahler',x+2.1*sin(t),d-2.1*cos(t),AUTOBAHN+.15,(x,d,1.4),34.,.3,'ffbf7d')
for u in (4.2,9.4,14.4):
    strahler('Alte Brücke • Strahler',*bruecke.point(u,-2.8,-.75),bruecke.point(u,-HALB,-.1),22.,.25,'ffc27a')
bx, bd_ = BRUNNEN
for a in (.5,2.7):
    strahler('Brunnen • Strahler',bx+1.35*cos(a-1.6),bd_+1.35*sin(a-1.6),.2,(bx,bd_,1.7),9.,.12)
lamp('Theater • Foyer',xyz(*haus_t.point(0,-.6,1.2)),20.,.4,'ffc27a')
strahler('Theater • Strahler',*haus_t.point(0,-4.2,.2),haus_t.point(0,0,1.6),34.)
for i in range(2,len(runde),max(1,len(runde)//9)):
    x, d = runde[i]
    lamp('Café',xyz(x,d,.42),5.,.12,'ffb56a')
for s in (-17.,-11.):
    lamp('Biergarten • Lampions',xyz(*ort(s,-11.2),.62),15.,.3,'ffb765')
# Street lamps between the rows of houses on both sides of the square.
for s,t in ((-33.,-22.),(-26.,-28.2),(-35.,-34.6),(-39.,-41.),(-9.,-28.2),(3.,-22.),(-4.,-34.6),(-10.,-41.),(-3.,-41.),(-13.6,-47.4)):
    x, d = ort(s,t)
    lamp('Sankt Johann • Laterne',xyz(x,d,boden(x,d)+1.1),26.,.15,'ffbb6e')
