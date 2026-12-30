"""Kragujevac. The Prince's Arsenal on the right bank of the Lepenica, the old town across the river, Rudnik behind it.

The camera hangs over the yards of the arsenal and looks west-north-west (bearing 293 degrees), so north is on the
right and the evening sun stands on the left. The old foundry turns its gable to us. Churches show their choir, their
towers stand behind. From left to right, as seen from there: the foundry (293 degrees), the Old Church (311) by the
bridge on our bank, Amidža's Konak (315) and the Gymnasium (317) across the river, Mihailo's Konak beside them.
Šumarice (295) lies beyond the town in line with the foundry, and Rudnik (295, 33 km) closes the valley.
"""
from math import atan2, copysign, cos, floor, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, mira = 16., 4.2
nagib = radians(pitch)
aim_camera(xyz(0.,-focus*cos(nagib),mira+focus*sin(nagib)),pitch,450.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour

plots, oko, kocka = Plots(), bd.Lens(), Random(1853)
okret = -radians(12.)

# The arsenal stands on level ground. Behind it the valley falls away, so that the town climbs the frame slowly.
bd.air(day='9dbbdf',evening='a79dc0')
town = bd.City('Kragujevac',1818,near=14.,far=94.,top=.414,level=0.,start=-24.,turn=-.42,shrink=.4,cell=(8.4,6.8),storey=.5,pitch=.4,street=.56,
               haze=(.02,.4),paint=80.)
tlo = town.base
for name,tone,shade in (
        ('Malter žuti','f1c56a','cf9b49'), ('Malter krem','f6e7c9','dac5a0'), ('Malter beli','f8f1e3','ddd1bb'), ('Malter roza','e5b09a','c48a74'),
        ('Malter oker','dfae6c','b98549'), ('Malter sivi','d9d4c8','b5ad9f'), ('Malter plavi','b9cad0','8ea4ad'), ('Malter zeleni','bfcca9','97a881'),
        ('Kreč','fcf7eb','e4dbc8'), ('Trava','86a14c','5f7f36'), ('Trava obale','92ab55','66853a'), ('Travnjak','7d9b47','597b34'),
        ('Šljunak','d3c1a1','ae9873'), ('Asfalt','7d7873','635e59'), ('Zemlja','8a745a','64523e'), ('Živica','52733a','335028')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,1.7),.013))
for name,tone,shade in (('Cigla','c9623f','97432b'), ('Cigla stara','b55d43','83402d'), ('Cigla tamna','8c4431','662f21'), ('Cigla žuta','e6bd6e','c4964e'),
                        ('Cigla svetla','d58660','ab5f3f')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.4,2.6,3.),.012)),course=.06)
for name,tone,shade in (('Kamen','d2c5ae','aa9a80'), ('Kamen beli','efe7d6','d0c4ac'), ('Granit','aca49a','857d73')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.016)),True)
for name,tone,shade in (('Crep','c4683f','904428'), ('Crep stari','b4694a','80432e'), ('Crep tamni','98583f','6b3b2b'), ('Crep svetli','d28d5e','a2623f')):
    city_pantiles(name,tone,shade,rib=.115)
city_paving(surface('Kaldrma','b7a48e',.8,texture=('8f7d69',(1.9,2.1,1.),.01)),.22,.14,okret)
city_paving(surface('Ploče','d6c8b1',.78,texture=('b3a38a',(1.7,1.9,1.),.01)),.44,.3,okret)
for name,tone,metal in (('Gvožđe','363b3d',.3), ('Čelik','4d555c',.3), ('Cink','a9b3b9',.35), ('Šina','8f8b86',.5), ('Rđa','7f4d38',.1)):
    surface(name,tone,.5,metal)
surface('Bronza','8a7448',.38,.6,('5b4b30',(3.,3.,2.),.012))
surface('Kupola','8c97a0',.42,.4,('69747e',(3.,3.,1.6),.01))
surface('Zlato','e6b04a',.3,.75)
surface('Drvo','74492f',.64,texture=('4c2e1c',(4.,4.,.8),.012))
surface('Drvo svetlo','a9794f',.66,texture=('7f5636',(4.,4.,.8),.012))
surface('Vrata','4a6552',.6,texture=('37503f',(4.,4.,.8),.01))
surface('Krovno staklo','b9ced7',.2,.25,texture=('8fabb8',(1.6,1.6,1.1),.001))
surface('Hala','ffcf8a',.35,glow=1.5)
surface('Svetlo','ffe2ad',.3,glow=5.2)
surface('Stop svetlo','ff5a3c',.3,glow=5.)
for name,tone in (('Platno belo','f6eedd'), ('Platno crveno','c84a3a'), ('Platno zeleno','4f8a60'), ('Platno žuto','e6b44a'), ('Platno plavo','4d7ba3'), ('Slova','4a3226')):
    surface(name,tone,.68)
stakla = ('cool','smoke','cool','cool','curtain','honey','cool','amber')
okna = ('cool','smoke','cool','cool','honey','cool','smoke','cool','amber','cool','cool')


# --- Geometry --------------------------------------------------------------------------------------------------------
class Deo(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Deo) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


X0, D0, ca, sa = -1.8, .4, cos(okret), sin(okret)


def mreza(u, v):
    """The grid of the arsenal: u to the right along the fronts, v away from us. The door of the foundry is its origin."""
    return X0+ca*u-sa*v, D0+sa*u+ca*v


def krivulja(points, n=7):
    """A smooth line through the points."""
    q = [points[0],*points,points[-1]]
    out = []
    for i in range(len(points)-1):
        a, b, c, e = q[i:i+4]
        out += [tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in (0,1))
                for t in (k/n for k in range(n))]
    return out+[points[-1]]


def pomak(line, e):
    """The line moved e metres to its right, with mitred corners."""
    out = []
    for i,(x,d) in enumerate(line):
        ns = []
        for (a,b),(c,f) in zip(line[max(0,i-1):i+1],line[max(0,i-1)+1:i+2]):
            k = hypot(c-a,f-b)
            ns.append(((f-b)/k,(a-c)/k))
        u, v = (sum(n[j] for n in ns)/len(ns) for j in (0,1))
        s = max(.3,u*u+v*v)
        out.append((x+u/s*e,d+v/s*e))
    return out


def traka(p, line, lo, hi, z, m, z2=None, dno=(False,False)):
    """A strip between two offsets to the right of a line, sloping from z to z2. dno: that edge keeps the level of the line."""
    rows = []
    for o,w,korito in ((lo,z,dno[0]),(hi,z if z2 is None else z2,dno[1])):
        rows.append([(x,d,w+tlo(c if korito else d)) for (x,d),(_,c) in zip(pomak(line,o),line)])
    for i in range(len(line)-1):
        p.face([rows[1][i],rows[1][i+1],rows[0][i+1],rows[0][i]],m)


def polje(f, u, y, z, w, h, m):
    """A flat rectangle in the wall v = y."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def daska(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def strane(q, w, l, skip=(), rub=-.07):
    """The walls of a block of w x l that a tab can see: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        if k in skip:
            continue
        f, half = Deo(q,0,0,0,k*pi/2), (w if k%2 else l)/2
        a, b = f.point(0,-half), f.point(0,-half-1)
        n, v = (b[0]-a[0],b[1]-a[1]), (oko.x-a[0],oko.d-a[1])
        if n[0]*v[0]+n[1]*v[1] > rub*hypot(*n)*hypot(*v):
            yield k, f, (l if k%2 else w), -half


def sims(f, y, z, span, h, m, out=.05, u=0.):
    """A string course or cornice."""
    f.block(u,y-out/2+.01,z,span,out+.02,h,m)


def luk(f, u, y, z, w, h, m, rise=None, n=8):
    arch(f,u,y,z,w,h,w/2 if rise is None else rise,m,n)


def venac(f, u, y, z, rx, rz, t, tones, n=7):
    """Voussoirs in alternating brick over an arch that springs at z."""
    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        f.face([(u+rx*cos(a),y,z+rz*sin(a)),(u+(rx+t)*cos(a),y,z+(rz+t)*sin(a)),(u+(rx+t)*cos(b),y,z+(rz+t)*sin(b)),(u+rx*cos(b),y,z+rz*sin(b))],
               tones[i%len(tones)])


def lucni(f, u, y, z, w, h, staklo=None, *, dvojni=False, detail=2, okvir='Cigla žuta'):
    """A round-arched factory window: yellow jambs, voussoirs in two colours, bars and a stone sill."""
    r, staklo = w/2, staklo or kocka.choice(okna)
    letve = 'Čelik' if staklo in ('honey','amber') else 'joinery'
    luk(f,u,y-.012,z-.02,w+.13,h+.08,okvir)
    venac(f,u,y-.019,z+h-r,r,r,.1,('Cigla tamna','Cigla žuta'))
    luk(f,u,y-.026,z,w,h,staklo)
    if detail > 1:
        for t in (.3,.58):
            polje(f,u,y-.033,z+t*h,w,.018,letve)
        polje(f,u+.005,y-.035,z,.05 if dvojni else .022,h-(.4*r if dvojni else .06),letve)
        if dvojni:
            for s in (-1,1):
                venac(f,u+s*.25*w,y-.034,z+h-r,.25*w-.026,.25*w-.026,.028,(letve,),5)
        f.block(u,y-.03,z-.04,w+.17,.09,.05,'Kamen beli')


def okulus(f, u, y, z, r, staklo='smoke', n=12):
    krug = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    for i,(a,b) in enumerate(krug):
        c, e = krug[(i+1)%n]
        f.face([(u+r*a,y-.019,z+r*b),(u+1.34*r*a,y-.019,z+1.34*r*b),(u+1.34*r*c,y-.019,z+1.34*r*e),(u+r*c,y-.019,z+r*e)],'Cigla žuta')
    f.face([(u+r*a,y-.024,z+r*b) for a,b in krug],staklo)
    polje(f,u+.004,y-.03,z-r,.024,2*r,'joinery')
    polje(f,u,y-.032,z-.008,2*r,.024,'joinery')


def zupci(f, y, a, h0, h1, n, m='Cigla žuta', sides=(-1,1), at=0.):
    """Corbels that climb under a gable, and the raking band above them. a is half the width, at its middle."""
    for s in sides:
        for i in range(n):
            t = (i+.5)/n
            f.block(at+s*a*(1-t),y-.03,h0+(h1-h0)*t-.2,.5*a/n,.08,.16,m)
        low = [(at-a,y-.034,h0-.1),(at,y-.034,h1-.1),(at,y-.034,h1),(at-a,y-.034,h0)]
        f.face(low if s < 0 else [(2*at-u,v,w) for u,v,w in low[::-1]],m)


def dvovodni(q, w, l, z, rise, m, *, o=.12, front=.1, back=.06, sleme='Crep tamni', t=.06):
    """A gabled roof with its ridge along v."""
    a, drop = w/2+o, rise*o/(w/2)
    y0, y1 = -l/2-front, l/2+back
    daska(q,[(-a,y0,z-drop),(0.,y0,z+rise),(-a,y1,z-drop),(0.,y1,z+rise)],m,t)
    daska(q,[(0.,y0,z+rise),(a,y0,z-drop),(0.,y1,z+rise),(a,y1,z-drop)],m,t)
    q.tube((0,y0,z+rise+t),(0,y1,z+rise+t),.045,sleme,n=6)


def cetvorovodni(q, w, l, z, rise, m, o=.1, sleme='Crep tamni', strm=.8, x=0., y=0.):
    """A hipped roof."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-strm*b),.02) if w >= l else (.02,max(.03,b-strm*a))
    base, top = [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)], [(x-e,y-g),(x+e,y-g),(x+e,y+g),(x-e,y+g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.026,sleme,n=4)
    if max(e,g) > .05:
        q.tube((x-e,y-g,z+rise),(x+e,y+g,z+rise),.034,sleme,n=5)


slova = {'М': (.86,[[(0,0),(0,1),(.43,.35),(.86,1),(.86,0)]]), 'У': (.72,[[(0,1),(.36,.4)],[(.72,1),(.36,.28),(.22,.04),(.05,.02)]]),
         'З': (.66,[[(.02,.84),(.2,1),(.46,1),(.62,.84),(.6,.64),(.42,.53),(.24,.53)],[(.42,.53),(.66,.38),(.66,.18),(.48,0),(.18,0),(0,.16)]]),
         'Е': (.6,[[(.6,1),(0,1),(0,0),(.6,0)],[(0,.52),(.5,.52)]]), 'Ј': (.5,[[(.5,1),(.5,.22),(.36,0),(.14,0),(0,.16)]]),
         'П': (.72,[[(0,0),(0,1),(.72,1),(.72,0)]]), 'И': (.74,[[(0,1),(0,0),(.74,1),(.74,0)]]),
         'Ц': (.8,[[(0,1),(0,0),(.66,0)],[(.66,1),(.66,0)],[(.6,0),(.8,0),(.8,-.2)]]), 'А': (.78,[[(0,0),(.39,1),(.78,0)],[(.15,.34),(.63,.34)]])}


def natpis(f, u, y, z, h, rec, m, t=.17, gap=.3):
    """Cyrillic capitals of height h, drawn stroke by stroke on the wall v = y."""
    at = u-h*(sum(slova[c][0]+gap for c in rec)-gap)/2
    for c in rec:
        wide, lines = slova[c]
        for j,line in enumerate(lines):
            for i,((a,b),(k,e)) in enumerate(zip(line,line[1:])):
                n = hypot(k-a,e-b)
                p, q = (k-a)/n*t/2, (e-b)/n*t/2
                lift = y-.002*(i%2+2*j)
                f.face([(at+h*x,lift,z+h*w) for x,w in ((a-p+q,b-q-p),(k+p+q,e+q-p),(k+p-q,e+q+p),(a-p-q,b-q+p))],m)
        at += h*(wide+gap)


# --- The river --------------------------------------------------------------------------------------------------------
OBALA, VODA = 2.9, -.6                       # half the width between the edges of the banks, and the water
tok = krivulja([(-44.,35.5),(-32.,29.6),(-21.,24.8),(-11.5,20.6),(-3.6,17.),(2.2,14.2),(6.3,11.2),(9.2,7.2),(11.5,2.3),(13.8,-4.),(16.9,-11.6),(21.,-20.4),(26.4,-30.5),(33.,-42.)],8)


def reka(x, d):
    """Distance from the middle of the Lepenica, positive on the side of the town."""
    best, side = 1e9, 1.
    for (a,b),(c,e) in zip(tok,tok[1:]):
        u, v = c-a, e-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        k = hypot(x-a-t*u,d-b-t*v)
        if k < best:
            best, side = k, 1. if u*(d-b)-v*(x-a) > 0 else -1.
    return best*side


def na(line, x):
    """d of a line that runs from left to right, at x."""
    for (a,b),(c,e) in zip(line,line[1:]):
        if x <= c:
            return b+(e-b)*(x-a)/(c-a)
    return line[-1][1]


blizu, preko = pomak(tok,OBALA), pomak(tok,-OBALA)

group('09  •  Lepenica')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .024
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('3a6656'), color('8db28c')
sredina = krivulja(tok[::8],20)
rubovi = [pomak(sredina,-2.3+4.6*j/10) for j in range(11)]


def talas(i, j):
    x, d = rubovi[j][i]
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,VODA+tlo(sredina[i][1])+.01*cos(1.9*x-.7*d+t)+.005*sin(4.1*x+1.3*d+.6*t))


grid_mesh('Lepenica',len(sredina)-1,10,talas,'Fjord')

group('10  •  Obale i tlo')
p = city_parts()
for (o,z,k),(e,w,l) in zip(((OBALA+.12,.004,False),(OBALA,0.,False),(2.16,-.5,True)),((OBALA,0.,False),(2.16,-.5,True),(1.3,-1.1,True))):
    traka(p,tok,-o,-e,z,'Trava obale',w,(k,l))
    traka(p,tok,e,o,w,'Trava obale',z,(l,k))
p.draw('Canal bank',0,0,0)
p = city_parts()
traka(p,tok,-2.14,-1.93,-.47,'Kamen beli',-.62,(True,True))
traka(p,tok,1.93,2.14,-.62,'Kamen beli',-.47,(True,True))
p.draw('Quay coping',0,0,0)
DNO = -66.


def ravnica(i, j):
    x = -34.+i
    d = DNO+(na(blizu,x)-DNO)*j/32
    return xyz(x,d,tlo(d))


def druga_obala(i, j):
    # It runs on below the first blocks of the town and closes the gaps between them. On the slope it lies lower, blocks are flat.
    x = -42.+i
    d = na(preko,x)+26.*(j/14)**1.3
    return xyz(x,d,tlo(d)-.02-(min(.3,.1*max(0.,d-13.)) if reka(x,d) > OBALA+2.4 else 0.))


grid_mesh('Plain',70,32,ravnica,'Trava')
grid_mesh('Bank',76,14,druga_obala,'Travnjak')


# --- Street and yards ---------------------------------------------------------------------------------------------------
group('10  •  Ulice i dvorišta')
MOST = (10.55,4.42), atan2(.561,.827)
ulica = krivulja([mreza(6.9,-68.),mreza(6.9,-50.),mreza(6.9,-35.),mreza(6.9,-20.),mreza(6.9,-11.5),(3.75,-6.6),(4.7,-3.),(5.95,-.1),(7.8,2.35),(10.55,4.42),(13.3,6.1),(18.,8.5),(25.,11.2),(34.,14.4)],8)
p = city_parts()
traka(p,ulica,-1.15,1.15,.036,'Asfalt')
p.draw('Wheel tracks',0,0,0)
p = city_parts()
for s in (-1,1):
    lo, hi = sorted((s*1.15,s*1.75))
    traka(p,ulica,lo,hi,.085,'Ploče')
    for o in (lo,hi):
        a = pomak(ulica,o)
        for u,v in zip(a,a[1:]):
            q = [(*u,-.01),(*v,-.01),(*v,.085),(*u,.085)]
            p.face(q if o == hi else q[::-1],'Kamen beli')
p.draw('Curb and paving flags',0,0,0)


def ploca(p, u0, u1, v0, v1, z, m, n=1, k=1):
    """A floor in the grid of the arsenal, cut into n x k fields."""
    for i in range(n):
        for j in range(k):
            a, b = (u0+(u1-u0)*(i+t)/n for t in (0,1))
            c, e = (v0+(v1-v0)*(j+t)/k for t in (0,1))
            p.face([(*mreza(a,c),z),(*mreza(b,c),z),(*mreza(b,e),z),(*mreza(a,e),z)],m)


PIJACA = 9.1,17.2,-26.2,-9.4
p = city_parts()
ploca(p,-5.4,5.1,-10.4,1.,.012,'Kaldrma',3,3)
ploca(p,-24.,5.1,-66.,-10.4,.012,'Kaldrma',7,14)
ploca(p,*PIJACA,.014,'Ploče',3,5)
ploca(p,8.7,18.2,-31.4,-26.2,.017,'Kaldrma',3,2)
p.draw('Paving and setts',0,0,0)
p = city_parts()
ploca(p,8.7,34.,-34.4,-31.4,.02,'Asfalt',6,1)
ploca(p,9.,21.8,-50.5,-35.2,.016,'Šljunak',4,4)
p.draw('Gravel',0,0,0)
p = city_parts()
for s in (-1,1):
    traka(p,tok,s*(OBALA+(1.3 if s < 0 else .45)),s*(OBALA+(.45 if s < 0 else 1.3)),.02 if s > 0 else .004,'Šljunak')
staza = krivulja([mreza(5.0,-2.),mreza(5.3,3.),(4.75,6.4),(4.85,7.9)],5)
traka(p,staza,-.5,.5,.016,'Šljunak')
p.draw('Compacted gravel',0,0,0)

# --- The foundry ------------------------------------------------------------------------------------------------------
group('11  •  Topolivnica')
p = city_parts()
q = Deo(p,X0,D0,0.,okret)
a, b, L = 1.95, 4.05, 7.4
hb, ho, hn, hs, y = 2.25, 3.25, 3.9, 5.3, -.35     # eaves and ridge of the aisles, of the nave, and the plane of its front
nagnut = (hs-hn)/a
q.block(0,(L+y)/2,(hn-.2)/2,2*a,L-y,hn+.2,'Cigla')
polygon(q,[(-a,hn),(a,hn),(0,hs)],y,.3,'Cigla')
for s in (-1,1):
    prof = [(a-.1,-.2),(b,-.2),(b,hb),(a-.1,ho)]
    polygon(q,prof if s > 0 else [(-u,w) for u,w in prof[::-1]],0.,L,'Cigla')
    low = [(-a-.26,y-.46,hn-.26*nagnut),(0,y-.46,hs),(-a-.26,L+.1,hn-.26*nagnut),(0,L+.1,hs)]
    daska(q,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],'Crep stari',.07)
    k = (ho-hb)/(b-a)
    low = [(-b-.2,-.24,hb-.2*k),(-a,-.24,ho),(-b-.2,L+.1,hb-.2*k),(-a,L+.1,ho)]
    daska(q,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],'Crep stari',.07)
q.tube((0,y-.46,hs+.07),(0,L+.1,hs+.07),.05,'Crep tamni',n=6)
# The front of the nave.
for s in (-1,1):
    q.block(s*1.79,y-.045,1.93,.3,.13,3.86,'Cigla')
    q.block(s*.86,y-.04,1.93,.2,.12,3.86,'Cigla')
    lucni(q,s*1.31,y,.6,.46,1.6,('honey','cool')[s > 0],dvojni=False)
    polje(q,s*1.31,y-.01,2.4,.5,.36,'Malter krem')
    polje(q,s*1.31,y-.01,2.98,.68,.8,'Malter krem')
    lucni(q,s*1.31,y,3.04,.4,.68,'cool')
polje(q,0,y-.01,2.98,1.5,.8,'Malter krem')
for u in (-.36,.36):
    lucni(q,u,y,3.04,.46,.7,'honey')
for s in (-1,1):
    sims(q,y,.4,1.2,.1,'Kamen beli',.09,s*1.37)
sims(q,y,2.9,2*a+.06,.09,'Cigla žuta',.13)
sims(q,y,hn-.05,2*a+.08,.11,'Cigla žuta',.12)
luk(q,0,y-.05,0,1.42,2.2,'Cigla žuta',n=12)
venac(q,0,y-.058,1.49,.56,.56,.17,('Cigla tamna','Cigla žuta'),11)
luk(q,0,y-.066,0,1.12,2.05,'Vrata',n=12)
arch(q,0,y-.074,1.5,1.,.5,.5,'honey',10)
for k in range(1,6):
    g = k*pi/6
    q.tube((0,y-.082,1.5),(.5*cos(g),y-.082,1.5+.5*sin(g)),.012,'Vrata',n=3)
polje(q,.004,y-.076,.02,.03,1.44,'Slova')
for s in (-1,1):
    for z,h in ((.14,.5),(.76,.6)):
        polje(q,s*.27,y-.075,z,.34,h,'Živica')
q.block(0,y-.03,2.62,1.66,.12,.44,'Cigla tamna')
q.block(0,y-.04,2.62,1.56,.12,.36,'Kreč')
natpis(q,0,y-.105,2.5,.24,'МУЗЕЈ','Slova')
zupci(q,y,a,hn+.02,hs-.02,8)
okulus(q,0,y,4.46,.29,'honey')
# Timber in the gable: barge boards, a collar with a king post, and struts.
g = y-.42
for s in (-1,1):
    q.tube((s*(a+.27),g,hn-.27*nagnut-.02),(0,g,hs-.01),.065,'Drvo',n=4)
    q.tube((s*.28,g,hs-.86),(s*.52,g,hs-.42),.032,'Drvo',n=4)
    q.tube((s*(a-.04),y-.02,hn-.52),(s*(a+.16),g,hn-.2),.04,'Drvo',n=4)
q.tube((-.98,g,hs-.74),(.98,g,hs-.74),.045,'Drvo',n=4)
q.vertical(0,g,hs-1.05,hs+.5,.04,'Drvo',.012,n=5)
# The lantern along the ridge.
q.block(0,3.6,hs-.08,.86,4.6,.7,'Drvo svetlo')
for s in (-1,1):
    low = [(-.56,1.16,hs+.22),(0,1.16,hs+.5),(-.56,6.04,hs+.22),(0,6.04,hs+.5)]
    daska(q,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],'Cink',.04)
q.face([(-.43,1.29,hs+.27),(.43,1.29,hs+.27),(0,1.29,hs+.48)],'Drvo svetlo')
polje(q,0,1.28,hs-.14,.6,.34,'honey')
# The aisles.
for s in (-1,1):
    q.block(s*(b-.14),-.04,1.1,.28,.12,2.2,'Cigla')
    for u in (2.55,3.36):
        lucni(q,s*u,0.,.52,.5,1.28,('cool','honey','curtain','cool')[int(2*(u > 3)+(s > 0))],dvojni=True)
    sims(q,0.,.34,b-a,.09,'Kamen beli',.08,s*(a+b)/2)
    sims(q,0.,2.02,b-a+.03,.09,'Cigla žuta',.09,s*(a+b)/2)
    zupci(q,0.,b-a,hb,ho,6,sides=(s,),at=s*a)
    okulus(q,s*2.48,0.,2.5,.14,'smoke',10)
f = Deo(q,0,L/2,0,pi/2)
for u in (-L/2+.15,-1.2,1.2,L/2-.15):
    f.block(u,-b-.045,1.1,.26,.13,2.2,'Cigla')
for i,c in enumerate((-2.42,0.,2.42)):
    for u in (-.4,.4):
        lucni(f,c+u,-b,.52,.48,1.25,dvojni=True)
    polygon(f,[(c-.92,hb-.1),(c+.92,hb-.1),(c,hb+.78)],-b-.03,.2,'Cigla')
    for s in (-1,1):
        low = [(c-1.02,-b-.16,hb-.18),(c,-b-.16,hb+.8),(c-1.02,-b-.02,hb-.18),(c,-b+1.62,hb+.8)]
        daska(f,low if s < 0 else [(2*c-low[j][0],*low[j][1:]) for j in (1,0,3,2)],'Crep stari',.05)
    okulus(f,c,-b-.03,hb+.22,.15,'honey' if i == 1 else 'smoke',10)
sims(f,-b,.34,L,.09,'Kamen beli',.08)
sims(f,-b,2.02,L+.04,.09,'Cigla žuta',.09)
sims(f,-a,hn-.08,L+.1,.1,'Cigla žuta',.08)
for i in range(8):
    polje(f,(i-3.5)*.88,-a-.012,ho+.16,.54,.36,'Cigla žuta')
    polje(f,(i-3.5)*.88,-a-.022,ho+.2,.44,.28,kocka.choice(('honey','cool','cool')))
for i in range(9):
    polje(f,(i-4)*.49-.1,-.442,hs-.08,.4,.26,kocka.choice(('Hala','cool','Krovno staklo')))
p.draw('Topolivnica',0,0,0)


def dimnjak(name, x, d, h, r, lean=0.):
    """A round brick chimney with yellow rings, iron hoops, a ladder and a corbelled crown."""
    b = city_parts()
    frieze(b,0,0,[(-.1,3.*r,3.*r),(.86,2.86*r,2.86*r),(.86,3.2*r,3.2*r),(.98,3.2*r,3.2*r),(.98,2.7*r,2.7*r),(1.14,2.1*r,2.1*r)],'Cigla stara')
    polje(b,0,-1.47*r,.05,.44*r,.5,'Gvožđe')
    n = round((h-1.7)/1.05)
    way = lambda z: r*(1-.4*((z-1.)/(h-1.))**.86)
    for i in range(n):
        z0, z1 = 1.+(h-1.6)*i/n, 1.+(h-1.6)*(i+1)/n
        lathe(b,0,0,[(z0,way(z0)),(z1-.12,way(z1-.12))],'Cigla',18,caps=False)
        lathe(b,0,0,[(z1-.12,way(z1-.12)+.02),(z1,way(z1)+.02)],'Cigla žuta',18)
    e = way(h-.6)
    lathe(b,0,0,[(h-.62,e),(h-.5,1.16*e),(h-.42,1.3*e),(h-.34,1.3*e),(h-.3,1.08*e),(h-.12,1.1*e),(h-.08,1.32*e),(h,1.28*e)],'Cigla tamna',18)
    lathe(b,0,0,[(h-.04,.86*e),(h+.006,.86*e)],'Gvožđe',18)
    for z in [1.7+1.55*i for i in range(int((h-2.6)/1.55)+1)]:
        lathe(b,0,0,[(z,way(z)+.012),(z+.05,way(z)+.012)],'Gvožđe',18)
    for i in range(int((h-2.)/.24)):
        z = 1.3+.24*i
        b.block(.35*way(z),-way(z)*.94-.03,z,.1,.07,.02,'Gvožđe')
    b.vs = [(u+lean*w,v,w) for u,v,w in b.vs]
    b.draw(name,x,d,0.,okret)


dimnjak('Veliki dimnjak',-5.3,8.4,8.4,.47,.021)
dimnjak('Mali dimnjak',*mreza(4.86,2.9),7.6,.4)


# --- Halls ------------------------------------------------------------------------------------------------------------
def sed(q, w, l, h, rise, n, zid='Cigla stara', krov='Crep'):
    """A hall with a saw-tooth roof. The glass looks north, to our right, the tiles catch the evening sun."""
    s = w/n
    q.block(0,0,h/2-.1,w,l,h+.2,zid)
    for i in range(n):
        a, b = -w/2+i*s, -w/2+(i+1)*s
        polygon(q,[(a,h),(b,h),(b,h+rise)],-l/2,.24,zid)
        daska(q,[(a+.02,-l/2+.12,h),(b,-l/2+.12,h+rise-.04),(a+.02,l/2+.05,h),(b,l/2+.05,h+rise-.04)],krov,.06)
        q.face([(b,-l/2+.24,h),(b,l/2,h),(b,l/2,h+rise),(b,-l/2+.24,h+rise)],'Krovno staklo')
        m = round(l/.62)
        for j in range(m):
            v = -l/2+.3+(l-.4)*(j+.5)/m
            if (j*3+i)%4 == 1:
                q.face([(b+.006,v-.24,h+.12),(b+.006,v+.24,h+.12),(b+.006,v+.24,h+rise-.08),(b+.006,v-.24,h+rise-.08)],'Hala')
            q.block(b+.012,v+.3,h+rise/2,.03,.04,rise,'joinery')
        q.block(b+.012,0,h+.08,.05,l-.1,.09,'Cink')
        q.block(b+.012,0,h+rise-.02,.07,l-.05,.06,'Cink')
        # Coping on the zigzag of the front.
        k = hypot(s,rise)
        q.add([(a-.03*rise/k*0,-l/2-.05,h+.0),(b,-l/2-.05,h+rise),(b,-l/2-.05,h+rise+.1),(a,-l/2-.05,h+.1),
               (a,-l/2+.27,h),(b,-l/2+.27,h+rise),(b,-l/2+.27,h+rise+.1),(a,-l/2+.27,h+.1)],
              ((0,1,2,3),(5,4,7,6),(3,2,6,7),(1,5,6,2),(4,0,3,7)),'Cigla žuta')
        okulus(q,b-.32*s,-l/2,h+.24*rise,.2 if s > 2 else .16,kocka.choice(('smoke','honey','cool')))
    for k,f,span,y in strane(q,w,l,(2,)):
        m = n if k == 0 else max(2,round(span/2.4))
        t = span/m
        for i in range(m):
            c = (i+.5-m/2)*t
            f.block(c-t/2,y-.045,h/2,.28,.13,h,zid)
            if k == 0 and i == m//2:
                luk(f,c,y-.014,0,1.36,1.86,'Cigla žuta',n=10)
                venac(f,c,y-.02,1.18,.6,.6,.12,('Cigla tamna','Cigla žuta'),9)
                luk(f,c,y-.028,0,1.2,1.78,'Vrata',n=10)
                polje(f,c+.004,y-.034,.02,.03,1.7,'Slova')
                continue
            for u in (-.26*t,.26*t):
                lucni(f,c+u,y,.5,min(.62,.3*t),1.3)
        f.block(span/2,y-.045,h/2,.28,.13,h,zid)
        sims(f,y,.3,span,.08,'Kamen',.08)
        sims(f,y,h-.12,span+.02,.1,'Cigla žuta',.08)


def hala(q, w, l, h, rise, *, zid='Cigla stara', krov='Crep stari', n=3, fenjer=True, stepenice=False, vrata=True, bocni=2.3):
    """A long hall with its gable to us, an arcade of tall windows and a glazed lantern along the ridge."""
    q.block(0,0,h/2-.1,w,l,h+.2,zid)
    if stepenice:
        # A stepped gable in front of the roof.
        m, a = 5, w/2+.08
        out = [(-a,h-.3)]
        for i in range(m):
            z = h+(rise+.1)*(i+.6)/m
            out += [(-a*(1-i/m),z),(-a*(1-(i+1)/m)-(.0 if i < m-1 else .0),z)] if i < m-1 else [(-a/m,z+.1)]
        pts = out+[(-u,z) for u,z in out[::-1]]
        polygon(q,pts[::-1],-l/2-.06,.26,zid)
        for (u,z),(v,t) in zip(pts,pts[1:]):
            if abs(z-t) < 1e-6:
                q.block((u+v)/2,-l/2+.07,z+.03,abs(v-u)+.07,.34,.07,'Kamen beli')
    else:
        polygon(q,[(-w/2,h),(w/2,h),(0,h+rise)],-l/2,.24,zid)
        zupci(q,-l/2,w/2,h+.02,h+rise-.02,max(5,round(w)))
    dvovodni(q,w,l,h,rise,krov,front=-.1 if stepenice else .16)
    okulus(q,0,-l/2-(.06 if stepenice else 0.),h+.36*rise,.28,'honey')
    if fenjer:
        g, c = l-2.2, .13*w
        q.block(0,.1,h+rise+.0,2*c,g,.62,'Drvo svetlo')
        for s in (-1,1):
            low = [(-c-.14,.1-g/2-.12,h+rise+.24),(0,.1-g/2-.12,h+rise+.52),(-c-.14,.1+g/2+.1,h+rise+.24),(0,.1+g/2+.1,h+rise+.52)]
            daska(q,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],krov,.05)
        q.face([(-c,.1-g/2-.004,h+rise+.28),(c,.1-g/2-.004,h+rise+.28),(0,.1-g/2-.004,h+rise+.5)],'Drvo svetlo')
        for k,f,span,y in strane(Deo(q,0,.1,0),2*c,g,(2,)):
            m = max(1,round(span/.56))
            for i in range(m):
                polje(f,(i+.5-m/2)*span/m,y-.012,h+rise+.02,span/m-.1,.24,kocka.choice(('Hala','cool','Krovno staklo')))
    for k,f,span,y in strane(q,w,l,(2,)):
        if k == 0 and stepenice:
            y -= .06
        m = n if k == 0 else max(2,round(span/bocni))
        t = span/m
        for i in range(m+1):
            f.block((i-m/2)*t*(1-.12/span),y-.045,h/2,.28,.13,h,zid)
        for i in range(m):
            c = (i+.5-m/2)*t
            if k == 0 and vrata and i == n//2:
                luk(f,c,y-.014,0,1.36,1.9,'Cigla žuta',n=10)
                venac(f,c,y-.02,1.22,.6,.6,.12,('Cigla tamna','Cigla žuta'),9)
                luk(f,c,y-.028,0,1.2,1.82,'Vrata',n=10)
                polje(f,c+.004,y-.034,.02,.03,1.74,'Slova')
            else:
                for u in ((-.24*t,.24*t) if t > 1.7 else (0.,)):
                    lucni(f,c+u,y,.5,min(.62,.3*t if t > 1.7 else .5*t),min(1.4,h-.95))
        sims(f,y,.3,span,.08,'Kamen',.08)
        sims(f,y,h-.1,span+.02,.1,'Cigla žuta',.08)


group('12  •  Hale')
p = city_parts()
sed(Deo(p,*mreza(-2.3,-25.4),0.,okret),13.4,11.4,2.2,.98,5)
p.draw('Hala sa šed krovom',0,0,0)
p = city_parts()
hala(Deo(p,*mreza(-16.3,-24.6),0.,okret),7.4,11.6,2.5,1.7,zid='Cigla',krov='Crep tamni')
p.draw('Kovačnica',0,0,0)
p = city_parts()
hala(Deo(p,*mreza(-16.4,-2.6),0.,okret),8.6,10.4,2.7,1.9,zid='Cigla svetla',krov='Crep stari')
p.draw('Mašinska radionica',0,0,0)
p = city_parts()
hala(Deo(p,*mreza(.5,-48.6),0.,okret),7.8,14.,2.,1.1,zid='Cigla',krov='Crep')
hala(Deo(p,*mreza(-8.2,-48.2),0.,okret),7.6,14.,2.,1.1,zid='Cigla stara',krov='Crep stari')
p.draw('Stovarišta',0,0,0)

# The head office: two storeys, paired windows, a timber bay and roofs in several parts.
p = city_parts()
q = Deo(p,*mreza(15.2,-43.4),0.,okret)
W, D, H = 11.2, 5.6, 2.6
q.block(0,0,H/2-.1,W,D,H+.2,'Cigla')
cetvorovodni(q,W,D,H,1.5,'Crep',o=.16)
for c,w,out,top in ((0.,2.7,.55,1.35),(-4.2,2.2,.36,1.),(4.2,2.2,.36,1.)):
    q.block(c,-D/2-out/2+.05,H/2-.1,w,out+.1,H+.2,'Cigla')
    r = Deo(q,c,-D/2-out+1.5,0)
    polygon(r,[(-w/2,H),(w/2,H),(0,H+top)],-1.5,.2,'Cigla')
    dvovodni(r,w,3.,H,top,'Crep',o=.14,front=.24)
    zupci(r,-1.5,w/2,H,H+top-.02,5)
    okulus(r,0,-1.5,H+.34*top,.2,'honey')
    for s in (-1,1):
        r.tube((s*(w/2+.12),-1.72,H-.1),(0,-1.72,H+top),.045,'Drvo',n=4)
    r.tube((-.3*w,-1.72,H+.4*top),(.3*w,-1.72,H+.4*top),.035,'Drvo',n=4)
    r.vertical(0,-1.72,H+.24*top,H+top+.3,.03,'Drvo',.01,n=5)
for k,f,span,y in strane(q,W,D,(2,)):
    m = 9 if k == 0 else 4
    for i in range(m):
        c = (i+.5-m/2)*span/m
        o = 0. if k else .55 if abs(c) < 1.35 else .36 if abs(abs(c)-4.2) < 1.1 else 0.
        for z,h in ((.4,.82),(1.56,.76)):
            if k == 0 and i == 4 and z < 1:
                luk(f,c,y-o-.014,0,.98,1.2,'Cigla žuta')
                luk(f,c,y-o-.022,0,.8,1.1,'Vrata')
                continue
            if k == 0 and i in (2,6) and z > 1:
                # Timber bays between the gables.
                c = 2.23*(1 if i > 4 else -1)
                f.block(c,y-.2,1.86,1.06,.42,.94,'Drvo svetlo')
                for z,h in ((1.4,.07),(2.3,.07)):
                    f.block(c,y-.21,z,1.14,.48,h,'Drvo')
                for u in (-.34,0.,.34):
                    polje(f,c+u,y-.418,1.56,.25,.62,'Drvo')
                    polje(f,c+u,y-.426,1.59,.19,.56,('honey','cool')[u == 0.])
                    polje(f,c+u+.004,y-.432,1.59,.016,.56,'joinery')
                for u in (-.42,.42):
                    f.tube((c+u,y-.02,1.),(c+u,y-.38,1.36),.035,'Drvo',n=4)
                daska(f,[(c-.64,y-.52,2.3),(c+.64,y-.52,2.3),(c-.64,y-.02,2.5),(c+.64,y-.02,2.5)],'Crep',.05)
                continue
            for u in (-.245,.245):
                lucni(f,c+u,y-o,z,.3,h)
    for z in (1.32,H-.08):
        sims(f,y,z,span+.02,.1,'Cigla žuta',.08)
        if k == 0:
            for c,w,o in ((0.,2.7,.55),(-4.2,2.2,.36),(4.2,2.2,.36)):
                sims(f,y-o,z,w+.04,.1,'Cigla žuta',.08,c)
for u,v in ((-3.,.4),(-1.4,.5),(1.6,.4),(3.2,.5)):
    q.block(u,v,H+1.45,.34,.26,.9,'Cigla stara')
    q.block(u,v,H+1.92,.42,.34,.07,'Kamen beli')
p.draw('Uprava arsenala',0,0,0)


# --- The old church and its garden ----------------------------------------------------------------------------------------
group('13  •  Stara crkva')
CRKVA = 8.55,-6.2,radians(23.)
p = city_parts()
q = Deo(p,*CRKVA[:2],0.,CRKVA[2],.95)
w, l, h = 2.3, 4.4, 1.9
q.block(0,0,h/2-.3,w,l,h+.6,'Kreč')
cetvorovodni(q,w,l,h,1.05,'Crep stari',o=.16,strm=.9)
lathe(q,0,-l/2,[(-.1,.82),(1.5,.82)],'Kreč',14)
lathe(q,0,-l/2,[(1.46,.96),(1.52,.96),(2.1,.05)],'Crep stari',14)
for a_ in (-.9,-.2,.5):
    r = Deo(q,0,-l/2,0,a_)
    luk(r,0,-.828,.62,.16,.56,'smoke',n=6)
for k,f,span,y in strane(q,w,l,(0,2),-.3):
    for i in range(4):
        c = (i-1.5)*1.02
        luk(f,c,y-.01,.18,.76,1.46,'Malter beli',n=8)
        luk(f,c,y-.02,.62,.24,.72,('curtain','smoke','amber','smoke')[i],n=6)
    sims(f,y,h-.06,span,.1,'Kamen beli',.08)
# The porch with the bell tower of 1907 stands at the west end, behind the nave.
q.block(0,l/2+.62,1.3,1.3,1.3,3.8,'Kreč')
for z in (2.2,3.2):
    frieze(q,0,l/2+.62,[(z-.04,1.42,1.42),(z+.04,1.42,1.42)],'Kamen beli')
for k in range(4):
    f = Deo(q,0,l/2+.62,0,k*pi/2)
    luk(f,0,-.66,2.4,.5,.68,'smoke',n=8)
    luk(f,0,-.66,1.,.3,.7,'smoke',n=8)
lathe(q,0,l/2+.62,[(3.2,.8),(3.3,.84),(3.52,.7),(3.8,.62),(4.05,.4),(4.2,.16),(4.32,.12)],'Kupola',12)
q.vertical(0,l/2+.62,4.3,4.86,.022,'Zlato',n=5)
q.block(0,l/2+.62,4.68,.24,.03,.035,'Zlato')
# A little timber belfry in the grass.
r = Deo(p,6.55,-7.3,0.,.2,.9)
for u in (-.4,.4):
    for v in (-.4,.4):
        r.tube((u,v,0),(.8*u,.8*v,1.7),.045,'Drvo',n=5)
r.block(0,0,1.02,.84,.84,.06,'Drvo')
cetvorovodni(r,.9,.9,1.7,.62,'Drvo',o=.16,sleme='Drvo')
lathe(r,0,0,[(1.2,.2),(1.28,.17),(1.45,.1),(1.52,.03)],'Bronza',10)
p.draw('Stara crkva',0,0,0)
# A low store of the arsenal under a broad roof, in a yard of its own behind the halls.
p = city_parts()
r = Deo(p,-11.6,9.9,0.,radians(12.))
r.block(0,0,.5,4.4,2.3,1.2,'Cigla stara')
cetvorovodni(r,4.4,2.3,1.1,.86,'Crep',o=.26)
for k,f,span,y in strane(r,4.4,2.3,(2,)):
    m = 6 if k == 0 else 3
    for i in range(m):
        c = (i+.5-m/2)*span/m
        if k == 0 and i == 3:
            polje(f,c,y-.012,0.,.44,.86,'Drvo')
            polje(f,c,y-.02,.04,.34,.76,'Drvo svetlo')
        else:
            polje(f,c,y-.012,.3,.36,.54,'Drvo')
            polje(f,c,y-.02,.34,.28,.46,('honey','cool','honey','cool')[i%4])
            polje(f,c+.004,y-.027,.34,.02,.46,'joinery')
for u in (-1.2,1.3):
    r.block(u,.2,1.86,.24,.24,.5,'Cigla tamna')
p.draw('Magacin',0,0,0)
p = city_parts()
ograda = [(-15.6,8.6),(-14.6,6.4),(-9.4,6.),(-6.4,6.6),(-5.9,9.6)]
for (x,d),(u,v) in zip(ograda,ograda[1:]):
    n, t = hypot(u-x,v-d), atan2(v-d,u-x)
    r = Deo(p,(x+u)/2,(d+v)/2,0.,t)
    r.block(0,0,.22,n+.1,.12,.5,'Cigla stara')
    frieze(r,0,0,[(.47,n+.14,.24),(.5,n+.14,.24),(.6,n+.14,.03)],'Crep')
p.draw('Zid dvorišta',0,0,0)


# --- Bridges ------------------------------------------------------------------------------------------------------------
group('14  •  Mostovi')
p = city_parts()
(x,d), t = MOST
q = Deo(p,x,d,0.,t)
for s in (-1,1):
    lice = [(-3.4,-1.2),(-2.7,-1.2)]+[(2.7*-cos(pi*k/12),-.95+.72*sin(pi*k/12)) for k in range(13)]+[(2.7,-1.2),(3.4,-1.2),(3.4,.03),(-3.4,.03)]
    ring = [(u,s*1.85,z) for u,z in lice]
    q.face(ring if s < 0 else ring[::-1],'Kamen beli')
    q.block(0,s*1.86,.07,6.9,.18,.09,'Kamen beli')
    for i in range(12):
        q.block((i-5.5)*.56,s*1.86,.26,.07,.08,.3,'Kamen beli')
    q.block(0,s*1.86,.43,6.9,.13,.07,'Kamen beli')
    for u in (-3.45,3.45):
        q.block(u,s*1.86,.28,.3,.3,.68,'Kamen beli')
for k in range(12):
    a_, b_ = pi*k/12, pi*(k+1)/12
    q.face([(-2.7*cos(a_),-1.85,-.95+.72*sin(a_)),(-2.7*cos(a_),1.85,-.95+.72*sin(a_)),(-2.7*cos(b_),1.85,-.95+.72*sin(b_)),(-2.7*cos(b_),-1.85,-.95+.72*sin(b_))],'Granit')
p.draw('Most',0,0,0)
p = city_parts()
PESACKI = (7.,10.4), atan2(.75,.66), 3.4
(x,d), t, K = PESACKI
q = Deo(p,x,d,0.,t)
luk_z = lambda u: .02+.62*(1-(u/K)**2)
way = [-K+2*K*i/14 for i in range(15)]
for u,v in zip(way,way[1:]):
    daska(q,[(u,-.5,luk_z(u)),(v,-.5,luk_z(v)),(u,.5,luk_z(u)),(v,.5,luk_z(v))],'Drvo svetlo',.05)
    for s in (-1,1):
        q.tube((u,s*.52,luk_z(u)-.02),(v,s*.52,luk_z(v)-.02),.06,'Kamen beli',n=6)
        for h in (.26,.46):
            q.tube((u,s*.5,luk_z(u)+h),(v,s*.5,luk_z(v)+h),.016,'joinery',n=4)
        q.vertical(u,s*.5,luk_z(u),luk_z(u)+.47,.016,'joinery',n=4)
for s in (-1,1):
    q.block(s*(K+.1),0,-.3,.5,1.3,.72,'Kamen')
p.draw('Pešački most',0,0,0)


# --- The town ------------------------------------------------------------------------------------------------------------
group('15  •  Varoš')
for x,d in ulica:
    if reka(x,d) > 3.:
        town.reserve(x,d,4.2,4.2,.4)


def gimnazija():
    """The Gymnasium of 1887: long, yellow, with a middle and two ends that stand forward."""
    b = city_parts()
    w, l, h = 6.4, 1.9, 2.15
    b.block(0,0,h/2-.3,w,l,h+.6,'Malter žuti')
    cetvorovodni(b,w,l,h,.7,'Crep stari',o=.1)
    for c,e in ((0.,1.7),(-2.6,1.2),(2.6,1.2)):
        b.block(c,-.12,h/2-.27,e,l+.02,h+.66,'Malter žuti')
        cetvorovodni(b,e,l+.02,h+.06,.86 if c == 0 else .72,'Crep stari',o=.1,x=c,y=-.12)
    polygon(b,[(-.6,h+.05),(.6,h+.05),(0,h+.5)],-l/2-.24,.14,'Malter krem')
    for i in range(13):
        c = (i-6)*.49
        y = -l/2-(.13 if abs(c) < .9 or abs(abs(c)-2.6) < .62 else 0.)
        for z,k in ((.26,.62),(1.2,.72)):
            if i == 6 and z < 1:
                luk(b,c,y-.012,0,.42,.92,'Drvo')
                continue
            polje(b,c,y-.012,z-.04,.33,k+.1,'Malter beli')
            luk(b,c,y-.02,z,.22,k,('cool','honey','cool','curtain','cool')[i%5],n=5)
    b.block(0,-l/2-.02,1.02,w+.04,.14,.07,'Malter beli')
    b.block(0,-l/2-.04,h-.03,w+.06,.2,.09,'Malter beli')
    return b


def konak(w=3., l=2.4, zid='Kreč', balkon=False):
    """A Balkan town house: a plain ground floor, a wider upper floor with a bay on brackets, and a broad hipped roof."""
    b = city_parts()
    b.block(0,.05,.3,w-.24,l-.2,1.3,zid)
    b.block(0,0,1.38,w,l,.92,zid)
    b.block(0,-l/2-.2,1.38,.4*w,.5,.92,zid)
    cetvorovodni(b,w,l,1.84,.78,'Crep',o=.36)
    cetvorovodni(b,.4*w,.8,1.82,.34,'Crep',o=.28,y=-l/2-.1)
    b.block(0,0,.93,w+.03,l+.03,.06,'Drvo')
    b.block(0,-l/2-.2,.93,.4*w+.03,.53,.06,'Drvo')
    for u in (-.16*w,.16*w):
        b.tube((u,-l/2-.02,.52),(u,-l/2-.42,.9),.035,'Drvo',n=4)
    n = 9
    for i in range(n):
        c = (i-4)*w/n
        y = -l/2-(.45 if abs(c) < .2*w else 0.)
        polje(b,c,y-.012,1.16,.24,.46,'Drvo')
        polje(b,c,y-.02,1.19,.17,.4,('honey','cool','cool')[i%3])
        if i in (1,2,6,7):
            polje(b,.94*c,-l/2+.138,.36,.2,.36,'Drvo')
            polje(b,.94*c,-l/2+.13,.39,.14,.3,'smoke')
    polje(b,0,-l/2+.138,0.,.44,.8,'Drvo')
    if balkon:
        for u in (-.17*w,-.06*w,.06*w,.17*w):
            b.vertical(u,-l/2-.5,.0,1.8,.03,'Drvo',n=4)
        b.block(0,-l/2-.5,1.12,.42*w,.04,.2,'Drvo svetlo')
    b.block(-.3*w,.2,2.6,.2,.2,.5,'Malter beli')
    b.block(.28*w,.3,2.55,.2,.2,.5,'Malter beli')
    return b


def saborna(h=4.4):
    """The cathedral: a cross plan, a dome on a tall drum and four little ones on the corners. Its choir looks at us."""
    b = city_parts()
    e = .33*h
    for w,l in ((.42*h,.98*h),(.86*h,.42*h)):
        b.block(0,0,e/2-.1,w,l,e+.2,'Malter krem')
        for k in range(4):
            f = Deo(b,0,0,0,k*pi/2)
        a_ = min(w,l)/2
        if l > w:
            for s in (-1,1):
                low = [(-a_-.05,-l/2-.05,e-.03),(0,-l/2-.05,e+.13*h),(-a_-.05,l/2+.05,e-.03),(0,l/2+.05,e+.13*h)]
                daska(b,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],'Kupola',.03)
            polygon(b,[(-a_,e),(a_,e),(0,e+.13*h)],-l/2,.1,'Malter krem')
        else:
            f = Deo(b,0,0,0,pi/2)
            for s in (-1,1):
                low = [(-a_-.05,-w/2-.05,e-.03),(0,-w/2-.05,e+.13*h),(-a_-.05,w/2+.05,e-.03),(0,w/2+.05,e+.13*h)]
                daska(f,low if s < 0 else [(-low[i][0],*low[i][1:]) for i in (1,0,3,2)],'Kupola',.03)
            for s in (-1,1):
                polygon(Deo(b,0,0,0,s*pi/2),[(-a_,e),(a_,e),(0,e+.13*h)],-w/2,.1,'Malter krem')
    lathe(b,0,-.49*h,[(-.1,.15*h),(.26*h,.15*h)],'Malter krem',12)
    lathe(b,0,-.49*h,[(.255*h,.17*h),(.27*h,.17*h),(.34*h,.01*h)],'Kupola',12)
    for i in (-1,1):
        for j in (-1,1):
            x, y = .29*h*i, .29*h*j
            b.block(x,y,.17*h,.2*h,.2*h,.36*h,'Malter krem')
            kube(b,x,y,.35*h,.085*h,.13*h)
    b.block(0,0,.42*h,.36*h,.36*h,.1*h,'Malter krem')
    kube(b,0,0,.47*h,.155*h,.2*h)
    for k in range(4):
        f, reach = Deo(b,0,0,0,k*pi/2), (.49 if k%2 == 0 else .43)*h
        for z,g in ((.07*h,.13*h),):
            for u in ((-.12*h,.12*h) if k == 0 else (-.1*h,0.,.1*h)):
                luk(f,u,-reach-.008,z,.055*h,g,'smoke',n=5)
        luk(f,0,-reach-.008,.36*h,.05*h,.07*h,'honey',n=5)
        f.block(0,-reach,.24*h,.42*h,.05,.016*h,'Malter beli')
    return b


def kube(b, x, y, z, r, tall):
    """An octagonal drum with windows, a dome and a cross."""
    lathe(b,x,y,[(z-.3*r,r*1.08),(z,r*1.08),(z,r),(z+tall,r),(z+tall,r*1.12),(z+tall+.08*r,r*1.12)],'Malter krem',8,pi/8)
    for k in range(8):
        luk(Deo(b,x,y,0,k*pi/4),0,-r*.932,z+.16*tall,.3*r,.68*tall,'smoke' if k%2 else 'amber',n=5)
    lathe(b,x,y,[(z+tall+.06*r,r*1.06)]+[(z+tall+1.06*r*sin(t),r*1.04*cos(t)) for t in (.3,.6,.9,1.2)]+[(z+tall+1.12*r,.05*r)],'Kupola',14)
    b.vertical(x,y,z+tall+1.08*r,z+tall+1.85*r,.045*r,'Zlato',n=4)
    b.block(x,y,z+tall+1.62*r,.4*r,.05*r,.06*r,'Zlato')


town.put(gimnazija(),*town.spot(13.2,.4675),-.12,name='Gimnazija',flood=.25,haze=.03,sink=.1)
town.put(konak(),*town.spot(8.9,.486),-.3,name='Amidžin konak',flood=.2,haze=.02,sink=.1)
town.put(konak(3.4,2.2,'Malter krem',True),*town.spot(17.6,.48),-.35,name='Konak kneza Mihaila',flood=.2,haze=.02,sink=.1)
town.put(saborna(4.7),*town.spot(5.9,.4715),radians(23.),name='Saborna crkva',flood=.35,haze=.04,sink=.1)
town.put(bd.skyscraper(4.6,1.7,1.,style='ribbon',tone='e9e3d8'),*town.spot(2.1,.455),-.42,name='Hotel',haze=.08)
town.put(bd.skyscraper(3.9,1.2,1.2,style='glass'),*town.spot(13.2,.453),-.3,name='Poslovna zgrada',haze=.1)


def kvart(x, d):
    """Old streets by the river, blocks of flats towards the edges of the town."""
    k = (.618*floor(x/3.1)+.414*floor(d/4.7)) % 1.
    u = abs(oko.see(x,d,0.)[0])
    if d < 36.:
        return 'quarter' if k < .55 else 'villas' if k < .88 else 'park'
    if u < 9.5:
        return 'quarter' if k < .42 else 'villas' if k < .82 else 'park'
    return 'estate' if k < .32 else 'quarter' if k < .6 else 'villas' if k < .85 else 'park'


town.fill(kvart,walls=('f3e6cd','ecc27d','efe3cf','d98f6c','e8b08f','dcd6c9','f2d08a','b9c8cc'),roofs=('b85a3e','a34c37','c46f4d','8f4f3f'),
          roof=('hip','gable','hip'),floors=(2,2,3,3),lamps=3,lit=.32,glow=1.2,slabs=(4,5,5,7),fit=True,where=lambda x,d: reka(x,d) > OBALA+2.)


# --- Šumarice, orchards and hills ----------------------------------------------------------------------------------------
group('16  •  Šumarice')
suma = bd.plain('Šumarice',1941,near=94.,far=105.,level=tlo(94.),top=.3955,turn=.5,shrink=.86,cell=(3.8,2.4),haze=(.27,.33),paint=86.,fill=False)
suma.storey = .19
b = city_parts()
polygon(b,[(0,0),(-.72,1.02),(-.42,1.2),(-.04,.36)][::-1],-.1,.18,'Kreč')
polygon(b,[(0,0),(.04,.36),(.39,1.15),(.78,.9)][::-1],-.02,.18,'Kreč')
x, d = suma.spot(-1.5,.4015)
suma.reserve(x,d-3.,4.2,6.4,0.)
suma.put(b,x,d,.1,name='Krilo',haze=.14,flood=.2)
b, r = city_parts(), Random(33)
for i in range(6):
    for j in range(4):
        b.block((i-2.5)*.23+.04*(j%2),(j-1.5)*.23,r.uniform(.12,.3),.195,.195,r.uniform(.3,.7),'Cigla svetla')
x, d = suma.spot(4.2,.4035)
suma.reserve(x,d-2.,3.4,4.4,0.)
suma.put(b,x,d,.3,name='Muzej 21. oktobar',haze=.32)
suma.fill(lambda x,d: 'copse' if (.618*floor(x/2.1)+.414*floor(d/1.7))%1. < .4 else 'field',paving='9ab062',crops=('9dba62','8fae58','a9c06e'),lamps=0,glow=0.)
polja = bd.plain('Voćnjaci',1132,near=105.,far=122.,level=suma.ground(0.,105.),top=.3845,turn=-.35,shrink=.7,cell=(4.8,2.8),haze=(.38,.45),paint=97.,fill=False)
polja.storey = .16
polja.fill(lambda x,d: 'copse' if (.618*floor(x/2.7)+.414*floor(d/2.3))%1. < .22 else 'field',paving='a4ab69',crops=('a8b766','cdbf74','94ad5c','d6c783','84a156','b9a95f'),lamps=0,glow=0.)
b, r = city_parts(), Random(8)
for i in range(64):
    # Farmhouses, haystacks and plum trees in rows on the slope.
    u, t = -22.+.7*i+r.uniform(-.3,.3), r.uniform(.3865,.3935)
    x, d = polja.spot(u,t)
    z = polja.ground(x,d)
    if i%5 == 0:
        q = Deo(b,x,d,z,r.uniform(-.5,.5))
        q.block(0,0,.1,.62,.4,.4,'Kreč')
        cetvorovodni(q,.62,.4,.3,.2,'Crep',o=.06)
    elif i%5 < 3:
        lathe(b,x,d,[(z-.05,.12),(z+.12,.16),(z+.3,.1),(z+.42,.02)],'e0bd68',7)
    else:
        for j in range(7):
            lathe(b,x+.26*(j-3),d+.02*j,[(z,.03),(z+.12,.1),(z+.24,.09),(z+.32,.02)],('5f7f45','6f8d4c')[j%2],5)
bd.put(b,'Salaši',0,0,0,0,haze=.38,paint=True)
bd.hills('Vujan i Kotlenik',[(-40,.5),(-24,.5),(-18,.75),(-13.4,.5),(-9.6,.25),(-6.4,.16),(-3,.24),(1,.3),(5.,.6),(9.,.54),(13.,.85),(18.,.7),(24,.9),(40,.8)],
         d=150.,foot=.3865,haze=.44,seed=8,detail=.7,woods=('4c6843','8f9a55'),lights=40)
bd.mountains('Suvobor i Maljen',[(-40,.8),(-26,1.05),(-21.,.9),(-16.,1.16),(-12.4,.86),(-9.,.56),(-6.6,.42),(-4.,.5),(0,.4),(40,.2)],d=178.,foot=.3875,haze=.68,sky=.2,rugged=.4,seed=41,treeline=1.2,detail=.7)
bd.mountains('Rudnik',[(-40,.1),(-9.,.12),(-6.8,.32),(-5.2,.66),(-3.8,1.),(-2.6,1.2),(-1.9,1.22),(-1.1,1.46),(-.3,1.6),(.7,1.5),(1.5,1.3),(2.3,1.33),(3.4,1.06),(4.4,.98),(5.6,.7),(7.2,.5),(10.,.3),(14.,.2),(40.,.1)],
             d=166.,foot=.3875,haze=.55,sky=.12,rugged=.42,seed=23,treeline=1.2)
bd.mountains('Venčac i Bukulja',[(-40,.1),(6.,.2),(9.4,.55),(11.6,.8),(13.6,.66),(16.4,1.),(19.4,.84),(23,.6),(40,.5)],d=184.,foot=.3875,haze=.7,sky=.2,rugged=.4,seed=17,treeline=1.2,detail=.7)
town.stats()


# --- The yard: rails, a turntable, wagons and the cannon --------------------------------------------------------------------
group('17  •  Dvorište arsenala')


def sine(p, line, z=.012, e=.17):
    for s in (-1,1):
        traka(p,line,s*e-.05,s*e+.05,z+.01,'Gvožđe')
        traka(p,line,s*e-.018,s*e+.018,z+.024,'Šina')


OKRETNICA = mreza(0,-5.3)
p = city_parts()
sine(p,[mreza(0,-.55),mreza(0,-4.4)])
sine(p,[mreza(-12.,-5.3),mreza(-6.,-5.3),mreza(-.9,-5.3)])
sine(p,[mreza(.9,-5.3),mreza(5.1,-5.3)])
sine(p,[mreza(-24.+3.64*i,-36.2) for i in range(9)])
lathe(p,*OKRETNICA,[(0,.98),(.026,.98)],'Kamen beli',24)
lathe(p,*OKRETNICA,[(.02,.88),(.04,.88)],'Čelik',24)
q = Deo(p,*OKRETNICA,.028,okret)
for t in (0,pi/2):
    r = Deo(q,0,0,0,t)
    for s in (-1,1):
        r.block(0,s*.17,.022+.004*(t > 0),1.7,.035,.02,'Šina')
p.draw('Koloseci',0,0,0)


def tocak(q, x, y, z, r, m='Drvo', n=14, paoci=6, t=.026):
    """A spoked wheel that rolls along u."""
    rim = [(x+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)]
    for a, b in zip(rim,rim[1:]+rim[:1]):
        q.tube(a,b,t,m,n=4)
    for i in range(paoci):
        a = pi*(2*i+1)/paoci
        q.tube((x,y,z),(x+r*cos(a),y,z+r*sin(a)),.6*t,m,n=4)
    q.tube((x,y-.05,z),(x,y+.05,z),2.2*t,'Gvožđe',n=8)


def kugla(q, x, y, z, r, m, n=8):
    lathe(q,x,y,[(z-r,.05*r)]+[(z+r*sin(t),r*cos(t)) for t in (-.9,-.3,.3,.9)]+[(z+r,.05*r)],m,n)


def vagon(q, tovar=0, l=2.1):
    """An old four-wheeled wagon with a plank deck."""
    q.block(0,0,.25,l,.56,.05,'Gvožđe')
    q.block(0,0,.3,l,.62,.05,'Drvo svetlo')
    for u in (-.3*l,.3*l):
        for v in (-.17,.17):
            q.tube((u,v-.02,.13),(u,v+.02,.13),.12,'Rđa',n=12)
        q.tube((u,-.17,.13),(u,.17,.13),.03,'Gvožđe',n=5)
    for s in (-1,1):
        for v in (-.16,.16):
            q.tube((s*l/2,v,.25),(s*(l/2+.1),v,.25),.035,'Gvožđe',n=6)
        for u in (-.42*l,0.,.42*l):
            q.block(u,s*.3,.4,.04,.03,.24,'Drvo')
    if tovar == 1:
        for i in range(4):
            q.block((i-1.5)*.46,0,.46,.4,.46,.28,('Drvo svetlo','Drvo')[i%2])
    elif tovar == 2:
        for v,z in ((-.17,.42),(.0,.42),(.17,.42),(-.09,.57),(.09,.57)):
            q.tube((-.46*l,v,z),(.46*l,v,z),.085,'Drvo svetlo',n=8)


p = city_parts()
vagon(Deo(p,*mreza(-3.4,-5.3),.036,okret),1)
vagon(Deo(p,*mreza(-1.2,-36.2),.036,okret),2)
vagon(Deo(p,*mreza(1.3,-36.2),.036,okret),1)
vagon(Deo(p,*mreza(-9.4,-36.2),.036,okret),2)
p.draw('Vagoni',0,0,0)

# The bronze cannon in front of the foundry.
TOP = mreza(2.75,-3.1)
p = city_parts()
q = Deo(p,*TOP,.012,okret)
q.block(0,0,.1,2.5,1.5,.24,'Kamen')
q.block(0,0,.3,2.2,1.2,.2,'Kamen beli')
for i,(u,v) in enumerate(((-.12,-.12),(.12,-.12),(-.12,.12),(.12,.12),(0,0))):
    kugla(q,.82+u*.9,-.32+v*.9,.4+.09+(.14 if i == 4 else 0.),.1,'Gvožđe')
q = Deo(q,-.12,0,.4,pi+.24)
for s in (-1,1):
    polygon(q,[(-1.,.03),(-.8,.0),(.3,.4),(.34,.56),(.02,.6),(-.2,.46)],s*.17-.03,.06,'Drvo')
    tocak(q,.08,s*.29,.36,.36)
q.tube((.08,-.34,.36),(.08,.34,.36),.035,'Gvožđe',n=6)
q.block(-.72,0,.12,.12,.36,.08,'Drvo')
osa = lambda t: (-.5+t*cos(.13),0.,.62+t*sin(.13))
for (a,r0),(b,r1) in zip(((-.12,.03),(-.06,.07),(0,.15),(.06,.17),(.1,.155),(.5,.142),(.52,.156),(.58,.156),(.6,.134),(1.34,.1),(1.36,.128),(1.44,.128)),
                         ((-.06,.07),(0,.15),(.06,.17),(.1,.155),(.5,.142),(.52,.156),(.58,.156),(.6,.134),(1.34,.1),(1.36,.128),(1.44,.128),(1.46,.1))):
    q.tube(osa(a),osa(b),r0,'Bronza',r1,n=14)
q.tube(osa(1.455),osa(1.466),.062,'Slova',n=10)
for s in (-1,1):
    q.tube((osa(.62)[0],s*.12,osa(.62)[2]),(osa(.62)[0],s*.24,osa(.62)[2]),.045,'Bronza',n=8)
p.draw('Bronzani top',0,0,0)


# --- The market -----------------------------------------------------------------------------------------------------------
group('18  •  Pijaca')
PAPRIKA, SLJIVE, LUBENICE = ('cf3a26','d9502f','b92f22','e0782c'), ('4b3a6c','5e4680','3f3158','4b3a6c'), ('4f7f3a','e9b94c','6b963f','e6cf62')
ROBA = (PAPRIKA,SLJIVE,LUBENICE,('b8344a','a6c06a','efa362','d9c05a'),PAPRIKA)


def tezga(p, x, d, turn, m, roba, l=1.24):
    """A stall under a striped awning with two rows of heaped crates."""
    q = Deo(p,x,d,.014,turn)
    for u in (-.46*l,.46*l):
        for v in (-.4,.4):
            q.vertical(u,v,0,.64,.016,'Drvo svetlo',n=4)
    n = 8
    for i in range(n):
        a, b = (i/n-.5)*1.12*l, ((i+1)/n-.5)*1.12*l
        c = m if i%2 == 0 else 'Platno belo'
        q.face([(a,-.54,.6),(b,-.54,.6),(b,0.,.85),(a,0.,.85)],c)
        q.face([(a,0.,.85),(b,0.,.85),(b,.54,.6),(a,.54,.6)],c)
        q.face([(a,-.543,.5),(b,-.543,.5),(b,-.543,.6),(a,-.543,.6)],c)
    q.face([(-.56*l,.54,.6),(-.56*l,-.54,.6),(-.56*l,0.,.85)],'Platno belo')
    q.face([(.56*l,-.54,.6),(.56*l,.54,.6),(.56*l,0.,.85)],'Platno belo')
    q.block(0,-.2,.2,.96*l,.66,.03,'Drvo svetlo')
    q.face([(-.48*l,-.535,0.),(.48*l,-.535,0.),(.48*l,-.535,.19),(-.48*l,-.535,.19)],'Platno belo')
    for i in range(5):
        for j in range(2):
            u, v, t = (i-2)*.19*l, -.38+.27*j, kocka.choice(roba)
            q.block(u,v,.235,.17*l,.23,.05,'Drvo svetlo')
            rings(q,[[(u+s*a,v+k*b,z) for s,k in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((.077*l,.1,.255),(.06*l,.08,.32),(.025*l,.03,.35))],t)
    if roba is PAPRIKA:
        for u in (-.44,-.3,.3,.44):
            q.tube((u*l,-.5,.58),(u*l,-.5,.3),.034,'c0301f',.018,n=5)
    elif roba is LUBENICE:
        for i in range(7):
            kugla(q,(i-3)*.15*l,-.66-.07*(i%2),.08,.08,('4f7f3a','6b963f','e9b94c')[i%3],7)


p = city_parts()
u0, u1, v0, v1 = PIJACA
for j in range(4):
    v = v0+1.5+4.05*j
    for i in range(6):
        for k in (0,1):
            u = u0+1.05+1.32*i
            if u > u1-.5 or kocka.random() < .06:
                continue
            x, d = mreza(u,v+1.12*k)
            tezga(p,x,d,okret+pi*k+kocka.uniform(-.03,.03),('Platno crveno','Platno zeleno','Platno žuto','Platno plavo','Platno crveno')[(i+2*j+k)%5],ROBA[(i*2+j+k)%5])
p.draw('Pijaca',0,0,0)
# The gate of the market.
p = city_parts()
q = Deo(p,*mreza(11.5,v0-.35),.014,okret)
for u in (-1.75,1.75):
    q.block(u,0,.14,.36,.36,.3,'Kamen')
    q.block(u,0,1.,.17,.17,1.7,'Drvo')
    q.tube((u,0,1.35),(.62*u,0,1.72),.045,'Drvo',n=4)
q.block(0,0,1.76,3.9,.18,.13,'Drvo')
q.block(0,0,2.16,3.1,.1,.68,'Kreč')
for s in (-1,1):
    low = [(-2.05,-.3,2.48),(2.05,-.3,2.48),(-2.05,0.,2.74),(2.05,0.,2.74)]
    daska(Deo(q,0,0,0,0. if s < 0 else pi),low,'Crep',.05)
natpis(q,0,-.054,1.92,.32,'ПИЈАЦА','b23a2a',.18,.32)
p.draw('Kapija pijace',0,0,0)


# --- Vehicles ----------------------------------------------------------------------------------------------------------------
group('19  •  Vozila')


def fica(name, x, d, z, turn, boja, l=.92):
    """A small round car of the sixties: short bonnet, engine in the back, big wheel arches. No lettering."""
    b, k = city_parts(), l/3.3
    oval = [(cos(t),sin(t)) for t in (pi*(i+.5)/8 for i in range(16))]

    def ljuska(rows, m):
        rings(b,[[(k*(u+a*copysign(abs(c)**.55,c)),k*w*copysign(abs(s)**.5,s),k*h) for c,s in oval] for u,a,w,h in rows],m)
    ljuska([(0,1.46,.58,.24),(0,1.6,.67,.42),(0,1.63,.7,.62),(-.02,1.56,.69,.8),(-.05,1.36,.64,.9),(-.08,1.1,.56,.95)],boja)
    ljuska([(-.14,1.04,.61,.86),(-.2,.76,.53,1.27)],'cool')
    ljuska([(-.2,.8,.55,1.24),(-.21,.7,.5,1.34),(-.22,.42,.32,1.41)],boja)
    for s in (-1,1):
        for u,v in ((.86,.61),(-1.16,.6),(-.02,.6)):
            b.tube((k*u,k*s*v,k*.86),(k*(-.2+.72*(u+.2)),k*s*.5,k*1.28),.045*k,boja,n=4)
        for u in (-1.,1.02):
            b.tube((k*u,k*s*.52,k*.28),(k*u,k*s*.7,k*.28),.28*k,'iron',n=10)
            b.tube((k*u,k*s*.69,k*.28),(k*u,k*s*.715,k*.28),.16*k,'joinery',n=8)
        b.tube((k*1.42,k*s*.46,k*.66),(k*1.6,k*s*.46,k*.66),.12*k,'opal',n=8)
        b.block(-k*1.58,k*s*.5,k*.62,.06*k,.12*k,.14*k,'Stop svetlo')
        b.block(s*k*1.62,0,k*.36,.07*k,1.24*k,.09*k,'zinc')
    b.draw(name,x,d,z,turn)


def autobus(name, x, d, z, turn, boja, l=3.3):
    b = city_parts()
    w = .62
    b.block(0,0,.13,l-.1,w-.04,.1,'Gvožđe')
    b.block(0,0,.27,l,w,.22,boja)
    b.block(0,0,.5,l-.03,w-.03,.26,'cool')
    b.block(0,0,.4,l+.006,w+.006,.05,'Platno belo')
    b.block(0,0,.67,l,w,.1,'Platno belo')
    b.block(-.1,0,.745,.6*l,.36,.05,'Malter sivi')
    for i in range(9):
        b.block((i-4)*l/8.4+.035,0,.52,.035,w+.004,.24,'Platno belo')
    for s in (-1,1):
        for i in range(4):
            polje(Deo(b,0,0,0,0 if s < 0 else pi),(i-1.5)*.62+.1,-w/2+.008,.42,.26,.18,'honey')
        for u in (-.3*l,.32*l):
            b.tube((u,s*.2,.11),(u,s*(w/2+.006),.11),.11,'iron',n=12)
        b.block(l/2+.004,s*.2,.24,.02,.09,.06,'opal')
        b.block(-l/2-.004,s*.22,.28,.02,.06,.08,'Stop svetlo')
    b.draw(name,x,d,z,turn)


def na_ulici(i, s):
    """Position and bearing in a lane of the street, at its point number i. s is 1 on the way to the bridge."""
    (a,b), (c,e) = ulica[i], ulica[i+1]
    t = atan2(e-b,c-a)
    return a+s*.57*sin(t), b-s*.57*cos(t), t+(0. if s > 0 else pi)


def tacka(v):
    """The point of the street that lies nearest to v on the grid of the arsenal."""
    x, d = mreza(6.9,v)
    return min(range(len(ulica)-1),key=lambda i: hypot(ulica[i][0]-x,ulica[i][1]-d))


boje = ('d9d2c0','c8402f','3f6f9e','e8c45a','7fa38a','f3efe4','b5543c','8fb0c0','d98a3c')
krivina = next(i for i,(x,d) in enumerate(ulica) if x > 4. and d > -5.5)
for i,(k,s) in enumerate(((tacka(-13.5),1),(tacka(-24.),-1),(tacka(-29.4),1),(tacka(-41.),-1),(tacka(-46.4),1),(tacka(-55.),-1),
                          (krivina,-1),(krivina+7,1),(krivina+14,-1),(krivina+22,1),(krivina+29,-1),(krivina+36,1))):
    x, d, t = na_ulici(k,s)
    fica(f'Fića {i+1}',x,d,.036,t,boje[i%9])
x, d, t = na_ulici(tacka(-18.4),-1)
autobus('Gradski autobus',x,d,.036,t,'Platno crveno')
for i,(u,v,t) in enumerate(((19.6,-32.3,0.),(24.4,-33.4,pi),(28.6,-32.3,0.),(20.6,-39.5,pi/2),(20.6,-41.2,pi/2),(20.6,-44.6,pi/2),(4.6,-39.2,pi/2),
                             (12.4,-29.4,pi/2),(13.5,-29.4,-pi/2),(14.6,-29.4,pi/2),(15.7,-29.4,pi/2),(16.8,-29.4,-pi/2))):
    fica(f'Fića • parking {i+1}',*mreza(u,v),.02,okret+t,boje[(2*i+1)%9])


p = city_parts()
q = Deo(p,*mreza(10.6,-30.),.02,okret+.06)
# A tractor with a load of water melons.
q.block(.1,0,.3,.62,.2,.2,'c8402f')
q.block(-.28,0,.34,.3,.3,.26,'c8402f')
q.block(-.3,0,.66,.42,.4,.04,'c8402f')
for u in (-.46,-.13):
    for v in (-.17,.17):
        q.vertical(u,v,.44,.65,.012,'Gvožđe',n=4)
q.vertical(.24,.05,.4,.66,.018,'Gvožđe',n=5)
for s in (-1,1):
    q.tube((-.3,s*.16,.2),(-.3,s*.27,.2),.2,'iron',n=14)
    q.tube((-.3,s*.265,.2),(-.3,s*.28,.2),.1,'e8c45a',n=10)
    q.tube((.32,s*.15,.12),(.32,s*.22,.12),.12,'iron',n=12)
    for u in (-1.75,-1.05):
        q.tube((u,s*.24,.13),(u,s*.31,.13),.13,'iron',n=12)
q.block(-1.4,0,.26,1.3,.62,.06,'Drvo svetlo')
for s in (-1,1):
    q.block(-1.4,s*.3,.36,1.3,.03,.2,'4d7ba3')
    q.block(-1.4+s*.64,0,.36,.03,.62,.2,'4d7ba3')
q.tube((-.76,0,.24),(-.42,0,.24),.02,'Gvožđe',n=4)
for i in range(7):
    for j in range(3):
        kugla(q,-1.96+.185*i,-.19+.19*j,.37+.05*((i+j)%2),.1,('4f7f3a','5d8c40','436f33')[(i+2*j)%3],7)
for i in range(6):
    kugla(q,-1.84+.18*i,-.08+.16*(i%2),.53,.095,('5d8c40','4f7f3a')[i%2],7)
p.draw('Traktor sa lubenicama',0,0,0)
p = city_parts()
for u in (11.85,12.95,14.05,15.15,16.25,17.35):
    Deo(p,*mreza(u,-29.4),.02,okret).block(0,0,.002,.05,1.7,.008,'Malter beli')
for i,((a,b),(c,e)) in enumerate(zip(ulica,ulica[1:])):
    if i%2 == 0 and not tacka(-13.) < i < krivina-6:
        Deo(p,(a+c)/2,(b+e)/2,.036,atan2(e-b,c-a)).block(0,0,.003,.62*hypot(c-a,e-b),.06,.008,'Malter beli')
for v in (-27.6,-11.2):
    # Zebra crossings towards the market and the foundry.
    x, d = mreza(6.9,v)
    for j in range(7):
        Deo(p,x,d,.036,okret).block((j-3)*.32,0,.004,.17,1.1,.01,'Malter beli')
p.draw('Oznake na putu',0,0,0)


# --- Houses at the lower right -----------------------------------------------------------------------------------------------
group('20  •  Kuće')


def prozor(f, u, y, z, w, h, kapci=None, detail=2):
    polje(f,u,y-.012,z-.03,w+.08,h+.07,'Malter beli')
    polje(f,u,y-.022,z,w,h,kocka.choice(stakla))
    if detail > 1:
        polje(f,u+.005,y-.029,z,.018,h,'joinery')
        polje(f,u,y-.031,z+.62*h,w,.016,'joinery')
        f.block(u,y-.03,z-.035,w+.14,.07,.03,'Kamen beli')
    for s in (-1,1) if kapci else ():
        polje(f,u+s*(.66*w+.04),y-.018,z-.01,.34*w,h+.02,kapci)


def kuca(p, x, d, w, l, n, turn, zid, krov='Crep', kapci=None, trem=False):
    """A house with a hipped roof of clay tiles: plinth, windows with shutters, chimneys and sometimes a porch."""
    q, s = Deo(p,x,d,0.,turn), .58
    h = .2+n*s+.06
    q.block(0,0,h/2-.1,w,l,h+.2,zid)
    q.block(0,0,.06,w+.07,l+.07,.26,'Kamen')
    rise = .34*min(w,l)
    cetvorovodni(q,w,l,h,rise,krov,o=.2)
    for k,f,span,y in strane(q,w,l):
        m = max(2,round(span/.72))
        for j in range(n):
            for i in range(m):
                c, z = (i+.5-m/2)*span/m, .2+j*s
                if j == 0 and k == 0 and i == m//2:
                    polje(f,c,y-.045,.1,.36,.62,'Malter beli')
                    polje(f,c,y-.055,.1,.28,.55,('Drvo','Vrata')[i%2])
                    if trem:
                        daska(f,[(c-.46,y-.62,.68),(c+.46,y-.62,.68),(c-.46,y-.02,.86),(c+.46,y-.02,.86)],krov,.05)
                        for e in (-.38,.38):
                            f.vertical(c+e,y-.54,0.,.7,.03,'Drvo svetlo',n=5)
                        f.block(c,y-.3,.05,.9,.62,.12,'Kamen')
                else:
                    prozor(f,c,y,z+.15,.24,.32,kapci)
        if n > 1:
            sims(f,y,.2+s-.03,span+.02,.05,'Malter beli',.04)
        sims(f,y,h-.05,span+.03,.08,'Malter beli',.07)
    for c in (-.24*w,.2*w)[:1+(w > 2.6)]:
        q.block(c,.12*l,h+.8*rise+.12,.2,.2,.56,'Cigla stara')
        q.block(c,.12*l,h+.8*rise+.42,.27,.27,.05,'Kamen')


def ograda_vrta(p, points, m='Živica', h=.34, w=.22):
    for (x,d),(u,v) in zip(points,points[1:]):
        n = hypot(u-x,v-d)
        Deo(p,(x+u)/2,(d+v)/2,0.,atan2(v-d,u-x)).block(0,0,h/2,n+w,w,h,m)


kuce = []
p = city_parts()
for i,(u,v,w,l,n,t) in enumerate(((25.2,-28.4,2.9,2.3,2,.06),(29.4,-28.,2.5,2.6,1,-.05),(25.4,-37.6,2.7,2.4,2,.0),(29.6,-37.2,3.,2.4,1,.08),
                                  (25.2,-44.6,2.6,2.8,2,-.06),(29.4,-44.4,2.6,2.3,2,.05),(25.4,-51.4,2.9,2.4,1,.05),(29.8,-51.2,2.7,2.5,2,-.04),
                                  (20.6,-55.4,2.8,2.5,2,.0),(15.6,-56.4,2.7,2.4,1,.05),(11.2,-57.,2.6,2.6,2,-.05),(25.,-58.,2.8,2.4,2,.04),(18.2,-61.8,2.8,2.4,2,.05),(12.6,-62.6,2.8,2.4,2,-.04))):
    x, d = mreza(u,v)
    kuce.append((x,d,w,l,okret+t))
    kuca(p,x,d,w,l,n,okret+t,('Malter krem','Malter roza','Malter plavi','Malter beli','Malter oker','Malter žuti','Malter zeleni')[i%7],
         ('Crep','Crep svetli','Crep stari','Crep')[i%4],(None,'Vrata','Drvo',None,'Drvo svetlo')[i%5],i%3 == 0)
p.draw('Kuće u baštama',0,0,0)


# --- Trees --------------------------------------------------------------------------------------------------------------------
group('21  •  Drveće')
crowns = Batch([foliage('Lišće '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','8aa84f','b0bf62','4a7048')])
twigs, wood = city_parts(), Random(1887)
lipa, kesten, hrast, voćka, vrbak = (1,2,3,4), (1,10,2,3), (9,1,10,6), (10,3,11,4), (5,6,7,11,12)


def grancica(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top."""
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


def drvo(x, d, h, spread=1., shade=lipa, sprigs=18, n=9, leaf=1., z=None):
    z = tlo(d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        grancica(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def vrba(x, d, h, zavesa=190, z=None):
    """A weeping willow: a few great boughs, each with a curtain of strands of uneven length."""
    z = tlo(d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    a0 = wood.uniform(0,6.)
    twigs.tube((x,d,z-.1),(x,d,z+.46*h),.036*h,'Bark',.024*h,7)
    grane = [(0.,0.,.96,.19)]+[(wood.uniform(.2,.29)*cos(a0+2*pi*j/7),wood.uniform(.2,.29)*sin(a0+2*pi*j/7),wood.uniform(.72,.92),wood.uniform(.12,.17)) for j in range(7)]
    for u,v,vrh,r in grane:
        c = x+u*h, d+v*h, z+(vrh-.07)*h
        twigs.tube((x,d,z+.44*h),c,.014*h,'Bark',.005*h,4)
        for j in range(4):
            a = 2.4*j+a0
            grancica(xyz(c[0]+.45*r*h*cos(a)*(j > 0),c[1]+.45*r*h*sin(a)*(j > 0),c[2]+(.0 if j else .03)*h),.8*r*h,.07*h,vrbak,8,.5)
    for j in range(zavesa):
        u, v, vrh, r = grane[j%8]
        a, w = 2.4*j+wood.uniform(-.3,.3), r*(.35+.65*sqrt(wood.random()))
        q = xyz(x+(u+w*cos(a))*h,d+(v+w*sin(a))*h,z+(vrh-.05-1.9*w*w/r*.35)*h)
        low = wood.uniform(.05,.2) if hypot(u+w*cos(a),v+w*sin(a)) > .22 else wood.uniform(.25,.5)
        low += .1*sin(3.*a0+5.*atan2(v+w*sin(a),u+w*cos(a)))     # gaps between the curtains
        out, side, ton = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), wood.choice(vrbak)
        for i in range(max(3,round((vrh-.06-low)/.08))):
            e = q-up*.08*h+out*(.008 if i < 3 else -.002)*h+side*wood.uniform(-.01,.01)*h
            s = 1 if (i+j)%2 else -1
            m = q.lerp(e,.5)+side*s*.016*h
            crowns.face([q,m-side*.01*h,e+side*s*.012*h,m+side*.01*h],ton if i%3 else wood.choice(vrbak))
            q = e
    span.finish()


def red():
    """Close one row of trees."""
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .3


sadnja, stabla = Random(1927), []
for u,v,w,l in ((0,3.6,9.2,8.8),(4.86,2.9,1.8,1.8),(-.2,-5.,10.8,10.6),(-2.3,-25.4,14.2,12.6),(-16.3,-24.6,8.,12.6),(-16.4,-2.6,9.2,11.4),(.5,-48.6,8.4,14.8),
                (-8.2,-48.2,8.2,14.8),(15.2,-43.4,12.2,8.),(13.15,-17.8,8.2,17.4),(21.4,-32.9,25.,3.8)):
    plots.reserve(*mreza(u,v),w,l,okret,fixed=True)
plots.reserve(-5.3,8.4,2.,2.,okret,fixed=True)
plots.reserve(CRKVA[0]-.3,CRKVA[1]+.7,3.4,7.4,CRKVA[2],fixed=True)
plots.reserve(-11.6,9.9,5.2,3.2,.21,fixed=True)
for x,d,w,l,t in kuce:
    plots.reserve(x,d,w+.7,l+.7,t,fixed=True)
for x,d in ulica:
    plots.reserve(x,d,3.9,2.2,.8,fixed=True)
for x,d in staza:
    plots.reserve(x,d,1.4,1.4,fixed=True)


def posadi(x, d, h, kind=lipa, spread=1.05, size=1.3, uvek=False):
    """Plant a tree where there is room, away from the water."""
    if uvek or (plots.fits(x,d,size,size) and not -4.1 < reka(x,d) < 4.3):
        plots.reserve(x,d,size,size,fixed=True)
        stabla.append((d,x,h,kind,spread))


for u,v,h in ((-6.5,-9.4,2.1),(-9.6,-9.2,2.3),(-6.5,-3.3,2.),(-9.1,-3.6,2.2),(-7.,-.4,2.1),(-9.9,-.6,2.3),          # the lawn beside the forecourt
              (9.05,-7.,2.),(9.05,-11.6,2.1),(9.05,-16.6,2.),(9.05,-21.4,1.9),                                       # the street, on the side of the market
              (9.2,-53.4,2.2),(9.3,-59.,2.3),(9.6,-50.,1.7),(21.2,-49.4,2.),(14.2,-52.6,1.9),(17.8,-52.2,2.1),
              (18.4,-11.6,2.3),(18.8,-15.6,2.1),(18.5,-19.8,2.4),(18.9,-24.2,2.2),(21.9,-17.4,2.5),(22.4,-22.4,2.2),(25.4,-23.8,2.4),(21.6,-27.6,2.),
              (-11.,-13.4,2.3),(-14.6,-13.2,2.4),(-18.4,-13.6,2.3),(-22.,-13.2,2.5),(-10.9,-22.,1.9),(-10.9,-27.6,2.),(-13.6,-34.,2.),(-18.8,-34.4,2.2)):
    stabla.append((mreza(u,v)[1],mreza(u,v)[0],h,(lipa,lipa,kesten)[int(7*u+v)%3],1.05))
for x,d,h,kind in ((-7.4,13.1,2.4,kesten),(-6.9,10.4,2.1,lipa),(-9.7,13.4,2.3,lipa),(12.1,-7.6,2.3,kesten),(12.6,-4.3,2.,lipa),(15.,-10.4,2.2,lipa),
                   (-14.8,12.6,2.5,kesten),(-13.,14.9,2.4,lipa),(-5.,13.2,2.3,lipa),(-3.7,11.9,2.1,kesten),(-9.3,17.2,2.3,lipa),(-16.6,8.6,2.3,lipa),(-9.,8.1,1.5,voćka),
                   (-14.4,9.,1.7,voćka)):
    stabla.append((d,x,h,kind,1.05))
for i in range(46):
    # A loose row on the promenade of the town, and the lawn on our side further left.
    x = -30.+1.06*i
    if i%3 == 0 and not 8.4 < x < 10.4 and not 13. < x < 17.4:
        (a,b) = min(pomak(tok,-OBALA-1.85),key=lambda q: abs(q[0]-x))
        stabla.append((b,a,sadnja.uniform(1.5,2.),lipa,1.))
for _ in range(70):
    x, d = sadnja.uniform(-31.,-12.), sadnja.uniform(5.,26.)
    posadi(x,d,sadnja.uniform(1.8,2.6),sadnja.choice((lipa,kesten,hrast)),1.08,1.9)
for _ in range(260):
    u, v = sadnja.uniform(19.,35.), sadnja.uniform(-65.,-25.5)
    x, d = mreza(u,v)
    posadi(x,d,sadnja.uniform(1.2,2.),sadnja.choice((voćka,voćka,lipa,kesten)),1.12,1.35)
vrbe = [(6.1,15.,2.5),(3.1,16.9,2.7),(12.2,9.9,2.6),(16.4,2.6,2.7),(18.9,-4.6,2.5),(14.2,-13.2,2.4),(17.9,-22.4,2.6),(-12.6,17.6,2.6),(-19.,20.6,2.7),(-26.,24.2,2.7)]
stabla += [(d,x,h,'vrba',1.) for x,d,h in vrbe]
redovi = [21.,15.6,11.4,6.6,1.6,-3.,-7.4,-12.4,-17.,-22.,-28.,-36.,-46.]
for d,x,h,kind,spread in sorted(stabla,key=lambda t: -t[0]):
    while redovi and d < redovi[0]:
        if crowns.vs:
            red()
        redovi.pop(0)
    if kind == 'vrba':
        vrba(x,d,h)
    else:
        drvo(x,d,h,spread,kind,20 if h > 2.1 else 15,9 if h > 2.1 else 8)
red()


# --- Flower beds, benches, fences --------------------------------------------------------------------------------------------
cvece = Batch([foliage('Cvet '+h,h) for h in ('d8432f','f0b83c','f6efe0','c84f86','6f9641','4b6f45')])
p = city_parts()


def leja(x, d, w, l, turn=0., shades=(0,0,2), n=70, h=.14):
    """A bed of low flowers in a stone edge."""
    q = Deo(p,x,d,.012,turn)
    q.block(0,0,.03,w,l,.1,'Kamen beli')
    q.block(0,0,.06,w-.1,l-.1,.09,'Živica')
    for _ in range(n):
        a, b, c = q.point(sadnja.uniform(-.46,.46)*(w-.12),sadnja.uniform(-.46,.46)*(l-.12),.09)
        k, t = sadnja.uniform(.7,1.2)*h, sadnja.uniform(0,pi)
        o, e, g = xyz(a,b,c), xyz(cos(t),sin(t),0)*.045, xyz(sin(t),-cos(t),0)
        cvece.face([o-e*.4,o+e*.4,o+e+up*k,o-e+up*k],5)
        cvece.face([o+up*k*.72-e*1.3,o+up*k*.8+g*.06,o+up*k*.86+e*1.3,o+up*k*1.1-g*.05],sadnja.choice(shades))


def klupa(x, d, turn):
    q = Deo(p,x,d,.012,turn)
    q.block(0,0,.13,.6,.17,.035,'Drvo')
    q.block(0,.09,.23,.6,.035,.13,'Drvo')
    for s in (-1,1):
        q.block(s*.23,0,.06,.04,.16,.13,'Gvožđe')


for u,v,w,l,shades in ((-3.1,-1.3,1.7,.6,(0,0,1)),(2.9,-1.2,1.5,.5,(1,1,2)),(-5.,-7.7,.7,2.,(0,2,0)),(12.6,-48.4,2.6,.6,(0,1,0)),(17.8,-48.4,2.6,.6,(3,2,3))):
    leja(*mreza(u,v),w,l,okret,shades)
for u,v,t in ((-4.4,-3.,-pi/2),(-4.4,-4.1,-pi/2),(-2.2,-8.6,0.),(2.6,-8.4,0.),(18.,-13.6,pi/2),(18.,-17.7,pi/2)):
    klupa(*mreza(u,v),okret+t)
for v in (-61.,-47.6,-41.,-34.8,-25.4):
    ograda_vrta(p,[mreza(23.4,v),mreza(27.2,v)]) if v < -40. else None
ograda_vrta(p,[mreza(22.8,-35.4),mreza(31.8,-35.4)])
ograda_vrta(p,[mreza(27.4,-35.6),mreza(27.4,-54.)])
ograda_vrta(p,[mreza(22.8,-30.6),mreza(31.4,-30.6)])
p.draw('Leje i klupe',0,0,0)
cvece.flush('Terrace flowers')['breeze'] = .2


# --- People and light -----------------------------------------------------------------------------------------------------------
group('22  •  Ljudi i svetla')
odeca = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
r, ljudi = Random(405), []
for u,v,n in ((-.9,-2.,2),(.8,-1.3,3),(1.1,-3.4,2),(3.9,-4.6,2),(-2.6,-3.6,3),(-1.7,-6.6,2),(2.,-7.,3),(3.6,-8.6,2),(-3.6,-8.4,1),(4.4,-1.8,2),(-4.2,-6.,2)):
    ljudi.append((*mreza(u,v),.03,n))
for j in range(5):
    for _ in range(9):
        u, v = r.uniform(PIJACA[0]+.6,PIJACA[1]-.6), PIJACA[2]+.55+4.05*j+r.uniform(-.35,.35)
        if v < PIJACA[3]-.2:
            ljudi.append((*mreza(u,v),.03,r.choice((1,2,2,3))))
for line,n,lo,hi,z in ((ulica,38,1.3,1.62,.09),(ulica,26,-1.62,-1.3,.09),(tok,26,-4.,-3.4,.03),(tok,16,3.5,4.,.03)):
    a, b = pomak(line,lo), pomak(line,hi)
    for _ in range(n):
        i, t = r.randrange(len(line)-1), r.random()
        x, d = a[i][0]+(b[i][0]-a[i][0])*t, a[i][1]+(b[i][1]-a[i][1])*t
        if abs(x) < 1.02*oko.reach(d):
            ljudi.append((x,d,z+tlo(d),r.choice((1,2,2,3))))
q = Deo(city_parts(),*PESACKI[0],0.,PESACKI[1])
for u in (-2.6,-1.2,.3,1.9):
    x, d, z = q.point(u,r.uniform(-.2,.2),luk_z(u)+.05)
    ljudi.append((x,d,z,r.choice((1,2))))
for u,v,n in ((12.,-49.6,2),(15.4,-47.6,2),(18.8,-49.8,1),(-1.6,-34.4,2),(2.6,-38.4,3),(-8.,-38.6,2),(-9.8,-16.4,1),(1.8,-33.2,1)):
    ljudi.append((*mreza(u,v),.03,n))
strollers('Kragujevčani',12,ljudi,odeca,.46)

p, svetla = city_parts(), []


def kandelaber(x, d, z=0., h=1.45, watts=0., tint='ffc47c'):
    """A slender post with an opal head."""
    z += tlo(d)
    lathe(p,x,d,[(z,.055),(z+.09,.05),(z+.11,.026),(z+h-.1,.017)],'Gvožđe',6)
    lathe(p,x,d,[(z+h-.12,.028),(z+h-.08,.062),(z+h,.084),(z+h+.06,.062),(z+h+.09,.02)],'Svetlo',8)
    if watts:
        svetla.append((x,d,z+h,watts,tint))


for s,first in ((1,0),(-1,3)):
    line = pomak(ulica,s*1.56)
    for k,i in enumerate(range(first,len(line)-4,6)):
        x, d = line[i]
        if abs(x) < 1.05*oko.reach(d):
            kandelaber(x,d,.085,2.,95. if d < 9. and k%2 == (s > 0) else 0.)
for s in (-1,1):
    line = pomak(tok,s*(OBALA+.32))
    for k,i in enumerate(range(12,len(line)-6,5)):
        x, d = line[i]
        if hypot(x-MOST[0][0],d-MOST[0][1]) > 4.6 and hypot(x-PESACKI[0][0],d-PESACKI[0][1]) > 4.4 and abs(x) < 1.04*oko.reach(d):
            kandelaber(x,d,.02,1.35,15. if k%3 == 1 and -13. < x < 17. else 0.)
for u,v,w in ((-4.7,-1.7,24.),(4.4,-3.4,0.),(-4.7,-6.2,0.),(4.5,-8.8,26.),(-1.4,-8.4,20.),(9.3,-9.1,0.),(17.1,-9.2,24.),(17.3,-17.8,24.),(17.2,-26.3,22.),(9.4,-26.4,0.),
              (10.,-47.6,22.),(20.6,-47.4,22.),(15.2,-49.7,0.),(-9.8,-34.2,26.),(3.6,-34.,0.),(-10.8,-18.4,24.),(-12.9,-37.6,0.)):
    kandelaber(*mreza(u,v),.012,1.5,w)
for a,b in (((-5.,9.6),(-9.4,9.)),):
    kandelaber(*a,0.,1.3,0.)
    kandelaber(*b,0.,1.3,16.)
p.draw('Svetiljke',0,0,0)
for x,d,z,watts,tint in svetla:
    lamp('Kragujevac • svetiljka',xyz(x,d,z),watts,.1,tint)
for v in (-26.6,-23.4,-19.4,-15.4,-11.4):
    # Bulbs over the aisles of the market.
    for u in (11.2,15.2):
        lamp('Pijaca • sijalica',xyz(*mreza(u,v),1.15),34.,.2,'ffcf8c')


def reflektor(name, a, b, watts, size=.35, tint='ffd3a0', spread=150.):
    """A floodlight at a that points to b."""
    ob = lamp(name+' • reflektor',xyz(*a),watts,size,tint,xyz(*b))
    ob.visible_camera, ob.data.spread = False, radians(spread)


for u,v,w in ((-3.2,-3.9,52.),(.2,-4.,74.),(4.9,-4.6,56.)):
    reflektor('Topolivnica',(*mreza(u,v),.3),(*mreza(.6*u,0.),2.8),w,spread=112.)
for u,v in ((6.,1.2),(6.,5.6)):
    reflektor('Topolivnica • bok',(*mreza(u,v),.2),(*mreza(4.,v),1.6),20.,spread=110.)
reflektor('Veliki dimnjak',(-6.4,5.6,.2),(-5.3,8.4,6.),64.,spread=80.)
reflektor('Mali dimnjak',(*mreza(5.2,.6),.2),(*mreza(4.86,2.9),5.),46.,spread=80.)
reflektor('Stara crkva',(7.3,-10.2,.3),(8.7,-7.1,1.5),40.)
reflektor('Stara crkva • toranj',(6.35,-4.9,.3),(7.6,-3.8,2.9),26.)
for u in (11.2,15.2,19.2):
    reflektor('Uprava arsenala',(*mreza(u,-50.2),.3),(*mreza(u,-46.6),2.2),26.,spread=112.)
for u in (-6.,1.6):
    reflektor('Hala',(*mreza(u,-34.6),.3),(*mreza(u,-31.),2.),24.,spread=112.)
reflektor('Bronzani top',(TOP[0]-.9,TOP[1]-2.6,.5),(*TOP,1.),7.,.3,spread=70.)
x, d = -9.,7.2
p = city_parts()
p.vertical(x,d,0,3.9,.04,'joinery',.02,n=6)
kugla(p,x,d,3.94,.055,'Zlato',6)
p.draw('Jarbol',0,0,0)
tricolour('Zastava',x+.03,d,3.82,1.25,('c8323a','2f4b8f','f6f3ec'),.12)
