"""Plzeň. The great square with St Bartholomew's and, across the ring, the Great Synagogue.

The camera looks along 268 degrees, almost due west, so the evening sun stands on the right. St Bartholomew 49.7475 N 13.3775 E turns its
choir to the viewer and keeps its one tower at the far right, the north-west corner. The synagogue 49.7466 N 13.3727 E stands on the outer
side of the ring, its street front looks east to the trams. The theatre 49.7455 N 13.3738 E stands on the inner side and fronts west, so it
shows its back. Both are drawn closer to the square than they stand. The town hall is on the north side of the square, on the right. Behind
the ring lie the engineering works and Skvrňany, the Mže meadows and Sylván on the right, and the Bohemian Forest.
"""
from math import acos, atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16., 200., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
import civic
from civic import archivolt, frieze, lathe, polygon, rings, strollers, tyre_offset
from hillside import TreeSpan, color, foliage
from mathutils import Vector

paint = Random(1295)

for name,tone,shade in (
        ('Omítka krémová','f3e2bf','d8bd8b'), ('Omítka žlutá','edcb82','cda052'), ('Omítka okrová','d9a869','b58148'),
        ('Omítka růžová','e4b29c','c38871'), ('Omítka zelená','bccaa4','8f9e76'), ('Omítka modrá','b7cbd5','889ca9'),
        ('Omítka šedá','d3cbbf','aba294'), ('Omítka bílá','f6efe2','dacdb9'), ('Omítka meruňková','edbc8f','ce9565'),
        ('Omítka cihlová','c98570','a5634f'), ('Štuk','fbf4e6','e2d5bf'), ('Divadlo','ead3a2','cbab74'),
        ('Dlažba','b3a593','8c7e6f'), ('Kočičí hlavy','92877b','6f665b'), ('Pás','cfc3b2','a99c89'), ('Chodník','b9a992','94846c'),
        ('Vozovka','7d7871','645f59'), ('Tráva','7a984b','50703a'), ('Mlat','c4ae88','a18a64')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Kámen dómu','c6b496','92806a'), ('Kámen světlý','dccfb4','b5a688'), ('Kámen tmavý','9c8a72','716049'),
                        ('Žula','a29a91','78716a'), ('Cihla žlutá','e6c386','c59a59')):
    surface(name,tone,.75,texture=(shade,(2.6,2.8,3.1),.016))
city_bond(material('Kámen dómu'),course=.12)
city_paving(material('Kočičí hlavy'),.4,.2,.14)
city_paving(material('Dlažba'),.5,.25,.14)
for name,tone,shade in (('Taška','b15f40','7d432f'), ('Taška tmavá','8f4d39','62362b'), ('Taška světlá','c57a52','98553b'),
                        ('Taška stará','9a6950','6d4a39'), ('Taška hnědá','7e5c4b','573d33')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.1)
city_bond(surface('Krytina dómu','87503d',.76,texture=('5a352b',(1.2,1.4,2.1),.02)),course=.1)
surface('Plech','908c84',.62,.08,('6d6a64',(2.,2.2,1.2),.01))
city_bond(surface('Břidlice','6a6765',.7,texture=('4a4848',(1.2,1.4,2.1),.02)),course=.1)
surface('Krytina synagogy','7c6455',.66,.05,('5d493d',(2.,2.2,1.2),.01))
surface('Měděnka','78b496',.5,.2,('477c68',(3.1,3.3,1.4),.012))
surface('Měď','a2624a',.42,.35,('6e3f31',(3.1,3.3,1.4),.012))
surface('Vitráž','38404a',.5,texture=('1f242c',(3.,3.,3.),.004),glow=.3)
surface('Zlato','f0bd55',.28,.7)
surface('Litina','2f3735',.45,.35)
surface('Dřevo','74503a',.62,texture=('4b3021',(4.,4.,.6),.012))
surface('Plátno','fbf3e0',.7)
surface('Světlo','ffe6b0',.3,glow=5.4)
roofs = ('Taška','Taška tmavá','Taška světlá','Taška stará','Taška hnědá','Taška','Taška tmavá','Taška hnědá','Taška stará','Břidlice','Taška')
plasters = ('Omítka krémová','Omítka žlutá','Omítka okrová','Omítka růžová','Omítka zelená','Omítka krémová','Omítka modrá',
            'Omítka šedá','Omítka bílá','Omítka meruňková','Omítka cihlová')
panes = ('cool','cool','smoke','cool','curtain','cool','honey','cool','amber','smoke','honey','cool')


def barvy(name, axis, stops, w, h=None, base=None):
    """A wall painted by the shader. stops lists (share, tone) along a pattern: bands of height w, or diamonds w x h when h is given."""
    mat = surface(name,'ffffff',.7,texture=('c9beb0',(2.6,2.8,3.1),.014))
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
    if h:
        a, b = op('DIVIDE',split.outputs[axis],w), op('DIVIDE',split.outputs['Z'],h)
        share = op('MULTIPLY',op('MINIMUM',op('PINGPONG',op('ADD',a,b),.5),op('PINGPONG',op('SUBTRACT',a,b),.5)),2.)
    else:
        share = op('FRACT',op('DIVIDE',split.outputs['Z'],w))
    link(share,ramp.inputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    marks = ramp.color_ramp.elements
    while len(marks) < len(stops):
        marks.new(.5)
    for mark,(at,tone) in zip(marks,stops):
        mark.position, mark.color = at, color(tone)
    paint_ = nt.nodes['Principled BSDF'].inputs['Base Color']
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', 1.
    link(paint_.links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],paint_)
    return mat


barvy('Cihla pruhovaná','X',((0.,'b8573e'),(.76,'e3b878')),.3)
barvy('Sgrafito','X',((0.,'8f7a62'),(.16,'efe5cf'),(.6,'a8937a')),.2,.15)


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


# The checkerboard lies a little across the line of sight. The north side of the square is opened further, so that the town hall shows its front.
osa, osa_s, stred = .14, .36, (-.6,-1.)


def mesto(u, v):
    """u metres north and v metres west of the middle of the square."""
    return stred[0]+u*cos(osa)-v*sin(osa), stred[1]+u*sin(osa)+v*cos(osa)


def mapa(x, d):
    """The way back, from the picture to (north, west)."""
    a, b = x-stred[0], d-stred[1]
    return a*cos(osa)+b*sin(osa), b*cos(osa)-a*sin(osa)


sever = (6.9,1.5)   # a point on the north side of the square


def severni(t, a=0.):
    """t metres west along the north side and a metres behind its fronts."""
    return sever[0]-t*sin(osa_s)+a*cos(osa_s), sever[1]+t*cos(osa_s)+a*sin(osa_s)


skyline = .41
town = bd.City('Plzeň',1295,near=23.,far=116.,top=skyline,level=-.03,turn=.2,shrink=.36,cell=(8.,7.),storey=.42,pitch=.33,haze=(.05,.48),
               paint=62.,start=19.)


def ground(x, d):
    return 0. if d < 23. else town.ground(x,d)+.03


group('12  •  Zdi a střechy')
shops, storey = .82, .66   # ground floors and the floors above, before a house is scaled


def obdel(u, z, w, h, e=0.):
    return [(u-w/2-e,z-e),(u+w/2+e,z-e),(u+w/2+e,z+h+e),(u-w/2-e,z+h+e)]


def oblouk(u, z, w, h, n=6):
    """Outline of a round arch above a sill at z, anticlockwise."""
    s = z+h-w/2
    return [(u-w/2,z),(u+w/2,z)]+[(u+w/2*cos(i*pi/n),s+w/2*sin(i*pi/n)) for i in range(n+1)]


def ogiva(u, z, w, h, n=5):
    """Outline of a pointed arch above a sill at z, anticlockwise."""
    s, a = z+h-w*sin(acos(.5)), acos(.5)
    right = [(u-w/2+w*cos(a*i/n),s+w*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def kruh(u, z, r, n=16):
    return [(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)]


def ram(f, outer, inner, out, m, back=0.):
    """A moulded frame between two outlines of equally many points, out metres proud of the wall."""
    n = len(outer)
    f.add([(u,-v,z) for line,v in ((outer,back),(outer,out),(inner,out),(inner,back)) for u,z in line],
          [(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)],m)


def tabule(f, pts, out, m):
    f.face([(u,-out,z) for u,z in pts],m)


def hranol(q, u0, u1, profile, m, cap=None):
    """Extrude an anticlockwise (v, w) profile along u."""
    n = len(profile)
    vs = [(u,v,z) for u in (u0,u1) for v,z in profile]
    q.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    q.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))],cap or m)


def svah(q, u0, u1, a, b, m, t=.05):
    """A slab of roof between u0 and u1 from the eave a to the ridge b, both (v, w)."""
    line = [a,b,(b[0],b[1]+t),(a[0],a[1]+t)]
    hranol(q,u0,u1,line if a[0] < b[0] else [(a[0],a[1]+t),(b[0],b[1]+t),b,a],m)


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


def pas(q, pts, z, h, e, m='Kámen světlý'):
    """A string course of height h that stands e out of an outline."""
    n, wide = len(pts), odsad(pts,e)
    q.add([(u,v,w) for line,w in ((pts,z-.5*e),(wide,z),(wide,z+h),(pts,z+h+.7*e)) for u,v in line],
          [(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)],m)


def steny(q, pts):
    """One Plot for every wall of an anticlockwise outline, with its length."""
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        yield Plot(q,a,b,0.,atan2(d-b,c-a)), hypot(c-a,d-b)


def okno(f, u, z, w, h, trim, detail=1, top=0, glass=None):
    """A window in the wall v = 0. top adds a cornice (1) or a small gable (2)."""
    glass = glass or paint.choice(panes)
    pane = obdel(u,z,w,h)
    if detail < 1:
        return tabule(f,pane,.012,glass)
    if detail < 2:
        tabule(f,obdel(u,z,w,h,.045),.012,trim)
        tabule(f,pane,.022,glass)
        return
    ram(f,obdel(u,z,w,h,.05),pane,.036,trim)
    tabule(f,pane,.01,glass)
    f.block(u,-.016,z+.64*h,w,.014,.022,'Štuk')
    f.block(u+.03*w,-.016,z+h/2,.02,.014,h,'Štuk')
    f.block(u,-.045,z-.06,w+.15,.09,.03,trim)
    if top == 1:
        f.block(u,-.055,z+h+.11,w+.17,.11,.04,trim)
    elif top == 2:
        polygon(f,[(u-w/2-.1,z+h+.08),(u+w/2+.1,z+h+.08),(u,z+h+.21)],-.07,.07,trim)


def markyza(f, u, z, w, m):
    f.face([(u-w/2,-.36,z-.15),(u+w/2,-.36,z-.15),(u+w/2,-.01,z),(u-w/2,-.01,z)],m)
    f.face([(u-w/2,-.36,z-.22),(u+w/2,-.36,z-.22),(u+w/2,-.36,z-.15),(u-w/2,-.36,z-.15)],m)


awnings = ('b5483a','Plátno','3f6b5a','Plátno','c98b3a','4a6685')


def fasada(f, w, floors, wall, trim, detail=2, shop=.6):
    """Windows, shops, a gateway and cornices on the wall v = 0 from u = 0 to w."""
    band = trim if detail > 1 else wall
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
                ram(f,oblouk(u,0.,.52,.66),oblouk(u,0.,.42,.61),.05,trim)
            tabule(f,oblouk(u,0.,.42,.61),.012,paint.choice(('Dřevo','reveal','Dřevo')))
        elif paint.random() < shop:
            if detail:
                ram(f,obdel(u,.08,.72*p,.46,.04),obdel(u,.08,.72*p,.46),.03,paint.choice((trim,'Dřevo','Litina')))
            tabule(f,obdel(u,.08,.72*p,.46),.012,paint.choice(('honey','amber','cool','honey','smoke')))
            if detail > 1 and paint.random() < .4:
                markyza(f,u,.68,.92*p,paint.choice(awnings))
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


# Right halves of the gables: (share of the half width, share of the height) from the eaves to the top.
stity = {'voluta': ((1.05,-.06),(1.05,.1),(.88,.15),(.77,.27),(.73,.45),(.64,.5),(.64,.58),(.46,.63),(.4,.76),(.37,.94),(.3,1.02),(.16,1.12),(0.,1.16)),
         'stupně': ((1.05,-.06),(1.05,.23),(.8,.23),(.8,.47),(.56,.47),(.56,.71),(.32,.71),(.32,.95),(.14,.95),(.14,1.15),(0.,1.15)),
         'oblouk': ((1.05,-.06),(1.05,.17),(.86,.21),(.74,.38),(.68,.6),(.52,.63),(.48,.8),(.37,.96),(.2,1.08),(0.,1.13)),
         'trojúhelník': ((1.07,-.08),(1.07,.08),(0.,1.18))}


def stit(q, w, h, rise, wall, trim, druh, detail):
    """A decorated gable in front of a roof whose ridge runs into the plot."""
    half = [(s*w/2,h+t*rise) for s,t in stity[druh]]
    polygon(q,[(w/2+u,z) for u,z in half]+[(w/2-u,z) for u,z in half[-2::-1]],-.05,.13,wall)
    f = Plot(q,0.,-.05)
    okno(f,w/2,h+.22*rise,.27,.36,trim,min(2,detail+1),1)
    if w > 2.4:
        for s in (-1,1):
            okno(f,w/2+s*.24*w,h+.14*rise,.2,.26,trim,detail)
    f.block(w/2,-.03,h+.6*rise,.34*w,.08,.05,trim)
    f.block(w/2,-.03,h+.04,1.05*w,.08,.06,trim)
    if detail > 1:
        for (a,b),(c,e) in zip(half,half[1:]):
            for s in (-1,1):
                f.tube((w/2+s*a,.06,b),(w/2+s*c,.06,e),.035,trim,n=4)
        if druh != 'trojúhelník':
            lathe(f,w/2,.06,[(h+1.12*rise,.03),(h+1.17*rise,.07),(h+1.27*rise,.02)],trim,6)


def vikyr(f, u, a, h, s, wall, roof, trim, w=.46, t=.34, detail=1):
    """A dormer whose front stands a behind the wall v = 0, on a roof that climbs s per metre from the height h."""
    g = Plot(f,u+w/2,a,h+s*a,pi/2)
    long = (t+.17)/s
    hranol(g,0.,long,[(0.,-.15),(w,-.15),(w,t),(w/2,t+.17),(0.,t)],wall)
    for e,k in ((-.05,1),(w+.05,-1)):
        line = [(-.07,e,t-.03),(long,e,t-.03),(long,w/2,t+.2),(-.07,w/2,t+.2)]
        g.face(line if k > 0 else line[::-1],roof)
    g.face([(-.075,w+.05,t-.04),(-.075,-.05,t-.04),(-.075,w/2,t+.2)],trim)
    okno(Plot(f,u-w/2,a,h+s*a),w/2,.05,.24,.25,trim,detail)


def komin(q, u, v, z0, z1, m='Omítka krémová'):
    q.block(u,v,(z0+z1)/2,.2,.3,z1-z0,m)
    q.block(u,v,z1+.02,.27,.37,.05,'Taška stará')
    for s in (-.07,.07):
        q.vertical(u,v+s,z1+.04,z1+.16,.045,'Taška',.035,5)


def okenko(q, u, v, a, b, m='cool', t=.05):
    """A skylight on a slab of roof that climbs from a to b, both (v, w), at the share v of the way."""
    (s,z), (e,y) = a, b
    n, side = hypot(e-s,y-z), 1 if e > s else -1
    for w,h,lift,mat in ((.15,.17,.012,'Plech'),(.12,.14,.024,m)):
        pts = []
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            k = v+j*h/n
            pts.append((u+i*w,s+(e-s)*k-side*(y-z)/n*lift,z+(y-z)*k+abs(e-s)/n*lift+t))
        q.face(pts[::side],mat)


def strecha(q, w, l, h, rise, roof, wall, trim, kind, *, over=.13, dormers=(1,1), detail=1, chimneys=2, druh=None):
    """The roof of a house w wide and l deep above walls of height h."""
    if druh:
        g = Plot(q,w,0.,0.,pi/2)
        hranol(g,0.,l,[(0.,h),(w,h),(w/2,h+rise)],wall)
        drop = rise*over/(w/2)
        svah(g,.06,l+.05,(-over,h-drop),(w/2,h+rise),roof)
        svah(g,.06,l+.05,(w+over,h-drop),(w/2,h+rise),roof)
        stit(q,w,h,rise,wall,trim,druh,detail)
        for i in range(chimneys):
            komin(q,(.25,.75)[i%2]*w,l*(.45+.25*i),h+.2*rise,h+rise+.12)
        return
    if kind == 'valba':
        a, b = w/2+over, l/2+over
        frieze(q,w/2,l/2,[(h-.06,2*a,2*b),(h,2*a,2*b),(h+rise,2*max(.03,a-.85*b),.05)],roof)
        slope = rise/b
    elif kind == 'mansarda':
        k, up_ = .2*l, .62*rise
        hranol(q,0.,w,[(0.,h),(l,h),(l-k,h+up_),(l/2,h+rise),(k,h+up_)],wall)
        for v,s in ((0.,1),(l,-1)):
            svah(q,0.,w,(v-s*.17,h-.04),(v+s*k,h+up_),roof)
            svah(q,0.,w,(v+s*(k-.05),h+up_-.02),(l/2,h+rise),roof)
        slope = up_/k
    else:
        hranol(q,0.,w,[(0.,h),(l,h),(l/2,h+rise)],wall)
        drop = rise*over/(l/2)
        svah(q,0.,w,(-over,h-drop),(l/2,h+rise),roof)
        svah(q,0.,w,(l+over,h-drop),(l/2,h+rise),roof)
        slope = rise/(l/2)
    if kind != 'valba':
        q.tube((0.,l/2,h+rise+.05),(w,l/2,h+rise+.05),.04,roof,n=5)
    for f,n in ((q,dormers[0]),(Plot(q,w,l,0.,pi),dormers[1])):
        for i in range(n):
            u = w*(i+.5)/n+(.08*w*(-1)**i if n == 2 else 0.)
            if kind == 'mansarda':
                vikyr(f,u,.06,h+.06,slope,trim,roof,trim,.42,.36,detail)
            else:
                vikyr(f,u,.2*l if n < 3 else .16*l,h+.05,slope,wall if i%2 else trim,roof,trim,.44,.3,detail)
    if kind == 'sedlo' and detail:
        for f,n in ((q,dormers[0]),(Plot(q,w,l,0.,pi),dormers[1])):
            for i in range(paint.choice((0,1,2)) if n != 1 else 0):
                okenko(f,w*(.3+.4*i),.66 if n else .45,(-over,h-drop),(l/2,h+rise),paint.choice(('cool','cool','honey')))
    for i in range(chimneys):
        komin(q,(.2,.8,.5)[i]*w,l*(.38,.63,.4)[i],h+.4*rise,h+rise+paint.uniform(.14,.3),paint.choice(('Omítka krémová','redbrick','Omítka šedá')))


def dum(p, x, d, turn, w, l, floors, wall, roof, kind='sedlo', *, size=.74, celo=2, zada=1, bok=0, dormers=(1,1), rise=None, shop=.6, druh=None,
        trim=None):
    """A town house. Its front, w wide, faces -v and the plot lies behind it. bok puts windows into the end walls at u = 0 (1), w (2) or both (3)."""
    q = Plot(p,x,d,ground(x,d),turn,size)
    trim = trim or ('Štuk' if wall != 'Štuk' else 'Omítka krémová')
    h = shops+storey*(floors-1)+.12
    rise = rise or (.5*w if druh else .52*l)
    q.block(w/2,l/2,(h-.5)/2,w,l,h+.5,wall)
    if celo:
        fasada(q,w,floors,wall,trim,celo,shop)
    ends = [f for k,f in ((1,Plot(q,0.,l,0.,-pi/2)),(2,Plot(q,w,0.,0.,pi/2))) if bok&k]
    for f,long in [(Plot(q,w,l,0.,pi),w)]*bool(zada)+[(f,l) for f in ends]:
        bays = max(2,round(long/.8))
        for k in range(floors):
            for i in range(bays):
                okno(f,(i+.5)*long/bays,.18 if k == 0 else shops+storey*(k-1)+.16,.27,.37,trim,max(1,zada))
        f.block(long/2,-.05,h-.05,long,.1,.09,trim)
    strecha(q,w,l,h,rise,roof,wall,trim,kind,dormers=dormers,detail=min(1,max(celo,zada)) if celo < 2 else 2 if druh else 1,
            chimneys=paint.choice((1,2,2,3)) if not druh else 1,druh=druh)
    return q, h


zahrady = []


def rada(p, seed, x, d, turn, long, *, w=(2.2,3.2), l=(2.8,3.1), size=.74, floors=(2,3,3), celo=2, zada=0, konce=0, shop=.6,
         kinds=('sedlo','sedlo','mansarda','štít','štít'), plan=None, dormers=None):
    """Houses side by side from (x, d) along turn. konce asks for windows at the open ends: 1 at the start, 2 at the end, 3 both."""
    rng, sirky = Random(seed), []
    own = plan or {}
    if long < 1.:
        return
    while sum(sirky) < max(.1,long/size-.5*w[0]):
        sirky.append(own.get(len(sirky),{}).get('w') or rng.uniform(*w))
    k, u, before = long/size/sum(sirky), 0., ()
    for i,s in enumerate(sirky):
        look = dict(own.get(i,{}))
        look.pop('w',None)
        wall = look.pop('wall',None) or rng.choice([m for m in plasters if m not in before])
        roof, before = look.pop('roof',None) or rng.choice(roofs), (*before[-2:],wall)
        kind = look.pop('kind',None) or rng.choice(kinds)
        druh = look.pop('druh',None) or (rng.choice(tuple(stity)) if kind == 'štít' and celo else 'trojúhelník' if kind == 'štít' else None)
        bok = (1 if i == 0 and konce&1 else 0)+(2 if i == len(sirky)-1 and konce&2 else 0)
        back = .008*(i%2)   # neighbours never share a plane
        dum(p,x+u*cos(turn)-back*sin(turn),d+u*sin(turn)+back*cos(turn),turn,s*k,look.pop('l',None) or rng.uniform(*l),look.pop('floors',None) or rng.choice(floors),wall,roof,
            'sedlo' if kind == 'štít' else kind,size=size,celo=celo,zada=zada,bok=bok,druh=druh,shop=shop,
            dormers=look.pop('dormers',None) or dormers or (rng.choice((0,1,2,2)),rng.choice((0,1,1,2))),**look)
        u += s*k*size


def blok(name, seed, x, d, turn, a, b, *, hloubka=2.2, celo=2, sever_=True, jih=True, zapad=True, vychod=True, size=.74, floors=(2,3,3), dvur=True, plan=None):
    """A block of the checkerboard with its corner at (x, d): a metres north along turn and b metres west. The courtyard is green."""
    p, at = city_parts(), Plot(city_parts(),x,d,0.,turn)
    look = dict(size=size,l=(hloubka/size-.15,hloubka/size),floors=floors)
    if vychod:
        rada(p,seed,*at.point(0.,0.)[:2],turn,a,celo=celo,konce=1,plan=plan,**look)
    if zapad:
        rada(p,seed+1,*at.point(a,b)[:2],turn+pi,a,celo=0,zada=1,konce=2,**look)
    if jih:
        rada(p,seed+2,*at.point(0.,b-hloubka)[:2],turn-pi/2,b-2*hloubka,celo=1,**look)
    if sever_:
        rada(p,seed+3,*at.point(a,hloubka)[:2],turn+pi/2,b-2*hloubka,celo=0,zada=1,**look)
    p.draw(name,0,0,0)
    if dvur:
        zahrady.append((at,hloubka+.35,a-hloubka-.35,hloubka+.35,b-hloubka-.35,seed))


def krivka(points):
    """A smooth curve y(x) through (x, y) points, straight beyond both ends."""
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


def gotika(f, u, z, w, h, lights=2, border=.42, out=.36, m='Kámen světlý', glass='Vitráž'):
    """A traceried window in the wall v = 0. w and h measure the glass above the sill at z."""
    inner, spring = ogiva(u,z,w,h), z+h-.866*w
    f.face([(a,-.05,b) for a,b in inner],glass)
    ram(f,ogiva(u,z-.7*border,w+2*border,h+1.8*border),inner,out,m)
    if lights < 2:
        return
    p = w/lights
    for i in range(1,lights):
        f.block(u-w/2+i*p+.02*w,-.14,(z+spring)/2,.17,.2,spring-z,m)
    for i in range(lights):
        x = u-w/2+(i+.5)*p
        archivolt(f,x,-.22,spring-.12*p,.4*p,.62*p,.12*p,.16,m,steps=4)
    archivolt(f,u,-.24,spring+.36*w,.17*w,.17*w,.06*w,.18,m,steps=9,start=0,stop=2*pi)


def operak(f, u, w, stages, m, slope=1.2):
    """A buttress on the wall v = 0. stages lists (height, projection) upwards."""
    line = [(.1,-3.),(-stages[0][1],-3.)]
    for (h,e),(_,g) in zip(stages,[*stages[1:],(0.,0.)]):
        line += [(-e,h),(-g,h+slope*(e-g))]
    line[-1] = (.1,line[-1][1])
    n = len(line)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in line],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def fiala(q, u, v, z, w, h, m='Kámen světlý'):
    """A pinnacle: square shaft, small gables, tapering spirelet."""
    q.block(u,v,z+.23*h,w,w,.46*h,m)
    rings(q,[[(u+a*r,v+b*r,z+t*h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for t,r in ((.46,.66*w),(.52,.66*w),(.56,.4*w),(.97,.05*w))],m)
    q.block(u,v,z+.9*h,.34*w,.34*w,.06*h,m)


def romanske(f, u, z, w, h, lights=1, border=.3, out=.22, m='Cihla žlutá', glass='Vitráž', n=7):
    """A round-arched window in the wall v = 0, divided by slim columns."""
    ram(f,oblouk(u,z-border,w+2*border,h+2*border,n),oblouk(u,z,w,h,n),out,m)
    tabule(f,oblouk(u,z,w,h,n),.04,glass)
    if lights < 2:
        return
    p, spring = w/lights, z+h-w/2
    for i in range(1,lights):
        f.vertical(u-w/2+i*p+.02*w,-.12,z,spring-.1*w,.1,m,n=5)
    for i in range(lights):
        archivolt(f,u-w/2+(i+.5)*p,-.16,spring-.1*w,.38*p,.38*p,.13*p,.14,m,steps=5)


def koule(q, u, v, z, r, m='Zlato'):
    lathe(q,u,v,[(z-r,.12*r),(z-.5*r,.85*r),(z,r),(z+.5*r,.85*r),(z+r,.12*r)],m,8)


group('13  •  Katedrála svatého Bartoloměje')
K, srdce = .112, mesto(3.,.5)


def katedrala(p):
    """St Bartholomew's in real metres: u north, v west, the choir towards the viewer."""
    q = Plot(p,*srdce,0.,osa,K)
    zed, svetly, kryt, med = 'Kámen dómu', 'Kámen světlý', 'Krytina dómu', 'Měděnka'
    chor = [(-6.,-3.),(-6.,-24.),(-2.6,-28.4),(2.6,-28.4),(6.,-24.),(6.,-3.)]
    lod = [(-14.8,24.),(-14.8,-4.),(14.8,-4.),(14.8,24.)]
    for body,h in ((chor,21.),(lod,19.6)):
        rings(q,[[(u,v,z) for u,v in body] for z in (-3.,h)],zed)
        rings(q,[[(u,v,z) for u,v in odsad(body,e)] for e,z in ((.5,-3.),(.5,1.7),(0.,2.3))],svetly,False)
        pas(q,body,h-1.1,.6,.5)
        pas(q,body,4.4,.35,.3)
    walls = list(steny(q,chor))
    for u in (5.4,11.4,18.):
        gotika(walls[0][0],u,6.4,2.7,12.2,3)
    for f,w in walls[1:4]:
        gotika(f,w/2,6.4,2.5,12.2,2)
    turns = (-1.24,-.46,.46,1.24)
    for (u,v),turn in zip(chor[1:5],turns):
        f = Plot(q,u,v,0.,turn)
        operak(f,0.,1.3,[(8.,3.),(15.,2.1),(19.4,1.1)],zed)
        fiala(f,0.,-.9,19.6,1.1,6.)
    for u in (8.4,14.6):
        operak(walls[0][0],u,1.2,[(8.,2.6),(15.,1.8),(19.4,1.)],zed)
    # The hall of three naves under one steep roof, with the south porch.
    f, _ = next(steny(q,lod))
    for u in (5.2,14.,22.8):
        gotika(f,u,6.2,3.1,11.4,3)
    for u in (.7,9.6,18.4,27.2):
        operak(f,u,1.4,[(7.,3.),(13.5,2.1),(17.8,1.1)],zed)
        fiala(f,u,-.8,18.,1.1,5.6)
    f.block(14.,-2.5,2.6,6.6,5.,11.2,zed)
    g = Plot(f,17.3,-5.,0.,pi/2)
    for low in ((-.5,7.9),(7.1,7.9)):
        svah(g,-.4,5.,low,(3.3,12.6),kryt,.3)
    front = Plot(f,14.,-5.)
    polygon(front,[(-3.3,8.),(3.3,8.),(0.,12.4)],-.02,.5,zed)
    gotika(front,0.,.2,3.,6.4,1,.6,.5,glass='Dřevo')
    east = Plot(q,-14.8,-4.)
    for u in (4.5,25.1):
        gotika(east,u,6.2,2.7,11.4,3)
    for u,v,turn in ((-14.8,-4.,-pi/4),(14.8,-4.,pi/4)):
        f = Plot(q,u,v,0.,turn)
        operak(f,0.,1.4,[(7.,3.2),(13.5,2.2),(17.8,1.1)],zed)
        fiala(f,0.,-.9,18.,1.1,5.6)
    # The burial chapel of the Šternberks south of the choir, the sacristy on the other side.
    kaple = [(-6.,-6.4),(-12.6,-6.4),(-12.6,-15.6),(-10.4,-18.35),(-6.,-18.35)]
    rings(q,[[(u,v,z) for u,v in kaple] for z in (-3.,10.6)],zed)
    pas(q,kaple,9.8,.7,.45)
    rim = [(u,v,10.7) for u,v in odsad(kaple,.4)]
    q.add([*rim,(-6.2,-12.3,18.6)],[(i,i+1,5) for i in range(4)],kryt)
    for i,(f,w) in enumerate(steny(q,kaple)):
        if i in (1,2,3):
            gotika(f,w/2,3.4,1.9,5.6,2,.36,.3)
        if i in (1,2,3):
            operak(f,0.,.8,[(5.,1.5),(9.,.9)],zed)
            fiala(f,0.,-.4,10.2,.8,4.6)
    lathe(q,-8.6,-12.3,[(13.6,.7),(17.4,.62),(17.7,.95),(23.4,.05)],med,8,pi/8)
    q.block(9.6,-10.6,2.6,7.2,11.4,11.2,zed)
    svah(Plot(q,0.,0.,0.,pi/2),-16.8,-4.6,(-13.8,8.),(-5.8,15.),kryt,.3)
    side = Plot(q,6.,-16.3)
    gotika(side,3.8,2.6,1.6,4.,2,.3,.25)
    # Roofs.
    frieze(q,0.,10.,[(19.4,31.4,29.6),(19.9,31.4,29.6),(43.,.2,9.6)],kryt)
    low = [(u,v,20.8) for u,v in odsad(chor,.7)]
    end, inner = (0.,-22.4,33.), (0.,3.,33.)
    q.face([low[0],low[1],end,inner],kryt)
    q.face([low[4],low[5],inner,end],kryt)
    for i in (1,2,3):
        q.face([low[i],low[i+1],end],kryt)
    q.tube(inner,end,.2,med,n=5)
    q.tube((0.,5.4,43.),(0.,14.6,43.),.24,med,n=5)
    for v in (5.2,14.8):
        q.vertical(0.,v,43.,46.4,.12,'Zlato',n=4)
        koule(q,0.,v,44.4,.5)
    koule(q,0.,-22.4,33.8,.5)
    for v in (4.,10.,16.):
        for z,s in ((24.6,.92),(31.4,.62)):
            g = Plot(q,-15.7*s+1.7,v,z,-pi/2)
            hranol(Plot(g,.6,0.,0.,pi/2),0.,1.6,[(0.,0.),(1.2,0.),(.6,1.3)],kryt)
            g.face([(-.45,-.03,.1),(.45,-.03,.1),(0.,-.03,1.05)],'reveal')
    lathe(q,0.,9.,[(41.6,1.3),(47.6,1.1),(48.,1.6),(48.6,1.2),(58.4,.07)],med,8,pi/8)
    for f,w in steny(q,odsad([(-.8,8.2),(.8,8.2),(.8,9.8),(-.8,9.8)],.36)):
        tabule(f,ogiva(w/2,43.6,.7,3.2,3),.03,'reveal')
    koule(q,0.,9.,58.8,.42)
    # The north-western tower, the only one of the two that was built.
    t = Plot(q,10.5,20.4)
    ctverec = [(-5.5,-5.5),(5.5,-5.5),(5.5,5.5),(-5.5,5.5)]
    frieze(t,0.,0.,[(-3.,12.4,12.4),(2.4,12.4,12.4),(3.2,11.,11.),(57.6,11.,11.)],zed)
    for z in (13.,25.,37.,49.):
        pas(t,ctverec,z,.6,.42)
    for turn in (0.,-pi/2):
        f = Plot(t,5.5*sin(turn),-5.5*cos(turn),0.,turn)
        gotika(f,0.,27.4,1.9,7.,2,.4,.34)
        gotika(f,0.,39.,3.4,8.6,3,.5,.42,glass='reveal')
        for i in range(5):
            f.block(0.,-.1,40.+1.1*i,3.2,.12,.22,'Dřevo')
        for s in (-1,1):
            operak(f,s*4.7,1.5,[(24.,1.7),(36.,1.2),(47.6,.7)],zed)
            gotika(f,s*2.9,50.8,.8,2.6,1,.2,.2,glass='reveal')
        tabule(f,kruh(0.,53.4,2.1,20),.12,'Štuk')
        archivolt(f,0.,-.3,53.4,2.05,2.05,.32,.3,'Zlato',steps=20,start=0,stop=2*pi)
        f.block(.1,-.2,54.2,.24,.1,1.7,'Litina')
        f.block(.55,-.2,53.3,1.2,.1,.24,'Litina')
    frieze(t,0.,0.,[(56.8,11.2,11.2),(58.2,13.6,13.6),(59.,13.6,13.6)],svetly)
    for f,w in steny(t,odsad(ctverec,1.1)):
        f.block(w/2,.18,60.5,w,.26,.26,svetly)
        for i in range(12):
            f.block((i+.5)*w/12,.18,59.7,.26,.2,1.4,svetly)
    lathe(t,0.,0.,[(59.,4.5),(63.8,4.4),(64.3,5.),(65.6,4.35),(98.4,.16)],med,8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        t.tube((4.38*cos(a),4.38*sin(a),65.6),(.18*cos(a),.18*sin(a),98.2),.15,'Měděnka světlá',.05,4)
    for g,w in steny(t,[(4.1/cos(pi/8)*cos(pi/8+k*pi/4),4.1/cos(pi/8)*sin(pi/8+k*pi/4)) for k in range(8)]):
        tabule(g,ogiva(w/2,60.,1.3,3.2,3),.12,'reveal')
    for turn in (0.,-pi/2,pi/2):
        g = Plot(t,3.6*sin(turn),-3.6*cos(turn),67.4,turn)
        hranol(Plot(g,.9,-.35,0.,pi/2),0.,2.4,[(0.,-.6),(1.8,-.6),(1.8,1.7),(.9,3.4),(0.,1.7)],med)
        tabule(Plot(g,0.,-.35),ogiva(0.,.2,.9,1.9,3),.04,'reveal')
    koule(t,0.,0.,98.9,.75)
    t.vertical(0.,0.,99.4,102.3,.11,'Zlato',n=4)
    t.block(0.,0.,101.3,1.5,.16,.2,'Zlato')


surface('Měděnka světlá','a5d2b8',.5,.15)
p = city_parts()
katedrala(p)
p.draw('Katedrála svatého Bartoloměje',0,0,0)


group('14  •  Velká synagoga')
KS, syn = .145, mesto(.15,18.6)


def hvezda(q, u, v, z, r, m='Zlato'):
    """A six-pointed star that faces the viewer."""
    for first in (pi/2,-pi/2):
        tips = [(u+r*cos(first+k*2*pi/3),v,z+r*sin(first+k*2*pi/3)) for k in range(3)]
        for a,b in zip(tips,tips[1:]+tips[:1]):
            q.tube(a,b,.13*r,m,n=4)


def synagoga(p):
    """The Great Synagogue in real metres: u north, v west, its street front in v = 0."""
    q = Plot(p,*syn,0.,osa,KS)
    cihla, zluta, plech, med = 'Cihla pruhovaná', 'Cihla žlutá', 'Plech', 'Měď'
    along = Plot(q,0.,0.,0.,pi/2)   # u runs west, v south
    q.block(0.,25.,7.,31.,40.,20.,cihla)
    q.block(0.,25.5,9.7,17.4,41.,26.6,cihla)
    hranol(along,4.,46.,[(-8.7,23.),(8.7,23.),(0.,30.)],cihla)
    for s in (-1,1):
        svah(along,3.,46.4,(s*9.5,22.4),(0.,30.1),'Krytina synagogy',.3)
        svah(along,5.,45.4,(s*16.2,16.6),(s*8.6,20.4),'Krytina synagogy',.3)
    along.tube((3.,0.,30.5),(46.4,0.,30.5),.24,plech,n=5)
    south = Plot(q,-15.5,45.,0.,-pi/2)
    for i in range(6):
        u = 3.6+6.4*i
        romanske(south,u,7.6,3.1,7.2,2,.42,.3)
        for s in (-1,1):
            romanske(south,u+.85*s,2.2,1.05,3.2,1,.24,.2)
        south.block(u+3.2,-.22,8.,.9,.44,16.6,zluta)
        clear = Plot(q,-8.7,45.,0.,-pi/2)
        tabule(clear,kruh(u,21.6,.8,10),.04,'Vitráž')
        archivolt(clear,u,-.2,21.6,.8,.8,.24,.2,zluta,steps=10,start=0,stop=2*pi)
    south.block(20.,-.3,16.4,40.,.6,.7,zluta)
    # The middle of the front: portal, a row of windows, the rose in its great arch, a stepped gable.
    q.block(0.,3.,9.7,15.8,7.,29.6,cihla)
    f = Plot(q,0.,-.5)
    steps = ((7.9,26.),(6.4,27.5),(4.9,29.),(3.4,30.5),(1.9,32.))
    line = [(7.9,24.4)]
    for (a,z),(b,_) in zip(steps,steps[1:]+((0.,0.),)):
        line += [(a,z),(b,z)] if b else [(a,z)]
    polygon(f,[(-u,z) for u,z in line[:1]]+line+[(-u,z) for u,z in line[:0:-1]],-.02,1.3,cihla)
    for (a,z),(b,_) in zip(steps,steps[1:]+((-1.9,0.),)):
        for s in (-1,1)[:1 if b < 0 else 2]:
            f.block(s*(a+b)/2,.6,z+.22,a-b+.5,1.6,.5,zluta)
    for s in (-1,1):
        fiala(f,s*7.4,.5,26.3,1.,4.,zluta)
    lathe(f,0.,.6,[(32.4,1.),(33.4,1.2),(34.2,.8),(35.,.2)],med,10)
    for i in range(5):
        u = 2.5*(i-2)
        romanske(f,u,24.3,1.25,4.4-1.1*abs(i-2),1,.24,.24,glass='Cihla žlutá' if i%2 else 'Vitráž')
    archivolt(f,0.,-.62,16.2,5.3,5.3,.95,.62,zluta,steps=18)
    for s in (-1,1):
        f.vertical(s*5.78,-.34,9.,16.2,.42,zluta,n=8)
        f.block(s*5.78,-.36,16.2,1.2,.9,.5,zluta)
    tabule(f,kruh(0.,16.6,3.5,24),.1,'Vitráž')
    archivolt(f,0.,-.42,16.6,3.5,3.5,.55,.42,zluta,steps=24,start=0,stop=2*pi)
    archivolt(f,0.,-.34,16.6,1.05,1.05,.26,.24,zluta,steps=12,start=0,stop=2*pi)
    for k in range(10):
        a = k*pi/5+.19
        f.tube((1.25*cos(a),-.24,16.6+1.25*sin(a)),(3.5*cos(a),-.24,16.6+3.5*sin(a)),.11,zluta,n=4)
    for i in range(6):
        romanske(f,2.15*(i-2.5),9.3,1.1,2.4,1,.22,.2)
    f.block(0.,-.3,12.75,14.8,.6,.45,zluta)
    f.block(0.,-.3,23.9,15.8,.7,.6,zluta)
    f.block(0.,-.9,3.,14.4,1.8,11.2,cihla)
    svah(Plot(f,0.,0.,0.,0.),-7.5,7.5,(-2.3,8.5),(.2,9.4),med,.2)
    porch = Plot(f,0.,-1.8)
    for i in range(3):
        u = 4.5*(i-1)
        for k,(w,h) in enumerate(((3.7,6.8),(3.1,6.2))):
            ram(porch,oblouk(u,-.1,w,h,9),oblouk(u,-.1,w-.6,h-.45,9),.5-.2*k,zluta if k == 0 else 'Kámen světlý')
        tabule(porch,oblouk(u,-.1,2.6,5.8,9),.05,'Dřevo')
        porch.face([(u-1.1,-.07,3.4),(u+1.1,-.07,3.4),(u+1.1,-.07,4.2),(u-1.1,-.07,4.2)],'honey')
    for u in (-6.9,-2.25,2.25,6.9):
        porch.vertical(u,-.55,0.,4.6,.34,'Kámen světlý',n=8)
        porch.block(u,-.55,4.8,1.,1.,.5,'Kámen světlý')
    for k in range(4):
        q.block(0.,-3.5-.45*k,-.1*k-.2,14.6+.8*k,.5,.8,'Žula')
    # Two towers: square below, octagonal above, with onion domes and gilded stars.
    for s in (-1,1):
        t = Plot(q,s*12.4,3.7)
        half = 4.6
        box4 = [(-half,-half),(half,-half),(half,half),(-half,half)]
        frieze(t,0.,0.,[(-3.,10.,10.),(1.5,10.,10.),(1.9,9.2,9.2),(24.6,9.2,9.2)],cihla)
        for turn in (0.,-pi/2):
            g = Plot(t,half*sin(turn),-half*cos(turn),0.,turn)
            romanske(g,0.,2.6,2.2,4.6,1,.45,.34)
            romanske(g,0.,9.,3.6,5.2,2,.5,.36)
            romanske(g,0.,16.4,4.4,5.6,3,.5,.36)
            for u in (-4.05,4.05):
                g.block(u,-.2,12.8,1.05,.4,22.,cihla)
                g.block(u,-.24,1.4,1.3,.5,1.,zluta)
            for z in (8.,15.2):
                g.block(0.,-.24,z,9.2,.46,.4,zluta)
            for i in range(9):
                g.block(-4.+i,-.34,22.9,.42,.3,.9,zluta)
        pas(t,box4,23.6,.8,.7,zluta)
        for u,v in box4:
            lathe(t,.9*u,.9*v,[(24.4,.78),(27.4,.78),(27.6,1.),(27.9,.95),(28.9,.62),(29.8,.08)],zluta,8)
        r = 4.3/cos(pi/8)
        ring = [(r*cos(pi/8+k*pi/4),r*sin(pi/8+k*pi/4)) for k in range(8)]
        lathe(t,0.,0.,[(24.4,r),(34.4,r)],cihla,8,pi/8)
        for i,(g,w) in enumerate(steny(t,ring)):
            if i in (3,4,5,6):
                romanske(g,w/2,26.6,1.9,5.6,2 if i in (4,5) else 1,.36,.3,glass='reveal')
            g.block(0.,-.02,29.3,.5,.4,9.,zluta)
        pas(t,ring,25.,.5,.4,zluta)
        pas(t,ring,33.4,.9,.75,zluta)
        dome = [(34.6,4.7),(35.2,4.1),(35.7,4.1),(36.6,4.75),(37.8,4.95),(39.,4.5),(40.1,3.35),(41.,2.1),(41.9,1.15),(42.9,.6),(44.,.26)]
        lathe(t,0.,0.,dome,med,16,pi/16)
        for k in range(8):
            a = k*pi/4+pi/8
            for (z0,r0),(z1,r1) in zip(dome[2:],dome[3:]):
                t.tube((r0*cos(a),r0*sin(a),z0),(r1*cos(a),r1*sin(a),z1),.15,'Zlato',n=4)
        koule(t,0.,0.,44.4,.42)
        t.vertical(0.,0.,44.6,46.,.12,'Zlato',n=4)
        hvezda(t,0.,0.,47.2,1.35)
        # Stair wings beside the towers.
        q.block(s*18.9,6.2,5.8,4.2,9.,17.6,cihla)
        w = Plot(q,s*18.9,1.7)
        for z,h in ((2.4,3.6),(8.6,4.)):
            romanske(w,0.,z,1.7,h,1,.36,.28)
        w.block(0.,-.24,14.3,4.4,.5,.6,zluta)
        frieze(q,s*18.9,6.2,[(14.6,4.8,9.6),(14.9,4.8,9.6),(17.8,.5,4.)],plech)


p = city_parts()
synagoga(p)
p.draw('Velká synagoga',0,0,0)


group('15  •  Radnice')
KR, WR = .142, 30.


def obelisk(q, u, v, z, h, m='Kámen světlý'):
    q.block(u,v,z+.12*h,.24*h,.24*h,.24*h,m)
    rings(q,[[(u+a*r,v+b*r,y) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for y,r in ((z+.24*h,.085*h),(z+.92*h,.03*h))],m)
    koule(q,u,v,z+.95*h,.06*h,m)


def radnice(p):
    """The town hall in real metres: u east along the front, v north. Three gables, everything drawn in sgraffito."""
    q = Plot(p,scale=KR)
    kamen, omitka = 'Kámen světlý', 'Štuk'
    W, H, L = WR, 20.6, 15.
    q.block(W/2,L/2,H/2-1.5,W,L,H+3.,'Sgrafito')
    q.block(W/2,-.2,.3,W+.4,.6,1.8,'Žula')
    axes = [2.4+4.2*i for i in range(7)]
    for i,u in enumerate(axes):
        if i == 3:
            ram(q,oblouk(u,-.2,4.2,6.2,8),oblouk(u,-.2,2.7,5.2,8),.7,kamen)
            tabule(q,oblouk(u,-.2,2.7,5.2,8),.05,'Dřevo')
            for s in (-1,1):
                q.vertical(u+2.6*s,-.8,.2,5.8,.32,kamen,n=7)
            q.block(u,-.9,6.25,6.6,1.6,.6,kamen)
        else:
            ram(q,obdel(u,1.7,2.1,3.,.4),obdel(u,1.7,2.1,3.),.35,kamen)
            tabule(q,obdel(u,1.7,2.1,3.),.05,'honey' if i%2 else 'cool')
            for k in (-1,0,1):
                q.block(u+.55*k+.04,-.2,3.2,.09,.1,3.,'Litina')
        for z,w,h,kind in ((7.6,2.3,3.1,1),(12.6,2.1,2.4,0),(16.4,1.9,1.9,0)):
            ram(q,obdel(u,z,w,h,.32),obdel(u,z,w,h),.28,kamen)
            tabule(q,obdel(u,z,w,h),.05,paint.choice(('cool','honey','cool','amber','cool')))
            q.block(u+.05,-.14,z+h/2,.2,.18,h,omitka)
            q.block(u,-.14,z+.62*h,w,.18,.18,omitka)
            q.block(u,-.32,z-.42,w+.9,.6,.24,kamen)
            if kind:
                polygon(q,[(u-w/2-.6,z+h+.5),(u+w/2+.6,z+h+.5),(u,z+h+1.6)],-.4,.4,kamen)
        if i < 6:
            for z,h in ((7.4,3.6),(12.4,2.8)):   # painted figures between the windows
                tabule(q,obdel(u+2.1,z,1.3,h,.12),.02,'Štuk')
                tabule(q,obdel(u+2.1,z,1.3,h),.035,'Sgrafito tmavé')
    for z,h,e in ((6.7,.4,.4),(11.6,.45,.45),(15.5,.4,.4),(19.9,.7,1.)):
        q.block(W/2,-e/2,z,W+.5*(e > .9),e,h,kamen)
    for i in range(15):
        archivolt(q,1.+2.*i,-.5,19.,.72,.62,.18,.5,omitka,steps=5)
    # The gables stand on a low parapet, with obelisks between them.
    q.block(W/2,.2,21.2,W,.7,1.4,'Sgrafito')
    q.block(W/2,.1,22.05,W+.3,1.,.3,kamen)
    half = ((4.1,22.),(4.1,23.4),(3.3,23.8),(2.9,24.6),(2.8,26.2),(2.3,26.5),(2.3,27.2),(1.7,27.5),(1.4,28.4),(1.3,29.4),(.8,29.8),(.4,30.5),(0.,30.7))
    for g in (5.3,15.,24.7):
        polygon(q,[(g+u,z) for u,z in half]+[(g-u,z) for u,z in half[-2::-1]],-.05,.7,'Sgrafito')
        f = Plot(q,g,-.05)
        for (a,b),(c,e) in zip(half[1:],half[2:]):
            for s in (-1,1):
                f.tube((s*a,.25,b),(s*c,.25,e),.2,kamen,n=4)
        f.block(0.,-.2,26.6,5.,.4,.3,kamen)
        f.block(0.,-.2,29.2,2.8,.4,.26,kamen)
        for u in (-1.35,1.35):
            ram(f,oblouk(u,23.4,1.5,2.4),oblouk(u,23.5,1.1,2.1),.25,kamen)
            tabule(f,oblouk(u,23.5,1.1,2.1),.05,'honey')
        tabule(f,kruh(0.,28.,.55,10),.05,'reveal')
        archivolt(f,0.,-.2,28.,.55,.55,.2,.2,kamen,steps=10,start=0,stop=2*pi)
        hranol(Plot(q,g+3.2,.5,0.,pi/2),0.,5.6,[(0.,21.),(6.4,21.),(3.2,28.6)],'Taška tmavá')
        obelisk(f,0.,.3,30.7,2.6)
    for u in (.5,10.15,19.85,29.5):
        obelisk(q,u,.2,22.2,4.6)
    frieze(q,W/2,L/2+.3,[(H-.2,W+.9,L+.6),(H+.1,W+.9,L+.6),(H+11.,WR-12.,.4)],'Taška tmavá')
    # The end wall towards the viewer.
    end = Plot(q,W,0.,0.,pi/2)
    end.face([(0.,-.05,-1.),(L,-.05,-1.),(L,-.05,H-.3),(0.,-.05,H-.3)],'Sgrafito boční')
    for i in range(3):
        for z,h in ((12.6,2.4),(16.4,1.9)):
            ram(end,obdel(3.4+4.2*i,z,1.9,h,.3),obdel(3.4+4.2*i,z,1.9,h),.24,kamen)
            tabule(end,obdel(3.4+4.2*i,z,1.9,h),.1,'cool' if i%2 else 'honey')
    end.block(L/2,-.4,19.9,L,.8,.7,kamen)
    t = Plot(q,W/2,L/2+.3)
    lathe(t,0.,0.,[(H+10.4,1.5),(H+14.,1.4),(H+14.2,2.),(H+14.8,1.9),(H+15.8,1.5),(H+16.6,.7),(H+17.6,.5),(H+20.4,.06)],'Měděnka',8,pi/8)
    for g,w in steny(t,[(1.35*cos(pi/8+k*pi/4),1.35*sin(pi/8+k*pi/4)) for k in range(8)]):
        tabule(g,oblouk(w/2,H+11.4,.6,1.9,4),.08,'honey')
    koule(t,0.,0.,H+20.6,.34)


barvy('Sgrafito boční','Y',((0.,'8f7a62'),(.16,'efe5cf'),(.6,'a8937a')),.2,.15)
barvy('Sgrafito tmavé','X',((0.,'6d5a47'),(.34,'8f7a62')),.09,.12)
p = city_parts()
radnice(p)
p.draw('Radnice',*severni(1.9),0.,osa_s-pi/2)


group('16  •  Velké divadlo')
KD, divadlo_at = .122, mesto(-5.75,11.)


def socha(q, u, v, z, h, m='Štuk', arm=0):
    """A standing figure. arm raises a wreath."""
    lathe(q,u,v,[(z,.13*h),(z+.1*h,.16*h),(z+.42*h,.11*h),(z+.62*h,.15*h),(z+.78*h,.1*h),(z+.82*h,.05*h),(z+.86*h,.075*h),(z+.95*h,.07*h),(z+h,.02*h)],m,7)
    if arm:
        q.tube((u+.1*h,v,z+.72*h),(u+.3*h,v,z+1.08*h),.035*h,m,n=5)
        archivolt(q,u+.32*h,v,z+1.2*h,.09*h,.09*h,.035*h,.05*h,m,steps=8,start=0,stop=2*pi)


def divadlo(p):
    """The Great Theatre from behind, in real metres: u north, v west. The front with its carriage porch looks the other way."""
    q = Plot(p,*divadlo_at,0.,osa,KD)
    zed, trim, plech = 'Divadlo', 'Štuk', 'Plech'
    q.block(0.,14.6,.2,29.,31.,5.,'Žula')
    for u,v,w,l,h in ((0.,16.5,28.,28.,16.),(0.,4.6,22.,10.,19.),(0.,10.8,19.,13.,25.),(0.,24.,24.,12.,20.)):
        q.block(u,v,h/2,w,l,h,zed)
    def patra(f, wide, n, rows, top):
        for i in range(n):
            u = (i+.5)*wide/n
            for z,w,h in rows:
                ram(f,oblouk(u,z,w+.6,h+.4),oblouk(u,z,w,h),.28,trim)
                tabule(f,oblouk(u,z,w,h),.05,paint.choice(('honey','cool','amber','honey')))
            f.block(i*wide/n+.4,-.2,(top+2.7)/2,.8,.4,top-2.7,trim)
        f.block(wide-.4,-.2,(top+2.7)/2,.8,.4,top-2.7,trim)
        f.block(wide/2,-.35,top-.4,wide+.6,.7,.8,trim)
        f.block(wide/2,-.2,9.,wide,.4,.5,trim)
    patra(Plot(q,-11.,-.4),22.,5,((3.6,2.,4.),(10.4,2.2,5.6)),19.)
    patra(Plot(q,-14.,30.5,0.,-pi/2),28.,7,((3.6,1.8,3.8),(10.,2.,4.2)),16.)
    patra(Plot(q,-11.,9.6,0.,-pi/2),10.,2,((3.6,1.8,4.),(10.4,2.,5.4)),19.)
    stage = Plot(q,-9.5,4.3)
    for i in range(5):
        u = 1.9+3.8*i
        ram(stage,kruh(u,22.,1.35,12),kruh(u,22.,1.,12),.25,trim)
        tabule(stage,kruh(u,22.,1.,12),.05,'reveal')
    stage.block(9.5,-.4,24.6,19.8,.9,.9,trim)
    frieze(q,0.,4.4,[(19.,22.6,10.2),(19.3,22.6,10.2),(21.4,20.,1.)],plech)
    frieze(q,0.,10.8,[(25.,20.4,14.4),(25.4,20.4,14.4),(30.6,11.,3.4),(31.2,10.6,3.)],plech)
    frieze(q,0.,16.5,[(16.,28.8,28.8),(16.3,28.8,28.8),(18.4,23.,24.)],plech)
    rows = [(20.,25.,14.8),(20.6,25.,14.8),(23.4,22.4,12.6),(25.6,17.6,9.4),(26.8,11.,5.4)]
    frieze(q,0.,24.2,rows,'Měděnka')
    for i in range(9):
        q.block(-5.6+1.4*i,10.8,31.7,.24,.24,.9,'Litina')
    f = Plot(q,0.,-.6)
    polygon(f,[(-5.,19.4),(5.,19.4),(5.,20.),(0.,23.4),(-5.,20.)],-.1,.9,zed)
    for s in (-1,1):
        f.tube((s*5.3,-.1,20.),(0.,-.1,23.7),.26,trim,n=4)
        socha(q,s*9.,5.2,25.8,3.6)
        socha(f,s*10.2,.4,19.6,3.2)
    socha(f,0.,.2,23.6,3.6,arm=1)


p = city_parts()
divadlo(p)
p.draw('Velké divadlo',0,0,0)


group('17  •  Náměstí a šachovnice ulic')


def sever_u(v):
    """Where the north side of the square crosses the line v."""
    x, d = severni(0.)
    u, w = mapa(x,d)
    return u-(v-w)*sin(osa_s-osa)/cos(osa_s-osa)


okruh = krivka([(-34.,21.4),(-14.,18.2),(-8.,16.9),(-2.,15.9),(6.,15.6),(14.,15.6),(34.,16.6)])   # the ring, metres west at each u
vychodni = krivka([(-40.,-43.2),(0.,-43.2),(40.,-43.2)])                                             # the street along the eastern park
strouha = krivka([(-40.,-48.),(-22.,-47.7),(-12.,-47.),(-2.,-47.3),(8.,-48.),(18.,-47.4),(40.,-47.6)])   # the mill race


def pruh(p, line, u0, u1, lo, hi, z, m, step=1.):
    """A strip of ground along v = line(u), from lo to hi metres beside it."""
    n = max(1,round((u1-u0)/step))
    us = [u0+(u1-u0)*i/n for i in range(n+1)]
    for a,b in zip(us,us[1:]):
        p.face([(*mesto(u,line(u)+e),z) for u,e in ((a,lo),(b,lo),(b,hi),(a,hi))],m)


def obrubnik(p, line, u0, u1, at, w, z0, z1, m='Žula', step=1.):
    """A kerb or quay along v = line(u) whose near side, at metres beside the line, shows from z0 to z1."""
    n = max(1,round((u1-u0)/step))
    for i in range(n):
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        (x,d), (e,f) = mesto(a,line(a)+at), mesto(b,line(b)+at)
        (g,h), (k,l) = mesto(b,line(b)+at+w), mesto(a,line(a)+at+w)
        p.face([(x,d,z1),(e,f,z1),(g,h,z1),(k,l,z1)],m)
        near, far = [(x,d,z0),(e,f,z0),(e,f,z1),(x,d,z1)], [(g,h,z0),(k,l,z0),(k,l,z1),(g,h,z1)]
        p.face(near if w > 0 else near[::-1],m)
        p.face(far if w > 0 else far[::-1],m)


def hrana(p, a, b, z0, z1, m='Žula'):
    """The upright face of a step from a to b, both (u, v), seen with a on the left."""
    p.face([(*mesto(*a),z0),(*mesto(*b),z0),(*mesto(*b),z1),(*mesto(*a),z1)],m)


# Ground: setts everywhere, flags on the square, asphalt on the ring and along the eastern park.
p = city_parts()
for i in range(38):
    for j in range(49):
        x, d = -38.+2.*i, -72.+2.*j
        u, v = mapa(x+1.,d+1.)
        if abs(v-strouha(u)) > 2.4:
            p.face([(a,b,min(0.,ground(a,b)-.04)) for a,b in ((x,d),(x+2.,d),(x+2.,d+2.),(x,d+2.))],'Kočičí hlavy')
for line,half in ((okruh,1.5),(vychodni,.8)):
    pruh(p,line,-32.,32.,-half,half,-.012,'Vozovka')
    for e in (-half-.8,half):
        pruh(p,line,-32.,32.,e,e+.8,.03,'Chodník')
    obrubnik(p,line,-32.,32.,half,.1,-.02,.036)
pruh(p,okruh,-32.,32.,-.56,.56,0.,'Dlažba')
p.draw('Road bed',0,0,0)
p = city_parts()
us, vs = [-10.5], [-17.]
while us[-1] < 13.:
    us += [us[-1]+.14,us[-1]+2.1]
while vs[-1] < 7.6:
    vs += [vs[-1]+.14,vs[-1]+2.1]
for i,(a,b) in enumerate(zip(us,us[1:])):
    for j,(c,e) in enumerate(zip(vs,vs[1:])):
        lo, hi = max(sever_u(c)+.2,0.), max(sever_u(e)+.2,0.)
        if a > max(lo,hi):
            continue
        p.face([(*mesto(u,min(v,8.)),.03) for u,v in ((a,c),(max(a,min(b,lo)),c),(max(a,min(b,hi)),e),(a,e))],'Pás' if i%2 == 0 or j%2 == 0 else 'Dlažba')
hrana(p,(us[0],-17.),(sever_u(-17.)+.2,-17.),-.05,.03)
hrana(p,(us[0],8.),(us[0],-17.),-.05,.03)
p.draw('Plain',0,0,0)

p = city_parts()
rada(p,12,*mesto(-7.7,8.),osa,5.8,floors=(2,),w=(2.4,2.9),l=(2.3,2.6),konce=3,kinds=('sedlo','valba','sedlo'),dormers=(2,1))   # low, so that the theatre shows
rada(p,16,*mesto(-10.5,8.),osa,2.7,floors=(3,),konce=2)
p.draw('Západní strana • jih',0,0,0)
blok('Západní strana • sever',21,*mesto(.1,8.),osa,7.4,5.,floors=(3,3,2),plan={1:dict(wall='Sgrafito',druh='voluta',trim='Kámen světlý',floors=3)})
blok('Pražská • A1',31,*mesto(-10.5,-24.6),osa,8.6,7.6)
blok('Pražská • A2',41,*mesto(.1,-24.6),osa,7.8,7.6)
blok('Pražská • A3',51,*mesto(9.3,-24.6),osa,7.8,7.6,celo=1)
blok('Pražská • A4',56,*mesto(18.5,-24.6),osa,7.8,7.6,celo=1)
blok('Pražská • B1',61,*mesto(-10.5,-33.6),osa,8.6,7.6)
blok('Pražská • B2',71,*mesto(.1,-33.6),osa,7.8,7.6)
blok('Pražská • B3',81,*mesto(9.3,-33.6),osa,7.8,7.6,celo=1)
blok('Pražská • B4',86,*mesto(18.5,-33.6),osa,7.8,7.6,celo=1)
blok('Pražská • C1',91,*mesto(-10.5,-41.6),osa,8.6,6.6,sever_=False,plan={1:dict(wall='Sgrafito',druh='stupně',trim='Kámen světlý',floors=3)})
blok('Pražská • C2',101,*mesto(.1,-41.6),osa,7.8,6.6,jih=False,zapad=False,plan={2:dict(wall='Sgrafito',druh='voluta',trim='Kámen světlý',floors=3)})
blok('Pražská • C3',111,*mesto(9.3,-41.6),osa,7.8,6.6)
blok('Pražská • C4',116,*mesto(18.5,-41.6),osa,7.8,6.6,celo=1)
blok('Zbrojnická • 1',121,*mesto(-20.6,-33.6),osa,8.6,7.6,celo=1)
blok('Zbrojnická • 2',131,*mesto(-20.6,-41.6),osa,8.6,6.6)
blok('Jižní strana • 1',141,*mesto(-16.6,-16.),osa,6.1,11.4,celo=1)
blok('Jižní strana • 2',151,*mesto(-16.6,-3.2),osa,6.1,11.2,celo=1)
blok('Severní bloky • 1',161,*severni(-19.,0.),osa_s,7.6,12.4)
blok('Severní bloky • 2',171,*severni(-5.4,0.),osa_s,7.6,12.3,jih=False)
blok('Severní bloky • 3',181,*severni(-19.,8.8),osa_s,7.6,12.4,celo=1)
blok('Severní bloky • 4',191,*severni(-5.4,8.8),osa_s,7.6,12.3,celo=1)
p = city_parts()
rada(p,201,*mesto(8.9,10.2),osa,7.6,celo=1,zada=0,floors=(2,3))
rada(p,211,*mesto(17.6,11.6),osa,9.,celo=1,zada=0,floors=(2,3))
rada(p,221,*mesto(-16.6,11.4),osa,5.,celo=1,zada=0,konce=2,floors=(2,3))
p.draw('Sady • řada domů',0,0,0)


def rada_okruh(p, seed, u0, u1, e, **look):
    """Houses along the outer side of the ring, e metres from its middle."""
    a, b = mesto(u0,okruh(u0)+e), mesto(u1,okruh(u1)+e)
    rada(p,seed,*a,atan2(b[1]-a[1],b[0]-a[0]),hypot(b[0]-a[0],b[1]-a[1]),**look)


p = city_parts()
okoli = dict(size=.62,celo=1,floors=(4,4,3),w=(2.6,3.6),l=(3.2,3.6),kinds=('sedlo','mansarda','mansarda','valba','štít'))
for seed,u0,u1 in ((231,-29.,-21.4),(241,-20.4,-13.2),(251,-12.2,-4.4),(261,4.6,9.4),(271,10.2,18.),(281,19.,28.)):
    rada_okruh(p,seed,u0,u1,2.7,**okoli)
p.draw('Klatovská třída a sady Pětatřicátníků',0,0,0)


def masne_kramy(p):
    """The old meat market: a long basilica whose stepped gable stands on Pražská. Metres of the scene, u away from the street."""
    q = Plot(p,*mesto(.12,-39.2),-.03,osa)
    long, wall, roof = 5.2, 'Omítka krémová', 'Taška tmavá'
    q.block(long/2,1.5,.4,long,3.,1.7,wall)
    q.block(long/2,1.5,1.3,long,1.3,1.7,wall)
    svah(q,-.05,long+.05,(-.12,1.18),(.86,1.62),roof)
    svah(q,-.05,long+.05,(3.12,1.18),(2.14,1.62),roof)
    hranol(q,0.,long,[(.85,2.1),(2.15,2.1),(1.5,2.95)],wall)
    svah(q,-.05,long+.05,(.74,2.),(1.5,2.98),roof)
    svah(q,-.05,long+.05,(2.26,2.),(1.5,2.98),roof)
    for i in range(9):
        u = .36+.56*i
        okno(q,u,.42,.24,.42,'Štuk',2,0,'honey' if i%3 else 'cool')
        okno(Plot(q,0.,.85),u,1.74,.24,.2,'Štuk',1,0,'cool')
    g = Plot(q,0.,3.,0.,-pi/2)
    line = [(3.05,-.1),(3.05,1.3),(2.6,1.3),(2.6,1.75),(2.3,1.75),(2.3,2.3),(2.02,2.3),(2.02,2.72),(1.74,2.72),(1.74,3.2),(1.5,3.35)]
    polygon(g,line+[(3.-u,z) for u,z in line[-2::-1]],-.06,.14,wall)
    for z,us in ((.2,(.6,2.4)),(1.35,(1.1,1.9)),(2.3,(1.5,))):
        for u in us:
            okno(Plot(g,0.,-.06),u,z,.24,.42,'Štuk',2,1)


def vodarna(p):
    """The old water tower: four bare storeys under a steep tent roof."""
    q = Plot(p,*mesto(-2.75,-37.6),-.03,osa)
    wall, half = 'Kámen světlý', .62
    outline = [(-half,-half),(half,-half),(half,half),(-half,half)]
    q.block(0.,0.,1.75,2*half,2*half,3.7,wall)
    for z in (1.05,1.95,2.85):
        pas(q,outline,z,.05,.05)
    pas(q,outline,3.5,.09,.1)
    for f,_ in steny(q,outline):
        for z in (.3,1.3,2.2,3.05):
            okno(f,half,z,.24,.36,'Štuk',2,0,'reveal' if z > 1. else 'Dřevo')
        for i in range(7):
            for u in (.05,2*half-.05):
                f.block(u,-.02,.25+.5*i,.17 if i%2 else .1,.05,.22,'Kámen tmavý')
    frieze(q,0.,0.,[(3.58,1.5,1.5),(3.64,1.5,1.5),(4.95,.16,.16)],'Taška stará')
    koule(q,0.,0.,5.02,.07)
    q.vertical(0.,0.,5.,5.3,.014,'Zlato',n=4)
    vikyr(Plot(q,-half,-.75),half,.1,3.72,1.9,wall,'Taška stará','Štuk',.34,.24)


p = city_parts()
masne_kramy(p)
p.draw('Masné krámy',0,0,0)
p = city_parts()
vodarna(p)
p.draw('Vodárenská věž',0,0,0)


group('18  •  Sady a Mlýnská strouha')
zelen, cesty, kraje = city_parts(), city_parts(), city_parts()


def travnik(corners, n=3):
    """A lawn between four corners (u, v), anticlockwise, with a stone edge."""
    pts = [mesto(*c) for c in corners]
    def at(i, j):
        s, t = i/n, j/n
        return tuple((1-s)*(1-t)*pts[0][k]+s*(1-t)*pts[1][k]+s*t*pts[2][k]+(1-s)*t*pts[3][k] for k in (0,1))
    for i in range(n):
        for j in range(n):
            zelen.face([(*q,.05) for q in (at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1))],'Tráva')
    rim = odsad(pts,.07)
    for a,b,c,e in zip(pts,pts[1:]+pts[:1],rim[1:]+rim[:1],rim):
        kraje.face([(*e,-.03),(*c,-.03),(*c,.07),(*e,.07)],'Žula')
        kraje.face([(*e,.07),(*c,.07),(*b,.07),(*a,.07)],'Žula')


# The belt south of the old town, the edge along the ring, and the eastern park on both sides of the mill race.
pruh(cesty,krivka([(-28.,0.),(-17.,0.)]),-28.,-17.1,-16.4,14.9,.0,'Mlat',11.)
pruh(cesty,krivka([(-28.,0.),(-21.,0.)]),-28.,-21.,-25.4,-16.4,.0,'Mlat',7.)
pruh(cesty,krivka([(-28.,0.),(-21.,0.)]),-28.,-21.,-41.6,-25.4,.0,'Mlat',7.)
for j in range(4):
    travnik(((-26.,-41.2+4.1*j),(-21.3,-41.2+4.1*j),(-21.3,-37.7+4.1*j),(-26.,-37.7+4.1*j)))
for j in range(8):
    v = -25.+4.95*j
    if j > 1:
        travnik(((-20.4,v),(-17.6,v),(-17.6,v+4.2),(-20.4,v+4.2)))
    travnik(((-24.6,v+1.4),(-21.3,v+.6),(-21.3,v+4.6),(-24.6,v+5.4)))
travnik(((-20.8,-24.8),(-19.6,-24.8),(-19.6,-16.6),(-20.8,-16.6)))
for u0,u1 in ((-15.,-9.4),(8.2,14.6),(15.4,22.),(22.8,29.)):
    travnik(((u0,okruh(u0)-4.),(u1,okruh(u1)-4.),(u1,okruh(u1)-2.6),(u0,okruh(u0)-2.6)))
pruh(cesty,vychodni,-32.,32.,-2.9,-1.6,.0,'Mlat')
for i in range(12):
    u0, u1 = -30.+5.*i, -25.6+5.*i
    travnik(((u0,strouha(u0)+.95),(u1,strouha(u1)+.95),(u1,-45.6),(u0,-45.6)),2)
    travnik(((u0+.8,strouha(u0+.8)-5.4),(u1+.8,strouha(u1+.8)-5.4),(u1+.8,strouha(u1+.8)-1.8),(u0+.8,strouha(u0+.8)-1.8)))
pruh(cesty,strouha,-32.,32.,-6.4,-.7,-.01,'Mlat')
pruh(cesty,strouha,-32.,32.,.7,2.6,-.01,'Mlat')
zelen.draw('Field',0,0,0)
cesty.draw('Gravel',0,0,0)
voda = city_parts()
pruh(voda,strouha,-34.,34.,-.62,.62,-.2,'Fjord',.8)
voda.draw('Mlýnská strouha',0,0,0)
for at,w in ((-.6,-.16),(.6,.16)):
    obrubnik(kraje,strouha,-34.,34.,at,w,-.3,.07,'Kámen tmavý',.8)


def most(p, u, w=.5):
    """An arched footbridge over the mill race with a white railing."""
    c = strouha(u)
    q = Plot(p,*mesto(u,c),0.,osa)
    line = [(-1.15+.23*i,.02+.3*sin(pi*i/10)) for i in range(11)]
    for (a,z),(b,y) in zip(line,line[1:]):
        q.face([(-w/2,a,z),(w/2,a,z),(w/2,b,y),(-w/2,b,y)],'Dřevo')
        for s in (-1,1):
            q.block(s*w/2,(a+b)/2,(z+y)/2,.05,.24,.1,'Štuk')
            q.tube((s*w/2,a,z+.24),(s*w/2,b,y+.24),.014,'Štuk',n=4)
            q.vertical(s*w/2,a,z,z+.24,.011,'Štuk',n=4)


for u in (-17.,-5.6,6.,15.):
    most(kraje,u)
kraje.draw('Sady • obruby a lávky',0,0,0)


group('19  •  Vlajky')


def vlajka(label, x, d, z, w, rot=0.):
    """The Czech flag on the breeze: white over red with a blue wedge at the hoist."""
    cols, rows, b = 14, 8, city_parts()
    pts = []
    for i in range(cols+1):
        for j in range(rows+1):
            u, v = i/cols, j/rows
            curl = sin(u*8.3+.7*v)+.26*sin(u*15.1-v*1.3)
            pts.append((w*(.94+.024*curl)*u,.12*w*u*curl,-w*(v*2/3+u*(.1+.07*curl))))
    for i in range(cols):
        for j in range(rows):
            t, u, v = i*(rows+1)+j, (i+.5)/cols, (j+.5)/rows
            m = '2c4f8f' if u < .5*(1-abs(2*v-1)) else 'f4f1ea' if v < .5 else 'c8322f'
            b.add([pts[k] for k in (t,t+1,t+rows+2,t+rows+1)],[(0,1,2,3)],m)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


p = city_parts()
for k,t in enumerate((-3.1,2.7)):
    x, d = severni(t,-1.5)
    p.vertical(x,d,.0,3.5,.024,'Štuk',.012,6)
    koule(p,x,d,3.53,.035)
    vlajka(f'Vlajka {k}',x,d,3.44,.74,-.2)
p.draw('Vlajkové žerdi',0,0,0)


group('20  •  Kašny, morový sloup a trh')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .014
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value, shader.inputs['Metallic'].default_value = .2, .3
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b5f68'), color('7aa9a6')
surface('Černá žula','4a4744',.35,texture=('35322f',(3.,3.,3.),.004))
sochy = (   # gilded silhouettes (u, z) of the camel, the angel's wing and the greyhound
    [(-.5,0.),(-.38,0.),(-.36,.62),(.12,.62),(.14,0.),(.26,0.),(.27,.7),(.42,.86),(.44,1.28),(.68,1.34),(.68,1.44),(.36,1.5),(.27,1.36),(.24,1.02),
     (.12,.98),(.05,1.16),(-.07,1.16),(-.14,.98),(-.24,1.16),(-.36,1.16),(-.48,.94)],
    [(-.12,0.),(.12,0.),(.1,.5),(.3,.84),(.46,1.3),(.5,1.86),(.36,1.62),(.3,1.74),(.2,1.42),(.12,1.52),(.02,1.12),(-.1,.9),(-.42,.98),(-.46,.88),(-.14,.72)],
    [(-.46,0.),(-.36,0.),(-.28,.56),(.02,.74),(.2,.62),(.26,0.),(.36,0.),(.36,.72),(.46,1.06),(.72,1.12),(.72,1.2),(.44,1.32),(.3,1.24),(.2,.98),(-.2,.98),
     (-.4,.8),(-.62,1.18),(-.68,1.12),(-.5,.7)])


def kasna(p, voda, u, v, turn, kind):
    """A shallow basin of black granite with a gilded spout."""
    q = Plot(p,*mesto(u,v),.03,osa+turn)
    w = Plot(voda,*mesto(u,v),.03,osa+turn)
    for a,b,c,e in ((0.,-.62,2.1,.12),(0.,.62,2.1,.12),(-.99,0.,.12,1.12),(.99,0.,.12,1.12)):
        q.block(a,b,.1,c,e,.2,'Černá žula')
    w.face([(-.93,-.56,.15),(.93,-.56,.15),(.93,.56,.15),(-.93,.56,.15)],'Fjord')
    q.block(-.3,0.,.16,.9,.3,.24,'Černá žula')
    f = Plot(q,-.3,0.,.27,0.,.86)
    polygon(f,sochy[kind],-.05,.1,'Zlato')
    a, z = {0:(.68,1.39),1:(-.44,.93),2:(.72,1.16)}[kind]
    s = 1 if a > 0 else -1
    arc = [(a+s*.42*t,0.,z-1.4*t*t) for t in (0.,.25,.5,.75,.9)]
    for m,n in zip(arc,arc[1:]):
        f.tube(m,n,.022,'Foam',n=4)


p, hladina = city_parts(), city_parts()
kasna(p,hladina,-7.4,-8.6,.5,0)
kasna(p,hladina,-6.9,4.6,-.4,1)
kasna(p,hladina,6.,-9.,.9,2)
p.draw('Zlaté kašny',0,0,0)
hladina.draw('Zlaté kašny • hladina',0,0,0)


def sloup(p, u, v, k=1.):
    """The plague column: steps, a plinth with saints, and the gilded Madonna on top."""
    q = Plot(p,*mesto(u,v),.03,osa+.2,k)
    m = 'Kámen světlý'
    for i in range(3):
        lathe(q,0.,0.,[(.07*i,.86-.14*i),(.07*i+.07,.86-.14*i)],'Žula',8,pi/8)
    frieze(q,0.,0.,[(.2,.5,.5),(.26,.44,.44),(.74,.42,.42),(.8,.56,.56),(.86,.56,.56)],m)
    for k in range(8):
        a = k*pi/4+pi/8
        q.block(.56*cos(a),.56*sin(a),.32,.18,.18,.26,m)
        socha(q,.56*cos(a),.56*sin(a),.45,.5,m)
    lathe(q,0.,0.,[(.86,.17),(.94,.125),(2.46,.095),(2.5,.17),(2.6,.19),(2.64,.11)],m,10)
    socha(q,0.,0.,2.64,.62,'Zlato')
    archivolt(q,0.,.03,3.18,.13,.13,.018,.02,'Zlato',steps=12,start=0,stop=2*pi)


p = city_parts()
sloup(p,7.,4.6,1.05)
p.draw('Morový sloup',0,0,0)


def stanek(p, u, v, turn, tone, hut=False):
    """A market stall under a striped awning, or a wooden hut."""
    q = Plot(p,*mesto(u,v),.03,osa+turn,1.12)
    if hut:
        q.block(0.,0.,.17,.56,.34,.34,'Dřevo')
        q.face([(-.22,-.176,.16),(.22,-.176,.16),(.22,-.176,.32),(-.22,-.176,.32)],'honey')
        for s in (-1,1):
            line = [(-.34,s*.27,.31),(.34,s*.27,.31),(.34,0.,.5),(-.34,0.,.5)]
            q.face(line if s < 0 else line[::-1],tone)
        return
    q.block(0.,0.,.09,.5,.24,.18,'Dřevo')
    for i in range(6):
        q.block(-.2+.08*i,-.04+.03*(i%2),.2,.075,.13,.05,trh.choice(('c8402f','e0a53a','6d8f3f','d98a45','8a3f62','e9d9a4','4f7a3d','d65f4a')))
    for s in (-1,1):
        q.vertical(s*.27,-.18,0.,.4,.011,'Litina',n=4)
        q.vertical(s*.27,.18,0.,.5,.011,'Litina',n=4)
    for i in range(5):
        a, b, m = -.3+.12*i, -.18+.12*i, tone if i%2 == 0 else 'Plátno'
        q.face([(a,-.27,.38),(b,-.27,.38),(b,.21,.53),(a,.21,.53)],m)
        q.face([(a,-.27,.32),(b,-.27,.32),(b,-.27,.38),(a,-.27,.38)],m)


trh = Random(1995)
tones = ('c0392b','2f7a4c','d79a2b','376a96','c0392b','4e8a45','b5452e','cf7430')
p, stanky = city_parts(), []
for row,(v,lo,hi) in enumerate(((5.2,-4.4,-2.2),(2.7,-8.6,-2.),(.4,-8.6,-2.),(-1.9,-8.6,-2.),(-4.4,-8.6,-2.))):
    u = lo
    while u < hi+.1:
        stanek(p,u,v+trh.uniform(-.06,.06),trh.uniform(-.05,.05),trh.choice(tones),(row+round(u*3))%7 == 0)
        stanky.append((u,v))
        u += trh.uniform(.92,1.06)
p.draw('Trh na náměstí',0,0,0)


group('21  •  Tramvaje a auta')
kolej = -.95   # the tram street, metres north of the middle of the square
p = city_parts()
for v0,v1,z in ((-42.4,-17.,-.022),(-17.,8.,.04),(8.,13.3,-.022),(13.3,15.4,.044)):
    for t in (-.24,.24):
        for s in (-.08,.08):
            u = kolej+t+s
            p.face([(*mesto(a,b),z) for a,b in ((u-.017,v0),(u+.017,v0),(u+.017,v1),(u-.017,v1))],'Litina')
    if z != .04:
        w = .46 if z < 0. else 1.
        p.face([(*mesto(a,b),z-.006) for a,b in ((kolej-w,v0),(kolej+w,v0),(kolej+w,v1),(kolej-w,v1))],'Dlažba')
        if z > 0.:
            hrana(p,(kolej-w,v0),(kolej+w,v0),-.05,z-.006)
for t in (-.28,.28):
    for s in (-.08,.08):
        pruh(p,okruh,-32.,32.,t+s-.017,t+s+.017,.012,'Litina')
for i in range(12):   # the contact wires and their spans
    v0, v1 = -42.4+4.7*i, -37.7+4.7*i
    for t in (-.24,.24):
        p.tube((*mesto(kolej+t,v0),.98),(*mesto(kolej+t,v1),.98),.007,'Litina',n=3)
p.draw('Tramvajová trať',0,0,0)


def tramvaj(p, x, d, z, turn, parts=3, seg=1.32, low='efb81f', high='f7f3e8'):
    """A low-floor tram in the town's yellow and white."""
    long = parts*seg
    for i in range(parts):
        q = Plot(p,x,d,z,turn)
        a, b, w = -long/2+i*seg+.02, -long/2+(i+1)*seg-.02, .17
        n0, n1 = .13*(i == 0), .13*(i == parts-1)
        for z0,z1,out,m,cut in ((.03,.08,.92,'Litina',.2),(.08,.21,1.,low,.25),(.21,.36,.98,'smoke' if i == 1 else 'cool',.8),(.36,.42,1.,low,1.),(.42,.47,.86,high,1.2)):
            rings(q,[[(a+n0*cut,-w*out,y),(b-n1*cut,-w*out,y),(b-n1*cut,w*out,y),(a+n0*cut,w*out,y)] for y in (z0,z1)],m)
        for t in (.16,.5,.84):
            for s in (-1,1):
                q.block(a+(b-a)*t,s*w,.29,.07,.014,.17,low)
        q.block((a+b)/2,0.,.5,.5*seg,.2,.06,'Omítka šedá')
        if i < parts-1:
            q.block(b+.02,0.,.24,.06,.28,.34,'Litina')
        if i == parts//2:
            q.tube((-.1,0.,.5),(.12,0.,.72),.011,'Litina',n=4)
            q.tube((.12,0.,.72),(-.04,0.,.94),.011,'Litina',n=4)
            q.block(-.04,0.,.95,.03,.3,.014,'Litina')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*(long/2-.03),t*.1,.14,.02,.05,.04,'Světlo')


p = city_parts()
tramvaj(p,*mesto(kolej+.24,-8.2),.03,osa+pi/2)
tramvaj(p,*mesto(kolej+.24,-22.4),-.03,osa+pi/2)
for u,e in ((-15.,.28),(-3.6,-.28),(12.5,.28),(22.,-.28)):
    x, d = mesto(u,okruh(u)+e)
    a, b = mesto(u-.5,okruh(u-.5)), mesto(u+.5,okruh(u+.5))
    tramvaj(p,x,d,.0,atan2(b[1]-a[1],b[0]-a[0]))
p.draw('Tramvaje',0,0,0)
auta = Random(301)
for k,(u,line,e,turn) in enumerate(((-19.6,okruh,-1.05,0.),(-9.,okruh,1.05,pi),(-6.6,okruh,-1.05,0.),(4.2,okruh,1.05,pi),(8.6,okruh,-1.05,0.),(17.2,okruh,1.05,pi),
                                    (-15.4,vychodni,-.42,0.),(-6.,vychodni,.42,pi),(1.4,vychodni,-.42,0.),(8.6,vychodni,.42,pi),(12.6,vychodni,-.42,0.))):
    civic.saloon(f'Auto {k}',*mesto(u,line(u)+e),tyre_offset(.62)-.012,.62,osa+turn,auta.choice(('b5332a','e8e6e0','3b5a78','6f757a','2f3a40','c9a24a','8a9aa3')))


group('22  •  Město a obzor')


def mimo(x, d):
    u, v = mapa(x,d)
    return v > okruh(u)+6.8 or abs(x) > 34.


town.reserve(*mesto(.15,22.),7.2,8.6,osa)
town.river([(50.,20.),(31.,32.),(21.,45.),(15.,60.),(12.6,80.),(17.,112.)],2.8)


def ctvrt(x, d):
    u = town.lens.see(x,d,0.)[0]
    if (5*int(x/6.+50)+3*int(d/7.))%13 == 0:
        return 'park'
    if d < 38.:
        return 'quarter'
    if u < -6.4 and 46. < d < 92.:
        return 'industry'
    if -.4 < u < 1.8 and 62. < d < 100.:
        return 'estate'
    if u > 5.6 and d > 46.:
        return ('field','copse','field','villas','copse')[int(d/6.+x/9.)%5]
    return 'quarter' if u < 4. and d < 70. else 'villas'


def tovarna(u, top, parts, turn=.2, **look):
    """A works building at its place in the frame."""
    x, d = town.spot(u,top)
    town.put(parts,x,d,turn,scale=town.size(d),**look)


tovarna(-17.6,.437,bd.hall(12.,9.,2.4,naves=4,wall='d8c3a4',roof='8a8f93'),.16,name='Strojírny • velké haly',flood=.3)
tovarna(-9.4,.432,bd.hall(11.,8.,2.2,naves=5,wall='c9a98c',roof='7d8489'),.24,name='Strojírny • montovna',flood=.3)
tovarna(-14.,.428,bd.tower(5.2,1.1,wall='brick',head='tent',cap='slate',top=1.4,sides=8,clock=False),0.,name='Strojírny • vodárenská věž',flood=.3)
for i,(u,top,h,steam) in enumerate(((-20.4,.43,6.4,3.4),(-16.2,.426,8.,4.),(-12.2,.422,6.,0.),(-8.75,.426,5.8,0.),(-7.9,.428,5.2,0.))):
    x, d = town.spot(u,top)
    town.put(bd.chimney(h,steam=steam,bands='c2503a' if i < 2 else None,tone='c9bdb0' if i < 2 else 'a5694f'),x,d,name=f'Strojírny • komín {i+1}',scale=town.size(d))
tovarna(11.4,.428,bd.church(5.6,1,wall='white',roof='redtile',cap='slate',head='needle'),-.2,name='Kostel v Radčicích',flood=.4)
town.fill(ctvrt,where=mimo,roofs=('a65a41','8c4c3a','b87355','74504a','8f6a58'),floors=None,lamps=6,leafy=1.2,slabs=(6,8,8,12))
town.stats()

sylvan = bd.hills('Sylván a Vinice',[(-40,.2),(-26,.3),(-14,.2),(-4,.2),(1,.3),(4,.8),(7,1.7),(9.6,2.2),(12,1.9),(15,1.6),(18,2.),(22,2.4),(27,1.8),(40,1.2)],d=122.,
                  foot=skyline+.003,haze=.24,seed=3,detail=.6)
bd.hills('Plzeňská pahorkatina',[(-40,1.4),(-28,1.7),(-21,1.2),(-15,1.5),(-9,.8),(-4,.9),(0,.7),(5,1.1),(12,1.7),(18,1.6),(24,2.2),(40,1.8)],d=142.,foot=skyline,
         haze=.38,seed=9,detail=.6)
bd.hills('Radečské lesy',[(-40,2.),(-30,2.3),(-22,1.8),(-14,2.),(-7,1.3),(0,1.2),(6,1.6),(14,2.1),(22,2.6),(40,2.2)],d=158.,foot=skyline,haze=.52,seed=12,detail=.55)
bd.hills('Český les',[(-40,2.5),(-24,2.7),(-16,2.3),(-9,2.),(-5,2.2),(-3.4,2.5),(-1,1.8),(5,1.8),(12,2.4),(20,3.1),(40,2.8)],d=180.,foot=skyline,haze=.68,sky=.2,seed=17,
         detail=.5)
bd.put(bd.tower(2.1,.42,wall='white',head='tent',top=1.4,clock=False),'Sylván • rozhledna',*sylvan.crest(9.6),haze=.26,paint=True)
sidliste = Random(1978)
for u,t,n in ((13.6,.5,4),(16.4,.62,3),(19.6,.45,4),(22.6,.6,3)):
    for k in range(n):
        h = sidliste.choice((.5,.62,.62,.9))
        x, d, z = sylvan.slope(u+.62*k,t+sidliste.uniform(-.05,.05))
        size = 1/town.lens.scale(d,z)
        bd.put(bd.skyscraper(h*size,(.34 if h > .8 else .56)*size,.24*size,style='slab',tone=sidliste.choice(('ece6da','e3d9cb','d9dfe0','efe3cf')),pitch=.1*size,
                             storey=.09*size),f'Vinice {u} {k}',x,d,z-.05,sidliste.choice((.12,.2,-.1)),haze=.27,paint=True)


group('23  •  Františkánský klášter')


def frantiskani(p):
    """The Franciscan church in real metres: a nave with a steep roof, a long choir and one slim tower."""
    q = Plot(p,*mesto(-18.4,-20.6),0.,osa,.125)
    zed, kryt = 'Omítka bílá', 'Taška stará'
    chor, lod = [(-4.6,-8.),(-4.6,-22.),(-2.,-25.6),(2.,-25.6),(4.6,-22.),(4.6,-8.)], [(-7.,16.),(-7.,-9.),(7.,-9.),(7.,16.)]
    for body,h in ((chor,15.),(lod,15.)):
        rings(q,[[(u,v,z) for u,v in body] for z in (-3.,h)],zed)
        pas(q,body,h-.8,.5,.45)
    for k,(f,w) in enumerate(steny(q,chor)):
        if k < 5:
            for u in ((3.,8.,13.) if k in (0,4) else (w/2,)):
                gotika(f,u if k < 4 else w-u,4.4,1.8,8.4,2)
                operak(f,u+2.5 if k in (0,4) else 0.,.9,[(6.,1.8),(11.4,1.)],zed)
    f, _ = next(steny(q,lod))
    for u in (3.,9.,15.,21.):
        gotika(f,u,4.4,2.,7.8,2)
        operak(f,u+3.,1.,[(6.,1.8),(11.4,1.)],zed)
    low = [(u,v,14.9) for u,v in odsad(chor,.6)]
    a, b = (0.,-20.6,24.), (0.,-8.,24.)
    q.face([low[0],low[1],a,b],kryt)
    q.face([low[4],low[5],b,a],kryt)
    for i in (1,2,3):
        q.face([low[i],low[i+1],a],kryt)
    along = Plot(q,0.,0.,0.,pi/2)
    hranol(along,-9.,16.,[(-7.,15.),(7.,15.),(0.,27.6)],zed)
    for s in (-1,1):
        svah(along,-9.5,16.4,(s*7.7,13.9),(0.,27.7),kryt,.3)
    t = Plot(q,7.4,-10.8)
    frieze(t,0.,0.,[(-3.,5.,5.),(27.,5.,5.)],zed)
    for z in (9.,18.,26.4):
        pas(t,[(-2.5,-2.5),(2.5,-2.5),(2.5,2.5),(-2.5,2.5)],z,.5,.36)
    for turn in (0.,-pi/2):
        g = Plot(t,2.5*sin(turn),-2.5*cos(turn),0.,turn)
        gotika(g,0.,20.,1.6,4.6,2,.4,.3,glass='reveal')
    lathe(t,0.,0.,[(27.,3.4),(28.2,3.1),(30.,2.5),(32.4,1.9),(33.6,1.),(36.4,.9),(37.2,1.4),(39.,.6),(43.,.08)],'Měděnka',8,pi/8)
    koule(t,0.,0.,43.2,.4)


p = city_parts()
frantiskani(p)
for at,turn,w,l in (((-16.,-24.4),0.,6.,2.6),((-12.6,-24.4),pi/2,8.6,2.6),((-12.6,-18.),pi,6.,2.6)):
    dum(p,*mesto(*at),osa+turn,w,l,2,'Omítka krémová','Taška stará',size=.7,celo=1,dormers=(2,1))
p.draw('Františkánský klášter',0,0,0)
zahrady.append((Plot(city_parts(),*mesto(-16.4,-22.4),0.,osa),0.,2.,0.,2.4,777))


group('24  •  Lípy a zahrady')
crowns = Batch([foliage('Listy '+h,h) for h in ('476f33','5f8d3c','7aa545','96b852','b2c466','43692f','c9b258','8fa54a')])
twigs, wood = city_parts(), Random(1482)
lipa, javor, kastan = (1,2,2,3), (2,3,3,4), (0,1,1,2)


def strom(x, d, z, h, r=.42, tones=lipa, n=440, trunk=.24):
    """A round broadleaf tree: lobes of overlapping leaves close round a dark core. r is the share of the height."""
    r *= h
    span = TreeSpan(x,d,z,crowns)
    twigs.vertical(x,d,z-.05,z+.56*h,.028*h+.008,'Bark',.018*h,5)
    middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, wood.uniform(0,pi)
    lobes = [(0.,0.,-.1,.72),(wood.uniform(-.2,.2),wood.uniform(-.2,.2),.5,.5)]
    for j in range(6):
        a, o = first+j*pi/3+wood.uniform(-.3,.3), wood.uniform(.42,.62)
        lobes.append((o*cos(a),o*sin(a),wood.uniform(-.42,.24),wood.uniform(.38,.58)))
    total = sum(q*q for *_,q in lobes)
    for a,b,c,q in lobes:
        m, spin = max(8,round(n*q*q/total)), wood.uniform(0,2*pi)
        for j in range(m):
            s = 1-1.7*(j+.5)/m
            e, t = sqrt(1-s*s), spin+2.39996*j
            o, f = Vector((e*cos(t),e*sin(t),s)), q*wood.uniform(.86,1.1)
            at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c+o.z*f)*tall))
            side = Vector((-sin(t),cos(t),0))
            along = side.lerp(o.cross(side),wood.random())
            along = (along+o*wood.uniform(-.34,.34)).normalized()
            wide = (o.cross(along)+o*wood.uniform(-.3,.3)).normalized()
            l = r*wood.uniform(.1,.165)*(260/n)**.42
            crowns.face([xyz(*(at+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],0 if s < -.2 and wood.random() < .6 else wood.choice(tones))
    core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c) for j in range(6)] for c,q in ((-.8,.36),(-.15,.74),(.6,.42))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            crowns.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
    crowns.face([xyz(*w) for w in core[2]],5)
    span.finish()


def listi():
    global twigs
    twigs.draw('Crown clusters • větve',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


druhy = lipa, javor, kastan
zelen = city_parts()
for k,(at,u0,u1,v0,v1,seed) in enumerate(zahrady):
    if u1-u0 < .5 or v1-v0 < .5:
        continue
    zelen.face([(*at.point(u,v)[:2],.045) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'Tráva')
    n = 3 if (u1-u0)*(v1-v0) > 9. else 2
    for i in range(n):
        x, d, _ = at.point(u0+(u1-u0)*(i+.5)/n,v0+(v1-v0)*wood.uniform(.2,.8))
        strom(x,d,.03,wood.uniform(2.3,3.),.38,druhy[(k+i)%3],430)
    if k%9 == 8:
        listi()
zelen.draw('Field',0,0,0)
listi()
for i in range(30):   # the outer side of the ring, open in front of the synagogue
    u = -29.+2.*i
    if abs(u-.2) > 4.4:
        strom(*mesto(u,okruh(u)+2.05),.03,wood.uniform(1.5,1.9),.4,lipa,420)
for u in (-14.,-12.2,-10.4,9.2,11.4,13.6,16.4,18.6,20.8,23.8,26.4):
    strom(*mesto(u,okruh(u)-3.3+wood.uniform(-.2,.2)),.05,wood.uniform(1.6,2.1),.42,druhy[int(9*wood.random())%3],440)
listi()
for j in range(8):
    v = -25.+4.95*j
    for u,e in ((-18.4,1.),(-19.7,3.1),(-22.1,2.2),(-23.9,4.),(-25.4,1.4)):
        if (j > 1 or u < -21.) and wood.random() < .86:
            strom(*mesto(u+wood.uniform(-.2,.2),v+e+wood.uniform(-.3,.3)),.05,wood.uniform(1.8,2.5),.42,druhy[(j+int(-u))%3])
for j in range(4):
    for u,e in ((-22.2,1.1),(-24.,2.7)):
        strom(*mesto(u,-41.2+4.1*j+e),.05,wood.uniform(1.8,2.3),.42,druhy[j%3])
listi()
for v in (-23.8,-21.2,-18.4):
    strom(*mesto(-20.3,v),.05,wood.uniform(1.6,2.1),.4,javor)
for i in range(12):
    u = -30.+5.*i
    for a,b,h in ((1.2,1.7,1.5),(3.3,1.4,1.7)):
        if (i,a) not in ((3,3.3),(6,1.2),(8,1.2)):
            strom(*mesto(u+a,strouha(u+a)+b),.05,1.12*h*wood.uniform(.9,1.15),.46,druhy[i%3],620)
    if i%2:
        strom(*mesto(u+2.6,strouha(u+2.6)-2.6),.05,wood.uniform(1.8,2.2),.46,druhy[(i+1)%3],620)
listi()
for i in range(13):
    u = -30.+4.7*i
    strom(*mesto(u,strouha(u)-4.6),.05,wood.uniform(1.9,2.4),.45,druhy[(i+2)%3],560)
    strom(*mesto(u+2.4,strouha(u+2.4)-3.5),.05,wood.uniform(1.6,2.1),.45,druhy[i%3],520)
listi()
for i in range(6):
    strom(*mesto(-9.7,-14.6+2.3*i),.03,wood.uniform(1.3,1.55),.4,lipa,340)
for u,v in ((-8.4,10.9),(-9.8,11.6),(-8.6,12.8),(-10.2,13.4),(-3.2,11.2),(-3.1,13.)):
    strom(*mesto(u,v),.03,wood.uniform(1.6,2.),.42,kastan,340)
listi()


kvety = [foliage('Květy '+h,h) for h in ('c8453c','e7b13d','e9e2d0','b65a86','6f9641','d9753a')]


def zahon(b, u, v, w, l, turn, tones, n):
    """A flower bed: small upright leaves in an oval."""
    for _ in range(n):
        a, t = wood.uniform(0,2*pi), sqrt(wood.random())
        x, d = mesto(u+w*t*cos(a)*cos(turn)-l*t*sin(a)*sin(turn),v+w*t*cos(a)*sin(turn)+l*t*sin(a)*cos(turn))
        k, h, m = wood.uniform(0,2*pi), wood.uniform(.07,.13), wood.choice(tones)
        c, s = .045*cos(k), .045*sin(k)
        b.face([xyz(x-c,d-s,.05+.4*h),xyz(x,d,.05),xyz(x+c,d+s,.05+.4*h),xyz(x+.3*s,d-.3*c,.05+h)],m)


beds = Batch(kvety)
for i in range(12):
    u0 = -30.+5.*i
    for a,w,tones in ((2.2,.75,(0,1,4)),(4.,.5,(2,3,4))):
        zahon(beds,u0+a,strouha(u0+a)+1.42,w,.22,.0,tones,150)
        zahon(beds,u0+a+.6,strouha(u0+a+.6)-2.3,w,.24,.0,tones[::-1],150)
for j in range(8):
    v = -25.+4.95*j
    zahon(beds,-23.,v+3.1,.5,.9,.2,(0,1,4) if j%2 else (2,3,5),160)
beds.flush('Terrace flowers')


group('25  •  Lidé a světla')
r = Random(1842)
glows = []


def lampa(p, u, v, z=.03, power=1., h=.86, arms=2):
    """A cast-iron post with lanterns on short arms."""
    x, d = mesto(u,v)
    lathe(p,x,d,[(z,.055),(z+.06,.055),(z+.1,.026),(z+h-.1,.016)],'Litina',6)
    if arms > 1:
        p.block(x,d,z+h-.09,.24,.018,.018,'Litina')
    for s in (-1,1)[:arms]:
        a = x+(s*.115 if arms > 1 else 0.)
        lathe(p,a,d,[(z+h-.08,.02),(z+h-.05,.038),(z+h+.02,.046)],'Světlo',6)
        lathe(p,a,d,[(z+h+.02,.06),(z+h+.07,.012)],'Litina',6)
    glows.append((x,d,z+h,power))


q = city_parts()
for u,v,k in ((-9.6,-15.6,1.),(-6.4,-15.8,0.),(-2.4,-15.6,1.),(1.6,-15.6,0.),(5.2,-15.4,1.),(9.4,-15.4,1.),(-2.2,-10.4,0.),(3.4,-9.6,1.),(8.8,-10.,1.),(-9.2,-6.6,1.),
              (-1.9,-5.6,1.),(-9.4,-1.6,0.),(-9.4,3.2,1.),(-4.8,6.8,1.),(-1.9,4.6,0.),(1.4,6.8,1.),(7.7,-4.6,1.),(6.6,.6,0.),(5.8,6.8,1.),(-9.8,7.4,1.)):
    lampa(q,u,v,.03,k)
for i in range(6):   # Pražská and the street to the ring
    lampa(q,-2.05+.02*i,-40.6+4.4*i,-.03,1.3 if i%2 == 0 else 0.,.8,1)
lampa(q,-1.7,9.4,-.03,1.,.8,1)
for u,v in ((-7.6,-25.3),(-4.2,-25.3),(2.4,-25.3),(5.8,-25.3),(-6.,-34.3),(2.4,-34.3),(5.8,-34.3)):   # the lanes across Pražská
    lampa(q,u,v,-.03,1.1,.8,1)
for i in range(14):
    u = -27.+4.1*i
    lampa(q,u,okruh(u)-1.95,.03,1. if i%2 else 0.)
    lampa(q,u+1.,okruh(u+1.)+1.75,.03,0. if i%2 else 1.) if abs(u) > 4. else None
for i in range(11):
    u = -23.+4.1*i
    lampa(q,u,vychodni(u)+1.2,.03,1. if i%2 else 0.)
    lampa(q,u+2.,vychodni(u)-2.3,.0,.8 if i%2 == 0 else 0.,.8,1)
for j in range(7):
    lampa(q,-20.8,-13.+4.6*j,.0,.8 if j%2 else 0.,.8,1)
for u,v in ((-11.3,-22.),(-11.3,-31.),(-11.3,-39.),(8.6,-22.),(8.6,-31.),(8.6,-39.),(17.8,-28.),(17.8,-38.)):
    lampa(q,u,v,-.03,.6,.8,1)


def lavicka(p, u, v, turn, z=.0):
    q = Plot(p,*mesto(u,v),z,osa+turn,.86)
    q.block(0.,0.,.1,.46,.15,.03,'Dřevo')
    q.block(0.,.08,.19,.46,.03,.1,'Dřevo')
    for s in (-.18,.18):
        q.block(s,0.,.045,.04,.14,.09,'Litina')


def slunecnik(p, u, v, m, h=.5, w=.36):
    """A café table under a parasol."""
    x, d = mesto(u,v)
    p.vertical(x,d,.03,.03+h,.012,'Dřevo',n=4)
    lathe(p,x,d,[(h-.08,w),(h-.045,w),(h+.06,.03)],m,8,pi/8)
    lathe(p,x,d,[(.17,.1),(.19,.1)],'Štuk',8)
    for k in range(3):
        a = 2.1*k+.5
        p.block(x+.21*cos(a),d+.21*sin(a),.08,.08,.08,.1,'Dřevo')


for i in range(7):
    slunecnik(q,-7.5+.86*i,7.05+.12*(i%2),('Plátno','b5483a','Plátno')[i%3])
for i in range(5):
    slunecnik(q,.9+.86*i,7.1+.1*(i%2),('c98b3a','Plátno')[i%2])
for i in range(6):
    u, v = mapa(*severni(3.4+.8*i,-1.+.14*(i%2)))
    if v < 7.4:
        slunecnik(q,u,v,('3f6b5a','Plátno')[i%2])
for i in range(12):
    u = -25.+4.4*i
    lavicka(q,u,strouha(u)+2.4,pi)
    lavicka(q,u+1.8,strouha(u+1.8)-1.2,0.)
for j in range(9):
    lavicka(q,-21.05,-14.+3.1*j,pi/2)
    lavicka(q,-20.55,-12.6+3.1*j,-pi/2)
for u,v,turn in ((-8.9,-7.4,-pi/2),(-6.,-7.3,pi),(-5.4,5.6,pi/2),(5.2,-7.7,0.),(7.4,-8.2,-pi/2),(8.2,-2.6,-pi/2),(8.,-.9,-pi/2),(.2,-6.,0.),(2.,-6.4,0.),(3.8,-6.6,0.)):
    lavicka(q,u,v,turn,.03)
q.draw('Lampy a lavičky',0,0,0)
for x,d,z,power in glows:
    if power:
        lamp('Náměstí • lampa',xyz(x,d,z),34.*power,.1,'ffc47c')
print('POSTS',sum(1 for g in glows if g[3]),flush=True)


def flood(at, to, watts, size=.5, tint='ffd3a0'):
    """A floodlight between two places (u, v, z) of the old town."""
    lamp('Reflektor',xyz(*mesto(*at[:2]),at[2]),watts,size,tint,xyz(*mesto(*to[:2]),to[2]))


for at,to,watts in (((-1.4,-5.8,.4),(1.8,-1.6,3.),120.), ((6.8,-5.6,.4),(4.2,-1.8,3.),110.), ((-1.6,1.,.4),(1.4,1.6,3.),100.), ((.4,-5.,2.4),(4.2,2.4,7.4),110.),
                    ((7.4,-1.4,2.),(4.4,2.6,9.6),90.),
                    ((-2.3,15.4,.4),(-1.7,18.4,3.6),90.), ((2.5,15.4,.4),(2.,18.4,3.6),90.), ((.1,15.,.6),(.1,18.4,2.6),70.), ((-4.6,16.6,.6),(-2.1,21.,2.4),60.),
                    ((-7.2,10.2,1.2),(-6.6,11.4,2.4),40.), ((-4.2,10.2,1.2),(-4.9,11.4,2.4),40.)):
    flood(at,to,watts)
x, d, z = Plot(city_parts(),*srdce,0.,osa,K).point(10.5,20.4,82.)
for a,b,h,watts in ((-1.5,-1.5,-2.2,46.),(1.5,-1.3,-2.,40.)):
    lamp('Věž • reflektor',xyz(x+a,d+b,z+h),watts,.3,'ffe0b4',xyz(x,d,z))
for u,v in ((-7.4,3.9),(-4.8,3.9),(-2.8,1.5),(-7.,-.8),(-4.4,-.8),(-3.,-3.2),(-6.8,-3.2)):
    lamp('Trh • žárovky',xyz(*mesto(u,v),.62),15.,.2,'ffc06a')
for t in (-1.6,1.2):
    x, d = severni(t,-1.6)
    lamp('Radnice • reflektor',xyz(x,d,.4),60.,.4,'ffd3a0',xyz(*severni(t,0.),2.4))

summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
walks = []


def volno(u, v):
    """Free paving on the square: outside the cathedral, the stalls, the fountains and the tracks."""
    return not (.2 < u < 5.4 and -3.6 < v < 4. or abs(u-kolej) < .6 or hypot(u-7.,v-4.6) < 1.2 or u > sever_u(v)-.4 or
                any(abs(u-a) < .42 and abs(v-b) < .36 for a,b in stanky) or any(hypot(u-a,v-b) < 1.3 for a,b in ((-7.4,-8.6),(-6.9,4.6),(6.,-9.))))


while len(walks) < 210:
    u, v = r.uniform(-9.8,9.),r.uniform(-16.2,7.6)
    if volno(u,v) and (v > -6. or r.random() < .6):
        walks.append((*mesto(u,v),.03,r.choice((1,2,2,3))))
for u,v in stanky:
    if r.random() < .75:
        walks.append((*mesto(u+r.uniform(-.2,.2),v-.42),.03,r.choice((1,2,2))))
for _ in range(26):
    u = r.uniform(-28.,28.)
    walks.append((*mesto(u,okruh(u)+r.choice((-1.9,1.9))+r.uniform(-.2,.2)),.03,r.choice((1,2,2))))
for _ in range(34):
    u = r.uniform(-22.,24.)
    walks.append((*mesto(u,vychodni(u)+r.choice((1.15,-2.2))+r.uniform(-.2,.2)),.03,r.choice((1,2,2,3))))
for _ in range(14):
    walks.append((*mesto(-20.85+r.uniform(-.2,.2),r.uniform(-15.,14.)),.0,2))
walks += [(*mesto(.15+r.uniform(-1.6,1.6),18.6-r.uniform(.6,1.4)),.03,2) for _ in range(6)]
walks += [(*mesto(r.choice((-1.7,-.25))+r.uniform(-.1,.1),r.uniform(-41.,-17.)),-.03,r.choice((1,2))) for _ in range(16)]
strollers('Plzeňané',11,walks,summer,.25)
