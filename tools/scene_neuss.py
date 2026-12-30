"""Neuss. The Minster of St Quirinus at the end of the market square, on the Sunday of the marksmen's festival.

The viewer looks down on the market from the west-south-west, towards the east-north-east, bearing 65 degrees: x points to 155, d to 65.
We see the west front with the great tower and, on the right, the south side with the southern apse. From left to right follow the
cable-stayed bridge of Düsseldorf (58 degrees), the minster (65), the railway bridge over the Rhine (67), the first harbour basin (74) and
the Obertor (111). The horizon is squeezed: sixty degrees fill the picture.

Moved or composed: the Rhine tower (66 degrees) stands left of the church instead of behind it, the railway bridge to the right of it and
the Obertor at the right edge, its two towers turned to the viewer. The market square with its houses, stalls and tram, the order and
the uniforms of the parade, the cranes, silos and ships and the skyline beyond the river are free.

One unit is 4.1 m at the minster and a little under 2 m beside the viewer: see mass().
"""
from math import atan2, cos, exp, floor, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

neigung, ziel = 16., 4.2
kipp = radians(neigung)
aim_camera(xyz(0.,-focus*cos(kipp),ziel+focus*sin(kipp)),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from city_plots import Plots
from civic import lathe, polygon, rings, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

plots, los, lens = Plots(), Random(1209), bd.Lens()
sommer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','e8c84f','4f8fa8','f4f1e6','d9d2c0')
haut = ('d9a57c','c1845a','ebbb98','d9a57c','8a5a3c')


def mass(d):
    """Model metres for one real metre. The market shrinks towards the minster like the scenery of a stage."""
    return .222*exp(-.024*min(d,18.))


# --- Materials ----------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Putz weiß','f5efe1','ded3be'), ('Putz creme','f2e0ba','d8c092'), ('Putz gelb','efc870','d2a54a'), ('Putz rosa','e8ae9c','c88b7c'),
        ('Putz mint','bdd1b8','99b095'), ('Putz blau','b2c6d5','8fa6b7'), ('Putz grau','cdcac2','a9a59b'), ('Putz ocker','dfa966','ba8b4e'),
        ('Putz lachs','ecc3a6','cc9f83'), ('Stuck','f7f0e0','dccfb7'), ('Haustein','e2d5b9','c0b08f'), ('Sockelstein','a79d8f','7f766a'),
        ('Holz','8a6442','614430'), ('Holz hell','c09a69','967449')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Tuff','dfcb9b','b39c6c'), ('Tuff hell','f2e6c4','d2be92'), ('Tuff tief','a08a62','7a6748'), ('Torstein','a08e76','6f6250'), ('Torstein hell','c6b799','9a8c70')):
    surface(name,tone,.8,texture=(shade,(1.5,1.7,2.4),.016))
city_bond(material('Tuff'),course=.115)
city_bond(material('Torstein'),course=.15)
for name,tone,shade in (('Ziegel','a4523c','7a392a'), ('Ziegel dunkel','8b4636','653027'), ('Ziegel hell','b96a4c','8f4b36')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.1,2.3,2.6),.012)),course=.09)
for name,tone,shade in (('Pfanne rot','b85a3b','85402c'), ('Pfanne alt','a45f49','744030'), ('Pfanne braun','85493a','5c3128'), ('Pfanne grau','686a70','484a50'),
                        ('Pfanne dunkel','575559','3b393d')):
    city_pantiles(name,tone,shade,rib=.17,course=.12)
city_bond(surface('Schiefer','6d757f',.62,texture=('4b525b',(1.2,1.4,2.1),.016)),course=.11)
surface('Kupfergrün','6fae96',.5,.12,('4c8873',(3.1,3.3,1.4),.012))
surface('Kupfer hell','9cccb6',.5,.12,('74aa93',(3.1,3.3,1.4),.012))
for name,tone in (('Gold','efbd55'), ('Messing','f0c65a')):
    surface(name,tone,.26,.75)
surface('Eisen','30363c',.45,.35)
surface('Schall','453f3a',.85)
surface('Tuch','fbf5e8',.78)
surface('Gummi','2b2c2f',.8)
surface('Schwarz','26272d',.72)
surface('Hosenweiß','f6f2e8',.8)
surface('Jägergrün','3f7a4c',.8)
surface('Neusser Rot','c93a30',.76)
surface('Zink','8d979d',.45,.3)


def leuchtend(name, tone, scheibe, **kraft):
    """Glass that glows by itself, with a strength for each time of day."""
    bs = surface(name,scheibe,.26,.2).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft[phase],frame)


leuchtend('Münsterglas','ffb765','3a3f4a',night=2.1,dusk=1.5,dawn=.3,day=.01,evening=.12)
leuchtend('Leuchte','ffdc9c','ffe9bd',night=5.6,dusk=5.4,dawn=3.,day=.35,evening=3.6)
leuchtend('Budenlicht','ffcf80','ffe2ae',night=4.6,dusk=4.2,dawn=.6,day=.1,evening=1.3)
scheiben = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
laden_glas = ('honey','amber','cool','honey','smoke','honey')


# --- Tools --------------------------------------------------------------------------------------------------------------------

class Lage(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from it, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.winkel = turn+(into.winkel if isinstance(into,Lage) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Lage) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def seiten(q, w, l, grenze=-.12):
    """The walls of a body of w x l that show now or on the last tab: number, frame on the wall, length."""
    blick = q.punkt(0.,0.)[0]/focus
    for k in range(4):
        a = q.winkel+k*pi/2
        if cos(a)-blick*sin(a) > grenze:
            f = Lage(q,0.,0.,0.,k*pi/2)
            yield k, Lage(f,0.,-(w if k%2 else l)/2), l if k%2 else w


def glatt(punkte, n=8):
    """A smooth curve through points of any dimension, as an array."""
    p, t = np.array([punkte[0],*punkte,punkte[-1]],float), np.linspace(0.,1.,n,endpoint=False)[:,None]
    return np.concatenate([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p,p[1:],p[2:],p[3:])]+[p[-1:]])


def feld(f, u0, u1, z0, z1, y, m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m):
    """A flat strip of width w from a to b, both (u, z), in the plane v = y."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def bogen(w, h, spitz=False, n=4):
    """Outline of an opening from its right foot over the arch to the left one."""
    if spitz:
        rechts = [(w*cos(pi/3*i/n)-w/2,h-.866*w+w*sin(pi/3*i/n)) for i in range(n+1)]
        return [(w/2,0.),*rechts,*((-u,z) for u,z in rechts[-2::-1]),(-w/2,0.)]
    return [(w/2,0.),*((w/2*cos(pi*i/(2*n)),h-w/2+w/2*sin(pi*i/(2*n))) for i in range(2*n+1)),(-w/2,0.)]


def öffnung(f, u, y, z, w, h, glas, m=None, *, rand=.05, vor=.045, spitz=False, n=4, bank=True):
    """An arched opening or a blind arch with its moulding and sill."""
    innen, außen = bogen(w,h,spitz,n), bogen(w+2*rand,h+rand,spitz,n)
    f.face([(u+a,y-.01,z+b) for a,b in innen],glas)
    if not m:
        return
    for a,b,A,B in zip(innen,innen[1:],außen,außen[1:]):
        i, j, I, J = ((u+s,z+t) for s,t in (a,b,A,B))
        v = y-vor
        f.face([(i[0],v,i[1]),(I[0],v,I[1]),(J[0],v,J[1]),(j[0],v,j[1])],m)
        f.face([(i[0],v,i[1]),(j[0],v,j[1]),(j[0],y,j[1]),(i[0],y,i[1])],m)
        f.face([(I[0],v,I[1]),(I[0],y,I[1]),(J[0],y,J[1]),(J[0],v,J[1])],m)
    if bank:
        f.block(u,y-vor*.6,z-.02,w+2*rand+.04,vor*1.4,.04,m)


def zwilling(f, u, y, z, w, h, m, glas='Schall'):
    """Two small arches under a blind one, a colonnette between them."""
    öffnung(f,u,y,z-.02,w,h+.18,'Tuff tief',m,rand=.04,vor=.05,n=3)
    for s in (-1,1):
        f.face([(u+s*.25*w+a,y-.02,z+b) for a,b in bogen(.38*w,h,n=2)],glas)
    f.vertical(u,y-.035,z,z+h-.16*w,.024,m,n=5)


def bogenfries(f, u0, u1, z, y, m, t=.16, h=.12):
    """The small arches of a corbel table, as teeth."""
    n = max(2,round((u1-u0)/t))
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,y-.03,z,.52*(u1-u0)/n,.06,h,m)


def zwerggalerie(f, u0, u1, z, h, y, m, t=.24):
    """A dwarf gallery: dark arches behind a row of colonnettes."""
    n = max(2,round((u1-u0)/t))
    t = (u1-u0)/n
    for i in range(n):
        öffnung(f,u0+(i+.5)*t,y,z,.62*t,h,'Schall',m,rand=.15*t,vor=.035,n=2,bank=False)


def dach(q, w, l, h, rise, m, wand=None, rand='Stuck', *, über=.1, ort=.07, walm=0., dick=.06):
    """A roof over w x l with its wall plate at h and its ridge along u. walm is the share of the gable that is hipped."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, first = a+ort, b+über, h-k*über, h+rise
    g, z = walm*b, h+(1-walm)*rise
    grat = max(.03,A-g)
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*g,z),(s*grat,0,first),(-s*grat,0,first),(-s*A,-s*g,z)] if walm else
               [(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,first),(-s*A,0,first)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],rand)
        if wand:
            q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,s*g,z),(s*a,-s*g,z)] if walm else [(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,first)],wand)
        if walm:
            q.face([(s*A,-s*g,z),(s*A,s*g,z),(s*grat,0,first)],m)
            q.face([(s*A,-s*g,z-dick),(s*A,s*g,z-dick),(s*A,s*g,z),(s*A,-s*g,z)],rand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,-t*s*g,z-dick),(s*A,-t*s*g,z),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rand)
    if not walm:
        q.block(0,0,first+.005,2*A,.09,.05,m)


def pult(q, u0, u1, v0, v1, z0, z1, m):
    """A lean-to roof that climbs from u0 to u1."""
    p = [(u0,v0,z0),(u0,v1,z0),(u1,v1,z1),(u1,v0,z1)]
    q.face(p if u0 > u1 else p[::-1],m)


# --- The ground ---------------------------------------------------------------------------------------------------------------

group('10  •  Markt')
STEIG = .4663                                                  # the tram street runs at 25 degrees across the picture, north to the left
LINKS, RECHTS = ((-8.9,-20.4),(-4.7,-8.6)), ((5.1,-9.8),(12.3,-29.2))                # the house fronts on both sides of the market
LINKS_VORN = (-17.2,-50.), (-10.8,-24.8)
PROMENADE = 4.2, 3.6                                           # right of this x the lawns of the harbour begin at this d


def straße(x):
    """Middle of the tram street."""
    return -27.2-STEIG*x


def boden():
    """One paved floor: setts between bands of granite on the market, asphalt between kerbs in the tram street."""
    g = bd._Graph(surface('Pflaster','cbb795',.86,texture=('ab9675',(1.4,1.6,2.),.012)))
    ort = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position'])
    x = g.math('SUBTRACT',g.math('MULTIPLY',ort.outputs[0],C),g.math('MULTIPLY',ort.outputs[1],S))
    d = g.math('ADD',g.math('MULTIPLY',ort.outputs[0],S),g.math('MULTIPLY',ort.outputs[1],C))
    basis = g.bs.inputs['Base Color'].links[0].from_socket
    enge = g.math('EXPONENT',g.math('MULTIPLY',d,.024))
    tief, weit = g.math('DIVIDE',enge,.222*.024), g.math('DIVIDE',g.math('MULTIPLY',x,enge),.222)      # real metres along and across the market
    band = lambda wert,abstand,breit: g.math('LESS_THAN',g.math('FRACT',g.math('ADD',g.math('DIVIDE',wert,abstand),40.5)),breit/abstand)
    platten = g.math('MAXIMUM',band(tief,1.08,.12),band(g.math('ADD',weit,g.math('MULTIPLY',g.math('FLOOR',g.math('DIVIDE',tief,1.08)),.67)),1.35,.12))
    farbe = g.blend(g.math('MULTIPLY',platten,.2),basis,color('8d7a60'))
    farbe = g.blend(g.math('MULTIPLY',g.math('MAXIMUM',band(tief,5.4,.62),band(weit,5.4,.62)),.55),farbe,color('97856b'))
    farbe = g.blend(g.node('MapRange',g.noise(.5,3.),.4,.66,0.,.3).outputs[0],farbe,color('d9b494'))
    farbe = g.blend(g.node('MapRange',g.noise(9.,2.),.3,.7,0.,.26).outputs[0],farbe,color('8f7c62'))
    quer = g.math('ABSOLUTE',g.math('SUBTRACT',d,g.math('SUBTRACT',-27.2,g.math('MULTIPLY',x,STEIG))))
    farbe = g.blend(g.math('LESS_THAN',quer,1.84),farbe,color('ddd3c1'))
    farbe = g.blend(g.math('LESS_THAN',quer,1.72),farbe,g.blend(g.node('MapRange',g.noise(2.2,3.),.35,.65,0.,1.).outputs[0],color('8a847c'),color('9b948a')))
    g.set(g.bs.inputs['Base Color'],farbe)
    q = city_parts()
    xs, ds = [-36.,-30.,-24.,-18.,-12.,-6.,0.,PROMENADE[0],10.,16.,22.,29.,36.], [-66.+5.35*i for i in range(14)]+[8.4]
    ds[-2] = PROMENADE[1]
    for u0,u1 in zip(xs,xs[1:]):
        for v0,v1 in zip(ds,ds[1:]):
            if u0 < PROMENADE[0]-.1 or v1 < PROMENADE[1]+.1:
                q.face([(u0,v0,0.),(u1,v0,0.),(u1,v1,0.),(u0,v1,0.)],'Pflaster')
    q.draw('Road bed',0,0,0)


boden()


# --- The minster ---------------------------------------------------------------------------------------------------------------

group('11  •  Quirinus-Münster')
MÜNSTER, MD, MK = (-1.45,-3.2), radians(-28.), 1.1             # the middle of the west front, the turn of the axis and the scale


def fächer(f, u, y, z, r, m='Tuff hell', glas='Münsterglas'):
    """A fan-shaped window: five lobes that spread from a short foot."""
    def umriss(s):
        kreis = [(s*cos(a)*(.84+.16*cos(5*(a-pi/2))),s*sin(a)*(.84+.16*cos(5*(a-pi/2)))) for a in (radians(-14+208*i/20) for i in range(21))]
        return [(.2*s,-.44*s),*kreis,(-.2*s,-.44*s)]
    f.face([(u+a,y-.012,z+b) for a,b in umriss(r*1.34)],m)
    f.face([(u+a,y-.022,z+b) for a,b in umriss(r)],glas)


def rose(f, u, y, z, r, m='Tuff hell', glas='Münsterglas', n=12):
    ring = lambda s,v: [(u+s*cos(i*tau/n),v,z+s*sin(i*tau/n)) for i in range(n)]
    f.face(ring(r*1.3,y-.014),m)
    f.face(ring(r,y-.024),glas)
    for i in range(3):
        a = i*pi/3
        balken(f,(u-r*cos(a),z-r*sin(a)),(u+r*cos(a),z+r*sin(a)),.034,y-.03-.002*i,m)


def raute(f, u, y, z, b, h, m):
    """A lozenge in relief."""
    ecken = [(u,z-h/2),(u+b/2,z),(u,z+h/2),(u-b/2,z)]
    for i,(p,q) in enumerate(zip(ecken,ecken[1:]+ecken[:1])):
        balken(f,p,q,.05,y-.026-.002*(i%2),m)


def knauf(q, u, v, z, h, m='Gold', kreuz=False):
    """A ball and a rod on top of a roof, with a cross if asked."""
    q.vertical(u,v,z-.06,z+h,.02*h+.008,m,.012,n=4)
    lathe(q,u,v,[(z+.1*h,.02),(z+.2*h,.11*h),(z+.3*h,.02)],m,6)
    if kreuz:
        q.block(u,v,z+.74*h,.34*h,.03,.05*h,m)


def heiliger(q, z, h, m='Kupfer hell'):
    """St Quirinus in armour with the banner of nine balls and a shield."""
    q.vertical(0,0,z,z+.05*h,.2*h,m,n=8)
    for s in (-1,1):
        q.tube((s*.07*h,0,z+.04*h),(s*.05*h,0,z+.46*h),.055*h,m,.075*h,6)
    q.vertical(0,0,z+.36*h,z+.8*h,.11*h,m,.15*h,n=8)
    q.vertical(0,.03*h,z+.2*h,z+.78*h,.15*h,m,.1*h,n=7)          # his cloak
    lathe(q,0,0,[(z+.79*h,.05*h),(z+.84*h,.085*h),(z+.93*h,.08*h),(z+h,.02*h)],m,8)
    q.tube((.14*h,0,z+.72*h),(.27*h,-.08*h,z+.6*h),.045*h,m,n=5)
    q.tube((-.14*h,0,z+.72*h),(-.24*h,-.1*h,z+.5*h),.045*h,m,n=5)
    q.vertical(.29*h,-.09*h,z,z+1.32*h,.018*h,'Gold',n=5)
    q.face([(.29*h,-.09*h,z+1.28*h),(.29*h,-.09*h,z+.88*h),(.72*h,-.02*h,z+.94*h),(.6*h,-.05*h,z+1.1*h),(.76*h,-.02*h,z+1.24*h)],'Gold')
    q.face([(-.38*h,-.15*h,z+.62*h),(-.38*h,-.15*h,z+.36*h),(-.24*h,-.17*h,z+.22*h),(-.1*h,-.15*h,z+.36*h),(-.1*h,-.15*h,z+.62*h)],'Gold')


def konche(q, u, v, a, r, h, m, hell, blei, galerie=True):
    """An apse that looks along the angle a: two rows of blind arches, a dwarf gallery and half a cone for a roof."""
    n = 16
    lathe(q,u,v,[(0,r+.07),(.3,r+.07),(.34,r),(h,r)],m,n)
    lathe(q,u,v,[(1.62,r+.045),(1.7,r+.045)],hell,n)
    lathe(q,u,v,[(h-.86,r+.05),(h-.79,r+.05)],hell,n)
    lathe(q,u,v,[(h,r+.09),(h+.1,r+.12),(h+.14,r+.12)],hell,n)
    lathe(q,u,v,[(h+.14,r+.12),(h+1.02,.1)],blei,n)
    for i in range(7):
        f = Lage(q,u,v,0,a+(i-3)*pi/8)
        y = -r*cos(pi/n)
        öffnung(f,0,y,.5,.38,.94,'Münsterglas' if i%2 else 'Tuff tief',hell,rand=.05,n=3,bank=False)
        öffnung(f,0,y,1.84,.32,.86,'Tuff tief' if i%2 else 'Münsterglas',hell,rand=.05,n=3,bank=False)
        if galerie:
            for s in (-1,1):
                öffnung(f,s*.13,y,h-.74,.17,.52,'Schall',hell,rand=.036,vor=.05,n=2,bank=False)


def quirin(q):
    """The minster. u runs south along the west front, v east along the nave. One unit is 4.5 m, drawn MK times as large."""
    m, hell, tief, blei = 'Tuff','Tuff hell','Tuff tief','Schiefer'
    W, T, H, A = 5.9, 2.7, 4.75, 2.96
    # The west block with its transverse roof
    q.block(0,T/2,H/2,W,T,H,m)
    q.block(0,T/2,.16,W+.14,T+.14,.32,hell)
    dach(Lage(q,0,T/2),W,T,H,1.5,blei,m,hell,über=.1,ort=.05)
    for z,o in ((1.66,.1),(3.2,.1),(H-.02,.19)):
        q.block(0,T/2,z,W+o,T+o,.09,hell)
    for k in (0,1,3):
        f = Lage(Lage(q,0,T/2,0,k*pi/2),0,-(W if k else T)/2)
        L = T if k else W
        for s in (-1,1):
            f.block(s*(L/2-.11),-.04,H/2,.22,.09,H-.06,m)
        bogenfries(f,-L/2+.2,L/2-.2,H-.15,0,hell,.17,.13)
        if k:
            for u in (-.62,.62):
                öffnung(f,u,0,.42,.92,1.08,tief,hell,rand=.07,n=4,bank=False)
                raute(f,u,-.012,.86,.52,.62,hell)
                öffnung(f,u,0,1.86,.9,1.12,tief,hell,rand=.07,n=4,bank=False)
                fächer(f,u,-.014,2.42,.23)
            zwerggalerie(f,-1.06,1.06,3.4,.94,0,hell,.27)
            for i in range(5):                                 # stepped arches in the gable
                öffnung(f,(i-2)*.33,0,H+.12,.2,(.3,.62,.94,.62,.3)[i],'Münsterglas' if i == 2 else tief,hell,rand=.035,vor=.03,n=2,bank=False)
            continue
        for s in (-1,1):                                       # both sides of the tower
            for i,u in enumerate((1.86,2.52)):
                öffnung(f,s*u,0,.42,.5,1.06,tief,hell,rand=.06,n=4,bank=False)
                raute(f,s*u,-.012,.82,.3,.5,hell)
                öffnung(f,s*u,0,1.84,.5,1.16,tief,hell,rand=.06,n=4,bank=False)
                fächer(f,s*u,-.014,2.42,.17)
            zwerggalerie(f,s*2.2-.62,s*2.2+.62,3.4,.94,0,hell,.25)
    # The tower stands a little before the block
    t = Lage(q,0,A/2-.16)
    t.block(0,0,4.35,A,A,8.7,m)
    t.block(0,0,.17,A+.15,A+.15,.34,hell)
    for z,o,h in ((1.668,.1,.09),(3.208,.1,.09),(4.78,.14,.12),(6.62,.12,.1),(8.68,.2,.13)):
        t.block(0,0,z,A+o,A+o,h,hell)
    for k in range(4):
        f = Lage(Lage(t,0,0,0,k*pi/2),0,-A/2)
        for lo,hi in ((4.84,6.57),(6.67,8.61)):
            for s in (-1,1):
                f.block(s*(A/2-.13),-.045,(lo+hi)/2,.27,.1,hi-lo,m)
        bogenfries(f,-A/2+.28,A/2-.28,6.44,0,hell,.18,.13)
        bogenfries(f,-A/2+.28,A/2-.28,8.47,0,hell,.18,.15)
        for i in range(4):                                     # pointed arches, coupled windows in the middle ones
            u = (i-1.5)*.6
            öffnung(f,u,0,4.98,.42,1.3,tief,hell,rand=.055,spitz=True,bank=False)
            if i in (1,2):
                öffnung(f,u,-.012,5.2,.17,.66,'Schall',hell,rand=.03,vor=.025,n=2,bank=False)
        for i in range(3):                                     # the bell stage
            u = (i-1)*.8
            öffnung(f,u,0,6.8,.64,1.52,tief,hell,rand=.06,n=5,bank=False)
            for s in (-1,1):
                f.face([(u+s*.15+a,-.022,7.+b) for a,b in bogen(.22,.92,n=3)],'Schall')
            f.vertical(u,-.05,7.,7.82,.03,hell,n=5)
    r = A/2+.14                                                # the low pyramid
    rings(t,[[(s*w,c*w,z) for s,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((8.75,r),(8.83,r-.02),(10.66,.03))],blei)
    for s,c in ((-1,-1),(1,-1),(1,1),(-1,1)):
        t.tube((s*(r-.02),c*(r-.02),8.84),(0,0,10.68),.03,'Zink',n=4)
    knauf(t,0,0,10.64,.78,kreuz=True)
    # West front below the tower: the portal, stepped arches and a gallery
    f = Lage(q,0,-.16)
    f.block(0,-.13,.82,1.62,.26,1.64,m)
    polygon(f,[(-.88,1.6),(.88,1.6),(0,2.14)],-.27,.27,hell)
    for i,(w,h,vor) in enumerate(((1.26,1.5,.13),(1.02,1.37,.09),(.78,1.24,.05))):
        öffnung(f,0,-.26-.007*i,.05,w,h,'Holz' if w < .8 else tief,hell,rand=.07,vor=vor,bank=False,n=5)
    f.face([(a,-.29,.84+b) for a,b in bogen(.74,.42,n=5)],hell)
    feld(f,-.014,.014,.05,.84,-.292,'Eisen')
    for i in range(3):
        f.block(0,-.38-.15*i,.1-.032*i,1.9+.22*i,.3,.064,hell)
    for s in (-1,1):
        öffnung(f,s*1.14,0,.42,.4,1.04,tief,hell,rand=.05,n=3,bank=False)
    for i in range(5):
        h = (.72,.98,1.24,.98,.72)[i]
        öffnung(f,(i-2)*.52,0,1.84,.36,h,'Münsterglas' if i == 2 else tief,hell,rand=.055,n=3,bank=False)
    rose(f,-.52,-.014,2.34,.12,n=8)
    rose(f,.52,-.014,2.34,.12,n=8)
    zwerggalerie(f,-1.18,1.18,3.4,1.02,0,hell,.262)

    # Nave with galleries over the aisles
    n, b, v0 = 5, .98, T
    v1 = v0+n*b
    q.block(0,(v0+v1)/2,2.2,2.36,v1-v0,4.4,m)
    dach(Lage(q,0,(v0+v1)/2+.5,0,pi/2),v1-v0+1.,2.36,4.4,1.34,blei,None,hell,ort=0.,über=.09)
    for s,k in ((1,1),(-1,3)):
        q.block(s*1.72,(v0+v1)/2,1.5,1.16,v1-v0,3.,m)
        pult(q,s*2.4,s*1.17,v0,v1,2.98,3.66,blei)
        q.block(s*2.33,(v0+v1)/2,2.97,.12,v1-v0,.08,hell)
        q.block(s*2.32,(v0+v1)/2,.15,.12,v1-v0,.3,hell)
        q.block(s*2.31,(v0+v1)/2,1.62,.09,v1-v0,.07,hell)
        f, g = Lage(Lage(q,0,(v0+v1)/2,0,k*pi/2),0,-2.3), Lage(Lage(q,0,(v0+v1)/2,0,k*pi/2),0,-1.18)
        bogenfries(f,-n*b/2,n*b/2,2.84,0,hell,.17,.13)
        bogenfries(g,-n*b/2,n*b/2,4.27,0,hell,.17,.13)
        for i in range(n):
            c = (i-(n-1)/2)*b
            öffnung(f,c,0,.38,.62,1.08,tief,hell,rand=.05,n=4,bank=False)
            öffnung(f,c,-.012,.6,.26,.66,'Münsterglas',hell,rand=.035,vor=.03,n=3,bank=False)
            fächer(f,c,0,2.2,.23)
            fächer(g,c,0,4.,.15)
        for i in range(n+1):
            c = (i-n/2)*b
            f.block(c,-.04,1.48,.15,.09,2.9,m)
    # Crossing, transept apses, choir and its two slender towers
    vk = v1+1.36
    q.block(0,vk,2.3,2.72,2.72,4.6,m)
    for s in (-1,1):
        q.block(s*1.62,vk,2.1,.7,2.5,4.2,m)
        dach(Lage(q,s*1.5,vk),1.,2.5,4.2,1.02,blei,m,hell,ort=.03)
        konche(q,s*1.86,vk,(pi/2 if s > 0 else -pi/2),1.2,4.,m,hell,blei)
    q.block(0,vk+1.7,2.1,2.5,.8,4.2,m)
    konche(q,0,vk+1.95,pi,1.2,4.,m,hell,blei)
    for s in (-1,1):
        w = Lage(q,s*1.62,vk+1.72)
        w.block(0,0,3.3,.7,.7,6.6,m)
        for z in (4.3,5.4,6.6):
            w.block(0,0,z,.78,.78,.07,hell)
        for k in range(4):
            f = Lage(Lage(w,0,0,0,k*pi/2),0,-.35)
            zwilling(f,0,0,5.62,.38,.62,hell)
            öffnung(f,0,0,4.5,.2,.68,'Schall',hell,rand=.035,n=2,bank=False)
        rings(w,[[(a*r_,c*r_,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r_ in ((6.63,.43),(7.5,.02))],blei)
        knauf(w,0,0,7.46,.34)
    # The octagon and its dome of copper
    k_ = Lage(q,0,vk,-.42)
    r, a0 = 1.44, pi/8
    lathe(k_,0,0,[(4.3,r+.16),(4.7,r+.12),(4.8,r)],blei,8,a0)
    lathe(k_,0,0,[(4.65,r),(5.86,r)],m,8,a0)
    for z,o,h in ((4.76,.06,.09),(5.86,.12,.12)):
        lathe(k_,0,0,[(z-h/2,r+o),(z+h/2,r+o)],hell,8,a0)
    for i in range(8):
        f = Lage(k_,0,0,0,i*pi/4)
        for s in (-1,1):
            öffnung(f,s*.27,-r*cos(pi/8),4.92,.3,.72,'Münsterglas',hell,rand=.045,n=3,bank=False)
    profil = ((5.92,1.6),(6.02,1.66),(6.12,1.6),(6.36,1.59),(6.64,1.5),(6.94,1.3),(7.2,1.02),(7.42,.69),(7.56,.48),(7.66,.4))
    lathe(k_,0,0,profil,'Kupfergrün',8,a0)
    for i in range(8):
        a = a0+i*pi/4
        for (z,w),(z2,w2) in zip(profil[2:],profil[3:]):
            k_.tube((w*cos(a),w*sin(a),z),(w2*cos(a),w2*sin(a),z2),.034,'Kupfer hell',n=4)
        f = Lage(k_,0,0,0,i*pi/4)
        if i%2 == 0:                                           # round dormers in the dome
            f.block(0,-1.4,6.52,.34,.26,.4,'Kupfergrün')
            f.face([(.12*cos(j*pi/4),-1.536,6.54+.13*sin(j*pi/4)) for j in range(8)],'Schall')
            rings(f,[[(-.21,-1.58,6.72),(.21,-1.58,6.72),(.21,-1.04,6.72),(-.21,-1.04,6.72)],[(-.03,-1.58,6.86),(.03,-1.58,6.86),(.03,-1.04,6.86),(-.03,-1.04,6.86)]],'Kupfer hell')
    lathe(k_,0,0,[(7.64,.42),(7.72,.42)],hell,8,a0)
    lathe(k_,0,0,[(7.72,.26),(8.06,.26)],hell,8,a0)
    for i in range(8):
        f = Lage(k_,0,0,0,i*pi/4)
        f.face([(a,-.252,7.77+b) for a,b in bogen(.12,.25,n=2)],'Schall')
    lathe(k_,0,0,[(8.06,.35),(8.12,.36),(8.22,.23),(8.3,.17)],'Kupfergrün',8,a0)
    heiliger(Lage(k_,0,0,0,-MD),8.3,.86)


p = city_parts()
quirin(Lage(p,0.,0.,0.,MD,MK))
p.draw('Münster',*MÜNSTER,0.)


def dort(a, b):
    """A place in the grid of the minster: a to the south of the middle of its west front, b to the east."""
    return MÜNSTER[0]+MK*(a*cos(MD)-b*sin(MD)), MÜNSTER[1]+MK*(a*sin(MD)+b*cos(MD))


plots.reserve(*dort(0.,6.2),6.8,14.6,MD,fixed=True)


# --- Houses -------------------------------------------------------------------------------------------------------------------

group('12  •  Häuser am Markt')
putze = ('Putz creme','Putz weiß','Putz rosa','Putz gelb','Putz mint','Putz blau','Putz lachs','Putz grau','Putz ocker','Putz weiß')
steine = ('Ziegel','Ziegel dunkel','Ziegel hell')
pfannen = ('Pfanne rot','Pfanne grau','Pfanne alt','Pfanne dunkel','Pfanne braun','Schiefer')
markisen = ('2f8a51','c93a30','e0a93c','3f6a8f','2f8a51','b5452f')
fronten = []                                                   # every house: frame, width, depth, ground floor, storey, form


def fenster(f, u, y, z, w, h, rahmen='Stuck', fein=True, glas=None):
    """A window in the wall v = y, in real metres, with sash bars if there is time."""
    feld(f,u-w/2-.12,u+w/2+.12,z-.14,z+h+.12,y-.05,rahmen)
    feld(f,u-w/2,u+w/2,z,z+h,y-.09,glas or los.choice(scheiben))
    if fein:
        feld(f,u+.04*w-.05,u+.04*w+.05,z,z+h,y-.125,rahmen)
        feld(f,u-w/2,u+w/2,z+.64*h-.04,z+.64*h+.04,y-.128,rahmen)
        f.block(u,y-.12,z-.16,w+.4,.24,.1,'Haustein')


def markise(f, u, y, z, w, tief, farbe, hell='Tuch', n=None, hang=.9):
    """A striped awning over a shop or a stall."""
    n = n or max(3,round(w/.75))
    for i in range(n):
        a, b, m = u+w*(i/n-.5), u+w*((i+1)/n-.5), farbe if i%2 else hell
        f.face([(a,y-tief,z-hang),(b,y-tief,z-hang),(b,y,z),(a,y,z)],m)
        f.face([(a,y-tief,z-hang-.36),(b,y-tief,z-hang-.36),(b,y-tief,z-hang),(a,y-tief,z-hang)],m)


def kasten(f, u, y, z, w):
    """A window box with geraniums."""
    f.block(u,y-.24,z-.12,w,.34,.26,'Holz')
    n = max(3,round(w/.3))
    for i in range(n):
        f.block(u+((i+.5)/n-.5)*w,y-.25+.06*(i%2),z+.08+.05*(i%3),.25,.25,.24,los.choice(('d8404e','e86a78','f3d9e0','c9384a','5d8a45','5d8a45')))


def giebelform(art, w, h):
    """The right-hand outline of a gable from its foot to the top, half of w wide and h high."""
    a = w/2
    if art == 'stufen':
        n, p = 5, []
        for i in range(n):
            x = a*(1-i/n)
            p += [(x,h*i/n+(.0 if i else 0.)),(x,h*(i+1)/n)]
        return p[:-1]+[(a/n,h*1.04)]
    if art == 'schweif':
        return [(a,0.),(a,.1*h),(.86*a,.14*h),(.72*a,.25*h),(.66*a,.4*h),(.7*a,.46*h),(.52*a,.5*h),(.42*a,.6*h),(.38*a,.76*h),(.42*a,.82*h),(.27*a,.86*h),(.22*a,.98*h),(.12*a,1.06*h),(0.,1.1*h)]
    if art == 'glocke':
        return [(a,0.),(.97*a,.08*h),(.8*a,.18*h),(.62*a,.32*h),(.5*a,.5*h),(.46*a,.72*h),(.52*a,.76*h),(.4*a,.86*h),(.22*a,.95*h),(0.,1.*h)]
    return [(a+.12,0.),(a+.12,.05*h),(.1,1.04*h),(0.,1.06*h)]


def dachgaube(q, u, v, z, w, f, k, dach_, wand):
    """A dormer whose front foot stands at (u, v, z) on a slope of pitch k that climbs along v."""
    back, crest = v+f/k, f+.5*w
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wand)
    feld(q,u-.32*w,u+.32*w,z+.14*f,z+.9*f,v-.05,los.choice(scheiben))
    feld(q,u+.03*w-.05,u+.03*w+.05,z+.14*f,z+.9*f,v-.09,'Stuck')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    q.face([(u-w/2,v,z+f),(u+w/2,v,z+f),(u,v,z+crest-.1)],wand)
    e, o, ridge = w/2+.2, z+f-.18, v+crest/k
    q.face([(u+e,v-.25,o),(u+e,back,o),(u,ridge,z+crest),(u,v-.25,z+crest)],dach_)
    q.face([(u,v-.25,z+crest),(u,ridge,z+crest),(u-e,back,o),(u-e,v-.25,o)],dach_)


def haus(p, x, d, turn, w, l, stock, *, k=None, art='giebel', wand='Putz creme', dach_='Pfanne rot', s=3.15, erd=3.7, laden=None, gauben=2,
         kamine=1, blumen=0., fein=True, achsen=None, z=0., frei='', steil=None):
    """A town house in real metres, drawn k times as large, its door towards -v.

    art: giebel, stufen, schweif and glocke show a gable to the street, traufe and mansard the eaves. laden is the colour of an awning.
    frei lists the side walls (1 right, 3 left) that stand clear and get windows of their own.
    """
    k = k or mass(d)
    q = Lage(p,x,d,z,turn,k)
    quer = art in ('traufe','mansard')
    ziegel = wand.startswith('Ziegel')
    rand = 'Haustein' if ziegel else 'Stuck'
    top = erd+(stock-1)*s
    q.block(0,0,top/2,w,l,top,wand)
    first = steil or (.46*l if quer else .58*w)
    n = achsen or max(2,round(w/2.5))
    for j,g,span in seiten(q,w,l):
        if j%2 and str(j) not in frei:
            continue
        m = n if j%2 == 0 else max(2,round(span/3.))
        nah = fein and j == 0
        if j == 0 and laden:
            feld(g,-span/2+.1,span/2-.1,.1,erd-.5,-.05,rand)
            for i in range(m):
                u, t = (i+.5)*span/m-span/2, span/m
                feld(g,u-.4*t,u+.4*t,.1 if i == m//2 else .7,erd-.95,-.1,los.choice(laden_glas))
                feld(g,u-.04,u+.04,.12,erd-.97,-.135,rand)
            if laden != 'glas':
                markise(g,0.,-.06,erd-.3,.9*span,2.2,laden)
        else:
            tür = los.randrange(m) if j == 0 else -1
            for i in range(m):
                u = (i+.5)*span/m-span/2
                if i == tür:
                    feld(g,u-.75,u+.75,.05,2.95,-.05,rand)
                    feld(g,u-.55,u+.55,.05,2.2,-.09,los.choice(('4f6157','6b3429','2f4a5c','5b3b2b')))
                    feld(g,u-.55,u+.55,2.32,2.8,-.09,'honey')
                    g.block(u,-.4,.09,1.7,.8,.18,'Sockelstein')
                else:
                    fenster(g,u,0.,1.1,min(1.15,.5*span/m),1.7,rand,nah)
        g.block(0,-.05,.3,span+.06,.16,.6,'Sockelstein')
        for e in range(1,stock):
            b = erd+(e-1)*s
            g.block(0,-.06,b-.06,span+.1,.2,.2,rand)
            for i in range(m):
                u = (i+.5)*span/m-span/2
                fenster(g,u,0.,b+.75,min(1.15,.5*span/m),1.75 if e < stock-1 or stock < 3 else 1.55,rand,nah)
                if ziegel and nah:                             # a stone lintel over every window
                    g.block(u,-.07,b+2.68,1.6,.1,.2,rand)
                if blumen and nah and los.random() < blumen:
                    kasten(g,u,0.,b+.62,1.3)
        if ziegel and j == 0:                                  # quoins
            for i in range(round(top/.62)):
                for c in (-1,1):
                    b = .62 if i%2 else .4
                    g.block(c*(span/2-b/2+.03),-.03,.62*(i+.5),b,.1,.34,rand)
    if quer:
        if art == 'mansard':
            knick, ein = .62*first, 1.5
            rings(q,[[(a*(w/2+.15),b*(l/2+.35-t),z_) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z_,t in ((top-.1,0.),(top+.12,0.),(top+knick,ein))],dach_)
            dach(Lage(q,0,0,top+knick,0.),w+.1,l+.5-2*ein,0.,first-knick,dach_,wand,rand,über=.2,ort=.06,dick=.16)
            steig, unten = knick/ein, -l/2-.35
        else:
            dach(q,w,l,top,first,dach_,wand,rand,über=.42,ort=.1,dick=.22)
            steig, unten = 2*first/l, -l/2
        for g,sicht in ((q,cos(q.winkel)),(Lage(q,0,0,0,pi),-cos(q.winkel))):
            if sicht < .02:
                continue
            for i in range(gauben):
                v = unten+.14*l*(1. if art == 'traufe' else .3)
                dachgaube(g,((i+.5)/gauben-.5)*.86*w,v,top+steig*(v-unten),1.7,1.6,max(steig,.8),dach_,wand)
    else:
        r = Lage(q,0,0,0,pi/2)
        form = giebelform(art,w,first)
        vorn = .5 if art != 'giebel' else 0.
        dach(Lage(r,vorn/2,0),l-vorn,w,top,first*(.93 if art != 'giebel' else 1.),dach_,wand,rand,über=.22,ort=.12 if art == 'giebel' else 0.,dick=.2)
        if art != 'giebel':
            umriss = [(a,top+b) for a,b in form]+[(-a,top+b) for a,b in form[::-1] if a > 1e-6]
            polygon(q,umriss,-l/2-.08,.5,wand)
            for nr_,((a,b),(c,e)) in enumerate(zip(form,form[1:])):      # its coping, the stones a hair apart where they meet
                for t in (-1,1):
                    L = hypot(c-a,e-b)
                    i, j_ = (e-b)/L*.16, -(c-a)/L*.16
                    v0, v1 = -l/2-.2-.016*(nr_%2), -l/2+.52+.016*(nr_%2)
                    ring = [(t*a,top+b),(t*(a+i),top+b+j_),(t*(c+i),top+e+j_),(t*c,top+e)]
                    for v in (v0,v1):
                        q.face([(u_,v,w_) for u_,w_ in (ring if (t > 0) == (v == v0) else ring[::-1])],rand)
                    o = [(*ring[1],v0),(*ring[1],v1),(*ring[2],v1),(*ring[2],v0)]
                    q.face([(u_,v,w_) for u_,w_,v in (o if t > 0 else o[::-1])],rand)
        f, frei_ab = Lage(q,0,-l/2-(.08 if art != 'giebel' else 0.)), 0.
        for t,m,b in ((.1,max(1,n-1),1.5),(.46,max(1,n-2),1.2)):
            zf = max(top+t*first+.3,frei_ab)
            if zf+b > top+.9*first:
                continue
            t, frei_ab = (zf-.3-top)/first, zf+b+.45
            frei_ = 2*np.interp(t+.22,[b_/first for _,b_ in form],[a_ for a_,_ in form])
            while m > 1 and .8*frei_/m < 1.42:                 # no two frames may touch
                m -= 1
            for i in range(m):
                u = (i-(m-1)/2)*min(2.1,.8*frei_/m)
                if abs(u)+.7 < frei_/2:
                    fenster(f,u,0.,zf,.9,b,rand,fein)
        if art != 'giebel':
            f.block(0,-.06,top,w+.1,.2,.2,rand)
    for i in range(kamine):
        breite, länge = (w,l) if quer else (l,w)
        u, v = (.3 if i else -.28)*breite, los.choice((-1,1))*.09*länge
        c = top+first+los.uniform(.5,1.1)
        r = q if quer else Lage(q,0,0,0,pi/2)
        r.block(u,v,(top+.4*first+c)/2,.75,1.05,c-top-.4*first,'Ziegel dunkel')
        r.block(u,v,c,1.,1.3,.2,'Sockelstein')
        for e in (-.25,.25):
            r.vertical(u,v+e,c+.08,c+.55,.13,'Pfanne alt',.11,n=5)
    plots.reserve(x,d,k*w,k*l,turn,fixed=True)
    fronten.append((q,w,l,erd,s,art))
    return q


def zeile(p, seed, start, ende, *, w=(6.2,9.), l=(10.,12.5), stock=(2,3,3,4), laden_=0., arten=('giebel','traufe','traufe'), lücke=0., ziegel=.3,
          fein=False, blumen=0., versatz=.4, dreh=.03, wende=0., frei='alle', k=1.):
    """Houses side by side from start to ende, both (x, d). Their fronts look to the right of that walk, turned by wende."""
    r = Random(seed)
    lang = hypot(ende[0]-start[0],ende[1]-start[1])
    turn = atan2(ende[1]-start[1],ende[0]-start[0])
    t, zuletzt, erstes = 0., (None,)*3, True
    while t < lang-.6:
        d_ = start[1]+sin(turn)*t
        g = mass(d_)*k
        b, m = r.uniform(*w)*g, r.uniform(*l)*g
        if lang-t-b < 5.*g:
            b = lang-t
            if b > 13.*g:
                b /= 2
        a, o = turn+wende+r.uniform(-dreh,dreh), m/2+r.uniform(0.,versatz)*g
        x = start[0]+cos(turn)*(t+b/2)-o*sin(turn)
        d = start[1]+sin(turn)*(t+b/2)+o*cos(turn)
        weiter = b+(r.uniform(3.,6.)*g if r.random() < lücke else .02)
        t += weiter
        if abs(x) > lens.reach(d)+.6*b or not plots.fits(x,d,.86*b,.84*m,a):
            erstes = True
            continue
        art = r.choice([e for e in arten if e != zuletzt[2]] or arten)
        wand = r.choice([e for e in (steine if r.random() < ziegel else putze) if e != zuletzt[0]])
        zuletzt = (wand,r.choice([e for e in pfannen if e != zuletzt[1]]),art)
        haus(p,x,d,a,b/g-.12,m/g,r.choice(stock),k=g,art=art,wand=wand,dach_=zuletzt[1],s=r.uniform(3.,3.35),erd=r.uniform(3.5,4.),
             laden=r.choice(markisen+('glas',)) if r.random() < laden_ else None,gauben=r.choice((1,2,2,3)),kamine=r.choice((1,1,2)),blumen=blumen,
             fein=fein,frei=('3' if erstes else '')+('1' if t > lang-.6 or weiter > b+.1 else '') if frei == 'enden' else '13')
        erstes = weiter > b+.1


schmuck = ('stufen','schweif','glocke','giebel','traufe')
marktstil = dict(frei='enden',l=(11.,13.),laden_=.8,arten=schmuck,ziegel=.34,fein=True,dreh=.02)
p = city_parts()
zeile(p,41,*LINKS,w=(6.4,8.4),stock=(3,3,4),blumen=.3,wende=-.13,**marktstil)
zeile(p,63,*RECHTS,w=(6.6,8.8),stock=(3,3,4),blumen=.4,wende=.13,**marktstil)
zeile(p,52,*LINKS_VORN,w=(7.,9.),stock=(3,3),blumen=.3,wende=-.1,**marktstil)
p.draw('Häuser am Markt',0,0,0)
markt_fronten = list(fronten)


group('13  •  Altstadt')
altstil = dict(l=(9.,11.),arten=schmuck,ziegel=.4)
p = city_parts()
zeile(p,74,(-17.4,-5.2),(-5.9,-3.4),w=(6.6,9.),stock=(2,3,3),laden_=.4,fein=True,**altstil)                # north of the church
zeile(p,85,(8.3,-6.),(17.8,-9.),w=(7.,9.),stock=(2,3,3),laden_=.4,fein=True,**altstil)                    # south of it
zeile(p,96,(9.2,-1.),(16.2,-3.3),w=(7.,9.),stock=(2,2,3),**altstil)
zeile(p,97,(18.8,-9.6),(34.,-14.),w=(7.,9.),stock=(2,3,3),**altstil)
zeile(p,98,(21.2,-3.6),(34.,-7.4),w=(7.,9.),stock=(2,2,3),**altstil)
zeile(p,99,(-32.,-1.2),(-6.4,1.),w=(7.,9.),stock=(2,3,3),**altstil)
p.draw('Freithof und Münsterplatz',0,0,0)


def block(name, seed, ecken, zeigen='0123', **stil):
    """The rows around a block, given by its corners counterclockwise from the near left one."""
    p = city_parts()
    for i,(a,b) in enumerate(zip(ecken,ecken[1:]+ecken[:1])):
        if str(i) in zeigen:
            zeile(p,seed+i,a,b,**stil)
    p.draw(name,0,0,0)


block('Glockhammer',100,[(-22.8,-13.6),(-14.2,-17.4),(-9.4,-7.4),(-20.8,-7.2)])
block('Büchel',120,[(-36.,-7.8),(-24.8,-12.4),(-22.8,-5.),(-34.,-3.6)],'012')
block('Niederstraße',140,[(-33.,-46.),(-24.6,-46.),(-18.6,-20.4),(-29.,-16.)],'12')
block('Oberstraße',160,[(17.8,-31.8),(26.,-35.6),(23.8,-14.8),(11.6,-11.8)],'013')
block('Michaelstraße',180,[(28.2,-36.8),(38.,-41.),(35.,-15.),(25.8,-15.6)],'03')


# --- What stands on the square ------------------------------------------------------------------------------------------------

group('14  •  Festplatz')
FIG = 2.15                                                     # people are a head taller than life, so that a phone shows them
GRÜN, WEISS, ROT = '2f8a51', 'fbf5e8', 'c93a30'                # green and white for the marksmen, red and white stripes for the town
blumen = ('d8404e','f3d9e0','e8c84f','e86a78','f7f1e4','c9384a','8d5fa0','f0a24a')
WEG = glatt([(11.4,1.6),(8.6,-1.8),(5.6,-4.2),(3.,-6.6),(1.3,-9.6),(.6,-13.6),(.5,-18.6),(.9,-24.),(1.1,-29.6),(.7,-35.4),(0.,-41.),(-.9,-47.),(-1.8,-54.),(-2.4,-64.)],40)
glows = []                                                     # the places of the real lamps: x, d, z, strength


def stelle(i, seite=0.):
    """A place in the column that comes round the church and down the market: x, d and the direction of the march. seite is in real metres."""
    (a,b), (c,e) = WEG[max(0,i-1)], WEG[min(len(WEG)-1,i+1)]
    h, g = atan2(e-b,c-a), mass(WEG[i,1])
    return WEG[i,0]-sin(h)*seite*g, WEG[i,1]+cos(h)*seite*g, h


def zug(d, seite=0.):
    return stelle(118+int(np.argmin(np.abs(WEG[118:,1]-d))),seite)


def vor(linie, t, o):
    """A place o real metres before a row of houses, at the share t of its length, and the direction of the row."""
    (a,b), (c,e) = linie
    h = atan2(e-b,c-a)
    x, d = a+t*(c-a), b+t*(e-b)
    o *= mass(d)
    return x+o*sin(h), d-o*cos(h), h


def blüte(f, p, r, m):
    """A blossom, a ball or a bulb."""
    x, y, z = p
    f.add([(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],m)


def mensch(q, x, d, turn, k, hemd, hose, *, hut=None, schritt=0., arm=0., arme=None, rock=False, brust=None, fein=True, sitzt=False, z=0.):
    """Somebody k high. turn is the direction of the gaze, schritt the length of the stride. arm lifts both arms, arme gives the places of the hands."""
    f = Lage(q,x,d,z,turn,k)
    tief = -.42 if sitzt else 0.
    if sitzt:
        f = Lage(f,0,0,tief)
        for s in (-1,1):
            f.tube((0.,s*.045,.49),(.22,s*.055,.49),.05,hose,.044,4)
            f.tube((.22,s*.055,.5),(.24,s*.055,.21),.042,hose,.034,4)
    elif rock:
        f.vertical(0,0,.14,.52,.13,hemd,.08,n=6)
        for s in (-1,1):
            f.tube((s*.03,s*.045,0.),(0.,s*.032,.2),.03,'d9a57c',n=4)
    else:
        for s in (-1,1):
            f.tube((s*schritt,s*.045,0.),(0.,s*.032,.47),.04,hose,.056,n=4)
    for i,s in enumerate((-1,1)):
        hand = arme[i] if arme else (-s*schritt*.7+.16*arm,s*.13,.5+.34*arm)
        f.tube((0.,s*.112,.79),hand,.034,hemd,n=4 if fein else 3)
    f.vertical(0,0,.44,.82,.085,hemd,.112,n=6 if fein else 5)
    if brust:
        f.face([(.106,-.028,.6),(.106,.028,.6),(.122,.055,.8),(.122,-.055,.8)],brust)
    lathe(f,.012,0,[(.81,.04),(.87,.07),(.95,.068),(1.,.03)],los.choice(haut),6 if fein else 5)
    if hut == 'zylinder':
        lathe(f,0,0,[(.955,.115),(.965,.115)],'Schwarz',8)
        f.vertical(0,0,.96,1.13,.072,'Schwarz',.08,n=8)
    elif hut == 'jäger':
        lathe(f,0,0,[(.95,.125),(.965,.12),(.99,.075),(1.06,.05)],'Jägergrün',8)
        f.tube((-.04,.08,.98),(-.1,.1,1.16),.018,'Tuch',.006,n=3)
    elif hut == 'mütze':
        lathe(f,0,0,[(.95,.075),(1.,.095),(1.03,.09)],hemd,7)
        f.block(.09,0,.955,.07,.1,.015,'Schwarz')
    elif hut:
        lathe(f,-.012,0,[(.9,.076),(.97,.074),(1.02,.025)],hut,6 if fein else 5)
        if fein and los.random() < .6:
            lathe(f,0,0,[(.945,.12),(.955,.12)],hut,7)
    else:
        lathe(f,-.014,0,[(.89,.077),(.97,.075),(1.02,.025)],los.choice(('49342a','c9a279','322a23','8d5a34','d8d2c6')),6 if fein else 5)
    return f


def gast(q, x, d, turn, k=FIG, z=0., sitzt=False, fein=True, arm=0.):
    """A spectator in summer clothes."""
    return mensch(q,x,d,turn,k*los.uniform(.92,1.05),los.choice(sommer),los.choice(('293445','443b3a','4a595f','594236','6b7f95','d8cdb8')),z=z,sitzt=sitzt,fein=fein,arm=arm,
                  hut=los.choice((None,None,None,'f1e6d2','d9c08c',GRÜN)),rock=not sitzt and los.random() < .26)


def tribüne(p, x, d, turn, w, stufen):
    """A stand with steps full of guests, behind a skirt of green and white cloth. Everything in real metres."""
    q = Lage(p,x,d,0.,turn,mass(d))
    for i in range(stufen):
        q.block(0,.5+i*.95,.26*(i+1),w,.95,.52*(i+1),'Holz hell')
        n = round(w/.78)
        for j in range(n):
            if los.random() < .93:
                gast(q,(j+.5)*w/n-w/2+los.uniform(-.1,.1),.5+i*.95+los.uniform(-.1,.1),-pi/2+los.uniform(-.4,.4),z=.52*(i+1),arm=los.choice((0.,0.,0.,1.,.6)))
    n = 2*round(w/1.1)
    for i in range(n):
        a, b = (i/n-.5)*(w+.1), ((i+1)/n-.5)*(w+.1)
        q.face([(a,-.03,0.),(b,-.03,0.),(b,-.03,.94),(a,-.03,.94)],GRÜN if i%2 else 'Tuch')
    q.block(0,-.03,.97,w+.2,.1,.08,'Holz')
    for s in (-1,1):                                           # the sides are hung with cloth as well
        o = s*(w/2+.03)
        for i in range(stufen):
            v = [(o,i*.95+.03,0.),(o,(i+1)*.95+.03,0.),(o,(i+1)*.95+.03,.52*(i+1)),(o,i*.95+.03,.52*(i+1))]
            q.face(v if s > 0 else v[::-1],'Tuch' if i%2 else GRÜN)
    hoch, tief = .52*stufen, stufen*.95+.08
    for i in range(5):
        q.vertical((i/4-.5)*w,tief,0,hoch+1.1,.06,'Eisen',n=4)
    for h in (.55,1.1):
        q.tube((-w/2,tief,hoch+h),(w/2,tief,hoch+h),.05,'Eisen',n=4)
    plots.reserve(*q.punkt(0,stufen*.48)[:2],(w+.6)*q.k,(stufen*.95+.8)*q.k,turn,fixed=True)
    for u,farben in ((-w/2,(GRÜN,WEISS)),(0.,(ROT,WEISS,ROT,WEISS)),(w/2,(GRÜN,WEISS))):
        q.vertical(u,tief+.12,0,hoch+5.2,.07,'Tuch',.04,n=5)
        fahnen.append((*q.punkt(u,tief+.12,hoch+5.1),3.*q.k,farben))


fahnen = []                                                    # the head of every pole: x, d, z, width of the cloth, colours


def bude(p, x, d, turn, farbe, w=3.4, ware=None):
    """A stall with a striped roof, goods on its counter and somebody behind it."""
    q = Lage(p,x,d,0.,turn,mass(d))
    q.block(0,-.5,.52,w,.7,1.04,'Holz')
    n = round(w/.55)
    for i in range(n):
        q.face([((i/n-.5)*w,-.87,.14),(((i+1)/n-.5)*w,-.87,.14),(((i+1)/n-.5)*w,-.87,.92),((i/n-.5)*w,-.87,.92)],farbe if i%2 else 'Tuch')
    q.block(0,-.5,1.08,w+.16,.86,.08,'Holz hell')
    for i in range(2*n):
        q.block(((i+.5)/(2*n)-.5)*w,-.62+.24*(i%2),1.24,.36,.24,.26,los.choice(ware or ('c8402f','e2a23a','6f9a43','e8cf5a','b5452f','f0e4d0','8a5a34')))
    for s in (-1,1):
        for v,h in ((-1.,2.45),(1.,2.45)):
            q.vertical(s*(w/2-.05),v,0,h,.05,'Tuch',n=4)
    q.face([(-w/2,1.,.1),(w/2,1.,.1),(w/2,1.,2.4),(-w/2,1.,2.4)],'Tuch')
    q.block(0,.9,1.6,w-.3,.12,.9,farbe)
    q.block(0,-.2,2.38,.8*w,.12,.1,'Budenlicht')
    markise(Lage(q,0.,0.),0.,0.,3.15,w+.5,1.45,farbe,hang=.72)
    markise(Lage(q,0.,0.,0.,pi),0.,0.,3.152,w+.5,1.3,farbe,hang=.72)
    q.tube((-w/2-.3,0.,3.16),(w/2+.3,0.,3.16),.07,farbe,n=5)
    mensch(q,.24*w*los.choice((-1,1)),.35,-pi/2,FIG,'Tuch','39424a',arm=.6,hut=los.choice((None,'f4efe2')))
    plots.reserve(x,d,(w+.8)*q.k,2.8*q.k,turn,fixed=True)
    glows.append((*q.punkt(0.,-1.2,2.3),.34))


def schirm(q, u, v, farbe, r=1.5, h=2.5, n=10):
    """A big parasol, green and white or in the colour of the house."""
    q.vertical(u,v,0,h+.5,.05,'Tuch',n=5)
    for i in range(n):
        a, e = tau*i/n, tau*(i+1)/n
        rund = [(u+r*cos(a),v+r*sin(a),h),(u+r*cos(e),v+r*sin(e),h)]
        q.face([*rund,(u,v,h+.62)],farbe if i%2 else 'Tuch')
        q.face([(a_,b_,c_-.24) for a_,b_,c_ in rund]+rund[::-1],farbe if i%2 else 'Tuch')


def cafétisch(p, x, d, farbe, gäste=3):
    q = Lage(p,x,d,0.,los.uniform(0.,pi),mass(d))
    schirm(q,0.,0.,farbe)
    q.vertical(0,0,.7,.78,.55,'Holz hell',n=9)
    for i in range(gäste):
        a = tau*i/gäste+.4
        f = Lage(q,1.02*cos(a),1.02*sin(a),0.,a+pi)
        f.block(-.12,0.,.24,.46,.5,.48,'Holz')
        gast(f,-.1,0.,0.,FIG*.94,z=.5,sitzt=True)
    plots.reserve(x,d,2.6*q.k,2.6*q.k,0.,fixed=True)


def biertisch(p, x, d, turn, farbe=None):
    """A long table with two benches of guests and glasses, under a parasol if there is a colour."""
    q = Lage(p,x,d,0.,turn,mass(d))
    q.block(0,0,.86,2.7,.8,.08,'Holz hell')
    for u in (-1.,1.):
        q.block(u,0,.42,.08,.6,.82,'Eisen')
    for s in (-1,1):
        q.block(0,s*.82,.5,2.7,.34,.07,'Holz hell')
        q.block(0,s*.82,.24,2.2,.06,.46,'Eisen')
        for i in range(4):
            if los.random() < .86:
                gast(q,(i-1.5)*.66,s*.86,-s*pi/2+los.uniform(-.3,.3),FIG*.94,z=.52,sitzt=True)
                q.vertical((i-1.5)*.66+.14,s*.2,.9,1.14,.055,'honey',.065,n=6)
    if farbe:
        schirm(q,0.,0.,farbe,r=1.9,h=2.7)
    plots.reserve(x,d,3.1*q.k,2.5*q.k,turn,fixed=True)


def pavillon(p, x, d, r=2.6, h=2.7):
    """The round beer tent: a counter under a striped green and white roof."""
    q, n = Lage(p,x,d,0.,.2,mass(d)), 16
    for i in range(8):
        a = tau*i/8
        q.vertical(r*cos(a),r*sin(a),0,h,.08,'Tuch',n=5)
    lathe(q,0,0,[(0,.74*r),(1.08,.74*r)],'Holz',16)
    lathe(q,0,0,[(1.08,.82*r),(1.18,.82*r)],'Holz hell',16)
    for i in range(24):
        a = tau*i/24
        q.vertical(.77*r*cos(a),.77*r*sin(a),1.18,1.45,.07,'honey',.085,n=5)
    lathe(q,0,0,[(1.1,.24*r),(2.4,.24*r)],'Holz',10)
    lathe(q,0,0,[(2.25,.32*r),(2.42,.32*r)],'Budenlicht',12)
    for i in range(n):
        a, e, m = tau*i/n, tau*(i+1)/n, GRÜN if i%2 else 'Tuch'
        R = lambda s,z: [(s*r*cos(a),s*r*sin(a),z),(s*r*cos(e),s*r*sin(e),z)]
        u, v, w = R(1.22,h), R(.6,h+1.15), R(.05,h+2.5)
        q.face([*u,*v[::-1]],m)
        q.face([*v,*w[::-1]],m)
        q.face([(x_,y_,z_-.42) for x_,y_,z_ in u]+u[::-1],'Tuch' if i%2 else GRÜN)
    knauf(q,0,0,h+2.45,.9)
    for i in range(3):
        a = tau*i/3-1.9
        gast(q,.5*r*cos(a),.5*r*sin(a),a,FIG)
    for i in range(11):
        a = tau*i/11+.1
        gast(q,1.16*r*cos(a),1.16*r*sin(a),a+pi+los.uniform(-.4,.4),FIG,arm=los.choice((0.,.7)))
    plots.reserve(x,d,2.7*r*q.k,2.7*r*q.k,0.,fixed=True)
    glows.append((*q.punkt(0.,-1.1*r,2.4),.7))


def laterne(p, x, d, k=1., h=4.8):
    """A cast-iron street lamp with four panes."""
    q = Lage(p,x,d,0.,.3,mass(d))
    q.vertical(0,0,0,.7,.16,'Eisen',.09,n=7)
    q.vertical(0,0,.7,h-.75,.06,'Eisen',.045,n=6)
    q.vertical(0,0,h-.78,h-.7,.17,'Eisen',.2,n=6)
    q.vertical(0,0,h-.7,h-.08,.16,'Leuchte',.27,n=6)
    q.vertical(0,0,h-.08,h+.22,.34,'Eisen',.05,n=6)
    plots.reserve(x,d,.3*q.k,.3*q.k,0.,fixed=True)
    if k:
        glows.append((*q.punkt(0.,0.,h+.35),k))
    return q.punkt(0.,0.,h-1.)


def girlande(p, a, b, durchhang, n, lichter=False):
    """A line of pennants, or of bulbs, between two points."""
    at = lambda t: (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2])-4.*durchhang*t*(1.-t))
    for i in range(6):
        p.tube(at(i/6),at((i+1)/6),.008,'Eisen',n=3)
    l = hypot(b[0]-a[0],b[1]-a[1])
    u, v, w = (b[0]-a[0])/l, (b[1]-a[1])/l, .36*l/n
    for i in range(n):
        x, d, z = at((i+.5)/n)
        if lichter:
            blüte(p,(x,d,z-.035),.032,'Budenlicht')
        else:
            p.face([(x-w*u,d-w*v,z),(x,d,z-2.4*w),(x+w*u,d+w*v,z)],GRÜN if i%2 else 'Tuch')


p = city_parts()
tribüne(p,-4.75,-34.4,radians(56.),10.,4)
pavillon(p,6.7,-38.6)
for t,o,a,farbe in ((.2,10.6,-.5,ROT),(.55,10.4,-.5,'e0a93c')):
    x, d, h = vor(LINKS,t,o)
    bude(p,x,d,h+a,farbe)
for t,o,a,farbe in ((.6,9.,.5,GRÜN),(.84,9.6,.5,ROT)):
    x, d, h = vor(RECHTS,t,o)
    bude(p,x,d,h+a,farbe)
for x,d,a,farbe in ((-7.5,-39.6,54.,'e0a93c'),(-9.4,-43.4,54.,ROT),(-8.6,-29.4,40.,'3f6a8f')):
    bude(p,x,d,radians(a),farbe)
for linie,plätze in ((LINKS,[(t,o) for o in (3.5,6.4) for t in (.1,.26,.42,.58,.74,.9)]),(RECHTS,[(t,o) for o in (3.5,6.2) for t in (.08,.2,.32,.44,.56,.7,.82,.94)])):
    for i,(t,o) in enumerate(plätze):
        x, d, _ = vor(linie,t+los.uniform(-.015,.015),o+los.uniform(-.2,.2))
        if plots.fits(x,d,.8,.8):
            cafétisch(p,x,d,(GRÜN,'c93a30','e8cf8a')[i*7//len(plätze)%3],los.choice((2,3,3)))
for x,d,a,farbe in ((5.4,-42.8,20.,None),(8.6,-42.6,14.,GRÜN),(6.9,-45.4,16.,'e0a93c'),(10.6,-39.6,10.,None),(12.2,-43.,8.,GRÜN),(9.9,-46.8,12.,None),(14.4,-40.6,6.,'e0a93c'),(15.6,-45.,4.,None),(12.8,-49.4,8.,GRÜN),(16.8,-50.,2.,None),
                    (5.9,-49.2,18.,None),(9.,-51.6,12.,None),(18.4,-42.6,2.,GRÜN),(14.2,-54.,6.,None)):
    biertisch(p,x,d,radians(a),farbe)
p.draw('Stände und Tische',0,0,0)


# Lamps, with pennants between them
p, köpfe = city_parts(), {}
for name,punkte in (('links',[vor(LINKS,t,8.4)[:2] for t in (.02,.36,.68,.98)]),('rechts',[vor(RECHTS,t,8.2)[:2] for t in (.06,.3,.52,.74,.98)]),('vorn links',[(-6.1,-26.6),(-7.2,-32.2),(-8.6,-37.6),(-10.6,-44.6)]),
                    ('vorn rechts',[(4.6,-34.6),(4.9,-40.4),(4.6,-46.4)]),('Garten',[(9.2,-36.8),(13.,-38.),(17.,-39.6)]),('Freithof',[(-6.9,-6.6),(-5.3,-2.9)]),('Süd',[(6.9,-3.2),(10.2,-3.4)])):
    köpfe[name] = [laterne(p,x,d) for x,d in punkte]
for name in ('links','rechts','vorn links'):
    for a,b in zip(köpfe[name],köpfe[name][1:]):
        girlande(p,a,b,.09*hypot(b[0]-a[0],b[1]-a[1]),18)
        girlande(p,(*a[:2],a[2]+.09),(*b[:2],b[2]+.09),.06*hypot(b[0]-a[0],b[1]-a[1]),13,lichter=True)
for a,b in zip(köpfe['Garten']+köpfe['vorn rechts'][:1],köpfe['Garten'][1:]+köpfe['vorn rechts'][1:2]):
    girlande(p,a,b,.35,16,lichter=True)
p.draw('Laternen und Wimpel',0,0,0)


# --- The parade ---------------------------------------------------------------------------------------------------------------

group('15  •  Parade')
for name,tone,shade in (('Fuchs','8e4f2e','633521'),('Rappe','40342e','2a211e'),('Schimmel','e6e0d3','bdb4a6')):
    surface(name,tone,.62,texture=(shade,(2.,2.,2.),.01))
surface('Mähne','2c2421',.8)
HORN = glatt([(-.02,-.22,.26),(.14,-.19,.3),(.27,-.05,.46),(.27,.15,.7),(.15,.33,.95)],3)


def pferd(q, x, d, turn, k, fell, mähne='Mähne', schritt=.1, blesse=True):
    """A horse at a walk with an arched neck. One unit is 2.7 m."""
    r = Lage(q,x,d,0.,turn,k)
    for x0,x1,r0,r1,z0,z1 in ((-.38,-.28,.08,.145,.49,.49),(-.28,-.06,.145,.13,.49,.47),(-.06,.14,.13,.14,.47,.48),(.14,.28,.14,.085,.48,.53)):
        r.tube((x0,0,z0),(x1,0,z1),r0,fell,r1,9)
    r.tube((.18,0,.53),(.35,0,.84),.105,fell,.066,8)
    r.tube((.33,0,.88),(.48,0,.65),.068,fell,.042,7)
    r.tube((.45,0,.69),(.5,0,.61),.05,fell,.04,7)
    if blesse:
        r.face([(.425,-.016,.86),(.425,.016,.86),(.545,.02,.66),(.545,-.02,.66)][::-1],'Tuch')
    for t in (-1,1):
        r.tube((.325,t*.035,.9),(.335,t*.045,.985),.02,fell,.005,4)
        for x0,f in ((.17,1.),(-.27,-1.)):
            g = (x0+t*f*schritt*.8,t*.08,.24)
            r.tube((x0,t*.075,.46),g,.055,fell,.034,6)
            r.tube(g,(x0+t*f*schritt*(.5 if t*f > 0 else 1.2),t*.08,.03),.032,fell,.03,5)
            r.vertical(x0+t*f*schritt*(.5 if t*f > 0 else 1.2),t*.08,0.,.05,.042,'Schwarz',.034,5)
        r.tube((.47,t*.045,.7),(.09,t*.05,.74),.008,'Schwarz',n=3)
        r.tube((.35,t*.066,.9),(.47,t*.046,.67),.011,'Schwarz',n=3)
    for i in range(5):
        r.tube((.17+.04*i,0,.61+.064*i),(.08+.045*i,0,.63+.064*i),.036,mähne,.008,4)
    r.tube((.33,0,.93),(.4,0,.83),.026,mähne,.01,4)
    r.tube((-.36,0,.55),(-.48,0,.42),.034,mähne,.04,5)
    r.tube((-.48,0,.42),(-.5,0,.16),.04,mähne,.01,5)
    return r


def reiter(x, d, turn, fell, mähne='Mähne', degen=True, schritt=.1):
    """An officer in a tailcoat with a green and white sash and a cocked hat."""
    r = pferd(p,x,d,turn,3.*mass(d),fell,mähne,schritt,fell != 'Schimmel')
    r.block(-.08,0,.55,.26,.31,.12,GRÜN)
    r.block(-.08,0,.495,.28,.316,.02,'Gold')
    for s in (-1,1):
        r.tube((-.05,s*.06,.63),(.06,s*.165,.47),.044,'Hosenweiß',.036,5)
        r.tube((.06,s*.165,.47),(.02,s*.17,.26),.037,'Schwarz',.03,5)
        r.tube((.01,s*.17,.24),(.1,s*.17,.24),.026,'Schwarz',.018,4)
        blüte(r,(-.05,s*.1,.86),.034,'Gold')
    r.vertical(-.05,0,.58,.865,.072,'Schwarz',.096,n=8)
    r.face([(.05,-.024,.7),(.05,.024,.7),(.062,.045,.85),(.062,-.045,.85)],'Tuch')
    r.tube((.045,.08,.85),(.04,-.07,.65),.022,GRÜN,n=4)
    lathe(r,-.045,0,[(.855,.036),(.89,.056),(.96,.054),(1.,.03)],'d9a57c',8)
    polygon(Lage(r,-.045,0,0,-pi/2),[(-.135,.955),(.135,.955),(.08,1.015),(0.,1.06),(-.08,1.015)],-.034,.068,'Schwarz')
    for i in range(3):
        blüte(r,(-.045,-.05+.05*i,1.06+.024*(i == 1)),.042,'Tuch' if i != 1 else GRÜN)
    r.tube((-.05,.09,.83),(.09,.05,.72),.028,'Schwarz',.024,4)
    if degen:
        r.tube((-.05,-.09,.83),(.1,-.15,.76),.028,'Schwarz',.024,4)
        r.tube((.1,-.15,.74),(.13,-.18,1.2),.011,'Zink',.004,4)
        blüte(r,(.1,-.15,.75),.028,'Gold')
    else:                                                      # he salutes with his hand at the hat
        r.tube((-.05,-.09,.83),(-.03,-.21,.88),.028,'Schwarz',.024,4)
        r.tube((-.03,-.21,.88),(-.01,-.075,.965),.024,'Tuch',.02,4)


def glied(d, breit, abstand=.95):
    """The places of one rank at the depth d."""
    for i in range(breit):
        yield (i,*zug(d,(i-(breit-1)/2)*abstand))


def marsch(x, d, h, jacke='Schwarz', hose='Hosenweiß', hut='zylinder', brust='Tuch', arme=None, schritt=.13):
    return mensch(p,x,d,h,FIG*mass(d),jacke,hose,hut=hut,schritt=schritt,brust=brust,arme=arme)


def hornträger(x, d, h, ton, ring):
    """He carries a big curved horn, covered with blossoms of one colour, whose mouth overflows with flowers."""
    f = marsch(x,d,h,arme=((.2,-.16,.42),(.27,.12,.6)))
    n = len(HORN)-1
    r = lambda i: .03+.12*(i/n)**1.2
    for i,(a,b) in enumerate(zip(HORN,HORN[1:])):
        f.tube(a,b,r(i),'e8c787' if i < 4 else ton,r(i+1),7)
    for i in range(3,n+1):
        c = HORN[i]
        for j in range(6):
            a = tau*(j+.5*(i%2))/6
            blüte(f,(c[0]+1.02*r(i)*cos(a),c[1]+1.02*r(i)*sin(a),c[2]+.3*r(i)*cos(a)),.03+.028*i/n,ring if i%3 == 0 else ton)
    c, m = HORN[-1], 26
    for j in range(m):
        z = 1-1.5*(j+.5)/m
        a, t = 2.4*j, sqrt(max(0.,1-z*z))
        blüte(f,(c[0]-.01+.17*t*cos(a),c[1]+.05+.17*t*sin(a),c[2]+.1+.17*z),.066,'4f8a4a' if j > m-6 else ring if j%5 == 2 else ton)


def spieler(x, d, h, instrument, jacke='2f4f86', hose='Hosenweiß'):
    """A bandsman."""
    m, hände = 'Messing', dict(trompete=((.22,-.05,.84),(.17,.05,.83)),posaune=((.32,-.04,.83),(.12,.05,.85)),tuba=((.16,-.1,.6),(.16,.12,.64)),sousaphon=((.14,-.08,.7),(.1,.12,.66)),
                               trommel=((.2,-.07,.67),(.2,.13,.67)),pauke=((.24,-.24,.68),(.24,.24,.68)),becken=((.2,-.08,.8),(.2,.08,.8)),klarinette=((.17,-.04,.72),(.14,.04,.78)),
                               flöte=((.12,-.24,.88),(.1,-.1,.87)))
    f = marsch(x,d,h,jacke,hose,'mütze',None,hände[instrument])
    if instrument == 'trompete':
        f.tube((.09,0,.885),(.36,0,.875),.016,m,n=4)
        f.tube((.36,0,.875),(.46,0,.872),.016,m,.062,8)
    elif instrument == 'posaune':
        f.tube((.09,-.02,.885),(.56,-.04,.82),.013,m,n=4)
        f.tube((-.04,.08,.93),(.26,.07,.91),.014,m,.02,4)
        f.tube((.26,.07,.91),(.36,.07,.905),.02,m,.08,8)
    elif instrument == 'tuba':
        f.tube((.16,.02,.46),(.16,.04,.88),.08,m,.1,8)
        f.tube((.16,.04,.88),(.18,.06,1.16),.07,m,.18,10)
    elif instrument == 'sousaphon':
        ring = [(.05+.05*cos(a),.2*cos(a),.78+.3*sin(a)) for a in (radians(-120+270*i/9) for i in range(10))]
        for a,b in zip(ring,ring[1:]):
            f.tube(a,b,.036,m,n=5)
        f.tube((-.02,-.02,1.14),(.1,-.02,1.25),.05,m,.07,7)
        f.tube((.1,-.02,1.25),(.23,-.02,1.27),.07,m,.22,14)
        f.tube((.232,-.02,1.27),(.236,-.02,1.27),.15,'8a6a2c',n=12)
    elif instrument == 'trommel':
        f.vertical(.2,.03,.46,.63,.105,'Tuch',n=10)
        for z in (.45,.61):
            f.vertical(.2,.03,z,z+.03,.115,ROT,n=10)
    elif instrument == 'pauke':
        f.tube((.25,-.13,.62),(.25,.13,.62),.2,'Tuch',n=14)
        for s in (-1,1):
            f.tube((.25,s*.1,.62),(.25,s*.136,.62),.213,GRÜN,n=14)
    elif instrument == 'becken':
        for s in (-1,1):
            f.tube((.22,s*.05,.82),(.23,s*.07,.82),.13,m,.04,10)
    elif instrument == 'klarinette':
        f.tube((.1,0,.86),(.27,0,.6),.014,'Schwarz',.028,4)
    else:
        f.tube((.1,.05,.89),(.13,-.32,.89),.012,'Zink',n=4)


def fahnenträger(x, d, h, farben, breit=1.35):
    k = FIG*mass(d)
    f = marsch(x,d,h,brust=GRÜN,arme=((.14,-.07,.62),(.13,.0,.84)))
    f.tube((.13,-.05,.5),(.05,-.05,2.02),.016,'Holz hell',n=5)
    blüte(f,(.05,-.05,2.06),.045,'Gold')
    fahnen.append((*f.punkt(.05,-.05,1.99),breit*k,farben))


def grenadier(x, d, h):
    f = marsch(x,d,h)
    f.tube((.11,-.13,.5),(-.05,-.16,1.26),.018,'Holz',n=3)
    blüte(f,(-.055,-.162,1.3),.055,blumen[int(abs(7*x+3*d))%8])


def schütze(x, d, h):
    f = marsch(x,d,h,'Jägergrün','e8e2d2','jäger',None)
    f.tube((.11,-.13,.5),(-.05,-.16,1.2),.018,'Holz',n=3)


def einheit(d0, reihen, abstand, breit, bau, quer=.95):
    """Ranks one behind the other from d0 on. abstand is their distance in real metres."""
    d = d0
    for _ in range(reihen):
        for i,x,e,h in glied(d,breit,quer):
            bau(x,e,h)
        d += abstand*mass(d)


p = city_parts()
reiter(*zug(-43.1),'Schimmel','Schimmel',degen=False)
for s,fell in ((-1,'Fuchs'),(1,'Rappe')):
    reiter(*zug(-41.5,s*2.5),fell,schritt=-.1)
töne = (('d8404e','fbf5e8'),('edc542','e2762f'),('ec7f9c','fbf5e8'),('fbf5e8','4f74bd'),('ee8f3c','fbe39a'),('8d5fa8','fbf5e8'))
for reihe,d in enumerate((-39.,-36.4)):
    for i,x,e,h in glied(d,5,1.55):
        hornträger(x,e,h,*töne[(i+4*reihe)%6])
d = -34.1                                                      # the drum major and his band
x, e, h = zug(d)
f = marsch(x,e,h,'2f4f86','Hosenweiß','zylinder',ROT,((.24,-.16,.8),(.1,.2,.52)))
f.tube((.22,-.17,.2),(.27,-.16,1.3),.016,'Zink',n=5)
blüte(f,(.272,-.16,1.34),.06,'Gold')
for reihe,(instrumente,abstand) in enumerate(((('trommel','trommel','trommel','trommel','trommel','trommel','trommel'),1.7),(('flöte','flöte','klarinette','klarinette','klarinette','flöte','flöte'),1.9),
                                              (('trompete',)*7,2.),(('posaune',)*7,2.1),(('becken','sousaphon','pauke','sousaphon','tuba','sousaphon','tuba'),2.))):
    d += abstand*mass(d)
    for i,x,e,h in glied(d,7,1.05):
        spieler(x,e,h,instrumente[i])
for i,x,e,h in glied(-26.,3,2.5):
    fahnenträger(x,e,h,((GRÜN,WEISS),(ROT,WEISS,ROT,WEISS),(GRÜN,WEISS))[i])
einheit(-24.7,5,2.1,8,grenadier)
for i,x,e,h in glied(-19.7,4,2.1):
    reiter(x,e,h,('Rappe','Fuchs','Schimmel','Fuchs')[i],schritt=.1 if i%2 else -.1)
for i,x,e,h in glied(-18.2,3,2.5):
    fahnenträger(x,e,h,((WEISS,GRÜN),(GRÜN,WEISS,GRÜN),(WEISS,GRÜN))[i])
einheit(-17.2,5,2.1,8,schütze)
for reihe,instrumente in enumerate((('trommel',)*7,('trompete',)*7,('sousaphon','tuba','pauke','tuba','sousaphon','posaune','sousaphon'))):
    for i,x,e,h in glied(-13.5+.62*reihe,7,1.):
        spieler(x,e,h,instrumente[i],'9c2f33')
for i,x,e,h in glied(-11.3,6,1.25):
    hornträger(x,e,h,*töne[(i+1)%6])
einheit(-10.2,5,2.2,8,grenadier)
for i in range(112,30,-9):                                     # the next companies round the corner of the church
    for j in range(8):
        x, e, h = stelle(i,(j-3.5)*.95)
        (schütze if i < 70 else grenadier)(x,e,h)
p.draw('Parade',0,0,0)


# --- Spectators ------------------------------------------------------------------------------------------------------------------

group('16  •  Zuschauer')
p, volk = city_parts(), Random(77)
TRAM = 3.9, 15.9                                               # the waiting tram: x of its nose and of its end
for seite in (-1,1):
    for reihe,(o,dicht) in enumerate(((5.,.86),(5.75,.78),(6.6,.55),(7.7,.22))):
        d = -57.
        while d < -4.8:
            g = mass(d)
            d += volk.uniform(.6,.86)*g
            x, e, h = zug(d,seite*(o+volk.uniform(-.18,.18)))
            quer = abs(e-straße(x))
            if volk.random() > dicht or quer < 1.75 or (quer < 2.3 and x > TRAM[0]-.6) or not plots.fits(x,e,.24*g,.24*g):
                continue
            kind = reihe == 0 and volk.random() < .3
            f = gast(p,x,e,h-seite*pi/2+volk.uniform(-.5,.5),FIG*g*(.62 if kind else 1.),fein=d < -20.,arm=volk.choice((0.,0.,0.,.5,1.)))
            if reihe < 2 and volk.random() < .24:              # a small paper flag in two colours
                f.tube((.14,-.14,.72),(.19,-.17,1.24),.011,'Holz hell',n=3)
                c, farben = .19*FIG*g, volk.choice(((GRÜN,'Tuch'),(GRÜN,'Tuch'),(ROT,'Tuch')))
                for i in range(2):
                    a, b = f.punkt(.19,-.17,1.24-.07*i), f.punkt(.19,-.17,1.17-.07*i)
                    p.face([a,b,(b[0]+c,b[1]-.1*c,b[2]-.05*c),(a[0]+c,a[1]-.1*c,a[2]-.05*c)],farben[i])
r = Random(18)                                                 # and those who stroll between the stalls
for x,d,n in ((-6.4,-44.6,3),(-8.6,-41.6,2),(-9.9,-38.8,2),(-6.2,-41.2,3),(-7.2,-34.8,2),(-9.6,-32.6,3),(-7.6,-26.4,2),(-5.4,-27.6,3),(-10.2,-27.4,2),(-6.6,-18.2,2),(-5.1,-16.4,3),(-3.9,-13.,2),(-4.2,-10.2,3),(-3.1,-9.2,2),
              (4.9,-13.,2),(5.6,-17.6,3),(6.4,-20.6,2),(5.4,-23.2,3),(8.4,-25.6,2),(7.4,-27.2,2),(9.6,-29.4,3),(12.9,-31.,2),(5.6,-36.2,2),(8.6,-36.2,3),(4.9,-40.8,2),(7.6,-41.2,2),(10.8,-41.6,2),(7.4,-47.6,3),(11.6,-47.,2),(6.4,-52.,3),(12.,-52.4,2),(-9.8,-48.6,3),(-12.4,-46.,2),
              (4.6,-8.2,2),(7.2,-5.,2),(-2.7,-8.4,2),(-3.3,-11.4,3),(-4.4,-14.7,2),(-6.5,-19.9,3),(-3.1,-17.2,2),(-4.1,-19.8,2),(4.2,-10.8,2),(5.3,-15.4,2),(4.7,-20.4,2),(6.3,-22.2,3),(-2.2,-6.6,2),(-3.9,-5.8,2),(-7.4,-21.6,2),(-7.4,-5.8,2),(-9.6,-6.8,2),(-12.4,-7.,3),(11.4,-7.6,2),(14.2,-8.6,2)):
    a = r.uniform(0.,tau)
    for i in range(n):
        g = mass(d)
        u, v = x+(i-(n-1)/2)*.8*g*cos(a), d+(i-(n-1)/2)*.8*g*sin(a)
        if plots.fits(u,v,.2*g,.2*g):
            gast(p,u,v,a+pi/2+r.uniform(-.5,.5),FIG*g*(.64 if i == 2 and r.random() < .6 else 1.),fein=d < -20.)
p.draw('Zuschauer',0,0,0)


# --- The tram -----------------------------------------------------------------------------------------------------------------------

group('17  •  Straßenbahn')
BAHN = -atan2(STEIG,1.)
p = city_parts()
q, k = Lage(p,0.,straße(0.),0.,BAHN), mass(-30.)
for v in (-2.37,-.93,.93,2.37):
    for i in range(-5,5):
        q.block(8.*i+4.,v*k,.011,7.99,.055,.03,'Eisen')
p.draw('Schienen',0,0,0)


def tram(p, teile=4, lang=1.21):
    """A low-floor tram in white and red that waits for the parade. No lettering."""
    s = Lage(p,TRAM[0],straße(TRAM[0]),0.,BAHN)
    s = Lage(s,0.,-1.65*k,.03,0.,6.*k)
    for i in range(teile):
        q, L = Lage(s,(i+.5)*lang,0.), lang-.07
        nase = .16 if i == 0 else 0., .16 if i == teile-1 else 0.

        def ring(z, a_, w=.2):
            a, b = -L/2+nase[0]*a_, L/2-nase[1]*a_
            return [(a,-.7*w if nase[0] else -w,z),(a+.1,-w,z),(b-.1,-w,z),(b,-.7*w if nase[1] else -w,z),
                    (b,.7*w if nase[1] else w,z),(b-.1,w,z),(a+.1,w,z),(a,.7*w if nase[0] else w,z)]
        wagen = 'Putz weiß' if nase[0] or nase[1] else 'Neusser Rot'
        rings(q,[ring(.03,.3,.17),ring(.09,.1),ring(.15,0.)],'Gummi')
        rings(q,[ring(.15,0.,.201),ring(.245,0.,.201)],'Neusser Rot',False)
        rings(q,[ring(.245,0.,.198),ring(.43,.7,.19)],'honey' if i%2 else 'smoke',False)
        rings(q,[ring(.43,.7,.199),ring(.47,.75,.199)],wagen,False)
        rings(q,[ring(.47,.75,.199),ring(.53,1.,.17)],'Putz weiß')
        for t in (-.31,.02,.33):
            for a in (-1,1):
                q.block(t*L,a*.196,.338,.03,.012,.2,wagen)
        for a in (-1,1):                                       # the doors
            q.block(.17*L,a*.197,.29,.17,.012,.28,'smoke')
        q.block(0,0,.56,.5*L,.22,.06,'Putz grau')
        if i < teile-1:
            q.block(L/2+.035,0,.28,.08,.3,.4,'Eisen')
        if i == 0:
            for a in (-1,1):
                q.block(-L/2+.03,a*.1,.2,.05,.05,.035,'Leuchte')


tram(p := city_parts())
p.draw('Straßenbahn',0,0,0)


# --- Trees and flags ------------------------------------------------------------------------------------------------------------------

group('18  •  Linden')
crowns = Batch([foliage('Laub '+h,h) for h in ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','f4f1e4','efc552','d8567a')])
twigs, wood = city_parts(), Random(1166)
linde, ahorn, kastanie = (1,2,3,4,7), (10,2,3,6), (9,5,10,2)


def zweig(p, r, h, shade, n, leaf=1.):
    """A spray of leaves that fans out from p."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, h, spread=1., shade=linde, sprigs=30, n=12):
    span = TreeSpan(x,d,0.,crowns,twigs)
    twigs.tube((x,d,-.05),(x,d,.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n)
    span.finish()


def linden(places, spread=1.05, sprigs=27, n=11):
    for x,d,h,art in places:
        if plots.fits(x,d,.3,.3):
            baum(x,d,h*mass(d),spread,art,sprigs,n)
            plots.reserve(x,d,.3,.3,0.,fixed=True)


def pflanzen(name, wind=.34):
    """Hand the finished plants over to Blender."""
    global twigs
    twigs.draw(name+' • branches',0,0,0)
    twigs = city_parts()
    crowns.flush(name)['breeze'] = wind


linden([(*vor(LINKS,t,8.7)[:2],7.2,art) for t,art in ((.18,linde),(.52,ahorn),(.84,linde))]+[(*vor(RECHTS,t,8.5)[:2],7.2,art) for t,art in ((.18,linde),(.41,linde),(.63,ahorn),(.87,linde))],sprigs=36,n=12)
linden([(-9.3,-30.8,6.6,linde),(-10.4,-35.6,6.8,ahorn),(-12.4,-41.4,6.8,linde),(-14.4,-46.6,6.8,linde),(-12.2,-52.4,6.6,kastanie),(-9.4,-57.4,6.4,linde)],sprigs=60,n=13)
pflanzen('Lime trees')
linden([(13.4,-42.6,6.4,linde),(17.4,-44.,6.8,kastanie),(12.6,-48.,6.4,ahorn),(16.6,-49.4,6.8,linde),(21.4,-45.6,7.,linde),(10.6,-55.,6.4,kastanie),(15.4,-55.4,6.6,linde),(20.8,-54.,7.,kastanie)],sprigs=56,n=13)
linden([(-6.8,-1.2,7.4,linde),(-5.7,.6,7.2,ahorn),(-7.8,1.6,7.4,kastanie),(-6.2,2.6,7.4,linde),(-5.3,-5.2,6.6,linde),(-7.2,-5.6,6.6,ahorn),(-9.4,-6.4,6.6,linde),(-11.8,-7.,6.8,ahorn),(-4.9,-3.4,6.8,kastanie),(6.7,-1.4,7.2,linde),(7.6,-3.9,6.8,linde),(9.8,-3.7,6.6,ahorn),(12.4,-4.6,6.6,linde),(15.,-5.3,6.6,linde),(17.8,-5.8,6.8,kastanie),(6.4,1.4,7.4,linde),(8.2,2.4,7.,ahorn)],sprigs=24,n=10)
pflanzen('Crown clusters')

group('19  •  Fahnen')


def hausfahne(nr, q, u, v, w, tief, lang, farben):
    """A long cloth that hangs from a pole which stands out from a wall. Everything in the metres of the frame q."""
    b, cols, rows = city_parts(), 6, 8
    vs = [q.punkt(u+.05*lang*(j/rows)*sin(2.4*j/rows+.9*i+nr),v-tief*i/cols,w+.06*tief*i/cols-lang*j/rows*(1.-.03*(i%3))) for i in range(cols+1) for j in range(rows+1)]
    for k,farbe in enumerate(farben):
        faces = [(t,t+1,t+rows+2,t+rows+1) for i in range(cols) for j in range(rows) if i*len(farben)//cols == k for t in (i*(rows+1)+j,)]
        used = sorted({e for f in faces for e in f})
        ort = {e:i for i,e in enumerate(used)}
        b.add([vs[e] for e in used],[tuple(ort[e] for e in f) for f in faces],farbe)
    b.draw(f'Hausfahne {nr}',0,0,0)['breeze'] = 1.
    p.tube(q.punkt(u,v+tief*.2,w-.02),q.punkt(u,v-tief*1.08,w+.09*tief),.07*q.k,'Holz hell',n=4)


p, nr = city_parts(), 0
for i,(q,w,l,erd,s,art) in enumerate(markt_fronten):
    for u,farben in (((-.36,(GRÜN,WEISS)),(.36,(WEISS,ROT)))[i%2:i%2+1] if i%3 else ((-.38,(GRÜN,WEISS)),(.38,(GRÜN,WEISS)))):
        nr += 1
        hausfahne(nr,q,u*w,-l/2-.15,erd+1.72*s,1.45,4.4,farben)
p.draw('Fahnenstangen',0,0,0)
for i,(x,d,z,breite,farben) in enumerate(fahnen):
    tricolour('Fahne %d'%(i+1),x,d,z,breite,farben,.12*sin(3.*i)-.1)


# --- The Obertor ------------------------------------------------------------------------------------------------------------------------

group('20  •  Obertor')


def obertor(q):
    """The gate at the south end of the old town, in real metres: a gatehouse between two round towers with cones."""
    m, hell, r = 'Torstein', 'Torstein hell', 4.3
    q.block(0,1.,7.4,11.,9.,14.8,m)
    dach(Lage(q,0,1.),11.4,9.,14.8,5.4,'Schiefer',m,hell,walm=.0,über=.4,ort=.1,dick=.3)
    f = Lage(q,0.,-3.5)
    öffnung(f,0.,0.,0.,4.4,7.4,'Schall',hell,rand=.6,vor=.5,spitz=True,n=5,bank=False)
    feld(f,-1.7,1.7,0.,2.6,-.03,'Holz')
    f.block(0,-.2,8.9,6.4,.4,.36,hell)
    for u in (-1.6,0.,1.6):
        öffnung(f,u,0.,9.9,.8,2.2,'honey' if u else 'Schall',hell,rand=.22,vor=.16,spitz=True,n=2)
    bogenfries(f,-3.4,3.4,13.8,0.,hell,.9,.6)
    for s in (-1,1):
        u, v = s*7.2, -2.2
        lathe(q,u,v,[(0,r+.45),(1.3,r+.4),(1.7,r),(14.6,r-.12)],m,18)
        for z in (5.9,10.6):
            lathe(q,u,v,[(z,r+.12),(z+.34,r+.12)],hell,18)
        for j in range(18):
            g = Lage(q,u,v,0,tau*j/18)
            g.block(0,-r-.05,14.2,.5,.3,.9,hell)
        lathe(q,u,v,[(14.6,r+.34),(15.2,r+.4)],hell,18)
        lathe(q,u,v,[(15.2,r+.55),(15.5,r+.4),(24.4,.12)],'Schiefer',18)
        knauf(q,u,v,24.2,2.4)
        for a in (-.9,-.3,.35,1.):
            g = Lage(q,u,v,0,a)
            for z in (3.2,8.,12.):
                if (z < 11.) == (abs(a) < .6):
                    öffnung(g,0.,-r-.02,z,.42 if z < 11. else .9,1.7,'Schall' if z < 11. else 'honey',hell,rand=.2,vor=.12,n=2,bank=False)


p = city_parts()
OBERTOR = 18.9, 1.9
obertor(Lage(p,*OBERTOR,-.05,-.14,.2))
p.draw('Obertor',0,0,0)


# --- The city, the harbour, the meadows and the Rhine -------------------------------------------------------------------------------------

group('30  •  Stadt und Hafen')
horizont = .4185
town = bd.City('Neuss',1209,near=8.,far=98.,top=.4262,level=-.03,turn=.42,shrink=.4,cell=(8.4,7.2),storey=.55,pitch=.41,haze=(.05,.36),start=3.6,paint=62.)
BECKEN = [(46.,-.25),(34.,5.35),(20.,11.9),(8.,17.5),(-4.,23.1),(-16.,28.7),(-30.,35.2),(-50.,44.6)]
RHEIN = [(-64.,75.),(-30.,69.),(0.,66.6),(30.,66.),(64.,70.)]


def wasser(name, tief, hell, himmel, kraft):
    """Still water between quays: its own blue with a share of the low sky."""
    g = bd._Graph(surface(name,tief,.16))
    ton = g.node('RGB')
    for frame,phase in moments:
        key(ton.outputs[0],'default_value',bd.mix(color(hell),bd._low_sky(phase),himmel),frame)
    glanz = g.node('MapRange',g.noise(1.1,3.,(.5,.5,.1)),.34,.68,.55,1.).outputs[0]
    g.set(g.bs.inputs['Emission Color'],ton.outputs[0])
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',glanz,g.daily({k:kraft*v for k,v in dict(day=1.,evening=.8,dawn=.72,dusk=.34,night=.09).items()})))
    return bd._fade(material(name),town.haze,town.sky)


wasser_hafen, wasser_rhein = wasser('Hafenwasser','2a6277','3f8aa6',.22,.36), wasser('Rheinwasser','5b8ea8','8fc0d6',.4,.62)


def strömen(way, half, drop):
    """The kit cuts the blocks along the river, the water is ours."""
    for a,b in zip(way,way[1:]):
        if town.near <= a[1] <= town.far and town.near <= b[1] <= town.far:
            ecken = [(e[0]-e[3]*o,e[1]+e[2]*o) for e,o in ((a,-half),(b,-half),(b,half),(a,half))]
            town.batch(a[1],'river').face([(x,d,town.base(min(town.far,max(town.near,d)))-drop*town.size(d)) for x,d in ecken],wasser_rhein if a[1] > 55. else wasser_hafen)


town._water = strömen
town.river(BECKEN,7.4,trees=False)
town.river(RHEIN,16.,trees=False)
town.reserve(*dort(0.,6.6),7.4,15.6,MD)
town.reserve(*OBERTOR,5.,4.)


def kai(x):
    """The middle of the harbour basin."""
    return 17.5-.4667*(x-8.)


def pegel(d):
    return town.base(d)-.45*town.size(d)


def silos(n, h, r, m='e6e2d8', haus=True):
    """A row of round storage bins with a gallery on top."""
    b = city_parts()
    for i in range(n):
        lathe(b,(i-(n-1)/2)*2.06*r,0,[(0,r),(h,r),(h+.3*r,.3*r)],m,14)
    b.block(0,0,h+.36*r,2.06*r*(n-.4),.4*r,.3*r,'9aa0a0')
    if haus:
        b.block(-(n/2+.32)*2.06*r,0,.62*h,.9*r,1.3*r,1.24*h,'b9bcb8')
    return b


def halle(w, l, h, wand, dach_):
    """A warehouse with its gable to the side."""
    b = city_parts()
    b.block(0,0,h/2,w,l,h,wand)
    dach(b,w,l,h,.3*l,dach_,wand,dach_,über=.03,ort=.03,dick=.03)
    for i in range(round(w/.5)):
        b.block((i+.5)*.5-w/2,-l/2-.01,.3*h,.26,.03,.55*h,'8a8f8e')
    return b


def mühle():
    """An old brick mill on the quay with its silo."""
    b, wand = city_parts(), bd.facade('a65c46',.2,.24,pane=(.42,.55),frame='c98f72',lit=.34)
    for u,w,l,h in ((0.,2.3,1.2,1.3),(-.8,.8,1.32,1.75)):
        b.block(u,0,h/2,w,l,h,wand)
        b.block(u,0,h+.02,w+.06,l+.06,.06,'cdb594')
        dach(Lage(b,u,0.),w,l,h+.05,.44,'6a5a54','a65c46','cdb594',über=.05,ort=.04,dick=.04)
    for i in range(3):
        b.vertical(1.5+.52*i,0,0,1.7,.27,'d3cdc0',n=14)
    b.block(2.02,0,1.8,1.66,.62,.2,'c6c0b3')
    return b


def stapel(reihen, lagen, seed):
    """Containers on the quay."""
    b, r = city_parts(), Random(seed)
    for i in range(reihen):
        for j in range(2):
            for k in range(r.randint(1,lagen)):
                b.block((i-(reihen-1)/2)*.56,.24*j,.1+.2*k,.53,.2,.19,r.choice(('b5502f','3f6d8a','c9a23c','5f7f57','ded6ca','8b3a35')))
    return b


ENTLANG = -atan2(.4667,1.)                                      # the bearing of the quays
for i,(x,o,parts,turn) in enumerate((
        (7.4,5.6,bd.crane(2.1,'slewing',tone='3f7f8f'),2.5),(10.4,5.7,bd.crane(2.3,'harbour',tone='3c6e8f'),pi/2+ENTLANG),(14.4,5.6,bd.crane(2.4,'slewing',tone='c9503f'),.6),
        (18.6,5.8,bd.crane(2.4,'harbour',tone='3c6e8f'),pi/2+ENTLANG),(22.6,5.6,bd.crane(2.2,'slewing',tone='d9a13a'),2.6),
        (8.6,8.6,mühle(),ENTLANG),(13.2,8.4,silos(5,1.75,.34),ENTLANG),(17.,8.8,silos(4,2.3,.42,'d9d4c6'),ENTLANG),(21.,8.4,halle(2.8,1.4,.7,'b9705a','7b5a52'),ENTLANG),
        (12.2,5.5,stapel(3,3,4),ENTLANG),(16.4,5.6,stapel(3,3,5),ENTLANG),(20.6,5.6,stapel(4,2,6),ENTLANG),
        (10.8,11.4,halle(3.,1.4,.62,'c9c3b6','8f9aa0'),ENTLANG),(15.4,11.8,halle(3.2,1.5,.66,'dcd6c8','a4553f'),ENTLANG),(-7.6,5.8,bd.crane(2.,'slewing',tone='3c6e8f'),.5),(-11.,8.4,silos(4,1.6,.34),ENTLANG))):
    town.put(parts,x,kai(x)+o,turn,name=f'Hafen {i+1}',flood=.14,clear=.05)
town.put(bd.chimney(3.6,bands=None,tone='b98a72',steam=1.1),23.6,kai(23.6)+10.6,name='Hafenschlot')
for name,x,o,l,turn,rumpf in (('Frachtschiff',9.4,.7,6.4,ENTLANG,'35566e'),('Binnenschiff',18.8,-.4,5.8,ENTLANG+pi,'8e3b30'),('Schlepper',14.2,-1.9,1.9,ENTLANG+pi-.1,'3d6c50')):
    d = kai(x)+o
    bd.put(bd.ship(l,'tug' if l < 2. else 'cargo',hull=rumpf),name,x,d,pegel(d),turn,haze=.08,sky=town.sky)
for u,t,parts,name in ((-7.6,.4985,bd.church(3.9,1,wall='redbrick',head='needle',cap='slate',roof='redtile'),'Kirche im Norden'),(-14.4,.489,bd.church(3.7,2,wall='redbrick',head='spire',cap='copper',roof='slate'),'Kirche in der Nordstadt')):
    town.put(parts,*town.spot(u,t),.5,name=name,flood=.3)

# Düsseldorf stands on the far bank: one bridge of cables, the Rhine tower and the high-rise blocks around it


def rheinturm(h):
    """The tower of 240 m on three flat fins, its basket at three quarters of the height."""
    b = city_parts()
    lathe(b,0,0,[(0,.036*h),(.03*h,.027*h),(.4*h,.0185*h),(.69*h,.015*h)],'d3cdc3',14)
    lathe(b,0,0,[(.68*h,.017*h),(.705*h,.042*h),(.722*h,.058*h),(.733*h,.062*h)],'8f979e',18)
    lathe(b,0,0,[(.733*h,.062*h),(.745*h,.064*h),(.752*h,.056*h)],'ece4d6',18)
    lathe(b,0,0,[(.752*h,.05*h),(.768*h,.046*h),(.772*h,.03*h),(.8*h,.017*h),(.81*h,.012*h)],'a9b0b5',16)
    b.vertical(0,0,.8*h,.92*h,.0085*h,'e4ded2',.006*h,n=8)
    b.vertical(0,0,.92*h,h,.006*h,'c04a3a',.003*h,n=6)
    for z in (.735,.99):
        b.block(0,-.064*h if z < .9 else 0.,z*h,.016*h,.016*h,.016*h,bd._spark('ff4a30',9.))
    return b


def harfe(h, reach, ends, width, cables=4, deck=.16):
    """The cable-stayed bridge: two plain steel stems, parallel cables and a level deck."""
    b, road = city_parts(), deck*h
    b.block((ends[0]+ends[1])/2,0,road,ends[1]-ends[0],width,.034*h,'cfd4d6')
    for y in (-.5*width,.5*width):
        b.block(0,y,.5*h,.034*h,.026*h,h,'dfe2e2')
        for k in range(1,cables+1):
            z = road+(h-road)*k/cables*.97
            for s,r in zip((-1,1),reach):
                b.tube((0,y,z),(s*r*k/cables,y,road),.0085*h,'e6e3db',n=3)
    b.block(0,0,h+.01*h,.02*h,.02*h,.02*h,bd._spark('ff4a30',9.))
    for x in (ends[0]*.7,ends[1]*.55,ends[1]*.85):
        b.block(x,0,.4*road,.05*h,.7*width,.8*road,'b3a99d')
    return b


def scheiben_haus(h):
    """Three thin slabs side by side, the middle one tallest."""
    b = city_parts()
    glas = bd.facade('b9c9c8',.09*h,.055*h,pane=(1.1,.52),glass=('4f7079','7fa3a8'),lit=.26,haze=None)
    for y,shift,l,top in ((-.11,-.13,.66,.9),(0.,.02,.8,1.),(.11,.16,.66,.9)):
        b.block(shift*h,y*h,.5*top*h,l*h,.075*h,top*h,glas)
        b.block(shift*h,y*h,(top+.006)*h,(l+.01)*h,.085*h,.014*h,'dfe4e4')
    return b


town.put(harfe(2.35,(2.3,3.),(-3.6,4.4),.42),*town.spot(-8.35,.4292),.16,name='Schrägseilbrücke',haze=.4,flood=.2)
town.put(rheinturm(4.7),*town.spot(-4.9,.4282),name='Rheinturm',haze=.36,flood=.3)
for u,t,h,w,stil,ton in ((-7.2,.4274,1.75,.62,'glass',None),(-6.35,.4272,1.35,.8,'fins',None),(-3.75,.4274,1.2,.9,'ribbon','d8d4ca'),(-10.6,.4276,1.5,.7,'stone','e2d8c6'),(-12.2,.4274,1.1,1.2,'slab','e6e0d4'),(-15.8,.4276,1.3,.9,'glass',None),
                         (6.5,.4274,1.1,1.2,'slab','e6e0d4'),(8.4,.4272,1.4,.7,'glass',None),(9.4,.4274,.95,1.1,'ribbon','d8d4ca'),(12.4,.4274,1.3,.9,'slab','ddd6c8'),(15.2,.4272,1.05,1.4,'slab','e6e0d4'),(19.4,.4274,1.25,.8,'glass',None),(-19.6,.4274,1.,1.3,'slab','ddd6c8')):
    town.put(bd.skyscraper(h/.7,w,.6,style=stil,**({'tone':ton} if ton else {})),*town.spot(u,t),.25,name='Hochhaus in Düsseldorf',haze=.4)
town.put(scheiben_haus(2.3),*town.spot(-5.75,.4272),.2,name='Dreischeibenhaus',haze=.42)
for u,t,h in ((-9.4,.4274,2.),(7.4,.4274,1.9),(11.,.4272,2.1),(-13.8,.4274,1.9)):
    town.put(bd.church(h,1,wall='redbrick',head='spire',cap='copper'),*town.spot(u,t),.4,name='Kirchturm in Düsseldorf',haze=.4,flood=.2)


def mitgehen(b, d0, turn):
    """Bend a long model to the fall of the ground, which drops away with the distance."""
    b.vs = [(x,y,z+pegel(d0+x*sin(turn)+y*cos(turn))-pegel(d0)) for x,y,z in b.vs]
    return b


BRÜCKE, schräg = (11.6,66.4), 1.17
bd.put(mitgehen(bd.bridge(19.,2.3,'arch',width=.7,spans=2,tone='5f7a80'),BRÜCKE[1],schräg),'Eisenbahnbrücke',*BRÜCKE,pegel(BRÜCKE[1]),schräg,haze=.2,sky=town.sky,flood=.2,paint=True)
town.reserve(*BRÜCKE,20.,1.6,schräg)


def frei(x, d):
    """Where houses may stand: not on the lawns before the harbour and not in the meadows before the Rhine."""
    return not (d < 77. and d > 35.5 or x > PROMENADE[0]-.5 and d < kai(x))


def viertel(x, d):
    r = town.rng.random()
    if d > 76.:
        return 'quarter' if r < .74 else 'park'
    if x > 2. and d < kai(x)+17.:
        return 'industry' if r < .66 else 'park' if r < .94 else 'quarter'
    return 'old' if r < .5 else 'quarter' if r < .84 else 'park'


for i,(x0,d0,x1,d1) in enumerate(((-40.,38.6,-19.,40.6),(-16.,41.4,-4.,42.6),(-34.,46.8,-14.,48.4),(-9.,49.4,4.,50.),(9.,40.4,26.,38.4),(14.,46.4,36.,44.6),(-27.,38.8,-31.,54.),(-10.6,38.,-13.4,53.),(24.,37.,28.6,54.),(5.4,40.,6.6,53.))):
    n = round(hypot(x1-x0,d1-d0)/.62)                          # hedges and rows of trees between the fields
    for j in range(n):
        if los.random() < .82:
            t = (j+los.random()*.6)/n
            town.tree(x0+(x1-x0)*t,d0+(d1-d0)*t,los.uniform(.13,.2) if i%3 else los.uniform(.17,.27))
for i in range(26):                                            # and on the lawns of the harbour
    x = 5.+20.*i/25+los.uniform(-.3,.3)
    if abs(x-OBERTOR[0]) > 2.4:
        town.tree(x,kai(x)-5.1,los.uniform(.2,.27))
    if i%3 and 6. < x < 24.:
        town.tree(x,los.uniform(3.8,4.4),los.uniform(.42,.6))
town.fill(viertel,roofs=('a3523c','8f4736','b8664a','6b625e','a85a42','7d4032','5d5f66'),walls=('efe4cf','e4d3b0','f3ead9','d9d3c8','c98a6a','ead9c6','b5694f'),roof=('gable','gable','hip','flat'),
          lamps=5,lit=.34,glow=1.1,leafy=1.9,parks=0.,squares=.02,where=frei)
town.stats()

# The lawns before the basin and the meadows before the Rhine, each in one skin
rasen, kies = bd._matter('8ea25e',town.haze,town.sky,shade=.76,grain=.9), bd._matter('d3c3a2',town.haze,town.sky,shade=.86,grain=1.2,pools=.4)
p, leute, r = city_parts(), city_parts(), Random(4)


def wiese(x, t):
    """A place on the lawns, t from their near edge to the quay."""
    d = PROMENADE[1]+(kai(x)-5.-PROMENADE[1])*t
    return x, d, town.base(max(8.,d))


stufen = (0.,.14,.27,.4,.53,.6,.73,.87,1.)
for i in range(23):
    a, b = PROMENADE[0]+i, PROMENADE[0]+i+1.
    if kai(b)-5. < PROMENADE[1]:
        break
    for t,o in zip(stufen,stufen[1:]):
        p.face([wiese(a,t),wiese(b,t),wiese(b,o),wiese(a,o)],kies if t == .53 else rasen)
p.draw('Continuous park',0,0,0)
for i in range(34):
    x, d, z = wiese(r.uniform(4.8,21.),.565)
    if abs(x-OBERTOR[0]) > 2.2 and abs(x-7.6) > .2:
        for j in range(r.choice((1,2,2,3))):
            gast(leute,x+.16*j,d+r.uniform(-.1,.1),r.uniform(0.,tau),.36,z=z+.01,fein=False)
leute.draw('Spaziergänger',0,0,0)
felder = [bd._matter(t,town.haze,town.sky,shade=.82,grain=1.1) for t in ('8aa658','d6bd66','6f924a','a3b562','dfcb80','66864a','b9b45e')]
p, r, art = city_parts(), Random(5), {}
xs, ds = np.arange(-50.,50.1,2.5), np.linspace(33.5,58.8,18)
for x0,x1 in zip(xs,xs[1:]):
    for d0,d1 in zip(ds,ds[1:]):
        x, d = (x0+x1)/2, (d0+d1)/2
        feldnr = floor((x+.5*d+3.*floor(d/6.))/8.), floor(d/6.)
        m = art.setdefault(feldnr,felder[0] if r.random() < .2 or d > 55.5 else r.choice(felder))
        p.face([(u,v,town.base(v)-.03) for u,v in ((x0,d0),(x1,d0),(x1,d1),(x0,d1))],m)
p.draw('Field',0,0,0)

group('31  •  Bergisches Land')
bd.plain('Rheinland',77,near=98.,far=172.,level=town.base(98.)-.05,top=horizont,haze=(.42,.54),paint=60.,shrink=.3,woods=.26,villages=.12)
bd.hills('Bergisches Land',[(-34,.7),(-24,.85),(-16,.62),(-10,.9),(-5,.72),(1,.8),(7,1.),(13,1.25),(19,1.05),(26,.85),(34,.9)],d=206.,foot=horizont-.001,haze=.52,sky=.08,seed=5,detail=.8,rugged=.25,canopy=.04)


# --- Lights ------------------------------------------------------------------------------------------------------------------------------------

group('40  •  Licht')
for (x,d,z),k in ((g[:3],g[3]) for g in glows):
    lamp('Laterne • Licht',xyz(x,d,z),58.*k*(mass(d)/.4)**1.4,.16,'ffb868')
for (x,d,z),kraft,(a,b,h) in (((-5.6,-2.4,.4),220,(-1.4,.2,3.6)),((-5.4,-9.4,5.),380,(-.6,0.,4.6)),((5.4,-10.6,4.8),360,(1.6,0.,4.2)),((8.8,-4.6,4.2),300,(2.2,4.6,3.2)),((8.4,1.2,.5),190,(2.,8.8,3.8)),
                             ((*dort(1.4,4.6),7.1),150,(0.,8.6,6.6)),((*dort(-.4,1.8),9.9),110,(0.,8.6,7.2)),((-4.4,-7.6,.4),260,(0.,1.2,8.6))):
    u, v = dort(a,b)
    lamp('Strahler am Münster',xyz(x,d,z),kraft,.4,'ffcf94',xyz(u,v,h*MK))
for d in (-8.4,-12.4,-16.6,-21.,-26.,-31.2,-36.6,-42.4):           # festive light over the column
    for seite in (-3.2,3.2):
        x, e, _ = zug(d,seite)
        lamp('Festbeleuchtung',xyz(x,e,5.6*mass(d)),30.*(mass(d)/.4)**1.6,.5,'ffc98c')
for u,v in ((-1.8,-2.6),(1.8,-2.6),(0.,-3.)):
    x, d = OBERTOR[0]+u*cos(-.14)-v*sin(-.14), OBERTOR[1]+u*sin(-.14)+v*cos(-.14)
    lamp('Strahler am Obertor',xyz(x,d,.5),120,.3,'ffcf94',xyz(OBERTOR[0]+.6*u,OBERTOR[1],2.4))
print('LAMPEN',len(glows),'FAHNEN',len(fahnen)+nr)
