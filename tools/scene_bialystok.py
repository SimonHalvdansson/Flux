"""Białystok. Branicki Palace from above the Griffin Gate, looking west over the town to St Roch's.

The court opens towards the viewer and the garden lies behind the palace. Both share one axis,
which runs from the lower right to the upper left. One metre is about five real ones.
"""
from math import hypot, radians, tau
from random import Random

from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, aim_camera, foliage, key, moments

incline = 16.8
slope = radians(incline)
aim = 4.
aim_camera(xyz(0,-focus*cos(slope),aim+focus*sin(slope)),incline,470)
import backdrop as bd

turn, grow = radians(17.2), 1.1
edge = 22.4                    # up to here the ground is level
middle = -1.


def lay(p,q):
    """A point p metres to the right of the palace axis and q metres behind the palace."""
    return middle+p*cos(turn)-q*sin(turn), p*sin(turn)+q*cos(turn)


def unlay(x,d):
    return (x-middle)*cos(turn)+d*sin(turn), d*cos(turn)-(x-middle)*sin(turn)


town = bd.City('Miasto',1749,near=edge,far=106.,top=.406,level=0.,turn=.3,shrink=.42,cell=(9.4,8.),
               storey=.56,pitch=.42,haze=(.02,.36),start=2.)


def level(x,d):
    return town.ground(x,d) if d>edge else 0.


def seen(x,d,more=0.):
    """Inside the frame, with room at both ends of the scene for the travelling camera."""
    return abs(x)<(24.+more)*(1+.0053*d)


class Plan(city_parts):
    """Draw every part where it stands, so that a whole quarter shares one mesh."""
    def __init__(self):
        super().__init__()
        self.move()

    def move(self,x=0.,d=0.,z=0.,a=0.,k=1.):
        self.at = x,d,z,k*cos(a),k*sin(a),k
        return self

    def site(self,p=0.,q=0.,z=0.,a=0.,k=1.):
        return self.move(*lay(p,q),z,turn+a,k)

    def within(self,home,x=0.,y=0.,z=0.,a=0.):
        """Continue from a point of an earlier frame."""
        u,d,h,c,s,k = home
        self.at = u+c*x-s*y,d+s*x+c*y,h+k*z,c*cos(a)-s*sin(a),s*cos(a)+c*sin(a),k
        return self

    def add(self,vs,fs,m):
        x,d,z,c,s,k = self.at
        super().add([(x+c*u-s*v,d+s*u+c*v,z+k*h) for u,v,h in vs],fs,m)

    def done(self,name,smooth=False,haze=0.,flood=0.,sky=0.):
        if not self.vs:
            return None
        if haze or flood:
            bd.veil(self,haze,flood,sky)
        ob = self.draw(name,0,0,0)
        if smooth:
            ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
        return ob


def rect(p,x0,y0,x1,y1,m,z=0.):
    p.add([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)


def disc(p,x,y,r,m,z=0.,n=28,squash=1.):
    p.add([(x+r*cos(2*pi*j/n),y+squash*r*sin(2*pi*j/n),z) for j in range(n)],[tuple(range(n))],m)


def winding(points,closed=False,steps=7):
    """A smooth path through the given points."""
    n, path = len(points), []
    pick = (lambda i: points[i%n]) if closed else (lambda i: points[max(0,min(n-1,i))])
    for i in range(n if closed else n-1):
        a,b,c,d = (pick(i+j) for j in (-1,0,1,2))
        for j in range(steps):
            t = j/steps
            path.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3)
                              for p,q,r,s in zip(a,b,c,d)))
    return path if closed else path+[points[-1]]


def offset(path,o,closed=False):
    """The path moved o metres to its left."""
    n, out = len(path), []
    for i,(u,v) in enumerate(path):
        a = path[i-1] if i or closed else path[0]
        b = path[(i+1)%n] if i<n-1 or closed else path[-1]
        long = hypot(b[0]-a[0],b[1]-a[1])
        out.append((u-(b[1]-a[1])/long*o,v+(b[0]-a[0])/long*o))
    return out


def ribbon(p,path,low,high,m,z=0.,closed=False):
    """A strip between two offsets to the left of a path."""
    n = len(path)
    vs = [(u,v,z) for pair in zip(offset(path,high,closed),offset(path,low,closed)) for u,v in pair]
    p.add(vs,[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n)) for i in range(n if closed else n-1)],m)


def hedge(p,path,wide,h,m,z=0.,closed=False):
    """A clipped hedge or a kerb along a path."""
    n = len(path)
    l, r = offset(path,wide/2,closed), offset(path,-wide/2,closed)
    vs = [(*q,z+e) for i in range(n) for q,e in ((l[i],0),(l[i],h),(r[i],h),(r[i],0))]
    fs = [(4*i+j,4*i+j+1,(4*i+j+5)%(4*n),(4*i+j+4)%(4*n)) for i in range(n if closed else n-1) for j in range(3)]
    p.add(vs,fs+([] if closed else [(0,1,2,3)[::-1],(4*n-4,4*n-3,4*n-2,4*n-1)]),m)


def along(path,step,start=0.):
    """Points every step metres of a path, with the direction there."""
    left = start
    for (a,b),(c,e) in zip(path,path[1:]):
        long = hypot(c-a,e-b)
        while left<long:
            t = left/long
            yield a+(c-a)*t, b+(e-b)*t, atan2(e-b,c-a)
            left += step
        left -= long


group('09  •  Farby pałacu i ogrodu')
surface('Żółty tynk','fac94f',.72,texture=('e6ad38',(5,5,6),.005))
surface('Sztukateria','fffaf0',.66,texture=('ebe0cc',(7,7,8),.004))
surface('Cokół','cdbfa9',.74,texture=('a89a86',(8,8,8),.005))
surface('Patyna','6fb795',.48,.25,('44866c',(4,4,9),.004))
surface('Patyna ciemna','47836a',.5,.25,('2f6050',(5,5,9),.004))
surface('Blacha dachu','b7c9bd',.44,.3,('9db3a6',(3,3,8),.003))
surface('Rąbek','93aa9d',.44,.3)
city_bond(surface('Dachówka','a9523b',.66,texture=('7f3728',(4,4,9),.006)),course=.075)
surface('Piaskowiec','ecdcbd',.76,texture=('cbb48d',(9,9,9),.008))
surface('Złocenie','ffcf62',.34,.55,('d9912c',(9,9,9),.002),.25)
surface('Kostka','d3c5ad',.84,texture=('b5a58c',(9,9,9),.006))
surface('Płyty','efe5cf',.8,texture=('d8caae',(5,5,5),.004))
surface('Żwir biały','f7efdc',.92,texture=('e4d7bb',(9,9,9),.004))
surface('Żwir czerwony','d0714c',.92,texture=('b0583a',(9,9,9),.004))
surface('Trawnik','86ab49',.92,texture=('6c9340',(2.2,2.2,2.2),.01))
surface('Asfalt','9b9497',.86,texture=('837d82',(4,4,4),.004))
surface('Chodnik','d2c3ac',.86,texture=('b5a48d',(7,7,7),.004))
surface('Ścieżka','c4745a',.86,texture=('a85c46',(6,6,6),.004))
surface('Latarnia','3c4a4c',.45,.5)
surface('Blacha','c9c9c0',.5,.25,('a9aca6',(3,3,8),.003))
city_bond(surface('Mur','c4b193',.78,texture=('9e8b6f',(6,6,8),.01)),course=.11)
city_bond(surface('Cegła','b4432f',.76,texture=('85301f',(5,5,7),.01)),course=.09)
surface('Łupek','5d6a70',.5,.12,('424e55',(5,5,10),.004))
surface('Beton','f4f1ea',.7,texture=('dcd6ca',(5,5,6),.005))
for name,light,dark in (('Dach rudy','c05a3c','93402c'),('Dach brąz','9c5441','743b2e'),('Dach jasny','d6764f','b05a3b'),
                        ('Dach szary','7c838c','5c636c')):
    city_bond(surface(name,light,.66,texture=(dark,(4,4,9),.006)),course=.1)
rng = Random(1749)
leaves = [foliage('Liść '+h,h) for h in ('3c5c2c','557d35','719940','93b04c','b4bf5a','2f4c2a','c9a94e')]
box = [foliage('Bukszpan '+h,h) for h in ('3b6231','4f7a3a','68904a')]
panes = ('cool','smoke','cool','curtain','smoke','cool','amber','honey')


def quad(p,x,z,w,h,m,y=-.012):
    p.add([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],[(0,1,2,3)],m)


def facing(p,a=0.):
    """Whether a wall with its outward normal at local angle a shows to the camera."""
    x,d,_,c,s,k = p.at
    nx, ny = (c*sin(a)+s*cos(a))/k, (s*sin(a)-c*cos(a))/k
    return -x*nx-(focus*cos(slope)+d)*ny > .06*hypot(x,focus*cos(slope)+d)


group('10  •  Grunt, ulice i kanał')
# One sheet lies under everything. It leaves out the canal, which is dug into the ground.
canal = 10.8, 13.2             # its long arm beside the garden, then the arm across the far end
cross = 18.6, 21.
murawa = Plan()
P = [-62,-54,-46,-38,-30,-24,-18,-11.2,-6,0,6,canal[0],canal[1],18,24,30,36,42,50,58,66]
Q = [-66,-58,-50,-42,-34,-26,-18,-10,-4,3.4,8,13,cross[0],cross[1],23.5,26,29,32,35,38,42,46]
for p0,p1 in zip(P,P[1:]):
    for q0,q1 in zip(Q,Q[1:]):
        if (p0==canal[0] and 3.4<=q0<cross[1]) or (-11.2<=p0<canal[1] and q0==cross[0]):
            continue
        spots = [lay(p,q) for p,q in ((p0,q0),(p1,q0),(p1,q1),(p0,q1))]
        murawa.face([(x,d,level(x,d)-.04-.2*max(0.,min(1.,(d-30)/8))) for x,d in spots],'Trawnik')
murawa.done('Continuous park')

rondo = 0., -29.2
mickiewicza = winding([(-52,-31.8),(-40,-30.4),(-28,-29.5),(-16,-29.2),(-6,-29.2),rondo])
kilinskiego = winding([rondo,(5,-29.2),(11,-28.6),(16.4,-26),(19.6,-21),(20.9,-13),(21.,-4),(20.6,6),(20.,16),(18.6,25)])
palacowa = [(0.,-66.),(0.,-46.),(0.,-29.2)]
ziemia, jezdnia = Plan().site(), Plan().site()
for path,half in ((mickiewicza,1.4),(kilinskiego,1.15),(palacowa,1.4)):
    ribbon(ziemia,path,-half-.95,half+.95,'Chodnik',.0)
    ribbon(jezdnia,path,-half,half,'Asfalt',.025)
disc(ziemia,*rondo,4.3,'Chodnik',.012,40)
disc(jezdnia,*rondo,3.35,'Asfalt',.035,40)
for r,m,z in ((1.75,'Kostka',.06),(1.45,'Trawnik',.1)):
    disc(jezdnia,*rondo,r,m,z,32)
for path,half in ((mickiewicza,1.4),(kilinskiego,1.15),(palacowa,1.4)):
    for u,v,a in along(path,.95,.5):
        if hypot(u-rondo[0],v-rondo[1])>4.9:
            jezdnia.site(u,v,.034,a)
            rect(jezdnia,-.24,-.022,.24,.022,'white')
for a,far,half in ((0,4.25,1.15),(pi,4.25,1.4),(-pi/2,4.25,1.4)):
    jezdnia.site(rondo[0]+far*cos(a),rondo[1]+far*sin(a),.045,a)
    for i in range(-3,4):
        rect(jezdnia,-.36,i*half/3.6-.075,.36,i*half/3.6+.075,'white')
jezdnia.done('Road bed')

rect(ziemia.site(),-9.8,-25.2,9.8,-2.2,'Chodnik',.004)
rect(ziemia,-9.75,-14.6,9.75,-2.2,'Kostka',.012)
for q in (-5.2,-8.2,-11.2):
    rect(ziemia,-9.7,q-.16,9.7,q+.16,'Płyty',.02)
rect(ziemia,-1.05,-26.,1.05,-2.2,'Płyty',.026)
for s in (-1,1):
    for x in (3.6,6.6):
        rect(ziemia,s*x-.13,-14.6,s*x+.13,-2.2,'Płyty',.023)
    a, b = sorted((s*1.35,s*9.7))
    rect(ziemia,a,-24.6,b,-15.3,'Trawnik',.03)
    rect(ziemia,a,-17.1,b,-16.4,'Płyty',.036)
    rect(ziemia,s*1.55-.4,-24.6,s*1.55+.4,-15.3,'Żwir biały',.034)
rect(ziemia,-10.4,2.4,10.6,18.5,'Żwir biały',.0)
# Paths through the gardens on both sides.
for i,(path,wide) in enumerate((([(-14.2,-24),(-14.6,-14),(-14.,-4),(-14.6,6),(-13.6,18),(-14,27)],.5),
                  ([(-14.6,-13.4),(-22,-15),(-30,-14),(-40,-16)],.5),([(-14.2,2),(-22,4),(-31,2.4),(-42,4)],.5),
                  ([(-22,-15),(-25,-6),(-22,4),(-26,14),(-23,26)],.45),
                  ([(0,21.4),(-3,22.6),(-13.6,22.9),(-30,23.6)],.45),([(0,21.4),(5,22.8),(12,23.2),(19.4,22.4)],.45),
                  ([(18.6,-9),(15.4,-3.6),(14.4,2),(14.3,6.4),(16.2,8.6),(14.5,11.6),(14.4,17),(14.6,22.6)],.36))):
    ribbon(ziemia,winding(path),-wide,wide,'Żwir biały',.012+.005*i)   # no two walks share a level
# The green on this side of Mickiewicz Street.
klomb = -12.6, -35.9
skwer = winding([(-5.,-32.2),(-8.2,-35.1),klomb,(-18.6,-35.),(-26,-34.2),(-35,-32.9)])
ribbon(ziemia,skwer,-.42,.42,'Żwir biały',.012)
ribbon(ziemia,winding([(-12.3,-31.6),(-12.9,-33.8),klomb,(-11.8,-39.4)]),-.4,.4,'Żwir biały',.016)
zaułek = winding([(-1.8,-40.4),(-10,-39.5),(-20,-37.9),(-30,-36.1),(-46,-33.4)])
ribbon(ziemia,zaułek,-1.15,1.15,'Chodnik',.014)
ribbon(ziemia,zaułek,-.75,.75,'Kostka',.026)
dolna = offset(zaułek,6.6)         # the street at the lower edge of the picture
ribbon(ziemia,dolna,-2.2,2.3,'Chodnik',.004)
ribbon(ziemia,dolna,-1.25,1.25,'Asfalt',.03)
for u,v,a in along(dolna,.95,.5):
    if u<-3.4:
        ziemia.site(u,v,.038,a)
        rect(ziemia,-.24,-.022,.24,.022,'white')
ziemia.site()
ribbon(ziemia,offset(mickiewicza,2.75)[:-3],-.24,.24,'Ścieżka',.018)
disc(ziemia,*klomb,1.8,'Żwir biały',.02)
disc(ziemia,*klomb,1.2,'Trawnik',.034)
ziemia.done('Gravel')

woda = Plan().site()
rect(woda,canal[0],3.4,canal[1],cross[1],'Fjord',-.3)
rect(woda,-11.2,cross[0],canal[0],cross[1],'Fjord',-.3)
woda.done('Canal water')
brzeg = Plan().site()
for i,(x0,y0,x1,y1) in enumerate(((canal[0],3.4,canal[0],cross[0]),(canal[1],3.4,canal[1],cross[1]),(-11.2,cross[0],canal[0],cross[0]),
                                  (-11.2,cross[1],canal[1],cross[1]),(-11.2,cross[0],-11.2,cross[1]),(canal[0],3.4,canal[1],3.4))):
    # Neighbouring walls differ a little in height, so that their tops do not coincide.
    brzeg.block((x0+x1)/2,(y0+y1)/2,-.24+.006*i,abs(x1-x0)+.2-.008*i,abs(y1-y0)+.2-.008*i,.56,'Mur')
    brzeg.block((x0+x1)/2,(y0+y1)/2,.06+.006*i,abs(x1-x0)+.3-.008*i,abs(y1-y0)+.3-.008*i,.07,'Cokół')
brzeg.done('Bulwar kanału')

group('11  •  Pałac Branickich')
salon = ('cool','smoke','cool','smoke','cool','cool','smoke','cool','smoke','amber','cool','smoke')
look = Random(1758)
stucco = 'Sztukateria'


def window(p,x,z,w,h,*,arched=False,hood=0,bars=True):
    """A casement in white joinery on the wall plane y = 0."""
    glass = look.choice(salon)
    b, y = .034, -.034
    if arched:
        spring = z+h-w/2
        archivolt(p,x,y,spring,w/2,w/2,b,.034,stucco,6)
        for s in (-1,1):
            p.block(x+s*(w+b)/2,-.017,(z+spring)/2,b,.034,spring-z,stucco)
        arch(p,x,-.008,z,w,h,w/2,glass,6)
    else:
        a, c = w/2, w/2+b
        outer = [(-c,-b),(c,-b),(c,h+b),(-c,h+b)]
        inner = [(-a,0),(a,0),(a,h),(-a,h)]
        vs = [(x+u,q,z+v) for path,q in ((outer,0),(outer,y),(inner,y),(inner,0)) for u,v in path]
        p.add(vs,[(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(3) for i in range(4)],stucco)
        quad(p,x,z,w,h,glass,-.008)
    if bars:
        quad(p,x,z,.018,h-(w*.1 if arched else 0),stucco,-.013)
        quad(p,x,z+.62*h,w,.018,stucco,-.014)
    p.block(x,-.03,z-b-.014,w+.1,.08,.03,stucco)
    if hood==1:
        p.block(x,-.045,z+h+b+.035,w+.14,.1,.034,stucco)
    elif hood==2:
        polygon(p,[(x-w/2-.07,z+h+b+.02),(x+w/2+.07,z+h+b+.02),(x,z+h+b+.13)],-.07,.07,stucco)


def arcade(p,x0,x1,top,holes,m,depth=.4,n=8):
    """A wall face on y = 0 with round arches, given as (x, width, spring), and what is behind them."""
    left = x0
    for x,w,spring in holes:
        bow = [(x-w/2*cos(j*pi/n),spring+w/2*sin(j*pi/n)) for j in range(n+1)]
        line = [(x-w/2,0),*bow,(x+w/2,0)]
        quad(p,(left+x-w/2)/2,0,x-w/2-left,top,m,0)
        for (a,b),(c,e) in zip(bow,bow[1:]):
            p.add([(a,0,b),(c,0,e),(c,0,top),(a,0,top)],[(0,1,2,3)],m)
        for (a,b),(c,e) in zip(line,line[1:]):
            p.add([(a,0,b),(a,depth,b),(c,depth,e),(c,0,e)],[(0,1,2,3)],m)
        archivolt(p,x,-.03,spring,w/2,w/2,.05,.03,stucco,n)
        polygon(p,[(x-.05,spring+w/2-.02),(x+.05,spring+w/2-.02),(x+.07,spring+w/2+.12),(x-.07,spring+w/2+.12)],-.06,.05,stucco)
        left = x+w/2
    quad(p,(left+x1)/2,0,x1-left,top,m,0)


def pilaster(p,x,z,h,w=.1,out=.05):
    p.block(x,-out/2,z+h/2-.01,w,out,h-.02,stucco)
    p.block(x,-out*.65,z+.04,w+.035,out*1.3,.08,stucco)
    p.block(x,-out*.75,z+h-.06,w+.045,out*1.5,.12,stucco)


def shaft(p,x,y,z,h,r,m='Sztukateria'):
    lathe(p,x,y,[(z,r*1.4),(z+.04,r*1.35),(z+.055,r),(z+h*.4,r),(z+h-.08,r*.84),(z+h-.055,r*1.1),(z+h-.02,r*1.4),(z+h,r*1.4)],m,8)


def parapet(p,x0,x1,z,h=.2,y=0.,m='Sztukateria',step=.1):
    """A balustrade along x, with a pedestal every metre or so."""
    n = max(2,round((x1-x0)/step))
    p.block((x0+x1)/2,y,z+.018,x1-x0,.07,.036,m)
    p.block((x0+x1)/2,y,z+h,x1-x0+.02,.075,.034,m)
    for i in range(n+1):
        wide = .085 if i%9==0 or i==n else .034
        p.block(x0+(x1-x0)*i/n,y,z+h/2,wide,wide,h,m)


def urn(p,x,y,z,h,m='Piaskowiec'):
    lathe(p,x,y,[(z,.24*h),(z+.12*h,.2*h),(z+.22*h,.09*h),(z+.42*h,.27*h),(z+.66*h,.3*h),(z+.76*h,.16*h),(z+h,.02*h)],m,7)


def figure(p,x,y,z,h,m='Piaskowiec',a=0.):
    """A draped statue with one arm raised."""
    lathe(p,x,y,[(z,.17*h),(z+.3*h,.13*h),(z+.55*h,.12*h),(z+.74*h,.15*h),(z+.81*h,.06*h),(z+.84*h,.075*h),
                 (z+.93*h,.085*h),(z+h,.03*h)],m,6)
    c, s = cos(a), sin(a)
    p.tube((x+.13*h*c,y+.13*h*s,z+.72*h),(x+.3*h*c,y+.3*h*s,z+.93*h),.035*h,m,n=4)
    p.tube((x-.13*h*c,y-.13*h*s,z+.72*h),(x-.2*h*c,y-.2*h*s,z+.42*h),.038*h,m,n=4)


def globe(p,x,y,z,r,m,n=12):
    lathe(p,x,y,[(z+r*(1-cos(j*pi/7)),max(.02*r,r*sin(j*pi/7))) for j in range(8)],m,n)


def hip(p,x0,x1,y0,y1,z,rise,m,cut=None):
    """A hipped roof over a rectangle. The ridge follows the longer side."""
    w, l = x1-x0, y1-y0
    cut = min(w,l)/2 if cut is None else cut
    a, b = ((x0+cut,(y0+y1)/2),(x1-cut,(y0+y1)/2)) if w>l else (((x0+x1)/2,y0+cut),((x0+x1)/2,y1-cut))
    vs = [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(*a,z+rise),(*b,z+rise)]
    fs = [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if w>l else [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
    p.add(vs,fs+[(3,2,1,0)],m)


def loft(p,x,y,rows,m,power=5.,n=16):
    """Stack squares with soft corners, given as (z, half width)."""
    ring = []
    for j in range(n):
        a = 2*pi*(j+.5)/n
        q = 1/(abs(cos(a))**power+abs(sin(a))**power)**(1/power)
        ring.append((q*cos(a),q*sin(a)))
    rings(p,[[(x+r*u,y+r*v,z) for u,v in ring] for z,r in rows],m)


def comin(p,x,y,z,h):
    p.block(x,y,z+h/2,.17,.24,h,stucco)
    p.block(x,y,z+h,.22,.29,.04,'Cokół')
    p.block(x,y,z+h+.03,.1,.15,.05,'brick')


pałac = Plan().site(0,0,0,0,grow)
corps = pałac.at
eaves, floor = 3.12, 1.12


def wall(x0,x1,front,back,low=0.):
    """A yellow block on its plinth, with string course and main cornice."""
    x, y, w, d = (x0+x1)/2, (front+back)/2, x1-x0, back-front
    pałac.block(x,y,(low+eaves)/2,w,d,eaves-low,'Żółty tynk')
    if not low:
        pałac.block(x,y,.07,w+.08,d+.08,.14,'Cokół')
    pałac.block(x,y,floor+.02,w+.07,d+.07,.07,stucco)
    frieze(pałac,x,y,[(eaves-.14,w+.03,d+.03),(eaves-.06,w+.08,d+.08),(eaves,w+.22,d+.22),(eaves+.06,w+.26,d+.26),
                      (eaves+.07,w+.02,d+.02)],stucco)


wall(-5.1,5.1,-1.2,2.3)
wall(-2.5,2.5,-2.05,1.,floor)
wall(-1.,1.,-2.32,1.)
for s in (-1,1):
    wall(s*3.22-.75,s*3.22+.75,-2.42,-.9)
    # Two open arches on each side of the door, with the ground floor windows in their shade.
    pałac.within(corps,0,-2.05)
    a, b = sorted((s*1.,s*2.48))
    arcade(pałac,a,b,floor,[(a+.41,.54,.62),(b-.41,.54,.62)],'Żółty tynk',.5)
    pałac.block((a+b)/2,.55,floor/2,b-a,.04,floor,'Piaskowiec')
    pałac.within(corps,0,-1.52)
    for x in (a+.41,b-.41):
        quad(pałac,x,.3,.3,.52,look.choice(('smoke','amber','smoke')),-.02)
    pałac.within(corps)
    pałac.block((a+b)/2,-1.8,.01,b-a,.5,.04,'Płyty')
# Three storeys of windows. The tall ones of the first floor carry flat hoods.
bays = [(-.62,-2.32),(0.,-2.32),(.62,-2.32),(-2.1,-2.05),(-1.4,-2.05),(1.4,-2.05),(2.1,-2.05),
        (-3.22,-2.42),(3.22,-2.42),(-4.52,-1.2),(4.52,-1.2)]
for x,y in bays:
    pałac.within(corps,0,y)
    if abs(x)>2.5:
        window(pałac,x,.34,.32,.52)
    elif x and abs(x)<1:
        window(pałac,x,.42,.24,.42)
    if x:
        window(pałac,x,1.36,.32,.74,hood=1)
    window(pałac,x,2.46,.28,.34,arched=True,bars=False)
pałac.within(corps,0,-2.32)
arch(pałac,0,-.02,.12,.42,.94,.21,'smoke',8)
archivolt(pałac,0,-.06,.85,.21,.21,.07,.06,stucco,8)
window(pałac,0,1.3,.38,.92,arched=True)
for x,y in ((-.94,-2.32),(-.31,-2.32),(.31,-2.32),(.94,-2.32),(-2.42,-2.05),(-1.75,-2.05),(-1.07,-2.05),(1.07,-2.05),(1.75,-2.05),(2.42,-2.05),
            *((s*3.22+t*q,-2.42) for s in (-1,1) for t in (-1,1) for q in (.67,.47)),(-5.03,-1.2),(-4.08,-1.2),(4.08,-1.2),(5.03,-1.2)):
    pałac.within(corps,0,y)
    pilaster(pałac,x,floor+.06,eaves-.14-floor-.06,.105)
    pałac.block(x,-.015,floor/2,.115,.03,floor,'Płyty')
# The side towards the town park.
pałac.within(corps,-5.1,.55,0,-pi/2)
for x in (-1.2,-.4,.4,1.2):
    window(pałac,x,.34,.32,.52)
    window(pałac,x,1.36,.32,.74,hood=1)
    window(pałac,x,2.46,.28,.34,arched=True,bars=False)
for x in (-1.65,-.8,0,.8,1.65):
    pilaster(pałac,x,floor+.06,eaves-.14-floor-.06)
pałac.within(corps,-3.97,-1.8,0,-pi/2)
window(pałac,0,1.36,.3,.74,hood=1)
window(pałac,0,2.46,.28,.34,arched=True,bars=False)
# The balcony over the door, the pediment, and Atlas with the globe among trophies.
pałac.within(corps)
pałac.block(0,-2.5,floor+.08,.86,.36,.07,stucco)
for x in (-.32,.32):
    polygon(pałac,[(x-.05,floor-.2),(x+.05,floor-.2),(x+.05,floor+.05),(x-.05,floor+.05)],-2.6,.28,stucco)
for j in range(11):
    pałac.block(-.4+.08*j,-2.66,floor+.22,.018,.018,.24,'iron')
pałac.block(0,-2.66,floor+.34,.84,.03,.025,'iron')
polygon(pałac,[(-1.12,eaves+.07),(1.12,eaves+.07),(0,eaves+.66)],-2.46,.7,stucco)
polygon(pałac,[(-.88,eaves+.13),(.88,eaves+.13),(0,eaves+.57)],-2.48,.05,'Żółty tynk')
lathe(pałac,0,-2.49,[(eaves+.18,.12),(eaves+.36,.13),(eaves+.44,.06)],'Złocenie',8)
pałac.block(0,-2.15,eaves+.66,.5,.36,.3,stucco)
lathe(pałac,0,-2.15,[(eaves+.8,.15),(eaves+.92,.13),(eaves+1.08,.17),(eaves+1.16,.07),(eaves+1.24,.08)],'Piaskowiec',7)
for s in (-1,1):
    pałac.tube((s*.13,-2.15,eaves+1.08),(s*.17,-2.15,eaves+1.3),.04,'Piaskowiec',n=4)
    pałac.tube((s*.1,-2.18,eaves+.84),(s*.26,-2.3,eaves+.82),.06,'Piaskowiec',n=4)
    # Seated figures lean on the slopes, with flags behind them.
    x, z = s*.52, eaves+.44
    lathe(pałac,x,-2.18,[(z,.15),(z+.16,.13),(z+.3,.14),(z+.36,.05),(z+.4,.075),(z+.47,.06)],'Piaskowiec',6)
    pałac.tube((x,-2.24,z+.08),(x+s*.3,-2.32,z-.08),.06,'Piaskowiec',n=4)
    pałac.tube((x+s*.1,-2.18,z+.3),(x+s*.3,-2.18,z+.46),.03,'Piaskowiec',n=4)
    for q in (.16,.32):
        pałac.tube((s*(.2+q),-2.05,eaves+.6),(s*(.24+1.5*q),-2.05,eaves+1.16-q),.016,'Piaskowiec',n=4)
globe(pałac,0,-2.15,eaves+1.24,.2,'Piaskowiec')
pałac.tube((-.19,-2.24,eaves+1.36),(.19,-2.1,eaves+1.54),.02,'Złocenie',n=4)
# Balustrades with vases in front of the low sheet roof.
for x0,x1,y in ((-2.45,-1.14,-2.05),(1.14,2.45,-2.05),(-5.12,-3.98,-1.2),(3.98,5.12,-1.2)):
    parapet(pałac,x0,x1,eaves+.07,.22,y)
for x,y in ((-1.24,-2.05),(1.24,-2.05),(-5.05,-1.2),(5.05,-1.2)):
    urn(pałac,x,y,eaves+.29,.42)
pałac.within(corps,-5.1,.55,0,-pi/2)
parapet(pałac,-1.7,1.7,eaves+.07,.22)
pałac.within(corps)
hip(pałac,-4.95,4.95,-1.85,2.2,eaves+.07,.72,'Blacha dachu',2.)
pałac.block(0,.175,eaves+.8,5.95,.06,.045,'Rąbek')
for i in range(-13,14):
    x = i*.36
    flat = max(0.,1-max(0.,abs(x)-2.95)/2.)
    pałac.tube((x,-1.85,eaves+.085),(x,-1.85+2.02*flat,eaves+.085+.72*flat),.013,'Rąbek',n=3)
for x,y in ((-4.2,.3),(-2.1,.75),(2.1,.75),(4.2,.3),(-1.,-.3),(1.,-.3)):
    comin(pałac,x,y,eaves+.3,.78)
for s in (-1,1):
    # A bulging square helmet, a ribbed onion and a tall finial.
    x, y, z = s*3.22, -1.66, eaves+.07
    loft(pałac,x,y,[(z,.76),(z+.06,.785),(z+.2,.775),(z+.38,.72),(z+.54,.62),(z+.66,.52),(z+.7,.5)],'Patyna')
    lathe(pałac,x,y,[(z+.69,.55),(z+.77,.55),(z+.8,.42)],'Patyna ciemna',16)
    lathe(pałac,x,y,[(z+.79,.41),(z+.87,.46),(z+.98,.475),(z+1.1,.43),(z+1.2,.32),(z+1.28,.17),(z+1.32,.1)],'Patyna',16)
    for j in range(8):
        a = j*pi/4
        for (z0,r0),(z1,r1) in (((.8,.42),(.98,.48)),((.98,.48),(1.2,.33)),((1.2,.33),(1.31,.1))):
            pałac.tube((x+r0*cos(a),y+r0*sin(a),z+z0),(x+r1*cos(a),y+r1*sin(a),z+z1),.02,'Patyna ciemna',n=4)
    lathe(pałac,x,y,[(z+1.3,.1),(z+1.36,.14),(z+1.46,.14),(z+1.5,.07),(z+1.58,.1),(z+1.66,.05),(z+1.74,.03),(z+2.2,.008)],'Patyna ciemna',8)
    globe(pałac,x,y,z+1.72,.055,'Złocenie',8)
    for a in (0,-pi/2):
        pałac.within(corps,x,y,0,a)
        pałac.block(0,-.75,z+.12,.5,.1,.1,stucco)
        archivolt(pałac,0,-.8,z+.36,.12,.15,.055,.2,stucco,12,0,2*pi)
        pałac.add([(.12*cos(j*pi/6),-.79,z+.36+.15*sin(j*pi/6)) for j in range(12)],[tuple(range(12))],'smoke')
        for t in (-1,1):
            urn(pałac,t*.7,-.72,z+.02,.26)
    pałac.within(corps)
pałac.done('Pałac Branickich • Korpus')

group('12  •  Galerie i skrzydła')
skrzydła = Plan()
for s in (-1,1):
    # One storey of blind arches leads from the palace to the wings and ends in open columns.
    skrzydła.site(0,0,0,0,grow)
    here = skrzydła.at
    a, b = sorted((s*5.1,s*7.7))
    skrzydła.block((a+b)/2,-1.35,.72,b-a,1.1,1.44,'Żółty tynk')
    skrzydła.block((a+b)/2,-1.35,.06,b-a+.02,1.18,.12,'Cokół')
    a, b = sorted((s*7.7,s*9.))
    skrzydła.block((a+b)/2,-1.02,.72,b-a,.44,1.44,'Żółty tynk')
    a, b = sorted((s*5.1,s*9.))
    frieze(skrzydła,(a+b)/2,-1.35,[(1.36,b-a+.03,1.13),(1.42,b-a+.04,1.18),(1.48,b-a+.05,1.3),(1.54,b-a+.05,1.34),(1.55,b-a,1.1)],stucco)
    parapet(skrzydła,a,b,1.55,.22,-1.88)
    for j in range(7):
        urn(skrzydła,a+(b-a)*(j+.5)/7,-1.88,1.77,.3)
    skrzydła.within(here,0,-1.9)
    for j in range(4):
        x = s*(5.42+.65*j)
        arch(skrzydła,x,-.012,.12,.5,1.12,.25,'Sztukateria',8)
        archivolt(skrzydła,x,-.04,.99,.25,.25,.045,.04,stucco,8)
        skrzydła.within(here,0,-1.915)
        window(skrzydła,x,.34,.24,.5)
        skrzydła.within(here,0,-1.9)
        if j<3:
            pilaster(skrzydła,x+s*.325,.12,1.24,.085,.045)
    skrzydła.within(here)
    for j in range(4):
        for t in (-.05,.05):
            shaft(skrzydła,s*(7.86+.36*j)+t*1.3,-1.82,.02,1.36,.05)

    # The wing: two storeys under tiles, then a deep pavilion with a flat roof towards the gate.
    skrzydła.site(s*10.*grow,0,0,0,grow)
    home = skrzydła.at
    w, front, back, top = 2.2, -11.2, -.4, 1.96
    mid, long = (front+back)/2, back-front
    skrzydła.block(0,mid,top/2,w,long,top,'Żółty tynk')
    skrzydła.block(0,mid,.06,w+.08,long+.08,.12,'Cokół')
    skrzydła.block(0,mid,1.04,w+.06,long+.06,.06,stucco)
    frieze(skrzydła,0,mid,[(top-.1,w+.03,long+.03),(top,w+.2,long+.2),(top+.05,w+.24,long+.24)],stucco)
    hip(skrzydła,-w/2-.12,w/2+.12,front-.12,back+.12,top+.05,1.05,'Dachówka',1.15)
    skrzydła.block(0,mid,top+1.1,.09,long-2.2,.05,'Dach brąz')
    for y in (-9.2,-6.2,-3.2):
        comin(skrzydła,0,y,top+.7,.72)
    n = 11
    for side in (-1,1):
        skrzydła.within(home,side*w/2,mid,0,side*pi/2)
        if not facing(skrzydła):
            continue
        for j in range(n):
            x = (j-(n-1)/2)*.95
            window(skrzydła,x,.3,.32,.56)
            window(skrzydła,x,1.2,.32,.54,hood=1)
            if j%2:
                skrzydła.within(home,side*(w/2-.36),mid+side*x,0,side*pi/2)
                skrzydła.block(0,.12,top+.44,.4,.5,.4,stucco)
                quad(skrzydła,0,top+.33,.24,.28,look.choice(salon),-.14)
                hip(skrzydła,-.29,.29,-.24,.62,top+.64,.2,'Dachówka')
                skrzydła.within(home,side*w/2,mid,0,side*pi/2)
        for j in range(n+1):
            pilaster(skrzydła,(j-n/2)*.95,.12,top-.22,.085,.04)
    skrzydła.within(home)
    y0, y1 = front-3.2, front
    y, l = (y0+y1)/2, y1-y0
    skrzydła.block(0,y,1.1,2.5,l,2.2,'Żółty tynk')
    skrzydła.block(0,y,.06,2.58,l+.1,.12,'Cokół')
    skrzydła.block(0,y,1.1,2.56,l+.08,.06,stucco)
    frieze(skrzydła,0,y,[(2.1,2.53,l+.04),(2.2,2.7,l+.2),(2.26,2.74,l+.24),(2.27,2.5,l)],stucco)
    skrzydła.block(0,y,2.29,2.3,l-.2,.05,'Blacha dachu')
    skrzydła.within(home,0,y0)
    parapet(skrzydła,-1.25,1.25,2.27,.22,.03)
    for x in (-1.2,-.62,0,.62,1.2):
        (figure if x in (-1.2,0,1.2) else urn)(skrzydła,x,.03,2.49,.48 if x in (-1.2,0,1.2) else .3)
    for x in (-.8,0,.8):
        window(skrzydła,x,.34,.34,.5)
        window(skrzydła,x,1.26,.34,.64,arched=True)
    for x in (-1.2,-.4,.4,1.2):
        pilaster(skrzydła,x,.12,1.98,.12,.05)
    for side in (-1,1):
        skrzydła.within(home,side*1.25,y,0,side*pi/2)
        parapet(skrzydła,-l/2,l/2,2.27,.22,.03)
        for x in (-l/2+.8,0,l/2-.8):
            urn(skrzydła,x,.03,2.49,.3)
        if facing(skrzydła):
            for x in (-1.2,-.4,.4,1.2):
                window(skrzydła,x,.34,.34,.5)
                window(skrzydła,x,1.26,.34,.64,arched=True)
            for x in (-1.54,-.8,0,.8,1.54):
                pilaster(skrzydła,x,.12,1.98,.12,.05)
# The pavilion with a bell-shaped roof where the right gallery meets the garden.
skrzydła.site(8.1*grow,.5,0,0,grow)
skrzydła.block(0,0,.75,1.7,1.5,1.5,'Żółty tynk')
loft(skrzydła,0,0,[(1.5,.95),(1.6,.96),(1.74,.82),(1.94,.66),(2.2,.5),(2.3,.24),(2.42,.2),(2.7,.03)],'Dachówka',6.)
skrzydła.done('Pałac Branickich • Galerie i skrzydła')

group('13  •  Dziedziniec i Brama Gryfa')
gates = -25.
brama = Plan().site(0,gates,0,0,grow)
home = brama.at
for y,a in ((-.45,0),(.45,pi)):
    brama.within(home,0,y,0,a)
    arcade(brama,-1.24,1.24,2.,[(0,.94,1.16)],'Żółty tynk',.45,10)
for s in (-1,1):
    brama.within(home,s*1.24,0,0,s*pi/2)
    quad(brama,0,0,.9,2.,'Żółty tynk',0)
brama.within(home)
for s in (-1,1):
    brama.block(s*.86,0,.07,.84,.98,.14,'Cokół')
frieze(brama,0,0,[(1.96,2.5,.94),(2.04,2.66,1.1),(2.1,2.7,1.14),(2.11,2.4,.86)],stucco)
brama.block(0,0,2.5,1.5,.7,.8,'Żółty tynk')
frieze(brama,0,0,[(2.86,1.54,.74),(2.94,1.68,.88),(2.98,1.7,.9),(2.99,1.4,.6)],stucco)
brama.block(0,0,3.3,.8,.62,.64,'Żółty tynk')
frieze(brama,0,0,[(3.58,.84,.66),(3.66,.96,.78),(3.7,.98,.8)],stucco)
loft(brama,0,0,[(3.7,.46),(3.78,.4),(3.94,.24),(4.14,.15),(4.3,.13),(4.34,.18),(4.4,.18)],'Patyna ciemna',6.)
brama.within(home,0,-.45)
for x in (-1.16,-.6,.6,1.16):
    pilaster(brama,x,.12,1.84,.11,.06)
for x in (-.88,.88):
    window(brama,x,.6,.24,.7,arched=True)
brama.within(home,-1.24,0,0,-pi/2)
window(brama,0,.6,.26,.7,arched=True)
brama.within(home,0,-.35)
for s in (-1,1):
    polygon(brama,[(s*.75,2.11),(s*1.2,2.11),(s*1.12,2.3),(s*.92,2.46),(s*.75,2.84)][::s],-.02,.2,stucco)
    globe(brama,s*1.14,.0,2.3,.09,stucco,8)
    pilaster(brama,s*.66,2.12,.74,.09,.05)
brama.block(0,-.03,2.52,.62,.06,.5,stucco)
lathe(brama,0,-.03,[(2.34,.15),(2.62,.18),(2.72,.05)],'Złocenie',8)
brama.within(home,0,-.31)
archivolt(brama,0,-.03,3.32,.18,.18,.05,.05,'Złocenie',14,0,2*pi)
brama.add([(.18*cos(j*pi/8),-.02,3.32+.18*sin(j*pi/8)) for j in range(16)],[tuple(range(16))],'opal')
for a,l in ((.9,.13),(2.6,.09)):
    brama.tube((0,-.035,3.32),(l*cos(a),-.035,3.32+l*sin(a)),.014,'iron',n=3)
# The griffin of the Branicki arms sits on top and raises its wings.
brama.within(home,0,0,4.4)
g = 'Złocenie'
globe(brama,0,.08,0,.14,g,8)
brama.tube((0,.08,.12),(0,-.06,.44),.12,g,.095,7)
brama.tube((0,-.06,.4),(0,-.1,.6),.08,g,.055,6)
globe(brama,0,-.13,.54,.075,g,8)
brama.tube((0,-.18,.62),(0,-.29,.57),.034,g,.006,5)
for s in (-1,1):
    brama.tube((s*.05,-.12,.68),(s*.07,-.1,.76),.022,g,.004,4)
    brama.tube((s*.07,-.09,.36),(s*.08,-.2,0),.036,g,.032,5)
    wing = [(.05,.02,.3),(.15,.04,.3),(.36,.1,.5),(.5,.13,.82),(.36,.12,.9),(.2,.08,.74),(.06,.03,.52)]
    brama.add([(s*a,b+o,c) for o in (0,.035) for a,b,c in wing],
              [tuple(range(7)),tuple(range(13,6,-1)),*((k,(k+1)%7,7+(k+1)%7,7+k) for k in range(7))],g)
for a,b in (((0,.2,.06),(.16,.3,.12)),((.16,.3,.12),(.2,.26,.34))):
    brama.tube(a,b,.024,g,.016,4)
brama.done('Brama Gryfa')



def jet(p,a,b,h,r=.026,n=6):
    """An arc of water from a to b, h metres high."""
    bow = [(*(u+(v-u)*k/n for u,v in zip(a,b)),) for k in range(n+1)]
    bow = [(x,y,z+4*h*(k/n)*(1-k/n)) for k,(x,y,z) in enumerate(bow)]
    for q0,q1 in zip(bow,bow[1:]):
        p.tube(q0,q1,r,'Foam',.85*r,4)


dziedziniec = Plan()
for s in (-1,1):
    # The railing towards the street, then the low wall with stone balls that closes the court.
    dziedziniec.site(0,gates)
    a, b = sorted((s*1.42,s*13.2))
    dziedziniec.block((a+b)/2,0,.14,b-a,.16,.28,'Cokół')
    for z in (.42,.86):
        dziedziniec.block((a+b)/2,0,z,b-a,.02,.025,'iron')
    for j in range(round((b-a)/.13)):
        dziedziniec.block(a+.13*j,0,.6,.016,.016,.66,'iron')
    for j in range(6):
        x = a+(b-a)*j/5
        dziedziniec.block(x,0,.52,.26,.26,1.04,'Żółty tynk')
        dziedziniec.block(x,0,1.06,.34,.34,.07,stucco)
        globe(dziedziniec,x,0,1.09,.12,'Piaskowiec',9)
    dziedziniec.site(0,-14.75)
    a, b = sorted((s*1.95,s*9.5))
    dziedziniec.block((a+b)/2,0,.19,b-a,.2,.38,'Żółty tynk')
    dziedziniec.block((a+b)/2,0,.4,b-a+.04,.28,.05,stucco)
    for j in range(9):
        x = a+(b-a)*(j+.5)/9
        dziedziniec.block(x,0,.46,.17,.17,.08,stucco)
        globe(dziedziniec,x,0,.5,.1,'Piaskowiec',9)
    # Hercules with the dragon on the right, with the hydra on the left.
    x = s*1.6
    frieze(dziedziniec,x,0,[(0,.66,.62),(.12,.66,.62),(.16,.54,.5),(.6,.52,.48),(.64,.64,.6),(.7,.64,.6)],'Piaskowiec')
    lathe(dziedziniec,x,0,[(.7,.24),(.86,.2),(1.,.12)],'Piaskowiec',7)
    figure(dziedziniec,x+.03,0,.82,.78,'Piaskowiec',.6 if s>0 else 2.4)
    for a in (.4,2.2,4.):
        dziedziniec.tube((x+.18*cos(a),.18*sin(a),.8),(x+.3*cos(a+.7),.3*sin(a+.7),1.12),.045,'Piaskowiec',.02,5)
    # Lanterns and benches along the way from the gate.
    for q in (-23.4,-20.6,-17.9):
        for t in (-1,1):
            dziedziniec.site(s*2.35,q+.5*t)
            dziedziniec.block(0,0,.13,.14,.5,.03,'timber')
            dziedziniec.block(0,0,.06,.1,.4,.1,'Cokół')
    # Each fountain basin is a skewed quadrangle, widest towards the street.
    rim = [(3.3,-17.9),(8.6,-17.7),(9.1,-23.1),(5.5,-23.7)]
    rim = [(s*u,v) for u,v in (rim if s<0 else rim[::-1])]
    dziedziniec.site()
    cx, cy = sum(u for u,_ in rim)/4, sum(v for _,v in rim)/4
    ring = [[(cx+(u-cx)*k,cy+(v-cy)*k,z) for u,v in rim] for k,z in ((1.,0),(1.,.2),(.94,.2),(.93,.06))]
    rings(dziedziniec,ring,'Piaskowiec',False)
    mesh('Mirror pool',[xyz(*lay(cx+(u-cx)*.94,cy+(v-cy)*.94),.13) for u,v in rim],[(0,1,2,3)],'Fjord')
    # Arcs of water spring from both long sides towards the middle.
    a, b, c, e = rim if s<0 else rim[::-1]
    mix = lambda q,r,t: (q[0]+(r[0]-q[0])*t,q[1]+(r[1]-q[1])*t)
    for t in (.13,.32,.51,.7,.89):
        l, r = mix(a,e,t), mix(b,c,t)
        for start,stop in ((mix(l,r,.09),mix(l,r,.44)),(mix(r,l,.09),mix(r,l,.44))):
            jet(dziedziniec,(*start,.12),(*stop,.12),.65)
            lathe(dziedziniec,*stop,[(.12,.16),(.17,.05)],'Foam',7)
# White parasols of the café beside the right gallery.
for u,v in ((5.6,-3.5),(6.7,-3.3),(7.8,-3.6),(6.1,-4.5),(7.3,-4.6)):
    dziedziniec.site(u,v,0,.3*u)
    dziedziniec.block(0,0,.3,.025,.025,.6,'iron')
    lathe(dziedziniec,0,0,[(.52,.46),(.55,.46),(.72,.03)],'white',8)
    lathe(dziedziniec,0,0,[(.0,.05),(.21,.04),(.22,.18),(.24,.18)],'timber',8)
    for j in range(4):
        dziedziniec.block(.3*cos(j*pi/2+.4),.3*sin(j*pi/2+.4),.08,.11,.11,.16,'timber')
dziedziniec.done('Dziedziniec • Murek, posągi i fontanny')


def kareta():
    """A coach in the palace court. Gilded ribs, little carriage lamps and
    spoked wheels recall the illuminated coach put up beside the palace."""
    gold, lacquer = 'Złocenie','153c48'
    brass = 'c49134'
    p = Plan().site(-.52,-7.76,.052,-.947,1.19)
    origin = p.at

    def ellipse(x,d,z,a,b,c,m,n=9):
        rings(p,[[(x+a*sin(t)*cos(i*tau/n),d+b*sin(t)*sin(i*tau/n),z-c*cos(t))
                  for i in range(n)] for t in (.18,.74,1.53,2.37,2.96)],m)

    def wheel(x,v,r):
        p.tube((x,0,r),(x,v*1.1,r),.019,'iron',n=6)
        for i in range(16):
            a,c = i*pi/8,(i+1)*pi/8
            start = (x+r*cos(a),v,r+r*sin(a))
            end = (x+r*cos(c),v,r+r*sin(c))
            p.tube(start,end,.015,'iron',n=5)
            p.tube((x,v,r),start,.009,gold,n=4)
        ellipse(x,v*1.1,r,.031,.017,.031,gold)

    p.block(0,0,.217,.689,.334,.056,brass)
    lathe(p,0,0,[(.223,.307),(.287,.346),(.365,.34),(.404,.299)],lacquer,12,stretch=.623)
    lathe(p,0,0,[(.4,.304),(.574,.28)],'3c5d6b',12,stretch=.623)
    lathe(p,0,0,[(.561,.307),(.587,.341),(.613,.309),(.66,.17),(.674,.052)],lacquer,12,stretch=.632)
    for z,r in ((.39,.339),(.573,.349),(.666,.116)):
        lathe(p,0,0,[(z,r),(z+.019,r)],gold,12,stretch=.633)
    for i in range(12):
        a = i*pi/6
        u,v = cos(a),.633*sin(a)
        p.tube((.332*u,.332*v,.361),(.291*u,.291*v,.583),.012,gold,n=5)
        p.tube((.351*u,.351*v,.59),(.06*u,.06*v,.681),.009,brass,n=4)
    globe(p,0,0,.672,.033,'opal',6)
    for s in (-1,1):
        wheel(-.266,s*.232,.168)
        wheel(.298,s*.222,.124)
        p.block(0,s*.211,.218,.181,.112,.027,brass)
        p.block(0,s*.209,.327,.183,.02,.117,'9a2532')
        ellipse(0,s*.225,.321,.041,.009,.049,gold)
        for t in (-1,1):
            p.vertical(t*.28,s*.163,.347,.476,.009,brass,n=5)
            lathe(p,t*.28,s*.163,[(.439,.024),(.51,.035),(.526,.013)],'opal',6)
    p.block(.422,0,.294,.202,.289,.12,lacquer)
    p.block(.424,0,.371,.182,.316,.046,'87212c')
    p.block(.527,0,.217,.1,.29,.029,brass)
    p.tube((.438,0,.363),(.446,0,.517),.053,'1b3346',.069,n=7)
    globe(p,.454,0,.522,.041,'cc986b',7)
    lathe(p,.451,0,[(.588,.076),(.603,.076),(.608,.053),(.667,.056)],'iron',8)
    for s in (-1,1):
        p.tube((.439,.04*s,.371),(.525,.04*s,.334),.029,'iron',n=5)
        p.tube((.525,.04*s,.334),(.549,.04*s,.244),.026,'iron',n=5)
        p.tube((.446,.046*s,.491),(.56,.047*s,.424),.021,'1b3346',n=5)
        p.tube((.543,.046*s,.42),(1.211,.137*s,.42),.007,'iron',n=4)
    p.tube((.443,0,.246),(1.214,0,.293),.019,brass,n=5)
    for side in (-1,1):
        p.within(origin,1.062+.066*side,.168*side)
        cream,mane = ('f5ebd9','c2ab91') if side>0 else ('88412a','372223')
        # The hind legs fold forward at the stifle and back at the hock.
        # Alternate the pairs to give the two greys different strides.
        ellipse(0,0,.258,.213,.088,.093,cream)
        ellipse(-.121,0,.262,.098,.092,.101,cream)
        p.tube((.119,0,.274),(.19,0,.462),.087,cream,.052,n=8)
        p.tube((.043,0,.341),(.147,0,.492),.036,mane,.024,n=6)
        p.tube((.185,0,.46),(.286,0,.401),.058,cream,.034,n=7)
        ellipse(.281,0,.402,.043,.039,.033,mane)
        p.tube((-.181,0,.316),(-.273,0,.197),.032,mane,.021,n=6)
        p.tube((-.273,0,.197),(-.284,0,.091),.021,mane,.012,n=6)
        p.tube((.148,0,.343),(.163,0,.371),.077,'881e32',.069,n=8)
        p.tube((.174,0,.384),(.183,0,.404),.067,gold,.061,n=8)
        for s in (-1,1):
            p.tube((.185,s*.032,.482),(.18,s*.043,.549),.017,cream,.004,n=5)
            ellipse(.221,s*.048,.469,.01,.01,.01,'iron',6)
            p.tube((.151,s*.042,.477),(.273,s*.042,.393),.007,'iron',n=4)
            p.tube((-.573,s*.096,.241),(.13,s*.089,.261),.008,'iron',n=4)
            for sign in (-1,1):
                k = side*s*sign
                a = (.129*sign,s*.049,.243)
                knee = (.129*sign+.043*k,s*.052,.134) if sign>0 else (-.109,s*.054,.171)
                heel = (.121*sign+.073*k,s*.054,.081) if sign>0 else (-.177+.046*k,s*.052,.103)
                z = .033 if k<0 else .057
                foot = (.133*sign+k*.081,s*.052,z)
                for j,(start,end) in enumerate(zip((a,knee,heel),(knee,heel,foot))):
                    p.tube(start,end,(.035,.02,.014)[j],cream,(.02,.014,.013)[j],5)
                ellipse(foot[0]+.011,foot[1],z-.018,.031,.021,.017,'iron',6)
    p.done('Dziedziniec • Kareta')
    for u,v in ((-1.14,-8.14),(.31,-9.14)):
        lamp('Kareta',xyz(*lay(u,v),1.09),3.07,.197,'ffbd6f')


def rosette():
    # Inlaid stone outlines a walkable flower beneath the carriage.
    p = Plan().site(0,-8.2)
    for i in range(48):
        a,b = i*pi/24,(i+1)*pi/24
        def arc(r,t):
            return r*cos(t),r*sin(t),.043
        for r,t,m in ((.32,.542,'Cokół'),(.542,1.932,'Piaskowiec'),(1.932,2.011,'Cokół'),
                      (2.011,2.173,'Piaskowiec' if i%2 else 'c2805d'),(2.173,2.249,'Cokół')):
            p.face([arc(r,a),arc(t,a),arc(t,b),arc(r,b)],m)
        if i%4==0:
            p.face([(x,y,z+.005) for x,y,z in (arc(.54,b),arc(.936,b-.15),arc(1.919,b),arc(.936,b+.15))],
                   'b17252' if i%8 else '698b78')
    p.done('Marble tiles • Rozeta')
    # Paired stone vases pick out the palace axis without closing it off.
    p = Plan()
    rng = Random(1789)
    for s in (-1,1):
        for v in (-4.28,-6.26,-10.02,-11.97):
            p.site(2.719*s,v,.02)
            p.block(0,0,.092,.282,.282,.188,'Cokół')
            lathe(p,0,0,[(.181,.174),(.231,.174),(.261,.09),(.36,.239),(.431,.26),(.462,.271)],'Sztukateria',10)
            lathe(p,0,0,[(.448,.211),(.511,.273),(.606,.113)],'3f6429',9)
            for j in range(68):
                r = rng.uniform(.031,.286)
                h = .536-.351*r+rng.uniform(-.023,.044)
                m = rng.choice(('507039','658334','527535','325838')) if j<36 else rng.choice(('d53148','ffc3a9','a42147'))
                a = j*2.4
                if j<36:
                    p.tube((.041*cos(a),.041*sin(a),.503),(r*1.21*cos(a),r*1.21*sin(a),h+.073),
                           .067,m,.011,4)
                else:
                    x,y = r*cos(a),r*sin(a)
                    p.tube((.35*x,.35*y,.489),(x,y,h+.098),.017,'577038',n=3)
                    lathe(p,x,y,[(h+.059,.029),(h+.092,.046),(h+.139,.018)],m,5)
            if v in (-6.26,-10.02):
                lamp('Waza',xyz(*lay(2.34*s,v-.419),.823),1.892,.25,'ffca82')
    p.done('Dziedziniec • Wazy')


rosette()
kareta()

group('14  •  Ogród')
ogród, haft, rzeźby = Plan().site(), Plan().site(), Plan().site()
baseny = [(s*5.45,q) for s in (-1,1) for q in (7.45,14.55)]
kwiaty = Batch(['e0482f','f6c832','f8efdf','c93b57','557d35','719940','d98ac0'])


def outside(path,r=1.36):
    """Cut a path where a fountain stands on it."""
    piece = []
    for u,v in path:
        if all(hypot(u-a,v-b)>r for a,b in baseny):
            piece.append((u,v))
            continue
        if len(piece)>1:
            yield piece
        piece = []
    if len(piece)>1:
        yield piece


def boxwood(path,wide=.13,h=.13,tone=0,closed=False):
    h += .0035*(len(haft.vs)%8)    # hedges that cross must not end at one height
    if closed:
        path = path+path[:1]
    dense = [(a+(c-a)*t/4,b+(e-b)*t/4) for (a,b),(c,e) in zip(path,path[1:]) for t in range(4)]+path[-1:] if len(path)<8 else path
    for piece in outside(dense):
        hedge(haft,piece,wide,h,box[tone],.03)


def bed(points,width,tones,per=60,h=.07,z=.03):
    """Flowers along a line, as small tilted petals over green."""
    for (a,b),(c,e) in zip(points,points[1:]):
        long = hypot(c-a,e-b)
        for _ in range(round(per*long)):
            t, w = look.random(), look.uniform(-.5,.5)*width
            x, d = lay(a+(c-a)*t-(e-b)/long*w,b+(e-b)*t+(c-a)/long*w)
            z1 = z+look.uniform(.4,1.)*h
            q, turned = look.uniform(.034,.056), look.uniform(0,pi)
            tilt, c1, s1 = look.uniform(-.5,.5)*q, q*cos(turned), q*sin(turned)
            kwiaty.face([xyz(x+c1,d+s1,z1+tilt),xyz(x-s1,d+c1,z1-tilt),xyz(x-c1,d-s1,z1+tilt),xyz(x+s1,d-c1,z1-tilt)],look.choice(tones))


def topiary(p,x,y,h,r,m,cone=True):
    lathe(p,x,y,[(0,.75*r),(.12*h,r),(.55*h,.6*r),(h,.03)] if cone else [(0,.4*r),(.2*r,.8*r),(.8*r,r),(1.5*r,.8*r),(1.95*r,.2*r)],m,8)


for i in range(4):
    for s in (-1,1):
        cx, cy, a, b = s*5.45, 4.2+3.55*i+1.475, 3.95, 1.475
        rect(ogród,cx-a,cy-b,cx+a,cy+b,'Trawnik',.03)
        rect(ogród,cx-a+.42,cy-b+.42,cx+a-.42,cy+b-.42,'Żwir biały',.045)
        frame = lambda e: [(cx-a+e,cy-b+e),(cx+a-e,cy-b+e),(cx+a-e,cy+b-e),(cx-a+e,cy+b-e)]
        boxwood(frame(.06),.12,.14,0,True)
        boxwood(frame(.42),.1,.12,1,True)
        for (u0,v0),(u1,v1) in zip(frame(.24),frame(.24)[1:]+frame(.24)[:1]):
            n = max(2,round(hypot(u1-u0,v1-v0)/.5))
            dots = [(u0+(u1-u0)*j/n,v0+(v1-v0)*j/n) for j in range(n+1)]
            for piece in outside(dots,1.45):
                bed(piece,.16,((0,0,1,4),(3,6,2,4),(1,1,2,4),(6,3,2,5))[i],34)
        for t in (-1,1):
            for r in (-1,1):
                near = lambda path: [(cx+t*u,cy+.83*r*v) for u,v in path]
                if i%2==0:
                    # Volutes that grow out of a round bed.
                    boxwood(near(winding([(.62,.12),(1.05,.62),(1.75,.98),(2.5,.86),(2.78,.42),(2.42,.12),(2.,.26),(2.08,.54),(2.32,.52)])),.12,.12,0)
                    boxwood(near(winding([(3.3,.1),(3.28,.62),(2.92,1.08),(2.2,1.18)])),.1,.12,1)
                    boxwood(near(winding([(.2,1.18),(.62,1.),(1.,1.12),(1.42,1.2)])),.1,.12,1)
                    leaf = near(winding([(1.,.2),(1.5,.62),(1.72,.36),(1.45,.12)],True,4))
                else:
                    # Two ovals, each with four curls in its corners.
                    boxwood(near(winding([(.3,.12),(.62,.5),(.4,.95),(.05,1.18)])),.1,.12,1)
                    boxwood(near(winding([(3.38,.5),(3.2,.92),(2.84,1.17),(2.5,1.13),(2.42,.94)])),.1,.12,1)
                    boxwood(near(winding([(.72,1.18),(.98,.96),(.86,.78),(.7,.9)])),.1,.12,0)
                    leaf = near(winding([(3.05,.1),(3.3,.34),(3.42,.1),(3.3,.0)],True,4))
                if all(hypot(u-x,v-y)>1.3 for u,v in leaf for x,y in baseny):
                    ogród.add([(u,v,.055) for u,v in (leaf if t*r>0 else leaf[::-1])],[tuple(range(len(leaf)))],'Żwir czerwony')
                topiary(haft,cx+t*(a-.24),cy+r*(b-.24),.62,.17,box[0])
        if i%2==0:
            disc(ogród,cx,cy,.55,'Żwir czerwony',.055,20)
            boxwood([(cx+.58*cos(j*pi/10),cy+.58*sin(j*pi/10)) for j in range(20)],.1,.12,0,True)
            topiary(haft,cx,cy,.85,.26,box[0])
        else:
            for t in (-1,1):
                oval = [(cx+t*1.9+1.02*cos(j*pi/12),cy+.7*sin(j*pi/12)) for j in range(24)]
                ogród.add([(u,v,.055) for u,v in oval],[tuple(range(24))],'Żwir czerwony')
                boxwood(oval,.12,.12,0,True)
                disc(ogród,cx+t*1.9,cy,.5,'Trawnik',.065,18,.8)
                topiary(haft,cx+t*1.9,cy,.36,.24,box[1],False)
for x,y in baseny:
    disc(ogród,x,y,1.32,'Żwir biały',.07,32)
    rzeźby.site(x,y,.05)
    ring = [[(q*cos(j*pi/14),q*sin(j*pi/14),z) for j in range(28)] for z,q in ((0,.9),(.16,.92),(.2,.88),(.19,.8),(.1,.78))]
    rings(rzeźby,ring,'Piaskowiec',False)
    lathe(rzeźby,0,0,[(.05,.16),(.3,.1),(.36,.28),(.4,.3)],'Piaskowiec',10)
    lathe(rzeźby,0,0,[(.38,.05),(.9,.03),(1.25,.006)],'Foam',6)
    for j in range(8):
        c, t = cos(j*pi/4), sin(j*pi/4)
        jet(rzeźby,(.72*c,.72*t,.2),(.24*c,.24*t,.4),.26,.016,5)
    mesh('Mirror pool',[xyz(*lay(x+.82*cos(j*pi/14),y+.82*sin(j*pi/14)),.2) for j in range(28)],[tuple(range(28))],'Fjord')
# Statues and vases take turns along the main alley, a balustrade follows the canal.
for i in range(9):
    for s in (-1,1):
        rzeźby.site(s*1.16,4.2+1.76*i)
        rzeźby.block(0,0,.2,.26,.26,.4,'Piaskowiec')
        rzeźby.block(0,0,.42,.33,.33,.05,'Piaskowiec')
        if i%2:
            figure(rzeźby,0,0,.44,.66,stucco,.8*i+s)
        else:
            urn(rzeźby,0,0,.44,.46,stucco)
rzeźby.site(canal[0]-.16,11.,.07,pi/2)
parapet(rzeźby,-7.4,7.4,0,.32,0,'Piaskowiec',.17)
for j in range(6):
    urn(rzeźby,-7.3+2.92*j,0,.34,.36,stucco)
for a,b in ((-11.,-.95),(.95,10.6)):
    rzeźby.site(0,cross[0]-.14,.07)
    parapet(rzeźby,a,b,0,.32,0,'Piaskowiec',.17)
    for j in range(5):
        urn(rzeźby,a+(b-a)*j/4,0,.34,.36,stucco)
# The stone bridge that ends the main alley.
deck = [(cross[0]-.5+3.4*j/12,.1+.36*sin(pi*j/12)) for j in range(13)]
under = [(cross[0]+.25+1.9*j/12,-.34+.6*sin(pi*j/12)) for j in range(13)]
rzeźby.site()
for (y0,z0),(y1,z1),(v0,w0),(v1,w1) in zip(deck,deck[1:],under,under[1:]):
    rzeźby.add([(-.8,y0,z0),(.8,y0,z0),(.8,y1,z1),(-.8,y1,z1)],[(0,1,2,3)],'Płyty')
    for s in (-1,1):
        rzeźby.add([(s*.8,v0,w0),(s*.8,v1,w1),(s*.8,y1,z1),(s*.8,y0,z0)],[(0,1,2,3)],'Mur')
        rzeźby.tube((s*.78,y0,z0+.3),(s*.78,y1,z1+.3),.04,'Piaskowiec',n=4)
        rzeźby.block(s*.78,(y0+y1)/2,(z0+z1)/2+.14,.05,.07,.3,'Piaskowiec')
    rzeźby.add([(-.8,v0,w0),(.8,v0,w0),(.8,v1,w1),(-.8,v1,w1)],[(0,1,2,3)],'Mur')
for s in (-1,1):
    for y in (deck[0][0],deck[-1][0]):
        rzeźby.block(s*.86,y,.32,.28,.28,.64,'Piaskowiec')
        figure(rzeźby,s*.86,y,.64,.6,stucco,2.*s+y)
ogród.done('Allée')
haft.done('Boxwood • Haft ogrodowy')
rzeźby.done('Ogród • Rzeźby, fontanny i most')

group('15  •  Dolny Ogród')
stawy = [winding([(cx+rx*cos(a)*k,cy+ry*sin(a)*k) for a,k in ((0,1.),(.8,.92),(1.7,1.05),(2.6,.95),(3.4,1.04),(4.2,.9),(5.1,1.06))],True)
         for cx,cy,rx,ry in ((17.2,1.6,1.7,2.9),(17.,13.6,1.7,3.2))]
dolny = Plan()
for staw in stawy:
    mesh('Mirror pool',[xyz(*lay(u,v),-.012) for u,v in staw],[tuple(range(len(staw)))],'Fjord')
    dolny.site()
    hedge(dolny,staw,.12,.05,'Mur',-.03,True)
    for _ in range(46):
        u, v = look.choice(staw)
        u, v = u+look.gauss(0,.12), v+look.gauss(0,.12)
        for _ in range(4):
            dolny.tube((u,v,0),(u+look.uniform(-.14,.14),v+look.uniform(-.14,.14),look.uniform(.2,.42)),.014,look.choice(('557d35','719940','93b04c')),.003,3)
# The Tuscan pavilion between the two ponds.
dolny.site(18.,7.4,0,-.5)
frieze(dolny,0,0,[(0,2.1,1.7),(.14,2.1,1.7),(.15,1.9,1.5)],'Cokół')
dolny.block(0,.3,.68,1.6,.8,1.1,'Żółty tynk')
for x in (-.78,-.27,.27,.78):
    shaft(dolny,x,-.6,.14,1.06,.06)
frieze(dolny,0,0,[(1.2,1.76,1.44),(1.3,1.9,1.58),(1.36,1.94,1.62)],stucco)
hip(dolny,-.95,.95,-.79,.79,1.36,.5,'Patyna',.79)
dolny.within(dolny.at,0,-.1)
for x in (-.5,0,.5):
    window(dolny,x,.2 if x==0 else .34,.26,.72 if x==0 else .56,arched=True)
dolny.done('Dolny Ogród • Pawilon i brzegi')


def swan(p,u,v,a,z=0.):
    p.site(u,v,z,a,1.2)
    rings(p,[[(x*r,y*r,z) for x,y in ((-.17,0),(-.08,-.075),(.08,-.08),(.15,0),(.08,.08),(-.08,.075))] for z,r in ((0,.8),(.06,1.1),(.12,.55))],'white')
    p.tube((.12,0,.06),(.17,0,.2),.022,'white',n=4)
    p.tube((.17,0,.2),(.24,0,.2),.02,'white',.012,n=4)
    p.block(.255,0,.2,.03,.018,.016,'e0782f')


ptaki = Plan()
for u,v,a in ((17.,.6,.4),(17.5,1.7,1.2),(16.8,12.,2.4),(17.4,15.,.2),(16.6,13.4,-.6)):
    swan(ptaki,u,v,a)
for u,v,a in ((11.8,6.4,1.2),(12.2,7.3,1.6),(-5.2,19.7,.2),(-4.3,20.,.1),(4.6,19.7,2.9)):
    swan(ptaki,u,v,a,-.3)
ptaki.done('Łabędzie')

group('16  •  Kamienice i uczelnia')
plots = Plots()
fronts = ('f3dfb4','eec27e','e8b38f','f6ecd8','dba27a','e3d2b8','d6c08f','c6cdb0','efc99c','f2d88c','b9c5c4','eee3cf')
tiles = ('Dach rudy','Dach rudy','Dach jasny','Dach brąz','Dach brąz','Dach szary')


def house(p,u,v,w,dep,a,wall,roof,*,floors=3,storey=.62,bay=.6,rise=.85,style='gable',dormers=2,shop=False,chimneys=2,balconies=0):
    """A plastered house. Only the sides that face the camera get windows."""
    x, d = lay(u,v)
    if not seen(x,d,1.5):
        return
    plots.reserve(x,d,w,dep,turn+a,fixed=True)
    p.site(u,v,.0,a)
    home, shut = p.at, Random(round(x*77)+round(d*31))
    h, m, n = floors*storey, w/2, dep/2
    p.add([(i*m,j*n,k) for k in (0,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],wall)
    p.block(0,0,.07,w+.05,dep+.05,.14,'Cokół')
    p.block(0,0,storey,w+.05,dep+.05,.05,'joinery')
    frieze(p,0,0,[(h-.08,w+.03,dep+.03),(h-.02,w+.14,dep+.14),(h+.04,w+.17,dep+.17)],'joinery')
    for side in range(4):
        p.within(home,0,0,0,side*pi/2)
        if not facing(p):
            continue
        span, off = (dep,m) if side%2 else (w,n)
        count = max(2,round(span/bay))
        step = span/(count+.2)
        for j in range(floors):
            low, tall, wide = (j+.25)*storey, .54*storey, .5*step
            open_ = shop and not j and side%2==0
            if open_:
                low, tall, wide = .1, .7*storey, .8*step
                quad(p,0,.84*storey,span*.96,.1,shut.choice(('iron','redbrick','bottle')),-off-.03)
            for i in range(count):
                q = (i-(count-1)/2)*step
                if not open_:
                    quad(p,q,low-.04,wide+.09,tall+.08,'joinery',-off-.014)
                    p.block(q,-off-.03,low-.05,wide+.13,.07,.03,'joinery')
                quad(p,q,low,wide,tall,shut.choice(('honey','cool','amber','smoke','honey') if open_ else panes),-off-.022)
                if not open_:
                    quad(p,q,low,.022,tall,'joinery',-off-.026)
                if open_ and i%2:
                    t = shut.choice(('c8402f','3d7a4d','e3a72f','3f6f9e'))
                    p.add([(q-wide/2-.05,-off-.03,.78*storey),(q+wide/2+.05,-off-.03,.78*storey),(q+wide/2+.05,-off-.36,.6*storey),(q-wide/2-.05,-off-.36,.6*storey)],[(0,3,2,1)],t)
                if j and side==0 and balconies and i%balconies==1:
                    p.block(q,-off-.14,low-.08,wide+.3,.28,.05,'joinery')
                    p.block(q,-off-.27,low+.06,wide+.3,.02,.2,'iron')
    p.within(home)
    e, m, n = h+.04, m+.08, n+.1
    if style=='flat':
        p.block(0,0,h+.1,w,dep,.14,'joinery')
        p.block(0,0,h+.175,w-.2,dep-.2,.02,'Dach szary')
        p.block(-.2*w,.1*dep,h+.34,.3*w,.4*dep,.34,'zinc')
        return
    if style=='mansard':
        frieze(p,0,0,[(e,2*m,2*n),(e+.66*rise,2*m-.3,2*n-.5),(e+rise,2*m-1.,.1)],roof)
    else:
        end = m if style=='gable' else m-min(.9*n,.8*m)
        corners = [(-m,-n,e),(m,-n,e),(m,n,e),(-m,n,e),(-end,0,e+rise),(end,0,e+rise)]
        p.add(corners,[(0,1,5,4),(5,2,3,4)],roof)
        p.add(corners,[(1,2,5),(3,0,4)],wall if style=='gable' else roof)
        p.block(0,0,e+rise,2*end,.09,.05,'Dach brąz' if roof!='Blacha' else roof)
    for face in (0,1):
        p.within(home,0,0,0,face*pi)
        if not facing(p):
            continue
        room = 2*m if style!='hip' else 2*end+.4*n
        flat = .93 if style=='mansard' else .72
        for i in range(dormers):
            q = ((i+.5)/dormers-.5)*room*.92
            p.block(q,-.5*flat*n,e+.33*rise,.34,flat*n,.4*rise,wall)
            hip(p,q-.23,q+.23,-flat*n-.07,0,e+.52*rise,.16,roof)
            quad(p,q,e+.17*rise,.2,.3*rise,shut.choice(panes),-flat*n-.012)
    p.within(home)
    for i in range(chimneys):
        x, y = ((i+.5)/chimneys-.5)*1.5*m+shut.uniform(-.2,.2), shut.uniform(-.25,.25)*n
        p.block(x,y,e+.88*rise,.18,.3,.62,'brick')
        p.block(x,y,e+.88*rise+.32,.22,.34,.04,'Cokół')


domy = Plan()
# Kiliński Street climbs along the lower garden to the cathedral.
row, last = offset(kilinskiego,-3.35), None
long, i = 0., 0
widths = (3.,2.4,3.4,2.7,2.3,3.2,2.6,3.6,2.5,3.,2.7,2.4,3.1)
for u,v,a in along(row,.1):
    if v<-14.5 or v>24 or u<18:
        continue
    if long<=0:
        w = widths[i%13]
    long += .1
    if long>=w/2 and last!=i:
        last = i
        house(domy,u,v,w-.03,2.5,a+pi,fronts[(5*i+2)%12],tiles[(i*7+1)%6],floors=(3,2,3,3,2,4,3)[i%7],
              style=('gable','hip','gable','mansard')[i%4],dormers=(2,1,3,2)[i%4],shop=i%3!=1,balconies=(0,2,0,3)[i%4])
    if long>=w:
        long, i = 0., i+1
# A lane with old town houses closes the green. The view passes over their roofs.
pierzeja, reach = [(u,v,a) for u,v,a in along(offset(zaułek,2.95),.05)], 1.5
for gap,w,floors,style,dormers,shop,balconies,wall,roof in (
        (0.,3.5,3,'mansard',3,True,0,'efc27c','Dach brąz'),(.02,3.9,3,'gable',2,True,2,'e9ad8a','Dach rudy'),(.02,2.8,2,'hip',1,False,0,'cfd3b4','Dach rudy'),
        (1.7,4.2,3,'gable',3,True,3,'f1dca8','Dach jasny'),(.02,3.2,3,'mansard',2,False,2,'d99f78','Dach szary'),(.02,3.4,2,'gable',2,False,0,'f0e4c6','Dach rudy'),
        (1.5,3.8,3,'gable',3,False,2,'c2ccc6','Dach brąz'),(.02,3.4,3,'hip',2,True,0,'efc99c','Dach rudy'),(1.2,3.6,2,'gable',2,False,0,'dba27a','Dach jasny'),
        (.02,3.9,3,'gable',3,False,3,'f2d88c','Dach rudy')):
    u, v, a = pierzeja[min(len(pierzeja)-1,round((reach+gap+w/2)/.05))]
    reach += gap+w
    house(domy,u,v,w,2.8,a+pi,wall,roof,floors=floors,style=style,dormers=dormers,shop=shop,balconies=balconies)
# The first house turns its corner with a round bay under a pointed roof.
u, v, a = pierzeja[round(1.5/.05)]
domy.site(u,v,0,a+pi)
lathe(domy,.02,-1.25,[(0,.52),(2.2,.52)],'efc27c',12)
for z in (.62,1.24,1.86,2.2):
    lathe(domy,.02,-1.25,[(z-.03,.56),(z+.03,.56)],'joinery',12)
lathe(domy,.02,-1.25,[(2.2,.62),(2.36,.5),(2.7,.2),(3.1,.03)],'Patyna ciemna',12)
bay = domy.at
for k in range(-2,3):
    for z in (.18,.78,1.4):
        domy.within(bay,.02+.53*sin(k*pi/6),-1.25-.53*cos(k*pi/6),0,k*pi/6)
        quad(domy,0,z,.17,.36,rng.choice(panes))
for j,(u,v,w,dep,a,floors,style,wall) in enumerate(((7.,-39.6,4.6,3.,-pi/2,3,'mansard','e9b48c'),(6.6,-45,4.2,2.8,-pi/2,3,'gable','ecd49c'),
                                                    (10.6,-35.2,3.2,2.8,pi,3,'gable','cdb98c'))):
    house(domy,u,v,w,dep,a,wall,tiles[(3*j+1)%5],floors=floors,style=style,dormers=(3,1,2)[j],shop=j==0,balconies=(0,2)[j%2])
house(domy,-17.5,-5.2,13.,2.9,-pi/2,'f0e2c4','Blacha',floors=3,storey=.7,bay=.66,rise=.8,style='hip',dormers=0,chimneys=4)
domy.done('Kamienice • Kilińskiego i Mickiewicza')
teatr = Plan().site(-20.4,10.6,0,-.5)
teatr.block(0,.2,1.,4.4,3.2,2.,'f3e6c8')
teatr.block(0,.9,1.45,3.2,1.8,2.9,'f3e6c8')
frieze(teatr,0,.2,[(1.94,4.44,3.24),(2.04,4.6,3.4),(2.1,4.4,3.2)],stucco)
teatr.block(0,.9,2.94,3.3,1.9,.08,'zinc')
teatr.block(0,-1.9,.05,3.,1.,.1,'Cokół')
for j in range(6):
    shaft(teatr,-1.3+.52*j,-1.8,.1,1.6,.08)
frieze(teatr,0,-1.7,[(1.7,3.,.8),(1.9,3.1,.9),(1.96,3.1,.9)],stucco)
for j in range(5):
    quad(teatr,-1.04+.52*j,.2,.32,1.2,'honey',-1.42)
teatr.block(0,.2,2.12,4.2,3.,.04,'Blacha')
front = teatr.at
for x in (-1.8,1.8):
    window(teatr,x,.5,.4,.9)
for x in (-1.2,-.6,0.,.6,1.2):
    window(teatr,x,2.3,.26,.4)
teatr.within(front,2.2,.2,0,pi/2)
for x in (-.95,0.,.95):
    window(teatr,x,.5,.4,.9)
teatr.within(front,1.6,.9,0,pi/2)
for x in (-.45,.45):
    window(teatr,x,2.3,.26,.4)
teatr.done('Teatr w Plantach')
plots.reserve(*lay(-20.4,10.6),5.,5.,turn-.5,fixed=True)

group('17  •  Drzewa')


class Grove:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self,name,breeze=.35):
        self.name, self.breeze = name, breeze
        self.leaves, self.wood = Batch(leaves), Plan()

    def tree(self,x,d,h,r,*,n=300,tones=(1,1,2,2,3),trunk=.2,bark='Bark'):
        z = level(x,d)-.04
        look = Random(round(x*971)+round(d*389))
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.move(x,d,z).vertical(0,0,0,.56*h,.024*h+.01,bark,.016*h,5)
        middle, tall = h*(1+trunk)/2, h*(1-trunk)/2
        first = look.uniform(0,pi)
        lobes = [(0.,0.,-.05,.8),(look.uniform(-.14,.14),look.uniform(-.14,.14),.42,.58)]
        lobes += [(.5*cos(first+j*2*pi/6),.5*sin(first+j*2*pi/6),look.uniform(-.42,.2),look.uniform(.46,.64))
                  for j in range(6)]
        total = sum(q*q for *_,q in lobes)

        def at(a,b,c):
            return xyz(x+a,d+b,z+c)
        for a,b,c,q in lobes:
            m, first = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), first+2.39996*j
                o = Vector((e*cos(t),e*sin(t),s))
                f = q*look.uniform(.88,1.08)
                p = Vector(((a+o.x*f)*r,(b+o.y*f)*r,middle+(c+o.z*f)*tall))
                lean = Vector((-sin(t),cos(t),0)).lerp(o.cross(Vector((-sin(t),cos(t),0))),look.random())
                lean = (lean+o*look.uniform(-.34,.34)).normalized()
                wide = (o.cross(lean)+o*look.uniform(-.3,.3)).normalized()
                l = r*look.uniform(.1,.165)
                i = look.choice(tones)
                if s<-.2 and look.random()<.6:
                    i = 0
                self.leaves.face([at(*(p+w)) for w in (-lean*l,wide*l*.62,lean*l,-wide*l*.62)],i)
        # The core keeps the light from shining straight through the crown.
        core = [[(r*q*cos(j*pi/3),r*q*sin(j*pi/3),middle+tall*c) for j in range(6)]
                for c,q in ((-.8,.42),(-.1,.8),(.62,.5))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([at(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([at(*w) for w in core[2]],5)
        span.finish()

    def fir(self,x,d,h,r,*,n=200,slim=False):
        """A spruce, or with slim a columnar thuja."""
        z = level(x,d)-.04
        look = Random(round(x*571)+round(d*289))
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.move(x,d,z).vertical(0,0,0,.3*h,.03*h,'Bark',.02*h,5)
        for j in range(n):
            t = (j+.5)/n
            a, q = 2.39996*j, r*((1-t)**.8*(1.-.25*(round(9*t)%2)) if not slim else min(1.,3.4*(1-t),.55+4*t))
            out, side = Vector((cos(a),sin(a),-.5 if not slim else .9)), Vector((-sin(a),cos(a),0))
            p = Vector((q*cos(a),q*sin(a),h*(.08+.9*t)))
            l = r*look.uniform(.26,.42)*(1.2-.6*t)
            i = look.choice((0,0,5,1))
            self.leaves.face([xyz(x+w.x,d+w.y,z+w.z) for w in (p-side*l*.6,p+out*l*.7,p+side*l*.6,p-out*l*.5)],i)
        core = [[(q*r*cos(j*pi/3),q*r*sin(j*pi/3),h*t) for j in range(6)] for t,q in ((.08,.7),(.5,.42 if not slim else .8),(.96,.03))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(x+a,d+b,z+c) for a,b,c in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        span.finish()

    def clipped(self,u,v,w,l,h,n=420):
        """A block of hornbeam with straight sides, w along the palace front and l along its axis."""
        x, d = lay(u,v)
        look = Random(round(x*771)+round(d*189))
        span = TreeSpan(x,d,-.04,self.leaves)
        at = lambda a,b,c: xyz(*lay(u+a,v+b),c)
        faces = [((0,0,1),w,l),((0,-1,0),w,h),((-1,0,0),l,h),((1,0,0),l,h)]
        for (nx,ny,nz),long,tall in faces:
            for _ in range(round(n*long*tall/(w*l+w*h+2*l*h))):
                a, b = look.uniform(-.5,.5)*long, look.uniform(-.5,.5)*tall
                c, r = (a,b,h) if nz else ((a,-l/2,h/2+b) if ny else (nx*w/2,a,h/2+b)), look.uniform(.08,.13)
                t, i = look.uniform(0,pi), look.choice((0,1,1,2) if nz else (0,0,1,5))
                e1 = (cos(t),sin(t),look.uniform(-.4,.4)) if nz else ((cos(t),look.uniform(-.4,.4),sin(t)) if ny else (look.uniform(-.4,.4),cos(t),sin(t)))
                e2 = (-sin(t),cos(t),0) if nz else ((-sin(t),0,cos(t)) if ny else (0,-sin(t),cos(t)))
                self.leaves.face([at(*(c[k]+r*(p*e1[k]+.62*q*e2[k]) for k in range(3))) for p,q in ((-1,0),(0,1),(1,0),(0,-1))],i)
        g = .97
        core = [(p*g*w/2,q*g*l/2,z) for z in (-.02,g*h) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for f in ((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.leaves.face([at(*core[k]) for k in f],5)
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.done(self.name+' • pnie')


walks = [(mickiewicza,2.5),(kilinskiego,2.2),(palacowa,2.5)]
walks += [(winding(path),.75) for path in ([(-14.2,-24),(-14.6,-14),(-14.,-4),(-14.6,6),(-13.6,18),(-14,27)],
          [(-14.6,-13.4),(-22,-15),(-30,-14),(-40,-16)],[(-14.2,2),(-22,4),(-31,2.4),(-42,4)],[(-22,-15),(-25,-6),(-22,4),(-26,14),(-23,26)],
          [(0,21.4),(-3,22.6),(-13.6,22.9),(-30,23.6)],[(0,21.4),(5,22.8),(12,23.2),(19.4,22.4)],[(18.6,-9),(15.4,-3.6),(14.4,2),(14.3,6.4),(16.2,8.6),(14.5,11.6),(14.4,17),(14.6,22.6)])]
walks += [(skwer,.8),(zaułek,1.3),(dolna,2.3),(offset(mickiewicza,2.75),.5)]
walks = [([(u,v) for u,v,_ in along(path,.5)],wide) for path,wide in walks]
standing = []


def room(u,v,r,gap=1.):
    """Whether a tree may stand here, clear of streets, walks, houses, water and its neighbours."""
    if any(hypot(u-a,v-b)<w for path,w in walks for a,b in path):
        return False
    if any(hypot(u-a,v-b)<.7 for staw in stawy for a,b in staw) or any(((u-c)/2.)**2+((v-e)/3.3)**2<1 for c,e in ((17.2,1.6),(17.,13.6))):
        return False
    return plots.fits(*lay(u,v),1.1*r,1.1*r) and all(hypot(u-a,v-b)>gap*(r+q) for a,b,q in standing)


park = Grove('Crown clusters • Planty')
species = ((1,1,2,2,3),(0,1,1,2),(1,2,3,3,4),(0,0,1,1),(2,3,3,4),(1,2,2))
for box_,count,size,gap in (((-42,-12.9,-24,23),1500,(1.,1.45),.86),((13.7,19.2,-12,21.5),300,(.85,1.2),.95),((-12,19,23.6,25.6),26,(.55,.75),1.4)):
    for _ in range(count):
        u, v, r = rng.uniform(*box_[:2]), rng.uniform(*box_[2:]), rng.uniform(*size)
        if u<-12 and u+r>-12.2:
            continue
        # Lawns stay open where the paths meet.
        if hypot(u+22,v+13)<3.2 or hypot(u+27,v-2)<2.6 or hypot(u-18.,v-7.4)<2.4 or (u>13 and (-5<v<1 or 6<v<11) and u<18.4):
            continue
        x, d = lay(u,v)
        if seen(x,d,1.) and room(u,v,r,gap):
            standing.append((u,v,r))
            kind = rng.random()
            if kind<.1:
                park.fir(x,d,rng.uniform(2.6,3.6),r*.75)
            elif kind<.24:
                park.tree(x,d,rng.uniform(2.7,3.3),.72*r,n=560,tones=(2,3,3,4,4),trunk=.3,bark='white')
            else:
                park.tree(x,d,rng.uniform(2.1,2.7)*r**.5,r,n=1000,tones=rng.choice(species),trunk=rng.uniform(.14,.22))
park.done()
aleja = Grove('Lime trees • Aleje')
for path,o,step,start in ((mickiewicza,2.05,3.1,1.),(mickiewicza,-2.05,4.4,2.4),(kilinskiego,1.8,3.,7.),(palacowa,2.05,3.4,2.),(palacowa,-2.05,3.4,2.),(dolna,1.8,3.2,3.4)):
    for u,v,a in along(offset(path,o),step,start):
        x, d = lay(u,v)
        if seen(x,d,1.) and hypot(u,v-rondo[1])>5.2 and abs(u)>2:
            standing.append((u,v,.8))
            aleja.tree(x,d,rng.uniform(1.9,2.2),rng.uniform(.74,.86),n=760,tones=(1,2,2,3),trunk=.26)
for u,v in ((3.5,-12.9),(6.4,-12.7),(-3.5,-12.9),(-6.4,-12.7)):
    aleja.fir(*lay(u,v),2.1,.36,n=260,slim=True)
for u,v,h,r in ((-9.7,-33.4,2.1,.9),(-15.2,-33.6,2.3,1.),(-20.6,-33.3,2.5,1.05),(-26.6,-32.9,2.4,1.),(-5.1,-35.2,2.2,.95),(-4.,-37.9,2.4,1.),(-8.9,-37.7,2.1,.9),
                (-15.4,-37.2,2.2,.95),(-20.2,-36.2,2.,.85),(-24.4,-35.8,2.2,.95),(-31.,-34.6,2.4,1.),(-14.6,-41.8,2.2,.72),(-26.9,-39.7,2.3,.76),(-34.6,-37.6,2.4,1.),
                (-4.6,-46.6,2.3,.95),(-4.4,-50.4,2.4,1.),(4.6,-36.4,2.4,1.),(10.,-39,2.6,1.1),
                (15.4,-17.4,2.5,1.05),(17.6,-14.6,2.3,.95),(14.8,-12.2,2.6,1.1),(17.4,-20.,2.2,.9),(14.6,-21.4,2.3,.95)):
    x, d = lay(u,v)
    if seen(x,d,1.):
        standing.append((u,v,r))
        aleja.tree(x,d,h,r,n=960,tones=rng.choice(species))
aleja.done()
krzewy = Grove('Summer leaves • Krzewy',.2)
for u0,v0,u1,v1,n in ((-15.1,-40.8,-14.1,-40.95,3),(-6.8,-33.4,-11.4,-33.2,5),(-14.4,-34.4,-30,-33.6,10),(-5.4,-38.6,-10.4,-38.,5),(-16,-36.6,-30,-34.9,9),
                      (-3.6,-44,-3.6,-52,6),(-27.4,-38.55,-26.4,-38.7,3),(13.8,-24.,13.6,-15.6,7),(-13.4,-24,-13.2,-15.4,7),(-13.3,-1,-13,17,11),
                      (13.8,3.6,14,17,5),(18.8,-1,19.4,16,10),(-12.6,21.6,-26,22,8),(4,24,15,24,7),(4.4,-34.2,8.6,-34,4),(-19.6,-14.4,-19.8,2,7),(14.4,-9.6,18.4,-10.6,4)):
    for i in range(n):
        t = (i+rng.uniform(.2,.8))/n
        u, v = u0+(u1-u0)*t+rng.uniform(-.2,.2), v0+(v1-v0)*t+rng.uniform(-.2,.2)
        x, d = lay(u,v)
        r = rng.uniform(.28,.5)
        if seen(x,d,1.) and room(u,v,.4*r,.5):
            krzewy.tree(x,d,1.5*r,r,n=120,tones=rng.choice(species),trunk=.02)
for q in (4.4,6.6,8.8,11.,13.2,15.4):
    krzewy.clipped(-11.7,q+1.1,.9,1.75,.85)
krzewy.done()

group('18  •  Katedra, ratusz, cerkiew i św. Roch')


def ostrołuk(p,x,z,w,h,m,y=-.02):
    """A pointed window or a white blind panel."""
    p.add([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+.72*h),(x,y,z+h),(x-w/2,y,z+.72*h)],[(0,1,2,3,4)],m)


def dach(p,x0,x1,y0,y1,z,rise,m,end):
    """A pitched roof whose ridge runs along y, with its gables."""
    x = (x0+x1)/2
    vs = [(x0-.05,y0,z),(x,y0,z+rise),(x1+.05,y0,z),(x0-.05,y1,z),(x,y1,z+rise),(x1+.05,y1,z)]
    p.add(vs,[(0,1,4,3),(1,2,5,4)],m)
    p.add(vs,[(0,2,1),(3,4,5)],end)


def katedra():
    """St Mary's from behind: the small old parish church, then the brick nave, then the two spires."""
    p, B = Plan(), 'Cegła'
    home = p.at
    for s in (-1,1):
        p.within(home,s*.8,0)
        tower = p.at
        p.block(0,0,1.95,.8,.8,3.9,B)
        for z in (1.3,2.5,3.88):
            p.block(0,0,z,.9,.9,.09,'white')
        for a in range(4):
            p.within(tower,0,0,0,a*pi/2)
            for x in (-.33,.33):
                p.block(x,-.42,1.9,.13,.1,3.8,B)
            for x in (-.14,.14):
                ostrołuk(p,x,1.42,.17,.95,'white',-.412)
                ostrołuk(p,x,2.68,.2,1.,'white',-.412)
                ostrołuk(p,x,2.74,.11,.82,'smoke',-.42)
            ostrołuk(p,0,.4,.3,.8,'white',-.412)
            p.add([(-.4,-.41,3.9),(.4,-.41,3.9),(0,-.41,4.6)],[(0,1,2)],B)
            p.add([(-.22,-.42,3.98),(.22,-.42,3.98),(0,-.42,4.38)],[(0,1,2)],'white')
        p.within(tower)
        for x in (-.38,.38):
            for y in (-.38,.38):
                lathe(p,x,y,[(3.9,.1),(4.3,.09),(4.36,.12),(4.95,.01)],B,5)
        lathe(p,0,0,[(3.9,.42),(4.5,.37),(7.1,.02)],'Łupek',8,pi/8)
        p.block(0,0,7.2,.025,.025,.34,'bronze')
        p.block(0,0,7.24,.15,.025,.03,'bronze')
    p.within(home)
    p.block(0,3.3,.98,1.5,6.4,1.96,B)
    dach(p,-.75,.75,.1,6.5,1.96,1.15,'Dach rudy',B)
    for s in (-1,1):
        p.block(s*1.06,3.2,.58,.66,5.8,1.16,B)
        p.add([(s*1.45,.3,1.14),(s*.74,.3,1.56),(s*.74,6.1,1.56),(s*1.45,6.1,1.14)],[(0,1,2,3)[::s]],'Dach rudy')
        p.within(home,s*1.39,3.2,0,s*pi/2)
        for j in range(7):
            x = (j-3)*.82
            p.block(x+.41,-.06,.6,.12,.18,1.2,B)
            ostrołuk(p,x,.22,.36,.84,'white')
            ostrołuk(p,x,.27,.25,.7,('smoke','honey')[j%3==1],-.03)
        p.within(home,s*.75,3.2,0,s*pi/2)
        for j in range(7):
            ostrołuk(p,(j-3)*.82,1.58,.2,.34,'white')
        # The transept with its tall window.
        p.within(home,s*1.,4.3,0,s*pi/2)
        p.block(0,0,.98,1.2,1.7,1.96,B)
        dach(p,-.6,.6,-.86,1.,1.96,1.,'Dach rudy',B)
        ostrołuk(p,0,.5,.62,1.5,'white',-.87)
        ostrołuk(p,0,.56,.48,1.34,'honey',-.88)
        for x in (-.22,0,.22):
            ostrołuk(p,x,2.08,.13,.5 if x==0 else .3,'white',-.87)
        for x in (-.6,.6):
            lathe(p,x,-.8,[(0,.12),(2.2,.1),(2.26,.13),(2.8,.01)],B,5)
    p.within(home)
    lathe(p,0,6.4,[(0,.76),(1.96,.76),(2.02,.84),(3.,.03)],B,8,pi/8)
    lathe(p,0,6.4,[(1.97,.86),(3.02,.03)],'Dach rudy',8,pi/8)
    lathe(p,0,4.3,[(2.9,.17),(3.4,.15),(3.44,.2),(4.7,.01)],'Łupek',6)
    p.block(0,8.5,.6,1.5,2.4,1.2,'white')
    hip(p,-.86,.86,7.24,9.8,1.2,.75,'Dach brąz')
    lathe(p,0,8.3,[(1.8,.14),(2.2,.14),(2.3,.2),(2.45,.1),(2.8,.01)],'Patyna ciemna',8)
    for a,x0 in ((pi/2,.75),(-pi/2,-.75)):
        p.within(home,x0,8.5,0,a)
        for x in (-.7,0,.7):
            arch(p,x,-.02,.4,.22,.5,.11,'smoke',5)
    return p


def ratusz():
    """The town hall on its square: a low house of four pavilions. Its clock tower is a part of its own."""
    p, q = Plan(), Plan()
    p.block(0,0,.36,2.5,1.1,.72,'cream')
    hip(p,-1.35,1.35,-.65,.65,.72,.55,'Dach rudy')
    for x in (-1.15,1.15):
        for y in (-.62,.62):
            p.block(x,y,.4,.62,.56,.8,'cream')
            frieze(p,x,y,[(.78,.74,.68),(.84,.76,.7),(1.02,.6,.54),(1.24,.34,.28),(1.42,.02,.02)],'Dach rudy')
            for t in (-.13,.13):
                quad(p,x+t,.22,.12,.3,'smoke',y-.29)
    for j in range(5):
        arch(p,(j-2)*.36,-.56,.08,.2,.46,.1,('smoke','honey')[j%2],5)
    q.block(0,0,1.15,.62,.62,1.7,'cream')
    for z in (1.2,1.98):
        q.block(0,0,z,.7,.7,.06,'white')
    for a in range(4):
        q.move(0,0,0,a*pi/2)
        q.add([(.17*cos(j*pi/6),-.32,1.66+.17*sin(j*pi/6)) for j in range(12)],[tuple(range(12))],'opal')
        for x in (-.27,.27):
            q.block(x,-.32,1.1,.07,.05,1.6,'white')
    q.move()
    lathe(q,0,0,[(2.,.3),(2.36,.28),(2.4,.34)],'cream',8,pi/8)
    lathe(q,0,0,[(2.39,.36),(2.5,.36),(2.7,.24),(2.82,.1),(2.9,.13),(3.,.05),(3.4,.01)],'Patyna',8,pi/8)
    return p, q


def cerkiew():
    """St Nicholas's: a Greek cross under one green dome, the bell tower on the far side."""
    p, W = Plan(), 'cream'
    p.block(0,0,.75,1.5,2.7,1.5,W)
    p.block(0,0,.75,2.7,1.5,1.5,W)
    for a in range(4):
        p.move(0,0,0,a*pi/2)
        p.add([(-.8,-1.36,1.5),(.8,-1.36,1.5),(0,-1.36,1.9),(-.8,0,1.5),(.8,0,1.5),(0,0,1.9)],[(0,1,2),(0,2,5,3),(1,4,5,2)],'Patyna')
        polygon(p,[(-.78,1.5),(.78,1.5),(0,1.88)],-1.4,.05,'white')
        for x in (-.62,.62):
            p.block(x,-1.37,.75,.14,.07,1.5,'white')
        for x in (-.3,0,.3):
            arch(p,x,-1.36,.4,.17,.75,.085,'smoke',5)
    p.move()
    lathe(p,0,-1.35,[(0,.5),(1.15,.5),(1.2,.56)],W,10)
    lathe(p,0,-1.35,[(1.2,.56),(1.45,.36),(1.56,.02)],'Patyna',10)
    lathe(p,0,0,[(1.5,.8),(2.3,.8),(2.32,.88),(2.4,.88)],W,16)
    for j in range(12):
        a = j*pi/6
        p.move(.8*cos(a),.8*sin(a),0,a+pi/2)
        arch(p,0,-.01,1.72,.17,.5,.085,'honey' if j%3==1 else 'smoke',5)
    p.move()
    lathe(p,0,0,[(2.4+.86*sin(j*pi/16),max(.03,.86*cos(j*pi/16))) for j in range(9)],'Patyna',20)
    lathe(p,0,0,[(3.2,.13),(3.4,.12),(3.46,.16),(3.6,.02)],'Złocenie',8)
    for z,w in ((3.8,.03),(3.74,.2),(3.84,.12)):
        p.block(0,0,z,w,.03,.5 if w<.05 else .03,'Złocenie')
    p.block(0,2.1,1.35,.9,.9,2.7,W)
    p.block(0,2.1,2.7,1.02,1.02,.1,'white')
    for a in range(4):
        p.move(0,2.1,0,a*pi/2)
        arch(p,0,-.46,1.8,.34,.7,.17,'smoke',6)
    p.move()
    lathe(p,0,2.1,[(2.74,.46),(2.95,.44),(3.15,.3),(3.25,.12),(3.7,.1),(4.3,.01)],'Patyna',8,pi/8)
    return p


def roch():
    """St Roch's: a stepped star of concrete and an openwork tower with the Madonna on a crown."""
    p, W = Plan(), 'Beton'
    star = lambda r,z,q=.8,y=0.: [(r*(1 if j%2==0 else q)*cos(j*pi/8),y+r*(1 if j%2==0 else q)*sin(j*pi/8),z) for j in range(16)]
    for r,z0,z1 in ((2.1,0,1.),(1.55,.95,1.9),(1.05,1.85,2.6)):
        rings(p,[star(r,z0),star(r,z1)],W)
        for a,b in zip(star(r,z1),star(r,z1)[1:]+star(r,z1)[:1]):
            top = ((a[0]+b[0])/2,(a[1]+b[1])/2,z1+.34)
            p.add([a,b,top],[(0,1,2),(2,1,0)],W)
            c = [tuple(1.012*(u+(v-u)*t) for u,v in zip(a[:2],b[:2])) for t in (.3,.7)]
            p.add([(*c[0],z0+.3),(*c[1],z0+.3),(*c[1],z1-.16),(*c[0],z1-.16)],[(0,1,2,3)],'smoke' if (a[0]*7)%2<1.4 else 'honey')
    lathe(p,0,0,[(2.6,.85),(3.2,.06)],'cool',8)
    y = -1.5
    for r,z0,z1 in ((.62,0,3.1),(.52,3.1,5.),(.41,5.,6.5),(.28,6.5,7.5)):
        lathe(p,0,y,[(z0,.7*r),(z1,.7*r)],'c3c4c4',8)
        for j in range(8):
            a = j*pi/4+pi/8
            p.block(r*cos(a),y+r*sin(a),(z0+z1)/2,.15*r+.03,.15*r+.03,z1-z0,W)
        for i in range(round((z1-z0)/.42)):
            lathe(p,0,y,[(z0+.42*i,1.02*r),(z0+.42*i+.09,1.02*r)],W,8,pi/8)
        lathe(p,0,y,[(z1-.05,1.16*r),(z1+.06,1.16*r)],W,8,pi/8)
    for j in range(8):
        a = j*pi/4
        p.tube((.22*cos(a),y+.22*sin(a),7.5),(.3*cos(a),y+.3*sin(a),7.86),.03,W,.01,4)
    lathe(p,0,y,[(7.5,.13),(7.8,.1),(8.1,.07),(8.2,.03),(8.26,.05),(8.34,.01)],'white',6)
    # The wall round the hilltop with a turret on every corner.
    for a in range(4):
        p.move(0,0,0,a*pi/2+pi/4)
        p.block(0,-3.1,.12,6.2,.12,.5,W)
        lathe(p,3.1,-3.1,[(-.2,.32),(.8,.3),(.84,.4),(1.35,.02)],W,8)
    p.move()
    return p


def opera():
    """The opera house: blocks behind trellises with climbing plants, on a grassy mound."""
    p = Plan()
    rings(p,[[(x*k+.2,y*k,z) for x,y in ((-3.,-1.7),(3.,-1.7),(3.,2.),(-3.,2.))] for z,k in ((-.4,1.15),(.25,.9),(.4,.8))],'Trawnik')
    for x,y,w,d,h in ((-.5,.3,2.6,2.2,2.),(1.55,.5,1.5,1.7,1.5),(-.1,.8,1.4,1.2,2.9),(-2.3,.5,1.,1.4,1.2)):
        p.block(x,y,h/2,w,d,h,'4f7a3a')
        p.block(x,y,h,w+.1,d+.1,.09,'c3c4b6')
        for a,off,span in ((0,d/2,w),(pi/2,w/2,d),(-pi/2,w/2,d)):
            p.move(x,y,0,a)
            n = round(span/.24)
            for i in range(n+1):
                p.block((i/n-.5)*span,-off-.06,h/2,.05,.08,h,'a3aa94')
            quad(p,0,.45,.9*span,.3,'honey',-off-.02)
        p.move()
    return p


def gmach():
    """The former party house, now the university: a heavy stone front with tall pillars."""
    p, W = Plan(), 'e9dcc2'
    for x,w,h,y in ((0,2.4,2.5,-.15),(-2.2,2.,2.,0),(2.2,2.,2.,0)):
        p.block(x,.5+y,h/2,w,1.3,h,W)
        p.block(x,.5+y,h,w+.12,1.42,.09,'Cokół')
        for i in range(4 if h<2.2 else 5):
            for j in range(round(w/.33)):
                q = x+(j-(round(w/.33)-1)/2)*.33
                quad(p,q,.18+.45*i,.17,.27,('smoke','cool','smoke','honey')[(3*i+5*j)%4],y-.165)
    for j in range(6):
        p.block((j-2.5)*.42,-.48,1.05,.13,.13,2.1,'Beton')
    p.block(0,-.45,2.14,2.5,.3,.14,'Beton')
    return p


def duch():
    """The church of the Holy Spirit: five concrete flames."""
    p = Plan()
    for x,y,r,h in ((0,0,1.,6.),(-1.3,-.4,.8,3.6),(1.3,-.4,.8,3.6),(-.8,1.,.8,3.8),(.8,1.,.8,3.8)):
        lathe(p,x,y,[(0,.9*r),(.16*h,r),(.36*h,.9*r),(.56*h,.56*r),(.76*h,.22*r),(h,.03)],'Beton',8)
        for a in range(8):
            q = a*pi/4+pi/8
            p.tube((x+.98*r*cos(q),y+.98*r*sin(q),.16*h),(x+.56*r*cos(q),y+.56*r*sin(q),.56*h),.05,'Patyna ciemna',n=3)
    p.block(0,0,6.3,.05,.05,.7,'bronze')
    p.block(0,0,6.4,.36,.05,.05,'bronze')
    return p


def beyond(x,d):
    """The town starts behind the lower garden and climbs down to it on the right."""
    p, q = unlay(x,d)
    return q>27.6 or (p>28.6 and q>4)


def quarter(x,d):
    u, top = town.lens.see(x,d,town.ground(x,d))
    if d<42 and u<-3:
        return 'villas' if sin(1.3*x)>-.4 else 'quarter'
    if d<58:
        return 'old' if -1<u<8 else 'quarter'
    if abs(u)>14.5+1.5*sin(.3*x) and 60<d<98:
        return 'estate'
    return ('quarter','villas','old','quarter','villas','quarter')[int(abs(sin(.7*x+1.3*d)*97))%6]


group('19  •  Miasto')
walls = ('f3e6cb','eed9ab','e8c9a0','f6efe0','dfd3bf','d9c0a5','efe0c8','e2b48d','cfd0c4','f2dcb0','e7e0d3')
roofs = ('b4573d','9d4f3b','c76a49','8a4a3a','a9624c','7d828a','9aa0a4')
wieża = town.spot(1.1,.4075)
town.hill(*wieża,8.,2.3,6.)
placed = {}
for name,parts,u,top,a,k,flood in (
        ('Katedra',katedra(),5.6,.4335,pi+.42,.9,.28),('Św. Roch',roch(),1.1,.4075,.1,.6,.5),('Cerkiew św. Mikołaja',cerkiew(),-1.7,.4215,.35,.9,.35),
        ('Ratusz',ratusz()[0],2.9,.4335,.3,1.,.06),('Opera',opera(),-5.9,.4235,-.2,1.05,.15),('Gmach uniwersytetu',gmach(),-9.4,.4315,-.3,.95,.25),
        ('Kościół Ducha Świętego',duch(),15.5,.4085,.2,.66,.2)):
    x, d = town.spot(u,top)
    placed[name] = x, d
    town.put(parts,x,d,a,name=name,flood=flood,scale=k,clear=.7,sink=.05,
             haze=town.air(d)*(.45 if name in ('Św. Roch','Cerkiew św. Mikołaja') else .8))
x, d = placed['Ratusz']
town.put(ratusz()[1],x,d,.3,name='Ratusz • Wieża zegarowa',flood=.45,sink=.05,haze=.8*town.air(d))
town.reserve(x-.6,d-3.4,6.4,4.4,.3)
town.reserve(wieża[0]+.5,wieża[1]-7.5,6.5,9.)
town.avenue([(x-1.6,d+2.2),(x-3.6,d+12),(wieża[0]+1.2,wieża[1]-10),(wieża[0],wieża[1]-3.4)],1.3)
town.avenue([(-52,36),(-24,31.4),(-4,29.4),(8.,25.6)],1.4,trees=False,lamps=False)
town.fill(kinds=quarter,walls=walls,roofs=roofs,floors=(3,3,4),leafy=1.5,parks=.08,lamps=0,where=beyond,slabs=(4,5,5,9),
          old=('gable',),roof=('gable','hip'))
town.stats()

group('20  •  Puszcza Knyszyńska')
łąki = bd.plain('Łąki',11,near=104.,far=152.,level=town.base(104.)-.1,top=.3655,haze=(.14,.42),paint=60.,woods=.03,
                crops=('b9c96b','d8cf86','9dbb5c','c9d27c','aebf66','8fae55'))
# Four strips of forest. Each stands on the meadows at its own depth and leaves gaps to the next.
for name,d,haze,mist,seed,profile in (
        ('Las daleki',153.,.56,.3,3,[(-31,.46),(-20,.36),(-12,.5),(-4,.4),(4,.48),(12,.38),(20,.5),(31,.44)]),
        ('Las trzeci',131.,.4,.3,5,[(-31,.28),(-24,.32),(-18,.04),(-13,.03),(-9,.26),(-3,.32),(1,.04),(5,.03),(9,.28),(14,.32),(18,.04),(23,.28),(31,.32)]),
        ('Las drugi',121.,.26,.25,11,[(-31,.04),(-26,.3),(-20,.36),(-15,.28),(-11,.03),(-4,.02),(1,.26),(5,.34),(9,.04),(15,.03),(19,.32),(26,.36),(31,.08)]),
        ('Las bliski',111.,.15,.2,8,[(-31,.42),(-26,.36),(-21,.04),(-15,.02),(-11,.28),(-7,.32),(-3,.03),(8,.02),(12,.3),(16,.36),(20,.04),(25,.34),(31,.42)])):
    foot = town.lens.see(0,d,łąki.base(d))[1]
    bd.hills(name,profile,d,foot+.0008,haze=haze,woods=('2b4636','41603f'),seed=seed,rugged=.12,detail=.6,mist=mist)

group('21  •  Życie na ulicach')
stroje = ['c8473a','3f6c9a','e9dcc3','e0a53b','5b7f5a','7f4f73','35414f','d9d9d4','b86b4b']
look = Random(2026)
pary = []
for box_,n in (((-9,9,-14.2,-3.6),38),((-1,1,-24,-15),9),((-9,9,-16.95,-16.5),7)):
    for _ in range(n):
        u, v = look.uniform(*box_[:2]), look.uniform(*box_[2:])
        if hypot(u-.13,v+8.4)<1.93:
            continue
        if not (5<u<8.4 and v>-5.2) and all(hypot(abs(u)-a,v-b)>.7 for a,b in ((3.5,-12.9),(6.4,-12.7))):
            pary.append((*lay(u,v),.03,look.choice((1,2,2,3,4))))
for path,offs,step in ((mickiewicza,(-1.9,1.9),2.7),(kilinskiego,(-1.62,1.62),2.4),(palacowa,(-1.9,1.9),3.1),(skwer,(-.1,.1),3.4),(dolna,(-1.75,1.75),2.3)):
    for o in offs:
        for u,v,_ in along(offset(path,o),step,look.uniform(.4,2.)):
            if look.random()<.62 and (hypot(u,v-rondo[1])>4.6 or path is skwer):
                pary.append((*lay(u+look.uniform(-.2,.2),v+look.uniform(-.2,.2)),.02,look.choice((1,1,2,2,3))))
for u,v in ((-14.2,-9),(-14.1,0),(-14.6,8),(-13.9,17),(-22,-14.8),(-24.6,-7),(-22.4,3.6),(-18,2.9),(-12.,-34.6),(-13.8,-36.9),(-11.2,-36.8),
            (-5.6,22.8),(-10,22.8),(5.6,22.9),(11,23.2),(14.4,4.4),(16.,-4.4),(14.5,14),(-.4,16.6),(.3,14.3),(-.2,9.8),(-9.9,8),(-9.9,14),(9.9,12)):
    pary.append((*lay(u,v),.03,look.choice((1,2,2,3))))
strollers('Spacerowicze',1807,pary,stroje,.31)


def car(p,u,v,a,paint,k=1.):
    p.site(u,v,.03,a,1.95*k)
    rings(p,[[(x*c,y*c,z) for x,y in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for z,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(p,[[(x,y,z) for x,y in q] for z,q in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),
          (.15,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    p.block(-.04,0,.153,.13,.112,.008,paint)
    for x in (-.12,.12):
        for y in (-.078,.078):
            p.block(x,y,.035,.07,.012,.065,'iron')
    for y in (-.05,.05):
        p.block(.198,y,.075,.012,.03,.022,'opal')
        p.block(-.198,y,.075,.012,.03,.022,'c0392b')


def bus(p,u,v,a,long=2.3):
    """A low-floor city bus in red and white."""
    p.site(u,v,.03,a)
    w, h = .5, .6
    p.block(0,0,.2,long,w,.26,'c93a2c')
    p.block(0,0,.4,long-.03,w-.02,.24,'cool')
    p.block(0,0,.55,long,w,.08,'f4f1ea')
    p.block(-.2,0,.61,.9,.3,.05,'dfe3e6')
    for i in range(6):
        p.block(-long/2+.1+i*(long-.2)/5,0,.4,.05,w+.005,.24,'f4f1ea')
    p.block(long/2+.004,0,.55,.012,.34,.05,'honey')
    for x in (-long/2+.45,long/2-.4):
        p.block(x,0,.09,.2,w+.01,.18,'iron')
    for y in (-.17,.17):
        p.block(long/2+.006,y,.17,.014,.08,.05,'opal')
        p.block(-long/2-.006,y,.17,.014,.08,.05,'c0392b')


wozy = Plan()
lacke = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6')
for path,o in ((mickiewicza,.7),(kilinskiego,.55),(palacowa,.7)):
    for s in (-1,1):
        for u,v,a in along(offset(path,-s*o),1.7,look.uniform(.3,1.6)):
            if look.random()<.4 and hypot(u,v-rondo[1])>4.9 and seen(*lay(u,v),2.) and not (path is mickiewicza and -14.6<u<-9.4 and s>0):
                car(wozy,u,v,a+(0 if s>0 else pi),look.choice(lacke))
for a in (.5,2.7,4.4):
    car(wozy,2.5*cos(a),rondo[1]+2.5*sin(a),a+pi/2,look.choice(lacke))
bus(wozy,-12.,-29.9,0.)
bus(wozy,17.05,-23.6,2.05)
# Cars parked along the houses of Kiliński Street.
for u,v,a in along(offset(kilinskiego,-1.42),.98,17.):
    if look.random()<.6 and v<23:
        car(wozy,u,v,a,look.choice(lacke),.95)
for s in (-1,1):
    for u,v,a in along(offset(dolna,-.62*s),1.75,2.6+.6*s):
        if look.random()<.42 and u<-3.6 and seen(*lay(u,v),2.):
            car(wozy,u,v,a+(0 if s>0 else pi),look.choice(lacke))
for u,v,a in along(offset(zaułek,-.46),1.02,1.4):
    if look.random()<.55 and seen(*lay(u,v)):
        car(wozy,u,v,a,look.choice(lacke),.95)
wozy.done('Samochody i autobusy')


def bike(p,u,v,a,paint,rider=None):
    p.site(u,v,.03,a)
    for x in (-.11,.11):
        archivolt(p,x,-.006,.065,.055,.055,.012,.012,'iron',8,0,2*pi)
    for a,b in (((-.11,0,.065),(-.02,0,.15)),((-.02,0,.15),(.08,0,.15)),((.08,0,.18),(.11,0,.065)),((-.02,0,.15),(-.01,0,.06)),((-.01,0,.06),(.08,0,.15)),((-.11,0,.065),(-.01,0,.06))):
        p.tube(a,b,.008,paint,n=3)
    p.block(-.03,0,.175,.05,.03,.015,'iron')
    p.block(.08,0,.19,.015,.09,.012,'iron')
    if rider:
        p.tube((-.03,0,.18),(.03,0,.33),.032,rider,.036,6)
        globe(p,.045,0,.34,.032,'e0b088',7)
        for y in (-.025,.025):
            p.tube((-.02,y,.18),(.03,y,.07),.016,'31475f',n=4)
            p.tube((.03,y,.3),(.08,y,.2),.01,rider,n=4)


rowery = Plan()
for j in range(9):
    bike(rowery,-9.4+.19*j,-31.9,pi/2+.1,('2f7fb8','2f7fb8','e8e4dc')[j%3])
for path,o,step,start in ((mickiewicza,2.75,5.4,5.),(skwer,.15,9.,6.)):
    for u,v,a in along(offset(path,o),step,start):
        if seen(*lay(u,v)) and u<-3:
            bike(rowery,u,v,a+pi*(look.random()<.5),look.choice(lacke),look.choice(stroje))
rowery.done('Rowery')


def stork(p,u,v,z,a,wings=0.):
    """A white stork, standing or, with wings, gliding."""
    p.site(u,v,z,a,1.15)
    high = 0. if wings else .2
    p.tube((-.13,0,high+.06),(.1,0,high+.12),.05,'white',.04,6)
    p.tube((-.2,0,high+.05),(-.1,0,high+.07),.03,'iron',.045,5)
    p.tube((.1,0,high+.12),(.17,0,high+(.13 if wings else .28)),.026,'white',.02,5)
    p.tube((.17,0,high+(.13 if wings else .28)),(.32,0,high+(.12 if wings else .24)),.013,'d8502f',.003,4)
    if wings:
        for s in (-1,1):
            p.add([(-.07,s*.04,high+.12),(.08,s*.04,high+.12),(.07,s*.34,high+.12+wings),(-.06,s*.34,high+.12+wings)],[(0,1,2,3),(3,2,1,0)],'white')
            p.add([(-.06,s*.34,high+.12+wings),(.07,s*.34,high+.12+wings),(-.02,s*.6,high+.12+1.3*wings),(-.13,s*.52,high+.12+1.2*wings)],[(0,1,2,3),(3,2,1,0)],'iron')
    else:
        for y in (-.02,.02):
            p.tube((-.01,y,0),(0,y,high+.07),.008,'d8502f',n=3)


boćki = Plan()
for u,v,a in ((15.1,-.9,.4),(14.9,.2,2.),(19.2,10.6,2.6),(-7.4,24.6,.3),(-8.2,24.9,2.8)):
    stork(boćki,u,v,-.02,a)
for u,v,z,a in ((9.6,-2.,5.6,2.4),(11.4,.6,6.3,2.2),(8.2,1.4,6.9,2.5)):
    stork(boćki,u,v,z,a,.09)
boćki.done('Bociany')
# A nest on a pole at the edge of the lower garden, as in every village of Podlasie.
gniazdo = Plan().site(16.6,-9.6)
gniazdo.vertical(0,0,0,2.5,.05,'timber',.04,6)
lathe(gniazdo,0,0,[(2.46,.12),(2.56,.36),(2.7,.4),(2.68,.2)],'earth',11)
gniazdo.done('Gniazdo bocianie')
stado = Plan()
stork(stado,16.6,-9.6,2.6,2.4)
stork(stado,16.75,-9.5,2.6,.2)
stado.done('Bociany w gnieździe')

group('22  •  Kwiaty i ławki')
for s in (-1,1):
    bed([(s*1.18,q) for q in (-24.2,-15.4)],.2,(0,1,0,4),46)
    bed([(s*2.4,-14.4),(s*9.3,-14.4)],.2,(3,2,6,4),34)
bed([(1.05*cos(j*pi/10),rondo[1]+1.05*sin(j*pi/10)) for j in range(21)],.5,(0,1,0,1,4),110,.1,.1)
bed([(.35*cos(j*pi/5),rondo[1]+.35*sin(j*pi/5)) for j in range(11)],.6,(2,2,6,4),90,.14,.1)
bed([(klomb[0]+.7*cos(j*pi/10),klomb[1]+.7*sin(j*pi/10)) for j in range(21)],.5,(3,6,2,4),100,.1,.03)
for (u0,v0),(u1,v1),tones in (((-7.4,-33.),(-11.4,-32.9),(1,1,0,4)),((-14.2,-32.9),(-19.4,-32.9),(6,2,3,4)),((-22.,-32.9),(-29,-32.6),(0,1,1,4)),
                              ((-6.2,-37.),(-8.,-38.2),(0,2,4)),((-15.8,-36.),(-19.4,-35.8),(1,2,4)),((-22,-35.4),(-27,-34.9),(3,2,4)),
                              ((-13.2,-12),(-13.2,-2),(3,2,4)),((14.2,-14),(18,-13.2),(1,0,4))):
    bed([(u0,v0),(u1,v1)],.5,tones,44)
kwiaty.flush('Terrace flowers • Ogród i skwery')['breeze'] = .2
ławki = Plan()
for u,v,a in ((-10.5,-35.7,pi/2),(-14.7,-35.9,-pi/2),(-13.8,-34.2,.4),(-8.,-34.1,pi-.6),(-20,-34.3,pi),(-25,-33.7,pi),(-13.2,-8,pi/2),(-15.4,-2,-pi/2),(-23.6,-14,.3),
              (-3.4,21.9,.4),(6.4,22.1,-.1),(13.8,4,pi/2),(15.3,9.6,-.6)):
    ławki.site(u,v,0,a)
    ławki.block(0,0,.13,.56,.17,.03,'timber')
    ławki.block(0,.08,.24,.56,.03,.13,'timber')
    for x in (-.22,.22):
        ławki.block(x,0,.06,.03,.15,.12,'iron')
# Bus shelters and hedges of the green.
for u,v,a in ((-10.6,-31.75,pi),(-17.,-26.7,0)):
    ławki.site(u,v,0,a)
    ławki.block(0,.0,.62,1.3,.46,.04,'zinc')
    ławki.block(0,.2,.33,1.24,.02,.5,'cool')
    for x in (-.6,.6):
        ławki.block(x,-.18,.31,.03,.03,.62,'iron')
ławki.site(-4.9,-32.1)
lathe(ławki,0,0,[(0,.17),(.62,.17),(.64,.22),(.7,.2),(.82,.03)],'bottle',12)
lathe(ławki,0,0,[(.08,.178),(.56,.178)],'f0dcae',12)
ławki.site(-19.6,-32.05)
ławki.block(0,0,.3,.9,.6,.6,'3d7a4d')
ławki.block(0,0,.62,1.1,.8,.06,'f4f1ea')
quad(ławki,0,.22,.7,.26,'honey',-.312)
ławki.done('Ławki i przystanki')
żywopłot = Plan().site()
for path in ([(-6.,-32.5),(-11.4,-32.4)],[(-13.8,-32.4),(-24,-32.5),(-31,-32.3)],offset(zaułek,-1.36)[2:12],offset(zaułek,-1.36)[14:-6],
             [(4.2,-33.6),(8.6,-33.2)],[(-3.3,-33.8),(-3.3,-38.6)],[(-3.3,-44.6),(-3.3,-54)]):
    hedge(żywopłot,winding(path) if len(path)>2 else path,.26,.3,box[1])
żywopłot.done('Clipped hedges')

group('23  •  Latarnie i iluminacja')
latarnie = Plan()


def lantern(u,v,power=0.,h=1.05,arm=0.):
    x, d = lay(u,v)
    z = level(x,d)
    latarnie.move(x,d,z)
    lathe(latarnie,0,0,[(0,.05),(.12,.028),(h,.018)],'Latarnia',5)
    lathe(latarnie,0,0,[(h,.03),(h+.05,.07),(h+.16,.06),(h+.19,.012)],'opal',6)
    if power:
        lamp('Latarnia uliczna',xyz(x,d,z+h+.24),power,.09,'ffbd74')


for path,o,step,start,every,power in ((mickiewicza,1.62,3.1,2.4,2,96.),(mickiewicza,-1.62,4.4,.6,2,96.),(kilinskiego,1.36,3.1,5.4,2,80.),
                                      (kilinskiego,-1.36,3.6,18.,2,80.),(palacowa,1.62,3.4,.4,2,96.),(palacowa,-1.62,3.4,3.4,2,96.),(skwer,.6,4.6,2.,2,66.),
                                      (zaułek,-.98,4.4,1.6,2,36.),(dolna,1.5,4.,3.6,2,60.)):
    for i,(u,v,a) in enumerate(along(offset(path,o),step,start)):
        # A lamp inside a crown would make the whole tree glow, so it slides along the street.
        spots = [(u+t*cos(a),v+t*sin(a)) for t in (0.,.4,-.4,.8,-.8,1.2,-1.2,1.6,-1.6)]
        u, v = max(spots,key=lambda q: min([.15]+[hypot(q[0]-x,q[1]-y)-r for x,y,r in standing]))
        if hypot(u,v-rondo[1])>4.5 and seen(*lay(u,v)):
            lantern(u,v,power if i%every==0 else 0.)
for s in (-1,1):
    for q,power in ((-22,26.),(-19.2,0.),(-16.,26.)):
        lantern(s*1.5,q,power,.95)
    for u,q in ((5.4,-6.8),(5.4,-10.2)):
        lantern(s*u,q,26.,.95)
    for q in (5.6,9.8,13.4):
        lantern(s*1.45,q,18. if q>5.6 else 0.,.8)
for u,v,power in ((-14.9,-19,24.),(-14.8,-8.6,24.),(-14.7,3.6,24.),(-14.3,15,24.),(-26.,-14.6,24.),(-25.4,-5,0.),(-7,23.2,24.),(3.6,22.9,0.),(9.6,23.6,24.),
                  (14.9,-4.6,22.),(14.8,7.6,22.),(15,17.4,22.)):
    lantern(u,v,power,.9)
latarnie.done('Latarnie')


def wash(name,p,q,power,wide,tint='ffcb8c'):
    """A floodlight between two points of the palace plan. Brighter at night and dusk, dark by day."""
    ob = lamp(name,xyz(*lay(*p[:2]),p[2]),power,wide,tint,xyz(*lay(*q[:2]),q[2]))
    # A narrow cone keeps the paving next to the lamp dark.
    ob.data.spread = 1.9
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.4,evening=.12,dusk=.75,night=1.)[phase],frame)


for u in (-2.6,0.,2.6):
    wash('Pałac • Fasada',(1.1*u,-6.4,.25),(1.1*u,-2.4,3.),70,1.2)
for s in (-1,1):
    wash('Pałac • Wieża',(s*3.6,-4.6,4.6),(s*3.55,-1.9,4.6),34,.8)
    wash('Pałac • Galeria',(s*7.6,-4.8,.25),(s*7.6,-2.1,2.),26,1.)
    wash('Pałac • Pawilon',(s*11.-(.4 if s<0 else 1.4),-20.4,2.4),(s*11.,-15.8,1.4),36,1.2)
wash('Pałac • Skrzydło',(5.6,-8.2,.25),(9.7,-7.4,2.8),34,1.2)
wash('Brama Gryfa',(-.6,-28.4,.25),(0.,-25.4,2.6),46,.9)
wash('Ogród • Haft',(-5.4,3.6,3.4),(-5.4,10,.2),40,2.2,'fff0cf')
wash('Ogród • Haft',(5.4,18.4,3.4),(5.4,11,.2),30,2.2,'fff0cf')
for name,h,back,power in (('Św. Roch',2.6,4.,30),('Cerkiew św. Mikołaja',2.,3.6,14)):
    x, d = placed[name]
    z = level(x,d)
    ob = lamp(name+' • iluminacja',xyz(x-.6,d-back,z+.9*h),power,1.1,'ffd9a8',xyz(x,d,z+1.1*h))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.4,evening=.12,dusk=.75,night=1.)[phase],frame)
