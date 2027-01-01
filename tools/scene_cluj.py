"""Cluj-Napoca. St Michael's Church on Piața Unirii from the Cetățuia hill, below the long ridge of Feleac.

The view looks south-east. Steps lead down to the Elisabeta footbridge over the Someșul Mic, a lane climbs
between tiled roofs to the square, and behind the church the city runs up the slopes to the forest."""
from math import acos, atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 14., 210., 4.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, color, foliage

plots = Plots()
zar = Random(1902)
apa = -1.

for name,tone,shade in (
        ('Tencuială crem','f4e4c4','d9c39a'), ('Tencuială ocru','e8bf78','c79650'), ('Tencuială galbenă','f2d592','d5ad60'),
        ('Tencuială roz','e2ae9a','c18672'), ('Tencuială verde','cbd4b6','a2ab8b'), ('Tencuială gri','d9d2c7','b4aa9c'),
        ('Tencuială albă','f8f1e3','dccfb9'), ('Tencuială albastră','c2ced2','95a5ac'), ('Tencuială cărămizie','cf8468','a85f49'),
        ('Stuc','fbf4e6','e4d8c3'), ('Granit','a39a8f','81776d'), ('Granit deschis','cfc6b9','aa9f91'),
        ('Dale','bfb4a6','988c7e'), ('Caldarâm','948a80','70665d'), ('Asfalt','6d6a6c','545154'), ('Iarbă','86994f','5d7539')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Piatră','b5ac9b','847a69'), ('Piatră albă','ddd6c7','b2a895'), ('Piatră de râu','a59d92','777067')):
    city_bond(surface(name,tone,.74,texture=(shade,(2.6,2.8,3.1),.015)),True)
surface('Cioplitură','e6dfd0',.7,texture=('bdb4a1',(2.6,2.8,3.1),.012))
for name,tone,shade in (('Țiglă','b1593f','7a382a'), ('Țiglă închisă','8e4635','5c2d26'), ('Țiglă deschisă','c27a56','93503a'),
                        ('Țiglă veche','9f6a55','6a4337'), ('Țiglă brună','815647','553832'), ('Țiglă biserică','8d5b47','5f3b31'),
                        ('Ardezie','656c74','454c55')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.1)
surface('Cupru','86ab98',.5,.2,('557766',(3.1,3.3,1.4),.012))
surface('Tablă','6f7a7e',.45,.35,('505a60',(3.,3.,1.4),.01))
surface('Bronz','66563f',.42,.5,('3c3226',(3.,3.,2.),.012))
surface('Aur','edbd5a',.3,.65)
surface('Fier','2f3a3a',.45,.35)
surface('Fier verde','5d766c',.5,.3)
surface('Lemn','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Pânză','fbf3e0',.7)
surface('Glob','ffe2a8',.3,glow=5.)
surface('Cadran','fff2d4',.42,glow=.47)
surface('Cruce','ffcf57',.34,.51,glow=.38)
tigle = ('Țiglă','Țiglă închisă','Țiglă deschisă','Țiglă veche','Țiglă brună','Țiglă')
tencuieli = ('Tencuială crem','Tencuială ocru','Tencuială galbenă','Tencuială roz','Tencuială gri','Tencuială verde',
             'Tencuială crem','Tencuială albastră','Tencuială albă','Tencuială cărămizie')


class Loc(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Loc) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def soft(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


# --- The map -----------------------------------------------------------------------------
# The old town lies square to the church. u runs south and v east, from the west door.
door, grid = (3.3,-.35), .86


def oras(u, v):
    return door[0]+cos(grid)*u-sin(grid)*v, door[1]+sin(grid)*u+cos(grid)*v


def harta(x, d):
    """The way back, from the scene to (u, v)."""
    x, d = x-door[0], d-door[1]
    return cos(grid)*x+sin(grid)*d, cos(grid)*d-sin(grid)*x


def mijloc(x):
    """The middle of the Someșul Mic. It comes in at the lower right and leaves behind the old town."""
    return -30.-.33*x+.42*soft(-x-8.,3.)


def mal(x, o):
    """A line along the river, o metres from the middle and positive on the town's side."""
    t = (mijloc(x+.1)-mijloc(x-.1))/.2
    return mijloc(x)+o*sqrt(1+t*t)


def ulita(d):
    """The middle of the lane from the footbridge to the corner of the square."""
    return 2.3+.09*(d+26.6)+.3*sin((d+26.6)*.25)


def margine(x):
    """Where the modelled old town ends and the wider city begins."""
    x -= door[0]
    return min((13.4-cos(grid)*x)/sin(grid),(22.2+sin(grid)*x)/cos(grid))


def deal(x, d):
    """The slope of Cetățuia above the road on the near bank."""
    return .02+.062*soft(mal(x,-6.4)-d,.5)


def panglica(p, xs, lo, hi, z, m, sub=1):
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


group('09  •  Someșul Mic')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b5650'), color('7a9d86')


def unda(i, j):
    x = -62.+i*.3
    d = mal(x,-2.6+5.2*j/30)
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    h = .011*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d)
    return xyz(x,d,apa+h)


grid_mesh('Someșul Mic',414,30,unda,'Fjord')
maluri = [-62.+.8*i for i in range(156)]
p = city_parts()
for a,b in zip(maluri,maluri[1:]):
    for s in (-1,1):
        q = [(x,mal(x,s*o),z) for x,o,z in ((a,2.35,apa-.4),(b,2.35,apa-.4),(b,2.35,-.62),(a,2.35,-.62))]
        p.face(q if s > 0 else q[::-1],'Piatră de râu')
        q = [(x,mal(x,s*o),-.62) for x,o in ((a,2.35),(b,2.35),(b,2.6),(a,2.6))]
        p.face(q if s > 0 else q[::-1],'Granit deschis')
p.draw('Cheiuri',0,0,0)
p = city_parts()
for a,b in zip(maluri,maluri[1:]):
    for s in (-1,1):
        q = [(x,mal(x,s*o),z) for x,o,z in ((a,2.6,-.62),(b,2.6,-.62),(b,3.6,0.),(a,3.6,0.))]
        p.face(q if s > 0 else q[::-1],'Iarbă')
p.draw('Bank',0,0,0)
p = city_parts()
panglica(p,maluri,lambda x: mal(x,3.6),lambda x: max(margine(x),mal(x,4.2)),0.,'Caldarâm',6)
panglica(p,maluri,lambda x: mal(x,-5.4),lambda x: mal(x,-3.6),0.,'Asfalt')
p.draw('Road bed',0,0,0)


def coasta(i, j):
    x = -46.+.75*i
    d = mal(x,-5.4)-.7*j
    return xyz(x,d,deal(x,d))


grid_mesh('Castle hill',120,84,lambda i,j: coasta(i,84-j),'Iarbă')


group('10  •  Biserica Sfântul Mihail')


def ogiva(u, z, w, h, n=5, k=1.):
    """Outline of a pointed opening with its sill at z. k is the radius of the arcs in widths."""
    r = k*w
    a = acos((r-w/2)/r)
    s = z+h-r*sin(a)
    right = [(u+w/2-r+r*cos(a*i/n),s+r*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def geam(f, u, y, z, w, h, m, n=5, k=1.):
    f.face([(a,y,b) for a,b in ogiva(u,z,w,h,n,k)],m)


def chenar(f, u, y, z, w, h, b, e, m, n=5, k=1.):
    """A moulding of width b around a pointed opening, standing e out of the wall."""
    lines = [o[1:]+o[:1] for o in (ogiva(u,z,w,h,n,k),ogiva(u,z,w+2*b,h+1.5*b,n,k))]
    n = len(lines[0])
    f.add([(a,y-s,c) for line,s in ((0,0.),(0,e),(1,e),(1,0.)) for a,c in lines[line]],
          [(q*n+j,(q+1)*n+j,(q+1)*n+j+1,q*n+j+1) for q in range(3) for j in range(n-1)],m)


def fereastra_gotica(f, u, y, z, w, h, glass='smoke', m='Cioplitură', k=1., lights=2):
    """A traceried window: glass, mullions, a wheel in the head and a hood mould."""
    geam(f,u,y-.012,z,w,h,glass,5,k)
    chenar(f,u,y,z,w,h,.07,.06,m,5,k)
    f.block(u,y-.03,z-.03,w+.2,.1,.06,m)
    foot = h-.8*w*k**.5
    for i in range(1,lights):
        f.block(u+(i/lights-.5)*w,y-.026,z+foot/2,.03,.028,foot,m)
    archivolt(f,u,y-.04,z+foot+.2*w,.17*w,.17*w,.035,.03,m,10,0,2*pi)
    if lights >= 3:
        for s in (-1,1):
            archivolt(f,u+s*.248*w,y-.035,z+foot-.021*w,.235*w,.253*w,.026,.019,m,8)
        for i in range(6):
            a=i*pi/3
            f.tube((u,y-.063,z+foot+.2*w),(u+.173*w*cos(a),y-.063,z+foot+(.2+.173*sin(a))*w),
                   .012,m,n=4)


def contrafort(f, u, y, w, trepte, m, slope=1.1):
    """A buttress on the wall v = y. trepte lists (height, projection) from the ground up."""
    o = [(y,0.),(y-trepte[0][1],0.)]
    for (h,e),(_,g) in zip(trepte,[*trepte[1:],(0.,0.)]):
        o += [(y-e,h),(y-g,h+slope*(e-g))]
    n = len(o)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in o],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def pinaclu(t, x, y, z, w, h, m='Cioplitură'):
    t.block(x,y,z+.21*h,w,w,.42*h,m)
    frieze(t,x,y,[(z+.42*h,1.35*w,1.35*w),(z+.47*h,1.35*w,1.35*w),(z+.5*h,.8*w,.8*w),(z+.95*h,.14*w,.14*w)],m)
    lathe(t,x,y,[(z+.93*h,.1*w),(z+.965*h,.26*w),(z+h,.06*w)],m,5)


def sa(q, w, l, h, rise, m, wall, over=.1, verge=.05, trim='Stuc'):
    """A gabled roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.05),(s*A,s*-B,e-.05),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.05),(s*A,0,top-.05),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def disc(q, u, v, w, r, m, n=16):
    q.face([(u+r*cos(2*pi*i/n),v,w+r*sin(2*pi*i/n)) for i in range(n)],m)


def cadran(f, y, z, r):
    """A clock face at half past seven."""
    disc(f,0,y-.012,z,r,'Fier')
    disc(f,0,y-.02,z,.88*r,'Cadran')
    for i in range(12):
        a=i*pi/6
        f.tube((.69*r*cos(a),y-.031,z+.69*r*sin(a)),
               (.84*r*cos(a),y-.031,z+.84*r*sin(a)),.011,'Fier',n=4)
    for a,l,w in ((-.5*pi,.7*r,.024),(-.77*pi,.45*r,.034)):
        f.face([(l*t*cos(a)+s*w*sin(a),y-.028,z+l*t*sin(a)-s*w*cos(a)) for t,s in ((0,-1),(1,-1),(1,1),(0,1))][::-1],'Fier')


def turn(t):
    """The tower of 1837-1862 on the north side: four storeys, gables with clocks and a stone spire."""
    for z0,z1,w,m in ((0.,2.4,1.5,'Piatră albă'),(2.4,4.7,1.42,'Piatră albă'),(4.7,6.4,1.34,'Piatră albă'),(6.4,8.8,1.26,'Piatră albă')):
        t.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
        frieze(t,0,0,[(z1-.1,w+.06,w+.06),(z1-.04,w+.2,w+.2),(z1+.03,w+.2,w+.2),(z1+.1,w,w)],'Cioplitură')
    t.block(0,0,.14,1.66,1.66,.28,'Piatră')
    for k in range(4):
        f = Loc(t,0,0,0,k*pi/2)
        for s in (-1,1):
            contrafort(f,s*.66,-.74,.2,((2.25,.3),(4.5,.24),(6.2,.17),(7.9,.09)),'Piatră albă')
        fereastra_gotica(f,0,-.71,2.75,.46,1.6,'cool')
        for u in (-.32,0.,.32):
            geam(f,u,-.683,5.05,.2,.95,'reveal',4)
            chenar(f,u,-.67,5.05,.2,.95,.045,.05,'Cioplitură',4)
        for u in (-.23,.23):
            geam(f,u,-.643,6.75,.32,1.35,'reveal',5,1.2)
            chenar(f,u,-.63,6.75,.32,1.35,.055,.06,'Cioplitură',5,1.2)
            for i in range(5):
                f.block(u,-.65,6.9+.18*i,.3,.03,.03,'Tablă')
        # A steep gable stands over the bell openings and carries the clock.
        polygon(f,[(-.62,8.1),(.62,8.1),(0,9.75)],-.7,.1,'Piatră albă')
        for s in (-1,1):
            q = [(s*.68,8.08),(s*.56,8.08),(0,9.62),(0,9.86)]
            polygon(f,q if s < 0 else q[::-1],-.74,.16,'Cioplitură')
        cadran(f,-.7,8.52,.25)
        for i in range(1,5):
            for s in (-1,1):
                f.block(s*.66*(1-i/5),-.66,8.08+1.78*i/5+.05,.08,.08,.08,'Cioplitură')
        lathe(f,0,-.66,[(9.8,.03),(9.88,.09),(9.95,.03),(10.02,.06),(10.06,.01)],'Cioplitură',6)
    for i in (-1,1):
        for j in (-1,1):
            pinaclu(t,i*.6,j*.6,8.4,.2,1.95)
    lathe(t,0,0,[(8.8,.62),(9.0,.6),(12.2,.035)],'Cioplitură',8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        for i in range(7):
            z = 9.35+.4*i
            r = .6*(12.3-z)/3.3
            t.block(r*cos(a),r*sin(a),z,.07,.07,.09,'Piatră albă')
    lathe(t,0,0,[(12.12,.05),(12.2,.12),(12.3,.12),(12.36,.04)],'Cioplitură',8)
    t.block(0,0,12.62,.054,.054,.6,'Cruce')
    t.block(0,0,12.7,.383,.046,.051,'Cruce')


def cor(c, u, w, v0, v1, v2, h, ridge, glass):
    """A choir with five sides of an octagon at its end."""
    a = w/2
    plan = [(u-a,v0),(u+a,v0),(u+a,v1),(u+.42*a,v2),(u-.42*a,v2),(u-a,v1)]
    rings(c,[[(p,q,z) for p,q in plan] for z in (0.,h)],'Piatră')
    out = [(u+(p-u)*(1+.13/a),v0 if q == v0 else q+.12) for p,q in plan]
    rings(c,[[(p,q,h-.1) for p,q in out],[(p,q,h) for p,q in out],
             [(u+(p-u)*.02,v0 if q == v0 else v1-.1+.01*(q-v1),ridge) for p,q in plan]],'Țiglă biserică')
    for (p,q),(r,s) in zip(plan[1:],plan[2:]+plan[:1]):
        L = hypot(r-p,s-q)
        f = Loc(c,(p+r)/2,(q+s)/2,0.,atan2(s-q,r-p))
        n = max(1,round(L/1.1))
        for i in range(n):
            o = ((i+.5)/n-.5)*L
            fereastra_gotica(f,o,0.,.55,min(.36,.5*L),h-.85,glass)
        for i in range(n):
            contrafort(f,(i/n-.5)*L,0.,.17,((.8,.32),(h-.45,.2)),'Piatră')


p = city_parts()
c = Loc(p,*door,0.,grid,.91)
perete, creasta = 2.5, 5.8
c.block(0,4.1,perete/2,3.9,8.2,perete,'Piatră')
c.block(0,4.1,.13,4.04,8.34,.26,'Piatră de râu')
c.block(0,4.12,perete-.06,4.1,8.3,.12,'Cioplitură')
sa(Loc(c,0,4.1,0.,pi/2),8.2,3.9,perete,creasta-perete,'Țiglă biserică','Piatră',.16,-.06,'Cioplitură')
for s in (-1,1):
    q = [(s*2.12,perete-.1),(s*1.9,perete-.1),(0,creasta-.07),(0,creasta+.21)]
    polygon(c,q if s < 0 else q[::-1],-.08,.2,'Cioplitură')
c.block(0,.02,creasta+.37,.05,.05,.42,'Cioplitură')
c.block(0,.02,creasta+.43,.24,.05,.05,'Cioplitură')
# The west front, with the coats of arms of Sigismund over the door.
for k,(w,h) in enumerate(((1.24,1.62),(1.06,1.5),(.88,1.38))):
    chenar(c,0,.02*k,.1,w-.18,h-.12,.09,.16-.05*k,'Cioplitură',6)
geam(c,0,-.014,.1,.72,1.16,'Lemn',6)
c.block(0,-.03,.62,.03,.03,1.,'Fier')
for u,h in ((-.26,1.78),(0.,1.9),(.26,1.78)):
    polygon(c,[(u-.09,h-.1),(u,h-.2),(u+.09,h-.1),(u+.09,h+.08),(u-.09,h+.08)],-.05,.06,'Cioplitură')
for i in range(3):
    c.block(0,-.24-.12*i,.09-.035*i,1.7+.2*i,.2,.05,'Granit deschis')
fereastra_gotica(c,0,0.,2.12,1.06,1.86,'cool',lights=4)
for s in (-1,1):
    contrafort(c,s*.86,0.,.24,((1.6,.46),(2.9,.32),(3.6,.16)),'Piatră')
    contrafort(c,s*1.86,0.,.24,((1.3,.4),(2.25,.26)),'Piatră')
    fereastra_gotica(c,s*1.38,0.,.75,.4,1.35,'smoke')
    geam(c,s*.42,-.012,4.25,.16,.42,'reveal',4)
geam(c,0,-.012,4.7,.16,.42,'reveal',4)
for s in (-1,1):
    f = Loc(c,s*1.95,0.,0.,s*pi/2)
    for i in range(5):
        v = .9+1.6*i
        if s < 0 and i == 1:
            continue                     # the tower stands here
        fereastra_gotica(f,s*v,0.,.6,.62,1.66,('smoke','cool','curtain')[i%3],lights=3)
    for i in range(6):
        if not (s < 0 and i == 1):
            contrafort(f,s*(.1+1.6*i),0.,.22,((1.05,.44),(2.1,.28)),'Piatră')
    # Two rows of small dormers air the roof.
    for z,n in ((perete+.75,5),(perete+1.7,4)):
        out = 1.95*(creasta-z)/(creasta-perete)
        for i in range(n):
            v = s*(.95+1.6*i+(0. if n == 5 else .8))
            f.add([(v-.13,1.95-out-.1,z-.12),(v+.13,1.95-out-.1,z-.12),(v,1.95-out-.1,z+.2),(v,1.95-out+.22,z+.2)],
                  [(0,1,2),(1,3,2),(0,2,3)],'Țiglă brună')
cor(c,0.,1.9,8.2,10.45,11.35,perete,4.6,'cool')
for s in (-1,1):
    cor(c,s*1.45,.94,8.2,9.2,9.75,2.05,3.2,'smoke')
c.block(-1.7,10.3,.55,1.1,1.1,1.1,'Piatră')
frieze(c,-1.7,10.3,[(1.1,1.3,1.3),(1.16,1.3,1.3),(1.75,.1,.1)],'Țiglă brună')
turn(Loc(c,-2.66,2.5,0.,0.,.975))
p.draw('Biserica Sfântul Mihail',0,0,0)
plots.reserve(*c.point(-.5,5.6)[:2],5.9,11.5,grid,fixed=True)


group('11  •  Case')
geamuri = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')
pod = ('cool','smoke','honey','cool','amber')


def fereastra(f, u, y, z, w, h, trim, detail):
    """A casement in the wall v = y."""
    k = .03
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],zar.choice(geamuri))
    if detail > 1:
        f.block(u,y-.034,z-.045,w+.12,.068,.035,trim)
        f.block(u,y-.034,z+h+.05,w+.1,.068,.04,trim)
        f.block(u,y-.028,z+h/2,.02,.014,h,trim)
        f.block(u,y-.028,z+.64*h,w,.014,.02,trim)


def lucarna(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.4*w
    back, far_ = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.94*f),(u-.33*w,v-.012,z+.94*f)],zar.choice(pod))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.04, z+f-.03
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,far_,z+crest+.02),(u,v-.05,z+crest+.02)],roof)
    q.face([(u,v-.05,z+crest+.02),(u,far_,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],roof)


def cos_fum(q, u, v, z0, z1, w=.16):
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,zar.choice(('Tencuială albă','Tencuială gri','brick','Tencuială crem')))
    q.block(u,v,z1,w*1.35,w*1.7,.04,'Granit')


def casa(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='sa', rise=None, *, bays=None,
         shop=False, dormers=0, stacks=1, detail=1, trim='Stuc'):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Loc(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.95*s)))
    q.block(0,0,h/2,w,l,h,wall)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w)) if side%2 else bays
        f, t = Loc(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.04,.1*s,'Granit')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    g, k = zar.choice(('honey','amber','cool','honey','smoke')), .36*t
                    for y,e,m in ((.012,.03,trim),(.022,0.,g)):
                        f.face([(u+i_*(k+e),-out-y,o) for i_,o in ((-1,.03*s),(1,.03*s),(1,.72*s+e),(-1,.72*s+e))],m)
                else:
                    fereastra(f,u,-out,(j+.24)*s,min(.42*t,.36*s),.52*s,trim,detail if side == 0 else min(detail,1))
        if floors > 2:
            f.block(0,-out,s*.99,span+.03,.07,.05,trim)
    q.block(0,0,h-.04,w+.08,l+.08,.08,trim)
    rise = rise or min(.55*l,1.6*s)
    top = h+rise
    if style == 'fronton':
        sa(Loc(q,0,0,0,pi/2),l,w,h,rise,roof,wall,.08,.05,trim)
        f = Loc(q,0,0,0,0. if cos(turn) > 0 else pi)
        fereastra(f,0,-b,h+.2*rise,.26*s,.42*s,trim,detail)
        k = 0.
    elif style == 'coama':
        o, k = .08, 2*rise/l
        e = max(.02,a-.9*b)
        base = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansarda':
        k, knee = 0., h+.72*rise
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.04,.1),(h+.02,.08),(knee,-.22))]
                +[[(u*max(.03,a-.8*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
        for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
            if facing > .2:
                g, span, out = Loc(q,0,0,0,side*pi/2), *((l,a) if side%2 else (w,b))
                n = max(1,round(span/1.05))
                for i in range(n):
                    u = ((i+.5)/n-.5)*(span-.5)
                    g.block(u,-out+.06,h+.34*rise,.3,.24,.46*rise,trim)
                    g.block(u,-out+.05,h+.6*rise,.38,.32,.05,'Tablă')
                    g.face([(u+i_*.1,-out-.072,h+o*rise) for i_,o in ((-1,.18),(1,.18),(1,.5),(-1,.5))],zar.choice(pod))
    elif style == 'pult':
        # The side wings lean on the wall of the neighbour and drain into their own yard.
        k = 0.
        rings(q,[[(-a-.02,-b-.05,h-.04),(a+.1,-b-.05,h-.04),(a+.1,b,h-.04),(-a-.02,b,h-.04)],
                 [(-a-.02,-b-.05,top),(a+.1,-b-.05,h+.02),(a+.1,b,h+.02),(-a-.02,b,top)]],roof)
    else:
        k = 2*rise/l
        sa(q,w,l,h,rise,roof,wall,trim=trim)
    room = .85*(a+e) if style == 'coama' else w*.9
    dormers = min(dormers,int(room/(.62*s))) if k else 0
    for i in range(dormers):
        width = min(.5*s,.6*w/dormers)
        for g,facing in ((q,cos(turn)),(Loc(q,0,0,0,pi),-cos(turn))):
            if facing > .2:
                lucarna(g,((i+.5)/dormers-.5)*room,b,h,k,.24,width,.42*s,wall,roof)
    for i in range(stacks):
        u = (.3 if i else -.34)*w*zar.uniform(.7,1.15) if style != 'fronton' else zar.choice((-.24,.24))*w
        v = zar.uniform(.12,.3)*l if style != 'fronton' else zar.uniform(-.2,.35)*l
        if style != 'pult':
            cos_fum(q,u,v,h,top+zar.uniform(.08,.34)*s)
    return q


aripi, curti = [], []     # wings still to build and yards still to plant


def sir(name, seed, a, b, w=(2.,3.1), l=(2.,2.4), h=(1.45,2.2), *, detail=1, shop=False, start=0., stop=0.,
        styles=('sa','sa','coama','sa','sa','mansarda'), steep=.56, wings=.6, dormers=(0,0,1,2,2,3), base=None):
    """Houses side by side from a to b. Their fronts are on the right-hand side of that line."""
    r, p = Random(seed), city_parts()
    L, t = hypot(b[0]-a[0],b[1]-a[1])-start-stop, atan2(b[1]-a[1],b[0]-a[0])
    line = Loc(p,*a,0.,t)
    widths = []
    while sum(widths) < L:
        widths.append(r.uniform(*w))
    fit, u, last = L/sum(widths), start, (None,None)
    for k in widths:
        k *= fit
        m, e = r.uniform(*l), r.uniform(*h)
        v = m/2+r.uniform(0.,.12)
        x, d, _ = line.point(u+k/2,v)
        u += k
        if not plots.fits(x,d,.8*k,.8*m,t):
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in tencuieli if q != last[0]]), r.choice([q for q in tigle if q != last[1]])
        casa(p,x,d,base(x,d) if base else 0.,k-.02,m,e,max(1 if h[0] < 1. else 2,round(e/.66)),*last,t,style,
             steep*(k if style == 'fronton' else m)*r.uniform(.88,1.1),shop=shop,detail=detail,
             dormers=r.choice(dormers) if style != 'fronton' else 0,stacks=r.choice((1,1,2)))
        if r.random() < wings:
            n, o = r.uniform(.95,1.3), r.uniform(1.,2.1)
            x, d, _ = line.point(u-n/2-.03 if r.random() < .5 else u-k+n/2+.03,v+(m+o)/2)
            aripi.append((x,d,n,o,t,e*r.uniform(.55,.78)))
    p.draw(name,0,0,0)


def cvartal(name, seed, plan, corner=2.3, **options):
    """A block of houses around its yards. plan lists the corners anticlockwise."""
    for k,(a,b) in enumerate(zip(plan,plan[1:]+plan[:1])):
        sir(f'{name} {k}',seed+k,a,b,**dict(options,start=corner*(k%2),stop=corner*(k%2)))
    curti.append(plan)


def anexe(name):
    """The side wings, once every street front has its place."""
    p = city_parts()
    for x,d,n,o,t,e in aripi:
        if plots.fits(x,d,.75*n,.75*o,t):
            plots.reserve(x,d,n,o,t,fixed=True)
            casa(p,x,d,0.,n,o+.04,e,2,zar.choice(tencuieli),zar.choice(tigle),t,
                 zar.choice(('pult','pult','fronton')),zar.uniform(.35,.55),bays=1,stacks=0,detail=1)
    p.draw(name,0,0,0)


def turnulet(p, x, d, h, r=.42, wall='Tencuială crem', roof='Ardezie', n=8):
    """The domed corner turret of a palace from about 1900."""
    lathe(p,x,d,[(0.,r),(h,r),(h+.03,1.16*r),(h+.1,1.16*r),(h+.12,.95*r),(h+.48,.95*r),(h+.5,1.15*r),(h+.56,1.15*r)],wall,n,pi/n)
    lathe(p,x,d,[(h+.56,1.06*r),(h+.78,1.02*r),(h+1.,.8*r),(h+1.16,.4*r),(h+1.24,.2*r),(h+1.36,.2*r),(h+1.4,.27*r),(h+1.75,.02)],roof,n,pi/n)
    for i in range(n):
        a = 2*pi*i/n
        for z,k in ((.42*h,.34),(.72*h,.34),(h+.18,.24)):
            q = Loc(p,x+.97*r*cos(a),d+.97*r*sin(a),z,a+pi/2)
            q.face([(u,-.012,w) for u,w in ((-.09,0.),(.09,0.),(.09,k),(-.09,k))],zar.choice(geamuri))


# North of Piața Unirii, on both sides of the lane from the river.
colt = oras(-8.8,-6.2), oras(-8.8,4.1), oras(-14.8,4.1), oras(-14.8,-4.2), (2.15,-16.6)
p = city_parts()
t = atan2(colt[4][1]-colt[3][1],colt[4][0]-colt[3][0])
q = Loc(p,*colt[3],0.,t)
x, d, _ = q.point(1.65,1.3)
m = casa(p,x,d,0.,3.1,2.5,1.75,2,'Tencuială albă','Țiglă brună',t,'coama',1.85,bays=4,detail=2,stacks=2,trim='Piatră albă')
# The house where Matthias Corvinus was born: white walls, a steep roof and a Gothic doorway.
geam(m,-.42,-1.285,0.,.42,.72,'Lemn',4)
chenar(m,-.42,-1.27,0.,.42,.72,.07,.05,'Piatră albă',4)
plots.reserve(x,d,3.1,2.5,t,fixed=True)
p.draw('Casa Matei Corvin',0,0,0)
sir('Piața Muzeului',104,colt[3],colt[4],detail=2,start=3.35,shop=True,w=(1.7,2.2))
sir('Strada Matei Corvin',106,colt[4],colt[0],detail=2,start=2.4,stop=2.4)
sir('Piața Unirii nord',101,colt[0],colt[1])
sir('Regele Ferdinand vest',102,colt[1],colt[2],start=2.4,stop=2.4)
sir('Victor Deleu',103,colt[2],colt[3],stop=2.6)
curti.append(colt)
cvartal('Memorandumului nord',110,[oras(-8.8,-9.3),(4.1,-22.9),(10.6,-25.2),oras(-8.8,-19.4)],detail=2)
cvartal('Regele Ferdinand',120,[oras(-8.8,6.3),oras(-8.8,15.5),oras(-14.8,15.5),oras(-14.8,6.3)])
cvartal('Piața Mihai Viteazul',130,[oras(-16.2,6.3),oras(-16.2,15.),oras(-21.6,15.),oras(-21.6,6.3)])
cvartal('Bulevardul 21 Decembrie',210,[oras(-8.8,17.),oras(-8.8,25.),oras(-14.8,25.),oras(-14.8,17.)])
cvartal('Memorandumului sud',140,[oras(-6.7,-8),oras(-6.7,-13.6),oras(7.8,-13.6),oras(7.8,-8)])
cvartal('Universității',150,[oras(-6.7,-15.4),oras(-6.7,-20.8),oras(6,-20.8),oras(6,-15.4)])
cvartal('Calea Moților',220,[oras(-6.7,-22.3),oras(-6.7,-27.7),oras(4,-27.7),oras(4,-22.3)])
cvartal('Piața Unirii sud',160,[oras(8,3),oras(8,-8),oras(13.2,-8),oras(13.2,3)],h=(1.9,2.6),shop=True)
cvartal('Napoca',170,[oras(8,15),oras(8,4.8),oras(13.2,4.8),oras(13.2,15)],h=(1.9,2.6),shop=True)
cvartal('Hermann Oberth',180,[oras(8,-9.8),oras(8,-17.5),oras(13.2,-17.5),oras(13.2,-9.8)])

# The mirrored palaces at the mouth of Strada Iuliu Maniu.
p = city_parts()
for s in (-1,1):
    x, d = oras(s*2.35,16.3)
    q = casa(p,x,d,0.,2.9,2.6,2.5,3,'Tencuială galbenă','Ardezie',grid,'mansarda',1.1,bays=5,detail=2,stacks=1,shop=True)
    for f in (q,Loc(q,0,0,0,-pi/2)):
        out, wide = (1.3,2.9) if f is q else (1.45,2.6)
        for u in (-.5,-.17,.17,.5):
            f.block(u*wide*.94,-out,1.66,.09,.06,1.6,'Stuc')
        f.block(0,-out-.07,.95,.9,.16,.05,'Stuc')
        f.block(0,-out-.14,1.05,.9,.02,.16,'Fier')
    turnulet(p,*oras(s*.98,15.08),2.6,.4,'Tencuială galbenă')
    plots.reserve(x,d,2.9,2.6,grid,fixed=True)
# Continental, once the New York coffee house, on the south-western corner.
x, d = oras(9.35,-6.7)
casa(p,x,d,0.,2.7,2.6,2.75,3,'Tencuială crem','Ardezie',grid-pi/2,'mansarda',1.2,bays=5,detail=2,stacks=1,shop=True)
turnulet(p,*oras(8.1,-7.9),2.9,.5,'Tencuială crem','Tablă')
plots.reserve(x,d,2.7,2.6,grid-pi/2,fixed=True)
p.draw('Palate',0,0,0)
sir('Piața Unirii est',190,oras(-5.2,15),oras(-1.,15),h=(1.8,2.3),shop=True)
sir('Bulevardul Eroilor',192,oras(3.9,15),oras(8,15),h=(1.8,2.4),shop=True)
sir('Iuliu Maniu nord',194,oras(-.9,17.8),oras(-.9,22),h=(1.8,2.4))
sir('Iuliu Maniu sud',196,oras(8,17.4),oras(8,22),h=(1.8,2.4))
anexe('Aripi')


group('12  •  Piața Unirii')


def covor(p, plan, z, m, rim=None, border=.09):
    """A floor over a plan in scene metres, on request with a kerb."""
    if rim:
        x0, d0 = (sum(q[i] for q in plan)/len(plan) for i in (0,1))
        k = 1+border/min(hypot(x-x0,d-d0) for x,d in plan)*1.3
        out = [(x0+k*(x-x0),d0+k*(d-d0)) for x,d in plan]
        rings(p,[[(x,d,0.) for x,d in out],[(x,d,z) for x,d in out]],rim)
        z += .012
    p.face([(x,d,z) for x,d in plan],m)


def rotund(x, d, r, n=24):
    return [(x+r*cos(2*pi*i/n),d+r*sin(2*pi*i/n)) for i in range(n)]


p = city_parts()
covor(p,[oras(u,v) for u,v in ((-8.3,-32),(-7.1,-32),(-7.1,26),(-8.3,26))],.015,'Asfalt')
covor(p,[oras(u,v) for u,v in ((-27.,4.55),(-8.3,4.55),(-8.3,5.85),(-27.,5.85))],.015,'Asfalt')
covor(p,[oras(u,v) for u,v in ((-7.1,-7.3),(7.,-7.3),(7.,-6.2),(-7.1,-6.2))],.015,'Asfalt')
covor(p,[oras(u,v) for u,v in ((-7.1,13.),(7.,13.),(7.,14.2),(-7.1,14.2))],.015,'Asfalt')
maluri_oras = [-20.+.8*i for i in range(61)]
panglica(p,maluri_oras,lambda x: mal(x,5.),lambda x: mal(x,6.3),.02,'Asfalt')
panglica(p,maluri_oras,lambda x: mal(x,3.68),lambda x: mal(x,4.8),.02,'Dale')
p.draw('Road bed',0,0,0)
p = city_parts()
covor(p,[oras(u,v) for u,v in ((-6.6,-5.8),(7.4,-5.8),(7.4,12.6),(-6.6,12.6))],.035,'Dale','Granit deschis')
muzeu = [(-5.2,-19.9),(1.7,-23.2),(1.95,-17.3),(-3.5,-14.95)]
covor(p,muzeu,.03,'Dale','Granit deschis')
p.draw('Plain',0,0,0)
p = city_parts()
peluze = [[oras(u,v) for u,v in q] for q in (
    [(-5.7,-1.),(-4.2,-1.),(-4.2,.6),(-5.7,.6)], [(-5.7,4.2),(-3.3,4.2),(-3.3,7.6),(-5.7,7.6)],
    [(-5.7,8.6),(-3.3,8.6),(-3.3,11.8),(-5.7,11.8)], [(3.4,3.2),(6.3,3.2),(6.3,6.6),(3.4,6.6)],
    [(3.4,7.6),(6.3,7.6),(6.3,11.8),(3.4,11.8)], [(-5.7,-4.9),(-2.6,-4.9),(-2.6,-2.6),(-5.7,-2.6)])]
for plan in peluze:
    covor(p,plan,.07,'Iarbă','Granit deschis')
p.draw('Continuous park',0,0,0)


def lant(q, puncte, m, n=7):
    """A limb through (u, v, w, radius) points."""
    for a,b in zip(puncte,puncte[1:]):
        q.tube(a[:3],b[:3],a[3],m,b[3],n)


def calaret(q):
    """King Matthias on his horse, looking towards -v."""
    b = 'Bronz'
    lant(q,[(0,.36,.62,.1),(0,.24,.62,.15),(0,0.,.6,.145),(0,-.18,.65,.15),(0,-.3,.72,.1)],b,9)
    lant(q,[(0,-.2,.7,.13),(0,-.34,.92,.075),(0,-.36,1.,.06)],b)
    lant(q,[(0,-.33,1.02,.06),(0,-.5,.87,.036)],b,6)
    for s,leg in ((1,((.07,-.22,.58,.06),(.08,-.4,.46,.036),(.08,-.36,.27,.03))),(-1,((-.07,-.22,.58,.06),(-.07,-.24,.3,.036),(-.07,-.24,0.,.034))),
                  (1,((.09,.24,.58,.085),(.09,.36,.32,.042),(.09,.28,0.,.034))),(-1,((-.09,.24,.58,.085),(-.09,.2,.32,.042),(-.09,.12,0.,.034)))):
        lant(q,leg,b,6)
    lant(q,[(0,.36,.66,.05),(0,.5,.46,.055),(0,.46,.2,.012)],b,6)
    lant(q,[(0,.04,.74,.1),(0,.04,1.02,.115),(0,.04,1.1,.05),(0,.03,1.13,.055),(0,.02,1.24,.06),(0,.02,1.28,.03)],b,8)
    for s in (-1,1):
        lant(q,[(s*.1,.02,.76,.06),(s*.17,-.1,.56,.045),(s*.17,-.04,.36,.036)],b,6)
        lant(q,[(s*.12,.04,1.04,.045),(s*.18,-.04,.9,.034),(s*.07,-.18,.88,.026)],b,6)
    q.add([(-.12,.12,1.06),(.12,.12,1.06),(.24,.38,.66),(-.24,.38,.66)],[(0,1,2,3),(3,2,1,0)],b)


def voievod(q, u, v, z, turn, lean=0.):
    """One of the four commanders. lean tilts the banner he lowers before the king."""
    f, b = Loc(q,u,v,z,turn), 'Bronz'
    for s in (-1,1):
        lant(f,[(s*.05,0.,0.,.04),(s*.045,0.,.26,.05)],b,6)
        lant(f,[(s*.09,0.,.5,.035),(s*.13,-.08,.4,.026)],b,5)
    lant(f,[(0,0.,.24,.085),(0,0.,.5,.095),(0,0.,.56,.04),(0,-.01,.6,.05),(0,-.01,.7,.04)],b,7)
    if lean:
        k = 1 if lean > 0 else -1
        f.tube((.15*k,-.1,0.),(.15*k+lean,-.12,1.02),.014,b,.01,5)
        f.add([(.15*k+.92*lean,-.12,.94),(.15*k+.5*lean,-.12,.5),(.3*k+.5*lean,-.17,.46),(.34*k+.9*lean,-.16,.86)],[(0,1,2,3),(3,2,1,0)],b)


p = city_parts()
q = Loc(p,*oras(5.1,-.3),.035,grid-.28,1.12)
for w,z in ((2.7,.05),(2.35,.12),(2.,.19)):
    q.block(0,.1,z,w,w,.09,'Granit deschis')
lathe(q,0,.1,[(.2,.66),(.32,.62),(1.02,.54),(1.06,.62),(1.12,.62),(1.12,.56)],'Piatră albă',10)
for i in range(10):
    a = 2*pi*i/10+pi/10
    q.block(.56*cos(a),.1+.56*sin(a),1.18,.15,.15,.14,'Piatră albă')
q.block(0,-.5,.44,.86,.5,.5,'Piatră albă')
q.block(0,-.76,.5,.4,.03,.26,'Bronz')
calaret(Loc(q,0,.12,1.16,0.,1.05))
for s in (-1,1):
    q.block(s*.78,-.02,.38,.5,.9,.3,'Piatră albă')
    voievod(q,s*.72,-.28,.53,-.25*s,.34*s)
    voievod(q,s*.84,.2,.53,-.5*s)
p.draw('Matei Corvin',0,0,0)
plots.reserve(*oras(5.1,-.3),3.2,3.2,grid,fixed=True)


def banca(p, x, d, turn, z=.05):
    q = Loc(p,x,d,z,turn)
    q.block(0,0,.11,.5,.15,.03,'Lemn')
    q.block(0,.08,.2,.5,.03,.1,'Lemn')
    for u in (-.2,.2):
        q.block(u,0,.05,.04,.14,.1,'Fier')


def umbrela(p, x, d, z, tone, r=.4):
    """A café table under its parasol."""
    p.vertical(x,d,z,z+.6,.014,'Fier',n=4)
    lathe(p,x,d,[(z+.46,r),(z+.49,r),(z+.66,.02)],tone,8,zar.uniform(0,.7))
    lathe(p,x,d,[(z+.2,.13),(z+.23,.13)],'Stuc',7)
    for a in (.4,2.5,4.6):
        X, D = x+.24*cos(a), d+.24*sin(a)
        p.block(X,D,z+.1,.1,.1,.02,'Lemn')
        p.block(X+.05*cos(a),D+.05*sin(a),z+.15,.09,.09,.1,'Lemn')


p = city_parts()
for u,v,a in ((-3.1,-1.4,0.),(-3.1,-3.6,0.),(-1.2,-4.6,pi/2),(1.2,-4.6,pi/2),(3.,2.7,pi),(6.6,5.,pi/2),(6.6,9.6,pi/2),(-2.9,5.9,-pi/2),(-2.9,10.2,-pi/2)):
    banca(p,*oras(u,v),grid+a)
for x,d,a in ((-3.9,-20.,-.4),(-2.6,-21.,-.4),(.9,-17.9,2.7)):
    banca(p,x,d,a)
r = Random(77)
for i in range(7):
    umbrela(p,*oras(7.05,-4.8+.92*i),.045,('Pânză','c4574a','Pânză')[i%3])
for i in range(6):
    umbrela(p,*oras(7.05,5.4+.98*i),.045,('5f7d6b','Pânză')[i%2])
for i in range(6):
    x, d = -2.4+.78*i, -15.95-.335*i
    umbrela(p,x,d,.04,('Pânză','b9503f')[i%2])
    if i%2:
        umbrela(p,x-.3,d-.84,.04,'Pânză')
p.draw('Terase',0,0,0)


group('13  •  Biserica franciscană')
p = city_parts()
f = Loc(p,*oras(-19.6,-4.4),0.,grid)
f.block(0,2.9,.95,2.1,5.8,1.9,'Tencuială crem')
f.block(0,2.9,.12,2.2,5.9,.24,'Granit')
f.block(0,2.95,1.86,2.24,5.9,.1,'Stuc')
sa(Loc(f,0,2.9,0.,pi/2),5.8,2.1,1.9,1.5,'Țiglă','Tencuială crem',.13,-.02)
plan = [(-.82,5.8),(.82,5.8),(.82,7.),(.36,7.7),(-.36,7.7),(-.82,7.)]
rings(f,[[(u,v,z) for u,v in plan] for z in (0.,1.8)],'Tencuială crem')
rings(f,[[(1.12*u,v+.1*(v > 6),z) for u,v in plan] for z in (1.72,1.8)]
        +[[(.02*u,5.8 if v < 6 else 6.9+.01*v,3.) for u,v in plan]],'Țiglă')
for i in range(5):
    v = .95+1.12*i
    for s in (-1,1):
        q = Loc(f,s*1.05,0.,0.,s*pi/2)
        arch(q,s*v,-.012,.72,.36,.86,.18,'cool')
        archivolt(q,s*v,-.03,1.4,.21,.21,.05,.05,'Stuc',8)
        contrafort(q,s*(v+.56),0.,.17,((.8,.26),(1.55,.16)),'Tencuială crem')
for s,k in ((-1,-.32),(-1,-1.02),(1,.32)):
    arch(Loc(f,s*.82,6.4,0.,s*pi/2),k+s*-.3,-.012,.7,.26,.8,.13,'smoke')
# The baroque front with its scrolled gable, the tower beside it.
half = [(1.12,0.),(1.12,2.),(1.02,2.05),(.98,2.3),(.72,2.52),(.62,3.05),(.42,3.22),(.3,3.5),(0.,3.62)]
polygon(f,half+[(-u,z) for u,z in half[-2::-1]],-.07,.14,'Tencuială crem')
for z,w in ((2.52,1.62),(3.08,1.36)):
    f.block(0,-.09,z,w,.14,.07,'Stuc')
for s in (-1,1):
    f.block(s*.82,-.09,1.98,.72,.14,.07,'Stuc')
# One huge round-headed window lights the choir loft, under a cornice that rises to an ogee.
ogee = [(.5*(i/8-1),1.945+.4*(.5-.5*cos(pi*i/8))**1.4) for i in range(9)]
ogee += [(-u,z) for u,z in ogee[-2::-1]]
for (a,b),(x,z) in zip(ogee,ogee[1:]):
    polygon(f,[(a,b),(x,z),(x,z+.075),(a,b+.075)],-.16,.12,'Stuc')
for u in (-1.,-.42,.42,1.):
    f.block(u,-.1,1.,.14,.07,1.94,'Stuc')
for u in (-.55,.55):
    f.block(u,-.1,2.78,.1,.06,.52,'Stuc')
arch(f,0,-.085,.04,.42,.86,.21,'Lemn')
archivolt(f,0,-.1,.69,.26,.26,.07,.06,'Stuc',10)
arch(f,0,-.085,1.,.62,.84,.31,'cool')
archivolt(f,0,-.1,1.53,.35,.35,.05,.06,'Stuc',12)
for u in (-.1,.1):
    f.block(u,-.095,1.36,.025,.03,.72,'Stuc')
f.block(0,-.095,1.4,.62,.03,.025,'Stuc')
arch(f,0,-.085,2.62,.24,.38,.12,'cool')
for u in (-.71,.71):
    arch(f,u,-.085,.7,.24,.62,.12,'reveal')
lathe(f,0,0.,[(3.6,.05),(3.72,.08),(3.8,.02)],'Aur',6)
t = Loc(f,1.62,.55)
for z0,z1,w in ((0.,2.1,1.04),(2.1,3.7,.98),(3.7,5.,.92)):
    t.block(0,0,(z0+z1)/2,w,w,z1-z0,'Tencuială crem')
    frieze(t,0,0,[(z1-.08,w+.04,w+.04),(z1-.03,w+.18,w+.18),(z1+.03,w+.18,w+.18),(z1+.07,w,w)],'Stuc')
for k in range(4):
    q = Loc(t,0,0,0,k*pi/2)
    for u in (-.4,.4):
        for z0,z1,y in ((.1,2.,.53),(2.2,3.6,.5),(3.8,4.9,.47)):
            q.block(u,-y,(z0+z1)/2,.12,.05,z1-z0,'Stuc')
    arch(q,0,-.474,3.95,.3,.72,.15,'reveal')
    archivolt(q,0,-.48,4.52,.18,.18,.04,.05,'Stuc',8)
    arch(q,0,-.502,2.45,.2,.42,.1,'cool')
    disc(q,0,-.505,3.28,.17,'Tencuială albă',12)
lathe(t,0,0,[(5.06,.64),(5.12,.66),(5.24,.56),(5.44,.54),(5.62,.42),(5.72,.24),(5.76,.19),(5.98,.18),(6.04,.27),
             (6.18,.22),(6.32,.08),(6.7,.015)],'Cupru',8,pi/8)
t.block(0,0,6.84,.03,.03,.34,'Aur')
t.block(0,0,6.88,.17,.03,.03,'Aur')
p.draw('Biserica franciscană',0,0,0)
plots.reserve(*f.point(.3,3.7)[:2],3.2,8.2,grid,fixed=True)

p = city_parts()
q = Loc(p,-1.5,-19.2,.04,.35)
for w,z in ((1.5,.04),(1.2,.11)):
    q.block(0,0,z,w,w,.08,'Granit deschis')
frieze(q,0,0,[(.15,.68,.68),(.24,.58,.58),(.84,.56,.56),(.87,.7,.7),(.95,.7,.7),(.98,.5,.5)],'Piatră albă')
frieze(q,0,0,[(.98,.42,.42),(2.4,.26,.26),(2.58,.02,.02)],'Piatră albă')
lathe(q,0,0,[(1.42,.25),(1.46,.29),(1.52,.29),(1.56,.25)],'Bronz',4,pi/4)
for k in range(4):
    a = Loc(q,0,0,0,k*pi/2)
    a.block(0,-.29,.54,.34,.03,.34,'Bronz')
    a.block(-.72,-.72,.22,.09,.09,.3,'Piatră albă')
    a.block(0,-.72,.31,1.4,.02,.02,'Fier')
p.draw('Obeliscul Carolina',0,0,0)
plots.reserve(-1.5,-19.2,1.7,1.7,.35,fixed=True)


group('14  •  Podurile')


def felinar(p, x, d, z, h=1.15, arms=1):
    """A cast-iron street lamp with glazed lanterns."""
    lathe(p,x,d,[(z,.07),(z+.06,.066),(z+.11,.03),(z+h-.12,.02)],'Fier',5)
    for k in range(arms):
        u = (k-(arms-1)/2)*.36
        if u:
            p.block(x+u/2,d,z+h-.16,abs(u)+.02,.025,.025,'Fier')
        lathe(p,x+u,d,[(z+h-.15,.035),(z+h-.12,.05),(z+h+.05,.085)],'Glob',6)
        lathe(p,x+u,d,[(z+h+.05,.105),(z+h+.13,.03),(z+h+.17,.012)],'Fier',6)


punte, sens = (1.2,mijloc(1.2)), -.3     # the footbridge and its bearing
p = city_parts()
q = Loc(p,*punte,0.,sens)
q.block(0,0,.0,1.34,7.7,.1,'Lemn')
for i in range(26):
    q.block(0,-3.75+.3*i,.055,1.24,.03,.012,'Țiglă brună')
for s in (-1,1):
    q.block(s*.68,0,-.07,.07,7.7,.16,'Fier verde')
    n = 14
    top = [(-3.8+7.6*i/n,.36+.3*cos(pi*(i/n-.5))) for i in range(n+1)]
    for (v,h),(w,k) in zip(top,top[1:]):
        q.tube((s*.68,v,h),(s*.68,w,k),.032,'Fier verde',n=5)
        q.tube((s*.68,v,.0),(s*.68,w,k),.017,'Fier verde',n=4)
        q.tube((s*.68,w,.0),(s*.68,v,h),.017,'Fier verde',n=4)
        q.tube((s*.68,v,.0),(s*.68,v,h),.022,'Fier verde',n=4)
    for v in (-2.42,2.42):
        q.block(s*.62,v,-.56,.3,.36,.9,'Piatră de râu')
    for i in range(1,n,2):
        v,h=top[i]
        q.vertical(s*.68,v,h,h+.092,.026,'Bronz',n=6)
        q.vertical(s*.68,v,h+.071,h+.147,.043,'Glob',.035,n=6)
    for v in (-2.35,0,2.35):
        lamp('Pod • lumină',xyz(*q.point(s*.51,v,.42)),6.27,.125,'ffc488')
    lamp('Pod • apă',xyz(*q.point(s*.75,0,-.25)),6.42,.284,'ffd8ad')
    for v in (-3.95,3.95):
        q.block(s*.8,v,.34,.34,.34,.72,'Piatră albă')
        q.block(s*.8,v,.73,.42,.42,.07,'Granit deschis')
        felinar(q,s*.8,v,.76,.62)
p.draw('Podul Elisabeta',0,0,0)


landing=-4.97
bank_angle=atan2(mijloc(landing+.5)-mijloc(landing-.5),1.)


def felinare_pe_apa():
    """A summer installation on the Someș. Each little boat is folded
    from four sides and a pair of triangular creases, with light inside."""
    group('14a  •  Someș Delivery')
    surface('Pergament','ffecb6',.66,glow=1.64)
    surface('Lampion corai','ff6542',.56,glow=.88)
    surface('Lampion auriu','ffae24',.57,glow=1.19)
    surface('Lampion alb','fffcf0',.54,glow=.93)
    surface('Lampion turcoaz','54cbc1',.61,glow=.56)
    tones=('Lampion corai','Lampion auriu','Lampion alb','Lampion turcoaz')
    b=city_parts()
    def tangent(x):
        return atan2(mijloc(x+.5)-mijloc(x-.5),1.)
    # Each sheet has a different colour on the reverse. The lamps
    # follow the bends, leaving the main channel and the piers clear.
    for i,(x,o,k,a) in enumerate((
            (-14.2,-1.04,.56,-.17),(-12.93,.17,.44,.242),(-10.17,.42,.71,-.078),
            (-8.57,-.23,.67,.244),(-7.471,.172,.434,-.172),(-6.41,-.531,.93,.213),
            (-4.21,.181,.64,-.274),(-3.343,-.375,.49,-.183),(-2.307,.241,.947,.151),
            (-.741,.952,.586,-.017),(.007,.394,.497,.181),(3.351,.173,.654,-.25),
            (4.477,-.496,.792,.247),(5.466,-.212,.419,-.156),(6.317,.621,.684,-.334),
            (7.399,.348,.478,.17),(9.32,.372,.907,.287),(11.483,-.374,.677,-.172),
            (12.378,-.641,.548,.187),(14.109,-.161,.864,-.34),(16.747,.774,.458,-.24))):
        f=Loc(b,x,mal(x,o),apa,tangent(x)+a,k)
        for s in (-1,1):
            tip=(s*.567,0,.276)
            for side in (-1,1):
                edge=(s*.288,side*.153,.014)
                corner=(0,side*.195,.178)
                f.face([tip,corner,edge],tones[i%4])
                f.face([edge,corner,(0,side*.123,-.041)],tones[(i+1)%4])
                f.face([tip,edge,(s*.239,0,-.028)],'Pergament')
            f.face([(-.235,0,.094),(0,s*.061,.081),(0,0,.464)],'Pergament')
            f.face([(0,s*.061,.081),(.235,0,.094),(0,0,.464)],'Pergament')
        if k>.61:
            lamp('Lampion • apă',xyz(*f.point(0,-.114,.249)),3.41*k,.139*k,'ffbd68')
    b.draw('Bărcuțe de hârtie',0,0,0)

    # Timber steps cut into the bank, a slatted deck and a landing.
    b=city_parts()
    x=landing
    f=Loc(b,x,mijloc(x),apa,bank_angle)
    for i in range(8):
        v=2.06+i*.208
        z=.237+i*.111
        f.block(0,v,z*.5,2.243,.218,z,'Lemn')
        f.block(0,v-.014,z,2.297,.223,.044,'c28a55')
        for s in (-1,1):
            f.block(s*1.126,v,z+.081,.151,.22,.136,'Lemn')
            if i%2==0:
                f.block(s*1.13,v-.113,z+.089,.087,.012,.046,'Glob')
    for i in range(30):
        f.block((i-14.5)*.155,1.458,.217,.149,.994,.089,'c58c57' if i%4 else 'Lemn')
    for u in (-2.14,-.876,.876,2.14):
        f.block(u,1.48,.117,.116,.897,.142,'Lemn')
        f.vertical(u,1.092,-.135,.384,.071,'Lemn',n=8)
        f.vertical(u,1.092,.377,.41,.078,'Glob',n=8)
    b.draw('Ponton de vară',0,0,0)
    strollers('La apă',701,[(*f.point(u,v,.264),n) for u,v,n in
              ((-1.839,1.433,2),(-.713,1.521,1),(.367,1.29,2),(1.592,1.463,2))],
              ['d45034','fff2df','f4bb42','2f859b'],.366)
    for u in (-1.738,1.71):
        lamp('Ponton • lemn',xyz(*f.point(u,1.291,.689)),5.34,.202,'ffbd6d')


felinare_pe_apa()
group('14b  •  Podul Horea')
p = city_parts()
q = Loc(p,*oras(-29.2,5.2),0.,grid-pi/2)
q.block(0,0,-.07,2.4,7.7,.2,'Granit')
q.block(0,0,.04,1.36,8.4,.03,'Asfalt')
for s in (-1,1):
    q.block(s*.94,0,.06,.5,7.7,.06,'Dale')
    q.block(s*1.2,0,.2,.08,7.7,.3,'Granit deschis')
    q.block(s*1.2,0,-.3,.1,7.6,.3,'Granit deschis')
    for v in (-1.3,1.3):
        q.block(s*.7,v,-.6,.9,.42,1.,'Piatră de râu')
    for v in (-3.7,0.,3.7):
        felinar(q,s*1.2,v,.34,1.05,2)
p.draw('Podul Horea',0,0,0)
# Leave the full width of the stairs and the bridge clear.
p = city_parts()
lo,hi = (landing-3.64*sin(bank_angle)+s*1.19*cos(bank_angle) for s in (-1,1))
xs = [-16.8+.62*i for i in range(66)]
xs = sorted([x for x in xs if not lo-.18<x<hi+.18]+[lo,hi])
for a,b in zip(xs,xs[1:]):
    if not (1.1 < (a+b)/2 < 3.6 or lo<=a and b<=hi):
        A, B = (a,mal(a,3.64)), (b,mal(b,3.64))
        p.block(*A,.2,.035,.035,.4,'Fier verde')
        if b==lo:
            p.block(*B,.2,.035,.035,.4,'Fier verde')
        for z in (.2,.38):
            p.tube((*A,z),(*B,z),.014,'Fier verde',n=4)
for x in (-13.4,-10.2,-7.1,-5.63,-1.2,5.4,8.2,11.6,15.,18.4):
    banca(p,x,mal(x,4.35),atan2(mijloc(x+.5)-mijloc(x-.5),1.)+pi,.03)
p.draw('Splai • balustradă',0,0,0)


group('15  •  Cetățuia')


def scara(p, points, w):
    """Flights of steps along a path on the slope, with landings and low walls."""
    for (a,b),(x,d) in zip(points,points[1:]):
        L, t = hypot(x-a,d-b), atan2(d-b,x-a)-pi/2
        n = round(L/.44)
        for i in range(n):
            u = (i+.5)/n
            X, D = a+(x-a)*u, b+(d-b)*u
            q = Loc(p,X,D,deal(X,D),t)
            q.block(0,0,.01,w,L/n,.1,'Dale')
            q.block(0,-.5*L/n+.04,.03,w,.08,.085,'Granit deschis')
        for s in (-1,1):
            q = Loc(p,a,b,0.,t)
            lo, hi = deal(a,b), deal(x,d)
            q.add([(s*(w/2+.09)+i*.08,v,z+o) for v,z in ((.5,lo),(L-.5,hi)) for o in (-.1,.3) for i in (-1,1)],
                  [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'Piatră de râu')
        rings(p,[[(x+.72*w*cos(pi/4*i),d+.72*w*sin(pi/4*i),deal(x,d)+z) for i in range(8)] for z in (-.1,.075)],'Dale')


trepte = [(-.1,mal(-.1,-5.75)),(.7,-41.2),(-.9,-46.6),(.5,-52.4),(-.6,-59.),(.6,-66.)]
p = city_parts()
scara(p,trepte,1.5)
p.draw('Scările Cetățuii',0,0,0)
for (a,b),(x,d) in zip(trepte,trepte[1:]):
    plots.reserve((a+x)/2,(b+d)/2,2.2,hypot(x-a,d-b)+.6,atan2(d-b,x-a)-pi/2,fixed=True)


def poteca(p, points, w):
    """A gravel path that follows the slope."""
    pas = []
    for (a,b),(x,d) in zip(points,points[1:]):
        n = max(1,round(hypot(x-a,d-b)/.5))
        pas += [(a+(x-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    pas.append(points[-1])
    rim = []
    for i,(x,d) in enumerate(pas):
        a, b = pas[max(0,i-1)], pas[min(len(pas)-1,i+1)]
        k = w/2/hypot(b[0]-a[0],b[1]-a[1])
        u, v = (b[0]-a[0])*k, (b[1]-a[1])*k
        rim.append([(x+s*q*v,d-s*q*u,deal(x+s*q*v,d-s*q*u)+z) for s,q,z in ((-1,1.2,-.05),(-1,1.,.022),(1,1.,.022),(1,1.2,-.05))])
    for a,b in zip(rim,rim[1:]):
        for i in range(3):
            p.face([a[i],a[i+1],b[i+1],b[i]],'Dale')


alei = [[(1.5,-41.3),(3.8,-43.9),(7.4,-45.),(11.4,-45.2),(16.,-46.6),(24.,-49.)], [(-1.7,-46.7),(-4.6,-46.2),(-8.,-46.8),(-11.6,-45.),(-15.6,-41.)],
        [(1.3,-52.5),(5.,-54.4),(10.,-54.6),(17.,-57.)]]
p = city_parts()
for points in alei:
    poteca(p,points,.62)
p.draw('Towpath',0,0,0)
for points in alei:
    for (a,b),(x,d) in zip(points,points[1:]):
        plots.reserve((a+x)/2,(b+d)/2,.9,hypot(x-a,d-b),atan2(d-b,x-a)-pi/2,fixed=True)
p = city_parts()
for x,d,a in ((4.9,-43.6,pi-.3),(8.8,-44.4,pi-.1),(-5.9,-45.7,pi),(6.6,-53.8,pi),(13.4,-45.2,pi-.3)):
    banca(p,x,d,a,deal(x,d))
p.draw('Bănci',0,0,0)

vatra = dict(w=(1.5,2.4),l=(1.5,1.9),h=(.85,1.35),styles=('sa','coama','sa','fronton'),steep=.62,wings=0.,dormers=(0,0,1),base=deal)
for i,(a,b,o) in enumerate(((-3.6,-9.6,-9.2),(-10.4,-17.2,-8.4),(-18.2,-25.,-8.4),(-26.,-34.,-8.4),(-8.2,-15.4,-14.),(-16.4,-24.,-14.),
                            (-25.,-33.,-14.),(-12.,-20.,-20.),(-21.4,-30.,-20.3))):
    sir(f'Strada Dragalina {i}',300+i,(a,mal(a,o)),(b,mal(b,o)),detail=2 if i < 2 else 1,**vatra)


# Parcul Central with the Casino of 1897, which borrows its dome from Sanssouci.
p = city_parts()
covor(p,[(12.,mal(12.,6.9)),(24.,mal(24.,6.9)),(23.4,-29.4),(13.9,-20.9)],.06,'Iarbă','Granit deschis')
p.draw('Continuous park',0,0,0)
p = city_parts()
q = Loc(p,16.1,-24.6,.06,-.32)
q.block(0,.0,.62,3.3,1.3,1.24,'Tencuială crem')
q.block(0,.0,.1,3.4,1.4,.2,'Granit deschis')
frieze(q,0,0,[(1.2,3.36,1.36),(1.24,3.5,1.5),(1.32,3.5,1.5),(1.34,3.3,1.3)],'Stuc')
frieze(q,0,0,[(1.34,3.2,1.2),(1.7,2.9,.8),(1.74,2.8,.7)],'Tablă')
for u,w,h in ((-1.45,.95,1.42),(0.,1.3,1.6),(1.45,.95,1.42)):
    q.block(u,-.08,h/2,w,1.5,h,'Tencuială crem')
    frieze(q,u,-.08,[(h-.06,w+.04,1.54),(h,w+.16,1.66),(h+.07,w+.16,1.66),(h+.1,w,1.5)],'Stuc')
    if u:
        frieze(q,u,-.08,[(h+.1,.94*w,1.4),(h+.38,.8*w,1.),(h+.52,.4*w,.5),(h+.56,.3*w,.4)],'Tablă')
    else:
        lathe(q,0,-.08,[(h+.08,.66),(h+.22,.65),(h+.24,.6),(h+.48,.54),(h+.7,.38),(h+.82,.17),(h+.86,.15),(h+.98,.15),(h+1.02,.19),(h+1.18,.02)],'Tablă',16)
    for i in range(3 if u == 0. else 2):
        o = u+(i-(1. if u == 0. else .5))*.4
        arch(q,o,-.845,.22,.26,.86,.13,'curtain')
        archivolt(q,o,-.86,.95,.16,.16,.04,.05,'Stuc',8)
for u in (-.76,.76):
    arch(q,u,-.66,.24,.22,.72,.11,'cool')
for i in range(3):
    q.block(0,-.95-.1*i,.12-.04*i,1.5+.2*i,.12,.05,'Granit deschis')
p.draw('Casino',0,0,0)
plots.reserve(16.1,-24.6,3.7,1.9,-.32,fixed=True)
p = city_parts()
for i,(x,d,a) in enumerate(((-15.4,-14.2,.62),(-16.9,-13.,.62),(-18.4,-11.9,.62),(-17.4,-14.4,.62),(-18.9,-13.2,.62),(-20.4,-12.,.62))):
    q = Loc(p,x,d,.02,a)
    q.block(0,0,.14,.8,.34,.26,'Lemn')
    for u in (-.42,.42):
        for v in (-.24,.24):
            q.block(u,v,.32,.03,.03,.64,'Fier')
    tone = ('5f8a6a','Pânză','c4574a')[i%3]
    q.add([(-.5,-.34,.6),(.5,-.34,.6),(.5,.34,.6),(-.5,.34,.6),(-.5,0.,.78),(.5,0.,.78)],
          [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(3,2,1,0)],tone)
    for j in range(5):
        q.block(-.3+.15*j,0,.3,.11,.24,.06,('c8553d','8aa651','e2b04c','7a4b6b','d98a4a')[(i+j)%5])
    plots.reserve(x,d,1.1,.8,a,fixed=True)
p.draw('Piața Mihai Viteazul • tarabe',0,0,0)


group('16  •  Orașul')


def teatru():
    """The National Theatre of 1906: ochre walls, two slim towers by the front and a steep grey roof."""
    b, w, l, h = city_parts(), 2.5, 3.2, 2.3
    b.block(0,l/2,h/2,w,l,h,'Tencuială galbenă')
    frieze(b,0,l/2,[(h-.1,w+.05,l+.05),(h-.04,w+.2,l+.2),(h+.06,w+.2,l+.2),(h+.08,w,l)],'Stuc')
    frieze(b,0,.6*l,[(h+.07,.96*w,.76*l),(h+.72,.62*w,.52*l),(h+.84,.46*w,.42*l)],'Ardezie')
    for k in range(4):
        f = Loc(b,0,l/2,0.,k*pi/2)
        out, n = (l/2,3) if k%2 == 0 else (w/2,6)
        for i in range(n):
            u = ((i+.5)/n-.5)*(.96*l if k%2 else 1.25)
            arch(f,u,-out-.012,1.12,.24,.78,.12,'curtain')
            f.block(u,-out,.42,.22,.03,.46,'cool')
        f.block(0,-out,.86,(l if k%2 else w)+.06,.09,.08,'Stuc')
    polygon(b,[(-.7,h),(.7,h),(.56,h+.34),(.3,h+.5),(0,h+.72),(-.3,h+.5),(-.56,h+.34)],-.06,.16,'Tencuială galbenă')
    archivolt(b,0,-.09,h+.12,.5,.42,.07,.05,'Stuc',12)
    for s in (-1,1):
        x = s*1.02
        b.block(x,.2,1.6,.6,.6,3.2,'Tencuială galbenă')
        for z in (h,3.2):
            frieze(b,x,.2,[(z-.06,.64,.64),(z-.02,.76,.76),(z+.06,.76,.76),(z+.1,.58,.58)],'Stuc')
        for k in range(4):
            f = Loc(b,x,.2,0.,k*pi/2)
            arch(f,0,-.312,2.5,.26,.5,.13,'reveal')
            arch(f,0,-.312,1.2,.2,.6,.1,'cool')
        lathe(b,x,.2,[(3.28,.4),(3.44,.39),(3.68,.29),(3.82,.13),(3.9,.12),(4.04,.15),(4.42,.012)],'Cupru',8,pi/8)
    return b


def reformata():
    """The Reformed church, a single tall Gothic nave without a tower."""
    b = city_parts()
    b.block(0,2.3,1.,1.9,4.6,2.,'Piatră')
    sa(Loc(b,0,2.3,0.,pi/2),4.6,1.9,2.,1.9,'Țiglă brună','Piatră',.12,.02,'Cioplitură')
    plan = [(-.8,4.6),(.8,4.6),(.8,6.),(.36,6.7),(-.36,6.7),(-.8,6.)]
    rings(b,[[(u,v,z) for u,v in plan] for z in (0.,1.95)],'Piatră')
    rings(b,[[(1.1*u,v+.1*(v > 5),1.95) for u,v in plan],[(.02*u,4.6 if v < 5 else 5.9+.01*v,3.5) for u,v in plan]],'Țiglă brună')
    geam(b,0,-.014,1.2,.62,1.5,'cool')
    geam(b,0,-.014,0.,.42,.8,'Lemn')
    for s in (-1,1):
        contrafort(b,s*.8,0.,.2,((1.1,.4),(2.,.24)),'Piatră')
        f = Loc(b,s*.95,0.,0.,s*pi/2)
        for i in range(5):
            geam(f,s*(.6+.9*i),-.014,.6,.34,1.2,'cool')
            contrafort(f,s*(.15+.9*i),0.,.17,((.9,.36),(1.7,.22)),'Piatră')
    return b


town = bd.City('Cartiere',1316,near=23.,far=106.,top=.438,level=-.03,turn=grid,shrink=.42,cell=(9.4,8.),
               storey=.54,pitch=.42,haze=(.05,.5),paint=60.,start=-10.)
for x,d,radius,height in ((-24.,84.,13.,.7),(18.5,80.,12.,2.1),(31.,86.,13.,2.)):
    town.hill(x,d,radius,height)         # Gheorgheni, Zorilor and Mănăștur
town.put(bd.domed(5.2,3.,cap='zinc',turrets=4),*town.spot(-7.9,.467),.3,name='Catedrala Mitropolitană',haze=.1,flood=.3)
town.put(teatru(),*town.spot(-4.3,.462),.5,name='Teatrul Național',haze=.09,flood=.22,scale=1.2)
town.put(reformata(),*town.spot(-1.9,.469),-.16,name='Biserica Reformată',haze=.09,flood=.15,scale=.95)
town.put(bd.church(4.4,2,wall='cream',head='helm'),*town.spot(6.5,.486),.5,name='Biserica Piariștilor',flood=.25)
town.put(bd.stadium(6.2,4.8,1.5,masts=0),*town.spot(17.4,.478),.4,name='Cluj Arena',haze=.12)


def cartier(x, d):
    r, u = town.rng.random(), x*210/(214+d)
    if -9.5 < u < -2.5 and 20 < d < 36:
        return 'square'                  # before the cathedral and the theatre
    if d < 44:
        return 'old' if r < .5 else 'quarter' if r < .82 else 'park'
    if 7 < u < 14 and d < 66:
        return 'park' if r < .5 else 'villas'
    if d < 66:
        return 'quarter' if r < .45 else 'villas' if r < .72 else 'estate' if r < .84 else 'park'
    slabs = .8 if u < -9 or u > 9 else .25
    return 'estate' if r < slabs else 'villas' if r < slabs+.12 else 'park'


def afara(x, d):
    u, v = harta(x,d)
    return u > 17.4 or v > 26.5


town.fill(cartier,walls=('f3dfba','e8c79a','efe3cc','d9c7ac','e6b99c','d8d3c4','cfd0b8'),roofs=('a4553e','8c4636','ae654a','7d4c3d'),
          roof=('gable','hip','gable','mansard'),slabs=(4,5,5,6),leafy=1.5,lamps=0,glow=1.3,lit=.34,where=afara,apron=.5)
town.stats()


group('17  •  Feleacul')
bd.air(day='93b5de',evening='a49cc2')
woods = '27433b','4f6a42'
bd.hills('Câmpia Transilvaniei',[(-40,1.9),(-26,2.3),(-20,2.05),(-15,2.5),(-10,2.3),(-6,2.45),(0,1.8),(9,1.),(40,.6)],
         d=196.,foot=.437,haze=.52,seed=11,detail=.5,woods=('3c5547','74845c'))
bd.hills('Munții Gilăului',[(-40,.3),(-4,.4),(4,1.6),(12,3.1),(15,3.9),(17.4,4.2),(20,3.9),(23,4.3),(27,3.5),(40,2.4)],
         d=185.,foot=.437,haze=.5,seed=3,detail=.6,woods=woods)
feleac = bd.hills('Dealul Feleacului',[(-40,.3),(-24,.6),(-18,.95),(-13,1.35),(-9.5,1.7),(-6.5,2.05),(-3,2.5),(0,2.85),(3.4,3.25),(6.6,3.45),(10,3.25),
    (13,3.3),(17,2.8),(21,2.3),(27,1.7),(40,1.2)],d=160.,foot=.437,haze=.3,seed=5,detail=.8,woods=woods,lights=30)
bd.hills('Făget',[(-40,.7),(-22,1.),(-16,.7),(-9,.9),(-3,1.2),(2,.9),(8,1.5),(14,2.),(19,1.7),(24,2.),(40,1.3)],
         d=135.,foot=.4375,haze=.16,seed=8,detail=.7,canopy=.12,woods=('2f4b36','5f7a42'),lights=40)
p = city_parts()               # the guyed television mast, 180 m high
for i in range(9):
    p.vertical(0,0,.3*i-.1,.3*i+.3,.06-.003*i,('c4553f','efe6da')[i%2],.057-.003*i,5)
for a in (.3,2.4,4.5):
    for z in (1.2,2.4):
        p.tube((0,0,z),(.36*z*cos(a),.36*z*sin(a),-.05),.012,'Fier',n=3)
bd.put(p,'Releul Feleac',*feleac.crest(6.2),haze=.22,paint=True)


group('18  •  Trafic')


def troleibuz(p, x, d, z, turn):
    """An articulated trolleybus without its wires."""
    q = Loc(p,x,d,z,turn)
    for u,w in ((-.72,1.05),(.55,1.35)):
        q.block(u,0,.33,w,.4,.5,'Stuc')
        q.block(u,0,.4,w+.012,.412,.17,'cool')
        q.block(u,0,.17,w+.014,.414,.12,'6d4b8e')
        q.block(u,0,.6,w*.8,.3,.05,'Granit deschis')
        q.tube((u*1.2,-.205,.09),(u*1.2,.205,.09),.085,'Fier',n=8)
    q.block(-.16,0,.32,.12,.34,.44,'Fier')
    q.tube((1.,-.205,.09),(1.,.205,.09),.085,'Fier',n=8)
    for v in (-.06,.06):
        q.tube((-.3,v,.63),(-1.3,v,.86),.01,'Fier',n=4)


def splai(x, o):
    """Position and bearing on the quay road, o metres from the middle of the river."""
    return x, mal(x,o), atan2(mijloc(x+.5)-mijloc(x-.5),1.)


k = .74
for i,(x,o,way,tone) in enumerate(((-13.6,5.35,0,'b3473a'),(-8.9,5.95,1,'e8e4da'),(-4.6,5.35,0,'3f5f7d'),(6.8,5.35,0,'d8d2c4'),(9.4,5.95,1,'2f3b44'),
                                  (13.4,5.35,0,'c98a3c'),(18.2,5.95,1,'7d8f8a'),(-7.6,-4.95,1,'cfd6d8'),(5.2,-4.95,1,'8f3f37'),(8.6,-4.1,0,'e4ddca'),
                                  (13.,-4.95,1,'4d6b63'),(-14.6,-4.1,0,'d6c08c'),(-20.6,-4.95,1,'a7afb3'))):
    x, d, a = splai(x,o)
    saloon(f'Mașină {i}',x,d,.02-tyre_offset(k),k,a+pi*way,tone)
for i,(u,v,a,tone) in enumerate(((-7.98,-14.,-pi/2,'c3c9c8'),(-7.4,-3.,pi/2,'9c3d34'),(-6.7,1.5,0.,'3d5566'),(-6.45,-7.05,0.,'e6e0d2'),(-19.,4.9,pi,'d9d4c8'),
                                (-23.,5.5,0.,'5a6f86'),(-2.5,13.3,0.,'c2574a'))):
    saloon(f'Mașină {i+20}',*oras(u,v),.02-tyre_offset(k),k,grid+a,tone)
p = city_parts()
x, d, a = splai(11.4,5.35)
troleibuz(p,x,d,.02,a)
troleibuz(p,*oras(-7.98,-5.6),.02,grid-pi/2)
p.draw('Troleibuze',0,0,0)


group('19  •  Copaci')
crowns = Batch([foliage('Frunziș '+h,h) for h in
                ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d8556a','edc04f','f1e3e0','a26bb0')])
twigs, wood = city_parts(), Random(1316)
tei, castan, salcia, plopul, fag = (0,1,2,3), (0,1,10,3), (5,6,7,8), (1,10,2,3), (9,1,10,4)


def ramura(p, r, h, shade, n, leaf=1.):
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


def copac(x, d, z, h, spread=1., shade=tei, sprigs=17, n=8, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        ramura(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def salcie(x, d, z, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(16):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/16)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        ramura(xyz(*c),.13*h,.1*h,salcia,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = wood.choice(salcia)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],shade if i%3 else wood.choice(salcia))
            q = e
    span.finish()


def crang():
    global twigs
    twigs.draw('Crown clusters • ramuri',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def pom(x, d, h, z=0., **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.42*h,.42*h):
        copac(x,d,z,h,**look)
        plots.reserve(x,d,.5*h,.5*h)


# The promenade.
for i in range(20):
    x = -16.4+2.1*i
    if not -5.2 < x < 4.4:
        pom(x,mal(x,4.78),wood.uniform(1.5,2.),.02)
for x,h in ((-4.6,1.5),(-2.6,1.4),(.6,1.4)):
    pom(x,mal(x,4.78),h,.02,sprigs=13)
crang()
for x,o,h in ((-12.4,3.,2.),(-6.4,3.05,1.9),(6.6,3.,2.1),(14.4,3.,2.2),(20.4,3.,2.3),(-10.6,-3.1,1.8),(9.6,-3.05,1.8),(17.4,-3.05,2.)):
    salcie(x,mal(x,o),-.35,h,.06)
crang()
# Piața Muzeului and Piața Unirii.
for x,d,h in ((1.05,-21.1,1.7),(.95,-18.9,1.9),(-3.7,-18.7,1.8),(-3.2,-16.6,1.5)):
    pom(x,d,h,.03,shade=castan)
for u,v,h in ((-4.6,5.2,1.8),(-4.4,6.9,2.),(-4.5,9.4,2.1),(-4.4,11.,1.9),(-5.,-.2,1.5),(-4.8,-3.7,1.6),(4.8,4.1,1.8),(4.9,5.9,2.),(4.7,8.4,1.9),(4.9,10.8,2.)):
    pom(*oras(u,v),h,.07)
crang()
# Yards.
for plan in curti:
    x0, x1 = min(x for x,_ in plan), max(x for x,_ in plan)
    d0, d1 = min(d for _,d in plan), max(d for _,d in plan)
    found = 0
    for _ in range(160):
        x, d, h = wood.uniform(x0,x1), wood.uniform(d0,d1), wood.uniform(1.3,2.1)
        inside = all((b[0]-a[0])*(d-a[1]) > (b[1]-a[1])*(x-a[0]) for a,b in zip(plan,plan[1:]+plan[:1]))
        if inside and plots.fits(x,d,.55*h,.55*h) and found < 9:
            copac(x,d,0.,h,sprigs=13)
            plots.reserve(x,d,.5*h,.5*h)
            found += 1
crang()


def tufa(x, d, z, r, shade=tei):
    """A garden bush."""
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        ramura(xyz(x+.4*r*cos(a),d+.4*r*sin(a),z+.45*r),.75*r,.7*r,shade,7)
    span.finish()


# Parcul Central, and the lime trees by the market.
for x,d,h in ((13.6,-22.9,2.6),(13.2,-25.6,2.1),(18.9,-27.,2.5),(18.6,-25.4,2.9),(20.8,-28.,2.8),(22.6,-29.2,2.6),(15.4,-22.8,2.9),(17.2,-23.6,2.7),(20.2,-26.7,2.4)):
    pom(x,d,h,.06,shade=castan)
for x,d,h in ((-13.7,-15.5,1.9),(-14.4,-13.3,1.8),(-19.6,-10.,1.9),(-21.6,-9.2,2.),(-21.4,-11.2,1.9),(-13.,-14.2,1.7)):
    pom(x,d,h)
crang()
# The gardens of Strada Dragalina and the wooded slope, thinned out where the river should show.
for x,d,h in ((-2.9,-42.9,1.7),(-5.,-44.2,1.9),(-7.4,-44.6,2.1),(-9.4,-45.2,2.5),(-3.5,-48.6,2.8),(-6.2,-49.2,3.3),(-8.6,-50.4,4.),(-3.,-53.2,3.),(-5.4,-54.4,3.8),
              (3.4,-41.,1.7),(5.4,-41.8,2.1),(7.4,-42.6,2.6),(9.6,-43.2,3.2),(3.3,-46.6,2.4),(5.9,-47.,3.),(8.6,-47.6,3.9),(3.6,-51.,3.),(6.6,-51.8,4.),(9.6,-52.2,4.7)):
    copac(x,d,deal(x,d)-.03,h,1.08,(tei,castan,fag)[int(9*wood.random())%3],32,13,.74)
    plots.reserve(x,d,.6*h,.6*h)
crang()
for x0,x1,n,lo,hi in ((-36.,-10.,46,1.6,2.8),(10.,29.,40,2.2,4.2)):
    for _ in range(n):
        x, o = wood.uniform(x0,x1), wood.uniform(6.6,34.)
        d, h = mal(x,-o), wood.uniform(lo,hi)*(.62 if o < 11 else 1.)
        if plots.fits(x,d,.5*h,.5*h):
            copac(x,d,deal(x,d)-.03,h,1.05,wood.choice((tei,castan,fag)))
            plots.reserve(x,d,.55*h,.55*h)
crang()
for i in range(54):
    x = -33.+.62*i if i < 47 else 3.+1.1*(i-47)
    d = mal(x,-6.3-wood.uniform(0.,1.3))
    if plots.fits(x,d,.4,.4) and not -2.4 < x < 1.6:
        tufa(x,d,deal(x,d),wood.uniform(.26,.42),(tei,salcia,fag)[i%3])
for x,o in ((-14.6,2.75),(-9.4,2.8),(-8.8,2.75),(4.4,2.8),(8.9,2.75),(11.3,2.8),(17.2,2.8),(-5.4,-2.8),(4.8,-2.8),(5.5,-2.85),(12.6,-2.8),(-13.4,-2.8)):
    tufa(x,mal(x,o),-.5,.34,salcia)
crang()




def flori(x, d, z, r):
    """A clump of summer flowers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    ramura(xyz(x,d,z+.06),r,.12,(1,2),6)
    for i in range(7):
        a, t = 2.4*i, r*sqrt((i+.5)/7)
        ramura(xyz(x+t*cos(a),d+t*sin(a),z+.17),.09,.05,(wood.choice((11,12,13,14)),)*2,2)
    span.finish()


for (a,b),(x,d) in zip(trepte,trepte[1:]):
    n = round(hypot(x-a,d-b)/.95)
    for i in range(n):
        for s in (-1,1):
            X, D = a+(x-a)*(i+.5)/n+s*1.18, b+(d-b)*(i+.5)/n
            flori(X,D,deal(X,D),wood.uniform(.2,.28))
for x,d in ((-2.9,-21.9),(-2.4,-22.1),(-1.9,-22.3),(-4.7,-18.4),(-4.5,-17.9),(1.4,-19.9),(1.4,-20.4)):
    flori(x,d,.03,.24)
crang()


group('20  •  Oameni și lumini')
r = Random(1316)
haine = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
drum = [(x,mal(x,r.uniform(3.85,4.7)),.03,r.choice((1,2,2,3))) for x in (r.uniform(-16.,20.) for _ in range(34))]
drum += [(x+r.uniform(-.3,.3),d+r.uniform(-.2,.2),.045,2) for x,d in ((-3.6,-19.9),(-2.4,-17.9),(-.4,-20.4),(.2,-18.6),(-3.1,-18.9),(-.6,-17.7),(.9,-22.),(-2.6,-20.6))]
drum += [(ulita(d)+r.uniform(-.6,.6),d,.01,r.choice((1,2,2,3))) for d in (r.uniform(-22.,-9.) for _ in range(15))]
for _ in range(5):
    v = r.uniform(-3.4,3.4)
    drum.append((punte[0]-sin(sens)*v+r.uniform(-.3,.3),punte[1]+cos(sens)*v,.06,r.choice((1,2,2))))
drum += [(*oras(r.uniform(-5.6,-2.6),r.uniform(-5.4,-1.)),.045,r.choice((1,2,2,3))) for _ in range(7)]
drum += [(*oras(r.uniform(-2.4,6.9),r.uniform(-5.4,-.9)),.045,r.choice((1,2,2,3,4))) for _ in range(27)]
drum += [(*oras(r.uniform(6.4,7.),r.uniform(1.6,12.)),.045,2) for _ in range(8)]
drum += [(x+r.uniform(-.3,.3),d,.02,r.choice((1,2))) for x,d in ((-15.6,-13.4),(-17.2,-12.2),(-18.2,-13.3),(-16.4,-14.8),(-19.4,-12.6))]
strollers('Clujeni',9,drum,haine,.36)
sus = [(x+r.uniform(-.4,.4),d,0.,r.choice((1,2,2))) for x,d in ((.1,-38.4),(.5,-40.6),(-.3,-43.8),(-.8,-46.8),(-.1,-49.6),(.4,-52.3),(-.1,-56.),(.3,-63.))]
sus += [(x,mal(x,-5.62),0.,2) for x in (-9.,-6.3,-3.4,3.4,6.8,10.2,13.8)]
strollers('Pe trepte',10,sus,haine,.36,ground=lambda x,d,z: deal(x,d)+(.06 if abs(x) < 1.7 else .0))

p, lumini = city_parts(), []
stalpi = [(x,mal(x,3.86),.02,1.5) for x in (-15.6,-12.5,-9.4,-6.2,-2.35,5.6,8.7,11.8,15.4,19.)]
stalpi += [(ulita(d)+s*1.0,d,.0,1.7) for d,s in ((-21.4,1),(-18.4,-1),(-15.2,1),(-12.,-1),(-9.4,1))]
stalpi += [(x,d,.04,1.5) for x,d in ((-4.4,-19.5),(-2.4,-16.9),(.3,-18.),(-.2,-21.6))]
stalpi += [(*oras(u,v),.045,1.6) for u,v in ((-3.2,-2.4),(-.4,-5.2),(2.6,-3.),(2.9,1.9),(7.,-1.2),(7.1,3.6),(6.7,8.),(-3.4,8.1),(-3.,12.2))]
stalpi += [(x,d,.06,1.4) for x,d in ((14.6,-26.7),(17.8,-28.),(21.2,-29.4))]
stalpi += [(x,d,.02,1.4) for x,d in ((-14.9,-12.2),(-18.,-10.6),(-19.6,-14.))]
for (a,b),(x,d) in zip(trepte,trepte[1:]):
    for k,s in ((.16,-1),(.62,1)):
        X, D = a+(x-a)*k+s*1.02, b+(d-b)*k
        stalpi.append((X,D,deal(X,D),1.7))
stalpi += [(x,mal(x,-5.62),deal(x,mal(x,-5.62)),1.4) for x in (-4.6,-8.2,-12.,-16.4,-21.,-26.,4.6,8.4,12.6,17.)]
for x,d,z,watts in stalpi:
    felinar(p,x,d,z,1.12)
    lumini.append((x,d,z+1.2,watts))
p.draw('Felinare',0,0,0)
for x,d,z,watts in lumini:
    lamp('Felinar',xyz(x,d,z),34.*watts,.1,'ffc47c')
for u,v,w,(a,b,e),watts in ((-1.7,-3.8,1.3,(-.6,0.,2.6),130.),(2.9,-3.8,1.5,(.7,0.,2.9),130.),(-5.6,1.,.4,(-3.1,2.5,5.),120.),(-5.4,7.2,.3,(-1.9,6.4,1.6),90.),
                            (-3.4,-.8,3.4,(-2.6,1.9,8.),60.), (-1.,1.,6.1,(-2.5,2.4,10.2),95.), (-4.6,.8,6.1,(-2.8,2.5,10.2),80.)):
    lamp('Sfântul Mihail • reflector',xyz(*c.point(u,v,w)),watts,.4,'ffd9a8',xyz(*c.point(a,b,e)))
lamp('Matei Corvin • reflector',xyz(*oras(5.6,-2.6),.3),46.,.3,'ffd9a8',xyz(*oras(5.1,-.3),1.8))
for u,v,w,(a,b,e),watts in ((.4,-2.4,.2,(.6,0.,1.9),70.),(-2.4,3.2,.2,(-1.,3.2,1.),50.)):
    lamp('Franciscani • reflector',xyz(*f.point(u,v,w)),watts,.4,'ffd9a8',xyz(*f.point(a,b,e)))
