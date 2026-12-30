"""Darmstadt. The Mathildenhöhe, the artists' colony on its low hill, from the south-west.

The view looks to about 40 degrees, north-east. The Wedding Tower turns its broad side with the five lobes to the west and
its narrow side with the sundial to the south, the Russian Chapel its porch to the west. From here both show their fronts, the
evening sun lights them. The golden clock of the tower looks north and stays out of sight. The chapel stands nearer than the
tower and to the right of it, the exhibition hall between them on its terrace, the grove of plane trees west of the hall, the
lily basin west of the chapel. The artists' houses follow the two roads that run round the hill. Haus Olbrich lies on the right,
before the western end of the studio house, so that a phone shows it. Tower and chapel stand 62 m apart instead of 80.

Moved into the picture from the left: the Waldspirale (319 degrees from the tower), Frankfurt (358) and the Großer Feldberg in
the Taunus (339), in their true order. From the right: the Rosenhöhe with its mausoleum and the Oberfeld (85). Straight ahead lie
Kranichstein, the woods of Messel and the first hills of the Spessart.

One metre here is about 5.3 m on the hill. The ground is laid out in metres east (e) and north (n) of the chapel.
"""
from math import atan2, copysign, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, foliage

neigung, richt = 15.5, 4.4
aim_camera(xyz(0.,-focus*cos(radians(neigung)),richt+focus*sin(radians(neigung))),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,1.,richt))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers

lens = bd.Lens()
BLICK = radians(40.)
KX, KD = 5.2, -3.      # the chapel
FLUR = .7              # terrace of the exhibition hall
wahl = Random(1901)


def ort(e, n):
    """From metres east and north of the chapel to the axes of the camera."""
    return KX+cos(BLICK)*e-sin(BLICK)*n, KD+sin(BLICK)*e+cos(BLICK)*n


def lage(x, d):
    """The way back: metres east and north of the chapel."""
    return cos(BLICK)*(x-KX)+sin(BLICK)*(d-KD), cos(BLICK)*(d-KD)-sin(BLICK)*(x-KX)


# --- Materials --------------------------------------------------------------------------------------------------------
group('09  •  Klinker, Putz und Gold')
for name,tone,shade,course in (('Klinker','7c352a','54231c',.085), ('Klinker violett','6d3431','4b2224',.085), ('Klinker hell','b5674a','8d4934',.085),
                               ('Klinker gelb','d59a63','b37848',.075), ('Klinker orange','c67448','9c5232',.075)):
    city_bond(surface(name,tone,.74,texture=(shade,(2.2,2.4,2.8),.012)),course=course)
for name,tone,shade in (('Putz','f3ecdf','dcd2c0'), ('Putz weiß','f8f3e8','e0d8c8'), ('Putz creme','f3e2bd','d9c294'), ('Putz grau','a5a39c','85837e'),
                        ('Kunststein','ddd3c1','bfb29c'), ('Sandstein hell','f4e9d2','dccbaa'), ('Sandstein grau','c4b9a6','9f947f'), ('Beton','cfc6b6','a9a091')):
    surface(name,tone,.8,texture=(shade,(1.6,1.8,2.),.012))
surface('Rasen','80a24a',.92,texture=('5b8036',(1.5,1.6,1.7),.014))
surface('Garten','7a9a49',.92,texture=('4f7032',(2.1,2.3,2.2),.02))
surface('Hecke','4f6f3a',.9,texture=('314f29',(6.,6.5,6.),.05))
surface('Kies','dccbab',.92,texture=('bfa980',(3.2,3.4,3.2),.008))
surface('Asphalt','85817f',.9,texture=('6c6a6d',(1.2,1.3,1.2),.006))
surface('Gehweg','c2b8a9',.88,texture=('a69b8b',(3.,3.2,3.),.006))
city_paving(surface('Platten','d9cfbc',.8,texture=('bdb19b',(2.,2.1,2.),.006)),.62,.42,BLICK)
city_paving(surface('Platten hell','e6decf',.8,texture=('cbc1ae',(2.,2.1,2.),.006)),.7,.7,BLICK)
city_pantiles('Ziegel','c4603f','8d3f2c',rib=.13,course=.075)
city_pantiles('Ziegel dunkel','a04f3a','703528',rib=.13,course=.075)
city_bond(surface('Schiefer','5d6875',.55,.05,('434d59',(2.,2.1,2.4),.01)),course=.09)
surface('Blattgold','ffce4a',.24,.78,('ea9f2c',(3.2,3.4,3.),.006))
surface('Kupfer','7fa593',.5,.25,('587f70',(2.6,2.6,1.4),.01))
surface('Zink','9aa3a9',.5,.3,('7c868d',(2.,2.,2.),.006))
for name,tone,shade in (('Kachel blau','2b5db0','1d4387'), ('Kachel hell','eef3f1','cfdadb'), ('Kachel gold','edb63a','c98d22'), ('Kachel grün','2f8268','1f5e4c'),
                        ('Kachel türkis','55a9ad','37858c'), ('Kachel rot','b8452f','8e3122'), ('Nachtblau','1f3f86','162c62')):
    surface(name,tone,.24,.05,(shade,(7.,7.,7.),.003))
surface('Bronzetür','6a4f36',.42,.45,('46331f',(3.,3.,2.),.01))
surface('Rahmen','f6f1e5',.55)
surface('Rahmen grün','3c6a55',.5)
surface('Rahmen blau','3a659c',.5)
surface('Holz','8d6a48',.7,texture=('674a30',(4.,4.,.6),.01))
surface('Eisen','30353a',.45,.4)
surface('Borke','8f8672',.85,texture=('665d4c',(3.,3.,1.2),.012))
surface('Platanenrinde','b3aa8f',.8,texture=('80795f',(4.,4.,3.),.01))


def beet(name, tones, grid=17.):
    """A bed in flower: small spots of colour among green leaves."""
    mat = surface(name,tones[0],.9)
    g = bd._Graph(mat)
    cells = g.node('TexVoronoi',g.node('NewGeometry').outputs['Position'],None,grid)
    ramp = g.node('ValToRGB',g.node('SeparateColor',cells.outputs['Color']).outputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ramp.color_ramp.elements
    while len(stops) < len(tones):
        stops.new(.5)
    for i,(stop,tone) in enumerate(zip(stops,tones)):
        stop.position, stop.color = i/len(tones), color(tone)
    spot = g.node('MapRange',cells.outputs['Distance'],.2,.5,1.,.3).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(spot,color('4d6c30'),ramp.outputs[0]))


beet('Rosen',('cf4a5e','f0a6b2','fbeee0','d9657a','f3c9c4'))
beet('Lavendel','8a7cc4 a99bd8 7a8f55 9689cf'.split())
beet('Stauden','efb74a fbf0dc e0713c f3d37a c95a3c'.split())


# --- Shapes -----------------------------------------------------------------------------------------------------------
class Riss(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s = cos(turn), sin(turn)

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+w
        return self.into.point(*p) if isinstance(self.into,Riss) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+w) for u,v,w in vs],fs,m)


def netz(p, z=0.):
    """Axes of the hill inside a mesh: u east, v north of the chapel."""
    return Riss(p,KX,KD,z,BLICK)


def quader(f, u0, u1, v0, v1, w0, w1, m):
    f.block((u0+u1)/2,(v0+v1)/2,(w0+w1)/2,abs(u1-u0),abs(v1-v0),abs(w1-w0),m)


def seiten(f, u, v, w=0.):
    """The four sides of a body around (u, v), each with its front towards -v: south, east, north, west."""
    return [Riss(f,u,v,w,k*pi/2) for k in range(4)]


def tonne(f, umriss, y0, y1, m):
    """A vault or roof stretched between y0 and y1 over an outline that runs from right to left."""
    for (a,b),(c,e) in zip(umriss,umriss[1:]):
        f.face([(a,y0,b),(a,y1,b),(c,y1,e),(c,y0,e)],m)


def saum(f, innen, aussen, y, tiefe, m):
    """A raised border between two outlines, with its outer edge."""
    for (a,b),(c,e),(g,h),(i,k) in zip(innen,innen[1:],aussen,aussen[1:]):
        f.face([(a,y,b),(g,y,h),(i,y,k),(c,y,e)],m)
        f.face([(g,y,h),(g,y+tiefe,h),(i,y+tiefe,k),(i,y,k)],m)
        f.face([(a,y+tiefe,b),(a,y,b),(c,y,e),(c,y+tiefe,e)],m)


def platte(f, oben, dicke, m, unten=None):
    """A roof panel: its upper face, counterclockwise from above, and the thickness below it."""
    n = len(oben)
    vs = list(oben)+[(u,v,w-dicke) for u,v,w in oben]
    f.add(vs,[tuple(range(n))],m)
    f.add(vs,[tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],unten or m)


def spiegel(rechts, halb, z, h):
    """A symmetrical outline from its right half, (share of the half width, share of the height)."""
    r = [(halb*a,z+h*b) for a,b in rechts]
    return r+[(-u,w) for u,w in r[-1 if rechts[-1][0] else -2::-1]]


BOGEN = [(cos(i*pi/16),sin(i*pi/16)) for i in range(9)]
KIEL = (1.,0.),(.985,.2),(.9,.41),(.73,.6),(.5,.74),(.28,.83),(.11,.92),(0.,1.05)
WELLE = (1.,0.),(.96,.13),(.85,.27),(.68,.4),(.5,.52),(.35,.65),(.22,.8),(.1,.94),(0.,1.)
GLOCKE = (1.,0.),(1.,.14),(.88,.16),(.85,.32),(.76,.47),(.6,.58),(.46,.64),(.42,.78),(.32,.92),(.16,.99),(0.,1.)


def licht(q=.5):
    """Window glass: lit at night with the chance q."""
    return wahl.choice(('honey','honey','curtain')) if wahl.random() < q else wahl.choice(('cool','cool','smoke'))


def fenster(f, u, y, z, w, h, *, teile=2, rahmen='Rahmen', glas=None, bank='Kunststein', b=.026):
    """A window on the wall at y with frame, bars and sill. No bar at an exact half of the pane."""
    f.face([(u-w/2,y-.008,z),(u+w/2,y-.008,z),(u+w/2,y-.008,z+h),(u-w/2,y-.008,z+h)],glas or licht())
    for a,q in ((-w/2,w),(w/2,w)):
        f.block(u+a,y-.014,z+h/2,b,.034,h+b,rahmen)
    for t in (0.,h):
        f.block(u,y-.014,z+t,w-b,.034,b,rahmen)
    for t in {1:(),2:(.47,),3:(.31,.69),4:(.23,.48,.77)}[teile]:
        f.block(u+(t-.5)*w,y-.012,z+h/2,.6*b,.024,h-b,rahmen)
    if h > .3:
        f.block(u,y-.011,z+.69*h,w-b,.02,.6*b,rahmen)
    if bank:
        f.block(u,y-.028,z-.034,w+.07,.066,.034,bank)


def bogenfenster(f, u, y, z, w, h, *, rahmen='Sandstein hell', glas=None, b=.045):
    arch(f,u,y-.008,z,w,h,w/2,glas or licht(),8)
    archivolt(f,u,y-.034,z+h-w/2,w/2,w/2,b,.034,rahmen,8)
    for s in (-1,1):
        f.block(u+s*(w/2+b/2),y-.017,z+(h-w/2)/2,b,.034,h-w/2,rahmen)
    f.block(u,y-.026,z-.02,w+2.6*b,.052,.04,rahmen)


def kacheln(f, u0, u1, y, z0, z1, reihen, muster):
    """Glazed tiles on a wall: muster(i, j) names the tile, or None for the bare wall."""
    k = (z1-z0)/reihen
    n = max(1,round((u1-u0)/k))
    a = (u1-u0)/n
    for i in range(n):
        for j in range(reihen):
            m = muster(i,j)
            if m:
                g = .06*k
                f.face([(u0+i*a+g,y,z0+j*k+g),(u0+(i+1)*a-g,y,z0+j*k+g),(u0+(i+1)*a-g,y,z0+(j+1)*k-g),(u0+i*a+g,y,z0+(j+1)*k-g)],m)


def treppe(f, u0, u1, v0, v1, w0, w1, n, m, wangen=.0):
    """Steps that rise from v0 (front) to v1, as closed blocks one behind the other."""
    for i in range(n):
        quader(f,u0,u1,v0+(v1-v0)*i/n,v1,w0+(w1-w0)*i/n,w0+(w1-w0)*(i+1)/n,m)
    if wangen:
        for a,b in ((u0-wangen,u0),(u1,u1+wangen)):
            quader(f,a,b,v0-.05,v1,w0-.2,w1+.06,m)


gold = [[],[]]
ZWIEBEL = (0.,.74),(.05,.85),(.13,.96),(.21,1.),(.3,.975),(.39,.88),(.48,.72),(.57,.53),(.66,.35),(.75,.2),(.85,.1),(.94,.055),(1.,.04)


def dreh(ziel, f, u, v, w, form, r, h, n=28, rows=22, glatt=True):
    """A turned shape collected in one smooth mesh."""
    first = len(ziel[0])
    ts, rs = zip(*form)
    for j in range(rows+1):
        k = r*float(np.interp(j/rows,ts,rs))
        for i in range(n):
            ziel[0].append(xyz(*f.point(u+k*cos(tau*i/n),v+k*sin(tau*i/n),w+h*j/rows)))
    ziel[1].extend((first+j*n+i,first+j*n+(i+1)%n,first+(j+1)*n+(i+1)%n,first+(j+1)*n+i) for j in range(rows) for i in range(n))


def kreuz(f, u, v, w, h, quer=True):
    """The gilded cross with three bars on its ball. quer turns its arms across the view of f."""
    r = .02*h+.009
    lathe(f,u,v,[(w-.03*h,.05*h),(w+.05*h,.12*h),(w+.13*h,.12*h),(w+.2*h,.03*h)],'Blattgold',8)
    f.block(u,v,w+.58*h,2*r,2*r,.84*h,'Blattgold')
    for b,k in ((.85,.12),(.67,.25)):
        f.block(u,v,w+b*h,2*k*h,1.9*r,1.9*r,'Blattgold')
    f.tube((u-.14*h,v,w+.45*h),(u+.14*h,v,w+.37*h),.9*r,'Blattgold',n=4)


# --- The hill ---------------------------------------------------------------------------------------------------------
W0, E0, S0, N0, ECK = -17., 8.4, -3.2, 14.2, 3.     # edges of the hilltop and the radius of its corners
# Height against the distance outside the edge: lawn, the upper road, gardens, the lower road, gardens.
VORN = (0.,0.),(.7,-.02),(1.9,-.3),(3.2,-.95),(4.6,-1.65),(5.8,-2.15),(6.6,-2.3),(9.3,-2.3),(10.2,-2.4),(12.6,-2.85),(15.4,-3.5),(16.6,-3.7),(18.8,-3.7),(20.,-3.95),\
       (24.,-4.8),(30.,-5.6),(40.,-6.2),(56.,-6.6)
HINTEN = (0.,0.),(.7,-.03),(3.2,-1.),(6.6,-2.6),(9.3,-2.8),(12.6,-5.2),(15.4,-6.6),(16.6,-7.1),(18.8,-8.1),(24.,-10.),(56.,-16.)
STUFEN = sorted({s for s,_ in VORN}|{1.3,2.5,3.9,5.2,11.4,14.,22.,27.,35.,47.})


def stufe(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def seite(r):
    """How far a direction points away from the viewer. r is the sum of its east and north shares."""
    return stufe(1.25*r+.28)


def hang(s, k):
    a, b = (float(np.interp(s,*zip(*q))) for q in (VORN,HINTEN))
    return a+(b-a)*k


def aussen(e, n):
    """Distance outside the edge of the hilltop, and how far the place lies on the side turned away (0 to 1)."""
    a, b = e-(W0+E0)/2, n-(S0+N0)/2
    p, q = abs(a)-(E0-W0)/2+ECK, abs(b)-(N0-S0)/2+ECK
    u, v = max(p,0.), max(q,0.)
    l = hypot(u,v)
    r = (copysign(u,a)+copysign(v,b))/l if l else copysign(1.,a if p > q else b)
    return l+min(0.,max(p,q))-ECK, seite(r)


def boden(x, d):
    s, k = aussen(*lage(x,d))
    return hang(max(0.,s),k)


def umlauf():
    """Stations round the hilltop, counterclockwise: a point of its core and the direction outwards."""
    ecken = (W0+ECK,S0+ECK),(E0-ECK,S0+ECK),(E0-ECK,N0-ECK),(W0+ECK,N0-ECK)
    for i in range(4):
        (a,b),(p,q) = ecken[i], ecken[(i+1)%4]
        w, m = (i-1)*pi/2, round(hypot(p-a,q-b)/1.2)
        yield from ((a+(p-a)*j/m,b+(q-b)*j/m,w) for j in range(m))
        yield from ((p,q,w+j*pi/32) for j in range(16))


UMLAUF = list(umlauf())


def am_hang(e, n, w, s, lift=0.):
    """A point s metres outside the edge, straight out from a point of the core."""
    x, d = ort(e+cos(w)*(s+ECK),n+sin(w)*(s+ECK))
    return x, d, hang(max(0.,s),seite(cos(w)+sin(w)))+lift


def ring(name, stufen, m, lift=0., wo=None):
    """A strip of ground round the hill between lines of equal distance from its edge."""
    vs = [xyz(*am_hang(*q,s,lift)) for q in UMLAUF for s in stufen]
    n, k = len(UMLAUF), len(stufen)
    return mesh(name,vs,[(i*k+j,i*k+j+1,(i+1)%n*k+j+1,(i+1)%n*k+j) for i in range(n) for j in range(k-1) if wo is None or wo(UMLAUF[i])],m,True)


def feld(name, e0, e1, n0, n1, m, lift, schritt=1.6):
    """A level sheet of ground on the hilltop."""
    a, b = max(1,round((e1-e0)/schritt)), max(1,round((n1-n0)/schritt))
    return grid_mesh(name,a,b,lambda i,j: xyz(*ort(e0+(e1-e0)*i/a,n0+(n1-n0)*j/b),lift),m)


def zwischen(a, b):
    return [s for s in STUFEN if a-1e-6 <= s <= b+1e-6]


group('10  •  Mathildenhöhe')
STRASSE, UNTEN = (6.6,9.3), (16.6,18.8)
feld('Sunlit hillside',W0+ECK,E0-ECK,S0+ECK,N0-ECK,'Rasen',0.)
ring('Sunlit hillside',[-ECK,-1.5]+zwischen(0.,STRASSE[0]),'Rasen')
ring('Sunlit hillside',zwischen(STRASSE[1],UNTEN[0]),'Garten')
vorn_ = lambda q: cos(q[2])+sin(q[2]) < .3      # the lower road and its gardens lie on the side of the viewer
ring('Sunlit hillside',zwischen(*UNTEN),'Garten',-.03)
ring('Sunlit hillside',zwischen(UNTEN[1],56.),'Garten',0.,lambda q: cos(q[2])+sin(q[2]) < .4)
for (a,b),wo_ in ((STRASSE,None),(UNTEN,vorn_)):
    ring('Gravel',[a,a+.45],'Gehweg',0.,wo_)
    ring('Road bed',[a+.45,b-.45],'Asphalt',0.,wo_)
    ring('Gravel',[b-.45,b],'Gehweg',0.,wo_)


def band(b, s0, s1, h, m, *, wo=lambda q: True):
    """Kerbs, walls and hedges along a line of equal distance: a closed section between s0 and s1."""
    lauf = []
    def zu():
        if len(lauf) > 1:
            for q,r in zip(lauf,lauf[1:]):
                for i in range(3):
                    b.face([q[i],r[i],r[i+1],q[i+1]],m)
            b.face(lauf[0],m)
            b.face(lauf[-1][::-1],m)
        lauf.clear()
    for q in UMLAUF+UMLAUF[:1]:
        if not wo(q):
            zu()
            continue
        x, d, z = am_hang(*q,s1)
        u, e, w = am_hang(*q,s0)
        top = max(z,w)+h
        lauf.append([(x,d,z-.1),(x,d,top),(u,e,top),(u,e,w-.1)])
    zu()


def linie(b, punkte, w, h, m, lift=0., hoch=None):
    """A hedge or a wall along a line of (e, n) points: a rectangular section with mitred corners."""
    hoch, n = hoch or boden, len(punkte)
    zu = hypot(punkte[0][0]-punkte[-1][0],punkte[0][1]-punkte[-1][1]) < 1e-6
    p = [ort(*q) for q in punkte]
    def richtung(i):
        (x,d),(u,v) = p[i%(n-1)] if zu else p[i], p[i%(n-1)+1] if zu else p[i+1]
        l = hypot(u-x,v-d)
        return (u-x)/l, (v-d)/l
    ringe = []
    for i,(x,d) in enumerate(p):
        a = richtung(i-1 if i else n-2) if i or zu else richtung(0)
        c = richtung(i) if i < n-1 or zu else richtung(n-2)
        u, v = a[0]+c[0], a[1]+c[1]
        k = max(.7,u*u+v*v)
        r, t, z = v/k*w, -u/k*w, hoch(x,d)+lift
        ringe.append([(x+r,d+t,z-.06),(x+r,d+t,z+h),(x-r,d-t,z+h),(x-r,d-t,z-.06)])
    for q,r in zip(ringe,ringe[1:]):
        for i in range(3):
            b.face([q[i],r[i],r[i+1],q[i+1]],m)
    if not zu:
        b.face(ringe[0],m)
        b.face(ringe[-1][::-1],m)


# The court of the basin, the square of the chapel, the floor of the grove and the lane below the terrace.
HAIN = -16.7, -7.4, 2.75, 13.4
feld('Gravel',-14.7,-3.5,-1.95,2.3,'Kies',.02)
feld('Open forum',-3.5,3.7,-2.7,2.3,'Platten',.024)
feld('Gravel',HAIN[0],HAIN[1],2.3,HAIN[3],'Kies',.02)
feld('Gravel',HAIN[1],-5.7,2.3,HAIN[3],'Kies',.026)
ring('Gravel',[-.62,.03],'Kies',.009,lambda q: q[2] < .1 or q[2] > pi-.1)

stein, gruen = city_parts(), city_parts()
for s in (STRASSE[0]+.45,STRASSE[1]-.45,UNTEN[0]+.45,UNTEN[1]-.45):
    band(stein,s-.035,s+.035,.045,'Kunststein',wo=vorn_ if s > 12 else lambda q: True)
TREPPE = -9.4, 1.05                    # middle and half width of the great stairs on the south slope
BASTION = -14., -.2, radians(225.), .95  # core corner, direction and distance of the round terrace in the south-west


def vorne(q):
    """The low wall along the southern and western edge breaks off at the stairs and at the round terrace."""
    e, n, w = q
    if abs(w+pi/2) < .01:
        return abs(e-TREPPE[0]) > TREPPE[1]+.62
    return w < .3 or w > pi-.3 and abs(w-BASTION[2]) > .6


band(stein,-.02,.15,.2,'Kunststein',wo=vorne)
linie(gruen,[(-13.6,-2.24),(-10.9,-2.24)],.34,.24,'Hecke')
linie(gruen,[(-7.9,-2.24),(-3.9,-2.24)],.34,.24,'Hecke')
linie(gruen,[(-5.45,2.52),(4.6,2.52)],.3,.17,'Rosen')


def prisma(f, u0, u1, punkte, m):
    """A cheek or a gable seen from the side: an outline in (v, w) stretched from u0 to u1."""
    n = len(punkte)
    vs = [(u,v,w) for u in (u0,u1) for v,w in punkte]
    if sum(a*e-c*b for (a,b),(c,e) in zip(punkte,punkte[1:]+punkte[:1])) < 0:
        vs = [(u,v,w) for u in (u0,u1) for v,w in punkte[::-1]]
    f.add(vs,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)


def bogenmauer(f, u, v, r0, r1, z0, z1, a0, a1, m, n=16):
    """A wall along an arc round (u, v), counterclockwise from a0 to a1."""
    kreis = [(cos(a0+(a1-a0)*i/n),sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    rings(f,[[(u+q*c,v+q*s,z) for q,z in ((r0,z0),(r0,z1),(r1,z1),(r1,z0))] for c,s in kreis],m)


def bank(f, u, v, w, r, a0, a1, n=12, m='Kunststein', lehne=True):
    """A curved bench round (u, v): seat and back between two angles."""
    bogenmauer(f,u,v,r-.2,r,w,w+.13,a0,a1,m,n)
    if lehne:
        bogenmauer(f,u,v,r+.004,r+.07,w,w+.34,a0,a1,m,n)


def freitreppe():
    """The great stairs from the road to the basin, with a landing between two curved benches."""
    f = Riss(netz(stein),TREPPE[0],S0)
    b = TREPPE[1]
    treppe(f,-b,b,-6.62,-4.3,-2.28,-.84,18,'Platten hell')
    quader(f,-b,b,-6.5,-3.4,-3.2,-2.28,'Kunststein')
    quader(f,-b,b,-4.3,-3.4,-2.28,-.84,'Kunststein')
    treppe(f,-b,b,-3.4,-1.2,-.84,.03,11,'Platten hell')
    quader(f,-b,b,-1.2,.35,-.9,.03,'Platten hell')
    for s in (-1,1):
        u0, u1 = sorted((s*b,s*(b+.17)))
        prisma(f,u0,u1,[(-6.8,-2.9),(-4.42,-2.9),(-4.42,-.62),(-6.62,-1.98),(-6.8,-1.98)],'Kunststein')
        prisma(f,u0,u1,[(-3.3,-1.6),(.1,-1.6),(.1,.24),(-1.2,.24),(-3.3,-.6)],'Kunststein')
        for v,w in ((-6.72,-1.98),(-4.32,-.62),(-3.4,-.6),(-1.2,.24)):
            f.block(s*(b+.085),v,w-.2,.26,.26,.56,'Kunststein')
            f.block(s*(b+.085),v,w+.1,.32,.32,.05,'Sandstein hell')
        for v in (-6.72,-1.2):
            w = -1.98 if v < -5 else .24
            lathe(f,s*(b+.085),v,[(w+.125,.07),(w+.17,.05),(w+.25,.12),(w+.36,.15),(w+.4,.11),(w+.43,.13)],'Sandstein hell',10)
            lathe(f,s*(b+.085),v,[(w+.42,.1),(w+.52,.17),(w+.62,.1),(w+.66,.02)],'Rosen',8)
        # Half-round terraces beside the landing.
        mitte, r = s*(b+.17), 1.5
        a0 = -pi/2 if s > 0 else pi/2
        halb = [(mitte+r*cos(a0+pi*i/16),-3.86+r*sin(a0+pi*i/16)) for i in range(17)]
        rings(f,[[(u,v,w) for u,v in halb] for w in (-2.6,-.86)],'Kunststein')
        rings(f,[[(mitte+(u-mitte)*.975,-3.86+(v+3.86)*.975,w) for u,v in halb] for w in (-.86,-.835)],'Kies')
        bank(f,mitte,-3.86,-.835,1.3,a0+.32,a0+pi-.12)
        lathe(f,mitte+s*.45,-3.86,[(-.835,.2),(-.72,.2),(-.7,.14),(-.52,.1),(-.44,.24),(-.34,.27),(-.33,.2)],'Sandstein hell',12)
        lathe(f,mitte+s*.45,-3.86,[(-.34,.22),(-.2,.27),(-.08,.16),(-.04,.03)],'Stauden',8)


freitreppe()

group('11  •  Lilienbecken')
BECKEN = -12.4, -5.5, 1.08    # middle of the round end, straight end, half width


def schleife(o):
    """The outline of the basin o metres further in, always with the same number of points."""
    w, e, r = BECKEN
    r -= o
    return ([(w+(e-o-w)*i/60,-r) for i in range(60)]+[(e-o,-r+2*r*i/16) for i in range(16)]+[(e-o+(w-e+o)*i/60,r) for i in range(60)]
            +[(w+r*cos(pi/2+pi*i/28),r*sin(pi/2+pi*i/28)) for i in range(28)])


def lilienbecken():
    p = city_parts()
    f = netz(p,.02)
    def streifen(o0, z0, o1, z1, muster):
        a, b = schleife(o0), schleife(o1)
        n = len(a)
        for i in range(n):
            j = (i+1)%n
            f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],muster(i))
    fest = lambda m: lambda i: m
    blau, hell, gelb = 'Kachel blau', 'Kachel hell', 'Kachel gold'
    streifen(-.34,-.03,-.34,.15,fest('Kunststein'))
    streifen(-.34,.15,-.24,.15,fest('Sandstein hell'))
    streifen(-.24,.15,-.1,.15,lambda i: (blau,blau,gelb,blau,blau,hell)[i%6])
    streifen(-.1,.15,0.,.15,fest('Sandstein hell'))
    streifen(0.,.15,.11,.118,lambda i: (hell,blau)[i%2])
    streifen(.11,.118,.22,.086,lambda i: (blau,gelb,blau,hell)[i%4])
    streifen(.22,.086,.33,.054,lambda i: (hell,'Kachel türkis')[i%2])
    streifen(.33,.054,.5,.0,fest('Nachtblau'))
    # A low curved wall with short fluted columns round the western end, columns along the sides, Mary and Joseph on the eastern rim.
    w, e, r = BECKEN
    bogenmauer(f,w,0,r+.44,r+.56,-.03,.2,pi/2,1.5*pi,'Kunststein',24)
    bogenmauer(f,w,0,r+.42,r+.58,.2,.235,pi/2,1.5*pi,'Sandstein hell',24)
    for a,b in [(w+(r+.5)*cos(pi/2+i*pi/6),(r+.5)*sin(pi/2+i*pi/6)) for i in range(7)]+[(w+1.72*i,s*(r+.5)) for i in range(1,5) for s in (-1,1)]:
        f.block(a,b,.03,.24,.24,.12,'Kunststein')
        rings(f,[[(a+q*k*cos(j*pi/8),b+q*k*sin(j*pi/8),z) for j,k in ((j,1. if j%2 else .84) for j in range(16))] for z,q in ((.09,.085),(.5,.076))],'Sandstein hell')
        f.block(a,b,.53,.2,.2,.06,'Sandstein hell')
    for b,h in ((-.4,.42),(.4,.47)):
        f.block(e+.17,b,.19,.2,.24,.08,'Sandstein hell')
        lathe(f,e+.17,b,[(.23,.085),(.23+.35*h,.075),(.23+.62*h,.088),(.23+.76*h,.05),(.23+.8*h,.03),(.23+.88*h,.05),(.23+.97*h,.042),(.23+h,.012)],'Sandstein grau',9)
    p.draw('Lilienbecken',0,0,0)
    ruhig = material('Fjord').copy()
    ruhig.name = 'Stilles Wasser'
    ruhig.node_tree.nodes['Bump'].inputs['Distance'].default_value = .006
    ruhig.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .05
    zuege = [schleife(o) for o in (.3,.5,.72,.93)]
    n = len(zuege[0])
    vs = [xyz(*ort(*q),.086) for zug in zuege for q in zug]
    mesh('Becken • Wasser',vs,[(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(3) for i in range(n)]+[tuple(range(3*n,4*n))],[ruhig],True)
    # Water lilies in loose groups, open water between them.
    p, teich = city_parts(), Random(1914)
    f = netz(p,.092)
    for e,n,k,r in ((-12.3,.2,13,.6),(-11.,-.36,8,.36),(-9.9,.38,10,.4),(-8.5,-.34,9,.4),(-7.3,.34,8,.36),(-6.3,-.26,7,.32)):
        for i in range(k):
            a, q = 2.4*i+teich.uniform(-.3,.3), r*sqrt((i+.4)/k)
            u, v, s = e+q*cos(a), n+q*sin(a), teich.uniform(.07,.125)
            t = teich.uniform(0,tau)
            f.face([(u,v,.001*i)]+[(u+s*cos(t+.3+j*5.68/8),v+s*sin(t+.3+j*5.68/8),.001*i) for j in range(9)],teich.choice(('5f8f45','6fa050','4d7c3c')))
            if i%3 == 0:
                m = teich.choice(('fbf4ec','f4b9c6','fbf4ec'))
                lathe(f,u+.3*s,v,[(.002*i+.01,.02),(.05,.052),(.075,.03)],m,6)
                lathe(f,u+.3*s,v,[(.066,.014),(.085,.008)],'Kachel gold',4)
    p.draw('Seerosen',0,0,0)


lilienbecken()

group('12  •  Schwanentempel')


def schwanentempel():
    """The open temple of glazed tiles on its round terrace: eight pairs of columns under a ring of mosaic."""
    p = city_parts()
    e, n, w, s = BASTION
    x, d, _ = am_hang(e,n,w,s)
    f = Riss(p,x,d,-.045,BLICK)
    lathe(f,0,0,[(-2.,2.1),(.0,2.)],'Kunststein',40)
    lathe(f,0,0,[(0.,2.08),(.07,2.08)],'Sandstein hell',40)
    lathe(f,0,0,[(.07,1.98),(.074,1.98)],'Kies',40)
    # Parapet with an opening towards the hilltop.
    bogenmauer(f,0,0,1.86,1.98,.07,.33,w-pi+1.02,w+pi-1.02,'Kunststein',40)
    bogenmauer(f,0,0,1.835,2.005,.33,.37,w-pi+1.,w+pi-1.,'Sandstein hell',40)
    for i in range(9):
        a = w-pi+1.02+(tau-2.04)*i/8
        f.block(1.92*cos(a),1.92*sin(a),.24,.2,.2,.34,'Kunststein')
        lathe(f,1.92*cos(a),1.92*sin(a),[(.41,.13),(.44,.13),(.45,.05),(.5,.1),(.56,.1),(.61,.03)],'Sandstein hell',10)
    for r,h in ((1.36,.14),(1.22,.2),(1.08,.26)):
        lathe(f,0,0,[(.07,r),(h,r)],'Platten hell',32)
    for i in range(8):
        a = w+(i+.5)*pi/4
        for o in (-.13,.13):
            u, v = .88*cos(a+o), .88*sin(a+o)
            f.block(u,v,.3,.15,.15,.08,'Kachel grün')
            f.vertical(u,v,.34,1.42,.052,'Kachel hell',.046,9)
            lathe(f,u,v,[(1.36,.048),(1.42,.075),(1.46,.08)],'Kachel gold',9)
    lathe(f,0,0,[(1.46,1.),(1.54,1.02),(1.55,.985),(1.8,.985),(1.81,1.05),(1.88,1.09),(1.9,1.09),(1.91,.94)],'Sandstein hell',40)
    lathe(f,0,0,[(1.9,.9),(2.02,.89),(2.03,.82),(2.12,.78),(2.21,.6),(2.27,.34),(2.29,.1)],'Kachel grün',40)
    lathe(f,0,0,[(2.28,.1),(2.33,.12),(2.4,.07),(2.44,.02)],'Blattgold',10)
    for i in range(40):
        a = (i+.5)*tau/40
        q = Riss(f,0,0,0,a)
        t = .99*sin(pi/40)
        y = -.985*cos(pi/40)-.006
        for j,m in enumerate((('Kachel blau','Kachel gold')[i%2],'Nachtblau',('Kachel türkis','Kachel hell')[i%2])):
            q.face([(-t*.93,y,1.57+.075*j),(t*.93,y,1.57+.075*j),(t*.93,y,1.635+.075*j),(-t*.93,y,1.635+.075*j)],m)
    p.draw('Schwanentempel',0,0,0)
    return f


tempel = schwanentempel()

# --- Leaves -----------------------------------------------------------------------------------------------------------
laub = Random(1833)
kronen = Batch([foliage('Laub '+h,h) for h in ('24391e','3a5c2d','4f7a38','668f42','83a84c','a2bb5e','6c9345','8db157','abc76c','20382c','315443','47705a',
                                              '3b1f28','6b2f3a','97524d','c8485e','ee9fae','fbeee0','7a4f8e')])
holz = city_parts()
LINDE, HELL, DUNKEL, PLATANE, TANNE, BLUT = (1,2,2,3,4), (2,3,3,4,5), (1,1,2,2,3), (3,6,6,7,7,8), (9,10,10,11), (12,13,13,14)


def blatt(p, o, l, i):
    """One spray of leaves at p, roughly square to the direction o."""
    q = Vector((laub.gauss(0,1),laub.gauss(0,1),laub.gauss(0,1)))
    a = o.cross(q).normalized()
    b = (o.cross(a)+o*laub.uniform(-.35,.35)).normalized()
    a = (a+o*laub.uniform(-.4,.4)).normalized()
    kronen.face([xyz(*w) for w in (p-a*l,p+b*l*.62,p+a*l,p-b*l*.62)],i)


def kern(c, r, h, i, n=6):
    """The dark heart of a crown."""
    a0 = laub.random()
    ring_ = [[c+Vector((q*r*laub.uniform(.86,1.1)*cos(a0+tau*j/n),q*r*laub.uniform(.86,1.1)*sin(a0+tau*j/n),t*h)) for j in range(n)] for q,t in ((.86,-.36),(.94,.3))]
    unten, oben = c-Vector((0,0,.94*h)), c+Vector((0,0,.96*h))
    for j in range(n):
        k = (j+1)%n
        for f in ([unten,ring_[0][k],ring_[0][j]],[ring_[0][j],ring_[0][k],ring_[1][k],ring_[1][j]],[ring_[1][j],ring_[1][k],oben]):
            kronen.face([xyz(*w) for w in f],i)


def baum(x, d, h, r=None, n=300, ton=LINDE, *, z=None, frei=.15, lappen=8, dunkel=None):
    """A broadleaf tree: lobes with a dark heart, closed in by sprays that grow paler towards the light."""
    z = boden(x,d) if z is None else z
    r = r or .36*h
    spanne = TreeSpan(x,d,z,kronen,holz)
    holz.tube((x,d,z-.15),(x,d,z+.55*h),.024*h+.008,'Borke',.014*h,5)
    mitte, hoch = h*(1+frei)/2, h*(1-frei)/2
    a0, m = laub.uniform(0,tau), max(2,lappen-2)
    form = [(laub.uniform(-.1,.1),laub.uniform(-.1,.1),.36,.62)]
    if lappen > 5:
        form.append((laub.uniform(-.2,.2),laub.uniform(-.2,.2),-.2,.66))
    form += [(.5*cos(a0+j*tau/m),.5*sin(a0+j*tau/m),laub.uniform(-.42,.14),laub.uniform(.48,.63)) for j in range(m)]
    alles, l = sum(q*q for *_,q in form), r*min(.2,2.5/sqrt(n))
    for a,b,c,q in form:
        o = Vector((x+a*r,d+b*r,z+mitte+c*hoch))
        kern(o,q*r*.9,q*hoch*.9,ton[0] if dunkel is None else dunkel)
        k, t0 = max(4,round(n*q*q/alles)), laub.uniform(0,tau)
        for j in range(k):
            s = 1-1.5*(j+.5)/k
            e, t = sqrt(1-s*s), t0+2.39996*j
            v = Vector((e*cos(t),e*sin(t),s))
            f = q*laub.uniform(.86,1.07)
            i = laub.choice(ton)
            if s < 0 and laub.random() < .6:
                i = ton[0]
            elif s > .55 and c > -.1 and laub.random() < .45:
                i = ton[-1]
            blatt(o+Vector((v.x*f*r,v.y*f*r,v.z*f*hoch)),v,l*laub.uniform(.75,1.15),i)
    spanne.finish()


def tanne(x, d, h, r=None, n=90, *, z=None):
    """A fir or a pine-dark garden conifer: whorls of drooping boughs round a dark cone."""
    z = boden(x,d) if z is None else z
    r = r or .24*h
    spanne = TreeSpan(x,d,z,kronen,holz)
    holz.tube((x,d,z-.1),(x,d,z+.3*h),.022*h,'Borke',.018*h,5)
    m = max(6,round(sqrt(n*1.2)))
    for i in range(m):
        q = (i+.4)/m
        w, reich, a0 = z+h*(.12+.87*q), r*(1-q)**.86+.02*h, laub.uniform(0,tau)
        k = max(4,round(n/m*(1.2-.6*q)))
        for j in range(k):
            a = a0+tau*j/k
            l, b = reich*laub.uniform(.84,1.14), reich*laub.uniform(.3,.44)+.012*h
            f, c, s = h*(.07+.05*(1-q))*laub.uniform(.7,1.2), cos(a), sin(a)
            kronen.face([xyz(x+.1*l*c,d+.1*l*s,w+.05*h),xyz(x+.62*l*c+b*s,d+.62*l*s-b*c,w-.42*f),xyz(x+l*c,d+l*s,w-f),xyz(x+.62*l*c-b*s,d+.62*l*s+b*c,w-.42*f)],
                        laub.choice(TANNE[:3] if q < .6 else TANNE[1:]))
    rund = [(cos(j*pi/3),sin(j*pi/3)) for j in range(6)]
    for (a,b),(c,e) in zip(rund,rund[1:]+rund[:1]):
        kronen.face([xyz(x+.64*r*a,d+.64*r*b,z+.1*h),xyz(x+.64*r*c,d+.64*r*e,z+.1*h),xyz(x,d,z+.96*h)],9)
    spanne.finish()


def strauch(x, d, r, ton=LINDE, n=70, *, z=None, h=None, bluete=None):
    """A shrub down to the ground, some with blossom."""
    z = boden(x,d) if z is None else z
    h = h or .75*r
    spanne = TreeSpan(x,d,z,kronen)
    c = Vector((x,d,z+.8*h))
    kern(c,.8*r,.85*h,ton[0],5)
    for j in range(n):
        s = 1-1.62*(j+.5)/n
        e, t = sqrt(1-s*s), 2.39996*j
        v = Vector((e*cos(t),e*sin(t),s))
        f = laub.uniform(.86,1.08)
        i = laub.choice(bluete) if bluete and s > -.2 and laub.random() < .5 else laub.choice(ton if s > 0 else ton[:2])
        blatt(c+Vector((v.x*f*r,v.y*f*r,v.z*f*h)),v,r*min(.3,2.2/sqrt(n))*laub.uniform(.75,1.1),i)
    spanne.finish()


def kissen(x, d, z, a, h, ton=PLATANE, n=230, turn=BLICK, unten=.86):
    """A plane tree clipped flat: a pale trunk, knuckled boughs, and a crown like a cushion, square to its row."""
    spanne = TreeSpan(x,d,z,kronen,holz)
    c, s = cos(turn), sin(turn)
    ort_ = lambda u, v, w: Vector((x+c*u-s*v,d+s*u+c*v,z+w))
    holz.tube((x,d,z-.05),(x,d,z+unten+.05),.048,'Platanenrinde',.036,6)
    for j in range(4):
        b = j*pi/2+laub.uniform(.4,1.1)
        holz.tube((x,d,z+unten-.08),tuple(ort_(.62*a*cos(b),.62*a*sin(b),unten+.2)),.026,'Platanenrinde',.014,4)
    p = [[ort_(i*q*a,j*q*a,w) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for q,w in ((.8,unten+.05),(.9,unten+.2),(.88,unten+h-.09))]
    for lo,hi in zip(p,p[1:]):
        for j in range(4):
            kronen.face([xyz(*w) for w in (lo[j],lo[(j+1)%4],hi[(j+1)%4],hi[j])],1)
    kronen.face([xyz(*w) for w in p[2]],2)
    kronen.face([xyz(*w) for w in p[0][::-1]],0)
    top = round(.46*n)
    for j in range(n):
        if j < top:
            u, v = laub.uniform(-1,1), laub.uniform(-1,1)
            o, q = Vector((.35*u,.35*v,1.)).normalized(), ort_(a*u,a*v,unten+h-.07*(u*u+v*v)*.8+laub.uniform(-.05,.02))
            i = laub.choice(ton[2:])
        else:
            k, u, w = laub.choice((0,0,0,3,3,3,1,2)), laub.uniform(-1,1), laub.random()
            e = {0:(0,-1),1:(1,0),2:(0,1),3:(-1,0)}[k]
            rund_ = 1-.12*(2*w-1)**4
            lage_ = (e[0]*rund_+abs(e[1])*u, e[1]*rund_+abs(e[0])*u)
            o = Vector((c*e[0]-s*e[1],s*e[0]+c*e[1],.25)).normalized()
            q = ort_(a*lage_[0],a*lage_[1],unten+.03+(h-.08)*w)
            i = laub.choice(ton[:4] if w < .5 else ton[1:5])
        blatt(q,o,laub.uniform(.055,.088),i)
    spanne.finish()


group('13  •  Platanenhain')
REIHEN = [HAIN[0]+.75+1.6*i for i in range(6)], [HAIN[2]+.72+1.56*j for j in range(7)]
for i,e in enumerate(REIHEN[0]):
    for j,n in enumerate(REIHEN[1]):
        kissen(*ort(e,n),.02,.575,.44,n=430 if i < 1 or j < 1 else 330)


def krug(f, u, v, h=.56):
    """A stone jar on its pedestal."""
    f.block(u,v,.13,.3,.3,.26,'Kunststein')
    f.block(u,v,.275,.35,.35,.035,'Sandstein hell')
    lathe(f,u,v,[(.29,.09),(.33,.075),(.29+.34*h,.17),(.29+.62*h,.21),(.29+.8*h,.16),(.29+.9*h,.1),(.29+h,.14)],'Sandstein hell',12)


def relief(f, u, v, seed):
    """One of the tall stone reliefs with resting figures."""
    r = Random(seed)
    f.block(u,v,.09,1.08,.26,.18,'Kunststein')
    f.block(u,v,.5,.98,.15,.64,'Sandstein grau')
    f.block(u,v,.845,1.05,.21,.05,'Sandstein hell')
    y = v-.075
    for k in range(3):
        a, t = u-.31+.31*k+r.uniform(-.03,.03), r.uniform(-.24,.24)
        polygon(f,[(a-.12,.2),(a+.13,.2),(a+.1,.4),(a+.09+.2*t,.6),(a-.07+.2*t,.62),(a-.11,.42)],y-.04,.045,'Sandstein hell')
        polygon(f,[(a+.22*t+.055*cos(q*pi/4),.685+.065*sin(q*pi/4)) for q in range(8)],y-.045,.05,'Sandstein hell')
        b = a+.05
        polygon(f,[(b,.5),(b+.02,.46),(b+.2,.53+.4*t),(b+.18,.575+.4*t)],y-.05,.045,'Sandstein hell')


def katze(f, u, v, w, m):
    """A striding lion or panther with a small rider, on its pylon."""
    f.block(u,v,w/2,.34,.74,w,'Klinker')
    f.block(u,v,w+.03,.42,.82,.06,'Sandstein hell')
    z = w+.06
    f.block(u,v+.02,z+.24,.15,.46,.15,m)
    f.block(u,v-.26,z+.31,.13,.16,.15,m)
    f.block(u,v-.35,z+.28,.08,.07,.08,m)
    for a,b in ((-.05,-.17),(.05,-.12),(-.05,.2),(.05,.15)):
        f.block(u+a,v+b,z+.085,.05,.06,.17,m)
    f.tube((u,v+.24,z+.28),(u,v+.4,z+.12),.02,m,.012,4)
    f.vertical(u,v+.02,z+.31,z+.5,.05,m,.035,6)
    f.vertical(u,v+.02,z+.5,z+.58,.032,m,.03,6)


def bildwerke():
    p = city_parts()
    f = netz(p,.02)
    n = HAIN[2]+.12
    sued = Riss(f,0,n,0)
    for i,a in enumerate((-15.15,-13.55,-10.35,-8.75)):
        (relief if i in (0,3) else krug)(sued,a,0,*((i+3,) if i in (0,3) else ()))
    for a,m in ((-12.72,'Zink'),(-11.18,'Bronzetür')):
        katze(sued,a,0,.8,m)
    west = Riss(f,HAIN[0]+.06,0,0,-pi/2)
    for i,b in enumerate(REIHEN[1][:-1]):
        (krug if i%2 else relief)(west,-(b+.78),0,*(() if i%2 else (i+11,)))
    # The well with three women who carry jugs, in the middle of the grove's western side.
    p.draw('Hoetger • Bildwerke',0,0,0)


bildwerke()

# --- The group on the hilltop -----------------------------------------------------------------------------------------
group('14  •  Ausstellungsgebäude')
TERR = -5.7, 4.7, 2.75, 13.7     # the terrace: west, east, south, north
TURM = .1, 11.7


def halle():
    """Pale stepped cubes with flat roofs on a terrace, square pavilions at the corners, a pergola along the edge."""
    p = city_parts()
    f = netz(p)
    w, e, s, n = TERR
    putz, hell = 'Putz', 'Sandstein hell'
    # Retaining walls and the parapet, open at the stairs in the west.
    quader(f,w,w+.24,s,5.2,-.1,FLUR+.2,'Kunststein')
    quader(f,w,w+.24,7.3,n,-.1,FLUR+.2,'Kunststein')
    quader(f,w+.24,e,s,s+.24,-.1,FLUR+.2,'Kunststein')
    for a,b,c,g in ((w-.03,w+.27,s-.03,5.2),(w-.03,w+.27,7.3,n),(w+.27,e,s-.03,s+.27)):
        quader(f,a,b,c,g,FLUR+.2,FLUR+.25,hell)
    for i in range(9):
        quader(f,w+1.2+i*1.02,w+1.32+i*1.02,s-.05,s,-.02,FLUR+.2,hell)
    for b in (3.7,4.6,8.1,9.,9.9,10.8,11.7,12.6):
        quader(f,w-.05,w,b-.06,b+.06,-.02,FLUR+.2,hell)
    west = Riss(f,w+.24,6.25,0,-pi/2)
    treppe(west,-.92,.92,-1.32,0.,.02,FLUR-.004,9,'Platten hell',.17)
    for a in (-1.005,1.005):
        for v in (-1.28,-.06):
            z = (.26 if v < -1 else FLUR+.2)
            west.block(a,v,z+.06,.27,.27,.34 if v < -1 else .2,'Kunststein')
            lathe(west,a,v,[(z+.17,.07),(z+.21,.05),(z+.29,.13),(z+.4,.16),(z+.43,.13)],hell,10)
            lathe(west,a,v,[(z+.42,.12),(z+.52,.18),(z+.63,.1),(z+.67,.02)],'Rosen',8)

    for a,b,c,g in ((e,e+.24,s,n),(w,e,n,n+.24)):
        quader(f,a,b,c,g,-1.2,FLUR+.22,'Kunststein')

    def haus(a0, a1, b0, b1, w0, w1, sims=.07):
        """A plain cube with a cornice, a flat roof and a low parapet."""
        quader(f,a0,a1,b0,b1,w0,w1-.12,putz)
        quader(f,a0-sims,a1+sims,b0-sims,b1+sims,w1-.12,w1-.03,hell)
        quader(f,a0,a1,b0,b1,w1-.03,w1-.015,'Beton')
        k = .07
        quader(f,a0-.02,a1+.02,b0-.02,b0+k,w1-.03,w1+.05,putz)
        quader(f,a0-.02,a1+.02,b1-k,b1+.02,w1-.03,w1+.05,putz)
        quader(f,a0-.02,a0+k,b0+k,b1-k,w1-.03,w1+.05,putz)
        quader(f,a1-k,a1+.02,b0+k,b1-k,w1-.03,w1+.05,putz)

    # Three cubes one on the other, the uppermost with a glass roof over the great hall.
    A, B, D = (-3.6,1.9,3.95,8.6), (-2.8,1.35,4.7,7.9), (-2.05,.7,5.35,7.25)
    haus(*A,FLUR,2.75)
    haus(*B,2.7,3.28,.05)
    haus(*D,3.2,3.7,.05)
    mitte = (D[0]+D[1])/2, (D[2]+D[3])/2
    frieze(f,*mitte,[(3.72,2.5,1.65),(3.76,2.5,1.65),(4.12,1.35,.5)],'curtain')
    for k in range(4):
        q = Riss(f,*mitte,0,k*pi/2)
        a, b, c, g = (1.25,.825,.675,.25) if k%2 == 0 else (.825,1.25,.25,.675)
        for t in (-1.,-.5,.03,.52,1.):
            q.tube((t*a,-b,3.77),(t*c,-g,4.13),.016,'Zink',n=4)
    quader(f,mitte[0]-.7,mitte[0]+.7,mitte[1]-.05,mitte[1]+.05,4.11,4.16,'Zink')
    # Wings towards the tower and the east.
    haus(1.9,4.3,5.9,10.4,FLUR,2.15)
    haus(-1.7,1.9,8.6,10.1,FLUR,2.2)
    # Pilasters, square ornaments and high windows. The halls take their light from above.
    def wand(q, y, a0, a1, w0, w1, n, fluegel=True):
        for i in range(n+1):
            a = a0+(a1-a0)*i/n
            q.block(a,y-.028,(w0+w1)/2,.13,.056,w1-w0,hell)
            q.face([(a-.045,y-.06,w1-.17),(a+.045,y-.06,w1-.17),(a+.045,y-.06,w1-.08),(a-.045,y-.06,w1-.08)],'Kachel blau')
        for i in range(n):
            a = a0+(a1-a0)*(i+.5)/n
            if fluegel:
                fenster(q,a,y,w1-.62,.44,.36,teile=3,b=.03)
            for t in (-.12,0.,.12):
                q.block(a+t,y-.012,w1-.86,.075,.024,.075,'Kachel gold' if t == 0 else 'Zink')
    sued, west = Riss(f,0,0), Riss(f,0,0,0,-pi/2)
    wand(sued,A[2],-2.45,1.72,FLUR+.06,2.62,5)
    wand(sued,B[2],-2.55,1.1,2.78,3.15,6,False)
    wand(west,B[0],-7.65,-4.95,2.78,3.15,4,False)
    wand(sued,D[2],-1.9,.55,3.3,3.57,4,False)
    wand(west,D[0],-7.1,-5.5,3.3,3.57,3,False)
    # Pavilions at the two western corners.
    for b in (4.2,8.35):
        a, r = -3.35, .78
        haus(a-r,a+r,b-r,b+r,FLUR,3.,.09)
        haus(a-.58,a+.58,b-.58,b+.58,2.98,3.26,.05)
        frieze(f,a,b,[(3.27,1.,1.),(3.4,.95,.95),(3.56,.3,.3),(3.6,.3,.3)],'Kupfer')
        lathe(f,a,b,[(3.58,.07),(3.66,.1),(3.75,.06),(3.8,.01)],'Blattgold',10)
        for q in (Riss(f,a,b),Riss(f,a,b,0,-pi/2)):
            for t in (-1,1):
                q.block(t*(r-.1),-r-.03,FLUR+1.06,.17,.06,2.,hell)
                q.face([(t*(r-.1)-.06,-r-.064,2.62),(t*(r-.1)+.06,-r-.064,2.62),(t*(r-.1)+.06,-r-.064,2.74),(t*(r-.1)-.06,-r-.064,2.74)],'Kachel gold')
            for t in (-.3,.0,.3):
                fenster(q,t,-r,1.05,.21,1.2,teile=1,glas=licht(.75))
            kacheln(q,-.45,.45,-r-.01,2.42,2.56,1,lambda i,j: ('Kachel blau','Kachel hell','Kachel gold','Kachel hell')[i%4])
            kacheln(q,-.45,.45,-.59,3.06,3.16,1,lambda i,j: ('Kachel blau','Kachel gold')[i%2])
    # The portal in the axis of the western stairs.
    q = Riss(f,A[0],6.28,0,-pi/2)
    quader(q,-1.,1.,-.62,.1,FLUR,2.72,putz)
    quader(q,-1.08,1.08,-.7,.1,2.6,2.7,hell)
    for k,(a,c) in enumerate(((.92,.54),(.74,.36),(.56,.18))):
        quader(q,-a,a,-c,.1,2.7+.16*k,2.86+.16*k,putz)
        quader(q,-a-.03,a+.03,-c-.03,.1,2.83+.16*k,2.865+.16*k,hell)
    for t in (-.5,0.,.5):
        q.face([(t-.17,-.628,FLUR+.02),(t+.17,-.628,FLUR+.02),(t+.17,-.628,2.1),(t-.17,-.628,2.1)],'honey')
        for o in (-.17,.17):
            q.block(t+o,-.64,1.41,.03,.05,1.4,'Bronzetür')
        for z in (1.2,1.62,2.1):
            q.block(t,-.64,z,.34,.04,.03,'Bronzetür')
    for t in (-.78,-.25,.25,.78):
        q.block(t,-.66,1.42,.15,.1,1.44,hell)
        q.block(t,-.68,2.17,.21,.15,.09,hell)
    kacheln(q,-.85,.85,-.63,2.28,2.52,2,lambda i,j: ('Kachel blau','Kachel gold','Kachel blau','Kachel hell')[(i+j)%4])
    for t in (-.92,.92):
        lathe(q,t,-.95,[(FLUR,.13),(FLUR+.1,.13),(FLUR+.12,.08),(FLUR+.5,.07),(FLUR+.52,.11),(FLUR+.56,.11)],hell,10)
        lathe(q,t,-.95,[(FLUR+.56,.07),(FLUR+.66,.1),(FLUR+.76,.03)],'opal',8)
    p.draw('Ausstellungsgebäude',0,0,0)


def pergola(q, u0, u1, v0, v1, hoch=1.02):
    """Two rows of pillars along u with beams, rafters and a vine on top."""
    n = max(1,round((u1-u0)/.86))
    for i in range(n+1):
        u = u0+(u1-u0)*i/n
        for v in (v0,v1):
            q.block(u,v,hoch/2,.13,.13,hoch,'Kunststein')
            q.block(u,v,hoch-.03,.19,.19,.06,'Sandstein hell')
    for v in (v0,v1):
        quader(q,u0-.16,u1+.16,v-.05,v+.05,hoch,hoch+.09,'Kunststein')
    m = max(2,round((u1-u0)/.3))
    for i in range(m+1):
        u = u0-.1+(u1-u0+.2)*i/m
        quader(q,u-.025,u+.025,v0-.17,v1+.17,hoch+.09,hoch+.15,'Kunststein')
    x, d, z = q.point((u0+u1)/2,(v0+v1)/2)
    spanne = TreeSpan(x,d,z,kronen)
    for _ in range(int(125*(u1-u0)*(v1-v0+.3))):
        u, v = laub.uniform(u0-.2,u1+.2), laub.uniform(v0-.24,v1+.24)
        if sin(2.1*u+q.turn)+sin(3.7*u+1.3*v) < -.75:
            continue
        x, d, z = q.point(u,v,hoch+.17+laub.uniform(-.03,.09))
        blatt(Vector((x,d,z)),Vector((laub.uniform(-.5,.5),laub.uniform(-.5,.3),1.)).normalized(),laub.uniform(.06,.1),laub.choice((1,2,3,3,4,15) if laub.random() < .1 else (2,3,3,4)))
    for _ in range(int(16*(u1-u0))):
        u = laub.uniform(u0-.15,u1+.15)
        x, d, z = q.point(u,v0-.18,hoch+.1-laub.random()**2*.42)
        blatt(Vector((x,d,z)),Vector((laub.uniform(-.3,.3),-1.,.2)).normalized(),laub.uniform(.05,.085),laub.choice((1,2,3,4)))
    spanne.finish()


halle()
feld('Open forum',TERR[0]+.18,TERR[1]+.06,TERR[2]+.18,TERR[3]+.06,'Platten hell',FLUR)
p = city_parts()
f = netz(p,FLUR)
pergola(Riss(f,0,0),-2.2,3.7,3.12,3.62,.98)
pergola(Riss(f,0,0,0,-pi/2),-4.95,-3.2,-5.32,-4.62)
pergola(Riss(f,0,0,0,-pi/2),-10.15,-7.55,-5.32,-4.62)
p.draw('Pergola',0,0,0)

group('15  •  Hochzeitsturm')


def hochzeitsturm():
    """Dark red clinker on a stepped pale base. Five round lobes side by side crown the broad western side, the highest in the
    middle, and two bands of small windows run round the south-western corner."""
    p = city_parts()
    t = Riss(netz(p,FLUR),*TURM,0,-pi/2)      # u to the south, v to the east, the front looks west
    B, T, H = 2.84, 1.72, 8.85
    a, b, w1 = B/2, T/2, 6.72
    for o,w0,w in ((.42,-.02,.34),(.28,.34,.66),(.14,.66,.98)):
        for z0,z1,q,m in ((w0,w-.05,o,'Putz'),(w-.05,w,o+.03,'Sandstein hell')):
            quader(t,-a-q,a+q,-b,b+q,z0,z1,m)
            quader(t,-a-q,-.7,-b-q,-b,z0,z1,m)
            quader(t,.7,a+q,-b-q,-b,z0,z1,m)
    quader(t,-a,a,-b,b,.98,w1,'Klinker')
    # The lobes: a gable slab in the west and in the east, the copper vault between them a little lower.
    k = B/5
    for i,top in enumerate((7.62,8.3,H,8.3,7.62)):
        u, r = (i-2)*k, .5*k-.014
        aus = [(u-r,w1-.55),(u+r,w1-.55)]+[(u+r*c,top-r+r*s) for c,s in BOGEN]+[(u-r*c,top-r+r*s) for c,s in BOGEN[-2::-1]]
        for y in (-b-.07,b-.17):
            polygon(t,aus,y,.24,'Klinker violett')
        halb = [(u+(r-.05)*c,top-r-.05+(r-.05)*s) for c,s in BOGEN]
        halb += [(2*u-g,h) for g,h in halb[-2::-1]]
        tonne(t,halb,-b+.17,b-.17,'Kupfer')
        quader(t,u-r+.05,u+r-.05,-b+.17,b-.17,w1,top-r-.05,'Klinker')
        # Two rolled borders, a field between them and a slit for the platform.
        for q,h,m in ((r-.052,.05,'Klinker hell'),(r-.142,.04,'Klinker hell')):
            archivolt(t,u,-b-.105,top-r,q-h/2,q-h/2,h,.04,m,14)
            for s in (-1,1):
                quader(t,u+s*q-h/2,u+s*q+h/2,-b-.105,-b-.065,w1-.5,top-r,m)
        fuss = w1+.08+.12*(2-abs(i-2))
        t.face([(u-.055,-b-.078,fuss),(u+.055,-b-.078,fuss),(u+.055,-b-.078,fuss+.42),(u-.055,-b-.078,fuss+.42)],'reveal')
        quader(t,u-.09,u+.09,-b-.115,-b-.07,fuss+.42,fuss+.46,'Klinker hell')
    quader(t,-a-.035,a+.035,-b-.09,-b+.02,w1-.66,w1-.55,'Klinker violett')
    s = Riss(t,0,0,0,pi/2)                    # the southern side: u runs east
    quader(s,-b+.02,b-.17,-a-.035,-a+.02,w1-.66,w1-.55,'Klinker violett')
    for o in (-.52,-.17,.17,.52):
        quader(s,o-.045,o+.045,-a-.03,-a+.02,w1-.55,7.18-.2*abs(o),'Klinker violett')
    # Two bands of windows, five on the broad side and four round the corner.
    for w in (4.34,5.24):
        quader(t,-.32,a+.05,-b-.05,-b+.02,w-.07,w+.4,'Sandstein hell')
        quader(s,-b+.02,.38,-a-.05,-a+.02,w-.07,w+.4,'Sandstein hell')
        for f,y,u0,n,d in ((t,-b-.05,-.27,6,.29),(s,-a-.05,-b+.03,4,.29)):
            for i in range(n):
                u = u0+d*(i+.5)
                fenster(f,u,y,w,.2,.33,teile=1,rahmen='Rahmen blau',glas=licht(.7),bank=None,b=.02)
    # Stairwell slits climb the northern half, three tall windows stand over the portal.
    for i,w in enumerate((3.35,3.95,4.55,5.15,5.75)):
        fenster(t,-1.02,-b,w,.11,.36,teile=1,rahmen='Klinker hell',glas=licht(.6),bank=None,b=.03)
    for o in (-.27,0.,.27):
        bogenfenster(t,o,-b,2.62,.15,.86,rahmen='Klinker hell',glas=licht(.8),b=.035)
    quader(t,-.48,.48,-b-.05,-b+.02,2.44,2.52,'Sandstein hell')
    # The portal with its relief, set into the stepped base.
    for a0,a1,y,w in ((.62,.78,-.62,2.05),(.46,.64,-.55,1.9),(.32,.48,-.48,1.75)):
        for q in (-1,1):
            quader(t,*sorted((q*a0,q*a1)),-b+y+.12,-b+.02,0.,w,'Klinker violett')
        quader(t,-a1,a1,-b+y+.12,-b+.02,w,w+.13,'Klinker violett')
    quader(t,-.33,.33,-b-.3,-b+.02,1.24,1.76,'Sandstein hell')
    for q in range(4):
        u = -.225+.15*q
        quader(t,u-.042,u+.042,-b-.345,-b-.3,1.3,1.54,'Sandstein grau')
        lathe(t,u,-b-.325,[(1.54,.02),(1.58,.038),(1.625,.03),(1.64,.01)],'Sandstein grau',7)
    quader(t,-.33,.33,-b-.27,-b+.02,0.,1.24,'Bronzetür')
    quader(t,-.7,.7,-b-.42,-b-.02,-.02,.16,'Platten hell')
    for q in (-.15,.15):
        t.face([(q-.1,-b-.278,.62),(q+.1,-b-.278,.62),(q+.1,-b-.278,1.12),(q-.1,-b-.278,1.12)],'honey')
    treppe(t,-.95,.95,-b-1.12,-b-.42,-.02,.16,3,'Platten hell')
    # The sundial of 1914 on the southern side: gold signs of the zodiac on a blue field.
    y = -a-.03
    quader(s,-.64,.64,y,-a+.02,1.92,3.94,'Kachel gold')
    quader(s,-.585,.585,y-.02,y,1.975,3.885,'Nachtblau')
    y -= .024
    ringe = [[(q*cos(i*tau/32),3.22+q*sin(i*tau/32)) for i in range(33)] for q in (.5,.45,.3,.27)]
    for g,h,m in ((ringe[0],ringe[1],'Kachel gold'),(ringe[2],ringe[3],'Kachel gold')):
        for (c,e),(c2,e2),(c3,e3),(c4,e4) in zip(g,g[1:],h[1:],h):
            s.face([(c,y,e),(c4,y,e4),(c3,y,e3),(c2,y,e2)][::-1],m)
    for i in range(12):
        c, e = cos(i*tau/12+.13), sin(i*tau/12+.13)
        s.face([(.375*c+.036*cos(q*pi/2+.4*i),y,3.22+.375*e+.036*sin(q*pi/2+.4*i)) for q in range(4)],('Kachel gold','Kachel hell')[i%2])
        if e < .3:
            s.tube((.09*c,y,3.22+.09*e),(.26*c,y,3.22+.26*e),.008,'Kachel gold',n=3)
    lathe(Riss(s,0,y,3.22,0),0,0,[(-.07,.03),(0.,.07),(.07,.03)],'Blattgold',10)
    s.tube((0,y,3.22),(.05,y-.3,2.98),.014,'Blattgold',n=5)
    for i in range(6):
        u = -.45+.18*i
        s.face([(u-.065,y,2.42),(u+.065,y,2.42),(u+.065,y,2.56),(u-.065,y,2.56)],('Kachel gold','Kachel türkis','Kachel hell')[i%3])
    for i,l in enumerate((.92,.8,.88,.66)):
        quader(s,-l/2,l/2,y-.004,y+.004,2.29-.075*i,2.315-.075*i,'Kachel gold')
    p.draw('Hochzeitsturm',0,0,0)


hochzeitsturm()

group('16  •  Russische Kapelle')


def russische_kapelle():
    """Brick and pale stone with bands of glazed tiles, keel-arched gables, three gilded onion domes, the porch in the west."""
    p = city_parts()
    k = Riss(netz(p,.02),0,0,0,-pi/2)      # u to the south, v to the east, the front looks west
    ziegel, hell, blau, weiss, gelb = 'Klinker orange', 'Sandstein hell', 'Kachel blau', 'Kachel hell', 'Kachel gold'
    A, sockel, sims = 1.28, .42, 2.5
    floral = lambda i,j: (blau,weiss,'Kachel türkis',weiss,gelb,weiss)[(i+2*j)%6]
    raute = lambda i,j: (weiss,blau,gelb,blau)[(i+j)%4] if j != 1 else (blau,gelb)[i%2]

    def koerper(f, u0, u1, v0, v1, w0, w1):
        """A brick wall with thin courses of pale stone."""
        quader(f,u0,u1,v0,v1,w0,w1,ziegel)
        for i in range(1,int((w1-w0)/.155)):
            quader(f,u0-.004,u1+.004,v0-.004,v1+.004,w0+.155*i,w0+.155*i+.034,'Klinker gelb')
    def bluete(f, u, y, z, r):
        """A flower of glazed tiles: six petals round a gilded heart, two leaves below."""
        for i in range(6):
            a = i*pi/3+pi/6
            c, s = cos(a), sin(a)
            f.face([(u+.22*r*c,y,z+.22*r*s),(u+.66*r*c+.27*r*s,y,z+.66*r*s-.27*r*c),(u+r*c,y,z+r*s),(u+.66*r*c-.27*r*s,y,z+.66*r*s+.27*r*c)],(blau,weiss)[i%2])
        f.face([(u+.27*r*cos(i*pi/4),y-.004,z+.27*r*sin(i*pi/4)) for i in range(8)],gelb)
        for q in (-1,1):
            blatt_ = [(u,y,z-1.75*r),(u+q*.62*r,y,z-1.2*r),(u+q*.12*r,y,z-1.02*r)]
            f.face(blatt_ if q > 0 else blatt_[::-1],'Kachel grün')
    def kiel(f, u, y, z, halb, h, tiefe, feld='Nachtblau', stern=True):
        """A keel-arched gable with a rolled border and a field of tiles."""
        polygon(f,[(u-halb,z-.02),(u+halb,z-.02)]+[(u+a,b) for a,b in spiegel(KIEL,halb,z,h)][1:-1],y,tiefe,hell)
        inn, aus = spiegel(KIEL,.7*halb,z,.7*h), spiegel(KIEL,.84*halb,z,.84*h)
        saum(f,[(u+a,b) for a,b in inn],[(u+a,b) for a,b in aus],y-.035,.036,gelb)
        f.face([(u+a,y-.006,b) for a,b in inn],feld)
        if stern:
            r, c = .24*halb, z+.27*h
            f.face([(u+r*cos(i*tau/12),y-.012,c+r*sin(i*tau/12)) for i in range(12)],gelb)
            f.face([(u+.62*r*cos(i*tau/12),y-.018,c+.62*r*sin(i*tau/12)) for i in range(12)],weiss)
    def saeule(f, u, v, z0, z1, r=.075):
        """A stout Russian column with a melon in the middle."""
        h = z1-z0
        lathe(f,u,v,[(z0,1.5*r),(z0+.07*h,1.5*r),(z0+.08*h,r),(z0+.38*h,r),(z0+.42*h,1.35*r),(z0+.5*h,1.6*r),(z0+.58*h,1.35*r),(z0+.62*h,r),
                     (z0+.9*h,r),(z0+.92*h,1.5*r),(z1,1.6*r)],hell,10)
    def kuppel(f, u, v, w, r, h, trommel, fenster_, quer=True):
        """A drum with arched windows between little columns, and the onion with its cross."""
        n = 2*fenster_
        lathe(f,u,v,[(w,1.14*r),(w+.06*trommel,1.14*r),(w+.08*trommel,r),(w+.84*trommel,r)],ziegel,n,pi/n)
        for i in range(fenster_):
            q = Riss(f,u,v,0,i*tau/fenster_)
            b = 2*r*sin(pi/n)
            bogenfenster(q,0,-r*cos(pi/n),w+.2*trommel,.52*b,.52*trommel,glas=licht(.8),b=.024 if r < .4 else .032)
            q = Riss(f,u,v,0,(i+.5)*tau/fenster_)
            q.vertical(0,-1.03*r,w+.08*trommel,w+.8*trommel,.07*r+.006,hell,n=6)
            q.face([(-.1*r,-1.02*r,w+.735*trommel),(.1*r,-1.02*r,w+.735*trommel),(.1*r,-1.02*r,w+.82*trommel),(-.1*r,-1.02*r,w+.82*trommel)],blau)
        lathe(f,u,v,[(w+.82*trommel,1.06*r),(w+.86*trommel,1.17*r),(w+.93*trommel,1.17*r),(w+.96*trommel,1.27*r),(w+trommel,1.27*r)],hell,n,pi/n)
        dreh(gold,f,u,v,w+trommel,ZWIEBEL,1.5*r,h,32 if r > .4 else 24,24 if r > .4 else 18)
        kreuz(f,u,v,w+trommel+.985*h,.62 if r > .4 else .38)

    # Base, body and its bands.
    quader(k,-A-.2,A+.2,-A-.1,A+.1,-.05,.16,'Sandstein grau')
    quader(k,-A-.1,A+.1,-A-.05,A+.05,.16,sockel,hell)
    koerper(k,-A,A,-A,A,sockel,sims)
    frieze(k,0,0,[(sims-.06,2*A+.04,2*A+.04),(sims,2*A+.2,2*A+.2),(sims+.09,2*A+.34,2*A+.34),(sims+.15,2*A+.3,2*A+.3)],hell)
    for i,q in enumerate(seiten(k,0,0)):
        y = -A
        for a in (-1.2,1.2):
            saeule(q,a,y-.02,sockel,2.02,.085)
        for z in (.86,1.02):
            quader(q,-A-.012,A+.012,y-.014,y+.01,z,z+.05,hell)
        kacheln(q,-A,A,y-.008,2.06,2.38,3,raute)
        quader(q,-A-.02,A+.02,y-.03,y+.01,2.,2.05,hell)
        quader(q,-A-.02,A+.02,y-.03,y+.01,2.385,2.44,hell)
        if i%2:
            # The short arms of the cross.
            quader(q,-1.06,1.06,-A-.34,-A,-.05,sockel,hell)
            koerper(q,-1.,1.,-A-.28,-A,sockel,1.93)
            quader(q,-1.07,1.07,-A-.35,-A,1.93,1.99,hell)
            q.face([(-1.05,-A-.33,1.992),(1.05,-A-.33,1.992),(1.05,-A,2.05),(-1.05,-A,2.05)],'Kupfer')
        if i == 1:
            # Three arched windows in the southern arm, between half columns.
            y -= .28
            for a in (-.6,0.,.6):
                bogenfenster(q,a,y,.98,.24,.8,glas=licht(.85),b=.045)
                saum(q,[(a+x,w) for x,w in spiegel(KIEL,.19,1.74,.2)],[(a+x,w) for x,w in spiegel(KIEL,.27,1.74,.28)],y-.04,.04,hell)
            for a in (-.3,.3):
                saeule(q,a,y-.01,sockel+.05,1.9,.05)
            kacheln(q,-.95,.95,y-.008,.56,.8,2,floral)
            for a in (-.86,.86):
                bluete(q,a,y-.012,1.5,.085)
        # Two tiers of keel-arched gables carry the drum.
        for a in (-.82,0.,.82):
            kiel(q,a,-A-.04,sims+.15,.42,.5,.3,blau if a else 'Nachtblau')
        for a in (-.42,.42):
            kiel(q,a,-.86,sims+.56,.41,.48,.26,'Nachtblau')
    quader(k,-1.02,1.02,-1.02,1.02,sims+.1,sims+.52,'Kupfer')
    quader(k,-.66,.66,-.66,.66,sims+.5,sims+.98,'Kupfer')
    kuppel(k,0,0,sims+.86,.56,1.42,.92,8)

    # The narthex with its bell turret.
    V = -A-1.02
    quader(k,-.92,.92,V,-A,-.05,.3,'Sandstein grau')
    koerper(k,-.86,.86,V,-A,.3,1.98)
    for s in (1,-1):
        q = Riss(k,0,0,0,s*pi/2)
        bogenfenster(q,s*(V-A)/2,-.86,.9,.24,.74,glas=licht(.85),b=.045)
        kacheln(q,*sorted((s*V,s*-A)),-.868,1.72,1.92,2,raute)
    for a in (-.74,.74):
        bluete(k,a,V-.012,1.5,.1)
        kacheln(k,a-.1,a+.1,V-.012,1.7,1.9,2,raute)
    frieze(k,0,(V-A)/2,[(1.96,1.76,1.08),(2.03,1.94,1.2),(2.1,1.9,1.16)],hell)
    kiel(k,0,V-.05,2.08,.8,.72,.16,'Nachtblau')
    tonne(k,spiegel(KIEL,.74,2.06,.66),V+.1,-A,'Kupfer')
    quader(k,-.34,.34,V+.18,V+.86,2.2,2.72,ziegel)
    frieze(k,0,V+.52,[(2.7,.72,.72),(2.76,.82,.82),(2.8,.78,.78)],hell)
    kuppel(k,0,V+.52,2.78,.27,.7,.52,6)

    # The open porch: two stout columns, a double arch with a pendant, steps down to the basin.
    P = V-.92
    quader(k,-.92,.92,P-.08,V,-.05,.34,'Sandstein grau')
    quader(k,-.88,.88,P-.06,V,.34,sockel,'Platten hell')
    for s in (-1,1):
        saeule(k,s*.74,P+.06,sockel,1.42,.105)
        saeule(k,s*.74,V-.06,sockel,1.42,.08)
        quader(k,*sorted((s*.62,s*.86)),P-.02,V,1.42,1.6,hell)
        quader(k,*sorted((s*.66,s*.82)),P+.18,V-.1,sockel,.72,hell)
    aussen_ = [(-.86,1.58),(.86,1.58)]+spiegel(KIEL,.86,1.58,1.02)[1:-1]
    polygon(k,aussen_,P-.02,.2,ziegel)
    saum(k,spiegel(KIEL,.8,1.58,.96),spiegel(KIEL,.94,1.58,1.12),P-.06,.26,hell)
    tonne(k,spiegel(KIEL,.9,1.56,1.07),P+.18,V,'Kupfer')
    # The double arch, drawn as two dark openings with rolled borders, and the mosaic on gold above.
    for s in (-1,1):
        archivolt(k,s*.33,P-.05,1.44,.24,.24,.07,.24,hell,10)
        quader(k,*sorted((s*.6,s*.66)),P-.05,P+.17,1.42,1.6,hell)
    lathe(k,0,P+.06,[(1.2,.02),(1.26,.07),(1.34,.05),(1.44,.09),(1.5,.06)],gelb,8)
    ring_ = [(.3*cos(i*tau/20),2.02+.3*sin(i*tau/20)) for i in range(20)]
    k.face([(u,P-.034,w) for u,w in ring_],gelb)
    k.face([(.84*u,P-.04,2.02+.84*(w-2.02)) for u,w in ring_],'Blattgold')
    k.face([(.13*cos(i*tau/12),P-.046,1.93+(.2 if i < 7 else .09)*sin(i*tau/12)) for i in range(12)],'9c3a35')
    k.face([(.062*cos(i*tau/10),P-.05,2.15+.075*sin(i*tau/10)) for i in range(10)],'e6bd93')
    quader(k,-.42,.42,V-.03,V+.02,sockel,1.28,'Bronzetür')
    archivolt(k,0,V-.05,1.28,.42,.34,.08,.06,gelb,12)
    arch(k,0,V-.032,1.2,.84,.42,.34,'Bronzetür',10)
    for s in (-1,1):
        k.face([(s*.21-.12,V-.038,.62),(s*.21+.12,V-.038,.62),(s*.21+.12,V-.038,1.2),(s*.21-.12,V-.038,1.2)],'honey')
    treppe(k,-.72,.72,P-.98,P-.08,-.02,sockel,6,'Platten hell')
    for s in (-1,1):
        a0, a1 = sorted((s*.72,s*.92))
        prisma(k,a0,a1,[(P-1.05,-.05),(P-.08,-.05),(P-.08,.62),(P-1.05,.18)],hell)
        k.block(s*.82,P-1.06,.2,.27,.27,.5,'Sandstein grau')
        lathe(k,s*.82,P-1.06,[(.45,.08),(.5,.05),(.86,.035),(.88,.08),(.93,.1)],'Eisen',8)
        lathe(k,s*.82,P-1.06,[(.93,.075),(1.06,.095),(1.12,.03)],'opal',8)

    # The apse in the east under the third dome.
    lathe(k,0,A,[(-.05,1.02),(.36,1.02),(.38,.94),(1.9,.94)],ziegel,24)
    lathe(k,0,A,[(1.88,.96),(1.95,1.08),(2.04,1.12),(2.08,1.08)],hell,24)
    lathe(k,0,A,[(2.07,1.05),(2.3,.86),(2.52,.4),(2.56,.3)],'Kupfer',24)
    for a in (.42,1.1):
        q = Riss(k,0,A,0,pi/2+a)
        bogenfenster(q,0,-.935,.86,.22,.78,glas=licht(.85),b=.045)
    for i in range(24):
        q = Riss(k,0,A,0,(i+.5)*tau/24)
        t, y = .94*sin(pi/24), -.94*cos(pi/24)-.006
        for j,m in enumerate((blau,(gelb,weiss)[i%2])):
            q.face([(-.92*t,y,1.68+.095*j),(.92*t,y,1.68+.095*j),(.92*t,y,1.765+.095*j),(-.92*t,y,1.765+.095*j)],m)
    kuppel(k,0,A+.12,2.42,.25,.64,.5,6)
    p.draw('Russische Kapelle',0,0,0)


russische_kapelle()
mesh('Goldkuppeln',gold[0],gold[1],'Blattgold',True)

# --- The artists' colony ----------------------------------------------------------------------------------------------
group('17  •  Künstlerhäuser')
haeuser = city_parts()
OMEGA = [(cos(a),sin(a)) for a in (radians(-32+i*122/11) for i in range(12))]


def baukoerper(f, b, t, h, m, sockel=1.5, sims='Sandstein hell'):
    """Walls around the origin with a base that reaches into the slope and a thin cornice."""
    quader(f,-b-.05,b+.05,-t-.05,t+.05,-sockel,.14,'Kunststein')
    quader(f,-b,b,-t,t,.14,h,m)
    if sims:
        quader(f,-b-.05,b+.05,-t-.05,t+.05,h-.07,h,sims)


def walm(f, b, t, w, h, m, ueber=.17, *, schwung=.16, u=0., v=0.):
    """A tall hipped roof with a slight kick at the eaves."""
    a, c = b+ueber, t+ueber
    k = min(a,c)
    frieze(f,u,v,[(w-.05,2*a,2*c),(w,2*a,2*c),(w+schwung,2*(a-.34*k),2*(c-.34*k)),(w+h,2*max(.03,a-.93*k),2*max(.03,c-.93*k))],m)


def sattel(f, b, y0, y1, w, h, m, ueber=.14, dicke=.07):
    """Two slopes from the front y0 to the back y1, with the ridge along v."""
    a = b+ueber
    k = w-h*ueber/b
    for s in (-1,1):
        q = [(0,y0,w+h),(s*a,y0,k),(s*a,y1,k),(0,y1,w+h)]
        platte(f,q if s < 0 else q[::-1],dicke,m)


def schornstein(f, u, v, w0, w1, m='Klinker'):
    f.block(u,v,(w0+w1)/2,.2,.25,w1-w0,m)
    f.block(u,v,w1,.25,.3,.05,'Kunststein')
    for s in (-1,1):
        f.vertical(u,v+.06*s,w1,w1+.11,.035,'terracotta',n=6)


def gaube(f, u, y, w, b, h, m, tief=.6, rahmen='Rahmen'):
    """A dormer with a small hipped roof."""
    quader(f,u-b/2,u+b/2,y,y+tief,w,w+h,'Putz weiß')
    fenster(f,u,y,w+.06,b-.12,h-.12,teile=2,rahmen=rahmen,bank=None)
    frieze(f,u,y+tief/2-.03,[(w+h-.02,b+.14,tief+.14),(w+h+.02,b+.14,tief+.14),(w+h+.2,.06,max(.06,tief-.2))],m)


def reihe(f, y, w, b, h, stellen, **mehr):
    for u in stellen:
        fenster(f,u,y,w,b,h,**mehr)


def schweifgiebel(f, form, halb, y, w, h, wand_, rand_, dach, tiefe, breit=.07):
    """A curved gable with a coloured border, and the roof that follows it."""
    linie_ = spiegel(form,halb,w,h)
    polygon(f,[(-halb,w-.02),(halb,w-.02)]+linie_[1:-1],y,.14,wand_)
    saum(f,linie_,spiegel(form,halb+breit,w-.01,h+breit),y-.04,.2,rand_)
    tonne(f,spiegel(form,halb-.02,w-.02,h-.03),y+.13,y+tiefe,dach)


def tuer(f, u, y, w, b, h, m='Holz', rund=False):
    f.block(u,y-.02,w+h/2,b,.04,h,m)
    fenster(f,u,y-.04,w+.55*h,.6*b,.32*h,teile=1,rahmen=m,glas='honey',bank=None,b=.02)
    if rund:
        archivolt(f,u,y-.07,w+h,.5*b,.5*b,.06,.07,'Sandstein hell',10)
        arch(f,u,y-.03,w+h-.01,b,.5*b,.5*b,'honey',10)
    for s in (-1,1):
        f.block(u+s*(b/2+.035),y-.035,w+h/2,.07,.07,h,'Sandstein hell')
    f.block(u,y-.19,w-.05,b+.3,.38,.1,'Kunststein')
    f.block(u,y-.32,w-.13,b+.46,.64,.1,'Kunststein')


def haus_olbrich(f):
    """White walls with a band of blue and white tiles, a tall roof that reaches much lower on one side, hips cut at half height."""
    b, t, h = 1.42, 1.22, 1.62
    quader(f,-b-.05,b+.05,-t-.05,t+.05,-2.2,.14,'Kunststein')
    # Ridge along u behind the middle: a long slope to the south, a short one to the north.
    a, vorn, hint = b+.16, (-t-.24,1.22), (t+.16,1.86)
    first, w2, k = (.34,3.12), 2.42, .72
    schnitt = lambda p: p[0]+(first[0]-p[0])*(w2-p[1])/(first[1]-p[1])
    for p,s in ((vorn,1),(hint,-1)):
        q = [(-a,p[0],p[1]),(a,p[0],p[1]),(a,schnitt(p),w2),(k,*first),(-k,*first),(-a,schnitt(p),w2)]
        platte(f,q[::s],.07,'Ziegel')
    for s in (-1,1):
        q = [(s*a,schnitt(hint),w2),(s*a,schnitt(vorn),w2),(s*k,*first)]
        platte(f,q[::-1] if s > 0 else q,.06,'Ziegel')
    f.tube((-k,first[0],first[1]),(k,first[0],first[1]),.045,'Ziegel dunkel',n=6)
    prisma(f,-b,b,[(-t,.14),(t,.14),(t,1.74),(schnitt(hint)-.09,w2-.05),(schnitt(vorn)+.09,w2-.05),(-t,1.34)],'Putz weiß')
    muster = lambda i,j: ('Kachel blau','Kachel hell')[(i+j)%2] if j != 1 else ('Kachel hell','Kachel blau')[i%4 == 0]
    for q,l in ((Riss(f),b),(Riss(f,0,0,0,-pi/2),t),(Riss(f,0,0,0,pi/2),t)):
        y = -(t if l == b else b)
        kacheln(q,-l,l,y-.01,.66,.96,3,muster)
        quader(q,-l-.01,l+.01,y-.03,y+.01,.62,.65,'Rahmen blau')
        quader(q,-l-.01,l+.01,y-.03,y+.01,.97,1.,'Rahmen blau')
        reihe(q,y,.2,.3,.36,(-.62*l,.05*l,.66*l),rahmen='Rahmen blau',teile=2)
        reihe(q,y,1.06,.26,.34,(-.6*l,-.1*l,.45*l) if l == b else (-.5*l,.1*l,.55*l),rahmen='Rahmen blau',teile=2)
    for s in (-1,1):
        q = Riss(f,0,0,0,s*pi/2)
        fenster(q,s*.2,-b,1.72,.5,.44,teile=3,rahmen='Rahmen blau')
    gaube(f,-.35,-.86,1.62,.72,.42,'Ziegel',.7,'Rahmen blau')
    schornstein(f,.5,.62,2.4,3.42)
    q = Riss(f,-b,-.2,0,-pi/2)
    tuer(q,.52,0,.14,.38,.78,'Rahmen blau',True)


def haus_behrens(f):
    """White walls between ribs of dark clinker and green glaze, swept gables on every side, a steep red roof."""
    b, h = 1.36, 1.66
    baukoerper(f,b,b,h,'Putz weiß',2.)
    walm(f,b,b,h,1.75,'Ziegel',.2,schwung=.2)
    for i,q in enumerate((Riss(f),Riss(f,0,0,0,-pi/2),Riss(f,0,0,0,pi/2))):
        for u in (-b+.07,-.62,.62,b-.07):
            quader(q,u-.055,u+.055,-b-.05,-b+.01,.14,h-.07,'Klinker')
            quader(q,u-.018,u+.018,-b-.068,-b-.045,.2,h-.1,'Kachel grün')
        schweifgiebel(q,WELLE,.92,-b-.12,h-.02,1.34,'Putz weiß','Kachel grün','Ziegel',1.25,.08)
        for u in (-.5,.5):
            quader(q,u-.035,u+.035,-b-.15,-b-.115,h,h+.3,'Klinker')
        reihe(q,-b,.24,.42,.56,(0.,),rahmen='Rahmen grün',teile=3)
        reihe(q,-b,.24,.28,.52,(-.98,.98),rahmen='Rahmen grün')
        reihe(q,-b,1.02,.28,.42,(-.98,-.3,.3,.98),rahmen='Rahmen grün')
        reihe(q,-b-.12,h+.12,.26,.42,(-.17,.17),rahmen='Rahmen grün',teile=1)
        kacheln(q,-.5,.5,-b-.128,h+.66,h+.75,1,lambda i,j: 'Kachel grün')
    schornstein(f,.5,.5,2.6,3.5)


def haus_glueckert(f):
    """The large house: cream walls, a great round gable over an arched window, gilded ornament and a green roof."""
    b, t, h = 1.72, 1.4, 1.72
    baukoerper(f,b,t,h,'Putz creme',2.)
    walm(f,b,t,h,1.3,'Schiefer',.16)
    q = Riss(f)
    rund = [(1.,0.),(1.,.12)]+[(.95*c,.16+.84*s) for c,s in BOGEN]
    schweifgiebel(q,rund,1.08,-t-.185,h-.04,1.36,'Putz creme','Sandstein hell','Kupfer',1.5,.09)
    quader(q,-1.1,1.1,-t-.172,-t,.14,h-.02,'Putz creme')
    y = -t-.19
    bogenfenster(q,0,y,h+.02,1.04,.86,glas='honey',b=.07)
    for u in (-.26,0.02,.27):
        quader(q,u-.02,u+.02,y-.03,y-.005,h+.05,h+.8,'Rahmen')
    for i in range(9):
        a = pi*(i+.5)/9
        c, s = .8*cos(a), .8*sin(a)
        q.face([(c+.055*cos(j*pi/2+a),y-.008,h+.36+s*.92+.055*sin(j*pi/2+a)) for j in range(4)],'Kachel gold')
    quader(q,-1.12,1.12,y-.04,y+.02,h-.12,h-.06,'Kachel gold')
    reihe(q,y,.3,.3,.62,(-.72,.72),teile=2)
    reihe(q,y,1.12,.3,.4,(-.72,-.24,.24,.72),teile=2)
    tuer(q,0,y,.14,.44,.8,'Bronzetür',True)
    for s in (-1,1):
        reihe(q,-t,.3,.26,.56,(s*1.4,),teile=2)
        reihe(q,-t,1.12,.26,.4,(s*1.4,),teile=2)
        g = Riss(f,0,0,0,s*pi/2)
        reihe(g,-b,.3,.3,.58,(-.85,-.25,.4,.95),teile=2)
        reihe(g,-b,1.12,.3,.4,(-.85,-.25,.4,.95),teile=2)
        kacheln(g,-t,t,-b-.01,.96,1.04,1,lambda i,j: ('Kachel gold','Kachel türkis')[i%2])
        gaube(g,.1,-b+.42,h+.24,.66,.4,'Schiefer',.6)
    schornstein(f,-.7,.5,2.5,3.3,'Putz creme')


def haus_klein(f, wand_='Putz weiß', dach='Ziegel', farbe=('Kachel blau','Kachel hell'), form=GLOCKE, rahmen='Rahmen'):
    """A narrower house with a bell-shaped gable to the garden and a band of tiles under it."""
    b, t, h = 1.12, 1.24, 1.7
    baukoerper(f,b,t,h,wand_,2.)
    sattel(f,b,-t+.06,t+.16,h-.02,1.3,dach)
    schweifgiebel(f,form,b+.02,-t-.062,h-.03,1.5,wand_,'Sandstein hell',dach,.14,.07)
    polygon(f,[(-b,h-.02),(b,h-.02),(0,h+1.2)],t-.12,.12,wand_)
    kacheln(f,-b,b,-t-.01,1.36,1.6,2,lambda i,j: farbe[(i+j)%2])
    reihe(f,-t,.26,.32,.62,(-.7,.0,.7),rahmen=rahmen,teile=2)
    reihe(f,-t-.062,h+.1,.28,.46,(-.42,.0,.42),rahmen=rahmen,teile=2)
    bogenfenster(f,0,-t-.062,h+.78,.28,.36,b=.04)
    for s in (-1,1):
        g = Riss(f,0,0,0,s*pi/2)
        reihe(g,-b,.26,.28,.56,(-.8,-.1,.62),rahmen=rahmen,teile=2)
        reihe(g,-b,1.02,.28,.4,(-.8,-.1,.62),rahmen=rahmen,teile=2)
    schornstein(f,.4,.5,2.2,3.2)


def haus_habich(f):
    """A white cube with a flat roof that reaches far out, a studio and a pergola on top."""
    b, t = 1.26, 1.2
    baukoerper(f,b,t,1.86,'Putz weiß',2.,None)
    quader(f,-b-.34,b+.34,-t-.34,t+.34,1.86,1.96,'Rahmen')
    quader(f,-b-.28,b+.28,-t-.28,t+.28,1.96,1.975,'Beton')
    quader(f,-.2,b-.1,-.3,t-.1,1.96,2.62,'Putz weiß')
    quader(f,-.36,b+.06,-.46,t+.06,2.62,2.69,'Rahmen')
    fenster(f,.45,-.3,2.1,.8,.4,teile=4,bank=None)
    for q,l in ((Riss(f),b),(Riss(f,0,0,0,-pi/2),t),(Riss(f,0,0,0,pi/2),t)):
        y = -(t if l == b else b)
        reihe(q,y,.3,.34,.6,(-.66*l,.05*l,.7*l),teile=2,rahmen='Rahmen grün')
        reihe(q,y,1.24,.3,.42,(-.7*l,-.2*l,.25*l,.72*l),teile=2,rahmen='Rahmen grün')
        kacheln(q,-l,l,y-.01,1.7,1.8,1,lambda i,j: ('Kachel grün','Kachel gold','Kachel grün')[i%3])
        quader(q,-l,l,y-.025,y+.01,1.02,1.06,'Kachel grün')


def haus_keller(f):
    """A tall red roof down to the ground floor, a round bay under its own cap, a yellow frieze."""
    b, t, h = 1.3, 1.22, 1.5
    baukoerper(f,b,t,h,'Putz creme',2.)
    walm(f,b,t,h,1.95,'Ziegel',.24,schwung=.26)
    lathe(f,-b+.1,-t+.1,[(-1.6,.62),(.12,.62),(.14,.56),(2.,.56)],'Putz creme',20)
    lathe(f,-b+.1,-t+.1,[(1.98,.6),(2.06,.72),(2.1,.72),(2.3,.5),(3.05,.05),(3.16,.03)],'Ziegel dunkel',20)
    for a in (-.9,-.2,.5,1.2):
        q = Riss(f,-b+.1,-t+.1,0,-a)
        for w,k in ((.34,.6),(1.2,.5)):
            fenster(q,0,-.553,w,.24,k,teile=1,rahmen='Rahmen grün')
        q.face([(-.18,-.566,1.8),(.18,-.566,1.8),(.18,-.566,1.92),(-.18,-.566,1.92)],'Kachel gold')
    for q,l in ((Riss(f),b),(Riss(f,0,0,0,-pi/2),t),(Riss(f,0,0,0,pi/2),t)):
        y = -(t if l == b else b)
        stellen = (-.1*l,.36*l,.78*l) if q.turn == 0 else (-.78*l,-.36*l,.12*l) if q.turn < 0 else (-.6*l,0.,.6*l)
        reihe(q,y,.3,.3,.58,stellen,teile=2,rahmen='Rahmen grün')
        kacheln(q,-l,l,y-.01,1.2,1.36,2,lambda i,j: ('Kachel gold','Kachel hell','Kachel gold')[(i+j)%3])
        gaube(q,.2*l,y+.46,h+.36,.72,.42,'Ziegel',.6,'Rahmen grün')
    schornstein(f,.3,.36,2.7,3.75)


def haus_deiters(f):
    """The small house at the corner with its pointed turret and a timbered gable."""
    b, t, h = 1.08, 1.02, 1.56
    baukoerper(f,b,t,h,'Putz weiß',2.)
    q = Riss(f,0,0,0,-pi/2)
    sattel(f,b,-t-.16,t+.16,h,1.35,'Schiefer')
    for y in (-t-.008,t-.112):
        polygon(f,[(-b,h-.02),(b,h-.02),(0,h+1.24)],y,.12,'Putz weiß')
    for a,c in (((-.86,h+.18),(.86,h+.18)),((-.52,h+.62),(.52,h+.62)),((-.86,h+.18),(-.1,h+1.06)),((.86,h+.18),(.1,h+1.06)),((0,h+.02),(0,h+1.1)),((-.5,h+.02),(-.5,h+.6)),((.5,h+.02),(.5,h+.6))):
        f.tube((a[0],-t-.02,a[1]),(c[0],-t-.02,c[1]),.04,'Holz',n=4)
    lathe(f,-b+.02,-t+.02,[(-1.6,.5),(.1,.5),(.12,.44),(2.36,.44)],'Putz weiß',16)
    lathe(f,-b+.02,-t+.02,[(2.34,.48),(2.4,.56),(2.44,.56),(2.7,.38),(3.7,.02)],'Schiefer',16)
    lathe(f,-b+.02,-t+.02,[(3.66,.03),(3.72,.06),(3.8,.01)],'Blattgold',8)
    for a in (-.6,.35,1.3):
        g = Riss(f,-b+.02,-t+.02,0,-a)
        for w in (.34,1.16,1.86):
            fenster(g,0,-.434,w,.2,.36,teile=1)
    reihe(f,-t,.3,.3,.56,(.0,.62),teile=2)
    reihe(f,-t,1.02,.28,.38,(.0,.62),teile=2)
    for g,l in ((q,1),(Riss(f,0,0,0,pi/2),-1)):
        reihe(g,-b,.3,.28,.54,(-.55*l,.05*l),teile=2)
        reihe(g,-b,1.02,.28,.38,(-.55*l,.05*l),teile=2)
    schornstein(f,.4,.35,2.3,3.2)


def haus_stadt(f, wand_='Klinker gelb', dach='Schiefer'):
    """A town villa of 1900: three storeys, stone corners, a gabled bay in the middle, a mansard roof with dormers."""
    b, t, h = 1.42, 1.2, 2.2
    baukoerper(f,b,t,h,wand_,2.)
    frieze(f,0,0,[(h-.03,2*b+.24,2*t+.24),(h+.02,2*b+.24,2*t+.24),(h+.72,2*b-.42,2*t-.42),(h+.76,2*b-.36,2*t-.36),(h+1.12,2*b-1.6,.3)],dach)
    for s in (-1,1):
        for y in (-t,t):
            for i in range(7):
                k = .15 if i%2 else .1
                quader(f,*sorted((s*(b+.02),s*(b-k))),*((y-.02,y+.1) if y < 0 else (y-.1,y+.02)),.2+.28*i,.42+.28*i,'Sandstein hell')
    q = Riss(f)
    quader(q,-.52,.52,-t-.22,-t,.14,h+.1,wand_)
    quader(q,-.58,.58,-t-.28,-t+.3,h+.1,h+.17,'Sandstein hell')
    polygon(q,[(-.52,h+.15),(.52,h+.15),(.52,h+.4),(0.,h+1.02),(-.52,h+.4)],-t-.22,.16,wand_)
    saum(q,[(.52,h+.4),(0.,h+1.02),(-.52,h+.4)],[(.62,h+.38),(0.,h+1.13),(-.62,h+.38)],-t-.27,.24,'Sandstein hell')
    platte(q,[(0.,-t-.2,h+1.1),(-.62,-t-.2,h+.36),(-.62,-t+.9,h+.36),(0.,-t+.9,h+1.1)],.05,dach)
    platte(q,[(.62,-t-.2,h+.36),(0.,-t-.2,h+1.1),(0.,-t+.9,h+1.1),(.62,-t+.9,h+.36)],.05,dach)
    bogenfenster(q,0,-t-.22,h+.3,.26,.44,b=.04)
    for w,k in ((.26,.5),(.98,.46),(1.62,.4)):
        fenster(q,0,-t-.22,w,.5,k,teile=3)
        reihe(q,-t,w,.28,k,(-.96,.96),teile=2)
    quader(q,-.5,.5,-t-.58,-t-.2,.84,.9,'Sandstein hell')
    for i in range(13):
        q.vertical(-.47+.94*i/12,-t-.55,.9,1.1,.009,'Eisen',n=4)
    quader(q,-.5,.5,-t-.565,-t-.535,1.09,1.115,'Eisen')
    for s in (-1,1):
        quader(q,*sorted((s*.5,s*.47)),-t-.56,-t-.2,1.09,1.115,'Eisen')
        q.block(s*.36,-t-.34,.76,.09,.26,.16,'Sandstein hell')
        g = Riss(f,0,0,0,s*pi/2)
        for w,k in ((.26,.5),(.98,.46),(1.62,.4)):
            reihe(g,-b,w,.28,k,(-.72,0.,.72),teile=2)
        for u in (-.5,.5):
            gaube(g,u,-b-.1,h+.12,.42,.42,dach,.6)
        gaube(q,s*.98,-t-.1,h+.12,.4,.42,dach,.6)
        schornstein(f,s*.62,.1,h+.9,h+1.7)


def haus_land(f, wand_='Putz creme', dach='Ziegel dunkel'):
    """A country house in the town: a steep timbered gable to the garden, a wooden veranda, a slatted upper floor."""
    b, t, h = 1.3, 1.16, 1.42
    baukoerper(f,b,t,h,wand_,2.,None)
    sattel(f,b,-t-.3,t+.2,h-.03,1.86,dach,.26)
    q = Riss(f)
    for y in (-t-.008,t-.112):
        polygon(q,[(-b,h-.02),(b,h-.02),(0,h+1.74)],y,.12,'Putz weiß')
    y = -t-.02
    for a,c in (((-1.02,h+.36),(1.02,h+.36)),((-.7,h+.78),(.7,h+.78)),((-.36,h+1.24),(.36,h+1.24)),((0,h+.8),(0,h+1.66)),
                *(((x,h+.02),(x,h+.36)) for x in (-.98,-.66,-.33,0.,.33,.66,.98)),*(((s*.44,h+.38),(s*.44,h+.78)) for s in (-1,1)),
                *(((s*.98,h+.38),(s*.6,h+.78)) for s in (-1,1)),*(((s*.6,h+.8),(s*.2,h+1.24)) for s in (-1,1))):
        q.tube((a[0],y,a[1]),(c[0],y,c[1]),.034,'Holz',n=4)
    for s in (-1,1):
        q.tube((s*(b+.24),-t-.3,h-.3),(0,-t-.3,h+1.88),.045,'Rahmen',n=4)
    reihe(q,-t-.008,h+.42,.3,.32,(-.19,.19),teile=2,rahmen='Rahmen grün',bank=None)
    reihe(q,-t-.008,h+.84,.2,.28,(-.14,.14),teile=1,rahmen='Rahmen grün',bank=None)
    reihe(q,-t,.3,.36,.7,(-.85,.85),teile=2,rahmen='Rahmen grün')
    fenster(q,0,-t,.2,.62,.84,teile=4,rahmen='Rahmen grün',glas='honey')
    # The veranda with its lean-to roof.
    for a in (-1.12,-.4,.4,1.12):
        q.block(a,-t-.72,.62,.07,.07,1.1,'Rahmen')
    platte(q,[(-1.24,-t-.84,1.12),(1.24,-t-.84,1.12),(1.24,-t+.02,1.38),(-1.24,-t+.02,1.38)],.05,'Zink')
    for s in (-1,1):
        g = Riss(f,0,0,0,s*pi/2)
        reihe(g,-b,.34,.3,.62,(-.7,0.,.7),teile=2,rahmen='Rahmen grün')
        gaube(g,-.35*s,-b+.2,h+.4,.56,.42,dach,.8,'Rahmen grün')
        gaube(g,.45*s,-b+.2,h+.4,.56,.42,dach,.8,'Rahmen grün')
    schornstein(f,.42,.4,h+.9,h+2.15)


def ernst_ludwig_haus():
    """The studio house: a long white front to the south with the gilded omega portal between two colossal figures."""
    f = Riss(netz(haeuser),7.4,-6.,-.62)
    b, t, h = 5.1, 1.32, 1.66
    quader(f,-b-.06,b+.06,-t-.06,t+.06,-2.,.0,'Kunststein')
    quader(f,-b,b,-t,t,.0,h,'Putz weiß')
    # A shallow roof with wide eaves, the studios have their glass on the other side.
    frieze(f,0,0,[(h-.02,2*b+.5,2*t+.56),(h+.05,2*b+.5,2*t+.56),(h+.55,2*b-1.6,.24)],'Zink')
    for i in range(27):
        u = -b+.2+(2*b-.4)*i/26
        quader(f,u-.03,u+.03,-t-.24,-t,h-.1,h-.02,'Rahmen')
    quader(f,-b-.01,b+.01,-t-.03,-t,1.16,1.2,'Kachel gold')
    for s in (-1,1):
        for g in range(4):
            for i in range(3):
                fenster(f,s*(1.62+.95*g+.27*(i-1)),-t,.78,.2,.3,teile=1,rahmen='Rahmen blau',b=.022)
        for g in range(3):
            fenster(f,s*(2.1+1.2*g),-t,.16,.42,.26,teile=3,b=.022)
    # The omega: a deep horseshoe arch filled with gilded ornament.
    y, r, c = -t-.12, .8, .86
    quader(f,-1.12,1.12,y,-t,.0,h-.1,'Putz weiß')
    inn = [(r*a,c+r*q) for a,q in OMEGA]
    inn += [(-u,w) for u,w in inn[-2::-1]]
    f.face([(u,y-.006,w) for u,w in inn],'Kachel gold')
    saum(f,inn,[(1.16*u,c+1.16*(w-c)) for u,w in inn],y-.07,.07,'Sandstein hell')
    for i in range(7):
        a = pi*(i+.5)/7
        f.face([(.6*cos(a)+.075*cos(j*pi/4),y-.014,c+.6*sin(a)+.075*sin(j*pi/4)) for j in range(8)],('Kachel hell','Kachel blau')[i%2])
    quader(f,-.36,.36,y-.05,y-.004,.0,.98,'Bronzetür')
    for s in (-1,1):
        f.face([(s*.17-.12,y-.056,.2),(s*.17+.12,y-.056,.2),(s*.17+.12,y-.056,.9),(s*.17-.12,y-.056,.9)],'honey')
        # Man and woman, more than three times life size.
        u, v = s*1.36, y-.42
        f.block(u,v,-.3,.5,.44,.9,'Kunststein')
        rings(f,[[(u+a*cos(j*pi/4)+d_,v+.8*a*sin(j*pi/4),w) for j in range(8)] for w,a,d_ in
                 ((.15,.15,0),(.5,.13,.01*s),(.72,.15,.02*s),(.98,.17,.02*s),(1.08,.09,.02*s),(1.14,.055,.02*s))],'Sandstein grau')
        lathe(f,u+.02*s,v,[(1.12,.05),(1.18,.085),(1.27,.08),(1.32,.03)],'Sandstein grau',8)
        f.tube((u-.15,v,1.02),(u-.18,v-.05,.62),.045,'Sandstein grau',.035,5)
        f.tube((u+.17,v,1.02),(u+.2,v-.05,.62),.045,'Sandstein grau',.035,5)
    treppe(f,-1.05,1.05,y-1.5,y-.1,-1.3,.0,12,'Platten hell')
    for s in (-1,1):
        prisma(f,*sorted((s*1.05,s*1.21)),[(y-1.62,-1.9),(y-.1,-1.9),(y-.1,.1),(y-1.62,-1.2)],'Kunststein')
        f.block(s*1.13,y-1.66,-1.45,.26,.26,.7,'Kunststein')
        lathe(f,s*1.13,y-1.66,[(-1.1,.07),(-1.05,.05),(-.97,.12),(-.87,.15),(-.83,.12)],'Sandstein hell',10)
    # Standing seams on the zinc roof.
    for i in range(21):
        a = -1.+.1*i
        for s in (-1,1):
            f.tube((a*(b+.24),s*(t+.27),h+.055),(a*(b-.8),s*.12,h+.555),.016,'Zink',n=3)
    # The western end with its door.
    q = Riss(f,-b,0,0,-pi/2)
    tuer(q,.35,0,.02,.36,.8,'Rahmen blau')
    reihe(q,0,.3,.3,.52,(-.7,-.2,.95),teile=2,rahmen='Rahmen blau')
    reihe(q,0,1.24,.26,.28,(-.8,-.3,.3,.85),teile=2,rahmen='Rahmen blau')


ernst_ludwig_haus()


from city_plots import Plots  # keeps trees and people out of the houses
grundstuecke = Plots()
MASSE = {haus_olbrich:(1.42,1.22), haus_behrens:(1.36,1.36), haus_glueckert:(1.72,1.4), haus_klein:(1.12,1.24), haus_habich:(1.26,1.2), haus_keller:(1.3,1.22), haus_deiters:(1.08,1.02), haus_stadt:(1.42,1.42), haus_land:(1.3,1.16)}
hoefe = city_parts()


def terrasse(f, b, t, tief, seite_=1, breit=.82):
    """A paved terrace before the garden front: retaining wall, low parapet, steps at one side down to the lawn."""
    a, v0 = breit*b, -t-tief
    quader(f,-a,a,v0,-t-.05,-1.7,.03,'Kunststein')
    quader(f,-a+.1,a-.1,v0+.1,-t-.05,.03,.045,'Platten')
    offen = -t-.42 if seite_ else None
    quader(f,-a,a,v0,v0+.09,.03,.24,'Kunststein')
    quader(f,-a-.02,a+.02,v0-.02,v0+.11,.24,.275,'Sandstein hell')
    for s in (-1,1):
        u0, u1 = sorted((s*a,s*(a-.09)))
        ende = -t-.52 if s == seite_ else -t-.05
        quader(f,u0,u1,v0+.09,ende,.03,.24,'Kunststein')
        quader(f,u0-.02,u1+.02,v0+.11,ende,.24,.275,'Sandstein hell')
    s = seite_
    for i in range(7):
        u0, u1 = sorted((s*(a+.13*(6-i)),s*(a+.13*(7-i))))
        quader(f,u0,u1,-t-.5,-t-.07,-1.3,.03-.095*(7-i),'Platten hell')
    # Table and chairs, a bed of roses at the foot of the wall.
    f.vertical(-.35*a*s,v0+.42,.045,.17,.02,'Rahmen',n=6)
    lathe(f,-.35*a*s,v0+.42,[(.17,.13),(.185,.13)],'Rahmen',10)
    for i in range(3):
        q = i*tau/3+.4
        f.block(-.35*a*s+.21*cos(q),v0+.42+.21*sin(q),.09,.09,.09,.09,'Holz')


fuss = []         # places at the foot of the terraces for shrubs


def setze(haus, e, n, blick, *, seite_=1, tief=.95, art=None, w=None):
    """A house in the grid of the hill, its garden front towards the bearing blick (0 east, 90 north), its floor above the slope."""
    x, d = ort(e,n)
    b, t = MASSE[art or haus]
    turn = BLICK+radians(blick)+pi/2
    c, s = cos(turn), sin(turn)
    w = (max(boden(x+c*u-s*v,d+s*u+c*v) for u in (-b,b) for v in (-t,t))+.08) if w is None else w
    haus(Riss(haeuser,x,d,w,turn))
    grundstuecke.reserve(x,d,2*b+.5,2*t+.5,turn,fixed=True)
    if tief:
        terrasse(Riss(hoefe,x,d,w,turn),b,t,tief,seite_)
        v = -t-.5*tief-.2
        grundstuecke.reserve(x-s*v,d+c*v,1.8*b+1.,tief+.4,turn,fixed=True)
        fuss.extend((x+c*u-s*(-t-tief-.26),d+s*u+c*(-t-tief-.26)) for u in (-.7*b,-.32*b,.1*b,.5*b))
    return x, d, w


def kranz(winkel, s):
    """A place s metres outside the edge round the south-western corner, by its bearing in the grid."""
    return W0+ECK+(s+ECK)*cos(radians(winkel)), S0+ECK+(s+ECK)*sin(radians(winkel))


def getoent(haus, *mehr):
    return lambda f: haus(f,*mehr)


GARTENHAUS = 12.2
setze(haus_olbrich,-1.6,-6.35,270.,tief=.8,w=-.42)
setze(haus_glueckert,-7.1,S0-GARTENHAUS-.1,270.)
setze(haus_behrens,*kranz(260.,GARTENHAUS),262.,seite_=-1)
setze(haus_keller,*kranz(217.,GARTENHAUS+.1),225.)
setze(haus_klein,*kranz(199.,GARTENHAUS),205.,seite_=-1)
setze(haus_deiters,-1.6,S0-GARTENHAUS,270.)
setze(haus_habich,3.2,S0-GARTENHAUS-.1,270.,seite_=-1)
setze(getoent(haus_klein,'Putz creme','Ziegel dunkel',('Kachel grün','Kachel gold'),WELLE,'Rahmen grün'),8.4,S0-GARTENHAUS,270.,art=haus_klein)
setze(getoent(haus_klein,'Putz weiß','Ziegel',('Kachel türkis','Kachel hell'),GLOCKE,'Rahmen blau'),W0-GARTENHAUS-.1,3.4,180.,art=haus_klein)
setze(haus_glueckert,W0-GARTENHAUS-.3,8.8,180.)
# A second row below the lower road.
UNTERHALB = 22.6
setze(haus_land,*kranz(208.,UNTERHALB),214.,seite_=-1)
setze(getoent(haus_klein,'Putz creme','Ziegel',('Kachel gold','Kachel hell'),WELLE,'Rahmen grün'),*kranz(222.5,UNTERHALB+.4),226.,art=haus_klein)
setze(haus_stadt,*kranz(237.,UNTERHALB+.2),238.)
setze(getoent(haus_land,'Putz weiß','Ziegel'),*kranz(251.5,UNTERHALB),250.,art=haus_land,seite_=-1)
setze(getoent(haus_stadt,'Putz grau','Schiefer'),*kranz(266.,UNTERHALB+.2),266.,art=haus_stadt)
setze(getoent(haus_klein,'Putz weiß','Ziegel dunkel',('Kachel blau','Kachel hell'),GLOCKE,'Rahmen blau'),-7.6,S0-UNTERHALB,268.,art=haus_klein)
setze(haus_keller,-1.4,S0-UNTERHALB,272.)
setze(haus_habich,4.8,S0-UNTERHALB-.2,270.,seite_=-1)
haeuser.draw('Künstlerhäuser',0,0,0)
hoefe.draw('Gartenterrassen',0,0,0)

# Walls along the upper road, hedges between the gardens, a hedge along the lower road.
vorgarten = lambda q: vorn_(q) and round(7.*(q[2]+.13*(q[0]+q[1])))%4 > 0
band(stein,9.36,9.5,.24,'Kunststein',wo=vorgarten)
band(gruen,15.95,16.3,.34,'Hecke',wo=lambda q: vorn_(q) and round(5.*(q[2]+.17*(q[0]-q[1]))+1)%5 > 0)
band(gruen,19.15,19.5,.32,'Hecke',wo=lambda q: vorn_(q) and round(6.*(q[2]+.19*(q[0]-q[1]))+1)%4 > 0)


def zaun(a, b, h=.3, m='Hecke'):
    """A hedge down the slope between two gardens, from (e, n) to (e, n)."""
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.7))
    linie(gruen,[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)],.24,h,m)


for w in (191.5,208.,227.,250.5):
    zaun(kranz(w,9.9),kranz(w,15.7))
for w in (215.,230.,244.,259.):
    zaun(kranz(w,19.7),kranz(w,29.))
for e in (-10.6,-4.2,.9,5.9,10.6):
    zaun((e,S0-9.9),(e,S0-15.7))
for e in (-11.2,-4.6,1.6,8.4):
    zaun((e,S0-19.7),(e,S0-29.))
for n in (.8,6.2,11.6):
    zaun((W0-9.9,n),(W0-15.7,n))


def pfad(punkte, breite, m='Kies', lift=.03):
    """A footpath through (e, n) points, rounded and laid on the slope."""
    p = [ort(*q) for q in punkte]
    p = [p[0]]+p+[p[-1]]
    zug = []
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        k = max(2,round(hypot(c[0]-b[0],c[1]-b[1])/.35))
        for i in range(k):
            t = i/k
            zug.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in (0,1)))
    zug.append(p[-1])
    vs = []
    for i,(x,d) in enumerate(zug):
        (a,b),(c,e) = zug[max(0,i-1)], zug[min(len(zug)-1,i+1)]
        l = hypot(c-a,e-b)
        for o in (-.5,-.17,.17,.5):
            u, v = x+o*breite*(e-b)/l, d-o*breite*(c-a)/l
            vs.append(xyz(u,v,boden(u,v)+lift))
            wege.append((u,v))
    mesh('Gravel',vs,[(4*i+j,4*i+j+1,4*i+j+5,4*i+j+4) for i in range(len(zug)-1) for j in range(3)],m,True)


wege = []
band(gruen,3.35,3.7,.13,'Rosen',wo=lambda q: 3.25 < q[2] < 4.45)
pfad([(TREPPE[0]-2.6,S0-3.7),(-14.4,S0-4.4),kranz(226.,4.5),kranz(196.,4.3),(W0-3.9,2.2),(W0-5.1,6.4),(W0-6.65,9.4)],.62)
pfad([(TREPPE[0]+2.6,S0-3.7),(-5.2,S0-3.3),(-3.6,-6.5),(-3.15,-6.35)],.6)
pfad([kranz(238.,9.2),kranz(240.5,11.5),kranz(236.5,13.8),kranz(238.5,16.8)],.6)
pfad([(W0+.1,.6),(W0-1.6,1.6),(W0-3.7,2.6)],.5)
pfad([(10.9,S0-9.2),(11.3,S0-12.),(10.8,S0-16.8)],.6)

# --- Gardens and trees ------------------------------------------------------------------------------------------------
group('18  •  Gärten und Bäume')
G = grundstuecke
for e,n,w,l in ((-.5,8.3,11.,11.6),(0.,0.,3.6,3.6),(-3.,0.,3.4,2.6),(-9.6,.1,10.4,4.8),(-13.4,-1.2,4.6,3.2),(-12.,8.,9.8,11.),(TREPPE[0],-6.4,5.4,7.2),(7.4,-6.,10.8,3.4)):
    x, d = ort(e,n)
    G.reserve(x,d,w,l,BLICK,fixed=True)
x, d, _ = am_hang(*BASTION)
G.reserve(x,d,5.6,5.6,BLICK,fixed=True)
baeume = []                       # (x, d, radius) of everything planted


def platz_frei(x, d, r):
    return (G.fits(x,d,1.5*r,1.5*r) and all(hypot(x-a,d-b) > .72*(r+c) for a,b,c in baeume)
            and all(abs(x-a) > .5 or abs(d-b) > .5 or hypot(x-a,d-b) > .42 for a,b in wege))


def auf_strasse(x, d, r=.2):
    s, _ = aussen(*lage(x,d))
    return any(a-r < s < b+r for a,b in (STRASSE,UNTEN))


def pflanze(x, d, h, ton=LINDE, n=300, r=None, art=baum, pruefen=True, **mehr):
    """A tree where there is room for it."""
    q = r or (.36 if art is baum else .24)*h
    if pruefen and (not platz_frei(x,d,q) or auf_strasse(x,d)):
        return False
    baeume.append((x,d,q))
    art(x,d,h,*((q,n,ton) if art is baum else (q,n)),**mehr)
    return True


# Tall trees on the crest behind the hall, a dark ground for the pale walls and the gold.
for e,n,h,ton in ((-7.4,15.2,1.7,DUNKEL),(-5.1,15.6,1.8,LINDE),(-2.9,15.3,2.,DUNKEL),(2.6,15.2,3.2,DUNKEL),(4.6,15.4,2.9,LINDE),(6.4,13.4,3.1,DUNKEL),(7.,11.2,2.9,BLUT),
                  (6.6,9.1,3.2,LINDE),(7.2,6.9,2.9,DUNKEL),(6.5,4.7,3.,HELL),(7.6,2.7,2.8,LINDE),(6.4,.8,2.4,DUNKEL),(8.6,-.6,2.8,LINDE),
                  (-9.8,15.1,2.1,LINDE),(-12.2,15.2,2.,HELL),(-14.6,15.,2.1,DUNKEL),(-16.8,14.8,2.2,LINDE)):
    pflanze(*ort(e,n),h,ton,420,pruefen=False)
# Lindens along the roads, with gaps for the stairs, the houses and the temple.
for e in (-13.6,-4.4,-2.2,2.2,4.6,7.):
    pflanze(*ort(e,S0-6.9),1.7+.14*(round(e*7)%3),(HELL,LINDE)[round(e)%2],460)
for w,s,h in ((187.,6.9,1.9),(204.,9.75,1.6),(231.,9.8,1.8),(246.5,9.8,1.9),(172.,6.9,1.9),(208.5,6.9,1.7)):
    pflanze(*ort(*kranz(w,s)),h,(LINDE,HELL)[round(w)%2],520)
for n in (1.8,4.4,7.,9.6,12.2):
    pflanze(*ort(W0-6.9,n),2.,(LINDE,HELL)[round(n)%2],520)
    pflanze(*ort(W0-9.8,n+1.2),1.8,HELL,460)
# Old trees in groups on the lawn below the grove.
for e,n,h,ton in ((-19.6,11.6,2.9,DUNKEL),(-21.6,9.6,2.6,LINDE),(-19.4,8.6,2.3,BLUT),(-21.2,5.6,2.5,LINDE),(-19.3,4.6,2.,HELL),(-22.,.6,2.5,DUNKEL),(-20.6,-1.8,2.3,LINDE),
                  (-18.4,13.,2.4,HELL),(-18.7,10.2,2.,BLUT),(-20.8,12.9,2.6,LINDE),(-21.9,7.6,2.4,DUNKEL),(-22.1,3.4,2.2,HELL),(-18.6,6.9,1.8,LINDE),(-18.9,-5.6,2.,HELL),(-17.4,-7.6,2.1,LINDE),(-14.6,-9.,1.9,HELL),(-6.,-8.9,1.9,LINDE),(-4.6,-7.4,1.7,HELL),(1.6,-3.9,1.9,LINDE),(.6,-9.1,1.8,DUNKEL),(3.4,-9.4,1.7,HELL)):
    pflanze(*ort(e,n),h,ton,600)
# Gardens round the houses: fruit trees, shrubs in flower, firs.
for _ in range(4000):
    q, s = laub.choice(UMLAUF), laub.choice((laub.uniform(9.9,15.8),laub.uniform(9.9,15.8),laub.uniform(19.6,30.)))
    x, d, z = am_hang(*q,s)
    if not vorn_(q) and s > 19. or not -26. < x < 26. or d < -49.5:
        continue
    r = laub.random()
    if x < 3. and not vorn_(q):
        r *= .4                       # the town and the Waldspirale stay in view
    if r < .4:
        pflanze(x,d,laub.uniform(1.1,1.5) if x < 3. and not vorn_(q) else laub.uniform(1.3,2.3) if s < 19 else laub.uniform(1.7,3.1),laub.choice((LINDE,HELL,HELL,DUNKEL,LINDE,BLUT)),250)
    elif r < .46:
        pflanze(x,d,laub.uniform(1.9,2.9),n=170,art=tanne)
    elif platz_frei(x,d,.3) and not auf_strasse(x,d,.1):
        k = laub.uniform(.2,.4)
        baeume.append((x,d,k))
        strauch(x,d,k,laub.choice((LINDE,HELL,DUNKEL)),46,bluete=laub.choice((None,None,(15,16),(17,17,16),(18,),(15,))))
for i,(x,d) in enumerate(fuss):
    if not auf_strasse(x,d,.15):
        strauch(x,d,laub.uniform(.22,.34),laub.choice((LINDE,HELL)),70,bluete=((15,16),(17,16),None,(18,),(15,))[i%5])
# Loose shrubs on the lawn below the wall.
for e,n,r,b in ((-12.4,-4.9,.4,(17,)),(-11.8,-5.6,.32,(16,17)),(-6.6,-5.,.42,(15,16)),(-6.,-5.9,.34,(17,)),(-3.6,-4.7,.4,(18,)),(-2.8,-5.4,.3,(16,)),(-13.6,-7.4,.4,(15,)),
                (-19.2,.6,.4,(16,17)),(-18.6,1.8,.3,(15,)),(-18.4,6.4,.36,(17,))):
    x, d = ort(e,n)
    if platz_frei(x,d,r):
        strauch(x,d,r,HELL,130,bluete=b)

# --- The town ---------------------------------------------------------------------------------------------------------
group('19  •  Waldspirale')


def waldspirale():
    """The apartment house of the year 2000: a horseshoe that climbs from the ground to twelve storeys, banded like layers of
    earth, no two windows alike, meadow and trees on the sloping roof, gilded onions on the towers. Front towards -v."""
    p, r = city_parts(), Random(105)
    R, B, H = 1.62, .5, 1.95
    # Middle line: from the low end at the front left round the back to the high end at the front right.
    weg = [(-R,-1.9+.19*i) for i in range(10)]+[(-R*cos(pi*i/26),R*sin(pi*i/26)) for i in range(27)]+[(R,-.19*i) for i in range(1,9)]
    n = len(weg)
    lang = [0.]
    for (a,b),(c,e) in zip(weg,weg[1:]):
        lang.append(lang[-1]+hypot(c-a,e-b))
    def rand(i, o):
        a, b = weg[max(0,i-1)], weg[min(n-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1])
        return weg[i][0]+o*(b[1]-a[1])/l, weg[i][1]-o*(b[0]-a[0])/l
    hoch = lambda i: .12+H*stufe(.04+.96*(lang[i]/lang[-1])**1.12)+.05*sin(5.*lang[i])
    toene = 'd8905a e9c07e b5573d f0dcb4 c97a4e e2ab6a a8604a f3e4c6 d59a6c bf6a45 ecc994 9c5444 e6b27a f1dbb0'.split()
    welle = lambda j, l: .15*j+.045*sin(2.1*l+.8*j)+.03*sin(4.7*l-1.3*j)
    def wand(punkte, hs, ls):
        """A wall in wavy bands of colour, cut off by the slope of the roof."""
        for (a,b),(c,e),h,k,l,m in zip(punkte,punkte[1:],hs,hs[1:],ls,ls[1:]):
            for j in range(-3,16):
                u0, u1, o0, o1 = min(h,welle(j,l)), min(k,welle(j,m)), min(h,welle(j+1,l)), min(k,welle(j+1,m))
                if o0-u0 > .001 or o1-u1 > .001:
                    p.face([(a,b,u0),(c,e,u1),(c,e,o1),(a,b,o0)],toene[(j+3)%len(toene)])
    for s in (-1,1):
        zug = [rand(i,s*B) for i in range(n)]
        hs, ls = [hoch(i) for i in range(n)], [lang[i]+.7*s for i in range(n)]
        # Seen from outside the wall runs counterclockwise, so the outer one is drawn backwards.
        if s < 0:
            zug, hs, ls = zug[::-1], hs[::-1], ls[::-1]
        wand(zug,hs,ls)
        for _ in range(330):
            i = r.randrange(n-1)
            t, (a,b), (c,e) = r.uniform(.2,.8), zug[i], zug[i+1]
            l, h = hypot(c-a,e-b), min(hs[i],hs[i+1])
            stock = r.randrange(0,12)
            z = .07+.158*stock+r.uniform(-.02,.02)
            w, k = r.uniform(.032,.055), r.uniform(.06,.1)
            if z+k > h-.05:
                continue
            u, v, x, y = a+t*(c-a), b+t*(e-b), (c-a)/l, (e-b)/l
            aus_ = y, -x
            for g,o,m in ((1.35,.006,r.choice(('f6ead0','5b7fa6','8d3b30','e8c65a','f6ead0'))),(1.,.011,licht(.45))):
                q = [(u+g*w*f_*x+o*aus_[0],v+g*w*f_*y+o*aus_[1],z+k*(.5+g*.5*h_)) for f_,h_ in ((-1,-1),(1,-1),(1,.55),(.6,1),(-.6,1),(-1,.55))]
                p.face(q,m)
    for i in (0,n-1):
        ecken = [rand(i,B*(1-2*j/5)) for j in range(6)]
        zug = ecken[::-1] if i == 0 else ecken
        wand(zug,[hoch(i)]*6,[lang[i]+.2*j for j in range(6)])
        (a,b), (c,e) = zug[0], zug[-1]
        x, y = (c-a)/(2*B), (e-b)/(2*B)
        for stock in range(12):
            for t in (.14,.3,.46,.62,.78,.9):
                z, w, k = .07+.158*stock+r.uniform(-.02,.02), r.uniform(.032,.05), r.uniform(.06,.1)
                if z+k > hoch(i)-.05 or r.random() < .22:
                    continue
                u, v = a+(t+r.uniform(-.03,.03))*(c-a), b+(t+r.uniform(-.03,.03))*(e-b)
                for g,o,m in ((1.35,.006,r.choice(('f6ead0','5b7fa6','8d3b30','e8c65a','f6ead0'))),(1.,.011,licht(.45))):
                    p.face([(u+g*w*f_*x+o*y,v+g*w*f_*y-o*x,z+k*(.5+g*.5*h_)) for f_,h_ in ((-1,-1),(1,-1),(1,.55),(.6,1),(-.6,1),(-1,.55))],m)
    # The meadow on the roof with its parapet, and trees.
    for i in range(n-1):
        a, b, c, e = rand(i,B), rand(i+1,B), rand(i+1,-B), rand(i,-B)
        p.face([(*a,hoch(i)+.001),(*b,hoch(i+1)+.001),(*c,hoch(i+1)+.001),(*e,hoch(i)+.001)],'7f9a48' if i%3 else '91a452')
    for i in range(1,n-1):
        for _ in range(2 if i%2 else 3):
            u, v = rand(i,r.uniform(-.36,.36))
            q, z = r.uniform(.09,.17), hoch(i)
            t = r.choice(('4e7338','6b8c42','3f6233','86a04e'))
            lathe(p,u,v,[(z,.02),(z+.4*q,.8*q),(z+1.1*q,q),(z+1.9*q,.62*q),(z+2.2*q,.12*q)],t,6,r.random())
    # Stair towers with onions: at the high end, over the bend and beside the entrance.
    for i,o,b,h,k in ((n-2,-.1,.3,.62,1.),(n-9,.12,.24,.42,.8),(20,.0,.22,.4,.72)):
        u, v = rand(i,o)
        z = hoch(i)
        lathe(p,u,v,[(z-.3,b),(z+.45*h,b),(z+h,.86*b)],'e9c07e',12)
        for j in range(6):
            a = j*pi/3
            q = Riss(p,u,v,0,a)
            q.face([(-.05,-b-.004,z+.12*h),(.05,-b-.004,z+.12*h),(.05,-b-.004,z+.4*h),(-.05,-b-.004,z+.4*h)],licht(.6))
        lathe(p,u,v,[(z+h+.46*k*t,.36*k*w) for t,w in ZWIEBEL]+[(z+h+.62*k,.012)],'Blattgold',14)
    # The court with its pond, open to the front.
    lathe(p,0,-.5,[(-.2,.98),(.03,.98)],'7f9a48',24,stretch=1.4)
    lathe(p,.1,-.75,[(.03,.42),(.045,.42)],'5f8f9c',18,stretch=.7)
    for i in range(9):
        a = i*tau/9
        q = r.uniform(.12,.19)
        lathe(p,.8*cos(a),-.5+1.1*sin(a),[(.02,.02),(.4*q,.8*q),(1.1*q,q),(1.9*q,.6*q),(2.2*q,.1*q)],r.choice(('4e7338','6b8c42','86a04e')),6,r.random())
    return p


group('20  •  Stadt')
bd.air(day='a3bde0',evening='c3a6bd')
HORIZONT = .43
draussen = lambda x,d: aussen(*lage(x,d))[0]
town = bd.City('Stadt',1908,near=22.,far=104.,top=HORIZONT,level=-6.75,turn=.42,shrink=.38,cell=(8.2,7.),storey=.56,pitch=.42,
               haze=(.03,.34),paint=74.,start=2.)


def wahrzeichen(teile, name, u, top, turn, k=1., **mehr):
    """A landmark at its place in the frame, drawn a little smaller with distance."""
    x, d = town.spot(u,top)
    town.put(teile,x,d,turn,name=name,scale=k*town.size(d)**.6,**mehr)
    return x, d


def flaeche(b, x, d, w, l, turn, m, lift=.05, n=4):
    """A lawn or a square, draped on the ground of the town."""
    c, s = cos(turn), sin(turn)
    at = lambda i,j: (x+c*(i/n-.5)*w-s*(j/n-.5)*l, d+s*(i/n-.5)*w+c*(j/n-.5)*l)
    for i in range(n):
        for j in range(n):
            b.face([(p_,q,town.ground(p_,q)+lift) for p_,q in (at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1))],m)


# Left, pulled in from the north-west.
wx, wd = wahrzeichen(waldspirale(),'Waldspirale',-7.,.512,radians(-8.),1.58,haze=.03,flood=.28)
town.reserve(wx+.3,wd-4.4,8.6,5.,radians(-8.))
town.reserve(wx,wd+1.,9.4,7.4,radians(-8.))


def mausoleum():
    """The domed burial chapel of the Rosenhöhe, red sandstone after the model of Ravenna, with a small porch."""
    b = city_parts()
    stein_, hell = 'b9694f', 'd9b394'
    for w,l in ((1.9,.72),(.72,1.9)):
        quader(b,-w/2,w/2,-l/2,l/2,0.,.92,stein_)
        quader(b,-w/2-.04,w/2+.04,-l/2-.04,l/2+.04,.88,.94,hell)
    for k in range(4):
        q = Riss(b,0,0,0,k*pi/2)
        polygon(q,[(-.4,.93),(.4,.93),(0.,1.2)],-.97,.6,stein_)
        for a in (-.2,.0,.2):
            arch(q,a,-.958,.16,.13,.56,.065,'reveal',6)
        q.face([(-.4,-.975,.92),(0.,-.975,1.21),(0.,-.3,1.21),(-.4,-.3,.92)],'7f8f86')
        q.face([(0.,-.975,1.21),(.4,-.975,.92),(.4,-.3,.92),(0.,-.3,1.21)],'7f8f86')
    quader(b,-.44,.44,-.44,.44,.9,1.36,stein_)
    lathe(b,0,0,[(1.34,.5),(1.4,.5),(1.42,.44),(1.6,.38),(1.75,.24),(1.82,.06),(1.92,.03)],'7f8f86',16)
    return b


mx, md = wahrzeichen(mausoleum(),'Mausoleum',7.75,.4885,radians(24.),1.25,haze=.1,flood=.2)


def rosengarten():
    """The rosary: two rings of beds round a dome of iron with climbing roses, arches along the path."""
    b = city_parts()
    for r0,r1,m in ((.62,.86,'c8566a'),(1.15,1.4,'e9a7b0'),(1.7,1.92,'b94557')):
        for i in range(8):
            a0 = i*tau/8+.12
            pts = [(cos(a0+j*.176),sin(a0+j*.176)) for j in range(4)]
            rings(b,[[(r1*c,r1*s,z) for c,s in pts]+[(r0*c,r0*s,z) for c,s in pts[::-1]] for z in (0.,.12)],m)
    for i in range(8):
        a = i*tau/8
        z = [(.42*cos(a)*cos(t),.42*sin(a)*cos(t),.34+.5*sin(t)) for t in (0.,.5,1.,1.4)]
        b.tube((.42*cos(a),.42*sin(a),0.),z[0],.025,'6b8c42',n=4)
        for p_,q in zip(z,z[1:]):
            b.tube(p_,q,.03,('d9657a','6b8c42')[i%2],n=4)
    for i in range(6):
        v = -2.2-.42*i
        bogen = [(.24*cos(t),v,.34+.24*sin(t)) for t in (j*pi/6 for j in range(7))]
        for p_,q in zip([(.24,v,0.)]+bogen,bogen+[(-.24,v,0.)]):
            b.tube(p_,q,.035,('e58f9d','5f8a44','c8566a')[i%3],n=4)
    return b


rx, rd = town.spot(10.5,.5115)
b = city_parts()
flaeche(b,rx,rd,7.4,7.,radians(24.),'86a052',.04)
bd.put(b,'Rosarium • Rasen',0.,0.,0.,haze=.06)
town.put(rosengarten(),rx,rd,radians(24.),name='Rosarium',haze=.06,flood=.2,scale=1.2,sink=-.05)
town.reserve(rx,rd,7.6,7.2,radians(24.))
b = city_parts()
flaeche(b,mx-.3,md-3.4,3.4,4.6,radians(24.),'86a052',.04)
bd.put(b,'Rosenhöhe • Rasen',0.,0.,0.,haze=.09)
town.reserve(mx-.3,md-3.4,3.6,4.8,radians(24.))



def hofgut():
    """The old farm on the Oberfeld: long barns round a yard, a silo, a paddock."""
    b = city_parts()
    for x,y,w,l,h,dreh_ in ((0.,1.7,4.6,1.3,.9,0.),(-2.1,-.4,3.,1.2,.8,pi/2),(2.2,-.3,2.8,1.1,.75,pi/2),(.1,-2.3,1.7,1.2,1.1,0.)):
        q = Riss(b,x,y,0,dreh_)
        quader(q,-w/2,w/2,-l/2,l/2,-.5,h,'efe2c6')
        prisma(q,-w/2-.1,w/2+.1,[(-l/2-.14,h-.06),(l/2+.14,h-.06),(0.,h+.5*l)],'9a5a48')
        for i in range(round(w/.6)):
            u = -w/2+.35+.6*i
            q.face([(u-.09,-l/2-.01,.3),(u+.09,-l/2-.01,.3),(u+.09,-l/2-.01,.56),(u-.09,-l/2-.01,.56)],licht(.4))
        q.face([(-.26,-l/2-.014,0.),(.26,-l/2-.014,0.),(.26,-l/2-.014,.62),(-.26,-l/2-.014,.62)],'7c4a34')
    lathe(b,3.5,1.6,[(-.4,.34),(1.6,.34),(1.8,.26),(1.95,.04)],'c9cdd0',12)
    return b


hx, hd = wahrzeichen(hofgut(),'Hofgut Oberfeld',14.6,.4775,radians(-24.),.68,haze=.13,flood=.12)
for u,top,w,l,turn,m in ((10.6,.468,8.4,5.6,.5,'c9b25e'),(18.6,.482,8.,6.4,.32,'d3bd70'),(12.4,.4995,6.4,4.4,.42,'9aa852'),(20.8,.459,9.,5.4,.44,'8fa352'),(15.6,.4585,8.6,4.8,.38,'bfae5c')):
    x, d = town.spot(u,top)
    b = city_parts()
    flaeche(b,x,d,w,l,turn,m,.12)
    bd.put(b,'Oberfeld',0.,0.,0.,haze=town.air(d),paint=d > town.paint)
    town.reserve(x,d,w+.4,l+.4,turn)

town.avenue([town.spot(u,top) for u,top in ((-24.,.585),(-13.,.556),(-3.6,.532),(1.4,.505),(3.4,.478),(4.4,.455))],1.5)
town.avenue([town.spot(u,top) for u,top in ((26.,.6),(17.,.562),(12.4,.53),(6.,.507),(-1.,.482),(-9.,.462))],1.3)


def viertel(x, d):
    """Garden suburbs first, blocks of 1900 in the west, parks and allotments in the east, slabs of Kranichstein, then fields."""
    r = town.rng.random()
    if x > 5.+.05*(d-30.):
        if d > 62:
            return 'field' if r < .8 else 'copse'
        return 'park' if r < .5 else 'villas' if r < .9 else 'field'
    if d > 84:
        return 'copse' if r < .55 else 'field' if r < .85 else 'village'
    if d > 66:
        return 'estate' if x > -4 and r < .34 else 'copse' if r < .5 else 'villas' if r < .8 else 'industry' if r < .9 and x < -6 else 'park'
    if x < -8:
        return 'quarter' if r < .55 else 'villas' if r < .8 else 'park'
    return 'villas' if r < .68 else 'quarter' if r < .8 else 'park'


town.fill(viertel,walls=('f2e2c4','ead0a6','f3ebdc','dfb98f','efd9b4','d79a78','e4dccd'),trees=('4f7a35','68933c','3f6b33','84a548'),
          roofs=('b5583c','a24c35','c06a48','8f4634','6a6468'),roof=('hip','gable','mansard'),lamps=0,where=lambda x,d: draussen(x,d) > 15.4 and boden(x,d) < -6.2,
          apron=.5,lit=.32,leafy=.88,slabs=(3,4,5))
town.stats()

group('21  •  Horizont')
bd.plain('Messeler Land',19,near=96.,far=150.,level=town.base(96.)-.12,top=HORIZONT,haze=(.24,.42),shrink=.34,villages=.05,woods=.62,leafy=.5)
bd.hills('Taunus',[(-31,.55),(-26.,.75),(-22.5,1.),(-19.6,1.1),(-17.,1.3),(-14.6,1.42),(-12.6,1.62),(-11.2,1.75),(-10.2,2.05),(-9.3,2.4),(-8.5,2.55),(-7.8,2.3),
                   (-7.1,1.72),(-6.4,1.2),(-5.6,.98),(-4.6,.86),(-3.2,.74),(-1.6,.6),(0.,.42),(2.,.2),(4.,.02),(31.,-.1)],
         d=214.,foot=HORIZONT-.0015,haze=.6,detail=.75,seed=7,soft=False)
bd.hills('Spessart',[(-31,-.1),(2.,-.05),(5.,.25),(7.6,.5),(10.,.72),(13.,.95),(16.,1.15),(19.,1.02),(22.,1.2),(26.,1.1),(31.,1.25)],
         d=206.,foot=HORIZONT-.001,haze=.62,detail=.5,seed=23)
bd.hills('Messeler Hügelland',[(-31,.1),(-12.,.12),(-4.,.16),(0.,.24),(3.,.36),(5.6,.55),(8.4,.62),(11.,.86),(14.,.94),(17.,.8),(20.,1.),(24.,.92),(31.,1.05)],
         d=166.,foot=HORIZONT,haze=.36,detail=.7,seed=11,woods=('3f5a40','6a7d4a'),lights=40)


def skyline():
    """Frankfurt's towers, small and pale: from the pencil of the fair on the left to the bank towers on the right."""
    top = HORIZONT-.0015
    for i,(name,u,h,w,art) in enumerate((('Tower One',-6.98,1.,.2,dict(style='glass',crown='slope')),
                                         ('Messeturm',-6.62,1.36,.21,dict(style='stone',crown='pyramid',tone='b98a7c')),
                                         ('Westend 1',-5.98,1.1,.2,dict(style='stone',crown='notch',tone='cfc8bb')),
                                         ('Silberturm',-5.72,.82,.16,dict(style='round',crown='flat')),
                                         ('Trianon',-5.52,.98,.18,dict(style='glass',crown='notch')),
                                         ('Deutsche Bank 1',-5.32,.86,.13,dict(style='glass',crown='flat')),
                                         ('Deutsche Bank 2',-5.17,.86,.13,dict(style='glass',crown='flat')),
                                         ('Opernturm',-4.99,.92,.17,dict(style='stone',crown='flat',tone='ddd0b8')),
                                         ('Main Tower',-4.8,1.08,.18,dict(style='round',crown='mast')),
                                         ('Four',-4.62,1.22,.17,dict(style='glass',crown='flat')),
                                         ('Commerzbank',-4.4,1.56,.22,dict(style='ribbon',crown='mast',tone='d8d4c8')),
                                         ('Taunusturm',-4.18,.94,.17,dict(style='stone',crown='flat',tone='d9d3c8')))):
        d = 176.+(i%4)*1.5
        x, z = lens.at(u,top,d)
        k = 1.55/lens.scale(d,z)
        bd.put(bd.skyscraper(h*k,w*k*.86,pitch=.15,storey=.3,lit=.4,podium=False,**art),name,x,d,z,.35,haze=.42,sky=.1,paint=True)
    x, z = lens.at(-6.3,top,178.)
    bd.put(bd.tv_tower(2.3/lens.scale(178.,z)),'Europaturm',x,178.,z,0.,haze=.5,sky=.1,paint=True)


skyline()

# --- People and light -------------------------------------------------------------------------------------------------
stein.draw('Mauern und Treppen',0,0,0)
gruen.draw('Hecken',0,0,0)
holz.draw('Crown clusters • Äste',0,0,0)
kronen.flush('Crown clusters')['breeze'] = .34

group('22  •  Menschen und Licht')
KLEIDER = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
auf = lambda e,n,z,k: (*ort(e,n),z,k)
strollers('Besucher',31,[auf(*q) for q in ((-14.2,1.9,.03,2),(-11.4,1.75,.03,3),(-9.4,-1.6,.03,2),(-7.6,1.8,.03,2),(-6.2,-1.65,.03,3),(-4.3,1.7,.03,2),(-3.1,-2.1,.035,2),(2.6,-2.2,.035,1),
                                           (-6.6,4.4,.035,2),(-6.5,8.6,.035,1),(-6.7,11.2,.035,2),(-13.,6.6,.03,2),(-9.7,5.,.03,1),(-11.4,9.7,.03,3),(-14.7,10.4,.03,2),(-14.6,4.9,.03,1),
                                           (-5.,6.,FLUR+.01,2),(-5.,8.1,FLUR+.01,1),(-4.4,2.99+.35,FLUR+.01,2),(2.9,3.75,FLUR+.01,2),(-1.9,11.2,FLUR+.01,3),(-2.4,12.6,FLUR+.01,2))],KLEIDER,.36)
f = Riss(city_parts(),*ort(TREPPE[0],S0),0,BLICK)
strollers('Treppe',32,[(*f.point(u,v,w)[:2],w,k) for u,v,w,k in ((.35,-3.8,-.835,2),(-.45,-6.36,-2.02,1),(.4,-2.16,-.23,2),(-.6,-.6,.035,2),(-1.7,-3.5,-.83,1),(2.,-4.4,-.83,2))],KLEIDER,.36)
strollers('Gehwege',33,[(*am_hang(*UMLAUF[i%len(UMLAUF)],s,.02),k) for i,s,k in ((3,6.8,2),(9,9.08,1),(14,6.82,2),(18,9.1,2),(len(UMLAUF)-3,6.8,2),(len(UMLAUF)-9,9.1,3),(len(UMLAUF)-15,6.8,2),
                                                                                (5,16.82,2),(12,18.6,1),(len(UMLAUF)-7,16.8,2),(len(UMLAUF)-13,18.6,2))],KLEIDER,.36)
for i,(q,s,farbe,weg) in enumerate(((UMLAUF[6],8.55,'b23a34',1),(UMLAUF[-6],7.35,'e9e4d8',-1),(UMLAUF[-12],8.6,'3e6284',1),(UMLAUF[11],17.2,'d9b25a',-1),(UMLAUF[-10],18.2,'5a6b5e',1))):
    x, d, z = am_hang(*q,s)
    saloon(f'Auto {i+1}',x,d,z,.86,BLICK+q[2]+weg*pi/2,farbe)


def strahler(name, von, ziel, watt, size=.4, tint='ffd9a6', weit=2.):
    """A warm floodlight in the grid of the hill: (e, n, z) of the lamp and of the place it lights."""
    a, b = (xyz(*ort(*q[:2]),q[2]) for q in (von,ziel))
    lamp(name,a,watt,size,tint,b).data.spread = weit


strahler('Turm • West',(-3.2,13.4,1.),(-.76,11.9,5.4),120.)
strahler('Turm • West 2',(-3.,10.4,2.6),(-.76,11.4,6.),110.)
strahler('Turm • Hand',(-5.2,12.6,3.4),(-.8,11.7,8.1),170.,.6,weit=1.1)
strahler('Turm • Süd',(-.6,8.8,2.6),(.1,10.28,6.4),70.)
strahler('Turm • Süd 2',(1.2,8.9,2.4),(.2,10.28,3.8),60.)
strahler('Kapelle • West',(-5.2,2.1,.4),(-1.6,0.,2.2),70.)
strahler('Kapelle • West 2',(-5.2,-2.1,.4),(-1.6,0.,2.4),70.)
strahler('Kapelle • Süd',(-1.6,-4.2,.1),(0.,-1.2,2.2),85.)
strahler('Kapelle • Süd 2',(2.2,-4.2,.1),(.2,-1.2,3.2),85.)
strahler('Kuppeln',(-4.4,-3.4,5.6),(0.,0.,5.),95.,1.4)
strahler('Halle • Süd',(-1.6,2.95,.9),(-.8,3.95,2.4),40.)
strahler('Halle • Süd 2',(1.6,2.95,.9),(1.,3.95,2.4),40.)
strahler('Halle • West',(-6.6,5.6,.5),(-3.7,6.3,2.4),50.)
strahler('Halle • West 2',(-6.6,8.6,.5),(-3.9,8.3,2.4),50.)
x, d, z = tempel.point(0,0,1.2)
lamp('Schwanentempel',xyz(x,d,z),30.,.2,'ffcf90')
for e,n in ((-13.6,1.9),(-10.4,1.95),(-7.2,1.95),(-13.6,-1.6),(-10.6,-1.65),(-7.2,-1.65)):
    x, d = ort(e,n)
    city_lamp(x,d,.02,1.05,'globe',power=5.)
for e,n in ((-15.2,6.),(-12.,6.),(-8.8,6.),(-15.2,10.7),(-12.,10.7),(-8.8,10.7)):
    lamp('Hain',xyz(*ort(e,n),.5),20.,.12,'ffc27a')
for e,n,z in ((TREPPE[0]-1.9,S0-3.86,-.3),(TREPPE[0]+1.9,S0-3.86,-.3),(TREPPE[0],S0-6.9,-1.6)):
    lamp('Freitreppe',xyz(*ort(e,n),z),16.,.1,'ffcf90')
lamp('Studiohaus • Portal',xyz(*ort(7.4,-8.6),1.1),26.,.2,'ffcf90')
for i in range(0,len(UMLAUF),5):
    q = UMLAUF[i]
    if .3 < q[2] < 2.9:
        continue
    for s,k in ((6.75,9.),(18.65,9.)):
        x, d, z = am_hang(*q,s)
        if abs(x) < 25. and G.fits(x,d,.3,.3):
            city_lamp(x,d,z,1.25,'classic',power=k)
