"""Leverkusen. The Japanese Garden in the park beside the chemical works, on an evening in May.

The camera looks west-south-west, bearing 240 degrees, so the evening sun stands on the right. The pond winds from the
gate in front to the arched red bridge and the tea house. Beside them an avenue runs through the park to the works, which
lie between the garden and the Rhine. The casino of the works (33 degrees), their great ring of lamps (18) and the stadium
(26) stand behind the viewer and are left out. The river flows from left to right. Beyond it follow the meadows of the far bank and the flat Lower Rhine plain as far as the lignite hills.
Pulled in to the picture, in their true order: Cologne's cathedral (194 degrees) and television tower (206) on the left,
the power stations of the lignite country (263 to 274) on the right and the motorway bridge (318) at the right edge.

One metre is about 2.3 m in the garden and 16 to 30 m in the works.
"""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

neigung, ziel = 16., 2.5
winkel = radians(neigung)
aim_camera(xyz(0.,-focus*cos(winkel),ziel+focus*sin(winkel)),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from civic import frieze, lathe, polygon, rings, strollers
from hillside import Batch, TreeSpan, color, foliage, key, moments, sunrise, sunset

lens = bd.Lens()
hand = Random(1912)
WASSER = -.35                             # the pond. The lawns lie at nought
RAND, HORIZONT = 5., .39                  # behind RAND the ground recedes until it meets HORIZONT in the frame
UFER = 40.5                               # depth of the river bank, where the model ends and the painted distance begins


# --- Finishes -------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Rasen','86a548','5f8038'), ('Kiesweg','e2d2b0','c4ae87'), ('Asphalt','85827f','6b6866'), ('Gehweg','c6bbab','a09486'),
        ('Granit','c3bcae','999184'), ('Granit dunkel','a39c90','7a7469'), ('Trittstein','b9b4a8','8d887d'),
        ('Bohlen','c19a6c','94704a'), ('Bohlen grau','a99c8a','7f7363'), ('Teeholz','6b4630','43291d'), ('Teeholz hell','8d6242','63422c'),
        ('Putz weiß','f8f3e6','e6dcc8'), ('Sandstein','f0e7d4','d6c9b0'), ('Bambusrohr','d1b968','a88e45'), ('Bambushalm','8fa94e','6a8638'),
        ('Bast','3a2c25','2a1f1a')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.01))
surface('Rotlack','d5301f',.34,texture=('b32417',(1.4,1.4,1.4),.002))
surface('Schwarzlack','2b2729',.38,texture=('1d1a1c',(2.,2.,2.),.002))
surface('Goldbronze','d9a441',.3,.7,('a97428',(2.,2.,2.),.004))
surface('Kranichbronze','8fae98',.5,.35,('5f7d6c',(5.,5.,5.),.006))
surface('Weißlack','fbf7ee',.45)
surface('Shoji','ffe6b8',.6,glow=1.15)
surface('Laternenlicht','ffc873',.5,glow=3.6)
surface('Papierlampion','fff0d0',.6,glow=2.6)
city_pantiles('Teedach','565d68','343941',rib=.12,course=.075)
surface('Firstziegel','3f444d',.62,texture=('2a2e35',(4.,4.,4.),.006))
city_bond(surface('Schiefer','5b6474',.6,texture=('3d4552',(5.,6.,7.),.012)),course=.05)
city_bond(surface('Klinker','a5553f',.78,texture=('78382b',(2.2,2.4,3.),.012)),course=.06)
city_bond(surface('Klinker dunkel','844235',.78,texture=('5d2d25',(2.2,2.4,3.),.012)),course=.06)


# --- Small tools ----------------------------------------------------------------------------------------------

_kasten = ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6))


class Ort:
    """A turned place inside a batch: x along the front, y into the building, z up. An Ort may stand in another."""
    def __init__(self, b, x=0., y=0., z=0., turn=0.):
        if isinstance(b,Ort):
            (x,y,z), turn, b = b.at((x,y,z)), turn+b.turn, b.b
        self.b, self.x, self.y, self.z, self.turn, self.c, self.s = b, x, y, z, turn, cos(turn), sin(turn)

    def at(self, p):
        return self.x+p[0]*self.c-p[1]*self.s, self.y+p[0]*self.s+p[1]*self.c, self.z+p[2]

    def add(self, vs, fs, m):
        self.b.add([self.at(v) for v in vs],fs,m)

    def face(self, points, m):
        self.add(points,[tuple(range(len(points)))],m)

    def block(self, x, y, z, w, d, h, m):
        a, b, c = w/2, d/2, h/2
        self.add([(i,j,k) for k in (z-c,z+c) for j in (y-b,y+b) for i in (x-a,x+a)],_kasten,m)

    def tube(self, a, b, r, m, tip=None, n=8):
        self.b.tube(self.at(a),self.at(b),r,m,tip,n)

    def vertical(self, x, y, z0, z1, r, m, tip=None, n=12):
        self.tube((x,y,z0),(x,y,z1),r,m,tip,n)


def fensterglas(name, glas, licht, kraft):
    """Glass that is dark by day and lit from within after sunset."""
    bs = surface(name,glas,.25,.1).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(licht)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft*dict(night=1.12,dusk=1.,dawn=.4,evening=.13,day=0.)[m],frame)


fensterglas('Werkfenster','4c5a62','ffa94a',1.7)
fensterglas('Salonfenster','3f4c56','ffb860',1.8)
fensterglas('Oberlicht','8798a0','ffb963',.2)


def glatt(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def kurve(punkte, schritt=.4, zu=False):
    """A smooth line through the points, as (x, d) pairs about `schritt` metres apart. zu closes it."""
    p = [Vector((*q,0.)) for q in punkte]
    n, out = len(p), []
    def hol(i):
        return p[i%n] if zu else p[0]*2-p[1] if i < 0 else p[-1]*2-p[-2] if i >= n else p[i]
    for i in range(n if zu else n-1):
        a, b, c, e = (hol(i+k) for k in (-1,0,1,2))
        m = max(2,ceil((c-b).length/schritt))
        for j in range(m):
            t = j/m
            q = .5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)
            out.append((q.x,q.y))
    return out if zu else out+[tuple(p[-1][:2])]


def abstand(linie, x, d):
    """Distance from (x, d) to a line of points."""
    p, q = np.asarray(linie)[:-1], np.asarray(linie)[1:]
    ab, ap = q-p, np.array((x,d))-p
    t = np.clip((ab*ap).sum(1)/np.maximum((ab*ab).sum(1),1e-9),0,1)
    return float(np.hypot(*(ap-ab*t[:,None]).T).min())


def richtung(linie, i):
    """Unit direction of a line at point i."""
    (a,b), (p,q) = linie[max(0,i-1)], linie[min(len(linie)-1,i+1)]
    l = hypot(p-a,q-b) or 1.
    return (p-a)/l, (q-b)/l


def bild(u, top, z=0.):
    """The place (x, d) on a level of the garden that appears at u and top in the frame."""
    unten, oben = -95., 30.
    for _ in range(40):
        d = (unten+oben)/2
        unten, oben = (d,oben) if lens.see(0.,d,z)[1] > top else (unten,d)
    return u/lens.scale(d,z), d


# --- The lie of the land --------------------------------------------------------------------------------------

_steil = lens.see(0.,RAND,0.)[1]-HORIZONT
_tiefen = np.linspace(RAND,130.,500)
_hoehen = np.array([lens.at(0.,HORIZONT+_steil*exp(-(d-RAND)/28.),d)[1] for d in _tiefen])


def fern(d):
    """Level of the plain. It is flat in the garden and falls away behind it. Takes numbers or arrays."""
    return np.where(np.asarray(d,float) <= RAND,0.,np.interp(d,_tiefen,_hoehen))


class Umriss:
    """A closed shore. innen() is the distance to it in metres, positive inside. Takes numbers or arrays."""
    def __init__(self, punkte, schritt=.5):
        self.linie = kurve(punkte,schritt,zu=True)
        self.a = np.array(self.linie)
        self.b = np.roll(self.a,-1,0)

    def innen(self, x, d):
        p = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
        q = p.reshape(-1,1,2)
        ab, ap = self.b-self.a, q-self.a
        t = np.clip((ap*ab).sum(-1)/(ab*ab).sum(-1),0,1)
        weit = np.sqrt(((ap-ab*t[...,None])**2).sum(-1).min(-1))
        y, y0, y1 = q[...,1], self.a[:,1], self.b[:,1]
        quer = self.a[:,0]+(y-y0)*ab[:,0]/np.where(ab[:,1] == 0,1e-9,ab[:,1])
        drin = (((y0 > y) != (y1 > y)) & (q[...,0] < quer)).sum(-1)%2 == 1
        return np.where(drin,weit,-weit).reshape(p.shape[:-1])


# The shores are drawn as they appear in the frame, (u, top), clockwise from the inlet behind the bridge.
TEICH = Umriss([bild(u,t,WASSER) for u,t in (
    (-5.3,.5745),(-3.4,.5705),(-1.8,.5755),(-1.1,.587),(-1.25,.602),(-.7,.6115),(.5,.613),(1.5,.603),(2.3,.5905),(4.2,.585),(6.6,.5825),(8.2,.589),(9.8,.5985),
    (12.4,.61),(15.2,.624),(16.,.64),(13.6,.651),(10.6,.652),(8.4,.66),(7.2,.678),(6.6,.7),(5.8,.722),(5.,.75),(4.4,.785),(3.4,.822),(2.6,.862),(1.4,.898),
    (-1.2,.92),(-4.,.914),(-6.,.89),(-7.,.855),(-6.7,.82),(-5.4,.79),(-4.4,.762),(-4.3,.735),(-5.,.71),(-6.1,.686),(-6.8,.66),(-6.8,.636),(-6.2,.614),(-5.75,.596))])
INSELN = [Umriss([bild(u,t,WASSER) for u,t in p],.35) for p in (
    ((-2.9,.699),(-2.2,.69),(-.7,.687),(.7,.692),(1.3,.702),(.6,.713),(-.8,.718),(-2.3,.712)),             # the island of the cranes
    ((-3.2,.836),(-2.3,.828),(-1.2,.83),(-.7,.84),(-1.4,.851),(-2.7,.85)))]                              # the turtle in the lower basin


def ufer(x, d):
    """Distance to the nearest shore in metres, positive on the water. Takes numbers or arrays."""
    s = TEICH.innen(x,d)
    for insel in INSELN:
        s = np.minimum(s,-insel.innen(x,d))
    return float(s) if s.ndim == 0 else s


# Mounds: (x, d) of the middle, the two radii and the height.
HUEGEL = [(*bild(u,t),a,b,h) for u,t,a,b,h in ((-11.,.6,4.4,5.,.9),(-10.4,.72,3.2,5.,.6),(-16.,.66,5.,6.,1.1),(12.,.575,3.6,3.4,.6),(10.8,.7,2.8,5.,.6),
    (17.,.72,4.4,6.,.8),(-.6,.702,1.,.8,.34),(-2.,.84,.8,.8,.26),(8.6,.76,1.6,2.6,.36))]


def boden(x, d):
    """Level of the ground. Takes numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = .07*np.sin(.33*x+.21*d+.6)*np.sin(.27*d-.19*x)*glatt((2.-d)/6.)
    for a,b,p,q,h in HUEGEL:
        z = z+h*np.exp(-((x-a)/p)**2-((d-b)/q)**2)
    s = ufer(x,d)
    z = WASSER+.05+(z-WASSER-.05)*glatt(-s/.85)-.8*glatt(s/1.5)
    z = np.where(d > RAND,fern(d),z)
    return float(z) if z.ndim == 0 else z


# --- Garden, pond and paths -----------------------------------------------------------------------------------

group('09  •  Japanischer Garten')
nx, nd = 156, 200


def wiese():
    """The ground of the garden and the park, down to the river bank."""
    vorn = bild(0.,1.11)[1]
    nah = int(nd*.8)
    ds = np.concatenate([np.linspace(vorn,RAND,nah+1),np.linspace(RAND,14.,nd-nah+1)[1:]])
    half = np.array([lens.reach(d)+1.+3.*float(glatt((-14.-d)/30.)) for d in ds])
    x = np.linspace(-1,1,nx+1)[:,None]*half[None,:]
    d = np.broadcast_to(ds,x.shape)
    z = boden(x,d)-.07*np.vectorize(lambda a,b: am_weg(a,b) < -.12 and b < 4.)(x,d)      # the lawn dips below the paths
    grid_mesh('Continuous park',nx,nd,lambda i,j: xyz(x[i,j],d[i,j],z[i,j]),'Rasen')


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .0035
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .03
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f4038'), color('5b8a78')


def welle(x, d):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,WASSER+.0022*cos(1.9*x-.7*d+t)+.0012*sin(4.1*x+1.3*d+.6*t)+.0008*sin(2.3*x-6.2*d))


(_x0,_d0), (_x1,_d1) = TEICH.a.min(0)-.8, TEICH.a.max(0)+.8
grid_mesh('Teich',64,104,lambda i,j: welle(_x0+(_x1-_x0)*i/64,_d0+(_d1-_d0)*j/104),'Fjord')


def band(b, linie, breite, hoch, m, *, quer=2, grund=boden, seite=0.):
    """A strip of paving along a line, closed down to the ground at both edges. seite moves it to the left."""
    reihen = []
    for i,(x,d) in enumerate(linie):
        u, v = richtung(linie,i)
        reihe = [(x-v*o,d+u*o) for o in (seite+breite*(k/quer-.5) for k in range(quer+1))]
        reihen.append([(a,c,grund(a,c)+hoch) for a,c in reihe])
    for p,q in zip(reihen,reihen[1:]):
        for k in range(quer):
            b.face([p[k],q[k],q[k+1],p[k+1]],m)
        for (x,d,z),(u,v,w) in ((p[0],q[0]),(q[-1],p[-1])):
            b.face([(x,d,z-hoch-.03),(u,v,w-hoch-.03),(u,v,w),(x,d,z)],m)


# The arched bridge, the tea house and the paths. Each path has a height of its own, so that no two share a plane.
BRUECKE = bild(-6.35,.5895), bild(-.3,.6035)
TEEHAUS = (*bild(4.5,.5635),.2)
WEGE = [(kurve([bild(u,t) for u,t in p]),w) for p,w in (
    ([(-5.5,1.1),(-6.1,1.),(-6.75,.94),(-7.75,.885),(-8.05,.83),(-6.9,.785),(-6.,.745),(-7.,.7),(-8.4,.665),(-8.5,.63),(-7.6,.6),(-6.5,.59)],.95),   # left bank
    ([(-6.6,.588),(-7.5,.578),(-7.2,.5625),(-5.4,.5525),(-3.2,.5455)],.85),                                                                         # round the lawn
    ([(-.2,.602),(.5,.592),(.6,.579),(1.2,.569),(1.9,.566)],.85),                                                                                # to the tea house
    ([(-.1,.577),(-.7,.5665),(-1.4,.556),(-1.8,.5455)],.8),                                                                                         # to the avenue
    ([(6.9,.562),(8.6,.567),(10.,.583),(13.,.594),(17.2,.612),(18.6,.64),(16.4,.668),(12.4,.676),(9.6,.69),(8.1,.712),(7.6,.74),(7.,.775),(5.6,.82),
      (5.2,.87),(5.8,.93),(7.6,1.),(8.4,1.1)],.95),                                                                                              # right bank
    ([(-6.75,.945),(-3.8,.962),(.4,.956),(5.6,.935)],.85),                                                                                         # in front
    ([(17.6,.62),(22.,.6),(26.,.59)],.8), ([(-8.6,.65),(-12.4,.645),(-16.6,.62),(-22.,.615),(-28.,.62)],.85),
    ([(-8.2,.87),(-13.,.88),(-19.,.85),(-28.,.86)],.85), ([(6.4,.945),(12.,.92),(18.,.93),(28.,.9)],.85))]
p = city_parts()
for i,(linie,w) in enumerate(WEGE):
    band(p,linie,w,.028+.004*i,'Kiesweg')
p.draw('Kieswege',0,0,0)


def am_weg(x, d):
    """Metres from the edge of the nearest path."""
    return min(abstand(linie,x,d)-w/2 for linie,w in WEGE)


wiese()


# --- The red bridge -------------------------------------------------------------------------------------------

group('10  •  Rote Brücke')
surface('Rotlack dunkel','a82a1a',.4,texture=('86200f',(1.4,1.4,1.4),.002))
surface('Tatami','c9c184',.8,texture=('a9a067',(5.,5.,5.),.003))
surface('Putz ocker','e6cfa0',.85,texture=('cfb27c',(1.6,1.6,1.6),.006))
surface('Indigo','2f4f86',.8,texture=('24406f',(4.,4.,4.),.004))
surface('Schirmrot','c9352c',.6,texture=('a92a22',(2.,2.,2.),.003))


def zug(b, xs, f, y0, y1, u0, u1, m):
    """A beam between two faces y0 < y1 that follows the level f(x), from u0 to u1 above it."""
    vs = [(x,y,f(x)+u) for x in xs for y,u in ((y0,u0),(y1,u0),(y1,u1),(y0,u1))]
    n = 4*len(xs)-4
    b.add(vs,[(i+k,i+(k+1)%4,i+4+(k+1)%4,i+4+k) for i in range(0,n,4) for k in range(4)]+[(3,2,1,0),(n,n+1,n+2,n+3)],m)


(x0,d0),(x1,d1) = BRUECKE
HALB = hypot(x1-x0,d1-d0)/2
STEG = (x0+x1)/2, (d0+d1)/2, 0., atan2(d1-d0,x1-x0)


def bogen(u):
    """Level of the deck, u metres from the middle of the bridge."""
    return .07+1.68*(1-abs(u/HALB)**2.05)


def rote_bruecke():
    """Two bowed girders on trestles, a plank deck, and red rails between posts with bronze caps."""
    b = city_parts()
    q = Ort(b,*STEG)
    us = np.linspace(-HALB-.1,HALB+.1,41)
    for s in (-1,1):
        y = s*.57
        zug(q,us,bogen,y-.07,y+.07,-.3,-.03,'Rotlack')
        zug(q,us,bogen,y-.095,y+.095,-.045,.035,'Rotlack dunkel')
        lauf = us[1:-1]
        zug(q,lauf,bogen,y-.03,y+.03,.13,.17,'Rotlack')
        zug(q,lauf,bogen,y-.035,y+.035,.335,.385,'Rotlack')
        zug(q,lauf,bogen,y-.055,y+.055,.54,.605,'Rotlack')
        for i in range(9):
            u = HALB*(i/4-1)
            if i%2:                       # a low post under the rail
                q.block(u,y,bogen(u)+.26,.075,.082,.57,'Rotlack')
                continue
            w, h = (.125,.82) if i in (0,8) else (.1,.72)
            q.block(u,y,bogen(u)+h/2-.05,w,w,h+.1,'Rotlack')
            q.block(u,y,bogen(u)+h-.035,w+.022,w+.022,.07,'Schwarzlack')
            z = bogen(u)+h
            lathe(q,u,y,[(z-.005,.5*w),(z+.025,.62*w),(z+.045,.4*w),(z+.075,.36*w),(z+.115,.6*w),(z+.155,.66*w),(z+.2,.44*w),(z+.245,.14*w),(z+.27,.02)],
                  'Goldbronze',10)
            for k in (.36,.5725):         # gilt fittings where the rails meet the post
                q.block(u,y,bogen(u)+k,w+.07,.09 if k < .4 else .137,.062 if k < .4 else .078,'Goldbronze' if i in (0,8) else 'Rotlack dunkel')
        for i in range(8):
            u = HALB*((i+.5)/4-1)
            q.block(u,y,bogen(u)+.19,.042,.045,.36,'Rotlack')
    n = 52
    for i in range(n):                    # planks, with treads across the steep ends
        a, c = -HALB-.06+(2*HALB+.12)*i/n, -HALB-.06+(2*HALB+.12)*(i+1)/n
        a, c, za, zc = a+.007, c-.007, bogen(a), bogen(c)
        q.add([(a,-.49,za),(c,-.49,zc),(c,.49,zc),(a,.49,za),(a,-.49,za-.05),(c,-.49,zc-.05),(c,.49,zc-.05),(a,.49,za-.05)],
              [(0,1,2,3),(7,6,5,4),(0,4,5,1),(2,6,7,3)],'Bohlen')
        if abs(a) > .34*HALB:
            q.block((a+c)/2,0.,(za+zc)/2+.012,.036,.92,.05,'Teeholz hell')
    for u in (-1.28,1.28):                # trestles in the water
        z = bogen(u)
        for s in (-1,1):
            q.vertical(u,s*.44,WASSER-.9,z-.12,.085,'Rotlack',n=10)
            q.vertical(u,s*.44,WASSER-.9,WASSER+.1,.105,'Granit dunkel',n=10)
        q.block(u,0.,z-.32,.16,1.42,.15,'Rotlack')
        q.block(u,0.,.18,.07,1.3,.13,'Rotlack')
        q.block(u,0.,.72,.06,1.24,.11,'Rotlack')
        for s in (-1,1):
            q.block(u,s*.64,.18,.09,.03,.17,'Schwarzlack')
            q.block(u,s*.725,z-.32,.18,.03,.17,'Schwarzlack')
    q.block(0.,.44,.205,2.75,.055,.1,'Rotlack')
    q.block(0.,-.44,.205,2.75,.055,.1,'Rotlack')
    for s in (-1,1):                      # granite landings
        q.block(s*(HALB+.46),0.,-.31,1.14,1.56,.7,'Granit')
        q.block(s*(HALB+.4),0.,-.45,1.3,1.86,.7,'Granit dunkel')
        q.block(s*(HALB+1.12),0.,-.33,.42,1.3,.68,'Granit')
    b.draw('Rote Brücke',0,0,0)
    return q


steg = rote_bruecke()


# --- The tea house --------------------------------------------------------------------------------------------

group('11  •  Teehaus')


def teedach(q, a, b, g, z0, h, *, rippe=.165, auf=.36, m='Teedach'):
    """A hipped roof with small gables: curved slopes, lifted corners, tile ribs and ridges with end tiles.

    a and b are half the width and depth at the eaves, g is half the length of the ridge, z0 the eaves and h the rise."""
    def form(v):
        return .56*v+.44*v*v
    def ort(x, y, v):
        p, r = (max(0.,(abs(t)-e+1.35)/1.35) for t,e in ((x,a),(y,b)))
        return x, y, z0+h*form(v)+auf*(p*r)**1.7
    bruch = (a-g)/b
    stufen = [bruch*j/5 for j in range(6)]+[bruch+(1-bruch)*j/6 for j in range(1,7)]
    def breite(v):
        return a-b*v if v <= bruch else g
    n = 28
    for s in (-1,1):
        reihen = [[ort(breite(v)*(2*i/n-1),s*b*(1-v),v) for i in range(n+1)] for v in stufen]
        for p,r in zip(reihen,reihen[1:]):
            for i in range(n):
                q.face([p[i],p[i+1],r[i+1],r[i]][::-s],m)
    innen = (a-g+.3)/b                    # the end slopes run on under the verge up to the small gable
    seiten = [innen*j/6 for j in range(7)]
    for s in (-1,1):
        reihen = [[ort(s*(a-b*v),b*(1-v)*(2*i/n-1),v) for i in range(n+1)] for v in seiten]
        for p,r in zip(reihen,reihen[1:]):
            for i in range(n):
                q.face([p[i],p[i+1],r[i+1],r[i]][::s],m)
    def rippen(quer, laengs, punkt):
        """Round tiles laid down the slope."""
        k = max(1,round(quer/rippe))
        for i in range(-k,k+1):
            t = i*rippe*(quer/rippe/(k+.5))
            vs = laengs(t)
            if len(vs) < 2:
                continue
            quere = [[punkt(t+o,v,e) for o,e in ((-.043,-.01),(-.022,.036),(.022,.036),(.043,-.01))] for v in vs]
            for p,r in zip(quere,quere[1:]):
                for j in range(3):
                    q.face([p[j],p[j+1],r[j+1],r[j]],m)
            q.face(quere[0][::-1],'Firstziegel')
    def vorn(t, v, e):
        x, y, z = ort(t,-b*(1-v),v)
        return x, y-.6*e, z+e
    bis = lambda t, e, vs: [v for v in vs if v < e-.015]+[e]
    rippen(a,lambda t: bis(t,(a-abs(t))/b-.02,stufen) if abs(t) >= g-.05 else stufen,vorn)
    for s in (-1,1):
        def seite(t, v, e, s=s):
            x, y, z = ort(s*(a-b*v),s*t,v)
            return x+s*.6*e, y, z+e
        rippen(b,lambda t: bis(t,min(innen,1-abs(t)/b-.02),seiten),seite)
    # Boards under the eaves, and the soffit
    rand = [(x,-b) for x in np.linspace(-a,a,n+1)]+[(a,y) for y in np.linspace(-b,b,n+1)[1:]]+[(x,b) for x in np.linspace(a,-a,n+1)[1:]]+[
        (-a,y) for y in np.linspace(b,-b,n+1)[1:-1]]
    k = len(rand)
    ring = lambda ein, tief: [(x*(1-ein/a),y*(1-ein/b),ort(x,y,0.)[2]-tief) for x,y in rand]
    for p,r,f in ((ring(0.,0.),ring(0.,.055),'Firstziegel'),(ring(.05,.05),ring(.05,.15),'Teeholz hell'),(ring(.05,.15),ring(.85,.03),'Teeholz')):
        for i in range(k):
            q.face([r[i],r[(i+1)%k],p[(i+1)%k],p[i]],f)
    # Small gables
    for s in (-1,1):
        x = s*(g-.3)
        profil = [(y,ort(g,y,1-abs(y)/b)[2]) for y in b*np.array([-(1-innen)+(1-innen)*j/6 for j in range(7)]+[(1-innen)*j/6 for j in range(1,7)])]
        fuss = z0+h*form(innen)-.03
        q.face([(x,y,max(z-.05,fuss)) for y,z in profil[::-s]],'Putz weiß')
        o = z0+h
        for y,z,w,l in ((0.,(fuss+o)/2-.05,.07,o-fuss-.12),(-.36*b*(1-innen),fuss+.13,.05,.3),(.36*b*(1-innen),fuss+.13,.05,.3)):
            q.block(x+s*.02,y,z,.05,w,l,'Teeholz')
        q.block(x+s*.022,0.,fuss+.06,.05,1.86*b*(1-innen),.08,'Teeholz')
        q.block(x+s*.022,0.,fuss+.32,.05,1.02*b*(1-innen),.055,'Teeholz')
        tal = [(y,ort(g,y,1-abs(y)/b)[2]) for y in b*np.linspace(-(1-bruch)-.02,(1-bruch)+.02,17)]
        for (y,z),(v,w) in zip(tal,tal[1:]):   # the barge boards
            e = x+s*.27
            q.add([(e+i,t,c) for t,z_ in ((y,z),(v,w)) for i,c in ((-.03,z_-.2),(.03,z_-.2),(.03,z_-.02),(-.03,z_-.02))],
                  [(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Teeholz hell')
        q.add([(x+s*(.27+.045),t,c) for t,c in ((0.,o-.52),(.09,o-.4),(.13,o-.24),(0.,o-.12),(-.13,o-.24),(-.09,o-.4))],[tuple(range(6))[::s]],'Goldbronze')
        verge = [(s*(g-.13),y,z+.045) for y,z in tal[1:-1]]
        for p,r in zip(verge,verge[1:]):
            q.tube(p,r,.066,'Firstziegel',n=7)
        for i in (0,-1):
            x_, y_, z_ = verge[i]
            q.block(x_,y_*1.015,z_+.02,.17,.06,.2,'Firstziegel')
    # Hip ridges and the main ridge
    for s in (-1,1):
        for t in (-1,1):
            weg = [ort(s*(a-b*v),t*b*(1-v),v) for v in (0.,.25*bruch,.5*bruch,.75*bruch,bruch)]
            spitze = weg[0][0]+s*.09, weg[0][1]+t*.09, weg[0][2]+.13
            weg = [(x,y,z+.045) for x,y,z in weg]
            for p,r in zip([spitze]+weg,weg):
                q.tube(p,r,.068 if p is not spitze else .05,'Firstziegel',n=7)
            q.block(*weg[0][:2],weg[0][2]+.09,.13,.13,.12,'Firstziegel')
    def first(x):
        return z0+h+.12*abs(x/g)**3.5
    xs = np.linspace(-g-.07,g+.07,17)
    for w,u0,u1,f in ((.17,-.06,.06,'Firstziegel'),(.13,.055,.15,'Putz weiß'),(.15,.145,.21,'Firstziegel'),(.1,.205,.27,'Firstziegel')):
        zug(q,xs,first,-w,w,u0,u1,f)
    for s in (-1,1):
        q.block(s*(g+.08),0.,first(g)+.14,.09,.42,.46,'Firstziegel')
        for t in (-1,1):
            q.tube((s*(g+.08),t*.1,first(g)+.34),(s*(g+.13),t*.19,first(g)+.52),.035,'Firstziegel',.008,5)


def schiebetuer(q, x, y, z, w, h):
    """One paper door: a wooden frame, a grid of thin bars and a board at its foot."""
    q.face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],'Shoji')
    for s in (-1,1):
        q.block(x+s*(w/2-.02),y-.012,z+h/2,.04,.045,h,'Teeholz')
    for c,t in ((.02,.045),(.2*h,.035),(h-.02,.045)):
        q.block(x,y-.013,z+c,w-.075,.04,t,'Teeholz')
    q.block(x,y-.006,z+.11*h,w-.075,.03,.18*h,'Teeholz hell')
    for i in (1,2):
        q.block(x+w*(i/3-.5),y-.01,z+.6*h,.013,.022,.79*h,'Teeholz')
    for i in range(1,5):
        q.block(x,y-.0105,z+h*(.2+.8*i/5),w-.075,.021,.013,'Teeholz')


def teehaus():
    """A pavilion on posts over the water, with a veranda on two sides."""
    b = city_parts()
    q = Ort(b,*TEEHAUS[:2],0.,TEEHAUS[2])
    a, t, boden_, wand = 2.4, 1.5, .4, 1.88
    q.block(0.,0.,boden_-.1,2*a+.02,2*t+.02,.18,'Teeholz')
    q.block(0.,0.,boden_-.004,2*a-.16,2*t-.16,.02,'Tatami')
    for i in range(5):                    # the veranda, plank by plank
        q.block(-.33,-t-.09-.125*i,boden_-.06-.004*i,2*a+.66,.117,.05,'Bohlen')
        q.block(-a-.09-.125*i,-.012,boden_-.06-.004*i,.117,2*t+.02,.05,'Bohlen')
    q.block(-.33,-t-.67,boden_-.13,2*a+.78,.07,.14,'Teeholz')
    q.block(-a-.67,.0,boden_-.13,.07,2*t+.6,.14,'Teeholz')
    for i in range(6):
        x = -a-.6+i*(2*a+.55)/5
        q.vertical(x,-t-.6,WASSER-.8,boden_-.1,.06,'Teeholz',n=8)
        q.vertical(x,-t-.6,WASSER-.8,WASSER+.05,.1,'Granit dunkel',n=9)
        q.vertical(x,-t+.1,WASSER-.5,boden_-.1,.055,'Teeholz',n=7)
    q.block(-.33,-t-.6,.0,2*a+.6,.045,.07,'Teeholz')
    for y in (-.6,.5,1.5):
        q.vertical(-a-.6,y,-.4,boden_-.1,.055,'Teeholz',n=7)
        lathe(q,-a-.6,y,[(-.3,.17),(.06,.13)],'Granit dunkel',8)
    # A low rail along the water, open at the step on the left
    gel = [((-a-.6,-t-.6),(a,-t-.6)),((-a-.6,-t-.6),(-a-.6,-t+.75)),((a,-t-.6),(a,-t-.08))]
    for k,(p,r) in enumerate(gel):
        l = hypot(r[0]-p[0],r[1]-p[1])
        m = max(1,round(l/.62))
        for z,w in ((boden_+.3,.024),(boden_+.17,.014)):
            q.tube((*p,z),(*r,z),w,'Teeholz hell',n=6)
        for i in range(k > 0,m+1):
            q.block(p[0]+(r[0]-p[0])*i/m,p[1]+(r[1]-p[1])*i/m,boden_+.135,.045,.045,.35,'Teeholz hell')
    # Posts, sill, lintel and the white panels above
    stuetzen = (-a,-1.,.4,a)
    for x in stuetzen:
        for y in (-t,t):
            q.block(x,y,(boden_+wand+.12)/2,.115,.115,wand+.12-boden_,'Teeholz')
    for y in (-.35,.75):
        q.block(-a,y,(boden_+wand+.12)/2,.112,.112,wand+.12-boden_,'Teeholz')
    for z,h in ((boden_+.03,.07),(1.48,.075),(wand+.03,.1)):
        q.block(0.,-t,z,2*a,.09,h,'Teeholz')
        q.block(-a,0.,z,.09,2*t,h,'Teeholz')
    q.face([(-a,-t+.012,1.5),(a,-t+.012,1.5),(a,-t+.012,wand),(-a,-t+.012,wand)],'Putz weiß')
    q.face([(-a+.012,t,1.5),(-a+.012,-t,1.5),(-a+.012,-t,wand),(-a+.012,t,wand)],'Putz weiß')
    for x0,x1 in zip(stuetzen,stuetzen[1:]):   # slats in front of the panels
        for i in range(1,8):
            q.block(x0+(x1-x0)*i/8,-t-.004,1.67,.016,.03,.33,'Teeholz')
    for z in (boden_+.06,):
        for x,y in ((-2.035,0.),(-1.365,.03),(-.665,.03)):
            schiebetuer(q,x,-t+y-.01,z,.67,1.45-z)
    s = Ort(q,-a,0.,0.,-pi/2)             # the end wall towards the avenue, x along it from back to front
    for x,y in ((-1.1,0.),(-.2,.03),(.92,0.)):
        schiebetuer(s,x,-.002-y+.02,boden_+.06,.7,.99)
    for x0,x1 in ((-1.5,-1.45),(-.75,-.55),(.15,.57),(1.27,1.5)):
        s.face([(x0,.012,boden_),(x1,.012,boden_),(x1,.012,1.5),(x0,.012,1.5)],'Putz ocker')
    # Behind the open door: a lit room with a scroll and a tea table
    q.face([(-1.,.35,boden_),(.4,.35,boden_),(.4,.35,wand),(-1.,.35,wand)],'Putz ocker')
    for x,y in ((-1.,1),(.4,-1)):
        q.face([(x,-t+.05,boden_),(x,.35,boden_),(x,.35,wand),(x,-t+.05,wand)][::y],'Putz ocker')
    q.block(-.3,-.55,wand+.01,1.5,1.9,.02,'Teeholz hell')
    q.face([(a,t,.2),(-a,t,.2),(-a,t,wand),(a,t,wand)],'Putz ocker')
    q.face([(a,-t,.2),(a,t,.2),(a,t,wand),(a,-t,wand)],'Putz ocker')
    q.block(.05,.325,.98,.26,.02,.72,'Weißlack')
    q.block(.05,.312,1.02,.17,.012,.5,'Papierlampion')
    q.block(.05,.306,1.0,.07,.006,.3,'Indigo')
    q.block(.0,-.75,boden_+.13,.56,.34,.04,'Teeholz hell')
    for x in (-.2,.2):
        q.block(x,-.75,boden_+.065,.05,.26,.11,'Teeholz')
    lathe(q,-.08,-.78,[(boden_+.15,.03),(boden_+.21,.05)],'Weißlack',8)
    lathe(q,.12,-.72,[(boden_+.15,.045),(boden_+.22,.06),(boden_+.25,.02)],'Schwarzlack',8)
    # The bay with the round window
    q.face([(.4,-t+.01,boden_),(a,-t+.01,boden_),(a,-t+.01,1.5),(.4,-t+.01,1.5)],'Putz ocker')
    q.block(1.4,-t-.012,boden_+.12,1.88,.03,.16,'Teeholz hell')
    x0, z0, r = 1.42, 1.0, .4
    q.face([(x0+r*cos(i*tau/28),-t-.012,z0+r*sin(i*tau/28)) for i in range(28)],'Shoji')
    for i in range(28):
        w, c = i*tau/28, (i+1)*tau/28
        q.add([(x0+e*cos(v),y,z0+e*sin(v)) for v in (w,c) for e,y in ((r-.015,-t-.05),(r+.055,-t-.05),(r+.055,-t+.0),(r-.015,-t+.0))],
              [(0,1,5,4),(1,2,6,5),(0,4,7,3)],'Teeholz')
    for x in (-.255,-.085,.085,.255):
        l = sqrt(r*r-x*x)
        q.tube((x0+x,-t-.03,z0-l),(x0+x,-t-.03,z0+l),.011,'Bambusrohr',n=5)
    for z in (-.14,.15):
        l = sqrt(r*r-z*z)
        q.tube((x0-l,-t-.036,z0+z),(x0+l,-t-.036,z0+z),.011,'Bambusrohr',n=5)
    # Curtain, lanterns, step
    q.block(-.3,-t-.075,1.47,1.42,.022,.022,'Bambusrohr')
    for i in range(3):
        x = .035+(i-1)*.215
        q.block(x,-t-.075,1.32,.205,.012,.29,'Indigo')
        q.face([(x+.05*cos(k*tau/10),-t-.083,1.31+.05*sin(k*tau/10)) for k in range(10)],'Weißlack')
    for x in (-2.55,-1.,.4,2.42):
        y, z = -t-.44, 1.3
        lathe(q,x,y,[(z-.165,.05),(z-.15,.075),(z-.09,.118),(z,.135),(z+.09,.118),(z+.15,.075),(z+.165,.05)],'Papierlampion',12)
        lathe(q,x,y,[(z-.185,.055),(z-.15,.06)],'Schwarzlack',10)
        lathe(q,x,y,[(z+.15,.06),(z+.185,.055)],'Schwarzlack',10)
        q.vertical(x,y,z+.18,z+.5,.007,'Schwarzlack',n=4)
        q.vertical(x,y,z-.27,z-.18,.014,'Schirmrot',n=5)
    q.block(-a-.98,.1,.02,.56,.95,.34,'Granit')
    q.block(-a-1.42,.12,-.03,.44,.8,.22,'Trittstein')
    teedach(q,3.22,2.36,1.95,1.72,1.86)
    b.draw('Teehaus',0,0,0)
    return q


haus = teehaus()


# --- Stones, lanterns and ornaments ---------------------------------------------------------------------------

group('12  •  Steine und Stege')


def bemoost(name, stein, dunkel, moos, menge):
    """Stone that has grown moss where it looks up at the sky."""
    mat = surface(name,stein,.88,texture=(dunkel,(3.4,3.4,4.2),.025))
    g = bd._Graph(mat)
    auf = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    maske = g.math('MULTIPLY',g.math('SUBTRACT',g.math('ADD',auf,g.math('MULTIPLY',g.noise(1.7),1.1)),menge),5.,clamp=True)
    grund = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(maske,grund,color(moos)))


bemoost('Fels','aaa399','6f6960','7d9447',1.3)
bemoost('Fels dunkel','8d8a86','595652','6f8a42',1.34)
bemoost('Laternenstein','c4bdb0','8f887c','8a9a60',1.5)
surface('Moos','8aa24a',.95,texture=('63792f',(3.,3.,3.),.02))


def fels(b, x, d, r, h, look, *, z=None, m='Fels', n=8):
    """A boulder, sunk into the ground."""
    z = boden(x,d) if z is None else z
    lang, dreh = look.uniform(.66,.95), look.uniform(0,pi)
    ecken = [look.uniform(.82,1.16) for _ in range(n)]
    kipp = look.uniform(-.14,.14), look.uniform(-.14,.14)
    reihen = []
    for t,w in ((-.45,1.02),(.12,1.),(.52,.84),(.84,.52),(1.,.2)):
        reihe = []
        for k in range(n):
            a = k*tau/n
            e = r*w*ecken[k]*look.uniform(.93,1.07)
            u, v = e*cos(a), lang*e*sin(a)
            reihe.append((x+u*cos(dreh)-v*sin(dreh),d+u*sin(dreh)+v*cos(dreh),z+h*t*look.uniform(.94,1.06)+(kipp[0]*u+kipp[1]*v)*(t > .3)))
        reihen.append(reihe)
    rings(b,reihen,m)


def steinlaterne(b, x, d, h=1.02, *, z=None, dreh=0., watt=9.):
    """A tall lantern: foot, shaft, table, fire box, roof with curled corners, jewel."""
    z = boden(x,d) if z is None else z
    q, m = Ort(b,x,d,z,dreh), 'Laternenstein'
    lathe(q,0.,0.,[(-.1*h,.25*h),(.04*h,.25*h),(.055*h,.2*h),(.1*h,.17*h),(.115*h,.1*h)],m,6)
    lathe(q,0.,0.,[(.1*h,.08*h),(.28*h,.068*h),(.285*h,.086*h),(.315*h,.086*h),(.32*h,.068*h),(.49*h,.08*h)],m,10)
    lathe(q,0.,0.,[(.47*h,.09*h),(.54*h,.19*h),(.585*h,.19*h),(.59*h,.15*h)],m,6)
    lathe(q,0.,0.,[(.58*h,.098*h),(.745*h,.098*h)],'Laternenlicht',6)
    for k in range(6):
        a = k*tau/6
        q.vertical(.108*h*cos(a),.108*h*sin(a),.58*h,.75*h,.024*h,m,n=4)
    dach = [[((r+e*(k%2 == 0))*h*cos(k*tau/12),(r+e*(k%2 == 0))*h*sin(k*tau/12),(t+f*(k%2 == 0))*h) for k in range(12)]
            for t,r,e,f in ((.735,.13,.02,0.),(.755,.235,.05,.035),(.79,.235,.045,.04),(.84,.14,.02,.01),(.885,.07,0.,0.))]
    rings(q,dach,m)
    lathe(q,0.,0.,[(.88*h,.045*h),(.905*h,.075*h),(.915*h,.05*h),(.95*h,.065*h),(.985*h,.035*h),(1.02*h,.004*h)],m,8)
    if watt:
        lichter.append(('Steinlaterne',x,d,z+.67*h,watt,.05))


def schneelaterne(b, x, d, h=.66, *, z=None, dreh=0., watt=9.):
    """A snow lantern: a broad roof on four curved legs, at the edge of the water."""
    z = boden(x,d) if z is None else z
    q, m = Ort(b,x,d,z,dreh), 'Laternenstein'
    for k in range(4):
        a = k*tau/4+pi/4
        weg = [(r*h*cos(a),r*h*sin(a),t*h) for r,t in ((.5,-.12),(.47,.12),(.36,.27),(.2,.33))]
        for p,s in zip(weg,weg[1:]):
            q.tube(p,s,.062*h,m,n=5)
    lathe(q,0.,0.,[(.31*h,.2*h),(.36*h,.33*h),(.41*h,.33*h),(.415*h,.24*h)],m,8)
    lathe(q,0.,0.,[(.41*h,.17*h),(.63*h,.17*h)],'Laternenlicht',8)
    for k in range(8):
        a = k*tau/8+pi/8
        q.vertical(.185*h*cos(a),.185*h*sin(a),.41*h,.64*h,.03*h,m,n=4)
    lathe(q,0.,0.,[(.62*h,.24*h),(.635*h,.64*h),(.69*h,.62*h),(.76*h,.43*h),(.84*h,.17*h)],m,14)
    lathe(q,0.,0.,[(.83*h,.07*h),(.87*h,.11*h),(.89*h,.07*h),(.94*h,.085*h),(1.*h,.006*h)],m,8)
    if watt:
        lichter.append(('Schneelaterne',x,d,z+.52*h,watt,.05))


def pagode(b, x, d, h, *, dreh=.3):
    """A stone tower of five roofs."""
    z = boden(x,d)
    q, m = Ort(b,x,d,z,dreh), 'Laternenstein'
    def quadrat(z_, a, auf=0.):
        return [(sx*a*(1. if ecke else .92),sy*a*(1. if ecke else .92),z_+(auf if ecke else 0.)) for sx,sy,ecke in (
            (-1,-1,1),(0,-1,0),(1,-1,1),(1,0,0),(1,1,1),(0,1,0),(-1,1,1),(-1,0,0))]
    lathe(q,0.,0.,[(-.12,.31*h/1.1),(.05*h,.31*h/1.1),(.055*h,.25*h/1.1),(.09*h,.25*h/1.1)],m,4,pi/4)
    z0 = .09*h
    for i in range(5):
        f = 1-.115*i
        a, e, k = .098*h*f, .185*h*f, (.15 if i == 0 else .082)*h
        rings(q,[quadrat(z0-.01,a),quadrat(z0+k,a)],m)
        if i == 0:
            for seite in range(4):
                s = Ort(q,0.,0.,0.,seite*pi/2)
                s.face([(.045*h*cos(t*tau/12),-.093*h-.0,z0+.08*h+.055*h*sin(t*tau/12)) for t in range(12)],'Granit dunkel')
        rings(q,[quadrat(z0+k-.006,.7*e),quadrat(z0+k+.014*h,e,.022*h),quadrat(z0+k+.03*h,.98*e,.024*h),quadrat(z0+k+.068*h,.56*e)],m)
        z0 += k+.062*h
    lathe(q,0.,0.,[(z0,.05*h),(z0+.02*h,.05*h),(z0+.03*h,.022*h)]+[v for i in range(5) for v in (
        (z0+(.04+.024*i)*h,.036*h-.003*i*h),(z0+(.052+.024*i)*h,.016*h))]+[(z0+.175*h,.024*h),(z0+.2*h,.002*h)],m,8)


def kranich(b, x, d, z, dreh, h=.86, *, buecken=False):
    """A crane of green bronze: one stands with its neck raised, the other bends to the water."""
    q, m = Ort(b,x,d,z,dreh), 'Kranichbronze'
    for s in (-1,1):
        q.tube((.02*h,s*.035*h,-.02),(-.01*h,s*.03*h,.24*h),.011*h,m,n=5)
        q.tube((-.01*h,s*.03*h,.24*h),(.0,s*.03*h,.47*h),.012*h,m,.018*h,n=5)
        for k in (-.5,0.,.5):
            q.tube((.02*h,s*.035*h,.005),(.02*h+.055*h*cos(k),s*.035*h+.055*h*sin(k),.003),.007*h,m,n=4)
    if buecken:
        rumpf = [(-.27,.6,.02),(-.2,.6,.07),(-.05,.56,.105),(.09,.5,.09),(.17,.455,.045)]
        hals = [(.14,.47,.05),(.24,.42,.036),(.31,.33,.028),(.33,.22,.024),(.37,.13,.03)]
        schnabel = (.39,.11,.02),(.47,.0,.004)
    else:
        rumpf = [(-.27,.44,.02),(-.2,.47,.07),(-.05,.52,.105),(.09,.57,.09),(.16,.62,.045)]
        hals = [(.13,.59,.05),(.2,.67,.036),(.2,.77,.027),(.16,.86,.024),(.19,.94,.03)]
        schnabel = (.21,.945,.02),(.35,.96,.004)
    for weg in (rumpf,hals):
        for p,r in zip(weg,weg[1:]):
            q.tube((p[0]*h,0.,p[1]*h),(r[0]*h,0.,r[1]*h),p[2]*h,m,r[2]*h,8)
    p, r = schnabel
    q.tube((p[0]*h,0.,p[1]*h),(r[0]*h,0.,r[1]*h),p[2]*h,m,r[2]*h,5)
    x0, z0 = rumpf[0][:2]
    for s in (-1,0,1):                    # the tail feathers
        q.tube(((x0+.06)*h,s*.03*h,(z0+.01)*h),((x0-.09)*h,s*.05*h,(z0-.09)*h),.035*h,m,.008*h,5)


lichter = []                              # real lamps, set at the end: (name, x, d, z, watts, size)
look = Random(1912)
b = city_parts()
# Boulders along the shores, in groups with gaps between them
ring = np.cumsum([0.]+[hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(TEICH.linie,TEICH.linie[1:])])
s = .3
while s < ring[-1]-.3:
    i = int(np.searchsorted(ring,s))-1
    (x,d),(u,v) = TEICH.linie[max(0,i)], richtung(TEICH.linie,max(0,i))
    dicht = sin(.41*s+1.)+.6*sin(.93*s+.4)
    r = look.uniform(.17,.34)*(1.25 if dicht > .8 else 1.)
    x, d = x-v*look.uniform(-.08,.16), d+u*look.uniform(-.08,.16)
    if dicht > -.55 and min(hypot(x-a,d-c) for a,c in BRUECKE) > .95 and not (haus.x-2.7 < x < haus.x+2.7 and abs(d-haus.y+1.9) < 1.1):
        fels(b,x,d,r,r*look.uniform(.55,1.),look,z=WASSER-.04,m='Fels' if look.random() < .7 else 'Fels dunkel')
        if look.random() < .3:
            fels(b,x+look.uniform(-.4,.4),d+look.uniform(-.4,.4),.55*r,.4*r,look,z=WASSER-.03)
    s += r*look.uniform(1.5,2.6)
for x,d,r,h in ((-1.95,.05,.42,.55),(-1.5,-.32,.28,.32),(.95,.3,.34,.4),(1.4,.05,.24,.24)):
    x0, d0 = bild(-.8,.7015)
    fels(b,x0+x,d0+d,r,h,look)
x0, d0 = bild(-2.,.84)                    # the turtle: shell, head, feet and tail
fels(b,x0,d0+.1,.62,.42,look,z=.02,n=10)
fels(b,x0+.86,d0-.15,.24,.42,look,z=-.2)
for u,v in ((.5,-.42),(-.5,-.42),(.52,.45),(-.52,.42)):
    fels(b,x0+u,d0+v,.2,.2,look,z=-.24)
fels(b,x0-.88,d0+.1,.17,.18,look,z=-.24)
for u,t,r,h in ((-9.4,.622,.46,.5),(-8.8,.626,.32,.3),(8.9,.664,.5,.5),(9.5,.668,.32,.3),(-9.3,.742,.55,.56),(-8.7,.748,.36,.3),(1.05,.5965,.3,.26),(1.75,.6035,.34,.3),
                (9.05,.5735,.36,.36),(9.4,.576,.26,.22),(-5.1,.93,.5,.45),(-4.6,.936,.32,.26),(4.,.918,.42,.4),(12.6,.72,.6,.62),(-12.4,.7,.6,.7),(-13.2,.704,.4,.4)):
    fels(b,*bild(u,t),r,h,look,m='Fels dunkel' if u > 8 else 'Fels')
b.draw('Findlinge',0,0,0)

b = city_parts()
# Stepping stones to the island of the cranes, and a few flat ones along the shore path
(x0,d0),(x1,d1) = bild(-5.15,.7225,WASSER), bild(-2.75,.7015,WASSER)
n = 6
for i in range(n):
    t = (i+.3)/(n-.2)
    x, d, r = x0+(x1-x0)*t+.1*(-1)**i*.7, d0+(d1-d0)*t+.13*(-1)**i, look.uniform(.21,.28)
    h = WASSER+.004*(i%3)
    lathe(b,x,d,[(h-.3,.8*r),(h+.02,1.04*r),(h+.09,r),(h+.105,.9*r)],'Trittstein',9,look.uniform(0,1),stretch=look.uniform(.74,.92))
for (u0,t0),(u1,t1),n in (((-6.7,.872),(-3.15,.8455),6),((-.95,.8425),(3.15,.8465),7)):   # across the lower basin by way of the turtle
    for i in range(n):
        s = (i+.5)/n
        (x,d), r = bild(u0+(u1-u0)*s,t0+(t1-t0)*s+.0035*(-1)**i,WASSER), look.uniform(.23,.3)
        h = WASSER+.004*(i%3)
        lathe(b,x,d,[(h-.3,.8*r),(h+.03,1.04*r),(h+.105,r),(h+.12,.9*r)],'Trittstein',9,look.uniform(0,1),stretch=look.uniform(.76,.94))
for u,t in ((1.62,.5735),(1.35,.5785),(1.06,.584)):
    x, d = bild(u,t)
    lathe(b,x,d,[(boden(x,d)-.1,.24),(boden(x,d)+.055,.25),(boden(x,d)+.07,.22)],'Trittstein',9,look.uniform(0,1),stretch=.8)
b.draw('Trittsteine',0,0,0)

b = city_parts()                          # the flat zigzag bridge through the irises
ZACK = [bild(u,t,WASSER) for u,t in ((.95,.7015),(1.9,.7105),(2.35,.6985),(3.5,.709),(3.95,.6965),(5.1,.7085),(5.5,.6985),(6.75,.7075))]
for i,(p,r) in enumerate(zip(ZACK,ZACK[1:])):
    l = hypot(r[0]-p[0],r[1]-p[1])
    q = Ort(b,(p[0]+r[0])/2,(p[1]+r[1])/2,WASSER,atan2(r[1]-p[1],r[0]-p[0]))
    z = .235+.006*(i%2)
    for s in (-1,1):
        q.block(0.,s*.135,z,l+.34,.25,.055,'Bohlen grau')
    for s in (-1,1):
        q.block(s*(l/2-.12),0.,z-.07,.07,.7,.075,'Teeholz')
        for t in (-1,1):
            q.vertical(s*(l/2-.12),t*.3,-.6,z+.055,.038,'Teeholz',n=7)
b.draw('Zickzacksteg',0,0,0)

b = city_parts()
for u,t,dreh,h,buecken in ((-1.15,.7105,.35,.98,False),(-.3,.7125,2.7,.94,True),(1.75,.6195,.25,1.04,False),(2.65,.6165,2.8,1.,True)):
    x, d = bild(u,t,WASSER)
    if u > 1.:                            # two of them stand in the shallows between the bridge and the tea house
        lathe(b,x,d,[(WASSER-.3,.24),(WASSER+.05,.3),(WASSER+.075,.27)],'Trittstein',9,stretch=.8)
    kranich(b,x,d,max(WASSER+.07,boden(x,d)+.01),dreh,h,buecken=buecken)
b.draw('Bronzekraniche',0,0,0)

b = city_parts()
schneelaterne(b,*bild(.72,.7045),.66,dreh=.4)
schneelaterne(b,*bild(-6.55,.648),.7,dreh=.2)
schneelaterne(b,*bild(7.75,.6015),.66,dreh=.1)
schneelaterne(b,*bild(4.75,.795),.74,dreh=.7)
for u,t,h in ((-7.75,.5925,1.),(.72,.6035,.96),(8.35,.5665,.98),(-5.35,.758,1.08),(6.7,.655,1.02),(-9.9,.679,1.06),(3.1,.93,1.12),(-9.2,.905,1.12),(10.7,.605,1.),(9.3,.758,1.1),
              (-15.,.668,1.04),(14.6,.7,1.06)):
    steinlaterne(b,*bild(u,t),h,dreh=.3*u)
b.draw('Steinlaternen',0,0,0)
b = city_parts()
pagode(b,*bild(-8.75,.6035),2.35)
pagode(b,*bild(12.9,.684),2.2,dreh=-.2)
b.draw('Steinpagoden',0,0,0)


# --- The raked garden, the gate and the fences ----------------------------------------------------------------

group('13  •  Kiesgarten und Tor')
KIES = (*bild(12.,.835),3.7,3.3)         # middle and the two half widths
FELSEN = [(-1.75,.75,.62),(1.15,1.25,.42),(.75,-.95,.72),(-1.5,-1.6,.34)]     # rocks in the gravel: place and radius of their moss


def harken():
    """Gravel in raked lines that run round the rocks."""
    mat = surface('Harkenkies','f3ebda',.9,texture=('dfd3ba',(9.,9.,9.),.002))
    g = bd._Graph(mat)
    P = g.node('NewGeometry').outputs['Position']
    x = g.node('VectorMath',P,(C,-S,0.),operation='DOT_PRODUCT').outputs['Value']
    d = g.node('VectorMath',P,(S,C,0.),operation='DOT_PRODUCT').outputs['Value']
    nah = None
    for u,v,r in FELSEN:
        a, c = g.math('SUBTRACT',x,KIES[0]+u), g.math('SUBTRACT',d,KIES[1]+v)
        e = g.math('SUBTRACT',g.math('SQRT',g.math('ADD',g.math('MULTIPLY',a,a),g.math('MULTIPLY',c,c))),r)
        nah = e if nah is None else g.math('MINIMUM',nah,e)
    ort = g.blend(g.math('LESS_THAN',nah,.62),d,nah)
    welle_ = g.math('SINE',g.math('MULTIPLY',ort,tau/.155))
    grund = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY_ADD',welle_,.36,.4),grund,color('b7a88a')))
    bump = g.bs.inputs['Normal'].links[0].from_node
    neu = g.node('Bump',.9,.02,None,welle_)
    g.set(neu.inputs['Normal'],bump.outputs[0])
    g.set(g.bs.inputs['Normal'],neu.outputs[0])


harken()
x0, d0, a, c = KIES
grid_mesh('Gravel',30,26,lambda i,j: xyz(x0+a*(2*i/30-1),d0+c*(2*j/26-1),boden(x0+a*(2*i/30-1),d0+c*(2*j/26-1))+.045),'Harkenkies')
b = city_parts()
look = Random(15)
for u,v,r in FELSEN:                      # islands of moss with their rocks
    x, d = x0+u, d0+v
    lathe(b,x,d,[(boden(x,d)+.02,1.0*r),(boden(x,d)+.1,.86*r),(boden(x,d)+.14,.55*r),(boden(x,d)+.15,.1)],'Moos',14)
    fels(b,x-.12*r,d+.1*r,.55*r,(1.75 if r > .6 else 1.2)*r,look,z=boden(x,d)+.05,m='Fels dunkel')
    fels(b,x+.5*r,d-.2*r,.32*r,.6*r,look,z=boden(x,d)+.05)
    if r > .5:
        fels(b,x-.55*r,d-.3*r,.26*r,.36*r,look,z=boden(x,d)+.05)
def kante(p, q, m='Granit', w=.16, h=.11):
    """A row of edging stones."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    k = max(1,round(l/.62))
    for i in range(k):
        t = (i+.5)/k
        x, d = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
        o = Ort(b,x,d,boden(x,d),atan2(q[1]-p[1],q[0]-p[0]))
        o.block(0.,0.,h/2-.03,l/k-.012,w,h+.06,m)
ecken = [(x0-a-.08,d0-c-.08),(x0+a+.08,d0-c-.08),(x0+a+.08,d0+c+.08),(x0-a-.08,d0+c+.08)]
for p,q in zip(ecken,ecken[1:]+ecken[:1]):
    kante(p,q)
b.draw('Trockengarten',0,0,0)


def mauer(b, p, q, h=.92):
    """A plastered garden wall under a small tiled roof."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    x, d = (p[0]+q[0])/2, (p[1]+q[1])/2
    o = Ort(b,x,d,min(boden(*p),boden(*q),boden(x,d)),atan2(q[1]-p[1],q[0]-p[0]))
    o.block(0.,0.,.06,l+.06,.3,.32,'Granit')
    o.block(0.,0.,.2+(h-.2)/2,l,.2,h-.2,'Putz ocker')
    k = max(2,round(l/1.25))
    for i in range(k+1):
        o.block(l*(i/k-.5)*.985,0.,.2+(h-.2)/2,.09,.235,h-.21,'Teeholz')
    o.block(0.,0.,h-.02,l+.04,.27,.07,'Teeholz')
    rings(o,[[(u,v,z) for u,v in ((-s,-t),(s,-t),(s,t),(-s,t))] for z,s,t in ((h+.01,l/2+.1,.3),(h+.05,l/2+.1,.3),(h+.2,l/2+.1,.055))],'Teedach')
    o.block(0.,0.,h+.215,l+.26,.13,.09,'Firstziegel')


b = city_parts()
mauer(b,(x0-a+.2,d0+c+.75),(x0+a+.6,d0+c+.75))
mauer(b,(x0+a+.75,d0+c+.6),(x0+a+.75,d0-c-.3))
b.draw('Gartenmauer',0,0,0)


def bambuszaun(b, p, q, h=.78, *, dicht=True):
    """A fence of bamboo poles tied with black cord: closed beside the gate, an open lattice farther out."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    e = (q[0]-p[0])/l, (q[1]-p[1])/l
    n = round(l/(.082 if dicht else .3))
    def at(t, o=0.):
        x, d = p[0]+e[0]*t-e[1]*o, p[1]+e[1]*t+e[0]*o
        return x, d, boden(x,d)
    for i in range(n+1):
        x, d, z = at(l*i/n,.03 if dicht or i%2 else -.03)
        b.vertical(x,d,z-.1,z+h*(1. if dicht else .98+.05*(i%2)),.037 if dicht else .024,'Bambusrohr',n=6 if dicht else 5)
    k = max(1,round(l/1.5))
    for i in range(k+1):
        x, d, z = at(l*i/k,.09)
        b.vertical(x,d,z-.1,z+h+.05,.055,'Teeholz',n=7)
    for t in (.2,.52,.84) if dicht else (.25,.5,.75,.95):
        for o in (-.034,.094) if dicht else (0.,):
            for i in range(k):
                x, d, z = at(l*i/k,o)
                u, v, w = at(l*(i+1)/k,o)
                b.tube((x,d,z+t*h),(u,v,w+t*h),.026 if dicht else .02,'Bambusrohr',n=6)
        if dicht:
            for i in range(0,round(l/.41)+1):
                x, d, z = at(min(l,.41*i),-.034)
                b.block(x,d,z+t*h,.035,.075,.068,'Bast')
    if dicht:
        for i in range(k):
            x, d, z = at(l*i/k,.03)
            u, v, w = at(l*(i+1)/k,.03)
            b.tube((x,d,z+h+.015),(u,v,w+h+.015),.045,'Bambusrohr',n=7)


def gartentor(b, x, d, dreh):
    """The entrance: two round posts, a beam and a small tiled roof, with the leaves of the gate standing open."""
    z = boden(x,d)
    q = Ort(b,x,d,z,dreh)
    for s in (-1,1):
        q.vertical(s*.82,0.,-.2,1.72,.085,'Teeholz',n=12)
        q.vertical(s*.82,.62,-.2,1.3,.06,'Teeholz',n=9)
        q.block(s*.82,.31,1.02,.06,.7,.08,'Teeholz')
        lathe(q,s*.82,0.,[(-.1,.17),(.07,.15)],'Granit dunkel',10)
        f = Ort(q,s*.74,.03,0.,1.15 if s < 0 else pi-1.15)
        for i in range(6):                # the open leaves, of upright boards
            f.block(.06+.108*i,0.,.72,.1,.025,1.14,'Teeholz hell')
        for t in (.3,1.1):
            f.block(.33,-.02,t,.66,.03,.07,'Teeholz')
        q.block(s*.82,-.02,1.36,.21,.05,.1,'Goldbronze')
    q.block(0.,0.,1.5,2.24,.1,.13,'Teeholz')
    q.block(0.,.0,1.3,1.6,.07,.09,'Teeholz')
    q.block(0.,.0,1.4,.3,.035,.12,'Weißlack')
    for s in (-1,0,1):
        q.block(s*.82,0.,1.68,.09,1.24,.09,'Teeholz')
    a, t = 1.36, .84
    profil = [(-t,1.6),(-.62*t,1.72),(-.3*t,1.87),(0.,2.06),(.3*t,1.87),(.62*t,1.72),(t,1.6)]
    for (y,u),(v,w) in zip(profil,profil[1:]):
        q.face([(-a,y,u),(a,y,u),(a,v,w),(-a,v,w)],'Teedach')
        q.face([(-a,v,w-.06),(a,v,w-.06),(a,y,u-.06),(-a,y,u-.06)],'Teeholz')
        for s in (-1,1):
            q.face([(s*a,y,u-.06),(s*a,v,w-.06),(s*a,v,w),(s*a,y,u)][::s],'Teeholz hell')
    for s in (-1,1):
        q.face([(-a,s*t,1.54),(a,s*t,1.54),(a,s*t,1.6),(-a,s*t,1.6)][::-s],'Firstziegel')
        for i in range(17):
            u = a*(2*(i+.5)/17-1)
            for (y,p0),(v,p1) in zip(profil[:3] if s < 0 else profil[3:6],profil[1:4] if s < 0 else profil[4:7]):
                q.tube((u,y,p0+.012),(u,v,p1+.012),.032,'Teedach',n=5)
        q.block(s*(a+.02),0.,2.13,.08,.24,.26,'Firstziegel')
    q.block(0.,0.,2.08,2*a+.04,.2,.09,'Firstziegel')
    q.block(0.,0.,2.145,2*a+.02,.13,.06,'Firstziegel')
    for s in (-1,1):
        y, h = -.3, 1.26
        lathe(q,s*.98,y,[(h-.15,.05),(h-.1,.09),(h,.115),(h+.1,.09),(h+.15,.05)],'Papierlampion',10)
        lathe(q,s*.98,y,[(h+.145,.055),(h+.175,.05)],'Schwarzlack',8)
        q.vertical(s*.98,y,h+.17,1.66,.007,'Schwarzlack',n=4)
    return q


b = city_parts()
TOR = (*bild(-7.06,.922),.14)
tor = gartentor(b,*TOR)
b.draw('Gartentor',0,0,0)
b = city_parts()
links_, rechts_ = tor.at((-.96,.1,0.))[:2], tor.at((.96,.1,0.))[:2]
bambuszaun(b,bild(-11.6,.9225),links_)
bambuszaun(b,rechts_,bild(-3.6,.936))
b.draw('Bambuszaun',0,0,0)
b = city_parts()
for p,q in ((bild(-16.4,.914),bild(-11.7,.9225)),(bild(-22.6,.902),bild(-16.4,.914)),(bild(-3.5,.936),bild(.6,.931)),(bild(.6,.931),bild(4.6,.914))):
    bambuszaun(b,p,q,.66,dicht=False)
b.draw('Bambusgitter',0,0,0)


# --- Windows of the works -------------------------------------------------------------------------------------

def fenster(q, x, y, z, w, h, an, *, bogen_=False, laden=False):
    """A window with a stone surround and glazing bars."""
    oben = [(x+w/2*cos(t),z+h+.42*w*sin(t)) for t in np.linspace(0,pi,7)] if bogen_ else [(x+w/2,z+h),(x-w/2,z+h)]
    hoch = h+(.42*w if bogen_ else 0.)
    q.block(x,y-.004,z+hoch/2+.005,w+.075,.03,hoch+.07,'Sandstein')
    q.face([(x-w/2,y-.024,z),(x+w/2,y-.024,z)]+[(u,y-.024,v) for u,v in oben],'Salonfenster' if an else 'cool')
    q.block(x+.004,y-.027,z+hoch/2,.018,.014,hoch,'Weißlack')
    q.block(x,y-.0265,z+.66*h,w,.013,.018,'Weißlack')
    q.block(x,y-.035,z-.015,w+.1,.07,.03,'Sandstein')
    if laden:
        for s in (-1,1):
            q.block(x+s*(w/2+.09),y-.016,z+h/2,.09,.026,h,'Gerüstgrün')


surface('Gerüstgrün','5f7f6a',.6,texture=('4a6654',(2.,2.,2.),.003))
surface('Buchsbaum','476b34',.85,texture=('2f4c22',(7.,7.,7.),.03))


# --- The avenue to the works ----------------------------------------------------------------------------------

group('15  •  Allee')
ALLEE = kurve([(-1.86,1.3),(-2.1,4.),(-2.34,8.),(-2.42,12.),(-2.3,17.),(-2.1,23.),(-1.95,31.),(-1.88,38.)],.55)
RONDELL = (*bild(-1.82,.5415),1.12)
b = city_parts()
x0, d0, r = RONDELL
teil = [p for p in ALLEE if p[1] < 14.]
for o,w,h,m in ((0.,1.06,.03,'Asphalt'),(.78,.4,.05,'Gehweg'),(-.78,.4,.055,'Gehweg')):
    band(b,[p for p in teil if p[1] > d0+(.72 if o else .3)],w,h,m,grund=boden,seite=o)
for i in range(3,len(teil)-1,2):
    (x,d),(u,v) = teil[i], richtung(teil,i)
    q = Ort(b,x,d,boden(x,d),atan2(v,u))
    q.block(0.,0.,.034,.3,.035,.006,'Weißlack')
lathe(b,x0,d0,[(-.05,r+.3),(.041,r+.3),(.042,r+.02)],'Gehweg',36,caps=False)
lathe(b,x0,d0,[(-.05,r+.03),(.0335,r+.03)],'Asphalt',36)
lathe(b,x0,d0,[(.0,.5),(.09,.48),(.12,.3),(.125,.05)],'Rasen',24)
lathe(b,x0,d0,[(.0,.56),(.07,.56),(.075,.49)],'Sandstein',24,caps=False)
b.draw('Allee',0,0,0)


# --- The chemical works ---------------------------------------------------------------------------------------

group('20  •  Chemiewerk')
WERKSTOR = 13.4                           # depth of the gate of the works


def luft(d):
    """The air in front of the works: every row a step paler."""
    return float(np.interp(d,(10.,14.,20.,28.,42.),(.0,.04,.12,.21,.33)))


def mantel(name, tone, dunkel, rau, metall, bahnen=.3, tief=.7):
    """Sheet cladding in courses with a dark joint between them."""
    mat = surface(name,tone,rau,metall,(dunkel,(1.5,1.5,.4),.003))
    g = bd._Graph(mat)
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    weg = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',z,bahnen)),.5))
    fuge = g.math('MULTIPLY',g.math('SUBTRACT',weg,.5-.02/bahnen),bahnen/.012,clamp=True)
    grund = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',fuge,tief),grund,color(bd._shade(dunkel,.62))))


mantel('Silberblech','e2e5e6','b9c0c5',.3,.72)
mantel('Silberblech matt','c3cace','9aa3a9',.42,.6,.36)
mantel('Silberblech warm','e2dccf','bfb6a6',.36,.5,.27)
mantel('Tankweiß','f5f2eb','dcd7cd',.5,0.,.33,.3)
surface('Stahl','9ea7ac',.5,.45,('828b91',(3,3,3),.002))
surface('Stahl dunkel','6d7478',.62,.35,('565c60',(5,5,5),.002))
surface('Geländer','e3bb3f',.5,.1)
surface('Beton','c8c1b4',.82,texture=('a8a195',(1.6,1.8,1.1),.006))
surface('Dach hell','c9c6bd',.82,texture=('aeaba2',(.8,.8,.8),.004))
surface('Werkspflaster','a79f93',.9,texture=('8c847a',(1.3,1.3,1.3),.006))
for name,tone in (('Gerüst blau','6f92a8'),('Gerüst beige','c6baa0'),('Gerüst grau','9ca4a8'),
                  ('Rohr gelb','e2b440'),('Rohr rot','bb4a32'),('Rohr grün','578f66'),('Rohr blau','4878a4'),('Rohr weiß','ecebe4')):
    surface(name,tone,.5,.12,(bd._shade(tone,.82),(2,2,2),.002))
SPARK = bd._spark('ffdca8',9.), bd._spark('ffc27a',9.), bd._spark('f1f5ff',8.), bd._spark('ffdca8',9.), bd._spark('ffc27a',9.)
ROT = bd._spark('ff4a30',10.)
ROHRE = 'Silberblech matt','Stahl','Rohr weiß','Rohr gelb','Silberblech matt','Rohr grün','Rohr rot','Stahl','Rohr blau'


def funke(b, x, y, z, g=.034, ton=None):
    """A lamp of a few lit faces, no light of its own."""
    b.block(x,y,z,g,g,g,ton or SPARK[int(91*abs(x+1.7*y+2.3*z))%5])


def rohr(b, weg, r, m, n=6):
    """A pipe through the points, mitred at every bend."""
    p = [Vector(v) for v in weg]
    t = [(q-a).normalized() for a,q in zip(p,p[1:])]
    s = t[0].orthogonal().normalized()
    o, vs = t[0].cross(s), []
    for i,q in enumerate(p):
        lauf = t[max(0,i-1)]
        e = (lauf+t[min(i,len(t)-1)]).normalized()
        for k in range(n):
            u = (s*cos(k*tau/n)+o*sin(k*tau/n))*r
            vs.append(q+u-lauf*(u.dot(e)/lauf.dot(e)))
        if 0 < i < len(t):
            s, o = s-e*(2*s.dot(e)), o-e*(2*o.dot(e))
    fs = [(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(p)-1) for k in range(n)]
    b.add(vs,fs+[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))],m)


def buehne(b, x, y, r, z, a0, a1, *, breit=.15, lampen=2):
    """A platform round a vessel between two angles, with its rail and lamps."""
    n = max(3,round((a1-a0)/.55))
    w = [a0+(a1-a0)*i/n for i in range(n+1)]
    at = lambda a,q,h: (x+q*cos(a),y+q*sin(a),h)
    o = r+breit
    for a,c in zip(w,w[1:]):
        b.face([at(a,r-.01,z),at(a,o,z),at(c,o,z),at(c,r-.01,z)],'Stahl dunkel')
        b.face([at(a,o,z-.035),at(c,o,z-.035),at(c,o,z),at(a,o,z)],'Stahl')
        b.face([at(c,r-.01,z-.03),at(c,o,z-.035),at(a,o,z-.035),at(a,r-.01,z-.03)],'Stahl dunkel')
        for h in (.06,.12):
            b.tube(at(a,o-.01,z+h),at(c,o-.01,z+h),.0075,'Geländer',n=3)
    for a in w[::2]:
        b.tube(at(a,o-.01,z),at(a,o-.01,z+.12),.008,'Geländer',n=3)
    for i in range(lampen):
        funke(b,*at(a0+(a1-a0)*(i+.5)/lampen,o+.012,z+.16))


def kolonne(b, x, y, h, r, rng, *, m='Silberblech', stufe=0., dampf=1.):
    """A distillation column with platforms, ladders and the vapour pipe that comes down from its head."""
    n, kurz = 14, r*(.76 if stufe else 1.)
    kopf = h-.5*r
    lathe(b,x,y,[(0,1.12*r),(.3,1.12*r)],'Beton',n,caps=False)
    lathe(b,x,y,[(.28,r)]+([(stufe*h,r),(stufe*h+.7*r,kurz)] if stufe else [])+[(kopf,kurz),(h-.24*r,.87*kurz),(h-.07*r,.5*kurz),(h,.03)],m,n)
    q = lambda z: r if not stufe or z < stufe*h else kurz
    z, seite, unten = rng.uniform(.7,1.), rng.choice((-1,1)), .3
    while z < kopf-.4:
        if not stufe*h-.15 < z < stufe*h+r+.1:
            s = rng.uniform(2.4,4.2)
            buehne(b,x,y,q(z),z,-1.6-s*rng.uniform(.4,.6),-1.6+s*rng.uniform(.4,.6))
            w = -1.6+seite*rng.uniform(.4,.9)
            p = q(unten)+.06
            b.tube((x+p*cos(w),y+p*sin(w),unten),(x+p*cos(w),y+p*sin(w),z+.1),.02,'Stahl dunkel',n=4)
            unten, seite = z, -seite
        z += rng.uniform(.62,1.05)
    buehne(b,x,y,kurz,kopf,0.,tau,lampen=3)
    k, c, s = .3*kurz+.015, cos(dampf), sin(dampf)
    aus = r+k+.05
    rohr(b,[(x,y,h-.05),(x,y,h+.22*r+.07),(x+.3*aus*c,y+.3*aus*s,h+.34*r+.1),(x+.75*aus*c,y+.75*aus*s,h+.3*r+.08),(x+aus*c,y+aus*s,h+.02),(x+aus*c,y+aus*s,1.)],
         k,'Silberblech matt',8)
    funke(b,x,y-kurz-.2,h+.12,.04,ROT if h > 4. else None)


def trommel(b, p, q, r, m='Silberblech', n=10):
    """A lying vessel with dished ends."""
    p, q = Vector(p), Vector(q)
    l, a = (q-p).length, (q-p).normalized()
    s = Vector((0,0,1)).cross(a).normalized()
    o = a.cross(s)
    rings(b,[[p+a*t+(s*cos(k*tau/n)+o*sin(k*tau/n))*r*f for k in range(n)]
             for t,f in ((-.42*r,.12),(-.2*r,.8),(0,1.),(l,1.),(l+.2*r,.8),(l+.42*r,.12))],m)


def rohrbruecke(b, p, q, hoehe, rng, *, breite=.7, lagen=2, m='Stahl'):
    """A pipe rack from p to q: portal frames that carry decks of pipes."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    e = (q[0]-p[0])/l, (q[1]-p[1])/l
    at = lambda u,v,z: (p[0]+u*e[0]-v*e[1],p[1]+u*e[1]+v*e[0],z)
    k = max(1,round(l/1.1))
    for i in range(k+1):
        u = l*i/k
        for v in (-breite/2,breite/2):
            b.tube(at(u,v,0),at(u,v,hoehe+.12),.034,m,n=4)
        for j in range(lagen):
            b.tube(at(u,-breite/2,hoehe-.3*j-.035),at(u,breite/2,hoehe-.3*j-.035),.026,m,n=4)
        if i%2 == 0:
            funke(b,*at(u,-breite/2-.05,hoehe+.17))
    for j in range(lagen):
        v, z = -breite/2+.05, hoehe-.3*j-.004
        while v < breite/2-.05:
            r = rng.choice((.024,.03,.036,.05))
            b.tube(at(-.1,v+r,z+r),at(l+.1,v+r,z+r),r,rng.choice(ROHRE),n=5)
            v += 2*r+.02


def gestell(b, x, y, w, l, stufen, hub, rng, m='Gerüst blau', nx=3):
    """A process structure: columns, beams and floors, with drums and vessels on them."""
    hoch = stufen*hub
    px = [x-w/2+w*i/(nx-1) for i in range(nx)]
    for u in px:
        for v in (y-l/2,y+l/2):
            b.block(u,v,(hoch+.25)/2,.075,.075,hoch+.25,m)
    for k in range(stufen):
        z = hub*(k+1)
        for v in (y-l/2,y+l/2):
            b.block(x,v,z-.06,w,.05,.075,m)
        b.block(x,y,z-.004,w+.2,l+.2,.026,'Stahl dunkel')
        a, c = w/2+.09, l/2+.09
        weg = [(x-a,y+c),(x-a,y-c),(x+a,y-c),(x+a,y+c)]
        for (i,j),(u,v) in zip(weg,weg[1:]):
            for h in (.065,.125):
                b.tube((i,j,z+h),(u,v,z+h),.0075,'Geländer',n=3)
            for t in range(4):
                b.tube((i+(u-i)*t/4,j+(v-j)*t/4,z),(i+(u-i)*t/4,j+(v-j)*t/4,z+.125),.0075,'Geländer',n=3)
        for u,v in zip(px,px[1:]):
            funke(b,(u+v)/2,y-c-.01,z-.08,.038)
            if rng.random() < .5:
                b.tube((u,y-l/2-.01,hub*k),(v,y-l/2-.01,z-.05),.016,m,n=4)
    for k in range(stufen+1):
        z, frei = hub*k+.01, hub-.12 if k < stufen else .85
        for i in range(nx-1):
            u, v = (px[i]+px[i+1])/2, w/(nx-1)
            art, t = rng.choice(('liegend','stehend','stehend','kasten')), rng.choice(('Silberblech','Silberblech matt','Tankweiß','Silberblech warm','Rohr blau'))
            if art == 'liegend':
                r = min(.3*frei,rng.uniform(.13,.19))
                trommel(b,(u-.28*v,y,z+1.5*r),(u+.28*v,y,z+1.5*r),r,t)
            elif art == 'stehend':
                for s in (-.24,.2):
                    r = rng.uniform(.09,.14)
                    lathe(b,u+s*v,y+rng.uniform(-.2,.1)*l,[(z,.6*r),(z+.06,r),(z+.78*frei,r),(z+.9*frei,.4*r)],t,8)
            else:
                b.block(u,y+.1*l,z+.3*frei,.55*v,.45*l,.6*frei,rng.choice(('Rohr weiß','Silberblech matt','Gerüst beige')))
    for s in (-1,1):                      # a stair on one side
        for k in range(stufen):
            v0, v1 = (y-.42*l,y+.42*l) if k%2 == 0 else (y+.42*l,y-.42*l)
            if s > 0:
                b.tube((x+w/2+.22,v0,hub*k+.02),(x+w/2+.22,v1,hub*(k+1)-.01),.045,'Stahl dunkel',n=4)
        b.tube((x+w/2+.22,y+s*.42*l,0),(x+w/2+.22,y+s*.42*l,hoch+.1),.02,m,n=4)


def tank(b, x, y, r, h, m='Tankweiß'):
    """A storage tank with a low cone roof, a winding stair and a rail."""
    lathe(b,x,y,[(0,r),(h,r)],m,20,caps=False)
    lathe(b,x,y,[(h-.05,1.02*r),(h,1.02*r),(h+.13*r,.05)],'Dach hell',20)
    lathe(b,x,y,[(.45*h,1.012*r),(.45*h+.025,1.012*r)],'Stahl',20)
    rohr(b,[(x+(r+.05)*cos(-1.9+1.5*t),y+(r+.05)*sin(-1.9+1.5*t),.03+t*(h-.02)) for t in (i/8 for i in range(9))],.034,'Stahl dunkel',4)
    ring = [(x+.99*r*cos(k*tau/12),y+.99*r*sin(k*tau/12)) for k in range(13)]
    for (u,v),(i,j) in zip(ring,ring[1:]):
        b.tube((u,v,h+.1),(i,j,h+.1),.0075,'Geländer',n=3)
        b.tube((u,v,h),(u,v,h+.1),.0075,'Geländer',n=3)
    funke(b,x+1.03*r*cos(-.6),y+1.03*r*sin(-.6),h+.18)


def kugel(b, x, y, r, m='Tankweiß'):
    """A pressure sphere on its ring of legs."""
    c = 1.3*r
    lathe(b,x,y,[(c+r*sin(t),max(.03,r*cos(t))) for t in (radians(-90+18*i) for i in range(11))],m,18)
    for k in range(8):
        w, v = k*tau/8, (k+1)*tau/8
        p, q = (x+.98*r*cos(w),y+.98*r*sin(w)), (x+.98*r*cos(v),y+.98*r*sin(v))
        b.tube((*p,0),(*p,c),.042*r+.012,m,n=6)
        b.tube((*p,.08),(*q,.75*c),.009,'Stahl',n=3)
        b.tube((*p,.75*c),(*q,.08),.009,'Stahl',n=3)
    lathe(b,x,y,[(c-.02,1.014*r),(c+.02,1.014*r)],'Stahl',18)
    buehne(b,x,y,.03,2.31*r,0,tau,breit=.27*r,lampen=2)


def schlot(b, x, y, h, r, *, m='Klinker', ringe=True, rauch=0.):
    """A slim chimney, of brick with stone rings or of concrete with warning bands."""
    q = lambda z: r*(1-.42*(z/h)**.85)
    n = 9
    for i in range(n):
        p, c = h*i/n, h*(i+1)/n
        f = m if m == 'Klinker' or i < n-4 else ('Rohr rot','Rohr weiß')[i%2]
        lathe(b,x,y,[(p,q(p)),(c,q(c))],f,12,caps=i == n-1)
    lathe(b,x,y,[(0.,1.5*r),(.35,1.5*r),(.42,1.05*r)],'Sandstein' if m == 'Klinker' else 'Beton',12,caps=False)
    for t in (.9,.945,.985) if m == 'Klinker' else (.62,.96):
        lathe(b,x,y,[(t*h-.02,1.12*q(t*h)),(t*h+.025,1.16*q(t*h))],'Sandstein' if m == 'Klinker' else 'Stahl dunkel',12)
    for a in (-2.4,-.7):
        funke(b,x+1.2*q(h)*cos(a),y+1.2*q(h)*sin(a),.975*h,.05,ROT)
    b.tube((x,y-r-.01,.3),(x,y-q(h)-.02,.95*h),.014,'Stahl dunkel',n=4)
    if rauch:
        b.plumes = getattr(b,'plumes',[])+[(.985*h,.8*q(h),rauch)]


def treppengiebel(w, h, stufen=4, steil=.62):
    """The outline of a stepped gable, counterclockwise, from its foot at height h."""
    s = w/2/(stufen+.55)
    recht = [(w/2,h-.02)]
    for i in range(stufen):
        recht += [(w/2-s*i,h+.1+steil*s*1.55*i),(w/2-s*(i+1),h+.1+steil*s*1.55*i)]
    recht += [(w/2-s*stufen,h+.1+steil*s*1.55*stufen)]
    return recht+[(-u,v) for u,v in reversed(recht)]


def halle(w, l, h, rng, *, klinker='Klinker', stufen=4, dach='Schiefer', uhr=False):
    """A brick workshop of about 1900: stepped gable, tall arched windows, a skylight along the ridge."""
    b = city_parts()
    b.block(0.,l/2,h/2,w,l,h,klinker)
    umriss = treppengiebel(w+.05,h,stufen)
    spitze = max(v for _,v in umriss)
    first = spitze-.14
    rings(b,[[(-w/2-.05,y,h-.03),(w/2+.05,y,h-.03),(0.,y,first)] for y in (l,.06)],dach)
    for y in (-.03,l-.05):
        polygon(b,umriss,y,.1,klinker)
    s = [v for v in umriss]
    for (u,v),(i,j) in zip(s,s[1:]):      # stone copings on the steps
        if abs(v-j) < 1e-6 and v > h:
            b.block((u+i)/2,.02,v+.012,abs(u-i)+.04,.16,.03,'Sandstein')
    for z in (.12,h-.05):
        b.block(0.,l/2-.01,z,w+.05,l+.06,.05,'Sandstein')
    for k in (-1,1):                      # flat buttresses
        for x in (.485*w,.17*w):
            b.block(k*x,-.05,h/2+.1,.07,.05,h+.2,'Klinker dunkel')
    for x,b_,z0,z1 in ((-.325*w,.2*w,.22,h*.66),(.325*w,.2*w,.22,h*.66),(0.,.24*w,.12,h*.76)):
        bogen_ = [(x+b_/2*cos(t),z1+b_/2*sin(t)) for t in np.linspace(0,pi,9)]
        b.face([(x-b_/2,-.036,z0),(x+b_/2,-.036,z0)]+[(u,-.036,v) for u,v in bogen_],'Werkfenster' if rng.random() < .8 else 'cool')
        for i in (.32,.68):
            b.block(x+b_*(i-.5),-.042,(z0+z1)/2+.06,.014,.02,z1-z0+.18,'Stahl dunkel')
        for i in range(1,4):
            b.block(x,-.041,z0+(z1-z0)*i/3.4,b_,.018,.014,'Stahl dunkel')
        ring = [(x+(b_/2+.035)*cos(t),z1+(b_/2+.035)*sin(t)) for t in np.linspace(0,pi,9)]
        for (p,q),(u,v),(i,j),(k,m) in zip(bogen_,ring,ring[1:],bogen_[1:]):
            b.face([(p,-.05,q),(u,-.05,v),(i,-.05,j),(k,-.05,m)],'Sandstein')
    r = .085*w
    b.face([(r*cos(i*tau/14),-.036,h+.24*w+r*sin(i*tau/14)) for i in range(14)],'Weißlack' if uhr else 'honey')
    if uhr:
        b.block(0.,-.042,h+.24*w+.35*r,.012,.012,.7*r,'Schwarzlack')
        b.block(.25*r,-.043,h+.24*w,.5*r,.012,.012,'Schwarzlack')
    b.block(0.,l/2,first+.05,.34*w,.82*l,.16,'Stahl')
    rings(b,[[(-.2*w,y,first+.12),(.2*w,y,first+.12),(0.,y,first+.26)] for y in (.92*l,.08*l)],'Oberlicht')
    b.tube((0.,.07*l,first+.265),(0.,.93*l,first+.265),.016,'Stahl dunkel',n=5)
    for i in range(6):                    # glazing bars of the skylight
        y = l*(.08+.84*i/5)
        for s in (-1,1):
            b.tube((s*.2*w,y,first+.126),(0.,y,first+.266),.013,'Stahl dunkel',n=4)
    for k in range(5):                    # windows along the visible flank
        for s in (-1,1):
            y = l*(k+.6)/5.2
            b.face([(s*(w/2+.006),y+.13*s*i,z) for i,z in ((-1,.3),(1,.3),(1,.74*h),(.6,.83*h),(-.6,.83*h),(-1,.74*h))],'Werkfenster' if rng.random() < .6 else 'cool')
    funke(b,-.3*w,-.1,.3*h+.5)
    funke(b,.3*w,-.1,.3*h+.5)
    return b


def bueroscheibe(w, t, h, stock, rng):
    """The white office slab: bands of windows between slim white ribs, plant on its roof."""
    b = city_parts()
    b.block(0.,0.,h/2,w,t,h,'Rohr weiß')
    hub, n = (h-.3)/stock, 9
    for k in range(stock):
        z = .24+hub*(k+.5)
        for i in range(n):
            u = w*((i+.5)/n-.5)*.97
            a, c = .37*w/n, .31*hub
            b.face([(u-a,-t/2-.006,z-c),(u+a,-t/2-.006,z-c),(u+a,-t/2-.006,z+c),(u-a,-t/2-.006,z+c)],'Werkfenster' if rng.random() < .42 else 'cool')
        for i in range(3):
            v = t*((i+.5)/3-.5)*.94
            for s in (-1,1):
                b.face([(s*(w/2+.006),v-s*.13*t,z-c),(s*(w/2+.006),v+s*.13*t,z-c),(s*(w/2+.006),v+s*.13*t,z+c),(s*(w/2+.006),v-s*.13*t,z+c)],
                       'Werkfenster' if rng.random() < .3 else 'cool')
    for i in range(n+1):
        b.block(w*(i/n-.5)*.985,-t/2-.02,h/2+.06,.022,.04,h-.12,'Weißlack')
    b.block(0.,0.,h+.03,w+.06,t+.06,.07,'Weißlack')
    b.block(-.1*w,.05,h+.17,.5*w,.5*t,.24,'Silberblech matt')
    b.block(0.,-.1,.13,w+.2,t+.2,.2,'Sandstein')
    for x in (-.4,.4):
        funke(b,x*w,-.2,h+.1,.05,ROT)
    return b


def stelle(name, u, d, teile, turn=0., **look):
    """Stand something in the works at depth d, where it appears u metres from the middle of the frame."""
    z = float(fern(d))
    look = dict(dict(haze=luft(d)),**look)
    return bd.put(teile,name,u/lens.scale(d,z),d,z,turn,**look)


def werksgrund():
    """The paving of the works, and the meadows round it that reach the bank of the Rhine."""
    def flaeche(name, u0, u1, d0, d1, n, k, hub, m):
        ds = np.linspace(d0,d1,k+1)
        def punkt(i, j):
            d = ds[j]
            z = float(fern(d))
            return xyz((u0+(u1-u0)*i/n)/lens.scale(d,z),d,z+hub)
        grid_mesh(name,n,k,punkt,m)
    flaeche('Field',-27.,27.,13.6,UFER,44,24,-.1,bd._matter('8fae5c',(12.,.02,UFER,.3),.1,shade=.8,grain=.9))
    flaeche('Road bed',-12.4,25.,WERKSTOR-.4,38.2,30,20,.02,bd._matter('b0a89d',(12.,.02,UFER,.3),.1,shade=.86,grain=1.2))


werksgrund()
rng = Random(1891)
teil = [p for p in ALLEE if p[1] > 13.6]    # the main street of the works runs on from the avenue to the river
for k in range(0,len(teil)-1,9):
    b = city_parts()
    stueck = teil[k:k+10]
    band(b,stueck,1.,.034,'Asphalt',grund=lambda x,d: float(fern(d)))
    for o in (-.72,.72):
        band(b,stueck,.3,.05,'Gehweg',grund=lambda x,d: float(fern(d)),seite=o)
    for i in range(1,len(stueck)-1,3):
        (x,d),(u,v) = stueck[i], richtung(stueck,i)
        q = Ort(b,x,d,float(fern(d)),atan2(v,u))
        q.block(0.,0.,.037,.3,.03,.006,'Weißlack')
    bd.veil(b,luft(stueck[len(stueck)//2][1])).draw('Werksstraße',0,0,0)

# The gate: two brick lodges, a clock over the passage, a wall to both sides
b = city_parts()
x0 = float(np.interp(WERKSTOR,[p[1] for p in ALLEE],[p[0] for p in ALLEE]))
q = Ort(b,x0,WERKSTOR,float(fern(WERKSTOR)))
for s in (-1,1):
    q.block(s*1.42,.25,.42,1.15,.8,.84,'Klinker')
    frieze(q,s*1.42,.25,[(.82,1.3,.95),(1.2,.5,.05)],'Schiefer')
    q.block(s*1.42,.25,.1,1.2,.85,.2,'Sandstein')
    for i in (-1,0,1):
        fenster(q,s*1.42+.32*i,-.15,.3,.15,.27,i != s,bogen_=True)
    q.block(s*.76,.0,.62,.2,.24,1.24,'Klinker dunkel')
    q.block(s*.76,.0,1.26,.27,.3,.05,'Sandstein')
q.block(0.,.0,1.38,1.86,.13,.17,'Klinker')
polygon(q,[(-.34,1.45),(.34,1.45),(.34,1.66),(.2,1.66),(.2,1.8),(-.2,1.8),(-.2,1.66),(-.34,1.66)],-.05,.1,'Klinker')
q.face([(.13*cos(i*tau/14),-.056,1.6+.13*sin(i*tau/14)) for i in range(14)],'Papierlampion')
q.block(0.,-.06,1.645,.012,.01,.09,'Schwarzlack')
q.block(.035,-.061,1.6,.07,.01,.012,'Schwarzlack')
q.block(.33,-.12,.36,.62,.03,.03,'Rotlack')
for s,lang in ((-1,9.),(1,24.)):          # the wall
    n = round(lang/1.5)
    for i in range(n):
        q.block(s*(2.02+1.5*(i+.5)),.3,.24,1.5-.01,.12,.5,'Klinker')
        q.block(s*(2.02+1.5*(i+.5)),.3,.5,1.5-.02,.17,.04,'Sandstein')
        q.block(s*(2.02+1.5*i),.3,.3,.17,.19,.62,'Klinker dunkel')
bd.veil(b,.03).draw('Werkstor',0,0,0)

# Brick halls in the front row
for u,d,w,l,h,stufen,uhr,turn in ((1.3,14.4,1.62,3.1,1.62,4,False,.04),(3.1,14.1,1.62,3.4,1.62,4,False,.04),(4.95,14.4,1.75,3.1,1.8,5,True,.04),
                                  (6.8,14.1,1.62,3.4,1.62,4,False,.04),(8.65,14.5,1.62,3.,1.56,4,False,.04),(12.6,15.2,1.7,2.4,1.5,4,False,-.05),
                                  (14.5,15.4,1.7,2.3,1.5,4,False,-.05),(19.6,16.,1.9,1.9,1.5,5,False,-.05),(-5.2,15.4,1.6,2.4,1.3,4,False,.06)):
    stelle('Werkhalle',u,d,halle(w,l,h,rng,klinker='Klinker' if u != 3.1 else 'Klinker dunkel',stufen=stufen,uhr=uhr,dach=('Schiefer','Dach hell')[u in (3.1,12.6)]),turn,
           flood=.18)

# The power house with its slim chimneys
def kraftwerk():
    b = halle(2.5,3.4,2.1,rng,stufen=6,klinker='Klinker dunkel')
    b.block(2.1,1.6,.8,1.7,3.,1.6,'Klinker')
    b.block(2.1,1.6,1.62,1.78,3.08,.06,'Sandstein')
    for i in range(4):
        b.face([(1.42+.45*i+e*.13,.094,z) for e,z in ((-1,.4),(1,.4),(1,1.1),(.6,1.24),(-.6,1.24),(-1,1.1))],'Werkfenster' if i != 2 else 'cool')
    return b
stelle('Kraftwerk',10.7,19.2,kraftwerk(),.02,flood=.15)
for u,d,h,r,m,rauch in ((.62,25.,4.9,.17,'Klinker',0.),(9.35,24.,5.4,.17,'Klinker',0.),(10.55,24.6,5.55,.17,'Klinker',1.5),(11.75,25.2,5.4,.17,'Klinker',0.),
                        (3.7,31.,5.15,.19,'Beton',0.),(15.6,29.,6.1,.22,'Beton',1.7),(20.6,30.,5.6,.2,'Beton',0.),(-10.8,27.,4.6,.16,'Klinker',0.)):
    b = city_parts()
    schlot(b,0.,0.,h,r,m=m,rauch=rauch)
    stelle('Schornstein',u,d,b)

# Columns, structures and pipe racks, from the avenue to the right edge
def anlage(name, u, d, hoehen, stufen, m, breit=2.1, hub=.92):
    b = city_parts()
    gestell(b,0.,.3,breit,1.,stufen,hub,rng,m)
    for i,(x,y,h,r,stufe) in enumerate(hoehen):
        kolonne(b,x,y,h,r,rng,m=('Silberblech','Silberblech warm','Silberblech')[i%3],stufe=stufe,dampf=rng.uniform(.2,2.6))
    stelle(name,u,d,b,rng.uniform(-.06,.06))
anlage('Destillation A',2.4,19.6,((-1.5,-.3,3.7,.17,0.),(-1.02,.95,5.,.2,.5),(1.52,-.2,4.1,.18,0.),(.35,1.3,3.5,.23,0.)),3,'Gerüst blau')
anlage('Destillation B',5.4,21.4,((-1.45,.0,4.1,.18,.55),(1.42,.1,3.5,.2,0.),(1.95,.75,4.0,.15,0.)),2,'Gerüst beige')
anlage('Destillation C',13.6,20.6,((-1.5,-.2,4.3,.19,0.),(1.46,.0,3.7,.22,.5),(1.98,.9,4.5,.17,0.),(-.5,1.2,3.6,.18,0.)),3,'Gerüst grau')
anlage('Destillation D',18.,22.4,((-1.45,.1,4.5,.2,.5),(1.45,-.1,3.8,.18,0.),(-.2,1.2,4.2,.17,0.)),3,'Gerüst blau')
anlage('Versuchsanlage',-7.6,23.,((-1.4,.1,2.6,.15,0.),(1.4,.1,3.1,.16,0.)),2,'Gerüst beige',1.9,.75)
b = city_parts()
for p,q,h in (((-1.3,18.2),(9.4,18.35),1.15),((9.9,18.3),(25.,18.7),1.15),((-3.2,18.3),(-12.6,18.5),1.05),((8.7,19.),(8.4,32.),1.2),((-.2,27.4),(7.8,27.8),1.2),
              ((9.1,27.6),(25.,28.6),1.2)):
    s = city_parts()
    rohrbruecke(s,p,q,h,rng)
    d = (p[1]+q[1])/2
    s.vs = [(x,y,z+float(fern(y))) for x,y,z in s.vs]
    bd.veil(s,luft(d)).draw('Rohrbrücke',0,0,0)
# Tanks and spheres by the river
for u,d,r,h in ((5.2,33.,.62,.85),(6.8,33.4,.66,.8),(8.4,33.,.7,.8),(10.2,33.4,.66,.85),(12.1,33.,.72,.8),(17.2,33.6,.7,.85),(19.2,34.,.72,.85),(21.2,33.6,.66,.85),
                (6.,35.6,.52,.6),(7.7,35.8,.52,.6),(9.4,35.7,.52,.6),(11.2,35.8,.52,.6),(-8.2,32.,.6,.7),(-9.8,32.4,.62,.7),(-11.4,32.,.6,.7)):
    b = city_parts()
    tank(b,0.,0.,r,h)
    stelle('Tank',u,d,b)
for u,d in ((14.1,33.),(15.5,33.4)):
    b = city_parts()
    kugel(b,0.,0.,.52)
    stelle('Kugelbehälter',u,d,b)
# The white office slab and lower blocks beside it
stelle('Bürohochhaus',-4.45,25.,bueroscheibe(1.62,.62,3.35,13,rng),.12,flood=.12)
def labor(w, t, stock, wand, rng):
    """A flat laboratory block with bands of windows."""
    b = city_parts()
    h = .3*stock+.1
    b.block(0.,0.,h/2,w,t,h,wand)
    b.block(0.,0.,h+.02,w+.05,t+.05,.07,'Weißlack')
    n = max(3,round(w/.24))
    for k in range(stock):
        for i in range(n):
            u, z = w*((i+.5)/n-.5)*.96, .3*k+.24
            a = .39*w/n
            b.face([(u-a,-t/2-.006,z-.075),(u+a,-t/2-.006,z-.075),(u+a,-t/2-.006,z+.075),(u-a,-t/2-.006,z+.075)],'Werkfenster' if rng.random() < .4 else 'cool')
    for i in range(3):
        b.block(w*(.28*i-.28),.05,h+.15,.3,.3,.2,('Silberblech matt','Rohr weiß','Stahl')[i])
    funke(b,-.3*w,-t/2-.05,.34)
    funke(b,.3*w,-t/2-.05,.34)
    return b
for u,d,w,t,stock,wand,turn in ((-6.6,19.6,2.6,1.,4,'Rohr weiß',.05),(-9.4,20.4,2.2,1.,3,'Klinker',.05),(-9.9,15.4,2.4,1.1,3,'Rohr weiß',.05),(-11.7,24.,2.,1.,4,'Gerüst beige',.1),
                                (-6.3,30.5,2.8,.9,3,'Rohr weiß',.0),(-10.6,28.4,2.4,1.,3,'Klinker',.0),(-.35,21.8,1.1,1.4,3,'Klinker',.03),(-.2,30.4,1.5,1.,4,'Rohr weiß',.0),
                                (17.,17.6,2.4,1.,3,'Rohr weiß',-.05),(22.2,19.,2.4,1.1,4,'Klinker',-.08),(22.,24.6,2.,1.,5,'Rohr weiß',-.08),(12.6,29.8,2.6,1.,3,'Klinker',0.),
                                (18.4,29.6,2.4,1.,4,'Gerüst beige',0.),(2.8,33.6,2.,.9,2,'Klinker',0.),(-6.4,34.4,2.6,.8,1,'Rohr weiß',0.),(.5,34.8,1.4,.8,1,'Rohr weiß',0.)):
    stelle('Labor',u,d,labor(w,t,stock,wand,rng),turn,flood=.1)
b = city_parts()                          # street lamps, seen as points of light
for k,(x,d) in enumerate(ALLEE):
    if d > 14.2 and k%4 == 0:
        z = float(fern(d))
        for s in (-1,1):
            b.vertical(x+s*.58,d,z,z+.52,.012,'Stahl dunkel',n=4)
            funke(b,x+s*.52,d,z+.53,.045)
for _ in range(150):
    d = rng.uniform(14.5,38.)
    u = rng.uniform(-12.2,23.)
    x, z = u/lens.scale(d,float(fern(d))), float(fern(d))
    b.vertical(x,d,z,z+.45,.011,'Stahl dunkel',n=4)
    funke(b,x,d-.03,z+.46,.04)
bd.veil(b,.16).draw('Werkslampen',0,0,0)


def baeume(name, orte, toene=('5c7d3e','6f9148','4d6c38','83a254')):
    """Trees that stand in the haze: three uneven lobes each. orte lists (x, d, height, radius)."""
    look, je = Random(len(orte)), {}
    for x,d,h,r in orte:
        z, ton = float(fern(d)) if d > RAND else 0., look.choice(toene)
        for k in range(3):
            a = 2.1*k+look.uniform(0,1.)
            u, v, w, q = x+.42*r*cos(a)*(k > 0), d+.34*r*sin(a)*(k > 0), z+(.62,.44,.5)[k]*h, r*(.82,.66,.6)[k]
            b = je.setdefault((luft(d),bd._shade(ton,(1.08,.92,1.)[k])),city_parts())
            reihen = []
            for t,s in ((-.95,.3),(-.45,.86),(.12,1.),(.62,.72),(1.,.16)):
                dreh = look.uniform(0,.8)
                reihen.append([(u+q*s*e*cos(dreh+i*tau/7),v+q*s*e*sin(dreh+i*tau/7),w+t*.36*h*(1. if k else 1.05)) for i in range(7) for e in (look.uniform(.84,1.16),)])
            rings(b,reihen,'x')
        je[luft(d),bd._shade(ton,1.)] = je.get((luft(d),bd._shade(ton,1.)),city_parts())
        je[luft(d),bd._shade(ton,1.)].vertical(x,d,z-.05,z+.35*h,.035*h,'x',n=4)
    gruppen = {}
    for (dunst,ton),b in je.items():      # one object for each step of haze
        m, ziel = bd._matter(ton,round(dunst*12)/12,.1,shade=.66,grain=3.), gruppen.setdefault(round(dunst*12),city_parts())
        ziel.add(b.vs,b.fs,m)
    for k,b in gruppen.items():
        b.draw(name,0,0,0)


look = Random(19)
orte = []
for i,(u,d) in enumerate([(-3.1,16.4),(-3.6,21.4),(-7.4,17.2),(-8.6,18.),(-10.9,19.2),(-12.2,21.),(-.9,24.6),(-.6,32.4),(-3.8,33.),(-6.6,35.),(-8.2,36.4),(-12.,27.),(-11.9,31.),(9.6,31.4),
                          (11.6,17.4),(13.2,32.),(-5.6,27.6),(.35,33.),(4.3,30.6),(16.4,20.),(21.,28.),(-3.2,29.),(-4.6,30.4),(-7.4,29.6)]):
    orte.append((u/lens.scale(d,float(fern(d))),d,1.2-.012*d,.42))
for u in np.arange(-26.,25.,.5):          # groups of trees on the bank of the Rhine, with the river open between them
    if not -1.9 < u < -.7 and sin(.93*u+.6)+.5*sin(2.3*u) > .62:
        d = look.uniform(38.7,39.8)
        orte.append(((u+look.uniform(-.2,.2))/lens.scale(d,float(fern(d))),d,look.uniform(.4,.62),look.uniform(.26,.36)))
for _ in range(74):                       # groves between the works and the garden suburb
    d = look.uniform(12.6,39.)
    u = -13.6-.045*d+look.uniform(-1.2,1.1)
    orte.append((u/lens.scale(d,float(fern(d))),d,look.uniform(.9,1.5)*(1.1-.012*d),look.uniform(.42,.62)))
baeume('Werksbäume',orte)


# --- The Rhine and the plain beyond it ------------------------------------------------------------------------

group('30  •  Rhein und Ebene')


def fernufer(x):
    """Depth of the far bank."""
    return 60.+1.6*np.sin(.075*np.asarray(x)+.7)


def streifen(name, vorn, hinten, m, hub=0., n=82, k=8):
    """A painted strip of the plain between two lines of depth."""
    us = np.linspace(-28.5,28.5,n+1)      # the tilted far tab looks past the edges of the standard frame
    vs, fs = [], []
    for u in us:
        x = u/lens.scale(48.,float(fern(48.)))
        for j in range(k+1):
            d = float(vorn(x)+(hinten(x)-vorn(x))*j/k)
            x_ = u/lens.scale(d,float(fern(d)))
            vs.append(xyz(x_,d,float(fern(d))+(hub(d) if callable(hub) else hub)))
    for i in range(n):
        for j in range(k):
            a = i*(k+1)+j
            fs.append((a,a+k+1,a+k+2,a+1))
    ob = mesh('Valley • '+name,vs,fs,m,True)
    ob.visible_shadow = False


def rheinwasser():
    """The river as a bright band: calm streaks of the evening sky on deep water, and the path of the low sun."""
    g = bd._Graph(surface('Rheinwasser','3f7386',.3))
    P = g.node('NewGeometry').outputs['Position']
    x = g.node('VectorMath',P,(C,-S,0.),operation='DOT_PRODUCT').outputs['Value']
    d = g.node('VectorMath',P,(S,C,0.),operation='DOT_PRODUCT').outputs['Value']
    def korn(a, c, tief, hoch, fein=3.):
        ort = g.node('CombineXYZ',g.math('MULTIPLY',x,a),g.math('MULTIPLY',d,c)).outputs[0]
        return g.node('MapRange',g.node('TexNoise',ort,None,1.,fein).outputs[0],tief,hoch,0.,1.).outputs[0]
    toene = []
    for k in (0,1):
        n = g.node('RGB')
        for frame,phase in moments:
            key(n.outputs[0],'default_value',color(dict(day=('4d86a6','a5cadb'),evening=('5b87a0','f4cda6'),dawn=('6b89a8','efc7b9'),dusk=('3b5680','9c8bb4'),night=('16294e','3a5290'))[phase][k]),frame)
        toene.append(n.outputs[0])
    farbe = g.blend(g.math('MULTIPLY',korn(.16,1.5,.38,.68),.62),*toene)
    strahl = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),focus/lens.c),g.math('SUBTRACT',d,lens.d))
    weit = g.math('DIVIDE',g.math('SUBTRACT',strahl,g.daily({m: sunrise if m == 'dawn' else sunset for m in ('dawn','day','evening','dusk','night')})),1.5)
    band_ = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',weit,weit),-1.))
    gold = g.node('Emission',color('ffdca8'))
    g.set(gold.inputs[1],g.math('MULTIPLY',g.math('MULTIPLY',band_,korn(1.3,5.,.44,.6,2.)),g.daily(dict(evening=1.5,dusk=.1,dawn=1.,day=.06,night=0.))))
    g.set(g.nt.nodes['Material Output'].inputs['Surface'],g.node('AddShader',g.node('Emission',farbe,1.).outputs[0],gold.outputs[0]).outputs[0])
    return bd._fade(material('Rheinwasser'),(39.,.02,62.,.16),.2)


fest = lambda d: (lambda x: d)
streifen('Rhein',fest(35.5),fernufer,rheinwasser(),lambda d: -.06-.12*max(0.,UFER-d),k=22)      # it dips under the near bank
streifen('Buhnenfelder',lambda x: fernufer(x)-.16-.2*np.abs(np.sin(.62*np.asarray(x))),lambda x: fernufer(x)+.45,bd._matter('ecdcae',(50.,.2,75.,.36),.2),-.02,n=182,k=1)
streifen('Rheinwiesen',lambda x: fernufer(x)+.3,fest(67.),bd._matter('9dba64',(50.,.24,75.,.36),.2,shade=.84,grain=.6),0.)

wechsel = Random(1935)
land = bd.City('Rheinebene',240,near=63.,far=126.,level=float(fern(63.)),top=.392,turn=.42,shrink=.42,cell=(5.2,5.),storey=.2,pitch=.17,street=.09,warp=.24,haze=(.3,.56),paint=60.)
land.base = lambda d: float(fern(d))-.02
land.fill(kinds=lambda x,d: wechsel.choices(('field','copse','village'),(.9,.03,.07))[0],where=lambda x,d: d > 64.,paving='90a45e',glow=0.,lamps=0,leafy=.13,
          crops=('9fb65a','b4c263','86a44d','d9cf6c','93ae55','c3c767','e3d75c'),walls=('b4694c','e8dfd0','c98362'),roofs=('a9563f','7a5248','565a70'),
          trees=('4a6a42','5f7d46','3b5a3b'))
land.stats()


def auf_land(name, u, top, teile, turn=0., haze=.34, z=-.02):
    """Stand something small on the plain where it appears in the frame. One metre is then one metre of the frame."""
    x, d = land.spot(u,top)
    return bd.put(teile,name,x,d,land.ground(x,d)+z,turn,haze=haze,paint=True,scale=1./lens.scale(d,land.ground(x,d)))


def dom():
    """Cologne's cathedral from the north-east: choir and transept in front of the twin spires of the west end."""
    b = city_parts()
    s = '7d766e'
    b.block(0.,0.,.2,.2,.9,.4,s)
    rings(b,[[(-.11,y,.4),(.11,y,.4),(0.,y,.6)] for y in (.42,-.42)],'7d8b80')
    b.block(0.,.02,.2,.5,.2,.4,s)
    rings(b,[[(x,-.08,.4),(x,.12,.4),(x,.02,.6)] for x in (-.25,.25)],'7d8b80')
    b.vertical(0.,.02,.56,.98,.045,s,.004,n=6)
    for u in (-.115,.115):
        b.block(u,.42,.4,.17,.17,.8,s)
        lathe(b,u,.42,[(.8,.105),(1.02,.092),(1.04,.102),(1.08,.082),(1.7,.004)],s,8,pi/8)
        for i in (-1,1):
            for j in (-1,1):
                b.vertical(u+i*.08,.42+j*.08,.7,1.02,.02,s,.003,n=4)
    for i in range(6):                    # buttresses along the flanks and round the choir
        for k in (-1,1):
            b.vertical(k*.15,-.4+.13*i,0.,.42,.018,s,.004,n=4)
    return b


def koeln():
    """The roofs and slabs of Cologne to both sides of the cathedral."""
    b, look = city_parts(), Random(1248)
    for i in range(150):
        u = look.gauss(-7.2,2.1)
        if not -12.6 < u < -3.2:
            continue
        top = look.uniform(.3925,.397)
        x, d = land.spot(u,top)
        k, z = 1/lens.scale(d,land.ground(x,d)), land.ground(x,d)
        w, h = look.uniform(.12,.3)*k, look.uniform(.07,.15)*k
        m = look.choice(('cdbfae','b99a86','d9d2c6','a8857a','c4b3a4'))
        b.block(x,d,z+h/2,w,.2*k,h,m)
        rings(b,[[(x+s*w/2,d-.11*k,z+h),(x+s*w/2,d+.11*k,z+h),(x+s*w/2,d,z+h+.055*k)] for s in (-1,1)],look.choice(('8d5a4c','6c5a5e','7e6a66')))
    for u,h,w in ((-9.9,.52,.16),(-9.55,.4,.2),(-6.9,.46,.17),(-6.35,.62,.13),(-4.7,.5,.2),(-4.35,.38,.24),(-10.7,.36,.22)):
        x, d = land.spot(u,.3935)
        k, z = 1/lens.scale(d,land.ground(x,d)), land.ground(x,d)
        b.block(x,d,z+h*k/2,w*k,.16*k,h*k,'c9ced0')
    bd.veil(b,.42).draw('Valley • Köln',0,0,0).visible_shadow = False


koeln()
auf_land('Kölner Dom',-8.3,.3945,dom(),.62,.24)
auf_land('Groß Sankt Martin',-7.4,.3946,bd.church(.72,1,wall='stone',roof='slate',cap='slate',head='needle'),.6,.32)
auf_land('Fernsehturm Köln',-5.6,.3935,bd.tv_tower(1.9,pod=.6,wide=1.25),0.,.24)
for u,t,h,wand,turn in ((-15.6,.4035,.95,'redbrick',.5),(-1.6,.4012,.85,'redbrick',-.3),(2.4,.4045,.98,'stone',.4),(11.6,.4028,.9,'redbrick',-.5),(-20.,.3985,.7,'redbrick',.2),
                        (19.6,.3975,.7,'stone',.3)):
    auf_land('Dorfkirche',u,t,bd.church(h,1,wall=wand,trim='stone',roof='slate',cap='slate',head='needle'),turn,.3+7.*(.406-t))
for i,(u,t,h) in enumerate(((-20.6,.3965,1.35),(-18.9,.3985,1.6),(-17.2,.396,1.3),(-13.6,.3975,1.5),(.9,.396,1.2),(2.1,.3948,1.05),(13.1,.3965,1.35),(20.9,.396,1.4),
                            (22.3,.398,1.6))):
    auf_land('Windrad',u,t,bd.turbine(h,angle=.3+.7*i),.15-.03*i,haze=.36)


def kraftwerk_fern(tuerme, bloecke, schlote):
    """A lignite power station: cooling towers, boiler houses and stacks."""
    b, dampf = city_parts(), []
    for x,y,h,hoch in tuerme:
        lathe(b,x,y,[(z*h,q*h) for z,q in ((0.,.42),(.2,.345),(.4,.285),(.6,.25),(.75,.243),(.9,.257),(1.,.275))],'d2ccc4',20,caps=False)
        lathe(b,x,y,[(h,.262*h),(.86*h,.24*h)],'8b8782',20,caps=False)
        if hoch:
            dampf.append((x,y,.95*h,.25*h,hoch))
    for x,w,h in bloecke:
        b.block(x,.1,h/2,w,.24,h,'b3aca4')
        b.block(x,-.03,h*.93,.96*w,.03,.05*h,'c9ced0')
        funke(b,x,-.05,1.02*h,.03,ROT)
    for x,h in schlote:
        b.vertical(x,.1,0.,h,.04,'c2bbb2',.026,n=8)
        funke(b,x,.05,h,.03,ROT)
    return b, dampf


for name,u,t,(teile,dampf) in (
        ('Braunkohlekraftwerk Süd',10.3,.3945,kraftwerk_fern(((-1.6,0.,.66,1.9),(-1.,.2,.62,0.),(.5,0.,.64,0.),(1.15,.1,.88,2.3)),((-.35,.62,.5),(.05,.3,.62)),((-.6,.95),(-.1,.9)))),
        ('Braunkohlekraftwerk Nord',17.2,.394,kraftwerk_fern(((-1.3,0.,.6,1.6),(-.75,.15,.56,0.),(1.35,0.,.8,2.1)),((0.,.55,.52),(.55,.34,.74)),((-.3,.86),(.28,1.))))):
    x, d = land.spot(u,t)
    z, k = land.ground(x,d), 1./lens.scale(d,land.ground(x,d))
    bd.put(teile,name,x,d,z-.02,0.,haze=.34,paint=True,scale=k)
    for i,(a,c,h,r,hoch) in enumerate(dampf):
        bd.plume(f'{name} {i}',x+a*k,d+c*k,z+h*k,hoch*k,mouth=r*k,lean=.62,wide=.2,haze=.26,seed=5+3*i+len(name),paint=True)


def baumreihe(name, linie, h, abstand_, toene, haze, *, breit=.13, streu=.3, seed=1):
    """A row of poplars or willows on the plain, each a spindle of a few faces."""
    look, je = Random(seed), {}
    for (x0,d0),(x1,d1) in zip(linie,linie[1:]):
        n = max(1,round(hypot(x1-x0,d1-d0)/abstand_))
        for i in range(n):
            t = (i+look.uniform(-streu,streu))/n
            x, d, g = x0+(x1-x0)*t, d0+(d1-d0)*t, h*look.uniform(.78,1.1)
            b = je.setdefault(look.choice(toene),city_parts())
            z = float(fern(d))
            lathe(b,x,d,[(z-.02,.02*g),(z+.12*g,.6*breit*g),(z+.4*g,breit*g),(z+.7*g,.8*breit*g),(z+g,.01)],'x',6,look.uniform(0,1),caps=False)
    for ton,b in je.items():
        b.slots = {bd._matter(ton,haze,.1): 0}
        b.draw('Valley • '+name,0,0,0).visible_shadow = False


def feldlinie(*punkte):
    """(u, depth) to places on the plain."""
    return [(u/lens.scale(d,float(fern(d))),d) for u,d in punkte]


gruen = ('5f8048','78964f','4f7042')
for i,(p,h) in enumerate((((( -24.,66.),(-15.8,64.2)),.92),(((-13.2,65.),(-9.6,63.6)),.9),(((-5.6,64.),(-3.2,65.)),.92),(((1.4,65.4),(4.2,64.6)),.9),(((9.2,65.),(14.4,64.)),.92),
                          (((-19.,78.),(-10.,82.)),.72),(((-2.,76.),(3.4,80.)),.72),(((12.,81.),(23.,77.)),.72))):
    baumreihe('Pappeln',feldlinie(*p),h,.5 if h > .8 else .42,gruen,.27 if h > .8 else .36,seed=20+i)
baumreihe('Weiden am Ufer',feldlinie((-25.,63.2),(-14.,62.8),(-2.,62.4),(9.,62.8),(25.,63.)),.38,1.7,('88a259','76934f'),.27,breit=.36,streu=.48,seed=3)

wasser = lambda d: float(fern(d))-.05
for name,u,d,l,turn,rumpf in (('Rheinkahn Anna',-10.8,47.,2.9,.03,'7a2f2a'),('Rheinkahn Lena',-6.3,53.6,2.7,pi+.03,'2f4f6f'),('Rheinkahn Mosel',3.1,50.4,2.9,.04,'2d5a48'),('Rheinkahn Sieg',14.6,48.,2.8,.04,'39424c')):
    x, z = u/lens.scale(d,wasser(d)), wasser(d)
    bd.put(bd.ship(l,'cargo',hull=rumpf),name,x,d,z+.02,turn,haze=.16,paint=True)
    s = city_parts()                      # foam at the bow and the wake
    r = 1 if abs(turn) < 1 else -1
    for w,a,c in ((.05,-.62,.46),(.03,-1.25,-.5)):
        s.block(x+r*l*(a+c)/2,d-.16*l*.5-.02,z+.012,l*(c-a),w,.012,'Weißlack')
    bd.veil(s,.2).draw('Valley • Kielwasser',0,0,0).visible_shadow = False
# The motorway bridge at the right edge
(x0,d0),(x1,d1) = feldlinie((15.6,41.),(23.6,61.))
l = hypot(x1-x0,d1-d0)
bd.put(bd.bridge(l,3.3,'stayed',spans=2,width=.44,tone='e9ecec',deck=.24),'Autobahnbrücke',(x0+x1)/2,(d0+d1)/2,wasser(50.),atan2(d1-d0,x1-x0),haze=.2,paint=True)

bd.hills('Ville',[(-31.,.3),(-20.,.42),(-12.,.36),(-4.,.44),(3.,.5),(8.,.4),(13.,.56),(18.,.62),(23.,.46),(31.,.4)],d=152.,foot=.3925,haze=.4,woods=('587a50','86a35e'),canopy=.05,seed=4)
bd.hills('Eifel',[(-31.,1.25),(-24.,1.4),(-18.,1.1),(-13.,1.24),(-8.,.98),(-3.,.94),(3.,.8),(9.,.62),(16.,.5),(31.,.3)],d=182.,foot=.392,haze=.74,woods=('5d7a6a','87a07c'),canopy=.04,seed=9)

# The garden suburb and its trees fill the left behind the park
siedlung = bd.City('Kolonie',1895,near=11.,far=41.6,level=0.,top=.4252,turn=.22,shrink=.56,start=9.,storey=.28,pitch=.23,street=.34,cell=(4.4,3.8),haze=(.02,.3))
siedlung.base = lambda d: float(fern(d))-.02
siedlung.fill(lambda x,d: wechsel.choice(('villas','villas','park','villas','park')),where=lambda x,d: 11. < d < 40.8 and x*lens.scale(d,float(fern(d))) < -15.2-.04*d,
              walls=('f2e6cc','e8d3ad','b4644b','efe9dc','c98468'),roofs=('b0553c','95503d','a8573f','6a5a5a'),trees=('4a6a39','6a8645','3b5a37','80964f'),
              floors=(2,2),rise=.5,lit=.45,lamps=2,glow=.7,paving='a9b07c',leafy=.9,apron=0.)
siedlung.stats()


# --- Planting -------------------------------------------------------------------------------------------------

group('40  •  Bäume')
TOENE = ('35552d','4a6f35','62893d','80a549','9cbb56','b8cf69',            # 0-5 oak, lime, chestnut
         '4f7c34','6fa03f','8fb94c','aecb5e',                               # 6-9 beech in fresh leaf
         '4a1d22','6d2329','94323a','b84a47',                               # 10-13 Japanese maple
         '2a4a33','3a6040','4f7a4b','6b9458','8aad63',                      # 14-18 pine
         '5b7f2f','7d9f3c','9fbb4c','c3d06b',                               # 19-22 bamboo
         'c26f90','dd94ae','f0b5c8','f9d3de','fdebf0',                      # 23-27 cherry
         '3f6b3a','5f8b47','85a854',                                        # 28-30 iris blades, reeds
         'fbf1e6','f2cdd0')                                                 # 31-32 chestnut candles
laub = [foliage('Laub '+h,h) for h in TOENE]
KERN = len(laub)
laub += [foliage('Laubkern '+h,h,(dark,(6.,6.,6.),.08)) for h,dark in (('3f6330','1f361b'),('4d7434','294420'),('4d2025','2a1014'),('2c4a34','162a1d'),
                                                            ('9f6078','6f3a50'),('4d6a28','2c4016'))]
krone = Batch(laub)
stamm = city_parts()
surface('Kiefernrinde','8a6a52',.85,texture=('5b4334',(5.,5.,2.4),.02))

FREI = []                                 # outlines in the frame that a crown standing nearer must not reach


def schuetzen(tiefe, *punkte):
    """Nothing nearer than this depth may cover the (u, top) points."""
    FREI.append((tiefe,punkte))


def kappe(x, d, r):
    """The level a crown of radius r may reach here before it hides something that matters."""
    k, hoch = lens.scale(d,boden(x,d)), 99.
    u0, u1 = (x-r)*k, (x+r)*k
    for tiefe,linie in FREI:
        if d > tiefe-.2 or u1 < linie[0][0] or u0 > linie[-1][0]:
            continue
        us, ts = zip(*linie)
        tief = max(float(np.interp(u,us,ts)) for u in (max(u0,us[0]),(max(u0,us[0])+min(u1,us[-1]))/2,min(u1,us[-1])))
        hoch = min(hoch,lens.at((u0+u1)/2,tief,d)[1])
    return hoch


def knolle(b, x, d, z, r, h, m, look, n=6):
    """A dark lobe inside a crown."""
    reihen = []
    for q,w in ((-.5,.8),(.42,.84)):
        turn = look.uniform(0,1.)
        reihen.append([xyz(x+r*w*u*cos(turn+tau*j/n),d+r*w*u*sin(turn+tau*j/n),z+h*q) for j in range(n) for u in (look.uniform(.84,1.16),)])
    fuss, spitze = xyz(x,d,z-h*.95), xyz(x+.1*r*look.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        b.face([fuss,reihen[0][k],reihen[0][j]],m)
        b.face([reihen[0][j],reihen[0][k],reihen[1][k],reihen[1][j]],m)
        b.face([reihen[1][j],reihen[1][k],spitze],m)


ARTEN = dict(eiche=((0,1,1,2,2,3,3,4),0,.52), linde=((1,1,2,2,3,3,4),0,.44), buche=((6,6,7,7,7,8,8,9),1,.47), kastanie=((1,1,2,2,3,3),0,.47),
             kirsche=((23,24,24,25,25,26,26,27),4,.56), eibe=((14,14,15,15,16),3,.42), blut=((10,11,11,12,12),2,.47))


def blatt(p, along, wide, l, i, schmal=.6):
    krone.face([xyz(*w) for w in (p-along*l,p+wide*l*schmal,p+along*l,p-wide*l*schmal)],i)


def baum(x, d, h, art='eiche', n=900, *, r=None, z=None, look=None, frei=True):
    """A broadleaf tree: dark lobes closed in by small leaves that grow paler towards the light."""
    look = look or Random(round(x*971)+round(d*389))
    toene, kern, breit = ARTEN[art]
    z = boden(x,d) if z is None else z
    r = r or breit*h*look.uniform(.94,1.06)
    if frei:
        ganz = h
        h = min(h,kappe(x,d,r)-z)
        if h < .45*ganz:
            return False
        r = min(r,.66*h)
    span = TreeSpan(x,d,z,krone)
    fuss, dick = z+.2*h, .032
    stamm.tube((x,d,z-.15),(x+.02*h,d,z+.42*h),dick*h,'Bark',.7*dick*h,6)
    for j in range(4 if n > 600 else 0):
        a = j*tau/4+look.uniform(0,1.2)
        stamm.tube((x+.01*h,d,z+.26*h),(x+.5*r*cos(a),d+.5*r*sin(a),z+look.uniform(.46,.6)*h),.5*dick*h,'Bark',.007*h,5)
    mitte, halb = (fuss+z+h)/2, (z+h-fuss)/2
    if n > 1600:                          # near trees: many lobes of uneven size
        form = [(.66,-.5,.36,7),(.64,-.05,.38,7),(.42,.32,.4,5),(.2,.62,.36,3),(0.,-.1,.62,1)]
    elif n > 600:
        form = [(.62,-.42,.42,6),(.52,.02,.46,5),(.3,.42,.48,3),(0.,.52,.44,1),(0.,-.2,.62,1)]
    elif n > 250:
        form = [(.55,-.32,.5,5),(.42,.22,.52,4),(0.,.46,.5,1)]
    else:
        form = [(.45,-.2,.6,4),(0.,.34,.6,1)]
    wild = .22 if n > 600 else .12
    lappen = []
    for weit,hoch,q,m in form:
        a0 = look.uniform(0,tau)
        for j in range(m):
            a = a0+tau*j/m+look.uniform(-.3,.3)
            lappen.append((weit*look.uniform(1-wild,1+.5*wild)*cos(a),weit*look.uniform(1-wild,1+.5*wild)*sin(a),hoch+look.uniform(-wild,wild)*.7,
                          q*look.uniform(1-wild,1+.7*wild)))
    summe = sum(q*q for *_,q in lappen)
    size = min(.2,2.05/sqrt(n))*r
    for a,c,e,q in lappen:
        cx, cd, cz = x+a*r, d+c*r, mitte+e*halb
        knolle(krone,cx,cd,cz,q*r*.88,q*halb*.9,KERN+kern,look)
        m, turn = max(5,round(n*q*q/summe)), look.uniform(0,tau)
        for j in range(m):
            s = 1-1.55*(j+.5)/m
            f, t = sqrt(1-s*s), turn+2.39996*j
            o = Vector((f*cos(t),f*sin(t),s))
            if o.x*a+o.y*c+o.z*e < -.3 and n > 250:
                o = -o                    # no leaves deep inside the crown
            if o.y > .4 and look.random() < .62:
                continue                  # few leaves on the side that nobody sees
            g = q*look.uniform(.84,1.1)
            p = Vector((cx+o.x*g*r,cd+o.y*g*r,cz+o.z*g*halb))
            along = Vector((-o.y,o.x,0.)) if abs(o.z) < .98 else Vector((1.,0.,0.))
            along = along.normalized().lerp(o.cross(along.normalized()),look.random())
            along = (along+o*look.uniform(-.45,.45)).normalized()
            wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
            hell = (p.z-fuss)/(z+h-fuss)*.62+.38*max(0.,o.z)+look.uniform(-.2,.2)
            blatt(p,along,wide,size*look.uniform(.7,1.15),toene[min(len(toene)-1,max(0,int(hell*len(toene))))])
    if art == 'kastanie':
        for j in range(n//22):
            a, s = 2.39996*j, look.uniform(.05,.9)
            f = sqrt(1-s*s)*look.uniform(.86,1.02)
            p = Vector((x+f*r*cos(a),d+f*r*sin(a),mitte+s*halb*1.02))
            g = .055*h
            for k in range(3):
                t = k*tau/3
                krone.face([xyz(p.x+.3*g*cos(t),p.y+.3*g*sin(t),p.z),xyz(p.x+.3*g*cos(t+2.1),p.y+.3*g*sin(t+2.1),p.z),xyz(p.x,p.y,p.z+1.5*g)],31 if j%4 else 32)
    span.finish()
    return True


def fichte(x, d, h, *, ton=14, lagen=11, breit=.23):
    """A conifer: drooping tiers round a dark cone."""
    look, z = Random(round(x*53)+round(d*17)), boden(x,d)
    h = min(h,kappe(x,d,breit*h)-z)
    if h < 1.3:
        return
    span = TreeSpan(x,d,z,krone)
    stamm.tube((x,d,z-.1),(x,d,z+.5*h),.024*h,'Bark',.012*h,5)
    n = 7
    for i in range(n):
        a, c = i*tau/n, (i+1)*tau/n
        krone.face([xyz(x+.8*breit*h*cos(a),d+.8*breit*h*sin(a),z+.12*h),xyz(x+.8*breit*h*cos(c),d+.8*breit*h*sin(c),z+.12*h),xyz(x,d,z+.95*h)],KERN+3)
    for i in range(lagen):
        t = i/lagen
        r, e = breit*h*(1-t)**.86, z+h*(.12+.84*t)
        m = max(6,round(20*(1-t)+5))
        for j in range(m):
            a = j*tau/m+i*.7+look.uniform(-.12,.12)
            aussen = Vector((cos(a),sin(a),look.uniform(-.62,-.34))).normalized()
            p = Vector((x+.62*r*cos(a),d+.62*r*sin(a),e+.02*h))
            blatt(p,aussen,Vector((-sin(a),cos(a),0.)),.52*r+.03*h,min(17,ton+(look.random() < .5)+(j%3 == 0)),.42)
    krone.face([xyz(x-.02*h,d,z+.9*h),xyz(x+.02*h,d,z+.9*h),xyz(x,d,z+1.03*h)],ton+1)
    span.finish()


def scheibe(cx, cd, cz, r, h, n, toene, kern, look, l, schmal, steil):
    """A flat cushion of leaves on a branch, as in a clipped pine or a maple."""
    knolle(krone,cx,cd,cz,r*.9,h*.8,KERN+kern,look,7)
    turn = look.uniform(0,tau)
    for j in range(n):
        s = 1-1.3*(j+.5)/n
        f, t = sqrt(1-s*s), turn+2.39996*j
        o = Vector((f*cos(t),f*sin(t),s))
        if o.y > .5 and look.random() < .6:
            continue
        g = look.uniform(.88,1.08)
        p = Vector((cx+o.x*r*g,cd+o.y*r*g,cz+o.z*h*g))
        along = Vector((o.x,o.y,steil)).normalized()
        along = (along+Vector((look.uniform(-.5,.5),look.uniform(-.5,.5),look.uniform(-.3,.3)))).normalized()
        wide = along.cross(Vector((0.,0.,1.)) if abs(along.z) < .95 else Vector((1.,0.,0.))).normalized()
        hell = .5+.42*s+look.uniform(-.22,.22)
        blatt(p,along,wide,l*look.uniform(.75,1.2),toene[min(len(toene)-1,max(0,int(hell*len(toene))))],schmal)


def kiefer(x, d, h, *, lehn=.3, wolken=8, seed=1, dicht=1.):
    """An old pine trained by hand: a winding trunk that carries flat clouds of needles."""
    look, z = Random(seed), boden(x,d)
    span = TreeSpan(x,d,z,krone)
    weg, phase = [], look.uniform(0,tau)
    for i in range(8):
        t = i/7
        weg.append((x+lehn*h*t**1.2+.075*h*sin(5.2*t+phase)*(1-.3*t),d+.05*h*cos(4.4*t+phase),z-.1+(.93*h+.1)*t))
    for i,(p,q) in enumerate(zip(weg,weg[1:])):
        stamm.tube(p,q,.052*h*(1-.75*i/7),'Kiefernrinde',.052*h*(1-.75*(i+1)/7),7)
    for j in range(wolken):
        t = .34+.66*j/(wolken-1)
        i = min(6,int(t*7))
        p = Vector(weg[i]).lerp(Vector(weg[i+1]),t*7-i)
        a = j*2.4+phase
        aus = h*(.34*(1.12-t)+.02) if j < wolken-1 else 0.
        q = p+Vector((aus*cos(a),.75*aus*sin(a),.03*h))
        if aus:
            stamm.tube(p-Vector((0.,0.,.05*h)),q-Vector((0.,0.,.02*h)),.018*h,'Kiefernrinde',.01*h,5)
        r = h*look.uniform(.16,.21)*(1.2-.42*t)
        scheibe(q.x,q.y,q.z+.03*h,r,.42*r,round(150*dicht),(14,15,15,16,16,17,18),3,look,.066*h**.5,.2,.9)
    span.finish()


def ahorn(x, d, h, n=900, *, seed=1, frei=True):
    """A Japanese maple: several stems and broad, flat tiers of dark red leaves."""
    look, z = Random(seed), boden(x,d)
    r = .62*h
    if frei:
        h = min(h,kappe(x,d,r)-z)
        r = min(r,.72*h)
    if h < .8:
        return
    span = TreeSpan(x,d,z,krone)
    lagen = [(a,c,e,q) for m,weit,e,q in ((5,.6,.42,.46),(5,.5,.63,.46),(3,.27,.82,.42),(1,0.,.93,.3)) for j in range(m) for w in (j*tau/m+look.uniform(0,.9)+m,)
             for a,c in ((weit*cos(w),weit*sin(w)),)]
    for i in range(3):
        a = i*tau/3+look.uniform(0,.8)
        k = Vector((x+.16*h*cos(a),d+.16*h*sin(a),z+.34*h))
        stamm.tube((x+.03*cos(a),d+.03*sin(a),z-.1),k,.03*h,'Bark',.02*h,6)
        for u,v,e,_ in lagen[i::3]:
            stamm.tube(k,(x+.8*u*r,d+.8*v*r,z+e*h),.014*h,'Bark',.005*h,4)
    summe = sum(q*q for *_,q in lagen)
    for u,v,e,q in lagen:
        scheibe(x+u*r,d+v*r,z+e*h+look.uniform(-.03,.03)*h,q*r,.12*h,round(n*q*q/summe),(10,11,11,12,12,13),2,look,2.2*r/sqrt(n),.62,-.25)
    span.finish()


# Tops of the belt of park trees, the bridge, the tea house and the shore of the pond
schuetzen(12.4,(-31.,.462),(-13.2,.462),(-11.8,.468),(-3.6,.468),(-3.,.478),(.6,.474),(8.6,.47),(9.6,.466),(31.,.462))
schuetzen(-6.,(-6.9,.6),(-3.2,.612),(-.1,.612))
schuetzen(-4.6,(1.6,.592),(7.9,.586))
schuetzen(-9.,(7.9,.6),(15.6,.63))
schuetzen(-30.5,(6.6,.875),(17.8,.875))

zahl = 0
look = Random(1861)
steht = []


def frei_hier(x, d, r):
    """Is there room for a trunk: off the paths, the water, the lawn beside the avenue, the tea house and the avenue?"""
    if ufer(x,d) > -.9 or am_weg(x,d) < .45 or hypot(x-RONDELL[0],d-RONDELL[1]) < 2.2:
        return False
    ax = float(np.interp(d,[p[1] for p in ALLEE],[p[0] for p in ALLEE]))
    if d > .5 and abs(x-ax) < 2.05:
        return False
    if -10.2 < x < -2.8 and -.6 < d < 6.4:
        return False
    if hypot((x-haus.x)/4.2,(d-haus.y)/3.) < 1.:
        return False
    return all(hypot(x-a,d-c) > .5*(r+q) for a,c,q in steht)


# The belt: tall park trees between the garden and the works
for _ in range(5200):
    d = look.uniform(.4,12.2)
    x = look.uniform(-1.,1.)*(lens.reach(d)+1.)
    h = look.uniform(2.5,3.5)*(1. if d < 5. else .84)
    r = .47*h
    if x < -14.8+.02*d and d > 9.6 or not frei_hier(x,d,1.5*r) or d < 2.4 and -3.4 < x < 9.4:
        continue
    art = look.choice(('eiche','eiche','linde','linde','buche','buche','kastanie','eibe'))
    if baum(x,d,h,art,430 if d < 6. else 320):
        steht.append((x,d,1.5*r))
        zahl += 1
for x,d,h in ((-12.6,1.2,4.),(-14.2,.2,4.4),(9.9,1.4,3.6),(12.4,.6,4.),(-17.4,-2.,4.8),(17.6,-1.4,4.4),(19.4,-3.2,4.8),(-11.4,2.8,3.4)):
    fichte(x,d,h)
for x,d,h,art in ((-9.6,4.6,3.2,'linde'),(-7.9,5.6,3.1,'eiche'),(-6.1,5.2,3.2,'buche'),(-4.4,5.3,2.9,'linde'),(-8.7,2.4,2.6,'eiche'),(-6.6,2.9,2.5,'blut'),(-4.7,3.1,2.3,'kastanie')):
    if baum(x,d,h,art,620):               # a loose group on the lawn
        steht.append((x,d,1.5*ARTEN[art][2]*h))
        zahl += 1
print('GÜRTEL',zahl,'Blätter',len(krone.fs),flush=True)
# Limes along the avenue and in the main street of the works
for d in np.arange(3.2,13.,1.55):
    ax = float(np.interp(d,[p[1] for p in ALLEE],[p[0] for p in ALLEE]))
    for s in (-1,1):
        baum(ax+s*1.42,d,1.62-.035*d,'linde',260,r=.52-.012*d,frei=False)


# --- Maples, pines, cherries, bamboo --------------------------------------------------------------------------

for i,(u,t,h,n) in enumerate(((8.75,.5905,1.5,900),(-8.35,.633,1.95,1150),(9.6,.676,2.2,1100),(-10.6,.765,2.6,1300),(9.35,.8,2.0,900),(-12.4,.606,2.6,900),(15.4,.655,2.8,900),
                              (-4.2,.956,1.7,1200),(17.6,.8,3.1,1000),(-18.6,.72,3.3,900),(.0,.5745,1.15,600))):
    x, d = bild(u,t)
    ahorn(x,d,h,n,seed=40+i)
    steht.append((x,d,1.3*h))
for i,(u,t,h,lehn,wolken) in enumerate(((.95,.6015,1.95,-.22,8),(-2.05,.6965,1.8,.2,8),(-8.9,.695,2.4,.26,9),(8.2,.648,2.1,-.3,9),(-9.8,.835,2.7,.24,9),(14.8,.79,2.8,-.25,9),
                                        (3.3,.944,1.9,-.28,8),(-2.45,.8375,.95,.3,6),(-13.4,.655,3.,.2,9),(11.6,.6035,2.2,-.2,8),(-9.55,.572,1.5,.2,7),(18.4,.69,3.2,-.2,8))):
    x, d = bild(u,t)
    kiefer(x,d,h,lehn=lehn,wolken=wolken,seed=60+i,dicht=1. if abs(u) < 10. else .8)
    steht.append((x,d,h))
for u,t,h,n in ((8.55,.5575,2.3,1000),(-10.9,.585,2.7,1000),(12.2,.75,2.9,1100),(-15.4,.8,3.2,1200)):
    x, d = bild(u,t)
    baum(x,d,h,'kirsche',n)
    steht.append((x,d,1.5*h))


def bambus(mitte, a, c, n, h0, h1, seed):
    """A grove: green canes that lean outwards under narrow, drooping leaves."""
    look, orte = Random(seed), []
    for _ in range(40*n):
        t, q = look.uniform(0,tau), sqrt(look.random())
        x, d = mitte[0]+a*q*cos(t), mitte[1]+c*q*sin(t)
        if am_weg(x,d) < .2 or ufer(x,d) > -.5 or any(hypot(x-e,d-f) < .17 for e,f,_ in orte):
            continue
        orte.append((x,d,q))
        if len(orte) == n:
            break
    for x,d,q in orte:
        z = boden(x,d)
        h = min(look.uniform(h0,h1)*(1.06-.24*q),kappe(x,d,.3)-z)
        if h < 1.:
            continue
        span = TreeSpan(x,d,z,krone)
        w, l = atan2(d-mitte[1],x-mitte[0])+look.uniform(-.6,.6), h*look.uniform(.02,.1)*(.4+q)
        knick, spitze = Vector((x+.3*l*cos(w),d+.3*l*sin(w),z+.58*h)), Vector((x+l*cos(w),d+l*sin(w),z+h))
        m = look.choice(('Bambushalm','Bambushalm','Bambushalm hell'))
        stamm.tube((x,d,z-.05),knick,.036,m,.029,5)
        stamm.tube(knick,spitze,.029,m,.008,4)
        for i in range(1,5):              # the rings of the cane
            p = Vector((x,d,z)).lerp(knick,i/5)
            stamm.tube(p-Vector((0.,0.,.012)),p+Vector((0.,0.,.012)),.041,'Bambusrohr',n=5)
        for i in range(17):
            t = look.uniform(.36,1.)
            p = knick.lerp(spitze,(t-.58)/.42) if t > .58 else Vector((x,d,z)).lerp(knick,t/.58)
            v = look.uniform(0,tau)
            aus = Vector((cos(v),sin(v),look.uniform(.1,.5)))
            zweig = p+aus*h*look.uniform(.05,.13)
            for k in range(4):
                e = v+look.uniform(-1.,1.)
                along = Vector((cos(e),sin(e),look.uniform(-.75,-.1))).normalized()
                quer = along.cross(Vector((0.,0.,1.))).normalized()
                hell = .28+.6*t+look.uniform(-.25,.25)
                blatt(zweig+along*.1,along,quer,look.uniform(.1,.16),(19,20,21,22)[min(3,max(0,int(4*hell)))],.17)
        span.finish()


surface('Bambushalm hell','b3c062',.5,texture=('93a249',(2.,2.,2.),.004))
bambus(bild(12.6,.5805),3.4,1.7,120,2.6,3.4,5)
bambus(bild(-16.6,.5905),2.4,1.6,46,2.8,3.6,6)
print('GARTENBÄUME, Blätter',len(krone.fs),flush=True)


# --- Trees of the park to both sides --------------------------------------------------------------------------

streu = Random(77)
for _ in range(7000):
    d = streu.uniform(-61.,-1.)
    x = streu.uniform(-1.,1.)*(lens.reach(d)+.5)
    k = lens.scale(d)
    u, t = lens.see(x,d,0.)[:2]
    if abs(u) < 12.6 or not frei_hier(x,d,1.7) or u > 0 and u < 18.6 and (.74 < t < .9 or t < .735 and u < 17.2):
        continue
    if sin(.31*x+.23*d+1.4)*sin(.19*x-.27*d+.4) < -.06:
        continue                          # open lawns
    h = streu.uniform(3.,4.2)
    art = streu.choice(('eiche','eiche','buche','linde','linde','kastanie','eibe','buche'))
    if hypot(x-bild(12.6,.5805)[0],d-bild(12.6,.5805)[1]) < 3.8:
        continue
    if baum(x,d,h,art,620 if d < -24 else 430):
        steht.append((x,d,2.6))
        zahl += 1
for u,t,h,art,n in ((-13.8,1.01,3.7,'eiche',1500),(-20.4,1.04,4.2,'buche',1200),(12.8,1.02,3.5,'buche',1500),(19.8,1.0,4.2,'eiche',1200),(-19.4,.9,4.,'linde',1200),(20.6,.86,4.,'linde',1100)):
    x, d = bild(u,t)
    zahl += baum(x,d,h,art,n,frei=False)
print('BÄUME',zahl,'Blätter',len(krone.fs),flush=True)


# --- Azaleas, irises, lilies and carp -------------------------------------------------------------------------

group('41  •  Azaleen und Schwertlilien')
BLUETEN = dict(rosa=('fbc9db','f294b8','e2659a','bd3f78'), magenta=('f08cc4','dc56a0','bd3585','8c2465'), weiss=('fffcf8','fbf2f0','efd9dd','cdb9bd'),
               rot=('f58a80','e5554f','c5343c','93202e'), lachs=('ffc7ad','fb9f84','ee7a63','c85747'))
GRUEN = ['2c5030','3c6a38','568545','78a452']
busch = [foliage('Azalee '+h,h) for h in GRUEN]
BASIS = {}
for art,toene in BLUETEN.items():
    BASIS[art] = len(busch)
    busch += [foliage('Blüte '+h,h) for h in toene]
KB_ = len(busch)
busch.append(foliage('Azaleenkern','2f4e2c',('182c18',(8.,8.,8.),.05)))
bluehend = Batch(busch)
kissen = []


def verdeckt(p, nachbarn):
    """Does a neighbouring cushion that stands nearer hide this point?"""
    v0 = Vector((0.,-cos(winkel),sin(winkel)))
    for x,d,z,a,b in nachbarn:
        q = Vector(((p.x-x)/a,(p.y-d)/a,(p.z-z)/b))
        v = Vector((0.,v0.y/a,v0.z/b))
        c = q.length_squared-1
        if c < 0:
            return True
        k = q.dot(v)
        if k < 0 and k*k > c*v.length_squared:
            return True
    return False


def azalee(x, d, r, h, art, voll, look):
    """A clipped cushion: a dome of small leaves, closed over with flowers where it is in bloom."""
    z = boden(x,d)-.04
    nachbarn = [(a,c,boden(a,c)-.04,.86*q,.86*g) for a,c,q,g,*_ in kissen if c < d+.2 and hypot(a-x,c-d) < r+q+2.4 and abs(a-x) < r+q and (a,c) != (x,d)]
    span = TreeSpan(x,d,z,bluehend)
    n = 9
    reihen = [[xyz(x+.93*r*w*cos(k*tau/n),d+.93*r*w*sin(k*tau/n),z+.93*h*t) for k in range(n)] for t,w in ((0.,.98),(.38,.93),(.72,.69),(.95,.3))]
    for p,q in zip(reihen,reihen[1:]):
        for k in range(n):
            bluehend.face([p[k],p[(k+1)%n],q[(k+1)%n],q[k]],KB_)
    bluehend.face(reihen[-1],KB_)
    truss = .052 if d < -20. else .046
    m = round(tau*r*(.5*r+.62*h)*1.05/(truss*truss*2.5))
    p0, p1, turn = look.uniform(0,tau), look.uniform(0,tau), look.uniform(0,tau)
    for j in range(m):
        s = (j+.5)/m
        f, t = sqrt(1-s*s), turn+2.39996*j
        o = Vector((f*cos(t),f*sin(t),s))
        if o.y > .3 and look.random() < .8:
            continue
        beule = 1+.035*sin(6.*o.x+p0)*sin(6.*o.y+p1)+look.uniform(-.02,.02)
        p = Vector((x+o.x*r*beule,d+o.y*r*beule,z+o.z*h*beule))
        if verdeckt(p,nachbarn):
            continue
        n_ = Vector((o.x/r,o.y/r,o.z/h)).normalized()
        seite = Vector((-n_.y,n_.x,0.)).normalized() if abs(n_.z) < .99 else Vector((1.,0.,0.))
        quer = n_.cross(seite)
        w0 = look.uniform(0,tau)
        flug = sin(3.4*p.x+p0)*sin(3.4*p.y+p1)
        if look.random() < voll+.3*flug:
            k = truss*look.uniform(.8,1.25)
            ton = min(3,max(0,int(2.5-2.3*n_.z+look.uniform(-.9,.9))))
            a, c = (seite*cos(w0)+quer*sin(w0))*k, (quer*cos(w0)-seite*sin(w0))*k
            kipp = n_*look.uniform(.1,.4)*k
            bluehend.face([xyz(*v) for v in (p-a-c+kipp,p+a-c,p+a+c+kipp*.3,p-a+c)],BASIS[art]+ton)
        else:
            l = truss*look.uniform(1.,1.5)
            along = (seite*cos(w0)+quer*sin(w0)+n_*look.uniform(.1,.7)).normalized()
            wide = n_.cross(along).normalized()
            i = min(3,max(0,int(.6+2.*n_.z+look.uniform(-.8,1.))))
            bluehend.face([xyz(*v) for v in (p-along*.4*l,p+along*.3*l+wide*.5*l,p+along*1.1*l,p+along*.3*l-wide*.5*l)],i)
    span.finish()


def setzen(x, d, r, h, art, voll=.8):
    """Give a cushion its place, if there is room for it."""
    if ufer(x,d) > -.15-.55*r or am_weg(x,d) < .5*r or any(hypot(x-a,d-c) < .74*(r+q) for a,c,q,*_ in kissen):
        return
    h = min(h,kappe(x,d,r)-boden(x,d)+.04)
    if h > .16:
        kissen.append((x,d,r,h,art,voll))


look = Random(1914)
GRUPPEN = ('rosa','magenta','weiss','gruen','rot','rosa','gruen','lachs','magenta','gruen','weiss')


def beet(punkte, r0, r1, arten, *, streu_=.25, schritt=.55, je=2):
    """A bed of cushions along a line in the frame, in groups of one colour."""
    linie = kurve([bild(*p) for p in punkte],schritt)
    for i,(x,d) in enumerate(linie):
        art = arten[(i//je)%len(arten)]
        r = look.uniform(r0,r1)
        setzen(x+look.uniform(-streu_,streu_),d+look.uniform(-streu_,streu_)*1.4,r,r*look.uniform(.6,.86),art if art != 'gruen' else 'weiss',0. if art == 'gruen' else .84)


beet([(-6.9,.5815),(-5.6,.5695),(-3.6,.5655),(-1.9,.5695),(-.9,.5785)],.3,.46,('weiss','gruen','weiss','rosa','gruen'),schritt=.42)     # behind the red bridge
beet([(-5.4,.5635),(-3.6,.5595),(-2.,.5625)],.28,.4,('gruen','weiss','gruen'),schritt=.5)
beet([(-7.35,.609),(-7.7,.629),(-7.5,.651),(-7.,.672),(-6.,.694)],.28,.44,('rosa','magenta','gruen','rosa','weiss'),schritt=.42)           # the left bank
beet([(-9.6,.612),(-9.9,.628),(-9.5,.646),(-9.4,.66)],.34,.56,('magenta','gruen','rosa'),schritt=.6)
beet([(8.6,.6035),(9.7,.6105),(11.2,.6175),(13.2,.6275),(14.8,.6345)],.3,.48,('rosa','gruen','magenta','weiss'),schritt=.5)                # the right bay
beet([(7.65,.5775),(8.1,.5815),(8.4,.587)],.24,.34,('weiss','rosa','gruen'),schritt=.4)
beet([(13.4,.664),(11.4,.664),(9.4,.673),(8.,.69),(7.35,.71),(6.55,.735),(5.75,.765)],.3,.5,('gruen','rosa','magenta','gruen','lachs','weiss'),schritt=.55)
beet([(4.9,.805),(4.3,.835),(3.7,.862),(3.2,.888)],.3,.48,('rosa','gruen','rot'),schritt=.6)
beet([(-5.2,.735),(-5.4,.755),(-6.2,.777),(-7.2,.8),(-7.6,.83),(-7.5,.862)],.26,.42,('weiss','gruen','magenta','rosa'),schritt=.5)
beet([(-9.2,.71),(-8.3,.728),(-7.4,.752),(-7.9,.774)],.4,.66,('rosa','gruen','magenta'),schritt=.8)
beet([(-9.6,.86),(-9.4,.885),(-9.3,.907)],.36,.6,('magenta','rosa','gruen'),schritt=.7)
beet([(-5.6,.934),(-4.6,.942),(-3.6,.946),(-2.,.947),(-.2,.945),(1.6,.943),(3.4,.935),(4.7,.925)],.32,.52,('rosa','magenta','gruen','weiss','rot','gruen'),schritt=.55)       # in front
beet([(-5.,.986),(-3.8,.991),(-2.4,.993),(0.,.99),(2.4,.983),(4.8,.972)],.45,.74,('magenta','rosa','gruen','lachs','weiss','gruen'),schritt=.85)
beet([(-4.6,1.03),(-2.6,1.04),(0.,1.036),(3.,1.03),(5.6,1.02)],.5,.8,('rosa','gruen','rot','magenta','gruen'),schritt=1.05)
beet([(6.9,.8),(6.7,.83),(6.75,.86),(7.1,.892),(8.6,.902),(10.6,.903),(13.,.902),(15.4,.9)],.34,.58,('gruen','rosa','gruen','weiss','magenta'),schritt=.75)             # round the gravel
beet([(17.4,.79),(17.8,.83),(17.8,.87)],.45,.7,('gruen','rosa'),schritt=.9)
beet([(8.4,.945),(9.6,.965),(9.8,.99)],.5,.8,('rosa','magenta','gruen'),schritt=.9)
beet([(-9.4,.95),(-9.9,.975),(-9.2,1.)],.5,.8,('rosa','gruen','magenta'),schritt=.9)
beet([(-11.6,.665),(-13.6,.66),(-15.6,.645)],.5,.8,('rosa','magenta','gruen','weiss'),schritt=.9)
beet([(-11.4,.9),(-14.4,.898),(-17.6,.885),(-21.,.876)],.5,.8,('rosa','gruen','magenta'),schritt=1.)
beet([(11.4,.7),(13.,.702),(14.6,.696)],.4,.64,('magenta','weiss','gruen'),schritt=.75)
beet([(18.8,.66),(20.,.655),(22.,.65)],.5,.8,('rosa','gruen'),schritt=.9)
for u,t,r,art in ((-.35,.6995,.28,'gruen'),(-2.35,.703,.24,'rosa'),(.75,.6975,.2,'weiss'),(-1.35,.8375,.2,'gruen'),(1.2,.5835,.27,'gruen'),(.35,.5865,.24,'weiss'),(7.4,.5665,.26,'rosa')):
    x, d = bild(u,t)
    kissen.append((x,d,r,.72*r,'weiss' if art == 'gruen' else art,0. if art == 'gruen' else .85))
for x,d,r,h,art,voll in kissen:
    azalee(x,d,r,h,art,voll,look)
print('AZALEEN',len(kissen),'Flächen',len(bluehend.fs),flush=True)


iris = Batch([foliage('Irisblatt '+h,h) for h in ('3f6b3a','5f8b47','85a854')]+[foliage('Iris '+h,h) for h in ('5a3fb0','7d5fd0','a58be6','efe9fb','f3d25a')])


def schwertlilien(x, d, z, look, n=11, h=.42, weiss=False):
    """A clump of irises at the edge of the water."""
    span = TreeSpan(x,d,z,iris)
    for j in range(n):
        a, q = look.uniform(0,tau), .17*sqrt(look.random())
        u, v, hh, w0 = x+q*cos(a), d+q*sin(a), h*look.uniform(.7,1.1), look.uniform(0,tau)
        w, l = Vector((cos(w0),sin(w0),0.))*.016, look.uniform(.02,.12)
        fuss, spitze = Vector((u,v,z-.04)), Vector((u+l*cos(a),v+l*sin(a),z+hh))
        iris.face([xyz(*(fuss-w)),xyz(*(fuss+w)),xyz(*spitze)],look.choice((0,1,1,2)))
        if j%3 == 0:                      # the flower: three falls and three standards
            e = Vector((u-.3*l*cos(a),v-.03,z+1.08*hh))
            ton = 6 if weiss else look.choice((3,4,4,5))
            for k in range(3):
                t = k*tau/3+w0
                s, c = Vector((cos(t),sin(t),0.)), Vector((-sin(t),cos(t),0.))
                iris.face([xyz(*e),xyz(*(e+s*.05+c*.034+Vector((0.,0.,.004)))),xyz(*(e+s*.088-Vector((0.,0.,.032)))),xyz(*(e+s*.05-c*.034+Vector((0.,0.,.004))))],ton)
                s = Vector((cos(t+1.05),sin(t+1.05),0.))
                iris.face([xyz(*e),xyz(*(e+s*.03+Vector((0.,0.,.03)))),xyz(*(e+s*.012+Vector((0.,0.,.068))))],min(6,ton+1))
            iris.face([xyz(e.x-.012,e.y-.03,e.z+.006),xyz(e.x+.012,e.y-.03,e.z+.006),xyz(e.x,e.y-.05,e.z-.004)],7)
    span.finish()


look = Random(5)
anz = 0
for (x0,d0),(x1,d1) in zip(ZACK,ZACK[1:]):   # to both sides of the zigzag bridge
    l = hypot(x1-x0,d1-d0)
    for i in range(9):
        t, s = look.random(), look.choice((-1,1))
        o = s*look.uniform(.42,.95)
        x, d = x0+(x1-x0)*t-(d1-d0)/l*o, d0+(d1-d0)*t+(x1-x0)/l*o
        if ufer(x,d) > .1 and min(abstand(ZACK,x,d),9.) > .38:
            schwertlilien(x,d,WASSER,look,11,.4,look.random() < .16)
            anz += 1
for i,(x,d) in enumerate(TEICH.linie):       # single clumps along the shore
    if sin(.37*i+2.2)+.7*sin(1.01*i) > .78 and min(hypot(x-a,d-c) for a,c in BRUECKE) > 1.2 and hypot((x-haus.x)/3.2,(d-haus.y+1.6)/1.7) > 1.:
        schwertlilien(x+look.uniform(-.1,.1),d+look.uniform(-.1,.1),WASSER,look,10,.38,look.random() < .3)
        anz += 1
print('SCHWERTLILIEN',anz,flush=True)

group('42  •  Leben im Teich')
surface('Seerosenblatt','6f9a4a',.42,texture=('4c7534',(3.,3.,3.),.004))
surface('Seerosenblatt hell','8fb35c',.45,texture=('6a9145',(3.,3.,3.),.004))
surface('Seerosenblüte','fdf6f2',.6)
surface('Seerosenblüte rosa','f3a7c0',.6)
for name,tone in (('Koi orange','ee6a24'),('Koi weiß','fbf4ea'),('Koi rot','d63420'),('Koi gold','f2b43a')):
    surface(name,tone,.3)


def seerosen(b, blumen, x, d, a, c, n, look):
    """A raft of lily pads in an oval, with flowers between them."""
    liegt = []
    for _ in range(40*n):
        t, q = look.uniform(0,tau), sqrt(look.random())
        u, v, r = x+a*q*cos(t), d+c*q*sin(t), look.uniform(.08,.16)
        if ufer(u,v) < .2 or any(hypot(u-e,v-f) < .94*(r+g) for e,f,g in liegt):
            continue
        liegt.append((u,v,r))
        z, a0 = WASSER+.012+.0012*(len(liegt)%5), look.uniform(0,tau)
        b.face([(u,v,z)]+[(u+r*cos(a0+.3+i*(tau-.6)/9),v+r*sin(a0+.3+i*(tau-.6)/9),z) for i in range(10)],look.choice(('Seerosenblatt','Seerosenblatt','Seerosenblatt hell')))
        if look.random() < .32:
            m = look.choice(('Seerosenblüte','Seerosenblüte','Seerosenblüte rosa'))
            e, f = u+.4*r, v-.3*r
            for i in range(7):
                t = i*tau/7
                blumen.face([(e+.024*cos(t-.6),f+.024*sin(t-.6),z+.004),(e+.09*cos(t),f+.09*sin(t),z+.06),(e+.024*cos(t+.6),f+.024*sin(t+.6),z+.004)],m)
            lathe(blumen,e,f,[(z+.002,.03),(z+.042,.014)],'ffd257',5)
        if len(liegt) == n:
            break


b, blumen, look = city_parts(), city_parts(), Random(12)
for u,t,a,c,n in ((10.6,.6275,2.1,.9,58),(-4.4,.643,1.1,1.3,34),(3.6,.651,1.2,1.,30),(-3.2,.748,1.2,1.6,40),(2.3,.795,1.3,1.6,42),(-4.9,.828,1.,1.1,30),(6.2,.6,1.2,.35,16),(-2.4,.5795,1.2,.5,18),
                  (1.2,.879,.9,.8,20)):
    seerosen(b,blumen,*bild(u,t,WASSER),a,c,n,look)
b.draw('Seerosenblätter',0,0,0)
blumen.draw('Seerosen',0,0,0)


def koi(b, x, d, turn, k, look, stufe):
    """A carp just below the surface, seen from above: a slender outline with patches."""
    q = Ort(b,x,d,WASSER+.0055+.0011*stufe,turn)
    grund, fleck = look.choice((('Koi weiß','Koi orange'),('Koi weiß','Koi rot'),('Koi orange','Koi weiß'),('Koi gold','Koi weiß'),('Koi orange','Koi orange')))
    w = look.choice((-1,1))*.05
    mitte = lambda t: w*sin(3.2*t)*k*2
    breite_ = ((-.5,.012),(-.32,.045),(-.1,.088),(.1,.1),(.28,.085),(.42,.05),(.5,.012))
    links_ = [(t*k,mitte(t)+v*k,0.) for t,v in breite_]
    rechts_ = [(t*k,mitte(t)-v*k,0.) for t,v in breite_]
    for i in range(6):
        q.face([rechts_[i],rechts_[i+1],links_[i+1],links_[i]],fleck if i in ((1,4) if stufe%2 else (2,5)) else grund)
    m = mitte(-.5)
    q.face([(-.49*k,m,0.),(-.72*k,m+.1*k,0.),(-.64*k,m,0.),(-.72*k,m-.1*k,0.)][::-1],grund)
    for s in (-1,1):
        q.face([(.2*k,mitte(.2)+s*.09*k,0.),(.02*k,mitte(0.)+s*.2*k,0.),(.06*k,mitte(0.)+s*.09*k,0.)][::s],grund)


b, look = city_parts(), Random(33)
stelle_ = 0
for u,t,n,r in ((2.4,.734,7,.85),(.2,.775,6,.9),(-2.9,.8,5,.8),(-3.4,.672,5,.8),(2.6,.679,6,.8),(3.4,.623,4,.7),(-.3,.876,6,.7),(7.6,.633,4,.7)):
    x0, d0 = bild(u,t,WASSER)
    w0, wo = look.uniform(0,tau), []
    for _ in range(40):                   # a loose shoal that turns together
        a, q = look.uniform(0,tau), r*sqrt(look.random())
        x, d = x0+1.5*q*cos(a), d0+q*sin(a)
        if len(wo) < n and ufer(x,d) > .4 and all(hypot(x-e,d-f) > .36 for e,f in wo):
            wo.append((x,d))
            koi(b,x,d,w0+.5*(x-x0)+look.uniform(-.45,.45)+(pi if look.random() < .12 else 0.),look.uniform(.4,.62),look,stelle_%5)
            stelle_ += 1
b.draw('Koi',0,0,0)
print('KOI',stelle_,flush=True)


def ente(b, x, d, turn, k=.3, koerper='b3aca2', brust='6d4a34', kopf='2f6d4c'):
    """A duck on the pond."""
    q = Ort(b,x,d,WASSER,turn)
    umriss = ((-.5,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    rings(q,[[(k*(s*u+v),k*s*w,k*z) for u,w in umriss] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.32,.3,-.1))],koerper)
    q.tube((.3*k,0.,.12*k),(.45*k,0.,.42*k),.13*k,brust,.08*k,6)
    lathe(q,.47*k,0.,[(.36*k,.05*k),(.44*k,.12*k),(.54*k,.105*k),(.6*k,.03*k)],kopf,6)
    q.block(.63*k,0.,.46*k,.15*k,.09*k,.045*k,'e2a63f')


b = city_parts()
for u,t,turn,k in ((-3.6,.704,.4,1),(-3.1,.7065,.6,0),(8.8,.641,2.8,1),(9.4,.6425,2.7,0),(1.6,.846,1.4,1),(-2.1,.893,.2,1),(-1.6,.8955,.1,0)):
    ente(b,*bild(u,t,WASSER),turn,*((.29,) if k else (.27,'9b7c5c','8a6a4a','7a5e42')))
b.draw('Enten',0,0,0)


# --- Visitors -------------------------------------------------------------------------------------------------

group('50  •  Besucher')
GARDEROBE = ['c8484a','3f6f9c','f2ead8','5c7f5a','e2a63f','8a5a7a','2f3f55','d98a6a','7fb0c4','f7f2ea']


def am_rand(i, t, seite, weg=.2):
    """A point beside path i, t from 0 to 1 along it, at its left (1) or right (-1), and the turn of a bench there."""
    linie, w = WEGE[i]
    k = min(len(linie)-2,max(1,round(t*(len(linie)-1))))
    (x,d),(u,v) = linie[k], richtung(linie,k)
    o = seite*(w/2+weg)
    return x-v*o, d+u*o, atan2(v,u)+(0. if seite > 0 else pi)


def bank(b, x, d, z, turn, k=1.):
    """A plain wooden bench. It looks along its front."""
    q = Ort(b,x,d,z,turn)
    for i in range(3):
        q.block(0.,(-.11+.11*i)*k,.21*k,.94*k,.09*k,.03*k,'Bohlen')
    for i in range(2):
        q.block(0.,(.2+.02*i)*k,(.31+.09*i)*k,.94*k,.03*k,.07*k,'Bohlen')
    for s in (-1,1):
        q.block(s*.38*k,.02*k,.095*k,.06*k,.34*k,.2*k,'Teeholz')
        q.block(s*.38*k,.215*k,.24*k,.05*k,.035*k,.36*k,'Teeholz')


for i,h,stellen in ((0,.74,(.09,.2,.33,.46,.58,.71,.83,.94)),(1,.5,(.4,.8)),(2,.72,(.45,)),(3,.46,(.35,.8)),(4,.74,(.035,.1,.19,.31,.4,.5,.57,.65,.74,.82,.9,.97)),(5,.76,(.22,.5,.8)),
                    (6,.74,(.4,)),(7,.72,(.25,.6)),(8,.76,(.3,.6)),(9,.76,(.35,.7))):
    linie, w = WEGE[i]
    wer = []
    for t in stellen:
        x, d = linie[min(len(linie)-1,round(t*(len(linie)-1)))]
        wer.append((x+hand.uniform(-.2,.2),d+hand.uniform(-.1,.1),0.,hand.choice((1,2,2,2,3))))
    strollers('Spaziergänger',40+i,wer,GARDEROBE,h,ground=lambda x,d,z,i=i: boden(x,d)+.028+.004*i)
strollers('Auf der Brücke',62,[(*steg.at((u,0.,0.))[:2],0.,n) for u,n in ((-1.75,2),(.2,1),(1.7,2))],GARDEROBE,.72,
          ground=lambda x,d,z: bogen((x-steg.x)*steg.c+(d-steg.y)*steg.s)+.01)
strollers('Auf dem Steg',66,[((ZACK[k][0]+ZACK[k+1][0])/2,(ZACK[k][1]+ZACK[k+1][1])/2,WASSER+.27,1) for k in (1,2,5)],GARDEROBE,.72)
strollers('Auf der Veranda',64,[(*haus.at(p)[:2],.37,n) for p,n in (((-2.1,-1.86,0.),1),((1.5,-1.84,0.),2),((-2.72,.4,0.),1))],GARDEROBE,.72)


def dame(b, x, d, z, h, stoff, guertel, schirm_, turn=0.):
    """A visitor in a kimono under a paper parasol."""
    q = Ort(b,x,d,z,turn)
    lathe(q,0.,0.,[(0.,.12*h),(.3*h,.105*h),(.5*h,.1*h)],stoff,8)
    lathe(q,0.,0.,[(.5*h,.108*h),(.63*h,.11*h)],guertel,8)
    q.block(0.,.1*h,.58*h,.13*h,.07*h,.1*h,guertel)
    lathe(q,0.,0.,[(.62*h,.105*h),(.8*h,.115*h),(.83*h,.05*h)],stoff,8)
    for s in (-1,1):
        q.tube((s*.12*h,0.,.78*h),(s*.1*h,-.12*h,.6*h),.045*h,stoff,.06*h,5)
    lathe(q,0.,0.,[(.82*h,.045*h),(.86*h,.065*h),(.95*h,.06*h),(.98*h,.02*h)],'ebc39b',7)
    lathe(q,0.,.02*h,[(.89*h,.075*h),(.98*h,.07*h),(1.05*h,.05*h),(1.08*h,.015*h)],'2a2422',7)
    q.tube((.1*h,-.12*h,.6*h),(.05*h,-.02*h,1.42*h),.012*h,'Bambusrohr',n=4)
    lathe(q,.05*h,-.02*h,[(1.17*h,.46*h),(1.19*h,.455*h),(1.34*h,.22*h),(1.41*h,.03*h)],schirm_,14)


b = city_parts()
x, d, _ = steg.at((-.55,-.12,0.))
dame(b,x,d,bogen(-.55),.7,'4f6fae','e2b440','fbeecf',.3)
x, d = bild(2.05,.5735)
dame(b,x,d,boden(x,d)+.02,.7,'d98a9c','5c7f5a','Schirmrot',.6)
x, d = bild(7.55,.7135)
dame(b,x,d,boden(x,d)+.045,.72,'6f5a9c','f2ead8','fbeecf',-.4)
x, d, _ = tor.at((.1,1.3,0.))
dame(b,x,d,boden(x,d)+.03,.74,'c8484a','f2ead8','9cc0c8',2.6)
b.draw('Damen im Kimono',0,0,0)

b = city_parts()
for i,t,s in ((0,.15,-1),(0,.4,-1),(0,.64,-1),(0,.78,1),(4,.24,1),(4,.44,1),(4,.6,1),(4,.71,1),(4,.86,1),(5,.62,-1),(7,.4,1),(9,.5,1)):
    x, d, turn = am_rand(i,t,s,.34)
    if ufer(x,d) < -.4:
        bank(b,x,d,boden(x,d)+.01,turn)
b.draw('Bänke',0,0,0)

# Tea in the open: a red parasol over a bench with a red cloth, and the water basin beside the house
b = city_parts()
x, d = bild(8.42,.5805)
q = Ort(b,x,d,boden(x,d),-.25)
q.vertical(.42,.18,0.,1.32,.024,'Schwarzlack',n=7)
lathe(q,.42,.18,[(1.0,.7),(1.03,.69),(1.2,.36),(1.3,.05),(1.34,.03)],'Schirmrot',18)
lathe(q,.42,.18,[(1.045,.625),(1.075,.62)],'Weißlack',18)
q.block(-.1,0.,.19,1.05,.44,.06,'Schirmrot')
q.block(-.1,-.225,.13,1.05,.012,.14,'Schirmrot')
for s in (-1,1):
    for t in (-1,1):
        q.block(-.1+s*.46,t*.17,.08,.05,.05,.18,'Teeholz')
q.block(.1,0.,.235,.3,.2,.02,'Schwarzlack')
lathe(q,.05,.0,[(.245,.03),(.29,.04)],'Weißlack',8)
lathe(q,.17,.03,[(.245,.03),(.29,.04)],'Weißlack',8)
x, d = bild(7.62,.5715)
q = Ort(b,x,d,boden(x,d),0.)
lathe(q,0.,0.,[(-.1,.2),(.2,.22),(.3,.17)],'Granit dunkel',9)
lathe(q,0.,0.,[(.302,.11),(.303,.02)],'cool',9)
q.vertical(.2,.16,-.1,.52,.03,'Bambushalm',n=7)
q.tube((.22,.18,.47),(-.02,.0,.4),.024,'Bambushalm hell',n=7)
b.draw('Tee im Freien',0,0,0)


def auto(b, x, d, z, turn, farbe, lang=.6):
    """A small car on the avenue."""
    q, k = Ort(b,x,d,z,turn), lang/4.5
    def form(reihen, m):
        rings(q,[[(k*(u+a*w),k*c*r,k*h) for a,c in ((-1,-.8),(-.9,-1),(.88,-1),(1,-.7),(1,.7),(.88,1),(-.9,1),(-1,.8))] for u,w,r,h in reihen],m)
    form(((0,2.2,.86,.25),(0,2.26,.92,.6),(-.05,2.12,.9,.88)),farbe)
    form(((-.3,1.6,.84,.87),(-.42,1.05,.7,1.4)),'cool')
    form(((-.42,1.08,.72,1.39),(-.42,1.,.68,1.48)),farbe)
    for u in (-1.35,1.35):
        for s in (-1,1):
            q.tube((k*u,k*s*.72,k*.34),(k*u,k*s*.96,k*.34),k*.34,'Schwarzlack',n=9)
    for s in (-1,1):
        q.block(k*2.2,k*s*.6,k*.66,k*.12,k*.3,k*.16,'Papierlampion')
        q.block(-k*2.24,k*s*.6,k*.7,k*.08,k*.3,k*.14,ROT)


b = city_parts()
for d,s,farbe,l in ((3.6,1,'c8484a',.5),(6.9,-1,'f2ede2',.48),(9.4,1,'3f6f9c',.46),(12.2,-1,'39424c',.44)):
    i = min(range(len(ALLEE)),key=lambda k: abs(ALLEE[k][1]-d))
    (x,y),(u,v) = ALLEE[i], richtung(ALLEE,i)
    auto(b,x+v*s*.27,y-u*s*.27,boden(x,y)+.033,atan2(v,u)+(0. if s > 0 else pi),farbe,l)
b.draw('Autos',0,0,0)
b = city_parts()
for d,s,farbe in ((17.5,1,'f2ede2'),(23.,-1,'3f6f9c'),(29.,1,'c98a3f')):       # lorries in the works
    i = min(range(len(ALLEE)),key=lambda k: abs(ALLEE[k][1]-d))
    (x,y),(u,v) = ALLEE[i], richtung(ALLEE,i)
    q = Ort(b,x+v*s*.24,y-u*s*.24,float(fern(y))+.034,atan2(v,u)+(0. if s > 0 else pi))
    q.block(-.08,0.,.19,.62,.2,.24,farbe)
    q.block(.32,0.,.14,.16,.19,.2,'Rotlack')
    q.block(.405,0.,.18,.012,.17,.08,'cool')
bd.veil(b,.14).draw('Lastwagen',0,0,0)


# --- Flowers in the lawns -------------------------------------------------------------------------------------

def bluete(b, x, d, z, r, m, hoch=1.):
    """A small round flower: a low pyramid that catches the light."""
    a = hand.uniform(0,tau)
    e = [(x+r*cos(a+i*tau/4),d+r*sin(a+i*tau/4),z) for i in range(4)]
    for i in range(4):
        b.face([e[i],e[(i+1)%4],(x,d,z+r*hoch)],m)


b, erde = city_parts(), city_parts()
for u,t,r0,toene in ((-8.05,.5475,.6,('d8404a','ffd35a','d8404a','fff3ee')),(-4.3,.5478,.56,('ffd35a','d8404a','ffd35a','fff3ee'))):
    x0, d0 = bild(u,t)                    # round beds of tulips on the lawn
    lathe(erde,x0,d0,[(-.02,r0+.05),(.05,r0+.04),(.06,r0-.02),(.1,.6*r0),(.13,.05)],'Buchsbaum',20)
    for i,ton in enumerate(toene):
        q = r0*(.92-.23*i)
        n = round(tau*q/.085)
        for k in range(n):
            a = k*tau/n
            bluete(b,x0+q*cos(a),d0+q*sin(a),.075+.05*(1-(q/r0)**2),.042,ton,1.8)
x0, d0, _ = RONDELL
for i,(q,ton) in enumerate(((.42,'6f7fd0'),(.32,'fff3ee'),(.2,'ffd35a'),(.08,'d8404a'))):
    n = max(3,round(tau*q/.08))
    for k in range(n):
        a = k*tau/n
        bluete(b,x0+q*cos(a),d0+q*sin(a),.125,.038,ton,1.4)
b.draw('Quayside planting • Tulpen',0,0,0)
erde.draw('Blumenbeete',0,0,0)

wiese_ = Batch([surface('Gänseblümchen','fbf7ea',.7),surface('Butterblume','f2cf4a',.7),surface('Kirschblütenblatt','f7d3de',.7)])
look = Random(3)


def auf_dem_rasen(x, d):
    """Is this open lawn, clear of paths, water, gravel, walls and paving?"""
    if ufer(x,d) > -.95 or am_weg(x,d) < .14 or d > .2 or abs(x-KIES[0]) < KIES[2]+1.3 and abs(d-KIES[1]) < KIES[3]+1.3:
        return False
    return hypot((x-haus.x)/4.,(d-haus.y)/3.2) > 1. and min(hypot(x-a,d-c) for a,c in BRUECKE) > 1.9 and hypot(x-RONDELL[0],d-RONDELL[1]) > 1.7


for _ in range(170):
    x0, d0 = look.uniform(-13.,13.), look.uniform(-55.,-1.)
    m = look.choice((0,0,0,1))
    for _ in range(look.randint(5,15)):
        x, d, r = x0+look.gauss(0,.6), d0+look.gauss(0,.6), look.uniform(.018,.032)
        if auf_dem_rasen(x,d) and hypot(x-tor.x,d-tor.y) > 1.6:
            a = look.uniform(0,tau)
            wiese_.face([xyz(x+r*cos(a+k*tau/5),d+r*sin(a+k*tau/5),boden(x+r*cos(a+k*tau/5),d+r*sin(a+k*tau/5))+.009) for k in range(5)],m)
for u,t,r0 in ((8.55,.5575,1.5),(-10.9,.585,1.6),(12.2,.75,1.8),(-15.4,.8,2.)):   # fallen petals under the cherries
    x0, d0 = bild(u,t)
    for _ in range(170):
        a, q, r = look.uniform(0,tau), r0*sqrt(look.random()), look.uniform(.016,.028)
        x, d = x0+q*cos(a), d0+q*sin(a)
        if auf_dem_rasen(x,d):
            wiese_.face([xyz(x+r*cos(k+a),d+.7*r*sin(k+a),boden(x,d)+.01) for k in (0.,2.1,4.2)],2)
wiese_.flush('Ground cover • Wiesenblumen')


# --- Lamps ----------------------------------------------------------------------------------------------------

group('60  •  Licht')
NACHTS = dict(night=1.12,dusk=1.,dawn=.5,evening=.12,day=0.)


def licht(name, x, d, z, watt, size=.07, tint='ffb866', ziel=None, gang=None):
    """A real light. The water mirrors the lamp heads, not the light source."""
    anzahl[0] += 1
    ob = lamp(name,xyz(x,d,z),watt,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False
    if gang:
        for frame,m in moments:
            key(ob.data,'energy',watt*gang[m],frame)
    return ob


def wegleuchte(b, x, d, turn=0., h=.66):
    """A lamp for the paths: a wooden post with a paper lantern under a small roof."""
    z = boden(x,d)
    q = Ort(b,x,d,z,turn)
    q.block(0.,0.,.3*h,.055,.055,.72*h,'Teeholz')
    q.block(0.,0.,.8*h,.125,.125,.27*h,'Laternenlicht')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*.062,t*.062,.8*h,.02,.02,.29*h,'Teeholz')
    q.block(0.,0.,.655*h,.155,.155,.025,'Teeholz')
    frieze(q,0.,0.,[(.935*h,.22,.22),(.955*h,.22,.22),(1.05*h,.05,.05)],'Schwarzlack')
    licht('Wegleuchte',x,d,z+.8*h,40.)


anzahl = [0]
b = city_parts()
for i,t,s in ((0,.1,1),(0,.24,-1),(0,.36,-1),(0,.5,1),(0,.6,-1),(0,.73,-1),(0,.88,1),(1,.5,1),(3,.55,-1),(4,.07,1),(4,.15,-1),(4,.25,1),(4,.35,1),(4,.48,-1),(4,.56,1),(4,.655,-1),(4,.75,-1),
              (4,.83,1),(4,.94,-1),(5,.36,1),(5,.7,1),(6,.5,1),(7,.3,1),(7,.62,1),(8,.35,1),(9,.45,1)):
    x, d, turn = am_rand(i,t,s,.17)
    if ufer(x,d) < -.2:
        wegleuchte(b,x,d,turn)
b.draw('Wegleuchten',0,0,0)
for name,x,d,z,watt,size in lichter:      # stone lanterns
    licht(name,x,d,z,1.4*watt,size)
b = city_parts()
for i,d in enumerate(np.arange(2.6,13.,1.35)):       # the avenue
    ax = float(np.interp(d,[p[1] for p in ALLEE],[p[0] for p in ALLEE]))
    s = (-1)**i
    x, z = ax+s*1.04, boden(ax,d)
    b.vertical(x,d,z,z+.78,.017,'Schwarzlack',.012,n=6)
    lathe(b,x,d,[(z+.77,.02),(z+.79,.045),(z+.87,.05),(z+.9,.02)],'Laternenlicht',8)
    lathe(b,x,d,[(z+.89,.055),(z+.93,.01)],'Schwarzlack',8)
    licht('Straßenlaterne',x-s*.05,d,z+.84,13.)
b.draw('Straßenlaternen',0,0,0)
for u in (-1.3,1.7):                      # the bridge, lit from the water on the viewer's side
    x, d, _ = steg.at((u,-1.75,0.))
    a, c, _ = steg.at((.6*u,0.,0.))
    licht('Brückenlicht',x,d,WASSER+.12,58.,.2,'ffc68a',(a,c,1.35),NACHTS).data.spread = radians(122)     # on the bridge, not on the lawn
x, d, _ = steg.at((0.,.9,0.))
licht('Unter der Brücke',x,d,.1,18.,.3,'ffb877',(*steg.at((0.,.0,0.))[:2],1.5),NACHTS)
for p,watt in (((-.35,-.6,1.55),30.),((-1.7,-1.98,1.12),9.),((1.4,-1.98,1.12),9.),((-2.72,.2,1.3),8.)):
    x, d, z = haus.at(p)
    licht('Teehaus',x,d,z,watt,.12,'ffbf78')
x, d, _ = haus.at((-1.2,-5.4,0.))
licht('Dach des Teehauses',x,d,WASSER+.15,60.,.3,'ffc58a',(*haus.at((0.,-1.2,0.))[:2],2.4),NACHTS)
x, d, _ = haus.at((-3.4,-6.2,0.))
licht('Mondlicht auf dem Dach',x,d,6.2,150.,1.2,'aebfff',(*haus.at((0.,-.6,0.))[:2],2.7),NACHTS)
for s in (-1,1):
    x, d, _ = tor.at((s*.98,-.3,0.))
    licht('Gartentor',x,d,boden(x,d)+1.05,14.)
x0, d0 = bild(-8.75,.6035)
licht('Pagode',x0+.5,d0-1.5,.12,20.,.15,'ffc68a',(x0,d0,1.2),NACHTS)
for u,t,h in ((8.75,.5905,1.),(-8.35,.633,1.3),(9.6,.676,1.4),(.0,.5745,.7),(8.55,.5575,1.5),(-4.2,.956,1.1)):     # maples and the cherry, lit from below
    x, d = bild(u,t)
    licht('Baumstrahler',x-.35,d-1.1,boden(x,d)+.12,20.,.12,'ffc68a',(x,d,h),NACHTS)
for u,v in ((-1.75,.75),(1.0,.4)):         # the rocks in the gravel
    x, d = KIES[0]+u, KIES[1]+v
    licht('Kiesgarten',x-.9,d-1.5,boden(x,d)+.14,22.,.12,'ffcf94',(x,d,.7),NACHTS)
x, d = float(np.interp(WERKSTOR,[p[1] for p in ALLEE],[p[0] for p in ALLEE])), WERKSTOR-1.4
licht('Werkstor',x,d,float(fern(d))+1.15,24.,.2,'ffc68a')
print('LICHTER',anzahl[0],flush=True)

krone.flush('Crown clusters • Park')['breeze'] = .36
bluehend.flush('Crown clusters • Azaleen')['breeze'] = .12
iris.flush('Quayside planting • Schwertlilien')
stamm.draw('Stämme',0,0,0)
