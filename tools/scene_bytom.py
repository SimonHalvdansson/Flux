"""Bytom. The Szombierki power station of 1920, a castle of red brick, looking north-east (45 degrees) over the golf course on the land of the old mine.

The evening sun stands on the left. Bearings from here: shaft tower Krystyna 30 degrees, lake of Świerklaniec 33, basilica of Piekary 42, power station 45, centre of
Bytom 63. The frame shows some sixty degrees. Krystyna has moved in by about four so that the phone shows it too, the rest keeps its place and its order. Everything is
drawn from memory, nothing here has been checked against a map or a photograph.

The clock tower is 54 m high and drawn at 1 : 7, its dials larger than that. The chimneys of 120 m are shortened to 1 : 14, so that they end below the time card of the app.
They stand in a row behind the right half of the boiler house. Free inventions: the plan of the course with its pond, bridge and clubhouse, the embankment with its
narrow-gauge train, the miners' houses in the corners, the football pitch and the yard of the station with its bunker, conveyor and gantry.
"""
from math import atan2, ceil, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 14.8, 190., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from city_plots import Plots
from civic import lathe, rings, saloon
from hillside import Batch, TreeSpan, color, foliage, key, moments

los, lens = Random(1920), bd.Lens()
MGŁA = (13.,0.,104.,.5)                   # no haze up to the station, then more with the distance
BLISKO, DALEKO, LINIA = 14., 104., .447  # the ground falls away from BLISKO on and ends at LINIA in the frame

for name,tone,shade in (
        ('Kamień','a59a8b','7a7065'), ('Kamień jasny','d9ccb4','b0a08a'), ('Beton','b9b3a8','8f897f'), ('Papa','625e66','484549'), ('Drewno','a47d53','735338'),
        ('Drewno stare','806b57','5a4a3b'), ('Kora','6b594a','45382c'), ('Podkład','57483e','3b302a'), ('Węgiel','2b2b31','18181d'), ('Rdza','86503a','5e3626'), ('Rura','a3aaa8','7b8280')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
for name,tone,shade in (('Cegła','a94a35','78301f'), ('Cegła ciemna','83392c','592620'), ('Cegła jasna','cf8d63','a7653f'), ('Cegła komina','a5553d','753627'), ('Familok','8a3c2f','5f2822'), ('Familok ruda','9c4733','6d2f24')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,3.),.014)))
city_bond(surface('Łupek','5b6374',.7,texture=('3f4555',(2.,2.2,3.),.012)),course=.1)
for name,tone,shade in (('Dachówka','a4503a','713426'), ('Dachówka ciemna','74453b','4e2e28'), ('Dachówka stara','8f5b47','654031')):
    city_pantiles(name,tone,shade,rib=.13,course=.09)
for name,tone,rough,metal in (
        ('Żelazo','2e3337',.5,.35), ('Stal','8b9297',.4,.45), ('Guma','25262a',.8,0.), ('Biel','f6f2e6',.55,0.), ('Złoto','f0bf58',.3,.7), ('Mosiądz','d9a441',.32,.6), ('Szyba','36444f',.2,.4),
        ('Mrok','332c2b',.9,0.), ('Karmin','c23327',.5,0.), ('Zieleń','2f7d50',.5,0.), ('Krem','f0e2bd',.5,0.), ('Granat','31557d',.5,0.), ('Żółć','eab53c',.5,0.), ('Czerń','26282c',.45,.3),
        ('Suwnica','4d6d62',.5,.25), ('Lokomotywa','27503d',.4,.2), ('Wagon','3f7a4c',.45,.05), ('Blacha','55606a',.45,.35)):
    surface(name,tone,rough,metal)
surface('Patyna','6fae96',.5,.2,('4b8573',(3.1,3.3,1.4),.012))


def żar(name, tone, off=None, **moc):
    """A surface that shines by itself, with a strength for each time of day. off is its colour without the light."""
    mat = surface(name,tone,.6 if off is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if off:
        bs.inputs['Base Color'].default_value = color(off)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',moc[m],f)


żar('Okno ciepłe','ffa94c','4a4340',day=.02,evening=.3,dusk=1.15,night=1.2,dawn=.55)
żar('Okno hali','ffa23f','5d5248',day=.05,evening=.92,dusk=1.6,night=1.65,dawn=.95)
żar('Tarcza','ffe9bf','f3ead2',day=.12,evening=.55,dusk=1.5,night=1.7,dawn=.8)
żar('Lampa','ffe0a0','f4efe2',day=0.,evening=1.6,dusk=3.6,night=5.,dawn=1.4)
szyby = ('Szyba','Szyba','Okno ciepłe','Szyba','cool','Okno ciepłe','smoke','Szyba')


def gładko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- Small tools for walls, roofs and lines ------------------------------------------------------------------------------------

class Układ(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Układ) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Ściana:
    """One side of a block of w x l metres: u along it, y out of it. Side 0 looks at the viewer, 1 to the right, 2 back, 3 left."""
    def __init__(self, q, bok, w, l, o=(0.,0.)):
        self.q, self.o, self.len = q, o, l if bok%2 else w
        self.a, self.b = ((1,0),(0,1),(-1,0),(0,-1))[bok]
        self.far = (w if bok%2 else l)/2

    def at(self, u, y, z):
        y += self.far
        return self.o[0]+self.a*u+self.b*y, self.o[1]+self.b*u-self.a*y, z

    def block(self, u, y, z, w, t, h, m):
        """A block whose back lies in the wall and whose face stands y+t in front of it."""
        self.q.block(*self.at(u,y+t/2,z),*((t,w) if self.b else (w,t)),h,m)

    def tube(self, a, b, r, m, n=5):
        self.q.tube(self.at(*a),self.at(*b),r,m,n=n)

    def tafla(self, obrys, y, m):
        self.q.face([self.at(u,y,z) for u,z in obrys],m)

    def pole(self, u0, u1, z0, z1, y, m):
        self.tafla([(u0,z0),(u1,z0),(u1,z1),(u0,z1)],y,m)

    def płyta(self, obrys, y, t, m, tył=False):
        """An outline with an edge, from y to y+t in front of the wall."""
        n = len(obrys)
        self.q.add([self.at(u,h,z) for h in (y+t,y) for u,z in obrys],[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]+[tuple(range(2*n-1,n-1,-1))]*tył,m)

    def skos(self, u, z, w, y0, y1, h, m):
        """The sloping stone on the step of a buttress: y1 deep below, y0 above."""
        a = w/2
        self.q.add([self.at(*p) for p in ((-a+u,y1,z),(a+u,y1,z),(a+u,y0,z+h),(-a+u,y0,z+h),(-a+u,-.02,z),(a+u,-.02,z),(a+u,-.02,z+h),(-a+u,-.02,z+h))],[(0,1,2,3),(1,5,6,2),(4,0,3,7),(3,2,6,7)],m)


def łuk(u, z, w, h, n=5):
    """The outline of a round-headed opening whose sill is at z."""
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(i*pi/n),z+h-r+r*sin(i*pi/n)) for i in range(n+1)]


def odcinek(u, z, w, h):
    """The same with the shallow brick arch of the miners' houses."""
    k = .17*w
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h-k),(u+.27*w,z+h-.26*k),(u,z+h),(u-.27*w,z+h-.26*k),(u-w/2,z+h-k)]


def krąg(u, z, r, n=28):
    return [(u+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]


def siodło(q, w, l, h, rise, dach, mur=None, o=.08, t=.045, u=0., v=0.):
    """A gable roof of some thickness with its ridge along u, and the two gables below it."""
    s = rise/(l/2)
    a, b = w/2+o, l/2+o
    prof = [(-b,h-o*s),(0.,h+rise),(b,h-o*s),(b,h-o*s+t),(0.,h+rise+t*1.25),(-b,h-o*s+t)]
    vs = [(u+e*a,v+y,z) for e in (-1,1) for y,z in prof]
    q.add(vs,[(5,4,10,11),(4,3,9,10),(0,5,11,6),(3,2,8,9),(1,0,6,7),(2,1,7,8)],dach)
    for k in (0,6):
        for quad in ((0,1,4,5),(1,2,3,4)):
            q.add([vs[k+i] for i in (quad if k else quad[::-1])],[(0,1,2,3)],dach)
    if mur:
        q.face([(u+w/2,v-l/2,h),(u+w/2,v+l/2,h),(u+w/2,v,h+rise)],mur)
        q.face([(u-w/2,v+l/2,h),(u-w/2,v-l/2,h),(u-w/2,v,h+rise)],mur)


def pulpit(q, w, l, h0, h1, dach, o=.07, t=.04):
    """A lean-to roof that falls towards the front."""
    a, b, s = w/2+o, l/2+o, (h1-h0)/l
    dół = [(-a,-b,h0-o*s),(a,-b,h0-o*s),(a,b,h1+o*s),(-a,b,h1+o*s)]
    q.add(dół+[(u,v,z+t) for u,v,z in dół],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],dach)


def belka(q, a, b, w, h, m, normal=(0.,1.,0.)):
    """A beam from a to b, h thick along normal and w across it. Its ends stay open, they lie inside other parts."""
    a, b, n = Vector(a), Vector(b), Vector(normal)
    t = (b-a).normalized()
    e = t.cross(n).normalized()
    n = e.cross(t)
    ring = [e*(i*w/2)+n*(j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    q.add([tuple(p+r) for p in (a,b) for r in ring],[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],m)


class Linia:
    """A smooth line through (x, d) points, measured in metres from its start. Closed lines are outlines."""
    def __init__(self, punkty, krok=.5, pętla=False):
        p = np.array(punkty,float)
        q = np.concatenate((p[-1:],p,p[:2]) if pętla else (2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]))
        out = []
        for o,a,b,c in zip(q,q[1:],q[2:],q[3:]):
            t = (np.arange(n := max(2,ceil(hypot(*(b-a))/krok)))/n)[:,None]
            out.append(.5*(2*a+(b-o)*t+(2*o-5*a+4*b-c)*t*t+(3*a-o-3*b+c)*t**3))
        self.p = np.concatenate(out+[p[:1] if pętla else p[-1:]])
        self.s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))))
        self.dł = float(self.s[-1])

    def at(self, s, o=0.):
        """The point s metres along the line and o metres to its left, with the course there."""
        i = min(len(self.p)-2,max(0,int(np.searchsorted(self.s,s,'right'))-1))
        (a,b), (c,e) = self.p[i].tolist(), self.p[i+1].tolist()
        L = float(self.s[i+1]-self.s[i])
        t, u, v = (s-float(self.s[i]))/L, (c-a)/L, (e-b)/L
        return a+(c-a)*t-o*v, b+(e-b)*t+o*u, atan2(v,u)

    def przy(self, X, D):
        """For arrays: the distance to the line, positive on its left, and how far along it the nearest point lies."""
        X, D = np.broadcast_arrays(np.asarray(X,float),np.asarray(D,float))
        x, y = X.ravel()[:,None], D.ravel()[:,None]
        (a,b), (u,v) = self.p[:-1].T, np.diff(self.p,axis=0).T
        t = np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0.,1.)
        r = np.hypot(x-a-t*u,y-b-t*v)
        i, n = r.argmin(1), np.arange(len(x))
        strona = np.where(u[i]*(y[:,0]-b[i])-v[i]*(x[:,0]-a[i]) < 0,-1.,1.)
        return (r[n,i]*strona).reshape(X.shape), (self.s[:-1][i]+t[n,i]*np.hypot(u,v)[i]).reshape(X.shape)

    def w(self, X, D):
        """For arrays: how far inside a closed line a place lies, negative outside."""
        r = np.abs(self.przy(X,D)[0])
        X, D = np.broadcast_arrays(np.asarray(X,float),np.asarray(D,float))
        x, y = X.ravel()[:,None], D.ravel()[:,None]
        (a,b), (u,v) = self.p[:-1].T, np.diff(self.p,axis=0).T
        kross = ((b > y) != (b+v > y))&(x < a+(y-b)*u/np.where(v == 0.,1e-9,v))
        return np.where(kross.sum(1).reshape(X.shape)%2,r,-r)


def na(u, rząd, z=0.):
    """The place on level ground that shows at u metres from the middle and at this row of the full frame."""
    a, b = -150., 60.
    for _ in range(40):
        m = (a+b)/2
        a, b = (m,b) if lens.see(0.,m,z)[1] > rząd else (a,m)
    return u/lens.scale(a,z), a


def owal(u, rząd, a, b, turn=0., fala=.07, n=9, f=0.):
    """A round shape a x b metres, a little uneven, around a place in the frame."""
    x, d = na(u,rząd)
    c, s = cos(turn), sin(turn)
    P = [((1+fala*sin(3*t+f)+.5*fala*sin(2*t-f)),t) for t in (tau*i/n for i in range(n))]
    return Linia([(x+r*(a*c*cos(t)-b*s*sin(t)),d+r*(a*s*cos(t)+b*c*sin(t))) for r,t in P],.35,True)


# --- The course and its ground ----------------------------------------------------------------------------------------------------

group('10  •  Teren')
town = bd.City('Bytom',1254,near=BLISKO,far=DALEKO,top=LINIA,level=0.,turn=.36,shrink=.42,cell=(9.2,7.4),storey=.52,pitch=.4,haze=(.05,.5))
WODA, NASYP = -.4, 1.                     # level of the pond, height of the embankment
STAW = Linia([na(*p) for p in ((-2.,.73),(-.3,.712),(2.4,.704),(4.9,.71),(6.,.726),(4.7,.741),(2.5,.747),(1.2,.757),(1.4,.776),(1.6,.8),(-.1,.822),(-2.8,.834),(-5.5,.83),(-7.2,.812),(-6.9,.79),(-5.1,.772),(-3.4,.759),(-2.7,.745))],.4,True)
TOR = Linia([(-50.,-2.6),(-36.,-4.8),(-24.,-6.8),(-12.,-8.),(0.,-8.4),(10.,-7.8),(20.,-6.2),(32.,-3.),(48.,2.8)])
PRZEJŚCIE = float(TOR.przy(*na(-2.85,.622))[1])               # where the path goes under the line
GRINY = [owal(4.9,.86,2.9,4.9,.2,f=.4), owal(-8.3,.692,2.6,4.4,-.15,f=2.), owal(10.7,.722,1.9,3.1,.1,f=1.)]
BUNKRY = [owal(.7,.88,1.15,2.3,-.35,.2,f=1.), owal(9.7,.838,1.1,2.1,.4,.18,f=2.4), owal(4.1,.914,2.,1.45,.2,.16,f=.3), owal(-4.9,.678,1.1,2.2,.3,.2,f=3.), owal(-12.,.703,1.2,2.4,-.3,.18,f=.6),
          owal(-13.4,.842,1.3,2.3,.3,.2,f=1.7), owal(13.7,.742,1.3,2.,-.2,.18,f=4.)]
TORY = [(Linia([na(*p) for p in ((-1.3,1.12),(-1.4,1.),(-2.1,.94),(-4.4,.885),(-8.5,.845),(-11.4,.803),(-12.4,.757),(-10.9,.718),(-8.9,.696))]),2.15), (Linia([na(*p) for p in ((3.9,1.14),(3.9,1.01),(3.9,.94),(4.5,.88))]),1.95)]
TEE = Linia([(x+a,d+b) for x,d in [na(-1.5,.99)] for a,b in ((-.8,-1.7),(.8,-1.6),(.8,1.6),(-.8,1.5))],.4,True)
ALEJKI = [(Linia([na(*p) for p in q]),w) for q,w in (
    (((26.,.79),(19.,.803),(14.,.803),(10.,.792),(7.4,.777),(4.4,.764),(1.8,.757),(-1.2,.756),(-3.9,.757),(-4.9,.747),(-4.9,.722),(-4.,.696),(-3.2,.67),(-2.85,.648),(-2.85,.6)),.46), (((7.7,.779),(7.8,.75),(7.9,.72),(8.1,.684)),.46),
    (((-30.,.925),(-22.,.972),(-15.5,1.003),(-9.,1.03),(-5.8,1.1)),.62), (((30.,.935),(22.,.975),(15.5,1.005),(10.,1.035),(8.4,1.1)),.62))]
_dd = np.arange(BLISKO,DALEKO+1.,.5)
_dz = np.array([town.base(float(d)) for d in _dd])


def wzdłuż(l, w, X, D):
    """How far inside a fairway a place lies, and its distance from the middle line. The near end is narrower."""
    o, t = l.przy(X,D)
    return w*np.interp(t,(0.,13.),(.68,1.))*(1+.13*np.sin(.33*D+.21*X+w))-np.abs(o), o


def najbliżej(kształty, X, D):
    return np.max([k.w(X,D) for k in kształty],0)


def teren(x, d):
    """Height of the ground: a gently rolling course with greens, bunkers and a pond, the embankment, then the level yard and the town."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    z = (.15*np.sin(.23*x+.9)*np.sin(.19*d+.4)+.09*np.sin(.41*x-.27*d))*gładko((-12.6-d)/5.)+.2*gładko((najbliżej(GRINY+[TEE],x,d)+.9)/1.2)
    s = najbliżej(BUNKRY,x,d)
    z = z+.07*np.exp(-(s/.5)**2)-.38*gładko((s+.05)/.95)
    t = gładko((1.4-STAW.w(x,d))/2.8)
    z = (WODA-.46)*(1-t)+z*t
    o, s = TOR.przy(x,d)
    t = (1-gładko((np.abs(o)-.66)/1.9))*gładko((np.abs(s-PRZEJŚCIE)-.72)/.45)
    return z*(1-t)+NASYP*t+np.interp(d,_dd,_dz,left=0.)


def granica(x):
    """Where the streets of the kit begin."""
    return float(np.interp(x,(-24.,-10.,10.,24.),(9.,14.5,14.5,5.)))


def skala(d):
    """People and small things: large next to the viewer, smaller at the station and beyond."""
    return float(np.interp(d,(-58.,-40.,-24.,-8.,4.),(1.3,1.22,1.06,.86,.78)))*town.size(d)


def grunt():
    """The material of the course. Its shapes come from the mesh as distances, so that their edges stay sharp."""
    mat = surface('Murawa','789a48',.94,texture=('58783a',(3.1,3.3,3.),.03))
    g = bd._Graph(mat)
    bs, out = g.bs, g.bs.inputs['Base Color'].links[0].from_socket
    pole = lambda n: g.node('Attribute',attribute_name=n).outputs['Fac']
    próg = lambda v,a,b: g.node('MapRange',v,a,b,0.,1.).outputs[0]
    drobne, duże = g.noise(9.,4.), g.noise(.55,3.)
    def ton(a, b, szum=drobne, lo=.32, hi=.68):
        return g.blend(próg(szum,lo,hi),color(a),color(b))
    def pasy(który, szer, a, b):
        fala = g.math('SINE',g.math('MULTIPLY',pole(który),pi/szer))
        return g.blend(próg(fala,-.12,.12),color(a),color(b))
    out = g.blend(g.math('MULTIPLY',pole('Dziko'),próg(duże,.36,.66)),out,ton('9fa650','7c9644'))
    for maska,a,b,barwa in (
            (pole('Skarpa'),.1,.55,ton('a0a457','8a9a4c')), (pole('TorA'),-.05,.03,pasy('PasA',1.05,'8db552','75a045')), (pole('TorB'),-.05,.03,pasy('PasB',1.05,'8db552','75a045')), (pole('Grin'),-.62,-.56,ton('7da647','8bb352')), (pole('Grin'),-.03,.03,pasy('PasG',.46,'a9d271','98c55f')), (pole('Tee'),-.05,.03,ton('93bd58','9cc662')),
            (pole('Mokro'),.3,.75,ton('6b5f40','857a4e')), (pole('Piach'),-.17,-.1,ton('66823c','587536')), (pole('Piach'),-.03,.03,ton('e2caa0','f2e2bd',lo=.25,hi=.75)),
            (pole('Alejka'),-.03,.03,ton('cdb994','e0cfab')), (pole('Tłuczeń'),-.08,.06,ton('857b72','a0968b')), (pole('Bruk'),-.05,.05,ton('9d9084','b3a698'))):
        out = g.blend(próg(maska,a,b),out,barwa)
    g.set(bs.inputs['Base Color'],out)
    bd._fade(mat,MGŁA,.1)


DZIEDZINIEC = Linia([(-11.6,-5.3),(0.,-5.9),(8.6,-5.3),(15.4,-3.6),(16.4,3.),(12.,9.),(-9.,11.6),(-13.4,6.),(-13.6,0.)],.6,True)


def murawa():
    """One continuous ground from below the picture to the first streets of the town."""
    def oś(*części):
        return np.concatenate([np.arange(a,b-1e-6,k) for a,b,k in części])
    gx = oś((-46.,-18.,2.),(-18.,-13.,.8),(-13.,13.,.3),(13.,18.,.8),(18.,46.1,2.))
    gd = oś((-84.,-62.,2.),(-62.,-12.,.33),(-12.,-4.,.4),(-4.,24.1,1.))
    X, D = np.meshgrid(gx,gd,indexing='ij')
    Z = teren(X,D)-.05*np.array([[d > granica(x) for d in gd] for x in gx])
    reach = np.array([lens.reach(float(d)) for d in gd])
    i, j = np.nonzero(np.abs(X[:-1,:-1]) < reach[None,:-1]+5.)
    n = len(gd)
    kąty = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    użyte, wstecz = np.unique(kąty,return_inverse=True)
    ob = mesh('Open forum',[xyz(*p) for p in np.stack((X.ravel()[użyte],D.ravel()[użyte],Z.ravel()[użyte]),1).tolist()],wstecz.reshape(-1,4).tolist(),'Murawa',True)
    tory = [wzdłuż(l,w,X,D) for l,w in TORY]
    grin = najbliżej(GRINY,X,D)
    alejka = np.max([w-np.abs(l.przy(X,D)[0]) for l,w in ALEJKI],0)
    woda = STAW.w(X,D)
    tor = np.maximum(tory[0][0],tory[1][0])
    for pole,dane in dict(TorA=tory[0][0],TorB=tory[1][0],PasA=tory[0][1],PasB=tory[1][1],PasG=.94*X+.34*D,Grin=grin,Tee=TEE.w(X,D),Piach=najbliżej(BUNKRY,X,D),Alejka=alejka,Tłuczeń=.5-np.abs(TOR.przy(X,D)[0]),
                          Bruk=DZIEDZINIEC.w(X,D),Skarpa=gładko((2.7-np.abs(TOR.przy(X,D)[0]))/1.),Mokro=np.clip(1-np.abs(woda+.02)/.42,0,1)+(woda > 0),Dziko=gładko((-10.-D)/4.)*gładko((-grin-.8)/1.5)*gładko((-tor-.3)/1.6)).items():
        ob.data.attributes.new(pole,'FLOAT','POINT').data.foreach_set('value',np.clip(dane,-9.,60.).astype(np.float32).ravel()[użyte])


grunt()
murawa()


def staw():
    """The pond lies still, so it has its own copy of the water. The far bank and the chimneys stand upside down in it."""
    mat = material('Fjord').copy()
    mat.name = 'Staw'
    nt = mat.node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .0035
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = .05, .5
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('2b5a62'), color('6fa3a8')
    (x0,d0), (x1,d1) = STAW.p.min(0)-1.2, STAW.p.max(0)+1.2
    gx, gd = np.arange(x0,x1+.8,.8), np.arange(d0,d1+.8,.8)
    s = STAW.w(*np.meshgrid(gx,gd,indexing='ij'))
    vs, fs, spis = [], [], {}
    def róg(i, j):
        if (i,j) not in spis:
            spis[i,j] = len(vs)
            vs.append(xyz(float(gx[i]),float(gd[j]),WODA))
        return spis[i,j]
    for i in range(len(gx)-1):
        for j in range(len(gd)-1):
            if s[i:i+2,j:j+2].max() > -.7:
                fs.append((róg(i,j),róg(i+1,j),róg(i+1,j+1),róg(i,j+1)))
    mesh('Staw • lustro',vs,fs,[mat],True)


staw()


# --- The power station -----------------------------------------------------------------------------------------------------------------

group('11  •  Elektrociepłownia Szombierki')
OBRÓT, STACJA, MIARA = radians(-13.5), (.4,1.3), .88          # the long front turns to the evening sun
C1, C2, CJ, KJ = 'Cegła', 'Cegła ciemna', 'Cegła jasna', 'Kamień jasny'


def okno_hali(f, u, z, w, h, *, y=0., m='Okno hali', pion=(-.19,.16), poziom=(.2,.4,.61)):
    """A tall arched window: a rim of pale brick, steel bars and a stone sill."""
    f.płyta(łuk(u,z-.04,w+.2,h+.14,8),y,.04,CJ)
    f.tafla(łuk(u,z,w,h,8),y+.048,m)
    for e in pion:
        f.block(u+e*w,y+.046,z+.44*h,.03,.016,.88*h,'Czerń')
    for t in poziom:
        f.block(u,y+.045,z+t*h,w,.013,.028,'Czerń')
    if w > .55:                           # rays in the arch
        r, c = w/2, z+h-w/2
        for a in (pi/4,pi/2,3*pi/4):
            b, e = sin(a)*.013, cos(a)*.013
            f.tafla([(u+.3*r*cos(a)+b,c+.3*r*sin(a)-e),(u+r*cos(a)+b,c+r*sin(a)-e),(u+r*cos(a)-b,c+r*sin(a)+e),(u+.3*r*cos(a)-b,c+.3*r*sin(a)+e)],y+.062,'Czerń')
        f.block(u,y+.045,c,w,.013,.034,'Czerń')
    f.block(u,y,z-.075,w+.28,.085,.07,KJ)


def przypora(f, u, h, w=.28, y=0.):
    """A buttress that steps back twice under sloping stones."""
    for z0,z1,t in ((0.,.44*h,.34),(.44*h,.8*h,.22),(.8*h,h,.1)):
        f.block(u,y-.02,(z0+z1)/2,w,t+.02,z1-z0,C1)
        if t > .1:
            f.skos(u,z1,w+.05,y+(.24 if t > .3 else .12),y+t+.03,.13,KJ)


def blanki(f, L, z, *, y=0., krok=.52, m=C1, wys=.27, zęby=True):
    """Battlements: a row of corbels, a string of stone, the parapet and its merlons."""
    if zęby:
        n = round(L/.27)
        for i in range(n):
            f.block(((i+.5)/n-.5)*(L-.1),y,z-.13,.12,.075,.2,CJ)
    f.block(0,y-.18,z+.03,L,.3,.1,KJ)
    f.block(0,y-.16,z+.2,L-.04,.25,.24,m)
    n = max(2,round(L/krok))
    for i in range(n):
        u = ((i+.5)/n-.5)*(L-.04)
        f.block(u,y-.155,z+.32+wys/2,.56*krok,.24,wys,m)
        f.block(u,y-.175,z+.34+wys,.62*krok,.28,.05,KJ)


def szczyt(f, L, h, rise, n=5, m=C1, t=.26):
    """A stepped gable with a stone on every step. L is its width, h the height of the eaves beside it."""
    a = [(L/2*(1-i/n),h+(i+1)*rise/n+.12) for i in range(n)]
    prawy = [p for (u,z),(v,_) in zip(a,a[1:]) for p in ((u,z),(v,z))]+a[-1:]
    f.płyta([(-L/2,h-.3),(L/2,h-.3)]+prawy+[(-u,z) for u,z in reversed(prawy)],-t+.05,t,m,True)
    for i,(u,z) in enumerate(a):
        dalej = a[i+1][0] if i+1 < n else 0.
        if dalej:
            for e in (-1,1):
                f.block(e*(u+dalej)/2,-t+.01,z+.03,u-dalej+.08,t+.08,.07,KJ)
        else:
            f.block(0,-t+.01,z+.03,2*u+.1,t+.08,.07,KJ)


def tarcza(f, u, z, r, y):
    """A clock face with twelve strokes and two hands."""
    f.płyta(krąg(u,z,1.16*r),y,.07,KJ)
    f.płyta(krąg(u,z,1.05*r),y+.05,.035,'Czerń')
    f.tafla(krąg(u,z,.99*r),y+.092,'Tarcza')
    def kreska(a, r0, r1, w, h):
        c, s = sin(a), cos(a)
        f.tafla([(u+c*p+s*q,z+s*p-c*q) for p,q in ((r0,w),(r0,-w),(r1,-w),(r1,w))],h,'Czerń')
    for i in range(12):
        kreska(tau*i/12,.74*r,.92*r,.05*r if i%3 else .075*r,y+.1)
    kreska(radians(306.),-.14*r,.54*r,.055*r,y+.108)
    kreska(radians(72.),-.18*r,.8*r,.038*r,y+.116)
    f.płyta(krąg(u,z,.09*r,10),y+.11,.03,'Czerń')


WIEŻA, WYS = 2.66, 9.1                    # width and height of the clock tower


def wieża_zegarowa(q):
    """A square shaft with corner strips, slits and four dials, ending in battlements between four turrets."""
    a = WIEŻA
    q.block(0,0,.1,a+.3,a+.3,.9,'Kamień')
    q.block(0,0,4.1,a,a,8.2,C1)
    for bok in range(4):
        f = Ściana(q,bok,a,a)
        for e in (-1,1):
            f.block(e*(a/2-.2),-.05,3.92,.5 if bok%2 else .4,.16,7.,C1)
        f.block(0,0.,5.16,a-.8,.075,.1,KJ)
        for e in (-1,1):                  # slits between slender strips
            f.block(e*.31,0.,3.3,.13,.07,3.6,C1)
            for z,h in ((1.75,.95),(3.45,.95)):
                f.płyta(łuk(e*.64,z-.03,.3,h+.1),0.,.03,CJ)
                f.tafla(łuk(e*.64,z,.19,h),.037,'Okno ciepłe')
        for u in (-.64,0.,.64):
            f.płyta(łuk(u,4.62,.36,.38),0.,.05,CJ)
            f.tafla(łuk(u,4.62,.2,.27),.056,'Mrok')
        if bok:
            for z,h in ((1.75,.95),(3.45,.95)):
                f.płyta(łuk(0,z-.03,.3,h+.1),0.,.03,CJ)
                f.tafla(łuk(0,z,.19,h),.037,'Okno ciepłe')
        f.płyta([(-.98,5.35),(.98,5.35),(.98,7.31),(-.98,7.31)],0.,.05,C2)
        tarcza(f,0,6.33,.8,.05)
        f.block(0,0.,7.42,a-.8,.08,.08,KJ)
        L = a+.2 if bok%2 == 0 else a-.3
        n = 9
        for i in range(n):
            f.block(((i+.5)/n-.5)*a,0.,7.66,.13,.13,.3,CJ)
        f.block(0,-.2,7.87,L+.12,.36,.12,KJ)
        f.block(0,-.2,8.09,L,.3,.34,C1)
        for u in (-.62,0.,.62):
            f.block(u,-.19,8.42,.34,.28,.34,C1)
            f.block(u,-.21,8.61,.39,.33,.055,KJ)
    q.block(0,0,8.16,a-.2,a-.2,.1,'Papa')
    for i in (-1,1):
        for j in (-1,1):                  # corner turrets on corbels
            u, v = i*(a/2-.06), j*(a/2-.06)
            rings(q,[[(u-b,v-b,z),(u+b,v-b,z),(u+b,v+b,z),(u-b,v+b,z)] for b,z in ((.2,7.2),(.34,7.6),(.34,8.9))],C1,False)
            q.block(u,v,8.94,.78,.78,.1,KJ)
            for e,g in ((-1,-1),(1,-1),(1,1),(-1,1)):
                q.block(u+e*.23,v+g*.23,9.08,.22,.22,.2,C1)
            q.block(u,v,9.03,.66,.66,.1,C2)
    # The great portal at its foot.
    f = Ściana(q,0,a,a)
    f.płyta(łuk(0,0.,1.5,2.1,9),-.02,.2,CJ)
    f.płyta(łuk(0,0.,1.2,1.92,9),.16,.05,KJ)
    f.tafla(łuk(0,0.,1.02,1.82,9),.217,'Okno hali')
    for e in (-.335,-.03,.29):
        f.block(e,.2,.86,.035,.03,1.7,'Czerń')
    f.block(0,.2,1.2,1.,.03,.05,'Czerń')


def hala_turbin(q, u0, u1, v0, v1, h, osie):
    """The turbine hall: tall arched windows between buttresses, battlements, a glazed lantern on the roof."""
    w, l = u1-u0, v1-v0
    o = ((u0+u1)/2,(v0+v1)/2)
    q.block(*o,h/2-.1,w,l,h+.2,C1)
    q.block(*o,.05,w+.09,l+.09,.6,'Kamień')
    f = Ściana(q,0,w,l,o)
    k = (w-.3)/osie
    for i in range(osie+1):
        przypora(f,-w/2+.15+i*k,h-.3)
    for i in range(osie):
        okno_hali(f,-w/2+.15+(i+.5)*k,.72,.64,2.02)
    blanki(f,w,h)
    for bok in (1,3):
        f = Ściana(q,bok,w,l,o)
        blanki(f,l-.3,h)
        for e in (-.7,.7):
            okno_hali(f,e,.72,.62,2.02,m='Okno ciepłe')
    q.block(*o,h+.12,w-.3,l-.3,.1,'Papa')
    siodło(q,w-.9,1.5,h+.3,.42,'Szyba','Blacha',.05,.04,o[0],o[1]+.1)
    q.block(o[0],o[1]+.1,h+.2,w-.9,1.5,.2,'Blacha')
    for i in range(round(w/.5)):
        u = o[0]+((i+.5)/round(w/.5)-.5)*(w-.9)
        for e in (-1,1):
            belka(q,(u,o[1]+.1+e*.78,h+.35),(u,o[1]+.1,h+.79),.03,.03,'Blacha',(0.,0.,1.))


def pawilon(q, u0, u1, v0, v1, h, rise):
    """The switch house on the right: its stepped gable looks at the viewer, with three windows that rise towards the middle."""
    w, l = u1-u0, v1-v0
    o = ((u0+u1)/2,(v0+v1)/2)
    q.block(*o,h/2-.1,w,l,h+.2,C1)
    q.block(*o,.05,w+.09,l+.09,.6,'Kamień')
    r = Układ(q,*o,0.,pi/2)
    siodło(r,l-.2,w,h,rise,'Łupek',C1,.04,.05)
    f = Ściana(q,0,w,l,o)
    szczyt(f,w+.1,h,rise)
    for e in (-1,1):
        przypora(f,e*(w/2-.15),h-.1,.32,.05)
        przypora(f,e*.62,h+.3,.24,.05)
    for u,z in ((-1.18,0.),(0.,.62),(1.18,0.)):
        okno_hali(f,u,.72,.68,2.1+z,y=.05)
    f.płyta(krąg(0,h+.86,.3,16),.05,.04,CJ)
    f.tafla(krąg(0,h+.86,.2,16),.098,'Okno ciepłe')
    for i in range(5):                    # a blind frieze that follows the steps
        f.block((i-2)*.42,.05,h+.36,.2,.03,.16,CJ)
    f = Ściana(q,1,w,l,o)
    n = 3
    for i in range(n+1):
        przypora(f,(i/n-.5)*(l-.3),h-.3)
    for i in range(n):
        okno_hali(f,((i+.5)/n-.5)*(l-.3),.72,.62,2.)
    f.block(0,0.,h-.13,l,.1,.14,KJ)
    f = Ściana(q,3,w,l,o)
    f.block(0,0.,h-.13,l,.1,.14,KJ)


def kotłownia(q, u0, u1, v0, v1, h, rise):
    """The boiler house behind, the tallest of the halls, between two stepped gables."""
    w, l = u1-u0, v1-v0
    o = ((u0+u1)/2,(v0+v1)/2)
    q.block(*o,h/2-.1,w,l,h+.2,C1)
    r = Układ(q,*o)
    siodło(r,w-.2,l,h,rise,'Łupek',C1,.02,.05)
    for bok in (1,3):
        f = Ściana(q,bok,w,l,o)
        szczyt(f,l+.1,h,rise,6)
        for e in (-1,1):
            przypora(f,e*(l/2-.16),h-.1,.32,.05)
            przypora(f,e*.74,h+.5,.26,.05)
        for u,z in ((-1.45,0.),(0.,.7),(1.45,0.)):
            okno_hali(f,u,1.2,.74,3.+z,y=.05,poziom=(.14,.29,.43,.57,.72))
        f.płyta(krąg(0,h+.95,.34,16),.05,.04,CJ)
        f.tafla(krąg(0,h+.95,.23,16),.098,'Okno ciepłe')
    for bok in (0,2):
        f = Ściana(q,bok,w,l,o)
        n = 10
        for i in range(n+1):
            f.block((i/n-.5)*(w-.24),0.,h/2,.24,.1,h-.3,C1)
        for i in range(n):
            u = ((i+.5)/n-.5)*(w-.24)
            okno_hali(f,u,h-1.18,.5,.82,poziom=(.37,))
        f.block(0,0.,h-.1,w,.13,.16,KJ)
        for i in range(3*n):
            f.block(((i+.5)/(3*n)-.5)*(w-.2),0.,h-.26,.12,.09,.16,CJ)
    s = rise/(l/2)
    for u in (-5.1,-4.2,-3.3,-2.4,2.1,3.,3.9,4.8):        # skylights in the front slope
        v0, v1 = -.66*l/2, -.36*l/2
        for a,b,c,m in ((.2,0.,.062,'Blacha'),(.15,.05,.07,'Szyba')):
            r.face([(u-a,v0+b,h+rise+s*(v0+b)+c),(u+a,v0+b,h+rise+s*(v0+b)+c),(u+a,v1-b,h+rise+s*(v1-b)+c),(u-a,v1-b,h+rise+s*(v1-b)+c)],m)
    z = h+rise                            # the lantern along the ridge
    q.block(o[0],o[1],z+.06,w-2.2,1.1,.7,'Blacha')
    for e in (-1,1):
        n = 15
        for i in range(n):
            u = o[0]+((i+.5)/n-.5)*(w-2.4)
            q.block(u,o[1]+e*.555,z+.14,.42,.02,.34,'Okno hali')
    siodło(q,w-2.1,1.2,z+.4,.24,'Łupek','Blacha',.05,.04,*o)


def komin(q, u, v, h, r0=.62, r1=.4):
    """A round chimney of brick on an eight-sided foot, cold for many years now."""
    lathe(q,u,v,[(-.2,1.5*r0),(1.5,1.42*r0),(1.62,1.16*r0)],C2,8,pi/8)
    R = lambda t: r0+(r1-r0)*t**.8
    n = 9
    for i in range(n):
        a, b = i/n, (i+1)/n
        lathe(q,u,v,[(1.5+(h-1.5)*a,R(a)),(1.5+(h-1.5)*b,R(b))],'Cegła komina',20,caps=False)
        if i:
            z = 1.5+(h-1.5)*a
            lathe(q,u,v,[(z-.05,R(a)+.005),(z-.03,R(a)+.03),(z+.03,R(a)+.03),(z+.05,R(a)+.005)],C2,20,caps=False)
    lathe(q,u,v,[(h-.62,r1+.012),(h-.5,r1+.05),(h-.34,r1+.05),(h-.26,r1+.11),(h-.06,r1+.13),(h,r1+.09),(h,.76*r1)],C2,20,caps=False)
    lathe(q,u,v,[(h-.04,.78*r1),(h-.35,.7*r1)],'Mrok',20)
    for z,r in ((h-.86,r1+.09),(.62*h,R(.6)+.09)):                 # galleries with their railings
        lathe(q,u,v,[(z,r),(z+.05,r+.09),(z+.08,r+.09)],'Żelazo',20)
        for k in range(20):
            c, s = cos(tau*k/20), sin(tau*k/20)
            q.tube((u+(r+.07)*c,v+(r+.07)*s,z+.07),(u+(r+.07)*c,v+(r+.07)*s,z+.27),.009,'Żelazo',n=3)
            e, g = cos(tau*(k+1)/20), sin(tau*(k+1)/20)
            q.tube((u+(r+.07)*c,v+(r+.07)*s,z+.27),(u+(r+.07)*e,v+(r+.07)*g,z+.27),.011,'Żelazo',n=3)
    for e in (-.06,.06):                  # a ladder on the side of the viewer
        q.tube((u+.3+e,v-1.*r0,1.5),(u+.3*r1/r0+e,v-r1-.03,h-.4),.012,'Żelazo',n=3)


KOMINY = [(1.05+2.3*i,8.3,10.) for i in range(3)]


def elektrociepłownia():
    p = city_parts()
    q = Układ(p,*STACJA,0.,OBRÓT,MIARA)
    hala_turbin(q,-7.1,-1.2,-1.5,1.7,3.5,5)
    wieża_zegarowa(Układ(q,0.,-1.15))
    hala_turbin(q,1.2,3.3,-1.5,1.7,3.5,2)
    pawilon(q,3.3,7.1,-2.,2.4,3.7,1.7)
    kotłownia(q,-6.3,5.6,1.7,6.5,5.3,1.6)
    for u,v,h in KOMINY:
        komin(q,u,v,h)
    ob = p.draw('Elektrociepłownia Szombierki',0,0,0)
    ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))


elektrociepłownia()




for name,tone,shade in (('Tłuczeń','94897f','6f665e'), ('Grządka','6b4e3a','4a3528'), ('Żużel','8c7c72','685b53')):
    surface(name,tone,.92,texture=(shade,(3.,3.,3.),.02))
żar('Szkło klubu','ffbd70','4f7480',day=.02,evening=.13,dusk=1.1,night=1.15,dawn=.45)


def ku(x, d, X, D):
    """The turn that makes somebody at (x, d) look towards (X, D)."""
    return atan2(X-x,d-D)


# --- The yard of the station -----------------------------------------------------------------------------------------------------------

group('12  •  Dziedziniec')


def bunkier(q):
    """The coal bunker on its legs, the bridge to the boiler house and the sloping conveyor that once filled it."""
    u, v = 7.5, 4.3
    for i in (-1,0,1):
        for j in (-1,1):
            q.block(u+.68*i,v+.68*j,.78,.2,.2,1.8,'Beton')
    rings(q,[[(u-a,v-a,z),(u+a,v-a,z),(u+a,v+a,z),(u-a,v+a,z)] for a,z in ((.22,.62),(.24,.8),(.74,1.5))],'Rdza')
    q.block(u,v,2.7,1.7,1.7,2.4,C1)
    for bok in range(4):
        f = Ściana(q,bok,1.7,1.7,(u,v))
        for i in range(4):
            f.block((i-1.5)*.51,0.,2.6,.14,.07,2.2,C1)
        for i in range(3):
            f.tafla(łuk((i-1)*.51,3.1,.24,.5),.012,'Okno ciepłe')
            f.block((i-1)*.51,0.,2.1,.3,.05,.06,KJ)
        f.block(0,0.,3.86,1.84,.1,.12,KJ)
    siodło(Układ(q,u,v),1.76,1.76,3.92,.55,'Łupek',C1,.08,.05)
    q.block(6.1,v,3.3,1.2,.72,.7,'Blacha')
    q.block(6.1,v,3.68,1.24,.84,.06,'Papa')
    for i in range(3):
        q.block(5.74+.36*i,v-.365,3.36,.22,.02,.26,'Szyba')
    a, b = (8.3,v,3.3), (13.6,v,.86)
    belka(q,a,b,.76,.6,'Suwnica',(0.,0.,1.))
    belka(q,(8.3,v,3.64),(13.6,v,1.2),.9,.05,'Papa',(0.,0.,1.))
    for i in range(12):
        t = (i+.6)/12.4
        w = tuple(p+(r-p)*t for p,r in zip(a,b))
        q.face([(w[0]+e,v-.386,w[2]+.02-.46*e+g) for e,g in ((-.13,0.),(.13,0.),(.13,.2),(-.13,.2))],'Szyba')
    for t in (.24,.5,.76):
        x, z = a[0]+(b[0]-a[0])*t, a[2]+(b[2]-a[2])*t-.3
        for e in (-1,1):
            q.tube((x-.16,v+.52*e,0),(x,v+.3*e,z),.045,'Suwnica',n=4)
            q.tube((x+.16,v+.52*e,0),(x,v+.3*e,z),.045,'Suwnica',n=4)
        q.tube((x,v-.42,.45*z),(x,v+.42,.45*z),.03,'Suwnica',n=4)
    q.block(14.2,v,.6,1.4,1.3,1.4,'Cegła')
    siodło(Układ(q,14.2,v),1.4,1.3,1.3,.45,'Papa','Cegła',.08,.045)
    f = Ściana(q,0,1.4,1.3,(14.2,v))
    for e in (-.36,.36):
        f.tafla(łuk(e,.4,.3,.6),.012,'Szyba')


def suwnica(q, u, v, w=4.2, h=2.5):
    """The gantry over the old coal store: two frames, a lattice girder, a crab with its cabin."""
    m = 'Suwnica'
    for s in (-1,1):
        x = u+s*w/2
        q.block(x,v,.1,.16,2.2,.14,m)
        for e in (-1,1):
            q.tube((x,v+e*.95,.14),(x,v+e*.34,h),.055,m,n=4)
            for r in (-.12,.12):
                q.tube((x-.03,v+e*.95+r,.07),(x+.03,v+e*.95+r,.07),.075,'Stal',n=10)
        for t in (.38,.7):
            q.tube((x,v-.95+.61*t,h*t),(x,v+.95-.61*t,h*t),.035,m,n=4)
        q.block(x,v,.02,.07,5.2,.05,'Stal')
    L = w+1.5
    n = 12
    for e in (-1,1):
        for z in (h,h+.42):
            q.block(u,v+.32*e,z,L,.06,.07,m)
        for i in range(n):
            x0, x1 = u-L/2+L*i/n, u-L/2+L*(i+1)/n
            belka(q,(x0,v+.32*e,h+.42*(i%2)),(x1,v+.32*e,h+.42*((i+1)%2)),.035,.035,m)
    for i in range(7):
        q.block(u-L/2+L*i/6,v,h,.05,.62,.05,m)
    q.block(u+.7,v,h+.56,.6,.7,.16,'Żelazo')
    q.block(u+.7,v,h+.72,.36,.44,.2,'Żółć')
    q.block(u+.1,v-.16,h-.32,.42,.4,.46,'Żółć')
    q.block(u+.1,v-.365,h-.28,.34,.02,.24,'Szyba')
    for e in (-.05,.05):
        q.tube((u+.75+e,v,h+.5),(u+.75+e,v,1.3),.009,'Żelazo',n=3)
    q.block(u+.75,v,1.24,.2,.14,.12,'Karmin')
    q.block(u+.75,v,1.14,.12,.3,.12,'Rdza')
    for z,a in ((1.02,.16),(.9,.24)):     # the open grab
        for e in (-1,1):
            q.block(u+.75+e*a*.7,v,z,.07,.3,.14,'Rdza')


def rurociąg(q):
    """Two iron pipes on trestles that leave the boiler house towards the cooling ponds of old."""
    v = 3.5
    for o,z,r in ((-.2,2.3,.17),(.26,2.36,.12)):
        P = [(-6.2,v+o,z),(-7.4,v+o,z),(-7.4,v+o,z+.55),(-8.2,v+o,z+.55),(-8.2,v+o,z),(-10.6,v+o,z),(-10.6,v+o,.1)]
        for a,b in zip(P,P[1:]):
            q.tube(a,b,r,'Rura',n=9)
        for a in P[1:-1]:                 # flanged elbows
            lathe(q,a[0],a[1],[(a[2]-1.2*r,.1*r),(a[2]-r,.95*r),(a[2],1.34*r),(a[2]+r,.95*r),(a[2]+1.2*r,.1*r)],'Rura',9)
        for x in (-6.7,-9.,-9.8):
            q.tube((x-.03,v+o,z),(x+.03,v+o,z),1.3*r,'Rdza',n=10)
    for x in (-6.8,-8.8,-10.2):
        for e in (-1,1):
            q.tube((x,v+.62*e,0),(x,v+.36*e,2.2),.04,'Żelazo',n=4)
        q.block(x,v,2.1,.08,1.,.07,'Żelazo')
        q.tube((x,v-.56,.5),(x,v+.4,1.7),.022,'Żelazo',n=3)
    q.block(-10.6,v,.1,1.2,1.2,.4,'Beton')


def portiernia(q, u, v):
    """The porter's lodge beside the way in."""
    q.block(u,v,.62,1.3,1.1,1.36,C1)
    rings(q,[[(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)] for a,b,z in ((.8,.7,1.27),(.8,.7,1.33),(.2,.1,1.86),(.03,.02,1.9))],'Łupek')
    for bok in (0,1,3):
        f = Ściana(q,bok,1.3,1.1,(u,v))
        f.płyta(łuk(-.22 if bok == 0 else 0.,.4,.42,.62),0.,.03,CJ)
        f.tafla(łuk(-.22 if bok == 0 else 0.,.44,.3,.5),.037,'Okno hali')
        f.block(0,0.,1.18,1.3 if bok == 0 else 1.1,.05,.09,KJ)
    f.q.block(u+.36,v-.56,.47,.32,.04,.86,'Zieleń')


def wagon_kopalniany(q, u, v, m):
    """A mine tub on a short piece of track, kept as a memorial."""
    for e in (-.13,.13):
        q.block(u,v+e,.06,1.2,.035,.05,'Stal')
    for a in (-.22,.22):
        for e in (-.15,.15):
            q.tube((u+a,v+e-.02,.16),(u+a,v+e+.02,.16),.09,'Żelazo',n=9)
    rings(q,[[(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)] for a,b,z in ((.3,.14,.2),(.42,.25,.36),(.42,.25,.68))],m)
    for e in (-1,1):
        q.block(u,v+.255*e,.66,.88,.04,.05,'Żelazo')
        q.block(u,v+.26*e,.45,.05,.03,.4,'Żelazo')


p = city_parts()
Q = Układ(p,*STACJA,0.,OBRÓT,MIARA)
bunkier(Q)
suwnica(Q,11.4,-.6)
rurociąg(Q)
portiernia(Q,-10.2,-1.9)
for i,m in enumerate(('Rdza','Wagon','Rdza')):
    wagon_kopalniany(Q,8.6+1.25*i,-3.4+.05*i,m)
for i,m in enumerate(('d9822b','1f6f78','b8322a')):          # plain banners for the exhibition
    u, v = -8.7+.62*i, -2.9
    Q.vertical(u,v,0,2.5,.028,'Stal',.02,6)
    Q.block(u+.21,v,2.44,.44,.025,.03,'Stal')
    n = 6
    for k in range(n):
        z0, z1 = 2.42-1.55*k/n, 2.42-1.55*(k+1)/n
        w0, w1 = .05*sin(2.2*k/n*pi+i)*k/n, .05*sin(2.2*(k+1)/n*pi+i)*(k+1)/n
        for t in (-.008,.008):
            rogi = [(u+.03,v+w1+t,z1),(u+.41,v+w1+t,z1),(u+.41,v+w0+t,z0),(u+.03,v+w0+t,z0)]
            Q.face(rogi if t < 0 else rogi[::-1],m)
for u,v in ((-1.9,-2.7),(1.9,-3.),(-5.,-2.4),(5.2,-3.1)):    # tubs with box beside the ways in
    lathe(Q,u,v,[(0.,.2),(.26,.26),(.3,.26),(.3,.2)],'Beton',10)
    lathe(Q,u,v,[(.28,.2),(.42,.27),(.58,.22),(.68,.06)],'4f7a3c',9,u)
p.draw('Dziedziniec',0,0,0)


# --- Miners' houses in the lower corners ------------------------------------------------------------------------------------------------

group('13  •  Familoki')
plan = Plots()                            # footprints, so that trees and people keep off the houses
OŚ = .66


def okno(f, u, z, w, h, *, y=0., pełne=True, rama='Karmin'):
    """A window in a painted reveal: white sashes, four panes, a sill and a flat arch of brick. z is the sill."""
    if pełne:
        f.płyta(odcinek(u,z-.03,w+.13,h+.095),y,.022,rama)
        f.block(u,y,z-.055,w+.2,.07,.05,KJ)
    else:
        f.tafla(odcinek(u,z-.03,w+.13,h+.095),y+.014,rama)
    f.tafla(odcinek(u,z,w,h),y+.029,'Biel')
    m, a, t = los.choice(szyby), w/2-.028, z+.61*h
    for u0,u1 in ((u-a,u-.012),(u+.012,u+a)):
        f.pole(u0,u1,z+.026,t,y+.036,m)
        f.pole(u0,u1,t+.028,z+h-.06,y+.036,m)


def komin_domu(q, u, v, z0, z1):
    q.block(u,v,(z0+z1)/2,.4,.32,z1-z0,'Familok ruda')
    q.block(u,v,z1+.03,.48,.4,.07,'Kamień')
    for e in (-.09,.09):
        q.vertical(u+e,v,z1+.05,z1+.2,.055,'Dachówka ciemna',.045,6)


def dom(p, x, d, n, turn, *, k=1., mur='Familok', dach='Dachówka ciemna', szczyty=True):
    """A house for four families: two floors of dark brick with red window frames, clipped gables and a broad gable over the doors."""
    w, l, h, r = n*OŚ+.34, 2.7, 2.15, 1.15
    q = Układ(p,x,d,float(teren(x,d)),turn,k)
    plan.reserve(x,d,(w+.6)*k,(l+.8)*k,turn,fixed=True)
    q.block(0,0,.02,w+.08,l+.08,.44,'Kamień')
    q.block(0,0,h/2,w,l,h,mur)
    # A roof with clipped gables: the ridge is shorter than the eaves.
    o, t, c = .13, .05, .52               # overhang, thickness, how far the hips cut down
    s = r/(l/2)
    a, b, zo, zc = w/2+o, l/2+o, h-o*s, h+r*(1-c)
    bc, ag = (h+r-zc)/s, w/2-.5
    for z in (0.,t):
        rogi = [(-a,-b,zo+z),(a,-b,zo+z),(a,-bc,zc+z),(ag,0,h+r+z),(-ag,0,h+r+z),(-a,-bc,zc+z),(a,b,zo+z),(-a,b,zo+z),(a,bc,zc+z),(-a,bc,zc+z)]
        ściany = [(0,1,2,3,4,5),(6,7,9,4,3,8),(2,8,3),(9,5,4)]
        q.add(rogi,ściany if z else [f[::-1] for f in ściany],dach)
    for g in ([(-a,-b,zo),(a,-b,zo)],[(a,b,zo),(-a,b,zo)],[(a,-b,zo),(a,-bc,zc)],[(a,-bc,zc),(a,bc,zc)],[(a,bc,zc),(a,b,zo)],[(-a,b,zo),(-a,bc,zc)],[(-a,bc,zc),(-a,-bc,zc)],[(-a,-bc,zc),(-a,-b,zo)]):
        (x0,y0,z0), (x1,y1,z1) = g
        q.face([(x0,y0,z0),(x1,y1,z1),(x1,y1,z1+t),(x0,y0,z0+t)],dach)
    for e in (-1,1):
        kąt = [(e*w/2,-l/2,h),(e*w/2,l/2,h),(e*w/2,bc,zc),(e*w/2,-bc,zc)]
        q.face(kąt if e > 0 else kąt[::-1],mur)
    for i in range(round(2*ag/.44)):
        q.block((i+.5)/round(2*ag/.44)*2*ag-ag,0,h+r+.07,.4,.14,.06,'Dachówka')
    for bok in (0,1,3):
        f = Ściana(q,bok,w,l)
        L = f.len
        f.block(0,0.,1.17,L+.02,.035,.08,'Familok ruda')
        for e in (-1,1):
            f.block(e*(L/2-.1),0.,h/2+.1,.2,.045,h-.24,'Familok ruda')
        if bok:
            for u in (-.62,.62):
                okno(f,u,.44,.32,.54)
                okno(f,u,1.4,.32,.52)
            f.block(0,0.,h+.02,L+.03,.05,.08,'Familok ruda')
            okno(f,0.,h+.14,.3,.36)
            continue
        f.block(0,0.,h-.1,w+.02,.06,.1,'Familok ruda')
        for i in range(3*n):
            f.block(((i+.5)/(3*n)-.5)*(w-.4),0.,h-.21,.09,.045,.1,'Familok ruda')
        for i in range(n):
            u = (i-(n-1)/2)*OŚ
            środek = szczyty and abs(u) < 1.01*OŚ
            y = .1 if środek else 0.
            if i in ((n-1)//2-1,(n-1)//2+1) if szczyty else i%3 == 1:
                f.płyta(odcinek(u,.2,.46,.98),y,.03,'Kamień jasny')
                f.tafla(odcinek(u,.2,.34,.9),y+.037,los.choice(('Karmin','Zieleń')))
                f.pole(u-.12,u+.12,.86,1.,y+.043,'Okno ciepłe')
                f.block(u,y,.06,.7,.36,.14,'Kamień')
                f.block(u,y,.16,.54,.22,.1,'Kamień jasny')
            else:
                okno(f,u,.44,.32,.54,y=y)
            okno(f,u,1.4,.32,.52,y=y)
        if szczyty:
            W = 3*OŚ+.1
            f.block(0,0.,h/2+.14,W,.1,h-.1,mur)
            siodło(Układ(q,0,-l/2+.6,0,pi/2),1.4,W,h+.2,1.02,dach,mur,.1,.05)
            f.block(0,.1,1.17,W,.035,.08,'Familok ruda')
            f.block(0,.1,h+.2,W+.02,.045,.08,'Familok ruda')
            okno(f,-.24,h+.36,.26,.42,y=.1)
            okno(f,.24,h+.36,.26,.42,y=.1)
            f.płyta(krąg(0,h+.97,.12,12),.1,.03,'Karmin')
            f.tafla(krąg(0,h+.97,.08,12),.137,'Okno ciepłe')
        f.tube((-a,.17,zo+.02),(a,.17,zo+.02),.04,'Blacha',5)
        f.tube((w/2-.24,.06,.1),(w/2-.24,.06,h-.05),.025,'Blacha',5)
    for e in (-1,1):
        komin_domu(q,e*(w/2-1.15),.1,h+.6,h+r+.42)
    return q


def gołąb(q, u, v, z, a, m='Biel', k=1.):
    """A pigeon at rest."""
    c, s = k*cos(a), k*sin(a)
    q.tube((u-.055*c,v-.055*s,z+.045*k),(u+.045*c,v+.045*s,z+.065*k),.022*k,m,.032*k,n=5)
    q.tube((u+.04*c,v+.04*s,z+.07*k),(u+.06*c,v+.06*s,z+.115*k),.02*k,m,.017*k,n=5)
    q.tube((u-.05*c,v-.05*s,z+.05*k),(u-.12*c,v-.12*s,z+.035*k),.02*k,m,.012*k,n=4)


def gołębnik(p, x, d, turn, barwa, k=1.):
    """A dovecote: a little tower of brick, a loft of striped boards on brackets, a tent roof with a ball."""
    g = Układ(p,x,d,float(teren(x,d)),turn,k)
    plan.reserve(x,d,1.7*k,1.7*k,turn,fixed=True)
    a, b = .94, 1.3
    g.block(0,0,.5,a,a,1.06,'Familok')
    g.block(0,0,1.06,b+.04,b+.04,.08,'Drewno stare')
    g.block(0,0,1.5,b,b,.82,'Biel')
    for bok in range(4):
        f = Ściana(g,bok,a,a)
        for e in (-.36,.36):
            f.tube((e,0.,.74),(e,.2,1.04),.03,'Drewno stare',4)
        if bok == 0:
            f.płyta(odcinek(0,.02,.42,.86),0.,.02,'Biel')
            f.tafla(odcinek(0,.02,.34,.8),.028,barwa)
        f = Ściana(g,bok,b,b)
        for i in range(5):
            f.block((i-2)*.26,0.,1.5,.13,.02,.8,barwa)
        for i in range(3):
            for j in range(2):
                u, z = (i-1)*.38, 1.26+.33*j
                f.płyta(łuk(u,z-.025,.22,.25,4),.02,.014,'Biel')
                f.tafla(łuk(u,z,.15,.18,4),.04,'Mrok')
                f.block(u,.02,z-.035,.28,.17,.026,'Drewno')
    rings(g,[[(-e,-e,z),(e,-e,z),(e,e,z),(-e,e,z)] for e,z in ((.82,1.88),(.84,1.93),(.3,2.4),(.04,2.66))],'Dachówka')
    lathe(g,0,0,[(2.62,.02),(2.7,.07),(2.77,.07),(2.84,.015)],'Złoto',8)
    for u,v,z,e,m in ((-.42,-.78,1.96,.4,'Biel'),(.1,-.76,1.98,2.7,'Kamień'),(.48,-.8,1.95,.2,'Biel'),(-.3,-.73,1.24,4.4,'Biel'),(.42,-.73,1.57,5.,'Blacha'),(.1,-.36,2.36,3.3,'Biel')):
        gołąb(g,u,v,z,e,m)


def sznur(p, x0, d0, x1, d1, seed, h=.95):
    """A washing line between two posts, with sheets, shirts, trousers and towels."""
    rng, L = Random(seed), hypot(x1-x0,d1-d0)
    plan.reserve((x0+x1)/2,(d0+d1)/2,L+.5,1.1,atan2(d1-d0,x1-x0),fixed=True)
    q = Układ(p,x0,d0,float(teren(x0,d0)),atan2(d1-d0,x1-x0))
    for u in (0.,L):
        q.vertical(u,0,0,h+.06,.028,'Biel',n=6)
        q.block(u,0,h+.04,.035,.46,.035,'Biel')
    for v in (-.18,.18):
        q.tube((0,v,h+.03),(L,v,h+.03),.007,'Biel',n=3)
        u = .12+.2*rng.random()
        while u < L-.5:
            co = rng.choice(('prześcieradło','koszula','koszula','spodnie','ręcznik','prześcieradło'))
            w = dict(prześcieradło=.62,koszula=.36,spodnie=.27,ręcznik=.26)[co]
            m = rng.choice(('Biel','Biel','Krem','bcd3e6','e7a9a0') if co == 'prześcieradło' else ('Biel','Karmin','Granat','8fb6d8','e8c257','d98a8a','Zieleń') if co != 'spodnie' else ('Granat','3b4a63','5a5550'))
            t, s = h+.035, rng.uniform(-.03,.03)
            if co == 'koszula':
                obrys = [(u+.09,t-.42),(u+.27,t-.42),(u+.27,t-.16),(u+.35,t-.24),(u+.39,t-.17),(u+.27,t),(u+.09,t),(u-.03,t-.17),(u+.01,t-.24),(u+.09,t-.16)]
            elif co == 'spodnie':
                obrys = [(u,t-.56),(u+.1,t-.56),(u+.135,t-.2),(u+.17,t-.56),(u+.27,t-.56),(u+.26,t),(u+.01,t)]
            else:
                g = .58 if co == 'prześcieradło' else .4
                obrys = [(u,t-g+s),(u+w*.5,t-g-s*.5),(u+w,t-g+s*.3),(u+w,t),(u,t)]
            n = len(obrys)
            P = lambda y: [(a,v+y+(.05*sin(7*a+v)*(t-b)/.5),b) for a,b in obrys]
            q.add(P(-.006)+P(.006),[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)
            u += w+rng.uniform(.03,.1)


def płot(p, punkty, h=.36, m='Drewno stare', gęsto=.17):
    """A picket fence through (x, d) points."""
    for (a,b),(c,e) in zip(punkty,punkty[1:]):
        L, kurs = hypot(c-a,e-b), atan2(e-b,c-a)
        q = Układ(p,a,b,float(teren((a+c)/2,(b+e)/2)),kurs)
        for z in (.3,.78):
            q.block(L/2,.012,z*h,L,.02,.035,m)
        n = max(1,round(L/gęsto))
        for i in range(n+1):
            if i%7 == 0:
                q.block(L*i/n,.02,h*.5,.05,.05,h*1.08,m)
            else:
                q.block(L*i/n,-.008,h*.5,.06,.016,h*(.94+.1*(i%2)),m)


DOMY = (                                  # u, row, bays, turn, brick, roof
    (-10.9,.972,6,-.42,'Familok','Dachówka ciemna'), (11.3,.975,6,.42,'Familok','Dachówka'), (-18.7,.93,7,-.36,'Familok ruda','Dachówka'), (19.2,.935,7,.36,'Familok','Dachówka ciemna'),
    (-20.2,.81,7,-.3,'Familok','Dachówka stara'), (20.6,.842,7,.3,'Familok ruda','Dachówka'))
for i,(u,r,n,a,m,t) in enumerate(DOMY):
    p = city_parts()
    dom(p,*na(u,r),n,a,mur=m,dach=t)
    p.draw(f'Familok • {i+1:02d}',0,0,0)


# --- Plants -------------------------------------------------------------------------------------------------------------------------------

group('20  •  Ogródki')
KWIAT = ('3f6a33','5f8f45','f8f1df','f6d24e','f29a34','dc3a30','ea7aa2','a95ab8','6470cf','f7c3cf','8fb552')
ZIEL, BIEL, ŻÓŁĆ, POMARAŃCZ, CZERWIEŃ, RÓŻ, FIOLET, BŁĘKIT, JASNA = (0,1), 2, 3, 4, 5, 6, 7, 8, 10
kwiaty = Batch([foliage('Kwiat '+t,t) for t in KWIAT])
wiatr = np.random.default_rng(1920)


def połóż(batch, rogi, tony):
    """Add quads (n, 4, 3) in camera-local metres to a batch of leaves."""
    first, p = len(batch.vs), rogi.reshape(-1,3)
    batch.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    batch.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+len(p),4))
    batch.ids.extend(np.asarray(tony).tolist())


def płatki(p, r, tony, przechył=.45, batch=None):
    """Small square leaves or blossoms round the points p, turned upwards and a little towards the viewer."""
    n = len(p)
    o = np.stack((wiatr.normal(0,przechył,n),wiatr.normal(-.45,przechył,n),np.full(n,1.)),1)
    o /= np.linalg.norm(o,axis=1,keepdims=True)
    e = np.cross(o,np.stack((np.cos(np.arange(n)*2.4),np.sin(np.arange(n)*2.4),0*p[:,0]+.1),1))
    e /= np.linalg.norm(e,axis=1,keepdims=True)
    g = np.cross(o,e)
    r = np.asarray(r).reshape(-1,1)*np.ones((n,1))
    połóż(batch or kwiaty,np.stack((p-e*r,p-g*r,p+e*r,p+g*r),1),tony)


def grzędy(p, wys, ton, k=1., liść=2, kwiat=3, r=.065):
    """Plants at the points p (n, 2): some leaves and some blossoms each."""
    n = len(p)
    at = np.stack((p[:,0],p[:,1],teren(p[:,0],p[:,1])+.03),1)
    for _ in range(liść):
        płatki(at+np.stack((wiatr.normal(0,.05*k,n),wiatr.normal(0,.05*k,n),wys*wiatr.uniform(.25,.7,n)),1),wiatr.uniform(.08,.12,n)*k,wiatr.choice(ZIEL,n),.7)
    for _ in range(kwiat):
        płatki(at+np.stack((wiatr.normal(0,.07*k,n),wiatr.normal(0,.07*k,n),wys*wiatr.uniform(.8,1.1,n)),1),wiatr.uniform(.8,1.2,n)*r*k,wiatr.choice(ton,n))


def łata(b, rogi, m, lift=.03, krok=1.2):
    """A four-sided patch on the ground, in pieces small enough to follow it. The corners run counterclockwise."""
    (a,b0), (c,d0), (e,f0), (g,h0) = rogi
    n, k = max(1,round(hypot(c-a,d0-b0)/krok)), max(1,round(hypot(g-a,h0-b0)/krok))
    P = lambda s,t: ((a*(1-s)+c*s)*(1-t)+(g*(1-s)+e*s)*t,(b0*(1-s)+d0*s)*(1-t)+(h0*(1-s)+f0*s)*t)
    G = [[(*P(i/n,j/k),float(teren(*P(i/n,j/k)))+lift) for j in range(k+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(k):
            b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],m)


pola, płoty, zielnik = city_parts(), city_parts(), city_parts()


def działka(x, d, turn, w, l, wzór, altana=None):
    """A garden between picket fences: rows of cabbages, beans, dahlias and sunflowers along a path."""
    q = Układ(None,x,d,0.,turn)
    P = lambda u,v: q.punkt(u,v)[:2]
    a, b = w/2-.08, l/2-.08
    plan.reserve(x,d,w,l,turn,fixed=True)
    płot(płoty,[P(-.26,b),P(-a,b),P(-a,-b),P(-.26,-b)],.36)
    płot(płoty,[P(.26,-b),P(a,-b),P(a,b),P(.26,b)],.36)
    for (u0,u1,v0,v1),co in zip(((-a+.12,-.22,-b+.14,-.08),(.22,a-.12,-b+.14,-.08),(-a+.12,-.22,.08,b-.14),(.22,a-.12,.08,b-.14)),wzór):
        if not co:
            continue
        łata(pola,[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)],'Grządka',.034)
        k = dict(kapusta=.28,fasola=.4,dalie=.25,słoneczniki=.33,sałata=.2)[co]
        nu, nv = max(1,round((u1-u0-.1)/k)), max(1,round((v1-v0-.1)/k))
        pkt = np.array([P(u0+.05+(u1-u0-.1)*(i+.5)/nu,v0+.05+(v1-v0-.1)*(j+.5)/nv) for i in range(nu) for j in range(nv)])
        n = len(pkt)
        at = np.stack((pkt[:,0],pkt[:,1],teren(pkt[:,0],pkt[:,1])+.03),1)
        if co == 'kapusta':
            for x_,d_,h in at.tolist():
                r = los.uniform(.1,.13)
                lathe(zielnik,x_,d_,[(h-.01,.6*r),(h+.5*r,1.1*r),(h+1.2*r,.8*r),(h+1.6*r,.2*r)],'9dbb80',6,los.random())
            płatki(np.repeat(at,2,0)+np.stack((wiatr.normal(0,.08,2*n),wiatr.normal(0,.08,2*n),np.full(2*n,.06)),1),.075,wiatr.choice((1,JASNA),2*n),.6)
        elif co == 'sałata':
            płatki(np.repeat(at,4,0)+np.stack((wiatr.normal(0,.035,4*n),wiatr.normal(0,.035,4*n),wiatr.uniform(.03,.1,4*n)),1),.06,wiatr.choice((JASNA,JASNA,1),4*n),.6)
        elif co == 'dalie':
            grzędy(pkt,.3,((CZERWIEŃ,POMARAŃCZ,ŻÓŁĆ),(RÓŻ,FIOLET,BIEL),(RÓŻ,RÓŻ,CZERWIEŃ))[los.randrange(3)],1.05,3,3,.08)
        elif co == 'fasola':
            for x_,d_,h in at.tolist():
                for i in range(4):
                    g = tau*i/4+.5
                    zielnik.tube((x_+.15*cos(g),d_+.15*sin(g),h),(x_-.03*cos(g),d_-.03*sin(g),h+.8),.011,'Drewno',n=4)
            t, g = wiatr.uniform(0,1,14*n), wiatr.uniform(0,tau,14*n)
            płatki(np.repeat(at,14,0)+np.stack((.15*(1-t)*np.cos(g),.15*(1-t)*np.sin(g),.08+.64*t),1),.064,wiatr.choice((0,1,1,1,JASNA),14*n),.8)
        else:
            for x_,d_,h in at.tolist():
                g = los.uniform(.66,.9)
                zielnik.tube((x_,d_,h),(x_+.02,d_-.02,h+g),.014,'3f6a33',n=4)
                o = Vector((-.25,-.88,.26)).normalized()
                e = o.cross(Vector((0,0,1))).normalized()
                t = e.cross(o)
                m, r = Vector((x_+.02,d_-.05,h+g)), los.uniform(.11,.14)
                zielnik.add([tuple(m)]+[tuple(m+(e*cos(-tau*i/20)+t*sin(-tau*i/20))*r*(1.08 if i%2 else .74)) for i in range(20)],[(0,i+1,(i+1)%20+1) for i in range(20)],'f3bf2e')
                zielnik.face([tuple(m+o*.012+(e*cos(-tau*i/7)+t*sin(-tau*i/7))*r*.56) for i in range(7)],'5a3a22')
            płatki(np.repeat(at,5,0)+np.stack((wiatr.normal(0,.06,5*n),wiatr.normal(0,.06,5*n),wiatr.uniform(.1,.55,5*n)),1),.085,wiatr.choice(ZIEL,5*n),.8)
    if altana:                            # a shed in the far corner
        u, m, dach = altana
        g = Układ(płoty,x,d,float(teren(x,d)),turn)
        g = Układ(g,u*(a-.56),b-.46)
        g.block(0,0,.35,1.,.76,.78,m)
        siodło(g,1.,.76,.74,.26,dach,m,.07,.03)
        f = Ściana(g,0,1.,.76)
        f.pole(-.36,-.06,.02,.62,.012,'Biel')
        f.pole(-.33,-.09,.04,.59,.018,'Karmin')
        f.pole(.08,.4,.3,.62,.012,'Biel')
        f.pole(.11,.37,.33,.59,.018,'Szyba')


p = city_parts()
OGRODY = (                                # u, row, turn, width, length, crops, shed
    (-5.7,.948,-.2,2.5,2.7,('dalie','kapusta',None,'słoneczniki'),(-1,'Drewno','Papa')), (-6.7,.988,-.2,2.5,2.5,('sałata','dalie','fasola','kapusta'),None),
    (-15.2,.89,-.34,2.7,2.6,('kapusta','dalie','słoneczniki',None),(1,'Zieleń','Papa')), (-14.7,.946,-.36,2.5,2.6,('fasola','sałata','kapusta','dalie'),None),
    (15.8,.905,.34,2.7,2.6,('dalie','kapusta',None,'fasola'),(-1,'Drewno','Papa')), (15.4,.952,.36,2.6,2.6,('kapusta','sałata','dalie','słoneczniki'),None), (-16.6,.795,-.3,2.6,2.5,('kapusta','fasola','dalie','sałata'),None))
for u,r,a,w,l,wzór,szopa in OGRODY:
    działka(*na(u,r),a,w,l,wzór,szopa)
gołębnik(p,*na(-7.1,.932),-.25,'Karmin',1.06)
gołębnik(p,*na(8.1,.945),.2,'Zieleń',1.06)
gołębnik(p,*na(-16.9,.862),-.3,'Granat',1.05)
gołębnik(p,*na(18.6,.80),.3,'Karmin',1.05)
for i,(u0,r0,u1,r1) in enumerate(((8.2,.992,12.6,1.012),(-13.2,1.012,-8.8,1.024),(-22.2,.862,-18.6,.872),(16.6,.868,20.,.862))):
    sznur(p,*na(u0,r0),*na(u1,r1),41+i)
p.draw('Gołębniki',0,0,0)
pola.draw('Crop rotation',0,0,0)
płoty.draw('Sztachety',0,0,0)
zielnik.draw('Clipped hedges • warzywa',0,0,0)
kwiaty.flush('Terrace flowers • ogródki')['breeze'] = .14
kl = Układ(None,*na(8.5,.664),0.,-.12)    # the axes of the clubhouse
for u0,u1,v0,v1,n,ton in ((-3.9,-2.,-3.95,-3.5,70,(CZERWIEŃ,POMARAŃCZ,ŻÓŁĆ)),(1.3,3.4,-3.95,-3.5,80,(RÓŻ,BIEL,FIOLET)),(-4.6,-4.1,-3.2,-1.2,60,(BŁĘKIT,FIOLET,BIEL))):
    grzędy(np.array([kl.punkt(u0+(u1-u0)*a,v0+(v1-v0)*b)[:2] for a,b in wiatr.random((n,2))]),.24,ton,1.,3,3,.06)
for u,r,ton in ((-4.55,.7665,(BIEL,ŻÓŁĆ)),(2.5,.7655,(FIOLET,RÓŻ)),(2.45,.7495,(CZERWIEŃ,BIEL)),(-4.3,.7475,(ŻÓŁĆ,POMARAŃCZ))):
    x, d = na(u,r)
    grzędy(np.stack((wiatr.normal(x,.26,26),wiatr.normal(d,.18,26)),1),.3,ton,1.1,4,3,.06)
kwiaty.flush('Terrace flowers • rabaty')['breeze'] = .14


# --- The narrow-gauge line --------------------------------------------------------------------------------------------------------------------

group('21  •  Kolejka wąskotorowa')
SZYNA, SKŁAD = .1, 1.16                   # top of the rails, size of the train
ROZSTAW = .13*SKŁAD
p = city_parts()
s0, s1 = float(TOR.przy(-30.,-5.8)[1]), float(TOR.przy(30.,-3.6)[1])
n = round((s1-s0)/.9)
for i in range(n):
    (x0,d0,_), (x1,d1,_) = TOR.at(s0+(s1-s0)*i/n), TOR.at(s0+(s1-s0)*(i+1)/n-1e-6)
    a = atan2(d1-d0,x1-x0)
    for o in (-ROZSTAW,ROZSTAW):
        u, v = -sin(a)*o, cos(a)*o
        belka(p,(x0+u,d0+v,NASYP+SZYNA-.018),(x1+u,d1+v,NASYP+SZYNA-.018),.028,.036,'Stal',(0.,0.,1.))
for i in range(round((s1-s0)/.29)):
    x, d, a = TOR.at(s0+.1+.29*i)
    Układ(p,x,d,NASYP,a).block(0,0,.04,.1,.56,.06,'Podkład')


def przejście(p):
    """The brick underpass through which the path reaches the station."""
    x, d, a = TOR.at(PRZEJŚCIE)
    q, w, h, W, H, t = Układ(p,x,d,0.,a), 1.08, .8, 1.34, 1.02, 1.62
    n, r = 10, w/2
    A = [(-r,0.),(-r,h-r)]+[(r*cos(pi-i*pi/n),h-r+r*sin(pi-i*pi/n)) for i in range(1,n)]+[(r,h-r),(r,0.)]
    for s in (-1,1):
        v = s*t
        kolej = lambda f: f if s < 0 else f[::-1]
        q.face(kolej([(-W,v,-.1),(-r,v,-.1),(-r,v,H),(-W,v,H)]),'Cegła ciemna')
        q.face(kolej([(r,v,-.1),(W,v,-.1),(W,v,H),(r,v,H)]),'Cegła ciemna')
        for (u0,z0),(u1,z1) in zip(A[1:-1],A[2:-1]):
            q.face(kolej([(u0,v,z0),(u1,v,z1),(u1,v,H),(u0,v,H)]),'Cegła ciemna')
            c0, c1 = ((u*1.2,h-r+(z-h+r)*1.2) for u,z in ((u0,z0),(u1,z1)))
            q.face(kolej([(u0,v+s*.025,z0),(u1,v+s*.025,z1),(c1[0],v+s*.025,c1[1]),(c0[0],v+s*.025,c0[1])]),CJ)
        q.block(0,v,H+.05,2*W+.12,.3,.12,KJ)
        for e in (-1,1):                  # wing walls and a railing
            g = [(e*W,v,-.1),(e*W,v,H),(e*(W+.9),v+s*1.,.12),(e*(W+.9),v+s*1.,-.1)]
            q.face(g if e*s < 0 else g[::-1],'Cegła ciemna')
            belka(q,(e*W,v,H+.02),(e*(W+.9),v+s*1.,.14),.2,.08,KJ,(0.,0.,1.))
        for i in range(9):
            u = (i/8-.5)*2*W
            q.vertical(u,v,H+.1,H+.42,.016,'Żelazo',n=4)
        for z in (.26,.42):
            q.tube((-W,v,H+z),(W,v,H+z),.014,'Żelazo',n=4)
    for (u0,z0),(u1,z1) in zip(A,A[1:]):  # the vault
        q.face([(u0,t,z0),(u1,t,z1),(u1,-t,z1),(u0,-t,z0)],'Cegła')
    q.block(0,0,.5*(H+.86),2*W,2*t-.06,H-.86,'Tłuczeń')
    q.block(0,-t-.03,.78+.12,.1,.06,.1,'Lampa')


def parowóz(p, s):
    """A small black engine with red wheels and a tender, heading left."""
    x, d, a = TOR.at(s)
    q, Cz, R = Układ(p,x,d,NASYP+SZYNA,a+pi,SKŁAD), 'Czerń', 'Karmin'
    q.block(-.02,0,.24,2.,.3,.1,R)
    q.block(1.02,0,.22,.06,.58,.17,R)
    q.tube((1.04,0,.21),(1.12,0,.21),.05,'Stal',n=8)
    for v in (-1,1):
        for u in (-.5,-.14,.22,.58):
            q.tube((u,v*.1,.155),(u,v*.17,.155),.155,R,n=14)
            q.tube((u,v*.17,.155),(u,v*.178,.155),.118,Cz,n=12)
            q.tube((u,v*.178,.155),(u,v*.19,.155),.05,R,n=8)
        q.block(.04,v*.2,.12,1.1,.02,.04,'Stal')
        q.tube((.22,v*.225,.13),(.82,v*.225,.22),.02,'Stal',n=4)
        q.tube((.76,v*.26,.24),(1.02,v*.26,.24),.09,Cz,n=10)
        q.block(.3,v*.27,.44,1.4,.16,.035,Cz)
        q.block(.3,v*.353,.44,1.4,.012,.045,R)
        q.block(.1,v*.25,.62,.7,.1,.16,Cz)
    q.tube((-.42,0,.68),(.74,0,.68),.225,Cz,n=16)
    q.tube((.74,0,.68),(1.,0,.68),.238,Cz,n=16)
    q.tube((1.,0,.68),(1.025,0,.68),.17,'Stal',n=12)
    q.block(.87,0,.4,.27,.3,.22,Cz)
    for u in (-.12,.3,.73):
        q.tube((u-.012,0,.68),(u+.012,0,.68),.245,'Mosiądz',n=16)
    lathe(q,.88,0,[(.86,.1),(.94,.07),(1.2,.078),(1.24,.11),(1.31,.11),(1.31,.07)],Cz,10)
    lathe(q,.44,0,[(.86,.13),(1.02,.125),(1.09,.085),(1.12,.02)],'Mosiądz',10)
    lathe(q,.08,0,[(.86,.11),(1.,.105),(1.05,.04)],Cz,10)
    q.block(-.68,0,.56,.54,.66,.6,Cz)
    q.block(-.68,0,.98,.5,.62,.28,'Mrok')
    for v in (-1,1):
        for u in (-.44,-.92):
            q.block(u,v*.32,1.,.06,.05,.34,Cz)
        q.block(-.68,v*.336,.78,.54,.012,.03,R)
        q.tube((-.68,v*.33,.6),(-.68,v*.342,.6),.07,'Mosiądz',n=10)
    q.block(-.41,0,.98,.05,.66,.34,Cz)
    for v in (-.2,.2):
        q.tube((-.4,v,1.02),(-.375,v,1.02),.07,'Szyba',n=9)
    rings(q,[[(-1.02,-b,z),(-.32,-b,z),(-.32,b,z),(-1.02,b,z)] for b,z in ((.39,1.14),(.4,1.17),(.28,1.24),(.1,1.27))],Cz)
    q.block(-1.62,0,.27,1.1,.34,.08,R)    # the tender
    for u in (-1.98,-1.62,-1.26):
        for v in (-1,1):
            q.tube((u,v*.1,.12),(u,v*.18,.12),.12,R,n=12)
            q.tube((u,v*.18,.12),(u,v*.19,.12),.08,Cz,n=10)
    q.block(-1.62,0,.52,1.1,.62,.44,Cz)
    for v in (-1,1):
        q.block(-1.62,v*.314,.7,1.1,.012,.03,R)
    rings(q,[[(-1.62-a,-b,z),(-1.62+a,-b,z),(-1.62+a,b,z),(-1.62-a,b,z)] for a,b,z in ((.48,.26,.72),(.36,.2,.84),(.14,.08,.9))],'Węgiel')
    for v,z,r in ((0.,1.,.065),(-.2,.38,.045),(.2,.38,.045)):
        q.tube((1.02,v,z),(1.1,v,z),r,'Lampa',n=9)
        q.tube((.98,v,z),(1.05,v,z),r*1.2,Cz,n=9)
    q.vertical(-.7,-.2,.8,1.,.065,'Granat',.08,6)
    q.vertical(-.7,-.2,1.,1.09,.05,'ebad87',n=6)
    return q.punkt(.88,0,1.31)


def wagon_letni(p, s, kto):
    """An open summer carriage: benches under a light roof, green panels up to the waist."""
    x, d, a = TOR.at(s)
    q = Układ(p,x,d,NASYP+SZYNA,a+pi,SKŁAD)
    q.block(0,0,.23,2.02,.42,.07,'Czerń')
    for u in (-.66,.66):
        q.block(u,0,.15,.46,.3,.07,'Czerń')
        for e in (-.15,.15):
            for v in (-1,1):
                q.tube((u+e,v*.1,.09),(u+e,v*.16,.09),.09,'Stal',n=10)
    q.block(0,0,.285,2.06,.62,.04,'Drewno stare')
    for v in (-1,1):
        q.block(0,v*.3,.43,2.06,.03,.27,'Wagon')
        q.block(0,v*.318,.555,2.08,.02,.035,'Krem')
        q.block(0,v*.318,.33,2.08,.02,.025,'Krem')
        for i in range(8):
            q.block((i-3.5)*.29,v*.3,.78,.035,.035,.46,'Krem')
        q.block(0,v*.3,.99,2.06,.04,.06,'Wagon')
    for u in (-1.02,1.02):
        q.block(u,0,.43,.03,.6,.27,'Wagon')
        q.tube((u*.99,0,.2),(u*1.1,0,.2),.03,'Stal',n=5)
    prof = [(-.38,.99),(-.24,1.06),(0,1.1),(.24,1.06),(.38,.99),(.38,1.025),(.24,1.095),(0,1.135),(-.24,1.095),(-.38,1.025)]
    n = len(prof)
    q.add([(e*1.1,y,z) for e in (-1,1) for y,z in prof],[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],'Biel')
    for i in range(4):
        q.block((i-1.5)*.5+.12,0,.46,.04,.54,.3,'Drewno')
        for v in (-.14,.13):
            if kto.random() < .84:
                k, m = kto.uniform(.84,1.), kto.choice(STROJE)
                u = (i-1.5)*.5+.02
                q.vertical(u,v,.4,.4+.27*k,.062,m,.082,6)
                q.vertical(u,v,.4+.27*k,.4+.36*k,.042,kto.choice(CERA),.055,6)
                q.vertical(u,v,.4+.33*k,.4+.41*k,.062,kto.choice(WŁOSY+('c9503f','f0d98a')),.042,6)


STROJE = ('c9503f','3f6a8f','e2ad55','eff0ea','5d7f5a','8a5a7a','d98a8a','2f4a5e','f0d98a','b7c4cf','d8743c')
CERA, WŁOSY, SPODNIE = ('ebad87','d9a27c','c1845a'), ('49342a','322a23','c9a279','8a5a36','b9b2a8'), ('293445','443b3a','4a595f','594236','d8cdb4')
przejście(p)
p.draw('Tor',0,0,0)
p = city_parts()
SP = float(TOR.przy(*na(-8.3,.61))[1])
komin_parowozu = parowóz(p,SP)
for i in range(4):
    wagon_letni(p,SP+(2.27+1.13+2.24*i)*SKŁAD,los)
p.draw('Kolejka wąskotorowa',0,0,0)
bd.plume('Parowóz',*komin_parowozu,1.7,mouth=.09,lean=.75,wide=.2,haze=.02,seed=6,paint=False)


# --- What stands on the golf course ---------------------------------------------------------------------------------------------------------------

group('22  •  Pole golfowe')


def chorągiewka(p, x, d, h, m, w=.5):
    """A flag beside its hole, larger than life. It blows to the right."""
    z = float(teren(x,d))
    lathe(p,x,d,[(z+.012,.075),(z+.014,.06)],'Biel',12)
    p.face([(x+.058*cos(tau*i/12),d+.058*sin(tau*i/12),z+.018) for i in range(12)],'Mrok')
    p.vertical(x,d,z,z+h,.021,'Biel',.015,6)
    for i in range(6):                    # red rings on the pole
        if i%2:
            p.vertical(x,d,z+h*(.16+.09*i),z+h*(.2+.09*i),.024,'Karmin',n=6)
    n, P = 5, lambda i,z_: (x+.02+w*i/5,d+.05*sin(1.5*i)*i/5,z+h-.03-.06*i/5-z_*(1-.34*i/5))
    for i in range(n):
        for t in (-.006,.006):
            rogi = [P(i,.36),P(i+1,.36),P(i+1,0.),P(i,0.)]
            rogi = [(a,b+t,c) for a,b,c in rogi]
            p.face(rogi if t < 0 else rogi[::-1],m)


def kładka(p, a, b, w=.96, łuk_=.52):
    """An arched footbridge between two places on the shore, with white railings."""
    (x0,d0), (x1,d1) = a, b
    L, kurs = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
    q = Układ(p,x0,d0,float(teren(x0,d0))+.02,kurs)
    dz = float(teren(x1,d1))-float(teren(x0,d0))
    Z = lambda u: dz*u/L+łuk_*(1-(2*u/L-1)**2)
    n = 34
    for i in range(n):
        u0, u1 = L*i/n, L*(i+1)/n
        belka(q,(u0+.012,0,Z(u0)),(u1-.012,0,Z(u1)),w,.045,'Drewno',(0.,0.,1.))
        for v in (-w/2+.06,w/2-.06):
            belka(q,(u0,v,Z(u0)-.1),(u1,v,Z(u1)-.1),.08,.16,'Biel',(0.,0.,1.))
    k = 11
    for v in (-w/2,w/2):
        for i in range(k+1):
            u = L*i/k
            q.block(u,v,Z(u)+.2,.055,.055,.52,'Biel')
        for i in range(n):
            u0, u1 = L*i/n, L*(i+1)/n
            belka(q,(u0,v,Z(u0)+.46),(u1,v,Z(u1)+.46),.075,.045,'Biel',(0.,0.,1.))
            belka(q,(u0,v,Z(u0)+.26),(u1,v,Z(u1)+.26),.03,.03,'Biel',(0.,0.,1.))
    for t in (.3,.7):                     # piles
        for v in (-w/2+.08,w/2-.08):
            q.vertical(L*t,v,-.9,Z(L*t)-.1,.06,'Drewno stare',n=7)
    return q, Z


def wózek_golfowy(p, x, d, turn, barwa, kto=()):
    """An electric cart with a roof and two bags on its back, in real metres times MIARKA."""
    k = .315*skala(d)
    q = Układ(p,x,d,float(teren(x,d))+.02,turn,k)
    for u in (-.78,.78):
        for v in (-1,1):
            q.tube((u,v*.42,.25),(u,v*.6,.25),.25,'Guma',n=12)
            q.tube((u,v*.6,.25),(u,v*.615,.25),.14,'Biel',n=10)
    q.block(0,0,.34,2.3,1.1,.16,'Czerń')
    rings(q,[[(a,-w,z),(b,-w,z),(b,w,z),(a,w,z)] for a,b,w,z in ((.5,1.24,.58,.36),(.52,1.22,.58,.62),(.56,1.02,.54,.86))],barwa)
    q.block(-.74,0,.6,.86,1.16,.4,barwa)
    q.block(-.3,0,.56,.5,1.04,.36,'Biel')
    q.block(-.3,0,.78,.52,1.,.12,'Krem')
    q.block(-.56,0,1.06,.1,1.06,.46,'Krem')
    for u,v in ((.72,-.52),(.72,.52),(-.66,-.52),(-.66,.52)):
        q.tube((u,v,.8),(u-.1 if u > 0 else u,v,1.86),.03,'Stal',n=5)
    q.block(-.02,0,1.9,1.72,1.24,.08,'Biel')
    q.add([(.75,-.5,.88),(.75,.5,.88),(.63,.5,1.72),(.63,-.5,1.72)],[(0,1,2,3),(3,2,1,0)],'Szyba')
    q.tube((.5,-.25,.9),(.36,-.25,1.06),.02,'Czerń',n=5)
    q.tube((.36,-.25,1.05),(.33,-.25,1.09),.15,'Czerń',n=12)
    for v,m in ((-.26,'Granat'),(.26,'Karmin')):
        q.tube((-1.0,v,.72),(-1.1,v,1.42),.15,m,.17,n=9)
        for i in range(4):
            a = tau*i/4+v
            q.tube((-1.09+.05*cos(a),v+.07*sin(a),1.4),(-1.14+.08*cos(a),v+.11*sin(a),1.72),.018,'Stal',n=3)
            q.block(-1.14+.08*cos(a),v+.11*sin(a),1.74,.1,.06,.06,'Czerń')
    for v,strój,głowa in kto:
        X, D, Z = q.punkt(-.28,v,.84)
        siedzący(p,X,D,Z,turn+pi/2,1.16*k/.315*1.6,.0,strój,głowa,wózek=True)


LUZ, MACHA, PCHA, WIESZA, NIESIE = ((-.15,-.03,.47),(.15,-.03,.47)), ((-.15,-.03,.47),(.25,-.05,1.04)), ((-.08,-.22,.6),(.08,-.22,.6)), ((-.1,-.13,.99),(.1,-.13,1.02)), ((-.09,-.17,.52),(.12,-.17,.56))
lud = lambda d: 1.72*skala(d)             # scale of the seated figures and small things, whose people are .31 m tall


def osoba(p, x, d, turn=0., k=1., strój=None, ręce=LUZ, krok=.05, głowa=None, spódnica=False, z=None, czapka=None):
    """Somebody who stands and looks along -v. ręce are the places of the hands in parts of the height, k is .6 to .75 for children."""
    q, m = Układ(p,x,d,float(teren(x,d))+.01 if z is None else z,turn,.31*lud(d)*k), los.choice(SPODNIE)
    strój = strój or los.choice(STROJE)
    for s in (-1,1):
        q.tube((s*.05,s*krok,0),(s*.042,0,.47),.038,m,.052,n=5)
    if spódnica:
        q.vertical(0,0,.2,.5,.145,strój,.085,8)
    q.vertical(0,0,.42,.8,.09,strój,.125,7)
    for s,r in zip((-1,1),ręce):
        q.tube((s*.12,0,.76),r,.04,strój,.028,n=4)
    q.vertical(0,0,.8,.95,.06,los.choice(CERA),.082,7)
    q.vertical(0,.014,.9,1.01,.092,głowa or los.choice(WŁOSY),.062,7)
    if czapka:
        q.vertical(0,0,.945,1.03,.1,czapka,.07,8)
        q.block(0,-.11,.955,.12,.12,.02,czapka)
    return q


def siedzący(p, x, d, z, turn, k, h=.165, strój=None, głowa=None, wózek=False):
    """Somebody who sits on a bench, or with h = 0 on the ground, and looks along -v."""
    q, m = Układ(p,x,d,z,turn,k), los.choice(SPODNIE)
    for s in (-1,1):
        if h:
            q.tube((s*.035,0,h+.03),(s*.035,-.13,h+.03),.025,m,n=4)
            q.tube((s*.035,-.13,h+.03),(s*.035,-.15,.01),.021,m,n=4)
        else:
            q.tube((s*.03,0,.03),(s*.04,-.13 if wózek else -.2,.025),.026,m,n=4)
    q.vertical(0,0,h,h+.17,.046,strój or los.choice(STROJE),.06,6)
    q.vertical(0,0,h+.17,h+.236,.028,los.choice(CERA),.037,6)
    q.vertical(0,0,h+.215,h+.257,.041,głowa or los.choice(WŁOSY),.028,6)


def golfista(p, x, d, turn, poza, strój=None, czapka='Biel', torba='Granat', spódnica=False):
    """A player with a putter, one who leans on a club, one at the end of a swing or one who carries the bag."""
    ręce = dict(putt=((-.03,-.25,.5),(.03,-.25,.53)),czeka=((-.15,-.03,.47),(.17,-.13,.52)),zamach=((.17,-.05,.98),(.21,0.,1.02)),torba=((-.15,-.03,.5),(.15,-.03,.47)))[poza]
    q = osoba(p,x,d,turn,1.04,strój,ręce,.03 if poza == 'putt' else .07,czapka=czapka,spódnica=spódnica)
    if poza == 'putt':
        q.tube((0,-.24,.56),(.02,-.42,.03),.012,'Stal',n=4)
        q.block(.02,-.43,.02,.12,.04,.04,'Czerń')
        lathe(q,-.12,-.44,[(.0,.01),(.022,.026),(.044,.01)],'Biel',7)
    elif poza == 'czeka':
        q.tube((.17,-.13,.55),(.24,-.2,.01),.011,'Stal',n=4)
    elif poza == 'zamach':
        q.tube((.19,-.02,1.),(-.26,.2,1.16),.012,'Stal',n=4)
        q.block(-.28,.21,1.17,.07,.05,.05,'Czerń')
    else:
        q.tube((-.2,.15,.42),(.14,.17,.84),.075,torba,.088,n=8)
        for i in range(4):
            q.tube((.13+.02*(i%2),.14+.02*i,.82),(.22+.03*(i%2),.12+.035*i,1.),.011,'Stal',n=3)
            q.block(.22+.03*(i%2),.12+.035*i,1.01,.05,.035,.035,'Czerń')
    return q


def torba(p, x, d, m, a=0.):
    """A golf bag on its two thin legs."""
    q = Układ(p,x,d,float(teren(x,d))+.01,a,.31*lud(d))
    q.tube((0,0,.02),(.12,.03,.5),.075,m,.088,n=8)
    for v in (-.12,.12):
        q.tube((.09,.03,.38),(.26,v,0),.012,'Stal',n=3)
    for i in range(5):
        c = tau*i/5
        q.tube((.12+.04*cos(c),.03+.04*sin(c),.48),(.18+.07*cos(c),.03+.07*sin(c),.66),.011,'Stal',n=3)
        q.block(.18+.07*cos(c),.03+.07*sin(c),.67,.05,.035,.035,'Czerń')


def klub(p, x, d, turn):
    """The clubhouse: glass under a wide flat roof, a chimney of brick, a wooden terrace with parasols."""
    q, w, l, h = Układ(p,x,d,float(teren(x,d))+.03,turn), 5.8, 2.3, 1.16
    plan.reserve(*q.punkt(.2,-.9)[:2],9.,5.4,turn,fixed=True)
    q.block(0,0,.02,w+.16,l+.16,.24,'Kamień')
    q.block(0,0,h/2+.1,w-.06,l-.06,h-.06,'Szkło klubu')
    q.block(0,l/2-.05,h/2+.1,w,.14,h,'Drewno')
    q.block(w/2-.62,0,h/2+.1,1.26,l+.04,h,'Cegła ciemna')
    for bok in (0,1,3):
        f = Ściana(q,bok,w,l)
        L = f.len
        n = round(L/.52)
        for i in range(n+1):
            f.block((i/n-.5)*(L-.06),-.03,h/2+.1,.05,.06,h,'Czerń')
        f.block(0,-.03,.9,L,.055,.045,'Czerń')
        f.block(0,-.03,h+.06,L,.07,.1,'Drewno')
    f = Ściana(q,0,w,l)
    for i in range(7):                    # what shows through the glass: hanging lamps, a bar and some guests
        u = -2.65+.6*i
        f.tube((u,-.02,h),(u,-.02,h-.2),.008,'Czerń',3)
        f.tafla(krąg(u,h-.26,.07,10),-.022,'Lampa')
    f.pole(-2.7,-.9,.12,.46,-.024,'Drewno stare')
    for u,m in ((-2.3,'5a3f3a'),(-1.5,'3a4a5e'),(-.5,'6a4a42'),(-.2,'4a5a4a'),(.7,'3f3a4a'),(1.,'6a5040')):
        f.pole(u-.075,u+.075,.12,.56,-.02,m)
        f.tafla(krąg(u,.63,.06,8),-.018,'5a4238')
    f.pole(w/2-1.24,w/2-.02,.12,h+.02,.024,'Cegła ciemna')
    for e in (-.3,.24):
        okno(f,w/2-.62+e,.46,.3,.5,y=.026,rama='Biel')
    q.block(-.1,-.22,h+.18,w+1.,l+1.2,.13,'Biel')
    q.block(-.1,-.22,h+.25,w+.84,l+1.04,.04,'Papa')
    q.block(-.1,-.22,h+.108,w+.9,l+1.1,.02,'Drewno')
    for i in range(3):                    # solar panels
        q.add([(-2.2+1.*i+a,-.3+b,h+.31+c) for a,b,c in ((0,0,0),(.86,0,0),(.86,.6,.2),(0,.6,.2))],[(0,1,2,3),(3,2,1,0)],'26364d')
    q.block(w/2-.7,.35,h+.62,.5,.42,.86,'Cegła ciemna')
    q.block(w/2-.7,.35,h+1.07,.6,.52,.08,KJ)
    for u in (-w/2-.35,-1.,w/2+.2):       # slender posts under the edge of the roof
        q.vertical(u,-l/2-.6,.1,h+.12,.032,'Czerń',n=6)
    v0 = -l/2-1.5                         # the terrace
    q.block(-.2,v0+.32,.03,w+1.4,2.3,.16,'Drewno')
    for i in range(13):
        q.block(-.2,v0+.32+(i-6)*.176,.112,w+1.4,.016,.006,'Drewno stare')
    for u in (-3.7,-2.9,-2.1,1.3,2.1,2.9):
        q.block(u,v0-.78,.32,.04,.04,.46,'Czerń')
    for a,b in ((-3.8,-2.0),(1.2,3.3)):
        q.block((a+b)/2,v0-.78,.54,b-a,.05,.04,'Drewno')
    for i in range(3):
        q.block(-.4,v0-.92-.16*i,.05-.03*i,2.8,.18,.1,'Drewno')
    for i,(u,v,m) in enumerate(((-3.,-.1,'Krem'),(-1.6,.42,'Karmin'),(.5,.36,'Krem'),(2.3,-.1,'Zieleń'))):      # tables and parasols
        q.vertical(u,v0+v,.1,1.02,.02,'Drewno',n=6)
        n, r = 8, .62
        lathe(q,u,v0+v,[(.82,r),(.86,r),(1.06,.05),(1.1,.01)],m,n,pi/8)
        lathe(q,u,v0+v,[(.36,.02),(.37,.24),(.4,.24)],'Biel',12)
        for j,(a,b) in enumerate(((-.42,0.),(.42,0.),(0.,.4))):
            q.block(u+a,v0+v+b,.2,.17,.17,.04,'Drewno stare')
            q.block(u+a*1.2,v0+v+b*1.2,.32,.16 if b else .03,.03 if b else .16,.24,'Drewno stare')
            if (i+j)%4 != 1:
                X, D, Z = q.punkt(u+a,v0+v+b,.05)
                siedzący(p,X,D,Z,turn+atan2(-a,b) if b or a else turn,.9*lud(d),strój=los.choice(STROJE))
    return q


def stojak(p, x, d, turn, n=3):
    """The board at a tee, without any writing on it."""
    q = Układ(p,x,d,float(teren(x,d)),turn,skala(d))
    for u in (-.16,.16):
        q.block(u,0,.2,.04,.04,.42,'Drewno stare')
    q.block(0,-.01,.34,.4,.03,.22,'Zieleń')


p = city_parts()
xg, dg = na(4.9,.86)
F1, F2, F3 = (xg+.7,dg+1.5), (lambda a: (a[0]+.3,a[1]+.9))(na(-8.3,.692)), na(10.3,.712)
chorągiewka(p,*F1,1.95,'Karmin',.62)
chorągiewka(p,*F2,1.6,'Żółć',.52)
for u,r in ((10.1,.71),(11.6,.722),(10.4,.737)):
    chorągiewka(p,*na(u,r),.8,'Granat',.24)
a, b = na(-4.35,.7572), na(2.05,.7572)
most, wys_mostu = kładka(p,a,b)
plan.reserve((a[0]+b[0])/2,(a[1]+b[1])/2,7.,1.4,0.,fixed=True)
klub(p,*na(8.5,.664),-.12)
wózek_golfowy(p,*na(9.4,.7905),pi+.16,'Zieleń',((-.26,'eff0ea','Biel'),(.26,'d98a8a','c9a279')))
wózek_golfowy(p,*na(-6.6,.728),.5,'Granat')
for u,r in ((-.9,.973),(-2.,.975)):     # the two marks of the tee
    x, d = na(u,r)
    lathe(p,x,d,[(float(teren(x,d))+a_,b_) for a_,b_ in ((0.,.02),(.05,.075),(.1,.075),(.14,.02))],'Karmin',8)
stojak(p,*na(.75,.99),-.2)
for (x,d),m in ((na(1.7,.905),'Drewno'),(na(8.6,.822),'Drewno')):       # rakes beside the sand
    z = float(teren(x,d))+.03
    p.tube((x,d,z),(x+.7,d+.5,z+.02),.018,m,n=4)
    p.block(x,d,z,.05,.3,.05,m)
p.draw('Pole golfowe',0,0,0)


def trzciny():
    """Reeds in several clumps on the shore, water lilies and a family of ducks."""
    b, kto = Batch([foliage('Trzcina '+t,t) for t in ('6f8f3f','8aa64c','a3b95c','5c7c38','8a5a36')]), Random(33)
    n = 0
    while n < 330:
        s = kto.uniform(0,STAW.dł)
        x, d, _ = STAW.at(s)
        u, r = lens.see(x,d,WODA)
        k = sin(.55*s)+sin(.23*s+1.)
        if k < .25 or (-4.6 < u < 2.4 and .742 < r < .772) or (r > .815 and -4.4 < u < .4) or (abs(u-2.6) < 1.6 and r < .72):
            if kto.random() < .97:
                continue
        x, d = x+kto.gauss(0,.2), d+kto.gauss(0,.2)
        if not -.5 < float(STAW.w(x,d)) < .75:
            continue
        n += 1
        z, h = max(WODA-.05,float(teren(x,d))), kto.uniform(.45,.86)*skala(d)
        for _ in range(4):
            a, g = kto.uniform(0,tau), kto.uniform(.02,.036)
            root, up = xyz(x+kto.gauss(0,.05),d+kto.gauss(0,.05),z), h*kto.uniform(.7,1.1)
            w, bend = Vector((g*cos(a),g*sin(a),0)), Vector((kto.gauss(0,.12),kto.gauss(0,.12),up))
            b.face([root-w,root+w,root+bend],kto.randrange(4))
        if kto.random() < .4:
            root = xyz(x,d,z)
            top, w = Vector((kto.gauss(0,.05),kto.gauss(0,.05),h*1.12)), Vector((C*.006,S*.006,0))
            b.face([root-w,root+w,root+top+w,root+top-w],3)
            w = w*4.2
            root = root-Vector((S,C,0))*.02
            b.face([root+top*.84-w,root+top*.84+w,root+top*1.04+w,root+top*1.04-w],4)
    b.flush('Quayside planting • trzciny')['breeze'] = .3
    p = city_parts()
    for u0,r0,n in ((3.9,.722,13),(-5.6,.806,16),(-1.7,.812,9),(.7,.735,8),(5.,.733,7)):
        x0, d0 = na(u0,r0,WODA)
        for i in range(n):
            a, q = 2.4*i+kto.uniform(-.3,.3), .24*sqrt(i+.4)
            x, d, s, t = x0+1.4*q*cos(a), d0+q*sin(a), kto.uniform(.12,.2), kto.uniform(0,tau)
            if float(STAW.w(x,d)) < .3:
                continue
            z = WODA+.012+.0012*i
            p.face([(x,d,z)]+[(x+s*cos(t+.3+j*5.68/9),d+s*sin(t+.3+j*5.68/9),z) for j in range(10)],kto.choice(('5f8f45','6fa050','4d7c3c','7fae58')))
            if i%3 == 0:
                m = kto.choice(('fbf4ec','f4b9c6','fbf4ec'))
                lathe(p,x+.3*s,d,[(z,.03),(z+.06,.085),(z+.1,.05)],m,7)
                lathe(p,x+.3*s,d,[(z+.085,.022),(z+.11,.012)],'Złoto',5)
    for u,r,a,k in ((1.5,.728,.3,1.),(2.3,.731,.2,1.),(-3.3,.8,2.8,1.),(-2.6,.803,2.9,.5),(-2.25,.801,2.9,.5),(-1.95,.804,2.8,.5)):
        x, d = na(u,r,WODA)
        q = Układ(p,x,d,WODA+.005,a,.95*k)
        dorosła = k == 1.
        q.tube((-.12,0,.05),(.08,0,.055),.055,'8c7862' if dorosła else 'd9b34a',.06,n=7)
        q.tube((-.12,0,.055),(-.2,0,.1),.045,'e6ddcc' if dorosła else 'd9b34a',.012,n=6)
        q.tube((.07,0,.07),(.11,0,.16),.034,'2f6a4a' if dorosła and u < 2. else '8c7862',.04,n=6)
        q.tube((.1,0,.165),(.18,0,.15),.03,'e2a13c',.014,n=5)
    p.draw('Lilie i kaczki',0,0,0)


trzciny()


# --- Trees ---------------------------------------------------------------------------------------------------------------------------------------------

group('23  •  Drzewa')
TONY = ('32512d','486f2f','5d8838','79a445','97b554','b8c865','27482f','386140','4e7a50','5a3034','76404a','90545a')
GŁĘBIA = ('476b2e','223919'), ('5c8638','2c4822'), ('749a46','3b5b2c'), ('633941','392123')
liście = [foliage('Liść '+t,t) for t in TONY]+[foliage('Korona '+t,t,(c,(7.,7.,7.),.09)) for t,c in GŁĘBIA]
for m in liście:
    bd._fade(m,MGŁA,.1)
surface('Brzoza','eeeae0',.8,texture=('5f5a52',(2.,2.,9.),.02))
LIPA, DĄB, KLON, BUK, BRZOZA, MŁODE = (1,2,2,3,4), (0,1,1,2,3), (1,2,3,4,5), (9,9,10,10,11), (3,4,4,5), (2,3,3,4)
korony, pnie = Batch(liście), city_parts()
zajęte = []                               # (x, d, r) of the crowns that stand already


def bryła(at, r, h, ton, n=6):
    """A dark lobe inside a crown, lighter on top."""
    x, d, z = at
    rz = []
    for q,w in ((-.5,.8),(.42,.84)):
        a = wiatr.uniform(0,1.)
        rz.append([xyz(x+r*w*e*cos(a+tau*j/n),d+r*w*e*sin(a+tau*j/n),z+h*q) for j,e in enumerate(wiatr.uniform(.84,1.16,n))])
    dół, góra = xyz(x,d,z-h*.95), xyz(x+.1*r*wiatr.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        for rogi,step in (((dół,rz[0][k],rz[0][j]),0),((rz[0][j],rz[0][k],rz[1][k],rz[1][j]),1),((rz[1][j],rz[1][k],góra),2)):
            korony.face(rogi,len(TONY)+(3 if ton == 3 else min(2,step+(ton if step else 0))))


def listki(mid, r, h, n, tony, maat, od=-.5):
    """Leaves round a lobe, turned with its surface: the darkest low down, the palest on top."""
    s = 1-(1-od)*(np.arange(n)+.5)/n
    e, t = np.sqrt(1-s*s), wiatr.uniform(0,tau)+2.39996*np.arange(n)
    o = np.stack((e*np.cos(t),e*np.sin(t),s),1)
    p = np.asarray(mid)+o*np.stack((r*np.ones(n),r*np.ones(n),h*np.ones(n)),1)*wiatr.uniform(.86,1.06,(n,1))
    norm = lambda v: v/np.linalg.norm(v,axis=1,keepdims=True)
    a = np.stack((-np.sin(t),np.cos(t),0*t),1)
    a = norm(a+(np.cross(o,a)-a)*wiatr.random((n,1))+o*wiatr.uniform(-.4,.4,(n,1)))
    b = norm(np.cross(o,a)+o*wiatr.uniform(-.3,.3,(n,1)))
    l = maat*wiatr.uniform(.7,1.1,(n,1))
    ton = wiatr.choice(tony,n)
    ton = np.where((s < 0) & (wiatr.random(n) < .55),min(tony),np.where((s > .6) & (wiatr.random(n) < .4),max(tony),ton))
    połóż(korony,np.stack((p-a*l,p+b*l*.6,p+a*l,p-b*l*.6),1),ton)


def drzewo(x, d, h, r, n, tony, *, kern=1, wolne=.22, płatów=7, kora='Kora'):
    """A broadleaf tree of height h with a crown of radius r and about n leaves."""
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    pnie.vertical(x,d,z-.12,z+.5*h,.028*h+.008,kora,.016*h,5)
    mid, wys, a = h*(1+wolne)/2, h*(1-wolne)/2, wiatr.uniform(0,tau)
    k = max(2,płatów-2)
    płaty = [(wiatr.uniform(-.1,.1),wiatr.uniform(-.1,.1),.36,.62)]
    if płatów > 5:
        płaty.append((wiatr.uniform(-.2,.2),wiatr.uniform(-.2,.2),-.2,.66))
    płaty += [(.5*cos(a+j*tau/k),.5*sin(a+j*tau/k),wiatr.uniform(-.4,.14),wiatr.uniform(.48,.63)) for j in range(k)]
    suma = sum(q*q for *_,q in płaty)
    for u,v,w,q in płaty:
        at = x+u*r, d+v*r, z+mid+w*wys
        bryła(at,q*r*.9,q*wys*.92,3 if tony is BUK else kern,6 if płatów > 5 else 5)
        listki(at,q*r,q*wys,max(4,round(n*q*q/suma)),tony,r*min(.21,2.3/sqrt(n)))
    span.finish()


def brzoza(x, d, h, n):
    """A birch: a white leaning trunk, often two, under a tall and airy crown of small hanging leaves."""
    z, r = float(teren(x,d)), .27*h
    span = TreeSpan(x,d,z,korony)
    b, c = wiatr.uniform(-.09,.09,2)*h
    pnie.tube((x,d,z-.1),(x+b,d+c,z+.93*h),.02*h+.01,'Brzoza',.006*h,n=6)
    if wiatr.random() < .45:
        pnie.tube((x+.05*h,d+.02*h,z-.1),(x+.24*r-1.3*b,d+.3*c,z+.7*h),.014*h+.008,'Brzoza',.006*h,n=5)
    płaty = [(b,c,.86,.34,.2)]
    for j in range(5):
        a, t = wiatr.uniform(0,.8)+j*2.4, .4+.09*j
        płaty.append((b*t+.52*r*cos(a),c*t+.52*r*sin(a),t,.52-.03*j,.17))
    for u,v,t,q,w in płaty:
        at = x+u, d+v, z+t*h
        bryła(at,.8*q*r*1.1,.8*w*h,2,5)
        listki(at,q*r*1.25,w*h*1.12,max(4,round(n/6)),BRZOZA,r*min(.24,2.5/sqrt(n)),-.75)
    span.finish()


def krzew(x, d, r, tony=LIPA, kern=1, n=46):
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    bryła((x,d,z+.55*r),r*.9,r*.72,kern,6)
    listki((x,d,z+.55*r),r,r*.8,n,tony,r*min(.24,2.1/sqrt(n)),-.3)
    span.finish()


# What crowns must leave in view, as (from d, to d, left, right, row): the greens and the pond, the train, the station and what shows beside it.
WIDOK = ((-84.,-39.,-9.8,9.8,.848), (-39.,-25.,-9.8,9.8,.742), (-39.,-25.,-23.,-9.8,.685), (-39.,-25.,9.8,23.,.685), (-25.,-10.6,-10.4,10.4,.626), (-25.,-10.6,-23.,-10.4,.575), (-25.,-10.6,10.4,23.,.575),
         (-10.6,-1.,-9.8,10.8,.618), (-1.,18.,-6.,7.,.6), (-10.6,18.,-10.4,-6.,.522), (-10.6,18.,7.,10.8,.53), (-10.6,18.,-23.,-10.4,.505), (-10.6,18.,10.8,23.,.505))


def strop(x, d, r):
    """The greatest height for a crown at this place."""
    z = float(teren(x,d))
    k = lens.scale(d,z)
    rows = [v for p,q,a,b,v in WIDOK if p <= d < q and (x+r)*k > a and (x-r)*k < b]
    return lens.at(x*k,max(rows),d)[1]-z if rows else 9.


def wolne_miejsce(x, d, luz, dziedziniec=False):
    """Is this place off the course, the paths, the line and every plot?"""
    if not plan.fits(x,d,2.2*luz+.3,2.2*luz+.3) or abs(float(TOR.przy(x,d)[0])) < 1.3+luz:
        return False
    if float(najbliżej(GRINY+BUNKRY+[STAW,TEE]+([] if dziedziniec else [DZIEDZINIEC]),x,d)) > -luz:
        return False
    return max([float(wzdłuż(l,w,x,d)[0]) for l,w in TORY]+[float(w-abs(l.przy(x,d)[0])) for l,w in ALEJKI]) < -luz


def posadź(x, d, h, r, n, tony, *, luz=.5, **opcje):
    """Plant a tree if there is room: off the course and the plots, clear of its neighbours and of the view."""
    dz = opcje.pop('dziedziniec',False)
    if not wolne_miejsce(x,d,luz*r,dz) or any(hypot(x-a,d-b) < .78*(r+q) for a,b,q in zajęte):
        return False
    top = strop(x,d,r)
    if top < .62*h:
        return False
    k = min(1.,top/h)
    zajęte.append((x,d,r))
    if tony is BRZOZA:
        brzoza(x,d,h*k,n)
    else:
        drzewo(x,d,h*k,r*sqrt(k),n,tony,**opcje)
    return True


gaj = Random(1912)
ile = lambda d: float(np.interp(d,(-56.,-10.,14.),(2100.,1150.,620.)))
# Birches in loose groups between the fairways: (u, row, how many, spread).
for u0,r0,n,rozrzut in ((-14.9,.765,6,1.7),(-16.8,.70,6,1.8),(4.6,.665,4,1.1),(.4,.672,5,1.3),(13.3,.70,4,1.1),(16.6,.735,7,2.),(12.9,.822,5,1.2),(-13.6,.66,5,1.6),(18.6,.67,6,2.),(-20.4,.735,5,1.6),(21.,.73,5,1.6),(-6.7,.652,3,.9)):
    x0, d0 = na(u0,r0)
    for _ in range(9*n):
        if n <= 0:
            break
        h = gaj.uniform(2.1,3.)*(1. if d0 < -12 else .92)
        x, d = x0+gaj.gauss(0,rozrzut), d0+gaj.gauss(0,.9*rozrzut)
        n -= posadź(x,d,h,.24*h,int(.62*ile(d)),BRZOZA,luz=.9)
for u,r,h,q,tony in ((-21.6,.905,3.4,1.5,DĄB),(-13.6,.905,2.7,1.15,KLON),(22.,.90,3.3,1.5,LIPA),(14.4,.915,2.6,1.1,BUK),(-22.4,1.02,3.4,1.5,LIPA),(-4.2,1.045,2.2,.95,KLON),(6.9,1.05,2.2,.95,LIPA),(16.,1.05,3.,1.3,DĄB),
                     (-21.8,.68,2.9,1.3,DĄB),(-18.9,.665,2.8,1.25,LIPA),(-16.2,.648,2.5,1.1,KLON),(-12.,.664,2.3,1.,BUK),(21.4,.665,2.9,1.3,LIPA),(15.4,.655,2.6,1.15,DĄB),(12.7,.655,2.,.9,LIPA),(-10.4,.645,1.9,.85,LIPA),
                     (19.4,.76,2.7,1.2,KLON),(-18.6,.765,2.8,1.2,LIPA),(-22.,.78,2.9,1.3,KLON),(22.2,.785,2.8,1.25,DĄB)):
    x, d = na(u,r)
    posadź(x,d,h,q,int(ile(d)),tony)
for u,r,h,q,tony in ((-11.1,.566,1.8,.8,LIPA),(-20.4,.584,2.1,.95,DĄB),(-22.2,.56,2.1,.95,KLON),(-10.4,.552,1.6,.7,KLON),(-11.6,.538,1.7,.75,KLON),(-14.8,.54,1.8,.8,LIPA),(-18.,.542,1.9,.85,LIPA),(-20.6,.536,1.8,.8,DĄB),
                     (16.4,.575,2.,.9,LIPA),(18.6,.566,2.1,.95,DĄB),(21.,.572,2.1,.95,KLON),(17.4,.55,1.8,.8,KLON),(20.,.546,1.9,.85,LIPA),(22.4,.548,1.9,.85,BUK),(14.6,.545,1.6,.7,LIPA),(9.6,.533,1.3,.55,LIPA),(12.2,.528,1.4,.6,KLON),(-9.6,.533,1.3,.55,KLON),(-7.4,.522,1.2,.5,LIPA)):
    x, d = na(u,r)                        # round the yard, behind the line
    posadź(x,d,h,q,int(ile(d)),tony,luz=.2,dziedziniec=True)
korony.flush('Crown clusters • brzozy')['breeze'] = .4
for _ in range(420):                      # bushes along the foot of the embankment
    s = gaj.uniform(s0,s1)
    x, d, _ = TOR.at(s,-gaj.uniform(1.5,2.7))
    r = gaj.uniform(.26,.5)
    if abs(s-PRZEJŚCIE) > 3. and sin(.9*s)+sin(.37*s+2.) > .2 and wolne_miejsce(x,d,0.) and not any(hypot(x-a,d-b) < .7*(r+q) for a,b,q in zajęte):
        zajęte.append((x,d,r))
        krzew(x,d,r,gaj.choice((LIPA,DĄB,KLON,BRZOZA)),n=130)
for _ in range(500):                      # and low ones in the rough
    u, rz = gaj.uniform(-22.5,22.5), gaj.uniform(.65,1.05)
    x, d = na(u,rz)
    r = gaj.uniform(.2,.42)
    if sin(.7*x+.4*d)+sin(.31*x-.5*d+1.) > .75 and wolne_miejsce(x,d,r+.5) and not any(hypot(x-a,d-b) < .8*(r+q) for a,b,q in zajęte):
        zajęte.append((x,d,r))
        krzew(x,d,r,gaj.choice((LIPA,DĄB,KLON,MŁODE)),n=130)
korony.flush('Crown clusters • krzewy')['breeze'] = .3
pnie.draw('Pnie',0,0,0)


def łąka():
    """Tall grass and meadow flowers in the rough, painted on the ground in the app."""
    trawa = Batch([foliage('Trawa '+t,t) for t in ('5f8436','86a64a','b3b862','c9bd72','f4efdc','e9c93f','d84a35','8a78c4')])
    n = 9000
    d = -61.+48.5*wiatr.random(n)**1.1
    reach = np.array([lens.reach(float(v)) for v in d])
    x = wiatr.uniform(-1,1,n)*np.minimum(reach,26.)
    ok = (najbliżej(GRINY+BUNKRY+[STAW,TEE],x,d) < -.75)&(np.max([w-np.abs(l.przy(x,d)[0]) for l,w in TORY+ALEJKI],0) < -.35)&(np.abs(TOR.przy(x,d)[0]) > 1.2)
    ok &= np.sin(.6*x+.2*d)+np.sin(.43*d-.35*x+2.) > -.5
    ok &= np.array([plan.fits(float(a),float(b),.2,.2) for a,b in zip(x,d)])
    x, d = x[ok], d[ok]
    n = len(x)
    at = np.stack((x,d,teren(x,d)),1)
    for _ in range(2):
        h, a, w = wiatr.uniform(.12,.3,n), wiatr.uniform(0,tau,n), wiatr.uniform(.022,.04,n)
        o = np.stack((np.cos(a)*w,np.sin(a)*w,0*a),1)
        up = np.stack((wiatr.normal(0,.06,n),wiatr.normal(0,.06,n),h),1)
        q = at+np.stack((wiatr.normal(0,.08,n),wiatr.normal(0,.08,n),0*a),1)
        połóż(trawa,np.stack((q-o,q+o,q+up+.3*o,q+up-.3*o),1),wiatr.choice((0,1,1,2,3),n))
    k = np.sin(.9*x+.5*d+1.) > .2
    q = at[k]
    płatki(q+np.stack((0*q[:,0],0*q[:,0],wiatr.uniform(.12,.26,len(q))),1),.05,wiatr.choice((4,4,5,6,7),len(q)),.5,trawa)
    trawa.flush('Ground cover • łąka')


łąka()


# --- People -------------------------------------------------------------------------------------------------------------------------------------------------

group('24  •  Ludzie')


def rower(p, x, d, turn, m, jeździec=None, k=1.):
    """A bicycle along +u, with somebody on it unless jeździec is None."""
    q = Układ(p,x,d,float(teren(x,d))+.01,turn,1.15*k*lud(d))
    for u in (-.135,.135):
        q.tube((u,-.009,.092),(u,.009,.092),.092,'iron',n=12)
    for a,c in (((-.135,.092),(-.04,.225)),((-.04,.225),(.1,.235)),((-.02,.092),(.1,.235)),((.135,.092),(.09,.3)),((.06,.3),(.12,.31))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.012,m,n=4)
    if jeździec:
        q.tube((-.05,0,.24),(.02,0,.41),.055,jeździec,.065,n=6)
        for v in (-.04,.04):
            q.tube((.01,v,.39),(.1,v,.31),.02,jeździec,n=4)
        q.tube((-.05,-.03,.24),(.03,-.035,.13),.028,'293445',n=4)
        q.tube((-.05,.03,.24),(-.02,.035,.08),.028,'293445',n=4)
        q.vertical(.03,0,.42,.49,.03,los.choice(CERA),.038,6)
        q.vertical(.03,0,.47,.51,.043,los.choice(WŁOSY),.026,6)


def pies(p, x, d, turn, m, k=1.):
    q = Układ(p,x,d,float(teren(x,d))+.01,turn,1.15*k*lud(d))
    for u in (-.065,.06):
        for v in (-.02,.02):
            q.vertical(u,v,0,.09,.011,m,.014,4)
    q.tube((-.085,0,.1),(.075,0,.108),.036,m,.042,n=6)
    q.tube((.07,0,.12),(.1,0,.165),.026,m,.03,n=5)
    q.tube((.085,0,.17),(.16,0,.155),.03,m,.017,n=5)
    q.tube((-.08,0,.115),(-.14,0,.17),.012,m,.007,n=4)


def ławka(p, x, d, turn, kto=()):
    """A bench that looks along -v, and those who sit on it: (place, clothes, hair or hat)."""
    k = lud(d)
    q = Układ(p,x,d,float(teren(x,d))+.01,turn,k)
    for u in (-.21,.21):
        q.block(u,0,.06,.045,.18,.18,'Żelazo')
        q.block(u,.095,.2,.04,.03,.18,'Żelazo')
    for v in (-.055,.035):
        q.block(0,v,.16,.62,.08,.026,'Drewno')
    q.block(0,.082,.245,.62,.022,.1,'Drewno')
    for u,strój,głowa in kto:
        X, D, Z = q.punkt(u,-.01,0.)
        siedzący(p,X,D,Z,turn,k,strój=strój,głowa=głowa)


p = city_parts()
obok = lambda c,a,b: (c[0]+a,c[1]+b)
G1, G2, G3 = na(4.9,.86), na(-8.3,.692), na(10.7,.722)
# The first green: one putts, one tends the flag, two wait beside their bags.
gracz = obok(G1,-1.1,-1.5)
golfista(p,*gracz,ku(*gracz,*F1)-pi/2,'putt','c9503f')
x, d = obok(F1,.3,.05)
osoba(p,x,d,ku(x,d,*gracz),1.04,'3f6a8f',((-.24,-.04,.7),(.15,-.03,.47)),czapka='Biel')
x, d = obok(G1,-2.1,1.5)
golfista(p,x,d,ku(x,d,*gracz),'czeka','eff0ea','Karmin')
x, d = obok(G1,-1.5,2.)
golfista(p,x,d,ku(x,d,*gracz)+.2,'czeka','d98a8a','Biel',spódnica=True)
for (a,b),m in (((-3.1,.9),'Karmin'),((-3.3,1.6),'Granat'),((-2.9,2.2),'Zieleń')):
    torba(p,*obok(G1,a,b),m,los.uniform(0,6))
# The second green and the practice green.
gracz = obok(G2,-1.,-1.3)
golfista(p,*gracz,ku(*gracz,*F2)-pi/2,'putt','e2ad55','Granat')
for a,b,m in ((1.,-1.4,'b7c4cf'),(1.5,-.9,'5d7f5a')):
    x, d = obok(G2,a,b)
    golfista(p,x,d,ku(x,d,*gracz),'czeka',m)
torba(p,*obok(G2,2.2,-2.),'Karmin',1.)
for a,b,t,m in ((-.9,-1.6,-1.,'8a5a7a'),(.7,-1.2,.8,'c9503f'),(1.1,.9,1.6,'3f6a8f')):
    golfista(p,*obok(G3,a,b),t,'putt',m)
# The tee: a drive has just been hit up the fairway.
x, d = na(-1.5,.985)
golfista(p,x,d,pi-.5,'zamach','eff0ea','Karmin')
for u,r,t,m,poza in ((-.35,1.,2.7,'3f6a8f','czeka'),(.05,.992,2.9,'d98a8a','czeka')):
    golfista(p,*na(u,r),t,poza,m,spódnica=m == 'd98a8a')
torba(p,*na(.1,1.012),'Granat',.4)
torba(p,*na(-.2,1.018),'Karmin',2.)
# On the way: along the fairway, on the paths, over the bridge.
for u,r,t,m,b_ in ((-7.4,.862,2.6,'c9503f','Granat'),(-6.8,.856,2.5,'eff0ea','Karmin'),(-11.9,.775,2.9,'5d7f5a','Karmin'),(4.9,.968,2.9,'3f6a8f','Zieleń'),(4.1,.963,2.8,'e2ad55','Karmin'),(-3.55,.683,2.8,'d98a8a','Granat'),(-3.25,.678,2.9,'2f4a5e','Zieleń')):
    golfista(p,*na(u,r),t,'torba',m,'Biel',b_)
L = na(2.05,.7572)[0]-na(-4.35,.7572)[0]   # length of the bridge
for u,v,t,k,m,sp in ((.36,-.2,1.5,1.,'c9503f',True),(.41,.12,1.6,1.05,'2f4a5e',False),(.6,-.3,.15,.68,'e2ad55',False),(.655,-.3,-.1,1.,'b7c4cf',True)):
    x, d, z = most.punkt(L*u,v,wys_mostu(L*u)+.03)
    osoba(p,x,d,t,k,m,spódnica=sp,z=z)
for s,o,t,k,m in ((9.5,.1,pi/2,1.,'8a5a7a'),(9.5,-.22,pi/2,.7,'f0d98a'),(24.,.12,-pi/2,1.,'5d7f5a'),(24.3,-.2,-pi/2,1.03,'c9503f')):
    x, d, a = ALEJKI[0][0].at(s,o)
    osoba(p,x,d,a+t,k,m)
s = ALEJKI[0][0].dł
for t,m,j in ((6.8,'3f5f86','c9503f'),(5.7,'c9503f','e2ad55')):      # children ride out of the underpass
    x, d, a = ALEJKI[0][0].at(s-t,.12*(1 if t > 6 else -1))
    rower(p,x,d,a+pi,m,j,.8)
rower(p,*ALEJKI[2][0].at(16.4,.1),'3f5f86','f0d98a',.82)
rower(p,*ALEJKI[2][0].at(14.9,-.2),'2f7d50','3f6a8f',.78)
rower(p,*ALEJKI[3][0].at(17.4,.1),'c9503f','eff0ea',.82)
# The keepers of the pigeons and their neighbours.
gołębie = Random(63)
for u,r,t,strój,czapka,ile_ in ((-5.85,.9135,-.5,'594236','Papa',10),(6.75,.919,.5,'2f4a5e','Papa',10),(-15.6,.852,-.5,'443b3a','Papa',6),(17.1,.812,.4,'594236','Papa',6)):
    x, d = na(u,r)
    osoba(p,x,d,t,1.,strój,NIESIE,głowa='d8d2c6',czapka=czapka)
    q = Układ(None,x,d,0.,t)
    for i in range(ile_):
        a, e = gołębie.uniform(-1.5,1.5), gołębie.uniform(.35,1.05)
        X, D, _ = q.punkt(e*sin(a),-e*cos(a))
        gołąb(p,X,D,float(teren(X,D))+.01,gołębie.uniform(0,tau),gołębie.choice(('Biel','Biel','Kamień','Blacha')),1.3)
for u,r,t,kto in ((-9.3,1.007,-.42,((-.16,'443b3a','d8d2c6'),(.08,'594236','Papa'))),(12.6,1.004,.42,((-.12,'2f4a5e','Papa'),(.14,'8a5a7a','Krem'))),(-19.6,.963,-.36,((0.,'d98a8a','b9b2a8'),))):
    ławka(p,*na(u,r),t,kto)
for u,r,t,m,ręce,kw in ((10.2,.997,pi+.1,'d98a8a',WIESZA,dict(spódnica=True)),(-10.6,1.013,pi+.1,'b7c4cf',WIESZA,dict(spódnica=True)),(18.2,.866,pi,'e2ad55',WIESZA,dict(spódnica=True)),(-5.7,.949,.5,'c9503f',NIESIE,dict(spódnica=True,głowa='Krem')),
                        (-6.7,.99,-.5,'3f6a8f',NIESIE,dict(czapka='e6c56e')),(-15.2,.89,.4,'594236',NIESIE,dict(czapka='e6c56e')),(15.8,.906,-.6,'5d7f5a',NIESIE,dict(czapka='e6c56e')),(-14.,1.0,1.2,'eff0ea',LUZ,dict(k=.68)),(-13.4,1.004,-1.4,'c9503f',LUZ,dict(k=.7)),
                        (14.9,1.012,.9,'e2ad55',MACHA,dict(k=.68)),(15.5,1.008,-.9,'3f6a8f',LUZ,dict(k=.72))):
    osoba(p,*na(u,r),t,strój=m,ręce=ręce,**kw)
pies(p,*na(-7.1,1.022),.4,'8a5a36')
osoba(p,*na(7.62,.744),2.9,1.,'8a5a7a')
pies(p,*na(8.05,.746),1.9,'3a322c',.8)
# Visitors in the yard of the station.
Q = Układ(None,*STACJA,0.,OBRÓT,MIARA)
for u,v,n in ((-8.2,-1.4,3),(-9.1,-3.7,2),(-7.6,-3.9,2),(-.7,-3.5,3),(.8,-3.8,2),(6.4,-3.4,3),(7.7,-2.2,2),(9.9,-2.,3),(10.9,1.,2),(13.8,-1.6,2),(-9.2,1.2,2),(8.3,-4.3,2),(12.2,-4.,2)):
    t = los.uniform(0,tau)
    for i in range(n):
        x, d, _ = Q.punkt(u+.3*cos(t+i*tau/n),v+.3*sin(t+i*tau/n))
        osoba(p,x,d,t+i*tau/n-pi/2+los.uniform(-.4,.4),.7 if i == 2 and los.random() < .6 else los.uniform(.95,1.06),spódnica=los.random() < .35)
rower(p,*Q.punkt(-6.6,-3.3)[:2],.3,'3f5f86')
for u,v,t in ((-5.9,-2.55,OBRÓT),(4.,-3.2,OBRÓT)):
    ławka(p,*Q.punkt(u,v)[:2],t,((-.12,'c9503f','49342a'),(.13,'3f6a8f','c9a279')))
p.draw('Ludzie',0,0,0)


# --- Behind the line: a football pitch on the left, cars on the right ------------------------------------------------------------------------------------------

group('25  •  Boisko i parking')


def boisko(x, d, turn, w=8.4, l=5.4):
    """A football pitch with its goals and two rows of benches."""
    grunt_, p = city_parts(), city_parts()
    q, g = Układ(grunt_,x,d,.02,turn), Układ(p,x,d,0.,turn)
    n = 10
    for i in range(n):
        q.face([(w*(i/n-.5),-l/2,0),(w*((i+1)/n-.5),-l/2,0),(w*((i+1)/n-.5),l/2,0),(w*(i/n-.5),l/2,0)],'6fa049' if i%2 else '7fb055')
    b, a, c = .035, w/2-.2, l/2-.2
    def kreska(u0, v0, u1, v1):
        e, g = (0.,b) if v0 == v1 else (b,-b)       # lines along the pitch end where the cross lines run
        q.face([(min(u0,u1)-e,min(v0,v1)-g,.012),(max(u0,u1)+e,min(v0,v1)-g,.012),(max(u0,u1)+e,max(v0,v1)+g,.012),(min(u0,u1)-e,max(v0,v1)+g,.012)],'Biel')
    for v in (-c,c):
        kreska(-a,v,a,v)
    for u in (-a,0.,a):
        kreska(u,-c,u,c)
    for s in (-1,1):
        kreska(s*(a-1.),-1.2,s*(a-1.),1.2)
        for v in (-1.2,1.2):
            kreska(s*a,v,s*(a-1.),v)
        for v in (-.5,.5):
            g.vertical(s*a,v,0,.56,.028,'Biel',n=6)
        g.tube((s*a,-.5,.56),(s*a,.5,.56),.028,'Biel',n=6)
        for v in (-.5,-.25,0.,.25,.5):
            g.tube((s*a,v,.55),(s*(a+.36),v,.02),.007,'Biel',n=3)
    for i in range(28):
        t0, t1 = tau*i/28, tau*(i+1)/28
        q.face([(r*cos(t),r*sin(t),.012) for r,t in ((.7-b,t0),(.7+b,t0),(.7+b,t1),(.7-b,t1))],'Biel')
    for k in range(3):                    # the stand on the far side
        g.block(0,l/2+.45+.32*k,.16+.18*k,4.6,.32,.18+.05*k,'Beton')
        g.block(0,l/2+.42+.32*k,.29+.205*k,4.4,.16,.05,('Zieleń','Biel','Zieleń')[k])
    for u,v,t,m in ((-1.9,.6,1.2,'Zieleń'),(-.6,-.9,-1.4,'Biel'),(.5,.3,.4,'Zieleń'),(1.7,-.5,2.2,'Biel'),(2.6,.9,-.8,'Zieleń'),(-2.8,-.7,1.9,'Biel'),(3.7,.1,-1.5,'Żółć')):
        X, D, _ = g.punkt(u,v)
        osoba(p,X,D,turn+t,.82,m,((-.24,-.06,.62),(.2,-.1,.6)),.13)
    X, D, _ = g.punkt(.1,-.35)
    lathe(p,X,D,[(.03+.045*(1-cos(i*pi/6)),max(.002,.045*sin(i*pi/6))) for i in range(7)],'Biel',9)
    for i in range(9):
        X, D, Z = g.punkt((i-4)*.48+los.uniform(-.1,.1),l/2+.4+.32*(i%3),.32+.205*(i%3))
        siedzący(p,X,D,Z,turn,.8*lud(d),.02)
    grunt_.draw('Road bed',0,0,0)
    p.draw('Boisko',0,0,0)


xb, db = na(-15.6,.558)
boisko(xb,db,.1)
for i,m in enumerate(('Karmin','Biel','Granat','Blacha','e2ad55')):
    x, d = 12.7+.86*i, -2.3+.33*i
    saloon('Samochód',x,d,0.,1.12,pi/2+OBRÓT+.55+los.uniform(-.04,.04),m)
for i,m in enumerate(('Biel','8a5a7a','Granat')):
    x, d = 14.6+.9*i, 1.6+.34*i
    saloon('Samochód',x,d,0.,1.08,-pi/2+OBRÓT+.55,m)


# --- The town, the shaft tower and the horizon ----------------------------------------------------------------------------------------------------------

group('14  •  Miasto')


def szyb_krystyna():
    """The winding tower over the Krystyna shaft: a tall block of brick without windows, ribbed, under a small roof."""
    p, m = city_parts(), 'Cegła ciemna'
    w, l, h = 1.95, 1.75, 5.5
    p.block(0,0,h/2,w,l,h,m)
    for bok in range(4):
        f = Ściana(p,bok,w,l)
        L = f.len
        for i in range(6):
            f.block((i/5-.5)*(L-.14),0.,h/2-.25,.14,.08,h-1.,m)
        for z in (.62,h-.62):
            f.block(0,0.,z,L+(-.01 if bok%2 else .2),.1,.13,'Cegła')
        for i in range(5):
            f.pole(((i+.5)/5-.5)*(L-.14)-.08,((i+.5)/5-.5)*(L-.14)+.08,h-.42,h-.14,.012,'Okno ciepłe')
    rings(p,[[(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)] for a,b,z in ((1.1,1.,h-.03),(1.1,1.,h+.08),(.55,.42,h+.44),(.55,.42,h+.74),(.6,.47,h+.76),(.2,.1,h+.96))],'Łupek')
    for x,y,a,b,c,r in ((-2.1,-.3,2.5,2.,1.5,.75),(1.9,-.2,1.9,1.6,1.15,.55)):
        p.block(x,y,c/2,a,b,c,'Cegła')
        siodło(p,a,b,c,r,'Papa','Cegła',.06,.04,x,y)
        n = round(a/.55)
        for i in range(n):
            p.face([(x+((i+.5)/n-.5)*(a-.2)+u,y-b/2-.012,z) for u,z in łuk(0,.3,.28,.62*c)],'Okno ciepłe')
    return p


def opera():
    """The opera house: a pale block with a columned front, a pediment and a low dome over the auditorium."""
    p, m = city_parts(), 'e9dcc0'
    p.block(0,.3,.6,2.9,2.1,1.2,m)
    p.block(0,-.85,.62,1.7,.4,1.24,m)
    p.block(0,.3,1.24,3.02,2.22,.1,'Kamień jasny')
    for i in range(6):
        p.vertical((i-2.5)*.3,-1.12,.12,.98,.055,'f4ead6',.045,7)
    p.block(0,-1.1,.05,1.9,.4,.14,'Kamień jasny')
    p.block(0,-1.1,1.04,1.9,.36,.14,'f4ead6')
    siodło(Układ(p,0,-.85,0,pi/2),.92,1.86,1.1,.36,'Papa','f4ead6',.04,.04)
    for i in range(5):
        p.face([((i-2)*.3+a,-1.056,z) for a,z in łuk(0,.2,.16,.6)],'Okno ciepłe')
    for e in (-1,1):
        for i in range(2):
            p.face([(e*(1.02+.28*i)+a,-.762,z) for a,z in łuk(0,.3,.15,.6)],'Okno ciepłe')
    rings(p,[[(a*cos(tau*i/12),.45+.8*a*sin(tau*i/12),z) for i in range(12)] for a,z in ((1.,1.26),(1.,1.45),(.86,1.72),(.5,1.92),(.12,2.))],'Patyna')
    lathe(p,0,.45,[(1.98,.12),(2.16,.12),(2.28,.02)],'f4ead6',8)
    return p


def postaw(name, parts, u, rząd, turn=0., k=1., *, flood=0., haze=.12, przed=5., szer=1.):
    """Stand a landmark where it shows in the frame and keep the view to it open."""
    x, d = town.spot(u,rząd)
    town.put(parts,x,d,turn,name=name,scale=k,flood=flood,haze=haze)
    w = (max(v[0] for v in parts.vs)-min(v[0] for v in parts.vs))*szer
    town.reserve(x*(d-przed/2-lens.d)/(d-lens.d),d-przed/2,w,przed)
    return x, d


postaw('Szyb Krystyna',szyb_krystyna(),-8.5,.516,-.2,.98,haze=.08,przed=5.,flood=.2)
postaw('Opera Śląska',opera(),11.1,.4755,-.12,1.,haze=.14,przed=6.,flood=.3)
postaw('Kościół Mariacki',bd.church(6.2,1,wall='redbrick',head='needle',cap='Patyna',slim=.95),8.5,.473,.45,1.,haze=.14,przed=6.,flood=.3)
postaw('Kościół św. Trójcy',bd.church(5.6,1,wall='brick',head='spire',cap='Patyna'),13.6,.469,.6,1.,haze=.16,przed=6.,flood=.3)
postaw('Kościół św. Jacka',bd.church(5.6,2,wall='redbrick',head='pyramid',cap='Patyna'),17.3,.465,.35,1.,haze=.2,przed=6.,flood=.3)
for u,r,h,a in ((-14.6,.4735,5.,.3),(-19.4,.467,4.8,2.8),(21.4,.463,4.6,.4)):
    postaw('Wieża szybowa',bd.headframe(h,tone='7a4a3a'),u,r,a,1.,haze=.16,przed=4.)
for u,r,h in ((-15.8,.4715,5.),(-18.3,.463,5.6),(19.8,.4615,5.4),(5.2,.457,5.2)):
    town.put(bd.chimney(h,tone='b98a72',bands=None),*town.spot(u,r),name='Komin',haze=.22)

JEZIORO = [town.spot(u,r) for u,r in ((-14.4,.4545),(-12.8,.4585),(-10.2,.4615),(-7.2,.4625),(-5.,.4612),(-3.2,.458),(-2.6,.4545),(-4.4,.4512),(-7.2,.4498),(-10.4,.4498),(-13.,.4512))]
_brzeg = Linia(JEZIORO,2.,True)


def tafla_jeziora(b, m, lift, szerzej=0., n=30):
    """The lake, or the ground round it, in level strips that follow the receding ground."""
    q = _brzeg.p
    d0, d1 = float(q[:,1].min()), float(q[:,1].max())
    rząd = []
    for i in range(n+1):
        t = (i+.02)/(n+.04)
        d = d0+(d1-d0)*t
        x = [a+(c-a)*(d-b_)/(e-b_) for (a,b_),(c,e) in zip(q.tolist(),q[1:].tolist()) if (b_ > d) != (e > d)]
        d += szerzej*(2*t-1)
        rząd.append([(v,d,town.base(d)+lift) for v in (min(x)-szerzej,max(x)+szerzej)])
    for (a,c),(e,g) in zip(rząd,rząd[1:]):
        b.face([a,c,g,e],m)


b = city_parts()
tafla_jeziora(b,bd._matter('8a9a54',town.haze,town.sky),-.07,9.)
tafla_jeziora(b,bd._wet(town.haze,town.sky,'4f7f96'),.06)
b.draw('Jezioro',0,0,0)
okolica = Random(1254)


def wolno(x, d):
    """The kit builds behind the yard and leaves the lake open."""
    return d > granica(x)+.15 and float(_brzeg.w(x,d)) < -.5


def dzielnice(x, d):
    """Tenements on the right, where the town is. Works, gardens and birch woods round the shaft tower on the left."""
    (u, r), q = lens.see(x,d,town.base(d)), okolica.random()
    if -14.6 < u < -2.4 and r < .4495:
        return 'copse'
    if -14.6 < u < -2.4 and r < .489:
        return 'field' if q < .7 else 'villas'
    if u > 6.6:
        return ('quarter' if q < .9 else 'park') if r > .468 else 'quarter' if q < .52 else 'estate' if q < .7 else 'villas' if q < .84 else 'copse'
    if d < 45:
        return 'copse' if q < .36 else 'villas' if q < .72 else 'quarter' if q < .9 or d < 30 else 'industry'
    return 'copse' if q < .5 else 'villas' if q < .76 else 'estate' if q < .88 else 'field'


town.fill(dzielnice,walls=('b4573c','e9d6ad','9a4a38','c9d1ab','efe3cc','b86a4a','d9b58e'),roofs=('8a4a3a','7d5a4c','a9573d','6c6470','94593f'),floors=(3,3,4),roof=('gable','hip','mansard'),
          slabs=(4,5,8),lamps=4,leafy=.95,lit=.32,where=wolno,fit=True,drape=True)
town.stats()

group('15  •  Horyzont')
KIM = LINIA+.0002
bd.hills('Las',[(-31,.5),(-22,.62),(-14,.4),(-8,.3),(-3,.28),(2.,.34),(8,.5),(14,.6),(22,.66),(31,.6)],d=118.,foot=KIM,haze=.27,seed=8,detail=.8,woods=('3a5a40','5f7a48'),canopy=.13,lights=(16,-22.,22.))
bd.hills('Hałdy',[(-31,-.4),(-24.,-.4),(-22.4,.5),(-20.8,1.36),(-18.2,1.5),(-16.8,1.28),(-15.4,.5),(-14.2,-.4),(12.8,-.4),(14.4,.6),(15.8,1.3),(18.2,1.42),(19.6,1.16),(21.4,1.2),(23.,.4),(24.4,-.4),(31,-.4)],d=112.,foot=KIM,haze=.2,seed=5,
         detail=.8,woods=('6d8a4c','9aa65e'),canopy=.05)
próg = bd.hills('Garb Tarnogórski',[(-31,.85),(-26,1.1),(-21.5,.9),(-17,1.14),(-12.4,.78),(-9.,.88),(-5.4,.72),(-2.4,1.04),(1.,.8),(5.4,.98),(9.4,.76),(13.5,1.2),(17.5,.9),(22,1.22),(26,1.),(31,1.2)],d=150.,foot=KIM,haze=.45,seed=15,detail=.6,canopy=.05)
bd.hills('Wzgórza',[(-31,1.35),(-27,1.75),(-23.6,1.5),(-19,1.94),(-14.6,1.4),(-10.6,1.62),(-6.4,1.22),(-3,1.3),(2.4,1.16),(6.4,1.5),(10.2,1.26),(14.6,1.86),(18.6,1.5),(23,2.),(27,1.6),(31,1.8)],d=205.,foot=KIM,haze=.62,sky=.2,seed=21,detail=.6,canopy=.03)
x, d, z = próg.crest(-2.4)                # the basilica of Piekary with its two spires
k = lens.scale(d,z)
bd.put(bd.church(1.25/k,2,wall='cream',head='needle',cap='Patyna'),'Bazylika w Piekarach',x,d,z-.06/k,.2,haze=.36,paint=True,sky=.15)


# --- Light -------------------------------------------------------------------------------------------------------------------------------------------------

group('27  •  Światło')
światła = []


def latarnia(p, x, d, h=1.4, watt=60., k=None):
    """A lamp post with a round lantern."""
    z, k = float(teren(x,d)), k or skala(d)
    p.vertical(x,d,z-.06,z+.16*k,.05*k,'Żelazo',.034*k,n=6)
    p.vertical(x,d,z+.16*k,z+h*k,.022*k,'Żelazo',n=5)
    lathe(p,x,d,[(z+h*k,.03*k),(z+(h+.05)*k,.075*k),(z+(h+.13)*k,.075*k),(z+(h+.18)*k,.03*k)],'Lampa',8)
    lathe(p,x,d,[(z+(h+.16)*k,.09*k),(z+(h+.21)*k,.02*k)],'Żelazo',8)
    if watt:
        światła.append(((x,d,z+(h-.08)*k),watt*k*k))


p = city_parts()
for s,o in ((4.4,.7),(10.6,-.7),(16.4,.7),(21.6,-.7),(30.2,.75),(34.2,-.72),(37.6,.72)):
    if s < ALEJKI[0][0].dł-1.5:
        latarnia(p,*ALEJKI[0][0].at(s,o)[:2],1.15,52.)
latarnia(p,*ALEJKI[1][0].at(3.6,.7)[:2],1.15,52.)
for w,s,o in ((2,8.,.95),(2,14.6,-.95),(2,20.4,.95),(3,8.,-.95),(3,14.6,.95),(3,20.4,-.95)):
    latarnia(p,*ALEJKI[w][0].at(s,o)[:2],1.5,70.)
for u,v in ((-8.9,-4.2),(-6.2,-3.9),(-2.6,-3.6),(2.6,-3.9),(7.,-4.3),(12.9,-3.),(-9.6,.6),(15.2,1.6)):
    latarnia(p,*Q.punkt(u,v)[:2],1.7,46.)
słupy = [kl.punkt(u,v)[:2] for u,v in ((-3.75,-3.35),(-1.2,-3.35),(1.4,-3.35),(3.3,-3.35))]
for x,d in słupy:                         # strings of lamps above the terrace
    p.vertical(x,d,float(teren(x,d)),1.32,.02,'Czerń',n=5)
for (x0,d0),(x1,d1) in zip(słupy,słupy[1:]):
    n = 9
    P = lambda t: (x0+(x1-x0)*t,d0+(d1-d0)*t,1.3-.3*4*t*(1-t))
    for i in range(n):
        p.tube(P(i/n),P((i+1)/n),.007,'Żelazo',n=3)
        if i:
            x, d, z = P(i/n)
            lathe(p,x,d,[(z-.08,.01),(z-.05,.032),(z-.01,.022)],'Lampa',5)
p.draw('Latarnie',0,0,0)
for (x,d,z),watt in światła:
    lamp('Latarnia',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False


def reflektor(skąd, dokąd, watt, size=.3, tint='ffcf96'):
    lamp('Reflektor',xyz(*skąd),watt,size,tint,xyz(*dokąd)).visible_glossy = False


for u,v,z,U,V,Z,watt in ((-1.6,-4.2,.3,-.3,-2.5,6.4,85.),(1.6,-4.2,.3,.3,-2.5,6.4,85.),(-6.,-3.6,.2,-6.,-1.5,2.6,34.),(-3.6,-3.6,.2,-3.6,-1.5,2.6,34.),(4.2,-4.3,.2,4.4,-2.1,3.8,40.),(6.8,-4.3,.2,6.2,-2.1,3.8,40.),
                         (3.4,-.6,4.2,1.35,-1.1,7.4,22.),(8.6,-.4,.3,7.3,.4,3.,30.),(-7.4,.2,3.9,-5.6,2.2,5.6,24.)):
    reflektor(Q.punkt(u,v,z),Q.punkt(U,V,Z),watt)
for u,v,h in KOMINY:                      # the chimneys, from the roof at their feet
    reflektor(Q.punkt(u-.9,v-1.9,6.4),Q.punkt(u,v,h-.6),30.,.25,'ffb98a')
for u in (-6.3,-4.2,-2.1):                # the light of the hall falls on the paving
    reflektor(Q.punkt(u,-1.85,1.9),Q.punkt(u,-3.3,0.),16.,.4,'ffb45e')
for u in (-2.4,-.6,1.2):
    x, d, z = kl.punkt(u,-1.35,1.05)
    reflektor((x,d,z),(x-.1,d-1.4,0.),17.,.4,'ffc27a')
for u,r,n,a,*_ in DOMY:                   # over the doors
    x, d, _ = Układ(None,*na(u,r),0.,a).punkt(.1,-1.9)
    lamp('Latarnia',xyz(x,d,1.5),26.,.1,'ffc47c').visible_glossy = False
x, d, a = TOR.at(PRZEJŚCIE)
lamp('Latarnia',xyz(x,d,.62),9.,.1,'ffb866').visible_glossy = False
for t in (.12,.88):
    x, d, z = most.punkt(L*t,.55,wys_mostu(L*t)+.5)
    lamp('Latarnia',xyz(x,d,z),9.,.08,'ffd79a').visible_glossy = False
for i in range(4):                        # inside the carriages
    x, d, a = TOR.at(SP+(2.27+1.13+2.24*i)*SKŁAD)
    lamp('Latarnia',xyz(x,d-.02,NASYP+1.08),6.,.1,'ffcf8a').visible_glossy = False
x, d, a = TOR.at(SP-1.5)
reflektor((x,d,NASYP+1.2),(x-4.,d-.7,.9),34.,.12,'ffe2b0')
x, d = town.spot(-8.5,.516)
reflektor((x-1.6,d-2.6,town.base(d)+.3),(x,d-.6,town.base(d)+4.2),70.,.3)
