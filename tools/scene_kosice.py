"""Košice. St Elisabeth's Cathedral on the lens of Hlavná, below Hradová and the Slovak Ore Mountains.

The camera looks along 357 degrees, almost due north, so the west and the evening sun lie on the left. St Elisabeth 48.7202 N 21.2581 E,
the State Theatre 48.7217 N 21.2573 E, Hradová 48.7614 N 21.2369 E. Hlavná runs along 340 degrees: it comes in at the lower right, opens
round the cathedral and leaves to the upper left. The church shows its long south side and, at an angle, its west front with both towers.
"""
from math import acos, atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16.5, 215., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage

plots, paint = Plots(), Random(1369)

for name,tone,shade in (
        ('Omietka smotana','f4e3c0','d8bd8c'), ('Omietka žltá','efcf88','cfa253'), ('Omietka okrová','dcab6d','b88049'),
        ('Omietka ružová','e6b5a0','c58c77'), ('Omietka zelená','c6d0ad','98a67e'), ('Omietka modrá','bccdd4','8c9fab'),
        ('Omietka sivá','d5cdc1','b0a596'), ('Omietka biela','f6efe2','dacdb9'), ('Omietka marhuľa','efc094','d29a69'),
        ('Štuk','fbf4e6','e2d5bf'), ('Divadlo','f6dfa8','dabb78'), ('Dlažba','ab9d8b','85786a'), ('Mačacie hlavy','94897d','71675d'),
        ('Pás','c8bcaa','a3967f'), ('Tráva','78964a','4f6a34'), ('Chodník','b9a583','937f61')):
    surface(name,tone,.77,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Kameň dómu','d6c4a1','a8926d'), ('Kameň svetlý','e8dabb','c4b08a'), ('Kameň tmavý','a8916c','7b6748'),
                        ('Urban','d2ccc2','aaa298'), ('Žula','a39a90','7d746b')):
    surface(name,tone,.75,texture=(shade,(2.6,2.8,3.1),.017))
city_bond(material('Kameň dómu'),course=.13)
city_paving(material('Mačacie hlavy'),.42,.21,.2)
city_paving(material('Dlažba'),.66,.33,.2)
for name,tone,shade in (('Škridla','a9593f','75402e'), ('Škridla tmavá','8a4b38','5f3528'), ('Škridla svetlá','bf7550','935238'),
                        ('Škridla stará','96644f','694637'), ('Škridla hnedá','7c5a4a','553c32'), ('Plech','868c8b','636b6b')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Medenka','8fbda8',.5,.2,('5a8c7c',(3.1,3.3,1.4),.012))
surface('Vitráž','38404a',.5,texture=('1f242c',(3.,3.,3.),.004),glow=.16)
surface('Zlato','edbd5a',.3,.65)
surface('Bronz','6f5c47',.42,.5,('3f342a',(3.,3.,2.),.012))
surface('Liatina','2f3735',.45,.35)
surface('Drevo','74503a',.62,texture=('4b3021',(4.,4.,.6),.012))
surface('Plátno','fbf3e0',.7)
surface('Svetlo','ffe6b0',.3,glow=5.4)
roofs = ('Škridla','Škridla tmavá','Škridla svetlá','Škridla stará','Škridla hnedá','Škridla','Škridla tmavá','Škridla stará')
plasters = ('Omietka smotana','Omietka žltá','Omietka okrová','Omietka ružová','Omietka zelená','Omietka smotana','Omietka modrá',
            'Omietka sivá','Omietka biela','Omietka marhuľa')
panes = ('cool','cool','smoke','cool','curtain','cool','honey','cool','amber','smoke','honey','cool')


def glazura(name, axis, w=.72, h=.92):
    """Glazed tiles with a net of diamonds, w wide and h tall. axis is the one that runs along the eaves."""
    mat = surface(name,'ffffff',.42,texture=('bdb6ad',(3.,3.2,3.6),.012))
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new

    def op(kind, *values):
        node = new('ShaderNodeMath')
        node.operation = kind
        for socket,v in zip(node.inputs,values):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node.outputs[0]
    split, ramp, mix = new('ShaderNodeSeparateXYZ'), new('ShaderNodeValToRGB'), new('ShaderNodeMixRGB')
    link(nt.nodes['Texture Coordinate'].outputs['Object'],split.inputs[0])
    a, b = op('DIVIDE',split.outputs[axis],w), op('DIVIDE',split.outputs['Z'],h)
    link(op('MINIMUM',op('PINGPONG',op('ADD',a,b),.5),op('PINGPONG',op('SUBTRACT',a,b),.5)),ramp.inputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ramp.color_ramp.elements
    for _ in range(3):
        stops.new(.2)
    for stop,at,tone in zip(stops,(0.,.075,.15,.37,.44),('efcf8a','41604b','a9512f','41604b','efcf8a')):
        stop.position, stop.color = at, color(tone)
    tiles = nt.nodes['Principled BSDF'].inputs['Base Color']
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', 1.
    link(tiles.links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],tiles)
    city_bond(mat,course=.1)['bake_density'] = 1.5


glazura('Glazúra pozdĺž','X')
glazura('Glazúra naprieč','Y')


class Plot(city_parts):
    """Local axes inside a shared batch: u along a wall that faces -v, w up."""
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


def krivka(points):
    """A smooth curve x(d) through (d, x) points, straight beyond both ends."""
    def slope(i):
        (a,x),(b,y) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        return (y-x)/(b-a)

    def at(d):
        for i,((a,x),(b,y)) in enumerate(zip(points,points[1:])):
            if d < a:
                return x+(d-a)*slope(i)
            if d <= b:
                h, t = b-a, (d-a)/(b-a)
                return (1+2*t)*(1-t)**2*x+t*(1-t)**2*h*slope(i)+t*t*(3-2*t)*y-t*t*(1-t)*h*slope(i+1)
        return y+(d-b)*slope(len(points)-1)
    return at


# The house fronts on both sides of Hlavná. The street widens to a lens round the cathedral.
west = krivka([(-66.,9.2),(-50.,6.4),(-40.,4.3),(-30.,1.2),(-20.,-2.9),(-10.,-7.1),(0.,-9.9),(8.,-11.5),(16.,-12.4),(25.,-12.6),(45.,-13.4),
               (70.,-15.)])
east = krivka([(-66.,17.8),(-50.,15.2),(-40.,13.8),(-30.,12.9),(-20.,12.2),(-10.,11.6),(0.,10.9),(7.,9.8),(12.,8.),(16.,5.2),(20.,1.7),(25.,-2.7),
               (31.,-6.7),(38.,-9.5),(45.,-11.),(70.,-12.8)])
skyline = .421
town = bd.City('Košice',1242,near=12.,far=104.,top=skyline,level=-.03,turn=.2,shrink=.42,cell=(9.4,8.),storey=.56,pitch=.42,haze=(.05,.46),
               paint=60.,start=13.)


def ground(x, d):
    return 0. if d < 12. else town.ground(x,d)+.03


group('12  •  Dóm svätej Alžbety')
K, axis, heart = .175, .34, (.6,0.)   # metres per real metre, the choir points right and away


def ogiva(u, z, w, h, n=5):
    """Outline of a pointed arch above a sill at z, anticlockwise."""
    s, a = z+h-w*sin(acos(.5)), acos(.5)
    right = [(u-w/2+w*cos(a*i/n),s+w*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def ram(f, outer, inner, out, m, back=0.):
    """A moulded frame between two outlines of equally many points, out metres proud of the wall."""
    n = len(outer)
    f.add([(u,-v,z) for line,v in ((outer,back),(outer,out),(inner,out),(inner,back)) for u,z in line],
          [(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)],m)


def gotika(f, u, z, w, h, lights=2, border=.42, out=.36, m='Kameň svetlý', glass='Vitráž'):
    """A traceried window in the wall v = 0. w and h measure the glass above the sill at z."""
    inner, spring = ogiva(u,z,w,h), z+h-.866*w
    f.face([(a,-.05,b) for a,b in inner],glass)
    ram(f,ogiva(u,z-.7*border,w+2*border,h+1.8*border),inner,out,m)
    if lights < 2:
        return
    p = w/lights
    for i in range(1,lights):
        f.block(u-w/2+i*p,-.14,(z+spring)/2,.17,.2,spring-z,m)
    for i in range(lights):
        x = u-w/2+(i+.5)*p
        archivolt(f,x,-.22,spring-.12*p,.4*p,.62*p,.12*p,.16,m,steps=4)
    archivolt(f,u,-.24,spring+.36*w,.17*w,.17*w,.06*w,.18,m,steps=9,start=0,stop=2*pi)


def opora(f, u, w, stages, m, slope=1.2):
    """A buttress on the wall v = 0. stages lists (height, projection) upwards."""
    line = [(0.,-.1),(-stages[0][1],-.1)]
    for (h,e),(_,g) in zip(stages,[*stages[1:],(0.,0.)]):
        line += [(-e,h),(-g,h+slope*(e-g))]
    n = len(line)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in line],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def fiala(q, u, v, z, w, h, m='Kameň svetlý'):
    """A pinnacle: square shaft, small gables, tapering spirelet."""
    q.block(u,v,z+.23*h,w,w,.46*h,m)
    rings(q,[[(u+a*r,v+b*r,z+t*h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for t,r in ((.46,.66*w),(.52,.66*w),(.56,.4*w),(.97,.05*w))],m)
    q.block(u,v,z+.9*h,.34*w,.34*w,.06*h,m)


def odsad(pts, e):
    """Push an anticlockwise outline outwards by e, with mitred corners."""
    out, n = [], len(pts)
    for i in range(n):
        (a,b),(u,v),(p,q) = pts[i-1], pts[i], pts[(i+1)%n]
        s, t = hypot(u-a,v-b), hypot(p-u,q-v)
        x, y, X, Y = (v-b)/s, (a-u)/s, (q-v)/t, (u-p)/t
        k = e/(1+x*X+y*Y)
        out.append((u+k*(x+X),v+k*(y+Y)))
    return out


def pas(q, pts, z, h, e, m='Kameň svetlý'):
    """A string course of height h that stands e out of an outline."""
    n, wide = len(pts), odsad(pts,e)
    q.add([(u,v,w) for line,w in ((pts,z-.5*e),(wide,z),(wide,z+h),(pts,z+h+.7*e)) for u,v in line],
          [(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)],m)


def steny(q, pts):
    """One Plot for every wall of an anticlockwise outline, with its length."""
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        yield Plot(q,a,b,0.,atan2(d-b,c-a)), hypot(c-a,d-b)


def hranol(q, u0, u1, profile, m, cap=None):
    """Extrude an anticlockwise (v, w) profile along u."""
    n = len(profile)
    vs = [(u,v,z) for u in (u0,u1) for v,z in profile]
    q.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    q.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))],cap or m)


def stit(f, half, eave, top, thick, m, lancets=5):
    """A gable with stepped blind lancets, crockets and a finial, in the wall v = 0."""
    polygon(f,[(-half,eave),(half,eave),(0.,top)],-.12,thick,m)
    slope = (top-eave)/half
    for s in (-1,1):
        f.tube((s*(half+.1),-.05,eave),(0.,-.05,top+.1),.36,'Kameň svetlý',n=4)
        for i in range(1,8):
            t = i/8
            f.block(s*half*(1-t),-.1,eave+t*(top-eave)+.52,.42,.42,.46,'Kameň svetlý')
    for i in range(lancets):
        u = (i-(lancets-1)/2)*1.62*half/lancets
        h = (half-abs(u)-.9)*slope*.8
        gotika(f,u,eave+1.,.9*half/lancets,max(1.9,h),1,.22,.26,glass='Kameň tmavý' if i%2 else 'Vitráž')
    f.vertical(0.,.2,top-.2,top+1.9,.16,'Kameň svetlý',n=5)
    for r,z in ((.62,top+.9),(.4,top+1.5)):
        lathe(f,0.,.2,[(z-.2,.12),(z,r),(z+.24,.12)],'Kameň svetlý',6)


def vezicka(q, u, v, z0, z1, r, tip, m='Kameň dómu', cap='Kameň svetlý'):
    """A slim octagonal stair turret with a stone spirelet."""
    lathe(q,u,v,[(z0,1.12*r),(z0+1.2,1.12*r),(z0+1.5,r),(z1,r)],m,8,pi/8)
    for z in (z0+.35*(z1-z0),z0+.7*(z1-z0),z1-.35):
        lathe(q,u,v,[(z,1.02*r),(z+.12,1.2*r),(z+.42,1.2*r),(z+.6,1.02*r)],cap,8,pi/8,caps=False)
    lathe(q,u,v,[(z1,1.18*r),(z1+.5,.86*r),(tip,.05*r)],cap,8,pi/8)
    for k in range(8):
        a = k*pi/4
        q.block(u+1.05*r*cos(a),v+1.05*r*sin(a),z1+.55,.34*r,.34*r,1.1,cap)


def osmuholnik(r, turn=pi/8):
    """Corners of an octagon whose sides lie r from its middle."""
    return [(r/cos(pi/8)*cos(turn+k*pi/4),r/cos(pi/8)*sin(turn+k*pi/4)) for k in range(8)]


def dom_alzbety(p):
    """St Elisabeth's in real metres: u towards the choir, v north, the crossing at the origin."""
    q = Plot(p,*heart,0.,axis,K)
    stone, dressed = 'Kameň dómu', 'Kameň svetlý'
    a, eave, ridge, arm = 5.9, 24.6, 37.6, 18.6
    vessel = [(-25.,-a),(30.44,-a),(33.9,-2.44),(33.9,2.44),(30.44,a),(-25.,a)]
    cross = [(-a,-arm),(a,-arm),(a,arm),(-a,arm)]
    for body in (vessel,cross):
        rings(q,[[(u,v,z) for u,v in body] for z in (0.,eave)],stone)
        rings(q,[[(u,v,z) for u,v in odsad(body,e)] for e,z in ((.42,0.),(.42,1.5),(0.,1.9))],stone,False)
        pas(q,body,eave-1.1,.5,.42)
    # Both side aisles, under one low roof on either side of the nave.
    for s in (-1,1):
        q.block(-11.45,s*11.45,6.7,11.1,11.1,13.4,stone)
        q.block(-21.,s*7.7,8.5,8.,3.6,17.,stone)
    south = Plot(q,0.,-17.,0.,0.)
    pas(q,[(-17.,-17.),(-5.9,-17.),(-5.9,-5.9),(-17.,-5.9)],12.5,.5,.36)
    for u in (-14.2,-8.6):
        gotika(south,u,3.3,3.,8.,3)
        gotika(Plot(q,0.,-a),u,20.4,2.1,3.1,2,.3,.26)
    for u in (-16.4,-11.4):
        opora(south,u,1.1,[(5.,2.3),(10.6,1.5)],stone)
        fiala(south,u,-.75,11.2,1.,6.4)
    # Polygonal chapels step back from the transept to the choir.
    for outline,top in (([(a,-a),(a,-14.),(7.7,-16.2),(10.9,-16.2),(12.7,-14.),(12.7,-a)],20.4),
                        ([(12.7,-a),(12.7,-10.),(14.4,-11.9),(17.1,-11.9),(18.8,-10.),(18.8,-a)],19.4)):
        rings(q,[[(u,v,z) for u,v in outline] for z in (0.,13.4)],stone)
        pas(q,outline,12.6,.5,.4)
        rim = [(u,v,13.3) for u,v in odsad(outline,.6)]
        peak = (.5*(outline[0][0]+outline[-1][0]),-a-.1,top)
        q.add([*rim[:5],rim[5],peak],[(i,i+1,6) for i in range(5)],'Škridla tmavá')
        for i,(f,w) in enumerate(steny(q,outline)):
            if 1 <= i <= 3:
                gotika(f,w/2,3.6,min(1.9,.58*w),7.4,2 if w > 2.9 else 1,.32,.3)
            if 1 <= i <= 4:
                opora(f,0.,.95,[(5.,1.7),(10.8,1.05)],stone)
                fiala(f,0.,-.55,11.4,.8,5.)
    # The choir: tall windows between buttresses with pinnacles.
    wall = Plot(q,0.,-a)
    for u in (21.8,27.4):
        gotika(wall,u,5.6,2.9,16.4,3)
    for u in (19.,24.6):
        opora(wall,u,1.2,[(8.,2.7),(16.,1.9),(21.4,1.1)],stone)
        fiala(wall,u,-.7,21.8,1.,7.6)
    for f,w in list(steny(q,vessel))[1:4]:
        gotika(f,w/2,5.6,2.7,16.4,3)
    for (u,v),turn in zip(vessel[1:5],(pi/8,3*pi/8,5*pi/8,7*pi/8)):
        f = Plot(q,u,v,0.,turn)
        opora(f,0.,1.2,[(8.,2.9),(16.,2.1),(21.4,1.2)],stone)
        fiala(f,0.,-.8,21.8,1.,7.6)
    # The south front of the transept with its porch.
    f = Plot(q,0.,-arm)
    gotika(f,0.,10.6,5.6,12.6,5,.6,.55)
    stit(f,6.3,eave,39.4,.9,stone)
    for s in (-1,1):
        vezicka(q,s*6.2,-arm+.1,0.,29.5,1.12,36.4)
    q.block(0.,-arm-1.9,3.9,10.4,3.8,7.8,stone)
    pas(q,[(-5.2,-arm-3.8),(5.2,-arm-3.8),(5.2,-arm),(-5.2,-arm)],7.4,.5,.3)
    porch = Plot(q,0.,-arm-3.8)
    for u in (-2.45,2.45):
        gotika(porch,u,.3,3.,6.1,1,.45,.4,glass='reveal')
    for u in (-5.,0.,5.):
        opora(porch,u,.8,[(4.,.9),(7.,.5)],dressed)
        fiala(porch,u,.3,7.8,.8,4.4)
    for i in range(9):
        q.block(-4.4+1.1*i,-arm-3.6,8.6,.42,.3,1.,dressed)
    q.block(0.,-arm-3.6,9.2,10.4,.42,.3,dressed)
    for k,turn in ((-1,-pi/2),(1,pi/2)):
        gotika(Plot(q,k*a,0.,0.,turn),k*12.,17.4 if k < 0 else 15.6,2.3,5.,2,.32,.3)
    # West front. Its middle stands between the towers.
    f = Plot(q,-25.,0.,0.,-pi/2)
    gotika(f,0.,12.4,5.2,11.,5,.6,.5)
    stit(f,6.3,eave,39.4,.9,stone)
    for s in (-1,1):
        vezicka(q,-24.9,s*6.2,14.,29.5,1.05,36.2)
        gotika(f,s*7.7,7.4,1.5,6.,1)
    polygon(f,[(-4.1,0.),(4.1,0.),(4.1,7.6),(0.,12.),(-4.1,7.6)],-1.5,1.6,dressed)
    for i,(w,h) in enumerate(((5.8,8.8),(4.9,7.9),(4.,7.))):
        ram(f,ogiva(0.,.1,w,h),ogiva(0.,.1,w-.7,h-.6),2.1-.2*i,stone if i%2 else dressed,1.45)
    f.face([(u,-1.53,z) for u,z in ogiva(0.,.1,3.3,6.4)],'Kameň tmavý')
    for s in (-1,1):
        f.block(s*.72,-1.6,1.9,1.3,.12,3.6,'Drevo')
        fiala(f,s*4.5,-1.,0.,1.1,13.4)
    f.block(0.,-2.6,.25,9.,2.4,.5,'Žula')
    # Matthias tower, short, and Sigismund tower with its Rococo helmet.
    for v,square,top in ((-13.75,26.4,34.8),(13.75,32.6,44.4)):
        t = Plot(q,-21.25,v)
        frieze(t,0.,0.,[(0.,9.3,9.3),(1.6,9.3,9.3),(2.1,8.5,8.5),(square,8.5,8.5)],stone)
        box4 = [(-4.25,-4.25),(4.25,-4.25),(4.25,4.25),(-4.25,4.25)]
        levels = [square*i/3 for i in range(4)]
        for z in levels[1:]:
            pas(t,box4,z-.6,.5,.4)
        for turn in (0.,-pi/2):
            g = Plot(t,4.25*sin(turn),-4.25*cos(turn),0.,turn)
            for i,z in enumerate(levels[:3]):
                gotika(g,0.,z+2.2,1.7+.3*i,levels[1]-3.9,1 if i < 2 else 2,.36,.32)
            for s in (-1,1):
                opora(g,s*3.62,1.25,[(levels[1]-1.,1.5),(levels[2]-1.,1.),(levels[3]-2.2,.55)],stone)
        for x,y in box4:
            fiala(t,.9*x,.9*y,square,1.1,6.4)
        r = 4. if v < 0 else 3.85
        ring = osmuholnik(r)
        lathe(t,0.,0.,[(square,r/cos(pi/8)),(top,r/cos(pi/8))],stone,8,pi/8)
        pas(t,ring,square+.4,.6,.4)
        pas(t,ring,top-.9,.6,.55)
        for i,(g,w) in enumerate(steny(t,ring)):
            if i in (3,4,5,6):
                gotika(g,w/2,square+1.8,1.5,5.2,2,.34,.3)
                if v > 0:
                    g.face([(w/2+1.2*cos(k*pi/8),-.12,top-2.6+1.2*sin(k*pi/8)) for k in range(16)],'Štuk')
                    archivolt(g,w/2,-.24,top-2.6,1.15,1.15,.26,.24,'Zlato',steps=14,start=0,stop=2*pi)
                    g.block(w/2,-.17,top-2.2,.16,.08,1.,'Liatina')
                    g.block(w/2+.32,-.17,top-2.6,.7,.08,.16,'Liatina')
        if v < 0:
            lathe(t,0.,0.,[(top,4.75),(top+.5,4.9),(top+.5,4.4)],dressed,8,pi/8)
            for g,w in steny(t,osmuholnik(4.3)):
                g.block(w/2,0.,top+1.7,w,.3,.3,dressed)
                for k in range(6):
                    g.block(w*(k+.5)/6,0.,top+1.,.26,.26,1.2,dressed)
                fiala(g,0.,0.,top,.7,3.6)
            lathe(t,0.,0.,[(top+.5,3.9),(top+5.6,.24),(top+5.8,.2)],'Škridla tmavá',8,pi/8)
            t.vertical(0.,0.,top+5.4,top+8.2,.09,'Zlato',n=5)
            lathe(t,0.,0.,[(top+6.2,.1),(top+6.6,.36),(top+7.,.1)],'Zlato',8)
        else:
            z = top
            lathe(t,0.,0.,[(z-.2,4.9),(z+.3,5.),(z+.7,4.75),(z+1.5,4.05),(z+2.7,3.62),(z+4.,3.3),(z+5.1,2.7),(z+5.9,1.95),(z+6.3,1.6)],
                  'Medenka',16,pi/16)
            lathe(t,0.,0.,[(z+6.3,1.3),(z+8.9,1.3)],'Medenka',8,pi/8)
            for g,w in steny(t,osmuholnik(1.22)):
                g.face([(x,-.04,y) for x,y in ogiva(w/2,z+6.8,.56,1.7,3)],'reveal')
            lathe(t,0.,0.,[(z+8.9,1.75),(z+9.2,1.8),(z+9.7,1.5),(z+10.3,1.72),(z+11.,1.6),(z+11.7,.9),(z+12.2,.42),(z+14.,.1)],'Medenka',12)
            lathe(t,0.,0.,[(z+13.8,.1),(z+14.2,.42),(z+14.6,.1)],'Zlato',8)
            t.vertical(0.,0.,z+14.,z+17.4,.1,'Zlato',n=5)
            for w,h in ((1.3,16.),(.8,16.7)):
                t.block(0.,0.,z+h,w,.14,.2,'Zlato')
    # A copper turret for the small bell rides on the crossing.
    lathe(q,0.,0.,[(ridge-1.6,1.),(ridge+3.4,.85),(ridge+3.8,1.15),(ridge+4.2,.8),(ridge+13.4,.06)],'Medenka',8,pi/8)
    for g,w in steny(q,osmuholnik(.93)):
        g.face([(x,-.03,y) for x,y in ogiva(w/2,ridge+.6,.42,2.3,3)],'reveal')
    lathe(q,0.,0.,[(ridge+13.2,.06),(ridge+13.6,.32),(ridge+14.,.06)],'Zlato',8)


def strecha_domu():
    """The patterned roofs lie in church coordinates, so that the net of diamonds follows the eaves."""
    b = city_parts()
    r = Plot(b,scale=K)
    a, eave, ridge, e = 5.9, 24.7, 37.7, 6.5
    low = ridge-(ridge-eave)*e/a
    along, over, top = 'Glazúra pozdĺž', 'Glazúra naprieč', (0.,0.,ridge)
    r.face([(-25.,-e,low),(-e,-e,low),top,(-25.,0.,ridge)],along)
    r.face([(e,-e,low),(30.68,-e,low),(28.,0.,ridge),top],along)
    r.face([(-e,e,low),(-25.,e,low),(-25.,0.,ridge),top],along)
    r.face([(30.68,e,low),(e,e,low),top,(28.,0.,ridge)],along)
    for (u,v),(s,t),m in (((30.68,-e),(34.5,-2.68),along),((34.5,-2.68),(34.5,2.68),over),((34.5,2.68),(30.68,e),along)):
        r.face([(u,v,low),(s,t,low),(28.,0.,ridge)],m)
    for s in (-1,1):
        end = s*18.2
        for line in ([(-e,-e*-s,low),(-e,end,low),(0.,end,ridge),top],[(e,end,low),(e,e*s,low),top,(0.,end,ridge)]):
            r.face(line if s < 0 else line[::-1],over)
        # Low roofs over the aisles.
        aisle = [(-17.3,s*17.6,13.2),(-5.6,s*17.6,13.2),(-5.6,s*5.8,20.),(-17.3,s*5.8,20.)]
        r.face(aisle if s < 0 else aisle[::-1],along)
        inner = [(-25.2,s*9.9,16.8),(-16.6,s*9.9,16.8),(-16.6,s*5.8,20.8),(-25.2,s*5.8,20.8)]
        r.face(inner if s < 0 else inner[::-1],along)
        r.tube((0.,s*1.2,ridge+.1),(0.,end,ridge+.1),.26,'Medenka',n=6)
        r.tube((-6.55,s*6.6,low),(-6.55,end,low),.24,'Medenka',n=6)
        r.tube((6.55,s*6.6,low),(6.55,end,low),.24,'Medenka',n=6)
        r.tube((-25.,s*6.6,low),(-6.6,s*6.6,low),.24,'Medenka',n=6)
        r.tube((6.6,s*6.6,low),(30.7,s*6.6,low),.24,'Medenka',n=6)
    r.tube((-25.,0.,ridge+.1),(28.,0.,ridge+.1),.26,'Medenka',n=6)
    for u in (-24.2,28.):
        r.vertical(u,0.,ridge,ridge+3.4,.1,'Zlato',n=5)
        lathe(r,u,0.,[(ridge+.9,.1),(ridge+1.3,.4),(ridge+1.7,.1)],'Zlato',8)
    b.draw('Glazovaná strecha dómu',*heart,0.,axis)


p = city_parts()
dom_alzbety(p)
p.draw('Dóm svätej Alžbety',0,0,0)
strecha_domu()


group('13  •  Hlavná')
shops, storey = .82, .66   # ground floors and the floors above


def obdlznik(u, z, w, h, e=0.):
    return [(u-w/2-e,z-e),(u+w/2+e,z-e),(u+w/2+e,z+h+e),(u-w/2-e,z+h+e)]


def oblok(u, z, w, h, n=6):
    """Outline of a round arch above a sill at z, anticlockwise."""
    s = z+h-w/2
    return [(u-w/2,z),(u+w/2,z)]+[(u+w/2*cos(i*pi/n),s+w/2*sin(i*pi/n)) for i in range(n+1)]


def tabula(f, pts, out, m):
    f.face([(u,-out,z) for u,z in pts],m)


def okno(f, u, z, w, h, trim, detail=1, top=0, glass=None):
    """A window in the wall v = 0. top adds a cornice (1) or a small gable (2)."""
    glass = glass or paint.choice(panes)
    pane = obdlznik(u,z,w,h)
    if detail < 1:
        return tabula(f,pane,.012,glass)
    if detail < 2:
        tabula(f,obdlznik(u,z,w,h,.045),.012,trim)
        tabula(f,pane,.022,glass)
        return
    ram(f,obdlznik(u,z,w,h,.05),pane,.036,trim)
    tabula(f,pane,.01,glass)
    f.block(u,-.016,z+.66*h,w,.014,.022,'Štuk')
    f.block(u,-.016,z+h/2,.02,.014,h,'Štuk')
    f.block(u,-.045,z-.06,w+.15,.09,.03,trim)
    if top == 1:
        f.block(u,-.055,z+h+.11,w+.17,.11,.04,trim)
    elif top == 2:
        polygon(f,[(u-w/2-.1,z+h+.08),(u+w/2+.1,z+h+.08),(u,z+h+.21)],-.07,.07,trim)


def markiza(f, u, z, w, m):
    f.face([(u-w/2,-.36,z-.15),(u+w/2,-.36,z-.15),(u+w/2,-.01,z),(u-w/2,-.01,z)],m)
    f.face([(u-w/2,-.36,z-.22),(u+w/2,-.36,z-.22),(u+w/2,-.36,z-.15),(u-w/2,-.36,z-.15)],m)


awnings = ('b5483a','Plátno','3f6b5a','Plátno','c98b3a','4a6685')


def fasada(f, w, floors, wall, trim, detail=2, shop=.6):
    """Windows, shops, a gateway and cornices on the wall v = 0 from u = 0 to w."""
    band = trim if detail > 1 else wall   # seen edge-on, white cornices would hide the colour of the wall
    top = shops+storey*(floors-1)+.12
    bays = max(2,round(w/.62))
    p = w/bays
    style, gate = paint.randrange(4), paint.randrange(bays)
    for k in range(1,floors):
        for i in range(bays):
            okno(f,(i+.5)*p,shops+storey*(k-1)+.16,min(.29,.48*p),.39 if k == 1 else .33,trim,detail,(0,1,2,1)[style] if k == 1 else 0)
    for i in range(bays):
        u = (i+.5)*p
        if i == gate:
            if detail:
                ram(f,oblok(u,0.,.52,.66),oblok(u,0.,.42,.61),.05,trim)
            tabula(f,oblok(u,0.,.42,.61),.012,paint.choice(('Drevo','reveal','Drevo')))
        elif paint.random() < shop:
            if detail:
                ram(f,obdlznik(u,.08,.72*p,.46,.04),obdlznik(u,.08,.72*p,.46),.03,paint.choice((trim,'Drevo','Liatina')))
            tabula(f,obdlznik(u,.08,.72*p,.46),.012,paint.choice(('honey','amber','cool','honey','smoke')))
            if detail > 1 and paint.random() < .4:
                markiza(f,u,.68,.92*p,paint.choice(awnings))
        else:
            okno(f,u,.2,min(.28,.46*p),.36,trim,min(1,detail))
    if detail:
        f.block(w/2,-.03,shops-.03,w,.06,.05,band)
        f.block(w/2,-.07,top-.05,w,.14,.1,band)
    if detail > 1:
        f.block(w/2,-.035,.04,w,.07,.1,'Žula')
        if style > 1:
            for u in (.06,w-.06):
                f.block(u,-.02,(shops+top)/2-.05,.1,.04,top-shops-.1,trim)


def svah(q, u0, u1, a, b, m, t=.05):
    """A slab of roof between u0 and u1 from the eave a to the ridge b, both (v, w)."""
    line = [a,b,(b[0],b[1]+t),(a[0],a[1]+t)]
    hranol(q,u0,u1,line if a[0] < b[0] else [(a[0],a[1]+t),(b[0],b[1]+t),b,a],m)


def vikier(f, u, a, h, s, wall, roof, trim, w=.46, t=.34, detail=1):
    """A dormer whose front stands a behind the wall v = 0, on a roof that climbs s per metre from the height h."""
    g = Plot(f,u+w/2,a,h+s*a,pi/2)
    long = (t+.17)/s
    hranol(g,0.,long,[(0.,-.15),(w,-.15),(w,t),(w/2,t+.17),(0.,t)],wall)
    for e,k in ((-.05,1),(w+.05,-1)):
        line = [(-.07,e,t-.03),(long,e,t-.03),(long,w/2,t+.2),(-.07,w/2,t+.2)]
        g.face(line if k > 0 else line[::-1],roof)
    g.face([(-.075,w+.05,t-.04),(-.075,-.05,t-.04),(-.075,w/2,t+.2)][::1],trim)
    okno(Plot(f,u-w/2,a,h+s*a),w/2,.05,.24,.25,trim,detail)


def komin(q, u, v, z0, z1, m='Omietka smotana'):
    q.block(u,v,(z0+z1)/2,.2,.3,z1-z0,m)
    q.block(u,v,z1+.02,.27,.37,.05,'Škridla stará')
    for s in (-.07,.07):
        q.vertical(u,v+s,z1+.04,z1+.16,.045,'Škridla',.035,5)


def strecha(q, w, l, h, rise, roof, wall, trim, kind, *, over=.13, dormers=(1,1), detail=1, chimneys=2):
    """The roof of a house w wide and l deep above walls of height h."""
    if kind == 'stit':
        # The gable faces the street and the ridge runs into the plot.
        g = Plot(q,w,0.,0.,pi/2)
        hranol(g,0.,l,[(0.,h),(w,h),(w/2,h+rise)],wall)
        drop = rise*over/(w/2)
        svah(g,.06,l+.05,(-over,h-drop),(w/2,h+rise),roof)
        svah(g,.06,l+.05,(w+over,h-drop),(w/2,h+rise),roof)
        steps = [(-.06,h-.1),(w+.06,h-.1),(w+.06,h+.12),(.78*w,h+.18),(.76*w,h+.56*rise),(.62*w,h+.62*rise),(.6*w,h+rise),(.5*w,h+1.16*rise)]
        steps += [(w-u,z) for u,z in steps[-2:1:-1]]
        polygon(q,steps,-.05,.13,wall)
        okno(q_front := Plot(q,0.,-.05),w/2,h+.24*rise,.27,.36,trim,min(2,detail+1),1)
        q_front.block(w/2,-.03,h+.62*rise,.3*w,.08,.05,trim)
        q_front.block(w/2,-.03,h+.14,w+.1,.08,.05,trim)
        for i in range(chimneys):
            komin(q,(.25,.75)[i%2]*w,l*(.45+.25*i),h+.2*rise,h+rise+.12)
        return
    if kind == 'valba':
        a, b = w/2+over, l/2+over
        flat = max(.03,a-.85*b)
        frieze(q,w/2,l/2,[(h-.06,2*a,2*b),(h,2*a,2*b),(h+rise,2*flat,.05)],roof)
        slope = rise/b
    elif kind == 'mansarda':
        k, up_ = .2*l, .62*rise
        hranol(q,0.,w,[(0.,h),(l,h),(l-k,h+up_),(l/2,h+rise),(k,h+up_)],wall)
        for v,s in ((0.,1),(l,-1)):
            svah(q,-.01,w+.01,(v-s*.17,h-.04),(v+s*k,h+up_),roof)
            svah(q,-.01,w+.01,(v+s*(k-.05),h+up_-.02),(l/2,h+rise),roof)
        slope = up_/k
    else:
        hranol(q,0.,w,[(0.,h),(l,h),(l/2,h+rise)],wall)
        drop = rise*over/(l/2)
        svah(q,-.01,w+.01,(-over,h-drop),(l/2,h+rise),roof)
        svah(q,-.01,w+.01,(l+over,h-drop),(l/2,h+rise),roof)
        slope = rise/(l/2)
    if kind != 'valba':
        q.tube((0.,l/2,h+rise+.05),(w,l/2,h+rise+.05),.04,roof,n=5)
    for f,n in ((q,dormers[0]),(Plot(q,w,l,0.,pi),dormers[1])):
        for i in range(n):
            u = w*(i+.5)/n+(.08*w*(-1)**i if n == 2 else 0.)
            if kind == 'mansarda':
                vikier(f,u,.06,h+.06,slope,trim,roof,trim,.42,.36,detail)
            else:
                vikier(f,u,.2*l if n < 3 else .16*l,h+.05,slope,wall if i%2 else trim,roof,trim,.44,.3,detail)
    if kind == 'sedlo' and detail:
        for f,n in ((q,dormers[0]),(Plot(q,w,l,0.,pi),dormers[1])):
            for i in range(paint.choice((0,1,2)) if n != 1 else 0):
                okienko(f,w*(.3+.4*i),.66 if n else .45,(-over,h-drop),(l/2,h+rise),paint.choice(('cool','cool','honey')))
    for i in range(chimneys):
        komin(q,(.2,.8,.5)[i]*w,l*(.38,.63,.4)[i],h+.4*rise,h+rise+paint.uniform(.14,.3),paint.choice(('Omietka smotana','redbrick','Omietka sivá')))


def pozarny(q, u, l, h, rise, wall):
    """A fire wall between two roofs, with a tiled cap."""
    hranol(q,u-.045,u+.045,[(-.05,h-.2),(l+.05,h-.2),(l+.05,h+.12),(l/2,h+rise+.19),(-.05,h+.12)],wall)
    svah(q,u-.08,u+.08,(-.09,h+.1),(l/2,h+rise+.19),'Škridla stará',.035)
    svah(q,u-.08,u+.08,(l+.09,h+.1),(l/2,h+rise+.19),'Škridla stará',.035)


def okienko(q, u, v, a, b, m='cool', t=.05):
    """A skylight on a slab of roof that climbs from a to b, both (v, w), at the share v of the way."""
    (s,z), (e,y) = a, b
    n, side = hypot(e-s,y-z), 1 if e > s else -1
    for w,h,lift,mat in ((.15,.17,.012,'Plech'),(.12,.14,.024,m)):
        pts = []
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            k = v+j*h/n
            pts.append((u+i*w,s+(e-s)*k-side*(y-z)/n*lift,z+(y-z)*k+abs(e-s)/n*lift+t))
        q.face(pts[::side],mat)


def kridlo(q, u0, u1, v0, v1, h, rise, wall, roof, trim, high, detail=1, gallery=False, gable=False):
    """A courtyard wing, under a lean-to roof or a gable. high = 1 puts its tall blind wall at u1, 0 at u0."""
    g, b, long = Plot(q,u1,v0,0.,pi/2), u1-u0, v1-v0
    if gable:
        f, rise = Plot(g,long,b,0.,pi) if high else g, .55*b
        hranol(g,0.,long,[(0.,-.3),(b,-.3),(b,h),(b/2,h+rise),(0.,h)],wall)
        for low in ((-.1,h-.2*rise/b),(b+.1,h-.2*rise/b)):
            svah(g,-.02,long+.08,low,(b/2,h+rise),roof,.045)
        slope = ((b+.1,h-.2*rise/b),(b/2,h+rise)) if high else ((-.1,h-.2*rise/b),(b/2,h+rise))
    elif high:
        body, low, top = [(0.,-.3),(b,-.3),(b,h),(0.,h+rise)], (b+.14,h-.14*rise/b), (-.03,h+rise)
        f = Plot(g,long,b,0.,pi)
    else:
        body, low, top = [(0.,-.3),(b,-.3),(b,h+rise),(0.,h)], (-.14,h-.14*rise/b), (b+.03,h+rise)
        f = g
    if not gable:
        hranol(g,0.,long,body,wall)
        svah(g,-.05,long+.05,low,top,roof,.045)
        slope = low, top
    for i in range(paint.choice((0,0,1,2,3))):
        okienko(g,long*(.2+.24*i),.5,*slope,paint.choice(('cool','cool','honey')))
    bays = max(2,round(long/.8))
    for i in range(bays):
        u = (i+.5)*long/bays
        for z in ((.2,) if h < 1.3 else (.2,shops+.1)):
            okno(f,u,z,.27,.36,trim,detail)
    if gallery and h > 1.3:
        f.block(long/2,-.17,shops-.03,long,.34,.05,'Drevo')
        f.block(long/2,-.33,shops+.28,long,.025,.03,'Drevo')
        n = max(3,round(long/.9))
        for i in range(n+1):
            f.block(long*i/n,-.33,(h-.1)/2,.045,.045,h-.1,'Drevo')
        for i in range(round(long/.16)):
            f.block((i+.5)*.16,-.33,shops+.13,.02,.02,.28,'Drevo')
    if detail and long > 3:
        for k in range(1+(long > 4.5)):
            komin(q,(u0+u1)/2,v0+long*(.3+.4*k),h,h+rise+.22)


def dom(p, x, d, z, turn, w, l, floors, wall, roof, kind='sedlo', *, size=1., front=2, back=1, dormers=(1,1), rise=None, shop=.6, fire=0):
    """A town house. Its front, w wide, faces -v and the plot lies behind it."""
    q = Plot(p,x,d,z,turn,size)
    trim = 'Štuk' if wall != 'Štuk' else 'Omietka smotana'
    h = shops+storey*(floors-1)+.12
    rise = rise or (.52*l if kind != 'stit' else .5*w)
    q.block(w/2,l/2,(h-.5)/2,w,l,h+.5,wall)
    fasada(q,w,floors,wall,trim,front,shop)
    if back:
        r, bays = Plot(q,w,l,0.,pi), max(2,round(w/.8))
        for k in range(floors):
            for i in range(bays):
                okno(r,(i+.5)*w/bays,.18 if k == 0 else shops+storey*(k-1)+.16,.27,.37,trim,back)
        r.block(w/2,-.05,h-.05,w,.1,.09,trim)
    strecha(q,w,l,h,rise,roof,wall,trim,kind,dormers=dormers,detail=min(1,max(front,back)),chimneys=paint.choice((1,2,2,3)) if front+back > 1 else 1)
    if fire and kind == 'sedlo':
        pozarny(q,w,l,h,rise,wall)
    return q, h


def posun(edge, o):
    """A line parallel to a street front. o metres to the right of it, looking north."""
    def at(d):
        s = (edge(d+.05)-edge(d-.05))/.1
        return edge(d)+o/sqrt(1+s*s), d-o*s/sqrt(1+s*s)
    return at


def krok(path, t, w):
    """The parameter at which the chord from path(t) is w long."""
    (x,d), s = path(t), t+w
    for _ in range(7):
        u, v = path(s)
        s += .9*(w-hypot(u-x,v-d))
    return s


def veiled(p, zone):
    return bd.veil(p,town.air(9.5+7.*zone)) if zone else p


yards, zelen, gardens = [], city_parts(), Plots()


def rad(name, seed, path, t0, t1, right, *, w=(2.2,3.6), l=(2.5,3.), floors=(2,2,3), kinds=('sedlo','sedlo','sedlo','mansarda','stit'), front=2,
        back=1, wing=(3.6,6.4), wings=.8, gaps=(), shop=.6, plan=None):
    """Houses along a line. right = 1 puts the plots on its right-hand side. plan fixes single houses by number."""
    rng, p, t, k, before, zone = Random(seed), city_parts(), t0, 0, (), 0
    while t < t1:
        gap = next((b for a,b in gaps if a <= t < b),None)
        if gap:
            t = gap
            continue
        wide, deep, own = rng.uniform(*w), rng.uniform(*l), dict((plan or {}).get(k,{}))
        x, d = path(t)
        # Beyond the lens the houses shrink and fade in step with the town behind them.
        if d > 13. and int((d-13.)/7.)+1 != zone:
            veiled(p,zone).draw(name+f' {zone+1}',0,0,0)
            p, zone = city_parts(), int((d-13.)/7.)+1
        size = town.size(d)
        wide = own.pop('w',wide)*size
        s = krok(path,t,wide+.015)
        k += 1
        (u,v), t = path(s), s
        a, b = ((u,v),(x,d)) if right else ((x,d),(u,v))
        wall = own.pop('wall',None) or rng.choice([m for m in plasters if m not in before])
        roof, before = own.pop('roof',None) or rng.choice(roofs), (*before[-2:],wall)
        turn, q = atan2(b[1]-a[1],b[0]-a[0]), None
        n = own.pop('floors',None) or rng.choice(floors)
        c = Plot(city_parts(),*a,0.,turn,size)
        long = rng.uniform(*wing) if rng.random() < wings else 0.
        z = min(ground(*c.point(i*wide/size,j)[:2]) for i in (0,1) for j in (0.,deep))
        q, h = dom(p,*a,z,turn,wide/size,deep,n,wall,roof,own.pop('kind',None) or rng.choice(kinds),size=size,front=front(d) if callable(front) else front,back=back,shop=shop,
                   dormers=own.pop('dormers',(rng.choice((0,1,2,2)),rng.choice((0,1,1,2)))),fire=rng.random() < .5,**own)
        b = 0.
        if long:
            low, b = 1.36 if n > 1 and rng.random() < .7 else .8, rng.uniform(1.1,1.35)
            e = (0.,b) if right else (wide/size-b,wide/size)
            kridlo(q,*e,deep-.02,deep+long,low,rng.uniform(.5,.7),rng.choice((wall,'Omietka biela','Omietka smotana','Omietka sivá')),
                   rng.choice((*roofs,'Plech')),'Štuk',0 if right else 1,1,rng.random() < .5,rng.random() < .3)
        # What the wing leaves free of the plot is a garden.
        free, long, span = wide/size-b, long or rng.uniform(*wing), (b+wide/size)/2 if right else (wide/size-b)/2
        for i in range(1+(b == 0.)):
            u = span if b else wide/size*(.28+.44*i)
            yards.append((*c.point(u,deep+rng.uniform(.35,.95)*long)[:2],z,free,size,rng.random()))
        half = free/2-.16
        if d < 9. and free > 1. and rng.random() < .8 and gardens.reserve(*c.point(span,deep+long/2+.3)[:2],2*half,long-.4,turn):
            Plot(zelen,*a,-.015,turn).face([(span-half,deep+.5,0.),(span+half,deep+.5,0.),(span+half,deep+long+.1,0.),(span-half,deep+long+.1,0.)],'Tráva')
    veiled(p,zone).draw(name+f' {zone+1}',0,0,0)


# Ground: setts under the blocks, large flags on the street.
p = city_parts()
for i in range(35):
    for j in range(43):
        x, d = -35.+2.*i, -72.+2.*j
        p.face([(u,v,min(0.,ground(u,v)-.04)) for u,v in ((x,d),(x+2.,d),(x+2.,d+2.),(x,d+2.))],'Mačacie hlavy')
p.draw('Road bed',0,0,0)


p, d = city_parts(), -72.
bands = (0.,.075,.09,.36,.375,.625,.64,.91,.925,1.)
while d < 48.:
    for long,cross in ((.26,1),(2.3,0)):
        for part in range(1 if cross else 4):
            e = d+long/(1 if cross else 4)
            for k,(u,v) in enumerate(zip(bands,bands[1:])):
                line = [(west(t)+(east(t)-west(t))*w,t) for w,t in ((u,d),(v,d),(v,e),(u,e))]
                m = 'Pás' if k%2 or (cross and 0 < k < 8) else 'Chodník' if k in (0,8) else 'Dlažba'
                p.face([(x,t,.03+ground(x,t)) for x,t in line],m)
            d = e
p.draw('Plain',0,0,0)
rad('Hlavná • západný rad',5,posun(west,0.),-66.,31.,False,gaps=((-6.6,-4.8),),front=0,back=2)
rad('Hlavná • východný rad',8,posun(east,0.),-66.,40.,True,gaps=((-10.4,-2.6),(25.,31.4)),
    front=lambda d: 1 if d < 2. else 2,back=0,floors=(2,3,3))
rad('Mäsiarska • východ',12,posun(west,-11.8),-66.,16.,True,gaps=((-6.6,-4.8),),front=1,back=1,wings=.3,wing=(2.,3.),floors=(1,2,2),shop=.2)
rad('Mäsiarska • západ',13,posun(west,-13.4),-66.,16.,False,gaps=((-6.6,-4.8),),front=0,back=1,floors=(1,2,2),shop=.2)
rad('Za Mäsiarskou',14,posun(west,-25.4),-66.,16.,True,gaps=((-6.6,-4.8),),front=1,back=1,wings=.3,wing=(2.,3.),floors=(2,2,3),shop=.2)
rad('Východné dvory',15,posun(east,11.8),-66.,12.,False,gaps=((-9.6,-.8),),front=0,back=1,wings=.3,wing=(2.,3.),floors=(2,2,3),shop=.2)

group('14  •  Svätý Michal a Urbanova veža')


def kaplnka(p, x, d, turn):
    """St Michael's: a Gothic cemetery chapel in real metres, u towards its choir."""
    q = Plot(p,x,d,0.,turn,K)
    wall, dressed, roof = 'Kameň dómu', 'Kameň svetlý', 'Škridla tmavá'
    a, eave, ridge = 4.1, 8.4, 17.
    body = [(-6.8,-a),(6.2,-a),(9.4,-1.7),(9.4,1.7),(6.2,a),(-6.8,a)]
    rings(q,[[(u,v,z) for u,v in body] for z in (0.,eave)],wall)
    pas(q,body,0.,.9,.3,wall)
    pas(q,body,eave-.6,.5,.32)
    rim = odsad(body,.55)
    low, end = eave-.4, (6.,0.,ridge)
    q.face([(-6.6,-a-.55,low),(*rim[1],low),end,(-6.6,0.,ridge)],roof)
    q.face([(*rim[4],low),(-6.6,a+.55,low),(-6.6,0.,ridge),end],roof)
    for i in (1,2,3):
        q.face([(*rim[i],low),(*rim[i+1],low),end],roof)
    q.tube((-6.6,0.,ridge),(6.,0.,ridge),.2,'Medenka',n=5)
    south = Plot(q,0.,-a)
    for u in (-2.6,1.6):
        gotika(south,u,2.3,1.5,4.6,2,.26,.24)
    gotika(south,-5.6,.1,1.3,3.,1,.3,.3,glass='Drevo')
    for u in (-4.4,-.5,3.7):
        opora(south,u,.75,[(3.2,1.2),(6.6,.7)],wall)
    for i,(f,w) in enumerate(steny(q,body)):
        if i in (1,2,3):
            gotika(f,w/2,2.3,1.4,4.8,2,.26,.24)
        if i in (1,2,3,4):
            opora(f,0.,.75,[(3.2,1.2),(6.6,.7)],wall)
    front = Plot(q,-6.8,0.,0.,-pi/2)
    polygon(front,[(-a-.3,eave-.4),(a+.3,eave-.4),(0.,ridge+.9)],-.14,.8,wall)
    for s in (-1,1):
        front.tube((s*(a+.4),-.05,eave-.3),(0.,-.05,ridge+1.),.24,dressed,n=4)
        fiala(front,s*(a+.1),.1,eave-.6,.7,4.4)
    gotika(front,0.,.1,1.9,3.9,1,.4,.4,glass='Drevo')
    gotika(front,0.,8.8,1.3,3.6,1,.26,.24)
    # The bell turret rides on the west gable.
    q.block(-6.,0.,16.,2.5,2.5,7.,wall)
    for turn in (0.,-pi/2):
        gotika(Plot(q,-6.+1.25*sin(turn),-1.25*cos(turn),0.,turn),0.,16.,.8,2.3,1,.18,.2,glass='reveal')
    frieze(q,-6.,0.,[(19.3,2.7,2.7),(19.5,3.1,3.1),(19.9,3.1,3.1),(20.2,2.3,2.3),(26.4,.12,.12)],roof)
    q.vertical(-6.,0.,26.2,28.2,.07,'Zlato',n=4)
    q.block(-6.,0.,27.5,.7,.1,.12,'Zlato')


def urbanova_veza(p, x, d, turn):
    """The Urban Tower: a grey belfry with an arcade round its foot and a copper roof with a lantern."""
    q = Plot(p,x,d,0.,turn,K)
    wall, dressed, cap = 'Urban', 'Kameň svetlý', 'Medenka tmavá'
    frieze(q,0.,0.,[(0.,9.2,9.2),(1.2,9.2,9.2),(1.6,8.6,8.6),(33.,8.6,8.6)],wall)
    ring = [(-7.2,-7.2),(7.2,-7.2),(7.2,7.2),(-7.2,7.2)]
    frieze(q,0.,0.,[(5.2,14.4,14.4),(5.8,15.2,15.2),(6.1,15.2,15.2),(8.2,8.6,8.6)],'Škridla tmavá')
    for f,w in steny(q,ring):
        f.block(w/2-.35,.35,4.5,w-.7,.7,1.5,dressed)
        for i in range(4):   # the next side adds the pier at the far corner
            f.block(i*w/4+(.35 if i == 0 else 0.),.35,1.875,.7,.7,3.75,dressed)
        for i in range(4):
            u = (i+.5)*w/4
            archivolt(f,u,-.08,2.5,1.25,1.25,.3,.2,wall,steps=6)
            tabula(f,oblok(u,0.,2.6,3.9),-.5,'reveal')
    walls = [(-4.3,-4.3),(4.3,-4.3),(4.3,4.3),(-4.3,4.3)]
    for z in (12.4,24.6,32.4):
        pas(q,walls,z,.5,.34,dressed)
    for f,w in steny(q,walls):
        for z,h in ((9.6,1.9),(15.,2.2),(20.4,2.2)):
            ram(f,oblok(w/2,z,1.7,h+.4),oblok(w/2,z+.1,1.,h),.2,dressed)
            tabula(f,oblok(w/2,z+.1,1.,h),.04,'reveal')
        for u in (w/2-1.45,w/2+1.45):
            ram(f,oblok(u,26.2,2.5,5.4),oblok(u,26.4,1.7,4.8),.26,dressed)
            tabula(f,oblok(u,26.4,1.7,4.8),.04,'reveal')
            for i in range(5):
                f.block(u,-.12,27.+.75*i,1.6,.14,.16,'Drevo')
        for u in (.35,w-.35):
            for i in range(16):
                f.block(u,-.03,2.4+1.9*i,1. if i%2 else .7,.1,.95,dressed)
    frieze(q,0.,0.,[(32.9,9.,9.),(33.3,10.4,10.4),(33.8,10.2,10.2),(35.2,7.9,7.9),(36.9,5.9,5.9),(38.4,4.5,4.5),(39.,4.1,4.1)],cap)
    lathe(q,0.,0.,[(39.,1.9),(42.4,1.9)],cap,8,pi/8)
    for f,w in steny(q,osmuholnik(1.78)):
        tabula(f,oblok(w/2,39.5,.8,2.3),.03,'reveal')
    lathe(q,0.,0.,[(42.3,2.4),(42.7,2.5),(43.3,2.),(44.,2.3),(44.9,2.1),(45.8,1.2),(46.4,.5),(48.4,.1)],cap,12)
    lathe(q,0.,0.,[(48.2,.1),(48.7,.45),(49.2,.1)],'Zlato',8)
    q.vertical(0.,0.,49.,52.,.09,'Zlato',n=4)
    for w,h in ((1.5,50.6),(1.,51.3)):
        q.block(0.,0.,h,w,.12,.2,'Zlato')


surface('Medenka tmavá','6d9384',.52,.2,texture=('466f63',(3.1,3.3,1.4),.012))
chapel, belfry = (5.2,-7.6,.3), (8.0,6.4,.3)
p = city_parts()
kaplnka(p,*chapel)
p.draw('Kaplnka svätého Michala',0,0,0)
p = city_parts()
urbanova_veza(p,*belfry)
p.draw('Urbanova veža',0,0,0)


group('15  •  Štátne divadlo')


def balustrada(f, u0, u1, v, z, h, m, step=.13):
    f.block((u0+u1)/2,v,z+.02,u1-u0,.08,.04,m)
    f.block((u0+u1)/2,v,z+h-.02,u1-u0,.09,.04,m)
    n = max(2,round((u1-u0)/step))
    for i in range(n+1):
        f.block(u0+(u1-u0)*i/n,v,z+h/2,.045,.045,h-.05,m)


def socha(q, u, v, z, h, m='Štuk', arm=0):
    """A standing figure. arm raises a torch."""
    lathe(q,u,v,[(z,.13*h),(z+.1*h,.16*h),(z+.42*h,.11*h),(z+.62*h,.15*h),(z+.78*h,.1*h),(z+.82*h,.05*h),(z+.86*h,.075*h),(z+.95*h,.07*h),(z+h,.02*h)],m,7)
    if arm:
        q.tube((u+.1*h,v,z+.72*h),(u+.3*h,v,z+1.08*h),.035*h,m,n=5)
        q.tube((u+.3*h,v,z+1.06*h),(u+.33*h,v,z+1.26*h),.03*h,m,.06*h,5)
        lathe(q,u+.335*h,v,[(z+1.25*h,.03*h),(z+1.33*h,.075*h),(z+1.48*h,.005*h)],'Svetlo',6)


def divadlo(p, x, d, z, turn, size):
    """The State Theatre: arcade, loggia with paired columns, statues and the dome with the morning star."""
    q = Plot(p,x,d,z,turn,size)
    wall, trim, cap, tiles = 'Divadlo', 'Štuk', 'Medenka', 'Škridla hnedá'
    q.block(0.,1.35,.55,4.7,2.1,3.7,wall)           # wings on both sides of the foyer
    q.block(0.,1.,.7,2.9,2.6,3.6,wall)             # foyer, .3 proud
    q.block(0.,4.4,.2,4.1,4.2,4.4,wall)            # auditorium
    q.block(0.,7.3,.6,2.7,2.2,5.6,wall)           # stage
    frieze(q,0.,1.35,[(2.4,4.8,2.2),(2.46,4.8,2.2),(2.8,3.7,1.3)],tiles)
    frieze(q,0.,4.4,[(2.4,4.3,4.4),(2.46,4.3,4.4),(3.12,2.7,3.),(3.22,1.2,1.6)],tiles)
    frieze(q,0.,7.3,[(3.4,2.9,2.4),(3.46,2.9,2.4),(3.95,1.2,.7)],tiles)
    f = Plot(q,0.,-.3)
    f.block(0.,-.03,.06,3.,.16,.12,'Žula')
    for i in range(5):
        u = (i-2)*.56
        ram(f,oblok(u,.02,.46,.78),oblok(u,.02,.35,.71),.05,trim)
        tabula(f,oblok(u,.02,.35,.71),.012,'honey' if i in (1,2,3) else 'amber')
        ram(f,oblok(u,1.05,.42,.86),oblok(u,1.07,.31,.78),.05,trim)
        tabula(f,oblok(u,1.07,.31,.78),.012,'honey')
        f.block(u,-.02,1.46,.31,.03,.03,trim)
    for i in range(6):
        for o in (-.055,.055):
            u = (i-2.5)*.56+o
            lathe(f,u,-.1,[(.98,.06),(1.02,.045),(1.86,.038),(1.9,.055),(1.95,.06)],trim,7)
        f.block((i-2.5)*.56,-.09,.93,.24,.2,.1,trim)
    for z0,h,out in ((.86,.07,.12),(1.95,.08,.18),(2.08,.05,.24)):
        f.block(0.,-out/2,z0+h/2,2.96,out,h,trim)
    f.block(0.,-.04,2.3,2.9,.1,.4,wall)
    polygon(f,[(-.85,2.5),(.85,2.5),(.85,2.58),(.55,2.76),(.2,2.86),(-.2,2.86),(-.55,2.76),(-.85,2.58)],-.12,.12,trim)
    polygon(f,[(-.68,2.54),(.68,2.54),(.42,2.7),(0.,2.79),(-.42,2.7)],-.15,.03,wall)
    for s in (-1,1):
        balustrada(f,min(s*.9,s*1.42),max(s*.9,s*1.42),-.04,2.5,.2,trim)
        for u,h in ((1.44,.5),(.94,.5)):
            f.block(s*u,-.04,2.62,.16,.16,.26,trim)
            socha(f,s*u,-.04,2.74,h)
    for s in (-1,1):
        w = Plot(q,s*1.88,.3)
        for z0,h in ((.18,.52),(1.05,.8)):
            ram(w,oblok(0.,z0,.4,h+.06),oblok(0.,z0+.02,.29,h),.045,trim)
            tabula(w,oblok(0.,z0+.02,.29,h),.012,'amber' if z0 < 1. else 'honey')
        for u in (-.38,.38):
            w.block(u,-.035,1.6,.12,.07,1.5,trim)
        w.block(0.,-.05,.9,.94,.1,.07,trim)
        w.block(0.,-.08,2.36,.98,.16,.1,trim)
    for s,turn in ((1,pi/2),(-1,-pi/2)):
        for v,long,wide,top in ((.3,2.1,2.35,2.4),(2.3,4.2,2.05,2.4),(6.2,2.2,1.35,3.4)):
            g = Plot(q,s*wide,v if s > 0 else v+long,0.,turn)
            n = max(2,round(long/.7))
            for i in range(n):
                u = (i+.5)*long/n
                for z0,h in ((.2,.5),(1.05,.8)):
                    ram(g,oblok(u,z0,.38,h+.05),oblok(u,z0+.02,.28,h),.04,trim)
                    tabula(g,oblok(u,z0+.02,.28,h),.012,paint.choice(('honey','amber','cool')))
            g.block(long/2,-.06,top-.03,long,.12,.09,trim)
            g.block(long/2,-.04,.9,long,.08,.06,trim)
    # Drum, ribbed dome and the figure with the torch.
    c = (0.,2.2)
    lathe(q,*c,[(2.3,1.28),(3.02,1.28),(3.04,1.38),(3.14,1.38)],wall,16,pi/16)
    for k in range(16):
        a = k*pi/8
        g = Plot(q,c[0]+1.26*sin(a),c[1]-1.26*cos(a),0.,a)
        if k%2 == 0:
            tabula(g,oblok(0.,2.6,.24,.36),.02,'honey')
        else:
            g.block(0.,-.02,2.8,.09,.07,.46,trim)
    dome = [(3.14+1.12*sin(t),1.3*cos(t)) for t in (0.,.25,.5,.75,1.,1.22)]
    lathe(q,*c,dome,cap,24)
    for k in range(12):
        a = k*pi/6
        for (z0,r0),(z1,r1) in zip(dome,dome[1:]):
            q.tube((c[0]+r0*cos(a),c[1]+r0*sin(a),z0),(c[0]+r1*cos(a),c[1]+r1*sin(a),z1),.028,'Zlato',n=4)
    lathe(q,*c,[(4.16,.46),(4.24,.5),(4.3,.42),(4.3,.27),(4.62,.27),(4.64,.36),(4.7,.34),(4.84,.16)],trim,10)
    socha(q,*c,4.82,.82,'Zlato',1)


theatre = (-7.9,19.)
p = city_parts()
divadlo(p,*theatre,ground(*theatre)-.04,.02,town.size(19.)*1.04)
bd.veil(p,.06).draw('Štátne divadlo',0,0,0)


group('16  •  Hrajúca fontána a potok')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .014
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value, shader.inputs['Metallic'].default_value = .2, .3
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b6470'), color('7fb4b6')
fountain = (-7.1,11.2)
potok = krivka([(-72.,13.4),(-50.,10.6),(-40.,8.9),(-30.,6.7),(-20.,3.),(-13.,-1.),(-7.,-4.2),(-1.,-6.4),(5.,-7.3),(9.4,-7.2)])


def koryto(p, d0, d1, step, half, z, m):
    """A ribbon along the stream, half metres to both sides."""
    n = round((d1-d0)/step)
    l, r = posun(potok,-half), posun(potok,half)
    for i in range(n):
        s, t = d0+(d1-d0)*i/n, d0+(d1-d0)*(i+1)/n
        p.face([(*l(s),z),(*r(s),z),(*r(t),z),(*l(t),z)],m)


def obruba(p, inner, outer, z0, z1, m='Žula', dip=0.):
    """A kerb between two lines of equally many (x, d) points, the first on the left. dip is how far its left side shows."""
    n = len(inner)
    lift = [ground(x,d) for x,d in inner]
    p.add([(x,d,h+z) for line,z in ((inner,z1-dip),(inner,z1),(outer,z1),(outer,z0)) for (x,d),h in zip(line,lift)],
          [(k*n+i+1,k*n+i,(k+1)*n+i,(k+1)*n+i+1) for k in range(3) for i in range(n-1)],m)


p = city_parts()
koryto(p,-70.,9.9,.6,.23,.05,'Fjord')
p.draw('Potok',0,0,0)
p = city_parts()
line = [-70.+.8*i for i in range(100)]
obruba(p,[posun(potok,.23)(t) for t in line],[posun(potok,.36)(t) for t in line],0.,.085,dip=.05)
obruba(p,[posun(potok,-.23)(t) for t in line[::-1]],[posun(potok,-.36)(t) for t in line[::-1]],0.,.085,dip=.05)
x, d = fountain
surface('Modrý prúd','53c1eb',.246,.12,glow=1.77)
surface('Fialový prúd','bf71cf',.252,.11,glow=1.65)
surface('Zlatý prúd','ffd685',.23,.147,glow=1.73)
jets = ('Modrý prúd','Fialový prúd','Zlatý prúd','Fialový prúd')
for r,top,w in ((1.62,.2,.2),(.78,.27,.12)):
    lathe(p,x,d,[(0.,r+w/2),(top,r+w/2),(top,r-w/2),(0.,r-w/2)],'Žula',32,caps=False)
for i in range(20):
    a = i*pi/10
    pts = [(x+(1.36-.62*t)*cos(a),d+(1.36-.62*t)*sin(a),.16+(2.4+.67*(i%2))*t*(1-t))
           for t in (0.,.16,.33,.5,.67,.84,1.)]
    for u,v in zip(pts,pts[1:]):
        p.tube(u,v,.019,jets[i%4],n=4)
    if i%5==0:
        lamp('Fontána • svetlo',xyz(x+.92*cos(a),d+.92*sin(a),.39),6.1,.266,
             ('529cff','dd5aba','a86cff','5cd2ef')[i//5])
for r,h,n in ((0.,2.1,1),(.42,1.35,8)):
    for i in range(n):
        a = i*pi/4
        height = h+.319*(i%2)
        lathe(p,x+r*cos(a),d+r*sin(a),[(.18,.056),(.18+.747*height,.028),
              (.18+height,.011)],jets[i%4],6)
        for k in range(3):
            lathe(p,x+(r+.034*k)*cos(a),d+(r+.034*k)*sin(a),
                  [(height+.12-.093*k,.007),(height+.163-.093*k,.022),(height+.206-.093*k,.009)],'Foam',5)
p.draw('Hrajúca fontána',0,0,0)
p = city_parts()
lathe(p,x,d,[(.1,1.58),(.14,1.56)],'Fjord',32,caps=True)
lathe(p,x,d,[(.17,.76),(.2,.74)],'Fjord',20,caps=True)
p.draw('Hrajúca fontána • hladina',0,0,0)


def andrassy(p):
    """Andrássy Palace on the corner of Mlynská: a neo-Baroque block with a mansard roof and a corner cupola."""
    path = posun(east,0.)
    a, b = path(-4.7), path(-10.2)
    w, l, h = hypot(b[0]-a[0],b[1]-a[1]), 3.2, shops+3*storey-.3
    q = Plot(p,*a,0.,atan2(b[1]-a[1],b[0]-a[0]))
    q.block(w/2,l/2,h/2-.2,w,l,h+.4,'Omietka biela')
    fasada(q,w,3,'Omietka biela','Omietka smotana',1,.9)
    side = Plot(q,0.,l,0.,-pi/2)
    fasada(side,l,3,'Omietka biela','Štuk',2,.8)
    r = Plot(q,w,l,0.,pi)
    for i in range(7):
        for z in (.2,shops+.16,shops+storey+.16):
            okno(r,(i+.5)*w/7,z,.28,.4,'Štuk',1)
    frieze(q,w/2,l/2,[(h-.06,w+.24,l+.24),(h,w+.24,l+.24),(h+.86,w-.5,l-.5),(h+.9,w-.4,l-.4),(h+1.28,w-2.,.4)],'Plech')
    for f,n,long in ((q,6,w),(side,3,l),(r,5,w)):
        for i in range(n):
            vikier(f,(i+.5)*long/n,.03,h+.02,2.2,'Štuk','Plech','Štuk',.4,.4,1)
    lathe(q,.35,.35,[(0.,.72),(h+.5,.72),(h+.52,.84),(h+.62,.84)],'Omietka biela',10)
    for k in range(10):
        g = Plot(q,.35+.69*sin(k*pi/5),.35-.69*cos(k*pi/5),0.,k*pi/5)
        for z in (.2,shops+.1,shops+storey+.1):
            tabula(g,oblok(0.,z,.24,.44),.02,paint.choice(panes))
    lathe(q,.35,.35,[(h+.62,.8),(h+.78,.83),(h+1.02,.74),(h+1.3,.5),(h+1.44,.26),(h+1.47,.2),(h+1.76,.2),(h+1.78,.29),(h+1.9,.21),(h+2.06,.05),(h+2.4,.012)],'Medenka',14)


def jakab(p, x, d, turn):
    """Jakab's Palace, built of stones left over from the cathedral. Real metres."""
    q = Plot(p,x,d,0.,turn,K)
    wall, dressed, tiles = 'Kameň dómu', 'Kameň svetlý', 'Škridla tmavá'
    for u,v,w,l,h,top in ((0.,0.,16.,11.,9.6,17.6),(-3.4,-6.6,7.4,6.,9.6,16.6)):
        q.block(u,v,h/2-1.,w,l,h+2.,wall)
        pas(q,[(u-w/2,v-l/2),(u+w/2,v-l/2),(u+w/2,v+l/2),(u-w/2,v+l/2)],h-.8,.5,.4)
        if w > l:
            g = Plot(q,u-w/2,v-l/2,0.)
            for e in ((-.5,h-.4),(l+.5,h-.4)):
                svah(g,.2,w-.2,e,(l/2,top),tiles,.3)
            for turn_,at in ((-pi/2,(u-w/2,v)),(pi/2,(u+w/2,v))):
                stit(Plot(q,*at,0.,turn_),l/2,h-.2,top+1.4,.9,wall,3)
        else:
            g = Plot(q,u+w/2,v-l/2,0.,pi/2)
            for e in ((-.5,h-.4),(w+.5,h-.4)):
                svah(g,.2,l+4.,e,(w/2,top),tiles,.3)
            stit(Plot(q,u,v-l/2),w/2,h-.2,top+1.4,.9,wall,3)
    for u in (-5.2,-1.6):
        for z in (1.2,5.4):
            gotika(Plot(q,0.,-9.6),u,z,1.6,3.1,2,.3,.3)
    for u in (2.6,6.):
        for z in (1.2,5.4):
            gotika(Plot(q,0.,-5.5),u,z,1.6,3.1,2,.3,.3)
    for v in (-3.,1.4):
        for z in (1.2,5.4):
            gotika(Plot(q,-8.,0.,0.,-pi/2),-v,z,1.6,3.1,2,.3,.3)
    lathe(q,8.,-5.5,[(-1.,2.5),(15.6,2.5),(16.,3.),(16.6,3.)],wall,12)
    lathe(q,8.,-5.5,[(16.6,3.2),(25.4,.1)],tiles,12)
    for k in range(-3,3):
        g = Plot(q,8.+2.45*sin(k*pi/6),-5.5-2.45*cos(k*pi/6),0.,k*pi/6)
        for z in (4.,11.):
            tabula(g,ogiva(0.,z,.9,2.4,3),.05,'Vitráž')
    q.vertical(8.,-5.5,25.2,27.4,.08,'Zlato',n=4)
    for u,v in ((-3.,2.),(4.,1.6)):
        q.block(u,v,17.4,1.2,1.6,4.4,wall)


p = city_parts()
andrassy(p)
p.draw('Andrássyho palác',0,0,0)
p = city_parts()
jakab(p,20.1,-4.9,.3)
p.draw('Jakabov palác',0,0,0)


def immaculata(p, x, d, z, size):
    """The plague column: a stepped plinth with saints and a spiralling shaft under the gilded Virgin."""
    q = Plot(p,x,d,z,0.,size)
    for k in range(4):
        lathe(q,0.,0.,[(.07*k,.78-.1*k),(.07*k+.07,.78-.1*k)],'Žula',8,pi/8)
    lathe(q,0.,0.,[(.28,.4),(.34,.4),(.38,.33),(.78,.31),(.82,.4),(.9,.4)],'Kameň svetlý',6)
    for k in range(6):
        a = k*pi/3+pi/6
        socha(q,.62*cos(a),.62*sin(a),.28,.5,'Kameň svetlý')
        if k%2:
            socha(q,.27*cos(a),.27*sin(a),.9,.46,'Kameň svetlý')
    for k in range(24):
        a = .62*k
        lathe(q,.02*cos(a),.02*sin(a),[(.9+.075*k,.115),(.9+.075*k+.04,.135),(.9+.075*k+.076,.115)],'Kameň svetlý',8,caps=False)
    lathe(q,0.,0.,[(2.7,.12),(2.76,.2),(2.84,.21),(2.86,.12)],'Kameň svetlý',8)
    socha(q,0.,0.,2.86,.6,'Zlato')
    archivolt(q,0.,.05,3.36,.15,.15,.015,.02,'Zlato',steps=12,start=0,stop=2*pi)


p = city_parts()
immaculata(p,-11.,24.4,ground(-11.,24.4),town.size(24.)*1.1)
p.draw('Immaculata',0,0,0)


group('17  •  Mesto a obzor')
town.reserve(-5.,28.,8.,7.)


def mesto(x, d):
    """The town leaves room for Hlavná, its two rows of houses and their yards."""
    k = town.size(d)
    if d < 40.:
        return not west(d)-8.6*k < x < east(d)+8.6*k
    return not west(d)-.3 < x < east(d)+.3


def stvrt(x, d):
    if d > 86. and abs(x-14.) < 14.:
        return 'estate'
    if (7*int(x/7.+40)+3*int(d/8.))%11 == 0:
        return 'park'
    return 'old' if d < 34. else 'quarter' if d < 58. else 'villas' if x < 0. else 'quarter'


town.avenue([(-11.4,42.),(-12.2,52.),(-13.,64.),(-13.4,80.)],1.1)
town.put(bd.church(9.,2,wall='cream',roof='redtile',cap='copper',head='onion',clock=True),-3.5,28.6,-1.2,name='Kostol Najsvätejšej Trojice',flood=.5,scale=town.size(28.)*.86)
town.put(bd.church(11.,1,wall='stone',roof='tile',cap='slate',head='spire',clock=False),-17.6,24.,-.9,name='Dominikánsky kostol',flood=.4,scale=.75)
town.put(bd.domed(7.,4.,wall='cream',cap='copper'),17.6,22.,-.3,name='Evanjelický kostol',flood=.4,scale=.8)
town.put(bd.domed(4.6,3.6,wall='white',cap='zinc',wings=1.1),-23.4,30.,-.4,name='Dom umenia',flood=.35,scale=.8)
town.fill(stvrt,where=mesto,roofs=('a65a41','8c4c3a','b87355','74504a','8f6a58'),lamps=6)
town.stats()

hillsides = ('3c5239','6a7f49')
obzor = bd.hills('Podhradie a Ťahanovce',[(-40,.7),(-26,.8),(-19,1.1),(-14,.8),(-9,.6),(-4,.3),(0,.25),(4,.6),(8,1.),(12,1.1),(16,.9),(20,1.2),(26,1.3),(40,1.)],
                 d=112.,foot=skyline+.002,haze=.26,woods=('5b7446','8d9a55'),seed=3,detail=.6)
hradova = bd.hills('Hradová',[(-40,1.4),(-26,1.7),(-20,1.5),(-16,1.7),(-13.4,2.1),(-11.6,2.9),(-10.1,3.7),(-9.,3.95),(-8.,3.75),(-6.9,2.6),(-5.8,1.3),(-4.4,.7),(-3,.4),
                              (0,.2),(40,.1)],d=128.,foot=skyline,haze=.3,woods=hillsides,seed=6,detail=.7,canopy=.12)
estate = Random(1986)
for u,t,n in ((4.6,.62,3),(6.3,.42,3),(8.,.66,3),(9.6,.4,4),(11.6,.6,3),(13.4,.36,3),(16.8,.58,3),(19.,.4,4),(21.4,.6,3),(-18.6,.5,3),(-20.8,.66,3),(-14.4,.6,2)):
    for k in range(n):
        h = estate.choice((.62,.62,.8,1.05))
        x, d, z = obzor.slope(u+.62*k*(1.15 if h > 1. else 1.),t+estate.uniform(-.05,.05))
        size = 1/town.lens.scale(d,z)
        wide = .34 if h > 1. else .56
        bd.put(bd.skyscraper(h*size,wide*size,.24*size,style='slab',tone=estate.choice(('ece6da','e3d9cb','d9dfe0','efe3cf')),pitch=.1*size,storey=.09*size),
               f'Sídlisko {u} {k}',x,d,z-.05,estate.choice((.12,.2,-.1)),haze=.27,paint=True)
bd.put(bd.church(1.5,2,wall='white',head='onion',nave=.7),'Kalvária',*obzor.crest(-16.),.5,haze=.24,paint=True)
bd.hills('Čierna hora',[(-40,2.6),(-30,3.),(-24,3.6),(-20,3.),(-16,3.5),(-13,2.9),(-9,2.),(-6,1.1),(-3.6,.8),(-1.4,.5),(.4,.5),(1.8,.9),(3.2,1.7),(4.6,1.6),(6.2,2.6),
         (7.8,2.1),(9.4,2.9),(11.,2.4),(12.8,3.3),(14.8,2.6),(16.6,3.2),(18.6,2.5),(20.8,3.),(23.4,2.5),(28,2.8),(40,1.8)],
         d=148.,foot=skyline,haze=.42,woods=('3d5a49','71865c'),seed=9,detail=.7,rugged=.56,canopy=.05)
bd.hills('Volovské vrchy',[(-40,3.2),(-28,4.),(-22,4.3),(-15,3.7),(-10,2.7),(-6.4,1.6),(-4,1.4),(-2.,1.2),(0,1.3),(2,1.8),(3.8,2.6),(5.4,2.4),(7.4,3.5),(9.,3.),(11.,4.),(13.4,3.4),
         (15.6,4.4),(18,3.9),(20.4,4.7),(23,4.1),(28,4.4),(40,3.2)],d=172.,foot=skyline,haze=.58,sky=.1,seed=14,detail=.55,rugged=.56)
bd.hills('Slovenské rudohorie',[(-40,3.),(-14,3.),(-8.4,1.9),(-6.4,1.3),(-4.4,1.2),(-2.6,1.6),(-.8,1.7),(1.2,2.2),(3.4,3.1),(6,3.4),(9,4.1),(13,4.7),(17,4.9),(22,5.4),(28,5.),(40,4.)],
         d=196.,foot=skyline,haze=.74,sky=.2,seed=22,detail=.5,rugged=.5)
bd.put(bd.tv_tower(1.3,lattice=True),'Vyhliadková veža Hradová',*hradova.crest(-8.8),haze=.26,paint=True)


group('18  •  Lipy a záhrady')
crowns = Batch([foliage('Listy '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(1482)
linden, maple, chestnut, fir = (0,1,2,3), (1,10,3,4), (0,1,10,2), (0,9,5,1)


def vetvicka(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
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


def strom(x, d, z, h, spread=1., shade=linden, sprigs=26, n=11, leaf=.74):
    """A round broadleaf tree."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        vetvicka(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def jedla(x, d, z, h):
    """A dark conifer in tiers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.9*h),.022*h,'Bark',.004*h,5)
    for j in range(44):
        t, a = (j+.5)/44, 2.4*j
        w = h*.21*(1.04-t)
        vetvicka(xyz(x+w*cos(a),d+w*sin(a),z+h*(.13+.82*t)),h*.095*(1.12-.7*t),h*.05,fir,7)
    span.finish()


def listie():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for k,(x,d,z,wide,size,chance) in enumerate(yards):
    if wide > .95 and chance < .5:
        h = size*(1.9+2.*chance)*wood.uniform(.9,1.15)
        if k%9 == 4:
            jedla(x,d,z,1.25*h)
        else:
            strom(x,d,z,h,1.1,(linden,maple,chestnut)[k%3],23,11,.72)
        if k%24 == 23:
            listie()
listie()
for i in range(12):
    d = -57.+3.9*i
    strom(posun(potok,1.3)(d)[0],d,.03,wood.uniform(1.5,1.9),1.05,linden)
    if i < 11:
        strom(east(d+2.)-2.2,d+2.,.03,wood.uniform(1.5,1.9),1.05,maple)
listie()
for x,d,h in ((5.17,-12.9,1.8),(6.7,-13.4,2.),(8.9,-7.9,1.8),(9.2,-4.4,1.7),(5.4,-10.9,1.5),(9.9,1.,1.7),(-8.5,2.2,1.5),(-9.6,5.6,1.7),(-9.9,8.2,1.8),(-5.3,5.2,1.6),
              (-4.9,8.4,1.8),(-11.,13.9,1.9),(-10.5,16.,1.9),(-4.2,13.4,1.9),(-3.6,15.6,1.9),(-1.6,11.4,2.),(1.8,10.6,2.),(4.4,9.8,1.9)):
    strom(x,d,ground(x,d),h,1.05,(linden,chestnut)[int(10*h)%2])
listie()


group('19  •  Trávniky, ľudia a svetlá')
r = Random(1846)
glows = []


def travnik(p, corners, n=6):
    """A lawn between four corners, anticlockwise, that follows the ground, with a stone edge."""
    (a,b,c,e) = corners
    def at(i, j, h):
        u, v = i/n, j/n
        x, d = (((1-u)*(1-v)*a[k]+u*(1-v)*b[k]+u*v*c[k]+(1-u)*v*e[k]) for k in (0,1))
        return x, d, ground(x,d)+h
    for i in range(n):
        for j in range(n):
            p.face([at(i,j,.075),at(i+1,j,.075),at(i+1,j+1,.075),at(i,j+1,.075)],'Tráva')
    return [at(i,0,0.) for i in range(n)]+[at(n,j,0.) for j in range(n)]+[at(n-i,n,0.) for i in range(n)]+[at(0,n-j,0.) for j in range(n+1)]


lawns = (((-10.,2.6),(-8.2,1.9),(-8.2,8.),(-10.9,8.7)), ((-6.4,3.9),(-4.7,4.4),(-4.5,8.9),(-6.,8.7)), ((-11.4,13.3),(-8.8,13.6),(-8.6,16.6),(-11.6,16.4)),
         ((-5.5,13.5),(-3.,12.9),(-2.7,16.1),(-5.3,16.5)), ((4.83,-14.6),(7.5,-14.),(8.2,-10.8),(3.6,-10.8)), ((8.3,-9.6),(9.9,-9.4),(10.2,-2.4),(8.3,-2.7)))
p, q = zelen, city_parts()
for corners in lawns:
    line = [(x,d) for x,d,_ in travnik(p,corners)[:-1]]
    rim = odsad(line,.1)
    obruba(q,line+line[:1],rim+rim[:1],0.,.12,dip=.06)
p.draw('Field',0,0,0)


def lampa(p, x, d, z, power=1., h=1.14, arms=2):
    """A cast-iron candelabrum with lanterns on short arms."""
    lathe(p,x,d,[(z,.075),(z+.08,.075),(z+.14,.036),(z+h-.12,.02)],'Liatina',6)
    if arms > 1:
        p.block(x,d,z+h-.11,.3,.022,.022,'Liatina')
    for s in (-1,1)[:arms]:
        u = x+(s*.145 if arms > 1 else 0.)
        lathe(p,u,d,[(z+h-.1,.024),(z+h-.06,.046),(z+h+.02,.056)],'Svetlo',6)
        lathe(p,u,d,[(z+h+.02,.074),(z+h+.09,.015)],'Liatina',6)
    glows.append((x,d,z+h,power))


def lavicka(p, x, d, z, a):
    q = Plot(p,x,d,z,a)
    q.block(0.,0.,.1,.46,.15,.03,'Drevo')
    q.block(0.,.08,.19,.46,.03,.1,'Drevo')
    for s in (-.18,.18):
        q.block(s,0.,.045,.04,.14,.09,'Liatina')


def slnecnik(p, x, d, z, m, h=.56, w=.42):
    """A café table under a parasol."""
    p.vertical(x,d,z,z+h,.014,'Drevo',n=4)
    lathe(p,x,d,[(z+h-.12,w),(z+h-.08,w),(z+h+.03,.03)],m,8,pi/8)
    lathe(p,x,d,[(z+.17,.11),(z+.19,.11)],'Štuk',8)
    for k in range(3):
        a = 2.1*k+.5
        u, v = x+.24*cos(a), d+.24*sin(a)
        p.block(u,v,z+.06,.09,.09,.12,'Drevo')


flags = Plots()   # keeps lamps, benches and tables apart
for i in range(15):
    d = -62.+4.1*i
    if d > -1.:
        break
    lampa(q,posun(potok,-.95)(d)[0],d,.03,1. if i%2 else 0.)
    if i%2 == 0:
        x, y = posun(potok,.95)(d+1.8)
        lavicka(q,x,y,.03,atan2(1.,(potok(y+.1)-potok(y-.1))/.2)+pi)
for i in range(16):
    d = -60.+4.1*i
    lampa(q,east(d)-1.25 if d < 1. else east(d)-1.7,d,.03+ground(0.,d),1.2 if i%2 else 0.)
for i in range(6):
    d = -3.+4.3*i
    lampa(q,west(d)+1.1,d,.03+ground(0.,d),1. if i%2 else 0.)
for x,d,k in ((-9.1,11.3,1.2),(-5.2,11.,1.2),(-10.6,17.8,1.),(-5.1,17.8,1.),(3.,-9.6,1.2),(7.9,-10.2,0.),(-1.6,-6.6,1.2),(2.6,-5.4,0.)):
    lampa(q,x,d,ground(x,d)+.03,k)
for a in range(8):
    x, d = fountain[0]+2.15*cos(a*pi/4+.4), fountain[1]+2.15*sin(a*pi/4+.4)
    lavicka(q,x,d,ground(x,d)+.03,a*pi/4+.4-pi/2)
cloth = ('Plátno','b5483a','Plátno','c98b3a','3f6b5a','Plátno')
for lo,hi,edge,o,m in ((-51.,-45.,east,-1.3,0),(-37.,-29.,east,-1.35,1),(-20.,-12.,east,-1.4,3),(2.4,7.4,west,1.35,1),(-24.,-17.,west,1.3,4),(-43.,-36.,west,1.3,0)):
    d = lo
    while d < hi:
        for k in (0,1):
            x = edge(d)+o+(.75*k if o > 0 else -.75*k)
            slnecnik(q,x,d+.3*k,.03,cloth[m] if k else cloth[(m+2)%6])
        d += r.uniform(1.,1.25)
# Lanterns in Mäsiarska street and in some of the yards.
for i in range(13):
    d = -57.+5.3*i
    lampa(q,posun(west,-12.95)(d)[0],d,ground(0.,d)-.02,.5,.95,1)
lit = []
for x,d,z,wide,size,chance in yards:
    if chance > .5 and wide > .8 and -54. < d < 9. and -27. < x < 25. and all(hypot(x-u,d-v) > 6. for u,v in lit):
        lit.append((x,d))
        lampa(q,x,d,ground(x,d)-.02,.34,.6,1)
q.draw('Hlavná • lampy a kaviarne',0,0,0)
for x,d,z,power in glows:
    if power:
        lamp('Hlavná • lampa',xyz(x,d,z),42.*power,.1,'ffc47c')

for at,to,watts in (((-2.8,-9.6,.4),(-1.8,-3.6,4.2),170.), ((2.4,-9.4,.4),(1.5,-3.2,4.4),170.), ((-8.,-3.4,.4),(-3.8,-1.6,4.4),190.), ((-7.4,3.,.4),(-3.4,1.2,6.6),120.),
                    ((8.4,-4.6,.4),(5.4,.2,3.6),150.), ((-5.4,-6.4,2.6),(-3.1,1.,8.8),120.), ((9.6,1.6,.4),(8.,6.2,4.8),120.), ((-8.,15.2,.4),(-7.9,19.,2.),70.),
                    ((20.6,-9.4,.4),(20.,-6.,1.6),50.)):
    lamp('Dóm • reflektor',xyz(*at),watts,.6,'ffd3a0',xyz(*to))

# The Peace Marathon runs down Hlavná. The course follows the east bank
# of the stream, with an intermediate timing gate below the cathedral.
surface('Trasa','148399',.628)
surface('Cieľ','ee5840',.594)
surface('Časomiera','fff4cf',.33,glow=1.48)
pace = Random(1924)
lane, split = 3.087, -13.681
course = posun(potok,lane)


def bearing(t):
    x,d = course(t-.15)
    u,v = course(t+.15)
    return atan2(x-u,v-d)


def runner(p,t,offset,lead):
    f = Plot(p,*course(t),.027,bearing(t))
    q = Plot(f,offset,scale=pace.uniform(.94,1.11))
    vest = pace.choice(('Cieľ','Trasa','ffd548','f6eee6','e87194','Trasa','e67328'))
    skin = pace.choice(('e5a17d','965938','703f32','d78865'))
    stride = pace.choice((-1,1))*pace.uniform(.74,1.)
    q.tube((0.,0.,.148),(0.,-.022,.275),.041,vest,.047,6)
    q.block(0.,-.065,.228,.056,.01,.042,'Plátno')
    q.vertical(0.,-.031,.28,.345,.034,skin,n=7)
    q.vertical(0.,-.029,.324,.362,.038,'413044' if lead else 'Plátno',.024,n=6)
    for s in (-1,1):
        tr = s*stride
        knee = (.022*s,-.059*tr,.094)
        shoe = (.024*s,-.114*tr+.049,.019 if tr>0 else .054)
        q.tube((s*.021,0.,.157),knee,.023,'213359',.015,n=4)
        q.tube(knee,shoe,.015,skin,.011,n=4)
        q.tube(shoe,(shoe[0],shoe[1]-.047,shoe[2]),.015,'Plátno',n=4)
        elbow = (.104*s,-.03,.313) if lead else (.063*s,.059*tr,.21)
        q.tube((.04*s,-.019,.269),elbow,.016,skin,.013,n=4)
        wrist = (.062*s,-.052,.406) if lead else (.058*s,elbow[1]-.067,.227-.04*tr)
        q.tube(elbow,wrist,.013,skin,.011,n=4)


def marathon():
    p = city_parts()
    for i in range(30):
        t = -7.031-.481*i
        columns = 2 if i<21 else 1
        for j in range(columns):
            if i==28 or pace.random()<.146:
                continue
            runner(p,t+pace.uniform(-.094,.094),.327*(j-.5)+pace.uniform(-.097,.097),False)
    runner(p,-22.533,.126,True)
    gate = Plot(p,*course(split),.024,bearing(split))
    for s in (-1,1):
        gate.block(.892*s,0.,.537,.189,.215,1.087,'Trasa')
        gate.block(.892*s,0.,.118,.283,.293,.219,'Cieľ')
        gate.block(.892*s,0.,.89,.237,.278,.137,'Plátno')
        for k in range(4):
            gate.block(.892*s,-.119,.374+.113*k,.116,.037,.062,
                       'Plátno' if k%2 else 'Cieľ')
    gate.block(0.,0.,1.139,2.144,.29,.289,'Cieľ')
    gate.block(0.,-.148,1.125,.967,.052,.271,'233259')
    gate.block(0.,-.148,1.299,2.22,.121,.041,'Časomiera')
    for v in (-.414,.438):
        lamp('Maratón • brána',xyz(*gate.point(0.,v,.884)),6.8,.193,'ffce96')
    # A small split clock and chequered ends read from across the square.
    for i,n in enumerate((1,5,4,8)):
        x=(i-1.5)*.18+(-.034 if i<2 else .034)
        for k in {1:(1,2),5:(0,2,3,5,6),4:(1,2,5,6),8:range(7)}[n]:
            u,z=((0.,.093),(.052,.047),(.052,-.047),(0.,-.093),
                 (-.052,-.047),(-.052,.047),(0.,0.))[k]
            gate.block(x+u,-.181,1.128+z,.094 if u==0 else .022,.014,.08 if u else .021,'Časomiera')
    for i in range(2):
        gate.block(0.,-.182,1.088+.076*i,.026,.012,.027,'Časomiera')
        for s in (-1,1):
            for k in range(5):
                gate.block(s*(.575+.108*k),-.163,1.083+.108*i,.106,.019,.106,
                           'Plátno' if (i+k)%2 else 'Trasa')
    for s in (-1,1):
        edge = posun(potok,lane+s*.817)
        for j in range(24):
            t=-7.033-j*.686
            if abs(t-.328-split)<.558:
                continue
            x,y = edge(t)
            u,v = edge(t-.656)
            p.vertical(x,y,.02,.252,.017,'Trasa',n=5)
            p.face([(x,y,.053),(u,v,.053),(u,v,.228),(x,y,.228)],
                   ('Cieľ','Plátno','Trasa','Trasa')[j%4])
            if j%5==2 and abs(t-split)>1.21:
                f = Plot(p,x,y,.024,bearing(t))
                f.vertical(0.,0.,0.,1.023,.017,'Trasa',n=4)
                f.face([(0.,0.,.319),(.196*s,.015,.56),(.224*s,.0,.911),
                        (.077*s,-.019,1.104),(0.,0.,1.015)],'Cieľ' if j%2 else 'Trasa')
                if s==1:
                    lamp('Maratón • trať',xyz(x,y,1.034),3.72,.28,'ffddaa')
    p.draw('Medzinárodný maratón mieru',0,0,0)


marathon()
summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
walks = []
for _ in range(330):
    d = r.uniform(-60.,30.)
    lo, hi = west(d)+.6, east(d)-.6
    x = r.uniform(lo,hi)
    if abs(x-potok(d)) < .6 and d < 10. or -5.4 < x < 7.4 and -5.4 < d < 3.6 or x > -3. and d > 3. or hypot(x-fountain[0],d-fountain[1]) < 2. or \
            abs(x-5.2) < 1.9 and abs(d+7.4) < 1.7 or abs(x-theatre[0]) < 2.8 and 18.4 < d < 28.:
        continue
    walks.append((x,d,.03+ground(x,d),r.choice((1,2,2,3))))
walks += [(r.uniform(-4.,3.),r.uniform(-8.6,-5.6),.03,r.choice((2,2,3))) for _ in range(16)]
walks += [(theatre[0]+r.uniform(-2.4,2.4),r.uniform(16.9,18.2),.03+ground(0.,17.5),2) for _ in range(9)]
walks += [(-6.4+r.uniform(-.6,.6),r.uniform(-4.,1.),.03,2) for _ in range(6)]
def clear_course(x,d):
    if -14.8<d<-10.57 and 3.48<x<8.1:
        return False
    return not (-25.<d<-4.8 and abs(x-potok(d)-3.45)<1.272)


walks = [(x,d,z,n) for x,d,z,n in walks if clear_course(x,d)]
for j in range(25):
    x,y = posun(potok,lane+1.189)(-8.2-j*.581)
    if east(y)-x>2.81 and clear_course(x,y) and flags.fits(x,y,.502,.507):
        walks.append((x,y,.027,pace.choice((1,2,2,3))))
strollers('Košičania',11,walks,summer,.33)
