"""Magdeburg • the cathedral on the high west bank of the Elbe, seen from the Rotehorn park.

The view looks west-south-west (250 degrees), so upstream and the south are on the left and the north is on the
right. The choir of the cathedral faces the viewer, and its north flank runs away to the right towards the two west
towers. Left of it stands the old railway lift bridge, right of it the convent of Our Lady, the Green Citadel and
St John's. Beyond the town lies the flat Börde with its wind farms, and in the south-west the Harz with the Brocken.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from hillside import aim_camera

pitch, distance, target, seite = 14., 210., 5.3, .8
tilt = radians(pitch)
aim_camera(xyz(seite,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(seite,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

NEAR, LEVEL, WASSER = 14., 1.15, -.84   # where the far town begins, its ground, and the river
MAUER, BREITE = 4.4, 13.8               # from the quay to the Fürstenwall, and across the river
AXEL = -radians(125.)                   # the churches: u runs east, towards the viewer and to the left
KS = .093                               # scale of the monuments, which are drawn in real metres
lens, plots = bd.Lens(), Plots()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


def steps(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


# --- Lines on the map ----------------------------------------------------------------------------

class Lauf:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, runden=3):
        for _ in range(runden):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, o=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t, h, k = (s-self.s[i])/(self.s[i+1]-self.s[i]), heading(i), heading(i+1)
        h += t*((k-h+pi)%(2*pi)-pi)
        return a+t*(c-a)+o*sin(h), b+t*(d-b)-o*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, copysign(r,(x-a)*q-(d-b)*p), self.s[i]+t
        return best[1:]


# The quay of the west bank, from the lower right up the river. The town is on its right.
UFER = Lauf([(62.,-65.3),(36.,-42.9),(20.,-29.3),(10.,-20.9),(0.,-12.3),(-10.,-4.1),(-18.,1.7),(-30.,7.7),(-46.,12.3),(-78.,16.7)])
KAI = UFER.p[::-1]


def kai(x):
    """Depth of the quay at x."""
    for (a,b),(u,v) in zip(KAI,KAI[1:]):
        if u >= x:
            return b+(v-b)*(x-a)/(u-a)
    return KAI[-1][1]


def station(x):
    return UFER.near(x,kai(x))[1]


def ufer(x, o):
    """A point o metres inland from the quay at x, and the turn of a house there that looks at the river."""
    a, d, h = UFER.at(station(x),o)
    return a, d, h-pi


town = bd.City('Altstadt',805,near=NEAR,far=92.,top=.4585,level=LEVEL,turn=-.34,shrink=.4,cell=(9.8,7.9),
               storey=.43,pitch=.35,haze=(.03,.44),start=0.)


def terrasse(x):
    """The upper town above the river wall. It is highest at the cathedral."""
    return .5+1.1*smooth((x+18.)/9.)-.45*smooth((x-8.)/6.)


BUHNE = 6.8                              # from groyne to groyne


def bucht(s):
    """How far the shore lies back between two groynes."""
    return .5-.5*cos(2*pi*(s-station(0.))/BUHNE)


SEE = -2.4,-41.6,6.4,2.7,-.72             # the lake in the park: centre, half axes, turn


def see(x, d):
    """Distance from the middle of the lake, 1 on its shore."""
    a, b, l, w, k = SEE
    u, v = (x-a)*cos(k)+(d-b)*sin(k), (d-b)*cos(k)-(x-a)*sin(k)
    return hypot(u/l,v/w)*(1+.06*sin(3*atan2(v/w,u/l)+1.))


def aue(s, t, x, d):
    """The flood meadow t metres in from the east shore."""
    return (lerp(WASSER-.34,0.,smooth((t-1.1*bucht(s)+1.)/2.8))
            +smooth((t-3.)/5.)*(.06*sin(.31*x+.2*d)+.05*sin(.23*d-.4*x+1.))
            -(.6*smooth((1.2-see(x,d))/.34) if t > 4. else 0.))


def boden(x, d):
    """Height of the ground."""
    if d >= NEAR:
        return town.ground(x,d)
    o, s = UFER.near(x,d)
    if o < -.5*BREITE:
        return aue(s,-o-BREITE,x,d)
    if o < MAUER:
        return 0.
    return lerp(terrasse(x),LEVEL,smooth((d-5.)/(NEAR-5.)))


# --- Materials ------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Putz creme','f2e4c6','d6c29c'), ('Putz gelb','edd08c','cdab62'), ('Putz ocker','deb474','b98c4e'), ('Putz rosa','e2b7a3','c08f7b'),
        ('Putz grau','d2cec5','aeaaa0'), ('Putz weiß','f5f0e5','d9d2c4'), ('Putz grün','c6d0b4','a1ac8c'), ('Putz lachs','e0a184','b9785e'),
        ('Zierputz','f7efdf','ddd1ba'), ('Beton','dbd6ca','b7b1a4'), ('Zitadelle','ea96a4','cf7286'), ('Zitadelle dunkel','d56e84','b45069')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Sandstein','cbbd9f','9a8a6e'), ('Sandstein hell','ddd1b8','b5a78b'), ('Sandstein dunkel','a69a83','776c58'),
                        ('Bruchstein','b5a996','877b69'), ('Grauwacke','aba190','7f7666'), ('Kaistein','a89f92','7b7268'), ('Kaistein hell','cbc3b5','a19888')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.1,2.3,2.8),.02)),True)
for name,tone,shade in (('Klinker','a3573f','74392a'), ('Backstein','b06a4c','824833')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.7,1.9,2.3),.012)))
for name,tone,shade in (('Dachziegel','b3573a','7d3a29'), ('Dachziegel alt','96503c','673529'), ('Dachziegel hell','c56d49','924a33'),
                        ('Schiefer','5b6470','3c444f'), ('Schiefer hell','737c86','525a64')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Kupfer','72a593','4c7a6b'), ('Zink','8f979d','68707a')):
    surface(name,tone,.46,.25,(shade,(1.1,1.1,1.6),.006))
surface('Asphalt','6c6a6b',.9,texture=('595759',(2.2,2.2,2.2),.006))
surface('Rasen','87a452',.92,texture=('5f7e3a',(1.6,1.6,1.6),.02))
surface('Wiese','93a95a',.94,texture=('6c863f',(.7,.7,.7),.02))
surface('Dachwiese','7fa04c',.94,texture=('587a37',(3.,3.,3.),.02))
surface('Kies','d2bd98',.92,texture=('af9a73',(2.6,2.6,2.6),.012))
surface('Strand','d8c49c',.94,texture=('b8a27a',(1.3,1.3,1.3),.012))
city_paving(surface('Pflaster','bdb0a0',.86,texture=('9d9080',(2.4,2.4,2.4),.008)),.5,.34,.4)
surface('Stahl schwarz','34383c',.46,.45,('22262a',(2.6,2.6,2.6),.006))
surface('Stahl hell','e3e5e2',.45,.2)
surface('Eisen','3c4347',.42,.5)
surface('Gold','efb94e',.26,.75)
surface('Holz','8b6446',.7,texture=('64452f',(3.,3.,8.),.01))
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .09
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('26423f'),color('5f8583')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


# --- The river and its banks ----------------------------------------------------------------------------

group('09  •  Elbe')
S0, S1 = station(40.), station(-42.)


def welle(i, j):
    x, d, _ = UFER.at(lerp(S0,S1,i/230),lerp(.2,-BREITE-1.9,j/32))
    return xyz(x,d,WASSER+.010*sin(1.7*x-2.3*d+sin(.8*x))+.005*sin(3.9*x+3.1*d))


grid_mesh('Elbe',230,32,welle,'Fjord')


def streifen(name, s0, s1, os, z, m, schritt=.8):
    """A strip along the river between offsets from the quay. z may list a height for each of them."""
    vs = []
    for s in steps(s0,s1,schritt):
        for k,o in enumerate(os):
            x, d, _ = UFER.at(s,o)
            vs.append(xyz(x,d,z[k] if isinstance(z,tuple) else z))
    n = len(os)
    mesh(name,vs,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(vs)//n-1) for j in range(n-1)],m,True)


b = city_parts()
line = [[UFER.at(s,o)[:2] for o in (0.,.38)] for s in steps(S0,S1,.8)]
for ((x,d),(X,D)),((u,v),(U,V)) in zip(line,line[1:]):
    b.face([(u,v,WASSER-.5),(x,d,WASSER-.5),(x,d,.06),(u,v,.06)],'Kaistein')
    b.face([(x,d,.06),(X,D,.06),(U,V,.06),(u,v,.06)],'Kaistein hell')
for x in steps(-24.,26.,2.6):                       # timber fenders and rings
    X, D, _ = UFER.at(station(x),-.05)
    b.block(X,D,-.42,.09,.09,1.02,'Holz')
b.draw('Kaimauer',0,0,0)
streifen('Road bed',S0,S1,(.36,MAUER+.3),0.,'Pflaster')
streifen('Road bed',S0,S1,(1.75,3.6),.02,'Asphalt')
streifen('Continuous park',S0,S1,(MAUER-.6,MAUER-.56,MAUER-.3,MAUER+.02),(-.05,.03,.14,.3),'Rasen')

b = city_parts()                                    # the river wall below the cathedral
line = [[UFER.at(s,MAUER+o)[:2] for o in (0.,.24,-.05)] for s in steps(S0,S1,.8)]
for k,((A,A_,a),(B,B_,c)) in enumerate(zip(line,line[1:])):
    z, w = terrasse(A[0]), terrasse(B[0])
    turn = atan2(B[1]-A[1],B[0]-A[0])-pi
    b.face([(*B,-.3),(*A,-.3),(*A,z+.16),(*B,w+.16)],'Bruchstein')
    # At the north end the upper pavement rises above the sandstone cap.
    top_a = max(z+.22,boden(*A_)+.015)
    top_b = max(w+.22,boden(*B_)+.015)
    b.face([(*A_,z-.4),(*B_,w-.4),(*B_,top_b),(*A_,top_a)],'Bruchstein')
    for lo,hi,p_,q_ in ((.16,.22,A_,B_),(-.27,-.22,A,B)):     # coping and string course follow the slope
        b.face([(*c,w+lo),(*a,z+lo),(*a,z+hi),(*c,w+hi)],'Sandstein hell')
        b.face([(*a,z+hi),(*p_,z+hi),(*q_,w+hi),(*c,w+hi)],'Sandstein hell')
    if k%3 == 0:
        q = Plot(b,*A,0.,turn)
        polygon(Plot(q,0,0,0,pi/2),[(-.26,-.3),(0.,-.3),(0.,z-.36),(-.05,z-.36),(-.26,.6*z)],-.15,.3,'Sandstein dunkel')
    elif k%3 == 1 and z > .9:
        q = Plot(b,*B,0.,turn)
        arch(q,0,-.014,.12,1.3,.68*z,.46,'Sandstein dunkel',10)
        archivolt(q,0,-.066,.12+.68*z-.46,.65,.46,.1,.07,'Backstein',10)
b.draw('Fürstenwall',0,0,0)

ss, n = steps(S0,S1,.9), 24                          # the upper town as far as the first row of the distance
vs, fs = [], []
for s in ss:
    x, d, h = UFER.at(s,MAUER+.1)
    ende = max(.5,(NEAR+1.6-d)/-cos(h))
    for j in range(n+1):
        X, D, _ = UFER.at(s,MAUER+.1+ende*(j/n)**1.1)
        vs.append(xyz(X,D,boden(X,min(D,NEAR-1e-6))-.04*smooth((X-10.4)/1.2)*smooth((D+3.)/1.5)))
mesh('Road bed',vs,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(ss)-1) for j in range(n)],'Pflaster',True)


def ufersaum(name, ts, z, m, saum=None):
    """The east bank between distances t from the shore line, over the beach and the flood meadow."""
    vs, n, weit = [], len(ts), []
    for s in steps(S0,S1,.85):
        for t in ts:
            if saum and t < 5.:
                t = lerp(saum(s),5.,t/5.)
            x, d, _ = UFER.at(s,-BREITE-t)
            vs.append(xyz(x,d,aue(s,t,x,d)+z))
            weit.append(abs(x-lens.x) > lens.reach(d)+5.)          # far outside the picture, where the rows would cross
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(vs)//n-1) for j in range(n-1)]
    mesh(name,vs,[f for f in fs if not all(weit[k] for k in f)],m,True)


ufersaum('Shore',steps(-1.7,4.4,.3),0.,'Strand')
ufersaum('Continuous park',steps(0.,5.,.7)+steps(5.6,16.,.5)+steps(17.5,58.,1.7),.035,'Wiese',lambda s: 1.35+1.05*bucht(s)+.2*sin(2.1*s)+.15*sin(5.3*s))


# --- Parts of the churches ----------------------------------------------------------------------------------

SA, SH, SD = 'Sandstein', 'Sandstein hell', 'Sandstein dunkel'


def spitz(w, z0, z1, rise, n=5):
    """The outline of a pointed opening, from its lower left corner."""
    a = [(w/2*(1-(i/n)**1.8),z1-rise+rise*i/n) for i in range(n)]
    return [(-w/2,z0),(w/2,z0)]+a+[(0,z1)]+[(-u,h) for u,h in a[::-1]]


def rund(w, z0, z1, n=6):
    return [(-w/2,z0),(w/2,z0)]+[(w/2*cos(i*pi/n),z1-w/2+w/2*sin(i*pi/n)) for i in range(n+1)]


def masswerk(f, u, y, z0, z1, w, rise, glas='smoke', ram=SH, b=.45, pfosten=1):
    """A pointed window in real metres with mullions and a ring in its head."""
    f.face([(u+a,y-.12,h) for a,h in spitz(w+2*b,z0-b,z1+1.3*b,rise+b)],ram)
    f.face([(u+a,y-.24,h) for a,h in spitz(w,z0,z1,rise)],glas)
    for i in range(pfosten):
        c, g = u-w/2+(i+1)*w/(pfosten+1), .14
        f.face([(c-g,y-.36,z0),(c+g,y-.36,z0),(c+g,y-.36,z1-rise),(c-g,y-.36,z1-rise)],ram)
    if pfosten:
        r, n = .27*w, 10
        for i in range(n):
            a, e = 2*pi*i/n, 2*pi*(i+1)/n
            f.face([(u+k*cos(t),y-.36,z1-.62*rise+k*sin(t)) for k,t in ((r-.14,a),(r+.14,a),(r+.14,e),(r-.14,e))],ram)


def durchbruch(f, y, b, z0, z1, w, k0, k1, rise, dick=1.3, m=SA, n=6):
    """A wall 2b wide with an open pointed arch through it, with a mullion and tracery in the opening."""
    rand = [(w/2*(1-(i/n)**1.8),k1-rise+rise*i/n) for i in range(n+1)]
    bogen = rand+[(-u,h) for u,h in rand[-2::-1]]
    for q,flip in ((y,1),(y+dick,-1)):
        for t in (-1,1):
            f.face([(t*b,q,z0),(t*w/2,q,z0),(t*w/2,q,z1),(t*b,q,z1)][::-t*flip],m)
        f.face([(-w/2,q,z0),(w/2,q,z0),(w/2,q,k0),(-w/2,q,k0)][::flip],m)
        for (a,h),(c,g) in zip(bogen,bogen[1:]):
            f.face([(a,q,h),(a,q,z1),(c,q,z1),(c,q,g)][::flip],m)
    kante = [(-w/2,k0),(w/2,k0)]+bogen
    for (a,h),(c,g) in zip(kante,kante[1:]+kante[:1]):
        f.face([(a,y,h),(c,y,g),(c,y+dick,g),(a,y+dick,h)],SD)
    f.block(0,y+.5,(k0+k1-rise)/2,.3,.4,k1-rise-k0,SH)
    r = .26*w
    archivolt(f,0,y+.3,k1-.62*rise,r-.14,r-.14,.28,.4,SH,10,0,2*pi)


def strebe(f, u, y, aus, h, w=1.5, stufen=2, m=SA):
    """A stepped buttress that stands aus metres out from a wall."""
    for i in range(stufen):
        a, b = aus*(1-i/stufen), h*(i+1)/stufen
        f.block(u,y-a/2,b/2-.6,w-.1*i,a,b+1.2,m)
        polygon(Plot(f,u,y,0.,pi/2),[(-a-.15,b),(0.,b),(0.,b+.75*a/stufen+.7)],-w/2-.1,w+.2,SH)


def fiale(q, u, v, z0, z1, w):
    """A pinnacle on a square shaft."""
    h = z0+.45*(z1-z0)
    q.block(u,v,(z0+h)/2,w,w,h-z0,SA)
    lathe(q,u,v,[(h,.86*w),(h+.12*w,.86*w),(z1,.06*w)],SH,4,pi/4)


def wimperg(f, u, y, z0, z1, w, m=SA, dick=.8):
    """A small gable with a coping and a finial."""
    polygon(f,[(u-w/2,z0),(u+w/2,z0),(u,z1)],y,dick,m)
    for s in (-1,1):
        k = [(u+s*(w/2+.35),y-.3,z0-.35),(u+s*(w/2+.35),y+dick,z0-.35),(u,y+dick,z1+.6),(u,y-.3,z1+.6)]
        f.face(k[::s],SH)
        k = [(u+s*(w/2+.35),y-.3,z0-.9),(u+s*(w/2+.35),y-.3,z0-.2),(u,y-.3,z1+.7),(u,y-.3,z1-.3)]
        f.face(k[::s],SH)
    lathe(f,u,y+dick/2,[(z1+.3,.25),(z1+1.2,.2),(z1+1.5,.5),(z1+1.9,.2),(z1+2.4,.05)],SH,6)


# --- The cathedral -------------------------------------------------------------------------------------------

group('10  •  Dom St. Mauritius und Katharina')
dom = city_parts()
MITTE = -.6, 3.6                                    # where station 60 of the axis stands
K = Plot(dom,MITTE[0]-60*KS*cos(AXEL),MITTE[1]-60*KS*sin(AXEL),terrasse(0.),AXEL,KS)      # u to the east, v to the north
plots.reserve(*K.point(60.,0.)[:2],14.2,5.6,AXEL,fixed=True)
TRAUFE, FIRST, HALB = 32., 47., 6.8


def flanke(s, u=0., v=0.):
    """The wall that looks north (s = 1) or south. Its own u runs west on the north side."""
    return Plot(K,u,v,0.,pi if s > 0 else 0.)


# The nave: a tall middle, and aisles whose bays each have a gable of their own.
K.block(58.,0.,TRAUFE/2-1.,86.,2*HALB,TRAUFE+2.,SA)
for s in (-1,1):
    f = flanke(s)
    K.block(41.5,s*12.,8.,53.,10.6,19.,SA)
    K.block(58.,s*(HALB+.1),TRAUFE-.3,86.,.9,.8,SH)
    if not f.faces():
        continue
    for i in range(5):
        u = -s*(20.3+10.6*i)
        masswerk(f,u,-17.3,4.6,15.6,4.6,3.6,'smoke',pfosten=2)
        wimperg(f,u,-17.3,17.5,26.6,9.4)
        f.face([(u+1.1*cos(pi*k/6),-17.42,21.+1.1*sin(pi*k/6)) for k in range(12)],'smoke')
        for t in (-1,1):                              # the cross roof behind the gable
            f.face([(u+t*5.,-17.,17.4),(u+t*5.,-6.6,17.4),(u,-6.6,26.6),(u,-17.,26.6)][::t],'Schiefer')
            masswerk(f,u+t*2.6,-HALB,22.6,30.6,1.9,1.8,'amber',b=.35)
    for i in range(6):
        u = -s*(15.2+10.6*i)
        strebe(f,u,-17.3,1.9,17.,1.7,2)
        fiale(f,u,-18.2,17.4,25.,1.3)
        f.block(u,-HALB-.5,27.,1.3,1.,10.,SA)

# The west towers.
def turm(v, hoch):
    q = Plot(K,7.4,v)
    q.block(0,0,28.,14.6,14.6,60.,SA)
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        if not f.faces():
            continue
        for t in (-1,1):
            strebe(f,t*6.2,-7.3,1.5,52.,2.1,3)
        for z in (15.5,31.,44.6,57.4):
            f.block(0,-7.45,z,15.2,.9,.8,SH)
        masswerk(f,0,-7.3,18.,29.,3.,2.8,'smoke',b=.6,pfosten=2)
        for t in (-1,1):
            masswerk(f,t*2.6,-7.3,33.6,43.,2.2,2.2,'smoke')
            masswerk(f,t*2.6,-7.3,46.6,55.6,2.2,2.2,'smoke')
        f.block(0,-7.3,59.7,14.,.3,.3,SH)
        for i in range(12):
            f.block((i-5.5)*1.15,-7.3,58.7,.35,.3,1.8,SH)
    for a in (-1,1):
        for c in (-1,1):
            fiale(q,a*6.6,c*6.6,57.6,69.5,1.9)
    r = 6.3/cos(pi/8)
    lathe(q,0,0,[(57.,r),(60.2,r)],SA,8,pi/8)
    lathe(q,0,0,[(79.4,r),(80.2,r+.8),(81.,r+.8)],SH,8,pi/8)
    for k in range(8):
        f = Plot(q,0,0,0,k*pi/4)
        durchbruch(f,-6.3,6.3*tan(pi/8),60.2,79.5,2.9,61.8,75.,3.4)
        if f.faces():
            f.face([(a*.5,-6.6,h) for a,h in ((-4.2,73.4),(-3.4,73.4),(0,80.4),(0,82.6))],SH)
            f.face([(a*.5,-6.6,h) for a,h in ((3.4,73.4),(4.2,73.4),(0,82.6),(0,80.4))],SH)
            f.block(0,-7.3,82.2,5.4,.25,.25,SH)
            for i in range(5):
                f.block((i-2)*1.1,-7.3,81.5,.3,.25,1.4,SH)
        f = Plot(q,0,0,0,(k+.5)*pi/4)
        if f.faces():
            f.block(0,-r-.25,69.,1.2,1.2,23.,SA)
            fiale(f,0,-r-.3,80.4,86.6,1.05)
    spitze = 99.4 if hoch else 97.6
    lathe(q,0,0,[(80.6,5.7),(spitze,.62 if hoch else .95)],SA,8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        q.tube((5.75*cos(a),5.75*sin(a),80.6),(.7*cos(a),.7*sin(a),spitze),.24,SH,.16,4)
        if (Plot(q,0,0,0,a+pi/2)).faces():
            for i in range(1,8):                      # crockets
                t = i/8
                q.block(lerp(5.95,.8,t)*cos(a),lerp(5.95,.8,t)*sin(a),lerp(80.8,spitze,t),.55,.55,.5,SH)
    if hoch:
        lathe(q,0,0,[(99.,.6),(99.8,1.1),(100.6,1.35),(101.2,.6),(102.,.5),(102.6,.95),(103.2,.4),(104.2,.08)],SH,8)
    else:
        lathe(q,0,0,[(97.4,1.),(97.9,1.25),(98.4,.95),(99.2,.8)],SH,8)


K.block(7.4,0.,15.,14.,12.,34.,SA)
for v,hoch in ((12.8,True),(-12.8,False)):
    turm(v,hoch)

# The transept. Its north gable stands over the Paradise porch.
K.block(74.,0.,TRAUFE/2-1.,12.6,47.,TRAUFE+2.,SA)
for s in (-1,1):
    K.block(74.+s*6.2,0.,TRAUFE-.3,.8,47.,.8,SH)
    f, u, y = flanke(s), -s*74., -23.5
    if f.faces():
        polygon(f,[(u-6.3,TRAUFE),(u+6.3,TRAUFE),(u,FIRST+.4)],y,1.2,SA)
        for t in (-1,1):
            k = [(u+t*7.,y-.4,TRAUFE-.6),(u+t*7.,y+1.4,TRAUFE-.6),(u,y+1.4,FIRST+1.6),(u,y-.4,FIRST+1.6)]
            f.face(k[::t],SH)
            k = [(u+t*7.,y-.4,TRAUFE-1.6),(u+t*7.,y-.4,TRAUFE-.5),(u,y-.4,FIRST+1.7),(u,y-.4,FIRST+.2)]
            f.face(k[::t],SH)
            strebe(f,u+t*6.,y,1.9,30.,1.9,3)
            fiale(f,u+t*6.3,y+.2,31.,41.,1.7)
        masswerk(f,u,y,14.,29.,5.4,4.4,'amber',b=.6,pfosten=3)
        for c,z in ((-2.4,33.),(0.,34.6),(2.4,33.)):
            masswerk(f,u+c,y,z,z+(6.6 if c == 0 else 4.4),1.2,1.3,SD,b=.25,pfosten=0)
        q = Plot(f,u,y)                                # the porch
        q.block(0,-3.,4.,11.4,6.,9.,SA)
        polygon(q,[(-5.9,8.4),(5.9,8.4),(0.,14.4)],-6.,.8,SA)
        for t in (-1,1):
            q.face([(t*6.3,-6.4,8.),(t*6.3,.4,8.),(0,.4,14.9),(0,-6.4,14.9)][::t],'Schiefer')
        for m,w,z,k,o in ((SH,6.2,8.2,3.6,.1),(SD,4.8,7.2,3.,.2),(SH,3.8,6.2,2.4,.28),('Holz',3.2,5.6,2.,.36)):
            q.face([(a,-6.-o,h) for a,h in spitz(w,0.,z,k)],m)
g = Plot(K,80.3,0.,0.,pi/2)
for v in (-19.,19.):
    masswerk(g,v,0.,17.,28.6,3.2,3.,'amber',pfosten=1)
    masswerk(g,v,0.,4.,12.6,2.8,2.6,'amber',pfosten=1)

# The choir: a ring of chapels, the Bishop's gallery above them, then the tall windows of the high choir.
Z = 100.
lathe(K,Z,0,[(-3.,14.4),(18.6,14.4),(18.6,14.9),(19.2,14.9)],SA,20)
lathe(K,Z,0,[(19.1,15.),(19.4,15.),(25.2,7.)],'Schiefer',20)
K.block(90.,0.,7.8,20.,28.4,21.6,SA)
for s in (-1,1):
    K.face([(80.,s*14.8,19.2),(100.,s*14.8,19.2),(100.,s*6.8,25.),(80.,s*6.8,25.)][::s],'Schiefer')
    K.block(90.,s*14.3,18.9,20.,.9,.7,SH)
r = 14.4*cos(pi/20)
for j in range(-3,4):
    f = Plot(K,Z,0,0,pi/2+j*pi/7.)
    if f.faces():
        for t in (-1,1):
            f.face([(t*1.35+a,-r-.12,h) for a,h in spitz(1.9,12.2,17.6,1.4)],SH)
            f.face([(t*1.35+a,-r-.24,h) for a,h in spitz(1.3,12.6,17.2,1.2)],'amber' if j%2 else 'smoke')
        wimperg(f,0,-r,19.,24.4,5.4,SA,.7)
        for t in (-1,1):
            f.face([(t*2.9,-r+.2,18.9),(t*2.9,-7.4,18.9),(0,-7.4,24.6),(0,-r+.2,24.6)][::t],'Schiefer')
for j in range(-2,3):
    a = pi/2+j*radians(38.)
    c = Plot(K,Z+15.*cos(a-pi/2),15.*sin(a-pi/2),0.,a)
    lathe(c,0,0,[(-3.,4.7),(9.4,4.7)],SA,8,pi/8)
    lathe(c,0,0,[(9.,4.75),(9.4,5.15),(9.9,5.15)],SH,8,pi/8)
    lathe(c,0,0,[(9.9,5.1),(15.,.4)],'Schiefer',8,pi/8)
    lathe(c,0,0,[(14.8,.45),(15.6,.3),(16.4,.6),(17.,.1)],SH,6)
    for k in range(-1,2):
        f = Plot(c,0,0,0,k*pi/4)
        if f.faces():
            masswerk(f,0,-4.7*cos(pi/8),3.2,8.2,1.5,1.4,('smoke','amber','smoke')[(k+j)%3],b=.3,pfosten=0)
    for k in range(8):
        f = Plot(c,0,0,0,(k+.5)*pi/4)
        if f.faces():
            f.block(0,-4.85,3.6,.9,.9,11.,SA)
lathe(K,Z,0,[(0.,7.15),(TRAUFE,7.15)],SA,10,0.)
lathe(K,Z,0,[(TRAUFE-.6,7.3),(TRAUFE-.1,7.9),(TRAUFE+.6,7.9)],SH,10,0.)
for j in range(-2,3):
    f = Plot(K,Z,0,0,pi/2+j*pi/5)
    if f.faces():
        masswerk(f,0,-7.15*cos(pi/10),22.4,31.,2.2,2.2,'amber')
    f = Plot(K,Z,0,0,pi/2+(j+.5)*pi/5)
    if f.faces():
        f.block(0,-7.9,22.,1.4,2.2,21.,SA)
        fiale(f,0,-8.2,TRAUFE,39.,1.3)
f = flanke(1)
for u in (85.,90.5,96.):
    masswerk(f,-u,-HALB,22.4,31.,2.2,2.2,'amber')
for u in (87.8,93.2,99.):
    f.block(-u,-HALB-.9,22.,1.4,2.,21.,SA)
    fiale(f,-u,-HALB-1.2,TRAUFE,38.6,1.2)
for s in (-1,1):                                       # the unfinished towers beside the choir
    q = Plot(K,84.4,s*12.9)
    q.block(0,0,16.,8.8,8.8,36.,SA)
    q.block(0,0,34.2,9.4,9.4,.8,SH)
    lathe(q,0,0,[(34.5,6.5),(39.5,.3)],'Schiefer',4,pi/4)
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        if f.faces():
            for z in (20.,27.):
                masswerk(f,0,-4.4,z,z+5.,1.6,1.4,'smoke',b=.35)
            f.block(0,-4.5,26.,9.2,.5,.6,SH)

# The great roofs and the turret over the crossing.
for s in (-1,1):
    K.face([(15.,s*7.5,TRAUFE+.2),(Z,s*7.5,TRAUFE+.2),(Z,0,FIRST),(15.,0,FIRST)][::s],'Schiefer')
    K.face([(74.+s*7.2,-23.,TRAUFE+.2),(74.+s*7.2,23.,TRAUFE+.2),(74.,23.,FIRST),(74.,-23.,FIRST)][::s],'Schiefer')
lathe(K,Z,0,[(TRAUFE+.2,7.6),(FIRST,.1)],'Schiefer',10,0.)
K.block(57.,0.,FIRST+.1,86.,.5,.5,'Zink')
q = Plot(K,74.,0.)
lathe(q,0,0,[(44.,2.),(52.,1.8),(52.,2.3),(52.8,2.3)],'Zink',8,pi/8)
for k in range(8):
    f = Plot(q,0,0,0,k*pi/4)
    if f.faces():
        f.face([(a,-1.76,h) for a,h in spitz(.8,48.,51.6,.8)],'smoke')
lathe(q,0,0,[(52.8,2.),(56.,1.2),(66.,.14)],'Zink',8,pi/8)
lathe(q,0,0,[(65.6,.2),(66.2,.5),(66.8,.2),(68.4,.04)],'Gold',6)
dom.draw('Magdeburger Dom',0,0,0)


# --- Roofs, windows and houses -------------------------------------------------------------------------------

lott = Random(968)
SCHEIBEN = ('cool','smoke','cool','curtain','cool','honey','curtain','cool','amber')
lichter = []                                         # ((x, d, z), watts) of the lamps that light the ground


def satteldach(q, w, l, h, hoch, m, giebel, ueber=.1, ort=.07, kante='Zierputz'):
    """A gabled roof whose ridge runs along u."""
    a, b, k = w/2, l/2, 2*hoch/l
    A, B, e, top = a+ort, b+ueber, h-k*ueber, h+hoch
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],kante)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],giebel)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],kante)


def walmdach(q, w, l, h, hoch, m, ueber=.12, first=None, kante='Zierputz'):
    a, b = w/2+ueber, l/2+ueber
    r, t = (max(.02,(w-l)/2) if first is None else first, .02) if w >= l else (.02,(l-w)/2)
    q.block(0,0,h-.035,2*a,2*b,.07,kante)
    rings(q,[[(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)] for u,v,z in ((a,b,h),(a,b,h+.02),(r,t,h+hoch))],m)


def fenster(f, u, y, z, w, h, glas, rahmen='Zierputz', detail=2):
    """A window with its frame, bars and sill."""
    if detail > 1:
        f.block(u,y-.03,z-.02,w+.07,.06,.04,rahmen)
    f.face([(u-w/2,y-.016,z),(u+w/2,y-.016,z),(u+w/2,y-.016,z+h),(u-w/2,y-.016,z+h)],rahmen)
    e, g = .02, .008
    f.face([(u-w/2+e,y-.024,z+e),(u+w/2-e,y-.024,z+e),(u+w/2-e,y-.024,z+h-e),(u-w/2+e,y-.024,z+h-e)],glas)
    if detail:
        f.face([(u-g,y-.03,z+e),(u+g,y-.03,z+e),(u+g,y-.03,z+h-e),(u-g,y-.03,z+h-e)],rahmen)
        c = z+.62*h
        f.face([(u-w/2+e,y-.032,c-g),(u+w/2-e,y-.032,c-g),(u+w/2-e,y-.032,c+g),(u-w/2+e,y-.032,c+g)],rahmen)


def gaube(f, u, y, z, w, h, m, glas):
    """A dormer with a flat cap in the slope above y."""
    f.block(u,y+.18,z+h/2,w,.42,h,'Zierputz')
    f.face([(u+a,y-.036,z+c) for a,c in ((-.34*w,.12*h),(.34*w,.12*h),(.34*w,.9*h),(-.34*w,.9*h))],glas)
    f.block(u,y+.17,z+h+.02,w+.07,.5,.045,m)


def haus(p, x, d, z, turn, w, l, n, *, wand='Putz creme', dach='sattel', ziegel='Dachziegel', hoehe=.44, achse=.54, hoch=.8,
         laden=False, detail=2, glas=SCHEIBEN, kamine=2, sockel=.2, risalit=0., rahmen='Zierputz'):
    """A town house of n floors. Returns its plot and the height of the eaves."""
    q = Plot(p,x,d,z,turn)
    g = .62 if laden else sockel
    h = g+n*hoehe+.1
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,sockel/2-.3,w+.05,l+.05,sockel+.6,'Kaistein')
    if risalit:                                      # the middle of a palace, with its pediment and portal
        q.block(0,-l/2-.02,h/2,risalit,.14,h,wand)
        polygon(q,[(-risalit/2-.08,h),(risalit/2+.08,h),(0,h+.24*risalit)],-l/2-.12,.5,'Zierputz')
        for t in (-1,1):
            q.block(t*(risalit/2-.05),-l/2-.1,h/2,.1,.05,h,'Zierputz')
    for side in range(4):
        a = side*pi/2
        if not q.faces(a):
            continue
        span, tief = (l,w/2) if side%2 else (w,l/2)
        f = Plot(q,0,0,0,a)
        k = max(2,round(span/achse))
        s = span/k
        for i in range(k):
            u = (i+.5)*s-span/2
            y = -tief-(.1 if risalit and side == 0 and abs(u) < risalit/2 else 0.)
            if laden:
                f.face([(u+c,y-.02,e) for c,e in ((-.36*s,.08),(.36*s,.08),(.36*s,.52),(-.36*s,.52))],'Eisen')
                f.face([(u+c,y-.032,e) for c,e in ((-.32*s,.12),(.32*s,.12),(.32*s,.48),(-.32*s,.48))],lott.choice(('honey','smoke','amber','cool')))
            for j in range(n):
                fenster(f,u,y,g+(j+.2)*hoehe,.42*s,.6*hoehe,lott.choice(glas),rahmen,detail)
        f.block(0,-tief-.03,h-.03,span+.1,.09,.08,rahmen)
        if n > 2 and detail > 1:
            f.block(0,-tief-.02,g+hoehe-.02,span+.04,.05,.05,rahmen)
    if dach == 'sattel':
        satteldach(q,w,l,h,hoch,ziegel,wand)
        k, top = 2*hoch/l, h+.72*hoch
        if detail > 1:
            for side in (0,2):
                if q.faces(side*pi/2):
                    f = Plot(q,0,0,0,side*pi/2)
                    for i in range(max(1,round(w/1.2))):
                        u = (i+.5)*w/max(1,round(w/1.2))-w/2
                        gaube(f,u,-.72*l/2,h+.2*hoch,.26,.24,ziegel,lott.choice(glas))
    elif dach == 'mansard':
        rings(q,[[(-u,-v,c),(u,-v,c),(u,v,c),(-u,v,c)] for u,v,c in
                 ((w/2+.1,l/2+.1,h),(w/2+.1,l/2+.1,h+.03),(w/2-.12,l/2-.12,h+.46),(max(.03,w/2-.75),max(.03,l/2-.8),h+.46+.55*hoch))],ziegel)
        for side in range(4):
            if q.faces(side*pi/2):
                span, tief = (l,w/2) if side%2 else (w,l/2)
                f, k = Plot(q,0,0,0,side*pi/2), max(1,round(span/1.05))
                for i in range(k):
                    gaube(f,(i+.5)*span/k-span/2,-tief+.0,h+.1,.28,.3,ziegel,lott.choice(glas))
        top = h+.5
    elif dach == 'flach':
        q.block(0,0,h+.05,w+.06,l+.06,.12,rahmen)
        q.block(0,0,h+.115,w-.1,l-.1,.02,'Zink')
        top = h
    else:
        walmdach(q,w,l,h,hoch,ziegel)
        top = h+.55*hoch
    for i in range(kamine):
        u, v = ((i+.5)/kamine-.5)*.7*w, (.1,-.08,.05)[i%3]*l
        q.block(u,v,top+.16,.18,.26,.42,'Klinker')
        q.block(u,v,top+.38,.22,.3,.04,'Kaistein hell')
    return q, h


WAENDE = ('Putz creme','Putz gelb','Putz rosa','Putz weiß','Putz ocker','Putz creme','Putz grau','Klinker','Putz grün','Putz lachs','Putz weiß')
ZIEGEL = ('Dachziegel','Dachziegel alt','Dachziegel','Dachziegel hell','Schiefer','Dachziegel alt')
zeilen = [0]


def stehen(x, d, w, l, turn, rand=0.):
    """Reserve a plot if it is still free."""
    if not plots.fits(x,d,w-.1,l-.1,turn):
        return False
    plots.reserve(x,d,w+rand,l+rand,turn,fixed=True)
    town.reserve(x,d,w+.5,l+.5,turn)
    return True


def zeile(x, d, turn, laenge, geschosse, tief=2.2, *, breite=(2.2,3.3), dach=('sattel','sattel','mansard'), waende=WAENDE, laden=.3, hoehe=(.42,.48),
          **mehr):
    """A row of houses along a line that starts at (x, d). The fronts face -v."""
    u, b = 0., city_parts()
    while u < laenge-.9:
        w = min(lott.uniform(*breite),laenge-u)
        if laenge-u-w < 1.3:
            w = laenge-u
        a, l = u+w/2, tief*lott.uniform(.94,1.06)
        X, D = x+a*cos(turn)-l/2*sin(turn), d+a*sin(turn)+l/2*cos(turn)
        if stehen(X,D,w,l,turn):
            c, s = .5*w*cos(turn), .5*w*sin(turn)
            haus(b,X,D,min(boden(X-c,D-s),boden(X+c,D+s),boden(X,D)),turn,w-.015,l,lott.choice(geschosse),wand=lott.choice(waende),
                 ziegel=lott.choice(ZIEGEL),dach=lott.choice(dach),hoehe=lott.uniform(*hoehe),achse=lott.uniform(.5,.6),
                 hoch=lott.uniform(.7,.95),laden=lott.random() < laden,**mehr)
        u += w
    zeilen[0] += 1
    b.draw(f'Häuserzeile {zeilen[0]:02d}',0,0,0)


def wuerfel(p, x, d, turn, w, l, n, holz='Holz', wand='Putz weiß'):
    """A white block of flats from the new quarter at the old riverside station."""
    q, k = Plot(p,x,d,boden(x,d),turn), .44
    q.block(0,0,n*k/2-.2,w,l,n*k+.4,wand)
    for side in range(4):
        if not q.faces(side*pi/2):
            continue
        span, tief = (l,w/2) if side%2 else (w,l/2)
        f, m = Plot(q,0,0,0,side*pi/2), max(2,round(span/.72))
        for j in range(n):
            for i in range(m):
                u = (i+.5)*span/m-span/2
                w_ = (.26,.17)[(i+j)%2]*span/m*1.25
                f.face([(u+a*(w_+.02),-tief-.012,j*k+c) for a,c in ((-1,.06),(1,.06),(1,.36),(-1,.36))],'Zink')
                f.face([(u+a*w_,-tief-.02,j*k+c) for a,c in ((-1,.08),(1,.08),(1,.34),(-1,.34))],lott.choice(('curtain','smoke','honey','cool','amber','curtain')))
                if side%2 == 0 and i%2 == j%2:
                    f.block(u,-tief-.15,j*k+.03,.8*span/m,.32,.035,'Beton')
                    f.block(u,-tief-.3,j*k+.12,.8*span/m,.02,.15,'Putz grau')
            f.block(0,-tief-.005,(j+1)*k-.02,span+.02,.03,.035,'Beton')
    q.block(0,0,n*k+.03,w+.08,l+.08,.07,'Beton')
    q.block(.12*w,.1*l,n*k+.24,.6*w,.56*l,.4,holz)
    for side in (0,1):
        f = Plot(q,.12*w,.1*l,0,side*pi/2 if q.faces(side*pi/2) else -pi/2)
        f.face([(a*.24*w,-(.28*l if side == 0 else .3*w)-.02,n*k+c) for a,c in ((-1,.1),(1,.1),(1,.38),(-1,.38))],'honey')
    q.block(.12*w,.1*l,n*k+.46,.7*w,.66*l,.05,'Beton')


def platte(p, x, d, turn, w, l, n, ton='c9774f', k=.335):
    """A slab of flats: tiled panels, rows of windows and loggias with coloured parapets."""
    q, h = Plot(p,x,d,boden(x,d),turn), n*k+.24
    q.block(0,0,h/2-.2,w,l,h+.4,'Beton')
    for side in range(4):
        if not q.faces(side*pi/2):
            continue
        span, tief = (l,w/2) if side%2 else (w,l/2)
        f, m = Plot(q,0,0,0,side*pi/2), max(2,round(span/.56))
        for i in range(m):
            u, s = (i+.5)*span/m-span/2, span/m
            loggia = side%2 == 0 and i%3 == 1
            for j in range(n):
                z = .24+j*k
                if loggia:
                    f.face([(u+a*.46*s,-tief-.012,z+c) for a,c in ((-1,.02),(1,.02),(1,k-.03),(-1,k-.03))],lott.choice(('smoke','reveal','smoke','honey')))
                    f.block(u,-tief-.05,z+.075,.94*s,.09,.15,ton)
                else:
                    f.face([(u+a*.33*s,-tief-.012,z+c) for a,c in ((-1,.07),(1,.07),(1,.27),(-1,.27))],'Zierputz')
                    f.face([(u+a*.28*s,-tief-.02,z+c) for a,c in ((-1,.09),(1,.09),(1,.25),(-1,.25))],lott.choice(SCHEIBEN))
        for j in range(1,n):
            f.block(0,-tief-.004,.24+j*k-.01,span,.012,.014,'Zink')
        f.block(0,-tief-.02,h-.03,span+.06,.06,.1,'Zink')
    for i in range(max(1,round(w/3.2))):
        u = (i+.5)*w/max(1,round(w/3.2))-w/2
        q.block(u,.1,h+.16,.8,.8,.34,'Beton')
        q.block(u,.1,h+.35,.88,.88,.05,'Zink')


# --- The convent of Our Lady --------------------------------------------------------------------------------------

group('11  •  Kloster Unser Lieben Frauen')
KL, GW, ZA = .09, 'Grauwacke', 'Dachziegel alt'
b = city_parts()
L = Plot(b,8.9,-4.4,boden(8.,-6.5),AXEL+.05,KL)      # u to the east from the west front, v to the north


def rundfenster(f, u, y, z0, z1, w, glas='smoke'):
    f.face([(u+a,y-.14,h) for a,h in rund(w+.9,z0-.4,z1+.45)],SH)
    f.face([(u+a,y-.28,h) for a,h in rund(w,z0,z1)],glas)


def bau(q, u0, u1, v0, v1, h, first, m=GW, ziegel=ZA, laengs=True):
    """A plain wing with a gabled roof, in real metres."""
    q.block((u0+u1)/2,(v0+v1)/2,h/2-2.,u1-u0,v1-v0,h+4.,m)
    r = Plot(q,(u0+u1)/2,(v0+v1)/2,0.,0. if laengs else pi/2)
    satteldach(r,*((u1-u0,v1-v0) if laengs else (v1-v0,u1-u0)),h,first-h,ziegel,m,.7,.5,SH)


bau(L,9.,46.,-5.4,5.4,17.,25.)
bau(L,46.,57.,-14.,14.,17.,25.,laengs=False)
bau(L,57.,66.,-5.4,5.4,16.,23.5)
lathe(L,66.,0,[(-3.,4.8),(12.,4.8),(12.,5.2),(12.6,5.2)],GW,16)
lathe(L,66.,0,[(12.6,5.3),(18.,.3)],ZA,16)
for s in (-1,1):
    L.block(27.5,s*7.6,2.,37.,4.6,13.,GW)
    L.face([(9.,s*10.4,8.4),(46.,s*10.4,8.4),(46.,s*5.4,12.6),(9.,s*5.4,12.6)][::s],ZA)
    f = Plot(L,0,0,0,pi if s > 0 else 0.)
    if f.faces():
        for i in range(6):
            rundfenster(f,-s*(12.4+6.2*i),-5.4,13.4,15.8,1.5,'amber')
            rundfenster(f,-s*(12.4+6.2*i),-9.9,4.,6.6,1.4)
        for c in (-3.,3.):
            rundfenster(f,-s*51.5+c,-14.,10.,14.,1.5,'amber')
        rundfenster(f,-s*51.5,-14.,18.,21.,1.4)
f = Plot(L,0,0,0,pi/2)
for a in (-.9,-.3,.3,.9):
    rundfenster(Plot(L,66.,0,0,pi/2+a),0,-4.8,5.6,9.6,1.3,'amber')
for v in (-9.6,9.6):
    rundfenster(f,v,-57.,7.,11.5,1.5,'amber')
bau(L,0.,10.,-5.6,5.6,28.,35.5)                        # the lower square tower with its gables
for a,y in ((pi/2,-10.),(pi,-5.6)):
    f = Plot(L,0,0,0,a)
    for c in (-2.6,2.6) if a < 2. else (-7.4,-2.6):
        for z in (19.,24.):
            rundfenster(f,c,y,z,z+3.,1.5)
rundfenster(Plot(L,0,0,0,pi/2),0,-10.,29.6,32.,1.3)
for s in (-1,1):                                         # and the two round ones beside it
    lathe(L,4.6,s*8.8,[(-3.,3.5),(37.,3.3)],GW,14)
    for z in (12.,24.,31.):
        lathe(L,4.6,s*8.8,[(z,3.6),(z+.7,3.6)],SH,14)
    lathe(L,4.6,s*8.8,[(36.8,3.8),(37.4,3.8)],SH,14)
    lathe(L,4.6,s*8.8,[(37.4,3.9),(46.,.25)],'Schiefer',14)
    lathe(L,4.6,s*8.8,[(45.8,.2),(46.6,.5),(47.2,.15),(48.8,.05)],'Gold',6)
    for k in range(8):
        f = Plot(L,4.6,s*8.8,0,k*pi/4)
        if f.faces():
            rundfenster(f,0,-3.25,32.6,35.8,1.2,'reveal')
            if k%2:
                rundfenster(f,0,-3.3,15.+2.*k%7,17.4+2.*k%7,.6,'reveal')
bau(L,4.,14.,14.,50.,15.,24.,laengs=False)              # the summer refectory, the cloister and its round well house
bau(L,14.,47.,43.,50.,9.,14.6)
bau(L,40.,47.,14.,43.,9.,14.6,laengs=False)
lathe(L,37.8,28.,[(-2.,4.1),(10.5,4.1),(10.5,4.5),(11.2,4.5)],GW,14)
lathe(L,37.8,28.,[(11.2,4.6),(20.,.2)],SA,14)
L.block(27.,28.,.4,25.,29.,.3,'Rasen')
f = Plot(L,0,0,0,pi/2)
for i in range(6):
    rundfenster(f,16.6+4.6*i,-47.,3.,6.6,1.6,'amber' if i%2 else 'smoke')
f = Plot(L,0,0,0,pi)
for i in range(8):
    rundfenster(f,-44.+4.2*i,-50.,3.,6.8,1.6,'smoke' if i%3 else 'amber')
for z in (4.,9.5):
    for c in (-11.6,-6.4):
        rundfenster(f,c,-50.,z,z+3.2,1.4,'amber' if c < -8 else 'smoke')
b.draw('Kloster Unser Lieben Frauen',0,0,0)
for u,v,w,l in ((33.,0.,70.,22.),(28.,31.,48.,40.)):
    X, D, _ = L.point(u,v)
    plots.reserve(X,D,w*KL,l*KL,L.turn,fixed=True)
    town.reserve(X,D,w*KL+.6,l*KL+.6,L.turn)

# --- The Green Citadel --------------------------------------------------------------------------------------------

group('12  •  Grüne Zitadelle')
bunt = Random(2005)
RAHMEN = ('f7f1e4','3f7fb8','e3a72f','5f9d5c','cf4a3c','f7f1e4','7a5a9c')


def welle_band(f, y, a, c, z, dick, m, takt=0., hub=.035):
    """A stripe that wanders up and down along a wall."""
    n = max(4,round((c-a)/.2))
    def at(i):
        u = lerp(a,c,i/n)
        return u, z+hub*sin(2.7*u+takt)+.5*hub*sin(6.1*u+2.*takt)
    for i in range(n):
        (u,h), (w,g) = at(i), at(i+1)
        f.face([(u,y,h),(w,y,g),(w,y,g+dick),(u,y,h+dick)],m)


def bunte_wand(f, y, a, c, h):
    """Dancing windows and wavy bands on a pink wall between a and c."""
    k = .42
    for j in range(int(h/k)):
        z = j*k
        if j:
            welle_band(f,y-.012,a,c,z-.03,.05,('Zitadelle dunkel','f7e9e2')[j%2],j*1.7)
        n = max(1,round((c-a)/.46))
        for i in range(n):
            u = lerp(a,c,(i+.5)/n)+bunt.uniform(-.06,.06)
            w, g, o = bunt.uniform(.17,.25), bunt.uniform(.18,.26), z+bunt.uniform(.06,.11)
            m = bunt.choice(RAHMEN)
            if j == 0:                               # shops behind tiled columns
                f.face([(u+t*.19,y-.02,s) for t,s in ((-1,.03),(1,.03),(1,.3),(-1,.3))],bunt.choice(('honey','amber','smoke')))
                f.vertical(u+.23,y-.06,0,.36,.035,bunt.choice(('Gold','3f7fb8','cf4a3c','5f9d5c')),n=7)
                continue
            if bunt.random() < .3:
                f.face([(u+t,y-.02,s) for t,s in rund(w+.07,o-.03,o+g+.05)],m)
                f.face([(u+t,y-.03,s) for t,s in rund(w,o,o+g)],bunt.choice(SCHEIBEN))
            else:
                f.face([(u+t*(w/2+.03),y-.02,s) for t,s in ((-1,o-.03),(1,o-.03),(1,o+g+.03),(-1,o+g+.03))],m)
                f.face([(u+t*w/2,y-.03,s) for t,s in ((-1,o),(1,o),(1,o+g),(-1,o+g))],bunt.choice(SCHEIBEN))
    welle_band(f,y-.02,a,c,h-.07,.17,'Zitadelle',.6,.05)


gruen = []                                           # places for the trees on its roofs
b = city_parts()
Z_ = 6.9, 5.9
G = Plot(b,*Z_,boden(*Z_)-.02,-.62)
for u,v,w,l,h in ((-1.35,-1.35,1.5,1.1,2.2),(.4,-1.42,2.,.95,1.8),(1.75,-1.25,.9,1.3,2.5),(1.7,.35,1.,1.9,2.9),(-1.75,.2,.8,2.,2.7),(0.,1.45,4.3,.95,3.1)):
    G.block(u,v,h/2-.2,w,l,h+.4,'Zitadelle')
    G.block(u,v,h+.02,w-.08,l-.08,.05,'Dachwiese')
    for side in range(4):
        f = Plot(G,u,v,0,side*pi/2)
        if f.faces():
            span, tief = (l,w/2) if side%2 else (w,l/2)
            bunte_wand(f,-tief,-span/2,span/2,h)
    for _ in range(max(2,round(w*l*1.7))):
        gruen.append((*G.point(u+bunt.uniform(-.4,.4)*w,v+bunt.uniform(-.36,.36)*l)[:2],h))
G.block(0,.1,.02,2.8,2.,.05,'Rasen')
for u,v,r,h in ((-1.95,-1.7,.36,3.25),(2.05,1.5,.4,3.75),(-.5,-1.55,.26,2.7)):       # towers with golden spheres
    lathe(G,u,v,[(-.2,r),(h,r*.96)],'Zitadelle',12)
    for k in range(int(h/.4)):
        lathe(G,u,v,[(.4*k+.32,r*1.02),(.4*k+.4,r*1.02)],('f7e9e2','Zitadelle dunkel')[k%2],12)
        f = Plot(G,u,v,0,k*pi/2*.7-.5)
        if f.faces():
            f.face([(t,-r*1.03,s) for t,s in rund(.15,.4*k+.09,.4*k+.31)],bunt.choice(SCHEIBEN))
    lathe(G,u,v,[(h,r*1.18),(h+.07,r*1.18)],'f7e9e2',12)
    lathe(G,u,v,[(h+.07,.1),(h+.14,.08)],'Gold',8)
    R = .74*r
    lathe(G,u,v,[(h+.12+R-R*cos(pi*i/8),max(.01,R*sin(pi*i/8))) for i in range(9)],'Gold',14)
for u,v in ((1.75,-1.75),(-1.7,1.1)):
    lathe(G,u,v,[(2.55+.16*(1-cos(pi*i/6)),max(.01,.16*sin(pi*i/6))) for i in range(7)],'Gold',10)
b.draw('Grüne Zitadelle',0,0,0)
stehen(*Z_,4.9,4.4,-.62)

# --- St John's and the old town hall ---------------------------------------------------------------------------------

group('13  •  Johanniskirche und Rathaus')
KJ = .1
b = city_parts()
J = Plot(b,18.9,-13.2,boden(17.,-16.),AXEL+.08,KJ)
bau(J,11.,46.,-11.5,11.5,17.,40.,SA,'Dachziegel alt')
bau(J,46.,57.,-5.8,5.8,15.5,27.,SA,'Dachziegel alt')
lathe(J,57.,0,[(-3.,5.8),(15.5,5.8),(15.5,6.4),(16.1,6.4)],SA,8,pi/8)
lathe(J,57.,0,[(16.1,6.5),(27.,.2)],'Dachziegel alt',8,pi/8)
for s in (-1,1):
    f = Plot(J,0,0,0,pi if s > 0 else 0.)
    if f.faces():
        for i in range(5):
            masswerk(f,-s*(15.+6.6*i),-11.5,4.,14.6,3.,2.6,'amber' if i%2 else 'smoke',pfosten=2)
        for i in range(6):
            strebe(f,-s*(11.8+6.6*i),-11.5,2.,14.,1.3,2)
        for i in range(2):
            masswerk(f,-s*(49.+5.*i),-5.8,4.,13.,2.,2.,'amber')
f = Plot(J,0,0,0,pi/2)
for v in (-8.6,8.6):
    masswerk(f,v,-46.,4.,14.,2.6,2.4,'smoke')
for k in range(-1,2):
    masswerk(Plot(J,57.,0,0,pi/2+k*pi/4),0,-5.8*cos(pi/8),4.,13.,2.,2.,'amber')
J.block(5.5,0.,19.,10.4,10.,42.,SA)
for s in (-1,1):
    q = Plot(J,5.5,s*7.4)
    q.block(0,0,21.,10.6,10.6,46.,SA)
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        if f.faces():
            for z in (14.,26.,36.,43.6):
                f.block(0,-5.35,z,11.2,.7,.7,SH)
            for t in (-1,1):
                masswerk(f,t*2.2,-5.3,28.,34.,1.7,1.6,'smoke')
                masswerk(f,t*2.2,-5.3,37.4,42.6,1.7,1.6,'smoke')
    if s < 0:                                          # the south tower with its lookout under a copper cap
        lathe(q,0,0,[(44.,5.2),(52.,5.)],SA,8,pi/8)
        for k in range(8):
            f = Plot(q,0,0,0,k*pi/4)
            if f.faces():
                rundfenster(f,0,-4.7,46.,50.4,1.8,'reveal')
                f.block(0,-5.9,53.2,4.6,.25,.3,SH)
        lathe(q,0,0,[(51.6,5.2),(52.,6.2),(52.6,6.2)],SH,8,pi/8)
        lathe(q,0,0,[(52.6,5.3),(54.4,5.),(56.4,3.2),(57.4,2.1),(58.,1.9)],'Kupfer',8,pi/8)
        lathe(q,0,0,[(58.,1.6),(61.4,1.6)],SH,8,pi/8)
        lathe(q,0,0,[(61.4,2.3),(62.2,1.5),(68.,.15)],'Kupfer',8,pi/8)
        lathe(q,0,0,[(67.8,.2),(68.4,.6),(69.,.15),(70.4,.05)],'Gold',6)
    else:
        q.block(0,0,44.6,11.4,11.4,.8,SH)
        rings(q,[[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)] for r,z in ((5.6,45.),(5.6,45.3),(.3,55.))],'Schiefer')
        lathe(q,0,0,[(54.6,.4),(55.4,.6),(56.,.2),(57.4,.05)],'Gold',6)
X, D, _ = J.point(30.,0.)
stehen(X,D,6.8,2.7,J.turn)
q, h = haus(b,20.9,-6.6,boden(20.9,-6.6),-.62,5.2,2.2,2,wand='Putz lachs',dach='walm',ziegel='Dachziegel',hoehe=.6,achse=.58,hoch=.95,risalit=1.4,kamine=2)
lathe(q,0,0,[(h+.9,.26),(h+1.3,.26),(h+1.32,.32),(h+1.42,.3),(h+1.62,.14),(h+1.95,.02)],'Kupfer',8,pi/8)
stehen(20.9,-6.6,5.4,2.4,-.62)
b.draw('Johanniskirche und Altes Rathaus',0,0,0)

# --- Bridges ------------------------------------------------------------------------------------------------------

group('14  •  Hubbrücke und Sternbrücke')
ST = 'Stahl schwarz'
for name,glas,licht in (('Elbblau','41526d','357fff'),('Elbrot','943534','ff392c'),
                        ('Bordlicht','fff5dd','ffcf7e'),('Grünlicht','2f9781','4af4aa')):
    bs = surface(name,glas,.27).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(licht)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.43,day=.04,evening=.8,dusk=2.7,night=4.1)[phase],frame)


def gittermast(q, u, v, z0, z1, a, c, n, r=.034):
    """A lattice column, a x c on plan."""
    ecken = [(u+i*a/2,v+j*c/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for x,y in ecken:
        q.block(x,y,(z0+z1)/2,2*r,2*r,z1-z0,ST)
    zs = steps(z0,z1,(z1-z0)/n)
    for (x,y),(X,Y) in zip(ecken,ecken[1:]+ecken[:1]):
        for i,(s,e) in enumerate(zip(zs,zs[1:])):
            q.tube((x,y,e),(X,Y,e),.55*r,ST,n=3)
            q.tube(*(((x,y,s),(X,Y,e)) if i%2 else ((X,Y,s),(x,y,e))),.55*r,ST,n=3)


def fachwerk(q, v, us, unten, oben, r=.036):
    """One truss wall. Its top chord follows oben(u)."""
    for i,(a,c) in enumerate(zip(us,us[1:])):
        q.tube((a,v,unten),(c,v,unten),r,ST,n=4)
        q.tube((a,v,oben(a)),(c,v,oben(c)),1.2*r,ST,n=4)
        q.tube(*(((a,v,oben(a)),(c,v,unten)) if i < len(us)//2 else ((a,v,unten),(c,v,oben(c)))),.62*r,ST,n=4)
    for u in us:
        q.tube((u,v,unten),(u,v,oben(u)),.8*r,ST,n=4)


def gelaender(p, pts, h=.28, tat=.3, m='Eisen'):
    """A railing through (x, d, z) points."""
    for (x,y,z),(X,Y,Z) in zip(pts,pts[1:]):
        n = hypot(X-x,Y-y)
        for k,r in ((1.,.013),(.5,.007)):
            p.tube((x,y,z+k*h),(X,Y,Z+k*h),r,m,n=3)
        k = max(1,round(n/tat))
        for i in range(k):
            p.block(lerp(x,X,i/k),lerp(y,Y,i/k),lerp(z,Z,i/k)+h/2,.014,.014,h,m)


b = city_parts()
FB, PORTALE = .66, (.95,10.55)
H = Plot(b,*UFER.at(station(-5.4),.3)[:2],0.,radians(-115.))     # u across to the park, v downstream
for u in (*PORTALE,15.7):                                   # piers with cutwaters
    g, w = H.point(u,0)[:2], .5
    rings(H,[[(u-w*k,-1.,z),(u,-1.45*k,z),(u+w*k,-1.,z),(u+w*k,1.,z),(u,1.45*k,z),(u-w*k,1.,z)] for z,k in ((-1.7,1.1),(.3,1.),(.42,1.))],'Kaistein')
    H.block(u,0,.47,1.1,2.1,.1,'Kaistein hell')
for u0,u1,bogen in ((1.3,10.2,.86),(10.9,15.6,0.)):         # the lift span with its bowed top, then the fixed one
    us = steps(u0,u1,.9)
    def oben(u):
        return FB+.66+bogen*(1-((u-(u0+u1)/2)/((u1-u0)/2))**2)
    for v in (-.44,.44):
        fachwerk(H,v,us,FB-.03,oben)
        if bogen:
            # The installation runs along the two sides of the moving span.
            # At this scale the red and blue resolve as broken lines of light.
            s = 1 if v > 0 else -1
            for i,(a,c) in enumerate(zip(us,us[1:])):
                d = v+.05*s
                m = 'Elbblau' if (i < len(us)//2) == (s == 1) else 'Elbrot'
                for j in range(4):
                    u = a+(.08+.216*j)*(c-a)
                    h = .19+.043*((i+2*j)%3)
                    H.tube((u,d,FB+.085),(u,d,FB+h),.019,m,n=5)
                    H.tube((u,d,FB+h),(u+.118,d,FB+h),.019,m,n=5)
                    if (i+j)%3:
                        H.tube((u+.118,d,FB+h),(u+.118,d,FB+.1),.019,m,n=5)
                H.tube((a,d,FB+.053),(c,d,FB+.053),.02,ST,n=5)
    for i,u in enumerate(us):
        H.block(u,0,FB-.07,.06,.92,.07,ST)
        if 0 < i < len(us)-1 and bogen:
            H.tube((u,-.44,oben(u)),(u,.44,oben(u)),.024,ST,n=4)
            e = us[i+1] if i < len(us)-2 else us[i-1]
            H.tube((u,-.44,oben(u)),(e,.44,oben(e)),.017,ST,n=3)
H.block(7.6,0,FB,17.,.74,.045,'Holz')
for v in (-.37,.37):
    gelaender(H,[(u,v,FB+.02) for u in steps(-.7,15.9,1.8)],.25,.45,ST)
for u in PORTALE:
    for s in (-1,1):
        gittermast(H,u,s*.68,.5,3.62,.52,.26,8)
        H.tube((u,s*.68-.05,3.98),(u,s*.68+.05,3.98),.27,ST,n=14)         # sheaves for the cables
        H.tube((u,s*.68-.06,3.98),(u,s*.68+.06,3.98),.07,'Zink',n=8)
        H.block(u,s*.68,2.35,.3,.16,.62,'Zink')                           # counterweight
        e = 1 if u < 5 else -1
        H.tube((u+e*.27,s*.62,3.98),(u+e*.32,s*.46,FB+.7),.012,'Eisen',n=3)
    for w in (-.22,.22):
        fachwerk(Plot(H,u+w,0,0,pi/2),0,steps(-.68,.68,.34),3.2,lambda u: 3.62,.03)
    H.block(u,0,3.68,.72,1.86,.09,ST)
    H.block(u,0,3.96,.44,.8,.5,'Zink')
    satteldach(Plot(H,u,0,0,pi/2),.8,.44,4.21,.15,'Schiefer','Zink',.05,.05,ST)
    for a in (0,pi/2,pi,-pi/2):
        f = Plot(H,u,0,0,a)
        if f.faces():
            y = -.4 if a in (0,pi) else -.22
            f.face([(c,y-.012,z) for c,z in ((-.12,3.9),(.12,3.9),(.12,4.1),(-.12,4.1))],'honey')
H.block(-.7,0,.3,.9,1.2,.6,'Kaistein')                       # the end on the quay, with its steps
for i in range(7):
    H.block(-.7,.7+.13*i,(FB-.09*(i+1))/2,.72,.13,FB-.09*(i+1),'Kaistein hell')
rings(H,[[(15.8,-.75,z0),(18.6,-1.1,z1),(18.6,1.1,z1),(15.8,.75,z0)] for z0,z1 in ((-.5,-.5),(FB-.02,.06))],'Kies')
b.draw('Hubbrücke',0,0,0)
X, D, _ = H.point(16.6,0)
plots.reserve(X,D,5.6,2.6,H.turn,fixed=True)

b = city_parts()                                             # Sternbrücke: a tied arch over the whole river
N = Plot(b,*UFER.at(station(-17.6),.3)[:2],0.,radians(-119.))
for u0,u1,z in ((-4.8,-.2,.0),(-.2,16.4,0.),(16.4,21.,0.)):
    N.block((u0+u1)/2,0,.62,u1-u0,2.,.14,'Stahl hell')
    N.block((u0+u1)/2,0,.7,u1-u0,1.24,.03,'Asphalt')
for u in (.9,14.9):
    N.block(u,0,-.4,.7,2.2,1.9,'Kaistein')
for v in (-.86,.86):
    def rippe(u):
        return .66+2.45*(1-((u-7.9)/7.)**2)
    us = steps(.9,14.9,.7)
    for a,c in zip(us,us[1:]):
        N.tube((a,v,rippe(a)),(c,v,rippe(c)),.095,'Stahl hell',n=6)
    for u in us[2:-2]:
        N.tube((u,v,.66),(u,v,rippe(u)),.016,'Stahl hell',n=4)
    gelaender(N,[(u,v*1.1,.68) for u in steps(-4.8,21.,2.)],.24,.5,'Stahl hell')
for u in (3.,5.6,7.9,10.2,12.8):
    N.tube((u,-.86,rippe(u)),(u,.86,rippe(u)),.05,'Stahl hell',n=5)
b.draw('Sternbrücke',0,0,0)
for u,v,m,r in ((3.6,.32,'e9e6df',0),(8.8,-.32,'a63a32',1),(11.6,.32,'34506b',0)):
    X, D, _ = N.point(u,v)
    saloon('Auto',X,D,.72,.86,N.turn+(pi if r else 0.),m)

# --- Between the wall and the first streets -------------------------------------------------------------------------

group('15  •  Kreuzgang, Fürstenwall und Elbbahnhof')
b = city_parts()
C = Plot(b,*K.point(0,0)[:2],terrasse(-4.),AXEL,KS)          # the cloister on the south side of the cathedral
bau(C,63.,74.9,-58.,-24.,11.,22.,SA,'Dachziegel alt',False)
bau(C,14.,75.,-64.,-52.,10.,21.,SA,'Dachziegel alt')
f = Plot(C,0,0,0,pi/2)
for i in range(1,6):
    masswerk(f,-54.+5.3*i,-75.,3.,8.4,2.4,1.8,'amber' if i%3 else 'smoke',b=.4)
for v in (-61.,-55.):
    masswerk(f,v,-75.,3.,8.4,2.,1.8,'smoke',b=.4)
for i in range(5):
    strebe(f,-51.3+5.3*i,-75.,1.4,8.4,1.1,1)
b.draw('Domkreuzgang',0,0,0)
for u,v,w,l in ((69.,-41.,13.,36.),(44.,-58.,63.,13.)):
    X, D, _ = K.point(u,v)
    stehen(X,D,w*KS,l*KS,AXEL)

b = city_parts()                                             # two towers of the old town wall
for x,r,h,m in ((1.5,.42,1.55,'Klinker'),(8.4,.46,1.9,'Bruchstein')):
    X, D, t_ = ufer(x,MAUER+.5)
    z = terrasse(X)
    lathe(b,X,D,[(-.3,r*1.06),(z+.5*h,r)],'Bruchstein',14)
    lathe(b,X,D,[(z+.5*h,r),(z+h,.97*r)],m,14)
    lathe(b,X,D,[(z+h-.12,r),(z+h-.05,1.16*r),(z+h+.05,1.16*r)],SH,14)
    lathe(b,X,D,[(z+h+.05,1.2*r),(z+h+1.5*r+.5,.03)],'Dachziegel',14)
    lathe(b,X,D,[(z+h+1.5*r+.44,.03),(z+h+1.5*r+.54,.06),(z+h+1.5*r+.72,.01)],'Gold',6)
    for k in range(5):
        f = Plot(b,X,D,0,t_+(k-2)*.7)
        if f.faces():
            for c in (.3,.62,.84):
                f.face([(u,-r*1.012,s) for u,s in rund(.13,z+c*h-.13,z+c*h+.1)],'honey' if (k+int(9*c))%3 == 0 else 'reveal')
    plots.reserve(X,D,1.5,1.5,0.,fixed=True)
b.draw('Türme im Fürstenwall',0,0,0)

b = city_parts()
for x,o,w,l,n,holz,wand in ((-9.3,2.6,2.1,1.9,4,'Holz','Putz weiß'),(-12.1,2.7,2.3,1.9,5,'Zink','Zierputz'),(-15.,2.6,2.2,1.9,4,'Klinker','Putz weiß'),
                            (-18.1,2.6,2.4,1.9,5,'Holz','Putz grau'),(-21.4,2.6,2.3,1.9,4,'Zink','Putz weiß'),(-24.6,2.6,2.3,1.9,4,'Holz','Zierputz')):
    X, D, t_ = ufer(x,MAUER+o)
    if stehen(X,D,w,l,t_):
        wuerfel(b,X,D,t_,w,l,n,holz,wand)
b.draw('Elbbahnhof',0,0,0)
zeile(-15.6,8.6,-.3,8.6,(4,4,5),2.3,dach=('mansard','sattel','mansard'))
zeile(-20.6,12.6,-.16,5.,(4,4),1.9,dach=('mansard','sattel'))

b = city_parts()                                             # palaces on the far side of the cathedral square
for x,d,t_,w,l,m,r in ((6.1,10.8,-.62,4.4,2.,'Putz gelb',1.3),(10.6,7.4,-.62,3.2,1.9,'Putz weiß',1.),(10.75,.85,.96,3.4,1.9,'Putz creme',1.1)):
    if stehen(x,d,w,l,t_):
        haus(b,x,d,boden(x,d),t_,w,l,2,wand=m,dach='mansard',ziegel='Dachziegel',hoehe=.56,achse=.5,hoch=.7,risalit=r,kamine=3)
b.draw('Palais am Domplatz',0,0,0)

b = city_parts()                                             # a slab of ten storeys at the old market, and one farther up
for x,d,w,l,ton in ((16.3,-3.,5.4,1.5,'c9774f'),):
    if stehen(x,d,w,l,-.62):
        platte(b,x,d,-.62,w,l,10,ton)
b.draw('Plattenbau am Alten Markt',0,0,0)

# --- Lawns, paths and the square -----------------------------------------------------------------------------------

group('16  •  Domplatz und Wege')


def rasen(ecken, m='Rasen', z=.035, name='Continuous park'):
    """A lawn with rounded corners, draped on the ground. Give a convex outline, counterclockwise."""
    kante = list(ecken)
    for t in (.1,.25):
        kante = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kante,kante[1:]+kante[:1]) for k in (t,1-t)]
    kante = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kante,kante[1:]+kante[:1])
             for k in steps(0.,1.,.6/max(.1,hypot(b[0]-a[0],b[1]-a[1])))[:-1]]
    n, mitte = len(kante), [sum(q[i] for q in kante)/len(kante) for i in (0,1)]
    vs = [xyz(x,d,boden(x,d)-.1) for x,d in kante]
    for t in (1.,.8,.6,.4,.2):
        vs += [xyz(x,d,boden(x,d)+z) for x,d in ((lerp(mitte[0],x,t),lerp(mitte[1],d,t)) for x,d in kante)]
    vs.append(xyz(*mitte,boden(*mitte)+z))
    fs = [(r*n+k,r*n+(k+1)%n,(r+1)*n+(k+1)%n,(r+1)*n+k) for r in range(5) for k in range(n)]
    mesh(name,vs,fs+[(5*n+k,5*n+(k+1)%n,6*n) for k in range(n)],m,True)


wege = []


def weg(points, halb, m='Kies', z=.05, name='Towpath'):
    """A path along a line, halb metres to either side."""
    way = Lauf(points)
    wege.append((way,halb))
    vs = [xyz(x,d,boden(x,d)+h) for s in steps(0.,way.length,.55) for o,h in ((halb,-.08),(halb,z),(0.,z),(-halb,z),(-halb,-.08))
          for x,d in (way.at(s,o)[:2],)]
    mesh(name,vs,[(5*i+j,5*i+5+j,5*i+6+j,5*i+1+j) for i in range(len(vs)//5-1) for j in range(4)],m,True)


def feld(u0, u1, v0, v1, turn=AXEL+pi/2, um=(0.,0.)):
    """The corners of a rectangle on the axes of the square, whose u runs north."""
    c, s = cos(turn), sin(turn)
    return [(um[0]+u*c-v*s,um[1]+u*s+v*c) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]


PLATZ = 4.3,-.9                                       # the middle of the cathedral square
surface('Platten','cfc6b6',.8,texture=('aba292',(1.4,1.4,1.4),.008))
city_paving(material('Platten'),.62,.62,AXEL)
rasen(feld(-1.5,2.7,-2.,1.8,um=PLATZ),'Platten',.03,'Road bed')
surface('Strahl','f2f7f8',.15)
surface('Sprühwasser','b0d4e1',.3,glow=.38)
b = city_parts()
strahlen = [(u,v) for u in (-.7,.1,.9,1.7) for v in (-1.3,-.5,.3)]
for u,v in strahlen:
    X, D = feld(u,u,v,v,um=PLATZ)[0]
    z = boden(X,D)
    b.block(X,D,z+.035,.2,.2,.02,'Zink')
    h = .47+.17*cos(3*u-2*v)+.23*cos(u+v)
    lathe(b,X,D,[(z+.04,.029),(z+h*.6,.018),(z+h*.95,.052),(z+h,.019)],'Sprühwasser',7)
    lathe(b,X,D,[(z+.04,.078),(z+.12,.048),(z+.28,.027)],'Strahl',6)
    for i in range(5):
        a = 2*pi*i/5+u
        b.tube((X+.048*cos(a),D+.048*sin(a),z+h*.94),
               (X+.11*cos(a),D+.11*sin(a),z+h*(.81+.081*sin(i-v))),.013,'Strahl',.006,n=4)
    lathe(b,X,D,[(z+.046,.096),(z+.062,.096)],'Bordlicht',9)
b.draw('Wasserspiel auf dem Domplatz',0,0,0)
# Lawns: the garden round the choir, along the wall, at the convent, in the west and at St John's.
for ecken in ([ufer(x,o)[:2] for x,o in ((-.4,5.),(-5.6,5.),(-5.4,5.6),(-1.2,6.6))],
              [ufer(x,o)[:2] for x,o in ((6.6,5.1),(2.6,5.1),(2.4,6.6),(6.,7.))],[(5.2,4.4),(6.6,1.8),(7.4,2.2),(6.2,4.8)],
              [ufer(x,o)[:2] for x,o in ((11.4,5.2),(8.,5.2),(8.,6.8),(11.4,6.8))],
              [ufer(x,o)[:2] for x,o in ((17.6,5.2),(12.6,5.2),(12.6,10.),(17.6,9.))],
              [ufer(x,o)[:2] for x,o in ((25.,5.2),(20.,5.2),(20.,8.),(25.,8.))],
              [ufer(x,o)[:2] for x,o in ((-6.6,5.1),(-9.6,5.1),(-9.6,5.9),(-6.6,8.))],
              [(9.2,3.2),(11.2,1.6),(11.9,3.2),(10.4,5.2)],[(13.1,-8.6),(14.3,-9.6),(14.8,-7.3),(13.3,-6.3)]):
    rasen(ecken)
for x in (-11.,-13.9,-16.9,-20.,-23.4):                # green between the new flats
    rasen([ufer(x+o,q)[:2] for o,q in ((.5,5.),(-.35,5.),(-.35,8.4),(.5,8.4))])
weg([ufer(x,MAUER+.62)[:2] for x in steps(27.,-6.,3.)],.26,'Kies',.06)
ALLEE = [(13.66,17.6),(13.3,9.),(13.3,3.),(12.95,-.8),(12.8,-2.8),(13.7,-4.5),(17.,-6.9),(22.,-10.4),(28.,-14.6),(40.,-23.)]
weg(ALLEE,.78,'Pflaster',.05,'Road bed')
weg(ALLEE,.56,'Asphalt',.075,'Road bed')
for o in (-.3,-.12,.12,.3):                            # the tram lines in it
    weg([Lauf(ALLEE).at(s,o)[:2] for s in steps(0.,Lauf(ALLEE).length,1.2)],.013,'Zink',.09,'Road bed')


def strassenbahn(p, x, d, turn, wagen=3):
    """A low-floor tram of the city, white over green."""
    q = Plot(p,x,d,boden(x,d)+.04,turn)
    for i in range(wagen):
        u = (i-(wagen-1)/2)*1.02
        q.block(u,0,.13,.98,.42,.18,'3f8f5c')
        q.block(u,0,.33,.98,.42,.22,'smoke')
        q.block(u,0,.33,.99,.3,.2,'honey')
        q.block(u,0,.47,.98,.42,.08,'Putz weiß')
        for a in (-.3,0.,.3):
            for s in (-1,1):
                q.block(u+a,s*.205,.33,.05,.02,.22,'Putz weiß')
        q.block(u,0,.05,.6,.34,.08,'Eisen')
        if i < wagen-1:
            q.block(u+.51,0,.3,.06,.36,.36,'Eisen')
    for a,c in (((0,0,.51),(.14,0,.66)),((.14,0,.66),(0,0,.8)),((0,-.14,.8),(0,.14,.8))):
        q.tube(a,c,.01,'Eisen',n=4)


b = city_parts()
a_, d_, h_ = Lauf(ALLEE).at(Lauf(ALLEE).near(17.2,-7.)[1],.21)
strassenbahn(b,a_,d_,h_)
for i,(x,d) in enumerate(((16.2,-9.7),(17.3,-9.3),(15.3,-9.),(16.4,-8.6),(18.3,-9.9),(15.3,-7.8))):          # stalls on the old market
    q = Plot(b,x,d,boden(x,d)+.02,-.5)
    for a in (-.36,.36):
        for c in (-.22,.22):
            q.block(a,c,.27,.025,.025,.54,'Zierputz')
    q.block(0,-.06,.2,.74,.34,.05,'Holz')
    for k in range(5):
        q.block(-.28+.14*k,-.08,.25,.12,.26,.07,lott.choice(('c9503f','e2ad55','7f9a4d','d8587a','8a5a86')))
        u = -.4+.16*k
        for s in (-1,1):
            v = [(u,s*.32,.46),(u+.16,s*.32,.46),(u+.16,0,.68),(u,0,.68)]
            q.face(v if s < 0 else v[::-1],(('b8483a','35557a','5e7f63')[i%3],'f4eee0')[k%2])
b.draw('Straßenbahn und Marktstände',0,0,0)

# The path along the shore of the park, the one from the bridge to the temple, and the lake.
def strand(x, t):
    """A point t metres in from the shore of the park, across from the quay at x."""
    return UFER.at(station(x),-BREITE-t)[:2]


weg([strand(x,3.6+.3*sin(.5*x)) for x in steps(-26.,42.,3.4)],.36)
weg([H.point(18.2,0)[:2],strand(-1.4,6.4),strand(2.4,9.),strand(8.,13.6),strand(17.,15.4),strand(30.,13.)],.4)
weg([strand(-1.4,6.2),strand(-6.,12.),strand(-8.,20.),strand(-9.,34.)],.34)
weg([strand(2.6,9.2),strand(5.6,16.),strand(2.4,20.),strand(-6.4,20.)],.3)
a, d, l, w, k = SEE
vs = [xyz(a,d,-.235)]+[xyz(a+cos(k)*u-sin(k)*v,d+sin(k)*u+cos(k)*v,-.235+.004*sin(9*i))
                       for i in range(40) for r in (1.16-.06*sin(3*(pi*i/20)+1.),) for u,v in ((r*l*cos(pi*i/20),r*w*sin(pi*i/20)),)]
mesh('Adolf-Mittag-See',vs,[(0,1+i,1+(i+1)%40) for i in range(40)],'Fjord',True)


def wiese(x, d, rand=.12):
    """Whether a point of the park is grass: no path, no lake, no building."""
    return (see(x,d) > 1.16 and plots.fits(x,d,2*rand,2*rand) and -UFER.near(x,d)[0]-BREITE > 2.9
            and all(abs(w.near(x,d)[0]) > halb+rand for w,halb in wege))


# --- On the quay ----------------------------------------------------------------------------------------------------

group('17  •  Elbuferpromenade')


def laterne(p, x, d, z, h=1.2, watt=0., r=.07, m='Eisen'):
    """A street lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.09*h,.04,m,.026,8)
    p.vertical(x,d,z+.09*h,z+.88*h,.018,m,.012,6)
    lathe(p,x,d,[(z+.86*h,.35*r),(z+.89*h,.85*r),(z+.89*h+1.15*r,r),(z+.89*h+1.9*r,.75*r)],'opal',8)
    lathe(p,x,d,[(z+.89*h+1.9*r,1.1*r),(z+.89*h+2.5*r,.3*r)],m,8)
    if watt:
        lichter.append(((x,d-.02,z+.84*h),watt))


def bank(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.11,.42,.13,.025,'Holz')
    q.block(0,.07,.2,.42,.02,.1,'Holz')
    for u in (-.15,.15):
        q.block(u,0,.05,.03,.13,.1,'Eisen')


b = city_parts()
gelaender(b,[(*ufer(x,.16)[:2],.06) for x in steps(-26.,-6.3,1.7)],.27,.5)
gelaender(b,[(*ufer(x,.16)[:2],.06) for x in steps(-4.6,26.,1.7)],.27,.36)
for x in steps(-24.,24.,2.4):
    if not -7.2 < x < -4.:
        X, D, t_ = ufer(x+.9,.62)
        bank(b,X,D,.01,t_+pi)
b.draw('Geländer und Bänke',0,0,0)
for x,o,l_,m in ((-14.,2.2,1,'e9e6df'),(-9.6,3.25,-1,'a63a32'),(-2.6,2.2,1,'34506b'),(.9,3.25,-1,'e9e6df'),(3.4,2.2,1,'2d3136'),(6.2,3.25,-1,'c9b48a'),
                 (9.4,2.2,1,'8f959b'),(13.,3.25,-1,'a63a32'),(17.4,2.2,1,'e9e6df'),(20.4,3.25,-1,'5d7f5a'),(-20.6,3.25,-1,'e9e6df')):
    X, D, t_ = ufer(x,o)
    saloon('Auto',X,D,.03,.92,t_+(0. if l_ > 0 else pi),m)

# --- On the river -----------------------------------------------------------------------------------------------------

group('18  •  Schiffe und Buhnen')
liv = Random(1866)


def rumpf(q, l, b_, z0, z1, m, bug=.2, eng=.95):
    """A hull along u with its bow at +u."""
    plan = ((-.5,-.36),(-.46,-.5),(.5-bug,-.5),(.5-.42*bug,-.3),(.5,0),(.5-.42*bug,.3),(.5-bug,.5),(-.46,.5),(-.5,.36))
    rings(q,[[(l*u*k,b_*v*k,z) for u,v in plan] for z,k in ((z0,eng),(z1,1.))],m)


def auf(p, x, o, z=0., kurs=0.):
    """A plot on the water o metres off the quay at x, its bow upstream."""
    a, d, h = UFER.at(station(x),-o)
    return Plot(p,a,d,WASSER+z,h+kurs)


def flagge(q, u, v, z, farben, w=.34):
    q.vertical(u,v,z,z+.42,.01,'Zierputz',n=5)
    for i,m in enumerate(farben):
        q.block(u-w/2,v,z+.38-.07*i,w,.012,.07,m)


b = city_parts()
q = auf(b,5.4,6.6,kurs=.02)                             # a motor barge on its way up to Bohemia
rumpf(q,8.6,1.05,-.25,.1,'8e3b2e',.12)
rumpf(q,8.6,1.07,.1,.3,'2c3440',.12,1.)
rumpf(q,8.5,1.,.3,.33,'8f959b',.12,1.)
q.block(.55,0,.42,6.2,.84,.2,'39465a')
for i in range(12):
    u = -2.3+.52*i
    rings(q,[[(u-.25,-.44*k,z),(u+.25,-.44*k,z),(u+.25,.44*k,z),(u-.25,.44*k,z)] for z,k in ((.52,1.),(.56,1.),(.63,.5),(.65,.05))],('Zink','Beton')[i%2])
q.block(-3.3,0,.52,1.3,.86,.42,'Putz weiß')
q.block(-3.1,0,.86,.62,.62,.3,'Putz weiß')
q.block(-3.1,0,.9,.64,.64,.15,'honey')
q.block(-3.1,0,1.03,.76,.74,.05,'39465a')
q.block(-3.3,0,.55,1.32,.88,.12,'smoke')
q.vertical(-3.1,0,1.05,1.5,.014,'Zierputz',n=5)
q.block(-3.1,0,1.36,.03,.34,.02,'Zierputz')
q.block(3.75,0,.44,.3,.36,.2,'39465a')
for s in (-1,1):
    q.block(-3.1,s*.351,1.09,.092,.065,.075,'Grünlicht' if s < 0 else 'Elbrot')
    for i in range(6):
        u = -1.96+i*.99
        q.tube((u,s*.498,.52),(u+.18,s*.502,.52),.022,'Bordlicht',n=5)
        q.tube((u,s*.536,.34),(u+.035,s*.542,.114),.056,ST,n=6)
q.vertical(-3.1,0,1.47,1.55,.042,'Bordlicht',n=6)
lichter.append((q.point(-2.49,-.225,1.11),1.6))
flagge(q,-4.1,0,.34,('2b2b2d','b8372f','e8b93c'))
FLOTTE = .18,9.15
q = auf(b,*FLOTTE,kurs=pi+.05)                        # an excursion boat of the white fleet
rumpf(q,4.6,.92,-.18,.22,'Putz weiß',.24)
q.block(-.2,0,.24,3.5,.94,.03,'3f6a8f')
q.block(-.3,0,.4,3.1,.78,.3,'honey')
for i in range(9):
    for s in (-1,1):
        q.block(-1.75+.37*i,s*.39,.4,.04,.02,.3,'Putz weiß')
q.block(-.3,0,.57,3.3,.88,.05,'Putz weiß')
gelaender(q,[(-1.9,-.42,.59),(1.2,-.42,.59),(1.2,.42,.59),(-1.9,.42,.59),(-1.9,-.42,.59)],.18,.4,'Putz weiß')
q.block(1.,0,.76,.5,.56,.32,'Putz weiß')
q.block(1.01,0,.8,.52,.58,.14,'smoke')
for i in range(7):
    u,v = -1.6+.36*i,(-1)**i*.2
    q.block(u,v,.66,.12,.2,.13,liv.choice(('b8483a','3f6a8f','e2ad55','5e7f63')))
    q.vertical(u,v,.723,.826,.044,'ebad87',.05,n=6)
    q.vertical(u,v,.809,.858,.054,'45372b' if i%3 else 'Putz weiß',.03,n=6)
for s in (-1,1):
    for u in (-1.84,-.75,.34):
        q.vertical(u,.392*s,.586,1.062,.018,'Zierputz',n=5)
    for j in range(6):
        a = -1.91+j*.39
        q.face([(a,0.,1.199),(a+.39,0.,1.199),(a+.39,s*.461,1.04),(a,s*.461,1.04)][::s],
               '35557a' if j%2 else 'Putz weiß')
        q.vertical(a+.19,.455*s,.971,1.045,.028,'Bordlicht',n=6)
lichter.append((q.point(-.6,0,.921),.76))
flagge(q,-2.1,0,.24,('2b2b2d','b8372f','e8b93c'),.28)
for x,o,l_,kurs,m,n in ((-2.8,2.4,1.5,.1,'c9503f',1),(1.8,3.,1.5,pi-.06,'e2ad55',1),(12.4,9.2,1.6,.05,'3f6a8f',2),(14.6,10.6,1.5,.1,'c9503f',1),
                        (-13.6,8.,1.6,pi,'e2ad55',2),(-20.4,6.,1.6,.05,'5e7f63',1)):
    q = auf(b,x,o,kurs=kurs)                            # canoes
    rings(q,[[(l_/2*c*k,.11*s_*k,z) for c,s_ in ((-1,0),(-.6,-.8),(0,-1),(.6,-.8),(1,0),(.6,.8),(0,1),(-.6,.8))] for z,k in ((-.05,.85),(.09,1.),(.1,.7))],m)
    for i in range(n):
        u = (i-(n-1)/2)*.6
        q.vertical(u,0,.06,.28,.05,liv.choice(('f1e6d2','3f6a8f','b8483a')),.065,6)
        q.vertical(u,0,.28,.4,.03,'ebad87',.045,6)
        q.tube((u+.04,-.36,.12),(u+.1,.36,.3),.009,'Zierputz',n=3)
q = auf(b,9.8,.95)                                       # the landing stage and its boat
q.block(0,0,.08,3.4,.8,.18,'Holz')
for u in (-1.5,0.,1.5):
    q.vertical(u,-.34,-.3,.62,.035,'Eisen',n=6)
q.block(.9,.05,.36,.9,.56,.36,'Putz weiß')
q.block(.9,.05,.38,.92,.58,.16,'honey')
q.block(.9,.05,.57,1.1,.76,.05,'3f6a8f')
b.draw('Lastkahn, Ausflugsschiff und Kanus',0,0,0)

surface('Schaum','dfe9ea',.4)
b = city_parts()                                        # foam behind the screws and at the bows
for x,o,l_,w_,kurs in ((5.4,6.6,8.6,1.1,.02),(*FLOTTE,4.6,.95,pi+.05)):
    q = auf(b,x,o,.014,kurs)
    for i in range(46):
        t_ = liv.random()**1.5
        u, v = -l_/2-.1-2.6*t_, liv.uniform(-1.,1.)*(.3+.26*t_)*w_
        a, c = liv.uniform(.09,.26)*(1-.5*t_), liv.uniform(.018,.04)*(1-.4*t_)
        q.face([(u-a,v-.3*c,0),(u-.2*a,v-c,0),(u+a,v,0),(u+.1*a,v+c,0)],'Schaum')
    for s in (-1,1):
        q.face([(l_/2-.1,s*.02,0),(l_/2-1.1,s*(w_/2+.16),0),(l_/2-1.3,s*(w_/2+.05),0)][::s],'Schaum')
b.draw('Kielwasser',0,0,0)
b = city_parts()                                        # a rowing eight
q = auf(b,17.6,7.6,kurs=.04)
rings(q,[[(1.55*c*k,.075*s_*k,z) for c,s_ in ((-1,0),(-.7,-.7),(0,-1),(.7,-.7),(1,0),(.7,.7),(0,1),(-.7,.7))] for z,k in ((-.04,.9),(.07,1.),(.08,.7))],'e9b43f')
for i in range(9):
    u = -1.12+.27*i
    m = 'b8483a' if i else '3f6a8f'
    q.vertical(u,0,.05,.24,.045,m,.055,6)
    q.vertical(u,0,.24,.34,.027,'ebad87',.038,6)
    if i:
        s = (-1)**i
        q.tube((u+.05,s*.02,.16),(u+.2,s*.66,.03),.009,'Zierputz',n=3)
        q.block(u+.21,s*.7,.02,.05,.12,.02,'b8483a')
b.draw('Ruderachter',0,0,0)


def stein(p, x, d, z, r, h, m='Kaistein'):
    """A rough boulder."""
    n, a0 = 7, liv.uniform(0,6.)
    rr = [r*liv.uniform(.75,1.2) for _ in range(n)]
    def ring(k, c):
        return [(x+k*q*cos(a0+2*pi*i/n),d+k*q*sin(a0+2*pi*i/n),z+c*liv.uniform(.85,1.1)) for i,q in enumerate(rr)]
    rings(p,[ring(1.,-.12),ring(.94,.55*h),ring(.55,h)],m)


b = city_parts()
for i in range(-7,8):                                    # groynes of rubble on the shallow side
    s = station(0.)+BUHNE*i
    for k in range(30):
        t_ = 1.5-4.3*(k/29)
        x, d, _ = UFER.at(s+liv.uniform(-.34,.34),-BREITE-t_)
        r = liv.uniform(.15,.27)
        stein(b,x,d,max(WASSER-.02,min(-.2,aue(s,t_,x,d))),r,.9*r+.07,liv.choice(('Kaistein','Kaistein hell','Bruchstein')))
for x,o,r in ((-2.9,1.2,.42),(-2.1,1.9,.55),(-1.2,1.3,.36),(-.6,2.2,.5),(.3,1.5,.4),(1.,2.5,.34),(-3.4,2.3,.3),(1.7,1.5,.44),(2.5,2.1,.3)):
    X, D, _ = ufer(x,-o)                                 # the cathedral rock, bare at low water
    stein(b,X,D,WASSER-.02,r,.26*r+.05,'Bruchstein')
b.draw('Buhnen und Domfelsen',0,0,0)

# --- The Rotehorn park --------------------------------------------------------------------------------------------------

group('19  •  Rotehornpark')
b = city_parts()
W = Plot(b,*strand(-2.6,2.6),0.,radians(139.))           # the paddle steamer Württemberg, ashore for good
W.at = (*W.at[:2],boden(*W.at[:2])+.12)
for u in (-2.4,-1.2,0.,1.2,2.4):
    W.block(u,0,-.1,.14,.9,.3,'Holz')
rumpf(W,6.9,.8,.02,.3,'8e3b2e',.2,.9)
rumpf(W,6.9,.82,.3,.52,'23282d',.2,1.)
rumpf(W,6.8,.78,.52,.56,'Holz',.2,1.)
W.block(-1.7,0,.74,2.3,.62,.36,'Putz weiß')
W.block(1.35,0,.7,1.5,.58,.28,'Putz weiß')
for i in range(7):
    W.block(-2.65+.31*i,0,.78,.15,.64,.14,'honey')
for i in range(4):
    W.block(.8+.36*i,0,.72,.15,.6,.12,'honey')
W.block(-1.7,0,.94,2.5,.76,.04,'Beton')
W.block(1.35,0,.86,1.6,.7,.04,'Beton')
gelaender(W,[(-2.9,-.36,.96),(-.5,-.36,.96),(-.5,.36,.96),(-2.9,.36,.96),(-2.9,-.36,.96)],.2,.3,'Putz weiß')
for s in (-1,1):                                         # paddle boxes with their fans
    W.block(0,s*.6,.56,1.1,.42,.16,'Putz weiß')
    f = Plot(W,0,0,0,0. if s < 0 else pi)
    n = 12
    rad = [(.56*cos(pi*i/n),.6+.44*sin(pi*i/n)) for i in range(n+1)]
    for (a,c),(e,g) in zip(rad,rad[1:]):
        f.face([(a,-.8,c),(a,-.4,c),(e,-.4,g),(e,-.8,g)],'Putz weiß')
        f.face([(0,-.8,.6),(a,-.8,c),(e,-.8,g)],'Putz weiß')
    for i in range(1,n,2):
        a, e = pi*(i-.3)/n, pi*(i+.3)/n
        f.face([(.2*cos(a),-.812,.6+.16*sin(a)),(.5*cos(a),-.812,.6+.4*sin(a)),(.5*cos(e),-.812,.6+.4*sin(e)),(.2*cos(e),-.812,.6+.16*sin(e))],'a63a32')
W.block(.25,0,1.02,.5,.66,.3,'Putz weiß')                  # bridge, funnel and masts
W.block(.25,0,1.04,.52,.68,.13,'smoke')
W.block(.25,0,1.19,.62,.78,.04,'Beton')
lathe(W,-.45,0,[(.56,.16),(1.5,.15),(1.5,.17),(1.6,.17)],'e3b74a',12)
lathe(W,-.45,0,[(1.6,.165),(1.86,.165)],'23282d',12)
for u in (2.6,-2.9):
    W.vertical(u,0,.5,1.85,.022,'Holz',.014,6)
flagge(W,-3.3,0,.56,('2b2b2d','b8372f','e8b93c'),.3)
b.draw('Seitenradschlepper Württemberg',0,0,0)
plots.reserve(*W.at[:2],7.4,1.9,radians(139.),fixed=True)

b = city_parts()                                         # the round temple by the lake
TX, TD = SEE[0]+cos(SEE[4])*3.4-sin(SEE[4])*3.6, SEE[1]+sin(SEE[4])*3.4+cos(SEE[4])*3.6
TZ = boden(TX,TD)
lathe(b,TX,TD,[(TZ-.4,1.02),(TZ+.08,1.02),(TZ+.08,.92),(TZ+.16,.92),(TZ+.16,.82),(TZ+.24,.82)],'Kaistein hell',20)
for i in range(8):
    a = i*pi/4+.2
    X, D = TX+.66*cos(a), TD+.66*sin(a)
    lathe(b,X,D,[(TZ+.24,.075),(TZ+.29,.055),(TZ+1.2,.048),(TZ+1.24,.075),(TZ+1.28,.08)],'Putz weiß',8)
lathe(b,TX,TD,[(TZ+1.28,.8),(TZ+1.42,.8),(TZ+1.42,.88),(TZ+1.48,.88)],'Putz weiß',20)
lathe(b,TX,TD,[(TZ+1.48,.78),(TZ+1.62,.72),(TZ+1.8,.5),(TZ+1.9,.24),(TZ+1.94,.05)],'Zink',20)
lathe(b,TX,TD,[(TZ+1.92,.04),(TZ+1.99,.07),(TZ+2.06,.02)],'Gold',8)
b.draw('Marientempel',0,0,0)
plots.reserve(TX,TD,2.4,2.4,0.,fixed=True)

b = city_parts()                                         # the boat hire at the upper end of the lake
B = Plot(b,SEE[0]-7.5*cos(SEE[4]),SEE[1]-7.5*sin(SEE[4]),-.02,SEE[4])
B.block(-.35,.5,.3,.8,.6,.7,'Holz')
B.face([(-.76,.18,.22),(.06,.18,.22),(.06,.18,.52),(-.76,.18,.52)],'honey')
satteldach(Plot(B,-.35,.5),.8,.6,.64,.26,'Dachziegel','Holz',.08,.08,'Zierputz')
B.block(1.1,0,.03,2.9,.5,.05,'Holz')
for u in steps(0.,2.4,.6):
    for v in (-.24,.24):
        B.block(u,v,-.14,.06,.06,.5,'Holz')
for u,v,k,m in ((1.,-.62,.1,'c9503f'),(1.75,-.62,-.05,'f1ece0'),(2.45,-.6,.08,'e2ad55')):
    q = Plot(B,u,v,-.22,pi/2+k)
    rings(q,[[(.42*c*j,.16*s_*j,z) for c,s_ in ((-1,-.5),(-.5,-1),(.4,-.9),(1,0),(.4,.9),(-.5,1),(-1,.5))] for z,j in ((-.03,.8),(.1,1.),(.1,.88),(.03,.75))],m)
for u,v,k in ((1.35,.62,.2),(2.2,.66,-.1)):                 # two swans with pedals
    q = Plot(B,u,v,-.22,k)
    rings(q,[[(.4*c*j,.2*s_*j,z) for c,s_ in ((-1,-.35),(-.5,-1),(.4,-.9),(1,0),(.4,.9),(-.5,1),(-1,.35))] for z,j in ((-.03,.8),(.12,1.),(.24,.8),(.26,.5))],'Zierputz')
    for a,c in (((.3,0,.2),(.42,0,.4)),((.42,0,.4),(.38,0,.56)),((.38,0,.56),(.46,0,.6))):
        q.tube(a,c,.035,'Zierputz',n=6)
    q.tube((.46,0,.6),(.55,0,.57),.018,'e0813a',n=5)
b.draw('Bootsverleih',0,0,0)
plots.reserve(*B.point(-.2,.3)[:2],1.7,1.5,SEE[4],fixed=True)

b = city_parts()                                         # Stadthalle and the lookout tower of 1927
X, D = -18.2,-24.6
A = Plot(b,X,D,boden(X,D),-.5)
A.block(0,0,.1,1.7,1.7,.6,'Klinker')
for a in (-1,1):
    for c in (-1,1):
        A.block(a*.34,c*.34,2.5,.2,.2,4.4,'Beton')
A.block(0,0,2.4,.46,.46,4.4,'smoke')
for i in range(9):
    A.block(0,0,.5+.48*i,.94,.94,.07,'Beton')
A.block(0,0,4.72,1.5,1.5,.12,'Beton')
gelaender(A,[(-.7,-.7,4.78),(.7,-.7,4.78),(.7,.7,4.78),(-.7,.7,4.78),(-.7,-.7,4.78)],.2,.2)
for i in range(5):                                       # the glass lantern
    k = .5-.075*i
    lathe(A,0,0,[(4.78+.34*i,k),(5.06+.34*i,k)],('honey','amber')[i%2],8,pi/8)
    lathe(A,0,0,[(5.06+.34*i,k+.05),(5.12+.34*i,k+.05)],'Beton',8,pi/8)
A.vertical(0,0,6.4,7.,.02,'Eisen',n=5)
b.draw('Albinmüllerturm',0,0,0)
stehen(X,D,2.2,2.2,-.5)
b = city_parts()
X, D = -18.6,-34.4
A = HALLE = Plot(b,X,D,boden(X,D),-.42)
for w_,l_,h in ((8.4,4.2,1.35),(5.6,3.2,2.2)):
    A.block(0,0,h/2-.2,w_,l_,h+.4,'Klinker')
    A.block(0,0,h+.03,w_+.12,l_+.12,.1,'Sandstein hell')
    A.block(0,0,h+.09,w_-.2,l_-.2,.04,'Zink')
for side,w_,y in ((0,8.4,-2.1),(1,4.2,-4.2),(2,8.4,-2.1)):
    f = Plot(A,0,0,0,side*pi/2)
    if f.faces():
        n = round(w_/.5)
        for i in range(n):
            u = (i+.5)*w_/n-w_/2
            f.face([(u+a*.15,y-.015,c) for a,c in ((-1,.2),(1,.2),(1,1.12),(-1,1.12))],('honey','smoke','amber','smoke')[i%4])
            f.block(u+w_/n/2,y-.05,.62,.09,.12,1.24,'Backstein')
        n = round((w_-2.8 if side%2 == 0 else 3.2)/.62)
        for i in range(n):
            u = (i+.5)*.62-n*.31
            f.face([(u+a*.2,(-1.6 if side%2 == 0 else -2.8)-.015,c) for a,c in ((-1,1.55),(1,1.55),(1,2.),(-1,2.))],('honey','smoke')[i%2])
f = Plot(A,.0,0,0,pi)
for i in range(6):
    A.block(4.7,-1.25+.5*i,.62,.16,.16,1.24,'Sandstein hell')
A.block(4.5,0,1.3,.75,3.1,.12,'Sandstein hell')
b.draw('Stadthalle',0,0,0)
stehen(X,D,9.6,4.8,-.42)

# --- Trees ----------------------------------------------------------------------------------------------------------------

group('20  •  Bäume')
kronen = Batch([foliage('Laub '+h,h) for h in
                ('35582d','4b7530','658f3c','84a446','a0b858','587f3a','8dac50','b4c668','72883f','99ad6c',
                 '5a3034','74403f','8d5149','a7675a','f3eedf','efc552','d2543f','7388c6','dd8fa8')])
zweige, wuchs = city_parts(), Random(1926)
LINDE, AHORN, WEIDE, BLUTBUCHE, EICHE = (0,1,2,3,4), (5,2,6,7), (5,8,9,7), (10,11,12,13), (0,5,8,9)


def tuff(p, r, h, ton, n, blatt=.78):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+wuchs.uniform(-.4,.4), wuchs.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blatt)
        mid, t = base.lerp(tip,.52)+up*.1*h*blatt, side*r*blatt*wuchs.uniform(.2,.33)
        kronen.face([base,mid-t,tip,mid+t],wuchs.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(tip,wuchs.uniform(.35,1.05))
            e = q+(out*.3+side*wuchs.choice((-.42,.42))+up*wuchs.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*wuchs.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blatt
            kronen.face([q,m-w,e,m+w],wuchs.choice(ton[1:] if u > -.1 else ton[:2]))


def baum(x, d, h, ton=LINDE, breit=1., aeste=20, n=12, z=None):
    """A lime or maple: a short stem and a full, domed crown."""
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(aeste):
        t, a = (j+.5)/aeste, 2.4*j+wuchs.uniform(-.2,.2)
        w = breit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            zweige.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wuchs.uniform(.17,.21)*(18/aeste)**.36
        tuff(xyz(*c),k*breit,k,ton,n)
    span.finish()


def weide(x, d, h):
    """An old willow by the water, with hanging twigs."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x+.03*h,d,z+.4*h),.04*h,'Bark',.026*h,7)
    for j in range(24):
        t, a = (j+.5)/24, 2.4*j+wuchs.uniform(-.2,.2)
        w = h*(.1+.27*sin(pi*(.2+.6*t)))
        c = x+w*cos(a), d+w*sin(a), z+h*(.5+.38*t)
        if j%2 == 0:
            zweige.tube((x+.03*h,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        tuff(xyz(*c),.15*h,.12*h,WEIDE,6)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for i in range(3):
            q = xyz(*c)+out*.05*h*(i+1)+side*wuchs.uniform(-.07,.07)*h
            for k in range(4):
                e = q-up*.075*h+out*.006*h
                kronen.face([q,q.lerp(e,.5)-side*.017*h,e,q.lerp(e,.5)+side*.017*h],wuchs.choice(WEIDE))
                q = e+up*.012*h
    span.finish()


def pappel(x, d, h):
    """A Lombardy poplar."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.8*h),.018*h,'Bark',.005*h,6)
    for j in range(34):
        t, a = (j+.5)/34, 2.4*j
        w = h*.08*sin(pi*(.16+.8*t))**.7
        tuff(xyz(x+w*cos(a),d+w*sin(a),z+h*(.12+.82*t)),.1*h,.075*h,LINDE,13,.74)
    span.finish()


def busch(x, d, h, z=None, ton=LINDE):
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.04),(x,d,z+.45*h),.03*h,'Bark',.016*h,5)
    for j in range(9):
        a, w = 2.4*j, .23*h*(j > 0)*(1.15-.07*j)
        tuff(xyz(x+w*cos(a),d+w*sin(a),z+h*(.4+.055*j)),.25*h,.2*h,ton,8)
    span.finish()


def pflanzen():
    """Hand the finished trees over to Blender."""
    global zweige
    zweige.draw('Crown clusters • branches',0,0,0)
    zweige = city_parts()
    if kronen.vs:
        kronen.flush('Crown clusters')['breeze'] = .34


def frei(x, d, r=.7):
    return plots.fits(x,d,r,r) and abs(x) < lens.reach(d)


for x,d,h in gruen:                                       # on the roofs of the Citadel
    busch(x,d,wuchs.uniform(.5,.85),boden(*Z_)+h,wuchs.choice((LINDE,AHORN)))
pflanzen()
for x in steps(-25.,25.,2.05):                            # limes along the promenade
    X, D, _ = ufer(x,1.18)
    if not -8.4 < x < -3.6:
        baum(X,D,wuchs.uniform(1.4,1.65),LINDE,1.05,18,11,z=.0)
pflanzen()
for x in steps(-6.,26.,1.9):                              # on the river wall, lower where the choir stands behind it
    X, D, _ = ufer(x,MAUER+1.35)
    if frei(X,D,.6):
        (busch if X < -.6 else baum)(X,D,wuchs.uniform(.7,.9) if X < -.6 else wuchs.uniform(1.4,1.8))
for u,v in ((-1.2,2.5),(-.1,2.45),(1.,2.5),(2.1,2.45),(3.3,.3),(3.3,1.4),(3.2,2.5)):
    X, D = feld(u,u,v,v,um=PLATZ)[0]
    if frei(X,D,.5):
        baum(X,D,wuchs.uniform(1.3,1.55),LINDE,1.05,17,11)
for x,d,h in ((9.6,4.2,1.7),(10.6,3.,1.9),(11.6,2.2,1.7),(12.,4.6,1.8),(14.1,-7.7,1.9),(13.5,-9.2,1.8),(13.9,-11.,1.8),(11.9,-8.4,1.7),(11.8,-6.6,1.7),(11.7,-4.8,1.8),
              (11.6,-3.,1.7),(11.5,-1.2,1.8),(12.1,4.8,1.7),(12.2,8.,1.8),(14.6,3.4,1.7),(14.7,6.2,1.8),(14.8,9.,1.8),(19.6,-9.8,1.8),(20.8,-10.6,1.9),(22.2,-11.4,1.8),(-6.4,1.6,1.5),(-7.2,3.,1.6),(-8.,6.4,1.7),(-1.6,10.8,1.8),(-.4,12.2,1.8),(5.,13.,1.7),(3.8,14.2,1.7)):
    if frei(x,d,.6):
        baum(x,d,h,wuchs.choice((LINDE,LINDE,AHORN)),1.05,19,11)
pflanzen()
for x in (-11.,-13.9,-16.9,-20.,-23.4):
    for o in (MAUER+1.,MAUER+3.4):
        X, D, _ = ufer(x+.05,o)
        busch(X,D,wuchs.uniform(1.,1.3))
for x,o,h in ((14.2,8.,1.8),(16.4,7.6,1.9),(20.6,7.4,1.8),(22.6,7.,1.9),(24.6,7.4,1.8),(13.6,6.4,1.7),(26.4,9.,2.),(23.8,9.6,1.9)):
    X, D, _ = ufer(x,o)
    if frei(X,D,.6):
        baum(X,D,h,wuchs.choice((LINDE,AHORN)),1.05,19,11)
pflanzen()
# The park: groups on the meadow, willows and poplars by the water.
for x,t_,h in ((-9.8,4.9,2.5),(4.2,5.2,2.3),(17.6,5.,2.6),(25.4,5.4,2.4),(-19.4,5.,2.5)):
    weide(*strand(x,t_),h)
for x,t_,h in ((-14.2,5.6,3.3),(-15.4,6.,3.5),(-16.6,5.6,3.2),(21.2,6.6,3.3),(22.4,7.,3.5),(23.6,6.8,3.2)):
    pappel(*strand(x,t_),h)
pflanzen()
gruppen = ((-17.4,-46.4,4,EICHE),(-9.,-48.6,5,LINDE),(-4.1,-36.4,3,LINDE),(2.9,-48.7,5,AHORN),(11.3,-54.5,5,LINDE),(-6.1,-54.9,5,EICHE),(17.5,-58.5,5,LINDE),
           (-13.2,-49.8,1,BLUTBUCHE),(6.6,-45.2,1,EICHE),(16.8,-50.4,2,EICHE),(-.4,-33.2,1,AHORN),(-10.4,-29.6,1,LINDE),(-22.8,-27.4,4,EICHE),
           (-22.4,-19.6,3,LINDE),(-24.6,-41.4,4,BLUTBUCHE),(23.4,-56.6,4,AHORN),(1.2,-55.8,1,BLUTBUCHE),(-12.6,-22.6,1,AHORN))
for x,d,n,art in gruppen:
    for k in range(n):
        a, r = 2.4*k+x, .95*sqrt(k)
        u, v = x+r*cos(a), d+r*sin(a)
        if frei(u,v,.8) and wiese(u,v,.3) and v > -64.:
            baum(u,v,wuchs.uniform(2.,2.7),art,1.1,24,13)
    pflanzen()


def halme(x, d, h, n, ton, r=.1):
    """A tuft of reeds or long grass."""
    p = xyz(x,d,boden(x,d)-.02)
    for k in range(n):
        a, w = 2.4*k+wuchs.uniform(-.3,.3), r*sqrt((k+.5)/n)
        q, side = p+xyz(w*cos(a),w*sin(a),0), xyz(-sin(a),cos(a),0)*.016
        kronen.face([q-side,q+side,q+xyz(.5*w*cos(a),.5*w*sin(a),0)+up*h*wuchs.uniform(.7,1.1)],wuchs.choice(ton))


def beet(x, d, l, w, turn, n, ton, z=.05, hoch=.1, natur=True):
    """Flowers: a drift in the meadow, denser in the middle, or a planted bed."""
    span = TreeSpan(x,d,boden(x,d),kronen)
    c, s = cos(turn), sin(turn)
    for _ in range(n):
        u, v = (wuchs.gauss(0,.42)*l/2,wuchs.gauss(0,.42)*w/2) if natur else (wuchs.uniform(-.5,.5)*l,wuchs.uniform(-.5,.5)*w)
        X, D = x+u*c-v*s, d+u*s+v*c
        if not wiese(X,D,.06):
            continue
        a, r = wuchs.uniform(0,6.), wuchs.uniform(.03,.055)
        p, e, f = xyz(X,D,boden(X,D)+z+wuchs.uniform(.02,hoch)), xyz(r*cos(a),r*sin(a),.3*r), xyz(-r*sin(a),r*cos(a),0)
        kronen.face([p-e,p-f,p+e,p+f],wuchs.choice(ton))
        if not natur and wuchs.random() < .5:
            halme(X,D,.14,3,LINDE,.05)
    span.finish()


WEISS, GELB, MOHN, BLAU, ROSA = range(14,19)
for x,d,l,w,k,n,ton in ((-1.6,-31.6,5.,1.5,-.6,260,(WEISS,WEISS,GELB)),(-9.6,-33.2,3.4,1.5,-.7,170,(GELB,WEISS)),(6.6,-41.4,4.6,1.7,-.7,260,(MOHN,MOHN,WEISS)),
                        (1.,-52.2,6.,1.7,-.4,280,(WEISS,BLAU)),(13.6,-48.8,5.,1.8,-.7,240,(GELB,WEISS)),(-14.6,-45.,4.6,1.7,-.3,220,(MOHN,WEISS)),
                        (-4.4,-50.6,4.6,1.4,-.5,200,(GELB,WEISS,WEISS)),(-11.4,-27.2,3.6,1.2,-.6,150,(WEISS,GELB)),(10.6,-44.4,3.4,1.2,-.7,150,(BLAU,WEISS)),
                        (-9.8,-42.8,4.,1.4,-.9,190,(WEISS,GELB)),(19.6,-53.4,4.6,1.6,-.7,200,(MOHN,GELB))):
    beet(x,d,l,w,k,n,ton)
pflanzen()
for k,(u,v) in enumerate(((5.,-1.),(5.,.2),(5.,1.4),(6.2,-1.),(6.2,.2),(6.2,1.4))):              # beds in front of the Stadthalle
    X, D, _ = HALLE.point(u+.5,v)
    beet(X,D,.95,.8,HALLE.turn,150,((MOHN,GELB),(ROSA,WEISS))[(k+k//3)%2],.06,.14,False)
for k in range(60):                                       # reeds round the lake
    a = 2*pi*(k+wuchs.uniform(-.4,.4))/60
    if abs((a-pi+pi)%(2*pi)-pi) > .5 and sin(1.7*a+1.) > -.35:
        r = 1.1-.06*sin(3*a+1.)
        u, v = r*SEE[2]*cos(a), r*SEE[3]*sin(a)
        X, D = SEE[0]+u*cos(SEE[4])-v*sin(SEE[4]), SEE[1]+u*sin(SEE[4])+v*cos(SEE[4])
        span = TreeSpan(X,D,-.2,kronen)
        halme(X,D,wuchs.uniform(.34,.6),16,WEIDE,.24)
        span.finish()
for x in steps(-20.,30.,.8):                              # long grass along the shore
    X, D = strand(x+wuchs.uniform(-.3,.3),2.95+wuchs.uniform(-.1,.2))
    span = TreeSpan(X,D,boden(X,D),kronen)
    halme(X,D,wuchs.uniform(.16,.3),9,WEIDE,.2)
    span.finish()
pflanzen()
for x in steps(-24.,26.,1.25):                            # shrubs at the foot of the river wall, ivy down its face
    s = station(x)+wuchs.uniform(-.4,.4)
    if wuchs.random() < .75:
        X, D, _ = UFER.at(s,MAUER-.3)
        busch(X,D,wuchs.uniform(.42,.66),.08,wuchs.choice((LINDE,AHORN,LINDE)))
    if wuchs.random() < .42:
        X, D, _ = UFER.at(s+.5,MAUER-.06)
        z = terrasse(X)+.12
        span = TreeSpan(X,D,z,kronen,zweige)
        n = wuchs.randint(3,7)
        for k in range(n):
            u, v, _ = UFER.at(s+.5+wuchs.uniform(-.3,.3)*(1-.6*k/n),MAUER-.05)
            if z-.17*k > .3:
                tuff(xyz(u,v,z-.17*k),.17,.13,LINDE,7,.8)
        span.finish()
pflanzen()

# --- People and lamps ------------------------------------------------------------------------------------------------------------

group('21  •  Leute')
r = Random(1631)
kleider = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
leute = []
for x in steps(-25.,25.,1.15):
    if r.random() < .75:
        X, D, _ = ufer(x+r.uniform(-.4,.4),r.uniform(.5,1.5))
        leute.append((X,D,.02,r.choice((1,1,2,2,3))))
for u in steps(0.,15.,1.5):
    if r.random() < .8:
        leute.append((*H.point(u,r.uniform(-.2,.2))[:2],FB+.03,r.choice((1,2))))
for _ in range(34):
    X, D = feld(*[r.uniform(-1.5,2.8)]*2,*[r.uniform(-2.,1.6)]*2,um=PLATZ)[0]
    if min(hypot(X-a,D-c) for a,c in (feld(u,u,v,v,um=PLATZ)[0] for u,v in strahlen)) > .2:
        leute.append((X,D,boden(X,D)+.035,r.choice((1,2,2,3))))
for x in steps(-24.,40.,1.7):
    if r.random() < .8:
        X, D = strand(x,3.6+.3*sin(.5*x)+r.uniform(-.2,.2))
        leute.append((X,D,boden(X,D)+.05,r.choice((1,2,2,3))))
for x,t_,n in ((-1.,6.2,2),(1.4,8.,3),(4.6,11.,2),(7.4,13.2,3),(12.,14.6,2),(-4.4,9.4,2),(-6.9,16.4,2),(3.4,18.6,2),(9.4,11.8,3),(6.,8.4,3),(7.4,9.,2),(3.,12.6,2),(-3.4,8.6,3),(-7.6,13.,2)):
    X, D = strand(x,t_)
    leute.append((X,D,boden(X,D)+.05,n))
strollers('Magdeburger',11,leute,kleider,.35)


def radler(p, x, d, z, turn, m):
    """Someone on the Elbe cycle path."""
    q = Plot(p,x,d,z,turn)
    for u in (-.14,.14):
        q.tube((u,-.006,.08),(u,.006,.08),.08,'Eisen',n=9)
    for a,c in (((-.14,0,.08),(-.02,0,.2)),((-.02,0,.2),(.11,0,.19)),((-.01,0,.07),(.11,0,.19)),((.11,0,.19),(.14,0,.08)),((-.02,0,.2),(-.01,0,.07))):
        q.tube(a,c,.01,m,n=4)
    q.tube((-.03,0,.23),(.05,0,.4),.045,m,.05,6)
    q.tube((-.02,.02,.23),(.03,.02,.09),.022,'293445',n=4)
    q.tube((.05,0,.36),(.12,0,.25),.016,m,n=4)
    q.vertical(.065,0,.4,.49,.03,'ebad87',.034,6)
    q.vertical(.065,0,.46,.52,.045,('f1e6d2','c9503f')[int(10*z)%2],.02,6)


b = city_parts()
for x,t_,l_ in ((-12.,3.4,1),(-4.6,3.7,1),(1.6,3.5,-1),(2.2,3.6,-1),(7.8,3.4,1),(14.,3.6,-1),(20.4,3.5,1)):
    a, d, h = UFER.at(station(x),-BREITE-t_-.1)
    radler(b,a,d,boden(a,d)+.05,h+(0. if l_ > 0 else pi),r.choice(('b8483a','35557a','e2ad55','5e7f63')))
for x,o,l_ in ((-16.,1.6,1),(3.,1.6,-1),(8.8,1.55,1),(15.4,1.6,-1)):
    a, d, t_ = ufer(x,o)
    radler(b,a,d,.02,t_+(0. if l_ > 0 else pi),r.choice(('b8483a','35557a','e2ad55')))
for i,(x,t_) in enumerate(((4.2,1.7),(5.4,1.9),(6.4,1.6),(7.6,2.),(8.8,1.8),(-6.6,1.8),(-7.8,2.),(10.4,1.9))):       # the beach on a summer evening
    X, D = strand(x,t_)
    z = boden(X,D)
    b.vertical(X,D,z,z+.6,.014,'Zierputz',n=5)
    lathe(b,X,D,[(z+.48,.36),(z+.5,.36),(z+.62,.03)],('b8483a','f1e6d2','35557a','e2ad55')[i%4],8)
    for k in (-1,1):
        q = Plot(b,X+.3*k,D-.1,z,.4*k)
        q.block(0,0,.07,.16,.4,.03,('f1e6d2','c9503f')[k > 0])
        q.block(0,.2,.13,.16,.05,.15,('f1e6d2','c9503f')[k > 0])
for x,t_,k in ((3.6,8.,.3),(6.8,11.4,1.),(-3.,11.,.6),(-9.,14.8,.1),(10.6,16.4,.4)):               # and on the grass
    X, D = strand(x,t_)
    if see(X,D) > 1.25:
        q = Plot(b,X,D,boden(X,D)+.045,k)
        q.block(0,0,.008,.62,.5,.016,r.choice(('b8483a','35557a','e2ad55')))
        for a in range(3):
            c = 2.1*a+k
            q.block(.2*cos(c),.17*sin(c),.09,.12,.12,.16,r.choice(kleider))
            q.vertical(.2*cos(c),.17*sin(c),.17,.26,.035,'ebad87',.04,6)
for x,t_ in ((-2.6,6.9),(4.,10.6),(10.,14.6),(-7.4,17.4)):
    X, D = strand(x,t_)
    bank(b,X,D,boden(X,D)+.04,-.7)
for u,v,k,m in ((-2.6,.5,.5,'c9503f'),(.6,-.9,-.3,'f1ece0'),(2.8,.8,2.4,'35557a')):          # rowing boats on the lake
    q = Plot(b,SEE[0]+cos(SEE[4])*u-sin(SEE[4])*v,SEE[1]+sin(SEE[4])*u+cos(SEE[4])*v,-.24,k)
    rings(q,[[(.5*c*j,.17*s_*j,z) for c,s_ in ((-1,-.5),(-.5,-1),(.4,-.9),(1,0),(.4,.9),(-.5,1),(-1,.5))] for z,j in ((-.03,.8),(.1,1.),(.1,.88),(.03,.75))],m)
    for a in (-.2,.16):
        q.vertical(a,0,.05,.25,.05,r.choice(kleider),.065,6)
        q.vertical(a,0,.25,.36,.03,'ebad87',.042,6)
b.draw('Radler, Strand und Wiese',0,0,0)

group('22  •  Laternen')
b = city_parts()
for x in steps(-24.,24.,3.7):
    X, D, _ = ufer(x+.5,1.5)
    laterne(b,X,D,.02,1.25,26.)
for x,o in ((-8.,5.1),(1.8,5.),(6.4,5.),(11.4,5.),(16.4,5.)):
    X, D, _ = ufer(x,o)
    laterne(b,X,D,boden(X,D)+.03,1.1,22.)
for u,v in ((-1.9,-2.2),(3.1,-2.2),(-1.9,1.9),(3.1,1.9)):
    X, D = feld(u,u,v,v,um=PLATZ)[0]
    laterne(b,X,D,boden(X,D)+.03,1.2,30.)
for x,d in ((12.2,-5.6),(14.5,-6.3),(12.,-1.4),(15.2,-10.4),(18.8,-8.4),(9.6,2.4),(-6.6,4.6),(-11.,8.),(-17.,10.6)):
    laterne(b,x,d,boden(x,d)+.03,1.2,30.)
for x,t_ in ((-15.,4.2),(-8.4,4.2),(-3.,4.3),(2.,4.2),(8.,4.2),(14.4,4.2),(21.,4.2),(5.,12.4),(11.4,15.),(-5.4,11.8),(-7.4,18.6)):
    X, D = strand(x,t_)
    laterne(b,X,D,boden(X,D)+.04,1.35,30.)
for u in (1.78,4.36,7.08,9.64,12.1,14.4):
    # H is already drawn. Put the lamps into this batch in scene coordinates.
    laterne(b,*H.point(u,.332,FB),.68,2.1,.05)
b.draw('Laternen',0,0,0)
for p_,watt in lichter:
    lamp('Elbe • Laterne',xyz(*p_),watt,.1,'ffc47c')
for u,v,w_,(a,c,h_),watt in ((124.,34.,6.,(98.,6.,26.),260.),(138.,-14.,1.,(104.,0.,24.),200.),(90.,48.,1.,(70.,18.,28.),230.),(42.,56.,1.,(38.,14.,26.),260.),
                             (10.,58.,1.,(8.,16.,62.),620.),(34.,30.,30.,(10.,14.,78.),260.),(40.,-22.,40.,(10.,-12.,74.),260.)):
    q, k = K.point(u,v,w_), K.point(a,c,h_)
    lamp('Dom • Strahler',xyz(q[0],q[1],max(q[2],boden(q[0],q[1])+.3)),watt,.3,'ffd3a0',xyz(*k))
for q,k,watt in ((L.point(84.,34.,7.),L.point(54.,2.,14.),70.),(L.point(24.,0.,31.),L.point(4.6,0.,35.),55.),(J.point(58.,20.,4.),J.point(32.,6.,18.),60.),(J.point(27.,0.,45.),J.point(5.,0.,46.),80.),
                 (G.point(-1.,-4.6,1.5),G.point(0,0,1.7),46.),(G.point(4.6,-1.6,1.6),G.point(1.4,.2,1.8),34.)):
    lamp('Türme • Strahler',xyz(*q),watt,.3,'ffd0a0',xyz(*k))

# --- The city, the plain and the mountains -------------------------------------------------------------------------

group('30  •  Altstadt und Stadtfeld')


SEB_U = 7.1
SEB = town.spot(SEB_U,.476)


def viertel(x, d):
    u = x*lens.scale(d)
    if 3.6 < u < SEB_U+4.6 and d < SEB[1]+3.:                 # the old streets and the green below St Sebastian
        return 'park' if u > SEB_U-3. and d > SEB[1]-10. else 'quarter'
    if d < 40.:
        return 'quarter' if u < 2. or d < 9. else ('estate','quarter','estate','park' if d > 26. else 'quarter')[(round(x*.21)+2*round(d*.17))%4]
    if d < 72.:
        return 'quarter' if u < 4. else ('estate','quarter')[round(x*.1+d*.13)%2]
    return 'villas'


town.put(bd.church(4.6,2,wall='sandstone',roof='slate',cap='copper',head='onion',nave=.8,clock=False),*SEB,.4,name='St. Sebastian',flood=.3,haze=.1)
town.avenue([(-7.6,14.),(-9.6,30.),(-15.,64.),(-20.,94.)],2.4)
town.avenue([(12.4,2.),(15.,34.),(21.,66.),(27.,94.)],2.6)
town.fill(kinds=viertel,walls=('f1e4c8','e6c993','d9a584','efe7d8','cfc7b8','c98f72','e2dccf'),roofs=('a5533b','8b4a39','b76a4a','5b626b','75645c'),
          roof=('gable','mansard','hip','flat'),leafy=1.5,lit=.3,lamps=4,slabs=(7,8,8,9),where=lambda x,d: d > NEAR or (x > 12.6 and d > 1.),apron=.4)
town.stats()

group('31  •  Börde und Harz')
bd.plain('Magdeburger Börde',936,near=88.,far=172.,level=town.base(88.)-.05,top=.4335,haze=(.1,.34),paint=60.,cell=(13.,8.),woods=.07,villages=.05,leafy=.7,
         crops=('6a5647','c7b168','7d6551','8f9d54','5d4c40','b8a85f','75894c'))
rand = bd.hills('Hohes Holz',[(-31,.16),(-20,.2),(-10,.16),(0,.2),(10,.3),(18,.44),(24,.56),(31,.46)],d=184.,foot=.434,haze=.4,seed=4)
bd.mountains('Harz',[(-31,.62),(-25,.8),(-19,.92),(-13.5,1.06),(-9.6,1.2),(-7.4,1.46),(-5.8,1.74),(-4.9,1.84),(-3.9,1.62),(-2.6,1.2),(-1.,.84),(2.,.52),(8.,.26),(31,.1)],
             d=206.,foot=.434,haze=.46,rugged=.25,treeline=2.,seed=11,detail=.6)
los = Random(22)
for k,(u,h) in enumerate(((-20.4,1.7),(-18.8,1.9),(-17.6,1.6),(-12.6,1.8),(-11.4,1.6),(-9.9,1.9),(-8.7,1.7),(8.9,1.7),(10.2,1.9),(11.6,1.6),(15.4,1.8),(17.2,1.7),(19.6,1.9))):
    bd.put(bd.turbine(h,angle=los.uniform(0,2)),f'Börde • Windrad {k}',*rand.crest(u),haze=.26,paint=True)
