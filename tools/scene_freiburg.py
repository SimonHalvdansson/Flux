"""Freiburg. The minster from the Schlossberg, over vineyard terraces and the roofs of the old town.

The view looks west-north-west, at 298 degrees, from above Kanonenplatz. One metre stands for ten. Between
Schlossbergring and Kaiser-Joseph-Straße the main streets and landmarks stand roughly where they belong. The
choir of the minster points to about 80 degrees, so the hill sees the choir and the south flank with the tower
behind them. The sun goes down on the left over the Vosges, the Kaiserstuhl rises from the Rhine plain to the
right of the spire. Two things are arranged for the picture: the spur in front is turned so that its terraces
face the viewer, and Martinstor, the library, the station tower and the oval town hall stand closer in.
"""
from math import acos, atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16., 211., 5.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset
from hillside import TreeSpan, color, foliage

plots = Plots()
wurf = Random(1120)
blick = radians(298.)


for name,tone,shade in (
        ('Putz creme','f4e5c6','d9c49b'), ('Putz ocker','e8c080','c79a56'), ('Putz gelb','f2d796','d6b167'),
        ('Putz rosa','e5b6a1','c48f7b'), ('Putz lachs','dc9f82','b87a5f'), ('Putz grün','ccd4b7','a4ac8c'),
        ('Putz grau','dad3c8','b6ac9e'), ('Putz weiß','f9f2e6','dfd2be'), ('Putz blau','c4cfd3','97a7ae'),
        ('Gewände','d0a18b','ab7a66'), ('Kaufhausrot','9e3c31','722a24'), ('Granit','a0968d','7e756d'),
        ('Pflaster','a2968a','7d7369'), ('Platten','bfb0a0','998b7d'), ('Asphalt','6d6a6c','545154'),
        ('Wiese','86994f','5d7539'), ('Kies','dccdb0','bda984'), ('Reberde','a98a63','7d6446')):
    surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.012))
# The minster is modelled in real metres, so its stone needs a coarser grain.
for name,tone,shade in (('Buntsandstein','c68d75','94604d'), ('Sandstein hell','e2b8a1','ba8a74'),
                        ('Sandstein dunkel','93604f','653f35'), ('Maßwerk','e5bca5','c1917b')):
    surface(name,tone,.76,texture=(shade,(.9,1.,.7),.012))
for name,tone,shade in (('Trockenmauer','bdab92','867660'), ('Buckelquader','b38b78','7e5c4f')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.015)),True)
for name,tone,shade in (('Biberschwanz','a3563f','733a2d'), ('Biberschwanz dunkel','844638','573029'),
                        ('Biberschwanz hell','b67659','8a5140'), ('Biberschwanz alt','936552','644337'),
                        ('Biberschwanz braun','785548','503a34'), ('Münsterziegel','7d4b3e','54332d'),
                        ('Schiefer','666d75','464d56')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.4,1.6,2.3),.016)),course=.075)
surface('Kupfer','8aae9b',.5,.2,('5a7b6a',(3.1,3.3,1.4),.01))
surface('Blech','727c80',.45,.35)
surface('Gold','edbd5a',.3,.65)
surface('Eisen','30393a',.45,.35)
surface('Holz','7f5539',.62,texture=('533324',(4.,4.,.6),.01))
surface('Tuch','fbf3e0',.75)
surface('Laternenglas','ffe2a8',.3,glow=5.)
shader = surface('Glasmalerei','3a3c52',.25,.2,glow=.075).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffa95c')
reben = [surface(f'Rebe {i}',tone,.8,texture=(shade,(5.2,5.6,6.1),.03)).name for i,(tone,shade) in
         enumerate((('6f8f3c','40592a'), ('83a046','4c662e'), ('5f8138','384f26'), ('97ab50','5b7034')))]
ziegel = ('Biberschwanz','Biberschwanz dunkel','Biberschwanz hell','Biberschwanz alt','Biberschwanz braun','Biberschwanz')
putze = ('Putz creme','Putz ocker','Putz gelb','Putz rosa','Putz grau','Putz grün','Putz weiß','Putz creme','Putz blau','Putz lachs','Putz weiß')


class Rahmen(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Rahmen) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def stufe(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


# --- The map -----------------------------------------------------------------------------
turm, achse, masse = (-1.3,4.), blick-pi/2-radians(80.)+pi, .1


def muenster(u, v):
    """From the axes of the minster, in real metres: u towards the choir, v to the north, from the west tower."""
    c, s = cos(achse), sin(achse)
    return turm[0]+masse*(c*u-s*v), turm[1]+masse*(s*u+c*v)


def kontur(r, s):
    """A contour of the spur: s < 0 on the bank above the road, 0 to 1 around the nose, then straight on."""
    if s < 0.:
        return 17.-r, -29.-3.7*s
    if s > 1.:
        return 17.+(s-1.)*20., -29.-r
    return 17.-r*cos(s*pi/2), -29.-r*sin(s*pi/2)


mauern = [(25.*(1.-.45*k/3.4),.45*k-.33,.45*k) for k in range(1,8)]   # radius, foot and top of each wall


def terrasse(r):
    """Height of the terraced ground at radius r."""
    aussen, unten = 25., 0.
    for radius,fuss,krone in mauern:
        if r > radius:
            return unten+(fuss-unten)*(aussen-r)/(aussen-radius)
        aussen, unten = radius, krone
    return unten+.12*(aussen-r)/aussen


def streifen(p, punkte, breite, z, m):
    """A road or path with mitred bends."""
    a = [atan2(v-d,u-x) for (x,d),(u,v) in zip(punkte,punkte[1:])]
    rand = []
    for i,(x,d) in enumerate(punkte):
        s, t = a[max(0,i-1)], a[min(i,len(a)-1)]
        k = .5*breite/cos(.5*(s-t))
        rand.append([(x-j*k*sin(.5*(s+t)),d+j*k*cos(.5*(s+t)),z) for j in (-1,1)])
    for (b,c),(e,f) in zip(rand,rand[1:]):
        p.face([b,e,f,c],m)


def bogen(punkte, n=6):
    """A smooth curve through a list of points."""
    q, out = [punkte[0],*punkte,punkte[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(2)))
    return out+[punkte[-1]]


salzstrasse = bogen([(-9.8,12.2),(-10.4,2.),(-11.2,-10.8),(-14.6,-20.1),(-16.9,-26.5),(-18.2,-31.),(-21.,-36.5),(-26.,-41.)])
schusterstrasse = [(-6.55,12.),(-3.45,-10.6)]
herrenstrasse = bogen([(-14.4,-19.9),(-9.4,-14.3),(-3.4,-10.8),(4.,-9.2),(12.2,-8.6),(20.,-6.2),(30.,-2.)])
konviktstrasse = bogen([(-14.6,-20.6),(-8.,-17.1),(0.,-15.4),(12.2,-15.3)])
ring = bogen([(-40.,-27.6),(-28.,-26.4),(-17.,-28.4),(-8.,-24.2),(4.,-23.6),(16.,-22.6),(28.,-19.4),(44.,-12.)])
kajo = [(-46.,14.4),(-24.,12.9),(-9.8,12.1),(6.,12.1),(18.,12.9),(44.,15.4)]
muensterplatz = [(.46,-8.47),(7.5,-7.2),(10.5,-2.15),(1.57,9.28),(-5.9,9.2),(-4.63,-1.97)]


group('09  •  Altstadt')
p = city_parts()
for i in range(26):
    for j in range(20):
        x, d = -52.+4*i, -64.+4*j
        if d > -28. and x < -30.:          # the wider city brings its own ground
            continue
        p.face([(x+4*a,min(d+4*b,13.4),0.) for a,b in ((0,0),(1,0),(1,1),(0,1))],'Pflaster')
p.draw('Road bed',0,0,0)
p = city_parts()
p.face([(x,d,.015) for x,d in muensterplatz],'Platten')
p.draw('Münsterplatz',0,0,0)
strassen = city_parts()
streifen(strassen,ring,2.3,.012,'Asphalt')
streifen(strassen,kajo,1.5,.012,'Platten')
streifen(strassen,salzstrasse,1.05,.02,'Platten')
strassen.draw('Straßen',0,0,0)


# The hill: a mesh of contour lines that jump up at every wall.
rand = [-1.,-.8,-.6,-.4,-.2]+[i/30 for i in range(31)]+[1.+.14*i for i in range(1,11)]
radien = [25.]
for radius,_,_ in mauern:
    a = radien[-1]
    radien += [a+(radius-a)*i/3 for i in range(1,3)]+[radius+.001,radius-.05]
radien += [.9,.02]


def hang(i, j):
    x, d = kontur(radien[j],rand[i])
    return xyz(x,d,terrasse(radien[j])*stufe((-25.4-d)/3.6)-.01)


grid_mesh('Castle hill',len(rand)-1,len(radien)-1,hang,'Wiese')


group('10  •  Münster')


def spitz(u, z, w, h, n=5, k=1.):
    """Outline of a pointed opening with its sill at z. k is the radius of the arcs in widths."""
    r = k*w
    a = acos((r-w/2)/r)
    s = z+h-r*sin(a)
    right = [(u+w/2-r+r*cos(a*i/n),s+r*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def feld(f, u, y, z, w, h, m, n=5, k=1.):
    f.face([(a,y,b) for a,b in spitz(u,z,w,h,n,k)],m)


def gewaende(f, u, y, z, w, h, b, e, m, n=5, k=1.):
    """A moulding of width b around a pointed opening, standing e out of the wall."""
    lines = [o[1:]+o[:1] for o in (spitz(u,z,w,h,n,k),spitz(u,z,w+2*b,h+1.5*b,n,k))]
    n = len(lines[0])
    f.add([(a,y-s,c) for line,s in ((0,0.),(0,e),(1,e),(1,0.)) for a,c in lines[line]],
          [(q*n+j,(q+1)*n+j,(q+1)*n+j+1,q*n+j+1) for q in range(3) for j in range(n-1)],m)


def rosette(f, u, y, z, r, b, m, steps=12, e=.3):
    archivolt(f,u,y,z,r-b,r-b,b,e,m,steps,0,2*pi)


def fenster(f, u, y, z, w, h, lights=3, glass='Glasmalerei', m='Maßwerk', k=1.):
    """A traceried window in real metres: glass, mullions, circles in the head and a hood mould."""
    feld(f,u,y-.12,z,w,h,glass,5,k)
    gewaende(f,u,y,z,w,h,.45,.5,m,5,k)
    f.block(u,y-.3,z-.25,w+1.6,1.,.5,m)
    foot = h-.8*w*k**.5
    for i in range(1,lights):
        f.block(u+(i/lights-.5)*w,y-.24,z+foot/2,.26,.3,foot,m)
    rosette(f,u,y-.42,z+foot+.22*w,.23*w,.24,m,10)
    if lights > 2:
        for s in (-1,1):
            rosette(f,u+s*.25*w,y-.42,z+foot-.06*w,.13*w,.2,m,8)


def strebe(f, u, y, w, stufen, m='Buntsandstein', slope=1.2):
    """A buttress on the wall v = y. stufen lists (height, projection) from the ground up."""
    o = [(y,0.),(y-stufen[0][1],0.)]
    for (h,e),(_,g) in zip(stufen,[*stufen[1:],(0.,0.)]):
        o += [(y-e,h),(y-g,h+slope*(e-g))]
    n = len(o)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in o],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def fiale(t, x, y, z, w, h, m='Sandstein hell', turn=0.):
    """A pinnacle with four small gables, crockets and a finial."""
    q = Rahmen(t,x,y,z,turn)
    q.block(0,0,.2*h,w,w,.4*h,m)
    frieze(q,0,0,[(.38*h,1.3*w,1.3*w),(.42*h,1.3*w,1.3*w),(.46*h,.8*w,.8*w),(.93*h,.16*w,.16*w)],m)
    for i in range(3):
        k = .56+.13*i
        r = .4*w*(1.-(k-.46)/.5)+.1*w
        q.block(0,0,k*h,2.5*r,.35*r,.25*w,m)
        q.block(0,0,k*h,.35*r,2.5*r,.25*w,m)
    lathe(q,0,0,[(.92*h,.1*w),(.955*h,.32*w),(h,.06*w)],m,5)


def bruestung(f, u0, u1, y, z, h, m='Maßwerk', step=1.5):
    """A pierced parapet along v = y."""
    n = max(1,round(abs(u1-u0)/step))
    u, L = (u0+u1)/2, abs(u1-u0)
    f.block(u,y,z+.12*h,L,.34,.24*h,m)
    f.block(u,y,z+.92*h,L,.4,.16*h,m)
    for i in range(n+1):
        f.block(u0+(u1-u0)*i/n,y,z+.54*h,.24,.24,.62*h,m)


def lochwand(f, w, z0, z1, a, sill, h, y, e, m, n=6, k=1.):
    """A wall in front of v = y, e thick, with a pointed opening to look through."""
    o = spitz(0.,sill,a,h,n,k)
    right = o[1:n+3]
    for v,flip in ((y,False),(y+e,True)):
        def quad(q):
            f.face([(u,v,z) for u,z in (q[::-1] if flip else q)],m)
        quad([(-w/2,z0),(w/2,z0),(w/2,sill),(-w/2,sill)])
        quad([(-w/2,sill+h),(w/2,sill+h),(w/2,z1),(-w/2,z1)])
        for (u,z),(p_,q_) in zip(right,right[1:]):
            quad([(u,z),(w/2,z),(w/2,q_),(p_,q_)])
            quad([(-w/2,z),(-u,z),(-p_,q_),(-w/2,q_)])
    for (u,z),(p_,q_) in zip(o,o[1:]+o[:1]):
        f.face([(u,y,z),(p_,y,q_),(p_,y+e,q_),(u,y+e,z)],m)


# The west tower: a square, the star gallery, the open octagon and the pierced spire.
stamm = city_parts()
t = Rahmen(stamm,*turm,0.,achse,masse)
t.block(0,0,18.6,13.6,13.6,37.2,'Buntsandstein')
for z,k in ((1.2,.5),(13.2,.35),(25.6,.35),(35.4,.5)):
    frieze(t,0,0,[(z-.4,13.6+k,13.6+k),(z-.1,13.6+2.2*k,13.6+2.2*k),(z+.3,13.6+2.2*k,13.6+2.2*k),(z+.7,13.6,13.6)],'Sandstein hell')
for k in range(4):
    f = Rahmen(t,0,0,0,k*pi/2)
    for s in (-1,1):
        strebe(f,s*5.6,-6.8,2.3,((12.6,3.4),(25.,2.8),(33.4,2.)))
        fiale(f,s*5.6,-9.,25.2,1.5,9.)
        feld(f,s*1.75,-6.86,27.2,1.7,6.6,'reveal',5)
        gewaende(f,s*1.75,-6.8,27.2,1.7,6.6,.35,.4,'Maßwerk',5)
    fenster(f,0.,-6.8,14.6,4.2,9.6,3,'cool')
stern = [((10.6 if i%2 else 8.7)*cos(pi*i/12),(10.6 if i%2 else 8.7)*sin(pi*i/12)) for i in range(24)]
rings(t,[[(.72*u,.72*v,35.4) for u,v in stern],[(u,v,37.) for u,v in stern],[(u,v,37.6) for u,v in stern]],'Sandstein hell')
for (a,b),(c,e) in zip(stern,stern[1:]+stern[:1]):
    f = Rahmen(t,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a))
    L = hypot(c-a,e-b)
    bruestung(f,-L/2,L/2,.25,37.5,1.6,step=1.)
A, seite = 6., 12.*sin(pi/8)/cos(pi/8)
R = A/cos(pi/8)
lathe(t,0,0,[(37.4,R),(47.2,R)],'Buntsandstein',8,pi/8)
lathe(t,0,0,[(46.4,R+.1),(46.8,R+.55),(47.3,R+.55),(47.9,R+.1)],'Sandstein hell',8,pi/8)
for k in range(8):
    f = Rahmen(t,0,0,0,k*pi/4)
    for s in (-1,1):
        feld(f,s*.95,-A-.05,39.4,1.35,5.8,'reveal',4)
        gewaende(f,s*.95,-A,39.4,1.35,5.8,.28,.35,'Maßwerk',4)
    # One of the eight tall windows, its tracery and the gable above it.
    lochwand(f,seite,47.2,67.2,3.5,49.,15.4,-A,1.1,'Buntsandstein')
    gewaende(f,0.,-A,49.,3.5,15.4,.4,.55,'Maßwerk',6)
    for s in (-1,1):
        f.block(s*.62,-A+.4,54.6,.3,.42,11.4,'Maßwerk')
    f.block(0.,-A+.4,56.2,3.4,.36,.3,'Maßwerk')
    rosette(f,0.,-A+.2,61.6,1.15,.3,'Maßwerk',10,.4)
    for s in (-1,1):
        rosette(f,s*1.1,-A+.2,59.4,.62,.22,'Maßwerk',8,.4)
        q = [(s*2.75,63.4),(s*2.2,63.4),(0.,71.9),(0.,73.4)]
        polygon(f,q if s < 0 else q[::-1],-A-.75,.6,'Sandstein hell')
        for i in range(1,5):
            f.block(s*2.6*(1.-i/5),-A-.5,63.4+9.7*i/5+.5,.5,.5,.55,'Sandstein hell')
    rosette(f,0.,-A-.7,67.3,1.05,.3,'Maßwerk',10,.4)
    lathe(f,0.,-A-.45,[(73.,.2),(73.7,.62),(74.2,.2),(74.9,.42),(75.3,.08)],'Sandstein hell',6)
    bruestung(f,-seite/2,seite/2,-A+.1,67.2,1.9,step=1.1)
    # Slender piers at the corners of the octagon, heavier ones above the corners of the square.
    g = Rahmen(t,0,0,0,k*pi/4+pi/8)
    if k%2:
        for z0,z1,w in ((37.4,47.4,3.),(47.4,55.6,2.5)):
            g.block(0.,-R-.7,(z0+z1)/2,w,3.2,z1-z0,'Buntsandstein')
        g.block(0.,-R-.7,55.8,3.,3.6,.6,'Sandstein hell')
        fiale(g,0.,-R-1.1,55.8,1.9,15.)
        for s in (-1,1):
            fiale(g,s*1.1,-R-2.2,47.4,.8,8.)
            feld(g,s*.58,-R-2.33,39.4,.75,6.6,'reveal',4)
        lathe(g,0.,-R-2.3,[(56.,.3),(57.2,.34),(57.8,.16),(58.,.3),(58.4,.24),(58.6,.05)],'Sandstein hell',6)
    else:
        g.block(0.,-R-.2,57.2,1.5,1.5,20.,'Buntsandstein')
        fiale(g,0.,-R-.3,67.,1.25,9.5)

# The spire of 46 metres is nothing but eight ribs, their cross pieces and tracery.
fuss, spitze, breit = 68.4, 113.4, 5.55


def helm(z):
    """Distance from the axis to the flat sides of the spire."""
    k = (spitze-z)/(spitze-fuss)
    return .24+(breit-.24)*(.94*k+.06*k*k)


def pkt(u, z):
    """A point on one flat side of the spire."""
    return u, -helm(z)+.05, z


def reif(f, z, s, dick=.24, n=8):
    """A ring of tracery with radius s in one panel of the spire."""
    pts = [pkt(s*cos(2*pi*j/n+.39),z+s*sin(2*pi*j/n+.39)) for j in range(n)]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        f.tube(a,b,dick,'Maßwerk',n=4)


stufen = [68.4,75.2,81.4,87.,92.,96.5,100.5,104.,107.,109.6]
for k in range(8):
    f = Rahmen(t,0,0,0,k*pi/4)
    g = Rahmen(t,0,0,0,k*pi/4+pi/8)
    rippe = [(z,helm(z)/cos(pi/8)) for z in (fuss,80.,92.,103.,spitze)]
    for (z,r),(y,q) in zip(rippe,rippe[1:]):
        g.tube((0,-r,z),(0,-q,y),.52-.008*(z-fuss),'Sandstein hell',.52-.008*(y-fuss),n=5)
    for i in range(24):
        z = fuss+1.2+1.8*i
        r, w = helm(z)/cos(pi/8), .62-.013*i
        g.block(0,-r-.42,z,.5*w,.95*w,.72*w,'Sandstein hell')
    for i,(a,b) in enumerate(zip(stufen,stufen[1:])):
        ta = sin(pi/8)/cos(pi/8)
        r, q = helm(a), helm(b)
        f.tube((-r*ta,-r,a),(r*ta,-r,a),.34-.018*i,'Maßwerk',n=4)
        m, h = (r+q)/2, b-a
        w = 2*m*ta
        mitte = (a+b)/2
        if i == 0:
            f.tube(pkt(0.,a),pkt(0.,a+.5*h),.24,'Maßwerk',n=4)
            for s in (-1,1):
                f.tube(pkt(s*.94*r*ta,a+.36*h),pkt(s*.47*r*ta,a+.58*h),.22,'Maßwerk',n=4)
                f.tube(pkt(s*.47*r*ta,a+.58*h),pkt(0.,a+.36*h),.22,'Maßwerk',n=4)
            reif(f,a+.74*h,.2*h)
        elif i%2 or i > 6:
            reif(f,mitte,.43*min(w,h),.25-.012*i)
            if i < 6:
                for s in (-1,1):
                    f.tube(pkt(-.3*w,mitte+s*.3*w),pkt(.3*w,mitte-s*.3*w),.16,'Maßwerk',n=4)
        else:
            for s in (-1,1):
                f.tube(pkt(s*.98*r*ta,a),pkt(-s*.98*q*ta,b),.24-.012*i,'Maßwerk',n=4)
            reif(f,mitte,.24*min(w,h),.2)
lathe(t,0,0,[(108.6,.75),(112.4,.42),(113.2,.42),(113.6,1.15),(114.1,1.15),(114.5,.4),(114.9,.75),(115.3,.75),(115.8,.12)],'Sandstein hell',8,pi/8)
for k in range(4):
    a = k*pi/2
    t.block(1.3*cos(a),1.3*sin(a),114.,.8,.8,.7,'Sandstein hell')
t.tube((0,0,115.4),(0,0,118.2),.12,'Gold',n=5)
t.block(0,0,117.4,1.5,.12,.5,'Gold')
stamm.draw('Münsterturm',0,0,0)


def satteldach(q, w, l, h, rise, m, wall, over=.1, verge=.05, trim='Gewände', dick=.05):
    """A gabled roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-dick),(s*A,s*-B,e-dick),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,0,top-dick),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def strebebogen(f, u, v0, v1, z0, z1, m='Sandstein hell', w=.8):
    """A flying buttress from the pier at v0 up to the wall at v1."""
    g = Rahmen(f,u,0,0,pi/2)
    L, H = v1-v0, z1-z0
    unten = [(v1-L*cos(a),z0-2.6+(H+.4)*sin(a)) for a in (i*pi/12 for i in range(7))]
    polygon(g,[*unten,(v1,z1),(v0,z0)],-w/2,w,m)


def rundbogen(f, u, y, z, w, h, glass='cool', m='Sandstein hell', b=.3, e=.35, steps=6):
    """A round-headed Romanesque window with its archivolt."""
    arch(f,u,y-.08,z,w,h,w/2,glass,steps)
    archivolt(f,u,y-e,z+h-w/2,w/2,w/2,b,e,m,steps)
    for s in (-1,1):
        f.block(u+s*(w+b)/2,y-e/2,z+(h-w/2)/2,b,e,h-w/2,m)


def hahnenturm(t, u, v):
    """A cockerel tower: Romanesque below, two Gothic storeys and a small pierced spire."""
    q = Rahmen(t,u,v)
    lathe(q,0,0,[(0.,4.25),(29.4,4.25)],'Buntsandstein',8,pi/8)
    for z in (12.,18.,23.6,29.2):
        lathe(q,0,0,[(z-.4,4.25),(z,4.75),(z+.35,4.75),(z+.7,4.25)],'Sandstein hell',8,pi/8)
    lathe(q,0,0,[(29.6,4.),(43.4,3.9)],'Buntsandstein',8,pi/8)
    lathe(q,0,0,[(42.8,4.),(43.2,4.5),(43.6,4.5),(43.9,3.6)],'Sandstein hell',8,pi/8)
    for k in range(8):
        f = Rahmen(q,0,0,0,k*pi/4)
        y = -4.25*cos(pi/8)
        for z in (13.4,19.4,24.8):
            for s in (-1,1):
                rundbogen(f,s*.68,y,z,.9,3.1,'reveal',b=.2,e=.25,steps=4)
        y = -3.95*cos(pi/8)
        for z,h in ((30.6,5.2),(37.,5.4)):
            feld(f,0.,y-.06,z,1.7,h,'reveal',4)
            gewaende(f,0.,y,z,1.7,h,.3,.35,'Maßwerk',4)
            f.block(0.,y-.12,z+.4*h,.2,.16,.8*h,'Maßwerk')
        polygon(f,[(-1.45,43.2),(1.45,43.2),(0,47.4)],y-.25,.35,'Sandstein hell')
        rosette(f,0.,y-.3,44.7,.55,.18,'Maßwerk',7,.2)
        lathe(f,0.,y-.05,[(47.2,.1),(47.6,.34),(48.,.08)],'Sandstein hell',5)
        g = Rahmen(q,0,0,0,k*pi/4+pi/8)
        fiale(g,0.,-3.75,43.2,.6,4.4)
        g.tube((0,-3.5,43.6),(0,-.22,56.),.26,'Sandstein hell',.16,n=4)
        for i in range(8):
            z = 45.+1.35*i
            r = 3.5-(z-43.6)*3.28/12.4
            g.block(0,-r-.2,z,.24,.42,.34,'Sandstein hell')
        for i in range(5):
            z = 45.4+2.1*i
            r = (3.5-(z-43.6)*3.28/12.4)*cos(pi/8)
            b = r*sin(pi/8)/cos(pi/8)
            f.tube((-b,-r,z),(b,-r,z),.15,'Maßwerk',n=4)
            if i < 4:
                z1 = z+2.1
                r1 = (3.5-(z1-43.6)*3.28/12.4)*cos(pi/8)
                b1 = r1*sin(pi/8)/cos(pi/8)
                f.tube((-b,-r,z),(b1,-r1,z1),.12,'Maßwerk',n=4)
                f.tube((b,-r,z),(-b1,-r1,z1),.12,'Maßwerk',n=4)
    lathe(q,0,0,[(55.6,.3),(56.2,.62),(56.8,.3),(57.1,.1)],'Sandstein hell',7)
    q.tube((0,0,57.),(0,0,58.6),.09,'Gold',n=5)
    q.block(0.,0.,59.,1.5,.4,.75,'Gold')               # the cockerel looks into the wind
    q.block(-.75,0.,59.6,.45,.34,.9,'Gold')
    q.block(.85,0.,59.5,.7,.3,1.2,'Gold')


schiff = city_parts()
t = Rahmen(schiff,*turm,0.,achse,masse)
t.block(35.4,0,14.,57.2,13.,28.,'Buntsandstein')
t.block(29.6,0,7.25,45.2,31.,14.5,'Buntsandstein')
satteldach(Rahmen(t,35.4,0,0),57.4,13.,28.,12.,'Münsterziegel','Buntsandstein',.7,.2,'Sandstein hell',.5)
for wende in (0.,pi):
    f = Rahmen(t,0,0,0,wende)
    k = -1. if wende else 1.
    f.face([(k*7.,-15.4,14.7),(k*52.,-15.4,14.7),(k*52.,-6.4,19.4),(k*7.,-6.4,19.4)][::1 if k > 0 else -1],'Münsterziegel')
    f.block(k*29.5,-15.5,1.,45.4,.7,2.,'Sandstein dunkel')
    for z,y in ((14.3,-15.6),(27.6,-6.6),(19.6,-6.55)):
        f.block(k*29.5,y,z,45.,.7,.7,'Sandstein hell')
    bruestung(f,k*7.6,k*52.,-15.5,14.6,1.7)
    bruestung(f,k*7.6,k*52.,-6.9,28.,1.4)
    for i in range(6):
        u = k*(10.75+7.5*i)
        if wende:                          # nobody sees the windows of the north side
            break
        fenster(f,u,-15.5,3.4,4.3,9.6)
        fenster(f,u,-6.5,20.,4.,6.7)
    for i in range(1,6):
        u = k*(7.+7.5*i)
        strebe(f,u,-15.5,1.7,((8.4,3.4),(15.2,2.7)))
        f.block(u,-16.6,18.2,1.5,2.4,6.8,'Buntsandstein')
        fiale(f,u,-16.8,21.4,1.7,9.6)
        f.block(u,-17.9,17.7,.7,.5,2.4,'Sandstein hell')
        strebebogen(f,u,-15.6,-6.4,20.6,26.2)
        fiale(f,u,-6.7,27.8,.7,4.2)
# The transept with its rose window and the Renaissance porch on the south side.
t.block(58.,0,11.,12.4,35.,22.,'Buntsandstein')
satteldach(Rahmen(t,58.,0,0,pi/2),35.,12.4,22.,9.4,'Münsterziegel','Buntsandstein',.5,.2,'Sandstein hell',.5)
for wende in (0.,pi):
    f = Rahmen(t,58.,0,0,wende)
    for s in (-1,1):
        strebe(f,s*5.5,-17.5,1.5,((9.,1.6),(20.,1.1)))
        q = [(s*6.9,21.6),(s*6.,21.6),(0.,31.),(0.,32.4)]
        polygon(f,q if s < 0 else q[::-1],-17.9,.8,'Sandstein hell')
        rundbogen(f,s*2.1,-17.5,7.6,1.5,4.6,'Glasmalerei')
    for z in (12.8,18.2,22.8):
        f.block(0.,-17.55,z,11.,.5,.45,'Sandstein hell')
    lathe(f,0.,-17.6,[(32.2,.3),(33.,.9),(33.8,.3),(34.4,.6),(34.9,.1)],'Sandstein hell',6)
    f.face([(2.5*cos(pi*i/8),-17.62,15.5+2.5*sin(pi*i/8)) for i in range(16)],'Glasmalerei')
    rosette(f,0.,-18.,15.5,2.9,.5,'Maßwerk',16,.5)
    rosette(f,0.,-17.9,15.5,1.1,.24,'Maßwerk',10,.3)
    for i in range(12):
        a = pi*i/6
        f.tube((.9*cos(a),-17.8,15.5+.9*sin(a)),(2.5*cos(a),-17.8,15.5+2.5*sin(a)),.12,'Maßwerk',n=4)
    rundbogen(f,0.,-17.5,24.2,1.4,3.4,'reveal')
f = Rahmen(t,58.,0,0)
f.block(0.,-20.2,3.,9.4,5.4,6.,'Buntsandstein')
f.block(0.,-20.2,6.2,10.4,6.2,.6,'Sandstein hell')
bruestung(f,-5.,5.,-23.,6.4,1.4)
for u in (-4.2,-1.5,1.5,4.2):
    lathe(f,u,-23.2,[(.4,.42),(.8,.3),(4.8,.27),(5.2,.45),(5.8,.45)],'Sandstein hell',8)
for u in (-2.85,0.,2.85):
    arch(f,u,-22.95,.3,1.9,4.6,.95,'reveal' if u else 'Holz')
for v in (-11.4,11.4):
    hahnenturm(t,68.4,v)
schiff.draw('Langhaus und Hahnentürme',0,0,0)


# The late Gothic choir: every chapel ends in a blunt wedge between two windows.
chor = city_parts()
t = Rahmen(chor,*turm,0.,achse,masse)
bogenwinkel = [radians(a) for a in (-90,-54,-18,18,54,90)]
ecken = [(64.6,-17.),(75.7,-17.),(86.9,-17.)]+[(98.+17.*cos(a),17.*sin(a)) for a in bogenwinkel]+[(86.9,17.),(75.7,17.),(64.6,17.)]
kranz = [ecken[0]]
for (a,b),(c,e) in zip(ecken,ecken[1:]):
    L = hypot(c-a,e-b)
    kranz += [((a+c)/2+1.9*(e-b)/L,(b+e)/2-1.9*(c-a)/L),(c,e)]
hoch = [(64.,-6.5)]+[(98.+(6.5+.4*(abs(a) < 1.5))*cos(a),(6.5+.4*(abs(a) < 1.5))*sin(a)) for a in bogenwinkel]+[(64.,6.5)]
rings(t,[[(u,v,z) for u,v in kranz] for z in (0.,14.4)],'Buntsandstein')
rings(t,[[(u,v,z) for u,v in hoch] for z in (12.,28.6)],'Buntsandstein')


def innen(u, v):
    r = hypot(u-98.,v)
    return (u,6.4*(1 if v > 0 else -1)) if u < 98. else (98.+6.5*(u-98.)/r,6.5*v/r)


for a,b in zip(kranz,kranz[1:]):
    t.face([(*a,14.5),(*b,14.5),(*innen(*b),17.6),(*innen(*a),17.6)],'Schiefer')
    L = hypot(b[0]-a[0],b[1]-a[1])
    f = Rahmen(t,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    f.block(0.,0.,1.,L,.8,2.,'Sandstein dunkel')
    f.block(0.,-.1,14.2,L,.8,.6,'Sandstein hell')
    fenster(f,0.,0.,3.4,3.1,9.8,3)
    bruestung(f,-L/2,L/2,-.1,14.5,1.6)
for i in range(1,len(kranz)-1):
    (a,b),(c,e) = kranz[i-1], kranz[i+1]
    u, v = kranz[i]
    L = hypot(c-a,e-b)
    nu, nv = (e-b)/L, -(c-a)/L
    f = Rahmen(t,u,v,0.,atan2(nu,-nv))
    if i%2:
        strebe(f,0.,.3,.9,((6.4,1.5),(13.8,1.1)))
        fiale(f,0.,-.2,14.4,.8,5.4)
        continue
    strebe(f,0.,.6,1.7,((7.4,3.6),(15.,2.9)))
    f.block(0.,-.7,18.6,1.5,2.8,8.,'Buntsandstein')
    fiale(f,0.,-.8,22.4,1.8,11.4)
    fiale(f,0.,-1.9,18.,.8,7.)
    strebebogen(f,0.,.4,10.4,21.4,26.8)
    f.block(0.,4.6,20.6,1.1,1.4,6.6,'Buntsandstein')
    fiale(f,0.,4.6,23.8,1.2,8.6)
for i,(a,b) in enumerate(zip(hoch,hoch[1:])):
    L = hypot(b[0]-a[0],b[1]-a[1])
    f = Rahmen(t,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    f.block(0.,-.1,28.2,L,.9,.8,'Sandstein hell')
    bruestung(f,-L/2,L/2,-.3,28.6,1.4)
    n = 3 if L > 20 else 1
    for j in range(n):
        fenster(f,((j+.5)/n-.5)*L*.98,0.,18.4,4.6 if n > 1 else 2.7,8.8,4 if n > 1 else 2)
    for j in range(n):
        fiale(f,(j/n-.5)*L,-.2,28.4,.8,5.)
out = [(u+(.9*(u-98.)/6.9 if u > 98.5 else 0.),v*1.12) for u,v in hoch]
rings(t,[[(u,v,28.) for u,v in out],[(u,v,28.4) for u,v in out],
         [(min(u,99.)+(.3 if u > 98.5 else 0.),.02*v,41.4) for u,v in hoch]],'Münsterziegel')
t.tube((99.,0,41.),(99.,0,44.6),.16,'Gold',n=5)
t.block(99.,0,43.6,.2,1.5,.24,'Gold')
chor.draw('Chor',0,0,0)
for u,v,w,l in ((29.,0.,58.,34.),(58.,0.,13.,42.),(89.,0.,54.,40.),(0.,0.,20.,20.)):
    plots.reserve(*muenster(u,v),w*masse,l*masse,achse,fixed=True)


group('11  •  Häuser')
zar = wurf
scheiben = ('cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool')
gauben = ('cool','smoke','honey','cool','amber')
laeden = ('5f7466','7b4a3c','8a7f6c','54636b','6f7f5c','a8674c')


def kasten(f, u, y, z, w, h, trim, detail, laden=None):
    """A casement in the wall v = y, on request with shutters."""
    k = .024
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.021,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],zar.choice(scheiben))
    if laden:
        for s in (-1,1):
            c = u+s*.8*w
            f.face([(c+a*.27*w,y-.024,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],laden)
    if detail > 1:
        f.block(u,y-.03,z-.034,w+.09,.05,.028,trim)
        f.block(u,y-.026,z+h/2,.016,.012,h,trim)
        f.block(u,y-.026,z+.64*h,w,.012,.016,trim)


def gaube(q, u, b, h, k, t, w, f, wall, roof, schlepp=False):
    """A dormer on the slope above v = -b, gabled or under a shed roof. t is its place on the way up."""
    v = -b*(1-t)
    z, first = h+k*(v+b), f+(.12*w if schlepp else .4*w)
    back = v+f/k
    e, o = w/2+.03, z+f-.02
    if schlepp:
        q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wall)
        weit = v+f/(k-.42)
        q.face([(u-e,v-.05,o),(u+e,v-.05,o),(u+e,weit,z+k*(weit-v)),(u-e,weit,z+k*(weit-v))],roof)
        for s in (-1,1):
            n = [(u+s*w/2,v,z),(u+s*w/2,weit,z+k*(weit-v)),(u+s*w/2,v,z+f)]
            q.face(n if s > 0 else n[::-1],wall)
    else:
        weit = v+first/k
        q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],wall)
        q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
        q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
        q.face([(u+e,v-.04,o),(u+e,back,o),(u,weit,z+first+.02),(u,v-.04,z+first+.02)],roof)
        q.face([(u,v-.04,z+first+.02),(u,weit,z+first+.02),(u-e,back,o),(u-e,v-.04,o)],roof)
    q.face([(u-.33*w,v-.012,z+.14*f),(u+.33*w,v-.012,z+.14*f),(u+.33*w,v-.012,z+.9*f),(u-.33*w,v-.012,z+.9*f)],zar.choice(gauben))


def kamin(q, u, v, z0, z1, w=.11):
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,zar.choice(('Putz weiß','Putz grau','brick','Putz creme')))
    q.block(u,v,z1,w*1.35,w*1.7,.03,'Granit')


def treppengiebel(q, l, h, rise, n, u, wall, trim='Gewände', dick=.1):
    """A stepped gable in the plane across the ridge at u. l is the depth of the house."""
    for i in range(n):
        w, z0, z1 = l*(1.-i/n)+.06, h+rise*i/n, h+rise*(i+1)/n+.08
        q.block(u,0,(z0+z1)/2,dick-.006*i,w,z1-z0,wall)
        q.block(u,0,z1+.008,dick*1.3,w+.03,.02,trim)


def haus(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='first', rise=None, *, bays=None, shop=False,
         dormers=0, reihen=1, stacks=1, detail=1, trim='Gewände', laden=None, schlepp=False, stufen=0):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Rahmen(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.92*s)))
    q.block(0,0,h/2,w,l,h,wall)
    seiten = cos(turn),-sin(turn),-cos(turn),sin(turn)
    for side,facing in enumerate(seiten):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w)) if side%2 else bays
        f, t = Rahmen(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.03,.1*s,'Granit')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    g, k = zar.choice(('honey','amber','cool','honey','smoke')), .36*t
                    for y,e,m in ((.012,.024,trim),(.021,0.,g)):
                        f.face([(u+i_*(k+e),-out-y,o) for i_,o in ((-1,.03*s),(1,.03*s),(1,.72*s+e),(-1,.72*s+e))],m)
                else:
                    kasten(f,u,-out,(j+.24)*s,min(.34*t,.34*s),.54*s,trim,detail if side == 0 else min(detail,1),laden if j else None)
    q.block(0,0,h-.03,w+.05,l+.07,.06,trim)
    rise = rise or min(.6*l,2.4*s)
    top = h+rise
    if style == 'giebel':
        satteldach(Rahmen(q,0,0,0,pi/2),l,w,h,rise,roof,wall,.06,.04,trim,.035)
        for side in (0,2):
            if seiten[side] > .08:
                f = Rahmen(q,0,0,0,side*pi/2)
                for u,z_ in ((-.17,.16),(.17,.16),(0.,.52)):
                    kasten(f,u*w,-b,h+z_*rise,.24*s,.4*s,trim,1)
                if stufen:
                    treppengiebel(Rahmen(q,0,0,0,(side+1)*pi/2),w,h,rise,stufen,-b,wall,trim)
        k = 0.
    elif style == 'walm':
        o, k = .06, 2*rise/l
        e = max(.02,a-.8*b)
        base = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.035) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansarde':
        k, knie = 0., h+.66*rise
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.03,.07),(h+.02,.06),(knie,-.15))]
                +[[(u*max(.03,a-.8*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
        for side,facing in enumerate(seiten):
            if facing > .2:
                g, span, out = Rahmen(q,0,0,0,side*pi/2), *((l,a) if side%2 else (w,b))
                n = max(1,round(span/.62))
                for i in range(n):
                    u = ((i+.5)/n-.5)*(span-.3)
                    g.block(u,-out+.05,h+.34*rise,.2,.18,.44*rise,trim)
                    g.block(u,-out+.04,h+.58*rise,.26,.24,.035,'Blech')
                    g.face([(u+i_*.07,-out-.05,h+o*rise) for i_,o in ((-1,.18),(1,.18),(1,.5),(-1,.5))],zar.choice(gauben))
    elif style == 'pult':
        k = 0.
        rings(q,[[(-a-.02,-b-.04,h-.03),(a+.07,-b-.04,h-.03),(a+.07,b,h-.03),(-a-.02,b,h-.03)],
                 [(-a-.02,-b-.04,top),(a+.07,-b-.04,h+.02),(a+.07,b,h+.02),(-a-.02,b,top)]],roof)
    else:
        k = 2*rise/l
        satteldach(q,w,l,h,rise,roof,wall,.07,.03,trim,.035)
        if stufen:
            for u in (-a,a):
                treppengiebel(q,l,h,rise,stufen,u,wall,trim)
        for side in (1,3):
            if seiten[side] > .2:
                f = Rahmen(q,0,0,0,side*pi/2)
                for u,z_ in ((-.15,.14),(.15,.14),(0.,.5)):
                    kasten(f,u*l,-a,h+z_*rise,.2*s,.36*s,trim,1)
    if k:
        platz = .86*(a+(e if style == 'walm' else a))
        for zeile_ in range(reihen):
            weite = platz*(1.-.4*zeile_ if style == 'walm' else 1.)
            n = min(max(0,dormers-zeile_),int(weite/(.62*s)))
            for i in range(n):
                breite = min(.46*s,.6*weite/n)
                for g,facing in ((q,cos(turn)),(Rahmen(q,0,0,0,pi),-cos(turn))):
                    if facing > .15:
                        gaube(g,((i+.5)/n-.5)*weite,b,h,k,.2+.36*zeile_,breite,.38*s,wall,roof,schlepp)
    if style != 'pult':
        for i in range(stacks):
            u = (.3 if i else -.34)*w*zar.uniform(.7,1.15) if style != 'giebel' else zar.choice((-.24,.24))*w
            v = zar.uniform(-.28,.28)*l
            kamin(q,u,v,h+.3*rise,top+zar.uniform(.05,.3)*s)
    return q


fluegel, hoefe = [], []     # wings still to build and yards still to plant


def zeile(name, seed, a, b, w=(.86,1.45), l=(1.15,1.5), h=(.82,1.22), *, detail=1, shop=False, start=0., stop=0.,
          styles=('first','first','first','first','giebel','walm','mansarde'), steep=.66, wings=.55, dormers=(0,1,2,2,3,4), schritt=0.):
    """Houses side by side from a to b. Their fronts are on the right-hand side of that line."""
    r, p = Random(seed), city_parts()
    L, t = hypot(b[0]-a[0],b[1]-a[1])-start-stop, atan2(b[1]-a[1],b[0]-a[0])
    linie = Rahmen(p,*a,0.,t)
    if L < .6:
        return
    breiten = [r.uniform(*w)]
    while sum(breiten) < L-.4:
        breiten.append(r.uniform(*w))
    fit, u, last = L/sum(breiten), start, (None,None)
    for k in breiten:
        k *= fit
        m, e = r.uniform(*l), r.uniform(*h)
        v = m/2+r.uniform(0.,.07)
        x, d, _ = linie.point(u+k/2,v)
        u += k
        if not plots.fits(x,d,.8*k,.8*m,t):
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in putze if q != last[0]]), r.choice([q for q in ziegel if q != last[1]])
        haus(p,x,d,0.,k-.01,m,e,max(2,round(e/.33)),*last,t,style,steep*(k if style == 'giebel' else m)*r.uniform(.9,1.12),
             shop=shop,detail=detail,dormers=r.choice(dormers) if style != 'giebel' else 0,reihen=r.choice((1,1,1,2)),stacks=r.choice((1,1,2)),
             laden=r.choice(laeden) if r.random() < .45 else None,schlepp=r.random() < .5,stufen=5 if r.random() < .07 else 0,
             trim=r.choice(('Gewände','Gewände','Putz weiß','Granit')))
        if r.random() < wings:
            n, o = r.uniform(.6,.8), r.uniform(.6,1.3)
            x, d, _ = linie.point(u-n/2-.02 if r.random() < .5 else u-k+n/2+.02,v+(m+o)/2)
            fluegel.append((x,d,n,o,t,e*r.uniform(.55,.8)))
    p.draw(name,0,0,0)


def viertel(name, seed, plan, corner=1.3, **options):
    """A block of houses around its yards. plan lists the corners anticlockwise."""
    for k,(a,b) in enumerate(zip(plan,plan[1:]+plan[:1])):
        zeile(f'{name} {k}',seed+k,a,b,**dict(options,start=corner*(k%2),stop=corner*(k%2)))
    hoefe.append(plan)


# The south side of the square, numbered from its eastern end. The fronts look at the minster.
suedzeile = (.46,-8.47), (-4.63,-1.97)
schraeg = atan2(6.5,-5.09)
p = city_parts()
linie = Rahmen(p,*suedzeile[0],0.,schraeg)


def am_platz(u, w, l, h, floors, wall, roof, style, rise=None, **options):
    x, d, _ = linie.point(u+w/2,l/2)
    plots.reserve(x,d,w,l,schraeg,fixed=True)
    return haus(p,x,d,0.,w,l,h,floors,wall,roof,schraeg,style,rise,detail=2,**options)


am_platz(0.,1.45,1.3,1.12,3,'Putz lachs','Biberschwanz alt','mansarde',.8,bays=6,trim='Putz weiß')        # Wentzingerhaus
am_platz(1.6,1.36,.95,.6,2,'Putz gelb','Biberschwanz','walm',.5,bays=5,trim='Gewände')                     # Alte Wache
am_platz(5.42,1.95,1.25,1.14,3,'Putz rosa','Biberschwanz dunkel','walm',.86,bays=7,dormers=3,trim='Gewände')   # Palais
am_platz(7.42,.84,1.2,1.05,3,'Putz ocker','Biberschwanz','first',.8,dormers=1)
p.draw('Münsterplatz Süd',0,0,0)

# The Historical Merchants' Hall, blood red, between two stepped gables.
p = city_parts()
W, T, H, F = 2.2, 1.42, 1.2, 1.36
x, d, _ = Rahmen(city_parts(),*suedzeile[0],0.,schraeg).point(3.06+W/2,T/2)
plots.reserve(x,d,W+.1,T+.1,schraeg,fixed=True)
q = haus(p,x,d,0.,W,T,H,3,'Kaufhausrot','Biberschwanz',schraeg,'first',F,bays=7,dormers=4,reihen=2,stacks=0,detail=2,trim='Putz ocker',schlepp=True)
for u in (-W/2,W/2):
    treppengiebel(q,T,H,F,8,u,'Kaufhausrot','Putz ocker',.13)
    g = Rahmen(q,u,0,0,-pi/2 if u < 0 else pi/2)
    for z,n in ((H+.12,3),(H+.5,2),(H+.86,1)):
        for i in range(n):
            kasten(g,(i-(n-1)/2)*.3,-.065,z,.13,.2,'Putz ocker',2)
    for z in (.44,.82,H):
        g.block(0,-.07,z,T,.03,.03,'Putz ocker')
    # The oriel turrets at both ends of the front, roofed with glazed tiles.
    e, v = u*1.02, -T/2-.02
    lathe(q,e,v,[(.36,.06),(.48,.2),(.52,.23),(H+.02,.23),(H+.05,.27),(H+.1,.27)],'Kaufhausrot',6,pi/6)
    for i,(z0,z1) in enumerate(((0.,.2),(.2,.4),(.4,.6),(.6,.8))):
        lathe(q,e,v,[(H+.1+z0,.26*(1-z0/.84)),(H+.1+z1,.26*(1-z1/.84))],('8f3a2c','c9a047','5f7f55','c9a047')[i],6,pi/6)
    lathe(q,e,v,[(H+.88,.02),(H+.94,.045),(H+1.,.02),(H+1.16,.008)],'Gold',6)
    for i in range(6):
        g = Rahmen(q,e,v,0.,i*pi/3)
        for z in (.58,.9):
            kasten(g,0.,-.2,z,.12,.22,'Putz ocker',1)
for i in range(4):
    arch(q,(i-1.5)*.5,-T/2-.03,0.,.4,.42,.2,'reveal')
    archivolt(q,(i-1.5)*.5,-T/2-.05,.22,.2,.2,.045,.04,'Putz ocker',8)
p.draw('Historisches Kaufhaus',0,0,0)


group('12  •  Tore')


def torturm(p, x, d, turn, w, l, h, wall='Putz creme'):
    """The shaft of a gate tower with its passage, quoins and string courses."""
    q = Rahmen(p,x,d,0.,turn)
    for s in (-1,1):
        q.block(s*.37*w,0,.45,.26*w,l,.9,wall)
    q.block(0,0,(h+.9)/2,w,l,h-.9,wall)
    for v,k in ((-l/2,-1),(l/2,1)):
        g = Rahmen(q,0,0,0,0. if k < 0 else pi)
        archivolt(g,0.,-l/2-.03,.5,.24*w,.24*w,.09,.08,'Buckelquader',10)
        g.face([(a,-l/2+.02,b) for a,b in [(-.24*w,.9),(-.24*w,.5)]+[(-.24*w*cos(pi*i/8),.5+.24*w*sin(pi*i/8)) for i in range(1,8)]+[(.24*w,.5),(.24*w,.9)]],wall)
    for i in range(round(h/.13)):
        k = .11 if i%2 else .17
        for s in (-1,1):
            for r in (-1,1):
                q.block(s*(w/2-k/2+.012),r*(l/2-.05+.012),.065+.13*i,k,.1,.11,'Buckelquader')
    for z in (1.02,h*.55,h-.04):
        q.block(0,0,z,w+.07,l+.07,.05,'Gewände')
    return q


# Martinstor stands on Kaiser-Joseph-Straße, further out than drawn here.
p = city_parts()
x, d = martin = -8.9, 12.1
q = torturm(p,x,d,radians(-74.),1.0,.92,3.7)
for k in range(4):
    out, span = ((.46,1.),(.5,.92))[k%2]
    f = Rahmen(q,0,0,0,k*pi/2)
    for z in (1.3,1.75,2.4,2.8):
        for u in (-.2,.2) if z > 2 else (0.,):
            kasten(f,u,-out,z,.12,.22,'Gewände',1)
    f.face([(.21*cos(2*pi*i/16),-out-.03,3.36+.21*sin(2*pi*i/16)) for i in range(16)],'Eisen')
    f.face([(.18*cos(2*pi*i/16),-out-.036,3.36+.18*sin(2*pi*i/16)) for i in range(16)],'Putz weiß')
    f.tube((0,-out-.045,3.36),(.1,-out-.045,3.42),.012,'Eisen',n=4)
    f.tube((0,-out-.045,3.36),(-.03,-out-.045,3.5),.012,'Eisen',n=4)
frieze(q,0,0,[(3.66,1.05,.97),(3.8,1.3,1.22),(3.9,1.3,1.22)],'Gewände')
frieze(q,0,0,[(3.88,1.34,1.26),(4.02,1.12,1.04),(5.3,.5,.06),(5.32,.48,.04)],'Biberschwanz dunkel')
for s in (-1,1):
    for r in (-1,1):
        u, v = s*.56, r*.52
        lathe(q,u,v,[(3.36,.04),(3.6,.17),(3.7,.19),(4.28,.19),(4.32,.23),(4.36,.23)],'Putz creme',10)
        lathe(q,u,v,[(4.35,.24),(4.5,.17),(5.05,.015)],'Kupfer',10)
        q.tube((u,v,5.),(u,v,5.2),.012,'Gold',n=4)
        for a in range(4):
            f = Rahmen(q,u,v,0.,a*pi/2+pi/4)
            f.face([(b,-.186,c) for b,c in ((-.035,3.86),(.035,3.86),(.035,4.12),(-.035,4.12))],'cool')
for k in (0,1,2,3):
    f = Rahmen(q,0,0,0,k*pi/2)
    gaube(f,0.,(.52,.56)[k%2],4.02,2.3,.12,.24,.22,'Putz creme','Biberschwanz dunkel')
for s in (-1,1):
    q.tube((s*.23,0,5.28),(s*.23,0,5.75),.018,'Gold',n=5)
    lathe(q,s*.23,0,[(5.4,.01),(5.46,.05),(5.52,.01)],'Gold',6)
plots.reserve(x,d,1.4,1.4,0.,fixed=True)
p.draw('Martinstor',0,0,0)

# Schwabentor turns its outer side with Saint George to the hill.
p = city_parts()
x, d = schwaben = -16.75, -26.2
q = torturm(p,x,d,radians(-19.),1.05,.86,2.75,'Putz weiß')
frieze(q,0,0,[(2.72,1.1,.9),(2.8,1.26,1.06),(2.86,1.26,1.06)],'Gewände')
frieze(q,0,0,[(2.84,1.3,1.1),(2.96,1.14,.94),(3.86,.12,.1)],'Biberschwanz')
lathe(q,0,0,[(3.7,.13),(4.,.13),(4.02,.16),(4.05,.16)],'Putz weiß',8,pi/8)
lathe(q,0,0,[(4.05,.17),(4.1,.12),(4.18,.15),(4.26,.13),(4.36,.05),(4.42,.02),(4.62,.008)],'Kupfer',8,pi/8)
for s,z in ((-1,1.3),(1,1.3),(-1,2.44),(1,2.44)):
    kasten(q,s*.3,-.43,z,.1,.2,'Gewände',1)
for k in (1,3):
    f = Rahmen(q,0,0,0,k*pi/2)
    for z in (1.3,1.86,2.4):
        kasten(f,0.,-.525,z,.11,.22,'Gewände',1)
# The painting: the saint in gold and red on his grey horse above the green dragon.
f = Rahmen(q,0,-.436,1.66)
f.face([(-.34,-.004,-.02),(.34,-.004,-.02),(.34,-.004,.72),(-.34,-.004,.72)],'Gewände')
f.face([(-.31,-.008,.01),(.31,-.008,.01),(.31,-.008,.69),(-.31,-.008,.69)],'c7b894')
for m,o in (('8f9a6a',[(-.31,.01),(.31,.01),(.31,.1),(.05,.15),(-.31,.12)]),
            ('ece6da',[(-.2,.24),(-.12,.2),(.12,.22),(.2,.32),(.27,.42),(.2,.48),(.12,.4),(-.12,.38),(-.22,.34)]),
            ('ece6da',[(-.17,.1),(-.13,.1),(-.1,.24),(-.17,.26)]),('ece6da',[(.1,.24),(.2,.12),(.23,.14),(.16,.28)]),
            ('b8322b',[(-.16,.4),(.02,.36),(.04,.56),(-.05,.6),(-.24,.52)]),('d9a441',[(-.05,.36),(.07,.36),(.06,.58),(-.04,.58)]),
            ('d9a441',[(-.03,.59),(.05,.59),(.05,.66),(-.03,.66)]),('4d7a4a',[(.0,.05),(.24,.04),(.28,.1),(.16,.14),(.02,.1)])):
    f.face([(u,-.012,w) for u,w in o],m)
f.tube((-.1,-.02,.62),(.2,-.02,.1),.01,'Holz',n=4)
plots.reserve(x,d,1.5,1.4,radians(-19.),fixed=True)
p.draw('Schwabentor',0,0,0)


group('13  •  Viertel')
# The Kornhaus with its stepped gable looks across the market from the north.
p = city_parts()
a, b = (1.57,9.28), (10.5,-2.15)
nord = atan2(b[1]-a[1],b[0]-a[0])
linie = Rahmen(p,*a,0.,nord)
x, d, _ = linie.point(6.3,.85)
q = haus(p,x,d,0.,1.7,1.7,1.35,4,'Putz creme','Biberschwanz dunkel',nord,'giebel',1.75,bays=5,detail=2,stacks=0,trim='Gewände')
treppengiebel(Rahmen(q,0,0,0,pi/2),1.7,1.35,1.75,8,-.86,'Putz creme','Gewände',.12)
for z,n in ((1.42,4),(1.85,3),(2.25,2),(2.62,1)):
    for i in range(n):
        kasten(q,(i-(n-1)/2)*.32,-.925,z,.12,.2,'Gewände',2)
for i in range(3):
    arch(q,(i-1)*.5,-.88,0.,.32,.4,.16,'honey')
plots.reserve(x,d,1.75,1.75,nord,fixed=True)
p.draw('Kornhaus',0,0,0)
for u,w,seed in ((0.,5.35,31),(7.2,7.3,32)):
    a_, b_ = linie.point(u,0.)[:2], linie.point(u+w,0.)[:2]
    zeile(f'Münsterplatz Nord {seed}',seed,a_,b_,h=(1.,1.35),detail=2,shop=True,styles=('first','first','walm','mansarde'))
zeile('Münsterplatz West',41,(-5.6,9.6),(1.1,9.7),h=(1.,1.3),detail=2,shop=True)

# Augustinermuseum: the long nave of the friars, with its ridge turret.
p = city_parts()
x, d = -13.1, -8.4
q = haus(p,x,d,0.,3.7,1.4,1.5,1,'Putz weiß','Biberschwanz dunkel',radians(86.),'first',1.5,bays=6,stacks=0,trim='Gewände')
lathe(q,1.1,0,[(2.7,.11),(3.25,.11),(3.27,.15),(3.3,.15)],'Putz weiß',6)
lathe(q,1.1,0,[(3.3,.16),(4.,.012)],'Kupfer',6)
for i in range(6):
    for s in (0,pi):
        f = Rahmen(q,0,0,0,s)
        feld(f,-1.5+.6*i,-.72,.35,.2,.95,'cool',4)
plots.reserve(x,d,3.8,1.6,radians(86.),fixed=True)
q = haus(p,-14.7,-9.9,0.,1.5,1.1,1.05,3,'Putz gelb','Biberschwanz',radians(-4.),'first',.75,stacks=1,dormers=2)
plots.reserve(-14.7,-9.9,1.55,1.15,0.,fixed=True)
p.draw('Augustinermuseum',0,0,0)

# Collegium Borromaeum and the archbishop's red offices, both east of the choir.
p = city_parts()
for x,d,w,l,h,t in ((16.4,-19.6,5.4,1.5,1.45,radians(3.)),(14.4,-16.7,4.2,1.4,1.45,radians(93.)),(18.5,-16.5,4.2,1.4,1.45,radians(93.))):
    haus(p,x,d,0.,w,l,h,4,'Putz ocker','Biberschwanz alt',t,'walm',.95,bays=round(w/.36),dormers=4,trim='Gewände')
    plots.reserve(x,d,w,l,t,fixed=True)
q = haus(p,16.6,-13.3,0.,1.9,3.,1.7,2,'Putz creme','Biberschwanz',radians(3.),'giebel',.85,bays=3,stacks=0,trim='Gewände')
lathe(q,0,-1.1,[(2.4,.2),(3.1,.2),(3.12,.25),(3.16,.25)],'Putz creme',8,pi/8)
lathe(q,0,-1.1,[(3.16,.24),(3.3,.2),(3.45,.08),(3.75,.01)],'Kupfer',8,pi/8)
plots.reserve(16.6,-13.3,2.,3.1,radians(3.),fixed=True)
p.draw('Collegium Borromaeum',0,0,0)
p = city_parts()
t = radians(12.)
for x,d,w,l,h,a,dach in ((16.2,-8.,5.,1.6,1.4,t,'first'),(14.2,-5.2,4.,1.5,1.4,t+pi/2,'first'),(18.2,-4.8,3.4,1.4,1.3,t+pi/2,'walm')):
    haus(p,x,d,0.,w,l,h,3,'Buckelquader','Biberschwanz alt',a,dach,1.15,bays=round(w/.4),dormers=3,stufen=7,trim='Sandstein hell',schlepp=True)
    plots.reserve(x,d,w,l,a,fixed=True)
q = Rahmen(p,13.5,-8.3,0.,t)
q.block(0,0,1.6,1.2,1.2,3.2,'Buckelquader')
frieze(q,0,0,[(3.1,1.25,1.25),(3.2,1.4,1.4),(3.3,1.4,1.4)],'Sandstein hell')
frieze(q,0,0,[(3.28,1.44,1.44),(3.7,1.,1.),(4.6,.05,.05)],'Kupfer')
for k in range(4):
    f = Rahmen(q,0,0,0,k*pi/2)
    for u in (-.27,0.,.27):
        rundbogen(f,u,-.6,2.55,.17,.42,'cool',b=.035,e=.04,steps=5)
    for z in (.5,1.1,1.7):
        kasten(f,0.,-.6,z,.2,.3,'Sandstein hell',1)
plots.reserve(13.5,-8.3,1.4,1.4,t,fixed=True)
p.draw('Ordinariat',0,0,0)

# Towards Kaiser-Joseph-Straße, on both sides of Schusterstraße.
niedrig = dict(h=(.52,.62),l=(.95,1.1),styles=('first','walm'),steep=.5,wings=0.,dormers=(0,1))
zeile('Schusterstraße Nord',51,(-5.05,-1.2),(-4.3,-5.3),h=(.66,.85),wings=0.)
zeile('Schusterstraße Ecke',53,(-4.2,-6.1),(-3.7,-9.),**niedrig)
zeile('Herrenstraße Süd',52,(-3.0,-9.75),(.35,-9.35),**niedrig)
viertel('Salzstraße Nord',60,[(-10.35,-9.3),(-4.15,-9.4),(-5.4,-.3),(-9.85,-.3)],shop=True)
viertel('Bertoldsbrunnen',70,[(-9.7,.5),(-5.55,.5),(-6.2,5.4),(-9.45,5.4)],h=(.9,1.25))
viertel('Kaiser-Joseph-Straße Ost',80,[(-9.35,6.2),(-6.35,6.2),(-6.95,10.6),(-9.2,10.6)],h=(.95,1.3))
zeile('Münstergasse',90,(-6.,10.9),(-5.55,3.),w=(.8,1.1),l=(.6,.8),wings=0.)
# Between Herrenstraße, Konviktstraße and the ring road.
viertel('Grünwälderstraße',100,[(-12.3,-16.3),(-9.7,-13.6),(-4.,-10.5),(-10.7,-10.1)],h=(.75,1.05))
viertel('Konviktstraße West',110,[(-12.5,-18.8),(-8.,-16.4),(.0,-14.8),(3.9,-14.7),(3.9,-10.),(-3.2,-11.5),(-9.2,-14.9)],h=(.72,1.02))
viertel('Konviktstraße Ost',120,[(-12.,-22.),(3.9,-21.4),(3.9,-16.),(.0,-16.1),(-8.,-17.8),(-12.6,-20.2)],h=(.68,.98))
viertel('Münzgasse',130,[(5.1,-14.7),(11.6,-14.7),(11.6,-9.6),(5.1,-9.9)],h=(.75,1.05))
viertel('Schoferstraße',140,[(5.1,-21.2),(11.6,-20.8),(11.6,-16.),(5.1,-16.)],h=(.75,1.05))
# North of the square.
viertel('Buttergasse',150,[(10.9,-1.6),(13.3,.07),(4.4,11.3),(1.9,9.6)],h=(.9,1.2))
viertel('Engelstraße',160,[(13.9,1.3),(13.9,11.2),(6.,11.2)],h=(.9,1.2))
viertel('Karlsplatz',170,[(15.2,-1.6),(21.,-1.2),(21.,4.6),(15.2,4.6)],h=(.95,1.3))
viertel('Merianstraße',180,[(15.2,5.6),(21.,5.6),(21.,11.3),(15.2,11.3)],h=(.95,1.3))
viertel('Leopoldring',190,[(22.4,-3.4),(29.,-1.8),(29.,4.2),(22.4,4.)],h=(1.05,1.4))
viertel('Siegesdenkmal',200,[(22.4,5.2),(29.,5.4),(29.,11.8),(22.4,11.6)],h=(1.05,1.4))
viertel('Karlskaserne',210,[(21.4,-17.6),(28.,-14.8),(28.,-5.4),(21.4,-6.4)],h=(1.05,1.4))
# West of Salzstraße: Grünwälderstraße, Gerberau and the Insel.
viertel('Grünwälder',220,[(-16.2,-5.2),(-11.45,-5.2),(-10.95,3.6),(-15.8,3.6)],shop=True)
viertel('Universitätsstraße',230,[(-15.7,4.5),(-10.9,4.5),(-10.55,10.8),(-15.2,10.8)],h=(.95,1.3))
viertel('Gerberau',240,[(-22.4,-5.2),(-17.1,-5.2),(-16.8,3.6),(-22.,3.6)])
viertel('Kaiser-Joseph-Straße West',250,[(-22.,4.5),(-16.7,4.5),(-16.2,11.2),(-21.6,11.2)],h=(.95,1.3))
viertel('Fischerau',260,[(-28.8,-5.2),(-23.4,-5.2),(-22.9,3.6),(-28.4,3.6)])
viertel('Wallstraße',270,[(-28.3,4.5),(-22.8,4.5),(-22.4,11.6),(-27.9,11.6)])
viertel('Insel',280,[(-26.6,-15.6),(-20.6,-14.6),(-20.2,-6.6),(-26.4,-6.6)],h=(.7,1.))
viertel('Oberlinden',290,[(-26.6,-24.6),(-18.4,-23.8),(-16.6,-19.4),(-20.4,-16.),(-26.6,-16.8)],h=(.75,1.05))
zeile('Salzstraße Süd',56,(-14.5,-17.5),(-12.55,-11.6),shop=True)
zeile('Kartäuserstraße',57,(-16.5,-38.),(-21.2,-42.4),h=(.72,.98),w=(1.,1.4),wings=.8)
viertel('Oberau',300,[(-31.,-37.4),(-24.2,-37.),(-20.7,-32.6),(-20.2,-29.8),(-31.,-29.2)],h=(.8,1.15))


def anbauten(name):
    """The side wings, once every street front has its place."""
    p = city_parts()
    for x,d,n,o,t,e in fluegel:
        if plots.fits(x,d,.75*n,.75*o,t):
            plots.reserve(x,d,n,o,t,fixed=True)
            haus(p,x,d,0.,n,o+.03,e,2,zar.choice(putze),zar.choice(ziegel),t,
                 zar.choice(('pult','pult','giebel')),zar.uniform(.25,.4),bays=1,stacks=0,detail=1)
    p.draw(name,0,0,0)


anbauten('Seitenflügel')


group('14  •  Die Stadt')
stadt = bd.City('Stadt', 1120, near=13.2, far=97., level=-.012, top=.4365, turn=.17, shrink=.42, cell=(6.4,5.2),
                storey=.35,pitch=.27,street=.55,haze=(.05,.5),paint=62.,start=-26.)


def bibliothek():
    """The university library: a polished crystal of dark glass and steel with folded, leaning faces."""
    b = city_parts()
    unten = [(-1.75,-.8),(-.5,-1.2),(1.1,-1.05),(1.95,-.2),(1.4,.95),(-.7,1.1),(-1.9,.35)]
    mitte = [(-1.95,-1.05),(-.3,-1.3),(1.35,-1.3),(1.85,-.1),(1.6,1.1),(-.8,1.2),(-1.7,.5)]
    oben = [(-1.35,-.75),(-.55,-.95),(1.45,-1.),(1.55,.1),(1.05,.8),(-.6,.85),(-1.45,.2)]
    glas = [bd.facade(t,.2,.24,pane=(.94,.9),frame=f,glass=g,lit=.24) for t,f,g in
            (('26313b','1b242c',('16212b','344a58')), ('323f4a','222d36',('1f2d39','4c6675')), ('1f2932','151c23',('101920','2a3d4a')))]
    z0, z1 = .75, (1.5,1.72,1.95,1.8,1.55,1.4,1.42)
    n = len(unten)
    for i in range(n):
        j = (i+1)%n
        a, c, e, f = (*unten[i],0.), (*unten[j],0.), (*mitte[j],z0+.1*(j%3)), (*mitte[i],z0+.1*(i%3))
        g, h = (*oben[j],z1[j]), (*oben[i],z1[i])
        for k,q in enumerate(((a,c,e),(a,e,f),(f,e,g),(f,g,h))):
            b.face(q,glas[(i+k)%3])
    b.face([(*q,z) for q,z in zip(oben,z1)],'5a666f')
    for i in range(3):
        b.block(-.5+.6*i,-.1+.15*i,1.72,.34,.24,.14,'8a969e')
    return b


def rathaus():
    """The town hall in Stühlinger: an oval ring clad in upright boards of larch and solar cells."""
    b = city_parts()
    k = .68
    wand = bd.facade('8a7658',.16,.22,pane=(.62,.66),frame='b08a5c',glass=('26323e','8fa4b4'),lit=.4)
    lathe(b,0,0,[(0.,1.62),(1.3,1.62)],wand,36,stretch=k,caps=False)
    lathe(b,0,0,[(1.3,1.62),(1.36,1.66),(1.36,1.),(1.2,1.)],'5b6a72',36,stretch=k,caps=False)
    b.face([(1.02*cos(2*pi*i/24),k*1.02*sin(2*pi*i/24),1.22) for i in range(24)],'7c9150')
    for i in range(54):
        a = 2*pi*i/54
        q = Rahmen(b,1.66*cos(a),k*1.66*sin(a),0.,a)
        q.block(.02,0,.77,.1,.035,1.2,('c08f5c','a87846','3a4a5e')[i%3])
    for i in range(20):
        a = 2*pi*i/20
        b.block(1.32*cos(a),k*1.32*sin(a),1.4,.2,.13,.03,'33465e')
    for i in range(5):
        b.vertical(.55*cos(1.3*i),k*.55*sin(1.3*i),1.2,1.5,.05,'5f7f4a',.16,6)
    return b


def herz_jesu():
    """The twin-towered neo-Romanesque church beyond the railway."""
    return bd.church(3.7,2,wall='sandstone',trim='stone',roof='7d4a3d',cap='slate',head='tent',slim=1.1)


for name,teil,u,oben,turn,scale,haze,flood in (
        ('Universitätsbibliothek',bibliothek(),-4.35,.4865,.3,1.42,.07,0.),
        ('Herz-Jesu-Kirche',herz_jesu(),-2.95,.4615,.7,1.,.13,.35),
        ('Rathaus im Stühlinger',rathaus(),2.3,.4635,0.,1.2,.13,.12),
        ('Sankt Martin',bd.church(2.9,1,wall='white',roof='8f4c3b',cap='96503d',head='tent'),.35,.492,.9,1.,.06,.3)):
    stadt.put(teil,*stadt.spot(u,oben),turn,name=name,haze=haze,flood=flood,scale=scale)
turm_ = bd.skyscraper(3.5,.92,.8,style='glass',crown='notch',lit=.4,podium=False)
stadt.put(turm_,*stadt.spot(-6.1,.470),.2,name='Bahnhofsturm',haze=.12)
stadt.put(bd.skyscraper(2.,.86,.7,style='ribbon',lit=.3,podium=False),*stadt.spot(6.9,.471),.4,name='Chemie-Hochhaus',haze=.12)
stadt.put(bd.skyscraper(1.5,2.8,.7,style='ribbon',lit=.5,podium=False),*stadt.spot(9.3,.4625),.25,name='Universitätsklinikum',haze=.15)
stadt.put(bd.skyscraper(1.2,.8,2.2,style='ribbon',lit=.5,podium=False),*stadt.spot(11.4,.4625),.25,name='Universitätsklinikum 2',haze=.15)
stadt.put(bd.stadium(4.6,3.6,1.,masts=4),*stadt.spot(16.4,.4515),.3,name='Europa-Park Stadion',haze=.2)
stadt.put(bd.church(3.1,2,wall='cream',cap='copper',head='helm'),*stadt.spot(-14.6,.477),.8,name='Johanneskirche',haze=.1,flood=.3)
for i,(u,oben,h,w,l,t) in enumerate(((-19.6,.4475,1.9,1.5,.5,.3),(-17.6,.446,2.1,.6,1.4,.4),(-16.,.4475,1.8,1.4,.5,.2),(-13.4,.446,1.7,1.3,.5,.5),
                                    (-11.3,.4485,1.5,1.2,.5,.15),(13.6,.449,1.3,1.2,.5,.3),(19.6,.4465,1.6,1.3,.5,.4))):
    stadt.put(bd.skyscraper(h,w,l,style='slab',lit=.36,podium=False),*stadt.spot(u,oben),t,name=f'Hochhaus {i}',haze=.24)


def quartier(x, d):
    r = stadt.rng.random()
    if d < 13.:
        return 'old' if r < .5 else 'quarter' if r < .86 else 'park'
    if d < 34.:
        return 'old' if r < .42 else 'quarter' if r < .88 else 'park'
    if d < 62.:
        return 'quarter' if r < .56 else 'villas' if r < .74 else 'estate' if r < .84 else 'park'
    return 'estate' if r < .22 else 'villas' if r < .62 else 'park' if r < .84 else 'industry'


def aussen(x, d):
    return d > 13.6 or x < -29.6 or (x > 29.8 and d > -14.)


stadt.fill(quartier,walls=('f3e3c4','ead0a6','efe6d4','ddcdb4','e6c3a8','dad6c8','d3d6bd'),roofs=('99503b','7f4232','a56148','70483b','8a5a48'),
           roof=('gable','hip','gable','mansard'),slabs=(4,5,5,6),leafy=1.05,lamps=0,glow=1.2,lit=.34,where=aussen,apron=.5)
stadt.stats()


group('15  •  Kaiserstuhl und Vogesen')
bd.air(day='9dbbe0',evening='9f9dcb',dusk='676496')
ebene = bd.plain('Breisgau',79,near=95.,far=176.,level=stadt.base(95.)-.05,top=.4232,haze=(.24,.46),paint=60.,shrink=.4,cell=(11.,6.4),woods=.17,villages=.06,fill=False)
ebene.storey, ebene.pitch = .17, .14
ebene.fill(kinds=ebene.farmland,paving='93905a',lamps=0,glow=.4,leafy=.42,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),
           crops=('93a455','d8c069','b7b055','7f9c4e','e0cb84','9aab5c'))
bd.hills('Mooswald',[(-34,.2),(-24,.3),(-17,.24),(-11,.34),(-5,.26),(1,.32),(6,.24),(11,.34),(17,.26),(24,.34),(34,.2)],
         d=101.,foot=.4372,haze=.22,seed=8,detail=.5,canopy=.1,woods=('2f4d38','5a7a45'))
bd.hills('Tuniberg',[(-40,.2),(-27,.45),(-21,.78),(-17,.98),(-13,1.02),(-9.6,.86),(-7.2,.5),(-5.4,.16),(-3,.02),(40,.0)],
         d=140.,foot=.4262,haze=.33,seed=12,detail=.6,woods=('3d5a45','8a9a58'),canopy=.05)
kaiserstuhl = bd.hills('Kaiserstuhl',[(-40,.0),(-6.4,.02),(-4.4,.3),(-2.6,.72),(-.8,1.12),(1.,1.46),(2.4,1.84),(3.6,2.06),(4.6,1.98),(5.8,1.66),(7.2,1.88),(8.2,1.74),
    (9.8,1.3),(11.4,1.36),(12.6,1.46),(14.2,1.16),(16.6,.9),(19.,.62),(21.4,.3),(24,.1),(40,.02)],
    d=152.,foot=.4258,haze=.4,seed=5,detail=.65,woods=('3c5949','7f9458'),canopy=.05)
sender = city_parts()              # the slim telecommunication tower on Totenkopf
sender.vertical(0,0,-.1,.62,.045,'b9b6b0',.03,6)
sender.vertical(0,0,.36,.44,.1,'d9d4cc',.1,8)
sender.vertical(0,0,.62,1.,.014,'c4553f',.008,4)
bd.put(sender,'Totenkopf',*kaiserstuhl.crest(3.7),haze=.4,paint=True)
bd.mountains('Vogesen',[(-40,1.2),(-31,1.5),(-26,1.7),(-23.4,2.1),(-21.4,2.34),(-19.6,2.),(-18.2,1.76),(-16.7,2.1),(-15.2,1.8),(-13.1,2.02),(-11.4,1.78),(-9.8,1.86),(-8.,1.94),
    (-6.2,1.72),(-4.2,1.62),(-2.6,1.76),(-1.3,1.86),(.2,1.6),(1.8,1.48),(2.9,1.52),(4.6,1.26),(8.,1.06),(12.,.96),(16.,.8),(21.,.72),(27.,.6),(40,.4)],
    d=196.,foot=.4236,haze=.64,sky=.18,rugged=.42,seed=3,detail=.6,rock=('7d8098','62687e'),cover=('4e6478','66788a'),treeline=1.6,canopy=0.)


group('16  •  Schlossberg')
p = city_parts()
stationen = [.012+.0247*i for i in range(41)]+[1.1+.1*i for i in range(9)]
treppe = .47                 # where the stair cuts through the terraces, as a share of the bend


def halb(r):
    """Half the width of the stair as a share of the bend."""
    return .52/(r*pi/2)


for radius,unten,krone in mauern:
    k = halb(radius)
    for teil in ([s for s in stationen if s < treppe-k]+[treppe-k],[treppe+k]+[s for s in stationen if s > treppe+k]):
        for a,b in zip(teil,teil[1:]):
            (x,d), (u,v) = kontur(radius+.02,a), kontur(radius+.02,b)
            (X,D), (U,V) = kontur(radius-.16,a), kontur(radius-.16,b)
            p.face([(x,d,unten-.12),(u,v,unten-.12),(u,v,krone+.03),(x,d,krone+.03)],'Trockenmauer')
            p.face([(x,d,krone+.03),(u,v,krone+.03),(U,V,krone+.03),(X,D,krone+.03)],'Granit')
            p.face([(X,D,krone+.03),(U,V,krone+.03),(U,V,krone-.05),(X,D,krone-.05)],'Trockenmauer')
p.draw('Trockenmauern',0,0,0)
erde = city_parts()
for r1,r0 in zip([25.]+[m[0] for m in mauern],[m[0] for m in mauern]):
    k = halb(r0)
    for teil in ([s for s in stationen if s < treppe-k]+[treppe-k],[treppe+k]+[s for s in stationen if s > treppe+k]):
        for a,b in zip(teil,teil[1:]):
            q = [(r1-.3,a),(r1-.3,b),(r0+.16,b),(r0+.16,a)]
            erde.face([(*kontur(r,s),terrasse(r)+.012) for r,s in q],'Reberde')
erde.draw('Worked earth',0,0,0)


def rebzeile(p, r, s0, s1, seed):
    """One closed hedge of vines along the contour."""
    n = max(2,round((s1-s0)*(r*pi/2 if s1 <= 1.05 else 20.)/.4))
    ringe = []
    for i in range(n+1):
        s = s0+(s1-s0)*i/n
        x, d = kontur(r,s)
        phi = min(1.,s)*pi/2
        ex, ed = -cos(phi), -sin(phi)
        t = 1.9*i+seed
        w = (.085+.025*sin(1.7*t)+.02*sin(.63*t+2.))*(.45 if i in (0,n) else 1.)
        h = (.44+.05*sin(1.1*t+.7)+.03*sin(2.9*t))*(.75 if i in (0,n) else 1.)
        z = terrasse(r)
        ringe.append([(x+ex*o*w*k,d+ed*o*w*k,z+q*h) for o,k,q in ((1.,.8,.16),(1.,1.25,.6),(0.,0.,1.),(-1.,1.25,.6),(-1.,.8,.16))])
    for a,b in zip(ringe,ringe[1:]):
        m = zar.choice(reben)
        for j in range(5):
            i = (j+1)%5
            p.face([a[j],b[j],b[i],a[i]],m)
    p.face(ringe[0],reben[0])
    p.face(ringe[-1][::-1],reben[0])
    return ringe


weinberg, pfaehle = city_parts(), city_parts()
laub = []
for r1,r0 in zip([25.]+[m[0] for m in mauern],[m[0] for m in mauern]):
    r, i = r1-.62, 0
    while r > r0+.42:
        k = halb(r)
        for s0,s1 in ((.1,treppe-1.35*k),(treppe+1.35*k,1.),(1.012,1.38)):
            if r > 18.4 and s0 < .3:
                s0 = .2                    # the inn stands on the nose of the hill
            if 18.4 < r < 21.6 and .45 < s0 < .6:
                s0 = .612                  # room for the hut
            L = (s1-s0)*(r*pi/2 if s1 <= 1. else 20.)
            if L < 1.2:
                continue
            teile = max(1,round(L/5.4))
            for j in range(teile):
                a, b = s0+(s1-s0)*(j+.02)/teile, s0+(s1-s0)*(j+.97)/teile
                laub += rebzeile(weinberg,r,a,b,7.3*i+3.1*j+r)
                for e in range(4):
                    x, d = kontur(r,a+(b-a)*(e+.02)/3.04)
                    pfaehle.vertical(x,d,terrasse(r)-.03,terrasse(r)+.52,.018,'Holz',.016,4)
        r -= .74
        i += 1
weinberg.draw('Reben',0,0,0)
pfaehle.draw('Rebpfähle',0,0,0)

# The stair to Kanonenplatz.
p = city_parts()
ex, ed = -cos(treppe*pi/2), -sin(treppe*pi/2)
quer = -ed, ex


def stufe_bei(r, z, l=.3, w=.46, m='Granit', dick=.08):
    x, d = kontur(r,treppe)
    p.add([(x+ex*u*l/2+quer[0]*v*w,d+ed*u*l/2+quer[1]*v*w,z+q) for q in (-dick,0.) for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))],
          [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)


weg = []
n = 5
for r1,(r0,unten,krone) in zip([25.2]+[m[0] for m in mauern],mauern):
    for i in range(6):                     # gentle steps over the terrace
        r = r1-.34-(r1-r0-1.6)*(i+.5)/6
        stufe_bei(r,terrasse(r)+.05,(r1-r0-1.6)/6+.05)
        weg.append((*kontur(r,treppe),terrasse(r)+.05))
    for i in range(n):                     # a steeper flight at the wall
        z = unten+.04+(krone-unten)*(i+.6)/n
        stufe_bei(r0+1.1-1.3*(i+.5)/n,z,.3,dick=.2)
    for s in (-1,1):
        x, d = kontur(r0+.55,treppe)
        c = x+quer[0]*s*.52, d+quer[1]*s*.52
        p.add([(c[0]+ex*u*.72+quer[0]*v*.06,c[1]+ed*u*.72+quer[1]*v*.06,(unten-.1 if q == 0 else (unten+.22 if u > 0 else krone+.1))) for q in (0,1) for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))],
              [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Trockenmauer')
p.draw('Weinbergtreppe',0,0,0)

# The inn on the nose of the hill: a yellow villa on a high terrace with a chestnut garden.
p = city_parts()
gz = .98
plan = [(-7.35,-32.9),(-3.6,-34.2),(-2.5,-29.6),(-6.7,-28.7)]
for k,((a,b),(c,e)) in enumerate(zip(plan,plan[1:]+plan[:1])):
    f = Rahmen(p,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a))
    L = hypot(c-a,e-b)
    f.block(0.,.1,gz/2-.11-.01*(k%2),L,.2,gz+.2,'Trockenmauer')
    f.block(0.,.08,gz+.02+.006*(k%2),L+.1,.3,.05,'Granit')
    f.block(0.,.08,gz+.27,L,.035,.03,'Eisen')
    for i in range(round(L/.12)+1):
        f.block((i*.12/L-.5)*L,.08,gz+.15,.012,.012,.24,'Eisen')
    if b < -32.:                           # the cellar arches towards the vines
        for i in range(4):
            archivolt(f,(i-1.5)*L/4.4,-.03,.42,.3,.3,.07,.05,'Granit',8)
            arch(f,(i-1.5)*L/4.4,-.006,0.,.58,.71,.29,'reveal',8)
p.face([(x,d,gz) for x,d in plan],'Kies')
p.draw('Greiffenegg • Terrasse',0,0,0)
p = city_parts()
q = haus(p,-5.75,-30.2,gz,2.1,1.25,.95,2,'Putz gelb','Biberschwanz dunkel',radians(-13.),'mansarde',.72,bays=6,detail=2,stacks=2,trim='Gewände',laden='5f7466')
f = Rahmen(q,0,0,0,0)
f.block(0,-.66,.52,.72,.12,1.04,'Putz gelb')
polygon(f,[(-.42,.98),(.42,.98),(0,1.36)],-.74,.4,'Putz gelb')
polygon(f,[(-.47,.97),(-.4,.97),(0,1.33),(0,1.41)],-.77,.06,'Gewände')
polygon(f,[(.4,.97),(.47,.97),(0,1.41),(0,1.33)],-.77,.06,'Gewände')
for u in (-.2,.2):
    kasten(f,u,-.72,.6,.13,.26,'Gewände',2)
arch(f,0,-.725,0.,.24,.42,.12,'honey')
f.block(0,-.86,.5,.86,.3,.04,'Gewände')
f.block(0,-.995,.66,.86,.03,.025,'Putz weiß')
for i in range(9):
    f.block(-.4+.1*i,-.995,.58,.022,.022,.14,'Putz weiß')
for u in (-.36,.36):
    f.vertical(u,-.97,0.,.48,.03,'Gewände',n=8)
p.draw('Greiffenegg-Schlössle',0,0,0)


def schirm(p, x, d, z, tone, r=.32, h=.5):
    lathe(p,x,d,[(z+h,r),(z+h+.03,r),(z+h+.16,.02)],tone,8)
    p.vertical(x,d,z,z+h+.05,.012,'Holz',n=4)


def tisch(p, x, d, z, turn):
    q = Rahmen(p,x,d,z,turn)
    q.block(0,0,.15,.36,.14,.02,'Holz')
    for s in (-1,1):
        q.block(0,s*.13,.085,.36,.05,.016,'Holz')
        q.block(s*.13,0,.07,.02,.12,.14,'Eisen')


p = city_parts()
for i in range(5):
    for j in range(3):
        x, d = -4.15+.5*i-.13*j, -33.35+.52*j+.13*i
        if (i,j) not in ((0,0),(4,2)) and x < -3.1+.24*j+.3:
            tisch(p,x-.3,d+.2,gz,.23)
for x,d,m in ((-6.6,-32.5,'b8372c'),(-5.6,-32.75,'Tuch'),(-6.2,-31.75,'Tuch')):
    schirm(p,x,d,gz,m)
    tisch(p,x,d,gz,.2)
p.draw('Kastaniengarten',0,0,0)

# Kanonenplatz, the lookout above the terraces.
p = city_parts()
kz = 3.28
plan = [(13.4,-28.2),(15.3,-31.2),(27.5,-31.9),(27.5,-26.1),(14.6,-26.1)]
p.face([(x,d,kz) for x,d in plan],'Kies')
for k,((a,b),(c,e)) in enumerate(zip(plan,plan[1:]+plan[:1])):
    f = Rahmen(p,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a))
    L = hypot(c-a,e-b)
    f.block(0.,.09,kz/2-.02-.01*(k%2),L,.18,kz-.04,'Trockenmauer')
    if b > -29. or a > 27.:
        f.block(0.,.1,kz+.12,L,.18,.24,'Buckelquader')
        f.block(0.,.1,kz+.25+.008*(k%2),L+.04,.24,.04,'Granit')
    else:
        f.block(0.,.08,kz+.01+.008*(k%2),L+.04,.24,.08,'Granit')
for x,d,t in ((16.4,-27.1,.1),(18.6,-27.,-.05),(21.4,-27.1,.05)):
    q = Rahmen(p,x,d,kz,t)
    q.block(0,0,.13,.5,.15,.025,'Holz')
    q.block(0,-.08,.23,.5,.02,.1,'Holz')
    for s in (-1,1):
        q.block(s*.18,0,.06,.03,.14,.12,'Eisen')
p.draw('Kanonenplatz',0,0,0)
# A hut for the tools of the vintners.
p = city_parts()
x, d = kontur(19.5,.565)
q = haus(p,x,d,terrasse(19.5)-.05,1.,.8,.6,1,'Putz weiß','Biberschwanz',radians(-35.),'giebel',.52,bays=2,stacks=1,detail=2,trim='Gewände',laden='5f7466')
u, v = kontur(19.9,.525)
tisch(p,u,v,terrasse(19.9)+.01,radians(-35.))
for i in range(3):                         # barrels under the eaves
    u, v, w = q.point(-.42+.18*i,-.52)
    lathe(p,u,v,[(w+.05,.06),(w+.13,.078),(w+.21,.06)],'Holz',8)
p.draw('Rebhäusle',0,0,0)


group('17  •  Bäume')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d8556a','edc04f','f1e3e0','a26bb0')])
twigs, wood = city_parts(), Random(1457)
linde, kastanie, robinie, buche = (0,1,2,3), (0,1,10,3), (5,1,6,7), (9,1,10,4)


def zweig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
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


def baum(x, d, z, h, spread=1., shade=linde, sprigs=17, n=8, leaf=1.):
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


def fertig():
    global twigs
    twigs.draw('Crown clusters • Zweige',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def pflanze(x, d, h, z=0., **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.42*h,.42*h):
        baum(x,d,z,h,**look)
        plots.reserve(x,d,.5*h,.5*h)


def busch(x, d, z, r, shade=linde):
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        zweig(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,shade,11,.62)
    span.finish()


# Leaves on the vines.
for i,ringe in enumerate(laub):
    a, b, c, e, g = ringe
    p_ = xyz(*c)
    span = TreeSpan(*c,crowns,twigs)
    laengs = xyz(-(a[1]-g[1]),a[0]-g[0],0.).normalized()
    quer_ = xyz(a[0]-g[0],a[1]-g[1],0.).normalized()
    for j in range(8):
        w = wood.uniform(-1.,1.)
        q = p_+laengs*wood.uniform(-.21,.21)+quer_*w*.15+up*(.03-.24*abs(w)*wood.random())
        s = wood.uniform(.07,.115)
        r = (quer_*w+up*.8+laengs*wood.uniform(-.6,.6)).normalized()
        t = r.cross(laengs).normalized()*s
        v = r.cross(t).normalized()*s
        crowns.face([q-t,q-v*.8,q+t,q+v*.8],wood.choice((2,3,3,4,10)))
    span.finish()
fertig()


def boden(x, d):
    """Ground level anywhere in the modelled part."""
    if d > -25.4 or x < -8.2:
        return 0.
    r = 25.*hypot(min(0.,x-17.)/25.,min(0.,d+29.)/25.)
    return max(0.,terrasse(r)*stufe((-25.4-d)/3.6)-.01) if r < 25. else 0.


def am_ring(x, o=0.):
    """A point o metres beyond the middle of the ring road, and its bearing there."""
    for (a,b),(c,e) in zip(ring,ring[1:]):
        if a <= x <= c:
            t = atan2(e-b,c-a)
            return x-o*sin(t), b+(e-b)*(x-a)/(c-a)+o*cos(t), t
    return x, -24., 0.


# A park at the foot of the hill. Its path leads from the gate to the stair.
fuss_ = kontur(25.3,treppe)
pfad = bogen([(-15.6,-28.4),(-13.4,-32.6),(-11.2,-38.),(-9.,-42.6),(-6.,-46.),(-3.4,-46.9),fuss_])
p = city_parts()
for i in range(30):
    x0, x1 = -12.6+2.*i, -10.6+2.*i
    if i == 0:
        x0 = -15.
    oben_a, oben_b = am_ring(max(x0,-15.))[1]-1.5, am_ring(x1)[1]-1.5
    for j in range(9):
        q = [(x0,oben_a+(-66.-oben_a)*(j+1)/9),(x1,oben_b+(-66.-oben_b)*(j+1)/9),(x1,oben_b+(-66.-oben_b)*j/9),(x0,oben_a+(-66.-oben_a)*j/9)]
        p.face([(x,d,.008) for x,d in q],'Wiese')
# West of the avenue the grass runs on to the tram line.
def am_gleis(d):
    for (x0,d0),(x1,d1) in zip(salzstrasse,salzstrasse[1:]):
        if d1 <= d <= d0:
            return x0+(x1-x0)*(d0-d)/max(1e-6,d0-d1)+.62
    return -26.


for i in range(28):
    d0, d1 = -31.4-1.25*i, -32.65-1.25*i
    l0, l1 = max(-24.,am_gleis(d0)), max(-24.,am_gleis(d1))
    p.face([(l1,d1,.008),(-15.,d1,.008),(-15.,d0,.008),(l0,d0,.008)],'Wiese')
p.draw('Continuous park',0,0,0)
p = city_parts()
streifen(p,pfad,.95,.022,'Kies')
p.draw('Parkweg',0,0,0)
# The avenue on Schlossbergring.
for i in range(34):
    x, d, _ = am_ring(-27.4+1.45*i+wood.uniform(-.2,.2),1.42 if i%3 else -1.45)
    if abs(x-schwaben[0]) > 2.4 and wood.random() < .82:
        pflanze(x,d,wood.uniform(1.15,1.65),shade=(linde,kastanie)[i%2],sprigs=14)
fertig()
# Yards and small squares.
for plan in hoefe:
    x0, x1 = min(x for x,_ in plan), max(x for x,_ in plan)
    d0, d1 = min(d for _,d in plan), max(d for _,d in plan)
    found = 0
    for _ in range(110):
        x, d, h = wood.uniform(x0,x1), wood.uniform(d0,d1), wood.uniform(.95,1.5)
        inside = all((b[0]-a[0])*(d-a[1]) > (b[1]-a[1])*(x-a[0]) for a,b in zip(plan,plan[1:]+plan[:1]))
        if inside and plots.fits(x,d,.55*h,.55*h) and found < 5:
            baum(x,d,0.,h,sprigs=11,shade=(linde,kastanie,buche)[found%3])
            plots.reserve(x,d,.5*h,.5*h)
            found += 1
fertig()
for x,d,h,shade in ((-15.6,-20.7,1.9,linde),(-17.6,-12.6,1.5,kastanie),(-19.,-11.,1.6,linde),(-18.4,-14.2,1.4,linde),(-16.6,-7.3,1.4,kastanie),
                    (-.55,-8.55,1.15,linde),(-1.6,-8.5,1.25,kastanie),(-2.5,-8.4,1.1,linde),(9.4,-5.6,1.35,linde),(8.6,-7.6,1.3,linde),
                    (12.4,-1.9,1.4,kastanie),(13.9,-.6,1.5,linde),(12.7,-11.8,1.5,buche),(12.6,-13.6,1.3,linde),(20.,-9.4,1.7,linde),(20.2,-11.6,1.6,kastanie)):
    pflanze(x,d,h,.01,shade=shade)
fertig()
# The hill: a green bank above the road, chestnuts around the inn and the lookout.
for i in range(46):
    x, d = -7.4+.46*i, wood.uniform(-28.4,-26.2)
    if x < 13. and not -7.6 < x < -2.2:
        h = wood.uniform(.5,1.25)
        if h > .85 and i%2:
            baum(x,d,boden(x,d)-.03,h,1.1,(linde,buche,robinie)[i%3],11)
        else:
            busch(x,d,boden(x,d)-.04,.55*h,(linde,buche,robinie)[i%3])
fertig()
for x,d,h in ((-3.3,-31.6,1.5),(-4.6,-32.9,1.45),(-3.6,-33.,1.35),(-2.95,-30.3,1.5)):
    baum(x,d,gz,h,1.15,kastanie,15)
for x,d,h in ((14.9,-29.6,1.9),(17.6,-30.3,2.2),(20.4,-30.1,2.3),(23.2,-30.2,2.2),(25.8,-28.4,2.4)):
    baum(x,d,kz,h,1.15,kastanie)
fertig()
for x,d,h in ((-9.3,-31.4,1.9),(-10.5,-33.4,2.2),(-8.9,-35.4,2.4),(-9.4,-37.9,2.5),(-7.4,-40.6,2.6),(-6.1,-43.4,2.3),(-12.3,-39.4,2.7),(-11.3,-43.6,3.2),(-9.3,-47.4,3.4),
              (-5.6,-50.,3.3),(-1.4,-50.6,2.9),(2.6,-53.,3.1),(-13.6,-36.6,2.3),(-9.2,-28.7,1.5),(-11.4,-29.6,1.7),(-15.6,-33.4,2.),(-15.9,-36.6,2.2),(-13.6,-29.4,1.5),(-22.8,-28.4,1.5),(-16.9,-31.2,1.6),
              (-14.7,-41.8,2.4),(-15.3,-45.9,2.9),(-13.6,-49.6,3.2),(-12.2,-54.6,3.4),(-17.3,-34.4,1.7),(-17.,-43.6,2.2)):
    if min(hypot(x-a,d-b) for a,b in pfad) > .85:
        baum(x,d,0.,h,1.08,(linde,buche,kastanie)[int(3*wood.random())],26 if h > 2.2 else 18,12 if h > 2.2 else 9,.62)
fertig()
for i in range(26):
    x, d = wood.uniform(27.5,38.), wood.uniform(-46.,-24.)
    h = wood.uniform(2.,3.6)
    if plots.fits(x,d,.5*h,.5*h):
        baum(x,d,boden(min(x,30.),d),h,1.05,(linde,buche)[i%2],13)
        plots.reserve(x,d,.55*h,.55*h)
fertig()
for x,d,r in ((-8.4,-30.2,.4),(-7.9,-31.9,.35),(-8.3,-33.6,.42),(-7.6,-36.4,.4),(-6.9,-38.6,.44),(-4.6,-44.4,.4),(-7.,-47.9,.45),(-3.,-48.4,.42),(.6,-48.6,.45),(16.2,-31.,.3),(21.9,-31.2,.34),(26.2,-31.,.36),(-2.3,-33.6,.36),(-1.7,-31.8,.4),(-1.9,-30.2,.38),(5.7,-44.9,.34)):
    busch(x,d,(kz if x > 14. else boden(x,d))-.03,r,(linde,robinie)[int(2*wood.random())])


def blumen(x, d, z, r):
    """A clump of summer flowers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    zweig(xyz(x,d,z+.06),r,.12,(1,2),6)
    for i in range(7):
        a, t = 2.4*i, r*sqrt((i+.5)/7)
        zweig(xyz(x+t*cos(a),d+t*sin(a),z+.17),.09,.05,(wood.choice((11,12,13,14)),)*2,2)
    span.finish()


for i in range(6,len(pfad),3):             # beds along the path, roses at the ends of the vines
    (x,d), (u,v) = pfad[i-1], pfad[i]
    t = atan2(v-d,u-x)
    k = .72 if i%2 else -.72
    blumen(u-k*sin(t),v+k*cos(t),.0,wood.uniform(.2,.28))
for radius,unten,_ in mauern[:6]:
    for k in (-1,1):
        x, d = kontur(radius+1.1,treppe+k*1.5*halb(radius+1.1))
        blumen(x,d,terrasse(radius+1.1),.2)
fertig()


group('18  •  Markt')
r = Random(1530)


def marktstand(p, u, v, turn, tone):
    """A stall with a striped awning over crates of fruit and flowers. u, v in metres of the minster."""
    q = Rahmen(p,*muenster(u,v),.015,achse+turn)
    q.block(0,0,.06,.32,.16,.12,'Holz')
    for i in range(4):
        q.block(-.12+.08*i,-.04+.02*(i%2),.135,.07,.11,.03,r.choice(('c8402f','e0a53a','6d8f3f','d98a45','8a3f62','e9d9a4','4f7a3d','d65f4a')))
    for s in (-1,1):
        q.vertical(s*.17,-.12,0.,.27,.008,'Eisen',n=4)
        q.vertical(s*.17,.12,0.,.33,.008,'Eisen',n=4)
    for i in range(5):
        a, b = -.19+.076*i, -.114+.076*i
        q.face([(a,-.17,.25),(b,-.17,.25),(b,.13,.35),(a,.13,.35)],tone if i%2 == 0 else 'Tuch')
        q.face([(a,-.17,.215),(b,-.17,.215),(b,-.17,.25),(a,-.17,.25)],tone if i%2 == 0 else 'Tuch')


def brunnen(p, x, d, w=.24, hoch=.52, figur='Gold'):
    """An octagonal basin around a column with a statue."""
    lathe(p,x,d,[(.0,w+.05),(.04,w+.05),(.04,w),(.17,w),(.19,w+.02),(.19,w-.03),(.13,w-.03)],'Buckelquader',8,pi/8,caps=False)
    lathe(p,x,d,[(.12,w-.02),(.155,w-.02)],'Bächle',8,pi/8)
    lathe(p,x,d,[(.0,.07),(.22,.06),(.24,.045),(hoch-.06,.035),(hoch-.04,.06),(hoch,.06)],'Sandstein hell',8)
    lathe(p,x,d,[(hoch,.03),(hoch+.1,.04),(hoch+.15,.035),(hoch+.17,.015),(hoch+.19,.026),(hoch+.22,.02),(hoch+.235,.004)],figur,6)


surface('Bächle','8fb4bd',.09,.15,('5d8791',(3.,3.,3.),.004))
toene = ('c23b2e','3f7a4d','d99a35','3f6c93','c23b2e','5c8f4e','b8452f','d0742f')
p = city_parts()
belegt = []
for v,von,bis in ((-26.,4.,96.),(-32.,-24.,98.),(-38.5,-30.,98.),(-45.,-32.,92.),(-51.,-34.,60.),
                                    (-19.5,-46.,-13.),(-5.,-50.,-29.),(6.,-50.,-29.),(26.,70.,138.),(32.,66.,138.),(38.5,60.,136.),(45.,56.,128.),(20.,122.,140.),(13.,124.,141.),(5.,126.,141.),(-3.,126.,140.)):
    u = von
    while u < bis:
        x, d = muenster(u,v)
        if r.random() < .84 and plots.fits(x,d,.42,.34,achse) and not (40. < u < 72. and v > -33. and v < 0.):
            marktstand(p,u,v,r.uniform(-.06,.06),r.choice(toene))
            belegt.append((u,v))
        u += r.uniform(4.6,6.2)
p.draw('Marktstände',0,0,0)
p = city_parts()
for u,v in ((-21.,-13.),(-23.,0.),(-21.,13.)):          # Mary between the patrons of the city
    x, d = muenster(u,v)
    lathe(p,x,d,[(0.,.12),(.08,.12),(.08,.07),(.2,.06),(.22,.04),(.95,.03),(1.,.07),(1.05,.07)],'Buckelquader',8)
    lathe(p,x,d,[(1.05,.03),(1.18,.04),(1.24,.03),(1.27,.02),(1.31,.004)],'Gold',6)
brunnen(p,*muenster(77.,-57.))
brunnen(p,*muenster(52.,56.))
brunnen(p,-14.3,-19.3,.2,.46)
brunnen(p,-17.7,-11.6,.2,.4,'Kupfer')
for x,d,m in ((-1.35,-8.95,'Tuch'),(-.75,-9.15,'b8372c'),(-2.05,-8.75,'Tuch'),(9.1,-6.6,'Tuch'),(8.5,-5.8,'b8372c'),(9.9,-4.6,'Tuch'),(-16.2,-11.6,'Tuch'),(-15.6,-12.4,'b8372c'),(-16.9,-12.9,'Tuch'),
              (-15.1,-21.3,'Tuch'),(-14.3,-20.9,'b8372c')):
    schirm(p,x,d,.015,m,.2,.27)
p.draw('Brunnen und Schirme',0,0,0)


group('19  •  Straßenbahn')


def entlang(punkte):
    """Turn a line of points into position and bearing as a function of the distance along it."""
    marken = [0.]
    for (a,b),(c,e) in zip(punkte,punkte[1:]):
        marken.append(marken[-1]+hypot(c-a,e-b))

    def ort_(s):
        for m,n,(a,b),(c,e) in zip(marken,marken[1:],punkte,punkte[1:]):
            if s <= n:
                k = (s-m)/(n-m)
                return a+(c-a)*k, b+(e-b)*k, atan2(e-b,c-a)
        return (*punkte[-1],atan2(punkte[-1][1]-punkte[-2][1],punkte[-1][0]-punkte[-2][0]))
    ort_.laenge = marken[-1]
    return ort_


def seitlich(punkte, o):
    """The same line o metres to its left."""
    a = [atan2(v-d,u-x) for (x,d),(u,v) in zip(punkte,punkte[1:])]
    out = []
    for i,(x,d) in enumerate(punkte):
        s, t = a[max(0,i-1)], a[min(i,len(a)-1)]
        k = o/cos(.5*(s-t))
        out.append((x-k*sin(.5*(s+t)),d+k*cos(.5*(s+t))))
    return out


gleise, bach = city_parts(), city_parts()
for linie_ in (salzstrasse,kajo):
    for o in (-.27,-.13,.13,.27):
        streifen(gleise,seitlich(linie_,o),.017,.031,'Eisen')
bahn = entlang(ring[8:-6])
for i in range(int(bahn.laenge/.9)):
    x, d, t = bahn(.45+.9*i)
    if abs(x-schwaben[0]) > 1.6:
        gleise.face([(x+u*cos(t)-v*sin(t),d+u*sin(t)+v*cos(t),.02) for u,v in ((-.2,-.018),(.2,-.018),(.2,.018),(-.2,.018))],'Putz weiß')
gleise.draw('Gleise',0,0,0)
for linie_,o in ((salzstrasse[:-14],.5),(schusterstrasse,-.24),(herrenstrasse[4:],.36),(konviktstrasse,.0),([(-4.45,-1.6),(-5.7,9.)],-.1)):
    streifen(bach,seitlich(linie_,o),.15,.024,'Granit')
    streifen(bach,seitlich(linie_,o),.07,.03,'Bächle')
bach.draw('Bächle',0,0,0)


def tram(p, linie_, s, o, n=5):
    """A low-floor tram in white and red, bent to follow its track."""
    bahn = entlang(seitlich(linie_,o))
    for i in range(n):
        x, d, t = bahn(s+.8*i)
        q = Rahmen(p,x,d,.03,t)
        ende = i in (0,n-1)
        q.block(0,0,.2,.76,.245,.3,'f3efe6')
        q.block(0,0,.085,.765,.25,.1,'b9352c')
        q.block(0,0,.245,.72,.252,.13,'cool')
        q.block(0,0,.37,.62,.18,.05,'Blech')
        for u in (-.24,0.,.24):
            q.block(u,0,.2,.03,.262,.28,'f3efe6')
        if ende:
            k = -1 if i == 0 else 1
            q.block(k*.42,0,.17,.12,.22,.24,'f3efe6')
            q.block(k*.45,0,.24,.075,.21,.12,'cool')
            q.block(k*.455,0,.085,.08,.225,.09,'b9352c')
            for v in (-.07,.07):
                q.block(k*.5,v,.09,.012,.035,.03,'opal')
        else:
            q.block(.4,0,.2,.06,.2,.28,'Eisen')
        if i == n//2:
            q.tube((-.1,0,.39),(.12,0,.5),.009,'Eisen',n=4)
            q.tube((.12,0,.5),(-.02,0,.6),.009,'Eisen',n=4)


p = city_parts()
tram(p,salzstrasse,5.4,-.2)
tram(p,salzstrasse,18.4,.2)
tram(p,salzstrasse,38.8,-.2)
tram(p,kajo,40.3,.2)
p.draw('Straßenbahnen',0,0,0)
p = city_parts()
bahn = entlang(seitlich(salzstrasse,-.86))
x, d, t = bahn(40.6)
q = Rahmen(p,x,d,.012,t)
q.block(0,0,.02,2.6,.42,.06,'Granit')
for u in (-.6,.6):
    q.block(u,-.12,.24,.9,.02,.36,'cool')
    for k in (-.42,.42):
        q.block(u+k,.06,.24,.02,.02,.4,'Eisen')
    q.block(u,-.02,.45,1.,.3,.025,'Blech')
    q.block(u,-.07,.13,.6,.08,.02,'Holz')
p.draw('Haltestelle Schwabentor',0,0,0)
for i,(x,o,way,tone) in enumerate(((-23.4,-.5,0,'b3473a'),(-20.2,.5,1,'e8e4da'),(-12.6,-.5,0,'3f5f7d'),(-10.2,.5,1,'d8d2c4'),(-1.2,-.5,0,'2f3b44'),(2.6,.5,1,'c98a3c'),
                                  (5.4,-.5,0,'cfd6d8'),(8.8,.5,1,'8f3f37'),(12.4,-.5,0,'e4ddca'),(20.6,.5,1,'4d6b63'),(24.8,-.5,0,'a7afb3'),(-25.6,.5,1,'d6c08c'))):
    x, d, t = am_ring(x,o)
    saloon(f'Auto {i}',x,d,.012-tyre_offset(.46),.46,t+pi*way,tone)


group('20  •  Leute und Licht')
r = Random(1805)
kleider = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
gaenge = []
for u,v in belegt:                         # shoppers between the stalls
    if r.random() < .62:
        gaenge.append((*muenster(u+r.uniform(-2.,2.),v+r.choice((-3.3,3.2))+r.uniform(-.5,.5)),.018,r.choice((1,2,2,3))))
for _ in range(38):
    x, d = muenster(r.uniform(-50.,-10.),r.uniform(-46.,8.))
    gaenge.append((x,d,.018,r.choice((1,2,2,3))))
for _ in range(26):
    x, d = muenster(r.uniform(118.,150.),r.uniform(-30.,30.))
    gaenge.append((x,d,.018,r.choice((1,2,2,3))))
for weg_,anzahl,breite in ((salzstrasse[4:40],42,.42),(herrenstrasse[6:],10,.24),(schusterstrasse,6,.2),(konviktstrasse,3,.2)):
    bahn = entlang(weg_)
    for _ in range(anzahl):
        x, d, t = bahn(r.uniform(0.,bahn.laenge))
        o = r.choice((-1,1))*r.uniform(.5,1.)*breite
        gaenge.append((x-o*sin(t),d+o*cos(t),.02,r.choice((1,2,2,3))))
gaenge += [(r.uniform(-19.6,-15.4),r.uniform(-14.4,-8.6),.01,r.choice((1,2,2,3))) for _ in range(24)]
gaenge += [(r.uniform(-15.8,-13.6),r.uniform(-22.,-19.),.01,r.choice((1,2,2))) for _ in range(9)]
gaenge += [(*pfad[i],.03,n) for i,n in ((3,2),(8,2),(14,3),(19,1),(23,2),(29,2),(33,2))]
gaenge += [(r.uniform(11.9,13.3),r.uniform(-15.,-1.),.01,r.choice((1,2,2))) for _ in range(12)]
strollers('Freiburger',9,gaenge,kleider,.2)
oben_ = [(x+r.uniform(-.2,.2),d+r.uniform(-.12,.12),kz,n) for x,d,n in ((15.3,-26.7,2),(17.4,-26.6,3),(19.8,-26.6,2),(20.6,-28.1,2),(16.4,-28.4,2),(22.6,-26.8,3),(18.6,-28.9,2),(24.,-27.6,2))]
oben_ += [(x,d,gz,n) for x,d,n in ((-4.4,-30.9,2),(-5.4,-31.9,2),(-3.5,-32.2,2),(-6.9,-31.2,1))]
strollers('Aussicht',10,oben_,kleider,.27)
strollers('Weinbergtreppe • Leute',11,[(x,d,z,r.choice((1,2,2))) for x,d,z in weg[4::7]],kleider,.27)
strollers('Winzer',12,[(*kontur(q,s),terrasse(q)+.01,n) for q,s,n in ((20.3,.62,2),(17.1,.33,1),(13.6,.7,2),(10.4,.36,1),(23.6,.8,2),(16.9,.9,1))],kleider,.27)


def laterne(p, x, d, z, h=.46):
    p.vertical(x,d,z,z+h,.014,'Eisen',.009,6)
    p.vertical(x,d,z,z+.05,.03,'Eisen',.018,6)
    lathe(p,x,d,[(z+h,.018),(z+h+.07,.036),(z+h+.085,.036)],'Laternenglas',6)
    lathe(p,x,d,[(z+h+.085,.045),(z+h+.12,.006)],'Eisen',6)


p, lichter = city_parts(), []
pfosten = [(*muenster(u,v),.015,1.) for u,v in ((-32.,-50.),(-34.,-26.),(-14.,-38.),(8.,-42.),(34.,-31.),(84.,-36.),(104.,-30.),(122.,-34.),(131.,-10.),(126.,22.),(108.,34.),(84.,34.),(146.,4.),(140.,34.))]
bahn = entlang(salzstrasse)
for i in range(11):
    x, d, t = bahn(1.6+3.7*i)
    o = .62 if i%2 else -.62
    pfosten.append((x-o*sin(t),d+o*cos(t),.02,1.05))
for x,o in ((-24.5,1.3),(-20.6,-1.3),(-13.2,1.3),(-9.2,-1.3),(-5.,1.3),(-.8,-1.3),(3.6,1.3),(8.,-1.3),(12.4,1.3),(18.6,1.3),(23.4,1.3)):
    x, d, _ = am_ring(x,o)
    pfosten.append((x,d,.01,1.2))
pfosten += [(x,d,.01,1.) for x,d in ((-17.2,-9.4),(-19.2,-13.),(4.5,-12.4),(4.5,-17.8),(12.3,-11.),(12.4,-16.8),(12.6,-5.6),(20.7,-8.),(21.8,-1.),(-8.6,-17.2),(-1.,-15.4))]
for i in range(3,len(weg),9):
    x, d, z = weg[i]
    pfosten.append((x+quer[0]*.62,d+quer[1]*.62,z-.04,.8))
pfosten += [(pfad[i][0]+.6,pfad[i][1]+.3,.01,1.) for i in (4,12,20,28)]
pfosten += [(x,d,kz,1.) for x,d in ((14.6,-27.4),(18.9,-28.),(22.6,-27.6))]+[(x,d,gz,.8) for x,d in ((-6.85,-32.2),(-4.6,-33.2),(-3.2,-30.9))]
for x,d,z,watt in pfosten:
    laterne(p,x,d,z)
    lichter.append((x,d,z+.8,watt))
for name,x,d,z,h,farben in (('Baden',-2.75,-29.9,gz,1.75,('e8bd3f','b3322b','e8bd3f')),('Freiburg',14.35,-28.3,kz,1.7,('f4efe6','b3322b')),
                            ('Baden 2',13.5,-8.3,4.4,1.05,('e8bd3f','b3322b','e8bd3f'))):
    p.vertical(x,d,z,z+h,.018,'Putz weiß',.01,6)
    tricolour('Fahne '+name,x+.015,d,z+h-.03,.62,farben,-.25)
p.draw('Laternen',0,0,0)
for x,d,z,watt in lichter:
    lamp('Laterne',xyz(x,d,z),30.*watt,.08,'ffc47c')
for u,v,w,(a,b,e),watt in ((-24.,-30.,3.,(0.,0.,26.),105.),(26.,-44.,3.,(28.,-10.,16.),120.),(78.,-46.,3.,(80.,-10.,18.),120.),(132.,-22.,3.,(104.,0.,18.),110.),(136.,22.,3.,(104.,4.,16.),70.),
                          (14.,-14.,38.,(0.,0.,56.),34.),(16.,12.,38.,(0.,0.,58.),22.),(-13.,-13.,38.,(0.,0.,60.),30.)):
    x, d = muenster(u,v)
    X, D = muenster(a,b)
    lamp('Münster • Strahler',xyz(x,d,w*masse),watt,.3,'ffd3a0',xyz(X,D,e*masse))
x, d = muenster(0.,0.)
lamp('Münster • Glockenstube',xyz(x,d,54.*masse),16.,.2,'ffb765')
lamp('Münster • Helm',xyz(x,d,74.*masse),20.,.2,'ffbe72')
lamp('Münster • Helmspitze',xyz(x,d,90.*masse),7.,.1,'ffbe72')
for (x,d,z),(X,D,Z),watt in (((-10.4,9.6,2.2),(martin[0],martin[1],3.4),26.),((-7.4,9.4,2.2),(martin[0],martin[1],3.8),26.),
                             ((-16.4,-28.6,.2),(schwaben[0],schwaben[1],1.9),30.),((-3.,-7.9,.3),(-2.,-6.4,1.4),20.),((.1,-7.4,1.3),(-1.4,-6.3,1.8),14.)):
    lamp('Strahler',xyz(x,d,z),watt,.2,'ffd3a0',xyz(X,D,Z))
