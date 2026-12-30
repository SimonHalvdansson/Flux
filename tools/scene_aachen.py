"""Aachen. The cathedral from the north-north-east over the town hall and the Katschhof, below the Aachen Forest."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16.5, 215., 6.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

plots = Plots()
paint = Random(814)

for name,tone,shade in (
        ('Putz weiß','f6efe0','dccfb8'), ('Putz creme','f1dfb6','d4bb89'), ('Putz ocker','e6be7c','c2935a'),
        ('Putz rosa','dda892','b98270'), ('Putz grau','cfcac1','aaa298'), ('Putz blau','b9c6cc','90a1aa'),
        ('Putz grün','c3ccb0','9aa687'),
        ('Pflaster','92887d','726a62'), ('Platten','baae9d','988c7c'), ('Band','938a7e','756d63'),
        ('Asphalt','6f6d70','57555a'), ('Rasen','7f9a4b','587239')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Chorstein','e0cda9','b39c78'), ('Bruchstein','bfae92','8a7a64'), ('Turmstein','d3c1a0','a08c70'),
                        ('Rathausstein','cdbb9c','99866c'), ('Blaustein','a3a9ad','7b8289'), ('Maßwerk','f2e8d4','d3c4a8')):
    surface(name,tone,.72,texture=(shade,(2.6,2.8,3.1),.013))
for name in ('Chorstein','Bruchstein','Turmstein','Rathausstein'):
    city_bond(material(name),course=.13)
city_bond(surface('Ziegel','a8604c',.76,texture=('7f4335',(2.1,2.3,2.6),.012)),course=.1)
city_bond(surface('Ziegel dunkel','86503f',.76,texture=('633a30',(2.1,2.3,2.6),.012)),course=.1)
for name,tone,shade in (('Schiefer','5b6673','3d4754'), ('Schiefer dunkel','4b5460','323a45'), ('Schiefer hell','737d88','535d69'),
                        ('Pfanne rot','a35e48','734234'), ('Pfanne braun','7f5344','573930'), ('Pfanne grau','6b6765','4b4846')):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.018)),course=.11)
surface('Blei','a9b1b6',.46,.35,('7e888f',(2.2,2.4,.9),.01))
surface('Kupfer','8fb8a4',.5,.2,('5b8878',(3.1,3.3,1.4),.012))
surface('Bronze','6d6a4e',.42,.5,('3f402f',(3.,3.,2.),.012))
surface('Gold','edbd5a',.3,.65)
surface('Eisen','30363c',.45,.35)
surface('Holz','7a4a31',.6,texture=('4b2b1e',(4.,4.,.6),.012))
surface('Tuch','fbf3e0',.7)
surface('Leuchte','ffe6b0',.3,glow=5.4)
for name,tone,shine,glow in (('Glas blau','2d3d5c','4a70c4',1.1), ('Glas tief','263149','2f4f9c',1.), ('Glas rot','4e343d','c04a3c',1.2),
                              ('Glas gold','5f5340','ffbe66',2.2), ('Glas hell','4d5d6f','c4d4ee',.9),
                              ('Glas saal','343a45','ffc67c',1.6), ('Glas saal blass','28303b','ffd9a0',1.1)):
    glass = surface(name,tone,.22,.25).node_tree.nodes['Principled BSDF']
    glass.inputs['Emission Color'].default_value = color(shine)
    for frame,phase in moments:
        share = (dict(night=1.25,dusk=1.,dawn=.35,day=.03,evening=.1) if 'saal' in name else
                 dict(night=.72,dusk=.62,dawn=.32,day=.03,evening=.2))[phase]
        key(glass.inputs['Emission Strength'],'default_value',glow*share,frame)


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


# The palace of Charlemagne lies square to the compass. In its frame u runs west and v south, in real
# metres from the middle of the octagon. The camera looks to 195 degrees, so west is on the right.
scale, turn, home = .19, .26, (-.2,0.)


def pfalz(p):
    return Plot(p,*home,0.,turn,scale)


def at(u, v):
    """Scene position (x, d) of a point in the frame of the palace."""
    c, s = cos(turn)*scale, sin(turn)*scale
    return home[0]+c*u-s*v, home[1]+s*u+c*v


group('10  •  Boden')
p = city_parts()
for i in range(26):
    for j in range(23):
        x, d = -65.+5*i, -82.+4*j
        p.face([(x,d,0.),(x+5,d,0.),(x+5,d+4,0.),(x,d+4,0.)],'Pflaster')
p.draw('Road bed',0,0,0)
p = city_parts()
q = pfalz(p)
q.face([(-18,-134,.25),(20,-134,.25),(20,-36,.25),(-18,-36,.25)],'Platten')
p.draw('Katschhof',0,0,0)


group('11  •  Dom')


def ngon(n, r, phase=0., cu=0., cv=0.):
    return [(cu+r*cos(phase+2*pi*i/n),cv+r*sin(phase+2*pi*i/n)) for i in range(n)]


def loft(q, rows, m, caps=True):
    """rows are (outline, z), outlines counterclockwise from above."""
    rings(q,[[(u,v,z) for u,v in o] for o,z in rows],m,caps)


def seite(q, a, b):
    """The axes of a wall from a to b, which runs counterclockwise: u along it, -v outwards. Returns its length too."""
    return Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0])), hypot(b[0]-a[0],b[1]-a[1])


def spitz(w, n=6):
    """Half a pointed arch of width w: (x, z) from the left springing to the apex."""
    return [(w/2+w*cos(pi-i*pi/3/n),w*sin(pi-i*pi/3/n)) for i in range(n+1)]


def bogen(f, u, y, w, z, t, dep, m, n=6):
    """The moulding of a pointed arch, t wide, that springs at z."""
    a, b = spitz(w,n), spitz(w+2*t,n)
    for s in (-1,1):
        for (x0,z0),(x1,z1),(X0,Z0),(X1,Z1) in zip(a,a[1:],b,b[1:]):
            front = [(u+s*-x0,y,z+z0),(u+s*-X0,y,z+Z0),(u+s*-X1,y,z+Z1),(u+s*-x1,y,z+z1)]
            f.face(front if s > 0 else front[::-1],m)
            soffit = [(u+s*-x0,y,z+z0),(u+s*-x1,y,z+z1),(u+s*-x1,y+dep,z+z1),(u+s*-x0,y+dep,z+z0)]
            f.face(soffit if s > 0 else soffit[::-1],m)


def spandrel(f, u, y, w, z, top, m, n=6):
    """The wall above a pointed opening, up to the level top."""
    a = spitz(w,n)
    for s in (-1,1):
        for (x0,z0),(x1,z1) in zip(a,a[1:]):
            e = [(u+s*-x0,y,top),(u+s*-x1,y,top),(u+s*-x1,y,z+z1),(u+s*-x0,y,z+z0)]
            f.face(e if s > 0 else e[::-1],m)


def lanzette(f, u, y, z0, z1, w, m, n=4):
    """A pointed pane, z1 is the springing."""
    a = spitz(w,n)
    f.face([(u-w/2,y,z0),(u+w/2,y,z0)]+[(u-x,y,z1+z) for x,z in a]+[(u+x,y,z1+z) for x,z in a[-2::-1]],m)


glas = Random(1355)


def farbglas(panes=None):
    return glas.choice(panes or ('Glas blau','Glas tief','Glas blau','Glas tief','Glas blau','Glas tief','Glas blau','Glas rot','Glas rot','Glas rot','Glas hell','Glas gold'))


def masswerk(f, u, y, w, z0, z1, lights, rows, m='Maßwerk', t=.17, deep=.36, panes=None):
    """Stained glass behind mullions and tracery. z1 is the springing of the arch, the glass lies deep behind y."""
    g, k = y+deep, w/lights
    for i in range(lights):
        for j in range(rows):
            a, b, lo, hi = u-w/2+i*k, u-w/2+(i+1)*k, z0+(z1-z0)*j/rows, z0+(z1-z0)*(j+1)/rows
            f.face([(a,g,lo),(b,g,lo),(b,g,hi),(a,g,hi)],farbglas(panes))
    a = spitz(w,5)
    rim = [(u-x,g,z1+z) for x,z in a]+[(u+x,g,z1+z) for x,z in a[-2::-1]]
    for p,q in zip(rim,rim[1:]):
        f.face([(u,g,z1),p,q],farbglas(panes))
    bar = min(.2,.55*deep)
    for i in range(1,lights):
        f.block(u-w/2+i*k,g-bar/2+.01,(z0+z1)/2+.1*w,t,bar-.02,z1-z0+.2*w,m)
    for i in range(lights):
        bogen(f,u-w/2+(i+.5)*k,g-bar,k-t,z1-.45*k,t*.8,bar,m,3)
    r = .235*w
    archivolt(f,u,g-bar-.02,z1+.44*w,r,r,t,bar,m,10,0,2*pi)
    if lights > 3:
        for s in (-1,1):
            archivolt(f,u+s*.24*w,g-bar-.03,z1+.17*w,.14*w,.14*w,t,bar,m,8,0,2*pi)
    for j in range(1,3):
        f.block(u,g-.4*bar,z0+(z1-z0)*j/3,w,.7*bar,t*.7,m)


def strebe(b, w, tiers, m, z=0.):
    """A buttress out of the wall v = 0 with weathered offsets. tiers are (top, depth)."""
    for i,(top,dep) in enumerate(tiers):
        less = tiers[i+1][1] if i+1 < len(tiers) else 0.
        b.block(0,-dep/2,(z+top)/2,w,dep,top-z,m)
        a, h = w/2+.06, 1.3*(dep-less)
        b.add([(-a,-dep-.08,top),(a,-dep-.08,top),(a,-less,top+h),(-a,-less,top+h),(-a,-less,top),(a,-less,top)],
              [(0,1,2,3),(1,5,2),(0,3,4)],'Maßwerk')
        z = top


def fiale(q, u, v, z, h, r, m='Maßwerk'):
    """A pinnacle of height h."""
    q.block(u,v,z+.2*h,2*r,2*r,.4*h,m)
    q.block(u,v,z+.4*h,2.5*r,2.5*r,.07*h,m)
    lathe(q,u,v,[(z+.42*h,1.35*r),(z+.9*h,.28*r),(z+.92*h,.6*r),(z+.955*h,.6*r),(z+h,.05*r)],m,4,pi/4)


def brüstung(f, L, z, h, m='Maßwerk', step=1.05, y=0.):
    """An openwork parapet along a wall."""
    f.block(0,y,z+.08*h,L,.3,.16*h,m)
    f.block(0,y,z+.93*h,L+.1,.36,.14*h,m)
    n = max(1,round(L/step))
    for i in range(n):
        f.block(((i+.5)/n-.5)*L,y,z+.5*h,.2,.2,.8*h,m)


def figur(q, u, v, z, h, m='Maßwerk'):
    """A robed statue on its console."""
    lathe(q,u,v,[(z-.18*h,.05*h),(z-.02*h,.2*h),(z,.2*h)],'Chorstein',6)
    lathe(q,u,v,[(z,.17*h),(z+.55*h,.12*h),(z+.72*h,.16*h),(z+.82*h,.06*h),(z+.9*h,.09*h),(z+h,.03*h)],m,6)


def kreuz(q, u, v, z, h, m='Gold'):
    lathe(q,u,v,[(z,.02*h),(z+.1*h,.11*h),(z+.2*h,.11*h),(z+.3*h,.02*h)],m,7)
    q.block(u,v,z+.62*h,.06*h,.06*h,.76*h,m)
    q.block(u,v,z+.72*h,.42*h,.06*h,.06*h,m)


def grate(q, a, b, r, m='Blei'):
    """The lead roll on a hip or a ridge."""
    q.tube(a,b,r,m,n=4)


def helm(q, u, v, rows, m, sides=8, phase=pi/8, rib=.14):
    """A slated spire with lead on its arrises. rows are (z, radius)."""
    lathe(q,u,v,rows,m,sides,phase)
    for i in range(sides):
        a = phase+2*pi*i/sides
        for (z,r),(Z,R) in zip(rows,rows[1:]):
            grate(q,(u+r*cos(a),v+r*sin(a),z),(u+R*cos(a),v+R*sin(a),Z),rib)


def gaupe(f, u, y, z, w, h, k, wall='Schiefer', roof='Schiefer', pane='cool'):
    """A small gabled dormer on a slope that starts at (y, z) and climbs by k."""
    t = z+h
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,t),(u,y,t+.9*w),(u-w/2,y,t)],wall)
    f.face([(u-.3*w,y-.03,z+.15*h),(u+.3*w,y-.03,z+.15*h),(u+.3*w,y-.03,t),(u,y-.03,t+.35*w),(u-.3*w,y-.03,t)],pane)
    for s in (-1,1):
        e = [(u+s*w/2,y,z),(u+s*w/2,y+h/k,t),(u+s*w/2,y,t)]
        f.face(e if s > 0 else e[::-1],wall)
        e = [(u+s*.6*w,y-.15,t-.1*w),(u+s*.6*w,y+(h-.1*w)/k,t-.1*w),(u,y+(h+.9*w)/k,t+.95*w),(u,y-.15,t+.95*w)]
        f.face(e if s > 0 else e[::-1],roof)


def rundfenster(f, u, y, z, w, h, m='Glas blau', trim='Maßwerk'):
    """A round-arched window in a dressed frame."""
    arch(f,u,y-.03,z,w,h,w/2,'reveal',6)
    arch(f,u,y-.05,z+.12,w-.24,h-.24,w/2-.12,m,6)
    archivolt(f,u,y-.16,z+h-w/2,w/2,w/2,.26,.16,trim,6)
    for s in (-1,1):
        f.block(u+s*(w/2+.13),y-.08,z+(h-w/2)/2,.26,.16,h-w/2,trim)
    f.block(u,y-.12,z-.12,w+.8,.3,.24,trim)
    f.block(u,y-.07,z+.5*h,.1,.06,h*.9,trim)


def chorhalle(q):
    """The Gothic glass house, nine sides of a tetradecagon and two straight bays."""
    cu, r, eave, crest = -33.3, 8.2, 34.4, 47.8
    ring = [(cu+r*cos(a),r*sin(a)) for a in (pi+(i-4.5)*2*pi/14 for i in range(10))]
    walls = [(ring[i],ring[i+1]) for i in range(9)]
    east, south, north = ring[0][0], ring[0][1], ring[-1][1]
    half = (east-13.)/2
    walls += [((east,north),(half,north)),((half,north),(-13.,north)),((-13.,south),(half,south)),((half,south),(east,south))]
    outline = ring+[(-13.,north),(-13.,south)]
    grow = lambda k: [(cu+(u-cu)*(1+k/r) if u < east else u,v*(1+k/r)) for u,v in outline]
    loft(q,[(grow(.35),0.),(grow(.35),5.2),(grow(.0),5.9)],'Chorstein')
    loft(q,[(grow(-.9),5.),(grow(-.9),33.4)],'reveal')
    for a,b in walls:
        f, L = seite(q,a,b)
        w = 6.2 if L > 6 else L-1.15
        lights, rows = (5,15) if w > 5 else (3,15)
        top = 32.
        z1 = top-.95-.866*w
        for s in (-1,1):
            f.block(s*(L+w)/4,.3,19.4,(L-w)/2+.02,.62,27.4,'Chorstein')
            if w > 5:
                f.block(s*(L+w)/4,-.03,19.,.16,.1,24.,'Maßwerk')
        masswerk(f,0,0,w,6.1,z1,lights,rows,t=.17 if lights == 3 else .2)
        spandrel(f,0,0,w,z1,top,'Chorstein')
        bogen(f,0,-.1,w-.1,z1,.3,.3,'Maßwerk')
        f.block(0,.2,6.,L,.6,.35,'Maßwerk')
        f.block(0,.25,33.1,L+.1,.9,2.5,'Chorstein')
        f.block(0,-.15,32.2,L+.2,.4,.3,'Maßwerk')
        f.block(0,-.2,34.3,L+.3,.7,.35,'Maßwerk')
        brüstung(f,L,34.45,1.7)
        # Blind arcade on the plinth
        n = 5 if w > 5 else 2
        for i in range(n):
            lanzette(f,((i+.5)/n-.5)*w,-.38,1.4,3.6,.62*w/n,'reveal',3)
    piers = [(ring[i],pi+(i-4.5)*2*pi/14) for i in range(1,9)]
    piers += [((half,north),-pi/2),((-14.4,north),-pi/2),((half,south),pi/2),(ring[0],pi/2+.14),(ring[9],-pi/2-.14)]
    for (u,v),a in piers:
        b = Plot(q,u,v,0.,a+pi/2)
        strebe(b,1.15,((7.,2.9),(17.6,2.4),(27.,1.9),(33.4,1.4)),'Chorstein')
        figur(b,0,-2.75,13.3,2.9)
        lathe(b,0,-2.6,[(16.6,.55),(17.,.75),(17.5,.6),(19.6,.05)],'Maßwerk',4,pi/4)
        fiale(b,0,-.75,34.,6.4,.52)
        b.tube((0,-1.4,32.6),(0,-3.1,32.9),.16,'Chorstein',.1,n=5)
    # Roof
    e = r-.55
    hip = [(cu+e*cos(a),e*sin(a)) for a in (pi+(i-4.5)*2*pi/14 for i in range(10))]
    n0 = hip[-1][1]
    for (a,b),(c,d) in zip(hip,hip[1:]):
        q.face([(c,d,eave),(a,b,eave),(cu,0,crest)][::-1],'Schiefer')
        grate(q,(c,d,eave),(cu,0,crest),.13)
    # The long slopes, from the first hip to the west gable
    q.face([(hip[-1][0],n0,eave),(-11.5,n0,eave),(-11.5,0,crest),(cu,0,crest)],'Schiefer')
    q.face([(-11.5,-n0,eave),(hip[0][0],-n0,eave),(cu,0,crest),(-11.5,0,crest)],'Schiefer')
    q.face([(-11.5,n0,eave),(-11.5,-n0,eave),(-11.5,0,crest)],'Schiefer dunkel')
    k = (crest-eave)/e
    for s in (-1,1):
        f = Plot(q,0,0,0.,0. if s < 0 else pi)
        for u,t in ((-28.,.2),(-22.4,.2),(-16.8,.2),(-25.2,.52),(-19.6,.52)):
            gaupe(f,u*(1 if s < 0 else -1),-e*(1-t),eave+k*e*t,1.05,1.05,k)
    q.block((cu-11.5)/2,0,crest+.12,cu*-1-11.5,.28,.42,'Blei')
    for i in range(11):
        lathe(q,cu+1.6+2.*i,0,[(crest+.3,.05),(crest+.6,.2),(crest+.95,.03)],'Gold',4)
    kreuz(q,cu,0,crest,5.2)
    # The double eagle on the west gable
    kreuz(q,-11.7,0,crest,2.6)
    for s in (-1,1):
        q.tube((-11.7,0,crest+1.9),(-11.7+s*1.15,0,crest+2.7),.2,'Gold',.06,n=4)


def oktogon(q):
    """Charlemagne's octagon in its ring of sixteen sides, under the folded baroque dome."""
    r16, r8 = 16.6, 9.69
    wall = ngon(16,r16,pi/16)
    loft(q,[(wall,0.),(wall,16.8)],'Bruchstein')
    for z,h,o in ((8.4,.5,.22),(16.5,.8,.45)):
        loft(q,[(ngon(16,r16+o*.4,pi/16),z-h),(ngon(16,r16+o,pi/16),z-.2),(ngon(16,r16+o,pi/16),z)],'Turmstein')
    loft(q,[(ngon(16,r16+.55,pi/16),16.8),(ngon(16,r16+.55,pi/16),17.05),(ngon(16,9.5,pi/16),20.9)],'Blei')
    for i in range(16):
        a = pi/16+2*pi*i/16
        b = Plot(q,r16*cos(a),r16*sin(a),0.,a+pi/2)
        b.block(0,.05,8.3,1.1,.5,16.6,'Turmstein')
        grate(q,((r16+.55)*cos(a),(r16+.55)*sin(a),17.1),(9.5*cos(a),9.5*sin(a),20.95),.16)
        f, L = seite(q,wall[i],wall[(i+1)%16])
        rundfenster(f,0,0,3.,1.5,3.1)
        rundfenster(f,0,0,10.,2.3,4.7)
    drum = ngon(8,r8,pi/8)
    loft(q,[(drum,16.),(drum,33.)],'Bruchstein')
    for z,h,o in ((21.6,.4,.2),(28.7,.8,.5),(32.5,.35,.3)):
        loft(q,[(ngon(8,r8+.4*o,pi/8),z-h),(ngon(8,r8+o,pi/8),z-.15),(ngon(8,r8+o,pi/8),z)],'Turmstein')
    for i in range(8):
        a = pi/8+i*pi/4
        for s in (-1,1):
            b = Plot(q,r8*cos(a),r8*sin(a),0.,a+pi/2+s*pi/8)
            b.block(s*.62,-.04,24.9,.95,.44,6.8,'Turmstein')
            b.block(s*.62,-.12,28.1,1.15,.5,.5,'Maßwerk')
        f, L = seite(q,drum[i],drum[(i+1)%8])
        rundfenster(f,0,0,21.7,2.5,5.5)
        for j in range(6):
            u = ((j+.5)/6-.5)*(L-.7)
            arch(f,u,-.04,29.2,.72,2.7,.36,'reveal',5)
            archivolt(f,u,-.2,31.54,.36,.36,.16,.18,'Maßwerk',5)
            for s in (-1,1):
                f.block(u+s*.5,-.1,30.3,.17,.18,2.3,'Maßwerk')
        # The Romanesque gable and the little roof behind it
        g, apex = L/2+.15, 37.6
        polygon(f,[(-g,32.5),(g,32.5),(0,apex)],-.12,.55,'Turmstein')
        for s in (-1,1):
            f.tube((s*(g+.1),.1,32.5),(0,.1,apex+.2),.24,'Maßwerk',n=4)
            e = [(s*(g+.05),.3,32.6),(s*(g-.9),4.4,33.4),(0,4.4,apex+.1),(0,.3,apex+.1)]
            f.face(e if s > 0 else e[::-1],'Blei')
        rundfenster(f,0,-.12,33.4,1.,2.)
        for s in (-1,1):
            arch(f,s*1.35,-.16,33.3,.7,1.3,.35,'reveal',5)
        lathe(f,0,.1,[(apex,.1),(apex+.35,.32),(apex+.7,.32),(apex+1.,.05)],'Maßwerk',6)
    # Sixteen folds: every second point of the ring lies in a valley
    rows = ((32.8,9.),(35.,9.2),(37.4,9.15),(39.6,8.7),(41.4,7.8),(42.9,6.5),(43.9,5.1),(44.6,3.9),(45.1,3.1))
    star = lambda r,z: [(u*k,v*k) for i,(u,v) in enumerate(ngon(32,r)) for k in ((1. if i%2 == 0 else .915+.05*max(0.,(z-40)/5)),)]
    loft(q,[(star(r,z),z) for z,r in rows],'Blei')
    for i in range(16):
        a = 2*pi*i/16
        for (z,r),(Z,R) in zip(rows[1:],rows[2:]):
            grate(q,(r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.16,'Schiefer hell')
    lathe(q,0,0,[(44.9,3.3),(45.4,3.3),(45.6,2.9),(46.2,2.75)],'Blei',8,pi/8)
    lathe(q,0,0,[(46.2,2.5),(50.6,2.5)],'Blei',8,pi/8)
    for i in range(8):
        f = Plot(q,0,0,0.,i*pi/4)
        rundfenster(f,0,-2.31,46.5,1.05,3.5,'Schiefer dunkel','Blei')
    lathe(q,0,0,[(50.5,2.7),(50.8,3.15),(51.2,3.15),(51.7,2.95),(52.6,2.3),(53.3,1.3),(53.9,.6),(55.,.28)],'Blei',8,pi/8)
    kreuz(q,0,0,54.7,4.6)


def turmfenster(f, u, y, z0, z1, w, pane='reveal', lights=2):
    """A pointed belfry opening with two lights and louvres."""
    lanzette(f,u,y-.03,z0,z1,w,pane)
    bogen(f,u,y-.2,w,z1,.28,.2,'Maßwerk',5)
    for s in (-1,1):
        f.block(u+s*(w/2+.14),y-.1,(z0+z1)/2,.28,.2,z1-z0,'Maßwerk')
    for i in range(1,lights):
        f.block(u+(i/lights-.5)*w,y-.09,(z0+z1)/2+.1*w,.18,.14,z1-z0+.2*w,'Maßwerk')
    k = w/lights
    for i in range(lights):
        bogen(f,u+((i+.5)/lights-.5)*w,y-.12,k-.16,z1-.3*k,.14,.1,'Maßwerk',3)
    archivolt(f,u,y-.12,z1+.42*w,.17*w,.17*w,.13,.1,'Maßwerk',8,0,2*pi)
    f.block(u,y-.14,z0-.12,w+.7,.36,.24,'Maßwerk')


def westturm(q):
    """The Carolingian westwork with its two stair towers and the neo-Gothic tower of 1884."""
    cu, a = 20.3, 4.75
    q.block(cu,0,14.,11.,13.,28.,'Bruchstein')
    q.block(cu,0,36.5,2*a,2*a,21.,'Turmstein')
    for k in range(4):
        f = Plot(q,cu,0,0.,k*pi/2)
        for u in (-1.9,1.9):
            turmfenster(f,u,-a,29.2,31.6,1.5,'Glas blau')
        for u in (-1.75,1.75):
            turmfenster(f,u,-a,36.6,42.4,2.2,'reveal')
        for z,o in ((28.2,.35),(35.2,.3),(46.4,.45)):
            f.block(0,-a,z,2*a+.9,2*o,.45,'Maßwerk')
        f.block(0,-a-.15,46.9,2*a+1.3,.9,.5,'Turmstein')
        for i in range(10):
            f.block((i-4.5)*1.02,-a-.3,46.,.34,.4,.7,'Maßwerk')
        brüstung(f,2*a+1.1,47.1,1.6,y=-a-.35)
        c = Plot(q,cu+a*1.414*cos(k*pi/2+pi/4),a*1.414*sin(k*pi/2+pi/4),0.,k*pi/2+pi/4+pi/2)
        strebe(c,1.3,((30.,1.5),(38.,1.1),(45.6,.75)),'Turmstein',26.)
        fiale(c,0,-.35,47.,8.2,.6)
        # Gabled lucarnes at the foot of the spire
        turmfenster(f,0,-3.95,48.6,51.2,1.5,'Schiefer dunkel')
        polygon(f,[(-1.45,48.),(1.45,48.),(1.45,51.4),(0,55.2),(-1.45,51.4)],-3.93,1.6,'Turmstein')
        for s in (-1,1):
            e = [(s*1.6,-4.1,51.2),(s*1.6,-2.2,51.2),(0,-1.4,55.4),(0,-4.1,55.4)]
            f.face(e if s > 0 else e[::-1],'Schiefer')
        gaupe(f,0,-2.35,59.6,.8,.9,6.)
    helm(q,cu,0,[(47.2,4.5),(48.4,4.35),(69.,.16)],'Schiefer')
    kreuz(q,cu,0,68.8,3.2)
    for s in (-1,1):
        v = s*8.4
        lathe(q,cu,v,[(0,3.4),(25.4,3.4)],'Bruchstein',14)
        for z in (9.,17.,25.4):
            lathe(q,cu,v,[(z-.4,3.4),(z-.1,3.75),(z+.1,3.75)],'Turmstein',14)
        lathe(q,cu,v,[(25.4,3.6),(36.2,3.6)],'Turmstein',8,pi/8)
        for k in range(8):
            f = Plot(q,cu,v,0.,k*pi/4)
            if s*cos(k*pi/4) < .8:
                turmfenster(f,0,-3.33,27.2,32.2,1.35,'Glas blau')
                c = Plot(q,cu+3.6*cos(k*pi/4+pi/8),v+3.6*sin(k*pi/4+pi/8),0.,k*pi/4+pi/8+pi/2)
                strebe(c,.6,((34.6,.7),),'Turmstein',25.4)
                fiale(c,0,-.2,35.2,3.6,.3)
            f.block(0,-3.45,36.1,2.9,.5,.4,'Maßwerk')
            brüstung(f,2.75,36.3,1.,step=.7,y=-3.5)
        helm(q,cu,v,[(36.2,3.35),(37.,3.2),(51.2,.1)],'Schiefer',rib=.11)
        kreuz(q,cu,v,50.8,2.2)


def brücke(q):
    """The covered bridge with its tracery galleries between the tower and the drum."""
    u0, u1, b = 8.6, 15.7, 1.9
    L, u = u1-u0, (u0+u1)/2
    q.block(u,0,27.9,L,2*b+.5,.9,'Turmstein')
    q.block(u,0,30.9,L,2*b-.9,5.4,'reveal')
    for s in (-1,1):
        f = Plot(q,u,0,0.,0. if s < 0 else pi)
        for i in range(4):
            x, w = ((i+.5)/4-.5)*L, L/4
            f.block(x-w/2,-b,30.9,.32,.4,5.2,'Maßwerk')
            spandrel(f,x,-b,w-.3,31.4,33.4,'Turmstein',4)
            bogen(f,x,-b-.08,w-.34,31.4,.14,.2,'Maßwerk',4)
            f.block(x,-b+.02,30.4,.13,.14,4.,'Maßwerk')
            f.block(x,-b,29.1,w,.24,1.2,'Maßwerk')
        f.block(L/2,-b,30.9,.32,.4,5.2,'Maßwerk')
        f.block(0,-b-.05,33.6,L+.2,.6,.45,'Maßwerk')
        e = [(-L/2-.3,-b-.35,33.7),(L/2+.3,-b-.35,33.7),(L/2+.3,0,38.2),(-L/2-.3,0,38.2)]
        f.face(e,'Schiefer')
    q.block(u,0,38.25,L+.4,.24,.25,'Blei')


def nikolauskapelle(q):
    """Two chapels in one Gothic hall of blue stone, north of the westwork."""
    v0, v1, eave = -27.6, -14., 16.6
    ring = [(9.,v0),(33.,v0),(33.,v1),(9.,v1),(5.2,v1-3.6),(5.2,v0+3.6)]
    loft(q,[(ring,0.),(ring,eave)],'Blaustein')
    f = Plot(q,21.,v0,0.)
    for i in range(5):
        x = (i-2)*4.8
        g = Plot(f,x,-.3)
        masswerk(g,0,0,3.1,4.6,11.6,3,7,t=.15,deep=.22)
        bogen(g,0,0.,3.05,11.6,.32,.35,'Maßwerk')
        for s in (-1,1):
            g.block(s*1.66,.16,8.1,.26,.34,7.,'Maßwerk')
        g.block(0,.05,4.45,3.9,.6,.3,'Maßwerk')
        strebe(Plot(f,x-2.4,0),1.,((8.,2.),(14.6,1.4)),'Blaustein')
        fiale(f,x-2.4,-.6,15.,4.4,.36)
    strebe(Plot(f,12.,0),1.,((8.,2.),(14.6,1.4)),'Blaustein')
    fiale(f,12.,-.6,15.,4.4,.36)
    for a,b in ((ring[4],ring[5]),(ring[5],ring[0])):
        g, L = seite(q,a,b)
        g = Plot(g,0,-.3)
        w = min(2.6,L-1.9)
        masswerk(g,0,0,w,4.6,14.4-.866*w,2,7,t=.15,deep=.22)
        bogen(g,0,0.,w-.05,14.4-.866*w,.3,.35,'Maßwerk')
        for s in (-1,1):
            g.block(s*(w/2+.12),.16,(19.-.866*w)/2,.26,.34,9.8-.866*w,'Maßwerk')
    for (u,v),a in ((ring[5],pi+.45),(ring[0],-pi/2-.4)):
        b = Plot(q,u,v,0.,a+pi/2)
        strebe(b,.95,((8.,1.8),(14.6,1.2)),'Blaustein')
        fiale(b,0,-.55,15.,4.4,.36)
    big = [(u+(.4 if u > 20 else -.4),v+(.4 if v > -20 else -.4)) for u,v in ring]
    loft(q,[(big,eave-.4),(big,eave)],'Maßwerk')
    m, ridge = (v0+v1)/2, 28.6
    q.face([(*big[0],eave),(*big[1],eave),(31.6,m,ridge),(12.4,m,ridge)],'Schiefer')
    q.face([(*big[2],eave),(*big[3],eave),(12.4,m,ridge),(31.6,m,ridge)],'Schiefer')
    q.face([(*big[1],eave),(*big[2],eave),(31.6,m,ridge)],'Schiefer')
    for a,b in ((big[3],big[4]),(big[4],big[5]),(big[5],big[0])):
        q.face([(*a,eave),(*b,eave),(12.4,m,ridge)],'Schiefer')
        grate(q,(*b,eave),(12.4,m,ridge),.12)
    k = (ridge-eave)/(m-v0)
    for x in (14.,20.,26.):
        gaupe(q,x,v0+1.6,eave+1.6*k,1.3,1.1,k)
    for x in (17.,23.):
        gaupe(q,x,v0+3.7,eave+3.7*k,.9,.8,k)
    q.block(22.,m,ridge+.1,19.4,.24,.34,'Blei')
    kreuz(q,12.4,m,ridge,3.)


def karlskapelle(q):
    """The chapel of St Charles and St Hubert, seven sides and two storeys beside the choir."""
    cu, cv, r, eave = -14.4, -19.4, 6.9, 22.4
    ring = ngon(7,r,-pi/2-pi/7,cu,cv)
    loft(q,[(ring,0.),(ring,eave)],'Chorstein')
    for i in range(7):
        f, L = seite(q,ring[i],ring[(i+1)%7])
        g = Plot(f,0,-.25)
        for z0,z1,rows in ((2.4,7.4,4),(11.4,19.6,7)):
            w = 3.1
            masswerk(g,0,0,w,z0,z1-.866*w,3,rows,t=.15,deep=.18)
            bogen(g,0,0.,w-.05,z1-.866*w,.32,.3,'Maßwerk')
            for s in (-1,1):
                g.block(s*(w/2+.13),.14,(z0+z1-.866*w)/2,.28,.3,z1-z0-.866*w,'Maßwerk')
            g.block(0,.05,z0-.15,w+.9,.55,.3,'Maßwerk')
        f.block(0,-.12,9.6,L,.5,.4,'Maßwerk')
        f.block(0,-.2,eave-.15,L+.3,.7,.5,'Maßwerk')
        polygon(f,[(-1.9,19.7),(1.9,19.7),(0,25.6)],-.42,.3,'Maßwerk')
        polygon(f,[(-1.3,20.),(1.3,20.),(0,24.2)],-.46,.05,'Chorstein')
        brüstung(f,L,eave+.05,1.4,step=.8,y=-.2)
        a = -pi/2-pi/7+2*pi*i/7
        b = Plot(q,*ring[i],0.,a+pi/2)
        strebe(b,1.,((9.4,2.1),(16.4,1.6),(21.8,1.1)),'Chorstein')
        figur(b,0,-1.95,12.4,2.5)
        lathe(b,0,-1.85,[(15.2,.5),(15.6,.65),(17.4,.05)],'Maßwerk',4,pi/4)
        fiale(b,0,-.5,22.,5.4,.42)
    lathe(q,cu,cv,[(eave,r-.5),(34.2,.12)],'Schiefer',7,-pi/2-pi/7)
    for i in range(7):
        a = -pi/2-pi/7+2*pi*i/7
        grate(q,(cu+(r-.5)*cos(a),cv+(r-.5)*sin(a),eave),(cu,cv,34.2),.12)
    kreuz(q,cu,cv,33.8,3.)


def südseite(q):
    """The chapels towards the Münsterplatz. Only their roofs show from here."""
    lathe(q,-18.,15.5,[(0,6.2),(21.,6.2)],'Chorstein',8,pi/8)
    helm(q,-18.,15.5,[(21.,6.4),(31.,.1)],'Schiefer')
    lathe(q,-10.,24.,[(0,5.),(17.,5.)],'Chorstein',6)
    helm(q,-10.,24.,[(17.,5.2),(26.,.1)],'Schiefer',6,0.)
    q.block(21.,20.,9.,11.,14.,18.,'Turmstein')
    frieze(q,21.,20.,[(18.,11.8,14.8),(19.,11.8,14.8),(22.6,7.,9.),(24.4,2.4,3.)],'Schiefer')


p = city_parts()
q = pfalz(p)
oktogon(q)
p.draw('Dom • Oktogon',0,0,0)
p = city_parts()
q = pfalz(p)
chorhalle(q)
karlskapelle(q)
p.draw('Dom • Chorhalle',0,0,0)
p = city_parts()
q = pfalz(p)
westturm(q)
brücke(q)
nikolauskapelle(q)
südseite(q)
p.draw('Dom • Westturm',0,0,0)


group('12  •  Rathaus')


def kreuzfenster(f, u, y, z, w, h, pane, trim='Maßwerk'):
    """A rectangular window with its stone cross."""
    f.face([(u+s*(w/2+.28),y-.03,k) for s,k in ((-1,z-.25),(1,z-.25),(1,z+h+.28),(-1,z+h+.28))],trim)
    f.face([(u+s*w/2,y-.06,k) for s,k in ((-1,z),(1,z),(1,z+h),(-1,z+h))],pane)
    f.block(u,y-.1,z+h/2,.24,.12,h,trim)
    f.block(u,y-.1,z+.62*h,w,.12,.22,trim)
    f.block(u,y-.18,z-.3,w+.9,.4,.22,trim)


def ecktürmchen(q, u, v, z0, z1, r, tip, wall='Rathausstein'):
    """A corbelled octagonal turret under a slate cone."""
    lathe(q,u,v,[(z0-1.8*r,.2*r),(z0,r),(z1,r)],wall,8,pi/8)
    lathe(q,u,v,[(z1-.35,1.05*r),(z1-.1,1.25*r),(z1+.15,1.25*r)],'Maßwerk',8,pi/8)
    for k in range(8):
        f = Plot(q,u,v,0.,k*pi/4)
        f.face([(-.22*r,-.945*r,z1-2.6),(.22*r,-.945*r,z1-2.6),(.22*r,-.945*r,z1-.9),(-.22*r,-.945*r,z1-.9)],'reveal')
    helm(q,u,v,[(z1+.1,1.15*r),(tip,.06)],'Schiefer',rib=.09)
    lathe(q,u,v,[(tip-.2,.05),(tip+.2,.26),(tip+.5,.26),(tip+.9,.04)],'Gold',6)


def laterne(q, u, v, z, r, h, tip, wall='Maßwerk'):
    """The open bell stage on a town hall tower and the spire above it."""
    lathe(q,u,v,[(z-.3,1.2*r),(z,1.42*r),(z+.35,1.42*r)],'Blei',8,pi/8)
    lathe(q,u,v,[(z+.3,.5*r),(z+h,.5*r)],'reveal',8,pi/8)
    for k in range(8):
        a = k*pi/4+pi/8
        q.vertical(u+r*cos(a),v+r*sin(a),z+.3,z+h,.17*r,wall,n=5)
        b = k*pi/4
        lathe(q,u+.78*r*cos(b),v+.78*r*sin(b),[(z+.42*h,.24*r),(z+.5*h,.2*r),(z+.7*h,.1*r)],'Bronze',6)
    lathe(q,u,v,[(z+h-.2,1.15*r),(z+h+.1,1.4*r),(z+h+.4,1.4*r)],'Blei',8,pi/8)
    helm(q,u,v,[(z+h+.4,1.3*r),(z+h+1.8,.86*r),(tip,.08)],'Schiefer',rib=.1)
    lathe(q,u,v,[(tip-.3,.06),(tip+.2,.42),(tip+.8,.42),(tip+1.3,.05)],'Gold',7)
    q.block(u,v,tip+2.,.09,.09,2.,'Gold')
    q.block(u+.55,v,tip+2.5,1.1,.07,.6,'Gold')


def rathaus(q):
    """The Gothic town hall on the walls of Charlemagne's hall. Its show front with the kings looks at the Markt."""
    north, south, wide, eave, crest = -156.5, -135., 47., 24.6, 43.5
    q.block(23.5,(north+south)/2,eave/2,wide,south-north,eave,'Rathausstein')
    f = Plot(q,23.5,north)
    f.block(0,-.12,.8,wide+.3,.5,1.6,'Blaustein')
    n, k = 9, wide/9
    r = Random(1349)
    for i in range(n):
        u = (i-4)*k
        if i == 4:
            lanzette(f,u,-.35,2.4,5.6,2.6,'reveal')
            bogen(f,u,-.6,2.7,5.6,.5,.5,'Maßwerk')
            f.face([(u-.85,-.4,2.4),(u+.85,-.4,2.4),(u+.85,-.4,5.2),(u-.85,-.4,5.2)],'Holz')
            for s in (-1,1):
                f.block(u+s*1.7,-.35,4.,.5,.7,3.4,'Maßwerk')
        else:
            kreuzfenster(f,u,0,2.6,2.5,3.5,r.choice(('honey','cool','cool','amber')))
        kreuzfenster(f,u,0,8.3,2.5,3.7,r.choice(('cool','honey','cool','smoke')))
        g = Plot(f,u,-.3)
        masswerk(g,0,0,2.7,14.2,19.2,2,5,t=.17,deep=.2,panes=('Glas saal','Glas saal blass','Glas saal'))
        bogen(g,0,0,2.65,19.2,.36,.3,'Maßwerk')
        for s in (-1,1):
            g.block(s*1.5,.12,16.7,.34,.3,5.,'Maßwerk')
        g.block(0,0,14.,3.6,.7,.3,'Maßwerk')
        for j in range(3):
            f.block(u+(j-1)*1.25,-.16,23.2,.8,.24,.9,('Gold','Putz rosa','Putz blau')[(i+j)%3])
    for i in range(n+1):
        u = (i-4.5)*k
        f.block(u,-.22,12.2,1.7,.5,24.4,'Rathausstein')
        for z,h in ((3.4,2.7),(8.8,2.9),(15.4,3.2)):
            for s in (-.46,.46):
                figur(f,u+s,-.72,z,h)
                lathe(f,u+s,-.72,[(z+h+.2,.2),(z+h+.5,.42),(z+h+.9,.4),(z+h+2.,.04)],'Maßwerk',4,pi/4)
        fiale(f,u,-.3,24.8,4.6,.42)
    for z,o,t in ((7.2,.6,.35),(13.1,.6,.35),(22.4,.5,.3),(24.5,.9,.5)):
        f.block(0,-.15,z,wide+.6,o,t,'Maßwerk')
    for side,L,y in ((0.,wide,-(south-north)/2),(-pi/2,south-north,-wide/2)):
        g = Plot(q,23.5,(north+south)/2,0.,side)
        g.block(0,y-.1,25.,L+.4,.6,.8,'Rathausstein')
        m = round(L/2.2)
        for i in range(m):
            g.block(((i+.5)/m-.5)*L,y-.1,26.,1.35,.55,1.3,'Rathausstein')
            g.block(((i+.5)/m-.5)*L,y-.1,26.7,1.5,.7,.2,'Maßwerk')
    # The double stair in blue stone
    for s in (-1,1):
        for i in range(9):
            f.block(s*(2.4+.62*i),-2.3,1.2-.133*i,.62,3.6,2.4-.266*i,'Blaustein')
        brüstung(Plot(f,s*2.6,-4.2),5.,1.3,1.1,step=.8)
    f.block(0,-2.3,1.2,4.6,3.6,2.4,'Blaustein')
    # Roof with three rows of dormers
    m, a, e = (north+south)/2, (south-north)/2+.3, 25.2
    p0, p1, p2, p3 = (-.2,north-.3,e),(47.2,north-.3,e),(47.2,south+.3,e),(-.2,south+.3,e)
    r0, r1 = (4.2,m,crest),(42.8,m,crest)
    for o in ([p0,p1,r1,r0],[p2,p3,r0,r1],[p3,p0,r0],[p1,p2,r1]):
        q.face(o,'Schiefer')
    for c,b in ((p0,r0),(p1,r1),(r0,r1),(p3,r0),(p2,r1)):
        grate(q,c,b,.16)
    s = (crest-e)/a
    for t,n,w,h in ((.13,8,2.1,2.),(.42,7,1.5,1.4),(.68,6,1.,.9)):
        for i in range(n):
            x = 23.5+((i+.5)/n-.5)*(wide-8.6*t-3.)
            gaupe(q,x,m-a*(1-t),e+s*a*t,w,h,s,'Maßwerk' if t < .2 else 'Schiefer')
    for x in (12.,35.):
        q.block(x,m+1.2,crest+.6,1.5,1.1,4.,'Ziegel dunkel')
        q.block(x,m+1.2,crest+2.7,1.8,1.4,.35,'Blaustein')
    for i in range(13):
        lathe(q,6.+2.9*i,m,[(crest,.05),(crest+.5,.24),(crest+1.1,.03)],'Gold',4)
    for u,z in ((-.2,29.5),(47.2,29.5)):
        ecktürmchen(q,u,north-.1,21.,z,1.5,37.)


def granusturm(q):
    """The eastern tower, Carolingian up to twenty metres."""
    u, v, a = -5.4, -141., 4.7
    q.block(u,v,10.,2*a,2*a,20.,'Bruchstein')
    q.block(u,v,27.,2*a-.2,2*a-.2,14.4,'Rathausstein')
    for k in (0.,-pi/2):
        f = Plot(q,u,v,0.,k)
        for z,t in ((20.2,.5),(26.9,.35),(33.7,.8)):
            f.block(0,-a,z-.01*(k < 0),2*a+.5,.6,t,'Maßwerk')
        for x,z in ((-1.8,5.),(1.6,9.5),(-1.4,14.2)):
            lanzette(f,x,-a-.04,z,z+1.5,.8,'reveal')
            bogen(f,x,-a-.12,.8,z+1.5,.2,.1,'Maßwerk',3)
        for x in (-2.2,2.2):
            turmfenster(f,x,-a+.08,21.6,24.4,1.5,'cool')
            turmfenster(f,x,-a+.08,28.,31.2,1.5,'reveal')
        brüstung(f,2*a-2.2,34.1,1.7,y=-a+.1)
        g, k2 = Plot(f,0,0), 2.55
        gaupe(f,0,-3.8,35.9,2.2,2.2,k2,'Maßwerk')
        gaupe(f,0,-2.75,42.2,1.2,1.2,3.6)
    for s in (-1,1):
        for t in (-1,1):
            ecktürmchen(q,u+s*(a-.2),v+t*(a-.2),30.4,37.4,1.35,45.)
    rows = ((34.2,4.4),(38.4,3.3),(51.,1.55))
    for (z,r),(Z,R) in zip(rows,rows[1:]):
        rings(q,[[(u+s*r,v+t*r,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(u+s*R,v+t*R,Z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Schiefer')
        for s in (-1,1):
            for t in (-1,1):
                grate(q,(u+s*r,v+t*r,z),(u+s*R,v+t*R,Z),.15)
    laterne(q,u,v,51.,1.55,4.2,65.)


def marktturm(q):
    """The western tower on the apse of the throne hall, with the clock and the carillon."""
    u, v, r = 47.2, -145.8, 8.7
    lathe(q,u,v,[(0,r),(33.,r)],'Rathausstein',20)
    for z,o,t in ((1.2,.3,1.2),(12.,.3,.4),(22.6,.3,.4),(32.8,.7,.8)):
        lathe(q,u,v,[(z-t,r+.1),(z-.2,r+o),(z,r+o)],'Maßwerk',20)
    for i in range(7):
        t = -1.2+i*.5
        f = Plot(q,u,v,0.,t)
        for z0,z1 in ((3.,7.),(14.,18.4),(24.4,28.6)):
            if i == 2 and z0 > 20:
                continue
            turmfenster(f,0,-r+.02,z0,z1,1.7,'cool' if z0 < 20 else 'reveal')
        g = Plot(q,u,v,0.,t+.25)
        g.block(0,-r-.2,16.5,.9,.7,32.,'Rathausstein')
        fiale(g,0,-r-.1,32.8,5.,.45)
        for z in (9.,19.8):
            figur(g,0,-r-.75,z,2.7)
    f = Plot(q,u,v,0.,-.2)
    for y,rad,m in ((-r-.25,2.1,'Gold'),(-r-.33,1.85,'2f3f57')):
        f.face([(rad*cos(2*pi*i/18),y,27.4+rad*sin(2*pi*i/18)) for i in range(18)],m)
    f.block(.35,-r-.38,27.7,.9,.06,.18,'Gold')
    f.block(0,-r-.38,28.1,.18,.06,1.4,'Gold')
    for t in (-1.25,.55,1.5):
        c = Plot(q,u,v,0.,t)
        ecktürmchen(q,*[u-(r-.4)*-sin(t),v-(r-.4)*cos(t)],30.,37.6,1.35,45.5)
    helm(q,u,v,[(33.,8.),(37.6,5.9),(52.,1.9)],'Schiefer',rib=.16)
    for t in (-.6,.18,.96):
        g = Plot(q,u,v,0.,t)
        gaupe(g,0,-6.3,35.4,1.9,1.9,2.3,'Maßwerk')
        gaupe(g,0,-4.4,42.,1.1,1.1,3.4)
    laterne(q,u,v,52.,1.75,4.6,68.5)


def postwagen(q):
    """The timbered baroque tavern that leans against the eastern end."""
    f = Plot(q,-6.6,-151.6)
    f.block(0,0,1.5,8.,7.6,3.,'Holz')
    f.block(0,0,4.6,8.5,8.1,3.2,'Holz')
    for z in (.35,3.05,6.2):
        f.block(0,0,z,8.8,8.4,.3,'Maßwerk')
    for side,L in ((0.,8.5),(-pi/2,8.1)):
        g = Plot(f,0,0,0.,side)
        y = -4.05 if side == 0 else -4.25
        for i in range(5):
            x = ((i+.5)/5-.5)*L
            g.face([(x+s*.62,y-.05,z) for s,z in ((-1,.7),(1,.7),(1,2.7),(-1,2.7))],'honey')
            kreuzfenster(g,x,y,3.7,1.15,2.,'honey' if i%2 else 'amber','Holz')
    loft(f,[([(-4.6,-4.4),(4.6,-4.4),(4.6,4.4),(-4.6,4.4)],6.3),([(-3.6,-3.4),(3.6,-3.4),(3.6,3.4),(-3.6,3.4)],8.6),
            ([(-2.2,-.1),(2.2,-.1),(2.2,.1),(-2.2,.1)],10.2)],'Schiefer')


p = city_parts()
q = pfalz(p)
rathaus(q)
granusturm(q)
marktturm(q)
postwagen(q)
p.draw('Rathaus',0,0,0)
for u,v,w,l in ((23.5,-146.,49.,24.),(-5.4,-141.,11.,11.),(47.2,-145.8,19.,19.),(-6.6,-151.6,10.,9.),(-24.,0.,40.,22.),(0,0,34.,34.),
                (20.,-13.,30.,32.),(-14.4,-19.4,16.,16.),(10.,20.,60.,16.)):
    plots.reserve(*at(u,v),w*scale,l*scale,turn,fixed=True)


group('13  •  Häuser')
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')
attic = ('cool','smoke','honey','cool','amber')
plasters = ('Putz weiß','Putz creme','Ziegel','Putz weiß','Putz grau','Ziegel dunkel','Putz creme','Putz ocker','Ziegel','Putz rosa',
            'Putz weiß','Putz blau','Putz grün')
slates = ('Schiefer','Schiefer dunkel','Schiefer hell','Pfanne grau')
tiles = ('Pfanne rot','Pfanne braun','Pfanne rot')


def fenster(f, u, y, z, w, h, trim, detail):
    """A casement in the wall v = y, in a frame of blue stone or stucco."""
    k = .038
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],paint.choice(panes))
    if detail > 1:
        f.block(u,y-.035,z-.05,w+.13,.07,.035,trim)
        f.block(u,y-.026,z+h/2,.022,.012,h,'Maßwerk')
        f.block(u,y-.026,z+.66*h,w,.012,.022,'Maßwerk')


def dachgaube(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.42*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.32*w,v-.012,z+.12*f),(u+.32*w,v-.012,z+.12*f),(u+.32*w,v-.012,z+.94*f),(u-.32*w,v-.012,z+.94*f)],paint.choice(attic))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.05,z+crest+.02)],roof)
    q.face([(u,v-.05,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],roof)


def schornstein(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('Ziegel dunkel','Ziegel','Putz grau','Ziegel dunkel')))
    q.block(u,v,z1,w*1.3,w*1.6,.05,'Blaustein')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.065,.065,.065,.09,'Pfanne rot')


def satteldach(q, w, l, h, rise, m, wall, trim, over=.1, verge=.05):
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


def haus(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='trauf', rise=None, *, bays=None, shop=False, dormers=0,
         stacks=1, detail=1, trim=None):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    trim = trim or ('Blaustein' if wall.startswith('Ziegel') else paint.choice(('Blaustein','Maßwerk','Maßwerk')))
    bays = bays or max(2,round(w/(.8*s)))
    q.block(0,0,h/2,w,l,h,wall)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w*.8)) if side%2 else bays
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.05,.1*s,'Blaustein')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    g, k = paint.choice(('honey','amber','cool','honey','smoke')), .37*t
                    f.face([(u+e*(k+.04),-out-.012,c) for e,c in ((-1,.02),(1,.02),(1,.78*s),(-1,.78*s))],trim)
                    f.face([(u+e*k,-out-.022,c) for e,c in ((-1,.05*s),(1,.05*s),(1,.72*s),(-1,.72*s))],g)
                else:
                    fenster(f,u,-out,(j+.24)*s,min(.42*t,.36*s),.54*s,trim,detail if side == 0 else min(detail,1))
        if floors > 2:
            f.block(0,-out,s*.99,span+.04,.08,.05,trim)
    q.block(0,0,h-.045,w+.09,l+.09,.09,trim)
    rise = rise or min(.55*l,1.5*s)
    top, k = h+rise, 0.
    if style == 'giebel':
        satteldach(Plot(q,0,0,0,pi/2),l,w,h,rise,roof,wall,trim)
        f = Plot(q,0,0,0,0. if cos(turn) > 0 else pi)
        fenster(f,0,-b,h+.2*rise,.26*s,.42*s,trim,detail)
    elif style == 'stufen':
        # A stepped gable in brick, as at Haus Löwenstein and the old houses of the Markt
        satteldach(Plot(q,0,.04,0,pi/2),l-.1,w-.1,h,rise-.12,roof,wall,trim)
        n = 5
        for y in (-b+.06,b-.06):
            for i in range(n):
                q.block(0,y,h+rise*(i+.5)/n,w*(1-i/n)+.02,.13,rise/n+.01,wall)
                q.block(0,y,h+rise*(i+1)/n,w*(1-i/n)+.06,.18,.04,trim)
        f = Plot(q,0,0,0,0. if cos(turn) > 0 else pi)
        for u,o in ((-.2*w,.12),(.2*w,.12),(0,.5)):
            fenster(f,u,-b,h+o*rise,.24*s,.4*s,trim,detail)
        top += .06
    elif style == 'walm':
        k = 2*rise/l
        e = max(.02,a-.9*b)
        base = [(-a-.09,-b-.09),(a+.09,-b-.09),(a+.09,b+.09),(-a-.09,b+.09)]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],[(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansarde':
        knee, inset = h+.62*rise, .2*b
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.04,.1),(h+.02,.09),(knee,-inset))]
                +[[(u*max(.03,a-.75*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
        n = max(1,dormers or round(.7*bays))
        for side in range(4):
            f = Plot(q,0,0,0,side*pi/2)
            if (cos(turn),-sin(turn),-cos(turn),sin(turn))[side] < .2:
                continue
            span, out = (l,a) if side%2 else (w,b)
            m = n if side%2 == 0 else max(1,round(n*l/w))
            for i in range(m):
                u, g = ((i+.5)/m-.5)*(span-.2), min(.34,.5*span/m)
                f.block(u,-out+.5*inset,h+.32*rise,g,1.3*inset,.44*rise,'Maßwerk')
                f.block(u,-out+.5*inset,h+.56*rise,g+.08,1.5*inset,.05,roof)
                f.face([(u+e*.32*g,-out-.16*inset,h+c*rise) for e,c in ((-1,.15),(1,.15),(1,.5),(-1,.5))],paint.choice(attic))
    else:
        k = 2*rise/l
        satteldach(q,w,l,h,rise,roof,wall,trim)
    room = 2*a-1.5*b if style == 'walm' else w*.9
    if room < .5*dormers*s:
        dormers = min(dormers,1)
    for i in range(dormers if k else 0):
        width = min(.5*s,.6*w/dormers)
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing > .2:
                dachgaube(g,((i+.5)/dormers-.5)*room,b,h,k,.24,width,.42*s,'Maßwerk' if trim == 'Maßwerk' else 'Schiefer',roof)
    if k and not dormers and style == 'trauf':
        for u in paint.sample((-.36,-.12,.14,.37),paint.choice((0,1,2,3))):
            v, n = -b*paint.uniform(.42,.62), hypot(k,1.)
            for o,m,j in ((.02,'Eisen',.15),(.032,paint.choice(('cool','cool','honey')),.12)):
                q.face([(u*w+c*j,v+t*1.35*j/n-o*k/n,h+k*(v+t*1.35*j/n+b)+o/n) for c,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    for i in range(stacks):
        front = style in ('giebel','stufen')
        u = (.24 if (i+floors)%2 else -.24)*w if front else (.32 if i else -.34)*w*paint.uniform(.75,1.12)
        v = paint.uniform(-.1,.35)*l if front else paint.uniform(.1,.28)*l
        schornstein(q,u,v,h,top+paint.uniform(.08,.32)*s,.17 if s < .8 else .2)


def zeile(name, seed, line, t0, t1, *, side=1, w=(1.6,2.5), l=(2.3,2.9), h=(1.9,2.7), storey=.66, detail=1, shop=False, gaps=.06,
          styles=('trauf','trauf','trauf','mansarde','mansarde','giebel','walm'), red=.36, steep=.56, skip=None, back=0.):
    """Terraced houses along the polyline line, between the distances t0 and t1 on it.

    side=1 lets the fronts look to the right of the walking direction. The line is the building line of the street.
    """
    r, p = Random(seed), city_parts()
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(line,line[1:])]
    def point(t):
        for i,(a,b,L) in enumerate(legs):
            if t <= L or i == len(legs)-1:
                return a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L, atan2(b[1]-a[1],b[0]-a[0])
            t -= L
    whole, t, last = sum(L for *_,L in legs), t0, (None,None)
    t1 = min(whole,t1)
    while t < t1:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        x, d, a = point(t+k/2)
        a += 0. if side > 0 else pi
        t += k+(r.uniform(.8,1.6) if r.random() < gaps else 0.)
        o = m/2+back+r.uniform(0.,.12)
        x, d = x-o*sin(a), d+o*cos(a)
        if abs(x) > 30.+.1*d or d < -64. or (skip and skip(x,d)) or not plots.fits(x,d,.88*k,.86*m,a):
            continue
        plots.reserve(x,d,k,m,a,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in plasters if q != last[0]]), r.choice([q for q in (tiles if r.random() < red else slates) if q != last[1]])
        if style in ('mansarde',):
            last = last[0], r.choice(slates[:3])
        haus(p,x,d,0.,k,m,e,max(2,round(e/storey)),*last,a,style,(steep*(k*1.05 if style in ('giebel','stufen') else m))*r.uniform(.9,1.12),
             shop=shop,detail=detail,dormers=r.choice((0,1,2,2)) if style not in ('giebel','stufen') else 0,stacks=r.choice((1,1,2)))
    if p.vs:
        p.draw(name,0,0,0)


# The streets of the old town. Großkölnstraße comes in from below and meets the Markt, Krämerstraße leads on to the choir.
krämer = [at(u,v) for u,v in ((-36.,-128.),(-40.,-96.),(-43.,-62.),(-47.,-34.))]
zeile('Krämerstraße • Westseite',21,[at(-19.,-72.),at(-19.,-42.)],0,99,side=-1,l=(1.9,2.3),h=(1.7,2.1),w=(1.5,2.2),shop=True,detail=2)
zeile('Krämerstraße • Ostseite',22,[at(-50.,-128.),at(-53.,-62.),at(-58.,-40.)],0,99,side=1,l=(2.,2.5),h=(1.8,2.3),shop=True,detail=2)
zeile('Büchel • Süd',23,[(-27.,-26.),(-13.,-26.6),(-3.4,-26.2)],0,99,shop=True,detail=2)
zeile('Hof',24,[(-27.,-19.4),(-13.6,-19.8),(-7.8,-19.)],0,99,h=(1.8,2.4),detail=2)
zeile('Körbergasse',25,[(-27.,-13.),(-16.6,-13.2),(-9.6,-13.2)],0,99,h=(1.7,2.3))
zeile('Büchel • Nord',26,[(-1.6,-29.4),(-13.,-29.6),(-27.,-28.8)],0,99,h=(2.,2.6),shop=True)
zeile('Kleinkölnstraße • Süd',27,[(-27.,-37.4),(-10.,-38.2),(-.2,-37.4)],0,99,h=(2.1,2.8),shop=True,detail=2)
zeile('Kleinkölnstraße • Nord',28,[(-.2,-41.2),(-10.,-42.),(-27.,-41.)],0,99,h=(2.1,2.8))
zeile('Neupforte • Süd',29,[(-27.,-50.2),(-8.,-51.),(-.4,-50.4)],0,99,h=(2.2,2.9),shop=True,detail=2)
zeile('Neupforte • Nord',30,[(-.6,-54.),(-8.,-54.8),(-27.,-53.6)],0,99,h=(2.2,2.9))
zeile('Markt • Nord',31,[(3.4,-45.6),(12.,-46.),(25.,-45.2)],0,99,side=-1,l=(2.1,2.5),h=(1.7,2.2))
zeile('Mostardstraße',32,[(3.4,-51.4),(25.,-50.8)],0,99,l=(2.2,2.6),h=(2.,2.5),shop=True,detail=2)
zeile('Seilgraben',34,[(3.4,-57.6),(25.,-57.2)],0,99,h=(2.1,2.8),detail=2)
zeile('Kockerellstraße',39,[(26.6,-56.),(27.,-10.)],0,99,side=1,h=(2.,2.6))
zeile('Markt • West',37,[(19.3,-31.4),(19.5,-43.)],0,99,side=1,h=(2.1,2.7),detail=2,shop=True)
zeile('Jakobstraße',45,[(20.,-30.),(20.2,-12.)],0,99,side=1,h=(2.1,2.8),detail=2)
zeile('Jakobstraße • West',36,[(21.3,-11.),(21.4,-41.)],0,99,side=1,h=(2.1,2.8))


group('14  •  Münsterplatz und Elisengarten')


def foillan(q):
    """St Foillan, rebuilt after the war behind its Gothic front. The tower stands on the south side."""
    f = Plot(q,-69.,-16.)
    f.block(0,0,6.5,31.,20.,13.,'Bruchstein')
    f.block(0,0,12.9,31.8,20.8,.6,'Maßwerk')
    loft(f,[([(-16,-10.4),(16,-10.4),(16,10.4),(-16,10.4)],13.),([(-13.5,-.1),(16,-.1),(16,.1),(-13.5,.1)],20.4)],'Schiefer')
    for i in range(6):
        u = (i-2.5)*5.
        lanzette(f,u,-10.05,3.,8.6,2.3,'Glas tief')
        bogen(f,u,-10.25,2.3,8.6,.3,.2,'Maßwerk',4)
        f.block(u,-10.12,6.6,.2,.12,7.,'Maßwerk')
        strebe(Plot(f,u-2.5,-10.),.9,((7.,1.5),(11.6,1.)),'Bruchstein')
    g = Plot(f,15.5,0,0.,pi/2)
    polygon(g,[(-10.2,13.),(10.2,13.),(0,22.4)],-.3,.8,'Chorstein')
    t = Plot(q,-61.,1.)
    t.block(0,0,16.,7.6,7.6,32.,'Bruchstein')
    for k in range(4):
        h = Plot(t,0,0,0.,k*pi/2)
        for u in (-1.6,1.6):
            turmfenster(h,u,-3.8,23.4,27.6,1.7)
        for z in (11.,21.,31.8):
            h.block(0,-3.85,z+.01*(k%2),8.2,.5,.5,'Maßwerk')
        brüstung(h,7.8,32.,1.4,y=-3.8)
        c = Plot(t,3.8*1.414*cos(k*pi/2+pi/4),3.8*1.414*sin(k*pi/2+pi/4),0.,k*pi/2+pi/4+pi/2)
        fiale(c,0,.2,32.,5.4,.5)
    frieze(t,0,0,[(32.2,6.8,6.8),(39.5,.2,.2)],'Schiefer')
    kreuz(t,0,0,39.2,3.)


def elisenbrunnen(p, x, d, a, k):
    """Schinkel's fountain hall of 1827: a Doric rotunda between two colonnades and pavilions."""
    q = Plot(p,x,d,town.ground(x,d),a,k)
    white = 'Maßwerk'
    q.block(0,0,.4,80.,15.,.8,'Blaustein')
    for s in (-1,1):
        q.block(s*21.,2.4,4.6,26.,6.,7.6,'Putz creme')
        q.block(s*21.,0,8.8,27.,11.6,1.5,white)
        loft(q,[([(s*21.+u*13.6,v*6.2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],9.5),
                ([(s*21.+u*13.6,v*.2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],11.6)],'Blei')
        for i in range(8):
            q.vertical(s*(9.8+3.2*i),-4.6,.8,8.2,.75,white,.6,n=8)
        for i in range(6):
            q.face([(s*21.+(i-2.5)*4.+e*1.1,-.65,z) for e,z in ((-1,1.),(1,1.),(1,6.),(-1,6.))],'honey')
        q.block(s*37.,0,4.8,9.,13.,8.8,'Putz creme')
        q.block(s*37.,0,9.4,10.,14.,1.4,white)
        polygon(q,[(s*37.-5.2,10.1),(s*37.+5.2,10.1),(s*37.,12.8)],-7.,14.,white)
        for i in range(3):
            q.face([(s*37.+(i-1)*2.6+e*.8,-6.56,z) for e,z in ((-1,1.4),(1,1.4),(1,6.4),(-1,6.4))],'honey')
    lathe(q,0,0,[(.8,5.4),(9.,5.4)],'honey',16)
    for i in range(16):
        b = 2*pi*i/16
        q.vertical(7.6*cos(b),7.6*sin(b),.8,9.4,.85,white,.66,n=8)
    lathe(q,0,0,[(9.4,8.6),(11.6,8.6),(11.9,9.2),(12.3,9.2)],white,24)
    lathe(q,0,0,[(12.3,8.6),(17.2,.7)],'Blei',24)
    lathe(q,0,0,[(17.,.5),(17.6,1.1),(18.6,.9),(19.6,.1)],'Gold',8)


def flügel(q):
    """The cloister, the cathedral school and the plain museum block on the west side of the Katschhof."""
    for u,v,w,l,h,rise,wall,roof in ((50.,-27.,38.,8.,7.,4.6,'Bruchstein','Schiefer'),(50.,-57.,38.,8.,7.,4.6,'Bruchstein','Schiefer'),
                                     (35.,-42.,24.,7.6,7.,4.6,'Bruchstein','Schiefer'),(65.,-42.,24.,7.6,7.,4.6,'Bruchstein','Schiefer'),
                                     (28.,-82.,34.,11.,10.,5.4,'Putz creme','Schiefer'),(29.,-117.,28.,14.,11.5,.6,'Chorstein','Blei')):
        side = l > w or u in (35.,65.) or v < -70.
        f = Plot(q,u,v,0.,pi/2 if side else 0.)
        f.block(0,0,h/2,w,l,h,wall)
        satteldach(f,w,l,h,rise,roof,wall,'Maßwerk',.3,.2)
        for s in (0.,pi):
            g = Plot(f,0,0,0.,s)
            for i in range(int(w/3.6)):
                g.face([((i+.5-int(w/3.6)/2)*3.6+e*.7,-l/2-.06,z) for e,z in ((-1,h-4.4),(1,h-4.4),(1,h-1.8),(-1,h-1.8))],paint.choice(('cool','smoke','honey')))
        x, d = at(u,v)
        for o in (plots,town):
            o.reserve(x,d,w*scale,l*scale,turn+(pi/2 if side else 0.))


def bögen(q, u, v):
    """The Roman arcade on the Hof."""
    f = Plot(q,u,v)
    f.block(0,0,.3,11.,1.8,.6,'Blaustein')
    for i in range(4):
        f.vertical((i-1.5)*3.2,0,.6,4.6,.42,'Maßwerk',.34,n=8)
        f.block((i-1.5)*3.2,0,4.8,1.1,1.,.5,'Maßwerk')
    for i in range(3):
        archivolt(f,(i-1)*3.2,-.45,5.05,1.15,1.15,.6,.9,'Turmstein',8)


town = bd.City('Stadt',1165,near=10.,far=106.,top=.455,level=-.03,turn=.3,shrink=.42,cell=(9.6,8.2),
               storey=.58,pitch=.42,haze=(.05,.46),start=-12.,paint=64.)
p = city_parts()
q = pfalz(p)
foillan(q)
bögen(q,-66.,-93.)
elisenbrunnen(p,-15.2,9.4,.2,.128)
flügel(q)
p.draw('Münsterplatz',0,0,0)
for x,d,w,l,a in ((*at(-69.,-16.),6.4,4.4,turn),(*at(-61.,1.),2.,2.,turn),(-15.2,9.4,10.6,2.8,.2)):
    plots.reserve(x,d,w,l,a,fixed=True)
    town.reserve(x,d,w+.2,l+.2,a)
p = city_parts()
for i in range(8):
    for j in range(7):
        x, d = -20.6+1.1*i, .2+1.1*j
        p.face([(x+a,d+b,town.ground(x+a,d+b)+.07) for a,b in ((0,0),(1.1,0),(1.1,1.1),(0,1.1))],'Rasen')
p.draw('Continuous park',0,0,0)
town.reserve(-16.2,4.,9.6,8.2)


group('15  •  Stadt')


def theater():
    """The city theatre with Schinkel's portico of eight Ionic columns, seen square on from the Kapuzinergraben."""
    b = city_parts()
    b.block(0,1.9,.72,2.5,3.6,1.44,'cream')
    b.block(0,2.7,1.1,2.1,1.7,2.2,'cream')
    frieze(b,0,2.7,[(2.2,2.2,1.8),(2.26,2.2,1.8),(2.5,1.4,.05)],'zinc')
    for i in range(4):
        b.block(0,-.55-.05*(3-i)/1.,.025+.05*i,2.9-.08*i,1.1-.1*i,.05,'stone')
    for i in range(8):
        b.vertical((i-3.5)*.34,-.62,.2,1.28,.072,'white',.058,n=8)
        b.block((i-3.5)*.34,-.62,1.3,.2,.16,.05,'white')
    b.block(0,-.2,1.42,2.72,1.1,.2,'white')
    polygon(b,[(-1.42,1.52),(1.42,1.52),(0,2.06)],-.78,1.2,'white')
    polygon(b,[(-1.02,1.58),(1.02,1.58),(0,1.95)],-.795,.02,'stone')
    frieze(b,0,1.6,[(1.44,2.6,3.7),(1.5,2.6,3.7),(1.86,.05,3.6)],'zinc')
    for i in range(5):
        b.face([((i-2)*.5+s*.13,-.02,z) for s,z in ((-1,.24),(1,.24),(1,1.),(-1,1.))],'honey')
    return b


def marschiertor():
    """One of the two city gates left standing: round towers on both sides of a tall middle under steep slate."""
    b = city_parts()
    b.block(0,0,1.,1.2,1.2,2.,'sandstone')
    frieze(b,0,0,[(2.,1.3,1.3),(2.06,1.3,1.3),(3.3,.5,.05)],'slate')
    for s in (-1,1):
        lathe(b,s*.86,0,[(0,.52),(1.9,.5)],'sandstone',12)
        lathe(b,s*.86,0,[(1.8,.54),(1.92,.58),(1.98,.58)],'stone',12)
        lathe(b,s*.86,0,[(1.98,.6),(3.15,.02)],'slate',12)
        for z in (.7,1.3):
            b.face([(s*.86+c*.05,-.525,z+e) for c,e in ((-1,0),(1,0),(1,.24),(-1,.24))],'amber')
    arch(b,0,-.61,0.,.5,.95,.25,'reveal',8)
    for u in (-.3,0,.3):
        b.face([(u+c*.07,-.612,1.3+e) for c,e in ((-1,0),(1,0),(1,.3),(-1,.3))],'honey')
    return b


def klinikum():
    """The university hospital: grey slabs hung between twenty-four shafts, with yellow and silver pipes on the roof."""
    b = city_parts()
    grey = bd.facade('77838a',.22,.19,pane=(.92,.5),lit=.4)
    for i in range(3):
        b.block(0,1.2*i,.8,5.6,1.,1.6,grey)
        b.block(0,1.2*i,1.64,5.7,1.06,.09,'a9b0b2')
    b.block(0,-1.,.2,6.4,1.2,.4,'9fa6a8')
    for i in range(7):
        for j in range(3):
            u, v = (i-3)*.88, 1.2*j-.56
            tone = 'd9a92f' if (i+j)%2 else 'aeb8bc'
            b.block(u,v,1.06,.32,.32,2.12,'8f9a9c')
            b.block(u,v,2.13,.4,.4,.06,'a8544a')
            for s in (-1,1):
                b.vertical(u+s*.1,v,2.1,2.5,.085,tone,n=7)
                b.tube((u+s*.1,v,2.46),(u+s*.1,v-.26,2.46),.085,tone,n=7)
    return b


def abteikirche():
    """Burtscheid's abbey church by Couven: a welsh-capped tower, a short nave and the big dome."""
    b = city_parts()
    b.block(-1.5,0,1.35,.8,.8,2.7,'97604f')
    lathe(b,-1.5,0,[(2.7,.62),(2.8,.6),(3.05,.5),(3.25,.28),(3.4,.24)],'slate',8,pi/8)
    lathe(b,-1.5,0,[(3.4,.2),(3.75,.2)],'white',8,pi/8)
    lathe(b,-1.5,0,[(3.75,.28),(3.9,.24),(4.05,.1),(4.5,.02)],'slate',8,pi/8)
    b.block(0,0,.7,2.6,1.1,1.4,'97604f')
    frieze(b,0,0,[(1.4,2.7,1.2),(1.95,2.5,.05)],'slate')
    lathe(b,.75,0,[(0,.86),(2.,.86)],'97604f',12)
    lathe(b,.75,0,[(1.95,.92),(2.05,.92),(2.35,.86),(2.7,.66),(2.95,.36),(3.05,.22)],'slate',12)
    lathe(b,.75,0,[(3.05,.16),(3.3,.16)],'white',8)
    lathe(b,.75,0,[(3.3,.22),(3.45,.12),(3.8,.01)],'slate',8)
    for i in range(6):
        a = -pi/2+(i-2.5)*.5
        f = Plot(b,.75,0,0.,a+pi/2)
        arch(f,0,-.87,.9,.2,.8,.1,'honey',5)
    return b


def frei(x, d):
    """The far city starts behind the cathedral and on both sides of the old town."""
    return d > 8.4 or (x < -9. and d > -1.5) or (x < -14.6 and d > -9.) or (x > 14.5 and d > -10.) or (x > 5.6 and d > -1.6)


town.avenue([(-46.,15.),(-22.,14.),(-8.,14.2),(4.,14.6),(16.,18.),(30.,28.),(46.,44.)],1.5)
town.avenue([(20.6,-14.),(20.4,-2.),(18.6,14.),(15.6,28.),(12.6,42.)],1.3)
town.avenue([(-9.6,16.),(-10.4,34.),(-10.2,58.)],1.3)
town.put(theater(),*town.spot(-8.7,.527),.1,name='Theater',scale=1.12,flood=.35,haze=.05)
town.put(marschiertor(),*town.spot(-8.8,.487),.1,name='Marschiertor',scale=1.25,flood=.3,haze=.14)
town.put(bd.church(7.2,1,wall='sandstone',trim='stone',head='spire',cap='slate',roof='slate',nave=.62,crossing='turret',pointed=False),
         *town.spot(8.9,.487),-.75,name='St. Jakob',flood=.3,haze=.12)
town.put(abteikirche(),*town.spot(-16.6,.478),.25,name='St. Johann Burtscheid',scale=1.15,flood=.08,haze=.2)
town.put(bd.church(4.,1,wall='97604f',head='onion',cap='slate',roof='slate'),*town.spot(-18.6,.482),.5,name='St. Michael Burtscheid',flood=.08,haze=.2)
town.put(bd.hall(5.6,4.4,1.6,naves=2,wall='sandstone'),*town.spot(-13.6,.49),.2,name='Hauptbahnhof',haze=.16)
town.put(bd.skyscraper(3.3,1.5,1.5,style='stone',tone='8c6350',pitch=.26,storey=.32,podium=False),*town.spot(-12.1,.488),.3,name='Haus Grenzwacht',haze=.16)
ort = town.spot(17.4,.482)
town.put(klinikum(),*ort,-.16,name='Klinikum',scale=1.45,haze=.24)
town.reserve(ort[0]-.4,ort[1]-6.5,11.5,8.,-.16)
town.put(bd.church(3.6,1,wall='brick',head='needle',cap='slate',roof='slate'),*town.spot(5.6,.472),.4,name='Heilig Geist',haze=.26,flood=.2)
for u,top,h in ((13.4,.474,3.),(12.3,.47,2.6),(14.4,.471,2.6)):
    town.put(bd.skyscraper(h,1.5,.9,style='slab',pitch=.26,storey=.3),*town.spot(u,top),.3,name='Kronenberg',haze=.26)


def viertel(x, d):
    r = town.rng.random()
    if d < 22:
        return 'old' if r < .55 else 'quarter'
    if d < 58:
        return 'quarter' if r < .72 else 'villas' if r < .84 else 'park' if r < .95 else 'square'
    return 'villas' if r < .5 else 'quarter' if r < .66 else 'copse' if r < .82 else 'park'


town.fill(viertel,roofs=('5a636e','4b535d','666e78','8c5644','99604a','6b625e'),
          walls=('efe4cf','e4d3b0','a9624f','d9d3c8','96503f','ead9c6','c9c6c0'),roof=('gable','gable','mansard','hip'),
          where=frei,lamps=5,lit=.34,glow=1.1,leafy=1.6)


group('16  •  Aachener Wald')
bd.air(day='93b5de',evening='a79fc0')
bd.hills('Hohes Venn',[(-40,3.1),(-28,3.),(-20,2.9),(-13,2.75),(-6,2.6),(2,2.4),(10,2.3),(20,2.),(40,1.7)],d=196.,foot=.4545,haze=.5,
         sky=.12,seed=4,detail=.6,woods=('4f6574','6f8294'))
wald = bd.hills('Aachener Wald',[(-40,1.5),(-26,1.6),(-20,1.35),(-15.5,1.7),(-12,2.35),(-9,2.05),(-5,2.6),(-1,2.95),(2.6,2.6),(6.6,3.),(9.4,2.5),
    (12,1.7),(13.6,1.75),(16.4,2.6),(18.4,2.2),(21,1.3),(26,1.),(40,.8)],d=150.,foot=.4545,haze=.24,seed=7,canopy=.13,lights=30,
    woods=('2d4a3a','4f6d42'))
bd.hills('Ronheide',[(-40,.9),(-24,1.),(-18,.8),(-13,.55),(-7,.4),(0,.45),(6,.75),(11,.95),(15,.6),(20,.85),(26,1.),(40,.9)],d=124.,foot=.4545,
         haze=.13,seed=12,canopy=.12,lights=40,woods=('38573c','6d8648'))
bd.put(bd.tv_tower(3.1,pod=.6,mast='c8503c'),'Mulleklenkes',*wald.crest(6.6),.2,haze=.2,paint=True)
bd.put(bd.tower(1.5,.24,wall='stone',head='tent',cap='zinc',storeys=5,clock=False),'Baudouinturm',*wald.crest(16.2),.3,haze=.2,paint=True)
bd.put(bd.tower(1.,.2,wall='white',head='dome',cap='copper',storeys=3,clock=False),'Wilhelminaturm',*wald.crest(17.1),.3,haze=.2,paint=True)
venn = bd.hills('Vennvorland',[(-40,2.3),(-24,2.4),(-17,2.35),(-11,1.9),(-6,1.2),(0,.6),(40,.4)],d=172.,foot=.4545,haze=.38,seed=19,detail=.6,
                woods=('4a6660','7d9068'))
for i,(u,a) in enumerate(((-20.6,.2),(-19.2,.9),(-17.9,.5),(-16.4,1.3),(-14.9,.7))):
    bd.put(bd.turbine(2.4,angle=a),f'Windpark Münsterwald {i}',*venn.crest(u),.15,haze=.18,paint=True)


group('17  •  Markt und Katschhof')
market = Random(814)
surface('Wasser','6d8c96',.12,.2,('4f6f7c',(1.6,1.8,1.),.01))
surface('Strahl','e6eef0',.3)


def schirm(p, x, y, r=.45, h=.8, m='Tuch'):
    """A parasol."""
    p.vertical(x,y,0.,h,.018,'Eisen',n=4)
    lathe(p,x,y,[(h-.19,r),(h-.14,r),(h,.03)],m,8,pi/8,caps=False)


def tisch(p, x, y, a):
    q = Plot(p,x,y,0.,a)
    q.vertical(0,0,0,.16,.02,'Eisen',n=4)
    q.vertical(0,0,.15,.17,.13,'Maßwerk',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Holz')
        q.block(s*.29,0,.17,.02,.12,.14,'Holz')


def terrasse(p, x, y, a, n, rows, m):
    """The tables of one café below its parasols."""
    q = Plot(p,x,y,0.,a)
    for i in range(n):
        for j in range(rows):
            u, v = (i-(n-1)/2)*1.02, (j-(rows-1)/2)*.98
            if market.random() < .86:
                schirm(q,u,v,m=m)
            for s in (-1,1):
                tisch(q,u+s*.26,v+.05*s,market.uniform(0,pi))


def bude(p, x, y, a, m):
    """A market stall with fruit, flowers or Printen below a gabled canopy."""
    q = Plot(p,x,y,0.,a)
    q.block(0,0,.14,.86,.42,.28,'Holz')
    for i in range(6):
        q.block((i-2.5)*.14,0,.31,.12,.36,.07,market.choice(('c8452f','e4a23a','6f9a3f','f1d9a0','8a3f5c','e06f3a')))
    for u in (-.42,.42):
        for v in (-.26,.26):
            q.block(u,v,.34,.025,.025,.68,'Holz')
    frieze(q,0,0,[(.62,1.02,.72),(.67,1.02,.72),(.88,1.02,.02)],m)


def becken(q, z, r, h, m='Blaustein', n=8):
    """An open basin with a rim, filled almost to the top."""
    lathe(q,0,0,[(z,r),(z+h,1.03*r),(z+h+.06*r,1.08*r),(z+h+.06*r,.9*r),(z+.8*h,.9*r)],m,n,pi/n,caps=False)
    q.face([(.9*r*cos(2*pi*i/n+pi/n),.9*r*sin(2*pi*i/n+pi/n),z+.82*h) for i in range(n)],'Wasser')


def karlsbrunnen(p, x, d):
    """The emperor over the bronze bowl that the people of Aachen call the pea dish."""
    q = Plot(p,x,d,0.,turn,.21)
    for z,r in ((0.,5.8),(.2,5.2),(.4,4.6)):
        lathe(q,0,0,[(z,r),(z+.2,r)],'Blaustein',8,pi/8)
    becken(q,.6,3.7,1.1)
    lathe(q,0,0,[(.8,1.1),(2.5,.8),(2.9,1.)],'Blaustein',8,pi/8)
    lathe(q,0,0,[(2.9,.9),(3.2,1.9),(3.6,2.35),(3.8,2.4),(3.8,2.15),(3.5,2.)],'Bronze',16,caps=False)
    q.face([(2.05*cos(pi*i/8),2.05*sin(pi*i/8),3.68) for i in range(16)],'Wasser')
    lathe(q,0,0,[(3.5,.55),(5.3,.46),(5.4,.7),(5.7,.7)],'Blaustein',8,pi/8)
    for i in range(6):
        a = pi*i/3+.2
        c, s = cos(a), sin(a)
        for (r,z),(o,w) in zip(((2.35,3.5),(2.85,3.35),(3.05,2.6)),((2.85,3.35),(3.05,2.6),(3.1,1.75))):
            q.tube((r*c,r*s,z),(o*c,o*s,w),.06,'Strahl',n=4)
    lathe(q,0,0,[(5.7,.62),(6.6,.46),(7.5,.52),(7.9,.2)],'Bronze',8)
    lathe(q,0,0,[(7.85,.2),(8.1,.27),(8.4,.2),(8.55,.3),(8.75,.08)],'Bronze',8)
    q.tube((.5,-.3,6.9),(.75,-.45,8.6),.08,'Gold',n=5)
    q.tube((.2,-.1,7.5),(.6,-.4,7.3),.13,'Bronze',n=5)
    q.tube((-.2,-.1,7.5),(-.6,-.4,7.1),.13,'Bronze',n=5)
    lathe(q,-.62,-.45,[(7.05,.05),(7.25,.2),(7.45,.05)],'Gold',6)


def hühnerdieb(p, x, d, k=1.):
    """The chicken thief on his pillar."""
    q = Plot(p,x,d,0.,turn,.24*k)
    lathe(q,0,0,[(0,2.4),(.2,2.4),(.2,2.)],'Blaustein',12)
    becken(q,.2,1.6,.6,n=12)
    lathe(q,0,0,[(.3,.55),(1.9,.42),(2.,.6),(2.2,.6)],'Blaustein',8)
    lathe(q,0,0,[(2.2,.35),(2.9,.24),(3.4,.3),(3.6,.12),(3.75,.18),(3.95,.05)],'Bronze',6)
    q.tube((.15,0,3.3),(.6,-.1,3.7),.08,'Bronze',n=4)


p = city_parts()
brunnen = (11.4,-35.2)
p.face([(3.7,-42.6,.03),(19.1,-42.9,.03),(18.9,-30.8,.03),(3.9,-30.8,.03)],'Platten')
for x in (3.86,7.6,11.4,15.2,18.86):
    p.face([(x-.05,-42.4,.045),(x+.05,-42.4,.045),(x+.05,-31.,.045),(x-.05,-31.,.045)],'Band')
for d in (-39.8,-36.8,-33.8,-31.):
    p.face([(3.8,d-.05,.045),(18.9,d-.05,.045),(18.9,d+.05,.045),(3.8,d+.05,.045)],'Band')
q = pfalz(p)
for u in (-46.,-37.,-28.):
    q.face([(u-.25,-128,.1),(u+.25,-128,.1),(u+.25+(-3. if u < -30 else 0.),-27,.1),(u-.25+(-3. if u < -30 else 0.),-27,.1)],'Band')
for v in range(-124,-26,14):
    q.face([(-49,v-.2,.12),(-18.2,v-.2,.12),(-18.2,v+.2,.12),(-49,v+.2,.12)],'Band')
    if v < -36:
        q.face([(-18,v-.2,.34),(20,v-.2,.34),(20,v+.2,.34),(-18,v+.2,.34)],'Band')
karlsbrunnen(p,*brunnen)
hühnerdieb(p,-1.4,-27.6)
hühnerdieb(p,*at(-36.,-52.),.8)
terrasse(p,7.,-33.6,.04,4,2,'Tuch')
terrasse(p,15.7,-33.8,.02,4,2,'c4523f')
terrasse(p,*at(-45.5,-104.),turn+pi/2,4,1,'Tuch')
terrasse(p,*at(-46.5,-72.),turn+pi/2,4,1,'c98a3c')
terrasse(p,-2.7,-30.6+4.,.1,1,2,'Tuch')
terrasse(p,1.1,-34.4,0.,1,4,'3f6f52')
for i in range(5):
    for j in (0,1):
        bude(p,*at(-9.+9.4*j,-122.+10.*i),turn+pi/2,market.choice(('b8402f','Tuch','Tuch','3f6f52','c9862f')))
for i in range(6):
    bude(p,5.6+1.4*i+(3.4 if i > 2 else 0.),-37.3-.05*i,.03,market.choice(('b8402f','Tuch','Tuch','3f6f52','c9862f')))
p.draw('Markt • Stände',0,0,0)


group('18  •  Linden und Platanen')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(1165)
linde, platane, ahorn = (0,1,2,3), (1,10,3,4), (9,10,2,6)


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


# Elisengarten, the squares around the cathedral and the Katschhof
for x,d,h in ((-20.2,6.4,2.),(-20.4,3.2,2.1),(-18.4,7.2,1.8),(-19.,1.,2.),(-17.6,4.4,1.7),(-12.7,6.8,1.9),(-13.2,3.4,1.8),(-15.6,1.2,1.6),(-11.6,1.,1.9)):
    baum(x,d,h,1.05,wood.choice((linde,platane)),z=town.ground(x,d))
for u,v,h in ((-54.,-32.,1.5),(-49.,-37.,1.4),(-37.,-32.,1.4),(-30.,-37.,1.5),(33.,-10.,1.6),(39.,3.,1.8),(47.,-8.,1.7),(41.,16.,1.7)):
    baum(*at(u,v),h)
pflanzung()
for v in (-46.,-55.):
    baum(*at(1.,v),1.6,1.,platane)
for i in range(6):
    baum(*at(-16.,-126.+10.2*i),wood.uniform(1.7,1.95),.95,platane)
for x,d in ((-3.,-23.4),(-4.4,-20.2),(-5.4,-16.4)):
    baum(x,d,wood.uniform(1.5,1.7),.9)
pflanzung()
# Yards and streets of the old town
for d,h0,h1,xs in ((-14.9,2.5,2.9,(-20.4,-14.6,-10.6)),(-21.4,2.6,3.1,(-21.4,-17.6,-13.,-9.4)),(-33.5,3.1,3.6,(-21.2,-17.4,-12.6,-7.6,-3.4))):
    for x in xs:
        baum(x+wood.uniform(-.4,.4),d,wood.uniform(h0,h1),.76,wood.choice((linde,ahorn)),24,12,.8)
pflanzung()
for x,h in ((5.3,1.9),(8.3,2.),(14.4,2.),(17.5,1.9)):
    baum(x,-40.4,h,1.,linde,22,11,.9)
for i in range(6):
    baum(2.75,-54.4+4.4*i,wood.uniform(1.55,1.8),.85,platane)
for d in (-26.6,-21.8,-17.):
    baum(20.7,d,1.7,.8,ahorn)
for i in range(7):
    d = -9.6+2.9*i
    x = 20.5 if d < -2. else 20.5-.112*(d+2.)
    for s in (-1,1):
        baum(x+.86*s,d+.6*s,wood.uniform(1.3,1.55),.95,linde,z=town.ground(x,d))
pflanzung()
for x in (-22.4,-17.2,-12.6,-7.8,-3.):
    baum(x+wood.uniform(-.5,.5),-46.4,wood.uniform(3.2,3.7),.76,wood.choice((linde,ahorn)),28,14,.76)
for x in (-20.,-15.4,-10.4,-5.6):
    baum(x+wood.uniform(-.5,.5),-52.4,wood.uniform(2.9,3.2),.8,linde,24,12,.8)
for i in range(6):
    baum(5.6+3.3*i,-53.1,wood.uniform(2.9,3.3),.8,linde,24,12,.8)
pflanzung()
for x,d,h in ((-18.4,-62.,5.9),(-13.8,-62.6,5.4),(17.6,-62.2,6.),(12.8,-62.8,5.4),(21.4,-60.6,5.6)):
    baum(x,d,h,1.1,wood.choice((linde,ahorn)),44,20,.62)
pflanzung()


group('19  •  Menschen und Licht')
r = Random(1978)
summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
walks = [(*at(r.uniform(-15.,-1.),r.uniform(-130.,-62.)),.05,r.choice((1,2,2,3))) for _ in range(34)]
walks += [(*at(r.uniform(-15.,8.),r.uniform(-60.,-40.)),.05,r.choice((1,2,2,3))) for _ in range(9)]
walks += [(r.uniform(-3.6,2.8),r.uniform(-30.,-24.),0.,r.choice((1,2,2,3))) for _ in range(18)]
walks += [(*at(r.uniform(-50.,-28.),r.uniform(-40.,-26.)),0.,r.choice((1,2,2))) for _ in range(10)]
walks += [(*at(r.uniform(-46.,-24.),r.uniform(-122.,-44.)),0.,r.choice((1,2,2))) for _ in range(18)]
walks += [(r.uniform(.1,2.2),r.uniform(-57.,-31.),0.,r.choice((1,2,2,3))) for _ in range(34)]
walks += [(r.uniform(4.6,18.),r.uniform(-38.2,-35.4),.03,r.choice((1,2,2,3))) for _ in range(20)]
walks += [(brunnen[0]+1.5*cos(a),brunnen[1]+1.35*sin(a),.03,2) for a in (.4,1.6,2.9,3.9,4.7,5.6)]
walks += [(r.uniform(5.,17.),r.uniform(-32.9,-31.2),.03,r.choice((1,2,2,3))) for _ in range(12)]
walks += [(20.6+r.uniform(-.3,.3),r.uniform(-29.,-11.),0.,r.choice((1,2,2))) for _ in range(10)]
walks += [(r.uniform(-17.,-13.6),r.uniform(1.6,7.4),.05,2) for _ in range(8)]
strollers('Öcher',9,walks,summer,.34)

glows = []
p = city_parts()
def leuchte(x, d, h=1.1, k=1.2):
    p.vertical(x,d,0.,h-.16,.024,'Eisen',.016,n=6)
    p.vertical(x,d,0.,.1,.045,'Eisen',n=6)
    p.vertical(x,d,h-.16,h-.02,.05,'Leuchte',.075,n=6)
    p.vertical(x,d,h-.02,h+.05,.085,'Eisen',.02,n=6)
    if k:
        glows.append(((x,d,h-.1),k))


for i,d in enumerate((-55.,-50.,-45.,-40.,-35.)):
    leuchte(.15,d,1.2,1.7)
for u,v in ((-18.,-120.),(-18.,-100.),(-18.,-82.),(2.,-112.),(2.,-92.),(2.,-72.),(-8.,-42.),(6.,-44.)):
    leuchte(*at(u,v))
for x,d in ((-2.9,-29.),(2.9,-29.4),(4.3,-38.6),(9.9,-38.6),(12.,-38.6),(18.1,-38.4),(-6.4,-14.6),(-4.8,-18.2),(-7.6,-11.2),(-9.8,-9.4)):
    leuchte(x,d,1.1,1.3)
for x,d in ((-14.6,3.4),(-17.4,6.6),(20.4,-24.4),(20.6,-14.6)):
    leuchte(x,d,1.05,1.3)
p.draw('Laternen',0,0,0)
for (x,d,z),k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),34.*k,.1,'ffc47c')
# Floodlights: the north side of the cathedral, the dome, the west tower and the front of the town hall
for (u,v,z),(a,b,c),watts in (((-46.,-30.,1.),(-34.,-6.,20.),150.),((-32.,-34.,1.),(-30.,-6.,22.),120.),((-12.,-40.,1.),(-22.,-18.,16.),70.),
                              ((8.,-42.,1.),(14.,-20.,14.),70.),((-9.,-21.,19.),(-3.,-6.,38.),60.),((14.,-13.,24.),(18.,-3.,54.),70.)):
    lamp('Dom • Strahler',xyz(*at(u,v),z*scale),watts,.4,'ffd6a0',xyz(*at(a,b),c*scale))
for x in (6.4,9.8,13.2,16.4):
    lamp('Rathaus • Strahler',xyz(x,-33.4,.4),60.,.4,'ffcf94',xyz(x,-28.6,3.2))
