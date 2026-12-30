"""Osnabrück. Over the market and the crooked lanes to St Peter's cathedral, whose two western towers do not match.

The camera looks east-south-east, bearing about 112 degrees, so the evening sun stands on the right. The west fronts turn
towards the viewer, and the long north side of the cathedral runs off to the left, in shade except at dawn. From left to
right follow the cathedral, St Mary's, the town hall of the Peace of Westphalia and far out the spire of St Catherine's.
Pulled in for the picture: St Mary's and the town hall stand half as far in front of the cathedral as they do, and
St Catherine's, 46 degrees off to the right, has moved to the edge. The town hall, whose front looks east onto the market,
is turned round with the market so that its emperors can be seen.

One metre is about 5.5 m at the cathedral, 7 m in the market and 4.5 m in the lanes at the front.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

neigung, ziel = 20., 4.2
kipp = radians(neigung)
aim_camera(xyz(0.,-focus*cos(kipp),ziel+focus*sin(kipp)),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_paving, city_parts
from city_plots import Plots
from civic import archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

plots, los = Plots(), Random(1648)
KIRCHE = radians(22.)                     # the churches point east, 22 degrees left of the line of sight
sommer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')

for name,tone,shade in (
        ('Putz weiß','f6f0e2','ddd2bd'), ('Putz creme','f2e0b8','d7be90'), ('Putz gelb','eeb942','cf952c'), ('Putz rosa','e39c8c','c07c6c'),
        ('Putz grau','c6c6c2','a2a19c'), ('Putz grün','b4c4a4','8fa27e'), ('Putz ocker','dda862','b88548'), ('Putz blau','a5bccb','8199ab'),
        ('Stuck','f4ebda','d8cab0'), ('Pflaster','9a8d82','7a6e65'), ('Rasen','86975a','5f7341'), ('Sockelstein','aa9f90','81776b'), ('Beet','6f8046','53623a')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Domstein','dcbb86','a98a5c'), ('Domstein hell','eed9b0','cdb27f'), ('Domstein dunkel','a8906c','7b684c'), ('Marienstein','dccba4','ab9670'),
                        ('Marienstein hell','eee2c4','cfbd95'), ('Ratsstein','d9c6a6','b09a78'), ('Ratsstein hell','efe3ca','d0be9b')):
    surface(name,tone,.76,texture=(shade,(1.5,1.7,2.4),.014))
for name in ('Domstein','Marienstein','Ratsstein'):
    city_bond(material(name),course=.125)
city_bond(surface('Ziegel','a5573e',.78,texture=('7b3d2d',(2.1,2.3,2.6),.012)),course=.1)
for name,tone,shade in (('Pfanne rot','bb5636','86382a'), ('Pfanne hell','c96f4c','974a33'), ('Pfanne braun','8f4b37','62312a'), ('Pfanne alt','a5604a','74402f'),
                        ('Pfanne dunkel','6d5650','4b3b38')):
    city_pantiles(name,tone,shade,rib=.14,course=.1)
for name,tone,shade in (('Schiefer','77736c','514e4a'), ('Ratsdach','555a60','383c42')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.016)),course=.12)
city_paving(surface('Marktpflaster','bfae9b',.82,texture=('958572',(1.6,1.8,2.),.014)),.36,.3,radians(28))
city_paving(surface('Domplatz','cdbda4',.82,texture=('a3937c',(1.5,1.7,2.),.014)),.42,.34,KIRCHE)
for name,tone,shade in (('Eiche','46332a','2c211c'), ('Eiche braun','6b4431','47291e'), ('Eiche rot','7c3a2b','53261e'), ('Eiche grau','66605a','474340'), ('Tür','4f6157','36463e')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Kupfer','86b8a0',.52,.15,('5b907c',(3.1,3.3,1.4),.012))
surface('Gold','efbd55',.3,.65)
surface('Bronze','5f7a66',.5,.3,('3f5a4c',(3.,3.,1.6),.012))
surface('Eisen','30363c',.45,.35)
surface('Schall','4a443e',.85)
surface('Brunnenwasser','4d7f8c',.12,.3)
surface('Tuch','fbf3e2',.75)
surface('Gummi','2b2c2f',.8)
city_paving(surface('Kopfstein','8f837b',.8,texture=('6f645d',(2.6,2.8,3.),.02)),.2,.16,radians(8))
surface('Kiesweg','c9ac7c',.85,texture=('a68a5f',(2.,2.2,2.4),.014))


def leuchtend(name, tone, scheibe, **kraft):
    """Glass that glows by itself, with a strength for each time of day."""
    bs = surface(name,scheibe,.26,.2).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft[phase],frame)


leuchtend('Domglas','ffb765','333a48',night=2.1,dusk=1.5,dawn=.3,day=.01,evening=.1)
leuchtend('Ratsglas','ffbd6e','3a3f45',night=2.6,dusk=1.9,dawn=.4,day=.01,evening=.08)
leuchtend('Leuchte','ffdc9c','ffe9bd',night=5.6,dusk=5.4,dawn=3.,day=.35,evening=3.6)
scheiben = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
laden = ('honey','amber','cool','honey','smoke','honey')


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


def feld(f, u0, u1, z0, z1, y, m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m):
    """A flat timber of width w from a to b, both (u, z), in the plane v = y."""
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


def öffnung(f, u, y, z, w, h, glas, m=None, *, rand=.05, vor=.045, spitz=False, n=4, stäbe=0, bank=True):
    """An arched opening with its moulding, mullions and sill."""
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
    for i in range(stäbe):
        c = ((i+1)/(stäbe+1)-.47)*w
        f.block(u+c,y-.022,z+(h-.6*w)/2,.034,.024,h-.6*w,m)
    if bank:
        f.block(u,y-vor*.6,z-.025,w+2*rand+.05,vor*1.5,.05,m)


def zwilling(f, u, y, z, w, h, m, glas='Schall'):
    """Two small arches under a blind one, a colonnette between them."""
    öffnung(f,u,y,z-.02,w,h+.18,'Domstein dunkel',m,rand=.04,vor=.05,n=3)
    for s in (-1,1):
        f.face([(u+s*.25*w+a,y-.02,z+b) for a,b in bogen(.38*w,h,n=2)],glas)
    f.vertical(u,y-.035,z,z+h-.16*w,.024,m,n=5)


def zahnfries(f, u0, u1, z, y, m, t=.16, h=.12):
    """The small arches of a corbel table, as teeth."""
    n = max(2,round((u1-u0)/t))
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,y-.03,z,.52*(u1-u0)/n,.06,h,m)


def dach(q, w, l, h, rise, m, wand=None, rand='Stuck', *, über=.1, ort=.07, walm=0., dick=.06):
    """A roof over w x l with its wall plate at h and its ridge along u. walm is the share of the gable that is hipped."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, first = a+ort, b+über, h-k*über, h+rise
    g, z = walm*b, h+(1-walm)*rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*g,z),(s*(A-g),0,first),(-s*(A-g),0,first),(-s*A,-s*g,z)] if walm else
               [(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,first),(-s*A,0,first)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],rand)
        if wand:
            q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,s*g,z),(s*a,-s*g,z)] if walm else [(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,first)],wand)
        if walm:
            q.face([(s*A,-s*g,z),(s*A,s*g,z),(s*(A-g),0,first)],m)
            q.face([(s*A,-s*g,z-dick),(s*A,s*g,z-dick),(s*A,s*g,z),(s*A,-s*g,z)],rand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,-t*s*g,z-dick),(s*A,-t*s*g,z),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rand)
    if not walm:
        q.block(0,0,first+.005,2*A,.09,.05,m)


def knauf(q, u, v, z, h, m='Gold', kreuz=False):
    """A ball and a rod on top of a roof, with a cross if asked."""
    q.vertical(u,v,z-.06,z+h,.02*h+.008,m,.012,n=4)
    lathe(q,u,v,[(z+.1*h,.02),(z+.2*h,.11*h),(z+.3*h,.02)],m,6)
    if kreuz:
        q.block(u,v,z+.74*h,.34*h,.03,.05*h,m)


def pult(q, u0, u1, v0, v1, z0, z1, m):
    """A lean-to roof that climbs from u0 to u1."""
    p = [(u0,v0,z0),(u0,v1,z0),(u1,v1,z1),(u1,v0,z1)]
    q.face(p if u0 > u1 else p[::-1],m)


group('10  •  Boden')
p = city_parts()
for i in range(28):
    for j in range(22):
        x, d = -70.+5*i, -72.+4*j
        p.face([(x,d,0.),(x+5,d,0.),(x+5,d+4,0.),(x,d+4,0.)],'Pflaster')
p.draw('Road bed',0,0,0)


def dort(a, b):
    """A place in the grid of the cathedral: a to the south of its west front, b to the east."""
    return DOM[0]+a*cos(KIRCHE)-b*sin(KIRCHE), DOM[1]+a*sin(KIRCHE)+b*cos(KIRCHE)


DOM, DK = (-.55,-1.6), 1.05
MARIEN, RAT = (6.5,-17.6), (5.1,-25.3)


group('11  •  Dom')


def rose(f, u, y, z, r, m):
    """The round window of the west front."""
    f.face([(u+r*cos(2*pi*i/28),y-.01,z+r*sin(2*pi*i/28)) for i in range(28)],'Domglas')
    archivolt(f,u,y-.1,z,r,r,.1,.1,m,28,0,2*pi)
    archivolt(f,u,y-.06,z,.17*r,.17*r,.04,.05,m,12,0,2*pi)
    at = lambda s,a: (u+s*r*cos(a),y-.045,z+s*r*sin(a))
    for i in range(12):
        a = 2*pi*(i+.5)/12
        f.tube(at(.2,a),at(.76,a),.02,m,n=4)
        mitte = at(.76,a+pi/12)
        for j in range(4):
            c, e = (a+pi/12+(t/4-.5)*pi for t in (j,j+1))
            f.tube(*((mitte[0]+.2*r*cos(t),y-.045,mitte[2]+.2*r*sin(t)) for t in (c,e)),.018,m,n=4)


def turm(q, w, l, h, simse, m, hell, sockel=.3):
    """The shaft of a tower with its plinth and string courses."""
    q.block(0,0,h/2,w,l,h,m)
    q.block(0,0,sockel/2,w+.16,l+.16,sockel,hell)
    for z,o,t in simse:
        q.block(0,0,z,w+o,l+o,t,hell)


def dom(q):
    """St Peter's. u runs south along the west front, v east along the nave. One unit is about 6 m."""
    m, hell, dunkel = 'Domstein', 'Domstein hell', 'Domstein dunkel'
    # The broad south-west tower
    t = Lage(q,2.02,1.28)
    turm(t,2.55,2.55,8.5,((2.3,.1,.09),(4.35,.1,.09),(6.25,.12,.1),(8.5,.22,.17)),m,hell,.36)
    for k in (0,3):
        f = Lage(t,0,0,0,k*pi/2)
        f = Lage(f,0,-1.275)
        for s in (-1,1):
            f.block(s*1.1,-.07,3.12,.36,.15,6.24,m)
            f.face([(s*1.1-.18,-.146,6.24),(s*1.1+.18,-.146,6.24),(s*1.1+.18,0,6.5),(s*1.1-.18,0,6.5)],hell)
            öffnung(f,s*.47,0,6.62,.5,1.52,'Schall',hell,spitz=True,stäbe=1,rand=.06,vor=.06)
        öffnung(f,0,0,4.7,.42,1.15,'Domglas',hell,spitz=True,stäbe=1,rand=.06)
        for s in (-1,1):
            öffnung(f,s*.6,0,2.62,.36,1.2,dunkel,hell,spitz=True,rand=.05)
        öffnung(f,0,0,2.75,.24,.8,'Schall',hell,spitz=True,rand=.05)
        zahnfries(f,-1.2,1.2,8.33,0,hell,.2,.14)
    rings(t,[[(s*r,c*r,z) for s,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((8.58,1.45),(8.68,1.42),(8.98,1.04),(10.05,.05))],'Kupfer')
    knauf(t,0,0,10.02,.8,kreuz=True)
    # The slim one, all Romanesque
    t = Lage(q,-1.98,.84)
    turm(t,1.64,1.64,7.7,((1.5,.08,.08),(3.02,.08,.08),(4.55,.08,.08),(6.1,.08,.08),(7.7,.18,.14)),m,hell,.36)
    for k in (0,3):
        f = Lage(t,0,0,0,k*pi/2)
        f = Lage(f,0,-.82)
        for s in (-1,1):
            f.block(s*.73,-.03,3.85,.17,.07,7.6,hell)
        for z in (2.9,4.43,5.98,7.55):
            zahnfries(f,-.63,.63,z,0,hell,.14,.12)
        öffnung(f,0,0,1.95,.18,.66,'Schall',hell,rand=.05,n=3)
        for s in (-1,1):
            öffnung(f,s*.3,0,3.3,.36,.88,dunkel,hell,rand=.04,n=3)
            for z in (4.82,6.38):
                zwilling(f,s*.33,0,z,.46,.72,hell)
    rings(t,[[(s*r,c*r,z) for s,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((7.76,.95),(7.84,.93),(8.05,.76),(9.55,.04))],'Kupfer')
    knauf(t,0,0,9.52,.7)
    # Between them the portal, the rose and a gable
    f = Lage(q,-.2,.3)
    f.block(0,.5,1.9,1.98,1.,3.8,m)
    polygon(f,[(-.98,3.8),(.98,3.8),(0,5.35)],.02,1.,m)
    for s in (-1,1):
        balken(f,(s*1.03,3.74),(0,5.4),.13,-.02,hell)
        f.block(s*.92,-.03,1.9,.12,.07,3.8,hell)
    knauf(f,0,.1,5.36,.55,kreuz=True)
    f.block(0,-.12,.82,1.36,.26,1.64,m)
    polygon(f,[(-.74,1.62),(.74,1.62),(0,2.02)],-.27,.27,hell)
    for i,(w,h,vor) in enumerate(((1.04,1.42,.13),(.82,1.3,.085),(.6,1.18,.05))):
        öffnung(f,0,-.25-.007*i,.06,w,h,'Eiche braun' if w < .7 else dunkel,hell,rand=.06,vor=vor,bank=False)
    f.face([(a,-.272,.86+b) for a,b in bogen(.58,.36)],hell)
    for i in range(3):
        f.block(0,-.36-.13*i,.09-.03*i,1.5+.2*i,.26,.06,hell)
    f.block(0,-.03,2.06,1.9,.08,.07,hell)
    rose(f,0,0,2.92,.62,hell)
    for i in range(5):
        öffnung(f,(i-2)*.25,0,3.88,.15,(.42,.6,.72,.6,.42)[i],dunkel,hell,rand=.03,vor=.03,n=2,bank=False)
    # Nave and aisles
    q.block(-.2,5.25,1.75,2.2,8.1,3.5,m)
    dach(Lage(q,-.2,5.3,0,pi/2),8.1,2.2,3.5,1.3,'Schiefer',None,hell,ort=0.)
    for u in (-1.9,1.5):
        q.block(u,5.9,1.,1.2,6.9,2.,m)
    pult(q,-2.6,-1.29,1.68,9.34,1.96,2.62,'Schiefer')
    pult(q,2.2,.89,2.5,9.34,1.96,2.62,'Schiefer')
    f = Lage(q,-2.5,0,0,-pi/2)
    q.block(-2.52,5.9,.14,.1,6.9,.28,hell)
    zahnfries(f,-9.3,-2.5,1.8,0,hell,.18,.13)
    for i in range(5):
        c = -(2.5+.68+1.36*i)
        f.block(c+.68,-.04,.98,.16,.09,1.96,hell)
        if i == 2:
            f.block(c,-.14,.72,1.08,.3,1.44,m)
            polygon(f,[(-.6+c,1.42),(.6+c,1.42),(c,1.86)],-.31,.31,hell)
            for w,h,vor in ((.8,1.18,.1),(.56,1.04,.05)):
                öffnung(f,c,-.29 if w > .6 else -.298,.05,w,h,'Eiche' if w < .6 else dunkel,hell,vor=vor,bank=False)
        else:
            öffnung(f,c,0,.34,1.02,1.32,dunkel,hell,rand=.05)
            öffnung(f,c,-.012,.66,.32,.74,'Domglas',hell,rand=.04,vor=.03,n=3)
    g = Lage(q,-1.3,0,0,-pi/2)
    zahnfries(g,-9.3,-1.7,3.36,0,hell,.18,.12)
    for i in range(5):
        c = -(2.0+.74+1.48*i)
        g.block(c+.74,-.03,2.98,.13,.07,.98,hell)
        for e,h in ((-.33,.44),(0,.56),(.33,.44)):
            öffnung(g,c+e,0,2.7,.2,h,'Domglas',hell,rand=.035,vor=.03,n=3,bank=False)
    # Transept
    q.block(-.2,10.5,1.75,6.,2.4,3.5,m)
    dach(Lage(q,-.2,10.5),6.,2.4,3.5,1.3,'Schiefer',m,hell,ort=.05)
    f = Lage(q,-3.2,10.5,0,-pi/2)
    f.block(0,-.04,.15,2.5,.1,.3,hell)
    f.block(0,-.03,1.42,2.4,.07,.08,hell)
    zahnfries(f,-1.02,1.02,3.32,0,hell,.18,.13)
    for s in (-1,1):
        f.block(s*1.1,-.035,1.75,.2,.09,3.5,hell)
        öffnung(f,s*.48,0,1.75,.44,1.3,'Domglas',hell,rand=.06,n=3)
        öffnung(f,s*.3,0,3.72,.2,.42,dunkel,hell,rand=.03,vor=.03,n=2,bank=False)
    öffnung(f,0,0,3.72,.24,.66,'Domglas',hell,rand=.03,vor=.03,n=2,bank=False)
    öffnung(f,0,0,.3,.56,.92,'Eiche',hell,rand=.1,vor=.08,bank=False)
    # The eight-sided tower over the crossing
    lathe(q,-.2,10.5,[(4.05,1.04),(5.62,1.04)],m,8,pi/8)
    for z,r in ((4.66,1.09),(5.6,1.14)):
        lathe(q,-.2,10.5,[(z,r),(z+.09,r)],hell,8,pi/8)
    for i in range(8):
        h = Lage(q,-.2,10.5,0,i*pi/4)
        zwilling(h,0,-1.04*cos(pi/8),4.84,.5,.5,hell)
    lathe(q,-.2,10.5,[(5.69,1.2),(5.8,1.12),(6.95,.04)],'Kupfer',8,pi/8)
    knauf(q,-.2,10.5,6.92,.6)
    # Choir with its lower ambulatory
    q.block(-.2,13.6,1.65,2.2,3.8,3.3,m)
    dach(Lage(q,-.2,13.6,0,pi/2),3.8,2.2,3.3,1.2,'Schiefer',m,hell,ort=.05)
    q.block(-.2,13.8,.9,4.3,3.8,1.8,m)
    pult(q,-2.45,-1.29,11.7,15.8,1.76,2.5,'Schiefer')
    pult(q,2.05,.89,11.7,15.8,1.76,2.5,'Schiefer')
    f = Lage(q,-2.35,0,0,-pi/2)
    for i in range(3):
        öffnung(f,-(12.35+1.2*i),0,.6,.42,.95,'Domglas',hell,spitz=True,rand=.05)
        f.block(-(12.95+1.2*i),-.12,.8,.18,.26,1.6,m)
        öffnung(Lage(q,-1.3,0,0,-pi/2),-(12.35+1.2*i),0,2.62,.3,.6,'Domglas',hell,spitz=True,rand=.04,n=3)


p = city_parts()
dom(Lage(p,k=DK))
p.draw('Dom St. Petrus',*DOM,0.,KIRCHE)
plots.reserve(*dort(-.1*DK,7.9*DK),6.8*DK,16.4*DK,KIRCHE,fixed=True)


group('12  •  Marienkirche')


def marien(q):
    """St Mary's, a Gothic hall church. u runs south, v east, the west tower stands at the origin."""
    m, hell = 'Marienstein', 'Marienstein hell'
    t = Lage(q,0,.98)
    turm(t,1.96,1.96,6.2,((1.7,.1,.08),(3.35,.1,.08),(4.75,.1,.08),(6.2,.2,.15)),m,hell,.3)
    for k in (0,3):
        f = Lage(t,0,0,0,k*pi/2)
        f = Lage(f,0,-.98)
        for s in (-1,1):
            f.block(s*.86,-.08,2.36,.26,.18,4.72,m)
            f.face([(s*.86-.13,-.171,4.72),(s*.86+.13,-.171,4.72),(s*.86+.13,0,4.96),(s*.86-.13,0,4.96)],hell)
            öffnung(f,s*.38,0,4.98,.4,1.,'Schall',hell,spitz=True,stäbe=1)
        öffnung(f,0,0,3.52,.34,.86,'Schall',hell,spitz=True)
        uhr = Lage(f,0,-.05,5.62)
        if k == 0:
            öffnung(f,0,0,1.86,.72,1.36,'Domglas',hell,spitz=True,stäbe=2,rand=.07)
            for w,h,vor in ((.86,1.28,.12),(.6,1.12,.06)):
                öffnung(f,0,-.01 if w > .7 else -.018,.05,w,h,'Eiche' if w < .7 else 'Domstein dunkel',hell,spitz=True,rand=.07,vor=vor,bank=False)
        else:
            öffnung(f,0,0,2.,.4,1.1,'Domglas',hell,spitz=True,stäbe=1)
        uhr.face([(.27*cos(i*pi/8),-.012,.27*sin(i*pi/8)-.02) for i in range(16)],'Eisen')
        archivolt(uhr,0,-.03,-.02,.26,.26,.035,.03,'Gold',16,0,2*pi)
        for a,r in ((.9,.2),(2.4,.14)):
            balken(uhr,(0,-.02),(r*cos(a),r*sin(a)-.02),.03,-.02,'Gold')
    # Its baroque helmet
    quadrat = lambda r,s: [(r*max(-1,min(1,s*cos(pi/8+i*pi/4))),r*max(-1,min(1,s*sin(pi/8+i*pi/4)))) for i in range(8)]
    rings(t,[[(u,v,z) for u,v in quadrat(r,s)] for z,r,s in ((6.27,1.1,1.42),(6.36,1.08,1.42),(6.6,.9,1.3),(6.95,.84,1.2),(7.25,.7,1.12),(7.5,.42,1.08),(7.58,.4,1.08))],'Kupfer')
    lathe(t,0,0,[(7.56,.3),(8.02,.3)],hell,8,pi/8)
    for i in range(8):
        h = Lage(t,0,0,0,i*pi/4)
        h.face([(a,-.29,7.62+b) for a,b in bogen(.13,.34,n=2)],'Schall')
    lathe(t,0,0,[(8.,.42),(8.08,.4),(8.28,.3),(8.5,.09),(8.95,.03)],'Kupfer',8,pi/8)
    knauf(t,0,0,8.9,.7)
    # The hall under one roof, a gable over every bay
    q.block(0,4.6,1.5,4.4,5.3,3.,m)
    q.block(0,4.6,.14,4.52,5.42,.28,hell)
    dach(Lage(q,0,4.6,0,pi/2),5.3,4.4,3.,2.25,'Pfanne alt',m,hell,ort=.05)
    f = Lage(q,-2.2,4.6,0,-pi/2)
    for i in range(4):
        c = (i-1.5)*1.32
        polygon(f,[(c-.6,2.9),(c+.6,2.9),(c,4.1)],-.07,.12,m)
        for s in (-1,1):
            balken(f,(c+s*.64,2.88),(c,4.16),.09,-.085,hell)
            v = [(c+s*.62,-.02,2.96),(c,-.02,4.1),(c,1.1,4.1),(c+s*.62,0,2.96)]
            f.face(v if s > 0 else v[::-1],'Pfanne alt')
        öffnung(f,c,0,.72,.74,2.1,'Domglas',hell,spitz=True,stäbe=2,rand=.07)
        archivolt(f,c,-.1,3.32,.13,.13,.04,.05,hell,10,0,2*pi)
        knauf(f,c,-.01,4.1,.3,hell)
    for i in range(5):
        c = (i-2)*1.32
        f.block(c,-.17,1.3,.2,.34,2.6,m)
        f.face([(c-.1,-.34,2.6),(c+.1,-.34,2.6),(c+.1,0,2.95),(c-.1,0,2.95)],hell)
        f.vertical(c,-.1,2.7,3.5,.07,hell,.01,n=4)
    g = Lage(q,0,1.95)
    for s in (-1,1):
        öffnung(g,s*1.6,0,.8,.5,1.7,'Domglas',hell,spitz=True,stäbe=1)
    # Choir
    q.block(0,8.6,1.3,2.5,2.8,2.6,m)
    dach(Lage(q,0,8.6,0,pi/2),2.8,2.5,2.6,1.6,'Pfanne alt',m,hell,ort=0.)
    lathe(q,0,10.,[(0,1.22),(2.6,1.22)],m,10)
    lathe(q,0,10.,[(2.52,1.32),(4.2,.05)],'Pfanne alt',10)
    f = Lage(q,-1.25,0,0,-pi/2)
    for i in range(3):
        öffnung(f,-(7.75+.95*i),0,.7,.42,1.6,'Domglas',hell,spitz=True,stäbe=1)
        f.block(-(8.22+.95*i),-.14,1.1,.16,.28,2.2,m)
    lathe(q,0,5.2,[(5.1,.16),(5.6,.15),(5.62,.24),(6.7,.02)],'Kupfer',8,pi/8)


p = city_parts()
marien(p)
MW = radians(19.)
p.draw('Marienkirche',*MARIEN,0.,MW)
plots.reserve(MARIEN[0]-5.4*sin(MW),MARIEN[1]+5.4*cos(MW),4.9,11.4,MW,fixed=True)


group('13  •  Rathaus')


def kaiser(f, u, y, z, h=.5):
    """A gilded ruler on his corbel under a small canopy."""
    f.block(u,y-.07,z-.05,.17,.15,.07,'Ratsstein hell')
    lathe(f,u,y-.085,[(z-.01,.07),(z+.3*h,.055),(z+.62*h,.075),(z+.76*h,.03),(z+.8*h,.042),(z+.93*h,.036),(z+.94*h,.046),(z+h,.04)],'Gold',6)
    f.tube((u+.06,y-.11,z+.55*h),(u+.085,y-.13,z+1.02*h),.01,'Gold',n=3)
    f.block(u,y-.07,z+1.2*h,.18,.15,.05,'Ratsstein hell')
    f.vertical(u,y-.07,z+1.22*h,z+1.5*h,.06,'Ratsstein hell',.01,n=4)


def rathaus(q):
    """The town hall of 1512, where the peace was sworn. The origin lies in the middle of its plan."""
    m, hell, w, l, h = 'Ratsstein', 'Ratsstein hell', 5.4, 3.2, 2.5
    q.block(0,0,h/2,w,l,h,m)
    q.block(0,0,.13,w+.14,l+.14,.26,'Sockelstein')
    q.block(0,0,h,w+.2,l+.2,.12,hell)
    for k,f,span in seiten(q,w,l):
        n = 7 if k%2 == 0 else 4
        f.block(0,-.025,1.3,span+.04,.07,.07,hell)
        for i in range(n):
            u = (i-(n-1)/2)*span/n*.96
            if n == 7 and i == 3 and k == 0:
                continue
            for z,t in ((.48,.6),(1.5,.7)):
                for c in (-.115,.115):
                    fenster(f,u+c,0,z,.17,t,hell,glas='Ratsglas' if los.random() < .8 else 'smoke')
        if k:
            continue
        for s in (-1,1):
            for c in (.38,1.15,1.92,2.66):
                kaiser(f,s*c*.965,0,1.48,.58)
        # The portal over its double stair
        f.block(0,-.33,.25,1.08,.66,.5,m)
        f.block(0,-.34,.52,1.16,.72,.05,'Sockelstein')
        f.face([(a,-.672,b) for a,b in bogen(.4,.36,n=3)],'Domstein dunkel')
        for s in (-1,1):
            for i in range(5):
                z = .5*(1-(i+1)/6)
                f.block(s*(.63+.17*i),-.33,z/2,.17,.6,z,'Sockelstein' if i%2 else hell)
            f.tube((s*.54,-.64,.8),(s*1.4,-.6,.36),.017,'Eisen',n=4)
            for i in range(4):
                a = .54+.86*i/3
                f.vertical(s*a,-.64+.04*i/3,.5*(1-i/3.4),.8-.44*i/3,.012,'Eisen',n=4)
        f.tube((-.54,-.64,.8),(.54,-.64,.8),.017,'Eisen',n=4)
        for i in range(1,6):
            f.vertical(-.54+.18*i,-.64,.54,.8,.009,'Eisen',n=3)
        öffnung(f,0,0,.54,.5,.86,'Tür',hell,spitz=True,rand=.09,vor=.09,bank=False)
        polygon(f,[(-.42,1.42),(.42,1.42),(0,1.62)],-.12,.12,hell)
        kaiser(f,0,0,1.72,.56)
    # The steep roof with its turrets
    first, B, L = 5.75, l/2+.14, w/2+.14
    rings(q,[[(s*a,c*b,z) for s,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a,b in ((h+.06,L,B),(h+.2,L-.1,B-.1),(first,1.55,.05))],'Ratsdach')
    q.block(0,0,first+.02,3.2,.13,.08,'Zink')
    for s in (-1,1):
        knauf(q,s*1.58,0,first,.55)
    steil = (B-.15)/(first-h-.2)
    for z,us in ((h+.62,(-1.7,-.62,.62,1.7)),(h+1.55,(-1.1,0,1.1)),(h+2.35,(-.55,.55))):
        for u in us:
            v = -(B-.1)+(z-h-.2)*steil
            dachhaus(q,u,v,z,.26,.26,1/steil,'Ratsdach','Ratsstein hell')
    for u,v in ((-w/2,-l/2),(w/2,-l/2),(-w/2,l/2),(w/2,l/2),(0,-l/2)):
        lathe(q,u,v,[(1.72 if u else 2.18,.04),(2.12 if u else 2.42,.27),(3.12,.27)],hell,8,pi/8)
        lathe(q,u,v,[(3.1,.32),(3.17,.32)],m,8,pi/8)
        lathe(q,u,v,[(3.17,.34),(4.2,.02)],'Ratsdach',8,pi/8)
        for i in range(8):
            a = Lage(q,u,v,0,i*pi/4)
            feld(a,-.05,.05,2.6,2.94,-.262,'Ratsglas')
        knauf(q,u,v,4.16,.42)


def fenster(f, u, y, z, w, h, rahmen='Stuck', fein=True, glas=None):
    """A window in the wall v = y, with sash bars if there is time."""
    feld(f,u-w/2-.028,u+w/2+.028,z-.03,z+h+.028,y-.011,rahmen)
    feld(f,u-w/2,u+w/2,z,z+h,y-.02,glas or los.choice(scheiben))
    if fein:
        feld(f,u+.04*w-.01,u+.04*w+.01,z,z+h,y-.027,rahmen)
        feld(f,u-w/2,u+w/2,z+.6*h-.01,z+.6*h+.01,y-.0275,rahmen)


def dachhaus(q, u, v, z, w, f, k, dach_, wand, glas=None, pult_=False):
    """A dormer whose front foot stands at (u, v, z) on a slope of pitch k that climbs along v."""
    back, crest = v+f/k, f+.55*w
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wand)
    feld(q,u-.33*w,u+.33*w,z+.14*f,z+.88*f,v-.012,glas or los.choice(scheiben))
    feld(q,u+.03*w-.01,u+.03*w+.01,z+.14*f,z+.88*f,v-.019,'Stuck')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    e = w/2+.05
    if pult_:
        # A shed dormer: its roof is a flatter piece of the slope.
        t = f/(k-.5*k)
        q.face([(u-e,v-.07,z+f),(u+e,v-.07,z+f),(u+e,v+t,z+f+.5*k*t+.02),(u-e,v+t,z+f+.5*k*t+.02)],dach_)
        q.face([(u-e,v-.07,z+f-.05),(u+e,v-.07,z+f-.05),(u+e,v-.07,z+f),(u-e,v-.07,z+f)],'Stuck')
        for s in (-1,1):
            p = [(u+s*w/2,v,z+f),(u+s*w/2,back,z+f),(u+s*w/2,v+t,z+f+.5*k*t)]
            q.face(p if s > 0 else p[::-1],wand)
        return
    q.face([(u-w/2,v,z+f),(u+w/2,v,z+f),(u,v,z+crest-.02)],wand)
    o, ridge = z+f-.05, v+crest/k
    q.face([(u+e,v-.07,o),(u+e,back,o),(u,ridge,z+crest),(u,v-.07,z+crest)],dach_)
    q.face([(u,v-.07,z+crest),(u,ridge,z+crest),(u-e,back,o),(u-e,v-.07,o)],dach_)


surface('Zink','8d979d',.45,.3)
p = city_parts()
q = Lage(p,0,0,0,0)
RW = radians(12.)
q.winkel = RW
q.at = (0.,0.,0.)
rathaus(q)
p.draw('Rathaus',*RAT,0.,RW)
plots.reserve(*RAT,6.4,4.6,RW,fixed=True)


group('14  •  Katharinenkirche und Häuser')


def katharinen(q):
    """St Catherine's, a hall church below the tallest spire of the town. u runs south, v east."""
    m, hell = 'Marienstein', 'Marienstein hell'
    t = Lage(q,0,1.02)
    turm(t,2.04,2.04,6.5,((1.9,.1,.08),(3.5,.1,.08),(4.9,.1,.08),(6.5,.2,.15)),m,hell,.3)
    for k in (0,3):
        f = Lage(t,0,0,0,k*pi/2)
        f = Lage(f,0,-1.02)
        for s in (-1,1):
            f.block(s*.9,-.09,2.45,.26,.2,4.9,m)
            f.face([(s*.9-.13,-.19,4.9),(s*.9+.13,-.19,4.9),(s*.9+.13,0,5.16),(s*.9-.13,0,5.16)],hell)
            öffnung(f,s*.39,0,5.12,.42,1.16,'Schall',hell,spitz=True,stäbe=1)
        for s in (-.42,0,.42):
            öffnung(f,s,0,3.72,.3,1.,'Domstein dunkel',hell,spitz=True,rand=.04)
        if k == 0:
            öffnung(f,0,0,1.98,.74,1.36,'Domglas',hell,spitz=True,stäbe=2,rand=.07)
            for w,h,vor in ((.9,1.36,.12),(.62,1.18,.06)):
                öffnung(f,0,-.01 if w > .7 else -.018,.05,w,h,'Eiche rot' if w < .7 else 'Domstein dunkel',hell,spitz=True,rand=.07,vor=vor,bank=False)
        else:
            öffnung(f,0,0,2.05,.42,1.2,'Domglas',hell,spitz=True,stäbe=1)
    lathe(t,0,0,[(6.57,1.17),(6.68,1.1),(7.5,.78),(12.1,.03)],'Kupfer',8,pi/8)
    for s in (-1,1):
        for c in (-1,1):
            lathe(t,s*.8,c*.8,[(6.57,.32),(7.5,.02)],'Kupfer',4,pi/4)
    knauf(t,0,0,12.05,.8,kreuz=True)
    q.block(0,5.05,1.55,4.4,6.1,3.1,m)
    q.block(0,5.05,.14,4.52,6.22,.28,hell)
    q.block(0,5.05,3.1,4.56,6.14,.1,hell)
    dach(Lage(q,0,5.05,0,pi/2),6.1,4.4,3.14,2.45,'Schiefer',m,hell,ort=.05)
    f = Lage(q,-2.2,5.05,0,-pi/2)
    for i in range(4):
        öffnung(f,(i-1.5)*1.5,0,.72,.7,2.05,'Domglas',hell,spitz=True,stäbe=2,rand=.07)
    for i in range(5):
        c = (i-2)*1.5
        f.block(c,-.19,1.3,.2,.38,2.6,m)
        f.face([(c-.1,-.38,2.6),(c+.1,-.38,2.6),(c+.1,0,2.95),(c-.1,0,2.95)],hell)
    g = Lage(q,0,2.)
    for s in (-1,1):
        öffnung(g,s*1.62,0,.8,.5,1.7,'Domglas',hell,spitz=True,stäbe=1)
    q.block(0,9.4,1.35,2.6,2.8,2.7,m)
    dach(Lage(q,0,9.4,0,pi/2),2.8,2.6,2.7,1.8,'Schiefer',m,hell,ort=0.)
    lathe(q,0,10.8,[(0,1.28),(2.7,1.28)],m,10)
    lathe(q,0,10.8,[(2.62,1.38),(4.45,.05)],'Schiefer',10)


KATHARINA, KW = (19.4,-1.5), radians(21.)
KATHARINA_MITTE = (KATHARINA[0]-6.*sin(KW),KATHARINA[1]+6.*cos(KW))
p = city_parts()
katharinen(p)
p.draw('Katharinenkirche',*KATHARINA,0.,KW)
plots.reserve(*KATHARINA_MITTE,5.4,12.6,KW,fixed=True)

gefache = ('Putz weiß','Putz weiß','Putz creme','Putz creme','Putz ocker','Ziegel','Putz gelb','Putz weiß')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz grau','Putz rosa','Putz grün','Putz gelb','Putz blau','Ziegel','Putz creme')
hölzer = ('Eiche','Eiche','Eiche braun','Eiche braun','Eiche rot','Eiche grau')
pfannen = ('Pfanne rot','Pfanne rot','Pfanne hell','Pfanne braun','Pfanne alt','Pfanne hell','Pfanne alt','Pfanne dunkel')
farben = ('b5452f','d8a13c','3f6f62','8f4c39','3d5f86')


def markise(f, u, y, z, w, tief, farbe, hell='Tuch', n=None):
    """A striped awning over a shop or a stall."""
    n = n or max(3,round(w/.17))
    for i in range(n):
        a, b, m = u+w*(i/n-.5), u+w*((i+1)/n-.5), farbe if i%2 else hell
        f.face([(a,y-tief,z-.2),(b,y-tief,z-.2),(b,y,z),(a,y,z)],m)
        f.face([(a,y-tief,z-.29),(b,y-tief,z-.29),(b,y-tief,z-.2),(a,y-tief,z-.2)],m)


def kasten(f, u, y, z, w):
    """A window box with flowers."""
    f.block(u,y-.05,z-.05,w,.08,.07,'Eiche braun')
    for i in range(max(3,round(w/.07))):
        c = u+((i+.5)/max(3,round(w/.07))-.5)*w
        f.block(c,y-.055+.02*(i%2),z+.01+.012*(i%3),.055,.055,.05,los.choice(('d8404e','e86a78','f3d9e0','c9384a','5d8a45','5d8a45')))


def haustür(f, u, y, h=.46, w=.24, m=None):
    feld(f,u-w/2-.04,u+w/2+.04,.03,h+.17,y-.012,'Stuck')
    feld(f,u-w/2,u+w/2,.05,h,y-.021,m or los.choice(('Tür','Eiche rot','Eiche braun','2f4a5c')))
    feld(f,u-w/2,u+w/2,h+.03,h+.13,y-.021,'honey')
    f.block(u,y-.07,.025,w+.16,.14,.05,'Sockelstein')


def schaufenster(f, L, y, s, rahmen, farbe=None):
    """A ground floor of shop windows, under an awning if it has a colour."""
    n = max(2,round(L/.62))
    for i in range(n):
        u, t = (i+.5)*L/n-L/2, L/n
        feld(f,u-.44*t,u+.44*t,.03,.82*s,y-.012,rahmen)
        feld(f,u-.38*t,u+.38*t,.1*s if i != n//2 else .03,.76*s,y-.021,los.choice(laden))
    if farbe:
        markise(f,0,y-.02,.92*s,.86*L,.4,farbe)


def fachwerk(f, L, y, z, s, n, holz, muster=0, zier=None, fein=True):
    """One storey of timber framing on the wall v = y: sill, rail, plate and posts, braces, crosses or painted fans below the windows."""
    t = L/n
    for lo,hi in ((0.,.085),(.34*s,.34*s+.045),(s-.055,s)):
        feld(f,-L/2,L/2,z+lo,z+hi,y-.012,holz)
    for i in range(n+1):
        u = min(L/2-.03,max(-L/2+.03,-L/2+i*t))
        feld(f,u-.03,u+.03,z,z+s,y-.0155,holz)
    for i in range(n):
        u, w = -L/2+(i+.5)*t, min(.36,.56*t)
        fenster(f,u,y,z+.46*s,w,.4*s,fein=fein)
        lo, hi, e = z+.085, z+.34*s, t/2-.03
        if zier:
            r = min(.86*e,1.5*(hi-lo))
            for k,m in ((1.,zier[i%len(zier)]),(.64,'ead9a8'),(.32,zier[(i+1)%len(zier)])):
                f.face([(u+k*r*cos(c*pi/6),y-.013-.004*(1.1-k),lo+k*(hi-lo-.01)*sin(c*pi/6)) for c in range(7)],m)
        elif muster == 1 and i%2 == 0:
            balken(f,(u-e,lo),(u+e,hi),.042,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.042,y-.0143,holz)
        elif muster == 2:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.2*e,lo),.046,y-.013,holz)
        elif i in (0,n-1):
            c = -1 if i == 0 else 1
            balken(f,(u+c*e,z+s-.06),(u+c*(e-.3*t),z+.36*s),.046,y-.0138,holz)
        feld(f,u-.016,u+.016,lo,hi,y-.0148,holz)


def lehnt(f, L, h, rise, holz, wand, s, zier=None, fein=True):
    """A framed gable whose loft floors lean out one over the other. Returns how far the last one stands proud."""
    j, z, vor = 0, 0., 0.
    L, rise = L-.07, rise-.05                 # a little inside the roof
    while z < .86*rise:
        o = min(rise,z+s)
        a, b = L/2*(1-z/rise), L/2*(1-o/rise)
        vor = .015+.05*j
        polygon(f,[(-a,h+z),(a,h+z),(b,h+o),(-b,h+o)] if b > .04 else [(-a,h+z),(a,h+z),(0,h+rise)],-vor,vor+.03,wand)
        y = -vor
        feld(f,-a,a,h+z,h+z+.085,y-.012,holz)
        if b > .2:
            feld(f,-b,b,h+o-.05,h+o,y-.012,holz)
        n = max(1,round(2*b/.5))
        if b > .16:
            t = 2*b/n
            for i in range(n+1):
                u = min(b-.025,max(-b+.025,-b+i*t))
                feld(f,u-.026,u+.026,h+z,h+o,y-.0155,holz)
            for i in range(n):
                u = -b+(i+.5)*t
                fenster(f,u,y,h+z+.42*(o-z),min(.3,.6*t),.4*(o-z),fein=fein)
                feld(f,u-t/2,u+t/2,h+z+.33*(o-z),h+z+.33*(o-z)+.035,y-.0135,holz)
        for c in (-1,1):
            balken(f,(c*(a-.03),h+z),(c*max(.0,b-.03),h+o),.06,y-.0145,holz)
        z, j = o, j+1
    return vor


def haus(p, x, d, turn, w, l, stock, *, s=.64, holz=None, wand='Putz creme', dach_='Pfanne rot', first=None, front=False, walm=0., zwerch=False,
         gauben=0, laden_=None, zier=None, muster=0, kamine=1, blumen=0., fein=True, z=0., erker=False):
    """A town house of w x l, its door towards -v. holz names the timber of a framed one, front turns the gable to the street.

    A framed house leans out a little with every storey. laden_ is the colour of an awning over shop windows.
    """
    q = Lage(p,x,d,z,turn)
    über = .055 if holz else 0.
    top = stock*s
    tief = [l+2*über*j for j in range(stock)]
    trimm = holz or 'Stuck'
    for j,L in enumerate(tief):
        q.block(0,0,(j+.5)*s,w,L,s,wand)
    breite, länge = (tief[-1],w) if front else (w,tief[-1])      # along the ridge and across it
    first = first or .6*länge
    ort = .08
    for k,_,_ in seiten(q,w,l):
        quer = k%2 == 0
        g = Lage(q,0,0,0,k*pi/2)
        for j,L in enumerate(tief):
            span, y = (w,-L/2) if quer else (L,-w/2)
            n = max(2,round(span/(.66 if quer else .8)))
            fertig = fein and (quer or j)
            if j == 0:
                feld(g,-span/2,span/2,0.,.1*s,y-.013,'Sockelstein')
                if laden_ and k == 0:
                    schaufenster(g,span,y,s,trimm,laden_ if laden_ != 'glas' else None)
                    continue
                tür = los.randrange(n) if k == 0 else -1
                for i in range(n):
                    u = (i+.5)*span/n-span/2
                    if i == tür:
                        haustür(g,u,y,.68*s)
                    else:
                        fenster(g,u,y,.28*s,min(.32,.48*span/n),.46*s,fein=fertig)
                if holz:
                    for i in range(n+1):
                        u = min(span/2-.03,max(-span/2+.03,-span/2+i*span/n))
                        feld(g,u-.03,u+.03,.1*s,s,y-.0145,holz)
                    feld(g,-span/2,span/2,s-.06,s,y-.012,holz)
            elif holz:
                fachwerk(g,span,y,j*s,s,n,holz,muster,zier if quer and j == stock-1 else None,fertig)
                if quer:                                         # the heads of the joists below the overhang
                    for i in range(2*n+1):
                        u = min(span/2-.035,max(-span/2+.035,-span/2+i*span/(2*n)))
                        g.block(u,y+.03,j*s-.045,.06,.08,.085,holz)
            else:
                for i in range(n):
                    fenster(g,(i+.5)*span/n-span/2,y,(j+.22)*s,min(.32,.46*span/n),.56*s,fein=fertig)
                g.block(0,y-.015,j*s,span+.03,.04,.045,'Stuck')
            if blumen and quer and j and los.random() < blumen:
                u = (los.randrange(n)+.5)*span/n-span/2
                kasten(g,u,y,(j+.4)*s,min(.4,.6*span/n))
        if quer == front:
            y = -länge_halb(tief[-1],w,quer)
            f = Lage(g,0,y)
            if holz and not walm:
                ort = max(ort,.09+lehnt(f,länge,top,first,holz,wand,.92*s,fein=fein))
            else:
                hoch = first*(1-walm)
                for u,t,b in ((-.16*länge,.1,.26),(.16*länge,.1,.26),(0,.5,.22)) if länge > 1.8 else ((0,.14,.26),):
                    b = min(b,.92-walm-t) if walm else b          # below the hip
                    if b > .1:
                        fenster(f,u,0,top+t*first,min(.3,.12*länge),b*first,fein=fein)
                if holz:
                    feld(f,-länge/2,länge/2,top,top+.07,-.012,holz)
                    for t in (.4,.76):
                        if t < 1-walm:
                            e = länge/2*(1-t)
                            feld(f,-e,e,top+t*first,top+t*first+.045,-.012,holz)
                    for c in (-1,1):
                        balken(f,(c*(länge/2-.02),top),(c*länge/2*walm,top+hoch),.07,-.0145,holz)
                        balken(f,(c*.34*länge,top+.05),(c*.24*länge,top+.4*first),.045,-.0135,holz)
                        feld(f,c*.05*länge-.02,c*.05*länge+.02,top,top+min(.76*first,hoch),-.0138,holz)
    r = Lage(q,0,0,0,pi/2) if front else q
    dach(r,breite,länge,top,first,dach_,wand,trimm,ort=ort,walm=walm)
    k = 2*first/länge
    if not front:
        for g,sicht in ((q,cos(q.winkel)),(Lage(q,0,0,0,pi),-cos(q.winkel))):
            if sicht < .05:
                continue
            if zwerch:
                b = .46*w
                f = Lage(g,0,-länge/2)
                hoch = .34*first+.18
                polygon(f,[(-b/2,top-.02),(b/2,top-.02),(b/2,top+hoch-.05),(0,top+hoch+.42*b-.05),(-b/2,top+hoch-.05)],-.02,.3,wand)
                for s_ in (-1,1):
                    v = [(s_*(b/2+.06),-.1,top+hoch-.05),(0,-.1,top+hoch+.42*b+.02),(0,(hoch+.42*b)/k+.05,top+hoch+.42*b+.02),(s_*(b/2+.06),hoch/k,top+hoch-.05)]
                    f.face(v if s_ > 0 else v[::-1],dach_)
                    w0 = [(s_*b/2,-.02,top),(s_*b/2,hoch/k,top+hoch),(s_*b/2,-.02,top+hoch)]
                    f.face(w0 if s_ > 0 else w0[::-1],wand)
                fenster(f,0,-.02,top+.1,min(.42,.4*b),.6*hoch,fein=fein)
                if holz:
                    feld(f,-b/2,b/2,top,top+.06,-.033,holz)
                    feld(f,-b/2,b/2,top+hoch-.05,top+hoch,-.033,holz)
                    for c in (-1,1):
                        feld(f,c*(b/2-.03)-.03,c*(b/2-.03)+.03,top,top+hoch,-.036,holz)
                        balken(f,(c*b/2,top+hoch),(0,top+hoch+.42*b),.06,-.0345,holz)
            for i in range(gauben):
                u = ((i+.5)/gauben-.5)*.88*w
                if not (zwerch and abs(u) < .33*w):
                    v = -länge/2+.24*länge/2
                    dachhaus(g,u,v,top+k*(v+länge/2),min(.36,.5*w/gauben),.3*s+.08,k,dach_,wand,pult_=muster == 1)
    for i in range(kamine):
        u, v = (.32 if i else -.3)*breite*los.uniform(.7,1.05), los.choice((-1,1))*los.uniform(.06,.16)*länge
        c = top+first+los.uniform(.12,.3)
        r.block(u,v,(top+.3*first+c)/2,.2,.27,c-top-.3*first,'Ziegel')
        r.block(u,v,c,.26,.33,.05,'Sockelstein')
        for e in (-.06,.06):
            r.vertical(u,v+e,c+.02,c+.13,.032,'Pfanne hell',.026,n=5)
    if erker:
        # A bay on brackets over the door
        f = Lage(q,0,-l/2-über*(stock-1))
        rings(f,[[(a*.42,-.02,h_),(-a*.42,-.02,h_)][::-1]+[(a*.3,-b,h_),(-a*.3,-b,h_)] for a,b,h_ in ((.5,.06,s*.86),(1.,.3,s*1.02),(1.,.3,top-.1))],wand)
        rings(f,[[(-a*.46,.02,h_),(-a*.34,-b,h_),(a*.34,-b,h_),(a*.46,.02,h_)] for a,b,h_ in ((1.,.36,top-.1),(.05,.02,top+.42))],'Kupfer')
        for j in range(1,stock):
            fenster(f,0,-.3,(j+.32)*s,.34,.46*s,trimm,glas='honey')
    return q


def länge_halb(tiefe, w, quer):
    return (tiefe if quer else w)/2


def giebel(q, art, w, z, rise, y, dick, wand, rand):
    """The show gables of the market: stepped, curved or straight with obelisks. y is the front, z the eaves."""
    a = w/2
    if art == 'treppe':
        n = 5 if w > 1.95 else 4
        s = a/n
        r = [(a-s*k,z+rise*(k+t)/n) for k in range(n) for t in (0,1)]
        for k in range(n):
            for t in (-1,1) if k < n-1 else (0,):
                q.block(t*(a-s*(k+.5)),y+dick/2,z+rise*(k+1)/n+.02,(s if t else 2*s)+.05,dick+.07,.05,rand)
                if t:
                    q.vertical(t*(a-s*(k+.5)),y+dick/2,z+rise*(k+1)/n+.03,z+rise*(k+1)/n+.2,.035,rand,.01,n=4)
    elif art == 'schweif':
        bögen = [(1-.36*sin(i*pi/8),.52-.42*cos(i*pi/8)) for i in range(5)]+[(.64,.56),(.56,.56)]
        bögen += [(.2+.36*cos(i*pi/8),.58+.3*sin(i*pi/8)) for i in range(5)]+[(.2,.92),(.27,.92),(.27,.95)]
        r = [(a,z),*((a*u,z+rise*h) for u,h in bögen)]
        for s in (-1,1):
            for (u,h),(U,H) in zip(r[1:-2],r[2:-1]):
                q.tube((s*u,y+.02,h),(s*U,y+.02,H),.034,rand,n=4)
            lathe(q,s*.8*a,y+dick/2,[(z+.2*rise,.05),(z+.27*rise,.02),(z+.34*rise,.07),(z+.42*rise,.02)],rand,6)
        polygon(q,[(-.3*a,z+.95*rise),(.3*a,z+.95*rise),(0,z+1.1*rise)],y-.03,dick+.06,rand)
    else:
        r = [(a,z),(a,z+.1*rise),(.05,z+rise)]
        for s in (-1,1):
            balken(q,(s*(a+.02),z+.08*rise),(0,z+1.02*rise),.09,y-.014,rand)
            for t in (.02,.5):
                u = s*a*(1-t)
                q.vertical(u,y+dick/2,z+(.1+.9*t)*rise,z+(.1+.9*t)*rise+.34,.06,rand,.01,n=4)
        q.vertical(0,y+dick/2,z+.98*rise,z+rise+.36,.06,rand,.01,n=4)
    polygon(q,[*r,*((-u,h) for u,h in r[::-1])],y,dick,wand)


def markthaus(p, x, d, turn, w, l, stock, art, wand, dach_, *, s=.66, rise=None, rand='Stuck', farbe=None, axen=3, läden=None, k=1.):
    """One of the merchants' houses on the market, with its gable to the square and a shop below."""
    q = Lage(p,x,d,0.,turn)
    top, rise = stock*s, rise or .8*w
    q.block(0,0,top/2,w,l,top,wand)
    q.block(0,0,.05,w+.05,l+.05,.1,'Sockelstein')
    f = Lage(q,0,-l/2)
    schaufenster(f,w-.12,0,s,rand,farbe)
    for j in range(1,stock+1):
        f.block(0,-.025,j*s,w+.03,.06,.06,rand)
    for j in range(1,stock):
        for i in range(axen):
            u = ((i+.5)/axen-.5)*(w-.1)
            b = min(.36,.52*w/axen)
            fenster(f,u,0,(j+.2)*s,b,.62*s,rand)
            if läden:
                for c in (-1,1):
                    feld(f,u+c*.71*b-.16*b,u+c*.71*b+.16*b,(j+.18)*s,(j+.84)*s,-.024,läden)
            elif los.random() < .35:
                kasten(f,u,0,(j+.2)*s-.03,b+.06)
    giebel(q,art,w,top,rise,-l/2,.16,wand,rand)
    for u,t,b in ((-.2*w,.1,.13),(.2*w,.1,.13),(0,.44,.15)):
        fenster(f,u,0,top+t*rise,b*w,.24*rise,rand)
    f.face([(.055*w*cos(i*pi/6),-.02,top+.82*rise+.055*w*sin(i*pi/6)) for i in range(12)],'smoke')
    feld(f,-.42*w,.42*w,top+.385*rise,top+.385*rise+.04,-.013,rand)
    r = Lage(q,0,.1,0,pi/2)
    dach(r,l-.2,w,top,.86*rise,dach_,wand,rand,ort=0.,über=.06)
    for u in (-.6,.5):
        c = top+.86*rise+los.uniform(.1,.24)
        r.block(u*l*.4,.14*w,(top+.4*rise+c)/2,.22,.3,c-top-.4*rise,'Ziegel')
        r.block(u*l*.4,.14*w,c,.28,.36,.05,'Sockelstein')
    # The side walls show where a neighbour is lower
    for k_,g,span in seiten(q,w,l):
        if k_%2:
            for j in range(1,stock):
                for i in (-1,1):
                    fenster(g,i*.24*span,0,(j+.22)*s,.28,.56*s,rand,False)


def zeile(p, seed, start, ende, *, w=(1.7,2.6), l=(2.1,2.6), stock=(2,3,3), s=.6, fach=.4, laden_=0., front=.3, lücke=.05, first=.6, fein=True,
          walm=.3, blumen=0., versatz=.16, dreh=.05):
    """Houses side by side from start to ende, both (x, d). Their fronts look to the right of that walk."""
    r = Random(seed)
    lang = hypot(ende[0]-start[0],ende[1]-start[1])
    turn = atan2(ende[1]-start[1],ende[0]-start[0])
    t, zuletzt = 0., (None,None)
    while t < lang-1.3:
        b, m = min(r.uniform(*w),lang-t), r.uniform(*l)
        a, o = turn+r.uniform(-dreh,dreh), m/2+r.uniform(0.,versatz)
        x = start[0]+cos(turn)*(t+b/2)-o*sin(turn)
        d = start[1]+sin(turn)*(t+b/2)+o*cos(turn)
        t += b+(r.uniform(.8,1.6) if r.random() < lücke else .03)
        if abs(x) > bd.Lens().reach(d) or not plots.fits(x,d,.92*b,.9*m,a):
            continue
        plots.reserve(x,d,b,m,a,fixed=True)
        holz = r.choice(hölzer) if r.random() < fach else None
        zuletzt = (r.choice([m_ for m_ in (gefache if holz else putze) if m_ != zuletzt[0]]),r.choice([m_ for m_ in pfannen if m_ != zuletzt[1]]))
        vorn, n = r.random() < front, r.choice(stock)
        haus(p,x,d,a,b-.05,m,n,s=s*r.uniform(.94,1.08),holz=holz,wand=zuletzt[0],dach_=zuletzt[1],first=first*(b if vorn else m)*r.uniform(.92,1.14),
             front=vorn,walm=r.choice((.3,.36)) if r.random() < walm else 0.,zwerch=not vorn and b > 2. and r.random() < .3,gauben=r.choice((0,2,2,3)),
             laden_=r.choice(farben+('glas',)) if r.random() < laden_ else None,zier=r.sample(farben,2) if holz and r.random() < .3 else None,
             muster=r.randrange(3),kamine=r.choice((1,1,2)),blumen=blumen,fein=fein)


def block(name, seed, ecken, zeigen='0123', **stil):
    """The rows around a block, given by its corners counterclockwise from the near left one."""
    p = city_parts()
    for i,(a,b) in enumerate(zip(ecken,ecken[1:]+ecken[:1])):
        if str(i) in zeigen:
            zeile(p,seed+i,a,b,**stil)
    p.draw(name,0,0,0)


# The row of gables on the market, from left to right
GIEBEL = ((-13.3,-29.3),(.4,-22.9))
p = city_parts()
x0, d0 = GIEBEL[0]
gw = atan2(GIEBEL[1][1]-d0,GIEBEL[1][0]-x0)
t = 0.
for w,stock,art,wand,dach_,farbe,rise,läden in (
        (2.15,3,'schweif','Putz grau','Pfanne alt','8f4c39',None,None), (1.95,3,'treppe','Putz weiß','Pfanne rot','3d5f86',None,'4f6157'), (2.2,3,'schweif','Putz rosa','Pfanne braun',None,1.75,None),
        (2.05,3,'treppe','Putz gelb','Pfanne rot','b5452f',1.8,None), (1.75,3,'spitz','Putz weiß','Pfanne hell',None,1.55,'7a3b30'), (2.3,3,'schweif','Putz grau','Pfanne rot','3f6f62',1.9,None),
        (1.95,3,'treppe','Putz rosa','Pfanne alt','d8a13c',1.7,None), (2.0,2,'treppe','Marienstein','Pfanne braun',None,1.8,None)):
    m = 2.7+.2*los.random()
    o = m/2+.12*los.random()
    if t+w > hypot(GIEBEL[1][0]-x0,GIEBEL[1][1]-d0)+.3:
        break
    x, d = x0+cos(gw)*(t+w/2)-o*sin(gw), d0+sin(gw)*(t+w/2)+o*cos(gw)
    markthaus(p,x,d,gw+los.uniform(-.02,.02),w-.03,m,stock,art,wand,dach_,rise=rise,farbe=farbe,läden=läden)
    plots.reserve(x,d,w,m,gw,fixed=True)
    t += w
p.draw('Markt • Giebelhäuser',0,0,0)


# The nearest rows, house by house: x, d, bearing, width, depth, storeys and their looks
p = city_parts()
for x,d,a,w,l,stock,look in (
        (-14.9,-38.0,12,2.7,2.7,3,dict(holz='Eiche braun',wand='Putz creme',dach_='Pfanne alt',front=True,zier=('b5452f','3f6f62'))),
        (-11.8,-38.6,7,3.0,2.6,2,dict(holz=None,wand='Putz ocker',dach_='Pfanne rot',gauben=3,walm=.34,erker=True)),
        (-8.9,-39.1,3,2.7,2.7,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne rot',zwerch=True,gauben=2,zier=('b5452f','d8a13c'))),
        (-6.2,-39.4,8,2.5,2.9,2,dict(holz='Eiche braun',wand='Putz weiß',dach_='Pfanne hell',front=True,muster=1,blumen=.5)),
        (-3.5,-40.0,-2,2.6,2.6,2,dict(holz='Eiche rot',wand='Putz gelb',dach_='Pfanne braun',gauben=2,muster=2,laden_='3d5f86')),
        (-.95,-39.7,7,2.4,2.9,2,dict(holz='Eiche',wand='Putz creme',dach_='Pfanne rot',front=True,zier=('3f6f62','b5452f'),blumen=.6)),
        (5.0,-41.0,-8,2.6,2.9,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne hell',front=True,muster=2,laden_='b5452f',blumen=.5)),
        (7.8,-41.3,-3,2.8,2.6,2,dict(holz=None,wand='Putz rosa',dach_='Pfanne alt',zwerch=True,gauben=2)),
        (10.6,-41.2,4,2.6,2.8,3,dict(holz='Eiche braun',wand='Putz ocker',dach_='Pfanne rot',front=True,zier=('d8a13c','8f4c39'))),
        (13.6,-41.0,6,3.1,2.6,2,dict(holz='Eiche',wand='Ziegel',dach_='Pfanne braun',gauben=3,walm=.34,muster=1)),
        (16.7,-40.5,10,2.7,2.8,3,dict(holz=None,wand='Putz weiß',dach_='Pfanne rot',front=True))):
    haus(p,x,d,radians(a),w,l,stock,s=.7,**look)
    plots.reserve(x,d,w,l,radians(a),fixed=True)
p.draw('Bierstraße',0,0,0)


group('15  •  Gassen und Höfe')
block('Rosenplatz',400,[(-19.5,-55.5),(-1.6,-56.8),(-1.2,-46.2),(-19.5,-44.)],'12',s=.7,fach=.62,l=(2.4,2.8),w=(2.2,3.),stock=(2,2,3),lücke=.3,laden_=.2,blumen=.2)
block('Redlingerstraße',420,[(3.8,-57.),(20.,-55.),(20.,-45.6),(4.2,-47.)],'23',s=.7,fach=.62,l=(2.4,2.8),w=(2.2,3.),stock=(2,2,3),lücke=.3,laden_=.2,blumen=.2)


group('16  •  Altstadt')
block('Heger Straße',500,[(-28.,-35.6),(-16.2,-33.6),(-16.8,-24.2),(-28.,-26.4)],'0123',fach=.55,laden_=.4,blumen=.2)
block('Marienstraße',520,[(-29.,-22.6),(-17.6,-20.4),(-18.6,-10.8),(-29.,-13.)],fach=.45)
block('Hasestraße',540,[(-32.,-10.2),(-19.2,-7.8),(-20.2,3.6),(-32.,1.2)],fach=.35)
block('Lohstraße',560,[(-34.,3.8),(-20.8,6.4),(-21.8,16.4),(-34.,14.4)],fach=.3)
block('Krahnstraße',600,[(11.6,-24.6),(26.,-22.),(25.,-13.8),(11.2,-16.4)],fach=.45,laden_=.4,blumen=.2)
block('Domhof',620,[(10.4,-14.2),(26.,-11.2),(26.,-3.),(10.8,-5.8)],fach=.3,laden_=.2)
block('Nikolaiort',640,[(9.4,-1.2),(14.4,-.2),(13.6,9.2),(7.4,7.8)],fach=.25)
block('Schwedenstraße',660,[(14.6,-35.4),(26.,-33.),(25.4,-29.),(14.1,-31.4)],stock=(2,),fach=.6,laden_=.5,blumen=.3,l=(1.7,2.),lücke=0.)


def kurie(p, x, d, a, w, l, wand, dach_, stock=2, s=.64, mitte=True):
    """One of the canons' houses on the close: plastered, hipped, with a few steps up to the door."""
    q = Lage(p,x,d,0.,a)
    h = stock*s
    q.block(0,0,h/2,w,l,h,wand)
    q.block(0,0,.07,w+.06,l+.06,.14,'Sockelstein')
    q.block(0,0,h,w+.14,l+.14,.09,'Stuck')
    e, B, L = .62*l, l/2+.12, w/2+.12
    rings(q,[[(s_*i,c*j,z) for s_,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,i,j in ((h+.05,L,B),(h+.05+e,max(.05,L-.85*B),.04))],dach_)
    for k,f,span in seiten(q,w,l):
        n = max(3,round(span/.62))
        for j in range(stock):
            for i in range(n):
                u = ((i+.5)/n-.5)*span
                if j == 0 and k == 0 and i == n//2:
                    haustür(f,u,0,.72*s,.28)
                else:
                    fenster(f,u,0,(j+.24)*s,.28,.56*s)
        if mitte and k == 0:
            polygon(f,[(-.24*span,h+.04),(.24*span,h+.04),(0,h+.42)],-.1,.3,wand)
            for t in (-1,1):
                balken(f,(t*.26*span,h+.04),(0,h+.47),.08,-.11,'Stuck')
    for u in (-.42,.5):
        q.block(u*max(.3,L-.85*B),.2,h+e+.1,.22,.3,.5,'Ziegel')
        q.block(u*max(.3,L-.85*B),.2,h+e+.36,.28,.36,.05,'Sockelstein')
    plots.reserve(x,d,w,l,a,fixed=True)


p = city_parts()
kurie(p,-15.2,-13.6,radians(38),3.9,2.6,'Putz gelb','Pfanne rot')
kurie(p,-14.9,-4.6,radians(20),4.3,2.7,'Putz weiß','Schiefer')
kurie(p,-16.3,4.6,radians(24),3.8,2.6,'Putz creme','Pfanne alt')
kurie(p,8.9,-2.9,radians(-14),4.4,2.7,'Putz weiß','Schiefer',3)
p.draw('Domsfreiheit • Kurien',0,0,0)


group('17  •  Plätze')


def platte(name, m, *flächen, z=.03):
    """Flat ground of one paving, every area a polygon of (x, d), counterclockwise."""
    b = city_parts()
    for f in flächen:
        b.face([(x,d,z) for x,d in f],m)
    b.draw(name,0,0,0)


# The market, with the street that leaves it towards us and the lane up to the cathedral
platte('Open forum','Marktpflaster',[
    (-15.6,-32.8),(-7.4,-35.),(-.2,-37.2),(.1,-41.),(-1.4,-41.),(-8.,-40.2),(-17.6,-39.),(-19.6,-44.6),(-1.4,-46.8),(4.,-47.4),(20.2,-46.),(18.4,-41.6),(12.,-42.),(6.8,-42.4),(3.8,-41.8),(3.9,-39.2),(12.2,-37.2),(26.,-34.2),(25.8,-28.4),(26.,-21.9),(11.5,-24.5),(8.05,-26.2),(2.77,-27.33),(2.13,-24.2),(3.85,-19.),
    (-1.62,-20.62),(-.42,-23.18),(-13.34,-29.21),(-15.2,-28.6)])
D = lambda a,b: dort(a*DK,b*DK)
platte('Open forum','Domplatz',[
    (-1.62,-20.62),(3.85,-19.),(3.85,-16.4),(2.15,-11.35),(3.,-11.1),(2.15,-8.5),(2.85,-7.),(4.4,-7.6),(6.2,-4.6),(5.4,.4),D(3.2,1.),D(3.2,.33),D(-2.7,.33),D(-2.7,1.6),D(-2.4,1.8),
    D(-2.4,9.4),D(-3.1,9.4),D(-3.1,12.),D(-4.6,12.),D(-4.6,1.2),(-12.2,-5.),(-12.4,-16.),(-11.4,-21.2)])
platte('Field','Rasen',[D(-4.7,1.35),D(-4.7,14.6),(-14.4,10.8),(-13.2,-4.6)],[(2.2,3.),(6.7,3.6),(6.8,15.2),(-3.,15.2),(-2.4,13.2),(-.4,8.6)],[(20.6,.6),(25.4,1.4),(25.,10.),(17.6,10.),(19.3,4.4)],[(-26.,-32.2),(-19.2,-30.9),(-19.6,-27.8),(-26.,-29.)],
       [(-21.,12.8),(-14.9,11.4),(-10.2,13.2),(-8.6,17.6),(-20.6,17.6)],[(-27.,-19.4),(-20.6,-18.2),(-21.2,-14.2),(-27.,-15.4)],[(14.6,-21.2),(22.6,-19.8),(22.2,-17.2),(14.4,-18.6)],[(13.8,-10.8),(22.8,-9.),(22.8,-6.),(14.,-7.8)],z=.02)

streifen = lambda b,a0,a1,w: [D(a0-w/2,-b[0]),D(a0+w/2,-b[0]),D(a1+w/2,-b[1]),D(a1-w/2,-b[1])]
platte('Gravel','Kiesweg',streifen((17.,2.2),-7.4,-7.4,1.3),streifen((12.9,3.4),-4.6,-4.6,1.3),z=.036)


def kurve(punkte, n=7):
    """A smooth line through the points, with its direction."""
    p_ = [punkte[0],*punkte,punkte[-1]]
    linie = [tuple(.5*(2*b[c]+(e[c]-a[c])*t+(2*a[c]-5*b[c]+4*e[c]-g_[c])*t*t+(3*b[c]-a[c]-3*e[c]+g_[c])*t**3) for c in (0,1))
             for a,b,e,g_ in zip(p_,p_[1:],p_[2:],p_[3:]) for t in (i/n for i in range(n))]+[punkte[-1]]
    return [(x,d,atan2(Y-V,X-U)) for (x,d),(U,V),(X,Y) in zip(linie,linie[:1]+linie,linie[1:]+linie[-1:])]


def band(name, m, weg, u, w, z):
    """A strip of paving of width w, u to the left of a line from kurve."""
    b = city_parts()
    l, r = ([(x-(u+s*w/2)*sin(a),d+(u+s*w/2)*cos(a),z) for x,d,a in weg] for s in (1,-1))
    for i in range(len(weg)-1):
        b.face([r[i],r[i+1],l[i+1],l[i]],m)
    b.draw(name,0,0,0)


band('Gravel','Kiesweg',kurve([D(-4.7,5.3),(-9.4,3.4),(-11.6,.2),(-13.5,-2.2)]),0.,.44,.034)
band('Gravel','Kiesweg',kurve([(-20.4,14.4),(-17.6,14.),(-14.2,14.6),(-11.2,16.2),(-9.1,17.2)]),0.,.5,.034)
band('Gravel','Kiesweg',kurve([(4.6,3.4),(4.3,6.6),(4.9,10.4),(3.4,13.6),(1.4,15.)]),0.,.5,.034)

# The cobbled street from the lanes in front, past the fountain and up to the cathedral
gasse = kurve([(1.,-47.8),(1.9,-44.),(2.5,-40.2),(2.7,-36.8),(2.1,-33.6),(1.,-31.),(.42,-28.4),(.62,-26.),(1.15,-23.8),(1.5,-21.4),(1.62,-19.),(1.5,-16.),(1.,-12.4),(.25,-8.6),(-.4,-5.4),(-.7,-2.9)])
band('Open forum','Kopfstein',gasse,0.,1.2,.038)
for s in (-1,1):
    band('Open forum','Sockelstein',gasse,s*.67,.12,.042)

p = city_parts()
glows = []


def zaun(punkte, h=.34, m='Domstein dunkel', kappe='Sockelstein', w=.09):
    """A garden wall from point to point with its coping, or a clipped hedge without one."""
    for (x,d),(X,Y) in zip(punkte,punkte[1:]):
        q = Lage(p,(x+X)/2,(d+Y)/2,0.,atan2(Y-d,X-x))
        L, h, w = hypot(X-x,Y-d), h+.008, w-.006
        q.block(0,0,h/2,L+w,w,h,m)
        if kappe:
            q.block(0,0,h+.015,L+w+.05,w+.05,.04,kappe)


def vorgarten(x, d, a, w, l, tief=1.5):
    """The front garden of a canon's house: a wall with a gate, beds and a path to the door."""
    q = Lage(p,x,d,0.,radians(a))
    ort = lambda u,v: q.punkt(u,v)[:2]
    for s in (-1,1):
        rand_ = [(s*.34,-l/2-tief),(s*(w/2+.2),-l/2-tief),(s*(w/2+.2),-l/2+.3)]
        zaun([ort(*c) for c in rand_])
        q.block(s*.34,-l/2-tief,.24,.15,.15,.48,'Domstein')
        q.block(s*.34,-l/2-tief,.5,.2,.2,.05,'Sockelstein')
        q.block(s*(w/4+.2),-l/2-.3,.09,w/2-.6,.24,.18,'Beet')
        for i in range(9):
            q.block(s*(.5+(w/2-.6)*i/9),-l/2-.52+.05*(i%2),.05,.09,.09,.1,('d8404e','f3d9e0','e2b13c','8d4a86','5d8a45')[i%5])
    q.block(0,-l/2-tief/2,.035,.44,tief+.1,.012,'Sockelstein')
    return [ort(-w/2-.2,-l/2-tief),ort(w/2+.2,-l/2-tief),ort(w/2+.2,-l/2+.1),ort(-w/2-.2,-l/2+.1)]


platte('Field','Rasen',vorgarten(-15.2,-13.6,38,3.9,2.6),vorgarten(-14.9,-4.6,20,4.3,2.7),vorgarten(-16.3,4.6,24,3.8,2.6),z=.025)
zaun([(-13.6,-3.6),(-14.3,2.)],.3)
zaun([(-14.5,6.4),(-14.9,11.2),D(-5.2,14.9)],.3)
zaun([(6.9,3.4),(7.,15.4)],.26,'Beet',None,.2)


def leuchte(x, d, h=1.1, k=1., z=.03):
    p.vertical(x,d,z,z+h-.16,.022,'Eisen',.015,n=6)
    p.vertical(x,d,z,z+.1,.045,'Eisen',n=6)
    p.vertical(x,d,z+h-.16,z+h-.02,.05,'Leuchte',.075,n=6)
    p.vertical(x,d,z+h-.02,z+h+.05,.085,'Eisen',.02,n=6)
    if k:
        glows.append(((x,d,z+h+.06),k))


def stand(x, d, a, farbe, w=1.02):
    """A market stall: boxes of fruit and flowers under a striped awning."""
    q = Lage(p,x,d,.03,a)
    q.block(0,-.04,.13,.9*w,.42,.26,'Eiche braun')
    for i in range(6):
        for j in range(2):
            u = (i-2.5)*.15*w
            q.block(u,-.17+.17*j,.29+.05*j,.13*w,.15,.07,'Eiche')
            q.block(u,-.17+.17*j,.335+.05*j,.11*w,.12,.05,los.choice(('c8402f','e2a23a','6f9a43','e8cf5a','8d4a86','d9713a','f0e4d0','4f7d3a')))
    for s in (-1,1):
        for v,h in ((-.36,.6),(.3,.6)):
            q.vertical(s*.46*w,v,0,h,.014,'Tuch',n=4)
    markise(q,0,-.02,.8,w,.4,farbe,n=7)
    markise(Lage(q,0,0,0,pi),0,-.02,.8,w,.34,farbe,n=7)
    for s in (-1,1):
        v = [(s*w/2,-.42,.6),(s*w/2,.36,.6),(s*w/2,0,.8)]
        q.face(v if s > 0 else v[::-1],'Tuch')


def tisch(x, d, farbe, hell='Tuch', schirm=True):
    """A café table with its chairs, under a parasol."""
    q = Lage(p,x,d,.03,los.uniform(0,pi/3))
    q.vertical(0,0,0,.17,.014,'Eisen',n=4)
    q.vertical(0,0,.17,.19,.12,'Eiche braun',n=8)
    for i in range(3):
        a = Lage(q,0,0,0,2*pi*i/3+.4)
        a.block(0,-.21,.1,.09,.09,.02,'Eiche')
        a.block(0,-.255,.16,.09,.014,.12,'Eiche')
        for s in (-1,1):
            a.block(s*.035,-.21,.05,.012,.07,.1,'Eisen')
    if schirm:
        q.vertical(0,0,.19,.66,.012,'Tuch',n=4)
        for i in range(8):
            e, f = pi*i/4, pi*(i+1)/4
            m = farbe if i%2 else hell
            q.face([(.36*cos(e),.36*sin(e),.5),(.36*cos(f),.36*sin(f),.5),(0,0,.67)],m)
            q.face([(.36*cos(e),.36*sin(e),.45),(.36*cos(f),.36*sin(f),.45),(.36*cos(f),.36*sin(f),.5),(.36*cos(e),.36*sin(e),.5)],m)


def rad(x, d, a, mantel=None, k=1.3, z=.03):
    """A bicycle, ridden if a coat is given."""
    q = Lage(p,x,d,z,a,k)
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Gummi',n=8)
    for s,t in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(s,t,.008,'Eisen' if mantel else los.choice(('Eisen','b5452f','3d5f86','3f6f62')),n=3)
    if mantel:
        for s in (-1,1):
            q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'39465a',n=4)
            q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,mantel,n=4)
        q.vertical(-.032,0,.14,.27,.034,mantel,.03,n=6)
        q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
        q.vertical(-.03,0,.305,.34,.026,los.choice(('49342a','c9a279','322a23')),.016,n=6)


def bank(x, d, a, z=.03):
    q = Lage(p,x,d,z,a)
    q.block(0,0,.1,.5,.13,.025,'Eiche braun')
    q.block(0,.07,.19,.5,.02,.1,'Eiche braun')
    for s in (-1,1):
        q.block(s*.2,0,.045,.03,.12,.09,'Eisen')


def brunnen(x, d):
    """The fountain on the market: a round basin, and a man of copper on the column."""
    b = Lage(p,x,d,.03)
    lathe(b,0,0,[(0,1.02),(.07,1.02)],'Sockelstein',20)
    n = 20
    for i in range(n):
        a, c = 2*pi*i/n, 2*pi*(i+1)/n
        for r,R,z,Z in ((.84,.84,.07,.33),):
            b.face([(r*cos(a),r*sin(a),z),(r*cos(c),r*sin(c),z),(R*cos(c),R*sin(c),Z),(R*cos(a),R*sin(a),Z)],'Ratsstein')
        b.face([(.88*cos(a),.88*sin(a),.33),(.88*cos(c),.88*sin(c),.33),(.88*cos(c),.88*sin(c),.38),(.88*cos(a),.88*sin(a),.38)],'Ratsstein hell')
        b.face([(.88*cos(a),.88*sin(a),.38),(.88*cos(c),.88*sin(c),.38),(.72*cos(c),.72*sin(c),.38),(.72*cos(a),.72*sin(a),.38)],'Ratsstein hell')
        b.face([(.72*cos(c),.72*sin(c),.26),(.72*cos(a),.72*sin(a),.26),(.72*cos(a),.72*sin(a),.38),(.72*cos(c),.72*sin(c),.38)],'Ratsstein')
    b.face([(.73*cos(2*pi*i/n),.73*sin(2*pi*i/n),.3) for i in range(n)],'Brunnenwasser')
    lathe(b,0,0,[(.28,.2),(.42,.17),(.5,.12),(.62,.12),(.66,.36),(.74,.4)],'Ratsstein hell',12)
    b.face([(.36*cos(2*pi*i/12),.36*sin(2*pi*i/12),.75) for i in range(12)],'Brunnenwasser')
    lathe(b,0,0,[(.74,.1),(1.16,.075),(1.18,.13),(1.24,.13)],'Ratsstein hell',8)
    lathe(b,0,0,[(1.24,.09),(1.4,.065),(1.56,.085),(1.62,.03),(1.65,.045),(1.71,.04),(1.73,.01)],'Kupfer',7)


brunnen(-1.35,-28.7)
gx, gd = cos(gw), sin(gw)
vor = lambda t,o: (GIEBEL[0][0]+gx*t+gd*o,GIEBEL[0][1]+gd*t-gx*o)       # t along the row of gables, o out into the market
for i,(t,o) in enumerate(((1.6,1.15),(2.5,1.5),(3.4,1.1),(7.1,1.1),(7.9,1.55),(8.7,1.1),(9.6,1.5),(12.9,1.1),(13.8,1.45))):
    tisch(*vor(t,o),('b5452f','b5452f','b5452f','3f6f62','3f6f62','3f6f62','3f6f62','d8a13c','d8a13c')[i])
for i,(x,d) in enumerate(((-9.6,-31.6),(-7.9,-30.9),(-6.2,-30.2),(-4.5,-29.6),(-7.9,-33.),(-6.2,-32.4),(-4.5,-31.7),(-2.8,-31.),(-3.3,-33.1),(-1.6,-32.4),(3.4,-32.),(5.1,-31.5),(6.8,-31.))):
    stand(x,d,radians(21 if x < 2 else 15)+los.uniform(-.05,.05),('b5452f','3f6f62','3d5f86','d8a13c')[(i+i//4)%4])
for x,d,k in ((-11.6,-31.,1),(-8.8,-28.7,1),(-5.4,-32.9-.9,1),(-2.4,-29.4,1),(-.1,-30.6,1),(-.2,-25.9,1),(4.3,-29.9,1),(8.4,-28.9,1),(9.6,-25.6,1),(10.8,-32.,1),(1.3,-36.4,1),(3.6,-39.4,1),(.9,-42.4,1),(3.1,-33.4,1),
              (.6,-20.6,1),(-3.6,-18.,1),(-8.,-18.6,1),(-10.6,-15.4,1),(1.8,-9.3,1),(-6.9,-4.6,1),(-11.9,-4.4,1),(3.7,-5.3,1)):
    leuchte(x,d,k=k)
for x,d in ((-14.8,-23.4),(-15.6,-30.2),(-18.9,-37.4),(-17.1,-18.),(-18.,-7.),(-19.,1.),(9.3,-21.9),(9.6,-14.8),(10.,-9.4),(12.,-37.6),(18.,-34.4),(20.,-26.6),(14.6,-26.2),
              (-10.,-43.4),(-5.,-44.4),(8.6,-45.),(14.8,-44.6)):
    leuchte(x,d,z=0.)
for x,d,a in ((-6.9,-9.8,112),(-5.6,-12.9,112),(-4.3,-16.,112),(-2.9,-7.6,-68),(-1.8,-10.4,-68)):
    bank(x,d,radians(a))
def kübel(x, d, h=.3):
    """A planter with a clipped bush and flowers."""
    q = Lage(p,x,d,.03)
    lathe(q,0,0,[(0,.11),(.17,.15),(.18,.13)],'Pfanne hell',8)
    lathe(q,0,0,[(.16,.13),(.16+.3*h,.17),(.16+.7*h,.15),(.16+h,.05)],'Beet',7)
    for i in range(6):
        a = 2*pi*i/6
        q.block(.15*cos(a),.15*sin(a),.21,.06,.06,.06,('d8404e','f3d9e0','e2b13c')[i%3])


for x,d in ((.62,-38.2),(.66,-40.2),(3.5,-41.),(3.55,-38.9),(-.3,-31.6),(3.2,-31.),(-2.7,-29.4),(-.2,-27.4),(5.9,-28.4),(3.9,-28.),(-12.6,-30.4),(-6.2,-28.),(-10.6,-29.9)):
    kübel(x,d)


def denkmal(x, d):
    """A bronze citizen on his pedestal among the limes."""
    q = Lage(p,x,d,.03,KIRCHE)
    for w,z,h in ((1.5,.04,.08),(1.1,.12,.08)):
        q.block(0,0,z,w,w,h,'Sockelstein')
    q.block(0,0,.5,.56,.56,.7,'Ratsstein')
    q.block(0,0,.2,.7,.7,.1,'Ratsstein hell')
    q.block(0,0,.87,.7,.7,.07,'Ratsstein hell')
    lathe(q,0,0,[(.9,.2),(1.1,.17),(1.32,.12),(1.5,.17),(1.6,.12),(1.63,.05),(1.68,.05),(1.71,.075),(1.79,.07),(1.83,.02)],'Bronze',9)
    q.tube((.15,-.02,1.52),(.2,-.14,1.3),.035,'Bronze',.03,n=5)
    q.tube((-.15,-.02,1.52),(-.17,-.1,1.28),.035,'Bronze',.03,n=5)
    for i in range(4):
        a = Lage(q,0,0,0,i*pi/2)
        a.block(0,-1.15,.09,1.5,.18,.16,'Beet')


denkmal(-8.4,-12.4)
for x,d,f_ in ((.45,-36.7,'3d5f86'),(3.75,-36.6,'b5452f'),(4.6,-37.,'b5452f')):
    tisch(x,d,f_)
for i in range(13):
    rad(*D(-3.6-.02*(i%3),2.4+.24*i),KIRCHE+radians(8*(i%3-1)),None)
for i in range(9):
    rad(10.2+.2*i,-34.3+.03*i,radians(98+6*(i%3-1)))
for x,d,a in ((11.4,-30.6,190),(10.4,-33.2,8)):
    bank(x,d,radians(a))
for x,d,a,m in ((2.75,-37.8,95,'c9503f'),(2.4,-38.5,95,'39506a'),(2.05,-42.2,-78,'e2ad55'),(1.75,-32.9,118,'3f6a8f'),(2.75,-34.9,-72,'5e7f63'),(.62,-29.7,104,'d98a70'),(11.2,-29.,20,'5e7f63'),(-13.7,-31.4,25,'d98a70'),(1.4,-22.,80,'f1e6d2'),(-9.6,-9.4,70,'8d5f86'),(-9.,-8.2,72,'e2ad55')):
    rad(x,d,radians(a),m)
for i,(x,d) in enumerate(((1.55,-26.),(1.95,-27.2),(2.35,-28.4))):
    p.vertical(x,d,.03,3.05,.026,'Tuch',.016,n=6)
    lathe(p,x,d,[(3.04,.02),(3.08,.045),(3.12,.02)],'Gold',6)
p.draw('Markt und Domplatz',0,0,0)
tricolour('Fahne 1',1.55,-26.,3.,1.,('28262a','b8352c','e2b13c'),pi+.25)
tricolour('Fahne 2',1.95,-27.2,3.,1.,('2f5596',),pi+.13)


def radfahne(name, x, d, z, turn):
    """The white flag of the city with its black wheel, cut like tricolour."""
    def tuch(u, v, y=0.):
        w = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
        return (.942+.024*w)*u,.138*u*w+y,-(v*2/3+u*(.104+.082*w))
    b = city_parts()
    for i in range(18):
        for j in range(9):
            b.face([tuch(i/18,j/9),tuch(i/18,(j+1)/9),tuch((i+1)/18,(j+1)/9),tuch((i+1)/18,j/9)],'f4f0e6')
    ort = lambda r,a,e=0.: (.5+(r*cos(a)-e*sin(a))/.942,.5+1.5*(r*sin(a)+e*cos(a)))
    teile = [[ort(r,2*pi*(i+k)/18) for r,k in ((.17,0),(.22,0),(.22,1),(.17,1))] for i in range(18)]
    teile += [[ort(r,pi*i/3+.5,e) for r,e in ((.03,-.016),(.175,-.016),(.175,.016),(.03,.016))] for i in range(6)]
    teile.append([ort(.05,pi*i/4) for i in range(8)])
    for t in teile:
        b.face([tuch(u,v,.008) for u,v in t],'2b2a2e')
        b.face([tuch(u,v,-.008) for u,v in t[::-1]],'2b2a2e')
    b.draw(name,x,d,z,turn)['breeze'] = 1.


radfahne('Fahne 3',2.35,-28.4,3.,pi+.01)

g = Random(44)
gruppen = [(*vor(g.uniform(.6,14.2),g.uniform(.5,1.9)),.03,g.choice((1,2,2))) for _ in range(12)]
gruppen += [(x+g.uniform(-.5,.5),d-.62,.03,g.choice((1,2,2,3))) for x,d in ((-9.6,-31.6),(-7.9,-30.9),(-6.2,-30.2),(-4.5,-29.6),(-7.9,-33.),(-4.5,-31.7),(-2.8,-31.),(-1.6,-32.4),(3.4,-32.),(5.1,-31.5),(6.8,-31.))]
gruppen += [(x,d,.03,n) for x,d,n in ((.6,-29.7,2),(-1.9,-27.9,3),(-.4,-27.,1),(3.9,-28.7,2),(5.8,-28.1,3),(7.4,-28.9,2),(3.4,-34.6,2),(1.5,-35.2,2),(1.2,-38.6,2),(1.3,-41.,1),(3.3,-42.8,2),(3.2,-37.8,1),(9.2,-33.4,2),(10.8,-29.6,2),(12.,-31.2,1),(14.2,-28.9,2),(8.2,-32.2,3),(10.6,-27.2,2),(.7,-24.2,2),(2.,-22.,1),(1.2,-19.2,2),
             (-2.2,-3.9,2),(-.4,-4.4,3),(.9,-5.6,1),(-1.1,-6.6,2),(.6,-8.4,2),(1.,-12.4,2),(-.6,-15.2,1),(-3.4,-10.2,2),(-6.8,-14.4,3),(-8.6,-11.2,1),(-9.8,-15.6,2),(-11.,-7.4,2),(-6.2,-3.2,1),(2.9,-3.4,2),(4.6,-2.2,1))]
for x,d,a,farbe in ((-17.3,-13.,96,'b8c4cc'),(-18.2,-3.4,98,'8f3230'),(-19.3,6.2,99,'39506a'),(10.6,-17.8,83,'d9d4c8'),(9.9,-8.4,97,'4d6b58'),(12.6,-27.2,12,'c9a24a')):
    saloon('Auto',x,d,.01,1.1,radians(a),farbe)
gruppen += [(*D(g.uniform(-9.,1.4),-g.uniform(1.5,15.)),.04,g.choice((1,2,2,3))) for _ in range(14)]
gruppen += [(x,d,0.,n) for x,d,n in ((-15.2,-25.4,2),(-15.6,-20.2,1),(-17.,-9.4,2),(9.6,-22.2,2),(10.2,-12.,1),(16.4,-27.,2),(21.,-25.8,1),(-7.4,-44.2,2),(6.6,-44.6,2),(12.2,-44.2,1),(-13.,-42.6,2))]
strollers('Osnabrücker',12,gruppen,sommer,.43)


group('18  •  Linden')
crowns = Batch([foliage('Laub '+h,h) for h in ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(1166)
foliage('Laub Kern','35522f',('24391f',(2.,2.2,2.4),.02))
linde, ahorn, kastanie = (1,2,3,4), (9,10,2,3), (0,5,1,10)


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


def baum(x, d, h, spread=1., shade=linde, sprigs=30, n=12, leaf=1., z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


for i,b in enumerate((4.4,7.1,9.8,12.4)):
    baum(*D(-4.6,-b),1.9+.12*(i%2),1.12,linde if i%2 else ahorn)
for i,b in enumerate((3.4,6.2,9.2,12.2,15.2)):
    baum(*D(-7.4,-b),2.1+.14*(i%2),1.12,ahorn if i%2 else linde)
for x,d,h,s in ((-11.6,-17.6,2.5,kastanie),(-12.4,-9.6,2.1,linde),(-12.9,-1.,1.9,ahorn),(*D(-7.6,3.6),1.7,linde),(*D(-10.4,7.4),2.1,kastanie),(*D(-7.4,10.),1.8,ahorn),(*D(-10.6,12.4),2.1,linde),(*D(-6.2,14.2),1.7,linde),(5.9,-3.,1.9,linde),(-12.,-12.8,2.,ahorn),(-10.3,-19.6,2.3,linde),(-7.6,-20.4,2.1,kastanie),(-11.6,-7.,1.8,linde),(7.6,-7.,2.1,ahorn),
                (5.9,4.6,2.2,kastanie),(3.6,6.4,1.9,linde),(5.8,8.4,2.2,ahorn),(3.1,10.,1.9,kastanie),(6.4,12.4,2.,linde),(-.6,13.2,2.,ahorn),(1.2,12.2,1.8,linde),(9.9,-29.7,2.4,kastanie),(-14.2,-31.9,2.1,linde)):
    baum(x,d,h,1.12,s)
for x,d,h,s in ((-20.4,-29.9,3.1,linde),(-23.4,-30.2,3.3,kastanie),(-22.,-17.,3.,ahorn),(-24.6,-16.6,3.2,linde),(-23.,-3.4,2.6,kastanie),(-27.,-3.8,2.4,linde),(-25.4,10.,2.6,ahorn),(-29.,9.6,2.5,linde),
                (16.4,-20.,3.1,linde),(20.,-18.8,3.3,kastanie),(23.2,-18.2,3.,ahorn),(15.8,-9.4,2.4,ahorn),(19.8,-7.8,2.7,linde),(-17.4,-41.6,2.6,kastanie),(19.6,-37.2,2.7,linde),(-15.4,-36.-.4,1.5,ahorn),(11.2,4.4,2.8,linde),(-18.2,17.2,2.2,linde),(-16.4,15.6,2.,ahorn),(-10.2,15.6,1.9,kastanie),(-19.6,14.6,2.1,linde),(-14.6,13.2,1.6,ahorn),(21.6,4.2,2.3,linde),(23.4,3.2,2.5,ahorn),(21.4,7.4,2.4,kastanie),(19.4,9.2,2.2,linde),(15.,-2.4,1.9,linde),(22.6,-1.,2.,ahorn),
                (-18.4,.6,1.9,linde),(-16.9,-9.2,1.8,ahorn),(8.8,-10.6,1.8,linde),(9.7,-19.4,1.8,ahorn),(-16.7,-18.6,2.,linde),(-31.2,-30.,2.6,linde),(-11.5,-36.1,2.5,kastanie),(9.2,-37.8,2.8,ahorn),(12.6,-32.4,1.9,ahorn),(-15.7,-22.2,1.9,ahorn),(-16.3,-26.8,1.9,linde),(13.6,-27.3,1.6,linde),(17.4,-26.5,1.7,linde),(21.4,-25.7,1.7,linde),(-11.9,-23.2,3.1,kastanie),(-4.8,-19.9,2.7,linde),(24.8,5.8,2.4,linde),(.7,14.9,1.7,ahorn),(-21.9,-28.6,2.8,ahorn),(17.9,-19.4,3.,ahorn),(-30.4,-17.4,2.8,linde),(25.4,-8.2,2.8,kastanie),(23.,-37.4,2.4,ahorn)):
    if plots.fits(x,d,.5,.5):
        baum(x,d,h,1.1,s,27,11)
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34


group('19  •  Stadt')
town = bd.City('Stadt',780,near=18.,far=104.,top=.4225,level=-.03,turn=.31,shrink=.42,cell=(9.6,8.2),storey=.6,pitch=.43,haze=(.05,.5),start=4.,paint=64.)
town.river([(16.,70.),(11.5,52.),(9.4,40.),(8.5,31.),(7.7,25.4),(6.5,21.6),(3.6,20.),(-1.,18.9),(-8.,19.4),(-18.,22.),(-34.,27.)],2.1,trees=False)


p = city_parts()
mx, md, ma = 4.5, 22.2, radians(5)
q = haus(p,mx,md,ma,2.8,1.7,2,s=.74,holz='Eiche braun',wand='Putz weiß',dach_='Pfanne rot',gauben=2,z=town.ground(mx,md))
for t in (-.1,.1):                        # the wheel of the mill on the Hase
    archivolt(q,-.45,-1.08+t,.14,.5,.5,.08,.05,'Eiche',16,0,2*pi)
for i in range(12):
    a = pi*i/6
    q.tube((-.45,-1.06,.14),(-.45+.5*cos(a),-1.06,.14+.5*sin(a)),.018,'Eiche',n=4)
    Lage(q,-.45,-1.06,.14).block(.54*cos(a),0,.54*sin(a),.07,.24,.07,'Eiche braun')
p.draw('Mühle an der Hase',0,0,0)
town.reserve(mx,md,3.4,2.8,ma)


town.put(bd.bridge(25.,1.5,'stone',spans=15,stone='b9a184',width=.9),*town.spot(7.6,.4428),.06,name='Viadukt',haze=.16)
town.put(bd.hall(4.6,3.4,1.7,naves=2,wall='sandstone',roof='7f8d97'),*town.spot(9.2,.4365),.2,name='Hauptbahnhof',haze=.22)
town.put(bd.church(5.2,2,wall='sandstone',trim='stone',head='pyramid',cap='copper',roof='redtile'),*town.spot(12.6,.4615),radians(24),name='St. Johann',flood=.3,haze=.12)
town.put(bd.church(4.2,1,wall='redbrick',head='spire',cap='slate',roof='redtile'),*town.spot(4.6,.4335),.5,name='Kirche Schölerberg',flood=.3,haze=.24)
town.put(bd.church(4.,1,wall='sandstone',head='spire',cap='copper',roof='slate'),*town.spot(-9.8,.4435),.6,name='Kirche Schinkel',flood=.3,haze=.2)
town.put(bd.church(3.6,1,wall='redbrick',head='needle',cap='slate',roof='redtile'),*town.spot(-15.,.431),.5,name='Kirche Lüstringen',flood=.3,haze=.26)
town.put(bd.chimney(4.4,bands=None,tone='a8604a'),*town.spot(-18.6,.4405),name='Schlot',haze=.24)


def frei(x, d):
    """The far city begins behind the cathedral and behind the blocks of the old town."""
    return d > (17.6 if x < -21. else 21. if x < 7. else 10.6)


def viertel(x, d):
    r = town.rng.random()
    if d < 34.:
        return 'old' if r < .5 else 'quarter' if r < .9 else 'park'
    if d < 66.:
        return 'quarter' if r < .52 else 'villas' if r < .82 else 'park' if r < .94 else 'industry'
    return 'field' if r < .5 else 'copse' if r < .74 else 'village' if r < .88 else 'villas'


town.reserve(*KATHARINA_MITTE,5.6,12.8,KW)
town.fill(viertel,roofs=('a3523c','8f4736','b8664a','6b625e','a85a42','7d4032','5d5f66'),walls=('efe4cf','e4d3b0','f3ead9','d9d3c8','d8b48c','ead9c6','c9c6c0'),
          roof=('gable','gable','hip','flat'),where=frei,lamps=5,lit=.34,glow=1.1,leafy=2.4,parks=0.,squares=.02)


group('20  •  Teutoburger Wald')
bd.air(day='a3c1e2',evening='b3a5bf')
horizont = .4115
bd.plain('Feldmark',77,near=104.,far=172.,level=town.base(104.)-.05,top=horizont,haze=(.2,.4),paint=60.,shrink=.3,woods=.16,villages=.08,leafy=.8,
         crops=('8a9a54','d9bd62','a9ab55','7c964c','d6c07a','8f8a5c'))
bd.hills('Teutoburger Wald',[(-34,.35),(-20,.42),(-12,.5),(-6,.62),(-1,.7),(3,.95),(6,1.25),(9,1.5),(12,1.95),(15,2.25),(18,2.6),(21,2.75),(26,3.),(34,3.1)],
         d=204.,foot=horizont-.001,haze=.42,sky=.08,mist=.1,seed=5,detail=.8,rugged=.3,canopy=.04,woods=('45627a','6a8398'))
rand = bd.hills('Holter Berg',[(-34,.9),(-22,1.05),(-16,1.2),(-11,1.35),(-8,1.3),(-5,1.05),(-2,.8),(1,.6),(4,.75),(7,.95),(10,.9),(13,1.15),(17,1.35),(22,1.5),(34,1.7)],
                d=190.,foot=horizont-.001,haze=.27,mist=.1,seed=14,detail=.8,rugged=.3,canopy=.06,lights=30,woods=('3c5a4c','66805a'))
for i,(u,h) in enumerate(((-13.8,2.4),(-11.3,2.6),(-9.,2.5),(3.9,1.8),(5.1,1.7),(13.9,2.6),(16.2,2.4))):
    x, d, z = rand.crest(u)
    bd.put(bd.turbine(h/rand.lens.scale(d,z),angle=.35+.7*i),'Windrad %d'%(i+1),x,d,z-.12,.15,haze=.2,paint=True)


group('21  •  Licht')
for (x,d,z),k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),62.*k,.16,'ffb868')
for x,d,z,kraft,tx,td,tz in ((4.,-7.4,.5,330,1.6,-.4,7.4),(-1.9,-5.2,.5,170,-2.6,-1.6,6.4),(*D(-4.6,4.4),.3,90,*D(-2.4,5.2),2.2),(*D(-4.9,11.2),.3,70,*D(-3.2,10.6),2.8),(4.3,-20.2,.4,160,6.,-17.4,5.2),
                             (2.7,-18.4,.3,130,4.4,-14.6,2.8),(20.8,-3.6,.4,300,19.2,-1.2,6.),(3.4,-29.6,.6,40,4.,-27.,3.),(7.6,-28.4,.6,36,7.,-26.3,3.),(*vor(4.6,2.),.2,70,*vor(4.4,0.),2.4),(*vor(11.2,2.),.2,70,*vor(11.2,0.),2.4)):
    lamp('Strahler',xyz(x,d,z),kraft,.35,'ffd3a0',xyz(tx,td,tz))
