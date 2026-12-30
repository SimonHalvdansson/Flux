"""Chemnitz. Over the Schlossteich to the castle church on its hill, and behind it the valley with the painted chimney.

The camera looks to 10 degrees, north and a little east, from the south bank of the pond. West is on the left: the evening sun
strikes the tower of the church and grazes its long south side. The Rochlitz hill and the rocket of the cosmonaut centre stand
a little farther left in reality, just outside the frame.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 15., 190., 4.9
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

plots = Plots()
würfel = Random(1143)
linse = bd.Lens()

for name,tone,shade in (
        ('Putz weiß','f3ecdf','d6cab6'), ('Putz creme','ecdcb6','cdb48a'), ('Putz ocker','dfb673','b98c56'), ('Putz rosa','d6a18c','b07a69'),
        ('Putz grau','c9c4ba','a29a90'), ('Putz grün','b9c3a6','919d7f'), ('Stuck','eee4d2','cfc0a8'), ('Wiese','7f9150','5a6c38'),
        ('Hang','6b7f45','48592f'), ('Kies','d3c19d','ab9874'), ('Platten','b9ae9f','938778'), ('Asphalt','6d6b6e','58565a')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Tuff','d2beaa','a28d7a'), ('Turmtuff','c6b09f','967f70'), ('Tuff hell','ecdfcd','c8b6a1'), ('Bruchstein','a3988b','746a60'),
                        ('Sockelstein','9c9186','6f665d'), ('Laibung','6b574e','4f403a')):
    surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.016))
for name,course in (('Tuff',.13), ('Turmtuff',.13), ('Bruchstein',.11)):
    city_bond(material(name),course=course)
city_bond(surface('Ziegel','a4614a',.76,texture=('7a3d2d',(2.1,2.3,2.6),.012)),course=.1)
for name,tone,shade in (('Schiefer','65707c','454f5b'), ('Schiefer hell','7a848e','57616b'), ('Biberschwanz','a4553c','6f3527'), ('Biber braun','85503d','593327'),
                        ('Biber hell','b5664a','83422f')):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.018)),course=.115)
for name,tone,shade in (('Eiche','4a352a','2e2019'), ('Eiche braun','6a4431','462a1f'), ('Eiche rot','7a3a2c','51261e')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Kupfer','86b09a',.5,.2,('56836f',(3.1,3.3,1.4),.012))
surface('Eisen','30363c',.45,.35)
surface('Gold','e8b858',.3,.65)
surface('Leuchte','ffe6b0',.3,glow=5.)
surface('Strahl','e2eef2',.25,.1,glow=.3)
surface('Gischt','f7fbfa',.45,0.,glow=.35)
surface('Holz','8d6b4b',.75,texture=('654a33',(3.,3.,9.),.01))
surface('Lack weiß','f2efe6',.4)
surface('Sandstein','d8c39c',.75,texture=('ae966e',(3.,3.,3.),.015))
glas = surface('Kirchenglas','2b3341',.22,.25).node_tree.nodes['Principled BSDF']
glas.inputs['Emission Color'].default_value = color('ee8f30')
for frame,phase in moments:
    key(glas.inputs['Emission Strength'],'default_value',dict(night=1.05,dusk=.85,dawn=.25,day=.01,evening=.05)[phase],frame)


class Riss(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Riss) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def glatt(p, n=8, zu=True):
    """A smooth line through the points, closed or open."""
    k, out = len(p), []
    at = (lambda i: p[i%k]) if zu else (lambda i: p[min(k-1,max(0,i))])
    for i in range(k if zu else k-1):
        a, b, c, e = (at(i+j) for j in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o,q,r,s in zip(a,b,c,e)))
    return out if zu else out+[tuple(p[-1])]


class Weg:
    """A way through (x, d) points, measured in metres from its start."""
    def __init__(self, p, zu=False, n=8):
        self.p = glatt(p,n,zu) if n else list(p)
        if zu:
            self.p.append(self.p[0])
        self.s = [0.]
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(c-a,e-b))
        self.lang = self.s[-1]

    def at(self, s, o=0.):
        """The point s metres along the way and o metres to its left, with the bearing there."""
        i = min(len(self.p)-2,max(0,bisect_right(self.s,s)-1))
        (a,b), (c,e) = self.p[i], self.p[i+1]
        L = self.s[i+1]-self.s[i]
        t, u, v = (s-self.s[i])/L, (c-a)/L, (e-b)/L
        return a+(c-a)*t-o*v, b+(e-b)*t+o*u, atan2(v,u)

    def nah(self, x, d):
        """Distance to the way."""
        best = 1e9
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            w, h = c-a, e-b
            t = min(1.,max(0.,((x-a)*w+(d-b)*h)/(w*w+h*h+1e-12)))
            best = min(best,hypot(x-a-t*w,d-b-t*h))
        return best


def sanft(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def abstand(ring, x, d):
    """Distance to a closed outline, negative inside, and the nearest point on it."""
    a = np.array(ring)
    best, px, pd, innen = np.full(x.shape,1e9), np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape,bool)
    for (p,q),(u,v) in zip(a,np.roll(a,-1,0)):
        w, h = u-p, v-q
        t = np.clip(((x-p)*w+(d-q)*h)/(w*w+h*h+1e-12),0.,1.)
        r = np.hypot(x-p-t*w,d-q-t*h)
        near = r < best
        best, px, pd = np.where(near,r,best), np.where(near,p+t*w,px), np.where(near,q+t*h,pd)
        if q != v:
            innen ^= ((q > d) != (v > d)) & (x < w*(d-q)/(v-q)+p)
    return np.where(innen,-best,best), px, pd


group('10  •  Gelände')
H, WASSER = 2.6, -.3                      # the castle hill and the pond, measured from the promenade
TEICH = glatt([(-14.6,-9.6),(-11.6,-6.9),(-7.2,-5.7),(-2.,-5.5),(3.,-5.9),(7.4,-7.7),(10.6,-10.6),(12.6,-15.),(13.,-20.5),(11.7,-25.6),(11.4,-30.4),(9.2,-35.),
               (4.6,-37.4),(-1.,-38.7),(-6.6,-38.1),(-10.6,-35.),(-12.4,-30.6),(-14.6,-27.),(-15.6,-21.6),(-14.6,-16.8),(-15.2,-13.)])
IX, ID = 6.1, -22.6
INSEL = glatt([(IX+4.3*cos(a)*(1+.07*sin(3*a+1)),ID+3.1*sin(a)*(1+.06*cos(2*a))) for a in (tau*i/12 for i in range(12))],6)
BERG = [(-62,-6.5),(-30,-5.),(-20,-3.4),(-13,-2.1),(-8,-1.7),(-3,-1.6),(2.,-1.6),(4.7,-1.4),(5.9,.3),(6.3,4.),(5.8,8.),(4.2,12.),(2.,16.),(0,20),(0,40),(-62,40)]
STEP = .5
gx, gd = np.arange(-40.,40.01,STEP), np.arange(-64.,16.01,STEP)
GX, GD = np.meshgrid(gx,gd,indexing='ij')


def wasser(x, d):
    """Metres from the shore, negative on the water."""
    return np.maximum(abstand(TEICH,x,d)[0],-abstand(INSEL,x,d)[0])


def kante(d):
    """The east edge of the plateau behind the church, where the Küchwald ends."""
    return np.interp(d,[12.,16.,24.,44.,70.,104.],[4.2,2.,-.6,-3.6,-7.,-10.])


def hoch(x, d):
    """The plateau of the Küchwald above the valley."""
    return H*(1-sanft((x-kante(d))/4.4))*(1-sanft((d-44.)/40.))


rand_ = abstand(BERG,GX,GD)[0]
offen = np.maximum(sanft((-GX-8.)/5.),sanft((GX-3.)/2.5))   # away from the church the walls give way to a meadow
stufen = np.interp(rand_,[-.05,.4,1.35,1.75,2.9],[H,H-.95,1.25,.7,0.])
Z = np.where(rand_ <= -.05,H,offen*H*(1-sanft(rand_/(3.6+.8*sanft((GX-3.)/3.))))+(1-offen)*stufen)
Z += .9*sanft((-GX-17.)/9.)*sanft(rand_/3.)
Z += sanft((GD-11.)/4.5)*(hoch(GX,GD)-Z)
U = wasser(GX,GD)


def feld(A, x, d):
    """Read a map of the ground between its grid points."""
    i, j = min(len(gx)-1.001,max(0.,(x-gx[0])/STEP)), min(len(gd)-1.001,max(0.,(d-gd[0])/STEP))
    a, b = int(i), int(j)
    s, t = i-a, j-b
    return (A[a,b]*(1-s)+A[a+1,b]*s)*(1-t)+(A[a,b+1]*(1-s)+A[a+1,b+1]*s)*t


town = bd.City('Chemnitz',1143,near=16.,far=102.,top=.436,level=-.03,turn=.27,shrink=.38,cell=(10.2,8.2),storey=.52,pitch=.4,haze=(.03,.44))
town.ground = lambda x,d: town.base(d)+(float(hoch(x,d)) if d > 12. else 0.)


def boden(x, d):
    return feld(Z,x,d) if d < 15.9 else town.ground(x,d)


def parklandschaft():
    """Lawns down to the water. The mesh ends exactly on the shore line."""
    cx, cd = GX[:-1,:-1]+STEP/2, GD[:-1,:-1]+STEP/2
    weit = np.array([linse.reach(d) for d in gd])
    land = (wasser(cx,cd) > 0) & (np.abs(cx) < weit[None,:-1]+5.)
    nass = wasser(cx,cd) <= 0
    X, D = GX.copy(), GD.copy()
    am_ufer = np.zeros(GX.shape,bool)
    for a in (0,1):
        for b in (0,1):
            am_ufer[a:GX.shape[0]-1+a,b:GX.shape[1]-1+b] |= nass
    for ring in (TEICH,INSEL):
        r, px, pd = abstand(ring,GX,GD)
        near = am_ufer & (np.abs(r) < .8)
        X, D = np.where(near,px,X), np.where(near,pd,D)
    vs, fs, ids, index = [], [], [], {}
    def ecke(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append(xyz(X[i,j],D[i,j],Z[i,j]))
        return index[i,j]
    for i,j in zip(*np.nonzero(land)):
        fs.append((ecke(i,j),ecke(i+1,j),ecke(i+1,j+1),ecke(i,j+1)))
        ids.append(1 if .05 < Z[i,j] < H-.05 and GD[i,j] > -9. else 0)
    mesh('Continuous park',vs,fs,['Wiese','Hang'],True,ids)


def teich():
    """Still water with a faint swell, drawn a little way under the banks."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .013
    for node in nt.nodes:
        if node.type == 'VECT_MATH':
            node.inputs[1].default_value = (1.7,2.6,1.)
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .07
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('23494f'), color('628f8d')
    a, b = np.arange(-16.,14.,.36), np.arange(-40.4,-5.8,.36)
    X, D = np.meshgrid(a,b,indexing='ij')
    hier = wasser(X[:-1,:-1]+.18,D[:-1,:-1]+.18) < .5
    vs, fs, index = [], [], {}
    def ecke(i, j):
        if (i,j) not in index:
            x, d = X[i,j], D[i,j]
            index[i,j] = len(vs)
            vs.append(xyz(x,d,WASSER+.008*sin(1.9*x-2.6*d+sin(.8*x))+.005*sin(4.3*x+3.1*d)))
        return index[i,j]
    for i,j in zip(*np.nonzero(hier)):
        fs.append((ecke(i,j),ecke(i+1,j),ecke(i+1,j+1),ecke(i,j+1)))
    mesh('Schloßteich',vs,fs,'Fjord',True)


def ufermauer(b, ring):
    """The low stone edge of the pond. The water lies on the right of the walk round the ring."""
    n = len(ring)
    quer = []
    for i in range(n):
        (a,c), (u,v) = ring[i-1], ring[(i+1)%n]
        L = hypot(u-a,v-c)
        quer.append((-(v-c)/L,(u-a)/L))
    def p(i, o, z):
        (x,d), (s,t) = ring[i%n], quer[i%n]
        return x+o*s, d+o*t, z
    for i in range(n):
        for (o,z),(q,h),m in (((0.,-.8),(0.,.0),'Bruchstein'),((-.03,.0),(-.03,.05),'Bruchstein'),((-.03,.05),(.13,.05),'Bruchstein'),((.13,.05),(.13,-.03),'Bruchstein')):
            b.face([p(i,o,z),p(i+1,o,z),p(i+1,q,h),p(i,q,h)],m)


parklandschaft()
teich()
b = city_parts()
ufermauer(b,TEICH)
ufermauer(b,INSEL)
b.draw('Uferkante',0,0,0)


def band(b, weg, o0, o1, m, lift=.03, s0=0., s1=None, step=.5, n=None):
    """A path draped over the ground between two offsets from a way."""
    s1 = weg.lang if s1 is None else s1
    k, n = max(1,round((s1-s0)/step)), n or max(1,round(abs(o1-o0)/.5))
    def p(i, j):
        x, d, _ = weg.at(s0+(s1-s0)*i/k,o0+(o1-o0)*j/n)
        return x, d, boden(x,d)+lift
    for i in range(k):
        for j in range(n):
            b.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],m)


UFERWEG = Weg(TEICH,True,0)
STRASSE = Weg([(17.4,-58.),(15.9,-42.),(15.4,-30.),(15.3,-20.),(14.4,-12.4),(12.2,-6.6),(11.2,0.),(11.4,7.),(12.4,15.8)])
wege = city_parts()
band(wege,UFERWEG,.52,1.28,'Kies')
wege.draw('Gravel',0,0,0)
fahrbahn = city_parts()
band(fahrbahn,STRASSE,-.75,.75,'Asphalt',.03,step=.7)
fahrbahn.draw('Road bed',0,0,0)


group('11  •  Schloßkirche')
def flach(f, u0, u1, z0, z1, y, m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m):
    """A bar of width w from a to b, both (u, z), in the plane v = y."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def spitz(u, z, w, h, n=4):
    """Outline of a pointed arch w wide and h high."""
    s = z+h-.866*w
    return ([(u-w/2,z),(u+w/2,z)]+[(u-w/2+w*cos(pi*i/(3*n)),s+w*sin(pi*i/(3*n))) for i in range(n+1)]
            +[(u+w/2-w*cos(pi*i/(3*n)),s+w*sin(pi*i/(3*n))) for i in range(n-1,-1,-1)])


def fläche(f, umriss, y, m):
    f.face([(u,y,z) for u,z in umriss],m)


def maßwerk(f, u, z, w, h, bahnen=3, trim='Tuff hell', pane='Kirchenglas'):
    """A traceried window. The wall is solid, so frame, reveal and glass lie in front of it in thin layers."""
    fläche(f,spitz(u,z-.05,w+.15,h+.14),-.014,trim)
    fläche(f,spitz(u,z-.01,w+.05,h+.045),-.02,'Laibung')
    fläche(f,spitz(u,z,w,h),-.027,pane)
    s, t = z+h-.866*w, w/bahnen
    for i in range(1,bahnen):
        flach(f,u-w/2+i*t-.014,u-w/2+i*t+.014,z,s+.1*w,-.037,trim)
    for i in range(bahnen):
        a, c = u-w/2+i*t, u-w/2+(i+1)*t
        balken(f,(a,s-.06),((a+c)/2,s+.62*t),.024,-.037,trim)
        balken(f,((a+c)/2,s+.62*t),(c,s-.06),.024,-.037,trim)
    if bahnen > 1:
        r = .19*w
        for i in range(8):
            a, c = tau*i/8, tau*(i+1)/8
            balken(f,(u+r*cos(a),s+.5*w+r*sin(a)),(u+r*cos(c),s+.5*w+r*sin(c)),.024,-.038,trim)
    f.block(u,-.035,z-.055,w+.2,.07,.05,trim)


def profil(f, u, w, umriss, m):
    """A buttress: the outline (depth, height) from the foot over the weatherings back to the wall, w wide."""
    for (a,z),(c,h) in zip(umriss,umriss[1:]):
        f.face([(u-w/2,-a,z),(u+w/2,-a,z),(u+w/2,-c,h),(u-w/2,-c,h)],m if abs(a-c) < .01 else 'Tuff hell')
    ring = umriss+[(0.,umriss[0][1])]
    f.face([(u-w/2,-a,z) for a,z in ring],m)
    f.face([(u+w/2,-a,z) for a,z in reversed(ring)],m)


KX, KD, KT = -2.3, 6.2, .17               # centre of the nave and the bearing of its axis, choir to the right


def turm(q):
    """The west tower of 1895, cut down after the war and closed with a copper wedge."""
    a, c, h = .78, 1.3, 5.95
    q.block(0,0,h/2-.1,2*a,2*c,h+.2,'Turmtuff')
    q.block(0,0,.16,2*a+.12,2*c+.12,.36,'Sockelstein')
    for z,o in ((1.55,.05),(3.05,.05),(4.4,.06),(h-.02,.1)):
        q.block(0,0,z,2*a+2*o,2*c+2*o,.08,'Tuff hell')
    q.block(0,0,h+.1,2*a+.28,2*c+.28,.16,'Tuff hell')
    for x,d,t in ((-a,-c,0.),(a,-c,0.),(-a,c,pi),(a,c,pi),(-a,-c,-pi/2),(-a,c,-pi/2),(a,-c,pi/2),(a,c,pi/2)):
        f = Riss(q,x,d,0.,t)
        s = (1 if (x < 0) == (t in (0.,)) else -1) if t in (0.,pi) else (1 if (d > 0) == (t < 0) else -1)
        profil(f,s*.14,.27,[(.4,0.),(.4,1.55),(.3,1.75),(.3,3.05),(.2,3.25),(.2,4.4),(.11,4.6),(.11,5.35),(0.,5.55)],'Turmtuff')
    for t,b_,k in ((0.,a,1),(-pi/2,c,2),(pi/2,c,2)):
        f = Riss(q,*((0.,-c) if t == 0. else (-a,0.) if t < 0 else (a,0.)),0.,t)
        for i in range(k):
            u = (i-(k-1)/2)*1.02
            maßwerk(f,u,4.62,.56 if k == 1 else .6,1.16,2,pane='Laibung')
            for j in range(7):
                f.block(u,-.036,4.68+.1*j,.5,.03,.025,'Sockelstein')
            maßwerk(f,u,3.3,.34,.9,1)
        if t == 0.:
            maßwerk(f,0.,1.8,.4,1.05,2)
            maßwerk(f,0.,.55,.3,.75,1)
        elif t < 0:
            maßwerk(f,0.,1.75,.95,1.2,4)
            fläche(f,spitz(0.,.02,1.1,1.45),-.02,'Tuff hell')
            fläche(f,spitz(0.,.02,.84,1.2),-.03,'Laibung')
            flach(f,-.3,.3,.02,.72,-.04,'Eiche')
    # The wedge: a steep hip whose short ridge runs north and south.
    A, B, r, z, top = a+.12, c+.12, .8, h+.18, h+1.22
    ecken = [(-A,-B,z),(A,-B,z),(A,B,z),(-A,B,z)]
    first = [(0.,-r,top),(0.,r,top)]
    q.add(ecken+first,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],'Kupfer')
    q.block(0,0,top+.01,.07,2*r+.1,.05,'Kupfer')
    for v in (-r,r):
        q.vertical(0,v,top,top+.34,.018,'Gold',.01,6)
        q.block(0,v,top+.24,.13,.02,.02,'Gold')
        lathe(q,0,v,[(top+.03,.01),(top+.07,.04),(top+.11,.01)],'Gold',8)


def dachhecht(q, u, y, z, w, h, k, m):
    """A small shed dormer on a slope of pitch k that faces -v."""
    t = h/(k-.35)
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],'Laibung')
    q.face([(u-w/2-.03,y-.04,z+h),(u+w/2+.03,y-.04,z+h),(u+w/2+.03,y+t,z+h+.35*t),(u-w/2-.03,y+t,z+h+.35*t)],m)
    q.face([(u+w/2,y,z),(u+w/2,y+t,z+h+.35*t),(u+w/2,y,z+h)],m)
    q.face([(u-w/2,y,z+h),(u-w/2,y+t,z+h+.35*t),(u-w/2,y,z)],m)


def schloßkirche(q):
    W, N0, N1, T, F = 1.72, -2.75, 2.65, 2.55, 5.15     # half width, west and east end of the nave, eaves, ridge
    s = (F-T)/W
    q.block((N0+N1)/2,0,T/2-.1,N1-N0,2*W,T+.2,'Tuff')
    q.block((N0+N1)/2,0,.12,N1-N0+.02,2*W+.12,.28,'Sockelstein')
    q.block((N0+N1)/2,0,T-.02,N1-N0,2*W+.16,.09,'Tuff hell')
    e, o = N1+.1, .16
    q.face([(N0,-W-o,T-s*o),(e,-W-o,T-s*o),(e,0,F),(N0,0,F)],'Schiefer')
    q.face([(e,W+o,T-s*o),(N0,W+o,T-s*o),(N0,0,F),(e,0,F)],'Schiefer')
    q.face([(e,-W,T),(e,W,T),(e,0,F)],'Tuff')
    q.face([(N0,W,T),(N0,-W,T),(N0,0,F)],'Tuff')
    q.block((N0+e)/2,0,F+.01,e-N0,.09,.06,'Schiefer hell')
    joch = (N1-N0)/5
    süd = Riss(q,0.,-W)
    for i in range(6):
        u = N0+i*joch+(.13 if i == 0 else -.08 if i == 5 else 0.)
        profil(süd,u,.2,[(.46,0.),(.46,.95),(.32,1.15),(.32,1.9),(0.,2.28)],'Tuff')
    for i in range(5):
        maßwerk(süd,N0+(i+.5)*joch,.62,.6,1.72,3)
    for t,n in ((.2,5),(.52,4)):
        for i in range(n):
            dachhecht(q,N0+(i+.5)*(N1-N0)/n,-W*(1-t),T+t*(F-T),.24,.2,s,'Schiefer')
    # Transept: a gable to the south, a little lower than the nave.
    a, c, V, R = 2.65, 4.15, -2.2, 4.55
    m = (a+c)/2
    q.block(m,(V+W)/2,T/2-.1,c-a,W-V,T+.2,'Tuff')
    q.block(m,(V+W)/2,.12,c-a+.12,W-V+.12,.28,'Sockelstein')
    k = (R-T)/(c-a)*2
    q.face([(a,V,T),(c,V,T),(m,V,R)],'Tuff')
    for A,B in (((a-.12,V-.06),(m,V-.06)),((m,V-.06),(c+.12,V-.06))):
        z0, z1 = (T-.12*k,R) if A[0] < m else (R,T-.12*k)
        q.face([(A[0],-V,z0) if A[0] < m else (B[0],V-.06,z1),(A[0],V-.06,z0) if A[0] < m else (B[0],-V,z1),
                (m,V-.06,R),(m,-V,R)] if A[0] < m else [(c+.12,V-.06,T-.12*k),(c+.12,-V,T-.12*k),(m,-V,R),(m,V-.06,R)],'Schiefer')
    f = Riss(q,m,V)
    for A,B in ((((a-m)-.12,T-.12*k),(0.,R+.02)),((0.,R+.02),((c-m)+.12,T-.12*k))):
        balken(f,A,B,.1,-.075,'Tuff hell')
    maßwerk(f,0.,.62,.86,2.1,4)
    maßwerk(f,0.,3.05,.26,.6,1)
    for s_ in (-1,1):
        profil(f,s_*.66,.2,[(.42,0.),(.42,.95),(.28,1.15),(.28,1.9),(0.,2.28)],'Tuff')
    # Choir with three sides of an octagon.
    P = [(4.1,-1.02),(5.4,-1.02),(6.12,-.44),(6.12,.44),(5.4,1.02),(4.1,1.02)]
    E, G, spitze = 2.45, 4.05, (5.3,0.)
    rings(q,[[(u,v,z) for u,v in P] for z in (-.2,E)],'Tuff')
    rings(q,[[(u+.06*(u > 5),v*1.05,z) for u,v in P] for z in (-.2,.26)],'Sockelstein')
    O = [(u+.12*(u > 5),v*1.13,E-.08) for u,v in P]
    q.face([O[0],O[1],(*spitze,G),(4.1,0,G)],'Schiefer')
    q.face([O[4],O[5],(4.1,0,G),(*spitze,G)],'Schiefer')
    for i in (1,2,3):
        q.face([O[i],O[i+1],(*spitze,G)],'Schiefer')
    for (u,v),(s_,t) in zip(P[:4],P[1:5]):
        L = hypot(s_-u,t-v)
        f = Riss(q,(u+s_)/2,(v+t)/2,0.,atan2(t-v,s_-u))
        maßwerk(f,0.,.62,.46 if L < 1. else .5,1.65,2)
    for (u,v),t in ((P[1],-.35),(P[2],.8),(P[3],pi/2+.4)):
        profil(Riss(q,u,v,0.,t),0.,.17,[(.4,0.),(.4,.95),(.27,1.12),(.27,1.85),(0.,2.2)],'Tuff')
    q.vertical(*spitze,G-.05,G+.42,.02,'Gold',.01,6)
    # The Romanesque apse of the abbey church on the east side of the transept.
    lathe(q,4.55,-1.62,[(-.2,.5),(1.2,.5)],'Tuff hell',14)
    lathe(q,4.55,-1.62,[(1.16,.57),(1.24,.57),(1.78,.03)],'Schiefer',14)
    turm(Riss(q,-3.52,0.))


b = city_parts()
schloßkirche(Riss(b,KX,KD,H,KT))
b.draw('Schloßkirche',0,0,0)
plots.reserve(KX+.9,KD+.1,11.6,5.6,KT,fixed=True)


group('12  •  Schloßberg')
scheiben = ('cool','smoke','cool','honey','smoke','cool','amber','curtain','cool')


def fenster(f, u, y, z, w, h, rahmen='Stuck', pane=None):
    flach(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.028,y-.012,rahmen)
    flach(f,u-w/2,u+w/2,z,z+h,y-.021,pane or würfel.choice(scheiben))
    flach(f,u-.011,u+.011,z,z+h,y-.027,rahmen)
    flach(f,u-w/2,u+w/2,z+.62*h-.01,z+.62*h+.01,y-.024,rahmen)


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


def gaube(q, u, b, h, k, t, w, f, wall, roof, pane=True):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.5*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    if pane:
        flach(q,u-.3*w,u+.3*w,z+.16*f,z+.92*f,v-.012,würfel.choice(scheiben))
        flach(q,u-.012,u+.012,z+.16*f,z+.92*f,v-.018,'Stuck')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def flügel(q, w, l, h, rise, felder, dach='Biberschwanz', wand='Putz weiß', gauben=(0,0), zwerch=False):
    """A wing of the abbey: two rows of stone-framed windows and a steep tiled roof with small dormers."""
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,.02,w+.07,l+.07,.36,'Sockelstein')
    satteldach(q,w,l,h,rise,dach,wand,'Tuff hell')
    q.block(0,0,h+rise+.01,w+.1,.09,.05,dach)
    for side in (0,1,3):
        f, L, D = Riss(q,0,0,0,side*pi/2), w if side == 0 else l, l if side == 0 else w
        n = felder if side == 0 else max(2,round(felder*l/w))
        for i in range(n):
            u = (i+.5)*L/n-L/2
            if not (zwerch and side == 0 and abs(u) < .3):
                fenster(f,u,-D/2,.3,.24,.4,'Tuff hell')
            fenster(f,u,-D/2,.98,.26,.44,'Tuff hell')
        if side:
            for u,z in ((-.2*l,.12),(.2*l,.12),(0,.48)):
                fenster(f,u,-D/2,h+z*rise,.17,.2,'Tuff hell')
    k = 2*rise/l
    for t,n in zip((.16,.5),gauben):
        for i in range(n):
            if not (zwerch and t < .4 and abs(abs((i+.5)/n-.5)-.25) < .14):
                dachhecht(q,((i+.5)/n-.5)*w,-l/2*(1-t),h+t*rise,.2,.15,k,dach)
    if zwerch:
        for u in (-.25*w,.25*w):
            gaube(q,u,l/2,h,k,0.,.86,.36,wand,dach,False)
            for v in (-.17,.17):
                fenster(q,u+v,-l/2,h+.05,.17,.27,'Tuff hell')
            fenster(q,u,-l/2,h+.46,.13,.16,'Tuff hell')
        for j in range(7):
            for c in (-1,1):
                e = .16 if j%2 else .11
                flach(q,c*(w/2-e/2)-e/2,c*(w/2-e/2)+e/2,.2+.2*j,.37+.2*j,-l/2-.01,'Tuff hell')
        arch(q,0,-l/2-.012,.0,.52,.8,.26,'Tuff hell')
        arch(q,0,-l/2-.02,.0,.38,.7,.19,'Eiche')


b = city_parts()
Q = Riss(b,KX,KD,H,KT)
flügel(Riss(Q,1.95,-6.6,-.32),4.5,1.55,1.62,1.35,9,gauben=(6,5),zwerch=True)
flügel(Riss(Q,3.42,-4.02,0.,pi/2),3.65,1.5,1.55,1.25,6,gauben=(4,3))
b.draw('Schloßbergmuseum',0,0,0)
plots.reserve(*Q.point(1.95,-6.6)[:2],4.9,2.,KT,fixed=True)
plots.reserve(*Q.point(3.42,-4.02)[:2],2.,4.,KT,fixed=True)



def sicht(x, d, nx, nd):
    """Does a wall with this normal show itself to the camera?"""
    return (linse.x-x)*nx+(linse.d-d)*nd > .02*hypot(linse.x-x,linse.d-d)


def seiten(q, x, d, turn, w, l, zeigen=(0,1,2,3)):
    """The visible walls of a body w x l, each as (number, frame with its wall at y, length, y)."""
    for k,(nx,nd) in enumerate(((sin(turn),-cos(turn)),(cos(turn),sin(turn)),(-sin(turn),cos(turn)),(-cos(turn),-sin(turn)))):
        if k in zeigen and sicht(x,d,nx,nd):
            yield k, Riss(q,0,0,0,k*pi/2), w if k%2 == 0 else l, -(l if k%2 == 0 else w)/2


def grund(x, d, w, l, turn):
    """Ground level under the corners of a plot, lowest and highest."""
    c, s = cos(turn), sin(turn)
    z = [boden(x+c*a*w/2-s*b*l/2,d+s*a*w/2+c*b*l/2) for a in (-1,1) for b in (-1,1)]
    return min(z), max(z)


eichen = ('Eiche','Eiche','Eiche braun','Eiche rot')


def fachwerk(f, L, y, z, s, n, holz):
    """A storey of timber framing on the wall v = y: sill, rail, plate, posts, and in every bay a window over braces."""
    t = L/n
    for lo,hi in ((0.,.08),(.33*s,.33*s+.045),(s-.055,s)):
        flach(f,-L/2,L/2,z+lo,z+hi,y-.012,holz)
    for i in range(n+1):
        u = min(L/2-.028,max(-L/2+.028,-L/2+i*t))
        flach(f,u-.028,u+.028,z,z+s,y-.016,holz)
    for i in range(n):
        u, w = -L/2+(i+.5)*t, min(.34,.56*t)
        fenster(f,u,y,z+.46*s,w,.39*s)
        lo, hi, e = z+.08, z+.33*s, t/2-.02
        if i%3 == 1:
            balken(f,(u-e,lo),(u+e,hi),.04,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.04,y-.0145,holz)
        else:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.2*e,lo),.045,y-.013,holz)


def gasthaus(p, x, d, w, l, floors, turn=0., *, holz='Eiche', wall='Putz weiß', roof='Biberschwanz', s=.55, rise=None, front=False, zwerch=False, gauben=0, laden=True):
    """A timber-framed inn over a stone ground floor. front=True turns the gable to the street."""
    lo, hi = grund(x,d,w,l,turn)
    q = Riss(p,x,d,.6*lo+.4*hi,turn)
    q.block(0,0,-.42,w+.08,l+.08,.9,'Bruchstein')
    over, n, top = .05, max(2,round(w/.6)), floors*s
    tief = [l+2*over*j for j in range(floors)]
    for j,L in enumerate(tief):
        q.block(0,0,(j+.5)*s,w,L,s,wall)
    rise = rise or .62*(w if front else tief[-1])
    for k,f,_,_ in seiten(q,x,d,turn,w,l):
        across = k%2 == 0
        m = n if across else max(2,round(l/.66))
        for j,L in enumerate(tief):
            span, y = (w,-L/2) if across else (L,-w/2)
            if j == 0:
                flach(f,-span/2,span/2,0.,.12*s,y-.012,'Bruchstein')
                for i in range(m):
                    u = (i+.5)*span/m-span/2
                    if i == m//2 and k == 0:
                        flach(f,u-.15,u+.15,0.,.78*s,y-.0165,'Tuff hell')
                        flach(f,u-.11,u+.11,.02,.72*s,y-.021,'Eiche rot')
                    else:
                        fenster(f,u,y,.24*s,min(.32,.5*span/m),.46*s,holz,'honey' if laden else None)
                for i in range(m+1):
                    u = min(span/2-.028,max(-span/2+.028,-span/2+i*span/m))
                    flach(f,u-.028,u+.028,.12*s,s,y-.013,holz)
            else:
                fachwerk(f,span,y,j*s,s,m,holz)
                if across:
                    for i in range(m+1):
                        f.block(min(span/2-.035,max(-span/2+.035,-span/2+i*span/m)),y+.03,j*s-.045,.06,.08,.09,holz)
        if across == front:
            L, y = (w,-tief[-1]/2) if front else (tief[-1],-w/2)
            flach(f,-L/2,L/2,top,top+.06,y-.012,holz)
            for t in (.36,.7):
                flach(f,-L/2*(1-t),L/2*(1-t),top+t*rise,top+t*rise+.045,y-.012,holz)
            for c in (-1,1):
                balken(f,(c*(L/2-.02),top),(0,top+rise-.02),.07,y-.014,holz)
                balken(f,(c*.32*L,top+.04),(c*.2*L,top+.36*rise),.04,y-.013,holz)
                flach(f,c*.115*L-.02,c*.115*L+.02,top,top+.7*rise,y-.013,holz)
            for u,t in ((-.23*L,.1),(0.,.1),(.23*L,.1),(0,.43)):
                fenster(f,u,y,top+t*rise,min(.2,.11*L),.19*rise)
    if front:
        satteldach(Riss(q,0,0,0,pi/2),tief[-1],w,top,rise,roof,wall,holz)
        q.block(0,0,top+rise+.01,.08,tief[-1]+.1,.05,roof)
    else:
        satteldach(q,w,tief[-1],top,rise,roof,wall,holz)
        q.block(0,0,top+rise+.01,w+.1,.08,.05,roof)
        b_, k = tief[-1]/2, 2*rise/tief[-1]
        if zwerch:
            gaube(q,0,b_,top,k,0.,.44*w,.34*rise,wall,roof,False)
            for u in (-.1*w,.1*w):
                fenster(q,u,-b_,top+.08*rise,min(.24,.12*w),.22*rise,holz)
            for c in (-1,1):
                flach(q,c*(.22*w-.025)-.025,c*(.22*w-.025)+.025,top,top+.34*rise,-b_-.013,holz)
                balken(q,(c*.21*w,top+.34*rise),(0,top+.34*rise+.21*w),.05,-b_-.013,holz)
        for i in range(gauben):
            u = ((i+.5)/gauben-.5)*.92*w
            if not (zwerch and abs(u) < .3*w):
                gaube(q,u,b_,top,k,.34,min(.3,.5*w/gauben),.17*rise,wall,roof)
    u, v = (.2*w,.2*l) if front else (.3*w,.12*l)
    q.block(u,v,top+rise,.18,.22,.42,'Ziegel')
    q.block(u,v,top+rise+.21,.23,.27,.05,'Sockelstein')
    plots.reserve(x,d,w+.15,l+.2,turn,fixed=True)


def schloßmauern():
    """Two retaining walls on the south side of the hill and the stairs that climb through them."""
    b = city_parts()
    kamm = lambda x: float(np.interp(x,[-20,-13,-8,-3,2,4.7],[-3.4,-2.1,-1.7,-1.6,-1.6,-1.4]))
    def mauer(x0, x1, e, unten, oben, dick=.16, lücke=None):
        n = round((x1-x0)/.5)
        for i in range(n):
            a, c = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
            if lücke and lücke[0] < (a+c)/2 < lücke[1]:
                continue
            p, q = kamm(a)-e, kamm(c)-e
            b.face([(a,p,unten),(c,q,unten),(c,q,oben),(a,p,oben)],'Bruchstein')
            for (o,z),(r,h) in zip(((-.03,oben),(-.03,oben+.06),(dick+.03,oben+.06),(dick+.03,oben)),((-.03,oben+.06),(dick+.03,oben+.06),(dick+.03,oben),(-.03,oben))):
                b.face([(a,p+o,z),(c,q+o,z),(c,q+r,h),(a,p+r,h)],'Platten')
            b.face([(c,q+dick,unten+.3),(a,p+dick,unten+.3),(a,p+dick,oben),(c,q+dick,oben)],'Bruchstein')
        for x,s in ((x0,-1),(x1,1)):
            d = kamm(x)-e
            v = [(x,d,unten),(x,d+dick,unten),(x,d+dick,oben),(x,d,oben)]
            b.face(v if s > 0 else v[::-1],'Bruchstein')
    tx = -5.
    mauer(-11.5,4.6,.42,H-1.15,H+.13,lücke=(tx-.5,tx+.5))
    mauer(-10.5,3.8,1.62,.45,1.36,lücke=(tx-.5,tx+.5))
    for i in range(6):                    # buttresses of the upper wall
        x = -10.2+2.4*i+(1.2 if i > 1 else 0.)
        b.block(x,kamm(x)-.5,H-.62,.24,.2,1.02,'Bruchstein')
        b.block(x,kamm(x)-.5,H-.1,.28,.24,.05,'Platten')
    n, d0, d1 = 34, kamm(tx)-3.36, kamm(tx)+.05
    for i in range(n):
        d, z = d0+(d1-d0)*(i+.5)/n, H*(i+1)/n
        b.block(tx,d,z/2-.1,.86,(d1-d0)/n+.004,z+.2,'Platten')
    for s in (-1,1):
        for i in range(8):
            a, c = i/8, (i+1)/8
            p, q, z, h = d0+(d1-d0)*a, d0+(d1-d0)*c, H*a+.2, H*c+.2
            x = tx+s*.49
            for u in (-.06,.06):
                v = [(x+u,p,z-.9),(x+u,q,h-.9),(x+u,q,h),(x+u,p,z)]
                b.face(v if u > 0 else v[::-1],'Bruchstein')
            b.face([(x-.08,p,z+.02),(x+.08,p,z+.02),(x+.08,q,h+.02),(x-.08,q,h+.02)],'Platten')
        b.block(tx+s*.49,d0-.02,.16,.2,.2,.42,'Bruchstein')
        b.block(tx+s*.49,d0-.02,.4,.25,.25,.06,'Platten')
    b.draw('Schloßberg • Mauern',0,0,0)
    plots.reserve(tx,(d0+d1)/2,1.3,d1-d0+.4,fixed=True)


schloßmauern()

platz = city_parts()
GASSE = Weg([(-30.,7.4),(-22.,6.2),(-16.4,5.2),(-11.2,6.2),(-8.2,5.4),(-7.3,2.6),(-5.9,.6),(-5.,-1.4)])
band(platz,GASSE,-.42,.42,'Platten',.03,step=.45)
band(platz,Weg([(-6.6,1.7),(-4.,2.),(-1.8,2.1),(-1.,1.),(-.9,-.6)]),-.5,.5,'Platten',.034,step=.4)
band(platz,Weg([(-5.4,-.7),(-3.,-.75),(4.6,-1.1)]),-.3,.3,'Platten',.038,step=.4)
platz.draw('Schloßplatz',0,0,0)


def schirm(b, x, d, farbe, h=.56):
    """A parasol over a table and two chairs."""
    q = Riss(b,x,d,boden(x,d)+.03,würfel.uniform(0,1))
    q.vertical(0,0,0,h,.012,'Lack weiß',n=5)
    lathe(q,0,0,[(h-.09,.34),(h-.075,.34),(h+.05,.02)],farbe,8)
    lathe(q,0,0,[(.18,.15),(.2,.15)],'Holz',8)
    q.vertical(0,0,0,.18,.03,'Eisen',n=5)
    for a in (.3,2.4,4.4):
        q.block(.26*cos(a),.26*sin(a),.09,.09,.09,.18,'Holz')


b = city_parts()
for x,d in ((-3.6,.45),(-2.7,.05),(-3.5,-.35),(-2.4,.95)):
    schirm(b,x,d,'e9e0cc')
b.draw('Schloßterrasse',0,0,0)
plots.reserve(-3.,.3,2.4,2.2,fixed=True)

b = city_parts()
for x,d,w,l,n,t,m in ((7.7,-4.6,2.7,1.6,2,-.1,dict(zwerch=True,gauben=2,wall='Putz creme')),              # Kellerhaus
                      (5.5,-3.3,1.7,1.7,2,.12,dict(front=True,holz='Eiche braun',roof='Biber braun')),
                      (9.6,-1.3,1.9,1.6,2,-.25,dict(front=True,wall='Putz ocker',roof='Biber hell')),
                      (7.4,-.8,2.2,1.5,2,-.06,dict(gauben=3,holz='Eiche',roof='Biber braun')),
                      (9.1,2.1,2.3,1.6,2,.1,dict(gauben=2,holz='Eiche rot',wall='Putz creme')),
                      (7.1,3.1,1.7,1.8,2,-.08,dict(front=True,holz='Eiche',roof='Biberschwanz')),
                      (8.7,5.6,2.4,1.6,2,.05,dict(zwerch=True,holz='Eiche braun',roof='Biber hell')),
                      (6.5,7.2,2.1,1.6,2,.1,dict(gauben=2,holz='Eiche',wall='Putz ocker'))):
    gasthaus(b,x,d,w,l,n,t,**m)
b.draw('Gasthäuser',0,0,0)


group('13  •  Schloßviertel')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz grau','Putz rosa','Putz grün','Putz creme','Putz weiß','Putz grau','Ziegel')
dächer = ('Schiefer','Schiefer','Biber braun','Schiefer hell','Biberschwanz')


def mietshaus(p, x, d, w, l, n, turn, *, wand='Putz creme', zier='Stuck', dach='Schiefer', s=.5, erker=False, giebel=False, laden=False, frei=(0,1,2,3), z=None):
    """A tenement of about 1900: rendered storeys with brick or stucco trim under a mansard with dormers."""
    z = grund(x,d,w,l,turn)[0] if z is None else z
    q = Riss(p,x,d,z,turn)
    h, m = n*s+.16, max(3,round(w/.52))
    q.block(0,0,h/2-.2,w,l,h+.4,wand)
    # plinth and cornice stop at the party wall and turn the corner only at the end of a row
    for z_,über,tief,hoch_,stoff in ((.02,.025,.05,.2,'Sockelstein'),(h-.03,.05,.14,.08,'Stuck')):
        links, rechts = (w/2+(über if k in frei else .01) for k in (3,1))
        q.block((rechts-links)/2,0,z_,links+rechts,l+tief,hoch_,stoff)
    for k,f,L,y in seiten(q,x,d,turn,w,l,frei):
        voll, t = k%2 == 0, L/m if k%2 == 0 else L/max(2,round(l/.72))
        cells = m if voll else max(2,round(l/.72))
        for j in range(n):
            f.block(0,y-.015,.16+j*s-.03,L+.02,.04,.045,zier) if j else None
            for i in range(cells):
                u, lo = (i+.5)*t-L/2, .16+j*s
                if j == 0 and k == 0 and laden and i != m//2:
                    flach(f,u-.42*t,u+.42*t,.06,.42,y-.012,'Eiche')
                    flach(f,u-.36*t,u+.36*t,.1,.36,y-.021,würfel.choice(('honey','amber','honey','cool')))
                elif j == 0 and k == 0 and i == m//2:
                    flach(f,u-.13,u+.13,.02,.44,y-.012,zier)
                    flach(f,u-.09,u+.09,.02,.39,y-.021,'Eiche rot')
                elif not (erker and voll and abs(u) < .4 and 0 < j < n-1):
                    fenster(f,u,y,lo+.07,min(.23,.5*t),.29,zier)
                    if voll and j in (1,2):
                        f.block(u,y-.03,lo+.43,.33,.05,.035,zier)
        if voll and zier == 'Ziegel':
            for j in range(2*n):
                for c in (-1,1):
                    e = .1 if j%2 else .07
                    flach(f,c*(L/2-e/2)-e/2,c*(L/2-e/2)+e/2,.14+j*s/2,.14+(j+.8)*s/2,y-.01,zier)
        if erker and k == 0:
            g = Riss(f,0,y,0)
            z0, z1 = .16+s, .16+(n-1)*s
            g.block(0,-.12,(z0+z1)/2,.8,.24,z1-z0,wand)
            rings(g,[[(a*.4*e,-.24*e if c else 0.,z_) for a,c in ((-1,1),(1,1),(1,0),(-1,0))] for z_,e in ((z0-.22,.4),(z0,1.04))],zier)
            rings(g,[[(a*.44*e,-.27*e if c else 0.,z_) for a,c in ((-1,1),(1,1),(1,0),(-1,0))] for z_,e in ((z1,1.),(z1+.04,1.),(z1+.24,.35))],dach)
            for j in range(1,n-1):
                for u in (-.19,.19):
                    fenster(g,u,-.24,.23+j*s,.24,.29,zier)
    e, k1, z1, z2 = l/2+.09, .26, h+.56, h+.86
    linie = [(-e,h),(-e+k1,z1),(0.,z2),(e-k1,z1),(e,h)]
    for (a,z0),(c,h1) in zip(linie,linie[1:]):
        q.face([(-w/2-.02,a,z0),(w/2+.02,a,z0),(w/2+.02,c,h1),(-w/2-.02,c,h1)],dach)
    q.face([(w/2+.02,a,z0) for a,z0 in linie],wand)
    q.face([(-w/2-.02,a,z0) for a,z0 in linie[::-1]],wand)
    for f,a in ((q,0.),(Riss(q,0,0,0,pi),pi)):
        if sicht(x,d,sin(turn+a),-cos(turn+a)):
            if giebel and a == 0.:
                b_ = .42*w
                f.block(0,-l/2+.3,h+.3,b_,.62,.62,wand)
                polygon(f,[(-b_/2-.04,h+.56),(b_/2+.04,h+.56),(b_/2+.04,h+.64),(.3*b_,h+.78),(.24*b_,h+1.02),(.07*b_,h+1.14),(0,h+1.3),(-.07*b_,h+1.14),(-.24*b_,h+1.02),(-.3*b_,h+.78),(-b_/2-.04,h+.64)],-l/2-.03,.1,zier)
                satteldach(Riss(f,0,.05,0,pi/2),l-.1,b_,h+.6,.36,dach,wand,zier,.02,0.)
                for u in (-.24*b_,.24*b_):
                    fenster(f,u,-l/2-.01,h+.16,.2,.3,zier)
                fenster(f,0,-l/2-.03,h+.7,.15,.22,zier)
            for i in range(m):
                u = (i+.5)*w/m-w/2
                if ((i+(m%2 == 0))%2 == 0 or m < 4) and not (giebel and a == 0. and abs(u) < .32*w):
                    f.block(u,-e+.26,h+.26,.27,.3,.36,zier if zier == 'Ziegel' else wand)
                    f.block(u,-e+.24,h+.46,.35,.4,.05,dach)
                    flach(f,u-.08,u+.08,h+.13,h+.39,-e+.1,würfel.choice(scheiben))
    for i in range(2):
        u = (.36-.72*i)*w
        q.block(u,.08*l,z2+.06,.17,.3,.36,'Ziegel')
    plots.reserve(x,d,w+.06,l+.2,turn,fixed=True)


def türmchen(p, x, d, z0, z1, r=.36, wand='Putz creme', dach='Schiefer'):
    """The corner turret of a block."""
    lathe(p,x,d,[(z0-.3,.4*r),(z0,r),(z1,r)],wand,8,pi/8)
    lathe(p,x,d,[(z1,r+.06),(z1+.07,r+.06)],'Stuck',8,pi/8)
    lathe(p,x,d,[(z1+.07,r+.04),(z1+.25,.72*r),(z1+.5,.6*r),(z1+1.15,.02)],dach,8,pi/8)
    p.vertical(x,d,z1+1.1,z1+1.4,.012,'Gold',.006,5)
    for k in range(8):
        f = Riss(p,x,d,0.,k*pi/4)
        for z in np.arange(z0+.12,z1-.3,.5):
            flach(f,-.09,.09,z,z+.27,-r*cos(pi/8)-.008,würfel.choice(scheiben))


def reihe(p, x, d, turn, breiten, *, l=2.1, n=(4,4,3,5), s=.5, laden=.5):
    """Houses side by side. (x, d) is the left end of the street front, turn its bearing."""
    u, zuletzt = 0., None
    for i,w in enumerate(breiten):
        c, t = cos(turn), sin(turn)
        k = l+würfel.uniform(-.1,.15)
        X, D = x+c*(u+w/2)-t*k/2, d+t*(u+w/2)+c*k/2
        wand = würfel.choice([m for m in putze if m != zuletzt])
        zuletzt = wand
        zier = 'Ziegel' if wand != 'Ziegel' and würfel.random() < .3 else 'Stuck'
        ende = (i == 0,i == len(breiten)-1)
        mietshaus(p,X,D,w-.02,k,würfel.choice(n),turn,wand=wand,zier=zier,dach=würfel.choice(dächer),s=s*würfel.uniform(.95,1.06),erker=würfel.random() < .5 and w > 1.9,giebel=würfel.random() < .5,
                  laden=würfel.random() < laden,frei=(0,2)+((3,) if ende[0] else ())+((1,) if ende[1] else ()))
        u += w


b = city_parts()
for x,d,t,breiten in ((17.1,-34.6,.04,(2.2,2.4,2.1,2.3)),(17.,-21.6,.03,(2.1,2.3,2.2,2.,2.3)),(14.,-6.2,-.03,(2.2,1.9,2.4,2.1,2.3,2.)),(13.1,6.6,.05,(2.3,2.,2.2,2.4,2.1,2.3)),
                      (20.,-14.4,.03,(2.2,2.2,2.,2.4)),(19.4,-43.4,.05,(2.2,2.,2.4))):
    reihe(b,x,d,t,breiten)
# fronts towards the street along the pond: the walk runs towards the viewer
for x,d,t,breiten in ((17.05,-25.6,-1.6,(2.2,2.1,2.3)),(15.9,-11.2,-1.72,(2.1,2.3,2.4)),(12.9,2.6,-1.5,(2.2,2.))):
    reihe(b,x,d,t,breiten)
for x,d,n in ((17.1,-21.4,4),(14.1,-6.,4),(13.2,6.8,4)):
    türmchen(b,x,d,.7,n*.5+.3,.38,'Putz weiß')
b.draw('Mietshäuser',0,0,0)


def walmdach(q, w, l, h, rise, m, over=.12, first=None):
    A, B = w/2+over, l/2+over
    r = max(0.,A-B) if first is None else first/2
    q.add([(-A,-B,h),(A,-B,h),(A,B,h),(-A,B,h),(-r,0,h+rise),(r,0,h+rise)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],m)
    q.block(0,0,h-.03,2*A-.02,2*B-.02,.06,'Stuck')


def villa(p, x, d, turn, *, wand='Putz creme', dach='Schiefer', turm=False, k=1.):
    """A house in a garden: hipped roof, a gabled bay to the street, a glazed veranda, sometimes a turret."""
    lo, hi = grund(x,d,2.5*k,2.*k,turn)
    q = Riss(p,x,d,.7*lo+.3*hi,turn,k)
    w, l, h = 2.3, 1.9, 1.16
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,-.2,w+.06,l+.06,.66,'Bruchstein')
    walmdach(q,w,l,h,.95,dach)
    for i,f,L,y in seiten(q,x,d,turn,w,l):
        m = 4 if i%2 == 0 else 3
        for j in range(2):
            for a in range(m):
                if not (i == 0 and a > 1):
                    fenster(f,(a+.5)*L/m-L/2,y,.2+.52*j,.25,.31)
        f.block(0,y-.015,.62,L+.02,.04,.04,'Stuck')
    q.block(.55,-l/2-.12,.62,.95,.5,1.5,wand)
    g = Riss(q,.55,-l/2-.12,0,0)
    satteldach(Riss(g,0,.1,0,pi/2),.75,.95,1.37,.62,dach,wand)
    for z in (.2,.76):
        for u in (-.2,.2):
            fenster(g,u,-.25,z,.24,.34)
    fenster(g,0,-.27,1.46,.18,.2)
    q.block(-.62,-l/2-.24,.24,.9,.5,.5,'Stuck')
    for u in (-.9,-.62,-.34):
        flach(q,u-.12,u+.12,.12,.42,-l/2-.5,'honey')
    q.block(-.62,-l/2-.24,.52,1.,.6,.05,'Kupfer')
    if turm:
        türmchen(q,-w/2+.12,-l/2+.12,.5,1.9,.34,wand,dach)
    q.block(.4,.3,h+.95,.17,.22,.5,'Ziegel')
    plots.reserve(x,d,2.7*k,2.9*k,turn,fixed=True)


b = city_parts()
for x,d,t,m in ((-18.2,-29.6,.5,dict(wand='Putz weiß',turm=True)),(-19.8,-22.4,.7,dict(wand='Putz ocker',dach='Biberschwanz')),(-19.6,-14.4,.6,dict(turm=True)),
                (-17.4,-3.2,.25,dict(wand='Putz weiß',dach='Biber braun')),(-13.2,1.6,.2,dict(wand='Putz rosa',turm=True)),(-18.6,3.4,.35,dict(wand='Putz grau')),
                (-14.6,7.4,.15,dict(wand='Putz ocker',dach='Biberschwanz')),(-20.6,9.6,.3,dict(wand='Putz weiß',turm=True)),(-9.6,9.6,.1,dict(wand='Putz creme',dach='Biber braun'))):
    villa(b,x,d,t,**m)
b.draw('Villen',0,0,0)


group('14  •  Tal der Chemnitz')
fluss = [(10.2,11.),(8.9,24.),(8.4,36.),(9.8,48.),(13.6,60.),(15.,80.),(12.,103.)]
town.river(fluss,1.8)
town.avenue([(12.6,15.),(14.,24.),(17.4,38.),(19.4,60.),(16.,101.)],1.7)

BÄNDER = ('5aa39c','d2484a','86b84a','5fa8d8','f2a93c','9c6aa8','f0cf3f')   # from the foot: Aquamarin, Erdbeerrot, ... Verkehrsgelb


def esse(h, r):
    """The chimney of the northern power station, 302 m, in the seven colours of Daniel Buren. Lamps under each
    gallery wash the band above them at night."""
    b, t = city_parts(), h/7
    weit = lambda z: r*(1-.53*(z/h)**.75)
    for i,tone in enumerate(BÄNDER):
        name = f'Esse {i+1}'
        mat = surface(name,tone,.62)
        g = bd._Graph(mat)
        g.bs.inputs['Emission Color'].default_value = color(tone)
        z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
        fall = g.math('POWER',g.math('SUBTRACT',1.08,g.math('FRACT',g.math('DIVIDE',z,t)),clamp=True),1.2)
        g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',fall,g.daily(dict(night=2.1,dusk=1.5,dawn=.4,day=0.,evening=.1))))
        lathe(b,0,0,[(t*(i+j/3)-(.6 if i+j == 0 else 0.),weit(t*(i+j/3))) for j in range(4)],name,20,caps=i == 6)
        if i:
            lathe(b,0,0,[(t*i-.05,weit(t*i)),(t*i-.03,weit(t*i)+.1),(t*i+.04,weit(t*i)+.1),(t*i+.04,weit(t*i))],'8b8b8e',20,caps=False)
    for z in (h-.12,4*t+.1):
        for a in (.4,2.5,4.6):
            k = weit(z)+.06
            b.block(k*cos(a),k*sin(a),z,.11,.11,.11,bd._spark('ff4a30',9.))
    return b


ex, ed = town.spot(5.2,.4585)
hoch_ = linse.at(5.2,.298,ed)[1]-town.ground(ex,ed)
town.put(esse(hoch_,.041*hoch_),ex,ed,name='Bunte Esse',haze=.1,clear=.6)


def kraftwerk():
    """Boiler houses, the turbine hall and two cooling towers. The plant went cold in January 2024, so nothing steams."""
    b = city_parts()
    blech, glas_ = bd.facade('c8ccca',.36,.42,pane=(1.,.3),lit=.12), bd.facade('d9d4c8',.4,.5,pane=(.72,.55),lit=.3)
    for x,d,w,l,h,m in ((-1.9,.4,2.3,2.6,3.6,blech),(.7,.5,2.2,2.6,3.2,blech),(-.6,-1.6,5.4,1.4,1.7,glas_),(3.1,.2,1.8,2.4,2.1,blech)):
        b.block(x,d,h/2-.4,w,l,h+.8,m)
        b.block(x,d,h+.05,w+.08,l+.08,.12,'8f9698')
    b.tube((1.5,.6,1.),(4.3,2.,2.6),.2,'a9adab',n=6)
    for x,d,h in ((-.6,1.3,5.2),(4.,1.4,4.4)):
        b.vertical(x,d,2.,h,.17,'cfc8bd',.12,10)
    return b


town.put(kraftwerk(),ex-3.4,ed+4.,.2,name='Heizkraftwerk Nord',haze=.18,scale=.86)
for i,(u,top) in enumerate(((6.4,.4535),(7.35,.4505))):
    town.put(bd.cooling_tower(3.4),*town.spot(u,top),name=f'Kühlturm {i+1}',haze=.2,scale=.9)


def schönherr():
    """The mill on the river: a long brick front of four storeys, the clock tower of 1900, weaving sheds and a stack."""
    b = city_parts()
    front, halle = bd.facade('b9705a',.34,.46,pane=(.62,.66),frame='e8dcc8',lit=.4), bd.facade('c08a6e',.5,.5,pane=(.7,.5),frame='e8dcc8',lit=.35)
    b.block(0,0,.92,6.4,1.5,2.6,front)
    b.block(0,0,2.25,6.55,1.65,.1,'e0d2bc')
    frieze(b,0,0,[(2.3,6.5,1.6),(2.8,5.7,.5)],'56606b')
    b.block(-3.8,2.,.6,1.4,5.4,2.,halle)
    frieze(b,-3.8,2.,[(1.6,1.5,5.5),(2.05,.5,4.6)],'56606b')
    for i in range(6):                    # the north light of the sheds
        y = 1.2+.72*i
        b.block(.6,y+.3,.3,6.6,.7,1.4,halle)
        b.add([(-2.7,y-.06,1.),(3.9,y-.06,1.),(3.9,y-.06,1.08),(-2.7,y-.06,1.08),(3.9,y+.62,1.45),(-2.7,y+.62,1.45),(3.9,y+.62,1.),(-2.7,y+.62,1.)],
              [(0,1,2,3),(3,2,4,5),(1,6,4,2),(7,0,3,5)],'7c8791')
    x, y = .6, -.62
    b.block(x,y,1.9,1.05,1.05,4.6,bd.facade('b9705a',.34,.46,pane=(.4,.62),frame='e8dcc8',lit=.3))
    b.block(x,y,3.35,1.2,1.2,.1,'e0d2bc')
    b.block(x,y,3.75,1.02,1.02,.8,'c9806a')
    for a in range(4):
        f = Riss(b,x,y,0.,a*pi/2)
        f.face([(.34*cos(tau*k/14),-.545,3.75+.34*sin(tau*k/14)) for k in range(14)],'Lack weiß')
        balken(f,(0,3.75),(0,3.99),.035,-.56,'Eisen')
        balken(f,(0,3.75),(.16,3.68),.035,-.562,'Eisen')
    b.block(x,y,4.18,1.2,1.2,.08,'e0d2bc')
    rings(b,[[(x+u*w,y+v*w,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((4.22,.6),(4.6,.34),(4.9,.3),(5.7,.02))],'6f9a86')
    b.vertical(2.9,5.2,0.,4.9,.19,'a8604a',.13,12)
    return b


mx, md = town.spot(7.05,.5105)
town.put(schönherr(),mx,md,-.12,name='Schönherrfabrik',haze=.05,flood=.18,scale=.92)


def rakete():
    """The cosmonaut centre in the Küchwald: a model rocket on the roof of a low round house."""
    b = city_parts()
    lathe(b,0,0,[(-.4,1.1),(.55,1.1),(.55,1.22),(.68,1.22),(.8,.5)],'d9d6cc',16)
    for k in range(12):
        f = Riss(b,0,0,0,k*tau/12)
        flach(f,-.2,.2,.1,.42,-1.09,'honey' if k%3 else 'cool')
    lathe(b,0,0,[(.7,.2),(1.1,.24),(2.5,.24),(2.55,.21),(3.4,.21),(3.75,.13),(4.05,.02)],'f1efe8',14)
    for z,r in ((1.35,.247),(2.5,.247),(3.36,.217)):
        lathe(b,0,0,[(z,r),(z+.13,r)],'c8402f',14,caps=False)
    for k in range(4):
        a = k*pi/2+.5
        x, y = .33*cos(a), .33*sin(a)
        lathe(b,x,y,[(.7,.1),(1.5,.1),(1.95,.01)],'f1efe8' if k%2 else 'c8402f',8)
    return b


for i,(u,top,h,w) in enumerate(((11.2,.4475,2.9,1.5),(12.5,.4495,3.2,1.5),(13.9,.448,2.8,1.5),(16.2,.451,3.,1.7),(17.6,.4485,2.7,1.5))):
    town.put(bd.skyscraper(h,w,.62,style='slab',tone=('e4ddd0','d9cdb9','dfe0da')[i%3]),*town.spot(u,top),-.12+.05*i,name=f'Hochhaus {i+1}',haze=.24)
town.put(bd.church(2.1,1,wall='f1e8d6',trim='e9dcc4',roof='8c4a3a',cap='4f5a66',head='needle'),*town.spot(9.35,.4515),.5,name='Kirche Glösa',haze=.18,flood=.4)

kx, kd = town.spot(-8.2,.4745)
town.put(rakete(),kx,kd,name='Kosmonautenzentrum',haze=.08,flood=.4,clear=.9)
town.reserve(kx-.6,kd-2.2,3.4,2.6)


def lage(x, d):
    """What stands where: factories along the river, blocks of 1900, slabs farther out, then farmland."""
    r = town.rng.random()
    if d > 80:
        return 'field' if r < .62 else 'village' if r < .8 else 'copse'
    if x < float(kante(d))+4. or x < -4:
        return 'villas' if r < .6 else 'park'
    if d > 64:
        return 'estate' if r < .42 else 'villas' if r < .7 else 'park' if r < .86 else 'industry'
    if d > 40 and x < 16 and r < .4:
        return 'industry'
    return 'quarter' if r < .74 else 'villas' if r < .84 else 'park' if r < .95 else 'square'


def wald():
    """The Küchwald, from the back of the castle hill to the fields."""
    r, stand = Random(68), {}
    for _ in range(9000):
        d = 21.+57.*r.random()**1.1
        k = town.size(d)
        x = r.uniform(-linse.reach(d)-1.,float(kante(d))+(1.6 if d > 34. else -1.4))
        p = 1.5*k**.6
        zelle = int(x//2),int(d//2)
        if any(hypot(x-a,(d-c)) < p for i in (-1,0,1) for j in (-1,0,1) for a,c in stand.get((zelle[0]+i,zelle[1]+j),())):
            continue
        if not town.plots.fits(x,d,.8,.8) or not plots.fits(x,d,1.4,1.4):
            continue
        stand.setdefault(zelle,[]).append((x,d))
        town.tree(x,d,r.uniform(.62,.92)*k**.6)


wald()
town.fill(lage,walls=('efdcb8','e0bd90','cf9a7c','ece2d2','b9745a','c8b69c','d8d2c4'),roofs=('545d68','616a74','8d4a3a','74504a','a35a45','4d5560'),
          trees=('46633a','567541','38553a','6b8547'),roof=('mansard','gable','gable','hip'),lamps=0,lit=.32,leafy=1.2,slabs=(4,5,6),
          where=lambda x,d: x > float(kante(d))+1.4 or d > 80.,apron=.4)
town.stats()

waldboden = Weg([(0,0),(1,1)],n=0)
nx, nd = 40, 60
def waldgrund(i, j):
    d = 15.4+(101.-15.4)*j/nd
    a, b_ = -linse.reach(d)-2., float(kante(d))+4.6
    x = a+(b_-a)*i/nx
    return xyz(x,d,town.ground(x,d)-.06)
grid_mesh('Plain',nx,nd,waldgrund,'Hang')


group('15  •  Hügelland')
bd.air(day='9fbfe0',evening='b6a4c0')
HORIZONT = .4045
bd.plain('Mittelsachsen',7,near=101.,far=172.,level=town.base(101.)-.05,top=HORIZONT,haze=(.12,.34),paint=60.,shrink=.34,woods=.15,villages=.08,leafy=.8,
         crops=('93a05a','dcc063','bdac55','7f9a4f','e2ca82','a5875a'))
berg = bd.hills('Rochlitzer Berg',[(-34,.35),(-24,.5),(-19,.75),(-16.4,1.2),(-14.6,1.75),(-13.2,1.95),(-11.8,1.72),(-10.,1.15),(-7.5,.62),(-4,.55),(-1.5,.85),(1.,1.2),(3.4,1.32),
                                   (6.,1.1),(9,1.25),(12,1.5),(16,1.35),(20,1.05),(26,1.2),(34,.9)],
                d=210.,foot=HORIZONT-.001,haze=.5,seed=5,detail=.7,canopy=.03,mist=.05,woods=('4c6480','7189a0'))
bd.hills('Zschopautal',[(-34,.55),(-22,.5),(-16,.3),(-9,.22),(-5,.3),(-2,.5),(1,.42),(4,.66),(7,.95),(10.5,.8),(14,.62),(18,.9),(23,1.),(28,.8),(34,.8)],
         d=196.,foot=HORIZONT-.0006,haze=.33,seed=12,detail=.7,canopy=.05,mist=.05,lights=24,woods=('3f5f52','6b8562'))
rücken = bd.hills('Höhen',[(-34,.3),(-22,.36),(-14,.2),(-8,.3),(-3,.16),(0,.34),(3,.2),(7,.42),(10,.5),(13,.3),(16,.2),(20,.45),(27,.3),(34,.3)],
                  d=184.,foot=HORIZONT-.0003,haze=.2,seed=9,detail=.7,canopy=.05,mist=.03,lights=30,woods=('55753f','a6a45c'))
bd.put(bd.tower(.95,.2,wall='b98a7a',head='merlons'),'Rochlitzer Turm',*berg.crest(-13.2),.1,haze=.4,paint=True)
for i,u in enumerate((-2.2,-.9,.5,8.7,9.7,10.9,15.4,16.6)):
    bd.put(bd.turbine(2.4+.25*(i%3),angle=.3+.7*i),f'Windrad {i+1}',*rücken.crest(u),.25,haze=.26,paint=True)


group('16  •  Schloßteich')
sommer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
FX, FD = -1.3, -11.6                      # the fountain


def bogen(b, x, d, z, a, reich, top, n=9, r=.014):
    """One stream of water that rises to top and falls at a distance reich in direction a."""
    p = lambda t: (x+reich*t*cos(a),d+reich*t*sin(a),z+4*top*t*(1-t))
    for j in range(n):
        b.tube(p(j/n),p((j+.96)/n),r*(1.+.5*j/n),'Strahl' if j%3 else 'Gischt',n=4)


def fontäne(b, x, d, h):
    """A jet of 20 m in the middle and ten lower ones around it."""
    tropfen = Random(5)
    for k in range(9):
        bogen(b,x,d,WASSER,tau*k/9,.2+.09*(k%3),h*(.84+.08*(k%3)),14,.02)
    b.vertical(x,d,WASSER,WASSER+.8*h,.05,'Gischt',.02,6)
    for k in range(10):
        a = tau*k/10
        u, v = x+.95*cos(a), d+.95*sin(a)
        for i in (-1,0,1):
            bogen(b,u,v,WASSER,a+pi+.3*i,.34,.3*h*(1-.12*abs(i)),7,.016)
        b.vertical(u,v,WASSER-.1,WASSER+.05,.035,'Eisen',n=5)
    for _ in range(90):
        r, a = 1.25*sqrt(tropfen.random()), tropfen.uniform(0,tau)
        b.vertical(x+r*cos(a),d+r*sin(a),WASSER-.02,WASSER+tropfen.uniform(.02,.07),.045,'Gischt',.01,4)


b = city_parts()
fontäne(b,FX,FD,3.05)
b.draw('Fontäne',0,0,0)


def figur(q, u, v, z, farbe, h=.17):
    """Somebody who sits: a coat and a head."""
    q.vertical(u,v,z,z+h,.05,farbe,.042,6)
    q.vertical(u,v,z+h,z+h+.085,.036,'c1845a',.03,6)
    q.vertical(u,v,z+h+.06,z+h+.1,.04,'49342a',.02,6)


def kahn(b, x, d, a, farbe, leute=2, k=1.):
    """A rowing boat."""
    q = Riss(b,x,d,WASSER,a,k)
    rumpf = [(.44,0),(.26,.14),(-.2,.165),(-.42,.1),(-.42,-.1),(-.2,-.165),(.26,-.14)]
    rings(q,[[(u*e,v*e,z) for u,v in rumpf] for e,z in ((.72,-.03),(1.,.1),(.86,.1),(.74,.035))],farbe)
    for u in (-.2,.08):
        q.block(u,0,.085,.07,.26,.018,'Holz')
    for i in range(leute):
        figur(q,(-.2,.08)[i],0,.09,sommer[(i*3+int(7*abs(x)))%len(sommer)])
    if leute:
        for s in (-1,1):
            q.tube((.06,s*.1,.14),(-.02,s*.52,.0),.01,'Holz',n=4)


def tretboot(b, x, d, a, farbe):
    """A pedal boat: two floats, a bench and an awning."""
    q = Riss(b,x,d,WASSER,a)
    for s in (-1,1):
        rings(q,[[(u*e,s*.15+v*e,z) for u,v in ((.42,0),(.3,.075),(-.36,.075),(-.36,-.075),(.3,-.075))] for e,z in ((.85,-.03),(1.,.08),(.95,.11))],farbe)
    q.block(-.02,0,.13,.5,.36,.03,'Lack weiß')
    q.block(-.2,0,.21,.05,.34,.15,farbe)
    for s in (-1,1):
        figur(q,-.12,s*.09,.15,sommer[(int(9*abs(d))+s)%len(sommer)])
        q.vertical(-.24,s*.16,.12,.47,.009,'Lack weiß',n=4)
        q.vertical(.16,s*.16,.12,.47,.009,'Lack weiß',n=4)
    q.block(-.04,0,.48,.5,.4,.02,farbe)


def schwan(b, x, d, a, k=1.):
    q = Riss(b,x,d,WASSER,a,k)
    rings(q,[[(o+l*cos(tau*j/8),w*sin(tau*j/8),z) for j in range(8)] for o,l,w,z in ((0,.1,.05,-.01),(0,.13,.07,.04),(-.02,.1,.05,.085),(-.05,.03,.02,.11))],'Gischt')
    q.tube((.1,0,.05),(.12,0,.17),.016,'Gischt',.012,5)
    q.tube((.11,0,.17),(.165,0,.155),.017,'Gischt',.006,5)


GX_, GD_ = 3.7, -38.7                     # the gondola station on the south bank
b = city_parts()
for x,d,a,farbe,n in ((-7.4,-16.8,.5,'b5533f',2),(-10.6,-24.2,2.2,'3f6f62',2),(1.2,-17.6,-.3,'e6dcc4',2),(-3.4,-26.8,.2,'3d5f86',2),(9.9,-15.4,2.5,'b5533f',2),
                      (-6.8,-32.6,-.6,'e6dcc4',2),(.6,-31.2,2.8,'b5533f',1)):
    kahn(b,x,d,a,farbe,n)
for x,d,a,farbe in ((-12.4,-15.4,.9,'e2b23f'),(-1.6,-21.4,3.4,'d2553f'),(6.2,-31.6,.4,'4b86b4'),(-8.4,-28.6,-.2,'5e9a5c'),(5.8,-14.6,.2,'e2b23f')):
    tretboot(b,x,d,a,farbe)
for i in range(4):                        # moored on both sides of the landing stage
    kahn(b,GX_-1.75-.5*i,-36.75-.05*i,pi/2+.06*(i%3-1),('b5533f','3f6f62','e6dcc4','3d5f86')[i],0)
    tretboot(b,GX_+1.55+.52*i,-35.95+.34*i,pi/2+.05*(i%3-1),('e2b23f','4b86b4','d2553f','5e9a5c')[i]) if i < 3 else None
b.draw('Boote',0,0,0)
b = city_parts()
for i in range(12):
    a = würfel.uniform(0,tau)
    x, d = (-9.2+.5*(i%4)+würfel.uniform(-.2,.2),-20.4-.55*(i//4)) if i < 5 else (würfel.uniform(-11.,9.),würfel.uniform(-34.,-9.))
    if feld(U,x,d) < -.6 and hypot(x-FX,d-FD) > 1.8:
        schwan(b,x,d,a,1. if i < 6 else .6)
b.draw('Schwäne',0,0,0)


def gondelstation(b):
    """A white boarded pavilion with a tiled hip, open towards the water, and a landing stage on piles."""
    q = Riss(b,GX_,GD_,0.,.06)
    q.block(0,-.7,.03,3.4,1.5,.1,'Holz')
    q.block(0,-.75,.45,2.9,1.05,.8,'Lack weiß')
    for i in range(17):
        q.block(-1.42+.1775*i,-1.285,.45,.02,.02,.78,'c9d2cc')
    for u in (-.95,0.,.95):
        fenster(Riss(q,u,-1.28,0),0,0,.3,.42,.36,'5e8a78','honey')
    q.block(0,-.75,.88,3.02,1.17,.06,'5e8a78')
    walmdach(Riss(q,0,-.75,0),2.9,1.05,.9,.55,'Biber braun',over=.2)
    q.vertical(0,-.75,1.4,2.05,.014,'Lack weiß',.01,5)
    q.face([(0,-.75,2.02),(.42,-.74,1.98),(.42,-.74,1.74),(0,-.75,1.78)],'3d6fa3')
    for u in (-1.3,1.3):
        q.vertical(u,.05,0.,.86,.03,'5e8a78',n=6)
    q.block(0,1.35,.0,.8,2.7,.05,'Holz')
    q.block(0,2.55,.002,4.2,.5,.05,'Holz')
    for u in (-2.,-1.,1.,2.):
        q.vertical(u,2.75,-1.,.14,.035,'Holz',n=6)
    for v in (.5,1.4):
        for u in (-.42,.42):
            q.vertical(u,v,-1.,.3,.03,'Holz',n=6)


b = city_parts()
gondelstation(b)
b.draw('Gondelstation',0,0,0)
plots.reserve(GX_,GD_-.6,3.8,2.,fixed=True)


def pavillon(b):
    """The music pavilion on the island."""
    q = Riss(b,IX-1.1,ID+.4,0.,.2)
    lathe(q,0,0,[(-.1,.95),(.16,.95)],'Platten',12)
    for k in range(8):
        a = k*pi/4+pi/8
        q.vertical(.78*cos(a),.78*sin(a),.16,1.,.03,'Lack weiß',n=6)
    lathe(q,0,0,[(1.,.98),(1.07,.98),(1.2,.72),(1.62,.05)],'Kupfer',16,pi/16)
    q.vertical(0,0,1.6,1.86,.012,'Gold',.005,5)


b = city_parts()
pavillon(b)
steg = Riss(b,10.3,-21.8,0.,.16)          # the bridge from the island to the east bank
for k in range(14):
    a, c = k/14, (k+1)/14
    u, v, z, h = -.35+3.*a, -.35+3.*c, .5*sin(pi*a), .5*sin(pi*c)
    steg.face([(u,-.3,z+.06),(v,-.3,h+.06),(v,.3,h+.06),(u,.3,z+.06)],'Holz')
    for s in (-.3,.3):
        side = [(u,s,z-.05),(v,s,h-.05),(v,s,h+.06),(u,s,z+.06)]
        steg.face(side if s < 0 else side[::-1],'Lack weiß')
        steg.tube((u,s,z+.32),(v,s,h+.32),.014,'Lack weiß',n=4)
        steg.vertical(u,s,z+.05,z+.32,.012,'Lack weiß',n=4)
b.draw('Insel',0,0,0)
plots.reserve(IX-1.1,ID+.4,2.2,2.2,fixed=True)


group('17  •  Promenade')
wege, stein, beete = city_parts(), city_parts(), city_parts()
RX, RD = -3.6, -42.9                      # the flower round among Schilling's Four Times of Day
SÜDWEG = Weg([(-22.,-37.),(-15.,-39.7),(-9.,-41.2),(-4.,-41.),(2.,-40.9),(8.,-39.9),(13.6,-36.4),(15.2,-34.)])


def ring(b, x, d, r0, r1, m, lift, n=40):
    p = lambda r,i: (x+r*cos(tau*i/n),d+r*sin(tau*i/n),boden(x+r*cos(tau*i/n),d+r*sin(tau*i/n))+lift)
    for i in range(n):
        b.face([p(r0,i),p(r1,i),p(r1,i+1),p(r0,i+1)] if r0 else [(x,d,boden(x,d)+lift),p(r1,i),p(r1,i+1)],m)


ring(wege,RX,RD,2.3,3.1,'Kies',.032)
band(wege,Weg([(RX+2.9,RD-.9),(5.,-45.4),(12.,-48.),(20.,-51.)]),-.42,.42,'Kies',.034)
band(wege,Weg([(RX-2.9,RD-.9),(-11.,-47.),(-18.,-48.5),(-26.,-49.)]),-.42,.42,'Kies',.034)
band(wege,Weg([(RX,RD-2.9),(RX-.2,-49.),(RX-.4,-56.)]),-.45,.45,'Kies',.034)
wege.draw('Gravel',0,0,0)
for r0,r1,farben in ((0.,.42,('e9d7a0','f0e6c8')),(.55,1.,('c8453b','d8604a')),(1.12,1.5,('e7b13e','f0c95c')),(1.62,2.02,('8d5fa0','b98ac6'))):
    n = max(8,round(tau*r1/.13))
    for i in range(n):
        for j in range(max(1,round((r1-r0)/.13))):
            a, r = tau*(i+.5*(j%2))/n, r0+(j+.5)*.13
            if r > .05:
                lathe(beete,RX+r*cos(a),RD+r*sin(a),[(.0,.045),(.07,.07),(.12,.02)],farben[(i+j)%2] if (i*7+j)%5 else 'Hang',5,a)
ring(stein,RX,RD,2.06,2.16,'Tuff hell',.07,48)
beete.draw('Blumenrondell',0,0,0)


def tageszeit(b, x, d, a, k):
    """One of the four sandstone groups: a seated figure with two children on a tall plinth."""
    q = Riss(b,x,d,0.,a)
    frieze(q,0,0,[(-.05,.66,.5),(.1,.66,.5),(.12,.52,.38),(.52,.5,.36),(.54,.6,.46),(.6,.6,.46)],'Sandstein')
    lean = (-.06,.05,.0,-.03)[k]
    lathe(q,0,.02,[(.6,.2),(.74,.17),(.84,.1)],'Sandstein',7)
    lathe(q,lean,.02,[(.8,.1),(.96,.12),(1.06,.05)],'Sandstein',7)
    lathe(q,lean*1.3,0,[(1.05,.045),(1.12,.062),(1.19,.02)],'Sandstein',7)
    q.tube((lean+.1,0,1.02),((.2,.26,.16,.22)[k],-.06,(1.2,.9,1.1,.82)[k]),.03,'Sandstein',.02,5)
    for s in (-1,1):
        lathe(q,s*.21,-.03,[(.6,.075),(.74,.065),(.8,.03)],'Sandstein',6)
        lathe(q,s*.21,-.03,[(.79,.03),(.84,.045),(.885,.012)],'Sandstein',6)


for k in range(4):
    a = pi/4+k*pi/2
    x, d = RX+3.75*cos(a), RD+3.75*sin(a)
    tageszeit(stein,x,d,(-.35,.35,.2,-.2)[k],k)
    plots.reserve(x,d,.9,.8,fixed=True)
plots.reserve(RX,RD,6.4,6.4,fixed=True)


def bank(b, x, d, a):
    q = Riss(b,x,d,boden(x,d)+.02,a)
    q.block(0,0,.075,.36,.1,.018,'Holz')
    q.block(0,.055,.135,.36,.016,.075,'Holz')
    for s in (-1,1):
        q.block(.14*s,.01,.035,.02,.09,.07,'Eisen')


laternen = []
for i,s in enumerate(np.arange(.8,UFERWEG.lang,1.55)):
    x, d, a = UFERWEG.at(float(s),1.42)
    if i%3 == 1:
        laternen.append((x,d))
    elif abs(x-GX_) > 2.2 or d > -30:
        bank(stein,x,d,a+pi if d > -30 else a+pi)
stein.draw('Denkmäler und Bänke',0,0,0)


def laterne(b, x, d, h=.95):
    z = boden(x,d)
    b.vertical(x,d,z-.05,z+.14,.035,'Eisen',.02,6)
    b.vertical(x,d,z+.1,z+.86*h,.013,'Eisen',.01,5)
    lathe(b,x,d,[(z+.84*h,.02),(z+.88*h,.05),(z+.96*h,.055),(z+h,.02)],'Leuchte',6)
    lathe(b,x,d,[(z+.985*h,.065),(z+1.03*h,.01)],'Eisen',6)


LACK = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce','7f8e9c','d9b23c')


def auto(b, x, d, a, farbe=None, k=.74):
    """A small car: two lofted shells, lamps and dark wheels."""
    q, farbe = Riss(b,x,d,boden(x,d)+.035,a,k), farbe or würfel.choice(LACK)
    for rows,m in (([(0,.49,.195,.05),(0,.5,.2,.13),(-.01,.47,.19,.19)],farbe),([(-.05,.34,.175,.19),(-.07,.23,.145,.31)],'cool')):
        rings(q,[[(o+u*l,v*w,t) for u,v in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,t in rows],m)
    q.block(-.07,0,.318,.46,.28,.016,farbe)
    for s in (-1,1):
        for v in (-.13,.13):
            q.block(.495*s,v,.125,.02,.07,.045,'opal' if s > 0 else 'b43020')
        for u in (-.31,.31):
            q.block(u,.185*s,.06,.17,.05,.12,'iron')


licht, autos = city_parts(), city_parts()
for s in np.arange(3.,STRASSE.lang-1.,3.1):
    x, d, _ = STRASSE.at(float(s),1.) if int(s)%2 else STRASSE.at(float(s),-1.)
    laternen.append((x,d))
for s,o,u in [(s,o,u) for o,u in ((.36,1),(-.36,0)) for s in np.arange(4.+1.7*u,STRASSE.lang,3.4)]:
    s += würfel.uniform(-1.,1.)
    x, d, a = STRASSE.at(s,o)
    if s < STRASSE.lang-.6:
        auto(autos,x,d,a+(pi if o > 0 else 0.))
for i,(x,d) in enumerate(laternen):
    laterne(licht,x,d)
    if abs(x) < linse.reach(d)-3. and (i%2 == 0 or i < 30):
        lamp(f'Laterne {i}',xyz(x,d,boden(x,d)+1.1),26,.12,'ffc07a').visible_glossy = False
licht.draw('Laternen',0,0,0)
autos.draw('Autos',0,0,0)


leute = Random(4)
gruppen = []
for _ in range(58):
    x, d, _ = UFERWEG.at(leute.uniform(0,UFERWEG.lang),leute.uniform(.65,1.15))
    gruppen.append((x,d,0.,leute.choice((1,2,2,3))))
for _ in range(9):
    a = leute.uniform(0,tau)
    gruppen.append((RX+2.7*cos(a),RD+2.7*sin(a),0.,leute.choice((1,2,2))))
for x,d in ((GX_-.6,GD_+.6),(GX_+.5,GD_+1.6),(GX_-1.6,GD_+1.9),(-5.,-3.6),(-5.1,-2.4),(-5.3,-.9),(-4.2,.4),(-1.8,.9),(-.4,.6),(-6.9,1.9),(5.4,-5.2),(8.8,-6.2),(9.6,-6.),(6.7,-6.),(8.4,1.),(11.6,.4)):
    gruppen.append((x,d,0.,leute.choice((1,2,2,3))))
def stand(x, d, z):
    e = (d-(-1.6-3.36))/3.41
    return H*min(1.,max(0.,e))+.05 if abs(x+5.) < .5 and -5.1 < d < -1.5 else .03 if d < -35.2 and feld(U,x,d) < .1 else boden(x,d)+.03
strollers('Spaziergänger',11,gruppen,sommer,.31,ground=stand)


def milchhäuschen(b, x, d, a):
    """The café on the west bank: a small white house with a striped awning, and tables under parasols."""
    q = Riss(b,x,d,boden(x,d),a)
    q.block(0,0,.4,1.9,1.15,1.,'Lack weiß')
    q.block(0,0,.02,1.98,1.23,.14,'Sockelstein')
    walmdach(q,1.9,1.15,.9,.6,'Biberschwanz',over=.14)
    f = Riss(q,0,-.575)
    for u in (-.55,0.,.55):
        flach(f,u-.2,u+.2,.1,.66,-.012,'5f88a8')
        flach(f,u-.16,u+.16,.14,.62,-.021,'honey')
    for i in range(10):
        u = -.9+.18*i
        f.face([(u,-.02,.8),(u,-.5,.62),(u+.18,-.5,.62),(u+.18,-.02,.8)],'Lack weiß' if i%2 else '5f88a8')
        f.face([(u+.18,-.02,.795),(u+.18,-.5,.615),(u,-.5,.615),(u,-.02,.795)],'Lack weiß')
    q.block(.5,.1,1.4,.16,.18,.34,'Ziegel')


b = city_parts()
milchhäuschen(b,-16.4,-30.6,1.25)
for x,d in ((-15.1,-31.7),(-14.8,-30.7),(-15.,-29.6),(-14.3,-32.4),(-14.4,-28.8)):
    schirm(b,x,d,('e9e0cc','c65a48')[int(10*abs(d))%2])
b.draw('Milchhäuschen',0,0,0)
plots.reserve(-15.4,-30.6,3.6,4.6,fixed=True)

b, teichrand = city_parts(), Random(21)
for mx_,md_,r,n in ((-13.6,-19.4,1.3,46),(-13.4,-12.4,1.1,34),(3.6,-24.8,.9,26),(9.8,-31.4,1.2,38),(9.4,-19.2,.8,20)):
    for _ in range(n):
        a, q = teichrand.uniform(0,tau), r*sqrt(teichrand.random())
        x, d = mx_+q*cos(a), md_+.7*q*sin(a)
        if feld(U,x,d) < -.35:
            k, t = teichrand.uniform(.07,.12), teichrand.uniform(0,tau)
            b.face([(x,d,WASSER+.024)]+[(x+k*cos(t+.35+i*.93),d+k*sin(t+.35+i*.93),WASSER+.022) for i in range(7)],'5d8a4a' if teichrand.random() < .7 else '78a058')
            if teichrand.random() < .3:
                lathe(b,x,d,[(WASSER+.02,.02),(WASSER+.055,.045),(WASSER+.07,.01)],'f0b9c6' if teichrand.random() < .5 else 'f7f1ea',5)
b.draw('Seerosen',0,0,0)

S_ = lambda u,v,w: Riss(None,KX,KD,H,KT).point(u,v,w)
for i,(p,z_,watt) in enumerate((((-6.6,-2.6,.3),(-4.2,-.6,4.4),130),((-3.1,-5.2,.3),(-3.4,-1.2,4.8),105),((-.6,-4.4,.3),(-.6,-1.6,2.2),42),((5.4,-4.4,.4),(5.4,-1.,2.2),40))):
    lamp(f'Strahler {i}',xyz(*S_(*p)),watt,.3,'ffd9a0',xyz(*S_(*z_))).visible_glossy = False


group('18  •  Bäume')
rinde = city_parts()
hand = Random(77)
surface('Rinde','6d5a49',.9,texture=('45372b',(5.,5.,3.),.02))
surface('Platanenrinde','b3a68c',.85,texture=('7f7560',(3.,3.,3.),.015))
surface('Birkenrinde','e6e1d6',.8,texture=('8d877c',(3.,3.,9.),.01))
kronen = Batch([foliage('Laub '+t,t) for t in ('2f4a2a','4c6c30','6f8f3c','97ac4c','bcc460','557a40','3b5a4a','87a07a','54282f','854048','243f30','3c5f43')])
LAUB = ((0,1,2),(0,1,2),(1,2,3),(0,5,2),(1,2,3),(1,5,3))
BUCHE, WEIDE, PLATANE, FICHTE, BIRKE = ((8,8,9),), (6,2,7), ((1,2,3),(5,2,3)), (10,10,11), ((2,3,4),(5,3,4))


def laub(x, d, z, h, r, unten, n, ton, lappen=5, hang=0.):
    """A crown of overlapping lobes, from the share unten of its height upwards. Small leaves lie like scales on
    every lobe, and a dark core closes the gaps between them."""
    dark, mid, light = ton
    mitte, hoch, first = h*(1+unten)/2, h*(1-unten)/2, hand.uniform(0,tau)
    teile = [(0.,0.,-.06,.8),(hand.uniform(-.12,.12),hand.uniform(-.12,.12),.44,.56)]
    teile += [(.5*cos(first+j*tau/lappen),.5*sin(first+j*tau/lappen),hand.uniform(-.38,.2),hand.uniform(.46,.62)) for j in range(lappen)]
    summe, groß = sum(q*q for *_,q in teile), (300/n)**.42
    for a,b,c,q in teile:
        m, turn = max(6,round(n*q*q/summe)), hand.uniform(0,tau)
        for j in range(m):
            s = 1-1.74*(j+.5)/m
            e, t = sqrt(1-s*s), turn+2.39996*j
            o, quer = Vector((e*cos(t),e*sin(t),s)), Vector((-sin(t),cos(t),0.))
            f = q*hand.uniform(.9,1.09)
            p = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,z+mitte+(c+o.z*f)*hoch))
            lang = (quer.lerp(o.cross(quer),hand.random())+o*hand.uniform(-.32,.32)).normalized()
            if hang:
                lang = (lang-Vector((0,0,hang))).normalized()
            breit = (o.cross(lang)+o*hand.uniform(-.28,.28)).normalized()
            l = r*hand.uniform(.11,.175)*groß
            ton_ = dark if s < -.15 and hand.random() < .6 else hand.choice((mid,mid,light,light,dark) if s > .1 else (mid,mid,dark,light))
            kronen.face([xyz(*(p+w)) for w in (-l*lang,-.62*l*breit,l*lang,.62*l*breit)],ton_)
    kern = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+mitte+hoch*c) for j in range(6)] for c,q in ((-.8,.42),(-.1,.8),(.62,.52))]
    for low,high in zip(kern,kern[1:]):
        for j in range(6):
            kronen.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],dark)
    kronen.face(kern[2],dark)


def fein(d):
    """Leaves of a crown at this depth."""
    return 430 if d < -36 else 300 if d < -16 else 200 if d < 2 else 140


def baum(x, d, h, ton=None, weit=.31, unten=.2, stamm='Rinde'):
    """A lime, a maple or a chestnut."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    rinde.tube((x,d,z-.15),(x+hand.uniform(-.03,.03)*h,d,z+.5*h),.034*h,stamm,.018*h,n=5)
    laub(x,d,z,h,weit*h*hand.uniform(.92,1.1),unten,fein(d),ton or hand.choice(LAUB))
    span.finish()


def fichte(x, d, h):
    """A spruce: skirts of dark sprays on a straight stem."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    rinde.vertical(x,d,z-.1,z+.4*h,.022*h,'Rinde',.015*h,4)
    dark, _, light = FICHTE
    for k in range(6):
        t = k/6
        r, hoch, n = .24*h*(1-t)**.9+.02*h, z+h*(.12+.8*t), 8 if k < 4 else 6
        turn = hand.uniform(0,tau)
        for i in range(n):
            a = turn+i*tau/n
            tip = xyz(x+r*cos(a)*hand.uniform(.85,1.15),d+r*sin(a)*hand.uniform(.85,1.15),hoch-.03*h)
            top = xyz(x,d,hoch+.22*h*(1-.4*t))
            v = xyz(-sin(a),cos(a),0)*r*.42
            kronen.face([tip,(tip+top)*.5+v,top],dark if i%3 else light)
            kronen.face([tip,top,(tip+top)*.5-v],dark)
    span.finish()


def platane(x, d, h):
    """A plane: a pale stem that forks low under a wide crown of separate masses."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    ton = hand.choice(PLATANE)
    rinde.tube((x,d,z-.15),(x,d,z+.36*h),.045*h,'Platanenrinde',.036*h,n=7)
    turn = hand.uniform(0,tau)
    for i in range(5):
        a, aus = turn+i*tau/5+hand.uniform(-.2,.2), hand.uniform(.2,.27)*h
        u, v = x+aus*cos(a), d+aus*sin(a)
        rinde.tube((x,d,z+.3*h),(u,v,z+.62*h),.022*h,'Platanenrinde',.01*h,n=5)
        laub(u,v,z+hand.uniform(.3,.42)*h,.44*h,.2*h,0.,150,ton,4,.15)
    laub(x,d,z+.52*h,.5*h,.23*h,0.,190,ton,4)
    span.finish()


def birke(x, d, h):
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    neig = hand.uniform(-.05,.05)*h
    rinde.tube((x,d,z-.15),(x+neig,d,z+.8*h),.02*h,'Birkenrinde',.006*h,n=5)
    laub(x+.6*neig,d,z,h,.19*h,.22,round(.62*fein(d)),hand.choice(BIRKE),4,.5)
    span.finish()


def weide(x, d, h):
    """A willow that hangs over the water."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    dark, mid, light = WEIDE
    rinde.tube((x,d,z-.15),(x+.03*h,d,z+.6*h),.05*h,'Rinde',.025*h,n=6)
    laub(x,d,z+.42*h,.58*h,.42*h,0.,230,WEIDE,6,.7)
    for i in range(170):
        a, r = i*2.399+hand.uniform(-.2,.2), h*hand.uniform(.3,.46)
        top = xyz(x+.86*r*cos(a),d+.86*r*sin(a),z+h*hand.uniform(.5,.78))
        end = xyz(x+1.06*r*cos(a),d+1.06*r*sin(a),z+h*hand.uniform(.05,.34))
        v, m = xyz(-sin(a),cos(a),0)*h*hand.uniform(.012,.026), top.lerp(end,.35)+xyz(cos(a),sin(a),0)*.04*h
        t = hand.choice((mid,mid,mid,light,dark))
        kronen.face([top,m-v,end,m+v],t)
    span.finish()


def busch(x, d, r, ton=None):
    z = boden(x,d)
    span = TreeSpan(x,d,z,kronen,rinde)
    laub(x,d,z-.1*r,1.5*r,r,0.,44,ton or hand.choice(LAUB),3)
    span.finish()


STRASSEN = ((STRASSE,.75),(GASSE,.5))


def frei(x, d, r):
    """Room for a crown beside the water, the walks, the streets and the houses."""
    if d < 15.5:
        u = feld(U,x,d)
        if u < 1.3+.35*r and not (hypot((x-IX)/4.3,(d-ID)/3.1) < 1.2 and u > .3+.3*r):
            return False
    return abs(x) < linse.reach(d)+1. and all(w.nah(x,d) > b+.5*r for w,b in STRASSEN) and plots.fits(x,d,1.3*r,1.3*r)


def hain(count, x0, x1, d0, d1, h, weit, ok=lambda x,d: True, art=baum, fest=True, **mehr):
    """A loose stand of trees."""
    found = []
    for _ in range(count*30):
        x, d = hand.uniform(x0,x1), hand.uniform(d0,d1)
        if len(found) < count and ok(x,d) and frei(x,d,.3*h) and all(hypot(x-a,d-c) > weit for a,c in found):
            found.append((x,d))
    for x,d in found:
        art(x,d,h*hand.uniform(.78,1.18),**mehr)
        if fest:
            plots.reserve(x,d,.3*h,.3*h,fixed=True)


# The south bank, close to the viewer.
for x,d,h in ((-15.8,-41.2,3.3),(-12.2,-43.8,3.4),(-8.4,-46.4,3.1),(9.4,-45.,3.2),(12.6,-41.6,3.4),(-18.8,-38.8,3.1),(13.6,-46.6,3.2),(3.4,-48.6,2.6)):
    platane(x,d,h)
    plots.reserve(x,d,1.,1.,fixed=True)
for x,d,h in ((-17.1,-23.4,2.7),(-16.8,-12.4,2.5),(9.3,-24.1,2.1),(3.3,-21.2,1.9),(-14.,-35.,2.6)):
    weide(x,d,h)
    plots.reserve(x,d,1.2,1.2,fixed=True)
insel = lambda x,d: hypot((x-IX)/4.3,(d-ID)/3.1) < .86
hain(11,IX-4,IX+4,ID-3,ID+3,2.1,1.15,insel)
hain(9,-24.,-16.2,-38.,-7.,2.3,4.,ton=(8,8,9))
hain(14,-24.,-16.2,-40.,-7.,2.2,2.2,art=birke)
hain(96,-28.,-16.2,-50.,-6.2,2.3,1.3)
hang = lambda x,d: -.2 < abstand(BERG,np.array([x]),np.array([d]))[0][0] < 4.
hain(40,-15.,4.4,-5.2,-1.5,1.3,.85,lambda x,d: hang(x,d) and .3 < boden(x,d) < 1.6)
hain(80,-26.,-8.2,-3.2,12.,1.9,1.15,lambda x,d: boden(x,d) > 1.)
hain(26,-24.,-9.6,-7.,-1.6,1.7,1.2,lambda x,d: boden(x,d) > .25)
hain(6,-7.8,-6.,-1.2,3.,2.,1.2)
hain(12,-6.,5.8,9.4,14.,1.5,1.2)
hain(16,4.4,12.2,-7.,12.,1.2,1.)
hain(60,13.,29.,-50.,14.,1.6,1.3)
hain(110,-28.,-4.,11.,22.5,2.1,.95,fest=False)
hain(36,-28.,-5.,12.,22.5,2.6,1.5,art=fichte,fest=False)
for s in np.arange(1.5,STRASSE.lang-2.,1.9):
    for o in (1.08,-1.12):
        x, d, _ = STRASSE.at(float(s),o)
        if feld(U,x,d) > 1.5 and abs(x) < linse.reach(d) and plots.fits(x,d,.25,.25):
            baum(x,d,1.45*hand.uniform(.88,1.12),None,.27,.3)
for _ in range(420):
    x, d = hand.uniform(-16.,5.6), hand.uniform(-5.4,-1.4)
    if hang(x,d) and .15 < boden(x,d) < H-.2 and plots.fits(x,d,.2,.2):
        busch(x,d,hand.uniform(.16,.3))
def schilf(x, d, r, n):
    """A stand of reeds in the shallows."""
    span = TreeSpan(x,d,WASSER,kronen,rinde)
    for _ in range(n):
        a, q = hand.uniform(0,tau), r*sqrt(hand.random())
        u, v = x+q*cos(a), d+.6*q*sin(a)
        if feld(U,u,v) < -.06:
            p, h = xyz(u,v,WASSER-.03), hand.uniform(.26,.5)
            neig, breit = xyz(hand.uniform(-.1,.1),hand.uniform(-.08,.08),0), xyz(hand.uniform(.012,.02),hand.uniform(-.01,.01),0)
            kronen.face([p-breit,p+breit,p+neig*.4+up*h*.6+breit*.7,p+neig+up*h],hand.choice((2,3,5,7)))
    span.finish()


for x,d,r in ((-14.6,-20.6,.8),(-14.2,-18.4,.7),(-13.7,-15.,.6),(-13.8,-11.,.8),(-11.8,-8.2,.7),(2.3,-23.4,.6),(3.2,-25.2,.7),(10.4,-31.8,.7),(11.,-29.,.6),(10.1,-21.2,.5),(11.7,-13.4,.6),(-11.2,-33.2,.7)):
    schilf(x,d,r,64)
rinde.draw('Rinde',0,0,0)
kronen.flush('Crown clusters')['breeze'] = .34
