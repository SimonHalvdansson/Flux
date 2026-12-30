"""Braunschweig. The Burgplatz from above its north-west corner: the lion, the castle, the cathedral, and far off the Harz.

The camera looks to 140 degrees. South-west is on the right, so the evening sun lights the west fronts of the castle and
the cathedral, while the long north side of the cathedral lies in shade.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target, side = 19., 233., 5.2, .35
tilt = radians(pitch)
aim_camera(xyz(side,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(side,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

plots = Plots()
paint = Random(1031)
summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']

for name,tone,shade in (
        ('Putz weiß','f5eddd','dbcdb5'), ('Putz creme','f0ddb2','d3b987'), ('Putz ocker','e3b86f','bf8d53'),
        ('Putz rosa','dba48a','b77d6a'), ('Putz grau','cfc8bc','a99f94'), ('Putz grün','bcc6a8','939f80'),
        ('Pflaster','94897e','746a62'), ('Platten','b9ab99','988a79'), ('Rasen','86915a','616f42'),
        ('Stuck','efe5d1','d0c1a7')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Burgstein','e2cfa8','b59b74'), ('Domstein','c2ab8c','8c7660'), ('Elmkalk','dccaa8','b09a77'), ('Domstein dunkel','a08a6e','6f5d4a'),('Rathausstein','cdb68d','9b8260'),
                        ('Werkstein','efe2c8','cbb997'), ('Sockelstein','a99f92','7f766c')):
    surface(name,tone,.74,texture=(shade,(2.6,2.8,3.1),.014))
for name in ('Burgstein','Domstein','Elmkalk','Rathausstein'):
    city_bond(material(name),course=.13)
city_bond(surface('Ziegel','a8573f',.76,texture=('7d3f2f',(2.1,2.3,2.6),.012)),course=.1)
for name,tone,shade in (('Pfanne rot','b0563c','7b3527'), ('Pfanne hell','c06a49','8f4631'), ('Pfanne braun','8b4a38','5e3026'),
                        ('Pfanne grau','6b6462','4b4543'), ('Burgdach','b4573b','803a2a'), ('Domdach','a65440','763729')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
city_bond(surface('Schiefer','5d6773',.62,texture=('3f4855',(1.2,1.4,2.1),.016)),course=.11)
city_paving(surface('Burgpflaster','b08a7a',.8,texture=('80655a',(1.6,1.8,2.),.014)),.34,.3,radians(50))
for name,tone,shade in (('Eiche','4c3528','2f2019'), ('Eiche braun','6d4430','472a1f'), ('Eiche rot','7b3a2c','52261e'), ('Eiche grau','5f5a55','413d3a')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Kupfer','8db59f',.5,.2,('5b8878',(3.1,3.3,1.4),.012))
surface('Bronze','57513a',.36,.55,('2f3126',(3.,3.,2.),.012))
surface('Gold','edbd5a',.3,.65)
surface('Eisen','30363c',.45,.35)
surface('Leuchte','ffe6b0',.3,glow=5.4)
for name,tone,shine,glow in (('Domglas','2c3446','c89a5c',1.), ('Saalglas','3a3838','ffbf70',1.9)):
    glass = surface(name,tone,.22,.25).node_tree.nodes['Principled BSDF']
    glass.inputs['Emission Color'].default_value = color(shine)
    for frame,phase in moments:
        key(glass.inputs['Emission Strength'],'default_value',glow*dict(night=1.,dusk=.8,dawn=.2,day=.01,evening=.035)[phase],frame)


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


def flach(f, u0, u1, z0, z1, y, m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m):
    """A timber of width w from a to b, both (u, z), in the plane v = y."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def satteldach(q, w, l, h, rise, m, wall, trim='Stuck', over=.1, verge=.06):
    """A gabled roof, ridge along u, over a body w x l with its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def ngon(n, r, phase=0., cu=0., cv=0.):
    return [(cu+r*cos(phase+2*pi*i/n),cv+r*sin(phase+2*pi*i/n)) for i in range(n)]


group('10  •  Boden')
p = city_parts()
for i in range(26):
    for j in range(25):
        x, d = -65.+5*i, -86.+4*j
        p.face([(x,d,0.),(x+5,d,0.),(x+5,d+4,0.),(x,d+4,0.)],'Pflaster')
p.draw('Road bed',0,0,0)
platz = [(-9.4,-4.4),(-1.8,-10.7),(.6,-12.6),(10.4,-1.4),(7.2,.6),(-.6,6.3),(-2.1,4.9),(-7.5,-1.5)]
p = city_parts()
p.face([(x,d,.03) for x,d in platz],'Burgpflaster')
q = Plot(p,.15,-1.6,.042,radians(50))
for v,u0,u1 in ((0.,-7.8,5.6),(-4.1,-7.9,6.),(4.1,-7.6,5.2)):
    for a,b in ((u0,-2.7),(2.7,u1)) if v == 0. else ((u0,u1),):
        q.face([(a,v-.07,0),(b,v-.07,0),(b,v+.07,0),(a,v+.07,0)],'Platten')
for u in (-4.6,0.,3.9):
    for a,b in ((-7.,-2.7),(2.7,5.4)) if u == 0. else ((-7.,5.4),):
        q.face([(u-.07,a,.002),(u+.07,a,.002),(u+.07,b,.002),(u-.07,b,.002)],'Platten')
for r,t in ((2.62,.16),(1.86,.1)):
    o, i = ngon(24,r+t/2), ngon(24,r-t/2)
    for k in range(24):
        q.face([(*o[k],.004),(*o[(k+1)%24],.004),(*i[(k+1)%24],.004),(*i[k],.004)],'Platten')
p.draw('Burgplatz',0,0,0)


group('11  •  Burg Dankwarderode')


def arkade(f, u, y, z, n, w, h, pane='Saalglas', m='Werkstein', blende=True):
    """n round-arched lights with colonnettes between them, set into one blind arch."""
    t = 1.3*w
    W = n*t+.08
    if blende:
        H = h+.05+W/2
        arch(f,u,y-.008,z-.05,W,H,W/2,'Burgstein',10)
        archivolt(f,u,y-.05,z-.05+H-W/2,W/2,W/2,.065,.06,m,10)
    for i in range(n):
        e = u+(i-(n-1)/2)*t
        arch(f,e,y-.02,z,w,h,w/2,pane,6)
        archivolt(f,e,y-.05,z+h-w/2,w/2,w/2,.03,.05,m,6)
    for i in range(n+1):
        e = u+(i-n/2)*t
        f.vertical(e,y-.035,z,z+h-w/2,.024,m,n=5)
        f.block(e,y-.035,z+h-w/2,.075,.07,.05,m)
    f.block(u,y-.04,z-.035,W+.12,.1,.055,m)


def burg(q):
    """The great hall, Ludwig Winter's rebuilding. Its long front looks west."""
    w, l, h, rise = 8.4, 3.1, 2.95, 2.05
    q.block(0,0,h/2,w,l,h,'Burgstein')
    q.block(0,0,.11,w+.16,l+.16,.22,'Sockelstein')
    satteldach(q,w,l,h,rise,'Burgdach','Burgstein','Werkstein',.12,.04)
    f = Plot(q,0,-l/2)
    f.block(0,-.03,h-.18,w+.1,.12,.08,'Werkstein')
    f.block(0,-.03,1.3,w,.07,.06,'Werkstein')
    for i in range(int(w/.17)):
        f.block((i+.5)*.17-w/2,-.03,h-.26,.09,.06,.09,'Werkstein')
    # The middle bay with its own gable and the great window of the hall
    g = Plot(f,0.,0.)
    g.block(0,-.1,1.6,2.1,.4,3.2,'Burgstein')
    polygon(g,[(-1.05,3.2),(1.05,3.2),(0,4.75)],-.3,1.9,'Burgstein')
    for s in (-1,1):
        a = [(s*1.16,-.38,3.06),(0,-.38,4.86),(0,1.6,4.86),(s*1.16,.2,3.06)]
        g.face(a if s > 0 else a[::-1],'Burgdach')
        balken(g,(s*1.13,3.06),(0,4.78),.1,-.385,'Werkstein')
    arkade(g,0,-.3,1.55,3,.36,1.05)
    arkade(g,0,-.3,3.45,3,.13,.34)
    arch(g,0,-.31,.16,.62,.95,.31,'reveal',8)
    archivolt(g,0,-.36,.8,.31,.31,.08,.07,'Werkstein',8)
    for s in (-1,1):
        for i in range(3):
            u = s*(1.62+1.06*i)
            arkade(f,u,0,1.62,3,.21,.62)
            arkade(f,u,0,.55,2,.17,.42,'honey' if i%2 else 'Saalglas',blende=False)
            f.block(s*(1.09+1.06*i),-.03,1.5,.09,.08,2.9,'Werkstein')
    # The stair that climbs to the hall behind an arcaded parapet
    for i in range(9):
        f.block(1.35+.16*(8-i)+.08,-.6,.5*(.13*(i+1)),.16,.5,.13*(i+1),'Sockelstein')
        f.block(1.35+.16*(8-i)+.08,-.87,.5*(.13*(i+1)+.3),.16,.07,.13*(i+1)+.3,'Burgstein')
        f.block(1.35+.16*(8-i)+.08,-.87,.13*(i+1)+.32,.17,.11,.04,'Werkstein')
    f.block(.55,-.6,.58,1.6,.5,1.17,'Burgstein')
    f.block(.55,-.87,.75,1.6,.07,1.5,'Burgstein')
    f.block(.55,-.87,1.51,1.66,.12,.05,'Werkstein')
    f.block(-.25,-.6,.75,.07,.55,1.5,'Burgstein')
    for i in range(3):
        u = .05+.5*i
        arch(f,u,-.915,.2,.34,.72,.17,'reveal',8)
        archivolt(f,u,-.94,.75,.17,.17,.05,.04,'Werkstein',8)
    # North gable towards the Ruhfäutchenplatz
    n = Plot(q,-w/2,0,0.,-pi/2)
    for u in (-.75,.75):
        arkade(n,u,0,1.62,2,.24,.68)
        arkade(n,u,0,.55,2,.17,.42,blende=False)
    arkade(n,0,0,3.35,3,.17,.46)
    n.block(0,-.03,1.3,l,.07,.06,'Werkstein')
    n.block(0,-.03,h-.02,l,.07,.06,'Werkstein')
    for s in (-1,1):
        q.block(s*(w/2+.02),0,h+rise+.12,.16,.16,.3,'Werkstein')
    # Small dormers
    k = 2*rise/l
    for s in (-1,1):
        for i in range(3):
            for r,o in ((.36,0.),(1.02,.53)):
                if i == 2 and o:
                    continue
                u, v = s*(1.62+1.06*i+o), -l/2+r
                z = h+k*r
                q.face([(u-.15,v,z),(u+.15,v,z),(u,v,z+.3)],'honey' if (i+s)%3 == 0 else 'smoke')
                for t in (-1,1):
                    a = [(u+t*.2,v-.05,z-.05),(u,v-.05,z+.36),(u,v+.36/k,z+.36)]
                    q.face(a if t > 0 else a[::-1],'Burgdach')


p = city_parts()
burg(p)
p.draw('Burg Dankwarderode',-6.,2.7,0.,radians(50))
plots.reserve(-6.,2.7,8.8,4.4,radians(50),fixed=True)


group('12  •  Dom')


def dom(q):
    """St Blasii from the north. In its frame u runs west and v south."""
    stone = 'Domstein'
    # Nave, transept and choir
    q.block(.8,0,2.3,9.6,2.5,4.6,stone)
    n = Plot(q,.8,0)
    satteldach(n,9.6,2.5,4.6,1.35,'Domdach',stone,'Werkstein')
    q.block(-3.6,0,2.2,2.3,6.8,4.4,stone)
    t = Plot(q,-3.6,0,0.,-pi/2)
    satteldach(t,6.8,2.3,4.4,1.4,'Domdach',stone,'Werkstein')
    q.block(-6.1,0,2.,2.8,2.5,4.,stone)
    satteldach(Plot(q,-6.1,0),2.8,2.5,4.,1.3,'Domdach',stone,'Werkstein')
    lathe(q,-7.5,0,[(0,1.1),(3.2,1.1)],stone,12)
    lathe(q,-7.5,0,[(3.2,1.18),(4.,.05)],'Domdach',12)
    # The northern double aisle of 1472
    f = Plot(q,1.6,-3.4)
    f.block(0,1.1,1.5,8.1,2.2,3.,'Elmkalk')
    q.face([(1.6+s*4.1,-3.5+o,z) for s,o,z in ((-1,0,2.98),(1,0,2.98),(1,2.3,4.1),(-1,2.3,4.1))],'Domdach')
    for i in range(6):
        u = (i-2.5)*1.34
        arch(f,u,-.015,.6,.86,2.05,.3,'Domglas',10)
        archivolt(f,u,-.06,2.35,.43,.3,.07,.07,'Werkstein',10)
        for e in (-.215,0,.215):
            f.block(u+e,-.03,1.5,.035,.04,1.8,'Werkstein')
        f.block(u,-.03,1.55,.86,.04,.04,'Werkstein')
        f.block(u,-.05,.57,1.,.1,.07,'Werkstein')
    for i in range(7):
        u = (i-3)*1.34
        f.block(u,-.17,1.2,.24,.36,2.4,'Elmkalk')
        f.face([(u-.13,-.36,2.38),(u+.13,-.36,2.38),(u+.13,0,2.75),(u-.13,0,2.75)],'Werkstein')
    f.block(0,-.03,2.93,8.2,.12,.12,'Werkstein')
    for i in range(7):
        arch(n,-3.9+1.3*i,-1.27,4.18,.24,.3,.12,'Domglas',6)
    # North transept with the main door
    g = Plot(q,-3.6,-3.4)
    arch(g,0,-.02,0.,.8,1.35,.4,'reveal',10)
    archivolt(g,0,-.08,.95,.4,.4,.1,.09,'Werkstein',10)
    for u in (-.42,.42):
        arch(g,u,-.02,2.35,.36,1.2,.18,'Domglas',8)
        archivolt(g,u,-.05,3.37,.18,.18,.05,.05,'Werkstein',8)
    arch(g,0,-.02,4.5,.3,.5,.15,'Domglas',8)
    g.block(0,-.03,4.38,2.3,.08,.08,'Werkstein')
    # The Saxon west block, its two eight-sided towers and the bell house between them
    q.block(6.75,0,3.05,2.2,5.4,6.1,stone)
    q.block(6.75,0,.15,2.36,5.56,.3,'Sockelstein')
    for z,t in ((3.1,.1),(6.1,.16)):
        q.block(6.75,0,z,2.2+t,5.4+t,.11,'Elmkalk')
    for side,span,out in ((0.,2.2,2.7),(pi/2,5.4,1.1)):
        c = Plot(q,6.75,0,0.,side)
        n = 1 if side == 0 else 3
        for i in range(n+1):
            c.block((i/n-.5)*(span-.2),-out-.02,3.2,.2,.09,5.8,'Elmkalk')
        for z in (2.95,5.95):
            for i in range(int(span/.2)):
                c.block((i+.5)*.2-span/2,-out-.02,z,.1,.07,.1,'Elmkalk')
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            for z in (1.5,4.4):
                arch(c,u,-out-.012,z,.15,.6,.075,'reveal',6)
                archivolt(c,u,-out-.04,z+.525,.075,.075,.04,.04,'Elmkalk',6)
    c = Plot(q,6.75,0,0.,pi/2)
    arch(c,0,-1.13,.1,.8,1.35,.4,'reveal',10)
    archivolt(c,0,-1.18,1.05,.4,.4,.13,.09,'Elmkalk',10)
    for s in (-1,1):
        o = Plot(q,6.75,s*1.6)
        lathe(o,0,0,[(6.1,1.1),(10.4,1.06)],stone,8,pi/8)
        for z in (7.5,8.95):
            lathe(o,0,0,[(z,1.13),(z+.09,1.13)],'Elmkalk',8,pi/8)
        lathe(o,0,0,[(10.3,1.12),(10.42,1.2),(10.5,1.2)],'Elmkalk',8,pi/8)
        lathe(o,0,0,[(10.5,1.24),(11.45,.05)],'Schiefer',8,pi/8)
        o.vertical(0,0,11.4,11.95,.022,'Gold',n=4)
        lathe(o,0,0,[(11.5,.02),(11.56,.07),(11.62,.02)],'Gold',6)
        for i in range(8):
            e = pi/8+i*pi/4
            o.vertical(1.075*cos(e),1.075*sin(e),6.15,10.35,.06,'Elmkalk',n=5)
            h = Plot(o,0,0,0.,i*pi/4)
            for j,z in enumerate((6.5,7.95,9.35)):
                y = -1.013+.009*j
                arch(h,0,y-.004,z-.05,.56,.95,.28,'Domstein dunkel',8)
                for t in (-.125,.125):
                    arch(h,t,y-.012,z,.18,.68,.09,'reveal',6)
                h.vertical(0,y-.03,z,z+.6,.025,'Elmkalk',n=5)
    for s in (0,pi):
        h = Plot(q,6.75,0,0.,s+pi/2)
        h.block(0,-.75,7.15,1.5,.3,2.1,stone)
        polygon(h,[(-.74,8.2),(.74,8.2),(0,9.7)],-.9,.3,stone)
        for c in (-1,1):
            balken(h,(c*.78,8.16),(0,9.76),.1,-.92,'Elmkalk')
        f = Plot(h,0,-.92)
        polygon(f,[(-.44,6.3),(.44,6.3),(.44,7.75),(.3,8.25),(0,8.62),(-.3,8.25),(-.44,7.75)],-.004,.02,'reveal')
        for c in (-1,1):
            for (u,z),(v,w) in zip(((.47,6.3),(.47,7.75),(.33,8.27)),((.47,7.75),(.33,8.27),(0,8.68))):
                balken(f,(c*u,z),(c*v,w),.07,-.03,'Elmkalk')
        for u,t in ((-.22,8.1),(0,8.55),(.22,8.1)):
            f.block(u,-.02,(6.3+t)/2,.035,.05,t-6.3,'Elmkalk')
        for z in (7.1,7.8):
            f.block(0,-.02,z,.88,.05,.035,'Elmkalk')
        h.vertical(0,-.8,9.7,10.05,.03,'Elmkalk',.01,n=5)
    b = Plot(q,6.75,0)
    for s in (-1,1):
        a = [(-1.,s*.8,8.15),(1.,s*.8,8.15),(1.,0,9.72),(-1.,0,9.72)]
        b.face(a if s < 0 else a[::-1],'Domdach')


p = city_parts()
dom(p)
p.draw('Dom St. Blasii',3.3,8.,0.,radians(-40))
plots.reserve(3.3,8.,16.4,7.2,radians(-40),fixed=True)


group('13  •  Burglöwe')


def wulst(q, rows, m='Bronze', n=10, v=0.):
    """A rounded body along a line in the plane v. Each row is (u, w), the pitch of the axis in degrees, half width, half height."""
    rings(q,[[(u-r*sin(a)*sin(radians(t)),v+b*cos(a),w+r*sin(a)*cos(radians(t))) for a in (2*pi*i/n for i in range(n))]
             for (u,w),t,b,r in rows],m)


def löwe(q):
    """The lion of 1166, 2.8 m long, in metres. It roars towards +u."""
    wulst(q,[((-1.04,1.05),0,.05,.07),((-1.,1.06),0,.19,.22),((-.82,1.07),0,.27,.29),((-.6,1.07),0,.27,.28),((-.3,1.06),0,.235,.235),((.05,1.04),0,.245,.26),
             ((.4,1.07),0,.29,.34),((.7,1.12),0,.31,.4),((.92,1.15),0,.24,.32),((1.02,1.17),0,.09,.13)],n=14)
    wulst(q,[((.46,1.04),50,.27,.32),((.64,1.22),50,.36,.42),((.82,1.4),45,.38,.44),((.97,1.54),34,.34,.4),((1.08,1.62),20,.24,.28)],n=14)
    wulst(q,[((.98,1.66),-4,.2,.2),((1.1,1.66),-6,.245,.245),((1.22,1.64),-8,.24,.23),((1.32,1.6),-10,.18,.17),((1.42,1.57),-8,.15,.13),((1.52,1.55),-4,.14,.115),
             ((1.57,1.54),0,.09,.07)],n=12)
    wulst(q,[((1.12,1.46),-28,.16,.08),((1.28,1.37),-26,.125,.06),((1.41,1.31),-18,.1,.045),((1.46,1.3),0,.05,.03)],n=8)
    # Three rows of flames make the mane
    for (u,w),t,r,n,L,back in (((1.02,1.63),14,.25,15,.26,.5),((.86,1.46),40,.36,16,.27,1.),((.68,1.25),50,.37,14,.3,1.25)):
        c, s = cos(radians(t)), sin(radians(t))
        for i in range(n):
            a = 2*pi*(i+.5)/n
            across, lift = cos(a), sin(a)
            along = -L*sin(back)
            reach = r+L*cos(back)
            q.tube((u-.9*r*lift*s,.9*r*across,w+.9*r*lift*c),
                   (u-reach*lift*s+along*c,reach*across,w+reach*lift*c+along*s),.085,'Bronze',.012,6)
    for e in (-1,1):
        q.tube((1.06,e*.15,1.84),(1.02,e*.2,2.02),.07,'Bronze',.02,6)
        wulst(q,[((.66,1.02),-90,.14,.17),((.72+.04*e,.62),-88,.105,.115),((.75+.05*e,.4),-90,.085,.09),((.76+.05*e,.12),-90,.08,.08)],n=9,v=e*.2)
        wulst(q,[((.7+.05*e,.08),0,.08,.08),((.86+.05*e,.095),0,.105,.095),((1.01+.05*e,.05),0,.08,.05)],n=9,v=e*.2)
        wulst(q,[((-.8,1.12),-80,.15,.26),((-.74,.86),-76,.15,.21),((-.66,.62),-95,.115,.13),((-.8,.46),-130,.085,.09),((-.94,.34),-110,.07,.075),
                 ((-.92,.12),-85,.07,.07)],n=9,v=e*.21)
        wulst(q,[((-.98,.08),0,.08,.08),((-.8,.095),0,.1,.095),((-.66,.05),0,.075,.05)],n=9,v=e*.21)
    wulst(q,[((-1.,1.2),168,.06,.06),((-1.2,1.26),185,.05,.05),((-1.38,1.2),210,.047,.047),((-1.52,1.04),236,.045,.045),((-1.64,.86),232,.045,.045),
             ((-1.78,.74),205,.05,.05),((-1.92,.71),185,.1,.1),((-2.08,.72),170,.08,.07),((-2.2,.76),160,.015,.015)],n=8)


p = city_parts()
q = Plot(p,.15,-1.6,.03,radians(162))
for z,w,l in ((.09,2.1,1.25),(.27,1.84,1.)):
    q.block(0,0,z,w,l,.18,'Sockelstein')
frieze(q,0,0,[(.36,1.5,.74),(.44,1.44,.68),(1.14,1.26,.52),(1.2,1.34,.6)],'Werkstein')
q.block(.02,0,1.27,1.8,.72,.14,'Werkstein')
p.draw('Löwenstein',0,0,0)
p = city_parts()
q = Plot(p,.15,-1.6,.03,radians(162))
löwe(Plot(q,.02,0,1.38,0.,.68))
ob = p.draw('Burglöwe',0,0,0)
ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
p = city_parts()
Plot(p,.15,-1.6,.03,radians(162)).block(.02,0,1.365,1.56,.5,.05,'Bronze')
p.draw('Löwenstein • Platte',0,0,0)
plots.reserve(.15,-1.6,2.2,1.4,radians(162),fixed=True)


group('14  •  Häuser')
scheiben = ('cool','honey','smoke','cool','amber','curtain','cool','honey','smoke','cool','amber','cool')
laden = ('honey','amber','cool','honey','smoke','honey')
gefache = ('Putz weiß','Putz weiß','Putz creme','Putz creme','Putz ocker','Ziegel','Putz weiß','Putz rosa')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz grau','Putz rosa','Putz grün','Putz creme','Ziegel')
hölzer = ('Eiche','Eiche','Eiche','Eiche braun','Eiche braun','Eiche rot','Eiche grau')
pfannen = ('Pfanne rot','Pfanne rot','Pfanne hell','Pfanne braun','Pfanne hell','Pfanne braun','Pfanne grau')
bunt = ('b5452f','d8a13c','3f6f62','b5452f','3d5f86')

# The old town lies square to the compass. a runs south from the north-west corner of the Burgplatz, b runs west.
ecke, süd, west = (.7,-12.6), (cos(radians(50)),sin(radians(50))), (sin(radians(50)),-cos(radians(50)))


def ort(a, b):
    """Scene position of a point in the grid of the old town. Away from the square the streets are not quite straight."""
    k = min(1.,max(0.,-a-2.,b-6.,-b-16.)/9.)
    a, b = a+.7*k*sin(.17*b+1.), b+.8*k*sin(.15*a+.4)
    return ecke[0]+a*süd[0]+b*west[0], ecke[1]+a*süd[1]+b*west[1]


def fenster(f, u, y, z, w, h, rahmen='Stuck'):
    flach(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.028,y-.012,rahmen)
    flach(f,u-w/2,u+w/2,z,z+h,y-.021,paint.choice(scheiben))
    flach(f,u-.011,u+.011,z,z+h,y-.027,rahmen)
    flach(f,u-w/2,u+w/2,z+.62*h-.01,z+.62*h+.01,y-.027,rahmen)


def fachwerk(f, L, y, z, s, n, holz, zier=None):
    """A storey of timber framing on the wall v = y: sill, rail, plate, posts, and in every bay a window over braces or a fan."""
    t = L/n
    for lo,hi in ((0.,.08),(.33*s,.33*s+.045),(s-.055,s)):
        flach(f,-L/2,L/2,z+lo,z+hi,y-.012,holz)
    for i in range(n+1):
        u = min(L/2-.028,max(-L/2+.028,-L/2+i*t))
        flach(f,u-.028,u+.028,z,z+s,y-.016,holz)
    for i in range(n):
        u, w = -L/2+(i+.5)*t, min(.36,.56*t)
        fenster(f,u,y,z+.46*s,w,.39*s)
        lo, hi, e = z+.08, z+.33*s, t/2-.02
        if zier:
            r = min(.8*e,1.5*(hi-lo))
            for k,m in ((1.,zier[i%len(zier)]),(.62,'e9d6a8'),(.3,zier[(i+1)%len(zier)])):
                f.face([(u+k*r*cos(c*pi/6),y-.013-.004*(1.1-k),lo+k*(hi-lo-.01)*sin(c*pi/6)) for c in range(7)],m)
        elif i%3 == 1:
            balken(f,(u-e,lo),(u+e,hi),.04,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.04,y-.0145,holz)
        else:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.2*e,lo),.045,y-.013,holz)


def giebel(f, L, y, h, rise, holz):
    """What fills a gable end: framing and windows in the loft, or two windows in a plastered one."""
    if holz:
        flach(f,-L/2,L/2,h,h+.06,y-.012,holz)
        for t in (.36,.7):
            e = L/2*(1-t)
            flach(f,-e,e,h+t*rise,h+t*rise+.045,y-.012,holz)
        for c in (-1,1):
            balken(f,(c*(L/2-.02),h),(0,h+rise-.02),.07,y-.014,holz)
            balken(f,(c*.32*L,h+.04),(c*.2*L,h+.36*rise),.04,y-.013,holz)
            flach(f,c*.115*L-.02,c*.115*L+.02,h,h+.7*rise,y-.013,holz)
    for u,t in ((-.115*L,.1),(.115*L,.1),(0,.43)) if L > 2. else ((0,.12),):
        w = min(.2,.11*L)
        fenster(f,u+(.11*L if t == .1 and holz and u > 0 else -.11*L if t == .1 and holz else 0.),y,h+t*rise,w,.2*rise)


def gaube(q, u, b, h, k, t, w, f, wall, roof, pane=True):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.5*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    if pane:
        flach(q,u-.3*w,u+.3*w,z+.16*f,z+.92*f,v-.012,paint.choice(scheiben))
        flach(q,u-.012,u+.012,z+.16*f,z+.92*f,v-.018,'Stuck')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def haus(p, x, d, w, l, floors, turn=0., *, holz=None, wall='Putz creme', roof='Pfanne rot', s=.6, rise=None, front=False, shop=False,
         zwerch=False, gauben=0, zier=None, stacks=1, z=0.):
    """A town house, w along the street and l deep, its front towards -v. A framed one leans out a little with every storey.

    holz is the timber of a framed house, None for a plastered one. front=True turns the gable to the street.
    """
    q = Plot(p,x,d,z,turn)
    over = .06 if holz else 0.
    n, top = max(2,round(w/.62)), floors*s
    deep = [l+2*over*j for j in range(floors)]
    sockel = 'Sockelstein' if wall != 'Ziegel' else 'Stuck'
    for j,L in enumerate(deep):
        q.block(0,0,(j+.5)*s,w,L,s,wall)
    rise = rise or .6*(w if front else deep[-1])
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        f, across = Plot(q,0,0,0,side*pi/2), side%2 == 0
        m = n if across else max(2,round(l/.72))
        for j,L in enumerate(deep):
            span, y = (w,-L/2) if across else (L,-w/2)
            if j == 0:
                flach(f,-span/2,span/2,0.,.1*s,y-.014,sockel)
                for i in range(m):
                    u, t = (i+.5)*span/m-span/2, span/m
                    if shop and side == 0:
                        flach(f,u-.44*t,u+.44*t,.02,.8*s,y-.012,holz or 'Stuck')
                        flach(f,u-.38*t,u+.38*t,.08*s,.74*s,y-.021,paint.choice(laden))
                    elif i == m//2 and across:
                        flach(f,u-.13,u+.13,0.,.7*s,y-.012,'Stuck')
                        flach(f,u-.1,u+.1,.02,.66*s,y-.021,'Eiche rot')
                    else:
                        fenster(f,u,y,.26*s,min(.3,.46*t),.46*s)
                if holz:
                    for i in range(m+1):
                        u = min(span/2-.028,max(-span/2+.028,-span/2+i*span/m))
                        flach(f,u-.028,u+.028,.1*s,s,y-.013,holz)
            elif holz:
                fachwerk(f,span,y,j*s,s,m,holz,zier if across else None)
                if across:
                    for i in range(m+1):
                        u = min(span/2-.035,max(-span/2+.035,-span/2+i*span/m))
                        f.block(u,y+.03,j*s-.045,.06,.08,.09,holz)
            else:
                for i in range(m):
                    fenster(f,(i+.5)*span/m-span/2,y,(j+.22)*s,min(.3,.44*span/m),.54*s)
                f.block(0,y-.015,j*s,span+.03,.04,.045,'Stuck')
        if across == front:
            giebel(f,w if front else deep[-1],-(deep[-1] if front else w)/2,top,rise,holz)
    if front:
        satteldach(Plot(q,0,0,0,pi/2),deep[-1],w,top,rise,roof,wall,holz or 'Stuck')
        q.block(0,0,top+rise+.01,.08,deep[-1]+.1,.05,roof)
    else:
        satteldach(q,w,deep[-1],top,rise,roof,wall,holz or 'Stuck')
        q.block(0,0,top+rise+.01,w+.1,.08,.05,roof)
        b = deep[-1]/2
        k = rise/b
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing < .08:
                continue
            if zwerch:
                gaube(g,0,b,top,k,0.,.42*w,.36*rise,wall,roof,False)
                f = Plot(g,0,0)
                if holz:
                    flach(f,-.21*w,.21*w,top,top+.05,-b-.013,holz)
                    flach(f,-.21*w,.21*w,top+.36*rise-.04,top+.36*rise,-b-.013,holz)
                    for c in (-1,1):
                        flach(f,c*(.21*w-.025)-.025,c*(.21*w-.025)+.025,top,top+.36*rise,-b-.013,holz)
                        balken(f,(c*.2*w,top+.36*rise),(0,top+.36*rise+.2*w),.05,-b-.013,holz)
                fenster(f,0,-b,top+.09*rise,min(.4,.2*w),.2*rise)
            for i in range(gauben):
                u = ((i+.5)/gauben-.5)*.92*w
                if not (zwerch and abs(u) < .3*w):
                    gaube(g,u,b,top,k,.3 if not zwerch else .36,min(.32,.5*w/gauben),.17*rise,wall,roof)
    hand = paint.choice((-1,1))
    for i in range(stacks):
        u, v = ((.3 if i else -.33)*w*paint.uniform(.6,1.1), paint.uniform(.05,.25)*l)
        if front:
            u, v = .2*w*(hand if i else -hand), paint.uniform(-.3,.3)*l
        c = top+rise+paint.uniform(.1,.26)
        q.block(u,v,(top+c)/2,.18,.24,c-top,'Ziegel')
        q.block(u,v,c,.23,.29,.05,'Sockelstein')


def zeile(name, seed, start, ende, *, w=(1.7,2.7), l=(2.1,2.6), floors=(2,3,3), s=.6, fach=.72, shop=0., vorn=.16, lücken=.05, rise=None):
    """Houses side by side from start to ende, both (a, b). Their fronts look to the right of that walk."""
    r, p = Random(seed), city_parts()
    long = hypot(ende[0]-start[0],ende[1]-start[1])
    at = lambda t: ort(start[0]+(ende[0]-start[0])*t/long,start[1]+(ende[1]-start[1])*t/long)
    t, last = 0., (None,None)
    while t < long-1.2:
        k, m = min(r.uniform(*w),long-t), r.uniform(*l)
        (x,d), (X,D) = at(t), at(t+k)
        turn = atan2(D-d,X-x)
        t += k+(r.uniform(.9,1.7) if r.random() < lücken else .02)
        o = m/2+r.uniform(0.,.14)
        x, d = (x+X)/2-o*sin(turn), (d+D)/2+o*cos(turn)
        if abs(x) > 31.+.12*d or not plots.fits(x,d,.94*k,.92*m,turn):
            continue
        plots.reserve(x,d,k,m,turn,fixed=True)
        holz = r.choice(hölzer) if r.random() < fach else None
        last = r.choice([q for q in (gefache if holz else putze) if q != last[0]]), r.choice([q for q in pfannen if q != last[1]])
        gable = r.random() < vorn
        n = r.choice(floors)
        haus(p,x,d,k-.04,m,n,turn,holz=holz,wall=last[0],roof=last[1],s=s*r.uniform(.95,1.06),rise=(rise or .58)*(k if gable else m)*r.uniform(.94,1.1),
             front=gable,shop=r.random() < shop,zwerch=not gable and k > 2. and r.random() < .3,gauben=r.choice((0,2,2,3)),
             zier=r.sample(bunt,2) if holz and r.random() < .3 else None,stacks=r.choice((1,1,2)))
    p.draw(name,0,0,0)


def nordseite():
    """The guild house that Friedrich Huneborstel built in 1536, the Veltheim house of 1573 and their neighbour."""
    p = city_parts()
    for b,w,floors,holz,wall,roof,zier,zwerch in ((-4.75,3.3,3,'Eiche','Putz creme','Pfanne rot',('b5452f','3f6f62'),True),
                                                  (-8.25,3.4,3,'Eiche braun','Putz weiß','Pfanne hell',('d8a13c','b5452f'),True),
                                                  (-11.6,3.,2,'Eiche','Putz ocker','Pfanne rot',None,False)):
        x, d = ort(-1.25,b)
        haus(p,x,d,w,2.25,floors,radians(140),holz=holz,wall=wall,roof=roof,s=.56,rise=1.25,zwerch=zwerch,gauben=2 if zwerch else 3,zier=zier)
        plots.reserve(x,d,w+.1,2.6,radians(140),fixed=True)
    p.draw('Gildehaus und Veltheimsches Haus',0,0,0)


def vieweghaus(q):
    """David Gilly's publishing house for Friedrich Vieweg, by 1804. We see its back."""
    q.block(0,0,1.3,12.4,3.3,2.6,'Putz creme')
    q.block(0,0,.34,12.46,3.36,.68,'Sockelstein')
    q.block(0,0,2.62,12.7,3.6,.12,'Stuck')
    rings(q,[[(u*a,v*b,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a,b in ((2.68,6.4,1.85),(3.55,4.9,.02))],'Schiefer')
    for side,span,out,n in ((0,12.4,1.65,17),(pi/2,3.3,6.2,4),(pi,12.4,1.65,17),(-pi/2,3.3,6.2,4)):
        f = Plot(q,0,0,0.,side)
        f.block(0,-out,.7,span+.06,.08,.06,'Stuck')
        for i in range(n):
            u = (i+.5)*span/n-span/2
            fenster(f,u,-out-.03,.18,.26,.36)
            fenster(f,u,-out,.86,.29,.62)
            fenster(f,u,-out,1.68,.29,.48)
            fenster(f,u,-out,2.28,.27,.22)


p = city_parts()
x, d = ort(7.1,1.95)
vieweghaus(p)
p.draw('Vieweghaus',x,d,0.,radians(230))
plots.reserve(x,d,12.8,3.7,radians(50),fixed=True)
nordseite()
p = city_parts()
x, d = ort(-.6,-18.4)
haus(p,x,d,5.,2.9,4,radians(50),wall='Putz grau',roof='Pfanne braun',s=.62,rise=1.2,gauben=4,stacks=2)
p.draw('Deutsches Haus',0,0,0)
plots.reserve(x,d,5.1,3.,radians(50),fixed=True)


def block(name, seed, a0, a1, b0, b1, seiten='wnso', **stil):
    """The rows around one block of the grid, those that show their fronts first."""
    ecken = dict(w=((a0,b1),(a1,b1)),n=((a0,b0),(a0,b1)),s=((a1,b1),(a1,b0)),o=((a1,b0),(a0,b0)))
    for i,side in enumerate(seiten):
        zeile(f'{name} • {side}',seed+i,*ecken[side],**stil)


# The Burggasse comes up to the square from the lower left, and the houses on its east side face the evening sun.
zeile('Burggasse • Ost',21,(-12.,-2.7),(-2.9,-2.7),l=(2.2,2.5),shop=.5,fach=.9)
zeile('Höhe • Süd',28,(-12.,-14.3),(-12.,-5.2),fach=.8)
zeile('Marstall • West',40,(-2.8,-14.4),(-9.8,-14.4),fach=.8)
block('Kleine Burg',100,.4,13.6,5.9,14.,'nwos',shop=.4)
block('Vor der Burg',110,-12.,-2.1,0.,14.,shop=.4)
block('Schild',120,.4,13.8,16.2,30.,shop=.3)
block('Sack',130,-12.,-2.,16.2,30.,shop=.4)
block('Ruhfäutchenplatz',140,-12.,-2.6,-27.,-16.8,shop=.2)
block('Hagenbrücke',150,-26.,-14.3,-14.4,-2.7,shop=.3)
block('Neue Straße',160,-26.,-14.3,0.,14.)
block('Schützenstraße',170,-26.,-14.3,16.2,30.)
block('Hinter Brüdern',180,-40.,-28.3,0.,14.)
block('Hagenmarkt',190,-40.,-28.3,-14.4,-2.7)
block('Kattreppeln',200,-40.,-28.3,16.2,30.)
block('Schuhstraße',210,-12.,-2.,32.2,46.)
block('Damm',220,-26.,-14.3,32.2,46.)
block('Reichsstraße',230,-54.,-42.4,0.,14.)
block('Wollmarkt',240,-54.,-42.4,-14.4,-2.7)
block('Wendenstraße',250,-26.,-14.3,-27.,-16.8)


group('15  •  Rathaus und Burggang')


def spitzfenster(f, u, y, z, w, h, pane='honey', m='Werkstein'):
    """A pointed window in its surround."""
    for g,o,t in ((.05,.012,m),(0.,.022,pane)):
        e = w/2+g
        f.face([(u-e,y-o,z-g),(u+e,y-o,z-g),(u+e,y-o,z+.68*h),(u+.55*e,y-o,z+.88*h+g/2),(u,y-o,z+h+g),(u-.55*e,y-o,z+.88*h+g/2),(u-e,y-o,z+.68*h)],t)
    f.block(u,y-.03,z+.4*h,.025,.02,.8*h,m)


def rathaus(q):
    """Ludwig Winter's town hall of 1900. Its tower stands at the corner next to the castle."""
    stone, trim = 'Rathausstein', 'Werkstein'
    q.block(0,0,3.05,1.5,1.5,6.1,stone)
    for z in (2.7,4.2,6.05):
        q.block(0,0,z,1.62,1.62,.1,trim)
    for k in range(4):
        f = Plot(q,0,0,0.,k*pi/2)
        for c in (-1,1):
            f.block(c*.66,-.77,3.05,.2,.12,6.1,trim)
        for u in (-.24,.24):
            spitzfenster(f,u,-.75,2.95,.26,1.05,'smoke')
            spitzfenster(f,u,-.75,4.4,.26,.95,'Saalglas')
        lathe(Plot(f,0,-.78,5.68),0,0,[(0,.02),(.01,.02)],'Gold',6)
        f.face([(.27*cos(a),-.79,5.68+.27*sin(a)) for a in (2*pi*i/16 for i in range(16))],'opal')
        for c in (0.,2.1):
            balken(f,(0,5.68),(.2*sin(c),5.68+.2*cos(c)),.04,-.8,'Eisen')
        for i in range(5):
            f.block((i-2)*.27,-.76,6.24,.14,.1,.2,trim)
        polygon(f,[(-.34,6.1),(.34,6.1),(0,7.1)],-.72,.1,stone)
        o = Plot(q,.72*(1 if k in (0,1) else -1),.72*(1 if k in (0,3) else -1))
        lathe(o,0,0,[(5.4,.1),(5.7,.24),(6.75,.24),(6.82,.29)],stone,8,pi/8)
        lathe(o,0,0,[(6.82,.29),(7.75,.02)],'Kupfer',8,pi/8)
        o.vertical(0,0,7.7,7.95,.02,'Gold',n=4)
    lathe(q,0,0,[(6.15,.86),(6.4,.74),(7.5,.4),(7.55,.46),(7.6,.46),(8.9,.03)],'Kupfer',8,pi/8)
    q.vertical(0,0,8.85,9.3,.03,'Gold',.01,n=5)
    # The body of the building with the gables of its west front
    b = Plot(q,-4.9,1.5)
    b.block(0,0,1.3,8.4,4.2,2.6,stone)
    satteldach(b,8.4,4.2,2.6,1.35,'Schiefer',stone,trim,.08)
    b.block(0,0,2.58,8.55,4.35,.1,trim)
    f = Plot(b,0,-2.1)
    for i in range(12):
        u = (i-5.5)*.68
        for z,h in ((.95,.62),(1.8,.62)):
            spitzfenster(f,u,0,z,.34,h,paint.choice(scheiben))
    for u in (-3.,-1.,1.,3.):
        polygon(f,[(u-.6,2.6),(u+.6,2.6),(u+.6,2.75),(u+.38,2.95),(u+.38,3.1),(u+.16,3.4),(u,3.72),(u-.16,3.4),(u-.38,3.1),(u-.38,2.95),(u-.6,2.75)],-.04,.16,stone)
        spitzfenster(f,u,-.04,2.68,.26,.5,paint.choice(scheiben))
        for c in (-1,1):
            a = [(u+c*.55,0,2.7),(u,0,3.6),(u,1.5,3.6),(u+c*.55,.15,2.7)]
            f.face(a if c > 0 else a[::-1],'Schiefer')
    n = Plot(b,-4.2,0,0.,-pi/2)
    for i in range(5):
        for z in (.95,1.8):
            spitzfenster(n,(i-2)*.72,0,z,.34,.62,paint.choice(scheiben))
    for u in (-.5,.5):
        spitzfenster(n,u,0,2.75,.3,.6,paint.choice(scheiben))


def burggang(q):
    """The raised passage on arches that leads from the hall to the north transept of the cathedral."""
    q.block(0,0,1.75,2.7,.62,.8,'Burgstein')
    for u in (-1.05,0,1.05):
        q.block(u,0,.68,.32,.6,1.36,'Burgstein')
    for u in (-.53,.53):
        archivolt(q,u,-.325,.95,.365,.42,.1,.65,'Burgstein',8)
        arkade(q,u,-.31,1.55,2,.15,.36,blende=False)
    satteldach(q,2.7,.62,2.15,.36,'Burgdach','Burgstein','Werkstein',.07)


p = city_parts()
rathaus(p)
p.draw('Rathaus',-5.9,14.,-.03,radians(50))
p = city_parts()
burggang(p)
p.draw('Burggang',-2.45,6.75,0.,radians(46))


group('16  •  Stadt')
town = bd.City('Stadt',1031,near=14.,far=104.,top=.4235,level=-.03,turn=.34,shrink=.42,cell=(9.6,8.2),storey=.6,pitch=.43,
               haze=(.05,.5),start=-14.,paint=62.)
for x,d,w,l,a in ((-6.,2.7,8.8,4.4,50),(3.3,8.,16.4,7.2,-40),(-9.4,12.2,11.,6.,50)):
    town.reserve(x,d,w,l,radians(a))


def schloss():
    """The palace, put up again in 2007, and over its portico the chariot of Brunonia."""
    b = city_parts()
    wall, trim = 'f0dfbd', 'white'
    b.block(0,1.4,.78,8.6,2.5,1.56,wall)
    for z,t,h in ((1.56,.16,.09),(.5,.06,.05)):
        b.block(0,1.4,z,8.6+t,2.5+t,h,trim)
    b.block(0,1.4,1.68,8.2,2.2,.16,'b9b3a6')
    b.block(0,1.7,1.8,5.2,1.1,.12,'8fa0a8')
    for s in (-1,1):
        b.block(s*3.75,1.3,.86,1.2,2.9,1.72,wall)
        b.block(s*3.75,1.3,1.74,1.34,3.04,.09,trim)
        for i in range(4):
            b.block(s*3.75+(i-1.5)*.36,-.17,1.05,.08,.06,1.1,trim)
    b.block(0,.3,.9,2.6,1.2,1.8,wall)
    b.block(0,-.25,.22,2.7,.7,.44,wall)
    for i in range(6):
        b.vertical((i-2.5)*.46,-.46,.44,1.42,.085,trim,.07,n=8)
        b.block((i-2.5)*.46,-.46,1.44,.2,.2,.06,trim)
    b.block(0,-.25,1.56,2.75,.75,.2,trim)
    polygon(b,[(-1.4,1.66),(1.4,1.66),(0,2.12)],-.66,1.6,trim)
    polygon(b,[(-1.05,1.71),(1.05,1.71),(0,2.03)],-.675,.02,wall)
    b.block(0,.5,2.05,1.7,1.2,.55,wall)
    b.block(0,.5,2.34,1.82,1.32,.08,trim)
    for i in range(5):
        arch(b,(i-2)*.46,-.61,.04,.22,.34,.11,'amber',5)
        b.face([((i-2)*.46+c*.09,-.31,z) for c,z in ((-1,.62),(1,.62),(1,1.2),(-1,1.2))],'honey')
    for i in range(22):
        u = (i-10.5)*.375
        if abs(u) > 1.35:
            y = -.17 if abs(u) > 3.15 else .13
            for z,h in ((.14,.24),(.64,.4),(1.18,.22)):
                b.face([(u+c*.075,y,z+e) for c,e in ((-1,0),(1,0),(1,h),(-1,h))],paint.choice(('honey','cool','smoke','cool','amber')))
    bronze = '46564c'
    for i in range(4):
        x = (i-1.5)*.36
        b.tube((x,.6,2.92),(x,.04,2.98),.135,bronze,.15,7)
        b.tube((x,.1,3.02),(x,-.14,3.38),.115,bronze,.07,6)
        b.tube((x,-.08,3.38),(x,-.3,3.24),.07,bronze,.045,5)
        for y,t in ((.52,.58),(.1,-.02)):
            for c in (-1,1):
                high = c > 0 and y < .2
                b.tube((x+c*.07,y,2.92),(x+c*.07,t-(.12 if high else 0.),2.38+(.18 if high else 0.)),.055,bronze,.035,4)
    b.block(0,1.0,2.74,.66,.46,.4,bronze)
    for c in (-1,1):
        b.tube((c*.34,1.02,2.62),(c*.44,1.02,2.62),.26,bronze,n=10)
    lathe(b,0,1.02,[(2.9,.24),(3.28,.18),(3.62,.2),(3.8,.07),(3.88,.11),(4.05,.06)],bronze,7)
    b.tube((.12,1.,3.62),(.42,.84,4.08),.05,bronze,.035,5)
    b.tube((-.12,1.,3.62),(-.34,.6,3.5),.05,bronze,.035,5)
    return b


def ägidien():
    """St Ägidien, a Gothic hall church without towers under one long roof. Its choir looks east, away to the left."""
    b = city_parts()
    b.block(0,0,1.05,5.2,2.3,2.1,'Elmkalk')
    satteldach(b,5.2,2.3,2.1,1.5,'Domdach','Elmkalk','Werkstein',.08)
    lathe(b,-2.6,0,[(0,1.1),(2.,1.1)],'Elmkalk',10)
    lathe(b,-2.6,0,[(2.,1.18),(3.5,.05)],'Domdach',10)
    b.block(-.4,0,1.05,1.5,3.1,2.1,'Elmkalk')
    satteldach(Plot(b,-.4,0,0.,pi/2),3.1,1.5,2.1,1.35,'Domdach','Elmkalk','Werkstein',.08)
    for i in range(7):
        u = (i-3)*.76
        b.block(u,-1.22,.95,.13,.2,1.9,'Elmkalk')
        if i < 6:
            y = -1.56 if abs(u+.38+.4) < .6 else -1.16
            spitzfenster(b,u+.38,y,.55,.32,1.2,'Domglas')
    w = Plot(b,2.6,0,0.,pi/2)
    spitzfenster(w,0,0,.9,.5,1.5,'Domglas')
    lathe(b,-.4,0,[(3.4,.13),(3.8,.13),(3.82,.17),(4.7,.01)],'copper',6)
    return b


def rizzi():
    """James Rizzi's nine leaning, laughing houses in the Magni quarter."""
    b = city_parts()
    for i,(tone,h) in enumerate((('e8b23a',1.5),('d9583b',1.9),('4f9ac4',1.35),('e98fa6',1.75),('6fae5c',2.1),('f0d24e',1.5),('8a6bb0',1.8))):
        x = (i-3)*.52
        b.block(x,0,h/2,.52,.9,h,tone)
        b.block(x,0,h+.03,.56,.96,.06,('d9583b','4f9ac4','f0d24e')[i%3])
        for z in (.35,.85,1.35):
            if z < h-.15:
                for c in (-1,1):
                    b.face([(x+c*.13+t*.07,-.465,z+e) for t,e in ((-1,-.08),(1,-.08),(1,.1),(-1,.1))],('honey','white','amber')[(i+int(z*2))%3])
    return b


# The Oker rings the old town in two arms. The western one comes into the picture on the right, brought in a little.
oker = [(44.,-14.),(34.,-3.),(27.6,4.6),(23.4,11.6),(20.6,19.),(18.4,26.),(15.6,32.),(12.,36.)]


def ufer(x, d):
    """Signed distance to the middle of the river, positive on its far bank."""
    best = 99.
    for (a,b),(A,D) in zip(oker,oker[1:]):
        L = hypot(A-a,D-b)
        t = ((x-a)*(A-a)+(d-b)*(D-b))/L**2
        o = ((x-a)*(D-b)-(d-b)*(A-a))/L
        e = hypot(x-a-min(1.,max(0.,t))*(A-a),d-b-min(1.,max(0.,t))*(D-b))
        if e < abs(best):
            best = e if o > 0 else -e
    return best


def frei(x, d):
    """The far city begins behind the castle, the cathedral and the last street of the old town, on both sides of the river."""
    if -6.4 < ufer(x,d) < 4.4+4.2*min(1.,max(0.,(21.-d)/7.)):
        return False
    x, d = x-ecke[0], d-ecke[1]
    a, b = x*süd[0]+d*süd[1], x*west[0]+d*west[1]
    return b < -30. or a > 14.6 or (a > 8. and b < -19.)


def viertel(x, d):
    """Old streets inside the green ring on the former ramparts, then tenements and villas, and at last the fields."""
    r = town.rng.random()
    ring = hypot(x,d*1.02)
    if 48. < ring < 56. and x < 12.:
        return 'park'
    if ring < 49.:
        return 'old' if r < .58 else 'quarter' if r < .93 or ring < 26. else 'park'
    if d < 68.:
        return 'quarter' if r < .58 else 'villas' if r < .84 else 'park' if r < .94 else 'industry'
    return 'field' if r < .55 else 'copse' if r < .75 else 'village' if r < .88 else 'villas'


town.put(schloss(),*town.spot(-7.7,.4515),radians(50),name='Schloss',scale=1.2,flood=.5,haze=.04)
town.reserve(-8.4,28.5,11.4,24.)  # nothing may hide the palace and the Magni quarter behind the town hall
town.reserve(-7.2,39.8,13.,6.,radians(50))
for x,d in ((-13.6,27.),(-13.2,30.),(-12.9,33.),(-12.6,36.),(-14.2,24.),(-14.,21.),(-6.2,33.),(-5.6,30.5)):
    town.tree(x,d,.62)
town.put(rizzi(),*town.spot(-3.1,.461),radians(38),name='Rizzi-Haus',scale=.62,haze=.04)
town.put(bd.church(4.4,2,wall='sandstone',trim='stone',head='pyramid',cap='slate',roof='redtile'),*town.spot(-2.75,.4465),radians(50),
         name='St. Magni',flood=.3,haze=.1)
town.put(bd.church(5.4,1,wall='sandstone',trim='stone',head='spire',cap='copper',roof='slate',pointed=True),*town.spot(-13.2,.437),.6,
         name='St. Johannis',flood=.3,haze=.14)
x, d = town.spot(12.6,.457)
town.put(ägidien(),x,d,radians(-40),name='St. Ägidien',scale=1.08,flood=.35,haze=.05)
town.reserve(x-1.9,d-2.4,7.,3.4,radians(-40))
town.put(bd.skyscraper(4.6,1.2,1.2,style='ribbon',crown='mast',tone='cfd3d2',pitch=.3,storey=.32),*town.spot(-1.1,.428),.3,name='Postturm',haze=.22)
town.put(bd.skyscraper(5.,1.5,1.,style='glass',crown='slope',pitch=.3,storey=.32),*town.spot(-2.2,.4265),.5,name='BraWoPark',haze=.24)
for u,h in ((1.,3.2),(1.7,2.7)):
    town.put(bd.skyscraper(h,1.3,.7,style='slab',tone='d6d1c6',pitch=.3,storey=.32),*town.spot(u,.4285),.25,name='Atrium',haze=.22)
town.put(bd.skyscraper(3.6,1.1,1.1,style='stone',tone='b9b3a8',pitch=.3,storey=.32),*town.spot(10.1,.4275),.4,name='Ring-Center',haze=.24)
town.put(bd.chimney(4.8,bands=None,tone='b0604a',steam=1.5),*town.spot(15.9,.4305),name='Hofbrauhaus Wolters',haze=.2)
town.put(bd.hall(3.4,2.4,1.5,naves=2,wall='redbrick'),*town.spot(16.6,.432),.3,name='Brauerei',haze=.18)
town.put(bd.tower(3.6,.9,wall='redbrick',head='tent',cap='copper',sides=16,top=1.4,storeys=3,clock=False),*town.spot(-20.2,.4285),.2,
         name='Wasserturm Giersberg',haze=.2)
town.fill(viertel,roofs=('a3523c','8f4736','b8664a','6b625e','a85a42','7d4032','5d5f66'),
          walls=('efe4cf','e4d3b0','f3ead9','d9d3c8','d8b48c','ead9c6','c9c6c0'),roof=('gable','gable','hip','flat'),
          where=frei,lamps=5,lit=.34,glow=1.1,leafy=1.6,parks=0.,squares=.02)


group('17  •  Oker')


def boden(x, d):
    return 0. if d < 14. else town.ground(x,d)+.03


def lauf(steps=54):
    """Points along the river with the direction across it."""
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(oker,oker[1:])]
    whole = sum(L for *_,L in legs)
    def at(t):
        for a,b,L in legs:
            if t <= L or b is legs[-1][1]:
                return a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L
            t -= L
    smooth = []
    for i in range(steps+1):
        t = whole*i/steps
        near = [at(min(whole,max(0.,t+e))) for e in (-3.,-1.5,0.,1.5,3.)]
        smooth.append((sum(x for x,_ in near)/5,sum(d for _,d in near)/5))
    out = []
    for i,(x,d) in enumerate(smooth):
        (a,b), (A,D) = smooth[max(0,i-1)], smooth[min(steps,i+1)]
        L = hypot(A-a,D-b)
        out.append((x,d,(D-b)/L,-(A-a)/L))
    return out


def streifen(b, rows, m):
    """A strip along the river. rows are (offset, height) across it, from the near bank to the far one."""
    way = lauf()
    for (x,d,u,v),(X,D,U,V) in zip(way,way[1:]):
        for (o,h),(q,k) in zip(rows,rows[1:]):
            pts = [(x+u*o,d+v*o,h),(x+u*q,d+v*q,k),(X+U*q,D+V*q,k),(X+U*o,D+V*o,h)]
            b.face([(x,d,boden(x,d)+z) for x,d,z in pts],m)


p = city_parts()
streifen(p,[(-10.,-.12),(-6.1,-.08),(-6.,.02),(-4.6,.06),(-3.2,.09),(-2.3,.1),(-1.8,.07),(-1.45,-.02)],'Rasen')
streifen(p,[(1.45,-.02),(1.8,.07),(2.3,.1),(3.2,.09),(4.4,.05),(9.6,.02),(9.7,-.08),(14.,-.12)],'Rasen')
p.draw('Bank • Oker',0,0,0)
p = city_parts()
streifen(p,[(-3.5,.1),(-3.05,.108)],'Platten')
p.draw('Uferweg',0,0,0)
wasser = material('Fjord').node_tree.nodes['Principled BSDF']
ramp = wasser.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2f5f6b'), color('6d9aa0')
p = city_parts()
streifen(p,[(-1.6,.03),(-.8,.03),(0.,.03),(.8,.03),(1.6,.03)],'Fjord')
p.draw('Oker',0,0,0)


def steg(p, i, long=2.5, wide=.62, rise=.62):
    """A footbridge in one flat arch."""
    x, d, u, v = lauf()[i]
    q = Plot(p,x,d,boden(x,d)+.08,atan2(v,u))
    h = lambda t: rise*(1-t*t)
    for k in range(12):
        a, b = -1+k/6, -1+(k+1)/6
        q.face([(a*long,-wide/2,h(a)+.1),(b*long,-wide/2,h(b)+.1),(b*long,wide/2,h(b)+.1),(a*long,wide/2,h(a)+.1)],'Platten')
        for s in (-1,1):
            side = [(a*long,s*wide/2,h(a)*.86-.16),(b*long,s*wide/2,h(b)*.86-.16),(b*long,s*wide/2,h(b)+.1),(a*long,s*wide/2,h(a)+.1)]
            q.face(side if s < 0 else side[::-1],'Werkstein')
            q.tube((a*long,s*wide/2,h(a)+.4),(b*long,s*wide/2,h(b)+.4),.022,'Eisen',n=4)
            q.vertical(a*long,s*wide/2,h(a)+.08,h(a)+.4,.016,'Eisen',n=4)


def kahn(p, i, o, m, turn=0.):
    """A rowing boat with two people in it."""
    x, d, u, v = lauf()[i]
    q = Plot(p,x+u*o,d+v*o,boden(x,d)+.03,atan2(-u,v)+turn)
    rings(q,[[(e*.62*k,c*.2*k,z) for e,c in ((-1,0),(-.55,-.9),(.4,-1),(1,0),(.4,1),(-.55,.9))] for z,k in ((0.,.78),(.13,1.),(.13,.88),(.06,.8))],m)
    for e in (-.22,.22):
        q.vertical(e,0,.05,.3,.055,summer[i%len(summer)],.045,n=6)
        q.vertical(e,0,.3,.41,.045,'c1845a',.04,n=6)


group('18  •  Harz und Elm')
bd.air(day='9dbce0',evening='b3a4bf')
horizont = .4105
bd.plain('Feldmark',77,near=104.,far=172.,level=town.base(104.)-.05,top=horizont,haze=(.2,.4),paint=60.,shrink=.3,woods=.1,villages=.07,leafy=.7,
         crops=('8a9a54','d9bd62','b9ab55','7c964c','e0cb80','a08a5c'))
# The Harz rises in two steps from this side: the wooded northern rim, and the high ground with the Brocken behind it.
harz = bd.hills('Harz',[(-34,.3),(-16,.35),(-11,.55),(-7,.95),(-4.4,1.2),(-2.4,1.7),(-.6,1.95),(.8,2.35),(2.2,2.8),(3.3,2.95),(4.5,2.75),(6,2.25),(7.6,2.15),
    (9,2.3),(10.4,2.),(12.6,1.8),(15,1.9),(18,1.5),(23,1.25),(34,.95)],d=206.,foot=horizont-.001,haze=.46,sky=.08,mist=.1,seed=5,detail=.8,rugged=.34,canopy=.03,
    woods=('45597a','6a7f98'))
bd.hills('Harzrand',[(-34,.2),(-13,.25),(-9,.5),(-6.4,.62),(-4,.95),(-2,1.05),(0,1.3),(1.8,1.15),(3.6,1.4),(5.6,1.25),(7.4,1.5),(9.6,1.3),(12,1.45),(15,1.15),
    (19,1.),(24,.8),(34,.6)],d=194.,foot=horizont-.001,haze=.34,mist=.1,seed=14,detail=.8,rugged=.32,canopy=.05,lights=20,woods=('3f5a5e','64806f'))
bd.hills('Elm',[(-40,1.2),(-24,1.35),(-19,1.4),(-14,1.25),(-9,1.),(-5,.65),(0,.3),(6,.4),(11,.7),(15,.55),(22,.8),(40,.7)],d=182.,foot=horizont-.001,
         haze=.2,seed=9,canopy=.1,lights=30,woods=('38543f','627a4c'))
bd.put(bd.tv_tower(2.4,pod=.42,wide=1.3,mast='c8503c'),'Brocken',*harz.crest(3.2),.2,haze=.26,paint=True)


group('19  •  Linden')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(1166)
linde, ahorn, kastanie = (0,1,2,3), (9,10,2,6), (0,5,1,10)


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


def baum(x, d, h, spread=1., shade=linde, sprigs=18, n=9, leaf=1., z=0.):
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


def pflanzung():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


# Every courtyard has its trees on a bit of lawn
höfe = city_parts()
for a0,a1,b0,b1,count in ((.4,13.6,5.9,14.,3),(-12.,-2.1,0.,14.,5),(-12.,-2.6,-14.4,-2.7,4),(.4,13.8,16.2,30.,6),(-12.,-2.,16.2,30.,5),(-12.,-2.6,-27.,-16.8,4),
                          (-26.,-14.3,-14.4,-2.7,5),(-26.,-14.3,0.,14.,6),(-26.,-14.3,16.2,30.,6),(-40.,-28.3,0.,14.,6),(-40.,-28.3,-14.4,-2.7,5),
                          (-40.,-28.3,16.2,30.,6),(-12.,-2.,32.2,46.,5),(-26.,-14.3,32.2,46.,4),(-54.,-42.4,0.,14.,5),(-54.,-42.4,-14.4,-2.7,4),(-26.,-14.3,-27.,-16.8,4)):
    höfe.face([(*ort(a,b),.02) for a,b in ((a0+2.4,b0+2.4),(a0+2.4,b1-2.4),(a1-2.4,b1-2.4),(a1-2.4,b0+2.4))][::-1],'Rasen')
    placed = 0
    for _ in range(90):
        a, b = wood.uniform(a0+2.6,a1-2.6), wood.uniform(b0+2.6,b1-2.6)
        x, d = ort(a,b)
        if placed == count or abs(x) > 28.+.12*d or d < -60.:
            continue
        if plots.fits(x,d,1.5,1.5):
            plots.reserve(x,d,1.5,1.5,fixed=True)
            baum(x,d,wood.uniform(1.9,2.7),wood.uniform(.9,1.1),wood.choice((linde,linde,ahorn,kastanie)))
            placed += 1
    if placed:
        pflanzung()
höfe.draw('Field • Höfe',0,0,0)
# The small square west of the cathedral
placed = [(28.4,14.8),(30.2,13.2)]
for x,d in placed:
    baum(x,d,2.3,1.1,linde,z=boden(x,d))
for _ in range(300):
    x, d = wood.uniform(12.6,19.),wood.uniform(-3.4,4.6)
    if len(placed) < 10 and plots.fits(x,d,1.4,1.4) and town.plots.fits(x,d,1.3,1.3) and all(hypot(x-a,d-b) > 1.5 for a,b in placed):
        placed.append((x,d))
        baum(x,d,wood.uniform(1.7,2.1),1.05,linde)
pflanzung()
for x,d,h in ((-7.6,-56.6,4.6),(8.9,-57.4,5.),(-15.8,-56.6,4.8),(16.4,-55.4,4.4)):
    baum(x,d,h,1.05,wood.choice((linde,kastanie)),40,18,.66)
pflanzung()
# The banks of the Oker, and the lime trees between the castle and the town hall
way = lauf()
for _ in range(400):
    x, d, u, v = wood.choice(way)
    o = wood.choice((-1.,-1.,1.4))*wood.uniform(2.2,5.8)
    x, d = x+u*o, d+v*o
    if (o < 4.4 or d < 13.) and abs(x) < 25.+.12*d and d < 31. and plots.fits(x,d,1.5,1.5):
        plots.reserve(x,d,1.5,1.5,fixed=True)
        baum(x,d,wood.uniform(1.8,2.6),1.1,wood.choice((linde,ahorn,kastanie)),z=boden(x,d))
pflanzung()
for x,d,h in ((-12.6,2.6,2.2),(-14.4,4.4,2.3),(-16.2,6.2,2.2),(-14.2,1.2,2.),(-16.,3.,2.3),(-17.8,4.8,2.1),(-11.4,.4,1.9),(-18.4,2.2,2.),(-19.6,6.8,2.2)):
    if plots.fits(x,d,1.,1.):
        baum(x,d,h,1.05,wood.choice((linde,kastanie)))
        plots.reserve(x,d,1.,1.,fixed=True)
pflanzung()


group('20  •  Menschen und Licht')
r = Random(1978)


def ringsum(a0, a1, b0, b1, count, z=.0, sizes=(1,2,2,3)):
    """Walkers on a stretch of the grid, clear of the walls."""
    spots = []
    for _ in range(9*count):
        x, d = ort(r.uniform(a0,a1),r.uniform(b0,b1))
        if len(spots) < count and plots.fits(x,d,.5,.5) and abs(x) < 26.+.12*d:
            spots.append((x,d,z,r.choice(sizes)))
    return spots


walks = ringsum(.8,12.8,-12.4,-.6,52,.03)
walks += ringsum(-26.,0.,-2.1,-.4,34)+ringsum(-1.8,-.2,.4,24.,26)+ringsum(-26.,13.,14.5,15.8,24)+ringsum(-14.,-12.4,-26.,40.,30)
walks += ringsum(0.,14.,4.4,5.5,8)+ringsum(-28.,-26.4,-14.,32.,16)+ringsum(-26.,0.,-16.4,-14.8,12)+ringsum(-1.8,4.,-27.,-14.,14)
walks += ringsum(-40.,-28.4,-2.1,-.4,10)
walks += [(x,d,0.,r.choice((1,2,2,3))) for x,d in ((r.uniform(12.4,18.6),r.uniform(-3.2,4.4)) for _ in range(40))
          if plots.fits(x,d,.5,.5) and town.plots.fits(x,d,.5,.5)][:14]
walks += [(x,d,0.,r.choice((1,2,2,3))) for x,d in ((r.uniform(-19.,-11.),r.uniform(1.,9.)) for _ in range(40))
          if plots.fits(x,d,.5,.5) and town.plots.fits(x,d,.5,.5)][:14]
strollers('Braunschweiger',9,walks,summer,.36)
for x,d,turn,tone in ((-10.8,6.2,.85,'9d2f2a'),(-12.2,7.6,.9,'d9dcdd'),(-15.2,8.6,2.4,'32517a'),(-19.4,4.4,.86,'c9c4b8'),(-21.,.2,.87,'3a4046'),(-13.6,-1.,.87,'b8bcc0')):
    if plots.fits(x,d,1.2,.6,turn):
        saloon('Auto',x,d,.01,1.15,turn,tone)

glows = []
p = city_parts()


def leuchte(x, d, h=1.15, k=1., z=0., lift=.06):
    """A lantern on the kerb."""
    if not plots.fits(x,d,.1,.1) or abs(x) > 26.+.12*d or d < -58.:
        return
    p.vertical(x,d,z,z+h-.16,.024,'Eisen',.016,n=6)
    p.vertical(x,d,z,z+.1,.045,'Eisen',n=6)
    p.vertical(x,d,z+h-.16,z+h-.02,.05,'Leuchte',.075,n=6)
    p.vertical(x,d,z+h-.02,z+h+.05,.085,'Eisen',.02,n=6)
    if k:
        glows.append(((x,d,z+h+lift),k))


for a,b in ((.6,-3.6),(.6,-8.2),(.6,-12.2),(4.6,-.5),(9.4,-.5),(13.1,-2.4),(12.9,-6.8),(12.6,-11.),(5.2,-10.2),(7.2,-4.2)):
    leuchte(*ort(a,b),1.2,.6,.03,-.1)
for i in range(11):
    # The third one stands close under a low eave.
    leuchte(*ort(-2.6-3.6*i,-.4 if i%2 else -2.3),k=.4 if i == 2 else 1. if i < 8 else 0.)
for i,b in enumerate((3.,7.,11.,15.1,20.,25.)):
    leuchte(*ort(-.4 if i%2 else -1.7,b),k=1. if i < 5 else 0.)
for i,b in enumerate((-25.,-21.,-15.6,-10.6,-6.,4.,8.5,13.,18.5,23.,28.,33.)):
    leuchte(*ort(-12.4 if i%2 else -13.8,b),k=1. if 1 < i < 11 else 0.)
for i,a in enumerate((-37.,-32.,-24.,-20.,-17.,-9.,-5.,3.5,8.,12.)):
    leuchte(*ort(a,14.5 if i%2 else 15.8),k=1. if i > 1 else 0.)
for a,b in ((1.6,-15.4),(2.6,-19.),(1.8,-23.),(-4.,-15.8),(-8.5,-15.2),(3.,4.9),(8.,4.9),(12.4,4.9),(-20.,-15.6)):
    leuchte(*ort(a,b))
for i,b in enumerate((-12.,-7.,3.,8.,13.,19.,24.)):
    leuchte(*ort(-26.6 if i%2 else -27.7,b),k=1. if 1 < i < 6 else 0.)
for x,d in ((22.4,8.6),(25.4,3.2),(20.2,14.6),(-13.4,2.2),(-15.4,5.4),(-17.6,8.)):
    leuchte(x,d,z=boden(x,d))
p.draw('Laternen',0,0,0)
p = city_parts()
for i,o,m in ((17,-.5,'b8402f'),(21,.45,'efe5d1'),(24,-.3,'3f6f62'),(28,.3,'d8a13c'),(32,-.3,'efe5d1')):
    kahn(p,i,o,m,r.uniform(-.2,.2))
p.draw('Boote',0,0,0)
p = city_parts()
steg(p,27)
p.draw('Steg',0,0,0)
for (x,d,z),k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),76.*k,.16,'ffb868')
# Floodlights on the castle, the long flank and the west front of the cathedral, the lion and the tower of the town hall.
# Those of the square hang as high as the eaves, low ones would burn spots into the paving.
for (x,d,z),(a,b,c),watts in (((-1.4,-4.4,2.4),(-5.6,1.4,1.5),175.),((.2,1.4,1.3),(-3.2,3.6,1.6),90.),((-10.6,-4.4,2.4),(-8.2,.4,1.9),90.),
                              ((-1.4,1.6,2.4),(1.,7.,1.8),150.),((3.4,-3.,2.4),(4.8,3.4,1.8),210.),((12.6,-3.4,3.4),(9.4,2.8,4.6),330.),
                              ((6.4,-1.8,5.2),(7.,2.2,9.2),110.),((12.6,.2,6.4),(9.5,4.2,9.6),110.),((-1.4,-4.6,2.6),(.1,-1.6,1.9),60.),
                              ((-3.6,11.6,3.4),(-5.4,13.6,6.4),70.),((-7.,10.8,3.6),(-6.2,13.4,6.4),50.)):
    lamp('Strahler',xyz(x,d,z),watts,.35,'ffd3a0',xyz(a,b,c))
