"""Oldenburg. The Schlossgarten in May: rhododendrons, the winding pond, the yellow palace and the spires of St Lamberti.

The camera looks north-north-west, bearing about 346 degrees, so the evening sun stands on the left. The landscape garden
of 1809 lies south of the palace. From here the three wings open their court to the viewer, and the tower of 1608 rises
beside the north-west corner, at the left end of the roofs. The church stands north-west of it, its tall tower in the west,
so left again. Behind them follow the triangular town hall, the Lappan, the old town and the flat Ammerland with its mills.
Pulled in to the picture: the theatre and Lake Zwischenahn on the left, the harbour with the railway's bascule bridge, the
station and the wind turbines of the moors on the right.

One metre is about 7.3 m at the palace, 12.5 m at the church and 6 m in the garden.
"""
from math import atan2, ceil, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

neigung, ziel = 14.2, 2.4
winkel = radians(neigung)
aim_camera(xyz(0.,-focus*cos(winkel),ziel+focus*sin(winkel)),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon, rings, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

lens = bd.Lens()
hand = Random(1809)
GRAD = -radians(14.)                      # palace and church stand square to the compass, the view does not

for name,tone,shade in (
        ('Rasen','7f9f47','587a39'), ('Kiesweg','dfcca6','c0a67d'), ('Hofkies','e3d4b5','c8b28b'), ('Asphalt','85827f','6b6866'),
        ('Gehweg','c2b6a7','9b8f81'), ('Pflaster','b5a596','8d7f73'), ('Sandstein','f3ead8','d9ccb3'), ('Kalkweiß','fbf6ea','e4dac9'),
        ('Putz gelb','f1b033','da9527'), ('Putz creme','f4e7ca','dfcba3'), ('Putz grau','d5cfc4','afa79b'), ('Putz rosé','e6bca2','cb9880'),
        ('Hecke','557a3a','36552a'), ('Reet','a48e68','786749'), ('Reetfirst','86724f','62533a'), ('Bankholz','a9764a','7d5434')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade,course in (('Klinker','b0563f','83382b',.055), ('Klinker dunkel','8d4a3a','63322a',.055), ('Klinker hell','c98262','a2614a',.055),
                               ('Lambertistein','e3cd9c','c4a873',.09)):
    city_bond(surface(name,tone,.77,texture=(shade,(2.2,2.4,3.),.012)),course=course)
for name,tone,shade in (('Pfannen','b85c40','8b4030'), ('Pfannen alt','96503d','6b372c'), ('Pfannen hell','c8714e','9c4e38')):
    city_pantiles(name,tone,shade,rib=.1,course=.055)
city_bond(surface('Schiefer','566070',.6,texture=('3a424f',(5.,6.,7.),.014)),course=.05)
for name,tone,shade in (('Kupfergrün','6fb39c','4c8a77'), ('Helmkupfer','86a294','647f74')):
    surface(name,tone,.5,.25,(shade,(2.6,2.6,1.2),.01))
surface('Blattgold','ffcf52',.25,.74,('eaa02f',(.5,.55,.7),.006))
surface('Weißlack','fdfaf1',.42)
surface('Stahlgrün','7c9a8c',.5,.3)
surface('Bahnrot','c8372e',.4)
surface('Silo','dedbd2',.7,texture=('bdb9ae',(1.4,1.4,3.),.008))
surface('Stoff rot','cf4a3f',.8)
surface('Stoff blau','3f6f9c',.8)
surface('Gusseisen','35363a',.5,.4)
surface('Lampenkopf','ffd79c',.4,glow=3.2)
surface('Gefieder','fdfaf2',.5)
surface('Reiher','9aa4ae',.6)
surface('Schnabel','eb9a35',.5)
surface('Seerosenblatt','6f9a4c',.45,texture=('4d7a3b',(3.,3.,3.),.004))
surface('Seerosenblüte','fff4f1',.5)
surface('Seerosenblüte rosa','f0a4c0',.5)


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

    def seiten(self, w, l):
        """The four walls of a block w by l round this place, each with its length: front, right, back, left."""
        return ((Ort(self,0.,-l/2),w),(Ort(self,w/2,0.,0.,pi/2),l),(Ort(self,0.,l/2,0.,pi),w),(Ort(self,-w/2,0.,0.,-pi/2),l))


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


# --- Garden and pond ------------------------------------------------------------------------------------------

group('09  •  Schlossgarten')
WASSER = -.3
TEICH = kurve([(-3.4,-11.2),(-.8,-8.5),(3.,-7.4),(6.6,-8.4),(8.4,-11.4),(7.3,-14.8),(4.3,-17.6),(2.2,-20.8),(1.7,-24.),(2.2,-27.2),(4.5,-30.2),
               (6.3,-33.8),(5.2,-37.7),(1.7,-40.2),(-2.8,-41.2),(-6.6,-42.8),(-9.,-41.6),(-7.8,-38.8),(-4.4,-36.2),(-2.6,-32.4),(-1.9,-28.6),
               (-2.1,-25.),(-3.3,-21.4),(-4.3,-17.8),(-4.6,-14.2)],.5,zu=True)
_A = np.array(TEICH)
_B = np.roll(_A,-1,0)


def ufer(x, d):
    """Distance to the shore in metres, positive on the water. Takes numbers or arrays."""
    p = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
    q = p.reshape(-1,1,2)
    ab, ap = _B-_A, q-_A
    t = np.clip((ap*ab).sum(-1)/(ab*ab).sum(-1),0,1)
    weit = np.sqrt(((ap-ab*t[...,None])**2).sum(-1).min(-1))
    y, y0, y1 = q[...,1], _A[:,1], _B[:,1]
    quer = _A[:,0]+(y-y0)*ab[:,0]/np.where(ab[:,1] == 0,1e-9,ab[:,1])
    innen = (((y0 > y) != (y1 > y)) & (q[...,0] < quer)).sum(-1)%2 == 1
    out = np.where(innen,weit,-weit).reshape(p.shape[:-1])
    return float(out) if out.ndim == 0 else out


def wall(x):
    """Depth of the Schlosswall, the street between the garden and the palace."""
    return -1.4-.2495*(x-2.2)


def boden(x, d):
    """Level of the ground. Takes numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = .16*np.sin(.23*x+.31*d+.6)*np.sin(.19*d-.27*x)*glatt((wall(x)-2.-d)/5.)
    z = z-.95*glatt((ufer(x,d)+.9)/2.2)
    return float(z) if z.ndim == 0 else z


RAND = 12.6                               # the scene's own ground ends here, the town goes on from there
nx, nd = 140, 178


def wiese():
    ds = np.array([-68.+(RAND+68.)*(j/nd)**.94 for j in range(nd+1)])
    half = np.array([lens.reach(d)+1.5+4.*float(glatt((-14.-d)/30.)) for d in ds])
    x = np.linspace(-1,1,nx+1)[:,None]*half[None,:]
    d = np.broadcast_to(ds,x.shape)
    z = boden(x,d)
    grid_mesh('Continuous park',nx,nd,lambda i,j: xyz(x[i,j],d[i,j],z[i,j]),'Rasen')


wiese()
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .0035
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .03
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24483f'), color('659488')


def welle(x, d):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,WASSER+.0022*cos(1.9*x-.7*d+t)+.0012*sin(4.1*x+1.3*d+.6*t)+.0008*sin(2.3*x-6.2*d))


grid_mesh('Schlossteich',62,118,lambda i,j: welle(-10.2+19.8*i/62,-44.2+38.*j/118),'Fjord')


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


def platte(b, punkte, z, m, tief=.06):
    """A flat piece of paving with closed edges."""
    if sum(a*e-c*f for (a,c),(f,e) in zip(punkte,punkte[1:]+punkte[:1])) < 0:
        punkte = punkte[::-1]
    b.face([(x,d,z) for x,d in punkte],m)
    for (a,c),(f,e) in zip(punkte,punkte[1:]+punkte[:1]):
        b.face([(a,c,z-tief),(f,e,z-tief),(f,e,z),(a,c,z)],m)


# Every path has a height of its own, so that no two of them share a plane where they cross.
BRUECKE = (-2.75,-26.3), (2.75,-25.4)
WEGE = [(kurve(p),w) for p,w in (
    ([(3.6,-67.),(4.4,-56.),(6.6,-48.4),(8.1,-42.),(8.6,-36.),(7.4,-30.6),(5.2,-26.8),(2.9,-25.3)],.95),
    ([(-2.9,-26.4),(-4.6,-25.2),(-6.2,-20.6),(-6.7,-15.6),(-5.6,-10.8),(-2.6,-6.6),(1.2,-4.9),(6.,-5.3),(9.6,-7.6),(10.6,-12.),(9.2,-17.),(7.6,-21.4),(7.,-25.4),
    (7.6,-30.)],.85),
    ([(-14.,-67.),(-10.4,-55.),(-10.9,-47.),(-10.8,-39.),(-8.2,-32.),(-5.4,-27.6),(-2.9,-26.2)],.95),
    ([(-11.,-48.4),(-6.6,-45.6),(-2.,-43.9),(2.6,-42.6),(6.2,-43.),(8.2,-41.)],.8),
    ([(1.6,-2.6),(1.3,-4.9)],1.),
    ([(10.7,-12.6),(14.2,-15.6),(17.,-21.),(17.4,-30.),(15.,-39.),(9.4,-42.4),(8.2,-41.8)],.75),
    ([(-6.7,-15.2),(-11.,-13.2),(-16.4,-14.6),(-20.4,-21.),(-19.4,-31.),(-14.6,-38.4),(-10.8,-40.)],.75),
    ([(-11.2,-13.4),(-14.2,-7.4),(-16.8,-1.),(-17.6,2.4)],.7),
    ([(16.6,-37.),(20.,-46.),(21.,-58.),(20.6,-67.)],.75),
    ([(-19.6,-30.4),(-25.,-35.),(-32.,-37.)],.7))]
p = city_parts()
for i,(linie,w) in enumerate(WEGE):
    band(p,linie,w,.028+.007*i,'Kiesweg')


def am_weg(x, d):
    """Metres from the edge of the nearest path."""
    return min(abstand(linie,x,d)-w/2 for linie,w in WEGE)


def scheibe(b, x, d, r, hoch, m, n=28, innen=0.):
    """A round of gravel or a bed on the lawn."""
    ring = [(x+r*cos(k*tau/n),d+r*sin(k*tau/n)) for k in range(n)]
    kern = [(x+innen*cos(k*tau/n),d+innen*sin(k*tau/n)) for k in range(n)]
    for k in range(n):
        q = (kern[k],ring[k],ring[(k+1)%n],kern[(k+1)%n]) if innen else ((x,d),ring[k],ring[(k+1)%n])
        b.face([(a,c,boden(a,c)+hoch) for a,c in q],m)
        (a,c), (e,f) = ring[k], ring[(k+1)%n]
        b.face([(a,c,boden(a,c)-.03),(e,f,boden(e,f)-.03),(e,f,boden(e,f)+hoch),(a,c,boden(a,c)+hoch)],m)


ROSEN = (-3.1,-4.7,.92)                   # the round rose bed
TEEHAUS = (5.3,-22.2)
scheibe(p,*TEEHAUS,1.25,.11,'Kiesweg')
scheibe(p,*ROSEN[:2],ROSEN[2]+.42,.115,'Kiesweg',innen=ROSEN[2])
p.draw('Kieswege',0,0,0)

# The street of the former rampart, and Elisabethstrasse along the east side of the garden.
SCHLOSSWALL = [(x,wall(x)) for x in np.arange(-34.,34.1,.8)]
ELISABETH = kurve([(11.9,-3.4),(13.6,-8.),(15.6,-14.6),(18.2,-23.),(21.4,-33.),(25.,-44.)],.7)
p = city_parts()
band(p,SCHLOSSWALL,1.05,.022,'Asphalt')
for s in (-1,1):
    band(p,SCHLOSSWALL,.36,.05,'Gehweg',quer=1,seite=s*.72)
band(p,ELISABETH,.95,.034,'Asphalt')
p.draw('Schlosswall',0,0,0)
plots = Plots()


# --- Palace ---------------------------------------------------------------------------------------------------

group('20  •  Schloss')
PX, PD = 3.8, 4.9
HELL = ('honey','amber','honey')


def scheiben(q, u, y, z, w, h, m, *, kreuz=.62):
    """Four single panes, so that no glazing bar stands in front of the glass."""
    a, t = w/2, .016
    for i in (-1,1):
        for z0,z1 in ((0.,kreuz*h-t/2),(kreuz*h+t/2,h)):
            x0, x1 = sorted((u+i*t/2,u+i*a))
            q.face([(x0,y,z+z0),(x1,y,z+z0),(x1,y,z+z1),(x0,y,z+z1)],m)


def fenster(q, u, z, w, h, *, licht=.24, krone='', rahmen='Sandstein'):
    """A window in a moulded frame. krone: '' plain, 'balken' a straight cornice, 'giebel' a small pediment."""
    q.block(u,-.006,z+h/2,w+.085,.036,h+.085,rahmen)
    scheiben(q,u,-.036,z,w,h,hand.choice(HELL) if hand.random() < licht else 'cool')
    q.block(u,-.03,z-.062,w+.13,.07,.03,rahmen)
    if krone == 'balken':
        q.block(u,-.03,z+h+.075,w+.14,.07,.035,rahmen)
    elif krone == 'giebel':
        polygon(q,[(u-w/2-.075,z+h+.055),(u+w/2+.075,z+h+.055),(u,z+h+.15)],-.06,.07,rahmen)


DREI = (.24,.34),(.83,.42),(1.5,.31)                             # foot and height of the windows in three storeys
ZWEI = (.3,.48),(1.16,.5),(0.,0.)                                # the library has only two


def fassade(q, w, achsen, *, z=0., eave=1.98, licht=.24, frei=(), ecken=True, stock=DREI):
    """The yellow palace on one wall, in three storeys or in two: plinth, string courses, white corners and windows."""
    q.block(0.,-.02,z+.07,w+.02,.05,.14,'Sandstein')
    for h in (.68,1.38) if stock is DREI else (.99,):
        q.block(0.,-.012,z+h*eave/1.98,w-.01,.045,.045,'Sandstein')
    if ecken:
        for s in (-1,1):
            q.block(s*(w/2-.055),-.01,z+eave/2+.05,.13,.034,eave-.12,'Sandstein')
    k = eave/1.98
    for i in range(achsen):
        u = (w-.26)*((i+.5)/achsen-.5)
        for j,(a,h) in enumerate(stock):
            if (i,j) in frei:
                continue
            if h:
                fenster(q,u,z+a*k,.19,h*k,licht=licht,krone=('giebel' if i%2 else 'balken') if j == 1 else '')
            elif hand.random() < licht:                          # no window, only its draws: the rest of the picture stays
                hand.choice(HELL)


def mansarde(q, w, l, z, m='Pfannen', *, knick=.56, first=1.05, rand=.1, ein=.3):
    """A hipped mansard roof with a pale line where the slope changes."""
    a, c, kurz = w-2*ein, l-2*ein, min(w,l)-2*ein
    frieze(q,0,0,[(z,w+2*rand,l+2*rand),(z+knick,a,c)],m)
    frieze(q,0,0,[(z+knick-.02,a+.07,c+.07),(z+knick+.02,a+.05,c+.05)],'Kalkweiß')
    frieze(q,0,0,[(z+knick+.018,a+.01,c+.01),(z+first,max(.03,a-.86*kurz),max(.03,c-.86*kurz))],m)


def gesims(q, w, l, z, m='Sandstein'):
    """The main cornice under the eaves of a block w by l."""
    frieze(q,0,0,[(z-.1,w+.03,l+.03),(z-.055,w+.1,l+.1),(z-.004,w+.17,l+.17)],m)


def gaube(q, u, z, w=.24, h=.27, *, licht=.25, dach='Pfannen'):
    """A dormer in the lower slope of a roof. y leads into the roof."""
    q.block(u,.21,z+h/2,w,.3,h,'Kalkweiß')
    scheiben(q,u,.05,z+.045,w-.09,h-.08,hand.choice(HELL) if hand.random() < licht else 'cool')
    a = w/2+.035
    rings(q,[[(u-a,y,z+h),(u+a,y,z+h),(u,y,z+h+.12)] for y in (.42,.02)],dach)


def volutengiebel(w, h):
    """Outline of a Renaissance gable, counterclockwise: three steps joined by hollow curves."""
    rechts = [(w/2,0.)]
    for a,z0,b,z1 in ((.5,.12,.37,.34),(.37,.4,.235,.62),(.235,.68,.1,.86)):
        rechts.append((a*w,z0*h))
        rechts += [((b+(a-b)*(1-sin(t)))*w,(z0+(z1-z0)*(1-cos(t)))*h) for t in (.4,.8,1.2,pi/2)]
        rechts.append((b*w,(z1+.03)*h))
    rechts.append((.045*w,h))
    return rechts+[(-x,z) for x,z in reversed(rechts)]


def zwerchhaus(q, w, z, h, tief, *, m='Putz gelb', achsen=3):
    """A gabled front that breaks through the eaves, with obelisks on its steps and a roof of its own."""
    umriss = volutengiebel(w,h)
    polygon(q,[(u,z+v) for u,v in umriss],-.05,.12,m)
    for (a,b),(c,e) in zip(umriss,umriss[1:]):
        if hypot(c-a,e-b) > .02:
            q.tube((a,.01,z+b),(c,.01,z+e),.026,'Sandstein',n=4)
    for s in (-1,1):
        for x,v in ((.44,.19),(.31,.45)):
            lathe(q,s*x*w,.01,[(z+v*h,.035),(z+v*h+.05,.035),(z+v*h+.055,.022),(z+v*h+.2,.004)],'Sandstein',4,pi/4)
    lathe(q,0,.01,[(z+h,.03),(z+h+.05,.045),(z+h+.09,.03),(z+h+.22,.004)],'Blattgold',6)
    for v in (.36,.64):
        q.block(0.,-.055,z+v*h,(.78 if v < .5 else .5)*w,.04,.035,'Sandstein')
    for i in range(achsen):
        fenster(Ort(q,0.,-.05),(i-(achsen-1)/2)*.21*w,z+.1*h,.16,.2*h)
    fenster(Ort(q,0.,-.05),0.,z+.43*h,.17,.17*h)
    r = .8*h
    q.face([(-.43*w,.05,z+.02),(0.,.05,z+r),(0.,tief,z+r),(-.43*w,tief,z+.02)][::-1],'Pfannen')
    q.face([(.43*w,.05,z+.02),(0.,.05,z+r),(0.,tief,z+r),(.43*w,tief,z+.02)],'Pfannen')


def eckig(r, schnitt):
    """A square of half width r whose corners are cut off. schnitt .293 makes it a regular octagon."""
    e = r*(1-2*schnitt)
    return [(r,-e),(r,e),(e,r),(-e,r),(-r,e),(-r,-e),(-e,-r),(e,-r)]


def schlossturm(q, w=1.42):
    """The tower of 1608: six storeys, a curved copper cap and the white lantern of 1743 with its crown."""
    stock, r = .655, w/2
    top = 6*stock
    q.block(0,0,top/2,w,w,top,'Putz gelb')
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*(r-.06),j*(r-.06),top/2,.17,.17,top-.02,'Sandstein')
    for s in range(1,7):
        q.block(0,0,s*stock-.03,w+.09,w+.09,.055,'Sandstein')
    for seite,_ in (q.seiten(w,w)[k] for k in (0,1,3)):
        for s in range(6):
            for u in (-.27,.27):
                if s < 5:
                    fenster(seite,u,s*stock+.17,.17,.33,licht=.4)
        polygon(seite,[(.27*cos(k*tau/16),5*stock+.3+.27*sin(k*tau/16)) for k in range(16)],-.03,.05,'Sandstein')
        seite.face([(.21*cos(k*tau/16),-.04,5*stock+.3+.21*sin(k*tau/16)) for k in range(16)],'Opalglas')
        for a,l in ((2.2,.13),(-.6,.17)):
            seite.tube((0.,-.052,5*stock+.3),(l*cos(a),-.052,5*stock+.3+l*sin(a)),.011,'Gusseisen',n=4)
    haube = [(0.,.8,.03),(.07,.83,.03),(.12,.8,.05),(.3,.78,.1),(.5,.69,.17),(.66,.52,.24),(.79,.39,.28),(.9,.335,.293)]
    rings(q,[[(x,y,top+z) for x,y in eckig(a,s)] for z,a,s in haube],'Kupfergrün')
    z = top+.9
    rings(q,[[(x,y,z+h) for x,y in eckig(a,.293)] for h,a in ((-.01,.39),(.035,.39))],'Weißlack')
    for x,y in eckig(.3,.293):
        q.vertical(x,y,z+.03,z+.47,.032,'Weißlack',n=5)
    lathe(q,0,0,[(z+.16,.13),(z+.2,.12),(z+.33,.07),(z+.37,.02)],'bronze',8)
    rings(q,[[(x,y,z+h) for x,y in eckig(a,.293)] for h,a in ((.46,.35),(.52,.39))],'Weißlack')
    rings(q,[[(x,y,z+h) for x,y in eckig(a,.293)] for h,a in ((.518,.41),(.6,.37),(.68,.25),(.74,.1),(.8,.045))],'Kupfergrün')
    k = z+.8
    lathe(q,0,0,[(k-.02,.05),(k+.02,.1),(k+.06,.1),(k+.075,.075)],'Blattgold',8)
    for i in range(4):
        a = i*pi/2+pi/4
        q.tube((.09*cos(a),.09*sin(a),k+.06),(.1*cos(a),.1*sin(a),k+.13),.013,'Blattgold',n=4)
        q.tube((.1*cos(a),.1*sin(a),k+.13),(0,0,k+.2),.013,'Blattgold',n=4)
    lathe(q,0,0,[(k+.19,.01),(k+.22,.035),(k+.25,.01)],'Blattgold',6)


surface('Opalglas','fff0cf',.4,glow=.9)
b = city_parts()
S = Ort(b)
B, T, E = 8.6, 2.25, 1.98
haupt = Ort(S,0.,T/2)
haupt.block(0.,0.,E/2,B,T,E,'Putz gelb')
gesims(haupt,B,T,E)
mansarde(haupt,B,T,E)
hof = Ort(S)                              # the wall towards the court
fassade(hof,5.02,11,frei={(5,0),(5,1),(4,0),(6,0)},ecken=False)
fassade(Ort(haupt.seiten(B,T)[1][0],.3),1.64,3)
zwerchhaus(hof,1.95,E-.02,1.42,1.3)
for u in (-2.05,-1.35,1.35,2.05):
    gaube(hof,u,E+.1)
# The portal in the middle, with a balcony over two pairs of columns.
hof.block(0.,-.2,.03,1.5,.5,.06,'Sandstein')
hof.block(0.,-.17,.08,1.3,.4,.05,'Sandstein')
hof.face([(.2*cos(t),-.03,.42+.2*sin(t)) for t in np.linspace(0,pi,9)]+[(-.2,-.03,.1),(.2,-.03,.1)],'timber')
for u in (-.5,-.3,.3,.5):
    hof.vertical(u,-.3,.1,.66,.034,'Kalkweiß',.03,n=8)
hof.block(0.,-.2,.7,1.2,.34,.07,'Sandstein')
for u in (-.56,.56):
    hof.block(u,-.34,.8,.07,.07,.16,'Sandstein')
hof.block(0.,-.35,.875,1.16,.03,.025,'Gusseisen')
for i in range(15):
    hof.block(-.49+.07*i,-.35,.8,.012,.012,.14,'Gusseisen')
fenster(hof,0.,.85,.26,.5,licht=1.,krone='giebel')

# West wing: the theatre wing of 1899. East wing: the Holmer wing of 1778 and in front of it the library of 1821 with two storeys.
w, l = 1.72, 4.8
west = Ort(S,-B/2+.05+w/2,.6-l/2)
west.block(0.,0.,(E-.07)/2,w,l,E-.07,'Putz gelb')
gesims(west,w,l,E-.07)
mansarde(west,w,l,E-.07,knick=.54,first=1.0)
(vorn,_),(rechts,_),_,(links,_) = west.seiten(w,l)
fassade(vorn,w,3,eave=E-.07)
fassade(Ort(rechts,-.3),l-.6,9,eave=E-.07,ecken=False)
zwerchhaus(vorn,1.3,E-.09,1.12,1.4,achsen=2)
for i in range(4):
    gaube(rechts,-1.7+.9*i,E+.03)
w, l = 1.72, 3.3
ost = Ort(S,B/2-.05-w/2,.6-l/2)
ost.block(0.,0.,(E-.05)/2,w,l,E-.05,'Putz gelb')
gesims(ost,w,l,E-.05)
mansarde(ost,w,l,E-.05,knick=.54,first=1.02)
(vorn,_),(rechts,_),_,(links,_) = ost.seiten(w,l)
fassade(vorn,w,3,eave=E-.05)
fassade(rechts,l,6,eave=E-.05)
gaube(vorn,0.,E+.05)
for i in range(3):
    gaube(rechts,-1.05+.9*i,E+.05)
w, l, e = 1.62, 2.75, 1.62
bib = Ort(ost,-.02,-3.3/2-l/2)
bib.block(0.,0.,e/2,w,l,e,'Putz gelb')
gesims(bib,w,l,e)
frieze(bib,0,0,[(e,w+.2,l+.2),(e+.62,.03,l-w)],'Pfannen')
(vorn,_),(rechts,_),_,(links,_) = bib.seiten(w,l)
fassade(vorn,w,3,eave=e,stock=ZWEI)
fassade(rechts,l,5,eave=e,stock=ZWEI)
polygon(vorn,[(-.72,e+.0),(.72,e+.0),(0.,e+.34)],-.09,.5,'Putz gelb')
for s in (-1,1):
    vorn.tube((s*.76,-.1,e+.005),(0.,-.1,e+.37),.03,'Sandstein',n=4)
schlossturm(Ort(S,-B/2-.71,T-.79))
for x,y in ((-3.1,.62),(-1.5,1.6),(1.5,1.6),(3.1,.62)):
    haupt.block(x,y-T/2+.2,E+1.02,.2,.16,.5,'Kalkweiß')
    haupt.block(x,y-T/2+.2,E+1.28,.26,.22,.05,'Pfannen alt')
for q,y in ((west,-.9),(west,.6),(ost,-.5)):
    q.block(0.,y,E+.98,.15,.19,.42,'Kalkweiß')
    q.block(0.,y,E+1.2,.2,.24,.05,'Pfannen alt')
# The court: gravel, a round lawn, and a low wall with an iron railing towards the street.
platte(b,[S.at(p)[:2] for p in ((-2.45,-5.6,0.),(2.4,-5.6,0.),(2.4,.0,0.),(-2.45,.0,0.))],.026,'Hofkies')
y = -4.42
for s in (-1,1):
    S.block(s*1.52,y,.09,1.62,.09,.18,'Sandstein')
    S.block(s*1.52,y,.42,1.6,.02,.02,'Gusseisen')
    for i in range(16):
        S.block(s*(.78+.098*i),y,.31,.013,.013,.26,'Gusseisen')
    for x in (.6,2.24):
        S.block(s*x,y,.27,.17,.17,.54,'Sandstein')
        S.block(s*x,y,.56,.23,.23,.05,'Sandstein')
        lathe(S,s*x,y,[(.58,.03),(.62,.05),(.7,.08),(.74,.085),(.76,.04)],'Sandstein',8)
b.draw('Schloss',PX,PD,0.,GRAD)
schloss = Ort(None,PX,PD,0.,GRAD)
plots.reserve(*schloss.at((-.3,-1.6,0.))[:2],10.6,8.4,GRAD,fixed=True)


# --- St Lamberti, the town hall and the Powder Tower ----------------------------------------------------------

group('21  •  St. Lamberti')
CX, CD = -5.45, 11.9


def spitz(q, u, z, w, h, *, m='smoke', y=0., rahmen='Lambertistein'):
    """A pointed window: a pale frame on the wall and the glass in front of it."""
    bd._pane(q,0,0,0.,.012-y,u,z-.03,w+.07,h+.07,rahmen,True)
    bd._pane(q,0,0,0.,.026-y,u,z,w,h,m,True)


def helm(q, x, y, z, r, h, m='Helmkupfer'):
    """An eight-sided spire with a flared foot, knob and cross."""
    lathe(q,x,y,[(z,1.12*r),(z+.05*h,.93*r),(z+.97*h,.03*r)],m,8,pi/8)
    lathe(q,x,y,[(z+.955*h,.02),(z+.975*h,.045),(z+.995*h,.02)],'Blattgold',6)
    q.tube((x,y,z+.98*h),(x,y,z+1.05*h),.012,'Blattgold',n=4)
    q.block(x,y,z+1.025*h,.075,.014,.014,'Blattgold')


def wimperg(q, w, z, h, m='Klinker'):
    """A small gable with a pale edge, on a wall."""
    polygon(q,[(-w/2,z),(w/2,z),(0.,z+h)],-.03,.08,m)
    for s in (-1,1):
        q.tube((s*w/2,-.02,z),(0.,-.02,z+h),.018,'Lambertistein',n=4)


def kirchturm(q, w, stufen, h_helm, *, fenster_=2):
    """A square brick tower. stufen are the levels of its storeys, the last one takes the bells."""
    r = w/2
    top = stufen[-1]
    q.block(0,0,top/2,w,w,top,'Klinker')
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*r,j*r,.47*top,.17*w,.17*w,.94*top,'Klinker dunkel')
            lathe(q,i*r,j*r,[(.94*top,.13*w),(top+.12*w,.1*w),(top+.12*w,.12*w),(top+.5*w,.01)],'Lambertistein',4,pi/4)
    unten = 0.
    for k,z in enumerate(stufen):
        q.block(0,0,z-.02*w,w*1.08,w*1.08,.05*w,'Lambertistein')
        for seite,_ in q.seiten(w,w)[:2]+q.seiten(w,w)[3:]:
            h = z-unten
            if k == len(stufen)-1:
                for u in (-.21,.21):
                    spitz(seite,u*w,unten+.16*h,.2*w,.62*h,m='reveal')
            elif k:
                spitz(seite,0.,unten+.18*h,.26*w,.6*h)
        unten = z
    for seite,_ in q.seiten(w,w):
        wimperg(seite,.72*w,top,.52*w)
    helm(q,0,0,top+.02,.5*w,h_helm)


b = city_parts()
K = Ort(b)
L, W, E = 3.6, 2.3, 1.42
K.block(0,0,E/2,L,W,E,'Klinker')
frieze(K,0,0,[(E,L+.1,W+.12),(E+.98,L-1.1,.04)],'Schiefer')
for z in (.16,.98,E-.05):
    K.block(0,0,z,L+.05,W+.05,.045,'Lambertistein')
sued = Ort(K,0.,-W/2)
sued.block(0.,.3,E/2+.1,1.36,.74,E+.2,'Klinker')         # the gabled front in the middle of the long side
q = Ort(sued,0.,-.07)
polygon(q,[(-.68,E+.2),(.68,E+.2),(0.,E+1.05)],0.,.12,'Klinker')
for s in (-1,1):
    q.tube((s*.7,.03,E+.18),(0.,.03,E+1.09),.032,'Lambertistein',n=4)
    q.block(s*.62,-.03,(E+.2)/2,.12,.1,E+.2,'Klinker dunkel')
    lathe(q,s*.62,-.03,[(E+.2,.085),(E+.28,.085),(E+.56,.008)],'Lambertistein',4,pi/4)
sued.face([(-.68,.05,E+.2),(0.,.05,E+1.03),(0.,1.1,E+1.03),(-.68,1.1,E+.2)][::-1],'Schiefer')
sued.face([(.68,.05,E+.2),(0.,.05,E+1.03),(0.,1.1,E+1.03),(.68,1.1,E+.2)],'Schiefer')
for u in (-.33,0.,.33):
    spitz(q,u,.42,.2,.92 if u else 1.12,m='honey' if not u else 'smoke')
polygon(q,[(.15*cos(k*tau/12),E+.5+.15*sin(k*tau/12)) for k in range(12)],-.02,.03,'Lambertistein')
q.face([(.11*cos(k*tau/12),-.032,E+.5+.11*sin(k*tau/12)) for k in range(12)],'smoke')
for u in (-1.18,1.18):
    spitz(sued,u,.36,.21,.78)
lathe(K,L/2+.1,0,[(0.,.72),(1.18,.72)],'Klinker',10)
lathe(K,L/2+.1,0,[(1.18,.78),(1.86,.03)],'Schiefer',10)
for a in (-.9,-.3,.3):
    bd._pane(K,L/2+.1,0,a+pi/2-.3,.715,0.,.36,.16,.62,'smoke',True)
for i in (-1,1):
    for j in (-1,1):
        kirchturm(Ort(K,i*(L/2-.1),j*(W/2-.08)),.54,(.98,1.6,2.3),1.55)
kirchturm(Ort(K,-L/2-.42,0.),1.06,(1.,1.9,2.7,3.62),3.2)
b.draw('St. Lamberti',CX,CD,0.,GRAD)
kirche = Ort(None,CX,CD,0.,GRAD)
plots.reserve(*kirche.at((-.3,0.,0.))[:2],6.,3.6,GRAD,fixed=True)


def rathaus():
    """The old town hall of 1888 on its triangular plot: brick and sandstone, stepped gables and turrets."""
    b = city_parts()
    q, e = Ort(b), 1.2
    A, B_, C_ = (-1.25,-.35), (1.3,-.5), (.15,1.75)
    rings(q,[[(x,y,z) for x,y in (A,B_,C_)] for z in (0.,e)],'Klinker hell')
    m = (.07,.3)
    rings(q,[[(m[0]+k*(x-m[0]),m[1]+k*(y-m[1]),z) for x,y in (A,B_,C_)] for z,k in ((e,1.06),(e+.85,.16))],'Pfannen')
    for (x0,y0),(x1,y1) in ((A,B_),(B_,C_)):
        l = hypot(x1-x0,y1-y0)
        f = Ort(q,(x0+x1)/2,(y0+y1)/2,0.,atan2(y1-y0,x1-x0))
        for z in (.4,.8,e-.03):
            f.block(0,0,z,l,.06,.04,'Lambertistein')
        for i in range(7):
            u = ((i+.5)/7-.5)*(l-.4)
            for z in (.12,.5,.88):
                f.block(u,-.01,z+.11,.17,.04,.26,'Lambertistein')
                f.face([(u+a,-.034,z+c) for a,c in ((-.055,0.),(.055,0.),(.055,.21),(-.055,.21))],'honey' if hand.random() < .4 else 'smoke')
        g = [(.62,0.),(.62,.2),(.46,.2),(.46,.42),(.31,.42),(.31,.64),(.15,.64),(.15,.86)]
        g += [(-a,c) for a,c in reversed(g)]
        polygon(f,[(a,e+c) for a,c in g],-.07,.14,'Klinker hell')
        for (a,c),(p,r) in zip(g,g[1:]):
            if abs(p-a) > .1:
                f.block((a+p)/2,0.,e+c+.02,abs(p-a)+.04,.18,.04,'Lambertistein')
        for u in (-.2,.2):
            spitz(f,u,e+.08,.14,.28,y=-.07)
    for x,y in (A,B_,C_):
        lathe(q,x,y,[(0.,.2),(1.55,.2),(1.55,.25),(1.63,.25)],'Klinker hell',8,pi/8)
        for z in (.4,.8,1.17):
            lathe(q,x,y,[(z-.02,.22),(z+.02,.22)],'Lambertistein',8,pi/8)
        lathe(q,x,y,[(1.63,.27),(1.75,.19),(2.45,.01)],'Kupfergrün',8,pi/8)
    lathe(q,*m,[(e+.8,.12),(e+1.05,.12),(e+1.05,.17),(e+1.55,.01)],'Kupfergrün',8,pi/8)
    return b


# The Powder Tower of 1529, squat and round, on its grassy rampart.
b = city_parts()
lathe(b,0,0,[(-.1,.76),(.12,.74),(.86,.7),(.86,.76),(.93,.76)],'Klinker dunkel',20)
lathe(b,0,0,[(.93,.82),(1.12,.68),(1.3,.42),(1.4,.14)],'Pfannen alt',20)
lathe(b,0,0,[(1.38,.13),(1.5,.13),(1.52,.18),(1.64,.02)],'Schiefer',8)
for a in (-.95,.05,1.):
    b.face([(*bd._turned(0,0,a,.1*cos(t),.745),.42+.1*sin(t)) for t in np.linspace(0,pi,6)]+[(*bd._turned(0,0,a,-.1,.75),.24),(*bd._turned(0,0,a,.1,.75),.24)],'reveal')
b.draw('Pulverturm',-6.7,4.,0.,GRAD)
plots.reserve(-6.7,4.,1.8,1.8,fixed=True)


# --- Houses round the garden ----------------------------------------------------------------------------------

group('22  •  Nachbarn')


def sichtbar(turn):
    """Does a wall with this turn face the viewer?"""
    return cos(turn) > .06


def tuer(q, u, z=0., w=.17, h=.38, m='timber'):
    """A panelled door in a white frame, with two steps."""
    q.block(u,-.008,z+h/2+.01,w+.08,.036,h+.06,'Kalkweiß')
    q.block(u,-.02,z+h/2-.02,w,.03,h-.06,m)
    q.block(u,-.02,z+h-.045,w-.03,.034,.05,'honey')
    q.block(u,-.06,z-.02,w+.12,.13,.06,'Sandstein')


def giebelhaus(b, x, d, turn, w, l, e, h, wand, dach, *, stock=1, achsen=3, seite=3, licht=.35, zier='Kalkweiß', eingang='giebel', gauben=0):
    """A house whose ridge runs along y. Its gable faces the front, or turn it by a right angle to show the eaves."""
    q = Ort(b,x,d,boden(x,d),turn)
    q.block(0.,0.,e/2-.1,w,l,e+.2,wand)
    q.block(0.,0.,.0,w+.03,l+.03,.18,'Klinker dunkel')
    rings(q,[[(-w/2-.08,y,e-.05),(w/2+.08,y,e-.05),(0.,y,e+h)] for y in (l/2+.05,-l/2-.05)],dach)
    k = e/stock
    for (s,lang),n,giebel in zip(q.seiten(w,l),(achsen,seite,0,seite),(True,False,True,False)):
        if not n or not sichtbar(s.turn):
            continue
        for i in (-1,1):
            s.block(i*(lang/2-.035),-.008,e/2,.08,.03,e,zier)
        s.block(0.,-.045 if giebel else -.03,e-.035,lang+.13 if giebel else lang+.02,.12 if giebel else .1,.06,zier)
        hier = (eingang == 'giebel') == giebel and eingang
        for j in range(stock):
            for i in range(n):
                u = (lang-.2)*((i+.5)/n-.5)
                if hier and not j and i == n//2:
                    tuer(s,u,.09,h=min(.38,.66*k))
                else:
                    fenster(s,u,j*k+.27*k+.04,min(.16,.5*lang/n),.46*k,licht=licht,rahmen=zier)
        if giebel:
            g = Ort(s,0.,-.056)
            polygon(g,[(-w/2+.01,e-.03),(w/2-.01,e-.03),(0.,e+h-.06)],0.,.04,wand)
            for i in (-1,1):
                g.tube((i*(w/2+.08),-.004,e-.05),(0.,-.004,e+h),.02,zier,n=4)
            for u in ((0.,) if w < 1.02 else (-.17,.17)):
                fenster(g,u,e+.09,.14,.23,licht=licht,rahmen=zier)
        else:
            for i in range(gauben):
                gaube(s,(lang-.3)*((i+.5)/gauben-.5),e+.03,.2,.22,dach=dach,licht=licht)
    q.block(.04,.16*l,e+h-.02,.13,.15,.32,'Klinker')
    q.block(.04,.16*l,e+h+.15,.17,.19,.04,'Klinker dunkel')
    plots.reserve(x,d,w+.2,l+.2,turn,fixed=True)


def palais(b, x, d, turn, w, l, e, *, wand='Putz creme', dach='Schiefer', stock=2, achsen=7, seite=4, mitte=2., steil=.55, haube=0., licht=.35):
    """A mansion or a museum: string courses, white frames, a gabled middle, a hipped or a mansard roof (haube)."""
    q = Ort(b,x,d,boden(x,d),turn)
    q.block(0.,0.,e/2-.1,w,l,e+.2,wand)
    gesims(q,w,l,e)
    if haube:
        mansarde(q,w,l,e,dach,knick=.56*haube,first=haube)
    else:
        frieze(q,0,0,[(e,w+.2,l+.2),(e+steil,max(.06,w-.92*min(w,l)),max(.06,l-.92*min(w,l)))],dach)
    k = e/stock
    for (s,lang),n,front in zip(q.seiten(w,l),(achsen,seite,0,seite),(True,False,False,False)):
        if not n or not sichtbar(s.turn):
            continue
        s.block(0.,-.018,.06,lang+.03,.05,.16,'Sandstein')
        for j in range(1,stock):
            s.block(0.,-.012,j*k,lang-.01,.045,.045,'Sandstein')
        for i in (-1,1):
            s.block(i*(lang/2-.045),-.01,e/2+.05,.1,.034,e-.12,'Sandstein')
        if front and mitte:
            r = Ort(s,0.,-.08)
            r.block(0.,.05,e/2,mitte,.1,e-.004,wand)
            r.block(0.,.02,e+.03,mitte+.1,.2,.06,'Sandstein')
            polygon(r,[(-mitte/2-.06,e+.06),(mitte/2+.06,e+.06),(0.,e+.06+.2*mitte)],-.05,.3,wand)
            for i in (-1,1):
                r.tube((i*(mitte/2+.08),-.06,e+.065),(0.,-.06,e+.09+.2*mitte),.025,'Sandstein',n=4)
        for i in range(n):
            u = (lang-.2)*((i+.5)/n-.5)
            wo = Ort(s,0.,-.08) if front and abs(u) < mitte/2 else s
            for j in range(stock):
                if front and not j and i == n//2:
                    tuer(wo,u,.12,.22,.5)
                else:
                    fenster(wo,u,j*k+.28*k,.17,.5*k,licht=licht,krone=('balken','giebel')[j%2] if j < 2 else '')
    for i in (-1,1):
        q.block(i*.27*w,.1*l,e+(haube or steil)-.02,.16,.2,.36,'Klinker')
    plots.reserve(x,d,w+.3,l+.3,turn,fixed=True)


def an_strasse(x, y):
    """A point y metres behind the middle of the Schlosswall."""
    return x, wall(x)+y


SCHRAEG = -atan2(.2495,1.)                # the street's own bearing
b = city_parts()
palais(b,*an_strasse(-13.2,2.75),SCHRAEG,3.5,2.3,1.5,wand='Putz creme',dach='Schiefer',achsen=7,seite=4,mitte=1.3,haube=.86)            # Elisabeth-Anna-Palais
palais(b,*an_strasse(14.4,2.6),SCHRAEG,3.4,1.9,1.34,wand='Kalkweiß',dach='Pfannen alt',achsen=7,seite=4,mitte=1.3,steil=.5)              # Prinzenpalais
palais(b,*an_strasse(16.9,4.3),SCHRAEG,1.7,3.,1.3,wand='Kalkweiß',dach='Pfannen alt',achsen=3,seite=6,mitte=0.,steil=.46)
palais(b,17.9,-8.4,-.86,3.,2.1,1.62,wand='Putz gelb',dach='Schiefer',achsen=5,seite=4,mitte=1.7,steil=.4)                                # Augusteum
b.draw('Palais am Schlosswall',0,0,0)
HUETTEN = (('Putz creme','Pfannen'),('Kalkweiß','Schiefer'),('Putz rosé','Pfannen alt'),('Klinker hell','Pfannen'),('Putz grau','Schiefer'),('Kalkweiß','Pfannen hell'),
           ('Klinker','Pfannen alt'),('Putz creme','Pfannen hell'))
bau = Random(1860)
b = city_parts()
for i in range(8):                        # the gabled cottages which the town calls dog kennels
    wand, dach = HUETTEN[i]
    w = bau.uniform(1.04,1.22)
    giebelhaus(b,*an_strasse(-16.6-1.62*i,2.05+bau.uniform(-.08,.08)),SCHRAEG,w,1.8,bau.uniform(.68,.8),bau.uniform(.5,.6),wand,dach,seite=3)
for i,(x,d,t,w,l,e,h,stock) in enumerate((
        (-18.6,9.9,.1,1.2,1.8,1.12,.66,2),(-20.6,9.6,pi/2+.1,1.3,2.,1.16,.62,2),(-23.2,10.2,.1,1.2,1.9,1.1,.7,2),(-10.2,11.9,pi/2-.2,1.2,1.9,1.1,.62,2),
        (-12.6,12.1,-.2,1.1,1.6,1.14,.66,2),
        (12.5,3.8,pi/2-.2,1.3,2.,1.2,.66,2),(12.3,6.6,pi/2-.14,1.2,2.1,.74,.6,1),(14.7,5.6,-.2,1.1,1.6,.76,.6,1),(8.5,9.2,-.24,1.2,1.7,1.2,.7,2),
        (19.6,-1.4,pi/2-.24,1.4,2.3,1.3,.7,2),(22.4,-2.4,-.24,1.3,1.9,1.3,.7,2),(19.8,2.2,-.24,1.3,1.8,1.25,.7,2),(22.,1.6,pi/2-.24,1.3,2.,1.2,.66,2),
        (17.4,6.6,pi/2-.2,1.3,2.1,1.16,.66,2),(19.4,9.2,-.2,1.2,1.8,1.2,.68,2),(21.8,7.4,pi/2-.2,1.3,2.1,1.2,.66,2))):
    wand, dach = HUETTEN[(i*3+1)%8]
    giebelhaus(b,x,d,t,w,l,e,h,wand,dach,stock=stock,seite=4,eingang='seite' if t > .8 else 'giebel',gauben=2 if t > .8 else 0)
b.draw('Häuser am Garten',0,0,0)


def schlosswache():
    """The guard house of 1839: a low white temple front by the market square."""
    b = city_parts()
    q = Ort(b)
    q.block(0.,.12,.3,1.9,.95,.6,'Kalkweiß')
    frieze(q,0,.12,[(.6,2.06,1.1),(.86,1.2,.1)],'Schiefer')
    q.block(0.,-.5,.03,1.3,.36,.06,'Sandstein')
    for i in range(4):
        q.vertical(-.51+.34*i,-.6,.06,.54,.042,'Kalkweiß',.036,n=8)
    q.block(0.,-.5,.58,1.24,.34,.08,'Kalkweiß')
    polygon(q,[(-.66,.62),(.66,.62),(0.,.88)],-.69,.34,'Kalkweiß')
    q.block(0.,-.37,.27,.18,.03,.4,'timber')
    for u in (-.36,.36,-.76,.76):
        fenster(Ort(q,0.,-.355),u,.18,.13,.26,licht=.6)
    return b


bd.put(schlosswache(),'Schlosswache',-2.75,7.7,.02,GRAD)
bd.put(bd.domed(2.7,w=1.75,wall='Putz creme',cap='Kupfergrün',portico=True,wings=1.9,drum=.1),'Staatstheater',-15.6,10.9,0.,GRAD+.1,haze=.02,flood=.5)
plots.reserve(-2.75,7.7,2.2,1.6,GRAD,fixed=True)
plots.reserve(-15.6,10.9,3.8,2.6,GRAD+.1,fixed=True)

# The streets on both sides of the old town and the paved square south of the church.
THEATERWALL = kurve([(-9.5,2.),(-9.9,5.4),(-10.9,8.8),(-11.4,13.4)],.6)
DAMM = kurve([(10.6,-3.2),(10.4,1.6),(10.2,7.2),(10.1,10.6)],.6)
STAU = kurve([(6.6,11.1),(12.,11.),(18.,11.5),(24.,12.1)],.8)
p = city_parts()
for i,linie in enumerate((THEATERWALL,DAMM)):
    band(p,linie,.86,.036+.004*i,'Asphalt')
    for s in (-1,1):
        band(p,linie,.3,.056+.004*i,'Gehweg',quer=1,seite=s*.6)
platte(p,[(7.,9.9),(23.4,10.7),(23.4,13.1),(15.4,13.24),(7.,13.24)],.034,'Pflaster')
band(p,STAU,.6,.05,'Asphalt')
platz = [(-9.1,8.1),(-1.4,6.1),(-1.1,13.2),(-9.6,13.2)]
platte(p,platz,.02,'Pflaster')
band(p,[(-3.9,wall(-3.9)+.9),(-3.7,4.6),(-3.6,6.9)],.8,.03,'Pflaster')
for i in range(7):                        # the crossing in front of the garden gate
    q = Ort(p,*an_strasse(1.6,-.42+.14*i),0.,SCHRAEG)
    q.face([(-.32,-.035,.029),(.32,-.035,.029),(.32,.035,.029),(-.32,.035,.029)],'Kalkweiß')
for i in range(-20,21):
    if abs(i*1.5+.2) > 1.2:
        q = Ort(p,*an_strasse(1.6+1.5*i,0.),0.,SCHRAEG)
        q.face([(-.3,-.016,.0285),(.3,-.016,.0285),(.3,.016,.0285),(-.3,.016,.0285)],'Kalkweiß')
p.draw('Straßen und Plätze',0,0,0)


# --- Town and country beyond ----------------------------------------------------------------------------------

group('30  •  Stadt')
grund = lens.recede(15.,0.,170.,.4165)
stadt = bd.City('Altstadt',1108,near=15.,far=70.,top=.43,level=0.,turn=GRAD+.12,shrink=.42,start=8.,storey=.31,pitch=.25,street=.42,
                cell=(5.6,4.6),haze=(.03,.24))
land = bd.plain('Ammerland',26,near=34.,far=170.,top=.4165,turn=.5,shrink=.3,cell=(6.4,8.6),haze=(.08,.34),fill=False)
stadt.base, land.base = lambda d: grund(d)-.03, lambda d: grund(d)-.06


def stelle(name, u, d, teile, turn=GRAD, **look):
    """Stand a building at depth d where it appears u metres from the middle of the frame."""
    return stadt.put(teile,u/lens.scale(d,stadt.base(d)),d,turn,name=name,**look)


def lappan():
    """The bell tower of 1468, slim and white-panelled, with its curved cap and open lantern."""
    b = city_parts()
    q, w = Ort(b), .62
    q.block(0,0,1.02,w,w,2.04,'Klinker')
    for z in (.62,1.28,2.):
        q.block(0,0,z,w+.05,w+.05,.05,'Klinker dunkel')
    for seite,_ in q.seiten(w,w):
        for z,h in ((.74,.44),(1.4,.5)):
            for u in (-.15,.15):
                bd._pane(seite,0,0,0.,.012,u,z,.17,h,'Kalkweiß',True)
    haube = [(2.04,.36,.03),(2.1,.38,.05),(2.24,.36,.12),(2.4,.26,.2),(2.52,.17,.27),(2.6,.145,.293)]
    rings(q,[[(x,y,z) for x,y in eckig(a,s)] for z,a,s in haube],'Kupfergrün')
    for x,y in eckig(.12,.293):
        q.vertical(x,y,2.58,2.84,.018,'Kalkweiß',n=4)
    rings(q,[[(x,y,z) for x,y in eckig(a,.293)] for z,a in ((2.83,.17),(2.88,.18),(2.98,.11),(3.06,.03),(3.3,.008))],'Kupfergrün')
    return b


def bahnhof():
    """The main station of 1915: a long brick front, a tall hall with an arched window, a clock tower."""
    b = city_parts()
    q = Ort(b)
    q.block(0,0,.42,5.2,1.1,.84,'Klinker')
    frieze(q,0,0,[(.84,5.36,1.24),(1.32,4.4,.04)],'Pfannen alt')
    q.block(.2,-.12,.62,1.7,1.2,1.24,'Klinker')
    frieze(q,.2,-.12,[(1.24,1.84,1.34),(1.66,1.5,.7),(1.92,.9,.04)],'Pfannen alt')
    bd._pane(q,.2,0,0.,.735,0.,.12,1.1,.94,'Lambertistein')
    bd._pane(q,.2,0,0.,.75,0.,.16,.98,.84,'honey')
    for u in (-.25,.25):
        q.block(.2+u,-.765,.52,.03,.03,.72,'Lambertistein')
    for i in range(6):
        for s in (-1,1):
            u = s*(1.15+.27*i)+.1
            q.face([(u+a,-.565,c) for a,c in ((-.07,.2),(.07,.2),(.07,.62),(-.07,.62))],'honey' if i%3 else 'smoke')
    t = Ort(q,-1.45,-.35)
    t.block(0,0,1.05,.56,.56,2.1,'Klinker')
    for z in (.9,1.55,2.08):
        t.block(0,0,z,.62,.62,.05,'Lambertistein')
    for seite,_ in t.seiten(.56,.56):
        seite.face([(.17*cos(k*tau/12),-.02,1.82+.17*sin(k*tau/12)) for k in range(12)],'Opalglas')
    rings(t,[[(x,y,z) for x,y in eckig(a,.05)] for z,a in ((2.1,.34),(2.2,.32),(2.42,.2),(2.5,.17),(2.66,.17),(2.68,.2),(2.86,.01))],'Kupfergrün')
    return b


stelle('Rathaus',-2.35,18.4,rathaus(),GRAD-.1,flood=.35,haze=.03)
stelle('Lappan',.75,34.,lappan(),GRAD,flood=.45,haze=.06,scale=.86)
stelle('St. Peter',-9.6,33.,bd.church(3.3,1,wall='redbrick',trim='stone',roof='slate',cap='slate',head='needle'),-.5,flood=.25,haze=.1)
stelle('Hauptbahnhof',13.4,42.,bahnhof(),GRAD+.2,flood=.3,haze=.12,scale=.84)
stelle('Arena',7.4,50.,bd.stadium(3.4,3.,1.,masts=0,tone='cfd6da',roof='b9c3ca'),.2,haze=.15)
wechsel = Random(1345)


# --- Harbour --------------------------------------------------------------------------------------------------

# The old harbour basin reaches up to the town, then the Hunte bends away towards the marshes.
HUNTE = [(6.,15.3),(10.,15.3),(13.2,15.7),(15.4,17.6),(16.4,21.),(17.2,26.),(19.5,34.),(26.,45.),(36.,56.)]
stadt.river(HUNTE,4.,drop=.28,trees=False)
BAHN = 22.8                               # depth of the railway line


def hafenwasser():
    """Live water over the kit's river, as far as the railway bridge."""
    weg = [w for w in bd._walk(HUNTE,.5) if 15. <= w[1] <= BAHN+.3]
    quer = 8
    def an(i, j):
        x, d, u, v = weg[j]
        o = 2.06*(2*i/quer-1)
        a, c = x-v*o, d+u*o
        return xyz(a,c,stadt.base(max(15.,d))-.28*stadt.size(d)+.035+.0016*cos(2.1*a+.9*c)+.001*sin(3.7*a-1.6*c))
    grid_mesh('Stau und Hunte',quer,len(weg)-1,an,'Fjord')


hafenwasser()
stadt.reserve(9.4,BAHN+.1,9.,1.1)
stadt.reserve(27.,BAHN+.1,16.,1.1)


def am_wasser(name, x, d, teile, turn=0., tief=.28, **look):
    """Something afloat in the harbour."""
    look = dict(dict(haze=stadt.air(d)),**look)
    return bd.put(teile,name,x,d,stadt.base(d)-tief*stadt.size(d)+.01,turn,**look)


def klappbruecke():
    """The railway's rolling bascule bridge over the Hunte, with its leaf raised for a ship."""
    b = city_parts()
    q, m, s, a, lang = Ort(b), 'Stahlgrün', 2.3, radians(58.), 4.3
    for x in (-s-.5,s+.42):
        q.block(x,0.,-.05,.9,1.1,1.,'stone')
    for x0,x1 in ((-s-3.2,-s-.9),(s+.8,s+3.1)):
        for y in (-.36,.36):
            q.block((x0+x1)/2,y,.62,x1-x0,.07,.36,m)
    def at(t, h):
        return -s-.2+t*cos(a)-h*sin(a), .5+t*sin(a)+h*cos(a)
    for y in (-.36,.36):
        n = 7
        unten = [at(lang*i/n,0.) for i in range(n+1)]
        oben = [at(lang*(i+.0)/n,.78-.5*i/n) for i in range(n+1)]
        for i in range(n):
            for (x0,z0),(x1,z1),r in ((unten[i],unten[i+1],.05),(oben[i],oben[i+1],.045),(unten[i],oben[i],.028),(oben[i],unten[i+1],.028)):
                q.tube((x0,y,z0),(x1,y,z1),r,m,n=4)
        q.tube((unten[n][0],y,unten[n][1]),(oben[n][0],y,oben[n][1]),.04,m,n=4)
        rad = [(-s-.35+.72*cos(t),.98+.72*sin(t)) for t in np.linspace(-1.9,1.1,13)]
        for (x0,z0),(x1,z1) in zip(rad,rad[1:]):
            q.tube((x0,y*1.12,z0),(x1,y*1.12,z1),.06,m,n=4)
        for x1,z1 in (at(0.,.78),at(.5,0.)):
            q.tube((-s-.35,y*1.12,.98),(x1,y,z1),.04,m,n=4)
    for i in range(8):
        x, z = at(lang*i/7,0.)
        q.tube((x,-.36,z),(x,.36,z),.035,m,n=4)
    ecken = [at(-.95,.55),at(-.35,.45),at(-.35,1.15),at(-.95,1.25)]           # the counterweight above the track
    polygon(q,[(x,z) for x,
        z in reversed(ecken)] if (ecken[1][0]-ecken[0][0])*(ecken[2][1]-ecken[0][1])-(ecken[2][0]-ecken[0][0])*(ecken[1][1]-ecken[0][1]) < 0 else ecken,-.42,.84,
            'Klinker dunkel')
    q.block(-s-1.5,-.75,.5,.5,.5,1.1,'Klinker hell')                         # the bridge keeper's house
    frieze(q,-s-1.5,-.75,[(1.05,.62,.62),(1.25,.1,.1)],'Pfannen alt')
    q.block(-s-1.5,-1.005,.8,.34,.02,.22,'honey')
    return b


bruecke_x = 16.7
z = stadt.base(BAHN)
bd.put(klappbruecke(),'Eisenbahnklappbrücke',bruecke_x,BAHN,z,0.,haze=.07,flood=.15,scale=.92)
p = city_parts()
for x0,x1 in ((4.9,bruecke_x-5.),(bruecke_x+4.9,34.)):
    p.block((x0+x1)/2,BAHN,z+.32,x1-x0,.78,.72,'stone')
    p.block((x0+x1)/2,BAHN,z+.7,x1-x0,.6,.04,'smoke')
bd.veil(p,.07).draw('Bahndamm',0,0,0)
p = city_parts()
for i in range(3):
    x = bruecke_x+6.6+2.05*i
    p.block(x,BAHN,z+.98,1.98,.36,.42,'Bahnrot')
    p.block(x,BAHN,z+1.03,1.84,.37,.15,'honey')
    p.block(x,BAHN,z+1.2,1.9,.3,.05,'zinc')
    p.block(x,BAHN,z+.75,1.6,.3,.06,'iron')
bd.veil(p,.07).draw('Regionalbahn',0,0,0)

am_wasser('Küstenmotorschiff',12.7,16.5,bd.ship(3.4,'cargo',hull='2f4f6f'),.12)
am_wasser('Binnenschiff',17.6,28.5,bd.ship(2.2,'cargo',hull='7a2f2a'),1.3)
for i,(x,d,t) in enumerate(((8.7,14.1,1.35),(9.15,14.2,1.4),(9.6,14.1,1.3),(10.05,14.15,1.45),(8.9,16.4,-1.5),(9.4,16.5,-1.45),(9.9,16.4,-1.6))):
    am_wasser('Segelboot',x,d,bd.ship(.7,'sail',tone=('f0ece4','e8dccb','cfdde6')[i%3]),t)
am_wasser('Barkasse',14.4,14.6,bd.ship(.9,'tug',hull='7a2f2a'),2.9)


def silos():
    """Grain silos at the quay: seven round cells with a head house and a brick store."""
    b = city_parts()
    for i in range(7):
        x, y = -1.05+.7*(i%4)+(.35 if i > 3 else 0.), 0. if i < 4 else -.6
        lathe(b,x,y,[(0.,.35),(2.3,.35),(2.36,.3)],'Silo',14)
    b.block(.1,-.1,2.55,2.4,.5,.42,'Silo')
    b.block(1.55,-.1,1.5,.62,.8,3.,'Silo')
    for z in (.7,1.3,1.9,2.5):
        b.block(1.55,-.51,z,.3,.02,.16,'honey' if z in (.7,1.9) else 'smoke')
    b.block(-2.6,-.1,.55,1.9,1.1,1.1,'Klinker')
    frieze(b,-2.6,-.1,[(1.1,2.04,1.24),(1.6,2.,.04)],'Pfannen alt')
    for i in range(5):
        for z in (.2,.62):
            b.block(-3.32+.36*i,-.66,z+.13,.16,.03,.24,'honey' if (i+round(z*5))%3 == 0 else 'smoke')
    return b


def speicher(w, stock, farbe='Klinker'):
    """A brick warehouse with its gable to the water."""
    b = city_parts()
    e = .42*stock
    b.block(0.,0.,e/2,w,2.,e,farbe)
    rings(b,[[(-w/2-.06,y,e-.03),(w/2+.06,y,e-.03),(0.,y,e+.6*w)] for y in (1.05,-1.05)],'Pfannen alt')
    polygon(b,[(-w/2,e-.02),(w/2,e-.02),(0.,e+.6*w-.07)],-1.062,.04,farbe)
    for j in range(stock):
        for u in (-.32,.32):
            b.block(u*w,-1.005,.42*j+.24,.17*w,.03,.24,'honey' if hand.random() < .4 else 'smoke')
        b.block(0.,-1.005,.42*j+.22,.2*w,.03,.3,'timber')
    b.block(0.,-1.08,e+.2,.2*w,.03,.26,'timber')
    b.block(0.,-1.2,e+.42*w,.05,.4,.05,'iron')
    return b


def hafenhaus(stock, w=1.5):
    """New flats at the old harbour: white decks with balconies."""
    b = city_parts()
    for j in range(stock):
        a = w if j < stock-1 else .72*w
        b.block(0.,0.,.34*j+.17,a,1.1,.34,'f1ede5' if j%2 == 0 else 'e6e0d5')
        b.block(0.,-.565,.34*j+.19,.9*a,.03,.2,'honey' if hand.random() < .35 else 'cool')
        b.block(0.,-.66,.34*j+.045,.94*a,.24,.035,'f7f4ee')
        for u in (-.46,-.155,.155,.46):
            b.block(u*a,-.6,.34*j+.17,.035,.1,.32,'f7f4ee')
    return b


stadt.put(silos(),21.6,17.8,.12,name='Silos am Stau',haze=.05,flood=.2)
stadt.put(bd.crane(2.5,'slewing',tone='4a6b7c'),17.7,16.6,2.7,name='Hafenkran',haze=.03)
for i,(x,d,stock,farbe) in enumerate(((19.2,14.3,3,'Klinker'),(20.5,14.2,3,'Klinker dunkel'),(12.2,19.4,3,'Klinker hell'),(13.4,19.7,4,'Klinker'))):
    stadt.put(speicher(1.1,stock,farbe),x,d,-.08 if d > 18. else -.3,name='Speicher',haze=.04)
for i,(x,d,stock) in enumerate(((6.8,19.2,3),(8.6,19.2,4),(10.4,19.3,3))):
    stadt.put(hafenhaus(stock),x,d,.04,name='Alter Stadthafen',haze=.04)


def viertel(x, d):
    if x < -9.-.1*d:
        return wechsel.choice(('villas','villas','park','villas','quarter'))
    if x > 6.+.1*d and d < 14.:
        return None
    if x > 14.+.1*d and d < 40.:
        return wechsel.choice(('industry','quarter','park','villas'))
    return wechsel.choice(('old','old','old','quarter','park' if d > 24. else 'old')) if d < 46. else wechsel.choice(('villas','quarter','park','villas'))


def stadtrand(x):
    return 62.+2.6*sin(.13*x+1.2)+1.5*sin(.41*x)


SEE = -17.4,.4222,4.3,.0021               # Lake Zwischenahn in the frame: middle and half size


def im_see(x, d, rand=1.):
    u, t = lens.see(x,d,land.base(d))[:2]
    return ((u-SEE[0])/(SEE[2]*rand))**2+((t-SEE[1])/(SEE[3]*rand))**2 < 1


stadt.fill(viertel,where=lambda x,d: RAND-.6 < d < stadtrand(x),apron=.5,walls=('f2e6cc','e8d3ad','d9ad8e','b4644b','efe9dc','c98468','d8cfc0'),
           roofs=('b85c40','95503d','6a5a5a','c56f4f','575d69','a8573f'),old=('gabled','gabled','gable'),roof=('gable','hip','gable','gabled'),
           trees=('4a6a39','6a8645','3b5a37','80964f'),floors=(2,2,3,3),rise=.56,lit=.5,lamps=5,glow=.9,paving='ab9c8f',leafy=1.)
stadt.stats()
land.fill(kinds=lambda x,d: wechsel.choices(('field','copse','villas'),
                                            (.86,.08,.06))[0],where=lambda x,d: d > stadtrand(x)-10. and not im_see(x,d,1.06),paving='7f9a50',glow=0.,
          lamps=0,leafy=.45,crops=('8fb04b','a6bc5b','78993f','c4c56a','86a54c','b0bd62'),walls=('b4694c','e8dfd0','c98362'),
          roofs=('b0573f','7a5248','565a70'),trees=('45653a','5c7a42','375538'))
land.stats()
p = city_parts()
p.face([(x,d,land.ground(x,d)+.05) for k in range(40) for x,d in (land.spot(SEE[0]+SEE[2]*cos(k*tau/40),SEE[1]-SEE[3]*sin(k*tau/40)*(1+.16*sin(3*k*tau/40))),)],
       bd._wet((34.,.1,170.,.3),.1))
p.draw('Valley • Zwischenahner Meer',0,0,0).visible_shadow = False


def auf_land(name, u, top, teile, turn=0., haze=.2, z=-.02):
    """Stand something small on the plain where it appears in the frame."""
    x, d = land.spot(u,top)
    ob = bd.put(teile,name,x,d,land.ground(x,d)+z,turn,haze=haze,paint=True,scale=1./lens.scale(d))
    return ob


for i,(u,t) in enumerate(((-19.4,.4224),(-18.3,.4214),(-17.6,.4229),(-16.6,.4218),(-15.6,.4226),(-15.,.4215))):
    auf_land(f'Segel {i}',u,t,bd.ship(.34,'sail',tone='f7f3ea'),(.3,2.8,.5,3.4,.2,2.9)[i],haze=.14,z=.06)
for u,t,h,wand in ((-11.6,.4235,1.05,'4b4038'),(5.5,.4232,.95,'5b4636'),(-4.9,.4205,.62,'5b4636')):
    auf_land('Mühle',u,t,bd.windmill(h,wall=wand,cap='6b4a35'),.2,haze=.14 if t > .421 else .24)
for i,(u,t,h) in enumerate(((-13.7,.4245,.95),(-8.4,.4212,.7),(2.9,.4238,.95),(9.6,.4216,.72),(16.4,.4236,.95),(-20.2,.4204,.6))):
    auf_land('Dorfkirche',u,t,bd.church(h,1,wall='redbrick',trim='stone',roof=('redtile','slate')[i%2],cap='slate',head='needle'),-.4+.3*(i%3),
        haze=.16 if t > .422 else .26)
for i,(u,t,h) in enumerate(((12.4,.4192,1.5),(13.9,.4204,1.85),(15.3,.4188,1.45),(16.9,.4202,1.9),(18.4,.419,1.5),(19.8,.4205,2.),(21.6,.4192,1.6),(23.4,.42,1.9),
                           (-23.,.419,1.5))):
    auf_land('Windrad',u,t,bd.turbine(h,angle=.3+.7*i),.2-.03*i,haze=.2)
bd.hills('Wallhecken',[(-31.,.12),(-22.,.2),(-15.,.1),(-9.,.17),(-3.,.12),(4.,.2),(10.,.11),(17.,.18),(24.,.12),(31.,.16)],d=184.,foot=.4168,haze=.34,
         woods=('5d7a50','7f9a5a'),canopy=.09,seed=4)


# --- Bridge, tea house and flower beds ------------------------------------------------------------------------

group('10  •  Teich und Garten')


def holzbruecke():
    """The white timber bridge: a flat bow with a lattice rail on both sides."""
    b = city_parts()
    (x0,d0),(x1,d1) = BRUECKE
    q, lang, w = Ort(b,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0)), hypot(x1-x0,d1-d0), .4
    hoch = lambda u: .045+.5*(1-(2*u/lang)**2)
    us = np.linspace(-lang/2,lang/2,29)
    for i,(a,c) in enumerate(zip(us,us[1:])):
        za, zc = hoch(a), hoch(c)
        q.add([(a+.012,-w,za),(c-.006,-w,zc),(c-.006,w,zc),(a+.012,w,za),(a+.012,-w,za-.03),(c-.006,-w,zc-.03),(c-.006,w,zc-.03),(a+.012,w,za-.03)],
              [(0,1,2,3),(7,6,5,4),(0,4,5,1),(2,6,7,3)],'Bohlen')
        for s in (-1,1):
            q.tube((a,s*(w+.03),za-.07),(c,s*(w+.03),zc-.07),.055,'Weißlack',n=4)
            q.tube((a,s*(w+.03),za+.235),(c,s*(w+.03),zc+.235),.019,'Weißlack',n=4)
    n = 14
    for s in (-1,1):
        for i in range(n+1):
            a = lang*(i/n-.5)*.985
            q.block(a,s*(w+.03),hoch(a)+.1,.034,.034,.32 if i in (0,n) else .27,'Weißlack')
            if i < n:
                c = lang*((i+1)/n-.5)*.985
                for p,r in ((.0,.21),(.21,.0)):
                    q.tube((a,s*(w+.03),hoch(a)+p),(c,s*(w+.03),hoch(c)+r),.0085,'Weißlack',n=3)
    for a in (-1.3,0.,1.3):
        for s in (-1,1):
            q.vertical(a,s*(w-.02),WASSER-.3,hoch(a)-.06,.042,'Bankholz',n=6)
        q.block(a,0.,hoch(a)-.1,.09,2*w+.2,.08,'Weißlack')
        q.tube((a,-w+.02,WASSER+.08),(a,w-.02,hoch(a)-.16),.02,'Bankholz',n=4)
        q.tube((a,w-.02,WASSER+.08),(a,-w+.02,hoch(a)-.16),.02,'Bankholz',n=4)
    b.draw('Weiße Brücke',0,0,0)
    return q, hoch


surface('Bohlen','c9b294',.8,texture=('a08a6c',(9.,9.,9.),.004))
steg, bogen = holzbruecke()


def teehaus(x, d, turn):
    """The little tea house: a white eight-sided pavilion under a thatched bell roof."""
    b = city_parts()
    q = Ort(b,x,d,boden(x,d),turn)
    lathe(q,0,0,[(-.15,.92),(.13,.92),(.13,.86),(.17,.86)],'Sandstein',8,pi/8)
    q.block(0.,-.93,.05,.42,.24,.1,'Sandstein')
    lathe(q,0,0,[(.17,.56),(.86,.56)],'Kalkweiß',8,pi/8)
    a = .56*cos(pi/8)
    for k in range(8):
        s = Ort(q,0.,0.,.17,k*pi/4)
        s = Ort(s,0.,-a)
        if k:
            s.block(0.,-.006,.36,.27,.03,.5,'Weißlack')
            scheiben(s,0.,-.026,.13,.21,.45,'honey')
            s.block(0.,-.012,.08,.3,.05,.03,'Sandstein')
        else:
            s.block(0.,-.006,.29,.28,.03,.58,'Weißlack')
            scheiben(s,0.,-.026,.02,.21,.52,'honey')
        q.vertical(.82*sin((k+.5)*pi/4),-.82*cos((k+.5)*pi/4),.17,.83,.03,'Weißlack',n=6)
    lathe(q,0,0,[(.8,.9),(.86,.9)],'Weißlack',8,pi/8)
    lathe(q,0,0,[(.85,1.02),(.92,1.05),(1.02,.93),(1.2,.62),(1.38,.36),(1.52,.2),(1.6,.13)],'Reet',18)
    lathe(q,0,0,[(1.5,.24),(1.57,.17),(1.66,.1),(1.7,.03)],'Reetfirst',12)
    lathe(q,0,0,[(1.69,.025),(1.75,.055),(1.81,.03),(1.93,.004)],'Blattgold',8)
    for s in (-1,1):                      # tubs with standard bays beside the steps
        lathe(q,s*.42,-1.05,[(-.02,.07),(.1,.09)],'Weißlack',8)
        q.vertical(s*.42,-1.05,.1,.27,.011,'Bark',n=4)
        lathe(q,s*.42,-1.05,[(.24,.03),(.28,.085),(.35,.105),(.42,.085),(.46,.03)],'Hecke',9)
    b.draw('Teehäuschen',0,0,0)


teehaus(*TEEHAUS,-.42)


def bluete(b, x, d, z, r, m, hoch=1.):
    """A small round flower: a low pyramid that catches the light."""
    a = hand.uniform(0,tau)
    e = [(x+r*cos(a+i*tau/4),d+r*sin(a+i*tau/4),z) for i in range(4)]
    for i in range(4):
        b.face([e[i],e[(i+1)%4],(x,d,z+r*hoch)],m)


# The round rose bed: five rings of one colour each, a gravel walk, and an urn in the middle.
b = city_parts()
x0, d0, r0 = ROSEN
kuppel = lambda r: boden(x0,d0)+.05+.17*(1-(r/r0)**2)
lathe(b,x0,d0,[(kuppel(r0*k)-.01,r0*k) for k in (1.,.8,.6,.4,.2)],'Hecke',28)
for r,tone in ((.87,'f4c1d2'),(.76,'ea86a9'),(.64,'fff3ee'),(.52,'d8405a'),(.41,'d8405a'),(.3,'ffd98a')):
    n = round(tau*r*r0/.098)
    for i in range(n):
        a = (i+hand.uniform(-.25,.25))*tau/n
        q = (r+hand.uniform(-.03,.03))*r0
        bluete(b,x0+q*cos(a),d0+q*sin(a),kuppel(q)+.012,.05*hand.uniform(.85,1.2),tone)
b.draw('Quayside planting • Rosenrund',0,0,0)
b = city_parts()
z = kuppel(0.)
lathe(b,x0,d0,[(z-.05,.1),(z+.06,.1),(z+.07,.06),(z+.17,.045),(z+.19,.09),(z+.3,.14),(z+.37,.12),(z+.4,.155),(z+.42,.15)],'Kalkweiß',12)
for i in range(6):                        # roses trained as little trees around the walk
    a = i*tau/6+.3
    x, d = x0+(r0+.62)*cos(a), d0+(r0+.62)*sin(a)
    b.vertical(x,d,boden(x,d)-.03,boden(x,d)+.32,.011,'Bark',n=4)
b.draw('Rosenrund • Vase',0,0,0)
b = city_parts()
for i in range(16):
    a, q = hand.uniform(0,tau), .1*sqrt(hand.random())
    bluete(b,x0+q*cos(a),d0+q*sin(a),z+.42+.05*hand.random(),.045,('e2465a','f7a8bd')[i%2])
for i in range(6):
    a = i*tau/6+.3
    x, d = x0+(r0+.62)*cos(a), d0+(r0+.62)*sin(a)
    z1 = boden(x,d)+.38
    lathe(b,x,d,[(z1-.08,.03),(z1-.03,.1),(z1+.05,.1),(z1+.1,.03)],'Hecke',7)
    for j in range(14):
        t, s = 2.4*j, 1-1.6*(j+.5)/14
        c = sqrt(max(0.,1-s*s))
        bluete(b,x+.1*c*cos(t),d+.1*c*sin(t),z1+.09*s,.034,('f7a8bd','fff3ee','e2465a')[i%3])
b.draw('Quayside planting • Rosenbäumchen',0,0,0)


# Two small gate houses, piers and an iron gate lead from the street into the garden.
def gartentor():
    b = city_parts()
    tor = Ort(b,*an_strasse(1.6,0.),0.,SCHRAEG+pi)          # its front looks at the street, its back at the viewer
    for s in (-1,1):
        q = Ort(tor,s*1.12,1.42)
        q.block(0.,0.,.26,.62,.56,.52,'Putz creme')
        q.block(0.,0.,.03,.66,.6,.1,'Sandstein')
        gesims(q,.62,.56,.52)
        frieze(q,0,0,[(.52,.78,.72),(.74,.06,.06)],'Schiefer')
        for t,_ in q.seiten(.62,.56):
            if sichtbar(t.turn):
                fenster(t,0.,.16,.15,.25,licht=.8)
        for u in (.4,.72):
            tor.block(s*u*.84,1.2,.22,.12,.12,.44,'Sandstein')
            tor.block(s*u*.84,1.2,.455,.16,.16,.035,'Sandstein')
            lathe(tor,s*u*.84,1.2,[(.47,.02),(.5,.05),(.55,.06),(.6,.04),(.62,.01)],'Sandstein',8)
        for i in range(5):                # the leaves of the gate stand open
            tor.block(s*.33,1.24+.055*i,.2,.012,.012,.34,'Gusseisen')
        tor.block(s*.33,1.35,.36,.014,.24,.016,'Gusseisen')
        for x0,x1 in ((1.44,9.),):        # a railing on a low wall runs on beside the pavement
            tor.block(s*(x0+x1)/2,1.2,.045,x1-x0,.07,.09,'Sandstein')
    b.draw('Gartentor',0,0,0)


gartentor()
p = city_parts()
for x0,x1 in ((-15.5,.1),(3.1,11.)):      # the clipped hedge behind the railing
    n = ceil((x1-x0)/.8)
    for i in range(n):
        a, c = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        q = Ort(p,*an_strasse((a+c)/2,-1.42),0.,SCHRAEG)
        q.block(0.,0.,.1,(c-a)*1.032,.17,.24+.012*(i%2),'Hecke')
p.draw('Clipped hedges • Schlosswall',0,0,0)


# --- Life on the pond -----------------------------------------------------------------------------------------

def seerosen(b, blumen, x, d, a, c, n, look):
    """A raft of lily pads in an oval, with flowers between them."""
    liegt = []
    for _ in range(40*n):
        t, q = look.uniform(0,tau), sqrt(look.random())
        u, v, r = x+a*q*cos(t), d+c*q*sin(t), look.uniform(.07,.14)
        if ufer(u,v) < .16 or any(hypot(u-e,v-f) < .94*(r+g) for e,f,g in liegt):
            continue
        liegt.append((u,v,r))
        z, a0 = WASSER+.012+.0012*(len(liegt)%5), look.uniform(0,tau)
        b.face([(u,v,z)]+[(u+r*cos(a0+.3+i*(tau-.6)/9),v+r*sin(a0+.3+i*(tau-.6)/9),z) for i in range(10)],look.choice(('Seerosenblatt','Seerosenblatt',
                                                            'Seerosenblatt hell')))
        if look.random() < .3:
            m = look.choice(('Seerosenblüte','Seerosenblüte','Seerosenblüte rosa'))
            e, f = u+.4*r, v-.3*r
            for i in range(6):
                t = i*tau/6
                blumen.face([(e+.02*cos(t-.6),f+.02*sin(t-.6),z+.004),(e+.075*cos(t),f+.075*sin(t),z+.05),(e+.02*cos(t+.6),f+.02*sin(t+.6),z+.004)],m)
            lathe(blumen,e,f,[(z+.002,.026),(z+.036,.012)],'ffd257',5)
        if len(liegt) == n:
            break


surface('Seerosenblatt hell','8fb35c',.45,texture=('6a9145',(3.,3.,3.),.004))
b, blumen, look = city_parts(), city_parts(), Random(12)
for x,d,a,c,n in ((4.7,-35.6,1.3,2.3,70),(-6.7,-41.1,1.3,.8,32),(-3.2,-14.6,.9,2.1,50),(6.7,-10.4,1.3,1.5,52),(1.,-20.6,.6,1.6,20),(-.7,-31.6,.8,1.1,20),
                  (2.,-8.8,1.6,.8,26)):
    seerosen(b,blumen,x,d,a,c,n,look)
b.draw('Seerosenblätter',0,0,0)
blumen.draw('Seerosen',0,0,0)


def ente(b, x, d, turn, k=.22, koerper='b3aca2', brust='6d4a34', kopf='2f6d4c'):
    q = Ort(b,x,d,WASSER,turn)
    umriss = ((-.5,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    rings(q,[[(k*(s*u+v),k*s*w,k*z) for u,w in umriss] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.32,.3,-.1))],koerper)
    q.tube((.3*k,0.,.12*k),(.45*k,0.,.42*k),.13*k,brust,.08*k,6)
    lathe(q,.47*k,0.,[(.36*k,.05*k),(.44*k,.12*k),(.54*k,.105*k),(.6*k,.03*k)],kopf,6)
    q.block(.63*k,0.,.46*k,.15*k,.09*k,.045*k,'Schnabel')


def schwan(b, x, d, turn, k=.38):
    q = Ort(b,x,d,WASSER,turn)
    umriss = ((-.55,0.),(-.3,-.19),(.1,-.22),(.36,-.12),(.45,0.),(.36,.12),(.1,.22),(-.3,.19))
    rings(q,[[(k*(s*u+v),k*s*w,k*z) for u,w in umriss] for z,s,v in ((-.05,.8,0.),(.09,1.,0.),(.24,.84,-.03),(.36,.5,-.12),(.4,.14,-.22))],'Gefieder')
    hals = [(.36,.12),(.5,.32),(.45,.55),(.42,.72),(.5,.84),(.6,.82)]
    for (a,z0),(c,z1),r in zip(hals,hals[1:],(.075,.06,.052,.05,.055)):
        q.tube((k*a,0.,k*z0),(k*c,0.,k*z1),k*r,'Gefieder',k*(r-.004),6)
    q.tube((k*.6,0.,k*.82),(k*.74,0.,k*.77),k*.034,'Schnabel',k*.014,5)


def reiher(b, x, d, z, turn, h=.31):
    q = Ort(b,x,d,z,turn)
    for s in (-1,1):
        q.tube((.02*h,s*.035*h,-.1),(0.,s*.02*h,.44*h),.012*h,'Schnabel',n=4)
    q.tube((-.34*h,0.,.42*h),(-.1*h,0.,.52*h),.035*h,'Reiher',.1*h,6)
    q.tube((-.1*h,0.,.52*h),(.14*h,0.,.63*h),.1*h,'Reiher',.05*h,6)
    for (a,z0),(c,z1) in zip(((.12,.62),(.24,.72),(.13,.84),(.18,.95)),((.24,.72),(.13,.84),(.18,.95),(.3,.98))):
        q.tube((a*h,0.,z0*h),(c*h,0.,z1*h),.036*h,'Gefieder',.03*h,5)
    q.tube((.3*h,0.,.98*h),(.52*h,0.,.94*h),.02*h,'Schnabel',.004*h,4)
    q.tube((.22*h,0.,.985*h),(.04*h,0.,.96*h),.018*h,'Gusseisen',.004*h,4)


def mensch(b, x, d, z, h, oben, unten, haar='49342a', *, turn=0., rock=False, arm=0.):
    """One figure. rock is a skirt, arm the height of a hand held out to the front."""
    q = Ort(b,x,d,z,turn)
    if rock:
        q.vertical(0.,0.,0.,.52*h,.2*h if rock == 'lang' else .15*h,unten,.07*h,n=8)
    else:
        for s in (-1,1):
            q.tube((s*.055*h,0.,0.),(s*.04*h,0.,.47*h),.042*h,unten,n=4)
    q.vertical(0.,0.,.43*h,.81*h,.1*h,oben,.13*h,n=6)
    q.vertical(0.,0.,.81*h,.95*h,.05*h,'ebad87',.08*h,n=6)
    q.vertical(0.,.012*h,.91*h,h,.092*h,haar,.06*h,n=6)
    if arm:
        q.tube((.12*h,-.02*h,.76*h),(.1*h,-.3*h,arm*h),.032*h,oben,n=4)


b = city_parts()
for x,d,t in ((.6,-37.2,.5),(1.3,-36.9,.8)):
    schwan(b,x,d,t)
for x,d,t,k in ((-1.7,-38.9,2.7,1),(-2.2,-38.6,2.6,0),(3.1,-38.3,.3,1),(3.6,-13.2,2.5,1),(4.,-13.5,2.4,0),(-.6,-28.6,1.2,1),(.5,-22.8,1.7,0),(-1.4,-10.4,.2,1),
                (-.9,-10.2,.3,0),(.9,-11.9,-.4,1)):
    ente(b,x,d,t,*((.185,) if k else (.17,'9b7c5c','8a6a4a','7a5e42')))
for i in range(6):                        # a family with its brood
    ente(b,-3.2+.16*i,-38.+.06*sin(2.*i),3.05,.095,'d9b95c','cfa84c','8a6a3c')
ente(b,-3.5,-38.05,3.05,.18,'9b7c5c','8a6a4a','7a5e42')
reiher(b,-2.3,-31.3,WASSER+.01,.35)
# A child and her grandfather with a toy boat at the near shore.
x, d = -1.35,-41.35
mensch(b,x,d,boden(x,d),.25,'d94f58','3f6f9c','8a5a34',turn=pi+.2,arm=.6)
mensch(b,x-.32,d-.25,boden(x-.32,d-.25),.37,'5f7050','4a4642','d8d4cc',turn=pi+.1)
q = Ort(b,-1.1,-39.9,WASSER,.35)
rings(q,[[(.12*s*u,.04*s*v,z) for u,v in ((-1.,-.6),(.3,-1.),(1.,0.),(.3,1.),(-1.,.6))] for z,s in ((-.02,.8),(.04,1.))],'c8372e')
q.vertical(0.,0.,.04,.3,.006,'Bankholz',n=4)
for f in (-1,1):
    q.face([(-.01,0.,.07),(-.01,0.,.285),(-.11,.015,.08)][::f],'Gefieder')
    q.face([(.015,0.,.065),(.015,0.,.25),(.11,-.015,.065)][::f],'Gefieder')
b.draw('Leben am Teich',0,0,0)
b = city_parts()
x, d = 3.9,-48.                           # a picnic
z = boden(x,d)
q = Ort(b,x,d,z,.3)
q.block(0.,0.,.014,.72,.56,.02,'Stoff rot')
for i in (-.24,0.,.24):
    q.block(i,0.,.026,.05,.55,.006,'Weißlack')
q.block(.2,.12,.09,.17,.12,.12,'Bankholz')
q.block(.2,.12,.155,.18,.13,.014,'Weißlack')
for u,v,t,oben,unten,haar in ((-.42,.02,1.3,'f2ead8','3f6f9c','49342a'),(.02,.36,3.0,'e2a63f','4a595f','c9a279'),(.42,-.16,-1.4,'5c7f5a','f2ead8','8a5a34')):
    p = Ort(q,u,v,.0,t)                   # sitting on the grass
    for s in (-1,1):
        p.tube((s*.03,.02,.035),(s*.045,-.17,.03),.022,unten,.016,4)
    p.vertical(0.,.03,.01,.16,.045,oben,.05,n=6)
    p.vertical(0.,.03,.16,.215,.02,'ebad87',.028,n=6)
    p.vertical(0.,.036,.195,.232,.033,haar,.02,n=6)
x, d = 5.1,-44.6                          # a painter at his easel
z = boden(x,d)
mensch(b,x,d,z,.37,'3f5f7f','594236','d8d4cc',turn=2.5,arm=.72)
q = Ort(b,x+.2,d+.27,z,2.5)
for u,v in ((-.1,.02),(.1,.02),(0.,-.12)):
    q.tube((u,v,-.01),(0.,0.,.42),.008,'Bankholz',n=4)
q.block(0.,.03,.27,.24,.012,.18,'Weißlack')
b.draw('Auf der Wiese',0,0,0)


# --- Benches, lamps, walkers and traffic ----------------------------------------------------------------------

anzahl = [0]
NACHTS = dict(night=1.12,dusk=1.,dawn=.5,evening=.12,day=0.)


def licht(name, x, d, z, power, size=.09, tint='ffc47c', ziel=None, gang=None):
    """A real light. The water mirrors the lamp heads, not the light source."""
    anzahl[0] += 1
    ob = lamp(name,xyz(x,d,z),power,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False
    if gang:
        for frame,m in moments:
            key(ob.data,'energy',power*gang[m],frame)


def laterne(b, x, d, z, h=.8, watt=24.):
    """An old gas lantern."""
    for a,c,r,t in ((-.05,.05,.042,.042),(.05,.1,.034,.02),(.1,.8,.018,.012)):
        b.vertical(x,d,z+a*h,z+c*h,r*h/.8,'Gusseisen',t*h/.8,n=6)
    lathe(b,x,d,[(z+.8*h,.028*h),(z+.93*h,.062*h)],'Lampenkopf',6)
    lathe(b,x,d,[(z+.925*h,.078*h),(z+.98*h,.034*h),(z+1.03*h,.006*h)],'Gusseisen',6)
    if watt:
        licht('Laterne',x,d,z+.9*h,watt)


def bank(b, x, d, z, turn, m='Weißlack'):
    """A garden bench. It looks along its front."""
    q = Ort(b,x,d,z,turn)
    for i in range(3):
        q.block(0.,-.05+.05*i,.085,.41,.036,.014,m)
        q.block(0.,.09+.008*i,.12+.038*i,.41,.014,.026,m)
    for s in (-1,1):
        q.block(s*.17,.02,.04,.024,.16,.08,'Gusseisen')
        q.block(s*.17,.1,.13,.024,.02,.14,'Gusseisen')


def am_rand(i, t, seite):
    """A point beside path i, t from 0 to 1 along it, on the lawn at its left (1) or right (-1), and the turn of a bench there."""
    linie, w = WEGE[i]
    k = min(len(linie)-2,max(1,round(t*(len(linie)-1))))
    (x,d),(u,v) = linie[k], richtung(linie,k)
    o = seite*(w/2+.2)
    return x-v*o, d+u*o, atan2(v,u)+(0. if seite > 0 else pi)


b = city_parts()
for i,t,s in ((0,.52,-1),(0,.66,1),(0,.84,1),(1,.18,-1),(1,.3,1),(1,.44,1),(1,.6,1),(1,.72,-1),(1,.86,1),(2,.5,1),(2,.72,-1),(3,.3,1),(3,.62,1),(3,.78,1),(5,.3,1),
              (6,.4,-1),(6,.7,-1),(8,.4,1)):
    x, d, turn = am_rand(i,t,s)
    if ufer(x,d) < -.2:
        bank(b,x,d,boden(x,d)+.01,turn)
b.draw('Bänke',0,0,0)
b = city_parts()
for i,t,s in ((0,.2,-1),(0,.38,1),(0,.5,-1),(0,.62,-1),(0,.78,-1),(0,.95,1),(1,.06,1),(1,.16,1),(1,.26,1),(1,.36,1),(1,.47,1),(1,.55,1),(1,.65,-1),(1,.76,-1),
              (1,.9,-1),(2,.3,1),(2,.46,-1),(2,.62,1),(2,.8,1),(2,.94,-1),
              (3,.1,-1),(3,.36,-1),(3,.64,-1),(5,.25,-1),(5,.6,-1),(6,.3,1),(6,.65,1)):
    x, d, _ = am_rand(i,t,s)
    laterne(b,x,d,boden(x,d),.78,42. if i == 3 else 24.)
for s in (-1,1):                          # one at each end of the bridge
    x, d, _ = steg.at((s*2.84,-.62,0.))
    laterne(b,x,d,boden(x,d),.78,26.)
for x in (-14.,-10.6,-7.2,-3.8,-.4,3.7,7.1,10.5,13.9,17.3):
    laterne(b,*an_strasse(x,.82),.04,.88,20. if -11. < x < 14. else 0.)
for x,d in ((-8.6,8.3),(-4.7,6.9),(-1.9,9.6),(-10.,7.),(10.8,5.6),(9.2,11.9),(13.,11.8),(17.,12.2)):
    laterne(b,x,d,.03,.62,15.)
for x,d in ((-19.2,6.7),(-14.4,8.4),(20.6,.4),(15.6,3.3)):
    laterne(b,x,d,.03,.7,18.)
b.draw('Laternen',0,0,0)

GARDEROBE = ['c8484a','3f6f9c','f2ead8','5c7f5a','e2a63f','8a5a7a','2f3f55','d98a6a','7fb0c4','f7f2ea']
for i,stellen in enumerate((
        (.12,.24,.31,.42,.47,.56,.61,.7,.8,.9,.97),(.05,.1,.14,.21,.25,.33,.4,.5,.57,.63,.68,.8,.93),(.2,.34,.42,.54,.64,.75,.88),(.06,.17,.28,.42,.5,.57,.7,.82),(.4,),
        (.12,.4,.7),(.2,.45,.7),(.5,),(.3,.6),(.5,))):
    linie, w = WEGE[i]
    wer = []
    for t in stellen:
        x, d = linie[min(len(linie)-1,round(t*(len(linie)-1)))]
        wer.append((x+hand.uniform(-.16,.16),d+hand.uniform(-.1,.1),0.,hand.choice((1,2,2,2,3))))
    strollers('Spaziergänger',40+i,wer,GARDEROBE,.345,ground=lambda x,d,z,i=i: boden(x,d)+.028+.007*i)
strollers('Auf der Brücke',61,[(*steg.at((u,0.,0.))[:2],0.,n) for u,n in ((-1.2,2),(.5,1),(1.35,2))],GARDEROBE,.34,
          ground=lambda x,d,z: bogen((x-steg.x)*steg.c+(d-steg.y)*steg.s))
strollers('Am Rosenrund',62,[(x0+1.12*cos(a),d0+1.12*sin(a),0.,n) for a,n in ((3.9,2),(5.3,1),(.2,2),(2.4,1))],GARDEROBE,.31,ground=lambda x,d,z: boden(x,d)+.115)
strollers('Schlosshof',63,[(*schloss.at((u,v,0.))[:2],.028,n) for u,v,n in ((-1.4,-1.6,2),(.4,-2.6,3),(1.5,-1.1,2),(-.3,-5.2,2),(.2,-1.,1),(1.2,-3.6,1))],GARDEROBE,.27)
strollers('Auf dem Platz',64,[(x,d,.022,n) for x,d,n in ((-7.9,8.7,2),(-6.6,8.4,3),(-5.4,8.,1),(-4.6,8.6,2),(-3.4,6.9,2),(-1.9,6.8,1),(-6.,9.1,2),
                                                         (-3.9,5.4,2))],GARDEROBE,.235)
strollers('Schlosswall',65,[(*an_strasse(x,y),.052,n) for x,y,n in ((-12.6,.74,2),(-9.,-.72,1),(-6.4,-.72,2),(-1.2,-.72,2),(.6,.74,1),(2.4,-.72,3),(6.,.74,2),
                                                            (8.8,-.72,1),(12.,-.72,2),(15.4,.74,2))],GARDEROBE,.28)


def auto(b, x, d, z, turn, farbe, lang=.6):
    q, k = Ort(b,x,d,z,turn), lang/4.5
    def form(reihen, m):
        rings(q,[[(k*(u+a*w),k*c*r,k*h) for a,c in ((-1,-.8),(-.9,-1),(.88,-1),(1,-.7),(1,.7),(.88,1),(-.9,1),(-1,.8))] for u,w,r,h in reihen],m)
    form(((0,2.2,.86,.25),(0,2.26,.92,.6),(-.05,2.12,.9,.88)),farbe)
    form(((-.3,1.6,.84,.87),(-.42,1.05,.7,1.4)),'cool')
    form(((-.42,1.08,.72,1.39),(-.42,1.,.68,1.48)),farbe)
    for s in (-1,1):
        for v in (-1.35,1.4):
            q.tube((v*k,s*.72*k,.34*k),(v*k,s*.95*k,.34*k),.35*k,'Gusseisen',n=8)
        q.block(2.24*k,s*.6*k,.66*k,.06*k,.36*k,.16*k,'opal')
        q.block(-2.24*k,s*.6*k,.7*k,.06*k,.3*k,.14*k,'b43020')


def bus(b, x, d, z, turn, lang=1.62):
    q, w = Ort(b,x,d,z,turn), .35
    q.block(0.,0.,.24,lang,w,.36,'Kalkweiß')
    q.block(0.,0.,.11,lang+.006,w+.008,.1,'2f6fa8')
    q.block(.02,0.,.295,lang-.1,w+.012,.14,'cool')
    for i in range(7):
        q.block(-lang/2+.16+i*(lang-.3)/6,0.,.295,.03,w+.018,.15,'Kalkweiß')
    q.block(lang/2+.002,0.,.27,.012,w-.05,.2,'cool')
    q.block(0.,0.,.43,lang-.2,w-.08,.03,'Kalkweiß')
    for v in (-.5,.52):
        for s in (-1,1):
            q.tube((v,s*.13,.06),(v,s*.18,.06),.062,'Gusseisen',n=9)
    for s in (-1,1):
        q.block(lang/2+.004,s*.12,.13,.012,.06,.035,'opal')


def fahrrad(b, x, d, z, turn, farbe, wer=None):
    q = Ort(b,x,d,z,turn)
    for v in (-.075,.075):
        rad = [(v+.05*cos(i*tau/9),.05+.05*sin(i*tau/9)) for i in range(9)]
        for (a,c),(e,f) in zip(rad,rad[1:]+rad[:1]):
            q.tube((a,0.,c),(e,0.,f),.0055,'Gusseisen',n=3)
    for (a,c),(e,f) in (((-.075,.05),(-.01,.05)),((-.01,.05),(-.03,.125)),((-.01,.05),(.055,.115)),((-.03,.115),(.055,.115)),((.075,.05),(.05,.14)),((-.075,.05),
                        (-.028,.11))):
        q.tube((a,0.,c),(e,0.,f),.006,farbe,n=3)
    q.tube((.045,-.04,.14),(.045,.04,.14),.006,'Gusseisen',n=3)
    if wer:
        q.tube((-.03,0.,.14),(.005,0.,.235),.03,wer,.036,6)
        q.tube((.005,0.,.235),(.012,0.,.285),.017,'ebad87',.022,6)
        q.tube((.006,0.,.268),(.004,0.,.297),.024,'49342a',.015,6)
        for s in (-1,1):
            q.tube((-.025,s*.018,.145),(.03,s*.02,.1),.014,'2f3f55',n=4)
            q.tube((.03,s*.02,.1),(-.005,s*.02,.03),.012,'2f3f55',n=4)
            q.tube((.0,s*.034,.225),(.045,s*.036,.145),.01,wer,n=4)


b = city_parts()
for x,farbe in ((-15.4,'e8e4da'),(-10.2,'2f4a6b'),(-4.4,'c23b36'),(4.6,'dcdedf'),(9.6,'3a3d42'),(13.6,'4f7f9c'),(17.6,'e0b040')):
    auto(b,*an_strasse(x,-.25),.022,SCHRAEG,farbe,hand.uniform(.58,.64))
for x,farbe in ((-12.6,'7a8288'),(-2.2,'f0ede6'),(6.8,'b9463c'),(11.7,'24344a'),(16.,'cfd2d2')):
    auto(b,*an_strasse(x,.25),.022,SCHRAEG+pi,farbe,hand.uniform(.58,.64))
bus(b,*an_strasse(-7.4,.25),.022,SCHRAEG+pi)
for i,(x,d) in enumerate(((10.3,3.2),(10.05,8.6),(-9.75,4.2),(-10.7,9.6))):
    auto(b,x+(.2 if i%2 else -.2),d,.042,(1.63,-1.5,1.7,-1.4)[i],('e8e4da','c23b36','4f7f9c','dcdedf')[i],.5)
for i,(x,y,r) in enumerate(((-9.9,-.52,1),(-5.6,.54,-1),(-.7,-.52,1),(-.35,-.5,1),(3.4,.54,-1),(7.9,-.52,1),(10.6,.54,-1))):
    fahrrad(b,*an_strasse(x,y),.024,SCHRAEG+(0. if r > 0 else pi),('2f6fa8','c8372e','35363a')[i%3],GARDEROBE[(3*i+1)%10])
for i in range(9):                        # bicycles leaning by the garden gate and in the court
    fahrrad(b,*an_strasse(3.45+.13*i,-1.02),.05,SCHRAEG+pi/2+.12*sin(3.*i),('2f6fa8','c8372e','35363a','5c7f5a')[i%4])
for i in range(7):
    fahrrad(b,*schloss.at((-2.1+.13*i,-3.98,0.))[:2],.027,GRAD+pi/2+.1*sin(2.*i),('35363a','2f6fa8','e8e4da','c8372e')[i%4])
for i in range(12):                       # parked along the harbour street
    if i not in (3,7):
        auto(b,9.1+.52*i,10.32+.018*i,.036,pi/2+.03,('e8e4da','3a3d42','c23b36','4f7f9c','cfd2d2','24344a','7a8288')[i*5%7],.5)
for x,d,t,farbe in ((8.6,11.2,.0,'dcdedf'),(13.4,11.0,pi,'2f4a6b'),(18.6,11.45,.05,'e0b040')):
    auto(b,x,d,.052,t,farbe,.5)
b.draw('Verkehr am Schlosswall',0,0,0)
b = city_parts()
for i,(x,d) in enumerate(((8.7,12.1),(9.35,12.35),(9.95,12.05),(10.55,12.4),(11.15,12.1),(-7.4,9.3),(-6.6,9.7),(-5.8,9.2))):
    z = .034 if x > 0 else .02            # umbrellas of the cafes at the harbour and by the church
    b.vertical(x,d,z,z+.34,.009,'Kalkweiß',n=4)
    lathe(b,x,d,[(z+.27,.235),(z+.285,.235),(z+.37,.012)],('Stoff rot','Weißlack','Stoff blau')[i%3],8)
    lathe(b,x,d,[(z+.12,.09),(z+.135,.09)],'Bankholz',8)
    for k in range(3):
        a = k*tau/3+i
        b.block(x+.17*cos(a),d+.17*sin(a),z+.045,.06,.06,.09,'Bankholz')
for i in range(17):                       # bollards on the quay
    b.vertical(7.9+.44*i,13.1,.02,.13,.026,'Gusseisen',.032,n=6)
for x,d,t,m in ((16.2,12.5,.05,'2f6fa8'),(16.25,13.,.02,'b5502f'),(17.2,12.75,.1,'5f7f57'),(16.22,12.72,.04,'c9a23c')):
    z = .3 if m == 'c9a23c' else .034
    Ort(b,x,d,z,t).block(0.,0.,.13,.72,.27,.26,m)
b.block(12.9,12.4,.2,.62,.42,.34,'Klinker hell')
frieze(b,12.9,12.4,[(.37,.74,.54),(.52,.3,.05)],'Pfannen alt')
b.block(12.86,12.185,.22,.3,.02,.13,'honey')
b.draw('Am Stau',0,0,0)
strollers('Hafenbummler',67,[(x,d,.036,n) for x,d,n in ((8.3,12.7,2),(9.7,12.85,3),(11.7,12.7,2),(12.3,12.1,1),(14.2,12.6,2),(15.2,12.2,2),(10.2,11.6,1),
                                                        (17.9,12.9,2))],GARDEROBE,.2)
b = city_parts()
for u,v in ((-.85,-.42),(.85,-.42),(-1.95,-.5),(1.95,-.5),(-.62,-4.75),(.62,-4.75)):
    x, d, _ = schloss.at((u,v,0.))        # clipped bays in white tubs
    b.block(x,d,.1,.17,.17,.16,'Weißlack')
    b.vertical(x,d,.17,.32,.012,'Bark',n=4)
    lathe(b,x,d,[(.28,.03),(.32,.1),(.41,.125),(.5,.1),(.54,.03)],'Hecke',9)
b.draw('Lorbeer im Hof',0,0,0)
tricolour('Fahne am Schloss',-2.5,1.4,1.62,.72,['f5c842','cf3b33','f5c842','cf3b33','f5c842'],pi+.25)
b = city_parts()
b.vertical(-2.5,1.4,-.05,1.7,.022,'Kalkweiß',.014,n=6)
lathe(b,-2.5,1.4,[(1.68,.013),(1.715,.03),(1.75,.01)],'Blattgold',6)
b.draw('Fahnenmast',0,0,0)

for (u,v,z),(a,c,e),p,r in (                # floodlights: the palace, then the church
        ((-1.5,-3.6,.12),(-1.2,0.,1.5),42.,.5),((1.5,-3.6,.12),(1.2,0.,1.5),42.,.5),((-3.5,-5.6,.12),(-3.4,-4.2,1.3),24.,.4),((3.4,-6.7,.12),(3.4,-5.4,1.1),22.,.4),
        ((-5.9,-1.,.12),(-5.1,1.4,3.4),62.,.5),((-4.7,-1.6,.12),(-5.0,1.4,4.4),40.,.4)):
    x, d, _ = schloss.at((u,v,0.))
    q, w, _ = schloss.at((a,c,0.))
    licht('Schlossbeleuchtung',x,d,z,p,r,'ffd9a0',(q,w,e),NACHTS)
for (u,v,z),(a,c,e),p,r in (((-3.1,-2.6,.12),(-2.3,-.6,2.6),58.,.5),((-1.,-2.9,.12),(-.6,-1.1,1.3),40.,.5),((1.6,-2.9,.12),(1.4,-1.1,1.4),40.,.5),((-2.2,-3.,.12),
                            (-2.2,-.6,4.6),44.,.3)):
    x, d, _ = kirche.at((u,v,0.))
    q, w, _ = kirche.at((a,c,0.))
    licht('Kirchenbeleuchtung',x,d,z,p,r,'ffcf90',(q,w,e),NACHTS)
licht('Teehaus',TEEHAUS[0]-.6,TEEHAUS[1]-1.5,.5,16.,.12)
print('LICHTER',anzahl[0],flush=True)


# --- Planting -------------------------------------------------------------------------------------------------

group('40  •  Bäume')
TOENE = ('35552d','4a6f35','62893d','80a549','9cbb56','b8cf69',            # 0-5 oak, lime, chestnut
         '4f7c34','6fa03f','8fb94c','aecb5e',                               # 6-9 beech in fresh leaf
         '48282d','673239','86434a','a35d57',                               # 10-13 copper beech
         '274632','33573b','456b46','5b7f50',                               # 14-17 yew and spruce
         '7c9a45','98b252','b6c868',                                       # 18-20 willow
         'fbf1e6','f2cdd0',                                                 # 21-22 chestnut candles
         '6f8f4a','8fa95a','b7bf62','f3cf3f','8a5f3c')                      # 23-27 reeds, irises, bulrush
laub = [foliage('Laub '+h,h) for h in TOENE]
KERN = len(laub)
laub += [foliage('Laubkern '+h,h,(dark,(6.,6.,6.),.08)) for h,dark in (('3f6330','1f361b'),('4d7434','294420'),('54303a','331b20'),('2c4a34','162a1d'),
                                                            ('6f8b42','43592a'))]
krone = Batch(laub)
stamm = city_parts()
surface('Birkenrinde','ece6da',.7,texture=('6d675f',(3.,3.,14.),.004))

FREI = []                                 # outlines in the frame that a crown standing nearer must not reach


def schuetzen(tiefe, *punkte):
    FREI.append((tiefe,[lens.see(*p) for p in punkte]))


def kappe(x, d, r):
    """The level a crown of radius r may reach here before it hides the palace, the church, the bridge or the tea house."""
    k, hoch = lens.scale(d), 99.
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


ARTEN = dict(eiche=((0,1,1,2,2,3,3,4),0,.52), linde=((1,1,2,2,3,3,4),0,.44), buche=((6,6,7,7,7,8,8,9),1,.47), blut=((10,11,11,12,12,13),2,.48),
             kastanie=((1,1,2,2,3,3),0,.47), eibe=((14,14,15,15,16),3,.42), birke=((2,3,3,4,4,5),4,.32))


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
    fuss = z+(.3 if art == 'birke' else .2)*h
    rinde, dick = ('Birkenrinde',.022) if art == 'birke' else ('Bark',.032)
    stamm.tube((x,d,z-.15),(x+.02*h,d,z+.42*h),dick*h,rinde,.7*dick*h,6)
    if art == 'birke':
        stamm.tube((x+.02*h,d,z+.42*h),(x-.01*h,d,z+.9*h),.015*h,rinde,.005*h,5)
    for j in range(4 if n > 600 else 0):
        a = j*tau/4+look.uniform(0,1.2)
        stamm.tube((x+.01*h,d,z+.26*h),(x+.5*r*cos(a),d+.5*r*sin(a),z+look.uniform(.46,.6)*h),.5*dick*h,rinde,.007*h,5)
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
                krone.face([xyz(p.x+.3*g*cos(t),p.y+.3*g*sin(t),p.z),xyz(p.x+.3*g*cos(t+2.1),p.y+.3*g*sin(t+2.1),p.z),xyz(p.x,p.y,p.z+1.5*g)],21 if j%4 else 22)
    span.finish()
    return True


def trauerweide(x, d, h, *, zweige=150):
    """An old weeping willow by the water."""
    look, z = Random(round(x*97)+round(d*31)), boden(x,d)
    r = .52*h
    span = TreeSpan(x,d,z,krone)
    stamm.tube((x,d,z-.2),(x-.06*h,d,z+.4*h),.045*h,'Bark',.03*h,7)
    for j in range(6):
        a = j*tau/6+look.uniform(0,.8)
        stamm.tube((x-.05*h,d,z+.34*h),(x+.5*r*cos(a),d+.5*r*sin(a),z+look.uniform(.68,.84)*h),.02*h,'Bark',.008*h,5)
    for a,c,e,q in ((0.,0.,.76,.62),(.4,.1,.7,.44),(-.42,.05,.7,.44),(.1,-.4,.66,.42),(-.05,.42,.7,.42)):
        knolle(krone,x+a*r,d+c*r,z+e*h,q*r*.92,.2*h,KERN+4,look,7)
    for j in range(zweige):
        a, q = 2.39996*j, sqrt((j+.5)/zweige)
        hoch = z+h*(1.-.3*q*q)*look.uniform(.94,1.02)
        p = Vector((x+.94*q*r*cos(a),d+.94*q*r*sin(a),hoch))
        aussen = Vector((cos(a),sin(a),0.))
        lang, m = (.16+.52*q)*h*look.uniform(.7,1.1), 3+round(4*q)
        quer = Vector((-aussen.y,aussen.x,0.)).lerp(aussen,look.uniform(0.,.5)).normalized()
        for k in range(m):
            fall = Vector((aussen.x*.22*(1-k/m),aussen.y*.22*(1-k/m),-1.)).normalized()
            l = .62*lang/m
            m0 = p+fall*l*.8
            if m0.z > z+.1:
                blatt(m0,fall,quer,l,(20,19,19,18,19,18,18)[k] if look.random() < .75 else 3,.34 if k else .5)
            p = p+fall*lang/m+quer*look.uniform(-.02,.02)*h
    span.finish()


def fichte(x, d, h, *, ton=14, lagen=11, breit=.23):
    """A conifer: drooping tiers round a dark cone."""
    look, z = Random(round(x*53)+round(d*17)), boden(x,d)
    h = min(h,kappe(x,d,breit*h)-z)
    if h < 1.6:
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


schuetzen(-.6,*[(x,wall(x)-.7,.0) for x in (-2.2,8.9)])                                 # the palace
schuetzen(3.,(-7.8,4.,.25),(-5.6,4.,.25))                                               # the Powder Tower
schuetzen(10.,(-9.4,11.9,.75),(-2.6,11.9,.75))                                          # the church
schuetzen(-6.8,(-2.6,-9.9,WASSER),(3.,-7.4,WASSER),(8.,-10.,WASSER))                    # the far shore of the pond
schuetzen(-21.,(4.,-22.6,.1),(6.6,-22.6,.1))                                            # the tea house
schuetzen(-26.,(-3.4,-26.8,WASSER),(3.6,-25.8,WASSER))                                  # the bridge
schuetzen(-41.5,(-5.5,-41.5,WASSER),(5.2,-39.,WASSER))                                  # the near shore
schuetzen(3.,*[(x,wall(x)+1.5,.75) for x in (-29.,-11.)])                               # the houses beyond the street
schuetzen(-3.,*[(x,wall(x)+1.4,.6) for x in (12.5,24.)])
schuetzen(-9.6,(15.9,-9.4,.7),(20.6,-9.4,.7))                                           # the Augusteum

zahl = 0
for x,d,h,art,n in (
        # left, from the back to the front
        (-10.6,-3.2,3.3,'linde',900),(-8.9,-7.6,3.4,'buche',1000),(-11.6,-8.8,3.9,'eiche',1100),(-9.4,-13.4,3.6,'blut',1200),(-13.4,-16.,4.1,'eiche',1100),
        (-8.9,-19.4,3.9,'kastanie',1500),(-12.6,-24.,4.2,'buche',1200),(-9.2,-28.8,4.3,'eiche',1700),(-14.4,-31.,4.4,'linde',1200),
        (-8.9,-37.,4.3,'blut',2300),(-13.6,-41.4,4.6,'buche',1700),(-10.6,-50.6,4.4,'eiche',2600),(-16.4,-56.,4.4,'buche',1500),
        # right
        (10.4,-9.8,3.3,'linde',900),(12.8,-12.4,3.7,'eiche',1000),(12.2,-18.6,4.1,'blut',1200),(9.7,-25.,4.,'buche',1400),(13.4,-26.6,4.3,'eiche',1200),
        (10.8,-32.,4.5,'kastanie',1700),(14.6,-36.4,4.4,'eiche',1300),(11.2,-46.4,4.7,'eiche',2600),(14.8,-51.,4.5,'blut',1700),
        # birches in the bend of the path
        (-5.7,-31.4,2.9,'birke',620),(-6.5,-30.5,3.2,'birke',620),(-6.2,-32.6,2.5,'birke',620),(8.6,-6.6,2.2,'birke',520),(9.2,-5.9,2.4,'birke',520)):
    zahl += baum(x,d,h,art,n)
trauerweide(7.7,-37.6,3.6)
trauerweide(-6.1,-12.6,2.7,zweige=110)
for x,d,h in ((-15.2,-11.6,5.),(-17.4,-20.2,5.6),(-11.4,-35.4,5.4),(17.2,-16.4,5.),(15.8,-31.4,5.8),(-19.,-44.,6.),(18.4,-41.4,5.8),(12.2,-22.6,4.8),(-13.6,-6.2,4.4)):
    fichte(x,d,h,ton=14 if x < 0 else 15)

# Woods and single trees farther out.
streu = Random(77)
steht = [(-15.2,-11.6),(-17.4,-20.2),(-11.4,-35.4),(17.2,-16.4),(15.8,-31.4),(-19.,-44.),(18.4,-41.4),(12.2,-22.6),(-13.6,-6.2)]
for _ in range(9000):
    d = streu.uniform(-63.,-3.)
    x = streu.uniform(-1.,1.)*(lens.reach(d)+.5)
    k = lens.scale(d)
    if abs(x)*k < 11.4 or ufer(x,d) > -1. or am_weg(x,d) < .9 or d > wall(x)-2.3 or abstand(ELISABETH,x,d) < 1.5 or x > np.interp(d,[-44.,-3.],[25.,11.]):
        continue
    if sin(.33*x+.21*d+1.)*sin(.17*x-.29*d) < -.12:
        continue                          # open meadows
    if any(hypot(x-a,d-c) < 2.7 for a,c in steht):
        continue
    steht.append((x,d))
    h = streu.uniform(3.,4.5)
    zahl += baum(x,d,h,streu.choice(('eiche','eiche','buche','linde','linde','kastanie','blut','eibe','birke')),540 if d < -24 else 380)
# Limes along the streets and on the square, trees round the Powder Tower and behind Elisabethstrasse.
for x,d,h,art in ((-8.8,5.9,1.7,'linde'),(-9.3,8.6,1.5,'linde'),(-10.5,4.4,1.8,'linde'),(-11.2,7.4,1.7,'kastanie'),(-12.1,10.4,1.5,'linde'),
                  (-17.9,6.6,1.6,'linde'),(-20.4,7.4,1.7,'linde'),(-23.,8.4,1.7,'eiche'),
                  (-13.,8.2,1.7,'linde'),(-18.4,12.2,1.6,'linde'),(-21.8,12.,1.7,'buche'),(-5.1,3.6,1.3,'linde'),(-7.9,2.7,1.4,'linde'),(-4.9,8.9,1.05,'linde'),
                  (-6.9,8.8,1.1,'linde'),(-8.4,9.6,1.1,'linde'),
                  (9.4,2.6,1.6,'linde'),(9.2,5.4,1.5,'linde'),(9.,8.,1.3,'linde'),(11.2,8.4,.95,'linde'),(13.2,8.9,.85,'linde'),(15.4,9.1,.85,'linde'),
                  (12.4,1.6,1.7,'kastanie'),(17.7,4.8,1.5,'linde'),(18.6,-.9,1.7,'linde'),(21.,3.8,1.6,'linde'),
                  (16.,7.8,1.3,'linde'),(17.4,9.4,1.,'linde'),(21.,10.,1.2,'buche'),(23.4,9.4,1.5,'linde'),(22.6,-7.4,2.6,'eiche'),(21.4,-11.6,3.,'linde'),
                  (24.,-13.,3.2,'buche'),(20.4,-16.,3.4,'eiche'),(23.6,-19.6,3.4,'linde')):
    zahl += baum(x,d,h,art,300 if h < 2. else 560,z=0. if d > -4 else None)
print('BÄUME',zahl,'Blätter',len(krone.fs),flush=True)


def schilf(x, d, h, look, n=16):
    """Reeds, with a few bulrushes and yellow irises between them."""
    z = WASSER-.04
    for j in range(n):
        a, q = look.uniform(0,tau), .2*sqrt(look.random())
        u, v = x+q*cos(a), d+q*sin(a)
        hh, lehn, b0 = h*look.uniform(.6,1.1), look.uniform(.02,.14), look.uniform(0,tau)
        w = Vector((cos(b0),sin(b0),0.))*.017
        fuss, spitze = Vector((u,v,z)), Vector((u+lehn*cos(a),v+lehn*sin(a),z+hh))
        krone.face([xyz(*(fuss-w)),xyz(*(fuss+w)),xyz(*spitze)],look.choice((23,23,24,24,25)))
        if j%5 == 0:
            if look.random() < .5:        # a bulrush
                e = spitze+Vector((0.,0.,.02))
                krone.face([xyz(e.x-.011,e.y,e.z-.11),xyz(e.x+.011,e.y,e.z-.11),xyz(e.x+.011,e.y,e.z),xyz(e.x-.011,e.y,e.z)],27)
            else:                         # an iris
                e = fuss.lerp(spitze,.86)
                for k in range(3):
                    t = k*tau/3+b0
                    krone.face([xyz(e.x,e.y,e.z),xyz(e.x+.045*cos(t-.4),e.y+.045*sin(t-.4),e.z+.022),xyz(e.x+.045*cos(t+.4),e.y+.045*sin(t+.4),e.z+.022)],26)


look = Random(5)
anz = 0
for i,(x,d) in enumerate(TEICH):
    if sin(.42*i+.9)+.6*sin(1.13*i) < .35 or hypot(x+1.3,d+41.) < 1.5 or abs(d+25.9) < 1.:
        continue
    a, c = TEICH[(i+1)%len(TEICH)][0]-x, TEICH[(i+1)%len(TEICH)][1]-d
    l = hypot(a,c) or 1.
    span = TreeSpan(x,d,WASSER,krone)
    for t in (.0,.33,.66):
        o = look.uniform(-.02,.2)
        px, pd = x+a*t, d+c*t
        s = 1 if ufer(px-c/l*.1,pd+a/l*.1) > ufer(px+c/l*.1,pd-a/l*.1) else -1
        schilf(px-s*c/l*o,pd+s*a/l*o,look.uniform(.26,.5),look,13)
        anz += 1
    span.finish()
print('SCHILF',anz,flush=True)


# --- Rhododendrons --------------------------------------------------------------------------------------------

BLUETEN = dict(rosa=('fbc6da','f08bb5','de5c98','b93c77'), lila=('d3bcf0','ab87de','8a63c8','64429f'), weiss=('fffcf8','fbeef1','f3d6e0','d9b7c6'),
               rot=('f4848a','e04c5b','bf2c46','8f1d33'), azalee=('ffe08a','fdbd4e','f59240','d96e2e'))
gruen = ['203a26','2c5034','3d693c','55834a']
busch = [foliage('Rhododendron '+h,h) for h in gruen]
BASIS = {}
for art,toene in BLUETEN.items():
    BASIS[art] = len(busch)
    busch += [foliage('Blüte '+h,h) for h in toene]
KB_ = len(busch)
busch.append(foliage('Rhododendron Kern','294628',('14241a',(8.,8.,8.),.06)))
bluehend = Batch(busch)


BLICK = Vector((0.,-cos(radians(15.6)),sin(radians(15.6))))     # from the garden towards the camera


def verdeckt(p, nachbarn):
    """Does a neighbouring bush hide this point from the viewer?"""
    for x,d,z,a,b in nachbarn:
        q = Vector(((p.x-x)/a,(p.y-d)/a,(p.z-z)/b))
        v = Vector((0.,BLICK.y/a,BLICK.z/b))
        c = q.length_squared-1
        if c < 0:
            return True
        k = q.dot(v)
        if k < 0 and k*k > c*v.length_squared:
            return True
    return False


def rhododendron(x, d, r, h, art, *, look, voll=.7, truss=.047, dicht=1.):
    """An old bush, dense down to the lawn, with round trusses of flowers in drifts between dark leaves."""
    z = boden(x,d)-.05
    nachbarn = [(a,c,boden(a,c)+.36*g,.76*q,.4*g) for a,c,q,g in ((t[0],t[1],t[2],t[3]) for t in buesche)
                if c < d+.3 and hypot(a-x,c-d) < r+q+3.6 and abs(a-x) < r+q and (a,c) != (x,d)]
    span = TreeSpan(x,d,z,bluehend)
    lappen = [(look.uniform(-.12,.12),look.uniform(-.12,.12),.44,.66,.56)]
    m = max(4,round(4.6*r+2.2))
    a0 = look.uniform(0,tau)
    for j in range(m):
        a = a0+tau*j/m+look.uniform(-.35,.35)
        w = look.uniform(.4,.66)
        lappen.append((w*cos(a),w*sin(a),look.uniform(.2,.5),look.uniform(.34,.5),look.uniform(.28,.44)))
    basis = BASIS[art]
    p0, p1, p2 = (look.uniform(0,tau) for _ in range(3))
    f0 = 3.2/max(.5,r)
    for a,c,e,q,s in lappen:
        cx, cd, cz = x+a*r, d+c*r, z+e*h
        knolle(bluehend,cx,cd,cz,q*r*.88,s*h*.92,KB_,look,7)
        flaeche = tau*(q*r)*(.55*q*r+.45*s*h)*1.5
        m = max(12,round(dicht*flaeche/(truss*truss*4.1)))
        turn, streu_ = look.uniform(0,tau), 1.3/sqrt(m)
        for j in range(m):
            v = 1-1.4*(j+.5)/m
            f, t = sqrt(1-v*v), turn+2.39996*j
            o = Vector((f*cos(t)+look.uniform(-1,1)*streu_,f*sin(t)+look.uniform(-1,1)*streu_,v+look.uniform(-1,1)*streu_)).normalized()
            if o.y > .3 and look.random() < .72:
                continue                  # the back needs few flowers
            beule = 1+.07*sin(5.*o.x+p0)*sin(6.*o.z+p1)+look.uniform(-.03,.03)
            p = Vector((cx+o.x*q*r*beule,cd+o.y*q*r*beule,cz+o.z*s*h*beule))
            if p.z < z+.03 or any(((p.x-x-a2*r)/(q2*r))**2+((p.y-d-c2*r)/(q2*r))**2+((p.z-z-e2*h)/(s2*h))**2 < .82 for a2,c2,e2,q2,s2 in lappen if (a2,c2) != (a,c)):
                continue                  # inside a neighbouring lobe
            if verdeckt(p,nachbarn):
                continue
            seite = Vector((-o.y,o.x,0.)).normalized() if abs(o.z) < .99 else Vector((1.,0.,0.))
            quer = o.cross(seite)
            drift = sin(f0*p.x+p0)*sin(f0*p.y+1.4*f0*p.z+p1)+.5*sin(2.3*f0*p.z-1.7*f0*p.x+p2)
            hoch = (p.z-z)/h
            if look.random() < voll+.34*drift+.16*(hoch-.5):
                k, w0 = truss*look.uniform(.72,1.28), look.uniform(0,tau)
                ton = min(3,max(0,int(2.35-2.1*hoch+look.uniform(-.8,.8)-.5*max(0.,o.z))))
                ecken = [p+o*.3*k+(seite*cos(w0+i*tau/4)+quer*sin(w0+i*tau/4))*k for i in range(4)]
                spitze = p+o*1.05*k
                for i in range(4):
                    bluehend.face([xyz(*ecken[i]),xyz(*ecken[(i+1)%4]),xyz(*spitze)],basis+min(3,ton+(i == 0)))
            else:
                l = truss*look.uniform(1.5,2.3)
                for i in range(2):
                    w0 = turn+j+i*2.4
                    along = (seite*cos(w0)+quer*sin(w0)+o*.55).normalized()
                    wide = o.cross(along).normalized()
                    i = min(3,max(0,int(.7+1.9*hoch+look.uniform(-.8,1.))))
                    bluehend.face([xyz(*w) for w in (p-along*.2*l,p+along*.45*l+wide*.28*l,p+along*l+o*.02,p+along*.45*l-wide*.28*l)],i)
    span.finish()


def setzen(x, d, r, h, art, dicht=1.):
    """Give a bush its place. They are built together at the end, without the flowers that others hide."""
    h = min(h,kappe(x,d,r)-boden(x,d)+.05)
    if h >= .26:
        buesche.append((x,d,r,h,art,dicht))


look = Random(1914)
GRUPPEN = ('rosa','lila','weiss','rot','rosa','lila','azalee','rosa','weiss','rot','lila')
buesche = []


def beet(punkte, r0, r1, start, *, breite=0., schritt=.9, eng=.5, je=3, dicht=1.):
    """A border of bushes along a line, in drifts of one colour."""
    linie = kurve(punkte,schritt)
    for i,(x,d) in enumerate(linie):
        art = GRUPPEN[(start+i//je+(look.random() < .16))%len(GRUPPEN)]
        r = look.uniform(r0,r1)*(.62 if art == 'azalee' else 1.)
        x, d = x+look.uniform(-.3,.3)-breite*look.random(), d+look.uniform(-.4,.4)
        if ufer(x,d) > -.2-.5*r or am_weg(x,d) < .55*r or any(hypot(x-a,d-c) < eng*(r+q) for a,c,q,*_ in buesche):
            continue
        setzen(x,d,r,r*look.uniform(.72,1.12),art,dicht)


BANK = [(-11.6,-49.6),(-9.,-47.7),(-5.4,-46.4),(-2.2,-45.7),(.6,-45.8),(2.5,-46.8),(2.9,-48.4),(1.2,-49.8),(.9,-51.4),(2.6,-52.8),(3.,-55.),(1.6,-57.6),
    (1.9,-62.5),(-12.,-62.5)]
DRIFTS = ((-9.6,-48.6,'lila'),(-6.6,-47.4,'rosa'),(-3.6,-46.6,'weiss'),(-1.,-46.4,'rot'),(1.6,-46.9,'lila'),(-8.6,-51.4,'rot'),(-5.4,-49.8,'lila'),
          (-2.4,-49.2,'rosa'),(.4,-49.,'azalee'),(1.9,-48.2,'weiss'),
          (-6.6,-53.4,'weiss'),(-3.4,-52.2,'rot'),(-.6,-52.2,'lila'),(1.9,-53.6,'rosa'),(-9.4,-55.4,'rosa'),(-4.4,-55.6,'lila'),(-1.2,-55.4,'weiss'),
          (1.2,-57.4,'rot'),(-7.4,-58.6,'azalee'),(-3.,-59.4,'rosa'),(.4,-60.6,'lila'))


def innerhalb(umriss, x, d):
    return sum(((b0 > d) != (b1 > d)) and x < a0+(d-b0)*(a1-a0)/(b1-b0) for (a0,b0),(a1,b1) in zip(umriss,umriss[1:]+umriss[:1]))%2 == 1


for _ in range(2400):                     # the bank in the foreground: old bushes grown into each other, taller towards the viewer
    x, d = look.uniform(-12.,3.2), look.uniform(-62.5,-45.6)
    if not innerhalb(BANK,x,d):
        continue
    nah = min(1.,(-45.6-d)/9.)
    r = look.uniform(.52+.3*nah,.86+.5*nah)
    if am_weg(x,d) < .5*r or any(hypot(x-a,d-c) < .56*(r+q) for a,c,q,*_ in buesche):
        continue
    art = min(DRIFTS,key=lambda t: hypot(t[0]-x,1.3*(t[1]-d)))[2] if look.random() < .9 else look.choice(GRUPPEN)
    setzen(x,d,r*(.8 if art == 'azalee' else 1.),r*look.uniform(.7,1.1),art,1. if d > -54. else .62)
beet([(6.3,-52.6),(8.,-49.4),(9.4,-46.2),(10.6,-44.)],.75,1.3,7)
beet([(7.2,-56.8),(9.8,-54.),(12.4,-51.4)],1.,1.45,3,dicht=.8)
beet([(-7.9,-35.6),(-6.9,-33.6),(-5.4,-29.6)],.55,.95,1)                                                # round the bridge
beet([(-4.6,-22.8),(-5.2,-19.4),(-5.5,-16.)],.45,.85,8)
beet([(3.4,-20.),(5.,-18.6),(7.,-17.2),(8.4,-15.2),(8.9,-13.4)],.45,.85,5)
beet([(4.1,-27.4),(5.6,-28.4),(6.6,-30.6)],.45,.8,9)
beet([(-8.4,-7.6),(-7.4,-5.6),(-6.2,-3.9),(-5.2,-2.4),(-4.3,-1.9)],.45,.85,0,schritt=.75,eng=.46)                                         # in front of the palace
beet([(3.5,-3.5),(4.8,-3.9),(6.4,-4.2),(8.,-4.7),(9.4,-5.4),(10.4,-6.8)],.42,.74,3,schritt=.6,eng=.44)
beet([(-.3,-3.1),(-1.4,-2.9)],.36,.5,6,schritt=.6)
beet([(5.6,-6.7),(7.2,-7.4),(8.3,-8.6)],.36,.6,7,schritt=.6,eng=.44)
beet([(-12.6,-35.4),(-13.4,-32.6),(-16.4,-29.4),(-17.4,-24.)],.7,1.15,2,dicht=.5)                         # farther out
beet([(13.6,-41.6),(15.6,-43.4),(17.8,-45.)],.8,1.25,5,dicht=.5)
beet([(-14.4,-44.4),(-16.4,-46.4),(-19.,-47.6)],.9,1.3,6,dicht=.5)
beet([(15.4,-19.4),(15.6,-23.),(15.4,-27.4)],.7,1.1,1,dicht=.5)
beet([(-13.4,-11.8),(-15.6,-12.4),(-18.,-14.)],.6,1.,3,dicht=.5)
beet([(-12.4,-1.4),(-15.,-.6),(-18.,.4)],.5,.8,4,dicht=.5)
beet([(12.6,-7.),(14.4,-8.8),(15.2,-11.)],.5,.85,8,dicht=.5)
for x,d,r,h,art,dicht in buesche:
    rhododendron(x,d,r,h,art,look=look,dicht=dicht)
print('RHODODENDREN',len(buesche),'Flächen',len(bluehend.fs),flush=True)
wiese_ = Batch([surface('Gänseblümchen','fbf7ea',.7),surface('Butterblume','f2cf4a',.7),surface('Blütenblatt rosa','eeb0cb',.7),surface('Blütenblatt lila','b79ae0',
    .7)])
look = Random(3)
for _ in range(120):
    x0, d0 = look.uniform(-9.5,9.5), look.uniform(-55.,-4.)
    if ufer(x0,d0) > -.6 or am_weg(x0,d0) < .3:
        continue
    m = look.choice((0,0,0,1))
    for _ in range(look.randint(5,16)):
        x, d, r = x0+look.gauss(0,.55), d0+look.gauss(0,.55), look.uniform(.016,.028)
        if ufer(x,d) < -.35 and am_weg(x,d) > .12 and hypot(x-ROSEN[0],d-ROSEN[1]) > 1.5 and hypot(x-TEEHAUS[0],
            d-TEEHAUS[1]) > 1.4 and d < wall(x)-1.8 and hypot(x-3.9,d+48.) > .7:
            a = look.uniform(0,tau)
            wiese_.face([xyz(x+r*cos(a+k*tau/5),d+r*sin(a+k*tau/5),boden(x+r*cos(a+k*tau/5),d+r*sin(a+k*tau/5))+.008) for k in range(5)],m)
for x0,d0,r0,h0,art,_ in buesche:
    if art not in ('rosa','lila') or abs(x0) > 12.:
        continue
    for _ in range(9):
        a, q, r = look.uniform(-pi,0.), r0*look.uniform(1.,1.35), look.uniform(.018,.03)
        x, d = x0+q*cos(a), d0+q*sin(a)
        if ufer(x,d) < -.35 and am_weg(x,d) > .1:
            wiese_.face([xyz(x+r*cos(t+a),d+.7*r*sin(t+a),boden(x,d)+.009) for t in (0.,2.1,4.2)],2 if art == 'rosa' else 3)
wiese_.flush('Ground cover • Wiesenblumen')
krone.flush('Crown clusters • Schlossgarten')['breeze'] = .36
bluehend.flush('Crown clusters • Rhododendren')['breeze'] = .2
stamm.draw('Stämme',0,0,0)
