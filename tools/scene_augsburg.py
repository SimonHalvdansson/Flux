"""Augsburg. Elias Holl's town hall and the Perlach tower, with Maximilianstraße running out towards the Alps.

The eye hangs over Karolinenstraße, north-west of Rathausplatz, and looks south-south-east at about 1:6.
The tram leads from the lower edge to the foot of the tower, past the town hall and on to St Ulrich and Afra.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 14., 196., 4.75
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, foliage

plots, wahl, glut = Plots(), Random(1615), []

for name,tone,shade in (
        ('Putz weiß','f5efe1','dacfba'), ('Putz creme','f3e0b6','d5ba86'), ('Putz ocker','e9ba6c','c58f48'),
        ('Putz rosa','e7b49e','c48b76'), ('Putz grün','c5d0ae','99a885'), ('Putz grau','d8d2c6','b2aa9b'),
        ('Putz blau','bdccd3','91a5af'), ('Putz rot','cb7a60','a65846'), ('Putz gelb','f3d38c','d3aa5a'),
        ('Putz Fuggerei','e0a44e','b97b30'), ('Fensterladen','3f6b4c','2b4c36'),
        ('Putz graugrün','98a58a','72806a'), ('Putz braun','957658','70553e'), ('Putz Sandstein','dcc394','b59a69'),
        ('Tramrot','c5303a','a0252e'), ('Tramgrün','28563f','1c3f2e'), ('Rathausputz','f4eeda','dcd2b8'), ('Perlachputz','f5efe0','dcd2bd'),
        ('Quader','a9a288','877f66'), ('Quader hell','cfc8b2','aca48b'), ('Nagelfluh','90897c','6e675b'), ('Nagelfluh hell','b2aa9b','8e8677'),
        ('Rahmen','f8f3e7','ddd5c5'),
        ('Haustein','bdb6a9','958d80'), ('Haustein hell','ddd6c8','bab1a1'), ('Rotmarmor','b5735f','8c5142'),
        ('Kopfstein','948c83','70695f'), ('Pflaster','7f7a75','5f5a55'), ('Platten','b3aa9e','90877b'), ('Fugen','8d8781','6f6963'),
        ('Intarsie','e9e4d8','cdc6b7'), ('Wiese','84984f','5b733a'), ('Hotelturm','b4c0cb','8896a4')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Ziegel','b9593f','853c2c'), ('Ziegel dunkel','984b3a','683128'), ('Ziegel hell','c9785a','9a4f3a'),
                        ('Ziegel alt','a56a58','704437'), ('Ziegel braun','8a5b4b','5d3a31'), ('Backstein','a9563f','7a3a2c')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.1)
surface('Kupfer','7db59f',.48,.22,('4c7c6d',(3.1,3.3,1.4),.012))
surface('Bronze','56695a',.42,.5,('37463b',(3.,3.,2.),.012))
surface('Gold','f0bf5b',.3,.65)
surface('Adlerfeld','edbd58',.6,texture=('cf9a3c',(3.,3.,3.),.004))
surface('Eisen','2f3638',.45,.35)
surface('Schiene','565b60',.3,.6)
surface('Holz','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Segeltuch','f7ebd0',.7)
surface('Segeltuch rot','b04a3c',.7)
surface('Laternenglas','ffe3a8',.3,glow=5.2)
dächer = ('Ziegel','Ziegel dunkel','Ziegel hell','Ziegel alt','Ziegel braun')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz rosa','Putz grün','Putz grau','Putz gelb','Putz blau','Putz rot','Putz creme')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Weg:
    """A street: a smooth line through (x, d) points, measured along its length."""
    def __init__(self, points, n=12):
        ends = [points[0]]+points+[points[-1]]
        self.path = [tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e))
                     for a,b,c,e in zip(ends,ends[1:],ends[2:],ends[3:]) for t in (i/n for i in range(n))]+[points[-1]]
        self.run = [0.]
        for (a,b),(c,e) in zip(self.path,self.path[1:]):
            self.run.append(self.run[-1]+hypot(c-a,e-b))
        self.length = self.run[-1]

    def at(self, s, out=0.):
        """Point and heading at s, `out` metres to the right of it."""
        s = min(self.length-1e-6,max(0.,s))
        i = sum(v <= s for v in self.run)-1
        t = (s-self.run[i])/(self.run[i+1]-self.run[i])
        (x,d), (u,v) = self.path[i], self.path[i+1]
        a, b = self.path[max(0,i-1)], self.path[min(len(self.path)-1,i+2)]
        h, e, g = atan2(v-d,u-x), atan2(v-a[1],u-a[0]), atan2(b[1]-d,b[0]-x)
        h = h+(1-t)*.5*sin(e-h)+t*.5*sin(g-h)
        return x+(u-x)*t+out*sin(h), d+(v-d)*t-out*cos(h), h

    def near(self, x, d):
        """Distance from the line and the station of the closest point."""
        best = 1e9, 0.
        for (a,b),(c,e),s,r in zip(self.path,self.path[1:],self.run,self.run[1:]):
            t = min(1.,max(0.,((x-a)*(c-a)+(d-b)*(e-b))/max(1e-9,(c-a)**2+(e-b)**2)))
            best = min(best,(hypot(x-a-t*(c-a),d-b-t*(e-b)),s+t*(r-s)))
        return best

    def band(self, p, lo, hi, z, m, s0=0., s1=None, step=.6, ground=None):
        """Pave the strip between two offsets."""
        s1 = self.length if s1 is None else s1
        n = max(1,round((s1-s0)/step))
        for i in range(n):
            a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
            quad = [self.at(s,o)[:2] for s,o in ((a,lo),(b,lo),(b,hi),(a,hi))]
            p.face([(x,d,z+(ground(x,d) if ground else 0.)) for x,d in quad[::-1]],m)


rathaus = -.3, 0., 0., .22  # x, d, z and turn of the front
perlach = rathaus[0]-6.75*cos(rathaus[3])-1.2*sin(rathaus[3]), rathaus[1]-6.75*sin(rathaus[3])+1.2*cos(rathaus[3])
# The rails come up Karolinenstraße, pass the town hall and turn off at Moritzplatz. Maximilianstraße runs on.
gleis = Weg([(6.8,-76.),(5.5,-62.),(4.2,-50.),(2.7,-40.5),(1.1,-32.),(-.5,-24.4),(-2.1,-17.6),(-3.6,-11.8),(-4.6,-8.2),(-4.9,-5.7),
             (-4.45,-3.75),(-3.4,-2.6),(-2.,-1.95),(-.5,-1.55),(2.6,-.86),(4.6,-.3),(5.9,.9),(6.5,3.),(6.9,6.4),(7.7,9.4),(9.6,11.2),
             (13.,12.2),(20.,13.)])
allee = ((13.4,1.75),(15.6,1.75),(17.8,1.75),(21.6,-1.7),(23.6,-1.7),(28.6,1.7),(30.6,1.7),(32.6,1.7),(30.,-1.7),(32.2,-1.7))  # trees along maxi
maxi = Weg([(6.,-3.),(6.3,1.),(6.6,4.6),(6.9,8.6),(7.3,14.),(7.7,20.),(7.8,27.),(7.5,34.),(7.2,39.)])

town = bd.City('Lechviertel',1512,near=15.,far=104.,top=.443,level=0.,turn=.3,shrink=.42,cell=(9.4,8.),
               storey=.54,pitch=.42,haze=(.05,.48),paint=60.)


group('09  •  Rathausplatz')


def boden(x, d):
    return town.ground(x,d) if d > town.near else 0.


p = city_parts()
for i in range(26):
    for j in range(23):
        x, d = -52.+4*i, -77.+4*j
        p.face([(x,d,0.),(x+4,d,0.),(x+4,d+4,0.),(x,d+4,0.)],'Kopfstein')
maxi.band(p,-7.,7.,0.,'Kopfstein',maxi.near(7.4,15.)[1],None,1.,boden)
for a,b in ((-15.,-6.),(6.,15.)):  # yards behind the rows, just below the ground of the town
    maxi.band(p,a,b,-.07,'Kopfstein',maxi.near(7.4,13.)[1],None,1.5,boden)
for i in range(10):
    for j in range(4):
        x, d = -3.+2*i, 38.+2*j
        p.face([(u,v,boden(u,v)-.09) for u,v in ((x,d),(x+2,d),(x+2,d+2),(x,d+2))],'Kopfstein')
p.draw('Road bed',0,0,0)
p = city_parts()
q = Plot(p,*rathaus)
for i in range(9):
    for j in range(8):
        a, b = -4.2+2.3*i, -2.9-2.3*j
        for u0,u1,v0,v1,m in ((a+.09,a+2.3,b-2.3,b-.09,'Pflaster'),(a,a+.09,b-2.3,b,'Fugen'),(a+.09,a+2.3,b-.09,b,'Fugen')):
            if gleis.near(*q.point((u0+u1)/2,(v0+v1)/2)[:2])[0] > 1.5:
                q.face([(u0,v0,.02),(u1,v0,.02),(u1,v1,.02),(u0,v1,.02)],m)
# White ovals in the dark cobbles, and a ribbon of them towards the portal.
def oval(u, v, a, b, turn, z, m, n=24):
    q.face([(u+a*cos(t)*cos(turn)-b*sin(t)*sin(turn),v+a*cos(t)*sin(turn)+b*sin(t)*cos(turn),z) for t in (2*pi*i/n for i in range(n))],m)


band = Weg([(1.5,-2.9),(2.5,-5.6),(4.,-9.4),(6.4,-14.6),(7.6,-17.)])
for i in range(32):
    a, b = band.length*i/32, band.length*(i+1)/32
    q.face([(*band.at(t,o)[:2],.028) for t,o in ((a,-.42),(a,.42),(b,.42),(b,-.42))][::-1],'Intarsie')
for i in range(26):
    u, v, h = band.at(band.length*(i+.5)/26)
    oval(u,v,.17,.36,h+(.5,-.5)[i%2],.034,'Pflaster',18)
for u,v,a,b in ((-3.3,-4.3,.46,.24),(-1.,-9.,.4,.2),(4.7,-4.4,.62,.3),(6.9,-3.9,.4,.2),(10.4,-4.7,.72,.34),(12.6,-6.6,.5,.25),(10.8,-9.3,.8,.38),(8.6,-10.9,.5,.25),
                (1.9,-13.6,.7,.34),(3.6,-16.2,.5,.25),(-.4,-16.8,.56,.28),(9.6,-14.1,.62,.3),(13.4,-11.6,.6,.3),(15.2,-8.2,.56,.28)):
    oval(u,v,a,b,0.,.028,'Intarsie')
p.draw('Plain',0,0,0)
p = city_parts()
gleis.band(p,-.56,.56,.025,'Platten')
gleis.band(p,-1.78,-1.6,.03,'Platten',0.,gleis.near(-2.6,-16.)[1])
gleis.band(p,1.6,1.78,.03,'Platten',0.,gleis.near(.1,-27.)[1])
for o in (-.26,.26):
    for t in (-.085,.085):
        gleis.band(p,o+t-.013,o+t+.013,.034,'Schiene')
for o in (-1.5,1.5):
    maxi.band(p,o-.05,o+.05,.02,'Platten',5.,None,.8,boden)
p.draw('Service lane',0,0,0)


group('10  •  Rathaus')


def scheibe(q, u, v, w, r, m, n=14, k=1.):
    q.face([(u+r*cos(2*pi*i/n),v,w+k*r*sin(2*pi*i/n)) for i in range(n)],m)


def spiegel(q, points, v, m):
    """A flat ornament and its mirror image, outline counterclockwise in u and w."""
    q.face([(u,v,w) for u,w in points],m)
    q.face([(-u,v,w) for u,w in points[::-1]],m)


scheiben = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','honey')


def fenster(f, u, y, z, w, h, rahmen='Rahmen', fein=1, glas=None):
    """A window in the wall v = y. From fein = 2 on it has a sill and glazing bars, from 3 on a lintel."""
    def tafel(a, b, c, e, o, m):
        f.face([(u+a,y-o,z+b),(u+c,y-o,z+b),(u+c,y-o,z+e),(u+a,y-o,z+e)],m)
    k = .034
    tafel(-w/2-k,-k,w/2+k,h+k,.012,rahmen)
    tafel(-w/2,0,w/2,h,.022,glas or wahl.choice(scheiben))
    if fein > 1:
        f.block(u,y-.035,z-.05,w+.13,.07,.035,rahmen)
        tafel(-.011,0,.011,h,.028,rahmen)
        tafel(-w/2,.62*h,w/2,.62*h+.022,.031,rahmen)
    if fein > 2:
        f.block(u,y-.035,z+h+.055,w+.11,.07,.04,rahmen)


def adler(q, v, w, k):
    """The imperial double eagle, k high, black on gold."""
    def flat(points, m, o=0.):
        spiegel(q,[(u*k,w+t*k) for u,t in points],v-o,m)
    flat([(0,.06),(.05,.1),(.13,.3),(.12,.5),(.05,.62),(0,.64)],'Eisen')
    flat([(.02,.58),(.07,.6),(.1,.7),(.16,.72),(.24,.69),(.17,.78),(.1,.8),(.04,.72)],'Eisen')
    for i in range(6):
        a, b = .92-.3*i, .92-.3*(i+1)+.05
        r = .5-.028*i
        flat([(.1,.42),(.1+.9*r*cos(b),.42+r*sin(b)),(.1+r*cos((a+b)/2),.42+1.12*r*sin((a+b)/2)),(.1+.9*r*cos(a),.42+r*sin(a))],'Eisen',.001*i)
    for a in (-.32,-.12):
        flat([(0,.2),(-.04-.5*a,-.04),(.05-.75*a,.02),(.05,.22)],'Eisen')
    flat([(.12,.2),(.16,.1),(.26,.06),(.3,.12),(.2,.17),(.15,.26)],'Eisen')
    q.face([(u*k,v-.008,w+t*k) for u,t in ((-.09,.3),(0,.22),(.09,.3),(.09,.46),(-.09,.46))],'Rotmarmor')
    q.face([(u*k,v-.008,w+t*k) for u,t in ((-.08,.84),(.08,.84),(.12,.95),(.05,.9),(0,.98),(-.05,.9),(-.12,.95))],'Gold')


def zwiebel(q, u, v, w, r, h, m='Kupfer', n=16):
    """An onion dome with a ball and a spike."""
    lathe(q,u,v,[(w,1.12*r),(w+.05*h,1.1*r),(w+.1*h,.86*r),(w+.17*h,.9*r),(w+.3*h,1.06*r),(w+.42*h,1.05*r),(w+.55*h,.84*r),
                 (w+.67*h,.48*r),(w+.77*h,.23*r),(w+.88*h,.12*r)],m,n)
    lathe(q,u,v,[(w+.86*h,.08*r),(w+.9*h,.2*r),(w+.95*h,.2*r),(w+h,.06*r)],'Gold',8)
    q.vertical(u,v,w+.98*h,w+1.28*h,.05*r,'Gold',.012,4)


def quader(f, u, y, z0, z1, seite, m='Quader', h=.19):
    """Toothed corner stones, flush with the edge u and running inwards."""
    n = max(1,round((z1-z0)/h))
    for i in range(n):
        a, b, w = z0+(z1-z0)*i/n, z0+(z1-z0)*(i+1)/n, (.2,.13)[i%2]
        f.face([(v,y,z) for v,z in ((u,a),(u-seite*w,a),(u-seite*w,b),(u,b))][::-1 if seite > 0 else 1],m)


def geländer(q, a, b, z, h=.25, m='Quader hell', step=.085):
    """A balustrade between two points (u, v) of the plan."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/step))
    quer = abs(b[0]-a[0]) < abs(b[1]-a[1])
    for w,t in ((.02,.04),(h-.02,.045)):
        q.block((a[0]+b[0])/2,(a[1]+b[1])/2,z+w,.075 if quer else abs(b[0]-a[0]),abs(b[1]-a[1]) if quer else .075,t,m)
    for i in range(n):
        t = (i+.5)/n
        q.vertical(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z+.04,z+h-.04,.025,m,.017,5)


def reihe(f, us, y, z, w, h, art='', glas=None):
    """Windows in stone frames. art: sturz, giebel or bogen on top, or an oval, a barred gitter, a round-arched tor."""
    for u in us:
        pane = glas or ('smoke' if art in ('gitter','tor') else wahl.choice(scheiben[:9]))
        if art == 'oval':
            k = h/w
            scheibe(f,u,y-.012,z+h/2,w/2+.045,'Quader',14,(h+.09)/(w+.09))
            scheibe(f,u,y-.022,z+h/2,w/2,pane,14,k)
            f.block(u,y-.03,z+h/2,.018,.012,h,'Rahmen')
            f.block(u,y-.03,z+h/2,w,.012,.018,'Rahmen')
            archivolt(f,u,y-.055,z+h+.055,w/2+.05,.07,.035,.05,'Quader',8)
            f.block(u,y-.03,z+h+.05,w+.17,.055,.025,'Quader')
            continue
        if art == 'tor':
            arch(f,u,y-.014,z-.03,w+.11,h+.085,w/2+.055,'Quader',10)
            arch(f,u,y-.024,z,w,h,w/2,pane,10)
        else:
            f.face([(u+a*(w/2+.045),y-.014,z+b) for a,b in ((-1,-.045),(1,-.045),(1,h+.045),(-1,h+.045))],'Quader')
            f.face([(u+a*w/2,y-.024,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],pane)
        if art in ('gitter','tor'):
            for a in (-.25,0.,.25):
                f.block(u+a*w,y-.034,z+h/2,.011,.012,h*(1. if a == 0 or art == 'gitter' else .93),'Eisen')
            for t in (.25,.5,.75):
                f.block(u,y-.036,z+t*h,w,.012,.011,'Eisen')
            continue
        f.block(u,y-.03,z+h/2,.02,.014,h,'Rahmen')
        for t in (.33,.67) if h > .4 else (.5,):
            f.block(u,y-.03,z+t*h,w,.014,.016,'Rahmen')
        f.block(u,y-.04,z-.06,w+.15,.08,.032,'Quader')
        if art:
            f.block(u,y-.045,z+h+.07,w+.19,.1,.035,'Quader')
        if art == 'giebel':
            polygon(f,[(u-w/2-.11,z+h+.09),(u+w/2+.11,z+h+.09),(u,z+h+.2)],y-.075,.075,'Quader')
            f.face([(u-.6*w/2,y-.08,z+h+.11),(u+.6*w/2,y-.08,z+h+.11),(u,y-.08,z+h+.165)],'Quader hell')


def haube(q, u, v, w, r):
    """The broad onion of the town hall, drawn out into a spire with a gilded ball."""
    lathe(q,u,v,[(w+a*r,b*r) for a,b in ((0.,.9),(.06,.98),(.26,1.03),(.46,1.),(.64,.88),(.78,.71),(.91,.52),(1.05,.36),(1.23,.23),
                                         (1.46,.14),(1.76,.075),(2.2,.03))],'Kupfer',24)
    lathe(q,u,v,[(w+2.16*r,.03*r),(w+2.2*r,.08*r),(w+2.27*r,.105*r),(w+2.34*r,.08*r),(w+2.38*r,.02*r)],'Gold',10)


def giebel(q, y, tief=.2):
    """The gable storey between its scrolls, with the pediment."""
    half = [(1.58,5.68),(1.58,5.8)]+[(1.43+.15*cos(t*pi/6),5.86+.15*sin(t*pi/6)) for t in range(0,5)]
    half += [(1.36-.4*sin(pi/2*i/7),6.02+.56*(1-cos(pi/2*i/7))) for i in range(8)]+[(.96,6.74)]
    polygon(q,half+[(-u,w) for u,w in half[::-1]],y,tief,'Rathausputz')
    for a in (-1,1):
        band = half[3:-1]
        for (u0,w0),(u1,w1) in zip(band,band[1:]):
            n = hypot(u1-u0,w1-w0)
            o, e = -(w1-w0)/n*.065, (u1-u0)/n*.065
            quad = [(a*u0,y-.03,w0),(a*u1,y-.03,w1),(a*(u1+o),y-.03,w1+e),(a*(u0+o),y-.03,w0+e)]
            q.face(quad if a > 0 else quad[::-1],'Quader')
            u0, w0, u1, w1 = u0-.1*o, w0-.1*e, u1-.1*o, w1-.1*e
            quad = [(a*u0,y-.03,w0),(a*u0,y+tief,w0),(a*u1,y+tief,w1),(a*u1,y-.03,w1)]
            q.face(quad if a > 0 else quad[::-1],'Quader')
        for r,o,m in ((.15,.034,'Quader'),(.1,.04,'Rathausputz'),(.06,.046,'Quader')):
            scheibe(q,a*1.43,y-o,5.86,r,m,16)
        for u in (.46,.93):
            q.block(a*u,y-.03,6.22,.09,.07,1.02,'Quader')
        arch(q,a*.7,y-.014,5.8,.29,.76,.145,'Quader',10)
        arch(q,a*.7,y-.02,5.84,.22,.7,.11,'Quader hell',10)
        arch(q,a*.7,y-.026,5.84,.13,.24,.065,'smoke',8)
        lathe(q,a*1.02,y+.08,[(6.88,.04),(6.92,.045),(6.94,.02),(6.96,.055),(7.02,.07),(7.08,.05),(7.1,.01)],'Kupfer',8)
    frieze(q,0,y+tief/2,[(6.7,2.02,tief+.06),(6.76,2.06,tief+.1),(6.8,2.3,tief+.24),(6.86,2.3,tief+.24)],'Quader')
    polygon(q,[(-1.08,6.86),(1.08,6.86),(0,7.34)],y-.02,tief+.02,'Rathausputz')
    for a in (-1,1):
        schräg = [(a*1.16,6.86),(a*1.16,6.92),(0,7.44),(0,7.32),(a*.92,6.92),(a*.92,6.86)]
        polygon(q,schräg[::-1] if a > 0 else schräg,y-.09,tief+.12,'Quader')
    scheibe(q,0,y-.034,7.05,.1,'Quader',14)
    scheibe(q,0,y-.04,7.05,.065,'smoke',14)


p = city_parts()
q = Plot(p,*rathaus)
# One metre stands for 5.8. The wings are 4.04 high to the cornice, the middle block 5.68.
W, L, M = 7.8, 6., 1.69
q.block(0,L/2,2.,W,L,4.,'Rathausputz')
q.block(0,L/2,2.8,2*M,L+.12,5.6,'Rathausputz')
q.block(0,L/2,.09,W+.08,L+.2,.18,'Quader')
q.block(0,L/2,1.21,W+.06,L+.18,.06,'Quader')
q.block(0,L/2,2.24,2*M+.05,L+.18,.05,'Quader')
frieze(q,0,L/2,[(3.9,W+.05,L+.17),(3.95,W+.09,L+.21),(3.98,W+.26,L+.36),(4.04,W+.26,L+.36)],'Quader')
frieze(q,0,L/2,[(5.5,2*M+.05,L+.18),(5.56,2*M+.1,L+.22),(5.61,2*M+.26,L+.38),(5.68,2*M+.26,L+.38)],'Quader')
flügel = [a*u for a in (-1,1) for u in (1.94,2.445,2.955,3.46)]
mitte = [a*u for a in (-1,1) for u in (.248,.752,1.267)]
reihe(q,[u for u in flügel if abs(u) != 2.445],0.,.27,.23,.24,'gitter')
reihe(q,flügel,0.,.72,.23,.25)
reihe(q,flügel,0.,1.44,.235,.46,'sturz')
reihe(q,flügel,0.,2.37,.235,.55,'giebel')
reihe(q,flügel,0.,3.47,.23,.23,'sturz')
reihe(q,[u for u in mitte if abs(u) > .3],-.06,.22,.27,.76,'tor')
reihe(q,mitte,-.06,1.46,.24,.5,'giebel')
reihe(q,mitte,-.06,2.38,.255,.78,'sturz')
reihe(q,mitte,-.06,3.38,.22,.3,'oval')
reihe(q,mitte,-.06,4.24,.26,.25)
reihe(q,mitte,-.06,5.02,.26,.25)
for u in (-1.52,-1.01,-.5,0.,.5,1.01,1.52):
    q.block(u,-.072,4.77,.1,.03,1.46,'Quader')
for a in (-1,1):
    quader(q,a*W/2,-.014,.18,3.9,a)
    quader(q,a*M,-.074,.18,3.9,a)
    quader(q,a*M,-.074,4.06,5.5,a,h=.16)
    f = Plot(q,a*W/2,0,0,a*pi/2)
    quader(f,0 if a > 0 else 0,-.014,.18,3.9,-a)
    # A small door under a pediment, leaden terraces behind the balustrade and a slim obelisk on the corner.
    q.face([(a*2.445+s*.17,-.014,w) for s,w in ((-1,0.),(1,0.),(1,.56),(-1,.56))],'Quader')
    q.face([(a*2.445+s*.11,-.026,w) for s,w in ((-1,.02),(1,.02),(1,.48),(-1,.48))],'Holz')
    polygon(q,[(a*2.445-.21,.57),(a*2.445+.21,.57),(a*2.445,.69)],-.08,.08,'Quader')
    q.block(a*(M+W/2)/2,L/2,4.06,W/2-M-.2,L-.2,.05,'Kupfer')
    geländer(q,(a*(M+.08),-.02),(a*(W/2-.08),-.02),4.04)
    geländer(q,(a*(W/2-.0),.08),(a*(W/2-.0),L-.08),4.04)
    q.block(a*(M+W/2)/2,-.02,4.18,.13,.12,.28,'Quader')
    lathe(q,a*(M+W/2)/2,-.02,[(4.32,.03),(4.35,.06),(4.41,.075),(4.47,.05),(4.49,.01)],'Quader',8)
    for v in (-.02,L+.02):
        q.block(a*(W/2-.0),v,4.19,.17,.17,.3,'Quader')
        lathe(q,a*(W/2-.0),v,[(4.34,.1),(4.38,.105),(5.24,.022)],'zinc',4,pi/4)
        lathe(q,a*(W/2-.0),v,[(5.22,.02),(5.25,.04),(5.29,.04),(5.32,.01)],'Gold',6)
    # The stair towers on the side walls, with the passages to the middle block.
    q.block(a*2.1,L/2,4.7,.9,1.3,1.3,'Rathausputz')
    q.block(a*2.1,L/2,5.37,.9,1.4,.06,'Kupfer')
    reihe(q,(a*2.0,),L/2-.65,4.5,.2,.24)
    t = Plot(q,a*3.08,L/2)
    t.block(0,0,4.9,1.56,1.56,1.72,'Rathausputz')
    frieze(t,0,0,[(5.7,1.6,1.6),(5.76,1.64,1.64),(5.79,1.76,1.76),(5.85,1.76,1.76)],'Quader')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        reihe(f,(0.,),-.78,4.72,.2,.24,'sturz')
        for s in (-1,1):
            quader(f,s*.78,-.792,4.1,5.7,s,h=.16)
    lathe(t,0,0,[(5.85,.8),(7.4,.8)],'Rathausputz',8,pi/8)
    lathe(t,0,0,[(5.85,.85),(5.98,.85),(6.,.82)],'Quader',8,pi/8)
    lathe(t,0,0,[(7.2,.82),(7.27,.84),(7.36,.94),(7.44,.94)],'Quader',8,pi/8)
    for i in range(8):
        f = Plot(t,0,0,0,i*pi/4)
        for s in (-1,1):
            f.face([(s*u,-.752,w) for u,w in ((.31,6.),(.2,6.),(.2,7.22),(.31,7.22))][::1 if s < 0 else -1],'Quader')
        arch(f,0,-.75,6.22,.24,.56,.12,'Quader',8)
        arch(f,0,-.758,6.26,.16,.48,.08,'smoke',8)
        scheibe(f,0,-.752,7.02,.1,'Quader',12)
        scheibe(f,0,-.76,7.02,.066,'cool',12)
        if i%2 == 0:
            polygon(f,[(-.3,7.44),(.3,7.44),(0,7.6)],-.86,.3,'Quader')
    haube(t,0,0,7.44,.9)
    # The long tiled roof.
    ring = [(a*(M+.15),.1,5.64),(a*(M+.15),L-.1,5.64),(0,L-.1,7.16),(0,.1,7.16)]
    q.face(ring if a > 0 else ring[::-1],'Ziegel')
    for v in (.9,2.1,3.3,4.5):
        f = Plot(q,a*1.12,v,6.08,a*pi/2)
        f.block(0,.16,.1,.24,.32,.24,'Rathausputz')
        fenster(f,0,0.,.03,.13,.15,'Quader')
        polygon(f,[(-.17,.22),(.17,.22),(0,.34)],-.04,.42,'Ziegel dunkel')
q.tube((0,.1,7.16),(0,L-.1,7.16),.04,'Ziegel dunkel',n=5)
q.face([(-M-.1,.15,5.66),(M+.1,.15,5.66),(0,.15,7.13)],'Rathausputz')
q.face([(M+.1,L-.12,5.66),(-M-.1,L-.12,5.66),(0,L-.12,7.13)],'Rathausputz')
seite = Plot(q,-W/2,L/2,0.,-pi/2)
achsen = [.62*(i-4) for i in range(9)]
reihe(seite,achsen,0.,.27,.23,.24,'gitter')
reihe(seite,achsen,0.,.72,.23,.25)
reihe(seite,achsen,0.,1.44,.235,.46,'sturz')
reihe(seite,achsen,0.,2.37,.235,.55,'giebel')
reihe(seite,achsen,0.,3.47,.23,.23,'sturz')
for w in (4.24,5.02):
    reihe(Plot(q,-M,L/2,0.,-pi/2),(-2.5,-1.95,-1.4,1.4,1.95,2.5),0.,w,.24,.25)
giebel(q,-.06)
# The gable field with the eagle, and the copper pine cone of the city arms on top.
q.block(0,-.075,6.17,.86,.03,.86,'Quader')
q.face([(-.385,-.094,5.79),(.385,-.094,5.79),(.385,-.094,6.55),(-.385,-.094,6.55)],'Adlerfeld')
adler(q,-.1,5.83,.7)
lathe(q,0,.03,[(7.4,.09),(7.46,.1),(7.48,.05),(7.52,.05),(7.54,.1),(7.6,.055),(7.64,.11),(7.72,.145),(7.82,.13),(7.92,.075),(7.98,.01)],'Bronze',10)
# Portal of red marble under a balcony.
arch(q,0,-.075,.1,.62,.86,.31,'Eisen',12)
archivolt(q,0,-.14,.65,.31,.31,.09,.09,'Rotmarmor',12)
for a in (-1,1):
    q.block(a*.355,-.1,.38,.09,.08,.56,'Rotmarmor')
    q.vertical(a*.5,-.2,.18,.98,.05,'Rotmarmor',n=8)
    q.block(a*.5,-.18,.14,.15,.22,.12,'Quader hell')
    q.block(a*.5,-.18,1.,.14,.2,.05,'Quader hell')
q.block(0,-.17,1.08,1.24,.26,.12,'Rotmarmor')
q.block(0,-.21,1.18,1.36,.4,.07,'Quader hell')
geländer(q,(-.66,-.38),(.66,-.38),1.21,.25)
for a in (-1,1):
    geländer(q,(a*.64,-.36),(a*.64,-.1),1.21,.25)
for i in range(3):
    q.block(0,-.2-.06*(2-i),.025+.052*i,1.5-.16*i,.5-.1*i,.055,'Platten')
p.draw('Rathaus',0,0,0)
plots.reserve(*q.point(0,L/2)[:2],W+.6,L+1.,rathaus[3],fixed=True)


group('11  •  Perlachturm')
p = city_parts()
t = Plot(p,*perlach,0.,rathaus[3])
r, B, T, H = .69, 3.3, 2.1, 2.42
# The massive base with its white blind arches, stalls under a copper roof at its foot.
u = Plot(t,0,T/2-r)
u.block(0,0,H/2-.03,B,T,H-.06,'Nagelfluh')
frieze(u,0,0,[(0.,B+.12,T+.12),(.2,B+.12,T+.12),(.24,B+.04,T+.04)],'Nagelfluh')
frieze(u,0,0,[(H-.1,B+.04,T+.04),(H-.05,B+.14,T+.14),(H,B+.14,T+.14)],'Quader hell')
for a in (-1,1):
    arch(u,a*1.13,-T/2-.014,.5,.68,1.5,.34,'Perlachputz',12)
    geländer(u,(a*(r+.04),-T/2+.02),(a*(B/2-.02),-T/2+.02),H,.24,'Nagelfluh hell')
    geländer(u,(a*(B/2),-T/2+.06),(a*(B/2),T/2),H,.24,'Nagelfluh hell')
    u.block(a*B/2,-T/2+.02,H+.14,.13,.13,.3,'Nagelfluh hell')
    f = Plot(u,0,0,0,a*pi/2)
    arch(f,0.,-B/2-.014,.5,.8,1.5,.4,'Perlachputz',12)
arch(u,0,-T/2-.014,1.15,.24,.5,.12,'Quader',8)
arch(u,0,-T/2-.022,1.18,.16,.42,.08,'smoke',8)
u.face([(-1.5,-T/2-.5,.44),(1.5,-T/2-.5,.44),(1.5,-T/2-.02,.58),(-1.5,-T/2-.02,.58)],'Kupfer')
u.face([(-1.5,-T/2-.5,.41),(1.5,-T/2-.5,.41),(1.5,-T/2-.5,.44),(-1.5,-T/2-.5,.44)],'Rahmen')
for i in range(7):
    x = -1.46+2.92*i/6
    u.vertical(x,-T/2-.46,0,.43,.02,'Rahmen',n=4)
    if i < 6:
        u.block(x+.243,-T/2-.3,.11,.42,.2,.2,('Holz','Fensterladen')[i%2])
        for j in range(5):
            u.block(x+.09+.077*j,-T/2-.32,.235,.06,.14,.05,('c9503f','e2ad55','6f9641','f1e6d2','8d5f86')[(i+2*j)%5])
# The shaft: white panels between stone corners.
t.block(0,0,(H+7.56)/2,2*r,2*r,7.66-H,'Nagelfluh')
for z in (3.96,4.95,5.77,6.7):
    t.block(0,0,z,2*r+.09,2*r+.09,.07,'Nagelfluh hell')
for i in range(4):
    f = Plot(t,0,0,0,i*pi/2)
    for z0,z1 in ((2.5,3.9),(4.02,4.89),(5.01,5.71),(5.83,6.64),(6.76,7.5)):
        f.face([(s*(r-.16),-r-.012,w) for s,w in ((-1,z0),(1,z0),(1,z1),(-1,z1))],'Perlachputz')
    for z,h in ((2.72,.34),(4.24,.36)):
        arch(f,0,-r-.02,z-.03,.23,h+.07,.115,'Nagelfluh',8)
        arch(f,0,-r-.028,z,.15,h,.075,'smoke',8)
    for s in (-.12,.12):
        arch(f,s,-r-.028,5.14,.13,.4,.065,'smoke',8)
    # Clock with a gilded ring of hours.
    for k,o,m in ((.4,.022,'Gold'),(.365,.03,'Eisen'),(.2,.036,'Gold'),(.175,.042,'Eisen')):
        scheibe(f,0,-r-o,6.23,k,m,24)
    for j in range(12):
        a = pi*j/6
        f.block(.285*cos(a),-r-.04,6.23+.285*sin(a),.045,.012,.045,'Gold')
    f.face([(x,-r-.05,6.23+w) for x,w in ((-.022,-.05),(.022,-.05),(.012,.33),(-.012,.33))],'Gold')
    f.face([(x,-r-.05,6.23+w) for x,w in ((-.03,-.03),(-.02,-.05),(.22,.11),(.21,.14))],'Gold')
    # Belfry windows in pairs, then the lookout.
    for s in (-.23,.23):
        arch(f,s,-r-.02,6.84,.31,.6,.155,'Nagelfluh',10)
        arch(f,s,-r-.028,6.86,.22,.53,.11,'reveal',10)
    for s in (-1,1):
        f.block(s*(r-.05),-r-.02,7.62,.1,.12,.1,'Nagelfluh')
    geländer(f,(-r-.14,-r-.14),(r+.14,-r-.14),7.74,.2,'Nagelfluh hell',.1)
frieze(t,0,0,[(7.5,2*r+.06,2*r+.06),(7.58,2*r+.14,2*r+.14),(7.64,2*r+.38,2*r+.38),(7.74,2*r+.38,2*r+.38)],'Nagelfluh hell')
t.block(0,0,8.16,1.1,1.1,.9,'Nagelfluh')
frieze(t,0,0,[(8.5,1.12,1.12),(8.56,1.3,1.3),(8.63,1.3,1.3)],'Nagelfluh hell')
for i in range(4):
    f = Plot(t,0,0,0,i*pi/2)
    fenster(f,0,-.55,7.98,.18,.32,'Nagelfluh hell',glas='smoke')
    for s in (-.4,.4):
        f.face([(s+a*.09,-.562,w) for a,w in ((-1,7.8),(1,7.8),(1,8.46),(-1,8.46))],'Perlachputz')
lathe(t,0,0,[(8.6,.5),(9.62,.5)],'Nagelfluh',8,pi/8)
lathe(t,0,0,[(8.63,.58),(8.78,.58)],'Nagelfluh hell',8,pi/8)
lathe(t,0,0,[(9.5,.56),(9.58,.6),(9.64,.7),(9.72,.7)],'Nagelfluh hell',8,pi/8)
for i in range(8):
    f = Plot(t,0,0,0,i*pi/4)
    arch(f,0,-.468,8.8,.26,.74,.13,'reveal',8)
    t.vertical(.54*cos(pi/8+i*pi/4),.54*sin(pi/8+i*pi/4),8.76,9.52,.055,'Nagelfluh hell',.048,6)
lathe(t,0,0,[(9.72,.66),(9.8,.655),(9.94,.6),(10.06,.48),(10.14,.33),(10.2,.27),(10.24,.26)],'Kupfer',20)
lathe(t,0,0,[(10.2,.2),(10.7,.2)],'Kupfer',8,pi/8)
for i in range(8):
    arch(Plot(t,0,0,0,i*pi/4),0,-.19,10.28,.1,.36,.05,'reveal',5)
zwiebel(t,0,0,10.68,.24,.42,n=12)
# Cisa, the gilded weather vane.
t.vertical(0,0,11.06,11.36,.016,'Gold',n=4)
polygon(t,[(-.05,11.2),(.05,11.2),(.07,11.34),(.16,11.4),(.05,11.42),(.03,11.5),(-.03,11.5),(-.05,11.38),(-.12,11.3)],-.012,.024,'Gold')
# St Peter am Perlach runs back from the tower.
c = Plot(t,.1,T-r)
c.block(0,2.,.92,2.7,4.,1.84,'Nagelfluh hell')
dachfläche = [(1.45,-.02,1.8),(1.45,4.,1.8),(0,4.,3.62),(0,-.02,3.62)]
for a in (-1,1):
    ring = [(a*u,v,w) for u,v,w in dachfläche]
    c.face(ring if a > 0 else ring[::-1],'Ziegel')
polygon(Plot(c,0,4.,0,pi),[(-1.35,1.8),(1.35,1.8),(1.35,2.1),(1.05,2.1),(1.05,2.6),(.7,2.6),(.7,3.1),(.35,3.1),(.35,3.7),(-.35,3.7),(-.35,3.1),(-.7,3.1),
                       (-.7,2.6),(-1.05,2.6),(-1.05,2.1),(-1.35,2.1)],-.06,.14,'Nagelfluh hell')
for i in range(4):
    f = Plot(c,-1.35,.6+.95*i,0.,-pi/2)
    arch(f,0,-.012,.5,.38,1.1,.19,'Perlachputz',8)
    arch(f,0,-.02,.56,.28,.98,.14,'cool',8)
    f.block(.47,-.06,.8,.14,.2,1.6,'Nagelfluh')
p.draw('Perlachturm',0,0,0)
plots.reserve(*t.point(0.,T-r+.95)[:2],3.6,6.6,rathaus[3],fixed=True)


group('12  •  Bürgerhäuser')


def satteldach(q, w, l, h, rise, m, wand, über=.1, ort=.06, rahmen='Rahmen'):
    """A saddle roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+ort, b+über, h-k*über, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],rahmen)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rahmen)
    q.tube((-A,0,top),(A,0,top),.026,m,n=4)


def umriss(art, a, g, n=5):
    """Right half of a gable from the eaves to the top, as (u, height)."""
    if art == 'staffel':
        s, h = a/(n-.45), g/n
        return [(a,0)]+[v for k in range(n) for v in ((a-k*s,(k+1)*h),(a-(k+1)*s if k < n-1 else 0.,(k+1)*h))]
    if art == 'schweif':
        pts = [(a,0),(a,.08*g)]+[(a*(1-.6*sin(pi/2*i/6)),g*(.08+.5*(1-cos(pi/2*i/6)))) for i in range(1,7)]
        return pts+[(a*.4,g*.68),(a*.46,g*.68),(a*.46,g*.73)]+[(a*.42*cos(pi/2*i/4),g*(.75+.25*sin(pi/2*i/4))) for i in range(5)]
    if art == 'kuppel':
        return [(a,0),(a,.2*g),(.78*a,.2*g),(.78*a,.4*g),(.56*a,.4*g),(.56*a,.6*g)]+[(.5*a*cos(pi/2*i/6),g*(.62+.38*sin(pi/2*i/6))) for i in range(7)]
    pts = [(a,0),(a,.07*g)]
    for (u,z),(v,t) in (((.97,.07),(.64,.36)),((.62,.42),(.36,.68))):
        pts += [(a*(v+(u-v)*(1-sin(pi/2*i/5))),g*(z+(t-z)*(1-cos(pi/2*i/5)))) for i in range(6)]
        pts += [(a*v,g*(t+.03)),(a*(v+.04),g*(t+.03)),(a*(v+.04),g*(t+.055))]
    return pts+[(a*.36,g*.8),(a*.42,g*.8),(0,g)]


def gaube(q, u, b, h, k, t, w, f, wand, dach):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.4*w
    back, far = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wand)
    q.face([(u-.33*w,v-.012,z+.14*f),(u+.33*w,v-.012,z+.14*f),(u+.33*w,v-.012,z+.92*f),(u-.33*w,v-.012,z+.92*f)],wahl.choice(scheiben[2:]))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,far,z+crest+.02),(u,v-.05,z+crest+.02)],dach)
    q.face([(u,v-.05,z+crest+.02),(u,far,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],dach)


def kamin(q, u, v, z0, z1, w=.18):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,wahl.choice(('Putz weiß','Putz grau','brick','Putz creme')))
    q.block(u,v,z1,w*1.35,w*1.6,.05,'Haustein')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'Ziegel dunkel')


def haus(p, x, d, w, l, h, wand, dach, turn=0., art='traufe', rise=None, *, z=0., stock=None, achsen=None, laden=False,
         gauben=0, zwerch=False, kamine=1, fein=1, rahmen='Rahmen'):
    """A town house, w x l on plan and h to the eaves. The front looks towards -v.

    art is traufe (ridge along the street), walm or mansard, or one of the gables towards the street:
    giebel, staffel, schweif and volute.
    """
    q = Plot(p,x,d,z,turn)
    stock = stock or max(2,round(h/.62))
    s, a, b = h/stock, w/2, l/2
    achsen = achsen or max(2,round(w/(.78*s+.04)))
    q.block(0,0,h/2,w,l,h,wand)
    längs = art in ('giebel','staffel','schweif','volute','kuppel')
    rise = rise or ((.62*w if längs else .56*l))
    # Only walls that the camera sees get windows, narrow glimpses along a street included.
    e, g = x/hypot(x,d+distance), (d+distance)/hypot(x,d+distance)
    for side,facing in enumerate((cos(turn)*g-sin(turn)*e,-cos(turn)*e-sin(turn)*g,sin(turn)*e-cos(turn)*g,cos(turn)*e+sin(turn)*g)):
        if facing < .015:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*achsen/w)) if side%2 else achsen
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.05,.1*s,'Haustein')
        genau = fein if side == 0 else min(fein,1)
        for j in range(stock):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and laden and side == 0:
                    k = .37*t
                    f.face([(u-k-.035,-out-.012,.02),(u+k+.035,-out-.012,.02),(u+k+.035,-out-.012,.8*s),(u-k-.035,-out-.012,.8*s)],rahmen)
                    f.face([(u-k,-out-.022,.05*s),(u+k,-out-.022,.05*s),(u+k,-out-.022,.74*s),(u-k,-out-.022,.74*s)],
                           wahl.choice(('honey','amber','cool','honey','smoke')))
                else:
                    fenster(f,u,-out,(j+.25)*s,min(.44*t,.4*s),.52*s,rahmen,genau)
        if stock > 2:
            f.block(0,-out,s*.99,span+.03,.08,.05,rahmen)
    q.block(0,0,h-.04,w+.08,l+.08,.08,rahmen)
    top, k = h+rise, 0.
    if längs:
        r = Plot(q,0,0,0,pi/2)
        schild = art != 'giebel'
        satteldach(Plot(r,.06 if schild else 0,0,0),l-(.12 if schild else 0),w,h,rise*(.93 if schild else 1.),dach,wand,rahmen=rahmen)
        if schild:
            half = [(u,h+t) for u,t in umriss(art,a,rise)]
            line = half+[(-u,t) for u,t in (half[-2::-1] if half[-1][0] == 0 else half[::-1])]
            polygon(q,line,-b-.015,.13,wand)
            for t in (.0,.36,.7):
                f_ = next((u for u,g in half[::-1] if g <= h+t*rise+.01),a)
                q.block(0,-b+.045,h+t*rise+.012,2*f_+.05,.19,.035,rahmen)
        f = Plot(q,0,0,0,0. if cos(turn) > 0 else pi)
        y = -b-(.015 if schild and cos(turn) > 0 else 0.)
        for u,t,k_ in ((-.21*w,.1,1.),(.21*w,.1,1.),(0,.1,1.),(0,.46,.8)) if w > 1.9 else ((-.17*w,.12,.9),(.17*w,.12,.9),(0,.5,.7)):
            fenster(f,u,y,h+t*rise,.24*s*k_+.05,.42*s*k_,rahmen,fein)
        for i in range(gauben):
            v = ((i+.5)/gauben-.5)*.8*l
            for g,facing in ((r,-sin(turn)),(Plot(q,0,0,0,-pi/2),sin(turn))):
                if facing > -.5:
                    gaube(g,v if g is r else -v,a,h,rise/a*(.93 if schild else 1.),.26,.42*s,.4*s,wand,dach)
    elif art == 'walm':
        o, k = .09, 2*rise/l
        e = max(.02,a-.9*b)
        base = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],dach)
    elif art == 'mansard':
        knee = h+.72*rise
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.05,.1),(h+.02,.08),(knee,-.24))]
                +[[(u*(a-.8*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],dach)
    else:
        k = 2*rise/l
        satteldach(q,w,l,h,rise,dach,wand,rahmen=rahmen)
    for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))) if k else ():
        if facing < .15:
            continue
        room = 2*a-1.5*b if art == 'walm' else w*.9
        for i in range(gauben):
            u = ((i+.5)/gauben-.5)*room
            if not (zwerch and g is q and abs(u) < .34*w):
                gaube(g,u,b,h,k,.24,min(.46*s,.6*w/gauben),.42*s,wand,dach)
        if zwerch and g is q:
            # A gabled bay on the wall line, with the crane beam of the old warehouses.
            o, e, t = .17*w, .9*s, .3*w
            g.block(0,-b+.5*e/k,h+e/2,2*o,e/k,e,wand)
            satteldach(Plot(g,0,-b+.5*(e+t)/k,0.,pi/2),(e+t)/k,2*o,h+e,t*.62,dach,wand,.05,.04,rahmen)
            fenster(g,0,-b,h+.2*s,.4*s,.56*s,rahmen,fein)
            g.block(0,-b-.1,h+e+.34*t,.04,.3,.04,'Holz')
    flip = wahl.choice((-1,1))
    for i in range(kamine):
        u = (.3 if i else -.34)*w*wahl.uniform(.7,1.15) if not längs else flip*(.23 if i else -.21)*w
        v = wahl.uniform(.1,.3)*l if not längs else wahl.uniform(-.1,.35)*l
        kamin(q,u,v,h,top+wahl.uniform(.04,.3)*s,.17 if s < .7 else .2)


arten = ('traufe','giebel','traufe','staffel','walm','traufe','schweif','giebel','volute')


def zeile(name, seed, weg, s0, s1, seite, breite, w=(1.9,2.9), l=(2.8,3.6), h=(2.1,3.), *, fein=1, laden=False, lücken=.05,
          arten=arten, frei=None, size=None, boden=None, folge={}):
    """Houses side by side along a street. seite is 1 on its right, breite the distance of the fronts.

    folge fixes single houses by number as (width, height, art, wall, roof, dormers).
    """
    r, p, s, last, nr, s1 = Random(seed), city_parts(), s0, (None,None), -1, min(s1,weg.length)
    while s < s1-.8:
        nr += 1
        eigen = folge.get(nr)
        x, d, _ = weg.at(s,seite*breite)
        k = size(d) if size else 1.
        breit = min(r.uniform(*w)*k,s1-s)
        if eigen:
            breit = eigen[0]*k
        elif s1-s-breit < 1.6*k:
            breit = s1-s
        tief, hoch = r.uniform(*l)*k, eigen[1]*k if eigen else r.uniform(*h)*k
        a, b = (weg.at(t,seite*breite)[:2] for t in (s,s+breit))
        s += breit+(r.uniform(.5,1.1)*k if r.random() < lücken else 0.)
        if seite > 0:
            a, b = b, a
        turn, lang = atan2(b[1]-a[1],b[0]-a[0]), hypot(b[0]-a[0],b[1]-a[1])
        o = tief/2+r.uniform(-.06,.06)
        x, d = (a[0]+b[0])/2-sin(turn)*o, (a[1]+b[1])/2+cos(turn)*o
        if (frei and not frei(x,d)) or not plots.fits(x,d,.86*lang,.86*tief,turn):
            continue
        plots.reserve(x,d,lang,tief,turn,fixed=True)
        art = r.choice(arten)
        last = r.choice([q for q in putze if q != last[0]]), r.choice([q for q in dächer if q != last[1]])
        gauben = r.choice((0,1,2,2,3))
        if eigen:
            art, *last, gauben = eigen[2:]
        eaves = art in ('traufe','walm','mansard')
        haus(p,x,d,lang-.01,tief,hoch,*last,turn,art,(r.uniform(.5,.62)*tief if eaves else r.uniform(.6,.74)*lang),
             z=boden(x,d) if boden else 0.,stock=max(2,round(hoch/(.6*k))),laden=laden,fein=fein,
             gauben=gauben if eaves or eigen else min(2,gauben),zwerch=not eigen and art == 'traufe' and r.random() < .34,
             kamine=r.choice((1,1,2)))
    p.draw(name,0,0,0)


def groß(d):
    return town.size(d)


# Yards with a big tree are kept free before the rows are laid out.
höfe = [(-9.4,-28.6,4.6),(-15.4,-34.,4.9),(-22.4,-28.4,4.7),(-8.2,-41.6,4.8),(-18.4,-45.6,5.),(-25.2,-40.2,4.8),(-4.6,-52.4,4.7),
        (-13.4,-56.,5.1),(-21.6,-58.,5.),(9.4,-33.4,4.5),(8.8,-42.4,4.7),(12.4,-51.6,5.),(19.2,-44.,4.9),(25.,-37.8,4.8),(17.4,-58.4,5.),(24.4,-54.4,5.)]
for x,d,h in höfe:
    plots.reserve(x,d,2.7,2.5,fixed=True)
anna, fugger = (19.4,-29.4,.1), (-20.4,1.4,.16)
plots.reserve(anna[0],anna[1],11.8,4.8,anna[2],fixed=True)
plots.reserve(fugger[0]-1.5,fugger[1],15.6,15.,fugger[2],fixed=True)
town.reserve(fugger[0]-1.5,fugger[1],15.8,15.2,fugger[2])

südseite = Weg([(10.1,.5),(15.,-.5),(20.,-1.8),(26.,-3.6),(35.,-6.6)])
zeile('Rathausplatz • Südseite',21,südseite,0.,südseite.length,-1,0.,(1.9,2.6),(3.2,3.8),(2.5,3.3),fein=3,laden=True,lücken=0.,
      arten=('staffel','schweif','giebel','volute','traufe','schweif'),
      folge={0:(2.6,3.3,'kuppel','Putz graugrün','Ziegel dunkel',1),1:(2.05,3.1,'volute','Putz gelb','Ziegel',1),2:(1.75,2.7,'giebel','Putz rosa','Ziegel hell',1),
             3:(1.85,2.9,'schweif','Putz grün','Ziegel',0),4:(2.,2.7,'staffel','Putz blau','Ziegel dunkel',1),5:(1.9,2.9,'volute','Putz braun','Ziegel alt',0)})
nordseite = Weg([(-13.9,-2.9),(-11.6,-2.5),(-9.5,-2.05)])
zeile('Perlachberg',26,nordseite,0.,nordseite.length,-1,0.,(1.9,2.4),(3.,3.4),(2.3,2.9),fein=3,laden=True,lücken=0.)
for i,d in enumerate((5.8,10.6)):
    zeile(f'Bei St. Moritz {i}',30+i,Weg([(10.6,d),(20.,d-1.4),(36.,d-4.)]),0.,26.,-1,0.,h=(2.1,2.7),lücken=.12)
for i,d in enumerate((2.6,7.2,11.8)):
    zeile(f'Lechviertel {i}',44+i,Weg([(-14.4,d-1.),(-9.3,d)]),0.,9.,-1,0.,l=(2.7,3.2),h=(1.9,2.4),lücken=.1)
zeile('Elias-Holl-Platz',48,Weg([(-9.2,11.4),(-2.4,12.9)]),0.,7.,-1,0.,l=(2.4,2.8),h=(1.8,2.3),lücken=0.)
zeile('Jakobervorstadt',47,Weg([(-40.,7.4),(-28.,9.),(-14.9,11.2)]),0.,40.,-1,0.,l=(2.7,3.2),h=(1.8,2.4),lücken=.1)
for s,o,n in ((-1,2.6,51),(1,2.7,52)):
    zeile('Maximilianstraße '+('links' if s < 0 else 'rechts'),n,maxi,10.4 if s < 0 else 4.4,maxi.length-2.,s,o,(1.8,2.6),(2.9,3.5),
          (1.8,2.3) if s < 0 else (2.,2.6),fein=2,laden=True,lücken=.02,size=groß,boden=town.ground,
          folge={3:(6.6,2.3,'traufe','Putz ocker','Ziegel braun',7)} if s > 0 else {})

group('13  •  Karolinenstraße')
for s,n,end in ((-1,61,gleis.near(-2.2,-18.4)[1]),(1,62,gleis.near(.6,-28.4)[1])):
    zeile('Karolinenstraße '+('links' if s < 0 else 'rechts'),n,gleis,0.,end,s,2.15,(2.,3.),(3.1,3.8),(1.9,2.5) if s < 0 else (2.2,2.9),
          fein=2,laden=True,lücken=.02)


def abseits(x, d):
    """Is there room behind the houses of Karolinenstraße?"""
    a = gleis.at(gleis.near(x,d)[1])[0]
    return d < -20.4 and x < a-3.2 or x > a+3.2 and d < -28.6+min(7.4,max(0.,.62*(x-6.)))


for k in range(8):
    d = -66.+5.9*k
    zeile(f'Domviertel {k}',70+k,Weg([(-34.,d-1.6),(-20.,d+1.),(-6.,d),(6.,d+.5)]),2.,40.,-1,0.,(2.2,3.4),(3.1,3.9),(2.,2.8),
          fein=2,lücken=.1,frei=lambda x,d: x < 0 and abseits(x,d))
    zeile(f'Annastraße {k}',90+k,Weg([(-4.,d+1.),(8.,d+.2),(20.,d-1.),(36.,d-2.)]),0.,39.,-1,0.,(2.2,3.4),(3.1,3.9),(2.,2.8),
          fein=2,lücken=.1,frei=lambda x,d: x > 2 and abseits(x,d))

# Workshops and wings in the yards, then gardens in whatever is left.
r, p = Random(17), city_parts()
for _ in range(1500):
    x, d, w, l = r.uniform(-31.,31.), r.uniform(-66.,-20.), r.uniform(1.4,2.3), r.uniform(1.8,2.6)
    turn = gleis.at(gleis.near(x,d)[1])[2]-pi/2+r.choice((0.,pi/2,-pi/2,0.))
    if abseits(x,d) and plots.fits(x,d,w+.1,l+.1,turn):
        plots.reserve(x,d,w,l,turn,fixed=True)
        haus(p,x,d,w,l,r.uniform(1.2,1.9),r.choice(putze),r.choice(dächer),turn,r.choice(('traufe','walm','giebel','traufe')),
             r.uniform(.4,.52)*l,stock=2,kamine=r.choice((0,1)))
p.draw('Hinterhäuser',0,0,0)
gärten, p = [], city_parts()
for _ in range(1600):
    x, d, k = r.uniform(-31.,31.), r.uniform(-66.,-19.), r.uniform(1.,1.7)
    if abseits(x,d) and plots.fits(x,d,k,k):
        plots.reserve(x,d,k,k,fixed=True)
        gärten.append((x,d,k))
        p.face([(x+a*.62*k,d+b*.62*k,.014) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],'Wiese')
p.draw('Forum meadow',0,0,0)


def st_anna(p, x, d, turn):
    """The church where Luther stayed in 1518, with Elias Holl's slender tower."""
    q = Plot(p,x,d,0.,turn)
    q.block(.9,0,1.3,8.2,2.9,2.6,'Putz weiß')
    satteldach(Plot(q,.9),8.2,2.9,2.6,2.,'Ziegel','Putz weiß',.12,.06)
    q.block(.9,0,.12,8.3,3.,.24,'Haustein')
    for i in range(8):
        u = -2.5+.98*i
        arch(q,u,-1.464,.9,.36,1.3,.3,('cool','curtain','cool')[i%3],8)
        archivolt(q,u,-1.5,1.9,.18,.3,.05,.04,'Haustein hell',8)
        q.block(u+.49,-1.5,1.1,.16,.24,2.2,'Haustein hell')
        if i in (1,3,5,7):
            gaube(Plot(q,.9),u-.9,1.45,2.6,2./1.45,.3,.34,.3,'Putz weiß','Ziegel dunkel')
    t = Plot(q,-3.9,-.6)
    t.block(0,0,2.3,1.16,1.16,4.6,'Putz Sandstein')
    for w in (1.5,3.,4.6):
        t.block(0,0,w,1.28,1.28,.09,'Haustein hell')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        for w,h in ((.7,.6),(1.9,.7),(3.3,.5)):
            arch(f,0,-.594,w,.24,h,.12,'reveal',6)
        scheibe(f,0,-.6,4.18,.26,'Haustein hell',16)
        scheibe(f,0,-.61,4.18,.22,'Eisen',16)
        f.block(.03,-.62,4.22,.03,.01,.17,'Gold')
        f.block(.07,-.62,4.18,.12,.01,.03,'Gold')
    lathe(t,0,0,[(4.6,.56),(6.,.56)],'Putz Sandstein',8,pi/8)
    lathe(t,0,0,[(5.88,.6),(5.95,.68),(6.02,.68)],'Haustein hell',8,pi/8)
    for i in range(8):
        arch(Plot(t,0,0,0,i*pi/4),0,-.526,4.9,.22,.74,.11,'reveal',6)
    lathe(t,0,0,[(6.02,.66),(6.1,.62),(6.24,.44),(6.36,.4)],'Kupfer',16)
    lathe(t,0,0,[(6.34,.3),(6.8,.3)],'Putz Sandstein',8,pi/8)
    for i in range(8):
        arch(Plot(t,0,0,0,i*pi/4),0,-.284,6.42,.12,.32,.06,'reveal',5)
    lathe(t,0,0,[(6.8,.38),(6.86,.36),(6.98,.22),(7.2,.12),(7.7,.02)],'Kupfer',8,pi/8)
    t.vertical(0,0,7.68,7.95,.018,'Gold',n=4)


p = city_parts()
st_anna(p,*anna)
p.draw('St. Anna',0,0,0)


def fuggerei(p):
    """The rows of the Fuggerei, ochre with green shutters, red roofs and stepped gables at the ends."""
    q = Plot(p,fugger[0],fugger[1],0.,fugger[2])
    eave, rise, deep = 1.06,.82,1.3
    for k in range(6):
        v = -5.6+2.3*k
        for u0,n in ((-7.6 if k%2 else -8.6,7 if k%2 else 8),(.9,6 if k < 4 else 5)):
            w = .92*n
            r = Plot(q,u0+w/2,v)
            r.block(0,0,eave/2,w,deep,eave,'Putz Fuggerei')
            satteldach(r,w-.1,deep,eave,rise,('Ziegel alt','Ziegel','Ziegel hell')[k%3],'Putz Fuggerei',.07,0.)
            for a in (-1,1):
                half = umriss('staffel',deep/2+.04,rise*1.08,4)
                polygon(Plot(r,a*w/2,0,0,a*pi/2),[(u,eave+t) for u,t in half+[(-u,t) for u,t in half[-2::-1]]],-.03,.1,'Putz Fuggerei')
            for i in range(n):
                u = (i+.5)*.92-w/2
                for a,b,h in ((-.2,.62,.27),(.22,.62,.27),(-.2,.14,.27)):
                    r.face([(u+a+c*.075,-deep/2-.014,b+t) for c,t in ((-1,0),(1,0),(1,h),(-1,h))],wahl.choice(scheiben))
                    for c in (-1,1):
                        r.face([(u+a+c*.115+e*.036,-deep/2-.022,b+t) for e,t in ((-1,-.01),(1,-.01),(1,h+.01),(-1,h+.01))],'Fensterladen')
                r.face([(u+.22+c*.09,-deep/2-.016,t) for c,t in ((-1,.02),(1,.02),(1,.44),(-1,.44))],'Fensterladen' if i%2 else 'Holz')
                if i%2:
                    r.block(u,wahl.uniform(.1,.25),eave+rise*.9,.13,.16,.34,'Backstein')
                if i%3 == 1:
                    gaube(r,u,deep/2,eave,2*rise/deep,.26,.26,.2,'Putz Fuggerei','Ziegel dunkel')


p = city_parts()
fuggerei(p)
p.draw('Fuggerei',0,0,0)


group('14  •  St. Ulrich und Afra')


def ulrich():
    """The abbey church, seen broadside from the north. One metre stands for 16."""
    b = city_parts()
    # Choir on the left, transept with its Gothic gable, then the long nave.
    b.block(1.5,0,.95,4.2,1.5,1.9,'Putz weiß')
    satteldach(Plot(b,1.5),4.2,1.5,1.9,1.05,'Ziegel','Putz weiß',.06,.04)
    b.block(1.7,-.98,.5,3.9,.5,1.,'Putz weiß')
    b.face([(-.27,-1.27,.98),(3.67,-1.27,.98),(3.67,-.74,1.36),(-.27,-.74,1.36)],'Ziegel')
    for i in range(7):
        u = -.05+.58*i
        arch(b,u,-.764,1.42,.23,.4,.115,'cool',6)
        arch(b,u,-1.244,.28,.2,.48,.1,'smoke',6)
        b.block(u+.29,-.8,.95,.07,.1,1.9,'Haustein hell')
        b.block(u+.29,-1.27,.5,.08,.1,1.,'Haustein hell')
    b.block(-1.95,0,.95,1.5,1.36,1.9,'Putz weiß')
    lathe(b,-2.7,0,[(0,.735),(1.9,.735)],'Putz weiß',8,pi/8)
    rings(b,[[(u,v,z) for u,v in row] for z,row in ((1.86,((-3.2,-.42),(-2.95,-.76),(-1.1,-.76),(-1.1,.76),(-2.95,.76),(-3.2,.42))),
                                                 (2.86,((-2.55,-.02),(-2.5,-.03),(-1.1,-.03),(-1.1,.03),(-2.5,.03),(-2.55,.02))))],'Ziegel')
    for u in (-2.95,-2.55,-2.12,-1.7,-1.3):
        arch(b,u,-.705 if u > -2.9 else -.69,.55,.18,1.2,.09,'smoke',6)
        b.block(u+.2,-.72,.95,.07,.12,1.9,'Haustein hell')
    q = Plot(b,-.72,-.62)
    q.block(0,0,.95,1.12,1.2,1.9,'Putz weiß')
    satteldach(Plot(q,0,0,0,pi/2),1.2,1.12,1.9,1.,'Ziegel','Putz weiß',.04,0.)
    half = umriss('staffel',.58,1.16,6)
    polygon(q,[(u,1.86+t) for u,t in half+[(-u,t) for u,t in half[-2::-1]]],-.66,.09,'Putz weiß')
    for i in range(6):
        for a in ((-1,1) if i else (0,)):
            u = a*(.58-.104*(i-.5))
            q.vertical(u,-.62,1.86+1.16*(i or 6)/6,2.06+1.16*(i or 6)/6,.03,'Haustein hell',.006,4)
    for u,z,h in ((-.32,1.95,.3),(-.11,1.95,.62),(.11,1.95,.62),(.32,1.95,.3)):
        arch(q,u,-.674,z,.09,h,.045,'Haustein hell',5)
    for u in (-.27,.27):
        arch(q,u,-.612,.5,.22,1.25,.11,'smoke',6)
    # The onion tower.
    t = Plot(b,-1.52,-.12)
    t.block(0,0,1.7,.74,.74,3.4,'Putz weiß')
    for w in (2.2,2.8,3.4):
        t.block(0,0,w,.82,.82,.06,'Putz Sandstein')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        for a in (-1,1):
            f.block(a*.34,-.375,1.7,.08,.03,3.4,'Putz Sandstein')
            for w in (2.32,2.92):
                arch(f,a*.13,-.382,w,.13,.36,.065,'reveal',6)
    lathe(t,0,0,[(3.4,.39),(4.7,.38)],'Putz weiß',8,pi/8)
    for w in (4.02,4.7):
        lathe(t,0,0,[(w-.05,.4),(w,.47),(w+.05,.47)],'Putz Sandstein',8,pi/8)
    for i in range(8):
        f = Plot(t,0,0,0,i*pi/4)
        arch(f,0,-.366,3.5,.13,.34,.065,'reveal',5)
        arch(f,0,-.366,4.2,.15,.36,.075,'reveal',5)
        t.vertical(.4*cos(pi/8+i*pi/4),.4*sin(pi/8+i*pi/4),3.4,4.68,.035,'Putz Sandstein',n=4)
        if i%2 == 0:
            scheibe(f,0,-.372,3.92,.08,'Eisen',10)
    zwiebel(t,0,0,4.74,.46,1.16)
    # The small Protestant church of St Ulrich in front of it, and the white parsonage.
    e = Plot(b,.55,-2.5)
    e.block(0,.35,.5,1.24,1.5,1.,'Putz ocker')
    satteldach(Plot(e,0,.35,0.,pi/2),1.5,1.24,1.,.55,'Ziegel hell','Putz ocker',.04,.03)
    half = umriss('schweif',.62,.74)
    polygon(e,[(u,1.+t) for u,t in half+[(-u,t) for u,t in half[-2::-1]]],-.43,.08,'Putz ocker')
    e.block(0,-.42,1.,1.3,.08,.05,'Haustein hell')
    for u in (-.44,-.22,0.,.22,.44):
        arch(e,u,-.414,.42,.12,.42,.06,'smoke',6)
    scheibe(e,0,-.45,1.24,.1,'Eisen',12)
    lathe(e,0,-.1,[(1.5,.17),(2.2,.16)],'Putz ocker',8,pi/8)
    lathe(e,0,-.1,[(1.94,.18),(1.98,.2),(2.02,.18)],'Haustein hell',8,pi/8)
    for i in range(8):
        arch(Plot(e,0,-.1,0,i*pi/4),0,-.155,1.62,.07,.26,.035,'reveal',5)
    zwiebel(e,0,-.1,2.2,.19,.5,n=12)
    haus(b,-1.45,-2.55,2.5,.95,.78,'Putz weiß','Ziegel',0.,'traufe',.42,stock=2,achsen=7,kamine=1)
    haus(b,-.35,-2.6,.86,1.3,.86,'Putz weiß','Ziegel',0.,'giebel',.5,stock=2,achsen=3,kamine=0)
    return b


town.put(ulrich(),8.5,43.5,.06,name='St. Ulrich und Afra',haze=.08,flood=.4)

group('15  •  Lechviertel und Vorstädte')


def maiskolben():
    """The Hotelturm. Its half-round balconies have earned it the name of corncob."""
    b = city_parts()
    n, m, r, h = 13, 4, .6, .19
    ring = [((r+.15*abs(sin(pi*(j%m)/m)))*cos(2*pi*j/(n*m)),(r+.15*abs(sin(pi*(j%m)/m)))*sin(2*pi*j/(n*m))) for j in range(n*m)]
    for k in range(28):
        w = .5+h*k
        rings(b,[[(u,v,w+t) for u,v in ring] for t in (0.,.09)],'Hotelturm')
        lathe(b,0,0,[(w+.09,r-.05),(w+h,r-.05)],('cool','smoke','cool','honey','cool')[k%5],n*2,caps=False)
    lathe(b,0,0,[(0,1.),(.42,1.),(.5,.7)],'Haustein hell',20)
    lathe(b,0,0,[(.5+28*h,.62),(6.,.62),(6.05,.36),(6.5,.36)],'Hotelturm',16)
    b.vertical(0,0,6.5,8.,.05,'Putz weiß',.015,5)
    return b


town.put(maiskolben(),*town.spot(13.2,.478),.3,name='Hotelturm',haze=.12,flood=.12,scale=.94)
town.put(bd.tower(3.8,.7,wall='white',head='dome',cap='copper'),*town.spot(4.35,.472),.2,name='Rotes Tor',haze=.12,flood=.25)
town.put(bd.tower(3.1,.52,wall='white',head='pyramid',cap='redtile'),*town.spot(3.5,.468),.4,name='Wassertürme',haze=.13,flood=.2)
town.put(bd.church(4.8,1,wall='cream',head='needle',roof='redtile',cap='slate'),*town.spot(-8.9,.482),.9,name='St. Jakob',haze=.1,flood=.25)
town.put(bd.tower(4.,.72,wall='cream',head='pyramid',cap='redtile'),*town.spot(-17.2,.486),.5,name='Jakobertor',haze=.1,flood=.25)
town.put(bd.church(4.6,1,wall='white',head='onion',roof='redtile'),*town.spot(10.9,.492),1.2,name='St. Moritz',haze=.08,flood=.3)
for u,top,h in ((-14.6,.464,3.4),(-13.2,.461,2.8),(-19.2,.462,3.1)):
    town.put(bd.chimney(h,tone='b06a52'),*town.spot(u,top),0.,name='Textilviertel',haze=.24)
town.put(bd.stadium(4.6,3.6,1.1,masts=0,tone='dfe6dc',roof='f2f4ee'),*town.spot(18.6,.457),.3,name='Arena',haze=.3)
lech = [(-46.,17.),(-32.,20.),(-24.4,25.),(-20.6,33.),(-18.2,44.),(-15.9,58.),(-13.4,76.),(-11.4,92.),(-10.2,104.)]
town.river(lech,5.6,trees=False)


def hochablass(w):
    """The weir on the Lech with its sluices and the gatehouse in the middle."""
    b = city_parts()
    for i in range(9):
        u = (i/8-.5)*w
        b.block(u,0,.3,.14,.8,.9,'Haustein hell')
        if i < 8:
            v = u+w/16
            b.face([(v-w/16+.07,-.3,.42),(v-w/16+.07,-1.,-.28),(v+w/16-.07,-1.,-.28),(v+w/16-.07,-.3,.42)][::-1],'Foam')
            b.face([(v-w/16,-1.,-.27),(v-w/16,-1.7,-.3),(v+w/16,-1.7,-.3),(v+w/16,-1.,-.27)][::-1],'Foam')
    b.block(0,0,.78,w+.4,.5,.12,'Haustein hell')
    b.block(0,.1,1.3,1.1,.8,1.1,'Putz creme')
    rings(b,[[(u*k,.1+v*k*.8,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((1.84,.64),(2.3,.1))],'Ziegel')
    return b


x, d = -16.3,55.6
bd.put(hochablass(5.8),'Hochablass',x,d,town.ground(x,d)-.35,-.16,haze=.16)


def viertel(x, d):
    r = town.rng.random()
    if x < -4.-.1*d and d > 30:
        return 'park' if r < .3 and d > 44 else 'copse' if r > .86 else 'field'
    if x < -15 and d > 17:
        return 'villas' if r < .5 else 'field'
    if 10 < x < 24 and 34 < d < 62:
        return 'park' if r < .6 else 'villas'
    if d < 34:
        return 'old' if x < 14 else 'quarter'
    if d > 72:
        return 'villas' if r < .4 else 'park' if r < .7 else 'field'
    return 'quarter' if r < .55 else 'villas' if r < .8 else 'park'


def stadt(x, d):
    return maxi.near(x,d)[0] > 6.4 if d < 40 else True


# Maximilianstraße has lanterns of its own.
funke = town.spark
town.spark = lambda x, d, height=1.: None if d < 40 and maxi.near(x,d)[0] < 6.4 else funke(x,d,height)
town.fill(viertel,where=stadt,walls=('f3e2bf','e9c391','f1e9d8','dcae90','d9d3c4','c9d0b4','e2c9a4'),
          roofs=('b2583e','9b4a37','bf6e4d','8b5140'),roof=('gable','hip','gable','mansard'),lamps=5,glow=1.4,lit=.33)


group('16  •  Alpen')
bd.air(day='8fb2de',evening='9d97c4')
bd.mountains('Karwendel, Wetterstein und Allgäuer Alpen',[(u,1.16*h) for u,h in ((-40,1.),(-27,1.25),(-22,1.3),(-19.4,1.45),(-18.1,1.75),(-17,1.4),
    (-15,1.2),(-13,1.35),
    (-11.6,1.6),(-10.2,2.),(-9.4,1.65),(-8.3,1.75),(-7.2,2.15),(-6.,1.75),(-4.8,1.6),(-3.8,1.95),(-2.9,1.75),(-2.,2.05),(-1.1,1.8),(-.2,1.95),
    (.6,1.7),(1.5,2.05),(2.4,1.8),(3.3,2.1),(4.2,1.85),(5.,2.),(5.9,2.3),(6.7,2.15),(7.5,2.9),(7.9,2.7),(8.8,3.35),(9.3,3.05),(9.9,3.1),(10.5,2.5),
    (11.3,2.),(12.1,2.3),(13.,2.45),(13.8,2.),(14.8,2.15),(15.5,1.85),(16.6,2.2),(17.6,1.95),(18.7,2.1),(19.6,2.05),(20.6,2.65),(21.3,2.2),
    (22.4,2.35),(23.6,2.),(26,1.7),(40,1.3))],d=178.,foot=.445,haze=.19,sky=.07,snow=1.75,rock=('8d94ab','565f7c'),treeline=.1,seed=12,detail=.95)
bd.mountains('Voralpen',[(-40,.5),(-24,.7),(-18.6,.95),(-16.8,1.3),(-15.6,1.),(-13.4,.95),(-12.2,1.2),(-10.8,.95),(-8.6,.9),(-6.6,1.3),(-5.4,1.4),
    (-4.2,1.1),(-1.8,.95),(-.4,1.3),(.8,1.15),(2.4,1.1),(3.7,1.55),(4.8,1.25),(7,1.),(9.6,.95),(11.4,1.1),(13,.95),(15.2,1.3),(16.4,1.05),
    (18.6,1.),(21,1.1),(23.4,1.45),(25,1.1),(40,.7)],d=160.,foot=.445,haze=.17,sky=.06,rugged=.8,snow=1.45,rock=('7c849a','525d78'),
    cover=('3f5c60','527064'),treeline=.8,seed=21,detail=.8)
bd.hills('Alpenvorland',[(-40,.5),(-26,.6),(-16,.55),(-8,.4),(0,.45),(8,.5),(16,.62),(24,.8),(40,.7)],d=142.,foot=.4455,haze=.2,canopy=.05,detail=.9,seed=5)
bd.hills('Siebentischwald',[(-40,.4),(-24,.5),(-16,.62),(-9,.58),(-4,.5),(1,.36),(4,.15),(8,-.1),(40,-.3)],d=120.,foot=.447,haze=.16,
         canopy=.07,detail=1.,seed=8,woods=('2b4634','4c6640'))


group('17  •  Brunnen')


def figur(q, u, v, w, h, m='Bronze', arm=0.):
    """A standing figure, h high, that may raise an arm."""
    lathe(q,u,v,[(w,.15*h),(w+.12*h,.13*h),(w+.45*h,.1*h),(w+.6*h,.13*h),(w+.76*h,.12*h),(w+.82*h,.05*h)],m,7)
    lathe(q,u,v,[(w+.8*h,.04*h),(w+.86*h,.075*h),(w+.94*h,.075*h),(w+h,.02*h)],m,6)
    if arm:
        q.tube((u,v,w+.74*h),(u+.27*h*arm,v-.12*h,w+.97*h),.04*h,m,.025*h,n=5)


def becken(q, r, w, h, n=16):
    """A round basin with steps, water and thin jets from the middle."""
    lathe(q,0,0,[(w,1.34*r),(w+.06,1.34*r)],'Haustein hell',n)
    lathe(q,0,0,[(w+.06,1.18*r),(w+.12,1.18*r)],'Haustein hell',n)
    lathe(q,0,0,[(w+.12,.94*r),(w+.7*h,.95*r),(w+.86*h,1.04*r),(w+h,1.04*r),(w+h,.9*r),(w+.5*h,.88*r)],'Haustein hell',n,caps=False)
    q.face([(.9*r*cos(2*pi*i/n),.9*r*sin(2*pi*i/n),w+.8*h) for i in range(n)],'Fjord')


def strahl(q, a, r0, w0, r1, w1, n=5):
    """An arc of water at bearing a."""
    line = [(r0+(r1-r0)*t,w0+(w1-w0)*t+.9*abs(w0-w1)*t*(1-t)) for t in (i/n for i in range(n+1))]
    for (r,w),(s,z) in zip(line,line[1:]):
        q.tube((r*cos(a),r*sin(a),w),(s*cos(a),s*sin(a),z),.012,'Foam',n=3)


def augustus(p, x, d, turn):
    """The founder of the city above the four rivers Lech, Wertach, Singold and Brunnenbach."""
    q = Plot(p,x,d,.02,turn,1.3)
    becken(q,.86,0.,.46)
    for w,a in ((.3,.62),(.74,.5)):
        frieze(q,0,0,[(w,a,a),(w+.34,.84*a,.84*a),(w+.38,1.1*a,1.1*a),(w+.44,1.1*a,1.1*a)],'Haustein hell')
    figur(q,0,0,1.18,.66,arm=1)
    for i in range(4):
        a = pi/4+i*pi/2
        f = Plot(q,.86*cos(a),.86*sin(a),.46,a)
        f.tube((0,-.24,.05),(-.02,.06,.07),.055,'Bronze',.075,6)
        f.tube((-.02,.04,.08),(0,.16,.25),.075,'Bronze',.055,6)
        lathe(f,0,.17,[(.25,.02),(.29,.045),(.35,.04),(.39,.01)],'Bronze',6)
        figur(q,.25*cos(a-pi/4),.25*sin(a-pi/4),.74,.26)
        strahl(q,a-pi/4,.28,.9,.66,.4)
        strahl(q,a,.2,.72,.62,.4)
    for i in range(20):
        a, b = 2*pi*i/20, 2*pi*(i+1)/20
        f, g = (1.42*cos(a),1.42*sin(a)), (1.42*cos(b),1.42*sin(b))
        q.vertical(*f,0.,.3,.014,'Eisen',n=4)
        for w in (.16,.28):
            q.tube((*f,w),(*g,w),.008,'Eisen',n=3)


def merkur(p, x, d, z, k, arm):
    """Adriaen de Vries' fountains of Mercury and Hercules on Maximilianstraße."""
    q = Plot(p,x,d,z,.1,k)
    becken(q,.7,0.,.4,12)
    frieze(q,0,0,[(.3,.42,.42),(.95,.3,.3),(1.,.46,.46),(1.08,.46,.46)],'Haustein hell')
    figur(q,0,0,1.08,.66,arm=arm)
    for i in range(4):
        a = i*pi/2
        figur(q,.3*cos(a),.3*sin(a),.38,.3)
        strahl(q,a+pi/4,.2,.8,.52,.34)


p = city_parts()
augustus(p,.6,-6.4,rathaus[3])
merkur(p,6.6,6.2,.02,1.15,1)
x, d = maxi.at(maxi.near(7.7,20.5)[1])[:2]
merkur(p,x,d,boden(x,d)+.02,1.25*groß(d),-1)
p.draw('Prachtbrunnen',0,0,0)


group('18  •  Straßenbahn und Cafés')


def tram(p, s, out, teile=5, lang=1.3):
    """A low-floor tram in white, red and green, bent along the rails."""
    for i in range(teile):
        (x0,d0,_), (x1,d1,_) = gleis.at(s+i*lang,out), gleis.at(s+(i+1)*lang,out)
        q = Plot(p,(x0+x1)/2,(d0+d1)/2,.03,atan2(d1-d0,x1-x0))
        L = hypot(x1-x0,d1-d0)-.07
        nase = .16 if i == 0 else 0., .16 if i == teile-1 else 0.
        def ring(z, k, w=.2):
            a, b = -L/2+nase[0]*k, L/2-nase[1]*k
            return [(a,-.7*w if nase[0] else -w,z),(a+.1,-w,z),(b-.1,-w,z),(b,-.7*w if nase[1] else -w,z),
                    (b,.7*w if nase[1] else w,z),(b-.1,w,z),(a+.1,w,z),(a,.7*w if nase[0] else w,z)]
        wagen = 'Putz weiß' if nase[0] or nase[1] else 'Tramrot'
        rings(q,[ring(.05,.3,.18),ring(.09,.1),ring(.15,0.)],'Tramgrün')
        rings(q,[ring(.15,0.,.201),ring(.235,0.,.201)],wagen,False)
        rings(q,[ring(.235,0.,.198),ring(.43,.7,.19)],'honey' if i%2 else 'smoke',False)
        rings(q,[ring(.43,.7,.199),ring(.47,.75,.199)],wagen,False)
        rings(q,[ring(.47,.75,.199),ring(.53,1.,.17)],'Putz weiß')
        for t in (-.32,0.,.32):
            for a in (-1,1):
                q.block(t*L,a*.196,.33,.03,.012,.22,wagen)
        q.block(0,0,.56,.5*L,.22,.06,'Putz grau')
        if i < teile-1:
            q.block(L/2+.035,0,.28,.08,.3,.4,'Eisen')
        if i == teile//2:
            q.tube((-.18,0,.58),(.06,0,.76),.01,'Eisen',n=4)
            q.tube((.06,0,.76),(-.12,0,.92),.01,'Eisen',n=4)
            q.block(-.12,0,.93,.03,.3,.014,'Eisen')


p = city_parts()
for x,d,o in ((3.,-.8,.26),(-1.6,-19.,-.26),(3.7,-46.,.26)):
    tram(p,gleis.near(x,d)[1],o)
p.draw('Straßenbahn',0,0,0)


r = Random(23)
lacke = ('c9ced1','39424a','8f2f2b','e9e6dd','3f5f7d','6d7a72','22262b')
for s,o in [(19.2+.56*i,1.9) for i in range(7)]+[(25.8+.54*i,-1.9) for i in range(12)]+[(26.4+.54*i,1.9) for i in range(14)]:
    if r.random() < .9 and all(abs(s-t) > .4 or o*k < 0 for t,k in allee):
        x, d, h = maxi.at(s,o)
        saloon('Auto',x,d,boden(x,d)+.02,.74*groß(d),h+(1.1 if o > 0 else -1.1)+(0 if r.random() < .6 else pi),r.choice(lacke))
for u,v,a in ((-4.9,-9.3,.1),(-3.6,-9.2,.14),(-1.,-9.1,.16),(2.2,-8.6,.2),(4.4,-8.3,.12),(-8.8,-10.2,.1)):
    x, d, _ = Plot(None,*fugger).point(u,v)
    saloon('Auto',x,d,.02,.74,fugger[2]+a-.1,r.choice(lacke))


def schirm(p, x, d, z=0., r=.47, h=.82, m='Segeltuch'):
    p.vertical(x,d,z,z+h,.017,'Eisen',n=4)
    lathe(p,x,d,[(z+h-.2,r),(z+h-.15,r),(z+h,.03)],m,8,pi/8,caps=False)


def tisch(p, x, d, a, z=0.):
    q = Plot(p,x,d,z,a)
    q.vertical(0,0,0,.17,.02,'Eisen',n=4)
    q.vertical(0,0,.16,.18,.13,'Rahmen',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Holz')
        q.block(s*.295,0,.17,.02,.105,.14,'Holz')


p, r = city_parts(), Random(61)
cafés = [(*südseite.at(.9+1.12*i,o)[:2],0.) for i in range(11) for o in (1.15,2.35)]
cafés += [(*nordseite.at(.4+1.1*i,1.2)[:2],0.) for i in range(4)]
q = Plot(None,*rathaus)
for i in range(4):
    for j in range(3):
        cafés.append((*q.point(5.6+1.15*i,-5.8-1.2*j)[:2],.02))
        cafés.append((*q.point(-2.4+1.15*i,-9.4-1.2*j)[:2],.02))
for s,o in ((9.,-1.75),(10.2,-1.75),(12.4,-1.75),(8.4,1.8),(9.6,1.8),(15.6,1.8),(16.8,1.8),(18.,-1.75),(24.,1.8),(25.2,1.8)):
    x, d, _ = maxi.at(s,o)
    cafés.append((x,d,boden(x,d)))
for i,(x,d,z) in enumerate(cafés):
    x, d = x+r.uniform(-.08,.08), d+r.uniform(-.08,.08)
    k = groß(d)
    schirm(p,x,d,z,.47*k,.82*k,'Segeltuch rot' if 26 < i < 33 else 'Segeltuch')
    tisch(p,x-.02,d-.06,r.uniform(0,3),z)
    if d < 3:
        tisch(p,x+r.choice((-.55,.55)),d+r.uniform(-.2,.2),r.uniform(0,3),z)
p.draw('Straßencafés',0,0,0)

# Four flagpoles beside the town hall with the colours of city, state, country and union.
p = city_parts()
for i,(farben,senkrecht) in enumerate(((('c8283a','2f7d4a','f4f1e8'),False),(('f4f1e8','3f8fcf'),False),(('22242a','c8283a','f0bf3f'),False),(('2f4fa3',),False))):
    x, d, _ = q.point(3.3+.44*i,-2.7)
    lathe(p,x,d,[(0.,.05),(.06,.05),(.08,.024),(3.2,.013)],'Putz weiß',6)
    lathe(p,x,d,[(3.18,.012),(3.21,.03),(3.25,.03),(3.28,.01)],'Gold',6)
    tricolour('Fahne',x+.02,d,3.14,.56,farben,.12+.05*i,vertical=senkrecht)
p.draw('Fahnenmasten',0,0,0)


group('19  •  Bäume')
laub = Batch([foliage('Laub '+h,h) for h in
              ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','345a3c','587f3f','8aa04a')])
äste, wuchs = city_parts(), Random(77)
linde, kastanie, ahorn, birke = (0,1,2,3), (0,1,9,3), (1,2,10,4), (9,3,4,7)


def zweig(p, r, h, farben, n, blatt=1.):
    """Leaves around the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+wuchs.uniform(-.4,.4), wuchs.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blatt)
        mid, t = base.lerp(tip,.52)+up*.1*h*blatt, side*r*blatt*wuchs.uniform(.2,.33)
        laub.face([base,mid-t,tip,mid+t],wuchs.choice(farben[1:] if u > .15 else farben[:2]))
        for _ in range(3):
            q = p.lerp(tip,wuchs.uniform(.35,1.05))
            e = q+(out*.3+side*wuchs.choice((-.42,.42))+up*wuchs.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*wuchs.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blatt
            laub.face([q,m-w,e,m+w],wuchs.choice(farben[1:] if u > -.1 else farben[:2]))


def baum(x, d, h, farben=linde, weite=1., zweige=18, n=9, blatt=1., z=None):
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,laub,äste)
    äste.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(zweige):
        t, a = (j+.5)/zweige, 2.4*j+wuchs.uniform(-.2,.2)
        w = weite*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            äste.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wuchs.uniform(.16,.2)*(18/zweige)**.36
        zweig(xyz(*c),k*weite,k,farben,n,blatt)
    span.finish()


def hain():
    """Finish one row of trees, so that every row keeps its own depth."""
    global äste
    äste.draw('Crown clusters • branches',0,0,0)
    äste = city_parts()
    laub.flush('Crown clusters')['breeze'] = .34


for x,d,h in sorted(höfe,key=lambda t: -t[1]):
    baum(x,d,h,wuchs.choice((linde,kastanie,ahorn)),1.05,38,26,.5)
    hain()
for s,o in allee:
    x, d, _ = maxi.at(s,o)
    baum(x,d,wuchs.uniform(1.45,1.7)*groß(d),linde,.85,14,11,.62)
hain()
for u,v,h in ((-11.2,-4.6,2.3),(-13.6,-4.2,2.5)):
    baum(*q.point(u,v)[:2],h,linde,.95,20,14,.62)
# Laurels in terracotta tubs, clipped to cones beside the portal.
p = city_parts()
kübel = [(-1.05,-.62,.95,1),(1.05,-.62,.95,1)]+[(u,v,.72,0) for u,v in ((4.9,-5.2),(4.9,-7.),(4.9,-8.8),(9.7,-5.2),(9.7,-7.),(9.7,-8.8),(-3.1,-9.),
    (-3.1,-10.6),(1.7,-9.),(1.7,-10.8),
                                                                  (11.4,-3.4),(13.2,-3.4),(15.,-3.6),(-7.9,-2.4),(-9.3,-2.6))]
for u,v,h,kegel in kübel:
    x, d, _ = q.point(u,v)
    lathe(p,x,d,[(0.,.1),(.15,.135),(.18,.145),(.18,.11)],'Ziegel hell',10)
    if kegel:
        span = TreeSpan(x,d,.16,laub,äste)
        for i in range(7):
            k = .19*(1-i/7.6)
            zweig(xyz(x,d,.24+h*i/7.4),k,.1,(0,8,1,1),12,.7)
        span.finish()
    else:
        baum(x,d,h,(8,0,1,2),.95,9,10,.7,z=.14)
p.draw('Kübel',0,0,0)
hain()
f = Plot(None,*fugger)
for u,v,h in ((-.05,-6.8,2.),(-.1,-4.4,1.7),(.1,-2.,1.8),(0,.3,1.8),(-.1,2.6,1.9),(.1,5.,1.9),(-10.,-4.,2.6),(-10.4,1.4,2.8),(-9.8,5.,2.6),(7.6,-6.6,2.5)):
    baum(*f.point(u,v)[:2],h,wuchs.choice((linde,birke,ahorn)),.9,16,12,.62)
hain()
for i,(x,d,k) in enumerate(sorted(gärten,key=lambda t: -t[1])):
    baum(x,d,wuchs.uniform(1.15,1.6)*k,wuchs.choice((linde,kastanie,ahorn,birke)),.95,14,10,.68)
    if i%16 == 15:
        hain()
hain()


group('20  •  Menschen und Licht')
r = Random(404)
sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
gruppen = []
for _ in range(74):
    u, v = r.uniform(-7.,13.), r.uniform(-15.,-.7)
    x, d, _ = q.point(u,v)
    if gleis.near(x,d)[0] > .75 and hypot(x-.6,d+6.4) > 2.1:
        gruppen.append((x,d,.02,r.choice((1,2,2,3))))
for s in (r.uniform(3.,36.) for _ in range(44)):
    x, d, _ = maxi.at(s,r.choice((-1,1))*r.uniform(.5,2.2))
    gruppen.append((x,d,boden(x,d)+.02,r.choice((1,2,2,3))))
for s in (r.uniform(8.,gleis.near(-3.6,-11.8)[1]) for _ in range(46)):
    x, d, _ = gleis.at(s,r.choice((-1,1))*r.uniform(.9,1.95))
    gruppen.append((x,d,.02,r.choice((1,2,2,3))))
for _ in range(26):
    gruppen.append((*Plot(None,*fugger).point(r.uniform(-9.,9.),r.uniform(-8.6,-7.2))[:2],.02,r.choice((1,2,2,3))))
strollers('Augsburger',9,gruppen,sommer,.31)


def laterne(p, x, d, z=0., h=1.1, k=1.):
    """A slender post with a glazed lantern."""
    lathe(p,x,d,[(z,.06*k),(z+.06*k,.055*k),(z+.1*k,.022*k),(z+h*k,.017*k)],'Eisen',6)
    lathe(p,x,d,[(z+h*k,.035*k),(z+(h+.16)*k,.075*k)],'Laternenglas',6)
    lathe(p,x,d,[(z+(h+.16)*k,.09*k),(z+(h+.24)*k,.02*k)],'Eisen',6)
    glut.append((x,d,z+(h+.05)*k))


p = city_parts()
for i in range(13):
    x, d, _ = gleis.at(4.+4.3*i,(-1,1)[i%2]*1.68)
    laterne(p,x,d)
for u,v in ((-2.6,-3.1),(1.,-3.1),(5.6,-3.),(8.4,-3.2),(11.4,-4.6),(14.6,-4.8),(4.4,-8.9),(9.2,-8.4),(1.9,-12.2),(6.8,-12.6),(12.6,-10.4),
    (16.4,-9.4),(-7.6,-3.4),(-11.,-4.),
            (-16.,-3.2),(-20.6,-3.2),(-25.4,-3.2),(-13.2,1.4),(-13.4,6.4)):
    laterne(p,*q.point(u,v)[:2])
for i in range(12):
    x, d, _ = maxi.at(5.4+2.8*i,(-1,1)[i%2]*1.6)
    laterne(p,x,d,boden(x,d),1.05,groß(d))
for x,d,h in höfe:
    laterne(p,x+.8,d-.5,0.,1.3)
p.draw('Laternen',0,0,0)
for i,(x,d,z) in enumerate(glut):
    if i%5 != 4:
        lamp('Laterne • Licht',xyz(x,d,z),44.*(1. if d < 12 else .6),.1,'ffc47c')


def strahler(ort, ziel, watt, spread=2.4, size=.4, tint='ffb552'):
    """A golden floodlight. Both points are on the axes of the town hall."""
    lamp('Rathaus • Strahler',xyz(*q.point(*ort)),watt,size,tint,xyz(*q.point(*ziel))).data.spread = spread


for a in (-1,1):
    strahler((a*2.9,-4.2,.5),(a*2.6,0,2.4),125.)
    strahler((a*2.,.5,4.5),(a*3.,2.6,7.6),40.,2.6,.2)
strahler((0.,-4.6,.5),(0,0,3.2),125.)
strahler((0.,-7.6,1.2),(0,0,6.2),70.,.62)
strahler((-6.6,-4.6,.5),(-6.75,.5,3.2),115.)
strahler((-6.4,-8.4,1.),(-6.75,.5,7.8),135.,.66)
strahler((-5.4,-7.4,1.),(-6.75,.8,10.4),60.,.42)
