"""Lübeck. The Holstentor between the Stadtgraben and the Trave, before the old town on its island.

The camera looks east at 82 degrees from above the Puppenbrücke, at the field side of the gate. St Mary's then stands
to the left of it and St Peter's to the right, St James's and St Giles's further out. The panorama is squeezed: St Mary's
and St Peter's stand nearer to the gate than their bearings of 61 and 102 degrees ask for, the cathedral is moved in by some
20 degrees. The Trave bends away to the left, where Travemünde and the Baltic, 17 km off in reality, close the view.
The sun stands low between the two cones, a little left of the middle, so the evening light comes from the left.
"""
from bisect import bisect
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 15., 215., 4.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, color, foliage

plots, wahl, lens = Plots(), Random(1478), bd.Lens()
DREH = -.1          # the gate turns its front a little to the left, towards the evening sun
WASSER = -.74

for name,tone,shade in (
        ('Putz weiß','f3ede0','d9d0bf'), ('Putz creme','ecdcb9','cdb68d'), ('Putz ocker','dcb679','b18d56'), ('Putz grau','d2cec4','aaa598'),
        ('Putz rosa','ddac98','b7846f'), ('Sandstein','d9cbb0','b4a283'), ('Granit','a29d97','7d7873'),
        ('Pflaster','8e867d','6c645c'), ('Asphalt','6b6a6c','565558'), ('Gehweg','b8ae9f','95897b'), ('Kies','cdbd9c','a99877'),
        ('Rasen','7d9a4c','577234'), ('Beton','d8d5cd','b7b3aa')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Backstein','a8573f','783a2a'), ('Backstein dunkel','8a4433','5d2c21'), ('Backstein hell','bd7257','924e39'),
                        ('Backstein alt','99604a','6d4232'), ('Torziegel','ad5c45','7c3d2d')):
    city_bond(surface(name,tone,.76,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Kaimauer','9d9488','726a60'), ('Feldstein','a7a098','7b746c')):
    city_bond(surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.015)),True)
for name,tone,shade in (('Pfannen','b8593c','823b28'), ('Pfannen dunkel','964735','683024'), ('Pfannen hell','c9734f','9a5036'),
                        ('Pfannen alt','a0654d','714432')):
    city_pantiles(name,tone,shade)
for name,tone,shade in (('Schiefer','4d5563','2f3641'), ('Schiefer hell','6c7583','4b535f')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=.12)
surface('Glasur','35302f',.34,.1,('211d1d',(3.,3.,3.),.008))
surface('Terrakotta','bd8360',.66,texture=('85523a',(5.,5.,5.),.012))
surface('Kupfer','86b59c',.52,.2,('578a75',(3.1,3.3,1.4),.012))
surface('Gold','f0bd55',.3,.7)
surface('Gusseisen','2f3634',.45,.4)
surface('Eisenguss','59605c',.5,.35,('3a403d',(4.,4.,4.),.008))
surface('Eiche','6f4b34',.6,texture=('47301f',(4.,4.,.6),.012))
surface('Hecke','4f7239',.85,texture=('2f4a26',(7.,7.,7.),.03))
surface('Leinen','f7f0df',.75)
surface('Lohe','b4603c',.75,texture=('8a4128',(3.,3.,3.),.01))


def glasurstreifen(name, period, share, tone):
    """Run a course of dark glazed brick through a wall at every period, as on the Holstentor."""
    nt = material(name).node_tree
    add, link = nt.nodes.new, nt.links.new
    def maths(op, a, b=0.):
        n = add('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    split = add('ShaderNodeSeparateXYZ')
    link(add('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    dark = maths('LESS_THAN',maths('FRACT',maths('DIVIDE',split.outputs[2],period)),share)
    bs, mix = nt.nodes['Principled BSDF'], add('ShaderNodeMixRGB')
    link(dark,mix.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(tone)
    link(mix.outputs[0],bs.inputs['Base Color'])


glasurstreifen('Torziegel',.23,.27,'4d3831')
dächer = ('Pfannen','Pfannen dunkel','Pfannen hell','Pfannen','Pfannen alt')
wände = ('Backstein','Putz weiß','Backstein dunkel','Putz creme','Backstein hell','Putz ocker','Backstein','Putz grau','Backstein alt','Putz rosa')
scheiben = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool')
nischen = ('smoke','cool','smoke','curtain','cool','honey','smoke','reveal','cool')     # the gate is a museum, few of its windows are lit


class Lot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over towards +u."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=0.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale
        self.lc, self.ls = cos(lean), sin(lean)

    def local(self, u, v, w=0.):
        x, d, z = self.at
        u, w = u*self.lc+w*self.ls, w*self.lc-u*self.ls
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.local(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Lot) else p

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)


def fläche(q, pts, m, blick=(0.,-1.,.3)):
    """A flat face that looks towards the direction blick, whichever way its outline runs."""
    a, b, c = pts[0], pts[1], pts[2]
    u, v = [b[i]-a[i] for i in range(3)], [c[i]-b[i] for i in range(3)]
    n = u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]
    q.face(pts if sum(i*j for i,j in zip(n,blick)) >= 0 else pts[::-1],m)


def kurve(points, step):
    """Points at an even step along a smooth line through the given ones. Every value is interpolated."""
    out = []
    for i in range(len(points)-1):
        a, b, c, e = points[max(0,i-1)], points[i], points[i+1], points[min(len(points)-1,i+2)]
        n = max(1,round(hypot(c[0]-b[0],c[1]-b[1])/step))
        for k in range(n):
            t = k/n
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


def quer(way):
    """The unit normal to the left of a line at each of its points."""
    n = []
    for i in range(len(way)):
        a, b = way[max(0,i-1)], way[min(len(way)-1,i+1)]
        k = hypot(b[0]-a[0],b[1]-a[1])
        n.append((-(b[1]-a[1])/k,(b[0]-a[0])/k))
    return n


class Weg:
    """A smooth line through (x, d) points. at(s, o) is s metres along it and o metres to its left."""
    def __init__(self, points, step=.6):
        self.p = [q[:2] for q in kurve(points,step)]
        self.n, self.s = quer(self.p), [0.]
        for (x,d),(X,D) in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(X-x,D-d))
        self.lang = self.s[-1]

    def at(self, s, o=0.):
        i = min(len(self.p)-2,max(0,bisect(self.s,s)-1))
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        (x,d), (X,D), (u,v), (U,V) = self.p[i], self.p[i+1], self.n[i], self.n[i+1]
        return x+(X-x)*t+(u+(U-u)*t)*o, d+(D-d)*t+(v+(V-v)*t)*o, atan2(D-d,X-x)


def tor_at(u, v):
    """From the axes of the gate (u across, v towards the town) to camera metres."""
    return cos(DREH)*u-sin(DREH)*v, sin(DREH)*u+cos(DREH)*v


def tor_weg(*points):
    return Weg([tor_at(*q) for q in points])


def band(p, way, a, b, z, m, höhe=None):
    """A strip between two offsets from a line. Offsets count to its left, heights follow höhe(x, d)."""
    n = quer(way)
    def at(i, o):
        x, d = way[i][0]+n[i][0]*o, way[i][1]+n[i][1]*o
        return x, d, z+(höhe(x,d) if höhe else 0.)
    for i in range(len(way)-1):
        fläche(p,[at(i,a),at(i+1,a),at(i+1,b),at(i,b)],m,(0,0,1))


# --- The ground: moat, square and river -----------------------------------------------------

def graben(x):
    """Middle of the Stadtgraben, which still follows the bastions."""
    return -27.6-.045*x+1.5*sin(.13*x+.9)


def weite(x):
    return 4.3+.5*sin(.21*x)


def soft(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def boden(x, d):
    return -1.2*soft((weite(x)+1.9-abs(d-graben(x)))/2.1)


stadt = bd.City('Altstadt',1143,near=26.,far=97.,top=.413,level=-.03,turn=.12,shrink=.42,start=21.,cell=(8.6,7.),storey=.52,pitch=.36,
                street=.46,haze=(.02,.36),paint=62.)
stadt.hill(4.,53.,22.,1.05,13.)


def höhe(d):
    """Height of the quays along the Trave. They sink with the town that recedes behind them."""
    return stadt.base(d)+.03


def wasser(d):
    """Level of the Trave. It follows the quays down."""
    return höhe(d)+WASSER*stadt.size(d)


lauf = kurve([(46.,16.6,4.3),(34.,17.,4.3),(22.,17.5,4.5),(10.,18.2,4.8),(0.,19.,5.2),(-8.,20.,5.9),(-15.2,22.2,6.2),(-21.,27.4,5.7),
              (-25.,35.,4.9),(-27.2,45.,4.4),(-27.8,54.,4.2),(-27.4,61.,4.4)],.9)
norm = quer(lauf)       # points towards the viewer on the first stretch, so the town has negative offsets


def ufer(i, seite, o=0.):
    """A point o metres inland from the quay. seite is 1 on the side of the gate and -1 on that of the town."""
    x, d, w = lauf[i]
    return x+norm[i][0]*seite*(w+o), d+norm[i][1]*seite*(w+o)


def kai(p, seite, a, b, z0, z1, m, ab=0.):
    """A strip along a quay between two distances inland, at the height z0 to z1 above the ground there."""
    for i in range(len(lauf)-1):
        if lauf[i][1] < ab:
            continue
        e = []
        for j,o,z in ((i,a,z0),(i+1,a,z0),(i+1,b,z1),(i,b,z1)):
            x, d = ufer(j,seite,o)
            e.append((x,d,höhe(d)+z*stadt.size(d)))
        fläche(p,e,m,(0,0,1) if a != b else (-seite*norm[i][0],-seite*norm[i][1],0.))


group('09  •  Trave und Stadtgraben')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .09
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24505c'), color('5f98a4')


def welle(x, d):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return .011*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.003*sin(2.3*x-6.2*d)


def trave(i, j):
    x, d, w = lauf[i]
    o = (w+.3)*(1-j/15)
    x, d = x+norm[i][0]*o, d+norm[i][1]*o
    return xyz(x,d,wasser(d)+welle(x,d))


def gracht(i, j):
    x = -44.+.55*i
    d = graben(x)+(weite(x)+1.1)*(j/11-1)
    return xyz(x,d,WASSER-.06+welle(x,d))


reihen = [-74.,-68.,-62.,-56.,-50.,-45.,-41.,*(-38.+.55*i for i in range(37)),-16.,-13.,-10.,-7.,-4.,-1.,2.,5.,8.,11.,13.2]


def wiese(i, j):
    x, d = -44.+1.1*i, reihen[j]
    return xyz(x,d,boden(x,d)-.02)


grid_mesh('Trave',len(lauf)-1,30,trave,'Fjord')
grid_mesh('Stadtgraben',160,22,gracht,'Fjord')
grid_mesh('Continuous park',80,len(reihen)-1,wiese,'Rasen')
p = city_parts()
kai(p,1,3.6,16.,-.03,-.03,'Rasen',21.)
p.draw('Continuous park • Wallhalbinsel',0,0,0)
p = city_parts()
kai(p,1,0.,.4,0.,0.,'Granit')
kai(p,-1,0.,.4,0.,0.,'Granit')
p.draw('Quay coping',0,0,0)
p = city_parts()
kai(p,1,.4,3.6,0.,0.,'Pflaster')
kai(p,-1,.4,3.8,0.,0.,'Pflaster')
kai(p,-1,3.8,8.,0.,-.07,'Pflaster')       # runs on below the first houses
p.draw('Road bed',0,0,0)
p = city_parts()
kai(p,1,0.,0.,WASSER-.5,0.,'Kaimauer')
kai(p,-1,0.,0.,WASSER-.5,0.,'Kaimauer')
p.draw('Kaimauern',0,0,0)


group('10  •  Holstentor')
R = 2.08


def nische(f, y, u, z, w, h, licht=None, rand='Glasur', lanzetten=1):
    """An arched window in a wall at v = y, framed with glazed brick."""
    arch(f,u,y-.012,z-.06,w+.14,h+.13,(w+.14)*.42,rand,6)
    if lanzetten == 1:
        arch(f,u,y-.024,z,w,h,w*.42,licht or wahl.choice(nischen),6)
    else:
        for s in (-1,1):
            arch(f,u+s*w*.26,y-.024,z,w*.4,h-.05,w*.18,licht or wahl.choice(nischen),5)
    f.block(u,y-.03,z-.05,w+.2,.06,.05,'8d5740')


def fries(f, y, u0, u1, z, h=.32, n=None):
    """The terracotta frieze: square tiles with lilies and coats of arms between two cords of glazed brick."""
    n = n or max(1,round((u1-u0)/.27))
    f.block((u0+u1)/2,y-.02,z+h/2,u1-u0,.06,h,'8d5740')
    for k in (0.,h):
        f.block((u0+u1)/2,y-.045,z+k,u1-u0,.07,.045,'Glasur')
    for i in range(n):
        u, a, m = u0+(i+.5)*(u1-u0)/n, .8*h, z+h/2
        f.block(u,y-.054,m,a,.012,a,'Terrakotta')
        if (i+wahl.randrange(2))%2:
            f.face([(u-.36*a,y-.064,m),(u,y-.064,m-.36*a),(u+.36*a,y-.064,m),(u,y-.064,m+.36*a)],'74402f')
        else:
            for w,b,o,t in ((.2,.72,0.,.006),(.62,.2,-.06,.01)):
                f.block(u,y-.059-t/2,m+o*a,w*a,t,b*a,'74402f')


def turm(g, u, sink, lean):
    """One of the two round towers. Both have sunk into the marsh, the southern one further."""
    t = Lot(g,u,0.,-sink,0.,1.,lean)
    lathe(t,0,0,[(-.3,R+.09),(.36,R+.09),(.42,R+.03),(.42,R),(6.78,R-.03),(6.78,R+.03),(6.88,R+.05),(6.88,R+.12),(7.02,R+.14)],'Torziegel',48)
    lathe(t,0,0,[(-.3,R+.1),(.3,R+.1),(.36,R+.05)],'Feldstein',48)
    n = 40
    for i in range(n):
        a = tau*i/n
        f = Lot(t,0,0,0,a)
        k = 2*(R+.01)*sin(pi/n)+.012
        for z in (2.5,4.3):
            fries(f,-R,-k/2,k/2,z,n=1)
        f.block(0,-R-.04,5.82,k,.06,.05,'Glasur')
        f.block(0,-R-.06,6.92,.16,.12,.1,'Glasur')
    for i in range(12):
        nische(Lot(t,0,0,0,tau*i/12+.06),-R,0,3.1,.3,.86)
        nische(Lot(t,0,0,0,tau*i/12-.2),-R,0,4.86,.24,.66)
    for i in range(22):
        nische(Lot(t,0,0,0,tau*i/22),-R+.02,0,6.02,.36,.6,lanzetten=2)
    for a in (-.95,-.25,.45,1.1):
        f = Lot(t,0,0,0,a)
        arch(f,0,-R-.012,1.02,.52,.52,.2,'Glasur',6)
        arch(f,0,-R-.024,1.08,.34,.36,.13,'reveal',6)
    # The cone, with a slight sweep at the eaves, and its gilded vane.
    lathe(t,0,0,[(6.98,R+.3),(7.04,R+.3),(7.26,R+.02),(8.4,1.52),(11.55,.05)],'Schiefer',40)
    lathe(t,0,0,[(11.4,.09),(11.6,.05)],'Schiefer hell',8)
    lathe(t,0,0,[(11.55,.03),(11.62,.1),(11.72,.1),(11.8,.03)],'Gold',8)
    t.vertical(0,0,11.75,12.3,.018,'Gusseisen',n=5)
    t.face([(0.,0.,12.02),(.36,0.,12.06),(.36,0.,12.2),(0.,0.,12.24)],'Gold')
    t.face([(0.,.004,12.24),(.36,.004,12.2),(.36,.004,12.06),(0.,.004,12.02)],'Gold')


def durchgang(q, b, y0, y1, z1, r, spring, m):
    """A wall with an open, vaulted passage from y0 to y1."""
    n = 14
    bogen = [(r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]
    for y,blick in ((y0,(0,-1,0)),(y1,(0,1,0))):
        for s in (-1,1):
            fläche(q,[(s*r,y,-.2),(s*b,y,-.2),(s*b,y,z1),(s*r,y,z1),(s*r,y,spring)],m,blick)
        for (u,w),(U,W) in zip(bogen,bogen[1:]):
            fläche(q,[(u,y,w),(U,y,W),(U,y,z1),(u,y,z1)],m,blick)
    for s in (-1,1):
        fläche(q,[(s*r,y0,-.2),(s*r,y1,-.2),(s*r,y1,spring),(s*r,y0,spring)],'Backstein dunkel',(-s,0,0))
    for (u,w),(U,W) in zip(bogen,bogen[1:]):
        fläche(q,[(u,y0,w),(u,y1,w),(U,y1,W),(U,y0,W)],'Backstein dunkel',(-u,0,-1))


def mittelbau(g):
    """The gate itself: the passage, two storeys of windows and the stepped gable with its three turrets."""
    y, b = -.9, 2.1
    m = 'Torziegel'
    durchgang(g,b,y,1.95,2.5,.92,1.,m)
    for k,(r,t) in enumerate(((.92,'Glasur'),(1.03,m),(1.14,'Glasur'),(1.25,'Torziegel'))):
        archivolt(g,0,y-.05-.03*k,1.,r,r,.11,.06+.03*k,t,14)
        for s in (-1,1):
            g.block(s*(r+.055),y-.02-.015*k,.4,.11,.06+.03*k,1.2,t)
    g.block(0,(y+1.95)/2,4.7,2*b,1.95-y,4.4,m)
    fries(g,y,-b,b,2.5,n=16)
    fries(g,y,-b,b,4.3,n=16)
    # Concordia domi foris pax, in gold letters.
    g.block(0,y-.02,2.98,3.5,.05,.2,'Glasur')
    for i,k in enumerate('CONCORDIA DOMI FORIS PAX'):
        if k != ' ':
            g.block(-1.62+.141*i,y-.05,2.98,.075,.02,.12,'Gold')
    for i in range(4):
        u = -1.42+.947*i
        nische(g,y,u,3.24,.5,.88,lanzetten=2)
        nische(g,y,u,4.84,.5,1.,lanzetten=2)
        nische(g,y,u,6.1,.4,.52)
    g.block(0,y-.03,5.98,2*b,.08,.05,'Glasur')
    g.block(0,y-.04,6.86,2*b,.1,.08,'Glasur')
    stufen = ((2.,6.9,7.5),(1.5,7.5,8.12),(.98,8.12,8.74),(.5,8.74,9.3))
    rechts = [(a,z) for a,z0,z1 in stufen for z in (z0,z1)]
    for v,d in ((y,.26),(1.69,.26)):
        polygon(g,[(-u,z) for u,z in rechts[:1]]+rechts+[(-u,z) for u,z in rechts[:0:-1]],v,d,m)
        for a,z0,z1 in stufen:
            n = next((c for c,_,_ in stufen if c < a),0.)
            for s in (-1,1):
                g.block(s*(a+n)/2,v+d/2,z1+.02,a-n+.06,d+.08,.06,'Glasur')
    for u,z,h in ((0.,7.16,1.7),(-.62,7.16,1.2),(.62,7.16,1.2),(-1.2,7.16,.7),(1.2,7.16,.7)):
        nische(g,y,u,z,.34,h,'smoke' if h < 1.5 else 'curtain')
    for u,z,h in ((0.,9.2,1.),(-1.24,8.06,.8),(1.24,8.06,.8)):
        t = Lot(g,u,y+.14,0.)
        lathe(t,0,0,[(z-.7,.17),(z+.42*h,.17),(z+.44*h,.23),(z+.5*h,.23)],m,8,pi/8)
        for i in range(8):
            f = Lot(t,0,0,0,i*pi/4)
            arch(f,0,-.166,z+.04,.075,.3*h,.03,'reveal',4)
        lathe(t,0,0,[(z+.5*h,.25),(z+1.35*h,.012)],'Schiefer',8,pi/8)
        lathe(t,0,0,[(z+1.3*h,.012),(z+1.36*h,.045),(z+1.42*h,.01)],'Gold',6)
    # The saddle roof behind the gable runs between the cones.
    for s in (-1,1):
        fläche(g,[(s*2.1,y+.2,6.9),(s*2.1,1.72,6.9),(0.,1.72,9.1),(0.,y+.2,9.1)],'Schiefer',(s,0,1))


p = city_parts()
g = Lot(p,0.,0.,0.,DREH)
turm(g,-3.92,.03,.02)
turm(g,3.92,.12,-.036)
mittelbau(g)
for s in (-1,1):
    g.block(s*3.95,.98,3.4,4.1,1.94,7.,'Torziegel')
p.draw('Holstentor',0,0,0)
plots.reserve(*tor_at(0.,0.),12.8,5.,DREH,fixed=True)


group('11  •  Salzspeicher')
def zadel(q, w, l, h, rise, dach, wand=None, over=.06, quer=False):
    """A saddle roof over a body of w x l. The ridge runs along v, or across it."""
    r = Lot(q,0.,0.,h,pi/2) if quer else Lot(q,0.,0.,h)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        fläche(r,[(t*(a+over),-b,-k*over),(t*(a+over),b,-k*over),(0,b,rise),(0,-b,rise)],dach,(t,0,1))
        if wand:
            fläche(r,[(-a,t*b,0),(a,t*b,0),(0,t*b,rise)],wand,(0,t,0))


def treppe(q, w, z, rise, n, y, dick, wand, deckel, over=.07, u0=0.):
    """A crow-stepped gable on a wall of width w."""
    a, s = w/2, w/2/n
    rechts = [(a-s*k,z+rise*(k+t)/n+(over if t else over*(k > 0))) for k in range(n) for t in (0,1)]
    polygon(q,[(u0+u,h) for u,h in ((-a,z),*rechts,*((-u,h) for u,h in rechts[:0:-1]))],y,dick,wand)
    for k in range(n):
        for t in (-1,1) if k < n-1 else (0,):
            q.block(u0+t*(a-s*(k+.5)),y+dick/2,z+rise*(k+1)/n+over+.02,(s if t else 2*s)+.05,dick+.07,.05,deckel)


def schweif(q, w, z, rise, y, dick, wand, deckel):
    """A curved gable of the seventeenth century, with volutes and a small pediment."""
    a, r = w/2, []
    for k,(unten,oben) in enumerate(((1.,.7),(.7,.4))):
        z0, z1 = z+rise*(.06+.4*k), z+rise*(.42+.4*k)
        r += [(a*unten,z0-.06*rise),(a*unten,z0)]+[(a*(oben+(unten-oben)*(1-sin(t))),z0+(z1-z0)*(1-cos(t))) for t in (.3,.7,1.1,1.45)]
    r += [(.4*a,z+.9*rise),(.46*a,z+.92*rise),(0.,z+1.08*rise)]
    polygon(q,[(-a,z),(a,z),*r[1:],*((-u,h) for u,h in r[-2:0:-1])],y,dick,wand)
    for u,h,t in ((0.,.46,1.44),(0.,.88,.92)):
        q.block(u,y+dick/2,z+h*rise,t*a,dick+.08,.05,deckel)
    for s in (-1,1):
        for u,h in ((.86,.13),(.55,.55)):
            lathe(q,s*u*a,y+dick/2,[(z+h*rise,.05),(z+h*rise+.1,.07),(z+h*rise+.24,.012)],deckel,6)


def speicher(q, w, h, rise, n, m, dunkel, dach, geschwungen):
    """A salt warehouse: brick strips with hatches between them, the loading doors in the middle, tall gables at both ends."""
    l, y = 6.4, -3.2
    q.block(0,0,h/2-.2,w,l,h+.4,m)
    zadel(q,w,l-.3,h,rise,dach)
    for v in (y,-y-.2):
        if geschwungen:
            schweif(q,w,h,rise,v,.2,m,'Sandstein')
        else:
            treppe(q,w,h,rise,n,v,.2,m,'Granit')
    q.block(0,y-.02,.12,w+.03,.06,.24,'Feldstein')
    lagen = 5
    stock = h/lagen
    for j in range(lagen+4):
        z = .1+j*stock
        halb = w/2-.16 if z < h-.3 else (w/2)*(1-(z+.5*stock-h)/rise)-.1
        if halb < .2:
            break
        q.block(0,y-.015,z-.03,2*halb+.1,.05,.04,dunkel)
        # Loading doors one above the other under the hoist.
        arch(q,0,y-.022,z+.02,.32,(.78 if j else .92)*stock,.07,'Eiche',5)
        q.block(0,y-.03,z+.4*stock,.03,.03,.66*stock,'Gusseisen')
        for i in range(1,5):
            v = .17+.235*i
            if v > halb-.02:
                break
            for t in (-1,1):
                arch(q,t*v,y-.018,z+.12*stock,.135,.56*stock,.05,wahl.choice(('reveal','reveal','smoke','Eiche','reveal','honey')),4)
        for t in (-1,1):
            q.block(t*(halb-.05),y-.02,z+.5*stock,.06,.05,.24,'Gusseisen')
    q.tube((0,y-.02,h+.8*rise),(0,y-.42,h+.8*rise),.035,'Eiche',n=5)
    q.tube((0,y-.4,h+.8*rise),(0,y-.4,h+.62*rise),.008,'Gusseisen',n=3)
    arch(q,0,y-.03,0.,.74,.98,.3,'Eiche',8)
    archivolt(q,0,y-.05,.68,.37,.3,.07,.05,dunkel,8)


p = city_parts()
g = Lot(p,0.,0.,0.,DREH)
u = 6.6
for w,h,rise,n,m,dunkel,dach,rund in ((2.3,2.8,2.7,6,'Backstein hell','Backstein dunkel','Pfannen',False),
        (2.45,3.1,3.,7,'Backstein','Backstein dunkel','Pfannen dunkel',False),(2.35,2.9,2.7,6,'Backstein hell','Backstein dunkel','Pfannen',True),
        (2.6,3.25,3.1,7,'Backstein','Backstein dunkel','Pfannen alt',False),(2.35,2.8,2.7,6,'Backstein alt','Backstein dunkel','Pfannen hell',True),
        (2.5,3.1,2.9,7,'Backstein dunkel','Backstein','Pfannen',False)):
    speicher(Lot(g,u+w/2,8.4),w,h,rise,n,m,dunkel,dach,rund)
    plots.reserve(*tor_at(u+w/2,8.4),w,6.8,DREH,fixed=True)
    u += w+.02
p.draw('Salzspeicher',0,0,0)


group('12  •  Bürgerhäuser')
def fenster(f, u, y, z, w, h, rahmen, fein=1, glas=None):
    """A window in the wall v = y. fein = 2 adds a sill and bars."""
    k = .036
    f.face([(u-w/2-k,y-.012,z-k),(u+w/2+k,y-.012,z-k),(u+w/2+k,y-.012,z+h+k),(u-w/2-k,y-.012,z+h+k)],rahmen)
    f.face([(u-w/2,y-.022,z),(u+w/2,y-.022,z),(u+w/2,y-.022,z+h),(u-w/2,y-.022,z+h)],glas or wahl.choice(scheiben))
    if fein > 1:
        f.block(u,y-.04,z-.055,w+.15,.08,.04,rahmen)
        f.block(u,y-.028,z+h/2,.028,.014,h,rahmen)
        f.block(u,y-.025,z+.62*h,w,.014,.028,rahmen)


def gaube(q, u, v0, t, h, k, w, f, wand, dach, fein=1):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z, first = v0+t, h+k*t, f+.5*w
    hinten, ende = v+f/k, v+first/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],wand)
    fenster(q,u,v,z+.2*f,.5*w,.66*f,'Putz weiß',fein)
    q.face([(u+w/2,v,z),(u+w/2,hinten,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,hinten,z+f),(u-w/2,v,z)],wand)
    e, o = w/2+.04, z+f-.04
    q.face([(u+e,v-.04,o),(u+e,hinten,o),(u,ende,z+first+.02),(u,v-.04,z+first+.02)],dach)
    q.face([(u,v-.04,z+first+.02),(u,ende,z+first+.02),(u-e,hinten,o),(u-e,v-.04,o)],dach)


def schlot(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,wahl.choice(('Backstein','Backstein dunkel','Backstein hell')))
    q.block(u,v,z1,w*1.3,w*1.55,.05,'Granit')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.07,.07,.07,.1,'Pfannen dunkel')


def haus(p, x, d, z, w, l, h, lagen, wand, dach, turn=0., art='treppe', rise=None, *, achsen=None, fein=1, rahmen='Putz weiß',
         gauben=0, schlote=1, laden='', zwerch=0.):
    """A town house of w x l, h to the eaves, its front towards -v. art names the gable: treppe, schweif, spitz, blende, or the
    eaves with traufe and walm. zwerch is the width of a cross gable, laden the colour of the awnings over shop windows."""
    q = Lot(p,x,d,z,turn)
    s, a, b = h/lagen, w/2, l/2
    achsen = achsen or max(2,round(w/(.78*s)))
    q.block(0,0,h/2-.25,w,l,h+.5,wand)
    for seite in range(4):
        if cos(turn+seite*pi/2+x/(d+208.)) < .07:
            continue
        span, out = (l,a) if seite%2 else (w,b)
        n = max(1,round(span*achsen/w)) if seite%2 else achsen
        f, t = Lot(q,0,0,0,seite*pi/2), span/n
        for j in range(lagen):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == seite == 0 and i == (achsen-1)//2 and fein > 1:
                    # The front door, up two steps.
                    arch(f,u,-out-.014,.1,.36,.78*s,.12,'Eiche',6)
                    archivolt(f,u,-out-.05,.1+.78*s-.12,.18,.12,.06,.05,rahmen,6)
                    for o in (0,1):
                        f.block(u,-out-.1-.08*o,.05-.03*o,.56+.1*o,.2,.1-.05*o,'Granit')
                elif laden and j == seite == 0:
                    fenster(f,u,-out,.08,.74*t,.62*s,rahmen,1,wahl.choice(('honey','amber','cool','honey','smoke')))
                    if fein > 1:
                        for o in range(6):
                            f.face([(u+(o/6-.5)*.86*t,-out-.34,.6*s),(u+((o+1)/6-.5)*.86*t,-out-.34,.6*s),(u+((o+1)/6-.5)*.86*t,-out-.02,.8*s),
                                    (u+(o/6-.5)*.86*t,-out-.02,.8*s)],laden if o%2 else 'Leinen')
                else:
                    fenster(f,u,-out,(j+.24)*s,min(.44*t,.42*s),.54*s,rahmen,fein if seite == 0 else 1)
        f.block(0,-out,.04,span+.02,.05,.08,'Granit')
        if fein > 1:
            for j in range(1,lagen):
                f.block(0,-out,j*s+.04,span+.03,.07,.04,rahmen)
    if art in ('treppe','schweif','spitz','blende'):
        rise = rise or .78*w
        k = 0.
        zadel(q,w,l+.1 if art == 'spitz' else l-.3,h,rise,dach,wand if art in ('spitz','blende') else None,.07 if art == 'spitz' else .05)
        for y in (-b,b-.18) if art != 'spitz' else ():
            if art == 'schweif':
                schweif(q,w,h,rise,y,.18,wand,rahmen)
            elif art == 'treppe' or y > 0:
                treppe(q,w,h,rise,5 if w > 2.2 else 4,y,.18,wand,rahmen)
            else:
                # A classicist front hides the gable behind a straight attic.
                q.block(0,y+.09,h+.24*rise,w,.18,.48*rise,wand)
                q.block(0,y+.06,h+.5*rise,w+.12,.34,.09,rahmen)
        for u,v in ((-.2*w,.1),(.2*w,.1),(0,.1),(0,.5)):
            if u or (v > .3) != (art == 'blende'):
                fenster(q,u,-b-(.05 if art == 'spitz' else 0.),h+v*rise,.24*s,.4*s,rahmen,fein)
        top = h+.4*rise
    elif art == 'walm':
        rise = rise or .46*l
        k, o, e = 2*rise/l, .08, max(.03,a-.8*b)
        fuß = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.06) for u,v in fuß],[(u,v,h) for u,v in fuß],
                 [(-e,-.01,h+rise),(e,-.01,h+rise),(e,.01,h+rise),(-e,.01,h+rise)]],dach)
        top = h+rise
    else:
        rise = rise or .48*l
        k = 2*rise/l
        zadel(q,l,w,h,rise,dach,wand,.08,True)
        top = h+rise
    q.block(0,0,h-.04,w+.08,l+.08,.08,rahmen)
    if zwerch and k:
        # The bay breaks through the eaves and ends in a gable of its own.
        f, m = zwerch/2, .55*s
        q.block(0,-b+.06,(h+m)/2,zwerch,.3,h+m,wand)
        first = m+.62*zwerch
        treppe(q,zwerch,h+m,.62*zwerch,4,-b-.09,.16,wand,rahmen,.05)
        for t in (-1,1):
            fläche(q,[(t*(f+.05),-b+.02,h+m-.05),(t*(f+.05),-b+(m-.05)/k,h+m-.05),(0,-b+first/k,h+first),(0,-b+.02,h+first)],dach,(t,0,1))
            fläche(q,[(t*f,-b,h),(t*f,-b+m/k,h+m),(t*f,-b,h+m)],wand,(t,0,0))
            fenster(q,t*.24*zwerch,-b-.09,h+.08,.2*zwerch,.5*s,rahmen,fein)
            for j in range(lagen):
                fenster(q,t*.24*zwerch,-b-.09,(j+.24)*s,.2*zwerch,.54*s,rahmen,fein)
        fenster(q,0,-b-.09,h+m+.1*zwerch,.18*zwerch,.3*zwerch,rahmen,fein)
        for j in range(1,lagen+1):
            q.block(0,-b-.09,j*s,zwerch+.08,.08,.05,rahmen)
    ruhe = 2*a-1.2*b if art == 'walm' else .92*w
    for i in range(gauben if k and ruhe > 1.2 else 0):
        u = ((i+.5)/gauben-.5)*ruhe
        if abs(u) > zwerch/2+.25 or not zwerch:
            gaube(q,u,-b,.2*b,h,k,min(.52*s,.6*w/gauben),.46*s,wand,dach,fein)
    for i in range(schlote):
        u = ((.13 if i else -.1) if art == 'walm' else (.32 if i else -.34))*w*wahl.uniform(.85,1.1)
        schlot(q,u,wahl.uniform(.02,.12)*l,h,top+wahl.uniform(.2,.42)*s if k else h+rise*(1-2*abs(u)/w)+.4*s)


group('13  •  An der Untertrave')
bank = Weg([ufer(i,-1) for i in range(len(lauf))],.9)       # leftwards and then away, with the river on its left


def bankstelle(x):
    """Metres along the town's quay to the point nearest to x, before the river turns away."""
    return bank.s[min(range(len(bank.p)),key=lambda i: abs(bank.p[i][0]-x)+(9. if bank.p[i][1] > 27. else 0.))]


def zeile(name, seed, s0, s1, arten, *, tiefe=3.2, breit=(1.5,2.05), hoch=(1.02,1.42), fein=1, o=3.5):
    """A closed row of gabled houses along the quay, all looking over the water."""
    r, p, s, zuletzt = Random(seed), city_parts(), s0, (None,None)
    while s < s1:
        k = stadt.size(bank.at(s)[1])
        w, l, h = r.uniform(*breit)*k, r.uniform(.9,1.1)*tiefe*k, r.uniform(*hoch)*k
        x, d, t = bank.at(s+w/2,-o*k-l/2)
        s += w+.02
        if not stadt.plots.fits(x,d,.86*w,.86*l,t+pi):
            continue
        zuletzt = r.choice([m for m in wände if m != zuletzt[0]]), r.choice([m for m in dächer if m != zuletzt[1]])
        haus(p,x,d,stadt.ground(*bank.at(s-w/2,-o*k)[:2]),w,l,h,3,*zuletzt,t+pi,r.choice(arten),r.uniform(.72,.92)*w,fein=fein)
        stadt.reserve(x,d,w,l,t+pi)
    p.draw(name,0,0,0)


group('14  •  Sieben Türme')
def kirchturm(b, x, w, h, helm, lagen, art):
    """A square brick tower with storeys of blind arches below an octagonal copper spire. art says what stands at its foot."""
    b.block(x,0,h/2-.8,w,w,h+1.6,'Backstein')
    s, r = h/lagen, w/2
    for j in range(lagen):
        b.block(x,0,(j+1)*s-.03,w*1.05,w*1.05,.07,'Backstein dunkel')
        for k in range(4):
            f = Lot(b,x,0.,0.,k*pi/2)
            for u in (-.3,0.,.3) if j else (0.,):
                arch(f,u*w,-r-.012,(j+.14)*s,.2*w,.7*s,.1*w,'reveal' if (j+k)%2 else 'smoke',5)
    unten = .47*w
    if art == 'giebel':
        for k in range(4):
            f, g = Lot(b,x,0.,h,k*pi/2), 1.05*w
            f.face([(-r,-r,0.),(r,-r,0.),(0,-r,g)],'Backstein')
            arch(f,0,-r-.012,.1*g,.22*w,.5*g,.11*w,'reveal',5)
            for t in (-1,1):
                fläche(f,[(t*r,-r,0.),(0,-r,g),(0,0,g)],'Kupfer',(t,0,1))
    elif art == 'türmchen':
        for i in (-1,1):
            for j in (-1,1):
                lathe(b,x+i*.42*w,j*.42*w,[(h-.1*w,.12*w),(h+.42*w,.12*w)],'Backstein',8,pi/8)
                lathe(b,x+i*.42*w,j*.42*w,[(h+.42*w,.15*w),(h+1.15*w,.01)],'Kupfer',8,pi/8)
    elif art == 'haube':
        lathe(b,x,0,[(h,.72*w),(h+.12*w,.7*w),(h+.34*w,.58*w),(h+.62*w,.34*w),(h+.78*w,.17*w),(h+1.1*w,.15*w),(h+1.14*w,.2*w),(h+1.4*w,.05*w),(h+1.8*w,.01)],
              'Schiefer hell',12)
        return
    else:
        for i in (-1,1):
            for j in (-1,1):
                lathe(b,x+i*.44*w,j*.44*w,[(h,.05*w),(h+.1*w,.12*w),(h+.2*w,.14*w),(h+.3*w,.1*w),(h+.36*w,.01)],'Kupfer',8)
    if art != 'giebel':
        lathe(b,x,0,[(h,.68*w),(h+.2*w,unten)],'Kupfer',8,pi/8)
    lathe(b,x,0,[(h+.05*w,unten),(h+.96*helm,.03*w)],'Kupfer',8,pi/8)
    lathe(b,x,0,[(h+.955*helm,.02),(h+.97*helm,.07*w),(h+.985*helm,.07*w),(h+helm,.01)],'Gold',6)


def schiff(b, y, w, l, h, first, dach, seiten=0., joche=5, reiter=True):
    """A nave of w x l behind the towers, with aisles, buttresses, tall windows, a choir and a ridge turret."""
    q = Lot(b,0.,y+l/2,0.)
    q.block(0,0,h/2-.6,w,l,h+1.2,'Backstein')
    zadel(q,w,l,h,first-h,dach,'Backstein',.05)
    lathe(b,0,y+l,[(-1.2,.5*w),(h,.5*w)],'Backstein',10)
    lathe(b,0,y+l,[(h,.54*w),(first-.1,.02*w)],dach,10)
    for s in (-1,1):
        if seiten:
            q.block(s*(w+seiten)/2,0,.27*h-.6,seiten,.94*l,.54*h+1.2,'Backstein')
            fläche(q,[(s*(w/2+seiten+.04),-.47*l,.54*h),(s*(w/2+seiten+.04),.47*l,.54*h),(s*w/2,.47*l,.7*h),(s*w/2,-.47*l,.7*h)],dach,(s,0,1))
        f = Lot(q,0,0,0,s*pi/2)
        for i in range(joche):
            u = ((i+.5)/joche-.5)*.94*l
            arch(f,u,-w/2-.012,.72*h if seiten else .16*h,.44*l/joche,.24*h if seiten else .72*h,.2*l/joche,'smoke',5)
            if seiten:
                arch(f,u,-w/2-seiten-.012,.1*h,.4*l/joche,.38*h,.2*l/joche,'smoke',5)
            k = ((i+1)/joche-.5)*.94*l
            f.block(k,-w/2-seiten-.05,.3*h,.09,.14,.6*h,'Backstein dunkel')
            if seiten:
                f.tube((k,-w/2-seiten-.05,.62*h),(k,-w/2,.86*h),.035,'Backstein dunkel',n=4)
    if reiter:
        lathe(b,0,y+.6*l,[(first-.12,.1),(first+.3,.1)],'Kupfer',6)
        lathe(b,0,y+.6*l,[(first+.3,.13),(first+1.05,.01)],'Kupfer',6)


def kirche(türme, w, h, helm, lagen, art, bau, zwei=0.):
    b = city_parts()
    for x in (-zwei,zwei) if türme > 1 else (0.,):
        kirchturm(b,x,w,h,helm,lagen,art)
    if türme > 1:
        # The west front between the towers, with its great window.
        b.block(0,.05*w,.36*h-.8,2*zwei-w+.1,.8*w,.72*h+1.6,'Backstein')
        arch(b,0,-.36*w,.2*h,.6*(2*zwei-w),.42*h,.3*(2*zwei-w),'smoke',8)
        fläche(b,[(-zwei+w/2,-.35*w,.72*h),(zwei-w/2,-.35*w,.72*h),(0,-.35*w,.86*h)],'Backstein')
    schiff(b,.4*w,*bau)
    return b


def burgtor():
    b = city_parts()
    kirchturm(b,0.,1.3,2.9,0.,5,'haube')
    b.block(1.15,.1,.5,1.1,.9,1.6,'Backstein')
    b.block(-1.3,.1,.6,1.4,.9,1.8,'Backstein')
    zadel(Lot(b,-1.3,.1),1.4,.9,1.5,.6,'Pfannen dunkel','Backstein',.05,True)
    return b


def setze(name, u, top, d, b, turn, **look):
    """Stand a church in the town so that its towers appear at u and their tips end at top in the frame."""
    x, z = lens.at(u,top,d)
    k = (z-stadt.ground(x,d))/max(v[2] for v in b.vs)
    return stadt.put(b,x,d,turn,name=name,scale=k,**look)


def hospital():
    """The front of the Holy Ghost Hospital: three gables between slim octagonal turrets."""
    b = city_parts()
    b.block(0,1.,.7,3.2,2.,1.4,'Backstein')
    for x in (-1.05,0.,1.05):
        b.face([(x-.5,-.02,1.4),(x+.5,-.02,1.4),(x,-.02,2.4)],'Backstein')
        arch(b,x,-.03,.5,.5,1.2,.25,'smoke',6)
        for t in (-1,1):
            fläche(b,[(x+t*.52,-.02,1.38),(x+t*.52,2.,1.38),(x,2.,2.4),(x,-.02,2.4)],'Pfannen dunkel',(t,0,1))
    for x in (-1.6,-.53,.53,1.6):
        lathe(b,x,-.05,[(0.,.11),(2.5,.1)],'Backstein dunkel',8)
        lathe(b,x,-.05,[(2.5,.13),(3.6,.01)],'Kupfer',8)
    return b


zeile('Untertrave • Häuser',71,bankstelle(-1.6),bankstelle(-1.6)+33.,('treppe','treppe','schweif','treppe','spitz','blende','treppe','schweif'))
setze('St. Marien',-7.6,.306,38.,kirche(2,1.05,3.75,3.35,6,'giebel',(1.45,4.4,2.35,3.4,'Kupfer',.75,6),.86),-.24,flood=.34,haze=.03)
setze('St. Petri',7.75,.312,33.,kirche(1,1.2,3.7,3.4,5,'türmchen',(2.5,3.1,1.7,2.9,'Pfannen',0.,4,False)),-.42,flood=.34,haze=.02)
setze('St. Jakobi',-14.2,.333,51.,kirche(1,1.1,3.5,3.7,5,'kugeln',(1.9,3.2,1.6,2.6,'Kupfer',0.,4)),-.7,flood=.3,haze=.1)
setze('St. Aegidien',13.3,.341,54.,kirche(1,1.1,3.3,3.4,5,'türmchen',(2.2,3.,1.6,2.7,'Pfannen dunkel',0.,4)),.4,flood=.3,haze=.11)
setze('Dom',18.2,.331,58.,kirche(2,1.15,3.6,3.6,6,'schlicht',(1.9,5.4,1.9,3.,'Pfannen dunkel',.7,7),1.05),.75,flood=.3,haze=.12)
setze('Heiligen-Geist-Hospital',-12.1,.378,48.,hospital(),-.3,flood=.26,haze=.08)
setze('Burgtor',-16.6,.366,56.,burgtor(),-.3,flood=.26,haze=.1)


def küste(x):
    """The north shore of the island, where the Trave opens towards the sea."""
    return 57.+40.*soft((x+21.)/24.)


def im_ort(x, d):
    """True on the town's side of the Trave, clear of the houses along the quay."""
    i = min(range(0,len(lauf),2),key=lambda k: (lauf[k][0]-x)**2+(lauf[k][1]-d)**2)
    a, b = ufer(i,-1)
    return (x-a)*-norm[i][0]+(d-b)*-norm[i][1] > 3.9*stadt.size(d) and d < küste(x)


def gärten(n):
    """Trees of the courtyards and churchyards. They stand as tall as the houses, so their crowns show between the roofs."""
    r, b, orte = Random(1159), city_parts(), []
    for _ in range(1500):
        d = r.uniform(28.5,76.)
        x, k = lens.x+r.uniform(-13.,23.)/lens.scale(d,stadt.base(d)), stadt.size(d)
        w = r.uniform(1.5,2.4)*k
        if len(orte) == n or not im_ort(x,d) or any(hypot(x-a,d-c) < 4.4*k for a,c in orte) or not stadt.plots.fits(x,d,w,w):
            continue
        orte.append((x,d))
        stadt.reserve(x,d,w,w)
        for _ in range(r.choice((1,2,2,3))):
            a, c, q, h = x+r.uniform(-.34,.34)*w, d+r.uniform(-.34,.34)*w, r.uniform(.5,.82)*k, r.uniform(.8,1.4)*k*soft((d-22.)/12.)
            z = stadt.ground(a,c)
            stadt.tree(a,c,q,z+h)
            b.tube((a,c,z-.05),(a,c,z+h+.5*q),.07*k,'Bark',n=5)
    bd.put(b,'Altstadt • Stämme',0.,0.,0.,haze=.16)


stadt.avenue([(-3.7,25.6),(-2.4,34.),(1.,47.)],1.,trees=False)
gärten(64)
stadt.fill(lambda x,d: 'old' if d < 60. or stadt.rng.random() < .4 else 'quarter' if stadt.rng.random() < .6 else 'park',where=im_ort,fit=True,
           walls=('b46a52','f0e6d2','a35a45','ecd9b4','c98a6c','d9d2c4','96503d'),roofs=('b0563c','96483a','bd6a49','85493b','a8573f'),
           old=('gabled','gabled','gable'),rise=.62,paving='968c82',lamps=5,glow=1.2,lit=.36,leafy=1.8)
stadt.stats()


group('15  •  Travemünde und Ostsee')
def bucht(i, j):
    """The bay north of the island. The painted sea takes over behind it."""
    d = 57.+37.*(j/22)**1.2
    x = -66.+71.*i/50
    return xyz(x,d,wasser(d)-.02+welle(x,d))


grid_mesh('Bucht',50,22,bucht,'Fjord')
meer = bd.water('Ostsee',near=88.,far=230.,level=wasser(88.)-.05,top=.386,deep='2d6c88',haze=(.05,.34),glitter=3.,right=7.)
land = bd.plain('Stormarn',1226,near=88.,far=170.,level=stadt.base(88.)-.12,top=.392,turn=.4,shrink=.4,cell=(10.,6.6),haze=(.2,.42),woods=.24,villages=.06,
                paint=60.,where=lambda x,d: lens.scale(d)*x > -1.+.05*(d-88.),crops=('8fa24f','d9c34a','a9ab58','6f8f47','cdbb74'))
strand = bd.hills('Brodtener Ufer',[(-27,.5),(-21,.62),(-17.6,.42),(-15.4,.3),(-14.2,.05)],d=150.,foot=.396,haze=.22,seed=4,lights=30,skirt=0)
priwall = bd.hills('Priwall',[(-11.6,.02),(-10.4,.2),(-8.,.26),(-5.,.3),(-2.,.2),(4.,.1)],d=140.,foot=.3975,haze=.22,seed=5,skirt=0)
bd.hills('Lauerholz',[(-3,.05),(1,.4),(6,.8),(11,1.05),(16,.95),(22,1.2),(31,1.1)],d=176.,foot=.3915,haze=.28,seed=4)
bd.hills('Klützer Winkel',[(-7,.0),(-3,.2),(2,.5),(9,.7),(20,1.),(31,1.1)],d=232.,foot=.3865,haze=.46,seed=8,skirt=0)
def auf_see(name, u, top, parts, turn=0., **look):
    """Stand something on the painted sea where it appears at u and top."""
    x, d = meer.spot(u,top)
    bd.put(parts,name,x,d,meer.ground(x,d),turn,paint=True,**look)


def passat(l):
    """The four-masted barque Passat at her berth on the Priwall."""
    b = city_parts()
    rings(b,[[(u*l*k,v*l*k,z*l) for u,v in ((-.5,-.05),(.3,-.06),(.5,0.),(.3,.06),(-.5,.05))] for z,k in ((-.02,.92),(.03,1.),(.07,1.02))],'2c2e33')
    b.block(0,0,.074*l,.92*l,.1*l,.014*l,'Leinen')
    b.tube((.48*l,0,.08*l),(.64*l,0,.13*l),.008*l,'Eiche',n=4)
    for i,u in enumerate((.32,.1,-.12,-.34)):
        b.vertical(u*l,0,.07*l,.5*l-.05*l*(i == 3),.009*l,'c98f4a',n=4)
        for k in range(5 if i < 3 else 0):
            b.block(u*l,0,(.16+.07*k)*l,(.2-.026*k)*l,.008*l,.009*l,'c98f4a')
    return b


auf_see('Skandinavienfähre',-10.55,.3955,bd.ship(3.3,'ferry',hull='f4f1ea'),pi+.12,haze=.05)
auf_see('Finnlandfähre',-19.4,.3905,bd.ship(4.6,'ferry',hull='2f5f86'),.1,haze=.12)
auf_see('Passat',-12.9,.4,passat(4.6),.15,haze=.12)
for u,top,l in ((-22.,.402,1.),(-16.4,.4045,1.2),(-14.6,.3975,.9),(-18.2,.3985,.9),(-8.,.3925,.8),(-20.4,.4085,1.3),(-6.4,.3915,.8)):
    auf_see('Segler',u,top,bd.ship(l,'sail'),wahl.choice((.3,2.8,.8)),haze=.08)
for u,h,b,haze in ((-17.3,2.5,bd.skyscraper(2.5,.62,.62,style='ribbon',tone='e9e6de'),.16),(-15.9,1.15,bd.lighthouse(1.15,wall='a8573f',bands=None),.14)):
    bd.put(b,'Travemünde',*strand.crest(u),haze=haze,paint=True)
ort = city_parts()
for i in range(24):
    x, d, z = strand.crest(-20.6+.24*i)
    k = wahl.uniform(.3,.6)
    ort.block(x,d-.6,z+.02,.62,.4,k,wahl.choice(('f3ede0','ecdcb9','f3ede0','ddac98')))
    frieze(ort,x,d-.6,[(z+.02+k/2,.7,.5),(z+.12+k/2,.5,.05)],'b0563c')
bd.put(ort,'Travemünde • Häuser',0.,0.,0.,haze=.18,paint=True)


group('16  •  Holstentorplatz')
SÜD = -33.6, -21.8      # both ends of the Puppenbrücke in the axis of the gate
zufahrt = tor_weg((0.,-68.),(0.,-50.),(0.,SÜD[0]))
haupt = tor_weg((0.,SÜD[1]),(-1.3,-20.6),(-4.4,-17.9),(-7.4,-14.6),(-9.,-9.8),(-9.2,-3.),(-9.1,4.),(-7.9,9.4),(-6.1,12.6))
gasse = tor_weg((0.,SÜD[1]),(1.3,-20.6),(4.4,-17.9),(7.2,-14.4),(8.6,-9.8),(8.9,-3.),(9.2,1.4),(11.2,3.4),(16.,3.7),(24.,3.7),(38.,3.7))
allee = tor_weg((-9.1,-6.4),(-13.6,-7.4),(-20.,-6.),(-28.,-1.6),(-40.,7.))
wall = tor_weg((8.8,-7.4),(14.,-8.8),(21.,-8.2),(30.,-5.6),(44.,-1.))
quere = tor_weg((-34.,-51.2),(-12.,-51.2),(0.,-51.2),(12.,-51.2),(34.,-51.2))


def straße(p, rand, weg, w, z, gehsteig=.8):
    """Asphalt with a pavement on both sides. Streets that cross take different heights."""
    band(rand,weg.p,-w/2-gehsteig,-w/2+.02,.012+z/4,'Gehweg')
    band(rand,weg.p,w/2-.02,w/2+gehsteig,.012+z/4,'Gehweg')
    band(p,weg.p,-w/2,w/2,z,'Asphalt')


def striche(p, weg, o, z, an=.55, aus=.75, breit=.05):
    s = .4
    while s < weg.lang-an:
        (x,d,_), (X,D,_) = weg.at(s,o), weg.at(s+an,o)
        k = hypot(X-x,D-d)
        u, v = -(D-d)/k*breit/2, (X-x)/k*breit/2
        fläche(p,[(x-u,d-v,z),(X-u,D-v,z),(X+u,D+v,z),(x+u,d+v,z)],'Leinen',(0,0,1))
        s += an+aus


def zebra(p, weg, s, w, z, n=7):
    """A crossing: white bars along the street."""
    for i in range(n):
        o = ((i+.5)/n-.5)*w
        (x,d,_), (X,D,_) = weg.at(s,o), weg.at(s+.8,o)
        k, b = hypot(X-x,D-d), .29*w/n
        u, v = -(D-d)/k*b, (X-x)/k*b
        fläche(p,[(x-u,d-v,z),(X-u,D-v,z),(X+u,D+v,z),(x+u,d+v,z)],'Leinen',(0,0,1))


def platte(p, u0, u1, v0, v1, z, m, n=2.4):
    """A paved rectangle in the axes of the gate."""
    a, b, q = max(1,round((u1-u0)/n)), max(1,round((v1-v0)/n)), Lot(p,0.,0.,z,DREH)
    for i in range(a):
        for j in range(b):
            u, U, v, V = (u0+(u1-u0)*i/a,u0+(u1-u0)*(i+1)/a,v0+(v1-v0)*j/b,v0+(v1-v0)*(j+1)/b)
            q.face([(u,v,0),(U,v,0),(U,V,0),(u,V,0)],m)


rand, p = city_parts(), city_parts()
platte(rand,-7.1,7.2,-2.9,10.6,.004,'Pflaster')
platte(rand,6.9,27.5,3.9,12.,.002,'Pflaster')
platte(rand,-13.8,-9.9,-1.6,10.4,.002,'Pflaster')
for weg,w,z in ((zufahrt,2.6,.05),(haupt,2.7,.05),(gasse,1.8,.045),(allee,2.4,.04),(wall,2.,.04),(quere,2.3,.045)):
    straße(p,rand,weg,w,z)
for weg,z in ((zufahrt,.058),(haupt,.058),(allee,.048),(quere,.053)):
    striche(p,weg,0.,z)
zebra(p,haupt,8.6,2.5,.06)
zebra(p,haupt,18.2,2.5,.06)
zebra(p,gasse,14.2,1.7,.055,5)
zebra(p,zufahrt,13.4,2.4,.06)
rand.draw('Road bed • Gehwege',0,0,0)
p.draw('Road bed • Fahrbahnen',0,0,0)
p = city_parts()
platte(p,-.72,.72,-20.,-2.8,.012,'Kies')
platte(p,-5.6,5.6,-9.7,-8.5,.009,'Kies')
for seite,anfang in ((-1,-5.4),(-1,-1.2),(1,-4.6),(1,.6)):
    weg = [(x,graben(x)+seite*(weite(x)+2.75)) for x in (anfang+(3. if anfang > -4. else -3.)*i for i in range(14))]
    band(p,kurve(weg,1.2),-.42,.42,.006,'Kies')
for weg in (((9.9,-12.6),(13.2,-14.6),(18.,-14.4),(23.,-16.4),(34.,-17.)),((-10.2,-13.),(-14.,-14.6),(-20.,-14.),(-27.,-15.6),(-36.,-15.)),
            ((10.4,-3.6),(14.4,-4.6),(19.4,-2.6),(26.,-3.),(36.,1.))):
    band(p,tor_weg(*weg).p,-.4,.4,.009,'Kies')
p.draw('Towpath',0,0,0)


def blume(p, x, d, z, r, m):
    lathe(p,x,d,[(z,.6*r),(z+.5*r,r),(z+1.1*r,.25*r)],m,5)


def löwe(q):
    """One of the two iron lions that rest in front of the gate."""
    q.block(0,0,.24,.56,1.24,.48,'Sandstein')
    q.block(0,0,.5,.64,1.32,.06,'Granit')
    leib = [(.5,.03,.62,.06),(.44,.13,.68,.13),(.26,.17,.7,.17),(0.,.13,.7,.15),(-.2,.15,.74,.19),(-.34,.13,.82,.2),(-.42,.02,.86,.04)]
    rings(q,[[(a*cos(t),v,z+h*sin(t)) for t in (-tau*i/8 for i in range(8))] for v,a,z,h in leib[::-1]],'Eisenguss')
    lathe(q,0,-.4,[(.8,.1),(.9,.19),(1.04,.2),(1.16,.13),(1.2,.02)],'Eisenguss',8)      # mane
    q.block(0,-.58,.97,.13,.18,.13,'Eisenguss')
    for s in (-1,1):
        q.tube((s*.11,-.2,.6),(s*.12,-.6,.56),.05,'Eisenguss',n=5)
        q.tube((s*.17,.34,.62),(s*.19,.06,.56),.06,'Eisenguss',n=5)
    q.tube((.06,.5,.6),(.24,.2,.55),.02,'Eisenguss',n=4)


def bank_(q):
    q.block(0,0,.15,.7,.2,.03,'Eiche')
    q.block(0,.1,.27,.7,.03,.14,'Eiche')
    for s in (-1,1):
        q.block(s*.28,0,.07,.04,.18,.14,'Gusseisen')


p, r = city_parts(), Random(29)
g = Lot(p,0.,0.,0.,DREH)
for s in (-1,1):
    löwe(Lot(g,s*2.7,-4.6,0.,-s*pi/2,1.2))
    # Beds in white and red, the colours of the Hanseatic city.
    for v0,v1 in ((-19.2,-10.4),(-7.8,-5.9)):
        g.block(s*1.24,(v0+v1)/2,.03,.62,v1-v0,.06,'3f5a30')
        for i in range(round((v1-v0)*9)):
            u, v = s*1.24+r.uniform(-.25,.25), r.uniform(v0+.08,v1-.08)
            blume(g,u,v,.05,.06,'c8322f' if abs(u-s*1.24) > .11 else 'f6f0e4')
    for v in (-17.6,-14.6,-11.8,-7.):
        bank_(Lot(g,s*1.95,v,0.,s*pi/2))
p.draw('Eiserne Löwen und Beete',0,0,0)


group('17  •  Puppenbrücke')
def bogenbrücke(p, x, d, turn, w, l, bögen, hoch, z0, stein):
    """An arched bridge along v, l metres long, that rises by hoch in the middle. Returns its deck as height(v)."""
    q, b = Lot(p,x,d,0.,turn), w/2
    def deck(v):
        return z0+hoch*(1-(2*v/l)**2)
    n = 6*bögen
    feld = l/bögen
    for s in (-1,1):
        for i in range(n):
            v, V = -l/2+l*i/n, -l/2+l*(i+1)/n
            unten = []
            for t in (v,V):
                a = ((t+l/2)/feld)%1. if t < V or (i+1)%6 else 1.
                a = 0. if t == v and i%6 == 0 else a
                unten.append(WASSER-.3+(deck(t)-.24-WASSER+.3)*sqrt(max(0.,1-(2*a-1)**2)) if .06 < a < .94 else WASSER-.4)
            fläche(q,[(s*b,v,unten[0]),(s*b,V,unten[1]),(s*b,V,deck(V)),(s*b,v,deck(v))],stein,(s,0,0))
            fläche(q,[(-s*b,v,unten[0]),(-s*b,V,unten[1]),(0,V,unten[1]),(0,v,unten[0])],'Backstein dunkel',(0,0,-1))
        for i in range(n):
            v, V = -l/2+l*i/n, -l/2+l*(i+1)/n
            fläche(q,[(0,v,deck(v)),(s*b,v,deck(v)),(s*b,V,deck(V)),(0,V,deck(V))],'Gehweg',(0,0,1))
            q.tube((s*(b-.09),v,deck(v)+.42),(s*(b-.09),V,deck(V)+.42),.06,'Sandstein',n=4)
            q.tube((s*(b-.09),v,deck(v)+.06),(s*(b-.09),V,deck(V)+.06),.06,'Sandstein',n=4)
            for k in range(4):
                t = v+(V-v)*(k+.5)/4
                q.vertical(s*(b-.09),t,deck(t)+.06,deck(t)+.42,.03,'Sandstein',n=4)
        for i in range(bögen+1):
            v = -l/2+feld*i
            q.block(s*b,v,(WASSER+deck(v))/2-.2,.3,.5,deck(v)-WASSER+.5,stein)
    return q, deck


def figur(q, u, v, z, h, m='Sandstein', stab=0):
    """A statue in a long robe, with a staff or a raised arm."""
    lathe(q,u,v,[(z,.17*h),(z+.3*h,.13*h),(z+.55*h,.12*h),(z+.74*h,.16*h),(z+.82*h,.05*h),(z+.88*h,.08*h),(z+.97*h,.07*h),(z+h,.02*h)],m,7)
    s = 1 if stab%2 else -1
    q.tube((u+s*.13*h,v,z+.74*h),(u+s*.26*h,v-.06*h,z+(.95 if stab > 1 else .5)*h),.04*h,m,n=4)
    if stab:
        q.tube((u+s*.26*h,v-.06*h,z),(u+s*.26*h,v-.06*h,z+1.08*h),.018*h,'Gold' if stab > 1 else m,n=4)


p = city_parts()
v0, v1 = SÜD
puppen, deck = bogenbrücke(p,*tor_at(0.,(v0+v1)/2),DREH,4.3,v1-v0+.6,3,.34,.04,'Sandstein')
for a,b in zip(range(12),range(1,13)):
    v, V = ((v1-v0+.6)*(k/12-.5) for k in (a,b))
    puppen.face([(-1.3,v,deck(v)+.012),(1.3,v,deck(v)+.012),(1.3,V,deck(V)+.012),(-1.3,V,deck(V)+.012)],'Asphalt')
    if a%2:
        puppen.face([(-.03,v,deck(v)+.02),(.03,v,deck(v)+.02),(.03,V-.4,deck(V-.4)+.02),(-.03,V-.4,deck(V-.4)+.02)],'Leinen')
for i in range(4):
    for s in (-1,1):
        v = (i-1.5)*3.3
        puppen.block(s*2.06,v,deck(v)+.34,.36,.36,.68,'Sandstein')
        puppen.block(s*2.06,v,deck(v)+.7,.44,.44,.06,'Granit')
        figur(puppen,s*2.06,v,deck(v)+.73,.92,stab=(i+(s > 0))%4)
        if i < 3:
            v += 1.65
            lathe(puppen,s*2.06,v,[(deck(v)+.44,.12),(deck(v)+.52,.06),(deck(v)+.64,.15),(deck(v)+.74,.12),(deck(v)+.8,.02)],'Sandstein',8)
p.draw('Puppenbrücke',0,0,0)
p = city_parts()
x, d = -4.35, 19.4
holsten, deck_h = bogenbrücke(p,x,d,-.06,4.1,12.8,3,.22,.02,'Backstein')
for a in range(8):
    v, V = 12.8*(a/8-.5), 12.8*((a+1)/8-.5)
    holsten.face([(-1.3,v,deck_h(v)+.012),(1.3,v,deck_h(v)+.012),(1.3,V,deck_h(V)+.012),(-1.3,V,deck_h(V)+.012)],'Asphalt')
p.draw('Holstenbrücke',0,0,0)


group('18  •  St. Lorenz')
def eckturm(q, u, v, h, hoch, wand='Putz weiß'):
    """The corner turret of a town house from around 1900, with a copper helm."""
    lathe(q,u,v,[(.9,.1),(1.2,.46),(h+hoch,.46),(h+hoch+.03,.52),(h+hoch+.12,.52)],wand,8,pi/8)
    for j in range(3):
        for i in range(8):
            fenster(Lot(q,u,v,0.,i*pi/4),0.,-.43,1.36+j*(h+hoch-1.3)/3,.2,.42,'Sandstein')
    z = h+hoch+.12
    lathe(q,u,v,[(z,.54),(z+.16,.46),(z+.42,.42),(z+.66,.28),(z+.8,.13),(z+1.,.1),(z+1.2,.05),(z+1.7,.012)],'Kupfer',8,pi/8)
    lathe(q,u,v,[(z+1.66,.012),(z+1.72,.05),(z+1.78,.012)],'Gold',6)


vorstadt = city_parts()
g = Lot(vorstadt,0.,0.,0.,DREH)
def vorne(u, v, w, l, h, lagen, wand, dach, art, turn=0., **mehr):
    x, d = tor_at(u,v)
    haus(vorstadt,x,d,0.,w,l,h,lagen,wand,dach,DREH+turn,art,fein=2,**mehr)
    plots.reserve(x,d,w,l,DREH+turn,fixed=True)


# Town houses of the station quarter, seen from the front. The street to the bridge runs between them.
u = 2.5
for w,l,h,lagen,wand,dach,art,mehr in (
        (3.3,4.4,2.9,3,'Putz creme','Pfannen','walm',dict(gauben=1,rise=2.)),
        (2.5,4.3,2.7,3,'Backstein','Pfannen dunkel','treppe',{}),
        (3.4,4.2,2.9,3,'Putz weiß','Pfannen hell','traufe',dict(zwerch=1.5,gauben=2,laden='c8322f',rahmen='Sandstein')),
        (2.3,4.4,2.5,3,'Putz ocker','Pfannen','schweif',dict(laden='3f6a58')),
        (3.,4.2,3.,4,'Backstein hell','Schiefer','walm',dict(gauben=2,rise=1.9)),
        (2.4,4.4,2.6,3,'Putz grau','Pfannen alt','treppe',{}),
        (3.4,4.2,2.8,3,'Putz rosa','Pfannen','traufe',dict(gauben=3,laden='37536e')),
        (2.6,4.4,2.7,3,'Backstein dunkel','Pfannen hell','schweif',{}),
        (3.2,4.2,2.9,3,'Putz weiß','Pfannen dunkel','traufe',dict(zwerch=1.4,gauben=2))):
    vorne(u+w/2,-46.,w,l,h,lagen,wand,dach,art,**mehr)
    u += w+(.0 if u < 14 else .02)
u = -2.5
for w,l,h,lagen,wand,dach,art,mehr in (
        (3.2,4.4,2.9,3,'Backstein','Pfannen dunkel','walm',dict(gauben=1,rise=2.,rahmen='Sandstein')),
        (2.5,4.4,2.6,3,'Putz weiß','Pfannen','treppe',dict(laden='c8322f')),
        (3.4,4.2,2.8,3,'Putz ocker','Pfannen hell','traufe',dict(zwerch=1.5,gauben=2)),
        (2.4,4.4,2.6,3,'Backstein dunkel','Pfannen','schweif',{}),
        (3.3,4.2,2.9,3,'Putz creme','Pfannen alt','traufe',dict(gauben=3,laden='3f6a58')),
        (2.5,4.4,2.7,3,'Backstein hell','Pfannen dunkel','treppe',{}),
        (3.,4.2,2.7,3,'Putz grau','Pfannen','walm',dict(gauben=2,rise=1.9))):
    vorne(u-w/2,-46.,w,l,h,lagen,wand,dach,art,**mehr)
    u -= w
eckturm(g,2.72,-47.98,2.9,.5)
eckturm(g,-2.72,-47.98,2.9,.5,'Backstein')
vorstadt.draw('St. Lorenz • Häuser',0,0,0)
p = city_parts()
for a,b in ((2.1,30.),(-26.,-2.1)):
    platte(p,a,b,-50.1,-47.9,.024,'Gehweg')
p.draw('Road bed • Vorplätze',0,0,0)
p, r = city_parts(), Random(77)
g = Lot(p,0.,0.,0.,DREH)
for s in (-1,1):
    # Hedges and sheds in the yards behind the houses.
    g.block(s*2.35,-39.8,.2,.3,7.2,.46,'Hecke')
    for i in range(6):
        u = s*(5.4+3.1*i+r.uniform(-.3,.3))
        g.block(u,-40.6,.17,.24,5.6,.4,'Hecke')
        if i%2:
            q = Lot(g,u+s*1.2,-42.2)
            q.block(0,0,.42,1.4,1.1,.9,'Backstein hell')
            zadel(q,1.4,1.1,.86,.42,'Pfannen alt','Backstein hell',.06,True)
    # Clipped box in tubs along the shop fronts.
    for i in range(9):
        q = Lot(g,s*(3.6+2.1*i),-48.62)
        q.block(0,0,.12,.34,.34,.24,'Terrakotta')
        lathe(q,0,0,[(.22,.1),(.32,.21),(.48,.22),(.6,.1)],'Hecke',7)
p.draw('St. Lorenz • Höfe',0,0,0)


group('19  •  Museumshafen')
def rumpf(q, l, b, farbe, streif, sprung=1., stationen=None, deck='Eiche'):
    """A hull along u with its bow at +u and the water line at w = 0."""
    letzte = None
    for u,breit,h in stationen or ((-.49,.62,.97),(-.4,.84,.87),(-.2,.99,.8),(0.,1.,.76),(.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = b*.5*breit, h*sprung*l*.143
        reling = ((.1,-.1*l),(.72,-.035*l),(.95,.4*top),(1.02,.84*top),(1.05,top),(.92,top),(.88,.72*top))
        seiten = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(reling)] for s in (-1,1)]
        if letzte:
            for i,seite in enumerate(seiten):
                for j,ton in enumerate(('3a2a24',farbe,farbe,streif,streif,'Eiche')):
                    e = [letzte[i][j],seite[j],seite[j+1],letzte[i][j+1]]
                    q.face(e[::-1] if i else e,ton)
            q.face([letzte[0][-1],seiten[0][-1],seiten[1][-1],letzte[1][-1]],deck)
        else:
            q.face(seiten[0]+seiten[1][:0:-1],farbe)
        letzte = seiten


def tuch(q, reihen_, m):
    """Cloth through rows of points, seen from both sides."""
    for a,b in zip(reihen_,reihen_[1:]):
        for i in range(len(a)-1):
            e = [a[i],a[i+1],b[i+1],b[i]]
            q.face(e,m)


def dreieck(q, a, b, c, bauch, m, n=4):
    """A triangular sail between tack a, clew b and head c."""
    tuch(q,[[tuple(a[k]+(b[k]-a[k])*i/n*(1-t)+(c[k]-a[k])*t+bauch[k]*sin(pi*i/n)*(1-t)*sin(pi*min(1.,.3+.7*t)) for k in range(3)) for i in range(n+1)]
            for t in (j/(n+1) for j in range(n+2))],m)


def rahsegel(q, u, z0, z1, w0, w1, bauch, m, brass=1.):
    """A square sail on a yard that is braced round towards the viewer."""
    c, s = cos(brass), sin(brass)
    reihen_ = []
    for j in range(5):
        t = j/4
        w, tief = (w0+(w1-w0)*t)/2, bauch*sin(pi*(.12+.76*t))
        reihen_.append([(u-s*w*x+c*tief*(1-.5*x*x),c*w*x+s*tief*(1-.5*x*x),z0+(z1-z0)*t) for x in (-1.,-.5,0.,.5,1.)])
    tuch(q,reihen_,m)
    q.tube((u+s*w1*.55,-c*w1*.55,z1+.02),(u-s*w1*.55,c*w1*.55,z1+.02),.03,'Eiche',n=5)


def wimpel(q, u, z, l, m='Leinen', n='c8322f'):
    for k,(a,b) in enumerate(((0.,.5),(.5,1.))):
        q.face([(u-l,.03,z-.05*l-.12*l*a),(u,0.,z-.3*l*a),(u,0.,z-.3*l*b),(u-l,.03,z-.05*l-.12*l*b)][::-1],m if k == 0 else n)


def kraweel(q, l):
    """The Lisa von Lübeck, a replica of a caravel of the Hanse: high castles, three masts, plain sails."""
    rumpf(q,l,.3*l,'6b4128','8a5733',1.,((-.49,.6,1.75),(-.42,.74,1.62),(-.24,.96,1.3),(-.2,.98,.86),(.05,1.,.8),(.22,.92,.92),(.25,.9,1.34),(.38,.6,1.5),(.46,.26,1.66),(.52,.013,1.8)))
    for u,w,b,z,h in ((-.36,.25,.2,.23,.05),(.33,.16,.17,.2,.05)):
        q.block(u*l,0,z*l,w*l,b*l,h*l,'6b4128')
        q.block(u*l,0,(z+.5*h)*l+.03,(w+.03)*l,(b+.03)*l,.05,'Eiche')
        for s in (-1,1):
            for i in range(6):
                q.block((u+(i/5-.5)*w)*l,s*b*.52*l,(z+.9*h)*l,.02*l,.012*l,.045*l,'8a5733')
    q.tube((.44*l,0,.24*l),(.72*l,0,.4*l),.013*l,'Eiche',.007*l,n=6)
    for u,h in ((.3,.74),(.02,.98),(-.32,.66)):
        q.tube((u*l,0,.1*l),(u*l,0,h*l),.014*l,'Eiche',.006*l,n=6)
        for s in (-1,1):
            for k in (-.05,.03):
                q.tube((u*l,0,.8*h*l),((u+k)*l,s*.14*l,.16*l),.0022*l,'Gusseisen',n=3)
        lathe(q,u*l,0,[(.78*h*l,.02*l),(.83*h*l,.036*l)],'Eiche',8)
        wimpel(q,u*l,h*l,.16*l)
    rahsegel(q,.03*l,.26*l,.74*l,.44*l,.4*l,.1*l,'Leinen')
    rahsegel(q,.31*l,.27*l,.56*l,.3*l,.27*l,.07*l,'Leinen')
    dreieck(q,(-.12*l,-.03*l,.27*l),(-.55*l,.05*l,.3*l),(-.36*l,0.,.66*l),(0.,.03*l,0.),'Leinen')
    q.tube((.3*l,0,.7*l),(.7*l,0,.39*l),.0025*l,'Gusseisen',n=3)
    q.tube((.02*l,0,.93*l),(.3*l,0,.68*l),.0025*l,'Gusseisen',n=3)


def gaffel(q, l, m='Lohe', masten=2, gesetzt=True, farbe='2c2e33'):
    """A gaff-rigged coaster of the museum harbour, mostly under tanned sails."""
    rumpf(q,l,.25*l,farbe,'Leinen',1.05)
    q.block(-.24*l,0,.16*l,.16*l,.12*l,.09*l,'Eiche')
    q.block(.12*l,0,.13*l,.2*l,.11*l,.04*l,'3f6a58')
    q.tube((.46*l,0,.18*l),(.74*l,0,.26*l),.012*l,'Eiche',.006*l,n=5)
    stand = ((.17,.92),(-.2,.8)) if masten == 2 else ((.08,1.),)
    for u,h in stand:
        q.tube((u*l,0,.05*l),(u*l,0,h*l),.014*l,'Eiche',.007*l,n=6)
        for s in (-1,1):
            q.tube((u*l,0,.72*h*l),((u-.03)*l,s*.12*l,.14*l),.003*l,'Gusseisen',n=3)
        z, weit = .25*l, .33*l if masten == 2 else .5*l
        a, b, c, e = (u*l-.02*l,0.,z),(u*l-weit,.05*l,z+.02*l),(u*l-.78*weit,.07*l,.8*h*l),(u*l-.02*l,0.,.63*h*l)
        q.tube(a,b,.01*l,'Eiche',n=4)
        if not gesetzt:
            q.tube((a[0],0.,z+.03*l),(b[0],b[1],z+.045*l),.025*l,m,n=5)
            continue
        q.tube(e,c,.008*l,'Eiche',n=4)
        tuch(q,[[tuple(p+(o-p)*t+(.05*l*sin(pi*t)*sin(pi*(.2+.7*f)) if k == 1 else 0.) for k,(p,o) in enumerate(zip(P,Q))) for t in (0.,.33,.67,1.)]
                for f,P,Q in ((f,[a[k]+(e[k]-a[k])*f for k in range(3)],[b[k]+(c[k]-b[k])*f for k in range(3)]) for f in (0.,.3,.65,1.))],m)
        dreieck(q,e,(c[0],c[1],c[2]+.01*l),(u*l,0.,.97*h*l),(0.,.02*l,0.),m,2)
    u, h = stand[0]
    q.tube((u*l,0,.95*h*l),(.73*l,0,.26*l),.003*l,'Gusseisen',n=3)
    if gesetzt:
        dreieck(q,(.72*l,0.,.27*l),(.24*l,.07*l,.24*l),(u*l+.02*l,0.,.86*h*l),(0.,.05*l,0.),'Leinen',3)
        dreieck(q,(.52*l,0.,.21*l),(.2*l,.05*l,.23*l),(u*l+.01*l,0.,.7*h*l),(0.,.04*l,0.),m,3)
    wimpel(q,stand[0][0]*l,stand[0][1]*l+.02,.1*l)


def feuerschiff(q, l):
    """The lightship Fehmarnbelt: a red hull with its name in white, the lantern amidships."""
    rumpf(q,l,.22*l,'c23a2c','c23a2c',1.15)
    for i in range(9):
        for s in (-1,1):
            q.block((-.2+.05*i)*l,s*.1085*l,.066*l,.026*l,.012*l,.036*l,'Leinen')
    q.block(-.06*l,0,.14*l,.44*l,.15*l,.09*l,'Leinen')
    q.block(-.06*l,0,.188*l,.48*l,.18*l,.012*l,'d8d5cd')
    q.block(.1*l,0,.225*l,.11*l,.13*l,.07*l,'Leinen')
    for s in (-1,1):
        for i in range(8):
            q.block((-.24+.05*i)*l,s*.076*l,.145*l,.022*l,.004*l,.026*l,'honey' if i%3 else 'cool')
    q.vertical(.0*l,0,.19*l,.5*l,.022*l,'Leinen',.016*l,n=8)
    lathe(q,.0*l,0,[(.5*l,.04*l),(.51*l,.05*l),(.52*l,.034*l)],'c23a2c',10)
    lathe(q,.0*l,0,[(.52*l,.03*l),(.575*l,.03*l)],'opal',10)
    lathe(q,.0*l,0,[(.575*l,.042*l),(.61*l,.02*l),(.63*l,.004*l)],'c23a2c',10)
    q.vertical(-.14*l,0,.19*l,.3*l,.03*l,'e0b64a',.028*l,n=9)
    q.vertical(-.14*l,0,.28*l,.31*l,.031*l,'2c2e33',n=9)
    for u in (.34,-.38):
        q.vertical(u*l,0,.12*l,.42*l,.007*l,'e0b64a',n=5)
        q.tube((u*l,0,.41*l),(0.,0.,.49*l),.0022*l,'Gusseisen',n=3)


def fahrgastschiff(q, l, band='2f5f86'):
    """An excursion boat with a glass saloon and a sun deck."""
    rumpf(q,l,.23*l,'Leinen',band,.8)
    q.block(-.05*l,0,.15*l,.66*l,.18*l,.09*l,'cool')
    for i in range(12):
        for s in (-1,1):
            q.block((-.36+.056*i)*l,s*.091*l,.15*l,.01*l,.006*l,.09*l,'Leinen')
    q.block(-.05*l,0,.2*l,.7*l,.2*l,.014*l,'Leinen')
    q.block(.2*l,0,.24*l,.1*l,.13*l,.07*l,'Leinen')
    q.block(.2*l,0,.245*l,.104*l,.134*l,.03*l,'cool')
    for i in range(7):
        for s in (-1,1):
            q.block((-.34+.068*i)*l,s*.055*l,.225*l,.03*l,.05*l,.03*l,band if i%2 else 'Lohe')
    q.vertical(-.44*l,0,.12*l,.3*l,.006*l,'Leinen',n=4)
    q.block(-.47*l,0,.28*l,.06*l,.008*l,.036*l,'c8322f')


def kielwasser(name, x, d, z, turn, l):
    """The wake behind a boat under way, thin arms of foam on the water."""
    p = city_parts()
    q = Lot(p,x,d,z+.014,turn)
    for s in (-1,1):
        for k in range(5):
            a, b = .46-.34*k, .46-.34*(k+.8)
            q.face([(a*l,s*(.03+.1*k)*l,0),(b*l,s*(.03+.1*(k+.8))*l,0),(b*l,s*(.045+.1*(k+.8))*l,0),(a*l,s*(.055+.1*k)*l,0)][::s],'e8f1ef')
    p.draw(name,0,0,0)


diesseits = Weg([ufer(i,1) for i in range(len(lauf))],.9)       # the quay on the side of the gate, with the river on its right


def stelle(weg, x, o):
    """The point of a quay nearest to x, o metres to its left, and its bearing."""
    s = weg.s[min(range(len(weg.p)),key=lambda i: abs(weg.p[i][0]-x))]
    return weg.at(s,o)


p = city_parts()
X, D, t = stelle(bank,-21.4,1.)
feuerschiff(Lot(p,X,D,wasser(D),t),5.)
X, D, t = stelle(diesseits,-9.9,-4.9)
kraweel(Lot(p,X,D,wasser(D),t),6.1)
fahrend = [(X,D,t,6.1)]
for x,o,l,m,masten,gesetzt,farbe,um in ((-15.8,-5.4,3.4,'Lohe',2,True,'2c2e33',0.),(-20.6,-4.4,3.3,'Lohe',2,True,'5a3424',0.),(-24.6,-3.,3.,'Leinen',1,True,'2f4a63',pi),
                                        (-28.6,-2.4,3.,'Lohe',2,False,'2c2e33',0.)):
    X, D, t = stelle(diesseits,x,o)
    gaffel(Lot(p,X,D,wasser(D),t+um),l,m,masten,gesetzt,farbe)
    fahrend += [(X,D,t+um,l)]*gesetzt
for x,l,masten,farbe,um in ((-7.6,2.5,1,'3c5a4c',pi),(-10.7,2.9,2,'2c2e33',0.),(-13.9,2.5,1,'5a3424',pi),(-17.,2.8,2,'2f4a63',0.),
                              (5.7,2.6,1,'5a3424',0.),(22.9,3.1,2,'3c5a4c',pi)):
    X, D, t = stelle(bank,x,.6)
    gaffel(Lot(p,X,D,wasser(D),t+um),l,'Lohe',masten,False,farbe)
p.draw('Museumshafen • Schiffe',0,0,0)
p = city_parts()
for x,o,l,streif,um in ((-14.2,-2.7,3.3,'2f5f86',0.),(7.6,-3.4,3.2,'8f3a2e',pi)):
    X, D, t = stelle(diesseits,x,o)
    fahrgastschiff(Lot(p,X,D,wasser(D),t+um),l,streif)
    if um:
        fahrend.append((X,D,t+um,l))
# A pontoon for the harbour tours, with its gangway.
X, D, t = stelle(diesseits,-14.4,-1.)
q = Lot(p,X,D,wasser(D),t)
q.block(0,0,.1,5.4,.9,.26,'Eiche')
q.block(1.6,.7,.4,.5,1.5,.05,'Eiche')
for i in range(5):
    q.vertical((i-2)*1.25,-.4,-.4,.62,.05,'Eiche',n=6)
p.draw('Fahrgastschiffe',0,0,0)
for i,(x,d,t,l) in enumerate(fahrend):
    kielwasser('Kielwasser',x,d,wasser(d),t,l)


def ruderboot(p, x, d, turn, l=1.5, farbe='Leinen', leute=2):
    """A rowing boat with its crew and the oars out."""
    q = Lot(p,x,d,WASSER-.05,turn)
    rumpf(q,l,.36*l,farbe,'Eiche',.62)
    for i in range(leute):
        u = (.16-.34*i)*l
        q.vertical(u,0,.05*l,.3*l,.06*l,wahl.choice(('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63')),.075*l,n=6)
        q.vertical(u,0,.3*l,.4*l,.036*l,wahl.choice(('ebad87','c1845a')),.045*l,n=6)
        q.vertical(u,0,.375*l,.42*l,.05*l,wahl.choice(('49342a','c9a279')),.03*l,n=6)
    for s in (-1,1):
        q.tube((.1*l,s*.1*l,.2*l),(-.12*l,s*.56*l,.05*l),.01*l,'Eiche',n=4)
        q.block(-.14*l,s*.6*l,.045*l,.05*l,.12*l,.014*l,'Eiche')


def achter(p, x, d, turn, l=5.4):
    """A rowing eight on its evening run along the ramparts."""
    q = Lot(p,x,d,WASSER-.05,turn)
    rings(q,[[(u*l*k,w*l*k,z) for u,w in ((-.5,0),(-.25,-.022),(.2,-.024),(.5,0),(.2,.024),(-.25,.022))] for z,k in ((-.05,.9),(.03,1.),(.09,1.))],'e2b04a')
    for i in range(9):
        u, s = (.3-.068*i)*l, 1 if i%2 else -1
        q.vertical(u,0,.05,.3,.06,'Leinen' if i else 'c8322f',.075,n=6)
        q.vertical(u,0,.3,.42,.036,'ebad87',.044,n=6)
        q.vertical(u,0,.39,.43,.05,wahl.choice(('49342a','c9a279','322a23')),.03,n=6)
        if i:
            q.tube((u,0,.2),(u-.16,s*1.02,.04),.012,'Leinen',n=4)
            q.block(u-.18,s*1.1,.04,.07,.2,.015,'c8322f')


def schwan(p, x, d, turn):
    q = Lot(p,x,d,WASSER-.05,turn,1.1)
    rings(q,[[(u+.17*k*cos(a),.085*k*sin(a),z) for a in (tau*i/8 for i in range(8))] for z,k,u in ((-.02,.8,0.),(.05,1.,0.),(.11,.8,-.03),(.16,.3,-.08))],'Leinen')
    q.tube((.12,0,.06),(.19,0,.22),.022,'Leinen',n=5)
    q.tube((.19,0,.22),(.25,0,.2),.02,'Leinen',.012,n=5)


p = city_parts()
for x,o,turn,farbe in ((-15.6,.9,.2,'8f3a2e'),(-10.8,-1.4,2.9,'Leinen'),(4.6,.6,-.3,'2f4a63'),(11.8,-1.6,2.7,'8f3a2e'),(23.,.4,.4,'Leinen')):
    ruderboot(p,x,graben(x)+o,turn,1.5,farbe)
x = 13.8
achter(p,x,graben(x)+1.5,atan2(graben(x+1)-graben(x-1),2.)+pi)
for x,o,turn in ((1.6,2.4,.4),(2.2,2.,.9),(7.8,-2.4,2.6),(-7.4,1.8,.2),(-7.9,1.3,.5),(18.6,-2.2,3.)):
    schwan(p,x,graben(x)+o,turn)
p.draw('Boote auf dem Stadtgraben',0,0,0)


def drehbrücke(p, x, d, turn, l):
    """The iron swing bridge of 1892: two bowed trusses on a round pier."""
    q = Lot(p,x,d,höhe(d),turn,stadt.size(d))
    q.block(0,0,.04,l,1.9,.1,'Asphalt')
    for s in (-1,1):
        def oben(t):
            return .3+.95*(1-abs(2*t-1)**2.2)
        n = 14
        for i in range(n):
            a, b = i/n, (i+1)/n
            A, B = (a-.5)*l, (b-.5)*l
            q.tube((A,s*.98,oben(a)),(B,s*.98,oben(b)),.045,'5d7f86',n=4)
            q.tube((A,s*.98,.08),(B,s*.98,.08),.05,'5d7f86',n=4)
            q.tube((A,s*.98,.08),(A,s*.98,oben(a)),.026,'5d7f86',n=4)
            q.tube((A,s*.98,.08 if i < n/2 else oben(a)),(B,s*.98,oben(b) if i < n/2 else .08),.02,'5d7f86',n=4)
    lathe(q,0,0,[(-1.4,1.1),(-.1,1.1),(-.02,1.2)],'Kaimauer',14)


def muk(q):
    """The concert hall of 1994: white walls above a glass foyer, with three of the strangers on the roof."""
    q.block(0,.4,1.25,8.6,6.,2.5,'Beton')
    q.block(0,.4,2.49,8.64,6.04,.1,'Putz weiß')
    for s in (-1,1):
        q.block(0,.4+s*3.,2.62,8.7,.1,.2,'Putz weiß')
        q.block(s*4.3,.4,2.62,.1,5.9,.2,'Putz weiß')
    # The hall itself stands above the roof, clad in ribbed metal.
    q.block(-.8,1.2,3.1,5.2,3.6,1.3,'Schiefer hell')
    for i in range(27):
        q.block(-.8+(i/26-.5)*5.2,-.62,3.1,.04,.05,1.3,'Granit')
    q.block(-.8,1.2,3.78,5.4,3.8,.08,'Putz weiß')
    for i in range(6):
        q.block(-2.6+.72*i,1.2,3.86,.42,2.4,.12,'cool')
    q.block(0,-2.9,1.02,8.2,.7,1.7,'cool')
    for i in range(21):
        q.block((i/20-.5)*8.1,-3.27,1.02,.045,.05,1.7,'Putz weiß')
        if i%3 == 1:
            q.block((i/20-.5)*8.1+.2,-3.262,.92,.32,.03,1.4,'honey')
    for z in (.7,1.34):
        q.block(0,-3.27,z,8.2,.05,.04,'Putz weiß')
    q.block(0,-3.05,1.96,9.2,1.5,.12,'Putz weiß')
    q.block(0,-3.9,.06,7.2,1.1,.12,'Granit')
    for i in range(5):
        q.vertical((i/4-.5)*8.4,-3.66,0.,1.9,.05,'Putz weiß',n=8)
    for s,b in ((pi/2,4.3),(-pi/2,4.3)):
        f = Lot(q,0,.4,0,s)
        for i in range(5):
            f.block((i-2)*1.05,-b-.01,1.5,.62,.03,1.1,'cool' if i%2 else 'honey')
    for i,m in enumerate(('b8543a','3f6a8f','c9a04a')):
        figur(q,-2.8+.7*i,-2.6,2.5,.72,m)
    for x,d,w in ((3.2,1.6,1.2),(2.9,2.7,1.),(3.2,.2,.8)):
        q.block(x,d,2.74,w,.7,.36,'Granit')


def schuppen(p, x, d, turn, w, l, h, m, dach):
    """A harbour shed with a low gable and rows of sliding doors."""
    k = stadt.size(d)
    q = Lot(p,x,d,höhe(d)-.02,turn,k)
    q.block(0,0,h/2-.2,w,l,h+.4,m)
    zadel(q,w,l,h,.2*w,dach,m,.1)
    for s in (-1,1):
        f = Lot(q,0,0,0,s*pi/2)
        for i in range(round(l/1.3)):
            u = (i+.5)*1.3-l/2
            f.block(u,-w/2-.01,.42*h,.84,.04,.76*h,'3f6a58' if i%2 else '7b4a34')
    fenster(q,0,-l/2,.3*h,.9,.6*h,'Putz weiß',2,'honey')


p = city_parts()
x, d = tor_at(-20.6,5.6)
muk(Lot(p,x,d,0.,DREH+.24))
plots.reserve(x,d,9.6,8.2,DREH+.24,fixed=True)
p.draw('Musik- und Kongresshalle',0,0,0)
p = city_parts()
k = min(range(len(lauf)),key=lambda i: abs(lauf[i][1]-36.5))
drehbrücke(p,*lauf[k][:2],atan2(norm[k][1],norm[k][0]),2*(lauf[k][2]+.9)/stadt.size(lauf[k][1]))
p.draw('Drehbrücke',0,0,0)
p = city_parts()
for x,o,l,m,dach in ((-27.2,5.,8.4,'Backstein','Schiefer hell'),(-32.,4.6,8.,'Backstein hell','Pfannen dunkel')):
    X, D, t = stelle(diesseits,x,o)
    schuppen(p,X,D,t-pi/2,3.4,l,1.5,m,dach)
p.draw('Hafenschuppen',0,0,0)


group('20  •  Linden, Kastanien und Weiden')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5b2f33','7c4043')])
twigs, wuchs = city_parts(), Random(1143)
stämme = []
linde, ahorn, weide, kastanie, birke, blutbuche = (0,1,2,3), (1,10,2,3), (5,6,7,8), (0,1,10,3), (10,3,4,7), (11,11,12,12)


def zweig(p, w, h, tint, n, blatt=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wuchs.uniform(-.4,.4), wuchs.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blatt)
        mid, t = base.lerp(tip,.52)+up*.1*h*blatt, side*w*blatt*wuchs.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wuchs.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wuchs.uniform(.35,1.05))
            e = q+(out*.3+side*wuchs.choice((-.42,.42))+up*wuchs.uniform(-.3,.24))*w*blatt
            s = (e-q).cross(up).normalized()*w*blatt*wuchs.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*blatt
            crowns.face([q,m-s,e,m+s],wuchs.choice(tint[1:] if u > -.1 else tint[:2]))


def baum(x, d, h, breit=1., tint=linde, äste=18, n=9, blatt=1., z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    stämme.append((x,d,.36*h*breit))
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(äste):
        t, a = (j+.5)/äste, 2.4*j+wuchs.uniform(-.2,.2)
        w = breit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wuchs.uniform(.16,.2)*(18/äste)**.36
        zweig(xyz(*c),k*breit,k,tint,n,blatt)
    span.finish()


def trauerweide(x, d, h, neigung=0., z=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+neigung*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        zweig(xyz(*c),.13*h,.1*h,weide,8)
    for j in range(90):
        a, w = 2.4*j+wuchs.uniform(-.2,.2), h*wuchs.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wuchs.choice(weide)
        for i in range(wuchs.randint(7,12)):
            e = q-up*.056*h+out*wuchs.uniform(-.006,.012)*h+side*wuchs.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            tint if i%3 else wuchs.choice(weide))
            q = e
    span.finish()


def wald():
    global twigs
    twigs.draw('Crown clusters • Äste',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def reihe(weg, s0, s1, schritt, o, h, **look):
    """Trees at an even distance along a street, o metres to its left."""
    s = s0
    while s < s1:
        x, d, _ = weg.at(s,o)
        if plots.fits(x,d,.8,.8):
            baum(x,d,h*wuchs.uniform(.88,1.12),**look)
        s += schritt*wuchs.uniform(.93,1.07)


# Along the quays of the town.
for s in range(7):
    x, d, _ = bank.at(bankstelle(-7.)+3.1*s,-2.5)
    baum(x,d,1.25*stadt.size(d),1.,linde,12,7,1.,höhe(d))
for i in range(9):
    X, D, _ = stelle(bank,4.2+2.5*i+wuchs.uniform(-.3,.3),-2.3)
    baum(X,D,wuchs.uniform(1.7,2.15),1.05,linde if i%3 else ahorn,14,8,1.,höhe(D))
wald()
for x in (-9.9,-13.2,-16.4):
    X, D, _ = stelle(diesseits,x,3.1)
    baum(X,D,1.7,.9,linde,14,8)
wald()
for x,o,h in ((-19.6,3.6,2.6),(-22.4,5.2,3.),(-25.4,7.6,3.),(-24.6,3.2,2.2),(-29.4,8.6,3.2),(-32.6,8.4,3.2)):
    X, D, _ = stelle(diesseits,x,o)
    baum(X,D,h,1.05,wuchs.choice((linde,kastanie,ahorn)),z=höhe(D)-.02)
wald()
for o in (-2.4,2.4):
    reihe(allee,3.4,30.,3.1,o,2.7)
    reihe(wall,3.6,34.,3.2,o*.9,2.5,tint=ahorn if o > 0 else linde)
wald()
reihe(haupt,6.4,14.,2.9,2.6,2.6)
reihe(gasse,6.,13.4,2.9,-2.2,2.6)
for u,v,h,t in ((11.6,.4,2.4,linde),(15.4,-1.4,2.8,kastanie),(19.,.6,2.5,linde),(23.2,-.6,2.9,ahorn),(27.,.8,2.7,linde),(-12.2,-3.4,2.3,linde),
                (-15.6,1.6,2.5,ahorn),(-15.,3.4,2.1,linde)):
    baum(*tor_at(u,v),h,1.05,t)
for u,v,h,t in ((23.4,8.2,2.5,linde),(25.8,6.4,2.8,kastanie)):
    baum(*tor_at(u,v),h,1.05,t)
wald()
# The ramparts on both sides of the square.
for u,v,h,t in ((12.4,-12.,2.9,kastanie),(16.2,-11.8,3.3,linde),(20.6,-12.4,3.1,blutbuche),(24.6,-12.,3.4,kastanie),(28.6,-11.4,3.3,linde),(14.2,-16.8,2.9,linde),
                (18.2,-17.4,3.2,ahorn),(22.8,-18.6,3.2,linde),(27.2,-19.4,3.4,kastanie),(-12.9,-11.4,2.8,linde),(-16.8,-11.2,3.2,kastanie),(-21.4,-10.6,3.1,ahorn),
                (-25.4,-12.2,3.4,linde),(-14.6,-17.4,2.9,ahorn),(-19.4,-17.2,3.2,blutbuche),(-24.2,-18.,3.2,linde),(-29.,-17.,3.4,kastanie)):
    baum(*tor_at(u,v),h,1.05,t,22,11,.88)
wald()
for x,h,n in ((-13.4,3.1,.1),(-19.,2.9,-.1),(9.4,3.1,-.1),(17.4,3.,.12),(25.4,3.1,0.)):
    trauerweide(x,graben(x)+weite(x)+1.5,h,n,-.12)
wald()
for u,v,h,t in ((-6.4,-38.6,2.5,linde),(-10.4,-40.,2.8,kastanie),(-14.8,-39.,3.,linde),(-18.6,-40.4,2.9,ahorn),(3.6,-38.8,2.5,linde),(8.,-40.2,2.8,ahorn),
                (12.6,-39.4,3.,kastanie),(17.2,-40.6,2.7,linde),(21.4,-39.2,3.,linde)):
    baum(*tor_at(u,v),h,1.05,t,20,10,.92)
wald()
for u in (-17.,-12.6,-8.2,5.6,10.4,15.2,20.):
    baum(*tor_at(u,-49.35),1.55,.92,linde,14,9)
wald()
for u,v,h,t in ((-6.6,-54.2,2.2,linde),(-10.2,-55.2,2.7,kastanie),(-13.8,-54.,2.4,linde),(-17.4,-55.,2.8,ahorn),(-20.6,-53.8,2.6,linde),(3.9,-55.2,2.3,linde),
                (7.4,-54.4,2.6,kastanie),(11.2,-55.2,2.5,linde),(14.6,-54.4,2.7,ahorn),(18.4,-55.2,2.6,linde)):
    baum(*tor_at(u,v),h,1.05,t,24,13,.8)
wald()


group('21  •  Lübecker, Verkehr und Licht')
r, lichter = Random(1158), []
def laterne(p, x, d, z=0., h=1.3, arme=1, watt=0.):
    """A cast-iron lamp post with a lantern on every arm."""
    p.vertical(x,d,z,z+.18,.055,'Gusseisen',.03,n=6)
    p.vertical(x,d,z+.18,z+h,.021,'Gusseisen',n=5)
    for i in range(arme):
        a = tau*i/arme+.4
        u, v = (x+.2*cos(a),d+.2*sin(a)) if arme > 1 else (x,d)
        if arme > 1:
            p.tube((x,d,z+h-.06),(u,v,z+h),.015,'Gusseisen',n=4)
        lathe(p,u,v,[(z+h,.036),(z+h+.14,.066)],'opal',4,pi/4)
        lathe(p,u,v,[(z+h+.14,.085),(z+h+.21,.012)],'Gusseisen',4,pi/4)
    if watt:
        lichter.append(((x,d,z+h-.08),watt))


def am_weg(p, weg, orte, o, h=1.35, watt=1.4, arme=1, z=0.):
    for s in orte:
        # Move on until the lantern stands clear of the crowns.
        s = next((q for q in (s,s+.7,s-.7,s+1.4,s-1.4) if all(hypot(weg.at(q,o)[0]-x,weg.at(q,o)[1]-d) > r for x,d,r in stämme)),s)
        x, d, _ = weg.at(s,o)
        laterne(p,x,d,z,h,arme,watt)


p = city_parts()
for o in (-1.72,1.72):
    am_weg(p,zufahrt,(8.2,14.2,20.4,26.6,32.4),o,1.5,2.)
am_weg(p,haupt,(4.6,9.4,14.4,19.6,25.,30.),1.75,1.5,2.)
am_weg(p,gasse,(4.4,9.2,14.2,18.6,23.2,28.6,34.),-1.4,1.4,1.7)
am_weg(p,quere,(14.,19.6,24.8,38.6,43.8,49.4,55.),1.6,1.45,1.8)
am_weg(p,allee,(5.,11.4,17.8,24.),-1.75,1.4,1.6)
am_weg(p,wall,(5.2,11.8,18.4,25.),1.5,1.4,1.6)
for v in (-18.8,-13.2,-7.2):
    for s in (-1,1):
        laterne(p,*tor_at(s*.98,v),0.,1.05,1,1.1)
for x in (-9.2,-12.2,-15.4,-18.8,-22.6):
    X, D, _ = stelle(diesseits,x,.75)
    laterne(p,X,D,höhe(D),1.2,1,1.4)
for s in range(9):
    x, d, _ = bank.at(bankstelle(-7.)+2.7*s,-.8)
    laterne(p,x,d,höhe(d),1.1*stadt.size(d),1,1. if s%3 < 2 else 0.)
for i,x in enumerate((5.4,10.,14.8,19.6,24.)):
    X, D, _ = stelle(bank,x,-.8)
    laterne(p,X,D,höhe(D),1.15,1,0. if i in (1,3) else 1.3)
for x in (-31.,-20.6,-11.8,6.6,13.4,20.4):
    laterne(p,x,graben(x)+weite(x)+3.3,0.,1.2,1,1.2 if abs(x) < 21 else 0.)
for s in (-1,1):
    for v in (-4.95,1.65):
        X, D, _ = puppen.point(s*1.5,v)
        laterne(p,X,D,deck(v),1.3,1,1.4)
    X, D, _ = holsten.point(s*1.6,-3.4)
    laterne(p,X,D,deck_h(-3.4),1.2,1,1.4 if s < 0 else 0.)
p.draw('Laternen',0,0,0)
for (x,d,z),k in lichter:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Lübeck • Licht',xyz(x,d,z),32.*k,.1,'ffc47c').visible_glossy = False


# --- Traffic
farben = ('c9ccd0','2b2f36','8f2f2a','ece8e0','37536e','6e7377','b8a06a','4f6a58','d8d4ca','7a1f24')
def auto(weg, s, o, um=False, z=.05, l=1.14):
    x, d, t = weg.at(s,o)
    saloon('Auto',x,d,z-tyre_offset(l),l,t+(pi if um else 0.),r.choice(farben))


def bus(p, x, d, z, turn, l=3.1, farbe='Leinen', streif='2f6f9f'):
    q, b = Lot(p,x,d,z,turn), .24*l
    q.block(0,0,.2*l,l,b,.27*l,farbe)
    q.block(0,0,.235*l,l*.99,b*1.01,.1*l,'cool')
    for i in range(7):
        q.block((i/6-.5)*.95*l,0,.235*l,.02*l,b*1.02,.11*l,farbe)
    q.block(0,0,.11*l,l*.995,b*1.012,.035*l,streif)
    q.block(-.05*l,0,.345*l,.5*l,.6*b,.03*l,'d8d5cd')
    for u in (-.31,.31):
        for s in (-1,1):
            q.tube((u*l,s*.4*b,.055*l),(u*l,s*.52*b,.055*l),.055*l,'Gusseisen',n=9)
    for s in (-1,1):
        q.block(.5*l,s*.36*b,.12*l,.012*l,.14*b,.03*l,'opal')
        q.block(-.5*l,s*.38*b,.13*l,.012*l,.1*b,.03*l,'b43020')


for s,o,um in ((6.2,-.64,False),(19.6,-.64,False),(4.4,.64,True),(12.6,.64,True),(26.4,.64,True)):
    auto(zufahrt,s,o,um)
for s,o,um in ((6.4,-.66,False),(16.4,-.66,False),(22.6,-.66,False),(12.4,.66,True),(20.4,.66,True),(29.,.66,True)):
    auto(haupt,s,o,um)
for s,o,um in ((8.,-.42,False),(20.,-.42,False),(30.,.42,True)):
    auto(gasse,s,o,um,.045)
for s,o,um in ((6.,-.58,False),(14.8,.58,True),(24.,-.58,False)):
    auto(allee,s,o,um,.04)
for s,o,um in ((8.4,-.5,False),(17.,.5,True),(26.,-.5,False)):
    auto(wall,s,o,um,.04)
for s,o,um in ((14.4,-.56,False),(21.2,.56,True),(27.6,-.56,False),(40.6,.56,True),(44.2,-.56,False),(52.6,.56,True),(56.4,-.56,False)):
    auto(quere,s,o,um,.045)
p = city_parts()
for weg,s,o,um,l,f,k in ((haupt,9.4,-.66,False,3.,'Leinen','2f6f9f'),(haupt,25.6,-.66,False,3.,'Leinen','2f6f9f'),(zufahrt,20.6,.64,True,3.,'Leinen','2f6f9f'),
                         (allee,10.6,-.6,False,3.3,'c8322f','Leinen'),(allee,20.,.6,True,3.3,'e2c25a','37536e'),(quere,46.8,.58,True,2.9,'Leinen','2f6f9f')):
    x, d, t = weg.at(s,o)
    bus(p,x,d,.05,t+(pi if um else 0.),l,f,k)
p.draw('Busse',0,0,0)


# --- People
sommer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
wege = [(*tor_at(r.uniform(-.55,.55),r.uniform(-19.6,-3.)),.012,r.choice((1,2,2,3))) for _ in range(17)]
wege += [(*tor_at(r.uniform(-5.6,5.6),r.uniform(-4.1,-2.9)),.0,r.choice((2,2,3,3))) for _ in range(9)]
wege += [(*tor_at(r.choice((-1,1))*r.uniform(2.6,5.4),r.uniform(-16.,-5.4)),-.02,r.choice((1,2,2,3))) for _ in range(12)]
wege += [(*tor_at(r.uniform(-.5,.5),r.uniform(-1.4,1.6)),.0,2) for _ in range(2)]
wege += [(*tor_at(r.uniform(-13.4,-10.3),r.uniform(-1.2,9.6)),.0,r.choice((1,2,2,3))) for _ in range(16)]
wege += [(*tor_at(r.uniform(6.6,8.),r.uniform(-1.,3.)),.0,r.choice((1,2,2))) for _ in range(5)]
wege += [(*tor_at(r.uniform(8.,26.),r.uniform(4.7,5.)),.02,r.choice((1,2,2,3))) for _ in range(9)]
wege += [(*tor_at(r.uniform(6.1,6.5),r.uniform(3.4,10.)),.0,r.choice((1,2,2,3))) for _ in range(5)]
wege += [(*tor_at(r.uniform(22.2,24.4),r.uniform(5.2,11.)),.0,r.choice((2,2,3))) for _ in range(6)]
for weg,o,n,z in ((zufahrt,1.75,15,.02),(haupt,1.75,8,.02),(gasse,1.35,8,.02),(quere,1.6,16,.02),(allee,1.65,5,.02),(wall,1.45,5,.02)):
    for _ in range(n):
        x, d, _ = weg.at(r.uniform(3.,weg.lang-3.),r.choice((-1,1))*(o+r.uniform(-.15,.2)))
        if plots.fits(x,d,.3,.3) and not SÜD[0]-.4 < -sin(-DREH)*x+cos(DREH)*d < SÜD[1]+.4:
            wege.append((x,d,z,r.choice((1,1,2,2,3))))
for _ in range(13):
    v, s = r.uniform(-5.6,5.6), r.choice((-1,1))
    wege.append((*puppen.point(s*r.uniform(1.5,1.75),v)[:2],deck(v),r.choice((1,2,2))))
for _ in range(20):
    x, d, _ = diesseits.at(diesseits.s[0]+r.uniform(52.,74.),r.uniform(.6,3.))
    wege.append((x,d,höhe(d),r.choice((1,2,2,3))))
for _ in range(14):
    x, d, _ = bank.at(bankstelle(-7.)+r.uniform(0.,16.),-r.uniform(.5,2.4))
    wege.append((x,d,höhe(d),r.choice((1,2))))
for _ in range(14):
    x, d, _ = stelle(bank,r.uniform(3.,26.),-r.uniform(.5,3.2))
    wege.append((x,d,höhe(d),r.choice((1,2,2,3))))
for _ in range(16):
    x = r.choice((r.uniform(-22.,-6.),r.uniform(3.,22.)))
    wege.append((x,graben(x)+weite(x)+2.7+r.uniform(-.25,.25),.0,r.choice((1,2,2))))
strollers('Lübecker',9,wege,sommer,.38)


def schirm(p, x, d, m='Leinen', s=.56, h=.92):
    p.vertical(x,d,0.,h,.018,'Gusseisen',n=4)
    lathe(p,x,d,[(h-.2,s),(h-.15,s),(h,.03)],m,8,pi/8,caps=False)


def tisch(p, x, d, a):
    q = Lot(p,x,d,0.,a)
    q.vertical(0,0,0,.18,.02,'Gusseisen',n=4)
    q.vertical(0,0,.17,.19,.14,'Leinen',n=8)
    for s in (-1,1):
        q.block(s*.25,0,.1,.12,.12,.02,'Eiche')
        q.block(s*.3,0,.17,.02,.12,.14,'Eiche')


p = city_parts()
for u,v in [(-13.2+1.05*i+.3*(j%2),5.6+1.15*j) for i in range(3) for j in range(4)]+[(9.6+1.1*i,5.05) for i in range(4)]:
    x, d = tor_at(u,v)
    schirm(p,x,d,r.choice(('Leinen','c8322f','Leinen','3f6a58')))
    tisch(p,x-.04,d-.06,r.uniform(0,3))
    tisch(p,x+r.choice((-.5,.5)),d+r.uniform(-.2,.2),r.uniform(0,3))
x, d = tor_at(-13.,3.6)
q = Lot(p,x,d,0.,DREH)
q.block(0,0,.5,1.5,1.1,1.,'3f6a58')
q.block(0,-.56,.62,1.2,.03,.42,'honey')
frieze(q,0,0,[(1.,1.8,1.4),(1.06,1.8,1.4),(1.42,.3,.1)],'Schiefer hell')
p.draw('Straßencafé',0,0,0)
def fahne(name, x, d, z, l, spalten=20, zeilen=12):
    """The flag of the city, white over red with the double eagle. It moves in the app like the kit's flags."""
    adler = {(9,1),(11,1),(10,2),(8,2),(12,2),(9,2),(11,2),(7,3),(8,3),(9,3),(10,3),(11,3),(12,3),(13,3),(7,4),(9,4),(10,4),(11,4),(13,4),(10,5),(9,5),(11,5)}
    b, k = city_parts(), zeilen+1
    def punkt(i, j):
        u, v = i/spalten, j/zeilen
        welle = sin(u*8.3+.69*v)+.26*sin(u*15.1-v*1.3)
        return l*(.942+.024*welle)*u, .138*l*u*welle, -l*(v*.64+u*(.1+.08*welle))
    vs = [punkt(i,j) for i in range(spalten+1) for j in range(k)]
    ton = {(i,j): 'Gusseisen' if (i,j) in adler else 'f6f1e6' if j < zeilen/2 else 'c8322f' for i in range(spalten) for j in range(zeilen)}
    for m in ('f6f1e6','c8322f','Gusseisen'):
        b.add(vs,[(i*k+j,i*k+j+1,i*k+k+j+1,i*k+k+j) for (i,j),n in ton.items() if n == m],m)
    ob = b.draw(name,x,d,z,.1)
    ob['breeze'] = 1.


p = city_parts()
masten = [tor_at(-7.4,-3.9),tor_at(7.,-3.9)]
for x,d in masten:
    p.vertical(x,d,0.,3.7,.03,'Leinen',.018,n=6)
    lathe(p,x,d,[(3.7,.03),(3.76,.05),(3.82,.01)],'Gold',6)
p.draw('Fahnenmasten',0,0,0)
for x,d in masten:
    fahne('Fahne • Hansestadt Lübeck',x+.03,d,3.62,1.2)


# --- Floodlights
def strahler(name, von, auf, watt, größe=.6, ton='ffcf96'):
    lamp(name+' • Strahler',xyz(*von),watt,größe,ton,xyz(*auf))


for u,v,U,W,watt in ((-6.7,-6.2,-4.3,4.6,190.),(-1.9,-5.9,-3.4,4.4,150.),(0.,-5.2,0.,5.4,110.),(1.9,-5.9,3.4,4.4,150.),(6.7,-6.2,4.3,4.6,190.)):
    # On masts, so that the light falls on the brick and not on the lawn.
    strahler('Holstentor',(*tor_at(u,v),1.5),(*tor_at(U,-1.8),W),watt,.9)
for u in (8.3,14.2,20.2):
    strahler('Salzspeicher',(*tor_at(u,2.4),.2),(*tor_at(u+.4,5.2),2.8),70.)
