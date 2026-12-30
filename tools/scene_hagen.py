"""Hagen. Hohenlimburg Castle on its spur above the Lenne, looking west-north-west down the valley.

The camera looks along a bearing of about 303 degrees: x runs north-north-east and d west-north-west, so the evening sun stands on
the left. The keep closes the court in the south with the gatehouse beside it, the two palas wings stand opposite above the steep
side, as the descriptions of the castle say. The Lenne comes from the right, rounds the spur and leaves towards the north-west.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 21.5, focus, 2.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise

plots = Plots()
los = Random(1230)

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Putz weiß','f3efe6','d9d2c4'), ('Putz creme','efe2c8','d3c29f'), ('Putz grau','cfcac0','aea89d'), ('Putz gelb','ead29a','cdb074'),
        ('Putz rosa','dfbfa8','bf9c85'), ('Putz grün','c5cdb4','a2ac90'), ('Putz Schloss','eee8db','c9c0ae'),
        ('Pflaster','a69c8f','857c71'), ('Platten','c2b8a8','a1978a'), ('Hofpflaster','cfc2aa','ab9d86'), ('Asphalt','77757a','616065'), ('Kies','d8c9ab','b9a884'), ('Schotter','968c80','746b61'),
        ('Rasen','7f9c4e','5c7a39'), ('Beet','6b5138','4d3927'), ('Buchs','42602f','2f4724'), ('Beton','bdb8ae','9b968c')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Werkstein','cdc3ae','aca18b'), ('Werkstein hell','ddd5c4','beb5a2')):
    surface(name,tone,.72,texture=(shade,(2.6,2.8,3.1),.012))
for name,tone,shade in (('Schiefer','66707e','4b5461'), ('Schiefer blau','5b687a','424d5d'), ('Schiefer hell','7d858f','5f6772'), ('Schiefer dunkel','4f5764','3a414c')):
    city_bond(surface(name,tone,.6,texture=(shade,(2.1,2.3,2.9),.01)),course=.075)
for name,tone,shade in (('Schieferwand','6a7380','4e5663'), ('Schieferwand dunkel','565e6a','404751')):
    city_bond(surface(name,tone,.62,texture=(shade,(2.4,2.4,2.8),.008)),course=.055)
for name,tone,shade in (('Klinker','8b5748','694036'), ('Klinker dunkel','704338','513029'), ('Klinker hell','a96d55','865340')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.5,1.6,2.1),.012)),course=.075)
for name,tone,shade in (('Pfanne rot','b0573f','86402f'), ('Pfanne braun','8a5c49','684335'), ('Pfanne alt','9c6652','764a3b')):
    city_pantiles(name,tone,shade)
for name,tone,shade in (('Fachwerk','42342b','2c221c'), ('Eiche','7c5d42','594028'), ('Bohlen','8f7354','6b543b')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Blech','aeb7bb',.45,.35,('8d979c',(1.1,1.1,1.8),.006))
surface('Blech grün','6d8a7c',.5,.25,('54705f',(1.1,1.1,1.8),.006))
surface('Eisen','34383c',.45,.4)
surface('Schiene','8f8a86',.35,.6)
surface('Weiß','f7f4ec',.55)
surface('Läden','4d7259',.62)
surface('Läden rot','8c3f33',.62)
surface('Schwarz','2b2a2c',.7)
surface('Gold','f2b544',.4,.35)
surface('Verkehrsrot','c3272b',.4)
surface('Laterne','ffd795',.3,glow=2.6)
scheiben = ('cool','smoke','cool','smoke','curtain','honey','curtain','amber','smoke','honey')


def bruchstein(name, a, b, fuge, size=.105):
    """Rubble masonry, drawn by the shader. The stones are cut out of space, so they run on round every corner."""
    g = bd._Graph(surface(name,a,.88))
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1/size,1/size,1.7/size),operation='MULTIPLY').outputs[0]
    stone = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    edge = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    wear = g.node('MapRange',g.noise(1.,3.,(1.5,1.5,1.1)),.3,.7,.8,1.06).outputs[0]
    joint = g.node('MapRange',edge,.02,.1,.75,0.).outputs[0]
    tone = g.blend(joint,g.blend(stone.outputs[0],color(a),color(b)),color(fuge))
    g.set(g.bs.inputs['Base Color'],g.blend(1.,tone,g.node('CombineXYZ',wear,wear,wear).outputs[0],'MULTIPLY'))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .02
    g.set(bump.inputs['Height'],g.node('MapRange',edge,.0,.14,0.,1.).outputs[0])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


bruchstein('Bruchstein','b3a48c','8b7d69','d8cdb8')
bruchstein('Bruchstein hell','d3c8b3','b3a68f','e6dcc9')
bruchstein('Bruchstein dunkel','948873','6f6556','b5a993',.13)
bruchstein('Uferstein','a39c8c','746e62','57534a',.24)


# --- Geometry --------------------------------------------------------------------------------------------------------
class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def balken(f, a, b, t, y, m='Fachwerk'):
    """A timber from a to b, both (u, z), in the plane v = y."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n, e = -(b[1]-a[1])/l*t/2, (b[0]-a[0])/l*t/2
    f.face([(a[0]-n,y,a[1]-e),(b[0]-n,y,b[1]-e),(b[0]+n,y,b[1]+e),(a[0]+n,y,a[1]+e)],m)


def seiten(q, w, l, all=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if all or b[1]-a[1] > .05*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def linie(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def parallel(points, o, closed=False):
    """The line o metres to the right of a line, with mitred corners."""
    n, out = len(points), []
    for i in range(n):
        ways = []
        for j in (i-1,i):
            if closed or 0 <= j < n-1:
                (a,b), (c,e) = points[j%n], points[(j+1)%n]
                l = hypot(c-a,e-b)
                ways.append(((e-b)/l,(a-c)/l))
        u, v = (sum(w[k] for w in ways)/len(ways) for k in (0,1))
        k = o/max(.3,u*u+v*v)
        out.append((points[i][0]+k*u,points[i][1]+k*v))
    return out


def glatt(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    n, fine = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(p[0]))))
    fine.append(tuple(points[-1]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append(tuple(a+t*(b-a) for a,b in zip(p,q)))
            walked += step
        walked -= l
    out.append(fine[-1])
    return [(p[0],p[1],atan2(b[1]-a[1],b[0]-a[0]),*p[2:]) for p,a,b in zip(out,out[:1]+out,out[1:]+out[-1:])]


def neben(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def abstand(line, x, d):
    """Metres from places to a sampled line, positive on its right-hand side, and the place along it as an index."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    shape = np.broadcast(x,d).shape
    best, side, at = np.full(shape,1e9), np.ones(shape), np.zeros(shape)
    for i,(p,q) in enumerate(zip(line,line[1:])):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        a, b = x-p[0]-t*u, d-p[1]-t*v
        r = np.hypot(a,b)
        near = r < best-1e-9
        side, at, best = np.where(near,np.where(a*v-b*u >= 0.,1.,-1.),side), np.where(near,i+t,at), np.minimum(best,r)
    return side*best, at


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def wand(q, points, z0, z1, t, m, kappe=None):
    """A wall along a line. Its face is on the right-hand side, t metres of it stand on the left."""
    back = parallel(points,-t)
    for a,b,c,e in zip(points,points[1:],back,back[1:]):
        q.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],m)
        q.face([(*e,z0),(*c,z0),(*c,z1),(*e,z1)],m)
        q.face([(*a,z1),(*b,z1),(*e,z1),(*c,z1)],kappe or m)


# --- Roofs and openings ----------------------------------------------------------------------------------------------
def satteldach(q, w, l, z, rise, m='Schiefer', wall=None, o=.09, first='Schiefer dunkel'):
    """A gable roof over a plan of w x l. The ridge runs along u."""
    a, b = w/2+.6*o, l/2+o
    drop = rise*o/(l/2)
    for s in (-1,1):
        pts = [(-a,s*b,z-drop),(a,s*b,z-drop),(a,0.,z+rise),(-a,0.,z+rise)]
        q.face(pts if s < 0 else pts[::-1],m)
        low = [(u,v,h-.045) for u,v,h in pts]
        q.face(low[::-1] if s < 0 else low,'Eiche')
        q.face([low[0],low[1],pts[1],pts[0]] if s < 0 else [low[1],low[0],pts[0],pts[1]],'Weiß')
        for u in (-a,a):
            f = [(u,s*b,z-drop-.045),(u,s*b,z-drop),(u,0.,z+rise),(u,0.,z+rise-.045)]
            q.face(f if s*u < 0 else f[::-1],'Weiß')
        if wall:
            tri = [(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,0.,z+rise)]
            q.face(tri if s > 0 else tri[::-1],wall)
    q.tube((-a,0,z+rise+.005),(a,0,z+rise+.005),.03,first,n=5)


def walmdach(q, w, l, z, rise, m='Schiefer', o=.09, steil=.8, first='Schiefer dunkel'):
    """A hipped roof over a plan of w x l."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-steil*b),.01) if w >= l else (.01,max(.03,b-steil*a))
    base, top = ([(-p,-r),(p,-r),(p,r),(-p,r)] for p,r in ((a,b),(e,g)))
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.005),(s,t,z+rise),.024,first,n=4)
    q.tube((-e,-g,z+rise),(e,g,z+rise),.03,first,n=5)


def mansarde(q, w, l, z, low, high, m='Schiefer', o=.09, first='Schiefer dunkel'):
    """A mansard: a steep lower part of height low and a flat hip above it."""
    a, b = w/2+o, l/2+o
    i = .42*low
    e = max(.03,a-i-.8*(b-i))
    rows = [(a,b,z-.05),(a,b,z),(a-i,b-i,z+low),(a-i+.035,b-i+.035,z+low+.01),(e,.01,z+low+high)]
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in rows],m)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*a,t*b,z+.005),(s*(a-i),t*(b-i),z+low),.024,first,n=4)
            q.tube((s*(a-i),t*(b-i),z+low),(s*e,0.,z+low+high),.024,first,n=4)
    q.tube((-e,0,z+low+high),(e,0,z+low+high),.03,first,n=5)


def fenster(f, u, y, z, w, h, rahmen='Weiß', laden=None, detail=2, glas=None):
    """A casement in the wall v = y with a surround, two panes and open shutters."""
    glas = glas or los.choice(scheiben)
    quad(f,u,y-.01,z-.028,w+.06,h+.056,rahmen)
    if detail < 2:
        quad(f,u,y-.018,z,w,h,glas)
    else:
        for s in (-1,1):
            quad(f,u+s*(w/4+.006),y-.018,z,w/2-.012,.64*h,glas)
        quad(f,u,y-.018,z+.68*h,w-.004,.32*h,glas)
        f.block(u,y-.026,z-.036,w+.09,.05,.024,rahmen)
    if laden:
        for s in (-1,1):
            quad(f,u+s*(.76*w+.036),y-.022,z-.01,.48*w,h+.02,laden)


def gaube(q, u, y, z, w=.3, h=.24, wall='Putz weiß', dach='Schiefer', tief=.5, laden=None):
    """A gabled dormer whose window stands in the plane v = y at height z."""
    q.block(u,y+tief/2,z+h/2,w,tief,h,wall)
    quad(q,u,y-.01,z+.02,.66*w,h-.02,'Weiß')
    quad(q,u,y-.018,z+.045,.5*w,h-.07,los.choice(('smoke','cool','honey')))
    r = .62*w
    for s in (-1,1):
        pts = [(u+s*(w/2+.05),y-.06,z+h-.03),(u+s*(w/2+.05),y+tief+.1,z+h-.03),(u,y+tief+.1,z+h+r-.03),(u,y-.06,z+h+r-.03)]
        q.face(pts if s > 0 else pts[::-1],dach)
    q.face([(u-w/2,y-.004,z+h-.01),(u+w/2,y-.004,z+h-.01),(u,y-.004,z+h+.8*r)],wall)


def schornstein(q, u, v, z0, z1, w=.12, m=None):
    q.block(u,v,(z0+z1)/2,1.25*w,w,z1-z0,m or los.choice(('Klinker','Klinker dunkel','Putz grau')))
    q.block(u,v,z1+.015,1.55*w,1.3*w,.035,'Schiefer dunkel')
    q.block(u,v,z1+.06,.6*w,.5*w,.07,'Eisen')


def fachwerkwand(f, l, y, z, h, n, t=.042, streben=True):
    """The timbers of one storey: sill, rail, plate, posts, and braces in the outer bays and in every third."""
    for k in (t/2,.42*h,h-t/2):
        quad(f,0.,y-.011,z+k-t/2,l,t,'Fachwerk')
    for i in range(n+1):
        quad(f,min(l/2-t/2,max(-l/2+t/2,-l/2+i*l/n)),y-.014,z,t,h,'Fachwerk')
    if streben:
        for i in range(n):
            if i in (0,n-1) or i%3 == 1:
                a, e = -l/2+i*l/n+.6*t, -l/2+(i+1)*l/n-.6*t
                if i < n/2:
                    a, e = e, a
                balken(f,(a,z+.04),(e,z+.42*h-.02),t*.8,y-.0125)


def spitze(q, u, v, z, h=.28, r=.028):
    """A finial with a ball."""
    lathe(q,u,v,[(z,.4*r),(z+.3*h,.4*r),(z+.38*h,r),(z+.5*h,r),(z+.58*h,.3*r),(z+h,.1*r)],'Gold',6)


# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Schlossberg und Lennetal')
BURG = -2.6, 1.8, -.35                                              # the middle of the court and the castle's turn
TAL = -6.                                                           # the floor of the valley
lens = bd.Lens()
town = bd.City('Hagen',1746,near=15.,far=104.,top=.424,level=TAL,turn=.45,shrink=.36,cell=(7.,5.8),storey=.42,pitch=.32,street=.5,warp=.2,
               haze=(.03,.42),sky=.1,paint=60.,start=12.)
town.hill(-29.,45.,9.,3.8)
town.hill(29.,42.,10.,4.2)
town.hill(-7.5,27.,4.6,3.3)                                          # carries the left end of the viaduct, behind the castle
grund = town.base

LENNE = [(44.,-60.),(31.,-50.),(22.5,-42.),(16.,-35.5),(11.4,-30.),(8.,-25.),(6.2,-20.5),(6.,-16.),(7.8,-11.5),(10.8,-7.),(12.8,-2.5),(12.7,2.),(11.,6.5),
         (8.9,11.),(7.,16.),(5.9,21.),(5.6,26.),(6.3,31.),(7.8,36.),(9.6,42.),(10.4,48.),(9.8,54.),(8.2,60.)]
lenne = glatt(LENNE,.4)
grob = [p[:2] for p in lenne[::4]]
WEHR = 13.4                                                         # depth at which the slalom course begins
# The spur: x, d, half the width of its flat top, its height and how steeply it falls.
STUFEN = ((5.95,9.5,-.1,3.1,-.7), (5.6,9.75,-2.55,-.1,-1.36), (5.15,10.,-5.,-2.55,-2.02))    # the garden: u from, to, v from, to, height
KAMM = [(3.1,-4.4,1.9,-2.8,1.35),(4.,-2.2,1.9,-2.2,1.5),(4.9,.5,1.8,-1.6,1.6),(3.2,-.2,1.6,-1.65,1.4),(0.,1.7,3.6,-1.15,1.05),(-3.,3.,4.2,-1.1,1.),(-6.6,3.2,3.3,-1.1,1.),(-7.4,-2.4,2.1,-.55,1.),
        (-10.6,-4.2,2.4,-.55,1.),(-15.,-6.6,2.5,-.3,1.),(-21.,-9.6,2.8,.5,1.),(-29.,-14.,4.,1.8,.9),(-42.,-21.,5.,3.2,.9)]
kamm = [tuple(a+(b-a)*t for a,b in zip(p,q)) for p,q in zip(KAMM,KAMM[1:]) for t in (0.,.12,.25,.38,.5,.62,.75,.88)]+[KAMM[-1]]
_d = np.linspace(-70.,130.,401)
_z, _k = np.array([grund(d) for d in _d]), np.array([town.size(d) for d in _d])


def halb(d):
    """Half the width of the Lenne. It is wider beside the slalom course."""
    return np.interp(d,(8.,13.,30.,36.,60.),(1.75,2.05,1.95,1.5,1.1))


def pegel(d):
    """The level of the water. It drops at the weir."""
    return np.interp(d,_d,_z)-np.interp(d,(WEHR-.1,WEHR+.3,31.,60.),(.26,.66,.6,.4))


def plan(u, v):
    """Scene position of a point in the plan of the castle."""
    x, d, a = BURG
    return x+cos(a)*u-sin(a)*v, d+sin(a)*u+cos(a)*v


def lage(x, d):
    """The plan of the castle at a point of the scene."""
    a, u, v = BURG[2], x-BURG[0], d-BURG[1]
    return cos(a)*u+sin(a)*v, cos(a)*v-sin(a)*u


# The road to the castle climbs from the valley road and turns once.
SCHLOSSWEG = glatt([(-5.,-15.36,-5.97),(-8.4,-13.8,-5.7),(-11.4,-13.2,-4.9),(-14.4,-13.2,-3.9),(-17.2,-13.,-2.9),(-18.9,-12.1,-2.2),(-18.5,-10.9,-1.7),
                    (-15.8,-9.5,-1.2),(-12.8,-7.9,-.82),(-10.4,-6.2,-.62),(-8.6,-4.6,-.52),(-6.95,-2.6,-.42)],.4)


def hoehe(x, d):
    """Height of the ground without the river bed, for numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    base = np.interp(d,_d,_z)-.06*weich((d-8.5)/2.5)
    for a,b,r,q,h in town.bumps:
        base = base+h*np.exp(-((x-a)/r)**2-((d-b)/q)**2)
    top = np.full(np.broadcast(x,d).shape,-99.)
    for a,b,w,z,s in kamm:
        r = np.maximum(0.,np.hypot(x-a,d-b)-w)
        top = np.maximum(top,z-s*(np.sqrt(r*r+.4)-.6325))
    z = .3*np.logaddexp(base/.3,top/.3)
    u, v = lage(x,d)
    z = z-1.45*np.exp(-((v+4.45)/.62)**4)*weich((u+6.2)/1.)*weich((1.4-u)/2.6)            # the ditch before the gate
    for u0,u1,v0,v1,top in STUFEN:
        z = np.where((u > u0-.1) & (u < u1+.05) & (v > v0-.05) & (v < v1+.1),np.minimum(z,top-.3),z)
    r, at = abstand(SCHLOSSWEG[::3],x,d)
    way = np.interp(at,range(len(SCHLOSSWEG[::3])),[p[3] for p in SCHLOSSWEG[::3]])
    part = weich((2.5-np.abs(r))/1.9)*(v < -5.2)
    return z+(way-.03-z)*part


def ufernaehe(x, d):
    """Distance from the edge of the Lenne in metres of the near ground. It is negative in the water."""
    return np.abs(abstand(grob,x,d)[0])/np.interp(d,_d,_k)-halb(d)


def boden(x, d):
    return float(hoehe(x,d))


def hang():
    """Forest floor and meadow, with bare rock where the spur is steep."""
    g = bd._Graph(surface('Hang','75904a',.92))
    fine, wide = g.noise(1.,4.,(2.6,2.6,2.6)), g.noise(1.,2.,(.42,.42,.42))
    grass = g.blend(g.node('MapRange',fine,.3,.7).outputs[0],color('56733a'),color('8ba355'))
    grass = g.blend(g.math('MULTIPLY',g.node('MapRange',wide,.5,.68).outputs[0],.55),grass,color('a3a560'))
    rock = g.blend(g.node('MapRange',g.noise(1.,4.,(1.6,1.6,4.2)),.32,.68).outputs[0],color('6d6355'),color('a99c87'))
    up = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    bare = g.math('ADD',up,g.math('MULTIPLY',g.math('SUBTRACT',fine,.5),.35))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',bare,.44,.55,1.,0.).outputs[0],grass,rock))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4, .05
    g.set(bump.inputs['Height'],fine)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    bd._fade(material('Hang'),town.haze,town.sky)


hang()


def gelaende():
    """The ground up to the painted distance."""
    ds = list(np.arange(-46.,14.,.5))+list(np.arange(14.,60.,.8))+[60.]
    n = 118
    X = np.array([np.linspace(-lens.reach(d)-2.,lens.reach(d)+2.,n+1) for d in ds])
    D = np.repeat(np.array(ds)[:,None],n+1,1)
    Z = hoehe(X,D)-.9*(1.-weich((ufernaehe(X,D)-.6)/.5))               # the bank covers this edge
    points = [tuple(xyz(x,d,z)) for x,d,z in zip(X.ravel(),D.ravel(),Z.ravel())]
    faces = [(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(ds)-1) for j in range(n)]
    mesh('Castle hill',points,faces,'Hang',True)


gelaende()


# --- The Lenne -------------------------------------------------------------------------------------------------------
def strom():
    """The river: green and slow, a little rougher at the banks."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .018
    g.bs.inputs['Roughness'].default_value = .11
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('2c5550'), color('6e9c92')


strom()
bd._fade(material('Fjord'),town.haze,town.sky)


def wasser(name, line, a, b, level, m='Fjord', n=8):
    """A ribbon of water between two offsets of the river. Offsets are functions of d."""
    points, faces = [], []
    for p in line:
        k = town.size(p[1])
        for j in range(n+1):
            x, d = neben(p,(a(p[1])+(b(p[1])-a(p[1]))*j/n)*k)
            points.append(tuple(xyz(x,d,float(level(p[1]))+.008*cos(2.9*x-1.7*d+sin(.9*x+.5*d))+.005*sin(5.1*x+3.3*d))))
    for i in range(len(line)-1):
        faces += [(i*(n+1)+j+1,i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1) for j in range(n)]
    return mesh(name,points,faces,[m],True)


wasser('Lenne',lenne,lambda d: -halb(d)-.32,lambda d: halb(d)+.32,pegel)


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Schloss Hohenlimburg')
RING = [(-1.55,-3.0),(1.9,-3.15),(4.5,-2.5),(5.45,-.6),(5.4,3.0)]    # the curtain wall from the gatehouse round to the New Palas
GANG = .36                                                          # height of the wall walk above the court
burg = city_parts()
Q = Plot(burg,BURG[0],BURG[1],0.,BURG[2])


def wehrgang(q, points, z):
    """The covered wall walk: a timber parapet with openings, posts towards the court and a slate roof."""
    rail, eaves, ridge = z+.25, z+.49, z+.78
    out, mid, inn = parallel(points,.11), parallel(points,-.26), parallel(points,-.64)
    dark, inside = parallel(points,-.1), parallel(points,-.54)
    for i in range(len(points)-1):
        a, b = points[i], points[i+1]
        l = hypot(b[0]-a[0],b[1]-a[1])
        f = Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
        q.face([(*a,z),(*b,z),(*b,rail),(*a,rail)],'Putz weiß')
        q.face([(*dark[i],rail),(*dark[i+1],rail),(*dark[i+1],eaves),(*dark[i],eaves)],'reveal')
        q.face([(*a,rail),(*b,rail),(*dark[i+1],rail),(*dark[i],rail)],'Eiche')
        q.face([(*a,z),(*b,z),(*inside[i+1],z),(*inside[i],z)],'Bohlen')
        q.face([(*inside[i+1],z-.06),(*inside[i],z-.06),(*inside[i],z),(*inside[i+1],z)],'Eiche')
        for k,h in ((z-.05,.045),(rail-.03,.045),(eaves-.045,.045)):
            f.block(0,-.012,k+h/2,l+.02,.05,h,'Fachwerk')
        n = max(2,round(l/.34))
        for j in range(n+1):
            u = (j/n-.5)*(l-.05)
            f.block(u,-.008,(z+eaves)/2,.042,.046,eaves-z,'Fachwerk')
            if j < n and j%3 == 1:
                balken(f,(u+.04,z),(u+l/n-.04,rail-.04),.034,-.003)
            if j%2 == 0:
                f.block(u*.97,.52,(z+eaves)/2,.045,.045,eaves-z,'Eiche')
        f.block(0,.52,z+.17,l*.97,.025,.025,'Eiche')
        q.face([(*out[i],eaves-.02),(*out[i+1],eaves-.02),(*mid[i+1],ridge),(*mid[i],ridge)],'Schiefer')
        q.face([(*mid[i],ridge),(*mid[i+1],ridge),(*inn[i+1],eaves-.02),(*inn[i],eaves-.02)],'Schiefer')
        q.face([(*out[i+1],eaves-.055),(*out[i],eaves-.055),(*inn[i],eaves-.055),(*inn[i+1],eaves-.055)],'Eiche')
        q.face([(*out[i],eaves-.055),(*out[i+1],eaves-.055),(*out[i+1],eaves-.02),(*out[i],eaves-.02)],'Fachwerk')
        q.tube((*mid[i],ridge+.004),(*mid[i+1],ridge+.004),.026,'Schiefer dunkel',n=5)


def tuermchen(q, u, v, r, z0, z1, h, m='Bruchstein hell'):
    """A corner turret under a pointed slate roof."""
    lathe(q,u,v,[(z0,1.08*r),(z0+.9,r),(z1-.42,r),(z1-.36,1.08*r),(z1,1.08*r)],m,14)
    lathe(q,u,v,[(z1-.36,1.1*r),(z1-.32,1.1*r)],'Fachwerk',14)
    lathe(q,u,v,[(z1-.03,1.28*r),(z1+.01,1.28*r),(z1+.3*h,.82*r),(z1+h,.02)],'Schiefer',14)
    spitze(q,u,v,z1+h-.03,.26)
    for k in range(-1,3):
        f = Plot(q,u,v,0.,k*pi/4)
        quad(f,0.,-1.085*r-.012,z1-.27,.12,.17,'smoke')
        quad(f,0.,-1.085*r-.006,z1-.295,.17,.22,'Weiß')


def bergfried(q, u, v, r=.8, h=2.75):
    """The keep: cut down after the lightning of 1811 and closed with a low slate cap."""
    lathe(q,u,v,[(-1.7,1.12*r),(-.7,1.04*r),(.3,r),(h-.3,.97*r),(h-.24,1.05*r),(h-.1,1.05*r),(h-.06,1.*r),(h,1.*r)],'Bruchstein',32)
    lathe(q,u,v,[(h-.03,1.16*r),(h+.02,1.16*r),(h+.42,.62*r),(h+.78,.03)],'Schiefer',32)
    spitze(q,u,v,h+.74,.34)
    for k in range(-4,6):
        f = Plot(q,u,v,0.,k*pi/8)
        f.block(0.,-1.02*r,h-.32,.07,.1,.1,'Werkstein')
    for a,z in ((-.5,.6),(.35,1.3),(-.1,1.95),(1.,1.9),(-1.1,1.4)):
        f = Plot(q,u,v,0.,a)
        quad(f,0.,-1.005*r-.012,z-.03,.12,.34,'Werkstein')
        quad(f,0.,-1.005*r-.018,z,.05,.28,'reveal')


def torhaus(q, u, v):
    """The gatehouse beside the keep: rubble below, timber framing above, a clock on its hipped roof."""
    w, l = 1.8, 1.6
    g = Plot(q,u,v)
    g.block(0,0,0.,w,l,3.,'Bruchstein')
    f = g
    y = -l/2
    for s in (-1,1):
        f.block(s*(w/2-.06),y-.02,0.,.16,.1,3.,'Werkstein')
    # The gate under a pointed arch, in a recess for the raised bridge.
    quad(f,0.,y-.012,-.45,.98,1.36,'Werkstein')
    arch(f,0.,y-.02,-.45,.66,.98,.33,'reveal',10)
    f.block(0.,y+.02,-.42,.96,.3,.06,'Bohlen')
    for s in (-1,1):
        f.tube((s*.33,y-.02,.78),(s*.33,y-1.5,-.32),.016,'Eisen',n=4)
        quad(f,s*.33,y-.026,.72,.07,.12,'reveal')
        fenster(f,s*.48,y,1.02,.17,.27,'Werkstein')
    f.block(0.,y-.03,.98,.28,.05,.3,'Gold')
    quad(f,0.,y-.058,.99,.22,.24,'Verkehrsrot')
    g.block(0,0,1.78,w+.12,l+.12,.6,'Putz weiß')
    for k,e,span,p in seiten(g,w+.12,l+.12):
        n = 5 if k%2 == 0 else 4
        fachwerkwand(e,span,p,1.48,.6,n)
        for i in range(1,n-1):
            fenster(e,(i+.5)*span/n-span/2,p-.006,1.77,.17,.22,'Weiß',None,1)
    walmdach(g,w+.12,l+.12,2.09,1.05,'Schiefer',.1,.62)
    g.block(0,0,3.12,.36,.36,.42,'Schieferwand')
    for k,e,span,p in seiten(g,.36,.36):
        lathe_ring = [(.12*cos(2*pi*i/14),.12*sin(2*pi*i/14)) for i in range(14)]
        e.face([(a,p-.014,3.16+b) for a,b in lathe_ring],'Weiß')
        balken(e,(0.,3.16),(.0,3.25),.02,p-.02,'Schwarz')
        balken(e,(0.,3.16),(.06,3.19),.02,p-.02,'Schwarz')
    lathe(g,0,0,[(3.32,.3),(3.36,.3),(3.5,.16),(3.62,.14),(3.95,.015)],'Schiefer',8,pi/8)
    spitze(g,0,0,3.92,.3)


def zugbruecke(q, u):
    """The way over the ditch: a wooden deck on chains and a stone arch."""
    v0, v1 = -3.62, -5.35
    q.block(u,-4.05,-.37,.72,.86,.07,'Bohlen')
    for i in range(9):
        q.block(u,-3.66-.1*i,-.33,.7,.07,.018,'Eiche')
    q.block(u,-4.98,-.95,.94,1.02,1.12,'Bruchstein')
    for s in (-1,1):
        q.block(u+s*.42,-5.,-.26,.1,1.1,.26,'Bruchstein')
        q.block(u+s*.42,-5.,-.12,.14,1.14,.035,'Werkstein')
    q.block(u,-5.,-.385,.76,1.08,.02,'Pflaster')


def neuer_palas(q):
    """The New Palas of the eighteenth century: two tall plastered storeys, a mansard and a flight of steps to the court."""
    u, v, w, l = 2.15, 4.15, 6.1, 2.3
    g = Plot(q,u,v)
    h, s = 2.06, .84
    g.block(0,0,.0,w,l,3.4,'Bruchstein hell')
    g.block(0,0,h/2+.13,w+.02,l+.02,h-.26,'Putz Schloss')
    g.block(0,0,h+.02,w+.12,l+.12,.07,'Werkstein hell')
    g.block(0,0,1.16,w+.05,l+.05,.035,'Werkstein hell')
    for k,f,span,y in seiten(g,w+.02,l+.02):
        n = 11 if k%2 == 0 else 3
        for e in (-1,1):
            for j in range(9):
                quad(f,e*(span/2-(.075 if j%2 else .055)),y-.008,.27+j*.2,.15 if j%2 else .11,.18,'Werkstein')
        for i in range(n):
            c = ((i+.5)/n-.5)*(span-.2)
            for z in (.42,1.3):
                if k%2 == 0 and i == 5 and z < 1.:
                    continue
                fenster(f,c,y,z,.21,.46,'Werkstein hell')
    f = g
    y = -l/2-.01
    f.block(0.,y-.04,.72,.62,.1,1.,'Werkstein hell')                 # portal with the arms above it
    arch(f,0.,y-.096,.27,.34,.72,.17,'Eiche',8)
    f.block(0.,y-.05,1.3,.72,.16,.06,'Werkstein')
    f.block(0.,y-.05,1.46,.26,.08,.28,'Gold')
    for e in (-1,1):
        for i in range(5):
            f.block(e*(.32+.13*i),y-.24,.245-.05*i-.12,.14,.34,.24,'Werkstein')
        f.tube((e*.3,y-.4,.5),(e*.95,y-.4,.28),.012,'Eisen',n=4)
        f.tube((e*.95,y-.4,.0),(e*.95,y-.4,.3),.012,'Eisen',n=4)
    f.block(0.,y-.24,.125,.52,.4,.27,'Werkstein')
    mansarde(g,w+.02,l+.02,h+.05,.72,.52)
    for i in range(5):
        gaube(g,(i-2)*1.12,-l/2-.03,h+.14,.32,.3,'Putz weiß','Schiefer',.55)
    for e in (-1,1):
        for f in (Plot(g,0,0,0,pi/2),):
            gaube(f,e*.5,-w/2-.03,h+.14,.3,.3,'Putz weiß','Schiefer',.55)
    for c,t in ((-2.1,.25),(-.55,.2),(1.0,.25),(2.3,.1)):
        schornstein(g,c,t,h+.8,h+1.62,.16,'Klinker dunkel')


def alter_palas(q):
    """The Old Palas: rubble below, a timber-framed storey above, two gables towards the court and a stair turret."""
    u, v, w, l = -3.2, 3.55, 4.6, 2.
    g = Plot(q,u,v)
    g.block(0,0,-.3,w,l,2.6,'Bruchstein hell')
    g.block(0,-.05,1.34,w,l+.1,.72,'Putz weiß')
    for k,f,span,y in seiten(g,w,l):
        y -= 0. if k%2 else .05
        n = 9 if k%2 == 0 else 4
        fachwerkwand(f,span,y,.98,.72,n)
        for i in range(n):
            c = ((i+.5)/n-.5)*span
            if i%2 == 1:
                fenster(f,c,y-.006,1.31,.2,.27,'Weiß')
            if i%2 == 0 and k%2 == 0:
                fenster(f,c,y+.05,.32,.2,.34,'Werkstein')
    arch(g,-.52,-l/2-.02,.0,.4,.68,.2,'Eiche',8)
    satteldach(g,w,l+.1,1.7,1.12,'Schiefer','Putz weiß')
    for c in (-1.25,.55):
        # A cross gable over the timber storey.
        e = Plot(g,c,-l/2-.05)
        e.block(0.,.3,1.95,.92,.6,.52,'Putz weiß')
        fachwerkwand(e,.92,.0,1.7,.5,3,.036,False)
        fenster(e,0.,-.006,1.93,.19,.24,'Weiß')
        satteldach(Plot(e,0.,.45,0.,pi/2),1.05,.92,2.2,.55,'Schiefer','Putz weiß',.07)
        balken(e,(-.46,2.2),(0.,2.74),.036,-.012)
        balken(e,(.46,2.2),(0.,2.74),.036,-.012)
        balken(e,(0.,2.2),(0.,2.72),.034,-.011)
    t = Plot(g,1.98,-l/2-.16)
    lathe(t,0,0,[(-.3,.42),(2.3,.42),(2.34,.46),(2.42,.46)],'Putz Schloss',8,pi/8)
    lathe(t,0,0,[(2.4,.54),(2.44,.54),(2.72,.36),(3.62,.02)],'Schiefer',8,pi/8)
    spitze(t,0,0,3.58,.32)
    for k in range(-1,3):
        f = Plot(t,0,0,0.,k*pi/4)
        for j in range(3):
            fenster(f,0.,-.388,.42+.62*j+.12*(k+1),.13,.24,'Werkstein',None,1)
    quad(t,0.,-.398,0.,.26,.46,'Eiche')
    for c in (-2.,-.35,1.2):
        schornstein(g,c,.22,2.3,3.12,.14,'Klinker dunkel')


def westfluegel(q):
    """The low wing between the keep and the Old Palas, with the open gallery along the court."""
    g = Plot(q,-5.05,1.1,0.,pi/2)                                    # its front looks to the court
    g.block(0,0,-.2,3.,.9,2.4,'Bruchstein hell')
    satteldach(g,3.,1.3,1.,.52,'Schiefer','Putz weiß',.08)
    for i in range(6):
        c = (i-2.5)*.5
        g.block(c,-.66,.5,.05,.05,1.,'Eiche')
        if i < 5:
            quad(g,c+.25,-.46,.08,.3,.62,los.choice(('Eiche','smoke','Eiche','honey')))
    g.block(0,-.66,.99,2.7,.06,.06,'Eiche')


def brunnen(q, u, v):
    """The deep well, under a little slate roof."""
    lathe(q,u,v,[(0.,.27),(.05,.27),(.06,.23),(.27,.23),(.28,.26),(.33,.26)],'Werkstein',14)
    lathe(q,u,v,[(.331,.19),(.332,.19)],'reveal',14)
    for s in (-1,1):
        q.block(u+s*.24,v,.42,.045,.05,.84,'Eiche')
    satteldach(Plot(q,u,v),.62,.5,.82,.24,'Schiefer',None,.05)
    q.tube((u-.24,v,.62),(u+.24,v,.62),.035,'Bohlen',n=6)
    q.tube((u,v,.6),(u,v,.4),.008,'Eisen',n=3)


HOF = [(-4.9,-2.7),(-1.5,-2.8),(1.9,-2.95),(4.4,-2.35),(5.25,-.55),(5.2,3.1),(-4.7,3.1)]
Q.face([(u,v,0.) for u,v in HOF],'Hofpflaster')
wand(Q,RING,-2.1,GANG,.36,'Bruchstein')
wand(Q,[(-5.6,2.9),(-5.62,-.2),(-5.3,-2.),(-4.6,-2.85),(-3.3,-2.95)],-2.2,.5,.36,'Bruchstein','Werkstein')
wehrgang(Q,RING,GANG)
tuermchen(Q,4.62,-2.58,.44,-2.1,1.32,1.25)
tuermchen(Q,5.42,3.1,.36,-2.1,1.7,1.2)
bergfried(Q,-4.45,-1.55)
torhaus(Q,-2.45,-2.7)
zugbruecke(Q,-2.45)
neuer_palas(Q)
alter_palas(Q)
westfluegel(Q)
brunnen(Q,.75,1.15)
burg.draw('Schloss Hohenlimburg',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Schlossgarten')
garten = city_parts()
G = Plot(garten,BURG[0],BURG[1],0.,BURG[2])
blumen = Batch([foliage('Blüte '+h,h) for h in ('d9486b','f0c04a','f3efe2','b75aa8','e8743f','5f8a44','7ba453')])


def stuetzmauer(q, points, z):
    """A retaining wall with buttresses, a coping and a low parapet."""
    wand(q,points,-5.6,z+.13,.2,'Bruchstein hell')
    wand(q,parallel(points,.035),z+.12,z+.17,.27,'Werkstein hell')
    for a,b in zip(points,points[1:]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        f = Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
        n = max(1,round(l/1.15))
        for j in range(n+1):
            u = (j/n-.5)*(l-.16)
            f.block(u,-.05,z-1.6,.15,.12,3.2,'Werkstein')
            f.face([(u-.075,-.11,z),(u+.075,-.11,z),(u+.075,0.,z+.09),(u-.075,0.,z+.09)],'Werkstein hell')


def kegel(q, u, v, z, h=.42, r=.13):
    """A yew cut to a cone."""
    lathe(q,u,v,[(z,.8*r),(z+.12*h,r),(z+.6*h,.5*r),(z+h,.015)],'Buchs',9)


def beet(q, u0, u1, v0, v1, z, seed):
    """One quarter of a parterre: box hedges, a scroll of flowers and a ball in the middle."""
    r = Random(seed)
    m, n, t, h = (u0+u1)/2, (v0+v1)/2, .055, .085
    q.face([(u0,v0,z+.012),(u1,v0,z+.012),(u1,v1,z+.012),(u0,v1,z+.012)],'Beet')
    for v in (v0,v1):
        q.block(m,v,z+h/2,u1-u0+t,t,h,'Buchs')
    for u in (u0,u1):
        q.block(u,n,z+h/2,t,v1-v0-t,h,'Buchs')
    a, b = (u1-u0)*.3, (v1-v0)*.3
    for i in range(12):
        e, f = 2*pi*i/12, 2*pi*(i+1)/12
        q.tube((m+a*cos(e),n+b*sin(e),z+.04),(m+a*cos(f),n+b*sin(f),z+.04),.032,'Buchs',n=5)
    lathe(q,m,n,[(z,.05),(z+.07,.1),(z+.15,.08),(z+.2,.02)],'Buchs',8)
    tones = r.sample((0,1,2,3,4),2)
    for i in range(110):
        u, v = r.uniform(u0+.06,u1-.06), r.uniform(v0+.06,v1-.06)
        w = ((u-m)/a)**2+((v-n)/b)**2
        if .7 < w < 1.35:
            continue
        x, d, y = q.point(u,v,z+.02)
        c, l = xyz(x,d,y+r.uniform(.035,.075)), r.uniform(.026,.04)
        s = xyz(cos(i),sin(i),.35)*l
        o = xyz(-sin(i),cos(i),.5)*l
        blumen.face([c-s,c-o,c+s,c+o],tones[w > 1.] if r.random() < .72 else r.choice((5,6)))


for i,(u0,u1,v0,v1,z) in enumerate(STUFEN):
    G.face([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],'Kies')
    stuetzmauer(G,[(u0-.1,v1+(.0 if i else -1.6)),(u0-.1,v0),(u1,v0),(u1,v1+.1)],z)
    m, w = (u0+u1)/2, .5*(u1-u0)-.3
    for s in (-1,1):
        a, b = m+s*.3, m+s*(w-.02)
        beet(G,min(a,b),max(a,b),v0+.42,v1-.62,z,31+7*i+s)
        for u in (m+s*.24,m+s*(w+.08)):
            kegel(G,u,v0+.3,z)
            kegel(G,u,v1-.5,z)
    if i:
        # Steps up to the next terrace, along its wall.
        for j in range(6):
            G.block(m,v1-.05-.09*(5-j),z+.055*(j+1),.42,.1,.11*(j+1),'Werkstein hell')
        for s in (-1,1):
            G.block(m+s*.25,v1-.28,z+.2,.07,.6,.44,'Bruchstein hell')
    if i == 1:
        lathe(G,m,(v0+v1)/2-.1,[(z,.3),(z+.09,.3),(z+.1,.32),(z+.12,.32)],'Werkstein hell',16)
        lathe(G,m,(v0+v1)/2-.1,[(z+.121,.25),(z+.122,.25)],'Fjord',16)
        lathe(G,m,(v0+v1)/2-.1,[(z+.1,.05),(z+.26,.035),(z+.28,.12),(z+.31,.12)],'Werkstein',10)
# The garden house at the far corner looks down the valley.
g = Plot(G,8.75,2.45,STUFEN[0][4],.25)
lathe(g,0,0,[(0.,.5),(.06,.5),(.07,.43),(.86,.43),(.88,.5),(.94,.5)],'Putz creme',8,pi/8)
lathe(g,0,0,[(.93,.6),(.96,.6),(1.1,.42),(1.32,.32),(1.42,.14),(1.6,.03)],'Schiefer',8,pi/8)
spitze(g,0,0,1.56,.24)
for k in range(-2,3):
    f = Plot(g,0,0,0.,k*pi/4)
    if k == -1:
        quad(f,0.,-.405,.07,.2,.5,'Läden')
    else:
        fenster(f,0.,-.4,.26,.17,.4,'Weiß',None,1)
G.block(5.7,2.2,-1.,.5,1.3,1.9,'Bruchstein hell')                  # the postern that leads into the garden
satteldach(Plot(G,5.7,2.2,0.,pi/2),1.3,.5,-.05,.24,'Schiefer','Bruchstein hell',.05)
garten.draw('Schlossgarten',0,0,0)
blumen.flush('Terrace flowers')


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Vorburg und Schlossweg')
wege = city_parts()


def band(q, line, a, b, m, lift=.03, base=None, n=3):
    """A strip of road between two offsets of a sampled line, laid over the ground or at the height the line carries."""
    rows = []
    for p in line:
        row = []
        for j in range(n+1):
            x, d = neben(p,a+(b-a)*j/n)
            row.append((x,d,(boden(x,d) if base is None else base(p))+lift))
        rows.append(row)
    for s,t in zip(rows,rows[1:]):
        for j in range(n):
            q.face([s[j],s[j+1],t[j+1],t[j]],m)


def mauer(q, line, tops, deep, t, m, kappe=None, over=.03):
    """A free-standing wall whose crest follows a list of heights."""
    a, b = parallel(line,t/2), parallel(line,-t/2)
    e, f = parallel(line,t/2+over), parallel(line,-t/2-over)
    for i in range(len(line)-1):
        u, v = tops[i], tops[i+1]
        q.face([(*a[i],u-deep),(*a[i+1],v-deep),(*a[i+1],v),(*a[i],u)],m)
        q.face([(*b[i+1],v-deep),(*b[i],u-deep),(*b[i],u),(*b[i+1],v)],m)
        c = kappe or m
        q.face([(*e[i],u+.035),(*e[i+1],v+.035),(*f[i+1],v+.035),(*f[i],u+.035)],c)
        q.face([(*e[i],u-.01),(*e[i+1],v-.01),(*e[i+1],v+.035),(*e[i],u+.035)],c)
        q.face([(*f[i+1],v-.01),(*f[i],u-.01),(*f[i],u+.035),(*f[i+1],v+.035)],c)
    for i,j in ((0,1),(-1,-2)):
        c, g = (a[i],b[i]) if i else (b[i],a[i])
        q.face([(*c,tops[i]-deep),(*g,tops[i]-deep),(*g,tops[i]),(*c,tops[i])],m)


band(wege,SCHLOSSWEG,-.4,.4,'Pflaster',.045,lambda p: p[3])
for s in (-1,1):
    band(wege,SCHLOSSWEG,s*.46-.06,s*.46+.06,'Werkstein',.06,lambda p: p[3],1)
aussen = [neben(p,.66) for p in SCHLOSSWEG[3:-7]]
mauer(wege,aussen,[p[3]+.2 for p in SCHLOSSWEG[3:-7]],1.5,.14,'Bruchstein','Werkstein')
vorburg = city_parts()
V = Plot(vorburg,-10.9,-3.1,-.5,-.35)
V.face([(-2.3,-1.9,.0),(1.9,-1.7,.0),(2.6,.9,.0),(-1.9,1.6,.0)],'Pflaster')


def vorwerk(q):
    """The outbuilding of 1741: timber framing over a stone storey, one end on the stump of a round tower."""
    g = Plot(q,-.2,.55)
    w, l = 3.7, 1.5
    g.block(0,0,-.1,w,l,1.5,'Bruchstein hell')
    g.block(0,-.04,1.,w,l+.08,.72,'Putz weiß')
    for k,f,span,y in seiten(g,w,l):
        y -= 0. if k%2 else .04
        n = 8 if k%2 == 0 else 3
        fachwerkwand(f,span,y,.65,.7,n)
        for i in range(n):
            c = ((i+.5)/n-.5)*span
            if i%2:
                fenster(f,c,y-.006,.97,.2,.26,'Weiß','Läden' if k%2 == 0 else None)
            elif k%2 == 0:
                fenster(f,c,y+.04,.2,.18,.24,'Werkstein')
    arch(g,.23,-l/2-.02,0.,.44,.58,.16,'Eiche',8)
    satteldach(g,w,l+.08,1.36,.98,'Schiefer','Putz weiß')
    for c in (-1.1,.1,1.3):
        gaube(g,c,-l/2+.1,1.44,.3,.26,'Putz weiß','Schiefer',.6)
    schornstein(g,-.6,.1,2.1,2.75,.14,'Klinker dunkel')
    lathe(q,-1.95,.0,[(-2.6,.95),(.5,.86),(.56,.92),(.64,.92)],'Bruchstein',18)


vorwerk(V)
ENDE = min(SCHLOSSWEG,key=lambda p: hypot(p[0]+9.9,p[1]+5.7))
T = Plot(vorburg,ENDE[0],ENDE[1],ENDE[3]-.02,ENDE[2]-pi/2)
for s in (-1,1):
    T.block(s*.76,0.,.35,.66,1.05,1.9,'Bruchstein')                # the piers beside the passage
T.block(0.,0.,1.,.86,1.05,.36,'Bruchstein')
for y,m in ((-.535,1),(.535,-1)):
    f = Plot(T,0,0,0.,0. if m > 0 else pi)
    arch(f,0.,-.54,-.05,.84,.92,.38,'reveal',10)
    f.block(0.,-.55,.98,.16,.05,.18,'Werkstein')
T.block(0.,0.,1.62,2.3,1.17,.7,'Putz weiß')
for k,f,span,y in seiten(T,2.3,1.17):
    n = 6 if k%2 == 0 else 3
    fachwerkwand(f,span,y,1.27,.7,n)
    for i in range(1,n,2):
        fenster(f,((i+.5)/n-.5)*span,y-.006,1.58,.19,.25,'Weiß')
satteldach(T,2.3,1.17,1.97,.86,'Schiefer','Putz weiß')
schornstein(T,.7,.12,2.5,3.1,.13)
for s,l in ((-1,2.2),(1,1.1)):
    line = [T.point(s*1.08,0.)[:2],T.point(s*(1.08+l),.3)[:2]]
    line = line if s > 0 else line[::-1]
    mauer(vorburg,line,[ENDE[3]+.72]*2,2.6,.2,'Bruchstein','Werkstein',.04)
vorburg.draw('Vorburg',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Lenne und Wildwasserpark')
def wildwasser():
    """Green water that breaks into foam where the mesh says so."""
    g = bd._Graph(surface('Whitewater','35584f',.1))
    way = g.node('Attribute',attribute_name='Stroemung').outputs['Vector']
    share = g.node('Attribute',attribute_name='Schaum').outputs['Fac']

    def rausch(stretch, detail):
        return g.node('TexNoise',g.node('VectorMath',way,stretch,operation='MULTIPLY').outputs[0],None,1.,detail,.62).outputs[0]
    field = g.math('ADD',g.math('MULTIPLY',rausch((3.4,1.3,1.),4.),.6),g.math('MULTIPLY',rausch((9.,5.,1.),5.),.4))
    foam = g.node('MapRange',field,g.math('SUBTRACT',.74,g.math('MULTIPLY',share,.5)),g.math('SUBTRACT',.86,g.math('MULTIPLY',share,.42))).outputs[0]
    white = g.blend(g.node('MapRange',rausch((12.,2.,1.),3.),.36,.62).outputs[0],color('a4c0bc'),color('f2f5f0'))
    g.set(g.bs.inputs['Base Color'],g.blend(foam,color('3d6a60'),white))
    g.set(g.bs.inputs['Roughness'],g.math('ADD',.1,g.math('MULTIPLY',foam,.5)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6, .05
    g.set(bump.inputs['Height'],field)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


wildwasser()


def gischt(name, line, a, b, level, foam, n=8):
    """Broken water between two offsets of the river. level and foam are functions of the metres walked, d and the share across."""
    points, faces, way, share, walked = [], [], [], [], 0.
    for i,p in enumerate(line):
        walked += hypot(p[0]-line[i-1][0],p[1]-line[i-1][1]) if i else 0.
        for j in range(n+1):
            r = (a+(b-a)*j/n)*town.size(p[1])
            x, d = neben(p,r)
            points.append(tuple(xyz(x,d,level(walked,p[1],j/n))))
            way += (r,walked,0.)
            share.append(foam(walked,p[1],j/n))
    for i in range(len(line)-1):
        faces += [(i*(n+1)+j+1,i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1) for j in range(n)]
    ob = mesh(name,points,faces,['Whitewater'],True)
    ob.data.attributes.new('Stroemung','FLOAT_VECTOR','POINT').data.foreach_set('vector',way)
    ob.data.attributes.new('Schaum','FLOAT','POINT').data.foreach_set('value',share)


ufer = city_parts()
for side in (-1,1):
    rows = []
    for p in lenne:
        k, h, w = town.size(p[1]), float(halb(p[1])), float(pegel(p[1]))
        row = []
        for j,r in enumerate((h-.35,h+.03,h+.24,h+.65,h+1.75)):
            x, d = neben(p,side*r*k)
            top = boden(x,d)+.03
            row.append((x,d,(w-.6,w-.05,w+.12,w+.12+.6*(top-w-.12),top)[j]))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for j in range(4):
            f = [a[j],a[j+1],b[j+1],b[j]]
            ufer.face(f if side > 0 else f[::-1],'Uferstein' if j < 3 else 'Hang')
ufer.draw('Bank',0,0,0)

fein = glatt(LENNE,.2)
oben = lambda d: float(np.interp(d,_d,_z))
KANAL = [p for p in fein if WEHR-.7 < p[1] < 30.6]                   # the slalom course, on the right-hand side of the river
LEIT = .42                                                          # offset of the guide wall
gischt('Wildwasser • Kanal',KANAL,LEIT,1.98,
       lambda s,d,t: oben(d)-.262+.03*min(1.,s)-.34*min(1.,s/18.)+.045*sin(3.1*s+1.7*sin(5.*t+.9*s))*min(1.,s)+.02*sin(7.3*s+9.*t),
       lambda s,d,t: min(1.,max(0.,(s-.3)*.9))*(.62+.34*sin(1.35*s+2.2*t)))
gischt('Wildwasser • Wehr',[p for p in fein if WEHR-.15 < p[1] < WEHR+2.6],-2.3,LEIT,
       lambda s,d,t: oben(d)-.245-.4*float(weich(s/.62))+.03*sin(9.*t+5.*s)*min(1.,s),
       lambda s,d,t: min(1.,s*3.)*max(0.,1.05-.4*s))
park = city_parts()
leit = KANAL[::2]
mauer(park,[neben(p,(LEIT-.05)*town.size(p[1])) for p in leit],[oben(p[1])-.13 for p in leit],.9,.15,'Beton','Beton',.0)
for i,p in enumerate(KANAL[12:-8:9]):
    # Boulders and blocks that make the eddies.
    k = town.size(p[1])
    x, d = neben(p,(LEIT+.24 if i%2 else 1.78)*k)
    lathe(park,x,d,[(oben(d)-.6,.2*k),(oben(d)-.24,.19*k),(oben(d)-.1,.1*k)],'Uferstein',6,i)


def tor(q, p, r, i):
    """A slalom gate: two striped poles on a wire across the course."""
    k, z = town.size(p[1]), oben(p[1])
    a, b = neben(p,(LEIT-.05)*k), neben(p,2.3*k)
    for x,d in (a,b):
        q.vertical(x,d,z-.4,z+.68*k,.012*k,'Blech',n=5)
    q.tube((*a,z+.66*k),(*b,z+.66*k),.006*k,'Blech',n=3)
    farbe = 'Verkehrsrot' if i%4 == 3 else 'Verkehrsgrün'
    for s in (-1,1):
        x, d = neben(p,(r+s*.2)*k)
        for j in range(5):
            q.vertical(x,d,z+(.04+.12*j)*k,z+(.16+.12*j)*k,.028*k,farbe if j%2 == 0 else 'Weiß',n=5)


def kanu(q, x, d, z, turn, l=.95, tone='Verkehrsrot', jacke='Gelb'):
    """A kayak with its paddler, the bow towards +u."""
    f = Plot(q,x,d,z,turn)
    n = 8
    rows = []
    for u,w,h in ((-.5,.01,.07),(-.36,.055,.05),(-.12,.09,.045),(.1,.09,.045),(.36,.055,.055),(.5,.01,.085)):
        rows.append([(u*l,w*l*cos(2*pi*j/n),h*l+.04*l*sin(2*pi*j/n)*(1. if w > .02 else .3)) for j in range(n)])
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            f.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tone)
    f.tube((-.02*l,0,.07*l),(.01*l,0,.27*l),.055*l,jacke,.045*l,n=6)
    lathe(f,.015*l,0.,[(.28*l,.03*l),(.32*l,.052*l),(.37*l,.045*l),(.4*l,.01*l)],'Weiß' if tone != 'Weiß' else 'Blau',7)
    f.tube((.07*l,-.33*l,.14*l),(.07*l,.33*l,.25*l),.011*l,'Schwarz',n=4)
    for s in (-1,1):
        f.block(.07*l,s*.36*l,(.195+.06*s)*l,.02*l,.13*l,.055*l,'Weiß')


for name,tone in (('Verkehrsgrün','2f9a56'),('Gelb','f2c23c'),('Blau','2f69ad'),('Türkis','2fa7a5'),('Orange','ea7a2c')):
    surface(name,tone,.45)
tore = KANAL[9:-8:11]
for i,p in enumerate(tore):
    tor(park,p,(.95,1.35,1.1,1.5)[i%4],i)
bunt = ('Verkehrsrot','Gelb','Blau','Orange','Türkis','Weiß')
for i,(j,r,a) in enumerate(((13,1.1,.3),(31,1.35,-.4),(52,1.,.2),(74,1.3,.5))):
    p = KANAL[j]
    s = .2*j
    kanu(park,*neben(p,r*town.size(p[1])),oben(p[1])-.2-.34*min(1.,s/18.),p[2]+a,1.05*town.size(p[1]),bunt[i],bunt[(i+2)%5])
for i,(d,r,a) in enumerate(((9.,.5,2.9),(7.6,-.4,3.4),(4.8,.7,3.),(33.5,.2,.2),(-22.,.3,2.8),(-24.4,-.5,3.),(-31.5,.2,2.9))):
    p = min(fein,key=lambda q: abs(q[1]-d))
    kanu(park,*neben(p,r),float(pegel(p[1]))+.01,p[2]+a-pi,1.05*town.size(d),bunt[(i+3)%6],bunt[(i+1)%5])
# Path and stands on the right bank.
pfad = [p for p in lenne if 1.5 < p[1] < 34.]
rand = lambda p: float(halb(p[1]))
for a,b in zip(pfad,pfad[1:]):
    k = [town.size(q[1]) for q in (a,b)]
    q = [neben(a,(rand(a)+.95)*k[0]),neben(a,(rand(a)+1.45)*k[0]),neben(b,(rand(b)+1.45)*k[1]),neben(b,(rand(b)+.95)*k[1])]
    park.face([(x,d,boden(x,d)+.06) for x,d in q],'Kies')
for i,j in ((0,15),(1,37)):
    p = KANAL[j]
    k = town.size(p[1])
    x, d = neben(p,(rand(p)+.62)*k)
    f = Plot(park,x,d,boden(x,d),p[2]+pi,k)                          # its front looks across the course
    for s in range(3):
        f.block(0.,.15*s-.15,.03+.05*s,2.1,.15,.14+.1*s,'Putz grau')
        f.block(0.,.15*s-.17,.115+.1*s,2.04,.09,.025,'Eiche')
park.draw('Wildwasserpark',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Strassen und Bahn')
TALSTRASSE = glatt([(-32.,-25.),(-26.,-21.2),(-19.,-18.4),(-12.,-16.7),(-5.6,-16.),(0.,-16.4),(3.4,-17.)],.5)
BRUECKE = (3.4,-17.), (9.4,-18.1)
RECHTS = glatt([(9.4,-18.1),(12.6,-16.9),(14.4,-13.),(15.2,-7.),(15.6,-2.),(15.7,2.2)],.5)
SUED = glatt([(12.28,-17.8),(15.2,-21.5),(17.6,-27.),(19.4,-34.),(20.6,-44.)],.5)
WERKSTRASSE = glatt([(-7.2,-16.83),(-7.4,-21.),(-7.6,-27.),(-7.4,-34.),(-6.8,-46.)],.6)
BAHN = glatt([(31.,-46.),(25.6,-32.),(21.4,-20.),(19.2,-10.),(18.3,0.),(17.4,6.),(15.2,11.),(12.4,16.),(10.2,21.),(9.3,26.),(9.7,31.),(11.2,36.),(12.8,42.),(13.8,48.),
              (13.6,54.),(12.6,60.)],.4)
gleis = [p[:2] for p in BAHN[::5]]


EINMUENDUNG = ((12.3,-17.9),(-7.2,-16.95),(-5.,-15.2))


def strasse(line, w=.62, steig=True):
    band(wege,line,-w,w,'Asphalt',.05)
    for s in (-1,1):
        for a,b,m,h in ((w,w+.06,'Werkstein hell',.075),(w+.06,w+.4,'Platten',.08)):
            if m == 'Platten' and not steig:
                continue
            for p,q in zip(line,line[1:]):
                e = neben(p,s*(a+b)/2)
                if w > .6 and min(hypot(e[0]-x,e[1]-d) for x,d in EINMUENDUNG) < .92 or w < .6 and p is line[0]:
                    continue
                f = [neben(p,s*a),neben(p,s*b),neben(q,s*b),neben(q,s*a)]
                wege.face([(x,d,boden(x,d)+h) for x,d in (f if s > 0 else f[::-1])],m)
    for a,b in zip(line[1::3],line[2::3]):
        q = [neben(a,.018),neben(a,-.018),neben(b,-.018),neben(b,.018)]
        wege.face([(x,d,boden(x,d)+.062) for x,d in (q[0],q[3],q[2],q[1])],'Weiß')


for line in (TALSTRASSE,RECHTS):
    strasse(line)
strasse(SUED,.5)
strasse(WERKSTRASSE,.5,False)


def steinbruecke():
    """The road bridge: three flat arches of rubble with a stone parapet."""
    (a,b), (c,e) = BRUECKE
    l, turn = hypot(c-a,e-b), atan2(e-b,c-a)
    q = Plot(wege,a,b,TAL,turn)
    q.block(l/2,0.,.04,l+.6,1.24,.07,'Asphalt')
    for s in (-1,1):
        q.block(l/2,s*.83,.06,l+.6,.42,.1,'Platten')
        q.block(l/2,s*1.07,.16,l+.5,.13,.32,'Bruchstein hell')
        q.block(l/2,s*1.07,.335,l+.56,.19,.04,'Werkstein hell')
    n = 3
    s = l/n
    for k in range(n):
        m = (k+.5)*s
        w = .86*s
        arc = [(m+w/2*cos(pi*j/12),-.62+.52*sin(pi*j/12)) for j in range(13)]
        for y,o in ((-1.08,1),(1.08,-1)):
            for (u,z),(v,h) in zip(arc,arc[1:]):
                f = [(v,y,h),(u,y,z),(u,y,.02),(v,y,.02)]
                q.face(f if o > 0 else f[::-1],'Bruchstein')
        for (u,z),(v,h) in zip(arc,arc[1:]):
            q.face([(u,-1.08,z),(v,-1.08,h),(v,1.08,h),(u,1.08,z)],'Bruchstein dunkel')
    for k in range(n+1):
        q.block(k*s,0.,-.5,.14*s,2.16,1.05,'Bruchstein')
        for o in (-1,1):
            q.vertical(k*s,o*1.1,-1.1,-.12,.2,'Werkstein',.16,n=8)


steinbruecke()
x, d = RECHTS[-1][:2]
wege.face([(x+1.12*cos(2*pi*j/20),d+.5+1.12*sin(2*pi*j/20),TAL+.056) for j in range(20)],'Asphalt')
for j in range(20):
    a, b = 2*pi*j/20, 2*pi*(j+1)/20
    if not .52 < (j+.5)/20 < .98:
        wege.face([(x+r*cos(e),d+.5+r*sin(e),boden(x+r*cos(e),d+.5+r*sin(e))+.08) for r,e in ((1.12,a),(1.45,a),(1.45,b),(1.12,b))],'Platten')
# The railway: two tracks on ballast.
band(wege,BAHN,-.78,.78,'Schotter',.1,None,4)
for s in (-1,1):
    band(wege,BAHN,*sorted((s*.78,s*1.02)),'Schotter',.05,None,1)
for r in (-.36,.36):
    for a,b in zip(BAHN,BAHN[1:]):
        for t in (0.,.5):
            x, d = (p+(q-p)*t for p,q in zip(neben(a,r),neben(b,r)))
            wege.block(x,d,boden(x,d)+.115,*((.34,.075) if abs(sin(a[2])) > .7 else (.075,.34)),.03,'Beton')
        for s in (-.1,.1):
            q = [neben(a,r+s+.012),neben(b,r+s+.012),neben(b,r+s-.012),neben(a,r+s-.012)]
            wege.face([(x,d,boden(x,d)+.15) for x,d in q],'Schiene')
draht = city_parts()
for i,p in enumerate(BAHN[2::9]):
    k = town.size(p[1])
    x, d = neben(p,-.95*k)
    z = boden(x,d)
    draht.vertical(x,d,z,z+1.12*k,.016*k,'Blech',n=5)
    draht.tube((x,d,z+1.02*k),(*neben(p,.4*k),z+.98*k),.009*k,'Blech',n=4)
fahr = BAHN[2::9]
for a,b in zip(fahr,fahr[1:]):
    for r in (-.36,.36):
        draht.tube((*neben(a,r),boden(*neben(a,r))+.86*town.size(a[1])),(*neben(b,r),boden(*neben(b,r))+.86*town.size(b[1])),.006,'Eisen',n=3)
draht.draw('Fahrleitung',0,0,0)
wege.draw('Strassen und Bahn',0,0,0)


# --- Vehicles --------------------------------------------------------------------------------------------------------
def triebwagen(q, line, at, tone='Verkehrsrot', cars=3, long=2.1, k=1., r=.36, z=.14):
    """A red regional train on a sampled line. at is the index of its first bogie."""
    step = hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])
    for c in range(cars):
        i = at+round(c*long*k*1.02/step)
        a, b = line[i], line[min(len(line)-1,i+round(long*k/step))]
        p, e = neben(a,r), neben(b,r)
        f = Plot(q,(p[0]+e[0])/2,(p[1]+e[1])/2,(boden(*p)+boden(*e))/2+z,atan2(e[1]-p[1],e[0]-p[0]),k)
        l = long*.98
        f.block(0,0,.07,.9*l,.3,.1,'Eisen')
        f.block(0,0,.2,l,.42,.2,tone)
        f.block(0,0,.385,l-.01,.425,.17,'smoke')
        f.block(0,0,.5,l,.42,.07,tone)
        f.block(0,0,.55,.96*l,.34,.05,'Putz grau')
        f.block(0,0,.285,l+.004,.428,.02,'Weiß')
        for s in (-1,1):
            for j in range(9):
                u = ((j+.5)/9-.5)*l*.97
                f.block(u,s*.212,.385,.035 if j%4 != 1 else .16,.012,.17,tone if j%4 != 1 else 'Weiß')
            if (c == 0 and s < 0) or (c == cars-1 and s > 0):
                f.block(s*l/2,0,.37,.03,.36,.17,'smoke')
                for o in (-1,1):
                    f.block(s*(l/2+.012),o*.14,.18,.02,.05,.035,'Laterne')
        if c%2 == 0:
            f.tube((.1,0,.57),(-.12,0,.7),.012,'Eisen',n=4)
            f.tube((-.12,0,.7),(.06,0,.82),.012,'Eisen',n=4)


def auto(q, x, d, z, turn, k=1., tone='Weiß', kasten=False):
    f = Plot(q,x,d,z,turn,k)
    if kasten:
        f.block(0,0,.17,.8,.32,.26,tone)
        f.block(.3,0,.225,.21,.336,.11,'smoke')
    else:
        rings(f,[[(-.33,-.14,.05),(.33,-.14,.05),(.33,.14,.05),(-.33,.14,.05)],[(-.34,-.145,.13),(.34,-.145,.12),(.34,.145,.12),(-.34,.145,.13)]],tone)
        rings(f,[[(-.27,-.13,.13),(.17,-.13,.13),(.17,.13,.13),(-.27,.13,.13)],[(-.2,-.11,.23),(.05,-.11,.23),(.05,.11,.23),(-.2,.11,.23)]],'smoke')
        f.block(-.075,0,.235,.25,.22,.012,tone)
    for u in (-.21,.21):
        for s in (-1,1):
            f.tube((u,s*.11,.055),(u,s*.155,.055),.055,'Schwarz',n=7)


def laster(q, x, d, z, turn, k=1., tone='Blau', plane='Weiß', last=None):
    """An articulated lorry with its cab towards +u."""
    f = Plot(q,x,d,z,turn,k)
    f.block(.92,0,.26,.32,.36,.4,tone)
    f.block(1.085,0,.33,.012,.32,.15,'smoke')
    f.block(-.02,0,.1,1.5,.28,.05,'Eisen')
    if last:
        for u in (-.45,0.,.4):
            f.tube((u-.12,0,.27),(u+.12,0,.27),.13,last,n=10)
    else:
        f.block(-.02,0,.36,1.46,.38,.46,plane)
    for u in (-.62,-.45,.3,.92):
        for s in (-1,1):
            f.tube((u,s*.12,.065),(u,s*.185,.065),.065,'Schwarz',n=7)


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Haeuser im Lennetal')
PUTZ = ('Putz weiß','Putz weiß','Putz weiß','Putz creme','Putz grau','Putz gelb','Putz rosa')
stadt = city_parts()


def haus(x, d, turn, w=2.2, l=1.5, n=2, art='putz', dach='sattel', k=1., rot=False):
    """A house of the valley: plaster, timber framing, slate cladding or brick, with green shutters under a slate roof."""
    corners = [(x+k*(cos(turn)*u-sin(turn)*v),d+k*(sin(turn)*u+cos(turn)*v)) for u in (-w/2,w/2) for v in (-l/2,l/2)]
    feet = [boden(*c) for c in corners]
    if max(feet)-min(feet) > .5 or min(float(ufernaehe(*c)) for c in corners) < 1.1 or not plots.fits(x,d,w*k+.1,l*k+.1,turn):
        return
    plots.reserve(x,d,w*k,l*k,turn,fixed=True)
    g = Plot(stadt,x,d,max(feet)+.03,turn,k)
    s = .46
    h = .1+s*n
    wall = {'putz':los.choice(PUTZ),'fachwerk':'Putz weiß','schiefer':los.choice(('Schieferwand','Schieferwand dunkel')),'klinker':los.choice(('Klinker','Klinker dunkel','Klinker hell'))}[art]
    laden = los.choice(('Läden','Läden','Läden rot',None)) if art != 'klinker' else None
    ziegel = los.choice(('Pfanne rot','Pfanne braun','Pfanne alt')) if rot else los.choice(('Schiefer','Schiefer','Schiefer blau','Schiefer hell'))
    first = 'Schiefer dunkel' if not rot else 'Pfanne braun'
    g.block(0,0,h/2-.3,w,l,h+.6,wall)
    g.block(0,0,-.3,w+.05,l+.05,.84,'Bruchstein hell' if art != 'klinker' else 'Klinker dunkel')
    if art == 'schiefer':
        g.block(0,0,.32,w+.03,l+.03,.44,'Putz weiß')
    giebel = dach == 'sattel'
    rise = (.52 if giebel else .46)*l
    for j,f,span,y in seiten(g,w,l):
        m = max(1,round(span/.56))
        if j == 0 and m%2 == 0:
            m += 1
        if art == 'fachwerk':
            for e in range(n):
                fachwerkwand(f,span,y,.13+s*e,s-.02,m+1,.04)
        y -= .008 if art == 'fachwerk' else .016 if art == 'schiefer' else 0.
        for e in range(n):
            for i in range(m):
                c = ((i+.5)/m-.5)*span
                if e == 0 and j == 0 and i == m//2:
                    f.block(c,y-.03,.31,.3,.07,.42,'Werkstein hell')
                    quad(f,c,y-.07,.12,.19,.33,los.choice(('Läden','Läden rot','Eiche')))
                    quad(f,c,y-.07,.46,.19,.05,'honey')
                    f.block(c,y-.09,.06,.4,.16,.1,'Werkstein')
                else:
                    fenster(f,c,y,.25+s*e,.18,.25,'Weiß' if art != 'putz' or los.random() < .6 else 'Werkstein hell',laden)
        if giebel and j%2:
            fenster(f,0.,y+(.008 if art == 'fachwerk' else 0.),h+.14*rise,.17,.23,'Weiß')
            if art == 'fachwerk':
                for t in (-1,1):
                    balken(f,(t*span/2,h),(0.,h+rise),.04,y-.004)
    if giebel:
        satteldach(g,w,l,h,rise,ziegel,wall if art != 'klinker' else wall,.09,first)
    elif dach == 'mansarde':
        mansarde(g,w,l,h,.42*l,.24*l,ziegel,.08,first)
    else:
        walmdach(g,w,l,h,rise,ziegel,.1,.8,first)
    m = max(1,int(w/.95))
    for i in range(m):
        gaube(g,((i+.5)/m-.5)*w*.86,-.5*l+(.12 if dach == 'mansarde' else .24)*l,h+(.1 if dach == 'mansarde' else .16*l),.26,.2,wall if art != 'fachwerk' else 'Putz weiß',ziegel,.36*l)
    schornstein(g,los.choice((-1,1))*.26*w,.1*l,h+.6*rise,h+rise+.24,.13)


def zeile(line, start, stop, side, off, arten, k=1., gap=.35):
    """Houses along one side of a sampled street, with their fronts to it."""
    i, step = start, hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])
    while i < stop:
        w, l, n, art, dach, rot = los.choice(arten)
        i += (w*k/2)/step
        if i >= stop:
            break
        p = line[round(i)]
        x, d = neben(p,side*(off+l*k/2))
        haus(x,d,p[2]+(0. if side < 0 else pi),w,l,n,art,dach,k,rot)
        i += (w*k/2+gap*los.uniform(.7,2.))/step


for x,d,w,l,t in ((*plan(-.2,1.2),13.,10.6,BURG[2]),(*plan(7.6,-.9),5.4,9.2,BURG[2]),(-10.6,-4.2,6.4,5.2,-.35)):
    plots.reserve(x,d,w,l,t,fixed=True)
ALT = ((2.3,1.5,2,'fachwerk','sattel',False),(2.,1.5,2,'putz','sattel',False),(2.5,1.6,2,'schiefer','sattel',False),(2.2,1.6,3,'putz','walm',False),(1.8,1.4,2,'fachwerk','sattel',False),
       (2.7,1.7,2,'putz','mansarde',False),(2.1,1.5,2,'putz','sattel',True),(2.4,1.6,2,'schiefer','walm',False),(2.6,1.6,3,'klinker','sattel',False))
zeile(TALSTRASSE,3,57,1,1.35,ALT)
zeile(TALSTRASSE,2,46,-1,1.35,ALT)
zeile(RECHTS,9,40,1,1.3,ALT)
zeile(RECHTS,7,38,-1,1.3,ALT)
zeile(SUED,9,56,1,1.2,ALT)
zeile(SUED,9,56,-1,1.2,ALT)
# Club house of the canoeists, with their boats on racks.
haus(15.48,5.35,pi/2+.18+pi,2.5,1.15,1,'putz','sattel',1.,True)
for x,d,turn,w,l,n,art,dach,rot in ((21.,-6.,.5,2.2,1.6,2,'putz','walm',False),(22.4,-1.4,.3,2.4,1.6,2,'schiefer','sattel',False),(20.6,3.4,.9,2.2,1.5,2,'fachwerk','sattel',False),
                                    (24.2,-12.,.2,2.6,1.7,3,'putz','walm',True),(18.6,8.6,.9,2.3,1.6,2,'putz','sattel',False),(25.,-5.,.4,2.2,1.6,2,'putz','sattel',True),(23.2,6.6,.6,2.2,1.6,2,'putz','sattel',False)):
    haus(x,d,turn,w,l,n,art,dach,1.,rot)
for i in range(4):
    for j in range(2):
        # Allotments with their sheds, between the road and the works.
        x, d = -3.6+1.95*i, -20.1-2.1*j
        if not plots.fits(x,d,1.7,1.8):
            continue
        plots.reserve(x,d,1.8,1.9,fixed=True)
        g = Plot(stadt,x,d,TAL+.02,.06)
        for u,v,w,l,m in ((-.42,.05,.7,1.4,'Beet'),(.42,-.3,.6,.7,'Beet')):
            g.block(u,v,.02,w,l,.05,m)
            for e in range(4):
                g.block(u,v+(e-1.5)*l/4.4,.06,.86*w,.09,.07,los.choice(('Buchs','Rasen','Läden','Buchs')))
        g.block(.45,.52,.18,.62,.5,.36,los.choice(('Eiche','Läden','Putz weiß','Läden rot')))
        satteldach(Plot(g,.45,.52),.62,.5,.36,.18,los.choice(('Pfanne rot','Schiefer','Pfanne braun')),'Eiche',.06)
        quad(g,.38,.26,.03,.14,.26,'Weiß')
        for u,v,w,l in ((0.,-.95,1.8,.05),(0.,.95,1.8,.05),(-.92,0.,.05,1.9),(.92,0.,.05,1.9)):
            g.block(u,v,.08,w,l,.18,'Buchs')
stadt.draw('Haeuser',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Kaltwalzwerk')
werk = city_parts()
surface('Trapezblech','a9b7bf',.45,.3,('8b9aa3',(1.,1.,1.4),.006))
surface('Trapezblech blau','5f7f99',.45,.3,('4a677f',(1.,1.,1.4),.006))
surface('Dachpappe','85838a',.85,texture=('6b6970',(1.4,1.4,1.4),.01))


def shedhalle(x, d, turn, w, l, h, n, wall='Klinker', dach='Dachpappe', z=None, k=1.):
    """A rolling mill with n saw-teeth. Their glass looks to the left of its front."""
    plots.reserve(x,d,w*k,l*k,turn,fixed=True)
    g = Plot(werk,x,d,(boden(x,d) if z is None else z)-.02,turn,k)
    g.block(0,0,h/2-.3,w,l,h+.6,wall)
    t = w/n
    rise = .52*t
    for i in range(n):
        a = -w/2+i*t
        g.face([(a,l/2,h),(a,-l/2,h),(a,-l/2,h+rise),(a,l/2,h+rise)],'Weiß')
        g.face([(a-.012,.485*l,h+.07),(a-.012,-.485*l,h+.07),(a-.012,-.485*l,h+rise-.05),(a-.012,.485*l,h+rise-.05)],'smoke' if i%3 else 'honey')
        m = max(3,round(l/.62))
        for j in range(m):
            v = ((j+.56)/(m+.21)-.5)*.97*l
            g.block(a-.02,v,h+.01+rise/2,.02,.03,rise-.08,'Weiß')
        g.face([(a-.04,-l/2-.05,h+rise+.01),(a+t,-l/2-.05,h+.01),(a+t,l/2+.05,h+.01),(a-.04,l/2+.05,h+rise+.01)],dach)
        g.face([(a,-l/2,h),(a+t,-l/2,h),(a,-l/2,h+rise)],wall)
        g.face([(a+t,l/2,h),(a,l/2,h),(a,l/2,h+rise)],wall)
        g.tube((a-.04,-l/2-.05,h+rise+.02),(a+t,-l/2-.05,h+.02),.02,'Weiß',n=4)
    for j,f,span,y in seiten(g,w,l):
        m = n if j%2 == 0 else max(2,round(l/1.3))
        for i in range(m+1):
            f.block((i/m-.5)*(span-.12),y-.035,h/2-.12,.14,.08,h+.18,wall if wall.startswith('Trapez') else 'Klinker dunkel')
        for i in range(m):
            c = ((i+.5)/m-.5)*span
            if j == 0 and i%4 == 1:
                quad(f,c,y-.012,0.,.62*span/m,.66*h,'Blech grün')
                for e in range(4):
                    f.block(c,y-.018,(.13+.16*e)*h,.62*span/m,.012,.014,'Weiß')
            else:
                quad(f,c,y-.01,.24*h,.66*span/m,.56*h,'Weiß')
                quad(f,c,y-.018,.27*h,.6*span/m,.5*h,los.choice(('smoke','cool','smoke','honey')))
                for e in (-.31,-.09,.13,.35):
                    f.block(c+e*.6*span/m,y-.024,.52*h,.018,.012,.5*h,'Weiß')
                f.block(c,y-.024,.545*h,.6*span/m,.012,.018,'Weiß')
        f.block(0,y-.035,h-.03,span+.08,.12,.08,'Werkstein')


shedhalle(-15.,-30.5,.24,12.5,6.,1.7,7)
shedhalle(-1.4,-29.8,.24,8.6,5.2,1.6,5,'Trapezblech','Trapezblech blau')
shedhalle(-14.6,-40.,.24,13.,6.4,1.7,7,'Klinker hell')
shedhalle(1.2,-38.4,.24,9.,5.6,1.7,5,'Klinker')
werk.face([(x,d,TAL+.035) for x,d in ((-23.,-46.),(9.,-46.),(7.6,-34.6),(3.6,-30.),(3.4,-25.4),(-5.2,-26.2),(-23.,-31.))],'Beton')
for i in range(26):
    # Coils of strip on the yard.
    x, d = -3.6+.62*(i%9), -34.7+.62*(i//9)
    werk.tube((x-.15,d,TAL+.24),(x+.15,d,TAL+.24),.2,'Blech',n=12)
    werk.tube((x-.155,d,TAL+.24),(x+.155,d,TAL+.24),.07,'Schwarz',n=8)
for x,d,h in ((-10.,-33.7,6.2),(-8.95,-33.9,5.)):
    lathe(werk,x,d,[(TAL,.34),(TAL+.5,.32),(TAL+h-.3,.2),(TAL+h-.25,.24),(TAL+h,.24)],'Klinker',12)
    for z in (.45,.75):
        lathe(werk,x,d,[(TAL+z*h,.335-.14*z),(TAL+z*h+.05,.335-.14*z)],'Eisen',12)
werk.draw('Kaltwalzwerk',0,0,0)
bd.plume('Kaltwalzwerk • steam',-10.,-33.7,TAL+6.16,1.9,mouth=.17,haze=0.,paint=False,seed=4)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Autobahnbruecke')
VON, NACH = (-5.4,27.6), (24.6,46.)
HOCH = 2.75                                                         # deck above the floor of the valley


def talbruecke():
    """The motorway viaduct: a slender deck on tall piers, high above river, railway and roofs."""
    b = city_parts()
    n = 60
    turn = atan2(NACH[1]-VON[1],NACH[0]-VON[0])
    s, c = sin(turn), cos(turn)

    def at(t, o=0., z=0.):
        """A point t along the deck, o metres to the right of its middle."""
        x, d = VON[0]+(NACH[0]-VON[0])*t, VON[1]+(NACH[1]-VON[1])*t
        return x+o*s, d-o*c, float(np.interp(d,_d,_z))+HOCH+z
    rim = ((-.5,0.),(-.5,-.09),(-.28,-.13),(-.22,-.36),(.22,-.36),(.28,-.13),(.5,-.09),(.5,0.))
    for i in range(n):
        p, q = i/n, (i+1)/n
        for (o,z),(u,h) in zip(rim,rim[1:]):
            b.face([at(p,u,h),at(q,u,h),at(q,o,z),at(p,o,z)],'Beton')
        b.face([at(p,.5),at(q,.5),at(q,-.5),at(p,-.5)],'Asphalt')
        for o in (-.49,0.,.49):
            w, h = (.018,.13) if o else (.03,.07)
            for e in (-1,1):
                f = [at(p,o+e*w),at(q,o+e*w),at(q,o+e*w,h),at(p,o+e*w,h)]
                b.face(f if e > 0 else f[::-1],'Weiß')
            b.face([at(p,o+w,h),at(q,o+w,h),at(q,o-w,h),at(p,o-w,h)],'Weiß')
    m = 11
    for i in range(m):
        t = (i+.5)/m
        x, d, z = at(t)
        foot = boden(x,d)-.3
        if z-foot < 1.:
            continue
        f = Plot(b,x,d,0.,turn)
        rings(f,[[(-a,-w,h),(a,-w,h),(a,w,h),(-a,w,h)] for a,w,h in ((.15,.3,foot),(.105,.22,z-.62),(.105,.22,z-.6),(.13,.4,z-.38))],'Beton')
    r = Random(45)
    for i in range(17):
        t, o = (i+r.uniform(.2,.8))/17, (-1,1)[i%2]
        x, d, z = at(t,o*.25,.0)
        fall = turn if o > 0 else turn+pi
        if i%3 == 1:
            laster(b,x,d,z,fall,.6,r.choice(('Blau','Verkehrsrot','Weiß','Verkehrsgrün')),r.choice(('Weiß','Putz grau','Weiß','Türkis')))
        else:
            auto(b,x,d,z,fall,.72,r.choice(('Weiß','Schwarz','Verkehrsrot','Blech','Blau')))
    bd.veil(b,town.air(36.),0.,town.sky).draw('Talbruecke',0,0,0)


talbruecke()


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Hagen')
def frei(x, d):
    """True where the town may stand."""
    k = town.size(d)
    if bd._apart(grob,x,d)[0] < (float(halb(d))+1.3)*k or bd._apart(gleis,x,d)[0] < 1.25*k:
        return False
    if d < 13.8 and x > 12.:
        return False                                                # the gardens of the houses by the railway
    if d < 36. and float(abstand(grob,x,d)[0]) > 0. > float(abstand(gleis,x,d)[0]):
        return False                                                # the strip between the river and the railway
    if d > 76.+2.*sin(.7*x) and .2 < lens.see(x,d,0.)[0] < 12.5:
        return False                                                # the lake
    return boden(x,d) < town.ground(x,d)+.12 and town.ground(x,d)-town.base(d) < .95


def viertel(x, d):
    r = town.rng.random()
    rise = town.ground(x,d)-town.base(d)
    if rise > .45:
        return 'villas' if r < .75 else 'copse'
    if d < 46.:
        return 'old' if r < .4 else 'villas' if r < .72 else 'quarter' if r < .86 else 'park'
    if x > 6.:
        return 'park' if r < .3 else 'industry' if r < .6 else 'copse' if r < .8 else 'villas'
    return 'quarter' if r < .52 else 'old' if r < .7 else 'industry' if r < .8 else 'park' if r < .88 else 'villas'


def rathausturm():
    """The town hall tower: sandstone below, a plain head of the sixties and the gilded globe of the planet walk."""
    b = city_parts()
    b.block(0,0,.95,.66,.66,1.9,'sandstone')
    for u in (-1,1):
        for v in (-1,1):
            b.block(u*.32,v*.32,.95,.12,.12,1.9,'stone')
    b.block(0,0,1.93,.8,.8,.1,'stone')
    b.block(0,0,2.25,.58,.58,.6,'stone')
    for k in range(4):
        f = Plot(b,0,0,0,k*pi/2)
        for i in range(3):
            quad(f,(i-1)*.17,-.296,2.05,.08,.38,'reveal')
            quad(f,(i-1)*.17,-.34,.35+.0*i,.09,1.2,'smoke')
        quad(f,0.,-.345,1.62,.2,.2,'white')
    b.block(0,0,2.58,.68,.68,.08,'stone')
    b.vertical(0,0,2.6,2.78,.05,'iron',n=6)
    lathe(b,0,0,[(3.05+.31*sin(a),.31*cos(a)) for a in (-1.5,-1.1,-.7,-.3,.1,.5,.9,1.2,1.5)],'Gold',14)
    b.block(.9,.3,.42,1.9,.7,.84,'cream')                           # the town hall of 1965 at its foot
    b.block(.9,.3,.87,2.,.8,.06,'zinc')
    for i in range(7):
        quad(b,.2+.25*i,-.06,.12,.16,.6,'smoke')
    return b


for what,u,top,turn,name,extra in (
        (rathausturm(),-5.1,.4345,.25,'Rathaus',dict(flood=.5,scale=1.22)),
        (bd.church(3.6,wall='sandstone',trim='stone',roof='slate',cap='slate',head='onion'),-6.45,.4335,.7,'Johanniskirche',dict(flood=.45)),
        (bd.church(3.7,wall='sandstone',trim='stone',roof='slate',cap='slate',head='needle'),-8.4,.4355,.5,'Kirche Haspe',dict(flood=.35)),
        (bd.church(3.2,wall='brick',trim='stone',roof='slate',cap='slate',head='spire'),-3.1,.4335,.8,'Lutherkirche',dict(flood=.35)),
        (bd.church(3.4,2,wall='sandstone',trim='stone',roof='slate',cap='slate',head='needle'),-12.6,.4365,.6,'Kirche West',dict(flood=.35)),
        (bd.church(3.6,wall='sandstone',trim='stone',roof='slate',cap='slate',head='spire'),-16.8,.441,.5,'Kirche Süd',dict(flood=.35)),
        (bd.hall(2.6,3.4,1.25,naves=2),-4.1,.4315,.35,'Hauptbahnhof',dict(flood=.3)),
        (bd.chimney(4.4,steam=2.),-.2,.4295,0.,'Stahlwerk Kamin 1',{}),
        (bd.chimney(3.6),.35,.4295,0.,'Stahlwerk Kamin 2',{}),
        (bd.chimney(4.8,steam=2.6),9.9,.433,0.,'Papierfabrik Kamin',{}),
        (bd.hall(3.4,5.,1.1,naves=3,wall='brick',roof='6f7278'),11.4,.4345,.5,'Papierfabrik',{}),
        (bd.chimney(3.8),-14.4,.434,0.,'Kamin West',{}),
        (bd.tower(2.6,.62,wall='brick',head='tent',cap='slate'),-10.4,.4345,.4,'Wasserturm',dict(flood=.3))):
    x, d = town.spot(u,top)
    town.put(what,x,d,turn,name=name,**extra)
# The small town below the viaduct has its white church with a slate spire.
town.put(bd.church(3.5,wall='white',trim='stone',roof='slate',cap='slate',head='needle'),6.25,43.5,.75,name='Kirche im Lennetal',flood=.4)
town.put(bd.church(3.2,wall='sandstone',trim='stone',roof='slate',cap='slate',head='helm'),16.4,23.,.55,name='Stiftskirche Elsey',flood=.4)
def hangwald():
    """Woods over the hills on both sides, in the haze of the town."""
    a, step = Random(303), .92
    d = 13.
    while d < 74.:
        k = town.size(d)
        x = -lens.reach(d)-1.
        while x < lens.reach(d)+1.:
            u, v = x+a.uniform(-.4,.4)*k, d+a.uniform(-.4,.4)*k
            x += step*k
            if town.ground(u,v)-town.base(v) < .86+.25*sin(1.3*u) or boden(u,v) > town.ground(u,v)+.12:
                continue
            if bd._apart(gleis,u,v)[0] < 1.6*k or bd._apart(grob,u,v)[0] < (float(halb(v))+1.4)*k:
                continue
            if bd._apart([VON,NACH],u,v)[0] < .7 and u > 0.:
                continue
            town.tree(u,v,a.uniform(.42,.68)*k)
        d += step*k


hangwald()


def bahnhof():
    """The station of the small town: brick, with a low wing and a canopy over the platform."""
    p = min(BAHN,key=lambda q: abs(q[1]-28.6))
    k = town.size(p[1])
    x, d = neben(p,2.25*k)
    town.reserve(x,d,5.4*k,2.6*k,p[2])
    for e in BAHN[::5]:
        if e[1] > 11.:
            town.reserve(e[0],e[1],2.4*town.size(e[1]),2.9*town.size(e[1]),e[2])     # no trees on the track
    b = city_parts()
    q = Plot(b,x,d,boden(x,d)+.02,p[2]+pi,k)                        # its front looks to the hill, its back to the track
    for u,w,l,h,m in ((0.,2.,1.2,1.12,'Klinker'),(-1.75,1.6,.9,.62,'Klinker hell'),(1.6,1.3,.9,.62,'Klinker hell')):
        g = Plot(q,u,0.)
        g.block(0,0,h/2-.3,w,l,h+.6,m)
        for j,f,span,y in seiten(g,w,l):
            n = max(2,round(span/.42))
            for e in range(2 if h > 1. else 1):
                for i in range(n):
                    fenster(f,((i+.5)/n-.5)*span,y,.14+.5*e,.18,.3,'Werkstein hell',None,1)
        satteldach(g,w,l,h,.5*l,'Schiefer',m,.1)
    q.block(0.,1.35,.06,5.,.62,.12,'Platten')                        # platform
    q.block(0.,1.3,.62,3.8,.7,.05,'Blech')
    for i in range(6):
        q.block((i-2.5)*.66,1.3,.36,.045,.045,.5,'Blech grün')
    bd.veil(b,town.air(d),.3,town.sky).draw('Bahnhof',0,0,0)


bahnhof()
town.river([(8.2,60.1),(6.6,66.),(5.2,72.),(4.6,79.)],2.*float(halb(60.))*town.size(60.),drop=.4)
town.fill(viertel,walls=('f3ead8','ece0c6','e2d8c8','f1ece2','d9c9b0','cfcac0','eadcc4'),roofs=('5f6875','6d7581','56606d','666e7a','7d6a62','8a5b4b'),roof=('gable','hip','gable'),
          old=('gable','gabled','gable'),rise=.5,lamps=9,glow=1.,lit=.32,slabs=(4,5,6),where=frei,fit=True,lawn='7f9a50',paving='a39a90',
          trees=('4d6a3a','66843f','3b5733','7d9446'),leafy=.45)
town.stats()

group('18  •  Hengsteysee und Ardey')
bd.water('Hengsteysee',near=72.,far=150.,level=town.base(72.)-.35,top=.4125,left=-2.,right=24.,deep='3f728c',haze=(.05,.24),sky=.22,glitter=.8)
ardey = bd.hills('Ardey',[(-34,.5),(-6,.45),(-2,.6),(.8,.9),(2.2,1.3),(3.4,1.4),(5.2,1.55),(6.6,1.2),(9,.95),(13,.9),(20,1.1),(34,1.3)],152.,.4125,haze=.36,seed=5)
sauer = bd.hills('Sauerland',[(-34,2.5),(-22,2.2),(-16,1.9),(-11,1.55),(-7,1.15),(-3.6,.75),(-.6,.3),(1.6,-.2),(5,-.8),(34,-1.4)],134.,.4215,haze=.24,seed=9)


def denkmal():
    """The Kaiser Wilhelm monument on the Syberg: one sandstone tower over a terrace, the rider before it."""
    b = city_parts()
    b.block(0,0,.1,2.2,1.1,.4,'stone')
    b.block(0,.1,.45,.9,.8,.5,'sandstone')
    b.block(0,.1,1.1,.62,.62,1.,'sandstone')
    arch(b,0.,-.23,.3,.34,.75,.17,'reveal',8)
    b.block(0,.1,1.62,.72,.72,.08,'stone')
    lathe(b,0,.1,[(1.66,.42),(1.8,.38),(2.3,.06),(2.42,.02)],'sandstone',4,pi/4)
    for u in (-1,1):
        b.vertical(u*.33,-.22,1.6,1.95,.05,'sandstone',.01,n=5)
    b.block(0,-.55,.42,.16,.3,.3,'stone')
    b.block(0,-.55,.66,.08,.3,.16,'bronze')
    b.block(0,-.55,.82,.06,.08,.16,'bronze')
    return b


def ruine():
    b = city_parts()
    for u,w,h in ((-.9,.5,.8),(-.3,.7,.42),(.35,.6,.62),(.9,.4,.35)):
        b.block(u,0,h/2,w,.3,h,'sandstone')
        quad(b,u,-.155,.4*h,.12,.2,'reveal')
    return b


for what,u,name,k in ((denkmal(),5.2,'Kaiser-Wilhelm-Denkmal',.82),(ruine(),4.35,'Hohensyburg',.7),
                      (bd.tower(1.7,.5,wall='sandstone',head='merlons',sides=8),3.55,'Vincketurm',.72)):
    x, d, z = ardey.crest(u)
    bd.put(what,name,x,d-.6,z-.12,.25,haze=.3,flood=.6,paint=True,scale=k)
for i,(u,h) in enumerate(((-7.9,.85),(-8.9,1.05),(-10.2,.9))):
    # The three lookout towers on the wooded heights south-west of Hagen.
    x, d, z = sauer.crest(u)
    bd.put(bd.tower(h,.27,wall='sandstone',head='merlons',sides=8),f'Aussichtsturm {i+1}',x,d-.4,z-.1,.2,haze=.22,flood=.3,paint=True)
# The pumped-storage plant: four pipes come down the wooded slope to the lake.
b = city_parts()
for i in range(4):
    line = [ardey.slope(2.75+.11*i-.05*t,t) for t in (.14,.3,.45,.6,.75,.86)]
    for p,q in zip(line,line[1:]):
        b.tube((p[0],p[1]-.35,p[2]+.03),(q[0],q[1]-.35,q[2]+.03),.028,'cfcabd',n=5)
for t,w,h in ((.86,1.15,.34),(.13,.62,.16)):
    x, d, z = ardey.slope(2.92,t)
    b.block(x,d-.5,z+h/2-.05,w,.4,h,'cbbfa9')
    b.block(x,d-.5,z+h-.03,w+.06,.46,.05,'slate')
bd.veil(b,.46,0.,.1).draw('Valley • Pumpspeicherwerk',0,0,0)
for i,(u,h,a) in enumerate(((-18.6,3.3,.2),(-16.2,3.,1.1),(-13.9,3.2,.7),(-12.,2.9,1.6),(17.,2.6,.4),(19.6,2.5,1.2))):
    x, d, z = (sauer if u < 0 else ardey).crest(u)
    bd.put(bd.turbine(h,angle=a),f'Windrad {i+1}',x,d-.4,z-.1,.3 if u < 0 else -.2,haze=.16,paint=True)


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Buchenwald und Ufer')
r = Random(1741)
wald = []                                                           # x, d, height and kind


def pflanze(x, d, h, kind, room=.9):
    if abs(x) > lens.reach(d)+1.2 or d < -45. or not plots.fits(x,d,room,room):
        return False
    q = room*(.6 if kind in ('fichte','pappel') else .82)
    plots.reserve(x,d,q,q)
    wald.append((x,d,h,kind))
    return True


def verkehr(x, d):
    """Metres to the nearest road or track."""
    return min(bd._apart(line,x,d)[0]-w for line,w in WEGE)


WEGE = [([p[:2] for p in line[:-1:3]]+[line[-1][:2]],w) for line,w in ((TALSTRASSE,1.05),(RECHTS,1.05),(SUED,.95),(WERKSTRASSE,.6),(SCHLOSSWEG,.62),(BAHN,1.35))]
# Beeches on the spur. In front of the castle they stay below the wall.
for i in range(5200):
    x, d = r.uniform(-30.,10.5), r.uniform(-22.,12.)
    z = boden(x,d)
    u, v = lage(x,d)
    if z < TAL+.25 or verkehr(x,d) < .35 or float(ufernaehe(x,d)) < 1.3:
        continue
    if -7.2 < u < 5. and -4.9 < v < 6. or -4.6 < u < -.7 and v < -3. and v > -8.5 or 4. <= u < 10.7 and -5.8 < v < 4. or hypot(x+11.2,d+7.2) < 1.9:
        continue
    h = r.uniform(2.3,3.2)
    if -6.4 < u < 4.5 and v < 0.:
        h = min(h,.394*(-3.1-v)-1.15-z)                             # below the line of sight to the foot of the wall
    elif u >= 4.5 and v < 4.:
        h = min(h,.394*(-5.-v)-2.9-z) if v < -5. else min(h,.72*(u-9.6),1.25 if d > -3. else 9.)
    elif v > 0. and u > -8.:
        h = min(h,2.2)
    if h < .75:
        continue
    kind = 'fichte' if r.random() < .09 else 'blutbuche' if r.random() < .07 else 'buche'
    pflanze(x,d,h,kind,.27*h+.1)
# Alders, willows and poplars along the water.
for i,p in enumerate(lenne):
    if p[1] < -44. or p[1] > 27. or i%4:
        continue
    for side in (-1,1):
        if r.random() < .34 or side > 0 and 12. < p[1] or abs(p[1]+17.5) < 2.4:
            continue
        x, d = neben(p,side*(float(halb(p[1]))+r.uniform(1.1,1.6)))
        if verkehr(x,d) > .3 and not (side < 0 and p[1] > 14. and x > 2.):
            pflanze(x,d,r.uniform(1.3,2.1),r.choice(('weide','erle','erle','pappel')),.7)
# Gardens, streets and the works.
for i in range(420):
    x, d = r.uniform(-26.,30.), r.uniform(-44.,13.)
    if boden(x,d) > TAL+.9 and x < 9. or float(ufernaehe(x,d)) < 1.5 or verkehr(x,d) < .25:
        continue
    if x < 7. and d < -26.:
        if r.random() < .55:
            continue
    pflanze(x,d,r.uniform(1.1,2.),r.choice(('linde','linde','obst','obst','fichte','erle')),.95)
for i in range(420):
    # Woods on the slope beyond the railway.
    x, d = r.uniform(17.,34.), r.uniform(-34.,22.)
    if float(abstand(BAHN[::4],x,d)[0]) > 5.5 and verkehr(x,d) > .5:
        pflanze(x,d,r.uniform(2.,2.9),r.choice(('buche','buche','fichte','linde')),1.05)
Hof = [(3.3,-.9,1.25,'linde'),(-3.7,1.55,.9,'obst')]
for u,v,h,kind in Hof:
    wald.append((*plan(u,v),h,kind))

laub = Batch([foliage('Laub '+h,h) for h in
              ('4a6b34','638c3d','80a94a','9cbc56','b7cb64','34553b','44694a','5a8450','5a2f33','7a3f3d','97544a','6f8f5a','8dab70','a9c08a')]
             +[foliage('Krone '+h,h,(k,(8.,8.,8.),.05)) for h,k in (('567f3a','35522a'),('3b5f43','26402d'),('5c2f34','3a1e24'),('678853','445f3a'),('638d3a','3d5c29'))])
aeste, wind = city_parts(), Random(77)
TOENE = dict(buche=(0,1,2,3,4),linde=(0,1,1,2,3),obst=(1,2,3,4,3),erle=(5,6,7,1,2),weide=(6,11,12,13,12),pappel=(5,7,1,2,3),blutbuche=(8,8,9,10,9),fichte=(5,5,6,6))


def buschel(p, w, h, tones, n, leaf=1.):
    """Leaves round the end of a branch. The lit ones lie on top."""
    for j in range(n):
        a, u = 2.4*j+wind.uniform(-.4,.4), wind.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wind.uniform(.2,.33)
        laub.face([base,mid-t,tip,mid+t],wind.choice(tones[1:] if u > .15 else tones[:2]))
        for _ in range(3):
            q = p.lerp(tip,wind.uniform(.35,1.05))
            e = q+(out*.3+side*wind.choice((-.42,.42))+up*wind.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wind.uniform(.13,.2)
            m = q.lerp(e,.3)
            laub.face([m-s,e,m+s],wind.choice(tones[1:] if u > -.1 else tones[:2]))


def baum(x, d, z, h, tones, spread=1., sprigs=18, n=10, leaf=.82, low=.32):
    """A broad-leaved tree: sprays spiral up round the trunk."""
    span = TreeSpan(x,d,z,laub,aeste)
    aeste.tube((x,d,z-.15),(x,d,z+.44*h),.026*h,'Bark',.014*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wind.uniform(-.2,.2)
        w = spread*h*.31*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
        c = x+w*cos(a), d+w*sin(a), z+h*(low+(.88-low)*t)
        if j%3 == 0:
            aeste.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*wind.uniform(.16,.2)*(18/sprigs)**.36
        buschel(xyz(*c),k*spread,k,tones,n,leaf)
    # A dark core closes the crown, so that few leaves are enough.
    kern(x,d,z+h*(.5*low+.45),.225*spread*h,(.45-.5*low)*h,{5:15,8:16,6:17}.get(tones[0],14 if j%2 else 18))
    span.finish()


def kern(x, d, z, w, h, tone):
    """The inside of a crown: a lumpy body with the grain of leaves."""
    n, rows = 7, []
    turn = wind.uniform(0.,1.)
    for t in (-.95,-.45,.15,.68,.97):
        rows.append([xyz(x+w*sqrt(1-t*t)*q*cos(2*pi*(j+turn)/n),d+w*sqrt(1-t*t)*q*sin(2*pi*(j+turn)/n),z+h*t*(.9+.2*q)) for j in range(n) for q in (wind.uniform(.8,1.16),)])
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            laub.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tone)


def fichte(x, d, z, h, tiers=8):
    """A spruce: tiers of drooping boughs."""
    span = TreeSpan(x,d,z,laub,aeste)
    aeste.tube((x,d,z-.15),(x,d,z+.9*h),.02*h,'Bark',.004*h,5)
    for i in range(tiers):
        t = i/tiers
        w, y = .24*h*(1.-t)**.85+.02*h, z+h*(.12+.8*t)
        m = 9 if i < tiers-2 else 6
        for j in range(m):
            a = 2*pi*(j+.5*(i%2))/m+wind.uniform(-.12,.12)
            out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            p = xyz(x,d,y+.09*h)
            tip = p+out*w+up*(-.55*w-.03*h)
            mid = p.lerp(tip,.62)+up*.035*h
            s = side*w*.36
            laub.face([p,mid-s,tip,mid+s],wind.choice(TOENE['fichte']))
            laub.face([p+up*.03*h,mid+up*.05*h-s*.5,p.lerp(tip,.8)+up*.05*h,mid+up*.05*h+s*.5],6 if j%2 else 7)
    span.finish()


def sammle():
    global aeste
    aeste.draw('Crown clusters • branches',0,0,0)
    aeste = city_parts()
    leaves = laub.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


wald.sort(key=lambda q: q[1])
for i,(x,d,h,kind) in enumerate(wald):
    z = boden(x,d) if (x,d) not in [plan(*q[:2]) for q in Hof] else 0.
    close = (17,10,.78) if d < -20. else (16,10,.8) if d < 4. else (11,8,.9)
    if kind == 'fichte':
        fichte(x,d,z,1.2*h,9 if d < 0. else 7)
    elif kind == 'pappel':
        baum(x,d,z,1.5*h,TOENE[kind],.55,*close,.2)
    else:
        baum(x,d,z,h,TOENE[kind],r.uniform(.95,1.1) if kind != 'weide' else 1.2,*close,.34 if kind != 'weide' else .22)
    if i%24 == 23:
        sammle()
sammle()
print('BAEUME',len(wald),flush=True)


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Leben im Tal')
kleider = ('c94f3d','f0c04a','3f6fa8','efe6d6','5f8f5a','8a4f7d','2f3f55','e08a4a','d9d2c4')
hof = lambda u,v: plan(u,v)
strollers('Leute im Schlosshof',5,[(*hof(u,v),.0,n) for u,v,n in ((1.7,.6,3),(-.4,2.2,2),(2.9,2.1,2),(-2.2,.4,3),(3.9,.9,2),(.1,.2,2),(-3.3,2.1,2))],kleider,.36)
strollers('Leute im Garten',6,[(*hof(u,v),z,n) for u,v,z,n in ((7.7,-1.3,-1.36,2),(6.2,1.4,-.7,2),(9.3,.6,-.7,2),(7.5,-4.7,-2.02,3),(9.5,-3.4,-2.02,2))],kleider,.34)
strollers('Leute am Tor',7,[(*hof(-2.45,-4.9),-.375,2),(-8.1,-4.1,-.46,3),(-10.6,-3.9,-.5,2),(-13.6,-8.4,-.9,2)],kleider,.34)
strollers('Leute am Kanal',8,[(*neben(p,(float(halb(p[1]))+1.2)*town.size(p[1])),boden(*neben(p,(float(halb(p[1]))+1.2)*town.size(p[1])))+.06,n)
                              for p,n in ((KANAL[4],3),(KANAL[20],2),(KANAL[34],4),(KANAL[47],2),(KANAL[60],3),(KANAL[76],2))],kleider,.32)
strollers('Leute an der Strasse',9,[(*neben(TALSTRASSE[i],s*.86),TAL+.09,n) for i,s,n in ((12,1,2),(24,-1,3),(33,1,2),(44,-1,2),(52,1,2),(58,-1,3))]
          +[(*neben(RECHTS[i],s*.86),TAL+.09,n) for i,s,n in ((8,-1,2),(18,1,2),(29,-1,3),(37,1,2))],kleider,.34)
strollers('Schichtwechsel',10,[(-6.2,-33.2,TAL+.04,3),(-11.4,-34.5,TAL+.04,2),(-5.4,-26.6,TAL+.04,2)],('2f69ad','ea7a2c','3b4a5c','f2c23c'),.34)
leben = city_parts()
for i,(u,v) in enumerate(((2.2,1.9),(3.1,1.3),(2.3,1.05),(-1.2,1.7),(-1.9,1.2))):
    # Tables under parasols in the court.
    x, d = hof(u,v)
    lathe(leben,x,d,[(.0,.03),(.22,.03),(.23,.17),(.25,.17)],'Eiche',8)
    lathe(leben,x,d,[(.25,.012),(.55,.012)],'Eiche',4)
    lathe(leben,x,d,[(.5,.32),(.52,.32),(.64,.02)],'Weiß' if i%2 else 'Verkehrsrot',8)
    for k in range(4):
        a = pi/4+k*pi/2
        leben.block(x+.27*cos(a),d+.27*sin(a),.08,.1,.1,.16,'Bohlen')
for line,items in ((TALSTRASSE,((5,-1,0),(13,1,1),(20,-1,2),(28,1,0),(34,-1,0),(41,1,2),(47,-1,1),(54,1,0))),(RECHTS,((6,-1,0),(13,1,1),(22,-1,2),(31,1,0),(36,-1,0))),
                   (SUED,((12,1,0),(22,-1,1),(36,1,0),(46,-1,0)))):
    for i,s,what in items:
        x, d = neben(line[i],-s*.3)
        a = line[i][2]+(0. if s < 0 else pi)
        if what == 2:
            laster(leben,x,d,boden(x,d)+.055,a,.72,los.choice(('Blau','Verkehrsrot','Verkehrsgrün')),'Weiß')
        else:
            auto(leben,x,d,boden(x,d)+.055,a,1.,los.choice(('Weiß','Blech','Verkehrsrot','Blau','Schwarz','Gelb')),what == 1)
laster(leben,-7.6,-25.2,TAL+.05,pi/2,.8,'Blau','Weiß','Blech')
laster(leben,-13.2,-34.9,TAL+.04,.24,.8,'Verkehrsrot','Weiß','Blech')
for i in range(7):
    auto(leben,-20.6+.62*i,-36.9+.15*i,TAL+.04,pi/2+.24,1.,los.choice(('Weiß','Blech','Verkehrsrot','Blau','Schwarz')))
START = min(range(len(BAHN)),key=lambda i: abs(BAHN[i][1]-17.6))
triebwagen(leben,BAHN,START,'Verkehrsrot',3,2.3,.92)
leben.draw('Leben im Tal',0,0,0)
masten = city_parts()
mx, md = plan(-4.45,-1.55)
masten.vertical(mx,md,3.4,4.75,.02,'Weiß',.012,n=6)
masten.vertical(-8.9,-3.,-.5,1.9,.02,'Weiß',.012,n=6)
masten.draw('Fahnenmasten',0,0,0)
tricolour('Landesfahne',mx+.02,md,4.05,1.05,('2f8f4e','f4f0e6','c8322f'),-.15)
tricolour('Schlossfahne',-8.88,-3.,1.3,.8,('f4f0e6','c8322f'),-.15)


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Licht')
lichter = []
leuchten = city_parts()


def laterne(x, d, z=None, k=1., watts=0., alt=False):
    """A street lamp. The old ones round the castle carry a glass lantern."""
    z = boden(x,d)+.05 if z is None else z
    q = Plot(leuchten,x,d,z,0.,k)
    h = .72 if alt else 1.05
    q.vertical(0,0,0.,h,.02,'Eisen',.014,n=6)
    lathe(q,0,0,[(h,.03),(h+.03,.055),(h+.13,.07),(h+.14,.08),(h+.2,.015)],'Laterne',6)
    if watts:
        lichter.append(((x,d,z+(h+.1)*k),watts*k*k,.12*k))


for u,v,w in ((-1.4,-1.9,26.),(3.2,-1.5,26.),(-1.7,2.35,22.),(4.7,1.6,24.),(-3.6,.6,20.)):
    laterne(*hof(u,v),0.,1.,w,True)
for u,v,z,w in ((5.9,-.4,-.7,0.),(9.2,-.4,-.7,16.),(5.5,-2.9,-1.36,16.),(9.5,-2.9,-1.36,0.),(5.4,-4.8,-2.02,0.),(9.7,-4.8,-2.02,16.)):
    laterne(*hof(u,v),z,.9,w,True)
for i in range(6,len(SCHLOSSWEG)-3,9):
    p = SCHLOSSWEG[i]
    laterne(*neben(p,-.6),p[3]+.02,.95,20. if i%2 == 0 else 0.,True)
for line,step in ((TALSTRASSE,5),(RECHTS,5),(SUED,6)):
    for n,i in enumerate(range(3,len(line)-1,step)):
        s = 1 if n%2 else -1
        laterne(*neben(line[i],s*.8),None,1.05,38. if n%2 == 0 else 0.)
for n,p in enumerate(KANAL[8::24]):
    # Floodlight masts of the course.
    k = town.size(p[1])
    x, d = neben(p,(float(halb(p[1]))+1.62)*k)
    z = boden(x,d)
    leuchten.vertical(x,d,z,z+1.75*k,.024*k,'Blech',.014*k,n=6)
    e = neben(p,(float(halb(p[1]))+1.4)*k)
    leuchten.tube((x,d,z+1.72*k),(*e,z+1.76*k),.016*k,'Blech',n=4)
    leuchten.block(*e,z+1.75*k,.15*k,.15*k,.05*k,'Blech')
    leuchten.block(*e,z+1.715*k,.12*k,.12*k,.02*k,'Laterne')
    lamp('Wildwasser • Flutlicht',xyz(*e,z+1.6*k),70.*k*k,.3,'e9f0ff',xyz(*neben(p,1.1*k),z-.2))
for x,d,w in ((-7.4,-24.6,60.),(-7.4,-35.4,60.),(-18.4,-35.3,50.),(3.4,-34.6,50.)):
    laterne(x,d,None,1.5,w)
leuchten.draw('Laternen',0,0,0)
for at,watts,size in lichter:
    lamp('Hagen • Laterne',xyz(*at),watts,size,'ffc47c')


def strahler(name, spots, tint='ffd3a0', size=.4):
    """Floodlights in the plan of the castle: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • Strahler',xyz(*Q.point(*a)),power,size,tint,xyz(*Q.point(*b)))


strahler('Schloss',[((-6.4,-5.4,-.4),(-4.6,-2.2,1.6),190.),((-3.6,-6.2,-.4),(-2.45,-3.4,1.5),120.),((-.6,-6.2,-1.6),(-.9,-3.1,.0),150.),((1.9,-6.6,-2.2),(1.9,-3.1,-.1),160.),
                    ((3.6,-5.2,-1.7),(4.5,-2.6,.6),64.),((7.4,-1.8,-1.),(5.4,.8,.4),50.),((2.1,.6,.25),(2.2,3.,1.6),80.),((4.4,1.2,.25),(4.2,3.,1.6),40.),((-2.9,.9,.25),(-3.2,2.6,1.6),60.),
                    ((-9.2,1.,-.4),(-5.2,-.6,1.5),110.)])
strahler('Garten',[((7.7,-3.9,-1.6),(7.7,-1.6,-1.36),24.),((7.8,-6.8,-2.9),(7.7,-5.,-2.3),60.)])
for a,b,w in ((ENDE[0]-1.7,ENDE[1]-1.5,30.),(-13.2,-4.6,30.)):
    lamp('Vorburg • Strahler',xyz(a,b,boden(a,b)+.3),w,.3,'ffd3a0',xyz(-10.,-4.4,.8))
print('LICHTER',len(lichter),flush=True)
